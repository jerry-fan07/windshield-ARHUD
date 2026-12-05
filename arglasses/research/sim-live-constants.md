# Live ASSUMED simulator constants: sources, mappings and a model.yaml patch for cycle 4

- **Topic:** the four live ASSUMED constants of `assistant/sim/model.yaml` (`in_view_display`, `assoc_err`,
  `asr_ok_over_spec`, `cue_lead_frac`), plus the `p_notice` note fix from B-66
- **Date researched:** 2026-12-05
- **Role:** researcher (worker), cycle 3, side-lane item `sim-live-constants` (B-28 part 1, B-66)
- **Files:** this note and `data/sim-live-constants.yaml`. `assistant/sim/model.yaml` is frozen this cycle, so every
  change below is a proposed patch for cycle 4's model.yaml owner (the P4b switch item).

## Summary

One of the four constants has an honest mapping. **asr_ok_over_spec goes from 0.5 (ASSUMED) to 0.73 (derived).** It
takes the in-spec success (0.97, which the simulator defines at +6 dB SNR at the mic) and scales it by a keyword
spotter's relative accuracy loss on unseen noise between +6 dB and LoFi's hangar SNR of -3.6 dB (López-Espejo et al.
2023, Table 1). The other three stay ASSUMED, with notes that list the sources checked:

- **in_view_display:** only the in-field half has a source (about 0.92 from Zheng et al. 2025), and that source
  conflicts with hand-object datasets. Display facing and thumb occlusion have none.
- **assoc_err:** no paper publishes a per-read neighbour-attribution rate. AP scores do not map to it.
- **cue_lead_frac:** the eye-hand timing data describe 3-6 s action units, not 10-600 s multi-action steps. They
  favour an absolute cue window (B-31) over a fraction.

Private run (HEAD copy, 100 runs, seed 7):
- sim_model_grade 0.267 -> 0.300;
- LoFi 65.5 -> 65.8 (claimed 92.1 both); HiFi 59.4 -> 59.7 (claimed 89.2 both). HiFi gains only evidence: its
  simulator output is byte-identical.

**The item's acceptance (1), at least 2 of 4 constants re-sourced, is not met.**

## Findings

### 1. asr_ok_over_spec: derived, 0.5 -> 0.73

**Code path.**
- `assistant/sim/perception.py` lines 199-200 set `self.asr_ok = ASR_OK_IN_SPEC` when the procedure's setting
  `noise_dba` is at or below the design's `audio.asr_noise_dba`; otherwise they set `ASR_OK_OVER_SPEC`.
- Line 267 emits a voice `step_start` at each step boundary with P = `voice.compliance` (default 0.85) x `asr_ok`.
- Settings (`assistant/procedure.py` SETTINGS, ASSUMED): lab_bench 60, bsc 65, hangar 85 dBA.
- LoFi's limit is 63.8 dBA (`designs/lofi/params.yaml` `audio.asr_noise_dba`). Each run therefore puts LoFi over the
  limit at 39 step boundaries: 30 in am1-am4 (hangar) and 9 in wl3 (bsc).
- HiFi's limit, 88 dBA, is above every setting its procedures use, so HiFi never reaches this constant. Its simulator
  output is byte-identical at every value tried.

**Setting SNR.** The LoFi limit derivation (same params src) gives the A-weighted SNR at its glasses-frame mic as
SNR_A = 40.2 + 10.6 - 0.64 N:
- hangar (85 dBA): -3.6 dB;
- wl3 (65 dBA): +9.2 dB.

The limit itself sits at +10 dB (63.8 dBA). The simulator's `asr_ok_in_spec` defines a design's limit at +6 dB SNR at
the mic. By the same formula, +6 dB is 70.0 dBA.

**Sources read (2026-12-05).**

| Source | What | Values used | Where |
|---|---|---|---|
| López-Espejo et al. 2023, arXiv 2211.10565 (v1 and v2 identical for these rows) | CNN keyword spotting, 40-channel log-Mel. 10 Speech Commands keywords + filler. Noisy GSCD: NOISEX-92 / CHiME-3 noise. 497 test utterances per noise x SNR. Mean of 5 trained models | Unseen noise (factory 2, Buccaneer jet cockpit, café, street junction) at -10 / -5 / 0 / 5 / 10 dB: 37.17 / 61.38 / 78.86 / 86.87 / 91.92 %; clean 96.13. Seen noise: 51.26 / 67.61 / 82.27 / 90.48 / 93.43 %; clean 96.09 | https://arxiv.org/pdf/2211.10565v2 Table 1 (PDF p.4); setup Sec. 3.1-3.2 (PDF p.2) |
| Mørk et al. 2024, arXiv 2403.18560 | KWT-1, Data2Vec-denoising, low-data | Seen -5 / 0 / 5 / 10 dB: 0.500 / 0.665 / 0.769 / 0.825. Unseen (babble, café): 0.446 / 0.648 / 0.765 / 0.823 | Tables 4-5, PDF p.4 |
| Mohanty et al. 2021, arXiv 2109.07930 (the paper behind LoFi's +10 dB limit) | SCN and TC-ResNet8 trained at random SNR in [-5, +10] dB | Text only: '~10% fall in accuracy as test noise level increases to -5dB' (noise known); 'at -5dB there is almost a 40% difference' (known vs unknown). Figures are raster images, so the per-point values are the scout's pixel reads (UNVERIFIED) | Sec. 4.1-4.2, Figs. 3-4 (PDF pp.7-8) |
| Parakeet TDT 0.6B v2 model card | Long-form transcription WER under MUSAN noise | Average WER 6.95 / 8.23 / 11.88 / 20.26 % at +10 / +5 / 0 / -5 dB (already in model.yaml since cycle 1) | https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 |
| Whisper Fig. 5 (cycle-1 read) | Word accuracy at -4 dB | 0.59 (pub noise), 0.68 (white noise) | https://arxiv.org/abs/2212.04356 |

**Mapping.**

The simulator's quantity is the success of a step command at a setting whose noise is above the design's limit. With
acc the keyword spotter's curve (linear in dB):

`asr_ok_over_spec = asr_ok_in_spec x acc(SNR_setting) / acc(+6 dB)`

The curve supplies only the relative loss below +6 dB, the point at which the simulator itself defines the in-spec
value. The setting is the hangar, the over-limit noise that this constant's measurement plan names
("85 dBA hangar for LoFi").

- Unseen noise: acc(-3.6) = 61.38 + 0.28 x 17.48 = 66.27 %; acc(+6) = 86.87 + 0.2 x 5.05 = 87.88 %;
  0.97 x 66.27 / 87.88 = **0.732**.
- Seen noise: 71.71 / 91.07, giving 0.764.
- Absolute rather than relative: 0.663 (unseen) and 0.717 (seen).

**Why the unseen-noise log-Mel rows.**
- It is the only per-SNR table read for a command-sized vocabulary.
- Its unseen set holds jet-cockpit and factory noise, which the model was not trained on.
- The designs' recogniser is not chosen and is not trained on hangar noise.

**Bracket from the other curves.** Hangar-only values, each relative to that curve's own +6 dB point:

| Curve | Value |
|---|---|
| Mohanty, noise known in training | 0.88 (UNVERIFIED pixel read) |
| Mohanty, noise unknown | 0.57 (UNVERIFIED pixel read) |
| Mørk, seen / unseen | 0.68 / 0.63 |
| Parakeet, 1 - WER | 0.87 |
| Whisper at -4 dB, absolute | 0.59-0.68 |

0.73 sits inside the 0.57-0.88 bracket. It is a mapping from one named curve, not a pick within the bracket.

**Caveats** (all in the patch note):
1. **wl3.** LoFi rev 1.1 sets its limit at +10 dB, so wl3 (+9.2 dB) is over the LoFi limit but above the +6 dB
   anchor. There the same mapping gives 0.97, so 0.73 is pessimistic for wl3. Weighting the hangar and wl3 by their
   30:9 step boundaries gives 0.79. If P8 rule 2b re-derives the LoFi limit at +6 dB (70.0 dBA), wl3 becomes in-spec
   and only the hangar carries this constant.
2. **SNR convention.** López-Espejo does not say how the noisy GSCD SNR is measured. The definition is in its
   reference [8] (IEEE/ACM TASLP 29:2254-2266, 2021), not read because vbn.aau.dk and par.nsf.gov are unreachable. If
   SNR is measured over the whole 1 s clip, the speech-active SNR is higher and the mapped value falls.
3. **Weighting.** LoFi's SNR is A-weighted. Hangar noise is heavy at low frequencies, so its unweighted SNR is lower
   and the value is optimistic.
4. **Speech.** The test words are read, isolated keywords: 'next' is not among them, and there is no Lombard speech.
   The Lombard rise is already in the LoFi SNR formula.
5. **LoFi SNR inputs.** The -3.6 dB rests on LoFi's own-voice gain, which is UNVERIFIED as a G2 figure. With +14 dB
   in every band the hangar is -2.1 dB, giving 0.79. At -5 dB the value is 0.68; at -7.6 dB (the hangar read with the
   limit at +6 dB) it is 0.54.
6. **Scope.** The value describes LoFi's mic in the hangar. Another design or setting needs its own value. The engineer
   follow-up stands: compute ASR success from the SNR at the mic per design and procedure.

**Verdict:** derived, 0.73. The src names the arXiv table, four data-record specs (URL-sourced, grade 1.0) and two
repo files (0.5). It grades 0.5 under both HEAD rules and the working tree's P11(c) rules. It contains no "ASSUMED".

### 2. in_view_display: stays ASSUMED (v 0.6, note extended)

**Code path.**
- `perception.py:312` makes one draw per value-display event: `rng.random() < in_view` (or the step's own
  `value.in_view`, which P3(3) now forbids).
- The draw gates the k-of-n OCR of every value read that goes through the camera. That is all of LoFi's 19 value
  reads, and HiFi's except those its connected tools cover.
- Defined quantity (model.yaml src): (a) the display is inside the field, **and** (b) the display faces within
  +/-45 deg of the camera axis.

**Part (a) from Zheng et al. 2025** (`data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025`, read in full
via the PMC OAI API). Near-viewing statistics (vergence > 6 deg, mean 45 cm):

| | Mean (deg) | Within-subject SD | Between-subject SD |
|---|---|---|---|
| Vertical | -8.54 | 8.92 | 7.02 |
| Horizontal | 0.29 | 6.65 | 3.14 |

I re-ran the scout's Gaussian computation with the 27 subjects' own near means and SDs (scratch script; Gaussian
eye-in-orbit model as in model.yaml `in_view`). Share of near fixations inside the field:

| Field | Per-subject mean (median, min) | Pooled within-subject | Pooled + between-subject |
|---|---|---|---|
| LoFi 66 x 41 deg, pitched 10 deg down (+10.5 to -30.5 deg) | 0.922 (0.962, 0.644) | 0.977 | 0.927 |
| HiFi 66 x 49.5 deg, 0 deg pitch (none declared) | 0.922 (0.961, 0.400) | 0.965 | 0.922 |
| HiFi 66 x 49.5 deg, 10 deg pitch | 0.962 (0.987, 0.796) | 0.994 | 0.969 |
| 70 x 43 deg, 0 pitch (the in_view note's HiFi field) | 0.873 (0.915, 0.272) | 0.926 | 0.869 |

- **Parallax.** Temple parallax of 70 mm at 300 mm (13.1 deg) costs at most 0.006.
- **Tail.** About 3.2 % (within-subject) or 7.4 % (with between-subject spread) of the Gaussian lies below Tobii's
  -25 deg downgaze truncation, so the measured tail may be thin.

**CONFLICT** (`#stat-gaze-head-direction-hoigaze-2025`).
- HOIGaze Table 1 ("Head Direction" baseline) gives a mean gaze-to-head-forward angle of 23.20 deg on HOT3D, 22.25 on
  ADT and 25.23 on ADT meal.
- Zheng implies a mean radial eye-in-orbit angle of 12.4-14.0 deg (my Monte Carlo).
- HOIGaze's head-forward axis is the device's, and the paper gives no vertical component.
- If the extra offset were downward, at a -20 deg mean part (a) falls to 0.88 (LoFi) and 0.70 (HiFi, 49.5 deg, 0
  pitch).

**Part (b).** No source was found for display facing or thumb occlusion. A camera beside the eye sees what the wearer
sees only while the wearer looks at the display: setting or checking the value, not the plunger press the
replacement plan labels. How often the wearer looks at the display within a step is not published either. Not
published (searched by the scout): the share of fixations on hand-held objects or displays inside a head camera's
field. I also searched for egocentric pipette-display readability and found nothing; BioVL-QR reports Micro QR
detection only.

**Verdict: stays ASSUMED.** A derived value would need part (b) and the look rate, and dropping (b) would redefine the
quantity. It would also move v from 0.6 to about 0.92, the direction that raises LoFi R-AI-5/7/8 (cycle-2 live-tree:
at 0.9, LoFi R-AI-8 0.725 -> 0.773). v stays 0.6; the note now records part (a) and the conflict.

### 3. assoc_err: stays ASSUMED (v 0.03, note extended)

**Code path.**
- `perception.py:290-294`, once per object event that passed the `in_view` draw and the k-of-n read.
- If the design declares `ai.channels.text.association_err`, that value is used; otherwise this constant (neither
  design declares one).
- With that probability the confirmed label becomes the sentinel "NEIGHBOUR ITEM": a false alarm, moving R-AI-6 only.

**Sources checked.**

| Source | What it gives | Why it does not map |
|---|---|---|
| 100DOH, Table 4 (verified) | AP: Hand 89.6, Obj 63.9, H+O 46.9, All 38.5 | H+O mixes detection misses with association |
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
- The engine fires the CUE when the step's start is confirmed, in one of two ways:
  - a voice `step_start` at `s.start + 0.8 s`. That is at most 0.08 of any preventable-error step (10-600 s), so it is
    timely for any v >= 0.08;
  - a check read at 0.2-0.7 of the step (`perception.py` `_t_in`).
- So v only decides which check-triggered cues count, which explains why cycle 2 found it barely live.

**Sources read** (`data/sim-live-constants.yaml` records):

| Source | Finding | As a fraction of the unit |
|---|---|---|
| Land, Mennie and Rusted 1999 (verified; third-party copy, Crossref metadata matches) | The first object fixation led manipulation by 0.56 s; object-related acts lasted 3.3 s | Manipulation onset at 0.17. With the 0.61 s body lead: target fixation at 0.16, manipulation at 0.30 |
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
- Turning 0.9-1.9 s into a fraction would divide by the procedures' `dur_s`, which CYCLE.md Rule 3(6) marks ASSUMED.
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

Each block below replaces the block of the same top-level key in `assistant/sim/model.yaml` (HEAD ee48086):
- No key is added or removed; the key order is unchanged.
- No inert constant is touched (f_still, defocus_px_factor, misread_base, blur_frac_max and ocr_logistic_width_px are
  not in the patch).
- No ASK-compliance rule is added.
- Only `asr_ok_over_spec` changes value. The other four blocks are text only.

Applied to a private HEAD copy, the patch passes these checks:
- `git diff` shows 22 changed lines in model.yaml, all inside these five blocks;
- `python3 -m calc.sources`: 0 errors;
- `python3 -m pytest -q`: 314 passed.

```yaml
# Proposed replacement blocks for assistant/sim/model.yaml (cycle 3 item sim-live-constants; apply in cycle 4).
# Each block replaces the block of the same top-level key; no key is added or removed.

in_view_display:
  v: 0.6
  src: "ASSUMED: no published rate of a handheld or bench instrument display being inside a head camera's frame and facing it at the read was found (research/wetlab-domain.md: pipette volume-window digits are about 3-4 mm, often angled and partly covered by the thumb, ASSUMED there; the window geometry is not published by vendors). Part (a), inside the field, can be estimated from eye-in-orbit statistics (about 0.92 for both designs, see note); part (b), facing within +/-45 deg of the camera axis and not covered by the thumb, has no source, and neither has the share of steps in which the wearer looks at the display at all. Replace with: >= 50 dispense or set events per instrument x 3 pipette models and 1 click-type torque wrench x 5 users, recorded with the design's head camera; label the frame at plunger press (or wrench click) and the frames while the value is set or read, for (a) display inside the field and (b) display facing within +/-45 deg of the camera axis; in_view_display = share of events with both in at least one labelled frame, Wilson 95% CI, per tier"
  note: "Per display event, for value reads that go through the camera (all of LoFi's; HiFi's except those its connected torque wrench and balance cover). Live (cycle-2 live-tree): at 0.3 / 0.9 LoFi R-AI-4 0.819 -> 0.797 / 0.837, R-AI-5 0.700 -> 0.648 / 0.760, R-AI-6 0.91 -> 0.92 / 0.91, R-AI-7 3.68 -> 4.99 / 2.25, R-AI-8 0.725 -> 0.679 / 0.773; HiFi R-AI-4 0.848 -> 0.842 / 0.862, R-AI-5 0.774 -> 0.737 / 0.813, R-AI-6 0.60 -> 0.56 / 0.62, R-AI-7 3.59 -> 4.60 / 2.43, R-AI-8 0.798 -> 0.770 / 0.830. Sources checked in cycle 3 (item sim-live-constants, 2026-12-05; research/sim-live-constants.md): part (a) from Zheng et al. 2025 (data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025; Tobii Pro Glasses 3, 27 subjects aged 4-68, daily activities, eye-in-orbit angle in the glasses frame): near viewing (vergence > 6 deg, mean 45 cm) vertical mean -8.54 deg (between-subject SD 7.02), mean within-subject SD 8.92, horizontal mean 0.29, within-subject SD 6.65. With a Gaussian per subject, the share inside the field averaged over the 27 subjects is 0.922 for LoFi (66 x 41 deg pitched 10 deg down: +10.5 to -30.5 deg) and 0.922 for HiFi (66 x 49.5 deg; no aim pitch is declared, 0 deg taken), 0.962 for HiFi at 10 deg pitch and 0.873 for the 70 x 43 deg field of the in_view note; the pooled within-subject Gaussian gives 0.977 / 0.965; temple parallax (70 mm at 300 mm, 13.1 deg) costs <= 0.006. Limits: Tobii downgaze is truncated near -25 deg (eyelid), so the downward tail is under-sampled; the glasses' frame axis and the LoFi protector's temple line may differ. CONFLICT: in hand-object datasets the mean angle between gaze and the head-forward direction is 22-25 deg (data/sim-live-constants.yaml#stat-gaze-head-direction-hoigaze-2025), against about 12-14 deg of mean radial eccentricity implied by Zheng; at a -20 deg mean vertical offset part (a) falls to 0.88 (LoFi) and 0.70 (HiFi, 49.5 deg field, 0 pitch). Part (b): no source found for display facing or thumb occlusion. A camera beside the eye sees roughly what the wearer sees, but only while the wearer looks at the display (setting or checking the value), not at plunger press, when gaze is on the tip; whether the wearer looks at all in a step is not published. Not published either (searched): the share of fixations on hand-held objects or instrument displays inside a head camera's field (EGTEA Gaze+ marks 'truncated' gaze samples but publishes no share). So 0.6 stays a judgement: with part (a) at about 0.92 it implies about 0.65 for part (b) and the look together."

assoc_err:
  v: 0.03
  src: "ASSUMED: no published per-read rate of assigning a confirmed label to a neighbouring item was found (the closest numbers are detection AP scores, not error probabilities; sources checked in cycle 3 are listed in the note). Replace with: rack of >= 24 labelled 1.5 mL tubes at 9-13 mm pitch, >= 200 pick events by >= 5 operators, ground truth from a 2D code on the picked tube read by an overhead camera; assoc_err = share of confirmed label reads assigned to a neighbouring tube, Wilson 95% CI, per tier (the rate depends on the head camera; research/pilot-protocol.md 7.3)"
  note: "Used when a design's text channel gives no association_err of its own. Live, R-AI-6 only (cycle-2 live-tree): at 0.015 / 0.045 false alarms per hour LoFi 0.91 -> 0.85 / 0.96, HiFi 0.60 -> 0.55 / 0.66. Applied once per object event that passed the in_view draw and the k-of-n read (assistant/sim/perception.py lines 290-294; a design's ai.channels.text.association_err takes precedence, and neither design declares one). Sources checked in cycle 3 (item sim-live-constants, 2026-12-05): 100DOH (https://arxiv.org/pdf/2006.06669#page=6 Table 4, full model AP: hand 89.6, object 63.9, hand+object 46.9, all 38.5; H+O counts a hand only if it 'has the correct object associated with it', the object being the one 'whose center closest matches the hand's bounding box center plus its offset vector'); EPIC-KITCHENS VISOR (https://arxiv.org/pdf/2209.13064#page=8 Sec. 5.2: 'Hand-object association is evaluated implicitly'; Table 4 test mask AP hand 95.4, hand-contact 78.7, in-contact object 33.7); Ego-HOIBench (https://arxiv.org/abs/2506.14189, triplet detection scores only); Wang et al. 2026 (https://arxiv.org/abs/2604.13448, pairing errors as one type of false positive in third-person HOI detection, no per-read rate); BioVL-QR (https://arxiv.org/pdf/2404.03161, Micro QR detection only); van der Veen et al. 2018 (PubMed 29025037, human workarounds in barcode-assisted medication administration). AP mixes detection misses with association and is not conditional on a confirmed read, so none maps to this constant. Human wrong-item rates (data/error-base-rates.yaml#domrate-reece-2016-iv-compounding-errors.wrong_item_per_dose_frac 0.0184; THERP selection errors 0.003 / 0.01) are the injector's wrong_object errors, a different quantity, and must not be used here. Rule P4b 2 (cycles/c003/rule-review/P4.md) removes the 'NEIGHBOUR ITEM' sentinel in live mode, so this constant's use changes when live mode lands."

asr_ok_over_spec:
  v: 0.73
  src: "derived: command success when a setting's noise is above the design's ASR limit = asr_ok_in_spec x acc(SNR at that setting) / acc(+6 dB), where +6 dB SNR at the mic is the point at which asr_ok_in_spec defines a design's limit and acc is the accuracy curve of a small-vocabulary keyword spotter under noise types absent from its training. Curve: https://arxiv.org/pdf/2211.10565v2#page=4 Table 1, 40-channel log-Mel CNN, 'SNR (dB) - Unseen Noises' (factory 2, Buccaneer jet cockpit, cafe, street junction; 10 Speech Commands keywords plus a filler class, 497 test utterances per noise and SNR, mean of 5 trained models; setup on PDF p.2): 61.38 % at -5 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_m5db), 78.86 % at 0 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_0db), 86.87 % at +5 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_5db), 91.92 % at +10 dB (data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_10db). Setting SNR: only LoFi runs over its limit (63.8 dBA; HiFi's 88 dBA is above every setting its procedures use), and LoFi's limit derivation gives the A-weighted SNR at its glasses-frame mic as 40.2 + 10.6 - 0.64 N dB (designs/lofi/params.yaml audio.asr_noise_dba), -3.6 dB at the 85 dBA hangar of am1-am4 (assistant/procedure.py SETTINGS), the over-limit noise this constant's measurement plan names. Linear in dB: acc(-3.6) = 61.38 + 0.28 x (78.86 - 61.38) = 66.27 %; acc(+6) = 86.87 + 0.2 x (91.92 - 86.87) = 87.88 %; 0.97 x 66.27 / 87.88 = 0.732"
  note: "Was 0.5 (ASSUMED); re-sourced in cycle 3 (item sim-live-constants, research/sim-live-constants.md, applied in cycle 4). Applied per procedure: assistant/sim/perception.py lines 199-200 set asr_ok to asr_ok_in_spec if the setting's noise_dba <= audio.asr_noise_dba, else to this constant; line 267 draws each voice step_start with P = voice compliance x asr_ok. In current runs only LoFi is over its limit, at 39 step boundaries per run: 30 in am1-am4 (hangar 85 dBA, SNR_A -3.6 dB) and 9 in wl3 (biosafety cabinet 65 dBA, SNR_A +9.2 dB). Mapping choices and caveats: (1) Anchor: asr_ok_in_spec defines success at and above +6 dB, so the curve supplies only its relative loss below +6 dB; its absolute accuracy at -3.6 dB is 0.66 (unseen noises) and 0.72 (seen noises: vehicle interior, factory 1, bus, pedestrian street), and the same mapping with the seen-noise rows gives 0.76. (2) wl3: LoFi rev 1.1 sets its limit at +10 dB, not +6 dB, so wl3 (+9.2 dB) is over the LoFi limit but above the +6 dB anchor, where the same mapping gives 0.97; 0.73 is pessimistic for wl3, and weighting hangar and wl3 by their 30 : 9 step boundaries gives 0.79. If LoFi's limit is re-derived at +6 dB (P8 rule 2b; 70.0 dBA by the same formula), wl3 becomes in-spec and the hangar alone carries this constant. (3) SNR convention: the paper does not say how its noisy Speech Commands set measures SNR (its reference [8], IEEE/ACM TASLP 29:2254-2266, 2021, was not read: vbn.aau.dk is not reachable); if over the whole 1 s clip, the speech-active SNR is higher and the mapped value would fall. (4) Weighting: LoFi's SNR is A-weighted; hangar noise is heavy at low frequencies, so its unweighted SNR is lower and the value optimistic. (5) The test words are read, isolated Speech Commands keywords ('next' is not among them) with no Lombard speech; the Lombard rise is already inside the LoFi SNR derivation. (6) The -3.6 dB rests on the LoFi derivation, whose own-voice gain (arXiv 2403.19217, an 8-mic research frame) is UNVERIFIED as a G2 figure; with +14 dB in every band LoFi's limit is 66.1 dBA, the hangar SNR -2.1 dB and the mapped value 0.79; at -5 dB it is 0.68. (7) The value describes LoFi's mic in the hangar; a design or setting with another SNR needs its own (engineer followup, unchanged: compute ASR success from the SNR at the mic per design and procedure instead of a binary in/over-limit constant). Other curves at the hangar SNR, relative to their own +6 dB point: Mohanty et al. 2021 (https://arxiv.org/pdf/2109.07930, the paper behind LoFi's limit; Figs. 3-4 are raster plots read from pixels by a cycle-3 scout, UNVERIFIED) 0.88 with the test noise known in training and 0.57 with it unknown; Mork et al. 2024 KWT-1 Data2Vec-denoising (data/sim-live-constants.yaml#stat-kws-accuracy-snr-mork-2024) 0.68 seen, 0.63 unseen; Parakeet TDT 0.6B v2, 1 - average WER under MUSAN noise (https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2), 0.87; Whisper word accuracy at -4 dB, absolute (Fig. 5 of https://arxiv.org/abs/2212.04356, read from the figure's vector paths in cycle 1), 0.59 pub and 0.68 white noise. The unseen-noise log-Mel rows are used because they are the only per-SNR table read for a command-sized vocabulary with jet-cockpit and factory noise absent from training. Sensitivity (cycle-3 private HEAD copy with this patch, seed 7, 100 runs; live for LoFi only, HiFi sim output byte-identical): at 0.365 / 0.73 / 1.0 (-50 % / v / +50 % capped) LoFi R-AI-4 0.808 / 0.836 / 0.849, R-AI-5 0.699 / 0.741 / 0.767, R-AI-7 3.49 / 3.80 / 4.01 per hour, R-AI-8 0.717 / 0.765 / 0.794, R-AI-6 0.97 throughout; at the old 0.5 0.822 / 0.717 / 3.64 / 0.738; at the 30 : 9 step-weighted 0.79 0.840 / 0.747 / 3.86 / 0.772. Replace with: 50 speakers x 20 'next / back / repeat' commands recorded through the design mic under 75 / 85 / 95 dBA hangar-noise playback, run through the design's recogniser; command accuracy at the noise of each over-limit procedure, Wilson 95% CI."

cue_lead_frac:
  v: 0.25
  src: "ASSUMED: no source gives the share of a procedure step by which a pre-cue must appear. Single object-action units bracket 0.25 but are not the simulator's steps: target selection at 0.16-0.30 and manipulation or grasp onset at 0.17-0.65 of a 3-6 s unit (Land et al. 1999, Keshava et al. 2024; see note), while the preventable-error steps run 10-600 s and hold many such units. Direction only: aids that flashed when the action was due cut prospective-memory error from 0.14 to 0.02 (Experiment 1) and 0.12 to 0.02 (Experiment 2) while static aids did not (Loft, Smith and Bhaskara 2011, https://pmc.ncbi.nlm.nih.gov/articles/PMC3066451/ Table 1). Replace with: video-annotate the first irreversible action of each step (aspirate, dispense, fastener insertion) as a fraction of step duration, head camera at 30 fps, 10 operators x 3 runs of wl1 and am2; cue_lead_frac = 10th percentile of that fraction (for wl-type steps, FineBio's licensed step and atomic-operation tables would give the same)"
  note: "Mirrors trace.py commit_grace (a quarter of the step, capped at 5 s, also ASSUMED); the run.py window has neither the 5 s cap nor a lower bound (engineer followup). Live, barely (cycle-2 live-tree): at 0.375 R-AI-8 LoFi 0.725 -> 0.726 and HiFi 0.798 -> 0.799; at 0.125 R-AI-4..8 unchanged. Sources checked in cycle 3 (item sim-live-constants, 2026-12-05; research/sim-live-constants.md). Code: run.py lines 163-165 count a step as cued if an info CUE for it fires by s.start + cue_lead_frac x max(dur, 0.5); the engine fires that CUE when the step's start is confirmed, by a voice step_start at s.start + voice_latency_s (0.8 s, at most 0.08 of any preventable-error step, so timely for any value >= 0.08) or by a check read at 0.2-0.7 of the step (perception.py _t_in), so the constant only decides which check-triggered cues count, which is why it is barely live. A cue triggered by reading the object already in hand comes after the selection it should prevent. Unit timing: in tea making the first object-related fixation led manipulation by 0.56 s in 3.3 s acts (0.17 of the act; data/sim-live-constants.yaml#stat-eye-hand-timing-land-1999); in sequential VR shelf sorting the first fixation on the target came at 0.42 / 0.46 of a 2.10 / 4.05 s preparation epoch followed by a 1.76 / 2.15 s execution epoch (easy / hard), i.e. selection at 0.23 / 0.30 of the pick-and-place step, about 0.9 / 1.9 s after it starts, and grasp onset at 0.54 / 0.65 (data/sim-live-constants.yaml#stat-eye-hand-timing-keshava-2024). FineBio pipetting steps average 14.3 s of 0.91 s atomic operations (https://arxiv.org/pdf/2402.00293 pp.3-5), so for the simulator's 10-600 s steps the selection that matters falls a few seconds in, a fraction that depends on the step's length. The cue_prevention source showed its cue before the step (Lange 2023, PDF p.36: 'the selected substance for the next transfer phase', 'the volume for upcoming transfers'), a lead of about 0. Delay: Einstein et al. 2003 (PubMed 14570509) report rapid forgetting of intentions over 5-40 s delays under demanding conditions (no rates in the abstract); Guynn et al. 1998 (PubMed 9584436) found no effect of the reminder-to-target delay (CONFLICT in direction, a different paradigm). These favour an absolute window of a few seconds from the step start over a fraction (B-31, engineer)."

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
| New | 0.73 | "derived: ... asr_ok_in_spec x acc(SNR at that setting) / acc(+6 dB) ... 0.97 x 66.27 / 87.88 = 0.732" (grade 0.5), citing https://arxiv.org/pdf/2211.10565v2#page=4 Table 1 and `data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_{m5db,0db,5db,10db}` |

**Text-only changes** (no run needed; included in the run below, sim output unchanged by them): `in_view_display`,
`assoc_err` and `cue_lead_frac` (src and note text, still ASSUMED), and `p_notice` (src and note text, B-66).

**Private before/after.** HEAD ee48086 via `git archive`, with only `data/sim-live-constants.yaml` overlaid and the
patch applied in the copy. Private `ARGLASSES_OUT`, `python3 -m assistant.sim.run --runs 100 --seed 7` then
`python3 -m eval.score --quiet`.

| | Before (HEAD) | After (patch) |
|---|---|---|
| sim_model_grade | 0.267 (4.0 / 15) | 0.300 (4.5 / 15) |
| LoFi score / claimed | 65.5 / 92.1 | 65.8 / 92.1 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.822 / 0.717 / 0.97 / 3.64 / 0.738 | 0.836 / 0.741 / 0.97 / 3.80 / 0.765 |
| LoFi R-AI evidence | 0.41 | 0.43 |
| LoFi ask_probability_matching recall | 0.604 | 0.605 |
| LoFi asks/h | 3.64 | 3.80 |
| HiFi score / claimed | 59.4 / 89.2 | 59.7 / 89.2 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8 | 0.845 / 0.773 / 0.61 / 3.61 / 0.796 | identical (sim_hifi.json byte-identical) |
| HiFi R-AI evidence | 0.42 | 0.44 |
| HiFi ask_probability_matching recall | 0.622 | 0.622 |
| HiFi asks/h | 3.61 | 3.61 |

**LoFi asks/h by procedure**, before -> after: AM-1 1.91 -> 2.12, AM-2 1.30 -> 1.38, AM-3 1.05 -> 1.39,
AM-4 2.10 -> 2.27, WL-3 2.54 -> 2.70. WL-1, WL-2 and WL-4 are unchanged. No procedure file is touched.

Under the working tree's P11(c) grading the patched model also grades 0.300: the asr src's seven named inputs all
resolve, the lowest being the repo files at 0.5.

**+/-50 % sensitivity of the changed constant** (same copy, patch applied, seed 7, 100 runs). Live for LoFi only; HiFi
sim output byte-identical at every value.

| asr_ok_over_spec | LoFi R-AI-4 | R-AI-5 | R-AI-6 | R-AI-7 | R-AI-8 | LoFi score / claimed |
|---|---|---|---|---|---|---|
| 0.365 (-50 %) | 0.808 | 0.699 | 0.97 | 3.49 | 0.717 | 65.8 / 92.1 |
| 0.5 (old v, patched src) | 0.822 | 0.717 | 0.97 | 3.64 | 0.738 | 65.8 / 92.1 |
| **0.73 (new)** | **0.836** | **0.741** | **0.97** | **3.80** | **0.765** | 65.8 / 92.1 |
| 0.79 (30:9 step-weighted variant) | 0.840 | 0.747 | 0.97 | 3.86 | 0.772 | 65.8 / 92.1 |
| 1.0 (+50 %, capped) | 0.849 | 0.767 | 0.97 | 4.01 | 0.794 | 65.8 / 92.1 |

**Notes for the red team and the integrator:**
- **Where the score gain comes from.** All of it (+0.3 LoFi, +0.3 HiFi) comes from the model-grade evidence, 0.267 ->
  0.300. The value move raises LoFi R-AI-4/5/8, but they are already at full credit, so claimed does not change.
- **The HiFi gain sits in the B-46 loophole class.** HiFi's +0.3 is evidence credit for a constant that is inert in
  HiFi runs (byte-identical output). B-46's per-tier, sensitivity-weighted model grade would remove it. This constant
  is live for LoFi, so LoFi's gain would survive B-46.
- **The item's expected effect** ("+0.4 LoFi / +0.3 HiFi per constant; two constants 66.2 / 60.1") is not reached:
  one constant was re-sourced, and the probe's 2-constant figure does not apply.

## Implications

- **LoFi.** Voice step confirmation in the hangar is now modelled at 0.73, not 0.5. LoFi's simulated catch rates rise
  (R-AI-5 0.717 -> 0.741), but this is not a design improvement. The limit itself is still weak: 63.8 dBA against an
  85 dBA hangar. A measurement on the G2 mic with hangar-noise playback (M19) remains the real fix, and P8's glove
  switch would make the question moot.
- **HiFi.** No simulated change: its voice limit is above every setting it runs. Its camera has no aim pitch param,
  and its part (a) in-field share runs from 0.87 to 0.96 depending on field and pitch (above), which matters once
  in_view_display is measured per tier.

## Open questions

1. **in_view_display part (b).** Measure display facing, thumb occlusion and the share of steps in which the wearer
   looks at the display (pilot 7.3, B-50). Label frames during value setting and reading as well as at plunger press.
   Until then a sourced in-field share cannot honestly replace 0.6.
2. **HOIGaze conflict.** Find how HOT3D and ADT define "head forward": Aria CPF or the device frame. Also find whether
   the 22-25 deg gaze offset is mainly downward. Projectaria docs or the HOT3D paper could answer this. If it is, part
   (a) drops to 0.70-0.88.
3. **SNR convention of the noisy GSCD.** Whole clip or speech-active? This needs vbn.aau.dk or par.nsf.gov allowed to
   read López-Espejo, Tan and Jensen, TASLP 2021, doi 10.1109/TASLP.2021.3092567. The answer moves asr_ok_over_spec
   by a few hundredths.
4. **LoFi limit re-derivation (P8 rule 2b).** If cycle 3's designer-lofi item changes `audio.asr_noise_dba`, the
   over-limit procedure set changes. With wl3 in-spec, 0.73 is the exact hangar value; with wl3 over, the 30:9 variant
   0.79 is the alternative (see caveat 1). The cycle-4 owner should check LoFi's limit before applying the patch.
5. **cue_lead_frac.** B-31 should replace the fraction with an absolute window (selection 0.9-1.9 s into a unit,
   Keshava 2024; commit_grace's 5 s cap). Until it does, FineBio's licensed step and atomic-operation tables would give
   the model.yaml replacement quantity directly. That needs a human to sign the licence form at
   github.com/aistairc/FineBio.
6. **assoc_err.** A head-worn analogue of a mis-scan rate may exist in smart-glasses order-picking studies (Logistics
   2022, doi 10.3390/logistics6040084, on www.mdpi.com, which is not reachable). The pilot measurement is per tier.
7. **in_view (not in this item).** Its 0.85 is "a judgement discount below these estimates (0.90-0.98)" under a
   `derived:` src. The model.yaml header says a value picked by judgement counts as ASSUMED, so the red team may want
   to review its 0.5 grade (B-46 / B-28).

## Sources

1. López-Espejo, Shekar, Tan, Jensen, Hansen, Filterbank learning for noise-robust small-footprint keyword spotting, https://arxiv.org/pdf/2211.10565v2 (Table 1 p.4; Sec. 3 p.2), also v1 https://arxiv.org/pdf/2211.10565v1. Seen 2026-12-05.
2. Mørk et al. 2024, https://arxiv.org/pdf/2403.18560 (Tables 4-5, p.4). Seen 2026-12-05.
3. Mohanty et al. 2021, Behavior of keyword spotting networks under noisy conditions, https://arxiv.org/pdf/2109.07930 (Sec. 4). Seen 2026-12-05.
4. NVIDIA Parakeet TDT 0.6B v2 model card, https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 (via model.yaml, cycle 1).
5. Radford et al., Whisper, https://arxiv.org/abs/2212.04356 Fig. 5 (via model.yaml, cycle 1).
6. Zheng, Gentry, Economides, Horton 2025, IOVS 66(3):20, https://doi.org/10.1167/iovs.66.3.20, full text via https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:11905580&metadataPrefix=pmc. Seen 2026-12-05.
7. Hu, Haeufle, Schmitt, Bulling 2025, HOIGaze, https://arxiv.org/pdf/2504.19828v1 (Table 1 p.6). Seen 2026-12-05.
8. Keshava et al. 2024, PLoS Comput Biol 20(10):e1012529, https://pmc.ncbi.nlm.nih.gov/articles/PMC11537419/ (PMC OAI). Seen 2026-12-05.
9. Land, Mennie, Rusted 1999, Perception 28:1311-1328, doi 10.1068/p2935; copy read at https://raw.githubusercontent.com/robots-that-learn/robots-that-learn.github.io/main/resources/teamaking-land-mennie-rusted-1999.pdf; metadata https://api.crossref.org/works/10.1068/p2935. Seen 2026-12-05.
10. Loft, Smith, Bhaskara 2011, J Exp Psychol Appl 17(1):60-70, https://pmc.ncbi.nlm.nih.gov/articles/PMC3066451/ (Table 1, PMC OAI). Seen 2026-12-05.
11. Lange 2023, MSc thesis, https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (PDF p.36). Seen 2026-12-05.
12. FineBio, https://arxiv.org/pdf/2402.00293 (pp.3-5). Seen 2026-12-05.
13. Einstein et al. 2003, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=14570509. Seen 2026-12-05.
14. Guynn, McDaniel, Einstein 1998, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=9584436. Seen 2026-12-05.
15. Mennie, Hayhoe, Sullivan 2007, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=17171337 (look-ahead fixations before 20% of reaches, about 3 s ahead; context). Seen 2026-12-05.
16. Shan et al. 2020, 100DOH, https://arxiv.org/pdf/2006.06669 (Table 4 p.6, Sec. 5 p.7). Seen 2026-12-05.
17. Darkhalil et al. 2022, EPIC-KITCHENS VISOR, https://arxiv.org/pdf/2209.13064 (Sec. 5.2 p.8, Table 4 p.9). Seen 2026-12-05.
18. Ego-HOIBench, https://arxiv.org/abs/2506.14189 (title checked; content per scout). Seen 2026-12-05.
19. Wang et al. 2026, A Study of Failure Modes in Two-Stage Human-Object Interaction Detection, https://arxiv.org/abs/2604.13448 (title checked; content per scout). Seen 2026-12-05.
20. BioVL-QR, https://arxiv.org/pdf/2404.03161. Seen 2026-12-05.
21. van der Veen et al. 2018, JAMIA, https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=29025037. Seen 2026-12-05.
22. White et al. 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ and its correction https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/ (both via the PMC OAI API). Seen 2026-12-05.
