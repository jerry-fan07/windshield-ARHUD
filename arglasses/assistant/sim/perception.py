"""Simulated perception: turns a ground-truth trace into the observations a given hardware design would produce.

Every probability here is computed from the design's params.yaml (camera resolving power, focus, blur, which channels
exist) or comes from the design's `ai.channels` block, which must cite its source. The constants below are the
model's own assumptions and are listed in assistant/README.md for the red team to attack.

Channels:
  text     label / display OCR, per-frame success from character pixel height, focus and motion blur
  barcode  2D code on the item, per-frame success from pixels per module
  tool     connected instrument (BLE torque wrench, connected pipette, balance) for the value kinds it covers
  step     step recogniser (VLM or action model): recall and spurious recognitions per minute
  voice    the person says "next" at step boundaries; reliability depends on noise vs the design's ASR limit
  well     tip-over-well localisation on a plate, Gaussian error sigma_mm
  zone     aseptic-zone breach detector: recall and false triggers per minute
  count    counting items at a gate (fasteners, tools)
  detail   fine visual check (gasket, cotter pin, safety wire), success from feature pixel size
A reading is emitted only when k of the n frames in the step agree (k = ai.policy.k_confirm, n = channel frames).

Coverage is drawn once per event, as model.yaml defines it ("at the moment of use"): one in_view draw per object event,
shared by the label and its 2D code, and one in_view_display draw (or the step's own value.in_view) per value-display
event. Only the frame-level OCR or decode success then goes through k-of-n, and a misread needs the item in view.
Multiplying coverage into every frame and treating the frames as independent made a read with 0.85 coverage succeed
about 0.997 of the time. A read the 2D code alone would have confirmed is tagged channel 'barcode'.
"""
from __future__ import annotations

import math

import numpy as np

from calc.metrics import camera_ppd
from calc.params import Params

from ..events import Obs
from ..procedure import Procedure
from .trace import Trace

# Model constants live in model.yaml with their sources; loaded once.
import yaml as _yaml
from pathlib import Path as _Path

MODEL = {k: v["v"] for k, v in _yaml.safe_load((_Path(__file__).parent / "model.yaml").read_text()).items()}
F_STILL = MODEL["f_still"]
IN_VIEW = MODEL["in_view"]
IN_VIEW_DISPLAY = MODEL["in_view_display"]
ASSOC_ERR = MODEL["assoc_err"]
BLUR_FRAC_MAX = MODEL["blur_frac_max"]
DEFOCUS_PX_FACTOR = MODEL["defocus_px_factor"]
MISREAD_BASE = MODEL["misread_base"]
VOICE_LATENCY_S = MODEL["voice_latency_s"]
ASR_OK_IN_SPEC = MODEL["asr_ok_in_spec"]
ASR_OK_OVER_SPEC = MODEL["asr_ok_over_spec"]
OCR_W = MODEL["ocr_logistic_width_px"]
BARCODE_PPM = MODEL["barcode_min_ppm"]


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def p_at_least(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


class Perception:
    def __init__(self, params: Params, ref: dict, proc: Procedure, rng: np.random.Generator):
        self.P, self.ref, self.proc, self.rng = params, ref, proc, rng
        ch = params.raw.get("ai", {}).get("channels", {}) or {}
        self.ch = {k: _vals(v) for k, v in ch.items()}
        pol = params.raw.get("ai", {}).get("policy", {}) or {}
        self.k = int(_v(pol.get("k_confirm", 2)))
        self.cppd = camera_ppd(params) or 0.0
        mf = params.get("camera.min_focus_mm")
        self.min_focus = float(mf) if mf is not None else 1e9
        self.exp_ms = float(params.get("camera.exposure_ms") or 10.0)
        self.lat = {"fast": _sum_ms(params, "latency.fast"), "vlm": _sum_ms(params, "latency.vlm")}
        asr = params.get("audio.asr_noise_dba")
        self.asr_ok = ASR_OK_IN_SPEC if (asr is not None and proc.noise_dba <= float(asr)) else ASR_OK_OVER_SPEC
        self.tool_kinds = set()
        for t in params.raw.get("connected_tools") or []:
            self.tool_kinds |= set(_v(t.get("kinds", [])) if isinstance(t, dict) else [])

    # -------------------------------------------------------------- per-frame models
    def _px(self, size_mm, dist_mm):
        deg = math.degrees(2 * math.atan(size_mm / 2 / dist_mm))
        px = deg * self.cppd
        if dist_mm < self.min_focus:
            px *= DEFOCUS_PX_FACTOR
        return px

    def p_text_frame(self, char_mm, dist_mm):
        """(OCR success, misread) per frame, given the text is in the camera field (coverage is drawn per event)."""
        if "text" not in self.ch:
            return 0.0, 0.0
        px = self._px(char_mm, dist_mm)
        q = sigmoid((px - self.ref["ocr_min_px"]) / OCR_W)
        blur = self.ref["read_head_rate_dps"] * self.exp_ms / 1000 * self.cppd
        moving_ok = 1.0 if blur < BLUR_FRAC_MAX * px else 0.2
        p = F_STILL * q + (1 - F_STILL) * q * moving_ok
        mis = 0.02 * (1 - q) + MISREAD_BASE
        return p, mis

    def p_barcode_frame(self, module_mm, dist_mm):
        """2D-code decode success per frame, given the code is in the camera field (coverage is drawn per event)."""
        if "barcode" not in self.ch:
            return 0.0
        ppm = self._px(module_mm, dist_mm)
        return sigmoid((ppm - BARCODE_PPM) / 0.4)

    def p_detail(self, size_mm, dist_mm):
        if "detail" not in self.ch:
            return 0.0
        px = self._px(size_mm, dist_mm)
        return IN_VIEW * sigmoid((px - self.ch["detail"].get("min_px", 12)) / 3.0)

    # -------------------------------------------------------------- helpers
    def _lat(self, path):
        base = self.lat.get(path) or 1000.0
        return base / 1000 * float(self.rng.uniform(0.8, 1.25))

    def _t_in(self, s, a=0.2, b=0.7):
        return s.start + float(self.rng.uniform(a, b)) * max(s.end - s.start, 0.5)

    def _frames(self, name, default=5):
        return int(self.ch.get(name, {}).get("frames", default))

    # -------------------------------------------------------------- main
    def observe(self, tr: Trace) -> list[Obs]:
        out: list[Obs] = []
        rng, k = self.rng, self.k
        for s in tr.steps:
            st = self.proc.step(s.id)
            # voice "next" at the step boundary (the UI moves even if the action is then skipped)
            if "voice" in self.ch:
                if rng.random() < self.ch["voice"].get("compliance", 0.85) * self.asr_ok:
                    out.append(Obs(s.start + VOICE_LATENCY_S, "step_start", s.id, t_cap=s.start, channel="voice"))
            # step recogniser
            if "step" in self.ch and s.performed:
                c = self.ch["step"]
                if rng.random() < c.get("recall", 0.7):
                    tc = self._t_in(s, 0.3, 0.9)
                    out.append(Obs(tc + self._lat(c.get("path", "vlm")), "step_seen", s.id, t_cap=tc, channel="step"))
            if not s.performed:
                continue
            # the item in hand
            if st.object:
                o = st.object
                pt, mis = self.p_text_frame(o.get("char_mm", self.ref["label_char_mm"]),
                                            o.get("dist_mm", self.ref["label_distance_mm"]))
                pb = self.p_barcode_frame(o.get("module_mm", 0.3), o.get("dist_mm", self.ref["label_distance_mm"])) \
                    if o.get("barcode") else 0.0
                if rng.random() < IN_VIEW:  # one coverage draw per object event, shared by the label and its code
                    p = 1 - (1 - pt) * (1 - pb)
                    n = self._frames("text")
                    u = rng.random()
                    if u < p_at_least(k, n, p):
                        # the share of reads the code alone would have confirmed is tagged 'barcode' (same draw u)
                        chan = "barcode" if u < p_at_least(k, n, pb) else "text"
                        tc = self._t_in(s)
                        assoc = self.ch["text"].get("association_err", ASSOC_ERR) if "text" in self.ch else ASSOC_ERR
                        label = s.object_label if rng.random() >= assoc else "NEIGHBOUR ITEM"
                        out.append(Obs(tc + self._lat("fast"), "object", s.id, {"label": label}, tc, chan))
                    elif rng.random() < 0.5 * p_at_least(k, n, mis):
                        tc = self._t_in(s)
                        out.append(Obs(tc + self._lat("fast"), "object", s.id, {"label": "MISREAD"}, tc, "text"))
            # the set value
            if st.value:
                v = st.value
                if v["kind"] in self.tool_kinds and "tool" in self.ch:
                    if rng.random() < self.ch["tool"].get("p", 0.98):
                        tc = self._t_in(s, 0.5, 0.95)
                        out.append(Obs(tc + self._lat("fast"), "value", s.id, {"kind": v["kind"], "value": s.value},
                                       tc, "tool"))
                else:
                    pt, mis = self.p_text_frame(v.get("char_mm", self.ref["digit_char_mm"]),
                                                v.get("dist_mm", self.ref["digit_distance_mm"]))
                    n = self._frames("text")
                    if rng.random() < float(_v(v.get("in_view", IN_VIEW_DISPLAY))):  # one draw per display event
                        if rng.random() < p_at_least(k, n, pt):
                            tc = self._t_in(s)
                            out.append(Obs(tc + self._lat("fast"), "value", s.id,
                                           {"kind": v["kind"], "value": s.value}, tc, "text"))
                        elif rng.random() < 0.5 * p_at_least(k, n, mis):
                            tc = self._t_in(s)
                            bogus = v["expected"] * float(rng.choice([0.1, 10.0, 0.5, 2.0]))
                            out.append(Obs(tc + self._lat("fast"), "value", s.id,
                                           {"kind": v["kind"], "value": bogus}, tc, "text"))
            # plate wells
            if st.wells and "well" in self.ch:
                sigma = self.ch["well"].get("sigma_mm", 2.5)
                half = self.ref["well_pitch_mm"] / 2
                pc1 = math.erf(half / (sigma * math.sqrt(2))) ** 2  # per frame, both axes inside
                n = self._frames("well", 3)
                p_ok = p_at_least(k, n, pc1)
                p_wrong = 0.5 * p_at_least(k, n, 1 - pc1)
                span = max(s.end - s.start, 1.0)
                for idx, (actual, expected) in enumerate(s.wells):
                    tc = s.start + span * (idx + 0.5) / len(s.wells)
                    r = rng.random()
                    if r < p_ok:
                        seen = actual
                    elif r < p_ok + p_wrong:
                        seen = actual + 1 if actual + 1 != expected else actual - 1
                    else:
                        continue
                    out.append(Obs(tc + self._lat("fast"), "well", s.id, {"well": seen, "expected": expected}, tc,
                                   "well"))
            # aseptic zone
            if st.zone and "zone" in self.ch:
                c = self.ch["zone"]
                for b in s.breaches:
                    if rng.random() < c.get("recall", 0.6):
                        out.append(Obs(b + self._lat("fast"), "zone_breach", s.id, {}, b, "zone"))
                minutes = (s.end - s.start) / 60
                for _ in range(rng.poisson(c.get("fp_per_min", 0.02) * minutes)):
                    tc = self._t_in(s, 0, 1)
                    out.append(Obs(tc + self._lat("fast"), "zone_breach", s.id, {}, tc, "zone"))
            # counts
            if st.count and "count" in self.ch:
                c = self.ch["count"]
                p = IN_VIEW * sigmoid((self._px(st.count.get("size_mm", 6), st.count.get("dist_mm", 600))
                                       - c.get("min_px", 15)) / 3.0)
                tc = self._t_in(s, 0.8, 1.0)
                if rng.random() < p:
                    out.append(Obs(tc + self._lat("vlm"), "count", s.id, {"n": s.count}, tc, "count"))
                elif rng.random() < c.get("fp", 0.03):
                    wrong = st.count["expected"] + int(rng.choice([-1, 1]))
                    out.append(Obs(tc + self._lat("vlm"), "count", s.id, {"n": wrong}, tc, "count"))
            # fine details
            if st.detail and "detail" in self.ch:
                d = st.detail
                p = self.p_detail(d.get("size_mm", 1.0), d.get("dist_mm", 500))
                tc = self._t_in(s, 0.6, 1.0)
                if rng.random() < p:
                    out.append(Obs(tc + self._lat("vlm"), "detail", s.id, {"ok": s.detail_ok}, tc, "detail"))
                elif s.detail_ok and rng.random() < self.ch["detail"].get("fp", 0.02):
                    out.append(Obs(tc + self._lat("vlm"), "detail", s.id, {"ok": False}, tc, "detail"))
        # spurious step recognitions anywhere in the run
        if "step" in self.ch:
            c = self.ch["step"]
            for _ in range(rng.poisson(c.get("fp_per_min", 0.05) * tr.duration / 60)):
                tc = float(rng.uniform(0, tr.duration))
                cur = next((i for i, s in enumerate(tr.steps) if s.start <= tc < s.end), 0)
                j = int(np.clip(cur + rng.integers(-2, 3), 0, len(tr.steps) - 1))
                out.append(Obs(tc + self._lat(c.get("path", "vlm")), "step_seen", tr.steps[j].id, t_cap=tc,
                               channel="step-fp"))
        out.sort(key=lambda o: o.t)
        return out


def _v(x):
    return x["v"] if isinstance(x, dict) and "v" in x else x


def _vals(d):
    if not isinstance(d, dict):
        return {}
    return {k: _v(v) for k, v in d.items()}


def _sum_ms(p: Params, prefix: str):
    vals = [float(l.v) for l in p.subtree(prefix).values() if isinstance(l.v, (int, float))]
    return sum(vals) if vals else None
