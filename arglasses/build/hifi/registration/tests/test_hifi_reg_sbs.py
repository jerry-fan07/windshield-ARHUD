"""hifi_sbs_render: 3840 x 1200 side-by-side frame and disparity at 0.45 m (acceptance 4). Numpy only."""

import sys
from pathlib import Path

import numpy as np
import pytest

REG = Path(__file__).resolve().parents[1]
if str(REG) not in sys.path:
    sys.path.insert(0, str(REG))

import hifi_common as C  # noqa: E402
import hifi_sbs_render as R  # noqa: E402

DEFAULTS = {**C.DISPLAY_DEFAULTS, "source": "test defaults"}


def test_frame_is_3840_by_1200_for_two_1920_by_1200_eyes():
    cfg = R.config_from_params(display=DEFAULTS)
    frame = R.render_sbs(cfg, [(0.0, 0.0, 0.45)])
    assert frame.shape == (1200, 3840) and frame.dtype == np.uint8
    assert frame[:, :1920].max() > 200 and frame[:, 1920:].max() > 200


@pytest.mark.parametrize("ipd", [C.IPD_ENGINE_M, C.IPD_ASSUMED_M])
@pytest.mark.parametrize("display", [DEFAULTS, None])          # None: designs/hifi/params.yaml as it is now
def test_disparity_at_0p45_m_matches_analytic_within_0p5_px(ipd, display):
    cfg = R.config_from_params(ipd, display)
    r = R.disparity_check(cfg, 0.45)
    assert abs(r["disparity_error_px"]) < 0.5
    assert r["disparity_analytic_px"] == pytest.approx(cfg.K[0, 0] * ipd / 0.45)


def test_off_axis_marker_and_design_a6_offset():
    cfg = R.config_from_params(C.IPD_ENGINE_M, DEFAULTS)
    r = R.disparity_check(cfg, 0.45, x_m=0.05, y_m=-0.03)
    assert abs(r["disparity_error_px"]) < 0.5
    assert R.disparity_check(cfg, 0.45)["per_eye_offset_deg"] == pytest.approx(4.07, abs=0.005)   # design.md a6


def test_world_locked_under_head_yaw():
    cfg = R.config_from_params(C.IPD_ENGINE_M, DEFAULTS)
    r = R.world_locked_check(cfg, 5.0)
    assert max(r["error_px"].values()) < 0.05
    assert r["shift_px"]["L"] < -100 and r["shift_px"]["R"] < -100    # head turns right, marker moves left


def test_marker_behind_eye_not_drawn():
    cfg = R.config_from_params(display=DEFAULTS)
    assert R.render_sbs(cfg, [(0.0, 0.0, -0.45)]).max() == 0


def test_square_pixel_display_and_implied_vfov():
    cfg = R.config_from_params(C.IPD_ENGINE_M, DEFAULTS)
    assert cfg.K[1, 1] == pytest.approx(cfg.K[0, 0]) == pytest.approx(2547.3, abs=0.1)
    r = R.disparity_check(cfg, 0.45)
    assert r["fov_v_implied_deg"] == pytest.approx(26.5, abs=0.05)       # square pixels at 41.3 deg H
    assert r["fov_v_nonsquare_fy_px"] == pytest.approx(2619.7, abs=0.1)  # params' 25.8 deg would give this fy
