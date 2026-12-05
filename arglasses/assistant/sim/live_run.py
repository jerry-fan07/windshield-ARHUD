"""Live (untagged) mode of the simulator, reported next to oracle mode (rule P4b, cycles/c003/rule-review/P4.md;
critique #2 and #8). Scored since the cycle-4 P4b 6 switch: assistant/sim/run.py's run_once delegates step_tag "live"
(its default, run.STEP_TAG) to run_once_mode here, so sim_<tier>.json is live mode. This module's own report,
sim_<tier>_live.json, is the full comparison (sweeps, sensitivities, losses by type); it is not read by the scorer.

    python3 -m assistant.sim.live_run --tier lofi --runs 300 --seed 7           # both modes and the sweeps
    python3 -m assistant.sim.live_run --tier both --runs 100 --mode live --no-sweeps
    python3 -m assistant.sim.live_run --report                                  # Markdown from sim_<tier>_live.json

Writes out_dir()/sim_<tier>_live.json (eval/, or $ARGLASSES_OUT for a private run) with:
  modes.oracle / modes.live   the same blocks as sim_<tier>.json (summary: recall, caught_before_commit, protected,
                              fa_per_hour, asks_per_hour, ask_precision_at_base_rates, ...; by_type; per_procedure;
                              asks; per_channel; sensitivity), live with an `attribution` block (attributor decisions);
  bg_sweep                    live mode at bg_read_per_min 0 / 0.5 / 2 reads/min in every setting (rule P4b 4), with
                              a monotonicity check (P4b 5);
  false_accept_sweep          live mode with 0 / 10 / 30 voice false accepts per hour (critique #8; reported, unscored);
  matcher_sensitivity         live mode with each of the four matchers (assistant/live/match.py);
  hold_sensitivity            live mode with each attributor hold (none / skip / strict / never, attribute.py
                              docstring, Hold) at each bg sweep point, with the monotonicity check per hold;
  lost_by_type                per injected error, oracle vs live on common random numbers: caught / before commit
                              lost and gained, by error type;
  bg_include_current          live mode with the current step's own label in the background pool (unscored);
  precue_check (every mode)   run.score_run's pre-cue prevention credit recomputed apart: with its lower bound (only
                              CUEs from the step's start to the lead time, the rule since the switch; must equal the
                              summary) and without it (the pre-switch rule), with the injections credited only by CUEs
                              before the step started (diagnostic);
  hooks_for_cycle4            the cycle-3 list of what the switch needed, each marked landed or open.

Modes. oracle: Perception(...).observe(tr) goes to the engine as run.run_once does it (a test checks the per-run
alert lists are equal). live: the same Obs list goes through assistant/sim/untagged.py (no step, real strings,
background reads, optional false 'next') and assistant/live/attribute.py (the module the glasses run) before the
engine; recognitions (step_seen) go to the engine directly. Neither mode draws from the oracle generator beyond what
run.run_once draws, so with the same seed both modes see the same traces, injections and notice draws.

run.py is used by import (make_trace via run, Perception, Engine, policy_for, _tag, score_run, _Instrument, _split, the
constants). simulate_mode() below repeats run.simulate's loop and summary maths line for line around run_once_mode()
(it adds precue_check, the attribution counts and the injection pairs); tests check that oracle mode reproduces
run.simulate's summary with step_tag "oracle", and run.simulate's write path (modes_block) checks that the scored
mode's brief here equals its headline. Constants: assistant/sim/model.yaml bg_read_per_min (per setting, ASSUMED; P4b
3, moved there at the switch and read only there: data/live-attribution.yaml#live-bg-read-rate is no longer read),
data/live-attribution.yaml (the sweeps; max_jump; hold; the voice false-accept rate, whose default 0 per hour is in
the scored path, see modes_block); k_confirm is the design's
ai.policy.k_confirm; max_jump the engine policy's (Policy default 3, which neither design sets); the label matcher
is the design's ai.policy.label_matcher (both declare exact; matcher_for), else the data record's matcher_default.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

import numpy as np
import yaml

from calc.params import ROOT, load_params, load_requirements, out_dir

from ..engine import Engine
from ..live.attribute import DEFAULT_DUE, DEFAULT_HOLD, HOLDS, Attributor, Read
from ..live.match import MATCHERS
from ..procedure import SETTINGS, load_all
from . import run as R
from .perception import Perception, step_delay, tool_ranges
from .untagged import SENTINELS, convert

DATA = ROOT / "data" / "live-attribution.yaml"
MODEL_SRC = yaml.safe_load((ROOT / "assistant" / "sim" / "model.yaml").read_text())  # read-only ({k: {v, src}})
HOLD = DEFAULT_HOLD
# Voice false 'next' accepts per hour in the scored live mode (run.run_once passes none, so this default applies):
# 0, ASSUMED (data/live-attribution.yaml#live-attribution-sweeps.voice_false_accept_per_hour_default; critique #8,
# B-51). Not a model.yaml constant: the P4 judge left its placement to finding #8 (cycles/c003/rule-review/P4.md,
# "Rejected"), because the rate depends on the design's microphone and recogniser. sim_<tier>.json names it
# (modes_block). The value is unchanged by the switch; it entered the headline with it.
SCORED_FALSE_ACCEPT_PER_HOUR = 0.0
MODES = ("oracle", "live")
SUMMARY_KEYS = ("recall", "caught_before_commit", "protected", "fa_per_hour", "asks_per_hour",
                "ask_precision_at_base_rates")
HOOKS_FOR_CYCLE4 = [  # the cycle-3 list of what the P4b 6 switch needed; status as of the cycle-4 switch item
    "LANDED (cycle 4): the 4-file switch patch of cycles/c003/live-step-attribution.md, section 'Cycle-4 switch "
    "patch' (run.py, perception.py, model.yaml, reads.py).",
    "LANDED (cycle 4): assistant/sim/reads.py SIM_READS declares ('ai.policy.label_matcher', LIT('exact'), None), the "
    "design's label matcher that matcher_for() reads.",
    "LANDED (cycle 4): run.run_once(proc, params, ref, rng, inject, step_tag=STEP_TAG, *, seed=None, run=None, "
    "bg_per_min=None) delegates 'live' to run_once_mode; the side streams are seeded from (seed, procedure, run), and "
    "a caller that passes only rng gets seed = crc32 of the generator's state (read without drawing).",
    "LANDED (cycle 4): run.simulate names the run index, passes step_tag through and writes out['step_tag'].",
    "LANDED (cycle 4): sim_<tier>.json carries both modes and the bg sweep 0 / 0.5 / 2 with its monotonicity check "
    "(modes_block, P4b 4 and 5).",
    "LANDED (cycle 4): bg_read_per_min is an ASSUMED {v: {lab_bench, bsc, hangar, ramp}, src} entry of "
    "assistant/sim/model.yaml (P4b 3); perception.BG_READ_PER_MIN exposes it and constants() reads it only there.",
    "KEPT: perception.py keeps its sentinels ('NEIGHBOUR ITEM', 'MISREAD'); untagged.convert replaces them with real "
    "strings from the trace on its own generator, so observe() and the oracle draws are unchanged.",
    "KEPT: assistant/modality.py knows the physical channels only; live reads keep them (background reads 'text', "
    "false accepts 'voice').",
    "LANDED (cycle 4): run.score_run counts a pre-cue only if s.start <= a.t <= lead (the lower bound), logged under "
    "Rule 3; precue_check recomputes the credit with and without the bound.",
    "OPEN (build/lofi owner): the LoFi runtime builds Obs(step=engine.cur + 1) from voice 'next' itself "
    "(build/lofi/runtime/lofi_cue_inputs.py); with live attribution on it must send Read('next') to the attributor "
    "(assistant/live/source.py AttributedSource), or the glasses run two position trackers.",
    "OPEN (cycle 5): a per-design attributor hold (ai.policy.attrib_hold) from hold_sensitivity; the code default "
    "'skip' stays until then.",
]


# ---------------------------------------------------------------------------------------------- constants
def constants() -> dict:
    """The live-mode constants, each with its src. bg_read_per_min comes only from assistant/sim/model.yaml (key
    bg_read_per_min, v a {setting: rate} map; perception.MODEL), where the cycle-4 P4b 6 switch put it: "Live mode
    cannot be scored while the constant sits anywhere else" (P4b 3). The rest come from data/live-attribution.yaml.
    data/live-attribution.yaml#live-bg-read-rate is not read, so retiring that record breaks nothing."""
    recs = {r["id"]: r for r in yaml.safe_load(DATA.read_text())}
    sw = recs["live-attribution-sweeps"]["specs"]
    pol = recs["live-attributor-policy"]["specs"]
    if "bg_read_per_min" not in MODEL_SRC:
        raise KeyError("assistant/sim/model.yaml has no bg_read_per_min: live mode reads its background rate only "
                       "there (rule P4b 3, cycles/c003/rule-review/P4.md)")
    m = MODEL_SRC["bg_read_per_min"]
    bg = {s: dict(v=float(m["v"][s]), src=m["src"], where="assistant/sim/model.yaml") for s in SETTINGS}
    return dict(
        bg_read_per_min=bg,
        bg_sweep=[float(x) for x in sw["bg_read_sweep_per_min"]["v"]],
        bg_sweep_src=sw["bg_read_sweep_per_min"]["src"],
        false_accept_sweep=[float(x) for x in sw["voice_false_accept_sweep_per_hour"]["v"]],
        false_accept_sweep_src=sw["voice_false_accept_sweep_per_hour"]["src"],
        false_accept_per_hour=float(sw["voice_false_accept_per_hour_default"]["v"]),
        false_accept_per_hour_src=sw["voice_false_accept_per_hour_default"]["src"],
        max_jump=int(pol["max_jump"]["v"]), max_jump_src=pol["max_jump"]["src"],
        matcher=str(pol["matcher_default"]["v"]), matcher_src=pol["matcher_default"]["src"],
        hold=str(pol["hold_default"]["v"]), hold_src=pol["hold_default"]["src"],
        data="data/live-attribution.yaml")


def bg_default() -> dict:
    return {s: c["v"] for s, c in constants()["bg_read_per_min"].items()}


def matcher_for(params) -> tuple[str, str]:
    """(matcher, src): the design's ai.policy.label_matcher when it declares one of MATCHERS (both designs declare
    exact), else data/live-attribution.yaml#live-attributor-policy.matcher_default (= match.DEFAULT_MATCHER)."""
    raw = getattr(params, "raw", None) or {}
    m = ((raw.get("ai") or {}).get("policy") or {}).get("label_matcher")
    v = m.get("v") if isinstance(m, dict) else m
    if v in MATCHERS:
        return str(v), f"designs/{getattr(params, 'tier', '?')}/params.yaml ai.policy.label_matcher"
    c = constants()
    return c["matcher"], "data/live-attribution.yaml#live-attributor-policy.matcher_default"


# ---------------------------------------------------------------------------------------------- one run
def run_once_mode(proc, params, ref, rng, inject, mode: str = "oracle", *, seed: int = 0, run: int = 0,
                  bg_per_min=0.0, false_accept_per_hour: float = SCORED_FALSE_ACCEPT_PER_HOUR, matcher: str | None = None,
                  max_jump: int | None = None, hold: str = HOLD, due: str = DEFAULT_DUE, bg_include_current=False,
                  info: dict | None = None):
    """run.run_once in either mode (module docstring). Returns (trace, alerts). matcher None: the design's
    (matcher_for). `info`, if given, receives the attributor's decision counts and the sentinel counts of the oracle
    Obs and of the Reads (live mode)."""
    if mode not in MODES:
        raise ValueError(f"mode {mode!r}: one of {MODES}")
    tr = R.make_trace(proc, rng, inject)
    perc = Perception(params, ref, proc, rng)
    obs = perc.observe(tr)
    pol = R.policy_for(params)
    eng = Engine(proc, pol)
    att = None
    if mode == "oracle":
        items = obs
    else:
        reads, direct = convert(obs, tr, proc, perc, seed=seed, run=run, bg_per_min=bg_per_min,
                                false_accept_per_hour=false_accept_per_hour, k=perc.k,
                                bg_include_current=bg_include_current)
        att = Attributor(proc, matcher if matcher is not None else matcher_for(params)[0], k_confirm=perc.k,
                         max_jump=max_jump if max_jump is not None else pol.max_jump, hold=hold, due=due)
        items = sorted(reads + direct, key=lambda x: x.t)  # stable: ties keep reads before recognitions
        if info is not None:
            info.setdefault("sentinels_in_obs", 0)
            info.setdefault("sentinels_in_reads", 0)
            info["sentinels_in_obs"] += sum(o.kind == "object" and o.data.get("label") in SENTINELS for o in obs)
            info["sentinels_in_reads"] += sum(any(s in str(v) for s in SENTINELS for v in r.payload.values())
                                              for r in reads)
    alerts = []
    oi = 0
    t = 0.0
    end = tr.duration + 30
    while t <= end:
        while oi < len(items) and items[oi].t <= t:
            x = items[oi]
            if isinstance(x, Read):
                for o in att.feed(x):
                    alerts += R._tag(eng.observe(o), o.channel)
            else:
                alerts += R._tag(eng.observe(x), x.channel)
            oi += 1
        alerts += R._tag(eng.tick(t), "timer")
        t += 0.5
    if info is not None and att is not None:
        info.setdefault("attribution", Counter()).update(att.stats)
    return tr, alerts


# ---------------------------------------------------------------------------------------------- Monte Carlo
def simulate_mode(tier: str, runs: int, seed: int, mode: str = "oracle", *, bg_per_min=None,
                  false_accept_per_hour: float = SCORED_FALSE_ACCEPT_PER_HOUR, matcher: str | None = None, max_jump: int | None = None,
                  hold: str = HOLD, due: str = DEFAULT_DUE, bg_include_current=False, params=None,
                  pairs: list | None = None) -> dict:
    """run.simulate's loop and summary around run_once_mode (run.py has no hook; module docstring). Writes nothing.
    bg_per_min: {setting: reads/min} or one number; None = bg_default() (model.yaml bg_read_per_min). `pairs`, if
    given, receives one (procedure, run, error, type, caught, before) per injection in order, for the oracle/live
    comparison."""
    params = params if params is not None else load_params(tier)
    matcher = matcher if matcher is not None else matcher_for(params)[0]
    bg = bg_default() if bg_per_min is None else bg_per_min
    ref = load_requirements()["reference"]
    rng = np.random.default_rng(seed)
    procs = load_all()
    ins = R._Instrument(R.SPEAK_MIN_SEVERITY)
    per_mode = defaultdict(lambda: dict(n=0, caught=0, before=0, prevented=0.0, protected=0.0, lat=[],
                                        prevented_lb=0.0, protected_lb=0.0, prevented_nolb=0.0, protected_nolb=0.0))
    per_proc = {}
    tot_hours = tot_fa = tot_asks = 0.0
    tot_alerts = 0
    fa_types = defaultdict(int)
    early = dict(refused=0, by_level=defaultdict(int), by_type=defaultdict(int), injections_only_early=0)
    info: dict = {}
    precue: dict = {}
    for proc in procs:
        hours = fa = asks = 0.0
        for ri in range(runs):
            inject, used_steps = [], set()
            for e in proc.errors:
                if e.step not in used_steps and rng.random() < R.INJECT_P:
                    inject.append(e)
                    used_steps.add(e.step)
            tr, alerts = run_once_mode(proc, params, ref, rng, inject, mode, seed=seed, run=ri, bg_per_min=bg,
                                       false_accept_per_hour=false_accept_per_hour, matcher=matcher,
                                       max_jump=max_jump, hold=hold, due=due, bg_include_current=bg_include_current,
                                       info=info)
            res, f, a = R.score_run(tr, alerts, rng)
            precue_check(tr, alerts, res, precue)
            ins.add(proc, tr, alerts, res)
            tot_alerts += sum(x.level == "ALERT" for x in alerts)
            hours += tr.duration / 3600
            fa += len(f)
            asks += len(a)
            for x in f:
                fa_types[f"{proc.id}:{x.type}:{x.step}"] += 1
            for r in res:
                if pairs is not None:
                    pairs.append((proc.id, ri, r["error"], r["type"], bool(r["caught"]), bool(r["before"])))
                if r["early_refused"]:
                    early["refused"] += len(r["early_refused"])
                    for ai in r["early_refused"]:
                        early["by_level"][alerts[ai].level] += 1
                    early["by_type"][r["type"]] += len(r["early_refused"])
                    early["injections_only_early"] += not r["matched"]
                m = per_mode[(proc.id, r["error"])]
                m["n"] += 1
                m["caught"] += r["caught"]
                m["before"] += r["before"]
                m["prevented"] += r["p_prevented"]
                m["protected"] += r["protected"]
                m["prevented_lb"] += r["p_prevented_lb"]
                m["protected_lb"] += r["p_prevented_lb"] + (1 - r["p_prevented_lb"]) * float(r["before"])
                m["prevented_nolb"] += r["p_prevented_nolb"]
                m["protected_nolb"] += r["p_prevented_nolb"] + (1 - r["p_prevented_nolb"]) * float(r["before"])
                m["type"], m["severity"] = r["type"], r["severity"]
                if r["latency"] is not None:
                    m["lat"].append(r["latency"])
        per_proc[proc.id] = dict(title=proc.title, hours=round(hours, 2), fa_per_hour=round(fa / hours, 2),
                                 asks_per_hour=round(asks / hours, 2))
        tot_hours += hours
        tot_fa += fa
        tot_asks += asks
    modes = []
    wsum = rsum = bsum = psum = qsum = plb = qlb = pno = qno = 0.0
    for (pid, eid), m in sorted(per_mode.items()):
        rec, bef = m["caught"] / m["n"], m["before"] / m["n"]
        prev, prot = m["prevented"] / m["n"], m["protected"] / m["n"]
        w = m["severity"]
        wsum += w
        rsum += w * rec
        bsum += w * bef
        psum += w * prev
        qsum += w * prot
        plb += w * m["prevented_lb"] / m["n"]
        qlb += w * m["protected_lb"] / m["n"]
        pno += w * m["prevented_nolb"] / m["n"]
        qno += w * m["protected_nolb"] / m["n"]
        modes.append(dict(proc=pid, error=eid, type=m["type"], severity=w, n=m["n"], recall=round(rec, 3),
                          before_commit=round(bef, 3), prevented=round(prev, 3), protected=round(prot, 3),
                          median_latency_s=round(float(np.median(m["lat"])), 2) if m["lat"] else None))
        per_proc[pid].setdefault("modes", []).append(modes[-1])
    by_type = defaultdict(lambda: [0.0, 0.0, 0.0])
    for m in modes:
        bt = by_type[m["type"]]
        bt[0] += m["severity"]
        bt[1] += m["severity"] * m["recall"]
        bt[2] += m["severity"] * m["before_commit"]
    summary = dict(runs=runs, procedures=len(procs), hours=round(tot_hours, 1),
                   recall=round(rsum / wsum, 3) if wsum else None,
                   caught_before_commit=round(bsum / wsum, 3) if wsum else None,
                   prevented=round(psum / wsum, 3) if wsum else None,
                   protected=round(qsum / wsum, 3) if wsum else None,
                   fa_per_hour=round(tot_fa / tot_hours, 2), asks_per_hour=round(tot_asks / tot_hours, 2))
    per_channel, asks_prec, mod, clean_tier = ins.report(per_mode, runs, tot_hours)
    split = R._split(tot_fa / tot_hours, {k: ins.fa_tier.get(k, 0) / tot_hours for k in ("speech", "glance")})
    clean = R._split(sum(clean_tier.values()), clean_tier)
    summary.update(alerts=tot_alerts, early_alerts_refused=early["refused"],
                   spoken_fa_per_hour=split["speech"], glance_fa_per_hour=split["glance"],
                   ask_precision_at_base_rates=asks_prec["precision_at_base_rates"],
                   fa_per_hour_clean_steps=round(sum(clean_tier.values()), 2),
                   spoken_fa_per_hour_clean_steps=clean["speech"], glance_fa_per_hour_clean_steps=clean["glance"])
    delay_s, delay_src = step_delay(params)
    out = dict(tier=tier, seed=seed, mode=mode, summary=summary, step_delay_s=delay_s, step_delay_src=delay_src,
               tool_ranges=tool_ranges(params),
               early_alerts=dict(refused=early["refused"], by_level=dict(sorted(early["by_level"].items())),
                                 by_error_type=dict(sorted(early["by_type"].items())),
                                 injections_with_only_early_alerts=early["injections_only_early"]),
               by_type={k: dict(recall=round(v[1] / v[0], 3), before_commit=round(v[2] / v[0], 3))
                        for k, v in sorted(by_type.items())},
               per_procedure=per_proc,
               top_false_alarms=sorted(({"where": k, "per_hour": round(v / tot_hours, 3)} for k, v in fa_types.items()),
                                       key=lambda x: -x["per_hour"])[:10],
               per_channel=per_channel, asks=asks_prec, modality=mod,
               sensitivity=ins.sensitivity(asks_prec["precision_at_base_rates"], per_channel),
               precue_check=dict(
                   note="run.score_run credits pre-cue prevention only for a CUE from the step's start to the lead "
                        "time (the lower bound, since the cycle-4 switch). precue_check recomputes that credit apart "
                        "(*_with_lower_bound, which must equal prevented and protected) and the pre-switch credit with "
                        "no lower bound (*_without_lower_bound); cued_only_before_step_start counts the injections "
                        "the old rule credited only for CUEs fired before the step started. Diagnostic.",
                   injections_cued=precue.get("cued", 0),
                   injections_cued_without_lower_bound=precue.get("cued_nolb", 0),
                   cued_only_before_step_start=precue.get("only_early", 0),
                   prevented=summary["prevented"], protected=summary["protected"],
                   prevented_with_lower_bound=round(plb / wsum, 3) if wsum else None,
                   protected_with_lower_bound=round(qlb / wsum, 3) if wsum else None,
                   prevented_without_lower_bound=round(pno / wsum, 3) if wsum else None,
                   protected_without_lower_bound=round(qno / wsum, 3) if wsum else None))
    if mode == "live":
        out.update(matcher=matcher, hold=hold, due=due, bg_include_current=bool(bg_include_current),
                   bg_read_per_min=bg, false_accept_per_hour=false_accept_per_hour,
                   attribution=dict(sorted(info.get("attribution", Counter()).items())),
                   sentinels=dict(in_oracle_obs=info.get("sentinels_in_obs", 0),
                                  in_reads=info.get("sentinels_in_reads", 0)))
    return out


def precue_check(tr, alerts, res, acc: dict):
    """Adds to each score_run result, computed here apart from score_run: `p_prevented_lb`, the pre-cue prevention
    credit counting only CUEs from the step's start to the lead time (score_run's rule since the switch, so it must
    equal p_prevented), and `p_prevented_nolb`, the pre-switch credit with no lower bound. Counts in `acc` the
    injections credited under each rule (cued, cued_nolb) and those the old rule credited only for CUEs fired before the
    step started (only_early). Reads run.py's constants; no random numbers."""
    errs = {x.id: x for x in tr.proc.errors}
    for r in res:
        e = errs[r["error"]]
        s = tr.by_id(e.step)
        lead = s.start + R.CUE_LEAD_FRAC * max(s.end - s.start, 0.5)
        ts = [a.t for a in alerts if a.level == "CUE" and a.type == "info" and a.step == e.step and a.t <= lead]
        late = any(t >= s.start for t in ts)
        prev = e.type in R.PREVENTABLE
        r["p_prevented_lb"] = R.CUE_PREVENTION if (late and prev) else 0.0
        r["p_prevented_nolb"] = R.CUE_PREVENTION if (ts and prev) else 0.0
        acc["cued"] = acc.get("cued", 0) + (r["p_prevented_lb"] > 0)
        if r["p_prevented_nolb"] > 0:
            acc["cued_nolb"] = acc.get("cued_nolb", 0) + 1
            acc["only_early"] = acc.get("only_early", 0) + (not late)


def brief(out: dict) -> dict:
    """A sweep point: the summary, by_type and per-procedure FA/h and asks/h (no per-mode detail)."""
    return dict(summary=out["summary"], by_type=out["by_type"],
                per_procedure={k: dict(fa_per_hour=v["fa_per_hour"], asks_per_hour=v["asks_per_hour"])
                               for k, v in out["per_procedure"].items()},
                ask_precision_at_base_rates=out["asks"]["precision_at_base_rates"],
                precue_check=out.get("precue_check"), attribution=out.get("attribution"))


def compare_pairs(oracle: list, live: list) -> dict:
    """Per error type: injections, caught and before commit in each mode, and how many each mode lost or gained."""
    assert [p[:4] for p in oracle] == [p[:4] for p in live], "modes disagree on the injections (common random numbers)"
    out = defaultdict(Counter)
    for (pid, ri, eid, typ, c0, b0), (_, _, _, _, c1, b1) in zip(oracle, live):
        d = out[typ]
        d["n"] += 1
        d["oracle_caught"] += c0
        d["live_caught"] += c1
        d["lost"] += c0 and not c1
        d["gained"] += c1 and not c0
        d["oracle_before"] += b0
        d["live_before"] += b1
        d["lost_before"] += b0 and not b1
        d["gained_before"] += b1 and not b0
    return {k: dict(v) for k, v in sorted(out.items())}


def monotone(points: dict) -> dict:
    """P4b 5 on a sweep: R-AI-4/5/8 never rise and FA/h never falls as the rate rises."""
    xs = sorted(points, key=float)
    rows = [points[x]["summary"] for x in xs]
    res = {}
    keys = (("recall", -1), ("caught_before_commit", -1), ("protected", -1), ("fa_per_hour", 1))
    for k, sign in keys:
        vals = [r[k] for r in rows]
        res[k] = dict(values=vals, ok=all(sign * (b - a) >= 0 for a, b in zip(vals, vals[1:])))
    res["ok"] = all(res[k]["ok"] for k, _ in keys)
    # information, not asserted: the pre-cue prevention credit, which rises with noise (precue_check, HOOKS_FOR_CYCLE4)
    res["prevented_info"] = [r.get("prevented") for r in rows]
    return res


def live_report(tier: str, runs: int, seed: int, modes=MODES, sweeps: bool = True, matchers: bool = True,
                holds: bool = True, write: bool = True) -> dict:
    c = constants()
    bg = {s: v["v"] for s, v in c["bg_read_per_min"].items()}
    params = load_params(tier)
    matcher, matcher_src = matcher_for(params)
    k = int(Perception(params, load_requirements()["reference"], load_all()[0], None).k)
    out = dict(tier=tier, seed=seed, runs=runs, scored=False, scored_step_tag=R.STEP_TAG,
               note="this report is not read by the scorer: the scored sim is sim_<tier>.json, step_tag "
                    f"{R.STEP_TAG!r} since the cycle-4 P4b 6 switch (cycles/c003/rule-review/P4.md), whose summary "
                    "equals modes.live.summary here at the same seed, runs and bg_read_per_min",
               matcher=matcher, matcher_src=matcher_src, hold=HOLD, due=DEFAULT_DUE, k_confirm=k,
               k_confirm_src="design ai.policy.k_confirm", max_jump=R.policy_for(params).max_jump, constants=c,
               modes={}, hooks_for_cycle4=HOOKS_FOR_CYCLE4)
    pairs = {}
    for m in modes:
        pairs[m] = []
        out["modes"][m] = simulate_mode(tier, runs, seed, m, bg_per_min=bg, params=params, pairs=pairs[m],
                                        false_accept_per_hour=c["false_accept_per_hour"])
    if set(modes) >= set(MODES):
        out["lost_by_type"] = compare_pairs(pairs["oracle"], pairs["live"])
    if "live" in modes and sweeps:
        live = out["modes"]["live"]
        pts = {}
        for x in c["bg_sweep"]:
            same = all(abs(v - x) < 1e-12 for v in bg.values()) and c["false_accept_per_hour"] == 0
            o = live if same else simulate_mode(tier, runs, seed, "live", bg_per_min=x, params=params)
            pts[f"{x:g}"] = brief(o)
        out["bg_sweep"] = dict(points=pts, unit="background label reads per minute, every setting",
                               false_accept_per_hour=0.0, src=c["bg_sweep_src"], monotone=monotone(pts))
        pts = {}
        for x in c["false_accept_sweep"]:
            o = live if x == c["false_accept_per_hour"] else simulate_mode(
                tier, runs, seed, "live", bg_per_min=bg, false_accept_per_hour=x, params=params)
            pts[f"{x:g}"] = brief(o)
        out["false_accept_sweep"] = dict(points=pts, unit="voice false 'next' per hour", bg_read_per_min=bg,
                                         scored=False, src=c["false_accept_sweep_src"], monotone=monotone(pts))
        if matchers:
            out["matcher_sensitivity"] = {
                mt: brief(live if mt == matcher else simulate_mode(tier, runs, seed, "live", bg_per_min=bg,
                                                                    matcher=mt, params=params))
                for mt in MATCHERS}
        inc = simulate_mode(tier, runs, seed, "live", bg_per_min=bg, bg_include_current=True, params=params)
        out["bg_include_current"] = dict(
            brief(inc), scored=False,
            note="background pool includes the current step's own label (assistant/sim/untagged.py docstring); the "
                 "headline excludes it (rule P4b 2's wording), so its wrong_object recall is an upper bound")
        if holds:
            hs = {}
            for h in HOLDS:
                pts = {x: o for x, o in out["bg_sweep"]["points"].items()} if h == HOLD else {
                    f"{x:g}": brief(simulate_mode(tier, runs, seed, "live", bg_per_min=x, hold=h, params=params))
                    for x in c["bg_sweep"]}
                hs[h] = dict(points=pts, monotone=monotone(pts))
            out["hold_sensitivity"] = dict(holds=hs, unit="background label reads per minute, every setting",
                                           default=HOLD, src=c["hold_src"])
    if write:
        (out_dir() / f"sim_{tier}_live.json").write_text(json.dumps(out, indent=1, default=_json) + "\n")
    return out


def modes_block(tier: str, runs: int, seed: int, scored_mode: str, params=None, bg_per_min=None,
                scored: dict | None = None) -> dict:
    """For run.simulate's written sim_<tier>.json (P4b 4): step_tag, both modes' briefs (modes.oracle, modes.live) and
    the live bg sweep 0 / 0.5 / 2 with its monotonicity check (P4b 5), all at the same seed and runs (common random
    numbers). bg_per_min: live mode's rate (None = model.yaml); a sweep point equal to it everywhere is reused as the
    live brief. `scored`, if given, is run.simulate's own output for `scored_mode`: its summary must equal that mode's
    brief here, or the block is not written (RuntimeError)."""
    params = params if params is not None else load_params(tier)
    bg = bg_default() if bg_per_min is None else bg_per_min
    flat = {s: float(bg) for s in SETTINGS} if isinstance(bg, (int, float)) else {s: float(bg[s]) for s in SETTINGS}
    pts, live = {}, None
    for x in constants()["bg_sweep"]:
        o = simulate_mode(tier, runs, seed, "live", bg_per_min=x, params=params)
        pts[f"{x:g}"] = brief(o)
        if all(abs(v - x) < 1e-12 for v in flat.values()):
            live = pts[f"{x:g}"]
    if live is None:
        live = brief(simulate_mode(tier, runs, seed, "live", bg_per_min=bg, params=params))
    modes = dict(oracle=brief(simulate_mode(tier, runs, seed, "oracle", params=params)), live=live)
    if scored is not None and scored["summary"] != modes[scored_mode]["summary"]:
        raise RuntimeError(f"{tier}: run.simulate's {scored_mode} summary differs from live_run's {scored_mode} brief "
                           "at the same seed and runs (common random numbers broken)")
    c = constants()
    fa = dict(v=SCORED_FALSE_ACCEPT_PER_HOUR, src=c["false_accept_per_hour_src"], scored=scored_mode == "live",
              where="assistant/sim/live_run.py SCORED_FALSE_ACCEPT_PER_HOUR (run.run_once passes none); the data "
                    "record data/live-attribution.yaml#live-attribution-sweeps.voice_false_accept_per_hour_default "
                    f"holds {c['false_accept_per_hour']:g}",
              note="voice false 'next' accepts per hour in live mode; not in sim_model_grade (not a model.yaml "
                   "constant). Cycle 3, bg 0.5, 300 runs, seed 7: at 10/h LoFi R-AI-4 0.667 -> 0.579, HiFi 0.759 -> "
                   "0.514 (cycles/c003/live-step-attribution.md, Sweeps); live_run's false_accept_sweep reports it")
    return dict(step_tag=scored_mode, modes=modes,
                bg_sweep=dict(points=pts, unit="background label reads per minute, every setting",
                              bg_read_per_min=flat, monotone=monotone(pts)),
                false_accept_per_hour=fa)


def _json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (set, tuple)):
        return list(x)
    raise TypeError(type(x))


# ---------------------------------------------------------------------------------------------- report
def _row(cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def markdown(rep: dict) -> str:
    t = rep["tier"]
    bg = rep["constants"]["bg_read_per_min"]["lab_bench"]["v"]
    L = [f"### {t}: oracle vs live ({rep['runs']} runs, seed {rep['seed']}, matcher {rep['matcher']}, "
         f"hold {rep.get('hold', HOLD)}, due {rep.get('due', DEFAULT_DUE)}, k_confirm {rep['k_confirm']}, "
         f"max_jump {rep['max_jump']}, bg {bg:g}/min)",
         "", _row(["mode", "R-AI-4 recall", "R-AI-5 before commit", "R-AI-6 FA/h", "R-AI-7 asks/h", "R-AI-8 protected",
                   "ASK precision at base rates", "prevented", "R-AI-8 with cue lower bound"]), _row(["---"] * 9)]
    for m, o in rep["modes"].items():
        s, pc = o["summary"], o.get("precue_check") or {}
        L.append(_row([m, s["recall"], s["caught_before_commit"], s["fa_per_hour"], s["asks_per_hour"], s["protected"],
                       s["ask_precision_at_base_rates"], s.get("prevented"), pc.get("protected_with_lower_bound")]))
    if len(rep["modes"]) == 2:
        L += ["", _row(["procedure", "asks/h oracle", "asks/h live", "FA/h oracle", "FA/h live"]), _row(["---"] * 5)]
        po, pl = rep["modes"]["oracle"]["per_procedure"], rep["modes"]["live"]["per_procedure"]
        for k in po:
            L.append(_row([k, po[k]["asks_per_hour"], pl[k]["asks_per_hour"], po[k]["fa_per_hour"],
                           pl[k]["fa_per_hour"]]))
    if "lost_by_type" in rep:
        L += ["", _row(["error type", "n", "caught oracle", "caught live", "lost", "gained", "before oracle",
                        "before live", "lost before", "gained before"]), _row(["---"] * 10)]
        for k, d in rep["lost_by_type"].items():
            L.append(_row([k, d.get("n", 0), d.get("oracle_caught", 0), d.get("live_caught", 0), d.get("lost", 0),
                           d.get("gained", 0), d.get("oracle_before", 0), d.get("live_before", 0),
                           d.get("lost_before", 0), d.get("gained_before", 0)]))
    sweeps = [("bg_read_per_min sweep (P4b 4)", "bg_sweep"),
              ("voice false-accept sweep (critique #8, unscored)", "false_accept_sweep"),
              ("matcher sensitivity", "matcher_sensitivity")]
    if rep.get("bg_include_current"):
        sweeps.append(("background pool with the current step's own label (unscored)", "bg_include_current"))
    for name, key in sweeps:
        sw = rep.get(key)
        if not sw:
            continue
        pts = sw.get("points", sw) if "summary" not in sw else {"include_current": sw}
        L += ["", f"{name}" + (f": monotone {sw['monotone']['ok']}" if "monotone" in sw else ""), "",
              _row(["point", "recall", "before commit", "protected", "prevented", "FA/h", "asks/h", "ASK precision",
                    "wrong_object recall"]),
              _row(["---"] * 9)]
        for x, o in pts.items():
            s = o["summary"]
            L.append(_row([x, s["recall"], s["caught_before_commit"], s["protected"], s.get("prevented"),
                           s["fa_per_hour"], s["asks_per_hour"], s["ask_precision_at_base_rates"],
                           (o.get("by_type") or {}).get("wrong_object", {}).get("recall")]))
    hs = rep.get("hold_sensitivity")
    if hs:
        L += ["", f"attributor hold x bg_read_per_min (default {hs['default']})", "",
              _row(["hold", "bg/min", "recall", "before commit", "protected", "prevented", "FA/h", "asks/h",
                    "monotone"]),
              _row(["---"] * 9)]
        for h, d in hs["holds"].items():
            for x, o in d["points"].items():
                s = o["summary"]
                L.append(_row([h, x, s["recall"], s["caught_before_commit"], s["protected"], s.get("prevented"),
                               s["fa_per_hour"], s["asks_per_hour"], d["monotone"]["ok"]]))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="both")
    ap.add_argument("--runs", type=int, default=300)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--mode", choices=["oracle", "live", "both"], default="both")
    ap.add_argument("--no-sweeps", action="store_true")
    ap.add_argument("--no-matchers", action="store_true")
    ap.add_argument("--no-holds", action="store_true")
    ap.add_argument("--report", action="store_true", help="print Markdown from existing sim_<tier>_live.json")
    a = ap.parse_args(argv)
    tiers = ["lofi", "hifi"] if a.tier == "both" else [a.tier]
    for t in tiers:
        if not (ROOT / "designs" / t / "params.yaml").exists():
            continue
        if a.report:
            print(markdown(json.loads((out_dir() / f"sim_{t}_live.json").read_text())))
            continue
        modes = MODES if a.mode == "both" else (a.mode,)
        rep = live_report(t, a.runs, a.seed, modes, sweeps=not a.no_sweeps, matchers=not a.no_matchers,
                          holds=not a.no_holds)
        print(markdown(rep))


if __name__ == "__main__":
    main()
