"""Net benefit over an unaided wearer, reported and not scored (cycles/c003/rule-review/P9.md, rule (b)-(d)).

    python3 -m assistant.sim.net_benefit             # both tiers: out_dir()/sim_<tier>.json -> net_benefit_<tier>.json

Model (P9.md (b)). An unaided wearer self-detects an error before its deadline with probability s. An aided wearer
does so with probability s(1 - c), independently of the alerts, where c is complacency. With a the mode's
with-assistant rate (per_procedure.<id>.modes[].before_commit or .protected of the simulator output), the gain over
the unaided wearer is
    gain = [a + (1 - a) s (1 - c)] - s = a(1 - s) - s c (1 - a),
and the break-even complacency, where the gain is zero, is c* = a(1 - s) / (s(1 - a)), or null when a = 1 (the gain
is then 1 - s > 0 for every c). A mode with c* < c loses against an unaided wearer at that complacency.

For each tier, basis (before_commit, protected) and s in S_POINTS the report gives every mode's c*, and the
severity-weighted share of modes with c* < 0.1 and c* < 0.3, naming them. Modes are weighted by severity as in the
simulator's headline (assistant/sim/run.py). Rule (d): every mode with c*(s = 0.5) < 0.3 on the protected basis is
listed under backlog_design_items.

s and c are sweep points, not estimates (P9.md (c)). No source gives a wearer's own before-commit detection rate by
error type: THERP (NUREG/CR-1278, p. 19-2, https://www.osti.gov/servlets/purl/5752058, PDF p. 455) takes "the
conservative view that not much, if any, recovery credit should be given for a person checking his own work" and says
such cases "should be handled individually", and assistant/sim/model.yaml p_notice says no self-check detection rate
was found.
Only the direction of complacency is sourced: Skitka et al., NASA NCC 2-986,
https://ntrs.nasa.gov/api/citations/19980048379/downloads/19980048379.pdf pp. 5-6; Parasuraman & Manzey 2010,
https://doi.org/10.1177/0018720810376055. No point value of s or c may enter model.yaml, a design's params or code
that feeds a scored metric.

This module draws no random numbers, reads nothing under requirements/, and reads only sim_<tier>.json. Nothing in
calc/ or eval/ imports it or reads its output (assistant/tests/test_net_benefit.py). It reads the scored mode's
per_procedure, whose step tag the report copies to sim.step_tag: "live" since the cycle-4 P4b 6 switch (run.STEP_TAG);
a sim_<tier>.json without step_tag predates the switch and is oracle.
"""
from __future__ import annotations

import argparse
import json
import sys

from calc.params import out_dir

S_POINTS = (0.25, 0.5, 0.75)
C_THRESHOLDS = (0.1, 0.3)
BASES = ("before_commit", "protected")
FLAG_S, FLAG_C, FLAG_BASIS = 0.5, 0.3, "protected"  # P9.md (d)
SRC = ("cycles/c003/rule-review/P9.md (b)-(d): unscored; s and c are sweep points, not estimates. Nothing in calc/ "
       "or eval/ reads this file.")


def gain(a: float, s: float, c: float) -> float:
    """Gain in before-deadline detection over an unaided wearer: a(1-s) - s c (1-a)."""
    return a * (1 - s) - s * c * (1 - a)


def c_star(a: float, s: float) -> float | None:
    """Break-even complacency a(1-s) / (s(1-a)); None when a = 1 (no complacency makes the gain negative)."""
    if a >= 1:
        return None
    return a * (1 - s) / (s * (1 - a))


def a_threshold(s: float, c: float) -> float:
    """The with-assistant rate below which c*(a, s) < c: a < c s / ((1 - s) + c s), from the c* formula."""
    return c * s / ((1 - s) + c * s)


def modes(sim: dict) -> list[dict]:
    """Every error mode of the simulator output, from per_procedure.<id>.modes."""
    return [m for p in sim.get("per_procedure", {}).values() for m in p.get("modes", [])]


def _name(m: dict) -> str:
    return f"{m['proc']}:{m['error']}"


def _r(x: float | None, nd: int = 4) -> float | None:
    return None if x is None else round(x, nd)


def report(sim: dict) -> dict:
    """The net-benefit report for one simulator output (a sim_<tier>.json dict)."""
    ms = modes(sim)
    w_all = sum(m["severity"] for m in ms)
    per_mode = []
    for m in ms:
        row = dict(mode=_name(m), type=m["type"], severity=m["severity"], n=m["n"])
        for b in BASES:
            a = m[b]
            row[b] = dict(a=a, c_star={str(s): _r(c_star(a, s)) for s in S_POINTS},
                          gain_c0={str(s): _r(gain(a, s, 0.0)) for s in S_POINTS})
        per_mode.append(row)
    summary = {}
    for b in BASES:
        summary[b] = {}
        for s in S_POINTS:
            cs = [(m, c_star(m[b], s)) for m in ms]
            cell = dict(mean_gain_c0=_r(sum(m["severity"] * gain(m[b], s, 0.0) for m in ms) / w_all) if w_all else None)
            for thr in C_THRESHOLDS:
                hit = [m for m, c in cs if c is not None and c < thr]
                cell[f"share_c_star_lt_{thr}"] = _r(sum(m["severity"] for m in hit) / w_all, 3) if w_all else None
                cell[f"modes_c_star_lt_{thr}"] = [_name(m) for m in hit]
            summary[b][str(s)] = cell
    # n is the mode's injected-error count, so a reader can tell a flag far below a_threshold (WL-1:wrong_well_mm, a = 0)
    # from one that a different run count could drop.
    flags = [dict(mode=_name(m), c_star=_r(c_star(m[FLAG_BASIS], FLAG_S)), a=m[FLAG_BASIS], n=m["n"])
             for m in ms if (c := c_star(m[FLAG_BASIS], FLAG_S)) is not None and c < FLAG_C]
    s_meta = sim.get("summary", {})
    return dict(tier=sim.get("tier"), rule=SRC,
                sim=dict(runs=s_meta.get("runs"), seed=sim.get("seed"), modes=len(ms), severity_weight=w_all,
                         step_tag=sim.get("step_tag", "oracle")),
                model="gain = a(1-s) - s c (1-a); c* = a(1-s) / (s(1-a)), null when a = 1",
                s_points=list(S_POINTS), c_thresholds=list(C_THRESHOLDS), bases=list(BASES),
                summary=summary,
                backlog_design_items=dict(rule=f"P9.md (d): c*(s = {FLAG_S}) < {FLAG_C} on the {FLAG_BASIS} basis",
                                          a_threshold=_r(a_threshold(FLAG_S, FLAG_C)), modes=flags),
                per_mode=per_mode)


def run_tier(tier: str) -> dict | None:
    """Read out_dir()/sim_<tier>.json, write out_dir()/net_benefit_<tier>.json; None if there is no sim output."""
    f = out_dir() / f"sim_{tier}.json"
    if not f.exists():
        return None
    rep = report(json.loads(f.read_text()))
    (out_dir() / f"net_benefit_{tier}.json").write_text(json.dumps(rep, indent=1) + "\n")
    return rep


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="both")
    a = ap.parse_args(argv)
    missing = 0
    for t in (["lofi", "hifi"] if a.tier == "both" else [a.tier]):
        rep = run_tier(t)
        if rep is None:
            print(f"{t}: no {out_dir() / f'sim_{t}.json'} (run python3 -m assistant.sim.run first)", file=sys.stderr)
            missing += 1
            continue
        p = rep["summary"]["protected"]
        print(f"{t}: protected basis, severity share with c* < 0.3: "
              + ", ".join(f"s {s}: {p[str(s)]['share_c_star_lt_0.3']} ({len(p[str(s)]['modes_c_star_lt_0.3'])} modes)"
                          for s in S_POINTS)
              + f"; backlog design items {[x['mode'] for x in rep['backlog_design_items']['modes']]}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
