# Perception gaps: published numbers for the ASSUMED channel leaves (zone recall, VLM step false detections, trained count error, connected-tool delivery)

- **Topic:** citable values for the five `ai.channels` leaves that both designs still carried as ASSUMED at the start of cycle 2: LoFi `zone.recall` (0.5) and `step.fp_per_min` (0.1); HiFi `zone.recall` (0.85), `count.fp` (0.05) and `tool.p` (0.99). Each value is mapped onto what `assistant/sim/perception.py` does with it.
- **Date researched:** 2026-12-04
- **Role:** researcher (item `perception-gap-records`, backlog B-33, B-52), revised by the item's fixer after a three-lens red-team review the same day
- **Cycle:** 2
- **Method note (read first):** four scouts searched and read primary sources. The worker re-read every decisive number on 2026-12-04 from the primary PDF (arxiv.org, with pdftotext) or the full text through the PMC OAI API, and used 5 web searches. The fixer re-read the pages the review disputed (Yagi Table 1 and A.3; ENIGMA-51 Sec. 4.1 and Table 3; VISOR Table 4; GlovEgo-HOI Tables 1-3; Pro2 Bench pp. 3, 6, 16, 22; Wang Tables 1-6 and text; Deol Results; Feldman Sec. 3; Tipparaju Secs. 3.1-3.2) and used no web searches. Literal search queries are listed under each null result, taken from the scout and worker transcripts. Marks:
  - **R** = re-read on 2026-12-04 by the worker or the fixer at the cited page or table.
  - **S** = read today by a scout from the primary source, not re-read.
  - **E** = search-engine extract only (host refused, unreachable or 404): `UNVERIFIED`.
  - `derived` = arithmetic in this note (formula given), tagged `UNVERIFIED` in the YAML; `CONFLICT` = the source is internally inconsistent.
- **Structured records:** `data/perception-gaps.yaml` (6 records, ids `gap-*`). Only two specs hold a value meant for a design leaf: `gap-zone-interaction-headworn-enigma51.recall` and `gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`. Every other key is context, and context that is a share, score or probability is stored in percent (`_pct`) or as a count or per-hour rate, so no context key can pass the 2% value check for a 0-1 channel leaf. A check over every spec at every current `ai.*` design value (both tiers) found no context key that grades above 0 at a design value.
- **Not edited (side-lane rule):** `research/perception-channels.md`, `data/perception-channels.yaml`, `designs/`, `assistant/sim/model.yaml`, `research/INDEX.md` (needs a rebuild for this note).

## Summary

Two of the five leaves have a candidate record, and three are documented null results. Each candidate grades 0.5 if a design cites it at the record's value, and each is worse than the pre-cycle design value:

- **LoFi zone.recall: null result (F1).** The only off-the-shelf per-event figure, a contact-boundary F-measure (0.477), is not per-onset recall: on the same metric a predictor that never detects an onset scores 0.394. 0.5 stays ASSUMED and is probably optimistic for a 0.2-fps VLM with gloves.
- **HiFi zone.recall: 0.57** (trained head-worn contact-event detector, ENIGMA-51); pre-cycle value 0.85. The concurrent HiFi design item already carries 0.57.
- **LoFi step.fp_per_min: 1.96** false step events per minute (zero-shot frontier VLMs on smart-glasses clips, at the LoFi's own one-crop-every-5-s cadence); current 0.1. That is a lower bound (F2).
- **HiFi count.fp: null result under the current simulator semantics (F3).** The simulator uses count.fp as P(wrong count | unresolved). The published trained-counter errors are resolved-but-wrong shares, which have no simulator slot, and the one per-image share (13.7%) is internally inconsistent in its source (CONFLICT). The concurrent HiFi design item carries 0.137 from that source; this note does not support it.
- **HiFi tool.p: null result (F4).** Nobody publishes the share of tool readings reaching a host within a step; the one field report is qualitative ("severe message loss" on a Bluetooth tool line).

Nobody publishes per-event recall or false triggers per minute for a head-worn or gloved hand-in-zone detector. Every candidate value is a mapping, not a measurement.

## Findings

Pre-cycle design values (`designs/*/params.yaml` at the start of cycle 2): LoFi zone.recall 0.5 (ASSUMED), step.fp_per_min 0.1 (ASSUMED), zone.fp_per_min 0.32 (sourced); HiFi zone.recall 0.85, count.fp 0.05, tool.p 0.99 (all ASSUMED), step.fp_per_min 0.064 (sourced). On the evening of 2026-12-04 the concurrent HiFi design item had changed zone.recall to 0.57 and count.fp to 0.137, both with derived srcs citing the papers below directly.

### F1. Aseptic zone recall (`ai.channels.zone.recall`, LoFi and HiFi)

**How the simulator uses it** (`Perception.observe`, aseptic-zone block): each injected breach is detected once with probability `recall`, emitted at the breach time plus fast-path latency; false triggers are Poisson at `fp_per_min` during zone steps (WL-3 has 5). The scorer (`assistant/sim/run.py` `score_run`) credits a compatible alert on the error's step at or after the error; a breach error commits at the end of its own step (`assistant/procedures/wl3_passage.yaml`), so a detection anywhere in the rest of the step counts as before commit.

**Null result (direct quantity).** No study publishes per-event recall at a stated precision, or false triggers per minute, for detecting a hand entering a defined region (biosafety-cabinet sash, sterile field, open vessel) from a head-worn camera, bare-handed or gloved. The hits were vendor claims with no numbers, timestamp localisation of a single known interaction per clip (EgoLoc, arXiv 2506.03662: no misses or false triggers can occur), or frame-exact trained contact spotting (arXiv 2611.13486). This matches `data/perception-channels.yaml#chan-zone-fixed-depth` (recall "not published"). Queries (verbatim):
- Scout 1 (11):
  - `egocentric hand-object contact prediction precision recall F1 arXiv Yagi pseudo-labeling`
  - `egocentric camera hand hygiene OR aseptic technique OR sterile field breach detection sensitivity head-mounted`
  - `FineBio dataset biological experiments gloves hand object detection manipulated object AP results`
  - `HoloLens 2 OR Quest hand tracking wearing gloves nitrile latex tracking loss detection rate study`
  - `computer vision detection aseptic technique violation biosafety cabinet OR cleanroom OR isolator video deep learning sensitivity precision recall`
  - `"Enhanced Intervention Detection in Aseptic Fill Using AI/ML" ISPE accuracy interventions detected`
  - `egocentric industrial hand-object interaction detection contact state AP ENIGMA-51 OR EgoISM-HOI gloves`
  - `deep learning video detection of sterile field breach OR sterility break operating room sensitivity specificity study`
  - `egocentric smart glasses laboratory safety violation detection gloved hand touching contamination dataset recall arXiv`
  - `Ital-IA 2025 HoloLens 2 glove detection interactions ENIGMA-51 egocentric safety precision recall results`
  - `gloved hands egocentric hand detection MediaPipe OpenPose recall below 0.07 WiLoR recall 0.39`
- Worker (1): `zero-shot vision-language model hand-object contact state egocentric benchmark GPT-4o Gemini accuracy "contact" arXiv 2025`
- Sources read: [1]-[9] below.

**Nearest published per-event numbers: hand-object contact events in egocentric video.**

| Source | Setting | Metric | Value | Read |
|---|---|---|---|---|
| Yagi 2021 [1] Table 1 p. 8; metric Sec. 4.2 p. 8 | EPIC-KITCHENS kitchens, 700 test tracks; hand mask and object box track given as inputs (object boxes annotated; hand masks from the authors' segmentation network, A.3 p. 16); frames at 25 or 30 fps (p. 15) | Boundary Score: per-track F-measure of contact/no-contact boundaries matched within 6 frames | **Fixed (always contact, never predicts a change) 0.394.** Off the shelf: Shan-Full (100DOH 100k+ego) 0.477, Shan-Contact 0.516, ContactHands 0.440, IoU heuristic 0.505. Trained in-domain: Proposed 0.681, Supervised (train+val) 0.636 | R |
| Yagi 2021 [1] Table 1 p. 8; A.3 p. 16 | Same; 1,200 annotated tracks: 284 constant contact, 670 mixed, 246 never in contact | Balanced frame accuracy | Fixed 0.500; Shan-Full 0.746; Proposed 0.836. The frame-based detectors "performed equal or worse than IoU, producing many false positive predictions" (Sec. 4.4) | R |
| ENIGMA-51 [2] Table 3 p. 8; task Sec. 4.1 p. 7 | HoloLens 2 RGB 2272x1278 at 30 fps, industrial board repair, 22 h, 14,036 interactions (p. 5); ActionFormer baseline, offline | "First contact vs de-contact" point-level detection p-mAP (%), mean AP over the two classes, at 1 / 2 / 5 / 10 s offset; mean over the ten thresholds 1-10 s | 56.97 / 59.93 / 66.09 / 74.02; mean 66.41 (take vs release mean 41.45) | R |
| ENIGMA-51 [2] Table 4 p. 8 | Same, per frame | AP Hand / AP Hand+State | 90.81 / 73.31 | R |
| GlovEgo-HOI [3] Tables 2-3 pp. 4, 6 | GlovEgo-HOI-Real test (EgoISM-HOI frames, 19 subjects); 16.56% of test hands carry work gloves inpainted by a diffusion model; real training set 1,010 images | AP Hand+State | Real-only 42.85-49.42 (10-100% of the real data); synthetic + real 46.72-48.97 (10-50%) and 51.16 (100%); synthetic only, zero-shot 30.25. Real-only contact estimation "remains capped around 43%" (p. 6) | R |
| Microsoft HoloLens 2 glove guidance [4] (last updated 2024-06-24) | HoloLens 2 hand tracking | Pass / fail, "for informational purposes only" | Nitrile disposable gloves: white, purple, blue pass; black fails. Dark rubbery materials absorb the IR depth illumination | R |
| VISOR [5] Table 4 p. 9 | EPIC-KITCHENS, PointRend + contact heads | Test mask AP Hand / Hand, Contact | 95.4 / 78.7 | R (fixer) |
| FineBio [7] Table 8 p. 9 | Head-mounted GoPro, mock molecular-biology lab | Box AP50 hand / hand + manipulated object | 96.8 left, 94.5 right / 6.5 left, 22.2 right | S |
| HOI-DETR [8] Tables 3, 5 p. 13 | Zero-shot on FineBio val | AP50 hand / first (touched) object | 86.6 / 55.8 (Hands23 74.4 / 26.0) | S |
| Chen 2016 [9] | Fixed overhead Kinect, bed zone | Sensitivity / false triggers per minute | 0.997 / 0.32 (derived): the only measured zone false-trigger rate; `chan-zone-fixed-depth` | recorded, VB |

**Mapping (derived, UNVERIFIED):**
- zone.recall ≈ an event-detection AP read at precision = recall, one breach = one contact event. No paper publishes recall at an operating point.
- **LoFi: null result; 0.5 stays ASSUMED.** The worker's draft offered `gap-zone-contact-offtheshelf-epic.recall` = 0.477 (Shan-Full's Boundary Score). The red team refuted it, and the fixer confirmed the refutation and withdrew the key:
  - Boundary Score is a per-track F-measure that credits tracks with no contact change when no change is predicted. The Fixed baseline always predicts contact, so it never detects an onset (per-onset recall 0), yet it scores **0.394** (Table 1).
  - 530 of the 1,200 annotated tracks (284 constant contact + 246 never in contact) have no contact change (A.3).
  - Shan-Full's 0.477 is therefore only 0.083 above a zero-recall predictor, and below the IoU heuristic (0.505).
  - Its per-onset recall is not published. If the 0.394 floor is the share of no-change test tracks, recall on the tracks that do change lies between (0.477 − 0.394)/0.606 = 0.14 and 0.477/0.606 = 0.79 (derived). That is too wide to back a value.
  - Further caveats: hand masks and object boxes are given as inputs; the source runs at 25-30 fps on bare hands; the LoFi is a 0.2-fps VLM with gloves.
  - The record stays as context, stored in percent.
- **HiFi → `gap-zone-interaction-headworn-enigma51.recall` = 0.570** (p-mAP at the 1-s threshold). It is head-worn, industrial and trained in-domain, which is the HiFi class.
  - The 1-s threshold is the conservative end. The scorer credits a detection anywhere between the breach and the end of its step, so the 10-s value (0.74) and the 1-10 s mean (0.664) are the less conservative readings. But a looser p-mAP threshold also credits predictions up to t s *before* the event (the matching rule is |predicted − true timestamp| ≤ t, p. 7), which the scorer refuses.
  - p-mAP is the mean over the first-contact and de-contact classes; first contact alone is not published.
  - The baseline is offline, so an online detector would likely do worse.
  - Gloves are not stated; GlovEgo-HOI lists ENIGMA-51 without PPE annotations (Table 1, p. 3). GlovEgo-HOI-Real reports AP Hand+State 42.85-51.16 on a different dataset and model, where only 16.56% of test hands are gloved and the real training set is 1,010 images. The paper does not isolate a glove effect, so no glove penalty can be derived from it (open question 6).
- **Robust conclusion:** trained egocentric contact-event figures are 0.57-0.74 (ENIGMA-51 p-mAP) and 0.68 (Yagi boundary F with given masks); per-frame contact AP reaches 0.787 (VISOR). **HiFi's 0.85 is above all of them, optimistic by 0.06-0.28.** For the LoFi, no off-the-shelf per-event figure exists; 0.5 is unsupported and probably optimistic for a 0.2-fps VLM with gloves.
- zone.fp_per_min: no egocentric rate is published. At precision = recall = 0.57 a detector makes about 0.43 false events per true event (R(1 − P)/P, derived), but contact events (about 10.6 per minute in ENIGMA-51) are not zone approaches, so no per-minute rate follows. `chan-zone-fixed-depth.fp_per_min` (0.32) stays the only measured value.

### F2. VLM step false detections (`ai.channels.step.fp_per_min`, LoFi)

**How the simulator uses it** (spurious-step block): Poisson(`fp_per_min` × run minutes) spurious `step_seen` events, uniform in time over the whole run, each on a step within ±2 of the current one. LoFi has `trust_sequence` false, so they never alert; they mark steps seen and advance gates (`research/perception-channels.md` F1-F2).

**No paper publishes false step detections per minute for an online zero-shot VLM** (also `chan-step-vlm-zeroshot.fp_per_min`: not published). The likeliest direct source, ICMI 2026 "Great! The Next Step Is..." [17] on in-stream step-completion detection with foundation models, could not be read (erichorvitz.com does not resolve; dl.acm.org serves a browser challenge). Queries (verbatim):
- Scout 2 (9):
  - `zero-shot online procedural step detection vision-language model egocentric streaming false positives precision IndustReal OR EgoPER OR CaptainCook4D`
  - `GPT-4o OR Gemini zero-shot step recognition assembly procedure egocentric video precision recall online "step" detection AR assistant evaluation`
  - `vision-language model zero-shot procedure step recognition IndustReal OR "HoloAssist" OR "EgoPER" GPT-4o Qwen2.5-VL false positive mistakes benchmark 2025`
  - `streaming video LLM proactive procedural assistance step transition detection "false alarm" OR "false positive rate" egocentric benchmark Ego4D GoalStep online`
  - `ICMI 2026 proactive step completion intervention egocentric "next step" VLM timing evaluation arXiv Horvitz`
  - `"Great! The Next Step Is" proactive assistance multimodal foundation models step completion detection results false positives early detections`
  - `zero-shot "procedure step recognition" vision-language model IndustReal Gemini OR GPT OR Qwen F1 delay`
  - `vision language model assembly step verification augmented reality maintenance "false positive" rate GPT-4o OR Gemini egocentric HoloLens evaluation 2025 2026`
  - `smart glasses proactive AI assistant user study unnecessary interruptions per minute OR "per hour" step tracking VLM false triggers procedural task`
- Worker (1): `"The Next Step Is" proactive assistance multimodal foundation models step completion detection Andrist Bohus arXiv`

**Derivable source: Pro2 Bench [10].** At each decision point a model sees the 8-s clip ending at t (up to 16 frames at 2 fps, pp. 3, 6) and the reference dialogue history, and answers silent or interrupt. Interrupt points sit at step boundaries and out-of-plan onsets. A silent point has no interrupt point within its clip or the following 2 s (p. 3), so silent points exclude the 8 s after and the 2 s before each boundary. A false interrupt is the model declaring a step done, or a deviation, mid-step: a spurious `step_seen`. EgoProactive is 700 sessions, 31.4 h, about 30 participants on consumer smart glasses (p. 3).

The paper gives interrupt F1 (IF1) and silent F1 (SF1) per source (Tables 15-16) and the class counts (Table 5, p. 16). With FN = a and FP = b, IF1 = 2(I − a)/(2I − a + b) and SF1 = 2(S − b)/(2S − b + a) give the confusion matrix (derived). Check: the counts reproduce Table 6's constant baselines (HoloAssist always-interrupt .347, always-silent .319; EgoProactive .350 / .315).

| Source, config | Model | IF1 / SF1 (R) | False interrupts per silent decision (derived) | Interrupt precision / share found (derived) |
|---|---|---|---|---|
| EgoProactive (smart glasses; 5,338 interrupt / 4,561 silent points), zero-shot, no plan, Table 16 p. 22 | Kimi K3 | .462 / .648 | 0.150 | 0.726 / 0.339 |
| | Gemini 3.6 Flash | .590 / .685 | 0.159 | 0.777 / 0.475 |
| | GPT-5.6 | .602 / .686 | **0.168** | 0.775 / 0.492 |
| | Claude Opus 5 | .695 / .680 | 0.280 | 0.734 / 0.660 |
| | Gemma 31B | .592 / .577 | 0.385 | 0.629 / 0.559 |
| | Inkling | .646 / .493 | 0.560 | 0.596 / 0.705 |
| | Qwen 27B | .486 / .413 | 0.582 | 0.492 / 0.481 |
| | Muse 30B | .502 / .396 | 0.612 | 0.494 / 0.510 |
| | median of all eight | | 0.332 | |
| EgoProactive, "Plan" control (best of fixed or row-local plan, p. 13) | GPT-5.6 / Gemini / Opus | .586/.665; .640/.685; .659/.621 | 0.202 / 0.207 / 0.362 | |
| HoloAssist (HoloLens 2; 1,695 / 1,493), no plan, Table 15 p. 21 | GPT-5.6 / Gemini / Opus | .417/.532; .352/.523; .600/.495 | 0.370 / 0.357 / 0.533 | |

The derivation assumes every output parsed as silent or interrupt. The paper scores invalid outputs as errors and does not publish their share for zero-shot models.

**Mapping to `fp_per_min`.** A deployed VLM step recogniser polls, so its false events scale with polls (time), not with steps. This is the opposite of PSR, which reports each completion once (`research/perception-channels.md` F1). The Pro2 authors' own system also decides at a fixed cadence (every 500 ms, p. 6).
- **Stored value:** `gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` = 0.168 × (12 − 0.346) = **1.96 per minute**. That is the LoFi's planned cadence (one Claude Haiku 5.5 crop every 5 s, `designs/lofi/design.md` section 11), less the program's 0.346 boundary decisions per minute. 0.168 is the median of the three proprietary models on the smart-glasses source.
- The worker's draft stored 1.20 (one decision per 8-s clip, 7.5 per minute). The clip length is not a decision rate, and the LoFi does not use that cadence, so 1.20 is kept only as context (`fp_per_min_8s_clip`). The draft's 5-s figure (2.02 = 0.168 × 12) dropped the boundary subtraction and is withdrawn.
- **It is a lower bound.** Silent points exclude the polls in the 8 s after and the 2 s before each boundary, which are the hardest for a deployed recogniser (the finished step is still in view). 0.168 is also the third-lowest of the eight no-plan models.
- Claude Opus 5, the tested model from the LoFi's vendor, gives 0.280 per decision: 3.26 per minute at the 5-s cadence. The all-eight median (0.332) gives 3.88 per minute (derived). Haiku 5.5 is a small model and is untested.
- Per true step the benchmark shows 0.143 false interrupts, and per hour of its video 24.4 (0.41/min). Both ratios are set by how densely annotators placed silent points (2.42 per minute; 0.85 per interrupt point), not by any deployed polling rate, so they are context only and must not back `fp_per_min`.
- **Not covered:** correlation between consecutive polls, a k-of-n debounce, and errors compounding through the model's own history. No paper publishes a debounced rate.
- **Result:** LoFi's 0.1 is about **20× optimistic** for a zero-shot frontier VLM at its own cadence, and more for a smaller model. One crop per call also carries less evidence than a 16-frame clip.

**Context (other step-detection results):**

| Source | Zero-shot? | Number | Derived false steps | Read |
|---|---|---|---|---|
| Feldman et al. [12] Table 4 p. 7: online VLM on EgoPER, Qwen3.8-27B with LoRA, growing windows whose end is extended by 5 s per call, sampled at 1 fps (Fig. 1, Sec. 3), B200 | No (fine-tuned) | Step F1@0.5 93.6 (joint), 724 predicted vs 694 annotated segments; untuned backbone mistake F1@0.5 only 8.9 (p. 7) | 0.087 per true step if pooled: 0.03/min at 0.346 steps/min | R |
| ZeProM [13] Table 4a p. 7, EgoPER, offline whole video | Yes | TAS F1@0.5 59.5 | 0.405 per step at P = R | S |
| EgoInstruct [14] Table 6 p. 7, Aria, offline, Gemini-2.5-pro video only | Yes | F1@10/25/50 81.8 / 73.5 / 55.2 | 0.18-0.45 per step | S (VB in `research/perception-channels.md`) |
| EgoProactive challenge [11] Table 1 p. 3: one decision per 8-s segment | Untuned Qwen3.5 base | Interrupt P/R 0.00/0.00 (always silent); fine-tuned generative model precision 1.00 at 0.14 of interrupts found | n/a | S |
| ProAct [15] Table 1 p. 7 | Yes | Step accuracy 3.06-11.99% (GPT-4o 8.70, Gemini-2.5-Pro 11.99) | n/a | S |
| OVO-Bench SSR [16] Table 1 p. 8 (COIN) | Yes | Accuracy: Gemini 1.5 Pro 74.24, GPT-4o 73.21; humans 89.67; false and missed responses not split | n/a | S |

### F3. Trained count error (`ai.channels.count.fp`, HiFi): null result under the current simulator semantics

**How the simulator uses it** (counts block): p_res = IN_VIEW (0.85) × sigmoid((feature px − min_px)/3). A resolved count is emitted **correct at any N**. Otherwise, with probability `fp`, expected ± 1 is emitted, and `assistant/engine.py` alerts on any n ≠ expected. HiFi gates: am1 tool board N=14, am2 fasteners N=24, am2 loose items N=0, am4 turnbuckles N=4. At HiFi's min_px 14 every gate resolves, so p_res ≈ 0.85. So `count.fp` is P(wrong count | unresolved): about 1.0 for a counter that always answers (the program convention, `data/perception-channels.yaml#chan-count-vlm-crop.fp`; the cycle-1 LoFi fix called a wrong-answer share "context, not a value for count.fp") and about 0 for one that abstains when the gate is not found.

**Null result.** No paper publishes that quantity: whether a trained small-part counter answers, and how, when the gate is out of view or unresolved. No paper publishes the wrong-count probability of a trained small-part counter as a function of N from a close-range or head-worn camera either (also `chan-count-detector-tiled.fp`: not published). What is published is the error on images where the parts are in view, a resolved-but-wrong error that the simulator sets to zero. **No record offers a count.fp value.** The worker's draft offered `gap-count-rebar-uav-trained.fp` = 0.137. The engineering red-team lens refuted it, and the fixer withdrew it for two reasons:
- **Meaning.** Citing 0.137 as count.fp gives about 0.15 × 0.137 = 0.021 simulated wrong counts per gate, against at least 0.85 × 0.137 = 0.116 for a detector answering whenever the gate is in view. In the simulator a larger count.fp also **raises** count-error detection, because an unresolved gate emits expected ± 1, which alerts whether or not a part is missing (F5). The leaf would go from grade 0 to 0.5 with no modelled change.
- **Source consistency (CONFLICT).** Wang [18] defines rebar-count accuracy as "the proportion of images for which the predicted rebar count equals the ground-truth count", on 146 test images. But none of the 15 distinct test-set accuracies in Tables 4 and 6 equals k/146 at two decimals: 86.27% × 146 = 125.95, and 126/146 = 86.30%. Every test accuracy is also 0.981-0.991 × the same row's AP50 (86.27/87.71 = 0.984). The paper reports a validation column and a validation-set confidence threshold while describing only a random 80/20 train/test split of 728 images, and it calls the test sites "previously unseen" while also calling the split random. The reported figure may not be the per-image share it is defined as.

Queries (verbatim), scout 3 (12):
- `screw counting deep learning detector counting accuracy exact count images arxiv`
- `fastener counting YOLO "counting accuracy" bolts nuts aircraft inspection`
- `ScrewCount benchmark dense screws nuts counting MAE arxiv`
- `rebar counting detection per-image counting accuracy exact count error rate YOLO dataset`
- `industrial parts counting detector "exact" count accuracy versus number of objects per image screws nuts washers close-range dataset`
- `aircraft skin rivet fastener detection YOLO missing fastener counting recall precision close-range images Sensors Aerospace MDPI`
- `steel pipe or bar end-face counting YOLO "counting accuracy" per image percentage images counted correctly dense close-range`
- `surgical instrument counting deep learning tray exact count accuracy per image YOLO detection missing instrument`
- `test tube rack detection deep learning laboratory automation tube presence counting accuracy per rack image`
- `pill tablet counting smartphone deep learning detector exact count accuracy by number of pills per image`
- `detection-based counting exact accuracy falls as object count increases YOLO trained counter results by count range bins table small objects`
- `"missing fastener" OR "missing bolt" detection deep learning image-level accuracy false alarm rate inspection panel bolts per image`

Sources read: [18]-[22].

| Source | Setting | Published | Resolved-but-wrong share per gate (derived unless stated) | Read |
|---|---|---|---|---|
| Wang 2025 [18] Tables 1, 4, 6 | DJI Phantom 4 Pro operated manually by inspectors 1-2 m above rebar at 5 construction sites; 1500×900 px; 146 test images, 3,700 rebars (25.3 per image); confidence threshold fixed on validation | Reports rebar-count accuracy as the per-image exact-count share. Test: YOLOv10-PVT + shearing 86.27 (best validation configuration of 60, 87.36); its no-augmentation baseline 80.28; other architectures 81.30-85.84 | 13.7% at N ≈ 25 (100 − 86.27); 14-20% across rows. Independence rule: 2.3 / 7.8 / 13.1% at N = 4 / 14 / 24 | R. **CONFLICT:** no reported accuracy is k/146; accuracy tracks 0.98 × AP50; a validation set the 80/20 split does not contain; "unseen sites" vs a random split |
| Ishikura 2026 [19] p. 10, p. 7, p. 3 | Fixed 4104×3006 camera about 1.5 m away (pp. 5-6); test gauge with ±4° rotation and ±6° tilt; positives only; two-stage ensemble | 3,070 screws: 3,064 TP, 6 FN, 0 FP. Authors' rule: batch rate = per-screw rate^N ("0.95^20 ≈ 36%") | 0.78 / 2.7 / 4.6% at N = 4 / 14 / 24: best case | R |
| Deol 2024 [20] Results section, first paragraph | YOLOv9 at 640×640, surgical tools on blue cloth at 90/70/30° views; 200 test images, 2,655 tools (13.3 per image, up to 34) | 2,693 predictions, 41 FP, 3 FN; video: correct count in all non-transition frames of 108,128 | 0.22 errors per image → 19.7% if Poisson | R |
| Liu 2026 [21] (abstract via Crossref) | Pills, phone images; YOLOv12 + Faster R-CNN + SAM | Count MAE 0.167 | ≤ 16.7% (an integer count adds at least 1 to the absolute error per wrong image) | S, UNVERIFIED (full text host not allowed) |
| Washers in piles [22] Tables 1-2 p. 6 | 1080×1080, mean 26 washers | Fine-tuned Mask R-CNN MAE 3.79 | MAE > 1 bounds nothing | S |

**What it means for the design.** Every published resolved-but-wrong share for a trained counter outside a fixed rig is 14-20% per image at N ≈ 13-25. Only the fixed-rig best case comes near the HiFi's pre-cycle 0.05 (4.6% at N = 24). So the HiFi's counting is less reliable than its pre-cycle value suggests, but the simulator cannot show it until `assistant/` adds a resolved-but-wrong branch that grows with N and draws the unresolved wrong count independently of the true count (open question 3). Until then, count.fp keeps its own meaning: 1.0 for an always-answer counter, or a measured abstention rate (FM-16). The records store these shares in percent, so none can back a 0-1 count.fp.

### F4. Connected-tool delivery rate (`ai.channels.tool.p`, HiFi): null result

**How the simulator uses it** (set-value block): for a covered value kind inside the tool's range, the true value arrives with probability p at 50-95% of the step. A miss has no OCR fallback and no late delivery.

**Null result.** No vendor or paper gives the share of instrument readings that reach a host within a step, in a workshop or lab or anywhere else. **No record was created** (a `v: null` record is not allowed). Queries (verbatim):
- Scout 4 (8):
  - `Bluetooth Low Energy packet delivery ratio measurement industrial environment factory connection notifications experimental`
  - `MT-SICS reference manual pdf "SIR" "ES" syntax error handshake XON/XOFF balance RS232`
  - `BLE connection packet loss measured hospital OR factory OR laboratory "packet delivery ratio" wearable sensor real deployment notifications percent data loss`
  - `Norbar NorTronic Bluetooth ASCII mode handbook readings stored memory transmitted "not transmitted" OR resend OR acknowledge`
  - `Norbar 34472 "ASCII Mode" NorTronic "Get Reading Number" "RE:0" stream live readings Bluetooth Low Energy`
  - `Sartorius SBI interface description pdf "ESC P" print command "after stability" "auto print" handshake balance data output`
  - `arxiv measurement campaign Bluetooth Low Energy connection reliability industrial hall OR machine shop OR workshop packet error rate link-layer retransmissions connection drops`
  - `wearable wireless patch Bluetooth hospital ward "data loss" percentage connectivity gaps continuous vital signs monitoring study PMC`
- Worker (3), with what each found:
  - `Bluetooth glucose meter readings automatically transmitted percentage compared with meter memory data completeness study`: only FAQs and patents. Accu-Chek meters keep at least 720 results; a patent describes re-requesting missing readings by sequence number.
  - `telemonitoring Bluetooth device "transmission" failure rate percentage of measurements lost field study blood pressure weight scale`: adherence-confounded figures only, such as 75% → 91% transmission before and after reminder calls.
  - `wireless torque-wrench readings received controller percentage missed data loss assembly line study Bluetooth Wi-Fi reliability`: qualitative only (below).

| Source | Measurement | Value | Read |
|---|---|---|---|
| Baumann et al. [27] p. 5 | Mercedes-Benz Ludwigsfelde engine line: 18 cordless tools to a PLC over Bluetooth across a 100 m × 500 m floor | "the reliability was not satisfactory"; worker and tool shadowing "resulted in severe message loss"; no rate | R |
| Atlas Copco case study [33] | Car line, 18 tools: the earlier wireless link "frequently" dropped controller connections, losing tightening data; 14 min of downtime per day | vendor claim, no loss rate | E (UNVERIFIED) |
| Tipparaju 2021 [23] Secs. 3.1-3.2 | BLE notifications, 120 B at 9.5 packets/s, Android, iOS, Pi and CSR hosts | Fig. 6: "most hosts reporting zero loss"; zero for all hosts in the power-mode test; none up to 6 m in an office-like room; "less than one percent" with a microwave oven on and devices in two locations; app-level re-request "eliminates any remaining packet loss" | R |
| `chan-tool-ble` (existing record) [32] | BLE connection mode in a shielded box with an interferer; advertising without acknowledgement | 0% connected; 16.24% advertising sent once | recorded |
| arXiv 2601.19241 [24] Fig. 8 p. 11 | BLE 2M PHY with attenuation | 0% loss above −85 dBm while connected | S |
| arXiv 2105.00141 [25] p. 3 | Raw PHY packet error, no retransmission | about 1e-2 indoor lab; about 0.5 in a reverberation chamber likened to a metal-rich factory | S |
| arXiv 2501.06744 [26] Fig. 5 p. 7 | AirPods IMU stream, 25 Hz, 100 ms supervision timeout | minimal within 5 m; above 30% at 15 m behind a wall | S |
| Sartorius Cubis MCA manual [28] pp. 65-66, 82 | Balance output | RS-232 handshake hardware by default; automatic output off by default (host sends ESC P); ring buffer of up to 150,000 records; no automatic resend documented | S |
| BlueZ GATT API [29] | Indication vs notification | an indication is confirmed to the server; a notification is not; disconnect raises HUP | S |
| MT-SICS via third-party library [30] | Balance protocol | half-duplex command/response; ET = transmission error; host must poll and retry | E (UNVERIFIED; mt.com does not resolve) |
| Norbar NorTronic ASCII handbook 34472 [31] | Wrench protocol | "stream live readings", "Get Reading Number"; no acknowledgement or resend described | E (UNVERIFIED; PDF 404) |

**Why no derived record.** tool.p = P(link up and paired) × P(delivered while connected) × P(reading arrives within the step and the user works in connected mode).
- Only the middle factor is published: at or above 0.99 under microwave interference, 1.0 otherwise.
- A record of "p = 0.99 from < 1% loss" would rest on one factor of three and would read a bound as a point value. Evidence on the other two factors is only qualitative, and it points down (severe message loss on a real line).
- It would lift the HiFi grade without evidence for the leaf, so it is not offered.
- HiFi's 0.99 stays ASSUMED (FM-12). Gating the step on the reading, polling the RS-232 balance with retry, and indications or reading-number reconciliation on the wrench are design mitigations. They are not evidence for a value.

### F5. What the values do in the simulator (private in-memory runs, no repo file changed)

The fixer ran `assistant.sim.run.simulate(tier, 300, seed, write=False, params=...)` on the working tree as it stood late on 2026-12-04 (`ARGLASSES_OUT` in scratch), editing only an in-memory copy of each design's params. The tree includes the concurrent cycle-2 changes to `assistant/` and `designs/`, so the HiFi tree already carries zone.recall 0.57 and count.fp 0.137. Each row gives seed 7 and the mean over seeds 7-11 (± the seed-to-seed standard deviation of the level). **This is a snapshot: the integrator reruns on the final tree.** The worker's earlier snapshot (seed 7 only) is superseded.

| Tier, params | R-AI-4 recall, seed 7 / mean of 5 | R-AI-5 before commit, seed 7 / mean of 5 | FA/h (mean) | asks/h (mean) | aseptic-type recall (mean) | count-type recall (mean) |
|---|---|---|---|---|---|---|
| LoFi as is (zone 0.5, step 0.1) | 0.797 / 0.794 ± 0.006 | 0.700 / 0.703 ± 0.007 | 0.90 | 3.39 | 0.596 | 1.000 |
| LoFi step.fp_per_min 0.1 → 1.96 | 0.790 / 0.786 ± 0.006 | 0.694 / 0.696 ± 0.007 | 0.90 | 3.28 | 0.596 | 1.000 |
| LoFi zone 0.477 (withdrawn) + step 1.96 | 0.789 / 0.785 ± 0.006 | 0.692 / 0.696 ± 0.008 | 0.91 | 3.27 | 0.593 | 1.000 |
| HiFi pre-cycle (zone 0.85, count 0.05, both ASSUMED) | 0.865 / 0.865 ± 0.002 | 0.797 / 0.793 ± 0.006 | 0.61 | 3.53 | 0.887 | 0.944 |
| HiFi zone.recall 0.85 → 0.57 (count 0.05) | 0.857 / 0.855 ± 0.002 | 0.791 / 0.784 ± 0.006 | 0.61 | 3.54 | 0.673 | 0.944 |
| HiFi current tree (zone 0.57, count 0.137 as the concurrent HiFi item set it) | 0.855 / 0.854 ± 0.005 | 0.789 / 0.783 ± 0.009 | 0.62 | 3.51 | 0.672 | 0.950 |
| HiFi zone 0.57, count.fp 0.78 (what-if: false-alarm-matched, F3) | 0.857 / 0.857 ± 0.003 | 0.793 / 0.786 ± 0.006 | 0.70 | 3.43 | 0.672 | 0.984 |
| HiFi zone 0.57, count.fp 1.0 (what-if: always-answer convention) | 0.864 / 0.859 ± 0.004 | 0.801 / 0.790 ± 0.009 | 0.73 | 3.37 | 0.670 | 1.000 |

- **LoFi, step.fp_per_min 0.1 → 1.96:** R-AI-4 −0.007 (0.794 → 0.786) and R-AI-5 −0.007 (0.703 → 0.696), means of 5; asks/h 3.39 → 3.28; FA/h unchanged. This is an honest regression. In this tree a higher step fp_per_min no longer raises recall, unlike cycle 1's run (`research/perception-channels.md` F1), which is consistent with the concurrent step-report timing change.
- **HiFi, zone.recall 0.85 → 0.57:** R-AI-4 −0.010 (0.865 → 0.855) and R-AI-5 −0.009 (mean of 5), with aseptic-type recall 0.887 → 0.673. This is an honest regression, larger than the seed spread (± 0.002).
- **HiFi, count.fp 0.05 → 0.137** (the withdrawn candidate, now in the concurrent HiFi params): R-AI-4 −0.002, inside the seed spread, while count-type recall *rises* (0.944 → 0.950 mean; 0.917 → 0.940 at seed 7) and FA/h rises by 0.01. Raising count.fp further raises count-type recall to 0.984 (0.78) and 1.000 (1.0), and overall R-AI-4 to 0.859, while FA/h rises to 0.73. This is the simulator artifact of F3: a higher wrong-count rate looks like better counting, so 0.137 is not an honest regression and the leaf would gain grade with no modelled loss. The always-answer convention (1.0) that the LoFi already uses is rewarded the most. Open question 3 is for `assistant/`.
- Changing count.fp changes the number of random draws after an unresolved gate, so it shifts every later draw of the run. That is why seed-7 aseptic-type recall moves (0.707 → 0.739) in the count.fp rows; the 5-seed means do not move (0.670-0.673).
- The evidence grade moves more than the values: each re-cited leaf goes from 0 to 0.5 (item estimate: +0.17 LoFi or +0.12 HiFi per leaf on the design-input half of R-AI-4..8). With two candidates instead of four, the expected gain is about +0.17 LoFi (step) and +0.12 HiFi (zone).

### F6. Leaf → record → grade → value vs current

| Leaf | Record (cite as) | Grade if cited at its value | Value vs pre-cycle design value |
|---|---|---|---|
| LoFi `ai.channels.zone.recall` | none: null result (F1) | stays 0 (ASSUMED) | 0.5 unsupported: the only off-the-shelf figure is a boundary F-measure whose constant-predictor floor is 0.394; 0.5 is probably optimistic for a 0.2-fps VLM with gloves |
| LoFi `ai.channels.step.fp_per_min` | `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` | 0.5 (derived, UNVERIFIED) | 1.96 vs 0.1: about 20× higher, and a lower bound (Opus 5 3.26; all-model median 3.88) |
| HiFi `ai.channels.zone.recall` | `data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall` | 0.5 (derived, UNVERIFIED) | 0.57 vs 0.85: 0.28 lower (0.74 at the loosest threshold). The concurrent HiFi item already carries 0.57 with a derived URL src (also 0.5) |
| HiFi `ai.channels.count.fp` | none: null result under current simulator semantics (F3) | stays 0 (ASSUMED) unless the design uses the always-answer convention (1.0, as `chan-count-vlm-crop.fp`) or measures abstention | no value means P(wrong \| unresolved). The resolved-but-wrong share (13.7%, CONFLICT) has no simulator slot until `assistant/` adds one. The concurrent HiFi item's 0.137 is not supported by this note |
| HiFi `ai.channels.tool.p` | none: null result (F4) | stays 0 (ASSUMED) | 0.99 unsupported; no published field rate |

## Implications

### LoFi (≤ $1k)

- zone.recall stays ASSUMED at 0.5. Nothing published supports it, and a 0.2-fps VLM with gloves is likely worse. M25 must measure it (open question 1).
- Re-cite step.fp_per_min at **1.96** (grade 0.5). That is about 20 false step events per 10 minutes, and more for Haiku 5.5 if it behaves like the smaller models. They stay silent only because `trust_sequence` is false, which must stay false: F2 of `research/perception-channels.md` already shows that alarms at this rate would break R-AI-6. Consider a k-of-n debounce on "step complete", and measure it (M25), since no debounced rate is published.

### HiFi (≤ $10k)

- zone.recall **0.57** replaces 0.85 (the concurrent HiFi item has made this change). FM-17 must measure gloved hand-in-zone recall with a trained detector on the J4012.
- count.fp: the concurrent HiFi item's 0.137 should go back to ASSUMED (or to the always-answer 1.0 if the counter has no abstention rule) until `assistant/` models resolved-but-wrong counts. The design should say whether its counter abstains when the gate region is not found, and plan per-frame voting, which removed still-image errors in [20]'s video test (FM-16).
- tool.p stays ASSUMED. A design that wants evidence should gate the step on the reading (as in `data/enterprise-ar-headsets.yaml#ge-aviation-skylight-torque-pilot`), poll the balance with retry, and log delivered against applied readings (FM-12).

## Open questions

1. **Zone recall and false triggers, head-worn and gloved** (replaces the HiFi candidate and the LoFi null result).
   - Stage 100 hand-in-zone breaches in a biosafety cabinet in white, blue and purple nitrile gloves.
   - Run (a) the LoFi VLM at 0.2 fps on crops and (b) a trained detector on the HiFi camera.
   - Report the share detected within 2 s and within the step, and false triggers per minute over 20 h of breach-free work.
2. **VLM step false detections at the LoFi cadence** (replaces 1.96).
   - Run Claude Haiku 5.5 on one crop every 5 s with the current step in the prompt, over the IndustReal test split and 20 WL-2 sessions.
   - Report false "step complete" answers per silent poll (including polls just after a boundary) and per minute, with and without a 2-of-3 debounce.
   - Also read ICMI 2026 [17]. Host needed: erichorvitz.com (does not resolve) or dl.acm.org without the browser challenge.
3. **For the simulator's owner (`assistant/`):**
   - Add a resolved-but-wrong count branch with N dependence. Wang's per-image share (CONFLICT) and Ishikura's power rule are the published anchors.
   - Draw the unresolved wrong count independently of the true count, so a larger `count.fp` cannot raise recall (F3, F5).
   - Say whether zone recall includes a temporal window.
4. **Count error by N on our gates.** Record 20 HiFi sessions each of am2 (24 fasteners, plus an empty bay for N=0) and am1 (14 tools) at 400-900 mm with gloves in view. Report the per-gate exact-count share for the tiled YOLO26s, with and without 3-frame voting, the nonzero-count share on empty bays, and what the counter emits when the gate region is not found.
5. **tool.p** (as `research/perception-channels.md` open question 12): at least 500 NorTronic tightenings over the #43513 adapter in a hangar bay with Wi-Fi, and at least 200 balance readings polled over RS-232. Count on-time, late and lost readings and disconnects per hour. Hosts that would help:
   - media.norbar.com or a working www.norbar.com URL for handbooks 34472 and 34399: acknowledgement, resend and "Get Reading Number";
   - mt.com for the MT-SICS reference manual;
   - link.springer.com for Rondón et al. 2017: is its 1e-5 industrial BLE loss measured or simulated?
6. **Gloves in the contact benchmarks:** whether FineBio and ENIGMA-51 participants wore gloves. GlovEgo-HOI lists ENIGMA-51 without PPE annotations (Table 1, p. 3), which does not say whether gloves were worn. Check the FineBio GitHub dataset card (github.com/aistairc/FineBio) and the ENIGMA-51 supplementary material. GlovEgo-HOI's gloves are inpainted, not real.
7. **Wang 2025 count metric:** how "rebar-count accuracy" was computed, given that no reported value is k/146 and every value is about 0.98 × AP50, and where the validation set came from. An author query or the code would settle it.
8. **Hosts for unread claims:**
   - amslaurea.unibo.it: a thesis said to report off-the-shelf hand-pose models finding fewer than 7% of gloved hands. This is a scout search extract and is not in the GlovEgo-HOI PDF.
   - ispe.org: RABS glove-port intrusion detection, Pharmaceutical Engineering 2023.
   - ceur-ws.org: Ital-IA 2025 glove-use detection on ENIGMA-51.
   - ai.jmir.org: whether [21]'s "accuracy 0.933" is a per-image exact count.

## Sources

1. Yagi, Hasan, Sato, "Hand-Object Contact Prediction via Motion-Based Pseudo-Labeling and Guided Progressive Label Correction", BMVC 2021. https://arxiv.org/pdf/2110.10174v1 (pp. 7, 8, 15, 16; seen 2026-12-04)
2. Ragusa et al., ENIGMA-51. https://arxiv.org/pdf/2309.14809v2 (pp. 5, 7, 8)
3. GlovEgo-HOI. https://arxiv.org/pdf/2601.09528v1 (p. 3 Table 1, p. 4 Table 2, p. 6 Table 3)
4. Microsoft, HoloLens 2 gloves. https://learn.microsoft.com/en-us/hololens/hololens-gloves (last updated 2024-06-24)
5. VISOR. https://arxiv.org/pdf/2209.13064 (PDF p. 9, Table 4)
6. Shan et al., 100DOH, CVPR 2020. https://openaccess.thecvf.com/content_CVPR_2020/papers/Shan_Understanding_Human_Hands_in_Contact_at_Internet_Scale_CVPR_2020_paper.pdf
7. FineBio. https://arxiv.org/pdf/2402.00293 (p. 9, Table 8)
8. HOI-DETR. https://arxiv.org/pdf/2606.17384v1 (p. 13, Tables 3 and 5)
9. Chen et al. 2016. https://pmc.ncbi.nlm.nih.gov/articles/PMC4757761/ (record `chan-zone-fixed-depth`)
10. Kundu, Shrivastava et al., Pro2 Bench. https://arxiv.org/pdf/2606.04970v2 (pp. 3, 6, 7, 13, 16, 17, 21, 22)
11. EgoProactive challenge report. https://arxiv.org/pdf/2609.07099v2 (pp. 1, 3)
12. Feldman, Shimshoni, Dror, "Online Mistake Detection in Instruction-Conditioned Procedural Video". https://arxiv.org/pdf/2611.25567v1 (Fig. 1, Sec. 3; p. 7, Table 4)
13. ZeProM. https://arxiv.org/pdf/2606.21579v1 (p. 7, Table 4a)
14. EgoInstruct. https://arxiv.org/pdf/2509.22019v1 (p. 7, Table 6)
15. ProAct. https://arxiv.org/pdf/2602.03430v2 (p. 7, Table 1)
16. OVO-Bench. https://arxiv.org/pdf/2501.05510v2 (p. 8, Table 1)
17. Andrist, Bohus, Stiber, Bao, Schoonbeek, Horvitz, "Great! The Next Step Is...", ICMI 2026. https://api.crossref.org/works/10.1145/3776574.3831228 (metadata only; full text not read)
18. Wang et al. 2025, Sci Rep 15:33702. https://pmc.ncbi.nlm.nih.gov/articles/PMC12480898/ (Tables 1-6, Evaluation metrics, Dataset construction; read via the PMC OAI API)
19. Ishikura et al. 2026. https://arxiv.org/pdf/2603.29363 (pp. 3, 5, 6, 7, 10)
20. Deol et al. 2024, Patient Safety in Surgery 18:24. https://pmc.ncbi.nlm.nih.gov/articles/PMC11265075/ (Methods; Results section, first paragraph; Table 1; Fig. 2; read via the PMC OAI API)
21. Liu et al. 2026, JMIR AI 5:e92528. https://api.crossref.org/works/10.2196/92528 (abstract)
22. Arockiaraj et al., washer counting. https://arxiv.org/pdf/2605.17952 (p. 6)
23. Tipparaju et al. 2021, Biosensors 11:350. https://pmc.ncbi.nlm.nih.gov/articles/PMC8533907/ (Secs. 3.1-3.3; read via the PMC OAI API)
24. BLE PHY study. https://arxiv.org/pdf/2601.19241 (p. 11, Fig. 8)
25. BLE PHY packet error with software radios. https://arxiv.org/pdf/2105.00141 (p. 3)
26. AirPods IMU over BLE. https://arxiv.org/pdf/2501.06744 (p. 7, Fig. 5)
27. Baumann, Mager et al., "Wireless Control for Smart Manufacturing: Recent Approaches and Open Challenges". https://arxiv.org/pdf/2010.09087 (p. 5)
28. Sartorius Cubis MCA manual. https://www.sartorius.com/download/920582/manual-cubis-mca-precision-balances-wmc6022-e-pdf-data.pdf (pp. 65-66, 82, 99)
29. BlueZ GattCharacteristic API. https://raw.githubusercontent.com/bluez/bluez/master/doc/org.bluez.GattCharacteristic.rst
30. PyLabRobot MT-SICS notes (third party). https://raw.githubusercontent.com/PyLabRobot/pylabrobot/HEAD/pylabrobot/mettler_toledo/scales/protocol.md
31. Norbar NorTronic ASCII Mode Function Handbook 34472. https://www.norbar.com/Portals/0/NorbarProducts/operators_handbook/34472EN.pdf (HTTP 404 on 2026-12-04; search extracts only)
32. BLE vs ESB, nRF54L15. https://arxiv.org/pdf/2604.07188v2 (record `chan-tool-ble`)
33. Atlas Copco, "Big savings from wireless tools". https://www.atlascopco.com/en-us/itba/expert-hub/innovate/bigsavingsfromwirelesstools (search extract only)
