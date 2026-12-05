# Cycle 5 rule questions (orchestrator, 2026-12-05)

Source: the cycle-4 item and side-lane reports (`cycles/c004/*.md`, results in `cycles/c004/results/`) and the
cycle-4 rule-review residuals (`cycles/c004/rule-review.md`, "Residuals for cycle-5 rule questions"). These are
questions a fixer left for a judge, ruling gaps that block a scheduled switch (P16-2), and open levers. Each goes
through `cycle/rulereview.workflow.js` (two red-team lenses and a judge) before the cycle-5 planner reads it.

**Baseline.** Judges and reviewers run privately on a frozen copy of commit `BASE_SHA` (the tree after every cycle-4
item and lane landed): `d=$(mktemp -d) && git -C /home/user/windshield-ARHUD archive BASE_SHA arglasses | tar -x -C $d`,
then work in `$d/arglasses` with `export ARGLASSES_OUT=$(mktemp -d)`. Never run on the shared working tree: the cycle-4
integrator is applying `eval/` patches there (they change no score). Report both tiers' score / claimed / evidence
before and after, from that copy.

## Ranked findings

| # | Finding | Evidence | Severity |
|---|---|---|---|
| 1 | A known-optimistic ASSUMED summand cannot be caught by any rule. LoFi `mass.head.carrier` is ASSUMED 8 g; the route-C CAD drawn in cycle 4 estimates the carrier, lid and two strap clips at 25.97 g (DRYRUN manifest). P1 bars a `build/` citation, so the drawing can neither raise nor lower the leaf, and the P13 residual (understating an ASSUMED summand pays +1.1 / +1.5) stays open. CYCLE.md Rule 4 forbids keeping a value the program knows is optimistic, but nothing checks it. | `cycles/c004/lofi-route-c-cad.md` issues 1-2; `build/lofi/cad/` manifest; `cycles/c004/rule-review/P13.md` residual; `designs/lofi/params.yaml` mass.head.carrier | major |
| 2 | P16-2 (the R-AI-7 replay switch, due in cycle 5 and no later than cycle 6) cannot be built as ruled: four questions are open. (a) Does item 2's "a design key the replay reads is missing" cover a step delay resolved by `perception.step_delay()` rule iii (an ASSUMED 15.5 s stand-in)? (b) Must a design with no voice or step channel carry those `DESIGN_KEYS` (today it is refused, and after the switch the scorer would stop)? (c) Which Missing Step before-commit field does item 8's paired guard compare (`by_f['0']`, `at_binding_f` or the design f)? (d) The replay file's design fingerprint covers params only, not code (`assistant/engine.py`, `assistant/sim/perception.py`, `assistant/procedure.py`, `assistant/procedures/`), so a code edit after `--score-json` leaves a stale value scored. Also (e): may `--fetch` run git operations inside the external corpus cache to pin the corpus commit (CaptainCook4D and EgoOops)? | `cycles/c004/replay-r-ai-7.md` issues 2-5; `cycles/c004/egooops-lab-replay.md` issue 5; `cycles/c004/rule-review/P16.md` items 2, 7, 8 | major |
| 3 | The headline can be written in oracle mode. After the P4b switch `run.STEP_TAG = 'live'` is scored, but `calc.metrics.sim_metric` reads `sim_<tier>.json` without checking its `step_tag`; an oracle-tagged file written to that name would score R-AI-4..8 with oracle attribution (the cycle-3 gap was about +2.6 / +2.8). | `cycles/c004/sim-p4b-switch-c4.md` issues ("Calc guard on the scored step tag") and Rule changes (2) | major |
| 4 | P14(a) latency fallback: a quoted or bool leaf under `latency.vlm` makes `Perception._lat('vlm')` fall back to 1000 ms, faster than honest LoFi 3516 ms and HiFi 1155 ms. The adopted P14(a) text says "existing 1000 ms fallback, unchanged", so the fix is an amendment. Exact patch: `self.lat_floor = {k: sum(float(l.v) for l in params.subtree(f"latency.{k}").values() if is_summand(l.v)) for k in ("fast", "vlm")}` and `base = self.lat.get(path) or max(1000.0, self.lat_floor.get(path, 0.0))`. | `cycles/c004/sim-p4b-switch-c4.md` problem table row "Engineering (minor)" and issue 1 | minor |
| 5 | Tuning on replay corpora. P16 item 7 forbids tuning engine or design constants to the CaptainCook4D recordings. EgoOops (cycle 4) and the engine-gate study now produce candidate windows (hold-until-use about 8-10 s; a report-window gate; a bounded deferral); EgoOops releases no participant id. No rule says how a window may be chosen from a corpus at all: a non-corpus source only, or a choice on one held-out half (odd/even video index per task) reported on the other, and how the half is fixed in advance. | `cycles/c004/egooops-lab-replay.md` (Rule 7 wording, follow-ups); `cycles/c004/engine-real-timeline-gates.md` issues 1-3 | minor |
| 6 | DRYRUN boundaries left to a ruling. (a) May an M4 compute-time record (engine decide-step time measured on the delivered Pi 5, but over replayed simulator sessions) lose DRYRUN? CYCLE.md says every file a replay writes begins DRYRUN. (b) Does a JSONL file whose header object carries `"DRYRUN": true` satisfy the first-line rule (the pilot export writes it that way)? | `cycles/c004/lofi-m1-m3-harness.md` issue 6; `cycles/c004/pilot-session-scorer.md` issue 1 | minor |
| 7 | Two grading readings left for a judge: (a) P13's text-only summed subtree: the cycle-4 grader applies P14(a)'s fail-loud reading (metric None, S.* = 0, lint ERROR) whenever a leaf exists, and the declared fallback only for an empty S; (b) the derived `f_still` alternative (0.5 -> 0.84 derived from the Wrench head-speed log-normal, a different task): may a constant derived from another task's distribution grade 0.5, when the report itself says the direction of the difference (reading vs whole task) is not established? It would raise sim_model_grade 0.267 -> 0.300 (LoFi +0.4, HiFi +0.3, evidence only). | `cycles/c004/grading-rules-c4.md` issue 6; `cycles/c004/sim-model-constants-c4.md` row 4, open question 1 | minor |
| 8 | Cycle-4 residuals not yet closed: a z87 data-spec src rewritten to lead with an unread URL, tags dropped, grades 1.0 (`sources._form_grade`; B-26); `units.yaml` `acquired: owned` is not cross-checked against bom.csv `owned`. | `cycles/c004/rule-review.md` residuals (P12) | minor |

## Proposed new requirements or rule changes

- **P17 (finding 1). Program estimates bound ASSUMED summands from below.** Option (a): a DRYRUN estimate computed by a
  program in the repository (first case: the `build/<tier>/cad/` manifest's per-part estimated mass) may never raise a
  grade or replace a src, but `calc.sources` ERRORs when an ASSUMED summand that the estimate covers is lower than the
  estimate, and the scorer uses max(leaf, estimate) for the value only (grade unchanged, 0). Option (b): a lint WARN
  plus an integrity red-team duty only. Say which leaves an estimate may cover (name them in the manifest: e.g.
  `covers: designs/lofi/params.yaml#mass.head.carrier`), how a lighter redesign lowers the bound (only by changing the
  drawing), and give the before/after for LoFi (the 8 g -> 25.97 g case moves R-WER-1) and HiFi (no manifest yet).
  Close or keep the P13 residual (understating an ASSUMED summand) with this rule.
- **P18 (finding 2). P16-2 preconditions.** Rule each of (a)-(e) with exact text: the DESIGN_KEYS scope (present
  channels only, or all), whether a rule-iii stand-in delay refuses the design or runs with a named stand-in, the one
  Missing Step field item 8 compares, a code fingerprint (which files, hashed how) written into `replay_<tier>.json`
  and checked by the scorer (stale = refuse after the switch, "replay not run" before it), and whether `--fetch` may
  check out the pinned commit inside the external cache. Give the P16-2 acceptance tests that follow.
- **P19 (finding 3). The scored simulator file states its mode.** `calc.metrics.sim_metric` returns (None, reason) for
  R-AI-4..8 unless `sim_<tier>.json` has `step_tag: live` and the background rate of `assistant/sim/model.yaml`;
  `eval/score.py` prints the step tag. Exact text, the test, and confirmation that honest scorecards are unchanged.
- **P20 (finding 4). P14(a) amendment: the latency fallback never undercuts the summable part.** Adopt, modify or reject
  the patch above, with the honest byte-identity check and a CRN probe showing the quoted-pad case no longer raises
  recall, before-commit or protected.
- **P21 (finding 5). Choosing constants from a replay corpus.** One rule for every replay corpus (CaptainCook4D,
  EgoOops, later ones): a constant may come from a non-corpus source, or be chosen on a half fixed before any run
  (stated split, e.g. odd/even video index per task, written into the corpus manifest) and reported only on the other
  half; a test that no design or engine file cites a corpus record; the Rule-changes entry it needs.
- **P22 (finding 6). DRYRUN boundaries.** (a) Whether an M4 record timed on the delivered unit over replayed sessions
  is a measurement (and if so, what its `backs:` may name: a compute-time leaf only, never an AI outcome); (b) whether a
  JSONL header field may stand for the first-line `DRYRUN` rule, or the export must write the line.
- **P23 (finding 7). Two grading readings.** (a) Confirm or replace the P13 text-only reading; (b) rule on the derived
  `f_still` alternative (keep ASSUMED, or derived at 0.5 with stated inputs), and the general case: a constant derived
  from a different task's measured distribution.
- **P24 (finding 8). Record-chain lint (B-26) and owned cross-check.** A mechanical check that a data-spec src leading
  with a URL is graded as read only if the URL's host is allowed and the record carries a read date; and an ERROR when
  `units.yaml` `acquired: owned` disagrees with the BOM line's `owned`. Before/after for both tiers.
