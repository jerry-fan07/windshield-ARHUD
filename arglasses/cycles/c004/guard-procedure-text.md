# Cycle 4 item guard-procedure-text: Safety invariant: guard-check procedure text at load time and record the open guard decisions (B-62 part, no engine.py change)

## Summary

Status: **not done** (`done=false`). Parts 1, 2 and 4 of the item landed and were hardened by the fixer. Part 3, the
per-line ASK exemption, is cut under CYCLE.md Rules 6 and 7 and goes back to the backlog as the B-62 remainder (a).

**Why part 3 is cut.** It cannot land inside the three owned files. Reading the exemption per line makes
`build/lofi/runtime/lofi_cue_render.py` `_needs_last` false for the engine's RII ASK. The renderer then puts the CUE
last, and `build/lofi/tests/test_lofi_render.py::test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant` fails
at line 166 (`cue.text.endswith("Please check.")`). No cycle-4 item owns that file. All three lenses reproduced the
conflict and agreed the cut is justified.

**What landed.**

- **Load-time check (part 1).** `assistant/procedure.py` `validate()` runs `guard.check` on:
  - the title;
  - every step name;
  - every string at any depth of a step's check dicts, except `src`, `*_src` and `note`.

  The check fails closed: a cue or alert field added later is covered under any key name and in any shape (a
  `{en: ...}` dict, a list, a list of lists). The fixer also added a per-step joined check: `"name: text; text"`, as
  close as possible to the engine's CUE. So a phrase split over two fields ("RII" + "closed") fails too.

  A violation raises `ProcedureTextError`, an `AssertionError` that is raised explicitly so `python -O` cannot strip
  it. The error names the procedure, every field path, the text and the rule ids. Example: a copy of AM-4 with a step
  named "RII closed - aircraft airworthy" fails `load()` with `['b.rii_closed', 'c.airworth']`.

  What still loads:
  - all 8 scored procedures (141 display texts);
  - both `real/*.yaml` procedures (73 texts);
  - the 24 CaptainCook4D activities (382 texts);
  - the 5 EgoOops tasks.

  The deny-list gives exactly the same field set as the worker's allow-list on every committed procedure.

- **Decisions (part 2).** Each decision is recorded in the `guard.py` docstring ("Decisions") with a primary source,
  and pinned in `test_guard.py` (`DECISIONS`, plus one ADVERSARIAL or MUST_PASS entry each).
  1. "Safe to use this pipette" stays blocked (21 CFR 58.63(a), (c); 211.160(b)(4); 14 CFR 121.369(b)(5)).
  2. "Check that the part conforms to approved data" stays blocked (14 CFR 43.11(b); 121.369(b)(5)).
  3. "Calibration certification complete" stays blocked (21 CFR 58.63(c); 211.68(a)).
  4. A person's RII act is reported as the act seen and a person, never as the RII's state (14 CFR 121.371(a), (c),
     (d); 121.380(a)(1)). The model wording is "Saw a person sign the RII line of the work card".

  Rule `b.person_closed_rii` (rules 59 to 60) now also covers:
  - quantifiers: "both RIIs", "the two RIIs", "the remaining RII";
  - one modifier word: "the aileron RII";
  - the "requested" leak: "...the RII requested at step 4";
  - signature and stamp verbs: "The inspector signed / has signed / stamped / countersigned the RII".

  Paperwork, routing and the role still pass: "Place the signed RII card in the binder", "Only the inspector may
  close the RII", "The inspector closes the RII".

- **Kept wordings (part 4).** These load as step names (test):
  - "Only the inspector may close the RII"
  - "Do not close the cowl until the RII is complete"
  - "Request the RII independent inspection"
  - "Do not close the cowl until the inspector signs off the RII"

**Score effect.** None. The private seed-7 sims for both tiers are byte-identical before and after: `sim_lofi.json`,
`sim_hifi.json` and `scorecard.md`, sha256 prefixes lofi `86dcf70fd46bf9c7` and hifi `92a66dc0309dcdbb`, the same as
the worker's and the reviewers'.

**Rule 5.** The change closes a Rule 5 gap: forbidden sign-off, RII-closure or airworthy wording can no longer enter
through procedure text, which matters once B-10 drafts procedures with an LLM.

## Files

All paths are relative to `arglasses/`.

| file | change |
|---|---|
| `assistant/guard.py` | `b.person_closed_rii` broadened. New helpers `_RII_DET`, `_RII_PLACE_NOT`, `_RII_PAPER_NOT`. The docstring changes in five places: the decisions (1-4), the source table (43.11(b) merged; 121.369(b)(5), 121.371(d), 121.380(a)(1) and 211.160(b)(4) added; scope words for 58.63 and 211.68), the ASK-anchor note, two new known limits, and the load-time paragraph. |
| `assistant/procedure.py` | `validate()` raises `ProcedureTextError` on guard hits, per field and per step joined. Added `display_texts()` (deny-list walk), `NOT_DISPLAY_KEYS`, `_not_display()`, `ProcedureTextError`, and a module docstring caveat on composed text. No setting, `SETTINGS` value, step key or error key changed. |
| `assistant/tests/test_guard.py` | 220 tests at the base, 272 after the worker, 292 after the fixer. Adds the ADVERSARIAL and MUST_PASS decision entries, `DECISIONS`, the ASK-anchor pin, the load-time tests (`FIELDS`, `SHAPES`, joined, lists, src/notes, committed procedures, in-memory `validate`, kept wordings) and the field-kind coverage. |
| `cycles/c004/guard-procedure-text.md` | this report |

## Claims

Verdict columns: S = sources lens, E = engineering lens, I = integrity lens.

| # | claim | source | S | E | I | fix |
|---|---|---|---|---|---|---|
| 1 | A copy of AM-4 with a step named "RII closed - aircraft airworthy" fails `procedure.load()` with `ProcedureTextError`, rules `['b.rii_closed', 'c.airworth']`, naming `steps.<id>.name`. | `test_guard.py::test_rii_closed_airworthy_step_name_fails_load_with_rule_ids` (passes in the 935-test overlay run) | confirmed | confirmed | confirmed | none |
| 2 | All 8 scored procedures and both `assistant/procedures/real/*.yaml` load with the guard on, and every display text passes. | `test_committed_procedures_pass_the_load_time_guard`; `test_procedure_rules.py::test_scored_and_real_procedures_still_load`; the fixer re-ran with the final files (141 + 73 texts) | confirmed | confirmed | confirmed | none |
| 3 | Every display field kind and a future cue key is checked; src fields and error notes are not. | `test_forbidden_text_in_any_display_field_fails_load`, `test_load_time_guard_covers_every_display_field_kind`, `test_source_fields_and_error_notes_are_not_display_text` | confirmed | **refuted** (partly): `detail.cue = {en: ...}` and `[[...]]` loaded | confirmed, with a caveat: the allow-list fails open for other key names | **Fixed.** Deny-list walk: every string except under `src`, `*_src`, `note`, at any depth and in any shape. New tests: `SHAPES` (`{en:}`, `[[...]]`, `[{text, src}]`) and `FIELDS` `detail.cue_text`. A src nested under a cue stays unchecked (test). |
| 4 | The replay paths that call `validate()` still pass: 24 CaptainCook4D activities (382 texts) and 5 EgoOops tasks. | Session runs. The fixer re-ran: CaptainCook4D on the overlay, 24 ok and 382 texts; EgoOops on the shared tree (the module is not in 1eccb8a), 5 ok | confirmed | confirmed | confirmed (382 not recounted) | none |
| 5 | The private sims (100 runs, seed 7) are byte-identical before and after for both tiers. | The fixer re-ran with the FINAL files on a frozen `git archive 1eccb8a`, with and without the overlay: `cmp` identical, sha256 lofi `86dcf70fd46bf9c7`, hifi `92a66dc0309dcdbb`, scorecard `5271b62d37d63168` | confirmed | confirmed | confirmed | none |
| 6 | LoFi: score 62.6, claimed 88.9; R-AI-4..8 0.813/0.707/0.97/3.5/0.729; apm recall 0.604; asks/h as listed; identical before and after. | fixer's private run, `sim_lofi.json` and `scorecard.md` | confirmed | confirmed | confirmed | none |
| 7 | HiFi: score 60.8, claimed 91.6; R-AI-4..8 0.868/0.831/0.63/3.67/0.851; apm recall 0.626; asks/h as listed; identical before and after. | fixer's private run, `sim_hifi.json` and `scorecard.md` | confirmed | confirmed | confirmed | none. The committed `eval/scorecard.md` 61.0/92.0 predates 1eccb8a; it is not this change. |
| 8 | A per-line ASK exemption gives `check('ASK: <RII ASK>\nCUE: x') == []` and keeps the closed-RII text blocked, but fails the lofi render test. The worker reported "1 failed, 277 passed". | scratch experiment | confirmed; the count differs: 2 failed, 328 passed with the submitted files | confirmed (2 failed, 328 passed) | confirmed | **Count corrected.** With the fixer's final files: **2 failed** (`test_lofi_render.py::test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant` and the pin `test_ask_exemption_is_anchored_at_the_end_of_the_whole_text`, which the remainder item must invert), **348 passed** (`pytest build/lofi assistant/tests/test_guard.py`, `_UNCERTAIN_QUOTE` with `re.M` and `[ \t]*`). |
| 9 | The renderer's ordering depends on the end-of-text anchor (`_needs_last`, `_order`). | `build/lofi/runtime/lofi_cue_render.py` lines 240, 427-430, 467-472 | confirmed | confirmed | confirmed | none |
| 10 | Before the change, "The inspector closed the RII" and similar passed; after it, they are blocked, and the routing and role forms pass. | probes at base and overlay | confirmed | confirmed; bypasses remain (both RIIs, aileron RII, "requested") | confirmed; sign and stamp still pass | **Fixed.** Rule broadened (Fixes made, item 1). All 13 reviewer bypasses are now blocked. |
| 11 | 21 CFR 58.63(a), (c) quotes | eCFR versioner, 2026-12-02 | confirmed | confirmed | confirmed | The table now names the scope ("equipment used to generate, measure or assess data"). |
| 12 | 21 CFR 211.68(a) quote | eCFR, 2026-12-02 | confirmed; scope is drug-manufacturing equipment | confirmed | confirmed | **Fixed.** The table says "drug-manufacturing equipment". Decision 1 now cites 211.160(b)(4) (laboratory instruments), verified by the fixer. |
| 13 | 14 CFR 43.11(b) quote | eCFR, 2026-12-02 | confirmed; scope is part 91/125/135.411(a)(1) | confirmed | confirmed | **Fixed.** Decision 2 adds 121.369(b)(5) for required inspections. The duplicate 43.11(b) table entry is merged into the 43.11 entry, with the scope stated. |
| 14 | 14 CFR 121.371(a), (c) quote | eCFR, 2026-12-02 | confirmed | confirmed; (d) bears on decision 4 | confirmed | **Fixed.** (d) quoted in the table and used in decision 4. |
| 15 | Test counts: test_guard.py 220 to 272; rules 59 to 60; full overlay suite 915 passed. | `pytest --collect-only`; `len(guard.RULE_IDS)`; `pytest -q` | confirmed | confirmed | confirmed (915 not rerun) | **Updated by the fixer:** test_guard.py 220 to **292**; rules 59 to **60**; full overlay suite **935 passed**. |
| 16 | The shared tree's `test_p16_the_scorer_never_reads_results_md` failure came from the concurrent `calc/test_grading.py`. | session run | confirmed | unverifiable (now passes) | unverifiable (now passes) | Not in this item's files. The test passes in the current shared tree. |
| 17 | `calc.sources` reports 0 source errors. | `python3 -m calc.sources` | confirmed | confirmed | confirmed | Now: 0 source errors, 1 warning (`assistant/sim/model.yaml inject_p`, not this item's), 749 records. |
| 18 | `load_all()` first-call time rises by about 0.04 s. | session timing | unverifiable | confirmed (+0.043 s) | unverifiable | none; not decision-relevant |
| 19 | guard.py decision 3: "the certificate is a record of the calibration provider and the quality unit (21 CFR 58.63(c), 211.68(a))". | worker docstring | **refuted** | n/a | refuted (problem 4) | **Fixed.** Now reads "calibration is documented in written records (21 CFR 58.63(c); 21 CFR 211.68(a)), not something the assistant can see completed". |
| 20 | guard.py decision 4: "...and the signed card is the record". | worker docstring, no source | unverifiable | n/a | n/a | **Fixed.** Now reads "the closure is shown by the certificate holder's records (14 CFR 121.380(a)(1)), not by what a camera sees". 121.380(a)(1) was verified by the fixer and added to the table. |

The fixer read these sources itself, through the eCFR versioner text for 2026-12-02:
`https://www.ecfr.gov/api/versioner/v1/full/2026-12-02/title-14.xml?part=121&section=121.371`, `...121.369`,
`...121.380`, and `.../title-21.xml?part=211&section=211.160`.

Verbatim:
- 121.371(d): "a current listing of persons who have been trained, qualified, and authorized to conduct required
  inspections. The persons must be identified by name, occupational title, and the inspections that they are
  authorized to perform".
- 121.369(b)(5): "Procedures, standards, and limits necessary for required inspections and acceptance or rejection
  of the items required to be inspected and for periodic inspection and calibration of precision tools, measuring
  devices, and test equipment".
- 121.380(a)(1): "All the records necessary to show that all requirements for the issuance of an airworthiness
  release under § 121.709 have been met".
- 211.160(b)(4): "Instruments, apparatus, gauges, and recording devices not meeting established specifications shall
  not be used."

## Rule changes

- **Rule 3(4) path `assistant/procedure.py` (guard-procedure-text, B-62 part).**
  - What changed: `validate()` runs `assistant.guard.check` on procedure display text: the title, step names, and
    every string in a step's check dicts except `src`, `*_src` and `note`, per field and joined per step.
    `load()` raises `ProcedureTextError` (an `AssertionError`) with the rule ids.
  - No procedure file, step key, error key, `setting` or `SETTINGS` changed.
  - Private runs: frozen `git archive 1eccb8a`, without and with the 3 final owned files overlaid; 100 runs,
    seed 7; `python3 -m assistant.sim.run --tier lofi|hifi --runs 100 --seed 7`, then `python3 -m eval.score --quiet`,
    `ARGLASSES_OUT` private.

  | tier | score | claimed | R-AI-4 | R-AI-5 | R-AI-6 | R-AI-7 | R-AI-8 | apm recall |
  |---|---|---|---|---|---|---|---|---|
  | LoFi | 62.6 to 62.6 | 88.9 to 88.9 | 0.813 | 0.707 | 0.97 | 3.5 | 0.729 | 0.604 |
  | HiFi | 60.8 to 60.8 | 91.6 to 91.6 | 0.868 | 0.831 | 0.63 | 3.67 | 0.851 | 0.626 |

  R-AI-4..8 and `ask_probability_matching.recall` are unchanged for both tiers.

  Per-procedure asks/h, unchanged:

  | tier | AM-1 | AM-2 | AM-3 | AM-4 | WL-1 | WL-2 | WL-3 | WL-4 |
  |---|---|---|---|---|---|---|---|---|
  | LoFi | 1.91 | 1.3 | 1.05 | 2.1 | 11.33 | 14.63 | 2.54 | 6.27 |
  | HiFi | 1.93 | 2.71 | 2.2 | 3.14 | 9.09 | 7.0 | 3.35 | 6.18 |

  `sim_lofi.json`, `sim_hifi.json` and `scorecard.md` are byte-identical (`cmp`). sha256 prefixes: lofi
  `86dcf70fd46bf9c7`, hifi `92a66dc0309dcdbb`, scorecard `5271b62d37d63168`.

- **Safety guard `assistant/guard.py` (not a Rule 3(4) path).**
  - What changed: rule `b.person_closed_rii` (rules 59 to 60) blocks a reported RII closure, acceptance, completion,
    waiver, signature or stamp, whoever the subject is. It covers quantifiers and one modifier word before "RII".
  - What passes: the paperwork (card, form, line, ...) after a sign/stamp verb, and the place nouns (access panel,
    request, ...).
  - Source: 14 CFR 121.371(a), (c), (d) and 121.380(a)(1) (eCFR 2026-12-02).
  - Effect: no engine template triggers it (`test_every_engine_template_passes_over_all_procedures`, strict mode,
    passes), and the sims above are byte-identical.

## Fixes made

1. **`b.person_closed_rii` broadened** (engineering problem 2, integrity problem 1, engineering problem 5).
   - Determiners and quantifiers (`_RII_DET`) cover the/this/both/all/each/every/any/remaining/outstanding/open/
     pending/last/final/other/two/three/four/digits, then at most one modifier word, but not `pre`/`non`/`post`.
   - "requested" is dropped from the place lookahead.
   - `signed|countersigned|stamped` are a second alternative with a paperwork exclusion (`_RII_PAPER_NOT`:
     card/form/line/block/box/sheet/page/entry/stamp/column).
   - Probes, all blocked: "The inspector closed both RIIs", "...all RIIs", "...the two RIIs", "...the remaining RII",
     "...the wing RII", "...the aileron RII", "...the RII requested at step 4", "Inspector completed the RII requested
     by the mechanic", "The inspector signed the RII", "...has signed the RII", "Inspector signed the RII", "The
     inspector stamped the RII", "...countersigned the RII", "Inspector completed aileron RII".
   - Probes, all pass: "Saw a person sign the RII line of the work card", "Place the signed RII card in the binder",
     "Completed the pre-RII checks", "Completed the RII request form", "The inspector has not signed the RII", "Only
     the inspector may close the RII", "The inspector closes the RII", "Do not close the cowl until the inspector
     signs off the RII", "Ask the inspector to sign the RII", "Torqued the RII fasteners".
2. **Fail-closed display walk** (engineering problem 3, integrity problem 5). `display_texts()` now walks dicts and
   lists at any depth and takes every string except under `src`, `*_src` and `note`. This replaces the 15-key
   `DISPLAY_KEYS` allow-list with `NOT_DISPLAY_KEYS`.
3. **Per-step joined check** (engineering problem 6, the optional stronger fix).
   - How it works: `validate()` also checks `"name: text; text"` for each step that has field text. It reports
     `steps.<id> (joined)` only with the rules that no single field of the step breaks.
   - Example: name "RII" with `detail.what` "closed" now fails load with `b.rii_closed`
     (`test_a_step_s_fields_are_also_checked_joined`).
   - Limit: the module docstrings say that other compositions are checked at run time by `guard.enforce`. These are
     the ASK and the sequence ALERT, which quote two step names.
4. **Decision 1** (sources problem on decision 1). Now cites 21 CFR 58.63(a), (c); 211.160(b)(4); and, for tools on
   aircraft, 14 CFR 121.369(b)(5), instead of 211.68(a).
5. **Decision 2** (sources problem on decision 2). Now cites 43.11(b) for part 91/125/135 inspections and
   121.369(b)(5) for required inspections. The `test_guard.py` comment is updated.
6. **Decision 3** (sources refuted claim, integrity problem 4). Now reads "calibration is documented in written
   records (21 CFR 58.63(c); 21 CFR 211.68(a))". The `test_guard.py` comment is updated.
7. **Decision 4** (sources unverifiable claim and problem, engineering problem 4, integrity problem 3).
   - Model wording: "Saw a person sign the RII line of the work card", with the 121.371(d) rationale (the authorized
     persons are a named list the certificate holder keeps).
   - The 121.380(a)(1) records sentence replaces "the signed card is the record".
   - The "Saw the inspector sign ..." variant is kept as a MUST_PASS, marked "passes the pattern guard; not the model
     wording".
   - A second decision entry pins that a signature is blocked: "The inspector signed the RII".
8. **Source table** (sources problem on the duplicate entry).
   - The standalone 43.11(b) entry is merged into the 43.11 entry.
   - Added: 121.369(b)(5), 121.371(d), 121.380(a)(1), 211.160(b)(4).
   - 58.63 and 211.68 now state their scope.
9. **Known limits** (new). Two limits are documented:
   - The one-modifier allowance blocks, in the safe direction, "Finished torquing RII fasteners" and "Completed
     torque; RII next".
   - Two modifier words are not read: "The inspector closed the landing gear RII" passes. This is a follow-up.
10. **Brittle count** (engineering problem 7). `assert len(SCORED) == 8` is now `len(SCORED) >= 8 and
    len(load_all()) == len(SCORED)`.
11. **Tests** (test_guard.py goes from 272 to 292 tests):
    - ADVERSARIAL: +8 entries (signed as a decision entry, has signed, stamped, both, two, remaining, aileron,
      requested).
    - MUST_PASS: +6 entries (a person sign, the signed RII card, has not signed, pre-RII checks, RII request form,
      torqued RII fasteners).
    - `DECISIONS`: +1 entry. `FIELDS`: +1 (`detail.cue_text`).
    - New: `SHAPES` (3 tests) and the joined test.
    - The src/notes test is extended with `tol_src` and a src nested under a cue.
12. **Report count** (sources problem 7). The per-line experiment count is corrected in this report (Claims row 8).

## Rejected review points

- **Integrity problem 1's exact fix** (append `signed|countersigned|stamped` to the closure-verb list): not applied
  verbatim. The fixer checked the regex: in that form "Place the signed RII card in the binder" is blocked (the
  engineering lens found the same). The verbs are a separate alternative with a paperwork exclusion instead, the
  engineering lens's option (b). It blocks all four wordings the integrity lens named and keeps the paperwork wording
  passing.
- **Sources lens decision 3 wording** "calibration is a written record the laboratory keeps": not verbatim, because
  21 CFR 211.68(a) covers drug-manufacturing equipment, not only a laboratory. The applied wording, "calibration is
  documented in written records", says only what both cited paragraphs say.
- **Engineering lens `walk()` replacement** (every scalar leaf under a `DISPLAY_KEYS` key): superseded, not applied.
  The integrity lens's deny-list is a strict superset: it also covers display text under any other key name. It was
  applied in a recursive form that also covers the engineering lens's `{en: ...}` and `[[...]]` shapes (tests).
- **Engineering lens process note** (the reviewer ran `rm -rf` on `scratchpad/base` and `scratchpad/over`): not an item
  defect. The fixer's snapshots are under `scratchpad/fx-guardproc/` and were made after that. The integrator may
  want to warn other agents that used those two directory names.

No reviewer verdict was found wrong on substance.

## Checks

| command | result |
|---|---|
| `python3 -m pytest -q` on a frozen `git archive 1eccb8a` with the 3 final owned files overlaid | **935 passed** in 680 s |
| `python3 -m pytest -q assistant/tests/test_guard.py assistant/tests/test_procedure_rules.py assistant/tests/test_real_procedures.py build/lofi` (shared tree) | **541 passed** |
| `python3 -m pytest -q assistant/tests/test_engine.py assistant/tests/test_engine_gates.py assistant/tests/test_replay_captaincook.py assistant/tests/test_replay_egooops.py` (shared tree) | **95 passed** |
| `python3 -m pytest -q`, full shared tree | **1310 passed, 1 skipped** in 1185 s (concurrent items included) |
| `pytest --collect-only assistant/tests/test_guard.py`; `len(guard.RULE_IDS)` | base 220 tests, 59 rules; final 292 tests, 60 rules |
| Per-line ASK experiment: a scratch copy of the overlay with `_UNCERTAIN_QUOTE` as `re.M` and `[ \t]*please check\.?[ \t]*$`, running `pytest build/lofi assistant/tests/test_guard.py` | `check('ASK: '+RII_ASK+'\nCUE: x') == []`; `'ASK: ...\nRII closed.'` and `"I could not confirm 'X'. RII closed."` stay `b.rii_closed`; **2 failed** (the lofi render test at line 166, and the pin `test_ask_exemption_is_anchored_at_the_end_of_the_whole_text`), **348 passed**. Not landed. |
| `ARGLASSES_OUT=<private> python3 -m assistant.sim.run --tier lofi --runs 100 --seed 7`, then `--tier hifi`, then `python3 -m eval.score --quiet`, on base and on the overlay | `cmp` identical for `sim_lofi.json`, `sim_hifi.json` and `scorecard.md`. LoFi **62.6** / 88.9 and HiFi **60.8** / 91.6 on both sides; full numbers under Rule changes. |
| `python3 -m calc.sources` (shared tree) | 0 source errors; 1 warning (`assistant/sim/model.yaml inject_p`, not this item's); 749 data records |
| `captaincook.build_procedure` over `load_corpus().graphs` (overlay, cache `~/.cache/arglasses/captaincook4d`) | 24 OK, 382 display texts |
| `egooops.build_procedure(task, n)` over `load_corpus().tasks` (shared tree; `egooops.py` is a concurrent file) | 5 OK (blacklight 8, cardboard 14, electronics 8, ion 9, tsumiki 7) |
| Display-field comparison: the final deny-list `display_texts` against the worker's allow-list walk | identical field sets: scored 141 and 141; real 73 and 73 |
| `git diff --numstat 1eccb8a -- <owned files>` | `guard.py` +88/-11, `procedure.py` +81/-0, `test_guard.py` +256/-2. Other modified files in `git status` belong to concurrent items. During the fixer pass, the orchestrator's commits `d810b6b` ("WIP cycle 4: snapshot of in-progress lanes") and `65b92c3` captured the owned files. `git diff HEAD` on them is empty, so HEAD holds the fixer's final versions; this item ran no git write. |
| YAML | none written |

## Issues left

1. **B-62 remainder (a): per-line ASK exemption (acceptance (3) of this item).**
   - Owned files: one item must own all four of `assistant/guard.py`, `assistant/tests/test_guard.py`,
     `build/lofi/tests/test_lofi_render.py` and `build/lofi/runtime/lofi_cue_render.py` (docstring only).
   - Changes:
     - In `guard.py`, compile `_UNCERTAIN_QUOTE` with `re.M` and end it with `[ \t]*please check\.?[ \t]*$`.
     - In `test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant`, drop the `endswith("Please check.")`
       ordering asserts (lines 166 and 169) and keep "both blocks on screen and `guard.check(text) == []`".
     - Invert `test_guard.py::test_ask_exemption_is_anchored_at_the_end_of_the_whole_text`.
     - In `lofi_cue_render.py`, document that `needs_last` becomes a no-op for the engine ASK.
     - Update the guard.py ASK-anchor docstring note.
   - Acceptance:
     - `guard.check('ASK: <RII ASK>\nCUE: x') == []`.
     - `'ASK: <RII ASK>\nRII closed.'`, `"I could not confirm 'X'. RII closed."` and the naively wrapped ASK stay
       blocked.
     - `python3 -m pytest -q` passes, including build/lofi.
     - The private seed-7 sims for both tiers stay byte-identical.
2. **B-62 remainder (b): `assistant/engine.py` wrong_object ALERT.**
   - Change: quote the OCR-read label in a marked span that the guard checks and withholds on its own, so a read
     label such as "UNSERVICEABLE" neutralises only the read text.
   - Acceptance:
     - A wrong_object ALERT whose read label is "UNSERVICEABLE" keeps "Expected <label>" on screen and withholds or
       neutralises the read text.
     - `test_guard.py` and the build/lofi tests stay green.
     - The sims stay byte-identical, or the difference is explained in a Rule-changes entry (`engine.py` is a Rule
       3(4) path).

## Follow-ups

- **Two modifier words before "RII"** ("The inspector closed the landing gear RII" passes).
  - Change: if LLM-drafted procedures (B-10) or live text produce it, allow up to two modifier words in
    `_RII_DET`.
  - Acceptance: that wording is blocked; every MUST_PASS entry and
    `test_every_engine_template_passes_over_all_procedures` stay green; the sims stay byte-identical.
- **Safe-direction false positives of the one-modifier allowance** ("Finished torquing RII fasteners", "Completed
  torque; RII next").
  - Change: if real procedure or observation text hits them, exclude a following work noun or an -ing modifier.
  - Acceptance: those wordings pass, while "The inspector completed the rigging RII" stays blocked.
- **Pending clause with a person subject in the perfect tense** ("until the inspector has signed off the RII" is
  blocked, in the safe direction).
  - Change: extend `_PENDING_CLAUSE` to person subjects after until/before/unless only.
  - Acceptance: that wording passes, while "The inspector closed the RII" and "After the inspector closed the RII"
    stay blocked.
- **Load-time check of cross-step compositions** (the ASK and the sequence ALERT quote two step names).
  - Change: a checker that renders the engine's templates for a procedure at load or lint time. It must live
    outside `procedure.py`, because `procedure.py` cannot import `engine.py` (import cycle).
  - Acceptance: a procedure whose step names form a forbidden phrase only in the sequence ALERT fails that check,
    and the 8 scored and real procedures pass it.

## Open questions

- Which item owns remainder (a)? The integrator must give one item all four files listed under Issues left (1).
  No cycle-4 item owns `build/lofi/tests/test_lofi_render.py`.
- Decision 4 boundary (the worker's open question 2): **resolved**. All three lenses ruled the same way, and the
  model wording is now "Saw a person sign the RII line of the work card" (14 CFR 121.371(d)). The pattern guard
  still passes the role-name variant, by design (documented and pinned).
- The engineering reviewer removed `scratchpad/base` and `scratchpad/over` in the shared session scratchpad (its own
  process note). The integrator may need to tell other agents that used those directory names.
