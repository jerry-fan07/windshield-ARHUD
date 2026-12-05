"""P5 (cycles/c003/rule-review/P5.md): the R-SAF-1 z87 check in calc/metrics.py and the wear gate in calc/weargate.py.

The gate tests build their own tree under tmp_path through the root parameter: nothing here creates a file under the
repository's build/<tier>/safety/ (CYCLE.md Rule 5)."""
from __future__ import annotations

import copy
import csv
import shutil

import pytest
import yaml

from calc import metrics as M
from calc import sources, weargate
from calc.params import ROOT, Params, _walk, load_bom, load_params, load_requirements

TIERS = ("lofi", "hifi")
STD = "data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text"


def _with_z87(tier, src, v=True, tag=None):
    p = load_params(tier)
    raw = copy.deepcopy(p.raw)
    raw["safety"]["z87"] = {"v": v, "src": src, **({"tag": tag} if tag else {})}
    leaves = {}
    _walk(raw, "", leaves)
    return Params(tier, raw, leaves)


def _protector(tier):
    """(file, id, key) of the safety.z87 citation in the current design."""
    m = sources.DATA_SPEC.match(str(load_params(tier).leaves["safety.z87"].src).split()[0])
    return m.group(1), m.group(2), m.group(3)


def _hard_fails(tier, p, monkeypatch, tmp_path):
    from eval import score as S
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))  # no sim results: only the hard rows matter here
    monkeypatch.setattr(S, "load_params", lambda t: p)
    return S.score_tier(tier, load_requirements())["hard_fail"]


# ------------------------------------------------------------------------------------------------- z87 (R-SAF-1)

@pytest.mark.parametrize("tier", TIERS)
def test_current_design_keeps_z87_credit(tier, monkeypatch, tmp_path):
    p = load_params(tier)
    v, how = M.z87(p, load_bom(tier))
    assert v is True, how
    assert "R-SAF-1" not in _hard_fails(tier, p, monkeypatch, tmp_path)


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("src", [
    "ASSUMED: nothing",
    f"{STD}.accessory_must_be_tested_as_worn",  # the standard's text, not a protector's marking
    f"{STD}.hv_goggle_mps",
    "MEASURED: README.md",
    "data/eye-protection-integration.yaml#eyepro-mcr-og110af.z87",  # a protector record that is not a BOM line
    "https://www.mcrsafety.com/us/en/products/eyewear/og110af",  # a URL, however good, is not the bought part
])
def test_z87_citations_that_hard_fail(tier, src, monkeypatch, tmp_path):
    p = _with_z87(tier, src)
    v, how = M.z87(p, load_bom(tier))
    assert v is False, how
    assert "R-SAF-1" in _hard_fails(tier, p, monkeypatch, tmp_path)


@pytest.mark.parametrize("tier", TIERS)
def test_z87_false_or_not_head_worn(tier):
    f, rid, key = _protector(tier)
    assert M.z87(_with_z87(tier, f"data/{f}#{rid}.{key}", v=False), load_bom(tier))[0] is False
    bom = [b for b in load_bom(tier)]
    for b in bom:
        if b.ref_id.split("#")[-1] == rid:
            b.head_worn = False
    assert M.z87(load_params(tier), bom)[0] is False


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("bad", ["MEASURED: README.md", "MEASURED: build/{other}/safety/m26.yaml",
                                 "MEASURED: build/{tier}/safety/../../../README.md"])
def test_measured_spec_outside_the_tier_safety_dir_fails(tier, bad, monkeypatch):
    f, rid, key = _protector(tier)
    recs = copy.deepcopy(sources.records())
    recs[f"{f}#{rid}"]["specs"][key] = {"v": True, "src": bad.format(tier=tier, other=({"lofi", "hifi"} - {tier}).pop())}
    monkeypatch.setattr(sources, "records", lambda: recs)
    v, how = M.z87(load_params(tier), load_bom(tier))
    assert v is False, how
    # the same through a record-to-record hop
    recs[f"{f}#{rid}"]["specs"][key] = {"v": True, "src": f"data/{f}#{rid}.z87_hop"}
    recs[f"{f}#{rid}"]["specs"]["z87_hop"] = {"v": True, "src": "MEASURED: README.md"}
    assert M.z87(load_params(tier), load_bom(tier))[0] is False


# ------------------------------------------------------------------------------------------------- wear gate

def _tree(tmp_path, tier):
    for name in ("params.yaml", "bom.csv"):
        d = tmp_path / "designs" / tier
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "designs" / tier / name, d / name)
    s = weargate.safety_dir(tier, tmp_path)
    s.mkdir(parents=True, exist_ok=True)
    return s


def _complete(tmp_path, tier) -> dict:
    s = _tree(tmp_path, tier)
    rev = load_params(tier, tmp_path / "designs" / tier / "params.yaml").raw["revision"]
    tests = {}
    for req in weargate.REQUIRED[tier]:
        tid = req[0] if isinstance(req, tuple) else req
        (s / f"{tid}.log").write_text(f"{tid} record\n")
        tests[tid] = dict(date="2027-01-10", operator="A. Tester", lab_or_site="site lab", part_lot_or_serial="SN1",
                          revision=rev, result="pass", log=f"build/{tier}/safety/{tid}.log")
    (s / "acceptance.pdf").write_text("signed\n")
    return dict(revision=rev, config_sha256=weargate.config_sha256(tier, tmp_path), tests=tests,
                site_acceptance=dict(workplace="Hangar 2", certifier="EHS lead", date="2027-01-12", revision=rev,
                                     log="acceptance.pdf"))


def _write(tmp_path, tier, d):
    (weargate.safety_dir(tier, tmp_path) / weargate.GATE_FILE).write_text(yaml.safe_dump(d))
    return weargate.status(tier, root=tmp_path)


@pytest.mark.parametrize("tier", TIERS)
def test_gate_closed_without_a_file_and_open_when_complete(tier, tmp_path):
    _tree(tmp_path, tier)
    assert weargate.status(tier, root=tmp_path).startswith("closed: no build/")
    assert _write(tmp_path, tier, _complete(tmp_path, tier)) == "open"
    assert weargate.status(tier).startswith(("closed", "open"))  # the repository's own status reads without error


def _first(tier):
    r = weargate.REQUIRED[tier][0]
    return r[0] if isinstance(r, tuple) else r


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("case,expect", [
    ("missing_field", "has no operator"),
    ("fail_result", "not pass"),
    ("revision", "revision"),
    ("test_revision", "revision"),
    ("sha", "config_sha256"),
    ("missing_log", "log"),
    ("log_outside", "log"),
    ("no_site", "no site_acceptance"),
    ("site_field", "site_acceptance has no certifier"),
    ("missing_test", "missing"),
])
def test_gate_closed_with_the_reason(tier, case, expect, tmp_path):
    d = _complete(tmp_path, tier)
    t = d["tests"][_first(tier)]
    if case == "missing_field":
        del t["operator"]
    elif case == "fail_result":
        t["result"] = "fail"
    elif case == "revision":
        d["revision"] = "0.9"
    elif case == "test_revision":
        t["revision"] = "0.9"
    elif case == "sha":
        d["config_sha256"] = "0" * 64
    elif case == "missing_log":
        t["log"] = f"build/{tier}/safety/nothing-here.log"
    elif case == "log_outside":
        t["log"] = "README.md"
    elif case == "no_site":
        del d["site_acceptance"]
    elif case == "site_field":
        del d["site_acceptance"]["certifier"]
    elif case == "missing_test":
        del d["tests"][_first(tier)]
    s = _write(tmp_path, tier, d)
    assert s.startswith("closed: ") and expect in s, s


def test_lofi_route_alternatives(tmp_path):
    d = _complete(tmp_path, "lofi")
    assert "NO-ATTACH" in d["tests"] and _write(tmp_path, "lofi", d) == "open"
    d["tests"]["ASWORN-LAB"] = d["tests"].pop("NO-ATTACH")
    assert _write(tmp_path, "lofi", d) == "open"
    del d["tests"]["ASWORN-LAB"]
    assert "none of NO-ATTACH / ASWORN-LAB complete" in _write(tmp_path, "lofi", d)


@pytest.mark.parametrize("tier", TIERS)
def test_a_head_worn_change_closes_the_gate(tier, tmp_path):
    d = _complete(tmp_path, tier)
    assert _write(tmp_path, tier, d) == "open"
    bom = tmp_path / "designs" / tier / "bom.csv"
    with bom.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    worn = next(r for r in rows if r["head_worn"].strip().lower() == "true")
    worn["qty"] = str(float(worn["qty"] or 1) + 1)  # one more of a head-worn part
    with bom.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert "config_sha256" in weargate.status(tier, root=tmp_path)
    worn["qty"] = str(float(worn["qty"]) - 1)  # a price or notes edit leaves the worn configuration alone
    worn["unit_usd"], worn["notes"] = "1.0", "re-priced"
    with bom.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert weargate.status(tier, root=tmp_path) == "open"


def test_gate_only_reads(tmp_path):
    d = _complete(tmp_path, "hifi")
    _write(tmp_path, "hifi", d)
    before = sorted((p, p.stat().st_mtime_ns) for p in tmp_path.rglob("*"))
    for tier in TIERS:
        weargate.status(tier, root=tmp_path)
    assert sorted((p, p.stat().st_mtime_ns) for p in tmp_path.rglob("*")) == before


@pytest.mark.parametrize("tier", TIERS)
def test_gate_never_changes_score_claimed_or_evidence(tier, monkeypatch, tmp_path):
    from eval import score as S
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))
    reqs = load_requirements()
    out = []
    for st in ("open", "closed: no build/x/safety/wear-gate.yaml"):
        monkeypatch.setattr(weargate, "status", lambda t, root=ROOT, st=st: st)
        r = S.score_tier(tier, reqs)
        out.append((r["score"], r["claimed"], r["evidence"], r["hard_fail"], M.evidence(load_params(tier))))
    assert out[0] == out[1]
    assert "weargate" not in (ROOT / "calc" / "metrics.py").read_text()
