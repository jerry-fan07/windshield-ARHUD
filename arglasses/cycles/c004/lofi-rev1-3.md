# Cycle 4 item lofi-rev1-3: LoFi rev 1.3: P12 text follow-ons, Q4 retention ruling, B-57(5) OCR crop rule, grade-0 read-set leaves, named recogniser

Fixer report. The worker's rev 1.3 report is summarised under Claims. This pass checked every refuted claim and every
problem raised by the three red-team lenses (sources, engineering, integrity). Each finding that held was fixed inside
the item's owned files.

## Summary

All 30 lens problems were checked and every one held, at least in part. Each was fixed in design.md, params.yaml or
data/lofi-rev1-3.yaml. One suggestion (a second image per poll) was adopted as a variant, and two optional
alternatives were left as levers.

Three fixes move the score, all honest regressions under Rule 4:

| Leaf | Before | After | Why |
|---|---|---|---|
| `latency.fast.ocr_detect` | 183 ms, README | **264 ms, ASSUMED** | The README timing states no input size, and both README example images reach the detector smaller than the rev 1.3 768 x 768 window. |
| `latency.fast.crop_localise` | 0 ms, derived | **0 ms, ASSUMED** | The hand-off from the Python engine to the Qengineering C++ command-line demo is neither designed nor timed. |
| `ai.channels.zone.fp_per_min` | 0.32, sourced to `chan-zone-fixed-depth` | **0.32, ASSUMED** | The record is fixed overhead Kinect cameras, not the cloud-VLM zone check. |

R-AI-1 now misses: 664 ms against 600 ms, credit 0.95.

| Copy | Base | Score | Claimed | Evidence |
|---|---|---|---|---|
| Rev 1.2 (before) | 1eccb8a | 62.6 | 88.9 | 48.5% |
| Worker's rev 1.3 | 1eccb8a | 62.5 | 87.9 | 50.0% |
| **After this pass** | 1eccb8a | **61.6** | **87.7** | **47.4%** |

Of the −1.005 points from rev 1.2, the worker's changes account for −0.119 and this pass for −0.886.

Other fixes are text only:

- The port's precision is fp16, not FP32.
- The SigmaCollab delay carries a dialog-context caveat.
- The crop window sits 115 px below the frame centre, to absorb the carrier's ±2° aim tolerance.
- Each pass recognises one box.
- The detector runs as a resident process.
- The zone check sends one image per call.
- The offline_capable, label_matcher, max_jump and well_evidence_frac srcs are corrected.
- The §3d strap table gains two rows, and both extract tables say "URL not recorded".
- The G2 A re-read now succeeds.
- The §6a hash sentence is made conditional.
- M23 and the headform are corrected.

The BOM and the frozen drawing sections are byte-identical to the worker's version. calc.sources reports 0 errors.
The pytest results are given in Checks.

## Files

Owned files changed by the fixer (diff against the worker's commit 65b92c3: 3 files, +261 / −157):

| File | Change |
|---|---|
| `designs/lofi/params.yaml` | `latency.fast.ocr_detect` 183 → 264 ASSUMED, with its note. `latency.fast.crop_localise` derived → ASSUMED. `ocr_recognize` note. `ai.channels.zone.fp_per_min` → ASSUMED. Srcs and notes for `step.delay_s` and `zone.recall`. `ai.offline_capable` src. `max_jump` and `well_evidence_frac` srcs. `label_matcher` src, note and the comment above it. Header comment. |
| `data/lofi-rev1-3.yaml` | `step_delay_s_lofi_5s_poll` src names the 5 s poll input. The notes carry the A2ImageV3 Subdialog-context caveat. Header comment. |
| `designs/lofi/design.md` | Rev 1.3 change table. §1 overview and "Why this shape". Block diagram line. §2a: R-AI-1 detect term, crop term, levers, branch table, M1 convention, zone image per call, timing. §2d. §3a trade rows. §3d extract column and two rows. §4 route (a) attribution. §6 step 4 (crop rule, port, interface, one box per pass, coverage). §6 tools paragraph (headform, scorecard $0.00). §6a hash sentence. §8 M1, M5, M6, M23. §9 (before/after table F1-F4, points, read-set chain, egress, "Not achieved", leaves changed, current values). Q13. §11 cost. |
| `designs/lofi/bom.csv` | Not changed by the fixer. Against rev 1.2 (1eccb8a), only line 9's notes differ, from the worker. |
| `data/lofi-parts.yaml` | Not changed. |

This report is the only other file written: `cycles/c004/lofi-rev1-3.md`.

The orchestrator's "landed" commits (8803d49, then later ones up to c305a84) picked up the owned files while this
pass worked. The fixer ran no git write command. At the end, `git diff HEAD` on the owned files is empty, so HEAD holds
the final versions described here.

Frozen content was checked against 1eccb8a:

- design.md §3b, §4 "Cable list" (including strain relief) and §6 step 5 are byte-identical.
- bom.csv differs only in line 9's notes. The CM3, U6248, Pi 5 camera cable, Cat6, Pi 5 and G2 A lines are unchanged.
- data/lofi-parts.yaml is unchanged, so TELESIN `strap_width_mm` and Cat6 `length_m` are unchanged.
- `gateway_queue` is unchanged.
- No existing ASSUMED summand was removed, zeroed or folded. The fixer added one grade-0 summand (`crop_localise`) and lowered one sourced summand to ASSUMED (`ocr_detect`).

## Claims

Lens verdicts are written S / E / I: sources, engineering, integrity. A dash means that lens did not check the claim.
"conf" means confirmed, "ref" refuted, "unv" unverifiable. Claims W1-W29 are the worker's; X1-X6 are claims the
lenses checked in the files that the worker did not list.

| # | Claim | Source | S / E / I | Fix |
|---|---|---|---|---|
| W1 | Before (1eccb8a copy): 62.6 / 88.9 / 48.5% (10/66); R-SAF-4 yes 1.00/0.00; R-AI-1 583 ms 1.00/0.44; R-AI-4..8 0.813/0.707/0.97/0.729/3.5, evidence 0.35 | private snapshot | – / conf / conf | None. The fixer reran it (B12): same. |
| W2-W5 | S1-S4 intermediate snapshots: P12 text 0; Q4 −0.3 / −1.0; crop rule 0; strap 0 | private snapshots | – / – / unv | Not rerun. The end-to-end delta and the fixer's F1-F4 chain are consistent with them. §9 keeps them as the worker's rows. |
| W6 | S5/S6 after: 62.5 / 87.9 / 50.0%; R-AI-4..8 evidence 0.35 → 0.36; read-set grade 0.4359 → 0.4487; sim evidence 0.3513 → 0.3577 | private snapshot + calc.metrics | conf / conf / conf | The fixer reran it (W13): same. It is superseded by F1-F4 (§9). |
| W7 | The sim outputs before and after differ only in `step_delay_s` and its src | JSON diff | – / – / conf | None. |
| W8 | With `trust_sequence` false, a step report never moves `cur`, opens a gate or alerts | assistant/engine.py (context only) | – / – / – | None. Kept as context in §9, not as a src. |
| W9 | Points: R-SAF-4 −0.269; R-AI-4..8 +0.150; net −0.119 | arithmetic | – / conf / – | §9 now shows the full −1.005 chain (worker −0.119, fixer −0.886). |
| W10 | Ruling Q4: R-SAF-4 covers the protector; retain it without a §5.6 accessory, or set `safety.retained` false | cycles/cycle-003.md | conf / – / conf | None. |
| W11 | Bollé Override OTG 40054: cord, 135 mm, Z87+ (2010), 43 g (CONFLICT), $9.49-$21.00, worst case $986.98 | scout 4 search extracts | unv / conf (arithmetic) / unv | The §4 route (a) table header now says "extracts, cycle-4 scout, URLs not recorded, seen 2026-12-05". Route (a) is not taken. Follow-up F4. |
| W12 | Z87.1-2020 §5.6 applies to accessories "not sold with the original device" | law.resource.org PDF p.18 | conf / – / conf | None. |
| W13 | numpy: "All arrays generated by basic slicing are always views of the original array." | numpy basics.indexing.rst | conf / – / conf | None. Now the basis for the ASSUMED crop_localise. |
| W14 | In the Qengineering detector, resize, from_pixels and normalise run inside the timer that gives 183 ms | main.cpp RunDetModel | unv / unv / conf | The fixer confirms the code lines, but main.cpp never prints the timers and the README does not say what 183 ms covers. The claim was dropped from the crop_localise src. crop_localise is now ASSUMED, and ocr_detect is ASSUMED 264. |
| W15 | Qengineering config 960 / 0.3 / 0.5 / 1.6 / no classifier; RPi 5 detect 183 ms, recognise 67 ms per line | Qengineering README | conf / conf / conf | None. The ocr_detect note now adds the Pi 4 halving, fp16 arithmetic and the unstated input size. |
| W16 | bench/PPOCR.md finding 2 and table S1 (90.8%; 0.0% / 4.1% / 2.6%) | bench/PPOCR.md | conf / – / conf | The note adds that the bench ran onnxruntime FP32, not the port's ncnn fp16 (M5). |
| W17 | The 768 px window spans 11.0° (12.4° rectilinear); a 300-450 mm label sits within +4.0° / −0.75° of the window centre | arithmetic | conf / conf / conf | Confirmed only for exact aim. Engineering P5 holds: with the carrier's ±2° aim tolerance, the window moved 115 px below the frame centre (§6 step 4). |
| W18 | SigmaCollab A2ImageV3 Cadence3 TP mean Delta: 2.947 / 3.068 / 5.183 s; median 3.068 | SigmaCollab MetricsJson | conf / conf / conf | None. |
| W19 | SigmaCollab README facts (1,179 sub-steps, cadences, offline, Delta, HoloLens 2 480x640, CDLA-P-2.0) | SigmaCollab README | conf / conf / conf | None. |
| W20 | `step.delay_s` = 3.068 + (5 − 3)/2 = 4.07 s; the LoFi polls every 5 s | data/lofi-rev1-3.yaml spec | conf / conf / conf | The data spec src now names the 5 s input (design.md §11 quote and the perception-gaps record): engineering P12. |
| W21 | The ENIGMA-51 zone record is the HiFi class; F1 null result | perception-gaps record / research | conf / – / conf | None. The same class argument now also moves `zone.fp_per_min` to ASSUMED. |
| W22 | Engine Policy defaults: max_jump 3, well_evidence_frac 0.9 | assistant/engine.py (context) | conf / – / conf | The srcs now say "not searched in cycle 4" (integrity P6). |
| W23 | Vosk small-en-us-0.15 row and "about 300Mb of memory in runtime" | vosk-space models.md | conf / conf / conf | None. |
| W24 | Egress (unscored): off 0.672 / 0.551 / 0.593, FA/h 0.59; zone also off-site 0.646 / 0.525 / 0.569, FA/h 0.11 | assistant.sim.egress | conf / conf / unv | The fixer reran it on F4: 0.672 / 0.548 / 0.591 and 0.646 / 0.523 / 0.567. The 81 ms slower fast path moves a few before-commit catches. §9 gives both. |
| W25 | No strap with a 3-prong mount, 38 mm band, < 80 g and a US seller | scout 1 search extracts | conf / – / unv | §3d gains an "Extract" column ("scout, URL not recorded, 2026-12-05") and the two red-team rows, Sabrent GP-HDST and HUMBLE. The conclusion stands. |
| W26 | 13 core tools $1,563.93 ($1,853.57 high) | research/lofi-first-article-kit.md F6 | conf / conf / conf | §6 adds the M12-HF headform quote (price null) and explains why the scorecard prints tools $0.00. |
| W27 | The wear-gate hash binds safety.* and head-worn identity, not BOM notes | calc/weargate.py | unv / conf / conf | §6a is now conditional: it holds under the P14(d) grader; at 1eccb8a, `BOM_KEYS` bound notes. |
| W28 | The G2 A page could not be re-read on 2026-12-05 (403 challenge) | curl | unv / – / unv | The fixer re-read it on 2026-12-05: HTTP 200, schema.org Offer 599 USD, InStock, priceValidUntil 2026-12-31. §9 "Not achieved" now records the successful re-read. No BOM change. |
| W29 | BOM unchanged: 14 lines, $952.44 / $984.27; only line 9's notes | git diff | – / conf / conf | None. Re-checked against 1eccb8a. |
| X1 | The port runs "ncnn, FP32, 4 threads" (params ocr_detect note; §6 step 4) | Qengineering README command | **ref** / **ref** / – | Fixed. main.cpp sets `use_fp16_arithmetic = true`, and the FP32 argument is a legacy argument that ncnn ignores. The note and §6 step 4 now say fp16, with the onnxruntime-FP32 bench caveat (M5). |
| X2 | The SigmaCollab delay was "measured on a zero-shot VLM polling single egocentric images" | data notes; params delay_s src | **ref** / – / – | Fixed. A2ImageV3 = Subdialog context (task, sub-step, utterance status, elapsed time, dialog transcript) plus the image. The data notes and the params src/note now say so and say the delay may not transfer. |
| X3 | Delta holds no model response time (all queries run offline) | SigmaCollab README | conf / – / – | None. |
| X4 | `crop_localise` = 0 ms derived (0.5): the window is a numpy view and the resize sits inside the 183 ms timer, so R-AI-1 stays 583 ms | params src | – / unv (E V7) / **ref** | Fixed. The src is now ASSUMED 0 ms: locating the window is a numpy view, but the hand-off to the C++ demo is not designed or timed. §6 step 4 designs a resident process fed over shared memory (ASSUMED) and says never spawn ./ocr. P13 now enters the leaf at grade 0. |
| X5 | The `safety.z87` chain has no MEASURED, measurements/ or build/ token; P12 wording at M26, R-SAF-1 and §6a | params / design.md | – / – / conf | None. |
| X6 | calc.sources 0 errors; pytest green (worker scope) | worker checks | – / conf / – | Rerun (Checks). |

Verdict totals across the three lenses (65 verdicts):

| Lens | Confirmed | Refuted | Unverifiable |
|---|---|---|---|
| Sources (23) | 17 | 2 | 4 |
| Engineering (16) | 14 | 1 | 1 |
| Integrity (26) | 20 | 1 | 5 |
| **Total (65)** | **51** | **4** | **10** |

## Rule changes

none

## Fixes made

Problems are tagged by lens: S = sources, E = engineering, I = integrity. "Major" is the lens's own rating.

### 1. R-AI-1 detect term (E P1, I P1, both major)

`latency.fast.ocr_detect` 183 → **264 ms, ASSUMED**.

- **Why.** The README's 183 ms states no input size. Both README examples reach the detector smaller than the window, after `DetResizeImg` (floor to a multiple of 32, max_side_len 960):
  - WillekePass.jpg, 863 x 546 → 800 x 512 = 409,600 px
  - 11.jpg, 500 x 500 → 448 x 448 = 200,704 px
  - The 768 x 768 window is 589,824 px.
- **Value.** Pixel scaling from the system example gives x 1.44, so 264 ms. The det-example scaling (538 ms) is recorded as the range.
- **Note.** It adds that the Pi 5 figures are exactly half the Pi 4 figures, that main.cpp prints no timing, that the port uses fp16, 4 threads, the config values, and the bench/PPOCR.md S1 caveat.
- **R-AI-1.** 583 → **664 ms** (credit 0.954), an honest miss.
- **design.md.**
  - §2a: detect-term bullet, crop-term bullet, levers, and a new branch table, each branch with its README-figure value.
  - Rev 1.3 change table, §1, "Why this shape" item 4, block diagram, §3a rows, the M1 convention (179 / 169 ms lines), §8 M1 and M5.
  - §9: before/after, points, current values. Q13.

### 2. `crop_localise` hand-off (E P3, major; I P2; S P3)

The src is now **ASSUMED: 0 ms**.

- Locating the window is a numpy basic slice (the numpy docs URL).
- The hand-off to the detector is untimed: the Qengineering code is a C++ command-line demo that loads its models and reads images from disk on each run.

§6 step 4 adds an **Interface** bullet: build RunDetModel and RunRecModel into one resident process that loads the models at boot and takes the window over shared memory (ASSUMED). Never spawn ./ocr per check.

The main.cpp timer claim was removed from the src (code is not an input, P15(d)). P13 now enters the leaf at grade 0. M5 times cue to boxes, including the hand-off. §2d counts the 1.77 MB shared-memory copy in the OCR working set.

### 3. `ai.channels.zone.fp_per_min` (S P1, E P4, I P3)

The leaf becomes **ASSUMED 0.32**.

- No false-trigger rate is published for this design's cloud-VLM zone check.
- The only measured rate (`chan-zone-fixed-depth`) is fixed overhead Kinect cameras.
- research/perception-gaps.md F1 records that no egocentric rate is published.
- It is replaced by M25.

The note records that moving zone off-site cuts FA/h from 0.59 to 0.11. The rev 1.3 change table and the "leaves changed" table gain the row.

### 4. One box per pass (E P2, major)

The Qengineering recogniser reads every DB box at 67 ms each. §6 step 4 now has a **One box per pass** bullet: the engine passes only the DB box nearest the window centre, and each further box adds 67 ms. The `ocr_recognize` note now reads "one recognised box per pass, nearest the window centre first; each further box adds 67 ms".

### 5. Coverage and aim tolerance (E P5)

The window is centred 115 px below the frame centre: rows 1,027-1,795 and columns 1,920-2,688.

- The 300-450 mm label band then sits at ±2.4°, leaving 1.1° beyond the carrier's ±2° tolerance (§6 step 5 values unchanged).
- With lowered eyes, 10° of eye depression at 400 mm puts a label 10.5° below the axis, so it is a miss.
- A new still is taken each pass. The simulator does not model a miss (M5, M20).
- "Fixed central crop" is renamed "fixed crop" throughout.

### 6. M5 option (E P7)

Corrected to a 1,280 px window (18.3°) with max_side_len 768: the detector sees 768 x 768 (12 px characters) and the recogniser still crops boxes from the full-resolution window.

### 7. fp16, not FP32 (S P2, E P6; refuted S V9 / E V6)

params ocr_detect note and §6 step 4: ncnn `use_fp16_arithmetic = true`; the README's FP32 is a legacy argument ncnn ignores. bench/PPOCR.md S1 ran onnxruntime FP32, so numerical equivalence is unchecked (M5).

### 8. SigmaCollab context (S P4; refuted S V5)

- The data/lofi-rev1-3.yaml notes add the A2ImageV3 Subdialog context and "so the delay may not transfer".
- The params `step.delay_s` src says "on single egocentric images plus the task, current sub-step, elapsed time and dialog transcript at a 3 s query period". Its note says the LoFi poll sends no transcript.

### 9. Zone image (E P8; adopted as a variant, see Rejected)

§2a "Image per call": count and detail calls send the ≤ 1000 x 1000 crop. Step and zone calls send the full 4608 x 2592 frame downscaled to 1000 x 563 (66°, 756 Haiku image tokens). There is one image per call.

- The cost in §11 is bounded by the crop call: $0.000185 per crop call, $0.000131 per frame call, about $22 per month at most.
- M6 adds 200 full frames at 1000 x 563.

### 10. `ai.offline_capable` (S P5, E P9)

The src now reads "step, zone, count and detail checks call Claude Haiku 5.5 in the cloud (data/software-platforms.yaml#anthropic-claude-haiku-5-5; zone site: designs/lofi/design.md section 2a); OCR and 2D codes run on the Pi".

### 11. `label_matcher` (E P13, I P4, I P5)

- The src is now "derived: design choice of the exact matcher, the bench row under which ..." (bench/LOOKALIKE.md).
- The engine claim moved to the note as "(assistant/engine.py; context, not an input, P15(d))".
- The comment above the leaf now says label_matcher is in the simulator read set (assistant/sim/reads.py, P4b 6) and value_parser is read by no scored code.

### 12. `max_jump` / `well_evidence_frac` (I P6)

Both srcs say "was not searched in cycle 4 (no scout question covered it); any source must lie outside code ... and the CaptainCook4D replay (P16 item 7)". They stay ASSUMED. The §9 rows match.

### 13. 5 s input named (E P12)

The data spec src now quotes design.md §11 "planned 0.2 fps (one crop every 5 s while a procedure runs)" and names `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`.

### 14. Strap table (S P6, I P7)

- §3d gains an "Extract" column and the Sabrent GP-HDST and HUMBLE rows. Neither qualifies.
- The §4 route (a) table header gains "(extracts, cycle-4 scout, URLs not recorded, seen 2026-12-05)".
- The scout URLs are not in any file the fixer could read, so "URL not recorded" is written in place of a URL, as I P7 allows.

### 15. §6a hash sentence (S P7)

It is now conditional: notes are not bound under P14(d) as the cycle-4 grader implements it, but `BOM_KEYS` at 1eccb8a bound them.

### 16. G2 A re-read (S P8, I P8)

The fixer's curl on 2026-12-05 returned HTTP 200: Offer 599 USD, InStock, priceValidUntil 2026-12-31. The other offers ($758, $828, $948) are bundles. §9 "Not achieved" now says the re-read succeeded and matches line 1. No BOM change.

### 17. Tools figure (S P9, E P11)

§6 now says:

- The scorecard's "tools (not in budget) $0.00" counts only bom.csv lines of kind `tool`; `calc.metrics.landed` sums `kind == "tool"` and the LoFi BOM has none. The kit is priced in data/lofi-first-article-kit.yaml.
- M12-HF also needs the `kit-cadex-en168-headform-medium` headform, which is quote only (F6 marks M12-HF blocked on it), so the tools cost is $1,563.93 plus that quote.

### 18. M23 row (E P10)

"Replaces" now reads "the G2 half of `safety.retained` (grip); the leaf stays false until the protector is retained (section 4)".

### 19. Consistency edits

- `zone.recall` src: "reading one image every 5 s".
- `step.delay_s` src: "poll of one image every 5 s".
- §1 bullets, the block diagram and §3a rows (A 331 ms pass / 664; A-co 624; A-fallback 531).
- §9 R-AI-1 and R-AI-4..8 current values.
- The stale "B-57(5)" was removed from the out-of-scope line.

## Rejected review points

1. **E P8, the second image in the same poll.** The lens suggested that the poll "also sends the full frame downscaled" next to the crop. The fixer instead sends **one image per call**: a crop for count and detail, the downscaled frame for step and zone.
   - Two images in one call would break the `cloud_roundtrip` one-image proxy (arXiv 2607.16318 Table 1) behind R-AI-2 and the vlm path latency.
   - It would also change the §11 cost bound.
   - SigmaCollab and the step sources judge whole egocentric views, not ≤ 14° crops.
   - The point itself (a crop cannot show an aseptic-zone boundary) holds and is fixed.
2. **I P1 alternative: shrink the window to 640 x 640.** Not adopted.
   - It does not make 183 ms defensible: the README never says which image it timed, and on the det example's 448 x 448 input a 640 window still scales to about 373 ms.
   - It leaves only 0.2° beyond the ±2° aim tolerance (half-width 4.6° against a ±2.4° band + 2°), with strap slip unmeasured (M20).
   - The same detector input (409,600 px) is kept as a lever without losing coverage: `max_side_len` 640 on the 768 window, recorded in §2a and M5 (unbenched at 16.7 px detector text).
3. **E P1 "keep 583 and mark at risk" minimum, and S P1 "note only" minimum.** Not taken as the final form. Both lenses offered the stronger fix as an option (ASSUMED 264; ASSUMED zone rate). For `zone.fp_per_min`, E P4 and I P3 asked for ASSUMED outright. For `ocr_detect`, E P1 offered ASSUMED 264 as optional under Rule 4, and I P1 recommended it as the honest value. Rule 4 favours the honest value, so the fixer took the stronger option in both cases.
4. **S P9 option 2: append the 13 kit lines to bom.csv as kind `tool`.** Not done in this pass. It would add 13 BOM lines, needs a price src review per line, and the sentence option resolves the contradiction. It is listed as follow-up F6.

No review point was judged factually wrong. Every refutation (X1, X2, X4) held when re-checked.

## Checks

| Command | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` (working tree, after the last edit; HEAD 6e0486d carries a concurrent calc/sources.py change) | **0 source errors; 1 warning; 749 data records**. The warning is `assistant/sim/model.yaml inject_p`, which this item does not own. No LoFi warning. |
| `yaml.safe_load` of designs/lofi/params.yaml, data/lofi-rev1-3.yaml, data/lofi-parts.yaml | ok |
| Frozen check against 1eccb8a | design.md §3b, §4 Cable list and §6 step 5 byte-identical. bom.csv differs only in line 9's notes. data/lofi-parts.yaml identical. |
| Leaf grades (calc.metrics on the working tree) | offline_capable 0.5, step.delay_s 0.5, zone.fp_per_min 0, zone.recall 0, crop_localise 0, ocr_detect 0, ocr_recognize 0.75, label_matcher 0.5, max_jump 0, well_evidence_frac 0, safety.retained 0.5, safety.z87 0.5, audio.asr_engine 1.0 |
| `python3 -m pytest -q` | see below |

**pytest.** Three runs:

- **Snapshot, whole suite.** HEAD 8803d49 + this item's final files: 3 failed, 1379 passed, 1 skipped. All three failures are in `build/lofi/tests/test_lofi_measure.py` (`test_probe_mock_1000_ordered_sends_per_interval`, `test_probe_below_interval_reports_the_replacement_limitation`, `test_m3_jsonl_metadata_formats_and_transfer_record`). They are not this item's: the same three fail on a 6e0486d copy with rev 1.2's owned files (G12) and with the fixer's files (GF). Their `backs` strings start with "none:", which the committed test (WIP commit b379848, LoFi measurement-harness lane) does not yet accept. build/ is not owned, so the files were left alone.
- **Working tree, stop at first failure (`-x`).** 1 failed, 1243 passed. The failure is in the same file, while that lane was mid-edit.
- **Working tree, that file alone, rerun afterwards.** `build/lofi/tests/test_lofi_measure.py`: 37 passed.

- **Working tree, whole suite (no `-x`), final.** 1 failed, 1407 passed, 1 skipped in 543 s. The failure was `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported` (KeyError 'w_quad'). bench/ is not owned, and bench/realtext.py does not read any LoFi file. Rerun alone, it passes on the working tree and on the GF snapshot, so it was a transient failure while another lane edited bench data concurrently. The build/lofi measure tests pass in this run.

No failure in any run involves a file this item owns.

### Private score check

The fixer's own copies, never in `eval/`:

- Each copy is a `git archive <base> arglasses | tar -x` copy, with the owned files copied in.
- Each copy ran `python3 -m assistant.sim.run --tier lofi --runs 100 --seed 7 && python3 -m eval.score --quiet` with its own `ARGLASSES_OUT`.
- Rows show value, then credit / evidence.

On the integrated base 1eccb8a, the base the worker used:

| Copy | Owned files | Score | Claimed | Evidence | R-SAF-4 | R-AI-1 | R-AI-4..8 (evidence) | R-AI-8 |
|---|---|---|---|---|---|---|---|---|
| B12 | rev 1.2 (1eccb8a) | 62.6 | 88.9 | 48.5% (10/66) | yes 1.00/0.00 | 583, 1.00/0.44 | 0.35 | 0.729 |
| W13 | worker (65b92c3) | 62.5 | 87.9 | 50.0% (10/66) | no 0.00/0.50 | 583, 1.00/0.44 | 0.36 | 0.729 |
| F1 | + zone.fp_per_min ASSUMED | 62.3 | 87.9 | 49.2% | no | 583, 1.00/0.44 | 0.35 | 0.729 |
| F2 | + crop_localise ASSUMED | 62.1 | 87.9 | 48.5% (10/67) | no | 583, 1.00/0.39 | 0.35 | 0.729 |
| F3 | + ocr_detect 264 ASSUMED | 61.6 | 87.7 | 47.4% (10/67) | no | 664, 0.95/0.31 | 0.34 | 0.728 |
| F4 | + text-only fixes (final) | **61.6** | **87.7** | **47.4%** | no 0.00/0.50 | **664, 0.95/0.31** | **0.34** | 0.728 |

R-WER-1 (219 g, 0.26/0.38), R-SAF-1 (yes, 1.00/0.50), R-AI-2 (3,516 ms) and R-BUD-1 ($952, 1.00/0.86) are the same in
every copy.

Exact points from the unrounded rows, B12 → F4, total **−1.005**:

| Row | Points |
|---|---|
| R-SAF-4 | −0.269 |
| R-AI-1 | −0.390 |
| R-AI-4 | −0.096 |
| R-AI-5 | −0.096 |
| R-AI-6 | −0.072 |
| R-AI-7 | −0.036 |
| R-AI-8 | −0.048 |

- Worker share: −0.119. Fixer share: −0.886 (F1 −0.150, F2 −0.245, F3 −0.492).
- R-AI-1 grade 0.4375 → 0.3056.
- Read-set grade: 0.4359 → 0.4487 (W13) → 0.4359 (F1) → 0.4250 (F2, 40 entries) → 0.4062 (F3/F4). The model grade is 0.2667, so sim evidence goes 0.3513 → 0.3577 → 0.3365.

On the moving HEAD, which carries other cycle-4 grader and simulator lanes:

| HEAD | Rev 1.2 files | Worker files | Fixer files |
|---|---|---|---|
| 8803d49 | 62.3 / 87.2, R-AI-1 583 1.00/0.55 | 62.2 / 86.1 | **61.2 / 85.9**, R-AI-1 664 0.95/0.28, `latency.fast.*` grade 0.554 → 0.278 |
| 6e0486d (final rerun) | 62.3 / 87.2 / 52.0% (10/46), R-AI-1 583 1.00/0.55, R-AI-4..8 evidence 0.36 | 62.2 / 86.1 / 54.2%, R-SAF-4 no 0.00/0.50, evidence 0.37 | **61.2 / 85.9 / 52.5%**, R-AI-1 **664 0.95/0.28**, R-AI-4..8 evidence 0.35 |

On 6e0486d the simulated values (R-AI-4..8: 0.721 / 0.588 / 1.25 / 3.73 / 0.609) are the same in all three copies.
They differ from the 1eccb8a values because other cycle-4 lanes changed the simulator model and grader, not because
of this item. Against the HEAD rev 1.2 copy, rev 1.3 with the fixer pass is −1.1 score and −1.3 claimed.

Egress (unscored, P6), `python3 -m assistant.sim.egress --runs 100 --also-offsite zone` on F4:

| Case | Recall / before-commit / protected | FA/h | Asks/h |
|---|---|---|---|
| As designed | 0.813 / 0.707 / 0.728 | – | – |
| Egress off | 0.672 / 0.548 / 0.591 | 0.59 | 4.81 |
| Zone also off-site | 0.646 / 0.523 / 0.567 | 0.11 | 4.77 |

### Acceptance (item spec)

| Criterion | Status |
|---|---|
| P12 wording | met (I V26) |
| `safety.retained` route (b), derived false naming Q4 | met |
| New crop leaf with {v, src}; R-AI-1 recomputed in §2a and §9; honest miss kept | met: now an actual miss, 664 ms |
| TELESIN kept, search recorded | met |
| `step.delay_s` derived src naming data/URL inputs; zone.recall / max_jump / well_evidence_frac carry their reasons | met |
| audio.* names Vosk; zone-check site stated | met |
| Frozen lines and sections unchanged | met |
| calc.sources 0 errors; worst case $984.27 ≤ $1,000 | met |
| pytest | met for this item's files: the final working-tree run has 1407 passed and 1 transient failure in bench/ (not owned; it passes when rerun) |
| Snapshot per point | met: S1-S6 from the worker, F1-F4 from the fixer |

## Issues left

1. **R-AI-1 misses at 664 ms on an ASSUMED detect time.** Run M5 on the Pi 5 with the resident ncnn process: time cue still → DB boxes on the 768 x 768 window (115 px below centre), including the shared-memory hand-off and `img.copyTo`, over 200 real labels. Record boxes per window. Repeat with `max_side_len` 640 and check its CER against fp16 960. Acceptance: a MEASURED record replaces `latency.fast.ocr_detect` and `crop_localise`, and R-AI-1 is recomputed from it; or the M5 data shows ≥ 600 ms and a design change (window size or max_side_len) is snapshot-scored.
2. **`data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch` (not owned) still sums with detect 183 ms and crop 0.** Its owner should restate the branch sums at 264 ms or add a note that the README figure's input size is unstated. Acceptance: that record's branch sums match design.md §2a's table (664 / 614 + i/2 / 614 / 624 / 531), or carry the caveat. calc.sources reports 0 errors.
3. **Five read-set leaves have no measured basis.** `zone.recall`, `zone.fp_per_min`, `max_jump` and `well_evidence_frac` are ASSUMED (grade 0). `step.delay_s` is derived 0.5 and carries the Subdialog-context caveat. Run M25 from bench logs (step completion-to-report delay at the 5 s poll with one image per call, zone recall and false triggers on 1000 x 563 frames). Acceptance: each leaf has a MEASURED or a sourced src that calc.sources grades > 0, and the snapshot reports the R-AI-4..8 evidence change.
4. **Egress report counts zone and voice as on-site.** Its rule reads only `latency.vlm.*` and `audio.*` leaves citing data/software-platforms.yaml, but design.md §2a puts zone in the cloud and Vosk on the Pi. Acceptance: (sim owner) an `ai.channels.zone.path` key routes zone timing like step, and with `path: vlm` the LoFi egress output lists zone among off-site channels. (Data owner) the Vosk record is in, or is accepted from, data/software-platforms.yaml, so egress shows "voice is on-site: its audio.* leaves cite ...".
5. **Retention route (a) remains unverified.** Bollé Override OTG 40054 cord, fit and mass are search extracts. Acceptance: a data record read on a host the user allows, BOM line 9 replaced in place with worst case ≤ $1,000, `safety.z87` repointed, `safety.retained` true and not ASSUMED after M12/M23 pass, and calc.sources reports 0 errors.

## Follow-ups

- F1 (cycle 5, data owner): move or copy `vosk-model-small-en-us-0-15` into data/software-platforms.yaml, or change P6 rule 2 (see issue 4).
- F2 (cycle 5, sim owner): route zone by `ai.channels.zone.path` (see issue 4). Then rerun the LoFi snapshot, because zone timing changes from fast (664 ms) to vlm.
- F3 (M5 bench, LoFi build): see issue 1. Include fp16-vs-FP32 numerics on the bench/PPOCR.md S1 set.
- F4 (rev 1.4): retention route (a), if the hosts are allowed (see issue 5).
- F5 (M25): see issue 3.
- F6 (later LoFi item): optionally list the 13 kit tools as bom.csv `kind: tool` lines (appended, keeping the line order) so the scorecard's tools figure matches §6. Acceptance: R-BUD-1 still prints the $952.44 parts total and "tools (not in budget)" prints $1,563.93.
- F7 (scout): search for a published source on how far ahead a step recogniser may jump (`max_jump`) and the share of well evidence needed (`well_evidence_frac`), outside code and the CaptainCook4D replay. Acceptance: a data record cited by the leaf, or the "not found" result recorded with the queries used.
- F8 (g2-display-path owner): see issue 2.

## Open questions

1. Which detect scaling should be the central estimate until M5: 264 ms (scaled from the system example WillekePass, R-AI-1 664 ms) or 538 ms (scaled from the det example 11.jpg, R-AI-1 938 ms)? The fixer took the lower end. Both are ASSUMED, so the grade is the same, but the credit differs (0.95 against 0.76).
2. `step.delay_s`: should the read-set credit use the median proprietary model (GPT-5.1, 4.07 s, the worker's choice, matching the fp_per_min record's convention) or Gemini's 3.95 s? It does not move a scored value in this design. Given the Subdialog-context caveat, should it stay derived 0.5 or drop to ASSUMED?
3. Hosts: www.fishersci.com (ENOTFOUND for the red team) and the MCR, Arbill and retailer hosts in design.md open question 14 block route (a) and the OG110AF maker-page read. Will the user allow any of them?
4. Is shared memory the right interface for the resident detector (ASSUMED), or should the build use a Python binding of RunDetModel/RunRecModel? M5 should time whichever is chosen.
