"""Replay the engine on CaptainCook4D's real step timelines and task graphs (unscored evidence; files written: DRYRUN).

    python3 -m assistant.replay.captaincook --fetch                       # clone the annotations into the cache
    python3 -m assistant.replay.captaincook --score-json --tier lofi      # P16 value: $ARGLASSES_OUT/replay_lofi.json
    python3 -m assistant.replay.captaincook --tier lofi --feed oracle --variant D
    python3 -m assistant.replay.captaincook --all --results assistant/replay/RESULTS.md

P16 value (cycles/c004/rule-review/P16.md items 1-2; unscored until the P16-2 switch). `--score-json --tier <t>` writes
<out>/replay_<t>.json (out = $ARGLASSES_OUT, else eval/): the line DRYRUN, then JSON holding
    replay_asks_per_hour = max over f in {the design's ai.channels.step.fp_per_min, 0} of (A_f / S) x R,
A_f the ASKs on the normal recordings (design feed, variant D, SEED, every other input from designs/<t>/params.yaml,
except a step report delay the design does not declare: see DESIGN_KEYS), S their performed (timed, mapped) steps,
R = steps / sum of mean dur_s x 3600 over assistant.procedure.load_all(); its participant-bootstrap 95% interval
(BOOT_DRAWS draws, SEED); A_f, S and R; false ASKs/h of D and D-own at both f and Missing Step before-commit (printed,
never scored); the design's fingerprint (design_fingerprint). It fails closed: an existing file of that name is
removed first, and the command exits non-zero with no file if --seed is not SEED, the cache is missing, its HEAD is
not CORPUS_COMMIT, any file load_corpus parsed differs from its sha256 in corpus_manifest.json (the hash is taken of
the bytes parsed), or a design key in DESIGN_KEYS (or latency.<step path>) is missing. Rule inputs (P16 item 6): CORPUS_COMMIT, the manifest,
SEED, SETTING, SEVERITY, the tie and seen-at rules, the false-ASK definition and the formula. Never choose a design or
engine value from this output (P16 item 7).

Corpus. github.com/CaptainCook4D/annotations (CORPUS_COMMIT below), cloned with `git clone --depth 1` into
$ARGLASSES_CACHE/captaincook4d, or ~/.cache/arglasses/captaincook4d when ARGLASSES_CACHE is unset; fetch() refuses a
cache inside the repository. The clone is untrusted data: this module parses its JSON and CSV files and nothing else.
It never imports, executes or writes anything from that path (assistant/tests/test_replay_captaincook.py checks the
imports). `--fetch` clones the remote HEAD; the results writer refuses any corpus commit other than CORPUS_COMMIT, or
a parsed file that differs from corpus_manifest.json, unless --allow-other-commit is given (--score-json always does).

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
              channel reads it, and a kitchen above LoFi's ASR limit would change the LoFi design rows).
  variant L   the procedure in one canonical linear order: Kahn's algorithm, smallest global step id first (the
              corpus has no recipe order; ascending step id alone breaks DAG edges in every activity).
  variant D   the same steps, verify lists and severities, listed per recording in the order the person started them
              (performed steps by start time, then the rest in canonical order), replayed by the unchanged engine.
              The engine opens gates by list index: a step_start opens the gates of every list entry up to the
              started one. On the oracle feed (a start for every performed step) that is exactly the started step's
              own gate. On the design feed a missed voice "next" lets the next announced start open the unannounced
              step's gate as well, chosen from the person's true order, which a runtime engine does not know: D is
              the upper bound of a DAG-aware gate on the design feed.
  variant D-own  D's list replayed by OwnGateEngine, a replay-local Engine subclass (assistant/engine.py unchanged):
              a step_start opens only the started step's own gate. Identical to D on the oracle feed; the lower
              bound on the design feed. In both D variants the max_jump filter and sequence ALERTs still read list
              positions, i.e. the person's start order. procedure.validate is run on the canonical (L) procedure
              only: a D list names later entries in verify when the person broke the DAG.
  feeds       oracle: step_start at each annotated start; step_seen at the annotated end (default) or start. At
              equal times a completion is read before a start (tie "seen"; tie "start" reverses it, a sensitivity).
              design: per tier, from designs/<tier>/params.yaml through assistant/sim/perception.py read-only:
              voice "next" at each performed step's start with p = compliance x asr_ok, after VOICE_LATENCY_S; the
              step recogniser reports a performed step with p = recall at end + step_delay() + path latency (the
              published average delay applied to every step, as perception.py does); spurious recognitions at
              fp_per_min over the video's duration, each for a step within 2 of the step in progress (the latest
              started) in step_sequence(): performed steps by start time, each step not performed in its canonical
              slot, so that, as in perception.py, a spurious recognition can name an omitted step. One generator
              per recording, seeded from (seed, crc32(recording id)), shared by every variant and both tiers (common
              random numbers).
  scoring     normal recordings: every ASK and ALERT is false. Missing Step: gate-visible once a DAG successor of
              the step has been performed; caught by an ASK or ALERT about the step at or after the first start of
              such a successor. Order Error: gate-visible only if the tagged step inverts a DAG edge (a DAG
              predecessor started after it, or a DAG successor started before it); caught only by an alert that
              names an inverted edge (an ASK at the step's gate about such a predecessor, an ASK about the step at
              such a successor's gate, or a sequence ALERT pairing the step with one of them), at or after the
              earliest start that inverts an edge. An Order tag on a step that breaks no DAG edge is legal under the
              task graph; it counts as a miss, as does every tag no gate can see. An alert before the error showed
              cannot have seen it (as in assistant/sim/run.py) and is counted as refused. Before commit: by that
              moment + commit_grace (assistant/sim/trace.py) of the step starting then. ASKs are counted as raised;
              the simulator's p_notice is not applied.
No parameter is tuned on this corpus. The one learned quantity (a linear order learned from executed orders, for
the G4 comparison only) is learned on one half of the participants and reported on the other half only.
"""
from __future__ import annotations

import argparse
import bisect
import copy
import csv
import hashlib
import heapq
import io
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

from calc.params import ROOT, load_params, load_requirements, out_dir

from ..engine import Engine, Policy
from ..events import Alert, Obs
from ..procedure import SETTINGS, ErrorMode, Procedure, Step, load_all, validate
from ..sim.perception import VOICE_LATENCY_S, Perception, _record_spec, poisson_quantile, step_delay
from ..sim.run import policy_for
from ..sim.trace import commit_grace

CORPUS_URL = "https://github.com/CaptainCook4D/annotations"
CORPUS_COMMIT = "a8a920a3293c4db27099a20ddbe3a3a9be1283e3"  # remote HEAD on 2026-12-05, committed 2024-08-06
SEVERITY = 3  # item spec: severity 3 for every step unless the corpus says otherwise; it gives no severity
SETTING = "lab_bench"  # ASSUMED: no noise level is published for the CaptainCook4D kitchens (replace: a dBA log)
LOUD_SETTING = "bsc"  # noise sensitivity only: the next louder setting in assistant/procedure.py SETTINGS
SEED = 7
BOOT_DRAWS = 4000
# P16 (cycles/c004/rule-review/P16.md): the sha256 of every file load_corpus parses at CORPUS_COMMIT. A rule input
# (item 6) on an audited path (CYCLE.md Rule 3(4)); --score-json and the results writer refuse a cache that differs.
MANIFEST = Path(__file__).resolve().parent / "corpus_manifest.json"
FP_KEY = "ai.channels.step.fp_per_min"  # item 1: the one design input the value run sets (to f in {design, 0})
VALUE_FEED, VALUE_VARIANT = "design", "D"  # item 1: the value is the design feed, variant D, at SEED
# Item 2: the design keys the value run reads; one missing (or null) refuses the run, so no fallback is used for these
# keys (Perception treats a missing voice or step channel as absent, and policy_for falls back to engine defaults).
# Also required: latency.<ai.channels.step.path> (a leaf or a summed subtree). ai.channels.step.delay_s is optional:
# perception.step_delay() resolves a missing one through the record ai.channels.step.recall cites (its rule ii), else
# through the ASSUMED STORM-PSR stand-in FALLBACK_STEP_DELAY_REF (rule iii, 15.5 s), as the scored simulator does. LoFi
# at HEAD 1eccb8a takes rule iii: the one input of its value not read from designs/lofi/params.yaml besides f. The
# output names the rule in design.delay_rule and the source in design.delay_src (README.md, Open questions).
DESIGN_KEYS = ("ai.channels.voice.compliance", "ai.channels.step.recall", FP_KEY, "ai.channels.step.path",
               "audio.asr_noise_dba", "ai.policy.trust_sequence", "ai.policy.ask_min_severity",
               "ai.policy.cue_min_severity")
TIERS = ("lofi", "hifi")
FEEDS = ("oracle", "design")
VARIANTS = ("L", "D", "D-own")
# error_category_idx.json order. ENGINE_VIEW: the classes a task graph can represent; every other tag is "not
# visible to structure" (it needs a value, a timer, an object or a technique check that a recipe graph does not have).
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


def repo_root() -> Path:
    return ROOT.resolve().parent  # ROOT is arglasses/; the git repository is its parent


def fetch(root: Path | None = None) -> Path:
    """Clone the annotations repo into the cache (outside the repository) unless it is already there."""
    root = Path(root or cache_dir())
    if root.resolve().is_relative_to(repo_root()):
        raise ValueError(f"{root}: the corpus cache must be outside the repository ({repo_root()})")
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

    def descendants(self, n: int) -> set[int]:
        out, todo = set(), list(self.succs[n])
        while todo:
            s = todo.pop()
            if s not in out:
                out.add(s)
                todo += self.succs[s]
        return out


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
    sha256: dict[str, str] = field(default_factory=dict)  # every file load_corpus parsed (path under root) -> sha256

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


def _reader(root: Path, sums: dict[str, str]):
    """read(rel) -> text of root/rel. The bytes are read once, hashed and then parsed, so the sha256 recorded in
    `sums` is the hash of exactly what was parsed (no second read for the manifest check)."""
    def read(rel: str) -> str:
        data = (root / rel).read_bytes()
        sums[rel] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8")
    return read


def load_corpus(root: Path | None = None) -> Corpus:
    """Parse the cached annotations (JSON and CSV only). Corpus.sha256 holds the sha256 of every file parsed, for
    verify_corpus() against corpus_manifest.json."""
    root = Path(root or cache_dir())
    if not (root / "annotation_json" / "error_annotations.json").exists():
        raise FileNotFoundError(f"{root}: no CaptainCook4D annotations; run with --fetch (clones {CORPUS_URL})")
    sums: dict[str, str] = {}
    read = _reader(root, sums)
    id_text = {int(k): v for k, v in json.loads(read("annotation_json/step_idx_description.json")).items()}
    acts = {}
    for row in csv.DictReader(io.StringIO(read("annotation_csv/activity_idx_step_idx.csv"), newline="")):
        acts[int(row["activity_idx"])] = (row["activity_name"],
                                          {int(x) for x in row["step_indices"].split(",") if x.strip()})
    graphs = {a: parse_graph(json.loads(read(f"task_graphs/{graph_file(name)}")), a, name, id_text, ids)
              for a, (name, ids) in acts.items()}
    vinfo = {r["recording_id"]: r
             for r in csv.DictReader(io.StringIO(read("metadata/video_information.csv"), newline=""))}
    csa = "annotation_json/complete_step_annotations.json"
    person_csa = ({k: int(v["person_id"]) for k, v in json.loads(read(csa)).items()} if (root / csa).exists()
                  else {})
    diag = Counter()
    recs = []
    for r in json.loads(read("annotation_json/error_annotations.json")):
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
    return Corpus(root, corpus_commit(root), graphs, recs, dict(diag), dict(sorted(sums.items())))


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
    if variant in ("D", "D-own"):
        return build_procedure(g, started_order(g, rec), check=False)
    raise ValueError(f"variant {variant!r}: one of {VARIANTS}")


class OwnGateEngine(Engine):
    """DAG-aware gate without ground truth: a step_start (or check evidence) opens only the started step's own gate.
    The base engine opens the gates of every list entry up to the started one, so a step its signal skipped is still
    gated; with variant D's list that skipped step is taken from the person's true order (module docstring)."""

    def _start(self, i: int, t: float, out: list, explicit: bool):
        ss = self.s[self.p.steps[i].id]
        if ss.started_t is None:
            ss.started_t = t
            self._gate(i, t, out)
            self._cue(i, t, out)
        self.cur = max(self.cur, i)


ENGINES = {"L": Engine, "D": Engine, "D-own": OwnGateEngine}


# ---------------------------------------------------------------------------------------------------- feeds
def _sorted(ev: list[tuple]) -> list[Obs]:
    """Sort (t, rank, [seq,] Obs) tuples by everything but the Obs (stable for equal keys)."""
    ev.sort(key=lambda x: x[:-1])
    return [x[-1] for x in ev]


def oracle_feed(rec: Recording, seen_at: str = "end", tie: str = "seen") -> list[Obs]:
    """step_start at each annotated start; step_seen at the annotated end (or start). At equal times a completion
    report is read before a start (tie "seen"; tie "start" reads the start first, a sensitivity); steps that start
    together are read in timeline order (canonical position), each start followed at once by its own recognition
    when seen_at is "start"."""
    if seen_at not in ("end", "start"):
        raise ValueError("seen_at: end or start")
    if tie not in ("seen", "start"):
        raise ValueError("tie: seen or start")
    ev = []
    for i, e in enumerate(rec.timeline()):
        k = key(e.node)
        ev.append((e.start, 1, 2 * i, Obs(e.start, "step_start", k, t_cap=e.start, channel="oracle")))
        t, rank, seq = (e.end, 0 if tie == "seen" else 2, 0) if seen_at == "end" else (e.start, 1, 2 * i + 1)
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


def _tagged(src):
    """A data/ reference with its record's spec tag (e.g. UNVERIFIED) appended, as perception.py reports it."""
    if isinstance(src, str) and src.startswith("data/"):
        _, ref = _record_spec(src)
        return ref or src
    return src


def channels(tier: str, params=None, step: bool = True, setting: str = SETTING) -> Channels:
    """`step=False` removes the step recogniser (the critique #13 ablation): voice only. `setting` sets the noise
    level that asr_ok reads (a sensitivity; the replay's setting is SETTING). Every value is read from the design:
    a missing key raises, there are no fallback numbers."""
    params = params if params is not None else load_params(tier)
    dummy = Procedure(id="cc4d-setting", title="setting only", setting=setting, steps=[], errors=[])
    per = Perception(params, load_requirements()["reference"], dummy, np.random.default_rng(0))
    raw = params.raw.get("ai", {}).get("channels", {}) or {}

    def vsrc(chan, k):
        leaf = (raw.get(chan) or {}).get(k)
        return _tagged(leaf.get("src")) if isinstance(leaf, dict) else None

    voice = per.ch.get("voice")
    st = per.ch.get("step") if step else None
    p_next = float(voice["compliance"]) * per.asr_ok if voice is not None else 0.0
    path = (st or {}).get("path", "vlm")
    lat_ms = per.lat.get(path)
    if not lat_ms:
        raise KeyError(f"{tier}: latency.{path} is missing from designs/{tier}/params.yaml")
    return Channels(
        tier=tier, p_next=p_next,
        recall=float(st["recall"]) if st is not None else 0.0,
        fp_per_min=float(st["fp_per_min"]) if st is not None else 0.0,
        delay_s=float(per.step_delay_s) if (st is not None and per.step_delay_s is not None) else 0.0,
        lat_s=lat_ms / 1000,
        src=dict(compliance=vsrc("voice", "compliance"), asr_ok=per.asr_ok, noise_dba=SETTINGS[setting]["noise_dba"],
                 asr_limit_dba=params.get("audio.asr_noise_dba"), recall=vsrc("step", "recall"),
                 fp_per_min=vsrc("step", "fp_per_min"), delay=per.step_delay_src if st is not None else None,
                 path=path, step_channel=st is not None))


def rec_rng(seed: int, rec: Recording) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(rec.id.encode())])


def step_sequence(rec: Recording) -> list[Entry]:
    """The recording's mapped steps as perception.py's trace holds them: performed steps in start order, and each
    step not performed placed where it would have come, i.e. before the first performed step (in start order) that
    comes after it in the canonical order. Spurious recognitions pick their step from this sequence."""
    seq = list(rec.timeline())
    for u in sorted((e for e in rec.entries if not e.timed and e.node is not None), key=lambda e: e.pos):
        if any(x.node == u.node for x in seq):
            continue
        seq.insert(next((i for i, e in enumerate(seq) if e.timed and e.pos > u.pos), len(seq)), u)
    return seq


def design_feed(rec: Recording, ch: Channels, rng: np.random.Generator) -> list[Obs]:
    """The design's voice and step channels sampled over the real timeline. Three draws per performed step, always
    (voice, recognition, latency), so the stream does not depend on recall or on which events fire. A spurious
    recognition names a step within 2 of the step in progress in step_sequence(), which, as in perception.py, can be
    a step that was not performed (and so can hide an omission)."""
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
    seq = step_sequence(rec)
    at = {id(e): i for i, e in enumerate(seq)}
    starts = [e.start for e in tl]
    for _ in range(poisson_quantile(float(frng.random()), ch.fp_per_min * rec.duration_s / 60) if tl else 0):
        tc = float(frng.uniform(0, rec.duration_s))
        cur = at[id(tl[max(bisect.bisect_right(starts, tc) - 1, 0)])]
        j = int(np.clip(cur + frng.integers(-2, 3), 0, len(seq) - 1))
        t = tc + ch.lat_s * float(frng.uniform(0.8, 1.25))
        ev.append((t, _RANK["step_seen"], Obs(t, "step_seen", key(seq[j].node), t_cap=tc, channel="step-fp")))
    return _sorted(ev)


def replay(proc: Procedure, obs: list[Obs], policy: Policy, engine_cls: type[Engine] = Engine) -> list[Alert]:
    """Feed the observations in order. No step has a timer, so Engine.tick has nothing to do."""
    eng = engine_cls(proc, policy)
    out: list[Alert] = []
    for o in obs:
        out += eng.observe(o)
    return out


# ---------------------------------------------------------------------------------------------------- scoring
def order_inversions(rec: Recording, g: Graph, e: Entry) -> tuple[set[int], set[int]]:
    """(ip, is_) for a performed entry: its DAG predecessors started after it, its DAG successors started before it.
    Both empty: the step breaks no DAG edge, so its order is legal under the task graph."""
    if e.node is None or not e.timed:
        return set(), set()
    done = rec.by_node()
    ip = {p for p in g.preds[e.node] if p in done and e.start < done[p].start}
    is_ = {s for s in g.succs[e.node] if s in done and done[s].start < e.start}
    return ip, is_


def error_window(rec: Recording, g: Graph, e: Entry, tag: str) -> tuple[float, float] | None:
    """(moment the error shows in the structure, before-commit deadline); None if no gate can see it."""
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
        ip, is_ = order_inversions(rec, g, e)
        if not ip and not is_:
            return None  # not performed, or legal under the task graph
        b = min(([e] if ip else []) + [done[s] for s in is_], key=lambda x: x.start)
        return b.start, b.start + commit_grace(b.end - b.start)
    raise ValueError(tag)


def catches(a: Alert, k: str, tag: str, ip=(), is_=()) -> bool:
    """Whether alert `a` names the error: Missing Step, any ASK or ALERT about the step; Order Error, only an alert
    that names an inverted DAG edge at the step (ip, is_: step keys from order_inversions)."""
    if a.level not in ("ASK", "ALERT"):
        return False
    if tag == "Missing Step":
        return a.step == k
    gate, seen = a.evidence.get("gate"), a.evidence.get("seen")
    if a.level == "ASK":
        return (gate == k and a.step in ip) or (a.step == k and gate in is_)
    if a.type == "sequence":
        return (a.step in ip and seen == k) or (a.step == k and seen in is_)
    return False


def score_recording(rec: Recording, g: Graph, alerts: list[Alert]) -> dict:
    """Per tagged entry: caught / before commit / refused early, or why no gate can see it. Also how many ASKs and
    ALERTs match a gate-visible tag (their share is the precision of the structural alerts on error recordings), and
    on a normal recording the Missing Step rule applied to every performed step (the chance a gate asks anyway)."""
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
                res["tags"][tag].append(dict(state="legal" if tag == "Order Error" and e.timed else "no_gate"))
                continue
            t0, deadline = w
            ip, is_ = order_inversions(rec, g, e)
            k, ipk, isk = key(e.node), {key(n) for n in ip}, {key(n) for n in is_}
            windows.append((k, tag, t0, ipk, isk))
            hits = [a.t for a in alerts if catches(a, k, tag, ipk, isk)]
            ok = [t for t in hits if t >= t0]
            res["tags"][tag].append(dict(state="scored", caught=bool(ok), before=bool(ok) and min(ok) <= deadline,
                                         refused=len(hits) - len(ok)))
    res["matched"] = sum(any(catches(a, k, tag, ipk, isk) and a.t >= t0 for k, tag, t0, ipk, isk in windows)
                         for a in alerts if a.level in ("ASK", "ALERT"))
    if not rec.is_error:
        done, hits, n = rec.by_node(), 0, 0
        for node in done:
            succ = [done[s].start for s in g.succs[node] if s in done]
            if succ:
                n += 1
                hits += any(catches(a, key(node), "Missing Step") and a.t >= min(succ) for a in alerts)
        res["chance"] = (hits, n)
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


def bootstrap_rate(units: list[tuple[int, float, object]], by: str = "recording", draws: int = BOOT_DRAWS,
                   seed: int = SEED, conf: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval of sum(k) / sum(h) over per-recording units (k, hours, participant).
    by="recording" resamples recordings; by="participant" resamples participants with all their recordings (a unit
    with participant None is its own cluster)."""
    if by == "participant":
        groups = defaultdict(lambda: [0, 0.0])
        for i, (k, h, c) in enumerate(units):
            g = groups[("p", c) if c is not None else ("r", i)]
            g[0] += k
            g[1] += h
        units = [(k, h, None) for k, h in groups.values()]
    elif by != "recording":
        raise ValueError("by: recording or participant")
    if not units:
        return float("nan"), float("nan")
    k = np.array([u[0] for u in units], float)
    h = np.array([u[1] for u in units], float)
    idx = np.random.default_rng(seed).integers(0, len(units), size=(draws, len(units)))
    rates = k[idx].sum(1) / h[idx].sum(1)
    a = 100 * (1 - conf) / 2
    lo, hi = np.percentile(rates, [a, 100 - a])
    return float(lo), float(hi)


def dispersion(units: list[tuple[int, float, object]]) -> float:
    """Pearson chi-square / (n - 1) of per-recording counts against a constant rate (1 for Poisson counts)."""
    k = np.array([u[0] for u in units], float)
    h = np.array([u[1] for u in units], float)
    if len(units) < 2 or k.sum() == 0:
        return float("nan")
    e = h * k.sum() / h.sum()
    return float(((k - e) ** 2 / e).sum() / (len(units) - 1))


def run(corpus: Corpus, tier: str, feed: str, variant: str, seed: int = SEED, seen_at: str = "end",
        policy: Policy | None = None, step: bool = True, recordings: list[Recording] | None = None,
        orders: dict[int, list[int]] | None = None, params=None, tie: str = "seen", setting: str = SETTING) -> dict:
    """Replay every recording once and aggregate. `orders` replaces the canonical L order per activity."""
    params = params if params is not None else load_params(tier)
    policy = policy or policy_for(params)
    ch = channels(tier, params, step=step, setting=setting) if feed == "design" else None
    engine_cls = ENGINES[variant]
    recs = corpus.recordings if recordings is None else recordings
    agg = dict(normal_n=0, normal_h=0.0, asks=0, alerts=0, per_rec={}, units=[], err_n=0, err_h=0.0, err_flags=0,
               err_matched=0, chance=[0, 0])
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
        obs = oracle_feed(rec, seen_at, tie) if feed == "oracle" else design_feed(rec, ch, rec_rng(seed, rec))
        res = score_recording(rec, g, replay(proc, obs, policy, engine_cls))
        if not rec.is_error:
            agg["normal_n"] += 1
            agg["normal_h"] += rec.duration_s / 3600
            agg["asks"] += res["asks"]
            agg["alerts"] += res["alerts"]
            agg["per_rec"][rec.id] = res["asks"]
            agg["units"].append((res["asks"], rec.duration_s / 3600, rec.person_id))
            agg["chance"][0] += res["chance"][0]
            agg["chance"][1] += res["chance"][1]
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
               alerts_ci=garwood(agg["alerts"], h), tier=tier, feed=feed, variant=variant, seen_at=seen_at, tie=tie,
               seed=seed, channels=ch, policy=policy)
    for tag, c in tags.items():
        n = c["scored"] + c["no_gate"] + c["legal"]  # every mapped tagged entry; one no gate can see is a miss
        s = c["scored"]
        agg[tag] = dict(n=n, scored=s, no_gate=c["no_gate"], legal=c["legal"], unmapped=c["unmapped"],
                        caught=c["caught"], before=c["before"], refused=c["refused"],
                        recall=c["caught"] / n if n else float("nan"), recall_ci=wilson(c["caught"], n),
                        before_frac=c["before"] / n if n else float("nan"), before_ci=wilson(c["before"], n),
                        vis_recall=c["caught"] / s if s else float("nan"), vis_recall_ci=wilson(c["caught"], s),
                        vis_before=c["before"] / s if s else float("nan"), vis_before_ci=wilson(c["before"], s))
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
        tie = sum(done[b].start == done[a].end for a, b in edges)
        out["inversion_recs"] += inv > 0
        out["overlap_recs"] += ovl > 0
        out["inversion_edges"] += inv
        out["overlap_edges"] += ovl
        out["tie_edges"] += tie
        out["edges"] += len(edges)
    return dict(out)


def learned_orders(corpus: Corpus, train: list[Recording]) -> dict[int, list[int]]:
    """Per activity, the DAG-legal order closest to the mean relative position of each step in `train` (normal
    recordings only). Used only for the held-out G4 comparison. One heuristic, not the best single list."""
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
    """Counts per tag (tags, not entries: one entry can carry a tag twice), the engine's view of each, how many fall
    on a performed step, and how many a DAG gate can see at all (error_window)."""
    out = {t: Counter() for t in TAGS}
    for r in corpus.recordings:
        g = corpus.graphs[r.activity_id]
        for e in r.entries:
            for t in e.tags:
                c = out.setdefault(t, Counter())
                c["n"] += 1
                c["performed"] += e.timed
                if t in SCORED_TAGS and e.node is not None and error_window(r, g, e, t) is not None:
                    c["gateable"] += 1
    return out


def missing_reach(corpus: Corpus) -> Counter:
    """Mapped Missing Step entries by what a gate could reach: a performed direct DAG successor (gate-visible), else a
    performed later descendant (a gate that verifies transitive predecessors would reach it), else no inner successor
    at all (END follows), else descendants none of which was performed."""
    out = Counter()
    for r in corpus.recordings:
        g = corpus.graphs[r.activity_id]
        done = r.by_node()
        for e in r.entries:
            if "Missing Step" not in e.tags or e.node is None:
                continue
            if any(s in done for s in g.succs[e.node]):
                out["direct"] += 1
            elif any(s in done for s in g.descendants(e.node)):
                out["descendant"] += 1
            elif not g.succs[e.node]:
                out["end_only"] += 1
            else:
                out["none_performed"] += 1
    return out


# ---------------------------------------------------------------------------------------------------- P16 value
class ReplayRefused(RuntimeError):
    """The P16 value run (P16 item 2) or the results writer refuses: nothing is written."""


def load_manifest(path: Path | None = None) -> dict:
    """corpus_manifest.json: {commit, files: {path under the cache: sha256}}. Unreadable or empty: ReplayRefused."""
    path = Path(path or MANIFEST)
    try:
        m = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        raise ReplayRefused(f"corpus manifest {path} unreadable: {e}") from None
    if not isinstance(m, dict) or not isinstance(m.get("files"), dict) or not m["files"]:
        raise ReplayRefused(f"corpus manifest {path} lists no files")
    return m


def manifest_problems(corpus: Corpus, manifest: dict, commit: str | None = None) -> list[str]:
    """Why the parsed corpus is not the pinned one: its HEAD, the manifest's commit, and the sha256 of every file
    load_corpus parsed against the manifest (a file missing from either side counts). [] when everything matches."""
    commit = commit or CORPUS_COMMIT
    out = []
    if corpus.commit != commit:
        out.append(f"cache HEAD {corpus.commit or 'unknown (not a git clone)'} is not the pinned {commit}")
    if manifest.get("commit") != commit:
        out.append(f"the manifest is for commit {manifest.get('commit')}, not the pinned {commit}")
    want, got = manifest.get("files") or {}, corpus.sha256
    missing = sorted(set(want) - set(got))
    extra = sorted(set(got) - set(want))
    changed = sorted(k for k in set(want) & set(got) if want[k] != got[k])
    if changed:
        out.append(f"{len(changed)} parsed file(s) differ from their sha256 in the manifest: {', '.join(changed)}")
    if missing:
        out.append(f"{len(missing)} manifest file(s) were not parsed: {', '.join(missing)}")
    if extra:
        out.append(f"{len(extra)} parsed file(s) are not in the manifest: {', '.join(extra)}")
    return out


def verify_corpus(corpus: Corpus, manifest: dict | Path | None = None, commit: str | None = None) -> dict:
    """The manifest, if the corpus is the pinned commit and every parsed file matches it; else ReplayRefused."""
    m = manifest if isinstance(manifest, dict) else load_manifest(manifest)
    bad = manifest_problems(corpus, m, commit)
    if bad:
        raise ReplayRefused("; ".join(bad))
    return m


def design_inputs(params) -> dict:
    """{key: value} of the design keys the value run reads (DESIGN_KEYS, and latency.<step path> as present). A
    missing or null key raises ReplayRefused: none of these keys falls back to a default (the step report delay may:
    see DESIGN_KEYS and step_delay_rule)."""
    missing, out = [], {}
    for k in DESIGN_KEYS:
        if params.has(k) and params.get(k) is not None:
            out[k] = params.get(k)
        else:
            missing.append(k)
    path = out.get("ai.channels.step.path")
    if path is not None:
        lk = f"latency.{path}"
        if params.has(lk) and params.get(lk) is not None:
            out[lk] = params.get(lk)
        elif params.subtree(lk):
            out[lk] = "summed subtree"
        else:
            missing.append(lk)
    if missing:
        raise ReplayRefused(f"designs/{params.tier}/params.yaml lacks {', '.join(missing)}")
    return out


def step_delay_rule(params) -> str | None:
    """Which rule of assistant.sim.perception.step_delay() sets the step report delay of this design: 'i' (the design's
    ai.channels.step.delay_s), 'ii' (psr_delay_s of the record ai.channels.step.recall cites) or 'iii' (the ASSUMED
    stand-in FALLBACK_STEP_DELAY_REF); None without a step channel."""
    delay, src = step_delay(params)
    if delay is None:
        return None
    if params.has("ai.channels.step.delay_s") and params.get("ai.channels.step.delay_s") is not None:
        return "i: design ai.channels.step.delay_s"
    if str(src).startswith("ASSUMED"):
        return "iii: ASSUMED stand-in FALLBACK_STEP_DELAY_REF (not read from the design)"
    return "ii: psr_delay_s of the record ai.channels.step.recall cites"


def design_fingerprint(params) -> str:
    """sha256 of the design as parsed: json.dumps(params.raw, sort_keys=True, separators=(",", ":"), default=str).
    The scorecard line recomputes it from load_params(tier).raw and prints 'replay not run' for a file computed on
    another design (a stale replay_<tier>.json). Comments and layout do not change it; any value or src does."""
    canon = json.dumps(params.raw, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canon.encode()).hexdigest()


def with_step_fp(params, f: float):
    """A copy of the design with ai.channels.step.fp_per_min set to f (the one input item 1 varies)."""
    p = copy.deepcopy(params)
    step = p.raw["ai"]["channels"]["step"]
    if isinstance(step.get("fp_per_min"), dict):
        step["fp_per_min"]["v"] = f
    else:
        step["fp_per_min"] = f
    if FP_KEY in p.leaves:
        p.leaves[FP_KEY].v = f
    return p


def step_rate(procs: list[Procedure] | None = None) -> dict:
    """R of P16 item 1: the program's step rate, steps / sum over steps of mean dur_s ((lo + hi) / 2) x 3600, over
    every procedure a scored simulator pass loads (assistant.procedure.load_all(), as assistant/sim/run.py does)."""
    procs = load_all() if procs is None else procs
    steps = [s for p in procs for s in p.steps]
    secs = sum((s.dur_s[0] + s.dur_s[1]) / 2 for s in steps)
    if not steps or secs <= 0:
        raise ReplayRefused("no procedure step with a positive mean dur_s: R is undefined")
    return dict(R=len(steps) / secs * 3600, steps=len(steps), seconds=secs, procedures=[p.id for p in procs])


def performed_steps(recs: list[Recording]) -> int:
    """S of P16 item 1: performed (timed, mapped) steps."""
    return sum(len(r.timeline()) for r in recs)


def value_bootstrap(per_rec_by_f: list[dict], recs: list[Recording], rate: float, draws: int = BOOT_DRAWS,
                    seed: int = SEED, conf: float = 0.95) -> tuple[float, float]:
    """Participant-cluster percentile bootstrap of max over f of (A_f / S) x R. Participants are resampled with all
    their recordings, and each draw takes the max over f of the resampled sums (one resample for every f). A recording
    with no person_id is its own cluster. per_rec_by_f: one {recording id: ASKs} per f."""
    clusters: dict[tuple, list[float]] = {}
    for r in recs:
        c = clusters.setdefault(("p", r.person_id) if r.person_id is not None else ("r", r.id),
                                [0.0] * (len(per_rec_by_f) + 1))
        for j, pr in enumerate(per_rec_by_f):
            c[j] += pr[r.id]
        c[-1] += len(r.timeline())
    if not clusters:
        return float("nan"), float("nan")
    arr = np.array(list(clusters.values()), float)
    idx = np.random.default_rng(seed).integers(0, len(arr), size=(draws, len(arr)))
    s = arr[idx].sum(1)
    vals = s[:, :-1].max(1) / s[:, -1] * rate
    a = 100 * (1 - conf) / 2
    lo, hi = np.percentile(vals, [a, 100 - a])
    return float(lo), float(hi)


def _fkey(f: float) -> str:
    return f"{f:g}"


def replay_value(corpus: Corpus, tier: str, params=None, seed: int = SEED, procs: list[Procedure] | None = None,
                 draws: int = BOOT_DRAWS) -> dict:
    """P16 items 1-2: replay_asks_per_hour = max over f in {the design's ai.channels.step.fp_per_min, 0} of
    (A_f / S) x R, with A_f the ASKs on the normal recordings (design feed, variant D, `seed`), S their performed
    steps and R step_rate(). Also the unscored companions: false ASKs/h of D and D-own at both f, and Missing Step
    before-commit of D at both f (every recording). Does not check the corpus pin (score_json does)."""
    params = params if params is not None else load_params(tier)
    inputs = design_inputs(params)
    fingerprint, delay_rule = design_fingerprint(params), step_delay_rule(params)
    f_design = float(inputs[FP_KEY])
    fs = [f_design] + ([0.0] if f_design != 0 else [])
    norm = corpus.normal()
    s_steps = performed_steps(norm)
    if not s_steps:
        raise ReplayRefused("no performed step on the normal recordings: S is 0")
    rate = step_rate(procs)
    runs = {(f, v): run(corpus, tier, VALUE_FEED, v, seed, params=with_step_fp(params, f))
            for f in fs for v in (VALUE_VARIANT, "D-own")}
    a = {f: runs[(f, VALUE_VARIANT)]["asks"] for f in fs}
    vals = {f: a[f] / s_steps * rate["R"] for f in fs}
    f_bind = max(fs, key=vals.get)
    lo, hi = value_bootstrap([runs[(f, VALUE_VARIANT)]["per_rec"] for f in fs], norm, rate["R"], draws, seed)
    ch = runs[(f_design, VALUE_VARIANT)]["channels"]
    ms = {f: runs[(f, VALUE_VARIANT)]["Missing Step"] for f in fs}
    return dict(
        tier=tier, unscored=True, replay_asks_per_hour=vals[f_bind], interval_95=[lo, hi],
        interval_method=(f"participant-cluster percentile bootstrap of the value, {draws} draws, seed {seed}; each "
                         "draw takes the max over f of the resampled (A_f / S) x R"),
        formula="max over f in {design ai.channels.step.fp_per_min, 0} of (A_f / S) x R (P16 item 1)",
        feed=VALUE_FEED, variant=VALUE_VARIANT, seed=seed, binding_f=f_bind,
        runs=[dict(f=f, role="design value" if f == f_design else "floor (f = 0)", A=a[f], value=vals[f],
                   A_D_own=runs[(f, "D-own")]["asks"]) for f in fs],
        A={_fkey(f): a[f] for f in fs}, S=s_steps, R=rate["R"], R_steps=rate["steps"], R_seconds=rate["seconds"],
        R_procedures=rate["procedures"],
        normal_recordings=len(norm), normal_hours=runs[(f_design, VALUE_VARIANT)]["normal_h"],
        false_asks_per_hour_unscored={v: {_fkey(f): runs[(f, v)]["asks_per_h"] for f in fs}
                                      for v in (VALUE_VARIANT, "D-own")},
        missing_step_before_commit=dict(
            variant=VALUE_VARIANT, n=ms[f_design]["n"], by_f={_fkey(f): ms[f]["before_frac"] for f in fs},
            wilson95_by_f={_fkey(f): list(ms[f]["before_ci"]) for f in fs},
            at_binding_f=ms[f_bind]["before_frac"]),
        design=dict(params=f"designs/{tier}/params.yaml", params_raw_sha256=fingerprint, inputs=inputs,
                    p_voice_next=ch.p_next, recall=ch.recall, delay_s=ch.delay_s, delay_rule=delay_rule,
                    delay_src=ch.src.get("delay"), lat_s=ch.lat_s, setting=SETTING, asr_ok=ch.src.get("asr_ok")),
    )


def value_line(res: dict) -> str:
    """The scorecard line of P16 item 3."""
    lo, hi = res["interval_95"]
    return f"CaptainCook4D replay (DRYRUN, unscored): {res['replay_asks_per_hour']:.2f}/h [{lo:.2f}, {hi:.2f}]"


def value_summary(res: dict) -> str:
    fa = res["false_asks_per_hour_unscored"]
    ms = res["missing_step_before_commit"]
    return (f"{res['tier']}: {value_line(res)}; binding f {_fkey(res['binding_f'])}; "
            + ", ".join(f"A_{k} {v}" for k, v in res["A"].items())
            + f"; S {res['S']}; R {res['R']:.2f}/h ({res['R_steps']} steps, {res['R_seconds']:,.1f} s). Printed, "
            "never scored: false ASKs/h " + "; ".join(f"{v} " + ", ".join(f"f {k}: {x:.2f}" for k, x in d.items())
                                                       for v, d in fa.items())
            + f"; Missing Step before-commit ({ms['variant']}, n {ms['n']}) "
            + ", ".join(f"f {k}: {x:.3f}" for k, x in ms["by_f"].items()))


def score_json(tier: str, root: Path | None = None, out: Path | None = None, params=None,
               procs: list[Procedure] | None = None, manifest: Path | None = None, commit: str | None = None,
               code_state: str | None = None, fetch_missing: bool = False) -> Path:
    """P16 item 2: write <out>/replay_<tier>.json (out: $ARGLASSES_OUT, else eval/), first line DRYRUN, then JSON.
    Fails closed: any existing file of that name is removed first, and ReplayRefused is raised with nothing written
    if the cache is missing, its HEAD is not the pinned commit, a parsed file differs from its sha256 in the
    manifest, or a design key the replay reads is missing."""
    out = Path(out) if out is not None else out_dir()
    target = out / f"replay_{tier}.json"
    target.unlink(missing_ok=True)  # a refused run must not leave an older value behind
    mpath = Path(manifest or MANIFEST)
    try:
        root = fetch(root) if fetch_missing else Path(root or cache_dir())
        corpus = load_corpus(root)
    except (OSError, ValueError, KeyError, StopIteration, subprocess.CalledProcessError) as e:
        raise ReplayRefused(f"corpus not loaded: {e}") from None
    m = verify_corpus(corpus, load_manifest(mpath), commit)
    try:
        params = params if params is not None else load_params(tier)
        res = replay_value(corpus, tier, params, SEED, procs)
    except (OSError, KeyError, TypeError, ValueError) as e:
        raise ReplayRefused(f"{tier}: {type(e).__name__}: {e}") from None
    res["corpus"] = dict(url=CORPUS_URL, commit=corpus.commit, manifest="assistant/replay/corpus_manifest.json",
                         manifest_sha256=hashlib.sha256(mpath.read_bytes()).hexdigest(),
                         files_verified=len(m["files"]))
    res["code_state"] = recorded_code_state(code_state)
    res["generated"] = date.today().isoformat()
    res["scorecard_line"] = value_line(res)
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text("DRYRUN\n" + json.dumps(res, indent=1) + "\n")
    os.replace(tmp, target)
    return target


# ---------------------------------------------------------------------------------------------------- report
def _f(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{nd}f}"


def _ci(ci, nd=2):
    return f"[{_f(ci[0], nd)}, {_f(ci[1], nd)}]"


def _rate(r):
    return f"{_f(r['asks_per_h'])} {_ci(r['asks_ci'])}"


def _tagcell(r, tag, what):
    d = r[tag]
    v, ci = {"recall": ("recall", "recall_ci"), "before": ("before_frac", "before_ci"),
             "vis_recall": ("vis_recall", "vis_recall_ci"), "vis_before": ("vis_before", "vis_before_ci")}[what]
    return f"{_f(d[v], 3)} {_ci(d[ci], 3)}"


def _boot(r, by):
    return bootstrap_rate(r["units"], by=by, seed=r["seed"])


def summary_line(r: dict) -> str:
    m, o = r["Missing Step"], r["Order Error"]
    feed = r["feed"] if r["feed"] == "design" else f"oracle(seen at {r['seen_at']}, tie {r['tie']})"
    return (f"{r['tier']} {feed} {r['variant']}: false ASKs/h {_rate(r)} ({r['asks']} in {r['normal_h']:.2f} h, "
            f"{r['normal_n']} normal recordings); ALERTs/h {_f(r['alerts_per_h'])} {_ci(r['alerts_ci'])}; Missing "
            f"Step recall {_tagcell(r, 'Missing Step', 'recall')}, before-commit "
            f"{_tagcell(r, 'Missing Step', 'before')} (n {m['n']}; gate-visible {m['caught']}/{m['scored']}); Order "
            f"recall {_tagcell(r, 'Order Error', 'recall')}, before-commit {_tagcell(r, 'Order Error', 'before')} "
            f"(n {o['n']}; DAG-inverting {o['caught']}/{o['scored']})")


def _intervals_of(r) -> dict:
    return dict(garwood=r["asks_ci"], recording=_boot(r, "recording"), participant=_boot(r, "participant"))


def _anchor_reading(cands: list[tuple[str, dict]]) -> str:
    inside = {kind: [name for name, r in cands if r[kind][0] <= ANCHOR_ASKS_PER_H <= r[kind][1]]
              for kind in ("garwood", "participant")}
    text = []
    for kind, label in (("garwood", "Garwood"), ("participant", "participant-cluster bootstrap")):
        text.append(f"{ANCHOR_ASKS_PER_H} lies inside the {label} 95% interval of "
                    f"{'; '.join(repr(x) for x in inside[kind]) if inside[kind] else 'none of them'}.")
    return " ".join(text) + " "


def write_results(corpus: Corpus, path: Path, seed: int = SEED, code_state: str = "", today: str = "") -> str:
    today = today or date.today().isoformat()
    params = {t: load_params(t) for t in TIERS}
    combos = [(t, f, v) for t in TIERS for f in FEEDS for v in VARIANTS if not (f == "oracle" and v == "D-own")]
    main = {c: run(corpus, *c, seed, params=params[c[0]]) for c in combos}
    own_oracle = run(corpus, "lofi", "oracle", "D-own", seed, params=params["lofi"])
    start = {v: run(corpus, "lofi", "oracle", v, seed, seen_at="start", params=params["lofi"]) for v in ("L", "D")}
    tie_start = run(corpus, "lofi", "oracle", "D", seed, tie="start", params=params["lofi"])
    trust = {c: run(corpus, *c, seed, params=params[c[0]],
                    policy=Policy(**{**policy_for(params[c[0]]).__dict__, "trust_sequence": True})) for c in combos}
    abl = {(t, v): run(corpus, t, "design", v, seed, step=False, params=params[t]) for t in TIERS for v in VARIANTS}
    loud = {v: run(corpus, "lofi", "design", v, seed, params=params["lofi"], setting=LOUD_SETTING)
            for v in ("D", "D-own")}
    norm, err = corpus.normal(), corpus.errored()
    osn = order_stats(corpus, norm)
    ose = order_stats(corpus, err)
    fold_a, fold_b = participant_folds(corpus)
    la, lb = learned_orders(corpus, fold_a), learned_orders(corpus, fold_b)
    held = [("even ids (learned on odd)", fold_b, la), ("odd ids (learned on even)", fold_a, lb)]
    g4_names = (("L canonical", dict(variant="L")), ("L learned", dict(variant="L")), ("D", dict(variant="D")),
                ("D-own", dict(variant="D-own")))
    g4 = {}
    for t, f in [(t, f) for t in TIERS for f in FEEDS]:
        acc = defaultdict(lambda: [0, 0.0])
        for _, recs, orders in held:
            for name, kw in g4_names:
                if f == "oracle" and name == "D-own":
                    continue
                r = run(corpus, t, f, seed=seed, recordings=recs, params=params[t],
                        orders=orders if name == "L learned" else None, **kw)
                acc[name][0] += r["asks"]
                acc[name][1] += r["normal_h"]
        g4[(t, f)] = dict(acc)
    held_recs = fold_a + fold_b
    os_learned = Counter()
    for _, recs, orders in held:
        os_learned.update(order_stats(corpus, recs, orders))
    os_canon_held = order_stats(corpus, held_recs)
    tt = tag_table(corpus)
    reach = missing_reach(corpus)
    ch = {t: channels(t, params[t]) for t in TIERS}
    ch_loud = channels("lofi", params["lofi"], setting=LOUD_SETTING)
    nh = main[("lofi", "oracle", "D")]["normal_h"]
    total_h = sum(r.duration_s for r in corpus.recordings) / 3600
    n_tags = sum(c["n"] for c in tt.values())
    vis = sum(tt[t]["n"] for t in ENGINE_VIEW)
    dag_vis = sum(tt[t]["gateable"] for t in ENGINE_VIEW)
    dups = [(r.id, e.step_id, t) for r in corpus.recordings for e in r.entries for t in SCORED_TAGS
            if e.tags.count(t) > 1]
    L = []
    w = L.append
    problems = corpus_problems(corpus)
    w("DRYRUN")
    w("# CaptainCook4D replay: the engine on real step timelines (unscored, not a measurement)")
    w("")
    w(f"- Code state: {code_state or 'not recorded'}.")
    w(f"- Corpus: {CORPUS_URL} at commit `{corpus.commit or 'unknown'}`"
      f"{'' if corpus.commit == CORPUS_COMMIT else ' (EXPECTED ' + CORPUS_COMMIT + ')'}, read from the cache "
      "outside the repository; "
      + (f"all {len(corpus.sha256)} parsed files match their sha256 in `corpus_manifest.json`." if not problems
         else "DOES NOT MATCH the pin: " + "; ".join(problems) + "."))
    w(f"- Generated {today} by `python3 -m assistant.replay.captaincook --all --results <this file>` (seed {seed}).")
    w("")
    w("The design rows read designs/<tier>/params.yaml at that code state: regenerate this file after any change to a "
      "design's ai.*, audio.asr_noise_dba or latency.* values. Method, mapping and deviations from the item spec: "
      "`README.md` in this directory and the module docstring of `captaincook.py`. This is a replay of annotations "
      "through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs "
      "are not measurements), and nothing here is scored. The scorer never reads this file (P16 item 2); the P16 "
      "value it prints comes from `--score-json`.")
    w("")
    w("## P16 value (DRYRUN; unscored until the P16-2 switch)")
    w("")
    w("`replay_asks_per_hour = max over f in {the design's ai.channels.step.fp_per_min, 0} of (A_f / S) x R` "
      "(cycles/c004/rule-review/P16.md item 1): A_f = ASKs on the normal recordings (design feed, variant D, seed "
      f"{seed}), S = their performed steps, R = the program's step rate from assistant.procedure.load_all(). The same "
      "numbers as `--score-json` at this code state; interval: participant-cluster bootstrap, "
      f"{BOOT_DRAWS} draws. False ASKs/h of D and D-own and Missing Step before-commit are printed, never scored.")
    w("")
    w("| Tier | Value (asks/h) | Participant bootstrap 95% | Binding f | A_f at design f / at 0 | S | R (steps/h) | "
      "False ASKs/h D, design f / 0 | D-own, design f / 0 | Missing Step before-commit, D, design f / 0 |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for t in TIERS:
        try:
            pv = replay_value(corpus, t, params[t], seed)
        except ReplayRefused as e:
            w(f"| {t} | not computed: {e} | | | | | | | | |")
            continue
        fk = list(pv["A"])
        fa = pv["false_asks_per_hour_unscored"]
        msb = pv["missing_step_before_commit"]["by_f"]
        w(f"| {t} | **{pv['replay_asks_per_hour']:.2f}** | {_ci(pv['interval_95'])} | {_fkey(pv['binding_f'])} | "
          + " / ".join(f"{pv['A'][k]} (f {k})" for k in fk) + f" | {pv['S']} | {pv['R']:.2f} | "
          + " / ".join(_f(fa['D'][k]) for k in fk) + " | " + " / ".join(_f(fa['D-own'][k]) for k in fk) + " | "
          + " / ".join(f"{_f(msb[k], 3)}" for k in fk) + f" (n {pv['missing_step_before_commit']['n']}) |")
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
    n_part = len({r.person_id for r in norm if r.person_id is not None})
    w(f"- Participant ids: {corpus.diag.get('person_id_conflicts', 0)} recordings have a different person_id in "
      "video_information.csv and complete_step_annotations.json; they are left out of the participant split (G4 "
      f"learned order) and are their own cluster in the participant bootstrap; "
      f"{sum(r.person_id is None for r in norm)} of them are normal recordings. The normal recordings come from "
      f"{n_part} participants.")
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
        w(f"- {t}: compliance `{c.src['compliance']}`; asr_ok {c.src['asr_ok']} (setting {SETTING}, "
          f"{c.src['noise_dba']} dBA, ASSUMED, against the design's audio.asr_noise_dba {c.src['asr_limit_dba']}); "
          f"recall `{c.src['recall']}`; fp_per_min `{c.src['fp_per_min']}`; delay: {c.src['delay']}. The delay is "
          "the published average applied to every step, as perception.py does (ASSUMED: replace with a per-step "
          "delay distribution from a bench log).")
    w("")
    w("## Table 1: both tiers x {oracle, design} x {L, D, D-own}")
    w("")
    w(f"Normal recordings: {len(norm)} ({nh:.2f} h); every ASK or ALERT on them is false. Rates per hour of video, "
      "Garwood exact 95% bounds (Table 1b gives wider intervals). Recall and before-commit per tagged step entry, "
      "Wilson 95% CIs; n counts every mapped tagged entry, including those no gate can see (a Missing Step with no "
      "performed DAG successor; an Order Error on a step that breaks no DAG edge, which is legal under the task "
      "graph). Table 1c gives the gate-visible subsets. Oracle: step_start at the annotated start, step_seen at the "
      "annotated end; it does not depend on the tier except through the policy, which is the same in both designs "
      "(trust_sequence false, ask_min_severity 2), so the oracle rows of the two tiers are identical. Oracle D-own "
      f"equals oracle D by construction (checked: {own_oracle['asks']} vs {main[('lofi', 'oracle', 'D')]['asks']} "
      f"false ASKs, Missing caught {own_oracle['Missing Step']['caught']} vs "
      f"{main[('lofi', 'oracle', 'D')]['Missing Step']['caught']}, Order caught {own_oracle['Order Error']['caught']}"
      f" vs {main[('lofi', 'oracle', 'D')]['Order Error']['caught']}). On the design feed D is the upper and D-own "
      "the lower bound of a DAG-aware gate (module docstring).")
    w("")
    w("| Tier | Feed | Var | False ASKs | False ASKs/h [95%] | ALERTs/h [95%] | Missing Step recall [95%] | Missing "
      "Step before-commit [95%] | Order recall [95%] | Order before-commit [95%] |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for (t, f, v), r in main.items():
        w(f"| {t} | {f} | {v} | {r['asks']} | {_rate(r)} | {_f(r['alerts_per_h'])} {_ci(r['alerts_ci'])} | "
          f"{_tagcell(r, 'Missing Step', 'recall')} | {_tagcell(r, 'Missing Step', 'before')} | "
          f"{_tagcell(r, 'Order Error', 'recall')} | {_tagcell(r, 'Order Error', 'before')} |")
    r0 = main[("lofi", "oracle", "D")]
    m0, o0 = r0["Missing Step"], r0["Order Error"]
    w("")
    w(f"Denominators: Missing Step n = {m0['n']} entries ({m0['scored']} with a performed DAG successor; "
      f"{m0['no_gate']} without one: {reach['descendant']} have a performed later descendant, which a gate verifying "
      f"transitive predecessors would reach, {reach['end_only']} have only END after them, and "
      f"{reach['none_performed']} have no performed descendant, so only those {reach['end_only'] + reach['none_performed']}"
      f" need a session-end check; {m0['unmapped']} unmapped and left out). Order n = {o0['n']} entries "
      f"({o0['scored']} invert a DAG edge at the tagged step; {o0['legal']} break no DAG edge and count as misses; "
      f"{o0['no_gate']} on a step not performed; {o0['unmapped']} unmapped and left out). n counts tagged entries, "
      "not tags: " + ("; ".join(f"recording {rid} step {sid} carries {tag} twice" for rid, sid, tag in dups)
                      if dups else "no entry carries a tag twice")
      + ". Alerts that name a tagged error but fired before it showed in the structure are refused (they cannot have "
      "seen it): " + "; ".join(f"{t}/{f}/{v} {r['Missing Step']['refused']} Missing, "
                               f"{r['Order Error']['refused']} Order"
                               for (t, f, v), r in main.items() if f == "design" or t == "lofi") + ".")
    w("")
    w("## Table 1b: uncertainty of the false-ASK rate")
    w("")
    w(f"Garwood bounds assume independent (Poisson) events. Per-recording counts are overdispersed (Pearson "
      "chi-square / df below; 1 for Poisson counts), and the normal recordings come from only "
      f"{n_part} participants. The recording bootstrap resamples the {len(norm)} normal recordings; the participant "
      f"bootstrap resamples participants with all their recordings ({BOOT_DRAWS} draws each, seed {seed}, "
      "percentile intervals). The participant interval is the one to use for a new person; with this few "
      "participants it is itself rough. Wilson intervals on recall likewise ignore clustering of tags within "
      "recordings.")
    w("")
    w("| Tier | Feed | Var | False ASKs/h | Garwood 95% | Recording bootstrap 95% | Participant bootstrap 95% | "
      "Dispersion |")
    w("|---|---|---|---|---|---|---|---|")
    ivs = {}
    for c, r in main.items():
        ivs[c] = _intervals_of(r)
        w(f"| {' | '.join(c)} | {_f(r['asks_per_h'])} | {_ci(r['asks_ci'])} | {_ci(ivs[c]['recording'])} | "
          f"{_ci(ivs[c]['participant'])} | {_f(dispersion(r['units']))} |")
    w("")
    w("## Table 1c: gate-visible subsets, and the chance a gate asks anyway")
    w("")
    w("Recall and before-commit on the tags a DAG gate can see at all: Missing Step entries with a performed DAG "
      "successor, and Order Error entries that invert a DAG edge at the tagged step. Chance: the Missing Step rule "
      "applied to every performed step of the normal recordings that has a performed DAG successor (an ASK or ALERT "
      "about the step at or after its first successor's start); every such hit is a false ASK. A gate whose "
      "Missing Step recall is close to its chance rate asks about nearly everything.")
    w("")
    w("| Tier | Feed | Var | Missing (gate-visible) recall | Missing before-commit | Chance (performed steps, normal "
      "recordings) | Order (DAG-inverting) recall | Order before-commit |")
    w("|---|---|---|---|---|---|---|---|")
    for (t, f, v), r in main.items():
        hk, hn = r["chance"]
        w(f"| {t} | {f} | {v} | {_tagcell(r, 'Missing Step', 'vis_recall')} (n {r['Missing Step']['scored']}) | "
          f"{_tagcell(r, 'Missing Step', 'vis_before')} | {_f(hk / hn if hn else float('nan'), 3)} "
          f"{_ci(wilson(hk, hn), 3)} (n {hn}) | {_tagcell(r, 'Order Error', 'vis_recall')} "
          f"(n {r['Order Error']['scored']}) | {_tagcell(r, 'Order Error', 'vis_before')} |")
    w("")
    w(f"Error recordings ({len(err)}): ASKs and ALERTs per hour, and the share of them that name a gate-visible "
      "Missing Step or Order tag of that recording by the rules above (the rest point at steps with no such tag: a "
      "legal overlap, a late recognition, or an error of another class).")
    w("")
    w("| Tier | Feed | Var | ASKs + ALERTs per hour (error recordings) | Share naming a gate-visible tag |")
    w("|---|---|---|---|---|")
    for (t, f, v), r in main.items():
        w(f"| {t} | {f} | {v} | {_f(r['err_flags'] / r['err_h'])} | "
          f"{_f(r['err_matched'] / r['err_flags'] if r['err_flags'] else float('nan'), 3)} |")
    w("")
    w("## Table 2: oracle sensitivities of the gate semantics")
    w("")
    w("| Oracle variant | Var | False ASKs | False ASKs/h [Garwood 95%] | Participant bootstrap 95% | Missing Step "
      "recall | Missing Step before-commit | Order recall | Order before-commit |")
    w("|---|---|---|---|---|---|---|---|---|")
    for label, v, r in [("seen at start", v, r) for v, r in start.items()] + [("seen at end, start read first at "
                                                                              "equal times", "D", tie_start)]:
        w(f"| {label} | {v} | {r['asks']} | {_rate(r)} | {_ci(_boot(r, 'participant'))} | "
          f"{_tagcell(r, 'Missing Step', 'recall')} | {_tagcell(r, 'Missing Step', 'before')} | "
          f"{_tagcell(r, 'Order Error', 'recall')} | {_tagcell(r, 'Order Error', 'before')} |")
    w("")
    w("## Table 3: trust_sequence on (both designs have it off; sequence ALERT load on real timelines)")
    w("")
    w("In D and D-own, sequence ALERTs compare list positions, i.e. the person's own start order, not the DAG.")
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
      f"order: {osn['differs']} of {osn['n']} ({osn['differs'] / max(osn['n'], 1):.3f}); error recordings: "
      f"{ose['differs']} of {ose['n']}.")
    w(f"- Normal recordings that start a successor before a DAG predecessor starts (an inversion of a DAG edge): "
      f"{osn['inversion_recs']} of {osn['n']} ({osn['inversion_edges']} of {osn['edges']} edges); before a DAG "
      f"predecessor ends (overlap): {osn['overlap_recs']} of {osn['n']} ({osn['overlap_edges']} edges); exactly at "
      f"its end: {osn['tie_edges']} edges. The task graphs therefore hold for start order on most normal "
      "recordings, but not for completion before the next start. These counts are conditional on the repeated-step "
      "rule (README.md, mapping), which cannot invert an edge between two occurrences of the same step.")
    w("")
    w("| Tier | Feed | False ASKs/h, L | D | D-own | L - D per hour | L - D-own per hour | L - D false ASKs "
      "(normal) | Normal recordings with more false ASKs in L than D |")
    w("|---|---|---|---|---|---|---|---|---|")
    for t, f in [(t, f) for t in TIERS for f in FEEDS]:
        rl, rd = main[(t, f, "L")], main[(t, f, "D")]
        ro = main.get((t, f, "D-own"), rd)
        more = sum(rl["per_rec"][k] > rd["per_rec"][k] for k in rl["per_rec"])
        w(f"| {t} | {f} | {_f(rl['asks_per_h'])} | {_f(rd['asks_per_h'])} | {_f(ro['asks_per_h'])} | "
          f"{_f(rl['asks_per_h'] - rd['asks_per_h'])} | {_f(rl['asks_per_h'] - ro['asks_per_h'])} | "
          f"{rl['asks'] - rd['asks']} | {more} of {rl['normal_n']} |")
    w("")
    w(f"Learned order, held out by participant: per activity, a DAG-legal order closest to the mean relative position "
      f"of each step (one heuristic), learned on the normal recordings of one half of the participants (odd vs even "
      f"person_id) and evaluated on the other half only; {len(held_recs)} normal recordings "
      f"({len(corpus.normal()) - len(held_recs)} left out for a person_id conflict). Held-out recordings whose "
      f"executed order differs from the learned order: {os_learned.get('differs', 0)} of {os_learned.get('n', 0)}; "
      f"from the canonical order: {os_canon_held.get('differs', 0)} of {os_canon_held.get('n', 0)}.")
    w("")
    w("| Tier | Feed | False ASKs/h, L canonical | L learned (held out) | D | D-own |")
    w("|---|---|---|---|---|---|")
    for (t, f), acc in g4.items():
        cells = []
        for name, _ in g4_names:
            k, h = acc.get(name, acc["D"])
            cells.append(f"{k / h:.2f} {_ci(garwood(k, h))}" if h else "n/a")
        w(f"| {t} | {f} | " + " | ".join(cells) + " |")
    w("")
    rate = {k: (v[0] / v[1] if v[1] else float("nan")) for k, v in g4[("lofi", "oracle")].items()}
    w(f"Reading (oracle): of the {_f(rate['L canonical'] - rate['D'])} false ASKs/h that the canonical linear order "
      f"adds over the DAG-aware gate, {_f(rate['L canonical'] - rate['L learned'])} go away with a linear order "
      f"learned from other participants, and {_f(rate['L learned'] - rate['D'])} remain with this learned list. "
      "That is an upper bound on what the best single list would leave, not a floor: the list comes from one "
      "heuristic learned on half of the participants, and a better single list may exist. The DAG-aware gate "
      "removes all of it.")
    w("")
    w("## Why the design feeds ask so often")
    w("")
    gaps = np.array([d[b].start - d[a].end for r in norm for d in [r.by_node()]
                     for b in corpus.graphs[r.activity_id].nodes for a in corpus.graphs[r.activity_id].preds[b]
                     if a in d and b in d])
    if len(gaps):
        q = np.percentile(gaps, [10, 25, 50, 75, 90])

        def room(t):
            return float((gaps + VOICE_LATENCY_S >= ch[t].delay_s + ch[t].lat_s).mean())

        w(f"On normal recordings, the time from a DAG predecessor's annotated end to its successor's start "
          f"({len(gaps)} edges) has percentiles 10/25/50/75/90 = " + " / ".join(f"{x:.1f}" for x in q) + " s; "
          f"{(gaps < 0).mean():.3f} of edges overlap. A step whose only check is 'step' is confirmed only by a "
          "recognition, which the design reports after the step ends (perception.py, step-report timing). With the "
          f"voice feed the successor's gate opens {VOICE_LATENCY_S} s after its start (voice_latency_s, "
          "assistant/sim/model.yaml). Share of edges that leave time for the report before that gate opens: "
          + "; ".join(f"{t} {room(t):.3f} (delay {ch[t].delay_s:.1f} s + mean latency {ch[t].lat_s:.2f} s), times "
                      f"recall {ch[t].recall:.3f} = {room(t) * ch[t].recall:.3f}" for t in TIERS)
          + ". The delay is applied as a constant (the published average), so this share is a sharp threshold; a "
          "spread of delays would smooth it. The other gate checks find no positive evidence and ask, unless a "
          "spurious recognition happened to mark the predecessor seen. Table 4 shows the same from the other side: "
          "without the recogniser every gate asks, and recall does not fall.")
    w("")
    w("## Error tags: what the structure can see")
    w("")
    w("Tags, not entries (one entry carries Order Error twice). Gate-visible: Missing Step with a performed DAG "
      "successor; Order Error that inverts a DAG edge at the tagged step.")
    w("")
    w("| Tag | Tags | Engine view | On a performed step | Gate-visible |")
    w("|---|---|---|---|---|")
    for t in TAGS:
        c = tt[t]
        view = ENGINE_VIEW.get(t, "not visible to structure")
        w(f"| {t} | {c['n']} | {view} | {c['performed']} | {c['gateable'] if t in SCORED_TAGS else '-'} |")
    w("")
    w(f"Visible share: {vis} of {n_tags} tags = {vis / max(n_tags, 1):.3f} are Missing Step or Order Error, the two "
      f"classes a task graph can represent. Of these, {dag_vis} ({dag_vis / max(n_tags, 1):.3f} of all tags) are "
      "visible to a DAG gate at all: Missing Step with a performed successor plus Order Error that inverts a DAG "
      "edge at the tagged step. The other Order tags are legal under the task graph. The remaining "
      f"{n_tags - vis} tags ({(n_tags - vis) / max(n_tags, 1):.3f}) need a value, timer, object or technique check "
      "that a recipe graph does not carry (data/error-base-rates.yaml#mix-captaincook4d-error-tags gives the same "
      "per-class counts). Shares, not rates: the errors were induced by protocol.")
    w("")
    ra, rs, rl_ = main[("lofi", "oracle", "D")], start["D"], main[("lofi", "oracle", "L")]
    cands = [("D, seen at end", dict(ivs[("lofi", "oracle", "D")])),
             ("D, seen at start", _intervals_of(rs)),
             ("D, seen at end, start read first at equal times", _intervals_of(tie_start)),
             ("L, seen at end", dict(ivs[("lofi", "oracle", "L")]))]
    w("## The 3.3 false ASKs/h anchor")
    w("")
    w(f"The item spec quotes about {ANCHOR_ASKS_PER_H} false ASKs/h from a crude planner prototype (oracle feed, "
      f"DAG-predecessor gates; its code was not kept). This replay gives {_f(ra['asks_per_h'])} "
      f"(Garwood {_ci(ra['asks_ci'])}, participant bootstrap {_ci(cands[0][1]['participant'])}) for the DAG-aware "
      f"variant when a predecessor counts as seen at its annotated end and a completion is read before a start at "
      f"equal times; {_f(tie_start['asks_per_h'])} ({_ci(tie_start['asks_ci'])}, "
      f"{_ci(cands[2][1]['participant'])}) when a start is read first at equal times ({osn['tie_edges']} "
      f"normal-recording edges have a successor starting exactly at its predecessor's end); "
      f"{_f(rs['asks_per_h'])} ({_ci(rs['asks_ci'])}, {_ci(cands[1][1]['participant'])}) when a predecessor counts "
      f"as seen at its start; and {_f(rl_['asks_per_h'])} ({_ci(rl_['asks_ci'])}, {_ci(cands[3][1]['participant'])})"
      " for the linear variant. " + _anchor_reading(cands)
      + "The figure is therefore consistent with a DAG-predecessor gate that counts a predecessor as done once its "
      "annotated end has passed; without the prototype's code this matches the number, not the method, and the "
      f"match depends on the tie rule. The gate semantics decide the number: {osn['overlap_recs']} of {osn['n']} "
      f"normal recordings start a step before a DAG predecessor has ended, but only {osn['inversion_recs']} start it "
      "before the predecessor started. Other differences the prototype may have had: hours from the annotated span "
      f"instead of the video length ({sum(r.duration_s for r in norm) / 3600:.2f} h of video vs "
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
    w("- Variant D emulates a DAG-aware gate by listing steps in the order the person started them; with the design "
      "feed a missed voice 'next' lets the next announced start open the unannounced step's gate, chosen from the "
      "person's true order (an upper bound). D-own opens only the announced step's gate (a lower bound). A DAG-aware "
      "engine's design-feed false ASKs and recall lie between them: false ASKs/h "
      + "; ".join(f"{t} {_f(main[(t, 'design', 'D-own')]['asks_per_h'])}-{_f(main[(t, 'design', 'D')]['asks_per_h'])}"
                  for t in TIERS)
      + "; Missing Step recall "
      + "; ".join(f"{t} {_f(main[(t, 'design', 'D-own')]['Missing Step']['recall'], 3)}-"
                  f"{_f(main[(t, 'design', 'D')]['Missing Step']['recall'], 3)}" for t in TIERS)
      + ". In both, the max_jump filter and sequence ALERTs read list positions (the person's start order).")
    w(f"- Kitchen noise is ASSUMED to be setting {SETTING} ({SETTINGS[SETTING]['noise_dba']} dBA). LoFi's ASR limit "
      f"is {ch['lofi'].src['asr_limit_dba']} dBA (designs/lofi/params.yaml audio.asr_noise_dba); in a kitchen above "
      f"it asr_ok falls to {ch_loud.src['asr_ok']} (assistant/sim/model.yaml asr_ok_over_spec). At setting "
      f"{LOUD_SETTING} ({SETTINGS[LOUD_SETTING]['noise_dba']} dBA) LoFi P(voice next) is {ch_loud.p_next:.3f} and "
      "the LoFi design rows become: "
      + "; ".join(f"{v} {_rate(r)} false ASKs/h, Missing Step recall {_f(r['Missing Step']['recall'], 3)}, "
                  f"before-commit {_f(r['Missing Step']['before_frac'], 3)}" for v, r in loud.items())
      + f". HiFi's limit is {ch['hifi'].src['asr_limit_dba']} dBA.")
    fp_note = []
    steps_per_min = sum(len(r.timeline()) for r in norm) / max(sum(r.duration_s for r in norm) / 60, 1e-9)
    for t in TIERS:
        src = str(ch[t].src["fp_per_min"] or "")
        if "fp_per_min_program_rate" in src:
            per_step, ref = _record_spec(src.split()[0], "fp_per_step")
            if per_step is not None:
                fp_note.append(f"{t} step fp_per_min {ch[t].fp_per_min:g} is `{ref}` x the program's step rate "
                               f"(`{src}`). The normal recordings here run {steps_per_min:.3f} performed steps/min, at "
                               f"which the same per-step rate gives {float(per_step) * steps_per_min:.3f}/min.")
    if fp_note:
        w("- " + " ".join(fp_note) + " The design value is used unchanged (no tuning on this corpus, critique #17).")
    w("- ASKs are counted as raised, not as heeded: the simulator's p_notice (0.8, assistant/sim/model.yaml) is not "
      "applied to recall here.")
    w("- One draw of the design feed per recording (seed above). No interval here covers the spread between seeds; "
      "Table 1b covers the spread between recordings and between participants.")
    text = "\n".join(L) + "\n"
    Path(path).write_text(text)
    return text


# ---------------------------------------------------------------------------------------------------- CLI
def _code_state() -> str:
    """'git <commit>, dirty: yes (<n> uncommitted paths under arglasses/)' or '..., dirty: no'; '' outside git."""
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "."], capture_output=True,
                               text=True, check=True).stdout.splitlines()
        return f"git {head}, dirty: " + (f"yes ({len(dirty)} uncommitted paths under arglasses/)" if dirty else "no")
    except (OSError, subprocess.CalledProcessError):
        return ""


def recorded_code_state(note: str | None = None) -> str:
    """The code state a results or score file records. Inside a git checkout it is always _code_state() (commit and
    dirty flag); --code-state text is then appended as a note and never replaces it. The text alone is used only
    outside git (a git archive snapshot), where nothing else can name the code state."""
    st = _code_state()
    if note is None:
        return st or "not recorded"
    return f"{st}; note: {note}" if st else note


def corpus_problems(corpus: Corpus) -> list[str]:
    """manifest_problems against the committed manifest; an unreadable manifest is itself a problem."""
    try:
        return manifest_problems(corpus, load_manifest(), CORPUS_COMMIT)
    except ReplayRefused as e:
        return [str(e)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tier", choices=TIERS, default="lofi")
    ap.add_argument("--feed", choices=FEEDS, default="oracle")
    ap.add_argument("--variant", choices=VARIANTS, default="D")
    ap.add_argument("--seen-at", choices=("end", "start"), default="end",
                    help="oracle feed: when a step counts as seen")
    ap.add_argument("--tie", choices=("seen", "start"), default="seen",
                    help="oracle feed, seen at end: which is read first when a start and a completion coincide")
    ap.add_argument("--no-step", action="store_true", help="design feed without the step recogniser (voice only)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--cache", type=Path, default=None,
                    help="corpus directory (default: $ARGLASSES_CACHE/captaincook4d, "
                         "else ~/.cache/arglasses/captaincook4d)")
    ap.add_argument("--fetch", action="store_true", help="clone the annotations into the cache if missing")
    ap.add_argument("--all", action="store_true", help="every tier x feed x variant, plus the sensitivity tables")
    ap.add_argument("--results", type=Path, default=None, help="with --all: write the DRYRUN results file here")
    ap.add_argument("--code-state", default=None,
                    help="outside a git checkout (a git archive snapshot): text recorded as the code state in the "
                         "results or score file; inside one it is appended as a note to the git commit and dirty "
                         "flag, which it never replaces")
    ap.add_argument("--allow-other-commit", action="store_true",
                    help="write the results file even if the corpus is not at CORPUS_COMMIT or differs from "
                         "corpus_manifest.json (the header flags it); never applies to --score-json")
    ap.add_argument("--score-json", action="store_true",
                    help="P16: write $ARGLASSES_OUT/replay_<tier>.json (eval/ when unset), first line DRYRUN; "
                         "design feed, variant D and seed 7 are fixed by the rule; exits non-zero and writes no "
                         "file if the corpus or the design fails a check")
    a = ap.parse_args(argv)
    if a.score_json:
        if a.seed != SEED:
            (out_dir() / f"replay_{a.tier}.json").unlink(missing_ok=True)  # fail closed: no older value left behind
            raise SystemExit(f"--score-json runs at the rule's seed {SEED} (P16 item 1); --seed {a.seed} refused")
        try:
            path = score_json(a.tier, a.cache, code_state=a.code_state, fetch_missing=a.fetch)
        except ReplayRefused as e:
            raise SystemExit(f"replay refused ({a.tier}), no file written: {e}")
        print(value_summary(json.loads(path.read_text().split("\n", 1)[1])))
        print(f"wrote {path}")
        return
    root = fetch(a.cache) if a.fetch else Path(a.cache or cache_dir())
    corpus = load_corpus(root)
    problems = corpus_problems(corpus)
    if problems:
        msg = "; ".join(problems)
        if a.all and a.results is not None and not a.allow_other_commit:
            raise SystemExit(f"{msg}; refusing to write {a.results} (pass --allow-other-commit to override)")
        print(f"note: {msg}")
    if a.all:
        text = write_results(corpus, a.results or Path(os.devnull), a.seed, recorded_code_state(a.code_state))
        print(text if a.results is None else f"wrote {a.results}")
        return
    r = run(corpus, a.tier, a.feed, a.variant, a.seed, seen_at=a.seen_at, step=not a.no_step, tie=a.tie)
    print(summary_line(r))


if __name__ == "__main__":
    main()
