# Cycle 4 item hifi-rev2-1: HiFi rev 2.1, late-warp registration, GOGGLE-MARK and FM-15, IMX378 AF price, OCR mapping (fixer pass)

## Summary

The worker rebuilt R-DSP-7 for a late-warp chain with a constant-acceleration predictor. Its draft got 0.297° (a 0.003° pass). It also added GOGGLE-MARK and FM-15, priced the IMX378 AF from a search extract, stated the A100-to-Orin OCR mapping, and costed Plan O, an ARM-101 kit fallback.

Three red-team lenses reviewed the draft:
- sources: acceptance met, quality 4;
- engineering: acceptance not met, quality 3;
- integrity: acceptance not met, quality 3.

Their verdicts over the worker's 19 claims, plus 3 extra claims from the sources lens, total 47 confirmed, 4 refuted and 9 unverifiable.

The fixer checked every problem and accepted all but one: the sources lens's Monado line renumbering, which is wrong. The main changes:

1. **Pose term.** It now includes the lateral (roll) lever, so it goes from 0.205 to 0.210. R-DSP-7 becomes **0.301°**, a miss by 0.001° (credit 0.9993).
2. **ASSUMED tags (P15(e)).** `tracking.motion_to_photon_ms` and `latency.fast.ocr` are now tagged ASSUMED. Each describes an assumption without the word: the buffered frame and the J4012 meeting the warp lead in the first, the OCR scale 1.0 in the second. Their values are unchanged.
3. **Section 6 and build step 4.** They now state four conditions the budget depends on:
   - the warp must predict to each row's photon time;
   - Monado's stock predictor is constant-rate, so the budget needs a custom constant-acceleration predictor;
   - the pacer must be locked to vblank, and the warp must not miss vsync under GPU load;
   - emission duty and IMU transport are not in the budget.
4. **Plan O.** It is re-scored with the image at 3 m and with colour-sequential emission.

Private snapshots on HEAD b379848 (score / claimed / evidence):

| Run | Score | Claimed | Evidence |
|---|---:|---:|---:|
| Rev 2 | 58.8 | 87.7 | 49.2% |
| Rev 2 with the same assumptions labelled (like-for-like base) | 58.0 | 87.7 | 48.1% |
| Worker draft | 59.6 | 89.0 | 49.2% |
| **Rev 2.1 as fixed** | **58.1** | **89.0** | **47.2%** |

R-DSP-7 evidence falls from 0.50 to 0.25 and R-AI-1 evidence from 0.48 to 0.33.

## Files

Changed in this pass (all owned by the item):
- `designs/hifi/params.yaml`: `tracking.pose_err_deg` 0.210; `tracking.motion_to_photon_ms` src and tag (ASSUMED); `tracking.prediction_residual` note; `latency.fast.ocr` src and tag (ASSUMED); header comment.
- `data/hifi-rev2-1.yaml`:
  - Monado record: new specs (`display_time_rule`, `scanout_compensation_span`, `stock_pose_predictor`, `fake_pacer_vblank_sync`, `present_to_photon_ms_this_chain` ASSUMED).
  - ILLIXR record: missed-vsync note.
  - Display-chain record: `one_frame_buffer_kept` ASSUMED; ECX343E 120 Hz changed from CONFLICT to UNVERIFIED; the DMGTX §3.6 drive columns are named.
  - Registration-budget record: rewritten. Every derived spec names its inputs, a lateral-by-offset pose grid is added, and the sensitivity rows are complete.
  - OCR mapping record: keys renamed to `ocr_image_det_plus_line_rec_ms_orin_est_hp` / `_fp32`; `scale_used_in_design` ASSUMED; forum note corrected.
  - ARM-101 record: `virtual_image_m` 3 m and `illumination` added; `kit_input` uses the vendor's own words.
- `data/hifi-parts.yaml`: IMX378 / OAK-FFC 4P MIPI wording; LaValle note gains the red-team extract.
- `designs/hifi/design.md`:
  - intro;
  - section 1a (MIPI wording);
  - section 2 R-DSP-7 row;
  - section 5 kill fact d;
  - section 6 (rewritten);
  - section 8 (GOGGLE-MARK, P12 Downward-only);
  - section 10 step 4 and step 6;
  - section 11 FM-1, FM-3, FM-5;
  - section 12 catches 2, 15 and 18;
  - section 14 Q1 items 3 and 9;
  - section 18: What changed, R-DSP-7, OCR table, Before/after, Plan O, and the new "Cycle-4 fixer changes" subsection.
- `designs/hifi/bom.csv`: unchanged from the worker's draft ($8,618.90, 30 lines).
- `cycles/c004/hifi-rev2-1.md`: this report.

## Claims

Verdicts are listed as sources / engineering / integrity. C = confirmed, R = refuted, U = unverifiable, and "-" means the lens did not rate the claim.

| # | Claim (worker) | Source | Verdict S / E / I | Fix |
|---|---|---|---|---|
| 0 | Monado fake pacer lead = max(20%, 3.0 ms) = 3.33 ms at 60 Hz; real pacer 10-30% + 1.0 ms = 2.67-6.0 ms; fake pacer used without display timing | gitlab.freedesktop.org Monado `u_pacing_compositor_fake.c`, `u_pacing_compositor.c` | C / C / C | Line numbers kept (the sources lens's renumbering is rejected). Added the display-time rule, the scan-out compensation span, the stock predictor, vblank sync and present-to-photon (ASSUMED) specs. |
| 1 | ILLIXR Jetson AGX Xavier MTP: HP Sponza 13.5 ms, AR Demo 5.6 ms; LP 11.3-19.3 ms | arXiv 2004.04643v2 Table 10 | C / C / C | Missed-vsync note (Sponza std dev 10.7 ms) added. |
| 2 | No buffering, latency or scan-mode figure is published for the DM-ADTTR-019, the DMGTX or the board; one 16.67 ms frame is kept | DisplayModule datasheets | C / C / C | `one_frame_buffer_kept` tagged ASSUMED with what replaces it (quote Q1 item 3, FM-5). The DMGTX datasheet §3.6 "60Hz Drive" / "120Hz Drive" columns are named. |
| 3 | MTP 33.3 ms (5 + 3.33 + 8.33 + 16.67); 16.7 ms unbuffered; 50 ms with two buffered frames | derived (Basalt 200 Hz, Monado, DMGTX 60 Hz) | C / C / **R** | `tracking.motion_to_photon_ms` and its data spec tagged ASSUMED (P15(e)); value unchanged. Prediction target, vblank, missed vsync, emission duty and IMU transport caveats added. |
| 4 | Residual 0.144 = 0.0519 x (33.33/20)²; constant rate 0.221 | LaValle 2014 (UNVERIFIED) | U / C / U | The residual is named on the ASSUMED MTP, so it grades 0. Monado's stock predictor is constant-rate, so a custom predictor is needed (0.344° otherwise). LaValle note gains the red-team extract 1.46302 / 0.19395 / 0.07596. |
| 5 | pose_err_deg 0.200 / 0.201 / 0.205 at 0 / 50 / 100 mm off the plane; worst case 0.205 | TopoTag Tables 3-4 | C / C / C | Lateral lever added (engineering problem 4): worst case over 0-100 mm off and 0-100 mm lateral is **0.210** (grid in the registration-budget record). |
| 6 | R-DSP-7 0.297 (credit 1.00, evidence 0.50); break-even 33.7 / 27.4 ms | snapshot; derived | C / C / C | Now **0.301** (credit 0.9993, evidence 0.25); break-even 33.2 / 26.8 ms. |
| 7 | PP-OCRv5 mobile T4 det 10.67 (6.36) ms, rec 5.43 (1.46) ms; YOLO26s T4 2.5 ms | PaddleOCR docs; Ultralytics docs | C / C / C | "Per crop" replaced with "per benchmark image (detection) + one text line (recognition)"; keys renamed. |
| 8 | Orin NX / T4 ratio 2.564; R-AI-1 303 / 324 / 616 vs 413 ms | records | C / C / C | `latency.fast.ocr` and `scale_used_in_design` tagged ASSUMED (P15(e)); R-AI-1 evidence 0.48 → 0.33. |
| 9 | IMX378 AF $79.99 (UNVERIFIED extract); Newegg $117.99 high | search extract | C / U / U | None (already UNVERIFIED, grade 0.5). |
| 10 | Score 60.8 / 91.6 → 61.7 / 92.9; BOM $8,624 → $8,619; R-BUD-1 evidence 0.69 → 0.70 | snapshots on 1eccb8a | C / C / C | Restated on HEAD b379848 with a labelled rev 2 base (integrity problem 3); see Checks. |
| 11 | BOM nominal $8,618.90; conflicts-high $9,609.46; landed $9,267.90 | bom.csv, scorecard | C / C / C | None. |
| 12 | Build trigger off: (a) fails only on BOM line 2 (QUOTE / proxy) | CYCLE.md | C / C / C | None. |
| 13 | ARM-101 datasheet: 10.9 g, 15 mm eye relief, 8 mm pupil, 500-1500 nit, 60 fps, OVP921, power 0.74-1.40 W | DM-ARM-101 datasheet | C / C / C | `virtual_image_m` (3 m) and `illumination` (UNVERIFIED reading as colour-sequential) added. |
| 14 | DM-ARM-101-K $2,699; any USB-C DP Alt host drives it, plug-and-play | store JSON; product FAQ | C / C / C | `kit_input` and the section 18 chain sentence now use the vendor's wording ("should be able to drive", "designed to be plug-and-play"), which the integrity lens noted is softer. |
| 15 | Plan O: 59.7 / 89.4 / 47.4%; BOM $8,819; worst case $9,809.46; landed $9,482.96 | Plan O snapshot | C / U / C | Re-run on b379848: 56.2 / 85.5 / 47.2% (rolling) and **55.9 / 84.9 / 47.2%** (colour-sequential). |
| 16 | Plan O: R-DSP-6 0.28 D (image at infinity, 0.515 m), R-DSP-7 0.297, R-DSP-1 28.9, R-WER-1 330 | Plan O snapshot | **R** / C / C | Image at 3 m → 0.444 m, R-DSP-6 0.03 D (1.89 D without the lens). R-DSP-7 colour-sequential 0.387 (credit 0.91). |
| 17 | 15 W mode: 3.24 h runtime, VLM path 1,118-1,687 ms (ASSUMED model); not adopted | hifi-rev2-options records | C / C / C | None. |
| 18 | ECX343E 120 Hz (UNVERIFIED) conflicts with the DMGTX's 60 Hz; scan mode unpublished | framos extract | **R** / U / U | The DMGTX datasheet §3.6 has a "120Hz Drive" column, so it is not a conflict. Tag changed from CONFLICT to UNVERIFIED (corroborated); Q1 item 9 asks for the mode; 120 Hz sensitivity 0.266°. |
| 19 | (sources only) Forum report implies 75-85 ms per frame for PaddleOCR on an Orin NX | forum extract | **R** / - / - | Reread as multi-stream throughput, about 9-11 ms per frame in aggregate (8 streams); not a single-crop latency. Fixed in the data note, the params note and the section 18 table. |
| 20 | (sources only) Arducam B0414 $29.99; fit to the 4P unpublished | extract | U / - / - | None (not adopted). |
| 21 | (sources only) OAK-FFC 4P has two 4-lane ports A and D for colour cameras | Luxonis docs | U / - / - | Now quotes "two 2-lane MIPI and two 4-lane MIPI"; the sockets are not named; a silkscreen check is added at build step 4. |

## Rule changes

None.

## Fixes made

1. Engineering problem 1 / sources problem 1: prediction target.
   - Build step 4 predicts each row's pose to its photon time: present + 16.67 ms with ROLLING scan-out compensation, or 25 ms mid-frame without it.
   - New specs `display_time_rule` (fake pacer lines 199-203; offset 4.0 ms at line 41), `scanout_compensation_span` (`comp_renderer.c` lines 339-342) and `present_to_photon_ms_this_chain` [16.67, 25.0] (ASSUMED).
   - Section 6 rows: Monado default 4.0 ms offset gives 0.690° (no compensation) and 0.491° (ROLLING); predicting to present only gives 0.797°.
2. Engineering problem 2: stock predictor.
   - New spec `stock_pose_predictor`: `m_predict.c` line 46 compiles out angular acceleration as "way too noisy".
   - The residual note, build step 4 and catch 2 state that a custom constant-acceleration predictor is needed; constant rate gives 0.344°.
3. Engineering problem 3: vblank lock and GPU contention.
   - New spec `fake_pacer_vblank_sync`. Monado's fake pacer locks only through VK_EXT_display_control vblank events in direct mode.
   - Free-running adds a mean 8.33 ms (0.386°). A missed vsync repeats a frame (0.554°).
   - Build step 4 adds a vblank-locked pacer and a high-priority warp queue. FM-5 runs under the FM-20 load and logs missed vsyncs.
4. Engineering problem 4: lateral lever.
   - Pose grid (r 0/50/100 mm x L 0/50/100 mm); worst case 0.2096, used as **0.210**.
   - R-DSP-7 0.301 (0.300 unrounded), over by 0.001°.
   - A 50 mm layout rule would give 0.298°; it is listed but not claimed.
   - FM-3 adds lateral points (pass ≤ 0.210°).
5. Engineering problem 5 / integrity problem 6: named inputs. Every derived spec in the registration-budget record now names its inputs (params paths, data refs, URLs). `check()` grades only the six ASSUMED-tagged specs at 0.
6. Engineering problem 6 / integrity problem 2: OCR scale. `latency.fast.ocr` src begins "ASSUMED: FM-10 times OCR on the J4012; ...", tag ASSUMED; `scale_used_in_design` is ASSUMED. Value 130 ms is unchanged.
7. Integrity problem 1 / sources problem 7: MTP assumptions.
   - The `tracking.motion_to_photon_ms` src marks both assumptions "ASSUMED:" (the one buffered frame; the J4012 meeting the 3.33 ms lead), each with what replaces it. Tag ASSUMED.
   - `one_frame_buffer_kept` src "ASSUMED: one 16.67 ms frame ...", tag ASSUMED.
8. Integrity problem 3: section 18's before/after is restated on HEAD b379848 with four columns (rev 2, rev 2 labelled, worker, fixed).
9. Integrity problem 4 / sources problem 3 / engineering problem 10: Plan O R-DSP-7. Plan O is scored colour-sequential (MTP 41.7 ms, residual 0.226): R-DSP-7 0.387, credit 0.91. Risk 2 is rewritten (RGB PWM, field-sequential, colour break-up).
10. Integrity problem 5: section 8 GOGGLE-MARK and FM-1 use P12's Downward-only path. A non-pass read goes to STATE.md, and the next designer item sets `safety.z87.v` false or replaces the protector line.
11. Sources problem 2: Plan O virtual image.
    - 3 m per the datasheet ("Virtual screen 55 inch@ 3M"), new spec `virtual_image_m`.
    - Through the lens the image sits at 0.444 m, so R-DSP-6 is 0.03 D. Risk 1 without the lens: 1.89 D.
12. Sources problem 4: forum report reread as multi-stream throughput (about 9-11 ms aggregate per frame); the R-AI-1 row in the section 18 table becomes about 292-294 ms.
13. Sources problem 5: ECX343E 120 Hz.
    - The `dmgtx0068wuna_latency_scan_mode` spec names the §3.6 "60Hz Drive" / "120Hz Drive" columns.
    - `ecx343e_frame_rate_hz` tag changed from CONFLICT to UNVERIFIED (corroborated).
    - Q1 item 9 and a 120 Hz sensitivity row (0.266°) added.
14. Sources problem 6: IMX378 / OAK-FFC 4P wording in the data notes and section 1a; silkscreen check at build step 4.
15. Sources problem 8 / engineering problem 9: OCR "per crop" replaced by per benchmark image + one text line; keys renamed (no references outside the item's files).
16. Engineering problem 7: emission duty. Added to section 6 "What the budget leaves out" and to Q1 item 3; FM-5 logs duty.
17. Engineering problem 8: IMU transport. +1 ms gives 0.308°; a 400 Hz gyro gives 0.288° (option); the BNO086 limits are quoted from the DepthAI IMU docs (400 Hz stable); FM-5 logs transport.
18. Engineering problem 11: R-SNS-1 at the image centre. Catch 15 states 14.8 px at the centre by rectilinear geometry, against the scorer's 16.8 px average. The metric change is left as an analyst backlog item; calc/ and requirements/ are not owned.
19. Sources verdict 4 (optional): LaValle note gains the red-team extract 1.46302 / 0.19395 / 0.07596 deg. Also notes LaValle's 1 kHz IMU against this design's 200 Hz.
20. Integrity verdict 14: kit input stated in the vendor's own words.
21. Section 2 R-DSP-7 row, section 5 kill fact d, section 12 catch 2 and the intro: restated to 0.301° with the two ASSUMED terms. Kill fact d's grade column now reads pose and calibration 0.5, MTP and residual 0.

## Rejected review points

- **Sources verdict 0 fix: "real_pacer_margin_ms line 36 → 35; real_pacer_comp_time_fraction_pct line 37 → 36."** Wrong for the file as served on 2026-12-05 (`u_pacing_compositor.c` read with curl):
  - line 35 is the present-to-display offset define;
  - line 36 is `margin_ms` (default 1.0f);
  - line 37 is `comp_time_max_fraction_percent` (default 30).

  The record's lines 36 and 37 are right, so the src is unchanged.
- **Sources problem 1's single 25 ms offset (partly adopted, not rejected).** Engineering problem 1 gives a better rule for a rolling panel: offset 16.67 ms (the buffered frame) with Monado's ROLLING / TOP_TO_BOTTOM scan-out compensation, which spans begin to begin + scan-out (`comp_renderer.c` lines 339-342), so each row gets its own photon time. Build step 4 adopts that and keeps 25 ms (mid-frame) as the option without compensation. Both give the budgeted 33.3 ms horizon at mid-screen.

## Checks

| Command | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` | **0 source errors**; 1 warning, `assistant/sim/model.yaml inject_p`, which is not this item's file; 749 data records. |
| `yaml.safe_load` of `designs/hifi/params.yaml`, `data/hifi-parts.yaml`, `data/hifi-rev2-1.yaml`; csv read of `bom.csv` | ok; bom.csv has 31 rows (header + 30 lines). |
| `calc.sources.check()` on every spec src of `data/hifi-rev2-1.yaml` (scratch script) | 6 grade-0 specs, all ASSUMED on purpose: `present_to_photon_ms_this_chain`, `one_frame_buffer_kept`, `motion_to_photon_ms_late_warp`, `prediction_residual_constant_accel_33ms`, `registration_err_deg`, `scale_used_in_design`. No errors or warnings. |
| P12 chain of `safety.z87` | `params safety.z87` → `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87` (UNVERIFIED, Honeywell URL): no `MEASURED`, `measurements/` or `build/` token. `calc.metrics.z87_chain_hit(load_params('hifi'))` returns None on HEAD 0b53e03 (the newest commit, whose P12 regex now also matches paths after ':'). R-SAF-1 passes (1.00, evidence 0.50). `calc.sources` on 0b53e03 still reports 0 errors. |
| `python3 -m pytest -q` | 1 failed, 1396 passed, 1 skipped in 795.53 s. The failure is `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported` (`KeyError: 'w_quad'` at `bench/realtext.py:783`), in a file this item does not own; another lane is changing it, and `bench/results/realtext/realtext.json` is modified in the working tree. This item changed no Python. The earlier fixer run, on 8803d49 plus concurrent edits, had 2 failures and 13 errors in `build/lofi/tests`, all unowned; they are gone now. |

**Private snapshots.** Each is `git archive HEAD arglasses` (HEAD b379848) with overlays, run as `ARGLASSES_OUT=<scratch> python3 -m assistant.sim.run --tier hifi --runs 100 --seed 7 && python3 -m eval.score --quiet`. All exit 0. A final rescore of the files as delivered against the "rev 2.1" simulator output gives an identical scorecard (the last edits were text only).

Run overlays:
- **Rev 2:** d6d261f files, with `data/hifi-rev2-1.yaml` removed.
- **Rev 2 labelled:** the same, with P15(e) labels on the rev 2 MTP and OCR leaves.
- **Worker:** the worker's draft files.
- **Rev 2.1:** this item as fixed.
- **Plan O:** ARM-101 fallback params and BOM.
- **Plan O colour-seq.:** Plan O plus MTP 41.7 ms and residual 0.226.

| HiFi | Rev 2 | Rev 2 labelled | Worker | **Rev 2.1** | Plan O | Plan O colour-seq. |
|---|---:|---:|---:|---:|---:|---:|
| Score | 58.8 | 58.0 | 59.6 | **58.1** | 56.2 | 55.9 |
| Claimed | 87.7 | 87.7 | 89.0 | **89.0** | 85.5 | 84.9 |
| Evidence | 49.2% | 48.1% | 49.2% | **47.2%** | 47.2% | 47.2% |
| BOM | $8,624 | $8,624 | $8,619 | $8,619 | $8,819 | $8,819 |
| R-DSP-7 value / credit / evidence | 0.504 / 0.80 / 0.50 | 0.504 / 0.80 / 0.38 | 0.297 / 1.00 / 0.50 | **0.301 / 1.00 (0.9993) / 0.25** | 0.301 / 1.00 / 0.25 | 0.387 / 0.91 / 0.25 |
| R-DSP-7 rss row | pose 0.2, 46.7 ms x 0.31 | same | pose 0.205, 33.3 ms x 0.144 | pose 0.21, 33.3 ms x 0.144 | same | pose 0.21, 41.7 ms x 0.226 |
| R-AI-1 value / credit / evidence | 413 / 0.78 / 0.48 | 413 / 0.78 / 0.33 | 413 / 0.78 / 0.48 | **413 / 0.78 / 0.33** | same | same |
| R-BUD-1 evidence; landed | 0.69; $9,273.28 | 0.69; $9,273.28 | 0.70; $9,267.90 | **0.70; $9,267.90** | 0.74; $9,482.96 | 0.74; $9,482.96 |
| R-WER-2 | 2.34 (0.67) | 2.34 | 2.34 | 2.34 | 2.34 | 2.34 |
| R-DSP-1 / R-DSP-6 / R-WER-1 | 47.6 / 0.0505 / 358 | same | same | same | 28.9 (0.20) / 0.03 / 330 | same as Plan O |
| R-SNS-1 | 16.8 | 16.8 | 16.8 | 16.8 | 16.8 | 16.8 |

The same six runs on the earlier HEAD 8803d49 gave identical HiFi numbers; the scorer and simulator changes since then do not move HiFi.

**Acceptance (plan.json):**

| Acceptance item | Status |
|---|---|
| MTP and residual re-derived; derived srcs name their inputs; new records carry a URL or an UNVERIFIED extract | Met. Assumptions are now labelled ASSUMED. |
| Snapshot prints R-DSP-7 with its rss | Met. |
| Section 6 budget, sensitivities and pose at 0 / 50 / 100 mm with FM-3 / FM-5 | Met. Lateral points added. |
| GOGGLE-MARK with P12 wording; FM-15 | Met. |
| IMX378 line grade ≥ 0.5; R-SNS-1 ≥ 16 and R-SNS-2 kept | Met. R-SNS-1 16.8 by the scorer's average ppd; 14.8 at the centre is an analyst issue. |
| `latency.fast.ocr` mapping and effect stated | Met. |
| `calc.sources` 0 errors | Met. |
| pytest | Not met by the suite: one failure in an unowned file (`bench/tests/test_realtext.py`, another lane's work in progress). Nothing in this item's files fails, and the item changed no Python. |
| Before/after reported | Met. |
| BOM totals ≤ $10,000 with landed estimate and trigger status | Met: $8,618.90 / $9,609.46, landed $9,267.90, not triggered. |

## Issues left

1. **R-DSP-7 misses by 0.001° (0.301).**
   - Action: the designer decides whether to adopt the overlay layout rule (every overlay point within 50 mm laterally of a tag centre, pose 0.206, R-DSP-7 0.298) as a design constraint enforced by FM-3, or to keep the miss.
   - Acceptance: `tracking.pose_err_deg` cites `data/hifi-rev2-1.yaml#hifi-rev2-1-registration-budget.pose_err_deg_by_lateral_0_50_100mm_at_offset_0_50_100mm` at the 50 mm column; design.md section 10 and FM-3 state the rule and its check; the snapshot R-DSP-7 is ≤ 0.300.
2. **Driver-board quote (section 14 Q1, items 1-9).**
   - Action: send it. The answer replaces `one_frame_buffer_kept` (ASSUMED), the ECX343 scan mode, emission duty and the 120 Hz drive question.
   - Acceptance: a data record cites the quote; `tracking.motion_to_photon_ms` drops its buffered-frame ASSUMED term; R-DSP-7 evidence > 0.25.
3. **A custom constant-acceleration predictor in Monado's warp path** (the stock one is constant-rate).
   - Acceptance: FM-5 on the bench shows a residual ≤ 0.143 at the measured MTP, logged with predictor on and off.
4. **FM-5 measurement under the FM-20 load.** It should log the present-to-display offset, scan-out compensation, vblank lock, missed vsyncs, emission duty and IMU transport.
   - Acceptance: a MEASURED record backs `tracking.motion_to_photon_ms`, and MTP is ≤ 33.2 ms.
5. **R-SNS-1 metric (analyst; calc/ and requirements/ not owned).** label_px uses the average ppd (4056 px / 69° → 16.8 px). Rectilinear geometry at the image centre gives 14.8 px.
   - Acceptance: the analyst either changes `label_px` to the centre focal length, f = (res_h/2) / tan(hfov/2), and re-scores HiFi, or records in requirements.yaml why the average is the intended metric.
6. **OCR on an Orin-class Jetson.** `latency.fast.ocr` is ASSUMED (scale 1.0).
   - Acceptance: a sourced Orin-class PP-OCR latency on a readable host, or FM-10 on the J4012, replaces the leaf at grade ≥ 0.5; R-AI-1 evidence > 0.33.
7. **LaValle 2014 values are still UNVERIFIED** (OCR copy plus a red-team search extract).
   - Acceptance: the paper is read on an allowed host, and `data/hifi-parts.yaml#lavalle-2014-head-prediction` cites a URL for 1.463 / 0.194 / 0.076 deg at 20 ms.
8. **OAK-FFC 4P 4-lane socket names are unpublished.**
   - Acceptance: a docs page naming the 4-lane sockets, or a board photo at FM-20, is cited in the IMX378 note, and build step 4 names the socket.
9. **Plan O decision (user / planner).**
   - Acceptance: STATE.md records "keep rev 2.1 and send Q1" or "switch to Plan O" before the order date. Plan O is checked first against the 18 mm eye-to-LOE fit and the kit's per-eye input.
10. **Unowned test failure.** `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported` raises `KeyError: 'w_quad'` at `bench/realtext.py:783`. It belongs to the item that owns `bench/` (realtext lane).
   - Acceptance: `python3 -m pytest -q bench/tests/test_realtext.py` passes.

## Follow-ups

- Analyst: issue 5 (R-SNS-1 centre metric). Also consider whether R-DSP-7's metric should carry emission duty or translation terms, which section 6 lists as left out.
- Integrity red team, cycle 5: a P15(e) sweep of the other HiFi leaves for assumptions described as derived, as this pass found in MTP and OCR.
- Designer, cycle 5: the audio recogniser record (section 18 option e); the J4012 15 W mode once per-mode YOLO and OCR throughput is sourced (option c).
- Whether Monado's compositor runs on the J4012's L4T display path, and in direct mode with VK_EXT_display_control, was not checked. It is a build-step-4 risk.

## Open questions

1. Is a 0.001° miss (credit 0.9993) acceptable to the planner, or should the 50 mm layout rule (issue 1) become a design constraint now?
2. Does the binocular driver board, or the ARM-101-K kit board, take per-eye side-by-side input? This is kill fact a6. And does it hold a frame?
3. Can the DMGTX chain carry the panel's 120 Hz drive mode end to end (3840x1200 at 120 Hz through the DM-ADTTR-019)? It would give 0.266°.
4. Should the R-DSP-7 metric's 30 °/s lag term be read at the centre row or at the mid-emission time for colour-sequential engines (Plan O)?
