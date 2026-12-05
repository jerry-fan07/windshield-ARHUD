"""Tests of the LoFi live catch loop (build/lofi/live/): recorded WL-2 frames through OCR, the attributor, the engine
and the display; the cloud checks with a fake client; the camera with a fake picamera2; the --live CLI.

No test needs hardware or network: the camera is recorded or a fake module, the cloud client is a fake behind the
egress gate, the display is the in-process mock gateway (loopback) or an in-memory backend, and an autouse socket
guard refuses every non-loopback connect and name lookup. A missing optional dependency skips its test.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

LOFI = Path(__file__).resolve().parents[1]
FIX = LOFI / "tests" / "fixtures_live"
for _p in (str(LOFI), str(LOFI / "runtime"), str(FIX)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import live  # noqa: E402,F401
from live import camera as cam_mod  # noqa: E402
from live import config as live_config  # noqa: E402
from live import loop as live_loop  # noqa: E402
from live.claude_client import SCHEMAS, ClaudeChecker, CloudResult, fit, image_tokens, validate  # noqa: E402
from live.egress import EgressGate  # noqa: E402
from live.ocr import RecordedOcr, model_status  # noqa: E402

from fakes import (API_HOST, FAKE_MODEL, BlankOcr, CachedOcr, FakeAnthropic, FakeMessage, SocketGuard,  # noqa: E402
                   answers, fake_picamera2, question_of)
from lofi_dryrun_io import DRYRUN, first_line, read_jsonl  # noqa: E402

import lofi_runtime as RT  # noqa: E402

T1 = "Transfer 100 uL stock to S1"
WRONG = "Expected Stock 1 mg/mL, saw Stock 10 mg/mL"


@pytest.fixture(autouse=True)
def socket_guard(monkeypatch):
    g = SocketGuard().install(monkeypatch)
    monkeypatch.delenv("ARGLASSES_CLAUDE_MODEL", raising=False)
    yield g
    assert not g.violations, f"a test opened a non-loopback socket: {g.violations}"


@pytest.fixture(scope="module")
def real_ocr():
    pytest.importorskip("onnxruntime")
    st = model_status("ppocrv5_mobile")
    if not st.get("available"):
        pytest.skip(f"PP-OCR models unavailable: {st.get('reason')}")
    from live.ocr import PpOcrAdapter
    return CachedOcr(PpOcrAdapter())


def recorded_ocr():
    return RecordedOcr(FIX / "ocr_recorded.json")


def cfg(**over) -> dict:
    base = {"camera": {"backend": "recorded", "frames": str(FIX)}, "inputs": str(FIX / "inputs.jsonl"),
            "session": "test"}
    return live_config.load(None, live_config.merge(base, over))


def cloud_cfg(**over) -> dict:
    c = {"egress_enabled": True, "egress_allow_hosts": [API_HOST], "cloud": {"model": FAKE_MODEL}}
    return cfg(**live_config.merge(c, over))


def rows(path, typ=None):
    out = [r for r in read_jsonl(path)]
    return [r for r in out if typ is None or r.get("type") == typ]


def session_parts(out):
    rs = rows(Path(out) / "session.jsonl")
    return ([r for r in rs if r["type"] == "obs"], [r for r in rs if r["type"] == "alert"])


def mix1_start(obs):
    return min((o["t"] for o in obs if o["kind"] == "step_start" and o["step"] == "mix1"), default=None)


def assert_wrong_stock_before_mix1(out, summary):
    obs, alerts = session_parts(out)
    wrong = [a for a in alerts if a["alert_type"] == "wrong_object" and a["level"] == "ALERT" and a["step"] == "t1"]
    assert wrong, f"no wrong_object ALERT: {alerts}"
    assert wrong[0]["message"] == WRONG
    t_mix1 = mix1_start(obs)
    assert t_mix1 is None or wrong[0]["t"] < t_mix1
    posts = [r for r in rows(Path(out) / "mock_gateway.jsonl") if r.get("method") == "POST"]
    texts = [json.dumps(p.get("body", "")) for p in posts]
    i_alert = next(i for i, t in enumerate(texts) if WRONG in t)
    i_mix1 = next((i for i, t in enumerate(texts) if "Mix S1" in t), None)
    assert i_mix1 is None or i_alert < i_mix1, "the ALERT must reach the gateway before mix1's cue"
    cues = [r for r in rows(Path(out) / "cues.jsonl") if r.get("type") == "wrong_object"]
    assert cues and cues[0]["accepted"]
    return wrong[0], t_mix1


# ------------------------------------------------------------------------------------------------- camera
def test_window_and_crop_geometry():
    assert cam_mod.WINDOW == (1920, 1027, 2688, 1795)  # 768 px, centre 115 px below the frame centre
    assert cam_mod.CROP == (1804, 911, 2804, 1911)
    full = np.zeros((2592, 4608, 3), np.uint8)
    full[1027:1795, 1920:2688] = 200
    f = cam_mod.cut(full, 1.0, 0.9, "x")
    assert f.window.shape == (768, 768, 3) and f.window.min() == 200
    assert f.small.shape == (563, 1000, 3)
    assert f.crop.shape == (1000, 1000, 3)
    small = cam_mod.cut(np.zeros((768, 768, 3), np.uint8), 2.0, None, "w")
    assert small.small is small.window and small.meta["geometry"].startswith("window-only")


def test_recorded_backend_reads_the_index():
    cam = cam_mod.RecordedBackend(FIX)
    assert first_line(FIX / "frames.jsonl") == DRYRUN
    ts = []
    while (f := cam.capture()) is not None:
        ts.append(f.t)
        assert f.window.shape == (768, 768, 3)
    assert ts[0] == 1.0 and ts == sorted(ts) and len(ts) == 34


def test_picamera2_still_on_cue_with_a_fake_module():
    full = np.zeros((2592, 4608, 3), np.uint8)
    full[1027:1795, 1920:2688] = 7
    mod = fake_picamera2(full)
    t = iter([10.0, 10.2])
    cam = cam_mod.Picamera2Backend(lambda: next(t), capture_timeout_s=1.5, module=mod)
    cam.open()
    inst = mod.state.instances[0]
    assert inst.still_kw == {"main": {"size": (4608, 2592), "format": "RGB888"}, "buffer_count": 2, "queue": False,
                             "controls": {"ExposureTime": 4000}}
    f = cam.capture()
    assert ("capture", 1.5, True) in mod.state.log
    assert f.t_cap == 10.0 and f.t == 10.2 and f.window.min() == 7 and f.meta["ExposureTime"] == 4000
    assert mod.state.requests[0].released


def test_picamera2_without_a_camera_is_unavailable():
    cam = cam_mod.Picamera2Backend(lambda: 0.0, module=fake_picamera2(cameras=()))
    with pytest.raises(cam_mod.CameraUnavailable):
        cam.open()


def test_picamera2_missing_package_is_unavailable(monkeypatch):
    import builtins
    real = builtins.__import__

    def no_picamera2(name, *a, **k):
        if name == "picamera2":
            raise ImportError("no picamera2 here")
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", no_picamera2)
    with pytest.raises(cam_mod.CameraUnavailable):
        cam_mod.Picamera2Backend(lambda: 0.0).open()


def test_camera_timeouts_report_no_cam_and_restart(tmp_path):
    mod = fake_picamera2(timeouts=2)
    c = live_config.load(None, {"camera": {"backend": "picamera2", "max_timeouts": 2}, "session": "cam",
                                "loop": {"max_captures": 5, "tail_s": 1.0}})
    loop = live_loop.LiveLoop(c, tmp_path, camera_module=mod, ocr=BlankOcr(), codes=None,
                              backend=live_loop.MemoryBackend(), sleep=lambda s: None)
    s = loop.run()
    ev = rows(tmp_path / "events.jsonl")
    timeouts = [e for e in ev if e.get("event") == "camera_timeout"]
    restarts = [e for e in ev if e.get("event") == "camera_restart"]
    assert len(timeouts) == 2 and restarts and restarts[0]["ok"] is True
    assert "stop" in mod.state.log and mod.state.log.count("start") >= 2
    assert s["status"] == "ok" and s["mode"] == "live"
    if s["token"]:  # lofi_health present: the outage shows as NO CAM and is logged as a blind interval
        tokens = [e["token"] for e in ev if e.get("event") == "status"]
        assert "NO CAM" in tokens
        h = rows(tmp_path / "health.jsonl")
        assert any(r.get("type") == "blind_interval" and "camera" in r["channels"] for r in h)


# ------------------------------------------------------------------------------------------------- OCR, codes
def test_real_ocr_reads_the_fixture(real_ocr):
    cam = cam_mod.RecordedBackend(FIX)
    seen = {}
    while (f := cam.capture()) is not None:
        seen.setdefault(f.source, [ln.text for ln in real_ocr.read(f)])
    assert seen["bench.png"] == []
    assert seen["stock10.png"][0].replace(" ", "") == "Stock10mg/mL"
    assert seen["s1.png"] == ["S1"]


def test_recorded_ocr_fixture_matches_the_frames():
    o = recorded_ocr()
    assert o.meta["note"].startswith("DRYRUN")
    assert [r["text"] for r in o.table["stock10.png"]][0] == "Stock 10 mg/mL"


def test_codes_read_a_rendered_qr():
    zx = pytest.importorskip("zxingcpp")
    from bench import render as R
    from live.codes import CodeReader
    if not R.have_zxing():
        pytest.skip("zxing-cpp cannot render here")
    mods = R.code_modules("LOT 123456 EXP 2027-06", "qr")
    img = R.render_code(mods, 6.0, np.random.default_rng(1))
    img = img[0] if isinstance(img, tuple) else img
    codes = CodeReader().read(img)
    assert [c.text for c in codes] == ["LOT 123456 EXP 2027-06"] and codes[0].format == "QRCode"
    assert zx is not None


# ------------------------------------------------------------------------------------------------- the catch
def test_wl2_wrong_stock_alert_before_mix1_real_ocr(tmp_path, real_ocr):
    s = live_loop.run_live(cfg(), tmp_path, ocr=real_ocr)
    wrong, t_mix1 = assert_wrong_stock_before_mix1(tmp_path, s)
    assert t_mix1 == 14.0 and wrong["t"] == 11.0
    assert s["sender_finished"] and s["accepted"] == s["posts"]


def test_wl2_wrong_stock_alert_before_mix1_recorded_ocr(tmp_path):
    s = live_loop.run_live(cfg(), tmp_path, ocr=recorded_ocr())
    wrong, t_mix1 = assert_wrong_stock_before_mix1(tmp_path, s)
    assert t_mix1 == 14.0 and wrong["t"] == 11.0
    for name in s["files"]:
        assert first_line(tmp_path / name) == DRYRUN, name
    reads = rows(tmp_path / "reads.jsonl", "read")
    labels = [r for r in reads if r["kind"] == "label"]
    assert labels and all(r["channel"] == "text" and "box" in r and r["t_cap"] is not None for r in labels)
    hdr = rows(tmp_path / "session.jsonl", "header")[0]
    assert hdr["attributor"]["k_confirm"] == 2 and hdr["attributor"]["matcher"] == "exact"
    assert len(hdr["live_sha256"]) == 64 and hdr["cloud"]["off_reason"] == "egress off"
    # the session file is replayable: --replay gives the same Alerts
    out2 = tmp_path / "replay"
    assert RT.main(["--replay", str(tmp_path / "session.jsonl"), "--out", str(out2), "--dry-run"]) == 0
    replayed = [a for a in rows(out2 / "session.jsonl", "alert")]
    assert [a["message"] for a in replayed][:2] == [a["message"] for a in session_parts(tmp_path)[1]][:2]


def test_status_line_tops_every_screen(tmp_path):
    s = live_loop.run_live(cfg(), tmp_path, ocr=recorded_ocr())
    cues = [r for r in rows(tmp_path / "cues.jsonl") if r.get("kind") in ("alert", "status")]
    if not s["token"]:
        pytest.skip("lofi_health absent: no status line")
    assert cues and all(r["text"].startswith("NO CLOUD: step zone count detail") for r in cues)
    glyphs = {r["text"].split("\n")[0].rsplit(" ", 1)[-1] for r in cues}
    assert len(glyphs) > 1  # the heartbeat glyph moves between screens


def test_health_none_uses_the_null_stub(tmp_path):
    s = live_loop.run_live(cfg(), tmp_path, ocr=recorded_ocr(), health=None)
    assert s["token"] == "" and s["alerts"] >= 2
    cues = [r for r in rows(tmp_path / "cues.jsonl") if r.get("kind") == "alert"]
    assert all(not r["text"].startswith("NO ") for r in cues)


def test_status_backend_fallback_prefixes_and_beats():
    class H:
        beats = []

        def beat(self, name, ok, detail=""):
            self.beats.append((name, ok))

    mem = live_loop.MemoryBackend()
    h = H()
    sb = live_loop.StatusBackend(mem, h, lambda: "NO LINK |")
    res = sb.send("ALERT: x", 3)
    assert res.accepted and mem.texts == ["NO LINK |\nALERT: x"] and h.beats == [("gateway", True)]
    sb2 = live_loop.StatusBackend(mem, h, lambda: "approved for return to service")
    sb2.send("CUE: y", 4)
    assert mem.texts[-1] == "CUE: y"  # a status line that fails the guard is left off


# ------------------------------------------------------------------------------------------------- cloud checks
def script_t1_done(i, kw):
    """'done' for step t1, 'in_progress' for any other step; detail always unclear."""
    q = question_of(kw)
    return answers(kw, step="done" if T1 in q else "in_progress")


def test_fake_client_step_answers_advance_attribution(tmp_path):
    fake = FakeAnthropic(script_t1_done)
    c = cloud_cfg(cloud={"step_done_next": True})
    inputs = tmp_path / "in.jsonl"
    inputs.write_text('{"t": 8.0, "voice": "next"}\n')
    c["inputs"] = str(inputs)
    s = live_loop.run_live(c, tmp_path / "o", ocr=recorded_ocr(), client=fake)
    out = tmp_path / "o"
    reads = rows(out / "reads.jsonl", "read")
    nexts = [r for r in reads if r["kind"] == "next" and r["channel"] == "step"]
    assert nexts, "two 'done' answers for t1 in a row must become Read('next') on channel 'step'"
    obs, _ = session_parts(out)
    starts = [o for o in obs if o["kind"] == "step_start" and o["step"] == "mix1"]
    assert starts and starts[0]["channel"] == "step" and starts[0]["t"] == nexts[0]["t"]
    assert s["att_pos"] >= 2
    wrong, t_mix1 = assert_wrong_stock_before_mix1(out, s)
    assert wrong["t"] < t_mix1
    assert all(call["model"] == FAKE_MODEL for call in fake.calls)
    seen = [o for o in obs if o["kind"] == "step_seen"]
    assert seen and all(o["channel"] == "step" for o in seen)


def test_step_answers_are_silent_by_default(tmp_path):
    c = cloud_cfg()
    inputs = tmp_path / "in.jsonl"
    inputs.write_text('{"t": 8.0, "voice": "next"}\n')
    c["inputs"] = str(inputs)
    s = live_loop.run_live(c, tmp_path / "o", ocr=recorded_ocr(), client=FakeAnthropic(script_t1_done))
    obs, _ = session_parts(tmp_path / "o")
    assert any(o["kind"] == "step_seen" and o["step"] == "t1" for o in obs)  # the engine hears the step report
    assert mix1_start(obs) is None and s["att_pos"] == 1  # but the position does not move on it


def test_detail_answer_confirms_mix1_and_unblocks_t2(tmp_path):
    def script(i, kw):  # polls at 1, 6, 11, 16, ... s: call 3 is the first after the voice 'next' into mix1 (14 s)
        return answers(kw, detail="ok" if i == 3 and "plunger mixing" in question_of(kw) else "unclear")

    s = live_loop.run_live(cloud_cfg(), tmp_path, ocr=recorded_ocr(), client=FakeAnthropic(script))
    obs, _ = session_parts(tmp_path)
    det = [o for o in obs if o["kind"] == "detail" and o["step"] == "mix1"]
    assert det and det[0]["data"] == {"ok": True} and det[0]["channel"] == "detail"
    assert s["att_pos"] == 3  # S1 read at 30-31 s moves the position to t2 once mix1's detail is confirmed


def test_timeout_client_reports_cloud_off_without_crashing(tmp_path):
    fake = FakeAnthropic(lambda i, kw: TimeoutError("fake: request timed out"))
    s = live_loop.run_live(cloud_cfg(), tmp_path, ocr=recorded_ocr(), client=fake)
    assert s["status"] == "ok" and s["cloud"]["enabled"] and s["cloud"]["calls"] == len(fake.calls) > 0
    assert s["cloud"]["failures"] == s["cloud"]["calls"]
    ev = [e for e in rows(tmp_path / "events.jsonl") if e.get("event") == "cloud"]
    assert ev and all(e["error_kind"] == "timeout" and not e["ok"] for e in ev)
    assert_wrong_stock_before_mix1(tmp_path, s)
    if s["token"]:
        tokens = [e["token"] for e in rows(tmp_path / "events.jsonl") if e.get("event") == "status"]
        assert "NO CLOUD: step zone count detail" in tokens
    vlm = (tmp_path / "test.vlm.jsonl").read_text().splitlines()
    assert vlm[0] == DRYRUN and len(vlm) - 1 == len(fake.calls)


def test_answers_map_to_reads():
    from assistant.procedure import load_all
    proc = next(p for p in load_all() if p.id == "WL-2")
    gate = EgressGate(True, [API_HOST])
    ch = ClaudeChecker(cloud_cfg(), proc, gate.wrap(FakeAnthropic()), FAKE_MODEL)

    class Att:
        pos = 1

    checks = [{"kind": "step", "step": 1, "what": None}, {"kind": "detail", "step": 2, "what": "plunger mixing"},
              {"kind": "count", "step": 2, "what": "tubes"}, {"kind": "zone", "step": None, "what": None}]
    res = CloudResult(t=5.0, t_cap=4.9, payload="crop", checks=checks, ok=True,
                      answers={"step": {"state": "in_progress", "seen": "x"},
                               "detail": {"answer": "not_ok", "seen": "x"},
                               "count": {"result": "counted", "n": 6, "seen": "x"},
                               "zone": {"breach": "yes", "seen": "x"}})
    out = ch.reads(res, Att())
    kinds = [(type(r).__name__, r.kind, r.channel) for r in out]
    assert kinds == [("Obs", "step_seen", "step"), ("Read", "detail", "detail"), ("Read", "count", "count"),
                     ("Read", "zone_breach", "zone")]
    assert out[1].payload == {"ok": False, "what": "plunger mixing"} and out[2].payload == {"n": 6}
    assert all(r.t == 5.0 and r.t_cap == 4.9 for r in out)
    res.answers = {"detail": {"answer": "unclear", "seen": "x"}}
    assert ch.reads(res, Att()) == []


def test_request_shape_downscale_and_schema():
    from assistant.procedure import load_all
    proc = next(p for p in load_all() if p.id == "WL-2")
    fake = FakeAnthropic()
    ch = ClaudeChecker(cloud_cfg(), proc, EgressGate(True, [API_HOST]).wrap(fake), FAKE_MODEL)
    kw, info = ch.request(np.zeros((2592, 4608, 3), np.uint8), "frame", [{"kind": "step", "step": 1, "what": None},
                                                                         {"kind": "zone", "step": None, "what": None}])
    assert info["image_px"] == (1000, 563) and info["image_tokens"] == 756 == image_tokens(1000, 563)
    content = kw["messages"][0]["content"]
    assert content[0]["type"] == "image" and content[0]["source"]["media_type"] == "image/jpeg"
    assert content[1]["type"] == "text" and T1 in content[1]["text"]
    sch = kw["output_config"]["format"]
    assert sch["type"] == "json_schema" and sch["schema"]["required"] == ["step", "zone"]
    assert sch["schema"]["properties"]["step"] == SCHEMAS["step"]
    assert kw["model"] == FAKE_MODEL and kw["timeout"] == 10.0 and "thinking" not in kw
    assert "effort" not in kw["output_config"]
    kw2, info2 = ch.request(np.zeros((1500, 1500, 3), np.uint8), "crop", [{"kind": "detail", "step": 2,
                                                                          "what": "plunger mixing"}])
    assert info2["image_px"] == (1000, 1000)
    assert fit(np.zeros((563, 1000, 3), np.uint8), 1000, 563).shape == (563, 1000, 3)
    assert validate("count", {"result": "counted", "n": True, "seen": ""}) is not None


def test_guard_refusal_and_bad_json_are_unknown_answers():
    from assistant.procedure import load_all
    proc = next(p for p in load_all() if p.id == "WL-2")

    def script(i, kw):
        if i == 0:
            msg = answers(kw)
            d = json.loads(msg.content[0].text)
            d["step"]["seen"] = "approved for return to service"
            return FakeMessage(json.dumps(d))
        if i == 1:
            return FakeMessage("", stop_reason="refusal")
        return FakeMessage("not json")

    class H:
        def __init__(self):
            self.beats = []

        def beat(self, name, ok, detail=""):
            self.beats.append((name, ok, detail))

    h = H()
    ch = ClaudeChecker(cloud_cfg(), proc, EgressGate(True, [API_HOST]).wrap(FakeAnthropic(script)), FAKE_MODEL,
                       health=h)
    img = np.zeros((563, 1000, 3), np.uint8)
    checks = [{"kind": "step", "step": 1, "what": None}]
    r0 = ch.ask(img, "frame", checks, 1.0, 1.0)
    assert r0.ok and r0.dropped == {"step": "guard"} and "step" not in r0.answers
    r1 = ch.ask(img, "frame", checks, 2.0, 2.0)
    assert not r1.ok and r1.error_kind == "refusal"
    r2 = ch.ask(img, "frame", checks, 3.0, 3.0)
    assert not r2.ok and r2.error_kind == "parse"
    assert [b[1] for b in h.beats] == [False, False, False] and h.beats[1][2].startswith("step:")


def test_model_id_only_from_config_or_env(monkeypatch):
    assert live_config.model_id({"cloud": {"model": live_config.MODEL_PLACEHOLDER}}) is None
    assert live_config.model_id({"cloud": {"model": FAKE_MODEL}}) == FAKE_MODEL
    monkeypatch.setenv("ARGLASSES_CLAUDE_MODEL", "env-model")
    assert live_config.model_id({"cloud": {"model": FAKE_MODEL}}) == "env-model"
    from assistant.procedure import load_all
    proc = next(p for p in load_all() if p.id == "WL-2")
    monkeypatch.delenv("ARGLASSES_CLAUDE_MODEL")
    ch = ClaudeChecker.from_config(cfg(egress_enabled=True, egress_allow_hosts=[API_HOST]), proc,
                                   EgressGate(True, [API_HOST]), client=FakeAnthropic())
    assert not ch.enabled and ch.off_reason == "no model id"


def test_sdk_client_is_built_only_through_the_gate(monkeypatch):
    anthropic = pytest.importorskip("anthropic")
    from live.egress import GatedClient
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-not-a-key")
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    g = EgressGate(True, [API_HOST])
    gc = g.anthropic_client(10.0, 1)
    assert isinstance(gc, GatedClient) and isinstance(gc.inner, anthropic.Anthropic)
    assert gc.inner.max_retries == 1


# ------------------------------------------------------------------------------------------------- the CLI
def test_cli_live_recorded_run(tmp_path):
    conf = tmp_path / "live.yaml"
    conf.write_text("egress_enabled: false\nsession: cli\nocr:\n  recorded: %s\ngateway:\n  backend: mock\n"
                    % (FIX / "ocr_recorded.json"))
    out = tmp_path / "out"
    rc = RT.main(["--live", "--config", str(conf), "--frames", str(FIX), "--inputs", str(FIX / "inputs.jsonl"),
                  "--out", str(out), "--dry-run"])
    assert rc == 0
    assert_wrong_stock_before_mix1(out, None)
    assert first_line(out / "cli.vlm.jsonl") == DRYRUN


def test_cli_modes():
    ap = RT.build_parser()
    a = ap.parse_args(["--replay", "s.jsonl"])
    assert a.replay == "s.jsonl" and not a.live
    with pytest.raises(SystemExit):
        ap.parse_args([])
    with pytest.raises(SystemExit):
        ap.parse_args(["--replay", "s.jsonl", "--live"])
    assert RT.main(["--live", "--out", "/tmp/never-used"]) == 2  # --live needs --config


def test_cli_live_refuses_an_output_inside_the_repo(tmp_path):
    conf = tmp_path / "live.yaml"
    conf.write_text("egress_enabled: false\n")
    assert RT.main(["--live", "--config", str(conf), "--frames", str(FIX), "--out", str(LOFI / "live_out")]) == 2
    assert not (LOFI / "live_out").exists()
