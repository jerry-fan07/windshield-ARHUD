# Cycle 4 item real-image-ocr-gap: Perception bench on real head-worn camera frames: synthetic-to-real gap of small-text OCR (ICDAR 2015 Google Glass word crops)

## Summary

The bench reads ICDAR 2015 Challenge 4 Task 4.3 word crops, captured with Google Glass. The copy is
altamisatmaja/eastimg-cv @97206e4b, which is byte-identical to three independent copies; the licence is UNVERIFIED. It
uses the bench's own decoders: Tesseract 5.3.4 adapt-stock and adapt-format through `bench/decode.py`, and
PP-OCRv5 mobile and PP-OCRv6 tiny through `bench/ppocr.py`. Words are binned by estimated cap height in real px.
Each bin is compared with `ocr_main.json` (Tesseract) and `ppocr.json` (PP-OCR) at the same heights. Only aggregates
are committed.

The fixer checked every refuted claim and every lens problem. All four refutations held, and so did every problem
except a few details listed under Rejected review points. The main fixes:

- **Vertical quads.** 285 words (114 test, 171 train) are stacked or 90-degree-rotated text, so their h_quad is the
  word length.
  - They are now excluded from every bin, fit, ratio and the margin calibration.
  - They are reported separately in `vertical_quads`, with a breakdown by aspect.
  - With them set aside, PP-OCR on capitals and digits no longer falls at >= 40 px, and its >= 40 px empty rate
    drops to 0.0 %.
  - The margin calibration was recomputed on horizontal quads. That moves h_cap and the Tesseract padding and upscale,
    so the decode was re-run in full, not just re-analysed.
- **misread_base.**
  - The mixed-case series is now committed in `headline`; 12 of the 17 object labels are mixed case.
  - The proposed text is now in ASSUMED form, with bracket [0.017, 0.36] for mixed case and [0.017, 0.24] for
    caps/digits.
  - No `derived:` src is proposed.
- **ocr_min_px.**
  - The proposal is now in ASSUMED form.
  - It adds the read ceiling, -1 / +1.8 px of systematic uncertainty from the height definition, and the 69 deg
    factor.
- **Citations and records.**
  - The capture description is re-cited to Baek §2.2 plus Karatzas.
  - The PaddleOCR IC15 use is cited to its primary doc.
  - Pilot numbers are replaced by committed values.
  - The fits table lists all 8 curves, including the logistic3 failures.
  - The oracle-whitelist and ground-truth-noise caveats are added.
  - The ratio direction is stated.
  - An unavailable PP-OCR model now stops the run instead of being dropped silently.

Re-run headline, 16-40 px band, horizontal words. Tesseract adapt-stock (all, n 3,389):

| reader | exact | ratio to synthetic | any-wrong | ratio to synthetic |
|---|---|---|---|---|
| Tesseract adapt-stock | 47.4 % (synthetic 89.4 %) | 0.53 [0.51, 0.55] | 48.7 % | 4.60 [3.85, 5.67] |

PP-OCR any-wrong on `rect_tight`, test split:

| series | PP-OCRv5 mobile | PP-OCRv6 tiny |
|---|---|---|
| caps/digits | 164 / 697 = 0.235 [0.205, 0.268] | 0.248 |
| mixed case | 137 / 386 = 0.355 [0.309, 0.404] | 0.334 |
| all | 301 / 1,083 = 0.278 | 0.279 |

The ceiling-free logistic (the simulator's form) fails on all 8 real curves (GOF p <= 0.013).

No YAML was written, and no design or simulator changed, so there is no score change.

## Files

Owned files changed, relative to `arglasses/`:

- `bench/realtext.py`
  - Vertical-quad rule: `is_vertical`, exclusion in `analyse`, `margin_samples` skips them, and a `vertical` column in
    the word table.
  - New result sections: `vertical_quads` (with `by_aspect_h_over_w`), `all_heights_incl_vertical` in `overall`, and
    `sensitivity_fits`.
  - The headline now covers every series. `TESS_PREPS` adds `rect_tight`, so padded vs unpadded Tesseract is on
    record.
  - `run_ppocr` and `main()` stop with a RuntimeError naming `P.model_status` when a PP-OCR model is unavailable
    (`--no-ppocr` skips PP-OCR).
  - SOURCE, CROSS_CHECK and LICENCE updated (Baek §2.2, LF/CRLF note, Hugging Face licence tags, dlxjj Task 4.1 only).
  - Meta updated:
    - `excluded_vertical_quad` and `analysed` per split;
    - `words_decoded` and `words_used`;
    - PP-OCR provenance and runtime;
    - the oracle note on the format whitelist;
    - the ratio direction.
  - Docstring: the pilot numbers are replaced by references to `realtext.json` `overall`. The `--parquet` claim is
    replaced by "`load_parquet()` (not wired to the command line)", and the crop is no longer said to rotate tall
    crops.
- `bench/tests/test_realtext.py`: 3 new tests, for 26 passed and 1 skipped (pyarrow absent):
  - `test_vertical_quads_are_excluded_and_reported`;
  - `test_margin_samples_skip_vertical_quads`;
  - `test_run_ppocr_refuses_an_unavailable_model`.
- `bench/results/realtext/realtext.json`: regenerated.
  - A full decode run by the fixer: 6,545 words, 51,732 decodes, Tesseract 256.3 s, PP-OCR 351.3 s.
  - Then `--analyse-only` under the final code. Every non-meta section is identical to the full run's.
  - Aggregates only: string fields are bin labels, config names and meta.
- `bench/REALTEXT.md`: rewritten throughout. It covers the data table, method, vertical quads, crops, decoders,
  results (with mixed rows), fits, large sizes, sensitivity, findings, the proposed srcs, caveats and how to run.
- `cycles/c004/real-image-ocr-gap.md`: this report.

No other file was touched. In particular, these were not: `bench/ppocr.py`, `bench/tests/test_ppocr.py`,
`bench/PPOCR.md`, `bench/results/ppocr/`, `bench/requirements.txt`, `model.yaml` and `requirements.yaml`.

Note for the integrator: other lanes' orchestrator snapshot commits picked up most of the fixer's edits from the
shared working tree, including 23f7c31 and c305a84. `git diff HEAD` on the owned paths is now down to the last
REALTEXT.md wording fix.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity; C = confirmed, R = refuted, U = unverifiable, "-" = not
reviewed by that lens. Numbers in the Fix column are from the fixer's re-run, on horizontal words.

| claim | source | verdict per lens (S / E / I) | fix |
|---|---|---|---|
| 2,077 test + 4,468 train = 6,545 words, 0 don't-care | realtext.json meta.dataset.gt; Baek §2.2 | C / C / C | Kept. 6,545 decoded; 6,260 analysed after excluding 285 vertical quads (meta.dataset.gt[split].excluded_vertical_quad 114 / 171). |
| Copy byte-identical (git blob ids) to 3 independent copies | git ls-tree, meta.dataset.cross_check | C / C / C | Added: UserWangZz and bhuvicodes2005 train gt.txt and coords.txt differ only by LF vs CRLF; identical after normalising (fixer-verified). |
| Manifest sha256 9393cb10...3030 | meta.dataset | C / - / C | None. |
| Licence UNVERIFIED; secondary sources say CC BY 4.0 | mmocr metafile.yml; STR-Fewer-Labels data.md | C / C / C | Added the conflicting Hugging Face uploader tags: MiXaiLL76 mit, Bekhouche cc-by-4.0, dlxjj none (huggingface.co/api/datasets, fixer-verified). |
| Hugging Face mirrors redirect to us.aws.cdn.hf.co, which the proxy refuses | curl through the proxy | C / C / U | Kept. Added that dlxjj/ICDAR2015 holds only Task 4.1 zips (fixer-verified via the API file list). The fixer did not re-probe the refused CDN. |
| Karatzas et al. 2015 pp. 1156-1160, doi 10.1109/ICDAR.2015.7333942 | crossref | C / - / - | None. |
| Capture description cited to Baek et al. 2019 "section 3" | arXiv 1904.01906 | R / R / - | **Fixed.** Now Baek §2.2 ("captured by Google Glasses ... noisy, blurry, rotated, low resolution"). "No intentional focus on text" is attributed to Karatzas et al. 2015. Changed in realtext.py SOURCE, REALTEXT.md and realtext.json meta (fixer-checked by pdftotext). |
| Tesseract 5.3.4, eng.traineddata 4,113,088 B, sha256 7d4322bd...70b2 | meta.decoders | C / C / C | None. |
| PP-OCRv5m / v6t rec sha256 pinned | bench/ppocr.py MODELS | C / - / - | Added the provenance caveat: the v5m file is a RapidAI ONNX conversion (onnxocr 4.0.0), not byte-identical to PaddlePaddle's; both run in onnxruntime FP32, not ncnn. |
| Margin medians per h_quad band (<16 1.195 ... >=80 1.051, n 3,449) | meta.height.margin_calibration | - / C (caveat: vertical) / C | **Recalibrated on horizontal quads**, n 3,281: 1.195 / 1.202 / 1.145 / 1.101 / 1.061 (>=80, n 77). |
| Headline Tesseract adapt-stock all n 3,464: exact 46.4 %, ratio 0.52; any-wrong 49.6 %, ratio 4.68 | headline | C / C / C | **Superseded by the re-run**: n 3,389, exact 47.4 %, ratio 0.53 [0.51, 0.55]; any-wrong 48.7 %, ratio 4.60 [3.85, 5.67]. Mixed rows added. Table note: 19.2 / 20.1 / 17.8 % of band words take the 30 px synthetic rate (share_above_grid). |
| adapt-format all 52.2 %, ratio 0.58; upper_digit stock any-wrong 1065/2151 | headline | - / C / C | Superseded: format all 53.4 %, ratio 0.59 [0.57, 0.61]; stock upper_digit any-wrong 1024/2105 = 0.486 [0.465, 0.508]. |
| PP-OCRv5m upper_digit 16-40 n 710: any-wrong 169/710 = 0.238; v6t 181/710 | headline | C / C / C | Superseded: 164/697 = 0.235 [0.205, 0.268]; v6t 173/697 = 0.248. Mixed series added: 137/386 = 0.355 / 129/386 = 0.334. |
| PP-OCR vs ppocr.json "design band (20-30 px)": exact ratio 0.78 / 0.77, any-wrong ratio 5.1 / 26 | ppocr_vs_synthetic | C / C / C | Renamed to "design-size cells (20.0-30.3 render px, about 17.7-26.8 real px on LoFi)". Re-run gives 0.80 / 0.79 and 4.9 / 25. |
| Tesseract flat 42-49 %; PP-OCR falls at >= 40 px; PP-OCR >= 40 px empty 6.7-14.9 % | tesseract / ppocr bins | - / R / C | **Fixed.** The fall and the empties came from vertical quads. Now PP-OCR caps/digits holds at >= 40 px (v5m 76.2 %); all-words dips at 28-40 from mixed case; empty 0.0 % at >= 40. Finding 4 rewritten. |
| Logistic3 fits; logistic2 fails on every curve (GOF p <= 0.007) | fits | C (qualified) / C / C | **Fixed.** The table lists all 8 curves, with the 4 logistic3 GOF failures in bold. v5m ud logistic2 is "w 35.5 [22.5, 50]", not "at the bound". Added a lowest-bin note. Now logistic2 GOF p <= 0.013 and v5m ud x0.5 10.3 [8.3, 11.3]. |
| Synthetic logistic3 lot+pn / pn values | ocr_main.json fits | C / - / - | None. |
| Height-estimate scatter widens w 0.36 to ~0.84 px; real widths 2.6-6.5x | REALTEXT derivation | C / C / C | Recomputed with the new fits: widths 1.03-2.60 px = 2.9-7.2x the synthetic 0.36. |
| Synthetic misread lower end 5/300 = 0.017 | ocr_main.json | C / - / - | None. |
| x1.13 sim/real px at 66 deg; ocr_min_px ASSUMED 12 | bench/README.md trap 2; requirements.yaml | C / C / - | Added x1.14 at 69 deg (HiFi rev 2): 11.8 / 11.2 sim px. |
| PaddleOCR uses IC15 (per a scout, UNVERIFIED) | - | C (fix asked) / - / - | **Fixed.** Cited to recognition.en.md lines 86-96 (fixer-verified). The training-sources point is cited to arXiv 2606.13108 §3.1, which itemises none. |
| Overall test exact v5m 64.9 / v6t 66.9 %; padded 35.1 / 33.9; Tesseract rect 41.8 / 47.3 vs native 25.8 / 31.9 | overall | C / C / C | Superseded. On horizontal words: 67.8 / 69.8 %. With vertical words included (all_heights_incl_vertical): 64.9 / 66.9 %. Padded v5m 36.9 %. Tesseract rect 44.0 / 49.8 vs native 27.1 / 33.5. |
| Pilots: Tesseract 0.46 padded / 0.48 unpadded; PP-OCR 0.35 / 0.69 | none committed | U / (problem) / (problem) | **Removed.** Tesseract now also decodes rect_tight: padding costs 1-4 points (stock 44.0 vs 47.5 %, format 49.8 vs 51.2 %, `overall`). The PP-OCR pair is replaced by the committed 36.9 / 67.8 %. |
| Decode time 331 s / 601 s | meta.decode_timing_s | U / C / C | Superseded by the fixer's run: 256.3 / 351.3 s (meta.decode_timing_s; internal record only). |
| Proposed srcs: misread_base upper bracket 0.24 (caps/digits), [0.017, 0.24], "same text serves as the bracket"; ocr_min_px "derived (bracket)", "close to 12" | REALTEXT.md | - / R / R | **Fixed.** Committed a class table. Bracket [0.017, 0.36] for mixed case and [0.017, 0.24] for caps/digits. The kept-value text is now ASSUMED and no `derived:` src is proposed (P15). Same-family synthetic values added (v5m 0.0369, v6t 0.0008, PPOCR.md). ocr_min_px is now "ASSUMED (kept at 12; real-frame bracket)", with ceiling 0.78 / 0.76 and "the centre alone does not validate the curve". |
| Item tests 23 passed, 1 skipped; analyse-only reproduces the full run | pytest | - / C / - | Now 26 passed, 1 skipped. Analyse-only reproduction re-checked by the fixer. |
| Only the owned files changed; no YAML, sim or procedure change; no content committed | git | - / - / C | Still true after the fixes. |

## Rule changes

none

## Fixes made

1. **Vertical quads** (engineering, major).
   - realtext.py: `is_vertical(q)` (h_quad > w_quad). Vertical words are decoded but left out of every bin, fit,
     ratio, sensitivity and the margin calibration.
   - Reported in `vertical_quads`, per split, with `by_aspect_h_over_w` bins 1.0-1.2 / 1.2-1.5 / >= 1.5.
   - `overall` gains `all_heights_incl_vertical`, the comparable figure for published IC15 accuracies.
   - Counts per split in meta.dataset.gt: `excluded_vertical_quad` 114 / 171 and `analysed` 1,963 / 4,297.
   - The docstring no longer says the `rect` crop applies PaddleOCR's 90-degree rotation.
   - Full decode re-run.
   - REALTEXT.md: Data row, Method paragraph, Finding 4, the large-sizes paragraph and a caveat.
2. **Margin calibration on horizontal quads.** n 3,281. The >= 80 px band fell from n 145 (68 vertical) to 77:
   median 1.061 [1.049, 1.088].
3. **misread_base proposal** (engineering and integrity, major; sources minor).
   - realtext.py commits the headline for every series, mixed included.
   - REALTEXT.md gives a three-class table, with the mixed-case bracket 0.36 as the relevant upper end. 12 of 17
     labels are mixed case (model.yaml misread_base src, fixer-verified).
   - Same-family synthetic lower values (PPOCR.md) are added.
   - The kept-value text is ASSUMED.
   - The text states that no `derived:` src fits, because no rate is the simulator's quantity.
   - The Tesseract figure is labelled "test + train", and the PP-OCRv5 provenance is in the text.
4. **ocr_min_px proposal.**
   - The prefix is now "ASSUMED (kept at 12; real-frame bracket)".
   - Added the ceiling 0.78 / 0.76, -1 / +1.8 px of systematic uncertainty from `sensitivity_fits` (a new section:
     logistic3 refit under the tight and coverage height definitions) and the 69 deg factor.
   - Added "the centre alone does not validate the curve" (>= 0.998 vs 0.72-0.79).
5. **Fits table**: all 8 curves with every logistic3 GOF failure shown, the logistic2 w corrected and the lowest-bin
   note added. Finding 3 states which curves logistic3 fits and which it does not.
6. **Finding 2 ranges**, re-derived from the re-run across all three series:
   - Tesseract any-wrong ratio 3.6-4.6x in the band and 2.9-6.4x per bin.
   - PP-OCR 4.2-29x at the design-size cells and 13-36x at the stream size.
7. **Design band renamed** to "design-size cells (20.0-30.3 render px)", with its about 17.7-26.8 real px on LoFi
   (PPOCR.md, README trap 2).
8. **Finding 4**: the tessdoc LSTM x-height limit is cited (FAQ-Old.md line 328, fixer-verified) and qualified with
   "may apply ... untested". After the exclusion it bears on the mixed-case fall.
9. **Citations.**
   - Baek §2.2 plus Karatzas for the capture.
   - PaddleOCR recognition.en.md lines 86-96 for the IC15 use.
   - arXiv 2606.13108 §3.1 for the unitemised PP-OCRv6 training data.
   - Ground-truth noise caveat from Baek §4.5: 1.3 / 6.1 / 24.1 %, fixer-verified.
10. **Pilots removed.**
    - Tesseract `rect_tight` added to `TESS_PREPS`, so the padding effect is committed (1-4 points).
    - The docstring and REALTEXT.md cite `overall` only.
11. **Oracle whitelist**: the adapt-format caveat is in the Decoders paragraph, a Caveats bullet, the ocr_min_px
    bullet and meta.format_whitelist.
12. **Ratio direction**: stated, with the reciprocal example 1 / 0.531 = 1.88 [1.81, 1.96]. Also in meta.
13. **Headline clamp note**: share_above_grid (19.2 / 20.1 / 17.8 %) is stated under the headline table.
14. **Silent PP-OCR drop**: `run_ppocr` and `main()` raise a RuntimeError naming `P.model_status` reason, and a test
    covers it.
15. **`--parquet` doc**: now says "`load_parquet()` (not wired to the command line; needs pyarrow)".
16. **Provenance details**: the LF/CRLF note, the Hugging Face licence tag conflict, dlxjj Task 4.1 only, and the
    PP-OCRv5 RapidAI conversion and onnxruntime FP32 (meta.decoders.ppocr provenance and runtime).

## Rejected review points

- **Integrity, Data claim evidence**: it cites the IC15 counts to "Baek et al. 2019 section 3". That is wrong. They
  are in §2.2 ("Real-world datasets for evaluation"); §3 is "STR Framework Analysis" (pdftotext of arXiv 1904.01906).
  The fix uses §2.2.
- **Engineering, capture fix wording "section 2"**: §2.2, as the sources lens gives it, is the more precise anchor
  and was used.
- **Sources, capture fix "regenerate with --analyse-only"**: not enough once the vertical-quad fix lands. Excluding
  vertical quads changes the margin calibration, which moves every word's h_cap. That changes Tesseract's padding,
  max(round(h_cap), 6) px, and its adapt-upscale decision, so the raw decodes change. A full decode re-run was done.
- **Sources, misread_base fix "use the all-words value 317/1110 as the upper bracket"**: replaced by the mixed-case
  value. The constant serves the object labels, and 12 of the 17 are mixed-case names (model.yaml misread_base src).
  All three classes are tabulated.
- **Sources, proposed ocr_min_px text starting "derived (bracket):"**: not used. A value kept inside a bracket is
  ASSUMED (model.yaml header; CYCLE.md P15), and a `derived:` prefix on a value the text does not derive would raise
  its grade. The integrity lens's ASSUMED form was used.
- **Engineering, meta key name `removed_vertical_quad`**: named `excluded_vertical_quad`. The words are still decoded
  and reported in `vertical_quads`, not removed from the run.
- **Engineering's expected re-run values** (164/694 = 0.236, Tesseract 47.4 %): these assumed only the exclusion.
  With the margin recalibrated too, the band holds 697 caps/digit words (164/697 = 0.235) and 3,389 Tesseract words
  (47.4 %).
- **Sources, engineering and integrity: "GOF p <= 0.007 / 0.0071"**: superseded by the re-run (logistic2 GOF p <=
  0.013; v5m ud 0.0131). The integrity lens's logistic3 failure list (v6t all, Tesseract all) is kept. After the re-run
  it also includes Tesseract adapt-stock upper_digit (p 0.040).
- **Engineering, Finding 2 ranges "3.61-4.71 / 4.29-31.4 / 12.9-35.6"**: right for the old run. Re-derived from the
  re-run as 3.6-4.6 / 4.2-29 / 13-36.
- **Engineering, the h_quad > w_quad rule (qualified, not rejected)**: kept as specified. It also catches some narrow
  horizontal words: PP-OCR reads 13-14 of the 25 test words with h/w 1.0-1.2 exactly, against 1 of 73 at >= 1.5.
  This is disclosed in REALTEXT.md with `by_aspect_h_over_w`. A rotation rule is listed under Issues left.

## Checks

- `cd arglasses && python3 -m calc.sources`: 0 source errors, 1 warning (assistant/sim/model.yaml inject_p, not this
  item's file), 749 data records.
- YAML: none written or edited by this item.
- `python3 -m pytest -q -p no:cacheprovider bench/tests/test_realtext.py`: 26 passed, 1 skipped (parquet test,
  pyarrow absent).
- `ruff check --select F,E9 bench/realtext.py bench/tests/test_realtext.py`: all checks passed.
- Full suite on a frozen `git archive HEAD` snapshot with the final owned files overlaid:
  - `python3 -m pytest -q -p no:cacheprovider`: **1397 passed, 1 skipped**, exit 0 (830.7 s).
  - `pytest bench/tests` on the same snapshot with the final files: 91 passed, 1 skipped.
- Full suite on the live shared tree, final: `python3 -m pytest -q -p no:cacheprovider` gave **1408 passed, 1
  skipped**, exit 0 (344.8 s). The run logs a BrokenPipeError traceback from `build/lofi/runtime/lofi_mock_gateway.py`,
  which is server-side log noise, not a test failure. An earlier live-tree run during the pass had 4 failed and 13
  errors, all in `build/lofi/tests/test_lofi_cad.py` and `test_lofi_measure.py`. Other lanes were editing those files
  at the time; this item does not own them, and they do not import the bench. They pass now.
- Full decode re-run: `python3 -m bench.realtext`. 6,545 words, 51,732 decodes, decode 256.3 s Tesseract + 351.3 s
  PP-OCR, 740.9 s total.
- `--analyse-only`: reproduces every non-meta section of the full run exactly.
- Content check: realtext.json holds only bin labels, config names and meta strings. There is no transcription or
  read string (`test_committed_results_hold_no_strings`, plus a fixer scan of every string path).
- **Private ARGLASSES_OUT sim/score check: not run, not needed.** No design, simulator model or YAML changed; the item
  proposes srcs for cycle 5 without applying them. Score numbers: unchanged (no change by construction).
- Web: no fixer web searches. Fetches were limited to allowed primary sources: arXiv 1904.01906 and 2606.13108,
  raw.githubusercontent tessdoc and PaddleOCR docs, and the huggingface.co API. No refused host was contacted.

## Issues left

1. **B-29 read-rate ceiling in perception.py** (engineer).
   - Add a pmax term to `p_text_frame` so the text channel can follow the real curves.
   - Acceptance:
     - model.yaml can configure logistic3 with w 2.6 px and pmax 0.78 (realtext.json fits, PP-OCRv5m upper_digit);
     - pytest is green;
     - a private ARGLASSES_OUT run reports R-AI-4..8 and the text-channel recall per tier before and after.
2. **Analyst adoption of the proposed srcs** (cycle 5): misread_base in ASSUMED form with the real-frame bracket,
   the ocr_logistic_width_px addition, and the ocr_min_px ASSUMED comment.
   - Acceptance:
     - model.yaml and requirements.yaml cite `bench/results/realtext/realtext.json` fields verbatim;
     - `calc.sources` reports 0 errors;
     - no `derived:` src sits on a value that differs from the cited rate.
3. **Design-camera printed-label measurement.** Run PP-OCR on the 17 procedure object labels plus lookalikes, printed,
   at 12-40 px cap height, on each design's camera.
   - Acceptance:
     - n >= 200 per bin, Wilson CIs;
     - realtext.json schema, so ratios against both the synthetic benches and IC15 can be computed;
     - recorded as MEASURED for that design.
4. **End-to-end detector run on full IC15 frames.**
   - Acceptance:
     - per-bin rates including detection misses and box errors, set beside the annotated-quad rates;
     - needs the full frames from rrc.cvc.uab.es or a verified mirror.
5. **Rotate tall crops instead of excluding them.** Apply PaddleOCR's `get_rotate_crop_image` rule: rotate crops with
   h/w >= 1.5 by 90 degrees, and use the word's short side as its height.
   - Acceptance:
     - `vertical_quads` reports rotated rates (the engineering lens saw v5m 17/73 with rotation, against 1/73 now);
     - rotated words with a valid height enter the bins;
     - the 1.0-1.5 aspect band is re-examined.
6. **pyarrow in tools/setup.sh.** bench/requirements.txt is owned by another lane.
   - Acceptance: the parquet test in test_realtext.py runs and passes instead of skipping.
7. **Integrator: re-run the full suite on the merged tree.** Other lanes' build/lofi tests failed transiently
   during this pass while those files were being edited. The final live-tree run passed (1408 passed, 1 skipped).
   - Acceptance: `python3 -m pytest -q` passes on the merged cycle-4 tree.

## Follow-ups

- Cycle 5 analyst: decide on the three proposed srcs (REALTEXT.md "What it could inform").
- Engineer: B-29 ceiling term, then re-score; see Issue 1.
- Per-class misread probability, applied to frames that read, which model.yaml misread_base note already names as a
  follow-up. The real-frame class table (caps/digits 0.24, mixed 0.36) is the first real input for it.
- When `us.aws.cdn.hf.co` is allowed: cross-check a parquet mirror against the GitHub copy with `load_parquet()`,
  and wire a `--parquet` flag if it is useful.

## Open questions

- Hosts. `us.aws.cdn.hf.co` (Hugging Face Xet storage) is refused by the proxy. Allowing it would let the parquet
  mirrors be read and cross-checked. `rrc.cvc.uab.es` needs registration; it would verify the licence (UNVERIFIED),
  the frame size and the Task 4.3 crop rule.
- Contamination. Whether PP-OCRv5 / v6 training used IC15 test images is not published (UNVERIFIED): the PP-OCRv6
  report §3.1 itemises no sources. Tesseract's training data is not IC15 to our knowledge (UNVERIFIED).
- Whether the h/w 1.0-1.2 words should stay excluded. More than half of them are readable horizontal words, so the
  exclusion is conservative. See Issue 5.
