# Procedural error detection AI: egocentric mistake detection, proactive timing, SOP-to-task-graph, layered architecture

- **Topic:** state of the art in AI that follows a procedure from a head-mounted view and catches mistakes in real time: datasets and benchmarks, methods and their edge latency, when a proactive assistant should speak, turning an SOP or task card into a checkable task graph, and a recommended layered architecture with expected performance per error class.
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note (read first):** The shared WebSearch budget was used up before this note started (0 searches ran). arxiv.org, openaccess.thecvf.com, huggingface.co and vendor doc sites did not resolve from this session (they are outside the session's allowed network). Every value tagged **R** was read on 2026-12-04 from a primary page reachable here: the official GitHub repos (README, docs, project-page sources, read via raw.githubusercontent.com) and PyPI package metadata. Values tagged **M** are recalled from the cited paper and were not re-read this session. Treat them as `UNVERIFIED`. *Verification pass (2026-12-04, later session with arxiv.org, openaccess.thecvf.com and api.crossref.org reachable):* the benchmark M values in F1, F2 and F7 were re-read from the papers; rows now marked R cite the table and page, corrections keep a "was ... (recalled)" note, and the confirmed numbers are now specs in the data records. Values still marked M are kept out of the YAML specs and are listed as open questions. **derived** = computed here from R values. **ASSUMED** = engineering estimate with the reasoning given. Structured records: `data/procedural-error-detection-ai.yaml`. Related records already in `data/enterprise-ar-headsets.yaml`: `labos-ai-xr-copilot`, `wurzburg-ar-pipetting-study`, `ge-aviation-skylight-torque-pilot`.

## Summary

Published egocentric mistake detectors cannot yet decide alone when to interrupt. Benchmarks use cooking, toy or furniture tasks. No public dataset found has error-labelled wet-lab or aircraft-maintenance video. Published results are modest (re-read 2026-12-04): frame-level AUC 0.62 for EgoPED and 0.685 for AMNAR on EgoPER, 0.47–0.57 on HoloAssist; online mistake-class F1 from video 0.28–0.44 on Assembly101-O (F2). At a 2% per-step error rate, an alert needs ≥ 99.5% specificity to be right 3 times in 4 (derived). Only deterministic channels reach that: DataMatrix, OCR checked against the expected string, connected torque wrenches and pipettes, timers, voice sign-off. Vision models should drive glanceable soft cues and the record. On our Orin NX, YOLO26 runs in 4–12 ms; small VLMs decode at about 10–21 tok/s (Orin Nano proxy), about 1.5–3 s per check (derived). Cloud live models are for questions, not fast mistakes: Gemini 4 Live takes JPEG at ≤ 1 fps. An LLM can draft the task graph, but a human must sign it off: LLM agents complete about 55–64% of SOP-Bench tasks on average (README; the v2 paper gives 61–66%, with single SOPs as low as 28%).

## Findings

`[n]` = numbered source below. All R rows seen 2026-12-04.

### F1. Datasets and benchmarks for procedural mistake detection

| Benchmark | Domain / tasks | Size | Error labels and benchmark tasks | Sensors | License / access | Src | Verif |
|---|---|---|---|---|---|---|---|
| EgoPER (CVPR 2024, pp. 18655–18666) | 5 kitchen tasks: coffee, pinwheels, tea, quesadilla, oatmeal (paper Table 1, p. 18657; quesadilla was M, now R) | 386 videos, 28 h; 11 participants (paper Sec. 3.1–3.2, p. 18657) | Step + error segments; frame-level active-object boxes. 2025-09-16 update adds a task graph per task, LLM (GPT-4o-mini) error descriptions and omission-error detection (EgoPED). Metrics: EDA (error detection accuracy) and micro AUC | RGB, depth, audio, gaze, hand tracking | Request by e-mail; 2-week link | [1][2] | R |
| HoloAssist (ICCV 2023) | 2-person: performer wears a headset, instructor coaches live; 20 tasks; objects include GoPro, DSLR, Nespresso and big coffee machines, IKEA furniture, Nintendo Switch, printers (paper p. 20272) | 169 h on the project page vs 166 h in the paper (CONFLICT); 2,221 sessions; 222 participants; 350 instructor–performer pairs; 7 synced streams; video 184.20 GB, hand pose 219.24 GB, AHAT depth 560.46 GB | Mistake detection, intervention-type prediction, hand forecasting. Per-action labels: correct / wrong, corrected by instructor verbally / wrong, corrected by performer / wrong, not corrected | HoloLens 2: RGB, depth, gaze, hands, head, IMU, audio | CDLA-Permissive-2.0 (commercial use OK). Mistake detection is a CVPR'26 EgoVis challenge track | [3][4][5] | R |
| Assembly101 mistake detection ("Every Mistake Counts") | Toy-vehicle assembly and disassembly | 328 annotated sequences | Per coarse action: correct / mistake / correction. Mistake types: wrong order, previous one is mistake, shouldn't have happened, wrong position | Multi-view incl. egocentric | CC BY-NC 4.0 (non-commercial) | [6][7] | R |
| Assembly101-O, EPIC-Tent-O (online) | Online variants built by PREGO for streaming detection (toy assembly; tent pitching) | Derived from the parent datasets | Online one-class mistake detection: flag a step that does not fit the predicted next step | TSN features released | Research | [8][9] | R |
| CaptainCook4D (NeurIPS 2024 D&B) | Recipes in real kitchens; 24 WikiHow recipes, one task graph each (paper p. 2–3; was derived from the project page's 0–23 selector) | 384 recordings, 94.5 h; 5.3K step and 10K fine-grained action annotations (arXiv abstract) | Normal vs error-induced recordings. Seven error types (paper p. 4): preparation, measurement, technique, timing, temperature, missing steps, ordering (missing-step, timing, temperature were M, now R). Tasks: supervised + zero-shot error recognition, early error recognition, multi-step localization, procedure learning | HoloLens 2 (RGB, depth, head/hand pose, IMU, audio) + GoPro 4K | Box download; DARPA PTG funded | [10][11][12][13] | R |
| IndustReal (WACV 2024) | Assembly and maintenance of a 3D-printed construction toy ("industrial-like") | 84 videos, 27 participants | Procedure step recognition (PSR) with execution errors; each component labelled -1 incorrectly completed / 0 not done / 1 correct. Also action recognition, assembly-state detection | HoloLens 2: RGB 1080×720 at 10 fps; stereo 640×480 at 10 fps; depth 320×288 at 5 fps; gaze, 26-joint hands and head pose at 10 fps | 4TU data; code public | [14][15] | R |
| Ego-Exo4D (keystep, proficiency) | 8 domains, 43 tasks, 689 keysteps. Procedural: cooking, bike repair, health (COVID test, CPR). Physical: soccer, basketball, dance, bouldering, music | 1,286 h ego+exo video; 5,035 takes; 740 camera wearers; 123 scenes in 13 cities (arXiv v4) | Keystep recognition, demonstrator proficiency estimation. Proficiency from ego video only: best single-take accuracy 50.4% (test; 51.0% with multi-take inference per demonstrator) vs 42.4% majority-class and 26.4% random baselines (Table 10, p. 39) | Aria glasses + static GoPro exo cams | Gated licence system | [16] (Sec. 3.2, Fig. 6, p. 9–11; licence p. 14) | R |
| EgoOops (arXiv 2410.05343) | 5 tasks with procedural texts: electrical circuits, colour-mixture and ionic-reaction chemistry experiments, toy building blocks, cardboard crafts | 50 videos, 6.8 h; 4 participants | Video–text step alignment, mistake labels and mistake descriptions. Six execution-mistake types (wrong object, mispick, self-correction, accident, wrong way, other); order mistakes also annotated | Head-mounted camera (Panasonic HX-A500), 4K at 30 fps | not retrieved | https://arxiv.org/pdf/2410.05343v3#page=2 (p. 2: size, tasks; p. 3: mistake types, camera; p. 4: Table 2; p. 12: order mistakes) | R |
| FineBio (IJCV 2025; arXiv 2402.00293) | Mock molecular-biology experiments: 7 protocols, pipettes, tubes, 33 standardised items | 226 trials, 14.5 h; 32 participants | Hierarchical labels: protocol, step, atomic operation, object boxes, manipulated/affected objects. **No error-detection labels or benchmark**: trials with an unrecoverable mistake or wrong step order were retaken (p. 4). The appendix lists 11 mistakes found after recording (Table 13, p. 18): 3 major (6 steps missing, 3 or 6 steps redundant; kept in the release, excluded from evaluation) and 8 minor single-step errors (e.g. no pipetting at suction, no vortex, no spindown, mis-ordered steps, forgotten dispense). Too few to train or score a detector | 1 head-mounted + 5 fixed third-person GoPro HERO9 | Signed licence agreement + form; code MIT | https://arxiv.org/pdf/2402.00293v1#page=3 (p. 3: protocols, cameras; p. 4: participants, retaken trials; p. 16–18: mistake annotation, Table 13) ; https://github.com/aistairc/FineBio | R (audit 2026-12-04: "no error labels" corrected) |
| ProAssist (Meta + U. Michigan, 2025) | Synthetic proactive assistant–user dialogues generated from Ego4D, HoloAssist, EPIC-KITCHENS, EgoExoLearn, WTaG, Assembly101 | Preprocessed data 152 GB | When-to-speak + what-to-say from streaming video; automatic metrics validated with human study | Video features | Dataset and models on HF | [17][18] | R |
| SOP-Bench (Amazon, KDD 2026 D&B submission) | Text-only: 2,000+ tasks, 12 industrial domains (healthcare, logistics, dangerous goods, aircraft inspection, ...) | 2,000+ tasks (README); 2,411 in arXiv 2506.08119v2 (p. 5) | LLM agent executes an SOP with mock tools; TSR = ECR × C-TSR | n/a | CC BY-NC 4.0; source install only | [19] | R |
| PAGED (ACL 2024) | Text-only: procedural graph extraction from documents | not retrieved | Element + logical-structure extraction | n/a | Code + data public | [20] | R |

**Gap:** no public dataset found, as of 2026-12-04, with error-labelled egocentric video of wet-lab work (pipetting into plates, biosafety cabinet) or aircraft maintenance (torque, safety wire, FOD). IndustReal and EgoOops are the closest. FineBio is wet-lab video but lists only 11 incidental mistakes (Table 13 of its appendix), not an error benchmark. The program will have to record and label its own (open question Q1).

### F2. Best published numbers and what they mean in practice

| Method | Benchmark | Metric | Value | What it means for our assistant | Src | Verif |
|---|---|---|---|---|---|---|
| EgoPED (EgoPER baseline) | EgoPER, 5 tasks | EDA (segment-wise); micro AUC (frame-wise) | AUC 0.550–0.660 per task, 0.620 overall; EDA 51.4–62.7%, 57.0% overall (random: AUC 0.50, EDA 14.5%). On HoloAssist: AUC 0.473 (verb) / 0.508 (noun) | Barely above chance (0.5). At an operating point useful for alerts, recall would be very low. Was "AUC about 0.55–0.65 per task" (recalled) | [2] Table 3, p. 18660; Table 4, p. 18661 | R (corrected precision) |
| AMNAR (CVPR 2025) | EgoPER, HoloAssist, CaptainCook4D | EDA, AUC (%) | EgoPER 64.4 / 68.5 (EgoPED 57.0 / 62.0); HoloAssist 69.9 / 56.5 (EgoPED 66.2 / 55.2); CaptainCook4D precision 66.8, EDA 72.3, AUC 60.2 (EgoPED 56.5 / 69.8 / 54.9) | Still action-segmentation-based (I3D + ActionFormer); AUC 0.56–0.69, same order of magnitude | [21] Tables 1–3, p. 6 of https://arxiv.org/pdf/2503.22405v2 | R |
| PREGO / TI-PREGO (CVPR 2024; follow-up adds LLM chain-of-thought + in-context learning) | Assembly101-O, EPIC-Tent-O | Precision / recall / F1 of the mistake class, online | PREGO with recognised steps (MiniRoad + LLaMA): Assembly101-O P 27.8 / R 84.1 / F1 41.8; EPIC-Tent-O P 8.6 / R 20.0 / F1 12.0 (oracle steps: F1 46.3 / 19.1). TI-PREGO reports a class-balanced F1 instead: 67.4 / 34.6 with MiniRoad, 74.7 / 57.8 oracle (not comparable with PREGO's F1) | Symbolic next-step prediction with an LLM is a usable pattern: "expected vs recognised step". Mistake-class precision 8.6–27.8% (MiniRoad + LLaMA): most flags would be false alarms | [8][9] Table 2, p. 18489; TI-PREGO https://arxiv.org/pdf/2411.02570v3#page=18 (Table 2) | R |
| Differentiable Task Graph Learning (NeurIPS 2024 spotlight) | Assembly101-O, EPIC-Tent-O; task-graph generation on CaptainCook4D | Average F1 (correct + mistake classes, online mistake detection) | +19.8 and +7.5 average-F1 points over the previous best with ground-truth step sequences (DO 75.9 / 58.3); with steps recognised from video only +7.3 / +1.3 (DO 53.5 / 46.5; mistake-class F1 28.1 on Assembly101-O). Task graphs on CaptainCook4D: DO F1 87.8 vs LLM baseline 55.0 | Learned task graphs plus a precondition check beat LLM next-step guessing, but most of the gain disappears on noisy recognised steps. Their own failure example: a spurious learned precondition flags a correct step | [22][23] Table 1, p. 7; Table 3, p. 9 | R (gains confirmed; caveat added) |
| IndustReal PSR baseline B3 | IndustReal | POS, F1, delay | All recordings: POS 0.797, F1 0.883, delay 22.4 s; recordings with errors: 0.731, 0.816, 20.4 s. Best assembly-state detector: 65% false-positive rate and AP 0.23 on states that contain an error. Qualitative failures (README): misses an error in the front chassis and "fails to recognize anything after a missing wheel"; marks the final state correct "whilst a wrong pin is used" | State-based step recognition fails exactly on wrong-part / missing-part errors, so wrong-part checks need identity channels (code, OCR). High PSR F1 hides this because errors are rare | [14][15] Table 4, p. 8 | R |
| HoloAssist baseline | HoloAssist | Mistake detection F-score (correct vs mistake, fine-grained actions, about 6% mistakes) | F-score 27.71 random, 35.11 RGB, 40.19 hands-only (best), 32.08 RGB + hands + gaze; mistake-class precision 9.7–15.0%, recall 11.5–50.0% (evaluated on 10% of the data) | Low, as recalled. Instructors themselves leave some mistakes "not corrected" (label exists), so ground truth is noisy | [4] Table 7, p. 20277; [5] | R |
| CaptainCook4D baselines | CaptainCook4D | Error recognition (supervised, zero-shot), early error recognition | Supervised, per step: step split AUC 52.2–75.7, F1 15.7–55.4; recordings split AUC 54.1–65.3, F1 30.9–56.0. Zero-shot (Video-LLaVA, TimeChat): accuracy 43.5–65.0%, F1 2.3–46.1 | Repo thresholds: 0.6 (step split), 0.4 (recordings split). Was "zero-shot video-LLMs near chance" (recalled); the paper gives no chance line, but recall of the error class is 1–4% for the V1 prompts | [11] Tables 2–3, p. 7; [12] | R |
| VideoLLM-online (CVPR 2024) | Ego4D narration streams | Streaming throughput | 5–10 FPS on RTX 3090; 10–15 FPS on A100; frames at 2 fps for training and 2–10 fps at inference (was "2 fps", recalled as the input cap), 384 px, SigLIP-L CLS + 3×3 pooled tokens; Llama-3-8B | Proves streaming "speak when something changes", but 8B on a desktop GPU. The author (2025-09-03) recommends fine-tuning Qwen2.5-VL with the streaming EOS loss instead of Llama 3 | [24] | R |
| PP-OCRv6 vs VLMs (vendor in-house benchmark) | 15-category text recognition | Weighted accuracy | PP-OCRv6_medium 83.2%; Qwen3-VL-235B 74.9%; Gemini-3.1-Pro 71.4%; GPT-5.5 64.2% | For exact strings (lot number, P/N, volume) use a dedicated OCR. The vendor shows VLMs "introduce hallucinated corrections based on linguistic priors" | [25] | R (vendor's own benchmark) |

**Metric glossary and mapping to the simulator's channels** (`assistant/sim/perception.py`):

| Metric | Defined on | Maps to channel parameter | Caveat |
|---|---|---|---|
| EDA (EgoPER) | Error segments vs normal segments | `step` recall at a fixed threshold | Offline, uses whole-video segmentation |
| Micro AUC | Threshold-free ranking of error frames | Needs an operating point; AUC 0.6 means no operating point gives both high recall and < 0.1 FP/min | |
| Mistake-class F1, online (Assembly101-O) | Per recognised coarse step | `step` recall and precision → `fp_per_min` = (1 − precision) × detections per min | Steps last tens of seconds; fine errors (wrong position) count as one step |
| PSR POS / F1 / delay (IndustReal) | Completed-step events | `step` recall; delay → path latency | Toy parts, controlled lighting |
| Early error recognition (CaptainCook4D) | Error predicted from the first part of a step | Pre-commit alert recall | |
| OCR weighted accuracy (PP-OCRv6) | Per text line, single image | `misread_base`, `text` per-frame success | k-of-n multi-frame voting raises it; vendor benchmark |

### F3. Streaming, proactive and live models (cloud and open)

| Model | Access | Video input | Proactive mechanism | Throughput / latency | Memory | Src | Verif |
|---|---|---|---|---|---|---|---|
| Gemini 4 Live (`gemini-4-live`) | Google API, stateful WSS | JPEG at ≤ 1 FPS; audio 16-bit PCM 16 kHz in, 24 kHz out | Proactive audio always on; optional Proactive Video (`proactiveVideo: true`) lets it speak on camera frames; thinking levels MINIMAL / LOW / MEDIUM / HIGH | Latency not published in the source read | Cloud | [26] | R |
| Gemini 3.8 Live (`gemini-3.8-live`, `-extended-thinking`; `gemini-3.1-flash-live-preview`) | Google API (cookbook) | Text, audio, video frames | Session resumption: state kept up to 24 h | not published | Cloud | [27] | R |
| OpenAI `gpt-realtime-2` | OpenAI Realtime API (WebSocket); SDK `openai` 3.63.0 of 2026-12-03 | SDK README describes text + audio in/out; image/video input not stated there | Function calling; no proactive-video option stated | not published in source read | Cloud | [28] | R |
| MiniCPM-o 4.5 (9B, open) | Weights + llama.cpp / vLLM / SGLang / Ollama; API since 2026-05-17 | Up to 10 fps video, images up to 1.8 MP | Full-duplex; "decides at a frequency of 1 Hz to speak or not"; can start reminders on its own | int4: 212.3 tok/s decode, 0.6 s TTFT (bf16: 154.3 tok/s, 0.6 s). Vendor GPU not named in the table | int4 11.0 GB; bf16 19.0 GB | [29][30] | R |
| Qwen3-Omni-30B-A3B (open) | Weights; vLLM | Audio + video | Streaming speech out | int4 147.8 tok/s, TTFT 1.0 s (MiniCPM table) | BF16 minimum 78.85 GB (15 s video) to 144.81 GB (120 s video). Too big for Orin NX; the talker alone uses about 10 GB | [31][30] | R |
| VideoLLM-online-8B | Weights | 2 fps training, 2–10 fps inference (README) | Streaming EOS: the model emits a turn only when it decides to | see F2 | 8B + SigLIP | [24] | R |
| ProAssist model (I=1, 1 token per frame) | Weights on HF | Streaming | Trained to decide when to speak on synthetic dialogues | not retrieved | not retrieved | [17][18] | R |
| LabOS AI-XR (existing record) | Research system, local GPU servers | 4 fps to server | n/a | 5–10 s feedback loop | 7B–235B VLM | `labos-ai-xr-copilot` | UNVERIFIED (existing) |

### F4. Fast-path perception: measured accuracy and latency

| Component | Model / config | Accuracy | Latency / speed | Hardware | Src | Verif |
|---|---|---|---|---|---|---|
| Closed-set detector | YOLO26n / s / m / l / x, TensorRT FP16, 640 px | COCO mAP50-95 0.479 / 0.565 / 0.623 / 0.623 / 0.663 | 4.13 / 6.41 / 11.66 / 14.77 / 26.76 ms per image (inference only) | **Jetson Orin NX 16 GB (Seeed reComputer J4012, the unit we own)** | [32] | R |
| Same, INT8 | YOLO26n / s / m | 0.449 / 0.547 / 0.582 | 3.49 / 4.78 / 8.22 ms | Orin NX 16 GB | [32] | R |
| Open-vocabulary detector | YOLOE-v8-S / M / L (text prompt) | LVIS minival AP 27.9 / 32.6 / 35.9 | 305.8 / 156.7 / 102.5 FPS on T4 TensorRT; 64.3 / 41.7 / 27.2 FPS on iPhone 12 CoreML | T4, iPhone 12 | [33] | R |
| Open-vocabulary detector | YOLOE-26 n / s / m / l / x (text / visual prompt) | LVIS minival AP 24.7/21.9, 30.8/28.6, 35.4/33.9, 37.8/36.3, 40.6/38.5 | Jetson not published. Prompt-set cost on CPU (YOLOE-26s, vs 80 classes): +19% at 1,203 classes, +89% at 4,585 | needs `ultralytics` ≥ 8.4.0 | [34] | R |
| YOLOE limits (vendor doc) | n/a | Zero-shot "well below a model trained on your classes". Rare classes weakest. A prompt "describes appearance, not relationships": states like "damaged" or "the one being carried" have no reliable handle | At conf 0.25, visual prompts miss 44–55% of instances found at 0.05 | n/a | [34] | R |
| Grounding DINO 1.6 Pro | Cloud API only (token, paid quota) | Zero-shot AP: 55.4 COCO; 57.7 LVIS-minival; 51.1 LVIS-val | n/a | Cloud | [35] | R |
| Grounding DINO 1.5 Edge | API / demo; weights not in the public repo | LVIS-minival AP 33.5 at 640×640; 36.2 at 800×1333 | 640×640: 111.6 FPS A100 TensorRT FP32, 10.7 FPS Orin NX. 800×1333: 75.2 FPS A100 TensorRT, 5.5 FPS Orin NX. (Was, recalled: 36.2 AP together with > 10 FPS on Orin NX; those are two different input sizes) | A100 / Orin NX | https://arxiv.org/pdf/2405.10300v2#page=6 (Table 5) | R (corrected) |
| Scene-text OCR | PP-OCRv6 medium / small / tiny (34.5M / 7.7M / 1.5M params; 50 languages) | Recognition 83.2 / 81.3 / 73.5%. "Screen" 82.5 / 79.7 / 71.2%. "Industrial" 77.4 / 76.4 / 62.1%. Detection Hmean 86.2 / 84.1 / 80.6% | End-to-end, full image incl. I/O: 0.29 / 0.25 / 0.13 s (A100); tiny 0.20 s (Xeon, OpenVINO); 0.35 s (Apple M4, ONNX). Jetson not published | Vendor in-house benchmark | [25] | R |
| Scene-text OCR (previous) | PP-OCRv5 server / mobile | Recognition 78.1 / 73.7%; "Screen" 68.1 / 57.6% | 0.32 / 0.25 s (A100) | same | [25] | R |
| OCR toolkit status | PaddleOCR 3.8.0 (PyPI 2026-12-03), Apache-2.0; PP-OCRv6 shipped 2026-06-11 (3.7.0); PaddleOCR-VL-1.8 (0.9B doc VLM) on 2026-12-03 | n/a | n/a | n/a | [36][37] | R |
| 2D codes | zxing-cpp 3.2.1 (PyPI 2026-12-03): DataMatrix ECC200, QR, 1D; C++ with Python, Android, iOS, WASM wrappers | Read rate not published | Not published | CPU | [38][39] | R |
| Licence catch | `ultralytics` 8.4.226 (2026-12-02) is AGPL-3.0; a closed product needs an Enterprise licence. YOLOE repo is built on it | n/a | n/a | n/a | [40][33] | R |

### F5. Small VLMs on Jetson: decode throughput (tokens/s, batch 1)

Our Orin NX 16 GB has 102.4 GB/s of LPDDR5, the same as the Orin Nano Super (102 GB/s) and half the AGX Orin 64 GB (204.8 GB/s) [32]. Batch-1 decode is limited by memory bandwidth, so the Orin Nano figures below are the best published proxy for our unit (derived). Its 16 GB also fits models that the 8 GB Nano cannot. Prefill and vision-encoder time are **not** included in these numbers.

| Model (released) | Inputs | Orin Nano, llama.cpp (proxy for our NX) | Same + MTP spec. decode | AGX Orin, vLLM | Thor, vLLM | Note | Src |
|---|---|---|---|---|---|---|---|
| Gemma 4 E2B (2026-04-02) | text, image, video, audio | 21.3 | 43.4 | 51.0 (MTP 134) | 69.4 | Lists orin_nx_16 as supported; 8 GB RAM; 128K context; W4A16 QAT checkpoint | [41][42] |
| Gemma 4 E4B (2026-04-02) | same | 9.5 | 25.7 | 28.6 (MTP 81.3) | 42.7 | | [41] |
| Qwen3.5-4B (2026-02-27) | text, image, video | 10.2 | 21.6 | 27.9 (MTP 47.5) | 56.1 | 4 GB RAM (W4A16); 256K context | [41][43] |
| Qwen3.5-0.8B (2026-02-28) | n/a | n/a | n/a | 83.5 | 110 | Candidate always-on "is the step done?" classifier | [41] |
| Qwen3.5-9B (2026-02-27) | n/a | 3.5 | n/a | 16.8 | 34.7 | Too slow on NX for in-step checks | [41] |
| Cosmos3-Edge reasoner 2.4B (2026-07-18) | text, image, video | n/a | n/a | 38.9 | 57.6 | Listed minimum AGX Orin. Validated down to Orin Nano 8 GB with Transformers BF16 | [41][44] |
| Nemotron 3 Nano 4B (2026-03-16, text) | text | 12.7 | n/a | 19.9 | 43.2 | For task-graph reasoning, not vision | [41] |
| Qwen3-VL 2B / 4B / 8B (2025-10-21 / 10-15 / 10-15) | image, video | not in table | | | | Paper 2025-11-27; FP8 checkpoints | [45] |
| MiniCPM-V 4.7 35B-A3B (2026-10-12) | image, video | n/a | n/a | n/a | n/a | 13+ tok/s with 3 GB on iPhone 17 Pro Max (vendor) | [29] |
| Moondream 3.1 9B-A2B; Moondream 2 / 0.5B | image | not published | | | | Local engine "Photon" (`moondream` 2.6.1, 2026-09-30) | [46][47] |

Derived per-check latency on our Orin NX for a "did the step happen / is X visible?" query: about 1,000 image + prompt tokens of prefill (ASSUMED 0.4–1.0 s for 2–4B at W4A16) plus 20 output tokens at 10–21 tok/s (1.0–2.0 s) gives **about 1.5–3 s**. MTP speculative decoding brings that to about 1–2 s. One check per step is affordable. One check per frame is not.

### F6. Proactive assistance: when to speak, false alarms, and AR guidance effect sizes

| Finding | Number | Setting | Src | Verif |
|---|---|---|---|---|
| Imperfect diagnostic automation: below about 70% reliability, an aid is worse than no aid | crossover about 0.70 | Meta-analysis of 20 studies | [48] | Citation R (Crossref); value M (UNVERIFIED: publisher host refused) |
| Alert fatigue: clinicians override drug-safety alerts | 49–96% of alerts overridden | Review of 17 CPOE papers | [49] | R (abstract) |
| Interrupting at coarse task boundaries lowers annoyance, frustration and resumption lag vs mid-subtask | qualitative, significant | Lab study | [50] | DOI corrected (Crossref); finding M (UNVERIFIED) |
| Interruptions raise post-completion and other procedural errors (e.g. forgetting the last step) | qualitative, significant | Lab study | [51] | DOI corrected (Crossref); finding M (UNVERIFIED) |
| In-situ AR instructions vs paper manual: fewer assembly errors | 82% fewer errors | Duplo-style assembly, HMD AR | [52] | Citation R (Crossref); value M (UNVERIFIED: dl.acm.org not reachable) |
| In-situ projected instructions help novices but slow trained workers | qualitative | Long-term factory study | [53] | DOI found (Crossref); finding M (UNVERIFIED) |
| AR overlay (HoloLens 2) and tablet both cut pipetting errors vs paper; the tablet was fastest | 30 transfers into a 96-well plate | Thesis study | `wurzburg-ar-pipetting-study` | existing record |
| Connected torque wrench blocks step close-out until the applied value is right; 85% of mechanics expected fewer errors (no measured error rate) | +8–12% efficiency (CONFLICT) | GE Aviation pilot | `ge-aviation-skylight-torque-pilot` | existing record |
| Open omni model's speak/no-speak decision rate | 1 Hz | MiniCPM-o 4.5 design | [30] | R |
| Gemini Live offers proactive video as an opt-in flag | boolean | API design | [26] | R |
| Human instructors let some mistakes pass, and performers self-correct | label classes exist (rates not retrieved) | HoloAssist annotation | [5] | R |

**False-alarm arithmetic** (derived; per-step error priors from `assistant/procedures/wl2_dilution.yaml`, 1–5%; detector sensitivity 0.8):

| Per-step error prior | Specificity 0.95 | 0.99 | 0.995 | 0.999 |
|---|---|---|---|---|
| 1% | PPV 0.14 | 0.45 | 0.62 | 0.89 |
| 2% | 0.25 | 0.62 | 0.77 | 0.94 |
| 5% | 0.46 | 0.81 | 0.89 | 0.98 |
| False alarms per hour at 60 steps/h | 3.0 | 0.6 | 0.3 | 0.06 |

The current design assumptions give 6 (LoFi, `fp_per_min` 0.1) and 1.8 (HiFi, 0.03) spurious step events per hour. If a detector's alerts are right less than about 70% of the time, users learn to ignore it [48]. So spoken interrupts need per-step specificity of about 99.5%. Vision-only checks with AUC about 0.6 cannot reach that. Use them for silent, glanceable cues.

**Timing policy distilled** (combines R and M findings; ASSUMED where noted):
1. Speak before the commit point. Each error in the procedure YAML has a `commit` step (e.g. `mix1` after a wrong-volume transfer `t1`). An alert after commit is a record, not a save.
2. If the error is still reversible and the person has time to notice it, wait for self-correction (HoloAssist "corrected by performer" class). Escalate only as the commit approaches. Show a glanceable marker first (ASSUMED).
3. Put pre-cues (expected item, value or check) at step boundaries [50]. Mid-step speech only for severity ≥ threshold and a deterministic channel (code, OCR mismatch, tool value).
4. Experts get fewer cues (adaptive verbosity) [53]. Log everything for the record whatever the cue level.

### F7. Turning a written SOP or task card into a machine-checkable task graph

| Evidence | Number / finding | Src | Verif |
|---|---|---|---|
| SOP-Bench: LLM agents executing human-written industrial SOPs | README: function-calling agents about 64% average task success; ReAct about 55%; by domain 26.7–94.3%. Execution completes in 95%+ of runs, so the failures are in reasoning. CONFLICT with the paper (arXiv 2506.08119v2, 2026-02-23): across SOPs FC 65.9% vs ReAct 61.1% (p. 7); per-model averages 48.4–72.4% (ReAct) and 62.3–68.2% (FC) (Table 6, p. 8); per-SOP averages 27.8% (Video Annotation) to 94.3% (Referral Abuse Easy), Aircraft Inspection 33.4% (p. 8); 2,411 tasks (p. 5). v1 (2025-06: 1,800 tasks, 10 domains) gave 27% FC and 48% ReAct | [19]; https://arxiv.org/pdf/2506.08119v2#page=7 | R (README) / CONFLICT (paper) |
| PAGED: procedural-graph extraction from documents | LLMs do well at identifying textual elements but have "gaps in building logical structures" among non-sequential elements (branches, parallel steps). Paper Table 2 (p. 7), best LLM (Llama2 fine-tuned): action BLEU 0.744 but gateway F1 0.554 exclusive, 0.090 inclusive, 0.398 parallel; sequence-flow soft F1 0.478; ChatGPT few-shot parallel gateway 0.388 | [20]; https://arxiv.org/pdf/2408.03630v2 (Table 2, p. 7); `data#paged-benchmark` notes | R |
| Task graphs from video vs from an LLM | LLM precondition-prompting baseline is in the DTGL repo. Its results cannot be reproduced exactly (no fixed seed). On CaptainCook4D task-graph generation DO scores F1 87.8 and TGT-text 80.8 vs the LLM baseline 55.0 (MSG2 71.1, count-based 60.6) | [22]; [23] Table 1, p. 7 | R (setup and ranking) |
| Ground truth to test an LLM extractor | CaptainCook4D ships ground-truth task graphs for its 24 recipes; EgoPER ships task_graph.txt per task (2025) | [10][22][1] | R |
| Target schema for lab protocols | LabOP: RDF ontology + Python library + `labop-check` consistency checker for exchanging protocols | [54] | R |
| Target schema for aircraft tasks | S1000D procedural data modules (steps, preliminary requirements, close-out) are the industry XML for technical publications | not fetched | M |

**Recommended authoring pipeline** (matches backlog B-10). (1) An LLM with schema-constrained structured output drafts steps, objects, expected values with tolerances, preconditions (graph edges), commit points and verify gates. (2) A deterministic validator checks the draft: every value has a unit and tolerance, the graph is acyclic and every step is reachable, and every critical step has a verify channel. (3) Two-pass self-consistency: draft twice and diff the results; disagreements go to the reviewer. (4) A human signs off; the procedure is marked LLM-drafted and human-reviewed. (5) Measure: precision and recall of the graph edges against CaptainCook4D/EgoPER ground truth before trusting the extractor on task cards (Q6). Never let the LLM invent torque values or volumes. Values come only from the source document, with a page or line citation.

### F8. Recommended layered architecture

| Layer | Runs on | Inputs | Jobs | Latency to cue (budget) | Evidence |
|---|---|---|---|---|---|
| L0 Deterministic | Glasses MCU / phone-free belt unit; Orin NX | Connected tools (BLE torque wrench, connected pipette, balance), timers, voice "next/done", DataMatrix/QR | Value-in-tolerance, item identity, elapsed time, sign-off | < 300 ms after event (ASSUMED) | GE torque pilot; zxing-cpp [39] |
| L1 Fast vision | Orin NX GPU, TensorRT | 720p–1080p camera at 15–30 fps; hand keypoints | Detect hands, tools and containers (YOLO26s: 6.4 ms); open-vocab fallback (YOLOE-26s); OCR crops on stable frames (PP-OCRv6 small/tiny); hand-over-object/well proximity; k-of-n voting | 100–500 ms (derived: detector ≤ 12 ms + OCR crop + voting over 3–6 frames) | [32][34][25] |
| L2 Local VLM | Orin NX (LoFi/HiFi) or mini-PC with dGPU / Thor (HiFi) | Keyframes at step boundaries; L1 detections as text | "Is step N complete? Is the cap on? Count the fasteners", answering with yes / no / unsure; next-step prediction against the task graph | 1.5–3 s per check on NX (derived F5); about 0.5–1 s on AGX Orin-class | [41] |
| L3 Cloud / on-prem reasoning | Gemini 4 Live / gpt-realtime-2 (cloud); MiniCPM-o 4.5 or Qwen3.5-27B on-prem (HiFi) | Voice + ≤ 1 fps JPEG (Gemini) | Open questions ("what does this warning mean?"), replanning after a deviation, record summarising | 1–10 s (Gemini latency not published; LabOS loop 5–10 s) | [26][30] `labos-ai-xr-copilot` |
| Policy | Orin NX (CPU) | All the above + task-graph state + severity | Gate by severity × channel reliability × time to commit; pick silent / glance / tone / speech; log for the record | ≤ 50 ms (ASSUMED) | F6 |

### F9. Expected detection performance per error class (cycle-0 estimate; calibrate on our own recordings)

Grades: **A** = deterministic channel, read-rate-limited. **B** = trained vision with strong priors from the procedure. **C** = open-world vision / VLM. **D** = not reliably detectable with head-mounted vision today. Numbers are ASSUMED unless a source is given.

| Error class | Lab example | Maintenance example | Primary channel | Expected recall / false alarms | Interrupt? | Grade |
|---|---|---|---|---|---|---|
| Wrong item (look-alike) | Stock 10 vs 1 mg/mL tube | Wrong P/N bolt or seal | DataMatrix / OCR vs expected string; VLM never used for the string | Recall about 0.95+ when the label is in view (in-view rate is the limit: `in_view` 0.85 ASSUMED); FP < 0.5/h with 2-of-n voting | Yes (pre-commit) | A |
| Wrong value set | Pipette dial 10 vs 100 µL | Torque 25 vs 35 N·m | Connected tool (best); OCR of display (PP-OCRv6 "Screen" 82.5% per frame [25] → 0.92 with 2-of-3 and 0.96 with 3-of-5 agreeing frames, derived assuming independent frames) | Tool: 0.99 (HiFi design assumption `tool.p`, not measured); OCR: 0.92–0.96 × the chance the display faces the camera (`in_view_display` 0.6 ASSUMED) | Yes if a tool; glance if OCR | A / B |
| Skipped step | Forgot to mix; forgot DNase | Cotter pin not installed | Task-graph state + voice sign-off + L2 check at the gate | Vision-only online mistake-class F1 from video (predicted step sequences): 0.28–0.44 on Assembly101-O and 0.10–0.24 on EPIC-Tent-O across the 7 methods of DTGL Table 3 (https://arxiv.org/pdf/2406.01486v3#page=9; was "about 0.5", recalled); e.g. PREGO precision 0.28 at recall 0.84 on Assembly101-O. With voice sign-off, recall equals sign-off compliance (0.85–0.9 in the designs) | At the verify gate only | B |
| Wrong order | Added enzyme before buffer | Torqued before safety-wiring check | Task graph precondition check (DTGL-style) on recognised steps | Inherits step-recognition errors. Spurious preconditions cause false alarms [22] | Glance; speak if severity high | B |
| Wrong location / well | Wrong well in the plate | Wrong fastener in a pattern | Tip-over-well / tool-over-fastener localisation | Needs σ ≤ 1–1.5 mm at 40 cm for 9 mm well pitch (HiFi `sigma_mm` 1.0 ASSUMED); no published egocentric number found | Glance (plate map highlight) | B / C |
| Technique | Tip touching rim; aseptic breach; bubble | Safety-wire direction (pull in tightening direction); lockwire twist count | VLM on keyframes; zone detector | Low; no benchmark. CaptainCook4D zero-shot VLM error-category recognition for technique errors: F1 0.7% (Video-LLaVA) and 0.6% (TimeChat) (Table 8, https://arxiv.org/pdf/2312.14556v4#page=27; was "near chance", recalled). FP high | No: log + coach after the step | C / D |
| Count | Tubes in rack | Fasteners installed; tools returned | Detector count at a gate (`count` channel) | Good for ≥ 15 px objects in a fixed view; poor for small, occluded items | Yes at close-out (tool control) | B |
| Fine visual detail | Cap not fully closed | Gasket missing; cotter pin bent; FOD in a bay | Detail check at a gate, higher-resolution still | Depends on feature pixels (`detail.min_px`); unknown for FOD in clutter | Glance + photo for record | C |
| Timing | Incubation 10 min | Cure time; engine run wait | Timer from step events | About 1.0 when the step start is captured | Yes | A |

### F10. Honest limits

1. No benchmark matches our tasks. Every public number comes from cooking, toy assembly or furniture. Transfer to pipetting or safety wire is unmeasured.
2. Published online detectors judge whole steps. They do not see sub-second slips (wrong well, a touch contamination), and cloud live video is capped at ≤ 1 fps [26].
3. VLMs hallucinate text corrections [25] and cannot ground state words ("damaged", "loose") reliably [34]. Never let a VLM verify a number or a part number.
4. Torque applied, volume actually aspirated, and wire tension are not visible. Only connected tools or human verification can confirm them.
5. With error priors of 1–5% per step, even good detectors produce mostly false alarms unless they are deterministic (F6 table).
6. Camera coverage: displays and labels often face away from the head (`in_view_display`), and gloves hide hand keypoints. Expect coverage to limit recall more than model accuracy does (ASSUMED; Q3).
7. Licences: Assembly101 and SOP-Bench are non-commercial. Ultralytics is AGPL-3.0. Grounding DINO 1.5/1.6 Pro is API-only. HoloAssist is permissive.

## Implications

### LoFi (≤ $1k)

- Run L0 + L1 + L2 on the owned Orin NX 16 GB (no purchase): YOLO26s FP16 (6.4 ms) and PP-OCRv6 small/tiny on stable crops. Use Gemma 4 E2B (21 tok/s Orin Nano proxy; 43 with MTP) or Qwen3.5-4B (10 / 22 tok/s) as the gate-check VLM: one check per step, about 1.5–3 s.
- Make identity and value checks deterministic: print or apply DataMatrix labels on tubes, reagents and kitted parts, and read them with zxing-cpp (free). Prefer a connected pipette or torque wrench over OCR for any severity-3 value.
- Head-locked display: use only glance cues (expected item/value before the step; ✓/✗ after). Speak only for an L0 mismatch before commit. Keep `fp_per_min` for spoken alerts ≤ 0.005 (0.3/h), not the current 0.1.
- Cloud (Gemini 4 Live, gpt-realtime-2) is optional for Q&A. It is not on the error path: video is ≤ 1 fps and the ramp may have no network.
- Use the LLM to draft procedures (B-10) with mandatory human sign-off. Never let it invent values.

### HiFi (≤ $10k)

- Fully on-prem: add a bigger local box for L2/L3. The Jetson AI Lab table shows AGX Orin at 2–3× the NX decode rate, and Thor at 3–6×: Qwen3.5-35B-A3B runs at 25 tok/s on AGX Orin and 53 on Thor. An omni model (MiniCPM-o 4.5: 11 GB int4, 1 Hz speak decision, ≤ 10 fps video) can run on a 16–24 GB GPU in one of the mini-PCs if it has a dGPU (Q8).
- World-locked overlays allow plate-map and fastener-pattern highlighting. That needs tip/tool localisation σ ≤ 1–1.5 mm; no published egocentric figure exists, so budget a measurement campaign (Q4).
- Eye tracking: use gaze-on-label as a precondition for OCR reads, and gaze-on-gate as an implicit sign-off. This cuts false "skipped step" alarms. Gaze has been used for unsupervised mistake detection (Mazzamuto et al., "Gazing Into Missteps", CVPR 2025, https://openaccess.thecvf.com/content/CVPR2025/papers/Mazzamuto_Gazing_Into_Missteps_Leveraging_Eye-Gaze_for_Unsupervised_Mistake_Detection_in_CVPR_2025_paper.pdf; title and venue confirmed from the CVF listing, results not read).
- Train a closed-set YOLO26 on our own parts, tubes and tools (better than zero-shot YOLOE [34]). Check the AGPL vs Enterprise licence before shipping.
- Daylight ramp: camera exposure and glare will lower OCR and code read rates. Plan DataMatrix with ≥ 2 px/module at working distance (`barcode_min_ppm`).

## Open questions

1. Q1 — Record and label our own error-injected sessions: ≥ 20 runs each of WL-2 (serial dilution) and AM-1 (wheel), with HoloAssist-style correctness labels. Measure per-step recall and FP/min for the `step`, `count` and `detail` channels on the Orin NX.
2. Q2 — With arXiv reachable, re-read the result tables of EgoPER/EgoPED (CVPR 2024), AMNAR (arXiv 2503.22405), PREGO/TI-PREGO, DTGL (arXiv 2406.01486), HoloAssist (ICCV 2023), CaptainCook4D (arXiv 2312.14556), IndustReal (arXiv 2310.17323) and Ego-Exo4D proficiency. Record EDA/AUC/F1/POS/delay per method and replace every M value above. **Done 2026-12-04 (verification pass):** all eight read; values in F1/F2 and in the data records (`egoper-dataset`, `holoassist-dataset`, `prego-online-benchmarks`, `captaincook4d-dataset`, `industreal-dataset`, `dtgl-task-graph-learning`, `amnar-error-detection`). Still open: the Wickens & Dixon 0.70 value (publisher host refused) and the HoloAssist hours CONFLICT (166 h paper vs 169 h project page).
3. Q3 — Measure the in-view rate of labels and instrument displays from head-mounted video at the bench and on the wheel task (replaces `in_view`, `in_view_display`).
4. Q4 — Measure tip-over-well localisation error (mm) for a 96-well plate at 35–45 cm with our camera, with and without depth. Is σ ≤ 1.5 mm reachable?
5. Q5 — Benchmark PP-OCRv6 tiny/small and zxing-cpp on the Orin NX: ms per 320×64 crop, and read rate vs character height (px) and module size (px) on tube labels, pipette displays and torque-wrench screens.
6. Q6 — Run an LLM (Claude via structured output) on CaptainCook4D recipe text. Score edge precision/recall against the shipped ground-truth task graphs, and against PAGED's metrics. Repeat 5 times to measure run-to-run variance.
7. Q7 — Measure end-to-end Gemini 4 Live and gpt-realtime-2 latency (frame sent → first audio) from the hangar network and over LTE. Does gpt-realtime-2 accept image frames?
8. Q8 — Do the two owned x86 mini PCs have a dGPU or an NPU? Can MiniCPM-o 4.5 int4 (11 GB) or Qwen3.5-9B run on them at ≥ 15 tok/s?
9. Q9 — Find a published egocentric dataset with wet-lab or aircraft-maintenance errors (search terms: "FineBio", "EgoOops chemistry", "aircraft maintenance egocentric dataset", "MRO video dataset error"). Record its size and licence.
10. Q10 — Find a measured false-alarm tolerance for spoken alerts in hands-busy work (aviation maintenance or surgery). Is the 0.70 reliability crossover [48] the right threshold for interrupts vs glance cues?
11. Q11 — Measure Jetson Orin NX VLM prefill time for a 1-image, 200-token prompt with Gemma 4 E2B and Qwen3.5-4B (llama.cpp and vLLM). This replaces the ASSUMED 0.4–1.0 s.

## Sources

1. https://github.com/robert80203/EgoPER_official (README, update 2025-09-16) — R
2. https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_Error_Detection_in_Egocentric_Procedural_Task_Videos_CVPR_2024_paper.pdf (linked from [1]; PDF read 2026-12-04: Table 1 and Sec. 3.1 p. 18657, Table 3 p. 18660, Table 4 p. 18661) — R
3. https://holoassist.github.io/ (project page source) — R
4. https://openaccess.thecvf.com/content/ICCV2023/papers/Wang_HoloAssist_an_Egocentric_Human_Interaction_Dataset_for_Interactive_AI_Assistants_ICCV_2023_paper.pdf (linked from [3]; PDF read 2026-12-04: abstract p. 20270, Sec. 3.1 p. 20272, Table 2 caption p. 20273 (2,221 sessions), Sec. 4.1 p. 20276, Table 7 p. 20277) — R
5. https://github.com/Ember-HoloAssist/holoassist-release (annotation guide) — R
6. https://github.com/assembly-101/assembly101-mistake-detection — R
7. https://arxiv.org/abs/2307.16453 (linked from [6]; abstract page read 2026-12-04, title "Every Mistake Counts in Assembly"; results not read) — R (title)
8. https://github.com/aleflabo/PREGO — R
9. https://openaccess.thecvf.com/content/CVPR2024/html/Flaborea_PREGO_Online_Mistake_Detection_in_PRocedural_EGOcentric_Videos_CVPR_2024_paper.html (linked from [8]; the PDF read 2026-12-04, Table 2 p. 18489). TI-PREGO: https://arxiv.org/pdf/2411.02570v3 (Table 2, PDF p. 18) — R
10. https://captaincook4d.github.io/captain-cook/ (project page source) — R
11. https://arxiv.org/abs/2312.14556 (linked from [10]; v4 PDF read 2026-12-04: abstract p. 1, recipes p. 3, error types p. 4, Tables 2–3 p. 7) — R
12. https://github.com/CaptainCook4D/error_recognition — R
13. https://github.com/CaptainCook4D/downloader — R
14. https://github.com/TimSchoonbeek/IndustReal (readme + PSR readme) — R
15. https://arxiv.org/pdf/2310.17323.pdf (linked from [14]; v1 read 2026-12-04: Sec. 4.3 participants, Table 4 PSR p. 8) — R
16. https://arxiv.org/pdf/2311.18259v4 (Ego-Exo4D; ID confirmed, PDF read 2026-12-04: Sec. 3.2 and Fig. 6 on p. 9–11, licence p. 14) — R
17. https://github.com/pro-assist/ProAssist — R
18. https://pro-assist.github.io/ (project page source; paper https://arxiv.org/abs/2506.05904) — R
19. https://github.com/amazon-science/SOP-Bench — R; paper https://arxiv.org/pdf/2506.08119v2 (read 2026-12-04: p. 5, 7, 8; its averages differ from the README, see F7) and v1 for comparison
20. https://github.com/SCUNLP/PAGED (paper https://arxiv.org/abs/2408.03630; v2 PDF read 2026-12-04, Table 2 p. 7) — R
21. https://github.com/iSEE-Laboratory/AMNAR (paper https://arxiv.org/abs/2503.22405; v2 PDF read 2026-12-04: Tables 1–3 p. 6, Table 5) — R
22. https://github.com/fpv-iplab/Differentiable-Task-Graph-Learning (README + task-graph-learning/README) — R
23. https://arxiv.org/pdf/2406.01486 (linked from [22]; v3 read 2026-12-04: Table 1 p. 7, Table 3 p. 9) — R
24. https://github.com/showlab/videollm-online (paper https://arxiv.org/abs/2406.11816) — R
25. https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv6/PP-OCRv6.en.md — R
26. https://github.com/google-gemini/gemini-live-api-examples (README) — R
27. https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI.ipynb — R
28. https://pypi.org/project/openai/ (3.63.0, 2026-12-03; README Realtime section) — R
29. https://github.com/OpenBMB/MiniCPM-o (README) — R
30. https://github.com/OpenBMB/MiniCPM-o/blob/main/docs/minicpm_o4dot5_en.md — R
31. https://github.com/QwenLM/Qwen3-Omni (README; report https://arxiv.org/pdf/2509.17765) — R
32. https://github.com/ultralytics/ultralytics/blob/main/docs/en/guides/nvidia-jetson.md — R
33. https://github.com/THU-MIG/yoloe (paper https://arxiv.org/abs/2503.07465, ICCV 2025) — R
34. https://github.com/ultralytics/ultralytics/blob/main/docs/en/models/yoloe.md — R
35. https://github.com/IDEA-Research/Grounding-DINO-1.5-API (paper https://arxiv.org/abs/2405.10300) — R (1.6 Pro numbers, README); Edge numbers R from paper v2 Table 5, p. 6 (read 2026-12-04, corrected)
36. https://github.com/PaddlePaddle/PaddleOCR (README) — R
37. https://pypi.org/project/paddleocr/ (3.8.0, 2026-12-03) — R
38. https://github.com/zxing-cpp/zxing-cpp — R
39. https://pypi.org/project/zxing-cpp/ (3.2.1, 2026-12-03) — R
40. https://pypi.org/project/ultralytics/ (8.4.226, 2026-12-02, AGPL-3.0) — R
41. https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/data/benchmarks.json — R
42. https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/content/models/gemma4-e2b.md — R
43. https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/content/models/qwen3-5-4b.md — R
44. https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/content/models/cosmos3-edge.md — R
45. https://github.com/QwenLM/Qwen3-VL (README; report https://arxiv.org/pdf/2511.21631) — R
46. https://pypi.org/project/moondream/ (2.6.1, 2026-09-30) — R
47. https://github.com/vikhyat/moondream — R
48. Wickens, C.D. & Dixon, S.R. (2007), "The benefits of imperfect diagnostic automation: a synthesis of the literature", Theoretical Issues in Ergonomics Science 8(3):201–212. https://doi.org/10.1080/14639220500370105 — citation confirmed via api.crossref.org (2026-12-04); 0.70 value M (www.tandfonline.com refused, Crossref has no abstract); secondary corroboration read 2026-12-04: McBride, Rogers & Fisk (2013), https://pmc.ncbi.nlm.nih.gov/articles/PMC4221095/ ("a linear regression revealed the predicted crossover point in reliability to be 70%")
49. van der Sijs, H., Aarts, J., Vulto, A. & Berg, M. (2006), "Overriding of drug safety alerts in computerized physician order entry", JAMIA 13(2):138–147. https://doi.org/10.1197/jamia.M1809 ; abstract https://pmc.ncbi.nlm.nih.gov/articles/PMC1447540/ (read via the PMC OAI service) — R
50. Adamczyk, P.D. & Bailey, B.P. (2004), "If not now, when? The effects of interruption at different moments within task execution", CHI 2004, pp. 271–278. https://doi.org/10.1145/985692.985727 (corrected via Crossref; was 10.1145/985692.985715, which is Czerwinski et al.'s diary study) — finding M
51. Li, S.Y.W., Blandford, A., Cairns, P. & Young, R.M. (2008), "The effect of interruptions on postcompletion and other procedural errors: an account based on the activation-based goal memory model", J. Exp. Psychol.: Applied 14(4):314–328. https://doi.org/10.1037/a0014397 (corrected via Crossref; was 10.1037/1076-898X.14.4.314, which does not resolve) — finding M
52. Tang, A., Owen, C., Biocca, F. & Mou, W. (2003), "Comparative effectiveness of augmented reality in object assembly", CHI 2003, pp. 73–80. https://doi.org/10.1145/642611.642626 — citation confirmed via Crossref; 82% value M (dl.acm.org not reachable, Crossref has no abstract)
53. Funk, M., Bächler, A., Bächler, L., Kosch, T., Heidenreich, T. & Schmidt, A. (2017), "Working with augmented reality? A long-term analysis of in-situ instructions at the assembly workplace", PETRA 2017, pp. 222–229. https://doi.org/10.1145/3056540.3056548 (found and confirmed via Crossref) — finding M
54. https://github.com/Bioprotocols/labop — R
55. https://github.com/NVIDIA-AI-IOT/live-vlm-webui (Jetson Orin/Thor VLM test harness, no figures) — R
56. https://github.com/hailo-ai/hailo-apps (Hailo-10H runs LLM/VLM apps; throughput not published there) — R
57. https://github.com/google-ai-edge/gallery (on-device LLM app; supports Android XR glasses; benchmark tool, no figures) — R
58. Program files: `arglasses/assistant/procedures/wl2_dilution.yaml` (error priors), `arglasses/assistant/sim/perception.py` (channels), `arglasses/data/enterprise-ar-headsets.yaml` (`labos-ai-xr-copilot`, `wurzburg-ar-pipetting-study`, `ge-aviation-skylight-torque-pilot`)

## Verification log (2026-12-04)

Two verifiers re-read the M (recalled) and UNVERIFIED values of this note and of `data/procedural-error-detection-ai.yaml` against primary sources (arxiv.org, openaccess.thecvf.com, api.crossref.org, pmc.ncbi.nlm.nih.gov, raw.githubusercontent.com, PyPI). They reported 61 checks. An auditor then re-opened a sample. The auditor used no web searches: every source below was read with curl on an allowed host.

**Counts by outcome (61 checks):** confirmed 35, corrected 21, unreachable 4, not_found 1.

- Corrected (21): EgoPED AUC per task (0.550–0.660, overall 0.620; EDA 57.0) and four new `egoper-dataset` specs; HoloAssist hours (CONFLICT 169 h project page vs 166 h paper); HoloAssist mistake-detection F-scores (Table 7); PREGO P/R/F1 (Table 2); TI-PREGO balanced F1; CaptainCook4D supervised and zero-shot error-recognition results; IndustReal B3 PSR results; SOP-Bench README vs paper (CONFLICT, paper specs added); PAGED Table 2; AMNAR results and pipeline (I3D + ActionFormer, DINOv2 only an ablation); VideoLLM-online `video_in_fps_max` 2 → 10; Grounding DINO 1.5 Edge (two input sizes, not one operating point); Adamczyk & Bailey and Li et al. DOIs; Funk et al. DOI; Ego-Exo4D, EgoOops and FineBio rows in F1; F9 "Skipped step" and "Technique" rows; YOLOE-26 prompt-set cost wording.
- Unreachable (4): Wickens & Dixon 0.70 crossover (two checks: publisher host refused; Crossref has no abstract); Tang et al. 82% (dl.acm.org refused); Adamczyk & Bailey and Li et al. findings (dl.acm.org, psycnet.apa.org refused).
- Not found (1): S1000D procedural data module structure (s1000d.org not on the allowed list).
- No design `params.yaml`, `bom.csv` or `assistant/sim/model.yaml` cites `data/procedural-error-detection-ai.yaml` (grep, 2026-12-04). `requirements/requirements.yaml` R-AI-6 (false alarms per hour) cites this note in general for alert fatigue, so the sample favoured the alert-fatigue and false-alarm evidence (F6, `stat-*` records) and the benchmark numbers that set the "vision is not good enough to interrupt" conclusion.

**Audit sample: 37 confirmed or corrected checks re-opened, 33 upheld as written, 4 fixed** (1 wrong claim, 3 source pointers or precision). The auditor also re-checked the 3 distinct "unreachable" items and found the reasons hold.

| Check | Source re-read by the auditor | Result |
|---|---|---|
| EgoPED per-task and overall EDA/AUC; HoloAssist AUC 47.3 / 50.8 | EgoPER CVPR 2024 PDF: Table 3 (p. 18660) quesadilla 62.7/65.6 … tea 56.0/66.0, All 57.0/62.0, random 14.5/50.0; Table 4 (p. 18661) EgoPED (AF) verb 68.0/47.3, noun 71.0/50.8 | upheld |
| `egoper-dataset` tasks, hours, participants | same PDF p. 18657: 11 participants (Sec. 3.1); 5 recipes, 386 videos, 28 hours (Sec. 3.2) | values upheld; `hours_h` src said Sec. 3.1, fixed to Sec. 3.2 |
| `holoassist-dataset.hours_h` CONFLICT | project page source (raw.githubusercontent.com): "HoloAssist spans 169 hours"; ICCV PDF abstract and Fig. 5: 166 hours | upheld (CONFLICT stands) |
| HoloAssist pairs 350, streams 7, participants 222, tasks 20, sizes 184.20 / 219.24 / 560.46 GB, CDLAv2 | ICCV PDF p. 20270 and p. 20272; project page download list and licence line | upheld |
| `holoassist-dataset.sessions_n` 2221 | ICCV PDF: the count is in the Table 2 caption (p. 20273) and Sec. 4.1 (p. 20276), not on p. 20272 | value upheld; src page fixed (#page=3 → #page=4) |
| HoloAssist Table 7 mistake detection | ICCV PDF p. 20277: F-score 27.71 / 35.11 / 40.19 / 36.18 / 32.08; mistake precision 9.68–15.00, recall 11.54–50.00; "Evaluated on 10% of the entire data"; p. 20276 "around 6% mistakes" | upheld |
| PREGO Table 2 | CVPR 2024 PDF p. 18489: MiniRoad + LLAMA A101-O 27.8 / 84.1 / 41.8, EPIC-Tent-O 8.6 / 20.0 / 12.0; oracle LLAMA F1 46.3 / 19.1 | upheld |
| TI-PREGO balanced F1 | arXiv 2411.02570v3 p. 18 Table 2: MiniRoad + Llama 3.1 67.4 / 34.6; oracle 74.7 / 57.8; F1b defined p. 17 | upheld |
| CaptainCook4D counts, 24 recipes, 7 error types | arXiv 2312.14556v4: abstract (384 recordings, 94.5 h, 5.3K / 10K); p. 3 (24 WikiHow recipes); p. 4 (seven categories) | upheld |
| CaptainCook4D Tables 2–3 | v4 p. 7: step split AUC 52.23–75.7, F1 15.74–55.39; recordings split AUC 54.1–65.25, F1 30.93–56.02; zero-shot acc 43.5–65.0, F1 2.26–46.1, V1 recall 1.15–3.9 | upheld |
| F9 "Technique" row | v4 p. 27 Table 8: Technique Error F1 0.7 (Video-LLaVA), 0.6 (TimeChat) | upheld |
| IndustReal README facts and Table 4 | readme.md (84 videos, 27 participants, RGB 1080x720 at 10 FPS, depth 5 FPS, both failure quotes); arXiv 2310.17323v1 p. 8: B3 0.797 / 0.883 / 22.4 and 0.731 / 0.816 / 20.4; "false positive rate of 65% and average precision (AP) of 0.23" | upheld |
| DTGL Table 3 gains and F9 "Skipped step" range | arXiv 2406.01486v3 p. 9: Improvement∗ +19.8 / +7.5, Improvement+ +7.3 / +1.3; DO+ 53.5 / 46.5, mistake F1 28.1 (P 22.5, R 37.3); predicted-sequence mistake F1 across 7 methods 28.1–43.9 (A101-O), 10.2–23.7 (EPIC-Tent-O) | upheld |
| DTGL Table 1 | v3 p. 7: DO 87.8, TGT-text 80.8, MSG2 71.1, Count-Based 60.6, LLM 55.0 | upheld |
| AMNAR results and pipeline | arXiv 2503.22405v2 p. 6 Tables 1–3 (64.4 / 68.5; 69.9 / 56.5; 66.8 / 72.3 / 60.2); Implementation Details "adopt I3D … and ActionFormer"; p. 7 Table 5(c) DINOv2 71.0 / 69.2; README `features_10fps_dinov2` | upheld |
| VideoLLM-online speeds and `video_in_fps_max` 10 | README: "5 ~ 10 FPS on NVIDIA 3090 GPU, 10 ~ 15 FPS on A100GPU"; "Frame FPS: 2 for training, 2~10 for inference" | upheld |
| Grounding DINO 1.5 Edge specs | arXiv 2405.10300v2 p. 6 Table 5: 640x640 COCO 42.9, LVIS-minival 33.5, 21.7 / 111.6 FPS (A100 PyTorch / TensorRT FP32), 10.7 FPS Orin NX; 800x1333 45.0, 36.2, 18.5 / 75.2, 5.5 | upheld |
| SOP-Bench README vs paper CONFLICT | README (~64% FC, ~55% ReAct, 26.7%–94.3%); arXiv 2506.08119v2 p. 7 (65.9% vs 61.1%), p. 8 Table 6 (ReAct 0.484–0.724, FC 0.623–0.682) and per-SOP 94.3% / 27.8% / Aircraft Inspection 33.4%, p. 5 (2,411 tasks) | upheld |
| PAGED Table 2 | arXiv 2408.03630v2 p. 7, row 10 (Llama2 SFT) 0.674 / 0.744 / … exclusive 0.554, inclusive 0.090, parallel 0.398, sequence 0.478, condition 0.319; row 8 ChatGPT few-shot 0.625 / 0.681, parallel 0.388 | upheld; the F7 PAGED row still said "numbers not retrieved" and now carries them |
| YOLOE-26 prompt-set cost and AP | ultralytics `docs/en/models/yoloe.md` Limitations: "grows about 19% going from 80 to 1,203 classes and about 89% at the full 4,585-name vocabulary" (CPU, yoloe-26s-seg); conf 0.25 misses 44–55%; table 30.8/28.6 … 40.6/38.5 | upheld |
| YOLO26 on Orin NX 16 GB | ultralytics `docs/en/guides/nvidia-jetson.md`, "NVIDIA Jetson Orin NX 16GB" detailed tables: TensorRT FP16 4.13 / 6.41 / 11.66 / 14.77 / 26.76 ms, mAP 0.4789 / 0.5652 / 0.6225 / 0.6225 / 0.6632; INT8 3.49 / 4.78 / 8.22 ms; 100 TOPS, 102.4 GB/s | upheld |
| Jetson VLM decode rates (F5, `gemma-4-e2b-jetson`, `qwen3-5-4b-jetson`, `cosmos3-edge-reasoner`) | jetson-generative-ai-playground `src/data/benchmarks.json`: gemma4-e2b orin-nano 21.3 / MTP 43.4, orin 51.0 / MTP 134, thor 69.4; qwen3-5-4b 10.2 / 21.6, 27.9, 56.1; cosmos3-edge 38.9 / 57.6; qwen3-5-35b-a3b orin 25.2, thor 53.1 | upheld |
| MiniCPM-o 4.5 and Qwen3-Omni throughput; Qwen3-Omni memory | MiniCPM-o `docs/minicpm_o4dot5_en.md` Inference Efficiency table (MiniCPM-o int4 212.3 tok/s, 0.6 s, 11.0 GB; bf16 154.3, 0.6, 19.0; Qwen3-Omni int4 147.8, 1.0, 20.3 GB, bf16 OOM; GPU not named); "decides at a frequency of 1Hz"; Qwen3-Omni README: BF16 78.85 GB (15 s) to 144.81 GB (120 s) | upheld |
| Gemini Live input limits | gemini-live-api-examples README: 16 kHz in, 24 kHz out, "JPEG <= 1FPS", Proactive Video flag | upheld |
| `stat-cds-alert-override-rate` 49 / 96 | PMC OAI record for PMC1447540 (abstract): "17 papers met the inclusion criteria. Drug safety alerts are overridden by clinicians in 49% to 96% of cases"; Crossref 10.1197/jamia.M1809: JAMIA 13(2):138–147 | upheld |
| DOI corrections (sources 50, 51, 53) | api.crossref.org: 10.1145/985692.985727 = Adamczyk & Bailey, "If not now, when?", CHI 2004 pp. 271–278; 10.1145/985692.985715 = Czerwinski et al. diary study; 10.1037/a0014397 = Li et al., JEP:Applied 14(4):314–328; 10.1037/1076-898X.14.4.314 → "Resource not found"; 10.1145/3056540.3056548 = Funk et al., PETRA 2017 pp. 222–229 | upheld |
| `stat-ppv-low-base-rate-alerts` and F6 PPV table; F9 OCR voting | recomputed: PPV at prior 0.01 / 0.02 / 0.05 and specificity 0.95–0.999 match the table to 2 decimals; FA/h 3.0 / 0.6 / 0.3 / 0.06; 2-of-3 and 3-of-5 voting on 0.825 give 0.919 and 0.959; priors 0.01–0.05 in `wl2_dilution.yaml` | upheld |
| F1 Ego-Exo4D row | arXiv 2311.18259v4: 1,286 h, 5,035 takes, 740 participants, 123 scenes, 13 cities, 43 tasks, 689 keysteps, 8 domains; p. 39 Table 10 ego test: TimeSFormer EgoVLPv2 50.4, majority 42.4, random 26.4 | values upheld; "best top-1 50.4%" refined: the multi-take-inference row gives 51.0 |
| F1 EgoOops row | arXiv 2410.05343v3: 50 videos, 6.8 h, five tasks, four graduate students, Panasonic HX-A500, 30 fps 4K, mistake types (p. 3) | upheld |
| F1 FineBio row | arXiv 2402.00293v1: 226 trials, 14.5 h, 32 participants, GoPro HERO9 (p. 3–4); p. 4 trials retaken after an unrecoverable mistake or wrong order; **but** p. 16–18 "Mistake annotation" and Table 13 list 11 mistakes found after recording (3 major kept in the release but excluded from evaluation, 8 minor kept) | **not upheld**: "No error labels" overstated; row and the Gap paragraph corrected |

Re-checked "unreachable" items: Crossref 10.1080/14639220500370105 returns Wickens & Dixon, TIES 8(3):201–212 (2007), no abstract; the secondary PMC4221095 (McBride, Rogers & Fisk) text read via PMC OAI does say "A linear regression revealed the predicted crossover point in reliability to be 70%", but gives no study count. Crossref 10.1145/642611.642626 returns Tang et al., CHI 2003 pp. 73–80, no abstract. The reasons hold, and both values stay UNVERIFIED.

**Auditor fixes:**
1. F1 FineBio row: "No error labels" → no error-detection labels or benchmark; the appendix lists 11 incidental mistakes (Table 13, p. 18). The Gap paragraph now says FineBio is wet-lab video without an error benchmark.
2. `holoassist-dataset.sessions_n` src: #page=3 (Sec. 3.1, p. 20272) → #page=4 (Table 2 caption, p. 20273; also Sec. 4.1, p. 20276). Source [4] lists p. 20273.
3. `egoper-dataset.hours_h` src: Sec. 3.1 → Sec. 3.2 (same page, p. 18657); the F1 EgoPER row now cites Sec. 3.1–3.2 and gives 386 videos.
4. F1 Ego-Exo4D row: best ego-only proficiency 50.4% is the single-take result; 51.0% with multi-take inference added.
5. F7 PAGED row: Table 2 numbers added (were "not retrieved", although the data record already had them).
6. Method note: the sentence "They are kept out of the YAML specs" (contradicted the line before it) now reads "Values still marked M are kept out of the YAML specs".

**Hosts the verifiers asked for** (not on the allowed list; open questions):
- www.tandfonline.com (or scilit.com): Wickens & Dixon 2007 abstract or full text, to confirm the 0.70 crossover and the "20 studies" count.
- apps.dtic.mil: the Wickens & Dixon technical-report version (ADA446167), an alternative primary for the 0.70 crossover.
- dl.acm.org: Tang et al. CHI 2003 abstract (82% error reduction); Adamczyk & Bailey CHI 2004 and Funk et al. PETRA 2017 findings.
- psycnet.apa.org: Li et al. 2008 post-completion error finding.
- s1000d.org: S1000D procedural data module structure (F7 row).
- y-haneji.github.io: EgoOops licence and access terms.
- holoassist.github.io is already readable through raw.githubusercontent.com; the 166 h (paper) vs 169 h (project page) CONFLICT needs the authors, not another host.

**Still UNVERIFIED, CONFLICT or M after this pass:**
- `stat-wickens-dixon-reliability-crossover.reliability_crossover` 0.70 (UNVERIFIED; secondary corroboration only) and the "20 studies" count (M). F6 row [48].
- `stat-tang-2003-ar-assembly.error_reduction_pct` 82 (UNVERIFIED). F6 row [52].
- F6 rows [50], [51], [53]: interruption-timing, post-completion-error and Funk et al. findings (M; citations and DOIs confirmed).
- F7 S1000D row (M).
- `holoassist-dataset.hours_h` 169 (CONFLICT with 166 h).
- `sop-bench.success_rate_pct_function_calling`, `success_rate_pct_react`, `success_rate_pct_domain_min` (CONFLICT, README vs paper v2).
- `stat-ppv-low-base-rate-alerts` (derived; tag ASSUMED because sensitivity 0.8 and specificity are assumptions, not measurements).
- F3 LabOS AI-XR row (existing record, UNVERIFIED); EgoOops licence (not retrieved); the F5 prefill estimate and the F9 recall / false-alarm grades not backed by a source (ASSUMED).
