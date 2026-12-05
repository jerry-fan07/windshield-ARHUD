"""The proactive assistant: follows a procedure from observations and decides when to speak.

The engine is the product, not a simulation artefact. It consumes Obs from any perception stack, real or simulated,
and returns Alerts for the display and voice. It keeps no wall clock of its own: `tick(t)` drives timers.

Policy (all knobs in Policy, set per design from the design's perception quality):
  - Mismatches seen directly (wrong label, wrong value, wrong well, breach, bad count, bad detail) -> ALERT at once.
    Perception is expected to confirm a reading over k frames before it emits one (see sim/perception.py).
  - A step seen out of order -> ALERT only if the step recogniser is trusted (`trust_sequence`), else nothing: the
    gate check catches omissions more cheaply.
  - At a gate (a step with `verify`), every verified step whose checks have no positive evidence and whose worst
    failure mode has severity >= `ask_min_severity` -> ASK, once per check.
  - Pre-cues: when a step with a failure mode of severity >= `cue_min_severity` starts, show its expected item/value.
  - Timers: start on the first confirmed evidence of the step; warn (CUE) at warn_s.

Confirmed position vs step recognitions (gate integrity, backlog B-23):
  The engine's position `cur` (the furthest step known to be under way) moves only on a confirming signal: an explicit
  step_start (the person said "next" or pressed the switch) or check evidence read from the work itself (an object,
  value, well, count or detail observation) for that step. Only a move of `cur` opens gates, shows pre-cues and
  starts timers; a move to step j opens the gates of every step up to j, so a step skipped by the signal is still
  gated.
  A step recognition (step_seen) is unconfirmed evidence. It marks the step seen (positive evidence for a step whose
  only check is 'step'), feeds sequence alerts when `trust_sequence` is on, and moves `rec`, the furthest recognised
  step, which is used only for the `max_jump` plausibility filter. It never moves `cur` by itself, so a gate whose
  step was only recognised waits (its ASKs are deferred) until a confirming signal for that step or a later one
  arrives. A second recognition does not confirm a first: the engine cannot tell a spurious recognition from a true
  one, so two spurious recognitions would confirm each other and a noisier recogniser would open more gates on time.
  Why: a spurious step_seen for a commit step used to open its gate before the verified steps were due. The gate
  asked about work not yet done, added the check to `asked`, and the true gate later stayed silent; and a recogniser
  with more false detections opened more gates before their deadlines, so step noise raised the catch rates. The PSR
  recognisers with a published delay report a step 15.5-22.4 s after it is complete
  (data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s, #chan-step-ondevice-psr.psr_delay_s;
  IndustReal Eq. 5 counts an earlier report as a false positive), too late to gate on; a design without a declared
  ai.channels.step.delay_s gets the STORM-PSR stand-in (sim/perception.py step_delay). Cost: a run whose gate step has
  no voice "next" and no check evidence opens that gate at the next confirmed step instead, or never if none follows.
  Count and detail readings confirm a position like object, value and well readings: each is read from the work of
  that step (the simulator emits them only for a performed step), unlike a recognition, which can be spurious anywhere.
  With `trust_sequence` on, an unconfirmed recognition still raises sequence ALERTs at once: trusting the sequence
  means trusting single recognitions, and each spurious one that matches no error is a false alarm.

Gate options for real timelines (backlog B-80; GateOptions, all opt-in). The defaults reproduce the engine without
options exactly: same alerts, same times, same evidence. GateOptions is not part of Policy on purpose:
assistant/sim/reads.py declares every Policy field as a design read, so an option there would enter both tiers' read
sets. A design adopts an option only through a later Policy proposal (and a P16 / Rule 3(4) entry).
  step_ask_defer_s  A gate ASK whose check is 'step' (the verified step has no check that can be read from the work,
                    so only a step recognition is evidence for it) is held, not emitted. It is emitted at gate time +
                    step_ask_defer_s, with that time as Alert.t, unless before then the step is recognised (step_seen,
                    accepted by the max_jump filter) or confirmed (confirm(): the person says it was done). The ASK
                    keeps its check and gate; its evidence adds gate_t, deferred_s and the channel of the observation
                    that opened the gate (trigger_channel). Held ASKs are due by time, so observe(o) and tick(t) first
                    emit every held ASK due at or before o.t / t: evidence suppresses only if it arrives strictly before
                    the due time, whatever the tick period. A voice "next" (step_start) for the verified step is not a
                    confirmation: the simulated person says "next" even for a step then skipped
                    (assistant/sim/perception.py, voice channel), and a gate already treats a start as position only.
                    Why: the IndustReal-trained step recognisers in data/perception-channels.yaml report a step on
                    average 15.5-22.4 s after it is complete (STORM-PSR 15.5 s, B3 20.4-22.4 s; STORM-PSR on MECCANO
                    88.6 s, https://arxiv.org/pdf/2510.12385v1#page=14 Table 1); the value a design uses is its own
                    ai.channels.step.delay_s (data/engine-gates.yaml). So at the next step's gate a true report has
                    not arrived yet (only when the gate directly follows the verified step; at a later gate the report
                    has usually arrived and the hold of an ASK about a missed or omitted step is pure delay). Cost: the
                    ASK lands after the gate, i.e. usually after the commit point (assistant/sim/trace.py commit_grace
                    <= 5 s). The hold clock starts at gate time and the due time ignores the spread of real delays: a
                    feed whose report delay is a constant equal to the deferral (both evaluation feeds today) shows the
                    best case (data/engine-gates.yaml#engine-gate-step-ask-defer notes).
  gate_mode 'dag'   with preds (step id -> predecessor step ids; None = list order, each step after the previous
                    one; preds without gate_mode 'dag' is refused, ValueError). A confirming signal for step i opens
                    only step i's gate (once, on its first confirming signal), and that gate checks the verify lists
                    of step i and of every transitive DAG predecessor of i (evidence `via` names the step whose verify
                    list holds the check, when it is not i). The
                    max_jump filter uses DAG distance: the number of steps on the shortest DAG path to i from the
                    region already passed (every step confirmed or recognised, and their predecessors) or from the
                    procedure start (a root counts 1); 0 inside that region. Sequence ALERTs (trust_sequence) name only
                    transitive DAG predecessors. On a chain (preds None) DAG distance equals the list rule
                    i - max(cur, rec), and the predecessors are exactly the earlier list entries.
  end_gate          finish(t), the session end, asks once about every required step with severity >=
                    ask_min_severity that has no evidence at all (not recognised, no positive or mismatched check
                    reading, no confirmed well, not confirmed) and was never asked about. Evidence: check (the step's
                    first check kind), gate 'end'. Such an ASK is after every commit point; it is reported apart from
                    before-commit. A voice "next" is not evidence here either (same reason as above).
finish(t) also emits every ASK still held (due by t at its due time; the rest at t, evidence end_flush). Without
options finish() returns []. Nothing in assistant/sim/ or assistant/replay/captaincook.py calls finish().
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .events import Alert, Obs
from .procedure import Procedure

GATE_MODES = ("list", "dag")


@dataclass
class Policy:
    trust_sequence: bool = False  # alert on out-of-order step recognitions
    max_jump: int = 3  # recognitions further ahead than this are treated as spurious
    ask_min_severity: int = 2  # gate checks ask only about steps with a failure mode at least this severe
    cue_min_severity: int = 2
    well_alerts: bool = True  # plate-map mismatch alerts (turn off when well localisation is too noisy)
    well_evidence_frac: float = 0.9  # share of wells confirmed for a wells step to count as verified


@dataclass(frozen=True)
class GateOptions:
    """Opt-in gate behaviours (module docstring, "Gate options"). Not engine.Policy fields: see the module docstring.
    The values a design would set and their sources: data/engine-gates.yaml."""
    step_ask_defer_s: float | None = None  # None (or 0): emit step-only gate ASKs at once, as without options
    gate_mode: str = "list"  # "list": gates by list index; "dag": own gate, transitive verify, DAG distance
    end_gate: bool = False  # finish(t) asks about required steps never seen

    def __post_init__(self):
        if self.gate_mode not in GATE_MODES:
            raise ValueError(f"gate_mode {self.gate_mode!r}: one of {GATE_MODES}")
        d = self.step_ask_defer_s
        if d is not None and (isinstance(d, bool) or not isinstance(d, (int, float)) or not math.isfinite(d)
                              or d < 0):
            raise ValueError(f"step_ask_defer_s {d!r}: None or a finite number of seconds >= 0")


@dataclass
class StepState:
    started_t: float | None = None
    seen: bool = False
    ok: set = field(default_factory=set)  # check kinds with positive evidence
    bad: set = field(default_factory=set)  # check kinds with an alerted mismatch
    wells_ok: int = 0
    asked: set = field(default_factory=set)
    cued: bool = False
    timer_warned: bool = False


class Engine:
    def __init__(self, proc: Procedure, policy: Policy | None = None, *, opts: GateOptions | None = None,
                 preds: dict[str, list[str]] | None = None):
        self.p = proc
        self.pol = policy or Policy()
        self.opts = opts if opts is not None else GateOptions()
        self.s = {st.id: StepState() for st in proc.steps}
        self.cur = -1  # index of the furthest step with confirmed evidence of having started (see module docstring)
        self.rec = -1  # index of the furthest step recognised (step_seen); used only by the max_jump filter
        self.alerts: list[Alert] = []
        # gate options (module docstring); all empty or None without options
        self._held: list[tuple] = []  # deferred step-only ASKs: (due, seq, step, message, evidence)
        self._seq = 0
        self._chan = ""  # channel of the observation being processed (trigger_channel of a held ASK)
        self._finished = False
        self.deferral = dict(held=0, dropped=0, emitted=0, end_flush=0)  # counts, for reports
        self._preds: dict[str, list[str]] | None = None
        self._anc: dict[str, set[str]] | None = None
        if preds is not None and self.opts.gate_mode != "dag":
            raise ValueError("preds needs GateOptions(gate_mode='dag'); list mode would ignore it")
        if self.opts.gate_mode == "dag":
            self._preds, self._anc = self._dag(preds)

    # ------------------------------------------------------------------ helpers
    def _emit(self, out, t, level, typ, step, msg, **ev):
        a = Alert(t, level, typ, step, msg, ev)
        out.append(a)
        self.alerts.append(a)

    def _dag(self, preds):
        """(preds, transitive ancestors) per step id. preds None: list order (each step after the previous one)."""
        ids = [st.id for st in self.p.steps]
        if preds is None:
            pr = {sid: ([ids[k - 1]] if k else []) for k, sid in enumerate(ids)}
        else:
            unknown = sorted({k for k in preds if k not in self.s}
                             | {q for v in preds.values() for q in v if q not in self.s})
            if unknown:
                raise ValueError(f"preds name steps not in {self.p.id}: {unknown}")
            pr = {sid: list(dict.fromkeys(preds.get(sid) or [])) for sid in ids}
        anc: dict[str, set[str]] = {}
        state: dict[str, int] = {}  # 1 = on the current path, 2 = done

        def visit(sid):
            if state.get(sid) == 2:
                return anc[sid]
            if state.get(sid) == 1:
                raise ValueError(f"preds of {self.p.id} have a cycle through {sid}")
            state[sid] = 1
            a: set[str] = set()
            for q in pr[sid]:
                a.add(q)
                a |= visit(q)
            anc[sid] = a
            state[sid] = 2
            return a

        for sid in ids:
            visit(sid)
        return pr, anc

    def _dag_dist(self, i: int) -> int:
        """Gate mode 'dag': DAG distance of step i from the region already passed (module docstring)."""
        known = [sid for sid, ss in self.s.items() if ss.started_t is not None or ss.seen]
        passed = set(known)
        for sid in known:
            passed |= self._anc[sid]
        memo: dict[str, int] = {}

        def dist(sid):
            if sid in passed:
                return 0
            if sid not in memo:
                memo[sid] = 1 + min((dist(q) for q in self._preds[sid]), default=0)
            return memo[sid]

        return dist(self.p.steps[i].id)

    def _implausible(self, i: int) -> bool:
        """A recognition of step i further ahead than max_jump is treated as spurious."""
        if self._anc is None:
            return i > max(self.cur, self.rec) + self.pol.max_jump
        return self._dag_dist(i) > self.pol.max_jump

    def _before(self, i: int) -> list[int]:
        """Steps that must come before step i: earlier list entries, or (gate mode 'dag') its DAG ancestors."""
        if self._anc is None:
            return list(range(i))
        a = self._anc[self.p.steps[i].id]
        return [j for j, sj in enumerate(self.p.steps) if sj.id in a]

    def _start(self, i: int, t: float, out: list, explicit: bool):
        """Confirmed evidence that step i is under way: explicit = the person said so (voice/switch), else a check read
        from the work (object, value, well, count, detail). Never called for a step recognition (module docstring)."""
        st = self.p.steps[i]
        ss = self.s[st.id]
        if self._anc is not None:  # gate mode 'dag': only this step's own gate, on its first confirming signal
            if ss.started_t is None:
                ss.started_t = t
                self._gate(i, t, out)
                self._cue(i, t, out)
            self.cur = max(self.cur, i)
            return
        if ss.started_t is None:
            ss.started_t = t
        if i > self.cur:
            prev = self.cur
            self.cur = i
            # gates of every step entered (an explicit start may skip none; a check reading may skip several)
            for j in range(prev + 1, i + 1):
                self._gate(j, t, out)
            for j in range(prev + 1, i + 1):
                self._cue(j, t, out)

    def _gate(self, i: int, t: float, out: list):
        st = self.p.steps[i]
        if self._anc is None:
            owners = [st]
        else:  # gate mode 'dag': the verify lists of step i and of its transitive DAG predecessors
            owners = [s for s in self.p.steps if s.id == st.id or s.id in self._anc[st.id]]
        for ow in owners:
            for vid in ow.verify:
                v = self.p.step(vid)
                if self.p.max_severity(vid) < self.pol.ask_min_severity:
                    continue
                vs = self.s[vid]
                for chk in v.checks():
                    if chk in vs.ok or chk in vs.bad or chk in vs.asked:
                        continue
                    if chk == "wells" and v.wells and vs.wells_ok >= self.pol.well_evidence_frac * v.wells["n"]:
                        continue
                    if chk == "step" and vs.seen:
                        continue
                    vs.asked.add(chk)
                    msg = f"Before '{st.name}': I could not confirm {self._what(v, chk)}. Please check."
                    ev = dict(check=chk, gate=st.id)
                    if ow.id != st.id:
                        ev["via"] = ow.id
                    if chk == "step" and self.opts.step_ask_defer_s:
                        self._hold(t, vid, msg, ev)
                    else:
                        self._emit(out, t, "ASK", "unverified", vid, msg, **ev)

    def _hold(self, t: float, vid: str, msg: str, ev: dict):
        d = float(self.opts.step_ask_defer_s)
        ev = dict(ev, gate_t=t, deferred_s=d, trigger_channel=self._chan)
        self._held.append((t + d, self._seq, vid, msg, ev))
        self._seq += 1
        self.deferral["held"] += 1

    def _flush(self, t: float, out: list):
        """Emit every held ASK due at or before t (at its due time) unless its step was recognised or confirmed."""
        if not self._held:
            return
        due = sorted(h for h in self._held if h[0] <= t)
        if not due:
            return
        self._held = [h for h in self._held if h[0] > t]
        for d, _, vid, msg, ev in due:
            vs = self.s[vid]
            if vs.seen or "step" in vs.ok:
                self.deferral["dropped"] += 1
                continue
            self.deferral["emitted"] += 1
            self._emit(out, d, "ASK", "unverified", vid, msg, **ev)

    @staticmethod
    def _what(v, chk):
        return {"object": f"the {v.object.get('label', 'item')} for '{v.name}'" if v.object else v.name,
                "value": f"the {v.value['kind']} for '{v.name}'" if v.value else v.name,
                "wells": f"every well in '{v.name}'", "count": f"the count in '{v.name}'",
                "detail": f"{v.detail.get('what', 'the detail')} in '{v.name}'" if v.detail else v.name,
                "step": f"'{v.name}' was done"}[chk]

    def _cue(self, i: int, t: float, out: list):
        st = self.p.steps[i]
        ss = self.s[st.id]
        if ss.cued or self.p.max_severity(st.id) < self.pol.cue_min_severity:
            return
        ss.cued = True
        parts = []
        if st.object:
            parts.append(f"pick {st.object.get('label')}")
        if st.value:
            parts.append(f"set {st.value['kind']} {st.value['expected']:g}")
        if st.detail:
            parts.append(f"check {st.detail.get('what')}")
        if st.count:
            parts.append(f"expect {st.count['expected']} {st.count.get('what', '')}".strip())
        if parts:
            self._emit(out, t, "CUE", "info", st.id, f"{st.name}: " + "; ".join(parts))

    # ------------------------------------------------------------------ API
    def observe(self, o: Obs) -> list[Alert]:
        out: list[Alert] = []
        self._flush(o.t, out)  # held ASKs due by now come first (gate options; a no-op without them)
        if o.step not in self.s:
            return out
        self._chan = o.channel
        i = self.p.index(o.step)
        st, ss = self.p.steps[i], self.s[o.step]
        if o.kind == "step_start":
            self._start(i, o.t, out, explicit=True)
        elif o.kind == "step_seen":
            if self._implausible(i):
                return out  # implausible jump: ignore as a spurious recognition
            if self.pol.trust_sequence:
                for j in self._before(i):
                    sj = self.p.steps[j]
                    if (sj.required and not self.s[sj.id].seen and not self.s[sj.id].ok
                            and self.p.max_severity(sj.id) >= self.pol.ask_min_severity
                            and "sequence" not in self.s[sj.id].bad):
                        self.s[sj.id].bad.add("sequence")
                        self._emit(out, o.t, "ALERT", "sequence", sj.id,
                                   f"'{st.name}' started but '{sj.name}' was not seen", seen=o.step)
            ss.seen = True
            self.rec = max(self.rec, i)
            # unconfirmed: no _start, so no gate, cue or timer until a confirming signal (module docstring)
        elif o.kind == "object":
            exp = st.object.get("label") if st.object else None
            if exp is not None and o.data.get("label") != exp:
                ss.bad.add("object")
                self._emit(out, o.t, "ALERT", "wrong_object", st.id, f"Expected {exp}, saw {o.data.get('label')}",
                           expected=exp, seen=o.data.get("label"))
            elif exp is not None:
                ss.ok.add("object")
            self._start(i, o.t, out, explicit=False)
        elif o.kind == "value":
            v = st.value
            if v:
                if abs(o.data["value"] - v["expected"]) > v["tol"]:
                    ss.bad.add("value")
                    self._emit(out, o.t, "ALERT", "wrong_value", st.id,
                               f"{v['kind']} reads {o.data['value']:g}, expected {v['expected']:g}",
                               expected=v["expected"], seen=o.data["value"], channel=o.channel)
                else:
                    ss.ok.add("value")
            self._start(i, o.t, out, explicit=False)
        elif o.kind == "well":
            if o.data["well"] != o.data["expected"]:
                if self.pol.well_alerts:
                    ss.bad.add("wells")
                    self._emit(out, o.t, "ALERT", "wrong_well", st.id,
                               f"Dispensed into well {o.data['well']}, plate map says {o.data['expected']}",
                               **o.data)
            else:
                ss.wells_ok += 1
            self._start(i, o.t, out, explicit=False)
        elif o.kind == "zone_breach":
            self._emit(out, o.t, "ALERT", "aseptic", st.id, "Open vessel or hand left the cabinet", )
        elif o.kind == "count":
            exp = st.count["expected"] if st.count else None
            if exp is not None and o.data["n"] != exp:
                ss.bad.add("count")
                self._emit(out, o.t, "ALERT", "count", st.id, f"Counted {o.data['n']}, expected {exp}",
                           expected=exp, seen=o.data["n"])
            elif exp is not None:
                ss.ok.add("count")
            self._start(i, o.t, out, explicit=False)
        elif o.kind == "detail":
            if not o.data["ok"]:
                ss.bad.add("detail")
                self._emit(out, o.t, "ALERT", "detail", st.id, f"Check {st.detail.get('what')}")
            else:
                ss.ok.add("detail")
            self._start(i, o.t, out, explicit=False)
        return out

    def tick(self, t: float) -> list[Alert]:
        out: list[Alert] = []
        self._flush(t, out)  # held ASKs due by t (gate options; a no-op without them)
        for st in self.p.steps:
            ss = self.s[st.id]
            if st.timer and ss.started_t is not None and not ss.timer_warned and t >= ss.started_t + st.timer["warn_s"]:
                ss.timer_warned = True
                self._emit(out, t, "CUE", "timing", st.id,
                           f"{st.name}: {st.timer['max_s'] - st.timer['warn_s']:.0f} s left", )
        return out

    def confirm(self, step: str, t: float) -> list[Alert]:
        """The person confirmed that `step` was done (a tap or a spoken answer to a held prompt). Positive evidence for
        its 'step' check: a held step-only ASK about it is dropped and no later gate asks about it. Held ASKs due by t
        are emitted first. No simulator or replay feed calls this."""
        out: list[Alert] = []
        self._flush(t, out)
        if step in self.s:
            self.s[step].ok.add("step")
        return out

    def finish(self, t: float) -> list[Alert]:
        """The session ends at t (module docstring, "Gate options"): held ASKs are emitted (due by t at their due time,
        the rest at t), then, with end_gate, one ASK per required step never seen. Without options: []. Once only."""
        out: list[Alert] = []
        if self._finished:
            return out
        self._finished = True
        self._flush(t, out)
        for _, _, vid, msg, ev in sorted(self._held):
            vs = self.s[vid]
            if vs.seen or "step" in vs.ok:
                self.deferral["dropped"] += 1
                continue
            self.deferral["end_flush"] += 1
            self._emit(out, t, "ASK", "unverified", vid, msg, **dict(ev, end_flush=True))
        self._held = []
        if self.opts.end_gate:
            for st in self.p.steps:
                ss = self.s[st.id]
                if (not st.required or self.p.max_severity(st.id) < self.pol.ask_min_severity or ss.seen or ss.ok
                        or ss.bad or ss.wells_ok or ss.asked):
                    continue
                chk = st.checks()[0]
                ss.asked.add(chk)
                self._emit(out, t, "ASK", "unverified", st.id,
                           f"At the end: I did not see '{st.name}'. Please check it was done.", check=chk, gate="end")
        return out
