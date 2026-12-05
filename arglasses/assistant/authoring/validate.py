"""`validate <file>`: check a procedure YAML the way assistant.procedure.load does, and say where each problem is.

`procedure.load` stops at the first problem and names a step id, not a line. This checker reports every problem it
finds, each with the file line (from yaml.compose node marks), in four passes:

  1. structure: YAML syntax; the keys load needs (id, title, setting, steps; each step's id, name, dur_s); step and
     error keys that procedure.Step / procedure.ErrorMode do not have (load raises TypeError on them);
  2. the procedure.validate rules, re-stated so that all of them are reported at once and so that they still run under
     `python -O`, which strips validate's assert statements (only its guard check is raised);
  3. procedure.load itself, the authority: an error it raises that pass 2 missed is reported with the line of the step
     or error it names, and every guard hit (CYCLE.md Rule 5) with the line of its field;
  4. engine and site rules: values the engine cannot format (a string `expected` makes Engine._cue raise ValueError),
     an object without a label, a count without `expected`, a check step with no error mode of severity >= 2 (the
     engine shows no pre-cue then), and for site files a value without a `source: {doc, revision, section}` block or
     a unit, and anything still marked 'needs review'. Pass-4 site rules are warnings, errors with `strict`.

The scored set (assistant.procedure.load_all) is not touched: this module only reads the file it is given.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, fields
from pathlib import Path

import yaml

from .. import guard
from .. import procedure as P
from ..engine import Policy
from .cue import KIND_WORDS, NEEDS_REVIEW

STEP_KEYS = {f.name for f in fields(P.Step)}
ERROR_KEYS = {f.name for f in fields(P.ErrorMode)}
STEP_REQUIRED = ("id", "name", "dur_s")
ERROR_REQUIRED = ("id", "type", "step", "commit")
TOP_REQUIRED = ("id", "title", "setting", "steps")
TOP_KNOWN = {"id", "title", "setting", "source", "steps", "errors", "draft"}
SOURCE_KEYS = ("doc", "revision", "section")
NEED = {"wrong_object": "object", "wrong_value": "value", "wrong_well": "wells", "timing": "timer", "count": "count",
        "detail": "detail"}


@dataclass
class Problem:
    level: str  # "error" or "warning"
    line: int | None
    where: str
    message: str
    rule: str

    def format(self, path: str = "") -> str:
        loc = f"{path}:{self.line}" if self.line else path
        return f"{loc}: {self.level}: {self.where}: {self.message} [{self.rule}]"


@dataclass
class Report:
    path: str
    problems: list

    @property
    def errors(self) -> list:
        return [p for p in self.problems if p.level == "error"]

    @property
    def warnings(self) -> list:
        return [p for p in self.problems if p.level == "warning"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def lines(self) -> list[str]:
        return [p.format(self.path) for p in sorted(self.problems, key=lambda p: (p.line or 0, p.level != "error"))]


def _lines(node, path=()) -> dict:
    """Path tuple (keys and list indices) -> 1-based line of the node, for every node in the document."""
    out = {path: node.start_mark.line + 1}
    if isinstance(node, yaml.MappingNode):
        for k, v in node.value:
            key = k.value
            out[path + (key,)] = k.start_mark.line + 1
            out.update({p: ln for p, ln in _lines(v, path + (key,)).items() if p != path + (key,)})
    elif isinstance(node, yaml.SequenceNode):
        for i, v in enumerate(node.value):
            out.update(_lines(v, path + (i,)))
    return out


class _Locator:
    def __init__(self, lines: dict, doc: dict):
        self.lines = lines
        self.step_idx = {s.get("id"): i for i, s in enumerate(doc.get("steps") or []) if isinstance(s, dict)}
        self.err_idx = {e.get("id"): i for i, e in enumerate(doc.get("errors") or []) if isinstance(e, dict)}

    def at(self, *path) -> int | None:
        path = tuple(path)
        while path:
            if path in self.lines:
                return self.lines[path]
            path = path[:-1]
        return self.lines.get(())

    def step(self, sid, *rest) -> int | None:
        return self.at("steps", self.step_idx[sid], *rest) if sid in self.step_idx else None

    def error(self, eid, *rest) -> int | None:
        return self.at("errors", self.err_idx[eid], *rest) if eid in self.err_idx else None

    def where(self, where: str) -> int | None:
        """Line of a procedure.display_texts field name such as 'steps.s10.value.source.doc' or 'steps.s3 (joined)'."""
        if where == "title":
            return self.at("title")
        m = re.match(r"steps\.([^.\s\[]+)(.*)$", where)
        if not m or m.group(1) not in self.step_idx:
            return None
        rest = []
        for part in re.findall(r"\.([^.\[\s]+)|\[(\d+)\]", m.group(2)):
            rest.append(part[0] if part[0] else int(part[1]))
        return self.step(m.group(1), *rest)

    def message(self, msg: str) -> int | None:
        """Line for a procedure.validate message '<proc>/<step or error id>: ...'."""
        m = re.match(r"[^/]+/([^:]+):", msg)
        if not m:
            return None
        return self.step(m.group(1)) or self.error(m.group(1))


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _structure(d, loc: _Locator, out: list) -> bool:
    ok = True
    if not isinstance(d, dict):
        out.append(Problem("error", 1, "file", "the file is not a YAML mapping", "load"))
        return False
    for k in TOP_REQUIRED:
        if k not in d:
            out.append(Problem("error", 1, k, f"missing top-level key '{k}' (procedure.load raises KeyError)", "load"))
            ok = False
    for k in d:
        if k not in TOP_KNOWN:
            out.append(Problem("warning", loc.at(k), k, "top-level key ignored by procedure.load", "load"))
    steps = d.get("steps")
    if "steps" in d and (not isinstance(steps, list) or not steps):
        out.append(Problem("error", loc.at("steps"), "steps", "steps must be a non-empty list", "load"))
        return False
    for i, s in enumerate(steps or []):
        if not isinstance(s, dict):
            out.append(Problem("error", loc.at("steps", i), f"steps[{i}]", "a step must be a mapping", "load"))
            ok = False
            continue
        sid = s.get("id", f"[{i}]")
        for k in STEP_REQUIRED:
            if k not in s:
                out.append(Problem("error", loc.at("steps", i), f"steps.{sid}", f"step has no '{k}'", "load"))
                ok = False
        for k in s:
            if k not in STEP_KEYS:
                out.append(Problem("error", loc.at("steps", i, k), f"steps.{sid}.{k}",
                                   f"unknown step key '{k}': procedure.Step has no such field, so load raises "
                                   f"TypeError (a value's source block goes inside `value:`)", "load"))
                ok = False
        dur = s.get("dur_s")
        if "dur_s" in s and not (isinstance(dur, list) and len(dur) == 2 and all(_is_num(x) for x in dur)):
            out.append(Problem("error", loc.at("steps", i, "dur_s"), f"steps.{sid}.dur_s",
                               "dur_s must be [min, max] seconds", "load"))
            ok = False
    errs = d.get("errors") or []
    if not isinstance(errs, list):
        out.append(Problem("error", loc.at("errors"), "errors", "errors must be a list", "load"))
        return False
    for j, e in enumerate(errs):
        if not isinstance(e, dict):
            out.append(Problem("error", loc.at("errors", j), f"errors[{j}]", "an error mode must be a mapping",
                               "load"))
            ok = False
            continue
        eid = e.get("id", f"[{j}]")
        for k in ERROR_REQUIRED:
            if k not in e:
                out.append(Problem("error", loc.at("errors", j), f"errors.{eid}", f"error mode has no '{k}'", "load"))
                ok = False
        for k in e:
            if k not in ERROR_KEYS:
                out.append(Problem("error", loc.at("errors", j, k), f"errors.{eid}.{k}",
                                   f"unknown error key '{k}': procedure.ErrorMode has no such field (TypeError)",
                                   "load"))
                ok = False
    return ok


def _rules(d: dict, loc: _Locator, out: list) -> None:
    """procedure.validate's checks, all of them, each with its line."""
    pid = d.get("id")
    steps = d["steps"]
    ids = [s["id"] for s in steps]
    idx = {sid: i for i, sid in enumerate(ids)}
    seen = set()
    for i, sid in enumerate(ids):
        if sid in seen:
            out.append(Problem("error", loc.at("steps", i, "id"), f"steps.{sid}", "duplicate step id", "validate"))
        seen.add(sid)
    if d.get("setting") not in P.SETTINGS:
        out.append(Problem("error", loc.at("setting"), "setting",
                           f"unknown setting {d.get('setting')!r}; one of {', '.join(P.SETTINGS)}", "validate"))
    model_keys = set(yaml.safe_load((P.HERE / "sim" / "model.yaml").read_text()) or {})
    for i, s in enumerate(steps):
        sid = s["id"]
        for kind, chk in s.items():
            if isinstance(chk, dict):
                for k in sorted(model_keys & set(chk)):
                    out.append(Problem("error", loc.at("steps", i, kind, k), f"steps.{sid}.{kind}.{k}",
                                       f"'{k}' would override the assistant/sim/model.yaml constant of that name "
                                       f"(CYCLE.md Rule 3 (3))", "validate"))
        dur = s["dur_s"]
        if dur[0] > dur[1]:
            out.append(Problem("error", loc.at("steps", i, "dur_s"), f"steps.{sid}.dur_s", "dur_s min > max",
                               "validate"))
        for v in s.get("verify") or []:
            if v not in idx or idx[v] >= i:
                out.append(Problem("error", loc.at("steps", i, "verify"), f"steps.{sid}.verify",
                                   f"verify {v!r} must be an earlier step", "validate"))
        val = s.get("value")
        if val is not None:
            if not isinstance(val, dict):
                out.append(Problem("error", loc.at("steps", i, "value"), f"steps.{sid}.value",
                                   "value must be a mapping", "validate"))
            else:
                miss = [k for k in ("kind", "expected", "tol") if k not in val]
                if miss:
                    out.append(Problem("error", loc.at("steps", i, "value"), f"steps.{sid}.value",
                                       f"value needs kind/expected/tol (missing {', '.join(miss)})", "validate"))
        tm = s.get("timer")
        if tm:
            if not isinstance(tm, dict) or not {"warn_s", "max_s"} <= set(tm):
                out.append(Problem("error", loc.at("steps", i, "timer"), f"steps.{sid}.timer",
                                   "timer needs warn_s and max_s", "validate"))
            elif not (_is_num(tm["warn_s"]) and _is_num(tm["max_s"]) and tm["warn_s"] < tm["max_s"]):
                out.append(Problem("error", loc.at("steps", i, "timer"), f"steps.{sid}.timer",
                                   "timer warn_s must be a number below max_s", "validate"))
    for j, e in enumerate(d.get("errors") or []):
        eid = e["id"]
        if e["type"] not in P.ERROR_TYPES:
            out.append(Problem("error", loc.at("errors", j, "type"), f"errors.{eid}.type",
                               f"type {e['type']!r} is not one of {', '.join(P.ERROR_TYPES)}", "validate"))
        if e["step"] not in idx:
            out.append(Problem("error", loc.at("errors", j, "step"), f"errors.{eid}.step",
                               f"step {e['step']!r} does not exist", "validate"))
            continue
        c = e["commit"]
        if not (c == "self_end" or (c in idx and idx[c] > idx[e["step"]])):
            out.append(Problem("error", loc.at("errors", j, "commit"), f"errors.{eid}.commit",
                               f"commit {c!r} must be a later step or self_end", "validate"))
        st = steps[idx[e["step"]]]
        need = NEED.get(e["type"])
        if need and not st.get(need):
            out.append(Problem("error", loc.at("errors", j, "type"), f"errors.{eid}",
                               f"{e['type']} needs step.{need} on step {e['step']!r}", "validate"))
        if e["type"] == "aseptic" and not st.get("zone"):
            out.append(Problem("error", loc.at("errors", j, "type"), f"errors.{eid}",
                               f"aseptic needs step.zone on step {e['step']!r}", "validate"))
    if pid is None:
        out.append(Problem("error", 1, "id", "missing id", "validate"))


def _engine_and_site(d: dict, loc: _Locator, out: list, strict: bool) -> None:
    site = "error" if strict else "warning"
    sev_min = Policy().cue_min_severity
    errs = d.get("errors") or []
    for i, s in enumerate(d["steps"]):
        sid = s["id"]
        val = s.get("value")
        if isinstance(val, dict):
            for k in ("expected", "tol"):
                if k in val and not _is_num(val[k]):
                    out.append(Problem("error", loc.at("steps", i, "value", k), f"steps.{sid}.value.{k}",
                                       f"{k} must be a number (the engine formats it with :g and compares it)",
                                       "engine"))
            src = val.get("source")
            if not isinstance(src, dict) or any(not str(src.get(k) or "").strip() for k in SOURCE_KEYS):
                out.append(Problem(site, loc.at("steps", i, "value", "source"), f"steps.{sid}.value.source",
                                   "value has no source block {doc, revision, section}: its cue cannot say which "
                                   "document and revision the number comes from (F10 rule 4)", "site.source"))
            if not val.get("unit") and not KIND_WORDS.get(str(val.get("kind")), ("", ""))[1] \
                    and val.get("kind") != "ph":
                out.append(Problem(site, loc.at("steps", i, "value"), f"steps.{sid}.value",
                                   f"no unit: kind {val.get('kind')!r} names none; add `unit:`", "site.unit"))
        obj = s.get("object")
        if isinstance(obj, dict) and not isinstance(obj.get("label"), str):
            out.append(Problem("error", loc.at("steps", i, "object"), f"steps.{sid}.object",
                               "object has no label text (the engine would cue 'pick None')", "engine"))
        cnt = s.get("count")
        if isinstance(cnt, dict) and "expected" not in cnt:
            out.append(Problem("error", loc.at("steps", i, "count"), f"steps.{sid}.count",
                               "count has no expected (the engine raises KeyError)", "engine"))
        has_check = any(isinstance(s.get(k), dict) for k in ("object", "value", "count", "detail"))
        if has_check and not any(e.get("step") == sid and _is_num(e.get("severity", 2))
                                 and e.get("severity", 2) >= sev_min for e in errs):
            out.append(Problem("warning", loc.at("steps", i), f"steps.{sid}",
                               f"no error mode of severity >= {sev_min} on this step: the engine shows no pre-cue "
                               f"and asks nothing about it", "engine.cue"))
        for k, chk in s.items():
            if isinstance(chk, dict) and chk.get("review") == NEEDS_REVIEW:
                out.append(Problem(site, loc.at("steps", i, k, "review"), f"steps.{sid}.{k}",
                                   "marked 'needs review': not for live use until a named reviewer checks it against "
                                   "the cited document", "site.review"))
    dr = d.get("draft")
    if isinstance(dr, dict) and dr.get("status") == NEEDS_REVIEW:
        out.append(Problem(site, loc.at("draft", "status"), "draft.status",
                           "draft not reviewed (draft.approved_by is empty)", "site.review"))


def _guard_hits(d: dict) -> list[tuple[str, str, list[str]]]:
    """procedure.validate's guard step (display_texts, each field and each step's fields joined), on a Procedure
    built without the other checks."""
    proc = P.Procedure(id=str(d["id"]), title=str(d["title"]), setting=str(d["setting"]), source=d.get("source", ""),
                       steps=[P.Step(**{**s, "dur_s": tuple(s["dur_s"])}) for s in d["steps"]], errors=[])
    hits = [(w, t, [v.rule for v in guard.check(t)]) for w, t in P.display_texts(proc)]
    for st in proc.steps:
        at = f"steps.{st.id}."
        own = [(w, t, r) for w, t, r in hits if w.startswith(at)]
        parts = [t for w, t, _ in own if w != f"{at}name"]
        if parts:
            joined = f"{st.name}: " + "; ".join(parts)
            seen = {x for _, _, r in own for x in r}
            extra = [v.rule for v in guard.check(joined) if v.rule not in seen]
            if extra:
                hits.append((f"steps.{st.id} (joined)", joined, extra))
    return [h for h in hits if h[2]]


def check(path: str | Path, strict: bool = False) -> Report:
    path = Path(path)
    out: list[Problem] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        return Report(str(path), [Problem("error", None, "file", str(e), "io")])
    try:
        node = yaml.compose(text)
        d = yaml.safe_load(text)
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        return Report(str(path), [Problem("error", mark.line + 1 if mark else None, "yaml",
                                          str(getattr(e, "problem", e)), "yaml")])
    loc = _Locator(_lines(node) if node is not None else {}, d if isinstance(d, dict) else {})
    if not _structure(d, loc, out):
        return Report(str(path), out)
    _rules(d, loc, out)
    # the safety guard on every display text, also when an earlier rule fails (procedure.validate runs it last)
    seen = set()
    try:
        ghits = _guard_hits(d)
    except Exception:  # noqa: BLE001 - a field of an odd type: procedure.load below reports what it can
        ghits = []
    for where, text_, rules in ghits:
        seen.add((where, tuple(rules)))
        out.append(Problem("error", loc.where(where), where,
                           f"{text_!r} breaks the assistant safety guard ({', '.join(rules)}; CYCLE.md Rule 5)",
                           "guard"))
    # pass 3: procedure.load, the authority
    try:
        P.load(path)
    except P.ProcedureTextError as e:
        for where, text_, rules in e.hits:
            if (where, tuple(rules)) not in seen:
                out.append(Problem("error", loc.where(where), where,
                                   f"{text_!r} breaks the assistant safety guard ({', '.join(rules)}; CYCLE.md Rule 5)",
                                   "guard"))
    except AssertionError as e:  # report it unless pass 2 already flagged the same step or error
        msg, line = str(e), loc.message(str(e))
        if not any(p.level == "error" and (line is None or p.line == line) for p in out):
            out.append(Problem("error", line, "procedure.validate", msg, "validate"))
    except (KeyError, TypeError, ValueError) as e:
        if not any(p.level == "error" for p in out):
            out.append(Problem("error", None, "procedure.load", f"{type(e).__name__}: {e}", "load"))
    _engine_and_site(d, loc, out, strict)
    return Report(str(path), out)
