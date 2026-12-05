#!/usr/bin/env python3
"""LoFi M4 (design.md section 8): the decide step, "engine step plus string compare on the Pi, 10,000 events", which
backs latency.fast.decide (designs/lofi/params.yaml, v 5 ms, ASSUMED: "string compare and policy step in Python on the
Pi; replace with M4").

    python3 build/lofi/measure/lofi_m4.py --out DIR                          # export WL-1 seeds 3..12 and time them
    python3 build/lofi/measure/lofi_m4.py --out DIR --session s.jsonl [...]  # time exported or recorded sessions
    python3 build/lofi/measure/lofi_m4.py --out DIR --unit-id <Pi serial> --by <initials>   # on the Pi 5

Events. A session is the JSONL `python3 -m assistant.session --export <proc> --design lofi` writes (or the runtime's
DRYRUN session.jsonl). By default the tool exports --seeds distinct sessions (seeds --seed ..). Their observations are
replayed through assistant.engine.Engine with the LoFi policy (assistant.sim.run.policy_for(designs/lofi/params.yaml)),
driven the way assistant.session.run drives it: timer ticks every 0.5 s up to each observation, then observe(). Passes
over all sessions repeat, each with a fresh engine and renderer, until at least --min-events (10,000, design.md M4)
cue events are timed. The record says how many passes and distinct observations that took (compute time per event
is what is measured; the repeats reuse warm caches, which the runtime's own loop also does).

What one event's time covers, from time.perf_counter_ns() before to after, i.e. the engine thread's work from a read
observation to a cue ready to POST (M1's start):
- the string compare: the design's label matcher (designs/lofi/params.yaml ai.policy.label_matcher, `exact`;
  assistant/live/match.py match()) on the read label of an object observation against its step's expected label;
- Engine.observe(o), the policy step;
- for each alert it returns, CueRenderer.render (build/lofi/runtime/lofi_cue_render.py), which runs assistant.guard's
  check on the text: the runtime does this on the engine thread before enqueueing (lofi_g2_gateway.py
  CueDispatcher.submit), and no other latency.fast leaf holds it.
The readings are the cue events: observations that returned at least one alert (the fast path's decide is the
observation that emits a cue). Every observation, and the object (label) observations alone, are reported in the
record's extra (all_events_ms, object_events_ms). Timer ticks (with the rendering of their alerts) are timed
separately, in the first pass only.
OCR and capture are not in it (they are other latency.fast leaves).

DRYRUN rule (the lofi_bringup rule): the record is real only with --unit-id and --by on a Raspberry Pi 5, no --dry-run
and at least 10,000 cue events. The replayed sessions are simulated input (each file begins with DRYRUN when this tool
exports it, and the record lists each input's provenance); the measured quantity is this host's compute time per event,
so the input's DRYRUN line does not by itself make the record DRYRUN (an open question for the integrator: CYCLE.md
says every file a replay writes begins with DRYRUN). Output goes to --out or $ARGLASSES_OUT only.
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
                                 dry_reasons, host_is_pi5, input_is_dryrun, median, p95, read_text_skip_dryrun,
                                 record_comment, record_with_readings, resolve_out, stamp, summary_ms, write_record)

TOOL = "lofi_m4.py"
METHOD = "M4"
EVENTS_MIN = 10000  # design.md section 8 row M4: "10,000 events"
TICK_S = 0.5  # assistant.session.run's default tick
DEFAULT_EXPORT = ("WL-1",)
DEFAULT_SEED = 3  # the build/lofi/README.md example session
DEFAULT_SEEDS = 10  # tool setting: distinct exported sessions per procedure (seeds DEFAULT_SEED ..), about 0.4 s each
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


def _labels(proc) -> dict:
    out = {}
    for st in proc.steps:
        if st.object and st.object.get("label") is not None:
            out[st.id] = (str(st.object.get("label")), str(st.object.get("lookalike") or ""))
    return out


def time_decide(sessions, policy, min_events: int = EVENTS_MIN, matcher: str = "exact",
                tick_s: float = TICK_S, renderer_factory=None) -> dict:
    """sessions: [(proc, obs)]. Per observation, the ms of (label match + Engine.observe + render of each alert).
    Passes over all sessions repeat, each session with a fresh engine and renderer, until min_events cue events (an
    observation that returned an alert) are timed."""
    from assistant.engine import Engine
    from assistant.live.match import match
    if renderer_factory is None:
        from lofi_cue_render import CueRenderer as renderer_factory
    if not sessions or not any(obs for _, obs in sessions):
        raise HarnessError("the sessions have no observations")
    prepared = [(proc, obs, _labels(proc)) for proc, obs in sessions]
    cue_ms, obj_ms, all_ms, tick_ms = [], [], [], []
    per = [{"passes": 0, "events": 0, "compares": 0, "cue_events": 0, "alerts": 0} for _ in prepared]
    passes = 0
    pc = time.perf_counter_ns
    while len(cue_ms) < min_events:
        for i, (proc, obs, labels) in enumerate(prepared):
            eng, rend = Engine(proc, policy), renderer_factory()
            t_tick = 0.0
            for o in obs:
                while t_tick <= o.t:
                    t0 = pc()
                    for x in eng.tick(t_tick):
                        rend.render(x)
                        per[i]["alerts"] += 1
                    if passes == 0:  # ticks are reported from the first pass only (thousands per session)
                        tick_ms.append((pc() - t0) / 1e6)
                    t_tick += tick_s
                exp = labels.get(o.step) if o.kind == "object" else None
                read = str(o.data.get("label") or "") if exp else ""
                t0 = pc()
                if exp:
                    match(read, exp[0], exp[1], matcher)
                al = eng.observe(o)
                for x in al:
                    rend.render(x)
                ms = (pc() - t0) / 1e6
                all_ms.append(ms)
                per[i]["events"] += 1
                per[i]["alerts"] += len(al)
                if exp:
                    obj_ms.append(ms)
                    per[i]["compares"] += 1
                if al:
                    cue_ms.append(ms)
                    per[i]["cue_events"] += 1
            per[i]["passes"] += 1
        passes += 1
        if not cue_ms:
            raise HarnessError("no observation in the sessions emitted a cue: nothing to time (export with --inject)")
    return {"cue_ms": cue_ms, "object_ms": obj_ms, "event_ms": all_ms, "tick_ms": tick_ms, "passes": passes,
            "per_session": per}


def cmd(a) -> int:
    out = resolve_out(a.out)
    from assistant.procedure import load_all
    procs = {p.id: p for p in load_all()}
    sessions = [Path(s) for s in a.session] if a.session else [
        export_session(out, p, a.seed + k, a.inject) for p in (a.export or DEFAULT_EXPORT) for k in range(a.seeds)]
    policy, design_matcher = lofi_policy_and_matcher()
    matcher = a.matcher or design_matcher
    loaded = []
    for s in sessions:
        header, obs = read_session(s)
        pid = header.get("procedure")
        if pid not in procs:
            raise HarnessError(f"{s.name}: unknown procedure {pid!r}")
        loaded.append((s, pid, procs[pid], obs))
    r = time_decide([(pr, obs) for _, _, pr, obs in loaded], policy, a.min_events, matcher)
    info = []
    for (s, pid, _, obs), ps in zip(loaded, r["per_session"]):
        info.append({"file": s.name, "procedure": pid, "observations": len(obs), **ps,
                     "input_provenance": ("simulated: assistant.session --export (file begins DRYRUN)"
                                          if input_is_dryrun(s) else "a session file without a DRYRUN line")})
    readings = r["cue_ms"]
    pi5 = host_is_pi5()
    off = [] if len(readings) >= EVENTS_MIN else [f"{len(readings)} cue events < {EVENTS_MIN} (design.md M4)"]
    why = dry_reasons(dry_run=a.dry_run, unit_id=a.unit_id, need_pi5=True, pi5=pi5, off_protocol=off,
                      need_by=True, by=a.by)
    dry = bool(why)
    sm = summary_ms(readings)
    value = round(p95(readings) if a.stat == "p95" else median(readings), 6)
    first_pass = sum(x["cue_events"] // max(1, x["passes"]) for x in r["per_session"])
    rec, _ = record_with_readings(
        out, "m4_decide", readings, dry, rec_id=f"lofi-m4-{stamp()}", value=value, unit="ms", stat=a.stat,
        method=METHOD, backs=a.backs or BACKS, unit_id=a.unit_id, instrument=a.instrument or INSTRUMENT_PI5, by=a.by,
        tool=TOOL, date=a.date or None, date_kind="given (--date)" if a.date else "capture (this run: compute time)",
        extra={"measures": "per cue event (an observation that returned an alert): label matcher (string compare, "
                           "object observations) + assistant Engine.observe (policy step) + CueRenderer.render of each "
                           "alert (with assistant.guard's check), time.perf_counter_ns; the engine thread's work up to "
                           "the POST where M1 starts",
               "summary_ms": sm, "all_events_ms": summary_ms(r["event_ms"]),
               "object_events_ms": summary_ms(r["object_ms"]), "tick_ms": summary_ms(r["tick_ms"]),
               "matcher": matcher,
               "matcher_src": "designs/lofi/params.yaml ai.policy.label_matcher" if not a.matcher else "--matcher",
               "policy": "assistant.sim.run.policy_for(designs/lofi/params.yaml)", "sessions": info,
               "passes": r["passes"], "distinct_observations": sum(len(obs) for _, _, _, obs in loaded),
               "distinct_cue_events": first_pass,
               "host": {"python": platform.python_version(), "machine": platform.machine(), "pi5": pi5},
               "dryrun_reason": why or None})
    path = write_record(out / "m4_record.yaml", rec, dry, record_comment(TOOL, why))
    tag = "DRYRUN " if dry else ""
    print(f"{tag}M4 decide step ({matcher} matcher + Engine.observe + render): {sm['n']} cue events from "
          f"{len(sessions)} session(s), {r['passes']} pass(es); median {sm['median']} ms, p95 {sm['p95']} ms, "
          f"max {sm['max']} ms")
    print(f"  every observation: {summary_ms(r['event_ms'])}")
    print(f"  object (label) observations: {summary_ms(r['object_ms'])}")
    print(f"  timer ticks (not in the readings): {summary_ms(r['tick_ms'])}")
    if why:
        print(f"  record stays DRYRUN: {'; '.join(why)}")
    print(f"wrote {path}" + (" (first line DRYRUN)" if dry else ""))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi M4: engine step plus string compare, per event")
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never the repository")
    ap.add_argument("--session", nargs="+", help="session JSONL file(s) to replay")
    ap.add_argument("--export", nargs="+", metavar="PROCEDURE_ID", help="procedures to export (default WL-1)")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED, help="first export seed")
    ap.add_argument("--seeds", type=int, default=DEFAULT_SEEDS, help="distinct sessions to export per procedure")
    ap.add_argument("--inject", action="append", default=[], help="error id to inject in the export")
    ap.add_argument("--min-events", type=int, default=EVENTS_MIN, help="cue events to time (M4: 10000)")
    ap.add_argument("--matcher", choices=["exact", "norm", "lev1", "aware"],
                    help="override the design's ai.policy.label_matcher")
    ap.add_argument("--stat", choices=["p95", "median"], default="p95")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--unit-id")
    ap.add_argument("--instrument")
    ap.add_argument("--by", help="who ran it (a record without it stays DRYRUN)")
    ap.add_argument("--date", help="ISO date of the run (default today)")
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
