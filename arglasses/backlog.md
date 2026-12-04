# Backlog

Ranked by expected score gain per effort. The integrator re-ranks this file every cycle. Ids are stable; never reuse one.
Format: `B-<n>` | role | item | acceptance.

## Ready

| Id | Role | Item | Acceptance |
|---|---|---|---|
| B-1 | designer-lofi | Replace the LoFi rev0 placeholder with a researched design. Choose the display, camera, compute, power, audio and eye protection from `data/` records and research notes, and give every number in params.yaml a `{v, src}`. Write design.md with a block diagram, the build steps, the catches and the first measurements. | params.yaml has no bare numbers; the BOM total is ≤ $1,000 with a source on every line; the scorecard evidence for LoFi is ≥ 50% |
| B-2 | designer-hifi | The same for HiFi (≤ $10,000). It must state how world-locked registration is achieved and how near-focus (≤ 1 m virtual image) or the focus mismatch is handled. | as B-1, ≤ $10,000 |
| B-3 | analyst | Source the simulator's model constants in `assistant/sim/model.yaml` from the literature (OCR accuracy vs character pixel height, egocentric object-in-view rates, ASR command accuracy vs noise, label association errors), or design the measurement that would replace each one. | ≥ 5 constants carry a source; the rest name a specific measurement |
| B-4 | analyst | Audit `requirements/requirements.yaml` against `research/display-human-factors.md` and the domain notes. Replace ASSUMED targets with sourced ones and list each change under "Rule changes". | ≥ 8 targets carry a source |
| B-7 | researcher | Measurement plan: the bench and hangar experiments that would replace the largest ASSUMED constants, with the equipment, protocol, sample sizes and analysis. | `research/measurement-plan.md` |
| B-8 | builder | LoFi physical build kit: printable clip/mount CAD (parametric), a wiring diagram, a bring-up script for the camera + compute + display chain. | `build/lofi/` with CAD source, STL export instructions, a bring-up script that runs without the hardware (dry-run) |

| B-9 | analyst | Source `cue_prevention` in `assistant/sim/model.yaml`: the error reduction from just-in-time AR/HUD cues vs none (e.g. Tang et al. 2003 assembly study and later AR-guidance studies), mapped onto "a pre-cue before a risky step". | value carries a source; the mapping from the study's setting to ours is stated |
| B-10 | engineer | SOP → task-graph authoring: `assistant/authoring/` turns a written protocol or task card (text/PDF) into a draft procedure YAML with the Claude API (structured output), validates it with `procedure.validate`, and prints a review diff for a human to accept. Read the claude-api skill first. Test with a mocked client. Include one real public protocol converted end to end. | the module, a CLI, tests with a mocked client, one converted example procedure under `assistant/procedures/` marked as LLM-drafted + human-reviewed |
| B-11 | builder | LoFi live runtime (after B-1 picks the hardware): perception adapters (camera capture, OCR, 2D barcode, voice commands) and a display adapter for the chosen glasses, behind `assistant/perception/base.Source`, runnable on a laptop with a USB webcam for bench tests. | `build/lofi/runtime/` + a dry-run mode that replays a JSONL session through the display adapter |
| B-12 | analyst | Calibrate the step-recognition and detail/count channel qualities in both designs' `ai.channels` from published egocentric mistake-detection and action-recognition results (research/procedural-error-detection-ai.md), and state the mapping from benchmark metric to per-step recall/false-positive rate. | each channel value carries a source or a derived: line |
| B-13 | researcher | Pin down eye-protection integration: which display glasses fit under Z87.1 fit-over (OTG) glasses or have Z87.1-rated variants/inserts; splash goggles compatibility for wet labs. | `research/eye-protection-integration.md` + data records with dimensions |
| B-14 | engineer | Perception bench: `bench/` renders synthetic close-up frames of the procedures' targets (2 mm label text, reagent/part numbers, DataMatrix/QR/Code128 codes, torque-wrench digits) at controlled pixel heights, defocus and motion blur, and runs the real decoders (Tesseract 5 via subprocess, OpenCV QR and barcode detectors) on them. Output: accuracy vs pixels-per-character and vs pixels-per-module curves, a logistic fit, and the misread rate, saved as `bench/results/*.json` + plots. Run `tools/setup.sh` first. | curves for OCR and 2 codes; fitted `ocr_min_px`-equivalent and `ocr_logistic_width_px`, `barcode_min_ppm`, `misread_base` candidates with confidence intervals; tests for the renderer; a README that says what a synthetic bench does not capture (camera MTF, glare, curved tubes). Cite in model.yaml as `derived: bench/results/<file>.json (synthetic render bench)` |
| B-15 | analyst | After B-14: replace the OCR/barcode constants in `assistant/sim/model.yaml` with the bench fits, and add a camera-MTF/defocus term from the chosen LoFi/HiFi camera's datasheet so the bench's ideal-optics curve maps to the head camera. | the 4 constants carry `derived:` sources pointing at bench results; the mapping is written in model.yaml notes |
| B-16 | researcher | Re-verify the recalled ("M") values in `research/procedural-error-detection-ai.md` against the papers now that arxiv.org and openaccess.thecvf.com are reachable (EgoPER, AMNAR, PREGO/TI-PREGO, Differentiable Task Graph Learning, HoloAssist, CaptainCook4D, IndustReal, Ego-Exo4D, Wickens & Dixon 2007), and move the confirmed ones into data records. | every M value is either confirmed with a URL and page/table, corrected, or marked not found; new records in a new data file |
| B-17 | engineer | Alert precision model: add per-channel specificity to the simulator so false alarms follow base rates (2% per-step error rate needs ≥ 99.5% specificity for 3-in-4 precision; see research/procedural-error-detection-ai.md). Spoken alerts only on deterministic mismatches; vision-only evidence produces glance cues. | the sim reports alert precision per channel; a test shows a 0.95-specificity vision channel cannot raise spoken ALERTs |
| B-18 | researcher | Verification pass over the UNVERIFIED (recalled) values in `research/aviation-mx-domain.md`, `research/display-human-factors.md` and `research/wetlab-domain.md`, now that NTSB, eCFR, FAA, OSHA, EASA, CAA, ICAO, PMC, Journal of Vision and Crossref are reachable. Start with the values the designs and requirements use (Shibata comfort zone, Z87.1 impact velocities: goggle high-velocity 76.2 vs 68.6 m/s is a CONFLICT between wetlab-domain and aviation-mx-domain, IEC 62471 limits, ISO 7731, Graeber & Marx error mix, 21 CFR 11.10). | each checked value gets its URL and is untagged, corrected or marked not found; a short verification log in a new note `research/verification-cycle-N.md` |

## In progress (side lane, outside the cycle workflow; planners must not assign these files)

| Id | Owner | Files |
|---|---|---|
| B-14 | side-lane engineer agent | `bench/` |
| B-16, B-18 | `cycle/verify.workflow.js`, one run per note | `research/` and `data/` files of aviation-mx-domain, display-human-factors, wetlab-domain, procedural-error-detection-ai, software-platforms |
| research | sensing-compute-power researcher (finishing) | `research/sensing-compute-power.md`, `data/sensing-compute-power.yaml` |

## Done

| Id | Cycle | Item |
|---|---|---|
| B-5 | 0 | Pre-cue prevention overlay in the simulator (`sim_prevented`, `sim_protected`), requirement R-AI-8; effect size `cue_prevention` still ASSUMED |
| B-6 | 0 | Perception source interface, JSONL session record/replay, `python3 -m assistant.session` (replay and simulated export) |
| B-0 | 0 | Program machinery: requirements, calc, scorer, engine, simulator, 8 procedures, cycle workflow, bootstrap research |
