# Cycle 2 item bench-to-model: Bench to model (B-15): red-team the unreviewed B-14 bench, then source misread_base, blur_frac_max, ocr_logistic_width_px, barcode_min_ppm and defocus_px_factor from it

Fixer report, 2026-12-04. Backlog ids B-15, B-3, B-9. Owned file: `assistant/sim/model.yaml`.

## Summary

The worker red-teamed the B-14 render bench and re-sourced three simulator constants from it as `derived`
(model grade 0.200 -> 0.300). Three red-team lenses confirmed the arithmetic but refuted two mappings:

- **misread_base:** the 0.0015 counted only wrong strings that still match a format. The engine alerts on any wrong
  string, and no design declares a format filter.
- **misread_base and ocr_logistic_width_px:** both rested on "the procedures read part numbers and digit readings".
  In fact 13 of the 17 object labels contain lower-case words, and the bench rendered none of them.

What the fixer did:

- **misread_base:** downgraded to ASSUMED and re-valued to 0.017. That is the bench's any-wrong rate for part numbers
  at the procedures' sizes. The src lists the full per-class bracket, from 0 to 0.80.
- **ocr_logistic_width_px:** re-derived from the stock-mode part-number fit, 0.36. The designs' PP-OCR has no
  character whitelist, so the stock pipeline is the closer match. The src now states the class substitution openly.
- **Oracle scale:** a scratch re-run of the bench code shows that the "oracle cap height" defect does not move the fit.
- **Notes:** added the mixed-case caveat to blur_frac_max, the 1.13 pixel-definition mismatch, the PaddleOCR 3.x
  detector defaults and the diffraction-matching method.
- **Sensitivity:** re-measured every constant's inert or live status on one live-tree copy.

Result: model grade 0.200 -> **0.267**. Two constants moved to `derived`. Acceptance 2 is met through its exception
clause: the bench has no class for the procedures' strings (see "Bench defects").

R-AI-4..8 are unchanged on both tiers. The sim outputs are byte-identical between the pre-item, worker and fixed
model.yaml. Scores (scratch copy, seed 7, 300 runs):

| Tier | Before | After |
|---|---|---|
| LoFi | 64.7 | 65.5 |
| HiFi | 59.7 | 60.2 |

The whole score change is evidence weight on inert constants.

## Files

- `arglasses/assistant/sim/model.yaml`, the only file written by this item (fixer and worker). Same 16 keys in the
  same order. inject_p is unchanged.
- `arglasses/cycles/c002/bench-to-model.md`, this report.
- Scratch only, not in the repo: `/tmp/claude-0/s/889169790501/scratchpad/fixer/` holds the sweep log `sweep.out`, the
  oracle-scale re-run `oracle.py` / `oracle.out`, and the bootstrap check `boot.py`.

## Claims

Verdicts are from the three lenses (S = sources, E = engineering, I = integrity); "-" means that lens gave no verdict.
Across all lenses: 42 confirmed, 7 refuted, 5 unverifiable.

| # | Claim (worker) | Source | S / E / I | Fix (fixer) |
|---|---|---|---|---|
| 1 | blur_frac_max 0.38 = median of six half points 0.386 / 0.370 / 0.399 / 0.385 / 0.380 / 0.350 (median 0.383); read rate 0.75-0.89 at 0.3 x h and 0.17-0.45 at 0.4 x h | bench/results/ocr_degrade.json curves[].half_point.level | confirmed / confirmed / confirmed | Value kept. Src gains a class caveat: 13 of 17 labels contain lower-case letters, where the x-height (0.75 of the cap height) suggests about 0.29 of the cap height. So 0.38 holds for capitals and digits only. |
| 2 | ocr_logistic_width_px 0.27: pn / adapt-format refit at h <= 16 gives w 0.271 [0.188, 0.344], h50 4.99, deviance 9.7 / 10, GOF p 0.47 | ocr_main.json points; bench.stats | confirmed (CI lower bound seed-dependent) / confirmed (1 px grid caveat) / confirmed number, mapping refuted | **Value 0.27 -> 0.36.** Refit on pn / adapt-stock (no whitelist, like PP-OCR): w 0.358 [0.28, 0.42], h50 5.30 [5.18, 5.42], deviance 9.2 / 10, GOF p 0.52. The CI is stable across bootstrap seeds 0-3 (fixer, 400 resamples). For adapt-format the seed-dependent lower bound (0.051 at seed 0, 0.187 at seeds 1-3) is recorded. Grid caveat added. |
| 3 | Over 4-30 px the pn L2 fit gives w 0.997 with deviance 264.4 / 14, so it is plateau-driven. The README's 0.33 pools ceilings (GOF p 6e-5). | ocr_main.json fits | confirmed / confirmed / - | None. |
| 4 | misread_base counts: pn 2 / 1300 format-valid [0.0004, 0.0056]; any wrong 7 / 1300; lot 50 / 300; digits 1 / 1300 with Otsu; repeat 59 / 70 | ocr_main / ocr_digits / ocr_repeat .json | confirmed / confirmed / confirmed | Counts kept in the note. |
| 5 | Mapping: pn is "the class closest to the strings the procedures read (part numbers and digit readings)" | worker's reading of procedures | refuted / refuted / refuted | **misread_base -> ASSUMED.** Class breakdown, recounted by the fixer from `assistant/procedures/*.yaml`: 12 mixed-case reagent or product names, 2 alphanumeric part numbers (NAS1149F0363P / AN3-5A, CH48110-1), 1 digit part number (with words), 2 short codes. 19 value reads, all by camera in LoFi. The same correction is in the ocr_logistic_width_px src as an explicit class substitution. |
| 6 | Mapping: only format-valid misreads count, because "a checker ... cannot reject" them | worker | refuted / - / refuted | Fixer verified that `assistant/engine.py` (lines 171-175) alerts on any label != expected, and that neither design declares a format filter, whitelist or Otsu step. **v 0.0015 -> 0.017** (pn any-wrong at h 20-30 px, 5 / 300 [0.007, 0.038]), ASSUMED, with the bracket: digits+Otsu 0 / 300, lot 0.20-0.22, digits raw 0.25-0.27, LCD 0.61-0.80. |
| 7 | Format-valid rate does not differ between 7-16 px ("upscaled") and 18-30 px ("raw"), Fisher p 0.09; any-wrong rises, p 0.004 | ocr_main.json points | refuted (pipeline labels) / confirmed (counts) / confirmed (counts) | Labels corrected: upscaled below 14 px, raw from 14 px (bench/decode.py ADAPT_BELOW_PX). Split by pipeline: 1 / 700 vs 6 / 600 any-wrong, p 0.05 (fixer, scipy). Cites tessdoc FAQ-Old.md, "Using LSTM there seems also to be a maximum x-height somewhere around 30 px". |
| 8 | MTF re-run: DM 50 % point 1.78 / 1.86 / 1.99 / 2.17 / 2.43 ppm at sigma 0 / 0.38 / 0.55 / 0.69 / 0.89; QR 0.95-2.10; keep barcode_min_ppm 2.75 | worker scratch an_rerun.out | unverifiable / confirmed (matches scratch; MTF mapping recomputed) / - | Labelled "unreviewed figures" in the note. 2.75 kept. |
| 9 | sigma 0.38 = diffraction-limited f/1.8, 1.4 um, 550 nm | worker | unverifiable / confirmed / - | Fixer recomputed: the diffraction x pixel-aperture system MTF50 is 0.391 cy/px, matched by a Gaussian x pixel at sigma 0.376. Matching to the diffraction MTF alone gives 0.34-0.45 px at 0.5-0.25 cy/px. The method is now stated in the note. |
| 10 | OCR re-run under camera blur: pn h50 4.98 / 4.98 / 5.31 / 6.87 px; w 0.27, then 0.20 | worker scratch | unverifiable / confirmed (matches scratch) / - | Labelled "unreviewed scratch run" in the notes. |
| 11 | Before (HEAD) R-AI-4..8 and scores; after: identical R-AI, grade 0.300 | worker scratch tree (older) | confirmed (deltas; absolutes from an older tree) / confirmed / confirmed | Superseded by fixer runs on one live-tree copy (Checks). "Before" uses 33c14e6, because HEAD now holds the worker's model. |
| 12 | Five targeted constants are inert at +/-50 %: every text read is >= 20 px with blur <= 0.140 of the character height | worker sens.py | confirmed / confirmed / confirmed | Re-run on the live tree: byte-identical sim outputs for blur, defocus, misread (including 0.0015 and 0.167) and width (including 0.27). barcode leaves R-AI identical but changes channel counts. |
| 13 | p_notice live (0.70: LoFi 0.800 -> 0.774, HiFi 0.857 -> 0.831) | worker scratch tree (older) | confirmed (older tree) / confirmed / confirmed (older tree) | Note numbers replaced with live-tree runs at 0.4 / 0.66 / 0.70 / 1.0. |
| 14 | PaddleOCR defaults det_limit_side_len 960 / 'max', so a 4608 px frame shrinks 4.8x | tools/infer/utility.py | confirmed / refuted (legacy only) / confirmed | Fixer fetched PaddleX `configs/pipelines/OCR.yaml`: limit_side_len 64, limit_type min, max_side_limit 4000 (PP-OCRv6_medium_det), a 1.15x shrink. Both are now stated, and the Qengineering ncnn input size is marked unstated. |
| 15 | Thin-lens CM3 defocus factor 0.50 / 0.30 / 0.26 / 0.12 / 0.07 at 95 / 91 / 90 / 80 / 70 mm | data/sensing-compute-power.yaml#rpi-camera-module-3 | confirmed / confirmed / confirmed | None. |
| 16 | IMX708 AF normal reaches 12 D (83 mm), macro 15 D (67 mm) | raspberrypi/libcamera imx708.json | confirmed / confirmed / confirmed | None. |
| 17 | LoFi rev 1.1 asr_noise_dba 63.8 < wl3 BSC 65 dBA, so asr_ok_over_spec applies to wl3 | designs/lofi/params.yaml; assistant/procedure.py | confirmed / confirmed / confirmed | The asr_ok_over_spec note now says the live-tree runs use rev 1.1 and gives the live sensitivity. |
| 18 | R-AI targets 0.75 / 0.9, 0.6 / 0.85, 0.7 / 0.9 | requirements/requirements.yaml | - / confirmed / confirmed | None. |
| 19 | Skurowski 2022 images include simulated MTF50 0.2-0.4, sub-pixel shifts, rotation, cluttered 1920 x 1080 background | PMC9572759 | confirmed / - / - | Added Skurowski's frame-size point to the note: OpenCV 512 px short side, ZBar < 640 px, "The size of image affects mainly at lower scales: 3 and below". The QR gap is attributed to detection in clutter and decoders, not MTF. |
| 20 | DM bench 1.89 [1.85, 1.92], w 0.18, deviance 109.3 / 17, crossing between 1.8 and 2.0 ppm | codes_main.json | confirmed / confirmed / - | None. |
| 21 | DejaVu x-height 0.75 of cap height | rendering | confirmed / - / - | Used in the blur_frac_max caveat. |
| 22 | "OCR 50 % point about 5.1 px CONFIRMED (replicate 4.98)" | worker replicate with the same code | unverifiable / unverifiable / - | Relabelled in the bench verdict table below. |
| 23 | Private check: LoFi 66.6, HiFi 58.6 | worker, live tree at the time | - / unverifiable / - | Superseded by the fixer's private check (Checks). |
| 24 | calc.sources 0 errors, 16 keys, inject_p unchanged, pytest passes | worker | confirmed / - / confirmed | Re-run (Checks). |

### Bench verdict table (bench/README.md headline table and Findings 1-10)

Fixer verdicts. Every "arithmetic confirmed" was recomputed from the results JSON in this session or by a lens.

| Headline / finding | Verdict | Evidence |
|---|---|---|
| OCR 50 % point 5.1 [5.0, 5.2] px (lot + pn L3, adapt-format); pn 5.0; raw-stock 8.9; raw 99 % at 12.6 | **unverifiable** externally. Reproduced with the same code; arithmetic confirmed. | Replicates: worker adapt-format 4.98; fixer fresh-seed adapt-stock 5.08 (published 5.30). The tessdoc FAQ (https://raw.githubusercontent.com/tesseract-ocr/tessdoc/main/tess3/FAQ-Old.md, page OCR) is more pessimistic: "Below an x-height of 10 pixels, you have very little chance of accurate results". By comparison, the raw 8.9 px cap height is about 6.7 px of x-height. |
| Width 0.33 [0.06, 0.42] (L3 pooled); sim form 1.0 [0.2, 1.6]; raw-stock 0.60 | **refuted** as a value for the simulator's form; arithmetic confirmed | The pooled fit mixes ceilings of 0.81 and 0.99 (GOF p 6e-5). The full-range sim-form fit is plateau-driven (deviance 264.4 / 14). Rise-only refits at h <= 16: adapt-format 0.27, adapt-stock 0.36, raw-format 0.44, raw-stock 0.61. The 1 px grid does not resolve widths below about 0.5 px. |
| Ceilings: pn 0.994, lot 0.81, confusable 0.29 | **unverifiable** externally; internally consistent | logistic3 pmax: pn 0.994, lot 0.808, conf 0.292. The confusion counts (0->O 56, O->0 10, I->1 7) match. No published per-frame Tesseract ceiling for random alphanumerics was found. |
| misread_base: pn 0.0015, lot 0.167 (format-valid, well resolved) | **confirmed** (counts); not the simulator's quantity | 2 / 1300 [0.0004, 0.0056]; 50 / 300 [0.129, 0.213]. The engine counts any wrong string: pn 7 / 1300 pooled, 5 / 300 at >= 20 px. |
| Repeat 0.84 [0.74, 0.91] (lot, h >= 10, n 70) | **confirmed** (arithmetic); unverifiable externally | ocr_repeat.json lot / adapt-format rows at h >= 10: 59 of 70 frame-1 misreads repeated. |
| blur_frac_max half point 0.38 (0.35-0.40) | **confirmed** by recompute; unverifiable externally | Six half points recomputed. Every crossing is bracketed by the tested 0.3 and 0.4. |
| Defocus equivalent-size model, s0 0.713 [0.703, 0.724] | **confirmed** as an approximate fit over 12-24 px; **refuted** near 5 px | GOF p 1.2e-5. The worker's re-run (unreviewed) predicts 5.7 / 6.3 / 8.0 px at the 50 % point against 5.0 / 5.3 / 6.9 px measured. |
| DataMatrix 12 x 12 50 % at 1.89 [1.85, 1.92] ppm; QR zxing 1.42; QR OpenCV 1.82; up3 0.95-1.45 | DM **confirmed** (decode-only, ideal crop; CI too narrow, about +/-0.09 after quasi-likelihood). QR as a head-camera value **unverifiable**. | codes_main.json fit (deviance 109.3 / 17). Skurowski's 2.75 already includes MTF50 0.2-0.4. The worker's QR 2.10 at MTF50 0.2 is still below 2.75. So the gap comes from detection in a cluttered frame and the choice of decoder, not from camera blur. |
| Barcode width 0.18 [0.16, 0.21] | **confirmed** | 0.184 in codes_main.json; worker replicate 0.17 (same code). |
| F1 Glyph confusion limits OCR; folding O=0, I=l=1 lifts lot from 79.7 % to 94.3 % | **confirmed** (arithmetic) | lookalikes_folded_well_resolved lot 0.943 [0.911, 0.964]; gate-0 read 0.797. |
| F2 Pipeline moves the curve more than font; upscaling large text hurts (up-format 20.2 % vs adapt-format 11.0 % wrong at h >= 20, lot + pn) | **confirmed** | Recount 121 / 600 vs 66 / 600. Choosing the 14 px threshold on a pilot with a separate seed is correct practice, not a defect (the worker's defect is withdrawn). |
| F3 Word confidence is a weak filter for alphanumerics | **confirmed** | lot, gate 90: 49.3 % kept, 6.0 % format-valid misreads. pn, gate 80: 0 / 1300, 99.2 % kept. |
| F4 Failures are per string (lot 12 px: 80.3 % per frame, 2-of-3 80.0 % [71.1, 86.7] vs 89.9 % independent) | **confirmed** (arithmetic) | ocr_repeat.json row lot / 12 / adapt-format. |
| F5 Instrument digits: LCD unreadable (<= 0.35, 29-40 % format-valid misreads); DejaVu digits need Otsu (4.45 px, 0.08 %) | **confirmed** | ocr_digits.json: LCD read <= 35 / 100, format-valid 0.287-0.400 at h >= 20. Without Otsu, 66-79 % read at 16-30 px. |
| F6 Monospace no better | **confirmed** | pmax lot + pn 0.878 vs 0.896; pn 0.981 vs 0.994; mono pn 2.3 % format-valid misreads. |
| F7 Blur: motion halves at 0.35-0.40 x h; defocus half points 1.67 / 2.13 / 3.36 px at 12 / 16 / 24 px | **confirmed** (arithmetic) | ocr_degrade.json defocus half points 1.668 / 2.133 / 3.358 with the stated brackets. |
| F8 Noise halves at 33-39 DN; JPEG no effect to q 10; contrast halves between 8 and 16 DN | **confirmed** | Noise half points 33.4 / 39.2 / 39.4. JPEG has no half point. Contrast 11.7-12.1 DN, bracket [8, 16]. |
| F9 Codes: no QR or DM misread in 2850; Code 128 7 / 2550 | **confirmed** | codes_main.json, rotated, raw, per decoder. |
| F10 Literature more pessimistic: bench QR zxing 98 % at 2 ppm | **confirmed** (arithmetic) | 147 / 150 at 2.0 ppm. The README's own explanation (tight crop vs detection) agrees with Skurowski's text. |

### Bench defects (what changes or limits the fits)

1. **No bench class matches the strings the procedures read.** 13 of 17 object labels contain lower-case words, and 2
   are alphanumeric part numbers. Misread rates span 0 to 0.80 across the benched classes and pipelines. This defect
   invalidates any `derived` mapping for misread_base (acceptance 2 exception). It forces an explicit class
   substitution for the OCR width.
2. **Oracle cap height in `adapt`.** Tested, no effect beyond the CI. Fixer re-run (fresh seed 20261981, 100 part
   numbers per point, h 4-16, Tesseract stock), w / h50 by scale source:

   | Scale source | w | h50 (px) |
   |---|---|---|
   | Oracle | 0.39 | 5.08 |
   | Ink bounding box (8-15 % tall) | 0.42 | 5.06 |
   | Oracle jittered +/-10 % | 0.40 | 5.12 |

   The format mode gives 0.225 / 0.244 / 0.264.
3. **The bootstrap resamples counts, not strings or render phases.** So the CIs understate run-to-run spread: the
   replicate's h50 of 5.08 falls below the published CI [5.18, 5.42].
4. **The 1 px height grid does not resolve widths below about 0.5 px** (README). Every rise-only width is an estimate
   at the grid's limit.
5. **The DM fit is poor** (deviance 109.3 / 17), so its CI is too narrow.
6. **Scope limits:** ideal optics, 2 DN white noise, no rotation of text, perfect single-line crops (no detection),
   Tesseract tessdata_fast rather than the designs' PP-OCR. Each limit moves the real curves toward needing more
   pixels. They are documented, not fit-changing.
7. **Bench pixels are real image pixels.** The simulator's are average-ppd pixels, 1.13x larger at the frame centre
   (README trap 2). Documented in the model.yaml header; an engineer follow-up.

## Rule changes

All runs below use one scratch copy of the live tree, taken at 23:41 (hashes in Checks), seed 7, 300 runs, both tiers.

- "Before" is model.yaml at commit 33c14e6 (pre-item). HEAD 6586481 already holds the worker's version.
- R-AI-4..8 are LoFi 0.819 / 0.700 / 0.91 / 3.68 / 0.725 and HiFi 0.848 / 0.774 / 0.60 / 3.59 / 0.798, identical
  before and after.
- sim_lofi.json and sim_hifi.json are byte-identical for the pre-item, worker and fixed model.yaml.
- Score effect of each source change is +1/30 of model grade (about +0.4 LoFi, +0.25 HiFi).

**Changed:**

1. **blur_frac_max 0.3 -> 0.38.** Src: ASSUMED -> `derived: bench/results/ocr_degrade.json`, curves lot+pn /
   adapt-format / motion_h and motion_v at h 12, 16, 24 px, half_point.level (median 0.383). New caveat: capitals and
   digits only. **Inert** (0.19 and 0.57 give byte-identical outputs).
2. **ocr_logistic_width_px 2.0 -> 0.36** (the worker had 0.27). Src: ASSUMED -> `derived: bench/results/ocr_main.json`,
   points sans / pn / adapt-stock at h 4-16 px, refitted in the simulator's form: w 0.358 [0.28, 0.42], h50 5.30. The
   mapping goes by pipeline (PP-OCR upscales and has no whitelist). The class substitution is stated: mixed-case labels
   were not benched. Kept in real image pixels (0.40 in the simulator's current pixels). **Inert** (0.18, 0.27 and
   0.54 byte-identical).
3. **misread_base 0.002 -> 0.017** (the worker had 0.0015 as `derived`). Src stays ASSUMED. The value is the bench's
   any-wrong rate for digit part numbers at h 20-30 px, 5 / 300 [0.007, 0.038]
   (`bench/results/ocr_main.json`). It is the lowest bench rate that needs no undeclared design step, and the src lists
   the per-class bracket. **Inert**, structurally: 0.0015, 0.0085, 0.0255 and 0.167 are byte-identical, because a
   misread is drawn only after a failed vote.

**Model grade:** 0.200 -> 0.267 (worker 0.300). Score before -> after, from the evidence weight only: LoFi 64.7 -> 65.5
and HiFi 59.7 -> 60.2. The worker's version gave 65.8 / 60.5.

**Unchanged values, notes only:**

4. **barcode_min_ppm 2.75**, src unchanged. The note adds:
   - the diffraction-matching method behind sigma 0.38;
   - Skurowski's frame-size and clutter point;
   - the 1.13 pixel note: 2.75 real px/module is 3.1 simulator px/module.

   **Inert** for R-AI-4..8 at 1.375 and 4.125. It changes per-channel barcode counts only.
5. **defocus_px_factor 0.3**, ASSUMED, unchanged. The note's provenance is updated. **Inert** (0.15 and 0.45
   byte-identical).
6. **Sensitivity statements on every other constant**, now from the same live-tree copy:

| Constant | -50 % / +50 % (capped at 1) | Status | Largest effect |
|---|---|---|---|
| f_still | 0.25 / 0.75 (also 0 / 1) | inert (byte-identical) | none |
| in_view | 0.425 / 1.0 | live | LoFi R-AI-4 0.819 -> 0.734 / 0.830; R-AI-7 3.68 -> 5.57 / 2.92; HiFi R-AI-4 0.848 -> 0.755 / 0.879 |
| in_view_display | 0.3 / 0.9 | live | LoFi R-AI-7 3.68 -> 4.99 / 2.25; R-AI-5 0.700 -> 0.648 / 0.760; HiFi R-AI-7 3.59 -> 4.60 / 2.43 |
| assoc_err | 0.015 / 0.045 | live (R-AI-6 only) | LoFi 0.91 -> 0.85 / 0.96; HiFi 0.60 -> 0.55 / 0.66 |
| voice_latency_s | 0.4 / 1.2 | live (R-AI-7 only) | LoFi 3.68 -> 3.68 / 3.66; HiFi 3.59 -> 3.60 / 3.58 |
| asr_ok_in_spec | 0.485 / 1.0 | live | HiFi R-AI-4 0.848 -> 0.809 / 0.851; R-AI-7 3.59 -> 2.85 / 3.63; LoFi R-AI-4 0.819 -> 0.802 / 0.821 |
| asr_ok_over_spec | 0.25 / 0.75 | live (LoFi only, rev 1.1 puts wl3 over the limit) | LoFi R-AI-4 0.819 -> 0.801 / 0.835; R-AI-8 0.725 -> 0.690 / 0.759; HiFi byte-identical |
| cue_prevention | 0.15 / 0.45 | live (R-AI-8 only) | LoFi 0.725 -> 0.713 / 0.737; HiFi 0.798 -> 0.786 / 0.810 |
| cue_lead_frac | 0.125 / 0.375 | live, barely | R-AI-8 at 0.375: LoFi 0.726, HiFi 0.799 |
| p_notice | 0.4 / 1.0 (also 0.66, 0.70) | live | LoFi R-AI-4 0.819 -> 0.705 / 0.870; HiFi 0.848 -> 0.732 / 0.908. At 0.66 LoFi 0.780 / 0.682 / 0.708 stays above 0.75 / 0.6 / 0.7. |

## Fixes made

1. **misread_base**, applying problem 1 from S, E and I and refuted claims 5 and 6:
   - src -> ASSUMED. It gives the label and value-read class breakdown, the engine's quantity (any wrong string), the
     per-class bench bracket with files and rows, and the measurement that would replace it.
   - v 0.0015 -> 0.017.
   - The note records why the worker's derived value was withdrawn, keeps the per-class structure (B-29), and states
     the structural inertness. It adds an engineer follow-up for misreads on frames that read.
2. **misread_base note:** pipeline labels corrected (upscaled below 14 px, raw from 14 px). Pipeline-split Fisher
   tests added: format-valid p 0.21, any wrong p 0.05. Cites tessdoc FAQ line 328 on the LSTM maximum x-height. Applies
   S minor problem 3.
3. **ocr_logistic_width_px** (S minor 2, E major 2, I major 2):
   - Class premise replaced by an explicit class substitution, with the lot rise of 0.52 [0.33, 0.76] under a 0.79
     ceiling, and the sim-form 3.3 for lot.
   - Config switched from adapt-format to adapt-stock: 0.36, CI recomputed by the fixer.
   - adapt-format's seed-dependent CI recorded.
   - Digit readings explained: they need an undeclared Otsu step.
4. **ocr_logistic_width_px note** (E minor 3, 4; I minor 4): adds the 1 px grid caveat and the oracle-scale test
   result. It states the 1.13 pixel factor (0.40 and 6.0 in simulator px) and the centre 5.30-vs-12 caveat with the
   equivalent-size scaling argument (0.8 px), and why that scaling is not applied. The PaddleOCR detector defaults are
   corrected: legacy 960 / max vs 3.x 64 / min / 4000, fetched from PaddleX OCR.yaml on 2026-12-04, and the Qengineering
   port input size is marked unstated.
5. **blur_frac_max src:** mixed-case caveat (I minor 3).
6. **barcode_min_ppm note** (S minor 4; E acceptance-3 (c)): adds the sigma 0.38 matching method and the 0.34-0.45 px
   range, Skurowski's frame-size quote, the gap explained by clutter and decoders rather than MTF, the 1.13 pixel note,
   and live-tree provenance.
7. **defocus_px_factor note:** provenance changed to live-tree; the worker's re-run is labelled unreviewed.
8. **Header** rewritten. It covers which keys are derived vs ASSUMED, the real-pixel convention and the 1.13 mismatch,
   and the live-tree provenance with hashes.
9. **Inert or live statement for every constant** (E minor 5; I minor 5; plan rule 5):
   - new notes for in_view_display and assoc_err (note fields only, no new keys);
   - added sentences in in_view, asr_ok_in_spec, asr_ok_over_spec, cue_prevention and cue_lead_frac;
   - p_notice and voice_latency_s numbers replaced with live-tree runs;
   - f_still, blur_frac_max, misread_base, ocr_logistic_width_px, barcode_min_ppm and defocus_px_factor re-verified.
10. **Report (this file):**
    - bench verdict table relabelled to confirmed / refuted / unverifiable for every headline row, with verdicts added
      for Findings 1-10 (E acceptance-3 (a), (b), (e); S problem 5);
    - the QR row explanation corrected (E (c));
    - the pilot-seed "defect" dropped (E (d));
    - B-4 centres given in simulator pixels too (E minor 3);
    - the misread engineer follow-up added (E minor 7);
    - the integrator's before-recipe and evidence-only labelling given (S minor 6; I minor 6).

## Rejected review points

1. **S problem 1 and E major 1: "keep misread_base v 0.0015" (S, E).** Rejected in favour of I's 0.017. Once the src
   says the engine alerts on any wrong string, 0.0015 has no support: it is a format-valid rate under a digit whitelist,
   pooled down to 6.5 px. Even the most favourable class with no undeclared step gives 0.017 at the procedures' sizes.
   Keeping 0.0015 would make the src argue against its own value. Both values are inert (byte-identical outputs), so
   nothing in R-AI depends on the choice.
2. **E major 2: keep 0.27 (adapt-format) with the class substitution stated (E).** The class substitution is adopted,
   but the config is not. adapt-format is Tesseract with a 'P/N0123456789-' whitelist (bench/render.py line 80), and the
   designs' PP-OCR applies no per-class whitelist. So adapt-stock (0.36) is the pipeline mapping (I major 2).
3. **E minor 3 (a), (b): convert the width to simulator pixels or scale it to the centre 12 (E).** Documented in the
   note, but v is not changed.
   - **(a)** README trap 2 says to feed the bench f_px-based pixel counts, which fixes the simulator's pixel
     definition. Baking 1.13 into the constants would double-convert once that engineer fix lands. All pixel constants
     are therefore kept in real pixels, as the header now states.
   - **(b)** The centre 12 is itself the B-4 defect. The only available test, the worker's camera-blur re-run (unreviewed),
     shows no widening as the centre moves.
4. **I major 2, CI wording "w 0.358 [0.299, 0.417] ... CIs come from the worker's bootstrap" (I).** Corrected rather
   than copied. The fixer's bootstrap (400 resamples, seeds 0-3) gives [0.28-0.29, 0.42] for w and
   [5.17-5.20, 5.41-5.43] for h50. The model uses [0.28, 0.42] and [5.18, 5.42].
5. **I minor 4 alternative: cite raw-stock (w 0.61) because adapt uses the oracle (I).** Not needed. The fixer's
   oracle test shows an estimated scale (ink bounding box) or a +/-10 % jitter moves w by at most +0.03 and h50 by at
   most 0.04 px, within the CI.
6. **I minor 3 as a value change: blur half point about 0.29 for mixed-case labels (I).** Adopted only as a src
   caveat. The x-height scaling is an inference the bench did not test, and the value is inert at 0.19 and 0.57.
7. **E's label count (E).** "None of the 17 is a digit-only P/N" and "3 alphanumeric part numbers including P/N
   5011625-1" are corrected. am1's 'P/N 5011625-1 wheel assy' has a digit-only code followed by words, which is the
   bench pn regime plus lower-case words. Fixer's count:
   - 12 mixed-case reagent or product names;
   - 13 labels with any lower-case letter (DMEM + 10% FBS has none);
   - 2 alphanumeric part numbers;
   - 1 digit part number;
   - 2 short codes.
8. **E's "PaddleOCR defaults refuted" (E).** The worker's statement was literally true of the file it cited. What was
   wrong was applying it to the designs, and that is fixed (point 4 under Fixes made).

## Checks

- **Hashes.** The scratch copy of the live tree, taken at 23:41, and the live tree at 23:58 have the same sha256
  prefixes:

  | File | sha256 prefix |
  |---|---|
  | perception.py | 3adf5c95 |
  | run.py | a1a94369 |
  | trace.py | 54df5c72 |
  | engine.py | 43469db5 |
  | designs/lofi/params.yaml (rev 1.1, asr_noise_dba 63.8) | 828976f8 |
  | designs/hifi/params.yaml | 4d43e37c |
  | Final model.yaml | 9c4daa02 |

- **Before / after** (`simrun.sh`: `python3 -m assistant.sim.run --tier both --runs 300 --seed 7` and
  `python3 -m eval.score --quiet`, private ARGLASSES_OUT):

  | Model | LoFi score | HiFi score | Grade |
  |---|---|---|---|
  | Pre-item (33c14e6) | 64.7 | 59.7 | 0.200 |
  | Worker | 65.8 | 60.5 | 0.300 |
  | Fixed | 65.5 | 60.2 | 0.267 |

  R-AI-4..8 are LoFi 0.819 / 0.700 / 0.91 / 3.68 / 0.725 and HiFi 0.848 / 0.774 / 0.60 / 3.59 / 0.798 in all three.
  The sim JSON md5 is the same (lofi 39ba710f, hifi 0411db8a). A repeat AFTER run at the end of the sweep is identical.
- **Sensitivity sweep:** 38 runs, same copy, final model as base (table under Rule changes).
- **`python3 -c "from calc.metrics import sim_model_grade; print(sim_model_grade())"`** (live): 0.2667.
- **`python3 -m calc.sources`** (live): "0 source errors; 639 data records", with no model.yaml findings.
- **YAML parse.** 16 keys in the pre-item order. inject_p is `{v: 0.3, src: "derived: simulation design choice ..."}`,
  unchanged. No key added; note fields were added to in_view_display and assoc_err.
- **`python3 -m pytest -q`** (live): 314 passed in 25.9 s. No Python was changed by this item.
- **Private check** (BRIEF.md, live tree, 100 runs, one tier per output dir):

  | Tier | Score | R-AI-4..8 |
  |---|---|---|
  | LoFi | 65.5 | 0.822 / 0.717 / 0.97 / 3.64 / 0.738 |
  | HiFi | 60.4 | 0.863 / 0.781 / 0.62 / 3.69 / 0.805 |

  Each scorecard's other tier reads low only because its sim JSON is absent from the private directory.
- **Oracle-scale bench re-run and bootstrap-seed check** (scratch, no bench file written): results under Bench
  defects and Rule changes.
- **`git status --short bench/ eval/`:** empty. No bench or eval file was modified.

## Issues left

1. **Engineer: pixel definition.** `perception._px` and `calc.metrics.char_px` use the average pixels per degree,
   1.13x the real image pixels at the centre of a 66 deg frame (bench/README.md, Mapping, trap 2). Compute pixel
   counts from f_px (rectilinear) instead. Acceptance:
   - a 2 mm character at 400 mm on LoFi gives 17.7 px under a test;
   - model.yaml pixel constants stay in real pixels;
   - R-AI-4..8 re-run and logged.
2. **Engineer (B-29): per-class OCR.** Add a read-rate ceiling per class (lot 0.81, pn 0.994) and a misread
   probability applied to frames that read, not only after a failed vote (`perception.py` hard-codes
   0.02 (1 - q) and 0.5). Model correlated frames (bench repeat P 0.84). Acceptance:
   - perception.py takes class-keyed constants;
   - a test shows misread_base 0.167 changes R-AI-6 on a lot-number procedure;
   - a test shows k-of-n success no longer assumes independent frames.
3. **Engineer: other perception constants.** Acceptance: each change under a test, with R-AI-4..8 re-run.
   - The moving-frame multiplier 0.2 should be 0-0.07 above 0.5 x h of smear.
   - The barcode logistic width is hard-coded 0.4; the bench gives 0.18.
   - No motion or defocus blur is applied to code reads.
   - defocus_px_factor should become the thin-lens blur circle per read distance.
4. **Bench lane: benchmark the procedures' own strings with the designs' OCR.** Run the bench's ocr_main on the
   procedures' own label strings and lookalikes (mixed-case reagent names, alphanumeric part numbers) and on display
   formats with PP-OCR, n >= 1000 per class at 17-40 real px. This replaces misread_base (ASSUMED) and tests the width's
   class substitution. Acceptance:
   - misread_base src becomes `derived` from that result file;
   - class-keyed any-wrong rates reported with Wilson CIs;
   - ocr_logistic_width_px refitted on mixed-case labels.
5. **Scorer: weight sim_model_grade by sensitivity.** sim_model_grade is an unweighted mean over 15 keys, so sourcing
   an inert constant raises every simulated row's confidence as much as sourcing a live one. This item's whole score
   gain is of that kind. Weight the keys by measured sensitivity (live vs inert in the +/-50 % sweep). Acceptance: a
   `calc/metrics.py` change with a test showing that an inert-key source change moves the grade less than a live-key
   one.
6. **Designs: OCR detector input size.** State the detector input size in params: legacy PaddleOCR 960 / max is a 4.8x
   shrink of 4608 px; PaddleOCR 3.x 64 / min / 4000 is 1.15x; the Qengineering ncnn port's input is not stated.
   Acceptance: label px after resize is >= the B-4 centre.
7. **Designs: LCD and digit displays.** Declare a seven-segment recogniser or a tool channel for LCD instruments, and
   an Otsu step for digit displays. Acceptance: the design names the recogniser and preprocessing, and a bench row shows
   an LCD read rate >= 0.9.
8. **Measurement: real-camera thresholds.** Slanted-edge MTF50 of each design's processed camera stream, plus the
   printed-chart OCR and DataMatrix/QR sweep (bench/README.md gap plan). Acceptance: a MEASURED src with the chart
   photos logged for barcode_min_ppm and the OCR centre.
9. **Analyst: source the live constants first.** in_view, in_view_display, p_notice, asr_ok_in_spec, asr_ok_over_spec
   (LoFi), cue_prevention and assoc_err all move R-AI. in_view_display, assoc_err, cue_lead_frac and asr_ok_over_spec
   stay ASSUMED; scouts 3 and 4 gave no written mapping. Acceptance: a src with a written mapping, calc.sources 0 errors,
   and the sensitivity note re-run.

## Follow-ups

- **B-4 (ocr_min_px centre).** The simulator centres at 12 simulator px. Bench 50 % points, real px (simulator px):

  | Pipeline or condition | 50 % point |
  |---|---|
  | adapt-stock | 5.30 (6.0) |
  | adapt-format | 4.99 (5.6) |
  | raw-stock | 8.91 (10.0) |
  | raw 99 % point | 12.6 (14.2) |
  | Worker's camera-blur re-run, sigma 0.38 / 0.55 / 0.89 (unreviewed) | 4.98 / 5.31 / 6.87 (5.6 / 6.0 / 7.7) |

  ocr_logistic_width_px 0.36 was fitted at centre 5.30. Acceptance: ocr_min_px src cites bench/results/ocr_main.json
  plus an MTF assumption, and calc.sources reports 0 errors.
- **B-29:** see Issues left 2. Per-class misread_base for labels and displays:

  | Class | Any wrong | Format-valid |
  |---|---|---|
  | pn | 0.017 | 0.0067 |
  | lot | 0.20 | 0.167 |
  | digits, raw | 0.25-0.27 | - |
  | digits + Otsu | 0 / 300 | - |
  | LCD | 0.61-0.80 | - |

  Repeat 0.84.
- **Integrator:**
  - Take "before" from `33c14e6:arglasses/assistant/sim/model.yaml`; HEAD 6586481 already holds the worker's
    after-state.
  - Log this item's score change as evidence-only, on constants inert at the current designs (sim outputs
    byte-identical).
  - Re-run before/after on the merged tree, using the scratch-copy hashes above.
  - The worker's absolute figures (65.1 -> 66.2, 57.8 -> 58.6) and its 0.300 grade are superseded.
- **Risk "B-14 bench unreviewed":** retired. This report holds the review: verdicts per headline and finding, and the
  defects list.

## Open questions

- The MTF of each design's processed camera stream is unmeasured, so the right camera-blur sigma for the OCR and code
  thresholds is unknown: somewhere between the diffraction bound of 0.38 px (CM3 f/1.8) and about 0.9 px.
- The IMX519 f-number and EFL are UNVERIFIED (f/1.75, EFL 4.28 mm seen only in a search extract), so the HiFi defocus
  and MTF figures are provisional.
- Do PP-OCR's 50 % point, ceilings and misread rates match Tesseract's on these classes? Neither design's OCR was
  benchmarked.
- Mixed-case labels: does the motion-blur half point scale with the x-height (about 0.29 of the cap height), as the
  blur_frac_max caveat infers? Untested.
- Should model pixel constants move to simulator pixels if the engineer pixel fix (Issues left 1) is not taken up? This
  report keeps them in real pixels on the assumption that it will be.
