"""hifi_tags: AprilTag 36h11 pose on synthetic renders (acceptance 2). No hardware; skips without cv2.aruco."""

import sys
from pathlib import Path

import numpy as np
import pytest

REG = Path(__file__).resolve().parents[1]
if str(REG) not in sys.path:
    sys.path.insert(0, str(REG))

cv2 = pytest.importorskip("cv2")
if not (hasattr(cv2, "aruco") and hasattr(cv2.aruco, "DICT_APRILTAG_36h11") and hasattr(cv2.aruco, "ArucoDetector")):
    pytest.skip("OpenCV without cv2.aruco AprilTag 36h11", allow_module_level=True)

import hifi_common as C  # noqa: E402
import hifi_tags as T  # noqa: E402


def test_camera_defaults_are_the_oak_d_sr_record():
    yaml = pytest.importorskip("yaml")
    path = C.ARGLASSES / "data" / "sensing-compute-power.yaml"
    if not path.exists():
        pytest.skip("data file not present")
    rec = next(r for r in yaml.safe_load(path.read_text()) if r.get("id") == "luxonis-oak-d-sr")["specs"]
    cam = T.CameraConfig()
    assert (cam.width, cam.height) == (rec["res_h_px"]["v"], rec["res_v_px"]["v"])
    assert (cam.hfov_deg, cam.vfov_deg) == (rec["camera_hfov_deg"]["v"], rec["camera_vfov_deg"]["v"])
    assert cam.px_per_deg_mean() == pytest.approx(16.0)
    assert cam.px_per_deg_centre() == pytest.approx(13.31, abs=0.01)
    assert cam.K[1, 1] == pytest.approx(cam.K[0, 0])                   # square pixels (ASSUMED)
    nonsq = T.CameraConfig(square_pixels=False).K
    assert nonsq[1, 1] == pytest.approx(768.4, abs=0.1) and nonsq[0, 0] == pytest.approx(cam.K[0, 0])
    assert C.implied_vfov_deg(cam.K, cam.height) == pytest.approx(55.35, abs=0.01)


def test_tag_size_is_the_fm3_tag():
    assert T.TAG_SIZE_M == 0.05 and T.TAG_DIST_M == 0.40


def test_pose_from_exact_corners_is_exact():
    cam = T.CameraConfig()
    est = T.TagPoseEstimator(cam)
    rng = np.random.default_rng(1)
    for _ in range(5):
        R, t = T.sample_pose(rng)
        corners = T.project(cam.K, R, t, T.tag_object_points())
        p = est.pose_from_corners(0, corners)
        assert C.rot_angle_deg(p.R, R) < 1e-5
        assert np.linalg.norm(p.t - t) < 1e-8
        assert p.reproj_rms_px < 1e-6


def test_render_and_detect_corner_convention():
    cam = T.CameraConfig()
    rng = np.random.default_rng(2)
    R, t = T.sample_pose(rng, max_tilt_deg=25)
    img, drawn, ideal = T.render_tags(cam, [(5, R, t)], T.RenderConfig(noise_dn=0.0), rng)
    assert img.shape == (cam.height, cam.width) and img.dtype == np.uint8
    dets = T.TagPoseEstimator(cam).detect(img)
    assert 5 in dets
    assert np.abs(dets[5] - ideal[5]).max() < 0.05          # edge refinement on a clean render


def test_registration_error_zero_for_true_pose():
    rng = np.random.default_rng(3)
    R, t = T.sample_pose(rng)
    e = T.registration_errors_deg(R, t, R, t, T.lever_points(0.05))
    assert e.shape == (8,) and np.all(e < 1e-9)


def test_noise_free_rotation_error_below_0p05_deg():
    r = T.monte_carlo_single(n=200, seed=7, corner_noise_px=0.0, rcfg=T.RenderConfig(noise_dn=0.0))
    assert r["detected"] == 200
    rot = r["rotation_err_deg"]
    assert rot["mean"] < 0.05 and rot["median"] < 0.05 and rot["p95"] < 0.05
    assert rot["max"] < 0.05 and r["rotation_err_n_above_0p05_deg"] == 0      # every render, near frontal included
    for k in ("0-10", "10-20", "20-30"):
        assert r["rotation_err_deg_by_tilt"][k]["p95"] < 0.05
    assert r["detector_corner_err_px"]["mean"] < 0.01


def test_lm_refinement_removes_near_frontal_ippe_error():
    kw = dict(n=60, seed=7, corner_noise_px=0.0, rcfg=T.RenderConfig(noise_dn=0.0))
    lm = T.monte_carlo_single(**kw)
    ippe = T.monte_carlo_single(refine_lm=False, **kw)
    assert lm["rotation_err_deg"]["max"] < ippe["rotation_err_deg"]["max"]
    assert lm["rotation_err_n_above_0p05_deg"] <= ippe["rotation_err_n_above_0p05_deg"]


def test_one_px_noise_reported_mean_and_p95_over_200_renders():
    r = T.monte_carlo_single(n=200, seed=7, corner_noise_px=1.0)
    assert r["n_renders"] >= 200 and r["seed"] == 7
    assert r["detected"] >= 190
    for key in ("rotation_err_deg", "position_err_mm", "budget_style_deg_atan_pos_over_400mm"):
        s = r[key]
        assert s["mean"] is not None and s["p95"] is not None and s["p95"] >= s["median"] > 0
    g = r["registration_deg_by_lever_mm"]
    assert set(g) == {"0", "50", "100"}
    assert g["0"]["mean"] < g["100"]["mean"]                 # lever arm amplifies the rotation error
    gn = r["registration_deg_by_normal_lever_mm"]
    assert set(gn) == {"50", "100"}
    assert gn["50"]["mean"] > g["50"]["mean"]                # off the tag plane, tilt error crosses the line of sight
    lat, tot = r["budget_style_deg_atan_lateral_over_400mm"], r["budget_style_deg_atan_pos_over_400mm"]
    assert 0 < lat["mean"] < tot["mean"]
    again = T.monte_carlo_single(n=20, seed=7, corner_noise_px=1.0)
    first = T.monte_carlo_single(n=20, seed=7, corner_noise_px=1.0)
    assert again["rotation_err_deg"]["mean"] == pytest.approx(first["rotation_err_deg"]["mean"])   # fixed seed


def test_plate_bundle_reduces_lever_arm_error():
    single = T.monte_carlo_single(n=30, seed=11, corner_noise_px=1.0)
    plate = T.monte_carlo_plate(n=30, seed=11, corner_noise_px=1.0)
    assert plate["detected"] >= 28 and plate["mean_tags_used"] > 3.5
    assert plate["registration_deg_by_lever_mm"]["100"]["mean"] < single["registration_deg_by_lever_mm"]["100"]["mean"]


def _distort(img, K, dist):
    """Apply lens distortion to an ideal (pinhole) image: each distorted pixel samples the undistorted image."""
    h, w = img.shape
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    pts = np.stack([xs.ravel(), ys.ravel()], axis=1).reshape(-1, 1, 2)
    und = cv2.undistortPoints(pts, K, np.asarray(dist, float), P=K).reshape(h, w, 2)
    return cv2.remap(img, und[..., 0], und[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


@pytest.mark.parametrize("k1", [0.0, -0.05])
def test_calibration_dist_array_is_accepted(k1):
    """cv2.calibrateCamera returns dist as a (1, 5) array; detect() must take it (zeros and a small k1)."""
    cam0 = T.CameraConfig()
    rng = np.random.default_rng(6)
    R, t = T.sample_pose(rng, max_tilt_deg=20)
    img, _, ideal = T.render_tags(cam0, [(3, R, t)], T.RenderConfig(noise_dn=0.0), rng)
    dist = np.array([[k1, 0.0, 0.0, 0.0, 0.0]])
    if k1:
        img = _distort(img, cam0.K, dist)
    est = T.TagPoseEstimator(T.CameraConfig(dist=dist))
    dets = est.detect(img)
    assert 3 in dets
    assert np.abs(dets[3] - ideal[3]).max() < (0.05 if k1 == 0 else 0.25)
