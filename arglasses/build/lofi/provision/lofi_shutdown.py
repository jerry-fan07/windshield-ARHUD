#!/usr/bin/env python3
"""Safe shutdown hook for the belt Pi (build/lofi/provision; item lofi-provision, critique c005 #8).

    python3 build/lofi/provision/lofi_shutdown.py menu [--events FILE]     # simulate: gesture JSONL in, screens out
    python3 build/lofi/provision/lofi_shutdown.py request [--request P]    # write the poweroff request (as arglasses)
    python3 build/lofi/provision/lofi_shutdown.py consume [--request P]    # root side, run by arglasses-poweroff.service

Three ways to power the belt unit off cleanly, in the order a wearer reaches them:

1. **The Pi 5's own power button, one press** (nothing to install). The button is a gpio-keys device that sends
   KEY_POWER (bcm2712-rpi-5-b.dts, pwr_button, linux,code 116), and systemd-logind's default HandlePowerKey=poweroff
   turns that into a clean shutdown; Raspberry Pi's power-button page says a single press shuts Pi OS Lite down.
   install.sh does not change logind. Holding the button forces a hard power-off after a time Raspberry Pi does not
   publish, so never hold it to shut down.
2. **The G2 menu** (this module). The gateway at ea00f2b emits only single_tap, double_tap, swipe_up and swipe_down
   (plus foreground and system events) as glasses.touch gestures (API.md "glasses.touch"), so there is no long tap.
   `ShutdownHook` therefore arms on two swipe_down gestures within ARM_WINDOW_S, or on a long-press gesture name if
   a later gateway emits one (LONG_PRESS_NAMES), shows a confirm screen, and requests the poweroff only on a
   single_tap within CONFIRM_TIMEOUT_S. double_tap or swipe_up cancels; so does the timeout. Gestures whose source
   is "http" are ignored: anyone who can reach POST /api/touch can inject those (API.md).
3. **Over SSH:** `sudo systemctl poweroff`.

Privilege split. The runtime runs as the unprivileged user arglasses, which logind's polkit policy does not let power
the machine off without a session. So the hook only writes REQUEST_PATH in the runtime directory /run/arglasses
(0700, owned by arglasses); the root path unit arglasses-poweroff.path starts arglasses-poweroff.service, which runs
`consume` and then `systemctl poweroff`. `consume` opens the request with O_NOFOLLOW, deletes it, and accepts only the
exact token, so nothing else in /run/arglasses can power the unit off.

Wiring. The live loop (lofi-live-loop) owns the gateway WebSocket reader and the screen; it calls
`ShutdownHook.on_touch(event)` for each glasses.touch event and `tick()` once per loop pass, and shows `result.screen`
when it is not None. This module opens no socket and imports no network library (P34(a)(4)); standard library only,
so the root unit can run it with the system Python.

ASSUMED constants (replace from the M23 glove trials and the first bench sessions): ARM_WINDOW_S 2 s,
CONFIRM_TIMEOUT_S 10 s, and the long-press names.
"""
from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import time
from dataclasses import dataclass
from pathlib import Path

RUN_DIR = Path("/run/arglasses")                     # RuntimeDirectory=arglasses in arglasses-runtime.service
REQUEST_PATH = RUN_DIR / "poweroff-request"          # PathExists= in arglasses-poweroff.path
TOKEN = "poweroff"
GESTURES = ("single_tap", "double_tap", "swipe_up", "swipe_down")  # gateway API.md at ea00f2b, glasses.touch
LONG_PRESS_NAMES = ("long_press", "long_tap", "hold")  # ASSUMED names; none is emitted by the gateway at ea00f2b
ARM_SEQUENCE = ("swipe_down", "swipe_down")          # ASSUMED: unused by the design's step inputs (voice, tap)
ARM_WINDOW_S = 2.0                                   # ASSUMED: both swipes within this many seconds
CONFIRM_TIMEOUT_S = 10.0                             # ASSUMED: the confirm screen cancels itself after this
MAX_REQUEST_BYTES = 64

SCREEN_CONFIRM = "POWER OFF THE BELT UNIT?\nTAP = YES\nDOUBLE TAP = NO\nNO ANSWER IN 10 S = NO"
SCREEN_REQUESTED = "POWERING OFF\nWAIT FOR THE PI TO STOP\nBEFORE UNPLUGGING THE BANK"
SCREEN_CANCELLED = "POWER OFF CANCELLED"
SCREEN_FAILED = "POWER OFF FAILED\nPRESS THE PI POWER BUTTON ONCE"


@dataclass
class HookResult:
    screen: str | None = None        # text to show now (None: leave the screen alone)
    requested: bool = False          # the poweroff request was written
    cancelled: bool = False
    ignored: str | None = None       # why an event was ignored, for the event log


def touch_fields(event: dict) -> tuple[str, object]:
    """(gesture, source) from a gateway glasses.touch event ({kind, data: {gesture, source}}) or its data dict."""
    data = event.get("data", event) if isinstance(event, dict) else {}
    if not isinstance(data, dict):
        return "", None
    return str(data.get("gesture", "")), data.get("source")


def request_poweroff(path: Path = REQUEST_PATH) -> Path:
    """Write the poweroff request atomically (temp file in the same directory, then os.replace). The directory must
    exist: it is the runtime's own /run/arglasses."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(fd, (TOKEN + "\n").encode("ascii"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    return path


def consume(path: Path = REQUEST_PATH) -> bool:
    """Root side: read and delete the request; True only if it is a regular file holding exactly the token.
    A symlink, a FIFO or any other content is deleted (if possible) and refused."""
    path = Path(path)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return False
    except OSError:  # ELOOP: a symlink; refuse it and remove the link itself
        _unlink(path)
        return False
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return False
        body = os.read(fd, MAX_REQUEST_BYTES + 1)
    finally:
        os.close(fd)
        _unlink(path)
    return len(body) <= MAX_REQUEST_BYTES and body.decode("ascii", "replace").strip() == TOKEN


def _unlink(path: Path) -> None:
    """Remove the request so the root path unit does not fire again; a directory planted there goes too if empty.
    Anything that cannot be removed stays, and systemd's path-unit trigger limit then stops the unit."""
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass
    except OSError:
        try:
            os.rmdir(path)
        except OSError:
            pass


class ShutdownHook:
    """Gesture state machine for the G2 safe-shutdown menu. Feed it glasses.touch events and call tick() each loop
    pass; it never blocks and never opens a socket."""

    def __init__(self, clock=time.monotonic, request_path: Path = REQUEST_PATH, writer=request_poweroff):
        self.clock = clock
        self.request_path = Path(request_path)
        self.writer = writer
        self.state = "idle"            # idle -> confirm -> idle
        self._recent: list[tuple[float, str]] = []
        self._confirm_since = 0.0

    def on_touch(self, event: dict) -> HookResult:
        gesture, source = touch_fields(event)
        now = self.clock()
        if source == "http":
            return HookResult(ignored="injected through POST /api/touch (source http)")
        if self.state == "confirm":
            timed_out = self.tick()
            if timed_out.cancelled:
                return timed_out
            if gesture == "single_tap":
                self.state = "idle"
                try:
                    self.writer(self.request_path)
                except OSError as e:
                    return HookResult(screen=SCREEN_FAILED, ignored=f"request not written: {e}")
                return HookResult(screen=SCREEN_REQUESTED, requested=True)
            if gesture in ("double_tap", "swipe_up"):
                self.state = "idle"
                return HookResult(screen=SCREEN_CANCELLED, cancelled=True)
            return HookResult(ignored=f"{gesture!r} on the confirm screen")
        if gesture in LONG_PRESS_NAMES:
            return self._arm(now)
        if gesture not in GESTURES:
            return HookResult(ignored=f"not a menu gesture: {gesture!r}")
        self._recent = [(t, g) for t, g in self._recent if now - t <= ARM_WINDOW_S] + [(now, gesture)]
        tail = tuple(g for _, g in self._recent[-len(ARM_SEQUENCE):])
        if tail == ARM_SEQUENCE and now - self._recent[-len(ARM_SEQUENCE)][0] <= ARM_WINDOW_S:
            return self._arm(now)
        return HookResult()

    def _arm(self, now: float) -> HookResult:
        self.state = "confirm"
        self._confirm_since = now
        self._recent = []
        return HookResult(screen=SCREEN_CONFIRM)

    def tick(self) -> HookResult:
        if self.state == "confirm" and self.clock() - self._confirm_since > CONFIRM_TIMEOUT_S:
            self.state = "idle"
            return HookResult(screen=SCREEN_CANCELLED, cancelled=True)
        return HookResult()


def _events(src) -> list[dict]:
    out = []
    for line in src:
        line = line.strip()
        if line and not line.startswith("#") and line != "DRYRUN":
            out.append(json.loads(line))
    return out


def cmd_menu(a) -> int:
    """Replay gesture events ({"t": 1.0, "gesture": "swipe_down", "source": 0} per line) and print each screen.
    The request is written only with --request; by default it goes nowhere (a simulation)."""
    src = open(a.events, encoding="utf-8") if a.events and a.events != "-" else sys.stdin
    events = _events(src)
    clock = {"t": 0.0}
    written: list[Path] = []
    writer = request_poweroff if a.request else (lambda p: written.append(Path(p)) or Path(p))
    hook = ShutdownHook(clock=lambda: clock["t"], request_path=Path(a.request or REQUEST_PATH), writer=writer)
    for ev in events:
        clock["t"] = float(ev.get("t", clock["t"]))
        res = hook.on_touch(ev) if "gesture" in ev or "data" in ev else hook.tick()
        print(json.dumps({"t": clock["t"], "state": hook.state, "screen": res.screen, "requested": res.requested,
                          "cancelled": res.cancelled, "ignored": res.ignored}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("menu", help="simulate the G2 menu from gesture JSONL (stdin or --events)")
    m.add_argument("--events", help="JSONL file of gestures, '-' for stdin")
    m.add_argument("--request", help="really write the request to this path (default: simulate only)")
    r = sub.add_parser("request", help="write the poweroff request (run as the arglasses user)")
    r.add_argument("--request", default=str(REQUEST_PATH))
    c = sub.add_parser("consume", help="root side: read, delete and check the request; exit 0 only if valid")
    c.add_argument("--request", default=str(REQUEST_PATH))
    a = ap.parse_args(argv)
    if a.cmd == "menu":
        return cmd_menu(a)
    if a.cmd == "request":
        print(request_poweroff(Path(a.request)))
        return 0
    ok = consume(Path(a.request))
    print("lofi_shutdown: request " + ("accepted; powering off" if ok else "refused or absent"), file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
