"""Exact read set of the simulated metrics R-AI-4..8 (cycles/c003/rule-review/P11.md (a); replaces SIM_INPUTS).

The simulator (assistant/sim/run.py) reads a design's params.yaml through sim/perception.py (Perception, step_delay,
tool_ranges), run.policy_for and engine.Policy. SIM_READS lists every params path that code reads, once, and what the
code does when a design omits the path. calc/metrics.py grades the simulated rows by the mean leaf grade over this set
(half of their evidence grade; the other half is assistant/sim/model.yaml), and the scorecard evidence % takes the
union of this set and the calc metrics' sets. A leaf outside every set changes neither score nor evidence:
`python3 -m calc.metrics` lists them.

Fallbacks (the second field), from calc.metrics:
  LIT(x)     the code substitutes the literal x: an omitted path enters at grade 0, like a bare number written in the
             design (a string literal stays out, as a string leaf with no src does)
  MODEL(k)   the code falls back to assistant/sim/model.yaml key k: the omitted path takes that leaf's grade
  DATA       ai.channels.step.delay_s only: step_delay() falls back to the psr_delay_s spec of the record that
             ai.channels.step.recall cites (that spec's check() grade), else to the STORM-PSR stand-in, which
             step_delay() itself marks ASSUMED (grade 0)
  NONE       no substitute (the branch is skipped): an omitted path enters nothing
  LABEL      read only to label the sim output (a tool's ref_id or name): declared, never graded
Guards (the third field): CHANNEL(name) = the code reads the path only when the design has ai.channels.<name>.
Paths under connected_tools[*] expand per entry, and <kind> per kind the entry lists.

calc/test_read_sets.py wraps Params and the ai.channels, ai.policy and connected_tools dicts in recording proxies, runs
one fixed-seed episode of every procedure for both tiers, and fails on a path read but not declared here, or declared
here but read in neither tier. Change this list together with the code.
"""
from __future__ import annotations

from dataclasses import MISSING, fields

from calc.metrics import CHANNEL, DATA, LABEL, LIT, MODEL, NONE

from ..engine import Policy

_CH = [
    # (channel, key, fallback): every ai.channels.<name>.<key> sim/perception.py reads, with its default there
    ("text", "association_err", MODEL("assoc_err")),  # self.ch["text"].get("association_err", ASSOC_ERR)
    ("voice", "compliance", LIT(0.85)),
    ("step", "recall", LIT(0.7)),  # also read by step_delay() for its src (rule ii)
    ("step", "path", LIT("vlm")),
    ("step", "fp_per_min", LIT(0.05)),
    ("step", "delay_s", DATA),  # step_delay() rule (i); (ii)-(iii) otherwise
    ("tool", "p", LIT(0.98)),
    ("well", "sigma_mm", LIT(2.5)),
    ("well", "frames", LIT(3)),
    ("zone", "recall", LIT(0.6)),
    ("zone", "fp_per_min", LIT(0.02)),
    ("count", "min_px", LIT(15)),
    ("count", "fp", LIT(0.03)),
    ("detail", "min_px", LIT(12)),
    ("detail", "fp", LIT(0.02)),
]


def _policy_reads():
    """ai.policy.k_confirm (perception.py, default 2) and every engine.Policy field (run.policy_for copies the design's
    value; the engine reads the field, so an omitted field is the dataclass default, a literal)."""
    out = [("ai.policy.k_confirm", LIT(2), None)]
    for f in fields(Policy):
        default = f.default if f.default is not MISSING else None
        out.append((f"ai.policy.{f.name}", LIT(default) if default is not None else NONE, None))
    return out


SIM_READS: list[tuple] = [
    # camera: calc.metrics.camera_ppd() (None -> `or 0.0`), min focus (None -> 1e9 mm), exposure (`or 10.0`)
    ("camera.res_h_px", LIT(0.0), None),
    ("camera.hfov_deg", LIT(0.0), None),
    ("camera.min_focus_mm", LIT(1e9), None),
    ("camera.exposure_ms", LIT(10.0), None),
    # path latencies: summed subtrees (an empty one -> `or 1000.0`)
    ("latency.fast.*", LIT(1000.0), None),
    ("latency.vlm.*", LIT(1000.0), None),
    # ASR limit: None -> model.yaml asr_ok_over_spec for every setting
    ("audio.asr_noise_dba", MODEL("asr_ok_over_spec"), None),
    # ai.channels.text.frames is read for every object and value event, with or without a text channel (default 5)
    ("ai.channels.text.frames", LIT(5), None),
    *[(f"ai.channels.{c}.{k}", fb, CHANNEL(c)) for c, k, fb in _CH],
    *_policy_reads(),
    # live step attribution (P4b 6): assistant/sim/live_run.matcher_for reads the design's label matcher; a design
    # that declares none gets data/live-attribution.yaml#live-attributor-policy.matcher_default (exact)
    ("ai.policy.label_matcher", LIT("exact"), None),
    # connected tools: tool_ranges() and Perception.tool_kinds
    ("connected_tools[*].kinds", NONE, None),
    ("connected_tools[*].range", NONE, None),
    ("connected_tools[*].range.<kind>", NONE, None),
    ("connected_tools[*].ref_id", LABEL, None),
    ("connected_tools[*].name", LABEL, None),
]
