"""Real SOPs as task graphs (assistant/procedures/real/): they load, every check is sourced, the scored set is unchanged.

The two files are hand-authored gold references (backlog B-10) traced to the CDC rRT-PCR IFU and FAA AC 43.13-1B
(type values from the Beech 1900D AMM as printed in NTSB AAR-04/01). See assistant/procedures/real/README.md.
"""
import re

import numpy as np
import pytest

from assistant.engine import Engine, Policy
from assistant.events import Obs
from assistant.procedure import HERE, load, load_all

REAL = HERE / "procedures" / "real"
CDC = REAL / "cdc_rtpcr_setup.yaml"
AC = REAL / "ac43_cable_rigging.yaml"
CHECKS = ("object", "value", "wells", "count", "detail")
# The three documents and their page counts (read 2026-12-04): a #page= anchor must exist in the document.
DOCS = {"https://www.fda.gov/media/134922/download": 80,
        "https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf": 646,
        "https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf": 216}
CITES = ("https://www.fda.gov/media/134922/download", "IFU p.", "AC 7-", "AC Table 7-", "AMM", "NTSB AAR-04/01")


@pytest.fixture(scope="module", params=[CDC, AC], ids=["cdc", "ac43"])
def proc(request):
    return load(request.param)


def _srcs(p):
    for s in p.steps:
        for k in CHECKS:
            d = getattr(s, k)
            if d:
                yield s, k, d


def test_both_load_and_validate():
    cdc, ac = load(CDC), load(AC)
    assert cdc.id == "CDC-RTPCR" and ac.id == "AC43-CABLE"
    assert len(cdc.steps) >= 20 and len(cdc.errors) >= 10
    assert len(ac.steps) >= 15 and len(ac.errors) >= 10


def test_load_all_unchanged():
    procs = load_all()
    assert len(procs) == 8
    assert not {p.id for p in procs} & {"CDC-RTPCR", "AC43-CABLE"}


def test_every_check_carries_a_src(proc):
    n = 0
    for s, k, d in _srcs(proc):
        assert str(d.get("src", "")).strip(), f"{proc.id}/{s.id}.{k} has no src"
        n += 1
    assert n >= 8


def test_every_numeric_expected_and_tol_is_sourced_or_assumed(proc):
    """Acceptance: each expected/tol cites the SOP document (paragraph or page) or says ASSUMED."""
    for s, k, d in _srcs(proc):
        if k == "value":
            for key in ("src", "tol_src"):
                txt = str(d.get(key, ""))
                assert any(c in txt for c in CITES) or "ASSUMED" in txt, f"{proc.id}/{s.id}.{key}: {txt!r}"
            if "wrong" in d:  # the injected value must be sourced and must fall outside the tolerance
                assert str(d.get("wrong_src", "")).strip(), f"{proc.id}/{s.id}: wrong value without wrong_src"
                assert abs(d["wrong"] - d["expected"]) > d["tol"], f"{proc.id}/{s.id}: wrong value inside tol"
        if k in ("count", "detail", "object", "wells"):
            assert any(c in d["src"] for c in CITES) or "ASSUMED" in d["src"], f"{proc.id}/{s.id}.{k}"
        geom = {"char_mm", "dist_mm", "size_mm", "barcode"} & set(d)
        if geom:
            assert str(d.get("sense_src", "")).strip(), f"{proc.id}/{s.id}.{k}: camera geometry without sense_src"


def test_page_anchors_exist_in_their_documents(proc):
    text = (CDC if proc.id == "CDC-RTPCR" else AC).read_text()
    links = re.findall(r"(https://[^\s#\"']+)#page=(\d+)", text)
    assert links
    for url, page in links:
        assert url in DOCS, url
        assert 1 <= int(page) <= DOCS[url], (url, page)


def test_every_commit_step_gates_its_error(proc):
    """Convention (procedure.py): the commit step verifies the step it commits, so the engine asks before the commit.
    The one exception is a commit inside the step (self_end), README gap G10."""
    for e in proc.errors:
        assert 2 <= e.severity <= 3 and 0 < e.rate < 1
        if e.commit != "self_end":
            assert e.step in proc.step(e.commit).verify, f"{proc.id}/{e.id}: commit {e.commit} does not verify {e.step}"


def test_cdc_volumes_follow_the_ifu_rule():
    """IFU p.17: N = n + 1 for n = 1..14; Figure 2 gives n = 12 per primer/probe set; TaqPath per-reaction volumes."""
    p = load(CDC)
    n = 12
    N = n + 1 if n <= 14 else n + 2
    per_rxn = {"mm_water": 8.5, "mm_pp_n1": 1.5, "mm_pp_n2": 1.5, "mm_pp_rp": 1.5, "mm_enzyme": 5.0}
    for sid, v in per_rxn.items():
        assert p.step(sid).value["expected"] == pytest.approx(N * v)
    assert sum(per_rxn[k] for k in ("mm_water", "mm_pp_n1", "mm_enzyme")) == pytest.approx(15.0)  # per tube
    assert p.step("mm_set_vol").value["expected"] == 15.0
    assert p.step("tpl_set_vol").value["expected"] == 5.0
    # Figure 1: 3 rows x 12 columns of mix; Figure 2: NTC column 1, S1-S10 columns 2-11, nCoVPC column 12
    assert (p.step("dispense_mm").wells["n"], p.step("ntc").wells["n"], p.step("tpl_add").wells["n"],
            p.step("pc_add").wells["n"]) == (36, 3, 30, 3)


def test_engine_catches_a_one_character_primer_swap():
    p = load(CDC)
    e = Engine(p)
    out = e.observe(Obs(10, "object", "mm_pp_n1", {"label": "2019-nCoV_N2"}))
    assert [a.type for a in out if a.level == "ALERT"] == ["wrong_object"]
    assert not [a for a in Engine(p).observe(Obs(10, "object", "mm_pp_n1", {"label": "2019-nCoV_N1"}))
                if a.level == "ALERT"]


def test_engine_tension_band_and_gate():
    p = load(AC)
    e = Engine(p, Policy())
    assert not [a for a in e.observe(Obs(5, "value", "tension_avg", {"kind": "tension_lb", "value": 61}))
                if a.level == "ALERT"]  # 61 lb (the 55 F graph value) is inside 66 +/- 8
    assert [a for a in e.observe(Obs(6, "value", "tension_avg", {"kind": "tension_lb", "value": 50}))
            if a.level == "ALERT"]
    # With no evidence for the threads check, starting the lock clips asks about it before the commit.
    g = Engine(p, Policy())
    asks = [a for a in g.observe(Obs(20, "step_start", "lock_clips")) if a.level == "ASK"]
    assert "threads" in {a.step for a in asks} and "tension_avg" in {a.step for a in asks}


def test_short_sim_runs_on_both_designs():
    """Smoke version of the private simulation in README.md (run_once / score_run, read-only, writes nothing)."""
    from assistant.sim.run import run_once, score_run
    from calc.params import load_params, load_requirements
    ref = load_requirements()["reference"]
    for tier in ("lofi", "hifi"):
        params = load_params(tier)
        for path in (CDC, AC):
            p = load(path)
            rng = np.random.default_rng(7)
            for e in p.errors[:4]:
                tr, alerts = run_once(p, params, ref, rng, [e])
                res, fa, asks = score_run(tr, alerts, rng)
                assert len(res) == 1 and res[0]["error"] == e.id
                assert all(a.level in ("CUE", "ASK", "ALERT") for a in alerts)
