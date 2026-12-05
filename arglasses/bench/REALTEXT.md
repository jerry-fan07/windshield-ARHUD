# Real-frame text bench: the synthetic-to-real gap of small-text OCR on head-worn camera frames

Cycle 4, side-lane item `real-image-ocr-gap` (backlog B-52 real frames, B-64; `cycles/c004/side_items.json`). Code:
`bench/realtext.py`; tests: `bench/tests/test_realtext.py`; results: `bench/results/realtext/realtext.json`
(aggregates only).

Every OCR number behind the simulator's text channel is an ideal-optics limit measured on synthetic renders:
`ocr_logistic_width_px` and `blur_frac_max` in `assistant/sim/model.yaml` (from `bench/results/ocr_main.json` and
`ocr_degrade.json`), the `ocr_min_px` centre in `requirements/requirements.yaml`, and the ASSUMED `misread_base`. This
bench reads **real word crops cut from head-worn camera frames** with the bench's own decoders, bins them by estimated
cap height in real pixels (the bench's unit), and sets each bin beside the synthetic curve at the same height.

**Status: derived evidence on public city scene text. It is never MEASURED for a design.** It shows how far the
synthetic curves sit from real head-worn frames; it does not measure either design's camera, optics, runtime or labels.

## Data

| item | value |
|---|---|
| dataset | ICDAR 2015 Robust Reading Competition, Challenge 4 "Incidental Scene Text", Task 4.3 word recognition crops (Karatzas et al., ICDAR 2015, pp. 1156-1160, doi:10.1109/ICDAR.2015.7333942, metadata read at api.crossref.org) |
| capture | captured with Google Glass under the wearer's natural movements; many crops are noisy, blurry or rotated and some are low resolution (Baek et al. 2019, https://arxiv.org/pdf/1904.01906 section 2.2). Incidental text: the wearer did not focus on it (Karatzas et al. 2015) |
| copy used | https://github.com/altamisatmaja/eastimg-cv at commit `97206e4b11966d3b7f67746d98d860d925efb6b9` (files added in `9b6bff41`, 2025-06-04), paths `data/ch3_word_recognition/{test_set,training_set}`: the original `ch4_test_word_images_gt` (2,077 crops + `coords.txt`), `Challenge4_Test_Task3_GT.txt`, `ch4_training_word_images_gt` (4,468 crops + `gt.txt` + `coords.txt`) |
| provenance check | every `word_N.png` git blob id at that commit equals the blob at the same name in three independent GitHub copies (UserWangZz/ocr_training @37f68b5c, bhuvicodes2005/Light-weight-Dataset-Pruning-for-Optical-Character-Recognition-OCR @d2e2a3fb, simplify23/Light-STR-Competition-No.5 @281b5e55): 2,077 / 2,077 test and 4,468 / 4,468 train crops byte-identical in all three (`git ls-tree` of blob-less clones, 2026-12-05). The test GT file has the same blob id as bhuvicodes2005's `ICDAR/Test/gt.txt`; the train GT and both `coords.txt` match simplify23's. UserWangZz's and bhuvicodes2005's train `gt.txt` and both `coords.txt` have other blob ids: they use LF line endings where this copy has CRLF, and are identical after normalising line endings (checked by the cycle-4 fixer). Counts equal the published IC15 recognition set (4,468 / 2,077, Baek et al. 2019). Recorded in `realtext.json` meta.dataset.cross_check, with a manifest sha256 of every image (`9393cb10...3030`) |
| licence | **UNVERIFIED**. The original terms are on rrc.cvc.uab.es (downloads after registration), which this sandbox cannot reach. Secondary sources give CC BY 4.0 (open-mmlab/mmocr `dataset_zoo/icdar2015/metafile.yml`; ku21fan/STR-Fewer-Labels `data.md`, which links https://rrc.cvc.uab.es/?ch=4&com=downloads). The GitHub copy states no licence for the data. The Hugging Face uploaders' licence tags conflict: MiXaiLL76/ICDAR2015_OCR is tagged `license:mit`, Bekhouche/IC15_STR `license:cc-by-4.0`, dlxjj/ICDAR2015 has none (huggingface.co/api/datasets, 2026-12-05). Used here for research benchmarking; only aggregate rates are committed: no image, no transcription, no read string |
| Hugging Face mirrors | the scouts' mirrors (MiXaiLL76/ICDAR2015_OCR @7993b8bd, Bekhouche/IC15_STR @e5254a03, dlxjj/ICDAR2015 @58ed0792) could not be used: every data file redirects (302) to `us.aws.cdn.hf.co`, which the sandbox proxy refuses (403). dlxjj/ICDAR2015 holds only the Task 4.1 zips (full frames and localisation GT), not word crops. `load_parquet()` (needs pyarrow) is in the code but not wired to the command line, and is untested on a real mirror here |
| don't-care | words transcribed `###`, `#` or empty are dropped: 0 of 2,077 test and 0 of 4,468 train lines (the recognition set excludes don't-care regions) |
| cache | `$ARGLASSES_CACHE/realtext` or `~/.cache/arglasses/realtext` (sparse clone, 74 MB; raw decodes with read strings stay there) |

## Method

**Height (the bench's unit: cap height of a flat 'H' in pixels of the image the decoder receives).** Each crop is the
axis-aligned bounding box of its word quadrilateral, and `coords.txt` gives the quad in crop pixels. For each word:

* `h_quad` = mean length of the quad's two side edges + 1 (vertices are inclusive pixel coordinates), native px;
* `r(text)` = ink extent of the transcription / ink extent of 'H' in DejaVu Sans, the bench font (1.00 for EXIT,
  1.04 for caps strings with S or O, 1.06 with ascenders, about 1.29-1.33 with descenders, 0.75 x-height only);
  clamped to 0.6-1.45 (1 word clamped);
* `m(h_quad)` = the annotators' margin, h_quad / ink height, measured on 3,449 rectified caps/digit words of both
  splits whose DejaVu ink ratio is 0.98-1.06 (ink rows = first to last row with >= 2 % Otsu ink pixels, text made
  dark by the border-ring rule), median per h_quad band;
* `h_cap = h_quad / (r(text) * m(h_quad))`.

| h_quad band (px) | n | m, Otsu rows (primary): median [95 % CI] (IQR) | m, `render.measured_cap_px` (sensitivity) |
|---|---|---|---|
| < 16 | 388 | 1.195 [1.182, 1.225] (1.08-1.34) | 1.305 |
| 16-24 | 1,105 | 1.202 [1.188, 1.218] (1.09-1.34) | 1.289 |
| 24-40 | 1,198 | 1.144 [1.136, 1.154] (1.05-1.26) | 1.225 |
| 40-80 | 613 | 1.097 [1.088, 1.107] (1.03-1.18) | 1.164 |
| >= 80 | 145 | 1.051 [1.046, 1.063] (1.02-1.10) | 1.170 |

The margin falls with size: it is partly a fixed number of pixels (about 2.3 px at 14 px, 5 px at 100 px, from the medians). The estimated cap heights span 10.4 / 14.5 / 20.7 / 30.3 /
63.4 px at the 5 / 25 / 50 / 75 / 95th percentiles (h_quad 13.3 / 18.6 / 25.2 / 36.6 / 73.5 px).

**Crops.** `rect`: the quad warped to a horizontal rectangle at native scale (cubic); `native`: the crop as
distributed (tilted text stays tilted). Plain names are padded by max(round(h_cap), 6) px of the crop border's median
on every side (the bench pads its renders with paper white by the same rule); `_tight` names are not padded.
Tesseract reads `rect` (headline) and `native` in 8-bit grey; padding changes its rate little (pilot, 600 test words:
0.46 padded, 0.48 unpadded). PP-OCR reads colour `rect_tight` (headline: the annotators' quad, 1.05-1.2 x the ink
height, stands in for the DB detector box the designs crop), `rect` (the bench's padded crop) and `native_tight` (the
crop STR benchmarks feed). The pairing matters: PP-OCRv5 mobile read 35.1 % of padded rectified test crops and 64.9 %
of unpadded ones (`overall`), because the recogniser resizes each crop to 48 px high and a margin of one cap height on
each side shrinks the text to a third of its input.

**Decoders.** Tesseract 5.3.4 (eng.traineddata 4,113,088 B, sha256 7d4322bd...70b2) through `bench/decode.py` (`prep_for_ocr`,
`tesseract_args`, `ocr_batch`, `outcome`, imported read-only): `adapt-stock` and `adapt-format`, with the adapt
upscale decided and scaled from the estimated h_cap. A real word has no class, so `format` whitelists every character
of each class the transcription uses (A-Z if it has a capital, a-z, 0-9) plus its other characters: the analogue of
the bench's lot-number whitelist A-Z0-9. The whitelist is taken from the ground-truth transcription, an oracle no
deployed reader has, so the adapt-format real rates are optimistic; neither design runs a whitelist (model.yaml
`ocr_logistic_width_px` src). Test and train splits (Tesseract was not trained on IC15 to our knowledge, UNVERIFIED).
PP-OCRv5 mobile (the LoFi family) and PP-OCRv6 tiny (the model HiFi's params cite) through `bench/ppocr.py`
`Recognizer` (read-only import, pinned sha256; `bench/ppocr.py` MODELS): the v5 mobile recogniser is the RapidAI ONNX
conversion bundled in onnxocr 4.0.0 (rec sha256 5825fc7e...), not byte-identical to PaddlePaddle's own
PP-OCRv5_mobile_rec_onnx; v6 tiny is byte-identical to PaddlePaddle's official ONNX. Both run in onnxruntime FP32, not
the LoFi's ncnn runtime. Recognition only (no detection, no orientation classifier), **test split only**: a
recogniser may have seen IC15 training images, because PaddleOCR's recognition training guide uses ICDAR2015 as its
quick-start dataset and ships its train and test label files
(https://raw.githubusercontent.com/PaddlePaddle/PaddleOCR/main/docs/version2.x/ppocr/model_train/recognition.en.md,
lines 86-96). Whether v5 / v6 trained on IC15 test images is not published (UNVERIFIED): the PP-OCRv6 technical
report describes a curated in-house dataset inherited from PP-OCRv5 plus synthetic and industrial data, without
listing sources (https://arxiv.org/pdf/2606.13108 section 3.1, "Data").

**Outcomes** (`decode.outcome` after whitespace removal, case-sensitive; PP-OCR reads NFKC-normalised first, as
`ppocr.canon`): **exact** = read; **any-wrong** = a non-empty wrong string (the simulator's misread quantity);
**empty** = nothing read; they sum to 1 per word. Diagnostics: case ignored, and the STR benchmark protocol (lower
case, ASCII letters and digits only) for comparison with published IC15 accuracies. Wilson 95 % intervals
(`stats.wilson`). Bins are half-open `[lo, hi)`: 8-12, 12-16, 16-20, 20-28, 28-40 px as the item asks, plus < 8,
>= 40 and the 12-14 / 14-16 split at the 14 px adapt switch. Series: `all`, `upper_digit` (no lower-case letter: the
closest real class to the bench's lot and part numbers) and `mixed`.

**Synthetic reference.** `bench/results/ocr_main.json`, DejaVu Sans, lot + part numbers pooled (200 renders per
height), the same Tesseract config. Each real word gets the synthetic rate linearly interpolated at its h_cap on the
4-30 px grid (clamped at 30 px above it; the clamped share is reported per bin); a bin's reference is the mean over
its words, so the reference follows the bin's real height mix. Ratios real / synthetic carry a parametric bootstrap
CI (B 2,000, both arms resampled Binomial(n, k / n), as `bench/stats.py`). The synthetic empty rate is 0 at >= 8 px,
so its ratio is undefined and only the difference is given. PP-OCR has no synthetic height sweep: it is compared with
`bench/results/ppocr/ppocr.json` (clean label cells, expected strings, both fonts) in the same height band, `system`
cells with real `rect_tight` crops and `rec_crop` cells (the bench's padded crop) with real `rect` crops.

## Results (full run 2026-12-05, `python3 -m bench.realtext`; decodes 331 s Tesseract, 601 s PP-OCR on 4 CPUs)

All rates are per word, single frame, % [Wilson 95 %]. "Ratio" is real / synthetic [bootstrap 95 %].

### Headline: the procedures' size band (16-40 px estimated cap height)

The procedures' reads span about 15-41 real px (requirements.yaml `ocr_min_px` note: 20.0 / 16.8 simulator px at
the smallest, 17.7 / 14.7 real px; bench/README.md: a 3.5 mm pipette digit at 300 mm is 41.4 px). `headline` in
`realtext.json`:

| reader (crop, words) | series | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|---|
| Tesseract adapt-stock (rect, test + train) | all | 3,464 | 46.4 [44.8, 48.1] | 49.6 [47.9, 51.3] | 4.0 | 89.4 | 0.52 [0.50, 0.54] | 10.6 | 4.68 [3.91, 5.74] |
| Tesseract adapt-stock | upper_digit | 2,151 | 46.4 [44.3, 48.5] | 49.5 [47.4, 51.6] | 4.1 | 89.5 | 0.52 [0.49, 0.54] | 10.5 | 4.71 [3.91, 5.83] |
| Tesseract adapt-format | all | 3,464 | 52.2 [50.6, 53.9] | 37.5 [35.9, 39.2] | 10.2 | 90.2 | 0.58 [0.56, 0.60] | 9.8 | 3.83 [3.15, 4.76] |
| Tesseract adapt-format | upper_digit | 2,151 | 52.7 [50.6, 54.8] | 35.1 [33.1, 37.1] | 12.2 | 90.3 | 0.58 [0.56, 0.61] | 9.7 | 3.61 [2.99, 4.50] |
| PP-OCRv5 mobile (rect_tight, test) | all | 1,110 | 70.7 [68.0, 73.3] | 28.6 [26.0, 31.3] | 0.7 | see PP-OCR table | | | |
| PP-OCRv5 mobile | upper_digit | 710 | 75.5 [72.2, 78.5] | **23.8 [20.8, 27.1]** (169) | 0.7 | | | | |
| PP-OCRv6 tiny (rect_tight, test) | all | 1,110 | 70.7 [68.0, 73.3] | 28.9 [26.3, 31.7] | 0.4 | | | | |
| PP-OCRv6 tiny | upper_digit | 710 | 74.2 [70.9, 77.3] | **25.5 [22.4, 28.8]** (181) | 0.3 | | | | |

### Tesseract per bin (rect, test + train, `tesseract.rect.pooled`)

adapt-stock, `upper_digit` (n 3,978):

| bin (px) | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| < 8 | 21 (short 179) | 33.3 [17.2, 54.6] | 57.1 [36.5, 75.5] | 9.5 | 82.6 | 0.40 [0.17, 0.64] | 17.4 | 3.29 [1.98, 4.80] |
| 8-12 | 336 | 41.7 [36.5, 47.0] | 53.9 [48.5, 59.1] | 4.5 | 90.2 | 0.46 [0.40, 0.52] | 9.8 | 5.50 [4.37, 7.08] |
| 12-16 | 808 | 43.8 [40.4, 47.3] | 51.7 [48.3, 55.2] | 4.5 | 91.4 | 0.48 [0.44, 0.52] | 8.6 | 5.98 [4.72, 7.92] |
| 16-20 | 623 | 41.9 [38.1, 45.8] | 55.1 [51.1, 58.9] | 3.0 | 90.4 | 0.46 [0.42, 0.51] | 9.6 | 5.73 [4.42, 7.74] |
| 20-28 | 965 | 48.2 [45.0, 51.3] | 47.4 [44.2, 50.5] | 4.5 | 88.1 | 0.55 [0.51, 0.59] | 11.9 | 3.97 [3.15, 5.24] |
| 28-40 | 563 | 48.1 [44.0, 52.3] | 47.1 [43.0, 51.2] | 4.8 | 90.9 (78 % of words above the 30 px grid) | 0.53 [0.48, 0.58] | 9.1 | 5.19 [3.55, 8.64] |
| >= 40 | 662 | 36.1 [32.5, 39.8] | 52.3 [48.5, 56.0] | 11.6 | 91.0 (all clamped at 30 px) | 0.40 [0.36, 0.44] | 9.0 | 5.81 [3.87, 10.24] |
| 12-14 | 397 | 45.8 [41.0, 50.8] | 48.6 [43.7, 53.5] | 5.5 | 91.3 | 0.50 [0.44, 0.55] | 8.7 | 5.59 [4.29, 7.63] |
| 14-16 | 411 | 41.8 [37.2, 46.7] | 54.7 [49.9, 59.5] | 3.4 | 91.4 | 0.46 [0.41, 0.51] | 8.6 | 6.37 [4.70, 9.37] |

adapt-format, `upper_digit`:

| bin (px) | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| 8-12 | 336 | 44.0 [38.8, 49.4] | 38.1 [33.1, 43.4] | 17.9 | 90.7 | 0.49 [0.43, 0.55] | 9.3 | 4.09 [3.18, 5.46] |
| 12-16 | 808 | 50.5 [47.1, 53.9] | 33.8 [30.6, 37.1] | 15.7 | 92.2 | 0.55 [0.51, 0.59] | 7.8 | 4.35 [3.36, 5.96] |
| 16-20 | 623 | 49.8 [45.8, 53.7] | 38.8 [35.1, 42.7] | 11.4 | 90.8 | 0.55 [0.50, 0.59] | 9.2 | 4.22 [3.23, 5.83] |
| 20-28 | 965 | 54.3 [51.1, 57.4] | 33.2 [30.3, 36.2] | 12.5 | 88.7 | 0.61 [0.57, 0.65] | 11.3 | 2.94 [2.28, 3.90] |
| 28-40 | 563 | 53.3 [49.2, 57.4] | 34.3 [30.5, 38.3] | 12.4 | 92.4 | 0.58 [0.53, 0.63] | 7.6 | 4.51 [2.99, 8.17] |
| >= 40 | 662 | 39.3 [35.6, 43.0] | 35.6 [32.1, 39.4] | 25.1 | 92.5 | 0.42 [0.38, 0.47] | 7.5 | 4.75 [3.10, 8.95] |

All words (`all`, n 6,545): adapt-stock exact 47.6 / 48.7 / 45.3 / 48.5 / 44.2 % in 8-12 / 12-16 / 16-20 / 20-28 /
28-40 px (n 700 / 1,346 / 1,031 / 1,528 / 905), ratios 0.53 / 0.53 / 0.50 / 0.55 / 0.49; adapt-format 48.6 / 54.6 /
51.9 / 54.4 / 49.0 %, ratios 0.54 / 0.59 / 0.57 / 0.61 / 0.53. Every bin from 8 px up has n >= 200 for Tesseract;
only < 8 px falls short (44 words). Test and train agree within a few points (adapt-stock exact 41.8 % test, 46.4 %
train; adapt-format 47.3 / 51.0 %).

### PP-OCR per bin (rect_tight, test split, `ppocr.rect_tight.test`)

| bin (px) | v5m n | v5m exact | v5m any-wrong | v6t exact | v6t any-wrong | v5m `upper_digit` n | v5m exact | v5m any-wrong | v6t exact | v6t any-wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| 8-12 | 193 (short 7) | 54.4 [47.4, 61.3] | 45.1 [38.2, 52.1] | 60.6 [53.6, 67.2] | 39.4 [32.8, 46.4] | 101 (short 99) | 54.5 [44.8, 63.8] | 44.6 [35.2, 54.3] | 58.4 [48.7, 67.5] | 41.6 [32.5, 51.3] |
| 12-16 | 376 | 62.2 [57.2, 67.0] | 37.8 [33.0, 42.8] | 69.1 [64.3, 73.6] | 30.9 [26.4, 35.7] | 243 | 66.7 [60.5, 72.3] | 33.3 [27.7, 39.5] | 74.1 [68.2, 79.2] | 25.9 [20.8, 31.8] |
| 16-20 | 304 | 68.8 [63.3, 73.7] | 31.2 [26.3, 36.7] | 66.8 [61.3, 71.8] | 33.2 [28.2, 38.7] | 196 (short 4) | 71.9 [65.3, 77.8] | 28.1 [22.2, 34.7] | 69.9 [63.1, 75.9] | 30.1 [24.1, 36.9] |
| 20-28 | 507 | 74.6 [70.6, 78.2] | 24.7 [21.1, 28.6] | 77.3 [73.5, 80.7] | 22.1 [18.7, 25.9] | 324 | 78.1 [73.3, 82.2] | 21.3 [17.2, 26.1] | 78.7 [73.9, 82.8] | 21.0 [16.9, 25.7] |
| 28-40 | 299 | 66.2 [60.7, 71.3] | 32.4 [27.4, 37.9] | 63.5 [57.9, 68.8] | 36.1 [30.9, 41.7] | 190 (short 10) | 74.7 [68.1, 80.4] | 23.7 [18.2, 30.2] | 71.1 [64.2, 77.0] | 28.4 [22.5, 35.2] |
| >= 40 | 386 | 57.0 [52.0, 61.8] | 29.5 [25.2, 34.3] | 57.8 [52.8, 62.6] | 35.5 [30.9, 40.4] | 261 | 62.5 [56.4, 68.1] | 22.6 [17.9, 28.1] | 61.7 [55.7, 67.4] | 31.4 [26.1, 37.3] |

PP-OCR's empty rate is 0-1.6 % below 40 px and 6.7-14.9 % above. The test split holds 2,077 words, so the
`upper_digit` series falls short of 200 in 8-12, 16-20 and 28-40 px (shortfalls in the table and in `n_shortfall`).
Whole test split (`overall`): exact 64.9 [62.8, 66.9] % v5m and 66.9 [64.9, 68.9] % v6t on `rect_tight`; under the
STR protocol 67.8 % and 70.4 %; on `native_tight` 59.6 % and 60.5 %. Tesseract on `rect`: 41.8 % stock, 47.3 % format.

### PP-OCR against its synthetic bench (`ppocr_vs_synthetic`)

| model | synthetic cells (ppocr.json, clean labels) | synthetic exact | real crops, same band | real exact | ratio exact | synthetic any-wrong | real any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| v5m | `system`, design sizes 20.0-30.3 px, n 14,472 | 95.1 | rect_tight, n 586 | 74.4 [70.7, 77.8] | 0.78 [0.74, 0.82] | 4.9 | 24.9 | 5.1 [4.3, 6.0] |
| v5m | `system`, stream size 7.4-11.1 px, n 7,236 | 96.4 | rect_tight, n 137 | 48.9 [40.7, 57.2] | 0.51 [0.42, 0.59] | 3.6 | 50.4 | 13.8 [11.2, 16.9] |
| v5m | `rec_crop` (padded), 20-30 px, n 7,236 | 80.2 | rect (padded), n 578 | 40.7 [36.7, 44.7] | 0.51 [0.46, 0.56] | 19.8 | 55.0 | 2.78 [2.54, 3.02] |
| v6t | `system`, design sizes, n 14,472 | 99.1 | rect_tight, n 586 | 76.5 [72.8, 79.7] | 0.77 [0.74, 0.81] | 0.9 | 23.0 | 26 [21, 33] |
| v6t | `system`, stream size, n 7,236 | 98.6 | rect_tight, n 137 | 54.7 [46.4, 62.8] | 0.56 [0.47, 0.64] | 1.4 | 45.3 | 32 [24, 41] |
| v6t | `rec_crop` (padded), 20-30 px | 83.2 | rect (padded), n 578 | 38.9 [35.0, 43.0] | 0.47 [0.42, 0.52] | 16.8 | 59.9 | 3.56 [3.24, 3.85] |

(`all` series; `upper_digit` is within 5 points: v5m design band 78.5 % exact, ratio 0.83 [0.78, 0.87].)

### Fits (fine bins of >= 5 words; bin-mean heights 6.6-44 px for Tesseract, 7.6-44 px for PP-OCR, 8.7-44 px for PP-OCR `upper_digit`; `fits`)

| reader, series | logistic3 x50 (px) | w (px) | pmax | 50 % read at (px) | GOF p | logistic2 |
|---|---|---|---|---|---|---|
| v5m, upper_digit (n 1,142, 20 bins) | 8.8 [6.4, 10.0] | 2.34 [1.14, 4.07] | 0.762 [0.728, 0.794] | 10.3 [8.7, 11.2] | 0.64 | does not fit (w at the 50 px bound, GOF p 0.007) |
| v6t, upper_digit | 9.2 [7.6, 9.9] | 0.95 [0.40, 2.22] | 0.747 [0.721, 0.777] | 9.8 [8.8, 10.5] | 0.23 | does not fit (GOF p 6e-4) |
| v5m, all (n 1,815) | 7.6 [5.6, 9.1] | 2.75 [1.68, 4.12] | 0.711 [0.683, 0.740] | 10.0 [8.5, 11.0] | 0.11 | does not fit |
| Tesseract adapt-format, upper_digit (n 3,530) | 6.2 [-0.1, 8.4] | 2.53 [1.20, 5.78] | 0.528 [0.510, 0.552] | 13.6 [11.3, 16.3] | 0.11 | does not fit |
| Tesseract adapt-stock, upper_digit | 3.3 [-15.6, 8.6] (unresolved) | 4.1 [0.7, 17.1] | 0.470 [0.445, 0.515] | not reached | 0.06 | does not fit |
| synthetic Tesseract lot + pn, adapt-stock (ocr_main.json) | 5.36 [5.25, 5.49] | 0.39 [0.32, 0.48] | 0.892 | 5.45 | | |
| synthetic Tesseract pn, adapt-stock, logistic3 4-30 px (the simulator's 0.36 is a logistic2 refit at 4-16 px) | 5.28 [5.16, 5.39] | 0.33 [0.25, 0.41] | 0.994 | 5.28 | | |

The real rates also fall at >= 40 px for every reader, and for PP-OCR on all words already at 28-40 px (the logistic3
averages this fall into its ceiling).

**Height-estimate scatter widens a fitted rise.** The margin ratio's IQR in the 16-24 px band (1.09-1.34 around 1.20)
is a relative spread of about 15 % (IQR / 1.349 / median); at 9 px that is a scatter of about 1.4 px, which alone
would widen a true logistic of w 0.36 px to about sqrt(0.36^2 + (1.4 x sqrt(3) / pi)^2) = 0.84 px (derived here; an
upper estimate, because part of the ratio's spread is the Otsu measurement's own noise). v5m's 2.34 [1.14, 4.07] and
Tesseract-format's 2.53 [1.20, 5.78] exceed it; v6t's 0.95 [0.40, 2.22] does not.

### Sensitivity

* **Height definition** (`sensitivity`, re-binned decodes; the adapt upscale decision keeps the primary h_cap). A
  tight quad (m = 1) moves words 1.05-1.20x up the axis; the coverage estimator (m 1.16-1.31) moves them down by
  6-11 %. The level of every bin barely moves: Tesseract adapt-stock `upper_digit` exact 45.2 / 42.8 / 45.7 / 49.0 %
  (12-16 / 16-20 / 20-28 / 28-40, tight) and 43.0 / 42.0 / 49.6 / 45.5 % (coverage) against 43.8 / 41.9 / 48.2 /
  48.1 % primary; the ratios stay 0.47-0.56. For v5m `upper_digit` the rise below 16 px shifts with the definition
  (12-16 px: 59.4 % tight, 66.7 % primary, 71.3 % coverage), so the PP-OCR centre carries about +/-1.5 px of
  systematic uncertainty from the margin.
* **Crop** (`overall`, test): rectification is worth 15-16 points for Tesseract (rect 41.8 / 47.3 % vs native 25.8 /
  31.9 %, stock / format) and 5-6 points for PP-OCR (rect_tight vs native_tight); the bench's padding costs PP-OCR
  about 30 points (above). The synthetic PP-OCR `rec_crop` cells carry the same padding penalty (80-83 % against 95-99
  % for `system`).

## Findings

1. **The synthetic curves overstate real head-worn reads by about 2x for Tesseract and 1.2-2x for PP-OCR.** In the
   procedures' band (16-40 px) Tesseract reads 46-53 % of real words exactly against 89-90 % for the matched
   synthetic renders (ratio 0.52-0.58); PP-OCR reads 74-79 % of real words in the design band (20-30 px) against 95-99 % in its synthetic `system`
   cells (ratio 0.77-0.83), and about half (ratio 0.47-0.56) at the stream size (7.4-11.1 px).
2. **Any-wrong, the simulator's misread quantity, is 4-5x the synthetic rate for Tesseract and 4-26x for PP-OCR
   at the design sizes (14-36x at the stream size).**
   The designs' family returns a wrong string for 24-29 % of real words at 16-40 px (v5m `upper_digit` 23.8 %
   [20.8, 27.1], 169 / 710), almost never nothing (empty <= 1 %). Without a whitelist Tesseract's wrong strings are
   49.5 %.
3. **Most of the gap is a ceiling, not a shift of the rise.** Tesseract shows no rise at all between 8 and 40 px:
   every bin sits at 42-49 % (stock) and no logistic places a resolved rise inside the data. PP-OCR rises from about
   54-61 % at 8-12 px to 75-79 % at 20-28 px, with a fitted centre of 8.8-9.2 px, width 0.95-2.34 px and ceiling
   0.75-0.76 (caps/digits). The simulator's ceiling-free logistic cannot represent any of these real curves (the
   logistic2 fit fails on every one).
4. **Real reads fall at the largest sizes** for every reader: at >= 40 px for all, and for PP-OCR on all words already
   at 28-40 px (PP-OCR v5m 74.6 / 66.2 / 57.0 % at 20-28 / 28-40 / >= 40 px; Tesseract adapt-stock `upper_digit`
   48.2 / 48.1 / 36.1 %), which the synthetic grid (4-30 px) cannot show. One untested explanation: large incidental
   text is more often close, oblique or partly cut.

## What it could inform (cycle 5; this item edits neither file)

`assistant/sim/model.yaml` belongs to another item this cycle, and `requirements/requirements.yaml` is not owned here.
Proposed src texts, for the analyst to adopt, adjust or reject:

* **`misread_base`** (ASSUMED 0.017). Candidate upper bracket, the designs' OCR family on real head-worn frames:
  > derived: bench/results/realtext/realtext.json headline (decoder ppocr, config ppocrv5_mobile, prep rect_tight,
  > split test, series upper_digit).procedure_band.any_wrong: 169 / 710 = 0.238 [0.208, 0.271] (Wilson 95 %) wrong
  > strings per word on ICDAR 2015 Challenge 4 word crops (Google Glass, incidental city scene text; capitals and
  > digits; estimated cap height 16-40 real px; PP-OCRv5 mobile recognition on the annotated word quad, no detection,
  > one frame, no vote); PP-OCRv6 tiny 181 / 710 = 0.255 [0.224, 0.288]; Tesseract 5.3.4 adapt-stock 1065 / 2151 =
  > 0.495 [0.474, 0.516]. An upper bracket: text read in passing (motion blur, perspective, stylised fonts) rather
  > than a label held in view; the synthetic lower end is 5 / 300 = 0.017 (bench/results/ocr_main.json, sans pn,
  > h 20-30 px). Replace with the design camera on printed procedure labels (bench/README.md gaps).

  If the value is kept at 0.017, the same text serves as the bracket [0.017, 0.24]. Structurally the constant stays
  inert while perception.py draws a misread only after a failed k-of-n vote (model.yaml misread_base note).
* **`ocr_logistic_width_px`** (derived 0.36 from synthetic Tesseract part numbers). The real frames cannot be fitted
  in the simulator's ceiling-free form, so they give no direct replacement; they bound the width and expose the
  missing ceiling:
  > ... Real head-worn frames (bench/results/realtext/realtext.json fits, ICDAR 2015 Google Glass word crops, capitals
  > and digits, fit bins at mean estimated cap height 8.7-44 real px): in logistic3 form the designs' PP-OCRv5 mobile
  > rises with w 2.34 [1.14, 4.07] px (PP-OCRv6 tiny 0.95 [0.40, 2.22]) about a centre of 8.8 [6.4, 10.0] px (9.2
  > [7.6, 9.9]) under a ceiling of 0.762 [0.728, 0.794] (0.747 [0.721, 0.777]); height-estimate scatter alone would
  > widen 0.36 to about 0.84 px; the real widths are 2.6-6.5x the synthetic 0.36 (1.1-2.8x the scatter-widened 0.84);
  > the ceiling-free form does not fit any real curve (GOF p <= 0.007). Engineer followup B-29: a read-rate ceiling.

  A candidate correction if the form stays ceiling-free: none is defensible from these data; with a ceiling term,
  w 2.3 px (v5m) and pmax 0.76 are the derived pair.
* **`ocr_min_px`** (requirements, ASSUMED 12 simulator px, the logistic's 50 % point). Real frames put the absolute
  50 % exact-read point of PP-OCR at 10.3 [8.7, 11.2] (v5m) and 9.8 [8.8, 10.5] (v6t) real px for capitals and
  digits, i.e. 11.6 and 11.1 simulator px at 66 deg (x 1.13, bench/README.md trap 2), close to the ASSUMED 12;
  Tesseract adapt-format reaches 50 % at 13.6 [11.3, 16.3] real px and adapt-stock never does. Proposed comment:
  > derived (bracket): bench/results/realtext/realtext.json fits, ppocr rect_tight upper_digit logistic3 x0.5:
  > 10.3 [8.7, 11.2] real px (PP-OCRv5 mobile), 9.8 [8.8, 10.5] (PP-OCRv6 tiny) on ICDAR 2015 Google Glass word
  > crops = 11.6 / 11.1 simulator px at 66 deg; incidental city scene text, not the designs' camera or labels.

## Caveats

* **City scene text, not tube labels or part tags.** Shop signs, posters and street text, read in passing; fonts, layouts and contrast differ from printed procedure labels, and nothing here was framed on purpose.
* **Google Glass optics and capture, not the designs' cameras.** Glass frames are low resolution, often motion-blurred
  and defocused; neither design's sensor, lens, ISP, stream or exposure is represented.
* **Recognition on annotated quads.** PP-OCR ran without its detector: a real pipeline adds detection misses and box
  errors (bench/PPOCR.md), so the end-to-end rates would be lower. Tesseract got rectified, padded crops.
* **Height is estimated, not rendered.** h_cap depends on the margin calibration (systematic: the two ink estimators differ by
  6-11 %) and the DejaVu Sans case ratio; mixed-case words carry more of this error than caps/digits.
* **Per word, one frame.** No temporal vote; the simulator's misread is drawn after a failed k-of-n vote.
* **Ground-truth noise.** Baek et al. 2019 (https://arxiv.org/pdf/1904.01906 section 4.5) report mislabelled words
  across the seven STR benchmarks, IC15 among them: 1.3 % ignoring special characters, 6.1 % counting them, 24.1 %
  counting case. Part of any-wrong (case- and punctuation-sensitive here) is label noise or a convention mismatch;
  the case-and-punctuation share is bounded by the STR-protocol diagnostic (headline `exact_alnum_casefold`, given
  beside the headline table).
* **Oracle whitelist.** Tesseract adapt-format whitelists the classes of each word's own transcription; no deployed
  reader has that oracle, so its real rates are optimistic.
* **Vertical words excluded.** Stacked vertical and 90-degree-rotated words (quad taller than wide) are left out of
  every bin; a detector pipeline would meet them too (PaddleOCR rotates crops with h/w >= 1.5 before recognition), so
  the binned rates describe horizontal text only.
* **Licence UNVERIFIED** and the copy is third-party (byte-identical to three other independent copies, which supports
  but does not prove that it equals the RRC distribution). Only aggregates are committed.
* **Contamination.** PP-OCR was run on the test split only; whether PP-OCRv5 / v6 training used IC15 test images is
  not published (UNVERIFIED). Tesseract's training data is not IC15 to our knowledge (UNVERIFIED).

## How to run

```
cd arglasses
python3 -m bench.realtext --fetch          # once: sparse clone of the pinned commit into the cache (74 MB)
python3 -m bench.realtext                  # full run (about 20 min on 4 shared CPUs) -> bench/results/realtext/realtext.json
python3 -m bench.realtext --analyse-only   # re-analyse the cached decodes (about 1-4 min)
python3 -m bench.realtext --quick          # smoke run, 40 words per split, output to a temp dir
python3 -m pytest -q bench/tests/test_realtext.py
```

The analyse-only rerun reproduces the full run's tables exactly (checked 2026-12-05). Tests run offline on an
ICDAR-format fixture rendered in the test; the decoder tests skip without Tesseract and the parquet test without
pyarrow (not installed here, so `load_parquet` is untested on this machine).

## Open questions

* Host `us.aws.cdn.hf.co` (Hugging Face Xet storage) would let the parquet mirrors be read and cross-checked; host
  `rrc.cvc.uab.es` (registration) would verify the licence, the frame size and the Task 4.3 crop rule.
* A real-camera printed-chart run (bench/README.md gaps) on each design's camera would replace this proxy for all
  three constants.
