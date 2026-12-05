# Cycle 3 rule review: index and schedule

Date 2026-12-05. Source: the 11 proposals (P1-P11) in `cycles/c003/critique.md`. Each was reviewed by
`cycle/rulereview.workflow.js`: two read-only red-team lenses (gaming and integrity; goal fidelity and cost), then a judge
who re-ran every blocker and major claim in a private `ARGLASSES_OUT` and wrote `rule-review/<id>.md`. Machine-readable
verdicts are in `rule-review/verdicts_*.json`. **All 11 were adopted as modified**: every proposal as written had at least
one exploit or stall that the judge reproduced, and every adopted text closes it. Read the verdict file before you plan an
item from it; the owner item, files, tests and before/after numbers there are the acceptance.

## Verdicts

| Id | Decision | Adopted rule, in one line | Who implements it | Score effect (judge's private run) |
|---|---|---|---|---|
| P1 | adopt-modified | The build trigger is an orderable BOM (no lint error, no zero-graded or placeholder line, worst case within budget), not a score above 70. A triggered track gets a builder-slot item each cycle that lands code or CAD with hardware-free tests under `build/<track>/`. Dry runs are not measurements. | **Applied** by the orchestrator (CYCLE.md, plan/cycle workflows, run-cycle.md, pyproject testpaths `build`). Grader half (DRYRUN and content check in `_measured`) goes to the grader analyst item. | None. LoFi is build-triggered today ($970.15 worst case); HiFi is not (the $701 driver board is a proxy line). |
| P2 | adopt-modified | (a) `MEASURED:` is valid only as `measurements/<tier>/<file>.yaml#<id>` with readings, stat, method, instrument, unit_id on the BOM, date; one function `calc/sources.measurement()`. (b) Integration leaves (latency, motion-to-photon, head mass, power, ASR noise) are capped at 0.75 until measured. (c) An unscored demonstrated share (DEM). The proposed R-BLD-1 row is rejected. | Analyst `grader-measured-ladder`: `calc/sources.py`, `calc/metrics.py` (DEM), `calc/test_grading.py`, `designs/README.md`. | LoFi 65.5 -> 64.9 (evidence 53.7 -> 52.2%), HiFi 59.4 -> 59.0. Honest regression. |
| P3 | adopt-modified | Procedures are rule inputs: every change to the scored procedure set is a logged rule change with a private-sim before/after; world values cite a source or say ASSUMED; a procedure may not override a model.yaml constant; the audit diffs `assistant/procedures/`, `assistant/procedure.py`, `assistant/sim/`. | **Applied** by the orchestrator (CYCLE.md Rule 3, integrate and item workflows). Engineer `procedure-rule-guard`: `assistant/procedure.py` validate() and `assistant/tests/test_procedure_rules.py`. | None. The integrator logs the baseline (emptying all verify lists would cost LoFi 65.5 -> 63.2, HiFi 59.4 -> 55.3). |
| P4 | adopt-modified | P4a: the simulator also runs the two real SOPs; R-AI-4..8 score the worse of the two sets. P4b: a live, untagged step-attribution mode (`assistant/live/attribute.py`), no oracle step, real strings only; switched on as default one cycle after it lands. ASK compliance following precision stays with B-28. | P4a: engineer `scored-real-set` (`assistant/sim/run.py`, a one-line `calc/metrics.py` change, `assistant/tests/test_scored_set.py`, `assistant/procedures/real/README.md`). P4b: the critique #2 engineer item (`assistant/live/`, `assistant/sim/perception.py`, `assistant/tests/test_live_attribution.py`). | P4a: LoFi 65.5 -> 65.0, HiFi 59.4 -> 58.2. P4b at 0.5 background reads/min (reviewer run): LoFi 60.9, HiFi 53.4. |
| P5 | adopt-modified | R-SAF-1 stays one hard row; z87 needs grade >= 0.5 and must cite the marking of a protector that is a head-worn BOM line. A wear gate (`calc/weargate.py`) is a zero-weight status line read from user-only records in `build/<tier>/safety/`. | **Applied** (Rule 5 sentence, reserved paths). Analyst: `calc/metrics.py` z87 check, `calc/weargate.py`, `calc/test_weargate.py`; a ~5-line `render()` change in `eval/score.py` goes to the integrator. | Honest designs unchanged. An ASSUMED or standard-text z87 src now hard-fails. |
| P6 | adopt-modified | R-AI-3 (offline) drops from LoFi (weight 0, target null) and stays a HiFi requirement; an unscored egress-off report; a test keeps `ai.offline_capable` honest. R-DAT-1 deferred, R-REC-1 rejected. | Engineer `offline-honesty`: new `assistant/sim/egress.py`, `assistant/tests/test_egress_off.py`. The R-AI-3 line goes to whichever item owns `requirements/requirements.yaml`. | LoFi 65.5 / 92.1 -> 65.5 / 92.0. With egress off, LoFi before-commit falls 0.717 -> 0.551 (below the 0.6 target): a user decision (B-53). |
| P7 | adopt-modified | Wear: an R-WER-1a eyewear-borne mass row, R-WER-4 re-donning time and R-WER-5 fog/heat, scored only from valid measurement records; carriers must be priced head-worn parts. | The `calc/metrics.py` analyst, after P2's `measurement()` exists (defer P7 whole otherwise). | Honest: LoFi 65.5 -> 63.0, HiFi 59.6 -> 58.5. Honest regression and history break. |
| P8 | adopt-modified | No new row: R-SNS-4 (step confirm in noise) generalises so a priced, mechanical, off-head confirm input can meet it; targets from the simulator's setting noise (85 / 95 dBA); voice judged by the simulator's +6 dB rule; device performance earns evidence only from a glove log. | The analyst that owns `requirements.yaml` and `calc/` (new `calc/confirm.py`, `calc/test_confirm.py`); dependants: engineer (perception, engine), designer-lofi (asr_limit_snr_db and a switch, $29.85 headroom), designer-hifi (+6 dB re-derivation). | Text alone: LoFi 65.1, HiFi 58.2 (honest). With a priced switch on LoFi: 65.9. |
| P9 | adopt-modified | Net benefit over an unaided wearer is reported (break-even complacency per error mode over a sweep of self-detection rates), never scored; no point value of s or c enters any scored file. WL-1 wrong_well_mm (c* = 0) becomes a design backlog item. | Engineer `net-benefit-report`: new `assistant/sim/net_benefit.py`, `assistant/tests/test_net_benefit.py`. | 0.0 in both tiers. |
| P10 | adopt-modified | R-BUD-1 stays parts-only at pre-tax market price; an unscored landed line (shipping, tax, tools); bom.csv gets a `kind` column (part, shipping, tool); a connected tool counts only with a matching priced part line. **User question:** does the budget include shipping, sales tax, or site-owned instruments? | The `calc/metrics.py` analyst (`calc/params.py`, `calc/metrics.py`, `calc/sources.py`, new `calc/test_budget.py`, `designs/README.md`, a requirements.yaml comment). | Unchanged. Landed: LoFi about $1,012 to $1,027, HiFi $10,123 plus shipping. If the user says tax counts, both tiers hard-fail today. |
| P11 | adopt-modified | Grading hygiene: (a) exact declared read sets per metric, checked both ways by a recording-proxy test, so unread leaves earn nothing; (b) a structural connected-tool predicate (priced BOM line, range covering a procedure value, live interface); (c) `derived:` and `UNVERIFIED:` srcs must name an input (grade 0.5 with a warning until `STRICT_DERIVED` is flipped). | Analyst `grading-hygiene`: `calc/metrics.py`, `calc/sources.py`, `calc/test_grading.py`, new `calc/test_read_sets.py`, new `assistant/sim/reads.py`, `designs/README.md`. The `eval/score.py` import change goes to the integrator. | (a) LoFi 65.5 -> 64.6 (51.6%), HiFi 59.6 -> 59.3 (47.9%). Strict (c) later: HiFi about 55.6 until B-44 re-cites. |

## Applied by the orchestrator before cycle 3 planning

- `CYCLE.md`: "Build readiness" (P1) replaces the score trigger; "Dry runs are not measurements" (P1); Rule 3 gains
  "Procedures are rule inputs" (P3); Rule 5 reserves `build/lofi/safety/` and `build/hifi/safety/` (P5).
- `cycle/plan.workflow.js`: reads `cycles/cNNN/rule-review/*.md`; reserved prefixes include the two safety paths;
  `args.build_tracks` adds the builder slot to the lenses and the merger, sorts builder-slot items ahead of the clash
  filter, and throws when a triggered track has no builder item, reserved side lane or waiver line.
- `cycle/cycle.workflow.js` and `cycle/run-cycle.md` forward `build_tracks`; `pyproject.toml` testpaths include `build`.
- `cycle/integrate.workflow.js`: the audit diffs `assistant/sim/`, `assistant/procedures/` and `assistant/procedure.py`.
- `cycle/item.workflow.js`: the integrity lens checks procedure-set changes and MEASURED citations.

The cycle-3 integrator logs all of this under "Rule changes" (no score effect from the text itself).

## Schedule (Rule 1: one owner per file per cycle)

Six of the verdicts name "the analyst that owns `calc/metrics.py`". One item cannot carry all of them, so they are split
by file and spread over two cycles. Items must not depend on each other inside a cycle.

**Cycle 3**
1. **Builder slot, LoFi** (P1, critique #3): builder `lofi-gateway-runtime`, owning `build/lofi/runtime/`,
   `build/lofi/bringup/`, `build/lofi/tests/` (never `build/lofi/safety/`). Required: `build_tracks: ["lofi"]`.
2. **Grader analyst** (P2 a and b, P11 c, P1's DRYRUN check): `calc/sources.py`, `calc/test_grading.py`,
   `designs/README.md` (src forms and the MEASURED form). Lands `measurement()`, which P5, P7 and B-25 use later.
3. **Metrics analyst** (P11 a and b, P10, P5's z87 check and wear gate, P6's R-AI-3 line): `calc/metrics.py`,
   `calc/params.py`, `calc/weargate.py`, new `calc/test_read_sets.py`, `calc/test_weargate.py`, `calc/test_budget.py`,
   new `assistant/sim/reads.py`, `requirements/requirements.yaml`. It must not edit `calc/sources.py` (item 2 owns it);
   where P10's tool lint belongs in sources.py, it goes to the backlog for cycle 4.
4. **Engineers with new files only**: P6 `assistant/sim/egress.py`, P9 `assistant/sim/net_benefit.py`, P3
   `assistant/procedure.py` validate(). They can be one engineer item (`rule-reports`) or ride with others.
5. **Live attribution** (P4b, critique #2): `assistant/live/`, `assistant/sim/perception.py`,
   `assistant/tests/test_live_attribution.py`. Default stays oracle this cycle.
6. Designer and research items from the critique (#4 B-8 off the protector via B-57, #12 HiFi registration software, #9
   a glove-friendly confirm switch on LoFi within the $29.85 headroom) as the planner ranks them.

**Cycle 4**: P4a (`assistant/sim/run.py`, plus the one-line metrics change), P7 and P8 (requirements.yaml and calc after
`measurement()` exists), P2 c (DEM), P10's lint half, the `STRICT_DERIVED` flip once B-44 and B-57 re-cite, and the
P4b default switch.

**`eval/` edits** (P5 `render()` wear-gate line, P11 evidence import, P2 DEM line): `eval/` is reserved for the
integrator, so items give the exact patch in their report and the integrator applies it with the Rule-changes entry.

## For the user (through B-53 and STATE.md)

- **P10:** does the $1,000 / $10,000 budget include (a) shipping, (b) sales tax, (c) site-owned instruments left unpriced?
- **P6:** with all cloud traffic off (a site that forbids egress), LoFi's simulated before-commit catch rate falls from
  0.717 to 0.551. Is cloud egress allowed at the sites the LoFi kit is meant for?
- **P5:** the wear gate opens only on records the user adds (marking read, fit checks, site acceptance under
  29 CFR 1910.132(d)(2)).
