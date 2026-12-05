"""The engine's real-timeline gate options on CaptainCook4D (backlog B-80; unscored evidence, files written: DRYRUN).

    python3 -m assistant.replay.dag_gate                  # both tiers -> $ARGLASSES_OUT/dag_gate_<tier>.json
    python3 -m assistant.replay.dag_gate --tier lofi

What it runs. assistant/engine.py GateOptions (module docstring there) on every recording of the corpus that
assistant/replay/captaincook.py loads, read-only through that module (load_corpus, procedure_for, build_procedure,
oracle_feed, design_feed, channels, rec_rng, replay, score_recording, garwood, wilson, bootstrap_rate,
participant_folds, OwnGateEngine, SEED, CORPUS_COMMIT). Modes, each on the variant D list of every recording:
  D          Engine without options (captaincook variant D: the upper bound of a DAG-aware gate on the design feed)
  D-own      captaincook.OwnGateEngine without options (the lower bound)
  L          Engine without options on captaincook variant L's list (the canonical order): a list gate without the
             true-order leak of variant D, reported as the baseline a DAG gate must not fall below (not a P16 bound)
  defer      Engine, step_ask_defer_s = the tier's value (below), list gates
  dag        Engine, gate_mode 'dag' with preds = the activity graph's inner edges (each replay step's verify list)
  end        Engine, end_gate
  dag+defer  Engine, gate_mode 'dag' and step_ask_defer_s
  all        Engine, gate_mode 'dag', step_ask_defer_s and end_gate
The observations are fed in time order with tick(o.t) before each and tick + finish at the session end. Without
options tick() and finish() emit nothing here (no replay step has a timer), so D, D-own and L are
captaincook.replay() exactly; every run checks that alert for alert. Feeds: the oracle feed, and the design feed
(seed 7, common random numbers: one generator per recording) at the design's ai.channels.step.fp_per_min, at 0 and over
the sweep FP_SWEEP.
The corpus must match assistant/replay/corpus_manifest.json (captaincook.corpus_problems) or no file is written, unless
--allow-other-commit; the JSON records corpus.manifest_verified and the code state captaincook.recorded_code_state().

Free choices and their sources (P16 item 7: none is chosen from replay output; data/engine-gates.yaml):
  - step_ask_defer_s per tier = the recogniser's completion-to-report delay the design resolves (Channels.delay_s,
    assistant/sim/perception.py step_delay()) + the design's path latency (Channels.lat_s):
    data/engine-gates.yaml#engine-gate-step-ask-defer. Recomputed from the design run on; the JSON records whether it
    matches the record.
  - preds: the published task graphs (data/engine-gates.yaml#engine-gate-dag-mode.preds_replay).
  - the session end: max(video duration, last observation) (data/engine-gates.yaml#engine-gate-end.replay_session_end).
  - max_jump, ask_min_severity, trust_sequence: the design's Policy (assistant/sim/run.py policy_for), as
    captaincook.run uses.
What it reports per tier and mode: false ASKs per hour on the 164 normal recordings (every ASK there is false), with
Garwood and participant-bootstrap intervals and the end-gate / deferred split; the P16 per-step value
max over f in {design, 0} of (A_f / S) x R, R from assistant.procedure.load_all() (P16 item 1), also per person-id
fold; Missing Step before-commit (score_recording, n 283) and Order Error recall; Missing Step tags by what can reach
them (a performed direct successor, a performed later descendant, END only, none performed), each caught by a step
gate or by the end gate, the end gate apart from before-commit; the P16 5(a) check (value within [D-own, D] and oracle
false ASKs/h within ORACLE_BAND); the fp_per_min sweep check; the before-commit trade-off against D (P16 item 8), for
Missing Step and Order Error.
Diagnostic only: missing_any_descendant_window_diagnostic scores a Missing Step ASK from the first start of any
performed descendant (not only a direct successor). It was defined after dag mode's results were seen, so it is not a
P16 metric and is never used for 5(a) or item 8 (P16 item 7).
Deferral caveat: the design feed (captaincook.design_feed) reports every recalled step at exactly step end + the
design's delay + latency x U(0.8, 1.25), with no spread in the delay, and the deferral is that same delay + the nominal
latency; so nearly every true report arrives before a held ASK is due and the replay's deferral benefit is an upper
bound. defer_delay_sensitivity holds the deferral fixed and rebuilds the design feed at every published recogniser delay
in data/perception-channels.yaml (each record's psr_delay_s; no value chosen here) to show how the benefit moves.
Nothing here is scored, and no number here may be cited as MEASURED.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
from collections import Counter
from datetime import date
from pathlib import Path

from calc.params import load_params, out_dir
from calc.sources import records

from ..engine import Engine, GateOptions
from ..procedure import load_all
from ..sim.run import policy_for
from ..sim.trace import commit_grace
from . import captaincook as cc

DEFER_REC = "engine-gates.yaml#engine-gate-step-ask-defer"
ORACLE_BAND = (2.18, 4.74)  # P16 5(a): the cycle-3 oracle-D participant bootstrap (cycles/c004/rule-review/P16.md)
FP_SWEEP = (0.1, 0.5, 1.96, 8.0)  # P16 5(b): the grid over which A must not fall as fp_per_min rises
MONO_FS = (0.1, 0.5, 1.96)  # the item's acceptance grid (cycles/c003/captaincook4d-replay.md issue 2)
BEFORE_TOL = 0.05  # P16 item 8: Missing Step before-commit may not fall by more than this
MODES = ("D", "D-own", "L", "defer", "dag", "end", "dag+defer", "all")
NEW_MODES = ("defer", "dag", "end", "dag+defer", "all")
REACH = ("direct", "descendant", "end_only", "none_performed")
SENS_MODES = ("D", "defer")  # defer_delay_sensitivity: the deferral against the engine without options
ANY_WINDOW_NOTE = ("diagnostic, not a P16 metric: window defined after viewing replay output (P16 item 7); never use it "
                   "for 5(a) or item 8")


def options(mode: str, defer: float) -> tuple[type[Engine], GateOptions]:
    if mode not in MODES:
        raise ValueError(f"mode {mode!r}: one of {MODES}")
    return {"D": (Engine, GateOptions()),
            "D-own": (cc.OwnGateEngine, GateOptions()),
            "L": (Engine, GateOptions()),
            "defer": (Engine, GateOptions(step_ask_defer_s=defer)),
            "dag": (Engine, GateOptions(gate_mode="dag")),
            "end": (Engine, GateOptions(end_gate=True)),
            "dag+defer": (Engine, GateOptions(gate_mode="dag", step_ask_defer_s=defer)),
            "all": (Engine, GateOptions(gate_mode="dag", step_ask_defer_s=defer, end_gate=True))}[mode]


def preds_of(proc) -> dict[str, list[str]]:
    """The DAG of a replay procedure: captaincook.build_procedure sets each step's verify to its inner DAG
    predecessors, so the verify lists are the graph."""
    return {s.id: list(s.verify) for s in proc.steps}


def session_end(rec, obs) -> float:
    return max([rec.duration_s] + [o.t for o in obs])


def feed(proc, obs, policy, engine_cls=Engine, opts: GateOptions | None = None, preds=None,
         t_end: float | None = None):
    """(alerts, engine): the observations in order, tick(o.t) before each, then tick and finish at t_end."""
    eng = engine_cls(proc, policy, opts=opts, preds=preds)
    out = []
    for o in obs:
        out += eng.tick(o.t)
        out += eng.observe(o)
    t_end = max([o.t for o in obs], default=0.0) if t_end is None else t_end
    out += eng.tick(t_end)
    out += eng.finish(t_end)
    return out, eng


def step_rate(procs=None) -> tuple[float, int, float]:
    """R of P16 item 1: steps / sum of mean dur_s x 3600 over assistant.procedure.load_all()."""
    procs = load_all() if procs is None else procs
    steps = [s for p in procs for s in p.steps]
    secs = sum((s.dur_s[0] + s.dur_s[1]) / 2 for s in steps)
    if not steps or secs <= 0:
        raise ValueError("no procedure step with a positive mean dur_s: R is undefined")
    return len(steps) / secs * 3600, len(steps), secs


@dataclasses.dataclass
class Case:
    """One recording, prepared once: its graph, its variant-D procedure, the node -> step id map, the DAG by step id."""
    rec: object
    g: object
    proc: object
    lproc: object  # variant L (canonical list): mode "L" only
    ids: dict
    preds: dict
    succs: dict
    desc: dict
    steps: int  # performed (timed, mapped) steps: S counts these on the normal recordings

    @property
    def hours(self) -> float:
        return self.rec.duration_s / 3600


def prepare(corpus) -> list[Case]:
    canon = {}
    out = []
    for rec in corpus.recordings:
        g = corpus.graphs[rec.activity_id]
        if rec.activity_id not in canon:  # node -> step id, from the canonical procedure (steps in g.order)
            canon[rec.activity_id] = dict(zip(g.order, (s.id for s in cc.build_procedure(g, check=False).steps)))
        ids = canon[rec.activity_id]
        proc = cc.procedure_for(g, rec, "D")
        preds = preds_of(proc)
        succs = {k: [s for s in preds if k in preds[s]] for k in preds}
        desc = {}
        for k in preds:
            seen, todo = set(), list(succs[k])
            while todo:
                s = todo.pop()
                if s not in seen:
                    seen.add(s)
                    todo += succs[s]
            desc[k] = seen
        out.append(Case(rec, g, proc, cc.procedure_for(g, rec, "L"), ids, preds, succs, desc, len(rec.timeline())))
    return out


def missing_reach(case: Case, alerts) -> list[dict]:
    """Per mapped Missing Step entry: what can reach it, caught by a step gate (any ASK or ALERT about the step other
    than an end-gate ASK, at or after the first start of a performed reaching step), before commit by the same rule as
    captaincook.error_window applied to the reaching steps, and caught by the end gate (an ASK with gate 'end').
    Also the same with the window of every performed descendant (direct or not): a transitive gate can ask at a
    descendant that starts before the first direct successor, and score_recording, whose window opens at the first
    direct successor, counts that ASK as refused (fired before the error showed)."""
    done = {case.ids[n]: e for n, e in case.rec.by_node().items()}
    out = []
    for e in case.rec.entries:
        if "Missing Step" not in e.tags or e.node is None:
            continue
        k = case.ids[e.node]
        vis = [done[s] for s in case.succs[k] if s in done]
        reach = "direct"
        if not vis:
            vis = [done[s] for s in case.desc[k] if s in done]
            reach = "descendant" if vis else ("end_only" if not case.succs[k] else "none_performed")
        gate = [a.t for a in alerts if a.level in ("ASK", "ALERT") and a.step == k and a.evidence.get("gate") != "end"]
        caught = before = False
        if vis:
            t0 = min(s.start for s in vis)
            deadline = min(s.start + commit_grace(s.end - s.start) for s in vis)
            ok = [t for t in gate if t >= t0]
            caught, before = bool(ok), bool(ok) and min(ok) <= deadline
        vis_any = [done[s] for s in case.desc[k] if s in done]
        caught_any = before_any = False
        if vis_any:
            t0 = min(s.start for s in vis_any)
            deadline = min(s.start + commit_grace(s.end - s.start) for s in vis_any)
            ok = [t for t in gate if t >= t0]
            caught_any, before_any = bool(ok), bool(ok) and min(ok) <= deadline
        end = any(a.level == "ASK" and a.step == k and a.evidence.get("gate") == "end" for a in alerts)
        out.append(dict(reach=reach, caught_gate=caught, before_gate=before, caught_end=end, any_window=bool(vis_any),
                         caught_any=caught_any, before_any=before_any))
    return out


def run_mode(cases: list[Case], mode: str, obs_of: dict, policy, defer: float, R: float,
             check_replay: bool = False) -> dict:
    """Replay every case in one mode on one feed (obs_of: recording id -> observations) and aggregate."""
    engine_cls, opts = options(mode, defer)
    agg = Counter()
    units, per_rec, steps_of, pid_of = [], {}, {}, {}
    tags = {t: Counter() for t in cc.SCORED_TAGS}
    reach = {r: Counter() for r in REACH}
    anyw = Counter()
    mismatches = 0
    for c in cases:
        obs = obs_of[c.rec.id]
        proc = c.lproc if mode == "L" else c.proc
        alerts, eng = feed(proc, obs, policy, engine_cls, opts, c.preds if opts.gate_mode == "dag" else None,
                           session_end(c.rec, obs))
        if check_replay and alerts != cc.replay(proc, obs, policy, engine_cls):
            mismatches += 1
        res = cc.score_recording(c.rec, c.g, alerts)
        for k, v in eng.deferral.items():
            agg[f"deferral_{k}"] += v
        asks = [a for a in alerts if a.level == "ASK"]
        if not c.rec.is_error:
            agg["normal_n"] += 1
            agg["normal_h"] += c.hours
            agg["S"] += c.steps
            agg["asks"] += res["asks"]
            agg["alerts"] += res["alerts"]
            agg["end_asks"] += sum(a.evidence.get("gate") == "end" for a in asks)
            agg["deferred_asks"] += sum("deferred_s" in a.evidence for a in asks)
            agg["end_flush_asks"] += sum(bool(a.evidence.get("end_flush")) for a in asks)
            agg["transitive_asks"] += sum("via" in a.evidence for a in asks)
            units.append((res["asks"], c.hours, c.rec.person_id))
            per_rec[c.rec.id] = res["asks"]
            steps_of[c.rec.id] = c.steps
            pid_of[c.rec.id] = c.rec.person_id
        for tag, items in res["tags"].items():
            t = tags[tag]
            for it in items:
                t[it["state"]] += 1
                if it["state"] == "scored":
                    t["caught"] += it["caught"]
                    t["before"] += it["before"]
                    t["refused"] += it["refused"]
        for m in missing_reach(c, alerts):
            r = reach[m["reach"]]
            r["n"] += 1
            r["caught_gate"] += m["caught_gate"]
            r["before_gate"] += m["before_gate"]
            r["caught_end"] += m["caught_end"]
            r["caught_end_only"] += m["caught_end"] and not m["caught_gate"]
            anyw["n"] += m["any_window"]
            anyw["caught_gate"] += m["caught_any"]
            anyw["before_gate"] += m["before_any"]
    h = agg["normal_h"]
    out = dict(mode=mode, opts=dataclasses.asdict(opts), engine=engine_cls.__name__,
               normal_n=agg["normal_n"], normal_h=h, S=agg["S"], asks=agg["asks"], alerts=agg["alerts"],
               asks_per_h=agg["asks"] / h, asks_ci_garwood=list(cc.garwood(agg["asks"], h)),
               asks_ci_participant=list(cc.bootstrap_rate(units, by="participant")),
               per_step_value=agg["asks"] / agg["S"] * R,
               split=dict(end_gate=agg["end_asks"], deferred=agg["deferred_asks"],
                          deferred_flushed_at_end=agg["end_flush_asks"], via_transitive=agg["transitive_asks"]),
               deferral={k[9:]: v for k, v in agg.items() if k.startswith("deferral_")},
               per_rec=per_rec, steps_of=steps_of, pid_of=pid_of)
    for tag, t in tags.items():
        n = t["scored"] + t["no_gate"] + t["legal"]
        out[tag] = dict(n=n, scored=t["scored"], no_gate=t["no_gate"], legal=t["legal"], unmapped=t["unmapped"],
                        caught=t["caught"], before=t["before"], refused=t["refused"],
                        recall=t["caught"] / n if n else math.nan, before_frac=t["before"] / n if n else math.nan,
                        before_ci=list(cc.wilson(t["before"], n)))
    out["missing_reach"] = {r: dict(reach[r]) for r in REACH}
    n_ms = sum(reach[r]["n"] for r in REACH)
    out["missing_any_descendant_window_diagnostic"] = dict(
        anyw, before_frac_of_all=anyw["before_gate"] / n_ms if n_ms else math.nan,
        caught_frac_of_all=anyw["caught_gate"] / n_ms if n_ms else math.nan, n_all=n_ms, note=ANY_WINDOW_NOTE)
    if check_replay:
        out["captaincook_replay_mismatches"] = mismatches
    return out


def fold_values(run: dict, folds: tuple[set, set], R: float) -> dict:
    res = {}
    for name, ids in zip(("odd", "even"), folds):
        a = sum(run["per_rec"][i] for i in ids if i in run["per_rec"])
        s = sum(run["steps_of"][i] for i in ids if i in run["steps_of"])
        res[name] = dict(recordings=len(ids), A=a, S=s, value=a / s * R if s else math.nan)
    return res


def _fk(f: float) -> str:
    return f"{f:g}"


def record_defer(tier: str):
    spec = (records().get(DEFER_REC, {}).get("specs") or {}).get(f"{tier}_defer_s")
    return spec.get("v") if isinstance(spec, dict) else None


def record_defer_others(tier: str) -> dict:
    """Other values of the rule kept in the record for this tier ({tier}_defer_s_<code state>), e.g. the cycle-4 base."""
    specs = records().get(DEFER_REC, {}).get("specs") or {}
    return {k: v.get("v") for k, v in specs.items()
            if k.startswith(f"{tier}_defer_s_") and isinstance(v, dict) and isinstance(v.get("v"), (int, float))}


def published_delays() -> dict:
    """Every published completion-to-report delay in data/perception-channels.yaml (records with psr_delay_s)."""
    out = {}
    for k, r in records().items():
        sp = (r.get("specs") or {}).get("psr_delay_s") if k.startswith("perception-channels.yaml#") else None
        if isinstance(sp, dict) and isinstance(sp.get("v"), (int, float)) and not isinstance(sp.get("v"), bool):
            out[k] = float(sp["v"])
    return dict(sorted(out.items(), key=lambda kv: (kv[1], kv[0])))


def evaluate(corpus, tier: str, seed: int = cc.SEED, params=None, procs=None) -> dict:
    params = params if params is not None else load_params(tier)
    policy = policy_for(params)
    ch = cc.channels(tier, params)
    defer = ch.delay_s + ch.lat_s
    rec_v = record_defer(tier)
    rec_others = record_defer_others(tier)
    R, R_steps, R_secs = step_rate(procs)
    cases = prepare(corpus)
    folds = tuple({r.id for r in fold} for fold in cc.participant_folds(corpus))
    f_design = float(ch.fp_per_min)
    f_value = [f_design] + ([0.0] if f_design != 0 else [])
    f_all = sorted(set(f_value) | set(FP_SWEEP))
    feeds = {"oracle": {c.rec.id: cc.oracle_feed(c.rec) for c in cases}}
    for f in f_all:
        chf = dataclasses.replace(ch, fp_per_min=f)
        feeds[_fk(f)] = {c.rec.id: cc.design_feed(c.rec, chf, cc.rec_rng(seed, c.rec)) for c in cases}
    runs = {}
    for mode in MODES:
        for fk, obs_of in feeds.items():
            check = mode in ("D", "D-own", "L") and fk in ("oracle", _fk(f_design))
            runs[(mode, fk)] = run_mode(cases, mode, obs_of, policy, defer, R, check_replay=check)
    bad = {f"{m} {fk}": r["captaincook_replay_mismatches"] for (m, fk), r in runs.items()
           if r.get("captaincook_replay_mismatches")}
    if bad:
        raise RuntimeError(f"options off, but the alerts differ from captaincook.replay: {bad}")
    # list-order invariance of the DAG gate: the same alerts (t, level, type, step, check, gate) on the canonical list
    inv = {}
    for mode in ("dag", "all"):
        engine_cls, opts = options(mode, defer)
        diff = 0
        for fk in ("oracle", _fk(f_design)):
            for c in cases:
                obs = feeds[fk][c.rec.id]
                lproc = c.lproc
                a1, _ = feed(c.proc, obs, policy, engine_cls, opts, c.preds, session_end(c.rec, obs))
                a2, _ = feed(lproc, obs, policy, engine_cls, opts, preds_of(lproc), session_end(c.rec, obs))
                sig = sorted((a.t, a.level, a.type, a.step, a.evidence.get("check"), a.evidence.get("gate"))
                             for a in a1)
                diff += sig != sorted((a.t, a.level, a.type, a.step, a.evidence.get("check"), a.evidence.get("gate"))
                                      for a in a2)
        inv[mode] = dict(recordings_differing=diff, invariant=diff == 0)

    def value(mode):
        vals = {fk: runs[(mode, fk)]["per_step_value"] for fk in map(_fk, f_value)}
        b = max(vals, key=vals.get)
        r = runs[(mode, b)]
        # participant bootstrap of (A / S) x R at the binding f (bootstrap_rate's rate is sum(k) / sum(h), h = S / R)
        ci = cc.bootstrap_rate([(r["per_rec"][i], r["steps_of"][i] / R, r["pid_of"][i]) for i in r["per_rec"]],
                               by="participant")
        return dict(value=vals[b], binding_f=b, by_f=vals, interval_95_participant_at_binding_f=list(ci),
                    folds=fold_values(r, folds, R))

    values = {m: value(m) for m in MODES}
    lo, hi = values["D-own"]["value"], values["D"]["value"]
    p16 = {}
    for m in NEW_MODES:
        v = values[m]["value"]
        o = runs[(m, "oracle")]["asks_per_h"]
        fails = []
        if not lo - 1e-9 <= v <= hi + 1e-9:
            fails.append(f"value {v:.2f} outside [D-own {lo:.2f}, D {hi:.2f}]")
        if not ORACLE_BAND[0] <= o <= ORACLE_BAND[1]:
            fails.append(f"oracle false ASKs/h {o:.2f} outside [{ORACLE_BAND[0]}, {ORACLE_BAND[1]}]")
        p16[m] = dict(value=v, window=[lo, hi], in_window=lo - 1e-9 <= v <= hi + 1e-9, oracle_asks_per_h=o,
                      oracle_in_band=ORACLE_BAND[0] <= o <= ORACLE_BAND[1], fails=fails)
    sweep = {}
    for m in MODES:
        a = {_fk(f): runs[(m, _fk(f))]["asks"] for f in f_all}
        mono = [a[_fk(f)] for f in MONO_FS]
        sweep[m] = dict(asks=a, asks_per_h={k: runs[(m, k)]["asks_per_h"] for k in a},
                        missing_before_frac={k: runs[(m, k)]["Missing Step"]["before_frac"] for k in a},
                        non_decreasing_over=[_fk(f) for f in MONO_FS],
                        non_decreasing=all(x <= y for x, y in zip(mono, mono[1:])),
                        non_decreasing_with_8=all(x <= y for x, y in zip(
                            [a[_fk(f)] for f in FP_SWEEP], [a[_fk(f)] for f in FP_SWEEP][1:])))
    fd = _fk(f_design)
    base_before = runs[("D", fd)]["Missing Step"]["before_frac"]
    base_oe = runs[("D", fd)]["Order Error"]["before_frac"]
    tradeoff = {m: dict(missing_before_frac=runs[(m, fd)]["Missing Step"]["before_frac"],
                        delta_vs_D=runs[(m, fd)]["Missing Step"]["before_frac"] - base_before,
                        within_tol=runs[(m, fd)]["Missing Step"]["before_frac"] >= base_before - BEFORE_TOL - 1e-12,
                        order_error_before_frac=runs[(m, fd)]["Order Error"]["before_frac"],
                        order_error_delta_vs_D=runs[(m, fd)]["Order Error"]["before_frac"] - base_oe,
                        asks_per_h=runs[(m, fd)]["asks_per_h"])
                for m in MODES}
    # the deferral held fixed, the design feed's report delay set to every published recogniser delay (caveat above)
    sens = {}
    for rid, dly in published_delays().items():
        chd = dataclasses.replace(ch, delay_s=dly)
        row = dict(feed_delay_s=dly, deferral_s=defer)
        by_mf = {m: {} for m in SENS_MODES}
        for f in f_value:
            obs_of = {c.rec.id: cc.design_feed(c.rec, dataclasses.replace(chd, fp_per_min=f), cc.rec_rng(seed, c.rec))
                      for c in cases}
            for m in SENS_MODES:
                r = run_mode(cases, m, obs_of, policy, defer, R)
                by_mf[m][_fk(f)] = dict(value=r["per_step_value"], asks_per_h=r["asks_per_h"],
                                        missing_before_frac=r["Missing Step"]["before_frac"])
        for m in SENS_MODES:
            by_f = by_mf[m]
            b = max(by_f, key=lambda k: by_f[k]["value"])
            row[m] = dict(value=by_f[b]["value"], binding_f=b, design_asks_per_h=by_f[_fk(f_design)]["asks_per_h"],
                          design_missing_before_frac=by_f[_fk(f_design)]["missing_before_frac"])
        sens[f"data/{rid}.psr_delay_s"] = row
    slim = {}
    for (m, fk), r in runs.items():
        slim.setdefault(m, {})["oracle" if fk == "oracle" else f"design f={fk}"] = {
            k: v for k, v in r.items() if k not in ("per_rec", "steps_of", "pid_of")}
    return dict(
        tier=tier, unscored=True, seed=seed,
        design=dict(params=f"designs/{tier}/params.yaml", p_voice_next=ch.p_next, recall=ch.recall,
                    fp_per_min=f_design, delay_s=ch.delay_s, delay_src=ch.src.get("delay"), lat_s=ch.lat_s,
                    path=ch.src.get("path"), policy=dataclasses.asdict(policy)),
        step_ask_defer_s=dict(value=defer, rule=f"data/{DEFER_REC}.rule", record=f"data/{DEFER_REC}.{tier}_defer_s",
                              record_value=rec_v,
                              matches_record=rec_v is not None and abs(rec_v - defer) < 5e-6,
                              other_record_values=rec_others,
                              matches_other_records=sorted(k for k, v in rec_others.items() if abs(v - defer) < 5e-6)),
        R=R, R_steps=R_steps, R_seconds=R_secs, S=runs[("D", fd)]["S"], normal_recordings=runs[("D", fd)]["normal_n"],
        normal_hours=runs[("D", fd)]["normal_h"], fp_value_runs=[_fk(f) for f in f_value], fp_sweep=list(FP_SWEEP),
        values=values, p16_5a=p16, fp_sweep_check=sweep, before_commit_tradeoff=tradeoff,
        list_order_invariance=inv, runs=slim,
        defer_delay_sensitivity=dict(
            note=("defer value is an upper bound: the design feed's report delay has no spread and equals the "
                  "deferral's delay term; here the deferral is held at the tier's value and the feed's delay is set to "
                  "each published recogniser delay (data/perception-channels.yaml psr_delay_s), none chosen here"),
            rows=sens),
        checks=dict(D_D_own_and_L_equal_captaincook_replay=True, oracle_band=list(ORACLE_BAND), before_tol=BEFORE_TOL),
    )


def write(res: dict, out: Path | None = None) -> Path:
    out = Path(out) if out is not None else out_dir()
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"dag_gate_{res['tier']}.json"
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text("DRYRUN\n" + json.dumps(res, indent=1) + "\n")
    tmp.replace(target)
    return target


def summary(res: dict) -> str:
    t = res["tier"]
    v = res["values"]
    lines = [f"{t}: step_ask_defer_s {res['step_ask_defer_s']['value']:.3f} s "
             f"(record {res['step_ask_defer_s']['record_value']}, match {res['step_ask_defer_s']['matches_record']}); "
             f"S {res['S']}, R {res['R']:.4f}/h; P16 window [D-own {v['D-own']['value']:.2f}, D {v['D']['value']:.2f}]"]
    fd = f"design f={res['design']['fp_per_min']:g}"
    for m in MODES:
        r, o = res["runs"][m][fd], res["runs"][m]["oracle"]
        ms = r["Missing Step"]
        aw = r["missing_any_descendant_window_diagnostic"]
        lines.append(f"  {m:9s} value {v[m]['value']:6.2f} (f {v[m]['binding_f']}; odd {v[m]['folds']['odd']['value']:.2f}"
                     f" / even {v[m]['folds']['even']['value']:.2f}); design {r['asks_per_h']:6.2f}/h "
                     f"(end {r['split']['end_gate']}, deferred {r['split']['deferred']}); oracle {o['asks_per_h']:.2f}/h; "
                     f"Missing before {ms['before_frac']:.3f} recall {ms['recall']:.3f} "
                     f"(oracle {o['Missing Step']['before_frac']:.3f}; any-descendant diagnostic "
                     f"{aw['before_frac_of_all']:.3f}); Order Error before {r['Order Error']['before_frac']:.3f}; "
                     f"fp sweep {res['fp_sweep_check'][m]['asks']} non-decreasing "
                     f"{res['fp_sweep_check'][m]['non_decreasing']}")
    for m, p in res["p16_5a"].items():
        lines.append(f"  P16 5(a) {m}: {'pass' if not p['fails'] else '; '.join(p['fails'])}")
    for m, tr in res["before_commit_tradeoff"].items():
        if not tr["within_tol"]:
            lines.append(f"  P16 item 8 {m}: Missing Step before-commit {tr['missing_before_frac']:.3f} "
                         f"({tr['delta_vs_D']:+.3f} vs D, tolerance {BEFORE_TOL})")
    lines.append(f"  {res['defer_delay_sensitivity']['note']}:")
    for rid, row in res["defer_delay_sensitivity"]["rows"].items():
        lines.append(f"    feed delay {row['feed_delay_s']:.1f} s ({rid}): D value {row['D']['value']:.2f} "
                     f"({row['D']['design_asks_per_h']:.2f}/h), defer value {row['defer']['value']:.2f} "
                     f"({row['defer']['design_asks_per_h']:.2f}/h)")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tier", choices=cc.TIERS + ("all",), default="all")
    ap.add_argument("--seed", type=int, default=cc.SEED)
    ap.add_argument("--cache", type=Path, default=None, help="corpus directory (default: captaincook.cache_dir())")
    ap.add_argument("--out", type=Path, default=None, help="output directory (default: $ARGLASSES_OUT, else eval/)")
    ap.add_argument("--code-state", default=None,
                    help="a note appended to the code state (inside git the commit and dirty flag are always recorded)")
    ap.add_argument("--allow-other-commit", action="store_true",
                    help="run even if the corpus differs from corpus_manifest.json (the file records the problems)")
    a = ap.parse_args(argv)
    corpus = cc.load_corpus(a.cache)
    problems = cc.corpus_problems(corpus)  # HEAD and every parsed file against corpus_manifest.json
    if problems and not a.allow_other_commit:
        raise SystemExit("; ".join(problems) + "; no file written (pass --allow-other-commit to override)")
    code_state = cc.recorded_code_state(a.code_state)
    for tier in (cc.TIERS if a.tier == "all" else (a.tier,)):
        res = evaluate(corpus, tier, a.seed)
        res.update(generated=date.today().isoformat(), code_state=code_state,
                   corpus=dict(url=cc.CORPUS_URL, commit=corpus.commit, pinned=cc.CORPUS_COMMIT,
                               manifest_verified=not problems, manifest_problems=problems))
        path = write(res, a.out)
        print(summary(res))
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
