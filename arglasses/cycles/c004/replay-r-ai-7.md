# Cycle 4 item replay-r-ai-7: P16-1: fail-closed CaptainCook4D replay value for R-AI-7 with a pinned sha256 manifest (unscored this cycle); RESULTS.md regenerated

Role: engineer (worker, then fixer). Date: 2026-12-05. Base: HEAD `1eccb8a`. Rule: `cycles/c004/rule-review/P16.md`
items 1, 2, 6 and 7 (B-81 part for `RESULTS.md`).

## Summary

`python3 -m assistant.replay.captaincook --score-json --tier <t>` writes `$ARGLASSES_OUT/replay_<t>.json` (`eval/` when
unset). The first line is `DRYRUN`, then JSON with the P16 value
`replay_asks_per_hour = max over f in {design ai.channels.step.fp_per_min, 0} of (A_f / S) x R`, its participant
bootstrap 95% interval (4000 draws, seed 7), A_f for both runs, S, R, false ASKs/h of D and D-own at both f (printed,
never scored) and Missing Step before-commit (n 283). The command fails closed on a missing cache, an unpinned HEAD,
any parsed file that differs from `assistant/replay/corpus_manifest.json` (sha256 of 29 files at `a8a920a`), a
missing or null design key, and `--seed` other than 7. An earlier `replay_<t>.json` is removed in every refusal.

The values on a HEAD-designs snapshot reproduce the judge's run exactly:

| Tier | Value | 95% interval | A at design f | A at f = 0 | S | R |
|---|---|---|---|---|---|---|
| LoFi | 13.89/h | [13.38, 14.32] | 433 (f 1.96) | 1625 | 2432 | 20.78/h |
| HiFi | 11.50/h | [11.07, 11.89] | 1277 (f 0.064) | 1346 | 2432 | 20.78/h |

No score moves. Snapshot `eval.score` gives LoFi 62.6 / 88.9 / 48.5% and HiFi 60.8 / 91.6 / 47.4% before and after;
the `sim_*.json` files and `scorecard.md` are byte-identical.

The red team confirmed the numbers. It refuted five statements, and all five are fixed:
- a `--seed` refusal left a stale file behind;
- the README said `RESULTS.md` was committed at `ee48086`;
- the reason given for "the shared tree is identical" was wrong, and the shared tree now differs for LoFi;
- the scorer test went red under the item's own patch;
- the docs said no fallback is used for the step delay, but LoFi runs on the rule-iii ASSUMED stand-in.

The fixer also:
- restored a strict import guard;
- stopped `--code-state` text from replacing the git state;
- added a design fingerprint, so the scorecard line never prints a stale value;
- documented the integration order and three open rulings.

**Shared tree on 2026-12-05 (fix time).** LoFi gives 12.99/h [12.34, 13.53] (A_1.96 398, A_0 1520). The one
replay-read leaf that differs is `designs/lofi/params.yaml` `ai.channels.step.delay_s`, declared 4.07 s by the
concurrent item lofi-rev1-3. At HEAD the leaf is absent, and the 15.5 s ASSUMED stand-in (rule iii) applies. HiFi is
unchanged at 11.50/h [11.07, 11.89]. The HiFi params file differs from HEAD, but no value the replay reads.

## Files

All under `/home/user/windshield-ARHUD/arglasses/`; no other file was edited by this item.

- `assistant/replay/captaincook.py`:
  - `--score-json`;
  - a hashing `load_corpus` (`Corpus.sha256`);
  - new functions `manifest_problems`, `verify_corpus`, `design_inputs` (`DESIGN_KEYS`), `step_delay_rule`,
    `design_fingerprint`, `with_step_fp`, `step_rate`, `performed_steps`, `value_bootstrap`, `replay_value`,
    `score_json` and `recorded_code_state`;
  - a P16 table and code-state/corpus header in the results writer.
- `assistant/replay/corpus_manifest.json` (new): sha256 of the 29 files `load_corpus` parses at
  `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`.
- `assistant/replay/README.md`: a P16 section covering:
  - the rule, the command and the fail-closed list;
  - the step-delay note;
  - the manifest and the scorecard line, with its order and staleness rules;
  - rule inputs, item 7 (never tune to the 384 recordings), item 8 and item 5;
  - findings updated to `1eccb8a`;
  - "Design-row changes since `ee48086`";
  - new open questions.
- `assistant/replay/RESULTS.md`: regenerated on the HEAD snapshot. Line 1 is `DRYRUN`, then the code state
  (`git 1eccb8a, dirty: yes (...)`), corpus commit `a8a920a` and the manifest result.
- `assistant/tests/test_replay_captaincook.py`: 19 tests at HEAD, 45 now, all offline on the fixture. A local git
  clone of the fixture is used for the pin tests.
- Not a repository file: the `eval/score.py` patch below (`eval/` is the integrator's). A copy is at
  `/tmp/claude-0/s/889169790501/scratchpad/fix_p16/patch/score_replay_line.patch`.

## Claims

Lens columns: S = sources, E = engineering, I = integrity. "—" = that lens did not check the claim.

| # | Claim | Source | S | E | I | Fix / final status |
|---|---|---|---|---|---|---|
| 1 | LoFi 13.89/h [13.38, 14.32]; A_0 1625, A_1.96 433; binding f 0 | `--score-json --tier lofi` in a `git archive` of HEAD `1eccb8a` with the owned files overlaid; P16.md owner items | confirmed | confirmed | confirmed | Confirmed; rerun by the fixer after the fixes: same values |
| 2 | HiFi 11.50/h [11.07, 11.89]; A_0 1346, A_0.064 1277; binding f 0 | same, `--tier hifi`; P16.md | confirmed | confirmed | confirmed | Confirmed; rerun after the fixes |
| 3 | S 2432 on 164 normal recordings (47.44 h); R 20.78/h from `load_all()` (66 steps, 11,432.5 s; AM-1..4, WL-1..4) | `replay_<t>.json`; `cc.step_rate()`; `test_p16_step_rate_from_load_all` | confirmed | confirmed | confirmed | Confirmed |
| 4 | False ASKs/h, never scored: LoFi D 9.13 / 34.26, D-own 7.78 / 27.70; HiFi D 26.92 / 28.37, D-own 26.06 / 27.49 (design f / f 0) | `false_asks_per_hour_unscored`; P16.md | confirmed | confirmed | confirmed | Confirmed |
| 5 | Missing Step before-commit, D, n 283: LoFi 0.477 / 0.502; HiFi 0.611 / 0.615 | `missing_step_before_commit`; P16.md A1, B2 | confirmed | confirmed | confirmed | Confirmed |
| 6 | Participant-cluster bootstrap with a per-draw max over f gives the judge's intervals | worker `p16w/boot2.py`; judge `p16tools/boot.py` | confirmed | confirmed | confirmed | Confirmed |
| 7 | Manifest: 29 files (24 graphs + 5), all match `a8a920a`; `error_annotations.json` hash `52a9c304...` = cycle-3 value | `sha256sum -c` on the clean cache; S and I also hashed the 29 upstream files at `raw.githubusercontent.com/CaptainCook4D/annotations/a8a920a.../<path>` (29/29) | confirmed | confirmed | confirmed | Confirmed; fixer re-hashed the cache: 29 files, 0 mismatches |
| 8 | Cache copy with `error_annotations.json` times x3, HEAD unchanged: exit 1, no file, earlier file removed; CSV edit, extra commit, missing cache: exit 1, no file | runs on cache copies | confirmed | confirmed | confirmed | Confirmed; fixer reran the x3 case with the fixed code |
| 9 | "Any existing `replay_<t>.json` is deleted first", including when `--seed` is not 7 | worker summary; README | **refuted** | **refuted** | **refuted** (problem) | **Fixed**: `main()` removes the target before the seed refusal. `test_p16_score_json_takes_no_other_seed` now writes a file first and asserts it is gone. Fixer check: a pre-seeded file was removed on `--seed 3` (exit 1) |
| 10 | Snapshot `eval.score` unchanged; with the patch, only the R-AI-7 derivation cell differs | snapshot sim 100 runs + `eval.score --quiet`; `diff` | confirmed | confirmed | confirmed | Confirmed; fixer reran with the updated patch (Checks) |
| 11 | `RESULTS.md` reproducible; every table from "Corpus as replayed" on equals HEAD's own code output | `--all --results` twice; diff against HEAD-code output | confirmed | confirmed | confirmed | Confirmed; regenerated with the fixed code in the snapshot: byte-identical to the committed file |
| 12 | Inputs changed `ee48086` -> `1eccb8a`: HiFi compliance 0.74 -> 0.95, HiFi `latency.fast` 478.71 -> 412.91 ms, LoFi fp 0.1 -> 1.96, LoFi `latency.vlm` 3476 -> 3516 ms, HiFi `delay_s` explicit 20.4 s; `ai.policy` unchanged | `load_params` on both commits | confirmed | confirmed | confirmed | Confirmed |
| 13 | Design rows `ee48086` -> `1eccb8a`: LoFi L/D/D-own 33.90/31.35/25.38 -> 13.53/9.13/7.78; HiFi 27.00/23.25/20.24 -> 30.57/26.92/26.06 | HEAD `RESULTS.md` Table 1 vs regenerated Table 1 | confirmed | confirmed | confirmed | Confirmed |
| 14 | README: "`RESULTS.md` was last committed at the cycle-3 base `ee48086`" | README | **refuted** | — | — | **Fixed**: "last generated on the cycle-3 base `ee48086` code state (committed in `366204e`/`e935fd4`)". Fixer check: `git show ee48086:...RESULTS.md` fails, and `git log` lists `366204e` and `e935fd4` |
| 15 | Odd/even person_id halves: 87 / 77 normal recordings | `participant_folds(load_corpus())` | confirmed | confirmed | confirmed | Confirmed |
| 16 | Fixture: A 6 -> 3 at f 8, value fixed at 12.47/h | `replay_value` on `make_fixture()` | confirmed | confirmed | confirmed | Confirmed; same in the shared tree at fix time |
| 17 | The shared tree gives the same numbers "because no design, procedure, engine or sim file differs from HEAD" | worker summary and Rule-changes text | **refuted** (reason) | **refuted** (reason) | **refuted** (now false for LoFi) | **Corrected here**. At fix time the shared tree differs from HEAD in `assistant/engine.py`, `assistant/procedure.py`, `assistant/sim/perception.py`, `assistant/guard.py` (other items) and in `designs/*/params.yaml`. LoFi is 12.99/h [12.34, 13.53]; the one replay-read leaf that moved is `ai.channels.step.delay_s` (rule-iii stand-in 15.5 s -> declared 4.07 s, lofi-rev1-3). HiFi is 11.50/h, unchanged. The README Open questions name it; the owned files had no wrong number, because their values are labelled "HEAD `1eccb8a` designs" |
| 18 | pytest green: snapshot 886 passed; replay tests 42 | pytest logs | **refuted** (the item's own patch made `test_p16_the_scorer_never_reads_results_md` fail; a P15 fixture string did the same at 06:12) | confirmed | confirmed | **Fixed**: the test checks only string constants in the code of non-test `eval/*.py` and `calc/*.py`, docstrings excluded, with a self-check; the patch docstring no longer names the file. Fixer run: the patched snapshot is green (Checks) |
| 19 | `calc.sources`: 0 errors, 1 warning (`assistant/sim/model.yaml inject_p`, not owned) | `python3 -m calc.sources` | confirmed | — | confirmed | Confirmed (fixer: 0 errors, 1 warning, 749 records) |
| 20 | The 24 canonical procedures still pass `procedure.validate` with the concurrent safety guard | `build_procedure()` on all graphs | — | — | confirmed | Confirmed |
| 21 | DESIGN_KEYS comment and README: "no fallback number is ever used"; a missing `delay_s` resolves "through the record `ai.channels.step.recall` cites (rule ii)" | captaincook.py; README lines 81-82, 282 | — | **refuted** | **refuted** (problem) | **Fixed**: comment, docstrings and README now say rule ii, else rule iii (ASSUMED 15.5 s), and that LoFi at `1eccb8a` takes rule iii. The output adds `design.delay_rule`. Fixer check: LoFi `chan-step-vlm-zeroshot` has no `psr_delay_s`; the snapshot `replay_lofi.json` gives `delay_rule` "iii: ..." and `delay_s` 15.5 |
| 22 | CYCLE.md Rule 3(4) lists `assistant/replay/` and `assistant/engine.py`; corpus licence conflict (MIT LICENSE vs Apache 2.0 README); cache clean at `a8a920a` | CYCLE.md line 66; cache files | confirmed | — | — | Confirmed |

Counts: 17 confirmed, 5 refuted (9, 14, 17, 18, 21; all fixed or corrected), 0 unverifiable.

## Rule changes

**P16-1 (replay-r-ai-7), CYCLE.md Rule 3(4) path `assistant/replay/`.**
- `captaincook.py` adds `--score-json` (P16 items 1-2) and a hashing corpus loader.
- New rule input: `assistant/replay/corpus_manifest.json`, the sha256 of the 29 parsed files at
  `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`.
- Unchanged: `CORPUS_COMMIT`, `SEED` (7), `SETTING` (lab_bench, ASSUMED), `SEVERITY` (3), the tie and seen-at rules
  and the false-ASK definition.
- No engine, procedure, simulator or scorer file was changed by this item.
- No score moves. Private snapshot (`git archive` HEAD `1eccb8a`, 100 runs, seed 7), before and after: LoFi 62.6 /
  88.9 / evidence 48.5%, HiFi 60.8 / 91.6 / 47.4%. The `sim_*.json` files are byte-identical and `scorecard.md` is
  identical.
- Replay value (DRYRUN, unscored) at HEAD designs: LoFi 13.89/h [13.38, 14.32], HiFi 11.50/h [11.07, 11.89].
- Missing Step before-commit (D, n 283): LoFi 0.477 (f 1.96) / 0.502 (f 0); HiFi 0.611 (f 0.064) / 0.615 (f 0).
- Shared tree on 2026-12-05 (not a HEAD state): LoFi 12.99/h [12.34, 13.53], moved by lofi-rev1-3's
  `designs/lofi/params.yaml` `ai.channels.step.delay_s` (rule-iii ASSUMED stand-in 15.5 s -> declared 4.07 s). HiFi
  is unchanged. The concurrent edits to `assistant/engine.py`, `assistant/procedure.py`, `assistant/sim/perception.py`
  and `assistant/guard.py` do not move either value at that time.
- Every pre-existing `RESULTS.md` table is byte-identical to HEAD's code output.
- Source: this item's runs; `cycles/c004/rule-review/P16.md`.

## Fixes made

1. **Seed refusal fails closed** (all three lenses).
   - `main()` removes `out_dir()/replay_<tier>.json` before it refuses `--seed` != 7.
   - `test_p16_score_json_takes_no_other_seed` now produces a file first and asserts that the refusal removes it.
2. **Scorer test no longer brittle** (sources, major).
   - `test_p16_the_scorer_never_reads_results_md` now scans `ast` string constants of non-test `eval/*.py` and
     `calc/*.py`, docstrings excluded (`_code_strings`).
   - A self-check (`_code_strings_self_check`) proves the scan sees a path in code and ignores one in a docstring.
   - The patch docstring says "the replay's Markdown report" instead of the file name.
   - Verified: the snapshot with the patch applied is green.
3. **Import guard re-tightened** (engineering major, integrity minor).
   - `test_nothing_is_imported_or_executed_from_the_corpus_path` no longer allows `sys.stdlib_module_names`.
   - `captaincook.py` uses the strict set. Other package modules use the strict set plus eight named
     pure-computation modules (`itertools`, `functools`, `typing`, `re`, `statistics`, `enum`, `operator`, `string`).
   - A `NEVER_IMPORTED` denylist (pickle, marshal, shelve, dill, ctypes, code, codeop, zipimport, importlib, runpy,
     tarfile, zipfile, urllib, http, socket, ftplib, xmlrpc, requests) is asserted disjoint from the allowlist.
   - `dag_gate.py`, `egooops.py` and `__init__.py` pass today: the fixer listed every import by `ast`.
   - `import sys` is dropped.
4. **Step-delay fallback documented, not hidden** (engineering major, integrity minor).
   - The DESIGN_KEYS comment, `design_inputs` docstring, module docstring and README (a new "Step report delay"
     paragraph after the fail-closed list, the design-feed notes, open questions) now say rule ii, else rule iii (the ASSUMED STORM-PSR 15.5 s), and that LoFi at `1eccb8a`
     takes rule iii.
   - New `step_delay_rule(params)`; the output adds `design.delay_rule`.
   - Test: `test_p16_output_names_the_step_delay_rule_and_the_design_fingerprint`, covering rules i, ii and iii.
5. **README factual fix.** "last generated on the cycle-3 base `ee48086` code state (committed in
   `366204e`/`e935fd4`)".
6. **Code state cannot be forged inside git** (sources, minor).
   - New `recorded_code_state(note)`: inside a git checkout the record is `_code_state()`, with `--code-state` text
     appended as `; note: ...`. The text alone is used only outside git, as in the snapshot.
   - Used by `score_json` and by `--all`. `--help` and README updated.
   - Test: `test_p16_code_state_text_never_replaces_the_git_state`.
7. **Stale value never printed as current** (engineering minor, sources minor).
   - New `design_fingerprint(params)` = sha256 of `json.dumps(params.raw, sort_keys=True, separators=(",", ":"),
     default=str)`, written as `design.params_raw_sha256`.
   - The patch's `replay_line` recomputes it from `load_params(tier).raw` and prints `replay not run` on a mismatch.
   - README "Scorecard line" says to run `--score-json` after the simulator and before `eval.score`, and that code is
     not fingerprinted.
   - Test: `test_p16_design_fingerprint_is_the_documented_formula`.
   - Verified in the patched snapshot: a comment-only edit still prints the value; changing LoFi `fp_per_min` 1.96 to
     1.97 prints `replay not run`; a missing file prints `replay not run`.
8. **Open questions recorded in the README.**
   - Does a rule-iii delay count as a missing key?
   - Should `DESIGN_KEYS` apply only to channels present, given that `cue_min_severity` governs CUEs?
   - Which f's before-commit does item 8 pair with?
9. **Report and Rule-changes text corrected** for the shared-tree difference (claim 17).

## Rejected review points

- **E problem 4, `R_procedures_sha256`: not added.**
  - R is already in the file (`R`, `R_steps`, `R_seconds`, `R_procedures`), and P3 covers procedure files.
  - A procedures hash covers code no better than the design fingerprint does, since engine and perception are not
    fingerprinted either; the integrator reruns the replay at every integration (README says so).
  - A complete code fingerprint is listed under Issues left for P16-2.
- **E problem 4, `replay_line` returning "replay stale": not taken.** P16 item 3 allows exactly two outputs,
  `CaptainCook4D replay (DRYRUN, unscored): ...` or `replay not run`. A file computed on another design is a replay
  not run for the current design, so the patch prints `replay not run`.
- **E problem 2(c), the delay sweep in the README: not taken.** The fix asked for an Open-questions bullet listing
  12.23 / 13.10 / 13.89 / 14.50 per hour at 0 / 5 / 15.5 / 30 s.
  - A delay sweep printed next to the replay invites choosing `delay_s` from replay output, which P16 item 7 forbids.
  - The README instead gives the two real design states (13.89/h at the 15.5 s stand-in, 12.99/h at lofi-rev1-3's
    4.07 s), which show the same sensitivity.
  - The sweep is the engineering lens's run; the fixer did not rerun it. It is consistent with the two observed
    points.
- **E problem 3 ("change `allowed_top` to `strict` for every file") and I problem 4 ("strict plus itertools,
  functools, typing, re, statistics"): merged.**
  - Both lenses' points hold.
  - The fixer used the strict set for `captaincook.py`, and for other modules the strict set plus eight named modules.
  - Making the sibling modules exactly strict would fail the next harmless `itertools` import by a concurrent owner,
    and the test is this item's file.
  - The denylist guards the intent.
- **I problem (claim 17) README text with "LoFi rev 1.3 ... 12.99/h" in the fail-closed paragraph: placed in Open
  questions instead.** The paragraph describes HEAD's rule behaviour, and the 12.99/h belongs to a concurrent item
  that was not integrated. It is in Open questions with its date and state.

## Checks

All on 2026-12-05.

- **Snapshot value runs.** `git archive HEAD arglasses` with the 5 owned files overlaid
  (`/tmp/claude-0/s/889169790501/scratchpad/fix_p16/snap`), `ARGLASSES_OUT` private, `--score-json` for both tiers:
  - LoFi 13.8866 [13.3833, 14.3233], A {1.96: 433, 0: 1625}, S 2432, R 20.7829, `delay_rule` iii, `delay_s` 15.5;
  - HiFi 11.5024 [11.0745, 11.8876], A {0.064: 1277, 0: 1346}, `delay_rule` i, 20.4;
  - both files start with `DRYRUN`; `code_state` "not recorded" (no git in the archive).
- **Seed refusal.** A pre-seeded `replay_lofi.json` with `--seed 3` gives exit 1, and the output directory is empty
  afterwards.
- **Tamper.** On a cache copy, `error_annotations.json` start/end x3 with HEAD still `a8a920a` (git status
  ` M annotation_json/error_annotations.json`), with a pre-seeded `replay_hifi.json`: exit 1, "1 parsed file(s) differ
  from their sha256 in the manifest: annotation_json/error_annotations.json", output directory empty.
- **Manifest.** 29 files, 0 mismatches against `~/.cache/arglasses/captaincook4d`; cache HEAD
  `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`; `git status --porcelain` empty. `json.load` of the manifest: OK. No YAML
  was written.
- **Private score check.** Pure HEAD archive vs overlay archive, `assistant.sim.run --runs 100` for both tiers, then
  `eval.score --quiet`:
  - `sim_lofi.json` and `sim_hifi.json` are byte-identical (`cmp`), and `scorecard.md` is identical (`diff` empty);
  - LoFi **62.6** / 88.9 / 48.5% (10/66 sourced), HiFi **60.8** / 91.6 / 47.4% (8/78 sourced).
- **Patch in a snapshot copy.** `patch -p1` applies cleanly; `git apply --check` passes against the shared-tree
  `eval/score.py`. With the replay files, `diff` shows exactly two changed lines, the R-AI-7 rows, ending
  `; CaptainCook4D replay (DRYRUN, unscored): 13.89/h [13.38, 14.32]` (LoFi) and `...: 11.50/h [11.07, 11.89]`
  (HiFi). Staleness: a comment edit still prints the value; `fp_per_min` 1.97 gives `replay not run`; no file gives
  `replay not run`.
- **`RESULTS.md` regeneration.** `--all --results` in the snapshot with the fixed code and the header's
  `--code-state` text is byte-identical to the committed `assistant/replay/RESULTS.md` (`cmp`).
- **Shared-tree value runs.**
  - LoFi 12.99/h [12.34, 13.53], A_1.96 398, A_0 1520; false ASKs/h D 8.39 / 32.04, D-own 7.06 / 25.72;
    before-commit 0.477 / 0.498; `delay_rule` i, 4.07 s.
  - HiFi 11.50/h [11.07, 11.89], unchanged.
  - The replay-read design values (inputs, p_voice_next, recall, lat_s) equal HEAD's except LoFi `delay_s`.
  - `code_state` "git 1eccb8a, dirty: yes (65 uncommitted paths under arglasses/)".
- **`python3 -m calc.sources`** (shared tree): 0 source errors, 1 warning (`assistant/sim/model.yaml inject_p`, not
  owned), 749 data records.
- **`python3 -m pytest -q assistant/tests/test_replay_captaincook.py`** (shared tree): 45 passed.
- **Full `python3 -m pytest -q`:** see PYTEST below.
- **Ownership.** `git status` shows many changed files from concurrent items. This item changed only its 5 owned files
  and wrote this report.
- **Stray file.** A mistyped shell variable in one of the fixer's commands created a stray 78-byte log at
  `/snap_sim.log` (filesystem root, outside the repository). A safety check blocked its removal, so it is still
  there; the user can delete it.

PYTEST (full `python3 -m pytest -q`, `ARGLASSES_OUT` unset, final code):
- snapshot, HEAD plus the 5 owned files: **889 passed** (886 at the worker's run, plus 3 new tests);
- the same snapshot with the `eval/score.py` patch applied: **889 passed**, including
  `test_p16_the_scorer_never_reads_results_md`;
- shared tree with all concurrent items: **1280 passed, 1 skipped, 0 failed** (22 min on a loaded machine).

Logs: `/tmp/claude-0/s/889169790501/scratchpad/fix_p16/pytest_{snap,snapp,shared}.log`.

## Issues left

1. **Integration order and patch (integrator, orchestrator).**
   - Put the `eval/score.py` patch below under `cycles/c004/patches/` and apply it.
   - In `cycle/integrate.workflow.js` step 2, run `python3 -m assistant.replay.captaincook --score-json --tier <t>`
     for both tiers after `assistant.sim.run` and before `eval.score`; today step 2 runs the replay after
     `eval.score`, so the scorecard would read `replay not run` until `eval.score` is rerun.
   - Acceptance: the R-AI-7 rows of `eval/scorecard.md` end with the replay line at the integrated designs, not
     `replay not run`, and score, claimed and evidence equal the run without the patch.
2. **Rule-iii delay ruling (judge, then the LoFi designer and this module's owner, cycle 5 before P16-2).**
   - Decide whether item 2's "a design key the replay reads is missing" covers a step delay resolved by
     `perception.step_delay()` rule iii.
   - If yes, add `ai.channels.step.delay_s` to `DESIGN_KEYS` once both tiers declare it.
   - Acceptance: `test_p16_a_missing_design_key_is_refused` is parametrized over it and passes, and both tiers'
     `replay_<t>.json` read `delay_rule` "i: ...".
3. **Absent-channel ruling (judge, before P16-2).**
   - Decide whether `DESIGN_KEYS` applies to the voice and step keys of a design without those channels.
   - Acceptance: a test with a design that has no `ai.channels.step` either refuses or runs, as ruled, and the README
     open question is closed.
4. **Paired-guard field (judge).**
   - Name the before-commit field item 8 compares (`by_f["0"]`, `at_binding_f` or the design f).
   - Acceptance: P16 text and README agree, and the red team checks that field.
5. **Code fingerprint for P16-2 (analyst switch item).**
   - The design fingerprint does not cover code (`assistant/engine.py`, `assistant/sim/perception.py`,
     `assistant/procedure.py`, `assistant/procedures/`).
   - Before the switch, fingerprint those files in `replay_<t>.json`, and have the scorer compare the fingerprint or
     refuse.
   - Acceptance: a test where editing `engine.py` after `--score-json` makes the scorer print `replay not run` (before
     the switch) or exit non-zero (after it).
6. **Paired-guard check for lofi-rev1-3 (integrity red team or integrator, cycle 4 integration).**
   - The LoFi value falls 13.89 -> 12.99/h, a drop of 0.90, more than the half-width 0.47.
   - Before-commit (D) moves 0.502 -> 0.498 at f 0 and stays 0.477 at f 1.96: down 0.004, under 0.05.
   - The change replaces an ASSUMED stand-in with a derived source.
   - Acceptance: the cycle log records the before and after values and "item 8: passes" for this leaf.

## Follow-ups

- **Integrator (cycle 4).** After merging the design items:
  - rerun `--score-json` for both tiers into `eval/`, then `eval.score`;
  - rerun `--all --results assistant/replay/RESULTS.md` in the integrated tree;
  - acceptance: the `RESULTS.md` header names the integrated commit with "dirty: no", and every change in replay
    value is attributed in the cycle log to a named params leaf (expected today: LoFi `ai.channels.step.delay_s`).
- **P16-2 (cycle 5, analyst).** R-AI-7 becomes `max(asks_per_hour[_worst], replay_asks_per_hour)`, read from
  `replay_<tier>.json`, with a binding field, a fail-closed scorer, and `--no-replay` refusing `--log`.
  Acceptance: `calc/test_replay_metric.py` passes, and the judge's estimate holds at unchanged designs (LoFi 62.6 ->
  62.3, HiFi 60.8 -> 60.3; recompute LoFi if lofi-rev1-3's `delay_s` is integrated).
- **B-81 remainder.**
  - The seed-to-seed SD over 20 seeds of design false ASKs/h and recall per tier x variant.
  - A sourced domestic-kitchen dBA record to replace the ASSUMED `SETTING`. It is a P16 rule input, so it needs a
    Rule-changes entry with before/after for both tiers.
  - The EgoOops second replay, through its own entry.
  - Acceptance: the `RESULTS.md` SD column exists, and the `SETTING` change carries before/after values.
- **Rule 5(b).** A test on the real corpus that A_f does not fall as f rises over {0.1, 0.5, 1.96, 8}, with common
  random numbers and fixed recall. It fails today (LoFi 34.26 -> 1.22), so the f = 0 floor stays until the issue-2 fix.

## Open questions

- Rule-iii step delay as a "missing design key" (Issues left 2).
- Should `DESIGN_KEYS` require the keys of channels a design does not have (Issues left 3)?
  `ai.policy.cue_min_severity` is required although it governs CUEs; drop it if the judge reads item 2 more narrowly.
  `max_jump` is an engine default and a rule input under item 6, not a design key.
- Which before-commit field the paired guard uses (Issues left 4). The file gives D at both f and `at_binding_f`,
  which is the f = 0 run in both tiers today and matches the judge's B2 pairing.
- `test_no_corpus_file_is_kept_in_the_package` requires `corpus_manifest.json` to be the only `.json`/`.csv` in
  `assistant/replay/`. A concurrent EgoOops item writes into this package (`egooops.py`, `EGOOOPS.md`). If it adds a
  data or manifest file there, its owner or the integrator must widen that test.

## The `eval/score.py` patch (item 3; the integrator's to apply)

```diff
--- a/arglasses/eval/score.py
+++ b/arglasses/eval/score.py
@@ -24,6 +24,7 @@
 
 import argparse
 import datetime as dt
+import hashlib
 import json
 import os
 import subprocess
@@ -94,6 +95,24 @@
                 rows=rows, bom_total=metrics["bom_total_usd"][0])
 
 
+def replay_line(tier: str) -> str:
+    """P16 item 3 (cycles/c004/rule-review/P16.md): the CaptainCook4D replay value under R-AI-7, printed and never
+    scored. Reads only out_dir()/replay_<tier>.json, which `python3 -m assistant.replay.captaincook --score-json
+    --tier <tier>` writes (first line DRYRUN), never the replay's Markdown report. A file computed on another design
+    (design.params_raw_sha256 differs from the current design's fingerprint) is stale and prints 'replay not run'."""
+    try:
+        head, body = (out_dir() / f"replay_{tier}.json").read_text().split("\n", 1)
+        d = json.loads(body)
+        canon = json.dumps(load_params(tier).raw, sort_keys=True, separators=(",", ":"), default=str)
+        if (head != "DRYRUN" or d["tier"] != tier
+                or d["design"]["params_raw_sha256"] != hashlib.sha256(canon.encode()).hexdigest()):
+            return "replay not run"
+        lo, hi = d["interval_95"]
+        return f"CaptainCook4D replay (DRYRUN, unscored): {d['replay_asks_per_hour']:.2f}/h [{lo:.2f}, {hi:.2f}]"
+    except (OSError, ValueError, KeyError, TypeError):
+        return "replay not run"
+
+
 def fmt(v):
     if v is None:
         return "—"
@@ -123,8 +142,9 @@
                 "|---|---|---|---|---|---|---|---|"]
         for x in sorted(r["rows"], key=lambda x: (x["credit"] * x["conf"], -x["weight"])):
             flag = " ⚠" if x["hard"] and x["credit"] < 1 else ""
+            how = x["how"] + (f"; {replay_line(r['tier'])}" if x["id"] == "R-AI-7" else "")
             out.append(f"| {x['id']}{flag} | {x['title']} | {fmt(x['value'])} | {x['op']} {fmt(x['target'])} | "
-                       f"{x['credit']:.2f} | {x['grade']:.2f} | {x['weight']} | {x['how']} |")
+                       f"{x['credit']:.2f} | {x['grade']:.2f} | {x['weight']} | {how} |")
         gaps = sorted(r["rows"], key=lambda x: -(1 - x["credit"] * x["conf"]) * x["weight"])[:6]
         out += ["", "Largest weighted gaps (weight x (1 - credit x confidence)): " + "; ".join(
             f"{g['id']} {(1 - g['credit'] * g['conf']) * g['weight']:.1f}"
```
