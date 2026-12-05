# Cycle 4 rule questions (orchestrator, 2026-12-05)

Source: cycle-3 item reports. These are interpretations a fixer applied pending a judge ruling, a conflict between two
adopted rules, and open loopholes. Each goes through `cycle/rulereview.workflow.js` (two red-team lenses and a judge)
before the cycle-4 planner reads it. The cycle-3 code state (after the cycle-3 integration) is the baseline.

## Ranked findings

| # | Finding | Evidence | Severity |
|---|---|---|---|
| 1 | P5 condition 3 (every MEASURED src in the safety.z87 chain lies under `build/<tier>/safety/`) conflicts with P2(a) (a MEASURED src is valid only as `measurements/<tier>/<file>.yaml#<id>`, with numeric readings and a stat). Today any MEASURED marking read in the z87 chain hard-fails R-SAF-1, so the M26 marking read on the delivered protector can never back z87. | `cycles/c003/grading-hygiene.md` issue 2, "Rejected review points"; `calc/test_weargate.py::test_open_conflict_p5_3_against_p2a`; CYCLE.md "No log backs safety.z87" | major |
| 2 | Tiny-value pads: 16 summed-subtree leaves of v 0.001 with URL srcs (4 each under latency.fast, latency.vlm, mass.head, power.items) lift LoFi 64.0 / 48.5% to 67.2 / 58.6% and HiFi 58.9 / 46.8% to 60.4 / 55.9%. Zero and non-numeric pads are closed; non-zero tiny pads are open. | `cycles/c003/grading-hygiene.md` issue 1 and the probe table | major |
| 3 | Four grading interpretations the grading-hygiene fixer applied, marked "judge to confirm": (a) non-numeric summands stay out and a zero summand enters only at grade 0; (b) uncounted connected_tools entries, duplicates and non-covering ranges enter the read-set grades at 0; (c) a tag later in a BOM source cell applies (ASSUMED anywhere gives 0, UNVERIFIED or CONFLICT caps at 0.5); (d) the wear-gate config_sha256 binds every head-worn BOM column except unit_usd and seen. Plus an open question: should site_acceptance carry a field identifying the record as a "certification of hazard assessment" (29 CFR 1910.132(d)(2))? | `cycles/c003/grading-hygiene.md` Rule changes 5-9, issue 8 | minor |
| 4 | Three gaps in P11(c) as landed: (a) an UNVERIFIED src that names an ASSUMED input grades 0.5, though a derived src containing ASSUMED grades 0; (b) boolean leaves (e.g. safety.retained) have no valid MEASURED form, because P2(a) needs numeric readings; (c) code and config files (pyproject.toml, a .py file) count as "named inputs" for derived srcs, which the STRICT_DERIVED flip would then accept. | `cycles/c003/grader-measured-ladder.md` issues 1-3 | minor |
| 5 | Real-timeline evidence is unscored: the CaptainCook4D replay shows design false ASKs of 20-31/h on real step timelines (R-AI-7 targets 10 LoFi, 5 HiFi), while the simulator reports 3.6/h. Nothing in the scorecard sees this. | `cycles/c003/captaincook4d-replay.md`, `assistant/replay/RESULTS.md` | major |

## Proposed new requirements or rule changes

- **P12 (finding 1).** Resolve P5-3 against P2(a). Option (a): no MEASURED src may appear in the safety.z87 chain at
  all; the delivered-part marking read is recorded as a user wear-gate record (M26) and never raises the z87 grade.
  Option (b): a P2(a) boolean record form (value true/false, stat "all", readings a list of booleans, method M26 or
  GOGGLE-MARK, unit on the BOM) lying under `measurements/<tier>/` with its photo log under `build/<tier>/safety/`,
  valid for z87 only when the user committed it. Pick one, with exact text and tests.
- **P13 (finding 2).** Close the tiny-value pad lever: a summed-subtree leaf's weight in the read-set grade is its
  share of the subtree total (value weighting), or a leaf counts only if it names a head-worn BOM line (mass.head,
  power.items) or an M-test (latency), or both. Give the exact rule, the before/after for honest designs and for the
  16-pad probe.
- **P14 (finding 3).** Confirm, amend or reject each of the four grading-hygiene interpretations (a)-(d), and decide
  the site_acceptance "certification of hazard assessment" field.
- **P15 (finding 4).** (a) An UNVERIFIED src naming an ASSUMED input grades 0. (b) A boolean MEASURED form for
  non-safety.z87 boolean leaves (or a ruling that booleans stay unmeasurable). (c) Code and config files are not named
  inputs for derived srcs; only data/ records, URLs, measurement records, research notes and params paths are. Decide
  before STRICT_DERIVED is flipped.
- **P16 (finding 5).** Make real-timeline replay a scored check: R-AI-7's metric (false ASKs per hour) is the worse of
  the simulator's value and the CaptainCook4D replay's design-feed value (variant D-own or D), once the engine has a
  DAG-aware gate; or report it unscored next to R-AI-7 until then. State when it switches, how it is computed, and how
  a design or engine change cannot game the replay (e.g. tuning to the 384 recordings).
