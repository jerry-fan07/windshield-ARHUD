"""`draft <sop.txt>`: turn SOP text into a draft procedure YAML that a person reviews before any live use.

Two ways to find the steps, one way to build the file:
  - rule-based (always available, no network): sop.parse_sop reads numbered steps, headings and [references];
  - Claude (optional, `--llm` with a config that turns egress on; llm.py): the model segments the text and names the
    steps. Its value quotes, labels and header fields are kept only if found verbatim in the SOP text; every number
    is parsed from that text by sop.parse_quantities. If egress is off, the call fails or the answer is unusable,
    the rule-based path runs and the draft says why.
Both give DraftSteps; `build` writes the procedure dict:
  - every value carries `source: {doc, revision, date, section}` (doc and revision from --doc/--revision, else the
    SOP's own header, else a verbatim model answer), `unit`, `review: needs review`, and src / tol_src / kind_src texts
    that quote the SOP (never displayed: procedure.NOT_DISPLAY_KEYS);
  - a step whose text names an enrolled label (enroll-labels) gets an `object` with that label and its look-alike;
  - each value or object step gets a wrong_value / wrong_object error mode of severity 2 committing at the next step,
    so the engine pre-cues and gate-asks it (assistant/engine.py needs severity >= 2); severity, rate, dur_s and commit
    points are ASSUMED placeholders, flagged in the file header;
  - a top-level `draft:` block (status needs review, method, SOP path and sha256, approved_by empty, notes), which
    procedure.load ignores.
The draft is then checked with validate.check; procedure.validate (and its safety guard) must accept it.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .. import guard
from .. import procedure as P
from . import labels as L
from . import llm
from .cue import NEEDS_REVIEW
from .sop import Quantity, Sop, label_in, parse_quantities, parse_sop, step_name, ws

DUR_S = [10, 600]  # ASSUMED placeholder for every drafted step (no SOP gives handling times; the reviewer sets it)
SEVERITY = 2  # ASSUMED placeholder: the lowest severity the engine pre-cues (engine.Policy.cue_min_severity)
HANGAR_KINDS = {"torque_ftlb", "torque_inlb", "tension_lb", "travel_deg"}


@dataclass
class DraftStep:
    section: str
    name: str
    text: str
    quantities: list[Quantity] = field(default_factory=list)
    labels: list[L.Label] = field(default_factory=list)


@dataclass
class DraftResult:
    data: dict
    text: str
    method: str
    notes: list[str]


def _enrolled_in(text: str, enrolled: list[L.Label]) -> list[L.Label]:
    return [lb for lb in enrolled if label_in(lb.text, text)]


def rule_steps(sop: Sop, enrolled: list[L.Label], notes: list[str]) -> list[DraftStep]:
    out = []
    for st in sop.steps:
        qs, skipped = parse_quantities(st.text)
        for s in skipped:
            notes.append(f"{st.section}: skipped {s}")
        for q in qs[1:]:
            notes.append(f"{st.section}: extra value '{q.quote}' not drafted (a step holds one value check)")
        out.append(DraftStep(st.section, step_name(st.text, qs[0].quote if qs else None), st.text, qs[:1],
                             _enrolled_in(st.text, enrolled)))
    return out


def model_steps(sop_text: str, ans: dict, enrolled: list[L.Label], notes: list[str]) -> list[DraftStep]:
    """DraftSteps from the model's answer, keeping only what is grounded in the SOP text."""
    norm = ws(sop_text)
    out = []
    for k, s in enumerate(ans.get("steps") or [], 1):
        if not isinstance(s, dict):
            continue
        text = str(s.get("text") or "")
        section = str(s.get("section") or "").strip() or f"step {k}"
        grounded = bool(text.strip()) and ws(text) in norm
        if not grounded:
            notes.append(f"{section}: the model's step text is not in the SOP verbatim; its values are not drafted")
        qs = []
        for vq in s.get("value_quotes") or []:
            vq = str(vq)
            if not grounded or ws(vq) not in ws(text):
                notes.append(f"{section}: value quote {vq!r} not found verbatim in the step text; dropped")
                continue
            found, _ = parse_quantities(vq)
            if not found:
                notes.append(f"{section}: no number with a known unit in value quote {vq!r}; dropped")
                continue
            qs.append(found[0])
        for q in qs[1:]:
            notes.append(f"{section}: extra value '{q.quote}' not drafted (a step holds one value check)")
        labs = []
        for t in s.get("labels") or []:
            t = str(t)
            hit = next((lb for lb in enrolled if lb.text == t), None)
            if hit is None and label_in(t, sop_text):
                hit = L.Label(text=t, src="SOP text")
            if hit is None:
                notes.append(f"{section}: label {t!r} is neither enrolled nor in the SOP text; dropped")
            elif hit not in labs:
                labs.append(hit)
        for lb in _enrolled_in(text, enrolled) if grounded else []:
            if lb.text not in {x.text for x in labs}:
                labs.append(lb)
        name = str(s.get("name") or "").strip() or step_name(text)
        out.append(DraftStep(section, name, text, qs[:1], labs))
    return out


def _n(x: float):
    return int(x) if float(x).is_integer() else x


def _clean(text: str, fallback: str, what: str, notes: list[str]) -> str:
    hits = [v.rule for v in guard.check(text)]
    if hits:
        notes.append(f"{what} {text!r} breaks the safety guard ({', '.join(hits)}); replaced by {fallback!r}")
        return fallback
    return text


def build(header: dict, steps: list[DraftStep], *, method: str, sop_path: str, sop_sha: str,
          notes: list[str]) -> dict:
    doc, rev, date = (str(header.get(k) or "").strip() for k in ("doc", "revision", "date"))
    if not doc or not rev:
        notes.append("no document number or revision found (SOP header or --doc/--revision): value cues will say "
                     "'(no document cited)' until the source blocks are filled")
    kinds = {s.quantities[0].kind for s in steps if s.quantities}
    setting = str(header.get("setting") or "").strip()
    if setting not in P.SETTINGS:
        guess = "hangar" if kinds & HANGAR_KINDS else "lab_bench"
        notes.append(f"setting {setting or '(none)'!r} not given or unknown; drafted as {guess!r} from the value "
                     f"units (needs review)")
        setting = guess
    pid = str(header.get("id") or "").strip() or (re.sub(r"[^A-Za-z0-9]+", "-", doc).strip("-").upper() + "-DRAFT"
                                                   if doc else "SITE-DRAFT")
    title = _clean(str(header.get("title") or "").strip() or f"Draft from {Path(sop_path).name}",
                   f"Draft from {Path(sop_path).name}", "title", notes)
    ids = [f"s{k:02d}" for k in range(1, len(steps) + 1)]
    out_steps, errors = [], []
    for k, (sid, st) in enumerate(zip(ids, steps)):
        nxt = ids[k + 1] if k + 1 < len(ids) else "self_end"
        section = _clean(st.section, f"step {k + 1}", f"{sid} section", notes)
        name = _clean(st.name, f"SOP {section}", f"{sid} name", notes)
        step = {"id": sid, "name": name, "dur_s": list(DUR_S)}
        if st.labels:
            lb = st.labels[0]
            obj = L.object_for(lb)
            obj["review"] = NEEDS_REVIEW
            step["object"] = obj
            errors.append({"id": f"{sid}_object", "type": "wrong_object", "step": sid, "commit": nxt,
                           "severity": SEVERITY, "note": "needs review: drafted by assistant.authoring, not SOP text"})
        if st.quantities:
            q = st.quantities[0]
            cite = f"{doc} rev {rev} {section}" if doc else section
            v = {"kind": q.kind, "expected": _n(q.expected), "tol": _n(q.tol or 0)}
            if q.unit:
                v["unit"] = q.unit
            src = {"doc": doc, "revision": rev}
            if date:
                src["date"] = date
            src["section"] = section
            v["source"] = src
            v["review"] = NEEDS_REVIEW
            v["src"] = f"{cite}: '{q.quote}' (SOP text, drafted by assistant.authoring {method})"
            v["tol_src"] = (f"derived: the range '{q.quote}' in {cite} as midpoint +/- half-width" if q.from_range
                            else f"{cite}: '{q.quote}'" if q.tol is not None
                            else "ASSUMED: the SOP text states no tolerance; the SOP owner sets tol")
            v["kind_src"] = f"derived: the unit in '{q.quote}' read as {q.kind} (needs review)"
            step["value"] = v
            errors.append({"id": f"{sid}_value", "type": "wrong_value", "step": sid, "commit": nxt,
                           "severity": SEVERITY, "note": "needs review: drafted by assistant.authoring, not SOP text"})
        out_steps.append(step)
    source = (f"{doc} rev {rev}" + (f" ({date})" if date else "") if doc else "no document number given") + \
        f"; drafted from {sop_path} by assistant.authoring ({method}); needs review"
    return {"id": pid, "title": title, "setting": setting, "source": source,
            "draft": {"status": NEEDS_REVIEW, "method": method, "sop": sop_path, "sop_sha256": sop_sha,
                      "approved_by": None, "approved_on": None, "notes": list(notes)},
            "steps": out_steps, "errors": errors}


class _Dumper(yaml.SafeDumper):
    pass


def _seq(dumper, data):
    flow = all(isinstance(x, (int, float)) or (isinstance(x, str) and len(x) < 30) for x in data) and data
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=bool(flow))


def _str(dumper, data):
    # quote number-like strings ('08', '45', '2023-03-07') so no YAML reader turns a revision into a number
    style = "'" if re.fullmatch(r"[-+0-9.:_/ ]+", data) else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


_Dumper.add_representer(list, _seq)
_Dumper.add_representer(str, _str)

HEADER = """\
# DRAFT task graph written by `python3 -m assistant.authoring draft` ({method}) from {sop}.
# NOT FOR LIVE USE until a named reviewer checks every step against the cited document, removes each
# `review: needs review` and fills draft.approved_by / approved_on (sites/README.md, "Review before use").
# Every expected value and tolerance is parsed from the quoted SOP text (value.src); none is generated.
# ASSUMED placeholders of the authoring tool, not SOP text: dur_s, severity, rate, commit points, value kinds.
# Validate: python3 -m assistant.authoring validate <this file> [--strict]
"""


def dump(data: dict, method: str, sop: str) -> str:
    return HEADER.format(method=method, sop=sop) + yaml.dump(data, Dumper=_Dumper, sort_keys=False,
                                                             allow_unicode=True, width=120)


def draft(sop_path: str | Path, *, enrolled: list[L.Label] | None = None, overrides: dict | None = None,
          use_llm: bool = False, config: dict | None = None, factory=None, log: str | Path | None = None,
          display_path: str | None = None) -> DraftResult:
    """Draft a procedure from the SOP text file at `sop_path` (module docstring)."""
    raw = Path(sop_path).read_bytes()
    text = raw.decode("utf-8")
    sop = parse_sop(text)
    enrolled = enrolled or []
    notes: list[str] = []
    header = dict(sop.header)
    header.update({k: v for k, v in (overrides or {}).items() if v})
    method = "rule-based"
    steps = None
    if use_llm:
        try:
            client = llm.open_client(config or {}, factory=factory, log=log)
            ans = client.segment(text, {k: header.get(k, "") for k in ("title", "doc", "revision", "date")})
            steps = model_steps(text, ans, enrolled, notes)
            method = "claude"
            for k in ("doc", "revision", "date", "title", "setting"):
                v = str(ans.get(k) or "").strip()
                if v and not header.get(k) and (k in ("title", "setting") or ws(v) in ws(text)):
                    header[k] = v
            if not steps:
                notes.append("the model returned no usable steps; rule-based fallback")
                steps, method = None, "rule-based"
        except llm.EgressOff as e:
            notes.append(f"Claude call not made: {e}; rule-based fallback")
        except Exception as e:  # noqa: BLE001 - SDK and network errors of any kind: fall back, say why
            notes.append(f"Claude call failed ({type(e).__name__}: {e}); rule-based fallback")
    if steps is None:
        steps = rule_steps(sop, enrolled, notes)
    shown = display_path or str(sop_path)
    data = build(header, steps, method=method, sop_path=shown, sop_sha=hashlib.sha256(raw).hexdigest(), notes=notes)
    return DraftResult(data, dump(data, method, shown), method, notes)
