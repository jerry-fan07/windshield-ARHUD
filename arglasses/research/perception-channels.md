# Perception-channel quality: published egocentric results mapped onto the simulator's ai.channels parameters

- **Topic:** what published step recognition, hand and tool-tip localisation, zone detection, small-object counting, defect checks, voice confirmation and connected-tool results say about the 12-13 `ai.channels` values each design feeds the simulator (`assistant/sim/perception.py`), and what range each track can honestly claim.
- **Date researched:** 2026-12-04
- **Role:** researcher (item `perception-channel-records`, backlog B-12)
- **Cycle:** 1
- **Method note (read first):** four scouts searched and read the primary papers; this worker re-read every decisive number from the primary PDF or full text on 2026-12-04 (arxiv.org, openaccess.thecvf.com, the PMC OAI API, api.crossref.org, platform.claude.com) and used no web searches. Marks in the evidence tables:
  - **R** = re-read by this worker today from the cited page and table.
  - **S** = re-read today by a scout from the primary source, not re-read by this worker.
  - **E** = search-engine extract only (host refused or unreachable): `UNVERIFIED`.
  - **VB** = re-read on 2026-12-04 by verifier B (verification side lane) from the primary source at the page or table named in the row.
  - `derived` = arithmetic in this note (formulas given); `ASSUMED` = a design guess.
  - www.sartorius.com answered "Access Denied" to curl and did not resolve for WebFetch, so the Sartorius facts stayed S; verifier B reached it later the same day and re-read the Picus 2 page and the Cubis manual (F8, VB).
  - **Fixer pass (same day):** three red-team lenses reviewed this note. The fixer re-read the decisive pages again (HoloLens 2 Eq. 9, MMAD Table 8, HoloCount Table 3, PROVIA Table IV, IndustReal Eqs. 5-7, STTAR p. 3, the WHO audit's scoring method, the Gemini cookbook line 223) and corrected count.fp, detail.fp, the HoloLens 2 speech figure, the well-error model, the PPV check and the what-if run. The cycle report is `cycles/c001/perception-channel-records.md`.
- **Structured records:** `data/perception-channels.yaml` (23 records). Spec keys `recall`, `fp_per_min`, `sigma_mm`, `min_px`, `fp`, `compliance`, `p` match the simulator's channel keys, so a design can cite e.g. `data/perception-channels.yaml#chan-step-ondevice-psr.recall`. Every value mapped from another metric is tagged `UNVERIFIED` with a `derived: ... from <URL>` src. Values nobody publishes are stored as `v: null`, `src: "not published ..."`.

## Summary

Every `ai.channels` value in both designs is ASSUMED. Published results support some, refute others.

- **Step.** Per-procedure recognisers reach step F1 0.88-0.90 on toy assembly (about recall 0.88, 0.12 false events per step), reporting steps 15-22 s after completion. Zero-shot VLMs find 43% of egocentric steps; nobody publishes their false-detection rate.
- **Well.** Markerless hand tracking gives sigma 5-10 mm. A tool fiducial gives a 2.45 mm per-event error, which the simulator's independent frames need as 2.89 mm; HiFi well alerts then exceed its false-alarm target.
- **Count and detail.** A whole frame downscaled to 640 or 1024 px puts min_px near 87-102 sensor px; sensor-resolution crops give 14-19. A VLM always answers, so count.fp is 1.0 without abstention. MLLM false-reject rates are 0.08-0.61 (median 0.30).
- **Voice.** Per-item confirmation runs 0.74-0.95. No HoloLens 2 recognition rate is published.
- **Tool.** The field delivery rate is not published.

## Findings

Design values at HEAD: `designs/lofi/params.yaml` and `designs/hifi/params.yaml`, `ai.channels`, all ASSUMED. The rev 1 designs written concurrently in this cycle change some of them; LoFi rev 1 already cites this file (voice 0.74, step recall 0.433, zone fp 0.32, count 19 / 0.24, detail 19 / 0.11). "Current" below means HEAD unless it says working tree.

| Parameter | LoFi | HiFi |
|---|---|---|
| step.recall / fp_per_min | 0.6 / 0.1 (path vlm) | 0.85 / 0.03 (path fast) |
| voice.compliance | 0.85 | 0.9 |
| well.sigma_mm | 3.0 (well_alerts false) | 1.0 (well_alerts true) |
| zone.recall / fp_per_min | 0.5 / 0.05 | 0.85 / 0.01 |
| count.min_px / fp | 15 / 0.05 | 12 / 0.02 |
| detail.min_px / fp | 14 / 0.03 | 10 / 0.02 |
| tool.p | no connected tools | 0.99 |

### F1. Step recognition (`ai.channels.step`)

**How the simulator uses it** (`perception.py`, `Perception.observe`: the step-recogniser block and the spurious-step-recognitions block):
- `recall` is the chance of one `step_seen` per performed step, emitted at 30-90% of the step plus the path latency. Published recognisers report a step 15-22 s **after** completion (`psr_delay_s` in the PSR records), so a cited recall with path `fast` (about 0.1 s) credits detections earlier than any published recogniser makes them. The simulator has no separate step-channel latency (open question 13).
- `fp_per_min` is a Poisson rate over the whole run. Each spurious `step_seen` lands on a step within ±2 of the current one.
- The engine ignores jumps of more than `max_jump` = 3 (`assistant/engine.py`, `Policy`).
- With `trust_sequence` false (both designs), a `step_seen` never raises an ALERT, so spurious events add no false alarms (R-AI-6). They do two other things:
  - They mark the step seen, which satisfies the `step` check of a step-only step and suppresses its ASK. The program has 24 step-only steps; WL-1 `seal` (verified at `load`, error mode `omit_seal`) is the one checked at a gate, so a spurious event there can hide the omission.
  - They advance the current step and fire the gates and cues of every step skipped, so ASKs come earlier.
  - Fixer rerun (LoFi working-tree design, 300 runs per procedure, seed 7), varying only step.fp_per_min 0 / 0.1 / 0.3: recall 0.835 / 0.852 / 0.869, before-commit 0.699 / 0.728 / 0.754, asks/h 4.25 / 4.72 / 5.47, FA/h 0.66 / 0.67 / 0.63. **The simulator rewards a higher step fp_per_min** except through asks/h. That is a simulator issue for `assistant/` (open question 13), and a reason not to accept a step fp_per_min chosen to raise the score.

**Evidence**

| Source | Task, domain | Sensor / compute | Metric | Value | Read | B-16 agrees? |
|---|---|---|---|---|---|---|
| IndustReal B3 [1] Table 4 p. 8 | Step recognition (PSR), toy car assembly | HoloLens 2 RGB at 10 fps; YOLOv8-m assembly-state detector + PSR logic, 178 fps on V100 (p. 8) | POS / F1 / delay | All recordings 0.797 / 0.883 / 22.4 s. With errors 0.731 / 0.816 / 20.4 s | R | Yes (`industreal-dataset`) |
| IndustReal [1] p. 7, p. 3 | Step-event rate | n/a | Completions, hours | 724 correct completions (8.6 ± 1.2 per recording), 84 videos, 5.8 h. 35 videos (42%) contain an error | R | n/a |
| STORM-PSR [2] Table 1 p. 14 | Same task, IndustReal; also MECCANO | 75.1 fps on A100 (detector stream alone 284.8 fps, p. 19) | POS / F1 / delay | IndustReal 0.812 / 0.901 / 15.5 s. MECCANO 0.377 / 0.497 / 88.6 s | R | CONFLICT: re-reports the B3 baseline as F1 0.891, delay 21.0 s |
| BaGLM [5] Table 1 p. 8; R@1 defined p. 4 | Zero-shot online step localisation | InternVL2.5-8B on 2-s segments (0.5 fps); about 2.1 s per segment on H100 (p. 18) | Recall@1 | Ego4D Goal-Step 43.3; HT-Step 57.4; CrossTask average 59.8; COIN 51.0 (raw VLM 47.9, p. 16) | R | n/a |
| Pro2Assist [6] p. 21, p. 18, p. 17 | Proactive step tracking on smart glasses | Qwen3-VL-4B with LoRA; RayNeo X3 Pro streaming to a back end; 4.51 s per inference on Jetson Orin; glasses 2.2 W | Step-Acc (per inference moment, defined p. 15) | Unseen real-world tasks 82.2%. Curated set 93.6%, with missed and false detection each below 8%. VideoLLM-online baseline 32.6% | R | n/a |
| Vid2Coach [4] Table 2 p. 10 | Progress monitoring, 6 actions / 90 frames, blind and low-vision cooks | Gemini 2.0 every 5 s on the 5 latest frames at 1 fps (p. 8); Meta glasses (narrow FOV) vs GoPro (wide FOV) | Per-frame 3-class accuracy | Narrow: punctual 0.53, iterative 0.60, durative 1.00. Wide: 0.73, 0.80, 1.00. Instruction-text prompt 0.20-0.47; CLIP 0.13-0.40 | R | n/a |
| EgoInstruct [7] Table 6 p. 7 | Offline whole-video step segmentation, 4 tasks | Aria glasses; Gemini-2.5-pro zero-shot | F1@10 / @25 / @50, Edit, Acc | Video only 81.8 / 73.5 / 55.2, Edit 81.6, Acc 62.8. With audio and text 95.6 / 92.5 / 85.6 | R; VB | n/a |
| PROVIA [3] Table IV p. 8 | Online mistake alarms on complete trials | Frozen DINOv2 ViT-S/14 at 8 Hz (p. 5) | Share of all mistakes alarmed at 0.1 / 0.5 / 1.0 false alarms per minute | CaptainCook4D 0.154 / 0.600 / 0.839 (test FA 0.075). IndustReal 0.098 / 0.392 / 0.667. HoloAssist 0.034 / 0.124 / 0.210. Controls that use only step index or time: 0.090-0.294 at 0.1 | R | n/a |
| PREGO [8] Table 2 p. 7 | Online mistake class, Assembly101-O | MiniRoad + LLaMA | P / R / F1 | 27.8 / 84.1 / 41.8 (about 2.6 false flags per true flag, derived) | VB | Yes (`prego-online-benchmarks`) |
| DTGL [9] Table 3 p. 9 | Same, recognised steps (DO (Ours)+, predicted action sequences) | MiniRoad | Mistake-class P / R / F1 | 22.5 / 37.3 / 28.1 | VB | Yes (`dtgl-task-graph-learning`) |
| HoloAssist [12] Table 7 p. 8 | Fine-grained mistake detection, about 6% mistakes (p. 7); evaluated on 10% of the data | HoloLens 2 | Mistake-class precision; F-score (a single column for the model, not per class) | Mistake precision 9.68-12.96% for trained models (the random baseline scores 15.00%, so "9.7-15.0%" mixed in the baseline); best F-score 40.19 (hands-only model, mistake precision 12.5%, recall 31.25%) | VB (corrected) | Yes (`holoassist-dataset`) |
| EgoPER [11] Table 3 p. 6 (repeated in Table 5); AMNAR [14] Table 1 p. 6 | Offline error detection, all five EgoPER tasks | Whole-video segmentation | EDA / AUC | EgoPED 57.0 / 62.0; AMNAR 64.4 / 68.5 | VB | Yes |
| Ego-Exo4D [48] Table 6 p. 31; EgoWild [49] Tables I-II p. 5; IndustReal action recognition | Trimmed keystep or verb classification | Various; EgoWild MoViNet-A0 at 50 fps and 2.4 W on a Jetson Nano (abstract) | Top-1 | 31.0-41.5% ego keystep, val and test (Ego-Exo4D); MoViNet-A0 62.2-64.2% seen / 39.3-40.7% unseen kitchens offline, 62.2 / 39.6% streaming (EgoWild); 65.25% over 75 classes (IndustReal MViTv2 RGB, [1] Table 2 p. 7) | VB (IndustReal value R) | n/a |

**Mapping arithmetic** (derived; tags in the records):
- PSR F1 is a harmonic mean over step-completion events: F1 = 2PR/(P + R).
  - Precision and recall are never published separately.
  - Any recall in [F1/(2 − F1), 1] fits a given F1.
  - The stored point is P = R = F1.
- False step events per true step: fp_per_step = R(1 − P)/P. At P = R this is 1 − F1.
- `fp_per_min = fp_per_step × r_step`, where r_step is the step rate.
  - IndustReal: 724 / (5.8 × 60) = 2.08 steps/min. PROVIA's 38.3 s median step interval gives 1.57.
  - Program: 66 steps in 190.5 min at mid-range `dur_s` over `assistant/procedures/*.yaml`, i.e. 0.346 steps/min. Per procedure: AM-4 0.18, AM-3 0.20, AM-1 0.25, AM-2 0.31, WL-4 0.44, WL-1 0.60, WL-3 0.64, WL-2 1.39.

| Recogniser | Recall (P = R) | Recall range | fp_per_step | fp_per_min at 2.08 steps/min | fp_per_min at 0.346 steps/min |
|---|---|---|---|---|---|
| B3, all recordings | 0.883 | 0.79-1.0 | 0.117 | 0.24 (0-0.55) | 0.041 |
| B3, error recordings | 0.816 | 0.69-1.0 | 0.184 | 0.38 | 0.064 |
| STORM-PSR | 0.901 | 0.82-1.0 | 0.099 | 0.21 | 0.034 |

PSR reports each step completion at most once, so its false positives scale with steps, not with time. The simulator draws `fp_per_min` over run time, so a design should state the step rate it assumed.

**Recommended range** (derived and UNVERIFIED unless a record is cited):
- **LoFi** (cloud or local VLM at ≤ 1 fps, Pi-class compute):
  - recall 0.43 zero-shot on egocentric video (BaGLM, Ego4D Goal-Step); 0.57-0.60 on third-person how-to video (HT-Step, CrossTask). 0.82 only with a self-hosted LoRA-fine-tuned Qwen3-VL-4B and per-procedure data (Pro2Assist: 0.49 s on an RTX 5090, 4.51 s on a Jetson Orin), which is neither the LoFi cloud path nor a Pi. **HEAD's 0.6 is optimistic for a zero-shot cloud VLM**; the working-tree LoFi rev 1 cites 0.433.
  - fp_per_min: not published for any VLM. 0.1 is unsupported, but it only matters as silent events (F2), and in the simulator a higher value does not cost score (above).
- **HiFi** (on-device detector on Orin NX, trained per procedure):
  - recall 0.80-0.90 on clean runs and 0.69-0.82 on runs with errors. **Current 0.85 is plausible only with per-procedure training data**, which do not exist yet for wet-lab or hangar tasks, **and only with a step latency of 15-22 s after completion**, which the simulator cannot express today.
  - fp_per_min 0.03-0.07 at the program's step rate, or 0.2-0.4 at IndustReal's. **Current 0.03 is at the optimistic end.**
- No paper gives a Jetson Orin NX frame rate for an online step recogniser.
  - The only Orin figure found is Pro2Assist's 4.51 s per VLM inference.
  - YOLO26m FP16 at 11.66 ms on our Orin NX (`data/procedural-error-detection-ai.yaml#yolo26-orin-nx`) suggests a B3-class detector fits at 10 fps (derived).

### F2. The PPV check: is LoFi's step fp_per_min 0.1 (6 per hour) acceptable?

`data/procedural-error-detection-ai.yaml#stat-ppv-low-base-rate-alerts` gives PPV = p·sens / (p·sens + (1 − p)(1 − spec)). At a 2% per-step error prior and sensitivity 0.8, PPV 0.75 needs at most 0.00544 false events per step (specificity ≥ 0.9946). That record states it at 60 steps/h (0.33 false alarms per hour); our procedures run at 0.346 steps/min = **20.8 steps/h** (F1), which allows at most **0.0019 per minute (0.11 per hour)**.

- At the program's 20.8 steps/h, 0.1 false events per minute is 0.289 per step: specificity 0.71, PPV = 0.016 / (0.016 + 0.98 × 0.289) = **0.053** (derived). At the 60 steps/h used in the record it would be 0.14.
- Published on-device PSR does no better per step: fp_per_step 0.117 gives PPV 0.12 at any step rate.
- PROVIA [3] measures the same thing directly. At 0.1 false alarms per minute, video-based detectors alarm on 10-26% of mistakes (CaptainCook4D, IndustReal) and 1-3% (HoloAssist). Controls that never look at the video alarm on 9-29%.
- So 6 spurious step events per hour are tolerable **only** as silent events: `trust_sequence` false, which drives gate timing and cues. They are not tolerable as spoken "you skipped a step" alarms. At 6/h such alarms would by themselves exceed the LoFi R-AI-6 target (2.0/h).
- Both designs keep `trust_sequence` false today. Any design that turns it on must cite a channel with fp_per_min ≤ 0.0019 (0.11/h) at our 20.8 steps/h (0.005/min only at 60 steps/h). No published vision recogniser reaches either.
- The zone, count, detail and well channels raise ALERTs directly (`engine.py`), so their `fp` and `fp_per_min` values do feed R-AI-6 (F10).

### F3. Tip-over-well localisation (`ai.channels.well.sigma_mm`)

**How the simulator uses it** (`Perception.observe`, plate-wells block):
- `p_frame = erf(4.5 / (sigma·√2))²`: both axes inside half the 9.0 mm pitch (`data/display-human-factors.yaml#ansi-slas-microplate-standards`).
- A reading needs 2 of 3 frames, and the 3 frames are drawn **independently**.
- `p_wrong = 0.5 × P(≥ 2 of 3 frames outside)`.
- A wrong reading raises an ALERT only if `well_alerts` is true (HiFi).
- **Per-event errors.** Every published error below is per event: a static per-position offset (Quest 2), a per-touch error (HoloLens 2), a placement error per insertion (STTAR). Frames within one dispense share that bias, and a 2-of-3 vote cannot average it out; then p_ok = p_frame and p_wrong = 0.5 × (1 − p_frame).
  - Below about 4.3 mm (p_frame > 0.5) independence is optimistic. At 2.45 mm a per-event error gives p_ok 0.87 and p_wrong 0.064, not 0.955 / 0.023. The simulator reproduces p_wrong 0.064 at sigma **2.89** mm, which `chan-well-marker-tool.sigma_mm` now stores (derived; verifier A corrected 2.4 / 2.84, since 3.07 / 1.253 = 2.45).
  - Above about 4.3 mm independence is conservative: at 4.9 mm it gives p_wrong 0.32 against 0.29 per event, so the hand-pose records keep their sigma.
  - For p_wrong 0.005 a per-event sigma of about **1.6 mm** is needed (2.07 mm if frames were independent).

| sigma (mm) | 1 | 2 | 2.4 | 3 | 4 | 5 | 7 | 10 |
|---|---|---|---|---|---|---|---|---|
| p_ok | 1.000 | 0.993 | 0.962 | 0.844 | 0.570 | 0.351 | 0.134 | 0.040 |
| p_wrong | 0.000 | 0.003 | 0.019 | 0.078 | 0.215 | 0.325 | 0.433 | 0.480 |

**Evidence**

| Source | Task, domain | Sensor | Metric | Value | Read |
|---|---|---|---|---|---|
| Abdlkarim 2023 [15] | Static fingertip on table targets 52-80 cm from a fixed HMD tilted 35° down; Qualisys ground truth | Meta Quest 2 hand tracking | Mean 3D Euclidean error | Central targets 7.9 mm (SD 3.9); peripheral 13 mm; overall 11 mm; joint angle 9.6° | R |
| HOT3D [16] Table 2 p. 6 | Hands manipulating objects | Quest 3 cameras; UmeTrack given hand shape and ground-truth boxes | MKPE (all joints) | Two-view 10.9 mm; single-view 15.4 mm; trained on UmeTrack only, 24.2 mm | R |
| Schneider 2021 [17] Table 1 p. 6, Table 4 p. 10 | Touch a target | HoloLens 2 | Mean fingertip-to-target distance | 14.54 mm (SD 9.22) with humans; 17.65 mm with a robot. Magic Leap One 39.84 mm. Same table: Z-distance (tracked finger to the screen plane) 11.8 mm (SD 19.15), so much of the error is depth, and the in-plane share is not published | R |
| Bertolasi 2025 [18] | Finger tracing vs Vicon | HoloLens 2 | Error range | 2-4 mm (alignment method unknown) | R (abstract only): CONFLICT with [17] and [19] |
| Manzone 2026 [19] p. 6 | Grasping real objects | HoloLens 2 | PA-MPJPE (Procrustes-aligned) | 12.9 ± 1.4 mm (opaque) / 12.3 ± 1.4 mm (clear) | R |
| STTAR [20] p. 1, p. 9, p. 11 | Navigated k-wire insertion, surgical phantom | HoloLens 2 AHAT depth camera tracking retro-reflective markers | Relative tool accuracy; translation error between planned and real k-wire trajectory (CT before and after) | 0.09 mm lateral, 0.42 mm longitudinal; about 0.75 mm over 500 mm; translation error 2.32 / 3.25 / 3.64 mm (three users, 21 trajectories each, includes the human's aim; 2D or 3D not stated) | R |
| Kiefer 2024 [21] | Aseptic compounding, gloved hands, exocentric | MediaPipe Hands; custom DeepLabCut | Keypoints | MediaPipe returned no keypoints on gloved hands; custom model 10.06 px RMSE | R |
| YOLSE (ICCV-W 2017) [50] Table 2 p. 7 | Egocentric fingertip, bare hand, hand crop from the ground-truth box (GT-YOLSE, threshold 0.5) | 640×480 | Mean px error (errors > 15 px counted as misses: precision 99.32%, recall 96.73%) | 3.69 px (3.21-4.13 px with a Faster R-CNN hand detector instead, Table 1) | VB |
| Pipette tip over a microplate from a head-worn camera | n/a | n/a | mm | **not published** (only patents, without accuracy) | S |

**Mapping arithmetic** (isotropic Gaussian):
- Per-axis sigma = mean 3D error / 1.596 (2√(2/π)), or mean in-plane error / 1.253 (√(π/2)).
- Results:
  - Quest 2 central 7.9 mm → 4.9 mm; overall 11 mm → 6.9 mm.
  - HOT3D two-view 10.9 mm → 6.8 mm; single-view 15.4 mm → 9.7 mm.
  - HoloLens 2: 14.54 mm → 9.1 mm (11.6 mm if in-plane).
  - STTAR, mean of the three users: 3.07 mm read as in-plane → 2.45 mm per event (simulator-equivalent 2.89 mm, above); read as 3D (/ 1.596) → 1.92 mm (simulator-equivalent 2.40). This is an upper bound on tracking error, because the human's aim is included.
- A pipette tip adds a lever arm: e_tip = e_hand + L·sin(Δθ). Neither L nor the pipette-orientation error is published.

**Recommended range:**
- **LoFi** (mono camera, hand pose): 7-10 mm. **Current 3.0 is optimistic.**
  - With nitrile gloves an off-the-shelf model may return nothing (Kiefer).
  - Direct tip detection on 640-px frames: 3.69 px × 0.81 mm/px at 400 mm (66° HFOV) ≈ 3.0 mm mean, sigma ≈ 2.4 mm. This assumes the bare-fingertip pixel error transfers to a gloved pipette tip (ASSUMED, so it is not stored as a record).
  - LoFi keeps `well_alerts` false, so sigma only changes how many wells count as verified.
- **HiFi**:
  - Markerless stereo: 5-7 mm.
  - Fiducials on pipette and plate: per-event ≤ 2.45 mm (upper bound, includes the human's aim), simulator-equivalent 2.89 mm, **only with an AHAT-class active-IR camera and retro-reflective markers**, as STTAR used (HoloLens 2 research mode, workstation over USB-C-to-Ethernet, p. 3). Neither HEAD's nor the working-tree `designs/hifi/bom.csv` lists such a camera, marker mounts or an IR illuminator, and any illuminator must stay in the IEC 62471 exempt group. The working-tree HiFi uses RGB AprilTags and a tip fiducial: that route's tip-over-well accuracy is not published.
  - **Current 1.0 is unsupported.** It needs a tip calibration and plate registration that nobody reports for a pipette.
  - With `well_alerts` true, sigma decides false alarms. In the fixer rerun (F10), 2.4 mm (independent frames) gives 0.80 wrong-well false alarms per hour, 2.84 mm (the per-event equivalent before verifier A's correction to 2.89) 2.50/h, and 7 mm 16.9/h.

### F4. Aseptic zone (`ai.channels.zone`)

**How the simulator uses it** (`Perception.observe`, aseptic-zone block):
- Each breach is detected with probability `recall`.
- Poisson false triggers at `fp_per_min` occur only during zone steps (WL-3 has 5 zone steps), and each one is an ALERT.

| Source | Task, domain | Sensor | Metric | Value | Read |
|---|---|---|---|---|---|
| Chen 2016 [22] | Hand-in-bed-zone touches, 4 scripted scenarios, 368 touches | Fixed ceiling Kinect depth cameras | Sensitivity / PPV | 99.7% / 98.7%. 4 false positives from window reflections (270 s scenario) and 1 extra touch (135 s scenario: parts of 2 touches detected as an additional one); the 1 miss is 2 touches merged in scenario 4 | R |
| Chen 2016 [22] | Same | Same | Scenario 4 duration | "480 seconds" (Methods) vs "408-second scenario" (Results) | R: CONFLICT |
| Haque 2017 [23] Table 1 p. 10 | Hand-hygiene dispenser use | Top-down depth, ResNet-152 | Per image, test set balanced 50/50 | Sensitivity 96.7%, specificity 94.5%; end-to-end compliance accuracy 75% (p. 9) | R; VB |
| Zhang [24] Tables 1-2 p. 6 | Open-surgery gloved hands | RGB, RetinaNet | mAP@0.5 | Trained on EgoHands only 11.8; trained on surgery hands 70.4; fine-tuned 75.4 | R |
| Kinect HRC zone classifier [51] Table IV p. 5 | Operator in robot risk zones, 900 labelled frames | Fixed Kinect | Recall (precision) | Red zone 91.5% (99.5%); yellow 81.9%; green 57.4%, misses mostly absent detections | VB |
| Egocentric aseptic-breach, biosafety-cabinet sash or open-vessel detector | n/a | n/a | n/a | **not published** | S |
| LabOS LSV PMD [26] (246 short pipette-manipulation clips, answer options include ERROR_SURFACE) | Wet-lab pipetting errors | Camera not stated for PMD; the card's egocentric clips are the separate XM-glasses config (was "egocentric ... XM glasses", not supported by the card) | Balanced accuracy, F1, precision, recall (report tool) | Benchmark exists; no scores published on the dataset card | VB (README via huggingface.co) |

**Mapping:**
- zone.recall: **not published** for a head-worn or gloved-hand detector. Chen's 99.7% sensitivity comes from fixed exocentric depth cameras on bare hands; it bounds zone.recall from above and is not a value for it (`chan-zone-fixed-depth.recall` is null).
- fp_per_min = 5 FP / 945 s = **0.32** (0.34 with the 408 s reading; 0.06 without the reflection artefacts).
- Check: (1 − PPV) × detections per minute = 0.013 × 23.4 = 0.30.
- Haque's per-image 5.5% false-positive rate cannot be turned into a per-minute rate without the decision rate and the smoothing (not published).

**Recommended range:**
- **LoFi:** recall 0.3-0.6 (ASSUMED: judgement, no egocentric zone detector is published; bounded above by `chan-zone-fixed-depth` 0.997 and by gloved-hand detection at 70-75 mAP after fine-tuning), and only with a glove-trained detector. fp_per_min 0.05-0.3 (0.32 measured on fixed cameras, 0.06 without reflection artefacts). Whether the current 0.5 recall is right cannot be checked; **0.05 fp is at the optimistic edge.**
- **HiFi:** recall 0.6-0.9 (ASSUMED, same judgement; unvalidated for egocentric gloved hands); fp_per_min 0.05-0.3. Whether 0.85 is right cannot be checked; **0.01 fp is optimistic.** It is 6-30 times lower than the only measured system, which used fixed cameras.

### F5. Counting at a gate (`ai.channels.count`)

**How the simulator uses it** (`Perception.observe`, counts block):
- p = IN_VIEW × sigmoid((px − min_px)/3), with IN_VIEW 0.85 (`model.yaml` in_view; ASSUMED at HEAD, given a derived source in the concurrent working-tree change). px is the feature's size in **full-sensor** pixels (`camera.res_h_px / camera.hfov_deg`: LoFi 69.8 px/deg; HiFi 57.1 px/deg at HEAD's placeholder camera, 70.5 px/deg for the working-tree IMX519 at 4656 px / 66°).
- If resolved, the true count is emitted, at any N.
- If not, with probability `fp` a wrong count is emitted (the value is expected ± 1). `assistant/engine.py` raises an ALERT on **any** count that differs from the expected one, so `fp` is the chance that an unresolved count produces a wrong answer, not the share of wrong answers that are off by one. The ALERT is a false alarm when no error was injected.

Program features in sensor px, LoFi / HiFi at HEAD's camera (derived from `assistant/procedures/*.yaml`; the working-tree HiFi camera multiplies the HiFi column by 1.235):

| Feature | LoFi | HiFi |
|---|---|---|
| Fasteners, 6 mm at 600 mm | 40.0 | 32.7 |
| Turnbuckles | 40.0 | 32.7 |
| Loose items | 57.1 | 46.8 |
| Tool board | 177.8 | 145.5 |
| Cotter-pin legs | 16.0 | 13.1 |
| Gasket | 26.7 | 21.8 |
| Wear pin | 24.0 | 19.6 |
| Safety wire, 0.8 mm at 400 mm | 8.0 | 6.5 |
| Oil cap | 120.0 | 98.2 |
| Flask or bottle label | 26.7 | 21.8 |
| Plunger mixing, 8 mm at 350 mm (WL-2, ×3) | 91.4 | 74.8 |

| Source | Task, domain | Model / input | Metric | Value | Read |
|---|---|---|---|---|---|
| SODA-D [27] Table 6 p. 14 (bins p. 9) | Small-object detection, driving | Cascade R-CNN; YOLOX | AP for objects ≤ 12 / 12-20 / 20-32 / 32-45 px | 14.1 / 27.5 / 37.1 / 46.9; YOLOX 13.6 / 25.1 / 30.9 / 30.4 | R |
| AI-TOD-v2 [28] Table 4 p. 11 (bins p. 7) | Tiny objects, aerial | DetectoRS w/ NWD-RKA; Faster R-CNN | AP for 2-8 / 8-16 / 16-32 / 32-64 px | 9.7 / 24.2 / 29.8 / 39.3; Faster R-CNN 0.0 / 9.2 / 24.6 / 37.0 | R |
| YOLO26 paper [29] Table 3 p. 12 | COCO | YOLO26s from scratch | AP / APS | 640 px: 46.3 / 27.9. 1280 px: 51.1 / 35.9 | R |
| HoloCount [30] Table 3 p. 9, A.3 p. 16 | Counting 101 small-object scenes (all ≤ 32 px, median 19.3 px) | MLLMs | Exact accuracy, Small subset vs Atom. (atomic counting) subset; Atom. is not a size-matched control | Gemini-3-Flash 74.3 vs 93.4; Gemini-3.1-Pro 73.3 vs 95.1; Gemini-2.5-Pro 39.6 vs 84.1; GPT-5.5 42.6 vs 84.6; Claude Opus 4.8 38.6 vs 82.4; Claude Sonnet 4.6 27.7 vs 74.2 | R |
| HoloCount [30] p. 10 | Counting objects that are absent | MLLMs | Accuracy (answer 0) | Gemini-3.1-Pro 55.2; Gemini-3-Flash 62.4; GPT-5.5 88.8; Claude Opus 4.8 90.4; Gemini-2.5-Pro 93.4; Qwen3-VL-8B 96.4 | R |
| CountQA [31] p. 22 | Real cluttered scenes | Gemini 2.5 Pro | Exact match by count bin 1-5 / 11-20 / 21-50 | 60.28 / 39.33 / 27.60; within 10%: 63.07 / 64.03 / 53.93 | R |
| LVLM-Count [32] pp. 22-23 | PASCAL VOC; FSC-147 | GPT-4o | Exact / within ±1 | VOC 30.39 / 47.06; FSC-147 12.24 / 26.22 | R |
| Molmo [33] Table 1 | CountBenchQA / PixMo-Count (2-10 objects) | GPT-4o; Gemini 1.5 Pro; Molmo-72B | Exact accuracy | 87.9 / 59.6; 85.8 / 64.3; 91.2 / 85.2 | R; VB |
| Gemini Live cookbook sample [46] (client code) | Frame input | The sample downsizes frames client-side (`img.thumbnail([1024, 1024])`, line 223) and sends 1 per second | n/a | 1024 px is the sender's choice, not an API limit; the model's internal frame resolution is not published (`data/software-platforms.yaml#google-gemini-3-8-live.sample_frame_max_px`) | R (fixer re-read line 223) |
| Claude vision [47] | Image input | High-res tier (Claude 4.7 and later) | Long-edge cap | 2,576 px (standard tier 1,568 px) | R; VB (vision.md) |

**Mapping arithmetic:**
- A model sees the resized frame, so: **sensor min_px = model-input min_px / scale**, where scale = input width / sensor width.
- Detector AP falls to about half its medium-object AP at **12-16 px** at the input (SODA-D, AI-TOD-v2), so 14 px is used.
  - Scale caveat (verifier A, 2026-12-04): SODA-D's size bins are original-image px, and its baselines run on 800-px patches resized to 1200 px (SODA p. 13, Sec. 5.2). At the model input SODA-D's 12-16 px band is therefore 18-24 px. AI-TOD-v2 does not state its input scale. So 14 px at 1:1 tiles rests on AI-TOD-v2, or on tiles upscaled 1.5x as in SODA-D (2.25x the tiling cost). SODA-D alone puts the 1:1 threshold at about 18-24 sensor px, which would leave HiFi's cotter-pin legs (13.1 × 1.235 = 16 px) unresolved.
- For VLMs, the HoloCount small-object median of **19.3 px** is where Gemini-2.5-Pro and Claude Opus 4.8 keep about half (0.47) of their Atom.-subset accuracy; Claude Sonnet 4.6 keeps 0.37 (its midpoint is above 19.3 px) and Gemini-3-class models 0.77-0.80 (their midpoint is below it, so the VLM thresholds below are upper bounds for them).
- Resulting thresholds in sensor px:
  - HiFi YOLO at 640: 14 × 4000/640 = **88** for HEAD's 4000-px camera, 14 × 4656/640 = **102** for the working-tree IMX519. At 1280: 44 / 51. With full-resolution tiles: **14**.
  - Tiling cost: a 4000 × 3000 frame needs 7 × 5 = 35 non-overlapping 640-px tiles (48 with 20% overlap; 48 non-overlapping for 4656 × 3496), so 35-48 × 6.41 ms = **224-308 ms of inference alone** per frame on our Orin NX, plus pre- and post-processing (derived from `data/procedural-error-detection-ai.yaml#yolo26-orin-nx`, whose 6.41 ms is inference only).
  - LoFi VLM on the whole frame downscaled client-side to 1024 px: 19.3 × 4608/1024 = **87** (`chan-count-vlm-1024`). On Claude's 2,576-px tier: 35. With a sensor-resolution crop: **19** (`chan-count-vlm-crop`).
  - A sensor-resolution 1024-px crop spans 1024 / 69.8 = 14.7° on the LoFi camera, about 155 mm at 600 mm and 180 mm at 700 mm. A wider gate region (the AM-2 bay) needs several crops, each a VLM call; the 2,576-px tier covers 37°. Full-resolution stills also need the IMX708's full-resolution sensor mode.
- count.fp: a VLM answers every query, and in the simulator's split a correct answer is the resolved branch. So if every answer is emitted, every unresolved answer is a wrong count and **fp = 1.0** (`chan-count-vlm-1024.fp`, `chan-count-vlm-crop.fp`, UNVERIFIED). A design that abstains (region not found, low confidence, k-of-n disagreement) may claim less only with its own measurement; that rate is not published.
  - Context only, not values for count.fp: the share of wrong answers that are off by exactly one is (Acc±1 − Acc)/(1 − Acc) = 16.67/69.61 = 0.24 (GPT-4o, VOC) and 0.16 (FSC-147). The unconditional wrong-answer share on HoloCount small objects is 0.60 (Gemini-2.5-Pro) and 0.27 (Gemini-3.1-Pro).

**Recommended range:**

| Value | LoFi | HiFi |
|---|---|---|
| count.min_px | About 87 if whole frames are sent at 1024 px with Gemini-2.5-Pro's midpoint (an upper bound for Gemini-3-class models); 19 with a sensor-resolution crop, 35 on Claude's 2,576-px tier. **HEAD's 15 is optimistic.** At 87, fasteners, turnbuckles and loose items go unresolved | 88 (4000 px) or 102 (4656 px) at 640; 44 / 51 at 1280; 14 tiled. **Current 12 is optimistic** even for tiling |
| count.fp | **Up to 1.0** if every answer is emitted; a confidence- or agreement-gated rate is not published (open question 8). **HEAD's 0.05 and the working-tree 0.24 are optimistic** | Not published (`chan-count-detector-640.fp` is null). The nearest per-item false-alarm rate is 0.074 (detail, F6), so 0.05-0.10 is ASSUMED. **Current 0.02 is optimistic** |

**Model gaps for the simulator's owner:**
- (a) The simulator counts right at any N once the feature resolves. Published exact-match accuracy is 0.39 at 11-20 objects and 0.28 at 21-50 objects, and am2 expects 24 fasteners.
- (b) "Unresolved" is silent with probability 1 − fp in the simulator, but a VLM answers anyway (hence fp 1.0 above).
- (c) The sigmoid width is 3 px. The published AP curves rise over 10-20 px.

### F6. Fine-detail checks (`ai.channels.detail`)

**How the simulator uses it** (`Perception.p_detail` and the fine-details block of `Perception.observe`):
- The same sigmoid as count on feature sensor px. min_px is **at least** the count threshold of F5: judging a state (legs spread, twist direction, gasket present on the mount) needs more pixels than detecting the part, and the gap is not published.
- If resolved, the **true** OK / not-OK is emitted. That is a perfect hit rate.
- If unresolved and the part is good, a false "not OK" is emitted with probability `fp`.

| Source | Task, domain | Model | Metric | Value | Read |
|---|---|---|---|---|---|
| MMAD [34] Table 8 p. 18; accuracy definition p. 7 | 1-shot industrial anomaly discrimination (MVTec AD, VisA, MVTec LOCO, GoodsAD) | MLLMs and humans | Accuracy (mean of normal-class and abnormal-class accuracy) / defect hit rate (column headed Recall) / precision | GPT-4o 68.63 / 67.37 / 75.68; GPT-4o-mini 64.33 / 65.47 / 73.04; Gemini-1.5-pro 68.63 / 45.47 / 86.84; Gemini-1.5-flash 58.58 / 78.63 / 67.41; Claude-3.5-sonnet 60.14 / 30.87 / 76.75; InternVL2-76B 68.25 / 55.81 / 83.52; human expert 95.24 / 94.25 / 98.89; ordinary human 86.90 / 87.07 / 94.35 | R |
| HANNDI [35] Table 1 | Aerospace fastener-hole debris, 337 test crops | Pi 5 + Arducam 64 MP + LED ring, fixed 8.0 cm minimum standoff, 16-frame focal stack; two YOLOv7-Tiny models (640, then 320 crop) | Per-class P / R | All 0.941 / 0.940; clean hole (79 crops) 0.973 / 0.926 | R |
| AVSCNet [36] Table VI p. 10 (was "p. 9") | Missing cotter pins on transmission-line bolts, aerial | ResNet-101 | AP / AR (pin missing) | 0.714 / 0.862 | VB |
| WinCLIP [52] Table 1 p. 7 | Zero-shot MVTec AD, image-level anomaly classification | CLIP | AUROC / F1-max | 91.8 / 92.9 (AUPR 96.5); no false-positive rate at an operating point | VB |
| Lockwire twist direction (CCF-YOLOv7) [53]; missing screws (Faster R-CNN) | Aviation; authors' own lock-wire dataset | n/a | Accuracy; P / R | 83.33%; 0.627 / 0.879 | E (UNVERIFIED): the chapter's title, authors and pages confirmed via api.crossref.org, but Crossref has no abstract and link.springer.com serves a JavaScript challenge; the missing-screw paper was not located |
| Head-mounted cotter-pin, safety-wire or gasket check at 0.4-0.9 m | n/a | n/a | n/a | **not published** | S |

**Mapping:**
- Specificity = 2 × accuracy − defect hit rate, so fp = 1 − specificity:
  - Commercial: Gemini-1.5-pro 0.08; Claude-3.5-sonnet 0.11; GPT-4o 0.30; GPT-4o-mini 0.37; Gemini-1.5-flash 0.61. **Median 0.30**, stored as `chan-detail-mllm-1shot.fp`; GPT-4o is also the large model with the highest defect hit rate (0.67) at the shared top accuracy, closest to the simulator's perfect-hit assumption.
  - Open: InternVL2-76B 0.19.
  - MMAD tested no Gemini 3.x, Live or current Claude model; flash-tier models sit at the high end.
  - Human expert 0.038; ordinary human 0.13.
- The class priors implied by the precision column differ between models, so these figures are approximate.
- HANNDI: 1 − 0.926 = 0.074 of clean holes called debris.

**Recommended range:**
- **LoFi:** detail.fp 0.08-0.61 (median of commercial models 0.30). **HEAD's 0.03 is optimistic**; the working-tree 0.11 is the Claude-3.5-sonnet value, a 2024 model that flags only 31% of defects. The lowest fp, 0.08 for Gemini-1.5-pro, comes with only 45% of defects flagged.
- **HiFi:** about 0.07 with a trained in-domain classifier. **Current 0.02 is below a human expert's 0.038, so it is optimistic.**
- detail.min_px is at least the F5 count threshold (lower bound; not published). Safety wire (6.5-8.0 sensor px) is unresolvable by any pipeline unless the camera is within about 150-200 mm.

### F7. Voice confirmation (`ai.channels.voice.compliance`)

**How the simulator uses it** (`Perception.observe`, voice block): P(`step_start` at a boundary) = compliance × asr_ok. asr_ok is `model.yaml` asr_ok_in_spec, 0.97 (ASSUMED at HEAD; the concurrent working-tree change sources it to Picovoice Rhino's 97.6% command acceptance, a grammar-constrained on-device engine).

| Source | Setting | Metric | Value | Read |
|---|---|---|---|---|
| Per-step "next" rate in AR or HMD guidance (HoloAssist, Sigma) | n/a | n/a | **not published** | S |
| WHO checklist audio audit [37] | 100 operating-room cases with usable audio | Audio-audit fidelity score: each question 0 (not asked) / 1 (asked inaccurately) / 2 (as intended), plus a timeout-request point and a background-noise score, divided by the maximum | 74% (abstract 73.6%: CONFLICT); self-reported 96.8% (abstract 97.6%: CONFLICT); by section: B (preincision, the time-out) 89%, A (preanesthesia, the sign-in) 81%, C (postprocedure, the sign-out) 39%; lowest single item 52% (section A question 9, hypothermia risk) | R (scoring method re-read by the fixer via the PMC OAI API); section values and naming VB |
| BCMA, UK ward [38] Sec. 3.4 | 255 scannable doses (of 294 given) | Doses verified by scanning | 95% (243 scanned; 12 scannable doses not scanned) | R; VB |
| BCMA, Dutch hospitals [39] | 5,793 administrations, 1,230 inpatients | Administrations with workarounds | 66%; "not scanning at all" 36% (read as a share of workarounds); adjusted OR for errors 3.06 (95% CI 2.49-3.78) | R; VB (abstract via the PMC OAI oai_dc record; the full-text format is not served) |
| HoloLens 2 speech commands [40] Sec. 4.5 pp. 11-12 | 18 testers, each command spoken once; room and noise level not stated (was "quiet room", not in the paper) | Agreement rate A_r = Σ (\|P_i\|/\|P_r\|)² (Eq. 9): a consensus index, **not a recognition rate** | System-defined 79.12%, user-defined 80.97% (HoloLens 1: 66.87% / 74.47%). Under a two-way recognised / not split, A_r = p² + (1 − p)², so about 0.88-0.89 recognition (derived, UNVERIFIED) | R |

**Mapping:**
- compliance ≈ the per-item confirmation rate when the workflow asks for it (UNVERIFIED). The WHO 74% is a fidelity score, not the share of items spoken; that share is not published. Its per-question points make 0.74 roughly a lower bound on it, but the noise points blur that.
- Effective voice channel = compliance × asr_ok:
  - HEAD: 0.85 × 0.97 = 0.82 (LoFi) and 0.9 × 0.97 = 0.87 (HiFi).
  - With 0.74 × 0.88 (HoloLens 2-class built-in recognition, binary reading, UNVERIFIED) the channel is about 0.65.

**Recommended range:** 0.74-0.95 for both tracks. Compliance depends on the UI (is "next" required to advance?), not on the hardware. Expect lower rates at close-out steps (39%). **HEAD's 0.85 and 0.9 sit in the upper half: mildly optimistic.** For asr_ok: the HoloLens 2 built-in recogniser publishes only an agreement index (A_r 0.79-0.81, about 0.88-0.89 recognition under a two-way split; `stat-hololens2-speech-command-agreement`), and no per-utterance HoloLens 2 recognition rate is published. `model.yaml`'s 0.97 applies to a grammar-constrained engine such as Rhino, not to a HoloLens 2-class built-in recogniser; measure it (open question 11).

### F8. Connected tools (`ai.channels.tool.p`)

**How the simulator uses it** (`Perception.observe`, set-value block):
- For a value step of a kind covered by `connected_tools`, the true value is emitted with probability p.
- On a miss there is no OCR fallback and no late delivery.

| Source | Measurement | Value | Read |
|---|---|---|---|
| BLE vs ESB [41] Sec. V.C p. 15; p. 9 | BLE connection-mode packet loss, transmit power -28 to 8 dBm, intervals 7.5 / 100 / 400 ms, 20 dBm interferer, shielded box | 0%; the link layer retransmits until acknowledged or the connection ends (ESB with one retransmission: 29.68% at -28 dBm) | R |
| Hortelano 2017 [42] Sec. 6.1, Table 1 | BLE advertising (CSR mesh) without acknowledgement, one broadcaster and one observer, 50 cm line of sight | 16.24% loss sent once, 2.79% twice, 0.00% three times | R; VB |
| Norbar NorTronic; KTC; Gilson; Snap-on | Buffering and resend behaviour | 2,400 stored readings; resend of the last reading after reconnect; no tracking with Bluetooth off | E (UNVERIFIED; the Norbar handbook URL [45] returns 404, host reachable; a verifier-B search extract names the NorTronic handbook as part 34399, but media.norbar.com, which now serves Norbar manuals, is refused by the proxy) |
| Sartorius Picus 2 [43]; Cubis balance manual [44] | What the tool reports | Picus 2: Bluetooth; "can receive commands / instructions from an external system and report back completed actions" (FAQ); USB is named only for charging; that a completed action carries the programmed, not a measured, volume is an inference. Cubis MCA: SBI "Output" setting "with or without stability" (PDF p. 35); Ethernet, COM-RS232 and USB-B interface menus each offer SBI, SICS, xBPI, miniSICS and QAPP direct as the protocol (PDF pp. 63-65); p. 52 lists downloadable descriptions for SBI, SICS and miniSICS only (verifier B's "xBPI is not named" was wrong: auditor re-read pp. 63-65) | VB; auditor re-read (WebFetch; curl got Access Denied at audit time) |
| Field share of readings reaching a host within the step | n/a | **not published** | S |

**Mapping:** tool.p = P(link up and paired) × P(delivered while connected) × P(user uses connected mode and the reading arrives within the step). Only the middle term, about 1.0, is published.

**Recommended range:** HiFi 0.95-0.99, ASSUMED. 0.99 is defensible only if the step cannot close until the reading arrives (`data/enterprise-ar-headsets.yaml#ge-aviation-skylight-torque-pilot`) or if the tool buffers and resends; that is a design mitigation, not evidence for a value. The record stores `p` as not published. The 0% connected-mode loss is kept as `packet_loss_pct_connected` and is not a citable value for tool.p.

### F9. Domain gap

- Every step and mistake benchmark found is kitchen, toy assembly, furniture or household work: IndustReal, CaptainCook4D, HoloAssist, EgoPER, Assembly101, Ego4D, Vid2Coach, Pro2Assist.
- Every counting and detection benchmark is web, driving, aerial or close-up product imagery.
- No public wet-lab or hangar result exists for:
  - step recognition;
  - pipette-tip localisation over a plate;
  - aseptic-zone detection;
  - cotter-pin, safety-wire or gasket checks from a head-worn camera.
- FineBio (wet-lab video) has step labels but no recognition or error benchmark. Small-object AP is 12.6 ([25] Table 7 p. 8), and its appendix says tips and tubes are hard to detect (App. F.2 p. 21).
- Gloved hands break off-the-shelf hand models ([21], [24]).
- Treat every range above as an upper bound for wet lab and hangar until the measurements under Open questions exist.

### F10. What the evidence does to the simulated metrics (private what-if run, no file changed)

**Method.** A script in a scratch directory overrides `ai.channels` values in memory, merging them into the design's channel blocks, and calls `assistant.sim.run.simulate(write=False)` with 150 runs per procedure and seed 7, with `ARGLASSES_OUT` set to a temporary directory. The fixer reran it at about 11:00 on 2026-12-04 against the working tree. That tree includes other items' uncommitted edits: LoFi rev 1 params (which already cite these records), the HiFi rev 1 params (IMX519 camera), and simulator and `model.yaml` changes. So "current" means the working-tree design, and the integrator's numbers may differ.

The worker's first run, on an earlier tree, gave LoFi current 0.867 / 0.750 / 0.23 FA/h and HiFi current 0.923 / 0.889 / 0.11. The red team reproduced HiFi exactly, but LoFi had moved, because the LoFi params were being edited. That run is superseded by the table below.

| Tier, scenario | Channel values changed from the working-tree design | Recall | Before commit | FA/h | Asks/h |
|---|---|---|---|---|---|
| LoFi current (rev 1) | none (voice 0.74; step 0.433 / 0.1; well 9.7; zone 0.5 / 0.32; count 19 / 0.24; detail 19 / 0.11) | 0.853 | 0.723 | 0.68 | 4.58 |
| LoFi, crop, corrected fp | count fp 1.0; detail fp 0.30 | 0.858 | 0.722 | 0.95 | 4.54 |
| LoFi, whole frame at 1024, corrected fp | count and detail min_px 87; count fp 1.0; detail fp 0.30 | 0.832 | 0.699 | 1.81 | 4.90 |
| HiFi current (rev 1) | none (voice 0.9; step 0.85 / 0.03 fast; well 1.0; zone 0.85 / 0.01; count 12 / 0.02; detail 10 / 0.02) | 0.921 | 0.862 | 0.13 | 3.76 |
| HiFi, tiled + fiducial, independent frames (worker's scenario) | voice 0.74; step 0.88 / 0.04; well 2.4; zone 0.85 / 0.3; count 14 / 0.02; detail 14 / 0.074 | 0.923 | 0.837 | 1.35 | 3.66 |
| HiFi, tiled + fiducial, per-event well error | as above, well 2.84 | 0.919 | 0.835 | 3.03 | 3.76 |
| HiFi, same, `well_alerts` false | as above, well alerts off | 0.904 | 0.809 | 0.56 | 3.99 |
| HiFi, 640 px + markerless | step 0.88 / 0.24; well 7.0; count and detail 102 (4656-px sensor); others as the tiled rows | 0.868 | 0.751 | 17.56 | 6.43 |

- Largest false-alarm sources:
  - HiFi tiled + fiducial, independent frames: WL-1 wrong-well 0.43 + 0.37/h, WL-3 aseptic at least 0.42/h (sum of the top-10 entries the simulator reports).
  - Per-event well error: WL-1 wrong-well 1.33 + 1.18 = 2.50/h.
  - 640 px + markerless: wrong-well 8.79 + 8.16 = 16.9/h.
  - LoFi whole frame: count alarms at least 0.70/h (AM-4 safety 0.25, AM-2 install 0.23, AM-2 FOD 0.22), detail at least 0.37/h, aseptic at least 0.30/h.
- Consequences:
  - With evidence-based values HiFi misses R-AI-6 (target ≤ 1.0 FA/h) while `well_alerts` is true. It meets it only with a per-event well error of about 1.6 mm or less, which nothing published reaches (F3), or with `well_alerts` false, at a cost of about 0.03 before-commit. The zone fp of 0.3/min adds at least about 0.4/h on its own (0.41/h of WL-3 aseptic alarms with well alerts off).
  - LoFi with crops stays inside its 2.0/h target at the corrected count.fp 1.0 (0.95/h). Whole frames at 1024 px reach 1.81/h, and before-commit falls by about 0.02 against the crop pipeline.
  - In this simulator a higher step fp_per_min raises before-commit and recall (F1), so the step channel's values cannot be judged by score.

### Summary table

| Parameter | Best evidence (record) | LoFi: suggested vs current | HiFi: suggested vs current | Confidence |
|---|---|---|---|---|
| step.recall | IndustReal B3 / STORM-PSR F1 (`chan-step-ondevice-psr`, `-stormpsr`); BaGLM, Pro2Assist (`chan-step-vlm-zeroshot`, `-finetuned-glasses`) | 0.43-0.60 zero-shot (0.82 fine-tuned and self-hosted, not a LoFi path) vs 0.6 at HEAD: top of the zero-shot range | 0.80-0.90 (0.69-0.82 on error runs) vs 0.85: plausible with per-procedure training, with steps reported 15-22 s after completion | Medium (toy and kitchen; F1 not split into precision and recall) |
| step.fp_per_min | PSR fp_per_step 0.10-0.18 (`chan-step-ondevice-psr*`); PROVIA (`stat-video-mistake-alarm-fa-budget`) | not published for VLMs vs 0.1: silent use only (PPV 0.05 at 20.8 steps/h if spoken) | 0.03-0.07 at 0.35 steps/min vs 0.03: optimistic end | Low (and the simulator rewards a higher value) |
| well.sigma_mm | Quest 2, HOT3D, HoloLens 2, STTAR (`chan-well-*`) | 7-10 (gloves: maybe none) vs 3.0 at HEAD: **optimistic** | 2.89 simulator-equivalent (2.45 per event) with an IR camera and retro-reflective fiducials not in the BOM; 5-7 markerless vs 1.0: **optimistic** | Medium-low (no pipette study) |
| zone.recall | not published; bounded by Chen 2016 fixed depth (`chan-zone-fixed-depth`) and the glove gap (`chan-zone-gloved-hand-detection`) | ASSUMED 0.3-0.6 vs 0.5: cannot be checked | ASSUMED 0.6-0.9 vs 0.85: cannot be checked | Low (no egocentric study) |
| zone.fp_per_min | Chen 2016: 0.32 (0.06 without artefacts) | 0.05-0.3 vs 0.05: **optimistic edge** | 0.05-0.3 vs 0.01: **optimistic** | Low |
| count.min_px | SODA-D, AI-TOD-v2, HoloCount + input scale (`chan-count-detector-*`, `chan-count-vlm-1024`, `chan-count-vlm-crop`) | ≤ 87 whole frame at 1024 (upper bound for Gemini-3-class) / 19 crop / 35 on Claude's 2,576 tier vs 15 at HEAD: **optimistic** | 88-102 at 640 / 44-51 at 1280 / 14 tiled vs 12: **optimistic** | Medium (mapping), low (domain) |
| count.fp | Engine alerts on any mismatch; a VLM always answers (`chan-count-vlm-1024.fp`, `chan-count-vlm-crop.fp`) | up to 1.0 without abstention (gated rate not published) vs 0.05 (HEAD) / 0.24 (working tree): **optimistic** | not published; ASSUMED 0.05-0.10 vs 0.02: **optimistic** | Low |
| detail.min_px | at least the count threshold (lower bound: judging a state needs more pixels than detection; not published) | ≥ count | ≥ count | Low |
| detail.fp | MMAD (`chan-detail-mllm-1shot`); HANNDI (`chan-detail-trained-cnn`) | 0.08-0.61 (median 0.30) vs 0.03: **optimistic** | about 0.07 vs 0.02: **optimistic** (below a human expert) | Medium |
| voice.compliance | WHO audio audit (a fidelity score), BCMA (`chan-voice-*`) | 0.74-0.95 vs 0.85: upper half | 0.74-0.95 vs 0.9: upper half | Low (no AR study) |
| tool.p | BLE link layer 0% loss (`chan-tool-ble`) | n/a (no tools) | ASSUMED 0.95-0.99 vs 0.99: OK only with step gating or resend | Low (field rate not published) |

## Implications

**LoFi (≤ $1k):**
- Send the VLM a sensor-resolution crop of the gate region, not the whole 4608-px frame scaled to 1024 (cite `chan-count-vlm-crop.min_px`). Otherwise count and detail min_px is about 87 and fasteners never resolve (F5, F10). A 1024-px crop spans 14.7° (about 155 mm at 600 mm), so wide gate regions such as the AM-2 bay need several crops, each a VLM call, or the 2,576-px Claude tier (37°, min_px about 35).
- Cite `chan-step-vlm-zeroshot` for step.recall (0.433; `chan-step-vlm-finetuned-glasses` needs a self-hosted fine-tuned model). Leave step.fp_per_min ASSUMED, because nobody publishes it, and keep `trust_sequence` false.
- Raise count.fp toward 1.0 unless the design abstains on low-confidence or out-of-view counts, and say which; an abstention rule needs its own measurement. Set detail.fp to the MMAD median 0.30 unless the design names a measured model. R-AI-6 stays within the 2.0/h target with crops (0.95/h in the corrected what-if); whole frames reach 1.81/h.
- The well channel is advisory only (`well_alerts` false is right). With nitrile gloves a stock hand model may return nothing.
- Voice compliance 0.74-0.95. Consider making "next" required to advance, and say so.

**HiFi (≤ $10k):**
- `well_alerts` true needs a per-event well error of about 1.6 mm or less (2.07 mm if frames were independent). The only published fiducial route gives 2.45 mm per event (simulator-equivalent 2.89; F10 ran 2.84, 3.0 FA/h). It needs an AHAT-class active-IR camera, retro-reflective marker mounts, a tip calibration and an IEC 62471 exempt-group illuminator, none of which is in the BOM. The working tree's RGB AprilTag route has no published tip accuracy. Otherwise turn `well_alerts` off: at a markerless 7 mm the what-if run gives about 17 false alarms per hour.
- Count and detail at the current 12 / 10 px need full-resolution tiling or a gaze crop: 35-48 tiles × 6.41 ms = 224-308 ms of inference per frame on Orin NX, plus pre- and post-processing. At 640-px input the threshold is about 88 px (102 on the 4656-px IMX519). The detail threshold is at least the count threshold.
- Step recall 0.85 also implies detections 15-22 s after step completion in the published recognisers, which the simulator does not model.
- Step recall 0.85 is plausible only once per-procedure training video exists. Cite `chan-step-ondevice-psr` and state the step rate behind fp_per_min.
- Zone fp_per_min 0.01 has no support. The only measured system (fixed cameras) gives 0.06-0.32, which alone could exceed R-AI-6's 1.0/h during WL-3.
- tool.p 0.99: gate the step on the reading (GE pilot pattern), or use tools that buffer and resend.

## Open questions (written as measurements)

1. **PSR precision and recall split.** Run the released IndustReal B3 and STORM-PSR code on the IndustReal test split. Log every recognised step with its timestamp, and report recall, precision, false events per step and per minute, for all recordings and for those with errors.
2. **VLM step false detections.** Run Gemini Live (≤ 1 fps) and Qwen3-VL-4B (1 frame per 1-2 s) as step-completion classifiers. Use the IndustReal test split plus at least 20 of our own WL-2 sessions and 20 AM-1 sessions. Report per-step recall and spurious step events per minute.
3. **Orin NX timing.** Time YOLO26 + B3 PSR logic and a DINOv2-S causal segmenter at 10 fps for 30 min on our unit. Report latency p50/p95/p99 and sustained fps.
4. **well.sigma_mm.** Record 20 sessions × 96 transfers with the glasses camera plus an overhead ground-truth camera, in blue, purple and white nitrile gloves. Report per-axis SD of tip position in plate coordinates and the wrong-well rate with 2-of-3 confirmation, for (a) hand pose, (b) tip detection at 640 px and at full resolution, (c) a fiducial on the pipette.
5. **Glove robustness.** Measure hand-keypoint frame recall and PCK@10 px of MediaPipe against a glove-fine-tuned model, over 10 biosafety-cabinet sessions per glove colour.
6. **zone.fp_per_min and zone.recall.**
   - Record 20 h of breach-free biosafety-cabinet work through the glasses and count false triggers per minute.
   - Stage 100 breaches (arm across the sash plane, open vessel outside, tip touching a non-sterile surface) and count those detected within 2 s.
   - Also score the 246 LabOS LSV PMD clips (ERROR_SURFACE and others) for balanced accuracy and false-positive rate.
7. **count.min_px.** Record 20 LoFi and 20 HiFi sessions of am2 (24 fasteners) and am1 (14-tool board) at 400-900 mm. Log feature sensor px and the exact and ±1 rates per gate for VLM-1024, VLM-crop, and YOLO26 at 640, at 1280 and tiled. Fit the sigmoid midpoint and width.
8. **count.fp at an expected-0 gate.** Run 200 empty-bay frames per track and record the share of nonzero counts.
9. **detail.fp.** Use 100 good and 100 defective instances each of cotter pins, safety wire, gaskets and oil caps at procedure distances. Record the false "not OK" rate and the defect hit rate for a zero-shot VLM and a fine-tuned YOLO26 classifier.
10. **voice.compliance.** Run at least 20 sessions per track of at least 30 steps each, once with "next" optional and once with it required to advance. Report the share of boundaries with a recognised "next" within 5 s, split close-out vs mid-procedure, with a Wilson 95% CI.
11. **asr_ok.** Use a 50-phrase command set on the design's microphone under 65 / 75 / 85 / 95 dBA hangar-noise playback with 10 speakers. Report the recognition rate and false accepts per hour. This replaces `model.yaml` asr_ok_in_spec 0.97.
12. **tool.p.** Record at least 500 BLE torque-wrench tightenings in a hangar bay with Wi-Fi present, at least 500 Picus 2 dispenses and at least 200 balance readings. Count readings that are on time, late (from buffer) and lost, disconnects per hour and pairing failures per session.
13. **For the simulator's owner (assistant/), not measurable by research:**
    - an N dependence for counts;
    - VLM always-answer behaviour (count.fp 1.0 today stands in for it);
    - a defect hit rate for detail;
    - whether tool.p means on-time or eventual delivery;
    - whether step false positives scale per step or per minute;
    - a separate step-channel latency, or emit-after-completion, so a cited PSR recall carries its 15-22 s delay;
    - a per-event bias term in the well channel (frames within one dispense are not independent);
    - spurious `step_seen` events raise before-commit and recall (F1): they should not be able to satisfy a `step` check or fire gates without a cost, or the score rewards a noisier recogniser.
14. **Hosts needed:**
    - www.sartorius.com: Picus 2 page and Cubis manual. Curl got Access Denied and WebFetch did not resolve for the worker; verifier B reached both later on 2026-12-04 (F8). Access is intermittent: at audit time the same day curl got Access Denied (HTTP 403) again, while WebFetch fetched both pages.
    - media.norbar.com: the current NorTronic operator's handbook (part 34399 per a search extract), for stored readings and BLE resend behaviour. The proxy refuses this host.
    - link.springer.com (serves a JavaScript challenge to curl): the CCF-YOLOv7 lock-wire chapter [53], for its 83.33% accuracy and dataset.
    - www.norbar.com is reachable, but the NorTronic handbook URL found by search (34472EN) returns 404: find the current BLE handbook there.
    - mdpi.com: Bertolasi full text, to learn whether 2-4 mm is absolute or aligned.
    - learn.microsoft.com: HoloLens 2 glove guidance.
    - aistudio.google.com (ai.google.dev now redirects there): the Gemini media-resolution and Live API pages, for the model's internal frame resolution.
15. **For the calc/ owner:** `calc/sources.py` caps a URL src at 0.5 when the text after the URL contains "recall", which misfires on metric names (a column headed Recall). It also does not check that a cited spec key matches the parameter's key, so any value in this file (for example `chan-zone-fixed-depth.sensitivity` 0.997, tag null) can back an unrelated `ai.channels` leaf at full grade.

## Sources

1. IndustReal, arXiv 2310.17323v1: https://arxiv.org/pdf/2310.17323v1 (Table 4 p. 8; Sec. 4.4.3 p. 7; Table 1 p. 3; Eqs. 4-8 p. 4)
2. STORM-PSR, arXiv 2510.12385v1: https://arxiv.org/pdf/2510.12385v1 (Table 1 p. 14; p. 19)
3. PROVIA, arXiv 2609.20638: https://arxiv.org/pdf/2609.20638 (Table I p. 6; Table IV p. 8)
4. Vid2Coach, arXiv 2506.00717v2: https://arxiv.org/pdf/2506.00717v2 (Table 2 p. 10; p. 8)
5. BaGLM, arXiv 2510.16989v1: https://arxiv.org/pdf/2510.16989v1 (Table 1 p. 8; p. 4; p. 16; p. 18)
6. Pro2Assist, arXiv 2605.04227: https://arxiv.org/pdf/2605.04227 (pp. 15, 17, 18, 21)
7. EgoInstruct, arXiv 2509.22019v1: https://arxiv.org/pdf/2509.22019v1 (Table 6 p. 7)
8. PREGO, CVPR 2024: https://openaccess.thecvf.com/content/CVPR2024/papers/Flaborea_PREGO_Online_Mistake_Detection_in_PRocedural_EGOcentric_Videos_CVPR_2024_paper.pdf
9. DTGL, arXiv 2406.01486v3: https://arxiv.org/pdf/2406.01486v3
10. TI-PREGO, arXiv 2411.02570v3: https://arxiv.org/pdf/2411.02570v3
11. EgoPER, CVPR 2024: https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_Error_Detection_in_Egocentric_Procedural_Task_Videos_CVPR_2024_paper.pdf
12. HoloAssist, ICCV 2023: https://openaccess.thecvf.com/content/ICCV2023/papers/Wang_HoloAssist_an_Egocentric_Human_Interaction_Dataset_for_Interactive_AI_Assistants_ICCV_2023_paper.pdf
13. CaptainCook4D, arXiv 2312.14556v4: https://arxiv.org/pdf/2312.14556v4
14. AMNAR, arXiv 2503.22405v2: https://arxiv.org/pdf/2503.22405v2
15. Abdlkarim et al. 2023 (Quest 2): https://pmc.ncbi.nlm.nih.gov/articles/PMC10830632/ (read via the PMC OAI API)
16. HOT3D, arXiv 2411.19167v2: https://arxiv.org/pdf/2411.19167v2 (Table 2 p. 6)
17. Schneider et al. 2021, arXiv 2109.10607: https://arxiv.org/pdf/2109.10607 (Table 1 p. 6; Table 4 p. 10)
18. Bertolasi et al. 2025, Virtual Worlds 4(3): https://api.crossref.org/works/10.3390/virtualworlds4030031 (abstract)
19. Manzone et al. 2026, arXiv 2606.17427v1: https://arxiv.org/pdf/2606.17427v1 (p. 6)
20. STTAR, arXiv 2208.08880: https://arxiv.org/pdf/2208.08880 (pp. 1, 9, 11)
21. Kiefer et al. 2024, Sensors 24:6005: https://pmc.ncbi.nlm.nih.gov/articles/PMC11435464/
22. Chen et al. 2016, Open Forum Infect Dis: https://pmc.ncbi.nlm.nih.gov/articles/PMC4757761/
23. Haque et al. 2017, arXiv 1708.00163: https://arxiv.org/pdf/1708.00163 (Table 1 p. 10; p. 9)
24. Zhang et al., arXiv 2012.06948: https://arxiv.org/pdf/2012.06948 (Tables 1-2 p. 6)
25. FineBio, arXiv 2402.00293v1: https://arxiv.org/pdf/2402.00293v1 (Table 7 p. 8)
26. LabOS LSV dataset card: https://huggingface.co/datasets/cong-lab/lsv (README re-read by verifier B via https://huggingface.co/datasets/cong-lab/lsv/raw/main/README.md)
27. SODA, arXiv 2207.14096: https://arxiv.org/pdf/2207.14096 (Table 6 p. 14; bins p. 9)
28. AI-TOD-v2, arXiv 2206.13996: https://arxiv.org/pdf/2206.13996 (Table 4 p. 11; bins p. 7)
29. YOLO26, arXiv 2606.03748: https://arxiv.org/pdf/2606.03748 (Table 3 p. 12)
30. HoloCount, arXiv 2607.06420: https://arxiv.org/pdf/2607.06420 (Table 3 p. 9; p. 10; A.3 p. 16)
31. CountQA, arXiv 2508.06585: https://arxiv.org/pdf/2508.06585 (p. 22)
32. LVLM-Count, arXiv 2412.00686: https://arxiv.org/pdf/2412.00686 (pp. 22-23)
33. Molmo, arXiv 2409.17146: https://arxiv.org/pdf/2409.17146 (Table 1)
34. MMAD, arXiv 2410.09453: https://arxiv.org/pdf/2410.09453 (Table 8 p. 18; p. 7)
35. HANNDI, Madison et al. 2025, "Convolutional Neural Networks for Hole Inspection in Aerospace Systems", Sensors 25(18):5921 (doi 10.3390/s25185921, Crossref): https://pmc.ncbi.nlm.nih.gov/articles/PMC12473337/ (Table 1)
36. AVSCNet, arXiv 2001.06236v1: https://arxiv.org/pdf/2001.06236v1 (Table VI, PDF p. 10)
37. WHO checklist audio audit, J Patient Saf (doi 10.1097/PTS.0000000000000306): https://pmc.ncbi.nlm.nih.gov/articles/PMC6727909/
38. BCMA at a UK teaching hospital, Pharmacy 8(3):148: https://pmc.ncbi.nlm.nih.gov/articles/PMC7560167/
39. van der Veen et al., JAMIA (doi 10.1093/jamia/ocx077): https://pmc.ncbi.nlm.nih.gov/articles/PMC7646849/
40. Guo & Prabhakaran 2022, HoloLens 2 evaluation, arXiv 2207.09554: https://arxiv.org/pdf/2207.09554 (Sec. 4.5 p. 12)
41. BLE vs ESB on nRF54L15, arXiv 2604.07188v2: https://arxiv.org/pdf/2604.07188v2 (p. 9; Sec. V.C p. 15)
42. Hortelano et al. 2017, Sensors 17:372: https://pmc.ncbi.nlm.nih.gov/articles/PMC5336115/
43. Sartorius Picus 2: https://www.sartorius.com/en/products/pipetting/electronic-pipettes/picus-2 (Access Denied to the worker; re-read by verifier B on 2026-12-04: Connectivity section and FAQ)
44. Sartorius Cubis MCA manual: https://www.sartorius.com/download/920582/manual-cubis-mca-precision-balances-wmc6022-e-pdf-data.pdf (Access Denied to the worker; re-read by verifier B on 2026-12-04: PDF p. 35 SBI output setting, p. 52 protocol list)
45. Norbar NorTronic handbook (search extract only): https://www.norbar.com/Portals/0/NorbarProducts/operators_handbook/34472EN.pdf (E; the URL returns HTTP 404 on 2026-12-04 after a redirect to /uk_en/, host reachable)
46. Gemini Live cookbook sample (client code; line 223 `img.thumbnail([1024, 1024])` re-read by the fixer via raw.githubusercontent.com): https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI.py (also `data/software-platforms.yaml#google-gemini-3-8-live.sample_frame_max_px`)
47. Claude vision, image limits: https://platform.claude.com/docs/en/build-with-claude/vision
48. Ego-Exo4D, arXiv 2311.18259: https://arxiv.org/pdf/2311.18259 (Table 6, PDF p. 31; added by verifier B)
49. EgoWild, "Bringing Online Egocentric Action Recognition into the wild", arXiv 2211.03004v2: https://arxiv.org/pdf/2211.03004v2 (abstract; Tables I-II, PDF p. 5; added by verifier B)
50. YOLSE, ICCV 2017 workshops: https://openaccess.thecvf.com/content_ICCV_2017_workshops/papers/w11/Wu_YOLSE_Egocentric_Fingertip_ICCV_2017_paper.pdf (Tables 1-2, PDF p. 7; added by verifier B)
51. Vision-based safety system for barrierless human-robot collaboration, arXiv 2208.02010: https://arxiv.org/pdf/2208.02010 (Table IV, PDF p. 5; added by verifier B)
52. WinCLIP, CVPR 2023: https://openaccess.thecvf.com/content/CVPR2023/papers/Jeong_WinCLIP_Zero-Few-Shot_Anomaly_Classification_and_Segmentation_CVPR_2023_paper.pdf (Table 1, PDF p. 7; added by verifier B)
53. Duan, Zhao, Cao et al., "Aviation Lock-Wire Twisting Direction Detection Based on CCF-YOLOv7 Model", NCIC 2024, LNNS, 2025, pp. 897-906 (doi 10.1007/978-981-96-5006-4_78; metadata via https://api.crossref.org/works/10.1007/978-981-96-5006-4_78, no abstract there; the 83.33% stays a search extract)

## Verification log (2026-12-04)

Side lane B-55: two verifiers re-read the UNVERIFIED and recalled values of this note and `data/perception-channels.yaml`; an auditor then re-opened a sample of their checks.

**Checks reported by the verifiers (74):** 57 confirmed, 14 corrected, 2 unreachable (Norbar NorTronic handbook; CCF-YOLOv7 lock-wire chapter), 1 not found (the missing-screw Faster R-CNN paper). Several checks were made by both verifiers.

**Corrections made by the verifiers:** STTAR per-event sigma 2.4 → 2.45 mm and sim-equivalent sigma 2.84 → 2.89 (3.07 / 1.253; the metric is a translation error between the planned and real k-wire trajectory, and the paper does not say 2D or 3D; a 3D reading gives 1.92 / 2.40). Tiled-detector 14 px: value kept, with a scale caveat (SODA-D runs on patches upscaled 1.5x). HoloCount 19.3 px is the square root of the box area. HANNDI first author is Madison. AVSCNet Table VI is on PDF p. 10. "Quiet room" was removed from the HoloLens 2 speech record. BLE advertising loss is 16.24%. Picus 2 and Cubis wording changed. HoloAssist precision 9.68-12.96% (15.00% is the random baseline). EgoPER is Table 3, AMNAR Table 1. LabOS PMD camera not stated. WHO section names, BCMA details. Chen 2016 scenario-3 false positive is an extra touch, not a merge.

**Auditor sample:** 39 of the confirmed or corrected checks, chosen first from values that `designs/lofi/params.yaml` and `designs/hifi/params.yaml` cite. Each source was re-opened by curl (arxiv.org, openaccess.thecvf.com, the PMC OAI API, api.crossref.org) or WebFetch. No web searches were used.

| Check (design that cites it) | Source re-opened | Result |
|---|---|---|
| `chan-step-ondevice-psr-errorruns` recall 0.816, psr_delay_s 20.4, fp_per_step 0.184, fp_per_min_program_rate 0.064 (HiFi step) | arXiv 2310.17323v1 Table 4 p. 8 (B3, recordings with errors: POS 0.731, F1 0.816, τ 20.4 s). Program rate recomputed from `assistant/procedures/*.yaml` dur_s midpoints: 66 steps / 190.54 min = 0.3464/min; 0.184 × 0.3464 = 0.0637 | Upheld |
| `chan-step-ondevice-psr` recall 0.883, delay 22.4 s, fp_per_min_program_rate 0.041 | Same table (all recordings 0.797 / 0.883 / 22.4); p. 7 (724 completions, 35 videos with errors); p. 3 (84 videos, 5.8 h); 0.117 × 0.3464 = 0.0405 | Upheld |
| `chan-well-marker-tool` sigma_mm_per_event 2.45, sigma_mm 2.89, inputs 2.32 / 3.25 / 3.64 mm (HiFi well) | arXiv 2208.08880 p. 11: "translation and angular errors between the optimal and real trajectories", CT before and after, 21 trajectories per participant; M = 2.32 (SD 1.40), 3.25 (1.45), 3.64 (1.47) mm; "tip-to-target" does not appear. Recomputed with the `assistant/sim/perception.py` well formula (half pitch 4.5 mm, 2-of-3): per-event 2.45 → p_wrong 0.0641, sim-equivalent 2.887 (3D reading 1.924 → 2.399) | Upheld (correction right) |
| `chan-count-detector-tiled.min_px` 14 and the scale caveat; `chan-count-detector-640` table values (HiFi count and detail) | arXiv 2207.14096 PDF p. 13 ("800 × 800 patches ... resized to 1200 × 1200 during training and testing"), Table 6 p. 14 (Cascade RCNN 14.1 / 27.5 / 37.1 / 46.9; YOLOX 13.6 / 25.1 / 30.9 / 30.4), area bins p. 9; arXiv 2206.13996 Table 4 p. 11 (DetectoRS w/ NWD-RKA 9.7 / 24.2 / 29.8 / 39.3; Faster R-CNN R-50 0.0 / 9.2 / 24.6 / 37.0), bins p. 7 | Upheld (value 14 stays UNVERIFIED) |
| `chan-voice-checklist-audit` compliance 0.74 and sections B / A / C 89 / 81 / 39 (both designs) | PMC6727909 via the OAI API: "correctly performed 74% of the time", paper audit 96.8%, abstract 73.6% vs 97.6%, sections 89 / 81 / 39%, question 9 in section A 52%; VTE item (section B question 10) is in the preincision checklist | Upheld |
| `chan-zone-fixed-depth` fp_per_min 0.32, sensitivity 0.997, ppv 0.987, wording (both designs) | PMC4757761 via the OAI API: 22 + 97 + 68 + 181 = 368 touches; 4 window-reflection false positives (270 s); scenario 3 "falsely detected parts of 2 separate touches as an additional touch"; scenario 4 two touches 1 s apart reported as one; 5 / 945 s × 60 = 0.317 | Upheld |
| `chan-step-vlm-zeroshot` recall 0.433, recall_at1_ht_step 0.574, latency 2.1 s (LoFi step) | arXiv 2510.16989v1 Table 1 p. 8 (BaGLM HT-Step 57.4, Ego4D Goal-Step 43.3; CrossTask 59.8); p. 18 (0.088 + 0.814 + 1.201 s, about 2.1 s per 2-s segment, one 10-step HT-Step video, excluding step-dependency generation and model loading; H100 64 GB) | Upheld |
| `chan-well-handpose-hot3d` mkpe 15.4 / 10.9 (LoFi well) | arXiv 2411.19167v2 Table 2 p. 6 (UmeTrack + HOT3D-Quest3: 1 view 15.4, 2 views 10.9; UmeTrack-only 24.2); hand shape and ground-truth 2D boxes given | Upheld |
| `chan-detail-mllm-1shot` fp 0.30, per-model fp, defect hit rates (LoFi detail) | arXiv 2410.09453 Table 8 p. 18; Table 2 p. 7 gives the same accuracy values (68.63, 60.14, 64.33) for Anomaly Discrimination, "the average accuracy of normal and abnormal". Recomputed 0.082 / 0.615 / 0.368 / 0.301 / 0.106 / 0.038, median 0.301 | Upheld |
| `chan-detail-trained-cnn` fp 0.074, precision_all 0.941, vendor Madison, 8.0 cm standoff, 16-frame stack, single-box mode (HiFi detail) | PMC12473337 via the OAI API, Table 1 (All 337: 0.941 / 0.940; Clean Hole 79: 0.973 / 0.926); "minimum standoff distance of 3.15″ (8.0 cm)"; "focal sweep of sixteen images"; YOLOv7-Tiny "in single-bounding-box mode, as a classifier"; Crossref 10.3390/s25185921 first author Garrett Madison, vol. 25 issue 18 | Upheld |
| `chan-count-vlm-crop` / `-1024` values 39.6, 84.1, 73.3, 55.2, 38.6, 82.4; 19.3 px, 995 boxes, 101 images (LoFi count and detail) | arXiv 2607.06420 Table 3 p. 9: column headers read by x-position put Small 16th and Null.T. 18th of 20 subsets; A.3 p. 16 (median 19.3 px, all ≤ 32 px, 101 samples, 995 boxes) | Upheld |
| `chan-tool-ble.packet_loss_pct_advert_1x` 16.24 | PMC5336115 Table 1 (16.24 / 2.79 / 0.00%); line of sight, 50 cm | Upheld |
| `stat-hololens2-speech-command-agreement`: "quiet room" removed; 79.12 / 80.97 | arXiv 2207.09554 (14 pp.): no "quiet", "noise" or "noisy" anywhere; Sec. 3.5 p. 6 (each command once, recognised commands counted); Eq. 9 p. 11; values p. 12 | Upheld |
| HoloAssist row (F1) | ICCV 2023 paper Table 7 p. 8: mistake precision Random 15.00, RGB 12.96, Hands 12.5, R+H 9.68; F-score 40.19 (Hands) | Upheld |
| AVSCNet page (F6) | arXiv 2001.06236v1 Table VI on PDF p. 10 (AVSCNet Pm AP 0.714, AR 0.862) | Upheld |
| `chan-voice-scan-confirmation` 0.95 (HiFi voice note) | PMC7560167 Sec. 3.4: 255 of 294 doses scannable; 243 scanned, "95% of scannable doses" | Upheld |
| Sartorius Picus 2 wording (F8) | WebFetch of the Picus 2 page (curl: HTTP 403): Bluetooth; "can receive commands / instructions from an external system"; confirmation sent back once a step is done; USB named for charging | Upheld |
| Sartorius Cubis wording (F8) | Manual fetched by WebFetch (curl: HTTP 403): p. 35 SBI "Output ... with or without stability" is right, but **xBPI is named** as a protocol setting on the Ethernet, COM-RS232 and USB-B menus, pp. 63-65 | **Partly wrong: fixed** in F8 and the `chan-tool-ble` notes |

Result: 38 of 39 sampled checks upheld; 1 partly wrong edit fixed (the claim that the Cubis manual does not name xBPI). The Norbar "unreachable" result was re-checked: `www.norbar.com/.../34399.pdf` still redirects to `/uk_en/` and returns 404.

**Hosts the verifiers asked for:**
- media.norbar.com: the current NorTronic operator's handbook (part 34399 per a search extract), to verify 2,400 stored time-stamped readings and BLE streaming and resend behaviour. The proxy refuses the host; www.norbar.com paths return 404.
- norbar.com (bare domain, also refused): the same handbook at the legacy Portals path.
- link.springer.com (reachable, but serves a JavaScript challenge to curl): the CCF-YOLOv7 lock-wire chapter, doi 10.1007/978-981-96-5006-4_78, to verify the 83.33% twist-direction accuracy and its dataset.
- www.sartorius.com is intermittent: verifier B reached it, but curl got Access Denied at audit time; WebFetch worked.

**Still UNVERIFIED:**
- Search extracts only (E): Norbar NorTronic 2,400 readings and its BLE ASCII protocol; KTC resend after reconnect; Gilson PipettePilot with Bluetooth off; CCF-YOLOv7 lock-wire 83.33%; missing-screw Faster R-CNN 0.627 / 0.879 (paper not located).
- Mapped or derived values in `data/perception-channels.yaml` stay tagged UNVERIFIED (43 specs). Their inputs were re-read; the metric mapping is a judgement: F1 read as recall at P = R (`chan-step-ondevice-psr*`, `-stormpsr`); R@1 or Step-Acc read as recall (`chan-step-vlm-*`); MKPE or mean error / 1.596 or / 1.253 read as sigma (`chan-well-*`, including STTAR's unstated 2D or 3D); `chan-zone-fixed-depth.fp_per_min` (scenario-4 duration CONFLICT 480 vs 408 s); min_px thresholds (`chan-count-*`); always-answer count fp 1.0; the MMAD false-reject identity (`chan-detail-mllm-1shot`); clean-hole recall read as detail.fp (`chan-detail-trained-cnn`); audit fidelity and scan rate read as voice compliance; HoloLens 2 binary reading 0.88. `chan-voice-checklist-audit.self_reported_pct` stays CONFLICT (96.8% body vs 97.6% abstract).
- Not published (stored null): head-worn or gloved-hand zone recall, VLM step false-detection rate, trained counter false-count rate, tool.p field delivery rate, pipette-tip-over-well accuracy.

**Outside this lane's files:** `designs/hifi/params.yaml` `well.sigma_mm` still says 2.84 and its note and `policy.well_alerts` src say "2.4 mm per event"; the record now stores 2.89 (2.45 per event). `calc.sources` accepts it (2% tolerance), but the HiFi designer should update the value and the text. `designs/hifi/design.md` line 455 says the same.
