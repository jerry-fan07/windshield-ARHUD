"""Live (untagged) step attribution: acceptance (a)-(h) of cycle 3 item live-step-attribution (rule P4b,
cycles/c003/rule-review/P4.md; critique #2 and #8). Modules: assistant/live/ (glasses code), assistant/sim/untagged.py
and assistant/sim/live_run.py (simulator). (i) and (j) are checked outside the suite (git diff, private ARGLASSES_OUT).
"""
from __future__ import annotations

import ast
import dataclasses
import inspect
from pathlib import Path

import numpy as np
import pytest
import yaml

from assistant.engine import Engine, Policy
from assistant.events import Obs
from assistant.live import DEFAULT_HOLD, DEFAULT_MATCHER, MATCHERS, Attributor, Read, match
from assistant.procedure import load_all
from assistant.sim import live_run as L
from assistant.sim import run as R
from assistant.sim.perception import Perception
from assistant.sim.untagged import SENTINELS, background_reads, convert
from calc.params import ROOT, load_params, load_requirements

TIERS = [t for t in ("lofi", "hifi") if (ROOT / "designs" / t / "params.yaml").exists()]
LIVE = Path(__file__).resolve().parents[1] / "live"
K = 2  # both designs' ai.policy.k_confirm (test_data_constants_match_the_code checks it)


def proc(pid):
    return next(p for p in load_all() if p.id == pid)


def feed(att, eng, reads):
    """Reads through the attributor into the engine; the engine's alerts."""
    out = []
    for r in reads:
        for o in att.feed(r):
            out += eng.observe(o)
    return out


def alerts_of(out, level="ALERT"):
    return [a for a in out if a.level == level]


def nav(n_next, t0=0.0):
    """'start', then n_next voice 'next' reads, one second apart."""
    return [Read(t0, "start")] + [Read(t0 + 1 + i, "next", channel="voice") for i in range(n_next)]


def labels(texts, t0, channel="text"):
    return [Read(t0 + i, "label", {"text": s}, channel) for i, s in enumerate(texts)]


# ------------------------------------------------------------------------------------------------------- (a)
A_READS = ["Nuclease-free water", "2x qPCR Master Mix\nLOT 2611A EXP 2027-06", "2X qPCR Master Mix",
           "2x qPCR Master Mix"]


def test_a_wl1_label_reads_raise_no_alert():
    """'next' x2 (at mm_mix), the previous step's tube, the mix with its lot line, a case variant, the mix: 0 ALERTs."""
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)
    out = feed(att, eng, nav(2) + labels(A_READS, 10))
    assert alerts_of(out) == []
    assert att.pos == p.index("mm_mix")
    assert "object" in eng.s["mm_mix"].ok  # the k reads of the mix (lot line and case variant) confirmed it


def test_a_naive_attribution_raises_three_alerts():
    """The contrast: every read given the step the 'next' count says, exact compare (what critique #2 measured)."""
    p = proc("WL-1")
    eng = Engine(p)
    out, pos = [], -1
    for r in nav(2):
        pos += 1
        out += eng.observe(Obs(r.t, "step_start", p.steps[pos].id))
    for r in labels(A_READS, 10):
        out += eng.observe(Obs(r.t, "object", p.steps[pos].id, {"label": r.payload["text"]}))
    assert pos == p.index("mm_mix")
    assert len(alerts_of(out)) == 3


# ------------------------------------------------------------------------------------------------------- (b)
def test_b_lookalike_at_current_step_alerts_once():
    """After entering mm_primer_r, k reads of 'GAPDH-F 10uM' (its declared lookalike) and no 'GAPDH-R 10uM':
    exactly one wrong_object ALERT, naming mm_primer_r; more reads of it do not repeat it."""
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)
    out = feed(att, eng, nav(4))
    assert att.pos == p.index("mm_primer_r")
    out += feed(att, eng, labels(["GAPDH-F 10uM"] * K, 20))
    out += feed(att, eng, labels(["GAPDH-F 10uM"] * (2 * K), 30))
    al = alerts_of(out)
    assert [(a.type, a.step) for a in al] == [("wrong_object", "mm_primer_r")]
    assert al[0].evidence["seen"] == "GAPDH-F 10uM"


def test_b_needs_k_reads_and_no_expected_label_read():
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)  # fewer than k reads: nothing
    assert alerts_of(feed(att, eng, nav(4) + labels(["GAPDH-F 10uM"] * (K - 1), 20))) == []
    att, eng = Attributor(p, k_confirm=K), Engine(p)  # the right tube read since entering the step: suppressed
    out = feed(att, eng, nav(4) + labels(["GAPDH-R 10uM"] + ["GAPDH-F 10uM"] * (2 * K), 20))
    assert alerts_of(out) == []


def test_b_completed_and_nonstep_labels_are_dropped():
    """Background reads of a completed step's item and of a non-step item are dropped, not alerted."""
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)
    out = feed(att, eng, nav(4) + labels(["Nuclease-free water"] * (2 * K) + ["Kimwipes"] * (2 * K), 20))
    assert alerts_of(out) == []
    assert att.pos == p.index("mm_primer_r")
    assert att.stats["label:drop_completed"] == 2 * K and att.stats["label:drop_nonstep"] == 2 * K


# ------------------------------------------------------------------------------------------------------- (c)
def omitted_probe_run(n_probe_reads: int, at_next: int):
    """WL-1 with mm_probe omitted: the person reads mm_primer_r, says 'next' at the vortex (the attributor, at
    mm_probe, cannot tell), and 'next' until the attributor is at dispense_mm, whose gate verifies mm_probe.
    n_probe_reads reads of the probe tube's label happen after `at_next` 'next's. Returns (attributor, engine,
    alerts)."""
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)
    out = feed(att, eng, nav(4))  # at mm_primer_r
    out += feed(att, eng, labels(["GAPDH-R 10uM"] * K, 10))
    out += feed(att, eng, [Read(14, "value", {"kind": "pipette_volume", "value": 84.5}, "text")] * K)
    for i in range(3):
        if i == at_next:
            out += feed(att, eng, labels(["GAPDH probe 5uM"] * n_probe_reads, 20 + 10 * i))
        if att.pos == p.index("dispense_mm"):
            break
        out += feed(att, eng, [Read(25 + 10 * i, "next", channel="voice")])
    assert att.pos == p.index("dispense_mm")
    assert alerts_of(out) == []
    return att, eng, out


def probe_asks(out):
    return [a for a in alerts_of(out, "ASK") if a.step == "mm_probe" and a.evidence.get("check") == "object"]


@pytest.mark.parametrize("at_next", [0, 1, 2])
def test_c_fewer_than_k_reads_of_omitted_step_do_not_mark_it_ok(at_next):
    """< k_confirm reads of the omitted step's label, ahead of (R3), at (R1) or just behind (R4) the position: the
    step is not marked ok and the gate still asks."""
    att, eng, out = omitted_probe_run(K - 1, at_next)
    assert "object" not in eng.s["mm_probe"].ok
    assert len(probe_asks(out)) == 1
    assert alerts_of(out) == []


@pytest.mark.parametrize("at_next", [0, 1, 2])
def test_c_k_reads_of_omitted_step_confirm_it_documented_limit(at_next):
    """What happens at >= k_confirm reads (documented, not wanted): the tube picked up and never used confirms the
    omitted step (R3 from mm_primer_r, R1 at mm_probe, R4 from mm_vortex) and the gate does not ask. A label read
    cannot tell a tube in hand from a tube used; only the step's own work reading could (assistant/live/attribute.py
    docstring)."""
    att, eng, out = omitted_probe_run(K, at_next)
    assert "object" in eng.s["mm_probe"].ok
    assert probe_asks(out) == []


def test_c_hold_skip_keeps_label_reads_from_skipping_unsettled_steps():
    """At mm_primer_f with its checks due, k reads of the probe label (two steps on) are held under 'skip'; with
    hold 'none' they confirm mm_probe and jump over mm_primer_r, whose gate then asks."""
    p = proc("WL-1")
    reads = nav(3) + labels(["GAPDH probe 5uM"] * K, 10)
    att = Attributor(p, k_confirm=K, hold="skip")
    feed(att, Engine(p), reads)
    assert att.pos == p.index("mm_primer_f") and att.stats["label:held_R3"] == K
    att = Attributor(p, k_confirm=K, hold="none")
    feed(att, Engine(p), reads)
    assert att.pos == p.index("mm_probe")
    att, eng = Attributor(p, k_confirm=K, hold="never"), Engine(p)  # evidence emitted, position kept
    feed(att, eng, reads)
    assert att.pos == p.index("mm_primer_f") and "object" in eng.s["mm_probe"].ok
    assert DEFAULT_HOLD == "skip"


# ------------------------------------------------------------------------------------------------------- (d)
def test_d_convert_never_passes_sentinels_or_steps():
    """untagged.convert: Reads have no step field, no sentinel string, and sentinels in the oracle Obs exist."""
    assert "step" not in {f.name for f in dataclasses.fields(Read)}
    params, ref = load_params(TIERS[0]), load_requirements()["reference"]
    n_sent = 0
    for p in load_all():
        rng = np.random.default_rng(11)
        for run in range(40):
            tr = R.make_trace(p, rng, [e for e in p.errors if e.type == "wrong_object"][:1])
            perc = Perception(params, ref, p, rng)
            obs = perc.observe(tr)
            n_sent += sum(o.kind == "object" and o.data.get("label") in SENTINELS for o in obs)
            reads, direct = convert(obs, tr, p, perc, seed=7, run=run, bg_per_min=0.5, false_accept_per_hour=10)
            for r in reads:
                assert not any(s in str(v) for s in SENTINELS for v in r.payload.values())
            assert all(o.kind == "step_seen" for o in direct)
    assert n_sent > 0  # the check above had sentinels to remove


class _Leaky(Perception):
    """Perception whose work and voice Obs carry a bogus step: live mode must not depend on Obs.step."""

    def observe(self, tr):
        return [o if o.kind == "step_seen" else dataclasses.replace(o, step="LEAK") for o in super().observe(tr)]


class _Guarded(Engine):
    seen_steps: set = set()

    def observe(self, o):
        _Guarded.seen_steps.add(o.step)
        assert o.step != "LEAK", "a work reading reached the engine with the step perception gave it"
        return super().observe(o)


def _keys(alerts):
    return [(a.t, a.level, a.type, a.step, a.message) for a in alerts]


@pytest.mark.parametrize("tier", TIERS)
def test_d_live_mode_attributes_every_work_reading(tier, monkeypatch):
    """Replacing every work and voice Obs's step with 'LEAK' changes no live alert and no 'LEAK' reaches the engine;
    the same leak changes oracle mode (the test can fail)."""
    params, ref = load_params(tier), load_requirements()["reference"]
    runs = []
    for p in load_all():
        for ri in range(6):
            inj = [p.errors[ri % len(p.errors)]] if ri % 2 else []
            runs.append((p, ri, inj))

    def go(mode):
        out = []
        for p, ri, inj in runs:
            rng = np.random.default_rng(1000 + ri)
            out.append(_keys(L.run_once_mode(p, params, ref, rng, inj, mode, seed=7, run=ri, bg_per_min=0.5)[1]))
        return out

    live, oracle = go("live"), go("oracle")
    monkeypatch.setattr(L, "Perception", _Leaky)
    monkeypatch.setattr(L, "Engine", _Guarded)
    _Guarded.seen_steps = set()
    assert go("live") == live
    assert "LEAK" not in _Guarded.seen_steps
    monkeypatch.setattr(L, "Engine", Engine)
    assert go("oracle") != oracle


# ------------------------------------------------------------------------------------------------------- (e)
def _imports(path: Path) -> set[str]:
    pkg = ["assistant", "live"]
    mods = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            mods |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = pkg[:len(pkg) - node.level + 1] if node.level else []
            mod = ".".join(base + ([node.module] if node.module else []))
            mods.add(mod)
            mods |= {f"{mod}.{a.name}" for a in node.names}
    return mods


def test_e_live_package_imports_nothing_from_sim_or_bench():
    files = sorted(LIVE.glob("*.py"))
    assert {f.name for f in files} >= {"__init__.py", "attribute.py", "match.py"}
    for f in files:
        bad = [m for m in _imports(f) if m.startswith(("assistant.sim", "bench")) or m in ("sim", "bench")]
        assert bad == [], f"{f.name} imports {bad}"
    assert "assistant.events.Obs" in _imports(LIVE / "attribute.py")  # the resolver sees relative imports


# ------------------------------------------------------------------------------------------------------- (f)
def _variants(s: str) -> list[str]:
    from assistant.sim.untagged import CONFUSIONS
    out = [s, s.upper(), s.lower(), s.swapcase(), s.replace(" ", ""), s.replace(" ", "\n"), " " + s + " ", s + ".",
           "", "   "]
    for i, ch in enumerate(s):
        out.append(s[:i] + s[i + 1:])
        out += [s[:i] + c + s[i + 1:] for c in CONFUSIONS.get(ch, "")]
    return out


def test_f_matchers_agree_with_bench():
    pytest.importorskip("cv2")
    BL = pytest.importorskip("bench.lookalike")
    assert tuple(BL.MATCHERS) == MATCHERS
    n = 0
    for pr in BL.label_pairs():
        e, lk = pr["expected"], pr["lookalike"]
        for read in set(_variants(e) + _variants(lk)):
            for m in MATCHERS:
                assert match(read, e, lk, m) == BL.match(read, e, lk, m), (read, e, lk, m)
                assert match(read, lk, e, m) == BL.match(read, lk, e, m), (read, lk, e, m)
                n += 2
    assert n > 1000


def test_f_lot_lines_are_read_by_the_normalising_matchers():
    e, lk = "2x qPCR Master Mix", "2x PCR Master Mix"
    for tail in ("LOT 2611A EXP 2027-06", "Lot: 2611A\nExp 2027-06-30", "2027-06", "BATCH 77 / USE BY 06/2027"):
        read = e + "\n" + tail
        assert all(match(read, e, lk, m) for m in ("norm", "lev1", "aware")), read
        assert not match(read, e, lk, "exact")
        assert not match(lk + "\n" + tail, e, lk, "norm")
    assert not match(e + "\n10 uL", e, lk, "norm")  # a line that is not a lot or date line is kept
    assert DEFAULT_MATCHER == "norm"


# ------------------------------------------------------------------------------------------------------- (g)
def _draw(proc_, rng):
    inject, used = [], set()
    for e in proc_.errors:
        if e.step not in used and rng.random() < R.INJECT_P:
            inject.append(e)
            used.add(e.step)
    return inject


# After the P4b 6 switch run.run_once / run.simulate take step_tag (default "live"); oracle is then asked for by name.
ORACLE = {"step_tag": "oracle"} if "step_tag" in inspect.signature(R.run_once).parameters else {}


def _full(alerts):
    return [(a.t, a.level, a.type, a.step, a.message, sorted((k, repr(v)) for k, v in a.evidence.items()))
            for a in alerts]


@pytest.mark.parametrize("tier", TIERS)
def test_g_oracle_mode_equals_run_once(tier):
    """Oracle mode's per-run alert lists equal run.run_once's, 100 runs, seed 7, run.simulate's draw order."""
    params, ref = load_params(tier), load_requirements()["reference"]
    ra, rb = np.random.default_rng(7), np.random.default_rng(7)
    for p in load_all():
        for ri in range(100):
            ia, ib = _draw(p, ra), _draw(p, rb)
            assert [e.id for e in ia] == [e.id for e in ib]
            ta, aa = R.run_once(p, params, ref, ra, ia, **ORACLE)
            tb, ab = L.run_once_mode(p, params, ref, rb, ib, "oracle", seed=7, run=ri)
            assert _full(aa) == _full(ab), (tier, p.id, ri)
            R.score_run(ta, aa, ra)
            R.score_run(tb, ab, rb)


@pytest.mark.parametrize("tier", TIERS)
def test_g_oracle_summary_equals_run_simulate(tier):
    a = R.simulate(tier, 20, 7, write=False, **ORACLE)
    b = L.simulate_mode(tier, 20, 7, "oracle")
    assert a["summary"] == b["summary"]
    assert a["by_type"] == b["by_type"]
    assert a["per_procedure"] == b["per_procedure"]


# ------------------------------------------------------------------------------------------------------- (h)
@pytest.fixture(scope="module")
def bg_sweep():
    return {tier: {bg: L.simulate_mode(tier, 100, 7, "live", bg_per_min=bg) for bg in (0.0, 0.5, 2.0)}
            for tier in TIERS}


@pytest.mark.parametrize("tier", TIERS)
def test_h_background_reads_never_help(bg_sweep, tier):
    """Common random numbers, 100 runs, seed 7: as bg_read_per_min goes 0 -> 0.5 -> 2, R-AI-4 (recall), R-AI-5
    (caught before commit) and R-AI-8 (protected) never rise and FA/h never falls (P4b 5)."""
    s = [bg_sweep[tier][bg]["summary"] for bg in (0.0, 0.5, 2.0)]
    for k in ("recall", "caught_before_commit", "protected"):
        assert s[0][k] >= s[1][k] >= s[2][k], (k, [x[k] for x in s])
    assert s[0]["fa_per_hour"] <= s[1]["fa_per_hour"] <= s[2]["fa_per_hour"], [x["fa_per_hour"] for x in s]
    assert L.monotone({f"{bg:g}": bg_sweep[tier][bg] for bg in (0.0, 0.5, 2.0)})["ok"]


@pytest.mark.parametrize("tier", TIERS)
def test_d_no_sentinel_reaches_the_attributor_in_100_runs(bg_sweep, tier):
    for bg in (0.0, 0.5, 2.0):
        sent = bg_sweep[tier][bg]["sentinels"]
        assert sent["in_oracle_obs"] > 0 and sent["in_reads"] == 0, sent


def test_background_reads_are_nested_across_rates():
    """Common random numbers in the sweep: the reads at a lower rate are the first reads at a higher rate."""
    p = proc("WL-1")
    params, ref = load_params(TIERS[0]), load_requirements()["reference"]
    rng = np.random.default_rng(3)
    tr = R.make_trace(p, rng, [])
    perc = Perception(params, ref, p, rng)
    got = {x: background_reads(tr, p, perc, seed=7, run=5, bg_per_min=x, k=K) for x in (0.0, 0.5, 2.0)}
    key = [[(r.t, r.payload["text"]) for r in got[x]] for x in (0.0, 0.5, 2.0)]
    assert key[0] == [] and len(key[1]) <= len(key[2]) and key[2][:len(key[1])] == key[1]
    assert len(key[2]) > 0


# ------------------------------------------------------------------------------------------------------- data
def test_data_constants_match_the_code():
    c = L.constants()
    assert c["matcher"] == DEFAULT_MATCHER and c["hold"] == DEFAULT_HOLD == L.HOLD
    assert c["max_jump"] == Policy().max_jump
    assert c["bg_sweep"] == [0.0, 0.5, 2.0]
    recs = {r["id"]: r for r in yaml.safe_load(L.DATA.read_text())}
    k = recs["live-attributor-policy"]["specs"]["k_confirm"]["v"]
    p = load_all()[0]
    for tier in TIERS:
        params = load_params(tier)
        assert Perception(params, load_requirements()["reference"], p, None).k == k == K
        assert R.policy_for(params).max_jump == c["max_jump"]
