# Cycle 1: researched rev-1 designs, an honest simulator and an evidence grader that cannot be inflated

Date: 2026-12-04. Run in the split form of CYCLE.md: `plan.workflow.js` (6 items), six concurrent
`item.workflow.js` runs (worker, 3 red-team lenses, fixer), then this integration. Base commit `699cfb7`. Plan and
deferred items: `cycles/c001/plan.json`; item results: `cycles/c001/results.json`; side lanes:
`cycles/c001/side_lanes.json`.

## Summary

Both placeholder designs were replaced with researched rev-1 designs that cite `data/` records, and three items made
the measuring instruments stricter at the same time:

- **LoFi rev 1** (Even G2 A + Camera Module 3 over an Arducam LAN extender + Pi 5 belt node, $988.57) meets every
  acceptance check as graded today, with evidence exactly at 50.0%. Check 3 (>= 80% of BOM dollars at grade 1.0)
  holds only because its search-extract prices grade 1.0; under this cycle's ruling only the G2 A's $599 (61%) was
  read (B-21).
- **HiFi rev 1 "Bench-Ramp"** (2x DMGTX0068WUNA waveguides, -/+2 D push-pull near focus, OAK-D SR tag tracking, owned
  J4012, Uvex Z87.1 OTG goggle, $9,916.98) landed but misses two acceptance checks (evidence 46.2% < 50%; 22.4% of
  BOM dollars at grade 1.0 < 80%). Its red team turned a claimed registration pass into an honest 0.504° miss.
- **Simulator:** camera coverage is now drawn once per event, not once per frame (an honest regression in the
  simulated rows), and every alert is tagged with its channel and a speech / tone / glance tier.
- **Grader:** a cited record spec or price now grades no higher than the record's own source.
- **Model constants:** 6 of 15 graded constants now carry a derived source (sim_model_grade 0 -> 0.20); none could be
  graded 1.0 from published work, so the rest wait for measurements.
- **Channel records:** 23 records map published egocentric detection results onto `ai.channels`; both designs cite
  them, and four optimistic mappings were corrected by the red team.

Scores (history line before -> after): LoFi 24.0 -> **65.1** (claimed 96.2 -> 93.3, evidence 0% -> 50.0%); HiFi
24.8 -> **58.3** (claimed 99.3 -> 92.2, evidence 0% -> 46.2%). Both claimed scores fell, which is the honest part of
the cycle: the placeholders claimed things the rev-1 parts cannot do.

Checks run by the integrator: `python3 -m pytest -q` 53 passed (no fix or revert needed); `python3 -m pytest -q
bench/tests` 30 passed (not in testpaths); `python3 -m calc.sources` 0 errors over 453 records;
`research/make_index.py` 10 notes; `assistant.sim.run --runs 300`, `eval.score --cycle 1 --log`,
`eval.export_dashboard`.

## Items

Verdict counts are the fixer's final counts over the three red-team lenses (confirmed / refuted / unverifiable).
Quality is the item workflow's 1-5 rating.

### lofi-design-rev1 (designer-lofi, B-1): done, quality 4, verdicts 24 / 4 / 8

- **What changed:** `designs/lofi/{design.md, params.yaml, bom.csv}` rewritten as rev 1; new `data/lofi-parts.yaml`
  (10 part records). Kill facts (a)-(f) resolved or made numbered first measurements (M1-M27).
- **Fixes after review:** Arducam U6248 re-priced $49.99 -> $58.74 and FC41 $59.99 sale -> $79.99 regular (total
  $959.82 -> $988.57); hot swap dropped because the >= 65 W charger it needs breaks the budget (R-WER-3 now fails
  honestly); count.fp 0.24 -> 1.0 and detail.fp 0.11 -> 0.30 to match the corrected channel records; camera fps and
  shutter cite primary Raspberry Pi pages; protector mass relabelled ASSUMED and retainer mass sourced (head mass 132
  -> 144 g); Even's three free development licences documented, retail enterprise enablement made M27 with an Even Hub
  fallback; SD-card and cooler price conflicts graded 0.5 with a worst-case table ($1,003.57) and an order-day gate.
- **Acceptance:** all 8 checks pass as graded today; evidence sits exactly on the 50.0% line. Check 3 (>= 80% of
  BOM dollars at 1.0; 97.5% today) rests on extract prices graded 1.0; under the ruling below it would be about 61%.
- Report: [cycles/c001/lofi-design-rev1.md](c001/lofi-design-rev1.md)

### hifi-design-rev1 (designer-hifi, B-2): landed, acceptance not met, quality 3, verdicts 24 / 8 / 4

- **What changed:** `designs/hifi/{design.md, params.yaml, bom.csv}` rewritten as rev 1; new `data/hifi-parts.yaml`
  (21 records). Eye tracking dropped in favour of per-user SPAAM stylus calibration plus a near virtual image; no
  head-worn IR illuminator (IEC 62471 corneal IR 0 W/m²).
- **Fixes after review (six major):** motion-to-photon 30 ms (a lower bound) -> 46.7 ms with one buffered frame and a
  horizon-scaled prediction residual, so R-DSP-7 went from a 0.282° pass to an **0.504° miss**; runtime is per battery
  (2.49 h, not 4.99 h for the pair); the fast path now includes OCR and the voting frame (142 -> 383 ms); the BLE wrench
  is the NorTronic 43536 (the 43506 is 915 MHz); channel values cite the perception records (`well_alerts` off);
  search-extract prices re-tagged `UNVERIFIED` (BOM grade-1.0 share 88.8% -> 22.4%). Safety additions: binocular
  input-mode kill fact a6, polycarbonate eye-side lens as an impact shield, FM-1 impact criterion, FM-21 heat and fog,
  idle-bank hot-swap failure, JetPack 7.2 / IMX519 conflict (g2b), a $300 ASSUMED small-parts line.
- **Not met:** evidence 46.2% (needs +3.0 grade points); 22.4% of BOM dollars at grade 1.0 (target >= 80%).
- The item's private 100-run check gave 58.4; the integrator's 300-run `eval/` run gives 58.3 (R-AI-5 0.802 and
  R-AI-8 0.826 instead of 0.814 and 0.838).
- Report: [cycles/c001/hifi-design-rev1.md](c001/hifi-design-rev1.md)

### sim-model-constants (analyst, B-3 + B-9): partly met, quality 3, verdicts 19 / 2 / 1

- **What changed:** `assistant/sim/model.yaml` only. All 15 graded constants were researched; the fixer re-graded
  p_notice, voice_latency_s and asr_ok_in_spec from primary to derived (each source measures a related quantity in
  another setting) and f_still and asr_ok_over_spec from derived to ASSUMED (a pick inside a bracket).
  cue_prevention cites Lange 2023 with its study-to-pre-cue mapping written (B-9 met).
- **Result:** sim_model_grade 0.0 -> 0.200 (6 derived constants x 0.5 / 15); no constant at 1.0. One value change,
  barcode_min_ppm 2.0 -> 2.75 (see Rule changes). Every ASSUMED constant names its replacement measurement.
- **Not met:** plan acceptance (>= 8 sourced, >= 5 at 1.0, grade >= 0.45). Published work does not state the
  simulator's own quantities; only MEASURED sources can close it. The backlog acceptance of B-3 (>= 5 sourced, the
  rest name a measurement) is met.
- **Key finding:** p_notice drives the rows. At 0.70, HiFi R-AI-8 falls below target even on the committed design;
  a prompted self-check bench is the top measurement.
- Report: [cycles/c001/sim-model-constants.md](c001/sim-model-constants.md)

### perception-channel-records (researcher, B-12): done, quality 4, verdicts 27 / 5 / 0

- **What changed:** new `data/perception-channels.yaml` (23 records) and `research/perception-channels.md`.
- **Fixes after review:** count.fp 0.24 -> 1.0 (the engine alerts on any wrong count and a VLM always answers);
  detail.fp 0.08 -> 0.30 (MMAD median of five MLLMs, not the most favourable); fiducial well sigma 2.4 -> 2.84 mm
  (per-event error in the simulator's independent-frame form); the HoloLens 2 "asr_ok 0.79" withdrawn (it is a
  consensus index); zone.recall from fixed overhead cameras set to null; `p_link_connected` deleted (it let an
  ASSUMED tool.p pass the linter); new `chan-count-vlm-crop` (min_px 19).
- **Findings handed on:** the simulator rewards a noisier step recogniser (step fp 0 -> 0.3/min raises LoFi
  before-commit 0.699 -> 0.754); published step recognisers report 15-22 s after step completion, a latency the
  simulator cannot express.
- Report: [cycles/c001/perception-channel-records.md](c001/perception-channel-records.md)

### evidence-grade-integrity (analyst, new id B-19): done, quality 4, verdicts 11 / 3 / 0

- **What changed:** `calc/sources.py` grading rules, new `calc/test_grading.py` (21 tests), `pyproject.toml`
  testpaths now include `calc`.
- **Fixes after review:** the red team found a bare-record bypass (dropping `.price_usd` beat citing it), closed by
  grading a bare record that backs a number at 0.5; MEASURED must name a log file in the repo; derived-from-ASSUMED
  grades 0; numbers citing text or list specs are capped or checked; broken record chains are reported as errors.
- **Effect on the rev-1 designs** (integrator check: the same designs and sim output graded with the pre-cycle
  `sources.py` from `31e1c0a`): LoFi 65.4 -> 65.1, HiFi 61.0 -> 58.3. The HiFi fall is R-BUD-1 (BOM evidence 0.89 ->
  0.60, because its extract prices are honestly tagged UNVERIFIED) and R-DSP-7 (evidence 0.75 -> 0.50).
- Report: [cycles/c001/evidence-grade-integrity.md](c001/evidence-grade-integrity.md)

### sim-coverage-alert-precision (engineer, B-17): done, quality 4, verdicts 57 / 5 / 0

- **What changed:** `assistant/sim/perception.py`, `assistant/sim/run.py`, new `assistant/modality.py`, 10 new tests.
  Part 1 (no headline change, verified equal to the cycle-0 outputs): channel tags on every alert, per-channel alert
  precision at base rates, speech / tone / glance tiers from FAA AC 25.1322-1, ASK precision, sensitivity block.
  Part 2: coverage (in_view, in_view_display) drawn once per event (Rule changes).
- **Fixes after review:** precision at base rates counted false alarms in error-rich runs (biased high); now counted
  on clean steps (ASK precision 0.026 / 0.028, not 0.039 / 0.042). Spoken + glance FA/h now sum exactly; the
  probability-matching "lower bound" was relabelled (the pessimistic end is `probability_matching_all`); the speech
  threshold is fixed at severity 3 for every design so it cannot be gamed.
- **Findings handed on:** text and barcode ALERTs are spoken but right only 16-42% of the time at base rates (all
  their false alarms are assoc_err neighbour reads); ASKs are right 2.5-2.8% of the time.
- Report: [cycles/c001/sim-coverage-alert-precision.md](c001/sim-coverage-alert-precision.md)

## Side lanes

All lanes listed under "In progress (side lane)" at the start of the cycle landed and are committed.

| Lane | Files | Outcome |
|---|---|---|
| B-18 verify aviation-mx-domain | research + data | 46 confirmed, 13 corrected, 0 not found, 18 unreachable. Audit re-opened 34: all upheld, 2 citation fixes, JAL 123 detail upgraded to verified. 34 values in 10 records stay UNVERIFIED (Z87.1 impact table, NEC 513, P&W 1992 table, ISO 6789). |
| B-18 verify display-human-factors | research + data | 19 / 7 / 8 not found / 15 unreachable. Audit upheld 25 / 25. **Shibata 2011 coefficients corrected** (comfort zone for a 0.45-0.5 m plane is 36-72 cm, not 34-69 cm; content at 40 cm needs a focal plane at 0.306-0.510 m). R-DSP-5's "clear Z87.1 >= 0.85" still has no source; ISO 12312-1 cat 0 (> 80%) is the sourced alternative. R-DSP-3's 1.15-1.5 floor can cite FAA AM-25/07 (secondary). |
| B-18 verify wetlab-domain | research + data | 44 / 8 / 6 / 23. Audit upheld 52, 5 citation fixes. Z87.1 goggle high-velocity speed is 76.2 m/s in both domain files but stays UNVERIFIED (standard unread). INDEX "4,200 px" corrected to 5,300 px by this integration's `make_index`. |
| B-16 verify procedural-error-detection-ai | research + data | 35 / 21 corrected / 1 / 4. Audit 33 / 37 held, 4 fixed. Wickens & Dixon 0.70 and Tang 82% stay UNVERIFIED (hosts refused). |
| B-16 verify software-platforms | research + data | 51 / 9 / 2 / 8. Audit upheld 31 / 31 (Claude 5.5 prices and image tokens, Gemini Live limits, Jetson tok/s, Benchling rate limits). |
| B-14 perception bench | `bench/` | Synthetic render bench with Tesseract 5.3.4, OpenCV 4.12, zxing-cpp 3.2.1; 30 tests pass but are not in pyproject testpaths. **No red-team pass is recorded for this lane**; B-15 must review it before its numbers enter model.yaml. Headline: OCR 50% point 5.1 px (upscaled crops) vs the sim's 12 px; lot-number ceiling 0.81 and misread 16.7% (O/0, I/1 confusions) vs the sim's 1.0 and 0.002; misreads repeat across frames (P 0.84), so k-of-n voting does not remove them; blur_frac_max half point 0.38 (sim 0.30); DataMatrix 50% point 1.89 ppm (sim 2.75). |
| sensing-compute-power second pass | research + data | 69 records (17 added); Camera Module 3 fps 50 -> 56; Pi 5 8 GB price CONFLICT $80 / $95; 16 open questions. |

**Lanes still running during integration (B-54, not scored here):** verification passes over cots-display-glasses,
enterprise-ar-headsets, optics-components-diy and sensing-compute-power were editing those `research/` and `data/`
files while this integration ran (uncommitted edits from 17:03 UTC, still being made at 17:12 during the audit; for
example Rokid Glasses now $699 and out of stock in the US store, several DisplayModule birdbath listings 404).
`calc.sources` reported 0 errors with their partial edits in place. A re-score of the same `eval/sim_*.json` at 17:06
with those edits gives HiFi evidence 46.8% (R-WER-2 evidence 0.25 -> 0.31) and the same scores (LoFi 65.1, HiFi
58.3); the auditor's repeat at about 17:10 gave the same result and 0 source errors. The logged line keeps the 46.2%
of the integration run. The next integrator scores the lane when it lands.

## Scores

| Tier | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| LoFi before (history line, cycle 0) | 24.0 | 96.2 | 0.0% | none | $939 |
| LoFi after | **65.1** | 93.3 | 50.0% (18 / 67 leaves at 1.0) | none | $989 |
| HiFi before | 24.8 | 99.3 | 0.0% | none | $9,560 |
| HiFi after | **58.3** | 92.2 | 46.2% (14 / 79 at 1.0) | none | $9,917 |

The cycle-0 scorecard file showed LoFi 24.1 / 96.3 (a late cycle-0 change after the history line was logged); the
row deltas below are taken against that file. Score per row = weight x credit x (0.25 + 0.75 x evidence) / total
weight (LoFi 94, HiFi 121).

### LoFi: +41 score, -2.9 claimed

Attribution of the +41: the rev-1 design's citations about +39; model grade +2.3; grader caps -0.3; per-event
coverage 0. The integrator measured the last three by regrading and re-simulating the same rev-1 files with the
pre-cycle `calc/sources.py` and `assistant/sim/{perception,run}.py` from `31e1c0a` in a scratch copy.

- **Row deltas from sourcing:** R-BUD-1 +7.9 (BOM evidence 0 -> 0.99); R-SNS-1 +4.8, R-SNS-2 +3.2, R-DSP-1 +2.4,
  R-DSP-2 +2.0, R-DSP-6 +1.2 (camera and display specs cite primary records, evidence 1.0); R-DSP-3 +2.4, R-SAF-1
  +2.0, R-DSP-5 +1.6, R-SNS-3 +1.3 (the 4 ms exposure halves the blur share to 0.14); R-AI-1 +1.1, R-WER-1 +0.9,
  R-WER-2 +0.9, R-AI-2 +0.6.
- **Simulated rows R-AI-4..8: +7.9 together.** Evidence 0 -> 0.34 = 0.5 x design inputs 0.485 + 0.5 x model grade
  0.20; the model-grade half is the +2.3.
- **Grader caps: -0.3** (BOM 1.0 -> 0.99 from two CONFLICT prices; R-WER-2 evidence 0.43 -> 0.36).
- **Per-event coverage: 0 on the score**, all LoFi credits stay 1.0, but the margins shrank: R-AI-5 0.814 -> 0.746
  and R-AI-8 0.829 -> 0.773 on the same rev-1 files, asks/h 2.45 -> 4.48.
- **Honest regressions in claimed (-3.0):** R-SAF-2 fails (-2.1: Even's FAQ forbids alcohol on the G2; the "no" is
  sourced, so the row has evidence 1.0 and costs -0.5 in score); R-WER-1 144 g > 130 g (-0.5); R-DSP-2 23.3 ppd < 25
  because the SDK's drawable canvas is 576 px (-0.4). R-SNS-5 and R-WER-3 still fail (no connected tool; hot swap
  dropped for budget).
- **False alarms:** R-AI-6 0.24 -> 0.92/h (credit still 1.0) after count.fp 1.0, detail.fp 0.30 and zone fp 0.32/min
  came from the records. WL-3 alone runs at 5.71/h; zone alerts are right 3% of the time at base rates.
- **Caveat on the LoFi score:** 11 of 12 LoFi prices were seen only in search extracts but are stored URL-first and
  grade 1.0; HiFi tags the same kind of price UNVERIFIED (0.5). Under the HiFi convention the LoFi BOM grade would be
  about 0.80, about -1.5 points (see the ruling below).

### HiFi: +33.5 score, -7.1 claimed

Attribution of the +33.5 (same method): the rev-1 design's citations about +35; model grade +1.7; grader caps -2.7;
per-event coverage -0.6.

- **Row deltas (net of the caps):** R-BUD-1 +3.7 (evidence 0.60); R-SNS-1 +3.1 (IMX519, 20.2 px); R-AI-3 +2.5
  (on-device Qwen3-VL-4B, evidence 1.0); R-SNS-2 +1.9, R-DSP-1 +1.9, R-DSP-4 +1.6, R-SAF-1 +1.6, R-DSP-2 +1.5,
  R-DSP-6 +1.4 (push-pull lenses put the image at 0.44 m, 0.05 D: now a pass), R-DSP-7 +1.7 (evidence 0.5 despite the
  miss), R-DSP-3 +1.2, R-AI-2 +1.1.
- **Simulated rows: +5.7 together** (evidence 0.36; model grade about +1.7), net of lower credits.
- **Grader caps: -2.7** (R-BUD-1 -1.8, R-DSP-7 -1.0).
- **Per-event coverage: -0.6 score, -1.2 claimed.** Integrator rerun of the pre-cycle perception on the rev-1 files:
  R-AI-4 0.914 -> 0.894, R-AI-5 0.861 -> 0.802, R-AI-8 0.871 -> 0.826. The rest of the fall from rev 0 (0.921 /
  0.928) is the rev-1 design: the connected pipette was dropped (pipette volumes became camera reads under
  in_view_display), well alerts are off (wrong_well recall 0.38), and step recall is the published 0.816.
- **Honest regressions in claimed (-7.1):** R-WER-1 380 g vs 200 g (-3.0, credit 0.10); R-DSP-7 0.504° vs 0.3°
  (-1.3); R-AI-5 0.802 vs 0.85 (-0.7); R-DSP-5 T 0.61 vs 0.7 (-0.7, uncoated lenses and goggle); R-AI-8 0.826 vs 0.9
  (-0.6); R-WER-2 2.49 h per battery vs 3 (-0.6); R-AI-1 383 ms vs 250 (-0.5); R-SNS-4 88 vs 90 dBA (-0.3); R-AI-4
  0.894 vs 0.9 (-0.1); offset by R-DSP-6 now passing (+0.7). HiFi now misses three simulated AI targets; on rev 0 it
  missed none because rev 0 assumed what it could not show.
- R-SAF-2 and R-SAF-3 still claim a pass with evidence 0 (FM-13, FM-14).

## Rule changes

No requirement target, weight or zero changed this cycle.

1. **model.yaml `barcode_min_ppm` 2.0 -> 2.75** (sim-model-constants). Source: Skurowski et al. 2022,
   https://doi.org/10.3390/s22197230 (PMC9572759): QR recognition near 0 at 1-1.5 px/module, starting at 2, ZBar about
   0.9 at >= 3.5; logistic midpoint derived (grade 0.5). The earlier "zxing-cpp hard floor" rationale was withdrawn by
   the red team. R-AI-4..8 unchanged on both tiers (300 runs, seed 7); per-frame decode at wl4 falls 0.841 -> 0.448
   (LoFi) and 0.612 -> 0.195 (HiFi). Note: the B-14 bench puts the DataMatrix 50% point at 1.89 ppm (zxing-cpp,
   synthetic), so this value is now contested; B-15 decides.
2. **model.yaml evidence grades** (no value change): in_view, voice_latency_s, asr_ok_in_spec, cue_prevention,
   p_notice and barcode_min_ppm are derived (0.5); the other 9 are ASSUMED. Sources: Sprague et al. 2015
   (PMC4507831), Picovoice STT and Rhino benchmarks (GitHub), Lange 2023 thesis, White et al. 2010 (PMC3002832).
   sim_model_grade 0.0 -> 0.20; worth about +2.3 (LoFi) and +1.7 (HiFi).
3. **Simulator rule: coverage once per event** (`assistant/sim/perception.py`). model.yaml defines in_view and
   in_view_display "at the moment of use"; the old code multiplied them into each frame and then took k-of-n, so a LoFi
   label read 0.997 against its 0.85 cap. Committed-design effect (300 runs, seed 7): LoFi R-AI-4 0.886 -> 0.855,
   R-AI-5 0.812 -> 0.742, R-AI-6 0.24 -> 0.19, R-AI-7 2.7 -> 4.79, R-AI-8 0.827 -> 0.771; HiFi 0.947 -> 0.927, 0.921
   -> 0.885, 0.17 -> 0.12, 1.75 -> 2.86, 0.928 -> 0.901. On the rev-1 designs: HiFi score -0.6, claimed -1.2; LoFi
   0. Applied identically to both designs; no constant added or changed.
4. **Latent bug fix:** `p_text_frame` with no text channel returned misread 1.0; now 0.0 (neither design affected).
5. **Reporting only (unscored):** precision at base rates uses clean-step false alarms; the speech threshold is fixed
   at severity 3 for all designs; `*_clean_steps` keys added.
6. **Evidence grading** (`calc/sources.py`, source: CYCLE.md rules 2-3): a cited spec grades min(tag grade, form of
   the record's own src); a cited `.price_usd` grades by its `price_src`; a null cited spec is an error; a bare record
   backing a number grades 0.5; numbers citing text specs are capped at 0.5 and list specs are checked; MEASURED needs
   a log file in the repo; derived-from-ASSUMED grades 0; chain errors are reported; placeholder regex narrowed; tags
   upper-cased. Effect on rev 1: LoFi -0.3, HiFi -2.7.

Integrator rulings (requested by item reports; no target, weight, zero or constant changed):

- **Search-extract prices and specs are UNVERIFIED (0.5) on both tracks.** README.md defines UNVERIFIED as "from a
  secondary source, or a primary source that could not be read"; a value seen only in a search-engine extract is
  that. HiFi already follows it; LoFi's `data/lofi-parts.yaml` and `bom.csv` do not and must be re-tagged next cycle
  (expected honest regression about -1.5 LoFi). `calc.sources` should enforce it (backlog B-21, B-25).
- **R-WER-2 is per battery.** An ORed pair of banks is two batteries ("Runtime per battery"), so HiFi's 2.49 h stands.
- **p_notice stays 0.8** (the upper end of the White 2010 mapping) until the self-check bench measures it; no source
  supports a specific lower value. Its sensitivity is recorded: at 0.70 HiFi R-AI-8 drops about 0.02.
- **asr_ok_in_spec stays derived (0.5):** the HiFi design's limit sits at 0 dB SNR, outside the benchmark's 6-24 dB.

## Issues left

- **LoFi budget:** $11.43 headroom; the worst case over open price conflicts is $1,003.57, which fails the hard
  R-BUD-1 and halves the score. Order-day gate in design.md §5.
- **LoFi enterprise enablement (M27):** a retail G2 A may not expose the enterprise service; fallback Even Hub path
  reopens the no-vendor-cloud kill fact.
- **HiFi acceptance gaps:** evidence 46.2%; BOM grade-1.0 share 22.4%; $300 ASSUMED small parts; the binocular driver
  board is quote-only and its side-by-side input mode is unknown (a mirror-only board fails R-DSP-7 by 1-4°); margin
  $83 (break-even $1,084 for board + small parts).
- **HiFi performance misses:** R-DSP-7 0.504°, head mass 380 g, 2.49 h per battery, T 0.61, R-AI-1 383 ms, R-AI-5 /
  R-AI-8 below target.
- **Simulator flaws found this cycle:** spurious step events are rewarded; step-recogniser latency (15-22 s) is not
  modelled; connected-tool readings have no value range (AM-1 150 lbf·ft credited to a 147.5 lbf·ft wrench);
  out-of-view neighbour reads are not modelled; well / zone / step channels have no coverage factor; misreads are
  treated as independent across frames although the bench measures P(repeat) 0.84.
- **Alert precision at base rates:** ASKs 2.5-2.8%; spoken text / barcode ALERTs 16-42%; zone 3-5%. WL-3 runs at
  5.7 (LoFi) / 5.6 (HiFi) false alarms per hour.
- **Model constants:** 9 of 15 ASSUMED; no constant can reach 1.0 without a MEASURED log.
- **Evidence ceiling on paper:** most retail hosts refuse the sandbox, so prices cap at 0.5; the remaining big
  evidence gains need hardware measurements.
- **Bench lane unreviewed:** B-14 has no recorded red-team pass; its tests are outside the default suite.
- **Safety before wear:** HiFi FM-1 (Z87.1 impact with the head unit installed) and FM-21 (heat and fog); LoFi M12 /
  M26 (protector fit and marking) and site acceptance of the modified protector; Z87.1 impact values unread.

## Next focus

1. **Make LoFi order-safe:** worst-case BOM <= $975 with no CONFLICT price, extract prices re-tagged per the ruling
   (B-21). The hard requirement is the largest single risk to the LoFi score.
2. **HiFi rev 1.1 evidence and BOM pass** (B-22): evidence >= 50%, >= 80% of BOM dollars at 1.0, AR-coated lenses
   for R-DSP-5, and a driver-board quote record (the quote request is a user action).
3. **Simulator honesty part 2** (B-23): remove the step-fp reward, model step latency and tool value ranges, before
   any design tunes against the current flaws.
4. **Bench to model** (B-15): red-team the B-14 bench, then move its fits into model.yaml (grade +0.1, about +1
   per track) and its structural findings (per-class OCR ceiling, correlated frames) into the backlog.
5. **Measurement plan** (B-7) consolidating every bench protocol named this cycle, so that buying the $989 LoFi kit
   turns the largest ASSUMED values into MEASURED ones. Buying it is a user decision.
6. **Requirements audit** (B-4), now unblocked by the verification lanes (R-DSP-5 source, Shibata correction,
   ocr_min_px against the bench, R-AI-6 basis).
