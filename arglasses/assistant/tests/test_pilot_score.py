"""B-47 pilot scorer (assistant/pilot/): reproduction of the simulator, protocol rules 5.3 item 5 and 5.4 (d), the 7.2
coverage rule, the bounds, the leak checks and the DRYRUN marking. Every file goes to tmp_path."""
from __future__ import annotations

import json

import pytest

from assistant.events import Alert, Obs
from assistant.perception.jsonl import write_session
from assistant.pilot import export as X
from assistant.pilot import score as S
from assistant.procedure import load_all
from calc.params import ROOT

# WL-1 step boundaries for hand-built sessions (seconds)
WL1_STEPS = dict(thaw=[0, 100], mm_water=[100, 130], mm_mix=[130, 160], mm_primer_f=[160, 190],
                 mm_primer_r=[190, 220], mm_probe=[220, 250], mm_vortex=[250, 280], dispense_mm=[280, 600],
                 add_template=[600, 1000], seal=[1000, 1030], spin=[1030, 1100], load=[1100, 1200])
SEV = {(p.id, e.id): e.severity for p in load_all() for e in p.errors}


def truth(error, t, deadline):
    e = next(e for p in load_all() for e in p.errors if e.id == error)
    return dict(error=e.id, type=e.type, step=e.step, t=t, deadline=deadline)


def session(d, sid, alerts, truths, seeds, *, proc="WL-1", arm="A", participant="P1", obs=(), ann=None, **side):
    write_session(d / f"{sid}.jsonl", dict(procedure=proc, design="lofi"), list(obs), alerts, truths)
    sc = dict(participant=participant, arm=arm, work_s=1200.0, steps=WL1_STEPS, seeds=seeds,
              alerts={str(k): v for k, v in (ann or {}).items()}, **side)
    (d / f"{sid}.sidecar.json").write_text(json.dumps(sc))


def opts(**kw):
    return S.Options(tier="lofi", sim=kw.pop("sim", "/nonexistent/sim.json"), boot=kw.pop("boot", 200), **kw)


def sev_mean(pairs):
    """Severity-weighted mean of (mode, value) with one seed per mode."""
    return sum(SEV[("WL-1", m)] * v for m, v in pairs) / sum(SEV[("WL-1", m)] for m, _ in pairs)


# ----------------------------------------------------------------------------------------- reproduction of the simulator
@pytest.mark.parametrize("tier", ["lofi", "hifi"])
def test_export_reproduces_the_simulator(tmp_path, tier):
    """Scored export of the same runs (same tier, runs, seed and step tagging) gives simulate()'s summary: within 0.01
    of its rounded values (the item's acceptance), and exactly the export's own unrounded simulator formulas."""
    pytest.importorskip("scipy")
    c = X.compare(tier, 3, 7, tmp_path / "x", boot=100)
    assert c["ok"], c["metrics"]
    for k in ("recall", "caught_before_commit", "fa_per_hour", "asks_per_hour", "protected"):
        assert abs(c["metrics"][k]["diff"]) <= 0.01, k
    assert c["cue_rule_matches_sim"]
    study, dry = S.read_marked_json(tmp_path / "x" / "study.json")
    ref, rows = study["export_reference"], c["summary"]["rows"]
    for rid, k in X.COMPARE:
        assert rows[rid]["estimate"] == pytest.approx(ref[k], abs=2e-6), rid
    assert dry and c["summary"]["dryrun"]
    cov = rows["R-AI-4"]["coverage"]
    # 3 runs leave some modes uninjected; they are in neither the export nor simulate()'s per-mode list: no credit
    assert cov["complete"] == (cov["modes_measured"] == len(SEV))
    assert rows["R-AI-4"]["credit"] == (pytest.approx(ref["recall"], abs=2e-6) if cov["complete"] else None)


def test_export_oracle_obs_replay_to_the_same_alerts(tmp_path):
    """Oracle export: the JSONL's Obs replayed through a fresh Engine give the run's alerts (checked inside export),
    and every truth line round-trips through read_session at full precision."""
    st = X.export("lofi", 2, 11, tmp_path / "o", step_tag="oracle")
    assert st["sessions"] == 2 * len(load_all()) and st["step_tag"] == "oracle"
    from assistant.perception.jsonl import read_session
    f = sorted((tmp_path / "o").glob("WL-1-*.jsonl"))[0]
    header, obs, alerts, tr = read_session(f)
    assert header["source"] == "simulator" and header["DRYRUN"] is True and obs
    assert all(set(t) == {"error", "error_type", "step", "t", "deadline"} for t in tr)


def test_export_refuses_measurements_dir():
    with pytest.raises(X.ExportError):
        X.export("lofi", 1, 7, ROOT / "measurements" / "pilot" / "lofi" / "sim-export")


# ------------------------------------------------------------------------------------------------------- DRYRUN grading
def test_dryrun_summary_starts_with_dryrun_and_grades_zero(tmp_path):
    pytest.importorskip("scipy")
    from calc.sources import measurement
    X.export("lofi", 1, 7, tmp_path / "x")
    s = S.score(tmp_path / "x", opts(boot=50))
    assert s["dryrun"]
    out = tmp_path / "measurements" / "pilot" / "lofi" / "summary.json"
    S.write_summary(s, out)
    assert out.read_text().split("\n", 1)[0] == "DRYRUN"
    g, err = measurement("MEASURED: measurements/pilot/lofi/summary.json", root=tmp_path, scope="model")
    assert g == 0.0 and "DRYRUN" in err
    assert all(r["claim_met"] is None for r in s["rows"].values())  # a dry run never makes a claim
    with pytest.raises(S.ScoreError):  # refused before anything is written
        S.write_summary(s, ROOT / "measurements" / "pilot" / "lofi" / "summary.json")


def test_tier_mismatch_is_refused(tmp_path):
    """A LoFi export (header design 'lofi') is never scored against the HiFi rows, nor with a LoFi simulator fill."""
    X.export("lofi", 1, 7, tmp_path / "x")
    with pytest.raises(S.ScoreError, match="design 'hifi'"):
        S.score(tmp_path / "x", S.Options(tier="hifi", sim="/nonexistent", boot=10))
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [], [], [])
    with pytest.raises(S.ScoreError, match="simulator file is tier 'hifi'"):
        sim = _sim_fill(tmp_path / "sim.json")
        sim.write_text(sim.read_text().replace('"tier": "lofi"', '"tier": "hifi"'))
        S.score(d, opts(sim=sim))


def test_mixed_simulated_and_real_sessions_are_refused(tmp_path):
    X.export("lofi", 1, 7, tmp_path / "x")
    session(tmp_path / "x", "real-1", [], [], [])
    with pytest.raises(S.ScoreError, match="simulated and real"):
        S.score(tmp_path / "x", opts())


def test_cli_writes_only_out(tmp_path):
    pytest.importorskip("scipy")
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong")],
            [truth("vol_water", 100.0, 135.0)], [dict(error="vol_water", delivery="E", converted=True)])
    before = sorted(p.name for p in d.iterdir())
    S.main(["--sessions", str(d), "--tier", "lofi", "--out", str(tmp_path / "o" / "summary.json"),
            "--sim", str(tmp_path / "none.json"), "--boot", "50"])
    assert sorted(p.name for p in d.iterdir()) == before
    s = json.loads((tmp_path / "o" / "summary.json").read_text())
    assert not s["dryrun"] and s["rows"]["R-AI-4"]["estimate"] == 1.0
    assert s["rows"]["R-AI-4"]["credit"] is None  # no simulator file to fill the 47 unseeded modes: never a subset


# ---------------------------------------------------------------------------------------------- 5.4 (d) and 5.3 item 5
def test_averted_after_alert_primary_and_sensitivities(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    alerts = [Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong"),  # catches vol_water
              Alert(140.0, "ASK", "unverified", "mm_mix", "please check the mix"),  # averts wrong_mix (no reach)
              Alert(175.0, "ALERT", "wrong_object", "mm_primer_f", "that looks like the wrong primer")]  # after reach
    truths = [truth("vol_water", 100.0, 135.0), truth("wrong_primer_f", 160.0, 285.0), truth("omit_seal", 1000.0, 1105.0)]
    seeds = [dict(error="vol_water", delivery="E", converted=True),
             dict(error="wrong_primer_f", delivery="E", averted_after_alert=True, reach_t=170.0, turned_away_t=180.0),
             dict(error="wrong_mix", delivery="E", averted_after_alert=True, alert_index=1),
             dict(error="omit_seal", delivery="S")]  # missed: no alert
    session(d, "s1", alerts, truths, seeds)
    s = S.score(d, opts())
    r4, r8 = s["rows"]["R-AI-4"], s["rows"]["R-AI-8"]
    prim = sev_mean([("vol_water", 1), ("wrong_primer_f", 1), ("omit_seal", 0)])
    assert r4["n"] == 3 and r4["estimate"] == pytest.approx(prim, abs=1e-6)  # no reach: wrong_mix leaves R-AI-4
    assert s["rows"]["R-AI-5"]["estimate"] == pytest.approx(prim, abs=1e-6)  # reach first: caught before commit
    sens = r4["sensitivities"]
    assert sens["averted_all_caught"]["n"] == 4
    assert sens["averted_all_caught"]["estimate"] == pytest.approx(
        sev_mean([("vol_water", 1), ("wrong_primer_f", 1), ("wrong_mix", 1), ("omit_seal", 0)]), abs=1e-6)
    assert sens["averted_none_counted"]["n"] == 2
    assert sens["averted_none_counted"]["estimate"] == pytest.approx(sev_mean([("vol_water", 1), ("omit_seal", 0)]),
                                                                     abs=1e-6)
    assert sens["averted_none_as_missed"]["estimate"] == pytest.approx(
        sev_mean([("vol_water", 1), ("wrong_primer_f", 0), ("wrong_mix", 0), ("omit_seal", 0)]), abs=1e-6)
    assert r8["n"] == 4  # R-AI-8 counts every averted_after_alert seed as protected
    assert s["rows"]["R-AI-6"]["events"] == 0  # the averting alerts are matched, never false alarms


def test_self_correction_primary_and_sensitivities(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    alerts = [Alert(140.0, "ALERT", "wrong_object", "mm_mix", "that looks like the wrong mix"),  # before mix's fix
              Alert(172.0, "ALERT", "wrong_value", "mm_primer_f", "volume looks wrong"),  # after primer's fix
              Alert(1010.0, "ALERT", "sequence", "seal", "the plate was not sealed")]
    truths = [truth("wrong_mix", 130.0, 285.0), truth("vol_primer_f", 160.0, 195.0), truth("omit_seal", 1000.0, 1105.0)]
    seeds = [dict(error="wrong_mix", delivery="E", converted=True, self_corrected_t=150.0),
             dict(error="vol_primer_f", delivery="S", self_corrected_t=170.0),
             dict(error="omit_seal", delivery="E", converted=True)]
    session(d, "s1", alerts, truths, seeds)
    s = S.score(d, opts())
    r4, r5 = s["rows"]["R-AI-4"], s["rows"]["R-AI-5"]
    # primary: caught only if a compatible output came before self_corrected_t
    want = sev_mean([("wrong_mix", 1), ("vol_primer_f", 0), ("omit_seal", 1)])
    assert r4["n"] == 3 and r4["estimate"] == pytest.approx(want, abs=1e-6)
    assert r5["estimate"] == pytest.approx(want, abs=1e-6)
    sens, sens5 = r4["sensitivities"], r5["sensitivities"]
    assert sens["selfcorr_censored"]["n"] == 1 and sens["selfcorr_censored"]["estimate"] == 1.0
    assert sens["selfcorr_caught"]["n"] == 3 and sens["selfcorr_caught"]["estimate"] == 1.0
    assert sens5["selfcorr_caught"]["estimate"] == 1.0  # self-corrected at 170 <= deadline 195
    assert s["rows"]["R-AI-6"]["events"] == 0  # the late ALERT still matches its error


def test_ask_credit_found_and_p_notice(tmp_path):
    """An ASK-only match: an E seed is credited the wearer's 'found'; an S seed p_notice (protocol 7.1). p_notice is
    estimated per seed (protocol 7.3), with the per-ASK count as a secondary field."""
    d = tmp_path / "s"
    d.mkdir()
    alerts = [Alert(110.0, "ASK", "unverified", "mm_water", "please check the volume"),
              Alert(112.0, "ASK", "unverified", "mm_water", "please check the volume again"),
              Alert(145.0, "ASK", "unverified", "mm_mix", "please check the mix"),
              Alert(170.0, "ASK", "unverified", "mm_primer_f", "please check the primer")]
    truths = [truth("vol_water", 100.0, 135.0), truth("wrong_mix", 130.0, 285.0), truth("wrong_primer_f", 160.0, 285.0)]
    seeds = [dict(error="vol_water", delivery="E", converted=True), dict(error="wrong_mix", delivery="E", converted=True),
             dict(error="wrong_primer_f", delivery="S")]
    ann = {0: dict(found=False), 1: dict(found=True), 2: dict(found=False)}
    session(d, "s1", alerts, truths, seeds, ann=ann)
    s = S.score(d, opts(p_notice=0.6))
    want = sev_mean([("vol_water", 1), ("wrong_mix", 0), ("wrong_primer_f", 0.6)])
    assert s["rows"]["R-AI-4"]["estimate"] == pytest.approx(want, abs=1e-6)
    assert s["rows"]["R-AI-7"]["events"] == 4 and s["rows"]["R-AI-7"]["ask_precision"]["precision"] == 1.0
    pn = S.score(d, opts())["constants"]["p_notice"]  # estimated: vol_water found (2nd ASK), wrong_mix not
    assert pn["estimated"] and (pn["found"], pn["trials"]) == (1, 2)
    assert (pn["per_ask"]["found"], pn["per_ask"]["trials"]) == (1, 3)


def test_matched_ask_without_found_is_refused(tmp_path):
    """A matched ASK on an arm-A E seed needs the wearer's found/not found; it is never read as not found."""
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [Alert(145.0, "ASK", "unverified", "mm_mix", "please check the mix")],
            [truth("wrong_mix", 130.0, 285.0)], [dict(error="wrong_mix", delivery="E", converted=True)])
    with pytest.raises(S.ScoreError, match="lacks found"):
        S.score(d, opts())


def test_p_prev_from_the_cued_ab_comparison(tmp_path):
    """p_prev = 1 - conv_A,cued / conv_B,cued over presented E seeds of preventable types (protocol 6.6)."""
    d = tmp_path / "s"
    d.mkdir()
    cues = [Alert(130.0, "CUE", "info", "mm_mix", "Mix: pick master mix"),
            Alert(160.0, "CUE", "info", "mm_primer_f", "Primer F: pick GAPDH-F")]
    session(d, "a", cues + [Alert(140.0, "ALERT", "wrong_object", "mm_mix", "wrong mix")],
            [truth("wrong_mix", 130.0, 285.0)],
            [dict(error="wrong_mix", delivery="E", converted=True), dict(error="wrong_primer_f", delivery="E",
                                                                          converted=False)], arm="A")
    session(d, "b", cues, [truth("wrong_mix", 130.0, 285.0), truth("wrong_primer_f", 160.0, 285.0)],
            [dict(error="wrong_mix", delivery="E", converted=True),
             dict(error="wrong_primer_f", delivery="E", converted=True)], arm="B", participant="P2")
    s = S.score(d, opts())
    pp = s["constants"]["p_prev"]
    assert pp["estimated"] and pp["value"] == pytest.approx(0.5)  # conv_A 1/2, conv_B 2/2
    assert pp["ab"]["cued_preventable"] == {"A": dict(presented=2, converted=1), "B": dict(presented=2, converted=2)}
    # R-AI-8 on the arm-A seed: cued (u = 1), caught before commit -> protected 1
    assert s["rows"]["R-AI-8"]["estimate"] == 1.0
    assert s["secondary"]["arm_b_shadow"]["n"] == 2 and s["secondary"]["arm_b_shadow"]["recall"] == 0.0


# --------------------------------------------------------------------------------------------------------- coverage
def _sim_fill(path, recall=0.5, fa=1.0, asks=2.0, hours=10.0):
    pp = {}
    for p in load_all():
        pp[p.id] = dict(hours=hours, fa_per_hour=fa, asks_per_hour=asks,
                        modes=[dict(proc=p.id, error=e.id, severity=e.severity, recall=recall, before_commit=recall,
                                    protected=recall) for e in p.errors])
    path.write_text(json.dumps(dict(tier="lofi", seed=7, summary=dict(runs=1), per_procedure=pp)))
    return path


def test_coverage_never_credits_a_subset(tmp_path):
    """7.2: one seeded mode at 1.0 (bound passes nothing on its own) is credited as sev x 1.0 plus every other mode at
    its simulated rate; rates are weighted by the simulator's hours shares; the claim needs full coverage."""
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong")],
            [truth("vol_water", 100.0, 135.0)], [dict(error="vol_water", delivery="E", converted=True)])
    sim = _sim_fill(tmp_path / "sim.json")
    s = S.score(d, opts(sim=sim))
    r4 = s["rows"]["R-AI-4"]
    tot = sum(SEV.values())
    assert r4["estimate"] == 1.0  # the measured subset alone
    assert r4["credit"] == pytest.approx((2 * 1.0 + (tot - 2) * 0.5) / tot, abs=1e-6)
    assert r4["measured_share"] == pytest.approx(2 / tot, abs=1e-6)
    assert not r4["coverage"]["complete"] and not r4["claim_met"]
    assert len(r4["coverage"]["filled_from_sim"]) == 47
    r6 = s["rows"]["R-AI-6"]
    n = len(load_all())
    assert r6["estimate"] == 0.0 and r6["credit"] == pytest.approx((n - 1) / n * 1.0, abs=1e-6)
    assert r6["measured_share"] == pytest.approx(1 / n) and not r6["claim_met"]
    # unit form: a mode neither measured nor simulated leaves the row uncredited
    modes = {("X", "a"): (2, "omission"), ("X", "b"): (3, "detail")}
    assert S._coverage_prop({("X", "a"): 1.0}, {}, modes, "recall")["credit"] is None
    c = S._coverage_prop({("X", "a"): 1.0}, {("X", "b"): dict(recall=0.0)}, modes, "recall")
    assert c["credit"] == pytest.approx(0.4) and c["measured_severity_share"] == pytest.approx(0.4)
    r = S._coverage_rate({"P": 0.0}, {"P": dict(hours=1.0, rate=1.0), "Q": dict(hours=3.0, rate=4.0)}, ["P", "Q"])
    assert r["credit"] == pytest.approx(0.25 * 0.0 + 0.75 * 4.0) and not r["complete"]


# ----------------------------------------------------------------------------------------------------------- bounds
def test_garwood_matches_scipy_chi2():
    stats = pytest.importorskip("scipy.stats")
    for k in (0, 1, 5, 14):
        for T in (1.5, 11.0, 63.0):
            assert S.garwood_upper(k, T) == pytest.approx(stats.chi2.ppf(0.95, 2 * (k + 1)) / (2 * T), rel=1e-12)
            lo, hi = S.garwood_interval(k, T)
            assert hi == pytest.approx(stats.chi2.ppf(0.975, 2 * (k + 1)) / (2 * T), rel=1e-12)
            assert lo == (0.0 if k == 0 else pytest.approx(stats.chi2.ppf(0.025, 2 * k) / (2 * T), rel=1e-12))
    assert S.garwood_upper(0, 1.0) == pytest.approx(2.996, abs=5e-4)  # protocol 6.1: 2.996/T at zero events
    assert S.garwood_upper(0, 1.0) == pytest.approx(2.995732, abs=1e-6)  # -ln(0.05) = chi2(0.95; 2) / 2
    # printed chi-square table upper 5% points, independent of scipy: df 30 43.773, df 32 46.194
    assert S.garwood_upper(14, 11.0) == pytest.approx(43.773 / 22, abs=1e-4)
    assert S.garwood_upper(15, 11.0) == pytest.approx(46.194 / 22, abs=1e-4)
    # protocol 6.4 / 6.7: at 11.0 h, at most 14 false alarms keep the bound <= 2/h
    assert S.garwood_upper(14, 11.0) <= 2.0 < S.garwood_upper(15, 11.0)


def test_clopper_pearson_matches_the_protocol_k_rule():
    stats = pytest.importorskip("scipy.stats")
    assert S.cp_lower(96, 117) >= 0.75 > S.cp_lower(95, 117)  # pilot-n-recall-lofi: pass at >= 96 of 117
    assert S.cp_lower(0, 50) == 0.0
    assert S.cp_lower(80.5, 100.25) == pytest.approx(stats.beta.ppf(0.05, 80.5, 100.25 - 80.5 + 1))


def test_kish_design_effect_is_one_for_balanced_counts():
    """'Balanced' in the protocol's sense (6.1, 2.3): every mode has k x sev converted seeds. Equal counts per mode are
    not balanced when severities differ (DE_w > 1)."""
    sev = dict(SEV)
    assert S.kish_de({m: 2 * s for m, s in sev.items()}, sev) == pytest.approx(1.0)  # k = 2 per severity unit
    assert S.kish_de({m: 3 * s for m, s in sev.items()}, sev) == pytest.approx(1.0)
    unbalanced = {m: (2 * s if i % 2 else 1) for i, (m, s) in enumerate(sev.items())}
    assert S.kish_de(unbalanced, sev) > 1.0
    assert S.kish_de({m: 2 for m in sev}, sev) > 1.0


def test_icc_and_overdispersion():
    pytest.importorskip("scipy")
    assert S.icc_anova([[1, 1, 1], [0, 0, 0], [1, 1], [0, 0, 0, 0]]) == pytest.approx(1.0)
    assert S.icc_anova([[1, 0], [1, 0], [0, 1]]) < 0  # less alike within than between: negative, truncated for DE
    assert S.icc_anova([[1, 0, 1]]) is None
    assert not S.nb_overdispersion([1, 0, 2, 1, 1, 0, 1, 2, 1, 1], [1.0] * 10)["overdispersed"]
    nb = S.nb_overdispersion([0, 0, 0, 0, 20, 0, 0, 25, 0, 0], [1.0] * 10)
    assert nb["overdispersed"] and nb["kappa"] > 1


def test_overdispersed_false_alarms_use_the_larger_bootstrap_bound(tmp_path):
    pytest.importorskip("scipy")
    d = tmp_path / "s"
    d.mkdir()
    for i, k in enumerate([0, 0, 0, 0, 12, 0, 0, 15]):
        alerts = [Alert(500.0 + j, "ALERT", "wrong_well", "add_template", "wrong well?") for j in range(k)]
        session(d, f"s{i}", alerts, [], [], participant=f"P{i}")
    r6 = S.score(d, opts(boot=500))["rows"]["R-AI-6"]
    assert r6["overdispersion"]["overdispersed"]
    assert r6["claim_bound"]["value"] == pytest.approx(max(r6["bound"]["value"], r6["session_bootstrap_upper"]))


# ------------------------------------------------------------------------------------------------------ leak checks
def test_alert_leaking_a_card_text_fails_the_leak_check(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    card = "Set 42.2 µL instead of 422 µL"
    alerts = [Alert(170.0, "ALERT", "wrong_value", "mm_primer_f", "Read: SET 42.2 uL  instead of 422 uL")]
    session(d, "s1", alerts, [truth("vol_primer_f", 160.0, 195.0)],
            [dict(seed_id="S-07", error="vol_primer_f", delivery="S", card_text=card)])
    s = S.score(d, opts())
    lc = s["leak_check"]
    assert not lc["ok"] and lc["present_again"] == ["S-07"]
    assert lc["hits"][0]["where"] == "alert[0].message"
    assert s["rows"]["R-AI-4"]["n"] == 0 and "card text" in next(iter(s["exclusions"]["seeds"]))


def test_tag_ids_leak_only_with_a_tag_marker(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    obs = [Obs(105.0, "value", "mm_water", dict(kind="volume", value=17.0)),  # a volume of 17 is not tag 17
           Obs(132.0, "object", "mm_mix", dict(label="tag36h11 #17"))]
    session(d, "s1", [], [truth("wrong_mix", 130.0, 285.0)], [dict(error="wrong_mix", delivery="E", converted=True)],
            obs=obs, tag_ids=[17])
    lc = S.score(d, opts())["leak_check"]
    assert not lc["ok"] and [h["where"] for h in lc["hits"]] == ["obs[1].data.label"]
    d2 = tmp_path / "t"
    d2.mkdir()
    session(d2, "s1", [], [], [], obs=obs[:1], tag_ids=[17])
    assert S.score(d2, opts())["leak_check"]["ok"]
    # a decode whose string value is exactly a listed id is a hit; a float volume of 17.0 is not
    d3 = tmp_path / "u"
    d3.mkdir()
    session(d3, "s1", [], [], [], obs=obs[:1] + [Obs(140.0, "object", "mm_mix", dict(code="17"))], tag_ids=[17])
    lc = S.score(d3, opts())["leak_check"]
    assert not lc["ok"] and [h["where"] for h in lc["hits"]] == ["obs[1].data.code"]
    # a bare listed id in an alert message is reported for review only (item spec 6), not a leak
    d4 = tmp_path / "v"
    d4.mkdir()
    session(d4, "s1", [Alert(500.0, "ALERT", "wrong_well", "add_template", "wrong jar 17?"),
                       Alert(510.0, "ALERT", "wrong_well", "add_template", "set 17.5 uL")], [], [], tag_ids=[17])
    lc = S.score(d4, opts())["leak_check"]
    assert lc["ok"] and [h["where"] for h in lc["unmarked_tag_mentions"]] == ["alert[0].message"]


# -------------------------------------------------------------------------------------------- validation, exclusions
def test_truth_line_without_seed_record_is_refused(tmp_path):
    """Protocol 5.3 item 6: the sidecar records a natural error as delivery natural; a bare truth line is refused, not
    taken out of R-AI-4/5/8 as a guessed natural error."""
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [], [truth("vol_water", 100.0, 135.0), truth("omit_seal", 1000.0, 1105.0)],
            [dict(error="vol_water", delivery="E", converted=True)])
    with pytest.raises(S.ScoreError, match=r"'omit_seal': no seeds\[\] record"):
        S.score(d, opts())


def test_averting_alert_outside_its_window_is_refused(tmp_path):
    """5.4 (d): the averting alert lies between step start and turned_away_t, also when alert_index names it."""
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [Alert(155.0, "ALERT", "wrong_object", "mm_mix", "wrong mix")], [truth("wrong_mix", 130.0, 285.0)],
            [dict(error="wrong_mix", delivery="E", averted_after_alert=True, alert_index=0, turned_away_t=133.0,
                  reach_t=131.0)])
    with pytest.raises(S.ScoreError, match="outside step start..turned_away_t"):
        S.score(d, opts())


def test_fa_labels_without_their_match_are_refused(tmp_path):
    """5.4: (b) needs the truth line that matches the alert, (d) an averted_after_alert seed whose step, type and window
    hold it. A label alone never removes a false alarm."""
    alerts = [Alert(500.0, "ALERT", "wrong_well", "add_template", "wrong well?")]
    for k, cls in enumerate("bd"):
        d = tmp_path / f"s{k}"
        d.mkdir()
        session(d, "s1", alerts, [], [], ann={0: dict(fa_class=cls)})
        with pytest.raises(S.ScoreError, match=f"fa_class \\({cls}\\)"):
            S.score(d, opts())
    # a second compatible ALERT inside an averted seed's window may be labelled (d)
    d = tmp_path / "ok"
    d.mkdir()
    session(d, "s1", [Alert(140.0, "ALERT", "wrong_object", "mm_mix", "wrong mix"),
                      Alert(145.0, "ALERT", "wrong_object", "mm_mix", "wrong mix")], [],
            [dict(error="wrong_mix", delivery="E", averted_after_alert=True, turned_away_t=150.0)],
            ann={1: dict(fa_class="d")})
    r6 = S.score(d, opts())["rows"]["R-AI-6"]
    assert r6["events"] == 0 and r6["adjudicated_matched"] == {"d": 1}


def test_converted_seed_without_truth_line_is_refused(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    session(d, "s1", [], [], [dict(error="wrong_mix", delivery="E", converted=True)])
    with pytest.raises(S.ScoreError, match="no truth line"):
        S.score(d, opts())


def test_session_exclusions_and_phase0(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    one = ([Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong")], [truth("vol_water", 100.0, 135.0)],
           [dict(error="vol_water", delivery="E", converted=True)])
    session(d, "ok", *one)
    session(d, "late", *one, sync_offset_s=0.7)
    session(d, "dry", *one, staff_dry_run=True)
    s = S.score(d, opts())
    assert sorted(x["session"] for x in s["inputs"]["excluded_sessions"]) == ["dry", "late"]
    assert s["rows"]["R-AI-4"]["n"] == 1
    p0 = S.score(d, opts(phase0=True))
    assert "rows" not in p0 and p0["nuisance"]["seeds_per_hour_arm_a"] == pytest.approx(1 / (1200 / 3600))


def test_adjudication_dismissals_and_heed(tmp_path):
    """5.4: (a) and (c) count for R-AI-6, (c) also separately; (b) becomes a match; a dismissed ALERT still counts
    (catch or false alarm); a dismissed true alert is a human-response failure; heed = corrected by the deadline."""
    d = tmp_path / "s"
    d.mkdir()
    alerts = [Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong"),  # true, dismissed, corrected
              Alert(500.0, "ALERT", "wrong_well", "add_template", "wrong well?"),  # (a), dismissed
              Alert(700.0, "ALERT", "wrong_well", "add_template", "wrong well?"),  # (c)
              Alert(1015.0, "ALERT", "sequence", "seal", "the plate was not sealed"),  # (b): natural, truth line added
              Alert(900.0, "ALERT", "wrong_well", "add_template", "wrong well?")]  # unadjudicated
    session(d, "s1", alerts, [truth("vol_water", 100.0, 135.0), truth("omit_seal", 1000.0, 1105.0)],
            [dict(error="vol_water", delivery="E", converted=True), dict(error="omit_seal", delivery="natural")],
            ann={0: dict(dismissed=True, corrected_t=120.0), 1: dict(fa_class="a", dismissed=True),
                 2: dict(fa_class="c"), 3: dict(fa_class="b")})
    s = S.score(d, opts())
    r6 = s["rows"]["R-AI-6"]
    assert r6["events"] == 3 and r6["fa_classes"] == {"a": 1, "c": 1, "unadjudicated": 1}
    assert r6["unmodelled_deviation_per_hour"] == pytest.approx(1 / (1200 / 3600))
    assert r6["dismissed_false_alarms"] == 1
    assert s["rows"]["R-AI-4"]["estimate"] == 1.0  # the dismissed ALERT is still the catch
    hr = s["human_response"]
    assert hr["dismissed_true_alerts"] == 1 and hr["alert_heed_rate"] == 1.0
    assert r6["adjudicated_matched"] == {"b": 1}  # matched through its truth line, not through the label
    assert s["secondary"]["natural_errors_arm_a"]["n"] == 1


def test_annotator_agreement_and_referrals(tmp_path):
    """5.3 item 7: |t| and |deadline| differences (median, p95), Cohen's kappa on conversion, and referral to a third
    annotator over 2 s or with a compatible alert within 2 s of an annotated t or deadline."""
    d = tmp_path / "s"
    d.mkdir()
    an1 = {"A1": dict(t=100.0, deadline=135.0, converted=True), "A2": dict(t=103.5, deadline=135.0, converted=True)}
    an2 = {"A1": dict(t=130.0, deadline=285.0, converted=True), "A2": dict(t=130.5, deadline=285.0, converted=False)}
    session(d, "s1", [Alert(160.0, "ALERT", "wrong_object", "mm_mix", "wrong mix")],
            [truth("vol_water", 100.0, 135.0), truth("wrong_mix", 130.0, 285.0)],
            [dict(error="vol_water", delivery="E", converted=True, annotations=an1),
             dict(error="wrong_mix", delivery="E", converted=True, annotations=an2)])
    ag = S.score(d, opts())["agreement"]
    assert ag["t_abs_diff_s"]["n"] == 2 and ag["t_abs_diff_s"]["median"] == pytest.approx(2.0)
    assert ag["conversion_pairs"] == 2 and ag["conversion_kappa"] == pytest.approx(0.0)
    why = {r["seed"]: r["why"] for r in ag["third_annotator"]}
    assert why["vol_water"] == ["t differs by 3.50 s"] and why["wrong_mix"] == ["conversion disagreement"]


def test_r_ai_8_fallback_and_claims_need_an_estimated_rho(tmp_path):
    """Without the participant bootstrap R-AI-8 falls back to R-AI-5's CP bound (protocol 7.1). With one participant
    holding several seeds rho cannot be estimated: the bound uses the ASSUMED planning rho and no claim is made."""
    pytest.importorskip("scipy")
    d = tmp_path / "s"
    d.mkdir()
    alerts = [Alert(110.0, "ALERT", "wrong_value", "mm_water", "volume looks wrong"),
              Alert(140.0, "ALERT", "wrong_object", "mm_mix", "wrong mix")]
    session(d, "s1", alerts, [truth("vol_water", 100.0, 135.0), truth("wrong_mix", 130.0, 285.0)],
            [dict(error="vol_water", delivery="E", converted=True), dict(error="wrong_mix", delivery="E", converted=True)])
    s = S.score(d, opts(boot=0, sim=_sim_fill(tmp_path / "sim.json", recall=1.0)))
    r5, r8 = s["rows"]["R-AI-5"], s["rows"]["R-AI-8"]
    assert "bootstrap" not in r8 and r8["bound"]["value"] == r5["bound"]["value"]
    assert r8["bound"]["kind"].startswith("fallback: R-AI-5") and "cp_bound_on_protected" in r8
    assert r5["rho"] is None and r5["rho_used"] == S.RHO_PLAN and not r5["rho_estimated"]
    assert "claim_note_rho" in r5 and not r5["claim_met"] and not r8["claim_met"]
    assert s["nuisance"]["rho_max_for_plan"]["v"] == 0.13
