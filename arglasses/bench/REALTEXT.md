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
| provenance check | every `word_N.png` git blob id at that commit equals the blob at the same name in three independent GitHub copies (UserWangZz/ocr_training @37f68b5c, bhuvicodes2005/Light-weight-Dataset-Pruning-for-Optical-Character-Recognition-OCR @d2e2a3fb, simplify23/Light-STR-Competition-No.5 @281b5e55): 2,077 / 2,077 test and 4,468 / 4,468 train crops byte-identical in all three (`git ls-tree` of blob-less clones, 2026-12-05). The test GT file has the same blob id as bhuvicodes2005's `ICDAR/Test/gt.txt`; the train GT and both `coords.txt` match simplify23's. UserWangZz's and bhuvicodes2005's train `gt.txt` and both `coords.txt` have other blob ids: they use LF line endings where this copy has CRLF, and are identical after normalising line endings (checked by the cycle-4 fixer). Counts equal the published IC15 recognition set (4,468 / 2,077, Baek et al. 2019 section 2.2). Recorded in `realtext.json` meta.dataset.cross_check, with a manifest sha256 of every image (`9393cb10...3030`) |
| licence | **UNVERIFIED**. The original terms are on rrc.cvc.uab.es (downloads after registration), which this sandbox cannot reach. Secondary sources give CC BY 4.0 (open-mmlab/mmocr `dataset_zoo/icdar2015/metafile.yml`; ku21fan/STR-Fewer-Labels `data.md`, which links https://rrc.cvc.uab.es/?ch=4&com=downloads). The GitHub copy states no licence for the data. The Hugging Face uploaders' licence tags conflict: MiXaiLL76/ICDAR2015_OCR is tagged `license:mit`, Bekhouche/IC15_STR `license:cc-by-4.0`, dlxjj/ICDAR2015 has none (huggingface.co/api/datasets, 2026-12-05). Used here for research benchmarking; only aggregate rates are committed: no image, no transcription, no read string |
| Hugging Face mirrors | the scouts' mirrors (MiXaiLL76/ICDAR2015_OCR @7993b8bd, Bekhouche/IC15_STR @e5254a03, dlxjj/ICDAR2015 @58ed0792) could not be used: every data file redirects (302) to `us.aws.cdn.hf.co`, which the sandbox proxy refuses (403). dlxjj/ICDAR2015 holds only the Task 4.1 zips (full frames and localisation GT), not word crops. `load_parquet()` (needs pyarrow) is in the code but not wired to the command line, and is untested on a real mirror here |
| don't-care | words transcribed `###`, `#` or empty are dropped: 0 of 2,077 test and 0 of 4,468 train lines (the recognition set excludes don't-care regions) |
| vertical quads | 285 words (114 test, 171 train) whose quad is taller than wide (h_quad > w_quad; every word has >= 3 characters) are stacked vertical or 90-degree-rotated text, whose h_quad is the word's length, not its character height. They are decoded but left out of every bin, fit, ratio and the margin calibration, and reported in `vertical_quads` (meta.dataset.gt[split].excluded_vertical_quad). 6,545 words decoded, **6,260 analysed** (test 1,963, train 4,297) |
| cache | `$ARGLASSES_CACHE/realtext` or `~/.cache/arglasses/realtext` (sparse clone, 74 MB; raw decodes with read strings stay there) |

## Method

**Height (the bench's unit: cap height of a flat 'H' in pixels of the image the decoder receives).** Each crop is the
axis-aligned bounding box of its word quadrilateral, and `coords.txt` gives the quad in crop pixels. For each word:

* `h_quad` = mean length of the quad's two side edges + 1 (vertices are inclusive pixel coordinates), native px;
* `r(text)` = ink extent of the transcription / ink extent of 'H' in DejaVu Sans, the bench font (1.00 for EXIT,
  1.04 for caps strings with S or O, 1.06 with ascenders, about 1.29-1.33 with descenders, 0.75 x-height only);
  clamped to 0.6-1.45 (1 word clamped);
* `m(h_quad)` = the annotators' margin, h_quad / ink height, measured on 3,281 rectified caps/digit words of both
  splits with a horizontal quad whose DejaVu ink ratio is 0.98-1.06 (ink rows = first to last row with >= 2 % Otsu ink
  pixels, text made dark by the border-ring rule), median per h_quad band;
* `h_cap = h_quad / (r(text) * m(h_quad))`.

| h_quad band (px) | n | m, Otsu rows (primary): median [95 % CI] (IQR) | m, `render.measured_cap_px` (sensitivity) |
|---|---|---|---|
| < 16 | 387 | 1.195 [1.178, 1.227] (1.08-1.34) | 1.304 |
| 16-24 | 1,104 | 1.202 [1.188, 1.217] (1.09-1.34) | 1.290 |
| 24-40 | 1,163 | 1.145 [1.135, 1.155] (1.05-1.26) | 1.221 |
| 40-80 | 550 | 1.101 [1.090, 1.111] (1.03-1.19) | 1.157 |
| >= 80 | 77 | 1.061 [1.049, 1.088] (1.03-1.14) | 1.129 |

The margin falls with size: it is partly a fixed number of pixels (about 2.3 px at 14 px, 6 px at 100 px, from the
medians). The two ink estimators differ by 5-9 % per band. The estimated cap heights of the 6,260 analysed words span
10.3 / 14.4 / 20.2 / 28.8 / 55.2 px at the 5 / 25 / 50 / 75 / 95th percentiles (h_quad 13.2 / 18.5 / 24.6 / 35.0 /
64.3 px).

**Vertical quads.** A quad taller than wide marks stacked or 90-degree-rotated text; the bench has no vertical text
and the designs' PP-OCR pipeline rotates crops with h/w >= 1.5 before recognition, so these words are set aside
rather than binned at a height that is really their length (median estimated h_cap 60 px). They read badly on every
crop (`vertical_quads`): Tesseract adapt-stock 3.2 % exact (rect, 285 words), PP-OCRv5 mobile 14.9 % with 50.9 % empty
and PP-OCRv6 tiny 16.7 % with 25.4 % empty (rect_tight, 114 test words). The rule also catches some narrow horizontal
words: PP-OCR read 13 (v5m) and 14 (v6t) of the 25 test words with h/w 1.0-1.2 exactly, against 3-4 of 16 at 1.2-1.5
and 1 of 73 at >= 1.5 (`vertical_quads` by_aspect_h_over_w).

**Crops.** `rect`: the quad warped to a horizontal rectangle at native scale (cubic), as PaddleOCR's
`get_rotate_crop_image` would cut it but without its 90-degree rotation of tall crops (vertical words are excluded
instead); `native`: the crop as distributed (tilted text stays tilted). Plain names are padded by max(round(h_cap), 6)
px of the crop border's median on every side (the bench pads its renders with paper white by the same rule); `_tight`
names are not padded. Tesseract reads `rect` (headline), `rect_tight` and `native` in 8-bit grey; padding costs it
1-4 points on the 1,963 horizontal test words (`overall`: adapt-stock 44.0 % padded vs 47.5 % unpadded, adapt-format
49.8 vs 51.2 %). PP-OCR reads colour `rect_tight` (headline: the annotators' quad, 1.06-1.20 x the ink height, stands
in for the DB detector box the designs crop), `rect` (the bench's padded crop) and `native_tight` (the crop STR
benchmarks feed). The pairing matters: PP-OCRv5 mobile read 36.9 % of padded rectified test crops and 67.8 % of
unpadded ones (`overall`), because the recogniser resizes each crop to 48 px high and a margin of one cap height on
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
CI (B 2,000, both arms resampled Binomial(n, k / n), as `bench/stats.py`). The item asks for a synthetic-to-real
ratio; it is reported as real / synthetic (`ratio_real_over_synthetic`, below 1 when real frames read fewer words).
Synthetic / real is its reciprocal with the CI bounds inverted, e.g. Tesseract adapt-stock headline exact
1 / 0.531 = 1.88 [1.81, 1.96]. The synthetic empty rate is 0 at >= 8 px,
so its ratio is undefined and only the difference is given. PP-OCR has no synthetic height sweep: it is compared with
`bench/results/ppocr/ppocr.json` (clean label cells, expected strings, both fonts) in the same height band, `system`
cells with real `rect_tight` crops and `rec_crop` cells (the bench's padded crop) with real `rect` crops.

## Results (full run 2026-12-05 by the cycle-4 fixer: `python3 -m bench.realtext`, then `--analyse-only` for the committed file; decodes 256 s Tesseract, 351 s PP-OCR on 4 shared CPUs)

All rates are per word, single frame, % [Wilson 95 %], on the 6,260 horizontal words. "Ratio" is real / synthetic
[bootstrap 95 %].

### Headline: the procedures' size band (16-40 px estimated cap height)

The procedures' reads span about 15-41 real px (requirements.yaml `ocr_min_px` note: 20.0 / 16.8 simulator px at
the smallest, 17.7 / 14.7 real px; bench/README.md: a 3.5 mm pipette digit at 300 mm is 41.4 px). `headline` in
`realtext.json`:

| reader (crop, words) | series | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|---|
| Tesseract adapt-stock (rect, test + train) | all | 3,389 | 47.4 [45.8, 49.1] | 48.7 [47.0, 50.4] | 3.8 | 89.4 | 0.53 [0.51, 0.55] | 10.6 | 4.60 [3.85, 5.67] |
| Tesseract adapt-stock | upper_digit | 2,105 | 47.5 [45.3, 49.6] | 48.6 [46.5, 50.8] (1,024) | 3.9 | 89.5 | 0.53 [0.51, 0.56] | 10.5 | 4.63 [3.87, 5.68] |
| Tesseract adapt-stock | mixed | 1,284 | 47.4 [44.7, 50.2] | 48.8 [46.1, 51.6] | 3.7 | 89.3 | 0.53 [0.50, 0.57] | 10.7 | 4.55 [3.78, 5.60] |
| Tesseract adapt-format | all | 3,389 | 53.4 [51.7, 55.1] | 37.2 [35.6, 38.8] | 9.4 | 90.2 | 0.59 [0.57, 0.61] | 9.8 | 3.79 [3.12, 4.68] |
| Tesseract adapt-format | upper_digit | 2,105 | 54.0 [51.8, 56.1] | 34.9 [32.9, 37.0] | 11.1 | 90.3 | 0.60 [0.57, 0.63] | 9.7 | 3.59 [2.99, 4.50] |
| Tesseract adapt-format | mixed | 1,284 | 52.4 [49.7, 55.1] | 40.9 [38.2, 43.6] | 6.7 | 90.0 | 0.58 [0.55, 0.62] | 10.0 | 4.10 [3.37, 5.16] |
| PP-OCRv5 mobile (rect_tight, test) | all | 1,083 | 72.0 [69.3, 74.6] | 27.8 [25.2, 30.5] (301) | 0.2 | see PP-OCR table | | | |
| PP-OCRv5 mobile | upper_digit | 697 | 76.5 [73.2, 79.5] | **23.5 [20.5, 26.8]** (164) | 0.0 | | | | |
| PP-OCRv5 mobile | mixed | 386 | 64.0 [59.1, 68.6] | **35.5 [30.9, 40.4]** (137) | 0.5 | | | | |
| PP-OCRv6 tiny (rect_tight, test) | all | 1,083 | 72.0 [69.3, 74.6] | 27.9 [25.3, 30.6] (302) | 0.1 | | | | |
| PP-OCRv6 tiny | upper_digit | 697 | 75.2 [71.8, 78.2] | **24.8 [21.8, 28.2]** (173) | 0.0 | | | | |
| PP-OCRv6 tiny | mixed | 386 | 66.3 [61.5, 70.9] | **33.4 [28.9, 38.3]** (129) | 0.3 | | | | |

Synthetic reference: 19.2 % of the band's words (20.1 % for `upper_digit`, 17.8 % for `mixed`) lie above the 30 px
synthetic grid and take its 30 px rate (`synthetic.share_above_grid`). Under the STR protocol (case and punctuation
ignored, `exact_alnum_casefold`) the PP-OCR exact rates rise by 1-3 points (v5m 74.0 / 77.8 / 67.1 %, v6t 74.5 /
77.5 / 69.2 % for all / upper_digit / mixed) and Tesseract adapt-stock's by about 9 points (56.2 % all).

### Tesseract per bin (rect, test + train, `tesseract.rect.pooled`)

adapt-stock, `upper_digit` (n 3,794):

| bin (px) | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| < 8 | 21 (short 179) | 33.3 [17.2, 54.6] | 57.1 [36.5, 75.5] | 9.5 | 82.6 | 0.40 [0.17, 0.65] | 17.4 | 3.29 [2.03, 4.82] |
| 8-12 | 336 | 41.7 [36.5, 47.0] | 53.9 [48.5, 59.1] | 4.5 | 90.2 | 0.46 [0.40, 0.52] | 9.8 | 5.50 [4.37, 7.22] |
| 12-16 | 807 | 43.9 [40.5, 47.3] | 51.7 [48.2, 55.1] | 4.5 | 91.4 | 0.48 [0.44, 0.52] | 8.6 | 5.98 [4.75, 8.00] |
| 16-20 | 622 | 42.0 [38.1, 45.9] | 55.0 [51.1, 58.9] | 3.1 | 90.4 | 0.46 [0.42, 0.51] | 9.6 | 5.73 [4.48, 7.64] |
| 20-28 | 938 | 49.6 [46.4, 52.8] | 46.3 [43.1, 49.5] | 4.2 | 88.1 | 0.56 [0.52, 0.60] | 11.9 | 3.87 [3.07, 5.10] |
| 28-40 | 545 | 50.1 [45.9, 54.3] | 45.5 [41.4, 49.7] | 4.4 | 90.9 (77 % of words above the 30 px grid) | 0.55 [0.50, 0.60] | 9.1 | 5.02 [3.46, 8.58] |
| >= 40 | 525 | 44.6 [40.4, 48.8] | 49.0 [44.7, 53.2] | 6.5 | 91.0 (all clamped at 30 px) | 0.49 [0.44, 0.54] | 9.0 | 5.44 [3.58, 9.49] |
| 12-14 | 396 | 46.0 [41.1, 50.9] | 48.5 [43.6, 53.4] | 5.6 | 91.3 | 0.50 [0.45, 0.56] | 8.7 | 5.57 [4.29, 7.55] |
| 14-16 | 411 | 41.8 [37.2, 46.7] | 54.7 [49.9, 59.5] | 3.4 | 91.4 | 0.46 [0.41, 0.51] | 8.6 | 6.37 [4.72, 9.27] |

adapt-format, `upper_digit`:

| bin (px) | n | exact | any-wrong | empty | synthetic exact | ratio exact | synthetic any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| 8-12 | 336 | 44.0 [38.8, 49.4] | 38.1 [33.1, 43.4] | 17.9 | 90.7 | 0.49 [0.43, 0.55] | 9.3 | 4.09 [3.18, 5.46] |
| 12-16 | 807 | 50.6 [47.1, 54.0] | 33.8 [30.6, 37.2] | 15.6 | 92.2 | 0.55 [0.51, 0.59] | 7.8 | 4.36 [3.40, 5.93] |
| 16-20 | 622 | 49.8 [45.9, 53.8] | 38.7 [35.0, 42.6] | 11.4 | 90.8 | 0.55 [0.50, 0.59] | 9.2 | 4.21 [3.18, 5.81] |
| 20-28 | 938 | 55.9 [52.7, 59.0] | 32.9 [30.0, 36.0] | 11.2 | 88.7 | 0.63 [0.59, 0.67] | 11.3 | 2.92 [2.27, 3.90] |
| 28-40 | 545 | 55.4 [51.2, 59.5] | 33.9 [30.1, 38.0] | 10.6 | 92.4 | 0.60 [0.55, 0.65] | 7.6 | 4.46 [2.96, 7.97] |
| >= 40 | 525 | 48.6 [44.3, 52.8] | 39.4 [35.3, 43.7] | 12.0 | 92.5 | 0.53 [0.47, 0.58] | 7.5 | 5.26 [3.43, 9.86] |

All words (`all`, n 6,260): adapt-stock exact 47.6 / 48.8 / 45.6 / 49.8 / 45.7 / 40.2 % in 8-12 / 12-16 / 16-20 /
20-28 / 28-40 / >= 40 px (n 700 / 1,345 / 1,025 / 1,491 / 873 / 782), ratios 0.53 / 0.53 / 0.50 / 0.57 / 0.50 / 0.44;
adapt-format 48.6 / 54.6 / 52.2 / 55.8 / 50.6 / 44.4 %, ratios 0.54 / 0.59 / 0.58 / 0.63 / 0.55 / 0.48. Mixed case
(`mixed`, n 2,466), adapt-stock: 53.0 / 56.1 / 51.1 / 50.1 / 38.4 / 31.1 % in the same bins. Every bin from 8 px up
has n >= 200 for Tesseract; only < 8 px falls short (44 words). Test and train agree within a few points (adapt-stock
exact 44.0 % test, 48.1 % train; adapt-format 49.8 / 52.9 %).

### PP-OCR per bin (rect_tight, test split, `ppocr.rect_tight.test`)

| bin (px) | v5m n | v5m exact | v5m any-wrong | v6t exact | v6t any-wrong | v5m `upper_digit` n | v5m exact | v5m any-wrong | v6t exact | v6t any-wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| 8-12 | 193 (short 7) | 54.4 [47.4, 61.3] | 45.1 [38.2, 52.1] | 60.6 [53.6, 67.2] | 39.4 [32.8, 46.4] | 101 (short 99) | 54.5 [44.8, 63.8] | 44.6 [35.2, 54.3] | 58.4 [48.7, 67.5] | 41.6 [32.5, 51.3] |
| 12-16 | 376 | 62.2 [57.2, 67.0] | 37.8 [33.0, 42.8] | 69.1 [64.3, 73.6] | 30.9 [26.4, 35.7] | 243 | 66.7 [60.5, 72.3] | 33.3 [27.7, 39.5] | 74.1 [68.2, 79.2] | 25.9 [20.8, 31.8] |
| 16-20 | 303 | 69.0 [63.6, 73.9] | 31.0 [26.1, 36.4] | 66.7 [61.2, 71.7] | 33.3 [28.3, 38.8] | 196 (short 4) | 71.9 [65.3, 77.8] | 28.1 [22.2, 34.7] | 69.9 [63.1, 75.9] | 30.1 [24.1, 36.9] |
| 20-28 | 492 | 75.6 [71.6, 79.2] | 24.0 [20.4, 27.9] | 78.7 [74.8, 82.0] | 21.1 [17.8, 25.0] | 315 | 79.0 [74.2, 83.2] | 21.0 [16.8, 25.8] | 79.7 [74.9, 83.8] | 20.3 [16.2, 25.1] |
| 28-40 | 288 | 69.1 [63.5, 74.2] | 30.9 [25.8, 36.5] | 66.3 [60.7, 71.5] | 33.7 [28.5, 39.3] | 186 (short 14) | 76.9 [70.3, 82.4] | 23.1 [17.6, 29.7] | 73.1 [66.3, 79.0] | 26.9 [21.0, 33.7] |
| >= 40 | 299 | 69.6 [64.1, 74.5] | 30.4 [25.5, 35.9] | 69.9 [64.5, 74.8] | 30.1 [25.2, 35.5] | 206 | 76.2 [70.0, 81.5] | 23.8 [18.5, 30.0] | 75.2 [68.9, 80.6] | 24.8 [19.4, 31.1] |

Mixed case (`mixed`, every bin short of 200): v5m / v6t exact 54.3 / 63.0 % (8-12 px, n 92), 54.1 / 60.2 % (12-16,
133), 63.6 / 60.7 % (16-20, 107), 69.5 / 76.8 % (20-28, 177), 54.9 / 53.9 % (28-40, 102), 54.8 / 58.1 % (>= 40, 93).
PP-OCR's empty rate is at most 1.1 % in any bin and 0.0 % at >= 40 px. The test split holds 1,963 horizontal words,
so the `upper_digit` series falls short of 200 in 8-12, 16-20 and 28-40 px (shortfalls in the table and in
`n_shortfall`). Whole test split (`overall`): exact 67.8 [65.7, 69.8] % v5m and 69.8 [67.8, 71.8] % v6t on
`rect_tight`; under the STR protocol 70.7 % and 73.4 %; on `native_tight` 62.1 % and 63.0 %. With the 114 vertical
words, as published IC15 accuracies count every test word (`all_heights_incl_vertical`, 2,077 words): 64.9 / 66.9 %,
STR protocol 67.8 / 70.4 %. Tesseract on `rect`: 44.0 % stock, 49.8 % format.

### PP-OCR against its synthetic bench (`ppocr_vs_synthetic`)

The ppocr.json `design` cells are rendered at 20.0-30.3 px: the cycle-2 cameras' design sizes in average pixels per
degree (`calc.metrics.char_px`), about 17.7-26.8 real centre px on LoFi (bench/PPOCR.md "Design sizes are
optimistic"; bench/README.md trap 2). The comparison below is like for like in rendered px.

| model | synthetic cells (ppocr.json, clean labels) | synthetic exact | real crops, same band | real exact | ratio exact | synthetic any-wrong | real any-wrong | ratio any-wrong |
|---|---|---|---|---|---|---|---|---|
| v5m | `system`, design-size cells 20.0-30.3 px, n 14,472 | 95.1 | rect_tight, n 569 | 75.9 [72.2, 79.3] | 0.80 [0.76, 0.83] | 4.9 | 23.7 | 4.9 [4.1, 5.7] |
| v5m | `system`, stream size 7.4-11.1 px, n 7,236 | 96.4 | rect_tight, n 137 | 48.9 [40.7, 57.2] | 0.51 [0.42, 0.59] | 3.6 | 50.4 | 13.8 [11.2, 16.9] |
| v5m | `rec_crop` (padded), 20-30 px, n 7,236 | 80.2 | rect (padded), n 559 | 42.0 [38.0, 46.2] | 0.52 [0.48, 0.57] | 19.8 | 54.6 | 2.8 [2.5, 3.0] |
| v6t | `system`, design-size cells, n 14,472 | 99.1 | rect_tight, n 569 | 78.2 [74.6, 81.4] | 0.79 [0.76, 0.82] | 0.9 | 21.6 | 25 [20, 31] |
| v6t | `system`, stream size, n 7,236 | 98.6 | rect_tight, n 137 | 54.7 [46.4, 62.8] | 0.56 [0.47, 0.64] | 1.4 | 45.3 | 32 [24, 41] |
| v6t | `rec_crop` (padded), 20-30 px | 83.2 | rect (padded), n 559 | 40.1 [36.1, 44.2] | 0.48 [0.43, 0.53] | 16.8 | 59.4 | 3.5 [3.2, 3.8] |

(`all` series.) At the design-size cells the exact ratio is 0.84 [0.79, 0.88] (v5m) / 0.81 [0.77, 0.85] (v6t) for
`upper_digit` and 0.73 [0.67, 0.79] / 0.75 [0.69, 0.81] for `mixed`; the any-wrong ratio is 4.2 / 22 (`upper_digit`)
and 6.1 / 29 (`mixed`).

### Fits (fine bins of >= 5 words; bin-mean heights 6.6-44 px for Tesseract, 7.6-44 px for PP-OCR, 8.7-44 px for PP-OCR `upper_digit`; `fits`)

| reader, series | logistic3 x50 (px) | w (px) | pmax | 50 % read at (px) | logistic3 GOF p | logistic2 |
|---|---|---|---|---|---|---|
| v5m, upper_digit (n 1,123, 20 bins) | 8.7 [5.8, 10.0] | 2.60 [1.27, 4.73] | 0.775 [0.741, 0.813] | 10.3 [8.3, 11.3] | 0.74 | does not fit (w 35.5 [22.5, 50] px, x50 -12 px; GOF p 0.013) |
| v6t, upper_digit | 9.2 [7.2, 9.9] | 1.03 [0.41, 2.66] | 0.756 [0.732, 0.788] | 9.9 [8.7, 10.5] | 0.33 | does not fit (GOF p 0.002) |
| v5m, all (n 1,780, 21 bins) | 7.6 [5.2, 9.1] | 3.06 [1.74, 4.59] | 0.728 [0.698, 0.759] | 10.0 [8.5, 11.1] | 0.16 | does not fit (GOF p 1e-4) |
| v6t, all | 7.9 [4.4, 9.0] | 1.57 [0.66, 3.67] | 0.721 [0.702, 0.756] | 9.1 [7.2, 9.9] | **5e-4: does not fit** | does not fit (GOF p < 1e-4) |
| Tesseract adapt-format, upper_digit (n 3,462, 22 bins) | 5.4 [-3.2, 8.3] | 3.64 [1.35, 10.16] | 0.549 [0.528, 0.591] | 13.8 [11.3, 16.1] | 0.12 | does not fit (GOF p 0.002) |
| Tesseract adapt-format, all (n 5,780) | 6.1 [3.2, 7.6] | 1.66 [0.95, 2.71] | 0.535 [0.520, 0.549] | 10.6 [8.9, 11.9] | **0.013: does not fit** | does not fit |
| Tesseract adapt-stock, upper_digit | 0.0 [-14.9, 8.6] (unresolved) | 7.5 [0.9, 32.3] | 0.502 [0.461, 0.627] | 41 [23, open] (reached in 57 % of resamples) | **0.040: does not fit** | does not fit (GOF p 0.006) |
| Tesseract adapt-stock, all | 4.6 [-11.1, 6.9] (unresolved) | 1.37 [0.07, 4.93] | 0.477 [0.464, 0.492] | not reached | **0.021: does not fit** | does not fit |
| synthetic Tesseract lot + pn, adapt-stock (ocr_main.json) | 5.36 [5.25, 5.49] | 0.39 [0.32, 0.48] | 0.892 | 5.45 | 0.002 | |
| synthetic Tesseract pn, adapt-stock, logistic3 4-30 px (the simulator's 0.36 is a logistic2 refit at 4-16 px) | 5.28 [5.16, 5.39] | 0.33 [0.25, 0.41] | 0.994 | 5.28 | | |

The ceiling-free logistic2 (the simulator's form) fails on all eight real curves (GOF p <= 0.013). Logistic3 fits the
PP-OCR caps/digits curves, v5m all words and Tesseract adapt-format caps/digits (GOF p 0.12-0.74) but not v6t all
words or Tesseract adapt-format all words or adapt-stock (GOF p 5e-4 to 0.040): their rates fall again above 20-28
px, which no monotone logistic follows (below). The PP-OCR caps/digits centre (8.7 / 9.2 px) lies at the lowest fit
bin (mean 8.7 px, 13 words; the next, 9.5 px, has 17) and its CI reaches 5.8 px, below the data, so the lower half of
the rise is unobserved and w is set by the 9-16 px half.

**Large sizes.** With the vertical words set aside, PP-OCR on capitals and digits does not fall at >= 40 px (v5m 79.0 /
76.9 / 76.2 % at 20-28 / 28-40 / >= 40 px, v6t 79.7 / 73.1 / 75.2 %). On all words it dips at 28-40 px (v5m 75.6 /
69.1 / 69.6 %, v6t 78.7 / 66.3 / 69.9 %), carried by mixed-case words (v5m 69.5 / 54.9 / 54.8 %). Tesseract falls
modestly at >= 40 px on capitals and digits (adapt-stock 49.6 / 50.1 / 44.6 %) and steeply on mixed case (50.1 / 38.4
/ 31.1 %). The synthetic grid stops at 30 px, so the >= 40 px ratios, and 70-77 % of the 28-40 px words, are set
against the 30 px synthetic rate, an extrapolation rather than a measurement.

**Height-estimate scatter widens a fitted rise.** The margin ratio's IQR in the 16-24 px band (1.09-1.34 around 1.20)
is a relative spread of about 15 % (IQR / 1.349 / median); at 9 px that is a scatter of about 1.4 px, which alone
would widen a true logistic of w 0.36 px to about sqrt(0.36^2 + (1.4 x sqrt(3) / pi)^2) = 0.84 px (derived here; an
upper estimate, because part of the ratio's spread is the Otsu measurement's own noise). v5m's 2.60 [1.27, 4.73] and
Tesseract-format's 3.64 [1.35, 10.16] exceed it; v6t's 1.03 [0.41, 2.66] does not.

### Sensitivity

* **Height definition** (`sensitivity`, re-binned decodes; the adapt upscale decision keeps the primary h_cap). A
  tight quad (m = 1) moves words 1.06-1.20x up the axis; the coverage estimator (m 1.13-1.30) moves them down by
  5-8 %. The level of every Tesseract bin barely moves: adapt-stock `upper_digit` exact 45.3 / 42.8 / 46.4 / 50.2 %
  (12-16 / 16-20 / 20-28 / 28-40, tight) and 43.1 / 42.4 / 50.9 / 48.6 % (coverage) against 43.9 / 42.0 / 49.6 /
  50.1 % primary; the exact ratios stay 0.47-0.64 in those bins for both configs and series. PP-OCR's rise moves
  with the definition (v5m `upper_digit` 12-16 px: 59.4 % tight, 66.7 % primary, 71.3 % coverage), and so does its
  50 % point (`sensitivity_fits`, logistic3 x0.5, `upper_digit`): v5m 12.1 [10.1, 13.5] px tight, 10.3 primary, 9.4
  [7.5, 10.4] coverage; v6t 11.6 [10.0, 12.5] / 9.9 / 8.9 [7.3, 9.6]. The PP-OCR centre therefore carries about
  -1 / +1.8 px of systematic uncertainty from the margin; the ceilings stay 0.76-0.78 and the widths 1.2-3.4 px.
* **Crop** (`overall`, test): rectification is worth 16-17 points for Tesseract (rect 44.0 / 49.8 % vs native 27.1 /
  33.5 %, stock / format) and 6-7 points for PP-OCR (rect_tight vs native_tight); the bench's padding costs PP-OCR
  about 31-34 points (above) and Tesseract 1-4 points. The synthetic PP-OCR `rec_crop` cells carry the same padding
  penalty (80-83 % against 95-99 % for `system`).

## Findings

1. **The synthetic curves overstate real head-worn reads by about 1.7-1.9x for Tesseract and 1.2-1.4x for PP-OCR at
   the procedures' sizes.** In the procedures' band (16-40 px) Tesseract reads 47-54 % of real words exactly against
   89-90 % for the matched synthetic renders (ratio 0.53-0.60, all three series); PP-OCR reads 70-81 % of real words at
   the ppocr.json design-size cells (20.0-30.3 render px, above) against 95-99 % in its synthetic `system` cells
   (ratio 0.73-0.84 across series), and about half (ratio 0.47-0.61) at the stream size (7.4-11.1 px).
2. **Any-wrong, the simulator's misread quantity, is 3.6-4.6x the synthetic rate for Tesseract in the 16-40 px band
   (2.9-6.4x per bin from 8 to 40 px) and 4.2-29x for PP-OCR at the design-size cells (13-36x at the stream size;
   all three series).** The designs' family returns a wrong string for 24-36 % of real words at 16-40 px: v5m 23.5 %
   [20.5, 26.8] for capitals and digits (164 / 697), 27.8 % for all words (301 / 1,083) and 35.5 % [30.9, 40.4] for
   mixed case (137 / 386); v6t 24.8 / 27.9 / 33.4 %. It almost never returns nothing (empty <= 0.5 %). Without a
   whitelist Tesseract's wrong strings are 48.6-48.8 %.
3. **Most of the gap is a ceiling, not a shift of the rise.** Tesseract shows no rise between 8 and 40 px: every bin
   sits at 42-50 % (adapt-stock, all and `upper_digit`), and adapt-stock reaches 50 % only at its ceiling (41 px, in
   57 % of resamples) or never. PP-OCR rises from about 54-61 % at 8-12 px to 76-80 % at 20-28 px (all and capitals
   / digits), with a fitted centre of 8.7-9.2 px, width 1.0-2.6 px and ceiling 0.76-0.78 for capitals and digits
   (centre -1 / +1.8 px with the height definition). The simulator's ceiling-free logistic cannot represent any of the
   real curves (logistic2 GOF p <= 0.013 on all eight). Logistic3 fits the PP-OCR capitals/digits curves, v5m all
   words and Tesseract adapt-format capitals/digits (GOF p 0.12-0.74), but not v6t all words, Tesseract adapt-format
   all words or adapt-stock (GOF p 5e-4 to 0.040), because their reads fall again at the larger sizes.
4. **Large sizes.** After the vertical words are set aside, PP-OCR on capitals and digits holds its ceiling to >= 40
   px; its all-words dip at 28-40 px comes from mixed-case words (v5m 69.5 -> 54.9 -> 54.8 % at 20-28 / 28-40 / >= 40
   px), and Tesseract falls modestly on capitals and digits (49.6 / 50.1 / 44.6 %) and steeply on mixed case (50.1 /
   38.4 / 31.1 %), which the synthetic grid (4-30 px) cannot show. For Tesseract a documented limit may apply: "Using
   LSTM there seems also to be a maximum x-height somewhere around 30 px. Above that, Tesseract doesn't produce
   accurate results" (https://raw.githubusercontent.com/tesseract-ocr/tessdoc/main/tess3/FAQ-Old.md, line 328); a
   DejaVu Sans x-height is about 0.75 of the cap height, so mixed-case words reach it from about 40 px cap height. The
   steeper mixed-case fall is consistent with that but untested here. For PP-OCR's mixed-case dip one untested
   explanation: large incidental text is more often close, oblique or partly cut.

## What it could inform (cycle 5; this item edits neither file)

`assistant/sim/model.yaml` belongs to another item this cycle, and `requirements/requirements.yaml` is not owned here.
Proposed src texts, for the analyst to adopt, adjust or reject:

* **`misread_base`** (ASSUMED 0.017). Real-frame any-wrong in the procedures' band, PP-OCR on `rect_tight`, test split
  (`headline` (decoder ppocr, prep rect_tight, split test, series ...).procedure_band.any_wrong):

  | series (label class) | PP-OCRv5 mobile | PP-OCRv6 tiny |
  |---|---|---|
  | `upper_digit` (part numbers, short codes) | 164 / 697 = 0.235 [0.205, 0.268] | 173 / 697 = 0.248 [0.218, 0.282] |
  | `mixed` (12 of the 17 object labels are mixed-case names, model.yaml misread_base src) | 137 / 386 = 0.355 [0.309, 0.404] | 129 / 386 = 0.334 [0.289, 0.383] |
  | `all` | 301 / 1,083 = 0.278 [0.252, 0.305] | 302 / 1,083 = 0.279 [0.253, 0.306] |

  These are an upper end, not a value for the simulator's quantity: text read in passing (motion blur, perspective,
  stylised fonts) in one frame without a vote, and part of any-wrong is label noise (Caveats). The lower end comes
  from other readers and renders: synthetic Tesseract part numbers 5 / 300 = 0.017 (bench/results/ocr_main.json, sans
  pn, h 20-30 px), and the designs' own family on clean rendered labels, v5m at the LoFi size 0.0369 [0.0335, 0.0406]
  and v6t at the HiFi rev-2 size 0.0008 [0.0004, 0.0016] (bench/PPOCR.md misread_base row). The bracket is
  [0.017, 0.36] for the mixed-case labels that dominate the procedures and [0.017, 0.24] for caps/digit labels.

  If the value stays 0.017, its src must stay ASSUMED: a value picked inside or at an end of a bracket counts as
  ASSUMED (model.yaml header; CYCLE.md P15). Proposed text for that case:
  > ASSUMED: 0.017 is the synthetic lower end of a bracket (Tesseract 5.3.4 on rendered digit part numbers,
  > bench/results/ocr_main.json sans / pn, h 20-30 px, 5 / 300; the designs' own family on clean rendered labels:
  > PP-OCRv5 mobile at the LoFi size 0.0369 [0.0335, 0.0406], PP-OCRv6 tiny at the HiFi rev-2 size 0.0008 [0.0004,
  > 0.0016], bench/results/ppocr/ppocr.json labels.pooled and bench/results/ppocr/supplement.json hifi_rev2). Its
  > real-frame upper end: bench/results/realtext/realtext.json headline (decoder ppocr, config ppocrv5_mobile, prep
  > rect_tight, split test).procedure_band.any_wrong: series mixed 137 / 386 = 0.355 [0.309, 0.404] (Wilson 95 %), all
  > 301 / 1083 = 0.278 [0.252, 0.305], upper_digit 164 / 697 = 0.235 [0.205, 0.268] wrong strings per word on ICDAR
  > 2015 Challenge 4 word crops (Google Glass, incidental city scene text, horizontal words, estimated cap height
  > 16-40 real px), PP-OCRv5 mobile recognition (onnxocr 4.0.0 RapidAI ONNX conversion, rec sha256 5825fc7e,
  > onnxruntime FP32) on the annotated word quad, one frame, no vote; PP-OCRv6 tiny 129 / 386 = 0.334, 302 / 1083 =
  > 0.279, 173 / 697 = 0.248; Tesseract 5.3.4 adapt-stock (test + train) upper_digit 1024 / 2105 = 0.486 [0.465,
  > 0.508]. Replace with the design camera and OCR on printed procedure labels (bench/README.md gaps).

  A `derived:` src fits only a v equal to the realtext.json rate it cites; none of these rates is the simulator's
  quantity (a label held in view by the design camera), so none is proposed. Structurally the constant stays inert
  while perception.py draws a misread only after a failed k-of-n vote (model.yaml misread_base note).
* **`ocr_logistic_width_px`** (derived 0.36 from synthetic Tesseract part numbers). The real frames cannot be fitted
  in the simulator's ceiling-free form, so they give no direct replacement; they bound the width and expose the
  missing ceiling. Proposed addition to the src:
  > ... Real head-worn frames (bench/results/realtext/realtext.json fits, ICDAR 2015 Google Glass word crops,
  > horizontal capitals and digits, fit bins at mean estimated cap height 8.7-44 real px): in logistic3 form the
  > designs' PP-OCRv5 mobile rises with w 2.60 [1.27, 4.73] px (PP-OCRv6 tiny 1.03 [0.41, 2.66]) about a centre of
  > 8.7 [5.8, 10.0] px (9.2 [7.2, 9.9]) under a ceiling of 0.775 [0.741, 0.813] (0.756 [0.732, 0.788]); the centre
  > lies at the lowest fit bin (8.7 px, 13 words), so w is set by the 9-16 px half of the rise, and the height
  > definition moves w to 1.2-3.4 px (realtext.json sensitivity_fits). Height-estimate scatter alone would widen 0.36
  > to about 0.84 px (realtext.json meta.height.margin_calibration, 16-24 px band IQR 1.09-1.34 at median 1.20: 15 %
  > relative, 1.4 px at 9 px, sqrt(0.36^2 + (1.4 x sqrt(3) / pi)^2)); the real widths are 2.9-7.2x the synthetic
  > 0.36 (1.2-3.1x the scatter-widened 0.84). The ceiling-free form fits no real curve (GOF p <= 0.013), and the
  > ceiling form also fails on the all-words curves of PP-OCRv6 tiny and Tesseract (GOF p 5e-4 to 0.040). Engineer
  > followup B-29: a read-rate ceiling.

  A candidate correction if the form stays ceiling-free: none is defensible from these data; with a ceiling term,
  w 2.6 px and pmax 0.78 (v5m capitals and digits; v6t 1.0 / 0.76) are the derived pair.
* **`ocr_min_px`** (requirements, ASSUMED 12 simulator px, the logistic's 50 % point). Real frames put the absolute
  50 % exact-read point of PP-OCR at 10.3 [8.3, 11.3] (v5m) and 9.9 [8.7, 10.5] (v6t) real px for capitals and
  digits, with about -1 / +1.8 px of systematic uncertainty from the height definition (Sensitivity), under a read
  ceiling of 0.78 / 0.76. That is 11.6 / 11.1 simulator px at 66 deg (x tan(33 deg) / (33 deg in rad) = 1.13) and
  11.8 / 11.2 at 69 deg (x 1.14, HiFi rev 2), near the ASSUMED 12, but see the ceiling: with the simulator's
  ceiling-free form a centre near 12 and w 0.36 give >= 0.998 per frame at the procedure sizes (requirements.yaml
  ocr_min_px note), where real PP-OCR reads 0.72-0.79 (v5m `upper_digit` 16-20 / 20-28 px: 71.9 / 79.0 %), so
  agreement of the centre does not validate the text channel. Tesseract adapt-format (oracle whitelist) reaches 50 %
  at 13.8 [11.3, 16.1] real px; adapt-stock only at its ceiling. Proposed comment:
  > ASSUMED (kept at 12; real-frame bracket): bench/results/realtext/realtext.json fits, ppocr rect_tight upper_digit
  > logistic3 x0.5: 10.3 [8.3, 11.3] real px (PP-OCRv5 mobile), 9.9 [8.7, 10.5] (PP-OCRv6 tiny), -1 / +1.8 px with the
  > height definition (sensitivity_fits), under a read ceiling of 0.78 / 0.76 (logistic3 pmax), on ICDAR 2015 Google
  > Glass word crops (incidental city scene text, not the designs' camera or labels) = 11.6 / 11.1 simulator px at
  > 66 deg (x tan(33 deg) / (33 deg in rad) = 1.13) and 11.8 / 11.2 at 69 deg (x 1.14). With the simulator's
  > ceiling-free curve this centre still gives >= 0.998 per frame at the procedure sizes, where these frames read
  > 0.72-0.79, so the centre alone does not validate the curve.

## Caveats

* **City scene text, not tube labels or part tags.** Shop signs, posters and street text, read in passing; fonts, layouts and contrast differ from printed procedure labels, and nothing here was framed on purpose.
* **Google Glass optics and capture, not the designs' cameras.** Glass frames are low resolution, often motion-blurred
  and defocused; neither design's sensor, lens, ISP, stream or exposure is represented.
* **Recognition on annotated quads.** PP-OCR ran without its detector: a real pipeline adds detection misses and box
  errors (bench/PPOCR.md), so the end-to-end rates would be lower. Tesseract's headline got rectified, padded crops.
* **Height is estimated, not rendered.** h_cap depends on the margin calibration (systematic: the two ink estimators
  differ by 5-9 %) and the DejaVu Sans case ratio; mixed-case words carry more of this error than caps/digits.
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
python3 -m bench.realtext                  # full run (about 12-20 min on 4 shared CPUs) -> bench/results/realtext/realtext.json
python3 -m bench.realtext --analyse-only   # re-analyse the cached decodes (about 2-4 min)
python3 -m bench.realtext --quick          # smoke run, 40 words per split, output to a temp dir
python3 -m pytest -q bench/tests/test_realtext.py
```

The analyse-only rerun reproduces the full run's tables exactly (checked by the cycle-4 fixer, 2026-12-05: every
section but meta identical). A PP-OCR model that is not available stops a decoding run (`--no-ppocr` skips
PP-OCR). Tests run offline on an ICDAR-format fixture rendered in the test; the decoder tests skip without Tesseract and the parquet test without
pyarrow (not installed here, so `load_parquet` is untested on this machine).

## Open questions

* Host `us.aws.cdn.hf.co` (Hugging Face Xet storage) would let the parquet mirrors be read and cross-checked; host
  `rrc.cvc.uab.es` (registration) would verify the licence, the frame size and the Task 4.3 crop rule.
* A real-camera printed-chart run (bench/README.md gaps) on each design's camera would replace this proxy for all
  three constants.
