# Cycle 2 item seeded-error-pilot-protocol: Seeded-error pilot protocol that turns R-AI-4..8 into MEASURED rows: seeding methods, truth capture, sample sizes and analysis

Fixer report, 2026-12-04 (side lane, researcher). Owned files: `research/pilot-protocol.md`, `data/pilot-protocol.yaml`.

## Summary

The worker's protocol held up on every statistic the three lenses recomputed. The red team found 11 refuted verdicts and 37 problems (some repeated across lenses), and the fixer checked each one. Five were real design flaws, now fixed:

- **Conversion counted twice.** Arm A presented embedded seeds at the paper-arm conversion c = 0.5, which ignores the assistant's own prevention. The plan therefore fell short of 246 converted seeds. It now presents 414 seeds at c_A = 0.35 (ASSUMED) with 46 participants (24 wet lab, 22 aircraft) and has n_eff 171.
- **Wizard-of-Oz ASKs contaminated arm B.** They contaminated the cue_prevention control arm, and the person told to trigger them was blind to the seeds. They now run in a separate block after the A/B runs, triggered by a new remote wizard.
- **Wrong cue_prevention estimand.** The pilot measured the marginal value, but the simulator applies the constant only to cued errors. It is now conditional on a timely cue, as in `run.py` line 165.
- **Truth leaked to the wearer or the assistant.** NOT SERVICEABLE marks went only on seeded parts, scripted cards were read in the head camera's view, and cap codes could not be read at 1080p anyway. Now every part is marked the same way, cards are read before the run, and tube truth comes from rack slot plus tube mass, with AprilTags (which zxing-cpp does not decode) on larger items.
- **Scoring and safety gaps.** Self-corrections were censored in the assistant's favour, an alert on an averted seed counted as a false alarm, and a measured row could be credited on a subset of procedures. Phase 3 also had no HiFi safety gate.

Two FAA documents the note cited are cancelled: Order 8900.2C and AC 21-38. The private simulator run of today's tree changes the headline: if the simulator is right, R-AI-8 LoFi (0.725) would need 2,104 converted seeds, so no pilot of this size can show it ≥ 0.70, and R-AI-4 (0.819) has power 0.70.

Checks:
- `calc.sources`: 0 errors.
- YAML: loads (26 records).
- pytest: 314 passed.

This item changes no score: no design, simulator or model file was touched.

## Files

- `research/pilot-protocol.md`: edited throughout. Changed sections:
  - Summary;
  - 1, 2.1-2.4;
  - 3 (Gate 0, Gate 0-HiFi, WL, BSC, AMT);
  - 4 (rules, 18 rows, allocation);
  - 5.1, 5.3, 5.4, 5.5;
  - 6.1, 6.2, 6.4, 6.5, 6.6;
  - 7.1-7.5;
  - 8, Implications, Open questions, Sources 7, 8, 19, 21-27.
- `data/pilot-protocol.yaml`: now 26 records (2 added). Changed:
  - the header;
  - 13 records edited;
  - 2 records added: `pilot-reg-29cfr-1910-1200-f9-labels` and `pilot-reg-ac-147-3b-no-runup`.
- `cycles/c002/seeded-error-pilot-protocol.md`: this report.

Note: the orchestrator's WIP snapshot commit `ea35d68` (2026-12-05 00:02 UTC) caught most of these edits mid-pass. The working tree holds the final version.

## Claims

Verdicts are given as S / E / I, for the sources, engineering and integrity lenses: c = confirmed, R = refuted, u = unverifiable.

| # | Claim (worker) | Source | Verdict S / E / I | Fix |
|---|---|---|---|---|
| 1 | The truth line has the keys type, error, step, t, deadline and error_type. The jsonl.py docstring (line 7) omits step and error_type. | `assistant/perception/jsonl.py` lines 7 and 31-35; a session export | c / c / c | none (docstring follow-up) |
| 2 | LoFi R-AI-4 needs 117 errors (pass ≥ 96, α 0.045, power 0.847); 153 at power 0.90; two-sided 142; Wilson 106; Jeffreys 105 | computed, exact CP | c / c / c | `alpha_one_sided` re-tagged ASSUMED (see 21) |
| 3 | LoFi R-AI-5 needs 157 and governs. R-AI-8 needs 130, or 252 at 0.773, with power 0.67 at the plan's n | computed | c / R / c | Power stated at the new n_eff of 171: **0.69**. The saw-tooth range 0.62-0.72 over n 164-189 is now stated. Cycle-2 rows added: R-AI-8 needs 2,104 at 0.725 (power 0.17); R-AI-4 needs 247 at 0.819 (power 0.70). |
| 4 | HiFi needs 203, 126 and 203; simulated values are below target | computed; `eval/scorecard.md` | c / c / c | 2026-12-04 values added (0.848 / 0.774 / 0.798, still below target) |
| 5 | Per-class: LoFi 197 (172 over 4 classes), HiFi 348 (308); 1,576 for a confirmatory per-class claim | computed | c / c / c | Bland & Altman citation confirmed (PubMed efetch); HiFi Bonferroni-4 (308) added to the YAML |
| 6 | R-AI-6 LoFi 11.0 h (16.5 h at κ 0.5), HiFi 21.9 h; R-AI-7 2.1 h and 4.2 h | computed, Garwood | c / c / c | κ row corrected to 0.91/h: 13.4 h, 1.4/h: 54.9 h, 1.5/h: 82.4 h. Implications now read "≤ 1.4/h at κ 0.5". Cycle-2 rates added. |
| 7 | DE = 1 + (m−1)ρ; typical ρ 0.01-0.02; plan ρ 0.10, m 5.6, DE 1.46, 230 errors; holds while ρ ≤ 0.12 | Killip 2004 (PMC1466680) | c / c / c | `rho_typical_human` renamed `rho_typical_cluster_trials` with its context. The plan is re-derived: m 5.35, DE 1.435, n_eff 171, holds while ρ ≤ 0.13. The k = 3 remedy holds only while ρ ≤ 0.19, otherwise add participants. |
| 8 | LoFi plan: 246 converted (330 presented), 22 + 22 participants, 69.9 h in arm A, 26.2 h in arm B | computed | c / R / R | Re-derived: 414 presented at c_A 0.35, 24 + 22 participants, 71.7 h in arm A (62.7 h as run), 28.0 h in arm B, 13.8 h in the Wizard-of-Oz block. HiFi: 609 presented, 36 + 33 participants, 107.6 h. |
| 9 | Paper arm: 150 / 49 / 18 runs per arm; 22 runs detect RR ≤ 0.27 | Tang eq 7 | c / c / c | 49 → 50 (rounded up). Detectable RR is now given at the plan's 24 runs: 0.31 (0.24 at κ 0.5). |
| 10 | cue_prevention A/B: 112 per arm, MDE 0.37, CI 0.04-0.49 | computed | c / c / c | The estimand is now the cue-conditional one. 168 per arm (102 cued). MDE 0.38 for the constant, 0.30 marginal. CI 0.03-0.50. |
| 11 | p_notice: about 56 asked seeds, Wilson ±0.10; 96 seeds for ±0.08 | computed | c / c / c | 96 → **97**. The block now gives 58 asked seeds. |
| 12 | White 2010 correction: 54/60, pooled 118/140 = 0.843 | PMC3252590 | c / c / c | none |
| 13 | Westbrook 2026 figures | Crossref abstract | c / c / c | none |
| 14 | Lange truth-capture figures | thesis PDF | c / c / c | none |
| 15 | 147.13(a) does not require airworthy equipment | eCFR | c / c / c | none |
| 16 | AC 147-3C 2.6.1 calls for a hazard evaluation | FAA PDF p.22 | c / u / c | none |
| 17 | Order 8900.2C Fig 6-17 lists fault mock-ups | FAA PDF | **R** / u / c (page fix) | `availability: discontinued`. Cancellation 2025-03-10 noted (FAA page read). Page refs corrected: p.92, p.95, p.96. The note cites it as historical practice only. |
| 18 | AC 21-38 5b: parts "must" be marked NOT SERVICEABLE | FAA PDF p.3 | **R** / u / c | `availability: discontinued`. The text says "should" and its scope is unsalvageable parts; the AC is listed as cancelled (FAA page read). Used as good practice only, with one marking on every part. |
| 19 | 29 CFR 1910.1450(h)(1)(i) on labels | eCFR | c / c / c | 1910.1450 covers laboratories only, so a HazCom 1910.1200(f)(9) record was added for the shop (read) |
| 20 | Non-binding futility does not inflate α | FDA 78495 p.16 | c / u / c | none |
| 21 | One-sided 0.05 is "the FDA performance-goal form" | FDA 87363 p.33 | **R** / – / c (quote) | The guidance names no level. `alpha_one_sided` is now ASSUMED (a program choice) and the 6.1 wording is fixed. |
| 22 | Seeed 27 W supply $12.00 | Seeed page (WebFetch) | c / u / c | none |
| 23 | Capture hardware $435.20; LoFi kit $988.57 | data records | **R** / c / c | The kit is $941.32 at rev 1.1 (`designs/lofi/bom.csv` summed today; worst case $970.15). The capture nodes now use the Pi 5 2 GB, so their hardware is $330.20, or $338.18 at the US Camera Module 3 Wide price ($38.99, out of stock). |
| 24 | Model grade 0.30 → 0.60; LoFi 66.6 → 70.1 | computed read-only | c / c / c | Reported as a delta: +3.5 (65.8 → 69.3 on today's run) |
| 25 | HiFi 59.1 → 61.6 | computed | **R** / c (stale) / c (transfer problem) | Only the camera-independent constants transfer, giving model grade 0.43 and **+1.0 HiFi** (60.5 → 61.5). The shared `sim_model_grade` is flagged to the analyst. |
| 26 | WL-3 5.71 FA/h in the LoFi simulation | `eval/sim_lofi.json` | c / c / c | Added 5.67/h from today's run, about half of all simulated LoFi false alarms |
| 27 | Simulator timing error lasts 1.4 × max_s; deadline = start + commit_grace | `assistant/sim/trace.py` | c / c / c | none |
| 28 | (note text) "Detail and omission are the other preventable types" | `assistant/sim/run.py` line 56 | **R** / problem / problem | wrong_value added |
| 29 | (note text) voice compliance 0.74 is UNVERIFIED | `designs/lofi/params.yaml` line 109 | **R** | Now "derived (`data/perception-channels.yaml#chan-voice-checklist-audit.compliance`)" |
| 30 | (note text) the host agrees "under its 147.23 quality system" | eCFR 147.23 | **R** / – / problem | Changed to a written agreement under the host's own policies; 147.23 covers records, credit, grades and attendance |

## Rule changes

None. No requirement, target, weight, scorer or `model.yaml` constant was changed.

Two rule proposals are left for the analyst (see Issues left):
- the measured-row credit and coverage rule (`research/pilot-protocol.md` 7.2);
- splitting `sim_model_grade` per tier.

## Fixes made

1. **Arm-A conversion** (engineering P1, integrity P6, sources P7). Embedded seeds are presented at 1/c_A with c_A = 0.35 (ASSUMED: 0.5 × (1 − 0.3)), rounded up to 18 (severity 3) or 12 (severity 2). The schedule is fixed, with a top-up capped at +50%; top-ups are excluded from the A/B.
   - The busiest step (WL-2 t1: 18 + 6 seeds) forces 24 wet-lab participants.
   - Totals: 414 presented, about 250 expected converted, m 5.35, DE 1.435, n_eff 171, ρ_max 0.13.
   - The Kish weighting design effect is added to the CP bound (6.1, 7.1).
   - HiFi: 609 presented, 36 + 33 participants.
2. **Wizard-of-Oz block** (sources P4, engineering P3, integrity P5). Moved out of arm B into a separate block after the last A/B run: one WL-1 run with 3 embedded seeds, or one AM-2 run with 2.
   - A new experimenter 3 (the wizard, remote) triggers the ASKs through a B-11 endpoint, and the texts pass through `guard.py`.
   - Experimenter 1 stays blind and no longer judges E conversion; the annotators do.
   - Arm B is stated to carry no prompt of any kind.
   - The block yields 58 asked seeds and takes 13.8 h.
3. **cue_prevention estimand** (engineering P2, integrity P7). It is now 1 − conv_A,cued / conv_B,cued, with cued taken from the arm-A display or the arm-B shadow log, as in `run.py` line 165.
   - The marginal ratio is reported but never written to `model.yaml`.
   - Seeds averted after an alert count as converted (they were caught, not prevented).
   - Per arm: 168 opportunities, 102 cued (P(cued) from today's simulator run). MDE 0.38 (0.41 at DE 1.15), marginal MDE 0.30, CI 0.03-0.50.
   - wrong_value added to the list of preventable types.
4. **Alerts on averted seeds** (engineering P4). New class 5.4 (d): never a false alarm.
   - Primary: a truth line and a catch before commit if a reach or touch came before the alert; otherwise the seed leaves R-AI-4/5.
   - Sensitivity analyses cover both alternatives. R-AI-8 counts the seed as protected.
5. **Self-correction primary rule** (integrity P8). The error counts as caught only if a compatible output came before `self_corrected_t`. Censoring it, or counting it as caught, become sensitivity analyses. 7.5 item 8 updated.
6. **Truth codes** (sources P2, engineering P5).
   - Geometry: 0.77-1.03 mm/px at 0.6-0.8 m (centre of a rectilinear lens).
   - Tubes carry no code. Their truth is the rack slot from the overhead video plus tube masses on the host's analytical balance; WL-1 gets at most one marker dye.
   - AprilTag 36h11 tags of at least 30 mm go on bottles, jars, boxes and cans. zxing-cpp does not decode them (README read). B-47 still checks that no observation carries a tag ID.
   - Rows 1, 13, 16, 23, 39 and 42 updated. The in_view and assoc_err truth now uses rack slot and mass.
7. **Leak rules** (integrity P1, sources P3).
   - Scripted cards are read before the run, with the head camera capped or before donning, and kept face down in an envelope. B-47 searches the observation and VLM logs for card text.
   - One NOT SERVICEABLE marking goes on every training part, correct and seeded alike; small hardware sits in bins marked the same way.
   - The same hidden surrogate label goes on every container.
   - Rows 28, 35 and 39 updated, and the rules added to 7.5 item 4.
8. **Cycle-2 simulator values** (sources P1). Added `*_sim_truth_cycle2` specs and columns in 6.2 and 6.4, from a private run of today's tree (LoFi 0.819 / 0.700 / 0.725, FA 0.91, ASK 3.68; HiFi 0.848 / 0.774 / 0.798, FA 0.60, ASK 3.59) and from the `model.yaml` note (0.800 / 0.710 / 0.736). Summary and Implications now say R-AI-8 cannot be shown met if the simulator is right, and R-AI-4 is underpowered.
9. **Coverage rule** (integrity P2). A measured row is never credited on a subset. Modes not seeded, or procedures not run, carry their simulated per-mode or per-procedure rates. Without WL-3, measured FA/h would read about 0.49/h against 0.91/h. The rule is fixed in the preregistration. Gate BSC updated.
10. **HiFi** (integrity P3, P4).
    - Score: only the camera-independent constants transfer (+1.0 HiFi), and the shared-grade limitation is flagged.
    - Gate 0-HiFi added: first-article checks, an IEC 62471 Exempt check if B-44 adds an IR emitter, and the guard. Phase 3 is gated on it.
11. **Regulatory** (sources P6, integrity P11, P12, P13).
    - Order 8900.2C and AC 21-38 marked `discontinued`, with notes from the FAA status pages (read).
    - AC 147-3B quoted from PDF p.41 as cancelled guidance, in a new record.
    - HazCom 1910.1200(f)(9) record added; the wrong-oil seed no longer allows relabelled cans.
    - 147.23 wording fixed.
    - M23 identified as outside the B-48 row.
12. **Design effect** (sources P5). Killip's range is labelled as between-practice clustering. The ρ_plan rationale is changed to "no source". The 7.4 Phase 0 rule now adds participants (157 × (1 + 4.35 ρ̂)); k = 3 is valid only while ρ ≤ 0.19.
13. **Clock, audio and frame log** (sources P10, engineering P6, P7, P9).
    - A capture node drives the sync LED and serves chrony on the phone hotspot.
    - B-11 is asked for a millisecond wall clock in the session header.
    - Recording uses `rpicam-vid --codec libav --libav-audio`. Pi 5 has software encoders only and no `--save-pts` (Raspberry Pi docs read).
    - A USB microphone is added per capture node. Truth annotators get the participant audio with system speech muted; voice annotators get the audio.
    - A head-camera frame log is specified, with a Phase 0 latency and RAM check.
14. **Hours** (engineering P13). As-run arm A is 62.7 h (the drain, jack and lower take about 1 min each); R-AI-6 is reported on both bases. False-alarm claim (engineering P11, integrity P10): ≤ 1.4/h at κ 0.5.
15. **Equipment** (sources P11, P12; engineering P8, P17; integrity P14). Changes to the list:
    - Pi 5 2 GB at $77.50 (4 GB as fallback);
    - Camera Module 3 Wide at $38.99 US, out of stock;
    - added: USB microphones, camera and Pi cases, a third SSD, a wizard laptop, the Android phone ($169.99, search extract), the Claude API (about $14), and 46 protectors ($7.00, search extract);
    - totals recomputed: hardware from records $330.20, ASSUMED items about $2,970, people about $22k;
    - LoFi kit $941.32.
16. **Small fixes.**
    - p_notice 97; paper arm 50; detectable RR 0.31 at 24 runs.
    - Bland & Altman confirmed; FDA performance goal tagged ASSUMED; voice compliance marked derived.
    - tool_left staged before the run (engineering P14).
    - A third annotator for alerts within 2 s of `t` or deadline (engineering P16).
    - assoc_err n ≈ 380 (engineering P12).
    - `participants_aircraft` source no longer circular (engineering P19).
    - Near-vision eligibility and hygiene added (engineering P18, integrity P14).
    - The YAML header grading claim corrected, and "ASSUMED input" added to every plan spec that rests on ρ, c, c_A or κ, which now grade 0 (integrity P9).
    - Summary 144 words.

## Rejected review points

1. **Integrity P1(a): read the card "at a reading stand behind the wearer, head turned away".** Rejected. The head camera follows the wearer's gaze, so any card the wearer reads is in its view. Adopted engineering's fix: read before the run, with the camera capped or before donning.
2. **Engineering: power 0.67 → 0.66 (n 169). Integrity: keep 0.67 at n 168.** Both are superseded. The re-derived plan has n_eff 171, where the exact power is 0.692, so v is set to 0.69 and the saw-tooth range is stated. The underlying point, that the "0.669-0.678" range was wrong, is accepted.
3. **Sources P2 geometry (18.8 px/deg, codes ≥ 25 mm).** The figure is the field-average angular resolution. A rectilinear lens has less at the centre (f = 960 / tan 51° = 777 px, about 13.6 px/deg at 1080p). Using 2 d tan 51° / 1920 gives 0.77 mm/px at 0.6 m and 1.03 mm/px at 0.8 m. The conclusion stands; the minimum tag is ≥ 30 mm, not 25 mm.
4. **Sources P2 alternative, "rack position plus the dye readout" for tube identity.** Partly rejected. Several distinguishable dyes in one WL-1 mix are not a reliable identity readout. Tube masses (engineering) are used instead, with at most one marker dye per mix.
5. **Sources P7: plan with prev_A = 0.19 from the cycle-1 simulator (370 presented).** Not adopted. The more conservative c_A = 0.35 is used (integrity and engineering), because the simulator's marginal prevention itself rests on the ASSUMED 0.3. Today's simulator figure (0.158, so c_A ≈ 0.42) is recorded in `conversion_arm_a_plan`.
6. **Engineering P1: present sequentially until k × sev have converted.** Modified to a fixed schedule plus a capped top-up, with top-ups excluded from the A/B. A pure stop-when-reached rule is inverse sampling and biases the conversion ratio the A/B estimates.
7. **Engineering P3 option: Wizard-of-Oz ASKs in arm B only after the last E-seeded step, with arm-B counts stopping at the first ASK.** Not adopted. An ASK tells the wearer that items are planted, which carries into later runs and, in BA order, into arm A. The separate block (sources and integrity option) avoids this.
8. **Integrity P7: an averted-after-alert seed always gets a truth line at "the reach or gaze moment".** Partly adopted. Gaze cannot be observed from the overhead video, so a truth line is written only when a reach or touch came before the alert. Otherwise the seed leaves R-AI-4/5 (engineering's rule), with both alternatives as sensitivity analyses.
9. **Integrity P9: tag every spec that rests on an ASSUMED input.** Adopted for plan specs (ρ, c, c_A, κ, and powers at the plan's n). Not applied to the sample sizes conditional on a stated alternative (n_first, n_stable, hours_stable). Those are correct derivations of the condition named in the record, and the header now says so.

## Checks

- `cd arglasses && python3 -m calc.sources` → `0 source errors; 641 data records`.
- `python3 -c "import yaml; yaml.safe_load(open('data/pilot-protocol.yaml'))"` → 26 records, loads.
- `python3 -m pytest -q` → `314 passed in 25.16s`. No Python was changed; this run only shows the tree is green.
- Grades of the revised records, spot-checked with `calc.sources.check`:
  - `pilot-design-effect-plan.de_plan` 0.0;
  - `pilot-plan-lofi.presented_seeds_arm_a` 0.0;
  - `pilot-prevention-ab.mde_prevention_cued` 0.0 (all carry an ASSUMED input, as intended);
  - `pilot-n-recall-lofi.n_stable` 0.5;
  - `pilot-reg-ac-21-38-not-serviceable.permanent_not_serviceable_mark` 1.0.
- **Private sim and score check.** Command: `ARGLASSES_OUT=<scratch> python3 -m assistant.sim.run --tier both --runs 300 --seed 7 && python3 -m eval.score --quiet`, on the mid-cycle working tree of 2026-12-04.

  | Tier | Score | R-AI-4 | R-AI-5 | R-AI-6 (FA/h) | R-AI-7 (ASK/h) | R-AI-8 | WL-3 FA/h |
  |---|---|---|---|---|---|---|---|
  | LoFi | 65.8 | 0.819 | 0.700 | 0.91 | 3.68 | 0.725 | 5.67 |
  | HiFi | 60.5 | 0.848 | 0.774 | 0.60 | 3.59 | 0.798 | — |

  This item changed no design or sim file, so its own score effect is 0; the run only refreshed the "simulated value" columns.
- **Indicative effect, read-only.** `calc.metrics.sim_model_grade` was patched in memory and `eval.score.score_tier` rerun on the same private output:

  | Patch | Model grade | LoFi | HiFi |
  |---|---|---|---|
  | none | 0.30 | 65.8 | 60.5 |
  | six constants at 1.0 | 0.60 | 69.3 | 62.9 |
  | three camera-independent constants at 1.0 | 0.433 | 67.4 | 61.5 |
- Sample sizes were recomputed with scipy using the note's 6.7 code (exact CP; Garwood on a 0.1 h grid):
  - 247 / 463 (R-AI-4), 157 / 127 (R-AI-5) and 2,104 / 1,019 (R-AI-8) at the cycle-2 values;
  - power at n 171: 0.70 / 0.45, 0.85 / 0.91, 0.17 / 0.27;
  - FA hours at 0.91: 9.2; at 1.4: 32.3; HiFi FA at 0.60: 35.0; ASK hours at 3.68: 1.4 and at 3.59: 14.5;
  - Tang: 49.01 → 50; detectable RR at 24 runs: 0.307 (κ 0.5: 0.243);
  - Wilson 46/58: half-width 0.103.
- Primary pages read with curl on 2026-12-04:
  - FAA Order 8900.2C status page (cancelled 2025-03-10);
  - FAA AC 21-38 status page (Cancelled);
  - 8900.2C PDF pp. 92, 95, 96;
  - AC 21-38 PDF p.3 ("should be used");
  - AC 147-3B PDF p.41;
  - eCFR 1910.1200(f)(9);
  - PubMed efetch PMID 7833759;
  - raspberrypi/documentation `rpicam-vid.adoc` lines 89-98 and `rpicam-options-vid.adoc` line 65;
  - zxing-cpp README (Supported Formats).
- Web searches used by the fixer: 0.

## Issues left

1. **B-47 session scorer, as specified in 7.1, 5.3 and 5.4.** It must cover:
   - the severity-weighted estimators with DÊ = cluster × Kish;
   - Garwood bounds and the negative-binomial check;
   - the 5.4 (d) averted-after-alert rule and the self-correction primary rule;
   - card-text and tag-ID leak checks against the observation and VLM logs;
   - the cue-conditional cue_prevention;
   - the 7.2 coverage rule;
   - output to `measurements/pilot/<tier>/summary.json`.

   Acceptance: on a simulated export with known injections it reproduces `assistant.sim.run` recall, before-commit, FA/h and ASK/h within 0.01, and unit tests cover (d), self-correction and the coverage rule.
2. **B-11 runtime requirements for the pilot:**
   - a millisecond wall clock in the session header (`started_unix`);
   - the head-camera frame log (1152 × 648 JPEG at each object or value observation, 1 fps otherwise);
   - a Wizard-of-Oz text-injection endpoint routed through `assistant/guard.py` and logged only to the sidecar.

   Acceptance: a dry-run session has `started_unix`, the frame log is written, and a test shows an injected ASK passes the guard and never appears in the session JSONL.
3. **Analyst: measured-row scorer rule plus a per-tier `sim_model_grade`.** Acceptance: a logged rule change reviewed by the red team, and a test in `eval/test_score.py` showing HiFi evidence unchanged when only a LoFi-measured camera constant (in_view) becomes MEASURED.
4. **Integrator: refresh the simulated-value columns.** Recompute `research/pilot-protocol.md` 6.2 and 6.4 and the `*_cycle2` specs and `cued_opportunities_per_arm` in `data/pilot-protocol.yaml` from the final cycle-2 `eval/sim_*.json`. Acceptance: the specs match `eval/scorecard.md` after cycle 2 within rounding, and `calc.sources` reports 0 errors.
5. **Price the ASSUMED pilot equipment from vendor pages:** USB microphone, clamp arm, 2 TB SSD, camera case, Pi case, sound level meter, AprilTag labels. Acceptance: at least 6 new `pilot-eq-*` records with URLs, the section 8 rows cite them, and `calc.sources` reports 0 errors.
6. **B-48 owner: add M23 (retention and tether) to the B-48 row.** Acceptance: backlog B-48 lists M23.
7. **FAA currency.** Check whether Order 8900.1 or 8000.95 carries the 8900.2C Fig 6-17 fault-mock-up list (drs.faa.gov). Acceptance: `pilot-reg-order-8900-2c-fault-mockups` notes name the current location or say "eliminated", with a URL.

## Follow-ups

- **`model.yaml` owner:** correct the p_notice note from White's "51/60, 85%" to 54/60 (90%) per the 2011 correction (PMC3252590); the pooled specific checks become 118/140 = 0.843. Acceptance: the note cites PMC3252590 and `calc.sources` reports 0 errors.
- **`jsonl.py` owner:** add step and error_type to the line-7 docstring truth example. Acceptance: the docstring keys equal those of an exported truth line.
- **B-7 measurement plan:** point to `research/pilot-protocol.md` 7.3 for p_notice, cue_prevention, in_view, in_view_display, assoc_err, cue_lead_frac and voice compliance. Acceptance: each of those rows links to 7.3.
- **B-50 fallback:** if the Wizard-of-Oz block yields fewer than 50 asked seeds, or a Wilson half-width above 0.10, run the self-check bench (20 × 10). Acceptance: the p_notice src becomes MEASURED with n ≥ 97.
- **User (B-53 and hosts):**
  - cloud images allowed or not;
  - a teaching wet lab with a plate reader and an analytical balance (≤ 1 mg);
  - a Part 147 school agreeing in writing;
  - a WL-3 cabinet mock-up.
- **Allowlist request:** qualitysafety.bmj.com (Westbrook 2026 full text) and drs.faa.gov (FAA document currency).

## Open questions

1. ρ, κ, c and c_A are ASSUMED (0.10, 0.5, 0.5 and 0.35). Phase 0 measures them, and the plan may only grow.
2. Should a measured row credit the point estimate or the bound? This is an analyst rule, fixed in the preregistration. At the cycle-2 simulated values R-AI-8 and R-AI-4 would likely show a point estimate near target with a bound below it.
3. One-sided or two-sided bound: a program rule is needed (two-sided raises LoFi R-AI-4 from 117 to 142).
4. Which G2 cleaner does Even permit (not alcohol)? Will the IRB accept a shared head-worn display with a protector per participant?
5. Is a 1-day gap enough to limit learning between crossover sessions? A period term is planned.
6. Is the as-run shortening of the drain, jack and lower steps (about 1 min each) realistic? It is ASSUMED; Phase 0 times them.
7. Can the Pi 5 2 GB capture node record 1080p30 with audio without dropped frames? The docs say software encoding "will still easily achieve 1080p30"; Phase 0 checks it.
8. Westbrook 2026 full text: error types, the definition of an "opportunity", the count model.
