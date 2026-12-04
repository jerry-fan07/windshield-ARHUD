"""Write the dashboard's datasets (eval/dashboard/*.json, each {rows, meta}) from history, scorecard and simulator.

    python3 -m eval.export_dashboard
"""
from __future__ import annotations

import json
from pathlib import Path

from calc.params import ROOT, load_requirements
from eval.score import TIERS, score_tier

OUT = ROOT / "eval" / "dashboard"
CODE = Path(__file__).read_text()


def dump(name, rows, inputs):
    meta = [{"label": "export_dashboard.py", "value": CODE, "type": "code", "lang": "python"},
            {"label": "Input", "value": inputs}]
    (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta}, indent=1) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    hist = []
    for line in (ROOT / "eval" / "history.jsonl").read_text().splitlines():
        d = json.loads(line)
        for t, v in d["tiers"].items():
            hist.append(dict(key=f"{d['cycle']}:{t}", cycle=d["cycle"], track=t, date=d["date"], score=v["score"],
                             claimed=v.get("claimed"), evidence=v["evidence"], bom=v.get("bom")))
    # keep the last line per (cycle, track)
    dedup = {}
    for r in hist:
        dedup[r["key"]] = r
    hist = sorted(dedup.values(), key=lambda r: (r["cycle"], r["track"]))
    dump("history", hist, "eval/history.jsonl")

    reqs = load_requirements()
    latest, gaps, sim = [], [], []
    for t in TIERS:
        if not (ROOT / "designs" / t / "params.yaml").exists():
            continue
        r = score_tier(t, reqs)
        s = json.loads((ROOT / "eval" / f"sim_{t}.json").read_text())
        ss = s["summary"]
        latest.append(dict(track=t, design=r["name"], revision=r["revision"], score=r["score"], claimed=r["claimed"],
                           evidence=r["evidence"], bom=round(r["bom_total"] or 0),
                           budget=1000 if t == "lofi" else 10000, recall=ss["recall"],
                           before_commit=ss["caught_before_commit"], protected=ss.get("protected"),
                           fa_per_hour=ss["fa_per_hour"], asks_per_hour=ss["asks_per_hour"],
                           cycle=hist[-1]["cycle"] if hist else None))
        for x in r["rows"]:
            gap = round((1 - x["credit"] * x["conf"]) * x["weight"], 2)
            v = x["value"]
            gaps.append(dict(key=f"{t}:{x['id']}", track=t, req=x["id"], title=x["title"],
                             value=v if isinstance(v, (int, float, str)) or v is None else str(v),
                             target=f"{x['op']} {x['target']}", credit=round(x["credit"], 2),
                             evidence=round(x["grade"], 2), weight=x["weight"], gap=gap,
                             kind="performance" if x["credit"] < 1 else ("evidence" if gap > 0 else "met")))
        for et, v in s["by_type"].items():
            sim.append(dict(key=f"{t}:{et}", track=t, error_type=et.replace("_", " "), recall=v["recall"],
                            before_commit=v["before_commit"]))
    dump("latest", latest, "eval/scorecard (python3 -m eval.score), eval/sim_*.json")
    dump("gaps", sorted(gaps, key=lambda g: -g["gap"]), "requirements.yaml, designs/*, eval/sim_*.json")
    dump("sim", sim, "eval/sim_*.json (python3 -m assistant.sim.run)")
    print(f"history {len(hist)}, latest {len(latest)}, gaps {len(gaps)}, sim {len(sim)}")


if __name__ == "__main__":
    main()
