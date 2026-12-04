"""Real SOPs as task graphs (assistant/procedures/real/): they load, every check is sourced, the scored set is unchanged.

The two files are hand-authored gold references (backlog B-10) traced to the CDC rRT-PCR IFU and FAA AC 43.13-1B
(type values from the Beech 1900D AMM as summarized in NTSB AAR-04/01). See assistant/procedures/real/README.md.

The private simulation in the README comes from `private_sim` below, run read-only with
`python3 -m assistant.tests.test_real_procedures` from arglasses/ (it prints the table and writes nothing).
"""
import re
from collections import defaultdict

import numpy as np
import pytest

from assistant.engine import Engine, Policy
from assistant.events import Obs
from assistant.procedure import HERE, load, load_all

REAL = HERE / "procedures" / "real"
CDC = REAL / "cdc_rtpcr_setup.yaml"
AC = REAL / "ac43_cable_rigging.yaml"
README = REAL / "README.md"
CHECKS = ("object", "value", "wells", "count", "detail")
IFU_URL = "https://www.fda.gov/media/134922/download"
AC_URL = "https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf"
NTSB_URL = "https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf"
# The three documents and their page counts (read 2026-12-04): a #page= anchor must exist in the document.
DOCS = {IFU_URL: 80, AC_URL: 646, NTSB_URL: 216}
# Acceptance 1: a src cites the CDC IFU or an AC 43.13-1B paragraph, table or page, or says ASSUMED. An AMM value
# passes only because its src also names the AC paragraph that delegates to the AMM.
CITES = (IFU_URL, "IFU p.", "AC 7-", "AC Table 7-")
# Printed page -> PDF page (from the page headers, read 2026-12-04): IFU PDF = printed + 1; NTSB PDF = printed + 12.
OFFSET = {"IFU": 1, "NTSB": 12}


@pytest.fixture(scope="module", params=[CDC, AC], ids=["cdc", "ac43"])
def proc(request):
    return load(request.param)


def _srcs(p):
    for s in p.steps:
        for k in CHECKS:
            d = getattr(s, k)
            if d:
                yield s, k, d


def _cited(txt):
    return any(c in txt for c in CITES) or "ASSUMED" in txt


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
    """Acceptance 1: each expected/tol cites the IFU or an AC 43.13-1B paragraph/page, or says ASSUMED."""
    for s, k, d in _srcs(proc):
        if k == "value":
            for key in ("src", "tol_src"):
                txt = str(d.get(key, ""))
                assert _cited(txt), f"{proc.id}/{s.id}.{key}: {txt!r}"
            if "wrong" in d:  # the injected value must be sourced and must fall outside the tolerance
                assert str(d.get("wrong_src", "")).strip(), f"{proc.id}/{s.id}: wrong value without wrong_src"
                assert abs(d["wrong"] - d["expected"]) > d["tol"], f"{proc.id}/{s.id}: wrong value inside tol"
        if k in ("count", "detail", "object", "wells"):
            assert _cited(d["src"]), f"{proc.id}/{s.id}.{k}"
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


def _flat(path):
    """File text with YAML comment markers and line breaks folded, so a citation broken across lines still parses."""
    return re.sub(r"\s+", " ", re.sub(r"\n\s*#\s*", " ", path.read_text()))


# "p.17 (PDF 18)", "pp.22-23, PDF 34-35", "p.6 footnote 14, PDF 18", "p.17 (PDF 29)"
_PAIR = r"(pp?)\.(\d+)(?:-(\d+))?(?:,? (?:footnote|fn) \d+)?(?:,| \()? ?PDF (\d+)(?:-(\d+))?"


def _pairs(text, prefix):
    for m in re.finditer(prefix + _PAIR, text):
        _, p0, p1, d0, d1 = m.groups()
        yield m.group(0), int(p0), int(p1 or p0), int(d0), int(d1 or d0)


@pytest.mark.parametrize("path,doc,prefix", [
    (AC, "NTSB", r"NTSB(?: AAR-04/01)? "),
    (README, "NTSB", r"NTSB(?: AAR-04/01)? "),
    (CDC, "IFU", r"(?<![\w.-])"),
])
def test_printed_and_pdf_page_numbers_agree(path, doc, prefix):
    """Every 'printed page, PDF page' pair follows the document's offset (red-team cycle 2: the NTSB pairs were off by
    one). Only pairs written with both numbers are checked; a #page= link alone is checked above."""
    text = _flat(path)
    pairs = list(_pairs(text, prefix))
    assert pairs, f"no {doc} page pairs found in {path.name}"
    for cite, p0, p1, d0, d1 in pairs:
        assert (d0 - p0, d1 - p1) == (OFFSET[doc], OFFSET[doc]), f"{path.name}: {cite!r} breaks PDF = printed + {OFFSET[doc]}"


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
    # The volume-slip severities rest on these tube totals against 12 x 15 uL per row (cdc_rtpcr_setup.yaml comment)
    tube = {k: N * v for k, v in per_rxn.items()}
    row = 12 * 15.0
    for slip, total in ((tube["mm_pp_n1"] + 8.5 + tube["mm_enzyme"], 93.0),  # water slip
                        (tube["mm_water"] + tube["mm_pp_n1"] + 5.0, 135.0),  # enzyme slip
                        (tube["mm_water"] + 1.5 + tube["mm_enzyme"], 177.0)):  # primer/probe slip
        assert slip == pytest.approx(total) and slip < row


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
    # 61 lb (the 55 F reading the mechanic stated he took from the pre-2003 graph, NTSB p.6 fn 14) is inside 66 +/- 8
    assert not [a for a in e.observe(Obs(5, "value", "tension_avg", {"kind": "tension_lb", "value": 61}))
                if a.level == "ALERT"]
    assert [a for a in e.observe(Obs(6, "value", "tension_avg", {"kind": "tension_lb", "value": 50}))
            if a.level == "ALERT"]
    # With no evidence for the threads check, starting the lock clips asks about it before the commit.
    g = Engine(p, Policy())
    asks = [a for a in g.observe(Obs(20, "step_start", "lock_clips")) if a.level == "ASK"]
    assert "threads" in {a.step for a in asks} and "tension_avg" in {a.step for a in asks}


def test_gap_g6_single_cable_readings_alert_on_compliant_work():
    """Documents README gap G6 (the target for a 'mean of named readings' change). AMM step o's own example of
    acceptable work (NTSB p.25, PDF 37): T up = 57, T down = 75, Tc = 66 'acceptable'. Today the check holds Tc only,
    so each single tensiometer reading alerts. When G6 lands, feed both readings and expect no alert."""
    p = load(AC)
    for reading in (57, 75):
        out = Engine(p, Policy()).observe(Obs(5, "value", "tension_avg", {"kind": "tension_lb", "value": reading}))
        assert [a.type for a in out if a.level == "ALERT"] == ["wrong_value"], reading
    tc = (57 + 75) / 2
    assert not [a for a in Engine(p, Policy()).observe(Obs(5, "value", "tension_avg",
                                                            {"kind": "tension_lb", "value": tc}))
                if a.level == "ALERT"]


def test_engine_holds_the_amm_travel_band_exactly():
    """README gap G14: 14 deg +1/-0 held as 14.5 +/- 0.5 is the closed band [14, 15] (the engine alerts only beyond
    tol); the cost is the pre-cue, which shows 14.5, a number the AMM does not state."""
    p = load(AC)
    for v, alert in ((14.0, False), (15.0, False), (13.9, True), (15.1, True), (7.0, True)):
        out = Engine(p, Policy()).observe(Obs(5, "value", "travel_dn", {"kind": "travel_deg", "value": v}))
        assert bool([a for a in out if a.level == "ALERT"]) == alert, v


def private_sim(proc, tier, runs=100, seed=7):
    """The README's private simulation: simulate()'s injection rule and severity weighting, but one rng per procedure
    (seed 7), so each procedure's numbers do not depend on the others. Read-only use of run_once / score_run."""
    from assistant.sim.run import INJECT_P, run_once, score_run
    from calc.params import load_params, load_requirements
    params, ref = load_params(tier), load_requirements()["reference"]
    rng = np.random.default_rng(seed)
    pm = defaultdict(lambda: dict(n=0, caught=0, before=0))
    hours = fa = asks = 0.0
    for _ in range(runs):
        inject, used = [], set()
        for e in proc.errors:
            if e.step not in used and rng.random() < INJECT_P:
                inject.append(e)
                used.add(e.step)
        tr, alerts = run_once(proc, params, ref, rng, inject)
        res, f, a = score_run(tr, alerts, rng)
        hours += tr.duration / 3600
        fa += len(f)
        asks += len(a)
        for r in res:
            m = pm[r["error"]]
            m["n"] += 1
            m["caught"] += r["caught"]
            m["before"] += r["before"]
            m["sev"] = r["severity"]
    w = sum(m["sev"] for m in pm.values()) or 1
    return dict(proc=proc.id, tier=tier,
                recall=sum(m["sev"] * m["caught"] / m["n"] for m in pm.values()) / w,
                before=sum(m["sev"] * m["before"] / m["n"] for m in pm.values()) / w,
                fa_h=fa / hours, asks_h=asks / hours,
                modes={k: (round(m["caught"] / m["n"], 2), round(m["before"] / m["n"], 2)) for k, m in sorted(pm.items())})


def test_short_sim_runs_on_both_designs():
    """Smoke version of the private simulation in README.md (run_once / score_run, read-only, writes nothing)."""
    for tier in ("lofi", "hifi"):
        for path in (CDC, AC):
            r = private_sim(load(path), tier, runs=4)
            assert 0 <= r["before"] <= r["recall"] <= 1 and r["fa_h"] >= 0 and r["asks_h"] >= 0


if __name__ == "__main__":
    print("| Design | Procedure | Recall | Before commit | FA/h | Asks/h |")
    print("|---|---|---|---|---|---|")
    for tier in ("lofi", "hifi"):
        for path in (CDC, HERE / "procedures" / "wl1_qpcr.yaml", AC, HERE / "procedures" / "am4_rigging.yaml"):
            r = private_sim(load(path), tier)
            print(f"| {tier} | {r['proc']} | {r['recall']:.3f} | {r['before']:.3f} | {r['fa_h']:.2f} | {r['asks_h']:.2f} |")
    for tier in ("lofi", "hifi"):
        for path in (CDC, AC):
            print(tier, load(path).id, private_sim(load(path), tier)["modes"])
