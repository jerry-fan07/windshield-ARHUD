"""Side-by-side stereo render for the HiFi rev 1.1 binocular display (design.md a6, build step 6), numpy only.

One 3840 x 1200 frame carries two 1920 x 1200 eye images: left eye in columns 0-1919, right eye in 1920-3839, the
custom HDMI mode the driver board must accept (purchase condition, design.md build step 1). Each eye has its own
pinhole projection from the per-eye display FOV in designs/hifi/params.yaml (fov_h_deg x fov_v_deg, tangent space)
and its own position, IPD/2 either side of the head origin; the engines are ASSUMED parallel (design.md a6 analyses
parallel and toed-in engines and fixes neither; the frame CAD, critique #15, sets it), so the per-eye image axes are
parallel too. Pixels are square (one pixel pitch, 7.65 um, data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna
.pixel_pitch_um): f comes from fov_h_deg, and the VFOV this implies (26.5 deg at 41.3 deg H) is reported next to
params.yaml's fov_v_deg (25.8), which is not a square-pixel pair. A world-locked marker is a world point projected through the head pose, so it stays
on the work as the head moves.

The disparity check renders a marker at 0.45 m (the design's work distance, design.md intro and a6) as a Gaussian
blob, measures each eye's intensity centroid in the frame, and compares x_left - x_right with the analytic
fx x IPD / Z. Default IPD is the vendor-recommended 64 mm engine spacing, the centre of the +/-6 mm IPD slots
(hifi_common.IPD_ENGINE_M); ASSUMED 63 mm is the second case. Per-eye SPAAM projections (hifi_spaam.dlt_projection) can replace the nominal ones.

Synthetic only (DRYRUN). On the J4012, `--show` puts the frame full-screen on the HDMI output for FM-5's per-eye
check with a stereo camera pair; nothing is written to disk.

Usage:
  python3 hifi_sbs_render.py --z 0.45                 # disparity check (JSON to stdout)
  python3 hifi_sbs_render.py --z 0.45 --show          # full-screen on the attached display (needs OpenCV + a GUI)
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass

import numpy as np

from hifi_common import IPD_ASSUMED_M, IPD_ENGINE_M, implied_vfov_deg, intrinsics_from_fov, load_display, rodrigues

MARKER_Z_M = 0.45            # design.md: the overlay sits at the 45 cm work distance; a6 uses 0.45 m


@dataclass
class SbsConfig:
    eye_w: int = 1920
    eye_h: int = 1200
    fov_h_deg: float = 41.3
    fov_v_deg: float = 25.8
    ipd_m: float = IPD_ENGINE_M
    blob_sigma_px: float = 3.0
    display_source: str = "defaults"
    square_pixels: bool = True

    @property
    def K(self) -> np.ndarray:
        return intrinsics_from_fov(self.eye_w, self.eye_h, self.fov_h_deg, self.fov_v_deg, self.square_pixels)

    @property
    def frame_shape(self) -> tuple[int, int]:
        return self.eye_h, 2 * self.eye_w


def config_from_params(ipd_m: float = IPD_ENGINE_M, display: dict | None = None, **kw) -> SbsConfig:
    d = display or load_display()
    return SbsConfig(eye_w=d["res_h_px"], eye_h=d["res_v_px"], fov_h_deg=d["fov_h_deg"], fov_v_deg=d["fov_v_deg"],
                     ipd_m=ipd_m, display_source=d["source"], **kw)


def eye_offsets(cfg: SbsConfig) -> dict:
    """Eye centres in the head frame (x right, y down, z forward), origin midway between the eyes."""
    return {"L": np.array([-cfg.ipd_m / 2, 0.0, 0.0]), "R": np.array([cfg.ipd_m / 2, 0.0, 0.0])}


def eye_projections(cfg: SbsConfig, R_hw: np.ndarray | None = None, t_hw: np.ndarray | None = None) -> dict:
    """3x4 per-eye projections world -> eye pixels for a head pose X_head = R_hw X_world + t_hw."""
    R_hw = np.eye(3) if R_hw is None else np.asarray(R_hw, float)
    t_hw = np.zeros(3) if t_hw is None else np.asarray(t_hw, float)
    K = cfg.K
    return {e: K @ np.column_stack([R_hw, t_hw - c]) for e, c in eye_offsets(cfg).items()}


def project(P: np.ndarray, X) -> np.ndarray:
    Xh = np.append(np.asarray(X, float).reshape(3), 1.0)
    x = P @ Xh
    return x[:2] / x[2]


def analytic_disparity_px(cfg: SbsConfig, z_m: float) -> float:
    """Crossed disparity x_left - x_right of a point at depth z_m for parallel eyes: fx x IPD / Z."""
    return float(cfg.K[0, 0] * cfg.ipd_m / z_m)


def render_sbs(cfg: SbsConfig, markers, P_eyes: dict | None = None, crosshair: bool = False) -> np.ndarray:
    """Render world points `markers` (iterable of 3-vectors) as Gaussian blobs into one side-by-side frame (uint8,
    eye_h x 2 eye_w). P_eyes defaults to eye_projections(cfg) (head at the world origin)."""
    P_eyes = P_eyes or eye_projections(cfg)
    H, W = cfg.eye_h, cfg.eye_w
    frame = np.zeros((H, 2 * W), np.float32)
    s = cfg.blob_sigma_px
    r = int(math.ceil(4 * s))
    for k, eye in enumerate(("L", "R")):
        for X in markers:
            Xh = P_eyes[eye] @ np.append(np.asarray(X, float), 1.0)
            if Xh[2] <= 0:
                continue                             # behind the eye
            u, v = Xh[:2] / Xh[2]
            iu, iv = int(round(u)), int(round(v))
            if not (-r <= iu < W + r and -r <= iv < H + r):
                continue
            x0, x1 = max(iu - r, 0), min(iu + r + 1, W)
            y0, y1 = max(iv - r, 0), min(iv + r + 1, H)
            if x1 <= x0 or y1 <= y0:
                continue
            gx = np.exp(-0.5 * ((np.arange(x0, x1) - u) / s) ** 2)
            gy = np.exp(-0.5 * ((np.arange(y0, y1) - v) / s) ** 2)
            frame[y0:y1, k * W + x0:k * W + x1] += 255.0 * np.outer(gy, gx)
            if crosshair:                            # display aid only; not used by the measurement
                frame[iv, k * W + max(iu - 6 * r, 0):k * W + min(iu + 6 * r, W)] = 255.0
                frame[max(iv - 6 * r, 0):min(iv + 6 * r, H), k * W + iu] = 255.0
    return np.clip(np.round(frame), 0, 255).astype(np.uint8)


def measure_centroids(frame: np.ndarray, cfg: SbsConfig, floor: float = 8.0) -> dict:
    """Intensity-weighted centroid of each eye half (one marker per half), in that eye's pixel coordinates."""
    W = cfg.eye_w
    out = {}
    for k, eye in enumerate(("L", "R")):
        half = frame[:, k * W:(k + 1) * W].astype(np.float64)
        w = np.where(half > floor, half - floor, 0.0)
        tot = w.sum()
        if tot <= 0:
            out[eye] = None
            continue
        ys, xs = np.indices(half.shape)
        out[eye] = np.array([(w * xs).sum() / tot, (w * ys).sum() / tot])
    return out


def disparity_check(cfg: SbsConfig | None = None, z_m: float = MARKER_Z_M, x_m: float = 0.0, y_m: float = 0.0) -> dict:
    """Render a world-locked marker at (x_m, y_m, z_m) and compare the measured disparity with fx x IPD / Z."""
    cfg = cfg or config_from_params()
    frame = render_sbs(cfg, [(x_m, y_m, z_m)])
    c = measure_centroids(frame, cfg)
    measured = float(c["L"][0] - c["R"][0])
    analytic = analytic_disparity_px(cfg, z_m)
    P = eye_projections(cfg)
    return {
        "frame_shape": list(frame.shape), "ipd_m": cfg.ipd_m, "z_m": z_m, "fx_px": float(cfg.K[0, 0]),
        "fy_px": float(cfg.K[1, 1]), "square_pixels": cfg.square_pixels,
        "fov_h_deg": cfg.fov_h_deg, "fov_v_deg": cfg.fov_v_deg, "display_source": cfg.display_source,
        "fov_v_implied_deg": implied_vfov_deg(cfg.K, cfg.eye_h),
        "fov_v_nonsquare_fy_px": float(intrinsics_from_fov(cfg.eye_w, cfg.eye_h, cfg.fov_h_deg, cfg.fov_v_deg)[1, 1]),
        "centroid_L_px": c["L"].tolist(), "centroid_R_px": c["R"].tolist(),
        "projected_L_px": project(P["L"], (x_m, y_m, z_m)).tolist(),
        "projected_R_px": project(P["R"], (x_m, y_m, z_m)).tolist(),
        "disparity_measured_px": measured, "disparity_analytic_px": analytic,
        "disparity_error_px": measured - analytic,
        "per_eye_offset_deg": math.degrees(math.atan(cfg.ipd_m / 2 / z_m)),
        "disparity_px_per_mm_ipd": float(cfg.K[0, 0] * 0.001 / z_m),
    }


def world_locked_check(cfg: SbsConfig | None = None, yaw_deg: float = 5.0, z_m: float = MARKER_Z_M) -> dict:
    """Turn the head by yaw_deg about its vertical axis: the world-locked marker must land where the per-eye
    projection of the new head pose puts it (measured centroid vs projection, each eye)."""
    cfg = cfg or config_from_params()
    R_hw = rodrigues([0.0, math.radians(yaw_deg), 0.0]).T     # head turns right by yaw: world turns left in head frame
    P = eye_projections(cfg, R_hw)
    X = (0.0, 0.0, z_m)
    c = measure_centroids(render_sbs(cfg, [X], P), cfg)
    c0 = measure_centroids(render_sbs(cfg, [X]), cfg)
    return {"yaw_deg": yaw_deg,
            "error_px": {e: float(np.linalg.norm(c[e] - project(P[e], X))) for e in ("L", "R")},
            "shift_px": {e: float(c[e][0] - c0[e][0]) for e in ("L", "R")}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--z", type=float, default=MARKER_Z_M)
    ap.add_argument("--ipd", type=float, default=IPD_ENGINE_M)
    ap.add_argument("--show", action="store_true", help="show full-screen (OpenCV HighGUI); writes no file")
    a = ap.parse_args(argv)
    cfg = config_from_params(a.ipd)
    res = {"DRYRUN": True, "check": disparity_check(cfg, a.z), "assumed_63mm": disparity_check(
        config_from_params(IPD_ASSUMED_M), a.z)}
    print(json.dumps(res, indent=1))
    if a.show:
        import cv2
        frame = render_sbs(cfg, [(0.0, 0.0, a.z)], crosshair=True)
        cv2.namedWindow("hifi_sbs", cv2.WINDOW_NORMAL)
        cv2.setWindowProperty("hifi_sbs", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.imshow("hifi_sbs", frame)
        cv2.waitKey(0)


if __name__ == "__main__":
    main()
