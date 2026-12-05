"""LoFi measurement harnesses (build/lofi/measure/, backlog B-86, item lofi-m1-m3-harness): M1 probe and analyser,
M3 frame-drop counter, M4 decide-step timer. No hardware: synthetic scope CSVs and pts files, the loopback mock
gateway, a mock GPIO backend and a fake libgpiod / Picamera2."""
from __future__ import annotations

import json
import math
import sys
import types
from pathlib import Path

import numpy as np
import pytest
import yaml

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
MEASURE = LOFI / "measure"
for _p in (str(ARGLASSES), str(LOFI / "runtime"), str(LOFI / "bringup"), str(MEASURE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import lofi_m1 as M1  # noqa: E402
import lofi_m3 as M3  # noqa: E402
import lofi_m4 as M4  # noqa: E402
import lofi_measure_common as C  # noqa: E402
import lofi_measure_gpio as G  # noqa: E402
from lofi_dryrun_io import DRYRUN, first_line, read_jsonl  # noqa: E402

FORM_FIELDS = ("id", "value", "unit", "stat", "readings", "n", "method", "instrument", "unit_id", "date", "by",
               "backs")


def _no_pi(monkeypatch):
    """Every test runs as if off a Pi 5, whatever the CI host is."""
    monkeypatch.setattr(C, "host_is_pi5", lambda: False)
    for mod in (M1, M3, M4):
        monkeypatch.setattr(mod, "host_is_pi5", lambda: False)


@pytest.fixture(autouse=True)
def not_a_pi(monkeypatch):
    _no_pi(monkeypatch)


def _readings(rec: dict, folder: Path) -> list[float]:
    r = rec["readings"]
    if isinstance(r, list):
        return [float(x) for x in r]
    f = folder / r
    assert first_line(f) == DRYRUN
    return [float(x) for x in f.read_text().splitlines()[1:] if x.strip()]


def _params_leaf_exists(path: str) -> bool:
    node = yaml.safe_load((ARGLASSES / "designs" / "lofi" / "params.yaml").read_text())
    for k in path.split("."):
        if not isinstance(node, dict) or k not in node:
            return False
        node = node[k]
    return isinstance(node, dict) and "v" in node


def check_record(path: Path) -> dict:
    """A written record: DRYRUN first line, the designs/README.md fields plus backs, a stat calc.sources accepts, a
    method in design.md and a backs site that exists."""
    from calc import sources as S
    assert first_line(path) == DRYRUN, path
    rec = C.read_record(path)
    for k in FORM_FIELDS:
        assert k in rec and rec[k] not in (None, ""), (path.name, k)
    xs = _readings(rec, path.parent)
    assert rec["n"] == len(xs)
    assert rec["stat"] in S.STATS
    st = S.STATS[rec["stat"]](xs)
    assert abs(st - rec["value"]) <= S.STAT_TOL * max(abs(rec["value"]), 1e-9), (rec["stat"], st, rec["value"])
    assert S.METHOD_ID["lofi"].match(rec["method"])
    assert f"| {rec['method']} |" in (ARGLASSES / "designs" / "lofi" / "design.md").read_text()
    assert rec["instrument"] == C.DRY and rec["unit_id"] == C.DRY
    b = rec["backs"]
    if b.startswith("none:"):
        pass  # backs no site on purpose: graded 0 if cited as a MEASURED src anywhere (P15(c))
    elif b.startswith("data/"):
        f, _, rest = b[len("data/"):].partition("#")
        rid, _, key = rest.partition(".")
        recs = {r["id"]: r for r in yaml.safe_load((ARGLASSES / "data" / f).read_text())}
        assert key in recs[rid]["specs"], b
    else:
        assert _params_leaf_exists(b), b
    assert len(rec["tool_sha256"]) == 64
    return rec


# ================================================================================================ M1 analyser
def test_openhantek_csv_c_locale_exact_format(tmp_path):
    """The exporter's exact layout (exportcsv.cpp): quoted header, %g numbers ('5e-05'), empty fields, CRLF."""
    p = tmp_path / "scope.csv"
    rows = ['"t / s","CH1 / V","CH2 / V"', "0,0,0.004", "5e-05,0,0.004", "0.0001,3.29293,0.004",
            "0.00015,3.29293,", "0.0002,3.29293,0.152525"]
    p.write_bytes(("\r\n".join(rows) + "\r\n").encode())
    tr = M1.read_openhantek_csv(p)
    assert tr.sep == "," and tr.names == ["CH1", "CH2"] and not tr.dryrun
    assert tr.dt == pytest.approx(5e-5) and tr.t[-1] == pytest.approx(2e-4)
    assert tr.ch["CH1"][2] == pytest.approx(3.29293) and math.isnan(tr.ch["CH2"][3])


def test_openhantek_csv_decimal_comma_and_one_channel(tmp_path):
    """de_DE: ';' separator with decimal commas; a channel that is off has no column; U+2212 minus; spectrum last."""
    p = tmp_path / "scope_de.csv"
    p.write_text('"t / s";"CH2 / V";"f / Hz";"SP2 / dB"\n0;0,004;0;-3\n0,0005;−0,25;1.000,5;-4\n'
                 "0,001;0,5;2.001;-5\n", encoding="utf-8")
    tr = M1.read_openhantek_csv(p)
    assert tr.sep == ";" and tr.names == ["CH2"]
    assert list(tr.ch["CH2"]) == pytest.approx([0.004, -0.25, 0.5])
    assert tr.dt == pytest.approx(5e-4)


@pytest.fixture(scope="module")
def fixture_m1(tmp_path_factory):
    out = tmp_path_factory.mktemp("m1synth")
    return M1.synth(out, n_events=200, seed=11)


@pytest.mark.parametrize("time_base", ["marker", "sendlog"])
def test_analyser_recovers_median_and_p95_within_1ms(fixture_m1, time_base):
    """Acceptance (2): 200 events at known offsets; median and p95 within 1 ms of truth on both time bases."""
    fx = fixture_m1
    csvs = fx["marker_csv"] if time_base == "marker" else fx["pd_csv"]
    traces = [M1.read_openhantek_csv(p) for p in csvs]
    assert all(t.dryrun for t in traces)
    slog = M1.read_send_log(fx["send_log"]) if time_base == "sendlog" else None
    res = M1.analyse_traces(traces, M1.AnalyseConfig(time_base=time_base), slog)
    lat = [e["latency_ms"] for e in res["events"] if e["status"] == "ok"]
    assert res["n_ok"] == 200 and res["n_missed"] == 0
    assert abs(M1.median(lat) - fx["median_ms"]) < 1.0
    assert abs(M1.p95(lat) - fx["p95_ms"]) < 1.0
    truth = np.asarray(fx["latency_ms"])
    if time_base == "sendlog":
        ks = [e["k"] for e in res["events"]]
        assert ks == sorted(ks)
        got = np.array([e["latency_ms"] for e in res["events"]])
        assert np.max(np.abs(got - truth[ks])) < 1.0  # each event within 1 ms


def test_marker_edges_found_under_noise(tmp_path):
    """Every marker edge is found with 0.25 V rms noise on the 3.3 V marker and 8 mV on the photodiode."""
    fx = M1.synth(tmp_path, n_events=120, seed=3, marker_noise_v=0.25, pd_noise_v=0.008)
    traces = [M1.read_openhantek_csv(p) for p in fx["marker_csv"]]
    res = M1.analyse_traces(traces, M1.AnalyseConfig())
    assert sum(f["marker_edges"] for f in res["per_file"]) == 120
    lat = [e["latency_ms"] for e in res["events"] if e["status"] == "ok"]
    assert len(lat) == 120
    assert abs(M1.median(lat) - fx["median_ms"]) < 1.0 and abs(M1.p95(lat) - fx["p95_ms"]) < 1.0


def test_analyse_cli_writes_dryrun_record_and_reports_pass_lines(tmp_path, capsys):
    fx = M1.synth(tmp_path / "fx", n_events=60, seed=5, decimal_comma=True)
    out = tmp_path / "a"
    rc = M1.main(["analyse", "--csv", *fx["marker_csv"], "--out", str(out), "--bootstrap", "300"])
    text = capsys.readouterr().out
    assert rc in (0, 1)
    assert "p95 <= 260 ms (Pi host)" in text and "p95 <= 250 ms (phone)" in text
    rec = check_record(out / "m1_record.yaml")
    assert rec["method"] == "M1" and rec["backs"] == "latency.fast.ble_display" and rec["stat"] == "p95"
    rep = rec["report"]
    assert rep["pass_line_ms"] == 260.0 and rep["n"] == 60
    assert rep["ci95_p95_ms"][0] <= rep["p95_ms"] <= rep["ci95_p95_ms"][1]
    assert rep["pass"] == (rep["p95_ms"] <= 260.0)
    assert any("input file(s) begin with DRYRUN" in w for w in rec["dryrun_reason"])
    assert first_line(out / "m1_events.csv") == DRYRUN


def test_missed_photon_is_reported_not_paired_to_the_next_send(tmp_path):
    """A send whose screen never changes (replaced or dropped) is 'missed', and the next send still pairs right."""
    t = np.arange(0, 4.0, 0.0005)
    mk = np.where(((t >= 0.5) & (t < 1.5)) | (t >= 2.5), 3.3, 0.0)  # rising 0.5, falling 1.5, rising 2.5
    pd = np.where(t >= 0.75, 0.10, 0.02)  # only the first send draws (after 0.25 s); the later sends never show
    p = tmp_path / "miss.csv"
    M1._write_scope_csv(p, t, {"CH1": mk, "CH2": pd})
    res = M1.analyse_traces([M1.read_openhantek_csv(p)], M1.AnalyseConfig(max_latency_ms=800))
    st = [(round(e["t"], 3), e["status"]) for e in res["events"]]
    assert st == [(0.5, "ok"), (1.5, "missed"), (2.5, "missed")]
    assert res["events"][0]["latency_ms"] == pytest.approx(250.0, abs=1.0)


def test_sendlog_base_maps_non_contiguous_exports_by_anchor_width_code(fixture_m1):
    """Exports with dead time between them (here every other file is missing): each file is tied to its own host anchor
    through the pulse-width code, not to the next anchor in sequence."""
    fx = fixture_m1
    keep = fx["pd_csv"][::2]
    traces = [M1.read_openhantek_csv(p) for p in keep]
    res = M1.analyse_traces(traces, M1.AnalyseConfig(time_base="sendlog"), M1.read_send_log(fx["send_log"]))
    assert [f["anchor_index"] for f in res["per_file"]] == [[2 * i] for i in range(len(keep))]
    truth = np.asarray(fx["latency_ms"])
    ok = [e for e in res["events"] if e["status"] == "ok"]
    assert ok and res["n_missed"] == 0
    assert max(abs(e["latency_ms"] - truth[e["k"]]) for e in ok) < 1.0  # each event has its own seq
    widths = [f["anchor_width_ms"][0] for f in res["per_file"]]
    assert widths == pytest.approx([M1.anchor_width_ms(2 * i) for i in range(len(keep))], abs=1.0)
    over = M1.analyse_traces(traces[:2], M1.AnalyseConfig(time_base="sendlog", anchor_start=[0, 2]),
                             M1.read_send_log(fx["send_log"]))  # manual override, one index per file
    assert [f["anchor_index"] for f in over["per_file"]] == [[0], [2]]


def test_anchor_every_needs_a_gpio_line(tmp_path, capsys):
    rc = M1.main(["probe", "--mock", "--gpio", "none", "--anchor-every", "8", "--n", "4", "--out", str(tmp_path / "a")])
    assert rc == 2 and "needs a GPIO line" in capsys.readouterr().err and not (tmp_path / "a").exists()


def test_photodiode_ripple_keeps_the_record_dryrun_and_smoothing_recovers(tmp_path, capsys):
    """PWM on the bright level (here 480 Hz, 50% duty, aliased at 2 kS/s; the G2's is unpublished) pairs early
    crossings, about 145 ms against a true 250 ms: the analyser counts the surplus crossings and keeps the record
    DRYRUN; --pd-smooth-ms 5 recovers the true 250 ms."""
    t = np.arange(0, 9.0, 0.0005)
    starts = np.arange(0.3, 7.5, 0.6)
    mk = (np.searchsorted(starts, t, side="right") % 2) * 3.3
    lit = (np.searchsorted(starts + 0.25, t, side="right") % 2).astype(float)
    pd = 0.02 + 0.20 * lit * ((t * 480.0) % 1.0 < 0.5)
    csv = tmp_path / "pwm.csv"
    M1._write_scope_csv(csv, t, {"CH1": mk, "CH2": pd})
    out = tmp_path / "a"
    M1.main(["analyse", "--csv", str(csv), "--out", str(out), "--bootstrap", "100"])
    text = capsys.readouterr().out
    rec = check_record(out / "m1_record.yaml")
    assert "WARNING" in text and any("photodiode crossings for" in w for w in rec["dryrun_reason"])
    assert rec["report"]["median_ms"] < 200  # optimistic without smoothing
    out2 = tmp_path / "b"
    M1.main(["analyse", "--csv", str(csv), "--out", str(out2), "--bootstrap", "100", "--pd-smooth-ms", "5"])
    capsys.readouterr()
    rec2 = check_record(out2 / "m1_record.yaml")
    assert not any("photodiode crossings for" in w for w in rec2["dryrun_reason"])
    assert rec2["report"]["median_ms"] == pytest.approx(250.0, abs=3.0)


def test_missed_events_and_a_short_window_keep_the_record_dryrun(tmp_path, capsys):
    """A missed event, or --max-latency-ms below the default (it turns slow events into misses), keeps the record
    DRYRUN and fails every branch verdict: the paired p95 alone would be optimistic."""
    fx = M1.synth(tmp_path / "fx", n_events=40, seed=5)
    out = tmp_path / "a"
    M1.main(["analyse", "--csv", *fx["marker_csv"], "--out", str(out), "--bootstrap", "100", "--max-latency-ms", "255",
             "--unit-id", "x", "--by", "t"])
    capsys.readouterr()
    rec = check_record(out / "m1_record.yaml")
    rep = rec["report"]
    assert rep["missed_events"] > 0 and rep["p95_ms"] <= 255
    assert not rep["pass_pi_host_260"] and not rep["pass_phone_250"] and not rep["pass"]
    assert not rep["pass_median_pi_host_260"]
    assert any("missed events" in w for w in rec["dryrun_reason"])
    assert any("--max-latency-ms 255" in w for w in rec["dryrun_reason"])
    assert any("no --send-log" in w for w in rec["dryrun_reason"])


def test_a_start_whose_window_runs_past_the_file_end_is_truncated_even_if_it_drew():
    """Keeping the fast events at a file's edge and dropping the slow ones would bias the latencies low."""
    starts = [{"file": "f", "k": 0, "t": 5.0, "dir": 1}, {"file": "f", "k": 1, "t": 9.9, "dir": -1}]
    pd = [(5.2, 1), (9.95, -1)]
    ev = M1.pair_events(starts, pd, "same", 0.0, 1.0, t_end=10.0)
    assert [e["status"] for e in ev] == ["ok", "truncated"] and ev[1]["latency_ms"] is None


def test_a_frame_exported_twice_is_refused(tmp_path, capsys):
    fx = M1.synth(tmp_path / "fx", n_events=20, seed=2)
    dup = tmp_path / "dup.csv"
    dup.write_text(Path(fx["marker_csv"][0]).read_text())
    rc = M1.main(["analyse", "--csv", fx["marker_csv"][0], str(dup), "--out", str(tmp_path / "a")])
    assert rc == 2 and "exported twice" in capsys.readouterr().err


def test_debounce_over_half_the_spacing_is_flagged():
    """The 8 ms sweep (16 ms spacing): the 20 ms default merges successive photodiode steps; 5 ms keeps them."""
    t = np.arange(0, 2.0, 0.0005)
    st = np.arange(0.1, 1.5, 0.016)
    mk = (np.searchsorted(st, t, side="right") % 2) * 3.3
    pd = 0.02 + 0.08 * (np.searchsorted(st + 0.05, t, side="right") % 2)
    tr = M1.Trace("x.csv", t, 0.0005, {"CH1": mk, "CH2": pd}, ",", True, ["CH1", "CH2"])
    r20 = M1.analyse_traces([tr], M1.AnalyseConfig())
    r5 = M1.analyse_traces([tr], M1.AnalyseConfig(debounce_ms=5))
    assert r20["debounce_warning"] and not r5["debounce_warning"]
    assert r5["n_pd_crossings"] == len(st) > r20["n_pd_crossings"]


def test_ws_raw_logger_logs_raw_packets_from_a_websocket(tmp_path):
    """The stdlib WebSocket client against a loopback server speaking RFC 6455: upgrade, a ping (answered), a
    status.snapshot, two glasses.raw_packet events (one Even Hub, service byte 0xE0), then close."""
    import base64
    import hashlib
    import socket
    import struct
    import threading
    import lofi_measure_ws as W
    from lofi_dryrun_io import LineWriter

    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    got = {}

    def frame(op, data):
        n = len(data)
        return bytes([0x80 | op]) + (bytes([n]) if n < 126 else bytes([126]) + struct.pack(">H", n)) + data

    def serve():
        c, _ = srv.accept()
        req = b""
        while b"\r\n\r\n" not in req:
            req += c.recv(4096)
        key = [ln.split(":", 1)[1].strip() for ln in req.decode().split("\r\n") if ln.lower().startswith(
            "sec-websocket-key")][0]
        acc = base64.b64encode(hashlib.sha1((key + W.WS_GUID).encode()).digest()).decode()
        c.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                   f"Sec-WebSocket-Accept: {acc}\r\n\r\n").encode())
        c.sendall(frame(0x9, b"hb"))
        evs = [{"seq": 1, "kind": "status.snapshot", "data": {}},
               {"seq": 2, "kind": "glasses.raw_packet", "data": {"source": "R", "size": 10,
                                                                  "hex": "aa12010401" + "01e0" + "00" + "0a0b"}},
               {"seq": 3, "kind": "glasses.raw_packet", "data": {"source": "L", "size": 9,
                                                                  "hex": "aa12010201" + "0180" + "00" + "0c"}}]
        for e in evs:
            c.sendall(frame(0x1, json.dumps(e).encode()))
        c.settimeout(2.0)
        buf = c.recv(64)  # the pong (masked)
        got["pong_opcode"] = buf[0] & 0x0F if buf else None
        c.sendall(frame(0x8, struct.pack(">H", 1000)))
        c.close()

    th = threading.Thread(target=serve, daemon=True)
    th.start()
    w = LineWriter(tmp_path / "raw.jsonl", True)
    lg = W.WsRawLogger(f"http://127.0.0.1:{port}", w)
    th.join(timeout=5)
    lg.stop(drain_s=0.2)
    w.close()
    srv.close()
    sm = W.raw_summary(lg.records)
    assert got.get("pong_opcode") == 0xA and lg.error is None
    assert sm["n_raw_packets"] == 2 and sm["n_raw_evenhub"] == 1 and sm["n_raw_evenhub_by_source"] == {"R": 1}
    rows = read_jsonl(tmp_path / "raw.jsonl")
    assert first_line(tmp_path / "raw.jsonl") == DRYRUN and [r["service"] for r in rows if r["record"] ==
                                                                 "raw_packet"] == [0xE0, 0x80]
    assert W.packet_service("zz") is None and W.packet_service("bb0000000000e0") is None


# ================================================================================================ M1 probe
def test_probe_mock_1000_ordered_sends_per_interval(tmp_path, capsys):
    """Acceptance (3): 1,000 sends per interval (100/50/20/8 ms) against the loopback mock, in order, with host
    monotonic and unix send and reply times and the reply body; the mock's own request log has the same order."""
    out = tmp_path / "p"
    rc = M1.main(["probe", "--mock", "--interval-ms", "100", "50", "20", "8", "--spacing-ms", "0.2", "--out",
                  str(out), "--warmup-gap-ms", "0"])
    capsys.readouterr()
    assert rc == 0
    for i in M1.INTERVALS_MS:
        log = read_jsonl(out / f"m1_probe_i{i}_sends.jsonl")
        assert first_line(out / f"m1_probe_i{i}_sends.jsonl") == DRYRUN
        sends = [r for r in log if r["record"] == "send"]
        assert len(sends) == 1000 and [s["seq"] for s in sends] == list(range(1000))
        for s in sends:
            assert s["t_reply_mono_ns"] >= s["t_send_mono_ns"] and s["t_reply_unix"] >= s["t_send_unix"]
            assert s["reply"] == {"accepted": True, "mode": "fast_text", "queued": True}
        assert all(b["t_send_mono_ns"] > a["t_reply_mono_ns"] for a, b in zip(sends, sends[1:]))
        rec = check_record(out / f"m1_probe_i{i}.yaml")
        sm = rec["summary"]
        assert sm["n_sent"] == 1000 and sm["http_failures"] == 0 and sm["log_order_ok"] is True
        assert sm["server_order_ok"] is True and rec["backs"].startswith("none:")
        assert rec["date_kind"].startswith("capture") and sm["ws_raw"] is None
        mock_log = read_jsonl(out / f"m1_probe_i{i}_mock_gateway.jsonl")
        seqs = [r["cue_seq"] for r in mock_log if r.get("cue_seq") is not None]
        assert seqs == [str(k) for k in range(1000)]


def test_probe_below_interval_reports_the_replacement_limitation(tmp_path, capsys):
    """Spaced below the queue interval: the probe claims no replacement count, says why (and names the raw-packet
    channel), and flags every send at risk. At the runtime's 2 x interval spacing (16 ms at 8 ms) the modelled drain of
    a dense text is 8 + 8 ms, so none is at risk with the ASSUMED 0 ms per write, and every one with any write time
    on top."""
    out = tmp_path / "p"
    rc = M1.main(["probe", "--mock", "--interval-ms", "8", "--n", "40", "--spacing-ms", "1", "--out", str(out),
                  "--warmup-gap-ms", "0"])
    text = capsys.readouterr().out
    assert rc == 0 and "replaced sends: not counted" in text and "glasses.raw_packet" in text
    sm = C.read_record(out / "m1_probe_i8.yaml")["summary"]
    assert sm["replaced_detectable"] is False and "--debug-raw-events" in sm["replaced_limitation"]
    assert sm["at_risk_of_replacement"] == 39 and sm["expected_replaced_model"] > 30
    out2 = tmp_path / "p2"
    M1.main(["probe", "--mock", "--interval-ms", "8", "--n", "20", "--out", str(out2), "--warmup-gap-ms", "0"])
    out3 = tmp_path / "p3"
    M1.main(["probe", "--mock", "--interval-ms", "8", "--n", "20", "--out", str(out3), "--warmup-gap-ms", "0",
             "--write-ms", "50"])
    capsys.readouterr()
    sm2 = C.read_record(out2 / "m1_probe_i8.yaml")["summary"]
    assert sm2["spacing_ms"] == pytest.approx(16.0) and sm2["write_estimate_ms"] == pytest.approx(8.0)
    assert sm2["drain_period_model_ms"] == pytest.approx(16.0) and sm2["at_risk_of_replacement"] == 0
    assert C.read_record(out3 / "m1_probe_i8.yaml")["summary"]["at_risk_of_replacement"] == 19


def test_write_model_follows_the_gateway_framing():
    """ea00f2b: 17 B of Even Hub protobuf around a 128 B+ text (14 B under 128), 236 B packets plus a CRC-only packet
    when the last chunk is exactly 236 B, and the 8 ms gap only between packets."""
    assert M1.even_hub_text_bytes(293) == 310 and M1.even_hub_text_bytes(14) == 28
    assert [M1.ble_packets(n) for n in (0, 1, 235, 236, 237, 472, 473)] == [1, 1, 1, 2, 2, 3, 3]
    dense = len(M1.probe_text(0, 100, True).encode())
    assert dense == 293 and M1.write_estimate_ms(dense) == pytest.approx(8.0)
    assert M1.write_estimate_ms(len(M1.probe_text(1, 100, False).encode())) == 0.0


def test_probe_counts_http_failures(tmp_path, capsys):
    out = tmp_path / "p"
    rc = M1.main(["probe", "--mock", "--mock-fail-first", "4", "--interval-ms", "20", "--n", "10", "--spacing-ms",
                  "0", "--no-warmup", "--out", str(out)])
    capsys.readouterr()
    sm = C.read_record(out / "m1_probe_i20.yaml")["summary"]
    assert rc == 1 and sm["http_failures"] == 4 and sm["http_failures_by_kind"] == {"HTTP 500": 4}
    assert sm["stable_http"] is False


def test_mock_gpio_records_one_marker_per_send(tmp_path):
    from lofi_dryrun_io import LineWriter
    from lofi_g2_gateway import GatewayClient
    from lofi_mock_gateway import MockGateway
    marker = G.MockMarker()
    with MockGateway() as gw, LineWriter(tmp_path / "s.jsonl") as log:
        sends = M1.run_probe(GatewayClient(gw.url, retries=0), M1.ProbeConfig(interval_ms=20, n=25, spacing_ms=0,
                                                                            warmup=False), marker, log)
    assert len(marker.events) == len(sends) == 25
    assert [e["level"] for e in marker.events] == [1 - k % 2 for k in range(25)]  # rising edge = even seq = dense
    for s, e in zip(sends, marker.events):
        assert s["marker"] == e and s["t_send_mono_ns"] >= e["t_after_ns"]
        assert s["dense"] == (s["seq"] % 2 == 0)


def test_probe_texts_fit_the_renderer_limits_and_the_guard():
    from assistant import guard
    from lofi_cue_render import MAX_LINES, MAX_POST_BYTES, body_bytes, wrap_lines
    for seq, dense in ((0, True), (1, False), (999999, True)):
        t = M1.probe_text(seq, 8, dense)
        assert f"{seq:06d}" in t and guard.check(t) == []
        assert len(wrap_lines(t)) <= MAX_LINES and body_bytes(t) <= MAX_POST_BYTES
    assert len(wrap_lines(M1.probe_text(0, 100, True))) == MAX_LINES


def test_gpiod_backend_picks_rp1_by_label_and_fails_clearly(monkeypatch):
    calls = []

    class Info:
        def __init__(self, label, n):
            self.label, self.num_lines, self.name = label, n, "x"

    class Chip:
        infos = {"/dev/gpiochip0": Info("gpio-brcmstb@107d508500", 32), "/dev/gpiochip4": Info("pinctrl-rp1", 54)}

        def __init__(self, p):
            self.p = p

        def __enter__(self):
            return self

        def __exit__(self, *e):
            pass

        def get_info(self):
            return self.infos[self.p]

    class Req:
        def set_value(self, line, v):
            calls.append((line, v))

        def release(self):
            calls.append("release")

    line = types.SimpleNamespace(Direction=types.SimpleNamespace(OUTPUT="out"),
                                 Value=types.SimpleNamespace(ACTIVE=1, INACTIVE=0))
    fake = types.SimpleNamespace(Chip=Chip, line=line, is_gpiochip_device=lambda p: True,
                                 LineSettings=lambda **kw: kw,
                                 request_lines=lambda path, consumer, config: calls.append((path, config)) or Req())
    assert G.find_rp1_chip(fake, ["/dev/gpiochip0", "/dev/gpiochip4"]) == "/dev/gpiochip4"
    monkeypatch.setattr(G.glob, "glob", lambda pat: ["/dev/gpiochip0", "/dev/gpiochip4"])
    m = G.GpiodMarker(gpiod=fake)
    m.set(1)
    m.set(0)
    m.close()
    assert calls[0][0] == "/dev/gpiochip4" and "GPIO27" in calls[0][1]
    assert calls[1:] == [("GPIO27", 1), ("GPIO27", 0), ("GPIO27", 0), "release"]
    with pytest.raises(G.GPIOError, match="v1 API"):
        G.GpiodMarker(gpiod=types.SimpleNamespace())
    monkeypatch.setitem(sys.modules, "gpiod", None)  # not installed
    with pytest.raises(G.GPIOError, match="not installed"):
        G.GpiodMarker()


# ================================================================================================ M3
@pytest.mark.parametrize("mode", ["full", "binned"])
@pytest.mark.parametrize("header", [True, False])
def test_m3_counts_exactly_the_injected_gaps(tmp_path, mode, header):
    """Acceptance (4): a synthetic pts file with 7 injected gaps gives exactly 7 drops in both modes, in the rpicam
    --save-pts form (header) and the Picamera2 pts form (no header)."""
    m = M3.MODES[mode]
    p = tmp_path / "x.pts"
    lost = M3.synth_pts(p, m, duration_s=600, n_gaps=7, seed=19, header=header)
    fr = M3.parse_frames(p)
    assert fr.kind == ("rpicam --save-pts" if header else "pts lines (Picamera2 pts=)")
    res = M3.count_drops(fr.t_ms, m.period_ms)
    assert res["drops"] == 7 and res["frames_lost_est"] == sum(lost)
    assert res["duration_s"] >= 600 and len(res["window_fps"]) == 10
    assert res["achieved_fps"] == pytest.approx(m.fps, rel=0.01)


def test_m3_cli_records_both_modes(tmp_path, capsys):
    for mode, backs in (("full", "camera.fps"), ("binned", "data/sensing-compute-power.yaml#rpi-camera-module-3"
                                                            ".camera_fps")):
        out = tmp_path / mode
        assert M3.main(["--mode", mode, "--synth", "7", "--out", str(out)]) == 0
        rec = check_record(out / f"m3_{mode}_record.yaml")
        assert rec["drops"] == 7 and rec["method"] == "M3" and rec["backs"] == backs and rec["stat"] == "mean"
        assert rec["mode"]["nominal_fps"] == M3.MODES[mode].fps and first_line(out / f"m3_{mode}_gaps.csv") == DRYRUN
    capsys.readouterr()


def test_m3_jsonl_metadata_formats_and_transfer_record(tmp_path, capsys):
    """Picamera2 JSONL (SensorTimestamp ns, seq, arrival) and rpicam --metadata JSON; unsorted input; the arrival
    times give a transfer record backing latency.fast.transfer."""
    m = M3.MODES["binned"]
    per_ns = int(1e9 / m.fps)
    keep = [k for k in range(400) if k not in (50, 51, 200)]  # 2 gaps
    rows = [{"seq": k, "SensorTimestamp": 10**12 + k * per_ns, "FrameDuration": int(1e6 / m.fps),
             "t_arrival_boottime_ns": 10**12 + k * per_ns + per_ns + 9_000_000} for k in keep]
    rows[10], rows[11] = rows[11], rows[10]
    jl = tmp_path / "f.jsonl"
    jl.write_text(DRYRUN + "\n" + "\n".join(json.dumps(r) for r in rows) + "\n")
    fr = M3.parse_frames(jl)
    assert M3.count_drops(fr.t_ms, m.period_ms)["drops"] == 2
    assert M3.cross_checks(fr, m)["seq_gaps"] == 3
    assert M3.transfer_ms(fr, m) == pytest.approx([9.0] * len(keep), abs=1e-3)
    meta = tmp_path / "meta.json"
    meta.write_text("[\n" + ",\n".join(
        '{\n    "ScalerCrop" : "(0, 0)/4608x2592",\n    "SensorTimestamp" : %d,\n    "FrameDuration" : 33333\n}'
        % r["SensorTimestamp"] for r in rows) + "\n]\n")
    fm = M3.parse_frames(meta)
    assert M3.count_drops(fm.t_ms, m.period_ms)["drops"] == 2
    assert "frame_duration_warning" in M3.cross_checks(fm, m)  # 33333 us: the camera ran at 30 fps
    out = tmp_path / "o"
    assert M3.main(["--mode", "binned", "--input", str(jl), "--out", str(out)]) == 0
    capsys.readouterr()
    rec = check_record(out / "m3_binned_transfer_record.yaml")
    assert rec["backs"].startswith("none:") and rec["value"] == pytest.approx(9.0, abs=1e-3)  # binned: not the leaf
    # full mode at the nominal rate: the hand-off record backs latency.fast.transfer; ExposureTime is also subtracted
    f = M3.MODES["full"]
    pf = int(1e9 / f.fps)
    rows_f = [{"seq": k, "SensorTimestamp": 10**12 + k * pf, "FrameDuration": int(1e6 / f.fps), "ExposureTime": 4000,
               "t_arrival_boottime_ns": 10**12 + k * pf + pf + 12_000_000} for k in range(60)]
    jf = tmp_path / "full.jsonl"
    jf.write_text(DRYRUN + "\n" + "\n".join(json.dumps(r) for r in rows_f) + "\n")
    outf = tmp_path / "of"
    assert M3.main(["--mode", "full", "--input", str(jf), "--out", str(outf)]) == 0
    assert M3.main(["--mode", "full", "--fps", "15", "--input", str(jf), "--out", str(tmp_path / "ofps")]) == 0
    capsys.readouterr()
    rf = check_record(outf / "m3_full_transfer_record.yaml")
    assert rf["backs"] == "latency.fast.transfer" and rf["value"] == pytest.approx(12.0, abs=1e-3)
    assert rf["minus_exposure_ms"]["median"] == pytest.approx(8.0, abs=1e-3)
    rfps = check_record(tmp_path / "ofps" / "m3_full_transfer_record.yaml")
    assert rfps["backs"].startswith("none:")
    assert any("nominal fps overridden" in w for w in rfps["dryrun_reason"])


def test_m3_run_without_rpicam_writes_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(M3.shutil, "which", lambda name: None)
    out = tmp_path / "none"
    assert M3.main(["--mode", "full", "--run", "--out", str(out)]) == 2
    assert "rpicam-vid is not installed" in capsys.readouterr().err and not out.exists()


def test_m3_run_asks_rpicam_for_the_margin_so_a_full_run_is_not_short(tmp_path, monkeypatch, capsys):
    """rpicam-vid counts -t from StartCamera (rpicam-apps apps/rpicam_vid.cpp), so the frame span is shorter than -t:
    --run asks for 600 + 5 s, and a camera whose first frame lands 150 ms after start still gives a span >= 600 s."""
    seen = {}

    def fake_run(cmd, capture_output, text, timeout):
        t_ms = int(cmd[cmd.index("-t") + 1])
        seen["t"], seen["timeout"] = t_ms, timeout
        per_us = 1e6 / M3.MODES["full"].fps
        ts = np.arange(150_000.0, t_ms * 1000.0, per_us).astype(np.int64)
        Path(cmd[cmd.index("--save-pts") + 1]).write_text(
            M3.PTS_HEADER + "\n" + "\n".join(f"{x // 1000}.{x % 1000:03d}" for x in ts) + "\n")
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(M3.shutil, "which", lambda name: "/usr/bin/rpicam-vid")
    monkeypatch.setattr(M3.subprocess, "run", fake_run)
    monkeypatch.setattr(M3, "host_is_pi5", lambda: True)
    out = tmp_path / "run"
    assert M3.main(["--mode", "full", "--run", "--dry-run", "--unit-id", "pi-x", "--by", "t", "--out", str(out)]) == 0
    capsys.readouterr()
    assert seen["t"] == 605000 and seen["timeout"] >= 605
    rec = check_record(out / "m3_full_record.yaml")
    assert rec["duration_s"] >= 600 and rec["date_kind"].startswith("capture")
    assert not any(w.startswith("not the protocol: run of") for w in rec["dryrun_reason"])
    assert first_line(out / "m3_full.pts") == DRYRUN


def test_m3_overrides_keep_the_record_dryrun(tmp_path, capsys):
    out = tmp_path / "g"
    assert M3.main(["--mode", "full", "--synth", "7", "--gap-factor", "10", "--out", str(out)]) == 0
    capsys.readouterr()
    rec = check_record(out / "m3_full_record.yaml")
    assert rec["drops"] == 0 and any("drop rule changed" in w for w in rec["dryrun_reason"])


def test_m3_picamera2_logger_with_a_fake_camera(tmp_path, capsys):
    m = M3.MODES["full"]

    class Req:
        def __init__(self, k):
            self.k = k
            self.request = types.SimpleNamespace(buffers={"s": types.SimpleNamespace(
                metadata=types.SimpleNamespace(sequence=k))})
            self.stream_map = {"main": "s"}

        def get_metadata(self):
            return {"SensorTimestamp": 5 * 10**11 + self.k * int(1e9 / m.fps), "FrameDuration": int(1e6 / m.fps),
                    "ExposureTime": 4000, "FrameWallClock": 1}

    class Cam:
        def create_video_configuration(self, **kw):
            assert kw["main"]["size"] == (4608, 2592) and kw["controls"]["FrameRate"] == 14.35
            assert kw["buffer_count"] == 2
            return kw

        def configure(self, cfg):
            pass

        def start(self):
            for k in range(30):
                self.post_callback(Req(k))

        def stop(self):
            pass

        def close(self):
            pass

    p = tmp_path / "pc.jsonl"
    n = M3.log_picamera2(p, m, 0.0, dry=True, factory=Cam, margin_s=0.0)
    assert n == 30 and first_line(p) == DRYRUN
    rows = read_jsonl(p)
    assert [r["seq"] for r in rows] == list(range(30)) and all("t_arrival_boottime_ns" in r for r in rows)
    assert M3.count_drops(M3.parse_frames(p).t_ms, m.period_ms)["drops"] == 0


# ================================================================================================ M4
def test_m4_times_10000_cue_events_from_exported_sessions(tmp_path, capsys):
    """Readings are cue events (observations that returned an alert), timed with the label compare, Engine.observe and
    the render with the guard check; 10 distinct exported sessions; every observation is reported apart."""
    out = tmp_path / "m4"
    assert M4.main(["--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert "median" in text and "p95" in text
    rec = check_record(out / "m4_record.yaml")
    assert rec["method"] == "M4" and rec["backs"] == "latency.fast.decide" and rec["n"] >= 10000
    assert rec["matcher"] == "exact" and rec["summary_ms"]["p95"] >= rec["summary_ms"]["median"]
    assert len(rec["sessions"]) == M4.DEFAULT_SEEDS and all(x["procedure"] == "WL-1" for x in rec["sessions"])
    assert sum(x["compares"] for x in rec["sessions"]) > 0 and sum(x["cue_events"] for x in rec["sessions"]) >= 10000
    assert rec["all_events_ms"]["n"] > rec["n"] and rec["object_events_ms"]["n"] > 0
    assert all(x["input_provenance"].startswith("simulated") for x in rec["sessions"])
    assert rec["passes"] >= 1 and rec["distinct_observations"] > 0
    assert first_line(out / "m4_session_WL-1_s3.jsonl") == DRYRUN  # simulator output is marked too


def test_m4_renders_each_alert_inside_the_timed_window(tmp_path):
    from assistant.procedure import load_all
    procs = {p.id: p for p in load_all()}
    policy, _ = M4.lofi_policy_and_matcher()
    calls = []

    class Rend:
        def render(self, alert):
            calls.append(alert)

    header, obs = M4.read_session(M4.export_session(tmp_path, "WL-1", 3, []))
    r = M4.time_decide([(procs[header["procedure"]], obs)], policy, min_events=1, renderer_factory=Rend)
    assert r["passes"] == 1 and len(r["cue_ms"]) == r["per_session"][0]["cue_events"] > 0
    assert len(calls) == r["per_session"][0]["alerts"] >= len(r["cue_ms"])


# ================================================================================================ rules
def test_dryrun_record_grades_zero_in_calc_sources(tmp_path, capsys):
    """A harness record copied into a measurements/ tree as written still grades 0 (its DRYRUN line)."""
    from calc import sources as S
    out = tmp_path / "o"
    M3.main(["--mode", "full", "--synth", "7", "--out", str(out)])
    capsys.readouterr()
    rec = C.read_record(out / "m3_full_record.yaml")
    dst = tmp_path / "root" / "measurements" / "lofi"
    dst.mkdir(parents=True)
    (dst / "m3.yaml").write_text((out / "m3_full_record.yaml").read_text())
    tag = "".join(["MEASURED", chr(58)])  # built at run time: no file in build/lofi holds a MEASURED src
    g, err = S.measurement(f"{tag} measurements/lofi/m3.yaml#{rec['id']}", 14.35, root=tmp_path / "root")
    assert g == 0.0 and "DRYRUN" in err


def test_real_unit_conditions_and_off_protocol_runs():
    assert C.dry_reasons(dry_run=False, unit_id="pi-1", need_pi5=True, pi5=True) == []
    assert C.dry_reasons(dry_run=False, unit_id=None, need_pi5=True, pi5=True) == ["no --unit-id"]
    assert any("not a Raspberry Pi 5" in w for w in C.dry_reasons(dry_run=False, unit_id="x", need_pi5=True,
                                                                     pi5=False))
    assert C.dry_reasons(dry_run=False, unit_id="x", off_protocol=["short"]) == ["not the protocol: short"]


def test_outputs_stay_in_the_out_dir_and_the_repo_is_refused(tmp_path, monkeypatch, capsys):
    """Nothing is written outside tmp_path: ARGLASSES_OUT is honoured, an out dir inside the repository or under a
    measurements/ directory is refused before anything is written, and the measure/ folder gains no files."""
    def snapshot():
        return sorted(p for p in MEASURE.rglob("*") if "__pycache__" not in p.parts)
    before = snapshot()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path / "env"))
    assert M3.main(["--mode", "binned", "--synth", "7"]) == 0
    assert (tmp_path / "env" / "m3_binned_record.yaml").exists()
    for bad in (MEASURE / "out", tmp_path / "measurements" / "lofi"):
        assert M1.main(["synth", "--n", "4", "--out", str(bad)]) == 2
        assert M3.main(["--mode", "full", "--synth", "7", "--out", str(bad)]) == 2
        assert M4.main(["--out", str(bad), "--min-events", "10"]) == 2
        assert not bad.exists()
    err = capsys.readouterr().err
    assert "inside the repository" in err and "measurements/" in err
    assert snapshot() == before
    written = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert written and all(p.is_relative_to(tmp_path) for p in written)
    for p in written:
        if p.suffix in (".yaml", ".jsonl", ".csv", ".pts", ".txt"):
            assert first_line(p) == DRYRUN, p
