# Silent-confirm bench: lookalike labels and wrong instrument values

Cycle 2, item `silent-confirm-bench` (`cycles/c002/side_items.json`). The bench measures how often OCR plus a
tolerant matcher accepts the wrong thing as the expected one. There are two cases:

* a procedure's **lookalike label** (`GAPDH-F 10uM` in the `GAPDH-R 10uM` slot);
* a **wrong instrument value** (a pipette counter set to 8.45 uL instead of 84.5 uL).

The simulator does not model this today. In `assistant/sim/trace.py` a `wrong_object` error sets the read label to
the lookalike, and `assistant/engine.py` (line 172) alerts on any label that is not character for character the
expected one. The simulator therefore assumes an exact matcher fed by a perfect reader. This note measures what
happens to that assumption under four matchers, and what a designer pays in false alarms for each.

**What these numbers are.** They come from synthetic renders of the procedures' own strings, read by Tesseract 5.3.4.
The renders use ideal optics, flat targets and DejaVu fonts. They are the same renderer and pipelines as the B-14 bench
(`bench/README.md`). They show what the matchers do. They are not a measurement of a head camera or of the
designs' PP-OCR. See [Caveats](#caveats). The note was red-teamed in cycle 2 and corrected; the review and the
fixes are in `cycles/c002/silent-confirm-bench.md`.

## Results (full run, `BASE_SEED` 20261207, 2026-12-05)

* 1,474 cells, 219,474 renders, 341,646 Tesseract reads (the value curves were extended from 21 to 51 renders per
  case and height after review; [Runtime](#runtime)).
* Every label cell and every value cell at the design and stream sizes has n = 201 renders, with a Wilson 95 % interval.
  Every value-curve point pools at least 204 renders per outcome (4 cases x 51).
* Where a pair's LoFi size equals a fixed size (20.0 px for the five 2.0 mm labels at 400 mm), the two are the same
  images. Such a cell is marked `alias_of` and counted once in every all-sizes pool and total.
* Data: `bench/results/lookalike.json`, `bench/results/raw/lookalike.csv.gz` and `bench/results/lookalike.png`.
* In the tables, d = Levenshtein distance between the normalised strings.

### Headline

Pooled over the procedures' pairs (the derived AN3 variant excluded), clean renders, both fonts, per frame,
% [95 % CI]. Sources: `labels.by_edit_distance` and `labels.false_alarm_by_edit_distance`, keys
`d=<b> | <size> | clean`.

| matcher | silent confirm, d = 1, design | silent confirm, d = 1, stream | silent confirm, d >= 2, any size | false alarm, d = 1, design | false alarm, d = 1, stream | false alarm, d >= 3, all sizes |
|---|---|---|---|---|---|---|
| `exact` | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 (upper CI <= 0.9) | 16.5 [15.6, 17.5] | 22.9 [21.3, 24.4] | 1.6 [1.5, 1.8] |
| `norm` (O=0, I=l=1) | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 (upper CI <= 0.9) | 12.3 [11.4, 13.1] | 13.4 [12.2, 14.7] | 1.5 [1.4, 1.7] |
| `lev1` (<= 1 edit) | **94.9 [94.3, 95.4]** | **93.5 [92.6, 94.4]** | 0.0 (upper CI <= 0.9) | 0.1 [0.0, 0.2] | 1.7 [1.3, 2.3] | 0.14 [0.10, 0.20] |
| `aware` (closer to expected than to lookalike) | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 (upper CI <= 0.9) | 4.5 [4.0, 5.1] | 7.2 [6.3, 8.2] | 0.14 [0.10, 0.20] |

The d >= 2 column has one pair at d = 2 (`CH48110-1` / `CH48108-1`, 0 / 804 design and 0 / 402 stream frames) and 9
pairs at d 4-14. The false-alarm columns are pooled by the lookalike's edit distance for comparison with the rest of
the table, but false alarm is a property of how the **expected** string reads: the d = 1 pool is driven by the short
codes `S1` and `S2` (`exact` 79.4 % and 32.5 % at the design sizes), while the other five d = 1 expected labels are
0.0-3.7 % (`A3c`, finding 3).

Value checks, pooled over the 15 value cases, read with each display style's headline decoder
(`values.by_display_type`, `<style> | <config> | design | <group>`):

| parser | silent confirm, the 3 counter digit collisions as rendered (2 structural, 1 conditional) | silent confirm, the other 12 cases | false alarm |
|---|---|---|---|
| `strict` (one decimal number) | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| `fit` (digits only, decimal re-inserted) | **100.0 [99.7, 100.0]** | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

The two display styles give identical rows: DejaVu digits read with `eng-adaptbin`, and seven-segment read with
`7seg-fitbin`. The numbers above are for the design sizes; the stream rows are the same within their CIs.

* **Which steps collide (`B0`).** 422/42.2 and 84.5/8.45 collide on every Research plus model that can set them,
  since no single model sets both values (`structural`: WL-1:mm_water, mm_primer_f, mm_primer_r). 100/10 collides
  only on some model pairs (`conditional`: WL-2:t1, t2, t3): 7 of the 12 pairs, e.g. 100 uL on a 10-100 uL pipette
  and the wrong 10 uL on a 0.5-10 or 2-20 uL one (`100.0` / `10.00`), or 100 uL on a 100-1000 uL pipette and 10 uL
  on a 10-100 uL one (`0100` / `010.0`). On one 10-100 uL pipette set to either volume the strings are `100.0` /
  `010.0` and do not collide (manual 174967 p. 34 increments). The rendered case uses the smallest model for each
  volume (ASSUMED), which is a colliding pair.
* **The strict row assumes the separator is read.** The bench draws a `.`; the real counter marks the decimal place
  with a white separator and stacks the digits (finding 7). A strict parser on the real counter needs a separator
  detector, which was not benched. Without one it reads `084.5` as 845 and false-alarms on every correct volume, so a
  working design falls back to `fit` or to identifying the pipette model.

### Findings

1. **A one-edit tolerant matcher confirms the lookalike.** Seven of the 17 procedure pairs differ by one edit after
   normalisation, and so does the derived `AN3-5A` / `AN3-4A`. For these pairs `lev1` accepts the shown lookalike as
   the expected label in 94.9 % [94.3, 95.4] of frames at the design sizes and in 93.5 % [92.6, 94.4] at the 1920 px
   stream.
   * The design-size rate is 100.0 % [99.1, 100.0] at the LoFi size for P/N 5011625-1/-2, 2x qPCR/PCR, GAPDH-R/F,
     Stock 1/10 mg/mL, Trypsin 0.25/0.05 % and AN3-5A/4A. It is 94.5 % for S1/S2 and 72.6 % for S2/S3.
   * At the LoFi size (the only design size the degradations were rendered at), defocus (95.5 %) and JPEG 30
     (98.3 %) leave the rate at or above clean (95.3 %); smear 0.3 h lowers it to 75.7 %. At the stream size,
     defocus (54.5 %), smear (72.4 %) and JPEG 30 (77.3 %) lower it from 93.5 %, by spoiling the read (`A2`).
   * The rate is highest where the reader is best (px8 98.3 % because of the upscaling; 93.1-96.2 % at 12-20 px). A
     better OCR makes `lev1` worse, since it accepts a perfectly read lookalike by definition (test
     `test_gapdh_pair_distance_and_matchers`).
   * No pair at d >= 2 was ever confirmed: `CH48110-1` / `CH48108-1` (d 2) and the 9 pairs at d 4-14 had 0 / 201 in
     every cell, under every matcher and degradation.
2. **`exact`, `norm` and `aware` almost never confirm a lookalike.** Over every distinct label cell (all sizes, fonts
   and degradations, the px20 cells that repeat the LoFi images counted once; 86,832 lookalike frames), they accepted
   2, 6 and 12 frames respectively (`labels.overall`, `A0`).
   * The worst cells are 2 / 201 = 1.0 % [0.3, 3.6]: `Stock 10 mg/mL` read as `Stock 1 mg/mL` (Sans Mono, smear;
     LoFi size for all three matchers, and stream size for `norm` and `aware` through the case-folded read
     `Stock 1 mg/ml`), and, under `aware` only, `S3` read as `S2` (stream Sans Mono and px8 Sans, clean).
   * Folding (`norm`) adds few: 2 of its 6 frames are `S2` read as `Si`, which folds to the expected `S1` (WL-2:t2,
     px12 Sans and px16 Sans Mono, 1 / 201 each), and 2 are the case-folded Stock read. No pair differs only in a
     folded character, so no cell approaches 1 %. The folding risk the B-14 bench found for lot numbers (finding 1)
     does not arise in the current procedures.
3. **The price of strictness is false alarms on the right item, and they cluster in two places.** Pooled over all
   sizes (distinct cells, n 18,492), the false-alarm rates per frame for the d = 1 pairs are:

   | matcher | false alarm, d = 1 pairs, all sizes, clean |
   |---|---|
   | `exact` | 21.3 % [20.7, 21.9] |
   | `norm` | 13.5 % [13.0, 14.0] |
   | `aware` | 6.8 % [6.5, 7.2] |
   | `lev1` | 1.2 % [1.1, 1.4] |

   * **Short codes.** `S1` is read as `Sil`, `Sl` or `Sul`, and `S2` as `SZ` or `Sz`: Tesseract's single-line LSTM
     handles two-character strings poorly. `aware` rejects `S2` in 26.6 % [22.5, 31.1] of frames at the LoFi size.
   * **`q` read as `g`.** `2x qPCR` becomes `2x gPCR`. That read is one edit from `2x qPCR` and one from the lookalike
     `2x PCR`, a tie that `aware` rejects. It happens in 28.1 % [23.9, 32.7] of frames at the stream size and 1.5 % at
     LoFi.

   At d >= 3 the false-alarm rates fall to 1.6 % (`exact`), 1.5 % (`norm`) and 0.14 % (`lev1`, `aware`). The split
   by edit distance is incidental: false alarm follows the expected string. At the design sizes `exact` rejects
   `S1` in 79.4 % and `S2` in 32.5 % of frames, the other five d = 1 expected labels in 0.0-3.7 %, and the d = 14
   AM-2 label `NAS1149F0363P / AN3-5A` in 5.7 %. Pooled by the expected label's class (`A3c`), `exact` rejects the
   short codes in 55.9 % [53.5, 58.3] of design frames and the 15 longer labels in 0.6 % [0.5, 0.8].
4. **The frames are correlated through the cell (label x font x size), not frame to frame.** Under `lev1`, pooled
   over all pairs and sizes (distinct cells), the per-frame silent confirm is 38.3 % [37.9, 38.7] and the measured
   2-of-3 rate is 39.3 % [38.5, 40.1]; independent frames at the pooled rate predict 32.8 %, at each cell's own rate
   39.3 % (`A4`).
   * That 6-point gap comes from mixing d = 1 pairs (about 95 %) with d >= 2 pairs (0 %). Within d = 1, the bucket
     the proposed simulator keys on, a pooled rate **overstates** the 2-of-3 confirm. Design sizes: per frame
     94.9 %, 2-of-3 measured 96.9 % [96.0, 97.6], predicted 99.2 % from the pooled rate and 96.6 % from each cell's
     own rate. Stream: 93.5 %, 97.3 % [96.1, 98.2], 98.8 % and 97.3 %. The S2/S3 cells (65-77 % per cell at the
     design sizes) pull the pooled rate's prediction off; per-cell rates predict within 0.3 points.
   * The same holds for repeated wrong strings. The identical wrong string recurs in another frame of the same label
     in 9.6 % [8.3, 10.9] of cases when the lookalike is shown and 27.3 % [25.6, 29.0] when the expected label is
     shown (intervals with each triplet as a cluster). Independent frames with each cell's own distribution of wrong
     strings predict 9.6 % and 27.4 % (`A5`).
   * So, given the cell, frames behave as independent **in this renderer**, whose frames differ only in sub-pixel
     phase and 2 DN noise. Real consecutive frames share pose, blur and glare, so this is an upper bound on
     independence (Caveats). The B-14 finding 4 (failures are per string) is the same effect seen from the other
     side.
5. **No read is rare.** 395 of 158,388 distinct label images (0.25 %) gave no read (`labels.overall.noread_images`).
   They are almost all in one corner: `GAPDH-R 10uM` (192 / 201) and `GAPDH-F 10uM` (184 / 201) at 7.4 px in Sans
   Mono under defocus, 91.5-95.5 % no read.
6. **Values under a strict parser have no silent confirm at the procedures' sizes.**
   * Every headline cell gave 0 / 201 (upper CI 1.9 %) for all 15 cases, at both designs' sizes (24-72 px) and the
     stream (8.9-26.3 px). False alarms, missing numbers and decimal-point loss were also 0, except the seeding volume
     `1.6` read as DejaVu digits at the stream size: 0.5 % false alarm.
   * The procedures' wrong values are gross errors (x10, x0.1, x2, x0.5, 75 vs 150 ft-lb), not digit swaps. OCR noise at
     these sizes does not produce them.
   * For the 7 pipette steps this assumes the rendered `.` is read as the decimal point. The real counter draws no
     `.`: it marks the decimal place with a white separator (finding 7), so a strict reading needs a separator
     detector, which was not benched.
7. **The pipette counters are a silent confirm for any digits-only reader.** An Eppendorf Research plus counter
   shows four digits, with the decimal set by the model. The same four digits appear for (`B0`):
   * 84.5 uL on the 10-100 uL model and 8.45 uL on the 0.5-10 uL model (`084.5` / `08.45`). Structural: no other
     model can set either volume (manual 174967 p. 34 increments).
   * 422 uL and 42.2 uL (`0422` / `042.2`). Structural: every model that can set 422 shows `0422` and every model that
     can set 42.2 shows `042.2` (the 0.25-2.5 mL counter ASSUMED to read in uL).
   * 100 uL and 10 uL (`100.0` / `10.00`) only on some model pairs. ASSUMED by the bench's smallest-model rule: 100 uL
     on a 10-100 uL pipette and the wrong 10 uL on a 0.5-10 or 2-20 uL one. On one 10-100 uL pipette set to either
     volume the strings are `100.0` / `010.0`, which `fit` reads as 10.0, outside tolerance. 100 uL on a 100-1000 uL
     pipette (`0100`) does collide with 10 uL on a 10-100 uL one (`010.0`). 7 of the 12 model pairs collide.

   The `fit` parser confirms all three rendered wrong volumes in 100.0 % [98.1, 100.0] of frames in every headline
   cell (each style read with its headline decoder); it is 2.5-65 % when seven-segment is read by the English model,
   because that read is often wrong. The structural collisions are WL-1:mm_water, mm_primer_f and mm_primer_r; the
   conditional one is WL-2:t1, t2 and t3. In the procedures' `errors` lists, `wrong_value` errors sit on 4 of these 6
   steps: WL-1:mm_water and mm_primer_f (structural), WL-2:t1 and t3 (conditional). Only the separator position and
   the pipette model tell the two settings apart.
   * The counter's separator is a bar, not a dot, and the digits are stacked vertically (manual, below).
     Telling these apart is therefore a model-identification problem, not an OCR one.
   * Each model carries a published colour code: 0.5-10 uL medium gray, 10-100 uL yellow, 20-200 uL yellow, 30-300 uL
     orange, 100-1000 uL blue (Research plus manual 3123 900 013-05/2024-06, PDF p. 52, read in review). For both
     structural collisions the two models differ in colour (gray / yellow; blue / yellow or orange), so a design
     could read the colour as a model cue (not benched).
   * The same collision appears under the strict parser when the decimal point is lost. Seven-segment `042.2` read by
     the English model (a non-headline configuration) drops the dot and reads `422` in 20.4 % [15.4, 26.5] of stream
     frames, a silent confirm of the 10x wrong volume.
   * `1056` / `0528` is not a collision.
8. **Each display type has its own value curve** (`B2`). These are exact reads of the shown value, pooled over cases
   (51 renders per case and height: n 408 per point for the counter and OLED, 714 for seven-segment):
   * Counter (DejaVu digits, `eng-adaptbin`): 100 % from 6 to 64 px. OLED: 99.5 % [98.2, 99.9] at 6 px, 100 % from 8 px.
   * Seven-segment with the tessdata_ssd `7seg` model (`7seg-fitbin`): 65.3 % [61.7, 68.7] at 6 px and >= 99.6 % from
     8 to 64 px. At 6 px, 37.0 % of expected values parse to a wrong number and 23.2 % lose the decimal point.
   * Seven-segment read by the English model: 7-32 % at every height (`B4`, all 15 cases), which confirms B-14
     finding 5.
   * The `7seg` model needs its crop rescaled. With `adaptbin` instead of `fitbin` it falls to 86.1 % at 64 px (`B4`).

### Pairs and values over 1 %

Matchers 2-3 (`norm`, `lev1`), any cell. `norm` never exceeded 1 % in any cell; its maximum is 1.0 %
[0.3, 3.6], the Stock cell in finding 2. Every entry below is `lev1` (`labels.flagged`).

| pair | d | cells over 1 % | LoFi size | stream | worst condition |
|---|---|---|---|---|---|
| AM-1:install `P/N 5011625-1 wheel assy` / `-2` | 1 | 24 / 24 | 100.0 | 94.0 | 100 % in most cells |
| WL-1:mm_mix `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | 26 / 26 | 100.0 | 100.0 | |
| WL-1:mm_primer_r `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | 22 / 24 | 100.0 | 85.8 | |
| WL-2:t1 `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | 23 / 24 | 100.0 | 99.5 | |
| WL-2:t2 `S1` / `S2` | 1 | 26 / 26 | 94.5 | 91.0 | 100 % at stream, defocus |
| WL-2:t3 `S2` / `S3` | 1 | 26 / 26 | 72.6 | 89.1 | 100 % at stream, defocus |
| WL-3:trypsin `Trypsin-EDTA 0.25%` / `0.05%` | 1 | 25 / 26 | 100.0 | 95.3 | |
| AM-2 variant `AN3-5A` / `AN3-4A` (derived) | 1 | 25 / 26 | 100.0 | 100.0 | |

A pair has 26 cells: 2 fonts x 7 sizes clean, plus 2 fonts x 2 sizes x 3 degradations. Where the LoFi size is
20.0 px (5 pairs), the 2 clean px20 cells are the LoFi images again, so those pairs have 24 distinct cells. The LoFi
and stream columns give the clean `lev1` rate, both fonts pooled, in %.

Values over 1 % (`values.flagged`):
* **`fit` parser:** pipette 422/42.2, 84.5/8.45 and 100/10 are over 1 % in all 18 cells (3 sizes x 2 styles x
  3 decoder configs), and at 100 % in every headline cell (finding 7). 100/10 collides only on some pipette model
  pairs (`B0`).
* **`strict` parser:** 422/42.2 (stream) and 84.5/8.45 (LoFi and stream), only when seven-segment is read by the
  English model, at 2.5-20.4 % through decimal-point loss.
* **`mass_g 2.62 vs 26.2`:** 5.0 % [2.7, 8.9] under `fit`, when seven-segment is read by the English model. That is not
  a headline configuration.

## What this implies for the simulator

This section is suggested structure for B-29 (bench findings into the simulator's structure) and B-15 (bench to
model). `assistant/sim/model.yaml` and `perception.py` are not edited here.

Today, `perception.py` emits the lookalike string for a `wrong_object` event that reads. It emits the expected label
for a correct event, except for `association_err` and `MISREAD` after a failed vote. `engine.py` alerts on any
difference. That is the bench's `exact` row with a perfect reader. Its silent confirm of about 0 matches the bench
(<= 0.1 %). It misses two things: the false alarms a real reader causes on short codes, and the blindness the
moment a tolerant matcher is used. The simulated recalls (`eval/sim_lofi.json` and `eval/sim_hifi.json` `by_type`:
cycle 1, commit d520561, `wrong_object` LoFi 0.953, HiFi 0.957 and `wrong_value` LoFi 0.899, HiFi 0.934; cycle 2,
commit 73ba4fe, `wrong_object` LoFi 0.947, HiFi 0.934 and `wrong_value` LoFi 0.861, HiFi 0.922) are valid only for a
design whose label check is `exact`, `norm` or `aware` and whose value check reads the decimal position (point 4).

**1. Make the matcher a design parameter and the silent confirm a function of it.** Proposed keys, with values from
this bench (`derived: bench/results/lookalike.json, ...`):

```yaml
ai:
  policy:
    label_matcher: {v: exact, src: "design choice: exact | norm | lev1 | aware (bench/LOOKALIKE.md)"}
lookalike_ocr:                    # per frame; d = Levenshtein distance of the normalised strings, computed from the
                                  # procedure's own label and lookalike; size class from char_px (design) or the stream
  p_false_confirm:                # lookalike shown, read accepted as the expected label
    lev1:  {d1: {design: 0.949, stream: 0.935}, d2plus: 0.0}     # labels.by_edit_distance.lev1; d2plus: d=2 is ONE
                                  # pair (CH48110-1 / CH48108-1: 0 / 804 design, 0 / 402 stream, upper 95 % CI 0.5 % /
                                  # 0.9 %); d>=3 is 9 pairs (0 / 7,236 design, upper CI 0.05 %)
    exact: {d1: 0.0, d2plus: 0.0}                               # <= 0.001 (upper CI) at d1; 2 / 86,832 overall
    norm:  {d1: 0.0, d2plus: 0.0}                               # 6 / 86,832 overall
    aware: {d1: 0.001, d2plus: 0.0}                             # stream d1 0.1 [0.0, 0.3] %. ONLY for the step's
                                  # listed object.lookalike: any other wrong label one edit from the expected one is
                                  # accepted at the lev1 rate (aware cannot know about it)
  p_false_alarm:                  # expected shown, read rejected; keyed by the EXPECTED label's string class, not d
                                  # (labels.false_alarm_by_string_class; short_code = normalised length <= 2)
    exact: {short_code: {design: 0.559, stream: 0.506}, other: {design: 0.0065, stream: 0.070}}
    norm:  {short_code: {design: 0.410, stream: 0.174}, other: {design: 0.0065, stream: 0.067}}
    lev1:  {short_code: {design: 0.0025, stream: 0.058}, other: {design: 0.0001, stream: 0.0038}}
    aware: {short_code: {design: 0.140, stream: 0.111}, other: {design: 0.0026, stream: 0.0225}}
  rate_per_cell: true             # better: draw each benched label's own rate (labels.pairs[].cells, pair x font x
                                  # size); the class table is the fallback for a label the bench has not rendered
```

The class split replaces a d-keyed false alarm: at the design sizes `exact` rejects `S1` in 79.4 % and `S2` in
32.5 % of frames, the other d = 1 expected labels in 0.0-3.7 %, and the d = 14 AM-2 label in 5.7 % (finding 3). A
d-keyed constant (`exact` d1 design 0.165) would give `GAPDH-R 10uM` a 16.5 % false alarm (measured 0.0 %) and AM-2
0.7 % (measured 5.7 %). The `aware` `other | stream` rate is mostly `2x qPCR` read as `2x gPCR` (finding 3).

In `perception.py`, a `wrong_object` event that reads would emit the **expected** label (a silent confirm) with
probability `p_at_least(k, n, p_false_confirm[matcher][d][size])` and the lookalike otherwise. This applies only to
the text share of a confirmed read (`chan == 'text'`, i.e. `u >= p_at_least(k, n, pb)`): a barcode decode is exact,
so the barcode share still mismatches. With `lev1`, k 2 and the LoFi 5 text frames, `p_at_least(2, 5, 0.949)` is
about 1.0; even the weakest d = 1 cell (S2/S3, 65 % per frame) gives 0.95. Text verification then catches no d = 1
lookalike:
* Of the 7 one-edit steps, 5 carry a `wrong_object` error in the procedures: AM-1:install, WL-1:mm_mix,
  WL-1:mm_primer_r, WL-2:t1 and WL-2:t2. WL-2:t3 and WL-3:trypsin have none.
* WL-1:mm_mix has `barcode: true` and both designs declare `ai.channels.barcode`, so its barcode share still
  catches the wrong mix. The text-only loss is on AM-1:install, WL-1:mm_primer_r, WL-2:t1 and WL-2:t2.

A correct event can raise a false wrong-object alert only if one wrong string wins k votes. In this bench, given the
cell, the wrong strings repeat no more than independent frames would (`A5`: 73 % of repeated frames disagree on the
wrong string). That independence is a property of the renderer (sub-pixel phase and 2 DN noise only); real
consecutive frames share pose, blur and glare. Do not use the iid wrong-string spread to lower simulated false
alarms until B-52 measures repeat rates on a real camera; until then the per-frame `p_false_alarm` with a k-of-n
vote is the optimistic bound and a per-event draw (all frames wrong together) the pessimistic one.

**2. Use per-cell rates, not a pooled rate.** Once the rate is keyed by edit distance and size, a pooled rate
**overstates** the 2-of-3 confirm: within d = 1 at the design sizes, 99.2 % predicted from the pooled 94.9 %
against 96.9 % [96.0, 97.6] measured and 96.6 % from each cell's own rate; at the stream size 98.8 % against 97.3 %
[96.1, 98.2] and 97.3 % (finding 4, `A4`). The S2/S3 cells pull the pooled rate's prediction off. Over all pairs the
pooled rate understates 2-of-3 (32.8 % against 39.3 %), but only because it mixes d = 1 with d >= 2. The per-pair
tables (`A1`, and `labels.pairs[].cells[]` with `lofi_2of5_if_independent` and `hifi_2of6_if_independent`) are the
input; a cell is pair x font x size.

**3. `aware` against `lev1` is the trade-off a design has to declare.**

| matcher | silent confirm, d = 1, listed lookalike | false alarm, d = 1 pairs, all sizes |
|---|---|---|
| `aware` | 0.0-0.1 % | 6.8 % |
| `lev1` | 93-95 % | 1.2 % |
| `exact` | 0 | 21 % |

`aware` needs the step's lookalike list, which the procedures already carry as `object.lookalike`. It guards only
that list: a wrong object one edit from the expected label but not listed (another tube `S4`, `GAPDH-R 1uM`,
`P/N 5011625-3`) is accepted at the `lev1` rate, 93-95 % per frame. In the simulator `aware`'s rate applies only when
the substituted label is `object.lookalike` (`assistant/sim/trace.py` substitutes only that one today). Most of
`aware`'s false alarms come from S1/S2/S3 and from `2x qPCR`, so a design could also raise the label size or use a
format filter for two-character codes (ASSUMED: not benched).

**4. Value checks.** Two proposed keys:
* `ai.policy.value_parser: strict | fit`.
* A per-step `digit_collision` flag. Compute it from the (expected model, wrong model) pair of the pipette, not from
  the values alone: `bench/lookalike.py` `digit_collision` enumerates every Research plus model pair, and
  `values.cases[].digit_collision` stores the result (`B0`).

With `strict` and the headline decoders, `p_false_confirm` for values is 0 at the procedures' sizes (<= 0.019 per
cell). With `fit` it is 1.0 for WL-1:mm_water, mm_primer_f and mm_primer_r (structural), and for WL-2:t1-t3 only
when the wrong volume is set on a pipette model whose reading collides (7 of 12 model pairs; not when both volumes
are set on one 10-100 uL pipette). `wrong_value` errors exist on 4 of the 6 collision steps: WL-1:mm_water and
mm_primer_f (structural), WL-2:t1 and t3 (conditional). On those steps a wrong pipette volume should be invisible to
the text channel under `fit` unless the design reads the counter's separator or identifies the pipette model (its
colour code, finding 7).

`strict` is not free on a real counter: the Research plus draws no `.` (finding 7), so strict parsing needs a
separator detector, which neither design declares and this bench did not test. Without one, a strict parser reads
`084.5` as 845 and false-alarms on every correct volume. The simulated `wrong_value` recall (cycle 2: LoFi 0.861,
HiFi 0.922) is therefore valid only for a counter reader that locates the separator or identifies the pipette model; the
proposed default for `pipette_volume` is `value_parser: fit` until a design declares one. On HiFi, `torque_ftlb` and
`mass_g` steps are read by the connected-tool channel when the tool's range holds both the expected and the set value
(`perception.py` `tool_reads`; NorTronic 14.75-147.5 lbf ft), and the parser does not affect those reads. The bogus
values `perception.py` emits after a failed vote (x0.1, x10, x0.5, x2) were not seen at the procedures' sizes.

**5. A per-display-type value curve** (`values.curves_by_display_type`, table `B2`). These replace a single digit
curve:
* counter: flat at 100 % from 6 px; OLED: 99.5 % at 6 px, then 100 %;
* seven-segment: 65 % at 6 px, then >= 99.6 % from 8 px, with the `7seg` model and a crop rescaled to a 32 px cap
  height;
* English-model seven-segment: 7-32 %, with 51-71 % false alarms and <= 1.7 % silent confirms under `strict`
  (`B4`). A design reading an LCD with a general OCR model would mostly false-alarm, not silently confirm.

All of these are clean, ideal-optics curves with 51 renders per case and point (n 204 per outcome for the counter
and OLED, 357 for seven-segment; upper CI on a zero 1.8 % and 1.1 %), so they show the read rate, not rates well
below 1 %.

## Caveats

* **Synthetic and Tesseract.** The renders are flat, single-line and in DejaVu fonts, with ideal optics and 2 DN noise.
  The designs run PP-OCR, which this bench did not run. Real tube labels (often handwritten `S1`, `S2`), curved tubes,
  glare and label fonts are not covered. The `lev1` result does not depend on the reader: a better reader makes it
  worse. The false-alarm rates do depend on the reader; Tesseract's poor handling of two-character strings drives the
  short-code false alarms.
* **Sizes.** The design sizes use `calc.metrics.char_px` (average px/deg), which overstates the image-centre pixels
  1.13x at 66 deg (`bench/README.md`). The degradations are crossed with both fonts at the LoFi design size and the
  stream size only. The other sizes are clean.
* **Frame independence is the renderer's.** Renders of one cell differ only in sub-pixel phase and 2 DN noise. Real
  consecutive frames share pose, blur, glare and focus, so "frames are independent given the cell" (finding 4) is an
  upper bound on independence. Do not use the iid wrong-string spread to lower simulated false alarms until B-52
  measures repeat rates on a real camera.
* **Oracle cap height.** The `adapt` and `fitbin` pipelines rescale each crop with the renderer's true cap height.
  A deployed pipeline estimates it from the text-detector box, which this bench does not model; `7seg-fitbin`'s lead
  over `7seg-adaptbin` (99.3 % against 86.1 % at 64 px) depends on rescaling to exactly 32 px.
* **`aware` is measured against the listed lookalike only.** Any other wrong object within one edit of the expected
  label is accepted at the `lev1` rate (simulator point 3).
* **Displays.** These modelling choices are listed in the [displays table](#value-displays-and-parsers):
  * The counter is rendered horizontally with a `.`; the real Research plus counter stacks four digits vertically
    with a white separator bar (manual 3123 900 013-05/2024-06 p. 15). The strict parser's result for pipettes
    assumes the separator is read as a decimal point.
  * Which model each volume is set on is ASSUMED (the smallest that can set it); `B0` lists every model pair.
  * The OLED (NorTronic) and the Eppendorf drawing are light-on-dark; the bench renders dark-on-light (ASSUMED).
  * The temperature, tension, travel, seeding-volume and pH display types are ASSUMED.
  * Every case is also rendered in the other style, so another assumption can be read from the JSON without a rerun.
* **Conflict with B-14 finding 5.** That finding says pipette and torque displays "of that kind need a seven-segment
  recogniser". The vendor sources (scout 2; the Research plus manual read here) show mechanical counter wheels for
  pipettes and, unverified, OLEDs for the NorTronic. No source read confirms seven-segment glyphs for any value kind.
  For balances the only display found with digits is an optional additional LCD with 13 mm digits (Sartorius YRD03Z,
  a Cubis accessory; catalogue WL-0007-e150501 Ver. 05 | 2015, PDF p. 18). The same page lists the Cubis main display
  units as a colour TFT graphic display (YAC01MSA), a backlit liquid-crystal display (YAC01MSE) and a b/w graphic
  display (YAC01MSU), so seven-segment glyphs for mass are ASSUMED. HiFi reads mass from its Entris II over the tool
  channel anyway. This bench renders the pipettes and torque wrench as DejaVu digits.
* **Decoders not run.**
  * ssocr needs a system package (`apt-get install ssocr`); the scout's attempt to run an unpacked binary was refused.
  * tessdata_ssd `ssd.traineddata` was not rerun.
  * The headline value configuration was fixed from a 60-render pilot (seed 2), before the published run (pilot
    data not stored; not reproducible from the repo). All three configurations are in the JSON, so the choice can
    be audited.
* **Parsers.** `fit` is one model of a tolerant value check. Others, such as ignoring leading zeros or accepting x10
  rescaling, are not modelled.

## How to run

```
cd arglasses
python3 -m pytest -q bench/tests/test_lookalike.py      # 15 fast tests (about 3 s); skips the OCR ones without tesseract
python3 -m bench.lookalike                              # full run -> bench/results/lookalike.{json,png}, raw/lookalike.csv.gz
python3 -m bench.lookalike --quick                      # smoke run: 4 pairs, 3 value cases, n 6, temp dir, about 25 s
python3 -m bench.lookalike --analyse-only               # re-analyse raw/lookalike.csv.gz (seconds)
python3 -m bench.lookalike --report                     # the Markdown tables of this note, from the JSON
python3 -m bench.lookalike --checkpoint FILE            # append finished jobs to FILE; a rerun skips them
python3 -m bench.lookalike --extend                     # keep raw/lookalike.csv.gz, render only missing (cell, index)
```

The seven-segment model is downloaded into a new temp directory (never into the repo) and its sha256 is checked;
`--ssd-dir DIR` or `$LOOKALIKE_SSD_DIR` reuses a directory that already holds `7seg.traineddata`. Without network
the run continues with the English model only and says so in `meta.seven_segment_model`.

## Method

### Strings and sizes

* **Pairs (Part A).** Every step with `object.lookalike` in `assistant/procedures/*.yaml` (17), rendered verbatim,
  plus one derived variant: AM-2's expected label is `NAS1149F0363P / AN3-5A` and its lookalike is `AN3-4A`, so
  the verbatim pair differs by 14 edits; the variant compares the bolt callouts `AN3-5A` / `AN3-4A` alone (the pair
  the item spec names). The variant is excluded from every pooled number.
* **Values (Part B).** Every step `value` (19 steps, 15 distinct (kind, expected, wrong, tol, size) cases). WL-2's
  three steps have no `char_mm` / `dist_mm`, so they use `requirements.yaml` `reference.digit_char_mm` 3.5 mm at
  `digit_distance_mm` 300 mm, as the simulator does.
* **Design sizes.** `calc.metrics.char_px(params, char_mm, dist_mm)`: the angular size times `camera_ppd`
  (`res_h_px / hfov_deg`), which is what the simulator uses. LoFi: 4608 px over 66 deg = 69.8 px/deg
  (`data/sensing-compute-power.yaml#rpi-camera-module-3`); HiFi: 4656 px over 66 deg = 70.5 px/deg
  (`data/hifi-parts.yaml#arducam-b0371-imx519-af`). The two differ by 1.0 %. bench/README.md notes that
  `char_px` overstates the pixels at the image centre by 1.13x at 66 deg (f_px gives 17.7 px for 2 mm at 400 mm,
  `char_px` 20.0 px), so the design sizes are on the optimistic side.
* **Stream size.** A 1920 px wide stream of either camera (both 66 deg): f_px = 960 / tan(33 deg) = 1478 px,
  h = f_px x char_mm / dist_mm (bench/README.md, mapping section): 7.4 px for a 2 mm label at 400 mm, 17.2 px for a
  3.5 mm pipette digit at 300 mm.
* **Fixed sizes.** 8, 12, 16, 20 px for labels (n 201); 6, 8, 10, 12, 16, 24, 32, 48, 64 px for the value curves
  (n 51 per case and height). Where a design size equals a fixed size (2 mm labels at 400 mm on the LoFi camera are
  20.0 px; torque digits at the LoFi size are 24.0 px) the two are the same cell, not two measurements: the label
  cell at the repeated size is marked `alias_of` and counted once in every all-sizes pool and total, and a curve
  uses only the cell's first 51 renders, so every case weighs the same at every height.

### Rendering and degradations

`bench/render.render_text` unchanged (ink 30 / paper 225 DN, 2 DN noise, 4x supersampled optics, 100 % fill-factor
pixel, white margin max(h, 6) px, random sub-pixel phase). Fonts: DejaVu Sans and DejaVu Sans Mono for labels;
DejaVu Sans and the bench's drawn seven-segment LCD (`render.sevenseg_master`, square decimal dot) for values.
Degradations (labels): Gaussian defocus sigma 1.0 px, horizontal smear of 0.3 x the cap height, JPEG quality 30
(tables key them `lofi` and `stream`, the sizes they were rendered at). The
full factorial (31 strings x 7 sizes x 2 fonts x 4 conditions x 201) is 1,736 cells and about 350,000 OCR calls;
the run crosses the three degradations with both fonts at the LoFi design size and the stream size only (the HiFi
design size is within 1.1 % of the LoFi one; the fixed sizes are clean).

### Decoders

* **Labels.** Tesseract 5.3.4, `adapt-format` (bench/decode.py): crops with a cap height below 14 px are upscaled to
  32 px; `--oem 1 --psm 7 --dpi 300`, whitelist = the label alphabet (A-Z a-z 0-9, space, `/ - . % +`: every
  character in the 31 strings), English dictionaries off. tessdata_fast `eng.traineddata` (sha256 in the JSON).
* **Values.** Three configurations, every image read by each:
  * `eng-adaptbin`: the bench's instrument-digit pipeline (bench finding 5): upscale below 14 px, global Otsu
    threshold, whitelist `0123456789.`, English model;
  * `7seg-adaptbin`: the same with `7seg.traineddata` from Shreeshrii/tessdata_ssd (Apache-2.0; 11,435,044 B,
    sha256 7e170293...7291), which the scout found runs offline on the installed Tesseract;
  * `7seg-fitbin`: every crop rescaled to a 32 px cap height (area-averaged down, bicubic up), then Otsu.
  The headline configuration of each style was fixed before the published run from a 60-render pilot (seed 2; pilot
  data not stored, not reproducible from the repo): at
  a 71 px seven-segment digit, `7seg-adaptbin` read 0.68-0.70 and `7seg-fitbin` 1.00 (Tesseract is upset by very
  large glyphs as well as tiny ones); English read DejaVu digits at 1.00 either way. Headlines: DejaVu digits ->
  `eng-adaptbin`, seven-segment -> `7seg-fitbin`.
* **Not run.** ssocr (Ubuntu 2.23.1, GPL-3+) needs a system `apt-get install`; the scout's attempt to run an unpacked
  binary was refused by the session's permission classifier, so it is a follow-up. tessdata_ssd `ssd.traineddata`
  (the scout's pilot: 1 misread in 200, 8.91 read as 8.31) was not rerun.

### Matchers (labels)

Each read is checked against the **expected** label. `normalise(s)` = casefold, `|` -> 1, o -> 0, i and l -> 1, then
keep only `[0-9a-z]`. Because case folding comes first, O = o = 0 and I = i = l = L = 1.

| matcher | accepts a non-empty read when |
|---|---|
| `exact` | it equals the expected label after removing whitespace (case-sensitive; the bench's "read") |
| `norm` | normalise(read) == normalise(expected) |
| `lev1` | Levenshtein(normalise(read), normalise(expected)) <= 1 |
| `aware` | `lev1`, and the read is strictly closer to the expected label than to the step's known lookalike |

### Value displays and parsers

What each display shows is a modelling choice; the table gives the source or the assumption. Every value is also
rendered in the other style, so a different display assumption can be read from the JSON without a rerun.

| kind | display type (rendered as) | format | source / assumption |
|---|---|---|---|
| pipette_volume | mechanical counter (DejaVu Sans) | 4 digits, leading zeros, the decimal where the smallest Research plus model that can set the value puts it: 84.5 -> `084.5` (10-100 uL, 0.1 uL steps), 8.45 -> `08.45` (0.5-10 uL, 0.01 uL steps), 422 -> `0422`, 42.2 -> `042.2`, 100 -> `100.0`, 10 -> `10.00`, 1056 -> `1056`, 528 -> `0528` | Eppendorf Research plus operating manual (174967, https://www.eppendorf.com/product-media/doc/en/174967/Eppendorf_Liquid-Handling_Operating-manual_Research-plus_Eppendorf-Research-plus.pdf), PDF p. 15: "The volume is shown on the volume display. The decimal place is under the hyphen. Read the volume from top to bottom"; p. 34 increments per model. Manual 3123 900 013-05/2024-06 (https://www.eppendorf.com/product-media/doc/en/186591/Eppendorf_Liquid-Handling_Operating-manual_Research-plus_Eppendorf-Research-plus.pdf), PDF p. 15: "The four-digit counter shows the set volume. The white separator on the volume display marks the decimal place"; p. 52: increments and colour code per model. Sartorius Tacta "large, easy-to-read display with four digits" (search extract only, UNVERIFIED). ASSUMED: horizontal rendering with a `.` read as the decimal point (the real counter stacks the digits vertically and marks the decimal with a separator); which model each volume is set on (smallest; `B0` lists every pair); the 0.25-2.5 mL counter reads in uL |
| mass_g | LCD (seven-segment) | 2 decimals (`2.62`, `26.20`) | Sartorius catalogue WL-0007-e150501 Ver. 05 \| 2015 (Cubis), PDF p. 18: YRD03Z "Additional display, LCD, digit height 13 mm, backlit", an optional accessory; the Cubis main display units on the same page are colour TFT, backlit liquid-crystal and b/w graphic displays, and no line says seven-segment (re-read in review). ASSUMED: seven-segment glyphs; 0.01 g readability (tol 0.02 g) |
| ph | LCD (seven-segment) | 2 decimals | ASSUMED: no pH-meter datasheet found gives the display (scout 2) |
| torque_ftlb, torque_inlb | OLED (DejaVu Sans) | 1 decimal | Norbar NorTronic: "2 colour 0.95\" OLED displays" (search extract attributed to a third-party copy of the user manual, manuals.online/norbar/power-tools/nortronic/user-manual/139wf; www.norbar.com refused curl with 403), "4 digit resolution" (scout 2 search extract only); UNVERIFIED. ASSUMED: a proportional font, dark-on-light |
| temp_c, tension_lb, travel_deg, seeding_volume_ml | LCD (seven-segment) | 1 decimal | ASSUMED (not researched) |

Parsers: `strict` = the whitespace-free read must be one decimal number (`^(\d+\.?\d*|\.\d+)$`); `fit` = keep the
digits and put the decimal point where the expected display has it (counted from the right). `fit` is what a
pipeline does to survive decimal-point loss; it also accepts any wrong value whose digit string equals the expected
one. A value outcome is within tolerance when |parsed - expected| <= tol.

### Outcomes and statistics

Per pair, cell and matcher: **P(confirm | lookalike shown)**, a non-empty read of the rendered lookalike that the
matcher accepts as the expected label, the silent false confirm per frame; **P(reject | expected shown)**, a
non-empty read of the rendered expected label that the matcher rejects, a false alarm per frame; **P(no read)**,
an empty read. Per value case and cell: **silent confirm** (wrong value shown, parsed within tol of expected),
**false alarm** (expected shown, parsed outside tol), **no number**, **decimal-point loss** (the shown string has a
`.`, the read is non-empty without one). Every rate has n and a Wilson 95 % interval (`bench/stats.wilson`).

Repeat statistics: renders 3t, 3t+1, 3t+2 of a cell are a triplet, three frames of the same label (new sub-pixel
phase and noise, same everything else). Per cell: the share of triplets with >= 2 of 3 confirms, against 3p^2 - 2p^3
from the cell's own per-frame rate; and P(another frame of the triplet gives the identical wrong string | a frame
gave a wrong string), against sum p_w^2 / sum p_w from the cell's own distribution of wrong strings.

Seeds: every render's generator is seeded from (BASE_SEED 20261207, 'lookalike', the cell key (part, string, style,
condition, h), render index). A string shared by two pairs (`GAPDH-F 10uM` is the expected label of WL-1:mm_primer_f
and the lookalike of WL-1:mm_primer_r, both 2.0 mm at 400 mm) is the same images in both, and results do not depend
on the number of workers.

## Runtime

* **Collection.** 1,575 s (26 min) with 3 worker processes on a 4-CPU sandbox shared with other agents.
* **Analysis.** About 2 s; `--analyse-only` refits from the raw CSV.
* **Interrupted first attempt.** It ran at a load average of 12-15 and hit a 1 h limit at job 2,704 of 3,398, losing
  its data. The published run is the second, with `--checkpoint` resume added. A resumed quick run gives a raw CSV
  byte-identical to an uninterrupted one.
* **Curve extension (after review).** The value curves were raised from 21 to 51 renders per case and height with
  `--extend`: 512 jobs, 15,360 renders, 46,080 reads, 161 s on 3 workers. Seeds are per cell and render index, so the
  first 21 renders are the published ones (all 295,566 earlier rows are unchanged in the raw CSV) and renders 21-50
  are what a full rerun with n 51 would draw. `meta.runtime_s` records both parts.
* **Quick run.** `--quick` takes about 25 s.

## Tables

Generated by `python3 -m bench.lookalike --report` from `bench/results/lookalike.json`. Size names:

| name | meaning |
|---|---|
| `lofi`, `hifi` | the designs' full-frame sizes |
| `stream` | the 1920 px stream |
| `px8` ... `px20` | fixed sizes |
| `design` | `lofi` and `hifi` pooled |
| `all_sizes` | every size, an `alias_of` cell (a fixed size equal to the LoFi size) counted once |

### A0. Totals over distinct frames

| quantity | k / n | % [95 % CI] |
|---|---|---|
| silent confirm, `exact`, every non-alias cell of the procedures' pairs (all sizes, fonts, conditions) | 2 / 86832 | 0.0 [0.0, 0.0] |
| silent confirm, `norm`, every non-alias cell of the procedures' pairs (all sizes, fonts, conditions) | 6 / 86832 | 0.0 [0.0, 0.0] |
| silent confirm, `lev1`, every non-alias cell of the procedures' pairs (all sizes, fonts, conditions) | 30881 / 86832 | 35.6 [35.2, 35.9] |
| silent confirm, `aware`, every non-alias cell of the procedures' pairs (all sizes, fonts, conditions) | 12 / 86832 | 0.0 [0.0, 0.0] |
| no read, distinct label images | 395 / 158388 | 0.2 [0.2, 0.3] |

### A1. Silent confirm per pair (lookalike shown, read accepted as the expected label), % [95 % CI]

Clean renders, DejaVu Sans and Sans Mono pooled (n = 2 x 201 per row). d = Levenshtein distance between the normalised strings. A size marked '= lofi' has the same cap height as the LoFi size, so it repeats those images (an alias, left out of every all-sizes pool).

| pair | expected / lookalike | d (norm) | size | h px | exact | norm | lev1 | aware | P(reject \| expected) lev1 | aware | no read (lookalike) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 94.0 [91.3, 96.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.5 [98.2, 99.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px20 (= lofi) | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | lofi | 25.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | hifi | 25.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | stream | 9.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 1.0 [0.4, 2.5] | 1.0 [0.4, 2.5] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick | `NAS1149F0363P / AN3-5A` / `AN3-4A` | 14 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | lofi | 26.7 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | hifi | 26.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | stream | 9.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:install_filter | `CH48110-1 filter` / `CH48108-1 filter` | 2 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | lofi | 24.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | hifi | 24.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | stream | 8.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 0.2 [0.0, 1.4] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-3:refill | `Aeroshell W100 Plus` / `Aeroshell 100` | 5 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | lofi | 25.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | hifi | 25.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | stream | 9.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_water | `Nuclease-free water` / `TE buffer` | 13 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | lofi | 25.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 1.5 [0.7, 3.2] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | hifi | 25.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 6.0 [4.0, 8.7] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | stream | 9.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 28.1 [23.9, 32.7] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.8 [98.6, 100.0] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 22.1 [18.4, 26.5] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 12.9 [10.0, 16.6] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 5.0 [3.2, 7.6] | 0.0 [0.0, 0.9] |
| WL-1:mm_mix | `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.5 [0.1, 1.8] | 0.5 [0.1, 1.8] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.5 [0.1, 1.8] | 0.5 [0.1, 1.8] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | px20 (= lofi) | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 85.8 [82.1, 88.9] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 0.2 [0.0, 1.4] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 97.5 [95.5, 98.6] | 0.0 [0.0, 0.9] | 1.0 [0.4, 2.5] | 1.0 [0.4, 2.5] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px20 (= lofi) | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 5.0 [3.2, 7.6] | 5.0 [3.2, 7.6] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 1.2 [0.5, 2.9] | 1.2 [0.5, 2.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px20 (= lofi) | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.5 [98.2, 99.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.8 [98.6, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px20 (= lofi) | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | lofi | 30.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 94.5 [91.9, 96.4] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 0.5 [0.1, 1.8] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | hifi | 30.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 95.3 [92.7, 97.0] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 1.0 [0.4, 2.5] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | stream | 11.1 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 91.0 [87.9, 93.5] | 0.0 [0.0, 0.9] | 5.7 [3.8, 8.4] | 9.5 [7.0, 12.7] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.8 [98.6, 100.0] | 0.0 [0.0, 0.9] | 1.0 [0.4, 2.5] | 1.2 [0.5, 2.9] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 91.3 [88.1, 93.7] | 0.2 [0.0, 1.4] | 5.5 [3.6, 8.1] | 11.4 [8.7, 14.9] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 89.6 [86.2, 92.2] | 0.2 [0.0, 1.4] | 5.7 [3.8, 8.4] | 6.5 [4.5, 9.3] | 0.0 [0.0, 0.9] |
| WL-2:t2 | `S1` / `S2` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 74.9 [70.4, 78.9] | 0.0 [0.0, 0.9] | 15.2 [12.0, 19.0] | 21.1 [17.4, 25.4] | 0.0 [0.0, 0.9] |
| WL-2:t3 | `S2` / `S3` | 1 | lofi | 30.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 72.6 [68.1, 76.8] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 26.6 [22.5, 31.1] | 0.0 [0.0, 0.9] |
| WL-2:t3 | `S2` / `S3` | 1 | hifi | 30.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 65.9 [61.2, 70.4] | 0.0 [0.0, 0.9] | 0.5 [0.1, 1.8] | 27.9 [23.7, 32.4] | 0.0 [0.0, 0.9] |
| WL-2:t3 | `S2` / `S3` | 1 | stream | 11.1 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 89.1 [85.6, 91.7] | 0.7 [0.3, 2.2] | 6.0 [4.0, 8.7] | 12.7 [9.8, 16.3] | 0.2 [0.0, 1.4] |
| WL-2:t3 | `S2` / `S3` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 96.3 [93.9, 97.7] | 0.5 [0.1, 1.8] | 0.2 [0.0, 1.4] | 0.5 [0.1, 1.8] | 0.2 [0.0, 1.4] |
| WL-2:t3 | `S2` / `S3` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 81.8 [77.8, 85.3] | 0.2 [0.0, 1.4] | 3.2 [1.9, 5.5] | 13.4 [10.4, 17.1] | 0.7 [0.3, 2.2] |
| WL-2:t3 | `S2` / `S3` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 80.3 [76.2, 83.9] | 0.0 [0.0, 0.9] | 1.7 [0.8, 3.6] | 48.3 [43.4, 53.1] | 0.0 [0.0, 0.9] |
| WL-2:t3 | `S2` / `S3` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 76.6 [72.2, 80.5] | 0.0 [0.0, 0.9] | 10.0 [7.4, 13.3] | 56.2 [51.3, 61.0] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | lofi | 22.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | hifi | 22.5 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | stream | 8.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:wash | `DPBS no Ca/Mg` / `DPBS with Ca/Mg` | 4 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | lofi | 22.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | hifi | 22.5 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | stream | 8.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 95.3 [92.7, 97.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 95.5 [93.0, 97.1] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:trypsin | `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | lofi | 22.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 0.2 [0.0, 1.4] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | hifi | 22.5 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | stream | 8.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-3:neutralise | `DMEM + 10% FBS` / `DMEM serum-free` | 8 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | lofi | 26.7 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | hifi | 26.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | stream | 9.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh1 | `Sodium phosphate monobasic` / `Sodium phosphate dibasic` | 4 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | lofi | 26.7 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | hifi | 26.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | stream | 9.9 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-4:weigh2 | `Sodium phosphate dibasic` / `Sodium phosphate monobasic` | 4 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | lofi | 25.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | hifi | 25.3 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | stream | 9.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 92.5 [89.5, 94.7] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 2.0 [1.0, 3.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-2:fastener_pick:variant | `AN3-5A` / `AN3-4A` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |

### A2. Degradations (pairs pooled by normalised edit distance; both fonts)

The degradations were rendered at the LoFi design size and the stream size only, so each row compares like with like (`lofi` = the LoFi size alone, not LoFi + HiFi).

| matcher | d | size | clean | defocus 1 px | smear 0.3 h | JPEG 30 |
|---|---|---|---|---|---|---|
| exact | 1 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| exact | 1 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| exact | 2 | lofi | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | >=3 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| exact | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| norm | 1 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| norm | 1 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| norm | 2 | lofi | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | >=3 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| norm | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lev1 | 1 | lofi | 95.3 [94.5, 96.0] | 95.5 [94.7, 96.2] | 75.7 [74.1, 77.2] | 98.3 [97.7, 98.7] |
| lev1 | 1 | stream | 93.5 [92.6, 94.4] | 54.5 [52.7, 56.4] | 72.4 [70.7, 74.0] | 77.3 [75.7, 78.8] |
| lev1 | 2 | lofi | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | >=3 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lev1 | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| aware | 1 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| aware | 1 | stream | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| aware | 2 | lofi | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | >=3 | lofi | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| aware | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

### A3. Pooled by edit distance, clean, per size class

| matcher | d | design | stream | px8 | px12 | px16 | px20 |
|---|---|---|---|---|---|---|---|
| exact | 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| exact | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | >=3 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| norm | 1 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| norm | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | >=3 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lev1 | 1 | 94.9 [94.3, 95.4] | 93.5 [92.6, 94.4] | 98.3 [97.7, 98.7] | 96.2 [95.4, 96.8] | 95.7 [94.9, 96.4] | 93.1 [92.1, 94.0] |
| lev1 | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | >=3 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| aware | 1 | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| aware | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | >=3 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

### A3b. False alarm (expected label shown, read rejected), pooled by edit distance, clean

| matcher | d | design | stream | px8 | px12 | px16 | px20 |
|---|---|---|---|---|---|---|---|
| exact | 1 | 16.5 [15.6, 17.5] | 22.9 [21.3, 24.4] | 20.1 [18.7, 21.7] | 17.4 [16.1, 18.9] | 23.2 [21.6, 24.8] | 23.6 [22.0, 25.2] |
| exact | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.7 [0.3, 2.2] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | >=3 | 0.7 [0.5, 0.9] | 5.1 [4.4, 5.9] | 4.5 [3.9, 5.3] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| norm | 1 | 12.3 [11.4, 13.1] | 13.4 [12.2, 14.7] | 5.6 [4.8, 6.5] | 7.8 [6.8, 8.8] | 19.9 [18.4, 21.4] | 17.6 [16.3, 19.1] |
| norm | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.7 [0.3, 2.2] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | >=3 | 0.7 [0.5, 0.9] | 4.6 [4.0, 5.4] | 4.3 [3.7, 5.0] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| lev1 | 1 | 0.1 [0.0, 0.2] | 1.7 [1.3, 2.3] | 0.4 [0.2, 0.7] | 1.2 [0.9, 1.7] | 1.1 [0.7, 1.5] | 3.6 [3.0, 4.3] |
| lev1 | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | >=3 | 0.0 [0.0, 0.1] | 0.6 [0.4, 0.9] | 0.3 [0.2, 0.6] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| aware | 1 | 4.5 [4.0, 5.1] | 7.2 [6.3, 8.2] | 3.6 [2.9, 4.3] | 5.4 [4.6, 6.3] | 8.5 [7.6, 9.6] | 11.1 [9.9, 12.3] |
| aware | 2 | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | >=3 | 0.0 [0.0, 0.1] | 0.6 [0.4, 0.9] | 0.3 [0.2, 0.6] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |

### A3c. False alarm by the expected label's string class, clean

`short_code` = normalised length <= 2 (`S1`, `S2`); `other` = the 15 longer expected labels. False alarm follows how the expected string reads, not the lookalike's edit distance.

| matcher | class | design | stream | all sizes |
|---|---|---|---|---|
| exact | short_code | 55.9 [53.5, 58.3] | 50.6 [47.2, 54.1] | 61.1 [59.8, 62.3] |
| exact | other | 0.6 [0.5, 0.8] | 7.0 [6.4, 7.7] | 2.3 [2.1, 2.4] |
| norm | short_code | 41.0 [38.7, 43.5] | 17.4 [14.9, 20.2] | 35.8 [34.5, 37.0] |
| norm | other | 0.6 [0.5, 0.8] | 6.7 [6.1, 7.4] | 2.1 [2.0, 2.3] |
| lev1 | short_code | 0.2 [0.1, 0.6] | 5.8 [4.4, 7.7] | 3.9 [3.5, 4.5] |
| lev1 | other | 0.0 [0.0, 0.0] | 0.4 [0.3, 0.6] | 0.1 [0.1, 0.1] |
| aware | short_code | 14.0 [12.4, 15.8] | 11.1 [9.1, 13.4] | 16.9 [16.0, 17.9] |
| aware | other | 0.3 [0.2, 0.4] | 2.3 [1.9, 2.7] | 0.9 [0.8, 1.0] |

### A4. Correlated frames (clean, pairs pooled)

'all' pools every pair; 'd=1' only the one-edit pairs. A cell = pair x font x size.

| matcher | pairs | size | per frame | 2 of 3 measured | 2 of 3 from pooled rate | 2 of 3 from per-cell rates |
|---|---|---|---|---|---|---|
| norm | all | px12 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| norm | all | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 | 0.0 |
| norm | d=1 | px12 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.4] | 0.0 | 0.0 |
| norm | d=1 | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 | 0.0 |
| lev1 | all | design | 39.1 [38.3, 39.9] | 39.9 [38.5, 41.3] | 33.9 | 39.8 |
| lev1 | all | stream | 38.5 [37.4, 39.7] | 40.1 [38.1, 42.1] | 33.1 | 40.1 |
| lev1 | all | px8 | 40.5 [39.3, 41.6] | 41.1 [39.1, 43.1] | 35.9 | 41.1 |
| lev1 | all | px12 | 39.6 [38.4, 40.8] | 40.5 [38.5, 42.5] | 34.6 | 40.5 |
| lev1 | all | all_sizes | 38.3 [37.9, 38.7] | 39.3 [38.5, 40.1] | 32.8 | 39.3 |
| lev1 | d=1 | design | 94.9 [94.3, 95.4] | 96.9 [96.0, 97.6] | 99.2 | 96.6 |
| lev1 | d=1 | stream | 93.5 [92.6, 94.4] | 97.3 [96.1, 98.2] | 98.8 | 97.3 |
| lev1 | d=1 | px8 | 98.3 [97.7, 98.7] | 99.8 [99.2, 99.9] | 99.9 | 99.7 |
| lev1 | d=1 | px12 | 96.2 [95.4, 96.8] | 98.3 [97.2, 98.9] | 99.6 | 98.4 |
| lev1 | d=1 | all_sizes | 94.9 [94.6, 95.2] | 97.4 [97.0, 97.8] | 99.2 | 97.3 |
| aware | all | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | all | px8 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | all | px12 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | all | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 | 0.0 |
| aware | d=1 | stream | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.4] | 0.0 | 0.0 |
| aware | d=1 | px8 | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.4] | 0.0 | 0.0 |
| aware | d=1 | px12 | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.4] | 0.0 | 0.0 |
| aware | d=1 | all_sizes | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 | 0.0 |

### A5. Repeat of a wrong read across frames (clean, pairs pooled, both fonts)

The interval treats each triplet as a cluster (its ordered frame pairs are not independent).

| label shown | size | triplets | P(identical wrong string in another frame \| one frame wrong) | if frames were independent |
|---|---|---|---|---|
| expected | all_sizes | 2230 | 27.3 [25.6, 29.0] | 27.4 |
| expected | design | 517 | 26.4 [23.4, 29.4] | 26.5 |
| expected | px12 | 244 | 32.7 [27.3, 38.2] | 31.0 |
| expected | px8 | 408 | 45.0 [40.4, 49.6] | 45.1 |
| expected | stream | 517 | 27.9 [24.1, 31.7] | 28.7 |
| lookalike | all_sizes | 1568 | 9.6 [8.3, 10.9] | 9.6 |
| lookalike | design | 438 | 10.8 [8.1, 13.6] | 9.7 |
| lookalike | px12 | 141 | 1.7 [0.0, 3.6] | 1.9 |
| lookalike | px8 | 159 | 7.2 [2.9, 11.5] | 6.5 |
| lookalike | stream | 322 | 8.0 [5.2, 10.7] | 9.2 |

### B0. Digit collisions (a digits-only reader takes the wrong value for the expected one)

Over every pair of Research plus models that can set the two volumes (manual 174967 p. 34; 0.25-2.5 mL counter ASSUMED to read in uL): structural = every pair collides, conditional = some do.

| case | steps | rendered strings | collide as rendered | class | model pairs that collide |
|---|---|---|---|---|---|
| pipette_volume 422 vs 42.2 | WL-1:mm_water | `0422` / `042.2` | yes | structural | 6 of 6: `0422` (100-1000) / `042.2` (10-100); `0422` (100-1000) / `042.2` (20-200); `0422` (100-1000) / `042.2` (30-300); `0422` (250-2500) / `042.2` (10-100); `0422` (250-2500) / `042.2` (20-200); `0422` (250-2500) / `042.2` (30-300) |
| pipette_volume 84.5 vs 8.45 | WL-1:mm_primer_f, WL-1:mm_primer_r | `084.5` / `08.45` | yes | structural | 1 of 1: `084.5` (10-100) / `08.45` (0.5-10) |
| pipette_volume 100 vs 10 | WL-2:t1, WL-2:t2, WL-2:t3 | `100.0` / `10.00` | yes | conditional | 7 of 12: `100.0` (10-100) / `10.00` (0.5-10); `100.0` (10-100) / `10.00` (2-20); `100.0` (20-200) / `10.00` (0.5-10); `100.0` (20-200) / `10.00` (2-20); `100.0` (30-300) / `10.00` (0.5-10); `100.0` (30-300) / `10.00` (2-20); `0100` (100-1000) / `010.0` (10-100) |

### B1. Values at the design and stream sizes (headline config per style)

| case | shown expected / wrong | style | size | h px | config | silent strict | silent fit | false alarm strict | no number (wrong) strict | dp loss (wrong) | exact read (expected) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | sans (primary) | lofi | 24.0 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | lcd7 | lofi | 24.0 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | sans (primary) | hifi | 24.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | lcd7 | hifi | 24.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | sans (primary) | stream | 8.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 150 vs 75 | `150.0` / `75.0` | lcd7 | stream | 8.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | sans (primary) | lofi | 24.0 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | lcd7 | lofi | 24.0 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | sans (primary) | hifi | 24.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | lcd7 | hifi | 24.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | sans (primary) | stream | 8.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 40 vs 150 | `40.0` / `150.0` | lcd7 | stream | 8.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | sans (primary) | lofi | 24.0 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | lcd7 | lofi | 24.0 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | sans (primary) | hifi | 24.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | lcd7 | hifi | 24.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | sans (primary) | stream | 8.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_inlb 25 vs 50 | `25.0` / `50.0` | lcd7 | stream | 8.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | sans (primary) | lofi | 26.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | lcd7 | lofi | 26.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | sans (primary) | hifi | 26.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | lcd7 | hifi | 26.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | sans (primary) | stream | 9.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| torque_ftlb 18 vs 30 | `18.0` / `30.0` | lcd7 | stream | 9.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | sans | lofi | 40.0 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | lcd7 (primary) | lofi | 40.0 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | sans | hifi | 40.4 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | lcd7 (primary) | hifi | 40.4 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | sans | stream | 14.8 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| temp_c 21 vs 31 | `21.0` / `31.0` | lcd7 (primary) | stream | 14.8 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | sans | lofi | 26.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | lcd7 (primary) | lofi | 26.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | sans | hifi | 26.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | lcd7 (primary) | hifi | 26.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | sans | stream | 9.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| tension_lb 80 vs 60 | `80.0` / `60.0` | lcd7 (primary) | stream | 9.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | sans | lofi | 26.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | lcd7 (primary) | lofi | 26.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | sans | hifi | 26.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | lcd7 (primary) | hifi | 26.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | sans | stream | 9.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| travel_deg 15 vs 12 | `15.0` / `12.0` | lcd7 (primary) | stream | 9.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | sans (primary) | lofi | 46.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | lcd7 | lofi | 46.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | sans (primary) | hifi | 47.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | lcd7 | hifi | 47.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | sans (primary) | stream | 17.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 422 vs 42.2 | `0422` / `042.2` | lcd7 | stream | 17.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | sans (primary) | lofi | 46.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | lcd7 | lofi | 46.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | sans (primary) | hifi | 47.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | lcd7 | hifi | 47.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | sans (primary) | stream | 17.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 1056 vs 528 | `1056` / `0528` | lcd7 | stream | 17.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | - | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | sans (primary) | lofi | 46.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | lcd7 | lofi | 46.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | sans (primary) | hifi | 47.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | lcd7 | hifi | 47.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | sans (primary) | stream | 17.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 84.5 vs 8.45 | `084.5` / `08.45` | lcd7 | stream | 17.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | sans (primary) | lofi | 46.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | lcd7 | lofi | 46.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | sans (primary) | hifi | 47.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | lcd7 | hifi | 47.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | sans (primary) | stream | 17.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| pipette_volume 100 vs 10 | `100.0` / `10.00` | lcd7 | stream | 17.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | sans | lofi | 45.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | lcd7 (primary) | lofi | 45.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | sans | hifi | 46.2 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | lcd7 (primary) | hifi | 46.2 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | sans | stream | 16.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 99.5 [97.2, 99.9] |
| seeding_volume_ml 1.6 vs 16 | `1.6` / `16.0` | lcd7 (primary) | stream | 16.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | sans | lofi | 71.1 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | lcd7 (primary) | lofi | 71.1 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | sans | hifi | 71.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | lcd7 (primary) | hifi | 71.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | sans | stream | 26.3 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 2.62 vs 26.2 | `2.62` / `26.20` | lcd7 (primary) | stream | 26.3 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | sans | lofi | 71.1 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | lcd7 (primary) | lofi | 71.1 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | sans | hifi | 71.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | lcd7 (primary) | hifi | 71.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | sans | stream | 26.3 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| mass_g 10.7 vs 1.07 | `10.70` / `1.07` | lcd7 (primary) | stream | 26.3 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | sans | lofi | 53.3 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | lcd7 (primary) | lofi | 53.3 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | sans | hifi | 53.9 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | lcd7 (primary) | hifi | 53.9 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | sans | stream | 19.7 | eng-adaptbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |
| ph 7.4 vs 6.9 | `7.40` / `6.90` | lcd7 (primary) | stream | 19.7 | 7seg-fitbin | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] |

### B2. Per-display-type curves (each type's cases in its rendered style, headline config)

| display type (style, config, cases) | h px | exact read | dp loss | silent strict | silent fit | false alarm strict | false alarm fit | no number (expected) strict |
|---|---|---|---|---|---|---|---|---|
| counter (sans, eng-adaptbin, 4) | 6 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 8 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 10 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 12 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 16 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 24 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 32 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 48 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| counter (sans, eng-adaptbin, 4) | 64 | 100.0 [99.1, 100.0] | 0.0 [0.0, 1.5] | 0.0 [0.0, 1.8] | 75.0 [68.6, 80.4] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 6 | 65.3 [61.7, 68.7] | 23.2 [20.3, 26.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 37.0 [32.1, 42.1] | 18.5 [14.8, 22.8] | 2.8 [1.5, 5.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 8 | 99.6 [98.8, 99.9] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.3 [0.0, 1.6] | 0.3 [0.0, 1.6] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 10 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 12 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 16 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 24 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 32 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 48 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 64 | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] | 0.0 [0.0, 1.1] |
| oled (sans, eng-adaptbin, 4) | 6 | 99.5 [98.2, 99.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.5 [0.1, 2.7] | 0.5 [0.1, 2.7] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 8 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 10 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 12 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 16 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 24 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 32 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 48 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |
| oled (sans, eng-adaptbin, 4) | 64 | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] | 0.0 [0.0, 1.8] |

### B3. Headline cells pooled per display style, size class and digit collision

| style / config / size / cases | cells | silent strict | silent fit | false alarm strict | false alarm fit | no number (wrong) strict | dp loss |
|---|---|---|---|---|---|---|---|
| lcd7 / 7seg-fitbin / design / all | 30 | 0.0 [0.0, 0.1] | 20.0 [19.0, 21.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| lcd7 / 7seg-fitbin / design / digit_collision | 6 | 0.0 [0.0, 0.3] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.2] |
| lcd7 / 7seg-fitbin / design / digit_collision_conditional | 2 | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin / design / digit_collision_structural | 4 | 0.0 [0.0, 0.5] | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.3] |
| lcd7 / 7seg-fitbin / design / no_digit_collision | 24 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| lcd7 / 7seg-fitbin / stream / all | 15 | 0.0 [0.0, 0.1] | 20.0 [18.6, 21.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lcd7 / 7seg-fitbin / stream / digit_collision | 3 | 0.0 [0.0, 0.6] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.4] |
| lcd7 / 7seg-fitbin / stream / digit_collision_conditional | 1 | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 0.9] |
| lcd7 / 7seg-fitbin / stream / digit_collision_structural | 2 | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.6] |
| lcd7 / 7seg-fitbin / stream / no_digit_collision | 12 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| sans / eng-adaptbin / design / all | 30 | 0.0 [0.0, 0.1] | 20.0 [19.0, 21.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| sans / eng-adaptbin / design / digit_collision | 6 | 0.0 [0.0, 0.3] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.2] |
| sans / eng-adaptbin / design / digit_collision_conditional | 2 | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin / design / digit_collision_structural | 4 | 0.0 [0.0, 0.5] | 100.0 [99.5, 100.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.3] |
| sans / eng-adaptbin / design / no_digit_collision | 24 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| sans / eng-adaptbin / stream / all | 15 | 0.0 [0.0, 0.1] | 20.0 [18.6, 21.5] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| sans / eng-adaptbin / stream / digit_collision | 3 | 0.0 [0.0, 0.6] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.4] |
| sans / eng-adaptbin / stream / digit_collision_conditional | 1 | 0.0 [0.0, 1.9] | 100.0 [98.1, 100.0] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 0.9] |
| sans / eng-adaptbin / stream / digit_collision_structural | 2 | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.6] |
| sans / eng-adaptbin / stream / no_digit_collision | 12 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |

### B4. Per-display-style curves (every case rendered in the style; all decoder configs)

| style / config | h px | exact read | dp loss | silent strict | silent fit | false alarm strict | false alarm fit | no number (expected) strict |
|---|---|---|---|---|---|---|---|---|
| sans / eng-adaptbin | 6 | 99.9 [99.5, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.1 [0.0, 0.7] | 0.1 [0.0, 0.7] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 8 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 10 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 12 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 16 | 99.9 [99.6, 100.0] | 0.1 [0.0, 0.4] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.1 [0.0, 0.7] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 24 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 32 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 48 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / eng-adaptbin | 64 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 6 | 99.3 [98.8, 99.6] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.4 [0.1, 1.1] | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 8 | 99.9 [99.6, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.1 [0.0, 0.7] |
| sans / 7seg-adaptbin | 10 | 99.9 [99.6, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.1 [0.0, 0.7] |
| sans / 7seg-adaptbin | 12 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 16 | 99.7 [99.3, 99.9] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.5 [0.2, 1.3] | 0.5 [0.2, 1.3] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 24 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 32 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-adaptbin | 48 | 98.0 [97.2, 98.6] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 3.0 [2.0, 4.5] |
| sans / 7seg-adaptbin | 64 | 96.1 [95.1, 97.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 7.7 [6.0, 9.8] |
| sans / 7seg-fitbin | 6 | 99.3 [98.8, 99.6] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.4 [0.1, 1.1] | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] |
| sans / 7seg-fitbin | 8 | 99.9 [99.6, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.1 [0.0, 0.7] |
| sans / 7seg-fitbin | 10 | 99.9 [99.6, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.1 [0.0, 0.7] |
| sans / 7seg-fitbin | 12 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-fitbin | 16 | 99.9 [99.5, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.3 [0.1, 0.9] |
| sans / 7seg-fitbin | 24 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-fitbin | 32 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-fitbin | 48 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| sans / 7seg-fitbin | 64 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / eng-adaptbin | 6 | 19.7 [17.8, 21.8] | 46.0 [43.4, 48.6] | 1.7 [1.0, 2.9] | 9.7 [7.8, 12.0] | 71.2 [67.9, 74.3] | 55.4 [51.9, 58.9] | 5.5 [4.1, 7.3] |
| lcd7 / eng-adaptbin | 8 | 32.3 [30.0, 34.7] | 17.1 [15.2, 19.2] | 0.4 [0.1, 1.1] | 11.4 [9.3, 13.8] | 52.4 [48.9, 55.9] | 41.8 [38.4, 45.4] | 1.4 [0.8, 2.6] |
| lcd7 / eng-adaptbin | 10 | 19.3 [17.4, 21.3] | 15.5 [13.7, 17.5] | 0.0 [0.0, 0.5] | 10.2 [8.2, 12.5] | 60.9 [57.4, 64.3] | 52.9 [49.4, 56.5] | 1.8 [1.1, 3.0] |
| lcd7 / eng-adaptbin | 12 | 9.2 [7.9, 10.8] | 17.6 [15.7, 19.7] | 0.1 [0.0, 0.7] | 6.1 [4.7, 8.1] | 65.6 [62.2, 68.9] | 58.4 [54.9, 61.9] | 2.1 [1.3, 3.4] |
| lcd7 / eng-adaptbin | 16 | 11.8 [10.2, 13.5] | 23.2 [21.1, 25.5] | 0.5 [0.2, 1.3] | 8.6 [6.8, 10.8] | 67.8 [64.5, 71.1] | 59.3 [55.8, 62.8] | 4.7 [3.4, 6.4] |
| lcd7 / eng-adaptbin | 24 | 6.9 [5.8, 8.3] | 20.0 [18.0, 22.2] | 0.0 [0.0, 0.5] | 9.0 [7.2, 11.3] | 66.0 [62.6, 69.3] | 58.0 [54.5, 61.5] | 6.9 [5.3, 9.0] |
| lcd7 / eng-adaptbin | 32 | 14.6 [13.0, 16.5] | 14.6 [12.8, 16.6] | 0.3 [0.1, 0.9] | 6.5 [5.0, 8.5] | 61.4 [57.9, 64.8] | 61.2 [57.7, 64.6] | 4.6 [3.3, 6.3] |
| lcd7 / eng-adaptbin | 48 | 18.4 [16.5, 20.4] | 8.2 [6.9, 9.8] | 0.0 [0.0, 0.5] | 6.0 [4.5, 7.9] | 62.0 [58.5, 65.3] | 63.3 [59.8, 66.6] | 7.1 [5.5, 9.1] |
| lcd7 / eng-adaptbin | 64 | 21.5 [19.5, 23.6] | 5.6 [4.5, 6.9] | 0.0 [0.0, 0.5] | 10.5 [8.5, 12.8] | 51.0 [47.4, 54.5] | 51.4 [47.8, 54.9] | 17.9 [15.4, 20.8] |
| lcd7 / 7seg-adaptbin | 6 | 67.8 [65.5, 70.1] | 19.5 [17.5, 21.6] | 1.6 [0.9, 2.7] | 14.1 [11.8, 16.8] | 34.8 [31.5, 38.2] | 22.2 [19.4, 25.3] | 2.1 [1.3, 3.4] |
| lcd7 / 7seg-adaptbin | 8 | 99.3 [98.8, 99.6] | 0.1 [0.0, 0.4] | 0.0 [0.0, 0.5] | 19.9 [17.2, 22.8] | 0.7 [0.3, 1.5] | 0.7 [0.3, 1.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 10 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 12 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 16 | 99.7 [99.3, 99.9] | 0.1 [0.0, 0.4] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.1 [0.0, 0.7] | 0.3 [0.1, 0.9] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 24 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 32 | 99.5 [99.1, 99.8] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 48 | 99.7 [99.3, 99.9] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.4 [0.1, 1.1] | 0.4 [0.1, 1.1] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-adaptbin | 64 | 86.1 [84.3, 87.7] | 2.8 [2.0, 3.8] | 0.0 [0.0, 0.5] | 17.9 [15.4, 20.8] | 4.1 [2.9, 5.7] | 4.2 [3.0, 5.8] | 11.0 [9.0, 13.4] |
| lcd7 / 7seg-fitbin | 6 | 67.8 [65.5, 70.1] | 19.5 [17.5, 21.6] | 1.6 [0.9, 2.7] | 14.1 [11.8, 16.8] | 34.8 [31.5, 38.2] | 22.2 [19.4, 25.3] | 2.1 [1.3, 3.4] |
| lcd7 / 7seg-fitbin | 8 | 99.3 [98.8, 99.6] | 0.1 [0.0, 0.4] | 0.0 [0.0, 0.5] | 19.9 [17.2, 22.8] | 0.7 [0.3, 1.5] | 0.7 [0.3, 1.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 10 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 12 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 16 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 24 | 100.0 [99.8, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 32 | 99.5 [99.1, 99.8] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 48 | 99.5 [99.0, 99.7] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |
| lcd7 / 7seg-fitbin | 64 | 99.3 [98.8, 99.6] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.5] | 20.0 [17.3, 23.0] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.5] |

### Flagged (silent confirm > 1 % in at least one cell)

- label AM-1:install `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` (d 1): cells over 1 %: {'lev1': 24} of 24 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-1:mm_mix `2x qPCR Master Mix` / `2x PCR Master Mix` (d 1): cells over 1 %: {'lev1': 26} of 26 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 25.0 px)
- label WL-1:mm_primer_r `GAPDH-R 10uM` / `GAPDH-F 10uM` (d 1): cells over 1 %: {'lev1': 22} of 24 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-2:t1 `Stock 1 mg/mL` / `Stock 10 mg/mL` (d 1): cells over 1 %: {'lev1': 23} of 24 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-2:t2 `S1` / `S2` (d 1): cells over 1 %: {'lev1': 26} of 26 distinct; lev1 max 100.0 % [98.1, 100.0] (stream, sans, defocus1, 11.1 px)
- label WL-2:t3 `S2` / `S3` (d 1): cells over 1 %: {'lev1': 26} of 26 distinct; lev1 max 100.0 % [98.1, 100.0] (stream, sans, defocus1, 11.1 px)
- label WL-3:trypsin `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` (d 1): cells over 1 %: {'lev1': 25} of 26 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 22.2 px)
- label AM-2:fastener_pick:variant `AN3-5A` / `AN3-4A` (d 1): cells over 1 %: {'lev1': 25} of 26 distinct; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 25.0 px)
- value pipette_volume 422 vs 42.2 `0422` / `042.2`: cells over 1 %: 19 ({'strict': 1, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value pipette_volume 84.5 vs 8.45 `084.5` / `08.45`: cells over 1 %: 20 ({'strict': 2, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value pipette_volume 100 vs 10 `100.0` / `10.00`: cells over 1 %: 18 ({'strict': 0, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value mass_g 2.62 vs 26.2 `2.62` / `26.20`: cells over 1 %: 1 ({'strict': 0, 'fit': 1}), primary-style headline cells: 0; max 5.0 % [2.7, 8.9] (fit, lcd7, eng-adaptbin, lofi)

## Files

| file | what it is |
|---|---|
| `bench/lookalike.py` | strings from `assistant/procedures/*.yaml`, display strings, matchers, parsers, jobs, raw records, analysis, report, plot |
| `bench/tests/test_lookalike.py` | 15 fast tests (about 3 s): GAPDH-R / GAPDH-F at distance 1 (`lev1` accepts, `aware` rejects), O/0 and I/l/1 folding, parsers, counter strings, counter collisions over every model pair, alias cells left out of all-sizes pools, the triplet-cluster interval, procedure inputs, seeds, and two tiny OCR runs, skipped without tesseract |
| `bench/results/lookalike.json` | per pair, cell and matcher, and per value case, cell, config and parser: k, n, p, Wilson 95 % CI; pooled tables (alias cells once in all-sizes pools); `labels.overall` totals; false alarm by string class; correlated frames per edit distance; repeat rates with triplet-cluster intervals; per-case `digit_collision` over every pipette model pair; flagged lists; meta (decoder versions and sha256s, seven-segment model URL, sha256 and licence, seed, sizes, cameras with their data sources, runtimes) |
| `bench/results/raw/lookalike.csv.gz` | every read (part, text, style, condition, h, config, index, actual cap height, output, confidence) |
| `bench/results/lookalike.png` | silent confirm per pair and matcher at the design and stream sizes; value exact read and silent confirm per display type |
