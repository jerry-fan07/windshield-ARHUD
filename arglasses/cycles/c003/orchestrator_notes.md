# Cycle 3 orchestrator notes (for the integrator and the audit)

1. **Rule changes applied before planning.** See `cycles/c003/rule-review.md`, section "Applied by the orchestrator".
   Log each under "Rule changes" in `cycles/cycle-003.md` with its verdict file (P1, P3, P5 text; no score effect).
   Base commit for the cycle-3 audit diff is recorded in `cycles/c003/runs.json` as `base_ref`.
2. **LoFi is build-triggered** (P1 judge, `rule-review/P1.md`): BOM lint clean, no zero-graded or placeholder line,
   worst case $970.15 <= $1,000 under the cycle-2 order-safety ruling. HiFi is not (the $701 driver-board proxy line).
   Record the trigger, today's date and the worst case in STATE.md "Build status". The planner ran with
   `build_tracks: ["lofi"]`.
3. **P3 baseline.** The procedure set at the cycle-3 base commit is the baseline, not reviewed values: every severity,
   rate, `dur_s` and sensing geometry is ASSUMED; `verify` lists are cycle-0 authoring. Log it once.
4. **eval/ patches.** Items may hand you exact patches for `eval/score.py` (P5 wear-gate status line, P11 evidence
   import, P2 DEM line). Apply them with the item's Rule-changes entry and rerun the scorer; never take an eval/ edit
   from an item directly.
5. **User questions** to copy into B-53 and STATE.md: P10 budget scope (shipping, sales tax, site-owned instruments);
   P6 cloud egress at LoFi sites (egress-off before-commit 0.551 < 0.6 target); P5 wear-gate records are user-only.
6. **eval/test_sources.py will need the integrator** (rule-reports, issue left 5): `test_url_and_placeholders` asserts
   the old 0.5 grade for a src form that P11(c) in grader-measured-ladder now grades 0. That test is in eval/, which no
   item owns; update it to the adopted P11(c) grades as part of the Rule-changes entry, never by weakening the grader.
7. **Run the unscored reports after the simulator** (rule-reports): `python3 -m assistant.sim.egress --runs 300
   --also-offsite voice` and `python3 -m assistant.sim.net_benefit` after `assistant.sim.run`; the scorecard must be
   unchanged by them. STATE.md B-53 line: LoFi with egress off misses R-AI-4/5/8 (0.695 / 0.566 / 0.609 at 300 runs;
   0.409 before-commit if the phone ASR is a cloud service).
8. **arglasses/build/ was git-ignored** by the repo-root `.gitignore` line `build/` (hifi-registration-sw, issue 1).
   The orchestrator added `!arglasses/build/` right after it on 2026-12-05; `__pycache__/` and `*.pyc` stay ignored.
   Builder files are now tracked; the audit should confirm `git status --short arglasses/build` shows no `.pyc`.
9. **Judge rulings owed before cycle 4 planning** (grading-hygiene): the fixer applied four interpretations marked
   "judge to confirm" (non-numeric summands, connected_tools leaves of uncounted entries at grade 0, later-in-cell BOM
   tags, the wear-gate hash excluding unit_usd and seen), and found a rule conflict: P5 condition 3 (MEASURED in the
   z87 chain must lie under build/<tier>/safety/) against P2(a) (MEASURED must be measurements/<tier>/...). The
   orchestrator will run these through `cycle/rulereview.workflow.js` after this integration. Until then STATE.md says
   no design may cite a MEASURED src in the safety.z87 chain. Log the four interpretations under Rule changes as
   "pending ruling". The 0.001-value pad lever (16 URL-sourced pads lift LoFi to 67.2) is open: B-46 value weighting.
10. **eval patches from grading-hygiene** are inline in `cycles/c003/grading-hygiene.md` (they replace the worker's
   two). Apply them with the eval/test_sources.py:9 fix from grader-measured-ladder; take numbers from your final run.
11. **Patches copied into the repo** (scratch space may be cleared): `cycles/c003/patches/eval_score.patch`,
   `eval_test_score.patch`, `eval_test_sources.patch` (grading-hygiene's three eval patches; check each against the
   inline text in `cycles/c003/grading-hygiene.md` before applying) and `p4b-live-switch.patch` (live-step-attribution's
   cycle-4 switch; do NOT apply it this cycle: it is the pre-approved P4b switch for the cycle-4 owner of run.py and
   model.yaml, and gives LoFi 63.0 -> 60.4, HiFi 61.0 -> 58.2 on today's tree).
12. **sim-live-constants is cut down** (Rule 7): 1 of 4 constants re-sourced, patch proposed for cycle 4; log it so
   and link the three remainders (in_view_display and assoc_err to B-50, cue_lead_frac to B-31).
13. **LoFi rev 1.2 integrator rulings** (lofi-rev1-2 report, questions Q4, Q6, Q9 and B-57(6)): BOM $952.44, worst case
   $984.27 under the cycle-2 same-SKU named-seller rule, but $1,001.26 if seller-unknown listings count (Q6). Rule on
   Q6 explicitly because the P1 build trigger depends on it: the trigger condition (b) uses the cycle-2 order-safety
   ruling (named US sellers), so state whether LoFi stays build-triggered and record it in STATE.md "Build status".
   Also rule Q4 (does R-SAF-4 cover the protector), Q9 (a maker's published maximum backing a reseller line at grade
   1.0) and the B-57(6) count, and record each in the cycle log under "Integrator rulings".
