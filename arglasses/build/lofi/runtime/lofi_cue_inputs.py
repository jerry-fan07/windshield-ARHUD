"""Step-confirm inputs for the LoFi runtime: recognised voice commands and a keyboard-class HID foot switch.

Both map to the engine's explicit step signal: 'next' or 'confirm' becomes
Obs(kind='step_start', step=<id of procedure step engine.cur + 1>, channel='voice' or 'switch'), the "voice next,
foot switch" signal of assistant/events.py. 'repeat' and 'back' are display commands (re-show the current or the
previous screen); they never touch the engine. Anything else maps to nothing: an utterance must equal a configured
phrase after normalisation, because a false "next" raises the simulated catch rates (cycles/c003/critique.md #8), so
loose matching is not a kindness here.

No speech recogniser is chosen here (the LoFi designer names it): Recognizer is the interface, FakeRecognizer the test
double.

The foot switch is read from /dev/input/event* as Linux `struct input_event` records
(include/uapi/linux/input.h: struct timeval time; __u16 type; __u16 code; __s32 value). On 64-bit Linux, which the
LoFi Pi runs (designs/lofi/design.md section 6 step 1: 64-bit Raspberry Pi OS Lite), a record is 24 bytes; native
struct format '@llHHi' also gives the 16-byte record of a 32-bit userland. A read returns whole records
(Documentation/input/input.rst). A USB keyboard-page press arrives as EV_MSC/MSC_SCAN, EV_KEY code value=1,
EV_SYN/SYN_REPORT, then the same with value=0 on release, and value=2 while held (autorepeat;
drivers/hid/hid-input.c). Only EV_KEY with the configured code and value 1 is a press. After SYN_DROPPED, events up
to and including the next SYN_REPORT are ignored (Documentation/input/event-codes.rst).

The pedal's default key is not published in any vendor document read this cycle. DEFAULT_KEY_CODE is KEY_B (48),
ASSUMED: replace with `evtest` on the delivered pedal (a Kinesis Savant Elite2 reportedly sends a left click by
default, BTN_LEFT 0x110, on a mouse-class node, UNVERIFIED; so any EV_KEY code, including BTN_* codes, is allowed).
Reading /dev/input/event* needs the 'input' group (systemd 50-udev-default.rules: SUBSYSTEM=="input",
GROUP="input"); a USB pedal gets a /dev/input/by-id/usb-<vendor>_<model>-event-kbd link (60-persistent-input.rules),
or '-event-mouse' / '-if01-event-kbd' variants; a Bluetooth pedal gets no by-id link, so pass its event node or
by-path link instead.
"""
from __future__ import annotations

import glob
import os
import re
import select
import struct
from dataclasses import dataclass

from assistant.events import Obs

# ------------------------------------------------------------------------------------------------ voice commands
DEFAULT_PHRASES = {"next": "next", "confirm": "confirm", "repeat": "repeat", "back": "back"}
ADVANCE = frozenset({"next", "confirm"})
DISPLAY = frozenset({"repeat", "back"})


@dataclass
class Utterance:
    t: float          # engine time the utterance ended
    text: str
    conf: float = 1.0
    t_cap: float | None = None


class Recognizer:
    """Interface for a speech recogniser: yields Utterances in time order. A live one blocks in poll()."""

    def poll(self, timeout_s: float = 0.0) -> list[Utterance]:  # pragma: no cover - interface
        raise NotImplementedError

    def close(self) -> None:
        pass


class FakeRecognizer(Recognizer):
    def __init__(self, utterances):
        self._items = sorted((u if isinstance(u, Utterance) else Utterance(*u) for u in utterances),
                             key=lambda u: u.t)

    def poll(self, timeout_s: float = 0.0) -> list[Utterance]:
        out, self._items = self._items, []
        return out

    def __iter__(self):
        return iter(self.poll())


def normalise(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split())


class CommandMapper:
    """Maps a recognised phrase or a switch press to a command, and an advance command to the engine's Obs."""

    def __init__(self, proc, phrases: dict | None = None, min_conf: float = 0.0):
        self.proc = proc
        self.phrases = {normalise(k): v for k, v in (phrases or DEFAULT_PHRASES).items()}
        bad = set(self.phrases.values()) - ADVANCE - DISPLAY
        if bad:
            raise ValueError(f"unknown command(s) {sorted(bad)}; allowed {sorted(ADVANCE | DISPLAY)}")
        self.min_conf = min_conf

    def command(self, text: str) -> str | None:
        return self.phrases.get(normalise(text))

    def next_step(self, engine_cur: int) -> str | None:
        i = engine_cur + 1
        return self.proc.steps[i].id if 0 <= i < len(self.proc.steps) else None

    def advance_obs(self, engine_cur: int, t: float, channel: str, t_cap: float | None = None,
                    conf: float = 1.0) -> Obs | None:
        step = self.next_step(engine_cur)
        if step is None:
            return None
        return Obs(t=t, kind="step_start", step=step, data={}, t_cap=t_cap if t_cap is not None else t,
                   channel=channel, conf=conf)

    def voice(self, utt: Utterance, engine_cur: int) -> tuple[str | None, Obs | None]:
        """(command, Obs or None). Low-confidence or unknown utterances give (None, None)."""
        if utt.conf < self.min_conf:
            return None, None
        cmd = self.command(utt.text)
        if cmd in ADVANCE:
            return cmd, self.advance_obs(engine_cur, utt.t, "voice", utt.t_cap, utt.conf)
        return cmd, None

    def switch(self, engine_cur: int, t: float, t_cap: float | None = None) -> Obs | None:
        return self.advance_obs(engine_cur, t, "switch", t_cap)


# ------------------------------------------------------------------------------------------------ HID foot switch
EV_SYN, EV_KEY, EV_MSC, EV_REP = 0x00, 0x01, 0x04, 0x14  # include/uapi/linux/input-event-codes.h
SYN_REPORT, SYN_DROPPED = 0, 3
MSC_SCAN = 0x04
KEY_ENTER, KEY_A, KEY_B, KEY_SPACE, KEY_PAGEDOWN, KEY_F13 = 28, 30, 48, 57, 109, 183
BTN_0, BTN_LEFT = 0x100, 0x110
KEY_MAX = 0x2FF
DEFAULT_KEY_CODE = KEY_B  # ASSUMED: replace with evtest on the delivered pedal (no vendor default was readable)
EVENT_FMT = "@llHHi"  # struct input_event in native layout: 24 bytes on 64-bit Linux, 16 on 32-bit
EVENT_SIZE = struct.calcsize(EVENT_FMT)
EVIOCGRAB = 0x40044590  # _IOW('E', 0x90, int); exclusive access so the pedal's key does not type elsewhere
BY_ID_GLOB = "/dev/input/by-id/*-event-kbd"


@dataclass(frozen=True)
class InputEvent:
    sec: int
    usec: int
    type: int
    code: int
    value: int

    @property
    def time(self) -> float:
        return self.sec + self.usec / 1e6


def pack_event(sec: int, usec: int, type_: int, code: int, value: int, fmt: str = EVENT_FMT) -> bytes:
    return struct.pack(fmt, sec, usec, type_, code, value)


def parse_events(data: bytes, fmt: str = EVENT_FMT) -> list[InputEvent]:
    """Whole records only; a trailing partial record is an error (the kernel never returns one)."""
    size = struct.calcsize(fmt)
    if len(data) % size:
        raise ValueError(f"{len(data)} bytes is not a whole number of {size}-byte input_event records")
    return [InputEvent(*struct.unpack_from(fmt, data, off)) for off in range(0, len(data), size)]


class PressFilter:
    """Stateful: turns an event stream into presses of one key (EV_KEY, code, value 1)."""

    def __init__(self, key_code: int = DEFAULT_KEY_CODE):
        if not 0 <= int(key_code) <= KEY_MAX:
            raise ValueError(f"key code {key_code} outside 0..{KEY_MAX:#x}")
        self.key_code = int(key_code)
        self._dropping = False

    def feed(self, events) -> list[InputEvent]:
        out = []
        for ev in events:
            if ev.type == EV_SYN and ev.code == SYN_DROPPED:
                self._dropping = True
                continue
            if self._dropping:
                if ev.type == EV_SYN and ev.code == SYN_REPORT:
                    self._dropping = False
                continue
            if ev.type == EV_KEY and ev.code == self.key_code and ev.value == 1:
                out.append(ev)
        return out


def find_switch(pattern: str = BY_ID_GLOB) -> list[str]:
    return sorted(glob.glob(pattern))


class SwitchReader:
    """Reads presses from an evdev node (or any file or pipe of input_event records) without blocking."""

    def __init__(self, path: str | os.PathLike, key_code: int = DEFAULT_KEY_CODE, grab: bool = False,
                 fmt: str = EVENT_FMT):
        self.path = str(path)
        self.fmt, self.size = fmt, struct.calcsize(fmt)
        self.filter = PressFilter(key_code)
        self.fd = os.open(self.path, os.O_RDONLY | os.O_NONBLOCK)
        self._buf = b""
        if grab:
            import fcntl
            fcntl.ioctl(self.fd, EVIOCGRAB, 1)

    @classmethod
    def from_fd(cls, fd: int, key_code: int = DEFAULT_KEY_CODE, fmt: str = EVENT_FMT) -> "SwitchReader":
        self = cls.__new__(cls)
        self.path, self.fmt, self.size = f"fd:{fd}", fmt, struct.calcsize(fmt)
        self.filter, self.fd, self._buf = PressFilter(key_code), fd, b""
        return self

    def read_presses(self, timeout_s: float = 0.0) -> list[InputEvent]:
        r, _, _ = select.select([self.fd], [], [], timeout_s)
        if not r:
            return []
        try:
            chunk = os.read(self.fd, self.size * 64)
        except BlockingIOError:
            return []
        self._buf += chunk
        n = len(self._buf) - len(self._buf) % self.size
        data, self._buf = self._buf[:n], self._buf[n:]
        return self.filter.feed(parse_events(data, self.fmt))

    def close(self) -> None:
        try:
            os.close(self.fd)
        except OSError:
            pass


# ------------------------------------------------------------------------------------------------ scripted inputs
@dataclass
class InputItem:
    """One scripted input for a replay: {"t": 12.0, "voice": "next"} or {"t": 30.0, "switch": "press"}."""
    t: float
    channel: str          # 'voice' | 'switch'
    text: str = ""
    t_cap: float | None = None


def load_inputs(path) -> list[InputItem]:
    import json
    from pathlib import Path
    items = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.strip() == "DRYRUN" or ln.lstrip().startswith("#"):
            continue
        d = json.loads(ln)
        if "voice" in d:
            items.append(InputItem(float(d["t"]), "voice", str(d["voice"]), d.get("t_cap")))
        elif "switch" in d:
            items.append(InputItem(float(d["t"]), "switch", str(d["switch"]), d.get("t_cap")))
        else:
            raise ValueError(f"input line needs 'voice' or 'switch': {ln}")
    return sorted(items, key=lambda i: i.t)
