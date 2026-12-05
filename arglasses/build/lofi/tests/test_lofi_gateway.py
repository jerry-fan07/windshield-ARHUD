"""Gateway client, mock gateway, backends and the cue dispatcher (build/lofi/runtime/lofi_g2_gateway.py,
lofi_mock_gateway.py). Loopback only; no Bluetooth, no aiohttp, no bleak."""
from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

import pytest

LOFI = Path(__file__).resolve().parents[1]
for _p in (LOFI / "runtime", LOFI / "bringup"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_g2_gateway as G  # noqa: E402
from lofi_mock_gateway import MockGateway  # noqa: E402
from assistant.events import Alert  # noqa: E402


def test_defaults_match_the_gateway_docs():
    assert G.DEFAULT_URL == "http://127.0.0.1:8765"
    assert (G.DISPLAY_PATH, G.STATUS_PATH) == ("/api/display", "/api/status")
    assert G.DEFAULT_QUEUE_INTERVAL_MS == 100
    assert G.ENGINE_BUDGET_S == 0.050


def test_mock_speaks_the_gateway_shapes():
    with MockGateway() as m:
        c = G.GatewayClient(m.url, retries=0)
        code, body, err = c.status()
        assert code == 200 and body["glasses"]["ready"] is True and body["server"]["mock"] is True
        r = c.post_display("HELLO", seq=7)
        assert r.accepted and r.queued is True and r.body["mode"] == "fast_text"
        assert r.t_send_unix <= r.t_response_unix
        big = c.post_display("x" * 1001)
        assert big.status == 400 and big.body["accepted"] is False and big.attempts == 1  # 4xx is never retried
        clear = c.post_json("/api/display", {"clear": True})
        assert clear.body == {"accepted": True, "mode": "clear", "queued": False}
        reqs = m.display_requests()
        assert reqs[0]["cue_seq"] == "7" and json.loads(reqs[0]["body"]) == {"text": "HELLO"}


def test_mock_binds_loopback_only():
    with pytest.raises(ValueError):
        MockGateway(host="0.0.0.0")


def test_retries_are_bounded_and_recover_from_5xx():
    with MockGateway(fail_first=1) as m:
        r = G.GatewayClient(m.url, retries=2, backoff_s=0.0).post_display("A")
        assert r.accepted and r.attempts == 2 and len(m.display_requests()) == 2
    with MockGateway(fail_first=10) as m:
        r = G.GatewayClient(m.url, retries=2, backoff_s=0.0).post_display("B")
        assert not r.accepted and r.status == 500 and r.attempts == 3


def test_timeout_is_bounded():
    with MockGateway(delay_s=0.5) as m:
        t0 = time.time()
        r = G.GatewayClient(m.url, timeout_s=0.05, retries=1, backoff_s=0.0).post_display("slow")
        took = time.time() - t0
    assert not r.accepted and r.status is None and r.attempts == 2
    assert took < 1.5


def test_unreachable_gateway_fails_cleanly():
    r = G.GatewayClient("http://127.0.0.1:9", timeout_s=0.2, retries=1, backoff_s=0.0).post_display("x")
    assert not r.accepted and r.status is None and r.error


def test_queue_interval_is_read_from_the_gateway_config(tmp_path):
    cfg = tmp_path / "gateway.yaml"
    cfg.write_text("server:\n  host: 127.0.0.1\nble:\n  text_queue_interval_ms: 20\n  ble_packet_gap_ms: 8\n")
    assert G.read_queue_interval(cfg) == 20
    cfg.write_text("ble:\n  heartbeat_interval_sec: 5\n")
    assert G.read_queue_interval(cfg) == 100  # key absent: the gateway's own default
    assert G.read_queue_interval(None) == "unknown"
    assert G.read_queue_interval(tmp_path / "missing.yaml") == "unknown"
    b = G.GatewayBackend("http://127.0.0.1:1", queue_interval_ms=20)
    assert b.min_spacing_s == pytest.approx(G.SPACING_FACTOR * 0.020)
    assert G.GatewayBackend("http://127.0.0.1:1").min_spacing_s == pytest.approx(G.SPACING_FACTOR * 0.1)


def test_console_backend_prints_the_screen():
    buf = io.StringIO()
    d = G.CueDispatcher(G.ConsoleBackend(stream=buf))
    d.submit(Alert(1.0, "CUE", "info", "s", "Add probe"))
    assert d.close()
    assert "CUE: Add probe" in buf.getvalue() and d.records[0].accepted


def test_dispatcher_spaces_posts_and_logs_monotonic_times():
    with MockGateway() as m:
        backend = G.GatewayBackend(m.url, name="mock", min_spacing_s=0.05)
        got = []
        d = G.CueDispatcher(backend, on_record=got.append)
        t0 = time.time()
        for i in range(3):
            rec = d.submit(Alert(10.0, "ASK", "unverified", f"s{i}", f"I could not confirm item {i}. Please check."))
            assert rec.engine_handoff_s < G.ENGINE_BUDGET_S
        handoff = time.time() - t0
        assert d.close()
        recv = [r["t_recv_unix"] for r in m.display_requests()]
    assert handoff < 0.05  # the engine never waited for the 2 x 50 ms of spacing
    assert [r.seq for r in got] == [0, 1, 2]
    assert all(b - a >= 0.045 for a, b in zip(recv, recv[1:]))
    for r in got:
        assert r.t_render_unix <= r.t_enqueued_unix <= r.t_send_unix <= r.t_response_unix
        assert r.queued is True and r.http_status == 200


def test_repeat_and_back_commands_repost_screens():
    with MockGateway() as m:
        d = G.CueDispatcher(G.GatewayBackend(m.url, name="mock", min_spacing_s=0))
        d.submit(Alert(1.0, "CUE", "info", "a", "first"))
        d.submit(Alert(9.0, "CUE", "info", "b", "second"))
        rep = d.command("repeat")
        back = d.command("back")
        assert d.close()
        bodies = [json.loads(r["body"])["text"] for r in m.display_requests()]
    assert bodies == ["CUE: first", "CUE: second", "CUE: second", "CUE: first"]
    assert (rep.kind, back.kind) == ("repeat", "back")


def test_the_client_ignores_http_proxy_settings(monkeypatch):
    """urllib's default opener follows http_proxy: with a site proxy set and no no_proxy entry, a cue POST to the
    loopback gateway would go to the proxy (and off the host). The client connects directly."""
    monkeypatch.setenv("http_proxy", "http://127.0.0.1:9")
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    for k in ("no_proxy", "NO_PROXY"):
        monkeypatch.delenv(k, raising=False)
    with MockGateway() as m:
        r = G.GatewayClient(m.url, retries=0, timeout_s=1.0).post_display("direct")
        assert r.accepted and len(m.display_requests()) == 1


def test_an_alert_is_not_held_back_by_the_post_spacing():
    with MockGateway() as m:
        d = G.CueDispatcher(G.GatewayBackend(m.url, name="mock", min_spacing_s=0.3))
        d.submit(Alert(1.0, "CUE", "info", "a", "first"))
        d.submit(Alert(1.0, "CUE", "info", "b", "second"))
        d.submit(Alert(1.0, "ALERT", "wrong_object", "b", "Expected A, saw B"))
        assert d.close()
        recs = {r.seq: r for r in d.records}
    assert recs[1].spacing_wait_s > 0.2  # a CUE waits for the drain interval
    assert recs[2].spacing_wait_s == 0.0  # the ALERT does not


def test_retry_records_the_final_send_time_and_every_attempt():
    with MockGateway(fail_first=1) as m:
        d = G.CueDispatcher(G.GatewayBackend(m.url, name="mock", min_spacing_s=0,
                                             client=G.GatewayClient(m.url, retries=2, backoff_s=0.05)))
        d.submit(Alert(1.0, "ALERT", "count", "s", "Counted 3, expected 4"))
        assert d.close()
        rec = d.records[0]
    assert rec.accepted and rec.attempts == 2 and len(rec.attempt_log) == 2
    assert rec.t_send_final_unix == rec.attempt_log[-1]["t_send_unix"] >= rec.t_send_unix + 0.05
    assert rec.attempt_log[0]["status"] == 500 and rec.attempt_log[1]["status"] == 200


def test_a_dropped_held_block_is_logged_as_an_event():
    long = "I could not confirm the pipette_volume for 'Add nuclease-free water to the master mix tube'. Please check."
    events = []
    d = G.CueDispatcher(G.ConsoleBackend(stream=io.StringIO()), on_event=events.append)
    for i in range(3):
        d.submit(Alert(5.0, "ASK", "unverified", f"s{i}", f"Before 'Gate number {i} of the run': {long}",
                       {"check": "value", "gate": f"g{i}"}))
    assert d.close()
    drops = [e for e in events if e["event"] == "held_block_dropped"]
    assert drops and all(dd["reason"] == "lines" for e in drops for dd in e["dropped"])
    assert any(r.dropped for r in d.records)
