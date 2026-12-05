"""Monte Carlo: run every procedure many times on a design, inject errors, score the engine's alerts.

    python3 -m assistant.sim.run                 # both tiers, writes eval/sim_<tier>.json
    python3 -m assistant.sim.run --tier lofi --runs 400 --seed 7 -v
    python3 -m assistant.sim.run --step-tag oracle   # the pre-cycle-4 oracle step tagging, asked for by name;
                                                     # writes sim_<tier>_oracle.json, never the scored file

Matching: an injected error is caught by the earliest ALERT (or a timing CUE) of a compatible type about the same
step, or by an ASK about that step if the person then notices (P_NOTICE). It is caught before commit if that
happens by the error's deadline. Every ALERT that matches no injected error is a false alarm.
An alert may match an injection only if it fires at or after the error happened (alert.t >= error_time; for an
omission, the start of the omitted step): an ASK or ALERT that fires before the step it is about has started cannot
have seen the error (backlog B-23). error_time is inj.t, except for wrong_order: trace.py sets inj.t to the start of
the step done late (after the swap), but the error happens when the next step is started first, so error_time is
the earlier of the two starts (error_time()). Such an alert matches nothing; an early ALERT counts as a false
alarm. The number refused is reported, unscored, as summary.early_alerts_refused (block early_alerts gives the
detail).
Whether the person notices an ASK is drawn once per check of the injected step, before matching, so the number of
draws does not depend on which alerts fired (common random numbers: with the same seed, a change that only removes or
adds alerts leaves every other draw unchanged).
Recall and caught-before-commit are severity-weighted over error modes so each mode counts equally per run of its
procedure regardless of how often the injector picked it.
Pre-cue window (prevention overlay, R-AI-8): an info CUE about the injected step counts as a pre-cue only if it fires
from the step's start to s.start + cue_lead_frac x the step's duration (s.start <= cue.t <= lead). The lower bound
landed with the P4b 6 switch (cycles/c003/live-step-attribution.md, Issues left 1): in live mode a background read or a
false 'next' can move the position early, and a CUE fired before the step started earned prevention credit that rose
with the noise. No credited oracle CUE precedes its step's start, so oracle R-AI-8 is unchanged.

Step tagging (rule P4b, cycles/c003/rule-review/P4.md; STEP_TAG): "live" is the scored mode from cycle 4. No work
reading carries its true step id: run_once hands untagged reads to assistant/live/attribute.py, the module the glasses
run (assistant/sim/live_run.py run_once_mode; background label reads at model.yaml bg_read_per_min). Residue (B-83;
assistant/sim/untagged.py docstring): a detail read's 'ok' verdict and a well read's 'expected' index are still
computed by perception.py from the true step and passed through, so a detail read the attributor files under another
step carries the true step's verdict (well_alerts is false in both designs). Scored live mode adds no voice false
'next' accepts: live_run.SCORED_FALSE_ACCEPT_PER_HOUR = 0 per hour, ASSUMED
(data/live-attribution.yaml#live-attribution-sweeps.voice_false_accept_per_hour_default; critique #8, B-51); at 10/h
cycle 3 measured LoFi R-AI-4 0.667 -> 0.579 and HiFi 0.759 -> 0.514 (bg 0.5, 300 runs, seed 7;
cycles/c003/live-step-attribution.md, Sweeps). "oracle" gives every reading its true step, as before cycle 4; a
caller that wants it asks for it by name (step_tag="oracle", --step-tag oracle). Only the scored step tag at the
model's background rate (step_tag == STEP_TAG, bg_per_min None) writes the scored file sim_<tier>.json; any other
write goes to sim_<tier>_<step_tag>.json (sim_<tier>_<step_tag>_bg.json with a bg_per_min override), so asking for
oracle by name can never replace the scored headline. The written file carries step_tag, both modes (modes.oracle
and modes.live, each a brief from assistant/sim/live_run.py at the same seed and runs; the scored mode's brief equals
the headline), the live bg sweep 0 / 0.5 / 2 reads/min with its monotonicity check (P4b 4 and 5) and the voice
false-accept rate it used (false_accept_per_hour).

Instrumentation (backlog B-17; consumes no random numbers, so the headline numbers do not depend on it):
  - every alert carries evidence["channel"]: the channel of the observation that produced it, "timer" for alerts from
    Engine.tick, "gate" for verify-gate ASKs (the observation that opened the gate is kept as "trigger_channel");
  - per_channel: ALERT precision per channel, in the simulation and at the procedures' (ASSUMED) error base rates.
    False alarms for the base-rate figure are counted on clean steps only (steps with nothing injected in that run),
    because an injected step cannot raise a compatible false alarm (see BASE_RATE_SRC);
  - summary.spoken_fa_per_hour + summary.glance_fa_per_hour = fa_per_hour exactly (largest-remainder rounding), split
    by assistant/modality.py with one speech threshold for every design (modality.SPEAK_MIN_SEVERITY = 3). A
    design-owned threshold would let a design zero its spoken false alarms by speaking nothing; any scored use of
    spoken FA/h must keep the threshold fixed across designs. The *_clean_steps keys give the same split at the
    false-alarm rate of error-free work;
  - sensitivity: recall / before-commit / protected recomputed as exact expectations over the recorded alerts with
    other compliance rules (probability matching applied to ASKs only, and to every ALERT and ASK; see SENSITIVITY_SRC).
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict

import numpy as np

from calc.params import ROOT, load_params, load_requirements, out_dir

from ..engine import Engine, Policy
from ..modality import SPEAK_MIN_SEVERITY, channel_of, modality
from ..procedure import load_all
from .perception import MODEL, Perception, _v, step_delay, tool_ranges
from .trace import make_trace

P_NOTICE = MODEL["p_notice"]  # see model.yaml
CUE_PREVENTION = MODEL["cue_prevention"]
CUE_LEAD_FRAC = MODEL["cue_lead_frac"]
PREVENTABLE = {"wrong_object", "wrong_value", "omission", "count", "detail"}
INJECT_P = MODEL["inject_p"]
COMPAT = {
    "omission": {"sequence", "unverified"},
    "wrong_order": {"sequence", "unverified"},
    "wrong_object": {"wrong_object", "unverified"},
    "wrong_value": {"wrong_value", "unverified"},
    "timing": {"timing"},
    "aseptic": {"aseptic"},
    "wrong_well": {"wrong_well", "unverified"},
    "count": {"count", "unverified"},
    "detail": {"detail", "unverified"},
}


BASE_RATE_SRC = (
    "assistant/procedures/*.yaml errors[].rate, the per-run rate of each failure mode in real work. Every rate in the "
    "committed procedures is a bare number, i.e. ASSUMED (assistant/procedure.py ErrorMode.rate: 'ASSUMED unless "
    "sourced'), so every precision_at_base_rates is ASSUMED too. The injector uses inject_p, not these rates. "
    "Estimator, per run of every procedure: TP = sum over error modes of rate x (alerts matched to the mode / "
    "injections of the mode); FP = sum over steps of (unmatched alerts about the step in runs where nothing was "
    "injected on it) / (such runs). Counting false alarms in all runs instead (fp_per_run_injected_runs) understates "
    "them: at inject_p 0.3 many steps carry an injected error, and an injected step cannot raise a compatible false "
    "alarm. Residual bias: an injection on another step (a swapped order, an omitted step) can still shift a clean "
    "step's false-alarm rate. An alert matched to an injected error counts as true even if it fired for an unrelated "
    "reason (e.g. a NEIGHBOUR ITEM read on a step where a wrong item was really picked): it still points the wearer at "
    "a real error of that type on that step, which is what precision P(error | alert) measures.")


def policy_for(params) -> Policy:
    pol = params.raw.get("ai", {}).get("policy", {}) or {}
    kw = {k: _v(v) for k, v in pol.items() if k in Policy.__dataclass_fields__}
    return Policy(**kw)


def _tag(alerts, channel):
    """Record which channel produced each alert (B-17). Gate ASKs get 'gate' whatever observation opened the gate."""
    for a in alerts:
        if a.level == "ASK":
            a.evidence.setdefault("trigger_channel", channel)
            a.evidence["channel"] = "gate"
        else:
            a.evidence.setdefault("channel", channel)
    return alerts


# The scored step tagging (rule P4b, cycles/c003/rule-review/P4.md): "oracle" gives every reading its true step;
# "live" sends untagged reads through assistant/live/attribute.py (assistant/sim/live_run.py run_once_mode).
STEP_TAG = "live"
STEP_TAGS = ("oracle", "live")


def run_once(proc, params, ref, rng, inject, step_tag: str = STEP_TAG, *, seed: int | None = None,
             run: int | None = None, bg_per_min=None):
    """One run of a procedure: (trace, alerts). step_tag "live" (the default, module docstring) delegates to
    live_run.run_once_mode; its side streams (background reads, misread and neighbour substitution) are seeded from
    (seed, procedure, run), and bg_per_min None means model.yaml bg_read_per_min. "oracle" is the pre-cycle-4 path."""
    if step_tag not in STEP_TAGS:
        raise ValueError(f"step_tag {step_tag!r}: one of {STEP_TAGS}")
    if step_tag == "live":
        from .live_run import run_once_mode
        from .perception import BG_READ_PER_MIN
        if seed is None:  # a caller with only rng: seed the side streams from its state, without drawing from it
            import zlib
            seed, run = zlib.crc32(repr(rng.bit_generator.state).encode()), 0
        return run_once_mode(proc, params, ref, rng, inject, "live", seed=seed, run=run or 0,
                             bg_per_min=BG_READ_PER_MIN if bg_per_min is None else bg_per_min)
    tr = make_trace(proc, rng, inject)
    obs = Perception(params, ref, proc, rng).observe(tr)
    eng = Engine(proc, policy_for(params))
    alerts = []
    oi = 0
    t = 0.0
    end = tr.duration + 30
    while t <= end:
        while oi < len(obs) and obs[oi].t <= t:
            alerts += _tag(eng.observe(obs[oi]), obs[oi].channel)
            oi += 1
        alerts += _tag(eng.tick(t), "timer")
        t += 0.5
    return tr, alerts


def error_time(tr, inj) -> float:
    """When an injected error happened, for the early-match rule (module docstring)."""
    e = inj.err
    if e.type != "wrong_order":
        return inj.t
    ids = [s.id for s in tr.proc.steps]
    k = ids.index(e.step)
    return min(inj.t, tr.by_id(ids[k + 1]).start) if k + 1 < len(ids) else inj.t


def score_run(tr, alerts, rng):
    used = set()
    results = []
    for inj in tr.injected:
        e = inj.err
        steps = {e.step}
        best = None
        matched = []  # indices of every alert matched to this injection (an unnoticed ASK included)
        early = []  # indices of compatible alerts refused because they fired before the error happened
        # one notice draw per check of the step, whatever alerts fired (an engine asks each check at most once)
        notice = {c: rng.random() for c in tr.proc.step(e.step).checks()}
        t_err = error_time(tr, inj)
        for ai, a in enumerate(alerts):
            if a.step not in steps:
                continue
            ok_type = a.type in COMPAT[e.type]
            if a.level == "CUE" and not (e.type == "timing" and a.type == "timing"):
                continue
            if not ok_type:
                continue
            if a.t < t_err:  # fired before the error happened: cannot have seen it (module docstring)
                early.append(ai)
                continue
            if a.level == "ASK" and notice[a.evidence["check"]] >= P_NOTICE:
                used.add(ai)
                matched.append(ai)
                continue
            used.add(ai)
            matched.append(ai)
            if best is None or a.t < best.t:
                best = a
        # prevention overlay: a timely pre-cue for this step stops a preventable error with P = CUE_PREVENTION.
        # Reported separately; catching is still scored as if the error happened. Timely = from the step's start to
        # the lead time (s.start <= a.t <= lead): a CUE fired before the step started (live mode: a background read
        # or a false 'next' moved the position early) is not a pre-cue of the work (module docstring, pre-cue window).
        s = tr.by_id(e.step)
        lead = s.start + CUE_LEAD_FRAC * max(s.end - s.start, 0.5)
        cued = any(a.level == "CUE" and a.type == "info" and a.step == e.step and s.start <= a.t <= lead
                   for a in alerts)
        p_prev = CUE_PREVENTION if (cued and e.type in PREVENTABLE) else 0.0
        before = best is not None and best.t <= inj.deadline
        results.append(dict(error=e.id, type=e.type, severity=e.severity, caught=best is not None, before=before,
                            p_prevented=p_prev, protected=p_prev + (1 - p_prev) * float(before),
                            latency=None if best is None else best.t - t_err, matched=matched,
                            deadline=inj.deadline, early_refused=early))
    fa = [a for i, a in enumerate(alerts) if a.level == "ALERT" and i not in used]
    asks = [a for a in alerts if a.level == "ASK"]
    return results, fa, asks


class _Instrument:
    """B-17 accounting over all runs of one tier. Reads traces, alerts and score_run results; no random numbers."""

    def __init__(self, speak_min: int):
        self.speak_min = speak_min
        self.ch = defaultdict(lambda: dict(alerts=0, true=0, false=0, spoken=0))
        self.ch_match = defaultdict(lambda: defaultdict(int))  # (proc, error) -> channel -> ALERTs matched to it
        self.ask = dict(asks=0, true=0, false=0)
        self.ask_match = defaultdict(int)  # (proc, error) -> ASKs matched to it
        self.tier = defaultdict(int)  # "ALERT:speech", "ASK:glance", "CUE:tone", ... -> count
        self.fa_tier = defaultdict(int)  # modality -> unmatched ALERTs
        # clean-step false alarms: (proc, step) -> runs with nothing injected on the step, and their summed duration
        self.clean_runs = defaultdict(int)
        self.clean_s = defaultdict(float)
        # unmatched alerts on clean steps: channel | "ASK" | "tier:<modality>" -> (proc, step) -> count
        self.fp_clean = defaultdict(lambda: defaultdict(int))
        self.rates = {}
        self.cands = []  # per injection: (mode key, type, severity, deadline, p_prevented, [(t, kind, channel), ...])

    def add(self, proc, tr, alerts, res):
        for e in proc.errors:
            self.rates[(proc.id, e.id)] = e.rate
        step_of = {e.id: e.step for e in proc.errors}
        injected = {step_of[r["error"]] for r in res}
        for s in tr.steps:
            if s.id not in injected:
                self.clean_runs[(proc.id, s.id)] += 1
                self.clean_s[(proc.id, s.id)] += s.end - s.start
        owner = {ai: (proc.id, r["error"]) for r in res for ai in r["matched"]}
        tiers = [modality(a, proc.max_severity(a.step), self.speak_min) for a in alerts]
        for ai, (a, m) in enumerate(zip(alerts, tiers)):
            self.tier[f"{a.level}:{m}"] += 1
            key = owner.get(ai)
            clean = a.step not in injected
            if a.level == "ALERT":
                ch = channel_of(a)
                c = self.ch[ch]
                c["alerts"] += 1
                c["spoken"] += m == "speech"
                if key:
                    c["true"] += 1
                    self.ch_match[key][ch] += 1
                else:
                    c["false"] += 1
                    self.fa_tier[m] += 1
                    if clean:
                        self.fp_clean[ch][(proc.id, a.step)] += 1
                        self.fp_clean["tier:" + m][(proc.id, a.step)] += 1
            elif a.level == "ASK":
                self.ask["asks"] += 1
                if key:
                    self.ask["true"] += 1
                    self.ask_match[key] += 1
                else:
                    self.ask["false"] += 1
                    if clean:
                        self.fp_clean["ASK"][(proc.id, a.step)] += 1
        for r in res:
            kinds = [(alerts[ai].t, "ask" if alerts[ai].level == "ASK" else
                      ("alert_" + tiers[ai] if alerts[ai].level == "ALERT" else "cue"), channel_of(alerts[ai]))
                     for ai in r["matched"]]
            self.cands.append(((proc.id, r["error"]), r["type"], r["severity"], r["deadline"], r["p_prevented"], kinds))

    def clean_fp_per_run(self, key: str) -> float:
        """False alarms per run of every procedure in error-free work: sum over steps of the per-clean-step-run rate."""
        return sum(n / self.clean_runs[k] for k, n in self.fp_clean.get(key, {}).items() if self.clean_runs[k])

    def clean_hours_per_run(self) -> float:
        return sum(self.clean_s[k] / n for k, n in self.clean_runs.items() if n) / 3600

    def _ppv(self, matched: dict, fp: float, per_mode):
        """PPV at the procedures' base rates. Per run (one run of every procedure): TP = sum over error modes of
        rate x (matched alerts / injections of the mode); FP = clean-step false alarms per run (BASE_RATE_SRC)."""
        tp = sum(self.rates[k] * c / per_mode[k]["n"] for k, c in matched.items())
        return tp, (round(tp / (tp + fp), 3) if tp + fp > 0 else None)

    def report(self, per_mode, runs: int, hours: float):
        h_clean = self.clean_hours_per_run()
        per_channel = {}
        for ch, c in sorted(self.ch.items()):
            fp = self.clean_fp_per_run(ch)
            tp, ppv = self._ppv({k: v[ch] for k, v in self.ch_match.items() if v.get(ch)}, fp, per_mode)
            per_channel[ch] = dict(alerts=c["alerts"], true=c["true"], false=c["false"],
                                   precision_sim=round(c["true"] / c["alerts"], 3) if c["alerts"] else None,
                                   precision_at_base_rates=ppv, tp_per_run_real=round(tp, 5),
                                   fp_per_run=round(fp, 5), fp_per_run_injected_runs=round(c["false"] / runs, 5),
                                   fa_per_hour=round(c["false"] / hours, 3),
                                   fa_per_hour_clean_steps=round(fp / h_clean, 3) if h_clean else None,
                                   spoken=c["spoken"], base_rate_src=BASE_RATE_SRC)
        a = self.ask
        fp = self.clean_fp_per_run("ASK")
        tp, ppv = self._ppv(dict(self.ask_match), fp, per_mode)
        asks = dict(asks=a["asks"], true=a["true"], false=a["false"],
                    precision_sim=round(a["true"] / a["asks"], 3) if a["asks"] else None,
                    precision_at_base_rates=ppv, tp_per_run_real=round(tp, 5), fp_per_run=round(fp, 5),
                    fp_per_run_injected_runs=round(a["false"] / runs, 5),
                    false_per_hour_clean_steps=round(fp / h_clean, 3) if h_clean else None,
                    base_rate_src=BASE_RATE_SRC)
        clean_tier = {k: self.clean_fp_per_run("tier:" + k) / h_clean if h_clean else 0.0 for k in ("speech", "glance")}
        mod = dict(speak_min_severity=self.speak_min,
                   src="assistant/modality.py (FAA AC 25.1322-1 paras 5a, 6, 6e, 7e, 12a, 13b; App. 2 paras 2-3)",
                   per_hour={k: round(v / hours, 3) for k, v in sorted(self.tier.items())},
                   false_alarms_per_hour={k: round(self.fa_tier.get(k, 0) / hours, 3) for k in ("speech", "glance")},
                   false_alarms_per_hour_clean_steps={k: round(v, 3) for k, v in clean_tier.items()},
                   clean_hours_per_run=round(h_clean, 3))
        return per_channel, asks, mod, clean_tier

    def sensitivity(self, ppv_ask, per_channel):
        """Recall / before-commit / protected under other compliance rules, as exact expectations over the alerts
        recorded for each injection: no random draws, so the headline stream is untouched and this block adds no
        Monte Carlo noise of its own. A candidate i is heeded with probability h_i, independently;
        caught = 1 - prod(1 - h_i), before = 1 - prod over candidates at or before the deadline (1 - h_i)."""
        now = dict(alert_speech=1.0, alert_glance=1.0, cue=1.0, ask=P_NOTICE)
        q = P_NOTICE * (ppv_ask if ppv_ask is not None else 1.0)
        ch_ppv = {ch: (c["precision_at_base_rates"] if c["precision_at_base_rates"] is not None else 1.0)
                  for ch, c in per_channel.items()}
        pm_all = {**now, "ask": q, **{"alert:" + ch: v for ch, v in ch_ppv.items()}}
        return dict(
            method="exact expectation over the alerts matched to each injection; severity-weighted like the headline",
            p_notice=P_NOTICE, ppv_ask_real=ppv_ask,
            current_rule=dict(ask_compliance=P_NOTICE, glance_alert_compliance=1.0, **_expected(self.cands, now)),
            ask_probability_matching=dict(ask_compliance=round(q, 4), glance_alert_compliance=1.0,
                                          **_expected(self.cands, {**now, "ask": q})),
            probability_matching_all=dict(ask_compliance=round(q, 4),
                                          alert_compliance_by_channel={k: round(v, 3)
                                                                       for k, v in sorted(ch_ppv.items())},
                                          **_expected(self.cands, pm_all)),
            glance_alerts_heeded_like_asks=dict(ask_compliance=P_NOTICE, glance_alert_compliance=P_NOTICE,
                                                **_expected(self.cands, {**now, "alert_glance": P_NOTICE})),
            src=SENSITIVITY_SRC)


SENSITIVITY_SRC = (
    "current_rule: the headline's compliance rule (every ALERT and CUE heeded, an ASK heeded with p_notice), computed "
    "as an exact expectation; it is the optimistic end. ask_probability_matching: ASK compliance = p_notice x ASK "
    "precision at base rates, ALERTs still heeded at 1.0. It is NOT a lower bound: the same rule applied to ALERTs "
    "lowers recall further. probability_matching_all: every ALERT heeded with its own channel's "
    "precision_at_base_rates and every ASK with p_notice x ASK precision; it is the pessimistic end. Timing CUEs are "
    "heeded at 1.0 in every variant. Probability "
    "matching: Bliss, Gilson & Deaton 1995, Ergonomics 38(11):2300-2312, https://doi.org/10.1080/00140139508925269 "
    "(abstract via search extract of the UCF STARS record; Crossref confirms the citation): about 90% of 138 students "
    "matched their response rate to the share of true alarms. They tested only 25, 50 and 75% true alarms, so applying "
    "it at an ASK precision of a few percent, or at channel precisions of 0.1-0.5, is an untested extrapolation. "
    "Competing evidence: Wickens et al. 2009, https://doi.org/10.1177/0018720809344720 (495 ATC conflict alerts, 45% "
    "false, 0.28-0.58 across centres, no cry-wolf effect found); Meyer 2001, "
    "https://doi.org/10.1518/001872001775870395 "
    "(participants partly adjusted their responses to the validity of the warnings but continued to respond to "
    "non-valid warnings, i.e. partial matching). Neither end is a measured bound for hands-busy work. "
    "glance_alerts_heeded_like_asks illustrates what the glance tier could cost under an ASSUMED glance heed rate "
    "equal to p_notice (model.yaml: chance the person finds the problem when asked to check); it is not a rule, and a "
    "sourced noticing rate for head-locked glance cues would replace it.")


def _heed(heed, kind, channel):
    """Heed probability of one candidate: a per-channel ALERT rate if the rule gives one, else the rate for its kind."""
    if kind.startswith("alert_") and "alert:" + channel in heed:
        return heed["alert:" + channel]
    return heed[kind]


def _expected(cands, heed):
    per = {}
    for key, typ, sev, deadline, p_prev, kinds in cands:
        miss = miss_before = 1.0
        for t, kind, channel in kinds:
            h = _heed(heed, kind, channel)
            miss *= 1 - h
            if t <= deadline:
                miss_before *= 1 - h
        before = 1 - miss_before
        m = per.setdefault(key, [typ, sev, 0, 0.0, 0.0, 0.0])
        m[2] += 1
        m[3] += 1 - miss
        m[4] += before
        m[5] += p_prev + (1 - p_prev) * before
    w = sum(m[1] for m in per.values())

    def agg(i):
        return round(sum(m[1] * m[i] / m[2] for m in per.values()) / w, 3) if w else None

    bt = defaultdict(lambda: [0.0, 0.0, 0.0])
    for m in per.values():
        b = bt[m[0]]
        b[0] += m[1]
        b[1] += m[1] * m[3] / m[2]
        b[2] += m[1] * m[4] / m[2]
    return dict(recall=agg(3), caught_before_commit=agg(4), protected=agg(5),
                by_type={k: dict(recall=round(v[1] / v[0], 3), before_commit=round(v[2] / v[0], 3))
                         for k, v in sorted(bt.items())})


def _split(total: float, parts: dict, nd: int = 2) -> dict:
    """Round the parts to nd decimals so they add up exactly to round(total, nd) (largest remainder)."""
    scale = 10 ** nd
    n_total = int(round(round(total, nd) * scale))
    raw = {k: v * scale for k, v in parts.items()}
    out = {k: int(math.floor(v + 1e-9)) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: -(raw[k] - out[k]))[:max(n_total - sum(out.values()), 0)]:
        out[k] += 1
    return {k: round(v / scale, nd) for k, v in out.items()}


def out_name(tier: str, step_tag: str = STEP_TAG, bg_per_min=None) -> str:
    """The file simulate(write=True) writes: the scored sim_<tier>.json only for the scored step tag at the model's
    background rate (module docstring, step tagging)."""
    if step_tag == STEP_TAG and bg_per_min is None:
        return f"sim_{tier}.json"
    return f"sim_{tier}_{step_tag}{'' if bg_per_min is None else '_bg'}.json"


def simulate(tier: str, runs: int, seed: int, verbose=False, write=True, params=None, step_tag: str = STEP_TAG,
             bg_per_min=None):
    """Run the Monte Carlo; write eval/sim_<tier>.json unless write is False (tests must not overwrite it). Only the
    scored step tag at the model's background rate writes that scored file; another step_tag or a bg_per_min override
    writes sim_<tier>_<step_tag>.json or sim_<tier>_<step_tag>_bg.json (out_name; module docstring).
    `params` replaces the design's params.yaml (an in-memory copy, for sweeps and tests). `step_tag`: STEP_TAG (module
    docstring, step tagging); `bg_per_min`: live mode's background reads per minute ({setting: rate} or one number;
    None = model.yaml bg_read_per_min). The written file also carries both modes' briefs and the live bg sweep (P4b 4;
    live_run.modes_block, which checks that the scored mode's brief equals this run's headline)."""
    if step_tag not in STEP_TAGS:
        raise ValueError(f"step_tag {step_tag!r}: one of {STEP_TAGS}")
    params = params if params is not None else load_params(tier)
    ref = load_requirements()["reference"]
    rng = np.random.default_rng(seed)
    procs = load_all()
    ins = _Instrument(SPEAK_MIN_SEVERITY)  # one threshold for every design (module docstring)
    per_mode = defaultdict(lambda: dict(n=0, caught=0, before=0, prevented=0.0, protected=0.0, lat=[]))
    per_proc = {}
    tot_hours = tot_fa = tot_asks = 0.0
    tot_alerts = 0  # counted here, independently of the per-channel accounting
    fa_types = defaultdict(int)
    early = dict(refused=0, by_level=defaultdict(int), by_type=defaultdict(int), injections_only_early=0)
    for proc in procs:
        hours = fa = asks = 0.0
        for ri in range(runs):
            inject, used_steps = [], set()
            for e in proc.errors:
                if e.step not in used_steps and rng.random() < INJECT_P:
                    inject.append(e)
                    used_steps.add(e.step)
            tr, alerts = run_once(proc, params, ref, rng, inject, step_tag, seed=seed, run=ri, bg_per_min=bg_per_min)
            res, f, a = score_run(tr, alerts, rng)
            ins.add(proc, tr, alerts, res)
            tot_alerts += sum(x.level == "ALERT" for x in alerts)
            hours += tr.duration / 3600
            fa += len(f)
            asks += len(a)
            for x in f:
                fa_types[f"{proc.id}:{x.type}:{x.step}"] += 1
            for r in res:
                if r["early_refused"]:
                    early["refused"] += len(r["early_refused"])
                    for ai in r["early_refused"]:
                        early["by_level"][alerts[ai].level] += 1
                    early["by_type"][r["type"]] += len(r["early_refused"])
                    early["injections_only_early"] += not r["matched"]
                m = per_mode[(proc.id, r["error"])]
                m["n"] += 1
                m["caught"] += r["caught"]
                m["before"] += r["before"]
                m["prevented"] += r["p_prevented"]
                m["protected"] += r["protected"]
                m["type"], m["severity"] = r["type"], r["severity"]
                if r["latency"] is not None:
                    m["lat"].append(r["latency"])
        per_proc[proc.id] = dict(title=proc.title, hours=round(hours, 2), fa_per_hour=round(fa / hours, 2),
                                 asks_per_hour=round(asks / hours, 2))
        tot_hours += hours
        tot_fa += fa
        tot_asks += asks
    modes = []
    wsum = rsum = bsum = psum = qsum = 0.0
    for (pid, eid), m in sorted(per_mode.items()):
        rec, bef = m["caught"] / m["n"], m["before"] / m["n"]
        prev, prot = m["prevented"] / m["n"], m["protected"] / m["n"]
        w = m["severity"]
        wsum += w
        rsum += w * rec
        bsum += w * bef
        psum += w * prev
        qsum += w * prot
        modes.append(dict(proc=pid, error=eid, type=m["type"], severity=w, n=m["n"], recall=round(rec, 3),
                          before_commit=round(bef, 3), prevented=round(prev, 3), protected=round(prot, 3),
                          median_latency_s=round(float(np.median(m["lat"])), 2) if m["lat"] else None))
        per_proc[pid].setdefault("modes", []).append(modes[-1])
    by_type = defaultdict(lambda: [0.0, 0.0, 0.0])
    for m in modes:
        bt = by_type[m["type"]]
        bt[0] += m["severity"]
        bt[1] += m["severity"] * m["recall"]
        bt[2] += m["severity"] * m["before_commit"]
    summary = dict(runs=runs, procedures=len(procs), hours=round(tot_hours, 1),
                   recall=round(rsum / wsum, 3) if wsum else None,
                   caught_before_commit=round(bsum / wsum, 3) if wsum else None,
                   prevented=round(psum / wsum, 3) if wsum else None,
                   protected=round(qsum / wsum, 3) if wsum else None,
                   fa_per_hour=round(tot_fa / tot_hours, 2), asks_per_hour=round(tot_asks / tot_hours, 2))
    per_channel, asks_prec, mod, clean_tier = ins.report(per_mode, runs, tot_hours)
    split = _split(tot_fa / tot_hours, {k: ins.fa_tier.get(k, 0) / tot_hours for k in ("speech", "glance")})
    clean = _split(sum(clean_tier.values()), clean_tier)
    summary.update(alerts=tot_alerts, early_alerts_refused=early["refused"],
                   spoken_fa_per_hour=split["speech"], glance_fa_per_hour=split["glance"],
                   ask_precision_at_base_rates=asks_prec["precision_at_base_rates"],
                   fa_per_hour_clean_steps=round(sum(clean_tier.values()), 2),
                   spoken_fa_per_hour_clean_steps=clean["speech"], glance_fa_per_hour_clean_steps=clean["glance"])
    delay_s, delay_src = step_delay(params)
    out = dict(tier=tier, seed=seed, summary=summary, step_delay_s=delay_s, step_delay_src=delay_src,
               tool_ranges=tool_ranges(params),
               early_alerts=dict(refused=early["refused"], by_level=dict(sorted(early["by_level"].items())),
                                 by_error_type=dict(sorted(early["by_type"].items())),
                                 injections_with_only_early_alerts=early["injections_only_early"],
                                 rule="an alert matches an injection only if alert.t >= the error's time (omission: "
                                      "the start of the omitted step; wrong_order: the earlier start of the swapped "
                                      "pair); unscored"),
               by_type={k: dict(recall=round(v[1] / v[0], 3), before_commit=round(v[2] / v[0], 3))
                        for k, v in sorted(by_type.items())},
               per_procedure=per_proc,
               top_false_alarms=sorted(({"where": k, "per_hour": round(v / tot_hours, 3)} for k, v in fa_types.items()),
                                       key=lambda x: -x["per_hour"])[:10],
               per_channel=per_channel, asks=asks_prec, modality=mod,
               sensitivity=ins.sensitivity(asks_prec["precision_at_base_rates"], per_channel))
    out["step_tag"] = step_tag
    if write:
        from .live_run import modes_block
        out.update(modes_block(tier, runs, seed, step_tag, params=params, bg_per_min=bg_per_min, scored=out))
        (out_dir() / out_name(tier, step_tag, bg_per_min)).write_text(json.dumps(out, indent=1) + "\n")
    if verbose:
        print(json.dumps(dict(tier=tier, summary=summary, by_type=out["by_type"],
                              top_false_alarms=out["top_false_alarms"][:5]), indent=1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="both")
    ap.add_argument("--runs", type=int, default=300)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--step-tag", choices=STEP_TAGS, default=STEP_TAG,
                    help=f"scored step tagging (default {STEP_TAG}; module docstring)")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    for t in (["lofi", "hifi"] if a.tier == "both" else [a.tier]):
        if (ROOT / "designs" / t / "params.yaml").exists():
            simulate(t, a.runs, a.seed, a.v, step_tag=a.step_tag)


if __name__ == "__main__":
    main()
