#!/usr/bin/env python3
"""LoFi M1 (design.md section 8): display latency from the host POST to the first photon. Probe, analyser and a
synthetic fixture.

    python3 build/lofi/measure/lofi_m1.py probe   --out DIR [--mock | --gateway-url URL] [--interval-ms 100 ...]
                                                  [--gpio none|mock|gpiod] [--unit-id SERIAL --gateway-config FILE]
    python3 build/lofi/measure/lofi_m1.py analyse --csv FILE [FILE ...] --out DIR [--send-log sends.jsonl]
    python3 build/lofi/measure/lofi_m1.py synth   --out DIR            # DRYRUN scope CSVs + send log with known truth

M1 convention (design.md section 2a): from the host timestamp of the `POST /api/display` call to the first photon on
the lens; pass p95 <= 260 ms on the Pi-host branch (data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch
.photon_budget_pi_host_ms) and <= 250 ms on the phone branches (#...photon_budget_with_relay_ms); 1,000 cue-size
updates at the default queue interval (100 ms) and at the minimum stable one (sweep 100 / 50 / 20 / 8 ms; "stable"
means no dropped or reordered cue in 1,000 sends).

probe. POSTs cue-size texts to men-g2-ble-gateway (or the in-process mock) one at a time, each carrying a sequence id,
spaced like the runtime spaces non-ALERT cues: the next POST leaves no earlier than SPACING_FACTOR (2) x the queue
interval after the previous reply (runtime/lofi_g2_gateway.py CueDispatcher). With --pattern alternate (default) even
sequence ids are a dense screen (ten wrapped lines of '#', the renderer's MAX_LINES x CHARS_PER_LINE bound) and odd ids
a one-line screen, so a photodiode at the eyebox sees one luminance step per drawn cue. Each send logs host monotonic
and unix times of the POST call and the reply, the reply body and, with --gpio, the marker write times. The marker
line toggles at each send (--marker-mode toggle), so every marker edge on scope CH1 is a send, rising for a dense
(even) screen. What the gateway API cannot tell (scout 4, men-g2-ble-gateway at ea00f2b): a POST always answers
{"accepted": true, "mode": "fast_text", "queued": true}; the queue keeps only the newest pending text, drains every
text_queue_interval_ms, and no endpoint or WebSocket event reports a send, a replacement or a draw. So the probe counts
HTTP-level failures, checks the order of the log (and of the mock's own request log), and estimates the sends at risk
of replacement from the send gaps; it never claims a replacement count. The photodiode trace (missed events) or video
of the sequence ids is what shows a cue that was not drawn.

analyse. Reads OpenHantek6022 CSV exports (exportcsv.cpp, read 2026-12-05: one header row '"t / s","CH1 / V",...',
no metadata, t = row x interval from the buffer start, values from QLocale().toString(), ';' separator with a decimal
comma). Finds each marker edge (time base `marker`) or, with no marker channel, maps the probe's host send log onto
the trace through anchor pulses on the photodiode channel (time base `sendlog`), then takes the first photodiode
threshold crossing after each start. Reports per-event latency, median, p95 (numpy linear interpolation, as
calc/sources.py), bootstrap 95% CIs, and pass/fail against 260 / 250 ms.

Records. Each run writes a record in the designs/README.md measurement form plus `backs:` (P15(c)) to --out or
$ARGLASSES_OUT only; its first line is DRYRUN unless the real-unit conditions hold (probe: --unit-id on a Raspberry
Pi 5, the real gateway, its config read and equal to the run's interval, 1,000 sends; analyse: --unit-id, no DRYRUN
input, at least 1,000 paired events). Even then the user reviews it and copies it into measurements/ by hand.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lofi_measure_common import (DRYRUN, INSTRUMENT_PHOTODIODE, INSTRUMENT_PI5, INSTRUMENT_SCOPE,  # noqa: E402
                                 HarnessError, LineWriter, OutDirError, bootstrap_ci, dry_reasons, host_is_pi5,
                                 input_is_dryrun, median, p95, read_text_skip_dryrun, record_comment,
                                 record_with_readings, resolve_out, stamp, summary_ms, write_csv, write_record)
from lofi_measure_gpio import GPIOError, open_marker  # noqa: E402

from lofi_cue_render import CHARS_PER_LINE, MAX_LINES, MAX_POST_BYTES, body_bytes, wrap_lines  # noqa: E402
from lofi_dryrun_io import read_jsonl  # noqa: E402
from lofi_g2_gateway import DEFAULT_URL, SPACING_FACTOR, GatewayClient, read_queue_interval  # noqa: E402

TOOL = "lofi_m1.py"
METHOD = "M1"
INTERVALS_MS = (100, 50, 20, 8)  # design.md section 8 row M1: "sweep 100/50/20/8 ms"
SENDS_PER_RUN = 1000  # design.md section 8 row M1: "1,000 cue-size updates"
EVENTS_MIN = 1000  # the same 1,000 updates, as paired photon events
PASS_PI_HOST_MS = 260.0  # data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch.photon_budget_pi_host_ms
PASS_PHONE_MS = 250.0  # data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch.photon_budget_with_relay_ms
GATEWAY_COMMIT = "ea00f2b56754368946d7cb53ff4f8c43b17745c8"  # men-g2-ble-gateway commit the API facts were read at
BLE_PACKET_PAYLOAD_B = 236  # men-g2-ble-gateway mentraos/g2/constants.py L21 MAX_PACKET_PAYLOAD (ea00f2b)
BLE_PACKET_GAP_MS = 8.0  # men-g2-ble-gateway mentraos/g2/client.py L78 ble_packet_gap_ms default (ea00f2b)
WRITE_MARGIN_PACKETS = 1  # ASSUMED: one packet of EvenHub framing around the text; replace from M1 raw-packet logs
PROBE_TIMEOUT_S = 2.0  # ASSUMED: tool setting; a timeout counts as an HTTP failure (the first POST builds the page)
ANCHOR_PULSE_MS = 5.0  # tool setting: anchor LED pulse, far shorter than any drawn screen (>= one 16.7 ms G2 frame)
ANCHOR_GAP_MS = 1000.0  # tool setting: quiet time before and after an anchor, longer than the expected photon time
WARMUP_GAP_MS = 1000.0  # tool setting: after the warm-up POST (the first cue after connecting rebuilds the page)
BACKS_PROBE = "latency.fast.gateway_queue"
BACKS_ANALYSE = "latency.fast.ble_display"
FILL = "#" * (CHARS_PER_LINE - 1)  # one wrapped line per word with one character to spare (lofi_cue_render bound)

# Analyser defaults (CLI options). Each is a tool setting, documented in build/lofi/measure/README.md.
MARKER_THRESHOLD_V = 1.65  # derived: midpoint of the 0-3.3 V GPIO swing (RP1 V_OL <= 0.4 V, V_OH >= 2.9 V)
MARKER_HYSTERESIS_V = 0.3  # tool setting: band around the threshold an edge must cross
PD_HYSTERESIS_FRAC = 0.2  # tool setting: band = 0.2 x (p95 - p5) of the photodiode channel in each file
DEBOUNCE_MS = 20.0  # derived: at least one G2 frame, 1000 / 60 Hz = 16.7 ms (data/cots-display-glasses.yaml#even-realities-g2.refresh_hz)
MAX_LATENCY_MS = 1000.0  # tool setting: a crossing later than this after its start is not paired to it
ANCHOR_MIN_MS, ANCHOR_MAX_MS, ANCHOR_QUIET_MS = 2.0, 10.0, 200.0  # tool settings for the anchor pulse search

REPLACED_LIMITATION = (
    "replaced sends: not detectable through the gateway API (men-g2-ble-gateway ea00f2b: POST /api/display answers "
    "{accepted: true, mode: fast_text, queued: true} whether the text is later sent, replaced in the queue by a newer "
    "POST or skipped as identical; the WebSocket is broadcast-only and no event or status field reports a BLE send, a "
    "replacement or a draw). Counted here: HTTP-level failures and log order only; at_risk_of_replacement is a model "
    "estimate from the send gaps; the photodiode trace (analyse: missed events) or video of the sequence ids shows "
    "what was drawn.")


# ================================================================================================ probe
def probe_text(seq: int, interval_ms: int, dense: bool) -> str:
    """A cue-size text with its sequence id. Dense: ten wrapped lines (MAX_LINES), within MAX_POST_BYTES."""
    head = f"M1 {seq:06d} i{interval_ms}"
    text = " ".join([head] + [FILL] * (MAX_LINES - 1)) if dense else head
    if len(wrap_lines(text)) > MAX_LINES or body_bytes(text) > MAX_POST_BYTES:
        raise HarnessError(f"probe text for seq {seq} exceeds the renderer limits")
    return text


def is_dense(seq: int, pattern: str) -> bool:
    return pattern == "dense" or (pattern == "alternate" and seq % 2 == 0)


def write_estimate_ms(text_bytes: int) -> float:
    """BLE write time of one text: (ceil(bytes / 236) + 1 framing packet, ASSUMED) x 8 ms packet gap."""
    return (math.ceil(text_bytes / BLE_PACKET_PAYLOAD_B) + WRITE_MARGIN_PACKETS) * BLE_PACKET_GAP_MS


def _sleep_until(t_mono_ns: int) -> float:
    wait = (t_mono_ns - time.monotonic_ns()) / 1e9
    if wait > 0:
        time.sleep(wait)
    return max(0.0, wait)


@dataclass
class ProbeConfig:
    interval_ms: int
    n: int = SENDS_PER_RUN
    spacing_ms: float | None = None  # None: SPACING_FACTOR x interval (the runtime's rule)
    pattern: str = "alternate"
    marker_mode: str = "toggle"  # toggle | pulse | none
    pulse_ms: float = 2.0
    anchor_every: int = 0
    anchor_pulse_ms: float = ANCHOR_PULSE_MS
    anchor_gap_ms: float = ANCHOR_GAP_MS
    warmup: bool = True
    warmup_gap_ms: float = WARMUP_GAP_MS
    write_ms: float | None = None

    @property
    def spacing_s(self) -> float:
        return (self.spacing_ms if self.spacing_ms is not None else SPACING_FACTOR * self.interval_ms) / 1000.0


def _post(client: GatewayClient, text: str, seq: int | None) -> dict:
    t0n, t0u = time.monotonic_ns(), time.time()
    res = client.post_display(text, seq)
    t1n, t1u = time.monotonic_ns(), time.time()
    return {"t_send_mono_ns": t0n, "t_send_unix": t0u, "t_reply_mono_ns": t1n, "t_reply_unix": t1u,
            "rtt_ms": (t1n - t0n) / 1e6, "http_status": res.status, "reply": res.body, "accepted": res.accepted,
            "queued": res.queued, "error": res.error, "attempts": res.attempts}


def run_probe(client: GatewayClient, cfg: ProbeConfig, marker, log: LineWriter, seq0: int = 0) -> list[dict]:
    """POST cfg.n texts one at a time; log one record per send. Returns the send records."""
    sends: list[dict] = []
    if cfg.warmup:
        r = _post(client, f"M1 ready i{cfg.interval_ms}", None)
        log.json({"record": "warmup", "note": "first POST after start: may rebuild the page (design.md M1)", **r})
        time.sleep(cfg.warmup_gap_ms / 1000.0)
    last_reply_ns = None
    prev_send_ns = None
    for k in range(cfg.n):
        seq = seq0 + k
        if cfg.anchor_every and k % cfg.anchor_every == 0:
            time.sleep(cfg.anchor_gap_ms / 1000.0)
            on = marker.set(1)
            time.sleep(cfg.anchor_pulse_ms / 1000.0)
            off = marker.set(0)
            log.json({"record": "anchor", "k": k // cfg.anchor_every, "before_seq": seq,
                      "t_on_before_ns": on["t_before_ns"], "t_on_after_ns": on["t_after_ns"],
                      "t_off_after_ns": off["t_after_ns"], "t_unix": time.time()})
            time.sleep(cfg.anchor_gap_ms / 1000.0)
            wait = 0.0
        elif last_reply_ns is not None:
            wait = _sleep_until(last_reply_ns + int(cfg.spacing_s * 1e9))
        else:
            wait = 0.0
        dense = is_dense(seq, cfg.pattern)
        text = probe_text(seq, cfg.interval_ms, dense)
        mk = None
        if cfg.marker_mode == "toggle":
            mk = marker.set(1 if seq % 2 == 0 else 0)  # rising edge = even seq = dense screen
        elif cfg.marker_mode == "pulse":
            mk = marker.set(1)
        r = _post(client, text, seq)
        if cfg.marker_mode == "pulse":
            _sleep_until(mk["t_before_ns"] + int(cfg.pulse_ms * 1e6))
            off = marker.set(0)
            mk = {**mk, "t_off_after_ns": off["t_after_ns"]}
        rec = {"record": "send", "k": k, "seq": seq, "dense": dense, "text_bytes": len(text.encode("utf-8")),
               "body_bytes": body_bytes(text), "spacing_wait_ms": round(wait * 1000, 3),
               "gap_from_prev_send_ms": None if prev_send_ns is None else (r["t_send_mono_ns"] - prev_send_ns) / 1e6,
               "marker": mk, "marker_to_send_us": None if mk is None else (r["t_send_mono_ns"] - mk["t_after_ns"]) / 1e3,
               **r}
        log.json(rec)
        sends.append(rec)
        last_reply_ns, prev_send_ns = r["t_reply_mono_ns"], r["t_send_mono_ns"]
    return sends


def probe_summary(sends: list[dict], cfg: ProbeConfig, server_seqs: list | None) -> dict:
    """HTTP failures, order checks and the replacement model estimate for one interval."""
    fails: dict[str, int] = {}
    for s in sends:
        if s["accepted"]:
            continue
        why = (f"HTTP {s['http_status']}" if s["http_status"] not in (None, 200)
               else ("accepted false" if s["http_status"] == 200 else f"no reply: {s['error']}"))
        fails[why] = fails.get(why, 0) + 1
    seqs = [s["seq"] for s in sends]
    log_order_ok = all(b > a for a, b in zip(seqs, seqs[1:])) and all(
        b["t_send_mono_ns"] > a["t_reply_mono_ns"] - 1 for a, b in zip(sends, sends[1:]))
    if server_seqs is None:
        server_order_ok, server_note = None, "not observable on the real gateway (no request log or ack in its API)"
    else:
        sent = [str(s) for s in seqs]
        server_order_ok = [str(x) for x in server_seqs] == sent
        server_note = "mock request log order equals the send order" if server_order_ok else (
            "mock request log order differs from the send order")
    w_est = cfg.write_ms if cfg.write_ms is not None else max(
        (write_estimate_ms(s["text_bytes"]) for s in sends), default=0.0)
    period = cfg.interval_ms + w_est  # one drain: the queue sleep plus a BLE write (client.py _text_queue_loop)
    gaps = [(b["t_send_mono_ns"] - a["t_reply_mono_ns"]) / 1e6 for a, b in zip(sends, sends[1:])]
    at_risk = sum(1 for g in gaps if g < period)
    expected_replaced = sum(max(0.0, 1.0 - g / period) for g in gaps)
    rtt = [s["rtt_ms"] for s in sends if s["accepted"]]
    mk = [s["marker_to_send_us"] for s in sends if s.get("marker_to_send_us") is not None]
    n_fail = sum(fails.values())
    return {"interval_ms": cfg.interval_ms, "n_sent": len(sends), "n_accepted": len(sends) - n_fail,
            "http_failures": n_fail, "http_failures_by_kind": fails, "log_order_ok": log_order_ok,
            "server_order_ok": server_order_ok, "server_order_note": server_note,
            "stable_http": n_fail == 0 and log_order_ok and server_order_ok is not False,
            "replaced_detectable": False, "replaced_limitation": REPLACED_LIMITATION,
            "drain_period_model_ms": round(period, 3), "write_estimate_ms": round(w_est, 3),
            "at_risk_of_replacement": at_risk, "expected_replaced_model": round(expected_replaced, 2),
            "send_gap_ms": summary_ms(gaps), "rtt_ms": summary_ms(rtt), "marker_to_send_us": summary_ms(mk),
            "spacing_ms": round(cfg.spacing_s * 1000, 3)}


def cmd_probe(a) -> int:
    out = resolve_out(a.out)
    intervals = a.interval_ms or [100]
    marker_mode = a.marker_mode if a.gpio != "none" else "none"
    if a.anchor_every and marker_mode != "none":
        raise HarnessError("anchors share the GPIO line: use --marker-mode none with --anchor-every (send-log time "
                           "base; the line drives an LED at the photodiode)")
    cfg_qi = read_queue_interval(a.gateway_config)
    pi5 = host_is_pi5()
    rc = 0
    for interval in intervals:
        cfg = ProbeConfig(interval_ms=interval, n=a.n, spacing_ms=a.spacing_ms, pattern=a.pattern,
                          marker_mode=marker_mode, pulse_ms=a.pulse_ms,
                          anchor_every=a.anchor_every, anchor_pulse_ms=a.anchor_pulse_ms, anchor_gap_ms=a.anchor_gap_ms,
                          warmup=not a.no_warmup, warmup_gap_ms=a.warmup_gap_ms if not a.mock else min(
                              a.warmup_gap_ms, 50.0), write_ms=a.write_ms)
        off = []
        if a.mock:
            off.append("the in-process mock gateway (no BLE, no queue, no glasses)")
        if cfg.n < SENDS_PER_RUN:
            off.append(f"{cfg.n} sends < {SENDS_PER_RUN}")
        if not a.mock and cfg_qi != interval:
            off.append(f"gateway ble.text_queue_interval_ms is {cfg_qi} (give --gateway-config; it must equal "
                       f"{interval})")
        why = dry_reasons(dry_run=a.dry_run, unit_id=a.unit_id, need_pi5=True, pi5=pi5, off_protocol=off)
        dry = bool(why)
        base = f"m1_probe_i{interval}"
        mock = None
        try:
            if a.mock:
                from lofi_mock_gateway import MockGateway
                mock = MockGateway(delay_s=a.mock_delay_ms / 1000.0, fail_first=a.mock_fail_first).start()
                url = mock.url
            else:
                url = a.gateway_url or DEFAULT_URL
            client = GatewayClient(url, timeout_s=a.timeout_s, retries=0)
            marker = open_marker(a.gpio, a.gpio_chip, a.gpio_line)
            try:
                with LineWriter(out / f"{base}_sends.jsonl", dry) as log:
                    log.json({"record": "header", "tool": f"{TOOL} probe", "interval_ms": interval, "n": cfg.n,
                              "spacing_ms": round(cfg.spacing_s * 1000, 3), "pattern": cfg.pattern,
                              "marker_mode": cfg.marker_mode, "gpio": a.gpio, "gpio_line": a.gpio_line,
                              "anchor_every": cfg.anchor_every, "gateway_url": url, "mock": bool(a.mock),
                              "gateway_config_interval_ms": cfg_qi, "gateway_commit_read": GATEWAY_COMMIT,
                              "clock": "time.monotonic_ns (CLOCK_MONOTONIC) and time.time()",
                              "dryrun": dry, "dryrun_reason": why})
                    sends = run_probe(client, cfg, marker, log)
            finally:
                marker.close()
            server = None
            if mock is not None:
                server = [r.get("cue_seq") for r in mock.display_requests() if r.get("cue_seq") is not None]
                mock.write_log(out / f"{base}_mock_gateway.jsonl")
        finally:
            if mock is not None:
                mock.stop()
        s = probe_summary(sends, cfg, server)
        if not s["stable_http"]:
            rc = 1
        rtt = [x["rtt_ms"] for x in sends if x["accepted"]] or [float("nan")]
        rec, _ = record_with_readings(
            out, base, rtt, dry, rec_id=f"lofi-m1-probe-i{interval}-{stamp()}", value=round(p95(rtt), 4),
            unit="ms", stat="p95", method=METHOD, backs=a.backs or BACKS_PROBE, unit_id=a.unit_id,
            instrument=a.instrument or INSTRUMENT_PI5, by=a.by, tool=f"{TOOL} probe",
            extra={"measures": "host round trip of POST /api/display (POST call to HTTP reply), accepted sends; the "
                               "reply means enqueued, not drawn",
                   "backs_note": "the probe half of M1: it finds the shortest queue interval with no HTTP failure "
                                 "or reorder, and latency.fast.gateway_queue is derived as half that interval (the "
                                 "leaf's own rule); this record's value is the HTTP round trip, not the leaf's "
                                 "value, so it can back the leaf only as a named input of a derived: src (cited as "
                                 "MEASURED it fails the 2% value check)",
                   "summary": s, "sends_file": f"{base}_sends.jsonl", "dryrun_reason": why or None,
                   "conditions_not_checked": "full load (glasses.mic_audio streaming, a crop upload every 5 s over "
                                             "2.4 GHz Wi-Fi; design.md M1) is not seen by this tool"})
        path = write_record(out / f"{base}.yaml", rec, dry, record_comment(f"{TOOL} probe", why))
        tag = "DRYRUN " if dry else ""
        print(f"{tag}M1 probe at queue interval {interval} ms ({'mock' if a.mock else url}): "
              f"{s['n_sent']} sent, {s['n_accepted']} accepted, {s['http_failures']} HTTP failures "
              f"{s['http_failures_by_kind'] or ''}")
        print(f"  order: log {'ok' if s['log_order_ok'] else 'BROKEN'}; server: {s['server_order_note']}")
        print(f"  round trip ms: median {s['rtt_ms'].get('median')} p95 {s['rtt_ms'].get('p95')}; send gap ms "
              f"median {s['send_gap_ms'].get('median')} (spacing {s['spacing_ms']} ms)")
        print(f"  at risk of replacement (gap < {s['drain_period_model_ms']} ms drain model): "
              f"{s['at_risk_of_replacement']}; expected replaced (model) {s['expected_replaced_model']}")
        print(f"  {REPLACED_LIMITATION}")
        if why:
            print(f"  record stays DRYRUN: {'; '.join(why)}")
        print(f"wrote {path} and {base}_sends.jsonl" + (" (first line DRYRUN)" if dry else ""))
    return rc


# ================================================================================================ analyser
@dataclass
class Trace:
    path: str
    t: np.ndarray
    dt: float
    ch: dict
    sep: str
    dryrun: bool
    names: list = field(default_factory=list)

    @property
    def t_end(self) -> float:
        return float(self.t[-1]) if len(self.t) else 0.0


def _num(s: str, decimal_comma: bool) -> float:
    s = s.strip().replace("−", "-")
    if not s:
        return float("nan")
    if decimal_comma:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return float("nan")


def read_openhantek_csv(path) -> Trace:
    """An OpenHantek6022 CSV export (exportcsv.cpp ExporterCSV::fillHeaders / fillData). One quoted header row, then one
    row per sample; ';' separator means a decimal comma (the exporter's rule); U+2212 minus and empty fields (NaN) are
    accepted; CRLF too. A synthetic fixture's DRYRUN first line is skipped and noted. t is rebuilt as row x the median
    step, because each value carries only 6 significant digits (QLocale 'g')."""
    raw = Path(path).read_text(encoding="utf-8", errors="replace").lstrip("﻿")
    lines = raw.splitlines()
    dry = bool(lines) and lines[0].strip() == DRYRUN
    if dry:
        lines = lines[1:]
    while lines and not lines[0].strip():
        lines = lines[1:]
    if not lines:
        raise HarnessError(f"{path}: empty")
    header = lines[0]
    sep = ";" if '";"' in header else ","
    names = [h.strip().strip('"').strip() for h in header.split(sep)]
    if not names or not names[0].endswith("/ s"):
        raise HarnessError(f"{path}: first column is {names[:1]}, not the OpenHantek time column '\"t / s\"'")
    cols = []
    for i, nm in enumerate(names[1:], 1):
        if nm.endswith(" / Hz"):
            break  # spectrum columns follow; group separators may split them in non-C locales
        if nm.endswith(" / V"):
            cols.append((i, nm[: -len(" / V")].strip()))
    rows = [ln.split(sep) for ln in lines[1:] if ln.strip()]
    dec = sep == ";"
    t_raw = np.array([_num(r[0], dec) for r in rows])
    ch = {nm: np.array([_num(r[i], dec) if i < len(r) else float("nan") for r in rows]) for i, nm in cols}
    good = np.isfinite(t_raw)
    d = np.diff(t_raw[good])
    if not len(d) or not np.median(d) > 0:
        raise HarnessError(f"{path}: no usable time column")
    step = float(np.median(d))
    t = t_raw[good][0] + np.arange(len(rows)) * step
    return Trace(str(path), t, step, ch, sep, dry, [nm for _, nm in cols])


def hysteresis_transitions(t: np.ndarray, v: np.ndarray, thr: float, band: float) -> list[tuple[float, int]]:
    """State changes of v with hysteresis [thr - band/2, thr + band/2]. Each is timed where v crosses thr, by linear
    interpolation between the two samples around that crossing. Returns [(time, +1 rising | -1 falling)]."""
    upper, lower = thr + band / 2, thr - band / 2
    ok = np.isfinite(v)
    hi = np.flatnonzero(ok & (v >= upper))
    lo = np.flatnonzero(ok & (v <= lower))
    if not len(hi) or not len(lo):
        return []
    state = 1 if hi[0] < lo[0] else 0
    pos = int(min(hi[0], lo[0]))
    out = []
    while True:
        arr = lo if state == 1 else hi
        j = int(np.searchsorted(arr, pos, side="right"))
        if j >= len(arr):
            break
        k = int(arr[j])
        i = k - 1
        if state == 1:
            while i > pos and not (v[i] > thr):
                i -= 1
        else:
            while i > pos and not (v[i] < thr):
                i -= 1
        v0, v1 = v[i], v[i + 1]
        frac = (thr - v0) / (v1 - v0) if np.isfinite(v0) and np.isfinite(v1) and v1 != v0 else 0.0
        frac = min(1.0, max(0.0, frac))
        out.append((float(t[i] + frac * (t[i + 1] - t[i])), -1 if state == 1 else 1))
        state, pos = 1 - state, k
    return out


def debounce(trs: list[tuple[float, int]], window_s: float) -> list[tuple[float, int]]:
    """Drop transitions within window_s of the last accepted one, and any that leave the level unchanged."""
    out, last_t, state = [], -math.inf, None
    for t, d in trs:
        if t - last_t < window_s:
            continue
        if state is not None and d == state:
            continue
        out.append((t, d))
        last_t, state = t, d
    return out


def split_anchors(trs, min_s: float, max_s: float, quiet_s: float):
    """Anchor pulses (a rise then a fall min_s..max_s apart, with no other transition within quiet_s on either side)
    and the remaining transitions."""
    anchors, keep, i = [], [], 0
    while i < len(trs):
        t, d = trs[i]
        if d == 1 and i + 1 < len(trs) and trs[i + 1][1] == -1:
            w = trs[i + 1][0] - t
            before = t - trs[i - 1][0] if i > 0 else math.inf
            after = trs[i + 2][0] - trs[i + 1][0] if i + 2 < len(trs) else math.inf
            if min_s <= w <= max_s and before >= quiet_s and after >= quiet_s:
                anchors.append(t)
                i += 2
                continue
        keep.append(trs[i])
        i += 1
    return anchors, keep


def pair_events(starts: list[dict], pd: list[tuple[float, int]], polarity: str, min_s: float, max_s: float,
                t_end: float) -> list[dict]:
    """In order: each start takes the first unused photodiode crossing in (t + min_s, t + max_s] whose direction fits
    (polarity 'same': the start's direction, 'opposite': the reverse, 'any'). A start whose window runs past the end of
    the file and finds nothing is 'truncated', else 'missed'."""
    out, j = [], 0
    for s in starts:
        want = None if polarity == "any" or not s.get("dir") else (s["dir"] if polarity == "same" else -s["dir"])
        while j < len(pd) and pd[j][0] <= s["t"] + min_s:
            j += 1
        jj = j
        while jj < len(pd) and pd[jj][0] <= s["t"] + max_s and want is not None and pd[jj][1] != want:
            jj += 1
        ev = {**s}
        if jj < len(pd) and pd[jj][0] <= s["t"] + max_s:
            ev.update(status="ok", t_pd=pd[jj][0], pd_dir=pd[jj][1], latency_ms=(pd[jj][0] - s["t"]) * 1000.0)
            j = jj + 1
        else:
            ev.update(status="truncated" if s["t"] + max_s > t_end else "missed", t_pd=None, pd_dir=None,
                      latency_ms=None)
        out.append(ev)
    return out


def pd_threshold(v: np.ndarray, thr, frac: float) -> tuple[float, float]:
    x = v[np.isfinite(v)]
    lo, hi = (float(np.percentile(x, 5)), float(np.percentile(x, 95))) if len(x) else (0.0, 0.0)
    span = hi - lo
    t = (lo + hi) / 2 if thr in (None, "auto") else float(thr)
    return t, max(frac * span, 1e-9)


def read_send_log(path) -> tuple[dict, list[dict], list[dict]]:
    recs = read_jsonl(path)
    header = next((r for r in recs if r.get("record") == "header"), {})
    sends = [r for r in recs if r.get("record") == "send"]
    anchors = [r for r in recs if r.get("record") == "anchor"]
    return header, sends, anchors


@dataclass
class AnalyseConfig:
    time_base: str = "marker"
    marker_ch: str = "CH1"
    pd_ch: str = "CH2"
    marker_threshold_v: float = MARKER_THRESHOLD_V
    marker_hysteresis_v: float = MARKER_HYSTERESIS_V
    marker_edge: str = "both"
    marker_debounce_ms: float = 1.0
    pd_threshold: object = "auto"
    pd_hysteresis_frac: float = PD_HYSTERESIS_FRAC
    pd_polarity: str = "same"
    debounce_ms: float = DEBOUNCE_MS
    min_latency_ms: float = 0.0
    max_latency_ms: float = MAX_LATENCY_MS
    anchor_min_ms: float = ANCHOR_MIN_MS
    anchor_max_ms: float = ANCHOR_MAX_MS
    anchor_quiet_ms: float = ANCHOR_QUIET_MS
    anchor_start: int = 0


def analyse_traces(traces: list[Trace], cfg: AnalyseConfig, send_log: tuple | None = None) -> dict:
    """Pair starts (marker edges or mapped sends) with photodiode crossings in every trace. Returns events + notes."""
    events, notes, per_file = [], [], []
    sends, anchors_log, header = ([], [], {}) if send_log is None else (send_log[1], send_log[2], send_log[0])
    a_ptr = cfg.anchor_start
    for tr in traces:
        if cfg.pd_ch not in tr.ch:
            raise HarnessError(f"{tr.path}: no '{cfg.pd_ch} / V' column (has {tr.names})")
        v = tr.ch[cfg.pd_ch]
        thr, band = pd_threshold(v, cfg.pd_threshold, cfg.pd_hysteresis_frac)
        raw = hysteresis_transitions(tr.t, v, thr, band)
        info = {"file": Path(tr.path).name, "samples": len(tr.t), "dt_ms": round(tr.dt * 1000, 6),
                "pd_threshold_v": round(thr, 6), "pd_band_v": round(band, 6)}
        if cfg.time_base == "marker":
            if cfg.marker_ch not in tr.ch:
                raise HarnessError(f"{tr.path}: no '{cfg.marker_ch} / V' marker column (has {tr.names}); without a "
                                   f"marker channel use --send-log (time base sendlog)")
            mk = debounce(hysteresis_transitions(tr.t, tr.ch[cfg.marker_ch], cfg.marker_threshold_v,
                                                 cfg.marker_hysteresis_v), cfg.marker_debounce_ms / 1000)
            if cfg.marker_edge != "both":
                mk = [x for x in mk if x[1] == (1 if cfg.marker_edge == "rising" else -1)]
            starts = [{"file": info["file"], "k": i, "t": t, "dir": d} for i, (t, d) in enumerate(mk)]
            pd = debounce(raw, cfg.debounce_ms / 1000)
            info["marker_edges"] = len(mk)
        else:
            found, rest = split_anchors(raw, cfg.anchor_min_ms / 1000, cfg.anchor_max_ms / 1000,
                                        cfg.anchor_quiet_ms / 1000)
            pd = debounce(rest, cfg.debounce_ms / 1000)
            info["anchors"] = len(found)
            if not found:
                notes.append(f"{info['file']}: no anchor pulse found; file skipped")
                per_file.append(info)
                continue
            host = anchors_log[a_ptr:a_ptr + len(found)]
            if len(host) < len(found):
                raise HarnessError(f"{info['file']}: {len(found)} anchors in the trace but only {len(host)} left in "
                                   f"the send log from index {a_ptr}")
            a_ptr += len(found)
            h = np.array([(x["t_on_before_ns"] + x["t_on_after_ns"]) / 2e9 for x in host])
            s_ = np.array(found)
            h0 = float(h[0])
            if len(found) >= 2:
                slope, off = np.polyfit(h - h0, s_, 1)
            else:
                slope, off = 1.0, float(s_[0])
            info.update(anchor_index=[int(x["k"]) for x in host], clock_slope=float(slope))
            starts = []
            for s in sends:
                if not s.get("accepted", True):
                    continue
                ts = float(slope * (s["t_send_mono_ns"] / 1e9 - h0) + off)
                if 0.0 <= ts <= tr.t_end:
                    d = 0 if header.get("pattern", "alternate") != "alternate" else (1 if s.get("dense") else -1)
                    starts.append({"file": info["file"], "k": int(s["seq"]), "t": ts, "dir": d})
        evs = pair_events(starts, pd, cfg.pd_polarity, cfg.min_latency_ms / 1000, cfg.max_latency_ms / 1000,
                          tr.t_end)
        info.update(starts=len(starts), pd_crossings=len(pd), paired=sum(e["status"] == "ok" for e in evs))
        per_file.append(info)
        events += evs
    ok = [e for e in events if e["status"] == "ok"]
    gaps = []
    by_file: dict[str, list] = {}
    for e in events:
        by_file.setdefault(e["file"], []).append(e["t"])
    for ts in by_file.values():
        gaps += list(np.diff(sorted(ts)) * 1000.0)
    lat = [e["latency_ms"] for e in ok]
    overlap = 0
    if gaps and lat and median(lat) > median(gaps):
        overlap = 1
        notes.append(f"median latency {median(lat):.1f} ms exceeds the median start spacing {median(gaps):.1f} ms: "
                     f"more than one cue is in flight, so pairing in order assumes no dropped cue; for photon "
                     f"timing rerun the probe with --spacing-ms above the slowest expected latency")
    return {"events": events, "per_file": per_file, "notes": notes, "in_flight_warning": bool(overlap),
            "n_starts": len(events), "n_ok": len(ok), "n_missed": sum(e["status"] == "missed" for e in events),
            "n_truncated": sum(e["status"] == "truncated" for e in events)}


def latency_report(lat_ms: list[float], branch: str, n_boot: int, seed: int, n_missed: int) -> dict:
    line = PASS_PI_HOST_MS if branch == "pi-host" else PASS_PHONE_MS
    if not lat_ms:
        return {"n": 0, "pass": False, "pass_line_ms": line, "branch": branch}
    m, q = median(lat_ms), p95(lat_ms)
    return {"n": len(lat_ms), "median_ms": round(m, 4), "p95_ms": round(q, 4),
            "ci95_median_ms": [round(x, 4) for x in bootstrap_ci(lat_ms, "median", n_boot, seed)],
            "ci95_p95_ms": [round(x, 4) for x in bootstrap_ci(lat_ms, "p95", n_boot, seed)],
            "bootstrap": {"resamples": n_boot, "seed": seed, "method": "percentile, resampling events"},
            "branch": branch, "pass_line_ms": line, "pass_p95": q <= line, "missed_events": n_missed,
            "pass": bool(q <= line and n_missed == 0),
            "pass_pi_host_260": bool(q <= PASS_PI_HOST_MS), "pass_phone_250": bool(q <= PASS_PHONE_MS)}


def cmd_analyse(a) -> int:
    out = resolve_out(a.out)
    time_base = a.time_base or ("sendlog" if a.send_log else "marker")
    if time_base == "sendlog" and not a.send_log:
        raise HarnessError("time base sendlog needs --send-log (the probe's m1_probe_i<ms>_sends.jsonl)")
    cfg = AnalyseConfig(time_base=time_base, marker_ch=a.marker_ch, pd_ch=a.pd_ch,
                        marker_threshold_v=a.marker_threshold_v, marker_hysteresis_v=a.marker_hysteresis_v,
                        marker_edge=a.marker_edge, pd_threshold=a.pd_threshold, pd_hysteresis_frac=a.pd_hysteresis,
                        pd_polarity=a.pd_polarity, debounce_ms=a.debounce_ms, min_latency_ms=a.min_latency_ms,
                        max_latency_ms=a.max_latency_ms, anchor_min_ms=a.anchor_min_ms,
                        anchor_max_ms=a.anchor_max_ms, anchor_quiet_ms=a.anchor_quiet_ms,
                        anchor_start=a.anchor_start)
    traces = [read_openhantek_csv(p) for p in a.csv]
    slog = read_send_log(a.send_log) if a.send_log else None
    res = analyse_traces(traces, cfg, slog if time_base == "sendlog" else None)
    lat = [e["latency_ms"] for e in res["events"] if e["status"] == "ok"]
    rep = latency_report(lat, a.branch, a.bootstrap, a.seed, res["n_missed"])
    inputs = list(a.csv) + ([a.send_log] if a.send_log else [])
    off = [] if len(lat) >= EVENTS_MIN else [f"{len(lat)} paired events < {EVENTS_MIN} (design.md M1)"]
    why = dry_reasons(dry_run=a.dry_run, unit_id=a.unit_id, dry_inputs=[p for p in inputs if input_is_dryrun(p)],
                      off_protocol=off)
    dry = bool(why)
    write_csv(out / "m1_events.csv", ["file", "k", "start_s", "start_dir", "pd_s", "pd_dir", "latency_ms", "status"],
              [[e["file"], e["k"], round(e["t"], 7), e.get("dir"), None if e["t_pd"] is None else round(e["t_pd"], 7),
                e["pd_dir"], None if e["latency_ms"] is None else round(e["latency_ms"], 4), e["status"]]
               for e in res["events"]], dryrun=dry)
    if not lat:
        print(f"{'DRYRUN ' if dry else ''}M1 analyse: no paired events ({res['n_starts']} starts); notes: "
              f"{res['notes']}")
        return 1
    value = rep["p95_ms"] if a.stat == "p95" else rep["median_ms"]
    rec, _ = record_with_readings(
        out, "m1_latency", lat, dry, rec_id=f"lofi-m1-{stamp()}", value=value, unit="ms", stat=a.stat,
        method=METHOD, backs=a.backs or BACKS_ANALYSE, unit_id=a.unit_id, instrument=a.instrument or INSTRUMENT_SCOPE,
        by=a.by, tool=f"{TOOL} analyse",
        extra={"measures": "host POST /api/display call (marker edge or mapped send) to the first photodiode threshold "
                           "crossing after it (design.md section 2a, M1 convention)",
               "backs_note": "the interval holds latency.fast.gateway_queue, ble_display and display_frame (design.md "
                             "M1 row backs all three); a designer folds them into one leaf, or cites this record "
                             "through a derived: src, before it can back ble_display at the 2% value check",
               "instruments": [a.instrument or INSTRUMENT_SCOPE, INSTRUMENT_PHOTODIODE],
               "report": rep, "time_base": time_base,
               "settings": {k: getattr(cfg, k) for k in cfg.__dataclass_fields__},
               "counts": {k: res[k] for k in ("n_starts", "n_ok", "n_missed", "n_truncated")},
               "files": res["per_file"], "notes": res["notes"], "events_file": "m1_events.csv",
               "dryrun_reason": why or None,
               "conditions_not_checked": "the queue interval, the full load of design.md M1 and the detector "
                                         "placement are not seen by this tool; name them in the review"})
    path = write_record(out / "m1_record.yaml", rec, dry, record_comment(f"{TOOL} analyse", why))
    tag = "DRYRUN " if dry else ""
    print(f"{tag}M1 analyse ({time_base} time base, {len(traces)} file(s)): {rep['n']} paired of {res['n_starts']} "
          f"starts; missed {res['n_missed']}, truncated {res['n_truncated']}")
    print(f"  latency ms: median {rep['median_ms']} (95% CI {rep['ci95_median_ms']}), p95 {rep['p95_ms']} "
          f"(95% CI {rep['ci95_p95_ms']})")
    print(f"  {'PASS' if rep['pass'] else 'FAIL'} against {rep['pass_line_ms']:g} ms ({a.branch}); p95 <= 260 ms "
          f"(Pi host): {rep['pass_pi_host_260']}; p95 <= 250 ms (phone): {rep['pass_phone_250']}; "
          f"missed events {rep['missed_events']}")
    for n in res["notes"]:
        print(f"  note: {n}")
    if why:
        print(f"  record stays DRYRUN: {'; '.join(why)}")
    print(f"wrote {path} and m1_events.csv" + (" (first line DRYRUN)" if dry else ""))
    return 0 if rep["pass"] else 1


# ================================================================================================ synthetic fixture
def _fmt_g(x: float, decimal_comma: bool) -> str:
    s = f"{x:g}"  # POSIX %g with 6 significant digits, the QLocale 'g' rule (scout 1)
    return s.replace(".", ",") if decimal_comma else s


def _write_scope_csv(path, t, cols: dict, decimal_comma: bool = False) -> None:
    sep = ";" if decimal_comma else ","
    arrs = list(cols.values())
    rows = [sep.join(['"t / s"'] + [f'"{k} / V"' for k in cols])]
    rows += [sep.join([_fmt_g(t[i], decimal_comma)] + [_fmt_g(a[i], decimal_comma) for a in arrs])
             for i in range(len(t))]
    with LineWriter(path, dryrun=True) as w:
        w.line("\n".join(rows))  # one write: LineWriter flushes per call


def synth(out: Path, n_events: int = 200, spacing_ms: float = 400.0, lat_ms=(150.0, 300.0), rate_sps: float = 2000,
          span_s: float = 10.0, marker_noise_v: float = 0.05, pd_noise_v: float = 0.004, seed: int = 7,
          decimal_comma: bool = False, pd_low_v: float = 0.02, pd_high_v: float = 0.10) -> dict:
    """A DRYRUN fixture with known truth: OpenHantek-format CSVs for both time bases (marker: CH1 marker + CH2
    photodiode; sendlog: CH2 photodiode only, with an anchor pulse per file) and the probe-format send log.
    The defaults mirror 500 ms/div on the 6022BE: 2 kS/s, 20,000 rows (10 s) per file (scout 1, derived)."""
    rng = np.random.default_rng(seed)
    pre, gap = 0.5, ANCHOR_GAP_MS / 1000.0
    per_file = int(math.floor((span_s - pre - gap - lat_ms[1] / 1000.0 - 0.2) / (spacing_ms / 1000.0) + 1e-9)) + 1
    per_file -= per_file % 2  # even: every block ends on a one-line screen, so each anchor pulse lands on a dark screen
    n_files = math.ceil(n_events / per_file)
    truth = rng.uniform(lat_ms[0], lat_ms[1], n_events)
    h = 1000.0  # host monotonic seconds
    sends, anchors, files = [], [], []
    seq = 0
    for f in range(n_files):
        a_host = h + pre
        anchors.append({"record": "anchor", "k": f, "before_seq": seq, "t_on_before_ns": int(a_host * 1e9) - 2000,
                        "t_on_after_ns": int(a_host * 1e9) + 2000, "t_off_after_ns": int((a_host + 0.005) * 1e9),
                        "t_unix": 1.8e9 + a_host})
        block = []
        for j in range(per_file):
            if seq >= n_events:
                break
            ts = a_host + gap + j * spacing_ms / 1000.0
            block.append((seq, ts, float(truth[seq])))
            seq += 1
        files.append((h + rng.uniform(0.0, 0.2), a_host, block))  # scope t = 0 at this host time
        h = a_host + gap + per_file * spacing_ms / 1000.0 + 2.0
    all_sends = [(s, ts, L) for _, _, b in files for s, ts, L in b]
    for s, ts, L in all_sends:
        sends.append({"record": "send", "k": s, "seq": s, "dense": s % 2 == 0, "text_bytes": 0, "accepted": True,
                      "t_send_mono_ns": int(round(ts * 1e9)), "t_reply_mono_ns": int(round((ts + 0.001) * 1e9)),
                      "t_send_unix": 1.8e9 + ts, "t_reply_unix": 1.8e9 + ts + 0.001, "http_status": 200,
                      "reply": {"accepted": True, "mode": "fast_text", "queued": True}, "synthetic": True})
    send_t = np.array([ts for _, ts, _ in all_sends])
    draw_t = np.array([ts + L / 1000.0 for _, ts, L in all_sends])
    n = int(round(span_s * rate_sps))
    t = np.arange(n) / rate_sps
    marker_files, pd_files = [], []
    q_marker, q_pd = 10.0 / 256, 1.0 / 256  # 8-bit steps over +-5 V (1 V/div) and +-500 mV (50 mV/div)
    for f, (t0, a_host, block) in enumerate(files):
        host = t0 + t
        level = (np.searchsorted(send_t, host, side="right") % 2).astype(float)  # toggles at each send
        mv = np.round((3.3 * level + rng.normal(0, marker_noise_v, n)) / q_marker) * q_marker
        state = (np.searchsorted(draw_t, host, side="right") % 2).astype(float)  # dense after an even send
        pd = pd_low_v + (pd_high_v - pd_low_v) * state
        anchor = ((host >= a_host) & (host < a_host + ANCHOR_PULSE_MS / 1000.0)).astype(float)
        pdn = rng.normal(0, pd_noise_v, n)
        pd_m = np.round((pd + pdn) / q_pd) * q_pd
        pd_a = np.round((pd + pdn + (pd_high_v - pd_low_v) * 1.5 * anchor) / q_pd) * q_pd
        mpath, ppath = out / f"m1_synth_marker_{f:02d}.csv", out / f"m1_synth_pd_{f:02d}.csv"
        _write_scope_csv(mpath, t, {"CH1": mv, "CH2": pd_m}, decimal_comma)
        _write_scope_csv(ppath, t, {"CH2": pd_a}, decimal_comma)
        marker_files.append(str(mpath))
        pd_files.append(str(ppath))
    log = out / "m1_synth_sends.jsonl"
    with LineWriter(log, dryrun=True) as w:
        w.json({"record": "header", "tool": f"{TOOL} synth", "pattern": "alternate", "dryrun": True,
                "synthetic": True, "spacing_ms": spacing_ms})
        merged = sorted(anchors + sends, key=lambda r: r.get("t_on_before_ns", r.get("t_send_mono_ns")))
        for r in merged:
            w.json(r)
    tpath = out / "m1_synth_truth.json"
    with LineWriter(tpath, dryrun=True) as w:
        w.json({"latency_ms": [float(x) for x in truth], "median_ms": median(truth), "p95_ms": p95(truth),
                "n_events": n_events, "files": n_files, "per_file": per_file})
    return {"marker_csv": marker_files, "pd_csv": pd_files, "send_log": str(log), "truth": str(tpath),
            "latency_ms": truth, "median_ms": median(truth), "p95_ms": p95(truth)}


def cmd_synth(a) -> int:
    out = resolve_out(a.out)
    r = synth(out, n_events=a.n, spacing_ms=a.spacing_ms, seed=a.seed, decimal_comma=a.decimal_comma)
    print(f"DRYRUN synthetic M1 fixture: {a.n} events in {len(r['marker_csv'])} file pairs; truth median "
          f"{r['median_ms']:.3f} ms, p95 {r['p95_ms']:.3f} ms")
    print(f"  marker time base:  lofi_m1.py analyse --csv {out}/m1_synth_marker_*.csv --out DIR")
    print(f"  send-log time base: lofi_m1.py analyse --csv {out}/m1_synth_pd_*.csv --send-log {r['send_log']} "
          f"--out DIR")
    return 0


# ================================================================================================ CLI
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi M1: gateway probe, photodiode/scope latency analyser")
    sub = ap.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never the repository")
    common.add_argument("--dry-run", action="store_true", help="force a DRYRUN record")
    common.add_argument("--unit-id", help="serial of the unit under test (a record without one is DRYRUN)")
    common.add_argument("--instrument", help="data/ record id of the instrument (P2(a))")
    common.add_argument("--by", help="who ran it")
    common.add_argument("--backs", help="the params leaf or data spec the record would back (P15(c))")

    p = sub.add_parser("probe", parents=[common], help="POST cue-size texts and log host send and reply times")
    p.add_argument("--gateway-url", help=f"men-g2-ble-gateway base URL (default {DEFAULT_URL})")
    p.add_argument("--mock", action="store_true", help="use the in-process loopback mock gateway (always DRYRUN)")
    p.add_argument("--mock-delay-ms", type=float, default=0.0, help=argparse.SUPPRESS)
    p.add_argument("--mock-fail-first", type=int, default=0, help=argparse.SUPPRESS)
    p.add_argument("--gateway-config", help="the gateway's config YAML (ble.text_queue_interval_ms must equal the run's)")
    p.add_argument("--interval-ms", type=int, nargs="+", help="queue interval(s) of the run (default 100; design.md "
                                                               "sweeps 100 50 20 8, one gateway restart each)")
    p.add_argument("--n", type=int, default=SENDS_PER_RUN, help="sends per interval (M1: 1000)")
    p.add_argument("--spacing-ms", type=float, help="min time from a reply to the next POST (default: 2 x interval, "
                                                    "the runtime's spacing); use above the slowest photon time for "
                                                    "photon runs")
    p.add_argument("--pattern", choices=["alternate", "dense", "sparse"], default="alternate")
    p.add_argument("--gpio", choices=["none", "mock", "gpiod"], default="none")
    p.add_argument("--gpio-chip", default="auto", help="gpiochip path, or auto (label pinctrl-rp1, 54 lines)")
    p.add_argument("--gpio-line", default="GPIO27", help="line name or offset (default GPIO27, header pin 13)")
    p.add_argument("--marker-mode", choices=["toggle", "pulse", "none"], default="toggle")
    p.add_argument("--pulse-ms", type=float, default=2.0)
    p.add_argument("--anchor-every", type=int, default=0, help="send-log time base: an anchor pulse every N sends "
                                                               "(needs --marker-mode none; even N keeps it on a "
                                                               "one-line screen)")
    p.add_argument("--anchor-pulse-ms", type=float, default=ANCHOR_PULSE_MS)
    p.add_argument("--anchor-gap-ms", type=float, default=ANCHOR_GAP_MS)
    p.add_argument("--no-warmup", action="store_true")
    p.add_argument("--warmup-gap-ms", type=float, default=WARMUP_GAP_MS)
    p.add_argument("--write-ms", type=float, help="BLE write time for the replacement model (default: estimated)")
    p.add_argument("--timeout-s", type=float, default=PROBE_TIMEOUT_S)

    q = sub.add_parser("analyse", parents=[common], help="OpenHantek6022 CSV -> per-event photon latency")
    q.add_argument("--csv", nargs="+", required=True, help="OpenHantek6022 CSV export(s), in capture order")
    q.add_argument("--send-log", help="the probe's *_sends.jsonl (time base sendlog; anchors on the photodiode)")
    q.add_argument("--time-base", choices=["marker", "sendlog"])
    q.add_argument("--marker-ch", default="CH1")
    q.add_argument("--pd-ch", default="CH2")
    q.add_argument("--marker-threshold-v", type=float, default=MARKER_THRESHOLD_V)
    q.add_argument("--marker-hysteresis-v", type=float, default=MARKER_HYSTERESIS_V)
    q.add_argument("--marker-edge", choices=["both", "rising", "falling"], default="both")
    q.add_argument("--pd-threshold", default="auto", help="volts, or auto (midpoint of the channel's p5 and p95)")
    q.add_argument("--pd-hysteresis", type=float, default=PD_HYSTERESIS_FRAC, help="band as a fraction of p95 - p5")
    q.add_argument("--pd-polarity", choices=["same", "opposite", "any"], default="same",
                   help="photodiode edge direction relative to the start's (same: rising light on a dense screen)")
    q.add_argument("--debounce-ms", type=float, default=DEBOUNCE_MS)
    q.add_argument("--min-latency-ms", type=float, default=0.0)
    q.add_argument("--max-latency-ms", type=float, default=MAX_LATENCY_MS)
    q.add_argument("--anchor-min-ms", type=float, default=ANCHOR_MIN_MS)
    q.add_argument("--anchor-max-ms", type=float, default=ANCHOR_MAX_MS)
    q.add_argument("--anchor-quiet-ms", type=float, default=ANCHOR_QUIET_MS)
    q.add_argument("--anchor-start", type=int, default=0, help="index of the send-log anchor in the first file")
    q.add_argument("--branch", choices=["pi-host", "phone"], default="pi-host")
    q.add_argument("--stat", choices=["p95", "median"], default="p95")
    q.add_argument("--bootstrap", type=int, default=2000)
    q.add_argument("--seed", type=int, default=7)

    s = sub.add_parser("synth", parents=[common], help="write a DRYRUN synthetic fixture with known latencies")
    s.add_argument("--n", type=int, default=200)
    s.add_argument("--spacing-ms", type=float, default=400.0)
    s.add_argument("--seed", type=int, default=7)
    s.add_argument("--decimal-comma", action="store_true", help="';' separator and decimal commas (de_DE locale)")
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return {"probe": cmd_probe, "analyse": cmd_analyse, "synth": cmd_synth}[a.cmd](a)
    except (OutDirError, HarnessError, GPIOError) as e:
        print(f"lofi_m1: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
