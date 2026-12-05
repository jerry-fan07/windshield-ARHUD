"""Procedures as machine-checkable task graphs (assistant/procedures/*.yaml).

A procedure is an ordered list of steps. A step may name what can be checked while it happens:
  object: the item that must be picked (label text, size of its smallest characters, whether it has a 2D barcode)
  value:  a set value read from a display or a connected tool (pipette volume, torque, mass) with a tolerance
  wells:  a plate-map step (each well dispense is checked against the map)
  timer:  a maximum duration with an early warning
  zone:   aseptic-zone monitoring (hands and open vessels relative to the cabinet)
  count:  an expected count at the end of the step (fasteners installed, tools returned)
  detail: a fine visual condition (gasket removed, cotter pin present, safety wire) with its feature size
A commit step lists in `verify` the earlier steps whose evidence must exist before it may start (its gate).

`errors` lists the known failure modes. The engine reads them only to decide which steps deserve a pre-cue and a
gate check. The simulator also uses them to inject errors.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ERROR_TYPES = ("omission", "wrong_order", "wrong_object", "wrong_value", "timing", "aseptic", "wrong_well", "count",
               "detail")
SETTINGS = {  # noise in dBA (ASSUMED, from use-cases.md)
    "lab_bench": {"noise_dba": 60},
    "bsc": {"noise_dba": 65},
    "hangar": {"noise_dba": 85},
    "ramp": {"noise_dba": 95},
}


@dataclass
class Step:
    id: str
    name: str
    dur_s: tuple[float, float]
    object: dict | None = None
    value: dict | None = None
    wells: dict | None = None
    timer: dict | None = None
    zone: bool = False
    count: dict | None = None
    detail: dict | None = None
    verify: list[str] = field(default_factory=list)
    required: bool = True

    def checks(self) -> list[str]:
        """Evidence kinds that verify this step was done right."""
        c = [k for k in ("object", "value", "wells", "count", "detail") if getattr(self, k)]
        return c or ["step"]


@dataclass
class ErrorMode:
    id: str
    type: str
    step: str
    commit: str  # step id whose start (+ grace) is the deadline, or "self_end"
    severity: int = 2
    rate: float = 0.02  # per run in real work (ASSUMED unless sourced)
    note: str = ""


@dataclass
class Procedure:
    id: str
    title: str
    setting: str
    steps: list[Step]
    errors: list[ErrorMode]
    source: str = ""

    def __post_init__(self):
        self._idx = {s.id: i for i, s in enumerate(self.steps)}

    def index(self, step_id: str) -> int:
        return self._idx[step_id]

    def step(self, step_id: str) -> Step:
        return self.steps[self._idx[step_id]]

    def errors_at(self, step_id: str) -> list[ErrorMode]:
        return [e for e in self.errors if e.step == step_id]

    def max_severity(self, step_id: str) -> int:
        return max((e.severity for e in self.errors_at(step_id)), default=0)

    @property
    def noise_dba(self) -> float:
        return SETTINGS[self.setting]["noise_dba"]


def _step(d: dict) -> Step:
    d = dict(d)
    d["dur_s"] = tuple(d["dur_s"])
    return Step(**d)


def load(path: str | Path) -> Procedure:
    d = yaml.safe_load(Path(path).read_text())
    p = Procedure(id=d["id"], title=d["title"], setting=d["setting"], source=d.get("source", ""),
                  steps=[_step(s) for s in d["steps"]], errors=[ErrorMode(**e) for e in d.get("errors", [])])
    validate(p)
    return p


def load_all() -> list[Procedure]:
    return [load(f) for f in sorted((HERE / "procedures").glob("*.yaml"))]


def validate(p: Procedure) -> None:
    ids = [s.id for s in p.steps]
    assert len(ids) == len(set(ids)), f"{p.id}: duplicate step ids"
    assert p.setting in SETTINGS, f"{p.id}: unknown setting {p.setting}"
    # CYCLE.md Rule 3 (3), cycles/c003/rule-review/P3.md: a procedure may not override a simulator model constant, so
    # no step check-dict key may be a top-level key of assistant/sim/model.yaml (e.g. value.in_view, which
    # sim/perception.py would read in place of in_view_display). The key set is read from model.yaml on every call.
    model_keys = set(yaml.load((HERE / "sim" / "model.yaml").read_text(),
                               Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {})
    for s in p.steps:
        for kind, chk in vars(s).items():
            if isinstance(chk, dict):
                bad = sorted(model_keys & set(chk))
                assert not bad, (f"{p.id}/{s.id}: {kind}.{', '.join(bad)} would override the assistant/sim/model.yaml "
                                 f"constant of that name (CYCLE.md Rule 3 (3))")
    for s in p.steps:
        assert s.dur_s[0] <= s.dur_s[1], f"{p.id}/{s.id}: dur_s"
        for v in s.verify:
            assert v in p._idx and p.index(v) < p.index(s.id), f"{p.id}/{s.id}: verify {v} must be an earlier step"
        if s.value:
            assert {"kind", "expected", "tol"} <= set(s.value), f"{p.id}/{s.id}: value needs kind/expected/tol"
        if s.timer:
            assert s.timer["warn_s"] < s.timer["max_s"], f"{p.id}/{s.id}: timer warn must precede max"
    for e in p.errors:
        assert e.type in ERROR_TYPES, f"{p.id}/{e.id}: type {e.type}"
        assert e.step in p._idx, f"{p.id}/{e.id}: step {e.step}"
        assert e.commit == "self_end" or (e.commit in p._idx and p.index(e.commit) > p.index(e.step)), \
            f"{p.id}/{e.id}: commit {e.commit} must be a later step or self_end"
        st = p.step(e.step)
        need = {"wrong_object": "object", "wrong_value": "value", "wrong_well": "wells", "timing": "timer",
                "count": "count", "detail": "detail"}.get(e.type)
        if need:
            assert getattr(st, need), f"{p.id}/{e.id}: {e.type} needs step.{need}"
        if e.type == "aseptic":
            assert st.zone, f"{p.id}/{e.id}: aseptic needs step.zone"
