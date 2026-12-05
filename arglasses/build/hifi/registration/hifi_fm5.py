"""FM-5 motion-to-photon analysis for the HiFi rev 1.1 (design.md section 11, FM-5), numpy only.

Rig (Seo et al. 2017 method, as FM-5 names it): the head unit turns on a rotary platform; each motion event is
time-stamped from the OAK-D SR IMU (or the platform encoder), and a photodiode on the waveguide's eyebox records
when the display reacts (the renderer flips a patch to white on each detected event). Both streams must be
time-stamped on ONE clock (e.g. the same microcontroller ADC logging the photodiode and an IMU-event GPIO), or the
clock offset must be measured and removed first; otherwise the result is the offset, not the latency.

Input CSV (one event per row; a first line DRYRUN marks synthetic files and is skipped, as are '#' lines):
    kind,t_s
    imu,12.000000
    pd,12.030112
`kind` is `imu` (motion event) or `pd` (photodiode onset). A raw photodiode trace can be turned into onsets with
detect_onsets(t, v). Each IMU event is matched to the first photodiode onset at least min_latency_s after it
(ASSUMED 10 ms, below the design's 30 ms chain floor, design.md section 6), within max_latency_s and before the next
IMU event; unmatched IMU events (dropped frames) and unmatched onsets (spurious) are counted. Limitation: a spurious
onset between min_latency_s and the real flash is taken as the response, and nothing in the event log can tell it
apart; keep the photodiode shielded from ambient flicker and flash the patch only on events.

Output: median, p95, mean, min and max latency in ms, and what R-DSP-7 becomes at the median with the design's
two prediction-residual scalings (design.md section 6; params.yaml tracking.prediction_residual note):
constant-rate 0.133 x (t / 20 ms), constant-acceleration 0.052 x (t / 20 ms)^2.

Scope: this harness measures latency only. Design FM-5 also measures the prediction residual (prediction off,
constant-rate, constant-acceleration) and the per-eye binocular mode; the residual needs a pose log against
platform-encoder ground truth, which is not implemented here, so the R-DSP-7 rows use the design's residual
scalings, not a measured residual.

Usage:
  python3 hifi_fm5.py fm5.csv                       # analyse a CSV (JSON to stdout)
  python3 hifi_fm5.py --write-fixture out.csv       # write the synthetic 30 ms fixture (DRYRUN first line)
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np

from hifi_common import BUDGET, DRYRUN, registration_rss_deg, summary, write_dryrun

# ASSUMED: no real display response comes sooner than 10 ms after a motion event (the design's chain floor is 30 ms,
# design.md section 6); earlier onsets are treated as spurious. FM-5 confirms it from the latency histogram.
MIN_LATENCY_S = 0.010
MAX_LATENCY_S = 0.2

# Prediction-residual scalings, restated from designs/hifi/params.yaml tracking.prediction_residual (src and note):
# LaValle et al. 2014 constant-rate ratio 0.194 / 1.463 = 0.133 at a 20 ms horizon, growing as t; constant
# acceleration 0.076 / 1.463 = 0.052 at 20 ms, growing as t^2 (data/hifi-parts.yaml#lavalle-2014-head-prediction,
# UNVERIFIED there).
RESIDUAL_CONST_RATE_AT_20MS = 0.133
RESIDUAL_CONST_ACCEL_AT_20MS = 0.052

# Synthetic fixture constants. All ASSUMED: they only make a known answer for the test.
FIXTURE_LATENCY_MS = 30.0        # the design's 30 ms chain floor (design.md section 6), as the known answer
FIXTURE_JITTER_MS = 0.5          # ASSUMED Gaussian jitter
FIXTURE_FS_HZ = 10_000           # ASSUMED photodiode ADC rate
FIXTURE_RISE_MS = 0.2            # ASSUMED photodiode + panel 10-90% rise
FIXTURE_PULSE_MS = 50.0          # ASSUMED: the patch stays white for 3 frames at 60 Hz
FIXTURE_DROP = 0.02              # ASSUMED fraction of events with no flash (dropped frame)
FIXTURE_SPURIOUS = 0.02          # ASSUMED fraction of extra flashes not caused by an event: half mid-gap, half
                                 # 2-8 ms after an event (inside the match window, before MIN_LATENCY_S)


# ---------------------------------------------------------------------------------------------------------- I/O
def read_events_csv(path_or_text) -> tuple[np.ndarray, np.ndarray]:
    """(imu_t, pd_t) in seconds, sorted, from a kind,t_s CSV (a DRYRUN first line and '#' lines are skipped)."""
    text = path_or_text if "\n" in str(path_or_text) else Path(path_or_text).read_text()
    lines = [ln for ln in text.splitlines() if ln.strip() and ln.strip() != DRYRUN and not ln.lstrip().startswith("#")]
    imu, pd = [], []
    for row in csv.DictReader(io.StringIO("\n".join(lines))):
        kind = (row.get("kind") or "").strip().lower()
        t = float(row["t_s"])
        if kind == "imu":
            imu.append(t)
        elif kind == "pd":
            pd.append(t)
        else:
            raise ValueError(f"unknown kind {kind!r} (expected imu or pd)")
    return np.sort(np.array(imu)), np.sort(np.array(pd))


def events_csv_text(imu_t, pd_t, dryrun: bool = True) -> str:
    rows = sorted([("imu", float(t)) for t in imu_t] + [("pd", float(t)) for t in pd_t], key=lambda r: r[1])
    body = "kind,t_s\n" + "".join(f"{k},{t:.6f}\n" for k, t in rows)
    return (DRYRUN + "\n" + body) if dryrun else body


def write_events_csv(path, imu_t, pd_t) -> Path:
    """Synthetic event files are always written with the DRYRUN first line."""
    return write_dryrun(path, events_csv_text(imu_t, pd_t, dryrun=True))


# ----------------------------------------------------------------------------------------------------- signal
def detect_onsets(t: np.ndarray, v: np.ndarray, threshold: float | None = None, min_gap_s: float = 0.02) -> np.ndarray:
    """Rising threshold crossings of a sampled trace, linearly interpolated between samples.

    threshold defaults to midway between the 1st and 99.9th percentiles, so flashes with a duty cycle down to about
    0.2 % (a one-frame 16.7 ms or a half-frame 8.3 ms flash every 0.3-0.7 s) still set the bright level; a 5th-95th
    percentile midpoint collapses into the dark noise below 5 % duty and finds thousands of noise crossings. Raises
    ValueError if that span is under 10 robust noise sigmas (1.4826 x MAD): no flashes to find. Crossings closer than
    min_gap_s to the previous accepted onset are ignored (ringing). Works on |gyro| as well, for IMU events."""
    t = np.asarray(t, float)
    v = np.asarray(v, float)
    if threshold is None:
        lo, hi = np.percentile(v, [1, 99.9])
        sigma = 1.4826 * float(np.median(np.abs(v - np.median(v))))
        if hi - lo < 10.0 * sigma:
            raise ValueError(f"photodiode trace span {hi - lo:.3g} is under 10 noise sigmas ({sigma:.3g}): no flashes "
                             "found; pass an explicit threshold if the flashes are known to be there")
        threshold = (lo + hi) / 2.0
    above = v >= threshold
    idx = np.nonzero(~above[:-1] & above[1:])[0]
    out, last = [], -np.inf
    for i in idx:
        frac = (threshold - v[i]) / (v[i + 1] - v[i])
        tc = t[i] + frac * (t[i + 1] - t[i])
        if tc - last >= min_gap_s:
            out.append(tc)
            last = tc
    return np.array(out)


def match_latencies(imu_t, pd_t, max_latency_s: float = MAX_LATENCY_S, min_latency_s: float = MIN_LATENCY_S):
    """Pair each IMU event with the first photodiode onset at least min_latency_s after it, within max_latency_s and
    before the next IMU event. Onsets earlier than min_latency_s count as spurious. Returns (latencies_s,
    n_unmatched_imu, n_spurious_pd)."""
    imu_t = np.sort(np.asarray(imu_t, float))
    pd_t = np.sort(np.asarray(pd_t, float))
    lat, used = [], np.zeros(pd_t.size, bool)
    for k, ti in enumerate(imu_t):
        t_next = imu_t[k + 1] if k + 1 < imu_t.size else np.inf
        j = int(np.searchsorted(pd_t, ti + min_latency_s, side="left"))
        if j < pd_t.size and not used[j] and pd_t[j] - ti <= max_latency_s and pd_t[j] < t_next:
            lat.append(pd_t[j] - ti)
            used[j] = True
    lat = np.array(lat)
    return lat, int(imu_t.size - lat.size), int(pd_t.size - used.sum())


# --------------------------------------------------------------------------------------------------- analysis
def residuals_at(mtp_ms: float) -> dict:
    return {"constant_rate": RESIDUAL_CONST_RATE_AT_20MS * mtp_ms / 20.0,
            "constant_accel": RESIDUAL_CONST_ACCEL_AT_20MS * (mtp_ms / 20.0) ** 2}


def r_dsp7_at(mtp_ms: float, pose_deg: float = BUDGET["pose_err_deg"], calib_deg: float = BUDGET["calib_err_deg"]) -> dict:
    """R-DSP-7 total at a given motion-to-photon, with the design's pose and calib terms and both predictors."""
    res = residuals_at(mtp_ms)
    return {k: {"residual": r, "registration_deg": registration_rss_deg(pose_deg, calib_deg, mtp_ms, r),
                "passes_0p3": registration_rss_deg(pose_deg, calib_deg, mtp_ms, r) <= BUDGET["target_deg"]}
            for k, r in res.items()}


def analyse(imu_t, pd_t, max_latency_s: float = MAX_LATENCY_S, min_latency_s: float = MIN_LATENCY_S) -> dict:
    lat, unmatched, spurious = match_latencies(imu_t, pd_t, max_latency_s, min_latency_s)
    ms = 1000.0 * lat
    s = summary(ms)
    out = {"n_imu": int(np.size(imu_t)), "n_pd": int(np.size(pd_t)), "n_matched": int(lat.size),
           "unmatched_imu": unmatched, "spurious_pd": spurious,
           "latency_ms": {**s, "min": float(ms.min()) if ms.size else None}}
    if s["median"] is not None:
        out["r_dsp7_at_median"] = r_dsp7_at(s["median"])
        out["r_dsp7_at_p95"] = r_dsp7_at(s["p95"])
    out["design_mtp_ms"] = BUDGET["motion_to_photon_ms"]
    out["match_window_ms"] = [1000.0 * min_latency_s, 1000.0 * max_latency_s]
    out["scope"] = "latency only; the R-DSP-7 rows use the design's residual scalings, not a measured residual"
    return out


def analyse_csv(path) -> dict:
    imu, pd = read_events_csv(path)
    return analyse(imu, pd)


# ---------------------------------------------------------------------------------------------------- fixture
def synthetic_trace(n_events: int = 300, latency_ms: float = FIXTURE_LATENCY_MS, jitter_ms: float = FIXTURE_JITTER_MS,
                    seed: int = 7, fs_hz: float = FIXTURE_FS_HZ, rise_ms: float = FIXTURE_RISE_MS,
                    pulse_ms: float = FIXTURE_PULSE_MS, drop: float = FIXTURE_DROP, spurious: float = FIXTURE_SPURIOUS,
                    noise: float = 0.01):
    """IMU event times and a sampled photodiode trace (0 dark, 1 white) whose flashes start latency_ms (+ jitter)
    after each event. Returns (imu_t, t, v, true_latency_ms of the flashed events)."""
    rng = np.random.default_rng(seed)
    gaps = rng.uniform(0.3, 0.7, n_events)
    imu_t = 1.0 + np.cumsum(gaps)
    lat = latency_ms + rng.normal(0.0, jitter_ms, n_events)
    flashed = rng.random(n_events) >= drop
    starts = list(imu_t[flashed] + lat[flashed] / 1000.0)
    n_sp = int(round(spurious * n_events))
    for i in range(n_sp):
        k = rng.integers(0, n_events - 1)
        if i % 2 == 0:                     # mid-gap, outside every match window
            starts.append(imu_t[k] + 0.75 * (imu_t[k + 1] - imu_t[k]))
        else:                              # inside the window, before MIN_LATENCY_S (skipped by the matcher)
            starts.append(imu_t[k] + rng.uniform(0.002, 0.008))
    starts = np.sort(np.array(starts))
    T = imu_t[-1] + 1.0
    t = np.arange(0.0, T, 1.0 / fs_hz)
    v = np.zeros_like(t)
    rise_s = rise_ms / 1000.0 / 0.8        # 10-90% rise of a linear ramp is 0.8 of its length
    for s0 in starts:
        i0 = int(np.searchsorted(t, s0))
        i1 = int(np.searchsorted(t, s0 + pulse_ms / 1000.0))
        seg = t[i0:i1]
        v[i0:i1] = np.clip((seg - s0) / rise_s, 0.0, 1.0)
    v += rng.normal(0.0, noise, v.shape)
    return imu_t, t, v, lat[flashed]


def synthetic_fixture(**kw):
    """(imu_t, pd_onsets, true_latency_ms): the trace's onsets detected with detect_onsets."""
    imu_t, t, v, true_ms = synthetic_trace(**kw)
    return imu_t, detect_onsets(t, v), true_ms


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("csv", nargs="?", help="kind,t_s events CSV to analyse")
    ap.add_argument("--write-fixture", help="write the synthetic 30 ms fixture CSV here (DRYRUN first line)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    if a.write_fixture:
        imu, pd, _ = synthetic_fixture(seed=a.seed)
        write_events_csv(a.write_fixture, imu, pd)
    if a.csv:
        res = analyse_csv(a.csv)
        if Path(a.csv).read_text().startswith(DRYRUN + "\n"):     # a synthetic input stays marked as a dry run
            print(DRYRUN)
            res = {"DRYRUN": True, **res}
        print(json.dumps(res, indent=1))
    if not a.csv and not a.write_fixture:
        imu, pd, true_ms = synthetic_fixture(seed=a.seed)
        print(DRYRUN)
        print(json.dumps({"DRYRUN": True, "true_median_ms": float(np.median(true_ms)), **analyse(imu, pd)}, indent=1))


if __name__ == "__main__":
    main()
