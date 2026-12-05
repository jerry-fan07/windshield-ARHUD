"""Run every HiFi registration dry run on synthetic data and write the DRYRUN report (B-49, critique #12).

Writes, each beginning with the line DRYRUN:
  <out>/dryrun_results.json   all numbers (JSON after the first line)
  <out>/dryrun_report.md      the tables and the B-44 finding
  <out>/fm5_synthetic.csv     the FM-5 fixture (kind,t_s events), re-read for the FM-5 analysis

Nothing here is a measurement. Nothing here changes a design value: the comparison with the 0.20 deg pose term is
a finding for B-44.

Usage (from arglasses/):
  python3 build/hifi/registration/hifi_dryrun.py                    # full run, ~2 min, writes build/hifi/registration/out/
  python3 build/hifi/registration/hifi_dryrun.py --quick --out DIR  # small n, for tests
"""

from __future__ import annotations

import argparse
import datetime as _dt
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hifi_fm5  # noqa: E402
import hifi_sbs_render  # noqa: E402
import hifi_spaam  # noqa: E402
from hifi_common import (ARGLASSES, BUDGET, EYES_IN_CAMERA_M, IPD_ASSUMED_M, IPD_ENGINE_M, load_display,  # noqa: E402
                         write_dryrun, write_dryrun_json)

SEED = 7
CORNER_NOISE_SWEEP_PX = (0.05, 0.1, 0.25, 0.5, 1.0)   # ASSUMED sweep levels; FM-3 measures the real corner error
SPAAM_PAIRS = (6, 9, 12, 20)
# ASSUMED sweep levels of per-click screen noise; 7 px is chosen so one click's noise equals the 0.16 deg calib term at
# 44.5 px/deg, not a sourced click noise (rcICP Table 3 reports the resulting 2D reprojection error, not click noise;
# FM-4 measures it).
SPAAM_NOISE_PX = (0.0, 1.0, 3.0, 7.0)
# ASSUMED 3D stylus-point noise levels (per axis), standing in for the tag-pose error the stylus point inherits.
SPAAM_STYLUS_NOISE_MM = (1.0, 3.0)

# The camera behind the 0.20 deg pose term: data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes ("industrial
# global-shutter camera, 1280x960 ... 98 deg diagonal FOV", arXiv 1908.01450 section 5.1).
TOPOTAG_CAMERA = {"width": 1280, "height": 960, "dfov_deg": 98.0}
# TopoTag AprilTag 36h11 figures. Read at run time from the same record's specs where it has them; the Table 4
# position jitter (0.074 mm mean) is only in its notes (arXiv 1908.01450 Table 4), so it is restated here.
TOPOTAG_DEFAULTS = {"pose_position_err_mm_mean": 1.402, "pose_rotation_err_deg_mean": 0.010,
                    "pose_rotation_jitter_deg_mean": 0.133, "pose_position_jitter_mm_mean": 0.074}


def topotag_benchmark() -> dict:
    """TopoTag camera geometry (pinhole) and its AprilTag 36h11 figures, from data/hifi-parts.yaml where present."""
    out = dict(TOPOTAG_DEFAULTS)
    out["source"] = "build/hifi/registration/hifi_dryrun.py TOPOTAG_DEFAULTS"
    try:
        import yaml
        recs = yaml.safe_load((ARGLASSES / "data" / "hifi-parts.yaml").read_text()) or []
        rec = next(r for r in recs if isinstance(r, dict) and r.get("id") == "topotag-apriltag-pose-benchmark")
        got = []
        for k in ("pose_position_err_mm_mean", "pose_rotation_err_deg_mean", "pose_rotation_jitter_deg_mean"):
            v = ((rec.get("specs") or {}).get(k) or {}).get("v")
            if isinstance(v, (int, float)):
                out[k] = float(v)
                got.append(k)
        if got:
            out["source"] = ("data/hifi-parts.yaml#topotag-apriltag-pose-benchmark." + "/".join(got)
                             + "; position jitter 0.074 mm from its notes (arXiv 1908.01450 Table 4)")
    except (OSError, ImportError, StopIteration, AttributeError, ValueError):
        pass
    c = TOPOTAG_CAMERA
    half_diag = math.hypot(c["width"], c["height"]) / 2.0
    f = half_diag / math.tan(math.radians(c["dfov_deg"]) / 2.0)
    hfov = math.degrees(2.0 * math.atan(c["width"] / 2.0 / f))
    out["camera"] = {**c, "f_px": f, "hfov_deg": hfov, "px_per_deg_mean": c["width"] / hfov,
                     "px_per_deg_diag": 2.0 * half_diag / c["dfov_deg"], "px_per_deg_centre": f * math.pi / 180.0}
    return out


def noise_for(rows: list, value_fn, target: float):
    """Corner noise (px) at which value_fn(row) reaches target, by linear interpolation between adjacent rows sorted
    by corner noise. Returns (noise_px or None, 'interp' | 'below' | 'above')."""
    pts = sorted((r["corner_noise_px"], value_fn(r)) for r in rows)
    if target <= pts[0][1]:
        return None, "below"
    for (n0, v0), (n1, v1) in zip(pts[:-1], pts[1:], strict=True):
        if v0 <= target <= v1 and v1 > v0:
            return n0 + (n1 - n0) * (target - v0) / (v1 - v0), "interp"
    return None, "above"


def _noise_text(res, lo_label: str, hi_label: str) -> str:
    n, st = res
    if st == "interp":
        return f"about {n:.2g} px"
    return lo_label if st == "below" else hi_label


def run_tags(n: int, plate_n: int) -> dict:
    import hifi_tags as T
    if not T.HAVE_ARUCO:
        return {"skipped": "OpenCV with cv2.aruco.DICT_APRILTAG_36h11 not available"}
    from hifi_common import implied_vfov_deg, intrinsics_from_fov
    cam = T.CameraConfig()
    out = {
        "camera": {"width": cam.width, "height": cam.height, "hfov_deg": cam.hfov_deg, "vfov_deg": cam.vfov_deg,
                   "fx_px": float(cam.K[0, 0]), "fy_px": float(cam.K[1, 1]), "square_pixels": cam.square_pixels,
                   "vfov_implied_deg": implied_vfov_deg(cam.K, cam.height),
                   "fy_from_vfov_px": float(intrinsics_from_fov(cam.width, cam.height, cam.hfov_deg, cam.vfov_deg)[1, 1]),
                   "px_per_deg_mean": cam.px_per_deg_mean(), "px_per_deg_centre": cam.px_per_deg_centre(),
                   "source": "data/sensing-compute-power.yaml#luxonis-oak-d-sr (res_h_px, res_v_px, camera_hfov_deg, "
                             "camera_vfov_deg); pinhole, square pixels ASSUMED, no distortion"},
        "topotag": topotag_benchmark(),
        "tag_size_m": T.TAG_SIZE_M, "dist_m": T.TAG_DIST_M,
        "tag_px_at_dist": float(cam.K[0, 0] * T.TAG_SIZE_M / T.TAG_DIST_M),
        "render": {"blur_sigma_px": T.RENDER_BLUR_SIGMA_PX, "noise_dn": T.RENDER_NOISE_DN,
                   "dark_dn": T.RENDER_DARK_DN, "light_dn": T.RENDER_LIGHT_DN, "supersample": 4,
                   "max_tilt_deg": T.MAX_TILT_DEG, "max_offaxis_deg": T.MAX_OFFAXIS_DEG},
        "eyes_in_camera_m": {k: v.tolist() for k, v in EYES_IN_CAMERA_M.items()},
    }
    t0 = time.time()
    out["noise_free"] = T.monte_carlo_single(n=n, seed=SEED, corner_noise_px=0.0, rcfg=T.RenderConfig(noise_dn=0.0))
    out["noise_free_ippe_only"] = T.monte_carlo_single(n=n, seed=SEED, corner_noise_px=0.0,
                                                       rcfg=T.RenderConfig(noise_dn=0.0), refine_lm=False)
    out["noise_free_opencv_subpix_only"] = T.monte_carlo_single(n=n, seed=SEED, corner_noise_px=0.0,
                                                                rcfg=T.RenderConfig(noise_dn=0.0), refine="subpix")
    out["detector_noise_only"] = T.monte_carlo_single(n=n, seed=SEED, corner_noise_px=0.0)
    out["corner_noise_sweep"] = [T.monte_carlo_single(n=n, seed=SEED, corner_noise_px=s) for s in CORNER_NOISE_SWEEP_PX]
    out["plate"] = [T.monte_carlo_plate(n=plate_n, seed=SEED, corner_noise_px=s) for s in (0.0, 0.25, 1.0)]
    out["seconds"] = time.time() - t0
    return out


def run_spaam(trials: int) -> dict:
    disp = load_display()
    res = [hifi_spaam.monte_carlo(n, s, trials, SEED, display=disp) for n in SPAAM_PAIRS for s in SPAAM_NOISE_PX]
    res.append({**hifi_spaam.monte_carlo(6, 1.0, trials, SEED, display=disp, normalise=False), "note": "no Hartley"})
    res += [{**hifi_spaam.monte_carlo(n, 1.0, trials, SEED, display=disp, noise_mm=m),
             "note": "ASSUMED stylus-point noise; FM-4 replaces it"} for n in (12, 20) for m in SPAAM_STYLUS_NOISE_MM]
    return {"display": disp, "px_per_deg_centre": hifi_spaam.px_per_deg_centre(disp),
            "tracker_pitch_down_deg": hifi_spaam.TRACKER_PITCH_DOWN_DEG,
            "align_depth_m": list(hifi_spaam.ALIGN_DEPTH_M), "results": res}


def run_sbs() -> dict:
    S = hifi_sbs_render
    c64 = S.config_from_params(IPD_ENGINE_M)
    c63 = S.config_from_params(IPD_ASSUMED_M)
    return {"ipd_64mm": S.disparity_check(c64, S.MARKER_Z_M),
            "ipd_63mm_assumed": S.disparity_check(c63, S.MARKER_Z_M),
            "ipd_64mm_offaxis": S.disparity_check(c64, S.MARKER_Z_M, x_m=0.05, y_m=-0.03),
            "world_locked_yaw5": S.world_locked_check(c64, 5.0),
            "per_eye_shift_deg_per_mm_ipd_error": math.degrees(math.atan(0.0005 / S.MARKER_Z_M))}


def run_fm5(out_dir: Path) -> dict:
    one_frame = {}
    for pulse in (16.7, 8.3):            # one and half a 60 Hz frame: low-duty flashes (not written to a file)
        imu1, t1, v1, true1 = hifi_fm5.synthetic_trace(seed=SEED, pulse_ms=pulse)
        a1 = hifi_fm5.analyse(imu1, hifi_fm5.detect_onsets(t1, v1))
        one_frame[f"{pulse:g}"] = {"median_ms": a1["latency_ms"]["median"], "true_median_ms": float(np.median(true1)),
                                   "n_matched": a1["n_matched"], "n_pd": a1["n_pd"]}
    imu, pd, true_ms = hifi_fm5.synthetic_fixture(seed=SEED)
    path = hifi_fm5.write_events_csv(out_dir / "fm5_synthetic.csv", imu, pd)
    res = hifi_fm5.analyse_csv(path)
    res["fixture"] = {"file": path.name, "latency_ms": hifi_fm5.FIXTURE_LATENCY_MS,
                      "jitter_ms": hifi_fm5.FIXTURE_JITTER_MS, "true_median_ms": float(np.median(true_ms)),
                      "fs_hz": hifi_fm5.FIXTURE_FS_HZ, "rise_ms": hifi_fm5.FIXTURE_RISE_MS,
                      "drop": hifi_fm5.FIXTURE_DROP, "spurious": hifi_fm5.FIXTURE_SPURIOUS}
    res["median_error_ms"] = res["latency_ms"]["median"] - res["fixture"]["true_median_ms"]
    res["r_dsp7_at_design_mtp"] = hifi_fm5.r_dsp7_at(BUDGET["motion_to_photon_ms"])
    res["short_flash_pulse_ms"] = one_frame
    return res


# ------------------------------------------------------------------------------------------------------ report
def _f(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def _row(label, s, nd=3):
    return f"| {label} | {_f(s['mean'], nd)} | {_f(s['median'], nd)} | {_f(s['p95'], nd)} | {_f(s['max'], nd)} |"


def render_report(r: dict) -> str:
    L = []
    a = L.append
    a("# HiFi rev 1.1 registration software: synthetic dry run (B-49, critique #12)")
    a("")
    a(f"Generated {r['generated']} by `python3 build/hifi/registration/hifi_dryrun.py{' --quick' if r['quick'] else ''}` "
      f"(seed {SEED}). **Synthetic data, not a measurement**: no number here may back a MEASURED src, and nothing "
      "here changes a design value. FM-3, FM-4 and FM-5 (design.md section 11) measure the real errors.")
    a("")
    tg = r["tags"]
    a("## 1. AprilTag 36h11 pose (hifi_tags.py)")
    a("")
    if "skipped" in tg:
        a(f"Skipped: {tg['skipped']}.")
    else:
        c = tg["camera"]
        tt = tg["topotag"]["camera"]
        a(f"Camera: {c['width']} x {c['height']}, {c['hfov_deg']:g} x {c['vfov_deg']:g} deg ({c['source']}); "
          f"fx = fy = {c['fx_px']:.1f} px (square pixels ASSUMED: the rounded {c['vfov_deg']:g} deg VFOV would give fy "
          f"{c['fy_from_vfov_px']:.1f} px; square pixels imply {c['vfov_implied_deg']:.2f} deg). Pixel density "
          f"{c['px_per_deg_mean']:.1f} px/deg as resolution over FOV, {c['px_per_deg_centre']:.1f} px/deg at the image "
          f"centre (fx x pi/180). The TopoTag camera behind the 0.20 deg term ({tt['width']} x {tt['height']}, "
          f"{tt['dfov_deg']:g} deg diagonal, data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes) is, with the "
          f"same pinhole model, {tt['px_per_deg_mean']:.1f} px/deg over its {tt['hfov_deg']:.1f} deg HFOV and "
          f"{tt['px_per_deg_centre']:.1f} px/deg at the centre. Tag {tg['tag_size_m'] * 100:g} cm "
          f"black-border edge (design.md FM-3; the black-edge reading is ASSUMED) at {tg['dist_m']:.2f} m: about "
          f"{tg['tag_px_at_dist']:.0f} px across. Render: 4x super-sampled warp, blur sigma "
          f"{tg['render']['blur_sigma_px']} px, tilt 0-{tg['render']['max_tilt_deg']:g} deg, centre within "
          f"{tg['render']['max_offaxis_deg']:g} deg of the axis (all ASSUMED). Pipeline: cv2.aruco detection, edge-line "
          "corner refinement, solvePnP SOLVEPNP_IPPE_SQUARE, then solvePnPRefineLM. Eyes at "
          f"{tg['eyes_in_camera_m']['R']} m from the camera (all ASSUMED until the frame CAD).")
        a("")
        a("Rotation error, degrees:")
        a("")
        a("| Case | mean | median | p95 | max |")
        a("|---|---:|---:|---:|---:|")
        nf = tg["noise_free"]
        a(_row(f"noise-free, edge refinement + LM (n = {nf['detected']}; {nf['rotation_err_n_above_0p05_deg']} above "
               "0.05 deg)", nf["rotation_err_deg"], 4))
        for k, s in nf["rotation_err_deg_by_tilt"].items():
            a(_row(f"  noise-free, tilt {k} deg (n = {s['n']})", s, 4))
        ni = tg["noise_free_ippe_only"]
        a(_row(f"noise-free, edge refinement, IPPE_SQUARE without LM ({ni['rotation_err_n_above_0p05_deg']} above "
               "0.05 deg)", ni["rotation_err_deg"], 4))
        so = tg["noise_free_opencv_subpix_only"]
        a(_row("noise-free, OpenCV CORNER_REFINE_SUBPIX only", so["rotation_err_deg"], 4))
        dn = tg["detector_noise_only"]
        a(_row(f"{dn['noise_dn']:g} DN image noise, no corner noise", dn["rotation_err_deg"], 4))
        for s in tg["corner_noise_sweep"]:
            a(_row(f"{s['corner_noise_px']:g} px Gaussian corner noise (n = {s['detected']})", s["rotation_err_deg"], 3))
        a("")
        a(f"Noise-free corner error of the detector: mean {nf['detector_corner_err_px']['mean']:.4f} px; with "
          f"{dn['noise_dn']:g} DN noise {dn['detector_corner_err_px']['mean']:.4f} px.")
        a("")
        a(f"Position error of the tag centre, by corner noise (single tag; every row also has the {dn['noise_dn']:g} "
          "DN image noise, so the 0 row is the detector alone). design.md section 6 reads TopoTag's 1.402 mm as a "
          "lateral error at 400 mm; both readings are given:")
        a("")
        a("| Corner noise (px) | rotation mean / p95 (deg) | position mean / p95 (mm) | along sight mean (mm) | "
          "lateral mean (mm) | atan(lateral / 400 mm) mean / p95 (deg) | atan(position / 400 mm) mean / p95 (deg) |")
        a("|---:|---:|---:|---:|---:|---:|---:|")
        for s in [dn] + tg["corner_noise_sweep"]:
            bl, bt = s["budget_style_deg_atan_lateral_over_400mm"], s["budget_style_deg_atan_pos_over_400mm"]
            a(f"| {s['corner_noise_px']:g} | {_f(s['rotation_err_deg']['mean'])} / {_f(s['rotation_err_deg']['p95'])} | "
              f"{_f(s['position_err_mm']['mean'], 2)} / {_f(s['position_err_mm']['p95'], 2)} | "
              f"{_f(s['depth_err_mm']['mean'], 2)} | {_f(s['lateral_err_mm']['mean'], 2)} | "
              f"{_f(bl['mean'])} / {_f(bl['p95'])} | {_f(bt['mean'])} / {_f(bt['p95'])} |")
        a("")
        a("Overlay error at the eye (deg, mean / p95; both eyes pooled), single tag. In-plane: points 0, 50 and 100 mm "
          "from the tag centre in the tag plane. Off-plane: points 50 and 100 mm from the centre along the tag normal, "
          "both sides (all ASSUMED geometry). FM-3 passes on the mean (design.md section 11):")
        a("")
        a(_overlay_header("Corner noise (px)"))
        for s in [dn] + tg["corner_noise_sweep"]:
            a(_overlay_row(f"{s['corner_noise_px']:g}", s))
        a("")
        a("ASSUMED 4-tag plate (tags at (+/-55, +/-35) mm, one PnP over all 16 corners), levers from the plate centre:")
        a("")
        a("| Corner noise (px) | rotation mean / p95 (deg) |")
        a("|---:|---:|")
        for s in tg["plate"]:
            a(f"| {s['corner_noise_px']:g} | {_f(s['rotation_err_deg']['mean'])} / {_f(s['rotation_err_deg']['p95'])} |")
        a("")
        a(_overlay_header("Corner noise (px)"))
        for s in tg["plate"]:
            a(_overlay_row(f"{s['corner_noise_px']:g}", s))
        a("")
    sp = r["spaam"]
    a("## 2. SPAAM by DLT (hifi_spaam.py)")
    a("")
    a(f"Display per eye {sp['display']['res_h_px']} x {sp['display']['res_v_px']}, {sp['display']['fov_h_deg']:g} x "
      f"{sp['display']['fov_v_deg']:g} deg ({sp['display']['source']}), {sp['px_per_deg_centre']:.1f} px/deg at the "
      f"centre; square pixels (fy = fx, see section 3). Alignments at {sp['align_depth_m'][0]:g}-{sp['align_depth_m'][1]:g} m (ASSUMED), tracker pitched "
      f"{sp['tracker_pitch_down_deg']:g} deg below the display axis (ASSUMED). Hartley-normalised DLT. "
      "'Fit' is the reprojection angle on the alignment pairs; 'held-out' is the overlay error at 0.40 m on a 7 x 7 "
      "grid of points not used in the fit (mean per trial), which is what calib_err_deg (0.16 deg) stands for.")
    a("")
    a("Screen-noise levels are ASSUMED sweep values (7 px is chosen to equal the 0.16 deg calib term per click, not a "
      "sourced click noise). Stylus-point noise (mm, per axis) is ASSUMED and stands in for the tag-pose error the "
      "stylus point inherits from the same tracker.")
    a("")
    a("| Pairs | screen noise (px) | stylus noise (mm) | fit mean (deg) | held-out mean | held-out median | held-out p95 |")
    a("|---:|---:|---:|---:|---:|---:|---:|")
    for s in sp["results"]:
        h = s["heldout_err_deg_at_0p40m"]
        a(f"| {s['n_pairs']}{' (no Hartley)' if not s['normalise'] else ''} | {s['noise_px']:g} | {s['noise_mm']:g} | "
          f"{s['fit_reprojection_deg']['mean']:.2e} | {_f(h['mean'], 4)} | {_f(h['median'], 4)} | {_f(h['p95'], 4)} |")
    a("")
    sb = r["sbs"]
    a("## 3. Side-by-side render (hifi_sbs_render.py)")
    a("")
    s64, s63 = sb["ipd_64mm"], sb["ipd_63mm_assumed"]
    a(f"Frame {s64['frame_shape'][1]} x {s64['frame_shape'][0]}; per-eye fx = fy = {s64['fx_px']:.1f} px from "
      f"{s64['fov_h_deg']:g} deg ({s64['display_source']}), square pixels (one 7.65 um pitch, "
      "data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.pixel_pitch_um). params.yaml's fov_h_deg "
      f"{s64['fov_h_deg']:g} / fov_v_deg {s64['fov_v_deg']:g} are not a square-pixel pair: they imply fx / fy = "
      f"{s64['fx_px'] / s64['fov_v_nonsquare_fy_px']:.3f} at {s64['frame_shape'][1] // 2} x {s64['frame_shape'][0]}; "
      f"square pixels with fx {s64['fx_px']:.1f} give V {s64['fov_v_implied_deg']:.1f} deg. Engines ASSUMED parallel "
      f"(design.md a6 fixes neither parallel nor toed-in). Marker world-locked at {s64['z_m']:g} m.")
    a("")
    a("| IPD | measured disparity (px) | analytic fx x IPD / Z (px) | error (px) |")
    a("|---|---:|---:|---:|")
    a(f"| 64 mm (vendor-recommended spacing, slot centre) | {s64['disparity_measured_px']:.3f} | {s64['disparity_analytic_px']:.3f} | "
      f"{s64['disparity_error_px']:+.4f} |")
    a(f"| 63 mm (ASSUMED) | {s63['disparity_measured_px']:.3f} | {s63['disparity_analytic_px']:.3f} | "
      f"{s63['disparity_error_px']:+.4f} |")
    so = sb["ipd_64mm_offaxis"]
    a(f"| 64 mm, marker 50 mm right and 30 mm up | {so['disparity_measured_px']:.3f} | {so['disparity_analytic_px']:.3f} | "
      f"{so['disparity_error_px']:+.4f} |")
    a("")
    wl = sb["world_locked_yaw5"]
    a(f"Per-eye offset of the marker {s64['per_eye_offset_deg']:.2f} deg (design.md a6: 4.07 deg if one image were "
      f"mirrored to both eyes). A 1 mm IPD error moves each eye's image by {sb['per_eye_shift_deg_per_mm_ipd_error']:.3f} "
      f"deg at 0.45 m unless per-eye SPAAM absorbs it. World lock: after a 5 deg head yaw the marker centroid is within "
      f"{max(wl['error_px'].values()):.4f} px of the re-projected point in both eyes (shift "
      f"{wl['shift_px']['L']:.1f} / {wl['shift_px']['R']:.1f} px).")
    a("")
    f5 = r["fm5"]
    a("## 4. FM-5 motion-to-photon analysis (hifi_fm5.py)")
    a("")
    fx = f5["fixture"]
    lm = f5["latency_ms"]
    a(f"Fixture `{fx['file']}`: {f5['n_imu']} IMU events, flashes {fx['latency_ms']:g} ms (+/- {fx['jitter_ms']:g} ms) "
      f"later, photodiode sampled at {fx['fs_hz']:g} Hz with a {fx['rise_ms']:g} ms rise, {fx['drop']:.0%} dropped and "
      f"{fx['spurious']:.0%} spurious flashes, half of them 2-8 ms after an event (all ASSUMED). Onsets found by "
      f"threshold crossing (midway between the 1st and 99.9th percentiles), then matched in a "
      f"{f5['match_window_ms'][0]:g}-{f5['match_window_ms'][1]:g} ms window (the 10 ms floor is ASSUMED). A spurious "
      "onset between the floor and the real flash would be taken as the response; the log cannot tell them apart.")
    a("")
    sf = f5["short_flash_pulse_ms"]
    a("Low-duty flashes (same fixture, flash held " + " and ".join(f"{k} ms" for k in sf) + "): median "
      + " and ".join(f"{v['median_ms']:.2f} ms (true {v['true_median_ms']:.2f})" for v in sf.values()) + ".")
    a("")
    a("Scope: latency only. The prediction residual (FM-5's predictor comparison) needs a pose log against "
      "platform-encoder ground truth, which is not implemented here; the R-DSP-7 rows below use the design's residual "
      "scalings, not a measured residual.")
    a("")
    a(f"Matched {f5['n_matched']}, unmatched IMU {f5['unmatched_imu']}, spurious onsets {f5['spurious_pd']}. "
      f"Latency median **{lm['median']:.2f} ms** (true median {fx['true_median_ms']:.2f}, error "
      f"{f5['median_error_ms']:+.2f} ms), p95 {lm['p95']:.2f} ms, mean {lm['mean']:.2f}, min {lm['min']:.2f}, "
      f"max {lm['max']:.2f}.")
    a("")
    b = r["budget"]
    a(f"R-DSP-7 that the analysis reports at the median (pose {b['pose_err_deg']:g}, calib {b['calib_err_deg']:g}, "
      f"{b['head_rate_dps']:g} deg/s, design residual scalings; budget read from {b['source']}):")
    a("")
    a("| MTP | constant-rate residual | total (deg) | constant-acceleration residual | total (deg) |")
    a("|---|---:|---:|---:|---:|")
    for lbl, d in [(f"{lm['median']:.1f} ms (fixture median)", f5["r_dsp7_at_median"]),
                   (f"{BUDGET['motion_to_photon_ms']:g} ms (design)", f5["r_dsp7_at_design_mtp"])]:
        a(f"| {lbl} | {d['constant_rate']['residual']:.3f} | {d['constant_rate']['registration_deg']:.3f} | "
          f"{d['constant_accel']['residual']:.3f} | {d['constant_accel']['registration_deg']:.3f} |")
    a("")
    a("## 5. Finding for B-44 (not a design change)")
    a("")
    for line in r["findings"]:
        a(f"- {line}")
    a("")
    a("## 6. Running it on the J4012 (build steps 4, 6, 7)")
    a("")
    a("- `python3 -m pytest -q build/hifi/registration` (no hardware).")
    a("- `python3 build/hifi/registration/hifi_dryrun.py` regenerates this report and `dryrun_results.json`.")
    a("- `hifi_tags.TagPoseEstimator(CameraConfig(dist=...)).estimate(frame)` on OAK-D SR frames once FM-3 has "
      "calibrated K and distortion through the goggle lens; `estimate_plate` for a tag plate.")
    a("- `hifi_spaam.dlt_projection(X_tracker, x_clicked)` per eye with at least 6 (better 12 or more) alignments; "
      "`reprojection_angles_deg` for the fit residual.")
    a("- `python3 build/hifi/registration/hifi_sbs_render.py --show` puts the 3840 x 1200 side-by-side frame on the "
      "HDMI output for the per-eye check (a6).")
    a("- `python3 build/hifi/registration/hifi_fm5.py fm5.csv` analyses an FM-5 event log (one clock for the IMU events "
      "and the photodiode).")
    a("")
    return "\n".join(L) + "\n"


def _overlay_header(first: str) -> str:
    return (f"| {first} | in-plane 0 mm | in-plane 50 mm | in-plane 100 mm | off-plane 50 mm | off-plane 100 mm |\n"
            "|---:|---:|---:|---:|---:|---:|")


def _overlay_row(label: str, s: dict) -> str:
    g, n = s["registration_deg_by_lever_mm"], s["registration_deg_by_normal_lever_mm"]
    cells = [g["0"], g["50"], g["100"], n["50"], n["100"]]
    return f"| {label} | " + " | ".join(f"{_f(c['mean'])} / {_f(c['p95'])}" for c in cells) + " |"


def findings(r: dict) -> list[str]:
    """The B-44 finding, worded from the numbers (so a rerun with other settings cannot keep a stale verdict).

    One statistic throughout: the mean, because the 0.20 deg term comes from TopoTag's mean error and FM-3 passes on
    'mean <= 0.20 deg' (design.md section 11). p95 values are given for information."""
    out = []
    pose = BUDGET["pose_err_deg"]
    tg = r["tags"]
    if "skipped" not in tg:
        c = tg["camera"]
        tb = tg["topotag"]
        tt = tb["camera"]
        sweep = tg["corner_noise_sweep"]
        dn = tg["detector_noise_only"]
        rows = [dn] + list(sweep)
        one = next(s for s in sweep if s["corner_noise_px"] == 1.0)
        g, gn = one["registration_deg_by_lever_mm"], one["registration_deg_by_normal_lever_mm"]
        bl, bt = one["budget_style_deg_atan_lateral_over_400mm"], one["budget_style_deg_atan_pos_over_400mm"]
        coarser = c["px_per_deg_centre"] < tt["px_per_deg_centre"] or c["px_per_deg_mean"] < tt["px_per_deg_mean"]
        out.append(
            f"Tracker density: the OAK-D SR is {c['px_per_deg_mean']:.1f} px/deg as resolution over FOV and "
            f"{c['px_per_deg_centre']:.1f} px/deg at the centre (pinhole), so 1 px is {1 / c['px_per_deg_centre']:.3f} "
            f"deg there. The TopoTag camera behind the {pose:.2f} deg term ({tt['width']} x {tt['height']}, "
            f"{tt['dfov_deg']:g} deg diagonal; data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes) is "
            f"{tt['px_per_deg_mean']:.1f} px/deg over its {tt['hfov_deg']:.1f} deg HFOV and "
            f"{tt['px_per_deg_centre']:.1f} px/deg at the centre: "
            + ("the OAK-D SR is coarser on at least one of these, so tracker resolution could make the term optimistic."
               if coarser else "the OAK-D SR is not coarser, so tracker resolution is not a reason for the term to be "
               "optimistic."))
        frac = one["depth_err_mm"]["mean"] / one["position_err_mm"]["mean"]
        out.append(
            f"At 1 px Gaussian corner noise (n = {one['detected']}, seed {SEED}), one 5 cm tag at 0.40 m: rotation error "
            f"mean {one['rotation_err_deg']['mean']:.2f} deg (p95 {one['rotation_err_deg']['p95']:.2f}); tag-centre "
            f"position error mean {one['position_err_mm']['mean']:.2f} mm, {frac:.0%} of it along the line of sight; "
            f"lateral {one['lateral_err_mm']['mean']:.2f} mm. design.md section 6 reads TopoTag's 1.402 mm as a lateral "
            f"error at 400 mm: the same reading here, atan(lateral / 400 mm), is {bl['mean']:.3f} deg mean "
            f"(p95 {bl['p95']:.3f}). atan(total position / 400 mm) is {bt['mean']:.2f} deg mean (p95 {bt['p95']:.2f}), "
            "but the along-sight part moves an overlay only through the eye-camera offset.")
        out.append(
            f"Overlay error at the eye at 1 px, mean (p95): in the tag plane {g['0']['mean']:.3f} ({g['0']['p95']:.3f}) "
            f"deg at the tag centre, {g['50']['mean']:.3f} ({g['50']['p95']:.3f}) at 50 mm and {g['100']['mean']:.3f} "
            f"({g['100']['p95']:.3f}) at 100 mm; off the tag plane along its normal {gn['50']['mean']:.3f} "
            f"({gn['50']['p95']:.3f}) at 50 mm and {gn['100']['mean']:.3f} ({gn['100']['p95']:.3f}) at 100 mm. Tilt "
            "error moves in-plane points mostly along the line of sight, and off-plane points across it.")
        levers = [("in-plane 0 mm", lambda s: s["registration_deg_by_lever_mm"]["0"]["mean"]),
                  ("in-plane 50 mm", lambda s: s["registration_deg_by_lever_mm"]["50"]["mean"]),
                  ("in-plane 100 mm", lambda s: s["registration_deg_by_lever_mm"]["100"]["mean"]),
                  ("off-plane 50 mm", lambda s: s["registration_deg_by_normal_lever_mm"]["50"]["mean"]),
                  ("off-plane 100 mm", lambda s: s["registration_deg_by_normal_lever_mm"]["100"]["mean"])]
        top = max(s["corner_noise_px"] for s in sweep)
        tgt = [("Table 3 mean position error", tb["pose_position_err_mm_mean"], "mm",
                lambda s: s["position_err_mm"]["mean"]),
               ("Table 4 mean position jitter", tb["pose_position_jitter_mm_mean"], "mm",
                lambda s: s["position_err_mm"]["mean"]),
               ("Table 4 mean rotation jitter", tb["pose_rotation_jitter_deg_mean"], "deg",
                lambda s: s["rotation_err_deg"]["mean"]),
               ("Table 3 mean rotation error", tb["pose_rotation_err_deg_mean"], "deg",
                lambda s: s["rotation_err_deg"]["mean"])]
        eq, levels = [], []
        for lbl, v, unit, fn in tgt:
            res = noise_for(rows, fn, v)
            if res[1] == "interp":
                levels.append(res[0])
            eq.append(f"{lbl} {v:g} {unit} matches " + _noise_text(
                res, f"less than the detector-only row ({fn(dn):.3g} {unit})", f"more than {top:g} px"))
        topo_max = max(levels) if levels else None
        out.append(
            "Which corner noise the TopoTag AprilTag 36h11 figures correspond to in this harness depends on the "
            f"metric ({tb['source']}): " + "; ".join(eq) + ". Table 3 is the error between adjacent robot positions "
            "and Table 4 a frame-to-frame spread of a static tag, not absolute errors, so these are rough. 1 px is "
            + (f"{1.0 / topo_max:.1f}x the highest of them" if topo_max else "above all of them")
            + ": a stress level, not the benchmark's level.")
        within = [lbl for lbl, fn in levers if fn(one) <= pose]
        over = [lbl for lbl, fn in levers if fn(one) > pose]
        brk = [(lbl, noise_for(rows, fn, pose)) for lbl, fn in levers]
        be = "; ".join(f"{lbl}: " + _noise_text(res, "below every swept level", f"not reached up to {top:g} px")
                       for lbl, res in brk)
        verdict = (f"Verdict (mean, the FM-3 pass statistic): at 1 px corner noise one 5 cm tag keeps the mean overlay "
                   f"error within {pose:.2f} deg at {', '.join(within) or 'no lever arm tested'} and exceeds it at "
                   f"{', '.join(over) or 'no lever arm tested'}. Corner noise at which the mean reaches {pose:.2f} deg: "
                   f"{be}.")
        if topo_max is not None:
            ok = [lbl for lbl, res in brk if res[1] == "above" or (res[1] == "interp" and res[0] > topo_max)]
            bad = [lbl for lbl, res in brk if res[1] == "below" or (res[1] == "interp" and res[0] <= topo_max)]
            verdict += (f" At the highest TopoTag-implied level (about {topo_max:.2g} px) the term holds at "
                        f"{', '.join(ok) or 'no lever arm tested'}" + (f" and is exceeded at {', '.join(bad)}" if bad
                                                                         else "") + ".")
        verdict += (" Whether the term is optimistic for this build therefore depends on the real corner noise and on "
                    "where the content sits relative to the tags"
                    + (", and possibly on the tracker's coarser pixel density." if coarser else
                       ", not on the tracker's pixel density.")
                    + " FM-3 measures the corner noise through the goggle lens; B-44 decides the tag layout and the "
                    "lever arms it budgets for.")
        out.append(verdict)
        p1 = next(s for s in tg["plate"] if s["corner_noise_px"] == 1.0)
        gp, gpn = p1["registration_deg_by_lever_mm"], p1["registration_deg_by_normal_lever_mm"]
        out.append(
            f"An ASSUMED 4-tag plate fused in one PnP, at 1 px, mean (p95): {gp['100']['mean']:.3f} "
            f"({gp['100']['p95']:.3f}) deg 100 mm from the plate centre in its plane, {gpn['50']['mean']:.3f} "
            f"({gpn['50']['p95']:.3f}) at 50 mm and {gpn['100']['mean']:.3f} ({gpn['100']['p95']:.3f}) at 100 mm off "
            "it. A layout that spans the content cuts the lever-arm term, so B-44 could budget the pose term per "
            "layout and per lever arm (in-plane and off-plane) instead of one number.")
        out.append(
            f"The synthetic detector's own corner error is {dn['detector_corner_err_px']['mean']:.3f} px at "
            f"{dn['noise_dn']:g} DN noise; the real corner error (lens distortion residual through the goggle, print "
            "quality, motion blur) is unknown until FM-3.")
        nf, ni = tg["noise_free"], tg["noise_free_ippe_only"]
        bins = nf["rotation_err_deg_by_tilt"]
        out.append(
            f"Noise-free renders (n = {nf['detected']}): rotation error mean {nf['rotation_err_deg']['mean']:.4f} deg, "
            f"median {nf['rotation_err_deg']['median']:.4f}, p95 {nf['rotation_err_deg']['p95']:.4f}, max "
            f"{nf['rotation_err_deg']['max']:.4f}; {nf['rotation_err_n_above_0p05_deg']} of {nf['detected']} above 0.05 "
            "deg. By tilt, p95 is " + ", ".join(f"{_f(v['p95'], 4)} deg at {k} deg" for k, v in bins.items())
            + f". Without the LM refinement (IPPE_SQUARE's closed form alone) on the same renders and corners, the max "
            f"is {ni['rotation_err_deg']['max']:.4f} deg and {ni['rotation_err_n_above_0p05_deg']} renders exceed 0.05 "
            "deg (by tilt bin: " + ", ".join(f"{v} at {k} deg" for k, v in
                                             ni["rotation_err_n_above_0p05_deg_by_tilt"].items())
            + "): the difference is the solver's, not the geometry's.")
    sp = {(s["n_pairs"], s["noise_px"], s.get("noise_mm", 0.0), s["normalise"]): s for s in r["spaam"]["results"]}
    ppd = r["spaam"]["px_per_deg_centre"]
    h6, h12 = sp[(6, 1.0, 0.0, True)]["heldout_err_deg_at_0p40m"], sp[(12, 1.0, 0.0, True)]["heldout_err_deg_at_0p40m"]
    h20_7 = sp[(20, 7.0, 0.0, True)]["heldout_err_deg_at_0p40m"]
    sty = [(m, sp[(12, 1.0, m, True)]["heldout_err_deg_at_0p40m"]) for m in SPAAM_STYLUS_NOISE_MM
           if (12, 1.0, m, True) in sp]
    out.append(
        f"SPAAM: 6 pairs recover P exactly without noise, but at 1 px the held-out error is {h6['mean']:.3f} deg mean, "
        f"{h6['p95']:.3f} deg p95 (12 equations for 11 unknowns); 12 pairs give {h12['mean']:.3f} / {h12['p95']:.3f}. "
        f"At an ASSUMED 7 px per click ({7 / ppd:.3f} deg at {ppd:.1f} px/deg, chosen to equal the calib term; rcICP "
        f"Table 3 reports the resulting 2D reprojection error, not click noise) 20 pairs give {h20_7['mean']:.3f} / "
        f"{h20_7['p95']:.3f} deg. With 12 pairs at 1 px plus ASSUMED stylus-point noise: "
        + "; ".join(f"{m:g} mm gives {h['mean']:.3f} / {h['p95']:.3f}" for m, h in sty)
        + ". The stylus point comes from the same tag tracker, so the calib and pose terms are correlated. FM-4 "
        "could collect at least 12 alignments per eye.")
    f5 = r["fm5"]
    sf = f5["short_flash_pulse_ms"]
    out.append(
        f"FM-5 harness recovers the {f5['fixture']['latency_ms']:g} ms fixture median within "
        f"{abs(f5['median_error_ms']):.2f} ms (and within "
        f"{max(abs(v['median_ms'] - v['true_median_ms']) for v in sf.values()):.2f} ms with one- and half-frame "
        f"flashes); at that median the design's arithmetic gives "
        f"{f5['r_dsp7_at_median']['constant_rate']['registration_deg']:.3f} deg (constant-rate) and "
        f"{f5['r_dsp7_at_median']['constant_accel']['registration_deg']:.3f} deg (constant-acceleration); design.md "
        "section 6 lists 0.31 and 0.277 deg for 30 ms. It measures latency only, not the prediction residual.")
    return out


def run(out_dir: Path, quick: bool = False) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    n, plate_n, trials = (24, 8, 30) if quick else (200, 200, 200)
    r = {"DRYRUN": True, "generated": _dt.date.today().isoformat(), "quick": quick, "seed": SEED,
         "note": "synthetic data; not a measurement; changes no design value",
         "budget": BUDGET, "tags": run_tags(n, plate_n), "spaam": run_spaam(trials), "sbs": run_sbs(),
         "fm5": run_fm5(out_dir)}
    r["findings"] = findings(r)
    write_dryrun_json(out_dir / "dryrun_results.json", r)
    write_dryrun(out_dir / "dryrun_report.md", render_report(r))
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    r = run(Path(a.out), a.quick)
    for line in r["findings"]:
        print("-", line)


if __name__ == "__main__":
    main()
