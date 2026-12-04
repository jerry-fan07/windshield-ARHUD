"""Derive the scored metrics of a design from its params.yaml and bom.csv.

Each function returns (value, how) where `how` is a one-line derivation the scorecard prints next to the number. A
metric whose inputs are missing returns (None, reason) and scores zero, so a gap in the design shows up as a gap in
the score rather than as a silent default.

params.yaml keys read here (see designs/README.md for the full schema):
  display.res_h_px, display.fov_h_deg, display.fov_v_deg (or display.fov_diag_deg), display.luminance_eye_nits,
  display.transmittance, display.dimming_min_transmittance, display.virtual_image_m, display.binocular
  camera.res_h_px, camera.hfov_deg, camera.af, camera.min_focus_mm, camera.exposure_ms
  tracking.mode (head_locked | world_3dof | world_6dof), tracking.pose_err_deg, tracking.calib_err_deg,
  tracking.motion_to_photon_ms, tracking.prediction_residual
  latency.fast.* and latency.vlm.* (component times in ms, summed)
  mass.head.* (g, summed), power.items.* (W, summed), power.battery_wh, power.hot_swap
  audio.asr_noise_dba, connected_tools (list), ai.offline_capable
  safety.z87, safety.cleanable, safety.ip_code, safety.retained
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from .params import ROOT, BomLine, Params, out_dir


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fov_diag(p: Params):
    d = _num(p.get("display.fov_diag_deg"))
    h, v = _num(p.get("display.fov_h_deg")), _num(p.get("display.fov_v_deg"))
    if h and v:
        # angular diagonal of a rectangular field (tangent space), not sqrt(h^2+v^2) of angles
        th, tv = math.tan(math.radians(h / 2)), math.tan(math.radians(v / 2))
        dd = 2 * math.degrees(math.atan(math.hypot(th, tv)))
        return dd, f"from {h:g}x{v:g} deg"
    if d:
        return d, "published diagonal"
    return None, "no display FOV"


def fov_h(p: Params):
    h = _num(p.get("display.fov_h_deg"))
    if h:
        return h
    d = _num(p.get("display.fov_diag_deg"))
    rh, rv = _num(p.get("display.res_h_px")), _num(p.get("display.res_v_px"))
    if d and rh and rv:
        # split the diagonal by the pixel aspect in tangent space
        t = math.tan(math.radians(d / 2))
        k = rh / math.hypot(rh, rv)
        return 2 * math.degrees(math.atan(t * k))
    return None


def display_ppd(p: Params):
    rh, h = _num(p.get("display.res_h_px")), fov_h(p)
    if rh and h:
        return rh / h, f"{rh:g} px / {h:.1f} deg"
    return None, "need display.res_h_px and FOV"


def _contrast(p: Params, bg: float, dimmed: bool):
    L = _num(p.get("display.luminance_eye_nits"))
    T = _num(p.get("display.transmittance"))
    if dimmed:
        Td = _num(p.get("display.dimming_min_transmittance"))
        if Td is not None:
            T = Td
    if L is None or T is None:
        return None, "need display.luminance_eye_nits and transmittance"
    cr = 1 + L / (bg * T)
    return cr, f"1 + {L:g} / ({bg:g} x {T:.2f})"


def cr_lab(p, ref):
    return _contrast(p, ref["bg_lab_cdm2"], dimmed=False)


def cr_ramp(p, ref):
    return _contrast(p, ref["bg_ramp_cdm2"], dimmed=True)


def transmittance(p):
    T = _num(p.get("display.transmittance"))
    return (T, "clear state") if T is not None else (None, "missing")


def focus_mismatch(p, ref):
    vid = _num(p.get("display.virtual_image_m"))
    if not vid:
        return None, "need display.virtual_image_m"
    wd = ref["working_distance_m"]
    return abs(1 / vid - 1 / wd), f"|1/{vid:g} - 1/{wd:g}| D"


def registration_err(p, ref):
    mode = p.get("tracking.mode", "head_locked")
    if mode != "world_6dof":
        return None, f"tracking.mode={mode}: no world-locked registration"
    pose = _num(p.get("tracking.pose_err_deg")) or 0.0
    cal = _num(p.get("tracking.calib_err_deg")) or 0.0
    mtp = _num(p.get("tracking.motion_to_photon_ms"))
    resid = _num(p.get("tracking.prediction_residual"))
    if mtp is None or resid is None:
        return None, "need motion_to_photon_ms and prediction_residual"
    lag = ref["head_rate_dps"] * mtp / 1000 * resid
    e = math.sqrt(pose ** 2 + cal ** 2 + lag ** 2)
    return e, f"rss(pose {pose:g}, calib {cal:g}, lag {ref['head_rate_dps']}dps x {mtp:g}ms x {resid:g})"


def camera_ppd(p: Params):
    rh, hf = _num(p.get("camera.res_h_px")), _num(p.get("camera.hfov_deg"))
    return rh / hf if rh and hf else None


def char_px(p, char_mm, dist_mm):
    cppd = camera_ppd(p)
    if not cppd:
        return None
    deg = math.degrees(2 * math.atan(char_mm / 2 / dist_mm))
    return deg * cppd


def label_px(p, ref):
    v = char_px(p, ref["label_char_mm"], ref["label_distance_mm"])
    if v is None:
        return None, "need camera.res_h_px and hfov_deg"
    return v, f"{ref['label_char_mm']} mm at {ref['label_distance_mm']} mm x {camera_ppd(p):.1f} px/deg"


def camera_near_focus_ok(p, ref):
    af = p.get("camera.af")
    mf = _num(p.get("camera.min_focus_mm"))
    if mf is None:
        return False, "camera.min_focus_mm unknown"
    ok = mf <= 350 and (bool(af) or mf <= 350)
    return ok, f"af={af}, min focus {mf:g} mm"


def blur_frac(p, ref):
    exp = _num(p.get("camera.exposure_ms"))
    cppd = camera_ppd(p)
    lp = char_px(p, ref["label_char_mm"], ref["label_distance_mm"])
    if exp is None or not cppd or not lp:
        return None, "need camera.exposure_ms"
    b = ref["read_head_rate_dps"] * exp / 1000 * cppd
    return b / lp, f"{ref['read_head_rate_dps']} dps x {exp:g} ms x {cppd:.1f} px/deg = {b:.1f} px / {lp:.1f} px char"


def _sum_tree(p: Params, prefix: str):
    items = p.subtree(prefix)
    vals = [(k, _num(l.v)) for k, l in items.items()]
    vals = [(k, v) for k, v in vals if v is not None]
    if not vals:
        return None, f"no {prefix} items"
    return sum(v for _, v in vals), " + ".join(f"{k} {v:g}" for k, v in vals)


def latency(p, which):
    return _sum_tree(p, f"latency.{which}")


def head_mass(p):
    return _sum_tree(p, "mass.head")


def runtime(p):
    wh = _num(p.get("power.battery_wh"))
    pw, how = _sum_tree(p, "power.items")
    eff = _num(p.get("power.conversion_eff")) or 0.85
    if wh is None or pw is None:
        return None, "need power.battery_wh and power.items"
    return wh * eff / pw, f"{wh:g} Wh x {eff:g} / {pw:.2f} W"


def bom_total(bom: list[BomLine]):
    t = sum(b.total for b in bom)
    owned = sum(b.total for b in bom if b.owned)
    return t, f"{len(bom)} lines; {owned:,.0f} of it already owned"


def sim_metric(tier: str, key: str):
    f = out_dir() / f"sim_{tier}.json"
    if not f.exists():
        return None, "no simulator result (run python3 -m assistant.sim.run)"
    d = json.loads(f.read_text())
    v = d.get("summary", {}).get(key)
    return v, f"simulator, {d.get('summary', {}).get('runs', '?')} runs, seed {d.get('seed')}"


def compute_all(p: Params, bom: list[BomLine], ref: dict) -> dict[str, tuple]:
    """All metrics for one design: name -> (value, derivation)."""
    m = {
        "bom_total_usd": bom_total(bom),
        "fov_diag_deg": fov_diag(p),
        "display_ppd": display_ppd(p),
        "cr_lab": cr_lab(p, ref),
        "cr_ramp": cr_ramp(p, ref),
        "transmittance": transmittance(p),
        "focus_mismatch_d": focus_mismatch(p, ref),
        "registration_err_deg": registration_err(p, ref),
        "label_px": label_px(p, ref),
        "camera_near_focus_ok": camera_near_focus_ok(p, ref),
        "blur_frac": blur_frac(p, ref),
        "asr_noise_dba": (_num(p.get("audio.asr_noise_dba")), "design value"),
        "connected_tool_count": (len(p.raw.get("connected_tools") or []), "connected_tools list"),
        "latency_fast_ms": latency(p, "fast"),
        "latency_vlm_ms": latency(p, "vlm"),
        "offline_capable": (bool(p.get("ai.offline_capable", False)), "design value"),
        "head_mass_g": head_mass(p),
        "runtime_h": runtime(p),
        "hot_swap": (bool(p.get("power.hot_swap", False)), "design value"),
        "z87": (bool(p.get("safety.z87", False)), "design value"),
        "cleanable": (bool(p.get("safety.cleanable", False)), "design value"),
        "ip_code": (_num(p.get("safety.ip_code")) or 0, "design value"),
        "retained": (bool(p.get("safety.retained", False)), "design value"),
    }
    for k in ("recall", "caught_before_commit", "fa_per_hour", "asks_per_hour", "prevented", "protected"):
        m[f"sim_{k}"] = sim_metric(p.tier, k)
    return m


# Which params feed each metric: the scorer weights a metric's credit by the evidence grade of these inputs.
INPUTS = {
    "fov_diag_deg": ["display.fov_"],
    "display_ppd": ["display.res_h_px", "display.fov_"],
    "cr_lab": ["display.luminance_eye_nits", "display.transmittance"],
    "cr_ramp": ["display.luminance_eye_nits", "display.transmittance", "display.dimming_min_transmittance"],
    "transmittance": ["display.transmittance"],
    "focus_mismatch_d": ["display.virtual_image_m"],
    "registration_err_deg": ["tracking."],
    "label_px": ["camera.res_h_px", "camera.hfov_deg"],
    "camera_near_focus_ok": ["camera.af", "camera.min_focus_mm"],
    "blur_frac": ["camera.exposure_ms", "camera.res_h_px", "camera.hfov_deg"],
    "asr_noise_dba": ["audio.asr_noise_dba"],
    "connected_tool_count": ["connected_tools"],
    "latency_fast_ms": ["latency.fast."],
    "latency_vlm_ms": ["latency.vlm."],
    "offline_capable": ["ai.offline_capable"],
    "head_mass_g": ["mass.head."],
    "runtime_h": ["power."],
    "hot_swap": ["power.hot_swap"],
    "z87": ["safety.z87"],
    "cleanable": ["safety.cleanable"],
    "ip_code": ["safety.ip_code"],
    "retained": ["safety.retained"],
}
SIM_INPUTS = ["ai.channels.", "camera.", "latency.", "audio.asr_noise_dba"]
CONF_FLOOR = 0.25  # credit multiplier for a metric whose inputs are all ASSUMED


def input_grade(p: Params, prefixes: list[str]) -> float | None:
    from .sources import leaf_grade
    leaves = [l for k, l in p.leaves.items() if any(k.startswith(x) for x in prefixes)]
    leaves = [l for l in leaves if not isinstance(l.v, str) or l.src]  # model names etc. are not evidence
    if not leaves:
        return None
    return sum(leaf_grade(l)[0] for l in leaves) / len(leaves)


def bom_grade(bom: list[BomLine]) -> float:
    if not bom:
        return 0.0
    tot = sum(b.total for b in bom) or 1.0
    from .sources import check
    g = 0.0
    for b in bom:
        src = b.source.strip()
        w, _ = check(src.split()[0] if src else "", b.unit_usd)
        g += w * b.total
    return g / tot


def sim_model_grade() -> float:
    import yaml
    d = yaml.safe_load((ROOT / "assistant" / "sim" / "model.yaml").read_text())
    from .params import Leaf
    from .sources import leaf_grade
    leaves = [Leaf(k, v["v"], v.get("src"), v.get("tag")) for k, v in d.items() if k != "inject_p"]
    return sum(leaf_grade(l)[0] for l in leaves) / len(leaves)


def confidence(metric: str, p: Params, bom: list[BomLine]) -> tuple[float, float]:
    """(multiplier, grade). multiplier = floor + (1 - floor) x grade."""
    if metric == "bom_total_usd":
        g = bom_grade(bom)
    elif metric.startswith("sim_"):
        gi = input_grade(p, SIM_INPUTS)
        g = 0.5 * (gi or 0.0) + 0.5 * sim_model_grade()
    else:
        g = input_grade(p, INPUTS.get(metric, []))
        if g is None:
            g = 1.0 if metric == "connected_tool_count" else 0.0
    return CONF_FLOOR + (1 - CONF_FLOOR) * g, g
