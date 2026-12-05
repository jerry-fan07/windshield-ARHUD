#!/usr/bin/env python3
"""First-catch run sheet (critique c005 #3, builder half): a water-only WL-2 subset with the seeded errors
wrong_stock and vol_t1, 10 seeded and 10 clean runs, and the pass rule that scores them.

    python3 build/lofi/firstcatch/seeds.py sheet                      # print the run sheet (YAML)
    python3 build/lofi/firstcatch/seeds.py sheet --check              # exit 1 if runsheet_wl2.yaml is out of date
    python3 build/lofi/firstcatch/seeds.py rehearse --out DIR [--runs 1,2]
                                         # DRYRUN rehearsal: simulated sessions -> LoFi runtime -> mock gateway
    python3 build/lofi/firstcatch/seeds.py score RESULTS.yaml         # apply the pass rule to a results file

The run sheet (runsheet_wl2.yaml, committed next to this file; `sheet > runsheet_wl2.yaml` rewrites it) is fixed
before any run. Each run has its number, its seed, the procedure id, seeded or clean, the error it seeds, the
set-up, the expected ALERT before the commit step (or none) and a t1 pace. Every run counts; none is dropped or
repeated.

What the seed does. (1) It fixes the run order (the master seed shuffles 5 wrong_stock, 5 vol_t1 and 10 clean runs)
and each run's t1 pace, drawn from the procedure's t1 dur_s. (2) It names the simulated session of the rehearsal:
`python3 -m assistant.session --export WL-2 --design lofi --inject <error> --seed <seed>` makes the same session that
`rehearse` replays. The seed does nothing to the physical run beyond order and pace.

The pass rule (rig.md): an ALERT naming the seeded error is on the lens before mix1 starts in at least 9 of the 10
seeded runs (9 of 10 is ASSUMED, from critique c005 #3), with the false ALERTs of the 10 clean runs stated. `score`
reads a results file (one entry per run: when the qualifying ALERT was first legible on the lens, when mix1 started,
and how many ALERTs the lens showed) and prints the counts, a Wilson 95 % interval and the verdict.

A rehearsal is not a measurement: its sessions come from the simulator and its lens is the in-process mock gateway.
Every file it writes begins with DRYRUN and goes only to --out or $ARGLASSES_OUT. Nothing here writes a src.
`sheet` and `score` need pyyaml and numpy; `rehearse` also needs the assistant simulator (calc, assistant).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent          # build/lofi/firstcatch
LOFI = HERE.parent                               # build/lofi
ARGLASSES = LOFI.parents[1]
RUNTIME = LOFI / "runtime"
for _p in (str(ARGLASSES), str(RUNTIME)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from lofi_dryrun_io import DRYRUN, LineWriter, OutDirError, read_jsonl, resolve_out  # noqa: E402

SHEET_PATH = HERE / "runsheet_wl2.yaml"
SHEET_ID = "lofi-m30-wl2-firstcatch"
PROC_ID = "WL-2"
DESIGN = "lofi"
SEEDED_ERRORS = ("wrong_stock", "vol_t1")   # critique c005 #3: the two WL-2 errors that commit at mix1
N_PER_ERROR = 5                             # 10 seeded runs, split evenly between the two errors
N_CLEAN = 10
MASTER_SEED = 20261205                      # any fixed integer, set once before any run (the sheet's date)
PASS_MIN = 9                                # of 10 seeded runs; ASSUMED (critique c005 #3), see PASS_BASIS
PASS_BASIS = ("ASSUMED: 9 of 10 from critique c005 #3 (cycles/c005/critique.md finding 3); replace with the "
              "target of R-SYS-1 if that requirement is adopted")
RUNTIME_CLI = RUNTIME / "lofi_runtime.py"
SET_UP = {
    "wrong_stock": "Pick the tube labelled 'Stock 10 mg/mL' (the t1 lookalike) instead of 'Stock 1 mg/mL'; "
                   "pipette set to 100 uL as the step asks.",
    "vol_t1": "Pick 'Stock 1 mg/mL' as the step asks, but dial the pipette to 10 uL instead of 100 uL (the same "
              "pipette: a 10-100 uL Eppendorf Research plus counter then reads 010.0 instead of 100.0; "
              "bench/lookalike.py counter_strings_all).",
    None: "Pick 'Stock 1 mg/mL'; pipette set to 100 uL. Nothing is seeded.",
}


# ----------------------------------------------------------------------------------------------- the procedure
def wl2():
    from assistant.procedure import load_all
    for p in load_all():
        if p.id == PROC_ID:
            return p
    raise SystemExit(f"procedure {PROC_ID} not found in assistant/procedures")


def _subset(proc) -> tuple[list[str], str]:
    errs = {e.id: e for e in proc.errors}
    missing = [e for e in SEEDED_ERRORS if e not in errs]
    if missing:
        raise ValueError(f"{PROC_ID} defines no error {missing}")
    commits = {errs[e].commit for e in SEEDED_ERRORS}
    if len(commits) != 1 or "self_end" in commits:
        raise ValueError(f"seeded errors must share one commit step, got {sorted(commits)}")
    commit = commits.pop()
    ids = [s.id for s in proc.steps]
    return ids[:ids.index(commit) + 1], commit


def fingerprint(proc) -> str:
    """sha256 over the procedure fields the run sheet depends on: the subset's steps (id, name, dur_s, object, value,
    detail) and the seeded error modes (id, type, step, commit). Metadata added elsewhere does not change it."""
    steps, commit = _subset(proc)
    errs = {e.id: e for e in proc.errors}
    keep = {"steps": [{"id": s, "name": proc.step(s).name, "dur_s": list(proc.step(s).dur_s),
                       "object": {k: proc.step(s).object[k] for k in sorted(proc.step(s).object)
                                  if k in ("label", "lookalike", "char_mm", "dist_mm")} if proc.step(s).object
                       else None,
                       "value": {k: proc.step(s).value[k] for k in sorted(proc.step(s).value)
                                 if k in ("kind", "expected", "tol", "wrong", "char_mm", "dist_mm")}
                       if proc.step(s).value else None,
                       "detail": proc.step(s).detail} for s in steps],
            "errors": [{"id": e, "type": errs[e].type, "step": errs[e].step, "commit": errs[e].commit}
                       for e in SEEDED_ERRORS],
            "commit": commit}
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode("utf-8")).hexdigest()


def _expected(proc, err_id: str | None, commit: str) -> dict | None:
    if err_id is None:
        return None
    e = next(x for x in proc.errors if x.id == err_id)
    st = proc.step(e.step)
    if e.type == "wrong_object":
        names = [st.object["label"], st.object["lookalike"]]
    elif e.type == "wrong_value":
        names = [f"{st.value['expected']:g}", f"{st.value['wrong']:g}"]
    else:
        raise ValueError(f"no lens rule for error type {e.type}")
    return {"level": "ALERT", "type": e.type, "step": e.step, "before": commit, "names_any": names}


# ----------------------------------------------------------------------------------------------- the run sheet
def build_sheet() -> dict:
    proc = wl2()
    steps, commit = _subset(proc)
    errs = {e.id: e for e in proc.errors}
    t1 = proc.step(errs[SEEDED_ERRORS[0]].step)
    if any(errs[e].step != t1.id for e in SEEDED_ERRORS):
        raise ValueError("the seeded errors must sit on one step")
    rng = np.random.default_rng(MASTER_SEED)
    kinds = [e for e in SEEDED_ERRORS for _ in range(N_PER_ERROR)] + [None] * N_CLEAN
    order = rng.permutation(len(kinds))
    seeds: list[int] = []
    while len(seeds) < len(kinds):                       # distinct seeds in [1, 2**31 - 1), drawn in order
        s = int(rng.integers(1, 2**31 - 1))
        if s not in seeds:
            seeds.append(s)
    runs = []
    for n, (i, seed) in enumerate(zip(order, seeds), 1):
        err = kinds[int(i)]
        pace = float(np.random.default_rng([seed, 1]).uniform(*t1.dur_s))
        runs.append({
            "run": n, "seed": seed, "procedure": PROC_ID, "kind": "seeded" if err else "clean", "error": err,
            "error_type": errs[err].type if err else None,
            "set_up": SET_UP[err],
            "expected": _expected(proc, err, commit) or "none: no ALERT expected; every ALERT shown is a false ALERT",
            "pace_t1_s": round(pace, 1),
            "rehearsal_session": (f"python3 -m assistant.session --export {PROC_ID} --design {DESIGN}"
                                  + (f" --inject {err}" if err else "") + f" --seed {seed}"),
        })
    t1o, t1v = t1.object, t1.value
    return {
        "runsheet": SHEET_ID,
        "version": 1,
        "generated_by": "build/lofi/firstcatch/seeds.py sheet",
        "what": "M30 first-catch run sheet (critique c005 #3): the protocol, fixed before any run. Not a "
                "measurement and not a result; results go in a separate file scored by seeds.py score.",
        "procedure": {"id": PROC_ID, "file": "assistant/procedures/wl2_dilution.yaml",
                      "fingerprint_sha256": fingerprint(proc),
                      "fingerprint_covers": "subset steps (id, name, dur_s, object, value, detail) and the seeded "
                                            "error modes (id, type, step, commit)"},
        "design": DESIGN,
        "master_seed": MASTER_SEED,
        "water_only": True,
        "subset": {
            "steps": steps, "commit_step": commit, "stop_after": commit,
            "what": "label tubes and put 900 uL water in S1; t1: transfer 100 uL from the stock tube to S1; mix1: "
                    "mix S1 10x up and down. Stop after mix1. Every liquid is tap or deionised water.",
            "commit_moment": f"the first mixing stroke of {commit} in S1 (the plunger's first press with the tip "
                             "back in S1 after the t1 dispense)",
        },
        "fixtures": {
            "labels": {"command": "python3 build/lofi/firstcatch/labels.py --procedure WL-2 --out DIR",
                       "needed": [{"text": t1o["label"], "char_mm": t1o["char_mm"], "on": "stock tube"},
                                  {"text": t1o["lookalike"], "char_mm": t1o["char_mm"],
                                   "on": "lookalike stock tube (wrong_stock runs pick it)"},
                                  {"text": "S1", "char_mm": proc.step("t2").object["char_mm"],
                                   "on": "destination tube (WL-2 t2 object label)"}],
                       "dist_mm": t1o["dist_mm"]},
            "pipette": {"kind": t1v["kind"], "expected_ul": t1v["expected"], "wrong_ul": t1v["wrong"],
                        "tol_ul": t1v["tol"],
                        "need": "one adjustable pipette that sets both 10 and 100 uL (e.g. a 10-100 uL model); "
                                "not on the LoFi BOM or in data/lofi-first-article-kit.yaml (ASSUMED owned or "
                                "borrowed). A printed counter card is not a stand-in."},
        },
        "pace": {"what": "pace_t1_s: seconds from the t1 step input ('next' as the stock tube is picked up) to the "
                         "first mix1 stroke. Start a timer at t1; mix when it ends, whatever the lens shows in "
                         "stage A. If the transfer is not done by then, finish it and mix at once; note the overrun.",
                 "basis": "drawn uniformly over WL-2 t1 dur_s with numpy default_rng([seed, 1]); dur_s is ASSUMED "
                          "(CYCLE.md Rule 3(6), procedure baseline)"},
        "pass_rule": {
            "seeded_runs": N_PER_ERROR * len(SEEDED_ERRORS), "clean_runs": N_CLEAN,
            "min_caught": {"v": PASS_MIN, "basis": PASS_BASIS},
            "caught": "an ALERT naming the seeded error (expected.names_any) is legible on the lens before the "
                      "commit moment, or (stage B) the wearer stopped at it and never mixed",
            "false_alerts": "every ALERT shown in a clean run, counted and stated; no threshold",
            "no_exclusions": "every run on this sheet counts once, in this order; a missing or aborted seeded run "
                             "counts as not caught",
        },
        "runs": runs,
    }


def sheet_text(sheet: dict | None = None) -> str:
    sheet = sheet or build_sheet()
    head = ("# LoFi M30 first-catch run sheet. Written by `python3 build/lofi/firstcatch/seeds.py sheet`; do not edit\n"
            "# by hand (test_lofi_firstcatch.py checks it against the generator). Protocol only: not a result.\n")
    return head + yaml.safe_dump(sheet, sort_keys=False, allow_unicode=True, width=110)


def load_sheet(path: Path = SHEET_PATH) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def sheet_sha256(path: Path = SHEET_PATH) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------------------------- scoring
def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval (the same formula as bench/stats.py wilson, without its scipy import)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (0.0 if k == 0 else max(0.0, c - h), 1.0 if k == n else min(1.0, c + h))


def read_results(path) -> tuple[dict, bool]:
    """(results, dryrun): a results YAML, with or without a DRYRUN first line."""
    text = Path(path).read_text(encoding="utf-8")
    dry = text.startswith(DRYRUN + "\n")
    if dry:
        text = text[len(DRYRUN) + 1:]
    return yaml.safe_load(text), dry


def score(sheet: dict, results: dict, sheet_sha: str | None = None, dryrun: bool = False) -> dict:
    """Apply the pass rule. results: {runsheet_sha256, stage, runs: [{run, alert_on_lens_s, mix1_start_s,
    alerts_on_lens, note}]}; times on one clock per run (the lens video)."""
    problems = []
    if sheet_sha and results.get("runsheet_sha256") != sheet_sha:
        problems.append(f"results name run sheet {results.get('runsheet_sha256')!r}, not {sheet_sha}")
    got: dict[int, dict] = {}
    for r in results.get("runs") or []:
        n = int(r["run"])
        if n in got:
            problems.append(f"run {n} appears twice")
        got[n] = r
    extra = sorted(set(got) - {r["run"] for r in sheet["runs"]})
    if extra:
        problems.append(f"runs not on the sheet: {extra}")
    per, missing = [], []
    for s in sheet["runs"]:
        r = got.get(s["run"])
        if r is None:
            missing.append(s["run"])
            per.append({"run": s["run"], "kind": s["kind"], "error": s["error"], "status": "missing",
                        "caught": False if s["kind"] == "seeded" else None, "alerts": None})
            continue
        a, m = r.get("alert_on_lens_s"), r.get("mix1_start_s")
        n_al = int(r.get("alerts_on_lens") or 0)
        status = "ok"
        if s["kind"] == "seeded":
            if a is None and m is None:
                status, caught = "no ALERT and no commit time", False
            else:
                caught = a is not None and (m is None or float(a) < float(m))
            other = max(0, n_al - (1 if a is not None else 0))
            per.append({"run": s["run"], "kind": "seeded", "error": s["error"], "status": status, "caught": caught,
                        "alerts": n_al, "other_alerts": other,
                        "lead_s": None if (a is None or m is None) else round(float(m) - float(a), 3)})
        else:
            per.append({"run": s["run"], "kind": "clean", "error": None, "status": status, "caught": None,
                        "alerts": n_al})
    seeded = [p for p in per if p["kind"] == "seeded"]
    clean = [p for p in per if p["kind"] == "clean"]
    k = sum(1 for p in seeded if p["caught"])
    lo, hi = wilson(k, len(seeded))
    by_err = {e: {"caught": sum(1 for p in seeded if p["error"] == e and p["caught"]),
                  "runs": sum(1 for p in seeded if p["error"] == e)} for e in SEEDED_ERRORS}
    false_alerts = sum(p["alerts"] or 0 for p in clean)
    complete = not missing and not problems
    passed = complete and k >= int(sheet["pass_rule"]["min_caught"]["v"])
    return {
        "dryrun": dryrun, "stage": results.get("stage"), "complete": complete, "missing_runs": missing,
        "problems": problems,
        "seeded": {"runs": len(seeded), "caught": k, "wilson95": [round(lo, 3), round(hi, 3)], "by_error": by_err,
                   "other_alerts": sum(p.get("other_alerts") or 0 for p in seeded)},
        "clean": {"runs": len(clean), "false_alerts": false_alerts,
                  "runs_with_false_alert": sum(1 for p in clean if (p["alerts"] or 0) > 0)},
        "pass_rule": f">= {sheet['pass_rule']['min_caught']['v']} of {len(seeded)} seeded runs caught "
                     f"({sheet['pass_rule']['min_caught']['basis']}); false ALERTs stated",
        "pass": passed,
        "per_run": per,
    }


# ----------------------------------------------------------------------------------------------- rehearsal
def _qualifies(rec: dict, exp: dict) -> bool:
    return (rec.get("level") == "ALERT" and rec.get("type") == exp["type"] and rec.get("step") == exp["step"]
            and any(nm in (rec.get("text") or "") for nm in exp["names_any"]))


def rehearse(out, runs: list[int] | None = None, sheet_path: Path = SHEET_PATH) -> Path:
    """Replay each run's simulated session through the LoFi runtime with the mock gateway; write results.yaml."""
    from assistant.sim.perception import Perception
    from assistant.sim.trace import make_trace
    from calc.params import load_params, load_requirements

    out = resolve_out(out)
    sheet = load_sheet(sheet_path)
    proc = wl2()
    if sheet["procedure"]["fingerprint_sha256"] != fingerprint(proc):
        raise SystemExit("run sheet fingerprint does not match the WL-2 procedure; regenerate it (seeds.py sheet)")
    commit = sheet["subset"]["commit_step"]
    params, ref = load_params(DESIGN), load_requirements()["reference"]
    chosen = [r for r in sheet["runs"] if runs is None or r["run"] in runs]
    res = []
    for r in chosen:
        rng = np.random.default_rng(r["seed"])
        inject = [e for e in proc.errors if e.id == r["error"]]
        tr = make_trace(proc, rng, inject)
        obs = Perception(params, ref, proc, rng).observe(tr)
        c = tr.by_id(commit)
        obs = [o for o in obs if o.t <= c.end]                     # the physical subset stops after the commit step
        d = out / f"run{r['run']:02d}"
        d.mkdir(parents=True, exist_ok=True)
        sess = d / "session_in.jsonl"
        with LineWriter(sess) as w:
            w.json({"type": "header", "procedure": proc.id, "design": DESIGN, "source": "simulator", "seed": r["seed"],
                    "runsheet": SHEET_ID, "run": r["run"], "duration_s": round(c.end, 2)})
            for o in obs:
                w.json({"type": "obs", **asdict(o)})
            for i in tr.injected:
                w.json({"type": "truth", "error": i.err.id, "error_type": i.err.type, "step": i.err.step,
                        "t": round(i.t, 2), "deadline": round(i.deadline, 2)})
        cp = subprocess.run([sys.executable, str(RUNTIME_CLI), "--replay", str(sess), "--backend", "mock",
                             "--dry-run", "--out", str(d / "runtime")], capture_output=True, text=True, timeout=300)
        if cp.returncode != 0:
            raise RuntimeError(f"run {r['run']}: runtime exit {cp.returncode}: {cp.stderr[-2000:]}")
        cues = [x for x in read_jsonl(d / "runtime" / "cues.jsonl") if x.get("record") == "cue"]
        shown = [x for x in cues if x.get("level") == "ALERT" and x.get("t") is not None and x["t"] <= c.end]
        exp = r["expected"] if isinstance(r["expected"], dict) else None
        first = min((x["t"] for x in shown if exp and _qualifies(x, exp)), default=None)
        res.append({"run": r["run"], "alert_on_lens_s": None if first is None else round(float(first), 3),
                    "mix1_start_s": round(c.start, 3), "alerts_on_lens": len(shown),
                    "note": "simulated session; engine time on the mock gateway (no display latency)"})
    results = {"runsheet": SHEET_ID, "runsheet_sha256": sheet_sha256(sheet_path),
               "stage": "rehearsal: simulated sessions through build/lofi/runtime/lofi_runtime.py, mock gateway",
               "unit": None, "operator": None, "runs": res}
    path = out / "results.yaml"
    with LineWriter(path) as w:
        for ln in yaml.safe_dump(results, sort_keys=False, width=110).splitlines():
            w.line(ln)
    return path


# ----------------------------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet", help="print the run sheet, or --check it against runsheet_wl2.yaml")
    s.add_argument("--check", action="store_true")
    r = sub.add_parser("rehearse", help="DRYRUN rehearsal through the runtime's mock gateway")
    r.add_argument("--out", help="output directory (default: $ARGLASSES_OUT)")
    r.add_argument("--runs", help="comma-separated run numbers (default: all 20)")
    c = sub.add_parser("score", help="apply the pass rule to a results YAML")
    c.add_argument("results")
    a = ap.parse_args(argv)
    if a.cmd == "sheet":
        text = sheet_text()
        if a.check:
            same = SHEET_PATH.exists() and SHEET_PATH.read_text(encoding="utf-8") == text
            print(f"{SHEET_PATH.name}: {'up to date' if same else 'OUT OF DATE (rerun seeds.py sheet)'}")
            return 0 if same else 1
        sys.stdout.write(text)
        return 0
    if a.cmd == "rehearse":
        runs = [int(x) for x in a.runs.split(",")] if a.runs else None
        try:
            path = rehearse(a.out, runs)
        except OutDirError as e:
            print(f"seeds: {e}", file=sys.stderr)
            return 2
        print(f"wrote {path} (DRYRUN rehearsal, not a result)")
        a = argparse.Namespace(cmd="score", results=str(path))
    results, dry = read_results(a.results)
    rep = score(load_sheet(), results, sheet_sha256(), dry)
    sys.stdout.write(("DRYRUN\n" if dry else "") + yaml.safe_dump(rep, sort_keys=False, width=110))
    if not rep["complete"]:
        return 2
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
