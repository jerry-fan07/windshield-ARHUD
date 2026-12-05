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
(`bench/README.md`), with no review beyond this item's tests. They show what the matchers do. They are not a
measurement of a head camera or of the designs' PP-OCR. See [Caveats](#caveats).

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

| parser | silent confirm, the 3 counter digit collisions | silent confirm, the other 12 cases | false alarm |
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
     own rate. Stream: 93.5 %, 97.3 % [96.1, 98.2], 98.8 % and 97.3 %. The S2/S3 cells (65-77 % per cell at the design sizes)
     pull the pooled rate's prediction off; per-cell rates predict within 0.3 points.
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
7. **The pipette counters are a structural silent confirm for any digits-only reader.** An Eppendorf Research plus
   counter shows four digits, with the decimal set by the model. The same four digits appear for:
   * 84.5 uL on the 10-100 uL model and 8.45 uL on the 0.5-10 uL model (`084.5` / `08.45`);
   * 422 uL and 42.2 uL (`0422` / `042.2`);
   * 100 uL and 10 uL (`100.0` / `10.00`).

   The `fit` parser confirms all three wrong volumes in 100.0 % [98.1, 100.0] of frames in every cell. These steps
   are WL-1:mm_water, mm_primer_f and mm_primer_r, and WL-2:t1, t2 and t3. Only the separator position and the pipette
   model tell the two settings apart.
   * The counter's separator is a bar, not a dot, and the digits are stacked vertically (manual, below).
     Telling these apart is therefore a model-identification problem, not an OCR one.
   * The same collision appears under the strict parser when the decimal point is lost. Seven-segment `042.2` read by
     the English model (a non-headline configuration) drops the dot and reads `422` in 20.4 % [15.4, 26.5] of stream
     frames, a silent confirm of the 10x wrong volume.
   * `1056` / `0528` is not a collision.
8. **Each display type has its own value curve** (`B2`). These are exact reads of the shown value, pooled over cases:
   * Counter (DejaVu digits, `eng-adaptbin`) and OLED: 100 % from 6 to 64 px.
   * Seven-segment with the tessdata_ssd `7seg` model (`7seg-fitbin`): 69.0 % [63.5, 74.1] at 6 px and >= 99.7 % from
     8 to 64 px. At 6 px, 34.0 % of expected values parse to a wrong number and 21.4 % lose the decimal point.
   * Seven-segment read by the English model: 6-34 % at every height, which confirms B-14 finding 5.
   * The `7seg` model needs its crop rescaled. With `adaptbin` instead of `fitbin` it falls to 86.0 % at 64 px (`B4`).

### Pairs and values over 1 %

Matchers 2-3 (`norm`, `lev1`), any cell. `norm` never exceeded 1 % in any cell; its maximum is 1.0 %
[0.3, 3.6], the Stock cell in finding 2. Every entry below is `lev1` (`labels.flagged`).

| pair | d | cells over 1 % | LoFi size | stream | worst condition |
|---|---|---|---|---|---|
| AM-1:install `P/N 5011625-1 wheel assy` / `-2` | 1 | 32 / 32 | 100.0 | 94.0 | 100 % in most cells |
| WL-1:mm_mix `2x qPCR Master Mix` / `2x PCR Master Mix` | 1 | 26 / 26 | 100.0 | 100.0 | |
| WL-1:mm_primer_r `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | 30 / 32 | 100.0 | 85.8 | |
| WL-2:t1 `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | 31 / 32 | 100.0 | 99.5 | |
| WL-2:t2 `S1` / `S2` | 1 | 26 / 26 | 94.5 | 91.0 | 100 % at stream, defocus |
| WL-2:t3 `S2` / `S3` | 1 | 26 / 26 | 72.6 | 89.1 | 100 % at stream, defocus |
| WL-3:trypsin `Trypsin-EDTA 0.25%` / `0.05%` | 1 | 25 / 26 | 100.0 | 95.3 | |
| AM-2 variant `AN3-5A` / `AN3-4A` (derived) | 1 | 25 / 26 | 100.0 | 100.0 | |

A pair has 26 cells: 2 fonts x 7 sizes clean, plus 2 fonts x 2 sizes x 3 degradations. Where the LoFi size is
20.0 px, the 6 px20 cells repeat the LoFi images, which makes 32. The LoFi and stream columns give the clean `lev1`
rate, both fonts pooled, in %.

Values over 1 % (`values.flagged`):
* **`fit` parser:** pipette 422/42.2, 84.5/8.45 and 100/10 are over 1 % in all 18 cells (3 sizes x 2 styles x
  3 decoder configs), and at 100 % in every headline cell (finding 7).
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
(<= 0.1 %). It misses two things: the false alarms a real reader causes on d = 1 labels, and the blindness the
moment a tolerant matcher is used. The simulated `wrong_object` recall (LoFi 0.953, HiFi 0.957, `eval/sim_*.json`
`by_type`) is valid only for a design whose label check is `exact`, `norm` or `aware`.

**1. Make the matcher a design parameter and the silent confirm a function of it.** Proposed keys, with values from
this bench (`derived: bench/results/lookalike.json, ...`):

```yaml
ai:
  policy:
    label_matcher: {v: exact, src: "design choice: exact | norm | lev1 | aware (bench/LOOKALIKE.md)"}
lookalike_ocr:                    # per frame; d = Levenshtein distance of the normalised strings, computed from the
                                  # procedure's own label and lookalike; size class from char_px (design) or the stream
  p_false_confirm:                # lookalike shown, read accepted as the expected label
    lev1:  {d1: {design: 0.949, stream: 0.935}, d2plus: 0.0}     # labels.by_edit_distance.lev1
    exact: {d1: 0.0, d2plus: 0.0}                               # <= 0.001 (upper CI) at d1; 4 / 94,872 overall
    norm:  {d1: 0.0, d2plus: 0.0}
    aware: {d1: 0.001, d2plus: 0.0}                             # stream d1 0.1 [0.0, 0.3] %
  p_false_alarm:                  # expected shown, read rejected by the matcher
    exact: {d1: {design: 0.165, stream: 0.229}, d2: 0.0, d3plus: {design: 0.007, stream: 0.051}}
    norm:  {d1: {design: 0.123, stream: 0.134}, d2: 0.0, d3plus: {design: 0.007, stream: 0.046}}
    lev1:  {d1: {design: 0.001, stream: 0.017}, d2: 0.0, d3plus: {design: 0.0, stream: 0.006}}
    aware: {d1: {design: 0.045, stream: 0.072}, d2: 0.0, d3plus: {design: 0.0, stream: 0.006}}
  rate_per_label: true            # draw each pair's own rate (labels.pairs[].cells) per event; frames independent given it
```

In `perception.py`, a `wrong_object` event that reads would emit the **expected** label (a silent confirm) with
probability `p_at_least(k, n, p_false_confirm[matcher][d][size])` and the lookalike otherwise. With `lev1`, k 2 and
the LoFi 5 text frames, `p_at_least(2, 5, 0.949)` is about 1.0. Even S2/S3 at 72.6 % gives 0.98. Text verification
then catches no d = 1 lookalike: the 7 of 17 object steps listed above.

A correct event can raise a false wrong-object alert only if one wrong string wins k votes. Use the per-cell
distribution of wrong strings (`top_reads_expected` in the JSON) with independent frames, not the per-frame
`p_false_alarm`, because 73 % of repeated frames disagree on the wrong string (`A5`).

**2. Use per-label rates, not a pooled rate.** k-of-n over a pooled p understates 2-of-3 by 6 points: 34.1 % against
40.2 % measured (finding 4). The per-pair tables (`A1`, and `labels.pairs[].cells[]` with
`lofi_2of5_if_independent` and `hifi_2of6_if_independent`) are the input.

**3. `aware` against `lev1` is the trade-off a design has to declare.**

| matcher | silent confirm, d = 1 | false alarm, d = 1, all sizes |
|---|---|---|
| `aware` | 0.0-0.1 % | 6.4 % |
| `lev1` | 93-95 % | 1.2 % |
| `exact` | 0 | 20 % |

`aware` needs the step's lookalike list, which the procedures already carry as `object.lookalike`. Most of its false
alarms come from S1/S2/S3 and from `2x qPCR`, so a design could also raise the label size or use a format filter for
two-character codes (ASSUMED: not benched).

**4. Value checks.** Two proposed keys:
* `ai.policy.value_parser: strict | fit`.
* A per-step `digit_collision` flag. Compute it from the display string, as `bench/lookalike.py` `counter_string`
  does; it is not a constant.

With `strict` and the headline decoders, `p_false_confirm` for values is 0 at the procedures' sizes (<= 0.019 per
cell). With `fit` it is 1.0 for the 6 collision steps and 0 elsewhere. In the simulator a wrong pipette volume on these
steps should then be invisible to the text channel unless the design reads the counter's separator or identifies the
pipette model. The simulated `wrong_value` recall (LoFi 0.899, HiFi 0.934) is valid only under the strict reading.
The bogus values `perception.py` emits after a failed vote (x0.1, x10, x0.5, x2) were not seen at the procedures'
sizes.

**5. A per-display-type value curve** (`values.curves_by_display_type`, table `B2`). These replace a single digit
curve:
* counter and OLED: flat at 100 % from 6 px;
* seven-segment: 69 % at 6 px, then >= 99.7 % from 8 px, with the `7seg` model and a crop rescaled to a 32 px cap
  height;
* English-model seven-segment: 6-34 %, with 52-71 % false alarms and <= 1.0 % silent confirms under `strict`
  (`B4`). A design reading an LCD with a general OCR model would mostly false-alarm, not silently confirm.

All of these are clean, ideal-optics curves with n 21 per case and point. The per-point upper CI is 2.5-4.4 %, so
they show the read rate, not rates below 1 %.

## Caveats

* **Synthetic and Tesseract.** The renders are flat, single-line and in DejaVu fonts, with ideal optics and 2 DN noise.
  The designs run PP-OCR, which this bench did not run. Real tube labels (often handwritten `S1`, `S2`), curved tubes,
  glare and label fonts are not covered. The `lev1` result does not depend on the reader: a better reader makes it
  worse. The false-alarm rates do depend on the reader; Tesseract's poor handling of two-character strings drives the
  short-code false alarms.
* **Sizes.** The design sizes use `calc.metrics.char_px` (average px/deg), which overstates the image-centre pixels
  1.13x at 66 deg (`bench/README.md`). The degradations are crossed with both fonts at the LoFi design size and the
  stream size only. The other sizes are clean.
* **Displays.** These modelling choices are listed in the [displays table](#value-displays-and-parsers):
  * The counter is rendered horizontally with a `.`; the real Research plus counter stacks four digits vertically
    with a separator bar.
  * The OLED (NorTronic) and the Eppendorf drawing are light-on-dark; the bench renders dark-on-light (ASSUMED).
  * The temperature, tension, travel, seeding-volume and pH display types are ASSUMED.
  * Every case is also rendered in the other style, so another assumption can be read from the JSON without a rerun.
* **Conflict with B-14 finding 5.** That finding says pipette and torque displays "of that kind need a seven-segment
  recogniser". The vendor sources (scout 2; the Research plus manual read here) show mechanical counter wheels for
  pipettes and, unverified, OLEDs for the NorTronic. Seven-segment LCDs are confirmed only for balances (Sartorius
  YRD03Z). This bench renders the pipettes and torque wrench as DejaVu digits.
* **Decoders not run.**
  * ssocr needs a system package (`apt-get install ssocr`); the scout's attempt to run an unpacked binary was refused.
  * tessdata_ssd `ssd.traineddata` was not rerun.
  * The headline value configuration was fixed from a 60-render pilot (seed 2), before the published run.
* **Parsers.** `fit` is one model of a tolerant value check. Others, such as ignoring leading zeros or accepting x10
  rescaling, are not modelled.

## How to run

```
cd arglasses
python3 -m pytest -q bench/tests/test_lookalike.py      # 12 fast tests (about 3 s); skips the OCR ones without tesseract
python3 -m bench.lookalike                              # full run -> bench/results/lookalike.{json,png}, raw/lookalike.csv.gz
python3 -m bench.lookalike --quick                      # smoke run: 4 pairs, 3 value cases, n 6, temp dir, about 25 s
python3 -m bench.lookalike --analyse-only               # re-analyse raw/lookalike.csv.gz (seconds)
python3 -m bench.lookalike --report                     # the Markdown tables of this note, from the JSON
python3 -m bench.lookalike --checkpoint FILE            # append finished jobs to FILE; a rerun skips them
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
  (n 21 per case and height). Where a design size equals a fixed size (2 mm labels at 400 mm on the LoFi camera are
  20.0 px; torque digits at the LoFi size are 24.0 px) the two are the same cell, not two measurements. A curve uses
  only the cell's first 21 renders, so every case weighs the same at every height.

### Rendering and degradations

`bench/render.render_text` unchanged (ink 30 / paper 225 DN, 2 DN noise, 4x supersampled optics, 100 % fill-factor
pixel, white margin max(h, 6) px, random sub-pixel phase). Fonts: DejaVu Sans and DejaVu Sans Mono for labels;
DejaVu Sans and the bench's drawn seven-segment LCD (`render.sevenseg_master`, square decimal dot) for values.
Degradations (labels): Gaussian defocus sigma 1.0 px, horizontal smear of 0.3 x the cap height, JPEG quality 30. The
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
  The headline configuration of each style was fixed before the published run from a 60-render pilot (seed 2): at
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
| pipette_volume | mechanical counter (DejaVu Sans) | 4 digits, leading zeros, the decimal where the smallest Research plus model that can set the value puts it: 84.5 -> `084.5` (10-100 uL, 0.1 uL steps), 8.45 -> `08.45` (0.5-10 uL, 0.01 uL steps), 422 -> `0422`, 42.2 -> `042.2`, 100 -> `100.0`, 10 -> `10.00`, 1056 -> `1056`, 528 -> `0528` | Eppendorf Research plus operating manual (174967), PDF p. 15: "The volume is shown on the volume display. The decimal place is under the hyphen. Read the volume from top to bottom"; p. 34 increments per model (read this session). ASSUMED: horizontal rendering with a `.` (the real counter stacks the digits vertically and marks the decimal with a separator); which model a wrong volume is set on; the 0.25-2.5 mL counter reads in uL |
| mass_g | LCD (seven-segment) | 2 decimals (`2.62`, `26.20`) | Sartorius catalogue WL-0007-e, PDF p. 18: YRD03Z "Additional display, LCD, digit height 13 mm, backlit" (read this session). ASSUMED: seven-segment glyphs; 0.01 g readability (tol 0.02 g) |
| ph | LCD (seven-segment) | 2 decimals | ASSUMED: no pH-meter datasheet found gives the display (scout 2) |
| torque_ftlb, torque_inlb | OLED (DejaVu Sans) | 1 decimal | Norbar NorTronic "2 colour 0.95 in OLED displays", "4 digit resolution" (search extracts, UNVERIFIED, scout 2). ASSUMED: a proportional font |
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
* **Quick run.** `--quick` takes about 25 s.

## Tables

Generated by `python3 -m bench.lookalike --report` from `bench/results/lookalike.json`. Size names:

| name | meaning |
|---|---|
| `lofi`, `hifi` | the designs' full-frame sizes |
| `stream` | the 1920 px stream |
| `px8` ... `px20` | fixed sizes |
| `design` | `lofi` and `hifi` pooled |

### A1. Silent confirm per pair (lookalike shown, read accepted as the expected label), % [95 % CI]

Clean renders, DejaVu Sans and Sans Mono pooled (n = 2 x 201 per row). d = Levenshtein distance between the normalised strings.

| pair | expected / lookalike | d (norm) | size | h px | exact | norm | lev1 | aware | P(reject \| expected) lev1 | aware | no read (lookalike) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 94.0 [91.3, 96.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.5 [98.2, 99.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| AM-1:install | `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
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
| WL-1:mm_primer_f | `GAPDH-F 10uM` / `ACTB-F 10uM` | 4 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 85.8 [82.1, 88.9] | 0.0 [0.0, 0.9] | 0.2 [0.0, 1.4] | 0.2 [0.0, 1.4] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 97.5 [95.5, 98.6] | 0.0 [0.0, 0.9] | 1.0 [0.4, 2.5] | 1.0 [0.4, 2.5] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_primer_r | `GAPDH-R 10uM` / `GAPDH-F 10uM` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 5.0 [3.2, 7.6] | 5.0 [3.2, 7.6] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 1.2 [0.5, 2.9] | 1.2 [0.5, 2.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-1:mm_probe | `GAPDH probe 5uM` / `ACTB probe 5uM` | 4 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | lofi | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | hifi | 20.2 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | stream | 7.4 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.5 [98.2, 99.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px8 | 8.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 99.8 [98.6, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px12 | 12.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px16 | 16.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| WL-2:t1 | `Stock 1 mg/mL` / `Stock 10 mg/mL` | 1 | px20 | 20.0 | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 100.0 [99.1, 100.0] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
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

| matcher | d | size | clean | defocus 1 px | smear 0.3 h | JPEG 30 |
|---|---|---|---|---|---|---|
| exact | 1 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| exact | 1 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| exact | 2 | design | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| exact | >=3 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| exact | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| norm | 1 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| norm | 1 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| norm | 2 | design | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| norm | >=3 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| norm | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lev1 | 1 | design | 94.9 [94.3, 95.4] | 95.5 [94.7, 96.2] | 75.7 [74.1, 77.2] | 98.3 [97.7, 98.7] |
| lev1 | 1 | stream | 93.5 [92.6, 94.4] | 54.5 [52.7, 56.4] | 72.4 [70.7, 74.0] | 77.3 [75.7, 78.8] |
| lev1 | 2 | design | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| lev1 | >=3 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lev1 | >=3 | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| aware | 1 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| aware | 1 | stream | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] |
| aware | 2 | design | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | 2 | stream | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] | 0.0 [0.0, 0.9] |
| aware | >=3 | design | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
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

### A4. Correlated frames (clean, pairs pooled)

| matcher | size | per frame | 2 of 3 measured | 2 of 3 from pooled rate | 2 of 3 from per-label rates |
|---|---|---|---|---|---|
| exact | design | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 | 0.0 |
| exact | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| exact | px8 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| exact | px12 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| exact | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 | 0.0 |
| norm | design | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 | 0.0 |
| norm | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| norm | px8 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| norm | px12 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| norm | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 | 0.0 |
| lev1 | design | 39.1 [38.3, 39.9] | 39.9 [38.5, 41.3] | 33.9 | 39.8 |
| lev1 | stream | 38.5 [37.4, 39.7] | 40.1 [38.1, 42.1] | 33.1 | 40.1 |
| lev1 | px8 | 40.5 [39.3, 41.6] | 41.1 [39.1, 43.1] | 35.9 | 41.1 |
| lev1 | px12 | 39.6 [38.4, 40.8] | 40.5 [38.5, 42.5] | 34.6 | 40.5 |
| lev1 | all_sizes | 39.2 [38.8, 39.6] | 40.2 [39.4, 40.9] | 34.1 | 40.1 |
| aware | design | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 0.0 | 0.0 |
| aware | stream | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | px8 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | px12 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.2] | 0.0 | 0.0 |
| aware | all_sizes | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 | 0.0 |

### A5. Repeat of a wrong read across frames (clean, pairs pooled, both fonts)

| label shown | size | P(identical wrong string in another frame \| one frame wrong) | if frames were independent |
|---|---|---|---|
| expected | all_sizes | 27.3 [26.4, 28.3] | 27.4 |
| expected | design | 26.4 [24.5, 28.4] | 26.5 |
| expected | px12 | 32.7 [29.9, 35.7] | 31.0 |
| expected | px8 | 45.0 [42.4, 47.5] | 45.1 |
| expected | stream | 27.9 [25.8, 30.1] | 28.7 |
| lookalike | all_sizes | 9.6 [8.8, 10.5] | 9.6 |
| lookalike | design | 10.8 [9.3, 12.5] | 9.7 |
| lookalike | px12 | 1.7 [0.8, 3.6] | 1.9 |
| lookalike | px8 | 7.2 [4.9, 10.3] | 6.5 |
| lookalike | stream | 8.0 [6.3, 10.1] | 9.2 |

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
| counter (sans, eng-adaptbin, 4) | 6 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 8 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 10 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 12 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 16 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 24 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 32 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 48 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| counter (sans, eng-adaptbin, 4) | 64 | 100.0 [97.8, 100.0] | 0.0 [0.0, 3.5] | 0.0 [0.0, 4.4] | 75.0 [64.8, 83.0] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 6 | 69.0 [63.5, 74.1] | 21.4 [17.1, 26.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 34.0 [26.8, 42.0] | 16.3 [11.2, 23.1] | 2.0 [0.7, 5.8] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 8 | 99.7 [98.1, 99.9] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 10 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 12 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 16 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 24 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 32 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 48 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| lcd7 (lcd7, 7seg-fitbin, 7) | 64 | 100.0 [98.7, 100.0] | 0.0 [0.0, 1.3] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] | 0.0 [0.0, 2.5] |
| oled (sans, eng-adaptbin, 4) | 6 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 8 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 10 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 12 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 16 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 24 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 32 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 48 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |
| oled (sans, eng-adaptbin, 4) | 64 | 100.0 [97.8, 100.0] | 0.0 [0.0, 2.2] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] | 0.0 [0.0, 4.4] |

### B3. Headline cells pooled per display style, size class and digit collision

| style / config / size / cases | cells | silent strict | silent fit | false alarm strict | false alarm fit | no number (wrong) strict | dp loss |
|---|---|---|---|---|---|---|---|
| lcd7 / 7seg-fitbin / design / all | 30 | 0.0 [0.0, 0.1] | 20.0 [19.0, 21.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| lcd7 / 7seg-fitbin / design / digit_collision | 6 | 0.0 [0.0, 0.3] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.2] |
| lcd7 / 7seg-fitbin / design / no_digit_collision | 24 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| lcd7 / 7seg-fitbin / stream / all | 15 | 0.0 [0.0, 0.1] | 20.0 [18.6, 21.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| lcd7 / 7seg-fitbin / stream / digit_collision | 3 | 0.0 [0.0, 0.6] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.4] |
| lcd7 / 7seg-fitbin / stream / no_digit_collision | 12 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |
| sans / eng-adaptbin / design / all | 30 | 0.0 [0.0, 0.1] | 20.0 [19.0, 21.0] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| sans / eng-adaptbin / design / digit_collision | 6 | 0.0 [0.0, 0.3] | 100.0 [99.7, 100.0] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.2] |
| sans / eng-adaptbin / design / no_digit_collision | 24 | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] |
| sans / eng-adaptbin / stream / all | 15 | 0.0 [0.0, 0.1] | 20.0 [18.6, 21.5] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |
| sans / eng-adaptbin / stream / digit_collision | 3 | 0.0 [0.0, 0.6] | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.6] | 0.0 [0.0, 0.4] |
| sans / eng-adaptbin / stream / no_digit_collision | 12 | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.1] |

### B4. Per-display-style curves (every case rendered in the style; all decoder configs)

| style / config | h px | exact read | dp loss | silent strict | silent fit | false alarm strict | false alarm fit | no number (expected) strict |
|---|---|---|---|---|---|---|---|---|
| sans / eng-adaptbin | 6 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 8 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 10 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 12 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 16 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 24 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 32 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 48 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / eng-adaptbin | 64 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 6 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 8 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 10 | 99.8 [99.1, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.3 [0.1, 1.8] |
| sans / 7seg-adaptbin | 12 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 16 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.6 [0.2, 2.3] | 0.6 [0.2, 2.3] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 24 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 32 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-adaptbin | 48 | 97.6 [96.1, 98.6] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 3.5 [2.0, 6.1] |
| sans / 7seg-adaptbin | 64 | 95.4 [93.5, 96.8] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 9.2 [6.5, 12.9] |
| sans / 7seg-fitbin | 6 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 8 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 10 | 99.8 [99.1, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.3 [0.1, 1.8] |
| sans / 7seg-fitbin | 12 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 16 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.6 [0.2, 2.3] |
| sans / 7seg-fitbin | 24 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 32 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 48 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| sans / 7seg-fitbin | 64 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / eng-adaptbin | 6 | 19.8 [16.9, 23.1] | 45.9 [41.8, 50.0] | 1.0 [0.3, 2.8] | 8.9 [6.2, 12.5] | 70.8 [65.5, 75.5] | 55.6 [50.0, 60.9] | 6.0 [3.9, 9.2] |
| lcd7 / eng-adaptbin | 8 | 34.4 [30.8, 38.2] | 15.3 [12.6, 18.5] | 0.0 [0.0, 1.2] | 13.0 [9.7, 17.2] | 52.4 [46.9, 57.8] | 41.9 [36.6, 47.4] | 2.5 [1.3, 4.9] |
| lcd7 / eng-adaptbin | 10 | 18.9 [16.0, 22.1] | 16.8 [13.9, 20.1] | 0.0 [0.0, 1.2] | 11.4 [8.4, 15.4] | 60.6 [55.1, 65.9] | 53.7 [48.1, 59.1] | 1.6 [0.7, 3.7] |
| lcd7 / eng-adaptbin | 12 | 9.2 [7.2, 11.7] | 17.8 [14.9, 21.2] | 0.0 [0.0, 1.2] | 7.3 [4.9, 10.7] | 67.3 [61.9, 72.2] | 57.5 [51.9, 62.8] | 2.5 [1.3, 4.9] |
| lcd7 / eng-adaptbin | 16 | 11.1 [8.9, 13.8] | 22.0 [18.8, 25.6] | 0.6 [0.2, 2.3] | 8.3 [5.7, 11.8] | 67.0 [61.6, 71.9] | 61.3 [55.8, 66.5] | 5.1 [3.1, 8.1] |
| lcd7 / eng-adaptbin | 24 | 6.5 [4.8, 8.7] | 20.6 [17.5, 24.2] | 0.0 [0.0, 1.2] | 8.6 [6.0, 12.2] | 69.2 [63.9, 74.0] | 60.0 [54.5, 65.3] | 6.3 [4.1, 9.6] |
| lcd7 / eng-adaptbin | 32 | 14.6 [12.1, 17.6] | 14.5 [11.8, 17.6] | 0.3 [0.1, 1.8] | 7.0 [4.7, 10.3] | 62.9 [57.4, 68.0] | 63.8 [58.4, 68.9] | 4.4 [2.7, 7.3] |
| lcd7 / eng-adaptbin | 48 | 16.0 [13.4, 19.1] | 8.5 [6.4, 11.0] | 0.0 [0.0, 1.2] | 6.0 [3.9, 9.2] | 61.3 [55.8, 66.5] | 62.9 [57.4, 68.0] | 7.3 [4.9, 10.7] |
| lcd7 / eng-adaptbin | 64 | 21.1 [18.1, 24.5] | 5.8 [4.2, 8.1] | 0.0 [0.0, 1.2] | 11.4 [8.4, 15.4] | 51.7 [46.2, 57.2] | 52.1 [46.6, 57.5] | 16.2 [12.5, 20.7] |
| lcd7 / 7seg-adaptbin | 6 | 70.6 [67.0, 74.1] | 18.7 [15.7, 22.1] | 1.0 [0.3, 2.8] | 14.0 [10.6, 18.2] | 31.7 [26.9, 37.1] | 19.4 [15.4, 24.1] | 1.9 [0.9, 4.1] |
| lcd7 / 7seg-adaptbin | 8 | 99.5 [98.6, 99.8] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.3 [0.1, 1.8] | 0.3 [0.1, 1.8] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 10 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 12 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 16 | 99.8 [99.1, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.3 [0.1, 1.8] | 0.3 [0.1, 1.8] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 24 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 32 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 48 | 99.8 [99.1, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.3 [0.1, 1.8] | 0.3 [0.1, 1.8] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-adaptbin | 64 | 86.0 [83.1, 88.5] | 2.3 [1.3, 3.9] | 0.0 [0.0, 1.2] | 18.4 [14.5, 23.1] | 3.8 [2.2, 6.5] | 4.1 [2.4, 6.9] | 10.2 [7.3, 14.0] |
| lcd7 / 7seg-fitbin | 6 | 70.6 [67.0, 74.1] | 18.7 [15.7, 22.1] | 1.0 [0.3, 2.8] | 14.0 [10.6, 18.2] | 31.7 [26.9, 37.1] | 19.4 [15.4, 24.1] | 1.9 [0.9, 4.1] |
| lcd7 / 7seg-fitbin | 8 | 99.5 [98.6, 99.8] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.3 [0.1, 1.8] | 0.3 [0.1, 1.8] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 10 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 12 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 16 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 24 | 100.0 [99.4, 100.0] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 32 | 99.7 [98.9, 99.9] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 48 | 99.4 [98.4, 99.8] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |
| lcd7 / 7seg-fitbin | 64 | 99.2 [98.2, 99.7] | 0.0 [0.0, 0.7] | 0.0 [0.0, 1.2] | 20.0 [16.0, 24.8] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] | 0.0 [0.0, 1.2] |

### Flagged (silent confirm > 1 % in at least one cell)

- label AM-1:install `P/N 5011625-1 wheel assy` / `P/N 5011625-2 wheel assy` (d 1): cells over 1 %: {'lev1': 32}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-1:mm_mix `2x qPCR Master Mix` / `2x PCR Master Mix` (d 1): cells over 1 %: {'lev1': 26}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 25.0 px)
- label WL-1:mm_primer_r `GAPDH-R 10uM` / `GAPDH-F 10uM` (d 1): cells over 1 %: {'lev1': 30}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-2:t1 `Stock 1 mg/mL` / `Stock 10 mg/mL` (d 1): cells over 1 %: {'lev1': 31}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 20.0 px)
- label WL-2:t2 `S1` / `S2` (d 1): cells over 1 %: {'lev1': 26}; lev1 max 100.0 % [98.1, 100.0] (stream, sans, defocus1, 11.1 px)
- label WL-2:t3 `S2` / `S3` (d 1): cells over 1 %: {'lev1': 26}; lev1 max 100.0 % [98.1, 100.0] (stream, sans, defocus1, 11.1 px)
- label WL-3:trypsin `Trypsin-EDTA 0.25%` / `Trypsin-EDTA 0.05%` (d 1): cells over 1 %: {'lev1': 25}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 22.2 px)
- label AM-2:fastener_pick:variant `AN3-5A` / `AN3-4A` (d 1): cells over 1 %: {'lev1': 25}; lev1 max 100.0 % [98.1, 100.0] (lofi, sans, clean, 25.0 px)
- value pipette_volume 422 vs 42.2 `0422` / `042.2`: cells over 1 %: 19 ({'strict': 1, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value pipette_volume 84.5 vs 8.45 `084.5` / `08.45`: cells over 1 %: 20 ({'strict': 2, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value pipette_volume 100 vs 10 `100.0` / `10.00`: cells over 1 %: 18 ({'strict': 0, 'fit': 18}), primary-style headline cells: 3; max 100.0 % [98.1, 100.0] (fit, sans, eng-adaptbin, lofi)
- value mass_g 2.62 vs 26.2 `2.62` / `26.20`: cells over 1 %: 1 ({'strict': 0, 'fit': 1}), primary-style headline cells: 0; max 5.0 % [2.7, 8.9] (fit, lcd7, eng-adaptbin, lofi)

## Files

| file | what it is |
|---|---|
| `bench/lookalike.py` | strings from `assistant/procedures/*.yaml`, display strings, matchers, parsers, jobs, raw records, analysis, report, plot |
| `bench/tests/test_lookalike.py` | 12 fast tests (about 3 s): GAPDH-R / GAPDH-F at distance 1 (`lev1` accepts, `aware` rejects), O/0 and I/l/1 folding, parsers, counter strings, procedure inputs, seeds, and two tiny OCR runs, skipped without tesseract |
| `bench/results/lookalike.json` | per pair, cell and matcher, and per value case, cell, config and parser: k, n, p, Wilson 95 % CI; pooled tables; flagged lists; meta (decoder versions and sha256s, seven-segment model URL, sha256 and licence, seed, sizes, cameras with their data sources, runtimes) |
| `bench/results/raw/lookalike.csv.gz` | every read (part, text, style, condition, h, config, index, actual cap height, output, confidence) |
| `bench/results/lookalike.png` | silent confirm per pair and matcher at the design and stream sizes; value exact read and silent confirm per display type |
