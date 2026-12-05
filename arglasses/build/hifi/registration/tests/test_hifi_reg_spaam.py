"""hifi_spaam: SPAAM by DLT with Hartley normalisation (acceptance 3). Numpy only."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

REG = Path(__file__).resolve().parents[1]
if str(REG) not in sys.path:
    sys.path.insert(0, str(REG))

import hifi_common as C  # noqa: E402
import hifi_spaam as S  # noqa: E402

DISPLAY = {**C.DISPLAY_DEFAULTS, "source": "test defaults"}


def test_hartley_normalisation():
    rng = np.random.default_rng(0)
    x = rng.uniform(0, 1920, (10, 2))
    X = rng.uniform(-0.2, 0.6, (10, 3))
    T2, xn = S.hartley_2d(x)
    U3, Xn = S.hartley_3d(X)
    assert np.allclose(xn.mean(0), 0) and np.sqrt((xn ** 2).sum(1)).mean() == pytest.approx(math.sqrt(2))
    assert np.allclose(Xn.mean(0), 0) and np.sqrt((Xn ** 2).sum(1)).mean() == pytest.approx(math.sqrt(3))
    assert np.allclose((T2 @ np.c_[x, np.ones(10)].T).T[:, :2], xn)


@pytest.mark.parametrize("n", [6, 7, 9, 12])
def test_noise_free_recovery_below_0p05_deg(n):
    rng = np.random.default_rng(n)
    X, x_obs, x_true, P_true, K = S.synthetic_pairs(n, 0.0, rng, "R", DISPLAY)
    P = S.dlt_projection(X, x_obs)
    assert S.reprojection_angles_deg(P, X, x_obs, K).max() < 0.05
    assert S.heldout_angles_deg(P, P_true, K, "R", DISPLAY).max() < 0.05
    sgn = np.sign(np.sum(P * P_true))
    assert np.allclose(P * sgn, P_true / np.linalg.norm(P_true), atol=1e-8)


def test_left_eye_and_decomposition():
    rng = np.random.default_rng(4)
    X, x_obs, _, P_true, K = S.synthetic_pairs(8, 0.0, rng, "L", DISPLAY)
    P = S.dlt_projection(X, x_obs)
    Kd, Rd, td = S.decompose(P)
    assert np.allclose(Kd, K, rtol=1e-6, atol=1e-6)
    assert np.allclose(-Rd.T @ td, C.EYES_IN_CAMERA_M["L"], atol=1e-9)     # recovered eye centre


def test_one_px_noise_reported():
    r = S.monte_carlo(n_pairs=6, noise_px=1.0, trials=200, seed=7, display=DISPLAY)
    h = r["heldout_err_deg_at_0p40m"]
    assert h["n"] == 200 and 0 < h["median"] <= h["p95"]
    r12 = S.monte_carlo(n_pairs=12, noise_px=1.0, trials=200, seed=7, display=DISPLAY)
    assert r12["heldout_err_deg_at_0p40m"]["mean"] < h["mean"]          # more alignments, less error


def test_too_few_pairs_rejected():
    rng = np.random.default_rng(5)
    X, x, _, _, _ = S.synthetic_pairs(5, 0.0, rng, "R", DISPLAY)
    with pytest.raises(ValueError):
        S.dlt_projection(X, x)


def test_reprojection_angle_units():
    K = S.display_K(DISPLAY)
    c = np.array([[K[0, 2], K[1, 2]]])
    one_deg = c + [[K[0, 0] * math.tan(math.radians(1.0)), 0.0]]
    assert S.ray_angle_deg(K, c, one_deg)[0] == pytest.approx(1.0, abs=1e-9)
