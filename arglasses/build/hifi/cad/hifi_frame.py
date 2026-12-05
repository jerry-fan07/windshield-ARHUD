#!/usr/bin/env python3
"""HiFi rev 2.1 head-unit frame in build123d, with a fit check against the goggle's inner envelope (critique c005
#15, backlog B-87; designs/hifi/design.md sections 4, 7, 8 and 10 build step 2).

    python3 build/hifi/cad/hifi_frame.py --out DIR [--step]                  # STL (+ STEP) per printed part + manifest
    python3 build/hifi/cad/hifi_frame.py --fit-only --out DIR                # fit report only (no build123d needed)
    python3 build/hifi/cad/hifi_frame.py --readings FILE --fit-only --out DIR   # fit against a goggle you measured

The printed parts (MJF PA12): a chassis (top rail over the engines with IPD slots, side posts), two engine sleds,
two full-rim lens carriers (eye side -2.00 D at 15 mm, world side +2.00 D at 27 mm), a brow bar for the OAK-FFC 4P
and its three camera modules, and two temple arms. Nothing attaches to the goggle: it is worn over the whole head
unit, the temple arms pass under its seal and band (CYCLE.md builder slot rule 3).

The fit check is pure Python. Every head-unit part inside the goggle is an axis-aligned box in the head frame
(hifi_cad_params.py docstring), conservative for the round lenses and rims; the goggle interior is the envelope of
goggle_envelope.yaml (ASSUMED until measure_goggle.md is run) with its tolerances taken at the unfavourable end. For
each axis (X side walls, Z+ roof, Z- floor, Y lens) it reports the least clearance, the part that binds and a verdict:
INTERFERENCE (< 0), TIGHT (< the ASSUMED margin) or OK. It also checks the parts against each other (INTERNAL) and
gives the minimum interior each sub-assembly needs. The go/no-go here is a screen before printing: FM-1 with the
printed head unit inside a delivered goggle decides.

Exit status: 0 GO, 1 NO-GO (the files are still written), 2 refused (bad output directory or input file).

Output goes to --out or $ARGLASSES_OUT and never into the repository or a measurements/ folder. Every file begins
with DRYRUN (the binary STL's free-text header; the first line of the JSON and STEP files). Masses are ESTIMATES
(volume x PA12 density), never a src.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent                  # build/hifi/cad
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hifi_cad_params as P  # noqa: E402
from hifi_cad_params import p  # noqa: E402

ARGLASSES = P.ARGLASSES
ENVELOPE_PATH = HERE / "goggle_envelope.yaml"
READINGS_TEMPLATE = HERE / "goggle_readings_template.yaml"
PARAMS_YAML = ARGLASSES / "designs" / "hifi" / "params.yaml"
DRYRUN = "DRYRUN"
ENV_OUT = "ARGLASSES_OUT"
AXES = ("X", "Z+", "Z-", "Y")
GROUPS = ("display", "driver", "brow")
ENVELOPE_KEYS = ("inner_width_hinge", "inner_top_z", "inner_bottom_z", "lens_to_eye_pupil", "lens_to_eye_temporal",
                 "lens_to_eye_top")
STATION_KEYS = ("pupil_half_separation", "temporal_station_x", "top_station_z")
READING_KEYS = ("G1_pupil_mark_separation", "G2_inner_width_hinge", "G3_pupil_mark_to_inner_top",
                "G4_pupil_mark_to_inner_bottom", "G5_seal_line_to_lens_at_pupil", "G6_seal_line_to_lens_temporal",
                "G7_seal_line_to_lens_top", "G7_station_above_pupil_mark", "G8_cornea_behind_seal_line")
H_CHECK_KEY = "H_inner_height_at_pupil"    # optional direct calliper height, a cross-check of G3 + G4
H_CHECK_MAX = 2.0                          # derived: the template tolerances of G3 and G4 (1.0 mm each) added


# ------------------------------------------------------------------------------------------------- boxes (pure)

@dataclass(frozen=True)
class Box:
    """Axis-aligned box in the head frame (mm)."""
    x0: float
    x1: float
    y0: float
    y1: float
    z0: float
    z1: float

    def __post_init__(self):
        if not (self.x0 <= self.x1 and self.y0 <= self.y1 and self.z0 <= self.z1):
            raise ValueError(f"inverted box {self}")

    @property
    def size(self) -> tuple[float, float, float]:
        return (self.x1 - self.x0, self.y1 - self.y0, self.z1 - self.z0)

    def union(self, o: "Box") -> "Box":
        return Box(min(self.x0, o.x0), max(self.x1, o.x1), min(self.y0, o.y0), max(self.y1, o.y1),
                   min(self.z0, o.z0), max(self.z1, o.z1))

    def shift_x(self, dx: float) -> "Box":
        return Box(self.x0 + dx, self.x1 + dx, self.y0, self.y1, self.z0, self.z1)

    def grow(self, d: float) -> "Box":
        return Box(self.x0 - d, self.x1 + d, self.y0 - d, self.y1 + d, self.z0 - d, self.z1 + d)

    def as_list(self) -> list[float]:
        return [round(v, 3) for v in (self.x0, self.x1, self.y0, self.y1, self.z0, self.z1)]


def separation(a: Box, b: Box) -> float:
    """Least distance between two boxes (> 0 apart, 0 touching), or minus the least penetration depth if they
    overlap."""
    gaps = (max(a.x0 - b.x1, b.x0 - a.x1), max(a.y0 - b.y1, b.y0 - a.y1), max(a.z0 - b.z1, b.z0 - a.z1))
    pos = [g for g in gaps if g > 0]
    if pos:
        return math.sqrt(sum(g * g for g in pos))
    return max(gaps)


def ellipse_top_over(xc: float, a: float, b: float, x0: float, x1: float, top: float | None = None) -> float:
    """Highest Z of the ellipse (centre (xc, 0), semi-axes a along X, b along Z), cut flat at `top`, over X in
    [x0, x1]; -inf if the ellipse does not reach that range."""
    if x0 <= xc <= x1:
        z = b
    else:
        dx = min(abs(x0 - xc), abs(x1 - xc))
        if dx >= a:
            return -math.inf
        z = b * math.sqrt(1.0 - (dx / a) ** 2)
    return min(z, top) if top is not None else z


# ----------------------------------------------------------------------------------------------- layout (pure)

@dataclass
class Layout:
    """Every part position (head frame, mm), computed from the params only."""
    ipd_set: float                      # engine spacing at this slot setting
    user_ipd: float                     # lens-carrier spacing (per user)
    world_lens_top_z: float | None      # flat top of the world lens (None = the full 54 x 45 ellipse, as designed)
    d: dict = field(default_factory=dict)        # scalar positions
    boxes: dict = field(default_factory=dict)    # name -> Box at this setting
    sweep: dict = field(default_factory=dict)    # name -> Box swept over the whole IPD slot (sliding parts)
    meta: dict = field(default_factory=dict)     # name -> {group, inside, kind}


def _ipd_range() -> tuple[float, float]:
    t = p("ipd_slot_half_travel")
    return p("ipd_nominal") - 2 * t, p("ipd_nominal") + 2 * t


def world_lens_top_cut_needed() -> float:
    """The flat-top height of the world lens at which its rim just clears the engine envelope by clr_fit."""
    L = layout()
    return L.d["z_eng0"] - p("clr_fit") - p("rim_wall")


def layout(ipd_set: float | None = None, user_ipd: float | None = None,
           world_lens_top_z: float | None = None) -> Layout:
    ipd0 = p("ipd_nominal")
    lo, hi = _ipd_range()
    ipd_set = ipd0 if ipd_set is None else float(ipd_set)
    if not lo - 1e-9 <= ipd_set <= hi + 1e-9:
        raise ValueError(f"engine spacing {ipd_set} outside the slot range {lo}-{hi} mm")
    user_ipd = p("user_ipd") if user_ipd is None else float(user_ipd)
    L = Layout(ipd_set=ipd_set, user_ipd=user_ipd, world_lens_top_z=world_lens_top_z)
    c, w = p("clr_fit"), p("wall")
    d = L.d
    # DMGTX module (vendor drawing): waveguide below, engine above, pupil 12.3 mm above the waveguide bottom.
    d["y_wg0"] = p("eye_relief")
    d["y_wg1"] = d["y_wg0"] + p("wg_t")
    d["z_wg_bot"] = -p("dm_pupil_above_wg_bottom")
    d["z_eng0"] = d["z_wg_bot"] + p("dm_wg_below_engine")
    d["z_eng1"] = d["z_wg_bot"] + p("dm_height")
    side_world = p("dm_world_side")
    side_eye = p("dm_eye_side")
    if p("dm_engine_world_side"):
        d["y_eng0"], d["y_eng1"] = d["y_wg0"] - side_eye, d["y_wg1"] + side_world
    else:
        d["y_eng0"], d["y_eng1"] = d["y_wg0"] - side_world, d["y_wg1"] + side_eye
    hw = p("dm_module_w") / 2
    d["hw"] = hw
    # Engine sled envelope (outer), the same for both sides.
    s_y0, s_y1 = d["y_eng0"] - c - w, d["y_eng1"] + c + w
    s_z0, s_z1 = d["z_eng0"] - c - w, d["z_eng1"] + c + w
    d.update(sled_y0=s_y0, sled_y1=s_y1, sled_z0=s_z0, sled_z1=s_z1)
    d["rail_z1"] = s_z1 + p("rail_t")
    d["drv_z0"] = d["rail_z1"] + p("drv_standoff")
    d["drv_z1"] = d["drv_z0"] + p("drv_t")
    d["y_mid"] = (s_y0 + s_y1) / 2
    # Side posts outside the widest sled (at the slot's far end) and the widest world rim (at that spacing).
    sled_out = hi / 2 + hw + c + w
    rim_out = hi / 2 + p("lens_world_w") / 2 + p("rim_wall")
    d["x_post0"] = max(sled_out, rim_out) + p("side_clr")
    d["x_post1"] = d["x_post0"] + p("post_w")
    # Lens rims.
    d["eye_y0"], d["eye_y1"] = p("lens_eye_y") - p("rim_depth") / 2, p("lens_eye_y") + p("rim_depth") / 2
    d["world_y0"], d["world_y1"] = p("lens_world_y") - p("rim_depth") / 2, p("lens_world_y") + p("rim_depth") / 2
    # Brow bar: floor over the driver board; OAK board standing face forward; cameras in front of it.
    d["brow_z0"] = d["drv_z1"] + p("brow_gap")
    d["brow_z1"] = d["brow_z0"] + p("brow_floor_t")
    d["oak_y0"] = s_y0
    d["oak_y1"] = s_y0 + p("oak_t")
    d["cam_y0"] = d["oak_y1"] + 2 * c + w          # one shared locating wall between board and cameras
    d["cam_y1"] = d["cam_y0"] + p("cam_t")
    d["brow_y0"] = d["oak_y0"] - c - w
    d["brow_y1"] = d["cam_y1"] + c + w
    d["arm_y0"], d["arm_y1"] = p("lens_eye_y") + 2.0, p("lens_world_y") - 2.0   # hinge block between the tab holes
    d["arm_z0"], d["arm_z1"] = -p("arm_h") / 2 + 1.0, p("arm_h") / 2 + 1.0

    B, S, M = L.boxes, L.sweep, L.meta

    def put(name, box, group, inside, kind, slides=False):
        B[name] = box
        M[name] = {"group": group, "inside": inside, "kind": kind}
        if slides:
            sgn = 1 if box.x0 + box.x1 > 0 else -1
            at_lo = box.shift_x(sgn * (lo - ipd_set) / 2)
            at_hi = box.shift_x(sgn * (hi - ipd_set) / 2)
            S[name] = at_lo.union(at_hi)
        else:
            S[name] = box

    for side, sgn in (("L", -1), ("R", 1)):
        xc = sgn * ipd_set / 2
        eng = Box(xc - hw, xc + hw, d["y_eng0"], d["y_eng1"], d["z_eng0"], d["z_eng1"])
        put(f"dmgtx_engine_{side}", eng, "display", True, "bought", slides=True)
        wt = p("dm_wg_w_top") / 2
        put(f"dmgtx_waveguide_{side}", Box(xc - wt, xc + wt, d["y_wg0"], d["y_wg1"], d["z_wg_bot"], d["z_eng0"]),
            "display", True, "bought", slides=True)
        fh = p("fpc_w") / 2 + p("fpc_margin")
        if p("dm_engine_world_side"):
            fy0, fy1 = s_y1, s_y1 + p("fpc_keepout_y")
        else:
            fy0, fy1 = s_y0 - p("fpc_keepout_y"), s_y0
        put(f"dmgtx_fpc_{side}", Box(xc - fh, xc + fh, fy0, fy1, d["z_eng0"], d["drv_z0"]), "display", True,
            "keep-out", slides=True)
        put(f"engine_sled_{side}", Box(xc - hw - c - w, xc + hw + c + w, s_y0, s_y1, s_z0, s_z1), "display", True,
            "printed", slides=True)
        ux = sgn * user_ipd / 2
        a_e, b_e = p("lens_eye_w") / 2, p("lens_eye_h") / 2
        a_w, b_w = p("lens_world_w") / 2, p("lens_world_h") / 2
        st = p("lens_seat_t") / 2
        put(f"lens_eye_{side}", Box(ux - a_e, ux + a_e, p("lens_eye_y") - st, p("lens_eye_y") + st, -b_e, b_e),
            "display", True, "bought")
        top_w = b_w if world_lens_top_z is None else min(b_w, world_lens_top_z)
        put(f"lens_world_{side}", Box(ux - a_w, ux + a_w, p("lens_world_y") - st, p("lens_world_y") + st, -b_w,
                                      top_w), "display", True, "bought")
        # Temple arm: hinge block on the post's outer face, then a straight bar back over the ear.
        xb0 = d["x_post1"]
        xb1 = max(p("temple_half_spacing"), xb0 + 2.0)
        xa0, xa1 = xb1, xb1 + p("arm_t")
        arm = Box(xb0, xa1, d["arm_y1"] - p("arm_len"), d["arm_y1"], d["arm_z0"], d["arm_z1"])
        if sgn < 0:
            arm = Box(-arm.x1, -arm.x0, arm.y0, arm.y1, arm.z0, arm.z1)
        put(f"temple_arm_{side}", arm, "display", False, "printed")
        d[f"arm_block_x_{side}"] = (xb0, xb1)

    xp1 = d["x_post1"]
    rim = p("rim_wall")
    b_eye_out = p("lens_eye_h") / 2 + rim
    b_world_out = p("lens_world_h") / 2 + rim
    if world_lens_top_z is not None:
        b_world_out = min(b_world_out, world_lens_top_z + rim)
    put("lens_carrier_eye", Box(-d["x_post0"], d["x_post0"], d["eye_y0"], d["eye_y1"], -b_eye_out, b_eye_out),
        "display", True, "printed")
    put("lens_carrier_world", Box(-d["x_post0"], d["x_post0"], d["world_y0"], d["world_y1"],
                                  -(p("lens_world_h") / 2 + rim), b_world_out), "display", True, "printed")
    put("chassis.upper", Box(-xp1, xp1, s_y0, s_y1, s_z0, d["rail_z1"]), "display", True, "printed")
    low_y0, low_y1 = d["eye_y0"] - 1.0, d["world_y1"] + 1.0
    d["post_low_y0"], d["post_low_y1"] = low_y0, low_y1
    for side, sgn in (("L", -1), ("R", 1)):
        x0, x1 = sorted((sgn * d["x_post0"], sgn * xp1))
        put(f"chassis.post_lower_{side}", Box(x0, x1, low_y0, low_y1, p("post_bottom_z"), s_z0 + 1.0), "display",
            True, "printed")
    put("driver_board", Box(-p("drv_l") / 2, p("drv_l") / 2, d["y_mid"] - p("drv_w") / 2,
                            d["y_mid"] + p("drv_w") / 2, d["drv_z0"], d["drv_z1"]), "driver", True, "bought")
    db = B["driver_board"]
    so = p("standoff_inset")
    put("chassis.standoffs", Box(db.x0 + so, db.x1 - so, max(db.y0 + so, s_y0), min(db.y1 - so, s_y1), d["rail_z1"],
                                 d["drv_z0"]), "driver", True, "printed")
    put("brow_bar", Box(-xp1, xp1, min(d["brow_y0"], s_y0), d["brow_y1"], d["rail_z1"],
                        d["brow_z1"] + p("pocket_wall_h")), "brow", True, "printed")
    fz = d["brow_z1"]
    put("oak_ffc_4p", Box(-p("oak_w") / 2, p("oak_w") / 2, d["oak_y0"], d["oak_y1"], fz, fz + p("oak_h")), "brow",
        True, "bought")
    hc = p("cam_w") / 2
    for name, cx in (("cam_imx378", 0.0), ("cam_ov9282_L", -p("cam_baseline") / 2),
                     ("cam_ov9282_R", p("cam_baseline") / 2)):
        put(name, Box(cx - hc, cx + hc, d["cam_y0"], d["cam_y1"], fz, fz + p("cam_h")), "brow", True, "bought")
    return L


# --------------------------------------------------------------------------------------------- envelope (pure)

def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def envelope_errors(doc) -> list[str]:
    """Schema checks on an envelope document (goggle_envelope.yaml form). Empty if usable."""
    errs = []
    if not isinstance(doc, dict) or doc.get("schema") != "hifi-goggle-envelope/1":
        return ["not a hifi-goggle-envelope/1 document"]
    status = doc.get("status")
    if status not in ("ASSUMED", "readings"):
        errs.append(f"status must be ASSUMED or readings, not {status!r}")
    params = doc.get("params") or {}
    stations = doc.get("stations") or {}
    for k in ENVELOPE_KEYS:
        e = params.get(k)
        if not isinstance(e, dict) or not _num(e.get("v")):
            errs.append(f"params.{k}: missing or not a number")
            continue
        if not _num(e.get("tol")) or e["tol"] < 0:
            errs.append(f"params.{k}: tol missing or negative")
        src = str(e.get("src", ""))
        if status == "ASSUMED" and not (src.startswith("ASSUMED:") and "FM-1" in src):
            errs.append(f"params.{k}: an ASSUMED envelope value must say 'ASSUMED:' and name FM-1")
        if P._MEAS_TOKEN in src:
            errs.append(f"params.{k}: carries a measurement token")
    for k in STATION_KEYS:
        e = stations.get(k)
        if not isinstance(e, dict) or not _num(e.get("v")):
            errs.append(f"stations.{k}: missing or not a number")
    if not errs:
        v = {k: params[k]["v"] for k in ENVELOPE_KEYS}
        if v["inner_width_hinge"] <= 0:
            errs.append("inner_width_hinge must be positive")
        if not v["inner_top_z"] > 0 > v["inner_bottom_z"]:
            errs.append("inner_top_z must be above and inner_bottom_z below the pupil line (z = 0)")
        for k in ("lens_to_eye_pupil", "lens_to_eye_temporal", "lens_to_eye_top"):
            if v[k] <= 0:
                errs.append(f"{k} must be positive")
        if stations["temporal_station_x"]["v"] <= stations["pupil_half_separation"]["v"]:
            errs.append("temporal_station_x must lie outside the pupil station")
        if stations["top_station_z"]["v"] <= 0:
            errs.append("top_station_z must be above the pupil line")
    return errs


def load_envelope(path: str | os.PathLike | None = None) -> dict:
    """The envelope document at `path` (default goggle_envelope.yaml), or a goggle_envelope_from_readings.json this
    tool wrote (its DRYRUN first line is skipped). Raises ValueError on schema errors."""
    text = Path(path or ENVELOPE_PATH).read_text(encoding="utf-8")
    if text.startswith(DRYRUN + "\n"):
        text = text[len(DRYRUN) + 1:]
    doc = yaml.safe_load(text)
    errs = envelope_errors(doc)
    if errs:
        raise ValueError("; ".join(errs))
    return doc


def _assumed_stations() -> dict:
    return yaml.safe_load(ENVELOPE_PATH.read_text(encoding="utf-8"))["stations"]


def readings_errors(doc) -> list[str]:
    errs = []
    if not isinstance(doc, dict) or doc.get("schema") != "hifi-goggle-readings/1":
        return ["not a hifi-goggle-readings/1 document"]
    for k in ("goggle_model", "date", "operator", "instruments"):
        if not doc.get(k):
            errs.append(f"{k}: fill it in")
    r = doc.get("readings") or {}
    for k in READING_KEYS:
        e = r.get(k)
        if not isinstance(e, dict) or not _num(e.get("v")):
            errs.append(f"readings.{k}: fill in a number")
        elif not _num(e.get("tol")) or e["tol"] <= 0:
            errs.append(f"readings.{k}: tol must be a positive number")
    sc = doc.get("seal_compression")
    if not isinstance(sc, dict) or not _num(sc.get("v")) or not _num(sc.get("tol")):
        errs.append("seal_compression: v and tol must be numbers")
    if not errs:
        for k in READING_KEYS:
            if k != "G8_cornea_behind_seal_line" and r[k]["v"] <= 0:
                errs.append(f"readings.{k}: must be positive")
        h = r.get(H_CHECK_KEY)
        if isinstance(h, dict) and h.get("v") is not None:
            if not _num(h["v"]):
                errs.append(f"readings.{H_CHECK_KEY}: a number or null")
            else:
                s34 = r["G3_pupil_mark_to_inner_top"]["v"] + r["G4_pupil_mark_to_inner_bottom"]["v"]
                if abs(h["v"] - s34) > H_CHECK_MAX:
                    errs.append(f"readings.{H_CHECK_KEY} {h['v']} and G3 + G4 = {s34} differ by more than "
                                f"{H_CHECK_MAX} mm: repeat G3, G4 and H (measure_goggle.md)")
    text = json.dumps(doc, default=str)
    if P._MEAS_TOKEN in text:
        errs.append("the readings sheet carries a measurement token; a raw sheet is not a reviewed record")
    return errs


def readings_to_envelope(doc) -> dict:
    """Turn a filled readings sheet (goggle_readings_template.yaml form) into an envelope document
    (measure_goggle.md, 'From readings to the envelope'). Raises ValueError if the sheet is incomplete."""
    errs = readings_errors(doc)
    if errs:
        raise ValueError("; ".join(errs))
    r = {k: (float(doc["readings"][k]["v"]), float(doc["readings"][k]["tol"])) for k in READING_KEYS}
    comp, comp_tol = float(doc["seal_compression"]["v"]), float(doc["seal_compression"]["tol"])
    g8, g8t = r["G8_cornea_behind_seal_line"]
    tag = f"reading sheet {doc.get('date')} {doc.get('operator')} ({doc.get('goggle_model')})"

    def depth(key):
        v, t = r[key]
        return {"v": round(v + g8 - comp, 3), "tol": round(math.sqrt(t * t + g8t * g8t + comp_tol * comp_tol), 3),
                "unit": "mm", "src": f"{tag}: {key} + G8 - seal compression"}

    env = {
        "schema": "hifi-goggle-envelope/1",
        "goggle": str(doc.get("goggle_model")),
        "status": "readings",
        "stations": {
            "pupil_half_separation": {"v": r["G1_pupil_mark_separation"][0] / 2,
                                      "tol": r["G1_pupil_mark_separation"][1] / 2, "unit": "mm",
                                      "src": f"{tag}: G1 / 2"},
            "temporal_station_x": {"v": float(_assumed_stations()["temporal_station_x"]["v"]), "unit": "mm",
                                   "src": "measure_goggle.md G6 station (goggle_envelope.yaml stations)"},
            "top_station_z": {"v": r["G7_station_above_pupil_mark"][0], "unit": "mm", "src": f"{tag}: G7 station"},
        },
        "params": {
            "inner_width_hinge": {"v": r["G2_inner_width_hinge"][0], "tol": r["G2_inner_width_hinge"][1],
                                  "unit": "mm", "src": f"{tag}: G2"},
            "inner_top_z": {"v": r["G3_pupil_mark_to_inner_top"][0], "tol": r["G3_pupil_mark_to_inner_top"][1],
                            "unit": "mm", "src": f"{tag}: G3"},
            "inner_bottom_z": {"v": -r["G4_pupil_mark_to_inner_bottom"][0],
                               "tol": r["G4_pupil_mark_to_inner_bottom"][1], "unit": "mm", "src": f"{tag}: -G4"},
            "lens_to_eye_pupil": depth("G5_seal_line_to_lens_at_pupil"),
            "lens_to_eye_temporal": depth("G6_seal_line_to_lens_temporal"),
            "lens_to_eye_top": depth("G7_seal_line_to_lens_top"),
        },
    }
    errs = envelope_errors(env)
    if errs:
        raise ValueError("readings give an impossible envelope: " + "; ".join(errs))
    return env


def conservative(env: dict) -> dict:
    """The envelope values at the unfavourable end of each tolerance, plus the stations."""
    v = {k: float(env["params"][k]["v"]) for k in ENVELOPE_KEYS}
    t = {k: float(env["params"][k].get("tol", 0.0)) for k in ENVELOPE_KEYS}
    out = {
        "half_width": (v["inner_width_hinge"] - t["inner_width_hinge"]) / 2,
        "top_z": v["inner_top_z"] - t["inner_top_z"],
        "bottom_z": v["inner_bottom_z"] + t["inner_bottom_z"],
        "d_pupil": v["lens_to_eye_pupil"] - t["lens_to_eye_pupil"],
        "d_temporal": v["lens_to_eye_temporal"] - t["lens_to_eye_temporal"],
        "d_top": v["lens_to_eye_top"] - t["lens_to_eye_top"],
    }
    for k in STATION_KEYS:
        out[k] = float(env["stations"][k]["v"])
    return out


def lens_depth(ce: dict, x: float, z: float) -> float:
    """Depth (Y) of the goggle lens's inner surface at (x, z): a parabolic wrap in X through the pupil and temporal
    stations, and a linear tilt in Z through the pupil line and the top station."""
    xp, xt = ce["pupil_half_separation"], ce["temporal_station_x"]
    k = (ce["d_pupil"] - ce["d_temporal"]) / (xt * xt - xp * xp)
    d0 = ce["d_pupil"] + k * xp * xp
    tilt = (ce["d_top"] - ce["d_pupil"]) / ce["top_station_z"]
    return d0 - k * x * x + tilt * z


# ------------------------------------------------------------------------------------------ fit check (pure)

def _part_clearances(b: Box, ce: dict) -> dict:
    xs = [b.x0, b.x1] + ([0.0] if b.x0 < 0 < b.x1 else [])
    y_lens = min(lens_depth(ce, x, z) - b.y1 for x in xs for z in (b.z0, b.z1))
    return {"X": ce["half_width"] - max(abs(b.x0), abs(b.x1)), "Z+": ce["top_z"] - b.z1,
            "Z-": b.z0 - ce["bottom_z"], "Y": y_lens}


def _required(axis: str) -> float:
    return p("gap_lens_min") if axis == "Y" else p("gap_wall_min")


def _verdict(clearance: float, required: float) -> str:
    if clearance < 0:
        return "INTERFERENCE"
    if clearance < required:
        return "TIGHT"
    return "OK"


def inside_parts(L: Layout, groups=GROUPS) -> dict:
    """The swept boxes of the parts inside the goggle in the given groups."""
    return {n: L.sweep[n] for n, m in L.meta.items() if m["inside"] and m["group"] in groups}


def internal_checks(L: Layout) -> list[dict]:
    """Part-against-part checks that must hold whatever the goggle: gap in mm (negative = overlap depth)."""
    c = p("clr_fit")
    out = []

    def add(pair, gap, required=0.0, note=""):
        out.append({"pair": pair, "gap_mm": round(gap, 3), "required_mm": required,
                    "verdict": _verdict(gap, required), "note": note})

    B, d = L.boxes, L.d
    a_w = p("lens_world_w") / 2 + p("rim_wall")
    b_w = p("lens_world_h") / 2 + p("rim_wall")
    top = None if L.world_lens_top_z is None else L.world_lens_top_z + p("rim_wall")
    for side in ("L", "R"):
        ux = (-1 if side == "L" else 1) * L.user_ipd / 2
        for other in ("L", "R"):
            e = B[f"dmgtx_engine_{other}"]
            if e.y1 < d["world_y0"] or e.y0 > d["world_y1"]:
                continue
            zt = ellipse_top_over(ux, a_w, b_w, e.x0, e.x1, top)
            if zt == -math.inf:
                continue
            add(f"lens_carrier_world rim {side} / dmgtx_engine_{other}", e.z0 - zt, c,
                "the 54 x 45 mm world lens and its rim reach above the engine's lowest point" if zt > e.z0 else "")
    for side in ("L", "R"):
        add(f"lens_carrier_world / dmgtx_waveguide_{side}", d["world_y0"] - B[f"dmgtx_waveguide_{side}"].y1, c)
        add(f"lens_carrier_eye / dmgtx_waveguide_{side}", B[f"dmgtx_waveguide_{side}"].y0 - d["eye_y1"], c)
        add(f"lens_carrier_eye / engine_sled_{side}", separation(B["lens_carrier_eye"], B[f"engine_sled_{side}"]), c)
    lo, hi = _ipd_range()
    near = layout(ipd_set=lo, user_ipd=L.user_ipd, world_lens_top_z=L.world_lens_top_z)
    add("engine_sled_L / engine_sled_R at the narrowest slot setting",
        separation(near.boxes["engine_sled_L"], near.boxes["engine_sled_R"]), c)
    far = layout(ipd_set=hi, user_ipd=L.user_ipd, world_lens_top_z=L.world_lens_top_z)
    add("engine_sled_R / chassis post at the widest slot setting", d["x_post0"] - far.boxes["engine_sled_R"].x1, c)
    add("engine_sled_L / chassis post at the widest slot setting", far.boxes["engine_sled_L"].x0 + d["x_post0"], c)
    cams = ("cam_ov9282_L", "cam_imx378", "cam_ov9282_R")
    for a, b in zip(cams, cams[1:]):
        add(f"{a} / {b}", separation(B[a], B[b]), 0.0)
    for cam in cams:
        add(f"oak_ffc_4p / {cam}", separation(B["oak_ffc_4p"], B[cam]), c)
    add("driver_board / chassis posts (X)", d["x_post0"] - B["driver_board"].x1, 0.0)
    return out


def fit_check(env: dict | None = None, L: Layout | None = None, groups=GROUPS) -> dict:
    """Per-axis clearance of the head unit inside the goggle envelope, with the binding part and a verdict, plus the
    internal checks. `env` is an envelope document (default goggle_envelope.yaml)."""
    env = load_envelope() if env is None else env
    errs = envelope_errors(env)
    if errs:
        raise ValueError("; ".join(errs))
    L = layout() if L is None else L
    ce = conservative(env)
    parts = inside_parts(L, groups)
    per_part = {n: {k: round(v, 3) for k, v in _part_clearances(b, ce).items()} for n, b in parts.items()}
    axes = {}
    for ax in AXES:
        name = min(per_part, key=lambda n: per_part[n][ax])
        cl = per_part[name][ax]
        req = _required(ax)
        axes[ax] = {"clearance_mm": cl, "required_mm": req, "binding_part": name, "verdict": _verdict(cl, req)}
    internal = internal_checks(L)
    reasons = [f"{ax}: {a['verdict']} ({a['clearance_mm']} mm, needs {a['required_mm']}; {a['binding_part']})"
               for ax, a in axes.items() if a["verdict"] != "OK"]
    reasons += [f"INTERNAL {i['pair']}: {i['verdict']} ({i['gap_mm']} mm)" for i in internal if i["verdict"] != "OK"]
    go = not reasons
    return {
        "DRYRUN": True,
        "what": "HiFi head-unit fit check inside the goggle envelope (box-based screen; FM-1 decides)",
        "envelope_status": env.get("status"),
        "goggle": env.get("goggle"),
        "groups": list(groups),
        "conservative_envelope_mm": {k: round(v, 3) for k, v in ce.items()},
        "setting": {"engine_spacing_mm": L.ipd_set, "engine_slot_mm": list(_ipd_range()),
                    "user_ipd_mm": L.user_ipd, "world_lens_top_z_mm": L.world_lens_top_z},
        "axes": axes,
        "parts": per_part,
        "internal": internal,
        "go": go,
        "verdict": "GO" if go else "NO-GO",
        "reasons": reasons,
    }


def minimum_interior(L: Layout | None = None, groups=GROUPS, env: dict | None = None) -> dict:
    """The least goggle interior the parts of `groups` need, margins included: inner width at the hinge line,
    inner top and bottom about the pupil line, and the lens depth (flat vertical lens, and at the pupil station
    with the envelope's wrap and tilt)."""
    L = layout() if L is None else L
    env = load_envelope() if env is None else env
    parts = inside_parts(L, groups)
    gw, gl = p("gap_wall_min"), p("gap_lens_min")
    half = max(max(abs(b.x0), abs(b.x1)) for b in parts.values())
    ce = conservative(env)
    y_cl = min(_part_clearances(b, ce)["Y"] for b in parts.values())
    tol_p = float(env["params"]["lens_to_eye_pupil"].get("tol", 0.0))
    return {
        "groups": list(groups),
        "inner_width_hinge_mm": round(2 * (half + gw), 2),
        "inner_top_z_mm": round(max(b.z1 for b in parts.values()) + gw, 2),
        "inner_bottom_z_mm": round(min(b.z0 for b in parts.values()) - gw, 2),
        "lens_to_eye_flat_lens_mm": round(max(b.y1 for b in parts.values()) + gl, 2),
        "lens_to_eye_pupil_with_envelope_shape_mm": round(ce["d_pupil"] + tol_p + (gl - y_cl), 2),
        "note": "widths and heights include gap_wall_min, depths gap_lens_min (both ASSUMED, FM-1); the last value "
                "shifts the envelope's wrapped, tilted lens surface forward until the binding part clears it, and "
                "is a nominal reading (the envelope's tolerance added back)",
    }


def ffc_reach(L: Layout | None = None) -> list[dict]:
    """Each camera's 15 cm FFC from the module's back face to its OAK-FFC 4P socket, as a right-angle route plus a
    fold allowance at each end. The board stands face forward with its long edges at the top and bottom; the 4-lane
    sockets (CAMA, CAMD) are on the bottom edge and the 2-lane ones (CAMB, CAMC) on the top edge, drawn under CAMA
    and CAMD (not dimensioned)."""
    L = layout() if L is None else L
    B = L.boxes
    o = B["oak_ffc_4p"]
    xa = o.x0 + p("oak_cam_a_x")
    xd = o.x0 + p("oak_cam_d_x")
    sockets = {"cam_imx378": ("CAMA (4-lane)", xa, o.z0), "cam_ov9282_L": ("CAMB (2-lane)", xa, o.z1),
               "cam_ov9282_R": ("CAMC (2-lane)", xd, o.z1)}
    out = []
    for cam, (sock, sx, sz) in sockets.items():
        b = B[cam]
        cx, cy, cz = (b.x0 + b.x1) / 2, b.y0, (b.z0 + b.z1) / 2
        sy = (o.y0 + o.y1) / 2
        route = abs(cx - sx) + abs(cy - sy) + abs(cz - sz) + 2 * p("ffc_fold_allow")
        out.append({"camera": cam, "socket": sock, "route_mm": round(route, 1), "ffc_mm": p("ffc_len"),
                    "reaches": route <= p("ffc_len")})
    return out


def camera_to_eye(L: Layout | None = None) -> dict:
    """Where the eyes sit relative to the OV9282 tracking pair (lens at the module's front face centre), for the
    registration code's ASSUMED eye offsets (build/hifi/registration/hifi_common.py EYES_IN_CAMERA_M, B-87)."""
    L = layout() if L is None else L
    bl, br = L.boxes["cam_ov9282_L"], L.boxes["cam_ov9282_R"]
    mid = ((bl.x0 + br.x1) / 2, bl.y1, (bl.z0 + bl.z1) / 2)
    return {
        "pair_midpoint_head_frame_mm": [round(v, 2) for v in mid],
        "eye_below_camera_mm": round(mid[2], 2),
        "eye_behind_camera_front_mm": round(mid[1], 2),
        "eye_half_spacing_mm": round(L.user_ipd / 2, 2),
        "baseline_mm": p("cam_baseline"),
        "engines_parallel": p("engines_parallel"),
        "note": "head frame: origin between the corneal apices; hifi_common.py carries 30 mm below and 20 mm behind "
                "(ASSUMED until this CAD); these are CAD positions from ASSUMED brow-bar placement, not a measurement",
    }


# ---------------------------------------------------------------------------------------------- geometry (build123d)

def _bd():
    import build123d as bd  # noqa: PLC0415 (lazy: the fit check and path rules run without it)
    return bd


def _box(bd, b: Box | None = None, *bounds):
    x0, x1, y0, y1, z0, z1 = (b.x0, b.x1, b.y0, b.y1, b.z0, b.z1) if b is not None else bounds
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def _cyl_x(bd, r, x0, x1, y, z):
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, x1 - x0)


def _cyl_z(bd, r, z0, z1, x, y):
    return bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(r, z1 - z0)


def _ellipse_y(bd, cx, cz, a, b, y0, y1, top: float | None = None):
    """Elliptic prism along +Y (semi-axes a along X, b along Z), cut flat at Z = top if given."""
    pl = bd.Plane(origin=(cx, y0, cz), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    s = bd.extrude(pl * bd.Ellipse(a, b), amount=y1 - y0)
    if top is not None and top < cz + b:
        s = s & _box(bd, None, cx - a - 1, cx + a + 1, y0 - 1, y1 + 1, cz - b - 1, top)
    return s


def _rim(bd, cx, a, b, yc, top):
    """A grooved full rim for a lens of semi-axes (a, b) centred at (cx, yc, 0), flat-topped at `top` if given."""
    rim, lip = p("rim_wall"), p("seat_lip")
    y0, y1 = yc - p("rim_depth") / 2, yc + p("rim_depth") / 2
    st = p("lens_seat_t") / 2
    outer = _ellipse_y(bd, cx, 0.0, a + rim, b + rim, y0, y1, None if top is None else top + rim)
    opening = _ellipse_y(bd, cx, 0.0, a - lip, b - lip, y0 - 1, y1 + 1, None if top is None else top - lip)
    groove = _ellipse_y(bd, cx, 0.0, a, b, yc - st, yc + st, top)
    return outer - opening - groove


def build_sled(L: Layout, side: str):
    bd = _bd()
    d, c, w = L.d, p("clr_fit"), p("wall")
    e = L.boxes[f"dmgtx_engine_{side}"]
    outer = _box(bd, L.boxes[f"engine_sled_{side}"])
    pocket = _box(bd, e.grow(c))
    xc = (e.x0 + e.x1) / 2
    sled = outer - pocket
    # Open below between the end ledges, so the waveguide hangs free and the front and back walls end at the
    # engine's lowest point; the ledges stay clear of the waveguide's top corners.
    oh = sled_opening_half(L)
    sled = sled - _box(bd, None, xc - oh, xc + oh, d["sled_y0"] - 1, d["sled_y1"] + 1, d["sled_z0"] - 1, e.z0)
    # FPC slot through the wall on the FPC side.
    fh = p("fpc_w") / 2 + p("fpc_margin")
    if p("dm_engine_world_side"):
        ys = (e.y1, d["sled_y1"] + 1)
    else:
        ys = (d["sled_y0"] - 1, e.y0)
    sled = sled - _box(bd, None, xc - fh, xc + fh, ys[0], ys[1], e.z0 - 1, e.z1)
    r = p("m2_clear_d") / 2
    for hx in sled_hole_xs(L, side):
        sled = sled - _cyl_z(bd, r, e.z1 - 1, d["sled_z1"] + 1, hx, d["y_mid"])
    return sled


def sled_opening_half(L: Layout) -> float:
    """Half width of a sled's bottom opening: inside the end ledges (ledge_w under the engine envelope), but never
    narrower than the waveguide's top width plus clr_fit a side."""
    return max(L.d["hw"] - p("ledge_w"), p("dm_wg_w_top") / 2 + p("clr_fit"))


def sled_hole_xs(L: Layout, side: str) -> tuple[float, float]:
    """X of the two M2 holes in a sled's top wall at this setting: a quarter engine length either side of the
    module centre."""
    e = L.boxes[f"dmgtx_engine_{side}"]
    xc = (e.x0 + e.x1) / 2
    q = p("engine_l") / 4
    return (xc - q, xc + q)


def slot_xs(side: str) -> tuple[float, float]:
    """X span of one rail slot (the nominal hole x +/- the travel), for the hole at -quarter; the other slot is the
    same span shifted by half an engine length."""
    nominal = layout()
    hx = sled_hole_xs(nominal, side)[0]
    t = p("ipd_slot_half_travel")
    return (hx - t, hx + t)


def build_chassis(L: Layout):
    bd = _bd()
    d = L.d
    xp0, xp1 = d["x_post0"], d["x_post1"]
    rail = _box(bd, None, -xp1, xp1, d["sled_y0"], d["sled_y1"], d["sled_z1"], d["rail_z1"])
    ch = rail
    r = p("m2_clear_d") / 2
    t = p("ipd_slot_half_travel")
    nominal = layout(user_ipd=L.user_ipd, world_lens_top_z=L.world_lens_top_z)
    for side in ("L", "R"):
        for hx in sled_hole_xs(nominal, side):
            ch = ch - _box(bd, None, hx - t - r, hx + t + r, d["y_mid"] - r, d["y_mid"] + r,
                           d["sled_z1"] - 1, d["rail_z1"] + 1)
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * xp0, sgn * xp1))
        upper = _box(bd, None, x0, x1, d["sled_y0"], d["sled_y1"], d["sled_z0"], d["sled_z1"])
        lower = _box(bd, None, x0, x1, d["post_low_y0"], d["post_low_y1"], p("post_bottom_z"), d["sled_z0"] + 1.0)
        ch = ch + upper + lower
        for y in (p("lens_eye_y"), p("lens_world_y"), (d["arm_y0"] + d["arm_y1"]) / 2):
            ch = ch - _cyl_x(bd, r, x0 - 1, x1 + 1, y, 0.0)
        # Brow bar leg hole (vertical) through the rail end into the upper post block.
        ch = ch - _cyl_z(bd, r, d["sled_z0"] + 2, d["rail_z1"] + 1, sgn * (xp0 + xp1) / 2, d["y_mid"])
    # Driver board standoffs: square posts at the corners of the chassis.standoffs box (the board outline inset by
    # standoff_inset, clipped to the rail).
    sb = L.boxes["chassis.standoffs"]
    s = p("standoff_w")
    for x in (sb.x0, sb.x1 - s):
        for y in (sb.y0, sb.y1 - s):
            ch = ch + _box(bd, None, x, x + s, y, y + s, sb.z0, sb.z1)
    return ch


def build_carrier(L: Layout, which: str):
    bd = _bd()
    d = L.d
    if which == "eye":
        a, b, yc, top = p("lens_eye_w") / 2, p("lens_eye_h") / 2, p("lens_eye_y"), None
        y0, y1 = d["eye_y0"], d["eye_y1"]
    else:
        a, b, yc, top = p("lens_world_w") / 2, p("lens_world_h") / 2, p("lens_world_y"), L.world_lens_top_z
        y0, y1 = d["world_y0"], d["world_y1"]
    ux = L.user_ipd / 2
    th = p("tab_h") / 2
    part = None
    for sgn in (-1, 1):
        rim = _rim(bd, sgn * ux, a, b, yc, top)
        part = rim if part is None else part + rim
    bridge = ux - a - 0.2
    part = part + _box(bd, None, -bridge, bridge, y0, y1, -th, th)
    r = p("m2_clear_d") / 2
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * (ux + a + 0.2), sgn * d["x_post0"]))
        part = part + _box(bd, None, x0, x1, y0, y1, -th, th)
        hx0, hx1 = sorted((sgn * (d["x_post0"] - 4.5), sgn * (d["x_post0"] + 0.5)))
        part = part - _cyl_x(bd, r, hx0, hx1, yc, 0.0)
    return part


def build_brow_bar(L: Layout):
    bd = _bd()
    d, B = L.d, L.boxes
    c, w = p("clr_fit"), p("wall")
    xp0, xp1 = d["x_post0"], d["x_post1"]
    fz0, fz1 = d["brow_z0"], d["brow_z1"]
    bar = _box(bd, None, -xp1, xp1, d["brow_y0"], d["brow_y1"], fz0, fz1)
    r = p("m2_clear_d") / 2
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * xp0, sgn * xp1))
        bar = bar + _box(bd, None, x0, x1, d["sled_y0"], d["sled_y1"], d["rail_z1"], fz0 + 0.5)
        bar = bar - _cyl_z(bd, r, d["rail_z1"] - 1, fz1 + 1, sgn * (xp0 + xp1) / 2, d["y_mid"])
    h = p("pocket_wall_h")
    for name in ("oak_ffc_4p", "cam_imx378", "cam_ov9282_L", "cam_ov9282_R"):
        b = B[name]
        ring = _box(bd, None, b.x0 - c - w, b.x1 + c + w, b.y0 - c - w, b.y1 + c + w, fz1 - 0.5, fz1 + h)
        ring = ring - _box(bd, None, b.x0 - c, b.x1 + c, b.y0 - c, b.y1 + c, fz1, fz1 + h + 1)
        bar = bar + ring
    for name in ("oak_ffc_4p", "cam_imx378", "cam_ov9282_L", "cam_ov9282_R"):   # keep every seat clear
        b = B[name]
        bar = bar - _box(bd, None, b.x0 - c, b.x1 + c, b.y0 - c, b.y1 + c, fz1, fz1 + h + 1)
    return bar


def build_arm(L: Layout, side: str):
    bd = _bd()
    d = L.d
    sgn = -1 if side == "L" else 1
    xb0, xb1 = d[f"arm_block_x_{side}"]
    xa1 = xb1 + p("arm_t")
    y0, y1, z0, z1 = d["arm_y0"], d["arm_y1"], d["arm_z0"], d["arm_z1"]
    block = _box(bd, None, *sorted((sgn * xb0, sgn * xb1)), y0, y1, z0, z1)
    bar = _box(bd, None, *sorted((sgn * xb1, sgn * xa1)), y1 - p("arm_len"), y1, z0, z1)
    arm = block + bar
    hx = sorted((sgn * (xb0 - 1), sgn * (xb1 - 0.5)))
    return arm - _cyl_x(bd, p("m2_clear_d") / 2, hx[0], hx[1], (y0 + y1) / 2, 0.0)


def build_parts(L: Layout | None = None) -> dict:
    """Every printed part, assembled in the head frame."""
    L = layout() if L is None else L
    return {
        "chassis": build_chassis(L),
        "engine_sled_L": build_sled(L, "L"),
        "engine_sled_R": build_sled(L, "R"),
        "lens_carrier_eye": build_carrier(L, "eye"),
        "lens_carrier_world": build_carrier(L, "world"),
        "brow_bar": build_brow_bar(L),
        "temple_arm_L": build_arm(L, "L"),
        "temple_arm_R": build_arm(L, "R"),
    }


def reference_solids(L: Layout | None = None) -> dict:
    """The bought parts as solids for the interference checks: engine envelopes (boxes: the tilted engine itself is
    not published), waveguide plates, lenses, FPC keep-outs, the driver board envelope, the OAK-FFC 4P board and
    the three camera modules."""
    bd = _bd()
    L = layout() if L is None else L
    B = L.boxes
    out = {}
    for side in ("L", "R"):
        out[f"dmgtx_engine_{side}"] = _box(bd, B[f"dmgtx_engine_{side}"])
        wg = B[f"dmgtx_waveguide_{side}"]
        xc = (wg.x0 + wg.x1) / 2
        top_h, bot_h = p("dm_wg_w_top") / 2, p("dm_wg_w_bottom") / 2
        pl = bd.Plane(origin=(0, wg.y0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        pts = [(xc - bot_h, -wg.z0), (xc + bot_h, -wg.z0), (xc + top_h, -wg.z1), (xc - top_h, -wg.z1)]
        out[f"dmgtx_waveguide_{side}"] = bd.extrude(pl * bd.Polygon(*pts, align=None), amount=wg.y1 - wg.y0)
        out[f"dmgtx_fpc_{side}"] = _box(bd, B[f"dmgtx_fpc_{side}"])
        ux = (-1 if side == "L" else 1) * L.user_ipd / 2
        st = p("lens_seat_t") / 2
        out[f"lens_eye_{side}"] = _ellipse_y(bd, ux, 0.0, p("lens_eye_w") / 2, p("lens_eye_h") / 2,
                                             p("lens_eye_y") - st, p("lens_eye_y") + st)
        out[f"lens_world_{side}"] = _ellipse_y(bd, ux, 0.0, p("lens_world_w") / 2, p("lens_world_h") / 2,
                                               p("lens_world_y") - st, p("lens_world_y") + st, L.world_lens_top_z)
    for name in ("driver_board", "oak_ffc_4p", "cam_imx378", "cam_ov9282_L", "cam_ov9282_R"):
        out[name] = _box(bd, B[name])
    return out


def inter_volume(a, b) -> float:
    """Volume of the overlap of two solids (0 if they do not overlap)."""
    x = a & b
    return float(getattr(x, "volume", 0.0) or 0.0)


def solid_interferences(parts: dict, refs: dict, tol_mm3: float = 1e-3) -> list[dict]:
    """Every overlapping pair among the printed parts and the reference solids, by boolean intersection."""
    items = list(parts.items()) + list(refs.items())
    out = []
    for (na, a), (nb, b) in itertools.combinations(items, 2):
        bba, bbb = a.bounding_box(), b.bounding_box()
        if (bba.max.X < bbb.min.X or bbb.max.X < bba.min.X or bba.max.Y < bbb.min.Y or bbb.max.Y < bba.min.Y
                or bba.max.Z < bbb.min.Z or bbb.max.Z < bba.min.Z):
            continue
        v = inter_volume(a, b)
        if v > tol_mm3:
            out.append({"pair": f"{na} / {nb}", "volume_mm3": round(v, 3)})
    return out


# ----------------------------------------------------------------------------------------------- export and manifest

def _bbox(part) -> dict:
    bb = part.bounding_box()
    return {"min": [round(bb.min.X, 3), round(bb.min.Y, 3), round(bb.min.Z, 3)],
            "max": [round(bb.max.X, 3), round(bb.max.Y, 3), round(bb.max.Z, 3)],
            "size": [round(bb.size.X, 3), round(bb.size.Y, 3), round(bb.size.Z, 3)]}


def mass_estimate_g(volume_mm3: float, density: float | None = None) -> float:
    """ESTIMATE: solid volume x PA12 density (report only; never a src)."""
    rho = p("pa12_density") if density is None else density
    return volume_mm3 / 1000.0 * rho


def params_head_mass() -> dict:
    """designs/hifi/params.yaml mass.head leaves (read-only), for comparison in the manifest."""
    try:
        doc = yaml.safe_load(PARAMS_YAML.read_text(encoding="utf-8")) or {}
        head = (doc.get("mass") or {}).get("head") or {}
        return {k: v.get("v") for k, v in head.items() if isinstance(v, dict) and _num(v.get("v"))}
    except (OSError, yaml.YAMLError, AttributeError):
        return {}


def manifest(L: Layout, parts: dict, env: dict, files: dict | None = None) -> dict:
    rows = []
    for name, part in parts.items():
        spec = P.PART_SPECS[name]
        vol = float(part.volume)
        rows.append({
            "part": name, "attach_to": spec["attach_to"], "via": spec["via"], "qty": spec["qty"],
            "head_worn": spec["head_worn"], "inside_goggle": spec["inside_goggle"], "group": spec["group"],
            "what": spec["what"], "print": spec["print"], "bbox_mm": _bbox(part), "volume_mm3": round(vol, 1),
            "mass_g_estimate": round(mass_estimate_g(vol) * spec["qty"], 2),
            "mass_g_estimate_high": round(mass_estimate_g(vol, p("pa12_density_high")) * spec["qty"], 2),
            "files": (files or {}).get(name, []),
        })
    printed = round(sum(r["mass_g_estimate"] for r in rows), 2)
    head_leaves = params_head_mass()
    bought = {k: v for k, v in head_leaves.items() if k != "frame_and_strap"}
    refs = reference_solids(L)
    return {
        "DRYRUN": True,
        "what": "HiFi rev 2.1 head-unit frame (designs/hifi/design.md build step 2); CAD export, not a measurement",
        "mass_basis": {
            "formula": "solid volume x PA12 density (ESTIMATE; mass.head.frame_and_strap stays ASSUMED until FM-2)",
            "pa12_density_g_cm3": {"v": p("pa12_density"), "src": P.PARAMS["pa12_density"].src},
            "pa12_density_high_g_cm3": {"v": p("pa12_density_high"), "src": P.PARAMS["pa12_density_high"].src},
        },
        "parts": rows,
        "totals": {
            "printed_mass_g_estimate": printed,
            "printed_mass_g_estimate_high": round(sum(r["mass_g_estimate_high"] for r in rows), 2),
            "frame_mass_cap_g": {"v": p("frame_mass_cap"), "src": P.PARAMS["frame_mass_cap"].src},
            "printed_over_cap_g": round(printed - p("frame_mass_cap"), 2),
            "params_head_leaves_g": head_leaves,
            "head_total_with_printed_estimate_g": round(printed + sum(bought.values()), 1),
            "params_head_total_g": round(sum(head_leaves.values()), 1),
            "note": "params_head_leaves_g are designs/hifi/params.yaml mass.head leaves, read for comparison; the "
                    "head total with the printed estimate swaps the 60 g frame_and_strap leaf for the CAD estimate "
                    "(M2 screws and nuts not counted)",
        },
        "fit": fit_check(env, L),
        "minimum_interior": {
            "display": minimum_interior(L, ("display",), env),
            "display+driver": minimum_interior(L, ("display", "driver"), env),
            "all (design.md build step 2)": minimum_interior(L, GROUPS, env),
        },
        "solid_interferences": solid_interferences(parts, refs),
        "ffc_reach": ffc_reach(L),
        "camera_to_eye": camera_to_eye(L),
        "layout": {"d": {k: (list(v) if isinstance(v, tuple) else round(v, 4)) for k, v in L.d.items()},
                   "boxes": {k: v.as_list() for k, v in L.boxes.items()}},
    }


def _stamp_stl(path: Path, name: str) -> None:
    """Make a binary STL begin with DRYRUN: its 80-byte header is free text, so the file stays a valid STL."""
    data = bytearray(path.read_bytes())
    if data[:5].lower() == b"solid":
        raise ValueError(f"{path}: expected a binary STL")
    head = f"{DRYRUN} HiFi frame {name}: CAD export, not a measurement".encode("ascii")[:80]
    data[:80] = head.ljust(80, b" ")
    path.write_bytes(bytes(data))


def write_dryrun_text(path: Path, text: str) -> Path:
    """Write text with DRYRUN as its first line, refusing a forbidden directory."""
    why = forbidden_reason(path.parent)
    if why:
        raise OutDirError(why)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(DRYRUN + "\n" + text if not text.startswith(DRYRUN + "\n") else text, encoding="utf-8")
    return path


def write_dryrun_json(path: Path, obj) -> Path:
    return write_dryrun_text(path, json.dumps(obj, indent=1, default=str) + "\n")


def export_all(out_dir: Path, L: Layout | None = None, env: dict | None = None, step: bool = False) -> dict:
    """Write a binary STL per printed part (header starting DRYRUN), STEP files if asked (first line DRYRUN) and the
    DRYRUN manifest into out_dir (already checked by resolve_out). Returns the manifest."""
    bd = _bd()
    L = layout() if L is None else L
    env = load_envelope() if env is None else env
    parts = build_parts(L)
    files = {}
    for name, part in parts.items():
        stl = out_dir / f"hifi_{name}.stl"
        bd.export_stl(part, str(stl))
        _stamp_stl(stl, name)
        files[name] = [stl.name]
        if step:
            tmp = out_dir / f"hifi_{name}.step.tmp"
            bd.export_step(part, str(tmp))
            text = tmp.read_text(encoding="utf-8", errors="replace")
            tmp.unlink()
            write_dryrun_text(out_dir / f"hifi_{name}.step", text)
            files[name].append(f"hifi_{name}.step")
    man = manifest(L, parts, env, files)
    write_dryrun_json(out_dir / "manifest.json", man)
    return man


# ---------------------------------------------------------------------------------------------- output path rules

class OutDirError(ValueError):
    """The output directory is missing or not allowed."""


def _repo_root() -> Path | None:
    if not (ARGLASSES / "CYCLE.md").exists():
        return None
    top = ARGLASSES.parent
    return top if (top / ".git").exists() else ARGLASSES


def forbidden_reason(path) -> str | None:
    """Why `path` may not receive output, or None if it may: never inside the repository checkout, never under a
    measurements/ directory (CYCLE.md: dry runs are not measurements)."""
    q = Path(path).expanduser().resolve()
    if "measurements" in q.parts:
        return f"{q} is under a measurements/ directory (only reviewed records go there, by hand)"
    root = _repo_root()
    if root is not None:
        try:
            q.relative_to(root)
            return f"{q} is inside the repository checkout {root}; write to a private directory instead"
        except ValueError:
            pass
    return None


def resolve_out(out, env: dict | None = None) -> Path:
    env = os.environ if env is None else env
    raw = out if out else env.get(ENV_OUT)
    if not raw:
        raise OutDirError(f"give --out DIR or set {ENV_OUT}")
    q = Path(raw).expanduser().resolve()
    why = forbidden_reason(q)
    if why:
        raise OutDirError(why)
    q.mkdir(parents=True, exist_ok=True)
    return q


# ------------------------------------------------------------------------------------------------------------ CLI

def _print_fit(rep: dict) -> None:
    print(f"goggle envelope: {rep['envelope_status']} ({rep['goggle']}); groups {', '.join(rep['groups'])}")
    for ax, a in rep["axes"].items():
        print(f"  {ax:3s} clearance {a['clearance_mm']:8.2f} mm  (needs >= {a['required_mm']})  "
              f"{a['verdict']:12s} binding: {a['binding_part']}")
    bad = [i for i in rep["internal"] if i["verdict"] != "OK"]
    for i in bad:
        print(f"  INTERNAL {i['pair']}: {i['verdict']} ({i['gap_mm']} mm)")
    print(f"verdict: {rep['verdict']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never inside the repository")
    ap.add_argument("--step", action="store_true", help="also write STEP files (first line DRYRUN: strip it with "
                                                        "tail -n +2 before opening)")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--envelope", help="an envelope file of goggle_envelope.yaml form (default: that file)")
    src.add_argument("--readings", help="a filled copy of goggle_readings_template.yaml (measure_goggle.md)")
    ap.add_argument("--fit-only", action="store_true", help="write only fit_report.json (no build123d needed)")
    ap.add_argument("--engine-spacing", type=float, help="engine spacing in the IPD slots (default 64 mm)")
    ap.add_argument("--user-ipd", type=float, help="lens-carrier spacing for this user (default 64 mm)")
    ap.add_argument("--world-lens-top-z", type=float,
                    help="cut the world lens flat at this height above the pupil line (designer option; default: "
                         "the full 54 x 45 mm lens of design.md section 7)")
    args = ap.parse_args(argv)
    try:
        out = resolve_out(args.out)
    except OutDirError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    try:
        if args.readings:
            env = readings_to_envelope(yaml.safe_load(Path(args.readings).read_text(encoding="utf-8")))
            write_dryrun_json(out / "goggle_envelope_from_readings.json", env)
        else:
            env = load_envelope(args.envelope)
        L = layout(ipd_set=args.engine_spacing, user_ipd=args.user_ipd, world_lens_top_z=args.world_lens_top_z)
    except (ValueError, OSError, yaml.YAMLError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    if args.fit_only:
        rep = fit_check(env, L)
        rep["minimum_interior"] = {"display": minimum_interior(L, ("display",), env),
                                   "display+driver": minimum_interior(L, ("display", "driver"), env),
                                   "all (design.md build step 2)": minimum_interior(L, GROUPS, env)}
        write_dryrun_json(out / "fit_report.json", rep)
        _print_fit(rep)
        print(f"wrote {out}/fit_report.json (DRYRUN)")
        return 0 if rep["go"] else 1
    man = export_all(out, L, env, step=args.step)
    for r in man["parts"]:
        print(f"{r['part']:20s} {r['volume_mm3']:10.1f} mm3  est {r['mass_g_estimate']:6.2f} g  "
              f"bbox {r['bbox_mm']['size']}")
    t = man["totals"]
    print(f"printed parts: est {t['printed_mass_g_estimate']} g (high {t['printed_mass_g_estimate_high']} g) vs the "
          f"{t['frame_mass_cap_g']['v']} g cap (ASSUMED, FM-2 weighs the print)")
    _print_fit(man["fit"])
    if man["solid_interferences"]:
        print("solid interferences: " + "; ".join(f"{i['pair']} {i['volume_mm3']} mm3"
                                                 for i in man["solid_interferences"]))
    print(f"wrote {out}/manifest.json (DRYRUN)")
    return 0 if man["fit"]["go"] else 1


if __name__ == "__main__":
    sys.exit(main())
