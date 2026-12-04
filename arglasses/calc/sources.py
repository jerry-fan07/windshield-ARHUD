"""Check the evidence chain: design params cite data records or URLs; data records cite URLs.

    python3 -m calc.sources            # lint designs, BOMs, sim model; exit 1 on errors

Accepted `src` forms and their grade (see calc/params.py Leaf.grade for the tag rules):
  https://...                                   a web source (1.0); placeholders like https://... or example.com fail (0)
  data/<slug>.yaml#<id>                         a record exists (1.0, or the record's own tag)
  data/<slug>.yaml#<id>.<spec_key>              the record has that spec and its value matches this one within 2% (1.0
                                                or the spec's tag grade); a mismatch fails (0)
  research/<slug>.md[#anchor]                   a research note exists (0.5: a note is not a primary source)
  MEASURED: <path>                              a measurement log in the repo exists (1.0)
  derived: <how>                                computed from other sourced values (0.5 unless the scorer can trace it)
  ASSUMED: ... / UNVERIFIED: ...                0 / 0.5
"""
from __future__ import annotations

import re
import sys
from functools import lru_cache

import yaml

from .params import ROOT, Leaf, load_bom, load_params

URL = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/\S*)?$")
PLACEHOLDER = re.compile(r"example\.(com|org)|https?://\.\.\.|https?://x+\b|<url>|TODO", re.I)
TAG_GRADE = {None: 1.0, "": 1.0, "UNVERIFIED": 0.5, "CONFLICT": 0.5, "ASSUMED": 0.0}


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
        return spec.get("v"), (spec.get("tag") or None)
    return spec, None


def check(src: str | None, value=None) -> tuple[float, str | None]:
    """(grade, error). error is None when the source is acceptable."""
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
        path = s.split(":", 1)[1].strip().split()[0] if ":" in s else ""
        return (1.0, None) if path and (ROOT / path).exists() else (0.0, f"measurement log not found: {path!r}")
    if s.startswith("research/"):
        return (0.5, None) if (ROOT / s.split("#")[0]).exists() else (0.0, f"no such note {s}")
    if s.startswith("data/"):
        m = re.match(r"^data/([\w.-]+\.yaml)#([\w.+-]+?)(?:\.([a-z][a-z0-9_]*))?$", s)
        if not m:
            return 0.0, f"bad data reference {s!r} (want data/<file>.yaml#<id>[.<spec_key>])"
        key = f"{m.group(1)}#{m.group(2)}"
        rec = records().get(key)
        if rec is None:
            return 0.0, f"no record {key}"
        if m.group(3) == "price_usd":
            v = rec.get("price_usd")
            if v is None:
                return 0.0, f"record {key} has no price"
            if isinstance(value, (int, float)) and abs(value - v) > 0.05 * max(abs(v), 1e-9):
                return 0.0, f"{s} says ${v}, BOM says ${value}"
            return 1.0, None
        if m.group(3):
            specs = rec.get("specs") or {}
            if m.group(3) not in specs:
                return 0.0, f"record {key} has no spec {m.group(3)}"
            v, tag = _spec_val(specs[m.group(3)])
            if isinstance(value, (int, float)) and not isinstance(value, bool) and isinstance(v, (int, float)):
                if abs(value - v) > 0.02 * max(abs(v), 1e-9):
                    return 0.0, f"{s} says {v}, param says {value}"
            return TAG_GRADE.get(tag, 0.5), None
        return 1.0, None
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
