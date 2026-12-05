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
    config_sha256: <64 hex>           # (a) = config_sha256(tier): the head-worn BOM rows and the safety.* leaves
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
29 CFR 1910.132(d)(2), which (eCFR, read 2026-12-05) "identifies the workplace evaluated; the person certifying that the
evaluation has been performed; the date(s) of the hazard assessment; and, which identifies the document as a
certification of hazard assessment". The gate checks the P5 fields (workplace, certifier, date, revision, log) and that
the log file exists; it cannot read the document, so it does not check the fourth element, and the regulation
certifies a hazard assessment, not this device: the user's own records decide both.

config_sha256 binds every column of each head_worn bom.csv row except the price read (unit_usd, seen): item, ref_id,
qty, source (the listing bought), owned, head_worn, notes (e.g. the attachment route) and kind, plus the safety.* leaves
(v, src, tag). A re-price alone leaves the gate open; a new source cell or note closes it until the user re-checks and
writes the new hash (P5 (a) says 'the head_worn: true BOM rows'; the price exclusion is a cycle-3 fixer choice, logged
under Rule changes for the judge to confirm).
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
# every bom.csv column of a head-worn row but the price read (unit_usd, seen): module docstring
BOM_KEYS = ("item", "ref_id", "qty", "source", "owned", "head_worn", "notes", "kind")


def safety_dir(tier: str, root: Path = ROOT) -> Path:
    return Path(root) / "build" / tier / "safety"


def config_sha256(tier: str, root: Path = ROOT) -> str:
    """sha256 over the head_worn bom.csv rows (BOM_KEYS: every column but unit_usd and seen, in file order) and the
    safety.* leaves (v, src, tag) of designs/<tier>/. Changing the protector, a clip, a mount line or any head-worn part,
    its listing (source) or notes, or any safety.* value or source, changes it and closes the gate."""
    root = Path(root)
    bom = load_bom(tier, root / "designs" / tier / "bom.csv")
    p = load_params(tier, root / "designs" / tier / "params.yaml")
    rows = [[getattr(b, k) for k in BOM_KEYS] for b in bom if b.head_worn]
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
            print(f"{tier} {config_sha256(tier)}")
        return
    for tier in TIERS:
        if (ROOT / "designs" / tier / "params.yaml").exists():
            print(f"{tier}: wear gate {status(tier)}")


if __name__ == "__main__":
    main()
