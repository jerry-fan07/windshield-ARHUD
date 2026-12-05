"""Derive the scored metrics of a design from its params.yaml and bom.csv, and grade the evidence behind each.

    python3 -m calc.metrics                  # per tier: evidence over the read sets, and the unread leaves

Each metric function returns (value, how) where `how` is a one-line derivation the scorecard prints next to the number.
A metric whose inputs are missing returns (None, reason) and scores zero, so a gap in the design shows up as a gap in
the score rather than as a silent default.

Evidence (cycles/c003/rule-review/P11.md (a)). READS gives each calc metric the exact set of dotted params paths its
code reads; assistant/sim/reads.py SIM_READS gives the one set the simulated metrics share. `.*` (a summed subtree) is
used only for latency.fast, latency.vlm, mass.head and power.items. A metric's evidence grade is the mean leaf grade
(calc.sources.leaf_grade) over its set; the scorecard evidence % is the mean over the union of all sets (evidence());
a string leaf with no src stays out. A leaf in no set changes neither score nor evidence (unread_leaves()). Each entry
says what the code does when a design omits the path:
  LIT(x)     the code substitutes the literal x: the omitted path enters at grade 0, as if the design had written the
             bare number (a string literal stays out, as a string leaf with no src does)
  MODEL(k)   the code falls back to assistant/sim/model.yaml key k: the omitted path takes that leaf's grade
  DATA       ai.channels.step.delay_s: the grade of the data record spec step_delay() falls back to (0 for its
             ASSUMED stand-in)
  NONE       no substitute (another branch, or the metric is None): an omitted path enters nothing
  LABEL      read only as a label (a connected tool's ref_id or name): never graded
A guard limits an entry to designs whose values make the code reach the read (CHANNEL(name): the design has
ai.channels.<name>; MODE: tracking.mode is world_6dof; UNSET(path): the path is missing or zero). calc/test_read_sets.py
checks every set against the code both ways with recording proxies.
Summed subtrees (cycles/c004/rule-review/P13.md): each S in SUBTREES enters every set that declares `S.*`, and the
evidence union, as ONE entry keyed `S.*` with the value-weighted grade g_S = sum(w_i g_i) / sum(w_i) over its numeric
leaves (summands), w_i = v_i when g_i > 0 and max(v_i, SUBTREE_FLOOR x T) when g_i = 0, T = sum(v_i); any negative
summand, or T = 0, gives g_S = 0 (_subtree_entries). A sourced 0 weighs 0 and cannot raise g_S; an ASSUMED 0 weighs
SUBTREE_FLOOR x T and lowers it. An S with no summand takes its declared fallback. The connected_tools[i] leaves of an
entry P11 (b) does not count (or a second entry for an already counted record), and a counted entry's range.<kind> for a
kind whose range covers no procedure value, stay out of every set (None; graded(), P14(b): the simulator builds its tool
ranges from connected_tools()["entries"] only, so it does not read them).

R-SNS-5 (P11 (b), P10 §6): connected_tools() counts distinct cited records; R-BUD-1 (P10): part lines only, with an
unscored landed estimate; R-SAF-1 (P5, P12): z87().

params.yaml keys read here (see designs/README.md for the full schema): the READS sets below.
"""
from __future__ import annotations

import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

from .params import ROOT, BomLine, Params, out_dir

# ---------------------------------------------------------------------------------------------------------------------
# what the code does when a design omits a declared path (module docstring)

NONE = ("none", None)
DATA = ("data", None)
LABEL = ("label", None)


def LIT(x):
    return ("lit", x)


def MODEL(key: str):
    return ("model", key)


def CHANNEL(name: str):
    return ("channel", name)


MODE_6DOF = ("mode", "world_6dof")


def UNSET(path: str):
    return ("unset", path)


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _v(x):
    return x["v"] if isinstance(x, dict) and "v" in x else x


# ---------------------------------------------------------------------------------------------------------------------
# display, camera, tracking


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


def is_summand(v) -> bool:
    """P14(a) (cycles/c004/rule-review/P14.md): the one summand predicate of the summed subtrees (SUBTREES), shared by
    _sum_tree, _subtree_entries and assistant/sim/perception._sum_ms: an int or float, not a bool, finite and >= 0. A
    string (a quoted number included), a bool, None, a negative, NaN or inf is not a summand."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def _sum_tree(p: Params, prefix: str):
    """The sum of a summed subtree. P14(a): if any leaf under it is not a summand (is_summand), the metric fails loudly
    (None, which credits 0) and calc.sources reports an ERROR naming the leaf."""
    items = p.subtree(prefix)
    bad = [k for k, l in items.items() if not is_summand(l.v)]
    if bad:
        return None, f"{prefix}.{bad[0]} = {items[bad[0]].v!r} is not a summand (a finite number >= 0; P14(a))"
    if not items:
        return None, f"no {prefix} items"
    return sum(float(l.v) for l in items.values()), " + ".join(f"{k} {l.v:g}" for k, l in items.items())


def latency(p, which):
    return _sum_tree(p, f"latency.{which}")


def head_mass(p):
    return _sum_tree(p, "mass.head")


def runtime(p):
    wh = _num(p.get("power.battery_wh"))
    pw, how = _sum_tree(p, "power.items")
    eff = _num(p.get("power.conversion_eff")) or 0.85
    if wh is None or pw is None:
        return None, "need power.battery_wh and power.items" + (f" ({how})" if pw is None else "")
    if pw <= 0:  # P13 allows a total of 0 (g_S = 0); a runtime over 0 W is not a number, so the metric fails
        return None, "need a positive power.items sum (it is 0 W)"
    return wh * eff / pw, f"{wh:g} Wh x {eff:g} / {pw:.2f} W"


# ---------------------------------------------------------------------------------------------------------------------
# BOM (cycles/c003/rule-review/P10.md): R-BUD-1 counts part lines only; landed estimate printed, never scored

BOM_KINDS = ("part", "shipping", "tool")


def _bom_id(ref_id: str) -> str:
    """A bom.csv ref_id names a data record: 'lofi-parts.yaml#mcr-safety-og110af' (LoFi) or 'uvex-stealth-otg-s3970hs'
    (HiFi). The record id is the part after '#'."""
    return (ref_id or "").strip().split("#")[-1]


def _data_ids(text) -> set[str]:
    """Record ids of every data/<file>.yaml#<id>[.<key>] reference in a src text (trailing punctuation dropped)."""
    from .sources import DATA_SPEC
    out = set()
    for tok in str(text or "").split():
        m = DATA_SPEC.match(tok.strip("()[],;'\""))
        if m:
            out.add(m.group(2))
    return out


def _tool_ids(p: Params | None) -> set[str]:
    """Record ids the design names, which no bom.csv line can carry out of the budget as a tool (P10 §5: a tool is not
    named in params.yaml, connected_tools or the simulator): a connected_tools entry's ref_id and kinds.src id, and every
    data/ record id any params src cites."""
    out: set[str] = set()
    if p is None:
        return out
    for t in p.raw.get("connected_tools") or []:
        if not isinstance(t, dict):
            continue
        if t.get("ref_id"):
            out.add(_bom_id(str(t.get("ref_id"))))
        kl = t.get("kinds")
        out |= _data_ids(kl.get("src") if isinstance(kl, dict) else None)
    for leaf in p.leaves.values():
        out |= _data_ids(leaf.src)
    return out


def bom_kind(b: BomLine, tool_ids: set[str] = frozenset()) -> str:
    """The kind a line counts as. P10 §3: part (an empty kind), shipping or tool. Every line the kind lint reports as an
    ERROR (calc.sources.bom_kind_errors, B-75, cycle 4) still counts as a part, so no line leaves the budget by a typo
    or a misfiled kind: an unknown kind, a head-worn shipping or tool line, and a tool line whose record params.yaml
    names (a connected instrument is a part, P10 §6)."""
    k = (getattr(b, "kind", "") or "part").strip().lower()
    if k == "shipping" and not b.head_worn:
        return "shipping"
    if k == "tool" and not b.head_worn and _bom_id(b.ref_id) not in tool_ids:
        return "tool"
    return "part"


def part_lines(bom: list[BomLine], p: Params | None = None) -> list[BomLine]:
    ids = _tool_ids(p)
    return [b for b in bom if bom_kind(b, ids) == "part"]


def _tax_rate(ref: dict | None):
    """P10 §4: the only rate is requirements.yaml reference.sales_tax_rate; a rate anywhere in a design is ignored."""
    r = _num(_v((ref or {}).get("sales_tax_rate")))
    return r if r is not None and r >= 0 else None


def landed(bom: list[BomLine], ref: dict | None = None, p: Params | None = None) -> str:
    """P10 §4, unscored: landed est. $L = parts $P + shipping $S (k of m lines read) + tax $T at r; tools $X."""
    ids = _tool_ids(p)
    kinds = [(b, bom_kind(b, ids)) for b in bom]
    P = sum(b.total for b, k in kinds if k == "part")
    ship = [b for b, k in kinds if k == "shipping"]
    S = sum(b.total for b in ship)
    read = sum(1 for b in ship if b.source.strip() and not b.source.strip().upper().startswith("ASSUMED"))
    X = sum(b.total for b, k in kinds if k == "tool")
    r = _tax_rate(ref)
    if r is None:
        tax, T = "tax rate not set", 0.0
    else:
        T = r * P  # P10 §4: T = r x P; shipping untaxed (ASSUMED; state rules differ)
        tax = f"tax ${T:,.2f} at {r:g}"
    L = P + S + T
    return (f"landed est. ${L:,.2f} = parts ${P:,.2f} + shipping ${S:,.2f} ({read} of {len(ship)} lines read) + {tax}; "
            f"tools (not in budget) ${X:,.2f}")


def bom_total(bom: list[BomLine], ref: dict | None = None, p: Params | None = None):
    parts = part_lines(bom, p)
    t = sum(b.total for b in parts)
    owned = sum(b.total for b in parts if b.owned)
    return t, f"{len(parts)} part lines; {owned:,.0f} of it already owned; " + landed(bom, ref, p)


_BOM_ASSUMED = re.compile(r"\bASSUMED\b")  # P14(c): a tag is an upper-case whole word, matched case-sensitively
_BOM_CAP = re.compile(r"\b(?:UNVERIFIED|CONFLICT)\b")


def bom_site(tier: str | None, item: str) -> str:
    """The citing site of a bom.csv source cell (P15(c)). A measurement record's `backs:` names a params leaf or a
    data/ spec, never a bom.csv line, so a MEASURED cell grades 0 ("MEASURED (a) backs") instead of reusing a record
    that backs another site."""
    return f"designs/{tier}/bom.csv {item}" if tier else f"bom.csv {item}"


def bom_cell_grade(src: str, unit_usd: float, *, site: str = "bom.csv", tier: str | None = None) -> float:
    """Grade of one bom.csv source cell. A cell starting UNVERIFIED or derived is graded whole by calc.sources.check
    (P11 (c)3: its named inputs decide), any other cell by its first token (a URL or data/ reference may be followed by
    a note). A tag later in the cell is the line's tag (a bom.csv line has no tag column), as the params `tag` field is
    a leaf's tag. P14(c): a tag counts only as an upper-case whole word, matched case-sensitively: ASSUMED anywhere
    grades 0, UNVERIFIED or CONFLICT caps the grade at 0.5; prose such as "no price conflict" or "was unverified" is
    not a tag (calc.sources WARNs on it). A cell graded whole still grades 0 if it says assumed in any case (P15(a)).
    site: the cell's citing site (bom_site, P15(c)); tier: the design's tier (P2(a): a MEASURED src cites
    measurements/<that tier>/), as the lint passes them."""
    from .sources import check
    s = (src or "").strip()
    if not s:
        return 0.0
    up = s.upper()
    if up.startswith(("UNVERIFIED", "DERIVED")):
        g = check(s, unit_usd, site=site, tier=tier)[0]
    else:
        g = check(s.split()[0], unit_usd, site=site, tier=tier)[0]
    if _BOM_ASSUMED.search(s):
        return 0.0
    if _BOM_CAP.search(s):
        g = min(g, 0.5)
    return g


def bom_grade(bom: list[BomLine], p: Params | None = None) -> float:
    """Dollar-weighted grade of the part lines (P10 §3: shipping and tool lines are outside the total and the grade)."""
    parts = part_lines(bom, p)
    if not parts:
        return 0.0
    tot = sum(b.total for b in parts) or 1.0
    tier = getattr(p, "tier", None)
    return sum(bom_cell_grade(b.source, b.unit_usd, site=bom_site(tier, b.item), tier=tier) * b.total
               for b in parts) / tot


# ---------------------------------------------------------------------------------------------------------------------
# R-SNS-5 connected tools (cycles/c003/rule-review/P11.md (b), P10.md §6)


@lru_cache(maxsize=1)
def _procedure_values() -> dict[str, list[tuple[float, str]]]:
    """value.kind -> [(value.expected, 'proc/step')] over the scored procedures (assistant.procedure.load_all())."""
    from assistant.procedure import load_all
    out: dict[str, list[tuple[float, str]]] = {}
    for proc in load_all():
        for st in proc.steps:
            v = st.value or {}
            e = _num(v.get("expected"))
            if v.get("kind") and e is not None:
                out.setdefault(v["kind"], []).append((e, f"{proc.id}/{st.id}"))
    return out


def _range_grade(p: Params, i: int, t: dict, key: str, kind: str) -> float:
    """Grade of the range tool_ranges() used for this kind: the record's <kind>_range spec, the entry's range, or the
    lower of the two when the entry narrows the record's range."""
    from . import sources
    from .params import Leaf
    gs = []
    spec = ((sources.records().get(key) or {}).get("specs") or {}).get(f"{kind}_range")
    if _v(spec) is not None:
        gs.append(sources.check(f"data/{key}.{kind}_range")[0])
    explicit = _v(t.get("range")) or {}
    if isinstance(explicit, dict) and kind in explicit:
        leaf = p.leaves.get(f"connected_tools[{i}].range.{kind}") or p.leaves.get(f"connected_tools[{i}].range")
        gs.append(sources.leaf_grade(leaf, params=p)[0] if isinstance(leaf, Leaf) else 0.0)
    return min(gs) if gs else 0.0


def connected_tools(p: Params, bom: list[BomLine]) -> dict:
    """P11 (b). An entry counts only if (1) kinds.src is data/<file>.yaml#<id>[...] and <id> is the record id of a
    same-tier part line with qty x unit_usd > 0 (matched on the kinds.src id, not the entry's ref_id); (2) tool_ranges()
    gives a non-null range for a listed kind containing value.expected of at least one scored procedure step of that
    value.kind; (3) the record has a non-null live_interface spec. Distinct records are counted; grades do not gate the
    count. grade = mean over the counted records of min(kinds leaf grade, range grade, check(record.live_interface)),
    each record taken from its first counted entry (P14(b), cycles/c004/rule-review/P14.md);
    0.0 when nothing counts. entries: the index of the first entry counted for each record -> the listed kinds whose
    range covers a procedure value; graded() leaves out (None) every other entry's leaves, and a counted entry's
    range.<kind> for any other kind (P14(b): the simulator reads none of them)."""
    from . import sources
    from assistant.sim.perception import tool_ranges
    tools = p.raw.get("connected_tools") or []
    ids = _tool_ids(p)
    priced = {_bom_id(b.ref_id) for b in bom if bom_kind(b, ids) == "part" and b.qty * b.unit_usd > 0}
    pv = _procedure_values()
    counted: dict[str, float] = {}
    entries: dict[int, set[str]] = {}  # index of the first entry counted for each record -> its covering kinds
    skipped: list[str] = []
    for i, t in enumerate(tools):
        if not isinstance(t, dict):
            skipped.append(f"entry {i}: not a mapping")
            continue
        label = t.get("ref_id") or t.get("name") or f"entry {i}"
        kl = t.get("kinds")
        ksrc = str(kl.get("src") or "").strip() if isinstance(kl, dict) else ""
        m = sources.DATA_SPEC.match(ksrc.split()[0]) if ksrc else None
        if not m:
            skipped.append(f"{label}: kinds.src is not data/<file>.yaml#<id>")
            continue
        rid, key = m.group(2), f"{m.group(1)}#{m.group(2)}"
        rec = sources.records().get(key)
        if rec is None:
            skipped.append(f"{label}: no record {key}")
            continue
        if rid not in priced:
            skipped.append(f"{label}: no priced part line for {rid} in bom.csv")
            continue
        rng = tool_ranges(Params(p.tier, {"connected_tools": [t]}, {}))
        ok = []
        for kind in _v(kl) or []:
            r = (rng.get(kind) or [{}])[0].get("range")
            if r is not None and any(r[0] <= e <= r[1] for e, _ in pv.get(kind, [])):
                ok.append(kind)
        if not ok:
            skipped.append(f"{label}: no listed kind has a range covering a procedure value")
            continue
        if _v(((rec.get("specs") or {}).get("live_interface"))) is None:
            skipped.append(f"{label}: record {rid} has no live_interface")
            continue
        kleaf = p.leaves.get(f"connected_tools[{i}].kinds")
        kg = sources.leaf_grade(kleaf, params=p)[0] if kleaf is not None else 0.0
        rg = max(_range_grade(p, i, t, key, k) for k in ok)
        lg = sources.check(f"data/{key}.live_interface")[0]
        if rid not in counted:  # P14(b): a record is graded by its first counted entry, never the best of several
            entries[i] = set(ok)
            counted[rid] = min(kg, rg, lg)
    n = len(counted)
    how = (f"{n} counted (priced part line, range covers a procedure value, live interface)"
           + (f": {', '.join(counted)}" if counted else "")
           + (f"; not counted: {'; '.join(skipped)}" if skipped else ""))
    if not tools:
        how = "no connected_tools entries"
    return dict(count=n, grade=(sum(counted.values()) / n if n else 0.0), how=how, counted=counted, skipped=skipped,
                entries=entries)


def connected_tool_count(p: Params, bom: list[BomLine]):
    c = connected_tools(p, bom)
    return c["count"], c["how"]


# ---------------------------------------------------------------------------------------------------------------------
# R-SAF-1 (cycles/c003/rule-review/P5.md)


_MEASURED = re.compile(r"(?:^MEASURED\b\s*:?|MEASURED\s*:)\s*(\S*)", re.I)  # a src starting MEASURED, or MEASURED: anywhere
_URL_TEXT = re.compile(r"https?://\S+")  # a URL is never a log path, whatever its path holds (P12 acceptance 3)
# P12: a path that begins measurements/ or build/, wherever it starts in the text: after a space, a quote, a backtick,
# '(', '<', '=' or ':', after './' or '../', or after 'arglasses/'; not inside another path or word ('bench/build/',
# 'rebuild/', 'a-build/', 'x.build/'). URLs are blanked first. The rule text's whitespace token with ()[],;'" stripped is
# one case of it.
_LOG_TOKEN = re.compile(r"(?:(?<![\w/.-])|(?<=\./)|(?<=arglasses/))((?:measurements|build)/\S*)")
_TOKEN_STRIP = "()[],;'\""
Z87_P12 = ("safety.z87 is never backed by a measurement record or log; the marking read is the user's wear-gate test "
           "M26 / GOGGLE-MARK (P12)")


def _barred_token(src: str) -> str | None:
    """P12: the first MEASURED token, or path beginning measurements/ or build/ (_LOG_TOKEN), in one src text. URLs are
    blanked first, so a URL that contains /build/ is not a hit."""
    m = _MEASURED.search(src)
    if m:
        return m.group(0).strip()
    m = _LOG_TOKEN.search(_URL_TEXT.sub(" ", src))
    return m.group(1).rstrip(_TOKEN_STRIP + ".:`>") if m else None


def _chain_hops(src: str) -> list[tuple[str, str, str]]:
    """(file, id, key) of every data/<f>.yaml#<id>.<key> reference in a src text, wherever it sits (as calc.sources
    finds named data/ inputs: in backticks, after '=', before a full stop). URLs are blanked first."""
    from . import sources
    out = []
    for mm in sources.DATA_MENTION.finditer(_URL_TEXT.sub(" ", src)):
        d = sources.DATA_SPEC.match(mm.group(0).rstrip(sources.TRAIL))
        if d and d.group(3):
            out.append((d.group(1), d.group(2), d.group(3)))
    return out


def z87_chain_hit(p: Params) -> str | None:
    """P12 (cycles/c004/rule-review/P12.md): the chain is the safety.z87 src, plus the src of every
    data/<f>.yaml#<id>.<key> reference it names (wherever it sits in the text, _chain_hops; a .price_usd reference
    follows the record's price_src), plus theirs in turn, up to calc.sources.MAX_HOPS + 1 record hops (one more than
    P12 names, so no chain the old P5 check covered is dropped). Returns '<token> in <where>' for the first barred
    token (_barred_token: a MEASURED token, including one inside a derived: or UNVERIFIED: text, or a path beginning
    measurements/ or build/ wherever it starts in the text; a URL that contains /build/ is not one), else None. It
    applies whatever grade calc.sources.measurement() would give the token."""
    from . import sources
    leaf = p.leaves.get("safety.z87")
    if leaf is None:
        return None
    seen: set[str] = set()
    level = [(f"designs/{p.tier}/params.yaml safety.z87", str(leaf.src or ""))]
    for _ in range(sources.MAX_HOPS + 2):
        nxt = []
        for where, src in level:
            if where in seen:
                continue
            seen.add(where)
            hit = _barred_token(src)
            if hit:
                return f"{hit!r} in the src of {where}"
            for f, rid, k in _chain_hops(src):
                rec = sources.records().get(f"{f}#{rid}") or {}
                if k == "price_usd":
                    nsrc = rec.get("price_src")
                else:
                    spec = (rec.get("specs") or {}).get(k)
                    nsrc = spec.get("src") if isinstance(spec, dict) else None
                nxt.append((f"data/{f}#{rid}.{k}", str(nsrc or "")))
        if not nxt:
            return None
        level = nxt
    return None


def z87(p: Params, bom: list[BomLine]):
    """R-SAF-1 (P5 as P12 amends it). First (P12), no MEASURED token and no measurements/ or build/ path anywhere
    in the safety.z87 src chain (z87_chain_hit): the marking read on the delivered protector is the user's wear-gate
    record only and never enters a grade. Then z87 is true only if (1) safety.z87.v is true and leaf_grade >= 0.5
    (UNVERIFIED: a vendor or reseller page at least); (2) its src is data/<f>.yaml#<id>.<key>, <key> starting 'z87',
    <id> the record id of a head_worn line of this tier's bom.csv (the marking of a protector that is bought), and that
    spec's value is not false. R-SAF-1 is a hard row: false hard-fails the tier. (P5 condition 3, the build/<tier>/safety/
    exemption, is deleted by P12.)"""
    from . import sources
    v = p.get("safety.z87", False)
    leaf = p.leaves.get("safety.z87")
    if leaf is None:
        return False, "safety.z87 is not true"
    hit = z87_chain_hit(p)
    if hit:
        return False, f"{hit}: {Z87_P12}"
    if v is not True:
        return False, "safety.z87 is not true"
    g = sources.leaf_grade(leaf, params=p)[0]
    if g < 0.5:
        return False, f"safety.z87 evidence grade {g:g} < 0.5: an ASSUMED or missing marking fails (P5 1)"
    src = str(leaf.src or "").strip()
    m = sources.DATA_SPEC.match(src.split()[0]) if src else None
    if not m or not m.group(3) or not m.group(3).startswith("z87"):
        return False, "safety.z87 src is not data/<file>.yaml#<id>.<z87 key> (P5 2)"
    f, rid, k = m.group(1), m.group(2), m.group(3)
    worn = {}
    for b in bom:
        if b.head_worn and bom_kind(b) == "part":
            head = b.ref_id.split("#")[0] if "#" in b.ref_id else None
            worn[_bom_id(b.ref_id)] = head
    if rid not in worn or (worn[rid] is not None and worn[rid] != f):
        return False, f"{rid} is not a head_worn line of bom.csv: cite the marking of the bought protector (P5 2)"
    spec = ((sources.records().get(f"{f}#{rid}") or {}).get("specs") or {}).get(k)
    if _v(spec) is False:
        return False, f"data/{f}#{rid}.{k} says false"
    return True, f"marking {rid}.{k} of a head-worn BOM line (grade {g:g})"


# ---------------------------------------------------------------------------------------------------------------------
# simulator results


def sim_metric(tier: str, key: str):
    f = out_dir() / f"sim_{tier}.json"
    if not f.exists():
        return None, "no simulator result (run python3 -m assistant.sim.run)"
    d = json.loads(f.read_text())
    v = d.get("summary", {}).get(key)
    return v, f"simulator, {d.get('summary', {}).get('runs', '?')} runs, seed {d.get('seed')}"


SIM_KEYS = ("recall", "caught_before_commit", "fa_per_hour", "asks_per_hour", "prevented", "protected")

METRICS = {  # name -> f(params, bom, reference)
    "bom_total_usd": lambda p, bom, ref: bom_total(bom, ref, p),
    "fov_diag_deg": lambda p, bom, ref: fov_diag(p),
    "display_ppd": lambda p, bom, ref: display_ppd(p),
    "cr_lab": lambda p, bom, ref: cr_lab(p, ref),
    "cr_ramp": lambda p, bom, ref: cr_ramp(p, ref),
    "transmittance": lambda p, bom, ref: transmittance(p),
    "focus_mismatch_d": lambda p, bom, ref: focus_mismatch(p, ref),
    "registration_err_deg": lambda p, bom, ref: registration_err(p, ref),
    "label_px": lambda p, bom, ref: label_px(p, ref),
    "camera_near_focus_ok": lambda p, bom, ref: camera_near_focus_ok(p, ref),
    "blur_frac": lambda p, bom, ref: blur_frac(p, ref),
    "asr_noise_dba": lambda p, bom, ref: (_num(p.get("audio.asr_noise_dba")), "design value"),
    "connected_tool_count": lambda p, bom, ref: connected_tool_count(p, bom),
    "latency_fast_ms": lambda p, bom, ref: latency(p, "fast"),
    "latency_vlm_ms": lambda p, bom, ref: latency(p, "vlm"),
    "offline_capable": lambda p, bom, ref: (bool(p.get("ai.offline_capable", False)), "design value"),
    "head_mass_g": lambda p, bom, ref: head_mass(p),
    "runtime_h": lambda p, bom, ref: runtime(p),
    "hot_swap": lambda p, bom, ref: (bool(p.get("power.hot_swap", False)), "design value"),
    "z87": lambda p, bom, ref: z87(p, bom),
    "cleanable": lambda p, bom, ref: (bool(p.get("safety.cleanable", False)), "design value"),
    "ip_code": lambda p, bom, ref: (_num(p.get("safety.ip_code")) or 0, "design value"),
    "retained": lambda p, bom, ref: (bool(p.get("safety.retained", False)), "design value"),
}


def compute_all(p: Params, bom: list[BomLine], ref: dict) -> dict[str, tuple]:
    """All metrics for one design: name -> (value, derivation)."""
    m = {name: f(p, bom, ref) for name, f in METRICS.items()}
    for k in SIM_KEYS:
        m[f"sim_{k}"] = sim_metric(p.tier, k)
    return m


# ---------------------------------------------------------------------------------------------------------------------
# read sets (P11 (a)): metric -> [(dotted path, fallback when omitted, guard)]

_TOOLS = [
    ("connected_tools[*].kinds", NONE, None),
    ("connected_tools[*].range", NONE, None),
    ("connected_tools[*].range.<kind>", NONE, None),
    ("connected_tools[*].ref_id", LABEL, None),
    ("connected_tools[*].name", LABEL, None),
]

READS: dict[str, list[tuple]] = {
    # bom_total_usd is graded by bom_grade(); these are the connected_tools reads of the tool-line rule (bom_kind)
    "bom_total_usd": [("connected_tools[*].ref_id", LABEL, None), ("connected_tools[*].kinds", NONE, None)],
    "fov_diag_deg": [("display.fov_diag_deg", NONE, None), ("display.fov_h_deg", NONE, None),
                     ("display.fov_v_deg", NONE, None)],
    "display_ppd": [("display.res_h_px", NONE, None), ("display.fov_h_deg", NONE, None),
                    ("display.fov_diag_deg", NONE, UNSET("display.fov_h_deg")),
                    ("display.res_v_px", NONE, UNSET("display.fov_h_deg"))],
    "cr_lab": [("display.luminance_eye_nits", NONE, None), ("display.transmittance", NONE, None)],
    "cr_ramp": [("display.luminance_eye_nits", NONE, None), ("display.transmittance", NONE, None),
                ("display.dimming_min_transmittance", NONE, None)],
    "transmittance": [("display.transmittance", NONE, None)],
    "focus_mismatch_d": [("display.virtual_image_m", NONE, None)],
    "registration_err_deg": [("tracking.mode", LIT("head_locked"), None),
                             ("tracking.pose_err_deg", LIT(0.0), MODE_6DOF),
                             ("tracking.calib_err_deg", LIT(0.0), MODE_6DOF),
                             ("tracking.motion_to_photon_ms", NONE, MODE_6DOF),
                             ("tracking.prediction_residual", NONE, MODE_6DOF)],
    "label_px": [("camera.res_h_px", NONE, None), ("camera.hfov_deg", NONE, None)],
    "camera_near_focus_ok": [("camera.af", NONE, None), ("camera.min_focus_mm", NONE, None)],
    "blur_frac": [("camera.exposure_ms", NONE, None), ("camera.res_h_px", NONE, None), ("camera.hfov_deg", NONE, None)],
    "asr_noise_dba": [("audio.asr_noise_dba", NONE, None)],
    "connected_tool_count": _TOOLS,  # graded by connected_tools() (P11 (b)), not by the leaf mean
    "latency_fast_ms": [("latency.fast.*", NONE, None)],
    "latency_vlm_ms": [("latency.vlm.*", NONE, None)],
    "offline_capable": [("ai.offline_capable", LIT(False), None)],
    "head_mass_g": [("mass.head.*", NONE, None)],
    "runtime_h": [("power.battery_wh", NONE, None), ("power.items.*", NONE, None),
                  ("power.conversion_eff", LIT(0.85), None)],
    "hot_swap": [("power.hot_swap", LIT(False), None)],
    "z87": [("safety.z87", LIT(False), None)],
    "cleanable": [("safety.cleanable", LIT(False), None)],
    "ip_code": [("safety.ip_code", LIT(0), None)],
    "retained": [("safety.retained", LIT(False), None)],
}
SUBTREES = ("latency.fast", "latency.vlm", "mass.head", "power.items")  # the only `.*` paths (P11 (a)1)
# P13 clause 5: the grade-0 floor F of a summed subtree, as a share of its total. ASSUMED grader policy (no source can set
# it); changing it is a Rule change with a private before/after for both tiers.
SUBTREE_FLOOR = 0.05
CONF_FLOOR = 0.25  # credit multiplier for a metric whose inputs are all ASSUMED


def sim_reads() -> list[tuple]:
    from assistant.sim.reads import SIM_READS
    return SIM_READS


def _guard_ok(p: Params, guard) -> bool:
    if guard is None:
        return True
    kind, arg = guard
    if kind == "channel":
        ai = p.raw.get("ai")
        ch = ai.get("channels") if isinstance(ai, dict) else None
        return isinstance(ch, dict) and arg in ch
    if kind == "mode":
        return p.get("tracking.mode", "head_locked") == arg
    if kind == "unset":
        return not _num(p.get(arg))
    raise ValueError(f"unknown guard {guard!r}")


def expand(p: Params, decl: list[tuple]) -> list[tuple[str, tuple]]:
    """The concrete (path, fallback) pairs of a declared set for this design: guards applied, connected_tools[*]
    expanded per entry, <kind> per kind the entry lists."""
    out = []
    for path, fb, guard in decl:
        if not _guard_ok(p, guard):
            continue
        if "[*]" not in path:
            out.append((path, fb))
            continue
        head, tail = path.split("[*]", 1)
        for i, t in enumerate(p.raw.get(head) or []):
            if not isinstance(t, dict):
                continue
            if "<kind>" in tail:
                kinds = _v(t.get("kinds"))
                for k in kinds if isinstance(kinds, list) else []:
                    out.append((f"{head}[{i}]{tail.replace('<kind>', str(k))}", fb))
            else:
                out.append((f"{head}[{i}]{tail}", fb))
    return out


def _model_leaves() -> dict:
    import yaml
    from .params import Leaf
    d = yaml.safe_load((ROOT / "assistant" / "sim" / "model.yaml").read_text())
    return {k: Leaf(k, v["v"], v.get("src"), v.get("tag")) for k, v in d.items()}


def _step_delay_fallback_grade(p: Params) -> float:
    """DATA: step_delay() rule (ii), the psr_delay_s spec of the record ai.channels.step.recall cites, graded by check();
    rule (iii), the STORM-PSR stand-in, is ASSUMED (0)."""
    from .sources import check
    from assistant.sim.perception import _record_spec
    ai = p.raw.get("ai")
    ch = (ai.get("channels") if isinstance(ai, dict) else None) or {}
    step = ch.get("step") if isinstance(ch, dict) else None
    rec = step.get("recall") if isinstance(step, dict) else None
    v, ref = _record_spec(rec.get("src") if isinstance(rec, dict) else None, "psr_delay_s")
    return 0.0 if v is None else check(ref.split()[0])[0]


def _omitted_grade(p: Params, path: str, fb: tuple) -> float | None:
    from .sources import leaf_grade
    kind, arg = fb
    if kind == "lit":
        return None if isinstance(arg, str) else 0.0
    if kind == "model":
        leaf = _model_leaves().get(arg)
        return leaf_grade(leaf)[0] if leaf is not None else 0.0
    if kind == "data":
        return _step_delay_fallback_grade(p)
    return None  # NONE, LABEL


def _leaf_entry(l, p: Params | None = None) -> float | None:
    """The read-set grade of one leaf. B-79: graded with params=p, so the leaf is graded under the tier of the Params it
    sits in (a MEASURED src must cite measurements/<p.tier>/, P2(a)) and its params:<path> inputs resolve in p, also for
    a Params that is not on disk."""
    from .sources import leaf_grade
    if isinstance(l.v, str) and not l.src:
        return None  # model names and other text choices are not evidence
    return leaf_grade(l, params=p)[0]


_TOOL_PATH = re.compile(r"^connected_tools\[(\d+)\](?:\.range\.([^.\[\]]+))?")


def _subtree_entries(prefix: str, sub: dict, p: Params | None = None) -> dict[str, float | None]:
    """P13 (cycles/c004/rule-review/P13.md): the one entry {prefix.*: g_S} of a summed subtree, or {} when it has no
    summand (its declared fallback then applies). The summands are the leaves whose value is a number; g_i is the leaf
    grade (a numeric leaf with no src grades 0); T = sum(v_i); w_i = v_i if g_i > 0, else max(v_i, SUBTREE_FLOOR x T);
    g_S = sum(w_i g_i) / sum(w_i). Any negative summand (calc.sources lints it) or T = 0 gives g_S = 0. Value weighting
    makes a pad of tiny sourced summands, or a split of one summand into many, move g_S by about its share of the sum;
    the floor keeps an ASSUMED or unsourced summand, even a zero, weighing at least SUBTREE_FLOOR of the total.
    P14(a): a leaf that is not a summand (is_summand: a string or quoted number, a bool, None, a negative, NaN, inf)
    fails the metric (_sum_tree) and enters at grade 0, so g_S = 0; calc.sources reports it as an ERROR."""
    if not sub:
        return {}
    if not all(is_summand(l.v) for l in sub.values()):
        return {f"{prefix}.*": 0.0}
    items = [(float(l.v), _leaf_entry(l, p) or 0.0) for l in sub.values()]
    total = sum(x for x, _ in items)
    if total <= 0:
        return {f"{prefix}.*": 0.0}
    w = [x if g > 0 else max(x, SUBTREE_FLOOR * total) for x, g in items]
    return {f"{prefix}.*": sum(wi * g for wi, (_, g) in zip(w, items)) / sum(w)}


def summand_errors(p: Params) -> list[tuple[str, str]]:
    """(path, why) for every leaf under a summed subtree that is not a summand (is_summand); calc.sources lints each as
    an ERROR. A negative number (P13 clause 2) zeroes the subtree grade; any other non-summand (P14(a)) also fails its
    metric."""
    out = []
    for s in SUBTREES:
        for k, l in p.subtree(s).items():
            if is_summand(l.v):
                continue
            x = l.v
            if isinstance(x, (int, float)) and not isinstance(x, bool) and x < 0:
                why = (f"negative summand {x!r} under {s} zeroes the subtree grade (P13 clause 2: mass, power and stage "
                       "latency are non-negative; write an overlap as a shorter stage with a derived: src)")
            else:
                why = (f"{x!r} under {s} is not a summand (an int or float, not a bool, finite and >= 0): the metric "
                       "fails and the subtree grades 0 (P14(a)); write the number as {v: <number>, src: ...}")
            out.append((f"{s}.{k}", why))
    return out


def graded(p: Params, decl: list[tuple], bom: list[BomLine] | None = None) -> dict[str, float | None]:
    """Concrete path -> evidence grade (None: stays out) for one declared set (module docstring). A connected_tools[i]
    leaf enters at its grade only for the first entry P11 (b) counts for its record, and range.<kind> only for a kind
    whose range covers a procedure value; every other connected_tools leaf stays out (None, P14(b): the simulator builds
    Perception.tool_ranges from connected_tools()["entries"] only, so it reads none of them). bom: the tier's bom.csv
    (read from disk when None and the set has a connected_tools path)."""
    out: dict[str, float | None] = {}
    tool_ok: dict[int, set[str]] | None = None
    for path, fb in expand(p, decl):
        if fb[0] == "label":
            continue
        mt = _TOOL_PATH.match(path)
        if mt:
            if tool_ok is None:
                from .params import load_bom
                tool_ok = connected_tools(p, bom if bom is not None else load_bom(p.tier))["entries"]
            i, kind = int(mt.group(1)), mt.group(2)
            if i not in tool_ok or (kind is not None and kind not in tool_ok[i]):
                if path in p.leaves:
                    out[path] = None  # P14(b): not read by the simulator (assistant/sim/perception.py tool_ranges)
                continue
        if path.endswith(".*"):
            ent = _subtree_entries(path[:-2], p.subtree(path[:-2]), p)
            if ent:  # P13: one value-weighted entry, keyed S.*
                out.update(ent)
                continue
            out[path] = _omitted_grade(p, path, fb)
        elif path in p.leaves:
            out[path] = _leaf_entry(p.leaves[path], p)
        else:
            out[path] = _omitted_grade(p, path, fb)
    return out


def set_grade(p: Params, decl: list[tuple], bom: list[BomLine] | None = None) -> float | None:
    gs = [g for g in graded(p, decl, bom).values() if g is not None]
    return sum(gs) / len(gs) if gs else None


def _union(p: Params, bom: list[BomLine] | None = None) -> dict[str, float | None]:
    if bom is None:
        from .params import load_bom
        bom = load_bom(p.tier)
    allg: dict[str, float | None] = {}
    for decl in [*READS.values(), sim_reads()]:
        for path, g in graded(p, decl, bom).items():
            if path not in allg or allg[path] is None:
                allg[path] = g
            elif g is not None:
                allg[path] = min(allg[path], g)
    return allg


def evidence(p: Params, bom: list[BomLine] | None = None) -> tuple[float, int, int]:
    """Scorecard evidence: (mean grade over the union of the read sets, entries graded 1.0, entries graded). bom: the
    tier's bom.csv, read from disk when None (the connected_tools entries P11 (b) counts)."""
    gs = [g for g in _union(p, bom).values() if g is not None]
    if not gs:
        return 0.0, 0, 0
    return sum(gs) / len(gs), sum(1 for g in gs if g == 1.0), len(gs)


def evidence_all_leaves(p: Params) -> tuple[float, int, int]:
    """The pre-cycle-3 evidence definition (every leaf but a string with no src), for the evidence-series break."""
    from .sources import leaf_grade
    leaves = [l for l in p.leaves.values() if not isinstance(l.v, str) or l.src]
    if not leaves:
        return 0.0, 0, 0
    gs = [leaf_grade(l, params=p)[0] for l in leaves]  # B-79: under p's own tier
    return sum(gs) / len(gs), sum(1 for g in gs if g == 1.0), len(gs)


def unread_leaves(p: Params) -> list[str]:
    """Leaves no read set covers: they change neither score nor evidence."""
    covered = set()
    for decl in [*READS.values(), sim_reads()]:
        for path, _ in expand(p, decl):
            if path.endswith(".*"):  # every leaf of a summed subtree is read: a non-summand fails it (P14(a))
                covered |= {f"{path[:-2]}.{k}" for k in p.subtree(path[:-2])}
            else:
                covered.add(path)
    return [k for k in p.leaves if k not in covered]


# ---------------------------------------------------------------------------------------------------------------------
# confidence


def sim_model_grade() -> float:
    from .sources import leaf_grade
    leaves = [l for k, l in _model_leaves().items() if k != "inject_p"]
    return sum(leaf_grade(l)[0] for l in leaves) / len(leaves)


def confidence(metric: str, p: Params, bom: list[BomLine]) -> tuple[float, float]:
    """(multiplier, grade). multiplier = floor + (1 - floor) x grade."""
    if metric == "bom_total_usd":
        g = bom_grade(bom, p)
    elif metric == "connected_tool_count":
        g = connected_tools(p, bom)["grade"]
    elif metric.startswith("sim_"):
        gi = set_grade(p, sim_reads(), bom)
        g = 0.5 * (gi or 0.0) + 0.5 * sim_model_grade()
    else:
        g = set_grade(p, READS.get(metric, []), bom)
        if g is None:
            g = 0.0
    return CONF_FLOOR + (1 - CONF_FLOOR) * g, g


def main(argv=None):
    from .params import load_params
    argv = sys.argv[1:] if argv is None else argv
    for tier in ("lofi", "hifi"):
        if not (ROOT / "designs" / tier / "params.yaml").exists():
            continue
        p = load_params(tier)
        ev, n1, n = evidence(p)
        old, o1, on = evidence_all_leaves(p)
        un = unread_leaves(p)
        print(f"{tier}: evidence {100 * ev:.1f}% ({n1}/{n} graded 1.0) over the read sets; "
              f"all-leaves definition {100 * old:.1f}% ({o1}/{on}); {len(un)} unread leaves")
        if "--quiet" not in argv:
            for k in un:
                print(f"  unread {k}")


if __name__ == "__main__":
    main()
