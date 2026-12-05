"""Health of the LoFi live loop (build/lofi/runtime/lofi_health.py; critique c005 #2): status token, heartbeat glyph,
camera restart, gap screen after an outage, checkpoint and resume. No hardware, no network (the gateway tests use the
loopback mock), a fake clock wherever time matters."""
from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from dataclasses import asdict
from pathlib import Path

import pytest

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
RUNTIME = LOFI / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import lofi_g2_gateway as G  # noqa: E402
import lofi_health as H  # noqa: E402
from lofi_cue_render import MAX_LINES, MAX_POST_BYTES, CueRenderer, body_bytes, to_drawable  # noqa: E402
from lofi_mock_gateway import MockGateway  # noqa: E402
from assistant import guard  # noqa: E402
from assistant.engine import Engine, GateOptions  # noqa: E402
from assistant.events import Alert, Obs  # noqa: E402
from assistant.procedure import load, load_all  # noqa: E402

WALL0 = 1_765_000_000.0


class FakeClock:
    def __init__(self, t: float = 1000.0):
        self.t = t

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += dt

    sleep = advance


def monitor(clk: FakeClock, **kw) -> H.HealthMonitor:
    return H.HealthMonitor(clock=clk, wall=lambda: WALL0, **kw)


def procs() -> dict:
    out = {p.id: p for p in load_all()}
    for f in sorted((ARGLASSES / "assistant" / "procedures" / "real").glob("*.yaml")):
        p = load(f)
        out[p.id] = p
    return out


def wait_records(d: G.CueDispatcher, n: int, timeout_s: float = 5.0) -> None:
    deadline = time.time() + timeout_s
    while len(d.records) < n and time.time() < deadline:
        time.sleep(0.002)
    assert len(d.records) >= n, f"only {len(d.records)} of {n} cues sent"


# ---------------------------------------------------------------------------------------------- the stalled camera
class FakeCamera:
    """Frames every `period` s of fake time until stalled. A stalled capture with a numeric wait advances the clock
    by the wait and raises TimeoutError, as Picamera2 does when libcamera's frontend timeout cancels the requests."""

    def __init__(self, clk: FakeClock, period: float = 0.1):
        self.clk, self.period, self.stalled = clk, period, False

    def capture(self, wait: float = 2.0):
        if self.stalled:
            self.clk.advance(wait)
            raise TimeoutError("capture timed out")
        self.clk.advance(self.period)
        return object()


def test_a_stalled_camera_puts_no_cam_in_the_token_within_3_s():
    assert H.STALE_S == 3.0  # ASSUMED (critique c005 R-SAF-5, "within 3 s (ASSUMED ...)"); named so a change shows
    clk = FakeClock()
    h = monitor(clk)
    cam = FakeCamera(clk)
    while clk.t < 1010.0:  # 10 s of good frames
        cam.capture()
        h.beat("camera", True)
        h.beat("ocr", True)
    assert h.token() == "ON"
    last_ok = clk.t
    # 1) a capture that hangs with no wait: no beat at all; the stale timer alone shows the loss
    cam.stalled = True
    clk.advance(2.999)
    assert h.token() == "ON"
    clk.advance(0.001)
    assert h.token() == "NO CAM" and clk.t - last_ok <= 3.0
    (ep,) = [o for o in h.open_outages() if o["channel"] == "camera"]
    assert ep["start_s"] == last_ok and ep["end_s"] is None  # the blind time starts at the last good frame
    # 2) a capture with a numeric wait: the timeout beat shows it at 2 s
    clk2 = FakeClock()
    h2 = monitor(clk2)
    cam2 = FakeCamera(clk2)
    cam2.capture()
    h2.beat("camera", True)
    h2.beat("ocr", True)
    t_ok = clk2.t
    cam2.stalled = True
    with pytest.raises(TimeoutError) as e:
        cam2.capture(wait=2.0)
    h2.beat("camera", False, f"capture {type(e.value).__name__}")
    assert h2.token() == "NO CAM" and clk2.t - t_ok == pytest.approx(2.0)


def test_a_stalled_camera_reaches_the_mock_gateway_through_the_heartbeat():
    """The same path in real time, scaled down (stale_s 0.3 s, heartbeat 0.05 s): the main loop is blocked, the
    heartbeat thread repaints, and the status line on the mock flips to NO CAM while its glyph keeps moving (the
    screen itself is live)."""
    stale = 0.3
    h = H.HealthMonitor(stale_s=stale)
    with MockGateway() as m:
        d = G.CueDispatcher(G.GatewayBackend(m.url, name="mock", min_spacing_s=0), health=h, status=h.status_line)
        d.submit(Alert(1.0, "CUE", "info", "t1", "Transfer 100 uL stock to S1"))
        deadline = time.monotonic() + 5.0
        while not d.records and time.monotonic() < deadline:  # frames keep coming until the cue is sent
            h.beat("camera", True)
            h.beat("ocr", True)
            time.sleep(0.005)
        h.beat("camera", True)
        h.beat("ocr", True)
        t_stall = time.monotonic()  # the main loop blocks here: no more beats
        hb = H.Heartbeat(d.repaint, period_s=0.05).start()
        seen = None
        while time.monotonic() - t_stall < 5.0:
            bodies = [json.loads(r["body"])["text"] for r in m.display_requests()]
            if any(b.startswith("NO CAM") for b in bodies):
                seen = time.monotonic() - t_stall
                break
            time.sleep(0.01)
        time.sleep(0.4)
        hb.stop()
        assert d.close()
        bodies = [json.loads(r["body"])["text"] for r in m.display_requests()]
    assert seen is not None and stale - 0.05 < seen < stale + 2.0  # loose upper bound: a loaded test host
    assert bodies[0].startswith("ON ") and bodies[0].endswith("\nCUE: Transfer 100 uL stock to S1")
    no_cam = [b for b in bodies if b.startswith("NO CAM")]
    assert len(no_cam) >= 2 and len({b.split("\n")[0] for b in no_cam}) > 1  # each repaint POST is a beat
    assert all(b.endswith("CUE: Transfer 100 uL stock to S1") for b in no_cam)
    assert any(r.kind == "heartbeat" for r in d.records)
    assert d.renderer.history == ["CUE: Transfer 100 uL stock to S1"]  # heartbeats do not enter the history


# ---------------------------------------------------------------------------------------------- failed POSTs, gap
def test_three_failed_posts_then_recovery_give_the_gap_screen_listing_the_interval():
    clk = FakeClock(1000.0)
    h = monitor(clk, watch=())  # camera and OCR are not part of this test
    proc = procs()["WL-2"]
    events = []
    with MockGateway(fail_first=3) as m:
        client = G.GatewayClient(m.url, retries=0, backoff_s=0.0)
        d = G.CueDispatcher(G.GatewayBackend(m.url, name="mock", min_spacing_s=0, client=client), health=h,
                            status=h.status_line, on_event=events.append)
        h.position(1)  # the engine is at t1
        for i, step in enumerate(["t1", "t1", "mix1"]):
            if i:
                clk.advance(1.0)
            if step == "mix1":
                h.position(2)
            d.submit(Alert(clk.t, "CUE", "info", step, f"cue {i}"))
            wait_records(d, i + 1)
        assert d.post_failures == 3 and d.consecutive_failures == 3
        assert [e["consecutive"] for e in events if e["event"] == "post_failed"] == [1, 2, 3]
        assert h.token() == "NO LINK" and h.recovered() == []
        clk.t = 1010.0
        d.submit(Alert(clk.t, "CUE", "info", "mix1", "cue 3"))
        wait_records(d, 4)
        assert d.records[-1].accepted and d.consecutive_failures == 0 and d.post_failures == 3
        assert h.token() == "ON"
        (iv,) = h.recovered()
        assert iv == (1000.0, 1010.0, ("gateway",))
        assert h.recovered() == [] and h.blind_intervals() == [iv]  # each interval is handed over once
        idx = H.blind_steps(h.timeline, iv[0], iv[1])
        assert idx == [1, 2]
        rep = h.gap_report(iv, H.steps_of(proc, idx))
        a, b = h.label(1000.0), h.label(1010.0)
        assert rep.header["message"] == f"G2 link lost {a}-{b} (10 s): 2 steps not checked."
        assert rep.steps == ["t1", "mix1"]
        assert [x["message"] for x in rep.asks] == [
            "I could not confirm 'Transfer 100 uL stock to S1' was done. Please check.",
            "I could not confirm 'Mix S1 (10x up and down)' was done. Please check."]
        assert rep.screen.startswith(f"ASK: G2 link lost {a}-{b} (10 s)")
        n = len(d.records)
        for al in rep.alerts(clk.t + 1.0):
            d.submit(al)
        wait_records(d, n + len(rep.items()))
        assert d.close()
        posted = [json.loads(r["body"])["text"] for r in m.display_requests()]
    assert posted[-1] == d.records[-1].status + "\n" + rep.screen and d.records[-1].status.startswith("ON ")
    assert f"G2 link lost {a}-{b}" in posted[-1]
    for t in posted:
        assert not guard.check(t) and H.text_lines(t) <= MAX_LINES and body_bytes(t) <= MAX_POST_BYTES


def test_blind_steps_cover_the_steps_current_in_the_interval_and_a_jump_right_after_it():
    tl = [(0.0, 0), (10.0, 1), (20.0, 2), (40.0, 6)]
    assert H.blind_steps(tl, 12.0, 25.0) == [1, 2, 3, 4, 5]  # 3-5 were skipped by the first jump after the end
    assert H.blind_steps(tl[:3], 12.0, 25.0) == [1, 2]       # called at recovery: no jump yet
    assert H.blind_steps(tl, 21.0, 22.0) == [2, 3, 4, 5]
    assert H.blind_steps([], 1.0, 2.0) == []                  # the procedure had not started
    assert H.blind_steps([(5.0, 0)], 1.0, 2.0) == []
    assert H.blind_steps([(1.5, 0), (9.0, 1)], 1.0, 2.0) == [0]


# ---------------------------------------------------------------------------------------------- cloud
class FakeCloudClient:
    """Stands in for the cloud model client (no anthropic import, no network): raises like an SDK timeout."""

    def __init__(self, failing):
        self.failing = set(failing)

    def check(self, kind: str) -> dict:
        if kind in self.failing:
            raise TimeoutError("The read operation timed out")
        return {"kind": kind, "ok": True}


def test_cloud_timeouts_reported_as_beats_name_the_checks_that_are_off():
    clk = FakeClock()
    h = monitor(clk, watch=())
    client = FakeCloudClient({"count", "detail"})

    def poll():
        for kind in H.CLOUD_CHECKS:
            try:
                client.check(kind)
                h.beat("cloud", True, kind)
            except TimeoutError as e:
                h.beat("cloud", False, f"{kind}: {type(e).__name__}: {e}")

    poll()
    assert h.token() == "NO CLOUD: count detail"
    client.failing = {"step"}
    clk.advance(5.0)
    poll()
    assert h.token() == "NO CLOUD: step"
    client.failing = set()
    clk.advance(5.0)
    poll()
    assert h.token() == "ON"
    (iv,) = h.recovered()
    assert iv == (1000.0, 1010.0, ("cloud",))
    assert h.checks_off_during(*iv[:2]) == ["step", "count", "detail"]
    # a failure that names no check (the link is down, or the egress switch is off) turns every cloud check off
    h.beat("cloud", False, "TimeoutError: The read operation timed out")
    assert h.token() == "NO CLOUD: step zone count detail"
    h.beat("cloud", True, "zone")
    assert h.token() == "NO CLOUD: step count detail"
    h.beat("cloud", True)
    h.beat("cloud", False, "egress off")
    assert h.token() == "NO CLOUD: step zone count detail"
    assert H.text_lines(h.status_line()) == 2 == H.STATUS_LINES


def test_a_cloud_only_gap_asks_only_about_steps_with_a_cloud_check():
    clk = FakeClock()
    h = monitor(clk, watch=())
    proc = procs()["WL-2"]
    h.position(1)
    h.beat("cloud", False, "detail: TimeoutError")
    clk.advance(30.0)
    h.position(3)
    h.beat("cloud", True)
    (iv,) = h.recovered()
    rep = h.gap_report(iv, H.steps_of(proc, H.blind_steps(h.timeline, iv[0], iv[1])))
    assert rep.checks_off == ["detail"]
    assert rep.steps == ["mix1"]  # t1 and t2 have only object and value checks, which the cloud loss did not stop


# ---------------------------------------------------------------------------------------------- token priority, glyph
def test_token_priority_and_recovery():
    clk = FakeClock()
    h = monitor(clk)
    for ch in ("camera", "ocr"):
        h.beat(ch, True)
    h.beat("cloud", False, "egress off")
    assert h.token() == "NO CLOUD: step zone count detail"
    h.beat("g2", False, "glasses not ready (phase recovering)")
    assert h.token() == "NO LINK"
    h.beat("ocr", False, "OCR process exited")  # an OCR outage stops the camera reads: NO CAM (module docstring)
    assert h.token() == "NO CAM" and h.down() == ["ocr", "cloud", "g2"]
    h.beat("ocr", True)
    h.beat("camera", True)
    h.beat("g2", True, "ready")
    assert h.token() == "NO CLOUD: step zone count detail"
    snap = h.snapshot()
    assert snap["token"] == h.token() and snap["channels"]["g2"]["fails"] == 1


def test_the_glyph_changes_once_per_beat_cycle_and_freezes_without_beats():
    clk = FakeClock()
    h = monitor(clk)
    g0 = h.glyph()
    assert h.glyph() == g0 == h.glyph()  # no beat: no new cycle
    seen = [g0]
    for _ in range(len(H.GLYPHS)):
        h.beat("camera", True)
        h.beat("ocr", True)  # several beats in one cycle move the glyph once
        seen.append(h.glyph())
    assert all(a != b for a, b in zip(seen, seen[1:]))
    assert set(seen) == set(H.GLYPHS) and seen[-1] == seen[0]
    frozen = h.glyph()
    clk.advance(60.0)
    assert h.glyph() == frozen and h.token() == "NO CAM"
    for g in H.GLYPHS:
        assert to_drawable(g)[0] == g and len(g.encode()) == 1  # drawable, 1 JSON byte
        assert not guard.check(f"RII {g}")  # never a check mark (the guard reads one as "done")


# ---------------------------------------------------------------------------------------------- guard and limits
def test_every_status_text_passes_the_guard_and_fits_the_g2_limits():
    tokens = ["ON", "NO CAM", "NO LINK"] + ["NO CLOUD: " + " ".join(H.CLOUD_CHECKS[:k]) for k in range(1, 5)]
    tokens.append("NO CLOUD: " + " ".join(H.KNOWN_CHECKS))
    lim = H.renderer_limits()
    assert lim == {"max_lines": MAX_LINES - H.STATUS_LINES, "max_bytes": MAX_POST_BYTES - H.STATUS_BYTES}
    # the fullest screen a reserved renderer composes: an ALERT, an RII ASK (which must end the screen) and a CUE
    r = CueRenderer(**lim)
    r.render(Alert(1.0, "ALERT", "wrong_object", "t1", "Expected Stock 1 mg/mL, saw Stock 10 mg/mL"))
    r.render(Alert(1.0, "ASK", "unverified", "rii", "Before 'Request the RII independent inspection': I could not "
                   "confirm 'Request the RII independent inspection' was done. Please check.", {"gate": "rii"}))
    full = r.render(Alert(1.0, "CUE", "info", "x", "Next: Safety wire the filter and torque it " * 3)).text
    assert H.text_lines(full) <= lim["max_lines"]
    for tok in tokens:
        for g in H.GLYPHS:
            line = f"{tok} {g}"
            assert not guard.check(line), line
            assert H.text_lines(line) <= H.STATUS_LINES
            assert body_bytes(line + "\n") - body_bytes("") <= H.STATUS_BYTES
            for screen in (full, ""):
                text = f"{line}\n{screen}" if screen else line
                assert not guard.check(text), text
                assert H.text_lines(text) <= MAX_LINES and body_bytes(text) <= MAX_POST_BYTES


def test_every_gap_screen_text_passes_the_guard_and_fits_the_g2_limits():
    combos = [("camera",), ("ocr",), ("cloud",), ("gateway",), ("g2",), ("process",), ("camera", "ocr"),
              ("camera", "ocr", "cloud", "gateway", "g2", "process")]
    worst_status = "NO CLOUD: " + " ".join(H.KNOWN_CHECKS) + " +"
    for proc in procs().values():
        steps = H.steps_of(proc, range(len(proc.steps)))
        for k, chans in enumerate(combos):
            dur = (4.0, 75.0, 3700.0, 90061.0)[k % 4]
            rep = H.gap_report((1000.0, 1000.0 + dur, chans), steps, label=lambda s: time.strftime(
                "%H:%M:%S", time.gmtime(s)))
            assert rep.steps, (proc.id, chans)
            items = rep.items()
            assert items[-1] is rep.header and rep.header["level"] == "ASK"
            for it in items:
                assert not guard.check(it["message"]), it["message"]
                al = Alert(1.0, it["level"], it["type"], it["step"], it["message"], it["evidence"])
                assert al.message == it["message"] and "guard" not in al.evidence  # enforce left it unchanged
                alone = CueRenderer(**H.renderer_limits()).render(al).text
                assert not guard.check(alone) and H.text_lines(alone) <= H.renderer_limits()["max_lines"]
            assert not guard.check(rep.screen)
            for status in (worst_status, "ON |"):
                text = status + "\n" + rep.screen
                assert not guard.check(text) and H.text_lines(text) <= MAX_LINES
                assert body_bytes(text) <= MAX_POST_BYTES
            assert rep.screen.startswith("ASK: ") and f"{len(rep.steps)} step" in rep.screen.split("\n")[0]
    empty = H.gap_report((0.0, 5.0, ("camera",)), [], label=str)
    assert empty.header["level"] == "CUE" and empty.asks == [] and empty.screen == "CUE: Camera lost 0.0-5.0 (5 s)."


# ---------------------------------------------------------------------------------------------- camera restart
class RestartCam:
    def __init__(self, clk: FakeClock, probe_results=(True,), hang: str | None = None):
        self.clk, self.results, self.hang = clk, list(probe_results), hang
        self.calls: list[tuple[str, float]] = []
        self.release = threading.Event()

    def _do(self, name):
        self.calls.append((name, self.clk.t))
        if name == self.hang:
            self.release.wait(5.0)

    def flush(self):
        self._do("flush")

    def stop(self):
        self._do("stop")

    def start(self):
        self._do("start")

    def close(self):
        self._do("close")

    def reopen(self):
        self._do("reopen")

    def probe(self):
        self._do("probe")
        return self.results.pop(0) if self.results else False

    def policy(self, h, **kw) -> H.CameraRestart:
        return H.CameraRestart(self.stop, self.start, self.probe, flush=self.flush, close=self.close,
                               reopen=self.reopen, health=h, sleep=self.clk.sleep, clock=self.clk, **kw)


class Recorder:
    def __init__(self, inner=None):
        self.beats, self.inner = [], inner

    def beat(self, name, ok, detail=""):
        self.beats.append((name, ok, detail))
        if self.inner:
            self.inner.beat(name, ok, detail)


def test_camera_restart_stops_waits_more_than_5_s_and_restarts():
    assert H.RESTART_WAIT_S > H.IMX708_AUTOSUSPEND_S == 5.0
    clk = FakeClock()
    h = monitor(clk)
    h.beat("camera", True)
    h.beat("ocr", True)
    rec = Recorder(h)
    cam = RestartCam(clk)
    res = cam.policy(rec).recover()
    assert res.ok and res.attempts == 1 and res.escalate is None
    names = [c[0] for c in cam.calls]
    assert names == ["flush", "stop", "start", "probe"]
    t = dict(cam.calls)
    assert t["start"] - t["stop"] > 5.0
    assert rec.beats == [("camera", False, "restart 1/3: stop and start"), ("camera", True, "restart 1/3: ok")]
    h.beat("ocr", True)
    assert h.token() == "ON"
    (iv,) = h.recovered()
    assert iv[2] == ("camera", "ocr") and iv[1] - iv[0] > 5.0  # OCR had no frames either: one merged interval


def test_camera_restart_escalates_to_reopen_and_is_bounded():
    clk = FakeClock()
    cam = RestartCam(clk, probe_results=(False, False, True))
    rec = Recorder()
    res = cam.policy(rec).recover()
    assert res.ok and res.attempts == 3
    names = [c[0] for c in cam.calls]
    assert names == ["flush", "stop", "start", "probe",
                     "flush", "stop", "close", "reopen", "probe",
                     "flush", "stop", "close", "reopen", "probe"]
    assert [b[2] for b in rec.beats] == ["restart 1/3: stop and start", "restart 1/3: probe: no fresh frame",
                                         "restart 2/3: close and reopen", "restart 2/3: probe: no fresh frame",
                                         "restart 3/3: close and reopen", "restart 3/3: ok"]
    # never recovers: three attempts, then a cooldown before the next round
    cam = RestartCam(clk, probe_results=())
    pol = cam.policy(Recorder(), cooldown_s=30.0)
    res = pol.recover()
    assert not res.ok and res.attempts == 3 and res.escalate == "retry_later" and not res.hung
    assert sum(1 for c in cam.calls if c[0] == "probe") == 3
    assert not pol.due()
    clk.advance(30.0)
    assert pol.due()
    with pytest.raises(ValueError):
        cam.policy(Recorder(), wait_s=5.0)


def test_a_hung_camera_step_escalates_to_a_process_restart():
    clk = FakeClock()
    cam = RestartCam(clk, hang="stop")
    rec = Recorder()
    t0 = time.monotonic()
    res = cam.policy(rec, step_timeout_s=0.05).recover()
    took = time.monotonic() - t0
    cam.release.set()
    assert res.hung == "stop" and res.escalate == "process" and not res.ok and took < 2.0
    assert [c[0] for c in cam.calls] == ["flush", "stop"]  # no wait and no start after a hung stop
    assert rec.beats[-1][1] is False and "hung" in rec.beats[-1][2]


def test_sd_notify_speaks_the_systemd_datagram_protocol():
    assert not H.sd_notify("READY=1", env={})
    assert H.watchdog_period_s({"WATCHDOG_USEC": "20000000"}) == 10.0
    assert H.watchdog_period_s({"WATCHDOG_USEC": "20000000", "WATCHDOG_PID": str(os.getpid() + 1)}) is None
    assert H.watchdog_period_s({}) is None
    if not sys.platform.startswith("linux"):
        pytest.skip("abstract AF_UNIX sockets are Linux-only")
    name = f"lofi-health-test-{os.getpid()}"
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    try:
        srv.bind("\0" + name)
        srv.settimeout(2.0)
        assert H.sd_notify("WATCHDOG=1", env={"NOTIFY_SOCKET": "@" + name})
        assert srv.recv(64) == b"WATCHDOG=1"
    finally:
        srv.close()
    assert not H.sd_notify("READY=1", env={"NOTIFY_SOCKET": "@" + name})  # nobody listening: False, no raise


# ---------------------------------------------------------------------------------------------- checkpoint
def wl1_obs() -> list[Obs]:
    """WL-1 by voice 'next' with a few label and volume reads; 'load' verifies 'seal' (a step check), so with a step
    ASK deferral the checkpoint taken at 'load' holds an ASK that is still pending."""
    proc = procs()["WL-1"]
    out, t = [], 0.0
    for st in proc.steps:
        t += 10.0
        out.append(Obs(t, "step_start", st.id, channel="voice"))
        if st.object:
            out.append(Obs(t + 2.0, "object", st.id, {"label": st.object["label"]}, channel="text"))
        if st.value and st.id != "mm_mix":  # one volume never read, so a gate asks about it
            out.append(Obs(t + 3.0, "value", st.id, {"kind": st.value["kind"], "value": st.value["expected"]},
                           channel="text"))
    return out


OPTS = GateOptions(step_ask_defer_s=30.0)

CHILD = r"""
import json, sys, time
sys.path[:0] = [sys.argv[1], sys.argv[2]]
from assistant.engine import Engine, GateOptions
from assistant.events import Obs
from assistant.procedure import load_all
import lofi_health as H
ckpt, obs_path, n = sys.argv[3], sys.argv[4], int(sys.argv[5])
proc = {p.id: p for p in load_all()}["WL-1"]
eng = Engine(proc, opts=GateOptions(step_ask_defer_s=30.0))
cp = H.EngineCheckpointer(H.Checkpoint(ckpt), eng)
for d in json.load(open(obs_path))[:n]:
    o = Obs(**d)
    eng.observe(o)
    cp.update(o.t)
print("CUR", eng.cur, flush=True)
print("READY", flush=True)
time.sleep(60)
"""


def comparable(state: dict) -> dict:
    return {k: v for k, v in state.items() if k != "saved_unix"}


def test_checkpoint_round_trips_through_a_kill_and_resumes_cur(tmp_path):
    proc = procs()["WL-1"]
    obs = wl1_obs()
    n = max(i for i, o in enumerate(obs) if o.step == "load" and o.kind == "step_start") + 1
    (tmp_path / "obs.json").write_text(json.dumps([asdict(o) for o in obs]))
    (tmp_path / "child.py").write_text(CHILD)
    ckpt = tmp_path / "state" / "engine.json"
    p = subprocess.Popen([sys.executable, str(tmp_path / "child.py"), str(ARGLASSES), str(RUNTIME), str(ckpt),
                          str(tmp_path / "obs.json"), str(n)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    lines = []
    try:
        while True:
            line = p.stdout.readline()
            if not line:
                break
            lines.append(line.strip())
            if line.strip() == "READY":
                break
        assert lines and lines[-1] == "READY", p.stderr.read() if p.poll() is not None else lines
        p.send_signal(signal.SIGKILL)  # the kill: no clean shutdown, no final save
        p.wait(10)
    finally:
        if p.poll() is None:
            p.kill()
        p.stdout.close()
        p.stderr.close()
    assert p.returncode == -signal.SIGKILL
    child_cur = int(lines[0].split()[1])

    # the reference: the same observations without a kill
    ref = Engine(proc, opts=OPTS)
    for o in obs[:n]:
        ref.observe(o)
    assert child_cur == ref.cur == proc.index("load")
    state = H.Checkpoint(ckpt).load()
    assert state is not None and state["cur"] == child_cur
    assert state["held"], "the deferred step ASK about 'seal' is pending at the kill"
    assert "load" in state["open_gates"] and not list(ckpt.parent.glob("*.tmp"))
    # the restart: a fresh engine resumes cur, the gates opened, the checks asked and the held ASK
    resumed = Engine(proc, opts=OPTS)
    assert H.restore_engine(resumed, state)
    assert resumed.cur == child_cur
    assert comparable(H.engine_state(resumed, state["t"])) == comparable(H.engine_state(ref, state["t"]))
    # ... and from there it behaves exactly as the engine that was never killed
    t_end = obs[n - 1].t
    tail_ref, tail_res = [], []
    for o in obs[n:]:
        tail_ref += ref.observe(o)
        tail_res += resumed.observe(o)
    for t in (t_end + 20.0, t_end + 40.0):
        tail_ref += ref.tick(t)
        tail_res += resumed.tick(t)
    tail_ref += ref.finish(t_end + 60.0)
    tail_res += resumed.finish(t_end + 60.0)
    key = lambda al: (al.t, al.level, al.type, al.step, al.message)  # noqa: E731
    assert [key(a) for a in tail_res] == [key(a) for a in tail_ref]
    assert any(a.level == "ASK" and a.step == "seal" for a in tail_res)  # the held ASK survived the kill
    # the restart is a blind interval: the gap screen asks about the step the engine resumed in
    clk = FakeClock(5000.0)
    h = monitor(clk)
    now_unix = state["saved_unix"] + 42.0
    iv = H.restart_outage(h, state, now_unix=now_unix)
    h.position(state["cur"], t=iv[0])
    assert iv[1] - iv[0] == pytest.approx(42.0)
    (got,) = h.recovered()
    rep = h.gap_report(got, H.steps_of(proc, H.blind_steps(h.timeline, got[0], got[1])))
    assert rep.steps == ["load"] and rep.header["message"].startswith("Assistant lost ")
    assert H.resume_t(state, now_unix) == pytest.approx(state["t"] + 42.0)


def test_checkpoint_writes_are_atomic_and_refuse_foreign_states(tmp_path, monkeypatch):
    cp = H.Checkpoint(tmp_path / "c.json")
    assert cp.load() is None
    cp.save({"cur": 1})
    real_replace = os.replace

    def crash(*a, **k):
        raise OSError("power cut between write and rename")

    monkeypatch.setattr(os, "replace", crash)
    with pytest.raises(OSError):
        cp.save({"cur": 2})
    monkeypatch.setattr(os, "replace", real_replace)
    assert cp.load() == {"cur": 1} and sorted(x.name for x in tmp_path.iterdir()) == ["c.json"]
    with pytest.raises(TypeError):
        cp.save({"cur": object()})  # not JSON: refused before the file is touched
    assert cp.load() == {"cur": 1}
    (tmp_path / "c.json").write_text('{"cur": ')  # a torn file (not written by save) reads as no checkpoint
    assert cp.load() is None
    dry = H.Checkpoint(tmp_path / "d.json", dryrun=True)
    dry.save({"cur": 3})
    assert (tmp_path / "d.json").read_text().splitlines()[0] == "DRYRUN" and dry.load() == {"cur": 3}
    dry.clear()
    assert dry.load() is None
    # a checkpoint of another procedure (or another step list) is not applied
    all_p = procs()
    e1 = Engine(all_p["WL-1"])
    e1.observe(Obs(10.0, "step_start", "mm_water"))
    st = H.engine_state(e1, 10.0)
    e2 = Engine(all_p["WL-2"])
    assert not H.restore_engine(e2, st) and e2.cur == -1
    assert not H.restore_engine(Engine(all_p["WL-1"], opts=GateOptions(gate_mode="dag")), st)
    assert not H.restore_engine(Engine(all_p["WL-1"]), None)


def test_the_checkpointer_saves_once_per_step(tmp_path):
    proc = procs()["WL-2"]
    eng = Engine(proc)
    cp = H.EngineCheckpointer(H.Checkpoint(tmp_path / "c.json"), eng)
    assert cp.update(0.0)  # the first call saves the start state
    assert not cp.update(1.0)
    eng.observe(Obs(10.0, "step_start", "label_tubes"))
    assert cp.update(10.0)
    eng.observe(Obs(20.0, "object", "t1", {"label": "Stock 1 mg/mL"}))
    assert cp.update(20.0)
    eng.observe(Obs(21.0, "value", "t1", {"kind": "pipette_volume", "value": 100}))  # evidence in the same step
    assert not cp.update(21.0)
    assert cp.saves == 3 and H.Checkpoint(tmp_path / "c.json").load()["cur"] == 1
