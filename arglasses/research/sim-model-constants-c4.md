# ASSUMED simulator constants, cycle 4: sourced derivations and a model.yaml patch for cycle 5

- **Topic:** the ASSUMED constants of `assistant/sim/model.yaml` named by the item: `f_still`, `cue_lead_frac`,
  `in_view_display`, `assoc_err`, the P4b `bg_read_per_min`, and a replacement specification for `defocus_px_factor`
- **Date researched:** 2026-12-05
- **Role:** researcher, cycle 4, side item `sim-model-constants-c4` (backlog B-28, B-31, B-50)
- **Files:** this note and `data/sim-model-constants-c4.yaml` (7 records). `assistant/sim/model.yaml` belongs to the
  cycle-4 simulator item (`sim-p4b-switch-c4`), so every change here is a proposed patch for the cycle-5 model.yaml
  owner. Nothing under `assistant/` was edited.
- **Method:** four scouts searched; this worker re-read every number used below on its primary page on 2026-12-05
  (curl and pdftotext on arxiv.org; the PMC OAI API for PMC articles; the GitHub copy of Land et al. 1999). Numbers
  that only a scout read are marked "(scout)". No web search was used by this worker (0 of 15).

## Summary

**One of the five targets reaches a ready hunk: `f_still` 0.5 (ASSUMED) -> 0.84 (derived).** It is the share of
head-speed samples below each read's critical speed (0.38 x character angle / 4 ms exposure, 27.2-96.8 deg/s), from
the log-normal head-speed fit of a car-maintenance training task (arXiv 2407.02636v2, Table III), averaged over the
36 camera reads of the scored procedures. It is a lower bound for frames during reads. It is **inert in both tiers**
(simulator output byte-identical at every value), so its grade gain (sim_model_grade 0.267 -> 0.300 on HEAD; LoFi
62.6 -> 63.0, HiFi 60.8 -> 61.1, claimed unchanged) is evidence-only. A preview shows it becomes live once
`p_text_frame` gives the moving share a speed above the blur step.

`cue_lead_frac`, `in_view_display`, `assoc_err` and `bg_read_per_min` stay ASSUMED, each with the new sources and the
measurement that replaces it. `defocus_px_factor` gets a thin-lens specification. **Fewer than two constants reach a
ready hunk, so the item is cut down under Rule 7** (see "Rule 7 cut-down").

## Findings

### 0. Base and method of the private runs

- Base: `git archive` of HEAD 1eccb8a (model.yaml sha256 9c4daa02, perception.py 3adf5c95, run.py a1a94369; LoFi
  rev 1.2, HiFi rev 2). This item's data file is overlaid in every copy. The hunk is applied in a copy only, by a
  script that replaces the one block and asserts that the key list and order are unchanged (6 changed lines).
- Each run: `ARGLASSES_OUT=$(mktemp -d) python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score
  --quiet`. "Byte-identical" means `cmp` of `sim_<tier>.json` reports no difference.
- Grades were checked with HEAD's `calc/sources.py` (STRICT_DERIVED False) and with the working tree's (cycle-4
  grading item: STRICT_DERIVED True, P15(d) non-inputs) copied into a third snapshot. Both grade the proposed
  `f_still` src 0.5, with no warning.

| HEAD 1eccb8a, seed 7, 100 runs | LoFi | HiFi |
|---|---|---|
| Score / claimed | 62.6 / 88.9 | 60.8 / 91.6 |
| R-AI-4 / 5 / 6 / 7 / 8 | 0.813 / 0.707 / 0.97 / 3.5 / 0.729 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 |
| ask_probability_matching recall | 0.604 | 0.626 |
| sim_model_grade | 0.267 (4.0 / 15) | same |

### 1. f_still: derived, 0.5 -> 0.84 (ready hunk; inert in both tiers)

**Code path.** `perception.p_text_frame` computes `p = F_STILL x q + (1 - F_STILL) x q x moving_ok`, with
`moving_ok = 1` if `blur < BLUR_FRAC_MAX x px` and 0.2 otherwise, and `blur = read_head_rate_dps x exposure x
px/deg`. The moving share is evaluated at `reference.read_head_rate_dps` = 10 deg/s (requirements.yaml, ASSUMED
there). At 4 ms that blur is 10 x 0.004 / 0.2865 = 0.14 of the smallest character, below 0.38. So `moving_ok` = 1 for
every read and the constant cannot act.

**The simulator's quantity.** model.yaml defines it as "the share of frames during a label read with head rotation
low enough to leave no OCR-relevant blur". The simulator's own blur step puts "low enough" at
`w_crit = blur_frac_max x character angle / exposure`; pixels per degree cancel, so the split is the same in both
tiers. With 0.38 and 4 ms (both designs' `camera.exposure_ms`):

| Reads (procedure step) | Character / distance | Angle (deg) | w_crit (deg/s) | Wrench F(w_crit) |
|---|---|---|---|---|
| WL-1 mm_primer_f, mm_primer_r, mm_probe; WL-2 t1; AM-1 install | 2.0 mm / 400 mm; 3.0 / 600 | 0.2865 | 27.2 | 0.761 |
| WL-3 wash, trypsin, neutralise | 2.5 / 450 | 0.318 | 30.2 | 0.785 |
| AM-1 torque x2, AM-2 torque, AM-3 refill | 3.0 / 500 | 0.344 | 32.7 | 0.800 |
| WL-1 mm_water, mm_mix labels; AM-2 fastener_pick | 2.5 / 400 | 0.358 | 34.0 | 0.809 |
| AM-3 install_filter (label, torque); AM-4 tension x2, travel; WL-4 weigh1, weigh2 labels | 3.0 / 450; 4 / 600 | 0.382 | 36.3 | 0.821 |
| WL-2 t2, t3 (S1, S2) | 3.0 / 400 | 0.430 | 40.8 | 0.843 |
| AM-4 temp | 5 / 500 | 0.573 | 54.4 | 0.888 |
| WL-3 count | 4 / 350 | 0.655 | 62.2 | 0.905 |
| WL-1 and WL-2 pipette volumes (7) | 3.5 / 300 (reference) | 0.668 | 63.5 | 0.907 |
| WL-4 ph | 6 / 450 | 0.764 | 72.6 | 0.923 |
| WL-4 balance mass x2 | 8 / 450 | 1.019 | 96.8 | 0.948 |

Mean over the 36 reads, each once: **0.838**. Over the 29 reads HiFi takes by camera (its connected tools cover 7
value reads at HEAD): 0.829. Record: `data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4`.

**Source** (`#stat-head-angular-velocity-xr-mobility-2024`; https://arxiv.org/pdf/2407.02636v2, read 2026-12-05).

| Quantity | Wrench (car-maintenance training) | Half-Life: Alyx | Pistol Whip | Where |
|---|---|---|---|---|
| Head angular velocity, pitch and yaw combined, P50 / P98 / P99 / P100 (deg/s) | 10 / 158 / 197 / 550 | 15 / 180 / 224 / 646 | 21 / 166 / 208 / 549 | Table III, ID E |
| Log-normal fit: shape, loc, scale (deg/s); KS | 1.38, 0, 10.20; 0.01 | 1.27, 0, 15.84; 0.01 | 1.04, 0, 20.91; 0.01 | Table III, ID E |
| Share below 27.2 deg/s (derived) | 0.761 | 0.665 | 0.600 | scipy lognorm.cdf |
| Mean share over the 36 reads (derived) | **0.838** | 0.768 | 0.734 | this note |

- Setup: HTC Vive Pro 2 headset sampled at 500 Hz (published at 250 Hz); 33 volunteers (11 female, 22 male), 45 h,
  about 20-30 min per application (Sec. II).
- Table II describes Wrench as "An immersive car mechanic training application. The user is tasked with conducting
  three different maintenance operations on a car in a mechanic's workshop", with "Ample movement along the playspace
  and ample head rotation when working on a vehicle".
- The tabled velocity is the 4 ms-window velocity: Fig. 9 normalises "relative to the velocity for a 4 ms window".
  That is the same interval as the designs' 4 ms exposure.
- "Wrench features the lowest head angular velocity of the three applications" (Sec. III-E).
- The raw data are on zenodo (records/10836884), which this sandbox cannot reach. With them, the empirical share
  could replace the fit (open question 2).

**Why this distribution.** It is the only printed head angular-speed distribution of a manual maintenance task that
the scouts and this worker found. The other candidates do not give the quantity:
- The Aria Pilot Dataset gives everyday egocentric activity. Its CDF is only a figure; a scout digitised 0.73 at
  27.2 deg/s and a median of 12.8 deg/s (UNVERIFIED figure read). Its one printed bound, fewer than 35 % below
  6.67 deg/s (`data/requirement-sources.yaml#reqsrc-aria-egocentric-rotation-speed.rotation_speed_p35_dps_min`), is
  close to the Wrench fit's 0.379 there.
- Gaze-in-the-Wild shows head speed by gaze event only as plots (scout, PMC7018838).
- Workplace inclinometry (Balogh et al. 2019, PMC6444852, scout) measures inclination velocity with accelerometers,
  which cannot see yaw.
- Hansson et al. 2006 (assembly, P10/P50/P90) is on hosts this sandbox cannot reach (scout).

**Mapping.** v = mean over reads of F(w_crit,read). The mean is the right aggregate because `p_text_frame` is linear
in `f_still` per frame and every read has the same frame count. The Wrench samples cover the whole task, including
walking round the car and turning to tools, not only label reads. Frames during reads are expected to be slower:
- Aria names reading among head-stabilised activities (https://arxiv.org/pdf/2504.13060 Sec. 4.2.2;
  `data/requirement-sources.yaml#reqsrc-aria-egocentric-rotation-speed.head_still_threshold_dps`).
- Seated monitor reading gives yaw -1.6 +- 3.6 deg/s
  (`data/requirement-sources.yaml#reqsrc-poudel-2023-reading-head-velocity`).
- Steady fixation gives 0.68-0.82 deg/s (`#reqsrc-poletti-2015-fixation-head-speed`).

So 0.84 is a lower bound for reads, provided label reads during manual work are head-stabilised as reading is. That
proviso is not measured for glance reads. Whether a lower bound used as the value is a mapping or a bracket pick is
open question 1 for the integrator. The cycle-1 precedent is `cue_prevention`, set just below its lower bound and
graded derived.

**Caveats.**
- VR is not a bench or a hangar. The headset weighs about 0.85 kg, and its narrower field may need more head turning
  than natural vision.
- The log-normal over-predicts the tail (fit P98 174 and P99 253 deg/s against the printed 158 and 197). KS 0.01
  bounds its error in the 27-97 deg/s range used.
- Two-axis speed is the right one for image smear at the frame centre; roll is ignored.
- The critical speeds scale as 4 ms / exposure, so recompute them if a design changes `camera.exposure_ms` or a
  procedure changes a label.

**Variants:**
- 0.761 for the smallest-character reads alone;
- 0.817 if the 13 lower-case object labels are held to the x-height half point (0.29 of the cap height,
  `blur_frac_max` class caveat), minimum 0.697;
- 0.768 (Half-Life: Alyx) and 0.734 (Pistol Whip), both games, context only.

**Sensitivity (inert).** On the HEAD copy the simulator output is byte-identical at f_still 0, 0.42, 0.5, 0.84 and
1.0 in both tiers. Under B-46's per-tier, sensitivity-weighted model grade this constant would earn neither tier
anything. Before B-46, its gain is evidence-only non-progress in both tiers.

**Preview of the engineer change that makes it live.** These runs patch `perception.py` in private scratch copies;
they are not part of the hunk. Seed 7, 100 runs.

| perception.py variant | f_still | LoFi R-AI-4 / 5 / 6 / 7 / 8 | LoFi claimed | HiFi R-AI-4 / 5 / 6 / 7 / 8 | HiFi claimed |
|---|---|---|---|---|---|
| HEAD (moving share at 10 deg/s) | any | 0.813 / 0.707 / 0.97 / 3.5 / 0.729 | 88.9 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 | 91.6 |
| moving share above the blur step (moving_ok = 0.2) | 0.5 | 0.790 / 0.667 / 0.96 / 3.91 / 0.690 | 88.8 | 0.861 / 0.817 / 0.60 / 3.91 / 0.841 | 91.2 |
| same | 0.84 | 0.811 / 0.711 / 0.97 / 3.53 / 0.733 | 88.9 | byte-identical to HEAD | 91.6 |
| per-read share F(w_crit) from the Wrench log-normal, moving_ok = 0.2 | (replaced) | 0.813 / 0.695 / 0.93 / 3.58 / 0.717 | 88.9 | 0.862 / 0.826 / 0.65 / 3.64 / 0.848 | 91.4 |

What the preview shows:
- Once the code reads `f_still`, its value matters. At 0.5, LoFi R-AI-8 falls below its 0.7 target.
- The per-read form is the better model. The mean 0.84 overstates the 2 mm labels on which wrong_object errors sit:
  LoFi R-AI-5 is 0.695 per read against 0.711 with the mean.
- The per-read form would replace `f_still` and `read_head_rate_dps` with two URL-sourced parameters (shape 1.38,
  scale 10.20). The "lower bound for reads" mapping would still apply to them.

### 2. cue_lead_frac: null result (stays ASSUMED); replaced by the pilot measurement and the B-31 redesign

**Code path.** `run.score_run` (run.py line 163 at HEAD) counts a step as cued if an info CUE fires by
`s.start + cue_lead_frac x max(dur, 0.5)`. The cycle-4 simulator item adds the lower bound `s.start <= a.t`. The
cycle-3 note gives the cue timings: voice at s.start + 0.8 s; check reads at 0.2-0.7 of the step; an injected
omission's trace step lasts 0.5 s.

**New sources read this cycle:**

| Source | Finding | Record |
|---|---|---|
| Loft, Smith and Remington 2013, Table 1 (PMC4428576, OAI, re-read) | Aids "appeared and flashed when target aircraft needed acceptance" (lead about 0). PM error, no aid / non-adjacent / adjacent: Exp 1 0.12 / 0.02 / 0.01; Exp 2 0.38 / 0.04 / 0.04. Time to act after the cue: Exp 1 3.09 / 2.67 / 2.40 s; Exp 2 3.16 / 4.56 / 3.61 s. 20 s response window | `#stat-pm-aid-timing-loft-2013` |
| Keshava et al. 2024 (on file) | First target fixation at 0.42 x 2.10 = 0.88 s (EASY) and 0.46 x 4.05 = 1.86 s (HARD) after a pick-and-place unit starts | `data/sim-live-constants.yaml#stat-eye-hand-timing-keshava-2024` |
| Land et al. 1999 (on file; p.1315 re-read) | First object fixation 0.56 s before manipulation; acts of 3.3 s | `data/sim-live-constants.yaml#stat-eye-hand-timing-land-1999` |
| Sullivan et al. 2021 (PMC7961111, scout) | Look-ahead fixations in tent assembly: median 6.5 s before use (mean 37.6 s). Planning glances, not the selection | not recorded |

**Why null.**
- A cue at the due moment works (Loft 2011, 2013).
- Selection happens about 0.9-1.9 s into a unit (Keshava).
- No source gives the share of a 10-600 s multi-action step by which a cue must come. As a fraction of the
  simulator's steps, the 0.88-1.86 s selection is 0.0015-0.19.
- Any single fraction, and any single absolute value chosen between 0.88 and 1.86 s, is a pick inside a bracket.

**B-31 preview: an absolute window.** run.py patched in private copies only, `lead = s.start + L`; seed 7, 100 runs.

| Window | LoFi R-AI-8 | LoFi prevented: omission / wrong_object / wrong_value | HiFi R-AI-8 | HiFi prevented: omission / wrong_object | Score LoFi / HiFi |
|---|---|---|---|---|---|
| cue_lead_frac 0.25 (HEAD) | 0.729 | 0 / 0.173 / 0.174 | 0.851 | 0 / 0.287 | 62.6 / 60.8 |
| L = 0.88 s (Keshava EASY) | 0.737 | 0.114 / 0.162 / 0.162 | 0.863 | 0.251 / 0.283 | 63.0 / 61.2 (claimed HiFi 91.7) |
| L = 1.86 s (Keshava HARD) | 0.743 | 0.189 / 0.162 / 0.162 | 0.864 | 0.267 / 0.283 | 63.0 / 61.2 (claimed HiFi 91.7) |

The scores here include the f_still hunk's evidence gain; compare R-AI-8. R-AI-4 to R-AI-7 are unchanged.
- **All of the rise comes from a modelling artifact.** With any window of 0.8 s or more, the voice step_start cue at
  s.start + 0.8 s counts as timely for an injected omission, whose trace step lasts only 0.5 s (trace.py lines
  64-66). The person has already moved on by then.
- Check-read cues of wrong_object and wrong_value become late, so their prevention falls (LoFi 0.173 -> 0.162).
- So B-31 must decide the omission rule before it adopts any absolute window. Otherwise R-AI-8 rises for a modelling
  reason, not an evidence one.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `cue_lead_frac`: the 10th percentile of (first
irreversible action - step start) / step duration, and the commit-action delay, every step, arms A and B (B-50). After
B-31, the same annotation gives the absolute window directly: the 10th percentile of first irreversible action - step
start, in seconds.

### 3. in_view_display: null result (stays ASSUMED); one new bracket

**New source: Chan et al. 2024** (`#stat-label-visibility-headcam-chan-2024`; npj Digit Med 7:287, read via PMC OAI
11496812). A GoPro HERO8 at the forehead, tilted downward, 4K at 60 fps, during anaesthesia drug draw-up. A senior
reviewer marked whether the label "was oriented towards the camera and could be read by eye".

| Condition | Syringe | Vial | Pooled (derived) |
|---|---|---|---|
| UWMC, no instructions | 231/265 = 0.872 [0.826, 0.907] | 143/265 = 0.540 [0.479, 0.599] | 374/530 = 0.706 [0.665, 0.743] |
| Harborview, 2 min instruction not to cover labels | 72/72 = 1.000 [0.949, 1] | 32/37 = 0.865 [0.720, 0.941] | 104/109 = 0.954 [0.897, 0.980] |

Wilson 95 % intervals are this worker's.

**Why it does not map.** model.yaml asks for (a) display inside the field and (b) display facing within +/-45 deg,
in at least k_confirm of n read frames, for pipette windows, torque-wrench and tension readouts, a balance, a pH meter
and a thermometer. Chan's rate differs in four ways:
1. **Item class.** It is for wrap-around labels on a syringe barrel or an inverted vial. Choosing syringe, vial or
   pooled for a flat instrument window is a pick inside 0.54-0.87.
2. **Frames.** The reviewer marked a label readable anywhere in the event. That is an upper bound on "in at least k of
   n read frames".
3. **Field.** The GoPro's lens mode and field are not stated (Supplementary Fig. 2, on a host this sandbox cannot
   reach). If its field was much wider than LoFi's 66 x 41 deg, its rate is mostly part (b).
4. **Instruction.** It moves the rate by +0.13 (syringe) to +0.33 (vial). It is a design or procedure variable, so the
   constant should be per tier and per instruction condition.

Part (a) from Zheng 2025 (cycle 3: 0.922 LoFi, 0.949 HiFi rev 2) times Chan's rate gives:
- uninstructed: 0.50-0.80 (LoFi) and 0.51-0.83 (HiFi rev 2);
- pooled: 0.65 / 0.67;
- instructed pooled: 0.88 / 0.91.

The current 0.6 lies inside the uninstructed bracket.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `in_view_display` (B-50): label the set and read
frames and the plunger press for in-field, facing and occlusion, plus the share of steps the wearer looks at the
display. Count over k_confirm of n frames, per tier, and also log whether the wearer was told to present the display.

### 4. assoc_err: null result (stays ASSUMED); one new bracket

**New sources.**

| Source | Number | Why it does not map |
|---|---|---|
| Chan 2024, per-event wrong drug label (`#stat-label-visibility-headcam-chan-2024`) | With a background-reject class: syringe 3/230 = 0.013, vial 1/123 = 0.008, pooled 4/353 = 0.011 [0.004, 0.029]. Without it: vial 21/143 = 0.147, pooled 24/374 = 0.064 [0.043, 0.094]. Background syringes or vials cut accuracy to 98.2-99.2 %; "spurious frames of background syringes and vials may occasionally be mistaken as being in the provider's hand" | 6 of 7 syringe errors went to a same-colour label, so these are look-alike errors as well as neighbour errors. The setting is an operating-room cart, not a tube rack at 9-13 mm pitch. The rate depends on one design feature, the background-reject class, which neither design declares |
| HOI-DETR (`#stat-hand-object-interaction-hoidetr-2026`; arXiv 2606.17384v1 Tables 2 and 8) | 1 - F1inter: 0.093 (Hands23 detector), 0.045 (HOI-DETR), 0.139 (nearest-box rule) | Computed over Hungarian-matched detections on Hands23 images, not conditional on a confirmed label read |

The bracket is 0.011-0.147, and 0.03 lies inside it. Neither design's `ai.channels.text` declares an association
method (background class, hand-object association or nearest box), so no rule selects a row.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `assoc_err` (B-50, the tube-rack protocol, at
least 200 picks per tier).

### 5. bg_read_per_min: null result (stays ASSUMED)

**The simulator's unit** (`assistant/sim/untagged.py` docstring; cycle-4 working-tree model.yaml block): one read is
k_confirm agreeing frame reads on channel 'text' of the expected label of another step of the same procedure, uniform
over the run, at one rate per setting for both tiers.

**Sources read:**
- **EgoTextVQA** (`#stat-egocentric-scene-text-share-egotextvqa`). Of 5,063 three-minute Ego4D clips, 1,800 (0.356)
  had scene text in more than 5 % of frames, and 933 were kept. Most indoor videos have fewer than 200 OCR tokens.
- **BioVL-QR** (`#stat-wetlab-coded-objects-biovl-qr`). Real wet-lab protocols handle 0.85-2.93 coded objects per
  minute, and Micro QR recall is 60.9 %. Codes are read only inside hand-contact boxes, so the paper publishes no
  background count.
- **Land et al. 1999** (p.1315): "fewer than 5% of fixations were to 'irrelevant' parts of the visual field".

**Why null.** None of these counts reads that pass a vote and match another step's label. The real rate depends on
three things the designs have not declared: the crop or region rule (B-57(5), B-76(3)), the confidence gate and the
de-duplication rule. The simulator's procedures carry 0.10-0.71 labelled steps per minute (wet lab) and 0-0.10
(hangar). At 0.5 per minute, AM-1's single label gets 13-27 background reads per run. Scout 4 (cycle 4) and the
cycle-3 scout found no per-minute rate either.

**Replacement measurement** (B-50; a new row for pilot-protocol 7.3, for its owner):

| Constant | Now | Pilot measurement | Arm | Planned n | Cross-reference |
|---|---|---|---|---|---|
| `bg_read_per_min` (per setting) | 0.5, ASSUMED | From the engine's observation log (B-11 jsonl) against the annotated step timeline (5.3): confirmed label reads, after the design's k-of-n vote, whose string is the expected label of a step other than the one under way, per minute of procedure time, per setting. A repeat of the same string counts once until it has been absent for at least N s (N fixed in the preregistration). Also log reads per labelled item in view, so the model can become per item. Camera- and pipeline-dependent, so LoFi only. The 1 fps head-frame log (1152 x 648) is too coarse to re-read 2 mm labels (about 5 px), so the count must come from the engine's own reads | A and B | all sessions; about 720 wet-bench minutes (48 x about 15 min) give about +/-0.05 per min at 0.5 per min (Poisson, derived) | B-50 |

An offline proxy before the pilot: re-read BioVL-QR's videos (zenodo, not reachable here) with the design's reader,
counting confirmed reads of objects not in hand contact per minute. It would map to lab_bench only.

### 6. defocus_px_factor: replacement specification (stays ASSUMED; inert)

No procedure read is closer than 300 mm, against `camera.min_focus_mm` 100 in both designs, so the constant cannot act.
Engineer specification for when a read falls inside the closest focus:
- Replace `px *= DEFOCUS_PX_FACTOR` in `perception._px` with the thin-lens blur circle at the closest focus d_f:
  `c = (f^2 / N) (d_f - d) / (d (d_f - f))`.
- Take `sigma_px = c / pixel / 4`, the second moment of a uniform disk.
- Then `px_eff = px / sqrt(1 + (sigma_px / 0.713)^2)`, the B-14 equivalent-size relation (s0 0.713 px,
  bench/results/ocr_degrade.json, already in the model.yaml note).

LoFi inputs: `data/sensing-compute-power.yaml#rpi-camera-module-3` focal_length_mm 4.74, f_number 1.8, pixel_um 1.4.
That gives c = 10.4 px and a factor of 0.26 at 90 mm, as the note states. HiFi's IMX378 lens focal length and
f-number are not in `data/hifi-parts.yaml` (designer follow-up). Replacement measurement: the printed-chart bench at
50-90 mm in the model.yaml src (B-52).

## Proposed model.yaml hunk (apply in cycle 5)

Replace the `f_still` block of `assistant/sim/model.yaml` with the block below. The cycle-4 simulator item does not
touch `f_still` (its working-tree diff changes `in_view_display`, `assoc_err`, `asr_ok_over_spec` and `cue_lead_frac`
and adds `bg_read_per_min`), so the block should apply unchanged at cycle-5 HEAD.

**Preconditions for the cycle-5 owner:**
1. **Inert.** Log the grade gain as evidence-only non-progress in both tiers unless B-46 lands first or the engineer
   change in Finding 1 lands with it. Under B-46 it earns nothing until then.
2. **Fresh run.** Re-run at cycle-5 HEAD: 100 runs, seed 7, both tiers, at 0.42 / 0.84 / 1.0. Confirm the sims are
   still byte-identical. If they are not, the engineer change has landed; report R-AI-4..8 instead.
3. **Inputs.** Recompute the read mean if a design changes `camera.exposure_ms` (the critical speeds scale as
   4 ms / exposure) or the procedure set changes a label's size or distance.

```yaml
f_still:
  v: 0.84
  src: "derived: share of head angular-velocity samples below each camera text read's critical speed, from the only printed head-speed distribution of a manual maintenance task found: Wrench (VR car-mechanic training, three maintenance operations on a car; HTC Vive Pro 2 headset, 33 volunteers, 45 h), combined pitch and yaw angular velocity at a 4 ms window, P50 10 deg/s, log-normal shape 1.38, loc 0, scale 10.20 deg/s, KS 0.01 (https://arxiv.org/pdf/2407.02636v2 Table III row E; data/sim-model-constants-c4.yaml#stat-head-angular-velocity-xr-mobility-2024.wrench_lognorm_shape, data/sim-model-constants-c4.yaml#stat-head-angular-velocity-xr-mobility-2024.wrench_lognorm_scale_dps). Critical speed: this simulator's blur step (a moving frame keeps its read rate while blur < blur_frac_max x character height, blur = head rate x exposure x px/deg) holds below 0.38 x character angle / exposure, independent of pixels per degree; at the 4 ms exposure of both designs that is 27.2 deg/s for 2.0 mm at 400 mm (assistant/procedures/wl1_qpcr.yaml) and 3.0 mm at 600 mm, up to 96.8 deg/s for 8 mm balance digits at 450 mm (data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wcrit_dps_smallest_label, data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wcrit_dps_largest_read). Value: the mean of the log-normal CDF at each read's critical speed over the 36 object labels and value displays of the scored procedures, each once, 0.838 (per read 0.761 to 0.948; 0.829 over the 29 reads HiFi takes by camera) (data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wrench_share_below_wcrit_read_mean). Mapping: the whole-task share is used for the share during reads as its lower bound: reading is a head-stabilised activity (https://arxiv.org/pdf/2504.13060 Sec. 4.2.2) and seated monitor reading gives head yaw velocity -1.6 +- 3.6 deg/s (data/requirement-sources.yaml#reqsrc-poudel-2023-reading-head-velocity.head_yaw_spread_dps), far below the 27-97 deg/s critical speeds, so frames during a label read are expected to be slower than the task's average frame"
  note: "Was 0.5 (ASSUMED: no source). Re-sourced in cycle 4 (side item sim-model-constants-c4, research/sim-model-constants-c4.md Finding 1). Inert in current runs at any value: perception.p_text_frame evaluates the moving share at reference.read_head_rate_dps (10 deg/s), where blur is 10 x 0.004 / 0.2865 = 0.14 of the smallest character, below blur_frac_max 0.38, so moving_ok = 1 and the per-frame success is q whatever f_still is (sim outputs byte-identical at 0, 0.42, 0.5, 0.84 and 1.0 on both tiers; seed 7, 100 runs, git archive of HEAD 1eccb8a). Under a per-tier, sensitivity-weighted model grade (B-46) this constant earns neither tier anything until the engineer change below lands; before B-46, its grade gain is evidence-only non-progress in both tiers. Engineer followup (makes it live, research/sim-model-constants-c4.md Finding 1): give the moving share a head rate above the blur step (moving_ok = 0.2 for the 1 - f_still share), or replace f_still and read_head_rate_dps by the per-read share F(0.38 x character angle / exposure) from this log-normal. Preview of that change (private scratch copy with perception.py patched, not part of this block; seed 7, 100 runs): with moving_ok = 0.2, f_still 0.5 gives LoFi R-AI-4 / 5 / 8 0.790 / 0.667 / 0.690 (claimed 88.9 -> 88.8) and HiFi 0.861 / 0.817 / 0.841 (91.6 -> 91.2); f_still 0.84 gives LoFi 0.811 / 0.711 / 0.733 and HiFi unchanged (byte-identical); the per-read form gives LoFi 0.813 / 0.695 / 0.717 (R-AI-6 0.93) and HiFi 0.862 / 0.826 / 0.848, against 0.813 / 0.707 / 0.729 and 0.868 / 0.831 / 0.851 today. So once the code reads it, the value matters (0.5 would put LoFi R-AI-8 below its 0.7 target), and the per-read form is the better model: the mean 0.84 overstates the 2 mm labels on which wrong_object errors sit. Mapping limits: a VR headset in a virtual garage, not a bench or hangar; the samples cover the whole task (walking round the car, turning to tools), not only reads, so 0.84 is a lower bound for reads if label reads are head-stabilised as reading is (not measured for glance reads during manual work); the log-normal fit over-predicts the tail (fit P98 174 and P99 253 against the printed 158 and 197 deg/s) but its KS statistic 0.01 bounds its error in the 27-97 deg/s range used. Variants: 0.76 at the smallest-character reads alone; 0.82 if the 13 object labels with lower-case words are held to the x-height half point (0.29 of the cap height, blur_frac_max class caveat); the two game applications in the same table give 0.77 (Half-Life: Alyx) and 0.73 (Pistol Whip); a scout's digitisation of the Aria Pilot Dataset CDF (general egocentric activity) gives 0.73 at 27.2 deg/s (UNVERIFIED figure read). The critical speeds scale as 4 ms / exposure: recompute if a design changes camera.exposure_ms or a procedure changes a label size or distance. Replace with: the B-50 IMU bench (research/pilot-protocol.md 7.3: the LoFi pilot kit has no head IMU): 200 Hz gyro on the glasses frame and the design's head camera, n >= 10 operators x 2 procedures (wl1, am2); mark each label-read event on the video; f_still = share of gyro samples below that read's critical speed (0.38 x character angle / exposure; 27.2 deg/s for a 2 mm character at 400 mm and 4 ms) within the read's frames, averaged over reads, bootstrap 95% CI over operators (the earlier text's 5 deg/s split is not the simulator's quantity)."
```

**Text-only additions for the four null results** (append to the note of the block at cycle-5 HEAD; no value or src
change, so no run is needed):
- `in_view_display` note, append: "Cycle 4 (side item sim-model-constants-c4): Chan et al. 2024
  (data/sim-model-constants-c4.yaml#stat-label-visibility-headcam-chan-2024; forehead GoPro tilted down, drug
  draw-up) found the label oriented to the camera and readable in 0.872 of syringe and 0.540 of vial events without
  instructions, and 1.00 and 0.865 after a 2 min instruction not to cover labels. Times part (a) this gives 0.50-0.83
  uninstructed. Item class, any-frame judgement and an unstated field keep it from mapping; instruction is a design
  variable (research/sim-model-constants-c4.md Finding 3)."
- `assoc_err` note, append: "Cycle 4: per-event wrong-label rate from a head camera 0.011 with a background-reject
  class and 0.064 (pooled) or 0.147 (vials) without
  (data/sim-model-constants-c4.yaml#stat-label-visibility-headcam-chan-2024); hand-object interaction error 0.045-0.139
  over matched detections (data/sim-model-constants-c4.yaml#stat-hand-object-interaction-hoidetr-2026). Bracket
  0.011-0.147; no design declares an association method, so no row applies (research/sim-model-constants-c4.md
  Finding 4)."
- `cue_lead_frac` note, append: "Cycle 4: Loft et al. 2013 Table 1
  (data/sim-model-constants-c4.yaml#stat-pm-aid-timing-loft-2013): a cue at the due moment cut PM error 0.12 -> 0.01
  and 0.38 -> 0.04, acted on in 2.4-4.6 s. A private B-31 preview with lead = s.start + 0.88 / 1.86 s raised R-AI-8
  (LoFi 0.729 -> 0.737 / 0.743, HiFi 0.851 -> 0.863 / 0.864) only through omission cues made timely by the 0.5 s
  omission trace step (research/sim-model-constants-c4.md Finding 2): decide the omission rule first."
- `bg_read_per_min`: replace the src text after "ASSUMED:" with "no published rate of another step's label read by a
  head camera per minute of bench or hangar work (sources checked in cycles 3 and 4:
  research/sim-model-constants-c4.md Finding 5). Replace with: from the B-50 pilot's engine observation log against
  the annotated step timeline, confirmed label reads (after k-of-n) whose string is the expected label of a step other
  than the one under way, per minute of procedure time, per setting, a repeat of the same string counted once until
  absent for N s (preregistered), Poisson 95% CI; LoFi only". The src keeps the word ASSUMED and grades 0.

## Rules-changes draft (for the cycle-5 log, Rule 3)

**Changed constant: `f_still`.**

| | v | src | Grade |
|---|---|---|---|
| Old | 0.5 | "ASSUMED: no source gives the share of frames during a label read ..." | 0 |
| New | 0.84 | "derived: share of head angular-velocity samples below each camera text read's critical speed ... (https://arxiv.org/pdf/2407.02636v2 Table III row E; data/sim-model-constants-c4.yaml#...)" | 0.5 under both HEAD's and the cycle-4 working tree's grader |

**Private before/after** (HEAD 1eccb8a copy, this item's data file overlaid, 100 runs, seed 7):

| | Before (HEAD) | After (f_still hunk) |
|---|---|---|
| sim_model_grade | 0.267 (4.0 / 15) | 0.300 (4.5 / 15) |
| LoFi score / claimed | 62.6 / 88.9 | 63.0 / 88.9 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.813 / 0.707 / 0.97 / 3.5 / 0.729 | identical (sim_lofi.json byte-identical) |
| LoFi ask_probability_matching recall | 0.604 | 0.604 |
| HiFi score / claimed | 60.8 / 91.6 | 61.1 / 91.6 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 | identical (sim_hifi.json byte-identical) |
| HiFi ask_probability_matching recall | 0.626 | 0.626 |

- **Live?** No, in neither tier: the output is byte-identical at 0, 0.42, 0.5, 0.84 and 1.0.
- **Where the gain comes from.** All of the score gain is evidence credit: +0.033 sim_model_grade, half of R-AI-4..8's
  confidence.
- **After the P4b switch.** With 16 constants and `asr_ok_over_spec` derived, the grade would read 4.5 / 16 = 0.281
  before and 5.0 / 16 = 0.3125 after (arithmetic, not run).

## Rule 7 cut-down

The item asked for at least two constants at the ready-hunk stage. One reached it (`f_still`), and it is inert. The
other four are documented null results:
- **cue_lead_frac** needs the B-31 redesign and the pilot annotation.
- **in_view_display** and **assoc_err** need a stated item class or association method from the designs, or the B-50
  measurements.
- **bg_read_per_min** needs the B-50 engine-log count.

The remainder goes to the backlog as the follow-ups listed in the item report. The expected effect "+0.3 LoFi /
+0.2 HiFi per constant applied" is reached once, by an inert constant.

## Implications

- **LoFi.** No simulated change from the hunk. Once `p_text_frame` gives the moving share a real speed, the 2 mm
  labels at 400 mm become the binding reads. At the sourced head-speed distribution about 24 % of their frames would
  blur past the step at 4 ms. A shorter exposure (2 ms doubles every critical speed) or larger tube labels would
  matter more than any model constant. The pilot kit has no head IMU, so f_still is not retired by the pilot.
- **HiFi.** Same simulated status. Its connected tools take 7 value reads off the camera, so its camera-read mean is
  0.83. Whether a design instructs the wearer to present displays, and declares a background-reject class for labels,
  is the cheapest lever on the two live camera constants (`in_view_display`, `assoc_err`): Chan 2024 moves visibility
  by +0.13 to +0.33 with a 2 min instruction and the wrong-label rate from 0.064 to 0.011 with a background class.

## Open questions

1. **Lower bound as the value (integrator).** f_still's 0.84 is a whole-task share used as a lower bound for frames
   during reads. Is that a mapping, as the cycle-1 cue_prevention precedent was graded, or a pick at a bracket's end
   (ASSUMED)?
2. **Empirical Wrench share.** The raw dataset (zenodo records/10836884) would give the empirical share below each
   critical speed, and possibly the share during the maintenance operations alone. This needs zenodo.org allowed.
3. **Head speed during label reads at work.** No source measures it. The B-50 IMU bench (200 Hz gyro plus the head
   camera, marked read events) is the only route found. Hansson et al. 2006 (assembly, head-velocity percentiles)
   needs core.ac.uk or lup.lub.lu.se. Gaze-in-the-Wild per-task head speeds need www.cis.rit.edu.
4. **B-31 omission rule (engineer).** Can an omitted step emit a timely step_start cue? Its trace step is 0.5 s and
   the voice cue arrives at 0.8 s. Any absolute window of 0.8 s or more credits omission prevention otherwise.
5. **Chan 2024 field of view.** The lens mode and tilt are in Supplementary Fig. 2 on static-content.springer.com, not
   an allowed host. They would split Chan's rate into parts (a) and (b).
6. **Design declarations.** Neither design declares a text-channel association method or a "present the display"
   instruction. Each would let assoc_err or in_view_display map to a stated Chan row (designers).
7. **BioVL-QR videos** (zenodo doi 10.5281/zenodo.14703910) would allow an offline count of not-in-hand reads per
   minute at a real bench. This needs zenodo.org.
8. **HiFi lens data.** The IMX378 module's focal length and f-number for the thin-lens defocus specification are not
   recorded (designer, `data/hifi-parts.yaml`).

## Sources

1. Marinšek, De Kunst, Callebaut, De Strycker, Van der Perre, MmWave for Extended Reality: Open User Mobility Dataset, Characterisation, and Impact on Link Quality, https://arxiv.org/pdf/2407.02636v2 (Tables II-III, Sec. II-III, Fig. 9). Seen 2026-12-05.
2. Aria Pilot Dataset / Imaging for All-Day Wearable Smart Glasses, https://arxiv.org/pdf/2504.13060 (Sec. 4.2.1-4.2.2; via data/requirement-sources.yaml). Seen 2026-12-05 (record).
3. Poudel et al. 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC10080958/ (via data/requirement-sources.yaml). Seen 2026-12-05 (record).
4. Poletti, Aytekin, Rucci 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4733666/ (via data/requirement-sources.yaml). Seen 2026-12-05 (record).
5. Chan, Nsumba et al. 2024, npj Digit Med 7:287, https://www.nature.com/articles/s41746-024-01295-2, full text via https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:11496812&metadataPrefix=pmc. Seen 2026-12-05.
6. Darkhalil and Damen 2026, Improving and Evaluating Hand-Object Interaction Detection, https://arxiv.org/pdf/2606.17384v1 (Tables 2, 5, 8). Seen 2026-12-05.
7. Loft, Smith, Remington 2013, https://pmc.ncbi.nlm.nih.gov/articles/PMC4428576/ (Table 1, Method; PMC OAI). Seen 2026-12-05.
8. Keshava et al. 2024, https://pmc.ncbi.nlm.nih.gov/articles/PMC11537419/ (via data/sim-live-constants.yaml). Seen 2026-12-05 (record).
9. Land, Mennie, Rusted 1999, copy at https://raw.githubusercontent.com/robots-that-learn/robots-that-learn.github.io/main/resources/teamaking-land-mennie-rusted-1999.pdf (p.1315). Seen 2026-12-05.
10. EgoTextVQA, https://arxiv.org/pdf/2502.07411v2 (Sec. 3.1, p.4). Seen 2026-12-05.
11. BioVL-QR, https://arxiv.org/pdf/2404.03161v3 (Sec. 3.1, Tables 2-3). Seen 2026-12-05.
12. Zheng et al. 2025 eye-in-orbit statistics (via data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025 and research/sim-live-constants.md Finding 2). Seen 2026-12-05 (record).
13. Scout-only context, not re-read by this worker: Sullivan et al. 2021 (https://pmc.ncbi.nlm.nih.gov/articles/PMC7961111/), Kothari et al. 2020 Gaze-in-the-Wild (https://pmc.ncbi.nlm.nih.gov/articles/PMC7018838/), Balogh et al. 2019 (https://pmc.ncbi.nlm.nih.gov/articles/PMC6444852/), Aria Fig. 23 digitisation (UNVERIFIED).
