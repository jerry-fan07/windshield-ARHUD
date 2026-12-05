# PP-OCR bench: the designs' OCR family on the procedures' labels, lookalikes and values

Cycle 3, side-lane item `ppocr-procedure-strings-bench` (backlog B-64 part; feeds B-29;
`cycles/c003/side_items.json`). The silent-confirm bench (`bench/LOOKALIKE.md`) measured the four label matchers and
the two value parsers with **Tesseract 5.3.4**. Both designs read text with **PaddleOCR**, not Tesseract:

* LoFi runs PP-OCRv5 mobile det + rec under ncnn on the Pi 5 (`designs/lofi/params.yaml` latency.ocr_detect, from
  the Qengineering PaddleOCR-Lite-Document README).
* HiFi's OCR time cites PP-OCRv6 tiny (`designs/hifi/params.yaml` latency.ocr,
  `data/procedural-error-detection-ai.yaml#pp-ocrv6.s_per_image_a100_tiny`, an A100 figure). The HiFi design names
  no other OCR model and no OCR runtime or precision on its Orin NX (`designs/hifi/design.md` says "PP-OCR").

This note reruns the same cells, with the same seeds, through three PP-OCR model families, and applies the same four
matchers and two parsers to the reads.

## Results (full run, `BASE_SEED` 20261207, 2026-12-05)

* 459 cells, 92,259 renders, 314,163 PP-OCR reads (three models, `system` on every render, `rec_crop` on the clean
  LoFi label renders). Every cell has n = 201 renders, and every one of the 216 label cells (18 pairs x 3 sizes x 2
  fonts x 2 conditions) and 45 value cells (15 cases x 3 sizes) is complete for all three models, so none was dropped
  (`labels.coverage`, `values.coverage`, `labels.dropped_incomplete` = []). The degrade setting was run on every
  label cell; values ran clean and in each display's primary style only (Cells and seeds; the item spec's order of
  cuts drops the degrade setting before n).
* Every label cell carries the model version, its seeds (`render_i` 0-200, `sample_rng`), and per matcher the
  silent-confirm and false-alarm counts with Wilson 95 % intervals, plus any-wrong and no-read for both strings.
* Data: `bench/results/ppocr/ppocr.json` (analysis), `bench/results/ppocr/raw.csv.gz` (every read).
* **Fixer-pass supplement** (2026-12-05, `python3 -m bench.ppocr --supplement`; `bench/results/ppocr/supplement.json`,
  `supplement_raw.csv.gz`; tables S1 and S2; 75,174 renders, 170,850 reads, n = 201 per cell, the same seeds):
  (1) `det_post`: v5m and v6t under the DB post-process settings of the LoFi's two cited ncnn ports and of v6 tiny's
  own config, on every label string at the LoFi size and the short codes also at the HiFi size, both fonts, clean.
  These are the main run's images: the `paddlex_1.5` setting reproduces the main run's reads exactly (0 of 27,336
  differ). (2) `hifi_rev2`: v6t at the sizes the HiFi rev-2 camera gives, labels clean and defocused, values clean.
* "v4m", "v5m" and "v6t" below are PP-OCRv4 mobile (a proxy), PP-OCRv5 mobile (the LoFi family) and PP-OCRv6 tiny
  (the model HiFi's params cite), all through the `system` pipeline unless the row says `rec_crop`. All rates are per
  frame, % [Wilson 95 % CI].
* Every "HiFi" size in the main tables is the **cycle-2 HiFi camera's** (Arducam IMX519, 4656 px over 66 deg: 20.21 px
  for a 2 mm label at 400 mm), not HiFi rev 2's (OAK-FFC IMX378, 4056 px over 69 deg: 16.84 px); the sizes were
  pinned so that every cell pairs with a Tesseract cell (Cells and seeds). v6t at the rev-2 sizes is in table S2.
* Tesseract read every label with a whitelist of exactly the labels' characters and its dictionaries off
  (`adapt-format`, Matching); PP-OCR read with its full dictionary, as the designs would. A gap between the two
  readers is therefore reader plus configuration.

### Does `exact` still reject S1 / S2 in about 55.9 % of design frames?

**No, not when the recogniser gets the text detector's own box. Yes, or worse, when it gets the loose crop
Tesseract read.** Expected labels `S1` (WL-2:t2) and `S2` (WL-2:t3), LoFi + HiFi design sizes, both fonts, clean;
the same 1,608 images for Tesseract and every `system` row, the 804 LoFi-size ones for `rec_crop`
(`labels.short_code_reject_design`):

| reader | `exact` rejects S1 / S2 | S1 | S2 | `norm` rejects |
|---|---|---|---|---|
| Tesseract 5.3.4 (cycle 2) | **55.9 [53.5, 58.3]** (899 / 1,608) | 79.4 | 32.5 | 41.0 |
| v4m `system` | 0.0 [0.0, 0.24] (0 / 1,608) | 0.0 | 0.0 | 0.0 |
| v5m `system` | 0.0 [0.0, 0.24] (0 / 1,608) | 0.0 | 0.0 | 0.0 |
| v6t `system` | 0.12 [0.03, 0.45] (2 / 1,608) | 0.1 | 0.1 | 0.1 |
| v4m `rec_crop` (Tesseract's crop, LoFi size, n 804) | 8.1 [6.4, 10.2] | 0.0 | 16.2 | 0.0 |
| v5m `rec_crop` | 47.1 [43.7, 50.6] | 90.8 (`s1`) | 3.5 | 1.7 |
| v6t `rec_crop` | 97.6 [96.3, 98.5] | 100.0 (`51`) | 95.3 (`52`) | 80.7 |

The `system` result holds at the stream size (v4m 0 / 804, v5m 0 / 804, v6t 4 / 804 = 0.5 % against Tesseract
407 / 804 = 50.6 %) and under defocus sigma 1 px (PP-OCR 0-2 of 804 per size against Tesseract 65.0 % at the LoFi
size, `P3`).

**It depends on the DB post-process setting for v6t, not for v5m** (table S1, `supplement.json` det_post). v5m (the
LoFi family) rejects 0 of 1,608 under all four settings tested, including both of the LoFi's cited ncnn ports
(Qengineering: box_thresh 0.5, unclip 1.6; avafly: box_thresh 0.5, unclip 2.0, its orientation classifier not run).
v6t rejects 0-0.25 % at unclip 1.4-1.6 (its own `inference.yml` setting: 0 / 1,608), but at unclip 2.0 `exact` and
`norm` reject `S2` in 30.2 % [27.2, 33.5] of design frames (243 / 804, read `52`; S1 + S2 pooled 15.2 %
[13.5, 17.0]). At the HiFi rev-2 camera's size v6t (paddlex setting) rejects 0.37 % [0.13, 1.09] (3 / 804, `S1`
read `51`; table S2). The HiFi design declares no DB setting.

### Headline by matcher

Pooled over the procedures' pairs (the AN3 variant excluded), both fonts, clean, `system` (`labels.pooled`, keys
`d=1 | <size> | clean` and `<class> | <size> | clean`). Silent confirm: the lookalike shown, read accepted as the
expected label. False alarm: the expected label shown, read rejected, by the expected label's class.

| reader | matcher | silent confirm, d = 1, design | silent confirm, d = 1, stream | false alarm, short code, design | false alarm, other, design | false alarm, other, stream |
|---|---|---|---|---|---|---|
| Tesseract | `exact` | 0.0 [0.0, 0.07] | 0.0 [0.0, 0.14] | 55.9 [53.5, 58.3] | 0.65 [0.52, 0.81] | 7.0 [6.4, 7.7] |
| Tesseract | `norm` | 0.0 | 0.0 | 41.0 [38.7, 43.5] | 0.65 [0.52, 0.81] | 6.7 [6.1, 7.4] |
| Tesseract | `lev1` | **94.9 [94.3, 95.4]** | **93.5 [92.6, 94.4]** | 0.25 [0.10, 0.64] | 0.01 [0.00, 0.05] | 0.38 [0.25, 0.57] |
| Tesseract | `aware` | 0.0 [0.0, 0.07] | 0.11 [0.04, 0.31] | 14.0 [12.4, 15.8] | 0.26 [0.18, 0.36] | 2.3 [1.9, 2.7] |
| v4m | `exact` | 0.0 [0.0, 0.07] | 0.0 [0.0, 0.14] | 0.0 [0.0, 0.24] | 15.1 [14.5, 15.8] | 6.0 [5.5, 6.7] |
| v4m | `norm` | 0.0 | 0.0 | 0.0 | 2.8 [2.6, 3.2] | 0.41 [0.28, 0.61] |
| v4m | `lev1` | **100.0 [99.93, 100]** | **99.9 [99.6, 99.9]** | 0.0 | 0.0 [0.0, 0.03] | 0.03 [0.01, 0.12] |
| v4m | `aware` | 0.0 | 0.0 | 0.0 | 0.0 [0.0, 0.03] | 0.03 [0.01, 0.12] |
| v5m | `exact` | 0.0 [0.0, 0.07] | 0.0 [0.0, 0.14] | 0.0 [0.0, 0.24] | 5.9 [5.4, 6.3] | 4.4 [3.9, 4.9] |
| v5m | `norm` | 0.0 | 0.0 | 0.0 | 0.02 [0.01, 0.06] | 2.2 [1.8, 2.6] |
| v5m | `lev1` | **100.0 [99.93, 100]** | **99.96 [99.80, 99.99]** | 0.0 | 0.0 [0.0, 0.03] | 0.02 [0.00, 0.09] |
| v5m | `aware` | 0.0 | 0.0 | 0.0 | 0.0 [0.0, 0.03] | 0.02 [0.00, 0.09] |
| v6t | `exact` | 0.0 [0.0, 0.07] | 0.0 [0.0, 0.14] | 0.12 [0.03, 0.45] | 1.0 [0.9, 1.2] | 1.6 [1.4, 2.0] |
| v6t | `norm` | 0.0 | 0.0 | 0.12 [0.03, 0.45] | 0.39 [0.29, 0.52] | 0.88 [0.67, 1.15] |
| v6t | `lev1` | **99.86 [99.72, 99.93]** | **97.3 [96.6, 97.8]** | 0.0 | 0.0 [0.0, 0.03] | 0.07 [0.03, 0.17] |
| v6t | `aware` | 0.0 [0.0, 0.07] | 0.0 [0.0, 0.14] | 0.0 [0.0, 0.24] | 0.27 [0.19, 0.38] | 0.60 [0.43, 0.83] |

n per reader: silent confirm d = 1 5,628 (design) and 2,814 (stream) frames; false alarm 1,608 (short code, design),
12,060 (other, design) and 6,030 (other, stream). Silent confirm at d >= 2 is 0 for every reader and matcher
(0 / 1,206 at d = 2, 0 / 10,854 at d >= 3, all sizes).

### Recommendation for the live attributor

**Switch from `exact` to `norm`, and recognise the text detector's own boxes (DB unclip <= 1.6 for v6t).** This is
a proposal for the owners of `assistant/live/` and of both designs (B-29 (a), B-57 (5), B-44); nothing is changed
here. Today `assistant/live/match.py` `DEFAULT_MATCHER` is `exact`, and both designs declare
`ai.policy.label_matcher: exact` (`designs/lofi/params.yaml`, `designs/hifi/params.yaml`), chosen on the Tesseract
bench for its 0 silent confirms at the price of Tesseract's 51-56 % per-frame false alarm on the two-character
codes. With PP-OCR on detector boxes that false alarm is 0-0.12 % (P1), and `norm` keeps `exact`'s 0 silent
confirms: 0 of 5,628 one-edit lookalike frames at the design sizes per model, and 0 of 41,004 lookalike frames over
every pair, size, font and condition for v5m and v6t (v4m: 1, stream size, defocus; `labels.pooled`), and 0 of
27,336 for v6t at the HiFi rev-2 sizes (S2). At the design sizes `norm` false-alarms on 0.02 % (v5m) and 0.39 %
(v6t) of the longer labels, where `exact` pays 5.9 % and 1.0 %, mostly for I / l / 1, O / 0 and case (finding 3);
at the HiFi rev-2 size v6t's are 0 / 6,030 (`norm`) and 0.12 % (`exact`; S2). In the attributor a rejected read is dropped, not
alerted (`assistant/live/match.py` docstring), so `exact`'s price is fewer confirmations and more verify-gate ASKs.
`lev1` confirms 99.9-100 % of the one-edit lookalikes and is out. `aware` false-alarms slightly less (0.0 % v5m,
0.27 % v6t) but guards only the step's listed lookalike: a wrong label one edit from the expected one that the
procedure does not list (`GAPDH-R 1uM` for `GAPDH-R 10uM`, whose listed lookalike is `GAPDH-F 10uM`) is accepted
whenever `lev1` would accept it, unless it is also within one edit of the listed lookalike, so `norm` is preferred.
The figures hold only for the crop rule of finding 2 and the DB settings of S1.

### Findings

1. **With the text detector's box, the short-code false alarm was Tesseract's, not the task's.** With detection crops
   all three PP-OCR models read `S1` and `S2` correctly in at least 198 of 201 frames in every (size, font,
   condition) cell (any-wrong on the
   short codes: v4m 0 / 2,412, v5m 0 / 2,412, v6t 2 / 2,412 at the design sizes; `P2`). The cycle-2 mechanism
   (Tesseract reading `S1` as `Sil`, `Sl` or `Sul` and `S2` as `SZ` or `Sz`; `bench/results/lookalike.json` top
   reads) is absent. Cycle 2's 55.9 % should not be carried into the simulator as a property of the designs' OCR
   for a design that recognises the DB detector's box of an isolated printed label. With a padded crop v5m and v6t
   reproduce or exceed it (finding 2), and hand-labelled tubes were not benched.
2. **The crop decides it.** Given the render with Tesseract's white margin of max(h, 6) px instead of the detector's
   box, v5m reads `S1` as `s1` (90.8 %); v6t rejects `S1` in 100 % (read `51` 88.6 %, `s1` 11.2 %) and `S2` in
   95.3 % (`52` 72.4 %, `s2` 22.6 %; `P6`), and even `norm` rejects 80.7 % of v6t's short-code frames; v4m reads
   `S2` as `s2` (16.2 %). The longer labels move too, mostly for the worse (any-wrong,
   other labels, LoFi size, clean, `system` against `rec_crop`: v5m 3.7 % against 12.6 %, v6t 0.39 % against
   10.0 %, v4m 9.4 % against 5.6 %; `P2` and `labels.pooled[...].any_wrong["other | lofi | clean"]`; e.g. v6t
   `P/N 5011625-1 whel assy` in 201 of 201 frames). So the designs' label read is only as
   good as their crop rule: LoFi's "OCR crop localisation rule" (B-57 point 5) should name the text detector's
   boxes as the recogniser's input, not a padded object or ROI box, and state the DB unclip ratio. v5m held at
   every setting tested (unclip 1.4-2.0, both LoFi ports' settings); v6t held up to unclip 1.6 and rejected `S2` in
   30.2 % of design frames at 2.0 (read `52`; S1).
3. **On the longer labels PP-OCR misreads more than Tesseract, and most of it is folding.** Any-wrong per
   frame, other labels (27 strings), design sizes, clean (`P2`): Tesseract 0.40 % [0.33, 0.50], v4m 9.4 %
   [9.0, 9.8], v5m 4.5 % [4.2, 4.8], v6t 0.58 % [0.48, 0.69] (n 21,708 each). Tesseract read these labels with a
   whitelist of exactly the label strings' characters (`bench/lookalike.py` LABEL_WHITELIST, `adapt-format`,
   dictionaries off); PP-OCR read with its full dictionary, as the designs do (no design declares a whitelist), so
   part of the gap is the whitelist: v6t's `2×` (U+00D7) below, for one, cannot occur under it. The font matters more than the model
   for v5m: 0.14 % [0.08, 0.23] in DejaVu Sans against 8.9 % [8.4, 9.4] in Sans Mono, where it reads `1` as `l`
   (`CH48110-l filter`, `Aeroshell Wl00 Plus`); v6t is 0.81 % (Sans) and 0.34 % (Mono); v4m 5.6 % and 13.1 %. The
   errors are mostly I / l / 1, O / 0 and case (`GAPDH-F 1OuM`, `AeroshellW1ooPlus`), which `norm` folds: the
   `exact` false alarm at the design sizes falls under `norm` from 5.9 % to 0.02 % (v5m), 1.0 % to 0.39 % (v6t) and
   15.1 % to 2.8 % (v4m). The rest: v4m reads ` / ` as `7` (`NAS1149F0363P7AN3-5A`,
   AM-2, 33 % of frames) and `c` as `o` (`monobasio`); v6t reads `2x` as `2×` (U+00D7, not folded by NFKC or `norm`;
   WL-1:mm_mix 4.2 %, where Tesseract's `2x gPCR` gave 3.7 %; `P5`, `P6`).
4. **A better reader makes `lev1` worse.** `lev1` confirms the one-edit lookalikes in 99.9-100 % of design frames for
   every PP-OCR model (Tesseract 94.9 %), because a correct read of the lookalike is one edit from the expected
   label. The silent confirm of a tolerant matcher is a property of the procedure's strings, not of the reader.
   `exact`, `norm` and `aware` accept 0 of 5,628 one-edit lookalike frames per model.
5. **Values: no silent confirm under `strict`; `fit` still accepts the digit collisions 100 %.** Pooled over the 15
   cases in their primary styles (`P7`): `strict` silent confirm 0.0 % [0.0, 0.1] for every model at both sizes;
   `fit` accepts the three counter collisions (`0422` / `042.2`, `084.5` / `08.45`, `100.0` / `10.00`) in 100 % of
   frames for every model, as for Tesseract: the collision is in the digits. v5m reads the bench's seven-segment `7`
   as `1` (`7.40` read `1.40`, `10.70` read `10.10`): on the seven LCD cases it reads the expected value exactly in
   62.2 % of design frames, a wrong value in 28.7 % [27.1, 30.4] and no number in 9.1 %, so `strict` false-alarms
   on 13.4 % [12.6, 14.3] of all value frames. v6t read every value, expected and wrong, at every size
   (6,030 / 6,030 at the design sizes). v4m read 6,029 / 6,030 expected and 6,021 / 6,030 wrong displays exactly at
   the design sizes (`values.pooled["ppocrv4_mobile | system"]["design | all"]`): on mass_g 10.7 vs 1.07 (an LCD) it
   read `18.70` for `10.70` in 1 of 402 design frames (`strict` false alarm 1 / 6,030) and `1.87` for `1.07` in 9 of
   402, and on LCDs at the stream size it read 3.8 % wrong (`18.70` for `10.70`). The 15 cases contain no pair that
   differs by a 7 / 1 swap; such a pair on an LCD would be silently confirmed by v5m (not benched). The bench draws
   the seven-segment 7 with three segments (a, b, c; `bench/render.py` _SEG7_DIGITS); a four-segment 7 (a, b, c, f)
   was not rendered, so the 7 / 1 rate applies to three-segment displays.
6. **Defocus (sigma 1 px) costs little at the design sizes and a lot at the stream size.** Other labels, `exact`
   false alarm, LoFi size: v4m 12.9 %, v5m 3.2 %, v6t 1.1 %, Tesseract 0.1 %; stream size: v4m 19.5 %, v5m 11.0 %,
   v6t 3.7 %, Tesseract 50.4 % (`P3`). Short codes stay at 0-0.25 % for PP-OCR under defocus at every size.
7. **v4 is not a good proxy for v5 / v6 here.** v4m agrees with v5m and v6t on the short codes and on every silent
   confirm, but misreads the longer labels 2-16x as often (9.4 % against 4.5 % and 0.58 %), in line with the
   vendor's printed-English recognition accuracy (v4 mobile 0.6598 against v5 mobile 0.8753; Method). Use the v5m
   rows at the LoFi size for LoFi. The v6t "HiFi" rows are at the superseded cycle-2 HiFi camera size; for HiFi rev 2
   use table S2 (v6t at the rev-2 sizes).
8. **No empty reads, no NFKC effect.** PP-OCR `system` returned a non-empty string for every label render, clean
   and defocused, at every size (0 empty of 224,316 distinct `system` label reads, 74,772 renders x 3 models, and of
   37,386 `rec_crop` reads; Tesseract: 3.5 % empty on defocused stream renders), and NFKC changed no read in the analysed cells (`labels.nfkc_changed_reads` = 0).
9. **CPU time.** One x86 core, onnxruntime FP32, `time.process_time` on a 147-render sample per model after the run
   (`meta.cpu_timing`): `system` per render v4m 45.8 ms, v5m 46.9 ms, v6t 7.8 ms; recognition per crop 36.8,
   31.7 and 4.2 ms; detection per render 9.1, 15.2 and 3.6 ms (`P0`). These are not Pi 5 ncnn or Orin NX times
   and are not design latencies.
10. **v6t at the HiFi rev-2 sizes (S2).** At the rev-2 design size (16.84-25.26 px; 4056 px over 69 deg) v6t misread
   the longer labels in 0.08 % [0.04, 0.16] of frames (9 / 10,854; 0.77 % at the cycle-2 size), `exact` false-alarmed
   on 0.12 % [0.06, 0.24] of them and `norm` on 0 / 6,030, the short codes were rejected in 0.37 % [0.13, 1.09]
   (`S1` read `51`, 3 / 804), and every value was read exactly (3,015 / 3,015 expected and wrong). At the rev-2 HiFi
   stream size (6.98-10.48 px) defocus costs more than at the cycle-2 stream size: other labels any-wrong 12.6 %
   [12.0, 13.2] against 4.5 %, `norm` false alarm 11.3 % against 3.2 %. Silent confirm under `exact`, `norm` and
   `aware` stays 0 (0 / 27,336 lookalike frames).

## What the results would re-derive for B-29

`assistant/sim/model.yaml` and the simulator are not edited here. Every value below would be cited as `derived:
bench/results/ppocr/ppocr.json, <key>` or `derived: bench/results/ppocr/supplement.json, <key>` (synthetic render
bench output, never MEASURED; CYCLE.md). Each design's value is its own model at its own camera's size: v5m at the
LoFi size for LoFi, v6t at the HiFi rev-2 size (S2) for HiFi.

| constant | now | what this run gives | status |
|---|---|---|---|
| `misread_base` (model.yaml, 0.017, ASSUMED; its src asks for "the design's own OCR (PP-OCR) on rendered and printed crops ... n >= 10,000 frames") | one number for both tiers | any wrong string per frame, the 27 longer label strings, clean, both fonts, each design's model at its own design size (`any_wrong["other \| <size> \| clean"]`, n 10,854 per size): **LoFi: v5m at the LoFi size 0.0369 [0.0335, 0.0406]** (400 / 10,854; `ppocr.json` labels.pooled["ppocrv5_mobile \| system"]; DejaVu Sans 0 / 5,427, Sans Mono 0.0737 [0.0671, 0.0810]); **HiFi rev 2: v6t at the rev-2 size 0.0008 [0.0004, 0.0016]** (9 / 10,854; `supplement.json` hifi_rev2["ppocrv6_tiny \| system \| hifi_rev2"].label_pooled); v6t at the superseded cycle-2 HiFi size 0.0077 [0.0062, 0.0095] (83 / 10,854). The pooled "design" values (v5m 0.045, v6t 0.0058) mix the LoFi and the cycle-2 HiFi camera and are not per-design values. Short codes: v5m 0 / 1,206 at the LoFi size, v6t 3 / 1,206 at the rev-2 size. Values: v5m seven-segment 0.287 wrong + 0.104 no number at the LoFi size (`values.cases[].cells`), DejaVu digits 0; v6t 0 at every size (rev 2: 3,015 / 3,015 expected and wrong read exactly) | re-derivable for the rendered half of the requested measurement (no printed crops). The DB setting moves v5m's LoFi value from 0.026 (Qengineering, unclip 1.6) to 0.042 (unclip 1.4) (S1), so B-29 should take the value at the setting the design declares (none does today). HiFi names no OCR model: v6t is the model its latency leaf cites. Still structurally inert: `perception.py` draws a misread only after a failed vote (model.yaml note; B-29 (b)) |
| `lookalike_ocr.p_false_confirm` (proposed in `bench/LOOKALIKE.md` "What this implies for the simulator" point 1; not yet in model.yaml) | Tesseract values | each design's model at its own size, `lev1`, d = 1: LoFi v5m 1.000 [0.9986, 1] (2,814 / 2,814; LoFi stream 0.9996); HiFi rev 2 v6t 1.000 [0.9986, 1] (2,814 / 2,814; rev-2 HiFi stream 0.979 [0.973, 0.984]); `exact`, `norm`, `aware` 0 / 2,814 per size (upper 95 % CI 0.0014); d >= 2: 0. Superseded cycle-2 HiFi size: v6t 0.9989 [0.9969, 0.9996] | re-derived (`ppocr.json` labels.pooled[...].silent_confirm["d=1 \| lofi \| clean"]; `supplement.json` hifi_rev2 label_pooled.silent_confirm["d=1 \| hifi \| clean"]) |
| `lookalike_ocr.p_false_alarm` (same proposal) | Tesseract: `exact` short code 0.559 design | **LoFi, v5m at the LoFi size:** `exact` other 0.0493 [0.0441, 0.0550] (297 / 6,030), `norm` 0.0003 [0.0001, 0.0012] (2 / 6,030), `aware` and `lev1` 0 (upper 0.0006); short codes 0 / 804 for every matcher; LoFi stream: `exact` other 0.0438, `norm` 0.0216, `aware` and `lev1` 0.0002, short 0. **HiFi rev 2, v6t at the rev-2 size:** `exact` other 0.0012 [0.0006, 0.0024] (7 / 6,030), `norm`, `aware` and `lev1` 0 / 6,030; short codes `exact` and `norm` 0.0037 [0.0013, 0.0109] (3 / 804), `aware` and `lev1` 0; rev-2 HiFi stream: `exact` other 0.0153, `norm` 0.0109, `aware` 0.0076, `lev1` 0; short `exact` 0.0025, others 0. Superseded cycle-2 HiFi size: `exact` other 0.0138 [0.0111, 0.0170], `norm` 0.0025, `aware` 0.0020, short 0 / 804 | re-derived (`labels.pooled[...].false_alarm[<m>]["<class> \| <size> \| clean"]`; `supplement.json` hifi_rev2), valid only for a design that recognises the detector's boxes (finding 2) at a DB setting S1 covers: v5m holds at unclip 1.4-2.0; v6t's short-code value is 0.30 for `S2` at unclip 2.0 |
| `ai.policy.value_parser` evidence (B-29 (a)) | Tesseract | `strict` silent confirm 0 for every PP-OCR model (v6t also at the rev-2 sizes, 0 / 3,015); `fit` collisions 1.0; v5m on seven-segment LCDs needs a seven-segment step: 28.7 % wrong values | re-derived for the 15 cases |
| per-class misread on frames that read (B-29 (b): "lot 0.81 / any-wrong 0.20, part number 0.994 / 0.017, raw digits 0.25, LCD 0.61-0.80") | Tesseract classes | PP-OCR per class, each design's model at its own size (v5m at the LoFi size / v6t at the rev-2 HiFi size): mixed-case labels and part numbers (other) 0.0369 / 0.0008, short codes 0 / 0.0025, DejaVu digit displays 0 / 0, seven-segment 0.287 / 0 | re-derivable at the design sizes only; lot numbers not rendered |
| `ocr_logistic_width_px` (0.36) and `ocr_min_px` (12, `requirements/requirements.yaml` reference.ocr_min_px) | width: Tesseract digit part numbers at 4-16 px (model.yaml src); `ocr_min_px`: ASSUMED ("centre (50 % point) of the simulator's OCR logistic") | nothing: this run has three sizes per string (labels 7.4-11.1 px at the stream size and 20.0-30.3 px at the design sizes; values 8.9-71.9 px; S2 adds 6.98-10.48 and 16.84-25.26 px for v6t), at or near the plateau, so no logistic rise can be fitted. B-64's "refitted on mixed case" needs a PP-OCR size sweep (about 4-16 px, n >= 200 per point) | not re-derived |
| `blur_frac_max` (0.38) | Tesseract motion smear | nothing: no motion smear was rendered | not re-derived |
| `defocus_px_factor` (0.3) | ASSUMED | one condition (Gaussian sigma 1 px) at three sizes; the equivalent-size relation needs several sigmas and sizes | not re-derived |
| frame repeat P (0.84) / per-cell 2-of-3 | Tesseract | per-cell 2-of-3 and k-of-n "if independent" figures are in every cell; renderer-only independence, so not a repeat rate | not re-derived (B-52) |


## Method

### Models (all from PyPI wheels; nothing is downloaded at run time)

| key | what runs | wheel | provenance of the files | role |
|---|---|---|---|---|
| `ppocrv4_mobile` | PP-OCRv4 mobile det + rec (`ch_PP-OCRv4_det_infer.onnx`, `ch_PP-OCRv4_rec_infer.onnx`) | rapidocr-onnxruntime 1.4.4 (14,915,192 B, sha256 `971d7d5f...2cbf`) | RapidAI's ONNX conversion; sha256 equal to RapidAI's registry entries ch_PP-OCRv4_det_mobile / rec_mobile (cycle-3 scout 1). Mixed Chinese/English dictionary (ppocr_keys_v1, 6,623 entries) embedded in the rec file | **proxy**: neither design runs v4 |
| `ppocrv5_mobile` | PP-OCRv5 mobile det + rec (`models/ppocrv5/{det,rec}`) | onnxocr 4.0.0 (75,163,439 B, sha256 `71c570a3...845b`) | RapidAI's conversion (sha256 equal to RapidAI's ch_PP-OCRv5_det_mobile / rec_mobile); **not** byte-identical to PaddlePaddle's own PP-OCRv5_mobile_det_onnx / PP-OCRv5_mobile_rec_onnx on Hugging Face (inference.onnx 4,826,518 B, sha256 `a4319856...e61d` / 16,534,782 B, `da72dc72...0092`, against 4,819,576 B `4d97c44a...78ae` / 16,631,306 B `5825fc7e...42c5` run here; HF API tree read 2026-12-05), numeric equivalence unchecked (scout 1). Dictionary ppocrv5_dict (18,383 entries) embedded | the LoFi family (LoFi runs it under ncnn) |
| `ppocrv6_tiny` | PP-OCRv6 tiny det + rec (`models/ppocrv6/tiny/{det,rec}`) | onnxocr 4.0.0 | byte-identical (sha256) to PaddlePaddle's official Hugging Face repos PP-OCRv6_tiny_det_onnx (`193bab7a...19f8`) and PP-OCRv6_tiny_rec_onnx (`9ef676d6...63e6`), read through the Hugging Face API on 2026-12-05. Dictionary (6,904 entries) from the model's own `inference.yml` | the model HiFi's params cite for OCR time (an A100 figure); the HiFi design names no OCR runtime or precision on its Orin NX (ASSUMED: TensorRT FP16) |

`bench/ppocr.py` `MODELS` pins the sha256 of every file it runs; a different file makes that model unavailable.
rapidocr-onnxruntime 1.4.4 declares Requires-Python < 3.13. On the program's Python 3.13.18 it was installed with
`pip install --no-deps --ignore-requires-python rapidocr-onnxruntime==1.4.4` (`bench/requirements.txt` says how);
only its model files are used. The `paddleocr` package was not used: it downloads its models at run time (PaddleX's
default model source is huggingface.co, `paddlex/utils/flags.py` MODEL_SOURCE =
`os.environ.get("PADDLE_PDX_MODEL_SOURCE", "huggingface")`,
https://raw.githubusercontent.com/PaddlePaddle/PaddleX/develop/paddlex/utils/flags.py, read 2026-12-05), which the
item rule "run nothing from a download except the pip package itself" excludes.

**v4 is a proxy.** Every result is labelled with the model that produced it. The vendor's own tables put v4 mobile
behind v5 mobile on printed English (recognition accuracy in the page's "Text Recognition Metrics" table, metric not
defined there: 0.6598 against 0.8753) and confusable characters (0.4599 against 0.5570), but ahead on its "general
scenario" set (0.8106 against 0.7703)
(https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md, via scout
2). No vendor table gives accuracy against character height or for mixed-case Latin strings, so this bench is the
first such measurement in the program.

### Pipelines

* **`system`** (the headline, what the designs run). The rendered label is centred on a paper-grey canvas padded to
  at least 64 px and to a multiple of 32, so the detector sees it at its native pixel size, as a label inside a
  camera frame (LoFi runs its detector on crops of at most 768 x 768 px of the full frame,
  `designs/lofi/params.yaml` items note). Detection: the family's DB model, ImageNet mean / std, the DB post-process
  with the PaddleX OCR pipeline settings (thresh 0.3, box_thresh 0.6, unclip_ratio 1.5, no dilation, `fast` score;
  https://raw.githubusercontent.com/PaddlePaddle/PaddleX/develop/paddlex/configs/pipelines/OCR.yaml, read
  2026-12-05; its limit_side_len 64 / limit_type min resize is the identity on the padded canvas). Each box is cropped
  with PaddleOCR's `get_rotate_crop_image` and recognised; boxes are read top-to-bottom, left-to-right and joined
  with a space. No text-line orientation classifier and no score threshold (PaddleX `score_thresh: 0.0`). The same
  three DB values are in PP-OCRv5 mobile det's own `inference.yml`
  (https://huggingface.co/PaddlePaddle/PP-OCRv5_mobile_det_onnx/resolve/main/inference.yml, read 2026-12-05). The
  LoFi's cited ncnn ports differ: Qengineering PaddleOCR-Lite-Document (the LoFi latency source) ships config.txt
  with det_db_thresh 0.3, det_db_box_thresh 0.5, det_db_unclip_ratio 1.6, max_side_len 960 and no direction
  classifier (https://raw.githubusercontent.com/Qengineering/PaddleOCR-Lite-Document/main/README.md); avafly
  paddleocr-ncnn-cpp@611e5bf (the LoFi RAM source, `designs/lofi/design.md` section 2d) ships bitmap_thres 0.3,
  box_thres 0.5, unclip_ratio 2.0, max_side_len 768 and its classifier on
  (https://raw.githubusercontent.com/avafly/paddleocr-ncnn-cpp/611e5bf8a3551917c832b524a4968991905c6756/config.json);
  v6 tiny det's own `inference.yml` says thresh 0.2, box_thresh 0.4, unclip_ratio 1.4
  (https://huggingface.co/PaddlePaddle/PP-OCRv6_tiny_det_onnx/resolve/main/inference.yml); all read 2026-12-05. The
  max_side_len resizes are the identity on the bench's canvases (at most 640 px on a side). The fixer-pass supplement
  reruns v5m and v6t under each of these settings (`DET_POSTS`, table S1); score mode, dilation and the ports'
  classifier stay as above.
* **`rec_crop`** (a paired comparison and a crop-margin check). Recognition only, on exactly the image Tesseract read
  in `bench/lookalike.py`: the render with a white margin of max(h, 6) px on every side. Clean label cells at the LoFi
  size only (the run's time budget).
* **Recognition** is PaddleOCR's `predict_rec` for one crop: BGR, height 48, width ceil(48 w / h) and at least 320,
  zero padding on the right, (x / 255 - 0.5) / 0.5, greedy CTC with `['blank'] + dictionary + [' ']`. Every crop is
  run alone (batch 1), so no read depends on a batch neighbour. `bench/tests/test_ppocr.py` checks that this gives
  the same text and confidence as the wheel's own `rapidocr_onnxruntime` `TextRecognizer`.
* onnxruntime 1.29.0, CPU execution provider, FP32, one intra-op thread per worker process.

### Cells and seeds

* **Labels.** The 17 procedure pairs of `bench/lookalike.py` `label_pairs()` (every step with `object.lookalike` in
  `assistant/procedures/*.yaml`) plus its derived `AN3-5A` / `AN3-4A` variant (excluded from every pool). Both
  strings of each pair, at the LoFi design size, the HiFi design size (`design_px`, i.e. `calc.metrics.char_px`) and
  the 1920 px stream size (`stream_px`), in DejaVu Sans and DejaVu Sans Mono, clean and with Gaussian defocus
  sigma 1.0 px (`defocus1`, one of the bench's three degradations).
* **Values.** The 15 `value_cases()`, expected and wrong display strings, at the same three sizes, in each display's
  primary style only (counter and OLED as DejaVu Sans digits, LCDs as the bench's drawn seven-segment), clean. The
  degrade setting was dropped for values, and the second style was not rendered, to keep n >= 200 per cell inside one
  session (the item spec's order of cuts).
* **Sizes are pinned to the Tesseract run.** Every label and value is rendered at the pixel heights stored in
  `bench/results/lookalike.json` (cycle-2 cameras: LoFi Camera Module 3, 4608 px over 66 deg; HiFi Arducam IMX519,
  4656 px over 66 deg; the 1920 px stream), e.g. 20.0 / 20.21 / 7.39 px for a 2 mm label at 400 mm. A concurrent
  cycle-3 item moved `designs/hifi/params.yaml` to the OAK-FFC IMX378 (4056 px over 69 deg) during this run, which
  `bench/lookalike.py` `design_px` / `stream_px` now turn into 16.84 px (HiFi) and 6.98 px (HiFi stream) for the same
  label; `ppocr.json` meta keeps both (`tesseract_cameras`, `live_params_cameras_at_analysis`). The HiFi column here
  is therefore the cycle-2 HiFi camera, not rev 2.
* **n = 201 renders per cell** (67 triplets). Every render is seeded by `bench/lookalike.py` `sample_rng` (BASE_SEED
  20261207 and the cell key). The clean cells and the `defocus1` cells at the LoFi and stream sizes are therefore the
  very images `bench/results/lookalike.json` was read from: the Tesseract comparison is paired.
* **Order and coverage.** Jobs ran in this order, so that a run cut short by the time budget keeps the headline: every
  short-code cell (S1 / S2 / S3, all fonts, sizes and both conditions), clean DejaVu Sans labels at the design sizes,
  then at the stream size, the values, clean Sans Mono labels, defocused labels at the LoFi and stream sizes, then at
  the HiFi size. A (pair, size, font, condition) cell enters the analysis only when every model read all 201 renders
  of both strings, and the Tesseract columns are pooled over exactly the same cells (`labels.coverage` and
  `values.coverage` in the JSON; incomplete cells are listed in `labels.dropped_incomplete`).

### Matching

Every PP-OCR read is first Unicode NFKC-normalised (the v4 dictionary emits U+3000 and full-width forms; scout 1).
Labels are then judged by `bench/lookalike.py` `match()` unchanged, against the **expected** label:

| matcher | accepts a non-empty read when |
|---|---|
| `exact` | it equals the expected label after removing whitespace (case-sensitive) |
| `norm` | normalise(read) == normalise(expected): casefold, O = 0, I = l = 1, alphanumerics only |
| `lev1` | Levenshtein(normalise(read), normalise(expected)) <= 1 |
| `aware` | `lev1`, and strictly closer to the expected label than to the step's lookalike |

Outcomes per cell and matcher, each with n and a Wilson 95 % interval: **silent confirm** = the lookalike shown, a
non-empty read accepted as the expected label; **false alarm** = the expected label shown, a non-empty read rejected;
**any-wrong** = a non-empty read that is not the shown string (whitespace removed, case-sensitive), the simulator's
`misread_base` quantity; **no read** = an empty read. Values use `bench/lookalike.py` `parse()` (`strict`, `fit`) and
its value outcomes unchanged.

The Tesseract columns are recomputed from `bench/results/lookalike.json` by the same pooling code; the test
`test_tesseract_side_by_side_reproduces_the_cycle_2_headline` checks that it gives the cycle-2 figure (899 / 1,608 =
55.9 % [53.5, 58.3]). They are the cycle-2 `adapt-format` reads: `--psm 7`, a whitelist of exactly the characters in
the 31 label strings (`bench/lookalike.py` LABEL_WHITELIST), system and frequency dictionaries off, crops below 14 px
upscaled to a 32 px cap height (`bench/lookalike.py` LABEL_CONFIG, `bench/decode.py` tesseract_args, prep_for_ocr,
ADAPT_BELOW_PX). The PP-OCR reads use no whitelist, so a difference in any-wrong is reader plus configuration.

## Caveats

* **Synthetic, single line, ideal optics.** Flat DejaVu renders with 2 DN noise; no real label fonts, handwriting
  (real `S1` / `S2` tubes are often hand-labelled), curvature, glare or motion. Not a measurement of a head camera.
* **Runtime numerics.** onnxruntime FP32 on an x86 CPU. LoFi runs v5 mobile under ncnn on a Pi 5; HiFi runs PP-OCR
  on its Orin NX with a runtime and precision `designs/hifi/` does not declare (ASSUMED: TensorRT FP16). How far
  those reads differ from onnxruntime FP32 on small text is not published (scout 1).
* **v5 mobile is RapidAI's conversion**, not PaddlePaddle's own ONNX export (det and rec both differ from
  PaddlePaddle's Hugging Face files, Models); equivalence is unchecked.
* **The detector sees a padded single label.** A real frame has other text and clutter near the label, which can
  merge or split boxes; the crop the recogniser gets is the variable that matters most here (finding 2).
* **Design sizes are optimistic.** `calc.metrics.char_px` uses average pixels per degree, 1.13x the image-centre
  pixels at 66 deg (`bench/README.md`).
* **Frame independence is the renderer's.** Renders of one cell differ only in sub-pixel phase and noise; real
  consecutive frames share pose, blur and focus. The per-cell 2-of-3 figures in the JSON are an upper bound on
  independence (as in `bench/LOOKALIKE.md` finding 4).
* **The crop is part of the result.** Every `system` number in the main tables assumes the recogniser sees the DB
  detector's box (PaddleX / v5 mobile setting: thresh 0.3, box_thresh 0.6, unclip 1.5) around a single isolated
  label. S1 reruns v5m and v6t at unclip 1.4, 1.6 and 2.0: v5m's short-code result holds at all of them, v6t's
  breaks at 2.0 (`S2` 30.2 %). `rec_crop` shows how far a looser crop moves the short codes (finding 2); a rotated
  crop, or a box merged with neighbouring text, was not tested.
* **HiFi sizes are the cycle-2 camera's in the main tables.** The HiFi rev-2 camera (OAK-FFC IMX378, 4056 px over
  69 deg) gives 16.84 px for a 2 mm label at 400 mm instead of the 20.21 px rendered there (Cells and seeds); S2
  reruns v6t, the model HiFi's params cite, at the rev-2 sizes. v4m and v5m were not run at them.
* **No orientation classifier.** The PaddleX pipeline enables a text-line orientation classifier by default, and the
  avafly ncnn port (a LoFi source) ships with its classifier on; a 180 degree flip of a short code by a classifier is
  not modelled, in the main run or in S1.
* **Seven-segment glyphs.** The bench's seven-segment 7 has three segments (finding 5); v5m's 7 / 1 confusion was not
  tested on a four-segment 7.

## Runtime

The full run took 1 h 48 min of wall time (02:29:44 to 04:17:50 UTC on 2026-12-05) on three worker processes, one
onnxruntime thread each, on a 4 vCPU x86 machine shared with the other agents of the cycle (load average 3-17 during
the run). It ran in five segments, each resumed from the job checkpoint (`--checkpoint`, which skips finished jobs,
so each render enters the data once): between segments the job order was changed to put the headline cells first, and the
sizes were pinned after a concurrent item changed the HiFi camera (Cells and seeds). The final file was written with
`--checkpoint-only` from the 1,377 completed jobs, which also ran the CPU-time sample. The det + rec wall time
summed over every read is 5.05 h; per-read CPU times are in finding 9 and `P0`. Under that load the throughput was
about 2-20 jobs (134-1,340 renders, all three models) per minute.

The fixer-pass supplement (`--supplement`) took 966 s of wall time (04:52:26 to 05:08:43 UTC on 2026-12-05) on three
worker processes on the same shared machine: 204 `det_post` jobs (v5m and v6t, four DB settings from one detector
pass per render) and 918 `hifi_rev2` jobs (v6t), 75,174 renders and 170,850 reads.

## How to run

```
cd arglasses
python3 -m pip install -r bench/requirements.txt       # plus, on Python >= 3.13, the rapidocr-onnxruntime line's comment
python3 -m pytest -q bench/tests/test_ppocr.py         # the model tests skip without the wheels
python3 -m bench.ppocr                                 # full run -> bench/results/ppocr/{ppocr.json, raw.csv.gz} (Runtime)
python3 -m bench.ppocr --quick                         # smoke run (n 6, 3 pairs, 2 value cases), temp dir, ~25 s
python3 -m bench.ppocr --analyse-only                  # re-analyse raw.csv.gz (seconds)
python3 -m bench.ppocr --report                        # the tables below, from ppocr.json
python3 -m bench.ppocr --checkpoint FILE               # append finished jobs to FILE; a rerun skips them
python3 -m bench.ppocr --checkpoint FILE --checkpoint-only   # finalise from FILE without running more jobs
python3 -m bench.ppocr --supplement [--checkpoint FILE]  # fixer-pass supplement -> supplement.json, supplement_raw.csv.gz
python3 -m bench.ppocr --supplement --report           # tables S1 and S2, from supplement.json and ppocr.json
```

## Tables

Generated by `python3 -m bench.ppocr --report` from `bench/results/ppocr/ppocr.json` (P0-P7) and by
`python3 -m bench.ppocr --supplement --report` from `bench/results/ppocr/supplement.json` (S1, S2; at the end).

### P0. Run

| quantity | value |
|---|---|
| cells / renders / reads | 459 / 92259 / 314163 |
| label cells analysed (pair x size x font x deg, complete for every model) | 216: mono / clean / hifi 18, mono / clean / lofi 18, mono / clean / stream 18, mono / defocus1 / hifi 18, mono / defocus1 / lofi 18, mono / defocus1 / stream 18, sans / clean / hifi 18, sans / clean / lofi 18, sans / clean / stream 18, sans / defocus1 / hifi 18, sans / defocus1 / lofi 18, sans / defocus1 / stream 18 |
| incomplete cells left out | 0 |
| renders per cell | 201 (seeds: bench/lookalike.py sample_rng, BASE_SEED 20261207) |
| det + rec wall time summed over every read | 5.05 h (3 worker process(es), 1 onnxruntime thread each, shared CPU) |
| wall time, last run segment | n/a (finalised from the checkpoint; see bench/PPOCR.md Runtime) |
| software | Python 3.13.18, onnxruntime 1.29.0, OpenCV 4.12.0, numpy 2.2.6, rapidocr-onnxruntime 1.4.4, onnxocr 4.0.0, pyclipper 1.4.0, shapely 2.2.0 |
| CPU | Intel(R) Xeon(R) Processor @ 2.10GHz, 4 vCPU, shared with other agents during the run |

CPU time per read, ms (one process, single-threaded onnxruntime FP32 on Intel(R) Xeon(R) Processor @ 2.10GHz; `time.process_time` on a fixed sample read after the run: 147 renders per model (every expected label at the LoFi and stream size, every expected value at the LoFi size, 3 seeds each)):

| model | sample | det / render | rec / crop | `system` / render | `rec_crop` / crop | renders |
|---|---|---|---|---|---|---|
| PP-OCRv4 mobile (proxy) | all | 9.1 | 36.8 | 45.8 | 25.4 | 147 |
| PP-OCRv4 mobile (proxy) | labels, design size | 10.5 | 46.2 | 56.7 | 25.0 | 51 |
| PP-OCRv4 mobile (proxy) | labels, stream size | 4.2 | 36.5 | 40.6 | 24.8 | 51 |
| PP-OCRv4 mobile (proxy) | values, design size | 13.0 | 26.4 | 39.4 | 26.5 | 45 |
| PP-OCRv5 mobile (LoFi family) | all | 15.2 | 31.7 | 46.9 | 25.7 | 147 |
| PP-OCRv5 mobile (LoFi family) | labels, design size | 19.0 | 34.9 | 53.9 | 26.0 | 51 |
| PP-OCRv5 mobile (LoFi family) | labels, stream size | 6.8 | 34.1 | 40.8 | 26.3 | 51 |
| PP-OCRv5 mobile (LoFi family) | values, design size | 20.4 | 25.5 | 46.0 | 24.8 | 45 |
| PP-OCRv6 tiny (HiFi citation) | all | 3.6 | 4.2 | 7.8 | 3.4 | 147 |
| PP-OCRv6 tiny (HiFi citation) | labels, design size | 4.3 | 4.7 | 9.0 | 3.4 | 51 |
| PP-OCRv6 tiny (HiFi citation) | labels, stream size | 1.8 | 4.2 | 6.0 | 3.4 | 51 |
| PP-OCRv6 tiny (HiFi citation) | values, design size | 4.9 | 3.6 | 8.5 | 3.4 | 45 |

Wall-clock time per read during the run (mean over every read; inflated by the other agents' load on the shared CPU, so an upper bound):

| model | wheel | pipeline | det ms / render | rec ms / crop | total ms / render | renders |
|---|---|---|---|---|---|---|
| PP-OCRv4 mobile (proxy) | rapidocr-onnxruntime 1.4.4 | rec_crop | 0.0 | 73.08 | 73.08 | 12462 |
| PP-OCRv4 mobile (proxy) | rapidocr-onnxruntime 1.4.4 | system | 13.96 | 63.64 | 77.6 | 92259 |
| PP-OCRv5 mobile (LoFi family) | onnxocr 4.0.0 | rec_crop | 0.0 | 75.58 | 75.58 | 12462 |
| PP-OCRv5 mobile (LoFi family) | onnxocr 4.0.0 | system | 24.71 | 54.01 | 78.72 | 92259 |
| PP-OCRv6 tiny (HiFi citation) | onnxocr 4.0.0 | rec_crop | 0.0 | 14.3 | 14.3 | 12462 |
| PP-OCRv6 tiny (HiFi citation) | onnxocr 4.0.0 | system | 8.16 | 10.47 | 18.62 | 92259 |

### P1. Short codes: `exact` (and the other matchers) rejecting the correct S1 / S2, design sizes, clean

Expected labels of WL-2:t2 (`S1`) and WL-2:t3 (`S2`), % of frames [95 % CI]. Tesseract and `system`: LoFi + HiFi design sizes; `rec_crop`: the LoFi size only. Every row but the first is pooled over the same (pair, size, font) cells: those every PP-OCR model completed (P0 coverage).

| engine | n | exact, S1 + S2 | exact, S1 | exact, S2 | norm | lev1 | aware |
|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, all its cycle-2 cells | 1608 | 55.9 [53.5, 58.3] | 79.4 [76.4, 82.0] | 32.5 [29.3, 35.8] | 41.0 [38.7, 43.5] | 0.2 [0.1, 0.6] | 14.0 [12.4, 15.8] |
| Tesseract 5.3.4, same cells | 1608 | 55.9 [53.5, 58.3] | 79.4 [76.4, 82.0] | 32.5 [29.3, 35.8] | 41.0 [38.7, 43.5] | 0.2 [0.1, 0.6] | 14.0 [12.4, 15.8] |
| PP-OCRv4 mobile (proxy), system | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] |
| PP-OCRv4 mobile (proxy), rec_crop | 804 | 8.1 [6.4, 10.2] | 0.0 [0.0, 0.9] | 16.2 [12.9, 20.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| PP-OCRv5 mobile (LoFi family), system | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] |
| PP-OCRv5 mobile (LoFi family), rec_crop | 804 | 47.1 [43.7, 50.6] | 90.8 [87.6, 93.2] | 3.5 [2.1, 5.8] | 1.7 [1.0, 2.9] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| PP-OCRv6 tiny (HiFi citation), system | 1608 | 0.1 [0.0, 0.5] | 0.1 [0.0, 0.7] | 0.1 [0.0, 0.7] | 0.1 [0.0, 0.5] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] |
| PP-OCRv6 tiny (HiFi citation), rec_crop | 804 | 97.6 [96.3, 98.5] | 100.0 [99.1, 100.0] | 95.3 [92.7, 97.0] | 80.7 [77.9, 83.3] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |

### P2. Any-wrong read rate by string class (shown string, distinct images, both fonts), % [95 % CI]

A wrong read is a non-empty read that is not the shown string after NFKC and whitespace removal (case-sensitive): the simulator's `misread_base` quantity. short_code = S1 / S2 / S3 (3 strings); other = the 27 longer strings. Design = LoFi + HiFi sizes; for `rec_crop` it is the LoFi size only.

| engine | short, design | short, stream | other, design | other, stream | short, LoFi, defocus | other, LoFi, defocus | other, stream, defocus |
|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | 55.6 [53.6, 57.5] | 39.6 [36.9, 42.4] | 0.4 [0.3, 0.5] | 5.7 [5.3, 6.2] | 64.4 [61.7, 67.1] | 0.0 [0.0, 0.1] | 47.3 [46.4, 48.3] |
| PP-OCRv4 mobile (proxy), system | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.3] | 9.4 [9.0, 9.8] | 3.4 [3.1, 3.8] | 0.0 [0.0, 0.3] | 8.3 [7.8, 8.8] | 15.4 [14.8, 16.1] |
| PP-OCRv4 mobile (proxy), rec_crop | 6.0 [4.8, 7.5] | - | 5.6 [5.2, 6.1] | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), system | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.3] | 4.5 [4.2, 4.8] | 3.4 [3.0, 3.7] | 0.0 [0.0, 0.3] | 1.8 [1.6, 2.1] | 9.5 [9.0, 10.1] |
| PP-OCRv5 mobile (LoFi family), rec_crop | 37.1 [34.4, 39.8] | - | 12.6 [12.0, 13.3] | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), system | 0.1 [0.0, 0.3] | 0.3 [0.1, 0.9] | 0.6 [0.5, 0.7] | 1.7 [1.5, 1.9] | 0.0 [0.0, 0.3] | 0.8 [0.7, 1.0] | 4.5 [4.1, 4.9] |
| PP-OCRv6 tiny (HiFi citation), rec_crop | 97.8 [96.9, 98.5] | - | 10.0 [9.5, 10.6] | - | - | - | - |

No read (empty output) by the same pools:

| engine | short, design | short, stream | other, design | other, stream | short, LoFi, defocus | other, LoFi, defocus | other, stream, defocus |
|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | 0.0 | 0.2 | 0.0 | 0.0 | 0.0 | 0.0 | 3.5 |
| PP-OCRv4 mobile (proxy), system | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| PP-OCRv4 mobile (proxy), rec_crop | 0.0 | - | 0.0 | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), system | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| PP-OCRv5 mobile (LoFi family), rec_crop | 0.0 | - | 0.0 | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), system | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| PP-OCRv6 tiny (HiFi citation), rec_crop | 0.0 | - | 0.0 | - | - | - | - |

### P3. False alarm (the correct label shown, read rejected) by the expected label's class, % [95 % CI]

| engine | matcher | short, design | short, stream | other, design | other, stream | short, LoFi, defocus | other, LoFi, defocus | short, stream, defocus | other, stream, defocus |
|---|---|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | `exact` | 55.9 [53.5, 58.3] | 50.6 [47.2, 54.1] | 0.6 [0.5, 0.8] | 7.0 [6.4, 7.7] | 65.0 [61.7, 68.3] | 0.1 [0.0, 0.2] | 50.0 [46.6, 53.4] | 50.4 [49.2, 51.7] |
| Tesseract 5.3.4, same cells | `norm` | 41.0 [38.7, 43.5] | 17.4 [14.9, 20.2] | 0.6 [0.5, 0.8] | 6.7 [6.1, 7.4] | 29.4 [26.3, 32.6] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.5] | 43.0 [41.8, 44.3] |
| Tesseract 5.3.4, same cells | `lev1` | 0.2 [0.1, 0.6] | 5.8 [4.4, 7.7] | 0.0 [0.0, 0.0] | 0.4 [0.3, 0.6] | 0.6 [0.3, 1.4] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 17.4 [16.5, 18.4] |
| Tesseract 5.3.4, same cells | `aware` | 14.0 [12.4, 15.8] | 11.1 [9.1, 13.4] | 0.3 [0.2, 0.4] | 2.3 [1.9, 2.7] | 19.0 [16.5, 21.9] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.5] | 18.5 [17.5, 19.5] |
| PP-OCRv4 mobile (proxy), system | `exact` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 15.1 [14.5, 15.8] | 6.0 [5.5, 6.7] | 0.0 [0.0, 0.5] | 12.9 [12.1, 13.8] | 0.2 [0.1, 0.9] | 19.5 [18.5, 20.5] |
| PP-OCRv4 mobile (proxy), system | `norm` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 2.8 [2.6, 3.2] | 0.4 [0.3, 0.6] | 0.0 [0.0, 0.5] | 5.6 [5.1, 6.2] | 0.2 [0.1, 0.9] | 11.5 [10.7, 12.3] |
| PP-OCRv4 mobile (proxy), system | `lev1` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.8 [0.6, 1.1] |
| PP-OCRv4 mobile (proxy), system | `aware` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.8 [0.6, 1.1] |
| PP-OCRv4 mobile (proxy), rec_crop | `exact` | 8.1 [6.4, 10.2] | - | 3.6 [3.1, 4.1] | - | - | - | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `norm` | 0.0 [0.0, 0.5] | - | 3.3 [2.9, 3.8] | - | - | - | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `lev1` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `aware` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), system | `exact` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 5.9 [5.4, 6.3] | 4.4 [3.9, 4.9] | 0.0 [0.0, 0.5] | 3.2 [2.8, 3.7] | 0.0 [0.0, 0.5] | 11.0 [10.2, 11.8] |
| PP-OCRv5 mobile (LoFi family), system | `norm` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 2.2 [1.8, 2.6] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 7.6 [7.0, 8.3] |
| PP-OCRv5 mobile (LoFi family), system | `lev1` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.4 [0.3, 0.6] |
| PP-OCRv5 mobile (LoFi family), system | `aware` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.5 [0.3, 0.7] |
| PP-OCRv5 mobile (LoFi family), rec_crop | `exact` | 47.1 [43.7, 50.6] | - | 17.5 [16.5, 18.4] | - | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `norm` | 1.7 [1.0, 2.9] | - | 4.9 [4.4, 5.5] | - | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `lev1` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `aware` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), system | `exact` | 0.1 [0.0, 0.5] | 0.5 [0.2, 1.3] | 1.0 [0.9, 1.2] | 1.6 [1.4, 2.0] | 0.0 [0.0, 0.5] | 1.1 [0.8, 1.4] | 0.2 [0.1, 0.9] | 3.7 [3.3, 4.2] |
| PP-OCRv6 tiny (HiFi citation), system | `norm` | 0.1 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.4 [0.3, 0.5] | 0.9 [0.7, 1.1] | 0.0 [0.0, 0.5] | 1.1 [0.8, 1.4] | 0.2 [0.1, 0.9] | 3.2 [2.8, 3.7] |
| PP-OCRv6 tiny (HiFi citation), system | `lev1` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.1 [0.0, 0.2] |
| PP-OCRv6 tiny (HiFi citation), system | `aware` | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.5] | 0.3 [0.2, 0.4] | 0.6 [0.4, 0.8] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.5] | 0.1 [0.1, 0.2] |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `exact` | 97.6 [96.3, 98.5] | - | 7.2 [6.6, 7.9] | - | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `norm` | 80.7 [77.9, 83.3] | - | 3.3 [2.9, 3.8] | - | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `lev1` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `aware` | 0.0 [0.0, 0.5] | - | 0.0 [0.0, 0.1] | - | - | - | - | - |

### P4. Silent confirm (the lookalike shown, read accepted as the expected label) by edit distance, % [95 % CI]

| engine | matcher | d=1, design | d=1, stream | d=2, all sizes | d>=3, all sizes | d=1, LoFi, defocus | d=1, stream, defocus |
|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | `exact` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| Tesseract 5.3.4, same cells | `norm` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| Tesseract 5.3.4, same cells | `lev1` | 94.9 [94.3, 95.4] | 93.5 [92.6, 94.4] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 95.5 [94.7, 96.2] | 54.5 [52.7, 56.4] |
| Tesseract 5.3.4, same cells | `aware` | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv4 mobile (proxy), system | `exact` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv4 mobile (proxy), system | `norm` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] |
| PP-OCRv4 mobile (proxy), system | `lev1` | 100.0 [99.9, 100.0] | 99.9 [99.6, 99.9] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 100.0 [99.9, 100.0] | 94.2 [93.2, 95.0] |
| PP-OCRv4 mobile (proxy), system | `aware` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] |
| PP-OCRv4 mobile (proxy), rec_crop | `exact` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `norm` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `lev1` | 100.0 [99.9, 100.0] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv4 mobile (proxy), rec_crop | `aware` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv5 mobile (LoFi family), system | `exact` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv5 mobile (LoFi family), system | `norm` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv5 mobile (LoFi family), system | `lev1` | 100.0 [99.9, 100.0] | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 100.0 [99.9, 100.0] | 98.2 [97.6, 98.6] |
| PP-OCRv5 mobile (LoFi family), system | `aware` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv5 mobile (LoFi family), rec_crop | `exact` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `norm` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `lev1` | 97.8 [97.2, 98.3] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv5 mobile (LoFi family), rec_crop | `aware` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv6 tiny (HiFi citation), system | `exact` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv6 tiny (HiFi citation), system | `norm` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv6 tiny (HiFi citation), system | `lev1` | 99.9 [99.7, 99.9] | 97.3 [96.6, 97.8] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 99.9 [99.7, 100.0] | 96.1 [95.3, 96.8] |
| PP-OCRv6 tiny (HiFi citation), system | `aware` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `exact` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `norm` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `lev1` | 68.5 [66.7, 70.2] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |
| PP-OCRv6 tiny (HiFi citation), rec_crop | `aware` | 0.0 [0.0, 0.1] | - | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.1] | - | - |

### P5. Per pair, design sizes (LoFi + HiFi), clean, both fonts: % of frames

FA = false alarm (expected shown, rejected); SC = silent confirm (lookalike shown, accepted). T = Tesseract, v4 / v5 / v6 = PP-OCR `system`. Each entry pools 201 renders per (size, font) cell in the coverage set (P0): 804 with both fonts, 402 with DejaVu Sans only.

| pair | expected / lookalike | d | `exact` FA T | `exact` FA v4 | `exact` FA v5 | `exact` FA v6 | `lev1` SC T | `lev1` SC v4 | `lev1` SC v5 | `lev1` SC v6 | `aware` FA T | `aware` FA v4 | `aware` FA v5 | `aware` FA v6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | 5.7 | 33.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | 0.0 | 6.7 | 35.8 | 0.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | 0.0 | 94.0 | 51.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | 0.0 | 1.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | 3.7 | 2.9 | 0.0 | 4.2 | 100.0 | 100.0 | 100.0 | 100.0 | 3.7 | 0.0 | 0.0 | 4.1 |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | 0.0 | 35.9 | 0.0 | 10.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | 0.0 | 43.5 | 0.0 | 0.5 | 100.0 | 100.0 | 100.0 | 99.1 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | 0.0 | 5.5 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-2:t2 | `S1` / `S2` | 1 | 79.4 | 0.0 | 0.0 | 0.1 | 94.9 | 100.0 | 100.0 | 99.9 | 0.7 | 0.0 | 0.0 | 0.0 |
| WL-2:t3 | `S2` / `S3` | 1 | 32.5 | 0.0 | 0.0 | 0.1 | 69.3 | 100.0 | 100.0 | 100.0 | 27.2 | 0.0 | 0.0 | 0.0 |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | 0.0 | 0.0 | 0.1 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | 0.2 | 0.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.0 | 0.0 | 0.0 |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | 0.0 | 2.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | 0.0 | 0.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 |

### P6. Most common reads of the expected label in every PP-OCR cell whose `exact` false alarm exceeds 1 % (design sizes, clean)

| pair | model | pipeline | font | size | top reads (count of 201) |
|---|---|---|---|---|---|
| AM-1:install | v6t | rec_crop | sans | lofi | `P/N 5011625-1 whel assy` 201 |
| AM-2:fastener_pick | v4m | system | sans | lofi | `NAS1149F0363P/AN3-5A` 151, `NAS1149F0363P7AN3-5A` 50 |
| AM-2:fastener_pick | v4m | system | mono | lofi | `NAS1149F0363P/AN3-5A` 156, `NAS1149F0363P7AN3-5A` 45 |
| AM-2:fastener_pick | v4m | system | sans | hifi | `NAS1149F0363P7AN3-5A` 128, `NAS1149F0363P/AN3-5A` 73 |
| AM-2:fastener_pick | v4m | system | mono | hifi | `NAS1149F0363P/AN3-5A` 157, `NAS1149F0363P7AN3-5A` 43, `NAS1149F0363P/ AN3-5A` 1 |
| AM-3:install_filter | v4m | system | mono | lofi | `CH48110-1 filter` 156, `CH48110-1 filten` 37, `CH48110-l filter` 5 |
| AM-3:install_filter | v4m | system | mono | hifi | `CH48110-1 filter` 192, `CH48110-l filter` 9 |
| AM-3:install_filter | v4m | rec_crop | sans | lofi | `CH48110-1 flter ` 141, ` CH48110-1 flter ` 60 |
| AM-3:install_filter | v5m | system | mono | lofi | `CH48110-1 filter` 106, `CH48110-l filter` 64, `CH48l10-l filter` 28 |
| AM-3:install_filter | v5m | system | mono | hifi | `CH48l10-l filter` 91, `CH48110-l filter` 84, `CH48ll0-l filter` 17 |
| AM-3:install_filter | v5m | rec_crop | sans | lofi | `CH48110-1 fiter` 189, `CH48110-1 fliter` 12 |
| AM-3:install_filter | v6t | system | sans | lofi | `CH48110-1 filter` 194, `CH48110-1 flter` 7 |
| AM-3:refill | v4m | system | sans | lofi | `AeroshellW1o0Plus` 84, `AeroshellW1ooPlus` 64, `AeroshellWiooPlus` 27 |
| AM-3:refill | v4m | system | mono | lofi | `Aeroshell wloo Plus` 78, `AeroshellWiooPlus` 56, `Aeroshell WiooPlus` 18 |
| AM-3:refill | v4m | system | sans | hifi | `AeroshellW1ooPlus` 126, `AeroshellWiooPlus` 32, `AeroshellW100Plus` 25 |
| AM-3:refill | v4m | system | mono | hifi | `AeroshellWiooPlus` 77, `Aeroshell Wloo Plus` 65, `Aeroshell wloo Plus` 41 |
| AM-3:refill | v5m | system | mono | lofi | `Aeroshell Wl00 Plus` 171, `Aeroshell Wlo0 Plus` 24, `Aeroshell wl00 Plus` 4 |
| AM-3:refill | v5m | system | sans | hifi | `Aeroshell W100 Plus` 186, `Aeroshell Wl00 Plus` 15 |
| AM-3:refill | v5m | system | mono | hifi | `Aeroshell Wl00 Plus` 96, `Aeroshell wlo0 Plus` 36, `Aeroshell wl00 Plus` 27 |
| AM-3:refill | v5m | rec_crop | sans | lofi | `Aeroshell W10 Plus` 67, `Aeroshell W100 PIus` 67, `Aeroshell W100 Plus` 34 |
| AM-3:refill | v5m | rec_crop | mono | lofi | `Aeroshell Wi00 Plus` 115, `Aeroshell Wio0 Plus` 62, `Aeroshell WI00 Plus` 16 |
| WL-1:mm_water | v4m | system | mono | lofi | `Nuclease-free water` 127, `Nuclease-freewater` 66, `Nuclease-freewaten` 8 |
| WL-1:mm_water | v5m | rec_crop | mono | lofi | `Nuclease-free water` 185, `Nuclease-free Water` 16 |
| WL-1:mm_mix | v4m | system | sans | lofi | `2x qPCR Master Mix` 71, `2xqPCR Master Mix` 67, `2xqPCRMaster Mix` 48 |
| WL-1:mm_mix | v4m | system | mono | hifi | `2x qPCR Master Mix` 184, `2x qPcR Master Mix` 17 |
| WL-1:mm_mix | v4m | rec_crop | mono | lofi | `2x qPCR Master Mix ` 125, ` 2x qPCR Master Mix ` 64, `2X qPCR Master Mix ` 9 |
| WL-1:mm_mix | v5m | rec_crop | mono | lofi | `2x qPCR Master Mix` 175, `2x qPcR Master Mix` 26 |
| WL-1:mm_mix | v6t | system | mono | lofi | `2x qPCR Master Mix` 179, `2× qPCR Master Mix` 21, `2x× qPCR Master Mix` 1 |
| WL-1:mm_mix | v6t | system | mono | hifi | `2x qPCR Master Mix` 189, `2× qPCR Master Mix` 12 |
| WL-1:mm_primer_f | v4m | system | sans | lofi | `GAPDH-F10uM` 194, `GAPDH-F1OuM` 7 |
| WL-1:mm_primer_f | v4m | system | mono | lofi | `GAPDH-F1OuM` 112, `GAPDH-F10uM` 87, `GAPDH-F 10uM` 2 |
| WL-1:mm_primer_f | v4m | system | sans | hifi | `GAPDH-F10uM` 180, `GAPDH-F1OuM` 21 |
| WL-1:mm_primer_f | v4m | system | mono | hifi | `GAPDH-F1OuM` 149, `GAPDH-F 10uM` 27, `GAPDH-F10uM` 25 |
| WL-1:mm_primer_f | v5m | rec_crop | mono | lofi | `GAPDH-F 1OuM` 124, `GAPDH-F 10uM` 43, `GAPDH-F 1OUM` 30 |
| WL-1:mm_primer_f | v6t | system | sans | lofi | `GAPDH-F 10uM` 189, `GAPDH-F 10UM` 6, `GAPDH-F 10M` 4 |
| WL-1:mm_primer_f | v6t | system | sans | hifi | `GAPDH-F 10uM` 136, `GAPDH-F 1OuM` 65 |
| WL-1:mm_primer_f | v6t | system | mono | hifi | `GAPDH-F 10uM` 198, `GAPDH-F 10M` 3 |
| WL-1:mm_primer_f | v6t | rec_crop | sans | lofi | `GAPDH-F 10uM` 197, `GAPDH-F 1OuM` 4 |
| WL-1:mm_primer_f | v6t | rec_crop | mono | lofi | `GAPDH-F 10uM` 197, `GAPDH-F 10UM` 4 |
| WL-1:mm_primer_r | v4m | system | sans | lofi | `GAPDH-R10uM` 191, `GAPDH-R1OuM` 10 |
| WL-1:mm_primer_r | v4m | system | mono | lofi | `GAPDH-R1OuM` 171, `GAPDH-R 10uM` 17, `GAPDH-R10uM` 13 |
| WL-1:mm_primer_r | v4m | system | sans | hifi | `GAPDH-R10uM` 186, `GAPDH-R1OuM` 15 |
| WL-1:mm_primer_r | v4m | system | mono | hifi | `GAPDH-R1OuM` 154, `GAPDH-R10uM` 33, `GAPDH-R 10uM` 14 |
| WL-1:mm_primer_r | v5m | rec_crop | sans | lofi | `GAPDH-R 10uM` 139, `GAPDH-R 1OuM` 62 |
| WL-1:mm_primer_r | v5m | rec_crop | mono | lofi | `GAPDH-R 1OUM` 133, `GAPDH-R 1OuM` 67, `GAPDH-R 10uM` 1 |
| WL-1:mm_primer_r | v6t | system | sans | hifi | `GAPDH-R 10uM` 198, `GAPDH-R 10UM` 2, `GAPDH-R 1OuM` 1 |
| WL-1:mm_primer_r | v6t | rec_crop | sans | lofi | `GAPDH-R 1OuM` 197, `GAPDH-R 1OUM` 3, `GAPDH-R 10uM` 1 |
| WL-1:mm_primer_r | v6t | rec_crop | mono | lofi | `GAPDH-R 10uM` 177, `GAPDH-R 10UM` 24 |
| WL-2:t1 | v4m | system | mono | lofi | `Stock 1 mg/mL` 166, `Stock1mg/mL` 20, `Stock 1 mg/ml` 9 |
| WL-2:t1 | v4m | system | mono | hifi | `Stock 1 mg/mL` 168, `Stock 1 mg/ml` 27, `Stock1mg/ml` 3 |
| WL-2:t1 | v5m | rec_crop | mono | lofi | `Stock 1 mg/mL` 183, `Stock I mg/mL` 18 |
| WL-2:t2 | v5m | rec_crop | sans | lofi | `s1` 184, `S1` 17 |
| WL-2:t2 | v5m | rec_crop | mono | lofi | `s1` 181, `S1` 20 |
| WL-2:t2 | v6t | rec_crop | sans | lofi | `51` 196, `s1` 5 |
| WL-2:t2 | v6t | rec_crop | mono | lofi | `51` 160, `s1` 40, `1` 1 |
| WL-2:t3 | v4m | rec_crop | sans | lofi | `S2 ` 197, `s2 ` 4 |
| WL-2:t3 | v4m | rec_crop | mono | lofi | `S2 ` 134, `s2 ` 61, ` S2 ` 6 |
| WL-2:t3 | v5m | rec_crop | mono | lofi | `S2` 187, `52` 14 |
| WL-2:t3 | v6t | rec_crop | sans | lofi | `52` 179, `s2` 21, `2` 1 |
| WL-2:t3 | v6t | rec_crop | mono | lofi | `52` 112, `s2` 70, `S2` 19 |
| WL-3:wash | v5m | rec_crop | sans | lofi | `DPBS no Ca/Mg` 196, `DPBS no Cca/Mg` 5 |
| WL-3:neutralise | v4m | system | mono | lofi | `DMEM+10%FBS` 186, `DMEM+1O%FBS` 5, `DMEM + 10%FBS` 4 |
| WL-4:weigh1 | v4m | system | mono | lofi | `Sodium phosphate monobasic` 178, `Sodium phosphate monobasio` 19, `Sodium phosphatemonobasic` 4 |
| WL-4:weigh2 | v4m | system | sans | lofi | `Sodiumphosphatedibasic` 118, `Sodiumphosphate dibasic` 65, `Sodium phosphate dibasic` 13 |

### P7. Values, primary display style, pooled over the 15 cases, % [95 % CI]

Tesseract: each style's headline configuration (DejaVu digits `eng-adaptbin`, seven-segment `7seg-fitbin`), primary-style cells only. PP-OCR: `system`, no character whitelist.

Size: design.

| engine | strict SC | strict FA | fit SC, collisions | fit SC, others | fit FA | exact read, expected | dp loss, expected | no number, expected |
|---|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv4 mobile (proxy), system | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv5 mobile (LoFi family), system | 0.0 [0.0, 0.1] | 13.4 [12.6, 14.3] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.1] | 17.4 [16.4, 18.3] | 82.4 [81.4, 83.3] | 0.4 [0.2, 0.6] | 4.2 [3.8, 4.8] |
| PP-OCRv6 tiny (HiFi citation), system | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

Size: stream.

| engine | strict SC | strict FA | fit SC, collisions | fit SC, others | fit FA | exact read, expected | dp loss, expected | no number, expected |
|---|---|---|---|---|---|---|---|---|
| Tesseract 5.3.4, same cells | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| PP-OCRv4 mobile (proxy), system | 0.0 [0.0, 0.1] | 1.8 [1.4, 2.3] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.2] | 2.9 [2.4, 3.6] | 97.1 [96.4, 97.6] | 0.0 [0.0, 0.1] | 1.1 [0.8, 1.6] |
| PP-OCRv5 mobile (LoFi family), system | 0.0 [0.0, 0.1] | 12.9 [11.8, 14.1] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.2] | 13.9 [12.7, 15.2] | 86.1 [84.8, 87.3] | 0.0 [0.0, 0.1] | 1.0 [0.7, 1.5] |
| PP-OCRv6 tiny (HiFi citation), system | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

Value cells with any strict-parser false alarm or silent confirm above 1 % (PP-OCR):

| case | model | size | strict FA | strict SC | top reads of the expected value |
|---|---|---|---|---|---|
| temp_c 21 vs 31 | v5m | lofi | 2.0 | 0.0 | `2 1.0` 172, `21.0` 25, `2 10` 4 |
| temp_c 21 vs 31 | v5m | hifi | 4.5 | 0.0 | `2 1.0` 154, `21.0` 36, `2 10` 9 |
| seeding_volume_ml 1.6 vs 16 | v5m | hifi | 2.0 | 0.0 | `:.6` 103, `1.6` 90, `16` 4 |
| mass_g 10.7 vs 1.07 | v4m | stream | 26.9 | 0.0 | `10.70` 147, `18.70` 51, `10.78` 3 |
| mass_g 10.7 vs 1.07 | v5m | lofi | 100.0 | 0.0 | `10.10` 201 |
| mass_g 10.7 vs 1.07 | v5m | hifi | 100.0 | 0.0 | `10.10` 198, `10.30` 3 |
| mass_g 10.7 vs 1.07 | v5m | stream | 94.0 | 0.0 | `10.10` 189, `10.70` 12 |
| ph 7.4 vs 6.9 | v5m | lofi | 99.0 | 0.0 | `1.40` 199, `7.40` 2 |
| ph 7.4 vs 6.9 | v5m | hifi | 94.5 | 0.0 | `1.40` 190, `7.40` 11 |
| ph 7.4 vs 6.9 | v5m | stream | 99.5 | 0.0 | `1.40` 200, `7.40` 1 |

### S1. DB post-process sensitivity: `system` under four DB settings, clean, both fonts, % [95 % CI]

Short codes: `S1` / `S2` expected at the LoFi + HiFi design sizes (n per row in the column); other labels and silent confirm: the LoFi size (`supplement.json` det_post).

| model | DB setting (thresh / box_thresh / unclip) | n S1 / S2 | `exact` rejects S1 / S2 | `norm` rejects S1 / S2 | `exact` FA, other, LoFi | `norm` FA, other, LoFi | `aware` FA, other, LoFi | `lev1` SC, d = 1, LoFi | `norm` SC, d = 1, LoFi | any-wrong, other, LoFi | split boxes, other, LoFi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v5m | `paddlex_1.5` (0.3 / 0.6 / 1.5) | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 4.9 [4.4, 5.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 3.7 [3.3, 4.1] | 0.0 [0.0, 0.1] |
| v5m | `qengineering_1.6` (0.3 / 0.5 / 1.6) | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 4.1 [3.6, 4.6] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 2.6 [2.3, 2.9] | 0.0 [0.0, 0.1] |
| v5m | `avafly_2.0` (0.3 / 0.5 / 2.0) | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 4.7 [4.2, 5.3] | 0.1 [0.1, 0.3] | 0.1 [0.1, 0.3] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 2.7 [2.4, 3.0] | 0.0 [0.0, 0.1] |
| v5m | `v6tiny_yml_1.4` (0.2 / 0.4 / 1.4) | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 5.8 [5.2, 6.4] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 100.0 [99.9, 100.0] | 0.0 [0.0, 0.1] | 4.2 [3.8, 4.6] | 0.0 [0.0, 0.1] |
| v6t | `paddlex_1.5` (0.3 / 0.6 / 1.5) | 1608 | 0.1 [0.0, 0.5] | 0.1 [0.0, 0.5] | 0.7 [0.5, 0.9] | 0.5 [0.4, 0.7] | 0.3 [0.2, 0.5] | 99.8 [99.6, 99.9] | 0.0 [0.0, 0.1] | 0.4 [0.3, 0.5] | 0.0 [0.0, 0.1] |
| v6t | `qengineering_1.6` (0.3 / 0.5 / 1.6) | 1608 | 0.2 [0.1, 0.6] | 0.2 [0.1, 0.6] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.1] | 0.0 [0.0, 0.1] | 99.9 [99.7, 100.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| v6t | `avafly_2.0` (0.3 / 0.5 / 2.0) | 1608 | 15.2 [13.5, 17.0] | 15.2 [13.5, 17.0] | 0.2 [0.1, 0.4] | 0.2 [0.1, 0.4] | 0.2 [0.1, 0.4] | 89.6 [88.4, 90.7] | 0.0 [0.0, 0.1] | 1.1 [1.0, 1.4] | 0.0 [0.0, 0.1] |
| v6t | `v6tiny_yml_1.4` (0.2 / 0.4 / 1.4) | 1608 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 1.4 [1.1, 1.7] | 0.6 [0.4, 0.8] | 0.3 [0.2, 0.5] | 99.9 [99.7, 100.0] | 0.0 [0.0, 0.1] | 0.8 [0.6, 0.9] | 0.0 [0.0, 0.1] |

`paddlex_1.5` against the main run's reads of the same images: 0 of 27336 reads differ.

Top reads of `S1` / `S2` where a setting rejects them (`exact`):

| model | DB setting | label, size, font | top reads (count of n) |
|---|---|---|---|
| v6t | `paddlex_1.5` | S1, lofi, sans | `S1` 200, `51` 1 |
| v6t | `paddlex_1.5` | S2, lofi, sans | `S2` 200, `52` 1 |
| v6t | `qengineering_1.6` | S1, lofi, sans | `S1` 200, `51` 1 |
| v6t | `qengineering_1.6` | S2, lofi, sans | `S2` 199, `52` 2 |
| v6t | `qengineering_1.6` | S2, hifi, sans | `S2` 200, `52` 1 |
| v6t | `avafly_2.0` | S1, lofi, sans | `S1` 200, `51` 1 |
| v6t | `avafly_2.0` | S2, lofi, sans | `52` 121, `S2` 80 |
| v6t | `avafly_2.0` | S2, lofi, mono | `S2` 184, `52` 17 |
| v6t | `avafly_2.0` | S2, hifi, sans | `52` 101, `S2` 100 |
| v6t | `avafly_2.0` | S2, hifi, mono | `S2` 197, `52` 4 |

### S2. v6t at the HiFi rev-2 camera's sizes against the cycle-2 HiFi sizes, `system`, % [95 % CI]

Rev 2: OAK-FFC IMX378, 4056 px over 69 deg (16.84 px for a 2 mm label at 400 mm; HiFi stream 6.98 px). Cycle 2: Arducam IMX519, 4656 px over 66 deg (20.21 px; stream 7.39 px), from `ppocr.json` labels.pooled and values.pooled. Both fonts.

v6t, clean:

| quantity | HiFi design, rev 2 | HiFi design, cycle 2 | HiFi stream, rev 2 (69 deg) | stream, cycle 2 (66 deg) |
|---|---|---|---|---|
| any-wrong, other labels | 0.1 [0.0, 0.2] | 0.8 [0.6, 0.9] | 1.4 [1.2, 1.7] | 1.7 [1.5, 1.9] |
| any-wrong, short codes | 0.2 [0.1, 0.7] | 0.0 [0.0, 0.3] | 0.2 [0.0, 0.6] | 0.3 [0.1, 0.9] |
| `exact` FA, short codes | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] | 0.2 [0.1, 0.9] | 0.5 [0.2, 1.3] |
| `exact` FA, other labels | 0.1 [0.1, 0.2] | 1.4 [1.1, 1.7] | 1.5 [1.2, 1.9] | 1.6 [1.4, 2.0] |
| `norm` FA, short codes | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| `norm` FA, other labels | 0.0 [0.0, 0.1] | 0.2 [0.2, 0.4] | 1.1 [0.9, 1.4] | 0.9 [0.7, 1.1] |
| `aware` FA, other labels | 0.0 [0.0, 0.1] | 0.2 [0.1, 0.3] | 0.8 [0.6, 1.0] | 0.6 [0.4, 0.8] |
| `norm` SC, d = 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| `lev1` SC, d = 1 | 100.0 [99.9, 100.0] | 99.9 [99.7, 100.0] | 97.9 [97.3, 98.4] | 97.3 [96.6, 97.8] |
| `aware` SC, d = 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

v6t, defocus1:

| quantity | HiFi design, rev 2 | HiFi design, cycle 2 | HiFi stream, rev 2 (69 deg) | stream, cycle 2 (66 deg) |
|---|---|---|---|---|
| any-wrong, other labels | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 12.6 [12.0, 13.2] | 4.5 [4.1, 4.9] |
| any-wrong, short codes | 0.2 [0.1, 0.7] | 0.0 [0.0, 0.3] | 0.9 [0.5, 1.6] | 0.4 [0.2, 1.0] |
| `exact` FA, short codes | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] | 0.6 [0.3, 1.4] | 0.2 [0.1, 0.9] |
| `exact` FA, other labels | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 11.9 [11.1, 12.8] | 3.7 [3.3, 4.2] |
| `norm` FA, short codes | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] | 0.6 [0.3, 1.4] | 0.2 [0.1, 0.9] |
| `norm` FA, other labels | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 11.3 [10.5, 12.1] | 3.2 [2.8, 3.7] |
| `aware` FA, other labels | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.8 [0.6, 1.0] | 0.1 [0.1, 0.2] |
| `norm` SC, d = 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| `lev1` SC, d = 1 | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] | 92.9 [91.8, 93.8] | 96.1 [95.3, 96.8] |
| `aware` SC, d = 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

v6t values, primary style, clean, pooled over the 15 cases:

| quantity | HiFi design, rev 2 | design (LoFi + HiFi), cycle 2 | HiFi stream, rev 2 | stream, cycle 2 |
|---|---|---|---|---|
| `strict` SC | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| `strict` FA | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| `fit` SC | 20.0 [18.6, 21.5] | 20.0 [19.0, 21.0] | 20.0 [18.6, 21.5] | 20.0 [18.6, 21.5] |
| exact read, expected | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] |
| exact read, wrong display | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] | 100.0 [99.9, 100.0] |
