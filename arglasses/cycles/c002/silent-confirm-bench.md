# Cycle 2 item silent-confirm-bench: Silent-confirm bench: how often OCR accepts a procedure's lookalike label or a wrong instrument value as the expected one

Fixer report, 2026-12-05 (cycle day 2026-12-04). Role: builder side lane. Backlog ids B-29, B-52. Owned files:
`bench/lookalike.py`, `bench/tests/test_lookalike.py`, `bench/results/lookalike.json`,
`bench/results/raw/lookalike.csv.gz`, `bench/results/lookalike.png`, `bench/LOOKALIKE.md`.

## Summary

The worker built a synthetic silent-confirm bench (Tesseract 5.3.4 on the procedures' own strings) and wrote it up in
`bench/LOOKALIKE.md`. Its central result stands, confirmed by all three lenses and recomputed here: a matcher that
tolerates one edit (`lev1`) accepts the lookalike as the expected label in 94.9 % [94.3, 95.4] of frames at the
design sizes and 93.5 % [92.6, 94.4] at the 1920 px stream, for the 7 one-edit procedure pairs. No pair two or more
edits apart was ever confirmed. Under a digits-only value parser, the Research plus counter collisions are confirmed
100 % of the time.

The red team found one analysis defect and several overstated conclusions. All were checked and fixed in the owned
files:

- **Double counting (code fix).** For the 5 pairs whose LoFi size is 20.0 px, the px20 cells were the same images as
  the LoFi cells but were pooled twice, and 6 phantom degraded px20 cells per pair were built from the LoFi degraded
  images. `analyse_labels` now marks such cells `alias_of`, builds degraded cells only where they were rendered, and
  leaves alias cells out of every all-sizes pool and total. Corrected numbers:
  - exact / norm / aware silent confirms: 2 / 6 / 12 of 86,832 distinct frames (was 4 / 8 / 14 of 94,872);
  - d = 1 false alarm, all sizes: exact 21.3 % [20.7, 21.9] (was 20.0 %), norm 13.5 %, aware 6.8 %, lev1 1.2 %;
  - correlated frames: 38.3 / 39.3 / 32.8 / 39.3 % (was 39.2 / 40.2 / 34.1 / 40.1);
  - no read: 395 of 158,388 distinct label images, 0.25 % (was 581 of 200,196).

  The design and stream keys, which feed the proposed simulator constants, did not change.
- **Conclusions rewritten.**
  - The 6-point correlated-frame gap is an artefact of mixing edit distances. Within d = 1 a pooled rate overstates
    the 2-of-3 confirm (design: 99.2 % predicted, 96.9 % measured), so per-cell rates are still the right structure.
  - The 100/10 uL collision is conditional on which pipette models are used: 7 of the 12 Research plus model pairs
    collide, now enumerated in code. 422/42.2 and 84.5/8.45 are structural.
  - The false alarm is keyed by the expected label's string class (S1/S2 short codes against the rest), not by
    edit distance.
  - The simulator impact is narrowed:
    - only 5 of the 7 one-edit steps carry a `wrong_object` error;
    - WL-1:mm_mix keeps its barcode;
    - only 4 of the 6 collision steps carry a `wrong_value` error;
    - `strict` on a real counter needs a separator detector;
    - HiFi reads torque and mass on its tool channel.
- **Sources.**
  - The "seven-segment confirmed for balances" caveat was downgraded to ASSUMED. The fixer re-read the Sartorius
    catalogue: YRD03Z is an optional accessory, and the Cubis main units are TFT, LCD or graphic displays.
  - Eppendorf 2024 manual URL and colour codes added (read here).
  - Tacta and NorTronic facts marked UNVERIFIED with their provenance.
- **n >= 200 for the value curves.** Curve points had n 84 / 147. A new `--extend` mode rendered only the missing
  indices: 46,080 new reads in 161 s, all 295,566 earlier rows unchanged. Every curve point now pools >= 204 per
  outcome.

Acceptance 1-4 are met. No file outside the item's six owned files was touched, and no design or simulator file
changed. Expected effect: no score change this cycle (none observed or expected).

## Files

| file | change in this fix |
|---|---|
| `bench/lookalike.py` | alias cells and deduplicated all-sizes pools (`_pools`); `labels.overall` (distinct totals, no-read over distinct images); `false_alarm_by_string_class`; correlated frames per edit-distance bucket; triplet-cluster CI for the repeat rate (`cluster_ci`); `counter_strings_all` and `digit_collision` over every Research plus model pair, stored per value case and used to split `values.by_display_type`; `--extend` collection mode; `n_curve` 21 -> 51; report tables A0, A2 (lofi/stream like for like), A3c, A4 (d = 1 rows), A5 (cluster CI), B0; source strings for the pipette, balance and torque displays; `time.monotonic`; `meta.workers` on re-analysis |
| `bench/tests/test_lookalike.py` | 3 new tests (15 total): collision classes over model pairs (incl. `010.0`), alias cells left out of all-sizes pools, cluster CI and `same_wrong_repeat` sums |
| `bench/results/lookalike.json` | re-analysed; new keys `labels.overall`, `labels.false_alarm_by_string_class`, `labels.correlated_frames.<m>['d=<b> \| <size>']`, `labels.repeat_same_wrong[*].ci95_cluster`, `values.cases[].digit_collision`, `alias_of` on cells; degraded LoFi pools keyed `lofi`; meta: 219,474 renders, 341,646 OCR calls, `runtime_s` first collection 1575.2 s + extension 161.3 s |
| `bench/results/raw/lookalike.csv.gz` | 341,646 rows: the 295,566 earlier rows byte-for-byte unchanged plus 46,080 value-curve reads (render indices 21-50) |
| `bench/results/lookalike.png` | regenerated (value curves now n 51 per case and height) |
| `bench/LOOKALIKE.md` | headline, findings 1-8, over-1 % table, simulator section 1-5, caveats, displays table, method, runtime, how to run, files and all generated tables updated |

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens (C confirmed, R refuted, U unverifiable,
"-" not assessed).

| claim | source | S / E / I | fix |
|---|---|---|---|
| `lev1` accepts the lookalike in 94.9 % [94.3, 95.4] of design frames and 93.5 % [92.6, 94.4] of stream frames (7 one-edit pairs, clean, both fonts) | `labels.by_edit_distance.lev1['d=1 \| design \| clean']` 5340 / 5628, `['d=1 \| stream \| clean']` 2632 / 2814 | C / C / C | none (unchanged after dedup) |
| Pairs >= 2 edits apart never confirmed, 0 / 201 in every cell | `labels.by_edit_distance` d=2, d=>=3 rows | C / C / C | YAML annotated: d = 2 is one pair (0 / 804 design, 0 / 402 stream, upper CI 0.5 % / 0.9 %), d >= 3 nine pairs (0 / 7,236 design) |
| exact / norm / aware accepted 4 / 8 / 14 of 94,872 lookalike frames; worst cell Stock 10 mg/mL at LoFi smear | `labels.pairs[].cells` | R / R / R | fixed: 2 / 6 / 12 of 86,832 distinct (`labels.overall.confirm_lookalike`); worst-cell wording now lists the ties (Stock at LoFi and stream; S3 under `aware`) |
| d = 1 false alarm, all sizes: exact 20.0, norm 12.7, aware 6.4, lev1 1.2 %; d >= 3: 1.6 / 1.5 / 0.14 % | `labels.false_alarm_by_edit_distance` | R / R / R | fixed: 21.3 [20.7, 21.9], 13.5 [13.0, 14.0], 6.8 [6.5, 7.2], 1.2 [1.1, 1.4] (n 18,492); d >= 3 unchanged (1.6 [1.5, 1.8], 1.5 [1.4, 1.7], 0.14 [0.10, 0.20]) |
| `aware` reject 26.6 % [22.5, 31.1] for S2 at LoFi, 28.1 % [23.9, 32.7] for 2x qPCR at stream | `labels.pairs[WL-2:t3, WL-1:mm_mix].cells` | C / C / C | none |
| Correlated frames (lev1): 39.2 / 40.2 / 34.1 / 40.1 %; "draw a rate per pair" | `labels.correlated_frames.lev1.all_sizes` | R / R / R | fixed: 38.3 [37.9, 38.7] / 39.3 [38.5, 40.1] / 32.8 / 39.3 %; new d = 1 keys: design 94.9 / 96.9 [96.0, 97.6] / 99.2 / 96.6 %, stream 93.5 / 97.3 [96.1, 98.2] / 98.8 / 97.3 %; finding 4 and simulator point 2 rewritten (pooled rate overstates within d = 1; per-cell rates) |
| Same wrong string recurs 9.6 % [8.8, 10.5] (lookalike) and 27.3 % [26.4, 28.3] (expected); iid 9.6 / 27.4 % | `labels.repeat_same_wrong` | C / C (CI too narrow) / C | fixed: triplet-cluster CI, 9.6 % [8.3, 10.9] and 27.3 % [25.6, 29.0] (`ci95_cluster`) |
| No read in 581 of 200,196 label frames (0.29 %) | ad-hoc sum | R / R / R | fixed: 395 of 158,388 distinct images (0.25 %), stored in `labels.overall.noread_images`; corner GAPDH-R 192 / 201, GAPDH-F 184 / 201 |
| Strict parser: 0 silent confirms etc. in all 15 cases at design and stream sizes; seeding-volume 0.5 % false alarm | `values.cases[].cells` | C / C / C | caveat added: for pipettes this assumes the rendered `.` is read; the real counter has a white separator, so strict needs a separator detector (not benched) |
| `fit` parser: 084.5/08.45, 0422/042.2, 100.0/10.00 confirmed 100 % [99.7, 100]; 6 of 19 value steps | `values.by_display_type[...digit_collision]` | C / C / C (scope R by S and I) | fixed: `digit_collision` over every model pair; 422/42.2 and 84.5/8.45 structural (WL-1:mm_water, mm_primer_f, mm_primer_r), 100/10 conditional, 7 of 12 model pairs (WL-2:t1-t3); `wrong_value` errors on 4 of the 6 steps |
| Research plus manual 174967 p. 15 quote and p. 34 increments | eppendorf.com 174967 PDF | C / C / C | URL written in full in code and table |
| Sartorius YRD03Z "Additional display, LCD, digit height 13 mm, backlit" (p. 18) is the basis for seven-segment mass | catalogue WL-0007-e150501 Ver. 05 \| 2015 | C (quote) / U / C (quote; inference unsupported) | fixer re-read the PDF (WebFetch copy; curl gets 403): YRD03Z sits under "Cubis Optional Accessories / Displays and Input\|Output Elements"; main units YAC01MSA colour TFT, YAC01MSE backlit liquid-crystal, YAC01MSU b/w graphic; no "seven-segment". Seven-segment mass now ASSUMED in code, table and caveat |
| NorTronic "2 colour 0.95 in OLED displays", "4 digit resolution" (UNVERIFIED) | scout 2 extracts | U / U / U | source string refined (manuals.online extract per S lens; www.norbar.com 403; "4 digit resolution" scout-only); still UNVERIFIED |
| Per-display-type curves: counter and OLED 100 % 6-64 px; 7seg-fitbin 69.0 % at 6 px, >= 99.7 % from 8 px; English model 6-34 % | `values.curves_by_display_type` | C / C (n < 200) / C | fixed by extension to n 51 per case and height: counter 100 % (n 408); OLED 99.5 % [98.2, 99.9] at 6 px, 100 % from 8 px; 7seg-fitbin 65.3 % [61.7, 68.7] at 6 px, >= 99.6 % from 8 px (n 714); English model 7-32 %; 7seg-adaptbin 86.1 % at 64 px |
| tessdata_ssd 7seg.traineddata 11,435,044 B, sha256 7e170293...7291, Apache-2.0 | raw.githubusercontent.com | C / C / C | re-downloaded by the fixer, sha256 matches |
| Tesseract 5.3.4, tessdata_fast eng sha256 7d4322bd...170b2, OpenCV 4.12.0, seed 20261207 | `meta.versions`, `meta.base_seed` | C / C / C | none |
| Design sizes: camera_ppd 69.82 / 70.55; 2.0 mm at 400 mm = 20.0 px LoFi, 7.4 px stream | data records via params.yaml | C / C / C | none |
| Sim recalls (LoFi 0.953 / 0.899, HiFi 0.957 / 0.934) hold only for exact/norm/aware and strict | eval/sim_*.json, trace.py:69, engine.py:172 | C / C / C | pinned: cycle 1 d520561 values and cycle 2 73ba4fe values (wrong_object LoFi 0.947, HiFi 0.934; wrong_value LoFi 0.861, HiFi 0.922); barcode share, HiFi tool channel and separator caveats added |
| Headline value config fixed from a 60-render pilot (seed 2) | scratch pilot | U / U / U | "(pilot data not stored; not reproducible from the repo)" added in code and note |
| Full run 1474 cells, 204,114 renders, 295,566 OCR calls, 1575.2 s | `meta` | C / C / C | updated after extension: 219,474 renders, 341,646 OCR calls, 1575.2 s + 161.3 s |
| (note) "Seven-segment LCDs are confirmed only for balances" | Sartorius p. 18 | R / - / R | fixed: "No source read confirms seven-segment glyphs for any value kind" plus the catalogue facts |
| (note) 100/10 is a structural collision; 6 of 19 steps | manual 174967 p. 34 | R / - / R | fixed (see `fit` row) |
| (note) `norm` "adds no silent confirm" | `labels.pairs[].cells` | R / - / - | fixed: 2 of norm's 6 are S2 read as `Si` (folds to `s1`); 2 are the case-folded `Stock 1 mg/ml` (raw reads checked) |
| (note) "Degradations lower the rate only by spoiling the read" incl. JPEG 30 98.3 % | A2 | R / - / - | fixed: at LoFi, defocus 95.5 % and JPEG 98.3 % are at or above clean 95.3 %; smear 75.7 %; stream degradations lower it (54.5 / 72.4 / 77.3 % vs 93.5 %). A2 now compares LoFi with LoFi |
| (note) code quote of manual 3123 900 013-05/2024-06 without URL; Tacta "four digits" | lookalike.py | C (quote) / - / problem | fixed: URL added (fixer re-read PDF p. 15 and p. 52); Tacta marked UNVERIFIED search extract |
| (note) "Text verification catches no d = 1 lookalike: the 7 of 17 object steps" | procedures' `errors`, perception.py:282-290 | R / problem / problem | fixed: 5 of 7 carry `wrong_object` errors; mm_mix has a barcode; text-only loss on AM-1:install, WL-1:mm_primer_r, WL-2:t1, t2 |
| (new, fixer) Research plus colour codes 0.5-10 medium gray, 10-100 yellow, 20-200 yellow, 30-300 orange, 100-1000 blue | manual 3123 900 013-05/2024-06 PDF p. 52 (https://www.eppendorf.com/product-media/doc/en/186591/Eppendorf_Liquid-Handling_Operating-manual_Research-plus_Eppendorf-Research-plus.pdf), read by the fixer | - | added as a possible model cue (not benched) |

## Rule changes

none

## Fixes made

1. `bench/lookalike.py` `analyse_labels`: cells at a size whose cap height equals an earlier size of the same pair are
   marked `alias_of`; degraded cells only at the rendered degradation sizes; `_pools` leaves alias cells out of
   `all_sizes` in `pooled_by_distance`, `false_alarm_by_string_class`, `correlated_frames` and `pooled_repeat`;
   `flag_pairs` counts distinct cells only.
2. New `labels.overall`: silent confirm per matcher over distinct cells (2 / 6 / 12 / 30,881 of 86,832 for exact /
   norm / aware / lev1, with the confirming cells listed) and no read over distinct images (395 / 158,388).
3. New `labels.false_alarm_by_string_class` (short_code = normalised length <= 2 against the rest). At design sizes,
   exact: short codes 55.9 % [53.5, 58.3], others 0.6 % [0.5, 0.8]. The proposed `p_false_alarm` YAML is now keyed by
   this class, with per-cell rates preferred.
4. `correlated_frames` adds `d=<bucket> | <size>` keys; the finding and simulator point 2 now say a pooled rate
   overstates 2-of-3 within d = 1 (design 99.2 % against 96.9 % measured and 96.6 % from per-cell rates).
5. `same_wrong_repeat` stores per-triplet cluster sums; `pooled_repeat` reports `ci95_cluster` (linearised
   cluster-robust interval): 9.6 % [8.3, 10.9] and 27.3 % [25.6, 29.0].
6. `digit_collision` / `counter_strings_all`: every Research plus model that can set each volume (in range and a whole
   number of increments), each pair's collision under the `fit` parser. Results: 84.5/8.45 structural (1 of 1),
   422/42.2 structural (6 of 6; 0.25-2.5 mL counter ASSUMED in uL), 100/10 conditional (7 of 12), 1056/528 none.
   `values.by_display_type` gains `digit_collision_structural` / `_conditional` groups; table B0.
7. Value curves extended from 21 to 51 renders per case and height via the new `--extend` mode (seeds per cell and
   index; earlier rows unchanged; 512 jobs, 161.3 s, 3 workers). Curve points now n 204 / 357 per outcome.
8. Source strings (`DISPLAY` and the Research plus comment, mirrored into `values.cases[].display_src`): Eppendorf
   2024 manual URL, p. 15 quote and p. 52 colour codes; Tacta UNVERIFIED; Sartorius YRD03Z as optional accessory,
   Cubis main units TFT/LCD/graphic, seven-segment ASSUMED; NorTronic provenance refined, UNVERIFIED.
9. `bench/LOOKALIKE.md`:
   - headline notes (d = 2 is one pair; the false alarm follows the expected string);
   - value headline split into structural and conditional collisions, with the separator caveat;
   - findings 1-8 corrected as listed in Claims;
   - over-1 % table counts distinct cells (24 / 24 etc.);
   - simulator section:
     - recalls pinned to commits;
     - YAML annotated, with `p_false_alarm` keyed by string class;
     - `aware` guards only the listed lookalike;
     - silent confirm applies to the text share only (barcode on mm_mix);
     - 5 of 7 and 4 of 6 error steps;
     - frame-independence qualifier;
     - strict needs a separator detector;
     - HiFi tool channel for torque and mass;
     - curve n;
   - caveats added: renderer frame independence, oracle cap height, `aware` scope, model assumption;
   - pilot data not stored;
   - runtime extension, how-to-run `--extend`, 15 tests;
   - all generated tables regenerated (A0, A2 lofi/stream, A3c, A4 d = 1 rows, A5 cluster CI, B0).
10. Tests: 3 new tests (collision classes incl. `parse_fit("010.0", "100.0") == 10.0`, alias pooling with a fake
    index, cluster CI).
11. Lint: `time.time` -> `time.monotonic` (TID251), one E501 line wrapped.

## Rejected review points

- **Sources lens, problem 1 wording.** The lens wrote "100/10 collides only if the 10 uL is set on a 0.5-10 or
  2-20 uL pipette". That is incomplete. 100 uL on a 100-1000 uL pipette shows `0100`, and 10 uL on a 10-100 uL
  pipette shows `010.0`: the same digits, so that pair collides too. The fix enumerates all 12 model pairs (7 collide)
  instead of using the lens's sentence. The lens's main point, that the collision is conditional, is adopted.
- **Engineering lens, problem 6 numbers.** The lens gives "within d = 1: pooled 95.2 % predicts 99.3 % against
  97.5 % measured (per-cell 97.5 %)". Those figures still include the px20 alias cells that the same lens flags in
  problem 1. Deduplicated, the all-sizes d = 1 figures are 94.9 % / 99.2 % / 97.4 % / 97.3 % (`labels.correlated_frames.lev1['d=1 | all_sizes']`). The note
  quotes the design and stream keys (94.9 / 96.9 / 99.2 / 96.6 and 93.5 / 97.3 / 98.8 / 97.3), which match the
  integrity lens. The conclusion is adopted.
- **Integrity lens, problem 1 ("cells over 1 % reads 32/32 instead of 26/26").** Over distinct cells the five
  20.0 px pairs have 24 cells: 26, less the 2 clean px20 cells that repeat the LoFi images. The table now reads
  24 / 24, 22 / 24 and 23 / 24.
- **Integrity lens, problem 6 (pin the recalls to 2784c98 only).** Since the review, the cycle-2 integration
  committed new `eval/` values (73ba4fe: wrong_object LoFi 0.947, HiFi 0.934; wrong_value LoFi 0.861, HiFi 0.922).
  The note cites both the cycle-1 values (d520561, still in 2784c98) and the cycle-2 values, rather than one
  superseded commit.
- **Engineering lens, problem 2 (make `fit` the proposed default for pipettes).** Partly adopted. The note says
  strict needs a separator detector and proposes `fit` as the `pipette_volume` default until a design declares one.
  It keeps `strict` as a design option, because the 2024 manual documents a white separator that a detector could
  read. Nothing in the bench shows that impossible, so a hard rejection of `strict` would overreach.
- **Engineering lens, problem 8 (alternative: only document n < 200).** Not taken. The fixer reran instead, which
  meets the n >= 200 bar.
- **Sources lens, problem 2 page citations (touch screens on PDF pp. 24, 28, 31).** Not used: the fixer verified
  only p. 12 (the display row) and p. 18. The note cites p. 18, which carries the YRD03Z line and the three Cubis
  display units.

## Checks

- `python3 -m bench.lookalike --analyse-only` over the original raw CSV in scratch: reproduces every reviewer
  recomputation exactly:
  - 2 / 6 / 12 of 86,832;
  - false alarm 3944 / 18492 = 21.3 % [20.7, 21.9];
  - correlated frames 17550 / 45828 = 38.3 %, 6003 / 15276 = 39.3 %, pooled prediction 32.8 %;
  - no read 395 / 158,388.
- `python3 -m bench.lookalike --extend --workers 3 --ssd-dir <scratch>/tessdata_ssd --checkpoint <scratch>/ext.ck`
  (scratch output): 1474 cells, 512 jobs, 161.3 s, exit 0. The merged raw CSV has 341,646 rows, and all 295,566
  earlier rows are present unchanged (set comparison). New rows are part B only, indices 21-50.
- `python3 -m bench.lookalike --analyse-only` in the repo: JSON identical to the scratch extension output except
  `runtime_s`, after fixing `meta.workers`. `--report` is byte-identical before and after the last comment-only
  edits, and is embedded in `bench/LOOKALIKE.md`.
- `python3 -m bench.lookalike --quick --workers 3` (scratch): 168 / 168 jobs in 16 s. `--quick --extend` on the same
  directory: 0 jobs.
- `python3 -m pytest -q bench/tests/test_lookalike.py`: 15 passed. With tesseract removed from PATH: 13 passed,
  2 skipped.
- `python3 -m pytest -q bench/tests`: 45 passed.
- `python3 -m pytest -q` (repo; testpaths assistant/tests, eval, calc): 314 passed.
- `python3 -m calc.sources`: 0 source errors; 641 data records.
- `ruff check` on the two owned Python files: only style-only ISC002 / ISC004 / UP033 / C408 remain, as before.
- YAML: none written. JSON: `bench/results/lookalike.json` parses.
- `git status` / `git diff --name-only 6586481~1 HEAD -- arglasses/bench` and the working tree: only the six owned
  files differ. Note: the orchestrator's WIP snapshot c479841 already committed part of this fix mid-work; the
  remaining diff against HEAD is in `LOOKALIKE.md`, `lookalike.py` and `lookalike.json`.
- Private `ARGLASSES_OUT` sim / score check: not run. No design, `model.yaml`, `perception.py` or other sim file was
  changed by this item, so the scores cannot move (expected effect: no score change this cycle).
- Sources re-read by the fixer (no web searches used):
  - Eppendorf manual 3123 900 013-05/2024-06, PDF p. 12, 15 and 52 (curl, allowed host);
  - Sartorius catalogue WL-0007-e150501, PDF p. 12, 18 and the version string on p. 96 (WebFetch saved copy; curl
    403);
  - tessdata_ssd `7seg.traineddata` sha256.

## Issues left

1. **Real counter geometry (bench, builder).** Render the Research plus counter as on the device: four stacked
   digits, white separator bar, light-on-dark. Add a 100 vs 10 uL case on one 10-100 uL pipette (`100.0` / `010.0`)
   and the NorTronic OLED inverted, then rerun Part B with `--extend`. Acceptance: `bench/results/lookalike.json`
   adds the cases at both designs' sizes and the stream with n >= 200 per cell, `B0`/`B1` include them, and the
   LOOKALIKE.md displays caveat is updated.
2. **Separator / model cue (bench, builder).** Bench a separator detector or a colour-code model classifier on the
   rendered counter. Acceptance: P(correct decimal position) and P(correct model) per size with n >= 200 and Wilson
   CIs; LOOKALIKE.md simulator point 4 states which parser a design can claim.
3. **Estimated cap height (bench, builder).** Replace the oracle cap height in `adapt` / `fitbin` with one from a
   text-detector box. Acceptance: `7seg-fitbin` and `adapt-format` rates rerun at the design and stream sizes, n >= 200
   per cell, with the change against the oracle reported.
4. **B-29 label matcher (engineer).** Add `ai.policy.label_matcher` and a `lookalike_ocr` block (p_false_confirm by
   matcher, d and size; p_false_alarm by matcher, string class and size, or per benched cell) to `model.yaml` /
   `perception.py`, applying the silent confirm to the text share only. Acceptance:
   - with `exact` the seed-7 300-run outputs are unchanged;
   - with `lev1` the text-channel wrong_object recall on AM-1:install, WL-1:mm_primer_r, WL-2:t1 and t2 falls to
     about 0, while WL-1:mm_mix keeps its barcode detections;
   - with `aware` the rate applies only when the substituted label is `object.lookalike`;
   - a test covers GAPDH-R / GAPDH-F, and a Rules-changes entry gives R-AI-4..8 before / after for both tiers.
5. **B-29 value parser (engineer).** Add `ai.policy.value_parser` (strict | fit) and a per-step `digit_collision`
   flag computed from the (expected model, wrong model) pair (`bench/lookalike.py` `digit_collision`). Acceptance:
   - with `fit`, text-channel wrong_value detection is 0 on WL-1:mm_water and mm_primer_f;
   - on WL-2:t1 and t3 it is 0 only when the step's wrong volume is flagged as set on a colliding model;
   - with `strict` the outputs are unchanged;
   - on HiFi, tool-channel reads of torque_ftlb and mass_g are unaffected;
   - a test and a Rules-changes entry are added.
6. **Designs declare the checks (LoFi and HiFi owners).** Declare the label matcher and value parser in params.yaml,
   and how a pipette volume's model or separator is read. Acceptance: params.yaml cites `bench/LOOKALIKE.md`, and
   the sim uses the declared matcher and parser.
7. **B-52 real camera (builder).** Print the 17 label pairs, including handwritten S1 / S2 / S3 tubes. Photograph a
   Research plus counter, a balance display and a torque OLED with a design camera at the procedures' distances, in
   consecutive frames. Acceptance: MEASURED per-pair silent-confirm, false-alarm and same-wrong-string repeat rates,
   n >= 200 frames per pair with Wilson (or triplet-cluster) CIs under `bench/results`. Until then, simulated false
   alarms are not lowered on the bench's frame independence.
8. **ssocr decoder (environment).** Install ssocr (apt, GPL-3+) and add it as a seven-segment decoder. Acceptance:
   Part B tables have an ssocr column for seven-segment cells at both designs' sizes, n >= 200 per cell.

## Follow-ups

- B-29 / B-15 (engineer, analyst): use LOOKALIKE.md "What this implies for the simulator" points 1-5, and issues 4-5
  above.
- B-52 (builder): issue 7.
- Bench (builder): issues 1-3.
- Designs: issue 6.
- Integrator: carry the corrected numbers into any summary that quoted the worker's 4 / 8 / 14, 20.0 %, 39.2 / 40.2 /
  34.1 %, 581 / 200,196, "6 of 19 steps structurally" or "seven-segment confirmed for balances".

## Open questions

- Which label matcher and value parser do the LoFi and HiFi designs declare? Neither states one, and the simulator's
  wrong_object and wrong_value recalls depend on the answer.
- Does either design read the Research plus separator or identify the pipette model (for example by its colour code,
  manual 3123 900 013-05/2024-06 p. 52)? Without that, strict value parsing on pipettes false-alarms on every correct
  volume.
- What does the 0.25-2.5 mL Research plus counter show for 422 uL: uL (`0422`, the bench's assumption) or mL? The
  answer does not change the 422 / 42.2 class (the 100-1000 uL model also shows `0422`).
- www.norbar.com refused curl (403) to both reviewers although the BRIEF lists it, so the NorTronic operator's
  handbook (display type, digit height, digits) is unread. Could the host be fixed, or another copy named?
- The designs run PP-OCR, which was not benched. The false alarms (driven by Tesseract on two-character strings) may
  not carry over. The `lev1` silent confirm does not depend on the reader.
- ssocr needs `apt-get install ssocr`. Should an environment change or a later item add it?
- tessdata_ssd `ssd.traineddata` (the scout's pilot showed one misread in 200) was not rerun.
