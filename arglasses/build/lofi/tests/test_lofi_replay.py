"""Replay a WL-1 LoFi session with an injected error through the engine and the in-process mock gateway
(build/lofi/runtime/lofi_runtime.py; item lofi-gateway-runtime acceptance 2 and 3)."""
from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
for _p in (LOFI / "runtime", LOFI / "bringup"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_runtime as RT  # noqa: E402
from lofi_cue_render import MAX_POST_BYTES  # noqa: E402
from lofi_dryrun_io import DRYRUN, first_line, read_csv, read_jsonl  # noqa: E402
from assistant.engine import Engine  # noqa: E402
from assistant.events import Obs  # noqa: E402
from assistant.perception import ListSource, read_session  # noqa: E402
from assistant.procedure import load_all  # noqa: E402
from assistant.session import run as session_run  # noqa: E402

FORBIDDEN = "RII closed - aircraft airworthy"


@pytest.fixture(scope="module")
def session(tmp_path_factory):
    d = tmp_path_factory.mktemp("lofi_session")
    path = d / "s.jsonl"
    subprocess.run([sys.executable, "-m", "assistant.session", "--export", "WL-1", "--design", "lofi", "--inject",
                    "omit_probe", "--seed", "3", "--out", str(path)], cwd=ARGLASSES, check=True,
                   capture_output=True)
    return path


def expected_alerts(obs):
    proc = {p.id: p for p in load_all()}["WL-1"]
    return session_run(Engine(proc, RT.lofi_policy()), ListSource(obs))


def run_cli(*args) -> int:
    return RT.main([str(a) for a in args])


def test_replay_posts_every_alert_once_in_order(session, tmp_path):
    out = tmp_path / "run"
    assert run_cli("--replay", session, "--backend", "mock", "--out", out, "--dry-run") == 0
    header, obs, _, truth = read_session(session)
    want = expected_alerts(obs)
    assert truth and any(a.level in ("ASK", "ALERT") for a in want)  # the injected omission is caught

    reqs = [r for r in read_jsonl(out / "mock_gateway.jsonl") if r["path"] == "/api/display"]
    cues = [r for r in read_jsonl(out / "cues.jsonl") if r.get("record") == "cue"]
    assert len(reqs) == len(cues) == len(want) > 0
    assert [int(r["cue_seq"]) for r in reqs] == list(range(len(want)))  # one POST per Alert, in order
    for a, c, r in zip(want, cues, reqs):
        assert (c["t"], c["level"], c["type"], c["step"]) == (a.t, a.level, a.type, a.step)
        assert json.loads(r["body"])["text"] == c["text"]
        assert c["t_render_unix"] <= c["t_send_unix"] <= c["t_response_unix"]
        assert c["queued"] is True and c["accepted"] is True and c["queue_interval_ms"] == "unknown"
        assert r["body_bytes"] <= MAX_POST_BYTES and len(c["text"].encode()) <= MAX_POST_BYTES
    # the session file holds the same alerts
    logged = [r for r in read_jsonl(out / "session.jsonl") if r["type"] == "alert"]
    assert [(x["t"], x["level"], x["alert_type"], x["step"]) for x in logged] == \
        [(a.t, a.level, a.type, a.step) for a in want]


def test_every_output_file_begins_with_dryrun_and_header_has_the_fields(session, tmp_path):
    out = tmp_path / "run"
    assert run_cli("--replay", session, "--backend", "mock", "--out", out, "--dry-run") == 0
    files = sorted(p.name for p in out.iterdir())
    assert files == ["cues.jsonl", "events.jsonl", "frames.csv", "mock_gateway.jsonl", "session.jsonl"]
    for f in files:
        assert first_line(out / f) == DRYRUN, f
    hdr = read_jsonl(out / "session.jsonl")[0]
    assert hdr["type"] == "header" and hdr["design"] == "lofi" and hdr["procedure"] == "WL-1"
    for k in ("started_unix", "runtime_commit", "runtime_tracked", "runtime_sha256", "backend", "queue_interval_ms"):
        assert k in hdr
    # build/ is git-ignored: the commit alone does not name the code, the hash does
    assert len(hdr["runtime_sha256"]) == 64 and hdr["runtime_sha256"] == RT.code_sha256(
        (LOFI / "runtime").glob("lofi_*.py"))
    if hdr["runtime_tracked"] is False:
        assert hdr["runtime_commit"].endswith("(runtime untracked)")
    assert isinstance(hdr["started_unix"], float) and hdr["backend"] == "mock"
    frames = read_csv(out / "frames.csv")
    assert frames and {f["image"] for f in frames} == {"none (dry run)"}
    assert any(f["reason"].startswith("obs:object") for f in frames)
    assert "t_cap_unix_nominal" in frames[0] and "t_cap_unix" not in frames[0]  # synthetic, not a capture clock
    assert [float(f["t_cap_engine_s"]) for f in frames] == sorted(float(f["t_cap_engine_s"]) for f in frames)
    # the runtime's own session file replays through the runtime again
    assert run_cli("--replay", out / "session.jsonl", "--out", tmp_path / "again", "--dry-run") == 0


def test_forbidden_ocr_label_never_reaches_the_gateway(session, tmp_path):
    header, obs, _, truth = read_session(session)
    bad = Obs(t=127.0, kind="object", step="mm_primer_f", data={"label": FORBIDDEN}, t_cap=126.8, channel="text")
    lines = [json.dumps({"type": "header", **header})] + [json.dumps({"type": "obs", **asdict(o)})
                                                         for o in sorted(obs + [bad], key=lambda o: o.t)]
    src = tmp_path / "bad.jsonl"
    src.write_text("\n".join(lines) + "\n")
    out = tmp_path / "run"
    assert run_cli("--replay", src, "--out", out, "--dry-run") == 0
    for r in read_jsonl(out / "mock_gateway.jsonl"):
        body = r.get("body", "").lower()
        assert "airworth" not in body and "rii closed" not in body
    ev = [e for e in read_jsonl(out / "events.jsonl") if e.get("event") == "guard"]
    assert any(e["source"] == "evidence" and e["original"] == FORBIDDEN and e["step"] == "mm_primer_f" for e in ev)
    cue = [c for c in read_jsonl(out / "cues.jsonl") if c.get("record") == "cue" and c["type"] == "wrong_object"]
    assert cue and "Observation only" in cue[0]["text"]


def test_scripted_voice_and_switch_inputs_advance_the_engine(session, tmp_path):
    inputs = tmp_path / "inputs.jsonl"
    inputs.write_text('{"t": 1.0, "voice": "Next!"}\n{"t": 2.0, "voice": "hello there"}\n'
                      '{"t": 3.0, "switch": "press"}\n{"t": 4.0, "voice": "repeat"}\n')
    out = tmp_path / "run"
    assert run_cli("--replay", session, "--out", out, "--dry-run", "--inputs", inputs) == 0
    ev = [e for e in read_jsonl(out / "events.jsonl") if e.get("event") == "input"]
    assert [(e["channel"], e["command"]) for e in ev] == [("voice", "next"), ("voice", None), ("switch", "next"),
                                                          ("voice", "repeat")]
    assert ev[0]["obs_step"] is not None and ev[1]["obs_step"] is None
    injected = [r for r in read_jsonl(out / "session.jsonl") if r["type"] == "obs" and r["channel"] == "switch"]
    assert len(injected) == 1 and injected[0]["kind"] == "step_start"
    assert any(c["kind"] == "repeat" for c in read_jsonl(out / "cues.jsonl") if c.get("record") == "cue")


def test_output_directory_inside_the_repo_or_measurements_is_refused(session, tmp_path, capsys, monkeypatch):
    assert run_cli("--replay", session, "--out", ARGLASSES / "build" / "lofi" / "out", "--dry-run") == 2
    assert not (ARGLASSES / "build" / "lofi" / "out").exists()
    assert run_cli("--replay", session, "--out", tmp_path / "measurements" / "x", "--dry-run") == 2
    assert not (tmp_path / "measurements").exists()
    monkeypatch.delenv("ARGLASSES_OUT", raising=False)
    assert run_cli("--replay", session, "--dry-run") == 2  # no --out and no $ARGLASSES_OUT
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path / "env_out"))
    assert run_cli("--replay", session, "--dry-run") == 0 and (tmp_path / "env_out" / "cues.jsonl").exists()
    err = capsys.readouterr().err
    assert "repository checkout" in err and "measurements" in err and "ARGLASSES_OUT" in err
