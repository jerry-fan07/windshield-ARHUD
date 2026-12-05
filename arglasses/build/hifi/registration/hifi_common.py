"""Shared helpers for the HiFi rev 1.1 registration dry runs (backlog B-49, cycle-3 critique #12).

Everything in build/hifi/registration/ runs on synthetic data. A dry run is not a measurement (CYCLE.md, "Dry runs
are not measurements"): every file these tools write begins with the line DRYRUN, and nothing here may be cited as
a MEASURED src. The first measurements that replace the design's numbers are FM-3, FM-4 and FM-5 in
designs/hifi/design.md section 11.

Geometry conventions (OpenCV): x right, y down, z forward; pixel centres sit on integer coordinates, so a centred
principal point is (w - 1) / 2.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ARGLASSES = HERE.parents[2]          # build/hifi/registration -> arglasses
PARAMS_PATH = ARGLASSES / "designs" / "hifi" / "params.yaml"
DRYRUN = "DRYRUN"

# Display defaults. At run time load_display() reads the same keys from designs/hifi/params.yaml (display.res_h_px,
# res_v_px, fov_h_deg, fov_v_deg); these copies are used only when that file is absent (e.g. this folder copied
# alone to the J4012). Values as of designs/hifi/params.yaml rev 1.1: 1920 x 1200 per eye (DMGTX spec table),
# 41.3 x 25.8 deg (derived there: vendor H/V x 0.971 eye-side lens magnification, tangent space).
DISPLAY_DEFAULTS = {"res_h_px": 1920, "res_v_px": 1200, "fov_h_deg": 41.3, "fov_v_deg": 25.8}

# Engine spacing = IPD the render uses by default: data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna
# .ipd_recommended_mm = 64 ("Binocular configurations use two modules with recommended 64mm interpupillary
# distance"). designs/hifi/design.md a5 analyses the engines at the vendor's 64 mm; build step 2 gives the frame
# +/-6 mm IPD slots, so the engine spacing (and the render IPD) is set per user (FM-19); 64 mm is the slot centre.
IPD_ENGINE_M = 0.064
# The item brief's fallback constant, not sourced here: ASSUMED 63 mm (a population-mean adult IPD; replace with the
# user's measured IPD, FM-19). Used only as a second test case.
IPD_ASSUMED_M = 0.063

# Eye positions in the tracker (OAK-D SR) camera frame, metres. All three coordinates are ASSUMED until the HiFi
# frame CAD exists (critique #15, build/hifi/cad/). x = +/-32 mm ASSUMED: half the 64 mm engine spacing with the
# tracker camera on the midline between the eyes, which no source states (design.md rev 1.1 section 7 puts the
# OAK-D SR "at the brow" and gives the brow centre to the IMX519; rev 2 places the OV9282 pair freely).
EYE_X_HALF_SPACING_M = IPD_ENGINE_M / 2   # ASSUMED: camera on the midline (frame CAD)
EYE_Y_BELOW_CAMERA_M = 0.030      # ASSUMED: eye 30 mm below the camera axis (frame CAD)
EYE_Z_BEHIND_CAMERA_M = 0.020     # ASSUMED: eye 20 mm behind the camera front (frame CAD)
EYES_IN_CAMERA_M = {
    "L": np.array([-EYE_X_HALF_SPACING_M, EYE_Y_BELOW_CAMERA_M, -EYE_Z_BEHIND_CAMERA_M]),
    "R": np.array([+EYE_X_HALF_SPACING_M, EYE_Y_BELOW_CAMERA_M, -EYE_Z_BEHIND_CAMERA_M]),
}

# R-DSP-7 budget terms. load_budget() reads them at run time from designs/hifi/params.yaml (tracking.*, read-only)
# and requirements/requirements.yaml (reference.head_rate_dps; R-DSP-7 target.hifi), so a rerun after B-44 or a
# rev-2 params edit compares against the current design. These copies (params.yaml rev 1.1 values) are the fallback
# when those files cannot be read (e.g. this folder copied alone to the J4012); calc/metrics.py registration_err is
# rss(pose, calib, head_rate x MTP x residual).
BUDGET_DEFAULTS = {
    "pose_err_deg": 0.20,          # data/hifi-parts.yaml#topotag-apriltag-pose-benchmark.pose_err_deg_at_400mm
    "calib_err_deg": 0.16,         # data/hifi-parts.yaml#rcicp-ost-calibration-benchmark.calib_err_deg_spaam_stylus
    "motion_to_photon_ms": 46.7,   # derived in params.yaml tracking.motion_to_photon_ms
    "prediction_residual": 0.31,   # derived in params.yaml tracking.prediction_residual
    "head_rate_dps": 30.0,         # requirements/requirements.yaml reference.head_rate_dps (ASSUMED there)
    "target_deg": 0.3,             # requirements/requirements.yaml R-DSP-7 target.hifi
}
REQUIREMENTS_PATH = ARGLASSES / "requirements" / "requirements.yaml"


def _v(node):
    v = node.get("v") if isinstance(node, dict) else node
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def load_budget(params_path: str | Path | None = None, req_path: str | Path | None = None) -> dict:
    """R-DSP-7 budget terms from designs/hifi/params.yaml and requirements/requirements.yaml (read-only), each falling
    back to BUDGET_DEFAULTS; 'source' names what was read and 'total_deg' is the RSS of the terms read."""
    out = dict(BUDGET_DEFAULTS)
    read = []
    try:
        import yaml
        trk = (yaml.safe_load(Path(params_path or PARAMS_PATH).read_text()) or {}).get("tracking") or {}
        for k in ("pose_err_deg", "calib_err_deg", "motion_to_photon_ms", "prediction_residual"):
            v = _v(trk.get(k))
            if v is not None:
                out[k] = float(v)
                read.append(f"params.yaml tracking.{k}")
        req = yaml.safe_load(Path(req_path or REQUIREMENTS_PATH).read_text()) or {}
        v = _v((req.get("reference") or {}).get("head_rate_dps"))
        if v is not None:
            out["head_rate_dps"] = float(v)
            read.append("requirements.yaml reference.head_rate_dps")
        for r in req.get("requirements") or []:
            if isinstance(r, dict) and r.get("id") == "R-DSP-7":
                v = _v((r.get("target") or {}).get("hifi"))
                if v is not None:
                    out["target_deg"] = float(v)
                    read.append("requirements.yaml R-DSP-7 target.hifi")
    except (OSError, ImportError, AttributeError, ValueError, TypeError):
        pass
    out["total_deg"] = registration_rss_deg(out["pose_err_deg"], out["calib_err_deg"], out["motion_to_photon_ms"],
                                            out["prediction_residual"], out["head_rate_dps"])
    out["source"] = ("designs/hifi/params.yaml and requirements/requirements.yaml: " + ", ".join(read)) if read else \
        "build/hifi/registration/hifi_common.py BUDGET_DEFAULTS (params.yaml / requirements.yaml not read)"
    out["n_read"] = len(read)
    return out


# ----------------------------------------------------------------------------------------------- DRYRUN file I/O
def write_dryrun(path: str | Path, text: str) -> Path:
    """Write text to path with DRYRUN as the first line (added if missing)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.startswith(DRYRUN + "\n"):
        text = DRYRUN + "\n" + text
    path.write_text(text)
    return path


def read_dryrun(path: str | Path) -> str:
    """Return a file's text without its DRYRUN first line (files without it are returned whole)."""
    text = Path(path).read_text()
    if text.startswith(DRYRUN + "\n"):
        return text[len(DRYRUN) + 1:]
    return text


def write_dryrun_json(path: str | Path, obj) -> Path:
    return write_dryrun(path, json.dumps(obj, indent=1, sort_keys=False, default=_json_default) + "\n")


def read_dryrun_json(path: str | Path):
    return json.loads(read_dryrun(path))


def _json_default(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"not JSON serialisable: {type(o)}")


# ----------------------------------------------------------------------------------------------------- display
def load_display(params_path: str | Path | None = None) -> dict:
    """Per-eye display resolution and FOV from designs/hifi/params.yaml (read-only), else DISPLAY_DEFAULTS."""
    path = Path(params_path) if params_path else PARAMS_PATH
    out = dict(DISPLAY_DEFAULTS)
    out["source"] = "build/hifi/registration/hifi_common.py DISPLAY_DEFAULTS (params.yaml not read)"
    try:
        import yaml
        disp = (yaml.safe_load(path.read_text()) or {}).get("display") or {}
        got = {}
        for k in DISPLAY_DEFAULTS:
            node = disp.get(k)
            v = node.get("v") if isinstance(node, dict) else node
            if isinstance(v, (int, float)) and v > 0:
                got[k] = v
        if len(got) == len(DISPLAY_DEFAULTS):
            out.update(got)
            out["source"] = "designs/hifi/params.yaml display." + "/".join(DISPLAY_DEFAULTS)
    except (OSError, ImportError, AttributeError, ValueError):
        pass
    out["res_h_px"] = int(out["res_h_px"])
    out["res_v_px"] = int(out["res_v_px"])
    return out


def intrinsics_from_fov(width: int, height: int, hfov_deg: float, vfov_deg: float,
                        square_pixels: bool = False) -> np.ndarray:
    """Pinhole K from a full horizontal and vertical FOV (tangent space), principal point at the image centre.

    square_pixels=True sets fy = fx (focal length from the horizontal FOV; vfov_deg is then unused). Use it when the
    listed H/V pair is not a square-pixel pair: the DMGTX H/V are a linear split of the 50 deg diagonal
    (designs/hifi/params.yaml display.fov_diag_deg note) with one pixel pitch, 7.65 um
    (data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.pixel_pitch_um), and the OAK-D SR's 80/55 deg pair
    is rounded (fx 762.7 vs fy 768.4 px). implied_vfov_deg() gives the VFOV a square-pixel K implies."""
    fx = (width / 2.0) / math.tan(math.radians(hfov_deg) / 2.0)
    fy = fx if square_pixels else (height / 2.0) / math.tan(math.radians(vfov_deg) / 2.0)
    return np.array([[fx, 0.0, (width - 1) / 2.0], [0.0, fy, (height - 1) / 2.0], [0.0, 0.0, 1.0]])


def implied_vfov_deg(K: np.ndarray, height: int) -> float:
    """Full vertical FOV (deg) of a pinhole K over `height` pixels."""
    return math.degrees(2.0 * math.atan((height / 2.0) / float(K[1, 1])))


# ------------------------------------------------------------------------------------------------------ geometry
def rodrigues(v) -> np.ndarray:
    """Rotation matrix from an axis-angle vector (radians), numpy only."""
    v = np.asarray(v, float).reshape(3)
    th = float(np.linalg.norm(v))
    if th < 1e-15:
        return np.eye(3)
    k = v / th
    kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * kx + (1 - math.cos(th)) * (kx @ kx)


def rot_angle_deg(ra: np.ndarray, rb: np.ndarray) -> float:
    """Angle of the relative rotation ra rb^T, degrees."""
    c = (np.trace(ra @ rb.T) - 1.0) / 2.0
    return math.degrees(math.acos(float(np.clip(c, -1.0, 1.0))))


def angle_between_deg(a, b) -> np.ndarray:
    """Angle between row vectors a and b (broadcast), degrees; atan2 form, accurate for tiny angles."""
    a = np.atleast_2d(np.asarray(a, float))
    b = np.atleast_2d(np.asarray(b, float))
    cr = np.linalg.norm(np.cross(a, b), axis=-1)
    dt = np.sum(a * b, axis=-1)
    return np.degrees(np.arctan2(cr, dt))


def summary(x) -> dict:
    """n, mean, median, p95 and max of the finite values of x."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return {"n": 0, "mean": None, "median": None, "p95": None, "max": None}
    return {"n": int(x.size), "mean": float(x.mean()), "median": float(np.median(x)),
            "p95": float(np.percentile(x, 95)), "max": float(x.max())}


def registration_rss_deg(pose_deg: float, calib_deg: float, mtp_ms: float, residual: float,
                         head_rate_dps: float = BUDGET_DEFAULTS["head_rate_dps"]) -> float:
    """calc/metrics.py registration_err, restated: rss(pose, calib, head_rate x MTP x residual), degrees."""
    lag = head_rate_dps * mtp_ms / 1000.0 * residual
    return math.sqrt(pose_deg ** 2 + calib_deg ** 2 + lag ** 2)


# The budget the tools compare against, read once at import (see load_budget).
BUDGET = load_budget()
