"""Replay the engine on CaptainCook4D's real step timelines and task graphs (unscored evidence; files written: DRYRUN).

    python3 -m assistant.replay.captaincook --fetch                       # clone the annotations into the cache
    python3 -m assistant.replay.captaincook --tier lofi --feed oracle --variant D
    python3 -m assistant.replay.captaincook --all --results assistant/replay/RESULTS.md

Corpus. github.com/CaptainCook4D/annotations (CORPUS_COMMIT below), cloned with `git clone --depth 1` into
$ARGLASSES_CACHE/captaincook4d, or ~/.cache/arglasses/captaincook4d when ARGLASSES_CACHE is unset. The clone is
untrusted data: this module parses its JSON and CSV files and nothing else. It never imports, executes or writes
anything from that path (assistant/tests/test_replay_captaincook.py checks the imports).

What is replayed (README.md gives the reasons and the deviations from the item spec):
  graphs      task_graphs/<activity name, lower case, no spaces>.json = {steps: {node: text}, edges: [[pred, succ]]};
              node 0 is START, the END node is the one whose text is END (not always the largest-but-one id).
  mapping     annotation step_id is a global step index, not a graph node id (they agree only for activity 1). Each
              global id is mapped once per activity to the graph node whose text equals its text in
              annotation_json/step_idx_description.json (exact string equality on the canonical id table, never on
              a recording's own description). A step the recipe repeats (4 ids match 2-3 nodes) maps its k-th
              occurrence in a recording, by start time, to the k-th of those nodes in the canonical order. An
              occurrence beyond the graph's count is left unmapped and counted.
  timelines   start_time / end_time in seconds from the start of the video; start = end = -1 means not performed.
  procedure   one in-memory assistant.procedure.Procedure per activity: one step per inner node (checks: 'step'
              only), verify = the node's inner DAG predecessors, one severity-3 error mode per step (the corpus gives
              no severities), setting lab_bench (ASSUMED: CaptainCook4D gives no kitchen noise level; only the voice
              channel reads it).
  variant L   the procedure in one canonical linear order: Kahn's algorithm, smallest global step id first (the
              corpus has no recipe order; ascending step id alone breaks DAG edges in every activity).
  variant D   the same steps, verify lists and severities, listed per recording in the order the person started them
              (performed steps by start time, then the rest in canonical order). The engine opens gates by list
              index, so each step_start opens exactly that step's own gate against its DAG predecessors: a DAG-aware
              gate emulated without editing assistant/engine.py. Its verify lists may name later list entries when
              the person broke the DAG, which is the case the gate exists to catch, so procedure.validate is run on
              the canonical (L) procedure only.
  feeds       oracle: step_start at each annotated start; step_seen at the annotated end (default) or start.
              design: per tier, from designs/<tier>/params.yaml through assistant/sim/perception.py read-only:
              voice "next" at each performed step's start with p = compliance x asr_ok, after VOICE_LATENCY_S; the
              step recogniser reports a performed step with p = recall at end + step_delay() + path latency;
              spurious recognitions at fp_per_min over the video's duration, each for a step within 2 of the step
              in progress (the latest started; perception.py assumes contiguous steps, real timelines have gaps
              and overlaps). One generator per recording, seeded from (seed, crc32(recording id)), shared by both
              variants and both tiers (common random numbers).
  scoring     normal recordings: every ASK and ALERT is false. Missing Step and Order Error tags: a tag is caught by
              an ASK or ALERT about its step (Order also: raised at its step's gate, or by recognising it) at or
              after the moment the error shows in the structure (Missing: the first start of a performed DAG
              successor; Order: the earliest start that inverts a DAG edge at the step, else the step's own start).
              An earlier alert cannot have seen the error (as in assistant/sim/run.py) and is counted as refused.
              Before commit: by that moment + commit_grace (assistant/sim/trace.py) of the step starting then.
              ASKs are counted as raised; the simulator's p_notice is not applied.
No parameter is tuned on this corpus. The one learned quantity (a linear order learned from executed orders, for
the G4 comparison only) is learned on one half of the participants and reported on the other half only.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import heapq
import json
import math
import os
import subprocess
import zlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import numpy as np
from scipy import stats

from calc.params import ROOT, load_params, load_requirements

from ..engine import Engine, Policy
from ..events import Alert, Obs
from ..procedure import ErrorMode, Procedure, Step, validate
from ..sim.perception import VOICE_LATENCY_S, Perception, poisson_quantile
from ..sim.run import policy_for
from ..sim.trace import commit_grace

CORPUS_URL = "https://github.com/CaptainCook4D/annotations"
CORPUS_COMMIT = "a8a920a3293c4db27099a20ddbe3a3a9be1283e3"  # remote HEAD on 2026-12-05, committed 2024-08-06
SEVERITY = 3  # item spec: severity 3 for every step unless the corpus says otherwise; it gives no severity
SETTING = "lab_bench"  # ASSUMED: no noise level is published for the CaptainCook4D kitchens (replace: a dBA log)
SEED = 7
TIERS = ("lofi", "hifi")
FEEDS = ("oracle", "design")
VARIANTS = ("L", "D")
# error_category_idx.json order. ENGINE_VIEW: what a task-graph replay can see; every other tag is "not visible to
# structure" (it needs a value, a timer, an object or a technique check that a recipe graph does not have).
TAGS = ("Preparation Error", "Measurement Error", "Order Error", "Timing Error", "Technique Error",
        "Temperature Error", "Missing Step", "Other")
ENGINE_VIEW = {"Missing Step": "omission", "Order Error": "wrong_order"}
SCORED_TAGS = ("Missing Step", "Order Error")
ANCHOR_ASKS_PER_H = 3.3  # item spec: a crude planner prototype, oracle feed, DAG-predecessor gates (no code kept)
_RANK = {"step_seen": 0, "step_start": 1}  # at equal times a completion report is read before the next start


# ---------------------------------------------------------------------------------------------------- corpus
def cache_dir() -> Path:
    base = os.environ.get("ARGLASSES_CACHE")
    return (Path(base) if base else Path.home() / ".cache" / "arglasses") / "captaincook4d"


def fetch(root: Path | None = None) -> Path:
    """Clone the annotations repo into the cache (outside the repository) unless it is already there."""
    root = Path(root or cache_dir())
    if not (root / "annotation_json" / "error_annotations.json").exists():
        root.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", CORPUS_URL, str(root)], check=True)
    return root


def corpus_commit(root: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def graph_file(name: str) -> str:
    return name.lower().replace(" ", "") + ".json"


def kahn(nodes, preds: dict, key) -> list[int]:
    """A topological order of `nodes`; among the nodes that are ready, the smallest key(node) goes first."""
    indeg = {n: len(preds[n]) for n in nodes}
    succs = defaultdict(list)
    for n in nodes:
        for p in preds[n]:
            succs[p].append(n)
    ready = [(key(n), n) for n in nodes if indeg[n] == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        _, n = heapq.heappop(ready)
        out.append(n)
        for s in succs[n]:
            indeg[s] -= 1
            if indeg[s] == 0:
                heapq.heappush(ready, (key(s), s))
    if len(out) != len(nodes):
        raise ValueError("task graph has a cycle")
    return out


@dataclass
class Graph:
    activity_id: int
    name: str
    nodes: dict[int, str]  # inner nodes (START and END removed): node id -> step text
    preds: dict[int, list[int]]  # inner DAG predecessors
    succs: dict[int, list[int]]  # inner DAG successors
    gid: dict[int, int | None]  # node -> smallest global step id with the same text (None: no such id)
    order: list[int] = field(default_factory=list)  # canonical linear order (variant L)

    def __post_init__(self):
        if not self.order:
            self.order = kahn(list(self.nodes), self.preds, lambda n: (math.inf if self.gid.get(n) is None
                                                                       else self.gid[n], n))

    @property
    def n_edges(self) -> int:
        return sum(len(v) for v in self.preds.values())


def parse_graph(d: dict, activity_id: int, name: str, id_text: dict[int, str], step_ids) -> Graph:
    steps = {int(k): str(v) for k, v in d["steps"].items()}
    start = next(k for k, v in steps.items() if v.strip().upper() == "START")
    end = next(k for k, v in steps.items() if v.strip().upper() == "END")
    inner = {k: v for k, v in steps.items() if k not in (start, end)}
    preds = {k: set() for k in inner}
    for a, b in d["edges"]:
        a, b = int(a), int(b)
        if a in inner and b in inner:
            preds[b].add(a)
    preds = {k: sorted(v) for k, v in preds.items()}
    succs = {k: sorted(n for n in inner if k in preds[n]) for k in inner}
    gid: dict[int, int | None] = {n: None for n in inner}
    for i in sorted(step_ids):
        for n, t in inner.items():
            if t == id_text.get(i) and gid[n] is None:
                gid[n] = i
    return Graph(activity_id, name, inner, preds, succs, gid)


@dataclass
class Entry:
    step_id: int  # global step index
    node: int | None  # graph node; None = unmapped (a repeat beyond the graph's count, or no node with its text)
    start: float | None  # None = not performed (start_time = end_time = -1 in the corpus)
    end: float | None
    tags: tuple[str, ...] = ()
    pos: int = 0  # position of the node in the canonical order: breaks ties between equal start times

    @property
    def timed(self) -> bool:
        return self.start is not None


@dataclass
class Recording:
    id: str
    activity_id: int
    is_error: bool
    entries: list[Entry]
    duration_s: float  # metadata/video_information.csv duration(sec)
    person_id: int | None  # video_information.csv; None where complete_step_annotations.json disagrees

    def timeline(self) -> list[Entry]:
        """Performed, mapped steps in the order they were started."""
        return sorted((e for e in self.entries if e.timed and e.node is not None),
                      key=lambda e: (e.start, e.pos, e.end))

    def by_node(self) -> dict[int, Entry]:
        return {e.node: e for e in self.timeline()}


@dataclass
class Corpus:
    root: Path
    commit: str | None
    graphs: dict[int, Graph]
    recordings: list[Recording]
    diag: dict

    def normal(self) -> list[Recording]:
        return [r for r in self.recordings if not r.is_error]

    def errored(self) -> list[Recording]:
        return [r for r in self.recordings if r.is_error]


def _map_entries(raw: list[dict], g: Graph, id_text: dict[int, str], diag: Counter) -> list[Entry]:
    pos = {n: i for i, n in enumerate(g.order)}
    text_nodes = defaultdict(list)
    for n, t in g.nodes.items():
        text_nodes[t].append(n)
    groups = defaultdict(list)
    for i, e in enumerate(raw):
        s, t = float(e["start_time"]), float(e["end_time"])
        timed = s >= 0 and t >= 0
        if (s < 0) != (t < 0):
            diag["half_untimed"] += 1
        groups[int(e["step_id"])].append((not timed, s if timed else math.inf, i, timed))
    out: list[Entry | None] = [None] * len(raw)
    for sid, items in groups.items():
        nodes = sorted(text_nodes.get(id_text.get(sid, ""), []), key=pos.get)
        if len(nodes) > 1:
            diag["repeated_id_occurrences"] += len(items)
        for k, (_, _, i, timed) in enumerate(sorted(items)):
            e = raw[i]
            node = nodes[k] if k < len(nodes) else None
            if node is None:
                diag["unmapped_entries"] += 1
                diag["unmapped_tags"] += len(e.get("errors") or [])
            out[i] = Entry(sid, node, float(e["start_time"]) if timed else None,
                           float(e["end_time"]) if timed else None,
                           tuple(x["tag"] for x in (e.get("errors") or [])), pos.get(node, len(pos)))
    return out


def load_corpus(root: Path | None = None) -> Corpus:
    """Parse the cached annotations (JSON and CSV only)."""
    root = Path(root or cache_dir())
    if not (root / "annotation_json" / "error_annotations.json").exists():
        raise FileNotFoundError(f"{root}: no CaptainCook4D annotations; run with --fetch (clones {CORPUS_URL})")
    aj = root / "annotation_json"
    id_text = {int(k): v for k, v in json.loads((aj / "step_idx_description.json").read_text()).items()}
    acts = {}
    with open(root / "annotation_csv" / "activity_idx_step_idx.csv", newline="") as f:
        for row in csv.DictReader(f):
            acts[int(row["activity_idx"])] = (row["activity_name"],
                                              {int(x) for x in row["step_indices"].split(",") if x.strip()})
    graphs = {a: parse_graph(json.loads((root / "task_graphs" / graph_file(name)).read_text()), a, name, id_text, ids)
              for a, (name, ids) in acts.items()}
    with open(root / "metadata" / "video_information.csv", newline="") as f:
        vinfo = {r["recording_id"]: r for r in csv.DictReader(f)}
    csa = aj / "complete_step_annotations.json"
    person_csa = {k: int(v["person_id"]) for k, v in json.loads(csa.read_text()).items()} if csa.exists() else {}
    diag = Counter()
    recs = []
    for r in json.loads((aj / "error_annotations.json").read_text()):
        rid, a = r["recording_id"], int(r["activity_id"])
        entries = _map_entries(r["step_annotations"], graphs[a], id_text, diag)
        last_end = max((e.end for e in entries if e.timed), default=0.0)
        vi = vinfo.get(rid)
        dur = float(vi["duration(sec)"]) if vi else last_end
        if not vi:
            diag["no_video_info"] += 1
        pid = int(vi["person_id"]) if vi else None
        if pid is not None and rid in person_csa and person_csa[rid] != pid:
            diag["person_id_conflicts"] += 1
            pid = None
        recs.append(Recording(rid, a, bool(r["is_error"]), entries, max(dur, last_end), pid))
    return Corpus(root, corpus_commit(root), graphs, recs, dict(diag))


# ---------------------------------------------------------------------------------------------------- procedures
def key(node: int) -> str:
    return f"n{node}"


def build_procedure(g: Graph, order: list[int] | None = None, check: bool = True) -> Procedure:
    """The activity as an in-memory Procedure in the given list order (default: canonical, variant L)."""
    order = g.order if order is None else order
    steps = [Step(id=key(n), name=g.nodes[n], dur_s=(0.0, 0.0), verify=[key(p) for p in g.preds[n]])
             for n in order]
    errors = [ErrorMode(id=f"{key(n)}_omitted", type="omission", step=key(n), commit="self_end", severity=SEVERITY,
                        rate=0.0, note="replay only: severity drives ask_min_severity; dur_s and rate are unused")
              for n in order]
    p = Procedure(id=f"CC4D-{g.activity_id}", title=g.name, setting=SETTING, steps=steps, errors=errors,
                  source=f"{CORPUS_URL} @ {CORPUS_COMMIT} task_graphs/{graph_file(g.name)}")
    if check:
        validate(p)
    return p


def started_order(g: Graph, rec: Recording) -> list[int]:
    """Variant D list order: the nodes this person started, by start time, then every other node in canonical order."""
    done = []
    for e in rec.timeline():
        if e.node not in done:
            done.append(e.node)
    return done + [n for n in g.order if n not in set(done)]


def procedure_for(g: Graph, rec: Recording, variant: str, order: list[int] | None = None) -> Procedure:
    if variant == "L":
        return build_procedure(g, order)
    if variant == "D":
        return build_procedure(g, started_order(g, rec), check=False)
    raise ValueError(f"variant {variant!r}: L or D")


# ---------------------------------------------------------------------------------------------------- feeds
def _sorted(ev: list[tuple]) -> list[Obs]:
    """Sort (t, rank, [seq,] Obs) tuples by everything but the Obs (stable for equal keys)."""
    ev.sort(key=lambda x: x[:-1])
    return [x[-1] for x in ev]


def oracle_feed(rec: Recording, seen_at: str = "end") -> list[Obs]:
    """step_start at each annotated start; step_seen at the annotated end (or start). At equal times a completion
    report is read before a start; steps that start together are read in timeline order (canonical position), each
    start followed at once by its own recognition when seen_at is "start"."""
    if seen_at not in ("end", "start"):
        raise ValueError("seen_at: end or start")
    ev = []
    for i, e in enumerate(rec.timeline()):
        k = key(e.node)
        ev.append((e.start, 1, 2 * i, Obs(e.start, "step_start", k, t_cap=e.start, channel="oracle")))
        t, rank, seq = (e.end, 0, 0) if seen_at == "end" else (e.start, 1, 2 * i + 1)
        ev.append((t, rank, seq, Obs(t, "step_seen", k, t_cap=t, channel="oracle")))
    return _sorted(ev)


@dataclass
class Channels:
    """The design's voice and step-recogniser channels, read through assistant/sim/perception.py."""
    tier: str
    p_next: float  # P(voice "next" reaches the engine at a step start) = compliance x asr_ok
    recall: float
    fp_per_min: float
    delay_s: float  # completion-to-report delay of the recogniser (perception.step_delay)
    lat_s: float  # mean path latency of a recognition, drawn x U(0.8, 1.25) as perception.Perception._lat does
    src: dict


def channels(tier: str, params=None, step: bool = True) -> Channels:
    """`step=False` removes the step recogniser (the critique #13 ablation): voice only."""
    params = params if params is not None else load_params(tier)
    dummy = Procedure(id="cc4d-setting", title="setting only", setting=SETTING, steps=[], errors=[])
    per = Perception(params, load_requirements()["reference"], dummy, np.random.default_rng(0))
    raw = params.raw.get("ai", {}).get("channels", {}) or {}

    def vsrc(chan, k):
        leaf = (raw.get(chan) or {}).get(k)
        return leaf.get("src") if isinstance(leaf, dict) else None

    voice = per.ch.get("voice")
    st = per.ch.get("step") if step else None
    p_next = float(voice.get("compliance", 0.85)) * per.asr_ok if voice is not None else 0.0
    path = (st or {}).get("path", "vlm")
    return Channels(
        tier=tier, p_next=p_next,
        recall=float(st.get("recall", 0.7)) if st is not None else 0.0,
        fp_per_min=float(st.get("fp_per_min", 0.05)) if st is not None else 0.0,
        delay_s=float(per.step_delay_s) if (st is not None and per.step_delay_s is not None) else 0.0,
        lat_s=(per.lat.get(path) or 1000.0) / 1000,
        src=dict(compliance=vsrc("voice", "compliance"), asr_ok=per.asr_ok, recall=vsrc("step", "recall"),
                 fp_per_min=vsrc("step", "fp_per_min"), delay=per.step_delay_src if st is not None else None,
                 path=path, step_channel=st is not None))


def rec_rng(seed: int, rec: Recording) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(rec.id.encode())])


def design_feed(rec: Recording, ch: Channels, rng: np.random.Generator) -> list[Obs]:
    """The design's voice and step channels sampled over the real timeline. Three draws per performed step, always
    (voice, recognition, latency), so the stream does not depend on recall or on which events fire."""
    ev = []
    tl = rec.timeline()
    for e in tl:
        k = key(e.node)
        u_voice, u_rec, u_lat = rng.random(), rng.random(), rng.uniform(0.8, 1.25)
        if u_voice < ch.p_next:
            t = e.start + VOICE_LATENCY_S
            ev.append((t, _RANK["step_start"], Obs(t, "step_start", k, t_cap=e.start, channel="voice")))
        if u_rec < ch.recall:
            tc = e.end + ch.delay_s
            t = tc + ch.lat_s * u_lat
            ev.append((t, _RANK["step_seen"], Obs(t, "step_seen", k, t_cap=tc, channel="step")))
    frng = np.random.default_rng(int(rng.integers(2 ** 63)))
    starts = [e.start for e in tl]
    for _ in range(poisson_quantile(float(frng.random()), ch.fp_per_min * rec.duration_s / 60) if tl else 0):
        tc = float(frng.uniform(0, rec.duration_s))
        cur = max(bisect.bisect_right(starts, tc) - 1, 0)
        j = int(np.clip(cur + frng.integers(-2, 3), 0, len(tl) - 1))
        t = tc + ch.lat_s * float(frng.uniform(0.8, 1.25))
        ev.append((t, _RANK["step_seen"], Obs(t, "step_seen", key(tl[j].node), t_cap=tc, channel="step-fp")))
    return _sorted(ev)


def replay(proc: Procedure, obs: list[Obs], policy: Policy) -> list[Alert]:
    """Feed the observations in order. No step has a timer, so Engine.tick has nothing to do."""
    eng = Engine(proc, policy)
    out: list[Alert] = []
    for o in obs:
        out += eng.observe(o)
    return out


# ---------------------------------------------------------------------------------------------------- scoring
def error_window(rec: Recording, g: Graph, e: Entry, tag: str) -> tuple[float, float] | None:
    """(moment the error shows in the structure, before-commit deadline); None if no gate can ever see it."""
    if e.node is None:
        return None
    done = rec.by_node()
    if tag == "Missing Step":
        succ = [done[s] for s in g.succs[e.node] if s in done]
        if not succ:
            return None
        first = min(succ, key=lambda s: s.start)
        return first.start, min(s.start + commit_grace(s.end - s.start) for s in succ)
    if tag == "Order Error":
        if not e.timed:
            return None
        inv = [e] if any(p in done and e.start < done[p].start for p in g.preds[e.node]) else []
        inv += [done[s] for s in g.succs[e.node] if s in done and done[s].start < e.start]
        b = min(inv, key=lambda x: x.start) if inv else e
        return b.start, b.start + commit_grace(b.end - b.start)
    raise ValueError(tag)


def _about(a: Alert, k: str, tag: str) -> bool:
    if a.level not in ("ASK", "ALERT"):
        return False
    if a.step == k:
        return True
    return tag == "Order Error" and k in (a.evidence.get("gate"), a.evidence.get("seen"))


def score_recording(rec: Recording, g: Graph, alerts: list[Alert]) -> dict:
    """Per tagged entry: caught / before commit / refused early. Also how many ASKs and ALERTs match any tag (their
    share is the precision of the structural alerts on error recordings)."""
    res = dict(asks=sum(a.level == "ASK" for a in alerts), alerts=sum(a.level == "ALERT" for a in alerts),
               tags={t: [] for t in SCORED_TAGS})
    windows = []
    for e in rec.entries:
        for tag in SCORED_TAGS:
            if tag not in e.tags:
                continue
            if e.node is None:
                res["tags"][tag].append(dict(state="unmapped"))
                continue
            w = error_window(rec, g, e, tag)
            if w is None:
                res["tags"][tag].append(dict(state="no_gate"))
                continue
            t0, deadline = w
            windows.append((key(e.node), tag, t0))
            hits = [a.t for a in alerts if _about(a, key(e.node), tag)]
            ok = [t for t in hits if t >= t0]
            res["tags"][tag].append(dict(state="scored", caught=bool(ok), before=bool(ok) and min(ok) <= deadline,
                                         refused=len(hits) - len(ok)))
    res["matched"] = sum(any(_about(a, k, tag) and a.t >= t0 for k, tag, t0 in windows) for a in alerts
                         if a.level in ("ASK", "ALERT"))
    return res


def garwood(k: int, hours: float, conf: float = 0.95) -> tuple[float, float]:
    """Exact (Garwood) Poisson interval for k events in `hours`, per hour."""
    a = 1 - conf
    lo = 0.0 if k == 0 else stats.chi2.ppf(a / 2, 2 * k) / 2
    hi = stats.chi2.ppf(1 - a / 2, 2 * k + 2) / 2
    return lo / hours, hi / hours


def wilson(k: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    z = stats.norm.ppf(1 - (1 - conf) / 2)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, c - h), min(1.0, c + h)


def run(corpus: Corpus, tier: str, feed: str, variant: str, seed: int = SEED, seen_at: str = "end",
        policy: Policy | None = None, step: bool = True, recordings: list[Recording] | None = None,
        orders: dict[int, list[int]] | None = None, params=None) -> dict:
    """Replay every recording once and aggregate. `orders` replaces the canonical L order per activity."""
    params = params if params is not None else load_params(tier)
    policy = policy or policy_for(params)
    ch = channels(tier, params, step=step) if feed == "design" else None
    recs = corpus.recordings if recordings is None else recordings
    agg = dict(normal_n=0, normal_h=0.0, asks=0, alerts=0, per_rec={}, err_n=0, err_h=0.0, err_flags=0,
               err_matched=0)
    tags = {t: Counter() for t in SCORED_TAGS}
    canonical: dict[int, Procedure] = {}  # variant L: one validated procedure per activity
    for rec in recs:
        g = corpus.graphs[rec.activity_id]
        if variant == "L":
            if rec.activity_id not in canonical:
                canonical[rec.activity_id] = procedure_for(g, rec, "L", (orders or {}).get(rec.activity_id))
            proc = canonical[rec.activity_id]
        else:
            proc = procedure_for(g, rec, variant)
        obs = oracle_feed(rec, seen_at) if feed == "oracle" else design_feed(rec, ch, rec_rng(seed, rec))
        res = score_recording(rec, g, replay(proc, obs, policy))
        if not rec.is_error:
            agg["normal_n"] += 1
            agg["normal_h"] += rec.duration_s / 3600
            agg["asks"] += res["asks"]
            agg["alerts"] += res["alerts"]
            agg["per_rec"][rec.id] = res["asks"]
        else:
            agg["err_n"] += 1
            agg["err_h"] += rec.duration_s / 3600
            agg["err_flags"] += res["asks"] + res["alerts"]
            agg["err_matched"] += res["matched"]
        for tag, items in res["tags"].items():
            for it in items:
                c = tags[tag]
                c[it["state"]] += 1
                if it["state"] == "scored":
                    c["caught"] += it["caught"]
                    c["before"] += it["before"]
                    c["refused"] += it["refused"]
    h = agg["normal_h"] or float("nan")
    agg.update(asks_per_h=agg["asks"] / h, asks_ci=garwood(agg["asks"], h), alerts_per_h=agg["alerts"] / h,
               alerts_ci=garwood(agg["alerts"], h), tier=tier, feed=feed, variant=variant, seen_at=seen_at,
               seed=seed, channels=ch, policy=policy)
    for tag, c in tags.items():
        n = c["scored"] + c["no_gate"]  # every mapped tag counts; a tag no gate can see is a miss
        agg[tag] = dict(n=n, scored=c["scored"], no_gate=c["no_gate"], unmapped=c["unmapped"], caught=c["caught"],
                        before=c["before"], refused=c["refused"], recall=c["caught"] / n if n else float("nan"),
                        recall_ci=wilson(c["caught"], n), before_frac=c["before"] / n if n else float("nan"),
                        before_ci=wilson(c["before"], n))
    return agg


# ---------------------------------------------------------------------------------------------------- G4 and tags
def order_stats(corpus: Corpus, recs: list[Recording], orders: dict[int, list[int]] | None = None) -> dict:
    """How the executed order of each recording relates to the canonical (or given) order and to the DAG."""
    out = Counter()
    for r in recs:
        g = corpus.graphs[r.activity_id]
        order = (orders or {}).get(r.activity_id, g.order)
        tl = [e.node for e in r.timeline()]
        done = r.by_node()
        pos = {n: i for i, n in enumerate(order)}
        out["n"] += 1
        out["differs"] += tl != sorted(tl, key=pos.get)
        edges = [(p, n) for n in g.nodes for p in g.preds[n] if p in done and n in done]
        inv = sum(done[b].start < done[a].start for a, b in edges)
        ovl = sum(done[b].start < done[a].end for a, b in edges)
        out["inversion_recs"] += inv > 0
        out["overlap_recs"] += ovl > 0
        out["inversion_edges"] += inv
        out["overlap_edges"] += ovl
        out["edges"] += len(edges)
    return dict(out)


def learned_orders(corpus: Corpus, train: list[Recording]) -> dict[int, list[int]]:
    """Per activity, the DAG-legal order closest to the mean relative position of each step in `train` (normal
    recordings only). Used only for the held-out G4 comparison."""
    pos = defaultdict(list)
    for r in train:
        tl = [e.node for e in r.timeline()]
        for i, n in enumerate(tl):
            pos[(r.activity_id, n)].append(i / max(len(tl) - 1, 1))
    out = {}
    for a, g in corpus.graphs.items():
        prio = {n: (float(np.mean(pos[(a, n)])) if pos[(a, n)] else math.inf,
                    math.inf if g.gid.get(n) is None else g.gid[n], n) for n in g.nodes}
        out[a] = kahn(list(g.nodes), g.preds, prio.get)
    return out


def participant_folds(corpus: Corpus) -> tuple[list[Recording], list[Recording]]:
    """Normal recordings split by participant: odd person ids vs even person ids. Recordings whose person id differs
    between video_information.csv and complete_step_annotations.json are left out of both folds."""
    norm = [r for r in corpus.normal() if r.person_id is not None]
    return [r for r in norm if r.person_id % 2 == 1], [r for r in norm if r.person_id % 2 == 0]


def tag_table(corpus: Corpus) -> dict:
    """Counts per tag, the engine's view of each, and how many a task-graph gate could see at all."""
    out = {t: Counter() for t in TAGS}
    for r in corpus.recordings:
        g = corpus.graphs[r.activity_id]
        for e in r.entries:
            for t in e.tags:
                c = out.setdefault(t, Counter())
                c["n"] += 1
                if t in SCORED_TAGS and e.node is not None and error_window(r, g, e, t) is not None:
                    c["gateable"] += 1
                    if t == "Order Error":
                        done = r.by_node()
                        inv = any(p in done and e.start < done[p].start for p in g.preds[e.node]) or \
                            any(s in done and done[s].start < e.start for s in g.succs[e.node])
                        c["inversion"] += inv
    return out


# ---------------------------------------------------------------------------------------------------- report
def _f(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{nd}f}"


def _ci(ci, nd=2):
    return f"[{_f(ci[0], nd)}, {_f(ci[1], nd)}]"


def _rate(r):
    return f"{_f(r['asks_per_h'])} {_ci(r['asks_ci'])}"


def _tagcell(r, tag, what):
    d = r[tag]
    if what == "recall":
        return f"{_f(d['recall'], 3)} {_ci(d['recall_ci'], 3)}"
    return f"{_f(d['before_frac'], 3)} {_ci(d['before_ci'], 3)}"


def summary_line(r: dict) -> str:
    m, o = r["Missing Step"], r["Order Error"]
    return (f"{r['tier']} {r['feed']}{'' if r['feed'] == 'design' else '(seen at ' + r['seen_at'] + ')'} "
            f"{r['variant']}: false ASKs/h {_rate(r)} ({r['asks']} in {r['normal_h']:.2f} h, {r['normal_n']} normal "
            f"recordings); ALERTs/h {_f(r['alerts_per_h'])} {_ci(r['alerts_ci'])}; Missing Step recall "
            f"{_tagcell(r, 'Missing Step', 'recall')}, before-commit {_tagcell(r, 'Missing Step', 'before')} "
            f"(n {m['n']}); Order recall {_tagcell(r, 'Order Error', 'recall')}, before-commit "
            f"{_tagcell(r, 'Order Error', 'before')} (n {o['n']})")


def _anchor_reading(ra: dict, rs: dict, rl: dict) -> str:
    cands = (("DAG-aware, seen at end", ra), ("DAG-aware, seen at start", rs), ("linear, seen at end", rl))
    inside = [name for name, r in cands if r["asks_ci"][0] <= ANCHOR_ASKS_PER_H <= r["asks_ci"][1]]
    if not inside:
        return ("The anchor lies in none of these intervals; without the prototype's code the cause cannot be "
                "pinned down. ")
    return (f"The anchor lies inside the 95% interval of: {', '.join(inside)}. The prototype's figure is therefore "
            "reproduced by a DAG-predecessor gate that counts a predecessor as done only once its annotated end has "
            "passed. " if inside == ["DAG-aware, seen at end"] else
            f"The anchor lies inside the 95% interval of: {', '.join(inside)}. ")


def write_results(corpus: Corpus, path: Path, seed: int = SEED, code_state: str = "", today: str = "") -> str:
    today = today or date.today().isoformat()
    params = {t: load_params(t) for t in TIERS}
    main = {(t, f, v): run(corpus, t, f, v, seed, params=params[t]) for t in TIERS for f in FEEDS for v in VARIANTS}
    start = {v: run(corpus, "lofi", "oracle", v, seed, seen_at="start", params=params["lofi"]) for v in VARIANTS}
    trust = {(t, f, v): run(corpus, t, f, v, seed, params=params[t],
                            policy=Policy(**{**policy_for(params[t]).__dict__, "trust_sequence": True}))
             for t in TIERS for f in FEEDS for v in VARIANTS}
    abl = {(t, v): run(corpus, t, "design", v, seed, step=False, params=params[t]) for t in TIERS for v in VARIANTS}
    norm, err = corpus.normal(), corpus.errored()
    osn = order_stats(corpus, norm)
    ose = order_stats(corpus, err)
    fold_a, fold_b = participant_folds(corpus)
    la, lb = learned_orders(corpus, fold_a), learned_orders(corpus, fold_b)
    held = []  # (fold label, recordings, orders learned on the other fold)
    held.append(("even ids (learned on odd)", fold_b, la))
    held.append(("odd ids (learned on even)", fold_a, lb))
    g4 = {}
    for t, f in [(t, f) for t in TIERS for f in FEEDS]:
        acc = defaultdict(lambda: [0, 0.0])
        for _, recs, orders in held:
            for name, kw in (("L canonical", dict(variant="L")), ("L learned", dict(variant="L", orders=orders)),
                             ("D", dict(variant="D"))):
                r = run(corpus, t, f, seed=seed, recordings=recs, params=params[t], **kw)
                acc[name][0] += r["asks"]
                acc[name][1] += r["normal_h"]
        g4[(t, f)] = dict(acc)
    held_recs = fold_a + fold_b
    os_learned = Counter()
    for _, recs, orders in held:
        os_learned.update(order_stats(corpus, recs, orders))
    os_canon_held = order_stats(corpus, held_recs)
    tt = tag_table(corpus)
    ch = {t: channels(t, params[t]) for t in TIERS}
    nh = main[("lofi", "oracle", "D")]["normal_h"]
    total_h = sum(r.duration_s for r in corpus.recordings) / 3600
    n_tags = sum(c["n"] for c in tt.values())
    vis = sum(tt[t]["n"] for t in ENGINE_VIEW)
    L = []
    w = L.append
    w("DRYRUN")
    w("# CaptainCook4D replay: the engine on real step timelines (unscored, not a measurement)")
    w("")
    w(f"Generated {today} by `python3 -m assistant.replay.captaincook --all --results <this file>` (seed {seed}). "
      f"Corpus: {CORPUS_URL} at commit `{corpus.commit or 'unknown'}`"
      f"{'' if corpus.commit == CORPUS_COMMIT else ' (EXPECTED ' + CORPUS_COMMIT + ')'}, read from the cache "
      f"outside the repository. Code state: {code_state or 'not recorded'}. Method, mapping and deviations from the "
      "item spec: `README.md` in this directory and the module docstring of `captaincook.py`. This is a replay of "
      "annotations through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` "
      "(CYCLE.md, dry runs are not measurements), and nothing here is scored.")
    w("")
    w("## Corpus as replayed")
    w("")
    w(f"- {len(corpus.recordings)} recordings ({len(norm)} normal, {len(err)} error; `is_error` in "
      f"error_annotations.json), {total_h:.2f} h of video; normal recordings {nh:.2f} h "
      "(metadata/video_information.csv `duration(sec)`).")
    w(f"- {len(corpus.graphs)} task graphs, {sum(len(g.nodes) for g in corpus.graphs.values())} inner nodes, "
      f"{sum(g.n_edges for g in corpus.graphs.values())} inner edges (edges from START and into END dropped).")
    ents = [e for r in corpus.recordings for e in r.entries]
    w(f"- {len(ents)} step entries; {sum(not e.timed for e in ents)} not performed (start = end = -1); "
      f"{corpus.diag.get('unmapped_entries', 0)} unmapped (a repeat beyond the graph's count of that step, carrying "
      f"{corpus.diag.get('unmapped_tags', 0)} tags, all in error recordings: "
      f"{sum(1 for r in norm for e in r.entries if e.node is None)} in normal recordings); "
      f"{corpus.diag.get('half_untimed', 0)} with only one time negative.")
    exact = {id(r) for r in corpus.recordings if all(e.node is not None for e in r.entries)
             and Counter(e.node for e in r.entries) == Counter(list(corpus.graphs[r.activity_id].nodes))}
    w(f"- Mapping (global step id -> node by exact text of step_idx_description.json): "
      f"{sum(id(r) in exact for r in norm)} of {len(norm)} normal recordings and {len(exact)} of "
      f"{len(corpus.recordings)} in all map one entry to every node of their graph and nothing else.")
    w(f"- Participant ids: {corpus.diag.get('person_id_conflicts', 0)} recordings have a different person_id in "
      "video_information.csv and complete_step_annotations.json; they are left out of the participant split (G4 "
      f"learned order only); {sum(r.person_id is None for r in norm)} of them are normal recordings.")
    w("")
    w("## Design feeds (read from designs/<tier>/params.yaml through assistant/sim/perception.py)")
    w("")
    w("| Tier | P(voice next) = compliance x asr_ok | Step recall | Step fp/min | Report delay after step end (s) | "
      "Path latency (s, x U(0.8, 1.25)) |")
    w("|---|---|---|---|---|---|")
    for t in TIERS:
        c = ch[t]
        w(f"| {t} | {c.p_next:.3f} | {c.recall:.3f} | {c.fp_per_min:.3f} | {c.delay_s:.1f} | {c.lat_s:.3f} |")
    w("")
    for t in TIERS:
        c = ch[t]
        w(f"- {t}: compliance `{c.src['compliance']}`; asr_ok {c.src['asr_ok']} (setting {SETTING}, ASSUMED); recall "
          f"`{c.src['recall']}`; fp_per_min `{c.src['fp_per_min']}`; delay: {c.src['delay']}.")
    w("")
    w("## Table 1: both tiers x {oracle, design} x {L, D}")
    w("")
    w(f"Normal recordings: {len(norm)} ({nh:.2f} h); every ASK or ALERT on them is false. Rates per hour of video, "
      "Garwood exact 95% bounds. Recall and before-commit per tagged step entry, Wilson 95% CIs; n counts every "
      "mapped tagged entry, including those no gate can see (no performed DAG successor, or an Order tag on a step "
      "not performed). Oracle: step_start at the annotated start, step_seen at the annotated end; it does not depend "
      "on the tier except through the policy, which is the same in both designs (trust_sequence false, "
      "ask_min_severity 2), so the oracle rows of the two tiers are identical.")
    w("")
    w("| Tier | Feed | Var | False ASKs | False ASKs/h [95%] | ALERTs/h [95%] | Missing Step recall [95%] | Missing "
      "Step before-commit [95%] | Order recall [95%] | Order before-commit [95%] |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for (t, f, v), r in main.items():
        w(f"| {t} | {f} | {v} | {r['asks']} | {_rate(r)} | {_f(r['alerts_per_h'])} {_ci(r['alerts_ci'])} | "
          f"{_tagcell(r, 'Missing Step', 'recall')} | {_tagcell(r, 'Missing Step', 'before')} | "
          f"{_tagcell(r, 'Order Error', 'recall')} | {_tagcell(r, 'Order Error', 'before')} |")
    m0, o0 = main[("lofi", "oracle", "D")]["Missing Step"], main[("lofi", "oracle", "D")]["Order Error"]
    w("")
    w(f"Denominators: Missing Step n = {m0['n']} ({m0['no_gate']} with no performed DAG successor, so no gate can ask; "
      f"{m0['unmapped']} unmapped and left out); Order n = {o0['n']} ({o0['no_gate']} on a step not performed; "
      f"{o0['unmapped']} unmapped and left out). Alerts about a tagged step that fired before the error showed in "
      "the structure are refused (they cannot have seen it): "
      + "; ".join(f"{t}/{f}/{v} {r['Missing Step']['refused']} Missing, {r['Order Error']['refused']} Order"
                  for (t, f, v), r in main.items() if f == "design" or t == "lofi") + ".")
    w("")
    w(f"Error recordings ({len(err)}): ASKs and ALERTs per hour, and the share of them that match a Missing Step or "
      "Order tag of that recording by the rule above (the rest point at steps with no such tag: a legal overlap, "
      "a late recognition, or an error of another class).")
    w("")
    w("| Tier | Feed | Var | ASKs + ALERTs per hour (error recordings) | Share matching a Missing Step or Order tag |")
    w("|---|---|---|---|---|")
    for (t, f, v), r in main.items():
        w(f"| {t} | {f} | {v} | {_f(r['err_flags'] / r['err_h'])} | "
          f"{_f(r['err_matched'] / r['err_flags'] if r['err_flags'] else float('nan'), 3)} |")
    w("")
    w("## Table 2: oracle with step_seen at the annotated start (sensitivity of the gate semantics)")
    w("")
    w("| Var | False ASKs | False ASKs/h [95%] | Missing Step recall | Missing Step before-commit | Order recall | "
      "Order before-commit |")
    w("|---|---|---|---|---|---|---|")
    for v, r in start.items():
        w(f"| {v} | {r['asks']} | {_rate(r)} | {_tagcell(r, 'Missing Step', 'recall')} | "
          f"{_tagcell(r, 'Missing Step', 'before')} | {_tagcell(r, 'Order Error', 'recall')} | "
          f"{_tagcell(r, 'Order Error', 'before')} |")
    w("")
    w("## Table 3: trust_sequence on (both designs have it off; sequence ALERT load on real timelines)")
    w("")
    w("| Tier | Feed | Var | False ALERTs/h [95%] | False ASKs/h [95%] | Order recall | Missing Step recall |")
    w("|---|---|---|---|---|---|---|")
    for (t, f, v), r in trust.items():
        w(f"| {t} | {f} | {v} | {_f(r['alerts_per_h'])} {_ci(r['alerts_ci'])} | {_rate(r)} | "
          f"{_tagcell(r, 'Order Error', 'recall')} | {_tagcell(r, 'Missing Step', 'recall')} |")
    w("")
    w("## Table 4: step recogniser ablation (critique #13): design feed with the step channel removed (voice only)")
    w("")
    w("| Tier | Var | False ASKs/h with recogniser | False ASKs/h voice only | Missing recall with / without | "
      "Missing before-commit with / without | Order recall with / without |")
    w("|---|---|---|---|---|---|---|")
    for (t, v), r in abl.items():
        m = main[(t, "design", v)]
        w(f"| {t} | {v} | {_rate(m)} | {_rate(r)} | {_f(m['Missing Step']['recall'], 3)} / "
          f"{_f(r['Missing Step']['recall'], 3)} | {_f(m['Missing Step']['before_frac'], 3)} / "
          f"{_f(r['Missing Step']['before_frac'], 3)} | {_f(m['Order Error']['recall'], 3)} / "
          f"{_f(r['Order Error']['recall'], 3)} |")
    w("")
    w("## G4: partial order on real timelines")
    w("")
    w(f"- Normal recordings whose executed order (performed steps by start time) differs from the canonical L "
      f"order: {osn['differs']} of {osn['n']} ({osn['differs'] / osn['n']:.3f}); error recordings: {ose['differs']} "
      f"of {ose['n']}.")
    w(f"- Normal recordings that start a successor before a DAG predecessor starts (an inversion of a DAG edge): "
      f"{osn['inversion_recs']} of {osn['n']} ({osn['inversion_edges']} of {osn['edges']} edges); before a DAG "
      f"predecessor ends (overlap): {osn['overlap_recs']} of {osn['n']} ({osn['overlap_edges']} edges). The task "
      "graphs therefore hold for start order on most normal recordings, but not for completion before the next "
      "start.")
    w("")
    w("| Tier | Feed | False ASKs/h, L | False ASKs/h, D | L - D per hour | L - D false ASKs (normal) | "
      "Normal recordings with more false ASKs in L |")
    w("|---|---|---|---|---|---|---|")
    for t, f in [(t, f) for t in TIERS for f in FEEDS]:
        rl, rd = main[(t, f, "L")], main[(t, f, "D")]
        more = sum(rl["per_rec"][k] > rd["per_rec"][k] for k in rl["per_rec"])
        w(f"| {t} | {f} | {_f(rl['asks_per_h'])} | {_f(rd['asks_per_h'])} | "
          f"{_f(rl['asks_per_h'] - rd['asks_per_h'])} | {rl['asks'] - rd['asks']} | {more} of {rl['normal_n']} |")
    w("")
    w(f"Learned order, held out by participant: per activity, a DAG-legal order closest to the mean relative position "
      f"of each step, learned on the normal recordings of one half of the participants (odd vs even person_id) and "
      f"evaluated on the other half only; {len(held_recs)} normal recordings ({len(corpus.normal()) - len(held_recs)} "
      f"left out for a person_id conflict). Held-out recordings whose executed order differs from the learned "
      f"order: {os_learned['differs']} of {os_learned['n']}; from the canonical order: {os_canon_held['differs']} of "
      f"{os_canon_held['n']}.")
    w("")
    w("| Tier | Feed | False ASKs/h, L canonical | L learned (held out) | D |")
    w("|---|---|---|---|---|")
    for (t, f), acc in g4.items():
        cells = []
        for name in ("L canonical", "L learned", "D"):
            k, h = acc[name]
            cells.append(f"{k / h:.2f} {_ci(garwood(k, h))}")
        w(f"| {t} | {f} | " + " | ".join(cells) + " |")
    w("")
    rate = {k: v[0] / v[1] for k, v in g4[("lofi", "oracle")].items()}
    w(f"Reading (oracle): of the {rate['L canonical'] - rate['D']:.2f} false ASKs/h that the canonical linear order "
      f"adds over the DAG-aware gate, {rate['L canonical'] - rate['L learned']:.2f} go away with a linear order "
      f"learned from other participants, and {rate['L learned'] - rate['D']:.2f} remain: the cost of writing a "
      "partial order as any single list. Only the DAG-aware gate removes it.")
    w("")
    w("## Why the design feeds ask so often")
    w("")
    gaps = np.array([d[b].start - d[a].end for r in norm for d in [r.by_node()]
                     for b in corpus.graphs[r.activity_id].nodes for a in corpus.graphs[r.activity_id].preds[b]
                     if a in d and b in d])
    q = np.percentile(gaps, [10, 25, 50, 75, 90])
    w(f"On normal recordings, the time from a DAG predecessor's annotated end to its successor's start "
      f"({len(gaps)} edges) has percentiles 10/25/50/75/90 = " + " / ".join(f"{x:.1f}" for x in q) + " s; "
      f"{(gaps < 0).mean():.3f} of edges overlap. A step whose only check is 'step' is confirmed only by a "
      "recognition, which the design reports after the step ends (perception.py, step-report timing). Share of "
      "edges that leave time for that report before the successor's gate opens: "
      + "; ".join(f"{t} {(gaps >= ch[t].delay_s + ch[t].lat_s).mean():.3f} (delay {ch[t].delay_s:.1f} s + mean "
                  f"latency {ch[t].lat_s:.2f} s), times recall {ch[t].recall:.3f} = "
                  f"{(gaps >= ch[t].delay_s + ch[t].lat_s).mean() * ch[t].recall:.3f}" for t in TIERS)
      + ". The other gate checks find no positive evidence and ask, unless a spurious recognition happened to mark "
      "the predecessor seen. Table 4 shows the same from the other side: without the recogniser every gate asks, "
      "and recall does not fall.")
    w("")
    w("## Error tags: what the structure can see")
    w("")
    w("| Tag | Tags | Engine view | Gate-visible (mapped, with a performed successor or a performed tagged step) |")
    w("|---|---|---|---|")
    for t in TAGS:
        c = tt[t]
        view = ENGINE_VIEW.get(t, "not visible to structure")
        gv = f"{c['gateable']}" + (f" ({c['inversion']} invert a DAG edge at the step)" if t == "Order Error" else "")
        w(f"| {t} | {c['n']} | {view} | {gv if t in SCORED_TAGS else '-'} |")
    w("")
    w(f"Visible share: {vis} of {n_tags} tags = {vis / n_tags:.3f} are Missing Step or Order Error, the two classes a "
      f"task-graph replay can see. The other {n_tags - vis} ({(n_tags - vis) / n_tags:.3f}) need a value, timer, "
      "object or technique check that a recipe graph does not carry (data/error-base-rates.yaml"
      "#mix-captaincook4d-error-tags gives the same counts). Shares, not rates: the errors were induced by protocol.")
    w("")
    ra, rs, rl_ = main[("lofi", "oracle", "D")], start["D"], main[("lofi", "oracle", "L")]
    w("## The 3.3 false ASKs/h anchor")
    w("")
    w(f"The item spec quotes about {ANCHOR_ASKS_PER_H} false ASKs/h from a crude planner prototype (oracle feed, "
      f"DAG-predecessor gates; its code was not kept). This replay gives {_f(ra['asks_per_h'])} "
      f"{_ci(ra['asks_ci'])} for the DAG-aware variant when a predecessor counts as seen at its annotated end, "
      f"{_f(rs['asks_per_h'])} {_ci(rs['asks_ci'])} when it counts as seen at its start, and "
      f"{_f(rl_['asks_per_h'])} {_ci(rl_['asks_ci'])} for the linear variant (seen at end). "
      + _anchor_reading(ra, rs, rl_)
      + f"The gate semantics decide the number: {osn['overlap_recs']} of {osn['n']} normal recordings start a step "
      f"before a DAG predecessor has ended, but only {osn['inversion_recs']} start it before the predecessor started. "
      "Other differences the prototype may have had: hours from the annotated span instead of the video length "
      f"({sum(r.duration_s for r in norm) / 3600:.2f} h of video vs "
      f"{sum(max((e.end for e in r.entries if e.timed), default=0) for r in norm) / 3600:.2f} h to the last annotated "
      "end), or step ids used as node ids (README.md, mapping).")
    w("")
    w("## Caveats")
    w("")
    w("- Unscored. No row of eval/ moves, and no parameter was tuned on this corpus; the learned order is evaluated "
      "held out by participant only.")
    w("- Cooking, not bench or hangar work: CaptainCook4D recipes have no object, value, well, count or detail checks "
      "here, so the only positive evidence for a step is a step recognition. The simulator's procedures gate on "
      "checks read from the work; these numbers isolate the step-and-voice path.")
    w("- Variant D emulates a DAG-aware gate by listing steps in the order the person started them. With the design "
      "feed, a missed voice 'next' lets the next announced start open the gate of the unannounced step as well, "
      "which a DAG-aware engine without that knowledge could not do (README.md).")
    w("- ASKs are counted as raised, not as heeded: the simulator's p_notice (0.8, assistant/sim/model.yaml) is not "
      "applied to recall here.")
    w("- One draw of the design feed per recording (seed above). The intervals cover the sampling of recordings and "
      "tags, not the spread between seeds.")
    text = "\n".join(L) + "\n"
    Path(path).write_text(text)
    return text


# ---------------------------------------------------------------------------------------------------- CLI
def _code_state() -> str:
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "."], capture_output=True,
                               text=True, check=True).stdout.strip()
        return f"git {head}" + (" with uncommitted changes in arglasses/" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tier", choices=TIERS, default="lofi")
    ap.add_argument("--feed", choices=FEEDS, default="oracle")
    ap.add_argument("--variant", choices=VARIANTS, default="D")
    ap.add_argument("--seen-at", choices=("end", "start"), default="end",
                    help="oracle feed: when a step counts as seen")
    ap.add_argument("--no-step", action="store_true", help="design feed without the step recogniser (voice only)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--cache", type=Path, default=None,
                    help="corpus directory (default: $ARGLASSES_CACHE/captaincook4d, "
                         "else ~/.cache/arglasses/captaincook4d)")
    ap.add_argument("--fetch", action="store_true", help="clone the annotations into the cache if missing")
    ap.add_argument("--all", action="store_true", help="every tier x feed x variant, plus the sensitivity tables")
    ap.add_argument("--results", type=Path, default=None, help="with --all: write the DRYRUN results file here")
    ap.add_argument("--code-state", default=None, help="text recorded as the code state in the results file")
    a = ap.parse_args(argv)
    root = fetch(a.cache) if a.fetch else Path(a.cache or cache_dir())
    corpus = load_corpus(root)
    if corpus.commit and corpus.commit != CORPUS_COMMIT:
        print(f"note: corpus commit {corpus.commit} differs from the replayed {CORPUS_COMMIT}")
    if a.all:
        text = write_results(corpus, a.results or Path(os.devnull), a.seed,
                             a.code_state if a.code_state is not None else _code_state())
        print(text if a.results is None else f"wrote {a.results}")
        return
    r = run(corpus, a.tier, a.feed, a.variant, a.seed, seen_at=a.seen_at, step=not a.no_step)
    print(summary_line(r))


if __name__ == "__main__":
    main()
