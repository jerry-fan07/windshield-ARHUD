# Cycle 1 item sim-coverage-alert-precision: Simulator honesty, part 1: camera coverage drawn once per event, plus per-channel alert precision and spoken vs glance alert tiers (B-17)

Fixer report, 2026-12-04. Role: engineer. Backlog: B-17. Targets: R-AI-4..8, model.yaml in_view / in_view_display
(per-event semantics), STATE risk 3 (error-detection performance unproven / simulator optimism).

## Summary

Both parts are done and all acceptance points hold after the fixes. 10 new tests pass (7 required + 3 added by the
fixer) and the full suite passes (53).

- **Part 1 (B-17 instrumentation, no headline change).** Every alert carries `evidence["channel"]`.
  `assistant/modality.py` assigns 'speech', 'tone' or 'glance' tiers based on FAA AC 25.1322-1. `sim_<tier>.json`
  gains these blocks: `per_channel`, `asks`, `modality`, `sensitivity`, plus new summary keys. Part 1 draws no
  random numbers. With the final run.py, the 300-run seed-7 output equals `eval/sim_*.json`, and the 20-run seed-3
  summaries equal the HEAD baseline (re-verified by the fixer).
- **Part 2 (simulator rule change).** in_view and in_view_display are now drawn once per event, not once per frame.
  This is an honest regression on the committed designs:
  - LoFi: R-AI-5 0.812 -> 0.742, R-AI-8 0.827 -> 0.771.
  - HiFi: R-AI-5 0.921 -> 0.885, R-AI-8 0.928 -> 0.901.
  - Every credit stays 1.00 and the scores are unchanged (24.1 / 24.8).
  - **On the live rev1 designs at the time of the check, HiFi R-AI-8 is 0.879, below its 0.9 target (credit 0.95).**
    See Checks and Issues left.
- **Fixer changes, the main ones:**
  - **Precision at base rates was biased high.** It now counts false alarms only on clean steps. Corrected values:
    - ASK precision is 0.026 / 0.028 (LoFi / HiFi), not 0.039 / 0.042.
    - Text precision is 0.446 / 0.338, not 0.517 / 0.391.
  - **Spoken + glance FA/h now add up exactly to fa_per_hour.**
  - **The probability-matching variant was mislabelled.** It was called a lower bound, but it applies matching to
    ASKs only. A variant that applies it to every alert now gives the pessimistic end.
  - **One speech threshold for every design.** Removes a lever a design could use to game spoken FA/h.
  - **Corrected disclosures:**
    - modality.py now states that text and barcode ALERTs do not yet earn the speech tier in the simulator.
    - The evidence tags on research F6 are restored.
    - The aseptic tone option is documented, and the AC HUD para 15 is cited.
    - The rule-change text is fixed.

## Files

Only the five owned files and this report changed. No YAML, design, model.yaml, engine, session, trace or procedure
file was touched. `git status` shows `assistant/sim/model.yaml` and other files modified by concurrent items; those
are not this item's.

| File | Change |
|---|---|
| `assistant/sim/perception.py` | (worker, unchanged by fixer) per-event coverage draw; shared label/code draw; misreads need the item in view; 'barcode' tag; no-text-channel misread fix |
| `assistant/sim/run.py` | (worker) channel tagging in run_once, `_Instrument`, per_channel / asks / modality / sensitivity blocks. (fixer) clean-step false-alarm estimator, `*_clean_steps` keys, exact largest-remainder split, `probability_matching_all`, fixed speech threshold, corrected `BASE_RATE_SRC` / `SENSITIVITY_SRC` / docstring |
| `assistant/modality.py` | (worker) `modality()`, channel sets, AC 25.1322-1 basis. (fixer) 6a(2)/6c nuance, para 15 HUD bullet, F6 evidence tags, "Known gap" paragraph, aseptic cost reworded as ASSUMED illustration, tone-tier option with cost, threshold comment |
| `assistant/tests/test_modality.py` | (worker) 3 tests. (fixer) exact-sum assertion, fixed-threshold assertion, `test_split_adds_up_exactly`, `test_base_rate_false_alarms_are_counted_on_clean_steps` |
| `assistant/tests/test_sim_coverage.py` | (worker) 4 tests. (fixer) `test_real_frame_functions_do_not_apply_coverage_again` (uses the real `p_text_frame`; a mutant that multiplies coverage back into the frame fails it) |
| `cycles/c001/sim-coverage-alert-precision.md` | this report |

## Claims

Verdict columns: S = sources lens, E = engineering lens, I = integrity lens; C = confirmed, R = refuted, P = confirmed
with a problem raised, - = not reviewed. Numbers are 300 runs, seed 7, committed designs and model.yaml unless stated.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | Old per-frame coverage gave per-event read probabilities: LoFi label (2 mm at 400 mm) 0.997 vs cap 0.85, LoFi pipette (3.5 mm at 300 mm) 0.913 vs 0.60, HiFi label 0.996, HiFi pipette 0.959. With per-event coverage each equals its cap | derived: HEAD `p_text_frame`, `p_at_least(k=2, n=5/6)`, committed params | C | C | C | none |
| 2 | After Part 1 alone, 20-run seed-3 summaries equal the HEAD baseline (lofi 0.88/0.809/0.171/0.825/0.26/2.69; hifi 0.955/0.926/0.199/0.933/0.18/1.58); by_type, per_procedure and top_false_alarms identical | MEASURED: HEAD run.py vs final run.py, both with HEAD perception.py | C | C | C | re-verified by fixer with the final run.py: equal (True) |
| 3 | After Part 1 alone, 300-run seed-7 output equals `eval/sim_*.json` on every original key and section | MEASURED: dict equality vs eval/sim_*.json | C | C | C | re-verified by fixer with the final run.py: True for both tiers |
| 4 | Part 2 at 300 runs seed 7: LoFi R-AI-4 0.886->0.855, R-AI-5 0.812->0.742, R-AI-6 0.24->0.19, R-AI-7 2.7->4.79, R-AI-8 0.827->0.771; HiFi 0.947->0.927, 0.921->0.885, 0.17->0.12, 1.75->2.86, 0.928->0.901; credits 1.00; scores 24.1 / 24.8 | MEASURED: private ARGLASSES_OUT sim + eval.score, scratch with committed designs | C | C | C | none. Added: on live rev1 designs HiFi R-AI-8 0.879 (row 34) |
| 5 | Part 2 mean deltas over seeds 7-10: LoFi recall -0.030, before-commit -0.075, protected -0.058, asks/h +2.12; HiFi -0.016, -0.033, -0.025, +1.13 | MEASURED: HEAD vs new perception, seeds 7-10 | C | C | C | re-verified by fixer: identical |
| 6 | by_type rows "Part 2 does not touch" (aseptic, wrong_well, timing) move within old-model seed noise | MEASURED: seeds 7-10 | - | P | C | reworded: "rows Part 2 affects only indirectly, through gate and timer timing" (LoFi wrong_well is caught only by gate ASKs, well_alerts false; mean +0.023 over seeds 7-10) |
| 7 | Per-channel precision at base rates: LoFi text 0.517, barcode 0.251, detail 0.768, count 0.724, zone 0.130; HiFi text 0.391, barcode 0.270, detail 0.881, count 0.955, zone 0.633 | `sim_<tier>.json` per_channel (worker estimator) | C | R | C | FIXED: FP now counted on clean steps (see BASE_RATE_SRC). New: LoFi text 0.446, barcode 0.197, detail 0.712, count 0.651, zone 0.111; HiFi text 0.338, barcode 0.210, detail 0.842, count 0.937, zone 0.609, tool 1.0, well 1.0 |
| 8 | Spoken + glance FA/h: LoFi 0.07 + 0.13 (fa 0.19); HiFi 0.05 + 0.06 = 0.12 | `sim_<tier>.json` summary | C | P | P | FIXED: the worker's sums were wrong (0.20, 0.11). Largest-remainder split now gives LoFi 0.07 + 0.12 = 0.19, HiFi 0.05 + 0.07 = 0.12 (raw 0.069 + 0.125, 0.052 + 0.065); test asserts exact equality |
| 9 | ASK precision at base rates 0.039 / 0.042 (sim 0.389 / 0.444) | asks block | C | R | C | FIXED: 0.026 / 0.028 (sim values unchanged) |
| 10 | Sensitivity: probability matching LoFi 0.601/0.592/0.638, HiFi 0.727/0.723/0.758; read as a lower bound | sensitivity block; SENSITIVITY_SRC | R (bound) | P | P | FIXED: ASK-only variant is not a bound. Recomputed with the clean-step ASK precision: LoFi 0.598/0.589/0.636 (compliance 0.0208), HiFi 0.724/0.721/0.756 (0.0224). New `probability_matching_all` (pessimistic end): LoFi 0.307/0.299/0.406, HiFi 0.509/0.506/0.594 |
| 11 | AC 25.1322-1 para 6 (p. 7): warning and caution need two senses; advisories single sense; 6a(2) voice or unique tone | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25.1322-1.pdf p. 7 | P | C | C | FIXED: 6a(2) now quoted in full (master visual alert included) with para 6c (p. 8): unique visual alert information in the primary field of view may replace a master visual alert (fixer re-read p. 8) |
| 12 | AC 6e(1)-(2) (p. 8); App. 2 2.c(3) (p. 26), 2.d(9) and 2.e(2) (p. 27) | same PDF | C | C | C | none |
| 13 | AC 7e (p. 9), 12a (p. 14), 13b (p. 14), 6d(1) (p. 8), 5a (p. 5), 5c(10) (p. 6), 2c | same PDF | C | C | C | none |
| 14 | AC App. 2 para 3 (pp. 27-28): voice for time-critical warnings; second cue still required; reasons 3b, 3e | same PDF | C | C | C | none |
| 15 | Research F6: specificity 0.95 gives PPV 0.14-0.46 at 1-5% priors; spoken interrupts need ~99.5% specificity; speech only for severity >= threshold on a deterministic channel | research/procedural-error-detection-ai.md lines 126-140 | C | C | P | FIXED: modality.py now carries the tags: the table is derived from ASSUMED priors/sensitivity (`#stat-ppv-low-base-rate-alerts`, ASSUMED); the 99.5% target rests on `#stat-wickens-dixon-reliability-crossover` (UNVERIFIED); the tiering rests on the AC, not that figure |
| 16 | Both WL-3 aseptic breach modes are severity 3, commit self_end; zone is vision-only, so a glance cue; no source for an exception | assistant/procedures/wl3_passage.yaml lines 42-43 | P | C | C | FIXED: documented the AC-conformant middle option (unique tone + visual, para 6a(2), 6d(1)) with its cost: zone false tones about 0.08/h LoFi, 0.01/h HiFi (clean-step); not adopted |
| 17 | Bliss, Gilson & Deaton 1995: ~90% of 138 students probability-matched (25/50/75% true alarms) | https://doi.org/10.1080/00140139508925269 (Crossref citation); abstract via search extract of UCF STARS record | C | C | C | SENSITIVITY_SRC now says the abstract was read via a search extract and that the 25-75% range makes use at precisions of 0.03-0.5 an untested extrapolation |
| 18 | Wickens et al. 2009 (45% false ATC alerts, 0.28-0.58, no cry-wolf); Meyer 2001 | https://api.crossref.org/works/10.1177/0018720809344720, https://api.crossref.org/works/10.1518/001872001775870395 | P | C | C | FIXED: Meyer now "partly adjusted their responses to the validity of the warnings but continued to respond to non-valid warnings" |
| 19 | Every procedure error rate is a bare number (ASSUMED); precision_at_base_rates inherits that | assistant/procedures/*.yaml; assistant/procedure.py line 62 | C | C | C | BASE_RATE_SRC says so explicitly |
| 20 | Engine.tick emits only timing CUEs; gate ASKs come from observe() via _start -> _gate | assistant/engine.py | C | C | C | none (resolves worker open question 1) |
| 21 | HEAD `p_text_frame` with no text channel returned misread 1.0; now 0.0; neither design affected | git show HEAD:arglasses/assistant/sim/perception.py | C | C | C | none |
| 22 | Rule-change text: "Coverage is a property of the task and the camera's aim, not a design parameter" | worker draft | R | - | - | FIXED: reworded (coverage is one ASSUMED constant for both designs; physically it depends on camera FOV and mount: LoFi 66 deg, HiFi 70 deg HFOV in the committed params) |
| 23 | Rule-change text: "The old rule rewarded taking more frames ... that advantage is removed" | worker draft | R | - | - | FIXED: "the old rule let extra frames re-draw coverage; that part of the frame advantage is removed, and frames now help only OCR/decode success" |
| 24 | Rule-change text: "The direction is the same over seeds 7-10" | worker draft | - | - | P | FIXED: holds for R-AI-4/5/7/8; R-AI-6 falls only ~0.02 (LoFi) / ~0.03 (HiFi) on the seed mean, LoFi seed 8 unchanged at 0.20 (fixer re-measured: LoFi 0.24/0.20/0.20/0.23 -> 0.19/0.20/0.19/0.20; HiFi 0.17/0.17/0.15/0.14 -> 0.12/0.13/0.14/0.13) |
| 25 | Key finding: spoken OCR/code false alarms "come from assoc_err and misreads" | worker report | - | - | P | FIXED: MEASURED by fixer, seed 7: every unmatched text and barcode ALERT is a NEIGHBOUR ITEM read (LoFi 76/76 text, 18/18 barcode; HiFi 74/74, 17/17); misreads contribute none |
| 26 | Key finding: "ASKs are right about 4% of the time at base rates" | worker report | - | R | - | FIXED: about 2.6-2.8% (0.026 / 0.028) |
| 27 | Followup citation "Masalonis et al. 2013, Rein et al. 2013" | worker followup 8 | P | - | - | FIXED: one paper: Rein, Masalonis, Messina & Willems 2013, Proc. HFES 57:280-284, https://doi.org/10.1177/1541931213571062 (fixer confirmed via api.crossref.org) |
| 28 | "Item B-17 is done" | worker summary | - | P | - | CORRECTED: B-17's acceptance (precision per channel reported; a vision channel cannot raise spoken ALERTs) is met. Its title clause "per-channel specificity in the simulator" is only post-hoc reporting; the remainder is returned as Issues left 5-6 |
| 29 | Clean-step FP estimate matches injection-free runs: ASK FP per run LoFi 13.69 vs 13.94 (seed 7), HiFi 7.41 vs 7.40; seed 11 LoFi 14.27 vs 13.86, HiFi 7.16 vs 7.74; the all-runs count gave 9.06 / 4.91 | MEASURED (fixer): `simulate` with INJECT_P 0 vs the estimator, 300 runs | new | new | new | test `test_base_rate_false_alarms_are_counted_on_clean_steps` guards it (100 runs, seed 13, tolerance 10%) |
| 30 | Clean-step FA/h (error-free work): LoFi 0.24 = 0.09 spoken + 0.15 glance; HiFi 0.15 = 0.07 + 0.08. Before Part 2: LoFi 0.29 = 0.12 + 0.17, HiFi 0.20 = 0.11 + 0.09. Headline fa_per_hour 0.19 / 0.12 (0.24 / 0.17 before) | MEASURED (fixer): summary `*_clean_steps` | new | new | new | none |
| 31 | ASK false prompts per hour of error-free work: LoFi 4.31, HiFi 2.34 (before Part 2: 2.14, 1.19) | MEASURED (fixer): asks.false_per_hour_clean_steps | new | new | new | none |
| 32 | Applying in_view 0.85 (not in_view_display 0.6) to wl4_buffer's balance and pH displays: LoFi recall 0.855->0.858, before-commit 0.742->0.746, protected 0.771->0.773, asks/h 4.79->4.56; HiFi 0.927->0.928, 0.885->0.887, 0.901->0.903 | MEASURED (fixer): scratch copy with `in_view: 0.85` on wl4 weigh1/weigh2/ph | P | - | - | disclosed in the rule-change text; followup to the procedures or model owner |
| 33 | The glance-tier cost (aseptic recall LoFi 0.498->0.402, HiFi 0.863->0.691) uses p_notice as an ASSUMED glance heed rate | sensitivity.glance_alerts_heeded_like_asks; model.yaml p_notice src | P | - | - | FIXED: modality.py and SENSITIVITY_SRC call it an illustration under an ASSUMED rate |
| 34 | Live repo (concurrent rev1 designs and model.yaml): LoFi 0.852/0.728/0.67/4.72/0.758, HiFi 0.92/0.854/0.14/3.83/0.879 (R-AI-8 credit 0.95). With HEAD perception on the same live files: LoFi 0.888/0.814/0.65/2.6/0.829, HiFi 0.945/0.922/0.16/1.72/0.928 | MEASURED (fixer): private ARGLASSES_OUT in repo; scratch copy of the live repo with HEAD perception.py | new | new | new | reported for the integrator (Issues left 7) |

## Rule changes

1. **Simulator: camera coverage applied once per event** (assistant/sim/perception.py). Text for the cycle log:

   > model.yaml defines in_view (0.85) and in_view_display (0.6) as the chance the item or display is in the camera
   > field "at the moment of use". The simulator multiplied them into every frame's OCR or decode probability and then
   > applied k-of-n over frames treated as independent, so coverage was re-drawn on every frame and mostly cancelled:
   > a LoFi 2 mm label at 400 mm read 0.997 of the time against the 0.85 cap, and a pipette window 0.913 against
   > 0.60 (HiFi 0.996 and 0.959).
   >
   > Now there is one in_view draw per object event, shared by a label and its 2D code, and one in_view_display (or
   > value.in_view) draw per display event. k-of-n applies only to frame-level OCR or decode success, and a misread
   > needs the item in view. The per-event draw treats coverage as fully correlated across an event's frames
   > (ASSUMED; the old rule was the opposite extreme). No constant changed value and none was added.
   >
   > Effect at 300 runs, seed 7, committed designs:
   >
   > | Track | R-AI-4 | R-AI-5 | R-AI-6 | R-AI-7 | R-AI-8 |
   > |---|---|---|---|---|---|
   > | LoFi | 0.886 -> 0.855 | 0.812 -> 0.742 | 0.24 -> 0.19 | 2.7 -> 4.79 | 0.827 -> 0.771 |
   > | HiFi | 0.947 -> 0.927 | 0.921 -> 0.885 | 0.17 -> 0.12 | 1.75 -> 2.86 | 0.928 -> 0.901 |
   >
   > R-AI-4, -5, -7 and -8 move the same way at seeds 7-10. R-AI-6 falls only about 0.02 (LoFi) and 0.03 (HiFi) on
   > the seed mean, and LoFi seed 8 is unchanged. It falls because every text and barcode false alarm is a NEIGHBOUR
   > ITEM read from assoc_err (0.03 per confirmed read, ASSUMED), which now applies to 0.85 / 0.60 of events instead
   > of about 1.0. Reading a neighbour while the item in hand is out of view is not modelled, so this part of the fall
   > is optimistic.
   >
   > in_view_display is defined for handheld displays but is also applied to the fixed bench displays of wl4_buffer
   > (balance, pH meter). Treating those at in_view 0.85 changes R-AI-4/5/8 by at most +0.004.
   >
   > No credit changes on the committed designs, but margins are thinner (HiFi R-AI-8 0.901 against 0.9). On the live
   > rev1 designs at the time of the check, HiFi R-AI-8 is 0.879 with the new rule against 0.928 with the old one.
   > HiFi rev1 dropped the connected pipette, so its pipette volumes are now camera reads under in_view_display.
   >
   > This is an honest regression. Why it favours neither design:
   > - One rule is applied identically to every camera read of both designs.
   > - Coverage is held as one ASSUMED constant for both designs. Physically it depends on the world camera's field of
   >   view and mount (66 deg HFOV LoFi, 70 deg HiFi in the committed params), which neither design is credited for,
   >   and applying the same constant to both favours neither.
   > - The old rule let extra frames re-draw coverage (HiFi n=6 vs LoFi n=5). That part of the frame advantage is
   >   removed, and frames now help only OCR/decode success.
   > - LoFi drops more because it reads every value by OCR, while the committed HiFi read pipette, torque and mass
   >   from connected tools, which never depended on coverage.

2. **Latent-bug fix, same file:** with no text channel, `p_text_frame` returned misread 1.0 (spurious 'text'
   misreads half the time). It now returns 0.0. Neither design is affected.
3. **Reporting only (no scored metric changes):**
   - `precision_at_base_rates` counts false alarms on clean steps.
   - The speech threshold is `modality.SPEAK_MIN_SEVERITY = 3` for every design, not a design key; neither design
     set one.
   - The new `*_clean_steps` keys and `sensitivity.probability_matching_all` are reported. None of these feed the
     scorer.
   - Any future scored use of spoken FA/h must keep the speech threshold fixed across designs.

No requirement target, weight or zero changed. No model.yaml constant changed.

## Fixes made

1. **The precision_at_base_rates bias.** False alarms are now counted on clean steps (E problem 1, the refuted row 7
   and row 9).
   - `_Instrument.add` counts, for each step, the runs with nothing injected on that step and their duration. It
     also counts the unmatched ALERTs (by channel and by tier) and ASKs on such steps.
   - FP per run = the sum over steps of the per-clean-step-run rate. `fp_per_run_injected_runs` keeps the old value
     for transparency.
   - Validated against injection-free runs (claim 29) and guarded by a new test.
   - No random numbers are drawn, so Part 1 invariance holds (re-verified).
2. **Error-free false-alarm rates** (E problem 3). New keys:
   - summary: `fa_per_hour_clean_steps`, `spoken_fa_per_hour_clean_steps`, `glance_fa_per_hour_clean_steps`;
   - `per_channel.*.fa_per_hour_clean_steps`, `asks.false_per_hour_clean_steps`;
   - `modality.false_alarms_per_hour_clean_steps` and `clean_hours_per_run`.
   The hours are those of clean step-runs.
3. **Spoken + glance = fa_per_hour exactly** (acceptance 2; E problem 2, I problem 1). A largest-remainder `_split`
   is used for both the headline pair and the clean-step pair. Each part stays within 0.01 of its raw value. The
   test asserts `round(spoken + glance, 2) == fa_per_hour`, and a new unit test checks `_split`.
4. **The probability-matching "lower bound"** (S refuted row 10, S problem 1, I problem 4).
   - SENSITIVITY_SRC now says the ASK-only variant is not a bound.
   - New `probability_matching_all` heeds each ALERT at its channel's precision_at_base_rates and each ASK at
     p_notice x ASK precision, with timing CUEs at 1.0. It is the pessimistic end.
   - The Bliss 25-75% range and the extrapolation are stated in the output file.
   - The candidate kinds now carry the channel.
5. **Meyer 2001 summary corrected** (S problem 5).
6. **modality.py "Known gap" paragraph** (S problem 2, E problem 4). Text and barcode precision at base rates is
   0.446 / 0.338 and 0.197 / 0.210, below F6's 3-in-4 bar. All of their false alarms are assoc_err NEIGHBOUR ITEM
   reads. The speech tier for those channels must be revisited.
7. **F6 evidence tags restored in modality.py** (I problem 3).
8. **Aseptic cost** reworded as an illustration under an ASSUMED glance heed rate (S problem 6). The tone-plus-visual
   option is documented with its cost (S problem 7).
9. **AC para 15 (HUDs, pp. 17-18)** cited: alerts must not obstruct the outside view (15b), and monochrome coding is
   by shape, location and flashing (15e) (S problem 8). The fixer re-read pp. 17-18. The 6a(2) master-visual nuance
   and para 6c (p. 8) were added (S row 11 nit).
10. **Speech threshold fixed across designs** (E problem 6, I problem 6). `simulate` uses `SPEAK_MIN_SEVERITY`. The
    docstrings say why, and a test asserts it.
11. **New test with the real frame function** (E problem 5). It fails on a mutant that multiplies IN_VIEW back into
    `p_text_frame` (checked).
12. **Report text corrected:**
    - the rule-change wording (S rows 22-23, I row 24, E row 6);
    - the false-alarm cause (row 25);
    - ASK precision of about 2.6-2.8% (row 26);
    - the Rein et al. citation (row 27);
    - the B-17 status (row 28).
13. **BASE_RATE_SRC** now states the estimator, its residual bias, and why coincidental compatible matches count as
    true (I problem 5).

## Rejected review points

- **I problem 1, fix "emit 3 dp and tighten the test to <= 0.006".** Rejected in favour of E problem 2's exact split.
  3-dp parts still do not add up to the 2-dp fa_per_hour (0.069 + 0.125 = 0.194 vs 0.19), so the acceptance point
  "spoken + glance = fa_per_hour" would stay false. The 3-dp values remain in `modality.false_alarms_per_hour`.
- **I problem 5 (a) and E problem 1's optional step "subtract coincidental matches from TP_e".** Rejected as a bias.
  Precision here is P(an error of that type is present on that step | alert). An ALERT of a compatible type on a step
  that really has that error points the wearer at a real error, whatever made it fire. An ASK on an erroneous step is
  exactly the intended true prompt. Subtracting such matches would understate precision. Reason recorded in
  BASE_RATE_SRC. Only part (b), false alarms counted in error-rich runs, was a real bias, and it is fixed.
- **I problem 4, wording "pessimistic extrapolation (lower bound)".** Partly rejected. The S lens shows the ASK-only
  variant is not a lower bound, so "lower bound" was removed entirely. The pessimistic end is now
  `probability_matching_all`, and it is called an extrapolation, not a bound.
- **E problem 3, hours per run = tot_hours / runs.** Modified rather than adopted. Injected runs contain 1.4x timing
  overruns and 0.5 s omitted steps, so their mean length (3.09 h per run of all 8 procedures) is not the length of
  error-free work. Clean step-run durations give 3.17-3.18 h, so the clean rates are slightly lower than with
  tot_hours / runs.
- **S problem 6 (fixed bench displays) "not fixable inside the item files".** Agreed. A different in_view for fixed
  displays would be a new model rule with no source. It is disclosed (claim 32) and returned as Issues left 2.
- No other point was rejected. Every refuted claim was re-checked by the fixer and held.

## Checks

| Check | Result |
|---|---|
| Scratch copy `/tmp/claude-0/s/889169790501/scratchpad/fix/{new,p1,head}`: designs/*/params.yaml, designs/*/bom.csv, assistant/sim/model.yaml restored with `git show HEAD:` | done; model.yaml diff vs HEAD empty |
| 20-run seed-3, HEAD run.py+perception vs final run.py + HEAD perception (Part 1 only) | identical summaries, by_type, per_procedure, top_false_alarms (True); lofi 0.88/0.809/0.171/0.825/0.26/2.69, hifi 0.955/0.926/0.199/0.933/0.18/1.58 |
| 300-run seed-7, final run.py + HEAD perception vs eval/sim_*.json | original summary keys, by_type, per_procedure, top_false_alarms equal (True, both tiers) |
| Private sim + score, Part 1 only (scratch p1): `ARGLASSES_OUT=$(mktemp -d) python3 -m assistant.sim.run --runs 300 && python3 -m eval.score --quiet` | LoFi R-AI-4/5/6/7/8 0.886 / 0.812 / 0.24 / 2.7 / 0.827; HiFi 0.947 / 0.921 / 0.17 / 1.75 / 0.928; scores 24.1 (claimed 96.3) / 24.8 (claimed 99.3) |
| Same, Part 2 (scratch new) | LoFi 0.855 / 0.742 / 0.19 / 4.79 / 0.771; HiFi 0.927 / 0.885 / 0.12 / 2.86 / 0.901; all credits 1.00; scores 24.1 / 24.8 |
| Seeds 7-10, HEAD vs new perception, 300 runs | see claims 5, 24; HiFi R-AI-8 after Part 2 0.901 / 0.910 / 0.908 / 0.906 |
| Injection-free runs (INJECT_P 0) vs clean-step estimator, seeds 7 and 11 | claim 29; FA/h injection-free LoFi 0.26 / 0.23, HiFi 0.16 / 0.19 vs clean-step 0.24 / 0.25, 0.15 / 0.17 |
| Mutation: `p_text_frame` returning `p * IN_VIEW` | `test_real_frame_functions_do_not_apply_coverage_again` FAILS (as intended) |
| `python3 -m pytest -q assistant/tests/test_modality.py assistant/tests/test_sim_coverage.py` | 10 passed in 4.8 s (< 20 s) |
| `python3 -m pytest -q` in the repo after install | 53 passed in 10.9 s; test_sim.py, test_session.py, test_out_dir.py unchanged and green |
| `python3 -m calc.sources` in the repo | 0 source errors; 452 data records |
| YAML validation | no YAML written |
| Repo private run on live files (concurrent rev1 designs, model.yaml by sim-model-constants): `ARGLASSES_OUT=$(mktemp -d) python3 -m assistant.sim.run --runs 300 && python3 -m eval.score --quiet` | LoFi rev1 67.7 (claimed 94.8): R-AI-4 0.852, R-AI-5 0.728, R-AI-6 0.67, R-AI-7 4.72, R-AI-8 0.758 (credits 1.00). HiFi rev1 63.7 (claimed 96.1): 0.92, 0.854, 0.14, 3.83, R-AI-8 0.879 (credit 0.95) |
| Attribution on live files (HEAD perception.py in a scratch copy of the live repo) | LoFi 0.888 / 0.814 / 0.829 (fa 0.65, asks 2.6); HiFi 0.945 / 0.922 / 0.928 (fa 0.16, asks 1.72) |
| eval/ untouched | sim_*.json and scorecard.md timestamps unchanged (09:07-09:16) |
| Install | repo copies confirmed unchanged since the start (cmp, mtimes 10:21-10:22) before each file was copied to a temp file and moved into place |

### Before / after tables (committed designs, 300 runs, seed 7)

**Summary**

| | LoFi before (Part 1) | LoFi after (Part 2) | HiFi before | HiFi after |
|---|---|---|---|---|
| recall (R-AI-4) | 0.886 | 0.855 | 0.947 | 0.927 |
| caught before commit (R-AI-5) | 0.812 | 0.742 | 0.921 | 0.885 |
| prevented | 0.164 | 0.166 | 0.199 | 0.199 |
| protected (R-AI-8) | 0.827 | 0.771 | 0.928 | 0.901 |
| fa_per_hour (R-AI-6) | 0.24 | 0.19 | 0.17 | 0.12 |
| spoken + glance FA/h | 0.09 + 0.15 | 0.07 + 0.12 | 0.09 + 0.08 | 0.05 + 0.07 |
| fa_per_hour_clean_steps (spoken + glance) | 0.29 (0.12 + 0.17) | 0.24 (0.09 + 0.15) | 0.20 (0.11 + 0.09) | 0.15 (0.07 + 0.08) |
| asks_per_hour (R-AI-7) | 2.7 | 4.79 | 1.75 | 2.86 |
| ASK precision sim / at base rates | 0.45 / 0.034 | 0.389 / 0.026 | 0.523 / 0.039 | 0.444 / 0.028 |

**by_type recall / before-commit** (unchanged from the worker; all three lenses confirmed them)

| type | LoFi before | LoFi after | HiFi before | HiFi after |
|---|---|---|---|---|
| wrong_object | 0.999 / 0.997 | 0.955 / 0.903 | 1.0 / 1.0 | 0.955 / 0.893 |
| wrong_value | 0.960 / 0.922 | 0.891 / 0.719 | 0.999 / 0.995 | 0.973 / 0.957 |
| aseptic | 0.516 | 0.498 | 0.826 | 0.863 |
| count | 0.964 / 0.912 | 0.959 / 0.924 | 0.958 / 0.939 | 0.974 / 0.965 |
| detail | 0.920 / 0.804 | 0.908 / 0.797 | 0.947 / 0.899 | 0.930 / 0.873 |
| omission | 0.724 / 0.502 | 0.713 / 0.508 | 0.789 / 0.698 | 0.773 / 0.703 |
| timing | 1.0 / 0.796 | 1.0 / 0.811 | 1.0 / 0.886 | 1.0 / 0.898 |
| wrong_well | 0.442 / 0.327 | 0.490 / 0.359 | 1.0 | 1.0 |

Aseptic, timing and wrong_well are affected by Part 2 only indirectly, through gate and timer timing, and move within
the old model's seed range (LoFi aseptic 0.495-0.557, wrong_well 0.428-0.494; HiFi aseptic 0.825-0.872 over seeds
7-10).

**Per-channel ALERT precision after Part 2.** Precision at base rates uses the clean-step estimator; the procedure
rates are ASSUMED.

| Tier | Channel | alerts | true | false | precision sim | precision at base rates | FP/run clean | FP/run all runs | FA/h | FA/h clean | spoken |
|---|---|---|---|---|---|---|---|---|---|---|---|
| LoFi | text | 1452 | 1376 | 76 | 0.948 | 0.446 | 0.336 | 0.253 | 0.082 | 0.106 | 862 |
| LoFi | barcode | 174 | 156 | 18 | 0.897 | 0.197 | 0.082 | 0.060 | 0.019 | 0.026 | 174 |
| LoFi | detail | 512 | 497 | 15 | 0.971 | 0.712 | 0.067 | 0.050 | 0.016 | 0.021 | 0 |
| LoFi | count | 320 | 312 | 8 | 0.975 | 0.651 | 0.037 | 0.027 | 0.009 | 0.012 | 0 |
| LoFi | zone | 162 | 99 | 63 | 0.611 | 0.111 | 0.253 | 0.210 | 0.068 | 0.080 | 0 |
| HiFi | tool | 724 | 724 | 0 | 1.0 | 1.0 | 0 | 0 | 0 | 0 | 394 |
| HiFi | text | 977 | 903 | 74 | 0.924 | 0.338 | 0.311 | 0.247 | 0.080 | 0.098 | 610 |
| HiFi | barcode | 153 | 136 | 17 | 0.889 | 0.210 | 0.079 | 0.057 | 0.018 | 0.025 | 153 |
| HiFi | detail | 568 | 561 | 7 | 0.988 | 0.842 | 0.032 | 0.023 | 0.008 | 0.010 | 0 |
| HiFi | count | 293 | 292 | 1 | 0.997 | 0.937 | 0.005 | 0.003 | 0.001 | 0.001 | 0 |
| HiFi | well | 179 | 179 | 0 | 1.0 | 1.0 | 0 | 0 | 0 | 0 | 0 |
| HiFi | zone | 155 | 146 | 9 | 0.942 | 0.609 | 0.033 | 0.030 | 0.010 | 0.010 | 0 |

Before Part 2, with the same estimator (precision sim / at base rates):

- LoFi:

  | Channel | Alerts | Precision sim / at base rates |
  |---|---|---|
  | text | 2099 | 0.938 / 0.412 |
  | detail | | 0.958 / 0.618 |
  | count | | 0.981 / 0.710 |
  | zone | | 0.616 / 0.123 |

- HiFi:

  | Channel | Precision sim / at base rates |
  |---|---|
  | text | 0.911 / 0.304 |
  | detail | 0.984 / 0.823 |
  | count | 0.990 / 0.822 |
  | zone | 0.923 / 0.476 |
  | tool, well | 1.0 / 1.0 |

The old perception had no 'barcode' tag; every code read was tagged text.

**Sensitivity after Part 2** (recall / before-commit / protected; exact expectations, no RNG)

| Variant | LoFi | HiFi |
|---|---|---|
| current_rule (optimistic end; analytic twin of the headline) | 0.858 / 0.743 / 0.773 | 0.927 / 0.887 / 0.904 |
| ask_probability_matching (ASK compliance 0.0208 / 0.0224; ALERTs at 1.0; not a bound) | 0.598 / 0.589 / 0.636; omission recall 0.019 | 0.724 / 0.721 / 0.756; omission 0.022 |
| probability_matching_all (pessimistic end; ALERTs at channel precision) | 0.307 / 0.299 / 0.406; aseptic 0.058 | 0.509 / 0.506 / 0.594; aseptic 0.526 |
| glance_alerts_heeded_like_asks (illustration, ASSUMED glance heed = p_notice) | 0.801 / 0.685 / 0.725; aseptic 0.498 -> 0.402 | 0.850 / 0.809 / 0.842; aseptic 0.863 -> 0.691 |

**Draft ASK-compliance rule for the analyst (corrected).** Report alert compliance as a range, not as a bound.

- **Optimistic end (today's headline):**
  - every ALERT is heeded, and an ASK is heeded with p_notice;
  - supported by Wickens et al. 2009, who found no cry-wolf effect at 45% false ATC alerts;
  - supported by Meyer 2001: participants partly adjusted to warning validity but kept responding to non-valid
    warnings.
- **Pessimistic end: `sensitivity.probability_matching_all`** (Bliss et al. 1995 probability matching):
  - applied to every ALERT and every ASK, it gives LoFi 0.307 / 0.299 / 0.406 and HiFi 0.509 / 0.506 / 0.594;
  - it is an untested extrapolation: Bliss tested 25-75% true alarms, while these precisions are 0.03 for ASKs and
    0.11-0.45 for most LoFi channels.
- **Moving the headline:** move it inside the range only on a measured compliance at low precision in hands-busy
  work, and list the move as a Rule change with before/after R-AI-4..8 for both tiers.

## Issues left

1. **Text and barcode ALERTs are spoken but wrong more often than right.** Owner: engineer + analyst.
   - Precision at base rates is 0.20-0.45 (claim 7). Every false alarm comes from assoc_err 0.03 (ASSUMED).
   - Acceptance: either (a) a measured assoc_err in model.yaml (the src already names the rack experiment) is
     reported, or (b) modality speaks a deterministic channel only when its precision_at_base_rates is >= 0.75 or a
     lookalike check passes.
   - Report spoken_fa_per_hour_clean_steps before and after for both tiers.
2. **in_view_display is applied to fixed bench displays** (wl4_buffer balance, pH meter). Owner: procedures or
   model.yaml.
   - Fix: add `value.in_view` with an ASSUMED or measured src on wl4 weigh1/weigh2/ph, or add a model.yaml
     `in_view_fixed_display` key with a src.
   - Acceptance: R-AI-4/5/8 before and after for both tiers (expected <= +0.004 at 0.85, claim 32), listed under
     Rule changes.
3. **An out-of-view neighbour read is not modelled, so the R-AI-6 fall is optimistic.** Owner: engineer.
   - Fix: when the in_view draw fails, emit a NEIGHBOUR ITEM read with probability assoc_err (or a sourced
     equivalent).
   - Acceptance: a test of the rate, plus R-AI-6 and per_channel.text before and after for both tiers.
4. **The well, zone and step channels have no coverage factor** (HiFi wrong_well recall 1.0). Owner: engineer +
   analyst.
   - Acceptance: either in_view is applied per event to these channels, or a data record shows that the design
     values (sigma_mm, recall) already include coverage.
   - Report by_type before and after.
5. **B-17 remainder: per-channel specificity inside perception.** Owner: engineer + researcher.
   - Today detail/count reads return ground truth when seen, and the false-positive rate is fixed.
   - Acceptance: sensitivity and specificity per channel from a sourced data record are used by perception.
     per_channel.detail/count precision is reported before and after, and a test covers a missed defect.
6. **R-AI-6 basis.** Owner: analyst.
   - The headline fa_per_hour is measured in error-rich runs. Clean-step rates are 0.24 / 0.15 against the
     headline 0.19 / 0.12.
   - Acceptance: a Rule-changes entry that moves R-AI-6 to `fa_per_hour_clean_steps` (or keeps it, with reasons),
     with before and after for both tiers.
7. **HiFi R-AI-8 margin.** Owner: integrator and the HiFi designer.
   - On committed designs it is 0.901 (seeds 7-10: 0.901-0.910).
   - On the live rev1 design it is 0.879, which misses the 0.9 target (credit 0.95). The cause is the per-event
     coverage rule plus rev1 dropping the connected pipette (tool ALERTs 344 vs 724).
   - Acceptance: the integrator's eval run reports R-AI-8 for HiFi rev1, and the cycle log attributes the drop
     (old perception gives 0.928 on the same files).
8. **ASK compliance rule.** Owner: analyst. Acceptance: a Rules-changes decision on the range above, with before and
   after for both tiers.
9. **ASKs are right about 2.6-2.8% of the time at base rates**, and there are 4.31 / 2.34 false prompts per hour of
   error-free work. Owner: engineer, engine policy.
   - Acceptance: test ask_min_severity 3, or ask only on contradicting evidence. Report asks_per_hour,
     ask_precision_at_base_rates and recall/before-commit before and after for both tiers, with the recall cost
     stated.
10. **Glance-ALERT heed rate.** Owner: analyst.
    - Acceptance: a model.yaml key with a source for noticing a head-locked glance cue during hands-busy work.
      run.py applies it to glance ALERTs in the headline, and the change is listed under Rule changes.

## Follow-ups

- **Lookalike OCR confusion** (engineer).
  - Model character-level confusion between an expected label and the procedure's lookalike (e.g. GAPDH-F vs
    GAPDH-R), with a probability from edit distance and the B-14 bench confusion results.
  - Acceptance: a test shows a one-character lookalike is confirmed as the expected label at the bench-derived
    rate, and the per_channel.text precision change is reported for both tiers.
- **Semantic accuracy of detail and count reads** (engineer + researcher). Same as Issues left 5.
- **Move hidden literals into model.yaml** (analyst + engineer).
  - Literals: misread slope 0.02, moving_ok 0.2, misread emission 0.5, sigmoid widths 0.4 (barcode; model.yaml
    barcode_min_ppm note already sources it) and 3.0 (detail/count), latency jitter 0.8-1.25, bogus multipliers
    [0.1, 10, 0.5, 2], default module_mm 0.3, and commit_grace in trace.py.
  - Acceptance: each becomes a {v, src} key read by the code, and the 300-run seed-7 summaries are unchanged.
- **Print channel and modality in `session --replay`** (engineer).
  - Share run_once's `_tag` in assistant/session.py, and print evidence.channel plus modality() for each alert.
  - Acceptance: test_session checks that a replayed wrong_value tool ALERT prints 'tool' and 'speech', and the
    existing replay test stays green.
- **Re-tag the 0.70 crossover** (researcher), in `data/procedural-error-detection-ai.yaml#stat-wickens-dixon-reliability-crossover`
  and in research F6.
  - The 0.70 crossover is overall percent correct, not alert precision (PPV): Rein, Masalonis, Messina & Willems
    2013, "Meta-analysis of the Effect of Imperfect Alert Automation on System Performance", Proc. HFES 57:280-284,
    https://doi.org/10.1177/1541931213571062 (citation confirmed via api.crossref.org; content per the worker's
    scout 2).
  - Acceptance: the record's notes and the F6 sentence "alerts are right less than about 70%" are corrected, and
    calc.sources reports 0 errors.
- **Tone tier for aseptic breach** (engineer + analyst). Evaluate the AC-conformant unique tone plus visual cue for
  zone ALERTs. Acceptance: modality option implemented behind the fixed threshold rule, with false tones per hour
  (clean-step) and the glance-heed sensitivity for aseptic reported for both tiers.

## Open questions

- Is there a study of compliance at very low alert precision where the alarm is cheap to cross-check? Manzey et al.
  2014 on cross-checking is unread; it needs www.tandfonline.com, which the proxy refuses.
- EASA AMC 25.1322 (CS-25) was not checked against AC 25.1322-1. www.easa.europa.eu is allowed and could confirm the
  warning/caution/advisory two-sense split.
- Residual bias of the clean-step estimator: an injection on another step (swapped order, omitted step) can shift a
  clean step's false-alarm rate. Agreement with injection-free runs is within seed noise (claim 29). An exact figure
  would need separate injection-free runs, at double the simulation cost.
- The per-event coverage draw assumes coverage is fully correlated across an event's frames. The truth lies between
  that and the old per-frame independence. The measurement named in model.yaml in_view would settle it if it logs
  the field membership per frame, not per pick.
- `p_text_frame` lost its `in_view` parameter (coverage now lives in observe). No code calls it outside
  perception.py; bench/run_bench.py names it only in description strings, which remain accurate.
