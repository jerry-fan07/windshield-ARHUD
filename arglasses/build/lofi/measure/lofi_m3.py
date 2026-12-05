#!/usr/bin/env python3
"""LoFi M3 (design.md section 8): camera frame rate and dropped frames through the LAN extender kit.

    python3 build/lofi/measure/lofi_m3.py --mode full   --input m3_full.pts --out DIR [--unit-id SERIAL]
    python3 build/lofi/measure/lofi_m3.py --mode binned --run --out DIR --unit-id SERIAL       # rpicam-vid, on the Pi
    python3 build/lofi/measure/lofi_m3.py --mode full --picamera2 --out DIR --unit-id SERIAL   # Picamera2 logger
    python3 build/lofi/measure/lofi_m3.py --mode full --synth 7 --out DIR                      # DRYRUN fixture

Modes (design.md M3: "10 min at 4608 x 2592 and 2304 x 1296"):
- full: 4608 x 2592 at 14.35 fps (data/sensing-compute-power.yaml#rpi-camera-module-3.camera_fps_full_res); the
  record backs `camera.fps` (designs/lofi/params.yaml, v 14.35, "M3 measures it through the LAN extender").
- binned: 2304 x 1296 at 56.03 fps (design.md section 2 kill fact b; the same record's src quotes the
  cmio-camera.adoc mode list '2304x1296 [56.03 fps]'); the record backs
  data/sensing-compute-power.yaml#rpi-camera-module-3.camera_fps (v 56, the docs' '2304 x 1296p56' video mode).

A drop is a gap of more than 1.5 nominal frame periods between consecutive sorted timestamps (item B-86; scout 2);
each gap counts as one drop, and round(gap / period) - 1 estimates the frames it lost. Achieved fps is
(N - 1) / (t_last - t_first). The record's readings are the frame rate of each whole 60 s window (frames in the
window / 60 s), stat mean, so stat(readings) is the run's rate.

Inputs (format detected from the content):
- `rpicam-vid --save-pts FILE`: first line '# timecode format v2', then one 'ms.uuu' line per frame (rpicam-apps
  output/output.cpp, read 2026-12-05: fprintf("%" PRId64 ".%03" PRId64 "\\n", ts / 1000, ts % 1000) of microseconds).
  rpicam-apps v1.8.0 and later take the timestamp from FrameWallClock, a fitted CLOCK_REALTIME that can step if its
  model resets (scout 2), so --run also saves --metadata and counts from SensorTimestamp when it parses.
- Picamera2 `start_recording(..., pts=FILE)`: the same lines without the header (picamera2 outputs/output.py).
- rpicam-vid `--metadata FILE --metadata-format json`: a JSON array of per-frame control lists; SensorTimestamp (ns,
  CLOCK_BOOTTIME) and FrameDuration (us) are read with a lenient pattern (some values are not strict JSON).
- this harness's Picamera2 JSONL (--picamera2): one object per frame with SensorTimestamp (ns), FrameDuration (us),
  ExposureTime (us), FrameWallClock (ns), seq (FrameBuffer metadata.sequence, a cross-check only) and
  t_arrival_boottime_ns (CLOCK_BOOTTIME when Picamera2's post_callback ran). With arrival times the tool also writes a
  hand-off record: transfer = (arrival - SensorTimestamp) - one nominal frame period, the split params already uses
  (latency.fast.capture is one frame period at 14.35 fps full resolution, transfer the ISP and buffer hand-off after
  it). Only a full-mode run at the nominal rate backs `latency.fast.transfer`; a binned or --fps run's record backs
  none (its frame period and ISP load are not the leaf's). SensorTimestamp marks the start of exposure of the first
  row (raspberrypi/libcamera src/libcamera/control_ids_core.yaml), so the figure also holds ExposureTime; the record
  gives the per-frame values with ExposureTime subtracted too, for a designer to choose.
Timestamps are sorted before differencing (H.264 with B-frames writes pts in decode order; scout 2).

DRYRUN rule (the lofi_bringup rule): a record is real only with --unit-id and --by on a Raspberry Pi 5, no --dry-run,
no DRYRUN input, the mode's nominal fps and the 1.5-period drop rule (no --fps or --gap-factor override), and a run of
at least 600 s (design.md M3: 10 min). --run needs rpicam-vid on PATH and otherwise exits 2 with nothing written. It
passes --framerate, because rpicam-apps otherwise fixes FrameDurationLimits at 1e6 / 30 us (core/options.hpp
DEFAULT_FRAMERATE 30.0, used in core/rpicam_app.cpp; scout 2), and uses --codec yuv420 -o /dev/null so no encoder load
is added (null encoder). It asks for RUN_MARGIN_S more than the run: rpicam-vid counts -t from StartCamera
(apps/rpicam_vid.cpp event_loop: start_time is taken after StartCamera, and the loop stops once now - start_time
exceeds the timeout), so the first-to-last frame span is always shorter than -t.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lofi_measure_common import (DRYRUN, INSTRUMENT_PI5, HarnessError, LineWriter, OutDirError,  # noqa: E402
                                 dry_reasons, host_is_pi5, input_is_dryrun, p95, read_text_skip_dryrun,
                                 record_comment, record_with_readings, resolve_out, stamp, summary_ms, write_csv,
                                 write_record)

TOOL = "lofi_m3.py"
METHOD = "M3"
GAP_FACTOR = 1.5  # item B-86 / scout 2: a drop is a gap of more than 1.5 nominal frame periods
RUN_S = 600.0  # design.md section 8 row M3: "10 min"
RUN_MARGIN_S = 5.0  # tool setting: rpicam-vid -t counts from StartCamera (rpicam-apps apps/rpicam_vid.cpp), so the
#                     frame span is shorter than -t; 5 s covers camera start with room to spare
WINDOW_S = 60.0  # tool setting: one fps reading per whole 60 s window
PTS_HEADER = "# timecode format v2"  # rpicam-apps output/output.cpp


@dataclass(frozen=True)
class Mode:
    name: str
    width: int
    height: int
    fps: float
    fps_src: str
    backs: str

    @property
    def period_ms(self) -> float:
        return 1000.0 / self.fps


MODES = {
    "full": Mode("full", 4608, 2592, 14.35, "data/sensing-compute-power.yaml#rpi-camera-module-3.camera_fps_full_res",
                 "camera.fps"),
    "binned": Mode("binned", 2304, 1296, 56.03,
                   "design.md section 2 kill fact b; data/sensing-compute-power.yaml#rpi-camera-module-3"
                   ".camera_fps_full_res src quotes cmio-camera.adoc '2304x1296 [56.03 fps]'",
                   "data/sensing-compute-power.yaml#rpi-camera-module-3.camera_fps"),
}


@dataclass
class Frames:
    kind: str
    t_ms: np.ndarray  # sensor-side frame times, ms, sorted
    seq: list | None = None
    frame_duration_us: list = field(default_factory=list)
    arrival_ms: np.ndarray | None = None  # aligned with t_ms (same clock: CLOCK_BOOTTIME), or None
    exposure_ms: np.ndarray | None = None  # ExposureTime per frame (ms), aligned with t_ms, or None
    notes: list = field(default_factory=list)


# ------------------------------------------------------------------------------------------------ parsing
def parse_frames(path) -> Frames:
    text = read_text_skip_dryrun(path)
    body = text.lstrip()
    if body.startswith("["):  # rpicam-vid --metadata FILE --metadata-format json
        ts = [int(x) for x in re.findall(r'"SensorTimestamp"\s*:\s*(-?\d+)', text)]
        fd = [int(x) for x in re.findall(r'"FrameDuration"\s*:\s*(\d+)', text)]
        if len(ts) < 2:
            raise HarnessError(f"{path}: fewer than 2 SensorTimestamp values in the metadata JSON")
        return Frames("rpicam --metadata json (SensorTimestamp)", np.sort(np.array(ts, dtype=float) / 1e6),
                      frame_duration_us=fd)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    data = [ln for ln in lines if not ln.startswith("#")]
    if data and data[0].startswith("{"):  # this harness's Picamera2 JSONL
        rows = [json.loads(ln) for ln in data]
        rows = [r for r in rows if isinstance(r.get("SensorTimestamp"), (int, float))]
        if len(rows) < 2:
            raise HarnessError(f"{path}: fewer than 2 frames with SensorTimestamp")
        rows.sort(key=lambda r: r["SensorTimestamp"])
        t = np.array([r["SensorTimestamp"] for r in rows], dtype=float) / 1e6
        arr = [r.get("t_arrival_boottime_ns") for r in rows]
        arrival = (np.array(arr, dtype=float) / 1e6) if all(isinstance(x, (int, float)) for x in arr) else None
        exp = [r.get("ExposureTime") for r in rows]  # us (libcamera ExposureTime)
        exposure = (np.array(exp, dtype=float) / 1e3) if all(isinstance(x, (int, float)) for x in exp) else None
        seq = [r.get("seq") for r in rows]
        return Frames("picamera2 jsonl (SensorTimestamp)", t,
                      seq=seq if all(isinstance(x, int) for x in seq) else None,
                      frame_duration_us=[r["FrameDuration"] for r in rows if isinstance(r.get("FrameDuration"), int)],
                      arrival_ms=arrival, exposure_ms=exposure)
    try:
        t = np.array([float(x) for x in data], dtype=float)
    except ValueError as e:
        raise HarnessError(f"{path}: not a pts file, rpicam metadata JSON or harness JSONL ({e})") from e
    if len(t) < 2:
        raise HarnessError(f"{path}: fewer than 2 timestamps")
    kind = "rpicam --save-pts" if lines and lines[0] == PTS_HEADER else "pts lines (Picamera2 pts=)"
    order_ok = bool(np.all(np.diff(t) > 0))
    fr = Frames(kind, np.sort(t))
    if not order_ok:
        fr.notes.append("timestamps were not monotonic in the file (decode order or duplicates); sorted before use")
    return fr


# ------------------------------------------------------------------------------------------------ analysis
def count_drops(t_ms, period_ms: float, gap_factor: float = GAP_FACTOR, window_s: float = WINDOW_S) -> dict:
    t = np.unique(np.asarray(t_ms, dtype=float))  # sorted, exact duplicates removed
    dts = np.diff(t)
    gap_idx = np.flatnonzero(dts > gap_factor * period_ms)
    lost = [max(1, int(round(dts[i] / period_ms)) - 1) for i in gap_idx]
    dur_s = float((t[-1] - t[0]) / 1000.0)
    fps = (len(t) - 1) / dur_s if dur_s > 0 else float("nan")
    readings = []
    nwin = int(dur_s // window_s)
    for w in range(nwin):
        lo, hi = t[0] + w * window_s * 1000.0, t[0] + (w + 1) * window_s * 1000.0
        readings.append(float(np.count_nonzero((t >= lo) & (t < hi)) / window_s))
    if not readings:  # shorter than one window: one reading, the achieved rate
        readings = [fps]
    return {"frames": int(len(t)), "duplicates_removed": int(len(t_ms) - len(t)), "duration_s": round(dur_s, 3),
            "achieved_fps": round(fps, 4), "drops": int(len(gap_idx)), "frames_lost_est": int(sum(lost)),
            "gaps": [{"after_ms": round(float(t[i]), 3), "gap_ms": round(float(dts[i]), 3), "frames_lost": n}
                     for i, n in zip(gap_idx, lost)],
            "interval_ms": summary_ms(dts), "window_fps": [round(x, 4) for x in readings],
            "gap_threshold_ms": round(gap_factor * period_ms, 3)}


def cross_checks(fr: Frames, mode: Mode) -> dict:
    out = {}
    if fr.seq:
        s = sorted(fr.seq)
        out["seq_gaps"] = int(sum(b - a - 1 for a, b in zip(s, s[1:]) if b - a > 1))
        out["seq_note"] = "FrameBuffer metadata.sequence: a cross-check only (whether it skips on a sensor drop on " \
                          "the Pi 5 is not published; drops are counted from SensorTimestamp)"
    if fr.frame_duration_us:
        fd = float(np.median(fr.frame_duration_us))
        out["frame_duration_median_us"] = fd
        nominal = 1e6 / mode.fps
        if abs(fd - nominal) > 0.02 * nominal:
            out["frame_duration_warning"] = (f"median FrameDuration {fd:.0f} us is not the {mode.name} mode's "
                                             f"{nominal:.0f} us: the camera ran at {1e6 / fd:.2f} fps (pass "
                                             f"--framerate; rpicam-apps defaults to 30 fps)")
    return out


def transfer_ms(fr: Frames, mode: Mode, minus_exposure: bool = False) -> list[float]:
    """(arrival - SensorTimestamp) - one nominal frame period, per frame (ms); with minus_exposure, ExposureTime is
    subtracted too ([] when it was not logged)."""
    if fr.arrival_ms is None or (minus_exposure and fr.exposure_ms is None):
        return []
    x = (fr.arrival_ms - fr.t_ms) - mode.period_ms
    if minus_exposure:
        x = x - fr.exposure_ms
    return [float(v) for v in x]


# ------------------------------------------------------------------------------------------------ sources
def synth_pts(path, mode: Mode, duration_s: float = RUN_S, n_gaps: int = 7, seed: int = 7, header: bool = True,
              jitter_frac: float = 0.02) -> list[int]:
    """A DRYRUN pts file with exactly n_gaps gaps of 1-3 lost frames; returns the lost-frame counts."""
    rng = np.random.default_rng(seed)
    n = int(np.ceil(duration_s * mode.fps)) + 2  # the span (n - 1) periods covers duration_s
    t_us = np.arange(n) * mode.period_ms * 1000.0 + rng.normal(0, jitter_frac * mode.period_ms * 1000.0, n)
    t_us[0] = 0.0
    keep = np.ones(n, bool)
    pos = np.sort(rng.choice(np.arange(10, n - 10, 8), size=n_gaps, replace=False))
    lost = []
    for p in pos:
        k = int(rng.integers(1, 4))
        keep[p:p + k] = False
        lost.append(k)
    t_us = np.round(t_us[keep]).astype(np.int64)
    with LineWriter(path, dryrun=True) as w:
        lines = ([PTS_HEADER] if header else []) + [f"{x // 1000}.{x % 1000:03d}" for x in t_us]
        w.line("\n".join(lines))
    return lost


def run_rpicam(out: Path, mode: Mode, duration_s: float, dry: bool) -> list[Path]:
    exe = shutil.which("rpicam-vid")
    if not exe:
        raise HarnessError("rpicam-vid is not installed on this host: run --run on the Pi 5 (rpicam-apps), or pass "
                           "--input FILE")
    pts, meta = out / f"m3_{mode.name}.pts", out / f"m3_{mode.name}_metadata.json"
    cmd = [exe, "-t", str(int((duration_s + RUN_MARGIN_S) * 1000)), "-n", "--width", str(mode.width), "--height",
           str(mode.height),
           "--framerate", f"{mode.fps:g}", "--codec", "yuv420", "-o", "/dev/null", "--save-pts", str(pts),
           "--metadata", str(meta), "--metadata-format", "json", "--flush"]
    print("running: " + " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=duration_s + RUN_MARGIN_S + 120)
    if r.returncode != 0:
        raise HarnessError(f"rpicam-vid exited {r.returncode}: {(r.stderr or r.stdout)[-400:]}")
    files = [p for p in (meta, pts) if p.exists()]
    if dry:  # every file a dry run writes begins with DRYRUN
        for p in files:
            p.write_text(DRYRUN + "\n" + p.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    return files


def log_picamera2(path, mode: Mode, duration_s: float, dry: bool, buffers: int = 2, factory=None,
                  margin_s: float = RUN_MARGIN_S) -> int:
    """Per-frame metadata from Picamera2's post_callback (it runs for every completed request; a capture_metadata()
    loop would skip frames: scout 2). Runs duration_s + margin_s, so the frame span covers duration_s after the camera
    starts. Returns the number of frames logged."""
    if factory is None:
        try:
            from picamera2 import Picamera2  # lazy: only on the Pi
        except ImportError as e:
            raise HarnessError("picamera2 is not installed on this host: run --picamera2 on the Pi 5, or pass "
                               "--input FILE") from e
        factory = Picamera2
    clock = getattr(time, "CLOCK_BOOTTIME", None)
    picam2 = factory()
    cfg = picam2.create_video_configuration(main={"size": (mode.width, mode.height), "format": "BGR888"},
                                            buffer_count=buffers, controls={"FrameRate": mode.fps})
    picam2.configure(cfg)
    lock, n = threading.Lock(), [0]
    w = LineWriter(path, dry)

    def on_frame(request):
        t_arr = time.clock_gettime_ns(clock) if clock is not None else None
        md = request.get_metadata()
        try:
            seq = request.request.buffers[request.stream_map["main"]].metadata.sequence
        except (AttributeError, KeyError, TypeError):
            seq = None
        rec = {"seq": seq, "SensorTimestamp": md.get("SensorTimestamp"), "FrameDuration": md.get("FrameDuration"),
               "ExposureTime": md.get("ExposureTime"), "FrameWallClock": md.get("FrameWallClock"),
               "t_arrival_boottime_ns": t_arr}
        with lock:
            w.json(rec)
            n[0] += 1

    try:
        picam2.post_callback = on_frame
        picam2.start()
        time.sleep(duration_s + margin_s)
    finally:
        try:
            picam2.stop()
            picam2.close()
        finally:
            w.close()
    return n[0]


# ------------------------------------------------------------------------------------------------ CLI
def cmd(a) -> int:
    if a.run and not shutil.which("rpicam-vid"):  # checked before the out dir is made: nothing is written
        raise HarnessError("rpicam-vid is not installed on this host: run --run on the Pi 5 (rpicam-apps), or pass "
                           "--input FILE")
    out = resolve_out(a.out)
    mode = MODES[a.mode]
    if a.fps:
        mode = Mode(mode.name, mode.width, mode.height, a.fps, "command line --fps", mode.backs)
    pi5 = host_is_pi5()
    # raw files of a run that will be DRYRUN anyway (no unit id, not a Pi 5, shorter than M3's 10 min) get the line too
    pre_dry = bool(a.dry_run or not a.unit_id or not pi5 or a.synth is not None or a.duration_s < RUN_S)
    if a.run:
        inputs = run_rpicam(out, mode, a.duration_s, pre_dry)
    elif a.picamera2:
        p = out / f"m3_{mode.name}_picamera2.jsonl"
        log_picamera2(p, mode, a.duration_s, pre_dry, a.buffers)
        inputs = [p]
    elif a.synth is not None:
        p = out / f"m3_{mode.name}_synth.pts"
        synth_pts(p, mode, a.duration_s, a.synth, a.seed)
        inputs = [p]
    else:
        inputs = [Path(x) for x in a.input]
    fr, used = None, None
    for p in inputs:  # the first that parses: --run lists the metadata (SensorTimestamp) before the pts file
        try:
            fr, used = parse_frames(p), p
            break
        except HarnessError as e:
            print(f"  {p.name}: {e}", file=sys.stderr)
    if fr is None:
        raise HarnessError("no input parsed")
    res = count_drops(fr.t_ms, mode.period_ms, a.gap_factor, a.window_s)
    cc = cross_checks(fr, mode)
    off = [] if res["duration_s"] >= RUN_S else [f"run of {res['duration_s']:g} s < {RUN_S:g} s (design.md M3)"]
    if a.synth is not None:
        off.append("a synthetic fixture (--synth)")
    if a.fps:
        off.append(f"nominal fps overridden to {a.fps:g} (design.md M3 modes: {MODES[a.mode].fps:g})")
    if a.gap_factor != GAP_FACTOR:
        off.append(f"drop rule changed to {a.gap_factor:g} periods (item B-86: {GAP_FACTOR:g})")
    why = dry_reasons(dry_run=a.dry_run, unit_id=a.unit_id, need_pi5=True, pi5=pi5,
                      dry_inputs=[str(p) for p in inputs if input_is_dryrun(p)], off_protocol=off,
                      need_by=True, by=a.by)
    live = bool(a.run or a.picamera2)
    rec_date = a.date or (dt.date.today().isoformat() if live else None)
    date_kind = "given (--date)" if a.date else ("capture (this run)" if live else None)
    dry = bool(why)
    base = f"m3_{mode.name}"
    write_csv(out / f"{base}_gaps.csv", ["after_ms", "gap_ms", "frames_lost"],
              [[g["after_ms"], g["gap_ms"], g["frames_lost"]] for g in res["gaps"]], dryrun=dry)
    readings = res["window_fps"]
    rec, _ = record_with_readings(
        out, base, readings, dry, rec_id=f"lofi-m3-{mode.name}-{stamp()}", value=round(float(np.mean(readings)), 4),
        unit="fps", stat="mean", method=METHOD, backs=a.backs or mode.backs, unit_id=a.unit_id,
        instrument=a.instrument or INSTRUMENT_PI5, by=a.by, tool=TOOL, date=rec_date, date_kind=date_kind,
        extra={"measures": f"frame rate of each whole {a.window_s:g} s window, {mode.width} x {mode.height}",
               "mode": {"name": mode.name, "width": mode.width, "height": mode.height, "nominal_fps": mode.fps,
                        "nominal_fps_src": mode.fps_src},
               "achieved_fps": res["achieved_fps"], "drops": res["drops"], "frames_lost_est": res["frames_lost_est"],
               "drop_rule": f"gap > {a.gap_factor:g} x nominal period ({res['gap_threshold_ms']} ms)",
               "frames": res["frames"], "duration_s": res["duration_s"], "interval_ms": res["interval_ms"],
               "cross_checks": cc, "source_kind": fr.kind, "source_file": used.name, "notes": fr.notes,
               "gaps_file": f"{base}_gaps.csv", "dryrun_reason": why or None})
    path = write_record(out / f"{base}_record.yaml", rec, dry, record_comment(TOOL, why))
    tag = "DRYRUN " if dry else ""
    print(f"{tag}M3 {mode.name} {mode.width}x{mode.height} ({fr.kind}, {used.name}): {res['frames']} frames over "
          f"{res['duration_s']:g} s; achieved {res['achieved_fps']} fps (nominal {mode.fps:g})")
    print(f"  drops (gap > {res['gap_threshold_ms']} ms): {res['drops']}; frames lost (est.) "
          f"{res['frames_lost_est']}; window fps mean {rec['value']}")
    for k, v in cc.items():
        print(f"  {k}: {v}")
    written = [path]
    tr = transfer_ms(fr, mode)
    if tr:
        tr_x = transfer_ms(fr, mode, minus_exposure=True)
        leaf_mode = mode.name == "full" and not a.fps
        tr_backs = a.backs_transfer if leaf_mode else (
            f"none: {mode.name}-mode hand-off{' at an overridden fps' if a.fps else ''}; latency.fast.transfer is the "
            f"full-resolution path (designs/lofi/params.yaml latency.fast.capture = one 14.35 fps frame period)")
        rec2, _ = record_with_readings(
            out, f"{base}_transfer", tr, dry, rec_id=f"lofi-m3-transfer-{mode.name}-{stamp()}",
            value=round(p95(tr), 4), unit="ms", stat="p95", method=METHOD, backs=tr_backs,
            unit_id=a.unit_id, instrument=a.instrument or INSTRUMENT_PI5, by=a.by, tool=TOOL, date=rec_date,
            date_kind=date_kind,
            extra={"measures": "(post_callback arrival - SensorTimestamp) - one nominal frame period, per frame "
                               "(CLOCK_BOOTTIME both); latency.fast.capture is that one frame period",
                   "sensor_timestamp_note": "SensorTimestamp is the start of exposure of the first row "
                                            "(raspberrypi/libcamera src/libcamera/control_ids_core.yaml), so these "
                                            "values also hold ExposureTime",
                   "minus_exposure_ms": summary_ms(tr_x) if tr_x else "ExposureTime not logged",
                   "summary_ms": summary_ms(tr), "mode": mode.name, "dryrun_reason": why or None})
        p2 = write_record(out / f"{base}_transfer_record.yaml", rec2, dry, record_comment(TOOL, why))
        written.append(p2)
        print(f"  hand-off after the frame period (transfer) ms: {summary_ms(tr)}")
    if why:
        print(f"  record stays DRYRUN: {'; '.join(why)}")
    print("wrote " + ", ".join(str(p) for p in written) + (" (first line DRYRUN)" if dry else ""))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi M3: frame rate and dropped frames")
    ap.add_argument("--mode", choices=sorted(MODES), required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", nargs="+", help="pts file, rpicam metadata JSON or harness JSONL")
    src.add_argument("--run", action="store_true", help="run rpicam-vid for --duration-s (only if installed)")
    src.add_argument("--picamera2", action="store_true", help="log Picamera2 per-frame metadata (only if installed)")
    src.add_argument("--synth", type=int, metavar="N_GAPS", help="write a DRYRUN pts fixture with N gaps and count it")
    ap.add_argument("--duration-s", type=float, default=RUN_S)
    ap.add_argument("--fps", type=float, help="override the mode's nominal fps")
    ap.add_argument("--gap-factor", type=float, default=GAP_FACTOR)
    ap.add_argument("--window-s", type=float, default=WINDOW_S)
    ap.add_argument("--buffers", type=int, default=2, help="Picamera2 buffer_count (design.md: two buffers)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never the repository")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--unit-id")
    ap.add_argument("--instrument")
    ap.add_argument("--by", help="who ran it (a record without it stays DRYRUN)")
    ap.add_argument("--date", help="ISO date the frames were captured (default: today for --run / --picamera2)")
    ap.add_argument("--backs", help="override the fps record's backs (default by mode)")
    ap.add_argument("--backs-transfer", default="latency.fast.transfer")
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return cmd(a)
    except (OutDirError, HarnessError) as e:
        print(f"lofi_m3: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
