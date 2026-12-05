"""Health of the LoFi live loop (critique c005 #2): the wearer must be able to tell "no error" from "not watching".

Shared contract with the lofi-live-loop side lane (cycles/c005/side_items.json, both items):
- HealthMonitor(clock=time.monotonic, stale_s=3.0)
  - beat(name, ok, detail='') after every capture ('camera'), OCR pass ('ocr'), Claude call ('cloud') and gateway
    POST ('gateway'). Any other name is tracked too; 'g2' is the glasses link read from GET /api/status
    (lofi_g2_gateway.GatewayClient.link) and 'process' marks a restart (add_outage).
  - token() -> 'ON' | 'NO CAM' | 'NO CLOUD: <checks off>' | 'NO LINK'
  - glyph() -> a heartbeat character that changes once per beat cycle
  - blind_intervals() -> [(start_s, end_s, channels)], closed outages merged where they overlap
- Checkpoint(path): save(state: dict), load() -> dict | None, written atomically (temp file, fsync, os.replace).

What each token means, in priority order (one token per screen; the log keeps every channel, snapshot()):
- NO CAM: no camera reads. The camera is down, or the OCR process is (an OCR outage stops the label and value reads
  the same way; the contract has no separate OCR token, and the gap screen and the log name the channel).
  A channel in `watch` (camera and ocr by default) is down when its last ok beat is stale_s old, so a capture that
  hangs with no beat at all still shows; any channel is down after a beat with ok=False until its next ok beat.
- NO LINK: the gateway POST failed (lofi_g2_gateway.CueDispatcher health hook), or /api/status says the glasses are
  not ready. A failed POST cannot draw its own token: NO LINK reaches the lens only on a screen that gets through
  (a left-lens drop keeps POSTs working: men-g2-ble-gateway client.py at ea00f2b sends EvenHub text to the right lens
  only); a frozen glyph is the wearer's cue while nothing gets through.
- NO CLOUD: <checks>: the cloud checks that are off. Without internet only the OCR, 2D-code, task-graph and voice
  paths run (designs/lofi/design.md:307-308), and the cloud model is sent images "only for step, zone, count and
  detail checks" (designs/lofi/design.md:76): CLOUD_CHECKS. beat('cloud', False, detail) turns off the check names
  found before the first ':' of detail (e.g. 'count: TimeoutError ...'), or every cloud check if it names none
  (e.g. 'egress off', 'TimeoutError: ...'); beat('cloud', True, detail) turns the named ones (or all) back on.
- ON: everything above is up.

Blind intervals and the gap screen. An outage starts at the channel's last ok beat (a watched channel: nothing newer
was seen) or at its first failing beat (an event-driven channel: gateway, cloud), and ends at the ok beat that
restores it. After recovery, recovered() hands the loop each newly closed interval once (an interval still
overlapping an open outage of the same group, camera+ocr or gateway+g2, waits for it). gap_report() turns it into a
gap screen: a header naming what was lost, when, and how many steps were not checked, plus one ASK per step passed
while blind (as many as fit; the renderer logs the rest as dropped), in the engine's own
ASK wording ("I could not confirm '<step>' was done. Please check.", the form assistant/guard.py exempts), as
engine-agnostic dicts and as assistant.events.Alert objects for the dispatcher. assistant/engine.py is not changed:
the gap ASKs go to the display like engine ASKs; they do not mark the engine's own gates as asked, so an engine gate
may ask the same step again (the safe direction).

Steps passed while blind (blind_steps). The loop records engine positions (HealthMonitor.position(cur)). The steps
are those from the one current when the outage started to the one current when it ended, plus the steps a jump at
the first position after the end skipped (they were most likely done while blind). Called at recovery, before the
next position, the second part is empty; the engine's own gates still ask about verified steps a jump skips
(assistant/engine.py `_start`: "gates of every step entered").

Status line and limits. status_line() is token + ' ' + glyph; it goes on TOP of the screen (assistant/guard.py
anchors the RII ASK exemption at the end of the whole text, so a line below an ASK would void it). Its worst case
("NO CLOUD: " with every check name) wraps to STATUS_LINES lines at lofi_cue_render.CHARS_PER_LINE, so a renderer
that leaves room for it uses max_lines = MAX_LINES - STATUS_LINES and max_bytes = MAX_POST_BYTES - STATUS_BYTES
(renderer_limits()). lofi_g2_gateway.CueDispatcher(status=health.status_line) applies it at send time, so 'repeat'
and 'back' never re-post a stale token.

Camera restart (CameraRestart). On a stall libcamera's Pi pipeline logs "Camera frontend has timed out!", stops
streaming and cancels the outstanding requests "to allow the application to attempt a recovery"
(data/lofi-order-risks.yaml#lofirisk-u6248-power-and-hot-unplug.libcamera_frame_loss_handling); Picamera2 then
raises no error and a capture with a numeric wait times out (scout 1, picamera2 main read 2026-12-05). The policy:
flush, stop, wait more than 5 s, start, and require a fresh frame; later attempts close and reopen the camera; at most
`attempts` per round; each attempt reported through beat('camera', ...). The wait: the imx708 driver rewrites its
common registers only after a power-off, which follows stream-off by a 5000 ms autosuspend
(...#lofirisk-u6248-power-and-hot-unplug.imx708_reinit_after_power_off), so a restart inside 5 s may skip
re-initialising a re-plugged sensor (...#lofirisk-u6248-power-and-hot-unplug.recovery_wait_s, UNVERIFIED inference;
M17 tests it). Each step runs under a deadline on a helper thread; a step that hangs (Picamera2's stop() and close()
wait without a timeout when its event loop runs in a thread: scout 1, inference from the code) ends the round with
escalate='process': the loop then stops its systemd watchdog pings or exits, so systemd restarts the process and the
Checkpoint resumes the engine.

Checkpoint and resume. EngineCheckpointer saves engine_state() whenever the engine's position or gate state changes
(once per step: cur, the gates opened, the checks already asked, the held ASKs). At start restore_engine() puts it
back if the procedure and its step ids match. Evidence gathered inside the current step after the last save is lost
on a crash, so a later gate may ask again (the safe direction). resume_t() continues the engine clock.

Nothing here opens a network socket. sd_notify() writes one datagram to systemd's AF_UNIX notify socket when
NOTIFY_SOCKET is set (systemd sd_notify(3) protocol; the unit files belong to build/lofi/provision/).
"""
from __future__ import annotations

import json
import os
import re
import socket
import tempfile
import threading
import time
from dataclasses import dataclass, field, fields
from pathlib import Path

from assistant import guard
from lofi_cue_render import MAX_LINES, MAX_POST_BYTES, CueRenderer, body_bytes, wrap_lines
from lofi_dryrun_io import DRYRUN

# ------------------------------------------------------------------------------------------------------ constants
STALE_S = 3.0  # ASSUMED: critique c005 R-SAF-5 proposal, "on the display within 3 s (ASSUMED until a source replaces
#               it)" (cycles/c005/critique.md:110-112); replace with the M10/M17 unplug-to-token time. R-SAF-5 also
#               names frames older than 2 s: a 3 s stale timer plus a repaint meets "within 3 s" only with stale_s 2.
CHANNELS = ("camera", "ocr", "cloud", "gateway", "g2", "process")
WATCH = ("camera", "ocr")  # channels that beat every loop cycle, so silence itself is an outage
GROUP = {"camera": "reads", "ocr": "reads", "gateway": "link", "g2": "link", "cloud": "cloud", "process": "process"}
LABEL = {"camera": "Camera", "ocr": "OCR", "cloud": "Cloud", "gateway": "G2 link", "g2": "G2 link",
         "process": "Assistant"}
CLOUD_CHECKS = ("step", "zone", "count", "detail")  # designs/lofi/design.md:76 (images go to the cloud only for these)
KNOWN_CHECKS = CLOUD_CHECKS + ("object", "value", "wells")  # the engine's check kinds (assistant/engine.py _what)
# Heartbeat glyphs: printable ASCII (1 JSON byte each, in lofi_cue_render's drawable set), no check or cross mark
# (assistant/guard.py reads a check mark as "done"), no backslash (2 JSON bytes). ASSUMED: replace with the M14
# photographs (is a one-glyph change visible at a glance on the lens?).
GLYPHS = ("|", "/", "-", "+")
HEARTBEAT_S = 1.0  # ASSUMED: repaint period of the status line; replace with M1/M16 (BLE and G2 battery cost per write)
# imx708 runtime-PM autosuspend after stream-off, 5000 ms:
# data/lofi-order-risks.yaml#lofirisk-u6248-power-and-hot-unplug.imx708_reinit_after_power_off
IMX708_AUTOSUSPEND_S = 5.0
# More than 5 s between stop and restart: data/lofi-order-risks.yaml#lofirisk-u6248-power-and-hot-unplug.recovery_wait_s
# (UNVERIFIED inference; M17 tests it). The extra 1 s is an ASSUMED margin.
RESTART_WAIT_S = 6.0
RESTART_ATTEMPTS = 3  # ASSUMED: replace with M17 (attempts needed over 10 live unplugs)
RESTART_STEP_TIMEOUT_S = 10.0  # ASSUMED: longest a stop/start/close/probe may take before it counts as hung (M17 logs)
RESTART_COOLDOWN_S = 30.0  # ASSUMED: pause before the next round after a round of failed attempts
CHECKPOINT_KIND = "lofi-engine-checkpoint"
CHECKPOINT_VERSION = 1


def text_lines(text: str) -> int:
    """Lines `text` takes on the G2 by lofi_cue_render's bound: each '\\n'-separated line wrapped at CHARS_PER_LINE."""
    return sum(len(wrap_lines(line)) for line in text.split("\n"))


def _status_extra_bytes(status: str) -> int:
    """JSON bytes the status line adds on top of a screen (the line plus its '\\n')."""
    return body_bytes(status + "\n") - body_bytes("")


_TOKENS = ("ON", "NO CAM", "NO LINK", "NO CLOUD: " + " ".join(KNOWN_CHECKS))
STATUS_LINES = max(text_lines(f"{t} {g}") for t in _TOKENS for g in GLYPHS)  # derived: 2 at 31 characters per line
STATUS_BYTES = max(_status_extra_bytes(f"{t} {g}") for t in _TOKENS for g in GLYPHS)


def renderer_limits() -> dict:
    """CueRenderer keyword arguments that leave room for the status line on every screen."""
    return {"max_lines": MAX_LINES - STATUS_LINES, "max_bytes": MAX_POST_BYTES - STATUS_BYTES}


def _check_names(detail: str) -> list[str]:
    """Check names in `detail` before its first ':' (the whole detail if it has none)."""
    head = str(detail or "").split(":", 1)[0].lower()
    words = set(re.findall(r"[a-z]+", head))
    return [c for c in KNOWN_CHECKS if c in words]


# ------------------------------------------------------------------------------------------------------ monitor
@dataclass
class _Chan:
    name: str
    watched: bool
    ok: bool = True               # the last explicit state
    last_beat: float | None = None
    last_ok: float | None = None
    fail_since: float | None = None
    detail: str = ""
    beats: int = 0
    fails: int = 0
    episode: dict | None = None   # the open outage


class HealthMonitor:
    """Thread-safe: the loop, the dispatcher's sender thread and a heartbeat thread may all call it."""

    def __init__(self, clock=time.monotonic, stale_s: float = STALE_S, *, watch=WATCH, wall=time.time):
        self.clock, self.stale_s = clock, float(stale_s)
        self.watch = tuple(watch)
        self._lock = threading.RLock()
        self.t0 = clock()
        self._wall_offset = wall() - self.t0  # wall seconds = monitor seconds + offset (labels on the gap screen)
        self._chans: dict[str, _Chan] = {}
        for name in CHANNELS[:5]:
            self._chan(name)
        self._cloud_off: dict[str, float] = {}  # check name -> since
        self._closed: list[dict] = []
        self._unreported: list[dict] = []
        self._beats = 0
        self._glyph_i, self._glyph_beats = 0, 0
        self.timeline: list[tuple[float, int]] = []  # (monitor time, engine position) whenever the position changes

    # ---- channels
    def _chan(self, name: str) -> _Chan:
        ch = self._chans.get(name)
        if ch is None:
            ch = self._chans[name] = _Chan(name, watched=name in self.watch)
        return ch

    def _is_down(self, ch: _Chan, now: float) -> bool:
        if not ch.ok:
            return True
        if ch.watched:
            ref = ch.last_ok if ch.last_ok is not None else self.t0
            return now - ref >= self.stale_s
        return False

    def _refresh(self, now: float) -> None:
        """Open an outage for every channel that is down and has none open (stale watched channels included)."""
        for ch in self._chans.values():
            if ch.episode is None and self._is_down(ch, now):
                if ch.watched:
                    start = ch.last_ok if ch.last_ok is not None else self.t0
                else:
                    start = ch.fail_since if ch.fail_since is not None else now
                ch.episode = {"channel": ch.name, "start_s": start, "detect_s": now, "end_s": None,
                              "detail": ch.detail if not ch.ok else f"no ok beat for {self.stale_s:g} s",
                              "checks": set(self._cloud_off) if ch.name == "cloud" else set()}

    def beat(self, name: str, ok: bool, detail: str = "") -> None:
        with self._lock:
            now = self.clock()
            ch = self._chan(name)
            self._refresh(now)  # a stale outage opens before this beat closes it, so it is recorded
            ch.beats += 1
            self._beats += 1
            ch.last_beat, ch.detail = now, str(detail or "")
            if ok:
                ch.last_ok = now
            if name == "cloud":
                names = _check_names(detail)
                if ok:
                    for c in names or list(self._cloud_off):
                        self._cloud_off.pop(c, None)
                else:
                    for c in names or CLOUD_CHECKS:
                        self._cloud_off.setdefault(c, now)
                up = not self._cloud_off
                if ch.episode is not None:
                    ch.episode["checks"] |= set(self._cloud_off)
            else:
                up = bool(ok)
            if not ok:
                ch.fails += 1
            if not up:
                if ch.ok:
                    ch.fail_since = now
                ch.ok = False
                self._refresh(now)
                if ch.episode is not None and name == "cloud":
                    ch.episode["checks"] |= set(self._cloud_off)
            else:
                ch.ok, ch.fail_since = True, None
                if ch.episode is not None:
                    self._close(ch, now)

    def _close(self, ch: _Chan, now: float) -> None:
        ep = ch.episode
        ep["end_s"] = now
        ch.episode = None
        self._closed.append(ep)
        self._unreported.append(ep)

    def add_outage(self, start_s: float, end_s: float, channels=("process",), detail: str = "") -> None:
        """Record a closed outage the beats could not see, e.g. the process was down (restart_outage())."""
        with self._lock:
            for c in channels:
                ep = {"channel": c, "start_s": float(start_s), "detect_s": float(end_s), "end_s": float(end_s),
                      "detail": detail, "checks": set()}
                self._closed.append(ep)
                self._unreported.append(ep)

    def down(self) -> list[str]:
        """Channels down now, in CHANNELS order."""
        with self._lock:
            now = self.clock()
            self._refresh(now)
            return [n for n in self._order(self._chans) if self._is_down(self._chans[n], now)]

    @staticmethod
    def _order(names) -> list[str]:
        return sorted(names, key=lambda n: (CHANNELS.index(n) if n in CHANNELS else len(CHANNELS), n))

    def cloud_checks_off(self) -> list[str]:
        with self._lock:
            return [c for c in KNOWN_CHECKS if c in self._cloud_off]

    # ---- display
    def token(self) -> str:
        d = set(self.down())
        if d & {"camera", "ocr"}:
            return "NO CAM"
        if d & {"gateway", "g2"}:
            return "NO LINK"
        if "cloud" in d:
            return "NO CLOUD: " + " ".join(self.cloud_checks_off())
        return "ON"

    def glyph(self) -> str:
        """The heartbeat glyph. It moves on once per beat cycle: if any beat arrived since the last call (the gateway's
        own POST results included, so every screen the Pi sends while it is alive carries a new glyph). A glyph that
        stops changing means the screen is no longer updated: the G2, its link or the whole process has frozen. A
        stalled camera with a live Pi shows as the NO CAM token instead (the heartbeat repaint carries it)."""
        with self._lock:
            if self._beats != self._glyph_beats:
                self._glyph_i = (self._glyph_i + 1) % len(GLYPHS)
                self._glyph_beats = self._beats
            return GLYPHS[self._glyph_i]

    def status_line(self) -> str:
        """token + ' ' + glyph, at most STATUS_LINES lines."""
        tok, g = self.token(), self.glyph()
        line = f"{tok} {g}"
        if text_lines(line) > STATUS_LINES:  # cannot happen with KNOWN_CHECKS; a hard bound all the same
            line = f"NO CLOUD: {len(self.cloud_checks_off())} checks {g}"
        return line

    # ---- intervals
    @staticmethod
    def _merge(eps: list[dict]) -> list[tuple[float, float, tuple[str, ...]]]:
        out: list[list] = []
        for ep in sorted(eps, key=lambda e: (e["start_s"], e["end_s"])):
            if out and ep["start_s"] <= out[-1][1]:
                out[-1][1] = max(out[-1][1], ep["end_s"])
                out[-1][2].add(ep["channel"])
            else:
                out.append([ep["start_s"], ep["end_s"], {ep["channel"]}])
        return [(a, b, tuple(HealthMonitor._order(chs))) for a, b, chs in out]

    def blind_intervals(self) -> list[tuple[float, float, tuple[str, ...]]]:
        """Closed outages, merged where they overlap: [(start_s, end_s, channels)] in monitor-clock seconds. An outage
        still open is not listed (open_outages())."""
        with self._lock:
            self._refresh(self.clock())
            return self._merge(self._closed)

    def open_outages(self) -> list[dict]:
        with self._lock:
            self._refresh(self.clock())
            return [dict(ch.episode) for ch in self._chans.values() if ch.episode is not None]

    def recovered(self) -> list[tuple[float, float, tuple[str, ...]]]:
        """Intervals closed since the last call, each returned once. One that overlaps a still-open outage of the same
        group (camera+ocr, gateway+g2) waits until that one closes too, so one recovery gives one gap screen."""
        with self._lock:
            self._refresh(self.clock())
            open_eps = [ch.episode for ch in self._chans.values() if ch.episode is not None]
            ready, wait = [], []
            for ep in self._unreported:
                held = any(GROUP.get(o["channel"]) == GROUP.get(ep["channel"]) and o["start_s"] <= ep["end_s"]
                           for o in open_eps)
                (wait if held else ready).append(ep)
            self._unreported = wait
            return self._merge(ready)

    def checks_off_during(self, start_s: float, end_s: float) -> list[str]:
        """Cloud checks that were off at some time in [start_s, end_s]."""
        with self._lock:
            eps = self._closed + [ch.episode for ch in self._chans.values() if ch.episode is not None]
            got: set[str] = set()
            for ep in eps:
                end = ep["end_s"] if ep["end_s"] is not None else float("inf")
                if ep["channel"] == "cloud" and ep["start_s"] <= end_s and end >= start_s:
                    got |= ep["checks"] or set(CLOUD_CHECKS)
            return [c for c in KNOWN_CHECKS if c in got]

    # ---- positions and time
    def position(self, index: int, t: float | None = None) -> None:
        """Record the engine position (engine.cur) whenever it changes."""
        with self._lock:
            if not self.timeline or self.timeline[-1][1] != index:
                self.timeline.append((self.clock() if t is None else float(t), int(index)))

    def wall(self, s: float) -> float:
        return s + self._wall_offset

    def mono(self, unix: float) -> float:
        return unix - self._wall_offset

    def label(self, s: float) -> str:
        """Local wall-clock HH:MM:SS of monitor time s."""
        return time.strftime("%H:%M:%S", time.localtime(self.wall(s)))

    def gap_report(self, interval, steps, **kw) -> "GapReport":
        """gap_report() with this monitor's clock labels and the cloud checks that were off in the interval."""
        kw.setdefault("label", self.label)
        kw.setdefault("checks_off", self.checks_off_during(interval[0], interval[1]))
        kw.setdefault("wall", self.wall)
        return gap_report(interval, steps, **kw)

    def snapshot(self) -> dict:
        """For the event log: every channel's state and the token."""
        with self._lock:
            now = self.clock()
            self._refresh(now)
            chans = {n: {"down": self._is_down(c, now), "ok": c.ok, "last_ok_s": c.last_ok, "beats": c.beats,
                         "fails": c.fails, "detail": c.detail} for n, c in self._chans.items()}
        return {"t_s": now, "token": self.token(), "cloud_off": self.cloud_checks_off(), "channels": chans}


# ------------------------------------------------------------------------------------------------------ gap screen
def blind_steps(timeline, start_s: float, end_s: float) -> list[int]:
    """Step indexes passed while blind (module docstring). timeline: [(t, index)] in time order, the engine position
    from each t on."""
    tl = sorted(timeline, key=lambda x: x[0])
    before = [i for t, i in tl if t <= start_s]
    during = [i for t, i in tl if t <= end_s]
    after = [i for t, i in tl if t > end_s]
    i_a = before[-1] if before else -1
    i_b = during[-1] if during else -1
    hi = i_b
    if after and after[0] > i_b + 1:
        hi = after[0] - 1  # skipped by the first jump after recovery
    if hi < 0:
        return []
    return list(range(max(i_a, 0), hi + 1))


def steps_of(proc, indexes) -> list[tuple[str, str, list[str]]]:
    """(id, name, checks) of procedure steps by index."""
    return [(proc.steps[i].id, proc.steps[i].name, list(proc.steps[i].checks())) for i in indexes
            if 0 <= i < len(proc.steps)]


def duration_text(s: float) -> str:
    s = max(0, int(round(s)))
    if s < 60:
        return f"{s} s"
    if s < 3600:
        m, r = divmod(s, 60)
        return f"{m} min {r} s" if r else f"{m} min"
    h, r = divmod(s, 3600)
    return f"{h} h {r // 60} min" if r // 60 else f"{h} h"


def _default_label(s: float) -> str:
    return time.strftime("%H:%M:%S", time.localtime(s))


ASK_TEMPLATE = "I could not confirm '{name}' was done. Please check."  # assistant/engine.py _what 'step' + _gate


@dataclass
class GapReport:
    start_s: float
    end_s: float
    channels: tuple
    checks_off: list
    steps: list                        # step ids asked about, in procedure order
    header: dict                       # the header item (level ASK if any step is asked, else CUE)
    asks: list = field(default_factory=list)   # engine-agnostic ASK items, one per step, in procedure order
    screen: str = ""                   # the screen a fresh renderer composes from alerts() (without the status line)
    dropped: list = field(default_factory=list)  # blocks that did not fit that screen (renderer 'dropped')

    def items(self) -> list[dict]:
        """Submission order for the display: the steps last to first, then the header, so the renderer (newest first
        within a level) shows the header on top and the steps below it in procedure order."""
        return list(reversed(self.asks)) + [self.header]

    def alerts(self, t: float) -> list:
        """assistant.events.Alert objects at engine time t, in items() order (each passes guard.enforce)."""
        from assistant.events import Alert
        return [Alert(float(t), it["level"], it["type"], it["step"], it["message"], dict(it["evidence"]))
                for it in self.items()]


def gap_report(interval, steps, *, label=None, checks_off=(), wall=None, renderer_kw: dict | None = None
               ) -> GapReport:
    """The gap screen for one blind interval (start_s, end_s, channels). steps: (id, name, checks) of the steps passed
    while blind (steps_of(proc, blind_steps(...))). A cloud-only interval asks only about steps with a check that was
    off (all of them if a step's checks are unknown)."""
    a, b, channels = float(interval[0]), float(interval[1]), tuple(interval[2])
    label = label or _default_label
    wall = wall or (lambda s: s)
    off = list(checks_off) or (list(CLOUD_CHECKS) if "cloud" in channels else [])
    chosen = []
    for st in steps:
        sid, name = st[0], st[1]
        checks = st[2] if len(st) > 2 else None
        if set(channels) == {"cloud"} and checks and not set(checks) & set(off):
            continue
        chosen.append((sid, name))
    what = ", ".join(dict.fromkeys(LABEL.get(c, c) for c in channels))
    span = f"{what} lost {label(a)}-{label(b)} ({duration_text(b - a)})"
    ev = {"check": "gap", "gap_s": [a, b], "gap_unix": [wall(a), wall(b)], "channels": list(channels)}
    if "cloud" in channels:
        ev["cloud_off"] = off
    n = len(chosen)
    # the count tells the wearer how many steps to check even when not every step ASK fits on the screen
    head_msg = span + (f": {n} step{'s' if n != 1 else ''} not checked." if n else ".")
    if guard.check(head_msg):  # cannot happen (fixed words, digits and channel labels); a hard stop all the same
        head_msg = "Observation only."
    header = {"level": "ASK" if chosen else "CUE", "type": "gap", "step": chosen[0][0] if chosen else "",
              "message": head_msg, "evidence": dict(ev, steps=[s for s, _ in chosen])}
    asks = [{"level": "ASK", "type": "unverified", "step": sid, "message": ASK_TEMPLATE.format(name=name),
             "evidence": dict(ev)} for sid, name in chosen]
    rep = GapReport(a, b, channels, off, [s for s, _ in chosen], header, asks)
    r = CueRenderer(**(renderer_kw or renderer_limits()))
    last = None
    for al in rep.alerts(0.0):
        last = r.render(al)
    rep.screen, rep.dropped = last.text, list(last.dropped)
    return rep


# ------------------------------------------------------------------------------------------------------ camera restart
@dataclass
class RestartResult:
    ok: bool
    attempts: int
    hung: str | None = None          # the step that did not return within step_timeout_s
    log: list = field(default_factory=list)

    @property
    def escalate(self) -> str | None:
        """'process': a step hung, only a process restart (systemd) can recover; 'retry_later': this round failed,
        try again when due(); None: recovered."""
        if self.hung:
            return "process"
        return None if self.ok else "retry_later"


class CameraRestart:
    """Bounded camera recovery: flush, stop, wait > 5 s, start (later attempts: close, wait, reopen), then require a
    fresh frame. Callables, so it fits Picamera2 or the live lane's Camera protocol:
      stop(), start(), probe() -> truthy if a fresh frame arrived (the caller captures with a numeric wait);
      flush() (Picamera2.cancel_all_and_flush), close() and reopen() (new object, configure, start) are optional."""

    def __init__(self, stop, start, probe, *, flush=None, close=None, reopen=None, health=None,
                 wait_s: float = RESTART_WAIT_S, attempts: int = RESTART_ATTEMPTS,
                 step_timeout_s: float = RESTART_STEP_TIMEOUT_S, cooldown_s: float = RESTART_COOLDOWN_S,
                 sleep=time.sleep, clock=time.monotonic, channel: str = "camera"):
        if not wait_s > IMX708_AUTOSUSPEND_S:
            raise ValueError(f"wait_s {wait_s!r} must exceed the imx708 autosuspend of {IMX708_AUTOSUSPEND_S:g} s")
        if attempts < 1:
            raise ValueError("attempts must be at least 1")
        self._stop, self._start, self._probe = stop, start, probe
        self._flush, self._close, self._reopen = flush, close, reopen
        self.health, self.channel = health, channel
        self.wait_s, self.attempts, self.step_timeout_s, self.cooldown_s = wait_s, attempts, step_timeout_s, cooldown_s
        self.sleep, self.clock = sleep, clock
        self._next_round = None
        self.rounds = 0

    def _beat(self, ok: bool, detail: str) -> None:
        if self.health is not None:
            self.health.beat(self.channel, ok, detail)

    def _step(self, name: str, fn) -> tuple[str, object]:
        """('ok', value) | ('error', exc) | ('hung', None): fn() on a daemon thread, joined for step_timeout_s."""
        box: dict = {}

        def run():
            try:
                box["v"] = fn()
            except BaseException as e:  # noqa: BLE001 - reported, never raised into the loop
                box["e"] = e

        th = threading.Thread(target=run, name=f"camera-restart-{name}", daemon=True)
        th.start()
        th.join(self.step_timeout_s)
        if th.is_alive():
            return "hung", None
        if "e" in box:
            return "error", box["e"]
        return "ok", box.get("v")

    def due(self) -> bool:
        """True if a round may start now (no failed round is cooling down)."""
        return self._next_round is None or self.clock() >= self._next_round

    def recover(self) -> RestartResult:
        self.rounds += 1
        res = RestartResult(ok=False, attempts=0)
        for k in range(1, self.attempts + 1):
            res.attempts = k
            tag = f"restart {k}/{self.attempts}"
            deep = k > 1 and self._reopen is not None
            self._beat(False, f"{tag}: {'close and reopen' if deep else 'stop and start'}")
            plan = [("flush", self._flush), ("stop", self._stop)]
            if deep:
                plan += [("close", self._close), ("wait", None), ("reopen", self._reopen)]
            else:
                plan += [("wait", None), ("start", self._start)]
            plan.append(("probe", self._probe))
            failed = None
            for name, fn in plan:
                if name == "wait":
                    t0 = self.clock()
                    self.sleep(self.wait_s)
                    res.log.append({"attempt": k, "step": "wait", "s": self.clock() - t0})
                    continue
                if fn is None:
                    continue
                state, val = self._step(name, fn)
                res.log.append({"attempt": k, "step": name, "state": state, "t": self.clock(),
                                "error": f"{type(val).__name__}: {val}" if state == "error" else None})
                if state == "hung":
                    res.hung = name
                    self._beat(False, f"{tag}: {name} hung (> {self.step_timeout_s:g} s); process restart needed")
                    return res
                if state == "error" and name != "flush":  # a failed flush is logged; stop still runs
                    failed = f"{name} {type(val).__name__}: {val}"
                    break
                if name == "probe" and not val:
                    failed = "probe: no fresh frame"
            if failed is None:
                res.ok = True
                self._next_round = None
                self._beat(True, f"{tag}: ok")
                return res
            self._beat(False, f"{tag}: {failed}")
        self._next_round = self.clock() + self.cooldown_s
        return res


# ------------------------------------------------------------------------------------------------------ checkpoint
class Checkpoint:
    """One JSON object in one file, replaced atomically: write a temp file in the same directory, fsync, os.replace,
    then fsync the directory. A crash leaves either the old or the new checkpoint, never a torn one. dryrun=True puts
    the line DRYRUN first (CYCLE.md "Dry runs are not measurements"); load() reads both forms."""

    def __init__(self, path, dryrun: bool = False):
        self.path = Path(path)
        self.dryrun = dryrun

    def save(self, state: dict) -> None:
        data = json.dumps(state, sort_keys=True, allow_nan=False)  # fails before the file is touched
        d = self.path.parent
        d.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=f".{self.path.name}.", suffix=".tmp", dir=d)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                if self.dryrun:
                    f.write(DRYRUN + "\n")
                f.write(data + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
        try:
            dfd = os.open(d, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        except OSError:
            pass

    def load(self) -> dict | None:
        """The saved dict, or None if there is none or it does not parse."""
        try:
            text = self.path.read_text(encoding="utf-8")
        except (FileNotFoundError, IsADirectoryError):
            return None
        lines = text.splitlines()
        if lines and lines[0].strip() == DRYRUN:
            text = "\n".join(lines[1:])
        try:
            d = json.loads(text)
        except ValueError:
            return None
        return d if isinstance(d, dict) else None

    def clear(self) -> None:
        self.path.unlink(missing_ok=True)


def _engine(engine):
    return getattr(engine, "engine", engine)  # lofi_runtime.DisplayingEngine wraps the engine


def _jsonable(v):
    return sorted(v) if isinstance(v, (set, frozenset)) else v


def engine_state(engine, t: float, extra: dict | None = None) -> dict:
    """What a restart needs to resume: position, gates opened, checks asked and held ASKs (assistant/engine.py)."""
    e = _engine(engine)
    steps = {sid: {f.name: _jsonable(getattr(ss, f.name)) for f in fields(ss)} for sid, ss in e.s.items()}
    if e._anc is None:  # list mode: entering step j opened the gates of every step up to j
        opened = [st.id for j, st in enumerate(e.p.steps) if j <= e.cur and st.verify]
    else:
        opened = [st.id for st in e.p.steps if st.verify and e.s[st.id].started_t is not None]
    return {"kind": CHECKPOINT_KIND, "version": CHECKPOINT_VERSION, "procedure": e.p.id,
            "step_ids": [st.id for st in e.p.steps], "gate_mode": e.opts.gate_mode, "t": float(t),
            "saved_unix": time.time(), "cur": e.cur, "rec": e.rec, "steps": steps, "open_gates": opened,
            "held": [list(h) for h in e._held], "seq": e._seq, "deferral": dict(e.deferral), "finished": e._finished,
            "extra": dict(extra or {})}


def restore_engine(engine, state: dict | None) -> bool:
    """Put engine_state() back into a fresh engine of the same procedure. False (engine untouched) if the state is
    missing, of another kind or version, or of another procedure, step list or gate mode."""
    e = _engine(engine)
    if not isinstance(state, dict) or state.get("kind") != CHECKPOINT_KIND \
            or state.get("version") != CHECKPOINT_VERSION or state.get("procedure") != e.p.id \
            or state.get("step_ids") != [st.id for st in e.p.steps] or state.get("gate_mode") != e.opts.gate_mode:
        return False
    for sid, saved in state["steps"].items():
        ss = e.s[sid]
        for f in fields(ss):
            if f.name in saved:
                cur = getattr(ss, f.name)
                setattr(ss, f.name, set(saved[f.name]) if isinstance(cur, set) else saved[f.name])
    e.cur, e.rec = int(state["cur"]), int(state["rec"])
    e._held = [tuple(h) for h in state.get("held", [])]
    e._seq = int(state.get("seq", 0))
    e.deferral.update(state.get("deferral", {}))
    e._finished = bool(state.get("finished", False))
    return True


def resume_t(state: dict, now_unix: float | None = None) -> float:
    """Engine time to continue from: the saved engine time plus the wall time since the save."""
    now_unix = time.time() if now_unix is None else now_unix
    return float(state["t"]) + max(0.0, now_unix - float(state["saved_unix"]))


def restart_outage(health: HealthMonitor, state: dict, now_unix: float | None = None):
    """Record the time since the last checkpoint as a 'process' outage (the restart is a blind interval: what happened
    after the last save was not seen) and return it as (start_s, end_s, channels)."""
    now_unix = time.time() if now_unix is None else now_unix
    a, b = health.mono(float(state["saved_unix"])), health.mono(now_unix)
    health.add_outage(a, b, ("process",), "restarted from checkpoint")
    return (a, b, ("process",))


class EngineCheckpointer:
    """Saves engine_state() whenever the position or the gate state changed since the last save (once per step)."""

    def __init__(self, checkpoint: Checkpoint, engine):
        self.checkpoint, self.engine = checkpoint, engine
        self._sig = None
        self.saves = 0

    def _signature(self):
        e = _engine(self.engine)
        return (e.cur, sum(ss.started_t is not None for ss in e.s.values()),
                sum(len(ss.asked) for ss in e.s.values()), len(e._held), e._finished)

    def update(self, t: float, extra: dict | None = None) -> bool:
        sig = self._signature()
        if sig == self._sig:
            return False
        self.checkpoint.save(engine_state(self.engine, t, extra))
        self._sig = sig
        self.saves += 1
        return True


# ------------------------------------------------------------------------------------------------------ heartbeat
class Heartbeat:
    """Calls fn() every period_s on a daemon thread (e.g. CueDispatcher.repaint), so the status line and glyph are
    repainted even while the main loop is blocked."""

    def __init__(self, fn, period_s: float = HEARTBEAT_S):
        self.fn, self.period_s = fn, float(period_s)
        self._stop = threading.Event()
        self._th = threading.Thread(target=self._run, name="lofi-heartbeat", daemon=True)
        self.errors = 0

    def _run(self):
        while not self._stop.wait(self.period_s):
            try:
                self.fn()
            except Exception:  # noqa: BLE001 - a repaint bug must not stop the heartbeat
                self.errors += 1

    def start(self) -> "Heartbeat":
        self._th.start()
        return self

    def stop(self, timeout_s: float = 2.0) -> None:
        self._stop.set()
        self._th.join(timeout_s)


def sd_notify(state: str, env=None) -> bool:
    """Send `state` (e.g. 'READY=1', 'WATCHDOG=1', 'STATUS=...') to systemd's notify socket. False, silently, if
    NOTIFY_SOCKET is unset or the send fails. Protocol: one datagram to the AF_UNIX path in $NOTIFY_SOCKET, '@' for an
    abstract socket (systemd man page sd_notify, its self-contained example)."""
    env = os.environ if env is None else env
    addr = env.get("NOTIFY_SOCKET")
    if not addr or addr[0] not in "/@":
        return False
    if addr[0] == "@":
        addr = "\0" + addr[1:]
    af_unix = getattr(socket, "AF_UNIX", None)
    if af_unix is None:
        return False
    try:
        with socket.socket(af_unix, socket.SOCK_DGRAM | getattr(socket, "SOCK_CLOEXEC", 0)) as s:
            s.connect(addr)
            s.sendall(state.encode("utf-8"))
        return True
    except OSError:
        return False


def watchdog_period_s(env=None) -> float | None:
    """Half of WATCHDOG_USEC (the man page's recommended ping period) if systemd expects pings from this process."""
    env = os.environ if env is None else env
    usec, pid = env.get("WATCHDOG_USEC"), env.get("WATCHDOG_PID")
    try:
        if not usec or (pid and int(pid) != os.getpid()):
            return None
        return int(usec) / 2e6
    except ValueError:
        return None
