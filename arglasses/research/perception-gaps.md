# Perception gaps: published numbers for the ASSUMED channel leaves (zone recall, VLM step false detections, trained count error, connected-tool delivery)

- **Topic:** citable values for the five `ai.channels` leaves that both designs still carry as ASSUMED: LoFi `zone.recall` (0.5) and `step.fp_per_min` (0.1); HiFi `zone.recall` (0.85), `count.fp` (0.05) and `tool.p` (0.99). Each value is mapped onto what `assistant/sim/perception.py` does with it.
- **Date researched:** 2026-12-04
- **Role:** researcher (item `perception-gap-records`, backlog B-33, B-52)
- **Cycle:** 2
- **Method note (read first):** four scouts searched and read primary sources. This worker re-read every decisive number on 2026-12-04 from the primary PDF (arxiv.org, with pdftotext) or the full text through the PMC OAI API, and used 5 web searches. Marks:
  - **R** = re-read by this worker today at the cited page or table.
  - **S** = read today by a scout from the primary source, not re-read by this worker.
  - **E** = search-engine extract only (host refused, unreachable or 404): `UNVERIFIED`.
  - `derived` = arithmetic in this note (formula given), tagged `UNVERIFIED` in the YAML.
- **Structured records:** `data/perception-gaps.yaml` (6 records, ids `gap-*`). As in `data/perception-channels.yaml`, a spec whose key is a simulator key (`recall`, `fp_per_min`, `fp`) holds the value meant for that key, with its mapping in the src; every other key is context.
- **Not edited (side-lane rule):** `research/perception-channels.md`, `data/perception-channels.yaml`, `designs/`, `assistant/sim/model.yaml`, `research/INDEX.md` (needs a rebuild for this note).

## Summary

Four of the five leaves now have a candidate record; each grades 0.5 if a design cites it at the record's value. Every candidate is worse than the current design value:

- **LoFi zone.recall:** 0.477, an off-the-shelf egocentric contact model; current 0.5.
- **HiFi zone.recall:** 0.57, a trained head-worn contact-event detector; current 0.85.
- **LoFi step.fp_per_min:** 1.20 false step events per minute, zero-shot frontier VLMs on smart-glasses clips; current 0.1.
- **HiFi count.fp:** 0.137, the published per-image wrong-count share of a trained detector at N about 25; current 0.05.
- **HiFi tool.p:** null result. Nobody publishes the share of tool readings reaching a host within a step; the one field report is qualitative ("severe message loss" on a Bluetooth tool line).

Nobody publishes per-event recall or false triggers per minute for a head-worn or gloved hand-in-zone detector. Every zone and count value is a mapping, not a measurement.

## Findings

Current design values (`designs/*/params.yaml`, 2026-12-04): LoFi zone.recall 0.5 (ASSUMED), step.fp_per_min 0.1 (ASSUMED), zone.fp_per_min 0.32 (sourced); HiFi zone.recall 0.85, count.fp 0.05, tool.p 0.99 (all ASSUMED), step.fp_per_min 0.064 (sourced).

### F1. Aseptic zone recall (`ai.channels.zone.recall`, LoFi and HiFi)

**How the simulator uses it** (`Perception.observe`, aseptic-zone block): each injected breach is detected once with probability `recall`, emitted at the breach time plus fast-path latency; false triggers are Poisson at `fp_per_min` during zone steps (WL-3 has 5). A breach error commits at the end of its own step (`assistant/procedures/wl3_passage.yaml`).

**Null result (direct quantity).** No study publishes per-event recall at a stated precision, or false triggers per minute, for detecting a hand entering a defined region (biosafety-cabinet sash, sterile field, open vessel) from a head-worn camera, bare-handed or gloved. Queries checked: scout 1 (11 searches) on egocentric hand hygiene, aseptic and sterile-field breach, biosafety cabinet, cleanroom and isolator vision, operating-room sterile field, lab-safety smart glasses and gloves; this worker, zero-shot VLM hand-object contact in egocentric video. The hits were either vendor claims with no numbers, timestamp localisation of a single known interaction per clip (EgoLoc, arXiv 2506.03662: no misses or false triggers can occur), or frame-exact trained contact spotting (arXiv 2611.13486). This matches `data/perception-channels.yaml#chan-zone-fixed-depth` (recall "not published").

**Nearest published per-event numbers: hand-object contact events in egocentric video.**

| Source | Setting | Metric | Value | Read |
|---|---|---|---|---|
| Yagi 2021 [1] Table 1 p. 8; metric p. 7 | EPIC-KITCHENS kitchens, 700 test tracks; hand mask and object box track given from ground truth; frames at 25 or 30 fps (p. 15) | Boundary Score: F-measure of contact/no-contact boundaries matched within 6 frames | Off the shelf: Shan-Full (100DOH 100k+ego) 0.477, Shan-Contact 0.516, ContactHands 0.440, IoU heuristic 0.505. Trained in-domain: Proposed 0.681, Supervised (train+val) 0.636 | R |
| Yagi 2021 [1] Table 1 p. 8 | Same | Balanced frame accuracy | Shan-Full 0.746; Proposed 0.836. The frame-based detectors produce "many false positive predictions" (Sec. 4.4) | R |
| ENIGMA-51 [2] Table 3 p. 8; task p. 7 | HoloLens 2 RGB 2272x1278 at 30 fps, industrial board repair, 22 h, 14,036 interactions (p. 5); ActionFormer baseline, offline | First contact vs de-contact point-level detection p-mAP (%) at 1 / 2 / 5 / 10 s offset; mean over 1-10 s | 56.97 / 59.93 / 66.09 / 74.02; mean 66.41 (take vs release mean 41.45) | R |
| ENIGMA-51 [2] Table 4 p. 8 | Same, per frame | AP Hand / AP Hand+State | 90.81 / 73.31 | R |
| GlovEgo-HOI [3] Table 3 p. 6 | GlovEgo-HOI-Real test; 16.56% of hands carry work gloves inpainted by a diffusion model, not real gloves | AP Hand+State | Real-only 42.85-49.42 (10-100% of the real data); synthetic + real 46.72-48.97 (10-50%) and 51.16 (100%); synthetic only, zero-shot 30.25 | R (values and the 16.56% share, Table 2); S (inpainting method) |
| Microsoft HoloLens 2 glove guidance [4] (last updated 2024-06-24) | HoloLens 2 hand tracking | Pass / fail, "for informational purposes only" | Nitrile disposable gloves: white, purple, blue pass; black fails. Dark rubbery materials absorb the IR depth illumination | R |
| VISOR [5] Table 4 p. 9 | EPIC-KITCHENS, PointRend + contact heads | Test mask AP Hand / Hand+Contact | 95.4 / 78.7 | S |
| FineBio [7] Table 8 p. 9 | Head-mounted GoPro, mock molecular-biology lab | Box AP50 hand / hand + manipulated object | 96.8 left, 94.5 right / 6.5 left, 22.2 right | S |
| HOI-DETR [8] Tables 3, 5 p. 13 | Zero-shot on FineBio val | AP50 hand / first (touched) object | 86.6 / 55.8 (Hands23 74.4 / 26.0) | S |
| Chen 2016 [9] | Fixed overhead Kinect, bed zone | Sensitivity / false triggers per minute | 0.997 / 0.32 (derived): the only measured zone false-trigger rate; `chan-zone-fixed-depth` | recorded, VB |

**Mapping (derived, UNVERIFIED):**
- zone.recall ≈ an event-detection F-measure or AP read at precision = recall, one breach = one contact onset. Neither paper publishes recall at an operating point.
- **LoFi → `gap-zone-contact-offtheshelf-epic.recall` = 0.477** (Shan-Full). The LoFi has no glove-trained detector and runs zero-shot models, so the off-the-shelf row is its class. Optimistic in two ways: the hand mask and object box are given, and the LoFi samples at about 0.2 fps, so a breach shorter than 5 s can fall between samples. Pessimistic in one: a 0.2-s boundary tolerance is far stricter than a zone channel needs, and releases are scored too.
- **HiFi → `gap-zone-interaction-headworn-enigma51.recall` = 0.570** (p-mAP at the 1-s threshold). Head-worn, industrial, trained in-domain: the HiFi class. The 1-s threshold is the tightest published one and the nearest to the simulator's emission at breach time; at 10 s it is 0.74. The baseline is offline, so an online detector would likely do worse. Gloves are not stated, and the gloved AP Hand+State is about 24-30 points lower on a different dataset [3], so gloves likely lower it further.
- **Robust conclusion:** every trained egocentric contact figure found is 0.57-0.74 (0.68 even with ground-truth masks). **HiFi's 0.85 is optimistic by 0.11-0.28.** LoFi's 0.5 is about right for an off-the-shelf model, and probably optimistic for a 0.2-fps VLM with gloves.
- zone.fp_per_min: no egocentric rate is published. At precision = recall = 0.57 a detector makes about 0.43 false events per true event (R(1 − P)/P, derived), but contact events (about 10.6 per minute in ENIGMA-51) are not zone approaches, so no per-minute rate follows. `chan-zone-fixed-depth.fp_per_min` (0.32) stays the only measured value.

### F2. VLM step false detections (`ai.channels.step.fp_per_min`, LoFi)

**How the simulator uses it** (spurious-step block): Poisson(`fp_per_min` × run minutes) spurious `step_seen` events, uniform in time over the whole run, each on a step within ±2 of the current one. LoFi has `trust_sequence` false, so they never alert; they mark steps seen and advance gates (`research/perception-channels.md` F1-F2).

**No paper publishes false step detections per minute for an online zero-shot VLM** (also `chan-step-vlm-zeroshot.fp_per_min`: not published). The likeliest direct source, ICMI 2026 "Great! The Next Step Is..." [17] on in-stream step-completion detection with foundation models, could not be read (erichorvitz.com does not resolve; dl.acm.org serves a browser challenge).

**Derivable source: Pro2 Bench [10].** At each decision point a model sees the 8-s clip ending at t (up to 16 frames at 2 fps, pp. 3, 6) and the reference dialogue history, and answers silent or interrupt. Interrupt points sit at step boundaries and out-of-plan onsets. Silent points sit between them with no interrupt within the clip or the next 2 s (p. 3). A false interrupt is the model declaring a step done, or a deviation, mid-step: a spurious `step_seen`.

The paper gives interrupt F1 (IF1) and silent F1 (SF1) per source (Tables 15-16) and the class counts (Table 5, p. 16). With FN = a and FP = b, IF1 = 2(I − a)/(2I − a + b) and SF1 = 2(S − b)/(2S − b + a) give the confusion matrix (derived). Check: the counts reproduce Table 6's constant baselines (HoloAssist always-interrupt .347, always-silent .319; EgoProactive .350 / .315).

| Source, config | Model | IF1 / SF1 (R) | False interrupts per silent decision (derived) | Interrupt precision / share found (derived) |
|---|---|---|---|---|
| EgoProactive (smart glasses; 5,338 interrupt / 4,561 silent points), zero-shot, no plan, Table 16 p. 22 | GPT-5.6 | .602 / .686 | **0.168** | 0.775 / 0.492 |
| | Gemini 3.6 Flash | .590 / .685 | 0.159 | 0.777 / 0.475 |
| | Claude Opus 5 | .695 / .680 | 0.280 | 0.734 / 0.660 |
| | Qwen3.8-VL-27B | .486 / .413 | 0.582 | 0.492 / 0.481 |
| EgoProactive, "Plan" control (best of fixed or row-local plan, p. 13) | GPT-5.6 / Gemini / Opus | .586/.665; .640/.685; .659/.621 | 0.202 / 0.207 / 0.362 | |
| HoloAssist (HoloLens 2; 1,695 / 1,493), no plan, Table 15 p. 21 | GPT-5.6 / Gemini / Opus | .417/.532; .352/.523; .600/.495 | 0.370 / 0.357 / 0.533 | |

The derivation assumes every output parsed as silent or interrupt. The paper scores invalid outputs as errors and does not publish their share for zero-shot models.

**Mapping to `fp_per_min`.** A deployed VLM step recogniser polls, so its false events scale with polls (time), not with steps. This is the opposite of PSR, which reports each completion once (`research/perception-channels.md` F1).
- **Stored value:** `gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` = 0.168 × (7.5 − 0.346) = **1.20 per minute**. That is one decision per 8-s clip (7.5 per minute), less the program's 0.346 boundary decisions per minute. 0.168 is the median of the three proprietary models on the smart-glasses source.
- At the LoFi's own cadence (one Claude Haiku 5.5 call every 5 s, `designs/lofi/design.md` section 11) it would be 0.168 × 12 = **2.02 per minute**.
- Claude Opus 5, the tested model nearest the LoFi's Haiku 5.5, gives 0.280 per decision: 2.0 per minute at the 8-s cadence.
- Per true step the benchmark shows 0.143 false interrupts, i.e. 0.05 per minute at 0.346 steps/min. That ratio is set by how densely annotators placed silent points (0.85 per interrupt point), not by any deployed polling rate, so it is context only and must not back `fp_per_min`.
- **Not covered:** correlation between consecutive polls, a k-of-n debounce, and errors compounding through the model's own history. No paper publishes a debounced rate.
- **Result:** LoFi's 0.1 is about **12× optimistic** for a zero-shot frontier VLM. Haiku 5.5 itself is untested, and one crop per call carries less evidence than a 16-frame clip.

**Context (other step-detection results):**

| Source | Zero-shot? | Number | Derived false steps | Read |
|---|---|---|---|---|
| Feldman et al. [12] Table 4 p. 7: online VLM on EgoPER, Qwen3.8-27B with LoRA, 5-s windows at 1 fps, B200 | No (fine-tuned) | Step F1@0.5 93.6 (joint), 724 predicted vs 694 annotated segments; untuned backbone mistake F1@0.5 only 8.9 (p. 7) | 0.087 per true step if pooled: 0.03/min at 0.346 steps/min | R |
| ZeProM [13] Table 4a p. 7, EgoPER, offline whole video | Yes | TAS F1@0.5 59.5 | 0.405 per step at P = R | S |
| EgoInstruct [14] Table 6 p. 7, Aria, offline, Gemini-2.5-pro video only | Yes | F1@10/25/50 81.8 / 73.5 / 55.2 | 0.18-0.45 per step | S (VB in `research/perception-channels.md`) |
| EgoProactive challenge [11] Table 1 p. 3: one decision per 8-s segment | Untuned Qwen3.5 base | Interrupt P/R 0.00/0.00 (always silent); fine-tuned generative model precision 1.00 at 0.14 of interrupts found | n/a | S |
| ProAct [15] Table 1 p. 7 | Yes | Step accuracy 3.06-11.99% (GPT-4o 8.70, Gemini-2.5-Pro 11.99) | n/a | S |
| OVO-Bench SSR [16] Table 1 p. 8 (COIN) | Yes | Accuracy: Gemini 1.5 Pro 74.24, GPT-4o 73.21; humans 89.67; false and missed responses not split | n/a | S |

### F3. Trained count error (`ai.channels.count.fp`, HiFi)

**How the simulator uses it** (counts block): p_res = IN_VIEW (0.85) × sigmoid((feature px − min_px)/3). A resolved count is emitted **correct at any N**. Otherwise, with probability `fp`, expected ± 1 is emitted, and `assistant/engine.py` alerts on any n ≠ expected. HiFi gates: am1 tool board N=14, am2 fasteners N=24, am2 loose items N=0, am4 turnbuckles N=4. At HiFi's min_px 14 every gate resolves, so p_res ≈ 0.85.

**Null result (direct quantity):** no paper publishes the wrong-count probability of a trained small-part counter as a function of N from a close-range or head-worn camera (also `chan-count-detector-tiled.fp`: not published).

| Source | Setting | Published | Per-gate wrong-count share (derived unless stated) | Read |
|---|---|---|---|---|
| Wang 2025 [18] Tables 1, 4, 6 | DJI Phantom 4 Pro flown by hand 1-2 m above rebar at 5 construction sites; 1500×900 px; 146 test images, 3,700 rebars (25.3 per image); confidence threshold fixed on validation | "Rebar-count accuracy, defined as the proportion of images for which the predicted rebar count equals the ground-truth count". Test: YOLOv10-PVT + shearing 86.27 (best validation configuration of 60, 87.36); its no-augmentation baseline 80.28; other architectures 81.30-85.84 | **0.137 per image at N ≈ 25 (published directly as 1 − accuracy)**; 0.14-0.20 across rows. Independence rule: 0.023 / 0.078 / 0.131 at N = 4 / 14 / 24 | R. CONFLICT inside the paper: the test images are "from previously unseen construction sites", yet the 728 images were "randomly distributed" 80/20 |
| Ishikura 2026 [19] p. 10, p. 7, p. 3 | Fixed 4104×3006 camera about 1.5 m away (pp. 5-6); test gauge with ±4° rotation and ±6° tilt; positives only; two-stage ensemble | 3,070 screws: 3,064 TP, 6 FN, 0 FP. Authors' rule: batch rate = per-screw rate^N ("0.95^20 ≈ 36%") | 0.0078 / 0.027 / 0.046 at N = 4 / 14 / 24: best case | R |
| Deol 2024 [20] Results | YOLOv9 at 640×640, surgical tools on blue cloth at 90/70/30° views; 200 test images, 2,655 tools (13.3 per image, up to 34) | 2,693 predictions, 41 FP, 3 FN; video: correct count in all non-transition frames of 108,128 | 0.22 errors per image → 0.197 if Poisson | R |
| Liu 2026 [21] (abstract via Crossref) | Pills, phone images; YOLOv12 + Faster R-CNN + SAM | Count MAE 0.167 | ≤ 0.167 (an integer count adds at least 1 to the absolute error per wrong image) | S, UNVERIFIED (full text host not allowed) |
| Washers in piles [22] Tables 1-2 p. 6 | 1080×1080, mean 26 washers | Fine-tuned Mask R-CNN MAE 3.79 | MAE > 1 bounds nothing | S |

**Mapping (derived, UNVERIFIED).** The stored value is `gap-count-rebar-uav-trained.fp` = **0.137**: count.fp read as the per-gate wrong-count probability of a trained detector at N ≈ 24-25. Why Wang:
- it is the only source that publishes the per-image exact-count share itself;
- its N matches the am2 gate;
- its camera is hand-flown at real sites, so it is moving and uncontrolled.

Ishikura (fixed rig, test jig) is the best-case bound and matches 0.05 only at N = 24. Deol shows a less controlled detector at about 0.20 for N ≈ 13. Those two records carry no `fp` key.

**What the simulator does with it (read before citing).** The published 0.137 is a wrong count on images where the parts are visible and resolved: the resolved-but-wrong error that the simulator sets to zero.
- With fp = 0.137 the simulated per-gate wrong-count rate at a well-resolved gate is (1 − 0.85) × 0.137 = **0.021**.
- A detector that answers whenever the gate is in view is wrong on at least 0.85 × 0.137 = **0.116** of gates.
- Matching false alarms would need fp = 0.116 / 0.15 = 0.78 if out-of-view gates abstain, up to 1.0 if they answer. That is the same always-answer argument that sets `chan-count-vlm-*.fp` to 1.0.
- In the simulator a larger count.fp also **raises** count-error detection, because the unresolved branch emits expected ± 1, which alerts whether or not a part is missing. A private run (F5) shows it: fp 0.78 raises HiFi R-AI-4 0.858 → 0.862 and R-AI-5 0.794 → 0.805 while FA/h goes 0.62 → 0.71.
- So no value of count.fp is honest in both directions until `assistant/` adds a resolved-but-wrong branch that grows with N and draws the unresolved wrong count independently of the true count (open question 3).
- **Result:** HiFi's 0.05 is optimistic. Only the fixed-rig best case reaches it; trained detectors in less controlled scenes run 0.14-0.20 per image.

### F4. Connected-tool delivery rate (`ai.channels.tool.p`, HiFi): null result

**How the simulator uses it** (set-value block): for a covered value kind inside the tool's range, the true value arrives with probability p at 50-95% of the step. A miss has no OCR fallback and no late delivery.

**Null result.** No vendor or paper gives the share of instrument readings that reach a host within a step, in a workshop or lab or anywhere else. **No record was created** (a `v: null` record is not allowed). Queries and sources checked:
- Scout 4: BLE notification and indication delivery in labs and workshops; Mettler Toledo MT-SICS; Norbar NorTronic data output; Sartorius SBI; buffering and resend.
- This worker:
  - Bluetooth glucose meters, readings transmitted vs meter memory: only FAQs and patents. Accu-Chek meters keep at least 720 results; a patent describes re-requesting missing readings by sequence number.
  - Telemonitoring transmission failure rates: adherence-confounded figures only, such as 75% → 91% transmission before and after reminder calls.
  - Wireless torque-wrench data loss: qualitative only (below).

| Source | Measurement | Value | Read |
|---|---|---|---|
| Baumann et al. [27] p. 5 | Mercedes-Benz Ludwigsfelde engine line: 18 cordless tools to a PLC over Bluetooth across a 100 m × 500 m floor | "the reliability was not satisfactory"; worker and tool shadowing "resulted in severe message loss"; no rate | R |
| Atlas Copco case study [33] | Car line, 18 tools: the earlier wireless link "frequently" dropped controller connections, losing tightening data; 14 min of downtime per day | vendor claim, no loss rate | E (UNVERIFIED) |
| Tipparaju 2021 [23] Secs. 3.1-3.2 | BLE notifications, 120 B at 9.5 packets/s, Android, iOS, Pi and CSR hosts | 0% loss for all hosts and power modes; none up to 6 m in an office-like room; "less than one percent" with a microwave oven on and devices in two locations; app-level re-request "eliminates any remaining packet loss" | R |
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

### F5. What the candidates do in the simulator (private run, no repo file changed)

The whole `arglasses/` tree, including the concurrent cycle-2 changes to `assistant/` as they stood on the evening of 2026-12-04, was copied to a scratch directory, and only the scratch copy's params were edited. Runs used `--runs 300 --seed 7` with `ARGLASSES_OUT` in scratch. The integrator should rerun on the final tree.

| Tier, change | R-AI-4 recall | R-AI-5 before commit | protected | FA/h | asks/h |
|---|---|---|---|---|---|
| LoFi as is | 0.800 | 0.711 | 0.736 | 0.91 | 3.52 |
| zone.recall 0.5 → 0.477 | 0.799 | 0.708 | 0.733 | 0.94 | 3.53 |
| step.fp_per_min 0.1 → 1.20 | 0.795 | 0.705 | 0.730 | 0.91 | 3.41 |
| step.fp_per_min 0.1 → 2.02 | 0.794 | 0.704 | 0.730 | 0.91 | 3.40 |
| both (0.477, 1.20) | 0.793 | 0.702 | 0.728 | 0.94 | 3.41 |
| HiFi as is | 0.858 | 0.794 | 0.816 | 0.62 | 3.42 |
| zone.recall 0.85 → 0.57 | 0.854 | 0.790 | 0.812 | 0.61 | 3.42 |
| count.fp 0.05 → 0.137 | 0.858 | 0.793 | 0.815 | 0.61 | 3.42 |
| count.fp 0.05 → 0.78 (false-alarm-matched, F3) | 0.862 | 0.805 | 0.825 | 0.71 | 3.26 |
| both (0.57, 0.137) | 0.852 | 0.786 | 0.808 | 0.60 | 3.45 |

- Adopting the four candidates lowers simulated recall and before-commit slightly on both tiers: honest regressions.
- In this tree a higher step fp_per_min no longer raises recall, unlike cycle 1's run (`research/perception-channels.md` F1). That is consistent with the concurrent step-report timing change.
- A higher count.fp still raises recall and before-commit (F3).
- The evidence grade moves more than the values: each re-cited leaf goes from 0 to 0.5 (item estimate: +0.17 LoFi or +0.12 HiFi per leaf on the design-input half of R-AI-4..8).

### F6. Leaf → record → grade → value vs current

| Leaf | Record (cite as) | Grade if cited at its value | Value vs current |
|---|---|---|---|
| LoFi `ai.channels.zone.recall` | `data/perception-gaps.yaml#gap-zone-contact-offtheshelf-epic.recall` | 0.5 (derived, UNVERIFIED); the design must carry 0.477, since 0.5 fails the 2% check | 0.477 vs 0.5: about equal (−0.023) |
| LoFi `ai.channels.step.fp_per_min` | `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` | 0.5 | 1.20 vs 0.1: 12× higher (2.02 at the LoFi's 5-s cadence) |
| HiFi `ai.channels.zone.recall` | `data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall` | 0.5 | 0.57 vs 0.85: 0.28 lower (0.74 at the loosest threshold) |
| HiFi `ai.channels.count.fp` | `data/perception-gaps.yaml#gap-count-rebar-uav-trained.fp` | 0.5 | 0.137 vs 0.05: 2.7× higher (simulator semantics, F3) |
| HiFi `ai.channels.tool.p` | none: null result (F4) | stays 0 (ASSUMED) | 0.99 unsupported; no published field rate |

## Implications

### LoFi (≤ $1k)

- Re-cite zone.recall at **0.477**. It is barely lower and moves the leaf from grade 0 to 0.5. The design note should say it is an off-the-shelf bare-hand contact model with ground-truth masks; a 0.2-fps VLM with gloves is likely worse (M25).
- Re-cite step.fp_per_min at **1.20**, or at **2.02** if the 5-s polling stays and is the step recogniser's cadence. That is 12-20 false step events per 10 minutes. They stay silent only because `trust_sequence` is false, which must stay false: F2 of `research/perception-channels.md` already shows that alarms at this rate would break R-AI-6. Consider a k-of-n debounce on "step complete", and measure it (M25), since no debounced rate is published.

### HiFi (≤ $10k)

- zone.recall **0.57** replaces 0.85; FM-17 must measure gloved hand-in-zone recall with a trained detector on the J4012.
- count.fp **0.137** replaces 0.05. The design should also say whether its counter abstains when the gate region is not found (otherwise the always-answer reading applies, F3), and plan per-frame voting, which removed still-image errors in [20]'s video test (FM-16).
- tool.p stays ASSUMED. A design that wants evidence should gate the step on the reading (as in `data/enterprise-ar-headsets.yaml#ge-aviation-skylight-torque-pilot`), poll the ME203E with retry, and log delivered against applied readings (FM-12).

## Open questions

1. **Zone recall and false triggers, head-worn and gloved** (replaces both zone candidates).
   - Stage 100 hand-in-zone breaches in a biosafety cabinet in white, blue and purple nitrile gloves.
   - Run (a) the LoFi VLM at 0.2 fps on crops and (b) a trained detector on the HiFi camera.
   - Report the share detected within 2 s and within the step, and false triggers per minute over 20 h of breach-free work.
2. **VLM step false detections at the LoFi cadence** (replaces 1.20).
   - Run Claude Haiku 5.5 on one crop every 5 s with the current step in the prompt, over the IndustReal test split and 20 WL-2 sessions.
   - Report false "step complete" answers per silent poll and per minute, with and without a 2-of-3 debounce.
   - Also read ICMI 2026 [17]. Host needed: erichorvitz.com (does not resolve) or dl.acm.org without the browser challenge.
3. **For the simulator's owner (`assistant/`):**
   - Add a resolved-but-wrong count branch with N dependence. Wang's per-image share and Ishikura's power rule are the published anchors.
   - Draw the unresolved wrong count independently of the true count, so a larger `count.fp` cannot raise recall (F3, F5).
   - Say whether zone recall includes a temporal window.
4. **Count error by N on our gates.** Record 20 HiFi sessions each of am2 (24 fasteners, plus an empty bay for N=0) and am1 (14 tools) at 400-900 mm with gloves in view. Report the per-gate exact-count share for the tiled YOLO26s, with and without 3-frame voting, and the nonzero-count share on empty bays.
5. **tool.p** (as `research/perception-channels.md` open question 12): at least 500 NorTronic tightenings over the #43513 adapter in a hangar bay with Wi-Fi, and at least 200 ME203E readings polled over RS-232. Count on-time, late and lost readings and disconnects per hour. Hosts that would help:
   - media.norbar.com or a working www.norbar.com URL for handbooks 34472 and 34399: acknowledgement, resend and "Get Reading Number";
   - mt.com for the MT-SICS reference manual;
   - link.springer.com for Rondón et al. 2017: is its 1e-5 industrial BLE loss measured or simulated?
6. **Gloves in the contact benchmarks:** whether FineBio and ENIGMA-51 participants wore gloves. Check the FineBio GitHub dataset card (github.com/aistairc/FineBio) and the ENIGMA-51 supplementary material. GlovEgo-HOI's gloves are inpainted, not real.
7. **Hosts for unread claims:**
   - amslaurea.unibo.it: a thesis said to report off-the-shelf hand-pose models finding fewer than 7% of gloved hands. This is a scout search extract and is not in the GlovEgo-HOI PDF.
   - ispe.org: RABS glove-port intrusion detection, Pharmaceutical Engineering 2023.
   - ceur-ws.org: Ital-IA 2025 glove-use detection on ENIGMA-51.
   - ai.jmir.org: whether [21]'s "accuracy 0.933" is a per-image exact count.

## Sources

1. Yagi, Hasan, Sato, "Hand-Object Contact Prediction via Motion-Based Pseudo-Labeling and Guided Progressive Label Correction", BMVC 2021. https://arxiv.org/pdf/2110.10174v1 (pp. 7, 8, 15; seen 2026-12-04)
2. Ragusa et al., ENIGMA-51. https://arxiv.org/pdf/2309.14809v2 (pp. 5, 7, 8)
3. GlovEgo-HOI. https://arxiv.org/pdf/2601.09528v1 (p. 6, Table 3)
4. Microsoft, HoloLens 2 gloves. https://learn.microsoft.com/en-us/hololens/hololens-gloves (last updated 2024-06-24)
5. VISOR. https://arxiv.org/pdf/2209.13064 (p. 9, Table 4)
6. Shan et al., 100DOH, CVPR 2020. https://openaccess.thecvf.com/content_CVPR_2020/papers/Shan_Understanding_Human_Hands_in_Contact_at_Internet_Scale_CVPR_2020_paper.pdf
7. FineBio. https://arxiv.org/pdf/2402.00293 (p. 9, Table 8)
8. HOI-DETR. https://arxiv.org/pdf/2606.17384v1 (p. 13, Tables 3 and 5)
9. Chen et al. 2016. https://pmc.ncbi.nlm.nih.gov/articles/PMC4757761/ (record `chan-zone-fixed-depth`)
10. Kundu, Shrivastava et al., Pro2 Bench. https://arxiv.org/pdf/2606.04970v2 (pp. 3, 6, 7, 13, 16, 17, 21, 22)
11. EgoProactive challenge report. https://arxiv.org/pdf/2609.07099v2 (pp. 1, 3)
12. Feldman, Shimshoni, Dror, "Online Mistake Detection in Instruction-Conditioned Procedural Video". https://arxiv.org/pdf/2611.25567v1 (p. 7, Table 4)
13. ZeProM. https://arxiv.org/pdf/2606.21579v1 (p. 7, Table 4a)
14. EgoInstruct. https://arxiv.org/pdf/2509.22019v1 (p. 7, Table 6)
15. ProAct. https://arxiv.org/pdf/2602.03430v2 (p. 7, Table 1)
16. OVO-Bench. https://arxiv.org/pdf/2501.05510v2 (p. 8, Table 1)
17. Andrist, Bohus, Stiber, Bao, Schoonbeek, Horvitz, "Great! The Next Step Is...", ICMI 2026. https://api.crossref.org/works/10.1145/3776574.3831228 (metadata only; full text not read)
18. Wang et al. 2025, Sci Rep 15:33702. https://pmc.ncbi.nlm.nih.gov/articles/PMC12480898/ (Tables 1-4, 6; read via the PMC OAI API)
19. Ishikura et al. 2026. https://arxiv.org/pdf/2603.29363 (pp. 3, 5, 6, 7, 10)
20. Deol et al. 2024, Patient Safety in Surgery 18:24. https://pmc.ncbi.nlm.nih.gov/articles/PMC11265075/ (Methods, Results; read via the PMC OAI API)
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
