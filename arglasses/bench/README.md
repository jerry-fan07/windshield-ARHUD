# Perception bench (backlog B-14)

A synthetic, deterministic bench that measures what real decoders do on controlled images of the targets the
assistant has to read: reagent lot numbers, part numbers, instrument readings, and QR / DataMatrix / Code 128
symbols. The size of the target in camera pixels is the controlled variable, so the results can replace the
ASSUMED perception constants in `assistant/sim/model.yaml` (`ocr_min_px`, `ocr_logistic_width_px`,
`barcode_min_ppm`, `misread_base`, `defocus_px_factor`, `blur_frac_max`) with fits that carry confidence intervals.

**What these numbers are.** They are the limits of the decoders (Tesseract 5.3.4 with the installed tessdata_fast
English model, OpenCV 4.12, zxing-cpp 3.2.1) on images with ideal optics, an ideal 100 % fill-factor pixel, flat
targets, and a little sensor noise. They are a lower bound on the pixels a real head camera needs, not a
measurement of a head camera. [What a synthetic bench does not capture](#what-a-synthetic-bench-does-not-capture)
lists the gaps and the real-camera measurement that closes each one.

## Results (full run, `BASE_SEED` 20261205, 2026-12-04)

Figures: [`ocr_main.png`](results/ocr_main.png) (read and misread rate against cap height),
[`ocr_configs.png`](results/ocr_configs.png) (the six Tesseract configurations),
[`ocr_digits.png`](results/ocr_digits.png) (instrument readings), [`ocr_degrade.png`](results/ocr_degrade.png),
[`codes_main.png`](results/codes_main.png) (rotated), [`codes_main_aligned.png`](results/codes_main_aligned.png),
[`codes_degrade.png`](results/codes_degrade.png), [`examples.png`](results/examples.png) (what the decoders see).
Every number below is in `bench/results/*.json`; the tables are pasted from `python3 -m bench.report`.

### Headline: the bench against the simulator's current values

All bench values are **synthetic best cases** (ideal optics, see the gaps section): a real head camera will need more
pixels. "Current" is what `assistant/sim/model.yaml`, `requirements/requirements.yaml` and
`assistant/sim/perception.py` hold today. OCR rows are DejaVu Sans, Tesseract `adapt-format` unless stated.

| quantity | current | bench [95 % CI] | reading |
|---|---|---|---|
| OCR 50 % point (the sim uses `ocr_min_px` from requirements as the logistic centre) | 12 px | **5.1 [5.0, 5.2] px** (lot + part numbers, logistic with ceiling); part numbers alone 5.0 [4.9, 5.1]; without upscaling (`raw-stock`) 8.9 [8.7, 9.0] | the centre is 2.4x lower than the sim's on clean images. Without preprocessing Tesseract reaches 99 % on part numbers at 12.6 [11.6, n/r] px, so 12 px is about "reliable with no preprocessing", not the 50 % point |
| `ocr_logistic_width_px` | 2.0 | **0.33 [0.06, 0.42] px** (with ceiling); part numbers, the sim's own form: 1.0 [0.2, 1.6]; `raw-stock` part numbers 0.60 [0.52, 0.69] | the clean-image rise takes 1-3 px from 10 % to 90 % of the ceiling; the 1 px grid does not resolve widths below about 0.5 px |
| OCR ceiling (the sim has none, i.e. 1.0) | 1.0 | part numbers (digits) **0.994 [0.989, 0.998]**; lot numbers (`LOT` + 6 of A-Z0-9) **0.81 [0.78, 0.83]**; confusable-rich strings 0.29 [0.26, 0.33] | the largest disagreement with the sim: a random alphanumeric code never reaches the sim's 1.0, at any size, because Tesseract confuses O/0 and I/1/l |
| `misread_base` (format-valid wrong string per frame, well resolved) | 0.002 | part numbers **0.0015 [0.0004, 0.0056]** (h >= 6.5 px, n 1300; both misreads were at 20 px, so h >= 20 px alone gives 2 / 300 = 0.0067 [0.0018, 0.024]); lot numbers **0.167 [0.129, 0.213]** (h >= 20 px, n 300) | the guess holds for digit strings; random alphanumerics misread at about 80x the guess, and confidently (a word-confidence gate of 90 still leaves 6.0 % [3.8, 9.3]) |
| frame-to-frame repeat of a misread (the sim treats frames as independent: 0.5 x P(>= k of n misread)) | independent | P(frame 2 gives the same wrong string \| frame 1 misread) **0.84 [0.74, 0.91]** (lot numbers, h >= 10 px, n 70) | k-of-n voting does not remove misreads. Lot numbers at 12 px: the same format-valid misread in 2 of 3 frames 14.0 % [8.5, 22.1] measured, 2.9 % from the sim's formula with k = 2, n = 3 |
| `blur_frac_max` (smear / character height at which the read rate halves, model.yaml's definition) | 0.30 | **0.38** (six half points, h 12 / 16 / 24 px, horizontal and vertical: 0.35-0.40; CI envelope 0.34-0.42); the 90 % points are 0.24-0.32 | the guess sits at the 90 % point, not the half point. Above 0.5 x h the read rate is 0-7 %, not the sim's 0.2 |
| `defocus_px_factor` | 0.3 | not a constant. **px_eff = px / sqrt(1 + (sigma / 0.71)^2)**, s0 = 0.713 [0.703, 0.724] px (Gaussian defocus sigma in px); 0.3 is what sigma = 2.3 px does | a blur of fixed pixel size costs the same fraction of size at every h (the multiplicative form the sim uses fits 352 log-likelihood units better than a size-relative one), but the factor depends on the blur, i.e. on distance |
| `barcode_min_ppm` (50 % point) | 2.75 | **DataMatrix 12 x 12, zxing-cpp, rotated, raw frame: 1.89 [1.85, 1.92] ppm**; QR zxing-cpp 1.42 [1.40, 1.44]; QR OpenCV 1.82 [1.78, 1.85]; with a 3x upscale first: 0.95-1.45 (1.1-1.2 for zxing-cpp's 2D codes) | the guess is 1.45x the bench's DataMatrix value; the bench's 99 % point (sim form: 2.73 [2.60, 2.86]; 96 % observed at 2.75) sits where the sim puts its 50 % point |
| barcode logistic width (hard-coded in `perception.py`) | 0.4 ppm | **0.18 [0.16, 0.21] ppm** (DataMatrix 12 x 12) | sharper than assumed |

What this means for the current scenario (LoFi placeholder camera, IMX708, 66 deg; see the mapping section): a 2 mm
character at 400 mm is 17.7 px from the full 4608 px frame and 7.4 px from a 1920 px stream; a 0.3 mm module is
2.66 and 1.11 ppm. On the bench, a part number reads in 99-100 % of frames at either size (with upscaling); a lot
number reads in 72-87 % of frames, and 11-26 % of frames return a plausible wrong lot number. A 12 x 12 DataMatrix
reads in about 95 % of raw frames at 2.66 ppm and in 0 % at 1.11 ppm (about 20 % after a 3x upscale). Head motion at
the sim's 10 deg/s and 8 ms (blur 0.279 x h, model.yaml's note) costs almost nothing on the bench: at 0.3 x h the
rate is 85-89 % against 84-93 % unblurred.

### Findings

1. **Tesseract's limit on clean text is glyph confusion, not resolution.** With crops upscaled to 32 px, every class
   reaches its ceiling by 6-9 px; above that, the read rate is flat at a class-dependent ceiling. The misreads are look-alike
   substitutions: in lot numbers at h >= 16 px, 0 -> O (56 times), O -> 0 (10), I -> 1 (7); in confusable-rich
   strings, l -> I (206), 0 -> O (108). If a checker compares the read with the **expected** value and treats
   O = 0 and I = l = 1 as the same character, the lot-number rate at h >= 20 px rises from 79.7 % to
   94.3 % [91.1, 96.4] (confusable-rich strings: 32.3 % to 88.7 %). That is a design lever (verify against the
   expected lot rather than read it blind; or prefer label fonts and alphabets without look-alikes), not a free
   gain: a folding checker also accepts a wrong lot that differs only in O/0.
2. **The preprocessing pipeline moves the curve more than the font does.** Without upscaling (`raw-stock`) part
   numbers need 8.9 px for 50 % and 12.6 px for 99 %; upscaling crops to a 32 px cap height (`up`) moves this to
   5.0 / 6.1 px. But upscaling already-large text hurts: on lot + part numbers at h >= 20 px, `up-format` returns a
   wrong string in 20.2 % [17.2, 23.6] of frames against 11.0 % [8.7, 13.8] for `adapt-format` (upscale only below
   14 px, the threshold taken from a pilot run with a different seed). The whitelist (`format`) helps little: it
   lowers the 50 % point by 0.1-0.3 px with upscaling (1.1-1.8 px without) and cannot help with O/0, which are both
   legal.
3. **Word confidence is a weak misread filter for alphanumerics.** Lot numbers at h >= 20 px: a gate at a word
   confidence of 90 cuts the accepted correct reads from 79.7 % to 49.3 % of frames and still passes 6.0 %
   [3.8, 9.3] format-valid misreads. For part numbers (h >= 6.5 px) a gate of 80 removed every misread seen
   (0 / 1300, <= 0.29 %) and kept correct reads in 99.2 % of frames (99.5 % ungated).
4. **Failures are per string, not per frame.** Three independent renders of the same string (new noise, new
   sub-pixel phase) mostly fail together: lot numbers at 12 px read in 80.3 % of frames, in 2 of 3 frames for 80.0 %
   [71.1, 86.7] of strings (89.9 % if the frames were independent); a misread is repeated in the next frame 84 % of the
   time (h >= 10 px, n 70). The sim's `p_at_least(k, n, p)` over independent frames is optimistic on reads and very optimistic on
   misreads.
5. **Instrument digits.** Tesseract's English model cannot read the drawn seven-segment LCD at any size (read rate
   <= 0.35, and 29-40 % format-valid misreads at h >= 20 px): pipette and torque displays of that kind need a
   seven-segment recogniser or the tool channel. DejaVu Sans digits read well only after a global Otsu threshold
   (`adaptbin`): 50 % at 4.45 [4.33, 4.58] px, 99 % at 6.1 [5.7, 6.5] px, misread 0.08 % [0.01, 0.43] (n 1300).
   Without it, short numbers at 16-30 px read in only 66-79 % of frames: Tesseract reacts to the 2 DN noise texture
   on large, short strings (a 100-image diagnostic at 20 px: 75 % as rendered, 99 % without noise, 100 % after Otsu;
   on lot and part numbers Otsu changed little, so `adaptbin` is used for digits only).
6. **Monospace is no better.** DejaVu Sans Mono: lot + part number ceiling 0.878 vs 0.896; part numbers 0.981 vs
   0.994, with a 2.3 % format-valid misread at h >= 20 px.
7. **Blur.** Motion smear halves the read rate at 0.35-0.40 x h at every tested size and direction, and almost
   nothing reads at 0.5 x h (0-7 %). Defocus is a cliff: at h = 12 px the rate is flat to sigma 1.25 px and halves
   at 1.67 [1.62, 1.70] (between the tested 1.5 and 2.0); at 16 px 2.13 [2.07, 2.18]; at 24 px 3.36 [3.28, 3.43]. Both follow the
   equivalent-size model px_eff = px / sqrt(1 + (b / s0)^2) with s0 fixed in pixels (0.71 px for Gaussian sigma,
   2.1 px for smear length; a smear of length L has a standard deviation of L / sqrt(12) = 0.29 L, so both say the
   same thing: the text reads as if it were smaller by the blur's spread over about 0.6-0.7 px). As a size-reduction
   factor, the defocus half points correspond to 0.43 (12 px) and 0.32 (16 px). The model is approximate (GOF p
   1e-5 for defocus, 0.09 for horizontal motion), and a real defocus disk has a different shape than a Gaussian.
8. **Noise, JPEG, contrast.** With 195 DN of contrast, white noise halves the read rate at sigma 33-39 DN; JPEG had no
   effect down to quality 10; contrast (at 2 DN noise) halves it between 8 and 16 DN and was harmless down to 16 DN.
9. **Codes.** zxing-cpp is the best decoder; OpenCV's QR detector needs about 1.3x the pixels per module, and
   `QRCodeDetectorAruco` more. A 3x bicubic upscale before decoding lowers every 50 % point to 0.95-1.45 ppm
   (1.1-1.2 for zxing-cpp's 2D codes), but costs 5-9 points on DataMatrix 12 x 12 at 4-6 ppm, so apply it to small
   codes only. No QR or DataMatrix misread in 2850 decodes each (<= 0.13 %); Code 128 misread 7 times in 2550 raw rotated frames (0.27 % [0.13, 0.57]): its
   mod-103 check is weak. Code 128's raw curve is not a logistic: 95 % at exactly 1.0 ppm, 0 % at 1.1-1.3, 69 % at
   1.6, then reliable from 1.8 ppm (sampling resonances of the bar widths with the pixel grid); the aligned 2D grids
   show the same effect at integer and half-integer ppm, which is why the rotated case is the headline. At 3-4 ppm
   (zxing-cpp) half the decodes are lost at a defocus sigma of 0.44-0.6 module or a smear of 1.4-1.9 modules; the sim
   applies neither blur to codes.
10. **The literature value is more pessimistic than the bench.** model.yaml's 2.75 comes from Skurowski et al. 2022
    (QR, about 0.1 at 2 ppm and 0.9 at 3.5 ppm); the bench reads QR with zxing-cpp in 98 % of raw rotated frames at
    2 ppm. Both are synthetic; the bench feeds the decoder a tight crop with a clean quiet zone, which is the easier
    task. Neither replaces the printed-chart measurement.

### What the bench did not do that model.yaml's replacement plans ask for

* Printed labels and the design camera (the B-15 half of every plan): not done; see the gaps section.
* OCR curve "6-40 px in 1 px steps, >= 200 crops per height": the bench has 4-30 px (1 px steps to 14 px, then 16,
  18, 20, 24, 30) and 100 crops per class per point (200 for lot + part numbers pooled).
* Motion blur "12-40 px, 0-1.0 x h in 0.05 steps, >= 200 crops per cell": 12 / 16 / 24 px, steps of 0.1 to 0.6, then
  0.8-1.5, 100 crops per cell. The half point is bracketed by the tested 0.3 and 0.4 at every size.
* misread_base "n >= 10,000 crops at >= 20 px": 300 per class at >= 20 px; 1300 part-number crops at >= 6.5 px.
* DataMatrix "10 x 10-14 x 14 at 1.5-4 ppm in 0.25 steps, >= 200 frames per cell": 12 x 12 (and 22 x 22), 1.5-4 ppm
  in 0.1-0.5 steps, 150 frames per cell, no camera MTF.
* Only Tesseract's tessdata_fast model was tested (tessdata_best could not be downloaded in this session).

### Suggested model.yaml values

For the item that owns `assistant/sim/model.yaml`. Values are from `bench/results/summary.json` ("suggested"),
which traces each one to a fit. They are synthetic best cases: until the printed-chart measurement exists, they bound
the real camera from the optimistic side. The bench's own blur relation gives the size penalty of an in-focus camera
whose system blur is sigma_sys px: px_eff = px / sqrt(1 + (sigma_sys / 0.71)^2), i.e. x0.82 at 0.5 px, x0.71 at 0.7
px, x0.58 at 1.0 px, which would move the 5.1 px centre to 6.2, 7.2 or 8.8 px. sigma_sys comes from a slanted-edge
MTF of the head camera (follow-up).

```yaml
# OCR: three constants instead of two (the sim's centre is now requirements ocr_min_px = 12, a requirement, not a fit)
ocr_x50_px:
  v: 5.1
  src: "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "logistic with ceiling fitted to DejaVu Sans lot + part numbers, Tesseract tessdata_fast, PSM 7, whitelist, crops < 14 px upscaled to 32 px: 5.10 [4.98, 5.24] px cap height; part numbers alone 4.97 [4.92, 5.05]; no upscaling 8.89 [8.74, 9.04] (part numbers). Ideal optics: a lower bound for a real camera."
ocr_logistic_width_px:
  v: 0.33
  src: "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "same curve, 0.33 [0.06, 0.42] px; part numbers fitted with the sim's ceiling-free form give 1.0 [0.2, 1.6]; without upscaling 0.60 [0.52, 0.69]. The 1 px height grid does not resolve widths below about 0.5 px. A real camera, label population and distance spread will widen it."
ocr_pmax:
  v: 0.81
  src: "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "read-rate ceiling for 'LOT ' + 6 chars uniform over A-Z0-9: 0.808 [0.784, 0.832]; digit-only part numbers 0.994 [0.989, 0.998]; set per string class (q = pmax * sigmoid(...)). Cause: O/0 and I/1/l confusions."

misread_base:
  v: 0.0015
  src: "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "format-valid wrong string per frame, digit-only part numbers at h >= 6.5 px: 2 / 1300 = 0.0015 [0.0004, 0.0056] (both at 20 px; h >= 20 px alone 2 / 300). Random A-Z0-9 lot numbers at h >= 20 px: 50 / 300 = 0.167 [0.129, 0.213]. Misreads repeat across frames (P = 0.84 [0.74, 0.91], bench/results/ocr_repeat.json), so the sim's independent-frame vote understates confirmed misreads about 5x."

blur_frac_max:
  v: 0.38
  src: "derived: bench/results/ocr_degrade.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "smear / cap height at which the exact-read rate halves, median of 6 half points (h 12, 16, 24 px; horizontal and vertical): range 0.35-0.40, CI envelope 0.34-0.42; each lies between the tested 0.3 and 0.4. 90 % points 0.24-0.32. Read rate above 0.5 x h: 0-0.07, not the sim's 0.2. Smooth alternative: motion_equiv_scale_px."

# defocus_px_factor: no bench value; a constant factor is not what the bench measures. Replace it with:
defocus_equiv_scale_px:
  v: 0.71
  src: "derived: bench/results/ocr_degrade.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "px_eff = px / sqrt(1 + (sigma_px / v)^2) for a Gaussian defocus of sigma_px pixels; fitted over h 12 / 16 / 24 px: 0.713 [0.703, 0.724] (GOF p 1e-5: approximate). The old factor 0.3 equals sigma = 2.3 px. With the thin-lens disk c (px) and sigma ~ c / 4 (same second moment as a uniform disk): c ~ 10 px at 90 mm -> 0.27, c ~ 40 px at 70 mm -> 0.07 (full-resolution Camera Module 3 numbers from defocus_px_factor's src; divide c by any stream downscale). A real defocus disk was not rendered."
motion_equiv_scale_px:
  v: 2.1
  src: "derived: bench/results/ocr_degrade.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "optional smooth replacement for the blur_frac_max step: px_eff = px / sqrt(1 + (L_px / v)^2), L = smear length in px; horizontal 2.09 [2.06, 2.13], vertical 2.05 [2.01, 2.08] (GOF p 0.09 / 0.001)."

barcode_min_ppm:
  v: 1.9
  src: "derived: bench/results/codes_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "decoder zxing-cpp 3.2.1. DataMatrix ECC200 12 x 12, random rotation 0-90 deg, raw frame, the sim's logistic: 1.89 [1.85, 1.92] ppm, 99 % at 2.73 [2.60, 2.86]. QR v2-M: zxing-cpp 1.42 [1.40, 1.44], OpenCV QRCodeDetector 1.82 [1.78, 1.85]. A 3x upscale before decoding: 1.1-1.2 ppm (zxing-cpp, 2D codes)."
barcode_logistic_width_ppm:
  v: 0.18
  src: "derived: bench/results/codes_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"
  note: "replaces the 0.4 hard-coded in perception.p_barcode_frame; DataMatrix 12 x 12 above: 0.18 [0.16, 0.21]"
```

`ocr_x50_px`, `ocr_pmax`, `barcode_logistic_width_ppm`, `defocus_equiv_scale_px` and `motion_equiv_scale_px` are
new names (the sim would need matching code); the others replace existing values. Structural suggestions for the
simulator (not constants): a per-class OCR ceiling; correlated frames (draw a
per-string outcome, then per-frame noise around it); motion blur and defocus for codes as well as text; and the
decoded stream's resolution, not the sensor's, in `camera_ppd` (see the mapping section).

### Detailed tables

Click a heading to expand. Columns: `L2` = the sim's logistic, `L3` = with a ceiling; "not reached" = the curve never gets there within the tested range (or below the ceiling); n/r = a CI bound not reached in the resamples. L2 fits with a 50 % point below the tested range (negative values, or widths at the 50 px bound) are curves the ceiling-free form cannot describe: read the L3 columns there. Degradation tables: the CI of an interpolated crossing is narrower than the grid when the rate jumps between two adjacent levels; the "between levels" column is then the honest statement.

<details><summary>Suggested simulator values (from summary.json)</summary>

| constant | current | bench [95 % CI] | curve | file |
|---|---|---|---|---|
| `ocr_x50_px` | 12 (`ocr_min_px`) | 5.096 [4.983, 5.241] | sans, lot+pn, adapt-format, logistic3 | bench/results/ocr_main.json |
| `ocr_logistic_width_px` | 2.0 | 0.325 [0.057, 0.422] | sans, lot+pn, adapt-format, logistic3 | bench/results/ocr_main.json |
| `ocr_pmax` | - | 0.808 [0.784, 0.832] | sans, lot (random A-Z0-9), adapt-format, logistic3 | bench/results/ocr_main.json |
| `misread_base` | 0.002 | 0.0015 [0.0004, 0.0056] | sans, pn (digits-only part numbers), adapt-format, format-valid misread per frame | bench/results/ocr_main.json |
| `blur_frac_max` | 0.3 | 0.383 | smear length / cap height at which the exact-read rate falls to half its unblurred value (model.yaml's definition); median of the 6 half points (h 12, 16, 24 px; horizontal, vertical) | bench/results/ocr_degrade.json |
| `defocus_equiv_scale_px` | 0.3 (`defocus_px_factor`) | 0.713 [0.703, 0.724] | px_eff = px / sqrt(1 + (sigma_px / v)^2), Gaussian defocus sigma in px | bench/results/ocr_degrade.json |
| `motion_equiv_scale_px` | - | 2.093 [2.060, 2.127] | px_eff = px / sqrt(1 + (L_px / v)^2), L = smear length in px (v: horizontal smear) | bench/results/ocr_degrade.json |
| `barcode_min_ppm` | 2.75 | 1.887 [1.852, 1.922] | DataMatrix 12x12 (tube ID), zxing-cpp, raw frame, random rotation, logistic2 (the sim's form) | bench/results/codes_main.json |
| `barcode_logistic_width_ppm` | 0.4 | 0.184 [0.162, 0.207] | DataMatrix 12x12 (tube ID), zxing-cpp, raw frame, random rotation, logistic2 (the sim's form) | bench/results/codes_main.json |

</details>

<details><summary>OCR, main sweep (cap height 4-30 px)</summary>

| font | strings | config | h50 (L2) px | w (L2) px | h50 (L3) px | ceiling pmax (L3) | h90 (L3) px | h99 (L3) px | format-valid misread, well resolved | any misread, well resolved | well resolved = h >= (n) | GOF p L2 / L3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sans | lot | raw-stock | 10.69 [10.10, 11.16] | 5.37 [4.63, 6.36] | 8.16 [7.79, 8.53] | 0.792 [0.761, 0.825] | not reached | not reached | 15.67 % [11.99, 20.21] | 22.00 % [17.68, 27.03] | 20+ (300) | 0 / 0.14 |
| sans | lot | raw-format | 8.44 [7.70, 9.07] | 6.27 [5.27, 7.45] | 7.10 [6.73, 7.46] | 0.817 [0.788, 0.844] | not reached | not reached | 16.67 % [12.88, 21.30] | 20.33 % [16.17, 25.25] | 20+ (300) | 0 / 0.0084 |
| sans | lot | up-stock | -6.56 [-17.60, -0.75] | 30.68 [21.13, 50.00] | 5.34 [5.00, 5.60] | 0.737 [0.714, 0.762] | not reached | not reached | 18.33 % [14.36, 23.10] | 41.67 % [36.23, 47.32] | 20+ (300) | 0 / 0 |
| sans | lot | up-format | -7.15 [-20.78, -0.85] | 28.04 [18.65, 50.00] | 5.24 [4.98, 5.48] | 0.751 [0.721, 0.775] | not reached | not reached | 20.67 % [16.47, 25.61] | 39.00 % [33.65, 44.63] | 20+ (300) | 0 / 0 |
| sans | lot | adapt-stock | 4.20 [2.03, 5.58] | 9.42 [7.74, 12.48] | 5.52 [5.26, 5.88] | 0.794 [0.771, 0.822] | not reached | not reached | 15.67 % [11.99, 20.21] | 22.00 % [17.68, 27.03] | 20+ (300) | 0 / 0.02 |
| sans | lot | adapt-format | 3.69 [2.04, 5.12] | 9.05 [7.18, 11.35] | 5.42 [5.13, 5.72] | 0.808 [0.784, 0.832] | not reached | not reached | 16.67 % [12.88, 21.30] | 20.33 % [16.17, 25.25] | 20+ (300) | 0 / 0.0052 |
| sans | pn | raw-stock | 8.97 [8.82, 9.14] | 0.90 [0.70, 1.09] | 8.89 [8.74, 9.04] | 0.992 [0.986, 0.997] | 10.3 [10.0, 10.5] | 12.6 [11.6, n/r] | 0.29 % [0.08, 1.04] | 0.86 % [0.39, 1.86] | 13+ (700) | 0 / 0.11 |
| sans | pn | raw-format | 7.18 [7.05, 7.31] | 0.83 [0.50, 1.13] | 7.11 [6.99, 7.22] | 0.992 [0.987, 0.997] | 8.0 [7.8, 8.2] | 9.4 [8.8, n/r] | 0.20 % [0.05, 0.73] | 0.80 % [0.41, 1.57] | 9.5+ (1000) | 0 / 0.079 |
| sans | pn | up-stock | 5.07 [4.64, 5.36] | 1.27 [0.32, 1.86] | 5.27 [5.15, 5.40] | 0.992 [0.987, 0.997] | 6.0 [5.7, 6.2] | 7.2 [6.6, n/r] | 0.00 % [0.00, 0.32] | 0.67 % [0.34, 1.31] | 7.5+ (1200) | 0 / 0.0061 |
| sans | pn | up-format | 4.99 [4.34, 5.09] | 0.27 [0.19, 1.59] | 4.97 [4.91, 5.07] | 0.995 [0.991, 0.998] | 5.5 [5.1, 5.7] | 6.1 [5.2, 6.7] | 0.00 % [0.00, 0.29] | 0.46 % [0.21, 1.00] | 6.5+ (1300) | 0 / 0.098 |
| sans | pn | adapt-stock | 5.23 [4.97, 5.39] | 0.96 [0.32, 1.37] | 5.28 [5.16, 5.39] | 0.994 [0.990, 0.998] | 6.0 [5.8, 6.3] | 7.1 [6.6, 8.9] | 0.17 % [0.05, 0.61] | 0.50 % [0.23, 1.09] | 7.5+ (1200) | 0 / 0.015 |
| sans | pn | adapt-format | 4.82 [4.45, 5.05] | 1.00 [0.21, 1.56] | 4.97 [4.92, 5.05] | 0.994 [0.989, 0.998] | 5.4 [5.1, 5.7] | 6.1 [5.2, n/r] | 0.15 % [0.04, 0.56] | 0.54 % [0.26, 1.11] | 6.5+ (1300) | 0 / 0.035 |
| sans | conf | raw-stock | 31.06 [28.61, 34.18] | 10.56 [9.21, 12.49] | 11.21 [9.95, 12.58] | 0.322 [0.274, 0.375] | not reached | not reached | 56.67 % [51.01, 62.15] | 69.67 % [64.24, 74.59] | 20+ (300) | 0 / 0.08 |
| sans | conf | raw-format | 31.01 [28.24, 35.01] | 11.87 [10.11, 14.29] | 10.18 [8.65, 11.89] | 0.331 [0.278, 0.389] | not reached | not reached | 60.33 % [54.70, 65.70] | 67.67 % [62.18, 72.71] | 20+ (300) | 0 / 0.088 |
| sans | conf | up-stock | 37.86 [32.64, 47.86] | 18.98 [14.98, 26.26] | 6.48 [5.81, 7.37] | 0.268 [0.242, 0.297] | not reached | not reached | 54.67 % [49.01, 60.21] | 71.33 % [65.97, 76.16] | 20+ (300) | 0 / 0.28 |
| sans | conf | up-format | 37.55 [31.80, 47.72] | 20.15 [15.50, 28.33] | 6.21 [5.53, 6.86] | 0.281 [0.259, 0.307] | not reached | not reached | 60.33 % [54.70, 65.70] | 70.33 % [64.93, 75.22] | 20+ (300) | 0 / 0.15 |
| sans | conf | adapt-stock | 35.43 [30.81, 43.26] | 17.65 [13.97, 23.88] | 6.60 [5.92, 7.78] | 0.280 [0.257, 0.318] | not reached | not reached | 56.67 % [51.01, 62.15] | 69.67 % [64.24, 74.59] | 20+ (300) | 0 / 0.13 |
| sans | conf | adapt-format | 34.74 [30.02, 43.76] | 18.34 [14.34, 25.70] | 6.31 [5.64, 7.13] | 0.292 [0.263, 0.326] | not reached | not reached | 60.33 % [54.70, 65.70] | 67.67 % [62.18, 72.71] | 20+ (300) | 0 / 0.12 |
| sans | lot+pn | raw-stock | 9.73 [9.51, 9.95] | 3.09 [2.77, 3.48] | 8.61 [8.46, 8.77] | 0.896 [0.883, 0.910] | not reached (CI from 12.7) | not reached | 8.17 % [6.23, 10.63] | 11.83 % [9.49, 14.66] | 20+ (600) | 0 / 0.3 |
| sans | lot+pn | raw-format | 7.63 [7.35, 7.89] | 3.61 [3.17, 4.06] | 7.08 [6.91, 7.26] | 0.902 [0.887, 0.915] | 12.1 [10.4, n/r] | not reached | 8.67 % [6.67, 11.19] | 11.00 % [8.74, 13.76] | 20+ (600) | 0 / 0.065 |
| sans | lot+pn | up-stock | -1.82 [-4.81, 0.51] | 11.47 [9.16, 14.19] | 5.29 [5.16, 5.42] | 0.864 [0.849, 0.877] | not reached | not reached | 9.17 % [7.11, 11.74] | 22.00 % [18.87, 25.49] | 20+ (600) | 0 / 0 |
| sans | lot+pn | up-format | -3.65 [-7.59, -1.12] | 11.86 [9.52, 15.47] | 5.00 [4.98, 5.17] | 0.867 [0.856, 0.882] | not reached | not reached | 10.33 % [8.14, 13.03] | 20.17 % [17.15, 23.56] | 20+ (600) | 0 / 0 |
| sans | lot+pn | adapt-stock | 3.25 [2.25, 4.09] | 5.82 [4.87, 6.99] | 5.36 [5.25, 5.49] | 0.892 [0.879, 0.905] | not reached (CI from 7.6) | not reached | 8.17 % [6.23, 10.63] | 11.83 % [9.49, 14.66] | 20+ (600) | 0 / 0.0018 |
| sans | lot+pn | adapt-format | 2.30 [1.07, 3.26] | 6.00 [5.09, 7.01] | 5.10 [4.98, 5.24] | 0.896 [0.883, 0.909] | not reached (CI from 6.6) | not reached | 8.67 % [6.67, 11.19] | 11.00 % [8.74, 13.76] | 20+ (600) | 0 / 5.8e-05 |
| mono | lot | raw-stock | 12.41 [11.85, 12.95] | 5.14 [4.51, 5.82] | 9.19 [8.81, 9.52] | 0.774 [0.745, 0.804] | not reached | not reached | 17.00 % [13.17, 21.66] | 23.33 % [18.90, 28.44] | 20+ (300) | 0 / 0.014 |
| mono | lot | raw-format | 10.86 [10.27, 11.47] | 5.91 [5.10, 6.86] | 8.19 [7.84, 8.55] | 0.786 [0.752, 0.816] | not reached | not reached | 17.67 % [13.77, 22.38] | 22.00 % [17.68, 27.03] | 20+ (300) | 0 / 0.0008 |
| mono | lot | up-stock | 4.43 [1.02, 6.53] | 20.01 [15.62, 28.15] | 5.76 [5.45, 6.06] | 0.700 [0.671, 0.726] | not reached | not reached | 15.33 % [11.70, 19.85] | 40.00 % [34.62, 45.64] | 20+ (300) | 0 / 7.8e-05 |
| mono | lot | up-format | 3.45 [-1.19, 5.87] | 20.53 [15.35, 30.50] | 5.67 [5.41, 5.96] | 0.706 [0.681, 0.732] | not reached | not reached | 17.33 % [13.47, 22.02] | 39.00 % [33.65, 44.63] | 20+ (300) | 0 / 2.5e-05 |
| mono | lot | adapt-stock | 6.79 [5.68, 7.68] | 8.93 [7.46, 10.84] | 6.01 [5.70, 6.39] | 0.764 [0.736, 0.794] | not reached | not reached | 17.00 % [13.17, 21.66] | 23.33 % [18.90, 28.44] | 20+ (300) | 0 / 0.093 |
| mono | lot | adapt-format | 6.35 [5.28, 7.39] | 8.79 [7.26, 10.68] | 5.96 [5.57, 6.30] | 0.775 [0.746, 0.800] | not reached | not reached | 17.67 % [13.77, 22.38] | 22.00 % [17.68, 27.03] | 20+ (300) | 0 / 0.028 |
| mono | pn | raw-stock | 6.79 [6.57, 6.96] | 1.77 [1.36, 2.28] | 6.66 [6.51, 6.81] | 0.971 [0.961, 0.980] | 7.7 [7.4, 8.0] | not reached | 1.67 % [0.71, 3.84] | 6.33 % [4.09, 9.68] | 20+ (300) | 0 / 0 |
| mono | pn | raw-format | 5.12 [4.57, 5.54] | 2.06 [1.49, 2.66] | 5.56 [5.42, 5.74] | 0.977 [0.969, 0.986] | 6.7 [6.4, 7.0] | not reached | 2.33 % [1.13, 4.74] | 6.00 % [3.83, 9.28] | 20+ (300) | 0 / 0 |
| mono | pn | up-stock | 4.37 [3.19, 5.24] | 3.04 [2.11, 4.18] | 5.65 [5.46, 5.80] | 0.976 [0.967, 0.985] | 7.1 [6.7, 7.5] | not reached | 2.67 % [1.36, 5.17] | 7.33 % [4.89, 10.85] | 20+ (300) | 0 / 0 |
| mono | pn | up-format | 3.16 [1.38, 4.38] | 3.47 [2.36, 4.85] | 5.29 [5.11, 5.45] | 0.977 [0.967, 0.986] | 7.1 [6.7, 7.4] | not reached | 3.67 % [2.06, 6.45] | 7.00 % [4.62, 10.46] | 20+ (300) | 0 / 0 |
| mono | pn | adapt-stock | 5.13 [4.45, 5.56] | 2.22 [1.62, 2.94] | 5.66 [5.50, 5.82] | 0.978 [0.969, 0.987] | 7.1 [6.8, 7.5] | not reached | 1.67 % [0.71, 3.84] | 6.33 % [4.09, 9.68] | 20+ (300) | 0 / 0 |
| mono | pn | adapt-format | 4.41 [3.49, 5.06] | 2.38 [1.74, 3.22] | 5.30 [5.12, 5.48] | 0.981 [0.974, 0.989] | 7.1 [6.7, 7.4] | not reached | 2.33 % [1.13, 4.74] | 6.00 % [3.83, 9.28] | 20+ (300) | 0 / 0 |
| mono | conf | raw-stock | 34.34 [31.41, 38.59] | 11.48 [9.87, 13.84] | 9.59 [8.84, 10.34] | 0.242 [0.215, 0.277] | not reached | not reached | 42.00 % [36.55, 47.65] | 73.33 % [68.06, 78.02] | 20+ (300) | 0 / 0.86 |
| mono | conf | raw-format | 32.84 [29.68, 37.31] | 11.89 [10.03, 14.28] | 9.26 [8.45, 10.30] | 0.271 [0.236, 0.310] | not reached | not reached | 60.00 % [54.36, 65.38] | 70.33 % [64.93, 75.22] | 20+ (300) | 0 / 0.61 |
| mono | conf | up-stock | 47.96 [38.17, 71.86] | 26.65 [19.69, 45.56] | 6.31 [5.96, 6.98] | 0.261 [0.236, 0.291] | not reached | not reached | 37.67 % [32.37, 43.27] | 75.00 % [69.80, 79.56] | 20+ (300) | 0 / 0.56 |
| mono | conf | up-format | 38.50 [32.41, 50.57] | 22.17 [17.05, 32.84] | 6.20 [5.98, 6.85] | 0.294 [0.272, 0.320] | not reached | not reached | 56.00 % [50.34, 61.51] | 69.33 % [63.90, 74.28] | 20+ (300) | 0 / 0.64 |
| mono | conf | adapt-stock | 45.47 [37.02, 61.72] | 24.12 [18.01, 37.09] | 6.03 [5.96, 6.91] | 0.251 [0.231, 0.280] | not reached | not reached | 42.00 % [36.55, 47.65] | 73.33 % [68.06, 78.02] | 20+ (300) | 0 / 0.71 |
| mono | conf | adapt-format | 40.12 [33.71, 52.19] | 22.29 [17.04, 32.13] | 6.03 [5.96, 6.79] | 0.278 [0.252, 0.306] | not reached | not reached | 60.00 % [54.36, 65.38] | 70.33 % [64.93, 75.22] | 20+ (300) | 0 / 0.76 |
| mono | lot+pn | raw-stock | 8.85 [8.56, 9.13] | 4.24 [3.74, 4.74] | 7.53 [7.26, 7.78] | 0.855 [0.834, 0.873] | not reached | not reached | 9.33 % [7.26, 11.93] | 14.83 % [12.21, 17.90] | 20+ (600) | 0 / 0 |
| mono | lot+pn | raw-format | 6.70 [6.21, 7.09] | 5.19 [4.58, 5.99] | 6.44 [6.18, 6.71] | 0.864 [0.840, 0.883] | not reached | not reached | 10.00 % [7.85, 12.66] | 14.00 % [11.45, 17.01] | 20+ (600) | 0 / 0 |
| mono | lot+pn | up-stock | 1.56 [-0.14, 3.19] | 10.84 [9.05, 12.94] | 5.69 [5.54, 5.85] | 0.838 [0.821, 0.852] | not reached | not reached | 9.00 % [6.96, 11.56] | 23.67 % [20.44, 27.23] | 20+ (600) | 0 / 0 |
| mono | lot+pn | up-format | -0.49 [-3.17, 1.30] | 12.07 [10.05, 14.80] | 5.46 [5.28, 5.64] | 0.842 [0.828, 0.859] | not reached | not reached | 10.50 % [8.29, 13.21] | 23.00 % [19.81, 26.53] | 20+ (600) | 0 / 0 |
| mono | lot+pn | adapt-stock | 4.59 [3.76, 5.33] | 6.18 [5.32, 7.19] | 5.80 [5.62, 5.97] | 0.870 [0.855, 0.884] | not reached | not reached | 9.33 % [7.26, 11.93] | 14.83 % [12.21, 17.90] | 20+ (600) | 0 / 9.3e-05 |
| mono | lot+pn | adapt-format | 3.67 [2.63, 4.47] | 6.48 [5.51, 7.58] | 5.59 [5.44, 5.79] | 0.878 [0.864, 0.895] | not reached | not reached | 10.00 % [7.85, 12.66] | 14.00 % [11.45, 17.01] | 20+ (600) | 0 / 6.8e-05 |

- confusions at h >= 16 px, sans / lot: 92 misreads, 14 with a changed length; substitutions 0->O x56, O->0 x10, I->1 x7, 5->S x3, 1->L x3, T->I x2, T->W x2, Q->9 x1; well resolved (h >= 20) read 79.7 %, with O=0 and I=l=1 folded 94.3 % [91.1, 96.4] (n 300)

- confusions at h >= 16 px, sans / pn: 6 misreads, 3 with a changed length; substitutions -->5 x1, 3->8 x1, -->2 x1, 8->6 x1, 8->5 x1; well resolved (h >= 6.5) read 99.5 %, with O=0 and I=l=1 folded 99.5 % [98.9, 99.7] (n 1300)

- confusions at h >= 16 px, sans / conf: 332 misreads, 40 with a changed length; substitutions l->I x206, 0->O x108, O->0 x62, I->1 x29, l->1 x18, 5->S x8, 1->I x5, 8->S x5; well resolved (h >= 20) read 32.3 %, with O=0 and I=l=1 folded 88.7 % [84.6, 91.8] (n 300)

- confusions at h >= 16 px, mono / lot: 114 misreads, 15 with a changed length; substitutions 0->O x50, O->0 x25, J->I x13, 0->Q x5, I->T x3, Z->2 x3, I->1 x2, 9->O x2; well resolved (h >= 20) read 78.0 %, with O=0 and I=l=1 folded 90.7 % [86.8, 93.5] (n 300)

- confusions at h >= 16 px, mono / pn: 19 misreads, 7 with a changed length; substitutions 8->6 x4, 7->/ x3, 5->3 x3, 0->9 x2, 6->0 x2, 5->9 x1, 3->2 x1, /->7 x1; well resolved (h >= 20) read 94.0 %, with O=0 and I=l=1 folded 94.0 % [90.7, 96.2] (n 300)

- confusions at h >= 16 px, mono / conf: 366 misreads, 49 with a changed length; substitutions O->0 x136, 0->O x120, l->1 x109, l->U x44, I->1 x28, I->T x16, J->I x14, l->I x13; well resolved (h >= 20) read 29.7 %, with O=0 and I=l=1 folded 74.7 % [69.5, 79.3] (n 300)


Confidence gate (sans, lot+pn, adapt-format, well resolved):


| min word conf | read kept | format-valid misread |
|---|---|---|
| 0 | 89.0 % | 8.67 % [6.67, 11.19] |
| 50 | 86.5 % | 7.33 % [5.51, 9.70] |
| 70 | 84.2 % | 7.17 % [5.36, 9.51] |
| 80 | 82.0 % | 6.00 % [4.37, 8.19] |
| 90 | 69.8 % | 3.00 % [1.91, 4.69] |

</details>

<details><summary>Instrument digits (seven-segment LCD vs DejaVu Sans digits)</summary>

| font | strings | config | h50 (L2) px | w (L2) px | h50 (L3) px | ceiling pmax (L3) | h90 (L3) px | h99 (L3) px | format-valid misread, well resolved | any misread, well resolved | well resolved = h >= (n) | GOF p L2 / L3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lcd7 | digits | raw-stock | 39.04 [34.72, 45.37] | 14.09 [11.63, 17.32] | 9.29 [8.82, 9.77] | 0.229 [0.201, 0.261] | not reached | not reached | 33.00 % [27.92, 38.51] | 79.67 % [74.75, 83.83] | 20+ (300) | 0 / 0.46 |
| lcd7 | digits | raw-format | 36.65 [32.52, 41.60] | 13.27 [11.16, 16.02] | 9.42 [8.89, 9.96] | 0.247 [0.218, 0.280] | not reached | not reached | 37.33 % [32.05, 42.93] | 68.67 % [63.21, 73.65] | 20+ (300) | 0 / 0.39 |
| lcd7 | digits | up-stock | 50.23 [40.92, 76.28] | 23.35 [17.54, 40.35] | 6.24 [5.70, 6.89] | 0.208 [0.185, 0.234] | not reached | not reached | 28.67 % [23.84, 34.03] | 78.33 % [73.33, 82.62] | 20+ (300) | 0 / 0.57 |
| lcd7 | digits | up-format | 48.33 [39.33, 69.43] | 23.70 [17.72, 38.01] | 6.35 [5.80, 6.95] | 0.228 [0.204, 0.255] | not reached | not reached | 38.00 % [32.69, 43.61] | 60.67 % [55.04, 66.03] | 20+ (300) | 0 / 0.75 |
| lcd7 | digits | adapt-stock | 55.54 [42.45, 82.00] | 26.11 [18.37, 41.16] | 6.16 [5.59, 6.85] | 0.200 [0.176, 0.224] | not reached | not reached | 33.00 % [27.92, 38.51] | 79.67 % [74.75, 83.83] | 20+ (300) | 0 / 0.35 |
| lcd7 | digits | adapt-format | 50.42 [39.78, 73.98] | 24.72 [17.59, 40.74] | 6.30 [5.70, 6.97] | 0.223 [0.198, 0.247] | not reached | not reached | 37.33 % [32.05, 42.93] | 68.67 % [63.21, 73.65] | 20+ (300) | 0 / 0.36 |
| lcd7 | digits | adaptbin-stock | 42.14 [35.87, 53.56] | 18.27 [14.09, 25.46] | 6.19 [5.45, 8.29] | 0.210 [0.187, 0.259] | not reached | not reached | 35.33 % [30.14, 40.90] | 75.67 % [70.51, 80.18] | 20+ (300) | 2e-06 / 0.062 |
| lcd7 | digits | adaptbin-format | 39.16 [33.57, 48.76] | 17.49 [13.81, 23.96] | 6.34 [5.60, 9.04] | 0.231 [0.206, 0.289] | not reached | not reached | 40.00 % [34.62, 45.64] | 68.33 % [62.87, 73.34] | 20+ (300) | 1e-06 / 0.06 |
| sans | digits | raw-stock | -2.03 [-6.56, 0.86] | 14.92 [11.49, 20.45] | 5.59 [5.41, 5.73] | 0.830 [0.812, 0.850] | not reached | not reached | 0.67 % [0.18, 2.40] | 27.33 % [22.60, 32.64] | 20+ (300) | 0 / 0 |
| sans | digits | raw-format | -2.89 [-8.94, 0.45] | 14.90 [11.28, 21.33] | 5.49 [5.32, 5.66] | 0.838 [0.819, 0.856] | not reached | not reached | 4.00 % [2.30, 6.86] | 24.67 % [20.13, 29.84] | 20+ (300) | 0 / 0 |
| sans | digits | up-stock | -48.00 [-48.00, -43.42] | 50.00 [47.34, 50.00] | -48.00 [-48.00, 4.34] | 0.774 [0.756, 0.825] | not reached | not reached | 4.67 % [2.80, 7.68] | 41.67 % [36.23, 47.32] | 20+ (300) | 0 / 0 |
| sans | digits | up-format | -48.00 [-48.00, -46.16] | 49.89 [45.80, 50.00] | 4.10 [4.06, 4.14] | 0.823 [0.806, 0.841] | not reached | not reached | 6.00 % [3.83, 9.28] | 34.67 % [29.51, 40.22] | 20+ (300) | 0 / 0 |
| sans | digits | adapt-stock | -48.00 [-48.00, -48.00] | 42.97 [39.83, 47.09] | 4.36 [4.10, 4.52] | 0.855 [0.838, 0.874] | not reached | not reached | 0.67 % [0.18, 2.40] | 27.33 % [22.60, 32.64] | 20+ (300) | 0 / 0 |
| sans | digits | adapt-format | -48.00 [-48.00, -48.00] | 41.63 [38.73, 45.07] | 4.29 [4.07, 4.44] | 0.860 [0.845, 0.876] | not reached | not reached | 4.00 % [2.30, 6.86] | 24.67 % [20.13, 29.84] | 20+ (300) | 0 / 0 |
| sans | digits | adaptbin-stock | 4.42 [4.07, 4.62] | 0.67 [0.34, 1.05] | 4.50 [4.37, 4.62] | 0.997 [0.993, 1.000] | 5.3 [5.1, 5.6] | 6.3 [5.9, 6.8] | 0.08 % [0.01, 0.43] | 0.31 % [0.12, 0.79] | 6.5+ (1300) | 0 / 0.77 |
| sans | digits | adaptbin-format | 4.45 [4.13, 4.57] | 0.39 [0.30, 0.85] | 4.45 [4.33, 4.58] | 0.999 [0.997, 1.000] | 5.2 [5.0, 5.4] | 6.1 [5.7, 6.5] | 0.08 % [0.01, 0.43] | 0.15 % [0.04, 0.56] | 6.5+ (1300) | 3e-06 / 0.86 |

</details>

<details><summary>Repeatability: 3 independent frames of each string (DejaVu Sans)</summary>

| strings | h px | config | per-frame read | per-frame format-valid misread | 2 of 3 read [CI] | 2 of 3 read if frames were independent | 2 of 3 SAME format-valid misread [CI] | frame 2 repeats frame 1's misread |
|---|---|---|---|---|---|---|---|---|
| conf | 6 | adapt-format | 12.0 % | 68.0 % | 11.0 % [6.3, 18.6] | 4.0 % | 49.0 % [39.4, 58.7] | 34 % of 88 |
| conf | 6 | adapt-stock | 11.0 % | 56.0 % | 9.0 % [4.8, 16.2] | 3.4 % | 38.0 % [29.1, 47.8] | 28 % of 90 |
| conf | 8 | adapt-format | 20.7 % | 67.3 % | 21.0 % [14.2, 30.0] | 11.0 % | 62.0 % [52.2, 70.9] | 60 % of 80 |
| conf | 8 | adapt-stock | 20.0 % | 61.0 % | 21.0 % [14.2, 30.0] | 10.4 % | 55.0 % [45.2, 64.4] | 56 % of 80 |
| conf | 10 | adapt-format | 28.3 % | 62.0 % | 29.0 % [21.0, 38.5] | 19.5 % | 59.0 % [49.2, 68.1] | 74 % of 74 |
| conf | 10 | adapt-stock | 28.3 % | 59.3 % | 29.0 % [21.0, 38.5] | 19.5 % | 57.0 % [47.2, 66.3] | 66 % of 74 |
| conf | 12 | adapt-format | 29.7 % | 58.0 % | 30.0 % [21.9, 39.6] | 21.2 % | 52.0 % [42.3, 61.5] | 69 % of 70 |
| conf | 12 | adapt-stock | 28.0 % | 53.7 % | 28.0 % [20.1, 37.5] | 19.1 % | 49.0 % [39.4, 58.7] | 68 % of 72 |
| conf | 16 | adapt-format | 29.3 % | 62.3 % | 29.0 % [21.0, 38.5] | 20.8 % | 56.0 % [46.2, 65.3] | 68 % of 71 |
| conf | 16 | adapt-stock | 28.3 % | 55.7 % | 28.0 % [20.1, 37.5] | 19.5 % | 52.0 % [42.3, 61.5] | 62 % of 72 |
| conf | 24 | adapt-format | 26.3 % | 65.3 % | 26.0 % [18.4, 35.4] | 17.2 % | 62.0 % [52.2, 70.9] | 77 % of 74 |
| conf | 24 | adapt-stock | 25.0 % | 61.7 % | 25.0 % [17.5, 34.3] | 15.6 % | 61.0 % [51.2, 70.0] | 76 % of 74 |
| lot | 6 | adapt-format | 57.3 % | 29.0 % | 57.0 % [47.2, 66.3] | 60.9 % | 21.0 % [14.2, 30.0] | 35 % of 43 |
| lot | 6 | adapt-stock | 50.7 % | 27.3 % | 52.0 % [42.3, 61.5] | 51.0 % | 21.0 % [14.2, 30.0] | 33 % of 49 |
| lot | 8 | adapt-format | 66.3 % | 26.3 % | 66.0 % [56.3, 74.5] | 73.6 % | 25.0 % [17.5, 34.3] | 69 % of 29 |
| lot | 8 | adapt-stock | 64.3 % | 24.7 % | 64.0 % [54.2, 72.7] | 70.9 % | 23.0 % [15.8, 32.2] | 61 % of 31 |
| lot | 10 | adapt-format | 85.0 % | 12.3 % | 86.0 % [77.9, 91.5] | 93.9 % | 11.0 % [6.3, 18.6] | 80 % of 15 |
| lot | 10 | adapt-stock | 84.3 % | 12.3 % | 86.0 % [77.9, 91.5] | 93.4 % | 11.0 % [6.3, 18.6] | 76 % of 17 |
| lot | 12 | adapt-format | 80.3 % | 14.7 % | 80.0 % [71.1, 86.7] | 89.9 % | 14.0 % [8.5, 22.1] | 88 % of 17 |
| lot | 12 | adapt-stock | 77.7 % | 14.3 % | 77.0 % [67.8, 84.2] | 87.3 % | 14.0 % [8.5, 22.1] | 75 % of 20 |
| lot | 16 | adapt-format | 80.0 % | 14.7 % | 81.0 % [72.2, 87.5] | 89.6 % | 14.0 % [8.5, 22.1] | 76 % of 21 |
| lot | 16 | adapt-stock | 78.7 % | 14.3 % | 80.0 % [71.1, 86.7] | 88.3 % | 14.0 % [8.5, 22.1] | 65 % of 23 |
| lot | 24 | adapt-format | 81.7 % | 15.7 % | 83.0 % [74.5, 89.1] | 91.1 % | 15.0 % [9.3, 23.3] | 94 % of 17 |
| lot | 24 | adapt-stock | 81.3 % | 15.7 % | 82.0 % [73.3, 88.3] | 90.8 % | 15.0 % [9.3, 23.3] | 94 % of 17 |
| pn | 6 | adapt-format | 97.3 % | 1.0 % | 99.0 % [94.6, 99.8] | 99.8 % | 0.0 % [0.0, 3.7] | 25 % of 4 |
| pn | 6 | adapt-stock | 88.7 % | 1.0 % | 97.0 % [91.5, 99.0] | 96.4 % | 0.0 % [0.0, 3.7] | 14 % of 14 |
| pn | 8 | adapt-format | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 8 | adapt-stock | 99.7 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 10 | adapt-format | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 10 | adapt-stock | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 12 | adapt-format | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 12 | adapt-stock | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 16 | adapt-format | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 16 | adapt-stock | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 24 | adapt-format | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |
| pn | 24 | adapt-stock | 100.0 % | 0.0 % | 100.0 % [96.3, 100.0] | 100.0 % | 0.0 % [0.0, 3.7] |  |

</details>

<details><summary>OCR degradations (DejaVu Sans lot + part numbers, adapt-format)</summary>

motion levels are smear length / cap height; contrast in DN; JPEG as quality

| series | h | sweep | rate at mildest level | level at 50 % of it [CI] | between levels | level at 90 % of it [CI] | between levels | logistic x50 [CI] |
|---|---|---|---|---|---|---|---|---|
| adapt-format | 12 | contrast | 93 % | 12.09 [11.59, 12.68] | 8 - 16 | 22.26 [15.82, 129.59] | 16 - 24 |  |
| adapt-format | 12 | defocus | 86 % | 1.67 [1.62, 1.70] | 1.5 - 2 | 1.24 [0.91, 1.34] | 1 - 1.25 | 1.58 [1.54, 1.60] |
| adapt-format | 12 | jpeg | 90 % | not reached |  | not reached |  |  |
| adapt-format | 12 | motion_h | 87 % | 0.39 [0.37, 0.41] | 0.3 - 0.4 | 0.31 [0.27, 0.32] | 0.3 - 0.4 | 0.39 [0.38, 0.40] |
| adapt-format | 12 | motion_v | 93 % | 0.37 [0.36, 0.38] | 0.3 - 0.4 | 0.30 [0.10, 0.31] | 0.3 - 0.4 | 0.38 [0.37, 0.39] |
| adapt-format | 12 | noise | 87 % | 33.44 [30.83, 35.87] | 32 - 48 | 24.27 [14.95, 25.50] | 24 - 32 |  |
| adapt-format | 16 | contrast | 95 % | 11.67 [11.41, 12.08] | 8 - 16 | 15.98 [15.51, 98.80] | 8 - 16 |  |
| adapt-format | 16 | defocus | 96 % | 2.13 [2.07, 2.18] | 2 - 2.5 | 1.50 [0.58, 1.60] | 1.5 - 2 | 2.09 [2.02, 2.14] |
| adapt-format | 16 | jpeg | 89 % | not reached |  | not reached |  |  |
| adapt-format | 16 | motion_h | 87 % | 0.40 [0.38, 0.42] | 0.3 - 0.4 | 0.31 [0.23, 0.32] | 0.3 - 0.4 | 0.40 [0.38, 0.41] |
| adapt-format | 16 | motion_v | 91 % | 0.39 [0.37, 0.40] | 0.3 - 0.4 | 0.31 [0.19, 0.32] | 0.3 - 0.4 | 0.39 [0.38, 0.41] |
| adapt-format | 16 | noise | 93 % | 39.17 [38.05, 40.00] | 32 - 48 | 28.40 [11.45, 32.82] | 24 - 32 |  |
| adapt-format | 24 | contrast | 92 % | 11.72 [11.45, 12.19] | 8 - 16 | 15.91 [15.26, 131.83] | 8 - 16 |  |
| adapt-format | 24 | defocus | 95 % | 3.36 [3.28, 3.43] | 3 - 4 | 2.19 [1.31, 2.67] | 2 - 2.5 | 3.19 [3.08, 3.23] |
| adapt-format | 24 | jpeg | 88 % | not reached |  | not reached |  |  |
| adapt-format | 24 | motion_h | 84 % | 0.38 [0.37, 0.40] | 0.3 - 0.4 | 0.32 [0.30, 0.32] | 0.3 - 0.4 | 0.39 [0.38, 0.40] |
| adapt-format | 24 | motion_v | 92 % | 0.35 [0.34, 0.36] | 0.3 - 0.4 | 0.24 [0.18, 0.30] | 0.2 - 0.3 | 0.35 [0.33, 0.36] |
| adapt-format | 24 | noise | 86 % | 39.38 [38.37, 39.97] | 32 - 48 | 32.49 [28.65, 33.55] | 32 - 48 |  |

- equivalent-size model, defocus (adapt-format): absolute s0 = 0.713 [0.703, 0.724] px (NLL 971.2, GOF p 1.2e-05); relative c = 0.052 [0.051, 0.053] x h (NLL 1323.6, GOF p 0); preferred: absolute

- equivalent-size model, motion_h (adapt-format): absolute s0 = 2.093 [2.060, 2.127] px (NLL 650.5, GOF p 0.087); relative c = 0.132 [0.128, 0.135] x h (NLL 1166.7, GOF p 0); preferred: absolute

- equivalent-size model, motion_v (adapt-format): absolute s0 = 2.045 [2.006, 2.082] px (NLL 699.9, GOF p 0.001); relative c = 0.131 [0.127, 0.135] x h (NLL 1218.8, GOF p 0); preferred: absolute

</details>

<details><summary>Codes vs pixels per module, rotated (2D: 0-90 deg, Code 128: +-5 deg)</summary>

| symbology | decoder | pipeline | ppm50 (L2) | w (L2) | ppm99 (L2) | ceiling (L3) | ppm99 (L3) | misreads / decodes | GOF p L2 / L3 |
|---|---|---|---|---|---|---|---|---|---|
| c128 | zxing | raw | 1.40 [1.39, 1.41] | 0.20 [0.19, 0.21] | 2.31 [2.28, 2.35] | 1.000 [1.000, 1.000] | 2.31 [2.27, 2.35] | 7 / 2550 | 0 / 0 |
| c128 | zxing | up3 | 0.95 [0.95, 0.96] | 0.02 [0.02, 0.02] | 1.05 [1.04, 1.05] | 1.000 [0.999, 1.000] | 1.05 [1.04, 1.05] | 0 / 2550 | 0.0021 / 0.0012 |
| dm_part | zxing | raw | 1.73 [1.70, 1.75] | 0.13 [0.10, 0.16] | 2.31 [2.19, 2.47] | 0.990 [0.984, 0.996] | 2.43 [2.14, n/r] | 0 / 2850 | 0 / 0.6 |
| dm_part | zxing | up3 | 1.17 [1.16, 1.18] | 0.14 [0.09, 0.21] | 1.83 [1.55, 2.14] | 0.980 [0.974, 0.986] | not reached | 0 / 2850 | 0 / 0.21 |
| dm_tube | zxing | raw | 1.89 [1.85, 1.92] | 0.18 [0.16, 0.21] | 2.73 [2.60, 2.86] | 0.984 [0.975, 0.993] | not reached (CI from 2.72) | 0 / 2850 | 0 / 0.0014 |
| dm_tube | zxing | up3 | 1.11 [1.05, 1.16] | 0.46 [0.35, 0.60] | 3.25 [2.77, 3.78] | 0.961 [0.952, 0.968] | not reached | 0 / 2850 | 0 / 1.5e-05 |
| qr | opencv | raw | 1.82 [1.78, 1.85] | 0.18 [0.16, 0.20] | 2.65 [2.52, 2.78] | 0.990 [0.982, 0.999] | not reached (CI from 2.54) | 0 / 2850 | 0 / 0 |
| qr | opencv | up3 | 1.33 [1.31, 1.34] | 0.08 [0.06, 0.10] | 1.69 [1.62, 1.77] | 0.995 [0.990, 0.998] | 1.65 [1.59, n/r] | 0 / 2850 | 0 / 0.00017 |
| qr | opencv_aruco | raw | 2.19 [2.15, 2.23] | 0.26 [0.24, 0.28] | 3.37 [3.24, 3.50] | 0.978 [0.947, 0.995] | not reached (CI from 3.42) | 0 / 2850 | 0 / 0 |
| qr | opencv_aruco | up3 | 1.45 [1.43, 1.47] | 0.12 [0.11, 0.13] | 2.00 [1.92, 2.07] | 0.995 [0.988, 1.000] | 2.00 [1.92, n/r] | 0 / 2850 | 0 / 0 |
| qr | zxing | raw | 1.42 [1.40, 1.44] | 0.13 [0.11, 0.15] | 2.01 [1.93, 2.11] | 0.990 [0.982, 0.996] | not reached (CI from 1.93) | 0 / 2850 | 0 / 0 |
| qr | zxing | up3 | 1.12 [1.11, 1.13] | 0.02 [0.02, 0.03] | 1.23 [1.21, 1.25] | 1.000 [1.000, 1.000] | 1.23 [1.21, 1.25] | 0 / 2850 | 1 / 1 |

</details>

<details><summary>Codes vs pixels per module, module grid aligned with the pixels (best case)</summary>

| symbology | decoder | pipeline | ppm50 (L2) | w (L2) | ppm99 (L2) | ceiling (L3) | ppm99 (L3) | misreads / decodes | GOF p L2 / L3 |
|---|---|---|---|---|---|---|---|---|---|
| c128 | zxing | raw | 1.55 [1.54, 1.57] | 0.22 [0.21, 0.23] | 2.56 [2.51, 2.61] | 1.000 [1.000, 1.000] | 2.56 [2.51, 2.61] | 1 / 2550 | 0 / 0 |
| c128 | zxing | up3 | 1.02 [1.01, 1.03] | 0.05 [0.05, 0.05] | 1.25 [1.22, 1.27] | 1.000 [1.000, 1.000] | 1.25 [1.22, 1.27] | 0 / 2550 | 0 / 0 |
| dm_part | zxing | raw | 1.58 [1.56, 1.61] | 0.19 [0.17, 0.21] | 2.45 [2.37, 2.54] | 1.000 [0.999, 1.000] | 2.45 [2.36, 2.54] | 0 / 2850 | 0 / 0 |
| dm_part | zxing | up3 | 1.11 [1.10, 1.12] | 0.05 [0.05, 0.06] | 1.35 [1.33, 1.37] | 1.000 [1.000, 1.000] | 1.35 [1.33, 1.36] | 0 / 2850 | 0 / 0 |
| dm_tube | zxing | raw | 1.68 [1.65, 1.71] | 0.20 [0.18, 0.23] | 2.62 [2.50, 2.76] | 0.997 [0.994, 1.000] | 2.58 [2.49, 2.71] | 0 / 2850 | 0 / 0 |
| dm_tube | zxing | up3 | 1.12 [1.11, 1.13] | 0.06 [0.05, 0.06] | 1.38 [1.35, 1.41] | 1.000 [1.000, 1.000] | 1.38 [1.35, 1.41] | 0 / 2850 | 0.00057 / 0.00033 |
| qr | opencv | raw | 2.00 [1.96, 2.03] | 0.18 [0.16, 0.20] | 2.82 [2.69, 2.95] | 0.968 [0.957, 0.978] | not reached | 0 / 2850 | 0 / 5e-06 |
| qr | opencv | up3 | 1.36 [1.35, 1.38] | 0.11 [0.09, 0.13] | 1.87 [1.77, 1.97] | 0.996 [0.991, 0.999] | 1.83 [1.76, 1.99] | 0 / 2850 | 0 / 0 |
| qr | opencv_aruco | raw | 2.24 [2.19, 2.29] | 0.32 [0.29, 0.35] | 3.72 [3.52, 3.91] | 0.887 [0.870, 0.906] | not reached | 0 / 2850 | 0 / 0 |
| qr | opencv_aruco | up3 | 1.54 [1.51, 1.57] | 0.20 [0.17, 0.22] | 2.45 [2.31, 2.59] | 0.976 [0.968, 0.985] | not reached | 0 / 2850 | 0 / 0 |
| qr | zxing | raw | 1.23 [1.21, 1.24] | 0.12 [0.11, 0.12] | 1.76 [1.71, 1.80] | 1.000 [0.999, 1.000] | 1.76 [1.71, 1.80] | 0 / 2850 | 0 / 0 |
| qr | zxing | up3 | 1.06 [1.04, 1.07] | 0.05 [0.05, 0.06] | 1.31 [1.28, 1.33] | 1.000 [1.000, 1.000] | 1.31 [1.28, 1.33] | 0 / 2850 | 0 / 0 |

</details>

<details><summary>Code degradations (rotated, raw frames)</summary>

motion levels are smear length / module; defocus in px

| series | ppm | sweep | rate at mildest level | level at 50 % of it [CI] | between levels | level at 90 % of it [CI] | between levels | logistic x50 [CI] |
|---|---|---|---|---|---|---|---|---|
| c128 / zxing | 2 | contrast | 100 % | 19.73 [19.60, 19.96] | 16 - 24 | 23.34 [23.05, 23.82] | 16 - 24 |  |
| c128 / zxing | 2 | defocus | 100 % | 1.23 [1.20, 1.29] | 1 - 1.25 | 1.05 [1.04, 1.06] | 1 - 1.25 | 1.25 [1.24, 1.26] |
| c128 / zxing | 2 | jpeg | 100 % | 7.89 [7.55, 8.33] | 5 - 10 | 15.00 [9.90, 17.33] | 10 - 20 |  |
| c128 / zxing | 2 | motion_h | 100 % | 1.57 [1.45, 1.64] | 1.5 - 2 | 1.12 [1.09, 1.17] | 1 - 1.5 | 1.51 [1.50, 1.52] |
| c128 / zxing | 2 | noise | 100 % | 18.96 [18.26, 19.54] | 16 - 24 | 11.69 [10.40, 14.86] | 8 - 16 |  |
| c128 / zxing | 3 | contrast | 100 % | 19.53 [19.39, 19.60] | 16 - 24 | 23.03 [22.98, 23.05] | 16 - 24 |  |
| c128 / zxing | 3 | defocus | 100 % | 1.79 [1.77, 1.83] | 1.5 - 2 | 1.56 [1.55, 1.57] | 1.5 - 2 | 1.96 [1.95, 1.97] |
| c128 / zxing | 3 | jpeg | 100 % | not reached |  | not reached |  |  |
| c128 / zxing | 3 | motion_h | 100 % | 1.75 [1.75, 1.76] | 1.5 - 2 | 1.55 [1.55, 1.55] | 1.5 - 2 | 1.92 [1.75, 1.95] |
| c128 / zxing | 3 | noise | 100 % | not reached |  | 48.00 [22.40, 50.91] | 32 - 48 |  |
| c128 / zxing | 4 | contrast | 100 % | 19.60 [19.60, 19.60] | 16 - 24 | 23.05 [23.05, 23.05] | 16 - 24 |  |
| c128 / zxing | 4 | defocus | 100 % | 2.09 [2.00, 2.16] | 2 - 2.5 | 1.63 [1.60, 1.69] | 1.5 - 2 | 2.01 [2.00, 2.02] |
| c128 / zxing | 4 | jpeg | 100 % | 5.56 [n/r, 6.57] | 5 - 10 | 10.00 [9.29, 14.55] | 10 - 20 |  |
| c128 / zxing | 4 | motion_h | 100 % | 1.38 [1.31, 1.44] | 1 - 1.5 | 1.07 [1.06, 1.09] | 1 - 1.5 | 1.49 [1.47, 1.50] |
| c128 / zxing | 4 | noise | 100 % | 18.70 [17.53, 19.33] | 16 - 24 | 11.20 [10.29, 13.33] | 8 - 16 |  |
| dm_tube / zxing | 2 | contrast | 88 % | 13.14 [12.11, 14.89] | 8 - 16 | 22.75 [18.63, 111.78] | 16 - 24 |  |
| dm_tube / zxing | 2 | defocus | 83 % | 0.63 [0.56, 0.67] | 0.6 - 0.8 | 0.17 [0.10, 0.43] | 0 - 0.4 | 0.63 [0.54, 0.68] |
| dm_tube / zxing | 2 | jpeg | 88 % | 9.54 [8.43, 12.33] | 5 - 10 | 77.92 [18.73, 87.27] | 75 - 100 |  |
| dm_tube / zxing | 2 | motion_h | 83 % | 1.08 [0.88, 1.34] | 1 - 1.5 | 0.21 [0.11, 0.63] | 0 - 0.25 | 1.07 [0.86, 1.27] |
| dm_tube / zxing | 2 | noise | 75 % | 31.17 [28.53, 35.36] | 24 - 32 | 20.93 [7.96, 25.44] | 16 - 24 |  |
| dm_tube / zxing | 3 | contrast | 98 % | 11.45 [11.33, 11.72] | 8 - 16 | 15.26 [14.93, 16.00] | 8 - 16 |  |
| dm_tube / zxing | 3 | defocus | 98 % | 1.33 [1.30, 1.35] | 1.25 - 1.5 | 1.09 [1.05, 1.15] | 1 - 1.25 | 1.27 [1.26, 1.29] |
| dm_tube / zxing | 3 | jpeg | 98 % | not reached |  | 7.21 [n/r, 9.17] | 5 - 10 |  |
| dm_tube / zxing | 3 | motion_h | 97 % | 1.69 [1.56, 1.77] | 1.5 - 2 | 0.82 [0.43, 1.08] | 0.75 - 1 | 1.64 [1.49, 1.78] |
| dm_tube / zxing | 3 | noise | 98 % | 43.06 [41.08, 46.00] | 32 - 48 | 31.84 [26.88, 33.55] | 24 - 32 |  |
| dm_tube / zxing | 4 | contrast | 100 % | 11.38 [11.31, 11.52] | 8 - 16 | 15.09 [14.93, 15.43] | 8 - 16 |  |
| dm_tube / zxing | 4 | defocus | 100 % | 1.75 [1.74, 1.77] | 1.5 - 2 | 1.54 [1.53, 1.55] | 1.5 - 2 | 1.80 [1.62, 1.95] |
| dm_tube / zxing | 4 | jpeg | 98 % | not reached |  | not reached |  |  |
| dm_tube / zxing | 4 | motion_h | 100 % | 1.86 [1.77, 1.98] | 1.5 - 2 | 1.21 [0.95, 1.52] | 1 - 1.5 | 1.86 [1.77, 1.97] |
| dm_tube / zxing | 4 | noise | 98 % | 43.03 [40.98, 45.58] | 32 - 48 | 32.82 [27.56, 33.96] | 32 - 48 |  |
| qr / opencv | 2 | contrast | 82 % | 14.53 [12.82, 17.07] | 8 - 16 | 23.20 [21.40, 37.87] | 16 - 24 |  |
| qr / opencv | 2 | defocus | 83 % | 0.47 [0.42, 0.51] | 0.4 - 0.6 | 0.14 [0.09, 0.40] | 0 - 0.4 | 0.46 [0.42, 0.52] |
| qr / opencv | 2 | jpeg | 82 % | 24.17 [19.23, 28.75] | 20 - 30 | 49.08 [40.33, 73.75] | 30 - 50 |  |
| qr / opencv | 2 | motion_h | 82 % | 1.01 [0.91, 1.11] | 1 - 1.5 | 0.70 [0.20, 0.81] | 0.5 - 0.75 | 1.00 [0.94, 1.06] |
| qr / opencv | 2 | noise | 82 % | 25.26 [21.87, 27.22] | 24 - 32 | 11.55 [5.80, 16.55] | 8 - 16 |  |
| qr / opencv | 3 | contrast | 98 % | 12.20 [11.68, 12.98] | 8 - 16 | 19.55 [15.80, 21.37] | 16 - 24 |  |
| qr / opencv | 3 | defocus | 95 % | 1.04 [0.98, 1.08] | 1 - 1.25 | 0.83 [0.74, 0.86] | 0.8 - 1 | 1.02 [0.99, 1.03] |
| qr / opencv | 3 | jpeg | 97 % | 6.12 [5.00, 6.97] | 5 - 10 | 20.25 [9.65, 30.00] | 20 - 30 |  |
| qr / opencv | 3 | motion_h | 100 % | 1.28 [1.25, 1.31] | 1 - 1.5 | 1.03 [0.96, 1.05] | 1 - 1.5 | 1.32 [1.24, 1.46] |
| qr / opencv | 3 | noise | 98 % | 40.00 [37.33, 42.43] | 32 - 48 | 21.90 [19.14, 25.89] | 16 - 24 |  |
| qr / opencv | 4 | contrast | 100 % | 12.34 [11.76, 13.13] | 8 - 16 | 19.60 [16.00, 20.97] | 16 - 24 |  |
| qr / opencv | 4 | defocus | 100 % | 1.44 [1.40, 1.48] | 1.25 - 1.5 | 1.27 [1.25, 1.29] | 1.25 - 1.5 | 1.45 [1.42, 1.49] |
| qr / opencv | 4 | jpeg | 100 % | not reached |  | 6.36 [n/r, 7.93] | 5 - 10 |  |
| qr / opencv | 4 | motion_h | 98 % | 1.39 [1.31, 1.50] | 1 - 1.5 | 1.05 [1.00, 1.09] | 1 - 1.5 | 1.43 [1.36, 1.50] |
| qr / opencv | 4 | noise | 98 % | 46.31 [42.84, 50.51] | 32 - 48 | 31.12 [26.67, 34.04] | 24 - 32 |  |
| qr / zxing | 2 | contrast | 98 % | 11.77 [11.47, 12.27] | 8 - 16 | 16.13 [15.26, 20.97] | 16 - 24 |  |
| qr / zxing | 2 | defocus | 98 % | 0.89 [0.89, 0.90] | 0.8 - 1 | 0.81 [0.66, 0.82] | 0.8 - 1 | 0.87 [0.84, 0.90] |
| qr / zxing | 2 | jpeg | 97 % | 7.65 [7.38, 7.96] | 5 - 10 | 10.33 [9.63, 22.33] | 10 - 20 |  |
| qr / zxing | 2 | motion_h | 95 % | 1.76 [1.73, 1.78] | 1.5 - 2 | 1.54 [1.50, 1.55] | 1.5 - 2 | 1.78 [1.59, 1.94] |
| qr / zxing | 2 | noise | 98 % | 26.32 [23.22, 28.24] | 24 - 32 | 13.07 [6.67, 17.20] | 8 - 16 |  |
| qr / zxing | 3 | contrast | 100 % | 11.31 [11.31, 11.31] | 8 - 16 | 14.93 [14.93, 14.93] | 8 - 16 |  |
| qr / zxing | 3 | defocus | 100 % | 1.38 [1.38, 1.40] | 1.25 - 1.5 | 1.27 [1.26, 1.28] | 1.25 - 1.5 | 1.41 [1.38, 1.46] |
| qr / zxing | 3 | jpeg | 100 % | not reached |  | not reached |  |  |
| qr / zxing | 3 | motion_h | 100 % | 1.79 [1.77, 1.83] | 1.5 - 2 | 1.56 [1.55, 1.57] | 1.5 - 2 | 1.97 [1.95, 1.98] |
| qr / zxing | 3 | noise | 100 % | 41.60 [40.36, 43.20] | 32 - 48 | 33.07 [30.67, 33.82] | 32 - 48 |  |
| qr / zxing | 4 | contrast | 100 % | 11.31 [11.31, 11.31] | 8 - 16 | 14.93 [14.93, 14.93] | 8 - 16 |  |
| qr / zxing | 4 | defocus | 100 % | 1.87 [1.82, 1.95] | 1.5 - 2 | 1.57 [1.56, 1.59] | 1.5 - 2 | 1.98 [1.97, 1.99] |
| qr / zxing | 4 | jpeg | 100 % | not reached |  | not reached |  |  |
| qr / zxing | 4 | motion_h | 100 % | 1.85 [1.80, 1.92] | 1.5 - 2 | 1.57 [1.56, 1.58] | 1.5 - 2 | 1.98 [1.97, 1.99] |
| qr / zxing | 4 | noise | 100 % | 42.93 [41.39, 45.18] | 32 - 48 | 33.56 [32.42, 34.34] | 32 - 48 |  |

</details>

### Runtime

Full run in the 4-CPU container this was built in, shared with other agents (load average about 14 throughout), with
the default 2 workers: **34 min 45 s wall, 53 min 31 s user CPU**. Collection took 26.7 min (`ocr_main` 345 s,
`ocr_digits` 89 s, `ocr_degrade` 341 s, `ocr_repeat` 66 s, `codes_main` 338 s, `codes_degrade` 423 s; the per-run
record is `meta.runtime_s` in each JSON), fits and bootstraps 7.9 min. The work is CPU-bound and runs in the pool
(single-threaded Tesseract per worker, bootstraps fanned out), so on 4 dedicated CPUs with `--workers 4` it should
take about 53.5 / 4 = 13-14 min plus serial overhead, i.e. about the 15 min target. That estimate was **not
measured**: no idle 4-CPU machine was available. `--quick` runs in about 40 s alone (82 s next to a full
re-analysis); `--analyse-only` refits everything from `results/raw/` in about 8 min. If the full run is too slow
on the target machine, lower `n_codes` and `n_code_deg` in `FULL` first (codes are half the collection time).

Sample sizes per point (`FULL` in `run_bench.py`): 100 strings per class, font and height for the main OCR sweep
(each image is read by all 6 configurations, so 200 per point for lot + part numbers pooled); 100 per font and
height for instrument digits (8 configurations); 50 per class (100 pooled) on the OCR degradation sweeps; 100 strings x 3 frames for repeatability; 150
symbols per symbology, module size and orientation for codes (each decoded by every decoder on raw and 3x frames);
60 on the code degradation sweeps (QR, DataMatrix 12 x 12 and Code 128 at 2, 3 and 4 ppm). Bootstrap: 1000 resamples for the headline curve, 400 elsewhere.

## How to run

```
cd arglasses
bash tools/setup.sh                       # numpy, scipy, matplotlib, pillow, opencv, tesseract
python3 -m pip install -r bench/requirements.txt    # zxing-cpp (DataMatrix, Code 128; QR cross-check)
python3 -m pytest -q bench/tests          # 30 fast tests (about 10 s); not in pyproject's testpaths
python3 -m bench.run_bench                # full run -> bench/results/ (see Runtime)
python3 -m bench.run_bench --quick        # smoke run: a few conditions, tiny n, temp dir, about 40 s
python3 -m bench.run_bench --only ocr_digits          # one experiment; summary.json and plots are rebuilt
python3 -m bench.run_bench --analyse-only             # refit and replot from bench/results/raw/*.csv.gz
python3 -m bench.report                   # the Markdown tables below, from the JSON
```

The pool uses `cpu_count - 2` workers (at least 1) by default (`--workers N` to change). Every worker, and every
Tesseract subprocess, is single-threaded (`OMP_THREAD_LIMIT=1`, `cv2.setNumThreads(1)`), so the bench does not
oversubscribe a shared machine. Without `zxing-cpp` the bench still runs: QR is decoded by OpenCV only, DataMatrix
and Code 128 are skipped. Without Tesseract the OCR experiments are skipped.

Every sample's random generator is seeded from (`BASE_SEED`, experiment, condition, sample index), so the results do
not depend on the number of workers or the order in which jobs finish: a rerun reproduces every JSON value except
the runtime and date fields.

## Method

### Rendering (`render.py`)

Each target is drawn once at high resolution and then sampled into the output image the way a camera would:

1. A high-resolution master. Text is drawn by FreeType (Pillow) at a cap height of at least 128 px. A code's module
   matrix (from the zxing-cpp encoder) is drawn nearest-neighbour at 4-16 hi-res px per output px, with an in-plane
   rotation if asked. The master sits at a random sub-pixel phase.
2. Area resampling (`cv2.INTER_AREA`) to a 4x supersampled grid of the output.
3. Optical degradations on that 4x grid: Gaussian defocus (sigma in output px) and linear motion blur (a line kernel
   of length L output px, horizontal or vertical).
4. A 4:1 box average to the output grid: an ideal pixel with 100 % fill factor.
5. Grey levels: ink 30, paper 225 (8-bit DN, contrast 195 DN), then additive Gaussian sensor noise (sigma 2 DN in
   every image unless the noise sweep changes it), 8-bit quantisation, and optional JPEG.

The controlled variable is the **cap height** (the height of a flat capital such as "H") in output pixels for text,
the digit height for seven-segment readings, and the **module size** in output pixels (pixels per module, ppm) for
codes; for Code 128 the module is the narrow bar width (X dimension). The renderer returns the achieved size; it
matches the request within 0.01 px for text (checked by `bench/tests`, which measure the ink height in the image).

| Target | Content (seeded random) | Fonts / symbology |
|---|---|---|
| `lot` | `LOT ` + 6 chars uniform over A-Z0-9, e.g. `LOT 4F27A9` | DejaVu Sans; DejaVu Sans Mono |
| `pn` | `P/N dd-ddddd-dd`, e.g. `P/N 65-90305-17` | as above |
| `conf` | 6-10 chars, 60 % drawn from the confusable set `0 O 1 I l 5 S 8 B`, the rest from other letters and digits | as above |
| `digits` | an instrument reading `dd.d` or `ddd.d` (torque 45.0, volume 200.0) | a drawn seven-segment LCD; DejaVu Sans digits |
| `qr` | `LOT xxxxxx EXP yyyy-mm` (22 chars) | QR, EC level M, version 2 (25 x 25 modules), quiet zone 4 |
| `dm_tube` | 10-digit tube ID | DataMatrix ECC200 12 x 12, quiet zone 1 |
| `dm_part` | `MFR ddddd*PNR dd-ddddd-dd*SER ddddddd` (an ATA Spec 2000-style string, illustrative) | DataMatrix ECC200 22 x 22 |
| `c128` | `P/N dd-ddddd-dd` | Code 128 (200 modules), bar height 15 % of the length, quiet zone 10 |

No condensed font is installed in the container (`fc-list`), so the second face is the monospace DejaVu Sans Mono.
Text crops have a white margin of max(cap height, 6) px, which is what a text-line detector's crop would give. Text is
not rotated. Codes are rendered "aligned" (module grid parallel to the pixel grid, the best case) and "rotated" (2D
codes uniformly 0-90 deg, Code 128 uniformly within +-5 deg; see the Code 128 note in the findings).

### Decoders and outcomes (`decode.py`)

* **Tesseract 5.3.4** (CLI, batched through an image list; each image is its own page), `--oem 1` (LSTM; the
  installed `eng.traineddata` is the 4.1 MB tessdata_fast model, sha256 in the JSON meta), `--psm 7` (one text
  line), `--dpi 300` (it changed nothing in a pilot). Two modes:
  * `stock`: defaults (English dictionaries on, all characters allowed);
  * `format`: `tessedit_char_whitelist` = the class's characters plus space, and `load_system_dawg=0`,
    `load_freq_dawg=0`. This is fair because the assistant knows the expected format. (The space must be in the
    whitelist: without it Tesseract 5.3.4 merges the line into one word and reports its confidence as 0.)

  And three pre-processing pipelines:
  * `raw`: the crop as rendered;
  * `up`: bicubic upscale so that the cap height is 32 px, when it is smaller (about 10 pt at 300 dpi, what
    Tesseract's documentation asks for);
  * `adapt`: `up` only when the cap height is below 14 px, else `raw`; and, for instrument readings only, `adaptbin`
    = `adapt` + a global Otsu threshold. Why these two exist is in the findings. **The headline OCR configuration is
    `adapt-format`.**
* **OpenCV 4.12** `cv2.QRCodeDetector` and `cv2.QRCodeDetectorAruco` (QR). OpenCV's `cv2.barcode.BarcodeDetector`
  decodes only EAN-8/13 and UPC-A/E: it localises Code 128 but returns an empty string, and OpenCV has no DataMatrix
  decoder.
* **zxing-cpp 3.2.1** (`pip install zxing-cpp`) for QR, DataMatrix and Code 128. It could be pip-installed and used,
  so DataMatrix is included. pylibdmtx would need the system libdmtx, which is not installed.
* Each code is decoded from the raw frame and from a 3x bicubic upscale (`up3`).

Each decode is classified against the known truth (text: compared after removing all whitespace, case-sensitive):
**read** (exact match), **no read** (empty string), **misread** (a non-empty wrong string), and
**format-valid misread** (a misread that still matches the class's format, e.g. `^LOT[A-Z0-9]{6}$`; a format check
cannot reject it, so it is the misread that reaches the error checker and raises a false alarm). Tesseract's
per-word confidence is stored, so a confidence gate can be evaluated afterwards. A "look-alikes folded" read rate
(O = 0, I = l = 1) is also reported: what a checker that compares the read with an expected value could accept.

### Fits (`stats.py`)

* Per point: n, read / no-read / misread / format-valid misread counts with Wilson 95 % intervals.
* `logistic2`: p = 1 / (1 + exp(-(x - x50) / w)), the simulator's own form (x = cap height px or ppm).
  `logistic3`: the same with a ceiling, p = pmax / (1 + exp(-(x - x50) / w)), because a decoder that confuses some
  glyphs never reaches 1. Both are binomial maximum-likelihood fits. The quoted x90 and x99 are absolute rates
  (0.90, 0.99): under `logistic3` they do not exist when pmax <= 0.9 or 0.99 ("not reached").
* CIs: percentile bootstrap (1000 resamples for the headline curves, 400 otherwise). Each point's count is resampled
  Binomial(n, k/n) and the model is refitted. A deviance goodness-of-fit p-value is reported for every fit.
* Misread rate "well resolved": pooled over all points at or above the `logistic3` h99 (rounded up to 0.5 px);
  when h99 is not reached, over h >= 20 px (the plateau).
* Degradation sweeps: the level at which the read rate falls to 50 % (and to 90 %) of its rate at the mildest level,
  from an isotonic (non-increasing) fit with linear interpolation, bootstrap CIs. The two tested levels the crossing
  lies between are reported too: when the rate drops from near baseline to near zero between two adjacent levels,
  the interpolated value and its CI are set by the grid, and only the bracket is data. Defocus and motion also get a
  decreasing `logistic3` fit.
* Equivalent-size model for blur: p(h, b) = Pclean(h * f) with f = 1 / sqrt(1 + (b / s)^2), Pclean = the clean
  `logistic3` curve. Two forms compete: s = s0 px (a blur of fixed pixel size costs the same fraction of the size at
  every h, which is what a constant `defocus_px_factor` assumes), and s = c * h (blur matters only as a share of the
  character height).

## Mapping the bench to the head camera

The bench's x axis is pixels **in the frame the decoder receives**. For a rectilinear (pinhole) camera whose decoded
frame is `N_h` pixels wide with horizontal field of view `HFOV`:

```
f_px    = (N_h / 2) / tan(HFOV / 2)                  focal length in pixels
h_px    = f_px * s_mm / d_mm * cos(tilt)             cap height of characters s_mm tall at distance d_mm
ppm     = f_px * m_mm / d_mm                         pixels per module for a module (or Code 128 X dimension) m_mm
s_mm    = h_req * d_mm / f_px                        character size needed for a required h_req
L_px    = f_px * (omega_dps * pi / 180) * t_exp_s    motion smear for head rotation omega during exposure t_exp
blur    = L_px / h_px                                compare with the bench's motion half point
sigma   ~ c_px / 4                                   Gaussian sigma with the same second moment as a defocus disk
c_px    = (f_mm^2 / (N * (d_f - f_mm))) * |d - d_f| / d / pixel_pitch_mm   defocus disk diameter (thin lens, f-number N,
                                                     focused at d_f, object at d; scale by any binning of the stream)
```

`d_mm` is measured along the optical axis; `tilt` is the label's tilt away from facing the camera (foreshortening).
On a rectilinear lens the magnification of a plane facing the camera is the same across the field, so the formula
holds off-axis too, but the lens MTF does not (see the gaps).

Two traps for the simulator (B-15):

* **Use the decoded stream's width, not the sensor's.** The LoFi placeholder camera (IMX708, 4608 px, 66 deg,
  `designs/lofi/params.yaml`, ASSUMED) gives f_px = 3548 at full resolution: a 2 mm character at 400 mm is
  17.7 px and a 0.3 mm module is 2.66 ppm. From a 1920 px video stream the same camera gives f_px = 1478: 7.4 px and
  1.11 ppm. A 3.5 mm pipette digit at 300 mm is 41.4 px at full resolution and 17.2 px at 1920 px.
* **`calc/metrics.char_px` uses the average pixels per degree (N_h / HFOV).** At the centre of a rectilinear image
  that overstates the pixels by tan(HFOV/2) / (HFOV/2 in rad): 1.04x at 40 deg, 1.13x at 66 deg (17.7 px becomes
  20.0 px for the example above), 1.15x at 70 deg, 1.37x at 100 deg. The bench's x axis is real image pixels, so
  feed it f_px-based pixel counts.

## What a synthetic bench does not capture

Each gap below makes the real camera need **more** pixels than the bench says, or adds failure modes the bench
cannot see. The common real-camera follow-up is a **printed target chart**: the same string classes (generated by
`render.make_string` from a listed seed) at cap heights of 0.8-3.0 mm, and QR / DataMatrix / Code 128 at module
sizes of 0.10-0.50 mm, printed at 600 dpi (and on the label printer the lab or hangar actually uses), mounted flat.
Photograph it with the **actual head camera, in the video mode the runtime uses**, on a rail at measured distances
(150-800 mm, at least 8 distances), 30 frames per distance, then run `bench/decode.py` on the crops and fit the same
logistic. The ratio of the real h50 to the bench h50 is the camera's resolution penalty, the factor B-15 needs.

| Gap | Effect on the curves | How to close it (real-camera follow-up) |
|---|---|---|
| **Camera MTF and lens aberrations** (finite lens MTF, field curvature, corner softness, focus error) | the bench's optics are perfect, so it underestimates the pixels needed; worst at the frame edges | slanted-edge MTF (ISO 12233) of the head camera at the working distance, centre and corners; then the chart at measured distances, centre and corner positions |
| **Sensor demosaicing and the ISP** (Bayer CFA, sharpening, noise reduction, the stream's scaler) | luminance resolution below the pixel count; false colour and aliasing on 1 ppm codes; spatially correlated noise (Tesseract reacted to noise texture here, see findings) | chart frames taken from the same stream and resolution the runtime decodes (not stills); compare with a RAW capture if the camera allows |
| **Rolling shutter** | head motion shears the image row by row; the bench's motion blur is a uniform straight smear | chart photographed while rotating the head (or a rotation stage) at measured rates with the IMU logging, rolling vs global shutter if both are candidates |
| **Specular glare** (polypropylene tubes, laminated labels, safety wire, metal data plates) | saturated patches that erase characters or modules; the bench has none | real tubes, bottles and part tags under the lab LED panels and hangar task lights at 0-60 deg; with and without a polariser |
| **Curved labels on tubes** (1.5 mL tubes are about 10 mm across) | foreshortening near the edges (cos theta), curved text lines, distorted module grids | the chart printed on labels wrapped on 1.5, 15 and 50 mL tubes, photographed at several roll angles |
| **Condensation and frost**, dirty or worn labels, dot-peen and laser marks on metal | low contrast, broken strokes; the bench's codes are crisp black on white | frosted tubes from a -80 C freezer; dot-peen and laser-etched DataMatrix samples on aluminium and steel |
| **Gloves occluding** part of the text or code | missing characters (text has no error correction) or modules (codes tolerate some) | egocentric video of real handling, annotated for occlusion |
| **Real fonts on real labels** (condensed label fonts, OCR-B, dot-matrix and inkjet date codes, handwriting on tubes, coloured backgrounds) | the bench's DejaVu faces are clean; dot-matrix and handwriting are much harder | photograph a set of real reagent labels, tube labels and part tags; keep them as a labelled test set |
| **Perspective, rotated text, multi-line labels, clutter** | the bench feeds the decoder a perfect single-line crop; a real pipeline must find the text first, and detector errors add misses and association errors | end-to-end runs on real frames with the runtime's own text detector (B-11) |
| **Lighting and real noise** (shot noise, low light, flicker, LCD viewing angle, reflections on instrument windows) | the bench's noise is white Gaussian at a fixed level | the chart at measured lux (100-1000 lx) and exposure; instrument displays at off-axis angles |
| **Video compression** (H.264 / H.265 rather than JPEG) | motion-compensated block artefacts the JPEG sweep does not show | decode frames from the same encoder settings the runtime uses |
| **The OCR engine** | only Tesseract tessdata_fast was tested; tessdata_best could not be downloaded here (GitHub is blocked in this session); a VLM or cloud OCR would likely read random alphanumerics better | re-run `run_bench --only ocr_main` with the engine B-11 chooses (add a wrapper in `decode.py`) |

## Files

| file | what it is |
|---|---|
| `render.py` | targets, renderer, degradations (deterministic from a seeded generator) |
| `decode.py` | Tesseract wrapper (batched CLI), OCR pipelines and configurations, OpenCV and zxing-cpp decoders, outcome classes |
| `stats.py` | Wilson intervals, logistic fits with bootstrap, isotonic half points and brackets, equivalent-size blur model |
| `run_bench.py` | experiments, multiprocessing, raw records, analyses, `summary.json` (candidates, current values, suggestions) |
| `plots.py`, `report.py` | figures in `results/*.png`; the Markdown tables of this README |
| `tests/test_bench.py` | 30 fast checks of the renderer, decoders and statistics |
| `requirements.txt` | `zxing-cpp`, the one dependency beyond `tools/setup.sh` |
| `results/<experiment>.json` | per-point counts with Wilson CIs, fits with bootstrap CIs, meta (versions, seeds, sizes, runtimes) |
| `results/summary.json` | the candidate values, the simulator's current values, and the suggested values with src strings |
| `results/raw/<experiment>.csv.gz` | every decode (truth, output, confidence, outcome): refit with `--analyse-only` |
