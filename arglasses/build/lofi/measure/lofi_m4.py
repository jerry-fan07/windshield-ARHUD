#!/usr/bin/env python3
"""LoFi M4 (design.md section 8): the decide step, "engine step plus string compare on the Pi, 10,000 events", which
backs latency.fast.decide (designs/lofi/params.yaml, v 5 ms, ASSUMED: "replace with M4").

    python3 build/lofi/measure/lofi_m4.py --out DIR                          # export WL-1 (seed 3) and time it
    python3 build/lofi/measure/lofi_m4.py --out DIR --session s.jsonl [...]  # time exported or recorded sessions
    python3 build/lofi/measure/lofi_m4.py --out DIR --unit-id <Pi serial> --by <initials>   # on the Pi 5

Events. A session is the JSONL `python3 -m assistant.session --export <proc> --design lofi` writes (or the runtime's
DRYRUN session.jsonl). Its observations are replayed through assistant.engine.Engine with the LoFi policy
(assistant.sim.run.policy_for(designs/lofi/params.yaml)), driven the way assistant.session.run drives it: timer
ticks every 0.5 s up to each observation, then observe(). Passes repeat with a fresh engine until at least
--min-events (10,000, design.md M4) observations are timed.

What one event's time covers, from time.perf_counter_ns() before to after: the string compare, i.e. the design's label
matcher (designs/lofi/params.yaml ai.policy.label_matcher, `exact`; assistant/live/match.py match()) applied to the
read label of an object observation against its step's expected label, and Engine.observe(o), the policy step. Timer
ticks between observations are timed separately and reported, not in the readings. OCR and capture are not in it
(they are other latency.fast leaves).

DRYRUN rule (the lofi_bringup rule): the record is real only with --unit-id on a Raspberry Pi 5, no --dry-run and at
least 10,000 events. The replayed session is simulated input (its file begins with DRYRUN when this tool exports it);
the measured quantity is this host's compute time per event, so the input's DRYRUN line does not by itself make the
record DRYRUN. Output goes to --out or $ARGLASSES_OUT only.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lofi_measure_common import (ARGLASSES, DRYRUN, INSTRUMENT_PI5, HarnessError, OutDirError,  # noqa: E402
                                 dry_reasons, host_is_pi5, median, p95, read_text_skip_dryrun, record_comment,
                                 record_with_readings, resolve_out, stamp, summary_ms, write_record)

TOOL = "lofi_m4.py"
METHOD = "M4"
EVENTS_MIN = 10000  # design.md section 8 row M4: "10,000 events"
TICK_S = 0.5  # assistant.session.run's default tick
DEFAULT_EXPORT = ("WL-1",)
DEFAULT_SEED = 3  # the build/lofi/README.md example session
BACKS = "latency.fast.decide"


def read_session(path):
    """(header, [Obs]) from a session JSONL, skipping a DRYRUN first line. The line format is
    assistant/perception/jsonl.py write_session (the same reader logic as build/lofi/runtime/lofi_runtime.py
    read_session_file, copied here so the timer does not import the runtime)."""
    from assistant.events import Obs
    header, obs = {}, []
    for line in read_text_skip_dryrun(path).splitlines():
        if not line.strip() or line.strip() == DRYRUN:
            continue
        d = json.loads(line)
        typ = d.pop("type", None)
        if typ == "header":
            header = d
        elif typ == "obs":
            obs.append(Obs(**d))
    obs.sort(key=lambda o: o.t)
    return header, obs


def export_session(out: Path, proc: str, seed: int, inject: list[str]) -> Path:
    """`python3 -m assistant.session --export` into out, then mark the file DRYRUN (it is simulator output)."""
    path = out / f"m4_session_{proc}_s{seed}.jsonl"
    cmd = [sys.executable, "-m", "assistant.session", "--export", proc, "--design", "lofi", "--seed", str(seed),
           "--out", str(path)]
    for e in inject:
        cmd += ["--inject", e]
    r = subprocess.run(cmd, cwd=str(ARGLASSES), capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not path.exists():
        raise HarnessError(f"session export failed ({r.returncode}): {(r.stderr or r.stdout)[-400:]}")
    path.write_text(DRYRUN + "\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
    return path


def lofi_policy_and_matcher():
    from assistant.sim.run import policy_for
    from calc.params import load_params
    params = load_params("lofi")
    pol = ((params.raw.get("ai") or {}).get("policy") or {})
    m = pol.get("label_matcher")
    m = m.get("v") if isinstance(m, dict) else m
    return policy_for(params), (m or "exact")


def time_decide(proc, policy, obs, min_events: int = EVENTS_MIN, matcher: str = "exact",
                tick_s: float = TICK_S) -> dict:
    """Per-event ms of (label match + Engine.observe), repeated over fresh engines until min_events are timed."""
    from assistant.engine import Engine
    from assistant.live.match import match
    if not obs:
        raise HarnessError("the session has no observations")
    labels = {}
    for st in proc.steps:
        if st.object and st.object.get("label") is not None:
            labels[st.id] = (str(st.object.get("label")), str(st.object.get("lookalike") or ""))
    ev_ms, tick_ms, passes, n_alerts, n_compares = [], [], 0, 0, 0
    pc = time.perf_counter_ns
    while len(ev_ms) < min_events:
        eng = Engine(proc, policy)
        t_tick = 0.0
        for o in obs:
            while t_tick <= o.t:
                t0 = pc()
                n_alerts += len(eng.tick(t_tick))
                tick_ms.append((pc() - t0) / 1e6)
                t_tick += tick_s
            exp = labels.get(o.step) if o.kind == "object" else None
            read = str(o.data.get("label") or "") if exp else ""
            t0 = pc()
            if exp:
                match(read, exp[0], exp[1], matcher)
            al = eng.observe(o)
            t1 = pc()
            ev_ms.append((t1 - t0) / 1e6)
            n_alerts += len(al)
            n_compares += 1 if exp else 0
        passes += 1
    return {"event_ms": ev_ms, "tick_ms": tick_ms, "passes": passes, "alerts": n_alerts, "compares": n_compares}


def cmd(a) -> int:
    out = resolve_out(a.out)
    from assistant.procedure import load_all
    procs = {p.id: p for p in load_all()}
    sessions = [Path(s) for s in a.session] if a.session else [
        export_session(out, p, a.seed, a.inject) for p in (a.export or DEFAULT_EXPORT)]
    policy, design_matcher = lofi_policy_and_matcher()
    matcher = a.matcher or design_matcher
    per = max(1, -(-a.min_events // len(sessions)))  # ceil: each session gets an equal share
    all_ms, ticks, info = [], [], []
    for s in sessions:
        header, obs = read_session(s)
        pid = header.get("procedure")
        if pid not in procs:
            raise HarnessError(f"{s.name}: unknown procedure {pid!r}")
        r = time_decide(procs[pid], policy, obs, per, matcher)
        all_ms += r["event_ms"]
        ticks += r["tick_ms"]
        info.append({"file": s.name, "procedure": pid, "observations": len(obs), "passes": r["passes"],
                     "events": len(r["event_ms"]), "compares": r["compares"], "alerts": r["alerts"]})
    pi5 = host_is_pi5()
    off = [] if len(all_ms) >= EVENTS_MIN else [f"{len(all_ms)} events < {EVENTS_MIN} (design.md M4)"]
    why = dry_reasons(dry_run=a.dry_run, unit_id=a.unit_id, need_pi5=True, pi5=pi5, off_protocol=off)
    dry = bool(why)
    sm = summary_ms(all_ms)
    value = round(p95(all_ms) if a.stat == "p95" else median(all_ms), 6)
    rec, _ = record_with_readings(
        out, "m4_decide", all_ms, dry, rec_id=f"lofi-m4-{stamp()}", value=value, unit="ms", stat=a.stat,
        method=METHOD, backs=a.backs or BACKS, unit_id=a.unit_id, instrument=a.instrument or INSTRUMENT_PI5, by=a.by,
        tool=TOOL,
        extra={"measures": "per observation: label matcher (string compare) + assistant Engine.observe (policy step), "
                           "time.perf_counter_ns; timer ticks reported separately",
               "summary_ms": sm, "tick_ms": summary_ms(ticks), "matcher": matcher,
               "matcher_src": "designs/lofi/params.yaml ai.policy.label_matcher" if not a.matcher else "--matcher",
               "policy": "assistant.sim.run.policy_for(designs/lofi/params.yaml)", "sessions": info,
               "host": {"python": platform.python_version(), "machine": platform.machine(), "pi5": pi5},
               "dryrun_reason": why or None})
    path = write_record(out / "m4_record.yaml", rec, dry, record_comment(TOOL, why))
    tag = "DRYRUN " if dry else ""
    print(f"{tag}M4 decide step ({matcher} matcher + Engine.observe): {sm['n']} events from {len(sessions)} "
          f"session(s); median {sm['median']} ms, p95 {sm['p95']} ms, max {sm['max']} ms")
    print(f"  timer ticks (not in the readings): {summary_ms(ticks)}")
    if why:
        print(f"  record stays DRYRUN: {'; '.join(why)}")
    print(f"wrote {path}" + (" (first line DRYRUN)" if dry else ""))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi M4: engine step plus string compare, per event")
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never the repository")
    ap.add_argument("--session", nargs="+", help="session JSONL file(s) to replay")
    ap.add_argument("--export", nargs="+", metavar="PROCEDURE_ID", help="procedures to export (default WL-1)")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--inject", action="append", default=[], help="error id to inject in the export")
    ap.add_argument("--min-events", type=int, default=EVENTS_MIN)
    ap.add_argument("--matcher", choices=["exact", "norm", "lev1", "aware"],
                    help="override the design's ai.policy.label_matcher")
    ap.add_argument("--stat", choices=["p95", "median"], default="p95")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--unit-id")
    ap.add_argument("--instrument")
    ap.add_argument("--by")
    ap.add_argument("--backs")
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return cmd(a)
    except (OutDirError, HarnessError) as e:
        print(f"lofi_m4: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
