"""Check the evidence chain: design params cite data records or URLs; data records cite URLs.

    python3 -m calc.sources            # lint designs, BOMs, sim model; exit 1 on errors

Accepted `src` forms and their grade (see calc/params.py Leaf.grade for the tag rules):
  https://...                                   a web source (1.0); placeholders like https://... or example.com fail (0)
  data/<slug>.yaml#<id>                         a record exists (1.0). When it backs a number (a numeric param or a
                                                BOM price) it grades 0.5: it names no field, so no value is checked.
                                                Cite .<spec_key> or .price_usd instead
  data/<slug>.yaml#<id>.<spec_key>              the record has that spec and its value is not null (null fails, 0).
                                                A numeric value is checked against it: a number must match within 2%;
                                                a list of numbers must contain it within 2% (a two-number list is also
                                                read as a range); a mismatch fails (0). A number citing a spec that
                                                holds text or another non-number is not checked and grades at most
                                                0.5. Grade: the lower of that, the spec's tag grade and
                                                src_form_grade(the spec's own src)
  data/<slug>.yaml#<id>.price_usd               the record has a price and it matches this one within 5% (a mismatch
                                                fails, 0). Grade: src_form_grade(the record's price_src); none gives 0
  research/<slug>.md[#anchor]                   a research note exists (0.5: a note is not a primary source)
  MEASURED: <path>                              a measurement log file inside the repo exists (1.0; a directory, a
                                                missing file or a path outside the repo fails, 0)
  derived: <how>                                computed from other sourced values (0.5 unless the scorer can trace it)
  ASSUMED: ... / UNVERIFIED: ...                0 / 0.5

A cited record value grades no higher than the record's own source. src_form_grade(src) grades the src string stored
in a record (a spec's src, or price_src). The lowest rule that applies wins:
  empty or missing (a spec stored as a bare value has no src),
  ASSUMED..., not ... (e.g. "not published")                        0.0
  https://... (first token a URL; no placeholder anywhere)          1.0; 0.5 if the text after the URL mentions
                                                                    "recall"; a malformed or placeholder URL fails (0)
  MEASURED: <path>                                                  as above: 1.0 if the log file exists, else fails (0)
  data/<slug>.yaml#<id>[.<key>]                                     the grade of check() on that reference, with the
                                                                    record's value checked against it (a bare
                                                                    reference backing a number: 0.5), following at most
                                                                    3 record-to-record hops; 0.5 if the text after the
                                                                    reference mentions "recall". A mismatch, a missing
                                                                    record, a cycle or a deeper chain fails (0)
  derived... that mentions an ASSUMED input                         0.0 (data/ tags such specs ASSUMED)
  derived..., UNVERIFIED..., or anything mentioning "recall"        0.5
  any other form                                                    0.5
A failure inside a record's own source is reported as an error on the citation, so the linter says why it grades 0.
Tag grades: none 1.0, UNVERIFIED 0.5, CONFLICT 0.5, ASSUMED 0.0, any other tag 0.5.
"""
from __future__ import annotations

import re
import sys
from functools import lru_cache

import yaml

from .params import ROOT, Leaf, load_bom, load_params

URL = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/\S*)?$")
PLACEHOLDER = re.compile(r"example\.(com|org)|https?://\.\.\.|https?://x+(?![\w.-])|<url>|\bTODO\b", re.I)
TAG_GRADE = {None: 1.0, "": 1.0, "UNVERIFIED": 0.5, "CONFLICT": 0.5, "ASSUMED": 0.0}
DATA_SPEC = re.compile(r"^data/([\w.-]+\.yaml)#([\w.+-]+?)(?:\.([a-z][a-z0-9_]*))?$")
MAX_HOPS = 3  # record-to-record data/ hops src_form_grade follows before it gives up (grade 0)


@lru_cache(maxsize=None)
def records() -> dict[str, dict]:
    out = {}
    for f in sorted((ROOT / "data").glob("*.yaml")):
        try:
            for r in yaml.safe_load(f.read_text()) or []:
                if isinstance(r, dict) and "id" in r:
                    out[f"{f.name}#{r['id']}"] = r
        except yaml.YAMLError:
            continue
    return out


def _spec_val(spec):
    if isinstance(spec, dict):
        tag = spec.get("tag") or None
        return spec.get("v"), (tag.upper() if isinstance(tag, str) else tag)
    return spec, None


def _spec_src(spec):
    return spec.get("src") if isinstance(spec, dict) else None


def _measured(s: str) -> tuple[float, str | None]:
    rest = s.split(":", 1)[1].split() if ":" in s else []
    path = rest[0] if rest else ""
    f = (ROOT / path).resolve() if path else None
    if f is None or not f.is_file() or not f.is_relative_to(ROOT.resolve()):
        return 0.0, f"measurement log not found: {path!r} (want a log file inside the repo)"
    return 1.0, None


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _value_check(s: str, v, value) -> tuple[float, str | None]:
    """(cap, error) for a numeric param or BOM value checked against the cited record spec's value v."""
    if not _is_num(value):
        return 1.0, None  # text, lists, null: compared by a person, not here (unchanged)
    near = lambda x: abs(value - x) <= 0.02 * max(abs(x), 1e-9)
    if isinstance(v, (int, float)):
        return (1.0, None) if near(v) else (0.0, f"{s} says {v}, param says {value}")
    if isinstance(v, list) and v and all(_is_num(x) for x in v):
        lo, hi = min(v), max(v)
        if any(near(x) for x in v) or (len(v) == 2 and lo - 0.02 * abs(lo) <= value <= hi + 0.02 * abs(hi)):
            return 1.0, None
        return 0.0, f"{s} says {v}, param says {value}"
    return 0.5, None  # a number citing text or another non-number: not checked


def src_form_grade(src, depth: int = 0, value=None) -> float:
    """Grade of the src string stored in a data record (a spec's src or a record's price_src), by its form.

    The cap on what citing that record can earn: see the module docstring. depth counts the record-to-record data/
    hops already followed; value, if given, is checked against a data/ reference's value as check() does."""
    return _form_grade(src, depth, value, frozenset())[0]


def _form_grade(src, depth: int, value, seen: frozenset) -> tuple[float, str | None]:
    """(grade, error) of a record's own src. error says why a broken source grades 0."""
    s = str(src).strip() if src is not None else ""
    if not s:
        return 0.0, None
    up, low = s.upper(), s.lower()
    if up.startswith("ASSUMED") or low.startswith("not "):
        return 0.0, None
    first = s.split()[0]
    is_url = re.match(r"https?://", low) is not None
    tail = low[len(first):] if is_url or s.startswith("data/") else low  # a URL or key may contain "recall"
    cap = 0.5 if "recall" in tail else 1.0
    if is_url:  # a web source; a malformed or placeholder URL fails, as in check()
        if not URL.match(first):
            return 0.0, f"malformed URL {first!r}"
        if PLACEHOLDER.search(s):
            return 0.0, f"placeholder URL {s!r}"
        return cap, None
    if up.startswith("MEASURED"):
        g, err = _measured(s)
        return (0.0, err) if err else (min(cap, g), None)
    if s.startswith("data/"):
        if depth >= MAX_HOPS:
            return 0.0, f"data reference chain deeper than {MAX_HOPS} hops at {first}"
        g, err = _check(first, value, depth + 1, seen)
        return (0.0, err) if err else (min(cap, g), None)
    if low.startswith("derived") and "assumed" in low:
        return 0.0, None  # a derivation is no better than its ASSUMED input (data/ tags such specs ASSUMED)
    return 0.5, None  # derived..., UNVERIFIED..., a recall, or any other form


def check(src: str | None, value=None) -> tuple[float, str | None]:
    """(grade, error). error is None when the source is acceptable."""
    return _check(src, value, 0, frozenset())


def _check(src, value, depth: int, seen: frozenset) -> tuple[float, str | None]:
    s = (src or "").strip()
    if not s:
        return 0.0, None
    up = s.upper()
    if up.startswith("ASSUMED"):
        return 0.0, None
    if up.startswith("UNVERIFIED"):
        return 0.5, None
    if up.startswith("DERIVED"):
        return 0.5, None
    if up.startswith("MEASURED"):
        return _measured(s)
    if s.startswith("research/"):
        return (0.5, None) if (ROOT / s.split("#")[0]).exists() else (0.0, f"no such note {s}")
    if s.startswith("data/"):
        m = DATA_SPEC.match(s)
        if not m:
            return 0.0, f"bad data reference {s!r} (want data/<file>.yaml#<id>[.<spec_key>])"
        key = f"{m.group(1)}#{m.group(2)}"
        rec = records().get(key)
        if rec is None:
            return 0.0, f"no record {key}"
        if m.group(3):
            ref = f"{key}.{m.group(3)}"
            if ref in seen:
                return 0.0, f"data reference cycle through {ref}"
            seen = seen | {ref}
        if m.group(3) == "price_usd":
            v = rec.get("price_usd")
            if v is None:
                return 0.0, f"record {key} has no price"
            if isinstance(value, (int, float)) and abs(value - v) > 0.05 * max(abs(v), 1e-9):
                return 0.0, f"{s} says ${v}, BOM says ${value}"
            g, err = _form_grade(rec.get("price_src"), depth, v, seen)
            return (0.0, f"{s}: the record's own price_src fails: {err}") if err else (g, None)
        if m.group(3):
            specs = rec.get("specs") or {}
            if m.group(3) not in specs:
                return 0.0, f"record {key} has no spec {m.group(3)}"
            v, tag = _spec_val(specs[m.group(3)])
            if v is None:
                return 0.0, f"{s}: record spec has no value"
            cap, err = _value_check(s, v, value)
            if err:
                return 0.0, err
            g, err = _form_grade(_spec_src(specs[m.group(3)]), depth, v, seen)
            if err:
                return 0.0, f"{s}: the record's own src fails: {err}"
            return min(TAG_GRADE.get(tag, 0.5), g, cap), None
        return (0.5, None) if _is_num(value) else (1.0, None)  # a bare record backs no particular number
    if URL.match(s.split()[0]):
        if PLACEHOLDER.search(s):
            return 0.0, f"placeholder URL {s!r}"
        return 1.0, None
    return 0.0, f"unrecognised source {s!r}"


def leaf_grade(l: Leaf) -> tuple[float, str | None]:
    tag = (l.tag or "").upper()
    g, err = check(l.src, l.v)
    if tag in ("ASSUMED",):
        g = 0.0
    elif tag in ("UNVERIFIED", "CONFLICT"):
        g = min(g, 0.5)
    return g, err


def lint() -> list[str]:
    errs = []
    for tier in ("lofi", "hifi"):
        if not (ROOT / "designs" / tier / "params.yaml").exists():
            continue
        p = load_params(tier)
        for k, l in p.leaves.items():
            if l.src:
                _, e = leaf_grade(l)
                if e:
                    errs.append(f"designs/{tier}/params.yaml {k}: {e}")
        for b in load_bom(tier):
            if b.source and not b.source.upper().startswith(("ASSUMED", "UNVERIFIED")):
                _, e = check(b.source.split()[0], b.unit_usd)
                if e:
                    errs.append(f"designs/{tier}/bom.csv {b.item}: {e}")
    errs += lint_data()
    model = yaml.safe_load((ROOT / "assistant" / "sim" / "model.yaml").read_text())
    for k, v in model.items():
        _, e = check(v.get("src"), v.get("v"))
        if e:
            errs.append(f"assistant/sim/model.yaml {k}: {e}")
    return errs


DATA_REF = re.compile(r"data/([\w.-]+\.yaml)#([\w.+-]+)")


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def lint_data() -> list[str]:
    """Data files: each parses, ids are unique across data/, and every data/<file>#<id> mentioned resolves."""
    errs, seen = [], {}
    for f in sorted((ROOT / "data").glob("*.yaml")):
        try:
            recs = yaml.safe_load(f.read_text()) or []
        except yaml.YAMLError as e:
            errs.append(f"data/{f.name}: does not parse ({str(e).splitlines()[0]})")
            continue
        for r in recs:
            if not isinstance(r, dict) or "id" not in r:
                errs.append(f"data/{f.name}: a record has no id")
                continue
            if r["id"] in seen:
                errs.append(f"data/{f.name}#{r['id']}: id already used in data/{seen[r['id']]}")
            seen.setdefault(r["id"], f.name)
    have = records()
    for key, r in have.items():
        for s in _strings(r):
            for m in DATA_REF.finditer(s):
                ref = f"{m.group(1)}#{m.group(2)}"
                if ref in have:
                    continue
                base = ref.rsplit(".", 1)[0]
                if base in have and base != ref:
                    continue
                errs.append(f"data/{key}: mentions data/{ref}, which does not exist")
    return errs


def main():
    errs = lint()
    for e in errs:
        print("ERROR", e)
    print(f"{len(errs)} source errors; {len(records())} data records")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
