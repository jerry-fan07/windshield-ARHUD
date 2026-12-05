"""Score both designs against requirements/requirements.yaml and write eval/scorecard.md.

    python3 -m eval.score                     # print and write the scorecard
    python3 -m eval.score --cycle 3 --log     # also append a line to eval/history.jsonl

Credit per requirement: 1 at or beyond the target, 0 at or beyond the zero value, linear in between. Booleans are
all-or-nothing.

Two scores per tier:
  claimed = 100 x sum(weight x credit) / sum(weight), halved if any hard requirement fails
  score   = the same with each credit multiplied by its confidence, 0.25 + 0.75 x (evidence grade of the inputs),
            so a design cannot win on assumptions. This is the headline number the cycle tries to raise.
Evidence grade of an input (calc.sources.leaf_grade): 1.0 sourced, or a valid measurement record of the tier's own
unit (calc.sources.measurement, P2(a)); at most 0.75 for an integration-ladder leaf not yet measured (P2(b)); 0.5
unverified or derived, at most its lowest named input (0 for an UNVERIFIED or derived src naming no input, or naming
or saying ASSUMED; P11(c), P15; code, config and program files are not inputs, P15(d)); 0.0 assumed. Simulated metrics
take half their grade from the design's perception inputs and half from assistant/sim/model.yaml. A metric's inputs
are its exact read set (calc/metrics.py READS, assistant/sim/reads.py); a summed subtree (latency.fast, latency.vlm,
mass.head, power.items) is one value-weighted entry, P13 (cycle 4: a series break). The Evidence column is the mean
over the union of those sets (calc.metrics.evidence; cycle 3, P11 (a): a series break from the all-leaves mean used
before).
The wear gate line (calc/weargate.py, P5) is a status read from the user's build/<tier>/safety/ records; it changes no
score, claimed score or evidence.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess

from calc.metrics import compute_all, confidence
from calc.params import ROOT, load_bom, load_params, load_requirements, out_dir

TIERS = ("lofi", "hifi")


def credit(value, op, target, zero):
    if value is None:
        return 0.0
    if op == "==":
        return 1.0 if value == target else 0.0
    if isinstance(value, bool):
        value = float(value)
    if op == ">=":
        if value >= target:
            return 1.0
        if zero is None or value <= zero:
            return 0.0
        return (value - zero) / (target - zero)
    if op == "<=":
        if value <= target:
            return 1.0
        if zero is None or value >= zero:
            return 0.0
        return (zero - value) / (zero - target)
    raise ValueError(op)


def evidence(params, bom=None) -> tuple[float, int, int]:
    """(mean grade over the union of the metrics' read sets, entries graded 1.0, entries graded): calc.metrics.evidence."""
    from calc.metrics import evidence as read_set_evidence
    return read_set_evidence(params, bom)


def score_tier(tier: str, reqs: dict):
    params = load_params(tier)
    bom = load_bom(tier)
    metrics = compute_all(params, bom, reqs["reference"])
    rows, wsum, csum, esum, hard_fail = [], 0.0, 0.0, 0.0, []
    for r in reqs["requirements"]:
        target = r["target"].get(tier)
        w = r["weight"].get(tier, 0)
        if target is None or w == 0:
            continue
        value, how = metrics.get(r["metric"], (None, "metric not computed"))
        zero = (r.get("zero") or {}).get(tier)
        c = credit(value, r["op"], target, zero)
        conf, grade = confidence(r["metric"], params, bom)
        wsum += w
        csum += w * c
        esum += w * c * conf
        if r.get("hard") and c < 1.0:
            hard_fail.append(r["id"])
        rows.append(dict(id=r["id"], title=r["title"], metric=r["metric"], value=value, how=how, op=r["op"],
                         target=target, zero=zero, weight=w, credit=c, conf=conf, grade=grade, hard=bool(r.get("hard"))))
    claimed = 100 * csum / wsum if wsum else 0.0
    score = 100 * esum / wsum if wsum else 0.0
    if hard_fail:
        claimed *= 0.5
        score *= 0.5
    ev, n_src, n = evidence(params, bom)
    return dict(tier=tier, name=params.raw.get("name", tier), revision=params.raw.get("revision"),
                score=round(score, 1), claimed=round(claimed, 1), evidence=round(100 * ev, 1), sourced=n_src, params=n, hard_fail=hard_fail,
                rows=rows, bom_total=metrics["bom_total_usd"][0])


def replay_line(tier: str) -> str:
    """P16 item 3 (cycles/c004/rule-review/P16.md): the CaptainCook4D replay value under R-AI-7, printed and never
    scored. Reads only out_dir()/replay_<tier>.json, which `python3 -m assistant.replay.captaincook --score-json
    --tier <tier>` writes (first line DRYRUN), never the replay's Markdown report. A file computed on another design
    (design.params_raw_sha256 differs from the current design's fingerprint) is stale and prints 'replay not run'."""
    try:
        head, body = (out_dir() / f"replay_{tier}.json").read_text().split("\n", 1)
        d = json.loads(body)
        canon = json.dumps(load_params(tier).raw, sort_keys=True, separators=(",", ":"), default=str)
        if (head != "DRYRUN" or d["tier"] != tier
                or d["design"]["params_raw_sha256"] != hashlib.sha256(canon.encode()).hexdigest()):
            return "replay not run"
        lo, hi = d["interval_95"]
        return f"CaptainCook4D replay (DRYRUN, unscored): {d['replay_asks_per_hour']:.2f}/h [{lo:.2f}, {hi:.2f}]"
    except (OSError, ValueError, KeyError, TypeError):
        return "replay not run"


def fmt(v):
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:,.3g}" if abs(v) < 100 else f"{v:,.0f}"
    return str(v)


def render(results, cycle):
    out = [f"# Scorecard{f' after cycle {cycle}' if cycle is not None else ''}", "",
           f"Generated {dt.date.today().isoformat()} by `python3 -m eval.score` from `requirements/requirements.yaml`, "
           "`designs/*/params.yaml`, `designs/*/bom.csv` and `eval/sim_*.json`. Do not edit by hand.", "",
           "Score = credit weighted by the evidence behind each number; Claimed = credit if every number were true.", "",
           "| Tier | Design | Score | Claimed | Evidence | Hard fails | BOM |", "|---|---|---|---|---|---|---|"]
    for r in results:
        out.append(f"| {r['tier']} | {r['name']} (rev {r['revision']}) | **{r['score']}** | {r['claimed']} | {r['evidence']}% "
                   f"({r['sourced']}/{r['params']} sourced) | {', '.join(r['hard_fail']) or 'none'} | "
                   f"${r['bom_total']:,.0f} |")
    from calc.weargate import status
    out += ["", "Wear gate (the user's records in build/<tier>/safety/, CYCLE.md Rule 5; unscored, not a safety "
            "approval): " + "; ".join(f"{r['tier']} wear gate: {status(r['tier'])}" for r in results)]
    for r in results:
        out += ["", f"## {r['tier']}: {r['name']}", "",
                "| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |",
                "|---|---|---|---|---|---|---|---|"]
        for x in sorted(r["rows"], key=lambda x: (x["credit"] * x["conf"], -x["weight"])):
            flag = " ⚠" if x["hard"] and x["credit"] < 1 else ""
            how = x["how"] + (f"; {replay_line(r['tier'])}" if x["id"] == "R-AI-7" else "")
            out.append(f"| {x['id']}{flag} | {x['title']} | {fmt(x['value'])} | {x['op']} {fmt(x['target'])} | "
                       f"{x['credit']:.2f} | {x['grade']:.2f} | {x['weight']} | {how} |")
        gaps = sorted(r["rows"], key=lambda x: -(1 - x["credit"] * x["conf"]) * x["weight"])[:6]
        out += ["", "Largest weighted gaps (weight x (1 - credit x confidence)): " + "; ".join(
            f"{g['id']} {(1 - g['credit'] * g['conf']) * g['weight']:.1f}"
            f" ({'performance' if g['credit'] < 1 else 'evidence'})" for g in gaps)]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", type=int)
    ap.add_argument("--log", action="store_true", help="append to eval/history.jsonl")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    reqs = load_requirements()
    results = [score_tier(t, reqs) for t in TIERS if (ROOT / "designs" / t / "params.yaml").exists()]
    md = render(results, a.cycle)
    from calc.sources import lint
    errs = lint()
    if errs:
        md += "\n## Source errors (graded 0 until fixed)\n\n" + "\n".join(f"- {e}" for e in errs) + "\n"
    (out_dir() / "scorecard.md").write_text(md)
    if not a.quiet:
        print(md)
    if a.log and os.environ.get("ARGLASSES_OUT"):
        raise SystemExit("--log writes eval/history.jsonl: unset ARGLASSES_OUT for a logged run")
    if a.log:
        try:
            sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                 cwd=ROOT).stdout.strip()
        except OSError:
            sha = ""
        with (ROOT / "eval" / "history.jsonl").open("a") as f:
            f.write(json.dumps(dict(cycle=a.cycle, date=dt.date.today().isoformat(), base=sha, tiers={
                r["tier"]: dict(score=r["score"], claimed=r["claimed"], evidence=r["evidence"], hard_fail=r["hard_fail"],
                                bom=round(r["bom_total"] or 0)) for r in results})) + "\n")


if __name__ == "__main__":
    main()
