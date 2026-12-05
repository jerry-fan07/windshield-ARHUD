"""Replay the engine on EgoOops's real step timelines: a lab-like corpus with real mistakes (unscored; files: DRYRUN).

    python3 -m assistant.replay.egooops --fetch        # clone the annotations into the cache once, then run both tiers
    python3 -m assistant.replay.egooops                # $ARGLASSES_OUT/egooops_<tier>.json + assistant/replay/EGOOOPS.md
    python3 -m assistant.replay.egooops --tier lofi --no-results

Corpus. github.com/Y-Haneji/EgoOops-annotations at CORPUS_COMMIT (CC BY-SA 4.0, "EgoOops by Yuto Haneji"), cloned
into $ARGLASSES_CACHE/egooops, or ~/.cache/arglasses/egooops when ARGLASSES_CACHE is unset. The clone is untrusted
data: this module reads the bytes of the files named in MANIFEST, checks each against its sha256, and parses the JSON
ones with json.loads. It never imports, executes or writes anything from the cache; subprocess runs git only (clone,
rev-parse). Fail closed: a cache inside the repository, a HEAD other than CORPUS_COMMIT, a missing file or a sha256
that differs from MANIFEST raises ReplayRefused, and the CLI then exits non-zero having written nothing (a stale
egooops_<tier>.json of the requested tiers is removed first). No annotation text or per-video data is written to the
repository: EGOOOPS.md and the JSON hold counts and rates only.

What is replayed (EGOOOPS.md, "Method", gives the reasons and the deviations from the item spec):
  timelines   meta/metadata.json: videos[] = {task_id, video_id, segments[]}, segment = {startTime, endTime (s),
              instruction (zero-based index into instructions[task_id]), labels (mistake class indices; empty = a
              correct step), caption}. instruction = -1 is undocumented in the README; it marks an extra action that
              is not a step of the text (the paper supplement's "undefined" segments, e.g. a wrong grasp or a
              correction). It is never used as a list index (instructions[-1] would be the last step).
  procedure   one in-memory assistant.procedure.Procedure per task: one step per instruction (generic names, no
              annotation text), checks 'step' only, a linear verify chain (step i verifies step i-1), one omission
              error mode per step with severity 3 (the corpus gives no severity), setting lab_bench (ASSUMED: the
              paper gives no noise level for the recording room). Linear because each EgoOops text is one numbered
              list and the corpus has no task graph: a structural choice, not a tuned one.
  feeds       oracle: step_start at each segment start of a step (-1 segments give nothing); step_seen at the
              segment end (as captaincook.py's oracle; a completion is read before a start at equal times). The
              item spec names only the start; seen_at="none" (start only) and "start" are reported as sensitivities.
              design: per tier, from designs/<tier>/params.yaml through assistant/sim/perception.py read-only, as
              captaincook.py's design_feed does: voice "next" at each step segment's start with p = compliance x
              asr_ok, after VOICE_LATENCY_S; the step recogniser reports a step segment with p = recall at end +
              step_delay() + path latency x U(0.8, 1.25); spurious recognitions at fp_per_min over the annotated span
              (0 to the last segment end), each naming a step within 2 of the one in progress in step_sequence().
              Three draws per step segment always; one generator per video seeded from (seed, crc32(video id)).
              design_fp0 repeats the design feed with fp_per_min = 0 (common random numbers): spurious recognitions
              confirm steps, so a noisier recogniser lowers the ASK count (P16, cycles/c004/rule-review/P16.md).
  false ASK   an ASK about a step that has at least one correctly performed segment (labels empty) in that video
              (item spec 4(a)). Split into "after done" (a correct segment of the step ended at or before the ASK)
              and "early" (the ASK came before any correct segment of the step ended: an order deviation of a step
              done right later). Other ASKs are about an instruction with no segment in the video ("missing", the
              supplement's Missing order mistake) or about a step whose only segments carry a mistake label.
              A false "after done" ASK is "report pending" when a true recognition of the step (channel step or
              oracle, not step-fp) arrives after the ASK: the gate opened before the delayed report, not because the
              recogniser missed the step. design_nodelay (delay and path latency 0) is a diagnostic of that split,
              never a value to set.
  rates       per hour of annotated span: sum over videos of the last segment end (video lengths are not in the
              repository; the paper's 6.8 h counts whole trimmed videos). Garwood exact 95% bounds; a video-cluster
              bootstrap (BOOT_DRAWS, seed 7), because ASKs cluster by video. No participant bootstrap: the release
              has no participant id. Shares carry Wilson 95% intervals.
No parameter is tuned on this corpus. Any later use of these numbers to set an engine or design value needs its own
Rule-changes entry and, as P16 item 7 requires for CaptainCook4D, either a non-EgoOops source or a choice made on one
held-out half of the videos (no participant id is released: odd/even video index within each task), with only the
other half used to report it.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import os
import subprocess
import zlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

import numpy as np
from scipy import stats

from calc.params import ROOT, load_params, load_requirements, out_dir

from ..engine import Engine, Policy
from ..events import Alert, Obs
from ..procedure import SETTINGS, ErrorMode, Procedure, Step, load_all, validate
from ..sim.perception import VOICE_LATENCY_S, Perception, _record_spec, poisson_quantile
from ..sim.run import policy_for

CORPUS_URL = "https://github.com/Y-Haneji/EgoOops-annotations"
CORPUS_COMMIT = "ec0746d4dd71efad43437235a6e04ebf6f1ccf8e"  # main on 2026-12-05 (git ls-remote), committed 2025-12-27
RAW = f"https://raw.githubusercontent.com/Y-Haneji/EgoOops-annotations/{CORPUS_COMMIT}/"
PAPER = ("https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_"
         "Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf")
SUPPLEMENT = ("https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_"
              "supplemental.pdf")
META = "meta/metadata.json"
CLASSES_FILE = "meta/mistake_classes.json"
QR_DIR = "meta/microqr/"
# sha256 of every file read, at CORPUS_COMMIT (sha256sum of a clone on 2026-12-05; raw.githubusercontent.com gives the
# same bytes). LICENSE is hashed, not parsed: it pins the licence text this module's outputs credit.
MANIFEST = {
    "LICENSE": "23ee78c8bae49cf08ea2f0c84945c66b987ebe4520881fb51b3dad4fb43d07c2",
    "meta/metadata.json": "c17ec048774a42f5c7d65b483f93ecc429baec3dcc8c0820741a8e4c99792789",
    "meta/mistake_classes.json": "e9978df7d59ecdc0d0a137fa6af1ef28761cd181c4aae65775e2b12bff141cd4",
    "meta/microqr/blacklight.json": "1f5ae29ce9c3d1b2cc4aed846ec7bf75e7e99a942612d37e3914dfdfd2e8af95",
    "meta/microqr/cardboard.json": "bddf47b05a8cc8de93543218b9aa69747a98f1eeba723025309520b4029084b8",
    "meta/microqr/electronics.json": "e8c1ff2985352c06028039aa74077526e6ca9cde58b0c2abc14020b20ff4ff9c",
    "meta/microqr/ion.json": "3363e4e3016b9c5bd2b775a0613d3faaf530f8e35127942df2964443d6b6c48b",
    "meta/microqr/tsumiki.json": "4a923b979132547caaaf259ce1f2000cc3572c29034da50b6789c59a4920810e",
}
SEED = 7
SEVERITY = 3  # the corpus gives no severity; every step gets the same one (as captaincook.py)
SETTING = "lab_bench"  # ASSUMED: no noise level is published for the EgoOops recording room (replace: a dBA record)
CHEMISTRY = ("blacklight", "ion")  # paper: colour mixture (CM) and ionic reaction (IR) experiments
BOOT_DRAWS = 4000
TIERS = ("lofi", "hifi")
RUNS = ("oracle", "design", "design_fp0")
# design_nodelay: the design feed with the recogniser's report delay and path latency set to 0 (common random
# numbers), a diagnostic of how many false ASKs come from the gate opening before a delayed report. Never a value to set.
SENSITIVITIES = ("oracle_seen_at_start", "oracle_start_only", "design_nodelay")
_RANK = {"step_seen": 0, "step_start": 1}  # at equal times a completion report is read before the next start
# Mistake classes by index of meta/mistake_classes.json (= paper label - 1; the json at CORPUS_COMMIT is pinned by
# MANIFEST). Short names and definitions: paper Sec. 3.1, PAPER#page=3. "check" is the evidence a detector would need,
# a judgement on those definitions (EGOOOPS.md Table B): no class is a missing or reordered step, so none is visible
# to a step gate, which asks only when a verified step has no recognition (assistant/engine.py Engine._gate).
CLASS_INFO = (
    ("Object", "object", "executes a step with a different object than the text (or the wrong number of objects)"),
    ("Mispick", "object", "picks up a wrong object, notices and releases it without using it (no step executed)"),
    ("Correction", "none", "recognises and corrects an earlier step executed the wrong way (the fix, not the error)"),
    ("Accident", "technique", "an accidental happening, mainly from carelessness (e.g. dropping copper plates on the "
                              "table, supplement Fig. 10c, #page=4; accidentally cutting off cardboard, #page=1)"),
    ("Way", "technique or value", "the correct object, but the step done in a way that misaligns with the text"),
    ("Others", "mixed", "other mistakes, and segments with several mistakes at once"),
)
MISPICK, OBJECT = 1, 0
# Item spec counts (planner, from meta/metadata.json at CORPUS_COMMIT): checked, and any difference is reported.
EXPECTED = dict(videos=50, segments=538, mistakes=95, classes={0: 20, 1: 24, 2: 7, 3: 11, 4: 21, 5: 12})
# Paper per-task rows: (segments, steps per text) from Table 2 (PAPER#page=4) and class counts from Table 3
# (PAPER#page=5), to match dataset task ids to the paper's task names by their counts; and the average video length
# in minutes (Table 2), whose sum x 10 videos is the paper's 6.8 h (Table 1, PAPER#page=2): the per-hour-of-video
# denominator, since the video lengths themselves are not in the repository.
PAPER_ROWS = {"EC electrical circuits": ((98, 8, (9, 5, 1, 2, 3, 2)), 3.2),
              "CM colour mixture": ((91, 8, (4, 8, 0, 2, 5, 3)), 4.4),
              "IR ionic reaction": ((95, 9, (0, 3, 1, 5, 6, 4)), 5.4),
              "BB building blocks": ((87, 7, (2, 5, 5, 1, 5, 1)), 1.9),
              "CB cardboard crafts": ((167, 14, (5, 3, 0, 1, 2, 2)), 26.1)}
# P16's printed CaptainCook4D values (cycles/c004/rule-review/P16.md, "P16-1 ... Before/after", judge's run at
# 8c8aeea): ASKs on the 164 normal recordings, design feed, variant D, seed 7, at the design's fp_per_min and at 0,
# over S = 2432 performed steps. They hold only while the inputs below equal those of 8c8aeea; cc4d_comparable()
# checks that at run time, so a regenerated EGOOOPS.md never claims a comparability it has not checked.
CC4D_P16_STATE = "8c8aeea"
CC4D_P16 = {"lofi": dict(a_design=433, a_fp0=1625, s=2432, value=13.89, ci=(13.38, 14.32)),
            "hifi": dict(a_design=1277, a_fp0=1346, s=2432, value=11.50, ci=(11.07, 11.89))}
# sha256 of the code P16's CaptainCook4D run executed (`git show 8c8aeea:arglasses/<path> | sha256sum`)...
CC4D_P16_CODE = {
    "assistant/engine.py": "43469db59f4eec147ef57d2e43c84be6d943cf42a120f38a7bc1f1e2f1e7b148",
    "assistant/replay/captaincook.py": "624adaece064e90cb6b82f4b3c8a34307027f05435bf21e75bb1a3db27ffd0ce",
    "assistant/sim/perception.py": "3adf5c951e30f7b5aab4c529ca28af1265f1410c3c56ecefdc179ee62d3bffc2",
    "assistant/sim/run.py": "a1a9436986d8b5daab671cebb7db97a83b50827a8b1049b3ddf352657478e611",
    "assistant/procedure.py": "2a3244e2d796e515c51b240e20f526363cc06d72699ca1c113634d10f9abf9dd",
}
# ... and the design inputs it read, as this module's channels() resolves them at 8c8aeea (= 1eccb8a; setting
# lab_bench, so p_next is EgoOops's, which moves with the design's compliance, audio limit and the ASR model), the
# tier's policy_for() fields, and P16's R (load_all(): 66 steps, 11432.5 s).
CC4D_P16_DESIGN = {
    "lofi": dict(p_next=0.7178, recall=0.433, fp_per_min=1.96, delay_s=15.5, lat_s=3.516, asr_limit_dba=63.8),
    "hifi": dict(p_next=0.9215, recall=0.816, fp_per_min=0.064, delay_s=20.4, lat_s=0.41291, asr_limit_dba=88),
}
CC4D_P16_POLICY = dict(trust_sequence=False, max_jump=3, ask_min_severity=2, cue_min_severity=2, well_alerts=False,
                       well_evidence_frac=0.9)
CC4D_P16_R = dict(steps=66, dur_s=11432.5)
# CaptainCook4D false ASKs/h, design feed, seed 7: linear list L, DAG-aware bounds D and D-own. Cycle-3 designs:
# assistant/replay/RESULTS.md as committed at 1eccb8a, Table 1, generated at code state ee48086. Cycle-4 designs:
# assistant/replay/README.md at 1eccb8a, "Design rows after the cycle-3 design items" (D and D-own equal P16's re-check
# at 8c8aeea, P16.md rows A1 and A3).
CC4D_LINEAR = {"cycle 3 (ee48086)": dict(lofi=(33.90, 31.35, 25.38), hifi=(27.00, 23.25, 20.24)),
               "cycle 4 (8c8aeea = 1eccb8a)": dict(lofi=(13.53, 9.13, 7.78), hifi=(30.57, 26.92, 26.06))}
# The annotations README's conversion table (RAW + "README.md"), which files blacklight under IR.
README_TASK = {"blacklight": "IR", "cardboard": "CB", "electronics": "EC", "ion": "IR", "tsumiki": "BB"}
DEFERRAL_S = (2.0, 4.0, 6.0, 8.0, 10.0, 15.0)  # hold-until-use windows tabulated for the mispick release times


class ReplayRefused(ValueError):
    """The corpus cannot be used as pinned: nothing is written."""


# ---------------------------------------------------------------------------------------------------- corpus
def cache_dir() -> Path:
    base = os.environ.get("ARGLASSES_CACHE")
    return (Path(base) if base else Path.home() / ".cache" / "arglasses") / "egooops"


def repo_root() -> Path:
    return ROOT.resolve().parent  # ROOT is arglasses/; the git repository is its parent


def _refuse_in_repo(root: Path) -> None:
    if Path(root).resolve().is_relative_to(repo_root()):
        raise ReplayRefused(f"{root}: the corpus cache must be outside the repository ({repo_root()})")


def fetch(root: Path | None = None) -> Path:
    """Clone the annotations into the cache (outside the repository) unless they are already there. The commit and
    the file hashes are checked when the corpus is loaded, not here."""
    root = Path(root or cache_dir())
    _refuse_in_repo(root)
    if not (root / META).exists():
        root.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--quiet", CORPUS_URL, str(root)], check=True)
    return root


def corpus_commit(root: Path) -> str | None:
    """HEAD of the cache, only if the cache is itself the top of a git work tree (not a directory inside another)."""
    try:
        top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             check=True).stdout.strip()
        if Path(top).resolve() != Path(root).resolve():
            return None
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def read_verified(root: Path, manifest: dict[str, str]) -> dict[str, bytes]:
    """The bytes of every manifest file; ReplayRefused on a missing file or a sha256 that differs. The bytes that
    were hashed are the bytes that get parsed."""
    for need in (META, CLASSES_FILE):
        if need not in manifest:
            raise ReplayRefused(f"the manifest has no entry for {need}")
    out = {}
    for rel, want in sorted(manifest.items()):
        try:
            b = (Path(root) / rel).read_bytes()
        except OSError as e:
            raise ReplayRefused(f"{rel}: cannot be read ({e})") from None
        got = hashlib.sha256(b).hexdigest()
        if got != want:
            raise ReplayRefused(f"{rel}: sha256 {got} differs from the manifest ({want})")
        out[rel] = b
    return out


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    instruction: int  # -1: an extra action that is not a step of the text (module docstring)
    labels: tuple[int, ...]  # mistake classes; empty = a correct step

    @property
    def step(self) -> int | None:
        return self.instruction if self.instruction >= 0 else None

    @property
    def correct(self) -> bool:
        return not self.labels

    @property
    def dur(self) -> float:
        return self.end - self.start


@dataclass
class Video:
    id: str
    task: str
    n_steps: int
    segments: list[Segment]  # sorted by (start, end)

    @property
    def last_end(self) -> float:
        return max((s.end for s in self.segments), default=0.0)

    @property
    def hours(self) -> float:
        return self.last_end / 3600

    @property
    def chemistry(self) -> bool:
        return self.task in CHEMISTRY

    def performed(self) -> list[Segment]:
        """Segments of a step of the text, in start order (the -1 segments left out)."""
        return [s for s in self.segments if s.step is not None]

    def correct_steps(self) -> set[int]:
        return {s.step for s in self.segments if s.step is not None and s.correct}

    def missing_steps(self) -> list[int]:
        have = {s.step for s in self.segments}
        return [k for k in range(self.n_steps) if k not in have]


@dataclass
class Corpus:
    root: Path
    commit: str | None
    tasks: dict[str, int]  # task id -> number of instructions (the text itself is not kept)
    videos: list[Video]
    n_classes: int
    qr_objects: dict[str, int]  # task -> number of objects named in meta/microqr/<task>.json
    diag: dict
    verified: list[str] = field(default_factory=list)


def parse_metadata(d: dict, n_classes: int, diag: Counter) -> tuple[dict[str, int], list[Video]]:
    """Parse metadata.json (already json-decoded). Keeps times, instruction indices and labels; reads a caption only
    to check that it is empty exactly when the labels are. Raises ValueError on a schema violation."""
    if not isinstance(d, dict) or not isinstance(d.get("videos"), list) or not isinstance(d.get("instructions"), dict):
        raise ValueError("metadata.json: expected {videos: [...], instructions: {...}}")
    diag["extra_top_level_keys"] += len(set(d) - {"videos", "instructions"})
    tasks = {}
    for t, steps in d["instructions"].items():
        if not isinstance(steps, list) or not steps:
            raise ValueError(f"metadata.json: instructions[{t!r}] is not a non-empty list")
        tasks[str(t)] = len(steps)
    videos, seen = [], set()
    for v in d["videos"]:
        task, vid = str(v["task_id"]), str(v["video_id"])
        if task not in tasks:
            raise ValueError(f"metadata.json: video {vid} has task {task!r} with no instruction list")
        if (task, vid) in seen:
            raise ValueError(f"metadata.json: video {task}/{vid} appears twice")
        seen.add((task, vid))
        segs = []
        for s in v["segments"]:
            start, end, ins = float(s["startTime"]), float(s["endTime"]), int(s["instruction"])
            labels = tuple(int(x) for x in s["labels"])
            if ins < -1 or ins >= tasks[task]:
                raise ValueError(f"metadata.json: {task}/{vid} instruction {ins} is outside -1..{tasks[task] - 1}")
            if any(x < 0 or x >= n_classes for x in labels):
                raise ValueError(f"metadata.json: {task}/{vid} has a label outside 0..{n_classes - 1}")
            diag["undefined_segments"] += ins == -1
            diag["undefined_correct_segments"] += ins == -1 and not labels
            diag["multi_label_segments"] += len(labels) > 1
            diag["caption_label_mismatch"] += bool(str(s.get("caption", ""))) != bool(labels)
            diag["zero_or_negative_length"] += end <= start
            segs.append(Segment(start, end, ins, labels))
        if any(b.start < a.start for a, b in zip(segs, segs[1:])):
            diag["videos_reordered_on_load"] += 1
        segs.sort(key=lambda s: (s.start, s.end))
        diag["overlaps"] += sum(b.start < a.end for a, b in zip(segs, segs[1:]))
        diag["contiguous"] += sum(b.start == a.end for a, b in zip(segs, segs[1:]))
        videos.append(Video(vid, task, tasks[task], segs))
    return tasks, videos


def load_corpus(root: Path | None = None, manifest: dict[str, str] | None = None,
                commit: str | None = CORPUS_COMMIT) -> Corpus:
    """Load and verify the cached annotations. ReplayRefused if the cache is inside the repository, missing, not at
    `commit` (None skips the commit check: tests only) or not equal to the manifest (default MANIFEST)."""
    root = Path(root or cache_dir())
    _refuse_in_repo(root)
    if not (root / META).exists():
        raise ReplayRefused(f"{root}: no EgoOops annotations; run with --fetch (clones {CORPUS_URL})")
    got = corpus_commit(root)
    if commit is not None and got != commit:
        raise ReplayRefused(f"{root}: corpus commit {got or 'unknown'} is not the pinned {commit} (--fetch clones the "
                            "default branch; if it has moved on, the cache must be put at the pinned commit by hand)")
    blobs = read_verified(root, MANIFEST if manifest is None else manifest)
    classes = json.loads(blobs[CLASSES_FILE])
    if not isinstance(classes, list) or len(classes) != len(CLASS_INFO):
        raise ReplayRefused(f"{CLASSES_FILE}: expected {len(CLASS_INFO)} classes")
    qr = {Path(p).stem: len(json.loads(b)) for p, b in blobs.items() if p.startswith(QR_DIR)}
    diag = Counter()
    tasks, videos = parse_metadata(json.loads(blobs[META]), len(classes), diag)
    return Corpus(root, got, tasks, videos, len(classes), qr, dict(diag), sorted(blobs))


# ---------------------------------------------------------------------------------------------------- procedures
def key(i: int) -> str:
    return f"s{i}"


def index(k: str) -> int:
    return int(k[1:])


def build_procedure(task: str, n_steps: int) -> Procedure:
    """One step per instruction, in the text's order; step i verifies step i-1 (a linear chain); checks 'step' only.
    Names are generic ("<task> instruction <i>"), so no annotation text reaches an alert or an output file."""
    steps = [Step(id=key(i), name=f"{task} instruction {i}", dur_s=(0.0, 0.0), verify=[key(i - 1)] if i else [])
             for i in range(n_steps)]
    errors = [ErrorMode(id=f"{key(i)}_omitted", type="omission", step=key(i), commit="self_end", severity=SEVERITY,
                        rate=0.0, note="replay only: severity drives ask_min_severity; dur_s and rate are unused")
              for i in range(n_steps)]
    p = Procedure(id=f"EGOOOPS-{task}", title=task, setting=SETTING, steps=steps, errors=errors,
                  source=f"{CORPUS_URL} @ {CORPUS_COMMIT} {META} instructions.{task}")
    validate(p)
    return p


# ---------------------------------------------------------------------------------------------------- feeds
def _sorted(ev: list[tuple]) -> list[Obs]:
    ev.sort(key=lambda x: x[:-1])
    return [x[-1] for x in ev]


def oracle_feed(v: Video, seen_at: str = "end") -> list[Obs]:
    """step_start at each step segment's start; step_seen at its end (default), at its start, or never ("none", the
    item spec's start-only feed). -1 segments give no observation. At equal times a completion is read first."""
    if seen_at not in ("end", "start", "none"):
        raise ValueError("seen_at: end, start or none")
    ev = []
    for i, s in enumerate(v.performed()):
        k = key(s.step)
        ev.append((s.start, 1, 2 * i, Obs(s.start, "step_start", k, t_cap=s.start, channel="oracle")))
        if seen_at == "end":
            ev.append((s.end, 0, 0, Obs(s.end, "step_seen", k, t_cap=s.end, channel="oracle")))
        elif seen_at == "start":
            ev.append((s.start, 1, 2 * i + 1, Obs(s.start, "step_seen", k, t_cap=s.start, channel="oracle")))
    return _sorted(ev)


@dataclass(frozen=True)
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


def channels(tier: str, params=None, setting: str = SETTING) -> Channels:
    """Every value is read from the design; a missing key raises KeyError (no fallback numbers)."""
    params = params if params is not None else load_params(tier)
    dummy = Procedure(id="egooops-setting", title="setting only", setting=setting, steps=[], errors=[])
    per = Perception(params, load_requirements()["reference"], dummy, np.random.default_rng(0))
    raw = params.raw.get("ai", {}).get("channels", {}) or {}
    voice, st = per.ch.get("voice"), per.ch.get("step")
    if voice is None or "compliance" not in voice:
        raise KeyError(f"{tier}: ai.channels.voice.compliance is missing from designs/{tier}/params.yaml")
    if st is None or "recall" not in st or "fp_per_min" not in st:
        raise KeyError(f"{tier}: ai.channels.step.recall / fp_per_min is missing from designs/{tier}/params.yaml")
    path = st.get("path", "vlm")  # perception.py's own default for the path name
    lat_ms = per.lat.get(path)
    if not lat_ms:
        raise KeyError(f"{tier}: latency.{path} is missing from designs/{tier}/params.yaml")
    if per.step_delay_s is None:
        raise KeyError(f"{tier}: no step delay (perception.step_delay)")

    def vsrc(chan, k):
        leaf = (raw.get(chan) or {}).get(k)
        return _tagged(leaf.get("src")) if isinstance(leaf, dict) else None

    return Channels(tier=tier, p_next=float(voice["compliance"]) * per.asr_ok, recall=float(st["recall"]),
                    fp_per_min=float(st["fp_per_min"]), delay_s=float(per.step_delay_s), lat_s=lat_ms / 1000,
                    src=dict(compliance=vsrc("voice", "compliance"), asr_ok=per.asr_ok,
                             noise_dba=SETTINGS[setting]["noise_dba"], asr_limit_dba=params.get("audio.asr_noise_dba"),
                             recall=vsrc("step", "recall"), fp_per_min=vsrc("step", "fp_per_min"),
                             delay=per.step_delay_src, path=path))


def video_rng(seed: int, v: Video) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(v.id.encode())])


def step_sequence(v: Video) -> list[int]:
    """The video's steps as perception.py's trace holds them: step segments in start order, each instruction with
    no segment placed before the first segment of a later instruction. Spurious recognitions pick from this list."""
    seq = [s.step for s in v.performed()]
    for k in v.missing_steps():
        seq.insert(next((i for i, x in enumerate(seq) if x > k), len(seq)), k)
    return seq


def design_feed(v: Video, ch: Channels, rng: np.random.Generator) -> list[Obs]:
    """The design's voice and step channels sampled over the real timeline (module docstring). Spurious
    recognitions come from their own generator, seeded by one draw of the main stream, so fp_per_min changes nothing
    else; each names a step within 2 of the step in progress in step_sequence(), which can be a missing one."""
    ev = []
    perf = v.performed()
    for s in perf:
        k = key(s.step)
        u_voice, u_rec, u_lat = rng.random(), rng.random(), rng.uniform(0.8, 1.25)
        if u_voice < ch.p_next:
            t = s.start + VOICE_LATENCY_S
            ev.append((t, _RANK["step_start"], Obs(t, "step_start", k, t_cap=s.start, channel="voice")))
        if u_rec < ch.recall:
            tc = s.end + ch.delay_s
            t = tc + ch.lat_s * u_lat
            ev.append((t, _RANK["step_seen"], Obs(t, "step_seen", k, t_cap=tc, channel="step")))
    frng = np.random.default_rng(int(rng.integers(2 ** 63)))
    seq = step_sequence(v)
    pos, starts = [], []
    j = 0
    for s in perf:  # index in seq of each step segment (missing steps are interleaved in seq)
        while seq[j] != s.step or j in pos:
            j += 1
        pos.append(j)
        starts.append(s.start)
    n_fp = poisson_quantile(float(frng.random()), ch.fp_per_min * v.last_end / 60) if perf else 0
    for _ in range(n_fp):
        tc = float(frng.uniform(0, v.last_end))
        cur = pos[max(bisect.bisect_right(starts, tc) - 1, 0)]
        j = int(np.clip(cur + frng.integers(-2, 3), 0, len(seq) - 1))
        t = tc + ch.lat_s * float(frng.uniform(0.8, 1.25))
        ev.append((t, _RANK["step_seen"], Obs(t, "step_seen", key(seq[j]), t_cap=tc, channel="step-fp")))
    return _sorted(ev)


def replay(proc: Procedure, obs: list[Obs], policy: Policy) -> list[Alert]:
    """Feed the observations in order to the unchanged engine. No step has a timer, so tick has nothing to do."""
    eng = Engine(proc, policy)
    out: list[Alert] = []
    for o in obs:
        out += eng.observe(o)
    return out


# ---------------------------------------------------------------------------------------------------- scoring
ASK_KINDS = ("false_done", "false_early", "missing", "mistake_only")


def ask_kind(v: Video, a: Alert) -> str:
    """Item spec 4(a): an ASK about a step with a correctly performed segment in the video is false. 'false_done': a
    correct segment of the step ended at or before the ASK; 'false_early': none had yet. Otherwise 'missing' (the
    instruction has no segment) or 'mistake_only' (every segment of the step carries a mistake label)."""
    k = index(a.step)
    correct = [s for s in v.segments if s.step == k and s.correct]
    if correct:
        return "false_done" if any(s.end <= a.t for s in correct) else "false_early"
    return "mistake_only" if any(s.step == k for s in v.segments) else "missing"


def score_video(v: Video, alerts: list[Alert], obs=()) -> dict:
    """Counts for one video. obs (the feed) splits the false 'after done' ASKs: 'pending' when a true recognition
    of the step (channel step or oracle; spurious step-fp ones excluded) arrives after the ASK, so the gate opened
    before a delayed report; otherwise the step was never truly recognised (a recall miss)."""
    asks = [a for a in alerts if a.level == "ASK"]
    kinds = [ask_kind(v, a) for a in asks]
    count = Counter(kinds)
    seen_t = defaultdict(list)
    for o in obs:
        if o.kind == "step_seen" and o.channel in ("step", "oracle"):
            seen_t[o.step].append(o.t)
    pending = sum(1 for a, k in zip(asks, kinds) if k == "false_done" and any(t > a.t for t in seen_t[a.step]))
    first = {}
    for a in asks:
        first.setdefault(index(a.step), a.t)
    return dict(video=v.id, task=v.task, hours=v.hours, asks=len(asks),
                alerts=sum(a.level == "ALERT" for a in alerts), false=count["false_done"] + count["false_early"],
                kinds={k: count[k] for k in ASK_KINDS}, false_done_pending=pending,
                correct_steps=len(v.correct_steps()), performed=len(v.performed()),
                performed_steps=len({s.step for s in v.performed()}), first_ask=first)


def replay_corpus(corpus: Corpus, feed: str, policy: Policy, ch: Channels | None = None, seed: int = SEED,
                  seen_at: str = "end") -> list[dict]:
    procs = {t: build_procedure(t, n) for t, n in corpus.tasks.items()}
    out = []
    for v in corpus.videos:
        if feed == "oracle":
            obs = oracle_feed(v, seen_at)
        elif feed == "design":
            obs = design_feed(v, ch, video_rng(seed, v))
        else:
            raise ValueError(f"feed {feed!r}: oracle or design")
        out.append(score_video(v, replay(procs[v.task], obs, policy), obs))
    return out


def garwood(k: int, hours: float, conf: float = 0.95) -> tuple[float, float]:
    """Exact (Garwood) Poisson interval for k events in `hours`, per hour."""
    if hours <= 0:
        return float("nan"), float("nan")
    a = 1 - conf
    lo = 0.0 if k == 0 else stats.chi2.ppf(a / 2, 2 * k) / 2
    hi = stats.chi2.ppf(1 - a / 2, 2 * k + 2) / 2
    return float(lo / hours), float(hi / hours)


def wilson(k: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    z = stats.norm.ppf(1 - (1 - conf) / 2)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return float(max(0.0, c - h)), float(min(1.0, c + h))


def bootstrap_rate(units: list[tuple[int, float]], draws: int = BOOT_DRAWS, seed: int = SEED,
                   conf: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval of sum(k) / sum(hours), resampling videos (the units)."""
    if not units:
        return float("nan"), float("nan")
    k = np.array([u[0] for u in units], float)
    h = np.array([u[1] for u in units], float)
    idx = np.random.default_rng(seed).integers(0, len(units), size=(draws, len(units)))
    rates = k[idx].sum(1) / h[idx].sum(1)
    a = 100 * (1 - conf) / 2
    lo, hi = np.percentile(rates, [a, 100 - a])
    return float(lo), float(hi)


def p90_nearest_rank(xs: list[float]) -> float:
    s = sorted(xs)
    return s[max(math.ceil(0.9 * len(s)) - 1, 0)] if s else float("nan")


def subsets(corpus: Corpus) -> dict[str, set[str]]:
    out = {"all": {v.id for v in corpus.videos},
           "chemistry": {v.id for v in corpus.videos if v.chemistry},
           "other": {v.id for v in corpus.videos if not v.chemistry}}
    for t in sorted(corpus.tasks):
        out[f"task:{t}"] = {v.id for v in corpus.videos if v.task == t}
    return out


def summarize(res: list[dict], ids: set[str]) -> dict:
    sel = [r for r in res if r["video"] in ids]
    h = sum(r["hours"] for r in sel)
    k = sum(r["false"] for r in sel)
    n = sum(r["correct_steps"] for r in sel)
    asks = sum(r["asks"] for r in sel)
    kinds = Counter()
    for r in sel:
        kinds.update(r["kinds"])
    nan = float("nan")
    return dict(videos=len(sel), hours=h, performed=sum(r["performed"] for r in sel),
                performed_steps=sum(r["performed_steps"] for r in sel), asks=asks,
                asks_per_h=asks / h if h else nan, alerts=sum(r["alerts"] for r in sel), false_asks=k,
                false_done_pending=sum(r["false_done_pending"] for r in sel),
                false_per_h=k / h if h else nan, false_garwood=garwood(k, h),
                false_video_boot=bootstrap_rate([(r["false"], r["hours"]) for r in sel]),
                kinds={x: kinds[x] for x in ASK_KINDS}, correct_steps=n,
                false_share=k / n if n else nan, false_share_wilson=wilson(k, n))


def class_table(corpus: Corpus, runs: dict[str, list[dict]]) -> list[dict]:
    """Item spec 4(b): per mistake class, the segments, how many are tied to a step, whether that step was ever done
    right in the video, and how many drew an ASK about their step at or after the segment's start in each run (a
    coincidence: the gate asks the same about correctly done steps; compare the false_share of the same run).
    Two bounds on what a step gate can see. step_gate_visible = 0 by construction under the design feed's assumption
    that recall does not depend on whether the step was done right (a wrongly done step is recognised like a correct
    one, so its gate finds it seen). visible_if_unrecognised: the other extreme, a recogniser that never recognises a
    wrongly done step; then a tied segment is seen by a gate when its step is never done right in the video and a
    later instruction is performed (the linear chain's gate of the next step opens; same rule as missing_table)."""
    first = {name: {r["video"]: r["first_ask"] for r in res} for name, res in runs.items()}
    rows = []
    for c, (name, check, _) in enumerate(CLASS_INFO):
        segs = [(v, s) for v in corpus.videos for s in v.segments if c in s.labels]
        tied = [(v, s) for v, s in segs if s.step is not None]
        never = [(v, s) for v, s in tied if s.step not in v.correct_steps()]
        asked = {run: sum(1 for v, s in tied if first[run][v.id].get(s.step, -math.inf) >= s.start)
                 for run in runs}
        rows.append(dict(cls=c, name=name, check=check, n=len(segs), chemistry=sum(v.chemistry for v, _ in segs),
                         undefined=len(segs) - len(tied), tied=len(tied), never_right=len(never),
                         step_gate_visible=0,
                         visible_if_unrecognised=sum(1 for v, s in never
                                                     if any(x.step is not None and x.step > s.step
                                                            for x in v.segments)),
                         asked=asked))
    return rows


def missing_table(corpus: Corpus, runs: dict[str, list[dict]]) -> dict:
    """Instructions with no segment in a video (the supplement's Missing order mistakes). Gate-visible: a later
    instruction of the linear chain was performed, so its start can open the gate that verifies the missing one.
    Asked: the run raised an ASK about it (any ASK about it comes from a later gate, so after the omission showed)."""
    first = {name: {r["video"]: r["first_ask"] for r in res} for name, res in runs.items()}
    pairs = [(v, k) for v in corpus.videos for k in v.missing_steps()]
    vis = [(v, k) for v, k in pairs if any(s.step is not None and s.step > k for s in v.segments)]
    out = dict(n=len(pairs), chemistry=sum(v.chemistry for v, _ in pairs), gate_visible=len(vis),
               videos=len({v.id for v, _ in pairs}), asked={})
    for run in runs:
        k = sum(1 for v, step in vis if step in first[run][v.id])
        out["asked"][run] = dict(k=k, wilson=wilson(k, len(vis)))
    return out


def video_hours(videos: list[Video], per_task: dict) -> float:
    """Hours of video by the paper's Table 2 average length of each task's videos (NaN if a task matched no row)."""
    rows = {k: m for k, (_, m) in PAPER_ROWS.items()}
    mins = [rows.get(per_task.get(v.task, {}).get("paper_row"), float("nan")) for v in videos]
    return sum(mins) / 60


def grasp_stats(videos: list[Video], video_h: float = float("nan")) -> dict:
    """Item spec 4(c): self-corrected wrong grasps (class 1, 'Mispick'): count per hour of annotated span (and per
    hour of video, video_h from the paper's average lengths), share among wrong-object events (class 0 plus class
    1), and the grasp-to-release durations."""
    h = sum(v.hours for v in videos)
    d1 = sorted(s.dur for v in videos for s in v.segments if MISPICK in s.labels)
    d0 = sorted(s.dur for v in videos for s in v.segments if OBJECT in s.labels)
    n1, n0 = len(d1), len(d0)
    nan = float("nan")
    return dict(videos=len(videos), hours=h, mispick_n=n1, object_n=n0, mispick_per_h=n1 / h if h else nan,
                mispick_per_h_garwood=garwood(n1, h), video_hours_paper=video_h,
                mispick_per_video_h=n1 / video_h if video_h and not math.isnan(video_h) else nan,
                share=n1 / (n0 + n1) if n0 + n1 else nan,
                share_wilson=wilson(n1, n0 + n1),
                dur_median_s=float(np.median(d1)) if d1 else nan,
                dur_p90_linear_s=float(np.percentile(d1, 90)) if d1 else nan,
                dur_p90_nearest_rank_s=p90_nearest_rank(d1), dur_min_s=d1[0] if d1 else nan,
                dur_max_s=d1[-1] if d1 else nan,
                released_within={f"{w:g}": (sum(x <= w for x in d1) / n1 if n1 else nan) for w in DEFERRAL_S},
                object_dur_median_s=float(np.median(d0)) if d0 else nan)


def order_stats(corpus: Corpus) -> dict:
    """How the performed order relates to the text's order (the -1 segments left out)."""
    out = Counter()
    for v in corpus.videos:
        seq = [s.step for s in v.performed()]
        back = sum(b < a for a, b in zip(seq, seq[1:]))
        out["backward_transitions"] += back
        out["videos_with_backward"] += back > 0
        out["videos_with_repeated_step"] += len(seq) != len(set(seq))
        out["videos_with_missing"] += bool(v.missing_steps())
    return dict(out)


def corpus_counts(corpus: Corpus) -> dict:
    vids = corpus.videos
    segs = [s for v in vids for s in v.segments]
    classes = Counter(c for s in segs for c in s.labels)
    per_task = {}
    for t, n_steps in sorted(corpus.tasks.items()):
        tv = [v for v in vids if v.task == t]
        ts = [s for v in tv for s in v.segments]
        cc = Counter(c for s in ts for c in s.labels)
        row = (len(ts), n_steps, tuple(cc.get(i, 0) for i in range(len(CLASS_INFO))))
        per_task[t] = dict(videos=len(tv), segments=len(ts), steps=n_steps,
                           mistakes=sum(1 for s in ts if s.labels), undefined=sum(s.step is None for s in ts),
                           hours=sum(v.hours for v in tv), classes=list(row[2]),
                           missing=sum(len(v.missing_steps()) for v in tv), qr_objects=corpus.qr_objects.get(t),
                           videos_without_mistake=sum(1 for v in tv if not any(s.labels for s in v.segments)),
                           paper_row=next((k for k, (r, _) in PAPER_ROWS.items() if r == row), None),
                           readme_name=README_TASK.get(t))
    got = dict(videos=len(vids), segments=len(segs), mistakes=sum(1 for s in segs if s.labels),
               classes={i: classes.get(i, 0) for i in range(len(CLASS_INFO))})
    return dict(**got, correct=sum(1 for s in segs if s.correct), undefined=sum(s.step is None for s in segs),
                hours_annotated_span=sum(v.hours for v in vids), hours_in_segments=sum(s.dur for s in segs) / 3600,
                videos_without_mistake=sum(1 for v in vids if not any(s.labels for s in v.segments)),
                missing_pairs=sum(len(v.missing_steps()) for v in vids),
                step_pairs=sum(v.n_steps for v in vids), per_task=per_task,
                matches_item_spec={k: got[k] == EXPECTED[k] for k in EXPECTED}, order=order_stats(corpus),
                gap_next_s={"all": gap_stats(vids), "chemistry": gap_stats([v for v in vids if v.chemistry])},
                diag=dict(corpus.diag))


def gap_stats(videos: list[Video]) -> dict:
    """Time from a step segment's end to the next step segment's start (consecutive performed segments, -1 segments
    left out): how long the gate of the next step waits after a step ends, to set against a recogniser's report
    delay."""
    g = [b.start - a.end for v in videos for a, b in zip(v.performed(), v.performed()[1:])]
    nan = float("nan")
    return dict(n=len(g), median=float(np.median(g)) if g else nan, p90=float(np.percentile(g, 90)) if g else nan,
                below={f"{x:g}": (sum(y < x for y in g) / len(g) if g else nan) for x in (5.0, 10.0, 20.0)})


def program_step_rate() -> dict:
    """P16 item 1's R: steps / sum of mean dur_s ((lo + hi) / 2) x 3600 over assistant.procedure.load_all()."""
    procs = load_all()
    n = sum(len(p.steps) for p in procs)
    dur = sum((st.dur_s[0] + st.dur_s[1]) / 2 for p in procs for st in p.steps)
    return dict(r_per_h=n / dur * 3600 if dur else float("nan"), steps=n, dur_s=dur, procedures=len(procs))


def p16_form(fa: dict, r: dict) -> dict:
    """P16 item 1's per-step transfer applied to this corpus, never scored: max over f in {design, 0} of A_f / S x R.
    Two readings, because EgoOops videos hold mistakes and P16's normal recordings do not:
      like     A_f = false ASKs, S = (video, step) pairs with a correct segment (the ASKs P16 counts are all about
               correctly done steps, since its recordings have no mistakes);
      literal  P16's own words: A_f = all ASKs, S = performed (video, step) pairs (any segment, mistakes included)."""
    nan = float("nan")
    out = {}
    for sub in ("all", "chemistry", "other"):
        d, d0 = fa["design"][sub], fa["design_fp0"][sub]
        a, a0, s = d["false_asks"], d0["false_asks"], d["correct_steps"]
        aa, aa0, sp = d["asks"], d0["asks"], d["performed_steps"]
        out[sub] = dict(a_design=a, a_fp0=a0, s=s, share_max=max(a, a0) / s if s else nan,
                        value=max(a, a0) / s * r["r_per_h"] if s else nan,
                        literal=dict(a_design=aa, a_fp0=aa0, s=sp, share_max=max(aa, aa0) / sp if sp else nan,
                                     value=max(aa, aa0) / sp * r["r_per_h"] if sp else nan))
    return out


def _sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def cc4d_comparable(reps: dict[str, dict], root: Path | None = None) -> dict:
    """Whether P16's CaptainCook4D values (CC4D_P16, run at CC4D_P16_STATE) were produced by the code and design
    inputs this report ran with. Needs no git: hashes the code files, compares the resolved design channels, the
    policies and R. Returns {equal: bool, differs: [what changed]}."""
    root = Path(root or ROOT)
    differs = [p for p, h in CC4D_P16_CODE.items() if _sha256(root / p) != h]
    for t, want in CC4D_P16_DESIGN.items():
        if t not in reps:
            differs.append(f"{t}: not run")
            continue
        c = reps[t]["channels"]
        got = dict(p_next=c["p_next"], recall=c["recall"], fp_per_min=c["fp_per_min"], delay_s=c["delay_s"],
                   lat_s=c["lat_s"], asr_limit_dba=c["src"].get("asr_limit_dba"))
        for k, v in want.items():
            g = got.get(k)
            if not isinstance(g, (int, float)) or not math.isclose(float(g), v, rel_tol=1e-9, abs_tol=1e-9):
                differs.append(f"designs/{t}: {k} {v:g} -> {g}")
        pol = {k: reps[t]["policy"].get(k) for k in CC4D_P16_POLICY}
        differs += [f"{t} policy {k} {v} -> {pol[k]}" for k, v in CC4D_P16_POLICY.items() if pol[k] != v]
    r = next(iter(reps.values()))["program_step_rate"] if reps else {}
    if (r.get("steps"), r.get("dur_s")) != (CC4D_P16_R["steps"], CC4D_P16_R["dur_s"]):
        differs.append(f"R inputs {CC4D_P16_R} -> steps {r.get('steps')}, dur_s {r.get('dur_s')}")
    return dict(equal=not differs, differs=differs)


# ---------------------------------------------------------------------------------------------------- reports
def tier_report(corpus: Corpus, tier: str, params=None, seed: int = SEED) -> dict:
    """Everything one tier's JSON holds (counts and rates only; no per-video data, no annotation text)."""
    params = params if params is not None else load_params(tier)
    pol = policy_for(params)
    ch = channels(tier, params)
    runs = {"oracle": replay_corpus(corpus, "oracle", pol),
            "design": replay_corpus(corpus, "design", pol, ch, seed),
            "design_fp0": replay_corpus(corpus, "design", pol, replace(ch, fp_per_min=0.0), seed)}
    sens = {"oracle_seen_at_start": replay_corpus(corpus, "oracle", pol, seen_at="start"),
            "oracle_start_only": replay_corpus(corpus, "oracle", pol, seen_at="none"),
            "design_nodelay": replay_corpus(corpus, "design", pol, replace(ch, delay_s=0.0, lat_s=0.0), seed)}
    subs = subsets(corpus)
    chem = [v for v in corpus.videos if v.chemistry]
    rest = [v for v in corpus.videos if not v.chemistry]
    counts = corpus_counts(corpus)
    pt = counts["per_task"]
    fa = {name: {sub: summarize(res, ids) for sub, ids in subs.items()} for name, res in {**runs, **sens}.items()}
    r = program_step_rate()
    return dict(
        DRYRUN=True, tier=tier, seed=seed, setting=SETTING,
        corpus=dict(url=CORPUS_URL, commit=corpus.commit, files_verified=corpus.verified,
                    licence="CC BY-SA 4.0 (EgoOops by Yuto Haneji); counts and rates only, no annotation text"),
        channels=dict(p_next=ch.p_next, recall=ch.recall, fp_per_min=ch.fp_per_min, delay_s=ch.delay_s,
                      lat_s=ch.lat_s, src=ch.src),
        policy=dict(vars(pol)), false_asks=fa,
        classes=class_table(corpus, runs), missing=missing_table(corpus, runs),
        grasps=dict(all=grasp_stats(corpus.videos, video_hours(corpus.videos, pt)),
                    chemistry=grasp_stats(chem, video_hours(chem, pt)), other=grasp_stats(rest, video_hours(rest, pt))),
        program_step_rate=r, p16_form=p16_form(fa, r), counts=counts)


def _code_state() -> str:
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "."], capture_output=True,
                               text=True, check=True).stdout.strip()
        return f"git {head}" + (" with uncommitted changes in arglasses/" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return ""


def _f(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{nd}f}"


def _ci(ci, nd=2):
    return f"[{_f(ci[0], nd)}, {_f(ci[1], nd)}]"


RUN_LABEL = {"oracle": "oracle", "design": "design", "design_fp0": "design, fp_per_min 0",
             "oracle_seen_at_start": "oracle, seen at start", "oracle_start_only": "oracle, start only (no step_seen)",
             "design_nodelay": "design, report delay 0 (diagnostic)"}


def write_results(reps: dict[str, dict], path: Path | None, code_state: str = "", today: str = "") -> str:
    """EGOOOPS.md from both tiers' reports (first line DRYRUN). path None: return the text only."""
    today = today or date.today().isoformat()
    lo, hi = reps["lofi"], reps["hifi"]
    cnt, commit = lo["counts"], lo["corpus"]["commit"]
    r7 = next((r for r in load_requirements()["requirements"] if r["id"] == "R-AI-7"), {})
    L = []
    w = L.append
    w("DRYRUN")
    w("# EgoOops replay: the engine on a lab-like corpus with real mistakes (unscored, not a measurement)")
    w("")
    w(f"Generated {today} by `python3 -m assistant.replay.egooops` (seed {lo['seed']}). Corpus: {CORPUS_URL} at "
      f"commit `{commit}`{'' if commit == CORPUS_COMMIT else ' (EXPECTED ' + CORPUS_COMMIT + ')'} (ec0746d), read "
      f"from the cache outside the repository; all {len(lo['corpus']['files_verified'])} files read matched the "
      "sha256 manifest embedded in `egooops.py`. Code state: " + (code_state or "not recorded") + ". The design rows "
      "read designs/<tier>/params.yaml at that code state: regenerate this file after any change to a design's ai.*, "
      "audio.asr_noise_dba or latency.* values, or to assistant/engine.py. This is a replay of annotations through "
      "the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs are not "
      "measurements), nothing here is scored, and no engine or design value was set from this corpus. Any later use "
      "of these numbers to set one needs its own Rule-changes entry and, as P16 item 7 "
      "(cycles/c004/rule-review/P16.md) requires for CaptainCook4D, either a non-EgoOops source or a choice made on "
      "one held-out half of the videos (no participant id is released: odd/even video index within each task), with "
      "only the other half used to report it.")
    w("")
    w("Licence: EgoOops by Yuto Haneji, CC BY-SA 4.0 (`LICENSE` at the pinned commit, sha256 in the manifest; "
      "attribution required, adaptations ShareAlike). This file and the per-tier JSON hold counts and rates derived "
      "from the annotations; no annotation text, timestamps or per-video data are committed. Rule-changes status: a "
      "new file under assistant/replay/ (CYCLE.md Rule 3(4)); unscored; no score effect.")
    w("")
    w("## Corpus as parsed")
    w("")
    ok = all(cnt["matches_item_spec"].values())
    w(f"- {cnt['videos']} videos, {cnt['segments']} segments, {cnt['mistakes']} mistake segments (labels non-empty), "
      f"{cnt['correct']} correct; class counts {cnt['classes']}. "
      + ("These equal the item spec's planner counts." if ok else
         "DIFFERS from the item spec's planner counts " + str(EXPECTED) + "."))
    d = cnt["diag"]
    w(f"- {cnt['undefined']} segments have instruction = -1 (undocumented in the README; the supplement's "
      f"'undefined' extra actions, Sec. 7.5, {SUPPLEMENT}#page=2); {d.get('undefined_correct_segments', 0)} of them "
      f"are correct. They map to no step. Segments with more than one label: {d.get('multi_label_segments', 0)}. "
      f"Captions non-empty exactly when labels are: {d.get('caption_label_mismatch', 0)} exceptions. Overlapping "
      f"segments: {d.get('overlaps', 0)}; contiguous pairs: {d.get('contiguous', 0)}; zero-length: "
      f"{d.get('zero_or_negative_length', 0)}; videos reordered on load: {d.get('videos_reordered_on_load', 0)}.")
    w(f"- Hours: {cnt['hours_annotated_span']:.3f} h of annotated span (sum over videos of the last segment end; "
      f"the rate denominator), {cnt['hours_in_segments']:.3f} h inside segments. The paper's 6.8 h ({PAPER}#page=2, "
      "Table 1) counts whole trimmed videos, whose lengths are not in the repository, so rates here are per hour of "
      "annotated span and slightly above per-hour-of-video rates.")
    o = cnt["order"]
    w(f"- Instructions with no segment in a video: {cnt['missing_pairs']} of {cnt['step_pairs']} (video, "
      f"instruction) pairs, in {o.get('videos_with_missing', 0)} videos. This is the only way a skipped step appears; "
      "it equals the supplement's Missing count (Table 9, " + SUPPLEMENT + "#page=4). Some may be a step done inside "
      "an undefined segment, so 'no segment' does not always mean 'not done'. Order: "
      f"{o.get('videos_with_backward', 0)} videos step backwards at least once ({o.get('backward_transitions', 0)} "
      f"backward transitions); {o.get('videos_with_repeated_step', 0)} videos perform a step in more than one "
      "segment (pause-and-resume or a redo).")
    w("")
    w("| Task | Paper task (matched by Table 2 segments and steps, Table 3 classes) | README name | Videos | Segments "
      "| Steps | Mistake segs | Undefined (-1) | No-mistake videos | Missing pairs | Annotated h | Classes 0-5 | "
      "QR objects |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t, r in cnt["per_task"].items():
        w(f"| {t}{' (chemistry)' if t in CHEMISTRY else ''} | {r['paper_row'] or 'no match'} | {r['readme_name']} | "
          f"{r['videos']} | {r['segments']} | {r['steps']} | {r['mistakes']} | {r['undefined']} | "
          f"{r['videos_without_mistake']} | {r['missing']} | {r['hours']:.3f} | "
          f"{'/'.join(str(x) for x in r['classes'])} | {r['qr_objects']} |")
    w("")
    w("CONFLICT on the task names: the annotations README's conversion table files both `blacklight` and `ion` under "
      "'ionic reaction experiments (IR)', but `blacklight`'s counts equal the paper's colour-mixture (CM) rows. The "
      "chemistry subset below is therefore CM (blacklight) plus IR (ion), not 20 ionic-reaction videos. QR objects: "
      "meta/microqr/<task>.json names the objects that carry a micro QR code (the supplement, #page=2, says they were "
      "put on look-alike objects such as zinc and magnesium plates); metadata.json never references a QR number, so "
      "the codes name objects but do not localise them in time.")
    w("")
    w("## Method")
    w("")
    w("- **Procedure.** One in-memory procedure per task: one step per instruction in the text's order, checks "
      "'step' only, a linear verify chain (step i verifies step i-1), severity 3 on every step (no severity in the "
      f"corpus), setting {SETTING} ({SETTINGS[SETTING]['noise_dba']} dBA, ASSUMED: the paper gives no room noise; "
      "replace with a dBA record of a seated bench room). Linear because each text is one numbered list and the "
      "corpus has no task graph; a structural choice, not tuned. Step names are generic, so no annotation text "
      "reaches an alert.")
    w("- **Oracle feed.** A step_start at each step segment's start; a step_seen at its end (as captaincook.py's "
      "oracle; a completion is read before a start at equal times). The item spec names only the start: without a "
      "step_seen a step-only gate has no positive evidence and asks about every predecessor by construction, so that "
      "literal feed is reported as a sensitivity ('start only'), with 'seen at start'. Undefined (-1) segments give "
      "no observation.")
    w("- **Design feed.** Per tier, read from designs/<tier>/params.yaml through assistant/sim/perception.py "
      "(read-only), exactly as captaincook.py's design_feed: voice 'next' at each step segment's start with p = "
      "compliance x asr_ok after the voice latency; the recogniser reports a step segment with p = recall at its "
      "end + the design's report delay (perception.step_delay; one constant per tier, its source in the list below; "
      "a per-step delay distribution would replace it) + path latency; spurious recognitions at fp_per_min over the "
      "annotated span, each naming a step within 2 of the one "
      "in progress. Three draws per step segment, one generator per video (seed 7, crc32 of the video id). A step "
      "done in two segments gets draws at both. 'design, fp_per_min 0' removes the spurious recognitions only "
      "(common random numbers): they confirm steps, so they lower the ASK count (the artefact P16 item 1 guards "
      "against).")
    w("- **False ASK** (item spec 4(a)): an ASK about a step that has a correctly performed segment in that video. "
      "'After done': a correct segment of the step had ended by the ASK. 'Early': none had (the step was done right "
      "later, so the ASK flags an order deviation, which EgoOops does not label as a mistake). ASKs about an "
      "instruction with no segment, or about a step whose only segments are mistakes, are not false.")
    w("- **Intervals.** Garwood exact 95% for rates; a video-cluster bootstrap (4,000 draws, seed 7), because ASKs "
      "cluster by video. The release has no participant id, so no participant bootstrap is possible (four "
      f"participants, {PAPER}#page=3). Wilson 95% for shares. Engine policy: the tier's own (`policy_for`): "
      + "; ".join(f"{t} " + ", ".join(f"{k} {v}" for k, v in reps[t]["policy"].items()
                                      if k in ("trust_sequence", "ask_min_severity", "max_jump")) for t in TIERS) + ".")
    w("")
    w("| Tier | P(voice next) | Step recall | Step fp/min | Report delay after step end (s) | Path latency (s) |")
    w("|---|---|---|---|---|---|")
    for t in TIERS:
        c = reps[t]["channels"]
        w(f"| {t} | {c['p_next']:.3f} | {c['recall']:.3f} | {c['fp_per_min']:.3f} | {c['delay_s']:.1f} | "
          f"{c['lat_s']:.3f} |")
    w("")
    for t in TIERS:
        s = reps[t]["channels"]["src"]
        w(f"- {t}: compliance `{s['compliance']}`; asr_ok {s['asr_ok']} (setting {SETTING}, {s['noise_dba']} dBA "
          f"against audio.asr_noise_dba {s['asr_limit_dba']}); recall `{s['recall']}`; fp_per_min "
          f"`{s['fp_per_min']}`; delay: {s['delay']}.")
    w("")
    w("## Table A: false ASKs per hour (item spec 4(a)), chemistry separately (4(d))")
    w("")
    fo = lo["false_asks"]["oracle"]
    pace = fo["all"]["performed"] / max(fo["all"]["hours"], 1e-9)
    rph = lo["program_step_rate"]["r_per_h"]
    w("Every ASK about a step done right in that video. Share = false ASKs / (video, step) pairs with a correct "
      "segment: the fraction of correctly done steps the assistant asked about (at most one ASK per step per "
      "video). All ASKs/h is the quantity R-AI-7 counts" + (f" (targets {r7.get('target')}, ASSUMED in "
                                                            "requirements/requirements.yaml)" if r7 else "")
      + f", but at EgoOops's pace ({pace:.1f} step segments per hour of annotated span, {pace / rph:.1f} times the "
      f"program's {rph:.2f} steps/h), so it is not comparable with R-AI-7's targets without P16 item 1's per-step "
      "transfer (section 'Comparison with CaptainCook4D', P16.md item 1 and row B3).")
    w("")
    w("| Tier | Feed | Subset | Videos | Hours | False ASKs | False ASKs/h [Garwood] | [video bootstrap] | Share of "
      "correct steps asked [Wilson] | All ASKs/h | ALERTs |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")

    def arow(t, run, sub, r):
        w(f"| {t} | {RUN_LABEL[run]} | {sub} | {r['videos']} | {r['hours']:.3f} | {r['false_asks']} | "
          f"{_f(r['false_per_h'])} {_ci(r['false_garwood'])} | {_ci(r['false_video_boot'])} | "
          f"{_f(r['false_share'], 3)} {_ci(r['false_share_wilson'], 3)} | {_f(r['asks_per_h'])} | {r['alerts']} |")

    for run in RUNS:
        for t in (TIERS if run != "oracle" else ("lofi",)):
            for sub in ("all", "chemistry", "other"):
                arow(t if run != "oracle" else "both", run, sub, reps[t]["false_asks"][run][sub])
    w("")
    same = all(lo["false_asks"]["oracle"][s] == hi["false_asks"]["oracle"][s] for s in ("all", "chemistry", "other"))
    w("The oracle rows do not depend on the tier except through the policy; "
      + ("both tiers give identical oracle rows here." if same else "the two tiers' oracle rows DIFFER (policy)."))
    w("")
    w("### Table A2: where the ASKs fall (all videos)")
    w("")
    w("| Tier | Feed | All ASKs | False, after done | of which report pending (true recognition arrives after the "
      "ASK) | of which never truly recognised | False, early | Instruction with no segment | Step never done right |")
    w("|---|---|---|---|---|---|---|---|---|")
    for run in RUNS + SENSITIVITIES:
        for t in (TIERS if run.startswith("design") else ("lofi",)):
            r = reps[t]["false_asks"][run]["all"]
            k = r["kinds"]
            w(f"| {t if run.startswith('design') else 'both'} | {RUN_LABEL[run]} | {r['asks']} | {k['false_done']} | "
              f"{r['false_done_pending']} | {k['false_done'] - r['false_done_pending']} | {k['false_early']} | "
              f"{k['missing']} | {k['mistake_only']} |")
    w("")
    ga_, gc_ = cnt["gap_next_s"]["all"], cnt["gap_next_s"]["chemistry"]
    delays = "; ".join("%s %.1f + %.2f s" % (t, reps[t]["channels"]["delay_s"], reps[t]["channels"]["lat_s"])
                       for t in TIERS)
    w("Why the design feed asks about steps done right. The gate of step i+1 opens on its voice 'next', at the start "
      "of the next step segment; a true recognition of step i arrives its report delay plus path latency after step "
      f"i ends ({delays}). The gap from a step segment's end to the next one's start is median "
      f"{_f(ga_['median'])} s, p90 "
      f"{_f(ga_['p90'])} s, under 20 s for {_f(ga_['below']['20'], 3)} of {ga_['n']} pairs (chemistry median "
      f"{_f(gc_['median'])} s, p90 {_f(gc_['p90'])} s). So with a report delay longer than the gap the gate opens "
      "before the report: those ASKs ('report pending') come from gate timing, not from a missed recognition; "
      "'never truly recognised' ones are recall misses. 'design, report delay 0 (diagnostic)' sets delay and path "
      "latency to 0 with common random numbers: "
      + "; ".join(f"{t} {reps[t]['false_asks']['design_nodelay']['all']['false_asks']} false ASKs "
                  f"({_f(reps[t]['false_asks']['design_nodelay']['all']['false_per_h'])}/h) against "
                  f"{reps[t]['false_asks']['design']['all']['false_asks']} "
                  f"({_f(reps[t]['false_asks']['design']['all']['false_per_h'])}/h)" for t in TIERS)
      + ". A diagnosis of the mechanism, never a value to set (no tuning on this corpus).")
    w("")
    w("### Table A3: false ASKs/h by task")
    w("")
    w("| Task | Hours | Oracle | Oracle, start only | " + " | ".join(f"{t} design | {t} design fp 0" for t in TIERS)
      + " |")
    w("|---|---|---|---|" + "---|" * (2 * len(TIERS)))
    for t in sorted(cnt["per_task"]):
        sub = f"task:{t}"
        cells = [_f(lo["false_asks"]["oracle"][sub]["false_per_h"]),
                 _f(lo["false_asks"]["oracle_start_only"][sub]["false_per_h"])]
        for tier in TIERS:
            cells += [_f(reps[tier]["false_asks"][run][sub]["false_per_h"]) for run in ("design", "design_fp0")]
        w(f"| {t} | {lo['false_asks']['oracle'][sub]['hours']:.3f} | " + " | ".join(cells) + " |")
    w("")
    w("## Table B: what a step gate can see, per mistake class (item spec 4(b))")
    w("")
    w("A step gate asks only when a verified step has no recognition (assistant/engine.py `Engine._gate`, check "
      "'step'). Every class below is a step done wrongly or an extra action, never a missing step, and undefined "
      "(-1) segments have no step. What a gate sees then depends on an assumption no source here settles: whether "
      "the recogniser reports a wrongly done step. 'Visible (recall independent of correctness)' assumes it does, as "
      "the design feed does: then no class is visible, by construction, not by count. 'Visible if a wrongly done "
      "step is never recognised' is the other extreme: a tied segment whose step is never done right in the video is "
      "seen when a later instruction is performed (the next step's gate opens). The truth lies between the two "
      "columns; only a recogniser study on wrongly executed steps can settle it. 'Check needed' is a judgement on the "
      f"paper's definitions (Sec. 3.1, {PAPER}#page=3). 'Asked' counts segments whose step drew an ASK at or after "
      "the segment's start: a coincidence, since the same gate asks about correctly done steps at the rate in the "
      "last row.")
    w("")
    w("| Class | Name | Segments | Chemistry | Undefined (-1) | Tied to a step | Step never done right in the video | "
      "Visible (recall independent of correctness; by construction) | Visible if a wrongly done step is never "
      "recognised | Check needed to see it (judgement) | Asked: oracle | "
      + " | ".join(f"Asked: {t} design" for t in TIERS) + " |")
    w("|---|---|---|---|---|---|---|---|---|---|---|" + "---|" * len(TIERS))
    for i, r in enumerate(lo["classes"]):
        w(f"| {r['cls']} | {r['name']} | {r['n']} | {r['chemistry']} | {r['undefined']} | {r['tied']} | "
          f"{r['never_right']} | {r['step_gate_visible']} | {r['visible_if_unrecognised']} | {r['check']} | "
          f"{r['asked']['oracle']}/{r['tied']} | "
          + " | ".join(f"{reps[t]['classes'][i]['asked']['design']}/{r['tied']}" for t in TIERS) + " |")
    tot = {k: sum(r[k] for r in lo["classes"])
           for k in ("n", "undefined", "tied", "never_right", "step_gate_visible", "visible_if_unrecognised")}
    obj = sum(r["n"] for r in lo["classes"] if r["check"] == "object")
    tech = sum(r["n"] for r in lo["classes"] if r["check"] in ("technique", "technique or value"))
    n_mis = lo["classes"][MISPICK]["n"]
    fa = {t: reps[t]["false_asks"] for t in TIERS}
    w(f"| all | | {tot['n']} | | {tot['undefined']} | {tot['tied']} | {tot['never_right']} | "
      f"{tot['step_gate_visible']} | {tot['visible_if_unrecognised']} | object {obj} (of which {n_mis} "
      f"self-corrected mispicks need no catch), technique or value {tech} | | " + " | ".join("" for _ in TIERS) + " |")
    w(f"| chance | correctly done (video, step) pairs asked | {lo['false_asks']['oracle']['all']['correct_steps']} | "
      "| | | | | | | " + f"{_f(lo['false_asks']['oracle']['all']['false_share'], 3)} | "
      + " | ".join(_f(fa[t]["design"]["all"]["false_share"], 3) for t in TIERS) + " |")
    w("")
    m = lo["missing"]
    w(f"What structure can see is order, not execution: {m['n']} instructions with no segment ({m['chemistry']} in "
      f"chemistry, {m['videos']} videos); {m['gate_visible']} have a later instruction performed, so a linear gate "
      "can ask about them. Asked: oracle " + f"{m['asked']['oracle']['k']}/{m['gate_visible']} "
      f"{_ci(m['asked']['oracle']['wilson'], 3)}; "
      + "; ".join(f"{t} design {reps[t]['missing']['asked']['design']['k']}/{m['gate_visible']} "
                  f"{_ci(reps[t]['missing']['asked']['design']['wilson'], 3)}, fp 0 "
                  f"{reps[t]['missing']['asked']['design_fp0']['k']}/{m['gate_visible']}" for t in TIERS)
      + ". Too few to estimate recall; listed so the share of structure-visible errors is plain.")
    w("")
    w("## Table C: self-corrected wrong grasps (item spec 4(c))")
    w("")
    w("Class 1 ('Mispick': the person picks a wrong object, notices and releases it without using it; " + PAPER
      + "#page=3). A pick-time wrong_object ALERT, as the engine raises the moment a wrong label is read, would fire "
      "on each of these grasps (with perfect object reading), although the person fixes it unprompted. Segment "
      "duration = grasp to release (supplement Sec. 7.5, #page=2), so it bounds how long a hold-until-use deferral "
      "must wait to let the person self-correct. Mispick boundaries carry no published inter-annotator agreement: "
      f"the 88.8 tIoU ignored the undefined (-1) segments, which hold every mispick ({SUPPLEMENT}#page=3, Sec. 8.1), "
      "and the annotation tool stepped the video one second at a time (Sec. 7.6, #page=3), so durations are good to "
      "about +-1 s. Rates per hour of annotated span; 5 of 10 recordings per task hold staged mistakes (Caveats), so "
      "they are not natural base rates.")
    w("")
    w("| Subset | Videos | Hours | Mispicks | Mispicks/h [Garwood] | Per hour of video (paper lengths) | "
      "Wrong-object events (class 0 + 1) | Mispick share [Wilson] | Duration median (s) | p90 linear (s) | p90 "
      "nearest rank (s) | Range (s) | Class 0 median (s) |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for sub in ("all", "chemistry", "other"):
        g = lo["grasps"][sub]
        w(f"| {sub} | {g['videos']} | {g['hours']:.3f} | {g['mispick_n']} | {_f(g['mispick_per_h'])} "
          f"{_ci(g['mispick_per_h_garwood'])} | {_f(g['mispick_per_video_h'])} ({_f(g['video_hours_paper'], 3)} h) | "
          f"{g['mispick_n'] + g['object_n']} | {_f(g['share'], 3)} "
          f"{_ci(g['share_wilson'], 3)} | {_f(g['dur_median_s'])} | {_f(g['dur_p90_linear_s'])} | "
          f"{_f(g['dur_p90_nearest_rank_s'])} | {_f(g['dur_min_s'])}-{_f(g['dur_max_s'])} | "
          f"{_f(g['object_dur_median_s'])} |")
    w("")
    ga, gc = lo["grasps"]["all"], lo["grasps"]["chemistry"]
    w(f"Read as alerts: with perfect object reading, {_f(ga['share'], 3)} {_ci(ga['share_wilson'], 3)} of "
      f"pick-time wrong_object ALERTs (chemistry {_f(gc['share'], 3)} {_ci(gc['share_wilson'], 3)}) would land on a "
      "grasp the person releases unprompted: about half; neither interval excludes values below 0.5. Class 0 also "
      "counts uses of the wrong "
      f"number of objects ({PAPER}#page=3), which a label reader would not flag as a wrong object, so the share's "
      "denominator is not exactly the wrong-label events. 'Per hour of video' divides by the paper's Table 2 average "
      "video length x 10 videos per task (" + PAPER + "#page=4).")
    w("")
    w("Share of mispicks released within a hold of: " + ", ".join(f"{k} s {_f(v, 3)}"
                                                                 for k, v in ga["released_within"].items())
      + f" (all {ga['mispick_n']}). Not measurable here: when a class-0 object is first used, so how much a hold "
      "delays a true wrong-object ALERT (a class-0 segment spans the whole step, grasp to release).")
    w("")
    w("## Comparison with CaptainCook4D")
    w("")
    cmp_ = cc4d_comparable(reps)
    cc_note = ("equal to this code state (code sha256, design channels, policies and R checked by "
               "egooops.cc4d_comparable)" if cmp_["equal"] else
               "NOT this code state: " + "; ".join(cmp_["differs"]) + ". The CaptainCook4D rows below are not "
               "comparable until P16's replay is rerun here (`python3 -m assistant.replay.captaincook --score-json "
               "--tier <t>`)")
    w("Per hour the corpora differ in pace: EgoOops has "
      f"{pace:.1f} step segments per hour of annotated span "
      f"({fo['chemistry']['performed'] / max(fo['chemistry']['hours'], 1e-9):.1f} in chemistry), CaptainCook4D's "
      "normal recordings 51.3 performed steps/h (2,432 in 47.44 h, P16). CaptainCook4D's design-feed false ASKs/h, "
      "linear list L / DAG-aware upper bound D / lower bound D-own: "
      + "; ".join(f"at the {state} designs " + ", ".join(f"{t} {'/'.join('%.2f' % x for x in v[t])}" for t in TIERS)
                  for state, v in CC4D_LINEAR.items())
      + " (cycle 3: assistant/replay/RESULTS.md as committed at 1eccb8a, Table 1, generated at code state ee48086; "
      "cycle 4: assistant/replay/README.md at 1eccb8a, 'Design rows after the cycle-3 design items'). EgoOops is "
      "replayed with a linear chain, so the like-for-like figure is CaptainCook4D's L: "
      + "; ".join(f"{t} {_f(reps[t]['false_asks']['design']['all']['false_per_h'])} false ASKs/h here against "
                  f"{CC4D_LINEAR['cycle 4 (8c8aeea = 1eccb8a)'][t][0]:.2f}" for t in TIERS)
      + " at 8c8aeea's designs (only valid if the note on the code state below says 'equal'). LoFi fell from cycle "
      "3 to cycle 4 because spurious recognitions confirm steps (P16). Per step, P16 item 1's form transfers both "
      "corpora to the program's pace: max over f in {design, 0} of A_f / S x R, R = the program's step rate from "
      f"assistant.procedure.load_all() ({rph:.2f}/h: {lo['program_step_rate']['steps']} steps, "
      f"{lo['program_step_rate']['dur_s']:.1f} s at this code state); never scored (P16 item 5: a second corpus "
      "joins only through its own Rule-changes entry). P16 defines A_f as all ASKs and S as performed steps, on "
      "recordings without mistakes, where every ASK is false and every step is done right. EgoOops videos hold "
      "mistakes, so two readings are given: 'P16-like' (A_f = false ASKs, S = (video, step) pairs with a correct "
      "segment) and 'P16 literal' (A_f = all ASKs, S = performed (video, step) pairs, any segment). CaptainCook4D: "
      f"P16 judge's run at {CC4D_P16_STATE}, variant D, A_f = all ASKs on the 164 normal recordings, S = 2432 "
      f"performed steps; its inputs are {cc_note}. EgoOops uses the linear chain (its texts have no graph); "
      "CaptainCook4D's D is the upper bound of a DAG-aware gate, so the structures differ.")
    w("")
    w("| Corpus | Tier | Subset | Reading | A (design fp) | A (fp 0) | S | max A / S | x R (/h) |")
    w("|---|---|---|---|---|---|---|---|---|")
    for t in TIERS:
        for sub in ("all", "chemistry", "other"):
            q = reps[t]["p16_form"][sub]
            for label, x in (("P16-like", q), ("P16 literal", q["literal"])):
                w(f"| EgoOops | {t} | {sub} | {label} | {x['a_design']} | {x['a_fp0']} | {x['s']} | "
                  f"{_f(x['share_max'], 3)} | {_f(x['value'])} |")
        c = CC4D_P16[t]
        w(f"| CaptainCook4D (P16, {CC4D_P16_STATE}{'' if cmp_['equal'] else '; NOT this code state'}) | {t} | "
          f"normal recordings | P16 | {c['a_design']} | {c['a_fp0']} | {c['s']} | "
          f"{max(c['a_design'], c['a_fp0']) / c['s']:.3f} | {c['value']:.2f} {_ci(c['ci'])} (participant bootstrap) |")
    w("")
    w("At the design's own fp_per_min only (without P16's f = 0 run) the share of correctly done steps asked is "
      + "; ".join(
          f"{t} {_f(reps[t]['false_asks']['design']['all']['false_share'], 3)} here against "
          f"{CC4D_P16[t]['a_design'] / CC4D_P16[t]['s']:.3f} in CaptainCook4D" for t in TIERS) + ".")
    w("")
    w("## Caveats")
    w("")
    w(f"- Small n: {cnt['videos']} videos from four participants, {cnt['mistakes']} mistake segments, "
      f"{ga['mispick_n']} mispicks ({lo['grasps']['chemistry']['mispick_n']} in chemistry). Intervals are wide, and "
      "the video bootstrap cannot cluster by participant (no participant id is released).")
    w("- Staged mistakes: in each task 5 of 10 recordings contain mistakes made on purpose, planned in advance "
      f"({PAPER}#page=4; {SUPPLEMENT}#page=2, Sec. 7.4); the release does not mark which. Per-hour mistake rates are "
      "not natural base rates, and the mispick share may be biased in either direction: the supplement says the "
      "staged mistakes were assumed in advance but does not list their classes. Class 0 also counts uses of the "
      f"wrong number of objects ({PAPER}#page=3), which a label reader would not flag.")
    w("- Table B's two visibility columns are bounds set by an assumption (whether a recogniser reports a wrongly "
      f"done step), not counts: 0 by construction to {tot['visible_if_unrecognised']} of {tot['n']}.")
    w(f"- Not wet-lab work: seated desk tasks ({SUPPLEMENT}#page=2). Chemistry is colour mixture (solutions of "
      "detergent and fluorescent paint examined under a blacklight) and ionic reaction (chemical solutions dropped "
      f"on metal plates, a small metal piece moved with tweezers) ({PAPER}#page=3, #page=4); the rest are "
      "electrical circuits, toy blocks and cardboard crafts. Cardboard is "
      f"{cnt['per_task'].get('cardboard', {}).get('hours', 0) / max(cnt['hours_annotated_span'], 1e-9):.0%} of the "
      "annotated hours, so it dominates every all-video rate; read the chemistry rows for the lab-like part.")
    w("- No severities and no commit points: every step has severity 3, and nothing marks when a mistake becomes "
      "irreversible, so nothing here says whether a catch came in time.")
    w("- Linear chain against real order: the texts are numbered lists, but people reorder, pause and resume "
      "(order counts above). Every early false ASK is the cost of reading the list as a strict order; CaptainCook4D's "
      "DAG variants show the same effect.")
    w("- The undefined (-1) segments are invisible to every feed here; a real recogniser might label a mispick as the "
      "step it resembles. The spurious-recognition model (within 2 steps of the one in progress) is perception.py's, "
      "not a measured error model.")
    w("- One draw of the design feed per video (seed 7); no interval covers seed-to-seed spread.")
    w("- ASKs are counted as raised, not heeded (the simulator's p_notice is not applied). Hours are annotated span, "
      "not video length.")
    text = "\n".join(L) + "\n"
    if path is not None:
        tmp = Path(path).with_name(Path(path).name + ".tmp")
        tmp.write_text(text)
        os.replace(tmp, path)
    return text


def _clean(x):
    """JSON-safe copy: tuples to lists, NaN to None, int keys to strings."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, float) and math.isnan(x):
        return None
    if isinstance(x, (np.floating, np.integer)):
        return _clean(x.item())
    return x


def write_json(rep: dict, out: Path, code_state: str = "", today: str = "") -> Path:
    target = Path(out) / f"egooops_{rep['tier']}.json"
    body = dict(rep, code_state=code_state or "not recorded", generated=today or date.today().isoformat())
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text("DRYRUN\n" + json.dumps(_clean(body), indent=1) + "\n")
    os.replace(tmp, target)
    return target


HERE = Path(__file__).resolve().parent


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tier", choices=TIERS + ("both",), default="both")
    ap.add_argument("--fetch", action="store_true", help="clone the annotations into the cache if missing")
    ap.add_argument("--cache", type=Path, default=None,
                    help="corpus directory (default: $ARGLASSES_CACHE/egooops, else ~/.cache/arglasses/egooops)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, default=None, help="JSON directory (default: $ARGLASSES_OUT, else eval/)")
    ap.add_argument("--results", type=Path, default=HERE / "EGOOOPS.md",
                    help="with both tiers: the DRYRUN results file (default assistant/replay/EGOOOPS.md)")
    ap.add_argument("--no-results", action="store_true", help="write the JSON only")
    ap.add_argument("--code-state", default=None, help="text recorded as the code state")
    a = ap.parse_args(argv)
    tiers = TIERS if a.tier == "both" else (a.tier,)
    out = Path(a.out) if a.out is not None else out_dir()
    out.mkdir(parents=True, exist_ok=True)
    for t in tiers:  # a refused run must not leave an older value behind
        (out / f"egooops_{t}.json").unlink(missing_ok=True)
    try:
        root = fetch(a.cache) if a.fetch else Path(a.cache or cache_dir())
        corpus = load_corpus(root)
        reps = {t: tier_report(corpus, t, load_params(t), a.seed) for t in tiers}
    except (ReplayRefused, OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as e:
        raise SystemExit(f"egooops: refused, nothing written: {type(e).__name__}: {e}") from None
    code_state = a.code_state if a.code_state is not None else _code_state()
    today = date.today().isoformat()
    for t in tiers:
        print(f"wrote {write_json(reps[t], out, code_state, today)}")
    if len(tiers) == len(TIERS) and not a.no_results:
        write_results(reps, a.results, code_state, today)
        print(f"wrote {a.results}")


if __name__ == "__main__":
    main()
