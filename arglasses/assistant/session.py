"""Run the engine over a perception source and print the alert timeline.

    python3 -m assistant.session --replay session.jsonl                    # replay a recorded or exported session
    python3 -m assistant.session --replay s.jsonl --design hifi --out a.jsonl  # with a design's policy; save alerts
    python3 -m assistant.session --export WL-1 --design lofi --inject omit_probe --seed 3 --out s.jsonl
                                                                           # write a simulated session to replay

`run(engine, source, tick_s)` is the loop a live system uses: feed each Obs, and run timers on the way.
"""
from __future__ import annotations

import argparse
import sys

import numpy as np

from calc.params import load_params, load_requirements

from .engine import Engine, Policy
from .events import Alert
from .perception import ListSource, read_session, write_session
from .procedure import load_all


def run(engine: Engine, source, tick_s: float = 0.5, until: float | None = None) -> list[Alert]:
    alerts: list[Alert] = []
    t_tick = 0.0
    for o in source:
        while t_tick <= o.t:
            alerts += engine.tick(t_tick)
            t_tick += tick_s
        alerts += engine.observe(o)
    end = until if until is not None else t_tick + 30
    while t_tick <= end:
        alerts += engine.tick(t_tick)
        t_tick += tick_s
    return alerts


def _proc(pid: str):
    for p in load_all():
        if p.id == pid:
            return p
    sys.exit(f"unknown procedure {pid}; have {[p.id for p in load_all()]}")


def _policy(design: str | None) -> Policy:
    if not design:
        return Policy()
    from .sim.run import policy_for
    return policy_for(load_params(design))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--replay")
    g.add_argument("--export", metavar="PROCEDURE_ID")
    ap.add_argument("--design", choices=["lofi", "hifi"])
    ap.add_argument("--inject", action="append", default=[], help="error id to inject (export only)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.export:
        from .sim.perception import Perception
        from .sim.trace import make_trace
        proc = _proc(a.export)
        params = load_params(a.design or "lofi")
        rng = np.random.default_rng(a.seed)
        inject = [e for e in proc.errors if e.id in a.inject]
        tr = make_trace(proc, rng, inject)
        obs = Perception(params, load_requirements()["reference"], proc, rng).observe(tr)
        truth = [dict(error=i.err.id, type=i.err.type, step=i.err.step, t=round(i.t, 2), deadline=round(i.deadline, 2))
                 for i in tr.injected]
        out = a.out or f"{proc.id}-{a.design or 'lofi'}-seed{a.seed}.jsonl"
        write_session(out, dict(procedure=proc.id, design=a.design or "lofi", source="simulator", seed=a.seed,
                                duration_s=round(tr.duration, 1)), obs, truth=truth)
        print(f"wrote {out}: {len(obs)} observations, {len(truth)} injected errors")
        return
    header, obs, _, truth = read_session(a.replay)
    proc = _proc(header["procedure"])
    alerts = run(Engine(proc, _policy(a.design or header.get("design"))), ListSource(obs))
    for al in alerts:
        print(f"{al.t:8.1f}s  {al.level:5s}  {al.type:13s} {al.step:14s} {al.message}")
    for t in truth:
        hit = [al for al in alerts if al.step == t["step"] and al.level in ("ALERT", "ASK")]
        when = f"first alert at {hit[0].t:.1f}s ({'before' if hit[0].t <= t['deadline'] else 'AFTER'} the deadline {t['deadline']}s)" if hit else "MISSED"
        print(f"truth: {t['error']} at {t['t']}s -> {when}")
    if a.out:
        write_session(a.out, header, obs, alerts, truth)


if __name__ == "__main__":
    main()
