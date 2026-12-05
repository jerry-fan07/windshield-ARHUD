"""Display backends for the LoFi runtime: the Pi-hosted men-g2-ble-gateway (B-11 gateway half), a console, and the
same HTTP client pointed at the in-process mock (lofi_mock_gateway.py).

The gateway (gpsnmeajp/men-g2-ble-gateway, MIT; read at commit ea00f2b56754368946d7cb53ff4f8c43b17745c8):
- runs as its own process (Python 3.11+, aiohttp, bleak), so this runtime speaks HTTP to it with urllib;
- default base URL http://127.0.0.1:8765 (API.md 1. Overview). The server binds 0.0.0.0 by default with auth off,
  so on the Pi start it with `--host 127.0.0.1`;
- POST /api/display {"text": ...} is the fast text path; the reply is {"accepted": true, "mode": "fast_text",
  "queued": true}. queued means enqueued, NOT drawn: the queue keeps only the newest pending text per container,
  drains every ble.text_queue_interval_ms (default 100; data/g2-display-path.yaml#g2path-men-g2-ble-gateway
  .text_queue_interval_ms), and text identical to the screen is not sent at all but still answers queued: true;
- errors: {"accepted": false, "error": ...} with 400 (validation, bad JSON), 401 (key), 500 (runtime, e.g. "cannot
  send to disconnected G2 lens: right");
- GET /api/status reports glasses.phase and glasses.ready; it does not report text_queue_interval_ms, so the
  runtime reads ble.text_queue_interval_ms from the gateway's config YAML (--gateway-config) or logs 'unknown';
- optional key: X-API-Key header (or Authorization: Bearer), read here from G2_GATEWAY_API_KEY.

Timing words. The record fields are wall-clock times of this host (time.time()): render call, POST send, HTTP
response. They are software overhead to an HTTP reply. They are not display latency and never a G2 latency: the
gateway exposes no draw or ack event, so M1 needs the POST-call timestamp plus a photodiode or video (design.md M1).

Pacing. Two POSTs inside one drain interval would overwrite the first. The dispatcher therefore spaces POSTs at least
SPACING_FACTOR x the queue interval apart on the gateway backend (no spacing on the mock or console), except for an
ALERT, which is sent at once: the renderer keeps held ALERT and ASK blocks on every later screen, so an ALERT screen
replaces a pending one without losing an ALERT or ASK, and an ALERT is what R-AI-1 times. The engine loop never waits
for the network: submit() renders and enqueues, and a worker thread sends.

Latency accounting. The spacing wait happens BEFORE t_send_unix. It adds up to SPACING_FACTOR x interval (200 ms at
the default 100 ms) to a non-ALERT cue that follows another within that time, on top of the gateway's own 0-100 ms
queue wait. Neither is in any latency.fast leaf or in the 583/633 ms gateway figures
(data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch). For R-AI-1, time a cue from t_render_unix (the
engine emit), and report t_send_unix separately (design.md M1 times "From the host timestamp of `POST /api/display`").
t_send_unix is the first attempt; after a retry the text that reached the gateway left at t_send_final_unix, and
attempt_log holds every attempt.

Proxies. The client never uses an HTTP proxy (urllib's default opener follows http_proxy, so with a site proxy set
and no no_proxy entry every cue POST to the loopback gateway would go to the proxy, or off the host).

Health (critique c005 #2; lofi_health.py). Both hooks are optional and off by default, so without them the dispatcher
posts and logs exactly as before:
- health: an object with beat(name, ok, detail) (lofi_health.HealthMonitor). Every POST result is reported as
  beat('gateway', accepted, detail); so are a backend exception and a cue dropped from a full send queue (both
  ok=False). Failed POSTs are counted (post_failures, consecutive_failures) and the post_failed event carries both.
- status: a callable returning the status line (HealthMonitor.status_line). It is put on top of the text at send
  time, never into the renderer's history, so 'repeat' and 'back' show the current token. The default renderer then
  leaves lofi_health.STATUS_LINES lines and STATUS_BYTES bytes for it; a status line that would still break the
  line or byte limit, or the guard, is left off that post and logged ('status_skipped').
- repaint() re-posts the current screen (kind 'heartbeat') so a fresh status line and heartbeat glyph reach the lens
  between cues (lofi_health.Heartbeat calls it). It is skipped while a cue is waiting to be sent.
- GatewayClient.link() reads GET /api/status: the glasses link is up only if glasses.ready is true and glasses.phase
  is 'ready' (men-g2-ble-gateway mentraos/g2/state.py phases at ea00f2b). glasses.last_error is not used: the gateway
  clears it only 15 s after READY (client.py LAST_ERROR_CLEAR_DELAY_SEC; scout 2, 2026-12-05).
"""
from __future__ import annotations

import json
import os
import queue
import sys
import threading
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

from assistant import guard
from lofi_cue_render import CueRenderer, Rendered, body_bytes

DEFAULT_URL = "http://127.0.0.1:8765"  # men-g2-ble-gateway API.md "Default base URL" (commit ea00f2b)
DISPLAY_PATH = "/api/display"
STATUS_PATH = "/api/status"
API_KEY_ENV = "G2_GATEWAY_API_KEY"
DEFAULT_QUEUE_INTERVAL_MS = 100  # data/g2-display-path.yaml#g2path-men-g2-ble-gateway.text_queue_interval_ms

ENGINE_BUDGET_S = 0.050  # ASSUMED: replace with M1/M2 logs. Longest the engine loop may spend handing off one cue.
POST_TIMEOUT_S = 0.5  # ASSUMED: replace with M1 logs (the first POST after connect waits for a create-page write)
POST_RETRIES = 2  # ASSUMED: bounded retries on connection errors, timeouts and HTTP 5xx; never on 4xx
RETRY_BACKOFF_S = 0.05  # ASSUMED
SPACING_FACTOR = 2.0  # ASSUMED: one drain interval + the BLE write + the one resend; replace with M1 logs
QUEUE_MAX = 256  # cues waiting for the worker; a full queue drops the cue (logged), it never blocks the engine


def read_queue_interval(config_path: str | os.PathLike | None) -> int | str:
    """ble.text_queue_interval_ms from the gateway's config YAML (config/gateway.yaml by default, relative to the
    gateway's working directory), or 'unknown'. The gateway itself only applies int() to it (gateway_config.py)."""
    if not config_path:
        return "unknown"
    try:
        data = yaml.safe_load(Path(config_path).read_text(encoding="utf-8")) or {}
        v = (data.get("ble") or {}).get("text_queue_interval_ms")
        return int(v) if v is not None else DEFAULT_QUEUE_INTERVAL_MS  # key absent: the gateway uses its default
    except (OSError, ValueError, TypeError, AttributeError, yaml.YAMLError):
        return "unknown"


@dataclass
class PostResult:
    status: int | None = None          # HTTP status of the final attempt (None: no reply)
    body: dict | None = None           # parsed JSON reply
    error: str | None = None
    attempts: int = 0
    t_send_unix: float | None = None   # wall time just before the first attempt
    t_response_unix: float | None = None  # wall time the final reply (or failure) came back
    attempt_log: list = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return bool(self.status == 200 and isinstance(self.body, dict) and self.body.get("accepted") is True)

    @property
    def queued(self):
        return self.body.get("queued") if isinstance(self.body, dict) else None


class GatewayClient:
    def __init__(self, url: str = DEFAULT_URL, timeout_s: float = POST_TIMEOUT_S, retries: int = POST_RETRIES,
                 backoff_s: float = RETRY_BACKOFF_S, api_key: str | None = None):
        self.url = url.rstrip("/")
        self.timeout_s, self.retries, self.backoff_s = timeout_s, retries, backoff_s
        self.api_key = api_key if api_key is not None else os.environ.get(API_KEY_ENV) or None
        # direct connections only: ignore http_proxy / https_proxy (see the module docstring, "Proxies")
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _headers(self, extra: dict | None = None) -> dict:
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["X-API-Key"] = self.api_key
        h.update(extra or {})
        return h

    def _once(self, req) -> tuple[int | None, dict | None, str | None]:
        try:
            with self._opener.open(req, timeout=self.timeout_s) as r:
                raw = r.read()
                return r.status, _json(raw), None
        except urllib.error.HTTPError as e:
            raw = e.read() if hasattr(e, "read") else b""
            body = _json(raw)
            return e.code, body, (body or {}).get("error") if isinstance(body, dict) else f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, OSError, ConnectionError) as e:
            return None, None, f"{type(e).__name__}: {getattr(e, 'reason', e)}"

    def post_json(self, path: str, payload: dict, headers: dict | None = None) -> PostResult:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        res = PostResult(t_send_unix=time.time())
        for attempt in range(self.retries + 1):
            req = urllib.request.Request(self.url + path, data=data, method="POST", headers=self._headers(headers))
            t0 = time.time()
            status, body, err = self._once(req)
            res.attempts = attempt + 1
            res.status, res.body, res.error = status, body, err
            res.attempt_log.append({"t_send_unix": t0, "t_reply_unix": time.time(), "status": status, "error": err})
            if status is not None and status < 500:
                break  # 2xx done; 4xx is a request problem a retry cannot fix
            if attempt < self.retries:
                time.sleep(self.backoff_s)
        res.t_response_unix = time.time()
        return res

    def post_display(self, text: str, seq: int | None = None) -> PostResult:
        extra = {"X-Cue-Seq": str(seq)} if seq is not None else None  # ignored by the gateway; the mock records it
        return self.post_json(DISPLAY_PATH, {"text": text}, extra)

    def status(self) -> tuple[int | None, dict | None, str | None]:
        req = urllib.request.Request(self.url + STATUS_PATH, method="GET", headers=self._headers())
        return self._once(req)

    def link(self) -> tuple[bool, str]:
        """(up, detail) of the glasses link from GET /api/status, for HealthMonitor.beat('g2', up, detail)."""
        return link_state(*self.status())


def link_state(code: int | None, body: dict | None, err: str | None) -> tuple[bool, str]:
    """Up only if the status call answered 200 with glasses.ready true and glasses.phase 'ready'."""
    if code is None:
        return False, f"gateway unreachable: {err}"
    glasses = body.get("glasses") if isinstance(body, dict) else None
    if code != 200 or not isinstance(glasses, dict):
        return False, f"status HTTP {code}: {err or 'no glasses object'}"
    phase = glasses.get("phase")
    if glasses.get("ready") is True and phase == "ready":
        return True, "ready"
    return False, f"glasses not ready (phase {phase})"


def _json(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8")) if raw else None
    except (ValueError, UnicodeDecodeError):
        return None


# ---------------------------------------------------------------------------------------------------- backends
class Backend:
    name = "backend"
    queue_interval_ms: int | str = "unknown"
    min_spacing_s: float = 0.0

    def send(self, text: str, seq: int | None = None) -> PostResult:  # pragma: no cover - interface
        raise NotImplementedError


class GatewayBackend(Backend):
    """POST /api/display on a men-g2-ble-gateway (or on the mock, which speaks the same API)."""

    def __init__(self, url: str = DEFAULT_URL, name: str = "gateway", queue_interval_ms: int | str = "unknown",
                 min_spacing_s: float | None = None, client: GatewayClient | None = None):
        self.name = name
        self.client = client or GatewayClient(url)
        self.queue_interval_ms = queue_interval_ms
        if min_spacing_s is None:
            qi = queue_interval_ms if isinstance(queue_interval_ms, int) else DEFAULT_QUEUE_INTERVAL_MS
            min_spacing_s = SPACING_FACTOR * qi / 1000.0
        self.min_spacing_s = float(min_spacing_s)

    def send(self, text: str, seq: int | None = None) -> PostResult:
        return self.client.post_display(text, seq)


class ConsoleBackend(Backend):
    """Prints each screen; for a desk run without glasses or gateway."""
    name = "console"

    def __init__(self, stream=None):
        self.stream = stream or sys.stdout

    def send(self, text: str, seq: int | None = None) -> PostResult:
        t = time.time()
        bar = "-" * 33
        print(f"{bar} cue {seq}\n{text}\n{bar}", file=self.stream, flush=True)
        return PostResult(status=200, body={"accepted": True, "mode": "console", "queued": False}, attempts=1,
                          t_send_unix=t, t_response_unix=time.time())


# ---------------------------------------------------------------------------------------------------- dispatcher
@dataclass
class CueRecord:
    seq: int
    kind: str                      # 'alert' | 'repeat' | 'back' | 'hello' | 'heartbeat'
    t: float | None                # engine time (s since the procedure started); None for commands
    level: str = ""
    type: str = ""
    step: str = ""
    backend: str = ""
    queue_interval_ms: int | str = "unknown"
    t_render_unix: float | None = None
    t_enqueued_unix: float | None = None
    t_send_unix: float | None = None       # the first attempt (after any spacing wait)
    t_send_final_unix: float | None = None  # the attempt whose reply is logged (differs only after a retry)
    t_response_unix: float | None = None
    http_status: int | None = None
    response: dict | None = None
    accepted: bool = False
    queued: object = None
    attempts: int = 0
    error: str | None = None
    text: str = ""
    text_bytes: int = 0
    body_bytes: int = 0
    shown: list = field(default_factory=list)
    truncated: bool = False
    glyphs_replaced: list = field(default_factory=list)
    guard: list = field(default_factory=list)
    dropped: list = field(default_factory=list)   # held ALERT/ASK blocks in their hold window not on this screen
    merged: list = field(default_factory=list)    # earlier ASK seqs merged into this cue's block
    attempt_log: list = field(default_factory=list)
    spacing_wait_s: float = 0.0
    engine_handoff_s: float = 0.0
    status: str = ""                # the status line put on top of `text` at send time ('' without a status hook)

    def as_dict(self) -> dict:
        d = asdict(self)
        d["record"] = "cue"
        return d


class CueDispatcher:
    """Render on the engine thread, send on a worker thread, log one record per cue in send order."""

    def __init__(self, backend: Backend, renderer: CueRenderer | None = None, on_record=None, on_event=None,
                 budget_s: float = ENGINE_BUDGET_S, queue_max: int = QUEUE_MAX, health=None, status=None):
        self.backend = backend
        self.health = health    # beat(name, ok, detail); None: no hook (module docstring, Health)
        self._status = status   # () -> status line; None: no status line
        if status is not None:
            from lofi_health import renderer_limits
            lim = renderer_limits()
            if renderer is None:
                renderer = CueRenderer(**lim)
            elif renderer.max_lines > lim["max_lines"] or renderer.max_bytes > lim["max_bytes"]:
                raise ValueError(f"with a status line the renderer must leave room for it: max_lines <= "
                                 f"{lim['max_lines']}, max_bytes <= {lim['max_bytes']} (lofi_health.renderer_limits)")
        self.renderer = renderer or CueRenderer()
        self._on_record = on_record or (lambda rec: None)
        self._on_event = on_event or (lambda ev: None)
        self.budget_s = budget_s
        self.post_failures = 0          # failed POSTs (not accepted, or the backend raised)
        self.consecutive_failures = 0   # failed POSTs since the last accepted one
        self.queue_drops = 0            # cues dropped because the send queue was full
        self.records: list[CueRecord] = []
        self._q: queue.Queue = queue.Queue(maxsize=queue_max)
        self._last_send = 0.0
        self._lock = threading.Lock()
        self._render_lock = threading.Lock()  # the renderer is shared with repaint() on a heartbeat thread
        self._worker = threading.Thread(target=self._run, name="lofi-cue-sender", daemon=True)
        self._worker.start()

    def on_event(self, ev: dict) -> None:
        with self._lock:  # called from the engine thread and the worker
            self._on_event(ev)

    # ---- engine side (must stay within budget_s)
    def submit(self, alert) -> CueRecord:
        t0 = time.time()
        with self._render_lock:
            r: Rendered = self.renderer.render(alert)
        rec = CueRecord(seq=r.seq, kind="alert", t=float(alert.t), level=alert.level, type=alert.type,
                        step=alert.step, backend=self.backend.name, queue_interval_ms=self.backend.queue_interval_ms,
                        t_render_unix=t0, text=r.text, text_bytes=r.text_bytes, body_bytes=r.body_bytes,
                        shown=r.shown, truncated=r.truncated, glyphs_replaced=r.glyphs_replaced,
                        guard=r.guard_events, dropped=r.dropped, merged=r.merged)
        for ev in r.guard_events:
            self.on_event({"event": "guard", "seq": r.seq, "t": float(alert.t), "level": alert.level,
                           "type": alert.type, "step": alert.step, **ev})
        if r.dropped:  # never silent: a held ALERT/ASK that did not make this screen (renderer docstring)
            self.on_event({"event": "held_block_dropped", "seq": r.seq, "t": float(alert.t), "dropped": r.dropped})
        self._enqueue(rec, t0)
        return rec

    def command(self, kind: str) -> CueRecord | None:
        """'repeat' re-posts the current screen, 'back' the previous one (no engine effect)."""
        t0 = time.time()
        with self._render_lock:
            text = self.renderer.screen(0 if kind == "repeat" else 1)
            if text is None:
                return None
            seq = self.renderer.reserve_seq()
        rec = CueRecord(seq=seq, kind=kind, t=None, backend=self.backend.name,
                        queue_interval_ms=self.backend.queue_interval_ms, t_render_unix=t0, text=text,
                        text_bytes=len(text.encode("utf-8")), body_bytes=body_bytes(text))
        self._enqueue(rec, t0)
        return rec

    def repaint(self, kind: str = "heartbeat") -> CueRecord | None:
        """Re-post the current screen so a fresh status line and glyph reach the lens (no engine effect, not added to
        the renderer's history). None if a cue is waiting to be sent (it carries the status) or there is nothing to
        show."""
        if self._q.qsize():
            return None
        t0 = time.time()
        with self._render_lock:
            text = self.renderer.screen(0) or ""
            if not text and self._status is None:
                return None
            seq = self.renderer.reserve_seq()
        rec = CueRecord(seq=seq, kind=kind, t=None, backend=self.backend.name,
                        queue_interval_ms=self.backend.queue_interval_ms, t_render_unix=t0, text=text,
                        text_bytes=len(text.encode("utf-8")), body_bytes=body_bytes(text))
        self._enqueue(rec, t0)
        return rec

    def _enqueue(self, rec: CueRecord, t0: float) -> None:
        rec.t_enqueued_unix = time.time()
        try:
            self._q.put_nowait(rec)
        except queue.Full:
            rec.error = "dropped: send queue full"
            self.queue_drops += 1
            self._beat(False, rec.error)
            self._finish(rec)
        rec.engine_handoff_s = time.time() - t0
        if rec.engine_handoff_s > self.budget_s:
            self.on_event({"event": "budget_overrun", "seq": rec.seq, "handoff_s": rec.engine_handoff_s,
                           "budget_s": self.budget_s})

    # ---- worker side
    def _run(self):
        while True:
            rec = self._q.get()
            if rec is None:
                self._q.task_done()
                return
            try:
                wait = self._last_send + self.backend.min_spacing_s - time.time()
                if wait > 0 and rec.level != "ALERT":  # an ALERT is never held back (module docstring, Pacing)
                    time.sleep(wait)
                    rec.spacing_wait_s = wait
                if self._status is not None:
                    self._apply_status(rec)
                res = self.backend.send(rec.text, rec.seq)
                self._last_send = time.time()
                rec.t_send_unix, rec.t_response_unix = res.t_send_unix, res.t_response_unix
                rec.attempt_log = list(res.attempt_log)
                rec.t_send_final_unix = res.attempt_log[-1]["t_send_unix"] if res.attempt_log else res.t_send_unix
                rec.http_status, rec.response, rec.error = res.status, res.body, res.error
                rec.accepted, rec.queued, rec.attempts = res.accepted, res.queued, res.attempts
                self._count(res.accepted)
                if not res.accepted:
                    self.on_event({"event": "post_failed", "seq": rec.seq, "status": res.status, "error": res.error,
                                   "attempts": res.attempts, "consecutive": self.consecutive_failures,
                                   "failed_total": self.post_failures})
                self._beat(res.accepted, "accepted" if res.accepted else
                           f"HTTP {res.status}: {res.error}" if res.status is not None else str(res.error))
            except Exception as e:  # a backend bug must not kill the sender
                rec.error = f"{type(e).__name__}: {e}"
                rec.t_response_unix = time.time()
                self._count(False)
                self.on_event({"event": "post_failed", "seq": rec.seq, "status": None, "error": rec.error,
                               "attempts": rec.attempts, "consecutive": self.consecutive_failures,
                               "failed_total": self.post_failures})
                self._beat(False, rec.error)
            self._finish(rec)
            self._q.task_done()

    def _count(self, accepted: bool) -> None:
        if accepted:
            self.consecutive_failures = 0
        else:
            self.post_failures += 1
            self.consecutive_failures += 1

    def _beat(self, ok: bool, detail: str) -> None:
        """Report to the health hook; a hook error is logged, never raised into the sender."""
        if self.health is None:
            return
        try:
            self.health.beat("gateway", ok, detail)
        except Exception as e:  # noqa: BLE001
            self.on_event({"event": "health_hook_error", "error": f"{type(e).__name__}: {e}"})

    def _apply_status(self, rec: CueRecord) -> None:
        """Put the status line on top of rec.text (module docstring, Health). Left off, with a 'status_skipped'
        event, if the result would break the line or byte limit or the guard."""
        from lofi_cue_render import MAX_LINES, MAX_POST_BYTES
        from lofi_health import text_lines
        try:
            line = str(self._status() or "").replace("\n", " ").strip()
        except Exception as e:  # noqa: BLE001
            self.on_event({"event": "status_skipped", "seq": rec.seq, "reason": f"{type(e).__name__}: {e}"})
            return
        if not line:
            return
        text = f"{line}\n{rec.text}" if rec.text else line
        reason = None
        if text_lines(text) > MAX_LINES:
            reason = "lines"
        elif body_bytes(text) > MAX_POST_BYTES:
            reason = "bytes"
        elif guard.check(text):
            reason = "guard"
        if reason:
            self.on_event({"event": "status_skipped", "seq": rec.seq, "reason": reason, "status": line})
            return
        rec.status, rec.text = line, text
        rec.text_bytes, rec.body_bytes = len(text.encode("utf-8")), body_bytes(text)

    def _finish(self, rec: CueRecord):
        with self._lock:
            self.records.append(rec)
            self._on_record(rec)

    def close(self, timeout_s: float = 30.0) -> bool:
        """Send what is queued, then stop the worker. False if it did not finish in time."""
        deadline = time.time() + timeout_s
        while self._q.unfinished_tasks and time.time() < deadline:
            time.sleep(0.005)
        self._q.put(None)
        self._worker.join(max(0.0, deadline - time.time()) + 0.1)
        return not self._worker.is_alive()
