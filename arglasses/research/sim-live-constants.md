# Live ASSUMED simulator constants: sources, mappings and a model.yaml patch for cycle 4

- **Topic:** the four live ASSUMED constants of `assistant/sim/model.yaml` (`in_view_display`, `assoc_err`,
  `asr_ok_over_spec`, `cue_lead_frac`), plus the `p_notice` note fix from B-66
- **Date researched:** 2026-12-05 (worker, then fixer after a three-lens red-team review the same day)
- **Role:** researcher, cycle 3, side-lane item `sim-live-constants` (B-28 part 1, B-66)
- **Files:** this note and `data/sim-live-constants.yaml`. `assistant/sim/model.yaml` is frozen this cycle, so every
  change below is a proposed patch for cycle 4's model.yaml owner (the P4b switch item).

## Summary

One of the four constants has an honest mapping. **asr_ok_over_spec goes from 0.5 (ASSUMED) to 0.75 (derived).**
- It scales the in-spec success, 0.97, by a keyword spotter's accuracy at the setting SNR relative to its mean
  accuracy over 6-24 dB. That band is the range whose average the in-spec benchmark (Picovoice Rhino, 97.6 %)
  reports. The curve is López-Espejo et al. 2023, Table 1, unseen noise recordings.
- The simulator applies the constant at every LoFi step boundary whose setting is over LoFi's limit: 30 in the
  hangar (-3.6 dB SNR at the mic, mapped to 0.694) and 9 in wl3 (+9.2 dB, mapped to 0.954). Their boundary-weighted
  mean is 0.754.
- The review found that the worker's 0.73 anchored a 6-24 dB average to the +6 dB point, which runs optimistic, and
  that two of the stated reasons for choosing the curve were false. Both are fixed here (Finding 1).

The other three stay ASSUMED, with notes that list the sources checked:
- **in_view_display:** only the in-field half has a source (Zheng et al. 2025: about 0.92 for LoFi, 0.95 for HiFi
  rev 2), and it conflicts with hand-object datasets. Display facing, thumb occlusion and how often the wearer looks
  at the display have none.
- **assoc_err:** no paper publishes a per-read neighbour-attribution rate. AP scores do not map to it.
- **cue_lead_frac:** the eye-hand timing data describe 3-6 s action units, not 10-600 s multi-action steps. They
  favour an absolute cue window (B-31) over a fraction.

Private run on copies of HEAD c1102e2 and of the later HEAD 81aafc4 (identical results; model.yaml in both is
identical to ee48086), 100 runs, seed 7:
- sim_model_grade 0.267 -> 0.300;
- LoFi 63.0 -> 63.4 (claimed 88.9 both); HiFi 60.8 -> 61.1 (claimed 91.6 both). HiFi's gain is evidence credit
  only: its simulator output is byte-identical (B-46 loophole class).

**Preconditions for cycle 4** (in the patch section): apply the value change only while HiFi's ASR limit stays at or
above 85 dBA, and log HiFi's gain as non-progress unless B-46 lands first.

**The item's acceptance (1), at least 2 of 4 constants re-sourced, is not met.**

## Findings

### 1. asr_ok_over_spec: derived, 0.5 -> 0.75

**Code path.**
- `assistant/sim/perception.py` lines 199-200 set `self.asr_ok = ASR_OK_IN_SPEC` when the procedure's setting
  `noise_dba` is at or below the design's `audio.asr_noise_dba`; otherwise they set `ASR_OK_OVER_SPEC`.
- Line 267 emits a voice `step_start` at each step boundary, performed or not, with P = `voice.compliance` (default
  0.85) x `asr_ok`. The constant is therefore a per-boundary success probability.
- Settings (`assistant/procedure.py` SETTINGS, commented ASSUMED there): lab_bench 60, bsc 65, hangar 85 dBA.
- LoFi's limit is 63.8 dBA (`designs/lofi/params.yaml` `audio.asr_noise_dba`, rev 1.1 and rev 1.2). Each run
  therefore puts LoFi over the limit at 39 step boundaries: 30 in am1-am4 (hangar; 10 + 5 + 8 + 7 steps) and 9 in wl3
  (bsc). Every procedure runs once per run.
- HiFi's limit, 88 dBA, is above every setting its procedures use (HEAD and working tree), so HiFi never reaches
  this constant. Its simulator output is byte-identical at every value tried.

**Setting SNR.** The LoFi limit derivation (same params src) gives the A-weighted SNR at its glasses-frame mic as
SNR_A = 40.2 + 10.6 - 0.64 N:
- hangar (85 dBA): -3.6 dB;
- wl3 (65 dBA): +9.2 dB.

LoFi's limit sits at +10 dB (63.8 dBA). P8 rule 2(b) keeps it there (`asr_limit_snr_db` 10 for LoFi), so wl3 stays
over the limit.

**What 0.97 is.** `asr_ok_in_spec` (0.97) is Picovoice Rhino's command acceptance "(Averaged across various noisy
environments)" over 6-24 dB SNR in 3 dB steps. The benchmark's default SNR list is `range(24, 3, -3)`, i.e. 24, 21,
..., 6 dB (https://raw.githubusercontent.com/Picovoice/speech-to-intent-benchmark/master/src/bench.py line 30, read
2026-12-05). The simulator puts a design's limit at the bottom of that range, +6 dB. Its note gives about 0.935 at
6 dB and about 0.99 at 21-24 dB (a scout's plot read). So 0.97 is the in-spec success averaged over the band, not the
success at +6 dB.

**Sources read (2026-12-05).**

| Source | What | Values used | Where |
|---|---|---|---|
| López-Espejo et al. 2023, arXiv 2211.10565 (v1 and v2 identical for these rows) | CNN keyword spotting, 40-channel log-Mel. 10 Speech Commands keywords + filler. Noisy GSCD: NOISEX-92 / CHiME-3 noise. Multi-condition training on eight noise types (vehicle interior, factory 1, bus, pedestrian street, white, babble, machine gun, F-16 cockpit) at 0-20 dB. 497 test utterances per noise x SNR. Mean of 5 trained models | Unseen noise recordings (factory 2, Buccaneer jet cockpit, café, street junction) at -10 / -5 / 0 / 5 / 10 / 15 / 20 dB: 37.17 / 61.38 / 78.86 / 86.87 / 91.92 / 93.66 / 94.58 %; clean 96.13. Seen noise: 51.26 / 67.61 / 82.27 / 90.48 / 93.43 / 94.08 / 95.36 %; clean 96.09 | https://arxiv.org/pdf/2211.10565v2 Table 1 (PDF p.4); setup Sec. 3.1-3.2 (PDF p.2) |
| Mørk et al. 2024, arXiv 2403.18560 | KWT-1 transformer on Speech Commands V2 (35 keywords), 20 % of the labels for supervised training; noisy training with BUS, PED, STR, SSN at -10..20 dB; unseen = babble, café | Data2Vec-denoising seen -5..20 dB: 0.500 / 0.665 / 0.769 / 0.825 / 0.854 / 0.868; unseen 0.446 / 0.648 / 0.765 / 0.823 / 0.855 / 0.871 (clean 0.876). Baseline-clean (clean training) unseen 0.212 / 0.376 / 0.548 / 0.661 / 0.738 / 0.783; Baseline-MTR unseen 0.341 / 0.517 / 0.640 / 0.714 / 0.761 / 0.784 | Tables 4-5, PDF p.4; Sec. 3.1, PDF p.2 |
| Mohanty et al. 2021, arXiv 2109.07930 (the paper behind LoFi's +10 dB limit) | SCN and TC-ResNet8 trained at random SNR in [-5, +10] dB | Text only: '~10% fall in accuracy as test noise level increases to -5dB' (noise known); 'at -5dB there is almost a 40% difference' (known vs unknown). Figures are raster images, so the per-point values are the scout's pixel reads (UNVERIFIED) | Sec. 4.1-4.2, Figs. 3-4 (PDF pp.7-8) |
| Picovoice speech-to-intent benchmark | The SNR list behind asr_ok_in_spec's 97.6 % | `default=list(range(24, 3, -3))` | https://raw.githubusercontent.com/Picovoice/speech-to-intent-benchmark/master/src/bench.py line 30 |
| Parakeet TDT 0.6B v2 model card | Long-form transcription WER under MUSAN noise | Average WER 6.95 / 8.23 / 11.88 / 20.26 % at +10 / +5 / 0 / -5 dB (already in model.yaml since cycle 1) | https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 |
| Whisper Fig. 5 (cycle-1 read) | Word accuracy at -4 dB | 0.59 (pub noise), 0.68 (white noise) | https://arxiv.org/abs/2212.04356 |

**Mapping.**

The simulator's quantity is the success of a step command at a step boundary whose setting noise is above the
design's limit, averaged over the boundaries where the simulator applies it. With acc the keyword spotter's curve
(linear in dB; above 20 dB held at the 20 dB value), and band = {6, 9, 12, 15, 18, 21, 24} dB:

`success(setting) = asr_ok_in_spec x acc(SNR_setting) / mean_band(acc)`

`asr_ok_over_spec = boundary-weighted mean of success(setting) over the over-limit settings`

The curve supplies only its accuracy at the setting relative to its accuracy over the band in which the in-spec value
was measured. Unseen-noise rows:
- acc over the band: 87.88 / 90.91 / 92.62 / 93.66 / 94.21 / 94.58 / 94.58 %, mean 92.63 %.
- Hangar: acc(-3.6) = 61.38 + 0.28 x 17.48 = 66.27 %; 0.97 x 66.27 / 92.63 = **0.694**.
- wl3: acc(+9.2) = 86.87 + 0.84 x 5.05 = 91.11 %; 0.97 x 91.11 / 92.63 = **0.954**.
- Weighted 30 : 9: (30 x 0.694 + 9 x 0.954) / 39 = **0.754**, proposed v 0.75.

Variants (all in the patch note):
- Hangar only (if LoFi's limit moves to 65 dBA or above, so that wl3 is in spec): 0.69.
- Seen-noise rows: 0.741 hangar, 0.79 weighted.
- 21 and 24 dB held at the clean value instead of the 20 dB value: 0.691 hangar.
- Worker's +6 dB point anchor (rejected, see review): 0.732 hangar, 0.787 weighted.
- Rhino's own 6 dB point (about 0.935, plot read, UNVERIFIED) x 66.27 / 87.88: 0.705 hangar.
- Absolute accuracy at -3.6 dB instead of a ratio: 0.663 (unseen), 0.717 (seen).

**Why this curve.**
- Two per-SNR tables on a command-sized vocabulary were read: López-Espejo (10 keywords + filler, full GSCD training
  set) and Mørk (35 keywords, 20 % of the labels). The rule used to choose: `asr_ok_in_spec` takes the design's
  recogniser to keep about 0.97 over 6-24 dB. López-Espejo's 6-24 dB mean is 92.6 % (unseen) and 93.9 % (seen).
  Mørk's models average 0.84 (Data2Vec-denoising), 0.74 (Baseline-MTR) and 0.69-0.71 (Baseline-clean) there. A
  recogniser that weak in the band would contradict the in-spec constant, so López-Espejo is the only curve read that
  is consistent with it.
- Unseen rather than seen rows: the hangar noise recordings are in no training set. The CNN was multi-condition
  trained on eight noise types, including factory 1 and F-16 cockpit, at 0-20 dB (Sec. 3.1, PDF p.2). "Unseen" means
  unseen recordings of familiar kinds of noise, not unseen kinds. (The worker's text said jet-cockpit and factory
  noise were absent from training; that was wrong.)
- The design recogniser: LoFi rev 1.2 (HEAD) names Vosk small-en-us-0.15 with a two-word grammar
  (`designs/lofi/params.yaml` `audio.mic`), whose noise robustness is not published. HiFi names no engine. The
  mapping follows the recogniser class that `asr_ok_in_spec` already takes (a grammar-constrained command engine
  that keeps benchmark accuracy in noise). An engine without noise training would lose more below +6 dB (bracket
  below), so the value is optimistic for such an engine.

**Bracket from the other curves.** Hangar term, band-anchored where the curve reaches 20 dB:

| Curve | Hangar (weighted 30:9) |
|---|---|
| López-Espejo, unseen (used) | 0.694 (0.754) |
| López-Espejo, seen | 0.741 (0.79) |
| Mørk Data2Vec-denoising, seen / unseen | 0.63 / 0.58 |
| Mørk Baseline-MTR, seen / unseen | 0.56 / 0.51 |
| Mørk Baseline-clean (no noise training), seen / unseen | 0.39 / 0.35 |
| Mohanty, noise known / unknown in training (+6 dB point anchor; band anchor lower) | 0.88 / 0.57 (UNVERIFIED pixel reads) |
| Parakeet, 1 - WER (+6 dB point anchor) | 0.87 |
| Whisper at -4 dB, absolute | 0.59-0.68 |

The honest bracket is about 0.35-0.88. 0.69 / 0.75 is a mapping from the one curve consistent with
`asr_ok_in_spec`, chosen by the rule above, not a pick inside the bracket. Whether that rule is accepted is an open
question for the integrator (Open question 1).

**Caveats** (all in the patch note):
1. **Weighting.** The value is the boundary-weighted mean over LoFi's current over-limit settings. If LoFi's limit
   moves to 65 dBA or above, wl3 becomes in-spec and the hangar term alone, 0.69, applies.
2. **Setting noise.** The hangar's 85 dBA is the simulator's own setting (`assistant/procedure.py` SETTINGS, commented
   ASSUMED there; `requirements/use-cases.md` gives hangars 75-95 dBA). Across that range the hangar term moves from
   0.87 (75 dBA, +2.8 dB) to 0.39 (95 dBA, -10.0 dB); with the +6 dB point anchor 0.92 to 0.41. The value holds only
   for the simulator's settings; re-derive it if SETTINGS change.
3. **SNR convention.** López-Espejo does not say how the noisy GSCD SNR is measured. The definition is in its
   reference [8] (IEEE/ACM TASLP 29:2254-2266, 2021), not read because vbn.aau.dk and par.nsf.gov are unreachable. If
   SNR is measured over the whole 1 s clip, the speech-active SNR is higher and the mapped value falls.
4. **Weighting of the SNR.** LoFi's SNR is A-weighted. Hangar noise is heavy at low frequencies, so its unweighted SNR
   is lower and the value is optimistic.
5. **Speech.** The test words are read, isolated keywords: 'next' is not among them, and there is no Lombard speech.
   The Lombard rise is already in the LoFi SNR formula.
6. **LoFi SNR inputs.** The -3.6 dB rests on LoFi's own-voice gain, which is UNVERIFIED as a G2 figure. With +14 dB in
   every band the hangar is -2.1 dB (hangar term 0.75); at -5 dB it is 0.64; at -7.6 dB (the hangar read with the
   limit at +6 dB) 0.51.
7. **Recogniser.** See "Why this curve": optimistic for a recogniser without noise training (Mørk Baseline-clean
   0.35-0.39).
8. **HiFi.** HiFi never runs over its limit today. P8 rule 2(b) asks the HiFi designer to re-derive the limit at +6 dB
   (about 82 dBA; `cycles/c003/rule-review/P8.md` line 43). Then HiFi's 30 hangar boundaries would sit at about
   +3 dB SNR at its boom mic (88.34 dB speech, 85 dBA noise), where this mapping gives 0.88 (0.93 with the point
   anchor). A single constant of 0.75 would understate HiFi there. So the value change is conditional on HiFi's limit
   staying at or above 85 dBA (patch precondition 1).
9. **Scope.** The engineer follow-up stands: compute ASR success from the SNR at the mic per design and procedure,
   with this curve, instead of a binary in/over-limit constant. That removes caveats 1, 2 and 8.

**Verdict:** derived, 0.75. The src names the arXiv table, the Picovoice benchmark script, six data-record specs
(URL-sourced, grade 1.0) and two repo files (0.5). It grades 0.5 under the HEAD rules (P11(c)). Its 0.5 treats the
simulator's SETTINGS values as the definition of the simulator's quantity, not as an input; SETTINGS is commented
ASSUMED in `assistant/procedure.py`, and the integrator rules whether calc's ASSUMED-input rule applies (Open
question 2).

### 2. in_view_display: stays ASSUMED (v 0.6, note extended)

**Code path.**
- `perception.py:312` makes one draw per value-display event: `rng.random() < in_view` (or the step's own
  `value.in_view`, which P3(3) now forbids).
- The draw gates the k-of-n OCR of every value read that goes through the camera. Given the draw, the read needs
  `ai.policy.k_confirm` (2) of the `ai.channels.text.frames` frames (5 LoFi, 6 HiFi) to succeed. That is all of
  LoFi's 19 value reads, and HiFi's except those its connected tools cover (`designs/hifi/params.yaml`
  `connected_tools`: a torque wrench, and in rev 2 a Picus 2 pipette).
- Defined quantity (model.yaml src): (a) the display is inside the field, **and** (b) the display faces within
  +/-45 deg of the camera axis. Because the k-of-n read follows the draw, the replacement measurement should count an
  event only when (a) and (b) hold in at least k_confirm of the read's n frames, not in one frame.

**Part (a) from Zheng et al. 2025** (`data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025`, read in full
via the PMC OAI API). Near-viewing statistics (vergence > 6 deg, mean 45 cm):

| | Mean (deg) | Within-subject SD | Between-subject SD |
|---|---|---|---|
| Vertical | -8.54 | 8.92 | 7.02 |
| Horizontal | 0.29 | 6.65 | 3.14 |

Gaussian computation with the 27 subjects' own near means and SDs (scratch script; Gaussian eye-in-orbit model as
in model.yaml `in_view`). Share of near fixations inside the field:

| Field | Per-subject mean (median, min) | Pooled within-subject | Pooled + between-subject |
|---|---|---|---|
| LoFi 66 x 41 deg, pitched 10 deg down (+10.5 to -30.5 deg), rev 1.1 and rev 1.2 | 0.922 (0.962, 0.644) | 0.977 | 0.927 |
| HiFi rev 1.1, Arducam IMX519 66 x 49.5 deg, 0 deg pitch (none declared) | 0.922 (0.961, 0.400) | 0.965 | 0.922 |
| HiFi rev 1.1, 66 x 49.5 deg, 10 deg pitch | 0.962 (0.987, 0.796) | 0.994 | 0.969 |
| HiFi rev 2, OAK-FFC IMX378 69 x 55 deg, 0 deg pitch (none declared) | 0.949 (0.979, 0.517) | 0.983 | 0.952 |
| HiFi rev 2, 69 x 55 deg, 10 deg pitch | 0.977 (0.995, 0.870) | 0.998 | 0.984 |
| 70 x 43 deg, 0 pitch (the in_view note's HiFi field) | 0.873 (0.915, 0.272) | 0.926 | 0.869 |

- HiFi rev 2's field is 69 x 55 deg (`data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af.camera_hfov_deg` and the VFOV
  quoted in its src, from https://docs.luxonis.com/hardware/products/oak-ffc-imx378.md).
- **Parallax.** LoFi rev 1.1 mounted the camera at the protector's temple: 70 mm at 300 mm (13.1 deg) costs at most
  0.006. LoFi rev 1.2 (HEAD) moves it to a forehead strap carrier with the same field and pitch, so the angles above
  hold, but the parallax is now vertical and its offset is not published.
- **Tail.** About 3.2 % (within-subject) or 7.4 % (with between-subject spread) of the Gaussian lies below Tobii's
  -25 deg downgaze truncation, so the measured tail may be thin.

**CONFLICT** (`#stat-gaze-head-direction-hoigaze-2025`).
- HOIGaze Table 1 ("Head Direction" baseline) gives a mean gaze-to-head-forward angle of 23.20 deg on HOT3D, 22.25 on
  ADT and 25.23 on ADT meal.
- Zheng implies a mean radial eye-in-orbit angle of 12.4-14.0 deg (Monte Carlo).
- HOIGaze's head-forward axis is the device's, and the paper gives no vertical component.
- If the extra offset were downward, at a -20 deg mean part (a) falls to 0.88 (LoFi) and 0.70 (HiFi rev 1.1, 49.5 deg,
  0 pitch).

**Part (b).** No source was found for display facing or thumb occlusion. A camera near the eyes sees what the wearer
sees only while the wearer looks at the display: setting or checking the value, not the plunger press the HEAD
replacement plan labels. How often the wearer looks at the display within a step is not published either. Not
published (searched by the scout): the share of fixations on hand-held objects or displays inside a head camera's
field. I also searched for egocentric pipette-display readability and found nothing; BioVL-QR reports Micro QR
detection only.

**Verdict: stays ASSUMED.** A derived value would need part (b) and the look rate, and dropping (b) would redefine the
quantity. It would also move v from 0.6 to about 0.92-0.95, the direction that raises LoFi R-AI-5/7/8 (cycle-2
live-tree: at 0.9, LoFi R-AI-8 0.725 -> 0.773). v stays 0.6; the note records part (a) per camera and the conflict.
The patched src also changes the replacement measurement: frames while the value is set or read, as well as the
plunger-press frame, counted over the read's k-of-n frames.

### 3. assoc_err: stays ASSUMED (v 0.03, note extended)

**Code path.**
- `perception.py:290-294`, once per object event that passed the `in_view` draw and the k-of-n read.
- If the design declares `ai.channels.text.association_err`, that value is used; otherwise this constant (neither
  design declares one).
- With that probability the confirmed label becomes the sentinel "NEIGHBOUR ITEM": a false alarm, moving R-AI-6 only.

**Sources checked.**

| Source | What it gives | Why it does not map |
|---|---|---|
| 100DOH, Table 4 (verified) | AP, "Full" row: Hand 89.6, Obj 63.9, H+O 46.9, All 38.5 | H+O mixes detection misses with association |
| VISOR, Sec. 5.2 and Table 4 (verified) | "association is evaluated implicitly"; test mask AP: hand 95.4, hand-contact 78.7, in-contact object 33.7 | No association rate is published |
| Ego-HOIBench (title checked; content per the scout) | Triplet detection scores only | No association rate |
| Wang et al. 2026, HOI failure modes (title checked; content per the scout) | Pairing errors as a share of false positives | Third person, not a per-read rate |
| BioVL-QR | QR detection only | No association rate |
| van der Veen 2018 BCMA (PubMed abstract) | Rates of human scanning workarounds | Not machine attribution |

AP is integrated over score thresholds and is not conditional on a confirmed read, so any AP-to-probability mapping
would be dishonest.

The human wrong-item rates on file must not be used either:
- `data/error-base-rates.yaml#domrate-reece-2016-iv-compounding-errors.wrong_item_per_dose_frac` (0.0184);
- THERP 0.003 / 0.01.

Both measure the injector's `wrong_object` errors, a different quantity.

**Verdict: stays ASSUMED.** The pilot measurement (`research/pilot-protocol.md` 7.3, B-50) is the replacement; it
needs one value per tier. P4b 2 removes the sentinel in live mode, so this constant's use changes when live mode
lands.

### 4. cue_lead_frac: stays ASSUMED (v 0.25, src and note extended)

**Code path.**
- `run.py:163-165` uses `lead = s.start + CUE_LEAD_FRAC * max(s.end - s.start, 0.5)`. A step counts as cued if an
  info CUE for it fires by `lead`, and `cue_prevention` then applies to the PREVENTABLE types. In the trace the error
  "happens" at `s.start`.
- The engine fires a step's CUE when that step's start is confirmed (`assistant/engine.py` `_start` and `_cue`,
  lines 86-144), in one of two ways:
  - a voice `step_start` at `s.start + 0.8 s`. For a performed step that is at most 0.08 of any preventable-error step
    (10-600 s), so it is timely for any v >= 0.08;
  - a check read: object and camera value reads at 0.2-0.7 of the step (`perception.py` `_t_in` default),
    connected-tool reads at 0.5-0.95 (line 305), counts at 0.8-1.0 (line 357), details at 0.6-1.0 (line 367) and
    well reads at (i + 0.5) / n of the step from its start (lines 330-332). A check read that confirms a later step
    also fires the CUEs of the steps it skips; those are late unless the trace swapped the steps, so that a skipped
    step has not started yet.
- **Omissions are the exception.** `assistant/sim/trace.py` lines 64-66 give an injected omission a trace step of
  0.5 s ("the person moves on without doing it"), so lead = s.start + 0.125 s at v = 0.25. Its voice `step_start`
  comes at 0.8 s, and an unperformed step gets no check reads. Its cue is therefore never timely for any v <= 1 (it
  would need v >= 1.6), and the cue overlay cannot prevent an omission in current runs (engineer follow-up).
- So v only decides which check-triggered cues count, which explains why cycle 2 found it barely live.

**Sources read** (`data/sim-live-constants.yaml` records):

| Source | Finding | As a fraction of the unit |
|---|---|---|
| Land, Mennie and Rusted 1999 (verified; third-party copy, 18 pages, Crossref metadata matches) | The first object fixation led manipulation by 0.56 s; object-related acts lasted 3.3 s | Manipulation onset at 0.17. With the 0.61 s body lead: target fixation at 0.16, manipulation at 0.30 |
| Keshava et al. 2024 (verified, PMC OAI) | Preparation 2.10 / 4.05 s and execution 1.76 / 2.15 s (easy / hard). First target fixation at 0.42 / 0.46 of preparation | Selection at 0.23 / 0.30 of the pick-and-place step (about 0.9 / 1.9 s in). Grasp onset at 0.54 / 0.65 |
| Loft, Smith and Bhaskara 2011, Table 1 (verified, PMC OAI) | PM error, no aid / static / flash: Exp 1 0.14 / 0.12 / 0.02; Exp 2 0.12 / 0.14 / 0.02 | Direction only: a cue at the moment of action works, a standing one does not |
| Lange 2023, PDF p.36 (verified) | The AR view showed "the selected substance for the next transfer phase" and "the volume for upcoming transfers" | The cue_prevention source used a lead of about 0 |
| FineBio, pp.3-5 (verified) | Steps average 14.3 s; atomic operations 0.91 s | Simulator steps hold many action units |
| Einstein et al. 2003 and Guynn et al. 1998 (PubMed abstracts) | Rapid forgetting over 5-40 s delays (no rates), vs no effect of reminder delay | CONFLICT in direction; different paradigms |

**Verdict: stays ASSUMED.**
- The single-unit fractions (selection 0.16-0.30, onset 0.17-0.65) bracket 0.25. But the simulator's
  preventable-error steps are 10-600 s and multi-action, so a fraction measured on one 3-6 s unit does not map.
- The selection that matters falls about 0.9-1.9 s into a unit. That points to an absolute window (B-31: commit_grace's
  5 s cap and a lower bound), not a fraction.
- The model.yaml citation is corrected to the primary Loft 2011 table, which was previously cited only through Loft
  2013.

### 5. p_notice note (B-66): text only

- The White et al. 2010 correction (BMJ Qual Saf 2011;20(5):396, PMC3252590, read via the PMC OAI API) says the
  article's "51/60 errors in pump programming ... should read 54/60. The percentage value reported was correct
  (90%)".
- The model.yaml note says "The paper reports 51/60 as '90%' (it is 85%)", which is now known to be wrong.
- The correction also withdraws fractions pooled across error types, so the src's "pooled specific checks 115/140 =
  0.82" becomes "specific checks 0.90, 0.80 and 0.80, equal-weight mean 0.83".
- v 0.8 is unchanged and the src form is unchanged (derived with URLs, 0.5). The record is
  `#stat-checklist-detection-white-2010`.

## Proposed model.yaml patch

Each block below replaces the block of the same top-level key in `assistant/sim/model.yaml` (identical at ee48086 and
at c1102e2, the HEAD of 2026-12-05):
- No key is added or removed; the key order is unchanged.
- No inert constant is touched (f_still, defocus_px_factor, misread_base, blur_frac_max and ocr_logistic_width_px are
  not in the patch).
- No ASK-compliance rule is added.
- Only `asr_ok_over_spec` changes value. The other four blocks are text only. The `in_view_display` src also changes
  the replacement measurement (see Rules-changes draft).

**Preconditions for the cycle-4 owner:**
1. **HiFi limit.** Apply the `asr_ok_over_spec` value change only if HiFi `audio.asr_noise_dba` at cycle-4 HEAD is
   still 85 dBA or above. If HiFi has been re-derived at +6 dB (P8 2(b), about 82 dBA), its hangar boundaries sit at
   about +3 dB SNR, where this mapping gives 0.88: keep HEAD's `asr_ok_over_spec` block and route the work to the
   engineer follow-up (per-design ASR success from the SNR at the mic).
2. **LoFi limit.** If LoFi `audio.asr_noise_dba` at cycle-4 HEAD is 65 dBA or above, wl3 is in spec: use v 0.69 and
   drop the wl3 term and the 30 : 9 weighting from the src (the hangar term alone, 0.694).
3. **B-46.** Apply together with B-46's per-tier, sensitivity-weighted sim_model_grade. If applied before it, log
   HiFi's evidence gain as credit from a constant inert in HiFi runs, not as HiFi progress.
4. **Fresh figures.** Run a fresh private before/after at cycle-4 HEAD (100 runs, seed 7, both tiers, with +/-50 %).
   The figures in the Rules-changes draft are references for ee48086 and c1102e2 only.

Applied to private copies of ee48086, c1102e2 and 81aafc4 (`apply_patch` replaces each block and asserts that the
top-level key list and order are unchanged; 22 changed lines, all inside these five blocks), the patch passes
`python3 -m calc.sources` with 0 errors and grades `asr_ok_over_spec` 0.5, `p_notice` 0.5 and the other three 0
(sim_model_grade 0.300). pytest on the patched copies: ee48086 314 passed; c1102e2 784 passed, 1 failed
(`eval/test_sources.py::test_url_and_placeholders`, which fails identically on the unpatched c1102e2: another
item's P11(c) change to `calc/sources.py`).

```yaml
# Proposed replacement blocks for assistant/sim/model.yaml (cycle 3 item sim-live-constants; apply in cycle 4).
# Each block replaces the block of the same top-level key; no key is added or removed.

in_view_display:
  v: 0.6
  src: "ASSUMED: no published rate of a handheld or bench instrument display being inside a head camera's frame and facing it at the read was found (research/wetlab-domain.md: pipette volume-window digits are about 3-4 mm, often angled and partly covered by the thumb, ASSUMED there; the window geometry is not published by vendors). Part (a), inside the field, can be estimated from eye-in-orbit statistics (about 0.92 for the LoFi field and for HiFi rev 1.1, about 0.95 for HiFi rev 2; see note); part (b), facing within +/-45 deg of the camera axis and not covered by the thumb, has no source, and neither has the share of steps in which the wearer looks at the display at all. Replace with: >= 50 dispense or set events per instrument x 3 pipette models and 1 click-type torque wrench x 5 users, recorded with the design's head camera; label the frame at plunger press (or wrench click) and the frames while the value is set or read, for (a) display inside the field and (b) display facing within +/-45 deg of the camera axis; in_view_display = share of events with both (a) and (b) in at least k_confirm of the n frames the design's text read uses (ai.policy.k_confirm, 2; ai.channels.text.frames, 5 LoFi and 6 HiFi), Wilson 95% CI, per tier"
  note: "Per display event, for value reads that go through the camera (all of LoFi's; HiFi's except those its connected tools cover, designs/hifi/params.yaml connected_tools); given the draw, the read still needs k_confirm of n frames (assistant/sim/perception.py line 312). Live (cycle-2 live-tree): at 0.3 / 0.9 LoFi R-AI-4 0.819 -> 0.797 / 0.837, R-AI-5 0.700 -> 0.648 / 0.760, R-AI-6 0.91 -> 0.92 / 0.91, R-AI-7 3.68 -> 4.99 / 2.25, R-AI-8 0.725 -> 0.679 / 0.773; HiFi R-AI-4 0.848 -> 0.842 / 0.862, R-AI-5 0.774 -> 0.737 / 0.813, R-AI-6 0.60 -> 0.56 / 0.62, R-AI-7 3.59 -> 4.60 / 2.43, R-AI-8 0.798 -> 0.770 / 0.830. Sources checked in cycle 3 (item sim-live-constants, 2026-12-05; research/sim-live-constants.md): part (a) from Zheng et al. 2025 (data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025; Tobii Pro Glasses 3, 27 subjects aged 4-68, daily activities, eye-in-orbit angle in the glasses frame): near viewing (vergence > 6 deg, mean 45 cm) vertical mean -8.54 deg (between-subject SD 7.02), mean within-subject SD 8.92, horizontal mean 0.29, within-subject SD 6.65. With a Gaussian per subject, the share inside the field averaged over the 27 subjects is 0.922 for LoFi (66 x 41 deg pitched 10 deg down: +10.5 to -30.5 deg; same field and pitch in rev 1.1 and rev 1.2), 0.922 for HiFi rev 1.1 (Arducam IMX519, 66 x 49.5 deg; no aim pitch is declared, 0 deg taken; 0.962 at 10 deg pitch), 0.949 for HiFi rev 2 (OAK-FFC IMX378, 69 x 55 deg, https://docs.luxonis.com/hardware/products/oak-ffc-imx378.md, 0 deg pitch; 0.977 at 10 deg) and 0.873 for the 70 x 43 deg field of the in_view note; the pooled within-subject Gaussian gives 0.977 (LoFi), 0.965 (HiFi rev 1.1) and 0.983 (HiFi rev 2). Parallax: rev 1.1's temple mount (70 mm at 300 mm, 13.1 deg) costs <= 0.006; LoFi rev 1.2 moves the camera to a forehead strap carrier, whose vertical offset from the eyes is not published. Recompute these figures for the cameras at the time of citing. Limits: Tobii downgaze is truncated near -25 deg (eyelid), so the downward tail is under-sampled; the glasses' frame axis and the camera carrier's datum may differ. CONFLICT: in hand-object datasets the mean angle between gaze and the head-forward direction is 22-25 deg (data/sim-live-constants.yaml#stat-gaze-head-direction-hoigaze-2025), against about 12-14 deg of mean radial eccentricity implied by Zheng; at a -20 deg mean vertical offset part (a) falls to 0.88 (LoFi) and 0.70 (HiFi rev 1.1, 49.5 deg field, 0 pitch). Part (b): no source found for display facing or thumb occlusion. A camera near the eyes sees roughly what the wearer sees, but only while the wearer looks at the display (setting or checking the value), not at plunger press, when gaze is on the tip; whether the wearer looks at all in a step is not published. Not published either (searched): the share of fixations on hand-held objects or instrument displays inside a head camera's field (EGTEA Gaze+ marks 'truncated' gaze samples but publishes no share). So 0.6 stays a judgement: with part (a) at about 0.92-0.95 it implies about 0.63-0.65 for part (b) and the look together."

assoc_err:
  v: 0.03
  src: "ASSUMED: no published per-read rate of assigning a confirmed label to a neighbouring item was found (the closest numbers are detection AP scores, not error probabilities; sources checked in cycle 3 are listed in the note). Replace with: rack of >= 24 labelled 1.5 mL tubes at 9-13 mm pitch, >= 200 pick events by >= 5 operators, ground truth from a 2D code on the picked tube read by an overhead camera; assoc_err = share of confirmed label reads assigned to a neighbouring tube, Wilson 95% CI, per tier (the rate depends on the head camera; research/pilot-protocol.md 7.3)"
  note: "Used when a design's text channel gives no association_err of its own. Live, R-AI-6 only (cycle-2 live-tree): at 0.015 / 0.045 false alarms per hour LoFi 0.91 -> 0.85 / 0.96, HiFi 0.60 -> 0.55 / 0.66. Applied once per object event that passed the in_view draw and the k-of-n read (assistant/sim/perception.py lines 290-294; a design's ai.channels.text.association_err takes precedence, and neither design declares one). Sources checked in cycle 3 (item sim-live-constants, 2026-12-05): 100DOH (https://arxiv.org/pdf/2006.06669#page=6 Table 4, 'Full' row AP: hand 89.6, object 63.9, hand+object 46.9, all 38.5; H+O counts a hand only if it 'has the correct object associated with it', the object being the one 'whose center closest matches the hand's bounding box center plus its offset vector'); EPIC-KITCHENS VISOR (https://arxiv.org/pdf/2209.13064#page=8 Sec. 5.2: 'Hand-object association is evaluated implicitly'; Table 4 test mask AP hand 95.4, hand-contact 78.7, in-contact object 33.7); Ego-HOIBench (https://arxiv.org/abs/2506.14189, triplet detection scores only); Wang et al. 2026 (https://arxiv.org/abs/2604.13448, pairing errors as one type of false positive in third-person HOI detection, no per-read rate); BioVL-QR (https://arxiv.org/pdf/2404.03161, Micro QR detection only); van der Veen et al. 2018 (PubMed 29025037, human workarounds in barcode-assisted medication administration). AP mixes detection misses with association and is not conditional on a confirmed read, so none maps to this constant. Human wrong-item rates (data/error-base-rates.yaml#domrate-reece-2016-iv-compounding-errors.wrong_item_per_dose_frac 0.0184; THERP selection errors 0.003 / 0.01) are the injector's wrong_object errors, a different quantity, and must not be used here. Rule P4b 2 (cycles/c003/rule-review/P4.md) removes the 'NEIGHBOUR ITEM' sentinel in live mode, so this constant's use changes when live mode lands."

asr_ok_over_spec:
  v: 0.75
  src: "derived: command success at a step boundary whose setting noise is above the design's ASR limit = asr_ok_in_spec x acc(SNR at that setting) / mean acc over 6, 9, ..., 24 dB SNR, the range whose average asr_ok_in_spec's benchmark reports (https://raw.githubusercontent.com/Picovoice/speech-to-intent-benchmark/master/src/bench.py line 30, default SNR list range(24, 3, -3); a design's limit is the bottom of that range), averaged over the over-limit step boundaries of a run. acc is the accuracy curve of a small-vocabulary keyword spotter on noise recordings not used in its training, from a CNN multi-condition-trained at 0-20 dB on eight noise types that include factory 1 and F-16 cockpit: https://arxiv.org/pdf/2211.10565v2#page=4 Table 1, 40-channel log-Mel, 'SNR (dB) - Unseen Noises' (factory 2, Buccaneer jet cockpit, cafe, street junction; 10 Speech Commands keywords plus a filler class, 497 test utterances per noise and SNR, mean of 5 trained models; setup Sec. 3.1-3.2 on PDF p.2): 61.38 % at -5 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_m5db), 78.86 % at 0 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_0db), 86.87 % at +5 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_5db), 91.92 % at +10 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_10db), 93.66 % at +15 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_15db), 94.58 % at +20 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_20db). Curve choice: of the two per-SNR command-vocabulary curves read, it is the one whose 6-24 dB mean (92.6 %) is near the in-spec benchmark level that asr_ok_in_spec takes for the design's recogniser; the other (data/sim-live-constants.yaml#stat-kws-accuracy-snr-mork-2024, 20 % of the labels) averages 0.69-0.84 there. Over-limit boundaries: only LoFi runs over its limit (63.8 dBA; HiFi's 88 dBA is above every setting its procedures use); each run has 30 step boundaries in am1-am4 (10 + 5 + 8 + 7 steps) at the 85 dBA hangar and 9 in wl3 at the 65 dBA biosafety cabinet (assistant/procedure.py SETTINGS); LoFi's limit derivation gives the A-weighted SNR at its glasses-frame mic as 40.2 + 10.6 - 0.64 N dB (designs/lofi/params.yaml audio.asr_noise_dba): -3.6 dB in the hangar, +9.2 dB in wl3. Linear in dB, with 21 and 24 dB held at the 20 dB value: acc at 6 / 9 / 12 / 15 / 18 / 21 / 24 dB = 87.88 / 90.91 / 92.62 / 93.66 / 94.21 / 94.58 / 94.58 %, mean 92.63 %; hangar acc(-3.6) = 61.38 + 0.28 x (78.86 - 61.38) = 66.27 %, 0.97 x 66.27 / 92.63 = 0.694; wl3 acc(+9.2) = 86.87 + 0.84 x (91.92 - 86.87) = 91.11 %, 0.97 x 91.11 / 92.63 = 0.954; weighted 30 : 9, (30 x 0.694 + 9 x 0.954) / 39 = 0.754"
  note: "Was 0.5 (ASSUMED); re-sourced in cycle 3 (item sim-live-constants, research/sim-live-constants.md), applied in cycle 4 only while HiFi's audio.asr_noise_dba stays at or above 85 dBA (see caveat 8). Applied per procedure: assistant/sim/perception.py lines 199-200 set asr_ok to asr_ok_in_spec if the setting's noise_dba <= audio.asr_noise_dba, else to this constant; line 267 draws each voice step_start, performed or not, with P = voice compliance x asr_ok. In current runs only LoFi is over its limit, at 39 step boundaries per run: 30 in am1-am4 (hangar 85 dBA, SNR_A -3.6 dB) and 9 in wl3 (biosafety cabinet 65 dBA, SNR_A +9.2 dB). Mapping choices and caveats: (1) Anchor: asr_ok_in_spec's 0.97 is Picovoice Rhino's acceptance averaged over 6-24 dB SNR (about 0.935 at 6 dB and 0.99 at 21-24 dB per its note, a plot read), so the curve's accuracy at the setting is divided by its own mean over the same band. Variants at the hangar: 0.732 with the curve's +6 dB point as anchor (0.787 weighted), 0.705 with Rhino's 0.935 at 6 dB (UNVERIFIED plot read), 0.691 with 21 and 24 dB held at the clean value; seen-noise rows (vehicle interior, factory 1, bus, pedestrian street) 0.741 (0.79 weighted); absolute accuracy at -3.6 dB 0.66 (unseen) and 0.72 (seen). (2) Weighting: the 30 : 9 boundary weighting holds while LoFi's limit is below 65 dBA (P8 rule 2(b) keeps LoFi at +10 dB SNR, 63.8 dBA); if wl3 becomes in-spec, the hangar term alone, 0.69, applies. (3) Recogniser: the curve's CNN was multi-condition trained on eight other noise recordings at 0-20 dB, and the mapping follows the recogniser class asr_ok_in_spec takes; a recogniser without noise-augmented training loses more below +6 dB (Mork et al. 2024 Baseline-clean 0.39 seen / 0.35 unseen, Baseline-MTR 0.56 / 0.51, Data2Vec-denoising 0.63 / 0.58, same mapping, data/sim-live-constants.yaml#stat-kws-accuracy-snr-mork-2024; Mohanty et al. 2021, noise unknown in training, about 0.57 with the +6 dB point anchor, UNVERIFIED pixel read of https://arxiv.org/pdf/2109.07930 Figs. 3-4), so the value is optimistic for such an engine. LoFi rev 1.2 names Vosk small-en-us-0.15 with a two-word grammar, whose noise robustness is not published; HiFi names no engine. (4) Setting noise: the hangar is the simulator's own setting, 85 dBA (assistant/procedure.py SETTINGS, ASSUMED there; requirements/use-cases.md gives hangars 75-95 dBA); over that range the hangar term runs from 0.87 (75 dBA, +2.8 dB) to 0.39 (95 dBA, -10.0 dB), or 0.92 to 0.41 with the +6 dB point anchor. The value holds only for the simulator's settings; re-derive it if SETTINGS changes. (5) SNR convention: the paper does not say how its noisy Speech Commands set measures SNR (its reference [8], IEEE/ACM TASLP 29:2254-2266, 2021, was not read: vbn.aau.dk is not reachable); if over the whole 1 s clip, the speech-active SNR is higher and the mapped value would fall. (6) LoFi's SNR is A-weighted; hangar noise is heavy at low frequencies, so its unweighted SNR is lower and the value optimistic. (7) The test words are read, isolated Speech Commands keywords ('next' is not among them) with no Lombard speech; the Lombard rise is already inside the LoFi SNR derivation. The -3.6 dB rests on the LoFi derivation, whose own-voice gain (arXiv 2403.19217, an 8-mic research frame) is UNVERIFIED as a G2 figure; with +14 dB in every band LoFi's limit is 66.1 dBA and the hangar SNR -2.1 dB (hangar term 0.75); at -5 dB it is 0.64. (8) HiFi: if HiFi's limit is re-derived at +6 dB (cycles/c003/rule-review/P8.md rule 2(b), about 82 dBA), its 30 hangar boundaries go over the limit at about +3 dB SNR at its boom mic, where this mapping gives 0.88 (0.93 with the point anchor), and one constant would understate HiFi; then keep the previous block and compute ASR success per design (engineer followup, unchanged: compute ASR success from the SNR at the mic per design and procedure, with this curve, instead of a binary in/over-limit constant). Other curves at the hangar SNR: Parakeet TDT 0.6B v2, 1 - average WER under MUSAN noise (https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2), 0.87 with the +6 dB point anchor; Whisper word accuracy at -4 dB, absolute (Fig. 5 of https://arxiv.org/abs/2212.04356, read from the figure's vector paths in cycle 1), 0.59 pub and 0.68 white noise. Bracket about 0.35-0.88. Sensitivity (live for LoFi only; HiFi sim output byte-identical; seed 7, 100 runs, private copies with this patch): at 0.375 / 0.75 / 1.0 (-50 % / v / +50 % capped) LoFi R-AI-4 0.808 / 0.837 / 0.849, R-AI-5 0.699 / 0.743 / 0.767, R-AI-7 3.51 / 3.83 / 4.01 per hour, R-AI-8 0.717 / 0.767 / 0.794 on ee48086 (LoFi rev 1.1) and 0.798 / 0.828 / 0.840, 0.690 / 0.733 / 0.758, 3.37 / 3.69 / 3.87, 0.708 / 0.758 / 0.784 on c1102e2 (LoFi rev 1.2), R-AI-6 0.97 throughout; at the old 0.5 ee48086 0.822 / 0.717 / 3.64 / 0.738 and c1102e2 0.813 / 0.707 / 3.50 / 0.729. The rise comes mostly from omission catches through ASKs under the current ASK-compliance rule (omission recall 0.641 -> 0.689 on ee48086 under current_rule; 0.018 -> 0.019 under ask_probability_matching). Replace with: 50 speakers x 20 'next / back / repeat' commands recorded through the design mic under 65 / 75 / 85 / 95 dBA hangar-noise playback, run through the design's recogniser; command accuracy at the noise of each over-limit procedure, weighted by its step boundaries per run, Wilson 95% CI."

cue_lead_frac:
  v: 0.25
  src: "ASSUMED: no source gives the share of a procedure step by which a pre-cue must appear. Single object-action units bracket 0.25 but are not the simulator's steps: target selection at 0.16-0.30 and manipulation or grasp onset at 0.17-0.65 of a 3-6 s unit (Land et al. 1999, Keshava et al. 2024; see note), while the preventable-error steps run 10-600 s and hold many such units. Direction only: aids that flashed when the action was due cut prospective-memory error from 0.14 to 0.02 (Experiment 1) and 0.12 to 0.02 (Experiment 2) while static aids did not (Loft, Smith and Bhaskara 2011, https://pmc.ncbi.nlm.nih.gov/articles/PMC3066451/ Table 1). Replace with: video-annotate the first irreversible action of each step (aspirate, dispense, fastener insertion) as a fraction of step duration, head camera at 30 fps, 10 operators x 3 runs of wl1 and am2; cue_lead_frac = 10th percentile of that fraction (for wl-type steps, FineBio's licensed step and atomic-operation tables would give the same)"
  note: "Mirrors trace.py commit_grace (a quarter of the step, capped at 5 s, also ASSUMED); the run.py window has neither the 5 s cap nor a lower bound (engineer followup). Live, barely (cycle-2 live-tree): at 0.375 R-AI-8 LoFi 0.725 -> 0.726 and HiFi 0.798 -> 0.799; at 0.125 R-AI-4..8 unchanged. Sources checked in cycle 3 (item sim-live-constants, 2026-12-05; research/sim-live-constants.md). Code: run.py lines 163-165 count a step as cued if an info CUE for it fires by s.start + cue_lead_frac x max(dur, 0.5); the engine fires that CUE when the step's start is confirmed (assistant/engine.py _start and _cue), by a voice step_start at s.start + voice_latency_s (0.8 s, at most 0.08 of any performed preventable-error step, so timely for any value >= 0.08) or by a check read: object and camera value reads at 0.2-0.7 of the step (perception.py _t_in default), connected-tool reads at 0.5-0.95, counts at 0.8-1.0, details at 0.6-1.0 and well reads at (i + 0.5) / n of the step from its start; a read that confirms a later step also fires the CUEs of the steps it skips, late unless the trace swapped the steps. Exception: an injected omission's trace step lasts 0.5 s (assistant/sim/trace.py lines 64-66), so lead = s.start + 0.125 s at v = 0.25, and its voice cue at 0.8 s is never timely for any v <= 1 (an unperformed step gets no check reads): the cue overlay cannot prevent an omission in current runs (engineer followup). So the constant only decides which check-triggered cues count, which is why it is barely live. A cue triggered by reading the object already in hand comes after the selection it should prevent. Unit timing: in tea making the first object-related fixation led manipulation by 0.56 s in 3.3 s acts (0.17 of the act; data/sim-live-constants.yaml#stat-eye-hand-timing-land-1999); in sequential VR shelf sorting the first fixation on the target came at 0.42 / 0.46 of a 2.10 / 4.05 s preparation epoch followed by a 1.76 / 2.15 s execution epoch (easy / hard), i.e. selection at 0.23 / 0.30 of the pick-and-place step, about 0.9 / 1.9 s after it starts, and grasp onset at 0.54 / 0.65 (data/sim-live-constants.yaml#stat-eye-hand-timing-keshava-2024). FineBio pipetting steps average 14.3 s of 0.91 s atomic operations (https://arxiv.org/pdf/2402.00293 pp.3-5), so for the simulator's 10-600 s steps the selection that matters falls a few seconds in, a fraction that depends on the step's length. The cue_prevention source showed its cue before the step (Lange 2023, PDF p.36: 'the selected substance for the next transfer phase', 'the volume for upcoming transfers'), a lead of about 0. Delay: Einstein et al. 2003 (PubMed 14570509) report rapid forgetting of intentions over 5-40 s delays under demanding conditions (no rates in the abstract); Guynn et al. 1998 (PubMed 9584436) found no effect of the reminder-to-target delay (CONFLICT in direction, a different paradigm). These favour an absolute window of a few seconds from the step start over a fraction (B-31, engineer)."

p_notice:
  v: 0.8
  src: "derived: detection rate of seeded errors by an independent second checker whose checklist item says what to look for and where, mapped to an operator re-checking their own step after an ASK that names the step and the item. A self-check is the case most exposed to the confirmation bias the independent check is designed to avoid ('the person checking the medication is likely to see what they expect to see'), so 0.8 is the upper end of the mapping. White et al. 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ (doi 10.1136/qshc.2009.032862, simulated chemotherapy double checks by 10 nurses): 'When the checklist included specific instructions detailing what to look for and where to look ... detection rates were much higher (80-90%)'; pump-programming errors 54/60 (printed as 51/60 and corrected to 54/60, '90%' unchanged, in https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/) and 48/60, patient-identification errors 16/20 with a specific item vs 3/20 without (specific checks 0.90, 0.80 and 0.80, equal-weight mean 0.83; the correction withdraws fractions pooled across error types). A larger RCT of standard five-rights checks not directed at the specific embedded error gives 0.722 overall, 0.663 for single checks and 0.777 for independent double checks (Westbrook et al. 2026, https://doi.org/10.1136/bmjqs-2025-019743, 82 nurses, 640 detection opportunities). No self-check detection rate was found"
  note: "The article printed 51/60 for the old checklist's pump-programming detections; its correction (BMJ Qual Saf 2011;20(5):396, https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/; data/sim-live-constants.yaml#stat-checklist-detection-white-2010) says it should read 54/60 and that the reported 90% was correct, so an earlier version of this note was wrong to call it 85% (B-66, cycle 3). White's order-label mismatch errors, whose checklist item was not made specific, were found 9/20 and 12/20. p_notice is live: it drives R-AI-4, -5 and -8 (cycle-2 live-tree; earlier figures here came from older sim code and designs): at 0.4 / 0.66 / 0.70 / 1.0, LoFi R-AI-4 0.819 -> 0.705 / 0.780 / 0.791 / 0.870, R-AI-5 0.700 -> 0.643 / 0.682 / 0.688 / 0.729, R-AI-8 0.725 -> 0.671 / 0.708 / 0.714 / 0.752; HiFi R-AI-4 0.848 -> 0.732 / 0.809 / 0.819 / 0.908, R-AI-5 0.774 -> 0.693 / 0.748 / 0.754 / 0.816, R-AI-8 0.798 -> 0.724 / 0.773 / 0.780 / 0.837. R-AI-6 and R-AI-7 do not move. HiFi is below its R-AI-4, -5 and -8 targets (0.90 / 0.85 / 0.90) already at 0.8; LoFi stays above its targets (0.75 / 0.6 / 0.7) at 0.66. Replace with: bench self-check test, n >= 20 operators x 10 seeded errors each in wl1 and am2, the operator performs the step, then receives an ASK naming the step and item; p_notice = share of seeded errors found, Wilson 95% CI."
```

## Rules-changes draft (for the cycle-4 log, Rule 3)

**Changed constant: `asr_ok_over_spec`.**

| | v | src |
|---|---|---|
| Old | 0.5 | "ASSUMED: no source gives command accuracy above a design's ASR limit ..." (grade 0) |
| New | 0.75 | "derived: ... asr_ok_in_spec x acc(SNR at that setting) / mean acc over 6, 9, ..., 24 dB SNR ... averaged over the over-limit step boundaries ... (30 x 0.694 + 9 x 0.954) / 39 = 0.754" (grade 0.5), citing https://arxiv.org/pdf/2211.10565v2#page=4 Table 1, the Picovoice bench.py SNR list and `data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_{m5db,0db,5db,10db,15db,20db}` |

**Text-only changes** (sim output unchanged by them): `in_view_display` (src and note; still ASSUMED; the replacement
measurement changes from the plunger-press frame to the value set and read frames, counted over the read's k-of-n
frames), `assoc_err` and `cue_lead_frac` (src and note text, still ASSUMED), and `p_notice` (src and note text, B-66).

**Private before/after.** `git archive` of each base, with only `data/sim-live-constants.yaml` overlaid and the patch
applied in the copy. Private `ARGLASSES_OUT`, `python3 -m assistant.sim.run --runs 100 --seed 7` then
`python3 -m eval.score --quiet`.

HEAD c1102e2 (LoFi rev 1.2, HiFi rev 2, cycle-3 calc). A re-run on the later HEAD 81aafc4 (after grading-hygiene
landed) gives the same figures in every row, including the sim JSON md5s:

| | Before (HEAD) | After (patch) |
|---|---|---|
| sim_model_grade | 0.267 (4.0 / 15) | 0.300 (4.5 / 15) |
| LoFi score / claimed | 63.0 / 88.9 | 63.4 / 88.9 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.813 / 0.707 / 0.97 / 3.50 / 0.729 | 0.828 / 0.733 / 0.97 / 3.69 / 0.758 |
| LoFi R-AI evidence | 0.35 | 0.37 |
| LoFi ask_probability_matching recall | 0.604 | 0.605 |
| LoFi asks/h | 3.50 | 3.69 |
| HiFi score / claimed | 60.8 / 91.6 | 61.1 / 91.6 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 | identical (sim_hifi.json byte-identical) |
| HiFi R-AI evidence | 0.37 | 0.39 |
| HiFi ask_probability_matching recall | 0.626 | 0.626 |
| HiFi asks/h | 3.67 | 3.67 |

Reference, ee48086 (LoFi rev 1.1, HiFi rev 1.1; the worker's and reviewers' base):

| | Before | After (v 0.75) | Hangar-only variant (v 0.69) |
|---|---|---|---|
| sim_model_grade | 0.267 | 0.300 | 0.300 |
| LoFi score / claimed | 65.5 / 92.1 | 65.8 / 92.1 | 65.8 / 92.1 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.822 / 0.717 / 0.97 / 3.64 / 0.738 | 0.837 / 0.743 / 0.97 / 3.83 / 0.767 | 0.835 / 0.740 / 0.97 / 3.77 / 0.764 |
| LoFi ask_probability_matching recall | 0.604 | 0.605 | 0.605 |
| LoFi asks/h | 3.64 | 3.83 | 3.77 |
| HiFi score / claimed | 59.4 / 89.2 | 59.7 / 89.2 | 59.7 / 89.2 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8, apm recall, asks/h | 0.845 / 0.773 / 0.61 / 3.61 / 0.796, 0.622, 3.61 | identical (byte-identical) | identical |

**+/-50 % sensitivity of the changed constant** (same copies, seed 7, 100 runs). Live for LoFi only; HiFi sim output
byte-identical at every value on both bases (md5 4d901186 on ee48086, ee2d51c8 on c1102e2).

| asr_ok_over_spec | Base | LoFi R-AI-4 | R-AI-5 | R-AI-6 | R-AI-7 | R-AI-8 | apm recall |
|---|---|---|---|---|---|---|---|
| 0.375 (-50 %) | c1102e2 | 0.798 | 0.690 | 0.97 | 3.37 | 0.708 | 0.604 |
| 0.5 (old v) | c1102e2 | 0.813 | 0.707 | 0.97 | 3.50 | 0.729 | 0.604 |
| 0.69 (hangar only) | c1102e2 | 0.825 | 0.730 | 0.97 | 3.63 | 0.754 | 0.605 |
| **0.75 (new)** | c1102e2 | **0.828** | **0.733** | **0.97** | **3.69** | **0.758** | 0.605 |
| 1.0 (+50 %, capped) | c1102e2 | 0.840 | 0.758 | 0.97 | 3.87 | 0.784 | 0.606 |
| 0.375 (-50 %) | ee48086 | 0.808 | 0.699 | 0.97 | 3.51 | 0.717 | 0.604 |
| 0.75 (new) | ee48086 | 0.837 | 0.743 | 0.97 | 3.83 | 0.767 | 0.605 |
| 1.0 (+50 %, capped) | ee48086 | 0.849 | 0.767 | 0.97 | 4.01 | 0.794 | 0.606 |

HiFi R-AI-4 / 5 / 8 at every value: 0.868 / 0.831 / 0.851 (c1102e2) and 0.845 / 0.773 / 0.796 (ee48086). Scores do
not move with the value: LoFi R-AI-4/5/8 are at full credit at every value, so only the evidence grade moves the
score.

**Notes for the red team and the integrator:**
- **Where the score gain comes from.** All of it comes from the model-grade evidence, 0.267 -> 0.300. The value move
  raises LoFi R-AI-4/5/8, but they are already at full credit, so claimed does not change.
- **The HiFi gain sits in the B-46 loophole class.** HiFi's gain is evidence credit for a constant that is inert in
  HiFi runs (byte-identical output). B-46's per-tier, sensitivity-weighted model grade would remove it (patch
  precondition 3). This constant is live for LoFi, so LoFi's gain would survive B-46.
- **The LoFi rise depends on the ASK-compliance rule.** It comes from omission catches through ASKs under the current
  rule: LoFi omission recall 0.641 -> 0.689 (ee48086) and 0.585 -> 0.633 (c1102e2) under `current_rule`, but 0.018 ->
  0.019 and 0.016 -> 0.018 under `ask_probability_matching`, where overall recall moves 0.604 -> 0.605. So the
  simulated gain depends on the rule P4c / B-28 is reviewing.
- **The item's expected effect** ("+0.4 LoFi / +0.3 HiFi per constant; two constants 66.2 / 60.1") is not reached:
  one constant was re-sourced, and the probe's 2-constant figure does not apply.

## Implications

- **LoFi.** Voice step confirmation over its limit is now modelled at 0.75 (hangar 0.69, wl3 0.95), not 0.5. LoFi's
  simulated catch rates rise (R-AI-5 0.707 -> 0.733 at HEAD), but this is not a design improvement. The limit itself
  is still weak: 63.8 dBA against an 85 dBA hangar. A measurement on the G2 mic with hangar-noise playback (M19) with
  the named Vosk model remains the real fix, and P8's glove switch would make the question moot.
- **HiFi.** No simulated change: its voice limit is above every setting it runs. If P8 2(b) lowers it to about 82 dBA,
  this constant becomes live for HiFi at a different SNR, and the binary constant no longer fits (precondition 1).
  Its camera has no aim pitch param, and its part (a) in-field share runs from 0.87 to 0.98 depending on field and
  pitch (above), which matters once in_view_display is measured per tier.

## Open questions

1. **Curve choice (integrator).** Is choosing the López-Espejo curve because it is the only curve read whose 6-24 dB
   accuracy is consistent with `asr_ok_in_spec` a mapping, or a pick inside the 0.35-0.88 bracket? If a pick, the
   src stays ASSUMED and the grade gain is 0.
2. **ASSUMED setting (integrator).** The mapping conditions on the simulator's SETTINGS (85 / 65 dBA), which
   `assistant/procedure.py` comments as ASSUMED. Calc's rule zeroes a derived src that mentions an ASSUMED input. This
   note treats SETTINGS as the definition of the simulator's quantity, as the measurement plan does ("at the noise of
   the over-limit procedures"); the integrator rules.
3. **in_view_display part (b).** Measure display facing, thumb occlusion and the share of steps in which the wearer
   looks at the display (pilot 7.3, B-50). Label frames during value setting and reading as well as at plunger press.
   Until then a sourced in-field share cannot honestly replace 0.6.
4. **HOIGaze conflict.** Find how HOT3D and ADT define "head forward": Aria CPF or the device frame. Also find whether
   the 22-25 deg gaze offset is mainly downward. Projectaria docs or the HOT3D paper could answer this. If it is, part
   (a) drops to 0.70-0.88.
5. **SNR convention of the noisy GSCD.** Whole clip or speech-active? This needs vbn.aau.dk or par.nsf.gov allowed to
   read López-Espejo, Tan and Jensen, TASLP 2021, doi 10.1109/TASLP.2021.3092567. The answer moves asr_ok_over_spec
   by a few hundredths.
6. **ASR limits at cycle-4 HEAD.** The patch's preconditions 1 and 2 check HiFi's and LoFi's `audio.asr_noise_dba`.
   P8 2(b) keeps LoFi at +10 dB (63.8 dBA, wl3 over) and asks HiFi to re-derive at +6 dB (about 82 dBA), which would
   withhold the value change.
7. **cue_lead_frac.** B-31 should replace the fraction with an absolute window (selection 0.9-1.9 s into a unit,
   Keshava 2024; commit_grace's 5 s cap). Until it does, FineBio's licensed step and atomic-operation tables would give
   the model.yaml replacement quantity directly. That needs a human to sign the licence form at
   github.com/aistairc/FineBio. The omission exception (Finding 4) is an engineer question.
8. **assoc_err.** A head-worn analogue of a mis-scan rate may exist in smart-glasses order-picking studies (Logistics
   2022, doi 10.3390/logistics6040084, on www.mdpi.com, which is not reachable). The pilot measurement is per tier.
9. **in_view (not in this item).** Its 0.85 is "a judgement discount below these estimates (0.90-0.98)" under a
   `derived:` src. The model.yaml header says a value picked by judgement counts as ASSUMED, so the red team may want
   to review its 0.5 grade (B-46 / B-28).

## Sources

1. López-Espejo, Shekar, Tan, Jensen, Hansen, Filterbank learning for noise-robust small-footprint keyword spotting, https://arxiv.org/pdf/2211.10565v2 (Table 1 p.4; Sec. 3 p.2), also v1 https://arxiv.org/pdf/2211.10565v1. Seen 2026-12-05.
2. Mørk et al. 2024, https://arxiv.org/pdf/2403.18560 (Tables 4-5, p.4; Sec. 3.1, p.2). Seen 2026-12-05.
3. Mohanty et al. 2021, Behavior of keyword spotting networks under noisy conditions, https://arxiv.org/pdf/2109.07930 (Sec. 4). Seen 2026-12-05.
4. Picovoice speech-to-intent benchmark, https://raw.githubusercontent.com/Picovoice/speech-to-intent-benchmark/master/src/bench.py (line 30). Seen 2026-12-05.
5. NVIDIA Parakeet TDT 0.6B v2 model card, https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 (via model.yaml, cycle 1).
6. Radford et al., Whisper, https://arxiv.org/abs/2212.04356 Fig. 5 (via model.yaml, cycle 1).
7. Zheng, Gentry, Economides, Horton 2025, IOVS 66(3):20, https://doi.org/10.1167/iovs.66.3.20, full text via https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:11905580&metadataPrefix=pmc. Seen 2026-12-05.
8. Hu, Haeufle, Schmitt, Bulling 2025, HOIGaze, https://arxiv.org/pdf/2504.19828v1 (Table 1 p.6). Seen 2026-12-05.
9. Keshava et al. 2024, PLoS Comput Biol 20(10):e1012529, https://pmc.ncbi.nlm.nih.gov/articles/PMC11537419/ (PMC OAI). Seen 2026-12-05.
10. Land, Mennie, Rusted 1999, Perception 28:1311-1328, doi 10.1068/p2935; copy read at https://raw.githubusercontent.com/robots-that-learn/robots-that-learn.github.io/main/resources/teamaking-land-mennie-rusted-1999.pdf (18 pages); metadata https://api.crossref.org/works/10.1068/p2935. Seen 2026-12-05.
11. Loft, Smith, Bhaskara 2011, J Exp Psychol Appl 17(1):60-70, https://pmc.ncbi.nlm.nih.gov/articles/PMC3066451/ (Table 1, PMC OAI). Seen 2026-12-05.
12. Lange 2023, MSc thesis, https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (PDF p.36). Seen 2026-12-05.
13. FineBio, https://arxiv.org/pdf/2402.00293 (pp.3-5). Seen 2026-12-05.
14. Einstein et al. 2003, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=14570509. Seen 2026-12-05.
15. Guynn, McDaniel, Einstein 1998, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=9584436. Seen 2026-12-05.
16. Mennie, Hayhoe, Sullivan 2007, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=17171337 (look-ahead fixations before 20% of reaches, about 3 s ahead; context). Seen 2026-12-05.
17. Shan et al. 2020, 100DOH, https://arxiv.org/pdf/2006.06669 (Table 4 p.6, Sec. 5 p.7). Seen 2026-12-05.
18. Darkhalil et al. 2022, EPIC-KITCHENS VISOR, https://arxiv.org/pdf/2209.13064 (Sec. 5.2 p.8, Table 4 p.9). Seen 2026-12-05.
19. Ego-HOIBench, https://arxiv.org/abs/2506.14189 (title checked; content per scout). Seen 2026-12-05.
20. Wang et al. 2026, A Study of Failure Modes in Two-Stage Human-Object Interaction Detection, https://arxiv.org/abs/2604.13448 (title checked; content per scout). Seen 2026-12-05.
21. BioVL-QR, https://arxiv.org/pdf/2404.03161. Seen 2026-12-05.
22. van der Veen et al. 2018, JAMIA, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=29025037. Seen 2026-12-05.
23. White et al. 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ and its correction https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/ (both via the PMC OAI API). Seen 2026-12-05.
24. Luxonis OAK-FFC IMX378 product page, https://docs.luxonis.com/hardware/products/oak-ffc-imx378.md (as quoted in data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af; not re-read by this item).
