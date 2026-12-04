"""Messages between perception, the engine and the display.

Perception (real or simulated) emits Obs. The engine emits Alert. One clock, in seconds since the procedure started.
Every Obs carries the time the evidence was captured (`t_cap`) and the time it reached the engine (`t`), so the engine
can tell late evidence from current evidence.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import guard

# Obs kinds and their data fields
#   step_start  {}                          the person moved to this step (voice "next", foot switch, gesture)
#   step_seen   {}                          a recogniser saw this step's action happening
#   object      {label: str}                the item in hand, read from its label or barcode
#   value       {kind: str, value: float}   a set value (pipette volume, torque, mass) from OCR or a connected tool
#   well        {well: int, expected: int}  a dispense into a plate well; `expected` is the plate-map index
#   zone_breach {}                          an open vessel or a hand left the aseptic zone
#   count       {n: int}                    a counted quantity at the end of a step
#   detail      {ok: bool}                  a fine visual check
OBS_KINDS = ("step_start", "step_seen", "object", "value", "well", "zone_breach", "count", "detail")

# Alert levels
#   CUE   proactive information shown before or during a step (expected item, value, timer); never counted as a false alarm
#   ASK   "I could not confirm X - please check": cheap, counted per hour
#   ALERT "X looks wrong": the expensive one, counted as a false alarm if nothing was wrong
LEVELS = ("CUE", "ASK", "ALERT")


@dataclass
class Obs:
    t: float
    kind: str
    step: str
    data: dict = field(default_factory=dict)
    t_cap: float | None = None
    channel: str = ""
    conf: float = 1.0


@dataclass
class Alert:
    t: float
    level: str
    type: str  # sequence | wrong_object | wrong_value | wrong_well | timing | aseptic | count | detail | unverified | info
    step: str  # the step the alert is about (for an omission, the omitted step)
    message: str
    evidence: dict = field(default_factory=dict)

    def __post_init__(self):
        """Every Alert passes the safety guard (CYCLE.md rule 5, B-35): the engine, JSONL replay, the simulator and any
        display adapter all build Alerts, so none can carry a sign-off, an RII closure or an airworthiness judgement.
        A breaking message is replaced by a fixed neutral text (original in evidence["guard"]); strict mode
        (ARGLASSES_GUARD_STRICT=1) raises guard.GuardViolation. Looked up on the module so tests can patch it."""
        guard.enforce(self)

    def __setattr__(self, name, value):
        """A message set after construction (for example by a display adapter that shortens or prefixes text) passes
        the guard too. During __init__ `message` is set before `evidence`, so __post_init__ alone guards construction.
        guard.enforce writes with object.__setattr__, so this does not recurse. In strict mode the old message is
        restored before the GuardViolation propagates."""
        if name != "message" or "evidence" not in self.__dict__:
            object.__setattr__(self, name, value)
            return
        old = self.__dict__.get("message")
        object.__setattr__(self, name, value)
        try:
            guard.enforce(self)
        except guard.GuardViolation:
            object.__setattr__(self, name, old)
            raise
