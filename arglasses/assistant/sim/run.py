"""Monte Carlo: run every procedure many times on a design, inject errors, score the engine's alerts.

    python3 -m assistant.sim.run                 # both tiers, writes eval/sim_<tier>.json
    python3 -m assistant.sim.run --tier lofi --runs 400 --seed 7 -v

Matching: an injected error is caught by the earliest ALERT (or a timing CUE) of a compatible type about the same
step, or by an ASK about that step if the person then notices (P_NOTICE). It is caught before commit if that
happens by the error's deadline. Every ALERT that matches no injected error is a false alarm.
Recall and caught-before-commit are severity-weighted over error modes so each mode counts equally per run of its
procedure regardless of how often the injector picked it.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict

import numpy as np

from calc.params import ROOT, load_params, load_requirements, out_dir

from ..engine import Engine, Policy
from ..procedure import load_all
from .perception import MODEL, Perception, _v
from .trace import make_trace

P_NOTICE = MODEL["p_notice"]  # see model.yaml
CUE_PREVENTION = MODEL["cue_prevention"]
CUE_LEAD_FRAC = MODEL["cue_lead_frac"]
PREVENTABLE = {"wrong_object", "wrong_value", "omission", "count", "detail"}
INJECT_P = MODEL["inject_p"]
COMPAT = {
    "omission": {"sequence", "unverified"},
    "wrong_order": {"sequence", "unverified"},
    "wrong_object": {"wrong_object", "unverified"},
    "wrong_value": {"wrong_value", "unverified"},
    "timing": {"timing"},
    "aseptic": {"aseptic"},
    "wrong_well": {"wrong_well", "unverified"},
    "count": {"count", "unverified"},
    "detail": {"detail", "unverified"},
}


def policy_for(params) -> Policy:
    pol = params.raw.get("ai", {}).get("policy", {}) or {}
    kw = {k: _v(v) for k, v in pol.items() if k in Policy.__dataclass_fields__}
    return Policy(**kw)


def run_once(proc, params, ref, rng, inject):
    tr = make_trace(proc, rng, inject)
    obs = Perception(params, ref, proc, rng).observe(tr)
    eng = Engine(proc, policy_for(params))
    alerts = []
    oi = 0
    t = 0.0
    end = tr.duration + 30
    while t <= end:
        while oi < len(obs) and obs[oi].t <= t:
            alerts += eng.observe(obs[oi])
            oi += 1
        alerts += eng.tick(t)
        t += 0.5
    return tr, alerts


def score_run(tr, alerts, rng):
    used = set()
    results = []
    for inj in tr.injected:
        e = inj.err
        steps = {e.step}
        best = None
        for ai, a in enumerate(alerts):
            if a.step not in steps:
                continue
            ok_type = a.type in COMPAT[e.type]
            if a.level == "CUE" and not (e.type == "timing" and a.type == "timing"):
                continue
            if not ok_type:
                continue
            if a.level == "ASK" and rng.random() >= P_NOTICE:
                used.add(ai)
                continue
            used.add(ai)
            if best is None or a.t < best.t:
                best = a
        # prevention overlay: a timely pre-cue for this step stops a preventable error with P = CUE_PREVENTION.
        # Reported separately; catching is still scored as if the error happened.
        s = tr.by_id(e.step)
        lead = s.start + CUE_LEAD_FRAC * max(s.end - s.start, 0.5)
        cued = any(a.level == "CUE" and a.type == "info" and a.step == e.step and a.t <= lead for a in alerts)
        p_prev = CUE_PREVENTION if (cued and e.type in PREVENTABLE) else 0.0
        before = best is not None and best.t <= inj.deadline
        results.append(dict(error=e.id, type=e.type, severity=e.severity, caught=best is not None, before=before,
                            p_prevented=p_prev, protected=p_prev + (1 - p_prev) * float(before),
                            latency=None if best is None else best.t - inj.t))
    fa = [a for i, a in enumerate(alerts) if a.level == "ALERT" and i not in used]
    asks = [a for a in alerts if a.level == "ASK"]
    return results, fa, asks


def simulate(tier: str, runs: int, seed: int, verbose=False, write=True):
    """Run the Monte Carlo; write eval/sim_<tier>.json unless write is False (tests must not overwrite it)."""
    params = load_params(tier)
    ref = load_requirements()["reference"]
    rng = np.random.default_rng(seed)
    procs = load_all()
    per_mode = defaultdict(lambda: dict(n=0, caught=0, before=0, prevented=0.0, protected=0.0, lat=[]))
    per_proc = {}
    tot_hours = tot_fa = tot_asks = 0.0
    fa_types = defaultdict(int)
    for proc in procs:
        hours = fa = asks = 0.0
        for _ in range(runs):
            inject, used_steps = [], set()
            for e in proc.errors:
                if e.step not in used_steps and rng.random() < INJECT_P:
                    inject.append(e)
                    used_steps.add(e.step)
            tr, alerts = run_once(proc, params, ref, rng, inject)
            res, f, a = score_run(tr, alerts, rng)
            hours += tr.duration / 3600
            fa += len(f)
            asks += len(a)
            for x in f:
                fa_types[f"{proc.id}:{x.type}:{x.step}"] += 1
            for r in res:
                m = per_mode[(proc.id, r["error"])]
                m["n"] += 1
                m["caught"] += r["caught"]
                m["before"] += r["before"]
                m["prevented"] += r["p_prevented"]
                m["protected"] += r["protected"]
                m["type"], m["severity"] = r["type"], r["severity"]
                if r["latency"] is not None:
                    m["lat"].append(r["latency"])
        per_proc[proc.id] = dict(title=proc.title, hours=round(hours, 2), fa_per_hour=round(fa / hours, 2),
                                 asks_per_hour=round(asks / hours, 2))
        tot_hours += hours
        tot_fa += fa
        tot_asks += asks
    modes = []
    wsum = rsum = bsum = psum = qsum = 0.0
    for (pid, eid), m in sorted(per_mode.items()):
        rec, bef = m["caught"] / m["n"], m["before"] / m["n"]
        prev, prot = m["prevented"] / m["n"], m["protected"] / m["n"]
        w = m["severity"]
        wsum += w
        rsum += w * rec
        bsum += w * bef
        psum += w * prev
        qsum += w * prot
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
    out = dict(tier=tier, seed=seed, summary=summary,
               by_type={k: dict(recall=round(v[1] / v[0], 3), before_commit=round(v[2] / v[0], 3))
                        for k, v in sorted(by_type.items())},
               per_procedure=per_proc,
               top_false_alarms=sorted(({"where": k, "per_hour": round(v / tot_hours, 3)} for k, v in fa_types.items()),
                                       key=lambda x: -x["per_hour"])[:10])
    if write:
        (out_dir() / f"sim_{tier}.json").write_text(json.dumps(out, indent=1) + "\n")
    if verbose:
        print(json.dumps(dict(tier=tier, summary=summary, by_type=out["by_type"],
                              top_false_alarms=out["top_false_alarms"][:5]), indent=1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="both")
    ap.add_argument("--runs", type=int, default=300)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    for t in (["lofi", "hifi"] if a.tier == "both" else [a.tier]):
        if (ROOT / "designs" / t / "params.yaml").exists():
            simulate(t, a.runs, a.seed, a.v)


if __name__ == "__main__":
    main()
