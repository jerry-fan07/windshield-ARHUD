# Cycle 1 item perception-channel-records: Channel-quality records: published egocentric detection, voice-compliance and connected-tool results mapped onto ai.channels parameters for both tracks

- **Role:** researcher (backlog B-12). Fixer pass on 2026-12-04, after three red-team lenses (sources, engineering, integrity).
- **Fixer web searches:** none. Primary pages were re-read with curl from arxiv.org, raw.githubusercontent.com, the PMC OAI API and www.norbar.com.

## Summary

The worker built `data/perception-channels.yaml` and `research/perception-channels.md`. The red team confirmed 27 of 32 claims against their primary pages. The fixer re-checked every refuted claim and every problem and found all the substantive ones correct. Four were optimistic mappings under simulator keys, and the fixer changed them:

- **count.fp** 0.24 → **1.0**. The engine alerts on any count that differs from the expected one, and a VLM always answers.
- **detail.fp** 0.08 → **0.30**, the median of the five commercial MLLMs in MMAD. The worker had picked the most favourable model.
- **well.sigma_mm** for the fiducial route 2.4 → **2.84**. The published error is per event, and the simulator draws its frames independently.
- **HoloLens 2 "asr_ok 0.79"** → **not published**. The 0.79 is a consensus index (Eq. 9), not a recognition rate; read as a two-way split it implies about 0.88.

The fixer also made four corrections that were not value changes:

- `zone.recall` (0.997, fixed overhead cameras) is now null: no head-worn zone detector publishes a recall.
- `p_link_connected` 1.0 is deleted. It let HiFi's ASSUMED tool.p 0.99 pass the linter.
- The PPV check is redone at the program's own 20.8 steps/h: PPV 0.053, and a spoken alarm needs fp ≤ 0.0019/min.
- The "Gemini Live 1024-px cap" is now described as what it is, a client-side downscale in Google's sample code. A new record `chan-count-vlm-crop` holds the crop threshold of 19 px.

Rerun on today's working tree, the corrected values give:
- **HiFi:** 3.0 false alarms per hour with a fiducial and well alerts on, against a 1.0/h target.
- **LoFi:** 0.95/h with crops and 1.81/h with whole frames, against a 2.0/h target.

The rerun also found a simulator flaw: a higher step fp_per_min raises before-commit catch. Separately, the count.fp correction breaks one citation in the concurrently written `designs/lofi/params.yaml`; the integrator must route it to the LoFi owner (Issues left 1).

## Files

| File | Change |
|---|---|
| `data/perception-channels.yaml` | 23 records (+1 `chan-count-vlm-crop`). Changed simulator-key values, new context keys, notes and header (see Fixes made). Validated on a scratch copy, then copied into place |
| `research/perception-channels.md` | Summary, F1-F8, F10, summary table, Implications, Open questions 13-15 and Sources 45-46 revised. F2 and F3 headings kept unchanged, because `designs/lofi/params.yaml` links to their anchors |
| `cycles/c001/perception-channel-records.md` | this report |

No other file was changed. The what-if script is in scratch (`/tmp/claude-0/s/889169790501/scratchpad/fixwhatif/whatif2.py`), not in the repo.

## Claims

S = sources lens, E = engineering lens, I = integrity lens. C = confirmed, R = refuted, U = unverifiable, n/c = not checked.

| # | Claim (worker) | Source | S | E | I | Fixer check and fix |
|---|---|---|---|---|---|---|
| 1 | IndustReal B3: POS 0.797, F1 0.883, delay 22.4 s; error runs 0.731 / 0.816 / 20.4 s | arXiv 2310.17323v1 p. 8 Table 4 | C | C | C | Re-read Eqs. 5-7 p. 4: a step reported before completion is a false positive. Added `psr_delay_s` 22.4 / 20.4 (tag null) and a timing caveat to both PSR records |
| 2 | 724 completions in 5.8 h (2.08 steps/min); 35 of 84 videos with errors | same, p. 7, p. 3 | C | C | C | none |
| 3 | PSR mapping: recall 0.883, fp_per_min 0.24 at P = R; range 0.79-1.0 / 0-0.55; 0.117 per step; 0.041/min at 0.346 steps/min | derived from 2310.17323v1 | C | C, timing caveat | C | Timing caveat added (notes; F1 sim-use; F1 HiFi range; summary table) |
| 4 | STORM-PSR F1 0.901, delay 15.5 s, 75.1 fps A100; re-reports B3 as 0.891 / 21.0 (CONFLICT) | arXiv 2510.12385v1 p. 14 | C | C | C | Timing caveat added to notes |
| 5 | BaGLM R@1 43.3 / 57.4 / 59.8; 2.1 s per segment on H100 | arXiv 2510.16989v1 p. 8, p. 18 | C | C | C | F1 LoFi range rewritten: 0.43 egocentric zero-shot, 0.57-0.60 third-person |
| 6 | Pro2Assist Step-Acc 82.2% unseen, 93.6% curated; 4.51 s on Jetson Orin | arXiv 2605.04227 | C | C | C | F1: marked as a self-hosted fine-tuned path, not LoFi's |
| 7 | Vid2Coach per-frame accuracy 0.53/0.60/1.00 narrow, 0.73/0.80/1.00 wide | arXiv 2506.00717v2 p. 10 | C | C | C | none |
| 8 | PROVIA at 0.1 FA/min: CC4D 0.154, IndustReal 0.098 (Causal-TCN 0.255), HoloAssist 0.034; controls 0.090-0.294 | arXiv 2609.20638 p. 8 Table IV | C, overstated | C | C | Re-read Table IV. Notes now say: on IndustReal the time control (0.294) beats the best video row (0.255); on CC4D PROVIA beats the controls by 1.5x |
| 9 | PPV check: LoFi 0.1/min at 60 steps/h gives PPV 0.14 | derived, `stat-ppv-low-base-rate-alerts` | C | **R** (wrong step rate) | C | Recomputed at the program's 20.8 steps/h: 0.289 per step, PPV **0.053**; spoken-alarm threshold **0.0019/min (0.11/h)**. Both rates stated in F2 |
| 10 | Quest 2 fingertip error 7.9 / 13 / 11 mm; sigma 4.9 / 6.9 | PMC10830632 | C, arithmetic slip | C | C | p_ok / p_wrong at 4.9 corrected to 0.37 / 0.32. Per-event caveat added: the independent-frame model is conservative above about 4.3 mm |
| 11 | HOT3D MKPE 10.9 / 15.4 mm; sigma 6.8 / 9.7 | arXiv 2411.19167v2 p. 6 | C | C | C | Per-event caveat added |
| 12 | HoloLens 2 touch error 14.54 mm, sigma 9.1; CONFLICT with Bertolasi and Manzone | arXiv 2109.10607 | C | C | C | Per-event caveat added |
| 13 | STTAR tip-to-target 2.32 / 3.25 / 3.64 mm; sigma 2.4 as an upper bound | arXiv 2208.08880 p. 11 | C, hardware gap | C, per-event; hardware | C | `sigma_mm` set to the **2.84** simulator equivalent and `sigma_mm_per_event` 2.4 added. Hardware needs recorded (AHAT-class IR camera, markers, IEC 62471; none in the HiFi BOM); setup re-read on p. 3 |
| 14 | Simulator well model: sigma 2.4 → 0.962 / 0.019; sigma 7 → 0.134 / 0.433 | derived, perception.py | C | C, independence | C | Recomputed. F3 now has a per-event section (2.4 mm per event → 0.88 / 0.059) |
| 15 | MediaPipe returns no keypoints on gloved hands; EgoHands detector 11.8 mAP, fine-tuned 75.4 | PMC11435464; arXiv 2012.06948 | C | C | C | none |
| 16 | Fixed Kinect hand-in-zone: sensitivity 99.7%, PPV 98.7%; 0.32/min (0.34, CONFLICT) | PMC4757761 | C | C | C | `recall` made null (not published for head-worn); notes say sensitivity is an upper bound, not a value. F4 ranges tagged ASSUMED |
| 17 | SODA-D / AI-TOD-v2 AP by size; threshold about 14 px at input | arXiv 2207.14096; 2206.13996 | C | C | C | `chan-count-detector-640.min_px` src rewritten in `derived: ... from <URL>` form; `min_px_4656_sensor` 102 added for the working-tree IMX519 |
| 18 | LoFi VLM min_px 87 = 19.3 × 4608/1024 at the "Gemini Live frame cap" | HoloCount; `software-platforms.yaml` | **U** | **R** | **R** | Re-read cookbook line 223: `img.thumbnail([1024, 1024])` is client code. Record renamed ("downscaled client-side"), src and notes rewritten. 87 is now a scenario value and an upper bound for Gemini-3-class models; Claude Opus 4.8 / Sonnet 4.6 ratios added. New record `chan-count-vlm-crop` (min_px 19) |
| 19 | HoloCount small 73.3 (95.1 "normal"), 39.6 (84.1); null-target 55.2 | arXiv 2607.06420 p. 9 | C, label | C | C | Re-read Table 3: 95.1 / 84.1 are the Atom. (atomic counting) column. Relabelled in the record and in F5 |
| 20 | CountQA Gemini 2.5 Pro 60.28 / 39.33 / 27.60 | arXiv 2508.06585 p. 22 | C | C | C | none |
| 21 | count.fp 0.24 = off-by-one share of wrong answers | arXiv 2412.00686 p. 23 | **R** | **R** | C (wrong quantity) | engine.py count branch confirmed: it alerts on any n ≠ expected. `fp` set to **1.0** (UNVERIFIED, derived). Context keys added: `offbyone_share_of_wrong_gpt4o_voc` 0.24, `wrong_share_small_gemini25pro` 0.604, `wrong_share_small_gemini31pro` 0.267; `fp_with_abstention` null (not published) |
| 22 | MMAD false-reject: Gemini-1.5-pro 0.08, Claude-3.5 0.11, GPT-4o 0.30, expert 0.038 | arXiv 2410.09453 p. 18 Table 8 | C | C, omissions | C, omissions | Re-read Table 8: Gemini-1.5-flash 58.58 / 78.63 → 0.61; GPT-4o-mini 64.33 / 65.47 → 0.37. `fp` set to the **median 0.30**; per-model keys kept |
| 23 | HANNDI clean holes 7.4% called debris | PMC12473337 Table 1 | C | C | C | none |
| 24 | WHO audio audit 74% (vs 96.8% self-report); sections 89 / 81 / 39%; voice.compliance 0.74 | PMC6727909 | C, wording | C, fidelity | C | Re-read Methods via OAI: 0/1/2 points per question, plus timeout and noise points. src and notes reworded as a fidelity score. `self_reported_pct` tagged CONFLICT (abstract 97.6%) |
| 25 | BCMA UK 95% of 255 doses; Dutch workarounds 66% | PMC7560167; PMC7646849 | C | C | C | none |
| 26 | HoloLens 2 speech agreement 79.12% / 80.97% read as asr_ok 0.79 | arXiv 2207.09554 p. 12 | **R** | **R** | C (misread) | Re-read Eq. 9: A_r = Σ(\|P_i\|/\|P_r\|)², a consensus index. New keys: `agreement_rate_*` (tag null), `asr_ok_in_spec` null (not published), `asr_ok_binary_reading` 0.88 (UNVERIFIED). Effective voice channel 0.58 → about 0.65. The analyst follow-up to set 0.79 is **withdrawn** |
| 27 | BLE connected mode 0% loss; advertising about 16% once | arXiv 2604.07188v2; PMC5336115 | C | C | C | `p_link_connected` deleted (integrity problem, see Fixes made) |
| 28 | What-if: HiFi 0.11 → 1.30 → 20.25 FA/h; LoFi before-commit 0.75 → 0.67 | private sim | C (reproduced) | C, optimistic inputs | C (LoFi moved) | Full rerun on today's tree with the corrected values (F10 table; Checks below) |
| 29 | Claude high-res tier 2,576 px; LoFi min_px about 35 | platform.claude.com vision | C | C | C | none |
| 30 | YOLO26s APS 27.9 at 640, 35.9 at 1280 | arXiv 2606.03748 p. 12 | C | n/c | n/c | none |
| 31 | AVSCNet missing cotter pin AP 0.714, AR 0.862 | arXiv 2001.06236v1 | C | n/c | n/c | none |
| 32 | Norbar NorTronic handbook URL (E; host needed) | www.norbar.com | **R** | n/c | n/c | curl re-check: 302 → /uk_en/… → **404**; host reachable. Source 45, open question 14 and the tool notes corrected |

## Rule changes

None. No requirement, weight or `assistant/sim/model.yaml` constant was changed. The worker's suggestion that the analyst replace `model.yaml` asr_ok_in_spec 0.97 with 0.79 is **withdrawn**, because the 0.79 is a consensus index, not a recognition rate (claim 26).

## Fixes made

`data/perception-channels.yaml`:
1. Header: the definitions of `sigma_mm` (independent frames vs per-event error), `min_px` (a lower bound for detail) and `fp` (count: any wrong count alerts) are corrected. The sentence describing a workaround of the "recall" heuristic is replaced with an honest statement of the re-read and the column names, and a warning that `calc/sources.py` does not check key names.
2. `chan-step-ondevice-psr` / `-errorruns`: `psr_delay_s` 22.4 / 20.4 s added (tag null, Table 4), plus the timing caveat (Eq. 5; path `fast` credits detections 15-25 s early). `chan-step-ondevice-stormpsr`: timing caveat added.
3. `stat-video-mistake-alarm-fa-budget`: "video adds almost nothing" corrected for CaptainCook4D (1.5x the controls) and IndustReal (time control 0.294 > best video 0.255). Table IV's column name stated.
4. `chan-well-handpose-quest2`: p_ok / p_wrong at sigma 4.9 corrected to 0.37 / 0.32. Per-event caveat added: the stored sigma is conservative for false alarms above about 4.3 mm. The same caveat is in `-hot3d` and `-hololens2`.
5. `chan-well-marker-tool`: `sigma_mm` 2.4 → **2.84**, the simulator-equivalent value that reproduces the per-event p_wrong of 0.059. `sigma_mm_per_event` 2.4 added. Notes cover the per-event model, the 1.6-mm target, the hardware needed (AHAT-class IR camera, retro-reflective markers, tip calibration, IEC 62471 exempt illuminator, none of them in the HiFi BOM), the absence of an Orin NX real-time figure, and the unpublished accuracy of the RGB AprilTag route.
6. `chan-zone-fixed-depth`: `recall` 0.997 (derived) → **null, "not published"**. Notes: sensitivity and ppv are not values for a head-worn zone.recall.
7. `chan-count-detector-640`:
   - `min_px` src put in `derived: ... from <URL>` form;
   - `min_px_4656_sensor` 102 added;
   - the detail lower-bound statement added;
   - tiling cost corrected (35-48 tiles, 224-308 ms inference only, plus pre/post-processing);
   - plunger mixing (74.8) and labels (21.8) added to the HiFi feature list, with a note that the working-tree camera scales HiFi values by 1.235.
8. `chan-count-detector-tiled`: tiling cost corrected; the detail lower bound added; the record is limited to trained detectors (a VLM pipeline cites `chan-count-vlm-crop`).
9. `chan-count-vlm-1024`:
   - renamed to "downscaled client-side to 1024 px (as the Gemini Live cookbook sample does)";
   - `min_px` src rewritten (client-side thumbnail, not an API limit; Atom. label);
   - `fp` 0.24 → **1.0**; `fp_with_abstention` null; context keys `offbyone_share_of_wrong_gpt4o_voc` 0.24, `wrong_share_small_gemini25pro` 0.604, `wrong_share_small_gemini31pro` 0.267;
   - notes on model-dependent midpoints (Gemini-2.5-Pro and Claude Opus 4.8 0.47, Claude Sonnet 4.6 0.37, Gemini-3 0.77-0.80);
   - the unverified token-budget extract attributed to the reviewer;
   - feature list corrected: oil cap and plunger mixing resolve at 87 px; cotter pins, gaskets, wear pins, safety wire and labels do not;
   - Null.T. range corrected to about 2-45%.
10. New record `chan-count-vlm-crop`: `min_px` 19 and `fp` 1.0 (both UNVERIFIED, derived), with crop field-of-view and cost arithmetic (14.7°, about 155 mm at 600 mm). The id was checked unique across `data/`.
11. `chan-detail-mllm-1shot`: `fp` 0.08 → **0.30** (median of five commercial MLLMs); `fp_gemini15pro` 0.08, `fp_gemini15flash` 0.61 and `fp_gpt4o_mini` 0.37 added. The "LoFi VLM is Gemini Live" rationale is deleted. Notes say MMAD tested no current Gemini or Claude model.
12. `chan-voice-checklist-audit`: compliance src reworded (a fidelity score, not a share of whole checklists). Scoring method in notes (0/1/2 points per question plus timeout and noise points; the share of items spoken is not published). `self_reported_pct` tagged CONFLICT.
13. `stat-hololens2-speech-command-agreement`: name and keys changed as in claim 26. Notes cover the working-tree model.yaml source (Rhino 97.6%, a grammar-constrained engine) and the effective channel of about 0.65.
14. `chan-tool-ble`: `p_link_connected` deleted. It let `check('#chan-tool-ble.p_link_connected', 0.99)` grade 0.5 for an ASSUMED tool.p. Notes now say no spec backs tool.p; gating is a mitigation, not evidence; the Norbar URL is a 404 and the host is reachable.

`research/perception-channels.md`:
- **Header and Summary.** Header notes the fixer pass and 23 records. Summary rewritten in 148 words.
- **F1.** Line numbers replaced by block names. The PSR timing caveat is added. The section now describes what spurious `step_seen` events do (they satisfy step-only checks, including WL-1 `seal` at `load`, and fire gates early) and gives the rerun showing the simulator rewards a higher step fp. LoFi range: 0.43 zero-shot egocentric, 0.57-0.60 third-person, 0.82 only fine-tuned and self-hosted.
- **F2.** PPV at 20.8 steps/h (0.053) and the spoken-alarm threshold 0.0019/min (0.11/h), with the 60 steps/h figures kept for comparison.
- **F3.**
  - New per-event error section.
  - HiFi fiducial bullet: 2.84 mm simulator-equivalent, the hardware it needs, and the unpublished accuracy of the RGB AprilTag route.
  - Rerun false-alarm numbers.
  - STTAR mapping line updated.
- **F4.** zone.recall marked not published; the ranges are tagged ASSUMED (judgement); "Current 0.5 is inside" / "0.85 at the top" replaced with "cannot be checked".
- **F5.**
  - Simulator use corrected: `fp` is any wrong count, and IN_VIEW comes from model.yaml.
  - Feature table: HEAD camera noted, plunger mixing added.
  - Evidence rows: HoloCount relabelled to Atom.; the Gemini row changed to a client-side downscale.
  - Mapping: model-dependent midpoints, 88/102 px, the tiling arithmetic and the crop field of view.
  - count.fp set to 1.0 without abstention, with the context values marked as context; recommended-range table rewritten.
- **F6.**
  - detail.min_px stated as a lower bound;
  - MMAD row adds GPT-4o-mini and Gemini-1.5-flash;
  - fp median 0.30; LoFi range 0.08-0.61.
- **F7.**
  - WHO row describes the fidelity score.
  - HoloLens 2 row describes the consensus index and the binary reading.
  - Effective voice channel about 0.65; recommendation rewritten; model.yaml source noted.
- **F8.** Block names; p_link_connected sentence replaced; Norbar 404 noted.
- **F10.** Rerun on today's tree. The method and the superseded worker numbers are stated; new table (8 rows); attribution corrected to top-10 sums; consequences rewritten.
- **Summary table, Implications (LoFi and HiFi), Open questions 13 (simulator), 14 (hosts) and new 15 (calc/), Sources 45 and 46** updated.

## Rejected review points

1. **Sources lens: store detail.fp as the range [0.08, 0.30].** Rejected in favour of the single median, 0.30. The linter treats a two-number list as a range, so a design could cite 0.08, the most favourable model, at the same grade. The proposed range also left out GPT-4o-mini (0.37) and Gemini-1.5-flash (0.61). The per-model keys remain for a design that names its model.
2. **Engineering lens: count.fp 0.70 (1 − GPT-4o exact accuracy). Integrity lens: count.fp 0.60 (1 − Gemini-2.5-Pro small-object accuracy).** Rejected as values for `fp`; both are kept as context keys. They are unconditional error rates, P(wrong). The simulator's `fp` is conditional on the unresolved branch: P(wrong) = (1 − p) × fp. For a VLM that answers every query, the simulator's split (correct = resolved) makes every unresolved answer wrong, so fp = 1.0. That is the sources lens's value, and the only one consistent with `perception.py` and `engine.py`.
3. **Engineering lens: keep `sigma_mm` 2.4 and add `sigma_mm_sim_equiv` 2.84.** Modified. The simulator key now holds 2.84 and the per-event value is `sigma_mm_per_event`. Designs cite the simulator key, so it must give the simulator the right wrong-well rate. Neither key is lost.
4. **Engineering lens: the Gemini-3-Flash midpoint is "near 15 px, about 68 sensor px", so the range is 68-87.** Not stored as a number. HoloCount publishes one small-object bin, so the 15 px has no published derivation. The note says the Gemini-3-class midpoint lies below 19.3 px and that 87 is an upper bound for those models.
5. **Engineering lens: rename `recall` to `recall_fixed_overhead_depth`.** Modified. The derived duplicate was removed instead, because the same value stays under `sensitivity` (tag null), and `recall` was set to null ("not published"). This achieves the intent without a second citable copy.
6. **Engineering lens: the WHO 74% is "≥ 0.74" of items spoken.** Softened. The fixer re-read the method: the score also adds a timeout-request point and a background-noise score (1-3), so the lower-bound reading is approximate, and the note says so.
7. **Engineering lens: "STTAR … AHAT active-IR depth camera plus grayscale stereo".** Partly rejected. The fixer's re-read of p. 3 confirms the AHAT camera (reflectivity images) and calibration of the left-front, right-front and RGB cameras, but not that grayscale stereo was used for marker tracking. The record says AHAT only.
8. **Integrity lens: PPV check "confirmed".** Overruled by the engineering lens's step-rate point. The arithmetic is right at 60 steps/h, but our procedures run at 20.8 steps/h. Both figures are now stated.
9. **Integrity lens: F10 fix "falls by about 0.06-0.08".** Superseded by a full rerun on today's tree; the new figure is 0.02 (crop vs whole frame, corrected fp).
10. **Engineering lens: HiFi FA 3.23/h at sigma 2.84.** Reproduced as 3.03/h on today's tree with the fixer's script, which merges overrides into the design's channel blocks. The difference comes from the tree and the script, not a disagreement on direction; 3.03 is reported.

## Checks

| Command | Result |
|---|---|
| `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/perception-channels.yaml` | OK (validated on a scratch copy first, then in place); 23 records |
| `grep -rn "id: chan-count-vlm-crop" data/` before adding | no hit, so the id is unique |
| `python3 -m calc.sources` | **1 source error, not in an owned file:** `designs/lofi/params.yaml ai.channels.count.fp: data/perception-channels.yaml#chan-count-vlm-1024.fp says 1.0, param says 0.24`. It is caused by the count.fp correction (see Issues left 1). `lint_data()` returns `[]`; 453 data records |
| `python3 -m pytest -q` | **53 passed** (no Python changed by this item) |
| Grade checks with `calc.sources.check` | `#chan-tool-ble.p_link_connected` at 0.99 → 0 (spec gone); `#chan-zone-fixed-depth.recall` → 0 (null); `#stat-hololens2-speech-command-agreement.asr_ok_in_spec` → 0 (null); `#chan-count-vlm-crop.min_px` 19 → 0.5; `#chan-detail-mllm-1shot.fp` 0.30 → 0.5; `#chan-well-marker-tool.sigma_mm` 2.84 → 0.5; `#chan-step-ondevice-psr.psr_delay_s` 22.4 → 1.0 |
| Private score check (`ARGLASSES_OUT=$(mktemp -d)`; `assistant.sim.run --tier lofi/hifi --runs 100`; `eval.score --quiet`), working tree | **LoFi 65.6** (claimed 94.8, evidence 47.8%), **HiFi 62.1** (claimed 95.9, evidence 42.1%). The same check on a scratch copy of the tree with the worker's original data file gives LoFi 65.7 (evidence 48.5%) and HiFi 62.1. The −0.1 is the LoFi count.fp leaf now grading 0 until the design is updated |
| Private what-if (fixer script `/tmp/claude-0/s/889169790501/scratchpad/fixwhatif/whatif2.py`; 150 runs per procedure, seed 7; recall / before-commit / FA/h / asks/h) | LoFi current 0.853 / 0.723 / 0.68 / 4.58. Crop with count fp 1.0 and detail fp 0.30: 0.858 / 0.722 / **0.95** / 4.54. Whole frame at 87 px with the same fp: 0.832 / 0.699 / **1.81** / 4.90. HiFi current 0.921 / 0.862 / 0.13 / 3.76. Tiled + fiducial at sigma 2.4: 0.923 / 0.837 / 1.35 / 3.66. At sigma 2.84: 0.919 / 0.835 / **3.03** / 3.76 (wrong-well 2.50/h). Same with `well_alerts` false: 0.904 / 0.809 / 0.56 / 3.99. 640 px + markerless at 102 px: 0.868 / 0.751 / **17.56** / 6.43 |
| Step fp sweep (LoFi, 300 runs per procedure, seed 7; fp_per_min 0 / 0.1 / 0.3) | recall 0.835 / 0.852 / 0.869; before-commit 0.699 / 0.728 / 0.754; asks/h 4.25 / 4.72 / 5.47; FA/h 0.66 / 0.67 / 0.63. The simulator rewards a higher step fp |
| Primary re-reads by the fixer | arXiv 2207.09554 p. 12 (Eq. 9); 2410.09453 p. 18 (Table 8, all rows); 2607.06420 pp. 9-10 (Table 3, all rows); 2609.20638 p. 8 (Table IV); 2310.17323v1 p. 4 (Eqs. 5-7); 2208.08880 p. 3 (setup); PMC6727909 Methods via OAI (scoring); raw.githubusercontent.com cookbook `Get_started_LiveAPI.py` line 223; Norbar URL (302 → 404) |
| `git status` | Only `data/perception-channels.yaml`, `research/perception-channels.md` and this report are this item's; no stray files |

## Issues left

1. **The LoFi count.fp citation is now broken (integrator: route to designer-lofi).**
   - `designs/lofi/params.yaml` `ai.channels.count.fp` cites `#chan-count-vlm-1024.fp` at 0.24; the record now holds 1.0.
   - Fix: set count.fp 1.0 citing `data/perception-channels.yaml#chan-count-vlm-crop.fp`, or keep a lower value tagged ASSUMED with a named abstention rule and a bench measurement (M-number).
   - Also cite `#chan-count-vlm-crop.min_px` for count and detail min_px 19 instead of the derived note.
   - Acceptance: `python3 -m calc.sources` reports 0 errors; the private sim reports FA/h (expected about 0.95 with crops).
2. **The simulator rewards a noisier step recogniser (engineer, `assistant/`).**
   - Raising step.fp_per_min from 0 to 0.3 raises LoFi before-commit from 0.70 to 0.75 and recall from 0.84 to 0.87. A spurious `step_seen` satisfies a `step` check (WL-1 `seal`) and fires gates early at no cost.
   - Acceptance: a test where raising fp_per_min (all else fixed) does not raise before-commit or recall, or where a documented cost appears in R-AI-7 or R-AI-6; the red team reviews the rule change.
3. **The step-channel latency cannot be expressed (engineer).**
   - Published PSR reports steps 15-22 s after completion (`psr_delay_s`), but the simulator emits at 30-90% of the step plus path latency.
   - Acceptance: `perception.py` takes a step-channel latency or emit-after-completion parameter, a design citing PSR recall sets it from `#chan-step-ondevice-psr.psr_delay_s`, and pytest is green.
4. **The well channel has no per-event bias (engineer).**
   - Acceptance: `perception.py` models a per-dispense bias component; a design can cite `#chan-well-marker-tool.sigma_mm_per_event` directly; a test shows that p_wrong at 2.4 mm per event is 0.059.
5. **The calc/ linter does not check key names, and its "recall" rule misfires (analyst / calc owner).**
   - Any value can back any leaf at full grade; for example `#chan-zone-fixed-depth.sensitivity` 0.997 (tag null) could back zone.recall.
   - Acceptance: citing a spec whose key differs from the leaf's key (without a declared alias) grades at most 0 or errors; the "recall" rule ignores metric names that follow a table reference; `calc/test_grading.py` covers both.
6. **HiFi well alerts (designer-hifi).**
   - With evidence, `well_alerts` true gives about 3.0 FA/h (target 1.0).
   - Acceptance: either `well_alerts` false (a before-commit cost of about 0.03), or BOM lines for an AHAT-class IR camera, illuminator and marker mounts with an IEC 62471 exempt-group check, citing `#chan-well-marker-tool.sigma_mm`, and a private sim with FA/h ≤ 1.0.
7. **HiFi count and detail thresholds (designer-hifi).**
   - The working-tree IMX519 at 640-px input means min_px 102; tiling costs 224-308 ms of inference per frame.
   - Acceptance: design.md states the pipeline (tiles or a gaze crop); count.min_px cites `#chan-count-detector-tiled.min_px` or `#chan-count-detector-640.min_px_4656_sensor`; detail.min_px is stated as at least that value; the latency budget includes tiling.
8. **asr_ok engine class (analyst).**
   - model.yaml's 0.97 (Rhino, grammar-constrained) does not apply to a HoloLens 2-class built-in recogniser or an unchosen phone ASR (LoFi).
   - Acceptance: the model.yaml note names the engine class it assumes, and a design whose recogniser differs states its own asr value with a source or ASSUMED.
9. **Bench measurements (builder).** Open questions 1-12 of the note: step false detections, well sigma per event, zone, count.fp with abstention, detail.fp, voice compliance, asr_ok, tool.p.
   - Acceptance: MEASURED logs under `bench/results` that designs can cite.

## Follow-ups

- **designer-lofi:** Issues left 1. Also update the step.recall note: 0.433 is right for zero-shot; the 0.82 fine-tuned figure is not a LoFi path.
- **designer-hifi:** Issues left 6 and 7. Cite `#chan-step-ondevice-psr.recall` and state the step rate behind fp_per_min (0.04 at 0.346 steps/min, `fp_per_min_program_rate`). Cite `#chan-detail-trained-cnn.fp` 0.074 for detail.fp.
- **engineer:** Issues left 2, 3 and 4, and open question 13 (N-dependent counts, VLM always-answer, detail hit rate).
- **analyst / calc owner:** Issues left 5 and 8.
- **Withdrawn:** the worker's analyst follow-up to set asr_ok_in_spec to 0.79 (claim 26).
- **Corrected:** the worker's designer-lofi follow-up should cite `#chan-count-vlm-crop.min_px`, not `#chan-count-detector-tiled`, which is a trained-detector threshold.

## Open questions

- PSR precision and recall split, and VLM step false detections per minute (note OQ 1-2).
- Per-event pipette-tip-over-well error with gloves, for hand pose, tip detection and fiducials (OQ 4-5), including the RGB AprilTag route the working-tree HiFi uses.
- Egocentric zone recall and false triggers (OQ 6).
- count.fp under an abstention or agreement rule, and at an expected-0 gate (OQ 8); the VLM threshold for the model LoFi actually uses (Claude Haiku 5.5 is not in HoloCount).
- Hosts:
  - aistudio.google.com: Gemini internal frame resolution; ai.google.dev now redirects there.
  - www.sartorius.com: refuses curl.
  - www.norbar.com: reachable, but the current NorTronic handbook URL is unknown (the old one returns 404).
  - mdpi.com: Bertolasi full text.
  - learn.microsoft.com: HoloLens 2 glove guidance.
