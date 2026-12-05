"""P5 (cycles/c003/rule-review/P5.md) as P12 amends it (cycles/c004/rule-review/P12.md): the R-SAF-1 z87 check in
calc/metrics.py; the wear gate in calc/weargate.py, with the P14(d) hash (cycles/c004/rule-review/P14.md).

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


def _cond1(monkeypatch):
    """Pass condition 1 whatever the chain grades, so a test reaches the chain check alone."""
    monkeypatch.setattr(sources, "leaf_grade", lambda leaf, *a, **k: (0.5, None))


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("bad", ["MEASURED: README.md", "MEASURED: build/{other}/safety/m26.yaml",
                                 "MEASURED: build/{tier}/safety/../../../README.md",
                                 "MEASURED: measurements/{tier}/m26.yaml#m26",
                                 "derived: marking read on the delivered unit, MEASURED: measurements/{tier}/m26.yaml#r1"])
def test_measured_spec_outside_the_tier_safety_dir_fails(tier, bad, monkeypatch):
    f, rid, key = _protector(tier)
    _cond1(monkeypatch)
    recs = copy.deepcopy(sources.records())
    other = ({"lofi", "hifi"} - {tier}).pop()
    recs[f"{f}#{rid}"]["specs"][key] = {"v": True, "src": bad.format(tier=tier, other=other)}
    monkeypatch.setattr(sources, "records", lambda: recs)
    v, how = M.z87(load_params(tier), load_bom(tier))
    assert v is False and "(P12)" in how, how
    # the same through a record-to-record hop, whether the hop is the first token or named later in a derived: text
    for src in (f"data/{f}#{rid}.z87_hop", f"derived: as data/{f}#{rid}.z87_hop says"):
        recs[f"{f}#{rid}"]["specs"][key] = {"v": True, "src": src}
        recs[f"{f}#{rid}"]["specs"]["z87_hop"] = {"v": True, "src": bad.format(tier=tier, other=other)}
        v, how = M.z87(load_params(tier), load_bom(tier))
        assert v is False and "(P12)" in how, (src, how)


P12_SRCS = ["MEASURED: build/{tier}/safety/m26.yaml", "MEASURED: measurements/{tier}/m26.yaml#m26",
            "derived: M26 marking read on the delivered unit, MEASURED: measurements/{tier}/m26.yaml#r1",
            "derived: M26 passed, build/{tier}/safety/m26.log",
            # the same log path where it does not start a whitespace token (cycle-4 red team): still a log
            "derived: M26 passed, log=build/{tier}/safety/m26.log",
            "derived: M26 passed, `build/{tier}/safety/m26.log`",
            "derived: M26 passed, see <build/{tier}/safety/m26.log>",
            "derived: M26 passed, ./build/{tier}/safety/m26.log",
            "derived: M26 passed, arglasses/build/{tier}/safety/m26.log"]


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("form", P12_SRCS)
@pytest.mark.parametrize("place", ["direct", "first-token hop", "derived-text hop", "wrapped hop", "params leaf"])
def test_p12_no_log_in_z87_chain(tier, form, place, monkeypatch, tmp_path):
    """P12 (cycles/c004/rule-review/P12.md, acceptance 1): no MEASURED token and no measurements/ or build/ path
    anywhere in the safety.z87 src chain, whatever measurement() would grade it (patched here to accept anything). Each
    form, placed in the cited spec, behind a first-token hop, behind a hop named in a derived: text, behind a hop
    written in backticks and before a full stop, or in the params leaf itself, makes z87 False with the P12 reason and
    hard-fails R-SAF-1."""
    monkeypatch.setattr(sources, "measurement", lambda *a, **k: (1.0, None))
    f, rid, key = _protector(tier)
    bad = form.format(tier=tier)
    recs = copy.deepcopy(sources.records())
    specs = recs[f"{f}#{rid}"]["specs"]
    p = load_params(tier)
    if place == "direct":
        specs[key] = dict(specs[key], src=bad)
    elif place == "params leaf":
        p = _with_z87(tier, bad)
    else:
        specs["z87_hop"] = {"v": True, "src": bad}
        hop = f"data/{f}#{rid}.z87_hop"
        specs[key] = dict(specs[key], src={"first-token hop": hop, "derived-text hop": f"derived: as {hop} records",
                                           "wrapped hop": f"derived: as `{hop}` records, see data/{f}#{rid}.z87_hop."}[place])
    monkeypatch.setattr(sources, "records", lambda: recs)
    v, how = M.z87(p, load_bom(tier))
    assert v is False and how.endswith("(P12)"), how
    assert "R-SAF-1" in _hard_fails(tier, p, monkeypatch, tmp_path)


def test_p12_hops_and_log_paths_found_wherever_they_sit():
    """The chain follows a data/ reference wherever it sits in the text, as calc.sources finds named inputs (in
    backticks, after '=', before a full stop), and bars a log path wherever it starts; a URL, or a path inside another
    path, is neither."""
    hop = ("a.yaml", "b", "z87_hop")
    for src in ("derived: as `data/a.yaml#b.z87_hop` records", "derived: as data/a.yaml#b.z87_hop.",
                "see=data/a.yaml#b.z87_hop;", "derived: as data/a.yaml#b.z87_hop says"):
        assert M._chain_hops(src) == [hop], src
    assert M._chain_hops("https://www.vendor-docs.org/data/a.yaml#b.z87_hop") == []
    for src in ("log=build/x.log", "log:build/x.log", "derived:build/x.log", "`build/x.log`", "<build/x.log>",
                "./build/x.log", "../build/x.log", "arglasses/build/x.log", "(measurements/lofi/m.yaml#r)",
                '"build/x.log"'):
        assert M._barred_token(f"derived: read, {src}"), src
    for src in ("https://www.vendor-docs.org/build/x", "rebuild/x", "prebuild/ok", "bench/build/x", "a-build/x",
                "no measurements yet", "built/x"):
        assert M._barred_token(f"derived: read, {src}") is None, src


@pytest.mark.parametrize("tier", TIERS)
def test_p12_a_url_containing_build_is_not_a_log(tier, monkeypatch):
    """P12 acceptance 3: a z87 spec src that is a URL containing /build/ still passes (no false positive)."""
    f, rid, key = _protector(tier)
    recs = copy.deepcopy(sources.records())
    specs = recs[f"{f}#{rid}"]["specs"]
    for src in ("https://www.vendor-docs.org/build/z87-marking.pdf",
                "https://www.vendor-docs.org/eyewear/build/og110af (read 2026-12-05)",
                "https://www.vendor-docs.org/eyewear/og110af (marking on the rebuild/ and prebuild/ pages; "
                "bench/build/ notes)"):
        specs[key] = dict(specs[key], src=src)
        monkeypatch.setattr(sources, "records", lambda: recs)
        assert M.z87_chain_hit(load_params(tier)) is None, src
        v, how = M.z87(load_params(tier), load_bom(tier))
        assert v is True, (src, how)


@pytest.mark.parametrize("tier", TIERS)
def test_p12_lint_reports_the_chain(tier, monkeypatch):
    """P12 acceptance 4: lint() on a z87 spec patched to carry a MEASURED src returns an error containing P12."""
    f, rid, key = _protector(tier)
    assert not any("safety.z87" in e for e in sources.lint())
    recs = copy.deepcopy(sources.records())
    recs[f"{f}#{rid}"]["specs"][key] = {"v": True, "src": f"MEASURED: measurements/{tier}/m26.yaml#m26"}
    monkeypatch.setattr(sources, "records", lambda: recs)
    errs = [e for e in sources.lint() if e.startswith(f"designs/{tier}/params.yaml safety.z87:")]
    assert any(e.endswith("(P12)") and "MEASURED: measurements/" in e for e in errs), errs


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


def _rows(tmp_path, tier):
    bom = tmp_path / "designs" / tier / "bom.csv"
    with bom.open(newline="") as fh:
        return bom, list(csv.DictReader(fh))


def _put(bom, rows):
    with bom.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _protector_row(rows, tier):
    _, rid, _ = _protector(tier)
    return next(r for r in rows if r["ref_id"].split("#")[-1] == rid)


@pytest.mark.parametrize("tier", TIERS)
def test_a_head_worn_change_closes_the_gate(tier, tmp_path):
    """P14(d): the hash binds part identity (item, ref_id, qty, head_worn, kind) and not commerce text."""
    d = _complete(tmp_path, tier)
    assert _write(tmp_path, tier, d) == "open"
    bom, rows = _rows(tmp_path, tier)
    worn = _protector_row(rows, tier)
    original = dict(worn)

    def rewrite(**cells):
        worn.clear()
        worn.update(original, **cells)
        _put(bom, rows)
        return weargate.status(tier, root=tmp_path)

    assert "config_sha256" in rewrite(qty=str(float(original["qty"] or 1) + 1))  # one more of a head-worn part
    assert rewrite() == "open"
    assert rewrite(unit_usd="4.99", seen="2027-01-01") == "open"  # a re-price leaves the worn configuration alone
    assert rewrite(notes=original["notes"] + " $7.00 -> $7.25") == "open"  # a price note
    assert rewrite(source="https://www.vendor-docs.org/another-seller", owned="true") == "open"  # another seller
    assert "config_sha256" in rewrite(item=original["item"] + " (other variant)")
    assert "config_sha256" in rewrite(head_worn="false")


@pytest.mark.parametrize("tier", TIERS)
def test_p14_d_hash_binds_the_record_identity_not_its_price(tier, tmp_path, monkeypatch):
    """P14(d): the protector record's name, vendor or z87 marking, or a new head-worn row, changes the hash; the
    record's price fields do not. Records are patched in memory (the tmp tree has no data/, so the repo's are used)."""
    f, rid, key = _protector(tier)
    _tree(tmp_path, tier)
    sha0 = weargate.config_sha256(tier, tmp_path)
    real = copy.deepcopy(sources.records())

    def with_record(**over):
        recs = copy.deepcopy(real)
        r = recs[f"{f}#{rid}"]
        for k, v in over.items():
            if k.startswith("spec_"):
                r["specs"][k[5:]] = v
            else:
                r[k] = v
        monkeypatch.setattr(sources, "records", lambda: recs)
        return weargate.config_sha256(tier, tmp_path)

    assert with_record() == sha0
    assert with_record(price_usd=4.99, price_src="https://www.vendor-docs.org/p", seen="2027-01-01") == sha0
    assert with_record(notes="re-listed at $7.25") == sha0
    assert with_record(name="another protector") != sha0
    assert with_record(vendor="another vendor") != sha0
    assert with_record(**{f"spec_{key}": {"v": False, "src": "https://www.vendor-docs.org/p"}}) != sha0
    assert with_record(**{"spec_z87_lens_marking": {"v": "Z87+", "src": "https://www.vendor-docs.org/p"}}) != sha0
    # P14(d) (2) binds id, name, vendor and the z87* values only: the record's data file name is not bound, so the same
    # record (ids are unique across data/) read from a renamed data file leaves the hash equal
    recs = copy.deepcopy(real)
    recs[f"renamed-{f}#{rid}"] = recs.pop(f"{f}#{rid}")
    monkeypatch.setattr(sources, "records", lambda: recs)
    if "#" not in _protector_row(_rows(tmp_path, tier)[1], tier)["ref_id"]:  # a HiFi ref_id names no file
        assert weargate.config_sha256(tier, tmp_path) == sha0
    monkeypatch.setattr(sources, "records", lambda: real)
    bom, rows = _rows(tmp_path, tier)
    new = dict(_protector_row(rows, tier), item="a second protector", qty="1")
    _put(bom, rows + [new])
    assert weargate.config_sha256(tier, tmp_path) != sha0  # a new head-worn row


@pytest.mark.parametrize("tier", TIERS)
def test_p14_d_a_record_swap_closes_the_gate(tier, tmp_path):
    """Before P14(d) a swap of the row to another record plus a re-price left the hash equal; now it changes it, and a
    ref_id that names no single data record closes the gate with that reason."""
    d = _complete(tmp_path, tier)
    assert _write(tmp_path, tier, d) == "open"
    bom, rows = _rows(tmp_path, tier)
    worn = _protector_row(rows, tier)
    # another protector record that exists in data/ (LoFi ref_ids carry a '<file>.yaml#' prefix, HiFi ones do not)
    other = "uvex-stealth-otg-s3971hs" if tier == "lofi" else "mcr-safety-og110af"
    worn.update(ref_id=("hifi-parts.yaml#" if tier == "lofi" else "") + other, unit_usd="4.99")
    _put(bom, rows)
    assert "config_sha256" in weargate.status(tier, root=tmp_path)
    worn.update(ref_id="no-such-record")
    _put(bom, rows)
    assert weargate.status(tier, root=tmp_path) == "closed: no-such-record names no single data record"
    worn.update(ref_id="cots-display-glasses.yaml#" + other)  # the right id under another file's prefix
    _put(bom, rows)
    assert "names no single data record" in weargate.status(tier, root=tmp_path)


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
    # the structural guarantee: nothing that scores reads the gate (eval/score.py render() prints it, score_tier does not)
    import inspect
    assert "weargate" not in (ROOT / "calc" / "metrics.py").read_text()
    for fn in (S.score_tier, S.credit, S.evidence, M.confidence, M.compute_all):
        assert "weargate" not in inspect.getsource(fn), fn.__name__
