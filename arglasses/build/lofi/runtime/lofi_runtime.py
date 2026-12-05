#!/usr/bin/env python3
"""LoFi runtime (B-11, gateway half): replay a session through the assistant engine and show every Alert on the G2.

    python3 build/lofi/runtime/lofi_runtime.py --replay s.jsonl --backend mock --out DIR --dry-run
    python3 build/lofi/runtime/lofi_runtime.py --replay s.jsonl --backend gateway \
        --gateway-url http://127.0.0.1:8765 --gateway-config ~/men-g2-ble-gateway/config/gateway.yaml --out DIR
    python3 build/lofi/runtime/lofi_runtime.py --replay s.jsonl --backend console --out DIR
    python3 build/lofi/runtime/lofi_runtime.py --live --config build/lofi/live/config.example.yaml --out DIR
    python3 build/lofi/runtime/lofi_runtime.py --live --config CFG --frames FRAMES_DIR --inputs in.jsonl --out DIR

--live runs the live catch loop (build/lofi/live/loop.py: camera, OCR, 2D codes and the cloud checks through
assistant.live.AttributedSource to the engine and the display; its docstring lists what it writes). Its settings come
from the --config YAML (build/lofi/live/config.example.yaml); --frames replaces the camera with recorded frames,
--inputs adds scripted voice / switch inputs and --dry-run forces the in-process mock gateway. --replay and --live
exclude each other; everything below describes --replay, which is unchanged.

The session file is what `python3 -m assistant.session --export ...` writes (or a recorded session in the same
format). The loop is assistant.session.run itself, driven through an engine proxy that hands each Alert to the
display the moment the engine emits it, so the Alerts, their order and their count are exactly those of
assistant.session.run on the same observations. Scripted inputs (--inputs, JSONL lines {"t": 12.0, "voice": "next"}
or {"t": 30.0, "switch": "press"}) are mapped to step_start observations from the engine's position when they are
reached, as live voice or foot-switch input would be.

Output (only to --out or $ARGLASSES_OUT; never into the repository or a measurements/ directory). Every file begins
with the line DRYRUN: this CLI only replays, and a replay is not a measurement (CYCLE.md "Dry runs are not
measurements").
- session.jsonl  header (started_unix, procedure, design, runtime provenance, backend, queue interval), obs, alerts
- cues.jsonl     one record per POST: engine t; wall times of the render call, the enqueue, the POST send (first and
                 final attempt) and the HTTP response; the spacing wait; the response (accepted, queued); the queue
                 interval; the exact text; the Alerts on screen, merged and dropped; guard events
- events.jsonl   guard replacements, held ALERT/ASK blocks dropped from a screen, failed posts, engine hand-offs over
                 budget, input commands
- frames.csv     head-camera frame-log index: frame id, engine capture time, and a NOMINAL wall time started_unix + t
                 (a replay has no capture clock, so t_cap_unix_nominal is on a different time base from the cue wall
                 times; never join frames to cues on it); a dry run writes no images
- mock_gateway.jsonl  every request the in-process mock received (mock backend only)
The wall times are this host's software overhead to an HTTP reply, never a display or G2 latency.

Provenance. build/ is git-ignored at the repository root (.gitignore `build/`), so `git rev-parse HEAD` does not
identify this code. The header carries runtime_tracked (is lofi_runtime.py in git?), runtime_sha256 (sha256 over the
bytes of runtime/lofi_*.py in sorted order) and runtime_commit ('HEAD <sha> (runtime untracked)' when untracked).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARGLASSES = HERE.parents[2]
for _p in (str(ARGLASSES), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from assistant.engine import Engine  # noqa: E402
from assistant.events import Alert, Obs  # noqa: E402
from assistant.perception.base import Source  # noqa: E402
from assistant.procedure import load_all  # noqa: E402
from assistant.session import run as session_run  # noqa: E402

from lofi_cue_inputs import CommandMapper, InputItem, load_inputs  # noqa: E402
from lofi_cue_render import CHARS_PER_LINE, MAX_LINES, MAX_POST_BYTES, CueRenderer  # noqa: E402
from lofi_dryrun_io import DRYRUN, LineWriter, OutDirError, resolve_out, write_csv  # noqa: E402
from lofi_g2_gateway import (DEFAULT_URL, ENGINE_BUDGET_S, ConsoleBackend, CueDispatcher,  # noqa: E402
                             GatewayBackend, read_queue_interval)

DESIGN = "lofi"
TICK_S = 0.5  # assistant.session.run's default tick
FRAME_LOG_FPS = 1.0  # research/pilot-protocol.md 5.1: a frame at every object or value observation, 1 fps otherwise
NOTE = ("DRYRUN replay. Wall times are this host's software overhead to an HTTP reply; they are not display latency "
        "and never a G2 latency. queued=true means the gateway enqueued the text, not that it was drawn.")


def git_commit() -> str:
    try:
        r = subprocess.run(["git", "-C", str(ARGLASSES), "rev-parse", "HEAD"], capture_output=True, text=True,
                           timeout=5)
        return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def runtime_tracked() -> bool | None:
    """True if lofi_runtime.py is in git, False if not (build/ is git-ignored), None if git is unavailable."""
    try:
        r = subprocess.run(["git", "-C", str(ARGLASSES), "ls-files", "--error-unmatch",
                            str(Path(__file__).resolve().relative_to(ARGLASSES))], capture_output=True, text=True,
                           timeout=5)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def code_sha256(paths) -> str:
    """sha256 over the bytes of `paths` in sorted order: names the exact code that ran, tracked or not."""
    h = hashlib.sha256()
    for p in sorted(Path(x) for x in paths):
        h.update(p.name.encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def provenance() -> dict:
    tracked = runtime_tracked()
    head = git_commit()
    commit = head if tracked else (f"HEAD {head} (runtime untracked)" if tracked is False else head)
    return {"runtime_commit": commit, "runtime_tracked": tracked,
            "runtime_sha256": code_sha256(HERE.glob("lofi_*.py"))}


def read_session_file(path) -> tuple[dict, list[Obs], list[Alert], list[dict]]:
    """assistant.perception.read_session, also accepting this runtime's own DRYRUN-headed session.jsonl."""
    header, obs, alerts, truth = {}, [], [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip() == DRYRUN:
            continue
        d = json.loads(line)
        typ = d.pop("type")
        if typ == "header":
            header = d
        elif typ == "obs":
            obs.append(Obs(**d))
        elif typ == "alert":
            d["type"] = d.pop("alert_type")
            alerts.append(Alert(**d))
        elif typ == "truth":
            truth.append(d)
    obs.sort(key=lambda o: o.t)
    return header, obs, alerts, truth


def lofi_policy():
    from assistant.sim.run import policy_for
    from calc.params import load_params
    return policy_for(load_params(DESIGN))


class DisplayingEngine:
    """Engine proxy for assistant.session.run: every Alert goes to the dispatcher as soon as the engine emits it."""

    def __init__(self, engine: Engine, dispatcher: CueDispatcher):
        self.engine, self.dispatcher = engine, dispatcher

    @property
    def cur(self) -> int:
        return self.engine.cur

    @property
    def p(self):
        return self.engine.p

    def _show(self, alerts):
        for a in alerts:
            self.dispatcher.submit(a)
        return alerts

    def observe(self, o: Obs):
        return self._show(self.engine.observe(o))

    def tick(self, t: float):
        return self._show(self.engine.tick(t))


class ReplaySource(Source):
    """Session observations merged with scripted inputs, in time order (an observation first at equal t)."""
    name = "replay"

    def __init__(self, obs, inputs, engine, mapper: CommandMapper, dispatcher, log, speed: float = 0.0):
        self.items = sorted([(o.t, 0, o) for o in obs] + [(i.t, 1, i) for i in inputs], key=lambda x: (x[0], x[1]))
        self.engine, self.mapper, self.dispatcher, self.log = engine, mapper, dispatcher, log
        self.speed = speed
        self.injected: list[Obs] = []
        self._t = 0.0

    def __iter__(self):
        wall0 = time.time()
        for t, _, item in self.items:
            if self.speed > 0:
                wait = wall0 + t / self.speed - time.time()
                if wait > 0:
                    time.sleep(wait)
            self._t = t
            if isinstance(item, Obs):
                yield item
                continue
            o = self._map(item)
            if o is not None:
                self.injected.append(o)
                yield o

    def _map(self, item: InputItem) -> Obs | None:
        cur = self.engine.cur
        if item.channel == "voice":
            from lofi_cue_inputs import Utterance
            cmd, o = self.mapper.voice(Utterance(item.t, item.text, 1.0, item.t_cap), cur)
        else:
            cmd, o = "next", self.mapper.switch(cur, item.t, item.t_cap)
        self.log({"event": "input", "t": item.t, "channel": item.channel, "text": item.text, "command": cmd,
                  "engine_cur": cur, "obs_step": o.step if o else None})
        if cmd in ("repeat", "back"):
            self.dispatcher.command(cmd)
        return o

    def now(self) -> float:
        return self._t


def frame_rows(obs, started_unix: float, end_t: float, fps: float = FRAME_LOG_FPS) -> list[list]:
    """Head-camera frame-log index for a replay: one frame per object or value observation (at its capture time)
    and `fps` periodic frames; image is always 'none (dry run)'."""
    rows = []
    for o in obs:
        if o.kind in ("object", "value"):
            tc = o.t_cap if o.t_cap is not None else o.t
            rows.append((float(tc), f"obs:{o.kind}:{o.step}"))
    if fps > 0:
        k = 0
        while k / fps <= end_t:
            rows.append((k / fps, "periodic"))
            k += 1
    rows.sort(key=lambda r: r[0])
    return [[i, round(t, 3), round(started_unix + t, 3), reason, "none (dry run)"] for i, (t, reason) in
            enumerate(rows)]


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi runtime: replay a session through the engine to a G2 display "
                                             "backend (every output file begins with DRYRUN), or run the live "
                                             "catch loop (--live; only a run on the camera and the real gateway "
                                             "writes files without DRYRUN)")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--replay", help="session JSONL (python3 -m assistant.session --export ...)")
    mode.add_argument("--live", action="store_true", help="run the live catch loop (build/lofi/live/loop.py)")
    ap.add_argument("--config", help="--live: run config YAML (build/lofi/live/config.example.yaml)")
    ap.add_argument("--frames", help="--live: recorded frames directory (frames.jsonl) instead of the camera")
    ap.add_argument("--backend", choices=["mock", "gateway", "console"], default="mock",
                    help="--replay display backend (--live reads gateway.backend from --config)")
    ap.add_argument("--gateway-url", default=DEFAULT_URL)
    ap.add_argument("--gateway-config", help="the gateway's config YAML, to log ble.text_queue_interval_ms")
    ap.add_argument("--min-spacing-ms", type=float, help="override the POST spacing (gateway default: 2 x interval)")
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT)")
    ap.add_argument("--dry-run", action="store_true", help="use the in-process mock gateway whatever --backend says")
    ap.add_argument("--inputs", help="scripted voice/switch inputs (JSONL)")
    ap.add_argument("--speed", type=float, default=0.0, help="0 = as fast as possible, 1 = real time")
    ap.add_argument("--frame-log-fps", type=float, default=FRAME_LOG_FPS)
    ap.add_argument("--tick-s", type=float, default=TICK_S)
    return ap


def replay(a) -> dict:
    out = resolve_out(a.out)
    header_in, obs, _, truth = read_session_file(a.replay)
    procs = {p.id: p for p in load_all()}
    pid = header_in.get("procedure")
    if pid not in procs:
        raise SystemExit(f"unknown procedure {pid!r} in {a.replay}; have {sorted(procs)}")
    proc = procs[pid]
    inputs = load_inputs(a.inputs) if a.inputs else []

    backend_name = "mock" if a.dry_run else a.backend
    mock = None
    if backend_name == "mock":
        from lofi_mock_gateway import MockGateway
        mock = MockGateway().start()
        backend = GatewayBackend(mock.url, name="mock", queue_interval_ms="unknown",
                                 min_spacing_s=(a.min_spacing_ms or 0.0) / 1000.0)
    elif backend_name == "gateway":
        qi = read_queue_interval(a.gateway_config)
        spacing = None if a.min_spacing_ms is None else a.min_spacing_ms / 1000.0
        backend = GatewayBackend(a.gateway_url, name="gateway", queue_interval_ms=qi, min_spacing_s=spacing)
    else:
        backend = ConsoleBackend()

    started_unix = round(time.time(), 3)
    header = {"type": "header", "procedure": proc.id, "design": DESIGN, "started_unix": started_unix,
              "started": dt.datetime.fromtimestamp(started_unix).isoformat(timespec="milliseconds"),
              "runtime": "build/lofi/runtime/lofi_runtime.py", **provenance(),
              "backend": backend.name, "gateway_url": mock.url if mock else (
                  a.gateway_url if backend_name == "gateway" else None),
              "queue_interval_ms": backend.queue_interval_ms, "min_spacing_ms": round(backend.min_spacing_s * 1e3, 3),
              "engine_budget_ms": ENGINE_BUDGET_S * 1e3, "limits": {"max_lines": MAX_LINES,
                                                                    "chars_per_line": CHARS_PER_LINE,
                                                                    "max_post_bytes": MAX_POST_BYTES},
              "replay_of": str(a.replay), "source_header": header_in, "dryrun": True, "note": NOTE}
    if a.dry_run and a.backend != "mock":
        header["note"] += f" --dry-run replaced the {a.backend} backend with the in-process mock."

    cues_w = LineWriter(out / "cues.jsonl")
    events_w = LineWriter(out / "events.jsonl")
    cues_w.json(header)
    events_w.json(header)
    dispatcher = CueDispatcher(backend, CueRenderer(), on_record=lambda r: cues_w.json(r.as_dict()),
                               on_event=events_w.json)
    engine = Engine(proc, lofi_policy())
    proxy = DisplayingEngine(engine, dispatcher)
    mapper = CommandMapper(proc)
    source = ReplaySource(obs, inputs, engine, mapper, dispatcher, dispatcher.on_event, a.speed)
    try:
        alerts = session_run(proxy, source, a.tick_s)
    finally:
        finished = dispatcher.close()
        if mock is not None:
            mock.stop()
        cues_w.close()
        events_w.close()

    all_obs = sorted(list(obs) + source.injected, key=lambda o: o.t)
    with LineWriter(out / "session.jsonl") as w:
        w.json(header)
        for o in all_obs:
            w.json({"type": "obs", **asdict(o)})
        for al in alerts:
            d = asdict(al)
            d["alert_type"] = d.pop("type")
            w.json({"type": "alert", **d})
        for tr in truth:
            w.json({"type": "truth", **tr})
    end_t = (all_obs[-1].t if all_obs else 0.0) + 30.0
    write_csv(out / "frames.csv", ["frame_id", "t_cap_engine_s", "t_cap_unix_nominal", "reason", "image"],
              frame_rows(all_obs, started_unix, end_t, a.frame_log_fps))
    files = ["session.jsonl", "cues.jsonl", "events.jsonl", "frames.csv"]
    if mock is not None:
        mock.write_log(out / "mock_gateway.jsonl")
        files.append("mock_gateway.jsonl")

    recs = sorted(dispatcher.records, key=lambda r: r.seq)
    alert_recs = [r for r in recs if r.kind == "alert"]
    # an ALERT/ASK whose screen the next POST of the same engine instant replaced without it (renderer docstring)
    replaced = sum(1 for a, b in zip(alert_recs, alert_recs[1:])
                   if a.level in ("ALERT", "ASK") and b.t == a.t and a.seq not in b.shown)
    return {"out": str(out), "files": files, "procedure": proc.id, "backend": backend.name,
            "observations": len(all_obs), "alerts": len(alerts), "posts": len(recs),
            "accepted": sum(r.accepted for r in recs), "alert_posts": len(alert_recs),
            "guard_events": sum(len(r.guard) for r in recs), "sender_finished": finished,
            "held_block_drops": sum(len(r.dropped) for r in recs), "replaced_same_instant": replaced,
            "queue_interval_ms": backend.queue_interval_ms, "mock_requests": len(mock.requests) if mock else None}


def live(a) -> int:
    """--live: the live catch loop (build/lofi/live/loop.py run_from_args)."""
    lofi = str(HERE.parent)
    if lofi not in sys.path:
        sys.path.insert(0, lofi)
    from live.loop import run_from_args
    return run_from_args(a)


def main(argv=None) -> int:
    ap = build_parser()
    a = ap.parse_args(argv)
    if a.live:
        if not a.config:
            print("lofi_runtime: --live needs --config <yaml> (build/lofi/live/config.example.yaml)", file=sys.stderr)
            return 2
        try:
            return live(a)
        except OutDirError as e:
            print(f"lofi_runtime: {e}", file=sys.stderr)
            return 2
    try:
        s = replay(a)
    except OutDirError as e:
        print(f"lofi_runtime: {e}", file=sys.stderr)
        return 2
    print(f"DRYRUN replay of {s['procedure']} via {s['backend']}: {s['observations']} observations, "
          f"{s['alerts']} alerts, {s['posts']} posts ({s['accepted']} accepted), {s['guard_events']} guard events, "
          f"{s['held_block_drops']} held-block drops ({s['replaced_same_instant']} ALERT/ASK replaced at the same "
          f"instant); queue interval {s['queue_interval_ms']}")
    print(f"wrote {', '.join(s['files'])} in {s['out']}")
    ok = s["sender_finished"] and s["accepted"] == s["posts"]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
