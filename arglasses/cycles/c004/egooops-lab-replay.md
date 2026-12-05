# Cycle 4 item egooops-lab-replay: Second real-timeline corpus with real mistakes in a lab-like domain: EgoOops replay, self-corrected wrong grasps and false ASKs (B-81 EgoOops part)

## Summary

The item adds an EgoOops replay (B-81, EgoOops part). It is unscored, marked DRYRUN, and has no score effect.

- **Module.** `assistant/replay/egooops.py` replays the unchanged engine on EgoOops's real step timelines.
  - Corpus: CC BY-SA 4.0, commit `ec0746d4dd71efad43437235a6e04ebf6f1ccf8e`, cached outside the repository.
  - It fails closed on a cache inside the repository, on any other commit, and on a sha256 that differs from the embedded manifest.
  - It runs an oracle feed and a design feed per tier, read through `perception.py` at seed 7.
- **Report.** `assistant/replay/EGOOOPS.md` gives:
  - false ASKs/h with Garwood and video-bootstrap intervals;
  - class visibility;
  - self-corrected wrong grasps;
  - chemistry rows separately;
  - a per-step comparison with CaptainCook4D in P16 item 1's form.
- **Data record.** `data/egooops-corpus.yaml` holds the corpus counts and derived rates.

**Corpus counts.** 50 videos, 538 segments, 95 mistake segments, classes 20/24/7/11/21/12. These equal the item spec, the paper's Table 2 and Table 3, and the supplement's Table 9 (Undefined 35, Missing 12).

**Fixer pass.** All three lenses refuted the same claim: that a run on the shared working tree gives identical tables. The LoFi rows hold only at code state 1eccb8a. lofi rev 1.3 now declares `ai.channels.step.delay_s 4.07`.

The fixer applied these changes:
- Qualified every LoFi figure by code state.
- Replaced the unconditional sentence about CaptainCook4D comparability with a run-time check, `cc4d_comparable`. It works without git.
- Added the main mechanism behind the design feed's false ASKs, a gate-timing split:
  - HiFi: 238 of 286 "after done" false ASKs come before the step's delayed report arrives.
  - LoFi: 59 of 150 do; the other 91 are recall misses.
- Made Table B two bounds: 0 by construction to 48 of 95.
- Added P16's literal reading next to the P16-like one.
- Fixed the sources and wording the lenses flagged.
- Added two guards: a no-tuning test and the gate-timing test.

### Key numbers

The committed EGOOOPS.md is at git archive 1eccb8a with this item's files overlaid. False ASKs/h below are per hour of annotated span.

**Oracle**
- 2.90/h [Garwood 1.74, 4.52].
- 19 ASKs, all "early" (the step was done right later).

**Design feed**

| Measure | LoFi | HiFi |
|---|---|---|
| False ASKs/h, all | 24.69 [21.03, 28.80] | 45.87 [40.83, 51.36] |
| False ASKs/h, chemistry | 41.48 | 70.20 |
| fp_per_min 0 | 45.87 | 47.24 |

Mechanism:
- The gap from a step segment's end to the next one's start is median 2.26 s, p90 8.60 s.
- The report delay plus path latency is 15.5 + 3.5 s (LoFi) and 20.4 + 0.4 s (HiFi), longer than most gaps. So the next step's gate opens before the report arrives.
- With delay and latency set to 0 (diagnostic only, never a value to set), false ASKs fall to 15.70/h (LoFi) and 9.75/h (HiFi).
- HiFi asks more than LoFi because of report delay, not recall.

**Comparison with CaptainCook4D**
- Like for like (linear list L, 8c8aeea designs): CaptainCook4D gives LoFi 13.53 and HiFi 30.57 false ASKs/h, against EgoOops 24.69 and 45.87.
- EgoOops runs 76.7 step segments per annotated hour, 3.7 times the program's 20.78 steps/h. So raw ASKs/h, including the all-ASK rates of 27.58 and 53.19, are not comparable with R-AI-7's targets of 10 and 5.
- In P16's per-step form:

| Reading | LoFi | HiFi |
|---|---|---|
| EgoOops, P16-like | 15.60 | 16.07 |
| EgoOops, P16 literal | 16.14 | 16.61 |
| CaptainCook4D (P16, 8c8aeea; same inputs, checked) | 13.89 | 11.50 |

**Class visibility**
- 0 of 95 mistake segments are visible to step gates if a recogniser reports wrongly done steps. This is by construction, not a count.
- 48 of 95 are visible if it never recognises them.
- Of the 12 skipped instructions, 10 are gate-visible. All 10 are asked by the oracle and by HiFi; LoFi asks 6.

**Self-corrected wrong grasps (class 1)**
- Rate: 3.66/h [2.34, 5.44], or 3.51 per video-hour. These are not natural base rates, because half the recordings hold staged mistakes.
- Share of wrong-object events: 0.545 [Wilson 0.401, 0.683], about half; chemistry 0.733 [0.480, 0.891].
- Duration: median 3.69 s, p90 7.83 s, each good to about 1 s. 0.875 are released within 8 s.

**On the current shared tree** (lofi rev 1.3 delay 4.07 s), LoFi becomes:
- design 24.23/h [20.61, 28.30], chemistry 40.84, fp 0 43.89;
- P16-like 14.93, literal 15.40;
- report pending 56 of 147.

HiFi and oracle rows are unchanged. The integrator must regenerate EGOOOPS.md at the integrated tree (Issues left 1).

## Files

- `/home/user/windshield-ARHUD/arglasses/assistant/replay/egooops.py` (module; fixer: gate-timing split, design_nodelay diagnostic, Table B bounds, P16 literal reading, `cc4d_comparable`, text and citation fixes)
- `/home/user/windshield-ARHUD/arglasses/assistant/replay/EGOOOPS.md` (DRYRUN results, regenerated on git archive 1eccb8a + the item files after the fixer pass)
- `/home/user/windshield-ARHUD/arglasses/assistant/tests/test_replay_egooops.py` (27 tests; 4 added by the fixer)
- `/home/user/windshield-ARHUD/arglasses/data/egooops-corpus.yaml` (record `egooops-corpus-counts`; fixer: src and notes fixes)
- `/home/user/windshield-ARHUD/arglasses/cycles/c004/egooops-lab-replay.md` (this report)

## Claims

The verdict columns give each lens's verdict (sources / engineering / integrity). "C" means confirmed, "R" refuted, "U" unverifiable.

| Claim | Source | Sources | Engineering | Integrity | Fix |
|---|---|---|---|---|---|
| Pinned commit ec0746d is the head of main on 2026-12-05, committed 2025-12-27; meta/ unchanged since e8016e6 (2024-10-04) | `git ls-remote https://github.com/Y-Haneji/EgoOops-annotations`; clone log; MANIFEST sha256 | C | C | C | none |
| 50 videos, 538 segments, 95 mistake segments, classes 20/24/7/11/21/12; equal to paper Tables 2 and 3 | https://raw.githubusercontent.com/Y-Haneji/EgoOops-annotations/ec0746d4dd71efad43437235a6e04ebf6f1ccf8e/meta/metadata.json; PAPER#page=4, #page=5 | C | C | C | none |
| 35 segments have instruction -1 (24 class 1, 7 class 2, 2 class 3, 2 class 5) = supplement Undefined-step 35 | metadata.json; SUPPLEMENT#page=4 Table 9 | C | C | C | none |
| 12 of 460 (video, instruction) pairs have no segment = supplement Missing 12 | derived: metadata.json; SUPPLEMENT#page=4 Table 9 | C | C | C | none |
| CONFLICT: the README files blacklight under IR, but its counts equal the paper's CM rows | README.md at ec0746d; PAPER#page=4, #page=5 | C | C | C | blacklight_paper_task src: added the paper's page-3 CM text and supplement Table 9 per task (blacklight 9/1 = CM, ion 6/2 = IR) |
| Rates use 6.562 h of annotated span; the paper's 6.8 h counts whole videos; Table 2 averages give 6.833 h | derived: metadata.json; PAPER#page=2, #page=4 | C | C | C | none |
| Oracle false ASKs 2.90/h [1.74, 4.52], 19 ASKs all early; chemistry 2.55/h | EGOOOPS.md Table A (1eccb8a snapshot) | C | C | C | none (reproduced again after the fixer pass) |
| Design false ASKs LoFi 24.69/h [21.03, 28.80] (chem 41.48, share 0.404); HiFi 45.87/h [40.83, 51.36] (chem 70.20, share 0.751) | EGOOOPS.md Table A | C (at 1eccb8a) | C (at 1eccb8a) | C (at 1eccb8a) | LoFi qualified "at 1eccb8a"; shared tree gives 24.23 [20.61, 28.30], chem 40.84, share 0.397; regenerate at integration |
| fp_per_min 0: LoFi 45.87/h, HiFi 47.24/h; spurious recognitions lower ASKs | EGOOOPS.md Table A; P16.md item 1 | C | C | C | LoFi at 1eccb8a (43.89 on the shared tree) |
| All ASKs/h LoFi 27.58, HiFi 53.19 against R-AI-7 targets 10/5 (ASSUMED) | EGOOOPS.md Table A; requirements/requirements.yaml R-AI-7 | C | C (pace caveat) | C (pace caveat) | Table A text now says the raw rate is at EgoOops's pace (76.7 step segments/h, 3.7x the program's 20.78 steps/h) and not comparable with the targets without P16's per-step form; this report states the P16-form values instead |
| 0 of 95 mistake segments visible to step gates; 44 need an object check, 32 technique/value | EGOOOPS.md Table B; engine.py `Engine._gate` | C | U (0 is a constant, not a count) | C (by construction) | Table B gives two bounds: 0 by construction (recall independent of correctness, as the design feed) to 48 (a wrongly done step never recognised, never done right, a later instruction performed). Object 44 is now marked "(of which 24 self-corrected mispicks need no catch)". Caveat added. |
| Of 12 skipped instructions 10 gate-visible; asked oracle 10/10, LoFi 6/10, HiFi 10/10 | EGOOOPS.md, text after Table B | C | C | C | none |
| Mispicks 3.66/h [2.34, 5.44] (3.51 per video-hour); share 0.545 [0.401, 0.683]; median 3.69 s, p90 7.83 s (nearest rank 8.13) | data/egooops-corpus.yaml; EGOOOPS.md Table C | C | C | C | per-hour specs' src carry the staging caveat; Table C text gives the ±1 s precision and the absent boundary agreement; "mostly" replaced by "about half" with Wilson intervals |
| Chemistry mispicks 7.02/h [3.50, 12.56], share 0.733 [0.480, 0.891], median 2.84 s, p90 7.13 s | EGOOOPS.md Table C | C | C | C | staging caveat on the per-hour specs |
| Released within 8 s 0.875; within 10 s 0.958 (n 24) | EGOOOPS.md Table C note | C | C | C | none |
| P16 form: EgoOops LoFi 15.60 (chem 15.41), HiFi 16.07 (chem 16.13); CC4D 13.89 [13.38, 14.32], 11.50 [11.07, 11.89] | EGOOOPS.md comparison; cycles/c004/rule-review/P16.md | C (definitions differ from P16's) | C | C | Table has a "Reading" column: P16-like (false ASKs / correctly done pairs) and P16 literal (all ASKs / performed pairs: LoFi 16.14, HiFi 16.61 at 1eccb8a) |
| R = 20.78 steps/h (66 steps, 11432.5 s) | egooops.program_step_rate(); P16.md line 11 | C | C | C | none |
| designs/, engine.py, sim/ identical 8c8aeea to 1eccb8a | `git diff 8c8aeea 1eccb8a -- ...` (empty) | C | C | C | the comparability is now checked at run time: `cc4d_comparable` compares code sha256, design channels, policies and R against 8c8aeea's |
| A run on the shared working tree gives identical tables apart from the code-state line | worker's diff of two generated files | R | R | R | Withdrawn. lofi rev 1.3 declared `delay_s 4.07` after the file was written; LoFi rows differ (values above) |
| Four participants; 5 of 10 recordings per task staged, planned in advance; no participant ids | PAPER#page=3, #page=4; SUPPLEMENT#page=2 Sec. 7.4 | C | C (citation) | C | "planned in advance" now cites SUPPLEMENT#page=2, Sec. 7.4 too; the data record's intentional_recordings src adds it |
| Seated desk tasks; CM under a blacklight; IR on metal plates with tweezers | SUPPLEMENT#page=2; PAPER#page=3, #page=4 | C | C | C | none |
| CC4D design feeds 20-31 false ASKs/h (DAG bounds), 27.0-33.9 linear (README and RESULTS.md at ee48086) | assistant/replay/RESULTS.md as committed at 1eccb8a (code state ee48086) | C (cycle-3 values; citation inexact) | C (citation inexact) | C | Comparison text now gives both states: cycle 3 (RESULTS.md at 1eccb8a, Table 1, code state ee48086) and cycle 4 (README.md at 1eccb8a, "Design rows after the cycle-3 design items": LoFi L 13.53 / D 9.13 / D-own 7.78; HiFi 30.57 / 26.92 / 26.06). Like for like: L |
| SETTING lab_bench 60 dBA ASSUMED; LoFi delay a STORM-PSR stand-in | procedure.py SETTINGS; perception.py step_delay | C (at 1eccb8a) | C (at 1eccb8a) | C (at 1eccb8a) | Method text now says "the design's report delay (perception.step_delay), its source in the list below"; the source line is generated per run |
| Camera HX-A500 30 fps; tIoU 88.8; kappa 86.8; annotator B redid one video per task | PAPER#page=3, #page=4; SUPPLEMENT#page=3 | C | C | C | agreement_tiou_pct src adds "ignoring undefined (-1) segments ... one-second steps" (SUPPLEMENT#page=3, Sec. 8.1, 7.6) |
| Open question: the CVF page range conflicts (2711-2721 vs 2690-2700) | CVF HTML BibTeX; PDF printed page numbers | R | n/a | n/a | Notes say pp. 2711-2721 (CVF BibTeX at the HTML page and the PDF's printed pages 2711-2715); the README BibTeX is wrong; open question dropped |

New claims made by the fixer. Each was reproduced on the 1eccb8a snapshot and the regenerated EGOOOPS.md contains it.

| Claim | Source |
|---|---|
| False "after done" ASKs whose true recognition arrives after the ASK (report pending): LoFi 59 of 150, HiFi 238 of 286. Never truly recognised: 91 and 48. Counting the early ASKs too, the engineering lens's 64/162 and 251/301 reproduce exactly. | EGOOOPS.md Table A2; egooops.score_video |
| Gap from a step segment's end to the next one's start: median 2.26 s, p90 8.60 s, under 20 s for 0.978 of 453 pairs. Chemistry: median 2.01 s, p90 7.50 s. | EGOOOPS.md text after Table A2; egooops.gap_stats |
| Diagnostic with report delay and path latency set to 0: LoFi 103 false ASKs (15.70/h), HiFi 64 (9.75/h). | EGOOOPS.md Table A2 ("design, report delay 0 (diagnostic)") |
| Upper bound of gate visibility: 48 of 95. By class: Object 16, Accident 7, Way 19, Others 6. Three never-right segments have no later instruction performed, so the engineering lens's bound of 51 drops to 48. | EGOOOPS.md Table B; egooops.class_table |
| P16 literal reading: LoFi 16.14/h (348 / 448 x 20.78), HiFi 16.61/h (358 / 448 x 20.78). | EGOOOPS.md comparison table |
| On the shared tree, `cc4d_comparable` lists engine.py, captaincook.py, perception.py, run.py, procedure.py and "designs/lofi: delay_s 15.5 -> 4.07" as changed since 8c8aeea, and marks the CaptainCook4D rows "NOT this code state". On the snapshot it reports "equal". | scratch runs (Checks) |

## Rule changes

None to requirement targets, weights, zeros, or to simulator model constants. No design or engine value changes.

What the item adds:
- New unscored files under `assistant/replay/` (CYCLE.md Rule 3(4)): `egooops.py` and `EGOOOPS.md`. Both are DRYRUN and have no score effect.
- One dataset record in `data/egooops-corpus.yaml` (counts and derived rates) that no design reads.
- The fixer's `design_nodelay` sensitivity. It is a diagnostic inside the unscored replay.

Any later use of these numbers to set an engine or design value needs its own Rule-changes entry. As P16 item 7 requires for CaptainCook4D, that value also needs either a non-EgoOops source or a choice made on one held-out half of the videos, reported only on the other half. EgoOops releases no participant id, so the split is odd/even video index within each task. This wording is now in EGOOOPS.md, in the module docstring and in the data record notes. A test enforces part of it: no file under designs/ or assistant/sim/, and not assistant/engine.py, may cite `egooops-corpus`.

## Fixes made

1. **Refuted claim (all three lenses).** The claim that the shared tree gives identical tables is withdrawn.
   - EGOOOPS.md was regenerated on `git archive` 1eccb8a with the item files overlaid. Its code-state line reads "git 1eccb8a (git archive HEAD) + egooops-lab-replay files after the cycle-4 fixer pass".
   - The shared-tree LoFi values are given above, and regeneration at integration is Issues left 1.
2. **CaptainCook4D comparability is checked, not asserted** (engineering, major; integrity, major).
   - New in `egooops.py`: `CC4D_P16_STATE`, `CC4D_P16_CODE` (sha256 at 8c8aeea of engine.py, captaincook.py, perception.py, run.py and procedure.py), `CC4D_P16_DESIGN`, `CC4D_P16_POLICY`, `CC4D_P16_R`, and `cc4d_comparable()`.
   - The comparison text and the CaptainCook4D table rows now say "equal to this code state" or "NOT this code state: <what changed>". It uses no git, because a git-diff check would always print "not checked" in a `git archive` snapshot, which is where the brief says to measure.
3. **Gate-timing split** (engineering, major).
   - `score_video(v, alerts, obs)` counts `false_done_pending`. `summarize` sums it. `gap_stats` gives the step-gap distribution, as `counts.gap_next_s`.
   - New sensitivity `design_nodelay`, a diagnostic.
   - Table A2 has the columns "of which report pending" and "of which never truly recognised". The paragraph after it sets the gaps against each tier's delay plus latency.
   - Test: `test_false_asks_split_into_report_pending_and_never_recognised`.
4. **Table B** (engineering and integrity, minor).
   - The header now says "Visible (recall independent of correctness; by construction)".
   - New column "Visible if a wrongly done step is never recognised" (`visible_if_unrecognised`: never right, and a later instruction performed; total 48).
   - "Check needed" is marked as a judgement; the object count carries "(of which 24 self-corrected mispicks need no catch)".
   - Caveat "0 by construction to 48 of 95". The fixture test covers the new column.
5. **P16 form definitions** (sources and engineering, minor).
   - `p16_form` returns a P16-like reading and a literal one (all ASKs / performed (video, step) pairs).
   - The table has a Reading column. `score_video` counts `performed_steps`.
   - Test: `test_p16_form_gives_both_readings`.
6. **CaptainCook4D comparison text** (sources, engineering and integrity, minor).
   - Gives cycle-3 and cycle-4 L / D / D-own values with exact citations: RESULTS.md as committed at 1eccb8a, Table 1, code state ee48086; README.md at 1eccb8a, "Design rows after the cycle-3 design items".
   - Names CaptainCook4D's L as the like-for-like figure.
7. **R-AI-7 pace** (engineering and integrity, minor). The Table A preamble states EgoOops's pace (76.7 step segments/h, 3.7x the program's) and refers the reader to the per-step form.
8. **Mispick share and staging** (engineering and integrity, minor).
   - The "Read as alerts" sentence carries the Wilson intervals and "about half; neither interval excludes values below 0.5".
   - Class 0 includes uses of the wrong number of objects (PAPER#page=3).
   - The unsourced "less affected" judgement is replaced by "biased in either direction; the supplement does not list the staged classes".
   - "Planned in advance" cites SUPPLEMENT#page=2, Sec. 7.4.
9. **Staging caveat on per-hour rate specs** (integrity, minor). Applied to the src of mispick_per_h, mispick_per_video_h, chemistry_mispick_per_h, chemistry_mispick_per_video_h and other_mispick_per_h. Values and tags are unchanged.
10. **Mispick boundary precision** (sources, minor).
    - The agreement_tiou_pct src says tIoU ignored undefined segments (SUPPLEMENT#page=3, Sec. 8.1) and that the tool stepped one second at a time (Sec. 7.6).
    - The Table C text says durations are good to about 1 s and that mispick boundaries carry no published agreement.
11. **Page range** (sources, refuted open question). The notes give pp. 2711-2721 (CVF BibTeX at the HTML page; PDF printed pages 2711-2715); the README's 2690-2700 is wrong. The open question is dropped.
12. **blacklight CONFLICT src** (sources and engineering, minor). Adds the paper's page-3 CM sentence and supplement Table 9 per task.
13. **No-tuning wording** (integrity, minor). P16 item 7's two conditions are written out in the docstring, EGOOOPS.md and the data notes.
14. **No-tuning guard** (engineering, minor). `test_no_design_or_engine_value_cites_the_egooops_record`.
15. **Accident wording** (sources, minor). CLASS_INFO[3] now gives the source's examples: "drop copper plates on the table" (SUPPLEMENT Fig. 10c, #page=4) and "accidentally cutting off cardboard" (#page=1).
16. **Design-feed delay wording** (all lenses, as part of the staleness fix). The Method text no longer hard-codes "published average delay ... ASSUMED". It names `perception.step_delay` and points to the generated per-tier source line.
17. **cc4d_comparable test.** `test_cc4d_comparability_is_checked_not_asserted` uses synthetic files.

## Rejected review points

- **Engineering's upper bound of 51 for Table B: corrected, not adopted.** A never-right segment is seen by a gate only when a later instruction is performed. In the linear chain, step i is verified only by step i+1's gate (`Engine._gate`, called from `_start`). Three never-right segments have no later instruction performed, so the bound is 48 (Object 16, Accident 7, Way 19, Others 6), not 51.
- **Engineering's "HiFi 251/301, LoFi 64/162" as the report-delay share: refined, not adopted.** Both counts reproduce exactly. But they include "false early" ASKs (an order deviation, where the step is done right later), whose recognition naturally comes after the ASK whatever the delay. The report-delay effect is the "after done" subset: HiFi 238 of 286, LoFi 59 of 150. Table A2 reports that split.
- **Engineering's optional guard test (EGOOOPS.md channel rows must equal `eo.channels(t)`): deferred.**
  - The committed file must hold the frozen 1eccb8a state (side-lane notes: measure on a `git archive` snapshot). On today's shared tree the LoFi delay is 4.07 against the committed 15.5, so the guard would fail the full suite now, in a test this item owns.
  - It belongs with the regeneration at integration (Issues left 1 and 4). `cc4d_comparable` already prints in the file whether its inputs match.
- **Engineering's `_inputs_equal` via `git diff --quiet 8c8aeea -- ...`: replaced by a fingerprint check.** In the recommended workflow (a `git archive` of the integration commit) there is no .git, so the git version would always print "equality not checked". `cc4d_comparable` hashes the code files and compares the resolved design channels, policies and R. It works in both trees, as the snapshot run ("equal") and the shared-tree run (6 differences listed) show.
- **Integrity's replacement text for the comparison sentence: superseded.** It proposed "regenerate them at this file's code state before comparing tiers". The checked note says the same thing when the inputs differ, and says "equal" when they match.
- **Integrity: "44 object overstates the catchable object errors (20)".** Accepted in substance (the qualifier was added). But the column is "check needed to see it", and the 24 mispicks do need an object check to be seen at all, so 44 stays, qualified.

## Checks

| Command | Result |
|---|---|
| `python3 -m pytest -q assistant/tests/test_replay_egooops.py` (shared tree) | 27 passed. The real-cache data-record test ran; it was not skipped. |
| `python3 -m pytest -q` (shared tree, full suite, started 07:11 UTC after the fixer's code changes) | 1304 passed, 1 skipped, 0 failed (25 min under concurrent load). The worker's one cross-item failure, `test_p16_the_scorer_never_reads_results_md`, no longer occurs. |
| `git archive HEAD` (1eccb8a) + the 4 item files: `pytest -q assistant/tests/test_replay_egooops.py assistant/tests/test_replay_captaincook.py` | 1 failed, 45 passed. The failure is HEAD's `test_replay_captaincook.py::test_nothing_is_imported_or_executed_from_the_corpus_path` on `import hashlib` in egooops.py: the integration-order dependency (Issues left 2). All 27 egooops tests pass. |
| `python3 -m calc.sources` | 0 source errors; 1 warning (assistant/sim/model.yaml inject_p, not an item file); 749 data records |
| `yaml.safe_load data/egooops-corpus.yaml` | ok |
| Snapshot: `ARGLASSES_OUT=<scratch> python3 -m assistant.replay.egooops --tier both --results <scratch>/EGOOOPS.md --code-state "git 1eccb8a (git archive HEAD) + egooops-lab-replay files after the cycle-4 fixer pass"` | wrote egooops_lofi.json, egooops_hifi.json and EGOOOPS.md, all starting with DRYRUN and naming ec0746d. The comparability note says "equal". The EGOOOPS.md was copied into the repository. |
| Snapshot, fresh cache: `ARGLASSES_CACHE=$(mktemp -d) ... --fetch --tier both` | clone at ec0746d4dd71efad43437235a6e04ebf6f1ccf8e; three DRYRUN outputs. EGOOOPS.md is identical to the committed one after the header lines. |
| Shared tree (scratch outputs): `python3 -m assistant.replay.egooops --tier both --results <scratch>` | LoFi design 24.23/h [20.61, 28.30], chemistry 40.84, fp 0 43.89, all ASKs/h 27.13, P16-like 14.93, literal 15.40, report pending 56/147. HiFi and oracle unchanged. The comparability note lists engine.py, captaincook.py, perception.py, run.py, procedure.py and the lofi delay_s 15.5 -> 4.07 as changed. |
| Leak check (`python3 -I`, against the cache) | 0 of 50 video ids and 0 of 129 annotation strings of 12+ characters in the 4 item files |
| `git log` at the end of the pass | HEAD moved from 1eccb8a to 65b92c3 during the pass. The WIP snapshot d810b6b, made by someone else, includes this item's files; the fixer made no commit. EGOOOPS.md stays labelled with the frozen 1eccb8a state it was generated on. |
| Private sim/score check | Not run: no design, simulator model or engine file changed (this item is unscored replay evidence). Score effect: none. |

## Issues left

1. **Regenerate EGOOOPS.md at the integrated code state (integrator).**
   - The committed file is at 1eccb8a. lofi rev 1.3 (`delay_s 4.07`) and the engine item change the LoFi rows and the CaptainCook4D comparability.
   - Run on a `git archive` of the integration commit: `ARGLASSES_OUT=$(mktemp -d) python3 -m assistant.replay.egooops --tier both --code-state "git <integration sha>"`. Commit the regenerated `assistant/replay/EGOOOPS.md` and log numbers from it, not from this report.
   - Acceptance:
     - the header names the integration sha;
     - the channel table equals `eo.channels(t)`;
     - the comparison note reads "equal", or lists the differences and marks the CaptainCook4D rows "NOT this code state";
     - the item's tests pass.
2. **Integration-order dependency.**
   - HEAD's `assistant/tests/test_replay_captaincook.py::test_nothing_is_imported_or_executed_from_the_corpus_path` applies the strict allowlist, which lacks `hashlib`, to every `*.py` in `assistant/replay/`. egooops.py needs `hashlib` for the sha256 manifest the spec requires.
   - replay-r-ai-7's working-tree version of that test allows it. Land this item with or after that test change. If replay-r-ai-7 is held back, its owner adds `"hashlib"` to `allowed_top` first.
   - Acceptance: on a `git archive` of the integration commit, `python3 -m pytest -q assistant/tests/test_replay_captaincook.py assistant/tests/test_replay_egooops.py` reports 0 failed.
3. **Cross-item test interaction to recheck at integration.**
   - The worker saw `test_replay_captaincook.py::test_p16_the_scorer_never_reads_results_md` (replay-r-ai-7) fail because `calc/test_grading.py` (grading-rules-c4) contained the string "RESULTS.md".
   - It passes on today's shared tree (Checks), and it does not scan this item's files.
   - Acceptance: `python3 -m pytest -q` on the integrated tree reports 0 failed.
4. **Staleness guard after regeneration.**
   - Once item 1 lands, add to `assistant/tests/test_replay_egooops.py` a test that parses the "| lofi |" and "| hifi |" rows of EGOOOPS.md's channel table and asserts they equal `eo.channels(t)`: p_next, recall and fp_per_min to 0.001; delay_s to 0.1 s; lat_s to 0.001 s.
   - Acceptance: changing `ai.channels.step.delay_s` in a design without regenerating EGOOOPS.md fails the test.
5. **`--fetch` pinning (needs a ruling).**
   - `--fetch` clones the default branch. If upstream main moves past ec0746d, every fresh run fails closed until the cache is pinned by hand.
   - If the ruling allows git operations inside the external cache, fetch the pinned sha and detach to it there, never in the program repository.
   - Acceptance: a test with a fake clone at another commit ends at ec0746d, or is refused with a clear message.

## Follow-ups

- **Report delay vs gate timing (cycle 5).**
  - The main driver of design-feed false ASKs on real timelines is a step gate that opens on the next step's voice "next" before the predecessor's delayed report can arrive. Gaps: median 2.26 s against a delay of 15.5 to 20.4 s.
  - Candidates are an engine gate that waits a report window before asking about a step-only predecessor, or a recogniser with a shorter delay.
  - Choose any window from a non-EgoOops source, or on one half of the videos (odd/even index per task) per P16 item 7. Give it its own Rule-changes entry with simulator before/after and P16's CaptainCook4D value and Missing Step before-commit.
  - Acceptance: EgoOops "report pending" false ASKs fall on the held-out half, while skipped-step asks stay at 10/10 for HiFi.
- **Near-miss term in the simulator.**
  - Model self-corrected wrong grasps as non-errors that a pick-time wrong_object check would flag. Source the term as a ratio to the simulator's own sourced wrong-object rate (class 1 : class 0 = 24 : 20, `mispick_share_frac` 0.545 [0.401, 0.683]).
  - Do not use `mispick_per_h` as a base rate: half the recordings hold staged mistakes.
  - Acceptance: its own Rule-changes entry; `calc.sources` 0 errors; the no-tuning guard test is updated in the same entry; a private ARGLASSES_OUT run reports the change in false wrong_object ALERTs.
- **Hold-until-use deferral for wrong_object ALERTs.**
  - Window around the grasp-to-release p90 (7.83 s, good to about 1 s; 0.875 released within 8 s).
  - Needs its own Rule-changes entry and a held-out odd/even video split (P16 item 7), since no participant id is released.
  - Acceptance: the deferral constant is sourced to the data record with the split stated, and a test shows the ALERT still fires before the commit point.
- **Recogniser study on wrongly executed steps.** Settles Table B's 0-to-48 bound. Acceptance: a sourced recall for wrongly executed steps, and EGOOOPS.md gives one visibility count in place of the bound.
- **DAG or non-strict-order gate on EgoOops** (`assistant/replay/dag_gate.py`, from another item). Acceptance: the oracle's 19 early false ASKs fall, while skipped-step asks stay at 10/10; reported in EGOOOPS.md.
- **Seed-spread study.** Acceptance: EGOOOPS.md gains a seed-interval column (seeds 1-20) for false ASKs/h per tier.

## Open questions

- **Video lengths and frame rate** are not in the annotations repository, so rates are per hour of annotated span. The video download host, www.lsta.media.kyoto-u.ac.jp, would verify the true durations.
- **Participant ids**, and which 5 of 10 recordings per task are staged, are not released. The supplement (#page=2) says each participant did every task 2 or 4 times. The project page (y-haneji.github.io) or the authors would allow a participant bootstrap and natural-only rates.
- **Two-line captions:** the meaning of the 3 two-line captions in metadata.json is not documented in the README.
- **Kappa scale:** the paper prints Cohen's kappa as 86.8, so the record stores it x100. The paper does not say whether it is a percentage.
- **Fetch pinning ruling** (Issues left 5): the BRIEF's `git checkout` ban is about the program repository. Does it also cover git operations inside the external corpus cache?
