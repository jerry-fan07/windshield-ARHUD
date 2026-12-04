"""Ground truth: what the person actually did in one run of a procedure, with injected errors."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ..procedure import ErrorMode, Procedure


@dataclass
class TrueStep:
    id: str
    start: float
    end: float
    performed: bool = True
    object_label: str | None = None
    value: float | None = None
    wells: list[tuple[int, int]] = field(default_factory=list)  # (actual, expected) per dispense
    count: int | None = None
    detail_ok: bool = True
    breaches: list[float] = field(default_factory=list)


@dataclass
class Injected:
    err: ErrorMode
    t: float  # when the error happened
    deadline: float  # last moment a catch still counts as before the commit point


@dataclass
class Trace:
    proc: Procedure
    steps: list[TrueStep]  # in the order performed
    injected: list[Injected]
    duration: float

    def by_id(self, sid: str) -> TrueStep:
        return next(s for s in self.steps if s.id == sid)


def commit_grace(dur: float) -> float:
    """Time after a commit step starts before its irreversible action happens (ASSUMED: a quarter of the step, <= 5 s)."""
    return min(5.0, 0.25 * dur)


def make_trace(proc: Procedure, rng: np.random.Generator, inject: list[ErrorMode]) -> Trace:
    errs = {e.step: e for e in inject}
    order = [s.id for s in proc.steps]
    for e in inject:
        if e.type == "wrong_order":
            i = order.index(e.step)
            if i + 1 < len(order):
                order[i], order[i + 1] = order[i + 1], order[i]
    t = 0.0
    steps: list[TrueStep] = []
    for sid in order:
        st = proc.step(sid)
        e = errs.get(sid)
        dur = float(rng.uniform(*st.dur_s))
        if e and e.type == "timing":
            dur = st.timer["max_s"] * 1.4
        if e and e.type == "omission":
            dur = 0.5  # the person moves on without doing it
        ts = TrueStep(sid, t, t + dur, performed=not (e and e.type == "omission"))
        if st.object:
            ts.object_label = st.object["label"] if not (e and e.type == "wrong_object") else \
                st.object.get("lookalike", "WRONG " + st.object["label"])
        if st.value:
            v = st.value["expected"]
            if e and e.type == "wrong_value":
                v = st.value.get("wrong", v * 10 if v < 50 else v * 0.5)
            ts.value = float(v)
        if st.wells:
            n = st.wells["n"]
            bad = int(rng.integers(n)) if (e and e.type == "wrong_well") else -1
            ts.wells = [((w + 1) % n if w == bad else w, w) for w in range(n)]
        if st.count:
            ts.count = st.count["expected"] - (1 if (e and e.type == "count") else 0)
        if st.detail:
            ts.detail_ok = not (e and e.type == "detail")
        if e and e.type == "aseptic":
            ts.breaches = [float(rng.uniform(t + 0.2 * dur, t + 0.8 * dur))]
        steps.append(ts)
        t += dur
    trace = Trace(proc, steps, [], t)
    for e in inject:
        s = trace.by_id(e.step)
        if e.commit == "self_end":
            deadline = s.end
        else:
            c = trace.by_id(e.commit)
            deadline = c.start + commit_grace(c.end - c.start)
        when = {"aseptic": s.breaches[0] if s.breaches else s.start}.get(e.type, s.start)
        if e.type == "timing":
            deadline = s.start + proc.step(e.step).timer["max_s"]
        trace.injected.append(Injected(e, when, deadline))
    return trace
