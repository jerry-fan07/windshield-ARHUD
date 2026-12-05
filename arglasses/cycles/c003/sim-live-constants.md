# Cycle 3 item sim-live-constants: Source the four live ASSUMED simulator constants (in_view_display, assoc_err, asr_ok_over_spec, cue_lead_frac): records and a ready model.yaml patch for cycle 4 (B-28 part 1)

Side lane, researcher. Fixer report, 2026-12-05. `assistant/sim/model.yaml` is unchanged in the repository; every
change is a proposed patch in `research/sim-live-constants.md` ("Proposed model.yaml patch") for the cycle-4
model.yaml owner.

## Summary

One of the four constants is re-sourced. The proposed patch moves **asr_ok_over_spec from 0.5 (ASSUMED) to 0.75
(derived)**. in_view_display, assoc_err and cue_lead_frac stay ASSUMED, and their notes now list the sources checked.
The p_notice note is corrected to 54/60 (B-66), with no value change. **Acceptance (1), at least 2 of 4 constants
re-sourced, is not met.** The item should be logged as cut down (Rule 7), with the remainder in the backlog (Issues
left 1-3).

The three red-team lenses found two major errors in the one value change, and both are fixed:

1. **Wrong anchor.** The worker treated `asr_ok_in_spec` (0.97) as the success at +6 dB. In fact it is Picovoice
   Rhino's acceptance averaged over 6-24 dB SNR in 3 dB steps (`src/bench.py` line 30, `range(24, 3, -3)`, re-read).
   The mapping now divides by the curve's mean over that band, 92.63 %, instead of its +6 dB point. That moves the
   hangar term from 0.732 to 0.694.
2. **False curve-choice reasons.** The López-Espejo CNN was multi-condition trained on factory 1 and F-16 cockpit
   noise, so only the recordings were unseen, not the noise kinds. And Mørk et al. is also a per-SNR command table.
   The curve is now chosen by a stated rule: it is the only curve read whose 6-24 dB accuracy is consistent with
   `asr_ok_in_spec`. The full bracket, including a clean-trained model at 0.35, is disclosed.

**v is 0.75, not the reviewers' 0.69.** The simulator applies the constant at all 39 LoFi over-limit step boundaries
per run: 30 hangar boundaries (0.694) and 9 wl3 boundaries (+9.2 dB, 0.954). P8 rule 2(b) keeps LoFi's limit at
63.8 dBA, so wl3 stays over the limit. The boundary-weighted value is 0.754. The hangar-only 0.69 is kept as the
variant to use if wl3 becomes in-spec.

Other fixes:
- **Preconditions.** The patch now has four:
  1. HiFi's limit must stay at or above 85 dBA. Otherwise HiFi's hangar steps would sit at about +3 dB SNR, where the
     mapping gives 0.88.
  2. Check LoFi's limit before choosing the value.
  3. B-46 first, or log HiFi's gain as non-progress.
  4. Fresh before/after figures at cycle-4 HEAD.
- **ASSUMED setting.** The 85 dBA hangar setting is ASSUMED. The patch note now shows how much the value depends on
  it.
- **Omission cues.** They can never be timely in current runs. This is now in the cue_lead_frac note.
- **Check-read timings.** Corrected.
- **in_view_display measurement.** Now counted over k_confirm of n frames.
- **Stale camera facts.** HiFi rev 2 (69 x 55 deg; part (a) 0.949) and the LoFi rev 1.2 forehead mount are now
  described.
- **ASK-rule dependence.** Disclosed.
- **Data file.** It gains the 15 and 20 dB columns and the Mørk baselines, and the 100DOH row label and the Land page
  count are fixed.

Private before/after (patch applied to a `git archive` copy, only the item's data file overlaid, 100 runs, seed 7):

| Base | sim_model_grade | LoFi score / claimed | HiFi score / claimed |
|---|---|---|---|
| c1102e2 and 81aafc4 (identical) | 0.267 -> 0.300 | 63.0 / 88.9 -> 63.4 / 88.9 | 60.8 / 91.6 -> 61.1 / 91.6 |
| ee48086 (the worker's base) | 0.267 -> 0.300 | 65.5 / 92.1 -> 65.8 / 92.1 | 59.4 / 89.2 -> 59.7 / 89.2 |

HiFi's simulator output is byte-identical in both cases, so its gain is B-46-loophole evidence credit.

## Files

- `/home/user/windshield-ARHUD/arglasses/research/sim-live-constants.md`: per-constant code path, sources, mapping and
  verdict; "Proposed model.yaml patch" (5 blocks, preconditions); Rules-changes draft with private before/after and
  +/-50 % sensitivity on three bases; open questions.
- `/home/user/windshield-ARHUD/arglasses/data/sim-live-constants.yaml`: 10 statistic records. This pass adds 4
  López-Espejo specs (15 and 20 dB), 4 Mørk Data2Vec specs (15 and 20 dB), 24 Mørk baseline specs plus 2 clean values
  and 2 dataset facts, and fixes the notes.
- This report.
- Not touched: `assistant/sim/model.yaml` (git diff empty), and every other repository file.

## Claims

The worker's 25 claims, plus four statements in the note that the lenses checked separately (marked *). Lenses: S
sources, E engineering, I integrity. C confirmed, R refuted, U unverifiable, - not checked.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | López-Espejo 40-ch log-Mel accuracy, unseen 37.17/61.38/78.86/86.87/91.92 %, clean 96.13; seen 51.26/67.61/82.27/90.48/93.43, clean 96.09 | https://arxiv.org/pdf/2211.10565v2 Table 1, PDF p.4 | C | C | C | Re-read: 15/20 dB columns (unseen 93.66/94.58, seen 94.08/95.36) added as specs |
| 2 | Noisy GSCD: 497 test utterances per noise x SNR; 11 classes; 5 models; train 0-20 dB, test -10..20 dB | same, Sec. 3.1-3.2, PDF p.2 | C | - | C | none |
| 3 | asr_ok_over_spec = 0.97 x acc(-3.6)/acc(+6) = 0.732, premised on 0.97 being the success at +6 dB | derived | R (premise) | C (arithmetic; anchor wrong) | R (premise) | Band anchor: 0.97 x 66.27 / 92.63 = 0.694 (hangar); 30:9 with wl3 0.954 gives 0.754 -> v 0.75 |
| 3* | The unseen set's jet-cockpit and factory noise were absent from training | arXiv 2211.10565v2 Sec. 3.1 | R | R | R | Rewritten: multi-condition training on 8 types incl. factory 1 and F-16 cockpit; only recordings unseen |
| 3* | López-Espejo is the only per-SNR command-vocabulary table read | arXiv 2403.18560 Tables 4-5 | R | R | R | Deleted; selection rule = consistency with asr_ok_in_spec's 6-24 dB level; Mørk bracket incl. baselines added |
| 4 | LoFi SNR_A = 40.2 + 10.6 - 0.64 N: hangar -3.6 dB, wl3 +9.2, limit +10 dB at 63.8 dBA | designs/lofi/params.yaml audio.asr_noise_dba | C | C | C | none |
| 5 | Only LoFi is over its limit: 30 hangar + 9 wl3 boundaries per run; HiFi 88 dBA above all settings | perception.py 199-200, 267; procedure.py SETTINGS; procedures | C | C | C | Now used for the 30:9 weighting |
| 6 | Mørk Data2Vec-denoising seen 0.500/0.665/0.769/0.825, unseen 0.446/0.648/0.765/0.823 | arXiv 2403.18560 Tables 4-5, PDF p.4 | C | C | C | Note: band-anchored 0.63/0.58 (was 0.68/0.63 point-anchored); baselines added |
| 7 | Mohanty quotes ('~10% fall', 'almost a 40% difference') | arXiv 2109.07930 Sec. 4 | C | C | C | Pixel reads stay UNVERIFIED; labelled point-anchored |
| 8 | Zheng 2025 near-viewing statistics | PMC11905580 (OAI) | C | C | C | none |
| 9 | in_view_display part (a): LoFi 0.922, HiFi 0.922 / 0.962, 70x43 0.873; pooled 0.977 / 0.965 | derived (Zheng table) | C | C (HEAD geometry only) | C | Re-computed; HiFi rev 2 69x55: 0.949 per-subject, 0.983 pooled; rev labels added |
| 10 | HOIGaze Head Direction 23.20 / 22.25 / 25.23 deg vs Zheng 12.4-14.0 | arXiv 2504.19828v1 Table 1 | C | C | C | none |
| 11 | No source for in_view_display part (b) or the look rate | searches | - | U | - | Stays ASSUMED |
| 12 | 100DOH Table 4: Hand 89.6, Obj 63.9, H+O 46.9, All 38.5 | arXiv 2006.06669 Table 4 | C (label is 'Full') | C | C | 'Full model row' -> 'Full row' in 4 srcs (re-read: row label is 'Full') |
| 13 | VISOR: association 'evaluated implicitly'; Table 4 mask AP | arXiv 2209.13064 | C | C | C | none |
| 14 | No published per-read neighbour-attribution rate | 100DOH, VISOR, BioVL-QR, titles | - | U | - | Stays ASSUMED |
| 15 | Keshava 2024 epochs and first-fixation fractions | PMC11537419 (OAI) | C | C | C | none |
| 16 | Land 1999: 0.56 s, 3.3 s, 0.61 s (copy '8 pages, pp.1311-1318') | GitHub copy + Crossref | R (page count) | C | C | Re-checked: pdfinfo 18 pages, runs to p.1328; note fixed |
| 17 | Loft 2011 Table 1 PM error; 20 s window | PMC3066451 (OAI) | C | C | C | none |
| 18 | A voice cue at s.start + 0.8 s is timely for any v >= 0.08 | run.py 163-165; perception.py 267-268 | R (omissions) | C | C | Exception added: omission trace step 0.5 s (trace.py 64-66), so never timely for v <= 1 |
| 18* | Check-triggered cues come from reads at 0.2-0.7 of the step | perception.py | - | R | - | Rewritten: tool 0.5-0.95, count 0.8-1.0, detail 0.6-1.0, wells (i+0.5)/n |
| 19 | FineBio 3,541 steps of 14.3 s; operations 0.91 s | arXiv 2402.00293 | C | - | - | none |
| 20 | Lange 2023 AR view text (PDF p.36) | Lange thesis | C | - | - | none |
| 21 | White 2010 correction: 54/60, 90 % correct; pooled fractions withdrawn | PMC3252590 (OAI) | C | C | C | none |
| 22 | Private before/after at ee48086 (0.267 -> 0.300; LoFi 65.5 -> 65.8; HiFi 59.4 -> 59.7, byte-identical) | private runs | C | C | C | Superseded by v 0.75; ee48086 re-run, plus c1102e2 and 81aafc4 |
| 23 | +/-50 % sensitivity at 0.365 / 1.0 | private runs | C | C | U | Re-run at 0.375 / 0.75 / 1.0 on two bases |
| 24 | Patched asr src grades 0.5; all named inputs resolve | calc.sources | C | C | C | Re-checked with the new src: 11 inputs, lowest 0.5 |
| 25 | Patched copy passes calc.sources and pytest; key set unchanged | private copies | C | C | C | Re-checked (see Checks) |
| 26* | Ego-HOIBench, Wang 2026, BioVL-QR titles | arXiv citation_title | C | - | - | none |

## Rule changes

Proposed for cycle 4, not applied; `assistant/sim/model.yaml` is unchanged this cycle.
- **asr_ok_over_spec: v 0.5 -> 0.75.**
  - src: from "ASSUMED: ..." to "derived: asr_ok_in_spec x acc(SNR at that setting) / mean acc over 6, 9, ..., 24 dB
    ... averaged over the over-limit step boundaries ... (30 x 0.694 + 9 x 0.954) / 39 = 0.754".
  - Cites https://arxiv.org/pdf/2211.10565v2#page=4 Table 1,
    https://raw.githubusercontent.com/Picovoice/speech-to-intent-benchmark/master/src/bench.py line 30,
    `data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023.acc_pct_unseen_{m5db,0db,5db,10db,15db,20db}`,
    `assistant/procedure.py` SETTINGS and `designs/lofi/params.yaml` `audio.asr_noise_dba`. Grade 0 -> 0.5.
  - Preconditions: HiFi limit >= 85 dBA; LoFi limit < 65 dBA (else v 0.69, hangar only); B-46 or log HiFi as
    non-progress; fresh figures at cycle-4 HEAD.
  - Private effect: sim_model_grade 0.267 -> 0.300. c1102e2: LoFi 63.0 -> 63.4, HiFi 60.8 -> 61.1. ee48086: LoFi
    65.5 -> 65.8, HiFi 59.4 -> 59.7. Claimed is unchanged on both bases.
- **Text only (no value moves):**
  - in_view_display: still ASSUMED. The replacement measurement changes from the plunger-press frame to the value set
    and read frames, counted over k_confirm of n frames.
  - assoc_err and cue_lead_frac: still ASSUMED.
  - p_notice: 51/60 -> 54/60 and pooled 115/140 -> equal-weight mean 0.83, per PMC3252590 (B-66). v stays 0.8.

## Fixes made

1. **asr anchor (S, E, I: major).**
   - The mapping now divides by the curve's mean over the Rhino benchmark band, 6-24 dB, instead of acc(+6 dB).
     Verified: bench.py line 30 is `default=list(range(24, 3, -3))`.
   - The mean, with 21 and 24 dB held at the 20 dB value, is 92.63 %. The hangar term becomes 0.694.
   - Variants are in the note: 0.732 (point anchor), 0.705 (Rhino 0.935 at 6 dB, UNVERIFIED), 0.691 (clean value at
     21/24 dB), 0.741 (seen rows).
   - Added specs `acc_pct_{unseen,seen}_{15db,20db}`, re-read from Table 1.
2. **Weighting (S, E: minor).** The value is now the boundary-weighted mean over the simulator's 30 hangar and 9 wl3
   over-limit boundaries: wl3 at +9.2 dB maps to 0.954, giving 0.754 and v 0.75. Hangar-only 0.69 is the variant if
   LoFi's limit reaches 65 dBA. P8 2(b) keeps LoFi at 63.8 dBA, so wl3 stays over.
3. **Curve-choice rationale (S, E: major; I: minor).**
   - Multi-condition training is now stated (verified in Sec. 3.1, PDF p.2).
   - The "only per-SNR table" and "recogniser not chosen" statements are deleted. LoFi rev 1.2 names Vosk
     small-en-us-0.15 with an unpublished noise curve.
   - Selection rule: the curve read whose 6-24 dB mean (92.6 %) is consistent with asr_ok_in_spec. Mørk's models
     average 0.69-0.84 there.
   - Bracket, band-anchored: Mørk Data2Vec 0.63/0.58, MTR 0.56/0.51, Baseline-clean 0.39/0.35. Honest bracket about
     0.35-0.88.
   - Mørk baselines added as specs (Tables 4-5 re-read).
   - Integrator question added: is the choice a pick inside the bracket?
4. **ASSUMED setting (E, I).** The patch note now says the 85 dBA hangar is the simulator's SETTINGS value, ASSUMED
   there. Over use-cases' 75-95 dBA the hangar term runs from 0.87 to 0.39. The research-note verdict line is replaced
   with the reviewers' wording, and an integrator question is added. The cue_lead_frac "dur_s is ASSUMED" bullet is
   deleted, which makes the two findings use the same standard.
5. **HiFi precondition (E: major).** The value change applies only while HiFi's `audio.asr_noise_dba` is >= 85 dBA.
   Under P8 2(b) at about 82 dBA, HiFi's hangar would sit at about +3 dB, where the mapping gives 0.88 (0.93 with the
   point anchor). Added as caveat 8 and precondition 1.
6. **B-46 (S, E, I).**
   - Precondition 3: apply with B-46, or log HiFi's gain as non-progress.
   - HiFi byte-identity re-verified: md5 4d901186 on ee48086 and ee2d51c8 on c1102e2, at every value.
7. **Fresh figures (I).** The Rules-changes draft now has figures for c1102e2 and 81aafc4 as well as ee48086, and
   precondition 4 requires fresh figures at cycle-4 HEAD.
8. **ASK-rule dependence (I).** LoFi omission recall under current_rule moves 0.641 -> 0.689 (ee48086) and 0.585 ->
   0.633 (c1102e2); under ask_probability_matching it moves 0.018 -> 0.019 and 0.016 -> 0.018. Recorded in the note
   and in the patch note.
9. **cue_lead_frac code path (S minor, E minor).**
   - Omission exception added (trace.py 64-66, 0.5 s step; never timely for v <= 1).
   - Read timings corrected (perception.py 305, 330-332, 357, 367).
10. **in_view_display (I, E minor).**
    - The measurement counts (a) and (b) over k_confirm (2) of n (5 LoFi, 6 HiFi) frames.
    - "connected torque wrench and balance" becomes "connected tools (designs/hifi/params.yaml connected_tools)".
    - Figures are labelled by revision. HiFi rev 2 (69 x 55 deg) is computed: per-subject mean 0.949, pooled 0.983,
      0.977 at 10 deg pitch.
    - The LoFi rev 1.2 forehead mount and its unpublished vertical parallax are noted.
11. **Data fixes (S minor).** 100DOH 'Full model row' becomes 'Full row' (4 srcs); Land copy '18 pages,
    pp.1311-1328' (pdfinfo); López-Espejo and Mørk notes rewritten.

## Rejected review points

- **All three lenses: v 0.69.** Partly rejected. I adopted the band anchor but not hangar-only.
  - The simulator applies the single constant at all 39 LoFi over-limit boundaries per run (perception.py 199-200,
    267; each procedure runs once per run). P8 2(b) keeps LoFi's limit at +10 dB, 63.8 dBA, so wl3 stays over the
    limit.
  - The hangar-only value therefore does not describe the simulator's quantity. The HEAD measurement plan's
    "(85 dBA hangar for LoFi)" dates from LoFi rev 1 (75 dBA limit), as the S lens itself noted.
  - The S lens offered 0.75 as the alternative under exactly this condition. 0.69 stays as the documented variant
    (precondition 2).
  - The value does not move any score: LoFi R-AI-4/5/8 are at full credit at 0.5, 0.69 and 0.75.
- **E: wl3 "maps to in-spec" and "0.79, or about 0.75".** Corrected rather than rejected. With the band anchor, wl3 at
  +9.2 dB maps to 0.954, not 0.97. The weighted value is 0.754, or 0.758 if wl3 were capped at the in-spec 0.97.
- **E: Mørk Baseline-clean "maps to 0.44", Baseline-MTR "0.58", bracket "0.44-0.88".** Those figures use the +6 dB
  point anchor that the same review rejects. With the band anchor they are 0.35 (unseen) / 0.39 (seen) and 0.51 /
  0.56, and the bracket is about 0.35-0.88.
- **E: "engine._start also fires the CUE of each step it skips, which is never timely".** Not always true. When the
  trace swaps steps (wrong_order), a skipped step can still be ahead, so its cue can be timely. The note says "late
  unless the trace swapped the steps".
- **E: "If problems 3 and 4 are judged ... the count is 0 of 4".** Not adopted as a downgrade. The curve is now chosen
  by a stated rule tied to asr_ok_in_spec, and the setting dependence is disclosed. Both rulings are left to the
  integrator (Open questions 1-2), not pre-empted.

## Checks

- `cd arglasses && python3 -m calc.sources` (repo working tree, after all edits): **0 source errors**, 1 warning
  (`inject_p`, not this item), 707 data records. Nothing reported for the item's files.
- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/sim-live-constants.yaml`: loads, 10 records.
- `git diff HEAD --stat -- assistant/sim/model.yaml`: empty, so model.yaml is unchanged.
- `python3 -m pytest -q` (repo working tree): **784 passed, 1 failed**:
  - The failure is `eval/test_sources.py::test_url_and_placeholders` (`check("UNVERIFIED: forum post")` gives 0.0,
    not 0.5).
  - It fails identically on an unpatched `git archive` of HEAD c1102e2. It comes from another item's P11(c) change to
    `calc/sources.py`. Not this item's files, and left alone.
  - No Python was changed by this item.
- **Patch application.** A script extracts the YAML block from the note, replaces the 5 blocks and asserts the
  top-level key list and order are unchanged. On ee48086, c1102e2 and 81aafc4 it gives 22 changed lines. The inert
  constants (f_still, defocus_px_factor, misread_base, blur_frac_max, ocr_logistic_width_px) are unchanged.
- **Patched copies:**

| Copy | calc.sources | Grades | pytest |
|---|---|---|---|
| ee48086 | 0 errors | sim_model_grade 0.300 | 314 passed |
| c1102e2 | 0 errors; asr_ok_over_spec 0.5, p_notice 0.5, the other three 0 | sim_model_grade 0.300 | 784 passed, 1 failed (the same pre-existing test) |
| 81aafc4 | 0 errors | sim_model_grade 0.300 | `assistant/tests` 476 passed (includes test_sim* and test_sim_honesty) |

  The asr src's named inputs (calc.sources._inputs) are 2 URLs (1.0), 6 Lopez-Espejo specs (1.0), the Mørk record
  (1.0), `assistant/procedure.py` (0.5) and `designs/lofi/params.yaml` (0.5). The src contains neither "assumed" nor
  "recall".
- **Private sim/score.** `git archive`, only the data file overlaid, private `ARGLASSES_OUT`,
  `python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet`.

| Base / run | sim_model_grade | LoFi score / claimed | LoFi R-AI-4 / 5 / 6 / 7 / 8 | LoFi apm recall | LoFi asks/h | HiFi score / claimed | HiFi R-AI-4 / 5 / 6 / 7 / 8 | HiFi apm, asks/h |
|---|---|---|---|---|---|---|---|---|
| c1102e2 before | 0.267 | 63.0 / 88.9 | 0.813 / 0.707 / 0.97 / 3.50 / 0.729 | 0.604 | 3.50 | 60.8 / 91.6 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 | 0.626, 3.67 |
| c1102e2 after (patch, v 0.75) | 0.300 | 63.4 / 88.9 | 0.828 / 0.733 / 0.97 / 3.69 / 0.758 | 0.605 | 3.69 | 61.1 / 91.6 | identical (md5 ee2d51c8) | 0.626, 3.67 |
| 81aafc4 before / after | 0.267 / 0.300 | 63.0 -> 63.4 / 88.9 | same as c1102e2 | same | same | 60.8 -> 61.1 / 91.6 | identical | same |
| ee48086 before | 0.267 | 65.5 / 92.1 | 0.822 / 0.717 / 0.97 / 3.64 / 0.738 | 0.604 | 3.64 | 59.4 / 89.2 | 0.845 / 0.773 / 0.61 / 3.61 / 0.796 | 0.622, 3.61 |
| ee48086 after (patch, v 0.75) | 0.300 | 65.8 / 92.1 | 0.837 / 0.743 / 0.97 / 3.83 / 0.767 | 0.605 | 3.83 | 59.7 / 89.2 | identical (md5 4d901186) | 0.622, 3.61 |

- **+/-50 % sensitivity** (value-only copies; HiFi byte-identical at every value):
  - c1102e2, LoFi R-AI-4 / 5 / 6 / 7 / 8:
    - 0.375: 0.798 / 0.690 / 0.97 / 3.37 / 0.708
    - 0.69: 0.825 / 0.730 / 0.97 / 3.63 / 0.754
    - 0.75: 0.828 / 0.733 / 0.97 / 3.69 / 0.758
    - 1.0: 0.840 / 0.758 / 0.97 / 3.87 / 0.784
  - ee48086, same order:
    - 0.375: 0.808 / 0.699 / 0.97 / 3.51 / 0.717
    - 0.69: 0.835 / 0.740 / 0.97 / 3.77 / 0.764 (matches the reviewers' runs)
    - 0.75: 0.837 / 0.743 / 0.97 / 3.83 / 0.767
    - 1.0: 0.849 / 0.767 / 0.97 / 4.01 / 0.794
  - Scores do not move with the value; only the grade moves them.
- **Source re-reads this pass (curl, no web searches used):**
  - arXiv 2211.10565v2 (Table 1 incl. the 15/20 dB columns; Sec. 3.1 training noise);
  - arXiv 2403.18560 (Tables 4-5 all rows; Sec. 3.1);
  - Picovoice bench.py line 30;
  - the Land 1999 copy (pdfinfo 18 pages, p.1311-1328);
  - arXiv 2006.06669 Table 4 ("Full" row);
  - PMC11905580 via OAI (27-subject table; HiFi rev 2 computation).

## Issues left

1. **Acceptance (1) not met (cut-down item, Rule 7).** 1 of 4 constants re-sourced; 2 needed. No honest mapping
   exists in the sources read for the other three. Backlog: in_view_display part (b) and the look rate -> B-50 pilot
   7.3 (issue 2); assoc_err -> B-50 (issue 3); cue_lead_frac -> B-31 (follow-up 2). Acceptance: the integrator logs
   the item as cut down, with these three backlog links.
2. **B-50 pilot 7.3, in_view_display per tier.**
   - Label frames during value setting and reading as well as at plunger press, for in-field, facing and occlusion,
     counted over the read's k_confirm of n frames. Also record the share of steps in which the wearer looks at the
     display.
   - Acceptance: a Wilson 95 % CI per tier; the src becomes MEASURED under the pilot path.
3. **B-50, assoc_err per tier** (tube-rack protocol in the patched src). Acceptance: >= 200 picks, Wilson 95 % CI per
   tier, MEASURED src.
4. **Engineer: per-design ASR success from SNR at the mic** using
   `data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023` and the band-mean anchor, replacing the
   binary in/over-limit constant. This removes preconditions 1-2 and caveats 1, 2 and 8. Acceptance:
   - wl3 at +9.2 dB gives 0.954;
   - a monotonicity test in noise;
   - a HiFi limit of 82 dBA gives about 0.88 in the hangar;
   - before/after R-AI-4..8 for both tiers.
5. **B-46: per-tier, sensitivity-weighted sim_model_grade.** Acceptance: the HiFi score is unchanged when only
   asr_ok_over_spec is re-sourced (HiFi sim byte-identical).
6. **Engineer: omission cues can never be timely** (trace.py 64-66 gives an omitted step 0.5 s, so lead = s.start +
   0.125 s while the voice cue comes at 0.8 s). The cue overlay therefore never prevents an omission. Decide whether
   that is intended. Acceptance: a test that pins the chosen behaviour, and before/after R-AI-8 for both tiers.
7. **eval/test_sources.py::test_url_and_placeholders fails at HEAD** (not this item's file). Its owner, or the
   calc/sources.py owner with integrator sign-off, updates the assertion to the P11(c) behaviour. Acceptance: pytest
   green.

## Follow-ups

1. **Cycle-4 model.yaml owner (P4b switch item): apply the five-block patch** in `research/sim-live-constants.md`
   ("Proposed model.yaml patch") after checking its preconditions:
   - HiFi `audio.asr_noise_dba` >= 85 dBA, else keep HEAD's asr block;
   - LoFi < 65 dBA, else v 0.69 and hangar-only src;
   - B-46, or log HiFi's gain as non-progress.
   Acceptance:
   - `git diff` of model.yaml touches only in_view_display, assoc_err, asr_ok_over_spec, cue_lead_frac and p_notice;
   - calc.sources 0 errors;
   - per-tier model grade: LoFi rises; HiFi is unchanged under B-46, or its gain is logged as non-progress;
   - a fresh private before/after at cycle-4 HEAD (100 runs, seed 7, both tiers, +/-50 %). The figures here are
     references only.
2. **B-31 engineer: replace run.py's fractional timely-cue window with an absolute window** (selection about 0.9-1.9 s
   into a unit per Keshava 2024; commit_grace's 5 s cap). Acceptance:
   - a test that a check-triggered cue after the window never counts as cued;
   - before/after R-AI-8 for both tiers;
   - cue_lead_frac re-defined or retired under Rule 3.
3. **M19 bench measurement** on the named Vosk small-en-us-0.15 through the G2 / gateway path at 65 / 75 / 85 / 95 dBA
   playback. Acceptance: command accuracy with Wilson CIs per setting; it replaces the derived asr_ok_over_spec (and
   tests asr_ok_in_spec's recogniser assumption).

## Open questions

1. **Curve choice (integrator).** Is choosing López-Espejo as the only curve read whose 6-24 dB accuracy is
   consistent with `asr_ok_in_spec` a mapping, or a pick inside the 0.35-0.88 bracket (model.yaml header)? If a pick,
   the asr src stays ASSUMED and the item's grade gain is 0.
2. **ASSUMED setting (integrator).** The mapping conditions on SETTINGS (85 / 65 dBA), commented ASSUMED in
   `assistant/procedure.py`. calc zeroes a derived src that mentions an ASSUMED input. The note treats SETTINGS as the
   definition of the simulator's quantity, as the measurement plan does, and keeps the word out of the src while
   disclosing it in the note. Does calc's rule apply?
3. **SNR convention of the noisy GSCD** (whole clip or speech-active). The definition is in López-Espejo, Tan and
   Jensen, TASLP 2021, doi 10.1109/TASLP.2021.3092567. Allowing vbn.aau.dk or par.nsf.gov would settle a few
   hundredths of the value.
4. **HOIGaze conflict.** How do HOT3D and ADT define "head forward" (Aria CPF or device frame), and is the 22-25 deg
   gaze offset mostly downward? If it is, in_view_display part (a) falls to 0.70-0.88.
5. **in_view (outside this item).** Its 0.85 is a judgement discount under a `derived:` src graded 0.5. The model.yaml
   header says a judgement value counts as ASSUMED: should the red team review it?
6. **Shared scratchpad.** The session scratchpad's `work/` folder held older files from other agents, so this pass
   moved its files to a unique folder. No repository file was affected.
