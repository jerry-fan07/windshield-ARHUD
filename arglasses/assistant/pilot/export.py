"""Simulated pilot sessions, to check the B-47 scorer against the simulator (DRYRUN: never a measurement).

    python3 -m assistant.pilot.export --tier lofi --runs 100 --seed 7 --out DIR
    python3 -m assistant.pilot.export --tier both --runs 100 --seed 7 --out DIR --compare   # + simulate() + score

The export runs assistant/sim/run.py simulate()'s own loop: the same injection draws, run_once (make_trace, Perception,
Engine) and score_run, all imported from the simulator, in the same order on one generator, so with the same tier,
runs, seed and step tagging it reproduces simulate()'s runs exactly. Per run it writes:
  <session>.jsonl          header (source "simulator", DRYRUN true), the Obs the engine observed, its alerts, and one
                           truth line per injected error (full precision), via perception/jsonl.py write_session;
  <session>.sidecar.json   first line DRYRUN; one arm-A participant per run index, every injection an E seed,
                           converted; the trace's step boundaries and duration; and, for every ASK score_run matched,
                           `found` from score_run's own notice draw (draw < p_notice), so the scorer's credit is the
                           simulator's realised one, not an expectation.
and once study.json (first line DRYRUN): p_prev = model.yaml cue_prevention (there is no arm B), and which pre-cue rule
(with or without the step-start lower bound) reproduces score_run's p_prevented on every injection.

run_once is called with an explicit step tagging when it takes one (the cycle-4 P4b switch adds step_tag, seed, run and
bg_per_min; HEAD has oracle only). To write the Obs the engine saw, Engine is wrapped while run_once runs (a subclass
that logs each observe() call; restored afterwards); in oracle mode a replay of those Obs through a fresh Engine must
give the same alerts. Every injection's caught / before as the scorer computes them must equal score_run's: an
ExportError otherwise.
"""
from __future__ import annotations

import argparse
import inspect
import json
import sys
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from calc.params import ROOT, load_params, load_requirements

from ..engine import Engine
from ..perception.jsonl import write_session
from ..procedure import load_all
from ..sim import run as R
from ..sim.perception import Perception
from ..sim.run import CUE_LEAD_FRAC, CUE_PREVENTION, INJECT_P, P_NOTICE, PREVENTABLE, run_once, score_run
from ..sim.trace import make_trace
from .score import BOOT_RESAMPLES, Options, cued, error_time, match, outcome, score, write_summary


class ExportError(Exception):
    """The export no longer reproduces the simulator (a changed draw pattern or matching rule)."""


class _RecRng:
    """Passes every call to the generator and records what random() returned: score_run's notice draws."""

    def __init__(self, rng):
        self._rng = rng
        self.draws = []

    def random(self, *a, **k):
        x = self._rng.random(*a, **k)
        self.draws.append(x)
        return x

    def __getattr__(self, name):
        return getattr(self._rng, name)


@contextmanager
def _recording():
    """Log the Obs every Engine built by run_once observes (run.Engine; live_run.Engine for step_tag 'live')."""
    log = []
    mods = [R]
    try:
        from ..sim import live_run
        mods.append(live_run)
    except Exception:  # pragma: no cover - live_run is optional for oracle mode
        pass
    saved = {}
    for m in mods:
        base = getattr(m, "Engine", None)
        if base is None:
            continue

        class Rec(base):
            def observe(self, o):
                log.append(o)
                return super().observe(o)

        saved[m] = base
        m.Engine = Rec
    try:
        yield log
    finally:
        for m, b in saved.items():
            m.Engine = b


def _run_kwargs(step_tag, seed, ri, bg_per_min) -> dict:
    """run_once's keyword arguments exactly as simulate() passes them, for the arguments this run_once takes."""
    ps = inspect.signature(run_once).parameters
    kw = {}
    if "step_tag" in ps:
        kw["step_tag"] = step_tag
    elif step_tag != "oracle":
        raise ExportError(f"step_tag {step_tag!r}: this run_once has oracle tagging only")
    for k, v in (("seed", seed), ("run", ri), ("bg_per_min", bg_per_min)):
        if k in ps:
            kw[k] = v
    return kw


def default_step_tag() -> str:
    """The simulator's scored tagging: run.STEP_TAG after the P4b switch, oracle before it."""
    return getattr(R, "STEP_TAG", "oracle")


def _notices(tr, draws) -> list[dict]:
    """score_run draws one notice per check of each injected step, in injection order ({c: rng.random() for c in
    checks}); rebuild those dicts from the recorded draws."""
    out, pos = [], 0
    for inj in tr.injected:
        checks = tr.proc.step(inj.err.step).checks()
        out.append(dict(zip(checks, draws[pos:pos + len(checks)])))
        pos += len(checks)
    if pos != len(draws):
        raise ExportError(f"score_run drew {len(draws)} numbers for {pos} checks: its notice draws changed")
    return out


def _replay(proc, params, obs, duration) -> list:
    """run_once's loop over recorded Obs through a fresh Engine (no tagging)."""
    eng = Engine(proc, R.policy_for(params))
    alerts, oi, t = [], 0, 0.0
    while t <= duration + 30:
        while oi < len(obs) and obs[oi].t <= t:
            alerts += eng.observe(obs[oi])
            oi += 1
        alerts += eng.tick(t)
        t += 0.5
    return alerts


def _key(a):
    return (a.t, a.level, a.type, a.step, a.message)


def export(tier: str, runs: int, seed: int, out, step_tag: str | None = None, bg_per_min=None, params=None,
           verify_replay: bool = True) -> dict:
    """Write runs simulated sessions per procedure into `out` (a new or empty directory outside measurements/).
    Returns the study block (also written as study.json)."""
    out = Path(out)
    if out.resolve().is_relative_to((ROOT / "measurements").resolve()):
        raise ExportError(f"{out}: a simulated export is never written under measurements/")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.glob("*.jsonl")):
        raise ExportError(f"{out}: already holds sessions; export into an empty directory")
    if not (R.make_trace is make_trace and R.Perception is Perception):
        raise ExportError("assistant.sim.run no longer uses sim.trace.make_trace and sim.perception.Perception")
    step_tag = step_tag or default_step_tag()
    params = params if params is not None else load_params(tier)
    ref = load_requirements()["reference"]
    rng = np.random.default_rng(seed)
    procs = load_all()
    agree = dict(lower=True, no_lower=True)
    replay_bad = 0
    sessions = 0
    per_mode = defaultdict(lambda: [0, 0, 0, 0.0, 0])  # n, caught, before, protected, severity
    hours = fa = asks = 0.0
    with _recording() as log:
        for proc in procs:
            for ri in range(runs):
                inject, used_steps = [], set()  # simulate()'s injection draws, in its order
                for e in proc.errors:
                    if e.step not in used_steps and rng.random() < INJECT_P:
                        inject.append(e)
                        used_steps.add(e.step)
                log.clear()
                tr, alerts = run_once(proc, params, ref, rng, inject, **_run_kwargs(step_tag, seed, ri, bg_per_min))
                obs = list(log)
                rec = _RecRng(rng)
                res, f, a = score_run(tr, alerts, rec)
                hours += tr.duration / 3600
                fa += len(f)
                asks += len(a)
                notices = _notices(tr, rec.draws)
                steps = {s.id: (s.start, s.end) for s in tr.steps}
                found = {}
                for r, nd in zip(res, notices):
                    for ai in r["matched"]:
                        if alerts[ai].level == "ASK":
                            found[ai] = found.get(ai, False) or bool(nd[alerts[ai].evidence["check"]] < P_NOTICE)
                ann = {ai: dict(found=v) for ai, v in found.items()}
                truth = [dict(error=i.err.id, type=i.err.type, step=i.err.step, t=float(i.t),
                              deadline=float(i.deadline)) for i in tr.injected]
                for inj, r, tl in zip(tr.injected, res, truth):
                    t = dict(tl, error_type=tl["type"])
                    idx, _ = match(t, alerts, error_time(t, steps, proc))
                    (hard, hard_b, _, _), _ = outcome(idx, alerts, ann, "E", inj.deadline)
                    if (hard, hard_b) != (bool(r["caught"]), bool(r["before"])) or sorted(idx) != sorted(r["matched"]):
                        raise ExportError(f"{proc.id} run {ri} {inj.err.id}: scorer matching differs from score_run")
                    for k, lb in (("lower", True), ("no_lower", False)):
                        u = inj.err.type in PREVENTABLE and cued(alerts, inj.err.step, steps, CUE_LEAD_FRAC, lb)
                        agree[k] = agree[k] and abs((CUE_PREVENTION if u else 0.0) - r["p_prevented"]) < 1e-12
                    m = per_mode[(proc.id, inj.err.id)]
                    m[0] += 1
                    m[1] += r["caught"]
                    m[2] += r["before"]
                    m[3] += r["protected"]
                    m[4] = inj.err.severity
                if verify_replay and step_tag == "oracle":
                    replay_bad += [_key(x) for x in _replay(proc, params, obs, tr.duration)] != [_key(x) for x in alerts]
                sid = f"{proc.id}-{tier}-s{seed}-r{ri:04d}"
                header = dict(procedure=proc.id, design=tier, source="simulator", DRYRUN=True, seed=seed, run=ri,
                              step_tag=step_tag, duration_s=float(tr.duration),
                              note="assistant.pilot.export: simulated session for the B-47 scorer check; "
                                   "not a measurement")
                write_session(out / f"{sid}.jsonl", header, obs, alerts, truth)
                side = dict(DRYRUN=True, session=sid, participant=f"SIM-R{ri:04d}", arm="A", site="simulator",
                            work_s=float(tr.duration), sync_offset_s=0.0, truth_capture_ok=True,
                            steps={k: [v[0], v[1]] for k, v in steps.items()},
                            seeds=[dict(seed_id=i.err.id, error=i.err.id, delivery="E", staged_ok=True,
                                        converted=True) for i in tr.injected],
                            alerts={str(k): v for k, v in sorted(ann.items())},
                            sim=[dict(error=r["error"], caught=bool(r["caught"]), before=bool(r["before"]),
                                      p_prevented=float(r["p_prevented"])) for r in res])
                (out / f"{sid}.sidecar.json").write_text("DRYRUN\n" + json.dumps(side) + "\n")
                sessions += 1
    if replay_bad:
        raise ExportError(f"{replay_bad} sessions: the recorded Obs do not replay to the run's alerts")
    w = sum(m[4] for m in per_mode.values())
    lower = True if agree["lower"] else (False if agree["no_lower"] else None)
    study = dict(
        DRYRUN=True, source="assistant.pilot.export", tier=tier, seed=seed, runs=runs, step_tag=step_tag,
        bg_per_min=bg_per_min, sessions=sessions,
        p_prev=dict(v=CUE_PREVENTION, src="assistant/sim/model.yaml cue_prevention (simulated export: no arm B)"),
        p_notice=dict(v=P_NOTICE, src="assistant/sim/model.yaml p_notice (unused: every simulated seed is E)"),
        cue_lead_frac=dict(v=CUE_LEAD_FRAC, src="assistant/sim/model.yaml cue_lead_frac"),
        cue_lower_bound=True if lower is None else lower, cue_rule_matches_sim=lower is not None,
        export_reference=dict(
            note="simulate()'s summary formulas over the exported runs (the scorer must match these)",
            recall=sum(m[4] * m[1] / m[0] for m in per_mode.values()) / w,
            caught_before_commit=sum(m[4] * m[2] / m[0] for m in per_mode.values()) / w,
            protected=sum(m[4] * m[3] / m[0] for m in per_mode.values()) / w,
            fa_per_hour=fa / hours, asks_per_hour=asks / hours, hours=hours))
    (out / "study.json").write_text("DRYRUN\n" + json.dumps(study, indent=1) + "\n")
    return study


COMPARE = (("R-AI-4", "recall"), ("R-AI-5", "caught_before_commit"), ("R-AI-6", "fa_per_hour"),
           ("R-AI-7", "asks_per_hour"), ("R-AI-8", "protected"))
ACCEPT = ("recall", "caught_before_commit", "fa_per_hour", "asks_per_hour")  # the item's acceptance metrics
TOL = 0.01


def compare(tier: str, runs: int, seed: int, out, step_tag: str | None = None, boot: int = BOOT_RESAMPLES,
            summary_out=None) -> dict:
    """Export, run simulate() on the same runs (write=False), score the export with simulate()'s output as the 7.2
    fill, and compare. Returns {metric: (scorer, simulator, diff)} plus ok (the four acceptance metrics within 0.01)."""
    out = Path(out)
    step_tag = step_tag or default_step_tag()
    study = export(tier, runs, seed, out, step_tag)
    kw = {"step_tag": step_tag} if "step_tag" in inspect.signature(R.simulate).parameters else {}
    sim = R.simulate(tier, runs, seed, write=False, **kw)
    (out / "sim_reference.json").write_text("DRYRUN\n" + json.dumps(sim, indent=1) + "\n")
    s = score(out, Options(tier=tier, sim=out / "sim_reference.json", boot=boot))
    if summary_out:
        write_summary(s, summary_out)
    sm = sim["summary"]
    rows = {}
    for rid, k in COMPARE:
        mine = s["rows"][rid]["estimate"]
        rows[k] = dict(scorer=mine, simulator=sm[k], diff=None if mine is None else mine - sm[k])
    clean = s["rows"]["R-AI-6"].get("clean_steps", {}).get("estimate")
    rows["fa_per_hour_clean_steps"] = dict(scorer=clean, simulator=sm.get("fa_per_hour_clean_steps"),
                                           diff=None if clean is None else clean - sm.get("fa_per_hour_clean_steps"))
    ok = all(rows[k]["diff"] is not None and abs(rows[k]["diff"]) <= TOL for k in ACCEPT)
    return dict(tier=tier, runs=runs, seed=seed, step_tag=step_tag, sessions=study["sessions"],
                cue_rule_matches_sim=study["cue_rule_matches_sim"], metrics=rows, ok=ok, summary=s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="lofi")
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", required=True, help="new or empty directory (a subdirectory per tier with --tier both)")
    ap.add_argument("--step-tag", help=f"default: the simulator's scored tagging ({default_step_tag()} here)")
    ap.add_argument("--compare", action="store_true", help="also run simulate() and the scorer, and compare")
    ap.add_argument("--boot", type=int, default=BOOT_RESAMPLES,
                    help=f"bootstrap resamples for --compare's scoring (default {BOOT_RESAMPLES}, protocol 7.1)")
    a = ap.parse_args(argv)
    bad = False
    for tier in (["lofi", "hifi"] if a.tier == "both" else [a.tier]):
        d = Path(a.out) / tier if a.tier == "both" else Path(a.out)
        try:
            if a.compare:
                c = compare(tier, a.runs, a.seed, d, a.step_tag, a.boot, summary_out=d / "summary.json")
                print(f"{tier}: {c['sessions']} sessions, step_tag {c['step_tag']}, pre-cue rule reproduced: "
                      f"{c['cue_rule_matches_sim']}")
                for k, v in c["metrics"].items():
                    flag = "" if k not in ACCEPT else ("  ok" if v["diff"] is not None and abs(v["diff"]) <= TOL
                                                       else "  OVER 0.01")
                    print(f"  {k:26s} scorer {v['scorer']!s:>10}  simulator {v['simulator']!s:>8}  "
                          f"diff {v['diff'] if v['diff'] is None else round(v['diff'], 4)}{flag}")
                bad |= not c["ok"]
            else:
                st = export(tier, a.runs, a.seed, d, a.step_tag)
                print(f"{tier}: wrote {st['sessions']} DRYRUN sessions to {d}")
        except ExportError as e:
            sys.exit(f"pilot export: {e}")
    if bad:
        sys.exit("pilot export: the scorer differs from the simulator by more than 0.01")


if __name__ == "__main__":
    main()
