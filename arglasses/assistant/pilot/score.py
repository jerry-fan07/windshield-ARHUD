"""B-47: score labelled pilot sessions into R-AI-4..8 (research/pilot-protocol.md 5.2-5.5, 6.1, 7.1-7.2).

    python3 -m assistant.pilot.score --sessions DIR --tier lofi --out FILE
    python3 -m assistant.pilot.score --sessions DIR --tier lofi --out FILE --sim eval/sim_lofi.json --phase0

Inputs (README.md in this directory lists every field):
  DIR/<session>.jsonl         header, obs, alert and truth lines, exactly as assistant/perception/jsonl.py writes and
                              reads them (read_session)
  DIR/<session>.sidecar.json  the protocol 5.3-5.5 annotations: participant, arm, work time, step boundaries, seeds
                              (delivery, converted, averted_after_alert, reach_t, onset_action_t, self_corrected_t,
                              card text, ...), per-alert found / dismissed / fa_class. A first line DRYRUN marks a
                              simulated export.
  DIR/<session>.vlm.jsonl     optional: the VLM request log, searched for card text
  DIR/study.json              optional: study-level values (p_notice, p_prev, cue_lead_frac, cue_lower_bound)

Matching is assistant/sim/run.py score_run's, with COMPAT imported from it: an ALERT, a timing CUE (timing errors only)
or an ASK, of a type in COMPAT[error_type], about the error's step, with alert.t >= the error's time; the earliest
heeded one is the catch, before commit if alert.t <= deadline. ALERTs and timing CUEs are heeded. An ASK is heeded if
the wearer found the error (E seeds and natural errors: per ASK, in the sidecar) or with p_notice (S seeds). An unheeded
ASK is still matched: neither a catch nor a false alarm. An ALERT that matches nothing is a false alarm. Adjudication
(5.4) removes one only with its evidence: (b) needs the added truth line that matches it, (d) an averted_after_alert
seed whose step, type and time window it fits; a (b) or (d) label without that evidence is refused. Then 5.3 item 5
(self-correction) and 5.4 (d) (averted after alert) apply, each with its two sensitivities.

Output: summary.json (estimates, bounds, n, n_eff, DE, coverage, sensitivities, scorer version), written only to
--out. A summary computed from simulated sessions begins with the line DRYRUN (CYCLE.md "Dry runs are not
measurements"), so calc.sources.measurement() grades it 0; it is never written under measurements/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from calc.params import ROOT, load_requirements

from ..modality import SPEAK_MIN_SEVERITY, modality
from ..perception.jsonl import read_session
from ..procedure import load_all
from ..sim.run import COMPAT, CUE_LEAD_FRAC, CUE_PREVENTION, P_NOTICE, PREVENTABLE
from . import SCORER_VERSION

try:  # bounds, intervals and the negative-binomial check need scipy; the point estimates do not
    from scipy import optimize, special, stats
except ImportError:  # pragma: no cover - scipy is installed by tools/setup.sh
    optimize = special = stats = None

# one-sided; data/pilot-protocol.yaml#pilot-n-recall-lofi.alpha_one_sided (ASSUMED there: a program choice, protocol
# 6.1 and Open question 6)
ALPHA = 0.05
SYNC_MAX_S = 0.5  # protocol 5.1 'Clock': a session whose clock offset exceeds 0.5 s is excluded
AGREE_MAX_S = 2.0  # protocol 5.3 item 7: annotator differences over 2 s go to a third annotator
BOOT_RESAMPLES = 10_000  # protocol 7.1, R-AI-4 sensitivity (also used for R-AI-8 and the session bootstrap)
BOOT_SEED = 47  # fixed so a summary is reproducible; preregister it with the scorer version (protocol 7.5 item 7)
# Used only when rho cannot be estimated (fewer than 2 participants): the planning value,
# data/pilot-protocol.yaml#pilot-design-effect-plan.rho_plan (ASSUMED there).
RHO_PLAN = 0.10
# Protocol 7.4 item 1: if the Phase-0 rho-hat exceeds this, add participants;
# data/pilot-protocol.yaml#pilot-design-effect-plan.rho_max_for_plan (derived there).
RHO_MAX_FOR_PLAN = 0.13
ARMS = ("A", "B", "WOZ")
DELIVERIES = ("E", "S", "natural")
FA_CLASSES = ("a", "b", "c", "d")
PROP_ROWS = {"R-AI-4": "recall", "R-AI-5": "before_commit", "R-AI-8": "protected"}
RATE_ROWS = {"R-AI-6": "fa_per_hour", "R-AI-7": "asks_per_hour"}
VARIANTS = ("primary", "selfcorr_censored", "selfcorr_caught", "averted_all_caught", "averted_none_counted",
            "averted_none_as_missed", "onset_action_t")
CAUGHT_BEFORE = (True, True, False, False)  # (hard, hard_before, soft, soft_before)
MISSED = (False, False, False, False)
# The same first-line rule as calc.sources.DRYRUN (CYCLE.md: every dry-run file begins with the line DRYRUN).
DRYRUN_LINE = re.compile(r"^\s*#?\s*DRYRUN\b(?!\s*:\s*(?:false|no|off|0)\b)", re.I)


class ScoreError(Exception):
    """Inputs the scorer refuses: missing or inconsistent files, a mix of simulated and real sessions."""


@dataclass
class Options:
    tier: str = "lofi"
    sim: str | Path | None = None  # coverage fill (7.2); default eval/sim_<tier>.json, read-only
    alpha: float = ALPHA
    boot: int = BOOT_RESAMPLES
    boot_seed: int = BOOT_SEED
    p_notice: float | None = None  # override; default: estimated from the pilot, else study.json, else model.yaml
    p_prev: float | None = None  # override; default: the cued A/B estimate (6.6), else study.json, else model.yaml
    cue_lead_frac: float | None = None  # override; default study.json, else model.yaml
    cue_lower_bound: bool | None = None  # u_i counts a CUE only at or after the step start; default study.json, else on
    phase0: bool = False  # protocol 7.4 item 1: report nuisance parameters only
    today: str | None = None


# ------------------------------------------------------------------------------------------------------------- input
def _truthy(v) -> bool:
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "no", "off", "0")
    return bool(v)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def read_marked_json(path) -> tuple[dict, bool]:
    """A JSON object, optionally preceded by one line DRYRUN. Returns (object, dryrun); a truthy DRYRUN key also
    marks it."""
    text = Path(path).read_text(encoding="utf-8-sig")
    first, _, rest = text.partition("\n")
    marked = bool(DRYRUN_LINE.match(first))
    try:
        obj = json.loads(rest if marked else text)
    except json.JSONDecodeError as e:
        raise ScoreError(f"{path}: not JSON ({e})") from e
    if not isinstance(obj, dict):
        raise ScoreError(f"{path}: not a JSON object")
    return obj, marked or _truthy(obj.get("DRYRUN"))


@dataclass
class Session:
    sid: str
    header: dict
    obs: list
    alerts: list
    truth: list
    side: dict
    proc: object
    simulated: bool
    vlm_text: str = ""

    @property
    def arm(self) -> str:
        return self.side.get("arm")

    @property
    def participant(self) -> str:
        return str(self.side.get("participant"))

    def steps(self) -> dict:
        return {k: (float(v[0]), float(v[1])) for k, v in (self.side.get("steps") or {}).items()}

    def work_s(self):
        w = self.side.get("work_s")
        if w is None and self.simulated:
            w = self.header.get("duration_s")
        return float(w) if _num(w) else None


def load_sessions(d) -> tuple[list[Session], dict, bool]:
    """Every DIR/<session>.jsonl with its sidecar; study.json if present. Returns (sessions, study, study_dryrun)."""
    d = Path(d)
    if not d.is_dir():
        raise ScoreError(f"{d}: not a directory")
    procs = {p.id: p for p in load_all()}
    study, study_dry = read_marked_json(d / "study.json") if (d / "study.json").is_file() else ({}, False)
    out, problems = [], []
    for f in sorted(d.glob("*.jsonl")):
        if f.name.endswith(".vlm.jsonl"):
            continue
        sid = f.name[: -len(".jsonl")]
        sc = d / f"{sid}.sidecar.json"
        if not sc.is_file():
            problems.append(f"{sid}: no sidecar {sc.name}")
            continue
        header, obs, alerts, truth = read_session(f)
        side, side_dry = read_marked_json(sc)
        proc = procs.get(header.get("procedure"))
        if proc is None:
            problems.append(f"{sid}: header procedure {header.get('procedure')!r} is not one of {sorted(procs)}")
            continue
        vlm = "".join((d / f"{sid}{ext}").read_text(errors="replace") + "\n"
                      for ext in (".vlm.jsonl", ".vlm.txt") if (d / f"{sid}{ext}").is_file())
        simulated = side_dry or _truthy(header.get("DRYRUN")) or header.get("source") == "simulator"
        out.append(Session(sid, header, obs, alerts, truth, side, proc, simulated, vlm))
    if problems:
        raise ScoreError("\n".join(problems))
    if not out:
        raise ScoreError(f"{d}: no <session>.jsonl files")
    return out, study, study_dry


def _seeds(s: Session) -> list[dict]:
    return list(s.side.get("seeds") or [])


def _ann(s: Session) -> dict[int, dict]:
    return {int(k): (v or {}) for k, v in (s.side.get("alerts") or {}).items()}


def validate(s: Session) -> list[str]:
    """Problems that stop scoring (the analyst fixes the files; nothing is guessed)."""
    p, side = [], s.side
    modes = {e.id: e for e in s.proc.errors}
    step_ids = {st.id for st in s.proc.steps}
    if side.get("arm") not in ARMS:
        p.append(f"arm {side.get('arm')!r} is not one of {ARMS}")
    if not str(side.get("participant") or "").strip():
        p.append("no participant")
    if side.get("arm") == "A" and s.work_s() is None:
        p.append("arm A session without work_s (the annotated work time, protocol 7.1 R-AI-6)")
    for k in ("sync_offset_s", "work_s", "work_s_sim"):
        if side.get(k) is not None and not _num(side[k]):
            p.append(f"{k} {side[k]!r} is not a number")
    n0 = len(p)
    for sid_, se in (side.get("steps") or {}).items():
        if sid_ not in step_ids:
            p.append(f"steps: {sid_!r} is not a step of {s.proc.id}")
        elif not (isinstance(se, (list, tuple)) and len(se) == 2 and all(_num(x) for x in se) and se[0] <= se[1]):
            p.append(f"steps.{sid_}: want [start, end] in seconds")
    steps = s.steps() if len(p) == n0 else {}
    count = defaultdict(int)
    alerts = s.alerts
    tmatch = {}  # error id -> the alerts its truth line matches (run.py rule), for well-formed truth lines
    for tr in s.truth:
        miss = {"error", "error_type", "step", "t", "deadline"} - set(tr)
        if miss:
            p.append(f"truth line {tr}: lacks {sorted(miss)} (protocol 5.2)")
            continue
        e = modes.get(tr["error"])
        if e is None:
            p.append(f"truth {tr['error']!r}: not an error mode of {s.proc.id}")
            continue
        ok = True
        if tr["error_type"] != e.type or tr["step"] != e.step:
            p.append(f"truth {tr['error']!r}: error_type/step {tr['error_type']}/{tr['step']} but the procedure says "
                     f"{e.type}/{e.step}")
            ok = False
        if not (_num(tr["t"]) and _num(tr["deadline"])):
            p.append(f"truth {tr['error']!r}: t and deadline must be numbers")
            ok = False
        if ok:
            tmatch[tr["error"]] = match(tr, alerts, error_time(tr, steps, s.proc))[0]
        count[tr["error"]] += 1
    p += [f"truth {k!r}: {n} lines; one per error mode per session" for k, n in count.items() if n > 1]
    seeded = {sd.get("error") for sd in _seeds(s)}
    p += [f"truth {k!r}: no seeds[] record; record an unseeded error as delivery 'natural' (protocol 5.3 item 6)"
          for k in count if k not in seeded]
    ann = {}
    for k, v in (side.get("alerts") or {}).items():
        try:
            i = int(k)
        except (TypeError, ValueError):
            p.append(f"alerts key {k!r} is not an alert index")
            continue
        if not 0 <= i < len(alerts):
            p.append(f"alerts[{i}]: the session has {len(alerts)} alert lines")
        elif (v or {}).get("fa_class") is not None and v["fa_class"] not in FA_CLASSES:
            p.append(f"alerts[{i}]: fa_class {v['fa_class']!r} is not one of {FA_CLASSES}")
        else:
            ann[i] = v or {}
    ids, errs = set(), set()
    averting, d_ok = set(), set()  # 5.4 (d): the averting alerts, and every alert a (d) label may name
    for i, sd in enumerate(_seeds(s)):
        w = f"seeds[{i}]"
        e = modes.get(sd.get("error"))
        if e is None:
            p.append(f"{w}: error {sd.get('error')!r} is not an error mode of {s.proc.id}")
            continue
        if sd.get("delivery") not in DELIVERIES:
            p.append(f"{w}: delivery {sd.get('delivery')!r} is not one of {DELIVERIES}")
        sid_ = sd.get("seed_id", e.id)
        if sid_ in ids:
            p.append(f"{w}: duplicate seed_id {sid_!r}")
        if e.id in errs:
            p.append(f"{w}: a second seed of mode {e.id!r} in one session")
        ids.add(sid_)
        errs.add(e.id)
        if sd.get("averted_after_alert"):
            if s.arm != "A":
                p.append(f"{w}: averted_after_alert outside arm A (5.4 (d): an alert the wearer saw)")
            if sd.get("converted"):
                p.append(f"{w}: averted_after_alert and converted are exclusive (protocol 5.3 item 4)")
            ai = averted_alert(sd, e, alerts, steps)
            s0 = steps.get(e.step, (None, None))[0]
            away = sd.get("turned_away_t")
            if away is not None and not _num(away):
                p.append(f"{w}: turned_away_t {away!r} is not a number")
                away = None
            if ai is None:
                p.append(f"{w}: averted_after_alert but no compatible ALERT or ASK about {e.step!r} (5.4 (d))")
            else:
                a = alerts[ai]
                if a.step != e.step or a.type not in COMPAT[e.type] or a.level not in ("ALERT", "ASK"):
                    p.append(f"{w}: alert {ai} is not a compatible ALERT or ASK about {e.step!r} (5.4 (d))")
                elif (s0 is not None and a.t < s0) or (away is not None and a.t > float(away)):
                    p.append(f"{w}: alert {ai} at {a.t} s is outside step start..turned_away_t (5.4 (d))")
                else:
                    averting.add(ai)
            if away is not None:  # further compatible alerts inside the window may be labelled (d) too
                d_ok |= {j for j, a in enumerate(alerts) if a.step == e.step and a.level in ("ALERT", "ASK")
                         and a.type in COMPAT[e.type] and (s0 is None or a.t >= s0) and a.t <= float(away)}
        elif s.arm in ("A", "B") and sd.get("staged_ok") is not False and _converted(sd) and e.id not in count:
            p.append(f"{w}: converted seed {e.id!r} has no truth line (protocol 5.3 item 4)")
        elif not _converted(sd) and e.id in count:
            p.append(f"{w}: seed {e.id!r} is neither converted nor averted_after_alert but has a truth line (5.3 item 4)")
        elif (s.arm == "A" and sd.get("delivery") in ("E", "natural") and sd.get("staged_ok") is not False
              and e.id in tmatch):
            sc = sd.get("self_corrected_t")
            for j in tmatch[e.id]:
                if (alerts[j].level == "ASK" and (not _num(sc) or alerts[j].t < sc)
                        and ann.get(j, {}).get("found") not in (True, False)):
                    p.append(f"alerts[{j}]: ASK matched to {e.id!r} lacks found (protocol 5.4 ASKs, 7.1)")
    matched_any = set().union(*tmatch.values()) if tmatch else set()
    for i, v in ann.items():
        if alerts[i].level != "ALERT":
            continue
        if v.get("fa_class") == "b" and i not in matched_any:
            p.append(f"alerts[{i}]: fa_class (b) but no truth line matches it (protocol 5.4 (b): a truth line is "
                     "added and the alert becomes a match)")
        if v.get("fa_class") == "d" and i not in averting | d_ok:
            p.append(f"alerts[{i}]: fa_class (d) but no averted_after_alert seed names it or holds it in its step "
                     "start..turned_away_t window (protocol 5.4 (d))")
    return p


def _converted(sd: dict) -> bool:
    """S seeds always convert (protocol 2.3) unless the sidecar says the card was not carried out; natural errors
    happened; E seeds as annotated."""
    if sd.get("delivery") == "S":
        return sd.get("converted") is not False
    if sd.get("delivery") == "natural":
        return True
    return bool(sd.get("converted"))


def session_exclusion(s: Session) -> str | None:
    side = s.side
    if _truthy(side.get("staff_dry_run")):
        return "staff dry run (protocol 7.4 item 1: not analysed)"
    if side.get("truth_capture_ok") is False:
        return "truth-capture failure (protocol 7.4 item 3: excluded and repeated)"
    off = side.get("sync_offset_s")
    if off is not None and abs(off) > SYNC_MAX_S:
        return f"clock offset {off} s over {SYNC_MAX_S} s (protocol 5.1)"
    return None


# ---------------------------------------------------------------------------------------------------------- matching
def error_time(truth: dict, steps: dict, proc) -> float:
    """run.error_time: the truth t, except for wrong_order (the earlier of t and the next planned step's start). No
    procedure has a wrong_order mode today, so this is the truth t for all 48 modes."""
    t = float(truth["t"])
    if truth["error_type"] != "wrong_order":
        return t
    ids = [st.id for st in proc.steps]
    k = ids.index(truth["step"])
    if k + 1 < len(ids) and ids[k + 1] in steps:
        return min(t, steps[ids[k + 1]][0])
    return t


def match(truth: dict, alerts: list, t_err: float) -> tuple[list[int], list[int]]:
    """(matched, early): indices of the alerts run.score_run matches to this error (an unheeded ASK included), and of
    the compatible ones refused because they fired before the error happened (alert.t < t)."""
    et, step = truth["error_type"], truth["step"]
    ok = COMPAT[et]
    matched, early = [], []
    for i, a in enumerate(alerts):
        if a.step != step:
            continue
        if a.level == "CUE" and not (et == "timing" and a.type == "timing"):
            continue
        if a.type not in ok:
            continue
        (early if a.t < t_err else matched).append(i)
    return matched, early


def outcome(idx: list[int], alerts: list, ann: dict, delivery: str, deadline: float, before_t=None):
    """((hard, hard_before, soft, soft_before), first hard t) over an error's matched alerts. hard: an ALERT, a timing
    CUE or an ASK after which the wearer found the error (E seeds, natural errors); soft: only an ASK on an S seed,
    credited p_notice (protocol 7.1). before_t: only alerts strictly before it count (5.3 item 5)."""
    hard = hard_b = soft = soft_b = False
    first = None
    for i in idx:
        a = alerts[i]
        if before_t is not None and not a.t < before_t:
            continue
        if a.level == "ASK":
            if delivery == "S":
                soft = True
                soft_b = soft_b or a.t <= deadline
                continue
            if ann.get(i, {}).get("found") is not True:
                continue
        hard = True
        hard_b = hard_b or a.t <= deadline
        first = a.t if first is None else min(first, a.t)
    return (hard, hard_b, soft and not hard, soft_b and not hard_b), first


def averted_alert(sd: dict, mode, alerts: list, steps: dict) -> int | None:
    """The alert that averted a 5.4 (d) seed: alert_index if given, else the alert at alert_t, else the earliest
    compatible ALERT or ASK about the seed's step between the step start and turned_away_t."""
    if sd.get("alert_index") is not None:
        i = int(sd["alert_index"])
        return i if 0 <= i < len(alerts) else None
    ok = [i for i, a in enumerate(alerts) if a.step == mode.step and a.level in ("ALERT", "ASK")
          and a.type in COMPAT[mode.type]]
    if sd.get("alert_t") is not None:
        at = [i for i in ok if abs(alerts[i].t - float(sd["alert_t"])) <= 1e-6]
        return at[0] if at else None
    s0 = steps.get(mode.step, (None, None))[0]
    away = sd.get("turned_away_t")
    ok = [i for i in ok if (s0 is None or alerts[i].t >= s0) and (away is None or alerts[i].t <= float(away))]
    return min(ok, key=lambda i: alerts[i].t) if ok else None


def cued(alerts: list, step: str, steps: dict, lead_frac: float, lower_bound: bool) -> bool:
    """run.score_run's `cued`: an info CUE about the step by step start + lead_frac x max(duration, 0.5); with
    lower_bound, not before the step start (the cycle-4 pre-cue lower bound, cycles/c003/live-step-attribution.md)."""
    if step not in steps:
        return False
    s0, s1 = steps[step]
    lead = s0 + lead_frac * max(s1 - s0, 0.5)
    return any(a.level == "CUE" and a.type == "info" and a.step == step and a.t <= lead
               and (not lower_bound or a.t >= s0) for a in alerts)


# ------------------------------------------------------------------------------------------------------- leak checks
def norm_text(s: str) -> str:
    """Case, width, micro sign and whitespace folded, so a card read by OCR matches its typed text."""
    s = unicodedata.normalize("NFKC", str(s)).casefold().replace("µ", "u").replace("μ", "u")
    return re.sub(r"\s+", " ", s).strip()


def _strings(x, path):
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(v, f"{path}.{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from _strings(v, f"{path}[{i}]")


def _tag_rx(tag) -> re.Pattern:
    """A numeric AprilTag id (36h11: 0-586; 587 codes, https://raw.githubusercontent.com/AprilRobotics/apriltag/master/
    tag36h11.c line 625 `tf->ncodes = 587;`, read 2026-12-05) matches only next to a tag marker, so a volume of 17 is
    no hit; a text id matches as a whole token."""
    s = norm_text(tag)
    if re.fullmatch(r"\d+", s):
        return re.compile(r"(?:april\s*tag|apriltag|tag36h11|36h11|tag)\s*[#:_-]?\s*(?:id\s*[#:_-]?\s*)?0*"
                          + str(int(s)) + r"(?!\d)")
    return re.compile(r"(?<!\w)" + re.escape(s) + r"(?!\w)")


def _bare_rx(tag) -> re.Pattern | None:
    """A numeric tag id as a bare number (not part of a longer number or a decimal)."""
    s = norm_text(tag)
    if not re.fullmatch(r"\d+", s):
        return None
    return re.compile(r"(?<![\d.])0*" + str(int(s)) + r"(?!\d|\.\d)")


def leak_hits(s: Session) -> list[dict]:
    """Card text of any seed in an alert (message, guard original, evidence), an observation or the VLM request log;
    a listed tag id in an alert or an observation (protocol 2.3, 4 'Truth tags', item spec 6). Also, kind
    'tag_id_unmarked': a listed numeric tag id as a bare number in an alert message (item spec 6's literal check);
    reported only, since alert messages carry volumes, counts and wells."""
    cards = [(sd.get("seed_id", sd.get("error")), norm_text(sd["card_text"])) for sd in _seeds(s)
             if sd.get("card_text") and len(norm_text(sd["card_text"])) >= 4]
    tags = [t for t in (s.side.get("tag_ids") or []) if str(t).strip()]
    rxs = [(t, _tag_rx(t)) for t in tags]
    hay = []
    for i, a in enumerate(s.alerts):
        hay.append((f"alert[{i}].message", a.step, a.message))
        hay += [(p, a.step, v) for p, v in _strings(a.evidence, f"alert[{i}].evidence")]
    for i, o in enumerate(s.obs):
        hay += [(p, o.step, v) for p, v in _strings(o.data, f"obs[{i}].data")]
    hay += [(f"vlm log line {n}", None, ln) for n, ln in enumerate(s.vlm_text.splitlines(), 1)]
    hits = []
    for where, step, text in hay:
        t = norm_text(text)
        hits += [dict(kind="card_text", seed=sid, where=where, step=step) for sid, c in cards if c in t]
        if not where.startswith("vlm"):
            hits += [dict(kind="tag_id", tag=tag, where=where, step=step) for tag, rx in rxs if rx.search(t)]
    want = {norm_text(t) for t in tags}
    for i, o in enumerate(s.obs):
        for k, v in (o.data or {}).items():  # a tag-named key, or a string value that is exactly a listed id (a decode)
            if (not isinstance(v, (bool, dict, list)) and ("tag" in str(k).lower() or isinstance(v, str))
                    and norm_text(v) in want):
                hits.append(dict(kind="tag_id", tag=v, where=f"obs[{i}].data.{k}", step=o.step))
    bare = [(t, rx) for t, rx in ((t, _bare_rx(t)) for t in tags) if rx is not None]
    for i, a in enumerate(s.alerts):
        t = norm_text(a.message)
        for tag, rx in bare:
            if rx.search(t) and not any(h["kind"] == "tag_id" and h["where"] == f"alert[{i}].message" for h in hits):
                hits.append(dict(kind="tag_id_unmarked", tag=tag, where=f"alert[{i}].message", step=a.step))
    for h in hits:
        h["session"] = s.sid
    return hits


# -------------------------------------------------------------------------------------------------------- statistics
def cp_lower(x: float, n: float, alpha: float = ALPHA):
    """One-sided (1 - alpha) Clopper-Pearson lower bound, Beta(alpha; x, n - x + 1), 0 at x = 0 (protocol 6.1, 6.7);
    real-valued arguments for effective counts."""
    if stats is None or n <= 0:
        return None
    if x <= 0:
        return 0.0
    return float(stats.beta.ppf(alpha, x, n - x + 1))


def cp_upper(x: float, n: float, alpha: float = ALPHA):
    if stats is None or n <= 0:
        return None
    if x >= n:
        return 1.0
    return float(stats.beta.ppf(1 - alpha, x + 1, n - x))


def wilson(x: float, n: float, level: float = 0.95):
    """Two-sided Wilson score interval (protocol 6.1; description only)."""
    if stats is None or n <= 0:
        return None
    z = float(stats.norm.ppf(1 - (1 - level) / 2))
    c = (x + z * z / 2) / (n + z * z)
    h = z / (n + z * z) * math.sqrt(max(x * (n - x) / n, 0.0) + z * z / 4)
    return [max(0.0, c - h), min(1.0, c + h)]


def garwood_upper(k: float, T: float, alpha: float = ALPHA):
    """One-sided (1 - alpha) Garwood upper bound on a Poisson rate: chi2(1 - alpha; 2(k + 1)) / (2T); 2.996/T at
    k = 0 (protocol 6.1, 6.7)."""
    if stats is None or T <= 0:
        return None
    return float(stats.chi2.ppf(1 - alpha, 2 * (k + 1)) / (2 * T))


def garwood_interval(k: float, T: float, level: float = 0.95):
    """Two-sided exact Poisson interval (description only)."""
    if stats is None or T <= 0:
        return None
    a = (1 - level) / 2
    lo = 0.0 if k <= 0 else float(stats.chi2.ppf(a, 2 * k) / (2 * T))
    return [lo, float(stats.chi2.ppf(1 - a, 2 * (k + 1)) / (2 * T))]


def icc_anova(groups: list[list[float]]):
    """One-way ANOVA intraclass correlation over clusters (participants), with the unequal-size n0:
    rho = (MSB - MSW) / (MSB + (n0 - 1) MSW), n0 = (N - sum n_i^2 / N) / (k - 1). For 0/1 data this is Wu, Crespi &
    Wong 2012 eq 1 (doi 10.1016/j.cct.2012.05.004). None with fewer than 2 clusters or no within-cluster df."""
    groups = [list(g) for g in groups if len(g)]
    k = len(groups)
    N = sum(len(g) for g in groups)
    if k < 2 or N - k < 1:
        return None
    grand = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups)
    ssw = sum(sum((y - sum(g) / len(g)) ** 2 for y in g) for g in groups)
    msb, msw = ssb / (k - 1), ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    den = msb + (n0 - 1) * msw
    return 0.0 if den <= 0 else (msb - msw) / den


def kish_de(n_by_mode: dict, sev: dict) -> float:
    """Kish weighting design effect DE_w = n sum w_i^2 / (sum w_i)^2 over the seeds, w_i = sev_m / n_m (protocol 6.1);
    1 when every mode has k x sev seeds."""
    n = sum(n_by_mode.values())
    if n == 0:
        return 1.0
    sw = sum(sev[m] for m in n_by_mode)
    sw2 = sum(sev[m] ** 2 / nm for m, nm in n_by_mode.items())
    return n * sw2 / sw ** 2


def nb_overdispersion(counts, hours, alpha: float = ALPHA) -> dict:
    """Negative-binomial (NB2, var = mu + kappa mu^2) against Poisson, mean lambda x hours per session (a log-hours
    offset). The likelihood-ratio statistic has kappa = 0 on the boundary, so its null law is a 50:50 mixture of a point
    mass at 0 and chi2(1): p = 0.5 P(chi2(1) > LR). Source: Chernoff 1954, Self & Liang 1987 (JASA 82(398):605-610,
    doi 10.1080/01621459.1987.10478472; the JASA text not read), as stated in two secondary sources read 2026-12-05:
    Zhu, Luo, DeSantis & Maruotti, Stat Methods Med Res 26:1774-1786, doi 10.1177/0962280215588224 (PMC5045322, the
    text after eq 15: the LRT of the NB dispersion k = 0 has 'a mixture distribution with probability mass of half at
    zero and a half chi-square(1)'), and Bertinelli Salucci, Kvellestad & De Bin, arXiv:2509.00223 p.2 ('a 50:50
    mixture of point mass at 0 and chi2_1')."""
    K = np.asarray(counts, float)
    T = np.asarray(hours, float)
    K, T = K[T > 0], T[T > 0]
    out = dict(sessions=int(len(K)), kappa=0.0, lr=0.0, p=1.0, overdispersed=False,
               test="LR NB2 vs Poisson, 50:50 chi2(0)/chi2(1) boundary mixture")
    if stats is None:
        out.update(kappa=None, lr=None, p=None, overdispersed=None, note="scipy not installed")
        return out
    if len(K) < 2 or K.sum() == 0 or T.sum() <= 0:
        out["note"] = "fewer than 2 sessions or no events: no test"
        return out
    if np.any(K != np.round(K)) or np.any(K < 0):
        raise ValueError("event counts must be non-negative integers")
    lam0 = K.sum() / T.sum()
    lgk = float(special.gammaln(K + 1).sum())
    llp = float(np.sum(K * np.log(np.where(K > 0, lam0 * T, 1.0)) - lam0 * T)) - lgk
    # NB2 log-likelihood in a form that stays exact as kappa -> 0 (no gammaln(K + 1/kappa) - gammaln(1/kappa)):
    # sum_{i<K} log1p(i kappa) - (K + 1/kappa) log1p(mu kappa) + K log mu - log K!
    I = np.concatenate([np.arange(int(k)) for k in K]) if K.sum() else np.zeros(0)

    def nll(th):
        lam, kap = math.exp(th[0]), math.exp(th[1])
        mu = lam * T
        ll = (np.log1p(I * kap).sum() - np.sum((K + 1 / kap) * np.log1p(mu * kap))
              + np.sum(K * np.log(np.where(K > 0, mu, 1.0))) - lgk)
        v = -float(ll)
        return v if math.isfinite(v) else 1e300

    best = None
    for k0 in (0.01, 0.1, 1.0, 10.0):
        r = optimize.minimize(nll, [math.log(lam0), math.log(k0)], method="Nelder-Mead",
                              options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000))
        if best is None or r.fun < best.fun:
            best = r
    llnb = -best.fun
    lr = float(max(0.0, 2 * (llnb - llp)))
    lr = lr if lr > 1e-8 else 0.0
    p = 0.5 * float(stats.chi2.sf(lr, 1)) if lr > 0 else 1.0
    out.update(kappa=float(math.exp(best.x[1])) if lr > 0 else 0.0, lr=lr, p=p, overdispersed=p < alpha,
               lr_critical=float(stats.chi2.ppf(1 - 2 * alpha, 1)))
    return out


def session_boot_upper(counts, hours, alpha: float, B: int, seed: int):
    """Session-cluster percentile bootstrap upper bound on sum K / sum T (protocol 7.1 R-AI-6)."""
    K = np.asarray(counts, float)
    T = np.asarray(hours, float)
    if len(K) < 2 or T.sum() <= 0:
        return None
    rng = np.random.default_rng(seed)
    est = []
    for c in range(0, B, 1000):
        idx = rng.integers(0, len(K), size=(min(1000, B - c), len(K)))
        est.append(K[idx].sum(1) / T[idx].sum(1))
    return float(np.quantile(np.concatenate(est), 1 - alpha))


def _kappa(pairs: list[tuple[bool, bool]]):
    """Cohen's kappa for two raters, binary."""
    if not pairs:
        return None
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    p1 = sum(a for a, _ in pairs) / n
    p2 = sum(b for _, b in pairs) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    return None if pe >= 1 else (po - pe) / (1 - pe)


# --------------------------------------------------------------------------------------------------------- analysis
def _const(override, study_val, default, default_src: str) -> dict:
    if override is not None:
        return dict(value=float(override), src="scorer option")
    if isinstance(study_val, dict) and _num(study_val.get("v")):
        return dict(value=float(study_val["v"]), src=str(study_val.get("src", "study.json")))
    if _num(study_val):
        return dict(value=float(study_val), src="study.json")
    return dict(value=float(default), src=default_src)


class _Acc:
    """Everything the rows need, gathered over sessions."""

    def __init__(self):
        self.seeds = []  # per seed: dict (see _session)
        self.sessions = []  # per included session: dict(sid, arm, participant, proc, hours, hours_sim, fa, asks, ...)
        self.excluded = []
        self.notice = []  # (participant, found, source) per seed: Wizard-of-Oz seeds, arm-A E seeds with system ASKs
        self.notice_per_ask = []  # found per matched system ASK on those arm-A E seeds (secondary)
        self.woz_clean = []  # (participant, corrected) per Wizard-of-Oz ASK on a clean step
        self.ab = []  # (participant, arm, preventable, cued, converted) per presented E seed (not top-up)
        self.clean_runs = defaultdict(int)  # (proc, step) -> clean step-runs (arm A)
        self.clean_s = defaultdict(float)
        self.fp_clean = defaultdict(int)  # (proc, step) -> false alarms on clean step-runs
        self.leaks = []
        self.unmarked_tags = []  # a listed numeric tag id in an alert message without a tag marker (reported only)
        self.heed = []  # per matched ALERT on a primary seed, corrections annotated: (glance, corrected_before_commit)
        self.dismissed_true = 0  # matched ALERTs on primary seeds that the wearer dismissed
        self.matched_alerts = 0
        self.agree = dict(dt=[], dd=[], conv=[], referrals=[])
        self.warnings = []


def _session(s: Session, acc: _Acc, lead: float, lower: bool):
    side, arm, part = s.side, s.arm, s.participant
    modes = {e.id: e for e in s.proc.errors}
    steps = s.steps()
    ann = _ann(s)
    alerts = s.alerts
    tmap = {tr["error"]: tr for tr in s.truth}
    # corrections were annotated in this session (else no heed rate: a missing corrected_t is not 'not corrected')
    corr = _truthy(side.get("corrections_annotated")) or any("corrected_t" in a for a in ann.values())
    hits = leak_hits(s)
    acc.unmarked_tags += [h for h in hits if h["kind"] == "tag_id_unmarked"]
    hits = [h for h in hits if h["kind"] != "tag_id_unmarked"]
    acc.leaks += hits
    leaked_seeds = {h["seed"] for h in hits if h["kind"] == "card_text"}
    leaked_steps = {h["step"] for h in hits if h["kind"] == "tag_id" and h["step"]}

    used = set()
    tinfo = {}
    for tr in s.truth:
        t_err = error_time(tr, steps, s.proc)
        idx, early = match(tr, alerts, t_err)
        used.update(idx)
        tinfo[tr["error"]] = (t_err, idx, early)
    seeds = _seeds(s)  # validate() refused a truth line without a seed record (5.3 item 6)
    # (b) labels are already matched through their truth line; (d) labels were checked against an averted seed's
    # step, type and window by validate() (5.4 (d): matched to that seed, never a false alarm)
    used.update(i for i, a in ann.items() if a.get("fa_class") == "d" and alerts[i].level == "ALERT")
    injected = {modes[sd["error"]].step for sd in seeds} | {tr["step"] for tr in s.truth}

    for sd in seeds:
        e = modes[sd["error"]]
        deliv = sd.get("delivery")
        rec = dict(session=s.sid, participant=part, arm=arm, key=(s.proc.id, e.id), sev=e.severity, type=e.type,
                   step=e.step, delivery=deliv, seed_id=sd.get("seed_id", e.id), excluded=None, var=None, r8=None,
                   u=0, latency=None, averted=bool(sd.get("averted_after_alert")), converted=_converted(sd),
                   top_up=bool(sd.get("top_up")))
        if sd.get("staged_ok") is False:
            rec["excluded"] = "not staged as planned (protocol 7.5 item 8)"
        elif deliv == "S" and sd.get("card_exposed"):
            rec["excluded"] = "S card reached the head camera (protocol 2.3)"
        elif rec["seed_id"] in leaked_seeds:
            rec["excluded"] = "card text found in the session logs (protocol 2.3): present again"
        elif e.step in leaked_steps:
            rec["excluded"] = "a truth tag id appears in the session logs on this step (protocol 4)"
        elif deliv == "S" and not rec["converted"]:
            rec["excluded"] = "S card not carried out"
        prevent = e.type in PREVENTABLE
        rec["u"] = int(prevent and cued(alerts, e.step, steps, lead, lower))
        if deliv == "E" and arm in ("A", "B") and rec["excluded"] is None and not rec["top_up"]:
            acc.ab.append((part, arm, prevent, bool(rec["u"]), rec["converted"] or rec["averted"]))
        if arm == "WOZ":
            if sd.get("woz_ask_t") is not None and sd.get("noticed") in (True, False) and rec["excluded"] is None:
                acc.notice.append((part, bool(sd["noticed"]), "woz"))
            acc.seeds.append(rec)
            continue
        if rec["averted"]:
            ai = averted_alert(sd, e, alerts, steps)
            used.add(ai)
            reach_first = sd.get("reach_t") is not None and float(sd["reach_t"]) < alerts[ai].t
            prim = CAUGHT_BEFORE if reach_first else None
            rec["var"] = {v: prim for v in VARIANTS}
            rec["var"].update(averted_all_caught=CAUGHT_BEFORE, averted_none_counted=None,
                              averted_none_as_missed=MISSED)
            rec["r8"] = "protected"
        elif rec["converted"] and e.id in tmap:
            tr = tmap[e.id]
            t_err, idx, early = tinfo[e.id]
            dl = float(tr["deadline"])
            sc = sd.get("self_corrected_t")
            sc = float(sc) if sc is not None else None
            prim, first = outcome(idx, alerts, ann, deliv, dl, before_t=sc)
            rec["var"] = {v: prim for v in VARIANTS}
            if sc is not None:
                hb = sc <= dl or prim[1]
                rec["var"].update(selfcorr_censored=None, selfcorr_caught=(True, hb, False, prim[3] and not hb))
            if sd.get("onset_action_t") is not None:
                idx2, _ = match(tr, alerts, float(sd["onset_action_t"]))
                rec["var"]["onset_action_t"] = outcome(idx2, alerts, ann, deliv, dl, before_t=sc)[0]
            rec["r8"] = prim
            rec["latency"] = None if first is None else first - t_err
            if arm == "A" and rec["excluded"] is None:
                # protocol 7.3 p_notice: the share of blind converted seeds found after an ASK, one trial per seed
                fl = [ann.get(i, {}).get("found") for i in idx
                      if alerts[i].level == "ASK" and (sc is None or alerts[i].t < sc)]
                if deliv == "E" and fl and all(f in (True, False) for f in fl):
                    acc.notice.append((part, any(fl), "system"))
                    acc.notice_per_ask += [bool(f) for f in fl]
                for i in idx:
                    a = alerts[i]
                    if a.level == "ALERT" and deliv in ("E", "S"):
                        acc.matched_alerts += 1
                        acc.dismissed_true += bool(ann.get(i, {}).get("dismissed"))
                        if corr:
                            ct = ann.get(i, {}).get("corrected_t")
                            acc.heed.append((modality(a, s.proc.max_severity(a.step), SPEAK_MIN_SEVERITY) == "glance",
                                             ct is not None and float(ct) <= dl))
        if tr_ := tmap.get(e.id):  # annotator agreement covers every truth line with two annotations (5.3 item 7)
            _agreement(acc, s, sd, tr_, tinfo[e.id][1] + tinfo[e.id][2])
        acc.seeds.append(rec)

    for w in side.get("woz_clean_asks") or []:
        if w.get("corrected") in (True, False):
            acc.woz_clean.append((part, bool(w["corrected"])))
    if arm != "A":
        return
    fa = [i for i, a in enumerate(alerts) if a.level == "ALERT" and i not in used]
    asks = [i for i, a in enumerate(alerts) if a.level == "ASK"]
    cls = defaultdict(int)
    for i in fa:
        cls[ann.get(i, {}).get("fa_class") or "unadjudicated"] += 1
    adj = defaultdict(int)  # (b) and (d) labels on ALERTs that are matched, so not false alarms
    for i, a in ann.items():
        if a.get("fa_class") in ("b", "d") and alerts[i].level == "ALERT" and i in used:
            adj[a["fa_class"]] += 1
    for sid_, (s0, s1) in steps.items():
        if sid_ not in injected:
            acc.clean_runs[(s.proc.id, sid_)] += 1
            acc.clean_s[(s.proc.id, sid_)] += s1 - s0
    for i in fa:
        if alerts[i].step not in injected:
            acc.fp_clean[(s.proc.id, alerts[i].step)] += 1
    ws = side.get("work_s_sim")
    acc.sessions.append(dict(sid=s.sid, participant=part, proc=s.proc.id, hours=s.work_s() / 3600,
                             hours_sim=float(ws) / 3600 if _num(ws) else None, fa=len(fa), asks=len(asks),
                             asks_matched=sum(i in used for i in asks), fa_classes=dict(cls),
                             adjudicated_matched=dict(adj),
                             fa_dismissed=sum(bool(ann.get(i, {}).get("dismissed")) for i in fa),
                             has_steps=bool(steps),
                             presented=sum(1 for sd in _seeds(s) if sd.get("delivery") in ("E", "S")
                                           and sd.get("staged_ok") is not False)))


def _agreement(acc: _Acc, s: Session, sd: dict, tr: dict, idx: list[int]):
    """Protocol 5.3 item 7: the first two annotators' t, deadline and conversion; referrals to a third."""
    an = sd.get("annotations") or {}
    if len(an) < 2:
        return
    a1, a2 = (an[k] for k in sorted(an)[:2])
    why = []
    for key, bucket in (("t", "dt"), ("deadline", "dd")):
        if _num(a1.get(key)) and _num(a2.get(key)):
            d = abs(a1[key] - a2[key])
            acc.agree[bucket].append(d)
            if d > AGREE_MAX_S:
                why.append(f"{key} differs by {d:.2f} s")
    if a1.get("converted") in (True, False) and a2.get("converted") in (True, False):
        acc.agree["conv"].append((a1["converted"], a2["converted"]))
        if a1["converted"] != a2["converted"]:
            why.append("conversion disagreement")
    marks = [a[k] for a in (a1, a2) for k in ("t", "deadline") if _num(a.get(k))]
    if any(abs(s.alerts[i].t - m) <= AGREE_MAX_S for i in idx for m in marks):
        why.append("a compatible alert within 2 s of an annotated t or deadline")
    if why:
        acc.agree["referrals"].append(dict(session=s.sid, seed=sd.get("seed_id", sd["error"]), why=why))


# ------------------------------------------------------------------------------------------------------- estimators
def _items(acc: _Acc, row: str, variant: str, arm: str = "A", deliveries=("E", "S")) -> list[tuple]:
    """(mode key, participant, a, b, c, d) per seed; its value is a + b p + P (c - d p) with p = p_notice and
    P = p_prev (R-AI-8 only): recall c_i, before_i or protected_i of protocol 7.1."""
    out = []
    for r in acc.seeds:
        if r["arm"] != arm or r["delivery"] not in deliveries or r["excluded"] or r["var"] is None:
            continue
        o = r["var"][variant]
        if row == "R-AI-8":
            if r["r8"] == "protected":  # 5.4 (d): every averted_after_alert seed counts as protected
                if variant == "averted_none_as_missed":  # not caught: only a pre-cue can have protected it
                    out.append((r["key"], r["participant"], 0.0, 0.0, float(r["u"]), 0.0))
                elif variant != "averted_none_counted":
                    out.append((r["key"], r["participant"], 1.0, 0.0, 0.0, 0.0))
            elif o is not None:
                hb, sb, u = float(o[1]), float(o[3]), r["u"]
                out.append((r["key"], r["participant"], hb, sb, u * (1 - hb), u * sb))
        elif o is not None:
            h, s = (o[0], o[2]) if row == "R-AI-4" else (o[1], o[3])
            out.append((r["key"], r["participant"], float(h), float(s), 0.0, 0.0))
    return out


def _point(items, sev, p, P):
    """Severity-weighted mean over the seeded modes of the per-mode mean (run.py's estimator), per-mode stats and the
    per-seed values."""
    vals = defaultdict(list)
    for k, q, a, b, c, d in items:
        vals[k].append(a + b * p + P * (c - d * p))
    per = {k: (len(v), sum(v) / len(v)) for k, v in vals.items()}
    w = sum(sev[k] for k in per)
    est = sum(sev[k] * m for k, (_, m) in per.items()) / w if w else None
    return est, per


class _Boot:
    """Participant-cluster percentile bootstrap (protocol 7.1), with p_notice and p_prev resampled from their own
    data when estimated from the pilot."""

    def __init__(self, acc: _Acc, p_spec, P_spec, B: int, seed: int):
        parts = sorted({r["participant"] for r in acc.seeds} | {q for q, *_ in acc.notice} | {q for q, *_ in acc.ab})
        self.pi = {q: i for i, q in enumerate(parts)}
        self.J, self.B, self.seed = len(parts), B, seed
        J = self.J
        self.p_point, self.p_est = p_spec
        self.P_point, self.P_est = P_spec
        self.F, self.Tn = np.zeros(J), np.zeros(J)
        for q, found, _ in acc.notice:
            self.Tn[self.pi[q]] += 1
            self.F[self.pi[q]] += found
        self.ab = np.zeros((4, J))  # presented A, converted A, presented B, converted B (cued, preventable)
        for q, arm, prevent, cu, conv in acc.ab:
            if prevent and cu:
                o = 0 if arm == "A" else 2
                self.ab[o, self.pi[q]] += 1
                self.ab[o + 1, self.pi[q]] += conv

    def run(self, items, sev) -> np.ndarray | None:
        if not items or self.J < 2 or self.B <= 0:
            return None
        keys = sorted({it[0] for it in items})
        mi = {k: i for i, k in enumerate(keys)}
        M = len(keys)
        cells = np.zeros((5, self.J, M))
        for k, q, a, b, c, d in items:
            j, m = self.pi[q], mi[k]
            cells[:, j, m] += (1.0, a, b, c, d)
        sw = np.array([sev[k] for k in keys], float)
        rng = np.random.default_rng(self.seed)
        out = []
        for c0 in range(0, self.B, 1000):
            nb = min(1000, self.B - c0)
            idx = rng.integers(0, self.J, size=(nb, self.J))
            W = np.zeros((nb, self.J))
            np.add.at(W, (np.arange(nb)[:, None], idx), 1.0)
            n, a, b, c, d = (W @ cells[i] for i in range(5))
            p = np.full(nb, self.p_point)
            if self.p_est:
                tn, f = W @ self.Tn, W @ self.F
                p = np.where(tn > 0, f / np.where(tn > 0, tn, 1), self.p_point)
            P = np.full(nb, self.P_point)
            if self.P_est:
                pa, ca, pb, cb = (W @ self.ab[i] for i in range(4))
                ok = (pa > 0) & (pb > 0) & (cb > 0)
                conv_a = ca / np.where(pa > 0, pa, 1)
                conv_b = cb / np.where(pb > 0, pb, 1)
                ratio = np.where(ok, conv_a / np.where(ok, conv_b, 1), 1.0)
                P = np.clip(np.where(ok, 1 - ratio, self.P_point), 0.0, 1.0)
            val = a + b * p[:, None] + P[:, None] * (c - d * p[:, None])
            has = n > 0
            mean = np.where(has, val / np.where(has, n, 1), 0.0)
            den = (has * sw).sum(1)
            out.append(np.where(den > 0, (mean * sw).sum(1) / np.where(den > 0, den, 1), np.nan))
        r = np.concatenate(out)
        return r[np.isfinite(r)]  # a resample that drew no participant with seeds has no estimate


def _prop_row(acc: _Acc, row: str, sev: dict, p: float, P: float, alpha: float, boot: _Boot | None,
              target, sim_modes, all_modes) -> dict:
    items = _items(acc, row, "primary")
    est, per = _point(items, sev, p, P)
    n = len(items)
    out = dict(estimand=f"severity-weighted mean over the seeded modes of the per-mode mean (run.py; protocol 7.1)",
               estimate=est, n=n, modes_seeded=len(per), target=target)
    if n:
        groups = defaultdict(list)
        for k, q, a, b, c, d in items:
            groups[q].append(a + b * p + P * (c - d * p))
        rho = icc_anova(list(groups.values()))
        rho_used = rho if rho is not None else RHO_PLAN
        sizes = np.array([len(g) for g in groups.values()], float)
        mbar = n / len(groups)
        cv2 = float(sizes.var() / sizes.mean() ** 2) if len(sizes) else 0.0
        de_c = 1 + (mbar - 1) * max(rho_used, 0.0)
        de_c_cv = 1 + ((cv2 + 1) * mbar - 1) * max(rho_used, 0.0)
        de_w = kish_de({k: v[0] for k, v in per.items()}, sev)
        de = de_c * de_w
        n_eff = n / de
        bound = cp_lower(est * n_eff, n_eff, alpha)
        out.update(participants=len(groups), mean_cluster_size=mbar, rho=rho,
                   rho_used=rho_used, rho_src=("one-way ANOVA over participants" if rho is not None else
                                               "data/pilot-protocol.yaml#pilot-design-effect-plan.rho_plan "
                                               "(fewer than 2 participants)"),
                   DE_cluster=de_c, DE_w=de_w, DE=de, n_eff=n_eff, x_eff=est * n_eff,
                   bound=dict(kind=f"one-sided {1 - alpha:.0%} Clopper-Pearson lower on x/DE, n/DE "
                                   "(x = n x estimate; protocol 7.1)", value=bound),
                   sensitivity_de_cv=dict(note="DE_cluster with the cluster-size CV (Rutterford et al. 2015 eq 17, "
                                               "doi 10.1093/ije/dyv113); the protocol's DE uses the mean size",
                                          DE_cluster=de_c_cv,
                                          bound=cp_lower(est * n / (de_c_cv * de_w), n / (de_c_cv * de_w), alpha)))
        out["bound_meets_target"] = None if bound is None or target is None else bound >= target
        # the claim rests on rho-hat (protocol 7.1); with one seed per participant DE_cluster is 1 whatever rho is
        out["rho_estimated"] = rho is not None or mbar <= 1
        if not out["rho_estimated"]:
            out["claim_note_rho"] = ("rho not estimable (fewer than 2 participants): the bound uses the ASSUMED planning "
                                     "rho and makes no claim")
    fld = PROP_ROWS[row]
    cov = _coverage_prop({k: m for k, (_, m) in per.items()}, sim_modes, all_modes, fld)
    out["coverage"] = cov
    out["credit"] = cov["credit"]
    out["measured_share"] = cov["measured_severity_share"]
    out["claim_met"] = bool(out.get("bound_meets_target")) and cov["complete"] and bool(out.get("rho_estimated"))
    if row == "R-AI-8":
        out["claim_note"] = ("the claim uses the participant-cluster bootstrap lower bound (protocol 7.1); "
                             "fallback: R-AI-5's Clopper-Pearson bound >= target, since protected >= before")
    if boot is not None and items:
        bs = boot.run(items, sev)
        if bs is not None and len(bs):
            out["bootstrap"] = dict(resamples=int(len(bs)), resamples_drawn=boot.B, seed=boot.seed,
                                    lower_one_sided=float(np.quantile(bs, alpha)),
                                    two_sided=[float(np.quantile(bs, alpha / 2)), float(np.quantile(bs, 1 - alpha / 2))],
                                    p_notice_resampled=boot.p_est, p_prev_resampled=boot.P_est and row == "R-AI-8")
            if row == "R-AI-8":
                lb = out["bootstrap"]["lower_one_sided"]
                out["bound"] = dict(kind=f"one-sided {1 - alpha:.0%} participant-cluster percentile bootstrap lower "
                                         "(protocol 7.1 R-AI-8)", value=lb)
                out["bound_meets_target"] = None if target is None else lb >= target
                out["claim_met"] = bool(out["bound_meets_target"]) and cov["complete"]  # the bootstrap needs no rho
    modes_out = []
    for k, (nm, m) in sorted(per.items()):
        x = sum(a + b * p + P * (c - d * p) for kk, q, a, b, c, d in items if kk == k)
        modes_out.append(dict(proc=k[0], error=k[1], severity=sev[k], n=nm, rate=m, wilson95=wilson(x, nm)))
    out["per_mode"] = modes_out
    bt = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    for r in modes_out:
        t = all_modes[(r["proc"], r["error"])][1]
        bt[t][0] += r["severity"]
        bt[t][1] += r["severity"] * r["rate"]
        bt[t][2] += r["n"] * r["rate"]
        bt[t][3] += r["n"]
    out["by_type"] = {t: dict(rate=v[1] / v[0], n=int(v[3]), wilson95_pooled=wilson(v[2], v[3]))
                      for t, v in sorted(bt.items())}
    out["sensitivities"] = {}
    for v in VARIANTS[1:]:
        it = _items(acc, row, v)
        out["sensitivities"][v] = dict(estimate=_point(it, sev, p, P)[0], n=len(it))
    return out


def _coverage_prop(measured: dict, sim_modes: dict | None, all_modes: dict, fld: str) -> dict:
    """Protocol 7.2: sum over the 48 modes of sev x (measured rate if seeded, else the simulated per-mode rate) / sum
    sev. A mode neither seeded nor in the simulator file leaves the row uncredited."""
    tot = sum(sev for sev, _ in all_modes.values())
    credit, share, filled, missing = 0.0, 0.0, [], []
    for key, (sev, _) in sorted(all_modes.items()):
        if key in measured:
            credit += sev * measured[key]
            share += sev
        elif sim_modes and key in sim_modes and _num(sim_modes[key].get(fld)):
            credit += sev * sim_modes[key][fld]
            filled.append("/".join(key))
        else:
            missing.append("/".join(key))
    return dict(rule="never credited on a subset (protocol 7.2): unseeded modes are filled from the simulator",
                credit=None if missing else credit / tot, measured_severity_share=share / tot,
                complete=not filled and not missing, modes_total=len(all_modes), modes_measured=len(measured),
                filled_from_sim=filled, missing=missing)


def _coverage_rate(measured: dict, sim_procs: dict | None, procs: list[str]) -> dict:
    """Protocol 7.2: sum over procedures of the simulated hours share x (measured rate if the procedure ran, else the
    simulated per-procedure rate)."""
    if not sim_procs or any(p not in sim_procs for p in procs):
        return dict(credit=None, measured_hours_share=None, complete=False,
                    missing=[p for p in procs if not sim_procs or p not in sim_procs],
                    note="no simulator hours shares to weight with (protocol 7.2)")
    H = sum(sim_procs[p]["hours"] for p in procs)
    credit = sum(sim_procs[p]["hours"] / H * (measured[p] if p in measured else sim_procs[p]["rate"]) for p in procs)
    share = sum(sim_procs[p]["hours"] / H for p in procs if p in measured)
    return dict(rule="never credited on a subset (protocol 7.2): procedures not run are filled from the simulator, "
                     "every procedure weighted by its simulated hours share",
                credit=credit, measured_hours_share=share, complete=all(p in measured for p in procs),
                hours_share={p: sim_procs[p]["hours"] / H for p in procs},
                filled_from_sim=[p for p in procs if p not in measured], missing=[])


def _rate_row(acc: _Acc, row: str, sim_procs, procs, target, alpha, B, seed) -> dict:
    key = "fa" if row == "R-AI-6" else "asks"
    ss = acc.sessions
    K = [x[key] for x in ss]
    T = [x["hours"] for x in ss]
    k, h = float(sum(K)), float(sum(T))
    out = dict(estimand=("unmatched ALERTs after adjudication per arm-A work hour" if key == "fa" else
                         "system ASKs per arm-A work hour") + " (protocol 7.1)",
               estimate=k / h if h else None, events=int(k), hours=h, sessions=len(ss), target=target)
    if not h:
        out.update(coverage=_coverage_rate({}, sim_procs, procs), credit=None, claim_met=False)
        return out
    gw = garwood_upper(k, h, alpha)
    nb = nb_overdispersion(K, T, alpha)
    bu = session_boot_upper(K, T, alpha, B, seed)
    claim = gw
    if nb.get("overdispersed") and bu is not None and gw is not None:
        claim = max(gw, bu)
    out.update(bound=dict(kind=f"one-sided {1 - alpha:.0%} Garwood upper (protocol 6.1)", value=gw),
               garwood95_two_sided=garwood_interval(k, h, 1 - alpha), overdispersion=nb,
               session_bootstrap_upper=bu,
               claim_bound=dict(value=claim, kind=("max(Garwood, session-cluster bootstrap upper): overdispersed"
                                                   if claim != gw else "Garwood")))
    out["bound_meets_target"] = None if claim is None or target is None else claim <= target
    per = defaultdict(lambda: [0.0, 0.0])
    for x in ss:
        per[x["proc"]][0] += x[key]
        per[x["proc"]][1] += x["hours"]
    out["per_procedure"] = {p: dict(events=int(v[0]), hours=v[1], rate=v[0] / v[1] if v[1] else None,
                                    garwood95_two_sided=garwood_interval(v[0], v[1], 1 - alpha))
                            for p, v in sorted(per.items())}
    cov = _coverage_rate({p: v[0] / v[1] for p, v in per.items() if v[1]}, sim_procs, procs)
    out.update(coverage=cov, credit=cov["credit"], measured_share=cov["measured_hours_share"],
               claim_met=bool(out["bound_meets_target"]) and cov["complete"])
    if all(x["hours_sim"] is not None for x in ss):
        hs = sum(x["hours_sim"] for x in ss)
        out["at_simulator_durations"] = dict(hours=hs, estimate=k / hs if hs else None,
                                             note="shortened or role-played steps at simulator durations (7.1)")
    if key == "fa":
        cls = defaultdict(int)
        for x in ss:
            for c, n in x["fa_classes"].items():
                cls[c] += n
        out["fa_classes"] = dict(cls)
        adj = defaultdict(int)
        for x in ss:
            for c, n in x["adjudicated_matched"].items():
                adj[c] += n
        out["adjudicated_matched"] = dict(adj)
        out["unmodelled_deviation_per_hour"] = cls.get("c", 0) / h
        out["dismissed_false_alarms"] = sum(x["fa_dismissed"] for x in ss)
        if not all(x["has_steps"] for x in ss):
            out["clean_steps"] = dict(estimate=None, note="some arm-A sessions lack step boundaries")
        else:
            fp = sum(n / acc.clean_runs[kk] for kk, n in acc.fp_clean.items() if acc.clean_runs[kk])
            hc = sum(acc.clean_s[kk] / n for kk, n in acc.clean_runs.items() if n) / 3600
            kc = sum(acc.fp_clean.values())
            tc = sum(acc.clean_s.values()) / 3600
            out["clean_steps"] = dict(
                estimate=fp / hc if hc else None,
                estimator="run.py fa_per_hour_clean_steps: sum over (procedure, step) of false alarms per clean "
                          "step-run / sum of clean seconds per clean step-run (clean: no seed or truth line on the step)",
                pooled=dict(events=kc, hours=tc, estimate=kc / tc if tc else None,
                            garwood_upper=garwood_upper(kc, tc, alpha)))
    else:
        m = sum(x["asks_matched"] for x in ss)
        out["ask_precision"] = dict(matched=m, asks=int(k), precision=m / k if k else None, wilson95=wilson(m, k),
                                    estimator="matched ASKs / all ASKs (run.py precision_sim)")
    return out


# ------------------------------------------------------------------------------------------------------- the summary
def load_sim(path) -> tuple[dict | None, dict | None, dict]:
    """Per-mode and per-procedure simulated values from eval/sim_<tier>.json (read-only), for the 7.2 coverage fill."""
    p = Path(path)
    if not p.is_file():
        return None, None, dict(path=str(path), found=False)
    d, _ = read_marked_json(p)
    modes, procs = {}, {}
    for pid, pp in (d.get("per_procedure") or {}).items():
        procs[pid] = dict(hours=pp.get("hours"), fa_per_hour=pp.get("fa_per_hour"),
                          asks_per_hour=pp.get("asks_per_hour"))
        for m in pp.get("modes") or []:
            modes[(m["proc"], m["error"])] = m
    return modes, procs, dict(path=str(path), found=True, tier=d.get("tier"), seed=d.get("seed"),
                              runs=(d.get("summary") or {}).get("runs"), step_tag=d.get("step_tag"))


def _targets(tier: str) -> dict:
    reqs = {r["id"]: r for r in load_requirements()["requirements"]}
    return {rid: (reqs[rid]["target"] or {}).get(tier) for rid in (*PROP_ROWS, *RATE_ROWS) if rid in reqs}


def score(sessions_dir, opts: Options | None = None) -> dict:
    """Score every session in sessions_dir. Returns the summary dict (write_summary writes it)."""
    opts = opts or Options()
    sessions, study, study_dry = load_sessions(sessions_dir)
    problems = [f"{s.sid}: {m}" for s in sessions if not session_exclusion(s) for m in validate(s)]
    if problems:
        raise ScoreError("\n".join(problems))
    sim = [s.simulated for s in sessions]
    if any(sim) and not all(sim):
        raise ScoreError("simulated and real sessions in one directory: score them separately")
    # a LoFi pilot never credits the HiFi rows (protocol 7.2: camera-dependent quantities do not transfer)
    other = sorted(s.sid for s in sessions if str(s.header.get("design") or "").lower() != opts.tier)
    if other:
        raise ScoreError(f"sessions not recorded on design {opts.tier!r} (header design): {other[:5]}"
                         + (f" and {len(other) - 5} more" if len(other) > 5 else ""))
    dry = any(sim) or study_dry
    lead = _const(opts.cue_lead_frac, study.get("cue_lead_frac"), CUE_LEAD_FRAC, "assistant/sim/model.yaml cue_lead_frac")
    lower = opts.cue_lower_bound if opts.cue_lower_bound is not None else bool(study.get("cue_lower_bound", True))
    acc = _Acc()
    for s in sessions:
        why = session_exclusion(s)
        if why:
            acc.excluded.append(dict(session=s.sid, why=why))
            continue
        _session(s, acc, lead["value"], lower)

    # p_notice (protocol 5.4, 7.3): the Wizard-of-Oz block plus system ASKs on arm-A E seeds
    nf, nt = sum(f for _, f, _ in acc.notice), len(acc.notice)
    if opts.p_notice is not None:
        p_notice = dict(value=float(opts.p_notice), src="scorer option", estimated=False)
    elif nt:
        pa = acc.notice_per_ask
        p_notice = dict(value=nf / nt, src="pilot: Wizard-of-Oz seeds and system ASKs on arm-A E seeds", estimated=True,
                        unit="seed (protocol 7.3: share of blind converted seeds found after an ASK)",
                        found=int(nf), trials=nt, wilson95=wilson(nf, nt),
                        by_source={k: sum(1 for *_, s in acc.notice if s == k) for k in ("woz", "system")},
                        per_ask=dict(found=sum(pa), trials=len(pa), value=sum(pa) / len(pa) if pa else None,
                                     note="system ASKs on arm-A E seeds, one trial per ASK (secondary)"))
    else:
        p_notice = {**_const(None, study.get("p_notice"), P_NOTICE, "assistant/sim/model.yaml p_notice"),
                    "estimated": False}
    # p_prev (protocol 6.6): 1 - conv_A,cued / conv_B,cued on presented E seeds of preventable types
    ab = defaultdict(lambda: [0, 0])
    for _, arm, prevent, cu, conv in acc.ab:
        if prevent and cu:
            ab[arm][0] += 1
            ab[arm][1] += conv
    marg = defaultdict(lambda: [0, 0])
    for _, arm, _, _, conv in acc.ab:
        marg[arm][0] += 1
        marg[arm][1] += conv
    ab_block = dict(cued_preventable={a: dict(presented=v[0], converted=v[1]) for a, v in sorted(ab.items())},
                    all_embedded={a: dict(presented=v[0], converted=v[1]) for a, v in sorted(marg.items())})
    if all(marg[a][0] and marg[a][1] for a in "AB"):
        ab_block["marginal_ratio"] = 1 - (marg["A"][1] / marg["A"][0]) / (marg["B"][1] / marg["B"][0])
    p_prev_est = None
    if ab["A"][0] and ab["B"][0] and ab["B"][1]:
        rr = (ab["A"][1] / ab["A"][0]) / (ab["B"][1] / ab["B"][0])
        p_prev_est = 1 - rr
        if ab["A"][1]:
            se = math.sqrt(1 / ab["A"][1] - 1 / ab["A"][0] + 1 / ab["B"][1] - 1 / ab["B"][0])
            ab_block["log_rr_ci95"] = [1 - rr * math.exp(1.96 * se), 1 - rr * math.exp(-1.96 * se)]
    if opts.p_prev is not None:
        p_prev = dict(value=float(opts.p_prev), src="scorer option", estimated=False)
    elif p_prev_est is not None:
        p_prev = dict(value=p_prev_est, src="pilot: cued A/B (protocol 6.6)", estimated=True)
    else:
        p_prev = {**_const(None, study.get("p_prev"), CUE_PREVENTION, "assistant/sim/model.yaml cue_prevention"),
                  "estimated": False}
    p_prev["applied"] = min(max(p_prev["value"], 0.0), 1.0)
    p_prev["ab"] = ab_block

    procs = load_all()
    all_modes = {(p.id, e.id): (e.severity, e.type) for p in procs for e in p.errors}
    sev = {k: v[0] for k, v in all_modes.items()}
    sim_path = Path(opts.sim) if opts.sim else ROOT / "eval" / f"sim_{opts.tier}.json"
    sim_modes, sim_procs_raw, sim_meta = load_sim(sim_path)
    if sim_meta.get("found") and sim_meta.get("tier") not in (None, opts.tier):
        raise ScoreError(f"{sim_path}: simulator file is tier {sim_meta['tier']!r}, not {opts.tier!r}")
    targets = _targets(opts.tier)
    arm_a_hours = sum(x["hours"] for x in acc.sessions)
    presented = sum(x["presented"] for x in acc.sessions)
    conv = {a: (v[1] / v[0] if v[0] else None) for a, v in marg.items()}

    out = dict(scorer="assistant.pilot.score", scorer_version=SCORER_VERSION,
               protocol="research/pilot-protocol.md 5.2-5.5, 6.1, 7.1-7.2", tier=opts.tier, dryrun=dry,
               scored_on=opts.today or dt.date.today().isoformat(),
               inputs=dict(sessions_dir=str(sessions_dir), sessions=len(sessions),
                           by_arm={a: sum(s.arm == a for s in sessions) for a in ARMS},
                           simulated=bool(any(sim)), excluded_sessions=acc.excluded, sim_fill=sim_meta,
                           study={k: v for k, v in study.items() if k != "DRYRUN"}),
               constants=dict(p_notice=p_notice, p_prev=p_prev, cue_lead_frac=lead, cue_lower_bound=lower,
                              alpha_one_sided=opts.alpha, bootstrap=dict(resamples=opts.boot, seed=opts.boot_seed),
                              matching="assistant/sim/run.py COMPAT and score_run rules (protocol 5.4)"))
    rho4 = None
    if not opts.phase0:
        boot = _Boot(acc, (p_notice["value"], p_notice["estimated"]), (p_prev["applied"], p_prev["estimated"]),
                     opts.boot, opts.boot_seed)
        rows = {}
        for row in PROP_ROWS:
            rows[row] = _prop_row(acc, row, sev, p_notice["value"], p_prev["applied"] if row == "R-AI-8" else 0.0,
                                  opts.alpha, boot, targets.get(row), sim_modes, all_modes)
        r8, r5 = rows["R-AI-8"], rows["R-AI-5"]
        if "bootstrap" not in r8 and r8.get("n"):
            # protocol 7.1's conservative fallback when the participant bootstrap cannot run (fewer than 2
            # participants, or --boot 0): R-AI-5's CP bound against R-AI-8's target, since protected >= before
            r8["cp_bound_on_protected"] = r8.get("bound")
            r8["bound"] = dict(kind="fallback: R-AI-5 one-sided Clopper-Pearson lower bound (protocol 7.1; protected "
                                    ">= before)", value=(r5.get("bound") or {}).get("value"))
            v = r8["bound"]["value"]
            r8["bound_meets_target"] = None if v is None or r8["target"] is None else v >= r8["target"]
            r8["claim_met"] = (bool(r8["bound_meets_target"]) and r8["coverage"]["complete"]
                               and bool(r5.get("rho_estimated")))
        rho4 = rows["R-AI-4"].get("rho")
        sim_procs = {"R-AI-6": None, "R-AI-7": None}
        if sim_procs_raw:
            for row, fld in RATE_ROWS.items():
                sim_procs[row] = {p: dict(hours=v["hours"], rate=v[fld]) for p, v in sim_procs_raw.items()
                                  if _num(v.get("hours")) and _num(v.get(fld))}
        for row in RATE_ROWS:
            rows[row] = _rate_row(acc, row, sim_procs[row], [p.id for p in procs], targets.get(row), opts.alpha,
                                  opts.boot, opts.boot_seed)
        out["rows"] = {r: rows[r] for r in ("R-AI-4", "R-AI-5", "R-AI-6", "R-AI-7", "R-AI-8")}
        out["grade_rule"] = ("protocol 7.2 proposal (analyst decision, B-46): credit = rows[*].credit; grade = 1.0 x "
                             "measured_share + the simulated grade x (1 - measured_share)")
        sec = {}
        for name, arm, dl in (("natural_errors_arm_a", "A", ("natural",)), ("arm_b_shadow", "B", ("E", "S")),
                              ("natural_errors_arm_b", "B", ("natural",))):
            r4, _ = _point(_items(acc, "R-AI-4", "primary", arm, dl), sev, p_notice["value"], 0.0)
            r5, _ = _point(_items(acc, "R-AI-5", "primary", arm, dl), sev, p_notice["value"], 0.0)
            sec[name] = dict(recall=r4, before_commit=r5, n=len(_items(acc, "R-AI-4", "primary", arm, dl)))
        out["secondary"] = sec
    heed = acc.heed
    glance = [h for h in heed if h[0]]
    out["human_response"] = dict(
        matched_alerts=acc.matched_alerts, dismissed_true_alerts=acc.dismissed_true,
        heed_annotated_alerts=len(heed), alert_heed_rate=sum(h[1] for h in heed) / len(heed) if heed else None,
        glance_alert_heed_rate=sum(h[1] for h in glance) / len(glance) if glance else None,
        glance_matched_alerts=len(glance),
        note="heeded: corrected_t in the sidecar at or before the deadline (protocol 5.4 'Dismissals', B-28); "
             "only sessions whose sidecar annotates corrections (corrections_annotated, or any corrected_t)",
        woz_clean_step_correction_rate=(sum(c for _, c in acc.woz_clean) / len(acc.woz_clean)
                                        if acc.woz_clean else None), woz_clean_asks=len(acc.woz_clean))
    fa_kappa = nb_overdispersion([x["fa"] for x in acc.sessions], [x["hours"] for x in acc.sessions],
                                 opts.alpha)["kappa"] if acc.sessions else None
    rho_r = rho4 if not opts.phase0 else _phase0_rho(acc, sev, p_notice["value"])
    out["nuisance"] = dict(conversion_arm_b=conv.get("B"), conversion_arm_a=conv.get("A"),
                           seeds_per_hour_arm_a=presented / arm_a_hours if arm_a_hours else None,
                           rho_recall=rho_r,
                           rho_max_for_plan=dict(v=RHO_MAX_FOR_PLAN,
                                                 src="data/pilot-protocol.yaml#pilot-design-effect-plan.rho_max_for_plan"),
                           rho_above_plan_max=None if rho_r is None else rho_r > RHO_MAX_FOR_PLAN,
                           rho_rule="protocol 7.4 item 1: if rho-hat > 0.13, add participants at m ~ 5.35",
                           kappa_false_alarms=fa_kappa,
                           card_exposures=sum(1 for s in sessions for sd in _seeds(s) if sd.get("card_exposed")),
                           arm_a_hours=arm_a_hours)
    ag = acc.agree
    out["agreement"] = dict(
        t_abs_diff_s=dict(n=len(ag["dt"]), median=float(np.median(ag["dt"])) if ag["dt"] else None,
                          p95=float(np.percentile(ag["dt"], 95)) if ag["dt"] else None),
        deadline_abs_diff_s=dict(n=len(ag["dd"]), median=float(np.median(ag["dd"])) if ag["dd"] else None,
                                 p95=float(np.percentile(ag["dd"], 95)) if ag["dd"] else None),
        conversion_kappa=_kappa(ag["conv"]), conversion_pairs=len(ag["conv"]), third_annotator=ag["referrals"])
    excl = defaultdict(int)
    for r in acc.seeds:
        if r["excluded"]:
            excl[r["excluded"]] += 1
    out["exclusions"] = dict(sessions=len(acc.excluded), seeds=dict(excl))
    out["leak_check"] = dict(ok=not acc.leaks, hits=acc.leaks,
                             present_again=sorted({h["seed"] for h in acc.leaks if h["kind"] == "card_text"}),
                             searched="alert messages, guard originals and evidence; observation data; VLM log",
                             unmarked_tag_mentions=acc.unmarked_tags,
                             unmarked_note="a listed numeric tag id as a bare number in an alert message; reported "
                                           "for review, no exclusion and no effect on ok")
    out["warnings"] = acc.warnings
    if dry:
        out["dryrun_note"] = ("computed from simulated sessions (assistant.pilot.export): a check of the scorer, never a "
                              "measurement; calc.sources.measurement() grades this file 0")
        for r in (out.get("rows") or {}).values():
            r.update(claim_met=None, claim_note_dryrun="DRYRUN: a scorer check, never a claim")
    return _clean(out)


def _phase0_rho(acc, sev, p):
    groups = defaultdict(list)
    for k, q, a, b, c, d in _items(acc, "R-AI-4", "primary"):
        groups[q].append(a + b * p)
    return icc_anova(list(groups.values()))


def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if not math.isfinite(float(x)) else round(float(x), 6)
    return x


def write_summary(summary: dict, out) -> Path:
    """Write summary.json to `out` only. A dry-run summary begins with the line DRYRUN and is refused under
    measurements/ (CYCLE.md)."""
    out = Path(out)
    text = json.dumps(summary, indent=1) + "\n"
    if summary.get("dryrun"):
        if out.resolve().is_relative_to((ROOT / "measurements").resolve()):
            raise ScoreError(f"{out}: a DRYRUN summary is never written under measurements/")
        text = "DRYRUN\n" + text
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sessions", required=True, help="directory of <session>.jsonl + <session>.sidecar.json")
    ap.add_argument("--tier", choices=["lofi", "hifi"], required=True)
    ap.add_argument("--out", required=True, help="summary.json path (written only here)")
    ap.add_argument("--sim", help="simulator file for the 7.2 coverage fill (default eval/sim_<tier>.json)")
    ap.add_argument("--phase0", action="store_true", help="internal pilot: nuisance parameters only (7.4)")
    ap.add_argument("--p-notice", type=float)
    ap.add_argument("--p-prev", type=float)
    ap.add_argument("--cue-lead-frac", type=float)
    ap.add_argument("--cue-lower-bound", choices=["on", "off"])
    ap.add_argument("--boot", type=int, default=BOOT_RESAMPLES)
    ap.add_argument("--boot-seed", type=int, default=BOOT_SEED)
    a = ap.parse_args(argv)
    opts = Options(tier=a.tier, sim=a.sim, boot=a.boot, boot_seed=a.boot_seed, p_notice=a.p_notice,
                   p_prev=a.p_prev, cue_lead_frac=a.cue_lead_frac, phase0=a.phase0,
                   cue_lower_bound=None if a.cue_lower_bound is None else a.cue_lower_bound == "on")
    try:
        s = score(a.sessions, opts)
        path = write_summary(s, a.out)
    except ScoreError as e:
        sys.exit(f"pilot scorer: {e}")
    print(f"wrote {path}{' (DRYRUN)' if s['dryrun'] else ''}")
    for rid, r in (s.get("rows") or {}).items():
        b = (r.get("claim_bound") or r.get("bound") or {}).get("value")
        print(f"  {rid}: estimate {r.get('estimate')}  credit {r.get('credit')}  bound {b}  "
              f"measured share {r.get('measured_share')}  claim met {r.get('claim_met')}")
    if not s["leak_check"]["ok"]:
        print(f"  LEAK CHECK FAILED: {len(s['leak_check']['hits'])} hits; present again: "
              f"{s['leak_check']['present_again']}")


if __name__ == "__main__":
    main()
