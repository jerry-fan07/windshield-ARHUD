"""GPIO marker backends for the M1 probe: a time reference edge on a Pi 5 header pin at each POST, for scope CH1.

Backends
- `none`: no line; set() only returns the host times.
- `mock`: records every set() as (t_before_ns, t_after_ns, level); the tests use it ("one marker per send").
- `gpiod`: the libgpiod v2 Python bindings (PyPI `gpiod` >= 2.1.0, the first 2.x release on PyPI; the 1.x releases
  are a different, incompatible package: https://pypi.org/pypi/gpiod/json, read 2026-12-05, lists 1.5.4 then 2.1.0;
  2.6.0 ships manylinux aarch64 wheels for Python >= 3.10). API read at https://raw.githubusercontent.com/brgl/libgpiod/master/bindings/python/gpiod/__init__.py
  (2026-12-05): gpiod.request_lines(path, config={line: LineSettings(...)}, consumer=...) returns a LineRequest whose
  set_value(line, Value) drives the line; lines may be named; gpiod.is_gpiochip_device(path) and
  Chip(path).get_info() (.label, .num_lines) identify a chip. The bindings are not thread-safe (README), so one
  thread drives the line.

Chip choice on a Pi 5. Kernel PR raspberrypi/linux#6144 (merged 2024-08-05, rpi-6.6.y) moved the header GPIOs from
gpiochip4 to gpiochip0 (`pinctrl-rp1`, 54 lines); Raspberry Pi OS adds a /dev/gpiochip4 udev symlink
(raspberrypi-sys-mods 60-gpiochip4.rules). So the chip is found by label ('pinctrl-rp1', 54 lines), not by number,
and the line by its device-tree name ('GPIO27' ... ; bcm2712-rpi-5-b.dts gpio-line-names), which works on both kernels.
The user needs the `gpio` group (udev: GROUP="gpio", MODE="0660").

Timing. Each set() logs time.monotonic_ns() just before and just after the write, so every marker-to-POST gap is
bounded in the log. The write latency of gpiod v2 from Python on a Pi 5 is not published (scout 3); the logged gap is
the evidence. Python's time.monotonic() is CLOCK_MONOTONIC on Linux, the libgpiod default event clock.
"""
from __future__ import annotations

import glob
import time

RP1_LABEL = "pinctrl-rp1"  # raspberrypi/linux PR #6144: 'gpiochip0 [pinctrl-rp1] (54 lines)'
RP1_LINES = 54
# header pin 13: raspberrypi/documentation master documentation/asciidoc/computers/raspberry-pi/gpio-on-raspberry-pi.adoc
# ('Pin names, types, and typical functions', read 2026-12-05) lists pin 13 as GP27 with no typical function (not a pin
# of the usual I2C, SPI0, UART or PCM uses); it still has alternate functions (SD DAT3, DPI D23, JTAG TMS, SPI6 CE1:
# https://raw.githubusercontent.com/gpiozero/gpiozero/master/gpiozero/pins/data.py PI4_GPIO27, and PI5_J8 = PI4_J8)
DEFAULT_LINE = "GPIO27"


class GPIOError(RuntimeError):
    pass


class MarkerBackend:
    name = "none"

    def __init__(self):
        self.level = 0
        self.events: list[dict] = []

    def _write(self, level: int) -> None:
        pass

    def set(self, level: int) -> dict:
        t0 = time.monotonic_ns()
        self._write(1 if level else 0)
        t1 = time.monotonic_ns()
        self.level = 1 if level else 0
        ev = {"t_before_ns": t0, "t_after_ns": t1, "level": self.level}
        return ev

    def toggle(self) -> dict:
        return self.set(1 - self.level)

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class NullMarker(MarkerBackend):
    name = "none"


class MockMarker(MarkerBackend):
    """Records every set(); no hardware."""
    name = "mock"

    def set(self, level: int) -> dict:
        ev = super().set(level)
        self.events.append(ev)
        return ev


def find_rp1_chip(gpiod, paths=None) -> str:
    """The /dev/gpiochip* whose label is pinctrl-rp1 with 54 lines (the Pi 5 header bank), on old or new kernels."""
    seen = []
    for p in sorted(paths if paths is not None else glob.glob("/dev/gpiochip*")):
        try:
            if hasattr(gpiod, "is_gpiochip_device") and not gpiod.is_gpiochip_device(p):
                continue
            with gpiod.Chip(p) as chip:
                info = chip.get_info()
        except (OSError, PermissionError) as e:
            seen.append(f"{p}: {e}")
            continue
        seen.append(f"{p}: {info.label} ({info.num_lines} lines)")
        if info.label == RP1_LABEL and info.num_lines == RP1_LINES:
            return p
    raise GPIOError(f"no {RP1_LABEL} chip with {RP1_LINES} lines; saw {seen or 'no /dev/gpiochip*'} (a Pi 5 is "
                    f"needed, and the user must be in the gpio group)")


class GpiodMarker(MarkerBackend):
    """libgpiod v2: request the line once per run, then only set_value per send."""
    name = "gpiod"

    def __init__(self, chip: str = "auto", line: str | int = DEFAULT_LINE, consumer: str = "lofi-m1", gpiod=None):
        super().__init__()
        if gpiod is None:
            try:
                import gpiod  # noqa: F811  (lazy: only on the Pi)
            except ImportError as e:
                raise GPIOError("python package 'gpiod' (libgpiod v2 bindings, pip install 'gpiod>=2.1.0') is not "
                                "installed; use --gpio mock or none") from e
        if not hasattr(gpiod, "request_lines"):
            raise GPIOError("the installed 'gpiod' module is the v1 API (no request_lines); install gpiod>=2.1.0")
        Direction, Value = gpiod.line.Direction, gpiod.line.Value  # gpiod/__init__.py imports the line submodule
        self._gpiod, self._Value = gpiod, Value
        self.chip = find_rp1_chip(gpiod) if chip == "auto" else chip
        self.line = int(line) if isinstance(line, str) and line.isdigit() else line
        self._req = gpiod.request_lines(self.chip, consumer=consumer, config={
            self.line: gpiod.LineSettings(direction=Direction.OUTPUT, output_value=Value.INACTIVE)})

    def _write(self, level: int) -> None:
        self._req.set_value(self.line, self._Value.ACTIVE if level else self._Value.INACTIVE)

    def close(self) -> None:
        req, self._req = getattr(self, "_req", None), None
        if req is not None:
            try:
                req.set_value(self.line, self._Value.INACTIVE)
            finally:
                req.release()


def open_marker(kind: str, chip: str = "auto", line: str = DEFAULT_LINE) -> MarkerBackend:
    if kind == "none":
        return NullMarker()
    if kind == "mock":
        return MockMarker()
    if kind == "gpiod":
        return GpiodMarker(chip, line)
    raise GPIOError(f"unknown GPIO backend {kind!r} (none, mock, gpiod)")
