# Cycle 1 item sim-model-constants: Source the simulator's 15 graded model constants, including cue_prevention with its study-to-pre-cue mapping

Role: analyst. Backlog: B-3, B-9. Date: 2026-12-04. Status: **not done** (acceptance partly met). The item is cut down
to what is finished: sources, mappings and measurement plans. The rest goes to the backlog as bench items.

## Summary

The worker sourced all 15 graded constants in `assistant/sim/model.yaml` and reported sim_model_grade 0.0 -> 0.367.
The red team (sources, engineering, integrity) confirmed almost every number. They found that several grades were too
high: a primary source read for a different setting was graded as if it stated the simulator's own quantity, and in two
cases a value picked inside a bracket was graded as derived. I checked every refuted claim and every problem myself and
applied the fixes:

- **Primary to derived** (the source measures a related quantity in another setting):
  - `p_notice`: a second nurse's checklist double check, mapped to an operator re-checking their own step.
  - `voice_latency_s`: per-word emission latency of streaming STT on a desktop, mapped to end-of-"next" to command.
    It does not hold for a Rhino-type engine, which waits for at least 0.5-1.0 s of trailing silence.
  - `asr_ok_in_spec`: a vendor self-benchmark at 6-24 dB SNR, mapped to "within the design's ASR limit".
- **Derived to ASSUMED** (the evidence does not determine the value):
  - `f_still`: a one-sided bracket; its upper end was the Aria authors' own selection threshold. It is also inert in
    current runs.
  - `asr_ok_over_spec`: published curves put it anywhere from about 0 to 0.96, depending on an unsourced
    limit-to-SNR anchor and on a recogniser nobody has chosen.
- **Wording corrections**: zxing-cpp's "minimum realistic size" is a scan-line spacing constant, not a decode floor,
  and the same file says the detector works at about 2 px/module. Also EgoHands' frame base, VISOR's camera, Lange's
  error types, Loft's experiments, Tang's unverified abstract, the in_view_display quote, the OCR width arithmetic and
  the blur_frac_max sensitivity.

Result:

- sim_model_grade is **0.200**: 6 derived x 0.5 over 15. It was 0.0 at HEAD and 0.367 in the worker's version.
- No constant grades 1.0. Every remaining ASSUMED constant names its replacement measurement.
- The one value change is the worker's `barcode_min_ppm` 2.0 -> 2.75, kept with a corrected rationale. It does not
  move R-AI-4..8 on either tier.
- The private score rises less than the worker reported. Committed sim and designs: LoFi 32.1 -> 34.4 and HiFi
  30.7 -> 32.5 (the worker's grade gave 36.3 and 34.0). Claimed is unchanged.

This is an honest regression against the worker's report (CYCLE rule 4).

**Sensitivity found while checking:** p_notice drives the simulated rows. At 0.70, HiFi R-AI-8 falls from 0.901 to
0.883, below its 0.90 target. That makes the p_notice self-check measurement the most valuable bench item.

## Files

- `/home/user/windshield-ARHUD/arglasses/assistant/sim/model.yaml`: the only file changed. Edited in a scratch copy,
  validated with yaml.safe_load, then moved into place in one step. It has the same 16 keys, no key was added or
  removed, and inject_p is untouched.
- `/home/user/windshield-ARHUD/arglasses/cycles/c001/sim-model-constants.md`: this report.

Final grade per constant:

| Constant | v | Worker grade | Final grade | Final src form |
|---|---|---|---|---|
| f_still | 0.5 | 0.5 | **0** | ASSUMED (IMU measurement named) |
| in_view | 0.85 | 0.5 | 0.5 | derived (Sprague gaze model; 0.85 a judgement discount) |
| in_view_display | 0.6 | 0 | 0 | ASSUMED |
| assoc_err | 0.03 | 0 | 0 | ASSUMED |
| blur_frac_max | 0.3 | 0 | 0 | ASSUMED (B-14) |
| defocus_px_factor | 0.3 | 0 | 0 | ASSUMED |
| misread_base | 0.002 | 0 | 0 | ASSUMED (B-14/B-15) |
| ocr_logistic_width_px | 2.0 | 0 | 0 | ASSUMED (B-14) |
| barcode_min_ppm | 2.75 (was 2.0) | 0.5 | 0.5 | derived (Skurowski 2022 QR curve) |
| voice_latency_s | 0.8 | 1.0 | **0.5** | derived (Picovoice STT benchmark) |
| asr_ok_in_spec | 0.97 | 1.0 | **0.5** | derived (Picovoice Rhino benchmark) |
| asr_ok_over_spec | 0.5 | 0.5 | **0** | ASSUMED (bracket 0-0.96 in note) |
| cue_prevention | 0.3 | 0.5 | 0.5 | derived (Lange 2023, mapping written) |
| cue_lead_frac | 0.25 | 0 | 0 | ASSUMED |
| p_notice | 0.8 | 1.0 | **0.5** | derived (White 2010, upper end) |
| **sim_model_grade** | | **0.367** | **0.200** | |

## Claims

Verdicts are listed as sources / engineering / integrity. C = confirmed, R = refuted, U = unverifiable.

| # | Claim (worker) | Source | Verdicts S / E / I | Fix applied |
|---|---|---|---|---|
| 1 | voice_latency_s 0.8 from Picovoice word emission latency: Moonshine Tiny 780 ms; 9 on-device streaming engines 450-2000 ms, median 780 ms | https://github.com/Picovoice/speech-to-text-benchmark README (fixer re-read: the latency section names no hardware; the Ryzen 9 5900X is named only for Core-Hour and memory) | C / C / C (all: grade or caveat problem) | Re-graded derived (1.0 -> 0.5). Mapping written: acts on the emitted word with no endpoint wait. Note: Rhino endpoint default 1.0 s, range 0.5-5, require_endpoint True (https://raw.githubusercontent.com/Picovoice/rhino/master/binding/python/_factory.py, read); the benchmark keeps the default (src/engine.py, read); so voice_latency_s and asr_ok_in_spec describe different engines; sensitivity at 1.2 s is <= 0.003 |
| 2 | asr_ok_in_spec 0.97 from Rhino 97.6% averaged over cafe and kitchen noise at 6-24 dB SNR, 619 commands, > 50 speakers | https://github.com/Picovoice/speech-to-intent-benchmark (README, result-summary.svg, src/bench.py) | C / C / C (+ integrity problem: needs the same SNR anchor as over_spec) | Re-graded derived (1.0 -> 0.5). The mapping "in-spec = SNR >= +6 dB at the mic, a grammar-constrained engine" is written in src. Note: vendor self-benchmark; the engine differs from the voice_latency_s source. Fixer's check: the working-tree HiFi design puts its 88 dBA limit at 0 dB SNR, outside the benchmark range |
| 3 | p_notice 0.8 from White 2010: with specific what-and-where items 80-90% (51/60, 48/60, 16/20 vs 3/20; pooled 115/140 = 0.82) | https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ (fixer re-read via PMC OAI: "a process involving two individuals"; "the person checking the medication is likely to see what they expect to see") | C / C / C (all three: re-grade) | Re-graded derived (1.0 -> 0.5). src states the mapping (second checker -> self re-check after ASK) and that 0.8 is the upper end. Note adds: order-label mismatch items 9/20 and 12/20 (fixer read); verified sensitivity; a bench replacement |
| 4 | Westbrook 2026: 640 opportunities, 72.2% detected; single 66.3%, IDC 77.7% | https://doi.org/10.1136/bmjqs-2025-019743 (Crossref abstract, fixer re-read) | C / C / C | Wording: "standard five-rights checks not directed at the specific embedded error" (the abstract names the five rights) |
| 5 | Lange 2023 Table 5.4: AR 3, paper 16, tablet 2 errors over 16 runs each; 48 professionals; per-step substance, volume and well highlight | Lange thesis PDF (raw.githubusercontent.com/saschalange/...) | C / C / C | src now lists Lange's error types as "wrong-well misplacements, skipped steps and unnecessary repetitions" (fixer re-read Sec. 4.6) |
| 6 | AR vs paper reduction 0.81 (95% CI 0.34-0.97); tablet 0.88 (0.47-0.99) | derived (Clopper-Pearson on 3/19 and 2/18) | C / C / C | none |
| 7 | Loft 2013: flashing aids 18/48 -> 4/95, RR 0.11 (0.04-0.31); static aids no effect | https://pmc.ncbi.nlm.nih.gov/articles/PMC4428576/ | C / C / C | Note: these are Experiment 2 counts (a single target 39-42 min after the instruction). In Experiment 1 (20 targets over 40 min) aids reduced PM error by a mean of 11 percentage points (Mdiff = 11%); Table 1 rates not read (fixer re-read) |
| 8 | Funk 2017: in-situ instructions on a car line over 11 days gave no improvement (secondary only) | https://arxiv.org/pdf/2008.13419 (secondary); primary doi 10.1145/3056540.3056548 not reachable | U / U / C (secondary) | none; stays marked UNVERIFIED in src |
| 9 | Sprague 2015: version SD 12.1 / 8.0 deg; rarely > ~15 deg | https://doi.org/10.1126/sciadv.1400254 (PMC4507831) | C / C / C | Note quotes the camera pitch sentence ("The optical axes of the cameras were parallel and pitched 10° downward"), which the fixer found in the PMC OAI main text. Engineering's doubt is rejected (below) |
| 10 | P(item in field) 0.983/0.967/0.935/0.899 (66x41) and 0.989/0.976/0.95/0.921 (70x43) at 0/5/8/10 deg down | derived (scipy normal CDF) | C / C / C | Note adds the temple-parallax case (fixer recomputed: 70 mm offset gives 0.879/0.860 LoFi and 0.907/0.892 HiFi at 10 deg down; 40 mm gives 0.894/0.889 and 0.917/0.914). The offset is marked ASSUMED, in the note only |
| 11 | VISOR: hands visible in 94.8% of frames sampled at 25% and 75% of each action (head-mounted GoPro) | https://arxiv.org/abs/2209.13064 | C / C / C (S: no "GoPro") | "GoPro" dropped (fixer: 0 occurrences in the PDF); "annotated frames ... least-blurred frame within +/-10 frames" added |
| 12 | EgoHands: wearer's right hand in 71.1%, left in 53.3% | Bambach ICCV 2015 PDF | C / C / C (S: not the moment of use; I: base is the 4,800 annotated frames) | Moved out of src into note as context: "of the 4,800 pixel-annotated frames", seated tabletop games, "not a bound on in_view". The "0.71-0.95 bracket" wording is removed |
| 13 | Tatler 2011: "essentially all the fixations fall on task-relevant objects" | https://doi.org/10.1167/11.5.5 (PMC3134223) | C / U / C (S: secondary for this point) | src adds "citing Hayhoe et al. 2003 and Land et al. 1999" |
| 14 | Aria: < 35% of frames blur-free at 5 ms / 2 arcmin; deliberately still wearers stay < 3 deg/s; brackets f_still 0.5 | https://arxiv.org/abs/2504.13060 | C (reword) / **R** / **R** | Fixer re-read Sec. 4.2.2 and Fig. 22/23: 3 deg/s is the selection threshold, with faster parts discarded. f_still re-graded to ASSUMED (0.5 -> 0) with the IMU measurement named. Note: "0.5 is a judgement"; inert in current runs (verified) |
| 15 | Skurowski 2022: QR recognition ~0 at 1-1.5 px/module, starts at 2, ZBar ~0.9 at >= 3.5; midpoint 2.75 (2.55-2.9) | https://doi.org/10.3390/s22197230 (PMC9572759) | C / C / C | none (value kept) |
| 16 | zxing-cpp DM detector floor "8 modules x 2 pixels per module", so 2.0 sat at a hard floor | https://github.com/zxing-cpp/zxing-cpp/blob/master/core/src/datamatrix/DMDetector.cpp | **R** / **R** / C (literal quote) | Fixer re-read: line 1130 minSymbolSize = 16 px places and spaces scan lines; line 402 says the detector "works with lower resolution scans (around 2 pixel per module)". Note rewritten as a conflicting indication for Data Matrix, with no success rate; "hard floor" removed from the note and from the rule-change rationale |
| 17 | Whisper Fig. 5 at -4 dB: 0.59 (pub) / 0.68 (white) for Whisper; 0-0.45 / 0-0.66 for 14 other models; ~0.94 at 6 dB | https://arxiv.org/abs/2212.04356 v1 Fig. 5 (worker vector extraction) | C (approx., rendered) / U / U | Moved into the asr_ok_over_spec note as a bracket; "Whisper (the single Whisper curve shown)" |
| 18 | Parakeet TDT 0.6B v2 (MUSAN): test-clean WER 4.40% at 0 dB and 11.82% at -5 dB; average 11.88% and 20.26% | https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 | C / C / C | none (in the note) |
| 19 | Tesseract: drops below ~20 px x-height, "very little chance" below 10 px; TextZoom ASTER 62.4% vs 94.2% | tessdoc FAQ-Old.md; https://arxiv.org/abs/2005.03341 | C / C (width arithmetic) / C | Note: width "about 2.3 px x-height (1.7 if read as 95%/5%), about 2.4-3.2 px of character (cap) height". The "1.4" lower end had no percentile basis |
| 20 | Thin-lens blur circle for Camera Module 3: ~14.6 um (~10 px) at 90 mm, ~56 um (~40 px) at 70 mm; no step closer than 300 mm | derived (data/sensing-compute-power.yaml record rpi-camera-module-3) | C / C / C | none |
| 21 | barcode_min_ppm 2.0 -> 2.75 lowers wl4 per-frame decode 0.84 -> 0.45 (LoFi), 0.61 -> 0.20 (HiFi); R-AI-4..8 unchanged | derived (perception.py formulas); scratch runs | C / C (+ mm_mix and per_channel missing) / C | Rule-change text extended (fixer recomputed): wl1 mm_mix 0.924 -> 0.651 (LoFi, 3.00 px/module) and 0.757 -> 0.324 (HiFi, 2.46); per_channel barcode ALERTs 174 -> 137 (LoFi) and 153 -> 73 (HiFi), unscored |
| 22 | sim_model_grade 0.0 -> 0.367; score LoFi 24.1 -> 28.3, HiFi 24.8 -> 28.1 | calc.metrics; scratch eval.score | C / C / C | After the fixes: **0.200**. The scores are re-measured in Checks; the baseline moved because calc/, data/ and requirements changed concurrently, but the deltas are reproduced |

## Rule changes

One value change, made by the worker and kept by the fixer with a corrected rationale:

**barcode_min_ppm 2.0 -> 2.75** (`assistant/sim/model.yaml`).

Source: Skurowski et al. 2022, https://doi.org/10.3390/s22197230, read via PMC9572759. In synthetic QR
detect-and-decode:

- recognition is "close to zero" at 1-1.5 px/module;
- the decoders "start to recognize anything at Scale = 2";
- "for the scale >= 3.5 ZBar reaches about 0.9".

Taking 0.1 at 2 px/module and 0.9 at 3.5, the 50% point of the simulator's symmetric logistic is 2.75 (range 2.55-2.9).
This is derived, grade 0.5.

The worker's claim that "the old 2.0 put the 50% point at zxing-cpp's hard Data Matrix floor" is **withdrawn**. That
constant only spaces the scan lines, and the same file says the Data Matrix detector works at about 2 px/module. This is
now recorded in the note as a conflicting indication for Data Matrix, with no success rate.

Effect on per-frame 2D-code decode:

| Step | LoFi | HiFi |
|---|---|---|
| wl4 weigh1/weigh2 | 0.841 -> 0.448 (2.67 px/module) | 0.612 -> 0.195 (2.18 px/module) |
| wl1 mm_mix | 0.924 -> 0.651 (3.00 px/module) | 0.757 -> 0.324 (2.46 px/module) |

Back to back, 300 runs, seed 7, fixer's scratch copies. HEAD model.yaml (2.0) vs the final model.yaml (2.75):

| Code and designs | Tier | R-AI-4 | R-AI-5 | R-AI-6 /h | R-AI-7 /h | R-AI-8 | Before and after |
|---|---|---|---|---|---|---|---|
| committed sim + committed designs | LoFi | 0.886 | 0.812 | 0.24 | 2.7 | 0.827 | identical |
| committed sim + committed designs | HiFi | 0.947 | 0.921 | 0.17 | 1.75 | 0.928 | identical |
| working-tree sim + committed designs | LoFi | 0.855 | 0.742 | 0.19 | 4.79 | 0.771 | identical |
| working-tree sim + committed designs | HiFi | 0.927 | 0.885 | 0.12 | 2.86 | 0.901 | identical |
| working-tree sim + working-tree designs (snapshot) | LoFi | 0.852 | 0.728 | 0.67 | 4.72 | 0.758 | identical |
| working-tree sim + working-tree designs (snapshot) | HiFi | 0.920 | 0.854 | 0.14 | 3.83 | 0.879 | identical |

The R-AI rows do not change because label OCR q >= 0.986 dominates every barcode step.

These outputs do change (unscored; working-tree sim with committed designs):

- per_channel barcode-tagged ALERTs: LoFi 174 -> 137 and HiFi 153 -> 73;
- alert_compliance_by_channel barcode: 0.197 -> 0.18 (LoFi) and 0.21 -> 0.268 (HiFi);
- 30-31 fields in total change in sim_*.json, all in the per_channel and sensitivity blocks.

No other v changed. The evidence grades of p_notice, voice_latency_s, asr_ok_in_spec, f_still and asr_ok_over_spec
changed (see Fixes made). These are not value changes, so R-AI-4..8 are unaffected.

## Fixes made

1. **p_notice: primary -> derived** (all three lenses). src now opens "derived: detection rate of seeded errors by an
   independent second checker ... mapped to an operator re-checking their own step after an ASK".
   - It quotes White's confirmation-bias sentence and calls 0.8 the upper end of the mapping.
   - It adds the Westbrook 2026 figures (0.722 overall, 0.663 single check, 0.777 IDC) with corrected wording.
   - The note adds White's non-specific mismatch items (9/20, 12/20), the verified sensitivity and a bench
     replacement (n >= 20 operators x 10 seeded errors).
2. **voice_latency_s: primary -> derived** (sources lens; the other two asked for the endpoint caveat).
   - src states the mapping: the recogniser acts on the emitted word with no endpoint wait. It also says the latency
     section names no hardware.
   - The note gives Rhino's endpoint defaults (1.0 s, range 0.5-5 s, require_endpoint True), which the fixer read in
     _factory.py, and the benchmark's use of the default (engine.py). It says voice_latency_s and asr_ok_in_spec
     describe different engines and adds the verified sensitivity.
3. **asr_ok_in_spec: primary -> derived** (integrity lens, preferred option). src writes the mapping: a design's limit
   is taken as SNR >= +6 dB at the mic, and a grammar-constrained on-device engine is assumed. The note adds that it is
   a vendor self-benchmark and that the engines differ.
4. **f_still: derived -> ASSUMED** (engineering and integrity; the sources lens wanted a reword).
   - src keeps the Aria general-motion bound (< 0.35 below 6.7 deg/s). It explains that 3 deg/s was a selection
     threshold, and it names the IMU measurement.
   - The note says "0.5 is a judgement" and that f_still is inert in current runs. Verified two ways: max blur per
     character 0.279 LoFi and 0.140 HiFi below blur_frac_max 0.3, and f_still = 0 giving identical R-AI-4..8.
   - It also notes that the Aria 6.7 deg/s criterion is not the simulator's split (about 10.7 deg/s for a 20 px LoFi
     character at 8 ms).
5. **asr_ok_over_spec: derived -> ASSUMED** (sources lens).
   - src names the reason: the limit has no sourced SNR anchor, no recogniser is chosen, and the bracket runs about
     0-0.96. It also names the hangar-noise playback measurement.
   - The note keeps the Whisper, Parakeet, Rhino and Lombard bracket and adds the integrity lens's points: only LoFi
     is over its limit in current runs, the LoFi design's own ASSUMED +13.3 dB anchor, and 0.5 is the pessimistic end.
   - It also records an engineer followup to compute ASR success from SNR.
6. **barcode_min_ppm note** (sources and engineering refuted the "hard floor" reading). It is now a conflicting
   indication citing DMDetector.cpp lines 402 and 1130. The "hard floor" wording is removed from the note and from the
   rule-change rationale.
7. **in_view** (all three lenses: wording).
   - "GoPro" is removed, and VISOR's frame selection is described.
   - EgoHands moves to the note, with its 4,800-annotated-frame base and tabletop setting, as context rather than a
     bound.
   - src says "0.85 is a judgement discount below these estimates (0.90-0.98) ... neither measured".
   - The note adds the parallax computation, with the lateral offset marked ASSUMED, and quotes Sprague's camera pitch.
   - Tatler is marked as citing Hayhoe and Land.
8. **cue_prevention**:
   - Tang's abstract is marked "known only from a web-search extract, UNVERIFIED".
   - Lange's error types now include unnecessary repetitions.
   - The Loft note now separates Experiment 2 (single target, 39-42 min) from Experiment 1 (20 targets, mean -11
     percentage points).
   - "Lab point estimates (Lange, Loft Experiment 2)".
9. **in_view_display**: the misquote of research/wetlab-domain.md line 159 is fixed to "pipette volume-window digits
   are about 3-4 mm ... ASSUMED there".
10. **blur_frac_max note**: corrected per-read sensitivity.
    - LoFi 0.279 applies only to the 20 px label reads: wl1 mm_primer_f, mm_primer_r, mm_probe, wl2 t1 and am1
      install. wl3 is 0.251, all other LoFi reads 0.079-0.233, and HiFi 0.039-0.140.
    - At 0.25: LoFi R-AI-5 0.742 -> 0.737, R-AI-7 4.79 -> 4.96/h, R-AI-8 0.771 -> 0.767; HiFi unchanged (verified).
    - The working-tree designs (4 ms exposure) are at <= 0.140.
11. **ocr_logistic_width_px note**: the width arithmetic is corrected to about 2.3 px x-height for 10%/90% (1.7 for
    5%/95%), or 2.4-3.2 px of cap height. The unsupported 1.4 lower end is removed.
12. **Header comment**: the src-form legend now says a value picked inside a bracket counts as ASSUMED.

## Rejected review points

- **Engineering lens: "'Sprague's scene cameras were pitched 10 deg down' is not in the PMC main text."** Wrong. The
  PMC OAI full text of PMC4507831 contains "The optical axes of the cameras were parallel and pitched 10° downward to
  maximize the field of view that was common to the tracker and cameras". The sources and integrity lenses also found
  it. Kept, and now quoted in the in_view note.
- **Integrity lens verdict "zxing-cpp floor ... confirmed".** The literal comment is quoted correctly. But the claim was
  that it is a decoder's hard floor on pixels per module, and that is wrong. The constant only places and spaces scan
  lines, and line 402 of the same file says the detector works at about 2 px/module. I side with the sources and
  engineering refutations.
- **Integrity lens: "The README names the machine as a Ryzen 9 5900X desktop"** (for the latency figure). Only the
  Core-Hour and Peak Memory sections name it; the Word Emission Latency section names no hardware (fixer re-read). The
  note now says this.
- **Sources lens fix for f_still: keep 'derived' and reword.** Not taken. The bracket is one-sided: < 0.35 for general
  motion, while the "head still" end is a selection threshold that bounds nothing. A pick inside it is an assumption,
  and the engineering and integrity lenses both asked for ASSUMED. The rewording the sources lens wanted is included
  in the new src and note.
- **Integrity lens alternative: the integrator rules that 6-24 dB defines in-spec and keeps asr_ok_in_spec at 1.0.**
  Not taken. The working-tree HiFi design declares its 88 dBA limit at 0 dB SNR, which is outside the benchmark's
  6-24 dB range, and neither design names a grammar-constrained engine. The source therefore does not state the
  simulator's quantity for these designs, so the grade is derived.
- **Sources lens alternative: set voice_latency_s v to 1.0 to match Rhino.** Not taken. No design has chosen Rhino,
  and 0.8 s is the right figure for a streaming keyword trigger. A value change would need a chosen engine. The
  sensitivity is tiny: at 1.2 s, R-AI-4, -5 and -8 change by <= 0.003.
- **Sources lens alternative: lower p_notice to 0.72.** Not taken. Westbrook's 0.722 is for non-directed five-rights
  checks, also a different setting. No source gives a self-check rate after a specific prompt, so the value stays 0.8
  and is documented as the upper end of the mapping. Because p_notice drives the rows (HiFi R-AI-8 falls to 0.883 at
  0.70), this is listed under Open questions and Issues left as the top bench item.
- **Engineering lens: in_view note "so 0.85 is that case less look-ahead".** Only partly taken. The parallax numbers
  (recomputed) are in the note, but the lateral offset is ASSUMED, and a derivation is no better than its ASSUMED
  input. So src calls 0.85 a judgement discount below the sourced gaze-model estimates rather than a computed value.
- **Engineering lens: "in Experiment 1 ... the reduction there was only 11 percentage points".** The 11-point mean
  difference is right (t(140) = 6.31, Mdiff = 11%). But "only" implies a smaller effect, and the Experiment 1
  per-condition rates are in a table I did not read: the aid conditions may have been near floor, which would make the
  relative effect large. The note records the absolute difference without calling it smaller.
- **Integrity lens: "HiFi's 95 dBA limit is never exceeded".** Still true in effect, but the working-tree HiFi limit is
  now 88 dBA. All four AM procedures are "hangar" (85 dBA), so HiFi is within its limit in both the committed and the
  working-tree design. The note is worded to cover both.

## Checks

| Check | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` | `1 source errors; 453 data records`. 0 errors in assistant/sim/model.yaml. The one error is `designs/lofi/params.yaml ai.channels.count.fp: data/perception-channels.yaml#chan-count-vlm-1024.fp says 1.0, param says 0.24`, a file this item does not own (concurrent design edit); reported, not touched |
| `yaml.safe_load` on the scratch file and on the installed model.yaml | parse; the same 16 keys in the same order as HEAD; the only v that differs from HEAD is barcode_min_ppm |
| `python3 -c "from calc.metrics import sim_model_grade; print(sim_model_grade())"` | HEAD 0.0; worker 0.3667; final **0.2** |
| `python3 -m pytest -q` (repo working tree) | **53 passed** |

Private sim and score checks: scratch copies under /tmp/claude-0/s/889169790501/scratchpad, `ARGLASSES_OUT=$(mktemp
-d)`, `python3 -m assistant.sim.run --runs 300 --seed 7 && python3 -m eval.score --quiet`. Each copy has the current
working-tree calc/, eval/, requirements and data. The scores differ from the worker's 24.1 / 24.8 baseline because
those files changed concurrently. The deltas match the worker's: +4.2 LoFi and +3.3 HiFi for 0.367.

| Copy | model.yaml | LoFi score | HiFi score | Claimed LoFi / HiFi | R-AI evidence |
|---|---|---|---|---|---|
| committed sim + committed designs | HEAD | 32.1 | 30.7 | 96.3 / 99.3 | 0.00 |
| | worker | 36.3 | 34.0 | 96.3 / 99.3 | 0.18 |
| | **final** | **34.4** | **32.5** | 96.3 / 99.3 | 0.10 |
| working-tree sim + committed designs | HEAD / worker / final | 32.1 / 36.3 / 34.4 | 30.7 / 34.0 / 32.5 | 96.3 / 99.3 | |
| working-tree sim + working-tree designs (snapshot) | HEAD / worker / final | 63.4 / 67.7 / 65.7 | 60.5 / 63.7 / 62.2 | 94.8 / 96.1 | |

R-AI-4..8 are identical for HEAD, worker and final in each copy (values in Rule changes).

Sensitivity sweep (working-tree sim + committed designs, seed 7, 300 runs; R-AI-4 / 5 / 6 / 7 / 8). Base: LoFi
0.855 / 0.742 / 0.19 / 4.79 / 0.771; HiFi 0.927 / 0.885 / 0.12 / 2.86 / 0.901.

| Variant | LoFi | HiFi |
|---|---|---|
| p_notice 0.70 | 0.826 / 0.727 / 0.19 / 4.79 / 0.757 | 0.900 / 0.864 / 0.12 / 2.86 / **0.883** (claimed 99.3 -> 99.1) |
| p_notice 0.66 | 0.815 / 0.719 / 0.19 / 4.79 / 0.750 | **0.890** / 0.854 / 0.12 / 2.86 / **0.875** (claimed 98.9) |
| f_still 0 | identical | identical |
| voice_latency_s 1.2 | 0.858 / 0.743 / 0.19 / 4.77 / 0.772 | 0.929 / 0.884 / 0.12 / 2.83 / 0.902 |
| blur_frac_max 0.25 | 0.854 / 0.737 / 0.21 / 4.96 / 0.767 | identical |
| in_view 0.95 | 0.874 / 0.782 / 0.20 / 4.05 / 0.806 | 0.941 / 0.916 / 0.15 / 2.19 / 0.925 |
| cue_prevention 0.81 | R-AI-8 0.820 (others same) | R-AI-8 0.930 (others same) |
| asr_ok_over_spec 0.9 | 0.864 / 0.780 / 0.19 / 4.89 / 0.811 | identical (no over-limit procedure) |

External re-reads by the fixer (curl, no web searches used):

- Picovoice STT README; Rhino `_rhino.py` and `_factory.py`; speech-to-intent `src/engine.py`;
- zxing-cpp `DMDetector.cpp`;
- the Aria PDF (arXiv 2504.13060);
- PMC OAI for PMC3002832 (White), PMC4507831 (Sprague) and PMC4428576 (Loft);
- the Crossref abstract of 10.1136/bmjqs-2025-019743 (Westbrook);
- the EgoHands ICCV 2015 PDF; the VISOR PDF (arXiv 2209.13064); the Lange thesis PDF;
- research/wetlab-domain.md line 159; data/procedural-error-detection-ai.yaml#stat-tang-2003-ar-assembly.

## Issues left

1. **Acceptance not met.**
   - Non-ASSUMED constants: 6, target >= 8.
   - Constants graded 1.0 from a primary source: 0, target >= 5.
   - sim_model_grade: 0.200, target >= 0.45.

   Published evidence cannot close this gap: no source states the simulator's quantities for this system. The grade
   can rise only through MEASURED sources (items 2-5).

   *Acceptance:* sim_model_grade() >= 0.45 with every 1.0 grade coming from `MEASURED: bench/results/<log>` or a
   primary source stating the simulator's own quantity.
2. **Bench, human factors: p_notice self-check (top priority).** It drives HiFi R-AI-8 below target at 0.70.
   - Protocol: n >= 20 operators x 10 seeded errors each in wl1 and am2. The operator performs the step, then receives
     an ASK naming the step and item. p_notice = share found, with a Wilson 95% CI.
   - *Acceptance:* p_notice.src = `MEASURED: bench/results/<log>`, and the R-AI-4..8 effect on both tiers is logged as
     a rule change if v moves.
3. **Bench, ASR: one recogniser for all three voice constants.** Measure voice_latency_s, asr_ok_in_spec and
   asr_ok_over_spec on the design's chosen recogniser, on the target compute (Pi 5 / J4012).
   - Protocol: 50 speakers x 20 "next / back / repeat" commands through the design mic, under 60 / 75 / 85 / 95 dBA
     hangar-noise playback.
   - *Acceptance:* all three src are MEASURED from one engine, and latency is measured from end of utterance to
     command (endpoint included).
4. **Bench B-14/B-15: decoder and OCR fits.**
   - Constants: barcode_min_ppm (zxing-cpp Data Matrix 10x10-14x14 ECC200, 1.5-4 px/module), ocr_logistic_width_px,
     blur_frac_max and misread_base.
   - These resolve the QR-vs-Data-Matrix conflict for barcode_min_ppm.
   - *Acceptance:* each src is `MEASURED: bench/results/<log>`, with >= 200 frames or crops per cell (>= 10,000 for
     misread_base).
5. **Bench, human factors: viewing and cue constants.**
   - f_still: 200 Hz glasses IMU, n >= 10 operators x 2 procedures.
   - in_view and assoc_err: head camera plus overhead reference, >= 200 picks.
   - in_view_display: >= 50 events per instrument x 4 instruments x 5 users.
   - cue_lead_frac: video annotation of first irreversible actions, 10 operators x 3 runs.
   - cue_prevention: A/B with n >= 20 per arm, errors by class.

   *Acceptance:* each src is MEASURED.
6. **Engineer: weight sim_model_grade by sensitivity** (calc/metrics.py, not owned here). f_still and
   defocus_px_factor are inert, and barcode_min_ppm does not move R-AI-4..8. p_notice, in_view, asr_ok_over_spec and
   cue_prevention drive the rows.

   *Acceptance:* a seed-fixed sweep sets the weights, with a floor so no weight is zero, plus a test showing that
   sourcing an inert constant raises the grade less than sourcing p_notice.

## Follow-ups

- **Engineer: move the constants hard-coded in assistant/sim into model.yaml with {v, src}.**
  - perception.py: misread slope 0.02, moving_ok 0.2, misread emission 0.5, barcode logistic width 0.4 (Skurowski
    supports about 0.34), detail and count sigmoid width 3.0, latency jitter 0.8-1.25, bogus-value multipliers
    [0.1, 10, 0.5, 2].
  - trace.py: commit_grace (0.25 of the step, <= 5 s).

  *Acceptance:* calc.sources shows 0 errors, and seed-7 sim outputs are unchanged at unchanged values.
- **Engineer: compute ASR success from the SNR at the mic per design and procedure** (speech level, mouth-to-mic
  distance, noise dBA, recogniser curve) instead of the binary asr_ok_in_spec / asr_ok_over_spec switch.

  *Acceptance:* a unit test where a design 3 dB over its limit gets a higher success than one 10 dB over.
- **Engineer: run.py PREVENTABLE leaves out wrong_well**, although Lange's per-step cue mostly prevented well
  misplacements. Add it when the CUE carries the target well, or document why not.

  *Acceptance:* a test where a well-carrying cue prevents wrong_well with P = cue_prevention.
- **Engineer: give run.py's timely-cue window trace.commit_grace's 5 s cap and a lower bound** (Loft 2013: static aids
  had no effect).

  *Acceptance:* a test where a cue one step early and a cue after commit_grace are not timely.
- **Engineer: replace DEFOCUS_PX_FACTOR with the thin-lens blur circle** from camera f, N, pixel pitch and focus.

  *Acceptance:* p_text_frame at 90 mm and 70 mm matches the blur-circle size within 10% in a unit test.
- **Engineer: model motion blur in the barcode channel, and the utterance's own duration in voice step_start.**

  *Acceptance:* both modelled, or both listed as ASSUMED constants in model.yaml.
- **Designers (LoFi, HiFi):**
  - Source audio.asr_noise_dba as an SNR margin at the mic. The ANSI S3.5 speech-level record is UNVERIFIED, and the
    mouth-to-mic distance is ASSUMED.
  - Add camera.vfov_deg, camera.pitch_deg and the camera's lateral offset from the eye as design params, so in_view
    can be computed per design.

  *Acceptance:* the params cite data records whose own src is a primary URL.
- **Requirements owner:**
  - ocr_min_px 12 is below Tesseract's implied 50% point (about 18-21 px character height); state which OCR engine it
    represents.
  - read_head_rate_dps 10 is close to the Aria median of about 12.8 deg/s (a scout's derivation).

  *Acceptance:* both reference values carry a src.

## Open questions

- **p_notice: keep 0.8 or lower it?** 0.8 is the upper end of the White mapping. A self-check after a specific prompt
  is expected to be lower, through confirmation bias. At 0.70, HiFi R-AI-8 (0.883) misses its 0.90 target with the
  working-tree sim code and committed designs. The working-tree designs are already at 0.879. No published self-check
  rate was found; the fixer did not change v without a source. Does the integrator want a rule change, or should it
  wait for the bench?
- **asr_ok_in_spec as derived.** The integrity lens offered the integrator the option to rule that 6-24 dB SNR defines
  "in spec" and keep 1.0. I rejected that (see above), but the integrator may decide otherwise. If so, the grade
  becomes 0.233.
- **Other hosts would verify more:**
  - dl.acm.org: Tang 2003 error counts; the Funk 2017 PETRA primary.
  - www.nrc.gov or www.osti.gov: THERP NUREG/CR-1278 checker HEPs, a possible primary for a prompted re-check.
  - www.cis.rit.edu: Gaze-in-Wild raw head velocities for f_still.
- **in_view is still one constant for two designs.** It depends on the camera's vertical field and pitch, which the
  HiFi params do not give (0.92 at 16:9 vs 0.98 at 4:3 with 10 deg downward gaze).
