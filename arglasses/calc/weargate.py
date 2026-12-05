"""Wear gate: a per-tier status line read from the user's own safety records (CYCLE.md Rule 5; cycles/c003/rule-review/P5.md).

    python3 -m calc.weargate              # the status of both tiers
    python3 -m calc.weargate --sha lofi   # the config_sha256 a lofi wear-gate.yaml must carry today

status(tier) is 'open' only if build/<tier>/safety/wear-gate.yaml meets P5 (a)-(c); otherwise it is
'closed: <first missing item>'. 'Open' means the user's records are complete and bound to this design revision. It is
not a safety approval, and it never changes a score, a claimed score or the evidence %: the scorecard prints it and
nothing reads it. build/lofi/safety/ and build/hifi/safety/ belong to the user (Rule 5): this module only reads them,
and no work item may write there.

The file, written by the user:

    revision: 1.1                     # (a) = revision in designs/<tier>/params.yaml
    config_sha256: <64 hex>           # (a) = config_sha256(tier): head-worn part identity and the safety.* leaves
    tests:                            # (b) every required test, each with all TEST_FIELDS, result pass, and a log file
      M26: {date: 2027-01-10, operator: ..., lab_or_site: ..., part_lot_or_serial: ..., revision: 1.1, result: pass,
            log: build/lofi/safety/m26-marking.pdf}
      ...
    site_acceptance:                  # (c) the site's written acceptance; its log is the employer's certification
      {workplace: ..., certifier: ..., date: ..., revision: 1.1, log: build/lofi/safety/site-acceptance.pdf}

Required tests (P5 (b)). LoFi: M26 (Z87+ marking read on the delivered protector), M12-HF (lateral check, 1.5 mm rod
at the Z87.1 sec. 9.10 positions on a headform), M12 (5-user try-on), and NO-ATTACH (nothing attached to the delivered
protector, route C) or ASWORN-LAB (a sec. 5.6 lab report on the as-worn assembly). HiFi: FM-1 (fit, seal and impact
screen with the head unit installed) and GOGGLE-MARK (marking read on the delivered goggle).
A log path is read from the repository root (build/<tier>/safety/...) or, without that prefix, from
build/<tier>/safety/; it must be a file inside build/<tier>/safety/ other than wear-gate.yaml.

site_acceptance (P5 (c)): its log must be the employer's written certification of hazard assessment under
29 CFR 1910.132(d)(2): "The employer shall verify that the required workplace hazard assessment has been performed
through a written certification that identifies the workplace evaluated; the person certifying that the evaluation has
been performed; the date(s) of the hazard assessment; and, which identifies the document as a certification of hazard
assessment" (eCFR, read 2026-12-05 through the eCFR versioner API; the P14 ruling, cycles/c004/rule-review/P14.md (e)). The gate checks
the P5 fields (workplace, certifier, date, revision, log) and that the log file exists. It checks neither the document
nor its legal basis: it cannot read the document (so it does not check the fourth element), and the regulation
certifies a hazard assessment, not this device. The user's own records decide both. P14(e): there is no `document`
field; SITE_FIELDS is unchanged.

config_sha256 (P14(d), cycles/c004/rule-review/P14.md) binds the identity of the worn configuration, not its commerce
text. It is a sha256 over (1) each head_worn bom.csv row, in file order: item, ref_id, qty, head_worn, kind; (2) the one
data/ record that row's ref_id names (calc.metrics._bom_id; a ref_id with a '<file>.yaml#' prefix must name a record of
that file): its id, name and vendor, and the v of every spec whose key starts with z87 (no record, or several: the gate
reads 'closed: <ref_id> names no single data record'); (3) the safety.* leaves (v, src, tag), as in P5. Not bound:
unit_usd, seen, source, notes, owned and every other record field, so a re-price or a price note leaves the gate
open, while another protector record, its name or vendor, its z87 marking, a qty or a new head-worn row closes it until
the user re-checks and writes the new hash. FROZEN: from the first commit of any build/<tier>/safety/wear-gate.yaml this
recipe changes only with a Rule-changes entry and a STATE.md user decision, because a change closes every gate.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml

from .params import ROOT, load_bom, load_params

TIERS = ("lofi", "hifi")
GATE_FILE = "wear-gate.yaml"
REQUIRED = {"lofi": ("M26", "M12-HF", "M12", ("NO-ATTACH", "ASWORN-LAB")), "hifi": ("FM-1", "GOGGLE-MARK")}
TEST_FIELDS = ("date", "operator", "lab_or_site", "part_lot_or_serial", "revision", "result", "log")
SITE_FIELDS = ("workplace", "certifier", "date", "revision", "log")
# P14(d), module docstring: the bom.csv columns and data/ record fields config_sha256 binds (FROZEN with the first
# wear-gate.yaml: a change is a Rule-changes entry plus a STATE.md user decision)
BOM_KEYS = ("item", "ref_id", "qty", "head_worn", "kind")
RECORD_KEYS = ("id", "name", "vendor")
SPEC_PREFIX = "z87"


class NoSingleRecord(ValueError):
    """A head-worn bom.csv row whose ref_id names no data/ record, or several."""

    def __init__(self, ref_id: str):
        super().__init__(f"{ref_id} names no single data record")
        self.ref_id = ref_id


def safety_dir(tier: str, root: Path = ROOT) -> Path:
    return Path(root) / "build" / tier / "safety"


def _records(root: Path) -> dict:
    """data/ records keyed '<file>.yaml#<id>': the repository's (calc.sources.records), or a test tree's own data/."""
    from . import sources
    root = Path(root)
    if root.resolve() == ROOT.resolve() or not (root / "data").is_dir():
        return sources.records()
    out = {}
    for f in sorted((root / "data").glob("*.yaml")):
        for r in yaml.safe_load(f.read_text()) or []:
            if isinstance(r, dict) and "id" in r:
                out[f"{f.name}#{r['id']}"] = r
    return out


def _record_identity(ref_id: str, recs: dict) -> dict:
    """P14(d) (2): id, name, vendor and the z87* spec values of the one record a head-worn row's ref_id names."""
    from .metrics import _bom_id
    rid = _bom_id(ref_id)
    head = ref_id.strip().split("#")[0] if "#" in ref_id else None
    hits = [k for k in recs if k.split("#", 1)[1] == rid and (head is None or k.split("#", 1)[0] == head)]
    if not rid or len(hits) != 1:
        raise NoSingleRecord(ref_id)
    r = recs[hits[0]]
    specs = r.get("specs") or {}
    z87 = {k: (v.get("v") if isinstance(v, dict) else v) for k, v in sorted(specs.items()) if str(k).startswith(SPEC_PREFIX)}
    return {**{k: r.get(k) for k in RECORD_KEYS}, SPEC_PREFIX: z87}  # exactly P14(d) (2): no file name


def config_sha256(tier: str, root: Path = ROOT) -> str:
    """sha256 over the head_worn bom.csv rows (BOM_KEYS, in file order), the identity of the one data/ record each row
    names (RECORD_KEYS and its z87* spec values) and the safety.* leaves (v, src, tag) of designs/<tier>/ (P14(d)).
    Another head-worn part, record, name, vendor, z87 marking or qty, or any safety.* value or source, changes it and
    closes the gate; a re-price, a new listing or a notes edit does not. Raises NoSingleRecord for a row whose ref_id
    names no single record."""
    root = Path(root)
    bom = load_bom(tier, root / "designs" / tier / "bom.csv")
    p = load_params(tier, root / "designs" / tier / "params.yaml")
    recs = _records(root)
    rows = [[getattr(b, k) for k in BOM_KEYS] + [_record_identity(b.ref_id, recs)] for b in bom if b.head_worn]
    safety = {k: [l.v, l.src, l.tag] for k, l in sorted(p.leaves.items()) if k.startswith("safety.")}
    blob = json.dumps({"head_worn_bom": rows, "safety": safety}, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def _rev(x) -> str:
    return "" if x is None else str(x).strip()


def _log_ok(log, tier: str, root: Path) -> bool:
    if not isinstance(log, str) or not log.strip():
        return False
    base = safety_dir(tier, root).resolve()
    s = log.strip()
    f = (Path(root) / s if s.startswith("build/") else base / s).resolve()
    return f.is_file() and f.is_relative_to(base) and f != base / GATE_FILE


def _record_gap(name: str, rec, fields: tuple, rev: str, tier: str, root: Path, need_pass: bool) -> str | None:
    """The first missing item of one test or of site_acceptance, or None when it is complete."""
    if not isinstance(rec, dict):
        return f"{name} missing"
    for k in fields:
        if rec.get(k) in (None, ""):
            return f"{name} has no {k}"
    if need_pass and str(rec.get("result")).strip().lower() != "pass":
        return f"{name} result is {rec.get('result')!r}, not pass"
    if _rev(rec.get("revision")) != rev:
        return f"{name} revision {_rev(rec.get('revision'))} != params.yaml revision {rev}"
    if not _log_ok(rec.get("log"), tier, root):
        return f"{name} log {rec.get('log')!r} is not a file under build/{tier}/safety/"
    return None


def _tests(d: dict) -> dict:
    t = d.get("tests")
    if isinstance(t, list):  # also accept a list of {id: ..., ...}
        return {x.get("id"): x for x in t if isinstance(x, dict)}
    return t if isinstance(t, dict) else {}


def status(tier: str, root: Path = ROOT) -> str:
    """'open' or 'closed: <first missing item>' (module docstring). Reads only; never raises on a bad file."""
    root = Path(root)
    f = safety_dir(tier, root) / GATE_FILE
    if not f.is_file():
        return f"closed: no build/{tier}/safety/{GATE_FILE}"
    try:
        d = yaml.safe_load(f.read_text())
    except yaml.YAMLError:
        return f"closed: build/{tier}/safety/{GATE_FILE} does not parse"
    if not isinstance(d, dict):
        return f"closed: build/{tier}/safety/{GATE_FILE} is not a mapping"
    try:
        rev = _rev(load_params(tier, root / "designs" / tier / "params.yaml").raw.get("revision"))
        sha = config_sha256(tier, root)
    except NoSingleRecord as e:
        return f"closed: {e}"
    except (OSError, yaml.YAMLError, ValueError) as e:
        return f"closed: design files unreadable ({type(e).__name__})"
    # (a) bound to this revision and this head-worn configuration
    if _rev(d.get("revision")) != rev:
        return f"closed: revision {_rev(d.get('revision')) or '(none)'} != params.yaml revision {rev}"
    if str(d.get("config_sha256") or "").strip().lower() != sha:
        return (f"closed: config_sha256 does not match the head-worn BOM rows and safety.* leaves "
                f"(python3 -m calc.weargate --sha {tier})")
    # (b) every required test
    tests = _tests(d)
    for req in REQUIRED[tier]:
        alts = req if isinstance(req, tuple) else (req,)
        gaps = [_record_gap(f"test {a}", tests.get(a), TEST_FIELDS, rev, tier, root, True) for a in alts]
        if all(gaps):
            return "closed: " + (gaps[0] if len(alts) == 1 else f"none of {' / '.join(alts)} complete ({gaps[0]})")
    # (c) the site's written acceptance
    if "site_acceptance" not in d:
        return "closed: no site_acceptance"
    gap = _record_gap("site_acceptance", d.get("site_acceptance"), SITE_FIELDS, rev, tier, root, False)
    return f"closed: {gap}" if gap else "open"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--sha"]:
        for tier in argv[1:] or TIERS:
            try:
                print(f"{tier} {config_sha256(tier)}")
            except NoSingleRecord as e:
                print(f"{tier} closed: {e}")
        return
    for tier in TIERS:
        if (ROOT / "designs" / tier / "params.yaml").exists():
            print(f"{tier}: wear gate {status(tier)}")


if __name__ == "__main__":
    main()
