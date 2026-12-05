# Cycle 3 item grader-measured-ladder: Grader integrity: P2(a) valid measurements, P2(b) integration ladder, P11(c) named inputs, P1 DRYRUN rule (calc/sources.py)

Role: analyst. Backlog B-25, B-40. Rulings: `cycles/c003/rule-review/P2.md` (a)(b), `P11.md` (c), `P1.md` (grader
half). Worker, three red-team lenses (sources, engineering, integrity), then this fixer pass, all on 2026-12-05.

## Summary

`calc/sources.py` now holds one definition of a valid measurement, `measurement()`. `check()`, the record-src grader
and the ladder exemption all go through it.

- A `MEASURED:` src grades 1.0 only as `MEASURED: measurements/<tier>/<file>.yaml#<id>`, cited from a design of the
  same tier, whose record passes every P2(a) check and P1's serial, delivery and DRYRUN checks.
- Every other MEASURED src grades 0, and the lint names the failed clause. That covers `README.md`, `pyproject.toml`,
  `bench/` outputs and dry runs.
- `leaf_grade` caps the eight P2(b) ladder families at 0.75 unless a valid measurement of the leaf's own tier backs
  the leaf.
- `derived:` and `UNVERIFIED:` srcs must name an input (P11(c)), with `STRICT_DERIVED = False`.

The fixer closed every problem the red team confirmed that lies inside the item's files:

- tier binding (two lenses rated it major);
- `acquired` format, unit `serial`, and measured-after-delivery;
- DRYRUN behind a byte-order mark, and as a JSON key;
- readings symlinks;
- per-tier method ids;
- the first-token ladder hop;
- the tier-resolved `params:` leaves;
- the true/false-leaf guidance;
- the README inaccuracies;
- the report's wrong line numbers and the LoFi figure.

Two points are rule questions and are not implemented: UNVERIFIED with ASSUMED text, and code files as named inputs.
Both are documented and pinned by tests.

Score effect: an honest regression (Rule 4) from the ladder alone. On ee48086 plus this item's three files (sim 100
runs, seed 7):

| Tier | Before (score / claimed / evidence) | After | After, with grading-hygiene's whole-cell BOM grading |
|---|---|---|---|
| LoFi | 65.5 / 92.1 / 53.7% | 64.8 / 92.1 / 52.2% | 64.9 |
| HiFi | 59.4 / 89.2 / 50.6% | 59.0 / 89.2 / 49.1% | 59.0 |

On the committed 300-run sim, HiFi goes 59.6 -> 59.2. The fixer changes moved no leaf grade, on ee48086 or on the
working tree.

## Files

- `calc/sources.py`:
  - `measurement()`, `_measured()`, `_dryrun_flag()`, `_load_yaml()`, tier in `_Ctx` and `check()`;
  - `leaf_grade()`, with tier resolution and `_design_files_of()`;
  - ladder constants (`LADDER_CAP`, `LADDER_PREFIXES`, `LADDER_PATHS`, `on_ladder`, `_measured_backed`);
  - P11(c) (`_inputs`, `_named`, `STRICT_DERIVED`);
  - lint WARN lines (`lint_warnings`, `main`).
- `calc/test_grading.py`: 107 tests, all with tmp_path fixtures. No `measurements/` directory is created in the repo.
- `designs/README.md`: section "Source and BOM rules", covering the grade table, the MEASURED record, units.yaml,
  same tier, true/false leaves, DRYRUN, the model.yaml pilot form, the ladder, named inputs and `STRICT_DERIVED`,
  P5 `safety.z87`, P10 `kind`, and the P11(b) connected-tool predicate. The P5, P10 and P11(b) code lands with
  grading-hygiene.
- This report.

No eval/ file, no YAML data file and no design file was written.

### Patches for the integrator (eval/ is not this item's)

1. `eval/test_sources.py:9`. Replace
   `    assert check("UNVERIFIED: forum post")[0] == 0.5`
   with
   `    assert check("UNVERIFIED: forum post")[0] == 0.0  # P11(c): an UNVERIFIED src naming no input grades 0`.
   Optionally add after it:
   `    assert check("UNVERIFIED: search extract of https://www.raspberrypi.com/documentation/")[0] == 0.5`.
2. `eval/score.py` docstring **lines 13-14**. The worker's report said 15-16; two lenses refuted that. Line 13 starts
   `Evidence grade of an input: 1.0 sourced or measured, 0.5 unverified, 0.0 assumed.` and line 14 ends
   `assistant/sim/model.yaml.`. Replace the two lines with:
   ```
   Evidence grade of an input (calc.sources.leaf_grade): 1.0 sourced, or a valid measurement record of the tier's own
   unit (calc.sources.measurement, P2(a)); at most 0.75 for an integration-ladder leaf not yet measured (P2(b)); 0.5
   unverified or derived (0 for an UNVERIFIED src naming no input or a derived src naming an ASSUMED input, P11(c));
   0.0 assumed. Simulated metrics take half their grade from the design's perception inputs and half from
   assistant/sim/model.yaml.
   ```
3. **Land with grading-hygiene.** Its `calc/metrics.py` `bom_cell_grade` grades UNVERIFIED and derived BOM cells
   whole. Without it, HEAD `metrics.py:275` grades `check("UNVERIFIED:")` = 0 for the LoFi Camera Module 3 line.
   That costs LoFi 0.1 and breaks P1 build-trigger condition (a), "no BOM line grades 0". If grading-hygiene does not
   land, change `metrics.py:275` to grade a cell starting UNVERIFIED or DERIVED whole.
   - Checked on the working tree: `metrics.bom_cell_grade` gives no LoFi line at 0.
   - The one HiFi zero is `luxonis-oak-ffc-imx378-af`: its `price_src` is ASSUMED and the BOM price $99 differs from
     the record's $84.99. That is a hifi-rev2 data matter, not this item's.

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens. "-" means the lens did not check the claim.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | Under HEAD rules, `check('MEASURED: README.md')` and `check('MEASURED: pyproject.toml')` graded 1.0. Now both grade 0 with "MEASURED (a) form". | ee48086 `calc/sources.py` `_measured()` (file exists only); `test_repo_files_are_not_measurements` | confirmed | confirmed | confirmed | none |
| 2 | Part (1)+(2), 100 runs, seed 7: LoFi 65.5/92.1/53.7% -> 64.9/92.1/52.2%, HiFi 59.4/89.2/50.6% -> 59.0/89.2/49.1%. This matches P2.md. | private ee48086 copies; `parts.py no_p11c` | confirmed (the three files alone give LoFi 64.8) | confirmed | confirmed (300-run) | Rules-changes text now gives 64.8, and 64.9 with whole-cell BOM grading. Re-run by the fixer: identical. |
| 3 | On the committed 300-run `eval/sim_*.json` (seed 7, 300 runs): HiFi 59.6 -> 59.2, LoFi 65.5 -> 64.9. | ee48086 `eval/sim_*.json` scored in a private `ARGLASSES_OUT` | confirmed (LoFi 64.8 with the files alone) | confirmed | confirmed | Report gives LoFi 64.8 with the files alone, 64.9 with whole-cell BOM. Fixer re-run: HiFi 59.6/89.4/50.6% -> 59.2/89.4/49.1%. |
| 4 | P11(c) with the flag off changes no params or model.yaml leaf grade at HEAD. Its only effect is LoFi 64.9 -> 64.8, from HEAD `metrics.py` grading the first token of the Camera Module 3 BOM cell. | per-leaf diffs; `designs/lofi/bom.csv:6` | confirmed | confirmed | confirmed | none |
| 5 | STRICT_DERIVED=True preview: LoFi 64.4 / 51.5%, HiFi 56.3 / 45.3%. | 100-run sim | confirmed | confirmed | - | Fixer: 64.5 / 56.3 with whole-cell BOM. On the working tree (concurrent re-cites landed) the flip changes nothing: 63.0 / 60.8 both ways. |
| 6 | Ladder-capped leaves (1.0 -> 0.75). LoFi: `latency.fast.ocr_detect`, `latency.fast.ocr_recognize`, `mass.head.display_glasses`, `mass.head.camera`. HiFi: `latency.fast.infer`, `latency.vlm.vit`, `latency.vlm.prefill`, `mass.head.tracker_oak_d_sr`, `power.items.compute`. | per-leaf diff; P2.md "4 LoFi ... 5 HiFi" | confirmed | confirmed | confirmed | none |
| 7 | Row grades under the ladder. LoFi: R-AI-1 0.5 -> 0.438, R-AI-4..8 0.413 -> 0.405, R-WER-1 0.357 -> 0.286. HiFi: R-AI-1 0.5 -> 0.464, R-AI-2 0.667 -> 0.583, R-AI-4..8 0.42 -> 0.409, R-WER-1 0.333 -> 0.306, R-WER-2 0.375 -> 0.344. P11(c) moves only LoFi R-BUD-1. | scorecard evidence column | confirmed | confirmed | - | none |
| 8 | Exploit control: relabelling performance leaves as `MEASURED: designs/<tier>/design.md` gave +7.8 / +5.9 under HEAD rules. It now gives -8.3 / -6.5. | `scratchpad/gml/exploit.py` | confirmed | confirmed | unverifiable (not re-run) | Fixer re-ran it with the final files: base 65.5 -> 73.3 (+7.8) and 59.4 -> 65.3 (+5.9); new 64.8 -> 56.5 (-8.3) and 59.0 -> 52.5 (-6.5). |
| 9 | New WARNs, the cycle-4 re-cite list. LoFi: `camera.exposure_ms`. HiFi: `display.fov_h_deg`, `display.virtual_image_m`, `latency.fast.render`, `latency.vlm.render`, `mass.head.optical_engines`, `mass.head.near_focus_lenses`. Model: `inject_p`. | `python3 -m calc.sources` on ee48086 + files | confirmed (keep `fov_diag_deg`) | confirmed | confirmed | Recomputed after the design items: the working tree now shows only `assistant/sim/model.yaml inject_p`. lofi-rev1-2 and hifi-rev2 re-cited the other seven, and HiFi `fov_diag_deg` now names `params:display.fov_h_deg` and `params:display.fov_v_deg` (`designs/hifi/params.yaml:25`). |
| 10 | `python3 -m calc.sources` on the working tree: 0 errors, 8 warnings. | run 2026-12-05 | confirmed | - | count stale (2) | Now 0 errors, 1 warning (`inject_p`), 707 records. |
| 11 | pytest. Working tree: only `eval/test_sources.py:9` fails. ee48086 + 3 files + line-9 patch: 376 passed. | pytest | confirmed | confirmed | confirmed | Now: working tree 774 passed, 1 failed (`eval/test_sources.py:9`). ee48086 + final files + patch: 400 passed (24 new tests). |
| 12 | P5 condition 3 (a MEASURED z87 src under `build/<tier>/safety/`) cannot pass under P2(a). | `measurement()` form and citing-value clauses; CYCLE.md "No log backs safety.z87" | confirmed | confirmed | confirmed | none; stated in README |
| 13 | `PILOT_FORM_GRADE = 0.5` is a POLICY-ASSUMED choice; P2.md sets no grade for a passing pilot src. | P2.md (a) model.yaml bullet | confirmed | confirmed | confirmed (no new lever) | none; open question below |
| 14 | grading-hygiene's `metrics.py` calls are compatible with the new signatures. | `calc/metrics.py` (working tree) | confirmed | confirmed | confirmed | The new `tier=` keyword is optional; `leaf_grade(leaf)` still works. |
| 15 | p95 is linear interpolation (numpy default, type 7); readings 1..20 give 19.05. | `_p95`; `test_p95_is_linear_interpolation` | confirmed | confirmed | confirmed | none |
| 16 | The `eval/score.py` docstring patch goes on lines 15-16. | worker report | - | **refuted** (lines 13-14) | **refuted** (lines 13-14) | Corrected to lines 13-14 above. |
| 17 | No `measurements/` directory is created; tests use tmp_path only. | `ls arglasses/measurements`; `_tree(tmp_path)` | confirmed | - | - | still true |

Tallies of per-lens verdicts: sources 16 confirmed; engineering 14 confirmed and 1 refuted; integrity 12 confirmed,
1 refuted and 1 unverifiable. The fixer has since re-verified the unverifiable one (#8).

## Rule changes

Text for the integrator's "Rule changes" entry:

> P2(a)(b), P11(c) and the P1 grader half (item grader-measured-ladder; cycles/c003/rule-review/P2.md, P11.md,
> P1.md). calc/sources.py `measurement()` is the one definition of a valid MEASURED src. A valid src is a
> `measurements/<tier>/<file>.yaml#<id>` record cited from a design of the same tier. The record has all ten fields,
> stat within 1%, and the tier's method id (LoFi M<n>, HiFi FM-<n>) in its design.md. Its unit is listed in
> units.yaml with a serial, an `acquired` field ('<vendor/order> <ISO date>' or 'owned') and a BOM bom_ref. The
> reading date is not before the acquired date, and the citing value is within 2%. Every other MEASURED src grades 0
> with the clause named, and so does any file marked DRYRUN (by its first line or by a DRYRUN key).
>
> calc.sources does not check that a record was first committed after STATE.md records delivery, nor that its
> readings are honest. Those remain integrity red-team checks on every new record (CYCLE.md "Dry runs are not
> measurements"). model.yaml MEASURED srcs must sit under measurements/pilot/<tier>/ (a form check only). They grade
> PILOT_FORM_GRADE 0.5 (POLICY-ASSUMED) until B-46/B-47.
>
> Integration ladder: latency.fast.\*, latency.vlm.\*, tracking.motion_to_photon_ms, mass.head.\*, power.items.\*,
> power.battery_wh, power.conversion_eff and audio.asr_noise_dba are capped at LADDER_CAP 0.75 (POLICY-ASSUMED;
> replacement rule in P2.md (b)) unless a valid measurement of the same tier's unit backs them.
>
> P11(c): derived: and UNVERIFIED: srcs must name an input; STRICT_DERIVED = False.
>
> Private before/after (ee48086 plus this item's three files, sim 100 runs, seed 7):
> - LoFi 65.5 / 92.1 / 53.7% -> 64.8 / 92.1 / 52.2%. It is 64.9 once grading-hygiene's whole-cell BOM cell grading
>   lands, which meets P2.md's 64.9 within ±0.2.
> - HiFi 59.4 / 89.2 / 50.6% -> 59.0 / 89.2 / 49.1%. On the committed 300-run sim, HiFi 59.6 -> 59.2.
> - Claimed is unchanged.
>
> The scorecard 'sourced' count is the number of leaves at grade 1.0. Ladder-capped leaves now grade 0.75 and drop
> out (LoFi 18/67 -> 14/67, HiFi 15/79 -> 10/79) with no src changed. This is an honest regression (Rule 4): vendor
> figures for 9 integration leaves no longer grade as measurements of our own unit, and no design value changed.
> Relabelling performance leaves as `MEASURED: <repo file>` paid +7.8 / +5.9 points under the old rules and now
> costs -8.3 / -6.5. Re-base the cycle-2 history line on this entry.

Entries for the rule-changes list:

1. **P2(a) and P1 grader half** (`measurement()`). Valid only as above. Every other MEASURED src, and any DRYRUN-marked
   file, grades 0. model.yaml MEASURED srcs: `measurements/pilot/<tier>/`, `PILOT_FORM_GRADE` 0.5 (POLICY-ASSUMED).
   Score effect: none (no MEASURED src exists in designs, data or model.yaml).
2. **P2(b) integration ladder** (`leaf_grade`). `LADDER_CAP = 0.75`, POLICY-ASSUMED, with P2.md's replacement rule
   in the code comment. Effect: LoFi -0.7 (or -0.6 with whole-cell BOM), HiFi -0.4. Honest regression (Rule 4).
3. **P11(c) named inputs** (`check()` for params, BOM and model.yaml srcs). Effect: none once whole-cell BOM grading
   lands.
4. **Fixer additions.** Each implements adopted text: P2(a) "same <tier>" and "acquired (vendor and date, or owned)";
   P1 "names the unit serial" and "after delivery"; P1 DRYRUN. They are:
   - tier binding;
   - `acquired` format;
   - unit `serial`;
   - measured-after-delivery;
   - per-tier method ids;
   - DRYRUN behind a byte-order mark, and as a JSON or YAML key;
   - readings files kept inside the record's directory.

   Score effect: none (per-leaf grades identical before and after the fix, on ee48086 and on the working tree).

## Fixes made

Each fix names the reviewer problem it answers.

1. **Tier binding** (S1, E1 major, I1 major).
   - `_Ctx.tier`; `measurement(..., tier=)` returns "MEASURED (a) tier" when the path's tier differs from the citing
     design's tier.
   - `check(..., tier=)` defaults to `params.tier`. `_lint_all` passes the tier for BOM lines; params lint passes the
     `Params`.
   - `leaf_grade(..., tier=)` takes `params.tier`, else finds the tier on disk: the `designs/<tier>/params.yaml`
     holding a leaf with the same path and src. If both tiers hold one, the leaf is graded under each and the lower
     grade is kept, so the scorer never grades above what lint allows.
   - A data spec's own MEASURED src and a derived: MEASURED input stay tier-neutral. Only a measurement of the citing
     tier's unit lifts the ladder (`_measured_backed` keeps the tier).
   - Tests: `test_measurement_tier_must_be_the_citing_designs_tier`,
     `test_tier_found_on_disk_when_the_scorer_passes_no_params`.
2. **params: inputs resolved by tier** (I6). `_same_file_leaves` is replaced by `_design_files_of`. `params:` inputs
   use the resolved tier's file; an ambiguous leaf takes the min over both tiers. No current leaf is affected
   (per-leaf diff: 0 changes).
3. **`acquired` is checked** (S2, E6, I3). It must be text beginning `owned`, or text with an ISO date (not after
   today) plus vendor or order words. "TBD", "not yet", "TODO", "pending", "expected", `false`, `no`, a bare date
   and a YAML date object all fail with "MEASURED (a) acquired". A record dated before the acquired date fails with
   "MEASURED P1 delivery". Tests: `test_acquired_must_give_vendor_and_date_or_owned` (9 cases) and
   `test_acquired_owned_or_dated_and_measured_after_delivery`.
4. **Unit serial required** (S3, E11, I3). A missing, empty or boolean `serial` fails with "MEASURED P1 serial"; a
   numeric serial passes. Test: `test_unit_must_name_a_serial`. The README comment changes from "not graded" to
   "required".
5. **DRYRUN after a byte-order mark** (S4). `_first_line_dryrun` opens files as `utf-8-sig`. The DRYRUN test
   parametrize gains `'﻿# DRYRUN\n'` and `'﻿DRYRUN\n'`.
6. **DRYRUN as a key** (E5). `_dryrun_flag` catches a truthy `DRYRUN` key (any case) in the record file's top level,
   the record, units.yaml, the unit entry and a pilot file (parsed if at most 5 MB). These are the JSON
   `{"DRYRUN": true, ...}` outputs of `build/hifi/registration/*.py`. The header regex no longer matches
   `dryrun: false`. Test: `test_dryrun_key_flag_grades_zero`.
7. **Readings symlink** (E4). `_readings` rejects a file that resolves outside the record's directory. Test:
   `test_readings_file_may_not_link_outside`.
8. **Per-tier method id** (E7). `METHOD_ID` is now `{lofi: M<n>[-x], hifi: FM-<n>[-x]}`. HiFi "M2 screw" text no
   longer passes. Checked against both design.md files: LoFi uses M1-M28, HiFi uses FM-1..FM-21 for methods.
   Test: `test_method_id_is_the_tiers_own`. The `_tree` fixture gains a `tier=` parameter.
9. **Ladder exemption follows the first token of a hop** (E3), as check() does. New SYNTH record `meas-hop2`; test:
   `test_ladder_lift_follows_the_first_token_of_a_hop`.
10. **True/false leaves** (E2 major). README paragraph: `safety.retained` (LoFi M23, HiFi FM-15) cannot cite
    MEASURED, since `true` fails the 2% check. Until a ruling, log the trials as 1/0 readings with `stat: min` and
    cite `derived: M23 passed, MEASURED: measurements/<tier>/<file>.yaml#<id>` (0.5). `safety.z87` is never backed
    by a log. Test: `test_true_false_leaf_cannot_cite_measured`. The rule question is listed below.
11. **UNVERIFIED naming an ASSUMED input** (S5, E8, I2). The grade is unchanged (see Rejected review points).
    - Pinned by `test_unverified_naming_an_assumed_input_pins_the_adopted_text`; the test changes when P11 is amended.
    - README: the red team treats such a src as ASSUMED (Rule 3); closing the gap is a cycle-4 P11 question.
12. **Code and config files as named inputs** (S6). README: any existing repo file counts today. Name the leaves or
    the record instead. Whether code and config files stop counting before the flip is a cycle-4 P11 question.
13. **README corrections** (E9, E10, I4).
    - P10: "Any other `kind` value is a lint error (cycle 4, `calc/sources.py`)".
    - P11(b): `tool_ranges()` uses the entry `range` alone when the record has none (`assistant/sim/perception.py:155-156`).
    - New text on same tier, the checks list and the red-team-only checks.
14. **Report corrections**: the eval/score.py lines (#16), LoFi 64.8 vs 64.9 (S7), the 'sourced' count note (S9), the
    integration order (S8, I5), the recomputed WARN list (S6, I), and the red-team-only checks (E11).

## Rejected review points

- **Integrity I2: change `_named` now so UNVERIFIED grades min(0.5, lowest input), and 0 with ASSUMED text.**
  Rejected for this cycle.
  - P11.md (c)(2) zeroes ASSUMED text and inputs for `derived:` only, and (c)(3) zeroes an UNVERIFIED src that names
    no input. The item instruction is to implement the adopted text exactly as written.
  - The sources lens ("needs a P11 amendment") and the engineering lens ("do not change the grade this cycle") agree.
  - No current src is affected: the integrity scan found 0 UNVERIFIED srcs with ASSUMED text or a 0-grade input.
  - Handled instead by a pinning test, a README warning that the red team treats such a src as ASSUMED, and an issue
    below with the exact patch.
- **Integrity I6 and engineering E1(3): "use neither tier when both tiers hold the leaf" (leaves=None / tier=None).**
  Replaced by the min over both tiers. With tier None, a HiFi copy of a LoFi `MEASURED` leaf would grade 1.0 in the
  scorer. The min never over-grades. Lint, which passes `params=p`, still names the cross-tier copy as an ERROR, so the
  conflict is visible and short-lived. No current leaf is ambiguous in a way that changes its grade (per-leaf diff: 0).
- **Sources S6: keep `display.fov_diag_deg` on the cycle-4 re-cite list.** Already done by another item: hifi-rev2's
  working-tree `designs/hifi/params.yaml:25` cites `params:display.fov_h_deg` and `params:display.fov_v_deg`. The
  recomputed list holds only model.yaml `inject_p`.
- **Sources S10 (calc/params.py `Leaf.grade`).** Valid, but `calc/params.py` belongs to grading-hygiene this cycle.
  Listed as an issue.

No reviewer verdict was found wrong on the facts. Each probe the fixer re-ran reproduced: (1.0, None) for the
cross-tier record, the `TODO` acquired, the BOM-headed DRYRUN, the JSON DRYRUN key, the symlink, the HiFi `M2`
method and the trailing-text hop.

## Checks

| Command | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` (working tree) | `0 source errors; 1 warnings; 707 data records`. The WARN is `assistant/sim/model.yaml inject_p: derived: names no input`. |
| `python3 -m calc.sources` on ee48086 + final files | `0 source errors; 8 warnings; 641 data records` (the 8 listed in claim #9) |
| `python3 -m pytest -q calc/test_grading.py` | 107 passed |
| `python3 -m pytest -q` (working tree) | 774 passed, 1 failed: `eval/test_sources.py:9` (expected; patch above) |
| ee48086 + final files + the line-9 patch: `python3 -m pytest -q` | 400 passed |
| Private base: `git archive ee48086`, `ARGLASSES_OUT` private, `python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet` | LoFi 65.5 / 92.1 / 53.7% (18/67 sourced); HiFi 59.4 / 89.2 / 50.6% (15/79) |
| Same sim, worker's files overlaid | LoFi 64.8 / 92.1 / 52.2% (14/67); HiFi 59.0 / 89.2 / 49.1% (10/79) |
| Same sim, final (fixed) files overlaid | LoFi 64.8 / 92.1 / 52.2% (14/67); HiFi 59.0 / 89.2 / 49.1% (10/79); sim JSON byte-identical (`cmp`) |
| In-process per part, fixed files: (1)+(2) only (P11(c) stubbed to HEAD 0.5) | LoFi 64.9 / 52.2%; HiFi 59.0 / 49.1% |
| Per part: full + whole-cell BOM grading | LoFi 64.9; HiFi 59.0 |
| Per part: `STRICT_DERIVED=True` + whole-cell BOM | LoFi 64.5 / 51.5%; HiFi 56.3 / 45.3% (64.4 on HEAD metrics, as the lenses found) |
| Committed 300-run `eval/sim_*.json` (ee48086, seed 7), base -> fixed | LoFi 65.5 -> 64.8 (64.9 whole-cell); HiFi 59.6 / 89.4 / 50.6% -> 59.2 / 89.4 / 49.1% |
| Per-leaf grade diff, worker vs fixed `sources.py`: 386 entries on ee48086, 397 on the working tree (params leaves both ways, BOM cells, model.yaml) | 0 differences on both |
| Working-tree copy (all concurrent items), worker vs fixed `sources.py`, 100 runs, seed 7 | Identical scorecards: LoFi 63.0 / 88.9 / 54.3%, HiFi 60.8 / 91.6 / 51.2%. `STRICT_DERIVED=True` gives the same. |
| Exploit relabel (`scratchpad/gml/exploit.py "designs/{tier}/design.md"`) | base +7.8 / +5.9; fixed -8.3 / -6.5 |
| `metrics.bom_cell_grade` over working-tree BOMs | LoFi: no line at 0. HiFi: one, the ASSUMED OAK-FFC-IMX378 AF price (hifi-rev2's data) |
| `ls arglasses/measurements` | does not exist |
| YAML written | none (README YAML blocks are documentation) |
| Web searches | 0 |

The baseline is ee48086, the last commit before this item. HEAD has since moved to WIP snapshots (366204e, e935fd4),
and these already contain versions of this item's files. e935fd4 matches the final files.

Scratch copies and scripts: `/tmp/claude-0/s/889169790501/scratchpad/gmlfix/` (`base`, `worker`, `fixed`,
`wt_worker`, `wt_fixed`, `parts.py`, `dump.py`, `out_*`, `c300_*`).

## Issues left

1. **P11 amendment: UNVERIFIED naming an ASSUMED input** (cycle-4 rule question, then `calc/sources.py`).
   - Patch: in `_named`, move `if "assumed" in low: return 0.0, None` above the derived branch, and return
     `min(0.5, min(g for _, g in inputs))` for UNVERIFIED.
   - Acceptance: a judge ruling and a Rules-changes line; `test_unverified_naming_an_assumed_input_pins_the_adopted_text`
     flips to 0.0 for both strings; a scan shows 0 params, BOM or model.yaml srcs changed; the private before/after
     is unchanged.
2. **True/false leaves and MEASURED** (cycle-4 rule question, P1/P2).
   - Proposal: accept a boolean citing value when the record's value is 1 or 0 with `stat: min` (all trials pass),
     never for `safety.z87`.
   - Acceptance: a ruling; then a tmp_path test where `safety.retained: true` citing a 1/0 min record grades 1.0, and
     `safety.z87` citing the same record grades 0.
3. **Code and config files as named inputs** (cycle-4 P11 question, before the `STRICT_DERIVED` flip).
   - Proposal: `calc/`, `eval/`, `*.toml` and `README.md` stop counting as inputs.
   - Acceptance: a ruling; `check("derived: my guess (pyproject.toml)")` grades as no input; `python3 -m calc.sources`
     lists the srcs affected before the flip.
4. **Flip `STRICT_DERIVED` to True** (pre-approved by P11; Rules-changes line only).
   - The working tree, with the concurrent re-cites, shows only `inject_p`, which `sim_model_grade` excludes. The flip
     changes neither score there (63.0 / 60.8).
   - Acceptance: after the cycle-3 designs land, `python3 -m calc.sources` shows no "names no input" WARN on params or
     BOM; the flag is True; the private before/after for both tiers is logged.
5. **`calc/params.py` `Leaf.grade` is a second, stale grader** (grading-hygiene / cycle-4 owner of `calc/params.py`).
   - Fix: delete the property, or make it `return leaf_grade(self)[0]`.
   - Acceptance: grep shows no `.grade` property use, and `Leaf('mass.head.x', 1, 'MEASURED: README.md', None)` grades
     1.0 by no path.
6. **Pass the tier from the scorer** (owner of `calc/metrics.py`). `_leaf_entry`, `evidence_all_leaves` and the P5
   and P11(b) helpers call `leaf_grade(leaf, params=p)`, which removes the on-disk tier lookup and the
   ambiguous-tier min. Acceptance: same scores; a test where a HiFi `Params` with a LoFi measurement grades 0 inside
   `compute_all`.
7. **B-46/B-47 pilot content check** in `measurement(scope='model')`, replacing `PILOT_FORM_GRADE`. Acceptance: a
   pilot summary missing the B-47 fields grades 0; a complete tmp_path fixture grades 1.0.
8. **P10 kind lint** (`calc/sources.py`, cycle 4). An unknown `kind`, a `tool` line with `head_worn` true, or a `tool`
   ref_id equal to a `connected_tools` ref_id is an ERROR. Acceptance: three tmp_path BOM fixtures each error, and the
   HEAD BOMs stay clean.
9. **Stale MEASURED forms in other files.** `CYCLE.md:41` (orchestrator) and `backlog.md:61` (B-50) still say
   `MEASURED: <log>`. Change them to `MEASURED: measurements/<tier>/<file>.yaml#<id>` (pilot constants:
   `MEASURED: measurements/pilot/<tier>/...`). Acceptance: grep finds no other MEASURED form outside `cycles/`.

## Follow-ups

- **P2(c) DEM** (cycle 4, `calc/metrics.py` and the `eval/score.py` print line), using `calc.sources.measurement()`.
  Acceptance: P2.md (c) acceptance item 3.
- **P11(a)(2)**: `python3 -m calc.sources` lists `unread` leaves once grading-hygiene's unread-leaf function exists.
  Acceptance: `main()` prints UNREAD lines and the exit code is unchanged.
- **Builder (B-25/B-48/B-49)**: create `measurements/<tier>/units.yaml`, with `serial` and a dated `acquired`, and the
  first record once STATE.md records delivery. Acceptance: `python3 -m calc.sources` is clean, the record grades 1.0,
  and the cycle log lists it for red team.
- **Integrity red team, every new record**: check the first-commit date against STATE.md delivery, and check that the
  readings are honest. The grader cannot check either.

## Open questions

1. **PILOT_FORM_GRADE = 0.5** (POLICY-ASSUMED) for a model.yaml `MEASURED: measurements/pilot/<tier>/...` src that
   passes the form check. P2.md sets no grade. 0.5 opens no lever: a derived src naming the same file already earns
   it. 1.0 would reopen fake logs for sim constants; 0 would zero an honest pilot summary until B-47. The integrator
   or the P2 judge should confirm.
2. **P5 condition 3** (`build/<tier>/safety/` MEASURED) can never pass under P2(a), consistent with "No log backs
   safety.z87". Keep the README note, or drop condition 3 from P5?
3. **Ambiguous-tier policy.** When both tiers hold an identical leaf, the scorer keeps the lower grade (this fix). The
   integrity lens proposed "no tier". Issue 6 removes the question once `metrics.py` passes `params`.
4. **`acquired` words.** "not", "tbd", "todo", "pending", "awaiting", "expected" and "eta" anywhere in the text fail
   the check. An honest note such as "box not opened" would fail too. Is this strict enough without being too strict?
   The README tells builders what to write.
