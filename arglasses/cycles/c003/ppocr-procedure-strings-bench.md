# Cycle 3 item ppocr-procedure-strings-bench: B-64 (part): bench the designs' OCR family (PP-OCR) on the procedures' own labels and lookalikes; rerun the four matchers

Side lane, builder. Fixer report, 2026-12-05. Unscored: no row of `eval/` moves. Everything here is synthetic render
bench output; cite it as `derived: bench/results/ppocr/<file>.json, <key>`, never as `MEASURED:`.

## Summary

The worker ran PP-OCR (three model families from PyPI wheels, onnxruntime FP32 on CPU) on the same images Tesseract
read in cycle 2: 459 cells, n = 201 each, 92,259 renders, 314,163 reads. The headline holds under every review:
with the text detector's own box, `exact` rejects the correct `S1` / `S2` in 0 / 1,608 (v4m), 0 / 1,608 (v5m) and
2 / 1,608 (v6t) design frames, against Tesseract's 899 / 1,608 = 55.9 % on the same images. With Tesseract's loose
crop, v5m and v6t reproduce or exceed the false alarm. The three lenses confirmed most numbers. Every lens refuted
two things:

- the recommendation "keep `norm` (the current default)": `DEFAULT_MATCHER` is `exact`, and so are both designs'
  `label_matcher`;
- "v4m and v6t read every design-size value": v4m misread 1 of 6,030.

They also found these problems:

- the misread_base candidates pooled two cameras;
- HiFi results sat at the superseded rev-1.1 camera size;
- the DB post-process setting was untested against the LoFi ports' own settings;
- the TensorRT claim had no source;
- the Tesseract whitelist was not disclosed;
- the paddleocr exclusion gave the wrong reason;
- the degrade setting was described inconsistently;
- the read count was wrong;
- a path was wrong;
- `bench/tests/test_lookalike.py` fails. The file is not owned by this item.

The fixer corrected every text point. It also added a supplement run (`python3 -m bench.ppocr --supplement`, 966 s,
75,174 renders, 170,850 reads), which settles the two largest open points with data:

- **DB setting (S1).** v5m, the LoFi family, keeps 0 / 1,608 short-code rejects under all four DB settings, including
  both LoFi ncnn ports' settings. v6t keeps 0-0.25 % up to unclip 1.6, but rejects `S2` in 30.2 % [27.2, 33.5] at
  unclip 2.0 (read `52`). The `paddlex_1.5` row reproduces the main run's reads exactly (0 of 27,336 differ).
- **HiFi rev-2 sizes (S2).** At the rev-2 HiFi size (16.84 px family), v6t's misread_base candidate is
  0.0008 [0.0004, 0.0016] (9 / 10,854). The superseded size gave 0.0077.

The recommendation now reads **switch from `exact` to `norm`, and recognise the DB detector's boxes**. It is a
proposal for the owners of `assistant/live/` and the designs. Acceptance (a)-(c) are met. (d) is not met: the full
suite is green (798 passed), but `bench/tests/test_lookalike.py::test_procedure_inputs` fails. HiFi rev 2's 69 deg
camera changed `bench/lookalike.py` `sizes_for()` keys, and that test file is not owned here.

## Files

Changed by the worker (owned):

- `bench/ppocr.py`
- `bench/tests/test_ppocr.py`
- `bench/PPOCR.md`
- `bench/requirements.txt`
- `bench/results/ppocr/ppocr.json`
- `bench/results/ppocr/raw.csv.gz`

Changed by the fixer (owned):

- `bench/ppocr.py`. Added:
  - `DET_POSTS`, the four sourced DB settings;
  - `Detector.prob`, and a `post` argument on `Detector.__call__`;
  - `Engine.system_posts`: one detector pass and several DB settings, each distinct crop recognised once;
  - `run_job` support for `system@<setting>` pipes;
  - the supplement: `supplement_cells`, `analyse_supplement`, `supplement_main`, `report_supplement`, and the
    `--supplement` flag.

  It also changed:
  - the docstring and `MODELS["ppocrv6_tiny"]["design_role"]`, where the HiFi TensorRT FP16 claim is now ASSUMED;
  - the `DET_POST` src, which now also cites v5 mobile det's own `inference.yml`.
- `bench/tests/test_ppocr.py`: 5 new tests.
  - Pure: DET_POSTS sourced, with the baseline equal to DET_POST; DB boxes grow with unclip; supplement cells cover
    both blocks; the supplement analysis pools each setting.
  - Model: `system_posts` reproduces `system`.
- `bench/PPOCR.md`: every text fix below, finding 10, the B-29 table rewritten per design and size, the supplement
  method, runtime and how-to-run, and tables S1 and S2.
- `bench/results/ppocr/ppocr.json`: only the text of `meta.models.ppocrv6_tiny.design_role`. A load and dump of the
  unchanged file was byte-identical before the patch.
- `bench/results/ppocr/supplement.json` and `bench/results/ppocr/supplement_raw.csv.gz`: new.
- `cycles/c003/ppocr-procedure-strings-bench.md`: this report.

Nothing outside the owned files was changed. `bench/requirements.txt` needed no change: the supplement uses the same
wheels.

## Claims

Verdicts per lens: S = sources, E = engineering, I = integrity.

| # | claim (worker) | source | S | E | I | fix |
|---|---|---|---|---|---|---|
| 1 | With the `system` pipeline, `exact` rejects S1 / S2 at the design sizes (clean, both fonts) in 0 / 1,608 for v4m, 0 / 1,608 for v5m and 2 / 1,608 for v6t, against Tesseract 899 / 1,608 = 55.9 % [53.5, 58.3] on the same images | `ppocr.json` labels.short_code_reject_design | confirmed | confirmed | confirmed | Now scoped to the DB setting. S1 adds v5m 0 / 1,608 under all four settings, v6t 0-0.25 % at unclip 1.4-1.6 and `S2` 30.2 % at unclip 2.0; `paddlex_1.5` reproduces the main run, 0 / 27,336 reads differ. Finding 1 now says "with the text detector's box" and names the condition. |
| 2 | `rec_crop`: `exact` rejects 8.1 % (v4m), 47.1 % (v5m, `s1`) and 97.6 % (v6t, `51` / `52`); v6t `norm` 80.7 % | short_code_reject_design `<model> \| rec_crop` | confirmed (v6t read split only partly right) | confirmed | confirmed | Finding 2: v6t rejects `S1` in 100 % (`51` 88.6 %, `s1` 11.2 %) and `S2` in 95.3 % (`52` 72.4 %, `s2` 22.6 %), from P6. |
| 3 | `lev1` confirms one-edit lookalikes in 99.9-100 % of frames, against Tesseract 94.9 %; `exact`, `norm` and `aware` 0 / 5,628 | labels.pooled silent_confirm | confirmed | confirmed | confirmed | none |
| 4 | Any-wrong on the longer labels at the design sizes: Tesseract 0.40 %, v4m 9.37 %, v5m 4.51 %, v6t 0.58 %; v5m Sans 0.14 %, Mono 8.88 % | labels.pooled any_wrong | confirmed | confirmed | confirmed (whitelist not disclosed) | Tesseract's label whitelist and dictionaries-off configuration now disclosed in Results, Matching and finding 3. |
| 5 | False alarm on the longer labels: `exact` 5.85 % / 1.04 %, `norm` 0.02 % / 0.39 %, `aware` 0.0 % / 0.27 % | labels.pooled false_alarm | confirmed | confirmed | confirmed | none |
| 6 | Values: `strict` silent confirm 0; `fit` collisions 100 %; v5m LCD 62.2 / 28.7 / 9.1 %; "v4m and v6t read every design-size value correctly" | values.pooled, values.cases | refuted | refuted | refuted | Finding 5: v6t 6,030 / 6,030; v4m 6,029 / 6,030 expected and 6,021 / 6,030 wrong displays (mass_g: `18.70` for `10.70` 1 / 402, `1.87` for `1.07` 9 / 402; `strict` FA 1 / 6,030). Three-segment-7 caveat added. |
| 7 | CPU time per render: v4m 45.8 ms, v5m 46.9 ms, v6t 7.8 ms | meta.cpu_timing | confirmed | confirmed | confirmed | none |
| 8 | Every label cell (216) and value cell (45) n = 201, complete; 92,259 renders, 314,163 reads | coverage, raw.csv.gz | confirmed | confirmed | confirmed | none. The summary's "nothing dropped, including the degrade setting" is claim 17. |
| 9 | Recommended: keep `norm`, the current `DEFAULT_MATCHER` | `assistant/live/match.py` | refuted | refuted | refuted | Rewritten as a proposal to switch `exact` to `norm` (`DEFAULT_MATCHER` and both designs' `label_matcher` are `exact`). States why `aware` is not chosen: it guards only the listed lookalike, e.g. `GAPDH-R 1uM`. Adds the 0 / 41,004 all-cell `norm` silent confirm and the S1 / S2 conditions. |
| 10 | Candidate misread_base: LoFi (v5m) 0.045 [0.042, 0.048], HiFi (v6t) 0.0058 [0.0048, 0.0069] | labels.pooled any_wrong design | confirmed | refuted (pooled over two cameras) | confirmed (size caveat missing) | B-29 table now uses each design's model at its own size. LoFi v5m at the LoFi size: 0.0369 [0.0335, 0.0406]. HiFi rev 2 v6t at the rev-2 size: 0.0008 [0.0004, 0.0016] (`supplement.json`). Superseded cycle-2 HiFi size: 0.0077. The pooled values are labelled "not per-design". |
| 11 | HiFi cells were rendered at the cycle-2 HiFi camera size (20.21 px); rev 2 gives 16.84 px | lookalike.json; designs/hifi/params.yaml | confirmed | confirmed | confirmed | Every main-table "HiFi" is marked as the cycle-2 camera. The supplement reruns v6t at the rev-2 design and stream sizes (S2, finding 10). |
| 12 | Full run: 1 h 48 min wall in 5 checkpointed segments | scratch logs | confirmed | unverifiable (logs not in repo) | confirmed | none (the scratch logs are not durable) |
| 13 | LoFi runs PP-OCRv5 under ncnn; HiFi's OCR time cites PP-OCRv6 tiny | designs/*/params.yaml | confirmed | confirmed | confirmed | none |
| 14 | Model provenance (wheel sizes and sha256; v6 tiny byte-identical to PaddlePaddle HF; v5 is RapidAI's conversion) | PyPI JSON, RapidAI default_models.yaml, HF API | confirmed | confirmed | confirmed | The v5 det also differs from PaddlePaddle's (HF 4,826,518 B `a4319856...`, against 4,819,576 B `4d97c44a...` here; rec `da72dc72...` against `5825fc7e...`). The fixer re-read the HF API tree. |
| 15 | Vendor table: v4 vs v5 mobile, printed English 0.6598 vs 0.8753 | PaddleOCR PP-OCRv5.en.md | confirmed ("line accuracy" not the page's term) | confirmed | confirmed | Now "recognition accuracy (... metric not defined there)". |
| 16 | DB post-process = PaddleX OCR.yaml values (0.3 / 0.6 / 1.5) | PaddleX OCR.yaml | confirmed (not the LoFi ports' settings) | n/a (minor problem raised) | confirmed | Same values in v5 mobile det `inference.yml` (fixer read). The ports' settings and v6 tiny's own are now listed with URLs, and the supplement runs all four (S1). |
| 17 | "The degrade setting was **not** dropped" / "nothing in the plan had to be dropped" | PPOCR.md | refuted | (problem) | (problem) | The degrade setting was run on every label cell. Values ran clean and in their primary style only. |
| 18 | paddleocr not used because its models download from hosts the sandbox refuses | PPOCR.md Method | refuted | n/a | n/a | PaddleX's default source is huggingface.co (`flags.py` MODEL_SOURCE; fixer re-read). The real reason is the item rule against running downloaded files. |
| 19 | HiFi runs PP-OCRv6 under TensorRT FP16 on the Orin NX | none | unverifiable | (problem) | (problem) | Marked ASSUMED in PPOCR.md (Models, Caveats), the ppocr.py docstring, `MODELS` design_role and ppocr.json meta. |
| 20 | Acceptance (d): existing bench tests and full suite green | pytest | n/a | refuted | confirmed (full suite) | Not fixable here: `bench/tests/test_lookalike.py::test_procedure_inputs` fails with KeyError 'stream' (not owned). Listed under Issues left. |

Fixer-added claims (new evidence, `supplement.json`):

| claim | source |
|---|---|
| v5m rejects 0 / 1,608 S1 / S2 design frames under each of four DB settings (thresh / box / unclip: 0.3 / 0.6 / 1.5, 0.3 / 0.5 / 1.6, 0.3 / 0.5 / 2.0, 0.2 / 0.4 / 1.4) | det_post[`ppocrv5_mobile \| system@<setting>`].short_code_reject_design |
| v6t rejects S1 / S2 in 0.12 %, 0.25 % and 0 % at unclip 1.5, 1.6 and 1.4; at 2.0 it rejects `S2` in 243 / 804 = 30.2 % [27.2, 33.5], read `52` | det_post[`ppocrv6_tiny \| system@avafly_2.0`] |
| The `paddlex_1.5` reads equal the main run's on the same images, 0 of 27,336 differ | det_post_reproduces_main_run |
| v6t at the HiFi rev-2 size: any-wrong on the longer labels 9 / 10,854 = 0.0008 [0.0004, 0.0016]; `exact` FA 7 / 6,030; `norm` FA 0 / 6,030; short codes `exact` and `norm` FA 3 / 804; values 3,015 / 3,015 exact | hifi_rev2[`ppocrv6_tiny \| system \| hifi_rev2`] |
| v6t at the rev-2 HiFi stream size with defocus: other any-wrong 12.6 % [12.0, 13.2], against 4.5 % at the cycle-2 stream size | the same, compared with ppocr.json labels.pooled |
| Bench detector canvases are at most 640 px on a side, so the ports' max_side_len (768 / 960) is the identity | computed over every label and value cell (fixer check) |

## Rule changes

none. `assistant/sim/model.yaml`, the simulator, the procedures and every design are untouched.

## Fixes made

1. Recommendation rewritten as a proposal to switch `exact` to `norm` with detector boxes, addressed to the
   assistant/live and design owners. It covers why `aware` is not chosen, the all-cell `norm` silent confirm
   (0 / 41,004 for v5m and v6t), the rev-2 figures, and the conditions (crop rule, DB unclip <= 1.6 for v6t).
2. A supplement run was built and run (det_post block). It answers whether the short-code result survives the LoFi
   ports' DB settings: yes for v5m, and for v6t only up to unclip 1.6. The answer is in the short-code section,
   finding 2, the Caveats and table S1.
3. A second supplement block (hifi_rev2) reran v6t at the HiFi rev-2 camera's sizes (labels clean and defocused,
   values). Results are in finding 10 and table S2. Every main-table "HiFi" is now marked as the cycle-2 camera.
4. The B-29 table now uses per-design, per-size values (misread_base, p_false_confirm, p_false_alarm, per-class).
   The pooled design-size values are labelled as mixing two cameras. The DB-setting sensitivity of v5m's
   misread_base is noted (0.026 to 0.042, S1).
5. Finding 5: the v4m value misreads are corrected (1 / 6,030 strict FA; mass_g), and the three-segment-7 caveat is
   added.
6. Finding 2: the v6t `51` / `52` and `s1` / `s2` split is corrected (from P6).
7. Finding 1 is scoped to detector boxes of isolated printed labels. Hand-labelled tubes are noted as not benched.
8. The Tesseract whitelist and dictionaries-off configuration are disclosed in Results, Matching and finding 3.
9. The HiFi TensorRT FP16 claim is marked ASSUMED in PPOCR.md, the ppocr.py docstring, `MODELS` and ppocr.json meta.
10. The paddleocr exclusion reason is corrected: the default model source is huggingface.co, and the real reason is
    the item rule.
11. v5 provenance: the det differs from PaddlePaddle's export as well as the rec (sizes and sha256 given).
12. "line accuracy" changed to "recognition accuracy (metric not defined there)".
13. Degrade-setting contradiction resolved. "Empty reads" count corrected to 224,316 distinct `system` label reads plus
    37,386 `rec_crop` reads (was 260,496).
14. `ocr_min_px` path corrected to `requirements/requirements.yaml` reference.ocr_min_px, and marked ASSUMED; only
    the logistic width comes from the Tesseract 4-16 px fit.
15. Method: the DB settings of the Qengineering and avafly ports and of v6 tiny's `inference.yml` are listed with URLs.
    The same values appear in v5 mobile det's `inference.yml`.
16. Caveats updated: crop and DB, HiFi sizes, the orientation classifier (avafly ships it on), seven-segment glyphs,
    and runtime numerics. Runtime and How to run cover the supplement.
17. Tests: 5 new tests in `bench/tests/test_ppocr.py` (20 in total).

## Rejected review points

- **Engineering, preferred fix: PP-OCR-only cells at the live HiFi sizes for all three models.** Partly declined. The
  supplement reran v6t only. HiFi's params cite only PP-OCRv6 tiny. v4m is a proxy that no design runs, and v5m is
  LoFi's family, whose camera did not change. The Caveats say that v4m and v5m were not run at the rev-2 sizes.
- **Engineering's proposed wording: "`norm` accepted 0 of 43,416 lookalike frames per model".** Corrected rather than
  copied. 43,416 includes the AN3 variant pair, and every pool excludes it. The pooled figure is 0 of 41,004 for v5m
  and v6t, and 1 for v4m.
- **Integrity's suggested misread_base caveat ("use the HiFi value only after the rev-2-size rerun").** Superseded
  rather than added: the rerun was done, and the HiFi value is now the rev-2 one (0.0008).
- **Engineering spot check (v6t 41 / 200 `S2` rejects at unclip 2.0).** Not rejected. The full S1 run at
  n = 804 per label measures 30.2 % for `S2` (sans 121 / 201 and 101 / 201 read `52`). That is the same direction,
  and the text now uses the full-run figure.

No reviewer fact was found wrong on recheck. Each refuted claim and each problem was re-verified against the repo,
the JSON, raw.csv.gz or the cited URL before it was fixed.

## Checks

| command | result |
|---|---|
| `python3 -m bench.ppocr --supplement --workers 3 --checkpoint <scratch>/supp.ckpt.jsonl` | 204 det_post jobs (v5m, v6t) and 918 hifi_rev2 jobs (v6t). 966 s wall, 04:52:26-05:08:43 UTC. 75,174 renders, 170,850 reads. Wrote supplement.json and supplement_raw.csv.gz |
| reproduction check inside the analysis | `paddlex_1.5` against the main run's `system` reads of the same images: 0 of 27,336 differ. The Engine refactor and the image pairing are both exact |
| `python3 -m bench.ppocr --supplement --analyse-only` (copy in scratch) | re-analysis byte-identical to supplement.json |
| `python3 -m bench.ppocr --report` and `--supplement --report` | P0-P7 and S1-S2 are embedded verbatim in PPOCR.md (string check) |
| re-dump of ppocr.json before the design_role patch | byte-identical; the patch changes 1 line |
| `python3 -m pytest -q bench/tests/test_ppocr.py` | 20 passed |
| the same, with onnxruntime hidden (a stub raising ModuleNotFoundError) | 14 passed, 6 skipped cleanly ("could not import 'onnxruntime'") |
| `python3 -m pytest -q bench/tests/` | 64 passed, 1 failed: `bench/tests/test_lookalike.py::test_procedure_inputs`, KeyError 'stream' at line 159. The file is not owned. The cause is HiFi rev 2's 69 deg HFOV: `sizes_for()` now returns `stream_lofi` / `stream_hifi` |
| `python3 -m pytest -q` (full suite; pyproject testpaths exclude bench/) | 798 passed in 119 s |
| `python3 -m calc.sources` | 0 source errors, 1 warning (assistant/sim/model.yaml inject_p, not owned) |
| `ruff check --select F,E9 bench/ppocr.py bench/tests/test_ppocr.py` | all checks passed. The new lines are within 120 columns; 4 longer lines predate this pass |
| YAML validation | no YAML written |
| private ARGLASSES_OUT sim/score check | not applicable: no design, simulator, model.yaml, procedure or scorer file changed. `bench/` is not imported by `assistant/sim`, `eval` or `calc`; the only mention in `assistant/` is a docstring. No score numbers to report, and no scored row moves |

## Issues left

1. **Acceptance (d) blocked by a file this item does not own.** `bench/tests/test_lookalike.py::test_procedure_inputs`
   fails with KeyError 'stream'. Fix for the bench-lane owner or the integrator: at line 159, use
   `gap["sizes"].get("stream", gap["sizes"].get("stream_lofi"))`. Optionally add `bench/tests` to pyproject.toml
   testpaths; those tests skip without tesseract and onnxruntime. Acceptance: `python3 -m pytest -q bench/tests/`
   reports 0 failed.
2. **Switch the live matcher from `exact` to `norm` (B-29 (a), assistant/live and design owners).** Change
   `assistant/live/match.py` DEFAULT_MATCHER and `ai.policy.label_matcher` in both designs, citing bench/PPOCR.md
   "Recommendation for the live attributor" and supplement.json. Acceptance: calc.sources 0 errors. The CYCLE.md
   private run (seed 7, 100 runs, both tiers) is logged. `assistant/tests/test_live_attribution.py` passes. The
   params src cites the PP-OCR false-alarm figures, not Tesseract's.
3. **Each design declares its OCR crop rule and DB setting (B-57 (5) LoFi, B-44 HiFi).** The recogniser input should
   be the DB detector's boxes, at a stated unclip. For HiFi (v6t) the unclip must be <= 1.6, because 2.0 rejects `S2`
   in 30.2 %. Acceptance: a params.yaml field per design citing bench/PPOCR.md finding 2 and table S1;
   calc.sources 0 errors.
4. **B-29 re-derivation keyed by OCR family and size.** Add `lookalike_ocr` p_false_confirm / p_false_alarm and a
   per-class misread, using LoFi = v5m at the LoFi size (`ppocr.json`) and HiFi = v6t at the rev-2 size
   (`supplement.json` hifi_rev2). Acceptance: model.yaml entries pass calc.sources; seed-7 outputs unchanged under
   `exact` / `strict`; a test shows the LoFi and HiFi tables differ.

## Follow-ups

- **PP-OCR size sweep on the procedures' mixed-case strings** (about 4-16 px, v5m and v6t) to refit
  `ocr_logistic_width_px` and the 50 % point (B-64 "refitted on mixed case"). Acceptance: logistic w and h50 with
  bootstrap CIs and a goodness-of-fit p per model, n >= 200 per point.
- **Orientation-classifier check.** Run the avafly port's configuration with its classifier on: the rapidocr wheel
  ships a v2.0 cls model. Run it on S1 / S2 and the longer labels, v5m, LoFi size. Acceptance: `exact` / `norm` reject
  rate with and without the classifier, n >= 200 per cell, Wilson CIs.
- **Crop-margin sweep.** Recognition only, at margins 0 to 1.0 x h, for v5m and v6t. Acceptance: `exact` / `norm`
  false alarm against margin, n >= 200 per point.
- **LoFi seven-segment step.** Run v5m plus a seven-segment recogniser on the LCD cases, including a four-segment 7.
  Acceptance: exact read >= 99 % at the design sizes, n >= 200 per cell, and the 7 / 1 confusion reported.
- **Printed-label check (B-52).** Run PP-OCR on printed and hand-labelled procedure labels photographed with a design
  camera. Acceptance: n >= 10,000 frames, any-wrong per class with Wilson CIs, compared with ppocr.json and
  supplement.json.
- **Runtime equivalence.** Read a fixed set of crops with v5m under ncnn (Pi 5) and with the HiFi runtime, and compare
  with onnxruntime FP32. Acceptance: string-level agreement per class, n >= 1,000 crops.

## Open questions

- How close are PP-OCR reads on small text under ncnn on the Pi 5, and under whatever HiFi runs on the Orin NX, to
  onnxruntime FP32? The HiFi design does not declare an OCR runtime or precision (TensorRT FP16 is ASSUMED here).
- The v5 mobile files are RapidAI's conversion, and both det and rec differ from PaddlePaddle's own Hugging Face
  export. Is it numerically equivalent?
- Which ncnn port and DB setting will LoFi actually run? The Qengineering README (latency source) runs `./ocr system`
  (det then rec) at max_side_len 960, box_thresh 0.5 and unclip 1.6. avafly (RAM source) uses 768, 0.5, 2.0 with the
  classifier on. S1 shows v5m is insensitive to these settings on the short codes. Its misread_base moves from 0.026
  to 0.042 across them.
- Which OCR model, DB setting and crop rule does HiFi run? v6t's short-code result breaks at unclip 2.0.
- Should `tools/setup.sh` (not owned) install onnxruntime, onnxocr 4.0.0 and rapidocr-onnxruntime 1.4.4? The last
  one needs `--no-deps --ignore-requires-python` on Python 3.13.
- Should `bench/tests` join pyproject testpaths, so that the full suite catches bench breakage like issue 1?
