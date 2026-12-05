"""SPAAM by DLT for the HiFi rev 1.1 optical see-through calibration (FM-4 software), numpy only.

SPAAM (single point active alignment): the user aligns an on-screen crosshair at a known display pixel with a
tracked 3D point (the stylus tip, in the OAK-D SR tracker frame), n >= 6 times per eye. The direct linear transform
fits the 3 x 4 projection P (tracker frame -> display pixels) to those pairs: 2 equations per pair, 11 degrees of
freedom. Hartley normalisation (2D: centroid 0, mean distance sqrt 2; 3D: centroid 0, mean distance sqrt 3) keeps
the system well conditioned.

The reprojection angle converts a pixel residual to degrees at the eye through the display intrinsics derived from
designs/hifi/params.yaml (per-eye 1920 x 1200, fov_h_deg x fov_v_deg). The held-out error compares the fitted P
with the true P on a grid of test points at 0.40 m that were not used in the fit, which is the overlay error the
budget's calib_err_deg (0.16 deg) stands for.

Synthetic data only (DRYRUN): the eye-to-tracker geometry is ASSUMED in hifi_common.py, and "1 px noise" is a
Gaussian on each clicked screen point (per axis), standing in for alignment error. noise_mm adds a Gaussian (per
axis, ASSUMED level) to each 3D stylus point: in a real SPAAM that point comes from the same tag tracker whose pose
error is under review, so the pose and calib terms of the budget are correlated, not independent. FM-4 measures the
real error.

Usage:
  python3 hifi_spaam.py --pairs 6 9 12 20 --noise 0 1 --trials 200 --seed 7     # Monte Carlo summary (JSON)
"""

from __future__ import annotations

import argparse
import json
import math

import numpy as np

from hifi_common import EYES_IN_CAMERA_M, angle_between_deg, intrinsics_from_fov, load_display, rodrigues, summary

MIN_PAIRS = 6
# ASSUMED: the brow camera looks 10 deg below the display axis (replace with the frame CAD, critique #15).
TRACKER_PITCH_DOWN_DEG = 10.0
# ASSUMED: SPAAM alignments are made at 0.30-0.60 m from the eye (the bench work volume; FM-4 records the real ones).
ALIGN_DEPTH_M = (0.30, 0.60)
TEST_DEPTH_M = 0.40          # design.md section 6: the budget is stated for a point at 0.40 m


# ----------------------------------------------------------------------------------------------- normalisation
def hartley_2d(x: np.ndarray):
    """Similarity T (3x3) moving the points' centroid to 0 and their mean distance to sqrt 2."""
    x = np.asarray(x, float)
    c = x.mean(axis=0)
    d = np.sqrt(((x - c) ** 2).sum(axis=1)).mean()
    s = math.sqrt(2.0) / d if d > 0 else 1.0
    T = np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1.0]])
    return T, (x - c) * s


def hartley_3d(X: np.ndarray):
    """Similarity U (4x4) moving the points' centroid to 0 and their mean distance to sqrt 3."""
    X = np.asarray(X, float)
    c = X.mean(axis=0)
    d = np.sqrt(((X - c) ** 2).sum(axis=1)).mean()
    s = math.sqrt(3.0) / d if d > 0 else 1.0
    U = np.eye(4)
    U[:3, :3] *= s
    U[:3, 3] = -s * c
    return U, (X - c) * s


# ------------------------------------------------------------------------------------------------------- DLT
def dlt_projection(X: np.ndarray, x: np.ndarray, normalise: bool = True) -> np.ndarray:
    """3x4 projection P with x ~ P [X; 1] from n >= 6 pairs (X: n x 3 world/tracker points, x: n x 2 pixels).

    P is scaled to unit Frobenius norm with the sign that puts the points in front of the eye."""
    X = np.asarray(X, float)
    x = np.asarray(x, float)
    if X.shape[0] != x.shape[0] or X.shape[0] < MIN_PAIRS:
        raise ValueError(f"need at least {MIN_PAIRS} (screen point, 3D point) pairs, got {X.shape[0]}")
    if normalise:
        T, xn = hartley_2d(x)
        U, Xn = hartley_3d(X)
    else:
        T, xn, U, Xn = np.eye(3), x, np.eye(4), X
    n = X.shape[0]
    Xh = np.hstack([Xn, np.ones((n, 1))])
    A = np.zeros((2 * n, 12))
    A[0::2, 4:8] = -Xh
    A[0::2, 8:12] = xn[:, 1:2] * Xh
    A[1::2, 0:4] = Xh
    A[1::2, 8:12] = -xn[:, 0:1] * Xh
    _, _, vt = np.linalg.svd(A)
    Pn = vt[-1].reshape(3, 4)
    P = np.linalg.inv(T) @ Pn @ U
    P /= np.linalg.norm(P)
    depth = (P @ np.hstack([X, np.ones((n, 1))]).T)[2]
    if np.median(depth) < 0:
        P = -P
    return P


def project(P: np.ndarray, X: np.ndarray) -> np.ndarray:
    X = np.atleast_2d(np.asarray(X, float))
    x = (P @ np.hstack([X, np.ones((X.shape[0], 1))]).T).T
    return x[:, :2] / x[:, 2:3]


def pixel_rays(K: np.ndarray, x: np.ndarray) -> np.ndarray:
    x = np.atleast_2d(np.asarray(x, float))
    return (np.linalg.inv(K) @ np.hstack([x, np.ones((x.shape[0], 1))]).T).T


def ray_angle_deg(K: np.ndarray, xa: np.ndarray, xb: np.ndarray) -> np.ndarray:
    """Angle at the eye between the rays through display pixels xa and xb."""
    return angle_between_deg(pixel_rays(K, xa), pixel_rays(K, xb))


def reprojection_angles_deg(P: np.ndarray, X: np.ndarray, x: np.ndarray, K: np.ndarray) -> np.ndarray:
    """Per-pair angle between the clicked screen point and the reprojection of its 3D point."""
    return ray_angle_deg(K, x, project(P, X))


def decompose(P: np.ndarray):
    """K (upper triangular, K[2,2] = 1, positive diagonal), R and t with P ~ K [R | t] (RQ by numpy QR)."""
    M = P[:, :3]
    flip = np.flipud(np.eye(3))
    q, r = np.linalg.qr((flip @ M).T)
    K = flip @ r.T @ flip
    R = flip @ q.T
    S = np.diag(np.sign(np.diag(K)))
    K, R = K @ S, S @ R
    scale = K[2, 2]
    K = K / scale
    t = np.linalg.solve(K, P[:, 3] / scale)
    if np.linalg.det(R) < 0:
        R, t = -R, -t
    return K, R, t


# ------------------------------------------------------------------------------------------- synthetic SPAAM
def display_K(display: dict | None = None, square_pixels: bool = True) -> np.ndarray:
    """Per-eye display K. Square pixels by default (one pixel pitch, 7.65 um, data/optics-components-diy.yaml
    #displaymodule-dmgtx0068wuna.pixel_pitch_um): f from fov_h_deg; see hifi_common.intrinsics_from_fov."""
    d = display or load_display()
    return intrinsics_from_fov(d["res_h_px"], d["res_v_px"], d["fov_h_deg"], d["fov_v_deg"], square_pixels)


def true_projection(eye: str = "R", display: dict | None = None,
                    pitch_down_deg: float = TRACKER_PITCH_DOWN_DEG) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Synthetic truth: P = K [R | t] mapping tracker-frame points to this eye's display pixels.

    The eye sits at EYES_IN_CAMERA_M[eye] in the tracker frame; the tracker is pitched pitch_down_deg below the
    display axis, so tracker -> eye rotation is a rotation about x. Returns (P, K, R_eye_from_tracker)."""
    K = display_K(display)
    R = rodrigues([math.radians(-pitch_down_deg), 0.0, 0.0])
    c = EYES_IN_CAMERA_M[eye]
    t = -R @ c
    P = K @ np.column_stack([R, t])
    return P / np.linalg.norm(P), K, R


def _eye_points_to_tracker(K, x_px, depth_m, eye, pitch_down_deg):
    """3D tracker-frame points that the true P (true_projection) maps to x_px, at the given depths from the eye."""
    R = rodrigues([math.radians(-pitch_down_deg), 0.0, 0.0])
    c = EYES_IN_CAMERA_M[eye]
    rays = pixel_rays(K, x_px)
    Xe = rays / rays[:, 2:3] * np.asarray(depth_m, float).reshape(-1, 1)    # eye frame, z = depth
    return (R.T @ Xe.T).T + c


def synthetic_pairs(n: int, noise_px: float, rng: np.random.Generator, eye: str = "R", display: dict | None = None,
                    noise_mm: float = 0.0, margin: float = 0.1, pitch_down_deg: float = TRACKER_PITCH_DOWN_DEG):
    """n SPAAM alignments: crosshairs spread over the display (n-point jittered grid, 10% margin), 3D points at
    ALIGN_DEPTH_M in front of the eye. Returns (X_tracker n x 3, x_clicked n x 2, x_true n x 2, P_true, K)."""
    d = display or load_display()
    P_true, K, _ = true_projection(eye, d, pitch_down_deg)
    w, h = d["res_h_px"], d["res_v_px"]
    x_true = np.column_stack([rng.uniform(margin * w, (1 - margin) * w, n), rng.uniform(margin * h, (1 - margin) * h, n)])
    depth = rng.uniform(ALIGN_DEPTH_M[0], ALIGN_DEPTH_M[1], n)
    X = _eye_points_to_tracker(K, x_true, depth, eye, pitch_down_deg)
    if noise_mm > 0:
        X = X + rng.normal(0.0, noise_mm / 1000.0, X.shape)
    x_obs = x_true + (rng.normal(0.0, noise_px, x_true.shape) if noise_px > 0 else 0.0)
    return X, x_obs, x_true, P_true, K


def heldout_angles_deg(P_est: np.ndarray, P_true: np.ndarray, K: np.ndarray, eye: str = "R",
                       display: dict | None = None, depth_m: float = TEST_DEPTH_M, grid: int = 7,
                       pitch_down_deg: float = TRACKER_PITCH_DOWN_DEG) -> np.ndarray:
    """Overlay error at the eye on a grid x grid set of test points at depth_m spanning the display (10% margin)."""
    d = display or load_display()
    w, h = d["res_h_px"], d["res_v_px"]
    gx, gy = np.meshgrid(np.linspace(0.1 * w, 0.9 * w, grid), np.linspace(0.1 * h, 0.9 * h, grid))
    x_true = np.column_stack([gx.ravel(), gy.ravel()])
    X = _eye_points_to_tracker(K, x_true, np.full(len(x_true), depth_m), eye, pitch_down_deg)
    return ray_angle_deg(K, project(P_true, X), project(P_est, X))


def monte_carlo(n_pairs: int = 6, noise_px: float = 1.0, trials: int = 200, seed: int = 7, eye: str = "R",
                noise_mm: float = 0.0, normalise: bool = True, display: dict | None = None) -> dict:
    """Fit P from n_pairs synthetic alignments, `trials` times with a fixed seed; summarise the fit residual
    (reprojection angle on the alignment pairs) and the held-out overlay error at 0.40 m."""
    d = display or load_display()
    rng = np.random.default_rng(seed)
    fit, held = [], []
    for _ in range(trials):
        X, x_obs, _, P_true, K = synthetic_pairs(n_pairs, noise_px, rng, eye, d, noise_mm)
        P = dlt_projection(X, x_obs, normalise=normalise)
        fit.extend(reprojection_angles_deg(P, X, x_obs, K).tolist())
        held.append(float(np.mean(heldout_angles_deg(P, P_true, K, eye, d))))
    return {"n_pairs": n_pairs, "noise_px": noise_px, "noise_mm": noise_mm, "trials": trials, "seed": seed,
            "normalise": normalise, "eye": eye, "display_source": d["source"],
            "fit_reprojection_deg": summary(fit), "heldout_err_deg_at_0p40m": summary(held)}


def px_per_deg_centre(display: dict | None = None) -> float:
    K = display_K(display)
    return float(K[0, 0] * math.pi / 180.0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pairs", type=int, nargs="+", default=[6, 9, 12, 20])
    ap.add_argument("--noise", type=float, nargs="+", default=[0.0, 1.0])
    ap.add_argument("--trials", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    out = [monte_carlo(n, s, a.trials, a.seed) for n in a.pairs for s in a.noise]
    print(json.dumps({"DRYRUN": True, "results": out}, indent=1))


if __name__ == "__main__":
    main()
