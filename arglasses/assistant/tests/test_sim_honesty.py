"""Simulator honesty part 2 (backlog B-23): no early credit, gate integrity, step-report delay, tool ranges, no reward
for step noise. Acceptance points (a)-(e) of cycle 2 item sim-honesty-2."""
import copy

import numpy as np
import pytest

from assistant.engine import Engine, Policy
from assistant.events import Alert, Obs
from assistant.procedure import ErrorMode, load_all
from assistant.sim import run as run_mod
from assistant.sim.perception import FALLBACK_STEP_DELAY_REF, Perception, poisson_quantile, step_delay, tool_ranges
from assistant.sim.run import error_time, policy_for, run_once, score_run, simulate
from assistant.sim.trace import make_trace
from calc.params import Params, _walk, load_params, load_requirements
from calc.sources import DATA_SPEC, records

TIERS = ("lofi", "hifi")
FP_SWEEP = (0.0, 0.1, 0.3, 1.0)
REF = load_requirements()["reference"]
PROCS = {p.id: p for p in load_all()}


def _with(params: Params, path: str, value) -> Params:
    """An in-memory copy of a design's params with one key set (the design file is not touched)."""
    raw = copy.deepcopy(params.raw)
    node = raw
    keys = path.split(".")
    for k in keys[:-1]:
        node = node.setdefault(k, {})
    node[keys[-1]] = value
    leaves = {}
    _walk(raw, "", leaves)
    return Params(params.tier, raw, leaves)


def _spec(ref: str):
    m = DATA_SPEC.match(ref)
    return records()[f"{m.group(1)}#{m.group(2)}"]["specs"][m.group(3)]["v"]


# ---------------------------------------------------------------- (a) no reward for step noise
@pytest.mark.parametrize("tier", TIERS)
def test_step_noise_never_raises_catch_rates(tier):
    """Common random numbers: same seed, same draws; only ai.channels.step.fp_per_min changes. Neither the headline
    (Monte Carlo notice draws) nor its exact expectation (sensitivity.current_rule) may rise with the rate."""
    base = load_params(tier)
    keys = ("recall", "caught_before_commit", "protected")
    head, exact = [], []
    for fp in FP_SWEEP:
        out = simulate(tier, runs=40, seed=7, write=False,
                       params=_with(base, "ai.channels.step.fp_per_min", {"v": fp, "src": "test"}))
        head.append([out["summary"][k] for k in keys])
        exact.append([out["sensitivity"]["current_rule"][k] for k in keys])
    for series in (head, exact):
        for lo, hi in zip(series, series[1:]):
            assert all(b <= a for a, b in zip(lo, hi)), (tier, FP_SWEEP, series)
    # non-vacuous, and neutral about asks/h (whether a spurious recognition may silence a 'step'-only ASK is an open
    # follow-up): the sweep really adds spurious recognitions, never fewer as the rate rises
    n_fp = []
    for fp in FP_SWEEP:
        params = _with(base, "ai.channels.step.fp_per_min", {"v": fp, "src": "test"})
        n = 0
        for proc in PROCS.values():
            tr = make_trace(proc, np.random.default_rng(7), [])
            obs = Perception(params, REF, proc, np.random.default_rng(7)).observe(tr)
            n += sum(o.channel == "step-fp" for o in obs)
        n_fp.append(n)
    assert n_fp == sorted(n_fp) and n_fp[-1] > n_fp[0] == 0, n_fp


@pytest.mark.parametrize("tier", TIERS)
def test_step_noise_only_removes_alerts_per_run(tier):
    """Run by run (same seed), a higher step fp_per_min yields a subset of the alerts of a lower one: spurious
    recognitions are nested across the sweep and can only mark steps seen, never open a gate, cue or timer."""
    base = load_params(tier)
    sweep = [_with(base, "ai.channels.step.fp_per_min", {"v": fp, "src": "test"}) for fp in FP_SWEEP]
    added_fp = 0
    for proc in PROCS.values():
        inject = [e for e in proc.errors if e.type == "omission"][:1]
        for seed in range(4):
            prev = None
            for params in sweep:
                tr, alerts = run_once(proc, params, REF, np.random.default_rng(seed), inject)
                got = {(a.t, a.level, a.type, a.step) for a in alerts}
                if prev is not None:
                    assert got <= prev, (tier, proc.id, seed, sorted(got - prev))
                prev = got
            obs = Perception(sweep[-1], REF, proc, np.random.default_rng(seed)).observe(tr)
            added_fp += sum(o.channel == "step-fp" for o in obs)
    assert added_fp > 0  # the sweep really adds spurious recognitions


def test_poisson_quantile_is_nested_and_poisson():
    rng = np.random.default_rng(0)
    u = rng.random(4000)
    for x in u[:500]:
        ks = [poisson_quantile(x, lam) for lam in (0.0, 0.5, 2.0, 9.0, 60.0)]
        assert ks == sorted(ks) and ks[0] == 0
    for lam in (0.7, 12.0):
        ks = np.array([poisson_quantile(x, lam) for x in u])
        assert abs(ks.mean() - lam) < 0.06 * lam + 0.05 and abs(ks.var() - lam) < 0.12 * lam + 0.05


# ---------------------------------------------------------------- (b) step reports after completion + delay
STEP_CH = {"recall": {"v": 0.8, "src": "data/perception-channels.yaml#chan-step-ondevice-psr.recall"},
           "fp_per_min": {"v": 0.05, "src": "test"}, "path": "fast"}


@pytest.mark.parametrize("tier", TIERS)
def test_true_step_reports_arrive_after_completion_plus_delay(tier):
    params = load_params(tier)
    if step_delay(params)[0] is None:  # a design without a step channel: test the channel on a copy that has one
        params = _with(params, "ai.channels.step", STEP_CH)
    delay, src = step_delay(params)
    assert delay is not None and delay > 0 and src
    rng = np.random.default_rng(3)
    n = 0
    for proc in PROCS.values():
        perc = Perception(params, REF, proc, rng)
        assert perc.step_delay_s == delay
        for _ in range(5):
            tr = make_trace(proc, rng, [e for e in proc.errors if rng.random() < 0.3][:2])
            for o in perc.observe(tr):
                if o.kind == "step_seen" and o.channel == "step":
                    s = tr.by_id(o.step)
                    assert s.performed
                    assert o.t_cap == pytest.approx(s.end + delay)
                    assert o.t >= s.end + delay, (proc.id, o.step, o.t, s.end, delay)
                    n += 1
    assert n > 50
    out = simulate(tier, runs=2, seed=1, write=False, params=params)
    assert out["step_delay_s"] == delay and out["step_delay_src"] == src


def test_step_delay_resolution_order():
    hifi = load_params("hifi")
    step = copy.deepcopy(STEP_CH)
    # (i) a design delay_s wins
    p = _with(hifi, "ai.channels.step", {**step, "delay_s": {"v": 7.5, "src": "MEASURED: x"}})
    d, src = step_delay(p)
    assert d == 7.5 and "design ai.channels.step.delay_s" in src and "MEASURED: x" in src
    # (ii) else the psr_delay_s of the record the recall cites
    for rec in ("chan-step-ondevice-psr", "chan-step-ondevice-psr-errorruns"):
        ref = f"data/perception-channels.yaml#{rec}.recall"
        p = _with(hifi, "ai.channels.step", {**step, "recall": {"v": 0.8, "src": ref}})
        d, src = step_delay(p)
        assert d == _spec(f"data/perception-channels.yaml#{rec}.psr_delay_s") and rec in src
    # (iii) else the best-F1 published recogniser's delay (STORM-PSR), read from the data file, marked ASSUMED
    p = _with(hifi, "ai.channels.step", {**step, "recall": {
        "v": 0.433, "src": "data/perception-channels.yaml#chan-step-vlm-zeroshot.recall"}})
    d, src = step_delay(p)
    assert d == _spec(FALLBACK_STEP_DELAY_REF) and src.startswith("ASSUMED:") and "fallback" in src
    # a design delay before completion is refused: PSR counts such a report as a false positive
    with pytest.raises(ValueError):
        step_delay(_with(hifi, "ai.channels.step", {**step, "delay_s": {"v": -5, "src": "x"}}))
    # no step channel: no delay
    raw = copy.deepcopy(hifi.raw)
    raw["ai"]["channels"].pop("step", None)
    leaves = {}
    _walk(raw, "", leaves)
    assert step_delay(Params("hifi", raw, leaves)) == (None, None)


# ---------------------------------------------------------------- (c) connected-tool ranges
NORTRONIC = {"name": "Norbar NorTronic 43536 (test copy)", "ref_id": "norbar-nortronic",
             "kinds": {"v": ["torque_ftlb"], "src": "data/hifi-parts.yaml#norbar-nortronic-43536"}}


def _tool_obs(params, proc, inject, n=150, seed=4):
    rng = np.random.default_rng(seed)
    perc = Perception(params, REF, proc, rng)
    out = []
    for _ in range(n):
        out += [(o.step, o.channel, o.data["value"]) for o in perc.observe(make_trace(proc, rng, inject))
                if o.kind == "value"]
    return out


def test_out_of_range_tool_value_falls_back_to_text():
    """AM-1 seat torque 150 lbf ft is above the NorTronic's range: no tool reading, the camera text path reads it."""
    params = _with(load_params("hifi"), "connected_tools", [NORTRONIC])
    lo, hi = _spec("data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range")
    am1 = PROCS["AM-1"]
    seat, final = am1.step("torque_seat").value, am1.step("torque_final").value
    assert seat["expected"] > hi and lo <= final["expected"] <= hi
    assert tool_ranges(params)["torque_ftlb"][0]["range"] == [lo, hi]
    obs = _tool_obs(params, am1, [])
    seat_ch = {ch for st, ch, _ in obs if st == "torque_seat"}
    final_ch = [ch for st, ch, _ in obs if st == "torque_final"]
    assert "tool" not in seat_ch and "text" in seat_ch
    assert final_ch.count("tool") > 0.9 * 150
    # a wrong final torque of 150 (out of range) is not read by the tool either
    wrong = next(e for e in am1.errors if e.id == "final_torque_wrong")
    assert final["wrong"] > hi
    obs = _tool_obs(params, am1, [wrong])
    assert not [1 for st, ch, _ in obs if st == "torque_final" and ch == "tool"]
    assert [1 for st, ch, v in obs if st == "torque_final" and ch == "text" and v == final["wrong"]]


def test_tool_that_cannot_reach_the_expected_value_is_not_on_the_step():
    """AM-1 seat torque is specified at 150 lbf ft, above the NorTronic's range, so another wrench seats the wheel: a
    wrong seat torque of 75 (inside the range) must not be read by the NorTronic either. Otherwise the tool would appear
    on the step only when the error is present."""
    params = _with(load_params("hifi"), "connected_tools", [NORTRONIC])
    am1 = PROCS["AM-1"]
    lo, hi = _spec("data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range")
    seat = am1.step("torque_seat").value
    wrong = next(e for e in am1.errors if e.step == "torque_seat" and e.type == "wrong_value")
    assert seat["expected"] > hi and lo <= seat["wrong"] <= hi
    obs = _tool_obs(params, am1, [wrong])
    assert not [1 for st, ch, _ in obs if st == "torque_seat" and ch == "tool"]
    assert [1 for st, ch, v in obs if st == "torque_seat" and ch == "text" and v == seat["wrong"]]


def test_tool_range_on_the_entry_narrows_but_never_widens_the_record():
    am1 = PROCS["AM-1"]
    # narrowing: an entry range of [20, 30] drops the torque_final reading (40) from the tool
    entry = {**NORTRONIC, "range": {"torque_ftlb": {"v": [20, 30], "src": "test"}}}
    params = _with(load_params("hifi"), "connected_tools", [entry])
    r = tool_ranges(params)["torque_ftlb"][0]
    assert r["range"] == [20.0, 30.0] and "within data/hifi-parts.yaml#norbar-nortronic-43536" in r["src"]
    assert not [1 for st, ch, _ in _tool_obs(params, am1, [], n=40) if ch == "tool"]
    # widening: an entry range of [10, 200] does not make the tool read the seat torque (150)
    entry = {**NORTRONIC, "range": {"torque_ftlb": {"v": [10, 200], "src": "test"}}}
    params = _with(load_params("hifi"), "connected_tools", [entry])
    lo, hi = _spec("data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range")
    assert tool_ranges(params)["torque_ftlb"][0]["range"] == [max(10.0, lo), min(200.0, hi)]
    obs = _tool_obs(params, am1, [], n=40)
    assert not [1 for st, ch, _ in obs if st == "torque_seat" and ch == "tool"]
    assert [1 for st, ch, _ in obs if st == "torque_final" and ch == "tool"]
    # an entry range is reported alone when the cited record has none, but such an entry has no record, so no priced
    # BOM line: calc.metrics.connected_tools does not count it and the simulator credits no tool reading (P14(b),
    # cycles/c004/rule-review/P14.md). The old rule read the seat torque here through the entry range alone, which was
    # the phantom-tool lever; this assertion was rewritten for P14(b).
    entry = {"name": "no record", "kinds": {"v": ["torque_ftlb"], "src": "ASSUMED: test"},
             "range": {"torque_ftlb": {"v": [10, 200], "src": "test"}}}
    params = _with(load_params("hifi"), "connected_tools", [entry])
    assert tool_ranges(params)["torque_ftlb"][0]["range"] == [10.0, 200.0]
    assert not [1 for st, ch, _ in _tool_obs(params, am1, [], n=40) if ch == "tool"]


def test_tool_kind_without_a_range_is_reported_and_not_credited():
    entry = {"name": "a tool citing no record", "kinds": {"v": ["torque_ftlb"], "src": "ASSUMED: test"}}
    params = _with(load_params("hifi"), "connected_tools", [entry])
    r = tool_ranges(params)["torque_ftlb"][0]
    assert r["range"] is None and "none found" in r["src"] and "not credited" in r["src"]
    assert not [1 for st, ch, _ in _tool_obs(params, PROCS["AM-1"], [], n=40) if ch == "tool"]
    out = simulate("hifi", runs=1, seed=1, write=False, params=params)
    assert out["tool_ranges"]["torque_ftlb"][0]["range"] is None


# ---------------------------------------------------------------- (c2) P14(b): only counted connected tools read
# The P14 judge's phantom (cycles/c004/rule-review/P14.md, probe table): a torque entry with a 10-250 range and no BOM
# line (its kinds.src is a vendor URL, not a data record a priced bom.csv line carries).
PHANTOM = {"name": "phantom torque wrench", "kinds": {"v": ["torque_ftlb"], "src": "https://www.norbar.com/"},
           "range": {"torque_ftlb": {"v": [10, 250], "src": "https://www.norbar.com/"}}}
# a name-only entry: a tool's name with bare kinds and a bare range, no record (the old rule credited the bare range)
NAME_ONLY = {"name": "Norbar NorTronic 43536 BLE torque wrench", "kinds": ["torque_ftlb"],
             "range": {"torque_ftlb": [10, 250]}}


def _hifi_plus(entry):
    base = load_params("hifi")
    tools = copy.deepcopy(base.raw.get("connected_tools") or [])
    return base, _with(base, "connected_tools", tools + [copy.deepcopy(entry)])


@pytest.mark.parametrize("entry", [PHANTOM, NAME_ONLY], ids=["phantom", "name_only"])
def test_uncounted_tool_entry_yields_no_tool_reads(entry):
    """P14(b): Perception's tool kinds and ranges come only from the entries calc.metrics.connected_tools counts. An
    uncounted entry added to HiFi changes no observation, although its 10-250 range covers AM-1's seat torque (150)."""
    from calc.metrics import connected_tools
    from calc.params import load_bom
    from assistant.sim.perception import counted_tools
    base, p = _hifi_plus(entry)
    assert counted_tools(p) == counted_tools(base) == connected_tools(base, load_bom("hifi"))["entries"]
    assert len(tool_ranges(p)["torque_ftlb"]) == len(tool_ranges(base)["torque_ftlb"]) + 1  # still reported
    am1 = PROCS["AM-1"]
    assert am1.step("torque_seat").value["expected"] == 150
    obs = _tool_obs(p, am1, [], n=60)
    assert not [1 for st, ch, _ in obs if st == "torque_seat" and ch == "tool"]
    assert obs == _tool_obs(base, am1, [], n=60)
    alone = _with(base, "connected_tools", [copy.deepcopy(entry)])  # the entry as the design's only tool
    assert counted_tools(alone) == {}
    assert not [1 for st, ch, _ in _tool_obs(alone, am1, [], n=60) if ch == "tool"]


def test_phantom_tool_raises_neither_the_sim_nor_hifi_claimed(monkeypatch):
    """P14 acceptance: one phantom torque entry (range 10-250, no BOM line) leaves the simulator output unchanged on
    common random numbers, and HiFi's claimed score and score do not rise."""
    from calc import metrics as M
    from calc.params import load_bom
    from eval import score as S
    base, p = _hifi_plus(PHANTOM)
    a = simulate("hifi", runs=20, seed=7, write=False, params=base)
    b = simulate("hifi", runs=20, seed=7, write=False, params=p)
    for k in ("summary", "by_type", "per_procedure", "per_channel", "asks", "sensitivity"):
        assert a[k] == b[k], k

    def score(params, summary):
        monkeypatch.setattr(S, "load_params", lambda t: params)
        monkeypatch.setattr(S, "load_bom", lambda t: load_bom("hifi"))
        monkeypatch.setattr(M, "sim_metric", lambda t, k: (summary.get(k), "test"))
        r = S.score_tier("hifi", load_requirements())
        return r["score"], r["claimed"]

    (s0, c0), (s1, c1) = score(base, a["summary"]), score(p, b["summary"])
    assert c1 <= c0 and s1 <= s0, ((s0, c0), (s1, c1))


def test_sum_ms_uses_the_one_summand_predicate():
    """P14(a): perception._sum_ms uses calc.metrics.is_summand (the same object once calc.metrics has it). A latency
    subtree with any non-summand leaf sums to None, so the path takes the 1000 ms fallback."""
    import calc.metrics as M
    from assistant.sim import perception as P
    if hasattr(M, "is_summand"):
        assert P.is_summand is M.is_summand
        for v in (0, 0.0, 12, 3.5, -1, -0.5, "12", True, False, None, float("nan"), float("inf"), [1]):
            assert P._is_summand_local(v) == M.is_summand(v), v
    for tier in TIERS:
        p = load_params(tier)
        for path in ("latency.fast", "latency.vlm"):
            leaves = p.subtree(path).values()
            assert P._sum_ms(p, path) == sum(float(l.v) for l in leaves) > 0  # honest designs: every leaf a summand
    hifi = load_params("hifi")
    for bad in ("12", True, -5.0, float("nan"), float("inf"), None):
        q = _with(hifi, "latency.fast.extra_ms", {"v": bad, "src": "test"})
        assert P._sum_ms(q, "latency.fast") is None, bad
        perc = Perception(q, REF, PROCS["AM-1"], np.random.default_rng(0))
        assert perc.lat["fast"] is None and 800.0 / 1000 <= perc._lat("fast") <= 1250.0 / 1000  # the 1000 ms fallback
    q = _with(hifi, "latency.fast.extra_ms", {"v": 0, "src": "test"})  # a zero is a summand
    assert P._sum_ms(q, "latency.fast") == P._sum_ms(hifi, "latency.fast")


def test_tool_range_src_keeps_the_record_tag():
    params = _with(load_params("hifi"), "connected_tools", [NORTRONIC])
    rec = records()["hifi-parts.yaml#norbar-nortronic-43536"]["specs"]["torque_ftlb_range"]
    tag = rec.get("tag") if isinstance(rec, dict) else None
    src = tool_ranges(params)["torque_ftlb"][0]["src"]
    assert src == "data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range" + (f" ({tag})" if tag else "")


# ---------------------------------------------------------------- (d) no early credit
def test_alert_before_the_error_is_not_matched(monkeypatch):
    monkeypatch.setattr(run_mod, "P_NOTICE", 1.0)
    proc = PROCS["WL-1"]
    omit = next(e for e in proc.errors if e.id == "omit_probe")
    tr = make_trace(proc, np.random.default_rng(0), [omit])
    inj = tr.injected[0]
    assert inj.t == tr.by_id("mm_probe").start
    early_ask = Alert(inj.t - 1.0, "ASK", "unverified", "mm_probe", "early", {"check": "object"})
    early_alert = Alert(inj.t - 0.5, "ALERT", "sequence", "mm_probe", "early", {})
    res, fa, _ = score_run(tr, [early_ask, early_alert], np.random.default_rng(0))
    assert not res[0]["caught"] and not res[0]["matched"] and res[0]["early_refused"] == [0, 1]
    assert fa == [early_alert]  # an early ALERT is a false alarm
    late_ask = Alert(inj.t + 1.0, "ASK", "unverified", "mm_probe", "late", {"check": "object"})
    res, fa, _ = score_run(tr, [early_ask, late_ask], np.random.default_rng(0))
    assert res[0]["caught"] and res[0]["before"] and res[0]["matched"] == [1] and res[0]["early_refused"] == [0]


@pytest.mark.parametrize("tier", TIERS)
def test_no_simulated_match_precedes_its_error(tier):
    params = load_params(tier)
    rng = np.random.default_rng(9)
    n = 0
    for proc in PROCS.values():
        for _ in range(6):
            tr, alerts = run_once(proc, params, REF, rng, [e for e in proc.errors if rng.random() < 0.4])
            res, _, _ = score_run(tr, alerts, rng)
            for inj, r in zip(tr.injected, res):
                assert all(alerts[i].t >= inj.t for i in r["matched"]), (proc.id, r["error"])
                assert all(alerts[i].t < inj.t for i in r["early_refused"])
                n += len(r["matched"])
    assert n > 0
    out = simulate(tier, runs=2, seed=2, write=False)
    assert out["summary"]["early_alerts_refused"] == out["early_alerts"]["refused"] >= 0


def test_wrong_order_error_time_is_the_earlier_start():
    """trace.py sets inj.t of a wrong_order error to the start of the step done late; the error happens when the next
    step is started first, so a sequence ALERT between the two starts is a catch, not an early alert."""
    monkey_err = ErrorMode("swap_probe_vortex", "wrong_order", "mm_probe", "dispense_mm", severity=3)
    proc = PROCS["WL-1"]
    tr = make_trace(proc, np.random.default_rng(0), [monkey_err])
    inj = tr.injected[0]
    t_next = tr.by_id("mm_vortex").start
    assert t_next < inj.t and error_time(tr, inj) == t_next
    seq = Alert((t_next + inj.t) / 2, "ALERT", "sequence", "mm_probe", "swap", {})
    res, fa, _ = score_run(tr, [seq], np.random.default_rng(0))
    assert res[0]["caught"] and res[0]["early_refused"] == [] and fa == []
    early = Alert(t_next - 1.0, "ALERT", "sequence", "mm_probe", "too early", {})
    res, fa, _ = score_run(tr, [early], np.random.default_rng(0))
    assert not res[0]["caught"] and res[0]["early_refused"] == [0] and fa == [early]


# ---------------------------------------------------------------- (e) gate integrity
def _wl1_omit_probe_session(spurious_lead_s=60.0):
    """WL-1 with mm_probe omitted: 'next' at every boundary, and a spurious recognition of the commit step
    (dispense_mm) 60 s before the omitted step's time."""
    proc = PROCS["WL-1"]
    t_probe = 240.0
    obs = [Obs(0.0, "step_start", "thaw"), Obs(100.0, "step_start", "mm_water"), Obs(130.0, "step_start", "mm_mix"),
           Obs(160.0, "step_start", "mm_primer_f"), Obs(t_probe - 65.0, "step_start", "mm_primer_r"),
           Obs(t_probe - spurious_lead_s, "step_seen", "dispense_mm", channel="step-fp"),
           Obs(t_probe, "step_start", "mm_probe"), Obs(t_probe + 0.5, "step_start", "mm_vortex"),
           Obs(t_probe + 30.0, "step_start", "dispense_mm")]
    return proc, t_probe, obs


def test_spurious_early_gate_does_not_silence_the_true_gate():
    proc, t_probe, obs = _wl1_omit_probe_session()
    eng = Engine(proc, Policy())
    asks = []
    for o in obs:
        asks += [(a.t, a.step, a.evidence["check"]) for a in eng.observe(o) if a.level == "ASK"]
    assert eng.s["dispense_mm"].seen  # the recognition is kept as unconfirmed evidence
    assert not [a for a in asks if a[0] < t_probe]  # nothing asked before the omitted step was due
    assert (t_probe + 30.0, "mm_probe", "object") in asks  # the true gate still asks about the omission


def test_spurious_gate_scores_as_a_catch_at_the_true_gate(monkeypatch):
    monkeypatch.setattr(run_mod, "P_NOTICE", 1.0)
    proc, t_probe, obs = _wl1_omit_probe_session()
    omit = next(e for e in proc.errors if e.id == "omit_probe")
    tr = make_trace(proc, np.random.default_rng(0), [omit])
    shift = tr.by_id("mm_probe").start - t_probe  # align the scripted session with the trace
    eng = Engine(proc, Policy())
    alerts = []
    for o in obs:
        alerts += eng.observe(Obs(o.t + shift, o.kind, o.step, o.data, channel=o.channel))
    res, _, _ = score_run(tr, alerts, np.random.default_rng(0))
    assert res[0]["caught"] and not res[0]["early_refused"]


def test_recognition_alone_opens_no_gate_cue_or_timer():
    """WL-3: a recognition of the timed step (trypsin) or of a gate step (neutralise, which verifies wash) is plausible
    (within max_jump) but unconfirmed: no timer, no pre-cue, no gate ASK until the person's 'next' confirms it."""
    proc = PROCS["WL-3"]
    eng = Engine(proc, policy_for(load_params("hifi")))
    eng.observe(Obs(0.0, "step_start", "aspirate"))
    i_timer, i_gate = proc.index("trypsin"), proc.index("neutralise")
    assert i_gate <= eng.cur + eng.pol.max_jump and proc.step("neutralise").verify  # plausible, and a gate
    out = eng.observe(Obs(10.0, "step_seen", "trypsin")) + eng.observe(Obs(11.0, "step_seen", "neutralise"))
    out += eng.tick(10.0 + proc.step("trypsin").timer["warn_s"] + 1)
    assert out == [] and eng.cur == proc.index("aspirate") and eng.rec == i_gate
    assert eng.s["trypsin"].started_t is None and eng.s["neutralise"].seen
    out = eng.observe(Obs(20.0, "step_start", "trypsin"))  # the confirming signal for the timed step
    assert eng.cur == i_timer and eng.s["trypsin"].started_t == 20.0
    assert {a.level for a in out} == {"CUE"} and "trypsin" in {a.step for a in out}  # pre-cues now, no ASK
    out = eng.observe(Obs(30.0, "step_start", "neutralise"))  # and for the gate
    assert ("ASK", "wash") in [(a.level, a.step) for a in out]


def test_count_reading_confirms_the_position_and_opens_the_gate():
    """AM-4: a count reading on 'safety' (the commit step) with no voice 'next' confirms the position like an object or
    value reading: the gate opens and asks about the unverified tension_dn. A recognition of 'safety' does not."""
    proc = PROCS["AM-4"]
    eng = Engine(proc, Policy())
    eng.observe(Obs(0.0, "step_start", "neutral"))
    eng.observe(Obs(10.0, "value", "temp", {"kind": "temp_c", "value": 21}))
    eng.observe(Obs(20.0, "value", "tension_up", {"kind": "tension_lb", "value": 80}))
    assert eng.observe(Obs(30.0, "step_seen", "safety")) == [] and eng.cur == proc.index("tension_up")
    out = eng.observe(Obs(40.0, "count", "safety", {"n": 4}))
    assert eng.cur == proc.index("safety")
    assert ("ASK", "tension_dn", "value") in [(a.level, a.step, a.evidence.get("check")) for a in out]
    assert "tension_up" not in {a.step for a in out if a.level == "ASK"}  # it has a value reading


def test_detail_reading_confirms_the_position():
    """AM-1: a detail reading on 'lock' (a gate verifying both torque steps) with no voice opens the gate."""
    proc = PROCS["AM-1"]
    i = proc.index("lock")
    assert proc.step("lock").detail and proc.step("lock").verify
    eng = Engine(proc, Policy())
    eng.observe(Obs(0.0, "step_start", proc.steps[0].id))
    assert eng.observe(Obs(40.0, "step_seen", "lock")) == []
    out = eng.observe(Obs(50.0, "detail", "lock", {"ok": True}))
    assert eng.cur == i and eng.s["lock"].started_t == 50.0
    asked = {a.step for a in out if a.level == "ASK" and a.evidence.get("gate") == "lock"}
    assert asked == set(proc.step("lock").verify)
