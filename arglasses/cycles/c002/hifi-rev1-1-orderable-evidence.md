# Cycle 2 item hifi-rev1-1-orderable-evidence: HiFi rev 1.1 (B-22): orderable except the driver-board quote, small parts itemised, AR-coated lenses for R-DSP-5, sourced power, latency and exposure leaves, ethanol and IP evidence

Role: designer-hifi. Backlog B-22, B-2. Worker draft, three red-team lenses (sources, engineering, integrity), then this fixer pass (2026-12-04 cycle day; the fixer's checks ran into 2026-12-05).

## Summary

HiFi rev 1.1 is itemised and orderable from vendor pages except the DisplayModule binocular driver board. That board stays the one blocking price quote (B-53). Two order conditions gate function rather than price: Norbar's BLE data profile, or a written #43513 adapter price, for the live torque link; and Lensabl's written yes to edging into printed carriers, with its per-surface AR reflectance.

Measured in one scratch tree (300 runs, seed 7, both tiers):

| HiFi | Score | Claimed | Evidence |
|---|---:|---:|---:|
| Before the item | 58.1 | 91.0 | 46.8% |
| Worker draft | 60.2 | 89.2 | 51.3% |
| After this fixer | **59.6** | **89.4** | **50.6%** |

No hard fails in any of the three.

**BOM.** $9,414.35 (32 lines), margin $585.65. With every confirmed price conflict at its high value the total is $9,909.46, margin $90.54. The driver-board quote must stay under $791.54.

**Grade-1.0 share.** 36.0% of BOM dollars, BOM grade 0.68. That is below the 80% target; the blocking hosts are named in design.md section 1. The worker reported 56.4% and 0.78, but that counted a June 2024 Sartorius promotional list as a current price.

**The fixer's main corrections:**
- withdrew count.fp 0.137;
- regraded the Sartorius price;
- added the missing high values and two missing cables;
- narrowed the AR reflectance claim to the two lab samples it rests on;
- made the frame-transfer source UNVERIFIED and stated its break-evens;
- named the order conditions.

**Regressions, all honest:**
- R-SAF-2: credit 1 → 0. Lensabl excludes alcohol cleaning.
- R-AI-1: 383 → 479 ms.
- R-WER-2: 2.49 → 2.22 h.

## Files

All under /home/user/windshield-ARHUD/arglasses/:
- designs/hifi/design.md
- designs/hifi/params.yaml
- designs/hifi/bom.csv
- data/hifi-parts.yaml
- cycles/c002/hifi-rev1-1-orderable-evidence.md (this report)

Concurrency note: the integrator's WIP snapshot ea35d68 was committed while this fixer was editing and holds part of the fixer's edits. The worker draft that the red team reviewed is 3f3cb40. The pre-item state is e77b8be.

## Claims

Verdicts are given per lens as S (sources), E (engineering) and I (integrity). C = confirmed, R = refuted, U = unverifiable, "-" = not reviewed.

| Claim (worker) | Source | S / E / I | Fix |
|---|---|---|---|
| BOM $9,403.07, margin $596.93, BOM grade 0.782, 56.4% of dollars at grade 1.0 | bom.csv graded by calc.sources | C / C / C (all caveat the Sartorius $1,920) | Sartorius regraded to 0.5. Two cables added. Now $9,414.35, margin $585.65, BOM grade 0.68, 36.0% at grade 1.0 |
| Conflicts-high total $9,624.16, margin $375.84 | design.md section 1 | R / C / R | Added DK Hardware $47.14 for both goggles (+16.76, +14.26), Krackeler $2,157.80 for the balance (+237.80) and The Pi Hut for the B0371 (+7.55). Now $9,909.46, margin $90.54, driver-board ceiling $791.54. Risk rows: Rice Lake's disputed $2,650 ($10,401.66, fails), a 43502-priced NorTronic ($10,910.02, fails), Shokz UC fallback (+$40) |
| J4012 settled at $1,451.99, grade 1.0 | data/sensing-compute-power.yaml#seeed-recomputer-j4012 | C / C / C | none |
| Sartorius BCE323I-1S US list $1,920 (PDF of 2024-06-14) | sartorius.com promo PDF (WebFetch) | C / C / C (each notes it is not a current price) | price_src now `UNVERIFIED: June 2024 US list, not a current price ...`, listing the 2026 same-SKU extracts ($1,640.72-$2,157.80; Rice Lake "Consult" or $2,650) |
| Entris BCE speaks SBI; the manual read covers BCE622-BCE8201 | sartorius.com manual (UNVERIFIED for this model) | C / U / U | none (already UNVERIFIED, FM-12) |
| ME203E $2,125.30 is Fisher's web promo price | search extract | U / - / U | none (part left the BOM) |
| No US price for the 43536; 43506 is the proxy | search extracts | U / U / U | Order condition added for the BLE profile or a #43513 price |
| S3970HS In Stock at Motion $30.38 | search extracts | C / U / U | Record and BOM notes now say Zoro and DK Hardware flag it discontinued; fallbacks Uline S-20753 and Airgas HONS3970HS. The unsourced "indirect vent" is removed |
| Two-layer AR 0.95-0.98%, three-layer 0.59-0.60% per surface | PMC9716534 (read) | C / C / C (lab sol-gel on glass) | Record renamed. Every src and the design text now say "the higher of two lab two-layer sol-gel samples on glass", not "worst published" |
| Revak 1979: 4.25% uncoated, 0.5% multilayer | PubMed abstract (read) | C / C / C | none |
| display.transmittance 0.708; break-even 1.246% per surface; 0.654 at the Z87.1 floor | derived | C / C / C | Note adds the goggle break-even ≥ 0.910 and bare polycarbonate ≤ 0.901 (Sultanova 2009, read; gives 0.693). The value stays 0.708, UNVERIFIED |
| Luminance 686 nit, dimming 0.138, ramp CR 1.62, bench CR 4.88 | derived | C / C / C | Wording only. luminance_eye_nits now tagged UNVERIFIED (grade unchanged at 0.5) |
| Lensabl plan excludes alcohol cleaning, so cleanable is false | lensabl.zendesk.com extract | C / U / C | none |
| Lensabl AR is standard | lensabl.com extract | U / - / - | Lensabl's per-surface Rv in writing is now an order condition |
| IMX519 at 4 ms: 10.8x at 500 lx, 5.4x at 1,000 lx, 18x at 300 lx | libcamera tuning file, imx519.c, cam_helper (read) | C (y_target not flat) / C / C | Re-read by the fixer. The interpolated target gives 11.0x / 5.6x / 18.2x and 4.55 ms at 16x. The tuning file caps normal-mode gain at 8x, so a custom exposure mode is needed. The 16x cap belongs to the Raspberry Pi stack; the Jetson gain range is FM-9 |
| fast.transfer 100.4 ms from a 43 ms reading scaled by frame period; NVIDIA says 3-6 frames (CONFLICT) | forum extracts | U / C / U | The 43 ms is re-found in the fixer's search extract of thread 384206. src now starts `UNVERIFIED:` and names the scaling as an unsourced modelling step. The CONFLICT note says 4-6 frames is glass-to-glass, a different quantity (it implies roughly 1-3 frames of transfer). Break-even ≤ 417 ms for R-AI-2. The 3-frame case is 712 ms on the fast path (credit 0.38). Value kept |
| vlm.transfer 130.2 ms | VPI extract + fast.transfer | U / C / U | src now UNVERIFIED and inherits the CONFLICT note (363 ms at 3 frames) |
| Display chain 6.2 W; 38.2 W total; 2.22 h per battery | DisplayModule store JSON (read) | C / C / C | Note that both proxies may err low: each page sells single and double variants under one power figure (products.json read) |
| zone.recall 0.57 from ENIGMA-51 | arXiv 2309.14809 Table 3 | C (mean over two classes) / C / C | Now cites data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall. The note states the two-class mean, the offline baseline and that AP-as-recall is a mapping |
| count.fp 0.137 = 1 - 0.8627 | PMC12480898 via gap-count-rebar-uav-trained | C (paper numbers) / **R** / **R** | Back to ASSUMED 0.05, the pre-cycle value, so not a new ASSUMED leaf. FM-16's pass now reports wrong-count and abstention rates |
| well.sigma_mm 2.89 | data/perception-channels.yaml | C / C / C | none |
| HoloLens 2 and ML2 facts | data/enterprise-ar-headsets.yaml | C / C / C | none |
| DMGTX eyebox 9 x 10 mm | data/optics-components-diy.yaml | C / C / C | none |
| Before/after 58.4 → 60.5 (worker tree) | scratch runs | C / C (LoFi stale) / C | Rerun by the fixer on today's tree with three variants (section 13). The LoFi figures are now dated |
| Regression rows (R-SAF-2, R-AI-1, R-WER-2, R-DSP-5) | scorecards | C / C / C | none |
| Evidence 37.0 → 40.5 of 79 | leaf-grade diff | C / C (40.0 without count.fp) / C (same) | Now 40.0 / 79 = 50.6% |
| Anker A110A $229.99 (reviewer check) | anker.com extract | C / - / - | none |
| Driver-board proxy $701; DMGTX $899 (reviewer check) | store JSON | C / - / - | none |
| OAK-D SR 72 g (reviewer check) | docs.luxonis.com (read) | C / - / - | none |

Lens tally over all verdicts: 59 confirmed, 4 refuted, 15 unverifiable.

## Rule changes

none

## Fixes made

1. **count.fp.** `ai.channels.count.fp` is back to `ASSUMED` 0.05 (FM-16), its pre-cycle value. The worker's 0.137 is withdrawn: data/perception-gaps.yaml#gap-count-rebar-uav-trained says it does not support the value, the accuracy is CONFLICT (86.27% x 146 is not an integer), and assistant/sim/perception.py uses count.fp only as P(wrong | unresolved). FM-16's pass and section 12 item 19 are updated, and the evidence figure is now 50.6%.
2. **Sartorius price grade.** The Sartorius price_src now starts `UNVERIFIED: June 2024 US list, not a current price`, with the 2026 same-SKU extracts. The record notes, the bom.csv note, order-sheet row 28 ("dated list (2024)") and design.md sections 1, 2, 3 and 16 are updated. Grade-1.0 share 56.4% → 36.0%; BOM grade 0.78 → 0.68.
3. **High-value table.** It now includes:
   - DK Hardware $47.14 for both goggles;
   - Krackeler $2,157.80 for the balance;
   - The Pi Hut's GBP 24.10 for the B0371 at 1.35 USD/GBP (recall, UNVERIFIED);
   - Seeed accessories recomputed at $37.25.

   The conflicts-high total is $9,909.46, margin $90.54, driver-board ceiling $791.54 ($1,286.65 at the prices used). A risk table covers Rice Lake's disputed $2,650 (fails at $10,401.66), a NorTronic priced like RS UK's 43502 (fails) and the Shokz UC fallback (+$40). The "not in any total" list now names the #43513 adapter, the bank USB-C cables, the Premium High Speed HDMI fallback and the charger (excluded as support equipment).
4. **Order conditions.** Two are named in design.md 1a: the Norbar BLE data path (profile in writing or a #43513 price) and Lensabl (written yes to printed carriers, PC/Trivex upcharge, per-surface AR Rv ≤ 1.246%). The fallback limits are stated (KPC064 is uncoated glass, #45-289 is single-layer MgF2). The driver board is now "the only price that cannot be read from a page". bom.csv line 2 is relabelled "the only price quote". The Norbar notes are updated in the BOM, the record and params connected_tools.
5. **Missing cables added.**
   - HDMI: Seeed flat HDMI 1 m, SKU 109990056, $3.95. Read with WebFetch (sale $2.77; the original price is used). Grade 1.0. It is rated to 4096x2160 at 30 Hz, about the 296 MHz pixel clock that 3840x1200 at 60 Hz needs, so it is at its limit.
   - Cat6: Monoprice Cat6 7 ft (2.13 m), $7.33. Walmart search extract, UNVERIFIED.
   - Each has a new record in data/hifi-parts.yaml and rows in the order sheet (3a, 12a), the cable table and the block diagram. Total +$11.28.
6. **AR wording.** "Worst published two-layer AR" became "the higher of two lab two-layer sol-gel samples on glass (PMC9716534; not Lensabl's coating; ISO 8980-4 allows 2.5%)". This applies to the params srcs, the AR record (renamed) and design.md b4, c4, section 7, section 12 item 8 and section 16. The goggle break-even ≥ 0.910 and the 0.901 bare-polycarbonate limit (Sultanova 2009 via refractiveindex.info, read) were added to params, the goggle record, c2, FM-6 and catch 8.
7. **Latency.**
   - latency.fast.transfer src now starts `UNVERIFIED:`. The 43 ms was re-found in an extract; the frame-period scaling is named as an unsourced step. The CONFLICT note was rewritten (glass-to-glass is not the same quantity), with break-evens.
   - vlm.transfer src is also UNVERIFIED.
   - R-AI-2 prompt limit 600 → about 450 tokens (params prefill note and g2). g2b 1,155 → 1,266 ms.
   - FM-10's pass now includes ≤ 417 ms, and catch 18 is rewritten.
8. **Exposure.** camera.exposure_ms now uses the interpolated AGC target: 11.0x at 500 lx, 5.6x at 1,000 lx, 18.2x at 300 lx, and 4.55 ms at 16x. The note says the tuning file's normal-mode gain cap is 8x, so a custom exposure mode is needed, and that the Jetson gain range is FM-9. FM-9's pass is updated.
9. **zone.recall** cites the side item's record and states the mapping caveats.
10. **Power.**
    - power.battery_wh note: 4.44 h in total; the loaded bank empties after about 2.22 h.
    - conversion_eff note: the DFR0884 efficiency is unpublished; bus current 2.55 A against a 3 A PD ceiling (recall).
    - Section 9 hot-swap risk is rewritten, and FM-8's pass adds a peak-current log.
    - The proxy-power notes say the figures may err low (single/double-screen variants) in the records, params and section 9.
11. **Shokz HFP.** Build step 4 now pairs the headset over HFP with the BLE link active. FM-11 covers the HFP path. The UC-dongle fallback is in the record, the BOM note and the cable table.
12. **Small corrections.**
    - The unsourced "indirect vent" was removed (BOM, catch 5); the record says vent type is not sourced.
    - The B0371 notes say no stocked US listing was found.
    - The LAN-kit notes cite the docs' 15 m claim and correct the "3 m" reading.
    - Section 16 now attributes the balance's mass_g_range effect (+0.1 score, measured).
    - Section 13 was rebuilt from the fixer's three-variant run, and the LoFi figures are dated.

## Rejected review points

- **Adopt 333.3 ms (3 frames) as latency.fast.transfer** (engineering and integrity, offered as an alternative). Not adopted.
  - The only measurement of this quantity is 43 ms from end of readout to the application at 21 fps. The fixer re-found it in a search extract of forums.developer.nvidia.com thread 384206, so the sources lens's "no 43 ms figure in any extract" no longer holds. Scaling it by frame period (to 100.4 ms) is already 2.3x the measured value.
  - NVIDIA's "4-6 frames" is glass-to-glass, which includes capture and display, so it is not the same quantity.
  - As with the J4012 price, the value is settled at the best-supported reading. The pessimistic case is carried as a stated sensitivity: 712 ms, R-AI-1 credit 0.38. The R-AI-2 break-even is ≤ 417 ms.
- **Treat Rice Lake's $2,650 as the balance's high value, so acceptance 3 fails or the balance switches** (integrity). Not adopted as a settled high.
  - The fixer's extract and one reviewer's extract of the same 2026 Rice Lake sheet show "Consult". Only one extract quotes $2,650, and www.ricelake.com does not resolve here.
  - It is carried as a risk row with its failing total ($10,401.66). The highest same-SKU figure seen in more than one place is not used either: the conflicts-high total uses Krackeler's $2,157.80, which is higher than the reviewer's suggested $1,940.
- **Sources lens's "confirmed" on count.fp.** The paper's numbers are right, but the engineering and integrity refutation holds: the cited record and research/perception-gaps.md F3 do not support the value, and the simulator semantics differ. The leaf was reverted.
- **Add the Shokz UC fallback to the conflicts-high total** (engineering, "$9,664.16"). It is a design fallback, not a price conflict on the SKU bought. It is shown as a risk row (+$40) instead.
- **Price two bank-to-HUSB238 USB-C cables now** (engineering, minor). Only partly done.
  - No source for the A110A box contents was readable, and the fixer's four searches were spent on decision-relevant facts (the balance price, the Argus latency, the cables actually missing from the video and camera chains).
  - The cables are named as unpriced in the "not in any total" list and as an issue below. The charger is excluded as support equipment, which was the reviewer's second option.

## Checks

- `cd arglasses && python3 -m calc.sources`: 0 source errors; 641 data records.
- YAML parse of data/hifi-parts.yaml and designs/hifi/params.yaml: both parse. bom.csv has 32 rows, 9 columns each, total $9,414.35.
- Per-line `calc.sources.check` of bom.csv: every line grades ≥ 0.5. Grade 1.0 covers $3,386.24 (36.0%); dollar-weighted grade 0.68. No used price_src contains "CONFLICT".
- No params src starting with "derived" mentions an assumed input (script scan).
- The design.md order sheet sums to $9,414.35 over 31 lines (script).
- `python3 -m pytest -q`: 314 passed. No Python was changed by this item.
- **Private sim/score check.** One scratch tree (/tmp/claude-0/s/889169790501/scratchpad/tmp.FeujO9mJlQ), three variants, each `python3 -m assistant.sim.run --tier both --runs 300 --seed 7 && python3 -m eval.score --quiet` into its own ARGLASSES_OUT.

  sha256 in the copy:
  - engine.py 43469db59f4eec147ef57d2e43c84be6d943cf42a120f38a7bc1f1e2f1e7b148
  - sim/__init__.py e3b0c442...
  - sim/perception.py 3adf5c951e30f7b5aab4c529ca28af1265f1410c3c56ecefdc179ee62d3bffc2
  - sim/run.py a1a9436986d8b5daab671cebb7db97a83b50827a8b1049b3ddf352657478e611
  - sim/trace.py 54df5c725d54d59cc19e70f9bc363dda680423fc3c2216d2fffe71f8575859a2
  - sim/model.yaml 9c4daa02f3ef2974f0269d53bdc1a4581f7749ffbd5fc003def774b373a6e68a (changed by the bench-to-model item since the worker's run)
  - calc/sources.py f01d7eb94d6017fed5ea5e051f95476154f572c6a670d68b13d10eb62ae4b358

  | Variant (this item's four files) | HiFi score | Claimed | Evidence | BOM | Hard fails |
  |---|---:|---:|---:|---:|---|
  | before (e77b8be) | 58.1 | 91.0 | 46.8% | $9,917 | none |
  | worker draft (3f3cb40) | 60.2 | 89.2 | 51.3% | $9,403 | none |
  | **after (fixer)** | **59.6** | **89.4** | **50.6%** | **$9,414** | none |

  LoFi read 65.5 / 92.1 / 53.7% in all three variants.

  Per-row changes (before → after): R-BUD-1 evidence 0.58 → 0.68; R-DSP-5 0.61 → 0.708 (credit 0.78 → 1.00); R-DSP-3 5.13 → 4.88; R-DSP-4 1.66 → 1.62; R-SNS-3 evidence 0.67 → 0.83; R-AI-1 383 → 479 ms (0.82 → 0.70); R-AI-2 1,073 → 1,184 ms (still 1.00); R-AI-4 0.852 → 0.852; R-AI-5 0.779 → 0.781; R-AI-8 0.803 → 0.804; R-AI-7 3.74 → 3.51/h; simulated rows' evidence 0.39 → 0.42; R-WER-2 2.49 → 2.22 h (0.75 → 0.61); R-SAF-2 yes → no (1.00 → 0.00, evidence 0 → 0.5). The full table is in design.md section 13.

  Extra run, without the Sartorius mass_g_range: HiFi 59.5 (R-AI-4 0.850, R-AI-5 0.775, R-AI-8 0.799). So the balance's range is worth about +0.1.

## Issues left

1. **B-53 driver-board quote.**
   - Get DisplayModule's written quote with the section 1a purchase conditions: side-by-side input, buffering, power, mass, lead time.
   - Acceptance: bom.csv line 2 cites a written quote ≤ $791.54 (or R-BUD-1 is reported against it), and `power.items.displays_and_driver` and `mass.head.binocular_driver_board` cite it.
2. **Norbar live link.**
   - Get Norbar's BLE data profile in writing, or a #43513 price.
   - Acceptance: data/hifi-parts.yaml#norbar-nortronic-43536.live_interface cites the written answer, or bom.csv has a priced #43513 line and the totals are recomputed.
3. **Sartorius current price.**
   - Read a current BCE323I-1S price on a vendor page (shop.sartorius.com, www.ricelake.com or krackeler.com would need allowing).
   - Acceptance: price_src is a current read page (grade 1.0), and the Rice Lake risk row is resolved, either removed or carried as a confirmed high with R-BUD-1 recomputed. If the confirmed high exceeds the margin, switch to the BCE323-1S plus a priced calibration weight.
4. **Bank cables.**
   - Source the A110A box contents, or add two priced 3 A USB-C to C cable lines.
   - Acceptance: the anker-prime-26k-a110a notes cite the box contents, or bom.csv has the lines and design.md section 1 is recomputed.
5. **Lensabl written answers.**
   - Get Lensabl's yes to edging into printed carriers, its PC/Trivex upcharge and its per-surface AR Rv.
   - Acceptance: the lens records cite them, and display.transmittance cites Lensabl's Rv (or FM-6) with R-DSP-5 still ≥ 0.70 or reported failing.
6. **Grade-1.0 share.**
   - Allow www.norbar.com (or a distributor), anker.com, shop.luxonis.com and a current Sartorius price page, then re-read the prices.
   - Acceptance: the HiFi BOM grade-1.0 dollar share is ≥ 80% by calc.sources (82.6% if all four are read).
7. **Protector availability.**
   - Confirm the S3970HS in stock on an orderable vendor page, or switch to Uline S-20753 / Airgas HONS3970HS with a sourced VLT and mass.
   - Acceptance: the goggle record has no discontinued flag left unresolved, and mass_g is no longer CONFLICT.
8. **count.fp semantics, for assistant/ (an engineer item).**
   - Add a resolved-but-wrong count branch so that a larger count.fp cannot raise simulated count recall.
   - Acceptance: a test shows R-AI-4 count-type recall does not rise with count.fp. Then HiFi count.fp can take a sourced value.
9. **HDMI link.**
   - Read the DM-ADTTR-019 datasheet for its HDMI connector type, and test 3840x1200 at 60 Hz over the $3.95 cable.
   - Acceptance: the seeed-flat-hdmi-1m-109990056 record notes name the connector, and the build log shows a stable link, or a priced Premium High Speed cable replaces it.

## Follow-ups

- FM-6: measure per-surface reflectance of both delivered Lensabl AR pairs and the S3970HS clear VLT (≥ 0.910 needed). Acceptance: display.transmittance cites the measured values and R-DSP-5 is reported pass or fail.
- FM-10: timestamp sensor end-of-frame to application on the J4012 over the LAN kit. Acceptance: latency.fast.transfer and vlm.transfer cite the measurement and the CONFLICT tag is removed. R-AI-2 holds only if ≤ 417 ms.
- FM-9: record the Arducam Jetson driver's maximum analogue gain, and OCR at 4 ms with 11x gain at 500 lx. Acceptance: camera.exposure_ms cites the measurement.
- FM-8: measure head-unit and belt draw, conversion efficiency and peak 15 V bus current (≤ 2.7 A). Acceptance: world_camera_and_extension, radios_and_carrier and conversion_eff are no longer ASSUMED.
- FM-11: ASR over BlueZ HFP with the NorTronic BLE link active. Acceptance: asr_noise_dba cites the measurement, or the UC dongle is bought.
- R-SAF-2 recovery: find an AR lens coating with a published 70% ethanol rating or a cleaning procedure, then run FM-13. Acceptance: safety.cleanable is true with a sourced or measured src, or stays false.
- R-AI-1: if a 1080p60 or ROI capture mode is wanted, source its mode-switch latency first. Acceptance: a cited switch time, and the fast path ≤ 250 ms in the scorecard.

## Open questions

1. What do the binocular driver board's quote, input mode (side-by-side 3840x1200 or mirrored), buffering, power, mass and lead time come to? This is the one blocking price quote.
2. Will Norbar supply the NorTronic 43536 BLE (GATT/ASCII) profile, and what does the #43513 adapter cost? www.norbar.com answers 403.
3. What is the Sartorius BCE323I-1S price today, and is Rice Lake's 2026 list $2,650 or "Consult"? shop.sartorius.com is refused; www.ricelake.com does not resolve here.
4. Lensabl:
   - Will it edge into printed carriers?
   - What is its per-surface AR reflectance (≤ 1.246% needed)?
   - What is the PC/Trivex upcharge?
   - Is any of its coatings rated for 70% ethanol?

   lensabl.com and lensabl.zendesk.com are refused.
5. Is the S3970HS discontinued? What is its measured VLT (≥ 0.910 needed) and true mass (96 g vs 68 g)? ca.pipglobal.com, motion.com and zoro.com are refused.
6. Does the A110A ship with a USB-C to C cable? anker.com is refused.
7. Which HDMI connector does the DM-ADTTR-019 take? Its store page does not say; the datasheet on www.displaymodule.com was not read.
8. Argus end-of-frame-to-application latency at 4656x3496 / 9 fps over the U6279 kit: about 0.9 frame or 1-3 frames? forums.developer.nvidia.com and docs.nvidia.com are refused.
9. Hosts that would lift the grade-1.0 share from 36.0% toward 80%: www.norbar.com, anker.com, shop.luxonis.com, shop.sartorius.com. Others blocking lines below 1.0: lensabl.com, shokz.com, staples.com, newegg.com, robotshop.com, www.arducam.com (403), motion.com, zoro.com, cdw.com, pololu.com, adafruit.com, dfrobot.com, jameco.com, walmart.com, team.ucdavis.edu and jlc3dp.com.
