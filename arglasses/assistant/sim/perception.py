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

Step-report timing (backlog B-23). Published step recognisers report a step after it is complete: procedure step
recognition (PSR) counts a report before completion as a false positive and publishes the mean delay of its true
positives (data/perception-channels.yaml ...psr_delay_s). A true step_seen is emitted at s.end + delay + path latency,
for path fast and path vlm alike. step_delay() resolves the delay, with no literal in code, in this order:
  (i)   ai.channels.step.delay_s in the design (a {v, src} leaf). It must be >= 0: PSR counts a report before the
        step is complete as a false positive (IndustReal, https://arxiv.org/pdf/2310.17323v1#page=4 Eq. 5);
  (ii)  else the psr_delay_s spec of the data record cited by ai.channels.step.recall.src, read from the data file;
  (iii) else FALLBACK_STEP_DELAY_REF: STORM-PSR on IndustReal, the delay of the best-F1 published recogniser (F1 0.901,
        https://arxiv.org/pdf/2510.12385v1#page=14 Table 1) and the smallest psr_delay_s recorded in
        data/perception-channels.yaml. It is not the smallest published delay: lower-F1 variants publish 14.2-14.9 s
        (same Table 1, spatio-temporal stream; IndustReal Table 4 B1, https://arxiv.org/pdf/2310.17323v1#page=8), and
        the same method reports 88.6 s on MECCANO. No completion-to-report delay is published for a VLM step
        recogniser, so for a recall record without psr_delay_s this is a stand-in and its src is marked ASSUMED.
The published delays are means over true positives only, with no spread published, so the delay is a constant.
Spurious recognitions keep uniform times over the run and are drawn from their own generator (seeded by one draw of
the main stream at a fixed point), so with the same seed a change of step.fp_per_min changes nothing else.

Connected-tool ranges (B-23). A tool's range for a kind is the `<kind>_range` spec of the record the entry's `kinds.src`
cites. An optional `range: {<kind>: [lo, hi]}` on the connected_tools entry can narrow it but never widen it (the two
are intersected); the entry range is used alone only when the record has none. A kind with no range found gets no tool
credit: an unknown range cannot show that the value lies inside it. A tool covers a step only if the step's expected
value lies inside its range (otherwise the procedure needs another tool, and the connected one is not on the work), and
it then delivers a reading only if the true value lies inside it too. Otherwise the tool channel delivers nothing and
the reading falls back to the camera text path. tool_ranges() reports each range with its source (and the record's
UNVERIFIED tag, if any) in the sim output.
Which tools Perception uses (rule P14(b), cycles/c004/rule-review/P14.md): Perception.tool_kinds and .tool_ranges are
built only from the entries calc.metrics.connected_tools() counts (`entries`: a priced part line for the cited record in
the tier's bom.csv, a range covering a procedure value, a live interface on the record), and only for each counted
entry's covering kinds. An entry with no BOM line, a name-only entry, a second entry for a record already counted and
a counted entry's non-covering kind yield no tool reading; they stay in tool_ranges()' report. The module-level
tool_ranges() is unfiltered: calc.metrics.connected_tools calls it on a one-entry copy to decide what counts.

Summed latency subtrees (rule P14(a)): _sum_ms uses the one summand predicate is_summand (calc.metrics.is_summand, the
same object; a byte-equivalent local copy while calc.metrics has none). If any leaf under latency.fast or latency.vlm
is not a summand (a string, a quoted number included; a bool; a negative; NaN; inf), _sum_ms returns None and _lat()
takes its 1000 ms fallback.

Coverage is drawn once per event, as model.yaml defines it ("at the moment of use"): one in_view draw per object event,
shared by the label and its 2D code, and one in_view_display draw (or the step's own value.in_view) per value-display
event. Only the frame-level OCR or decode success then goes through k-of-n, and a misread needs the item in view.
Multiplying coverage into every frame and treating the frames as independent made a read with 0.85 coverage succeed
about 0.997 of the time. A read the 2D code alone would have confirmed is tagged channel 'barcode'.
"""
from __future__ import annotations

import math

import numpy as np

import calc.metrics as _metrics  # read-only: connected_tools (P14(b)) and is_summand (P14(a))
from calc.metrics import camera_ppd
from calc.params import ROOT as _ROOT
from calc.params import Params, load_bom
from calc.sources import DATA_SPEC, records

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
BG_READ_PER_MIN = MODEL["bg_read_per_min"]  # {setting: background label reads per minute}; live mode only (P4b 3)
# rule (iii) of step_delay(): the completion-to-report delay of the best-F1 published recogniser (STORM-PSR on
# IndustReal), read from the record at run time; ASSUMED for any recogniser whose record has no psr_delay_s
FALLBACK_STEP_DELAY_REF = "data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s"


def _record_spec(ref: str, key: str | None = None):
    """(value, 'data/<file>#<id>.<key>') of a record spec named by a data/ reference, or (None, None).
    `key` overrides the reference's own spec key; trailing text after the reference is ignored. A spec tag (e.g.
    UNVERIFIED) is appended to the reference, so the sim output keeps it."""
    m = DATA_SPEC.match((ref or "").strip().split()[0]) if (ref or "").strip() else None
    if not m:
        return None, None
    rec = records().get(f"{m.group(1)}#{m.group(2)}")
    key = key or m.group(3)
    if rec is None or not key:
        return None, None
    spec = (rec.get("specs") or {}).get(key)
    v = spec.get("v") if isinstance(spec, dict) else spec
    if v is None:
        return None, None
    tag = spec.get("tag") if isinstance(spec, dict) else None
    return v, f"data/{m.group(1)}#{m.group(2)}.{key}" + (f" ({tag})" if tag else "")


def step_delay(params: Params) -> tuple[float | None, str | None]:
    """(delay_s, src) from a step's completion to the recogniser's report; (None, None) without a step channel.
    Rules (i)-(iii) in the module docstring."""
    step = (params.raw.get("ai", {}).get("channels", {}) or {}).get("step")
    if step is None:
        return None, None
    d = step.get("delay_s") if isinstance(step, dict) else None
    if d is not None:
        src = d.get("src") if isinstance(d, dict) else None
        v = float(_v(d))
        if v < 0:
            raise ValueError("ai.channels.step.delay_s < 0: a step reported before it is complete is a false positive "
                             "(https://arxiv.org/pdf/2310.17323v1#page=4 Eq. 5)")
        return v, f"design ai.channels.step.delay_s ({src or 'ASSUMED: bare number in the design'})"
    rec = step.get("recall") if isinstance(step, dict) else None
    v, ref = _record_spec(rec.get("src") if isinstance(rec, dict) else None, "psr_delay_s")
    if v is not None:
        return float(v), f"{ref} (the record ai.channels.step.recall cites)"
    v, ref = _record_spec(FALLBACK_STEP_DELAY_REF)
    if v is None:
        raise RuntimeError(f"step delay: no design delay_s, no psr_delay_s on the recall record, and "
                           f"{FALLBACK_STEP_DELAY_REF} is missing or null")
    return float(v), (f"ASSUMED: {ref} as a stand-in (fallback: the record ai.channels.step.recall cites has no "
                      f"psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; "
                      f"STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports "
                      f"88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log")


def tool_ranges(params: Params) -> dict[str, list[dict]]:
    """kind -> one entry per connected tool covering it: {tool, range: [lo, hi] or None, src}. The record's range,
    narrowed (never widened) by an entry range; None = no range found, which gets no tool credit (module docstring)."""
    def _span(r):
        lo, hi = (float(x) for x in r)
        return [min(lo, hi), max(lo, hi)]

    out: dict[str, list[dict]] = {}
    for t in params.raw.get("connected_tools") or []:
        if not isinstance(t, dict):
            continue
        kinds_leaf = t.get("kinds", [])
        kinds_src = kinds_leaf.get("src") if isinstance(kinds_leaf, dict) else None
        explicit = _v(t.get("range")) or {}
        for kind in _v(kinds_leaf) or []:
            r, src = _record_spec(kinds_src, f"{kind}_range")
            r = _span(r) if r is not None else None
            if kind in explicit:
                e = _span(_v(explicit[kind]))
                s = explicit[kind].get("src") if isinstance(explicit[kind], dict) else None
                esrc = f"design connected_tools range.{kind} ({s or 'ASSUMED: bare range in the design'})"
                if r is None:
                    r, src = e, esrc
                else:  # an entry range can narrow the record's range, never widen it
                    lo, hi = max(e[0], r[0]), min(e[1], r[1])
                    r, src = [lo, hi], f"{esrc} within {src}" + ("" if lo <= hi else ": empty, nothing credited")
            if r is None:
                src = (f"none found (no range.{kind} on the entry, no {kind}_range spec on the record "
                       f"{kinds_src or '(no kinds.src)'}): not credited (camera text path)")
            out.setdefault(kind, []).append(dict(tool=t.get("ref_id") or t.get("name"), range=r, src=src))
    return out


_COUNTED: dict = {}  # cache of counted_tools(): (tier, entries, bom file, records) -> entries


def _bom_for(params: Params) -> tuple[list, tuple]:
    """The tier's bom.csv lines and a fingerprint of the file; no file (an in-memory tier): no lines, so no tool
    counts."""
    f = _ROOT / "designs" / str(params.tier) / "bom.csv"
    try:
        st = f.stat()
    except OSError:
        return [], (str(f), None)
    return load_bom(params.tier, f), (str(f), st.st_mtime_ns, st.st_size)


def counted_tools(params: Params) -> dict[int, set[str]]:
    """calc.metrics.connected_tools(params, bom)["entries"] for the tier's bom.csv: the index of each counted
    connected_tools entry -> its covering kinds (P14(b), module docstring). Cached on the entries' content, the BOM file
    and the data records, because Perception is built once per simulated run."""
    import calc.sources as _sources
    tools = params.raw.get("connected_tools") or []
    if not tools:
        return {}
    bom, bom_key = _bom_for(params)
    key = (str(params.tier), repr(tools), bom_key, id(_sources.records()))
    if key not in _COUNTED:
        if len(_COUNTED) > 64:
            _COUNTED.clear()
        entries = _metrics.connected_tools(params, bom)["entries"]
        _COUNTED[key] = {int(i): set(k) for i, k in entries.items()}
    return {i: set(k) for i, k in _COUNTED[key].items()}


def counted_tool_ranges(params: Params) -> tuple[set[str], dict[str, list]]:
    """(tool kinds, kind -> [range]) of the counted entries only, each for its covering kinds (P14(b)). The ranges are
    tool_ranges()' for that entry alone: the record's range, narrowed (never widened) by the entry's."""
    tools = params.raw.get("connected_tools") or []
    kinds: set[str] = set()
    ranges: dict[str, list] = {}
    for i, cover in sorted(counted_tools(params).items()):
        one = tool_ranges(Params(params.tier, {"connected_tools": [tools[i]]}, {}))
        for kind in sorted(cover):
            kinds.add(kind)
            ranges.setdefault(kind, []).extend(e["range"] for e in one.get(kind, []))
    return kinds, ranges


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def p_at_least(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def poisson_quantile(u: float, lam: float) -> int:
    """Smallest k with P(Poisson(lam) <= k) >= u (inverse CDF; terms in log space, so no underflow at large lam).
    Non-decreasing in lam for a fixed u, which keeps spurious events nested across a rate sweep."""
    if lam <= 0:
        return 0
    k, c = 0, math.exp(-lam)
    while c < u and k < lam + 50 * math.sqrt(lam) + 50:
        k += 1
        c += math.exp(k * math.log(lam) - lam - math.lgamma(k + 1))
    return k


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
        # counted connected_tools entries only, each for its covering kinds (P14(b), module docstring)
        self.tool_kinds, self.tool_ranges = counted_tool_ranges(params)
        self.step_delay_s, self.step_delay_src = step_delay(params)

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
    def _lat(self, path, rng=None):
        base = self.lat.get(path) or 1000.0
        return base / 1000 * float((self.rng if rng is None else rng).uniform(0.8, 1.25))

    def _t_in(self, s, a=0.2, b=0.7):
        return s.start + float(self.rng.uniform(a, b)) * max(s.end - s.start, 0.5)

    def _frames(self, name, default=5):
        return int(self.ch.get(name, {}).get("frames", default))

    def tool_reads(self, kind: str, value: float, expected: float | None = None) -> bool:
        """One connected tool covering this kind has a known range holding the true value and, if given, the step's
        expected value (a tool that cannot reach the specified value is not the tool on the step). No range: False."""
        if kind not in self.tool_kinds or "tool" not in self.ch:
            return False
        want = [value] if expected is None else [value, expected]
        return any(r is not None and all(r[0] <= x <= r[1] for x in want) for r in self.tool_ranges.get(kind, []))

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
            # step recogniser: reports the step after it is complete (module docstring, step-report timing)
            if "step" in self.ch and s.performed:
                c = self.ch["step"]
                if rng.random() < c.get("recall", 0.7):
                    tc = s.end + self.step_delay_s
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
                # the tool is on the step only if it reaches the expected value, and reads only inside its range;
                # otherwise the camera text path below (module docstring, connected-tool ranges)
                if self.tool_reads(v["kind"], s.value, v["expected"]):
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
        # spurious step recognitions anywhere in the run, from their own generator: the main stream gives one draw
        # here whatever fp_per_min is, so a change of fp_per_min leaves every other draw of the run (and of later runs)
        # unchanged (common random numbers). The Poisson count is the inverse CDF of one uniform, so it never falls
        # as fp_per_min rises, and each event's draws follow in a fixed order: the events at a lower rate are the
        # first events at a higher rate (nested), so a sweep of fp_per_min only ever adds spurious recognitions.
        if "step" in self.ch:
            c = self.ch["step"]
            frng = np.random.default_rng(int(rng.integers(2 ** 63)))
            for _ in range(poisson_quantile(float(frng.random()), c.get("fp_per_min", 0.05) * tr.duration / 60)):
                tc = float(frng.uniform(0, tr.duration))
                cur = next((i for i, s in enumerate(tr.steps) if s.start <= tc < s.end), 0)
                j = int(np.clip(cur + frng.integers(-2, 3), 0, len(tr.steps) - 1))
                out.append(Obs(tc + self._lat(c.get("path", "vlm"), frng), "step_seen", tr.steps[j].id, t_cap=tc,
                               channel="step-fp"))
        out.sort(key=lambda o: o.t)
        return out


def _v(x):
    return x["v"] if isinstance(x, dict) and "v" in x else x


def _vals(d):
    if not isinstance(d, dict):
        return {}
    return {k: _v(v) for k, v in d.items()}


def _is_summand_local(v) -> bool:
    """Byte-equivalent copy of calc.metrics.is_summand (P14(a)), used only while calc.metrics has none."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


# P14(a): one summand predicate for calc's summed subtrees and _sum_ms; the calc object itself when it exists
is_summand = getattr(_metrics, "is_summand", None) or _is_summand_local


def _sum_ms(p: Params, prefix: str):
    """Sum of a summed latency subtree in ms. None, so _lat() takes its 1000 ms fallback, if the subtree is empty or any
    leaf under it is not a summand (P14(a), module docstring)."""
    leaves = list(p.subtree(prefix).values())
    if not leaves or not all(is_summand(l.v) for l in leaves):
        return None
    return sum(float(l.v) for l in leaves)
