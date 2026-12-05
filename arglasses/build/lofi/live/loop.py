"""The live catch loop: Camera -> OCR / 2D codes / cloud checks -> untagged Reads -> assistant.live.AttributedSource ->
engine -> lofi_cue_render -> G2 gateway backend, with the HealthMonitor contract (lofi_health.py).

    python3 build/lofi/runtime/lofi_runtime.py --live --config build/lofi/live/config.example.yaml --out DIR

Per frame, in this order (one thread; the cloud call runs on a worker thread when the camera is live):
1. capture (camera.py); health.beat('camera', ok) after every capture, a timeout included. After
   camera.max_timeouts timeouts in a row the camera is restarted (lofi_health.CameraRestart when present: flush,
   stop, wait > 5 s, start, probe); a restart step that hangs ends the run with exit status 3 so systemd restarts the
   process (lofi_health docstring, Camera restart).
2. scripted inputs due by the frame's time (recorded runs: config `inputs`, the lofi_runtime --inputs format): voice
   'next' / 'confirm' and a switch press become Read('next') (the attributor owns the position: assistant/live/
   source.py docstring); 'repeat' / 'back' go to the dispatcher.
3. engine ticks up to the frame's time (assistant.session.run's tick rule, tick_s apart).
4. OCR on the 768 px window (ocr.py): boxes nearest the centre first, stopping after a read that fits a step label or
   its lookalike under the design matcher; each line is Read('label', {text}, channel 'text', t_cap, conf).
   health.beat('ocr', ok) after every pass.
5. 2D codes (codes.py): Read('label', {text}, channel 'barcode').
6. a cloud poll every cloud.poll_s (claude_client.py): payload and checks from the attributor's position; answers to
   Reads / step_seen Obs; health.beat('cloud', ...) after every call. With the checker disabled (egress off, no
   model id, no key) the loop beats the cloud channel off with the reason, so the status line reads
   NO CLOUD: step zone count detail.
Every Obs the attributor emits goes to the engine (ticks first, as assistant.session.run), and every Alert to the
dispatcher at once. After the last recorded frame the engine ticks loop.tail_s more seconds.

Status line. With lofi_health present the dispatcher puts health.status_line() (token + heartbeat glyph) on top of
every screen at send time (lofi_g2_gateway CueDispatcher status hook) and beats 'gateway' after every POST; a status
screen is posted at the start and whenever the token changes, and in a live run a Heartbeat repaints it every
lofi_health.HEARTBEAT_S. If the dispatcher has no status hook, a backend wrapper here does the same. health=None
gives the no-op NullHealth (no status line). After a camera / OCR / link / cloud outage closes, the gap screen
(lofi_health.gap_report: an ASK per step passed while blind) goes to the display.

Recorded runs keep the engine clock (frame times, not wall time) for the engine, the health monitor and the egress
log, and wait for each POST before going on, so a recorded run is deterministic.

Output (only to --out or $ARGLASSES_OUT, never into the repository; lofi_dryrun_io.resolve_out). Every file begins
with DRYRUN unless the run is live on hardware (picamera2 camera and the real gateway backend):
- session.jsonl  header, then every Obs given to the engine and every Alert, in order (lofi_runtime --replay reads it)
- cues.jsonl, events.jsonl  as lofi_runtime --replay writes them; events also log inputs, cloud results, camera
                 timeouts and restarts, gap screens and health snapshots
- reads.jsonl    every untagged Read fed to the attributor, with the OCR boxes and confidences
- <session>.vlm.jsonl  one line per cloud request (egress.py)
- health.jsonl   the final health snapshot and the blind intervals
- mock_gateway.jsonl  the mock's requests (mock backend only)
"""
from __future__ import annotations

import datetime as dt
import inspect
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path

from . import LIVE, config as live_config
from .camera import CameraTimeout, CameraUnavailable, make_camera
from .claude_client import CHECK_KINDS, ClaudeChecker
from .codes import CodeReader, CodesUnavailable
from .egress import EgressGate
from .ocr import OcrUnavailable, make_ocr

from assistant.engine import Engine
from assistant.events import Obs
from assistant.live import AttributedSource, Attributor, Read, match
from assistant.procedure import load_all

from lofi_cue_render import MAX_LINES, MAX_POST_BYTES, CueRenderer, body_bytes
from lofi_dryrun_io import LineWriter, resolve_out
from lofi_g2_gateway import (Backend, ConsoleBackend, CueDispatcher, GatewayBackend, GatewayClient, PostResult,
                             read_queue_interval)

_DEFAULT = object()
NOTE = ("Live loop. Wall times are this host's software overhead to an HTTP reply, never a display or G2 latency; a "
        "recorded run uses frame times for the engine clock.")


class LiveAbort(RuntimeError):
    """The loop cannot go on in this process (a camera restart step hung): exit and let systemd restart it."""


# ------------------------------------------------------------------------------------------------- clocks, health
class SimClock:
    """Engine time for recorded runs: set from frame and tick times, never from the wall clock."""

    def __init__(self):
        self.t = 0.0
        self._lock = threading.Lock()

    def __call__(self) -> float:
        return self.t

    def advance(self, t: float) -> None:
        with self._lock:
            self.t = max(self.t, float(t))


class WallClock:
    """Engine time for live runs: seconds since the loop started (time.monotonic)."""

    def __init__(self):
        self.t0 = time.monotonic()

    def __call__(self) -> float:
        return time.monotonic() - self.t0

    def advance(self, t: float) -> None:
        pass


class NullHealth:
    """No-op stand-in with the HealthMonitor contract's methods (health=None, or lofi_health absent)."""
    real = False

    def beat(self, name: str, ok: bool, detail: str = "") -> None:
        pass

    def token(self) -> str:
        return ""

    def glyph(self) -> str:
        return ""

    def blind_intervals(self) -> list:
        return []


def make_health(cfg: dict, clock, health=_DEFAULT):
    """The caller's monitor; NullHealth for health=None; else lofi_health.HealthMonitor on `clock` (NullHealth if the
    module is absent)."""
    if health is None:
        return NullHealth()
    if health is not _DEFAULT:
        return health
    try:
        from lofi_health import HealthMonitor
    except ImportError:
        return NullHealth()
    stale = (cfg.get("health") or {}).get("stale_s")
    return HealthMonitor(clock=clock) if stale is None else HealthMonitor(clock=clock, stale_s=float(stale))


def status_fn(health):
    if isinstance(health, NullHealth):
        return None
    if hasattr(health, "status_line"):
        return health.status_line
    return lambda: f"{health.token()} {health.glyph()}".strip()


# ------------------------------------------------------------------------------------------------- display
class MemoryBackend(Backend):
    """Keeps each screen in memory; no socket (tests, desk runs)."""
    name = "memory"

    def __init__(self):
        self.texts: list[str] = []

    def send(self, text: str, seq: int | None = None) -> PostResult:
        t = time.time()
        self.texts.append(text)
        return PostResult(status=200, body={"accepted": True, "queued": False, "mode": "memory"}, attempts=1,
                          t_send_unix=t, t_response_unix=time.time())


class StatusBackend(Backend):
    """Fallback when CueDispatcher has no status/health hooks: puts the status line on top of each screen (if it
    fits the line and byte limits and passes the guard) and beats 'gateway' after every POST."""

    def __init__(self, inner: Backend, health, status):
        self.inner, self.health, self.status = inner, health, status
        self.name = inner.name
        self.queue_interval_ms = inner.queue_interval_ms
        self.min_spacing_s = inner.min_spacing_s

    def send(self, text: str, seq: int | None = None) -> PostResult:
        from assistant import guard
        from lofi_cue_render import wrap_lines
        line = (self.status() or "").replace("\n", " ").strip()
        full = f"{line}\n{text}" if (line and text) else (line or text)
        n_lines = sum(len(wrap_lines(x)) for x in full.split("\n"))
        if line and (n_lines > MAX_LINES or body_bytes(full) > MAX_POST_BYTES or guard.check(full)):
            full = text
        res = self.inner.send(full, seq)
        self.health.beat("gateway", res.accepted, "accepted" if res.accepted else str(res.error))
        return res


class _Display:
    """Engine proxy: every Alert goes to the dispatcher as soon as the engine emits it; a recorded run waits for the
    POST so the status line is computed at that engine time."""

    def __init__(self, engine: Engine, dispatcher, wait, on_alert):
        self.engine, self.dispatcher, self._wait, self._on_alert = engine, dispatcher, wait, on_alert

    @property
    def cur(self) -> int:
        return self.engine.cur

    def show(self, alerts, gap: bool = False):
        for a in alerts:
            self._on_alert(a, gap)
            rec = self.dispatcher.submit(a)
            self._wait(rec)
        return alerts

    def observe(self, o: Obs):
        return self.show(self.engine.observe(o))

    def tick(self, t: float):
        return self.show(self.engine.tick(t))


class _Locked:
    """A LineWriter shared by the loop and the sender thread."""

    def __init__(self, w: LineWriter):
        self.w, self._lock = w, threading.Lock()

    def json(self, obj) -> None:
        with self._lock:
            self.w.json(obj)

    def close(self) -> None:
        with self._lock:
            self.w.close()


# ------------------------------------------------------------------------------------------------- the loop
def live_sha256() -> str:
    from lofi_runtime import code_sha256
    return code_sha256(sorted(LIVE.glob("*.py")))


def procedure(pid: str):
    procs = {p.id: p for p in load_all()}
    if pid not in procs:
        raise ValueError(f"unknown procedure {pid!r}; have {sorted(procs)}")
    return procs[pid]


def attributor_settings(design: str) -> dict:
    """k_confirm, matcher and max_jump as the simulator's live mode reads them from the design's params
    (assistant/sim/live_run.py: perception k_confirm, matcher_for, policy max_jump)."""
    from assistant.sim.live_run import matcher_for
    from assistant.sim.run import policy_for
    from calc.params import load_params
    params = load_params(design)
    pol = policy_for(params)
    kc = ((params.raw.get("ai") or {}).get("policy") or {}).get("k_confirm", 2)
    kc = kc.get("v") if isinstance(kc, dict) else kc
    matcher, msrc = matcher_for(params)
    return {"policy": pol, "k_confirm": int(kc), "matcher": matcher, "matcher_src": msrc,
            "max_jump": int(pol.max_jump)}


class LiveLoop:
    def __init__(self, cfg: dict, out=None, *, camera=None, ocr=_DEFAULT, codes=_DEFAULT, client=None,
                 health=_DEFAULT, backend=None, env=None, sleep=time.sleep, camera_module=None):
        self.cfg = cfg
        self.out = resolve_out(out)
        self.env = env
        self.sleep = sleep
        self.proc = procedure(cfg.get("procedure", "WL-2"))
        self.design = cfg.get("design", "lofi")
        self.settings = attributor_settings(self.design)
        cam_cfg = cfg.get("camera") or {}
        recorded = camera.live is False if camera is not None else cam_cfg.get("backend") == "recorded"
        self.clock = SimClock() if recorded else WallClock()
        self.camera = camera if camera is not None else make_camera(cfg, self.clock, module=camera_module)
        self.sync = not self.camera.live
        self.health = make_health(cfg, self.clock, health)
        self.events_buf: list[dict] = []
        self._ocr_arg, self._codes_arg, self._client_arg, self._backend_arg = ocr, codes, client, backend
        gw = (cfg.get("gateway") or {}).get("backend", "mock")
        self.backend_name = backend.name if backend is not None else gw
        self.dryrun = not (self.camera.live and self.backend_name == "gateway")
        self.session = cfg.get("session") or "live-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    # ---- setup
    def _event(self, ev: dict) -> None:
        ev = {"t": round(self.clock(), 3), **ev}
        self.events_buf.append(ev)
        if getattr(self, "events_w", None) is not None:
            self.events_w.json(ev)

    def _make_ocr(self):
        if self._ocr_arg is not _DEFAULT:
            return self._ocr_arg
        if not (self.cfg.get("ocr") or {}).get("enabled", True):
            return None
        try:
            return make_ocr(self.cfg)
        except OcrUnavailable as e:
            self._event({"event": "ocr_unavailable", "error": str(e)})
            self.health.beat("ocr", False, str(e))
            return None

    def _make_codes(self):
        if self._codes_arg is not _DEFAULT:
            return self._codes_arg
        c = self.cfg.get("codes") or {}
        if not c.get("enabled", True):
            return None
        try:
            return CodeReader(c.get("formats") or ("QRCode", "DataMatrix", "Code128"))
        except CodesUnavailable as e:
            self._event({"event": "codes_unavailable", "error": str(e)})
            return None

    def _make_backend(self):
        g = self.cfg.get("gateway") or {}
        self.mock = None
        if self._backend_arg is not None:
            return self._backend_arg
        name = g.get("backend", "mock")
        spacing = g.get("min_spacing_ms")
        if name == "mock":
            from lofi_mock_gateway import MockGateway
            self.mock = MockGateway().start()
            return GatewayBackend(self.mock.url, name="mock", queue_interval_ms="unknown",
                                  min_spacing_s=(spacing or 0.0) / 1000.0)
        if name == "gateway":
            qi = read_queue_interval(g.get("config"))
            return GatewayBackend(g.get("url") or "http://127.0.0.1:8765", name="gateway", queue_interval_ms=qi,
                                  min_spacing_s=None if spacing is None else spacing / 1000.0)
        if name == "console":
            return ConsoleBackend()
        if name == "memory":
            return MemoryBackend()
        raise ValueError(f"unknown gateway.backend {name!r}; mock, gateway, console or memory")

    def _make_dispatcher(self, backend):
        status = status_fn(self.health)
        params = inspect.signature(CueDispatcher.__init__).parameters
        self._sent: set[int] = set()
        self._sent_cv = threading.Condition()

        def on_record(rec):
            self.cues_w.json(rec.as_dict())
            with self._sent_cv:
                self._sent.add(id(rec))
                self._sent_cv.notify_all()

        if status is None:
            self.hooks = "none"
            return CueDispatcher(backend, CueRenderer(), on_record=on_record, on_event=self.events_w.json)
        if "status" in params and "health" in params:
            self.hooks = "dispatcher"
            return CueDispatcher(backend, None, on_record=on_record, on_event=self.events_w.json,
                                 health=self.health, status=status)
        self.hooks = "backend"
        reserve = body_bytes("x" * 64 + "\n") - body_bytes("")
        return CueDispatcher(StatusBackend(backend, self.health, status),
                             CueRenderer(max_lines=MAX_LINES - 2, max_bytes=MAX_POST_BYTES - reserve),
                             on_record=on_record, on_event=self.events_w.json)

    def _wait(self, rec, timeout_s: float = 10.0) -> None:
        if not self.sync or rec is None:
            return
        deadline = time.monotonic() + timeout_s
        with self._sent_cv:
            while id(rec) not in self._sent and time.monotonic() < deadline:
                self._sent_cv.wait(0.05)

    # ---- the run
    def run(self) -> dict:
        cfg, out = self.cfg, self.out
        self.events_w = _Locked(LineWriter(out / "events.jsonl", self.dryrun))
        self.cues_w = _Locked(LineWriter(out / "cues.jsonl", self.dryrun))
        self.reads_w = _Locked(LineWriter(out / "reads.jsonl", self.dryrun))
        self.session_w = _Locked(LineWriter(out / "session.jsonl", self.dryrun))
        for ev in self.events_buf:
            self.events_w.json(ev)
        self.gate = EgressGate.from_config(cfg, out, self.session, self.dryrun, self.clock)
        s = self.settings
        self.checker = ClaudeChecker.from_config(cfg, self.proc, self.gate, self._client_arg, self.env,
                                                 k_confirm=s["k_confirm"], max_jump=s["max_jump"],
                                                 health=self.health, clock=self.clock)
        self.ocr = self._make_ocr()
        self.codes = self._make_codes()
        backend = self._make_backend()
        self.dispatcher = self._make_dispatcher(backend)
        self.engine = Engine(self.proc, s["policy"])
        self.att = Attributor(self.proc, s["matcher"], k_confirm=s["k_confirm"], max_jump=s["max_jump"])
        self.display = _Display(self.engine, self.dispatcher, self._wait, self._log_alert)
        self.alerts, self.gap_alerts = [], []
        self._t_tick = 0.0
        self._last_token = None
        self.tick_s = float((cfg.get("loop") or {}).get("tick_s", 0.5))
        self.labels = [(self.att.E[j], self.att.L[j]) for j in self.att.obj]
        self.header = self._header(backend)
        self.session_w.json(self.header)
        for w in (self.events_w, self.cues_w, self.reads_w):
            w.json(self.header)
        heartbeat, finished, status = None, False, "ok"
        try:
            self._link_check()
            if not self.checker.enabled:
                self.health.beat("cloud", False, self.checker.off_reason)
            self.camera.open()
            self._status_screen(force=True)
            if not self.sync:
                heartbeat = self._start_heartbeat()
            self._pool = ThreadPoolExecutor(max_workers=1) if not self.sync else None
            self._inflight = None
            for o in AttributedSource(self._reads(), self.att):
                self._tick_to(o.t)
                self._observe(o)
            self._tick_to(self._t_tick + float((cfg.get("loop") or {}).get("tail_s", 30.0)))
        except LiveAbort as e:
            status = f"abort: {e}"
            self._event({"event": "abort", "error": str(e)})
        except KeyboardInterrupt:  # the normal way to stop a live run
            status = "interrupted"
            self._event({"event": "interrupted"})
        finally:
            if heartbeat is not None:
                heartbeat.stop()
            if getattr(self, "_pool", None) is not None:
                self._pool.shutdown(wait=True, cancel_futures=True)
            finished = self.dispatcher.close()
            try:
                self.camera.close()
            except Exception as e:  # noqa: BLE001
                self._event({"event": "camera_close_error", "error": f"{type(e).__name__}: {e}"})
            self.gate.close()
            files = self._finish()
        return self._summary(files, finished, status)

    def _header(self, backend) -> dict:
        from lofi_runtime import provenance
        s = self.settings
        started = round(time.time(), 3)
        return {"type": "header", "procedure": self.proc.id, "design": self.design, "session": self.session,
                "started_unix": started,
                "started": dt.datetime.fromtimestamp(started).isoformat(timespec="milliseconds"),
                "runtime": "build/lofi/live/loop.py", **provenance(), "live_sha256": live_sha256(),
                "mode": "recorded" if self.sync else "live", "camera": self.camera.name,
                "ocr": getattr(self.ocr, "name", None), "codes": getattr(self.codes, "format_names", None),
                "cloud": {"enabled": self.checker.enabled, "off_reason": self.checker.off_reason,
                          "model": self.checker.model if self.checker.enabled else None,
                          "poll_s": self.checker.poll_s, "step_done_next": self.checker.step_done_next},
                "egress": {"enabled": self.gate.enabled, "allow_hosts": list(self.gate.allow_hosts)},
                "attributor": {"k_confirm": s["k_confirm"], "matcher": s["matcher"], "matcher_src": s["matcher_src"],
                               "max_jump": s["max_jump"]},
                "backend": backend.name, "status_hooks": self.hooks, "health": type(self.health).__name__,
                "tick_s": float((self.cfg.get("loop") or {}).get("tick_s", 0.5)), "dryrun": self.dryrun,
                "note": NOTE}

    def _link_check(self) -> None:
        url = None
        if self.mock is not None:
            url = self.mock.url
        elif self.backend_name == "gateway":
            url = (self.cfg.get("gateway") or {}).get("url")
        if not url:
            return
        client = GatewayClient(url)
        if hasattr(client, "link"):
            up, detail = client.link()
        else:
            code, _, err = client.status()
            up, detail = code == 200, f"status {code} {err or ''}".strip()
        self.health.beat("g2", up, detail)
        self._event({"event": "g2_link", "up": up, "detail": detail})

    def _start_heartbeat(self):
        try:
            from lofi_health import Heartbeat
        except ImportError:
            return None
        if isinstance(self.health, NullHealth) or not hasattr(self.dispatcher, "repaint"):
            return None
        return Heartbeat(self.dispatcher.repaint).start()

    def _status_screen(self, force: bool = False) -> None:
        """Post the status line alone (or over the current screen) when the token changed."""
        if isinstance(self.health, NullHealth):
            return
        tok = self.health.token()
        if not force and tok == self._last_token:
            return
        self._last_token = tok
        if hasattr(self.dispatcher, "repaint"):
            rec = self.dispatcher.repaint("status")
            self._wait(rec)
        self._event({"event": "status", "token": tok})

    def _log_alert(self, a, gap: bool) -> None:
        d = asdict(a)
        d["alert_type"] = d.pop("type")
        (self.gap_alerts if gap else self.alerts).append(a)
        self.session_w.json({"type": "gap_alert" if gap else "alert", **d})

    def _observe(self, o: Obs) -> None:
        self.session_w.json({"type": "obs", **asdict(o)})
        self.display.observe(o)
        if hasattr(self.health, "position"):
            self.health.position(self.engine.cur, o.t)

    def _tick_to(self, t: float) -> None:
        while self._t_tick <= t:
            self.clock.advance(self._t_tick)
            self.display.tick(self._t_tick)
            self._t_tick += self.tick_s

    def _gap_screens(self, t: float) -> None:
        if not hasattr(self.health, "recovered"):
            return
        try:
            from lofi_health import blind_steps, steps_of
            for iv in self.health.recovered():
                rep = self.health.gap_report(iv, steps_of(self.proc, blind_steps(self.health.timeline, iv[0], iv[1])))
                self._event({"event": "gap", "interval": list(iv[:2]), "channels": list(iv[2]), "steps": rep.steps})
                self.display.show(rep.alerts(t), gap=True)
        except Exception as e:  # noqa: BLE001 - a gap-screen bug must not stop the loop
            self._event({"event": "gap_error", "error": f"{type(e).__name__}: {e}"})

    def _read(self, r, extra: dict | None = None):
        d = asdict(r) if isinstance(r, (Read, Obs)) else dict(r)
        self.reads_w.json({"type": type(r).__name__.lower(), **d, **(extra or {})})
        return r

    # ---- the read generator (runs inside AttributedSource, between engine observations)
    def _reads(self):
        yield self._read(Read(0.0, "start", {}, "session", 0.0))
        inputs = self._inputs()
        last_poll = None
        for frame in self._frames():
            t = frame.t
            while inputs and inputs[0].t <= t:
                r = self._input(inputs.pop(0))
                if r is not None:
                    yield self._read(r)
            self._tick_to(t)
            self.clock.advance(t)
            yield from self._ocr_reads(frame)
            yield from self._code_reads(frame)
            yield from self._cloud_results(t)
            if last_poll is None or t - last_poll >= self.checker.poll_s - 1e-9:
                last_poll = t
                yield from self._poll(frame)
            self._gap_screens(t)
            self._status_screen()
        for item in inputs:
            self._tick_to(item.t)
            self.clock.advance(item.t)
            r = self._input(item)
            if r is not None:
                yield self._read(r)
        yield from self._cloud_results(self.clock(), wait=True)

    def _inputs(self) -> list:
        path = self.cfg.get("inputs")
        if not path:
            return []
        from lofi_cue_inputs import load_inputs
        return load_inputs(path)

    def _input(self, item):
        from lofi_cue_inputs import CommandMapper
        if item.channel == "voice":
            cmd = CommandMapper(self.proc).command(item.text)
        else:
            cmd = "next"
        self._event({"event": "input", "t_in": item.t, "channel": item.channel, "text": item.text, "command": cmd,
                     "att_pos": self.att.pos})
        if cmd in ("next", "confirm"):
            return Read(item.t, "next", {}, item.channel, item.t_cap if item.t_cap is not None else item.t)
        if cmd in ("repeat", "back"):
            self._wait(self.dispatcher.command(cmd))
        return None

    def _frames(self):
        c = self.cfg.get("camera") or {}
        lp = self.cfg.get("loop") or {}
        max_timeouts = int(c.get("max_timeouts", 2))
        max_caps = lp.get("max_captures")
        max_rt = lp.get("max_runtime_s")
        period = float(c.get("period_s", 0.0) or 0.0)
        captures, timeouts = 0, 0
        restart = self._restarter()
        while True:
            if max_caps is not None and captures >= int(max_caps):
                return
            if max_rt is not None and self.clock() >= float(max_rt):
                return
            t0 = time.monotonic()
            captures += 1
            try:
                frame = self.camera.capture()
            except CameraTimeout as e:
                timeouts += 1
                self.health.beat("camera", False, f"timeout: {e}")
                self._event({"event": "camera_timeout", "error": str(e), "in_a_row": timeouts})
                if timeouts >= max_timeouts:
                    timeouts = 0
                    self._restart(restart)
                self._status_screen()
                continue
            if frame is None:
                return
            timeouts = 0
            self.clock.advance(frame.t)
            self.health.beat("camera", True, frame.source)
            yield frame
            if period > 0 and self.camera.live:
                rest = period - (time.monotonic() - t0)
                if rest > 0:
                    self.sleep(rest)

    def _restarter(self):
        cam = self.camera
        c = self.cfg.get("camera") or {}
        try:
            from lofi_health import CameraRestart
        except ImportError:
            return None
        return CameraRestart(cam.stop, cam.start, cam.probe, flush=getattr(cam, "flush", None),
                             close=getattr(cam, "close", None), reopen=getattr(cam, "reopen", None),
                             health=None if isinstance(self.health, NullHealth) else self.health,
                             wait_s=float(c.get("restart_wait_s", 6.0)), sleep=self.sleep)

    def _restart(self, restart) -> None:
        if restart is None:  # no lofi_health: stop, wait, start
            self._event({"event": "camera_restart", "how": "stop-start"})
            self.camera.stop()
            self.sleep(float((self.cfg.get("camera") or {}).get("restart_wait_s", 6.0)))
            self.camera.start()
            return
        if not restart.due():
            return
        res = restart.recover()
        self._event({"event": "camera_restart", "ok": res.ok, "attempts": res.attempts, "hung": res.hung,
                     "escalate": res.escalate, "log": res.log})
        if res.escalate == "process":
            raise LiveAbort(f"camera restart step {res.hung} hung; process restart needed")

    def _fits_label(self, text: str) -> bool:
        m = self.settings["matcher"]
        return any(match(text, e, lk, m) or (lk and match(text, lk, e, m)) for e, lk in self.labels)

    def _ocr_reads(self, frame):
        if self.ocr is None:
            return
        t0 = time.monotonic()
        try:
            lines = self.ocr.read(frame, stop=self._fits_label)
        except Exception as e:  # noqa: BLE001 - an OCR failure is a health event, not a crash
            self.health.beat("ocr", False, f"{type(e).__name__}: {e}")
            self._event({"event": "ocr_error", "frame": frame.source, "error": f"{type(e).__name__}: {e}"})
            return
        self.health.beat("ocr", True, f"{len(lines)} lines")
        ms = round((time.monotonic() - t0) * 1e3, 1)
        for ln in lines:
            yield self._read(Read(frame.t, "label", {"text": ln.text}, "text", frame.t_cap, ln.conf),
                             {"frame": frame.source, "box": ln.box, "dist_px": ln.dist_px, "ocr_ms": ms})

    def _code_reads(self, frame):
        if self.codes is None:
            return
        try:
            codes = self.codes.read(frame.window)
        except Exception as e:  # noqa: BLE001
            self._event({"event": "codes_error", "frame": frame.source, "error": f"{type(e).__name__}: {e}"})
            return
        for c in codes:
            yield self._read(Read(frame.t, "label", {"text": c.text}, "barcode", frame.t_cap),
                             {"frame": frame.source, "format": c.format})

    def _poll(self, frame):
        if not self.checker.enabled:
            self.health.beat("cloud", False, self.checker.off_reason)
            return
        payload, checks = self.checker.plan(self.att)
        if not checks:
            return
        img = frame.crop if payload == "crop" else frame.small
        if self.sync:
            res = self.checker.ask(img, payload, checks, frame.t, frame.t_cap)
            yield from self._use(res)
        elif self._inflight is None:
            self._inflight = self._pool.submit(self.checker.ask, img, payload, checks, frame.t, frame.t_cap)

    def _cloud_results(self, t: float, wait: bool = False):
        f = getattr(self, "_inflight", None)
        if f is None or not (wait or f.done()):
            return
        self._inflight = None
        res = f.result()
        res.t = max(float(t), res.t)  # reads go in at the time the answer arrived (non-decreasing times)
        yield from self._use(res)

    def _use(self, res):
        self._event({"event": "cloud", **{k: v for k, v in res.as_dict().items() if k != "usage"},
                     "usage": res.usage})
        for r in self.checker.reads(res, self.att):
            yield self._read(r, {"cloud": True})

    # ---- output
    def _finish(self) -> list[str]:
        files = ["session.jsonl", "cues.jsonl", "events.jsonl", "reads.jsonl", f"{self.session}.vlm.jsonl",
                 "health.jsonl"]
        snap = self.health.snapshot() if hasattr(self.health, "snapshot") else {"token": self.health.token()}
        with LineWriter(self.out / "health.jsonl", self.dryrun) as w:
            w.json(self.header)
            w.json({"type": "snapshot", **snap})
            for a, b, ch in self.health.blind_intervals():
                w.json({"type": "blind_interval", "start_s": a, "end_s": b, "channels": list(ch)})
        for w in (self.session_w, self.cues_w, self.events_w, self.reads_w):
            w.close()
        if self.mock is not None:
            self.mock.write_log(self.out / "mock_gateway.jsonl")
            self.mock.stop()
            files.append("mock_gateway.jsonl")
        return files

    def _summary(self, files, finished: bool, status: str) -> dict:
        recs = sorted(self.dispatcher.records, key=lambda r: r.seq)
        return {"out": str(self.out), "files": files, "session": self.session, "procedure": self.proc.id,
                "mode": "recorded" if self.sync else "live", "status": status, "backend": self.backend_name,
                "alerts": len(self.alerts), "gap_alerts": len(self.gap_alerts), "posts": len(recs),
                "accepted": sum(r.accepted for r in recs), "sender_finished": finished,
                "cloud": {"enabled": self.checker.enabled, "off_reason": self.checker.off_reason,
                          "calls": self.checker.calls, "failures": self.checker.failures,
                          "requests_logged": self.gate.requests},
                "token": self.health.token(), "att_pos": self.att.pos, "engine_cur": self.engine.cur,
                "dryrun": self.dryrun}


def run_live(cfg: dict, out=None, **kw) -> dict:
    """Build a LiveLoop from a config dict and run it (keyword arguments as LiveLoop)."""
    return LiveLoop(cfg, out, **kw).run()


def run_from_args(a) -> int:
    """lofi_runtime --live entry: load the config (with --frames / --inputs / --backend overrides), run, print."""
    over: dict = {}
    if getattr(a, "frames", None):
        over["camera"] = {"backend": "recorded", "frames": str(Path(a.frames).resolve())}
    if getattr(a, "inputs", None):
        over["inputs"] = str(Path(a.inputs).resolve())
    if getattr(a, "dry_run", False):
        over.setdefault("gateway", {})["backend"] = "mock"
    cfg = live_config.load(a.config, over)
    try:
        s = run_live(cfg, a.out)
    except (CameraUnavailable, OcrUnavailable, ValueError, FileNotFoundError) as e:
        import sys
        print(f"lofi_runtime --live: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    tag = "DRYRUN " if s["dryrun"] else ""
    print(f"{tag}live run of {s['procedure']} ({s['mode']}) via {s['backend']}: {s['alerts']} alerts, {s['posts']} "
          f"posts ({s['accepted']} accepted); cloud {'on' if s['cloud']['enabled'] else 'off: ' + str(s['cloud']['off_reason'])}, "
          f"{s['cloud']['calls']} calls; status {s['token'] or '-'}; {s['status']}")
    print(f"wrote {', '.join(s['files'])} in {s['out']}")
    if s["status"].startswith("abort"):
        return 3
    return 0 if s["sender_finished"] and s["accepted"] == s["posts"] else 1


__all__ = ["LiveLoop", "run_live", "run_from_args", "NullHealth", "MemoryBackend", "SimClock", "WallClock",
           "CHECK_KINDS", "LiveAbort"]
