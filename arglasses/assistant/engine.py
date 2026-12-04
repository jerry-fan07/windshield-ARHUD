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
  IndustReal Eq. 5 counts an earlier report as a false positive), too late to gate on; no delay is published for VLM
  step recognisers, so the LoFi delay is the STORM-PSR stand-in (sim/perception.py). Cost: a run whose gate step has
  no voice "next" and no check evidence opens that gate at the next confirmed step instead, or never if none follows.
  Count and detail readings confirm a position like object, value and well readings: each is read from the work of
  that step (the simulator emits them only for a performed step), unlike a recognition, which can be spurious anywhere.
  With `trust_sequence` on, an unconfirmed recognition still raises sequence ALERTs at once: trusting the sequence
  means trusting single recognitions, and each spurious one that matches no error is a false alarm.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .events import Alert, Obs
from .procedure import Procedure


@dataclass
class Policy:
    trust_sequence: bool = False  # alert on out-of-order step recognitions
    max_jump: int = 3  # recognitions further ahead than this are treated as spurious
    ask_min_severity: int = 2  # gate checks ask only about steps with a failure mode at least this severe
    cue_min_severity: int = 2
    well_alerts: bool = True  # plate-map mismatch alerts (turn off when well localisation is too noisy)
    well_evidence_frac: float = 0.9  # share of wells confirmed for a wells step to count as verified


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
    def __init__(self, proc: Procedure, policy: Policy | None = None):
        self.p = proc
        self.pol = policy or Policy()
        self.s = {st.id: StepState() for st in proc.steps}
        self.cur = -1  # index of the furthest step with confirmed evidence of having started (see module docstring)
        self.rec = -1  # index of the furthest step recognised (step_seen); used only by the max_jump filter
        self.alerts: list[Alert] = []

    # ------------------------------------------------------------------ helpers
    def _emit(self, out, t, level, typ, step, msg, **ev):
        a = Alert(t, level, typ, step, msg, ev)
        out.append(a)
        self.alerts.append(a)

    def _start(self, i: int, t: float, out: list, explicit: bool):
        """Confirmed evidence that step i is under way: explicit = the person said so (voice/switch), else a check read
        from the work (object, value, well, count, detail). Never called for a step recognition (module docstring)."""
        st = self.p.steps[i]
        ss = self.s[st.id]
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
        for vid in st.verify:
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
                self._emit(out, t, "ASK", "unverified", vid, f"Before '{st.name}': I could not confirm "
                           f"{self._what(v, chk)}. Please check.", check=chk, gate=st.id)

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
        if o.step not in self.s:
            return out
        i = self.p.index(o.step)
        st, ss = self.p.steps[i], self.s[o.step]
        if o.kind == "step_start":
            self._start(i, o.t, out, explicit=True)
        elif o.kind == "step_seen":
            if i > max(self.cur, self.rec) + self.pol.max_jump:
                return out  # implausible jump: ignore as a spurious recognition
            if self.pol.trust_sequence:
                for j in range(i):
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
        for st in self.p.steps:
            ss = self.s[st.id]
            if st.timer and ss.started_t is not None and not ss.timer_warned and t >= ss.started_t + st.timer["warn_s"]:
                ss.timer_warned = True
                self._emit(out, t, "CUE", "timing", st.id,
                           f"{st.name}: {st.timer['max_s'] - st.timer['warn_s']:.0f} s left", )
        return out
