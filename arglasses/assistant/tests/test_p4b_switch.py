"""The cycle-4 P4b 6 switch (cycles/c003/rule-review/P4.md; item sim-p4b-switch-c4): live step tagging is the scored
default of assistant/sim/run.py, oracle is asked for by name, sim_<tier>.json carries both modes and the background
read sweep, and run.score_run counts a pre-cue only from the step's start to the lead time (the lower bound, Rule 3,
landed in the same pass).

The leak, sentinel and monotonicity checks of assistant/tests/test_live_attribution.py run on live_run.run_once_mode;
the ones here run on the scored path (run.run_once / run.simulate with their defaults), so a later change that
bypassed live_run in run.py would fail them.
"""
from __future__ import annotations

import dataclasses
import inspect
import json

import numpy as np
import pytest

from assistant.engine import Engine
from assistant.events import Alert
from assistant.procedure import SETTINGS, load_all
from assistant.sim import live_run as L
from assistant.sim import run as R
from assistant.sim.perception import BG_READ_PER_MIN, MODEL, Perception
from assistant.sim.untagged import SENTINELS
from calc.params import ROOT, load_params, load_requirements

TIERS = [t for t in ("lofi", "hifi") if (ROOT / "designs" / t / "params.yaml").exists()]
BGS = (0.0, 0.5, 2.0)  # the P4b 4 sweep (data/live-attribution.yaml#live-attribution-sweeps)
REF = load_requirements()["reference"]


def _keys(alerts):
    return [(a.t, a.level, a.type, a.step, a.message) for a in alerts]


# ------------------------------------------------------------------------------------------- the scored default
def test_live_is_the_scored_default_and_oracle_is_asked_for_by_name():
    assert R.STEP_TAG == "live" and set(R.STEP_TAGS) == {"oracle", "live"}
    for f in (R.run_once, R.simulate):
        assert inspect.signature(f).parameters["step_tag"].default == R.STEP_TAG
    p = load_all()[0]
    with pytest.raises(ValueError):
        R.run_once(p, load_params(TIERS[0]), REF, np.random.default_rng(1), [], "tagged")
    with pytest.raises(ValueError):
        R.simulate(TIERS[0], 1, 7, write=False, step_tag="tagged")


def test_bg_read_rate_is_an_assumed_model_constant_per_setting():
    """P4b 3: model.yaml bg_read_per_min, one value per SETTING, ASSUMED (grade 0), read by live mode."""
    m = MODEL["bg_read_per_min"]
    assert set(m) == set(SETTINGS) and BG_READ_PER_MIN == m
    assert L.bg_default() == {s: float(v) for s, v in m.items()}
    assert all(c["where"] == "assistant/sim/model.yaml" for c in L.constants()["bg_read_per_min"].values())
    assert L.MODEL_SRC["bg_read_per_min"]["src"].startswith("ASSUMED")


@pytest.mark.parametrize("tier", TIERS)
def test_scored_headline_is_live_mode_and_oracle_is_the_old_path(tier):
    a = R.simulate(tier, 10, 7, write=False)
    b = L.simulate_mode(tier, 10, 7, "live")
    assert a["step_tag"] == "live"
    assert a["summary"] == b["summary"] and a["by_type"] == b["by_type"] and a["per_procedure"] == b["per_procedure"]
    o = R.simulate(tier, 10, 7, write=False, step_tag="oracle")
    assert o["step_tag"] == "oracle" and o["summary"] == L.simulate_mode(tier, 10, 7, "oracle")["summary"]
    assert o["summary"] != a["summary"]


@pytest.mark.parametrize("tier", TIERS)
def test_run_once_without_a_seed_seeds_its_side_streams_from_the_generator(tier):
    """A caller with only rng (the pre-switch signature) gets live mode, reproducibly, and its generator advances
    exactly as oracle mode's does (the side streams never draw from it)."""
    params = load_params(tier)
    p = load_all()[1]
    ra, rb, rc = (np.random.default_rng(42) for _ in range(3))
    ta, aa = R.run_once(p, params, REF, ra, p.errors[:1])
    tb, ab = R.run_once(p, params, REF, rb, p.errors[:1])
    R.run_once(p, params, REF, rc, p.errors[:1], step_tag="oracle")
    assert _keys(aa) == _keys(ab)
    assert ra.bit_generator.state == rb.bit_generator.state == rc.bit_generator.state


# ------------------------------------------------------------------------------------------- no true step
class _Leaky(Perception):
    """Perception whose work and voice Obs carry the step 'LEAK' instead of the true step they are made with."""

    def observe(self, tr):
        return [o if o.kind == "step_seen" else dataclasses.replace(o, step="LEAK") for o in super().observe(tr)]


class _Guarded(Engine):
    seen: set = set()

    def observe(self, o):
        _Guarded.seen.add(o.step)
        assert o.step != "LEAK", "a work reading reached the engine with the true step perception made it with"
        return super().observe(o)


@pytest.mark.parametrize("tier", TIERS)
def test_no_work_reading_reaches_the_engine_with_its_true_step(tier, monkeypatch):
    """Every work and voice Obs perception makes carries the true step of the trace. On the scored path (run.run_once,
    default step tag) replacing it with 'LEAK' changes no alert and no 'LEAK' reaches the engine: the engine's steps
    come from the attributor. Step recognitions (step_seen) are a design channel's own output and keep their step.
    The check can fail: oracle mode, asked for by name, changes under the same leak, and a converter that passed the
    perception Obs through would trip the guard."""
    params = load_params(tier)
    runs = [(p, ri, [p.errors[ri % len(p.errors)]] if ri % 2 else []) for p in load_all() for ri in range(4)]

    def go(**kw):
        return [_keys(R.run_once(p, params, REF, np.random.default_rng(500 + ri), inj, seed=7, run=ri, **kw)[1])
                for p, ri, inj in runs]

    live, oracle = go(), go(step_tag="oracle")
    monkeypatch.setattr(L, "Perception", _Leaky)
    monkeypatch.setattr(R, "Perception", _Leaky)
    monkeypatch.setattr(L, "Engine", _Guarded)
    _Guarded.seen = set()
    assert go() == live
    assert _Guarded.seen and "LEAK" not in _Guarded.seen
    assert go(step_tag="oracle") != oracle  # R.Engine is the real engine: oracle reads Obs.step

    real = L.convert

    def passes_obs_through(obs, *a, **k):
        reads, direct = real(obs, *a, **k)
        return reads, direct + [o for o in obs if o.kind != "step_seen"]

    monkeypatch.setattr(L, "convert", passes_obs_through)
    with pytest.raises(AssertionError, match="true step"):
        go()


@pytest.mark.parametrize("tier", TIERS)
def test_no_sentinel_reaches_a_live_read_on_the_scored_path(tier, monkeypatch):
    """'NEIGHBOUR ITEM' and 'MISREAD' exist in perception's Obs; none reaches a Read or a direct Obs of the scored
    run, at every sweep point."""
    seen = dict(obs=0, reads=0, n_reads=0, direct=0)
    real = L.convert

    def spy(obs, *a, **k):
        reads, direct = real(obs, *a, **k)
        seen["obs"] += sum(o.kind == "object" and o.data.get("label") in SENTINELS for o in obs)
        seen["reads"] += sum(any(s in str(v) for s in SENTINELS for v in r.payload.values()) for r in reads)
        seen["direct"] += sum(any(s in str(v) for s in SENTINELS for v in o.data.values()) for o in direct)
        seen["n_reads"] += len(reads)
        return reads, direct

    monkeypatch.setattr(L, "convert", spy)
    for bg in BGS:
        R.simulate(tier, 30, 7, write=False, bg_per_min=bg)
    assert seen["obs"] > 0 and seen["n_reads"] > 0, seen  # there were sentinels to remove
    assert seen["reads"] == 0 and seen["direct"] == 0, seen


# ------------------------------------------------------------------------------------------- sim_<tier>.json
@pytest.mark.parametrize("tier", TIERS)
def test_sim_json_carries_both_modes_and_the_bg_sweep(tier, tmp_path, monkeypatch):
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))
    R.simulate(tier, 4, 7)
    s = json.loads((tmp_path / f"sim_{tier}.json").read_text())
    assert s["step_tag"] == "live"
    assert set(s["modes"]) == {"oracle", "live"}
    assert s["modes"]["live"]["summary"] == s["summary"]
    assert s["modes"]["oracle"]["summary"] == R.simulate(tier, 4, 7, write=False, step_tag="oracle")["summary"]
    sw = s["bg_sweep"]
    assert set(sw["points"]) == {"0", "0.5", "2"}
    assert sw["bg_read_per_min"] == {k: float(v) for k, v in BG_READ_PER_MIN.items()}
    assert set(sw["monotone"]) >= {"recall", "caught_before_commit", "protected", "fa_per_hour", "ok"}
    for x in BGS:
        if all(v == x for v in BG_READ_PER_MIN.values()):
            assert sw["points"][f"{x:g}"]["summary"] == s["summary"]
    fa = s["false_accept_per_hour"]  # the ASSUMED scored default is named in the scored file
    assert fa["v"] == L.SCORED_FALSE_ACCEPT_PER_HOUR == L.constants()["false_accept_per_hour"] == 0.0
    assert fa["scored"] is True and fa["src"].startswith("ASSUMED")
    for f in (L.run_once_mode, L.simulate_mode):
        assert inspect.signature(f).parameters["false_accept_per_hour"].default == L.SCORED_FALSE_ACCEPT_PER_HOUR
    R.simulate(tier, 4, 7, step_tag="oracle")
    # oracle asked for by name never replaces the scored headline: it goes to sim_<tier>_oracle.json
    assert json.loads((tmp_path / f"sim_{tier}.json").read_text()) == s
    so = json.loads((tmp_path / f"sim_{tier}_oracle.json").read_text())
    assert so["step_tag"] == "oracle" and so["modes"]["oracle"]["summary"] == so["summary"]
    assert so["modes"]["live"] == s["modes"]["live"] and so["bg_sweep"] == sw  # common random numbers
    assert so["false_accept_per_hour"]["scored"] is False


def test_only_the_scored_tag_at_the_model_rate_writes_the_scored_file():
    t = TIERS[0]
    assert R.out_name(t) == R.out_name(t, R.STEP_TAG, None) == f"sim_{t}.json"
    assert R.out_name(t, "oracle") == f"sim_{t}_oracle.json"
    assert R.out_name(t, "live", 0.0) == R.out_name(t, "live", {"hangar": 2.0}) == f"sim_{t}_live_bg.json"
    assert R.out_name(t, "oracle", 2.0) == f"sim_{t}_oracle_bg.json"
    for tag in R.STEP_TAGS:  # no other write collides with live_run's own report, sim_<tier>_live.json
        for bg in (None, 0.5):
            assert R.out_name(t, tag, bg) != f"sim_{t}_live.json"


def test_bg_rate_is_read_only_from_model_yaml(tmp_path, monkeypatch):
    """P4b 3: constants() does not read data/live-attribution.yaml#live-bg-read-rate, so the data owner can retire it."""
    import yaml
    recs = [r for r in yaml.safe_load(L.DATA.read_text()) if r["id"] != "live-bg-read-rate"]
    f = tmp_path / "live-attribution.yaml"
    f.write_text(yaml.safe_dump(recs, sort_keys=False))
    monkeypatch.setattr(L, "DATA", f)
    assert L.bg_default() == {s: float(v) for s, v in BG_READ_PER_MIN.items()}
    monkeypatch.setattr(L, "MODEL_SRC", {k: v for k, v in L.MODEL_SRC.items() if k != "bg_read_per_min"})
    with pytest.raises(KeyError):
        L.constants()


def test_modes_block_refuses_a_headline_its_mode_does_not_reproduce():
    with pytest.raises(RuntimeError):
        L.modes_block(TIERS[0], 2, 7, "live", scored={"summary": {"recall": -1.0}})


# ------------------------------------------------------------------------------------------- P4b 5 on the scored path
@pytest.fixture(scope="module")
def scored_sweep():
    return {t: {bg: R.simulate(t, 100, 7, write=False, bg_per_min=bg) for bg in BGS} for t in TIERS}


@pytest.mark.parametrize("tier", TIERS)
def test_raising_bg_never_helps_the_scored_sim(scored_sweep, tier):
    """Common random numbers, 100 runs, seed 7, run.simulate's default (live): as bg_read_per_min goes 0 -> 0.5 -> 2,
    R-AI-4 (recall), R-AI-5 (caught before commit) and R-AI-8 (protected) never rise and FA/h never falls."""
    s = [scored_sweep[tier][bg]["summary"] for bg in BGS]
    for k in ("recall", "caught_before_commit", "protected"):
        assert s[0][k] >= s[1][k] >= s[2][k], (k, [x[k] for x in s])
    assert s[0]["fa_per_hour"] <= s[1]["fa_per_hour"] <= s[2]["fa_per_hour"], [x["fa_per_hour"] for x in s]


@pytest.mark.parametrize("tier", TIERS)
def test_hold_sensitivity_is_monotone_for_skip(scored_sweep, tier):
    """The attributor hold stays 'skip' (the code default; a per-design hold is a cycle-5 item) and the scored path
    uses it, so live_run's hold_sensitivity for 'skip' is the sweep above, which is monotone (P4b 5)."""
    assert L.HOLD == "skip" and L.constants()["hold"] == "skip"
    for bg in (0.5,):
        assert L.simulate_mode(tier, 10, 7, "live", bg_per_min=bg, hold="skip")["summary"] == \
            R.simulate(tier, 10, 7, write=False, bg_per_min=bg)["summary"]
    assert L.monotone({f"{bg:g}": scored_sweep[tier][bg] for bg in BGS})["ok"]


# ------------------------------------------------------------------------------------------- the pre-cue lower bound
def _cue(t, step):
    return Alert(t, "CUE", "info", step, "test pre-cue")


@pytest.mark.parametrize("pid", ["WL-1", "AM-2"])
def test_score_run_counts_a_pre_cue_only_from_the_step_start_to_the_lead(pid):
    """run.score_run credits CUE_PREVENTION only for an info CUE for the error's step with s.start <= t <= lead; a CUE
    before the step started (live mode: a background read or a false 'next' moved the position early) earns nothing.
    live_run.precue_check's two recounts agree: with the bound = score_run, without it = the pre-switch credit."""
    p = next(x for x in load_all() if x.id == pid)
    e = next(x for x in p.errors if x.type in R.PREVENTABLE and x.type != "omission" and p.steps[0].id != x.step)
    tr, alerts = R.run_once(p, load_params(TIERS[0]), REF, np.random.default_rng(5), [e], step_tag="oracle")
    s = tr.by_id(e.step)
    lead = s.start + R.CUE_LEAD_FRAC * max(s.end - s.start, 0.5)
    assert s.start > 0.02
    base = [a for a in alerts if not (a.level == "CUE" and a.type == "info" and a.step == e.step)]

    def credit(extra):
        al = sorted(base + extra, key=lambda a: a.t)
        res, _, _ = R.score_run(tr, al, np.random.default_rng(0))
        acc = {}
        L.precue_check(tr, al, res, acc)
        r = next(r for r in res if r["error"] == e.id)
        assert r["p_prevented_lb"] == r["p_prevented"]
        return r["p_prevented"], r["p_prevented_nolb"], acc.get("only_early", 0)

    c = R.CUE_PREVENTION
    assert credit([]) == (0.0, 0.0, 0)
    assert credit([_cue(s.start, e.step)]) == (c, c, 0)
    assert credit([_cue(lead, e.step)]) == (c, c, 0)
    assert credit([_cue(s.start - 0.01, e.step)]) == (0.0, c, 1)  # before the step: not a pre-cue of the work
    assert credit([_cue(lead + 0.01, e.step)]) == (0.0, 0.0, 0)
    assert credit([_cue(s.start - 0.01, e.step), _cue(s.start + 0.01, e.step)]) == (c, c, 0)


@pytest.mark.parametrize("tier", TIERS)
def test_live_protected_equals_the_lower_bound_recount_and_oracle_has_no_early_cues(tier):
    """30 runs, seed 7: live R-AI-8 equals precue_check's recount with the bound, and the bound bites (some injections
    were credited only for CUEs before their step started); oracle mode has no such CUE, so the bound leaves oracle
    R-AI-8 unchanged."""
    lv = L.simulate_mode(tier, 30, 7, "live")
    pc = lv["precue_check"]
    assert pc["protected_with_lower_bound"] == lv["summary"]["protected"]
    assert pc["prevented_with_lower_bound"] == pc["prevented"]
    assert pc["cued_only_before_step_start"] > 0
    assert pc["protected_without_lower_bound"] > pc["protected_with_lower_bound"]
    orc = L.simulate_mode(tier, 30, 7, "oracle")["precue_check"]
    assert orc["cued_only_before_step_start"] == 0
    assert orc["protected_without_lower_bound"] == orc["protected_with_lower_bound"] == orc["protected"]
