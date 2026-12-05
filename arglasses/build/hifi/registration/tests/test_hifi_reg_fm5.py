"""hifi_fm5: motion-to-photon from IMU events and photodiode onsets (acceptance 5). Numpy only."""

import sys
from pathlib import Path

import numpy as np
import pytest

REG = Path(__file__).resolve().parents[1]
if str(REG) not in sys.path:
    sys.path.insert(0, str(REG))

import hifi_common as C  # noqa: E402
import hifi_fm5 as F  # noqa: E402


def test_synthetic_30_ms_recovered_within_1_ms(tmp_path):
    imu, pd, true_ms = F.synthetic_fixture(seed=7)
    path = F.write_events_csv(tmp_path / "fm5.csv", imu, pd)
    assert path.read_text().startswith("DRYRUN\n")
    r = F.analyse_csv(path)
    assert abs(r["latency_ms"]["median"] - 30.0) < 1.0
    assert abs(r["latency_ms"]["median"] - float(np.median(true_ms))) < 1.0
    assert r["latency_ms"]["p95"] >= r["latency_ms"]["median"]
    assert r["n_matched"] >= 0.95 * r["n_imu"]
    assert r["unmatched_imu"] > 0 and r["spurious_pd"] > 0          # the fixture drops and adds flashes


def test_csv_roundtrip_and_real_files_without_dryrun(tmp_path):
    imu, pd = np.array([1.0, 2.0]), np.array([1.03, 2.031])
    text = F.events_csv_text(imu, pd, dryrun=False)
    a, b = F.read_events_csv(text)
    assert np.allclose(a, imu) and np.allclose(b, pd)
    with pytest.raises(ValueError):
        F.read_events_csv("kind,t_s\nfoo,1.0\n")


def test_detect_onsets_interpolates():
    t = np.arange(0, 1, 1e-3)
    v = (t >= 0.3005).astype(float)
    on = F.detect_onsets(t, v)
    assert on.size == 1 and on[0] == pytest.approx(0.3005, abs=1e-3)


def test_matching_counts_dropped_and_spurious():
    imu = np.array([1.0, 2.0, 3.0, 4.0])
    pd = np.array([1.030, 2.031, 2.5, 4.029])                  # 3.0 dropped, 2.5 spurious
    lat, unmatched, spurious = F.match_latencies(imu, pd)
    assert np.allclose(lat * 1000, [30, 31, 29]) and unmatched == 1 and spurious == 1


def test_r_dsp7_arithmetic_matches_design_section_6():
    # design.md section 6 restated with its own inputs (pose 0.20, calib 0.16): 0.31 / 0.277 deg at 30 ms, 0.504 at 46.7
    at30 = F.r_dsp7_at(30.0, pose_deg=0.20, calib_deg=0.16)
    assert at30["constant_rate"]["registration_deg"] == pytest.approx(0.31, abs=0.005)
    assert at30["constant_accel"]["registration_deg"] == pytest.approx(0.277, abs=0.002)
    at_design = F.r_dsp7_at(46.7, pose_deg=0.20, calib_deg=0.16)
    assert at_design["constant_rate"]["registration_deg"] == pytest.approx(0.504, abs=0.005)


def test_budget_is_read_from_params_at_run_time():
    b = C.load_budget()
    if C.PARAMS_PATH.exists():
        assert "params.yaml tracking.pose_err_deg" in b["source"]
    assert b["total_deg"] == pytest.approx(C.registration_rss_deg(
        b["pose_err_deg"], b["calib_err_deg"], b["motion_to_photon_ms"], b["prediction_residual"], b["head_rate_dps"]))
    fb = C.load_budget(params_path="/nonexistent/params.yaml", req_path="/nonexistent/req.yaml")
    assert fb["n_read"] == 0 and fb["pose_err_deg"] == C.BUDGET_DEFAULTS["pose_err_deg"]
    assert fb["total_deg"] == pytest.approx(0.504, abs=0.001)


@pytest.mark.parametrize("pulse_ms", [16.7, 8.3])
def test_low_duty_flashes_still_recover_30_ms(pulse_ms):
    """A one-frame (16.7 ms) or half-frame flash every 0.3-0.7 s is a 2-5 % duty cycle."""
    imu, t, v, true_ms = F.synthetic_trace(seed=7, pulse_ms=pulse_ms)
    r = F.analyse(imu, F.detect_onsets(t, v))
    assert abs(r["latency_ms"]["median"] - 30.0) < 1.0
    assert r["n_matched"] >= 0.95 * r["n_imu"]


def test_flat_trace_raises():
    t = np.arange(0, 2, 1e-4)
    v = np.random.default_rng(0).normal(0.0, 0.01, t.size)
    with pytest.raises(ValueError):
        F.detect_onsets(t, v)


def test_onset_before_min_latency_is_spurious():
    imu = np.array([1.0, 2.0, 3.0])
    pd = np.array([1.005, 1.030, 2.030, 3.030])                # 1.005: a glint 5 ms after the event
    lat, unmatched, spurious = F.match_latencies(imu, pd)
    assert np.allclose(lat * 1000, [30, 30, 30]) and unmatched == 0 and spurious == 1
    # documented limitation: an onset between the floor and the real flash is taken as the response
    lat2, _, _ = F.match_latencies(imu, np.array([1.015, 1.030, 2.030, 3.030]))
    assert lat2[0] * 1000 == pytest.approx(15.0)


def test_fixture_has_in_window_spurious_flashes_and_still_recovers(tmp_path):
    imu, pd, _ = F.synthetic_fixture(seed=7)
    early = [p for p in pd if np.any((p - imu > 0) & (p - imu < F.MIN_LATENCY_S))]
    assert len(early) >= 1
    r = F.analyse(imu, pd)
    assert abs(r["latency_ms"]["median"] - 30.0) < 1.0 and r["latency_ms"]["min"] > 20.0


def test_main_marks_dryrun_input_as_dryrun(tmp_path, capsys):
    imu, pd, _ = F.synthetic_fixture(seed=7)
    path = F.write_events_csv(tmp_path / "fm5.csv", imu, pd)
    F.main([str(path)])
    out = capsys.readouterr().out
    assert out.startswith("DRYRUN\n") and '"DRYRUN": true' in out
    real = tmp_path / "real.csv"
    real.write_text(F.events_csv_text(np.array([1.0, 2.0]), np.array([1.03, 2.031]), dryrun=False))
    F.main([str(real)])
    assert not capsys.readouterr().out.startswith("DRYRUN")
