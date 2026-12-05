DRYRUN
# EgoOops replay: the engine on a lab-like corpus with real mistakes (unscored, not a measurement)

Generated 2026-12-05 by `python3 -m assistant.replay.egooops` (seed 7). Corpus: https://github.com/Y-Haneji/EgoOops-annotations at commit `ec0746d4dd71efad43437235a6e04ebf6f1ccf8e` (ec0746d), read from the cache outside the repository; all 8 files read matched the sha256 manifest embedded in `egooops.py`. Code state: git 1eccb8a (git archive HEAD) + egooops-lab-replay files after the cycle-4 fixer pass. The design rows read designs/<tier>/params.yaml at that code state: regenerate this file after any change to a design's ai.*, audio.asr_noise_dba or latency.* values, or to assistant/engine.py. This is a replay of annotations through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs are not measurements), nothing here is scored, and no engine or design value was set from this corpus. Any later use of these numbers to set one needs its own Rule-changes entry and, as P16 item 7 (cycles/c004/rule-review/P16.md) requires for CaptainCook4D, either a non-EgoOops source or a choice made on one held-out half of the videos (no participant id is released: odd/even video index within each task), with only the other half used to report it.

Licence: EgoOops by Yuto Haneji, CC BY-SA 4.0 (`LICENSE` at the pinned commit, sha256 in the manifest; attribution required, adaptations ShareAlike). This file and the per-tier JSON hold counts and rates derived from the annotations; no annotation text, timestamps or per-video data are committed. Rule-changes status: a new file under assistant/replay/ (CYCLE.md Rule 3(4)); unscored; no score effect.

## Corpus as parsed

- 50 videos, 538 segments, 95 mistake segments (labels non-empty), 443 correct; class counts {0: 20, 1: 24, 2: 7, 3: 11, 4: 21, 5: 12}. These equal the item spec's planner counts.
- 35 segments have instruction = -1 (undocumented in the README; the supplement's 'undefined' extra actions, Sec. 7.5, https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_supplemental.pdf#page=2); 0 of them are correct. They map to no step. Segments with more than one label: 0. Captions non-empty exactly when labels are: 0 exceptions. Overlapping segments: 0; contiguous pairs: 3; zero-length: 0; videos reordered on load: 0.
- Hours: 6.562 h of annotated span (sum over videos of the last segment end; the rate denominator), 6.089 h inside segments. The paper's 6.8 h (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=2, Table 1) counts whole trimmed videos, whose lengths are not in the repository, so rates here are per hour of annotated span and slightly above per-hour-of-video rates.
- Instructions with no segment in a video: 12 of 460 (video, instruction) pairs, in 8 videos. This is the only way a skipped step appears; it equals the supplement's Missing count (Table 9, https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_supplemental.pdf#page=4). Some may be a step done inside an undefined segment, so 'no segment' does not always mean 'not done'. Order: 20 videos step backwards at least once (40 backward transitions); 21 videos perform a step in more than one segment (pause-and-resume or a redo).

| Task | Paper task (matched by Table 2 segments and steps, Table 3 classes) | README name | Videos | Segments | Steps | Mistake segs | Undefined (-1) | No-mistake videos | Missing pairs | Annotated h | Classes 0-5 | QR objects |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| blacklight (chemistry) | CM colour mixture | IR | 10 | 91 | 8 | 22 | 9 | 4 | 1 | 0.708 | 4/8/0/2/5/3 | 14 |
| cardboard | CB cardboard crafts | CB | 10 | 167 | 14 | 13 | 4 | 5 | 7 | 4.195 | 5/3/0/1/2/2 | 12 |
| electronics | EC electrical circuits | EC | 10 | 98 | 8 | 22 | 6 | 2 | 2 | 0.499 | 9/5/1/2/3/2 | 9 |
| ion (chemistry) | IR ionic reaction | IR | 10 | 95 | 9 | 19 | 6 | 4 | 2 | 0.859 | 0/3/1/5/6/4 | 8 |
| tsumiki | BB building blocks | BB | 10 | 87 | 7 | 19 | 10 | 5 | 0 | 0.301 | 2/5/5/1/5/1 | 15 |

CONFLICT on the task names: the annotations README's conversion table files both `blacklight` and `ion` under 'ionic reaction experiments (IR)', but `blacklight`'s counts equal the paper's colour-mixture (CM) rows. The chemistry subset below is therefore CM (blacklight) plus IR (ion), not 20 ionic-reaction videos. QR objects: meta/microqr/<task>.json names the objects that carry a micro QR code (the supplement, #page=2, says they were put on look-alike objects such as zinc and magnesium plates); metadata.json never references a QR number, so the codes name objects but do not localise them in time.

## Method

- **Procedure.** One in-memory procedure per task: one step per instruction in the text's order, checks 'step' only, a linear verify chain (step i verifies step i-1), severity 3 on every step (no severity in the corpus), setting lab_bench (60 dBA, ASSUMED: the paper gives no room noise; replace with a dBA record of a seated bench room). Linear because each text is one numbered list and the corpus has no task graph; a structural choice, not tuned. Step names are generic, so no annotation text reaches an alert.
- **Oracle feed.** A step_start at each step segment's start; a step_seen at its end (as captaincook.py's oracle; a completion is read before a start at equal times). The item spec names only the start: without a step_seen a step-only gate has no positive evidence and asks about every predecessor by construction, so that literal feed is reported as a sensitivity ('start only'), with 'seen at start'. Undefined (-1) segments give no observation.
- **Design feed.** Per tier, read from designs/<tier>/params.yaml through assistant/sim/perception.py (read-only), exactly as captaincook.py's design_feed: voice 'next' at each step segment's start with p = compliance x asr_ok after the voice latency; the recogniser reports a step segment with p = recall at its end + the design's report delay (perception.step_delay; one constant per tier, its source in the list below; a per-step delay distribution would replace it) + path latency; spurious recognitions at fp_per_min over the annotated span, each naming a step within 2 of the one in progress. Three draws per step segment, one generator per video (seed 7, crc32 of the video id). A step done in two segments gets draws at both. 'design, fp_per_min 0' removes the spurious recognitions only (common random numbers): they confirm steps, so they lower the ASK count (the artefact P16 item 1 guards against).
- **False ASK** (item spec 4(a)): an ASK about a step that has a correctly performed segment in that video. 'After done': a correct segment of the step had ended by the ASK. 'Early': none had (the step was done right later, so the ASK flags an order deviation, which EgoOops does not label as a mistake). ASKs about an instruction with no segment, or about a step whose only segments are mistakes, are not false.
- **Intervals.** Garwood exact 95% for rates; a video-cluster bootstrap (4,000 draws, seed 7), because ASKs cluster by video. The release has no participant id, so no participant bootstrap is possible (four participants, https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3). Wilson 95% for shares. Engine policy: the tier's own (`policy_for`): lofi trust_sequence False, max_jump 3, ask_min_severity 2; hifi trust_sequence False, max_jump 3, ask_min_severity 2.

| Tier | P(voice next) | Step recall | Step fp/min | Report delay after step end (s) | Path latency (s) |
|---|---|---|---|---|---|
| lofi | 0.718 | 0.433 | 1.960 | 15.5 | 3.516 |
| hifi | 0.921 | 0.816 | 0.064 | 20.4 | 0.413 |

- lofi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA against audio.asr_noise_dba 63.8); recall `data/perception-channels.yaml#chan-step-vlm-zeroshot.recall (UNVERIFIED)`; fp_per_min `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min (UNVERIFIED)`; delay: ASSUMED: data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s as a stand-in (fallback: the record ai.channels.step.recall cites has no psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports 88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log.
- hifi: compliance `data/perception-channels.yaml#chan-voice-scan-confirmation.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA against audio.asr_noise_dba 88); recall `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall (UNVERIFIED)`; fp_per_min `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate (UNVERIFIED)`; delay: design ai.channels.step.delay_s (data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s).

## Table A: false ASKs per hour (item spec 4(a)), chemistry separately (4(d))

Every ASK about a step done right in that video. Share = false ASKs / (video, step) pairs with a correct segment: the fraction of correctly done steps the assistant asked about (at most one ASK per step per video). All ASKs/h is the quantity R-AI-7 counts (targets {'lofi': 10, 'hifi': 5}, ASSUMED in requirements/requirements.yaml), but at EgoOops's pace (76.7 step segments per hour of annotated span, 3.7 times the program's 20.78 steps/h), so it is not comparable with R-AI-7's targets without P16 item 1's per-step transfer (section 'Comparison with CaptainCook4D', P16.md item 1 and row B3).

| Tier | Feed | Subset | Videos | Hours | False ASKs | False ASKs/h [Garwood] | [video bootstrap] | Share of correct steps asked [Wilson] | All ASKs/h | ALERTs |
|---|---|---|---|---|---|---|---|---|---|---|
| both | oracle | all | 50 | 6.562 | 19 | 2.90 [1.74, 4.52] | [1.19, 4.96] | 0.047 [0.031, 0.073] | 5.03 | 0 |
| both | oracle | chemistry | 20 | 1.567 | 4 | 2.55 [0.70, 6.54] | [0.00, 5.41] | 0.028 [0.011, 0.070] | 5.74 | 0 |
| both | oracle | other | 30 | 4.995 | 15 | 3.00 [1.68, 4.95] | [0.96, 5.61] | 0.058 [0.036, 0.094] | 4.80 | 0 |
| lofi | design | all | 50 | 6.562 | 162 | 24.69 [21.03, 28.80] | [17.35, 37.16] | 0.404 [0.357, 0.453] | 27.58 | 0 |
| lofi | design | chemistry | 20 | 1.567 | 65 | 41.48 [32.01, 52.87] | [31.61, 52.07] | 0.455 [0.375, 0.536] | 48.50 | 0 |
| lofi | design | other | 30 | 4.995 | 97 | 19.42 [15.75, 23.69] | [12.28, 34.06] | 0.376 [0.319, 0.436] | 21.02 | 0 |
| hifi | design | all | 50 | 6.562 | 301 | 45.87 [40.83, 51.36] | [35.72, 62.81] | 0.751 [0.706, 0.790] | 53.19 | 0 |
| hifi | design | chemistry | 20 | 1.567 | 110 | 70.20 [57.69, 84.61] | [59.40, 81.49] | 0.769 [0.694, 0.831] | 85.51 | 0 |
| hifi | design | other | 30 | 4.995 | 191 | 38.24 [33.01, 44.06] | [28.79, 57.62] | 0.740 [0.684, 0.790] | 43.04 | 0 |
| lofi | design, fp_per_min 0 | all | 50 | 6.562 | 301 | 45.87 [40.83, 51.36] | [36.62, 61.35] | 0.751 [0.706, 0.790] | 53.03 | 0 |
| lofi | design, fp_per_min 0 | chemistry | 20 | 1.567 | 106 | 67.64 [55.38, 81.81] | [57.11, 79.00] | 0.741 [0.664, 0.806] | 82.96 | 0 |
| lofi | design, fp_per_min 0 | other | 30 | 4.995 | 195 | 39.04 [33.75, 44.92] | [30.23, 56.96] | 0.756 [0.700, 0.804] | 43.64 | 0 |
| hifi | design, fp_per_min 0 | all | 50 | 6.562 | 310 | 47.24 [42.13, 52.81] | [37.23, 64.12] | 0.773 [0.730, 0.811] | 54.56 | 0 |
| hifi | design, fp_per_min 0 | chemistry | 20 | 1.567 | 111 | 70.84 [58.27, 85.30] | [59.57, 82.78] | 0.776 [0.701, 0.837] | 86.15 | 0 |
| hifi | design, fp_per_min 0 | other | 30 | 4.995 | 199 | 39.84 [34.50, 45.78] | [30.33, 59.19] | 0.771 [0.716, 0.818] | 44.65 | 0 |

The oracle rows do not depend on the tier except through the policy; both tiers give identical oracle rows here.

### Table A2: where the ASKs fall (all videos)

| Tier | Feed | All ASKs | False, after done | of which report pending (true recognition arrives after the ASK) | of which never truly recognised | False, early | Instruction with no segment | Step never done right |
|---|---|---|---|---|---|---|---|---|
| both | oracle | 33 | 0 | 0 | 0 | 19 | 10 | 4 |
| lofi | design | 181 | 150 | 59 | 91 | 12 | 6 | 13 |
| hifi | design | 349 | 286 | 238 | 48 | 15 | 10 | 38 |
| lofi | design, fp_per_min 0 | 348 | 288 | 114 | 174 | 13 | 10 | 37 |
| hifi | design, fp_per_min 0 | 358 | 294 | 244 | 50 | 16 | 10 | 38 |
| both | oracle, seen at start | 33 | 0 | 0 | 0 | 19 | 10 | 4 |
| both | oracle, start only (no step_seen) | 408 | 334 | 0 | 334 | 20 | 10 | 44 |
| lofi | design, report delay 0 (diagnostic) | 118 | 91 | 2 | 89 | 12 | 6 | 9 |
| hifi | design, report delay 0 (diagnostic) | 83 | 49 | 1 | 48 | 15 | 10 | 9 |

Why the design feed asks about steps done right. The gate of step i+1 opens on its voice 'next', at the start of the next step segment; a true recognition of step i arrives its report delay plus path latency after step i ends (lofi 15.5 + 3.52 s; hifi 20.4 + 0.41 s). The gap from a step segment's end to the next one's start is median 2.26 s, p90 8.60 s, under 20 s for 0.978 of 453 pairs (chemistry median 2.01 s, p90 7.50 s). So with a report delay longer than the gap the gate opens before the report: those ASKs ('report pending') come from gate timing, not from a missed recognition; 'never truly recognised' ones are recall misses. 'design, report delay 0 (diagnostic)' sets delay and path latency to 0 with common random numbers: lofi 103 false ASKs (15.70/h) against 162 (24.69/h); hifi 64 false ASKs (9.75/h) against 301 (45.87/h). A diagnosis of the mechanism, never a value to set (no tuning on this corpus).

### Table A3: false ASKs/h by task

| Task | Hours | Oracle | Oracle, start only | lofi design | lofi design fp 0 | hifi design | hifi design fp 0 |
|---|---|---|---|---|---|---|---|
| blacklight | 0.708 | 2.82 | 80.47 | 39.53 | 67.77 | 72.00 | 72.00 |
| cardboard | 4.195 | 2.38 | 27.89 | 5.96 | 22.89 | 20.74 | 22.17 |
| electronics | 0.499 | 10.01 | 118.16 | 74.10 | 108.15 | 108.15 | 110.15 |
| ion | 0.859 | 2.33 | 76.86 | 43.09 | 67.55 | 68.71 | 69.87 |
| tsumiki | 0.301 | 0.00 | 182.81 | 116.33 | 149.57 | 166.19 | 169.51 |

## Table B: what a step gate can see, per mistake class (item spec 4(b))

A step gate asks only when a verified step has no recognition (assistant/engine.py `Engine._gate`, check 'step'). Every class below is a step done wrongly or an extra action, never a missing step, and undefined (-1) segments have no step. What a gate sees then depends on an assumption no source here settles: whether the recogniser reports a wrongly done step. 'Visible (recall independent of correctness)' assumes it does, as the design feed does: then no class is visible, by construction, not by count. 'Visible if a wrongly done step is never recognised' is the other extreme: a tied segment whose step is never done right in the video is seen when a later instruction is performed (the next step's gate opens). The truth lies between the two columns; only a recogniser study on wrongly executed steps can settle it. 'Check needed' is a judgement on the paper's definitions (Sec. 3.1, https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3). 'Asked' counts segments whose step drew an ASK at or after the segment's start: a coincidence, since the same gate asks about correctly done steps at the rate in the last row.

| Class | Name | Segments | Chemistry | Undefined (-1) | Tied to a step | Step never done right in the video | Visible (recall independent of correctness; by construction) | Visible if a wrongly done step is never recognised | Check needed to see it (judgement) | Asked: oracle | Asked: lofi design | Asked: hifi design |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Object | 20 | 4 | 0 | 20 | 17 | 0 | 16 | object | 0/20 | 0/20 | 9/20 |
| 1 | Mispick | 24 | 11 | 24 | 0 | 0 | 0 | 0 | object | 0/0 | 0/0 | 0/0 |
| 2 | Correction | 7 | 1 | 7 | 0 | 0 | 0 | 0 | none | 0/0 | 0/0 | 0/0 |
| 3 | Accident | 11 | 7 | 2 | 9 | 8 | 0 | 7 | technique | 0/9 | 5/9 | 6/9 |
| 4 | Way | 21 | 11 | 0 | 21 | 20 | 0 | 19 | technique or value | 0/21 | 5/21 | 17/21 |
| 5 | Others | 12 | 7 | 2 | 10 | 6 | 0 | 6 | mixed | 0/10 | 2/10 | 5/10 |
| all | | 95 | | 35 | 60 | 51 | 0 | 48 | object 44 (of which 24 self-corrected mispicks need no catch), technique or value 32 | |  |  |
| chance | correctly done (video, step) pairs asked | 401 | | | | | | | | 0.047 | 0.404 | 0.751 |

What structure can see is order, not execution: 12 instructions with no segment (3 in chemistry, 8 videos); 10 have a later instruction performed, so a linear gate can ask about them. Asked: oracle 10/10 [0.722, 1.000]; lofi design 6/10 [0.313, 0.832], fp 0 10/10; hifi design 10/10 [0.722, 1.000], fp 0 10/10. Too few to estimate recall; listed so the share of structure-visible errors is plain.

## Table C: self-corrected wrong grasps (item spec 4(c))

Class 1 ('Mispick': the person picks a wrong object, notices and releases it without using it; https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3). A pick-time wrong_object ALERT, as the engine raises the moment a wrong label is read, would fire on each of these grasps (with perfect object reading), although the person fixes it unprompted. Segment duration = grasp to release (supplement Sec. 7.5, #page=2), so it bounds how long a hold-until-use deferral must wait to let the person self-correct. Mispick boundaries carry no published inter-annotator agreement: the 88.8 tIoU ignored the undefined (-1) segments, which hold every mispick (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_supplemental.pdf#page=3, Sec. 8.1), and the annotation tool stepped the video one second at a time (Sec. 7.6, #page=3), so durations are good to about +-1 s. Rates per hour of annotated span; 5 of 10 recordings per task hold staged mistakes (Caveats), so they are not natural base rates.

| Subset | Videos | Hours | Mispicks | Mispicks/h [Garwood] | Per hour of video (paper lengths) | Wrong-object events (class 0 + 1) | Mispick share [Wilson] | Duration median (s) | p90 linear (s) | p90 nearest rank (s) | Range (s) | Class 0 median (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 50 | 6.562 | 24 | 3.66 [2.34, 5.44] | 3.51 (6.833 h) | 44 | 0.545 [0.401, 0.683] | 3.69 | 7.83 | 8.13 | 0.77-17.96 | 24.28 |
| chemistry | 20 | 1.567 | 11 | 7.02 [3.50, 12.56] | 6.73 (1.633 h) | 15 | 0.733 [0.480, 0.891] | 2.84 | 7.13 | 7.13 | 1.22-9.45 | 27.70 |
| other | 30 | 4.995 | 13 | 2.60 [1.39, 4.45] | 2.50 (5.200 h) | 29 | 0.448 [0.284, 0.625] | 5.91 | 7.80 | 8.13 | 0.77-17.96 | 18.85 |

Read as alerts: with perfect object reading, 0.545 [0.401, 0.683] of pick-time wrong_object ALERTs (chemistry 0.733 [0.480, 0.891]) would land on a grasp the person releases unprompted: about half; neither interval excludes values below 0.5. Class 0 also counts uses of the wrong number of objects (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3), which a label reader would not flag as a wrong object, so the share's denominator is not exactly the wrong-label events. 'Per hour of video' divides by the paper's Table 2 average video length x 10 videos per task (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=4).

Share of mispicks released within a hold of: 2 s 0.292, 4 s 0.542, 6 s 0.708, 8 s 0.875, 10 s 0.958, 15 s 0.958 (all 24). Not measurable here: when a class-0 object is first used, so how much a hold delays a true wrong-object ALERT (a class-0 segment spans the whole step, grasp to release).

## Comparison with CaptainCook4D

Per hour the corpora differ in pace: EgoOops has 76.7 step segments per hour of annotated span (109.1 in chemistry), CaptainCook4D's normal recordings 51.3 performed steps/h (2,432 in 47.44 h, P16). CaptainCook4D's design-feed false ASKs/h, linear list L / DAG-aware upper bound D / lower bound D-own: at the cycle 3 (ee48086) designs lofi 33.90/31.35/25.38, hifi 27.00/23.25/20.24; at the cycle 4 (8c8aeea = 1eccb8a) designs lofi 13.53/9.13/7.78, hifi 30.57/26.92/26.06 (cycle 3: assistant/replay/RESULTS.md as committed at 1eccb8a, Table 1, generated at code state ee48086; cycle 4: assistant/replay/README.md at 1eccb8a, 'Design rows after the cycle-3 design items'). EgoOops is replayed with a linear chain, so the like-for-like figure is CaptainCook4D's L: lofi 24.69 false ASKs/h here against 13.53; hifi 45.87 false ASKs/h here against 30.57 at 8c8aeea's designs (only valid if the note on the code state below says 'equal'). LoFi fell from cycle 3 to cycle 4 because spurious recognitions confirm steps (P16). Per step, P16 item 1's form transfers both corpora to the program's pace: max over f in {design, 0} of A_f / S x R, R = the program's step rate from assistant.procedure.load_all() (20.78/h: 66 steps, 11432.5 s at this code state); never scored (P16 item 5: a second corpus joins only through its own Rule-changes entry). P16 defines A_f as all ASKs and S as performed steps, on recordings without mistakes, where every ASK is false and every step is done right. EgoOops videos hold mistakes, so two readings are given: 'P16-like' (A_f = false ASKs, S = (video, step) pairs with a correct segment) and 'P16 literal' (A_f = all ASKs, S = performed (video, step) pairs, any segment). CaptainCook4D: P16 judge's run at 8c8aeea, variant D, A_f = all ASKs on the 164 normal recordings, S = 2432 performed steps; its inputs are equal to this code state (code sha256, design channels, policies and R checked by egooops.cc4d_comparable). EgoOops uses the linear chain (its texts have no graph); CaptainCook4D's D is the upper bound of a DAG-aware gate, so the structures differ.

| Corpus | Tier | Subset | Reading | A (design fp) | A (fp 0) | S | max A / S | x R (/h) |
|---|---|---|---|---|---|---|---|---|
| EgoOops | lofi | all | P16-like | 162 | 301 | 401 | 0.751 | 15.60 |
| EgoOops | lofi | all | P16 literal | 181 | 348 | 448 | 0.777 | 16.14 |
| EgoOops | lofi | chemistry | P16-like | 65 | 106 | 143 | 0.741 | 15.41 |
| EgoOops | lofi | chemistry | P16 literal | 76 | 130 | 167 | 0.778 | 16.18 |
| EgoOops | lofi | other | P16-like | 97 | 195 | 258 | 0.756 | 15.71 |
| EgoOops | lofi | other | P16 literal | 105 | 218 | 281 | 0.776 | 16.12 |
| CaptainCook4D (P16, 8c8aeea) | lofi | normal recordings | P16 | 433 | 1625 | 2432 | 0.668 | 13.89 [13.38, 14.32] (participant bootstrap) |
| EgoOops | hifi | all | P16-like | 301 | 310 | 401 | 0.773 | 16.07 |
| EgoOops | hifi | all | P16 literal | 349 | 358 | 448 | 0.799 | 16.61 |
| EgoOops | hifi | chemistry | P16-like | 110 | 111 | 143 | 0.776 | 16.13 |
| EgoOops | hifi | chemistry | P16 literal | 134 | 135 | 167 | 0.808 | 16.80 |
| EgoOops | hifi | other | P16-like | 191 | 199 | 258 | 0.771 | 16.03 |
| EgoOops | hifi | other | P16 literal | 215 | 223 | 281 | 0.794 | 16.49 |
| CaptainCook4D (P16, 8c8aeea) | hifi | normal recordings | P16 | 1277 | 1346 | 2432 | 0.553 | 11.50 [11.07, 11.89] (participant bootstrap) |

At the design's own fp_per_min only (without P16's f = 0 run) the share of correctly done steps asked is lofi 0.404 here against 0.178 in CaptainCook4D; hifi 0.751 here against 0.525 in CaptainCook4D.

## Caveats

- Small n: 50 videos from four participants, 95 mistake segments, 24 mispicks (11 in chemistry). Intervals are wide, and the video bootstrap cannot cluster by participant (no participant id is released).
- Staged mistakes: in each task 5 of 10 recordings contain mistakes made on purpose, planned in advance (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=4; https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_supplemental.pdf#page=2, Sec. 7.4); the release does not mark which. Per-hour mistake rates are not natural base rates, and the mispick share may be biased in either direction: the supplement says the staged mistakes were assumed in advance but does not list their classes. Class 0 also counts uses of the wrong number of objects (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3), which a label reader would not flag.
- Table B's two visibility columns are bounds set by an assumption (whether a recogniser reports a wrongly done step), not counts: 0 by construction to 48 of 95.
- Not wet-lab work: seated desk tasks (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/supplemental/Haneji_EgoOops_A_Dataset_ICCVW_2025_supplemental.pdf#page=2). Chemistry is colour mixture (solutions of detergent and fluorescent paint examined under a blacklight) and ionic reaction (chemical solutions dropped on metal plates, a small metal piece moved with tweezers) (https://openaccess.thecvf.com/content/ICCV2025W/SAUAFG/papers/Haneji_EgoOops_A_Dataset_for_Mistake_Action_Detection_from_Egocentric_Videos_ICCVW_2025_paper.pdf#page=3, #page=4); the rest are electrical circuits, toy blocks and cardboard crafts. Cardboard is 64% of the annotated hours, so it dominates every all-video rate; read the chemistry rows for the lab-like part.
- No severities and no commit points: every step has severity 3, and nothing marks when a mistake becomes irreversible, so nothing here says whether a catch came in time.
- Linear chain against real order: the texts are numbered lists, but people reorder, pause and resume (order counts above). Every early false ASK is the cost of reading the list as a strict order; CaptainCook4D's DAG variants show the same effect.
- The undefined (-1) segments are invisible to every feed here; a real recogniser might label a mispick as the step it resembles. The spurious-recognition model (within 2 steps of the one in progress) is perception.py's, not a measured error model.
- One draw of the design feed per video (seed 7); no interval covers seed-to-seed spread.
- ASKs are counted as raised, not heeded (the simulator's p_notice is not applied). Hours are annotated span, not video length.
