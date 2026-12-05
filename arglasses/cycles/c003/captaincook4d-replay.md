# Cycle 3 item captaincook4d-replay: Replay the engine on CaptainCook4D's real step timelines and task graphs (first real-timeline evidence)

Side lane, engineer. Fixer report, 2026-12-05. Unscored: no row of `eval/` moves, nothing here may be cited as
`MEASURED:`, and `assistant/replay/RESULTS.md` starts with `DRYRUN`.

## Summary

The worker built `assistant/replay/captaincook.py`. It replays the unchanged engine on CaptainCook4D's 384 real
recordings (164 normal, 47.44 h of video; 220 error) and 24 task graphs, from a clone at `a8a920a` kept outside the
repository. The step-id mapping was corrected: `step_id` is a global index, so it is joined through
`step_idx_description.json` (a documented deviation from the spec). The oracle anchor reproduces the planner's
3.3 false ASKs/h: oracle D gives 3.31/h.

The three red-team lenses confirmed most numbers. They found four major problems, all of them fixed:

1. **Order Error recall counted coincidental ASKs.** 371 of the 790 Order tags break no DAG edge, and any ASK about a
   step, or at its gate, counted as a catch. Design D looked better than the oracle as a result (0.880 vs 0.587).
2. **Precision used the same windows.** The share of design-feed alerts that match a tag was inflated in the same
   way.
3. **Variant D took the person's true order from the ground truth.** On the design feed, a missed voice "next"
   opened unannounced steps' gates in their real order, so design-D recall and false ASKs are an upper bound only.
4. **Garwood/Wilson intervals were called complete.** They miss overdispersion and the fact that the normal
   recordings come from only 8 participants.

After the fixes, Order recall uses an edge-naming rule, with legal Order tags counted as misses, and a new variant
D-own gives the lower bound. RESULTS.md adds recording and participant bootstrap intervals, the gate-visible subsets
and the chance a gate asks anyway. Also added: a tie-rule sensitivity, a kitchen-noise sensitivity, a breakdown of the
92 Missing Step tags no gate can see, and the 610 of 2574 tags (0.237) that a DAG gate can see at all.

Headline at `ee48086`:

- **Oracle D** gives 3.31 false ASKs/h (participant bootstrap [2.18, 4.74]). Recall is 0.664 for Missing Step and
  0.496 for Order (0.936 of the 419 DAG-inverting Order tags).
- **Design feeds** ask 25-31/h (LoFi) and 20-23/h (HiFi), between D-own and D. Missing Step before-commit is about 0.50.
- **The design gates barely discriminate.** On the gate-visible Missing Step tags, design D-own asks about 0.75 of
  them. It also asks about 0.53 (LoFi) and 0.42 (HiFi) of the performed steps of normal recordings.

**Cross-item findings at HEAD `366204e`** (the design items' work in progress):

- HiFi rev 2's voice compliance of 0.95 raises HiFi false ASKs to 26.9/h.
- LoFi's step `fp_per_min` of 1.96 cuts LoFi false ASKs to 9.1/h. This is because spurious recognitions confirm
  predecessors, which is a modelling artefact, and they also hide omissions.

## Files

All under `/home/user/windshield-ARHUD/arglasses/`. They are owned by this item; no other file was touched.

- `assistant/replay/captaincook.py`. Changes:
  - Strict Order rule (`order_inversions`, `catches`) and the `legal` state.
  - `OwnGateEngine` and variant `D-own`.
  - `oracle_feed(tie=)`.
  - Required design reads, with UNVERIFIED tags added via `perception._record_spec`.
  - `channels(setting=)` and `LOUD_SETTING`.
  - `step_sequence()`, so a spurious recognition can name an omitted step.
  - `bootstrap_rate` and `dispersion`.
  - `missing_reach`.
  - The tag table: performed and gate-visible counts.
  - `fetch()` refuses a cache inside the repository.
  - `--allow-other-commit`: the results writer refuses any other corpus commit without it.
  - Rewritten `write_results`: Tables 1, 1b, 1c, 2, 3 and 4, G4, the anchor and the caveats.
- `assistant/replay/RESULTS.md`: regenerated on a private `git archive ee48086` copy with only this item's files
  overlaid. A second run is byte-identical.
- `assistant/replay/README.md`: rewritten to match. It adds a dated section on the design rows at HEAD `366204e`.
- `assistant/replay/__init__.py`: unchanged.
- `assistant/tests/test_replay_captaincook.py`: 14 tests become 19. New tests:
  - D-own vs D.
  - The strict Order rule.
  - The tie rule.
  - Bootstrap and dispersion.
  - Refusal of a non-pinned corpus.
  - The cache check against the repository root, plus the `fetch()` guard.
- `cycles/c003/captaincook4d-replay.md`: this report.

## Claims

Verdicts are listed as sources / engineering / integrity. C = confirmed, R = refuted, U = unverifiable. Numbers are
at `ee48086` unless stated.

| Claim | Source | Verdicts | Fix |
|---|---|---|---|
| Corpus commit `a8a920a3…`, committed 2024-08-06 and HEAD on 2026-12-05; error_annotations.json sha256 `52a9c304…cc53`, the same file as the data record | `git ls-remote`; sha256sum; `data/error-base-rates.yaml#mix-captaincook4d-error-tags` | C / C / C (integrity: "same file" rests on counts; the record holds no hash) | README now says "gives the same counts as"; the record cites `main` and holds no hash or commit |
| Licence CONFLICT: LICENSE says MIT, README says Apache 2.0 | LICENSE and README.md in the clone | C / C / C | none |
| `step_id` is a global index; id-equality lines up 18 of 384 recordings, all of activity 1 | recount over the clone | C / C / C (sources and integrity: attributing this to the probe is unsupported) | README: the counts match the probe's; the method the probe used is UNVERIFIED |
| Exact-text join maps 164/164 normal and 370/384 recordings one-to-one; 4 multi-node ids; 17 unmapped entries carrying 14 tags | recount; `load_corpus` diag | C / C / C | none |
| 287 untimed entries (281 Missing Step only, 6 untagged Zoodles step 195) | recount | C / C / C | README adds that 4 Missing Step tags sit on performed entries |
| Times are seconds from video start (end/duration 0.665-1.000) | recount against video_information.csv | C / C / C | none |
| 7 entries in 5 recordings have a description that differs from the canonical text | recount | C / C / C | none |
| Ascending step id breaks 3-14 DAG edges in every activity | recount | C / C / C | none |
| Oracle D: 3.31 false ASKs/h [2.81, 3.87]; seen at start 0.51; L 8.94 | RESULTS Tables 1-2 | C / C / C (sources and engineering: intervals too narrow; integrity: depends on the tie rule) | Table 1b adds recording bootstrap [2.68, 4.00], participant bootstrap [2.18, 4.74] and dispersion 1.74. Table 2 adds the tie rule: 4.64 [4.05, 5.29]. Anchor reworded to "matched, not proven" |
| 84/164 normal recordings overlap (158 edges); 16/164 invert (24 of 2546 edges) | RESULTS G4 | C / C / C (sources: depends on the repeated-step rule) | README and RESULTS: counts conditional on the repeat rule (26/34 by node id, sources lens); scout conflict "cause not identified"; tie edges 63 printed |
| G4: 2.74/h is inherent to any single list | RESULTS G4 | U / R / R | Reworded: the residual of this learned list is an upper bound on the best single list, not a floor. The engineering lens's local-search figure (5.61/h) is cited, not reproduced |
| Design false ASKs/h: LoFi 33.90 (L) / 31.35 (D); HiFi 27.00 / 23.25 | RESULTS Table 1 | C / C / C (all three: HiFi stale against rev 2; D includes the ground-truth leak) | D-own added: LoFi 25.38, HiFi 20.24. Header and README: rows are tied to the code state; 366204e values in README and below |
| False ALERTs/h 0.00 [0, 0.08] with trust_sequence off; Table 3 values | RESULTS Tables 1 and 3 | C / C / C | Table 3 Order column now uses the strict rule; D-own rows added |
| Missing Step recall: oracle D 0.664; design D 0.647; before-commit 0.498 / 0.502; "92 have no performed successor, so no gate can see them" | RESULTS Table 1 | C / R / R | 92 split into 47 with a performed later descendant (reachable by a transitive-verify gate), 27 with only END after, 18 with none performed; only 45 need a session-end check. Design range D-own to D: 0.505-0.647 (LoFi), 0.509-0.647 (HiFi); before-commit unchanged |
| Order recall (n 790): oracle D 0.587; design D 0.880 / 0.804; precision 0.433 / 0.442 / 0.761 | RESULTS Table 1 | C / C (but "not valid as detection") / R | Strict rule. Order recall over n 790: oracle D 0.496, oracle L 0.378, design D 0.490, D-own 0.361, design L 0.359 (LoFi) / 0.348 (HiFi). DAG-inverting subset (n 419): oracle D 0.936, design D 0.924, D-own 0.680. Precision: oracle D 0.689, design D 0.215 (LoFi) / 0.271 (HiFi) |
| Ablation: no recogniser gives 45.39 false ASKs/h; recall does not fall | RESULTS Table 4 | C / C / C | D-own row added (35.16/h without the recogniser); Order column now strict |
| Median gap 24.4 s; shares 0.523 / 0.514 of edges leave time for the report | RESULTS "Why…" | C / C (minor: omits voice latency) / C | Shares now include voice_latency_s: 0.530 / 0.517; "times recall" 0.229 / 0.422. The constant delay is marked ASSUMED (it is the published average) |
| Design inputs: P(voice next) 0.718 in both tiers; LoFi recall 0.433, fp 0.1; HiFi recall 0.816, fp 0.064 | designs/*/params.yaml at ee48086 | C / C / C (all: stale at 366204e; sources: UNVERIFIED tags dropped) | Sources now carry record tags (UNVERIFIED). Hard-coded README values removed. Fallback numbers in channels() removed (Rule 2) |
| Visible share 1080/2574 = 0.420 | tag recount | C / C (only 610 are DAG-visible) / C (framing) | Adds 610/2574 = 0.237 visible to a DAG gate; "can see" becomes "can represent" |
| 19 person_id conflicts, all in error recordings | recount | C / C / C | none |
| Kitchen noise ASSUMED lab_bench 60 dBA; "in spec for both tiers either way" | procedure.py SETTINGS | R / C (wording wrong) / C | README and RESULTS: LoFi's limit is 63.8 dBA; at bsc (65 dBA) LoFi P(voice next) is 0.370, D 25.80/h with Missing before-commit 0.290, D-own 14.46/h. "Either way" dropped |
| Full suite on the ee48086 copy: 328 passed | pytest | C / C / C | now 333 passed (5 new tests) |
| Sources lens extras: Table 17 is 211/173; other corpora licences; p_notice 0.8 and commit_grace; recogniser τ is an average | arXiv pages; GitHub | C (sources) | Constant-delay ASSUMED note added |

## Rule changes

none. No YAML, design, `assistant/sim/model.yaml`, procedure, scorer or `eval/` file was touched. `OwnGateEngine`
is a replay-local subclass; `assistant/engine.py` is unchanged.

## Fixes made

1. **Order Error scoring (engineering and integrity, major).** An Order tag is gate-visible only if the tagged step
   inverts a DAG edge. It is caught only by an alert that names an inverted edge:
   - an ASK at its gate about a predecessor started after it;
   - an ASK about it at a successor's gate, where the successor started before it;
   - a sequence ALERT pairing it with either.

   The 371 Order tags that break no DAG edge are state `legal` and count as misses in n = 790. Reproduced figures:
   - Old rule's coincidental catches of the legal tags: 0.806 (LoFi design D), 0.647 (HiFi design D), 0.194 (oracle D).
   - New Order recall: oracle D 0.496 (392/790), oracle L 0.378, design D 0.490 in both tiers, design L 0.359 (LoFi)
     and 0.348 (HiFi). These match the integrity lens.

   Test: `test_order_tag_is_caught_only_by_an_alert_naming_an_inverted_edge`.
2. **Precision (engineering and integrity, major).** The `matched` share uses only gate-visible windows and the
   strict rule: oracle D 0.689, design D 0.215 (LoFi) and 0.271 (HiFi), D-own 0.202 and 0.240.
3. **Variant D-own (engineering and integrity, major).** `OwnGateEngine`: a start opens only its own gate.
   - It equals D on the oracle feed (157 = 157 ASKs, also asserted in a test).
   - Design D-own: LoFi 25.38/h, Missing 0.505 (before-commit 0.498); HiFi 20.24/h, Missing 0.509 (before-commit
     0.502). These match both lenses.
   - L - D-own is 8.52/h (LoFi) and 6.77/h (HiFi).

   Test: `test_own_gate_engine_opens_only_the_announced_steps_gate`.
4. **Uncertainty (sources and engineering, major/minor).** Table 1b adds Garwood, a recording bootstrap and a
   participant-cluster bootstrap (4000 draws, seed 7), plus the Pearson dispersion (1.67-2.94).
   - Oracle D: recording bootstrap [2.68, 4.00], participant bootstrap [2.18, 4.74]. The lenses reported [2.69, 3.98]
     and [2.17, 4.75].
   - The wrong caveat is replaced.
5. **Tie rule (integrity).** `oracle_feed(tie="start")` and the CLI `--tie` give oracle D 4.64 [4.05, 5.29]
   (participant bootstrap [2.84, 7.12]). 63 normal-recording edges tie. The anchor text is computed from both interval
   kinds.
6. **G4 wording (all three).** The learned-list residual is now called an upper bound, not a floor.
7. **The 92 Missing Step tags (engineering).** `missing_reach()`: 47 have a performed later descendant, 27 have only
   END after them, 18 have no performed descendant. All match the lens.
8. **Visible share (engineering and integrity).** 610/2574 = 0.237 are DAG-visible (191 + 419). The tag table gains
   "On a performed step" and "Gate-visible" columns.
9. **Denominators (sources and engineering).** Entries vs tags: 20_32 step 208 carries Order Error twice (checked).
10. **Gap share (engineering).** Includes `VOICE_LATENCY_S`: 0.530 / 0.517.
11. **Constant delay (sources).** Marked ASSUMED (the published average applied to every step) in RESULTS and README.
12. **UNVERIFIED tags (sources).** Design-source lines now carry the record tags via `perception._record_spec`.
13. **HiFi fp_per_min (sources).** RESULTS caveat computed in code: fp_per_step 0.184 x 0.854 corpus steps/min
    (2432 steps in 2846 min, checked) = 0.157/min. The design value is used unchanged.
14. **Kitchen noise (sources, engineering, integrity).** `channels(setting=)`. RESULTS caveat at bsc (65 dBA): LoFi
    P(voice next) 0.370; D 25.80/h with Missing before-commit 0.290; D-own 14.46/h. These match the engineering lens.
    README wording fixed.
15. **Bare fallback numbers (integrity, Rule 2).** `channels()` now reads compliance, recall, fp_per_min and latency
    as required keys and raises if one is missing.
16. **Pinned corpus (engineering and integrity).** `main()` refuses to write a results file unless the corpus is at
    `CORPUS_COMMIT`; `--allow-other-commit` overrides and the header flags it. Test:
    `test_results_file_needs_the_pinned_corpus_commit`.
17. **Cache outside the repository (engineering and integrity).** The test checks `cache_dir()` against the
    repository root (`REPLAY.parents[2]`). `fetch()` raises for a path inside the repository before any clone.
18. **README wording.**
    - The "18 of 384" attribution is now UNVERIFIED.
    - "Same file" becomes "same counts".
    - The subprocess note now says: git `clone`/`rev-parse` on the cache, `rev-parse`/`status` on the repository.
    - Repeat-rule conditionality is stated.
    - The scout conflict reads "cause not identified".
    - The R-AI-7 target is marked ASSUMED.
    - Hard-coded design inputs are replaced by a pointer to the RESULTS table.
    - "RESULTS.md must be regenerated after a design ai.* change."
19. **Stale HiFi rows (sources and engineering).** The RESULTS header says which code state the design rows read.
    The README section "Design rows after the cycle-3 design items" gives the HEAD `366204e` values (also below).
20. **Not raised by any lens, found while fixing: spurious recognitions only ever named performed steps.**
    `perception.py` can name an omitted step (its trace holds omitted steps). `step_sequence()` now places each step
    not performed in its canonical slot, so a spurious recognition can name it.
    - Effect at `ee48086`: only variant L's Missing Step changes (LoFi 0.495 to 0.484, before-commit 0.410 to 0.403;
      HiFi 0.498 to 0.491).
    - At `366204e` (LoFi fp 1.96/min): L Missing recall is 0.297, and D before-commit falls from 0.498 to 0.477.
    - **This fix has had no red-team review.**

## Rejected review points

- **Hard-coding the working-tree HiFi numbers into a RESULTS caveat (sources P1, part).** Rejected. RESULTS.md must
  regenerate byte-identically from the one code state its header records. The HEAD `366204e` values are in the README
  (dated section) and in this report instead. The rest of the fix is applied: the caveat, the README note and the
  amended follow-up.
- **The engineering lens's catch rule for DAG-inverting Order tags** (any ASK about the step or at its gate).
  Rejected in favour of the integrity lens's edge-naming rule. An ASK about the tagged step at an unrelated
  successor's gate does not name the order error. The effect on LoFi design D: inverting-subset recall 0.924 (strict)
  vs 0.945 (engineering rule), precision 0.215 vs 0.340. The oracle figure is 392/419 under both rules.
- **Fetching and checking out `CORPUS_COMMIT` in `fetch()` (engineering P8, part).** Rejected. The BRIEF forbids
  `git checkout`/`reset`, and git 2.43 here has no `clone --revision`. Refusing to write RESULTS on another commit
  gives the same reproducibility without checking out in the cache.
- **An Order "chance" column (integrity P1, part).** Not added. Under the strict rule a catch needs an inverted DAG
  edge, and normal recordings have only 24 of those. The Missing Step chance (n 2264 performed steps) is added, and
  the old lenient rule's coincidental rates are reported in README and this report.
- **The integrity lens's fixture for D-own** (9_2 with voice for node 5 suppressed). It would show no difference:
  no announced start follows node 5, so the emulated D never opens an extra gate. The test uses the engineering
  lens's 9_3 instead: step 4 unannounced and step 3 never recognised.
- **The engineering lens's 5.61/h local-search figure.** Cited as the reviewer's, not reproduced. The wording fix
  (upper bound, not floor) does not depend on it.

## Checks

- `cd arglasses && python3 -m pytest -q assistant/tests/test_replay_captaincook.py`: 19 passed, offline, on the
  inline fixture (working tree).
- Full suite on a private `git archive ee48086` copy with only this item's files overlaid, private ARGLASSES_OUT:
  **333 passed** in 114.86 s.
- Full suite on a private `git archive 366204e` copy with this item's files overlaid: 614 passed, 27 failed. That
  commit is the new HEAD, a "WIP snapshot of running items". All 27 failures are in files this item does not own: 26
  in `calc/test_grading.py` and 1 in `eval/test_sources.py`, from the snapshot's half-landed calc edits. None are in
  `test_replay_captaincook.py`. The replay on that copy gives design rows identical to the working-tree replay (only
  the header line differs). HEAD has since moved to `678cf95`, another WIP snapshot. Its `designs/*/params.yaml`,
  `data/perception-*.yaml`, `assistant/engine.py` and the R-AI-7 target are unchanged from `366204e`
  (`git diff --stat`), so the `366204e` values quoted here still hold.
- Full suite in the working tree: 774 passed, 1 failed. The failure is
  `eval/test_sources.py::test_url_and_placeholders`, not owned (the concurrent `calc/sources.py` edit).
- `python3 -m calc.sources` (working tree): 0 source errors, 1 warning (`assistant/sim/model.yaml inject_p`, not
  owned), 707 records.
- YAML validation: no YAML written.
- RESULTS.md: generated on the `ee48086` copy, then regenerated and compared with `cmp`: **byte-identical**. It
  starts with `DRYRUN`.
- Reviewer numbers reproduced independently:
  - legal Order tags 371/790 and the old rule's coincidental 0.806 / 0.647 / 0.194;
  - D-own 25.38 / 20.24, Missing 0.505 / 0.509;
  - tie start 4.64 [4.05, 5.29];
  - Missing reach 47 / 27 / 18;
  - strict Order 0.496 / 0.378 / 0.490 / 0.359 / 0.348; precision 0.689 / 0.215 / 0.271;
  - noise at bsc 25.80 / 0.290;
  - steps/min 0.854;
  - duplicate tag 20_32 step 208.
- Private sim/score check: **not applicable, and not run.** No design, sim model, procedure or scorer file changed,
  and nothing outside `assistant/replay/` and this item's test imports `assistant.replay` (grep). ARGLASSES_OUT was a
  fresh `mktemp -d` for every run and stayed empty.
- `git ls-files`: no corpus file in the repository. `__pycache__` is ignored (`*.pyc`).

## Issues left

1. **DAG-aware gate in the engine (G4).** A `step_start` opens only that step's gate, checked against its DAG
   predecessors (a procedure field such as `after`). It replaces the replay's D/D-own emulation, including a
   DAG-based `max_jump` filter and sequence ALERT.
   - Acceptance: with the canonical procedure, CaptainCook4D oracle false ASKs/h lie in today's oracle-D participant
     bootstrap [2.18, 4.74].
   - Acceptance: design false ASKs/h lie between D-own and D at the same code state.
   - Acceptance: fixture recording 9_3 gives 0 ASKs and 0 sequence ALERTs.
2. **Spurious recognitions confirm steps (engine/model artefact; cross-item).** At HEAD `366204e`, LoFi step
   `fp_per_min` 1.96 cuts design false ASKs/h from 31.35 to 9.13 (D) and from 25.38 to 7.78 (D-own). Missing Step
   before-commit falls from 0.498 to 0.477, and L Missing recall from 0.484 to 0.297. A noisier recogniser looks
   better on R-AI-7.
   - Acceptance: once fixed (for example, a recognition counts as evidence only in its step's report window, or the
     model charges spurious recognitions), the replay's LoFi D-own false ASKs/h do not fall as fp_per_min rises over
     {0.1, 0.5, 1.96}, at fixed recall.
3. **Session-end gate (G18) and transitive verify.** 45 Missing Step tags need a session-end check (27 with only END
   after them, 18 with no performed descendant). 47 more need a gate that verifies transitive predecessors.
   - Acceptance: the replay reports these as caught at session end or by the transitive gate, apart from
     before-commit.
   - Acceptance: oracle-D normal false ASKs/h rise by at most 0.2.
4. **Seed spread.**
   - Acceptance: RESULTS.md gains the seed-to-seed SD (20 seeds) of design false ASKs/h and recall for each tier x
     variant.
5. **Kitchen noise level.** Source a dBA level for domestic cooking (a range hood) to replace the ASSUMED 60 dBA.
   - Acceptance: a data record with a URL. The LoFi rows are recomputed at that level, or the bsc sensitivity is
     shown to bracket it.
6. **Regenerate after integration (integrator).**
   - Acceptance: `python3 -m assistant.replay.captaincook --all --results assistant/replay/RESULTS.md --code-state
     "<integrated commit>"` is run after the cycle-3 design items merge, and the HiFi/LoFi row changes are logged as
     unscored.
7. **The spurious-step fix (#20 above) has had no red-team review.**
   - Acceptance: the next red-team pass of `assistant/replay/` confirms or refutes `step_sequence()` against
     `perception.py`'s spurious-recognition step choice.

## Follow-ups

- **Engineer (`assistant/engine.py`, G4):** see issue 1.
- **Engineer (engine, critique #13): give late step recognitions a use at step-only gates.** For example, defer the
  ASK about a predecessor until its end + the recogniser delay has passed without a report, bounded by the commit
  deadline. Amended per the integrity lens:
  - Acceptance: the deferral bound is fixed from a non-corpus source (the recogniser record's `psr_delay_s`), or
    chosen on one participant half (odd/even person_id) and accepted on the other half only.
  - Acceptance: reported on variant D-own.
  - Acceptance: CaptainCook4D design false ASKs/h fall below R-AI-7 (10 LoFi, 5 HiFi), with Missing Step
    before-commit within 0.05 of the post-integration RESULTS.md values (today 0.498 LoFi / 0.502 HiFi at
    `ee48086`; 0.477 / 0.611 at `366204e`).
- **Engineer (engine or model): spurious-recognition evidence;** see issue 2.
- **Engineer (engine, G18):** see issue 3.
- **Engineer (`assistant/replay/`): a second replay on EgoOops** (CC BY-SA 4.0, `Y-Haneji/EgoOops-annotations`
  @`ec0746d`).
  - Acceptance: offline fixture tests pass.
  - Acceptance: a DRYRUN results file reports false ASKs/h with Garwood and participant-bootstrap bounds on the 20
    label-free videos.
- **Analyst (rule proposal for P4a): decide whether CaptainCook4D replay rows become an unscored-then-scored
  real-timeline block.** It would use the oracle and design rows, D-own and D, and the strict Order rule.
  - Acceptance: a Rule-changes entry with red-team review.
  - Acceptance: private-sim before/after per CYCLE.md Rule 3(1).
- **Designer-HiFi / integrator:** on real timelines, HiFi rev 2's voice compliance (0.95) raises false ASKs on
  step-only gates (design D 23.25 to 26.92/h), while Missing Step before-commit rises (0.502 to 0.611).
- **Designer-LoFi / analyst:** the LoFi fp_per_min 1.96 effect (issue 2) should be read as an artefact, not as LoFi
  meeting R-AI-7 on real timelines.

## Open questions

- The item spec's mapping rule ("annotation step ids are graph node ids") is wrong for 23 of 24 activities. Does the
  planner accept the exact join through `step_idx_description.json` as the "map by ids" intent?
- Which gate semantics should the program adopt? A predecessor can count as done at its end (oracle 3.31/h, or 4.64/h
  with the other tie rule) or at its start (0.51/h). Real recognisers report after completion.
- The licence is a CONFLICT (MIT file, Apache 2.0 in the README). Ask the authors before CaptainCook4D becomes part
  of a scored real set (P4a)?
- Kitchen noise is ASSUMED at 60 dBA. It decides whether the LoFi design rows hold: at 65 dBA, LoFi P(voice next)
  halves.
- A second corpus:
  - EgoPER needs an e-mail request and publishes no licence.
  - IndustReal needs `data.4tu.nl` allowed.
  - HoloAssist's host `hl2data.z5.web.core.windows.net` is refused by the proxy.
  - EgoOops can be cloned now but has no DAG.
- Should the spurious-recognition step choice in `perception.py` itself be reviewed? It names steps within 2 in
  procedure order, including omitted ones. Combined with "a recognition is positive evidence", it makes the false-ASK
  rate fall as fp_per_min rises (issue 2).
