# Cycle 1 item hifi-design-rev1: HiFi rev 1: a buildable ≤ $10,000 binocular design with sourced optics, near focus, dimming, a registration budget, an eye-tracking decision, IR safety and a Z87.1 strategy

Role: designer-hifi (worker), then fixer after three red-team lenses (sources, engineering, integrity). Date 2026-12-04.

## Summary

HiFi rev 1 "Bench-Ramp" is a binocular see-through design for **$9,916.98**. It uses:

- 2x DisplayModule DMGTX0068WUNA 50° array waveguides on a quoted USB-C binocular driver board;
- a -2.00 / +2.00 D push-pull lens pair for near focus. The eye-side lens is now polycarbonate or Trivex and doubles as an impact shield;
- OAK-D SR AprilTag tracking with per-user stylus SPAAM, and no eye tracking;
- an IMX519 reading camera;
- the owned reComputer J4012 (Orin NX 16GB), priced at market, running Qwen3-VL-4B on the device;
- two ORed 99.75 Wh banks;
- a Uvex Stealth OTG Z87.1 goggle over everything, with a gray goggle of the same model swapped in for the ramp.

The fixer applied every red-team problem that held. Six were major corrections:

- **Registration.** Motion-to-photon (MTP) was a 30 ms lower bound; it is now 46.7 ms with one buffered frame. The LaValle prediction residual is scaled from its 20 ms horizon. R-DSP-7 is now **0.504°, an honest miss** (it was a 0.282° pass).
- **Runtime.** R-WER-2 is per battery: **2.49 h** (it was 4.99 h for the pair).
- **Fast path.** It now includes OCR (130 ms) and the second voting frame (111.1 ms). R-AI-1 is **383 ms** (it was 142 ms).
- **Wrench SKU.** The worker's NorTronic 43506 is the 915 MHz version. The BLE SKU is **43536**, read through Norbar's #43513 USB adapter.
- **Channels.** Every ai.channels value that a record in data/perception-channels.yaml supports now cites it. Wrong-well alerts are off (`well_alerts` false), because the only published tip error is 2.84 mm.
- **Prices.** Prices seen only in search extracts are now `UNVERIFIED` (0.5), like the specs from the same extracts. The BOM's grade-1.0 share falls from 88.8% to **22.4%**.

The engineering lens's safety fixes are in design.md:

- kill fact a6 (binocular input mode);
- a polycarbonate eye shield, with an FM-1 impact criterion;
- FM-21 (heat and fog);
- the idle-bank hot-swap failure;
- the JetPack 7.2 conflict (g2b);
- a $300 ASSUMED line for small parts that were missing from the BOM.

Private run after the fixes (100 runs, seed 7):

| | Before the fix (same day, same tree) | After the fix |
|---|---|---|
| Score | 62.1 | **58.4** |
| Claimed | 95.9 | 92.5 |
| Evidence | 42.1% (15/76 at 1.0) | 46.2% (14/79 at 1.0) |
| Hard fails | none | none |
| BOM | $9,617 | $9,917 |

The worker reported 63.6. The same-day baseline is 62.1 because another item changed `assistant/sim/model.yaml` concurrently, which lowered the evidence of the simulated rows. Every fall is explained in design.md section 15.

**Acceptance is not met.** Two items fail:

- (6) Evidence is 46.2%, below the 50% target.
- (3) Only 22.4% of BOM dollars are at grade 1.0 (target ≥ 80%), and the small-parts allowance line grades 0.

Everything else passes:

- (1) The only bare leaf is `revision`.
- (2) Every ASSUMED display, tracking, mass.head and power value is a numbered FM.
- (4) `calc.sources` reports 0 errors.
- (5) design.md has every required section.
- (6), other parts: no hard fail, score ≥ 40.
- (7) pytest passes.

## Files

Owned files, all modified by the fixer:

| File | Change |
|---|---|
| `designs/hifi/params.yaml` | Name corrected ("Z87.1", not "Z87+"). Display: fov_v added (FOV 47.6°), polycarbonate lens, T 0.610, dimming 0.119, virtual image UNVERIFIED. Tracking: calibration cites the record, MTP 46.7 ms, residual 0.31. Latency: OCR and vote terms added. Lens mass 12 g. Shokz 35 g. battery_wh 99.75. Wrench 43536. Safety notes. Ten ai.channels values and the policy values changed. |
| `designs/hifi/bom.csv` | 21 lines, $9,916.98. Lens lines become polycarbonate and 54x45 mm CR-39. Uvex lines now name PIP, and S3971HS head_worn is true. The J4012 source is `UNVERIFIED:` with a CONFLICT note. Norbar 43536. A new $300 small-parts line (ASSUMED). Extract-price notes added. |
| `data/hifi-parts.yaml` | 12 extract `price_src` values rewritten to `UNVERIFIED: search extract of <URL>`. Lensabl, both Uvex records, the TensorRT, TopoTag, rcICP and LaValle records corrected. The Norbar record is renamed `norbar-nortronic-43536`, with radio and live-interface specs. |
| `designs/hifi/design.md` | Rewritten for every fix. New: kill facts a6 and g2b, FM-21, and section 15 (falls and what-ifs). |
| `cycles/c001/hifi-design-rev1.md` | This report |

No other file was touched.

The params now cite records in `data/perception-channels.yaml`, which is untracked and owned by the concurrent item perception-channel-records. **The two items must be integrated together**, or `calc.sources` will fail on 7 HiFi channel sources.

## Claims

The worker's 33 claims, plus 3 that only a lens raised (34-36).

Lens columns: S = sources, E = engineering, I = integrity, each giving C (confirmed), R (refuted), U (unverifiable) or - (not reviewed). The fixer verdict is final.

| # | Claim | Source | S | E | I | Fixer | Fix |
|---|---|---|---|---|---|---|---|
| 1 | DMGTX0068WUNA $899, available; ECX343ENA 1920x1200 60 Hz LVDS, 700 nit to the eye, 50° D (H 42.4 / V 26.5), 22 mm exit pupil, 9x10 mm eyebox, T > 80%, ~25 g, 64 mm IPD | DisplayModule store JSON (read) | C | C | C | C | H/V vs 50° diagonal inconsistency (E-P11): fov_v_deg 25.8 added, FOV 47.6° |
| 2 | No boxed EVK; one USB-C board drives both; quote only; HDMI needs a converter | same page, FAQ | C | C | C | C | Side-by-side mode not published: kill fact a6, purchase condition (E-P1) |
| 3 | Driver-board proxy $701 = $2,699 - 2 x $999 | ARM-101 store JSON | C | C | C | C | none |
| 4 | DM-ADTTR-019 $99, HDMI 2.0 → USB-C DP 1.2, 5 V/3 A | store page | C | C | C | C | 0-40 °C rating added to FM-21 |
| 5 | ARM-105 absent from the 278-product listing | products.json | C | U | C | C | none |
| 6 | Near focus 0.44 m, 0.05 D; infinity case 0.515 m / 0.28 D; world residual +0.02 D; minification 0.971 | derived | U | R | C | **R** | The world residual is +0.048 D for t = 12 mm, with x1.025 magnification. virtual_image_m is tagged UNVERIFIED with the ARM-101 "@ 3M + optically infinite" caveat (S-P10, E). |
| 7 | T 0.625, dimming 0.122, 645 nit | derived | C | C | C | C (arithmetic) | Superseded: the polycarbonate eye lens gives 0.610, 0.119 and 630 nit |
| 8 | Ramp CR 1.66 at 0.18; 1.85 at 14%; 1.52 at 23% | calc formula | - | C | C | C (arithmetic) | Now 1.66 at 0.18, 1.79 at 15%, 1.52 at 23%, and 1.28 (fail) at category 2 |
| 9 | Uvex Stealth OTG Z87+, CSA Z94.3, D3; 96 g (68 g CONFLICT); $30.38; clear 92%; grey 14% | search extracts | U | U | U | **R** | 14% comes from uvex-safety.com, a different company. Z87+ and D3 are not confirmed for this SKU. Fixer search: Honeywell's Uvex lens-tint trifold gives standard gray about 15% (extract, UNVERIFIED). The vendor is now PIP (S-P6, S-P13). |
| 10 | AprilTag 36h11 1.402 mm mean (max 3.824), 0.010°; 1280x960 GS camera | arXiv 1908.01450 Table 3 | C | C | C | C | Fixer read §5.4.1: it is the adjacent-point (relative) error. Table 4 jitter 0.133°/0.416° added. Noted in the record and design §6 (S-P14, E-P13). |
| 11 | SPAAM stylus 9.57 arcmin; INDICA 14.49; rcICP 10.87; all on HoloLens 1 | arXiv 2108.10603 Table 3 | R | C | R | **R** | Fixer read the table: the rows compile [17] INDICA and [25] Moser & Swan 2016; only "Ours" is HoloLens 1. calib_err now cites the derived record spec (0.5) (S-P8, I-P4). |
| 12 | Prediction residual 0.13 (0.194/1.463 at 20 ms); worst 0.15 | LaValle 2014 (OCR copy) | U | U | C | U | Value kept UNVERIFIED. Its use at a longer horizon is wrong: scaled with horizon, 0.31 at 46.7 ms (S-P1). |
| 13 | R-DSP-7 0.282° = rss(0.20, 0.16, 30 x 0.030 x 0.13); MTP 30 ms | derived | C | C | U | **R** (as an estimate) | MTP 30 is a lower bound (S-P2, E-P12, I-P3). It is now 46.7 ms with the scaled residual, giving 0.504°, a miss, with sensitivities and break-evens of 28 and 34 ms. |
| 14 | OAK-D SR 72 g, 56x36x25.4 mm, no dot projector or IR, 1 m cable, 2.5-3 W | Luxonis docs | C | C | C | C | The 1 m cable cannot reach the belt: a 2 m cable is in the small-parts line (E-P7) |
| 15 | IMX519 B0371 4656x3496 RS, 66x49.5°, AF, 650 nm IR cut; 9 fps on L4T 35.x | docs.arducam.com | C | C | C | C | L4T 35.x vs JetPack 7.2: g2b, FM-20 (E-P6) |
| 16 | Qwen3-VL-4B on Orin NX: ViT 77.4, prefill 217.2, 31.7 tok/s, 6,023 MB | TensorRT-Edge-LLM benchmark (raw GitHub) | C | C | C | C | Power mode not stated; prompt 292 tokens (S-P12, E-P16) |
| 17 | Orin NX module $999; AGX Orin $3,499; Thor $5,499 | developer.nvidia.com FAQ | C | C | C | C | none |
| 18 | J4012 market price $1,668.18 (CONFLICT $899 at launch) | RobotShop (search extract) | R | U | U | **R** | Single reseller: Seeed lists $1,451.99 ($1,408.43 sale) and RobotShop CA CA$1,364-1,404 (extracts). $1,668.18 is kept as the conservative figure with source `UNVERIFIED:` and a CONFLICT note (S-P9, I-P1). |
| 19 | Anker Prime 26K 99.75 Wh, $229.99, 600 g | anker.com (search extract) | C | U | U | U | Price src UNVERIFIED |
| 20 | FAA 100 Wh per battery carry-on | faa.gov (read) | C | C | C | C | none |
| 21 | Pololu #5398 $9.95 (CONFLICT $7.95); HUSB238 $5.95 | search extracts | - | U | U | U | Price src UNVERIFIED |
| 22 | NorTronic 43506 20-200 N·m, $1,677.95, BLE ASCII mode, GATT on request | protorquetools / westorque / directindustry extracts | U | U | U | **R** | Fixer search: Norbar catalogue 07436 and the operator handbook (extracts) list 43506 = 915 MHz and 43536 = BLE; the Bluetooth versions connect through a USB adapter. The SKU is now 43536 with the #43513 USB Bluetooth Smart adapter in ASCII mode; the price is a 43506 proxy (UNVERIFIED) (S-P4, I-P6). |
| 23 | ME203E 220 g x 1 mg RS232 $2,125.30; MT-SICS 9600 8N1 | fishersci extract; GitHub driver README | U | U | U | U | Price src UNVERIFIED; FM-12 |
| 24 | IEC 62471 Exempt IR 100 W/m² as irradiance | PMC13196475 (read, secondary) | C | U | C | C | none |
| 25 | SFH 4050 9 mW/sr at 20 mm: 22.5 W/m² per LED | datasheet extract; E = I/d² | - | C | C | C | none |
| 26 | Eye tracking: none; Neon 1.8°, Core 0.6°; parallax 0.05-0.095° | data records | C | C | C | C | INDICA/SPAAM attribution corrected (claim 11); slip term now added to 0.504° |
| 27 | ML2 and HL2 end-of-life dates | research note | C | U | C | C | none |
| 28 | asr_noise_dba 88 | derived from records | C | C | C | C | none |
| 29 | Private check 63.6 / 95.9 / 42.1% / none / $9,617 | worker run | C | C | U | C | Fixer's same-day rerun gives 62.1 / 95.9 / 42.1%. The difference comes from a concurrent `model.yaml` change. |
| 30 | Sim fall from lost torque_inlb / pipette_volume coverage | worker what-if | - | C | C | C | none |
| 31 | 88.8% of BOM dollars grade 1.0; BOM grade 0.944; 19.7% read directly | calc check | C | C | C | C (as computed) | The share rested on URL-first extract prices (I-P1). Now 22.4%, BOM grade 0.597. |
| 32 | Every cited data record exists | grep | - | - | C | C | none |
| 33 | 21 new hifi-parts records, unique ids | data/hifi-parts.yaml | - | C | C | C | Norbar id renamed (no outside references) |
| 34 | Lensabl $97 per order; both pairs edged into one printed frame | lensabl extract | U | - | - | **R** | One set per frame (FAQ extract); $97 is a starting price. Two carriers; eye side in polycarbonate (S-P7). |
| 35 | DMHYX0060FHNA ($1,099) publishes no optics type, T or eye luminance | store page | C | - | - | C | none |
| 36 | Worker summary: "13 ai.channels values ASSUMED, 3 at 0.5"; "6 head-mass items" at zero | worker report | - | R | - | **R** | The fixer recounted the original params: 13 channel leaves in all, 10 ASSUMED and 3 at 0.5; 5 zero-grade mass.head leaves. After the fix: 3 channel values ASSUMED, 4 head-mass leaves ASSUMED. |

Totals of fixer verdicts: **24 confirmed, 8 refuted, 4 unverifiable**.

## Rule changes

none

## Fixes made

Lens problems are cited as S-Pn, E-Pn and I-Pn, in each lens's order.

### Registration (S-P1, S-P2, E-P12, I-P3)

- `tracking.motion_to_photon_ms` is 46.7: the 30 ms floor plus one buffered 16.7 ms frame in the converter and driver chain. The note cites the measured 44.6-47.05 ms of the Rift DK2 (Seo et al. 2017, PMC5470788, read by the fixer).
- `prediction_residual` is 0.31: 0.133 x 46.7/20, a derived value.
- The new `lavalle` record spec is `prediction_residual_constant_rate_46_7ms`.
- R-DSP-7 is 0.504°, credit 0.80.
- Design §6 adds the sensitivities (30 ms gives 0.31; constant acceleration at 30 ms gives 0.277; at 46.7 ms, 0.47), break-evens of 28 and 34 ms, and a mitigation list.

### Tracking sources (I-P4, S-P8, S-P14, E-P13, E-P14)

- calib_err cites the record spec at grade 0.5 (was the URL at 1.0).
- rcICP: record name and notes corrected (Moser & Swan 2016, INDICA, visor conversion, IQR > max).
- TopoTag: notes say relative error; Table 4 jitter added as specs.
- FM-3 measures absolute error; FM-4 adds re-don and goggle-swap checks.

### Binocular input (E-P1)

- New kill fact a6.
- Side-by-side 3840x1200 with no buffering is a purchase condition (build step 1).
- Mirror-only boards (4.07° parallel, 1.0° toed in) are added to the sensitivities.
- FM-5 checks per-eye disparity.

### Runtime (E-P2, I-P7)

- `power.battery_wh` is 99.75 per bank, citing `data/hifi-parts.yaml#anker-prime-26k-a110a.battery_wh` (UNVERIFIED).
- R-WER-2 is 2.49 h; the pair runs 4.99 h.

### Hot swap (E-P5)

- The idle-bank auto-off failure and its brown-out are written up.
- FM-8 pulls the active bank after the standby bank has idled ≥ 30 min.
- Mitigations: a bleed load or a UPS board.
- `power.hot_swap` is contingent on FM-8.

### Z87.1 and safety (E-P3, I-P9)

- §8 states that the goggle's rating does not cover the glass and rigid parts inside it.
- The eye-side -2.00 D lens is polycarbonate or Trivex with CT ≥ 2.0 mm. Its Fresnel factor of 0.900 is applied to T (now 0.610) and to eye luminance (now 630 nit).
- FM-1's criterion is no contact in a lab Z87.1 high-velocity and high-mass test with the head unit installed, plus a static gap larger than the deflection. The test-lab cost is open question 10.
- The goggle swap happens only in a designated area.
- The `safety.z87` note says "without gaps" is not shown until FM-1.

### Heat and fog (E-P4)

- New FM-21: 60 min at 25 °C and 35 °C. The 43 °C limit is marked "recall: verify".
- Luxonis's 50 °C ambient and 105 °C shutdown, read by the fixer, are in the text.
- The DM-ADTTR-019's 0-40 °C rating is a catch.

### JetPack (E-P6, S-P12, E-P16)

- New kill fact g2b covers the J401 R39.2.0 BSP and the CSI regression (extracts) and the IMX519 driver on L4T 35.x.
- JetPack 6 fallback: 10.2 tok/s with llama.cpp, 21.6 with MTP decoding.
- At MAXN the path would be about 1,155 ms.
- Prompt-length headroom: about 600 text tokens.
- FM-20 runs at 25 W with the real prompt.

### Fast-path latency (I-P2)

- `latency.fast.ocr` is 130 ms, derived from the PP-OCRv6 tiny record.
- `latency.fast.vote` is 111.1 ms, one 9 fps frame.
- R-AI-1 is 383 ms, credit 0.82. This has no effect on the simulated rows.

### Optics geometry (E-P10, E-P11, E-P15, S-P10, S-P11)

- The world lens is now 54x45 mm, and lens mass is 12 g (derived; lens densities are recall).
- fov_v_deg 25.8 is added, so FOV is 47.6°.
- The world residual is +0.048 D with x1.025 magnification.
- IPD coverage is 55-73 mm at zero slip margin, with the eyebox orientation going to FM-19.
- Lenses are per user, with Prentice decentration in FM-19.
- virtual_image_m is UNVERIFIED with the "@ 3 m" caveat.

### Ramp shade (S-P6)

- The S3971HS transmittance is 0.15, citing Honeywell's Uvex lens-tint trifold (fixer search extract, UNVERIFIED).
- `dimming_min_transmittance` is 0.119 and states the category-3 assumption.
- The category-2 case (CR 1.28, fail) is in c5.

### Lensabl and Uvex records (S-P7, S-P13, E-P17)

- Two carriers.
- "Starting at" pricing, with AR and polycarbonate not confirmed.
- Vendor is PIP.
- S3971HS head_worn is true.
- ca.pipglobal.com is named as an open question.

### Norbar (S-P4, I-P6)

- The record is renamed `norbar-nortronic-43536`, with radio and live_interface specs: ASCII mode over the #43513 USB Bluetooth Smart adapter (handbook 34472 extract, UNVERIFIED).
- The BOM, params `connected_tools[0]` and design §2 and build step 8 are updated.
- The #43513 is in the small-parts line.

### Shokz mass (S-P5, E-P8)

- `mass.head.audio_headset` is 35 g from https://shokz.com/pages/opencomm2 (search extract, UNVERIFIED).
- It is removed from FM-2's "Replaces" list.

### Extract-price grading (I-P1)

- Twelve `price_src` values are now `UNVERIFIED: search extract of <URL>`: StarTech, Lensabl, Newport, Edmund, both Arducam, S3970HS, Anker, Pololu, Adafruit, AX210 and ME203E. The Norbar proxy price and the J4012 BOM source are also `UNVERIFIED:`.
- The header comment says so.
- Each extract-priced BOM line's note starts "UNVERIFIED search-extract price".

### Missing BOM parts (E-P7, I-P10)

- One line, "Small parts not yet priced", at $300 with an ASSUMED source and open question 6. It lists the #43513, the USB-RS232 adapter, the 2 m USB 3 cable, the 15 V→5 V supply, the DC pigtail, the Ethernet cable, a splash pouch, tags, the stylus and hardware.
- Total $9,916.98, margin $83.
- Break-even: R-BUD-1 fails if the driver quote plus small parts exceed $1,084.

### Channels (E-P9, S-P3, I-P11, I-P8)

All channel values now cite `data/perception-channels.yaml` where a record supports them:

| Value | Before | After |
|---|---|---|
| voice compliance | 0.9 | 0.74 (WHO checklist audit; "next" is navigation, not sign-off) |
| step recall | 0.85 | 0.816 (with a note on the 20.4 s delay) |
| step fp_per_min | 0.03 | 0.064 (program step rate) |
| well sigma_mm | 1.0 | 2.84 |
| zone fp_per_min | 0.01 | 0.32 |
| count min_px | 12 | 14 (tiled; the design tiles at count gates) |
| detail min_px | 10 | 14 (derived lower bound) |
| detail fp | 0.02 | 0.074 |
| count fp | 0.02 | 0.05 (ASSUMED, the low end of the research note's range) |
| `well_alerts` | true | false (derived: 2.84 mm exceeds the ~1.6 mm per-event bound) |
| ask/cue severities | research note | ASSUMED FM-17 (the note gives no value) |

tool.p and zone.recall stay ASSUMED, with notes.

### Name

The design name says "Z87.1 OTG goggle", not "Z87+".

## Rejected review points

1. **I-P5: set step.recall to ASSUMED 0.85 because of the 20.4 s delay.** Rejected. A published recall exists, 0.816 (`data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall`). Replacing it with an invented, higher 0.85 would raise the claim and drop the evidence.
   - The delay is a simulator modelling gap: `path: fast` uses compute latency only. It is not a reason to discard the value.
   - It is documented in the params note and as design catch 12, and raised as an `assistant/` issue.
   - S-P3's alternative (cite `industreal-dataset.psr_f1_b3_errors` at 1.0) was not taken either. The perception-channels record is the program's mapped channel record, and F1 read as recall is an approximation.
2. **I-P3: keep prediction_residual 0.13 at 46.7 ms, giving 0.314°.** Rejected in part. MTP 46.7 was applied, but I-P3's own note says the constant-rate ratio grows with the horizon (LaValle: constant-rate error ∝ t², unpredicted error ∝ t). Keeping the 20 ms ratio at 46.7 ms understates the lag term, so 0.31 was used and the total is 0.504°.
3. **S-P1: residual 0.195 at an MTP of 30.** Rejected in part. Scaling was applied, but S-P2 shows that 30 ms is a lower bound. With one buffered frame in the chain the design contains, scaling to 46.7 ms is the consistent choice. The 30 ms case remains as a sensitivity row.
4. **S-P2 option (a): keep MTP 30, labelled as a lower bound.** Not taken. The scored value should be the expected value, not the best case. The integrity and engineering lenses agree.
5. **E-P12: break-even at 40 ms.** Corrected rather than applied. 40 ms holds only with the unscaled 0.13 ratio. With horizon scaling the break-even is 28 ms (constant-rate) or 34 ms (constant-acceleration), and design §6 gives those.
6. **I-P11 (first half): keep audio_headset ASSUMED.** Rejected. Acceptance (2) allows ASSUMED only where the vendor publishes no value, and Shokz publishes 35 g (two lens extracts). It is now an UNVERIFIED vendor value.
7. **I-P11 (second half): voice.compliance → ASSUMED with the "next" note.** Partly rejected. The note was applied, but a record (`chan-voice-checklist-audit.compliance` 0.74) now exists and supports a value. It is cited instead of an invented ASSUMED value.
8. **I-P6: tag the NorTronic live_interface CONFLICT and keep the 43506.** Superseded. The fixer's search found two Norbar documents (catalogue 07436, operator handbook) that agree: 43506 is 915 MHz and 43536 is BLE. Only a reseller's listing says otherwise, so the SKU was changed rather than flagged.
9. **S-P6: tag S3971HS transmittance ASSUMED unless a Honeywell or PIP tint chart is found.** Its condition was met. A Honeywell Uvex tint document (extract) gives about 15% for standard gray, so it is UNVERIFIED 0.15 with "not stated for the S3971HS".
10. **E-P7: price every missing part with a URL (grade ≥ 0.5).** Not possible within the fixer's search budget (≤ 4; 3 were used on the Norbar SKU, the S3971HS VLT and the #43513 price, which found none). I-P10's fallback was used: one ASSUMED allowance line. This leaves acceptance (3) unmet, which is listed under Issues left.

## Checks

| Command | Result |
|---|---|
| `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))"` on `designs/hifi/params.yaml` and `data/hifi-parts.yaml` | OK |
| BOM sum | 21 lines, $9,916.98; grade-1.0 dollars $2,226 (22.4%); BOM grade 0.597; one line below 0.5 (the small-parts allowance, 0) |
| `python3 -m calc.sources` | `0 source errors; 453 data records` |
| `python3 -m pytest -q` | `53 passed` |
| `export ARGLASSES_OUT=$(mktemp -d) && python3 -m assistant.sim.run --tier hifi --runs 100 && python3 -m eval.score --quiet` | HiFi **58.4**, claimed 92.5, evidence 46.2% (14/79 at 1.0), hard fails none, BOM $9,917 |
| Bare-leaf and ASSUMED audit of params | Only `revision` is bare. ASSUMED leaves: display 0, tracking 0, mass.head 4 (FM-2), power 4 (FM-8). Each is a numbered FM. |

The private run was repeated in the repo after installing the files. It matches the scratch-copy run exactly. Output is in a scratchpad directory, not `eval/`.

Per-requirement changes against the same-day baseline (value, credit, evidence):

| Req | Before | After |
|---|---|---|
| R-AI-1 | 142 ms, 1.00, 0.40 | 383 ms, 0.82, 0.43 |
| R-AI-4 | 0.923, 1.00 | 0.895, 0.99 |
| R-AI-5 | 0.842, 0.98 | 0.814, 0.92 |
| R-AI-6 | 0.14 /h | 0.58 /h (credit 1.0) |
| R-AI-7 | 3.67 /h | 4.23 /h |
| R-AI-8 | 0.867, 0.92 | 0.838, 0.84 |
| R-BUD-1 | $9,617, ev 0.94 | $9,917, ev 0.60 |
| R-DSP-1 | 48.7° | 47.6° |
| R-DSP-5 | 0.625, 0.81 | 0.610, 0.78 |
| R-DSP-7 | 0.282°, 1.00, ev 0.62 | 0.504°, 0.80, ev 0.50 |
| R-WER-1 | 373 g, 0.14 | 380 g, 0.10 |
| R-WER-2 | 4.99 h, 1.00 | 2.49 h, 0.75 |

Simulator evidence for the sim rows rose from 0.30 to 0.36.

Top gaps after the fix:

| Req | Gap | Kind |
|---|---:|---|
| R-AI-5 | 4.2 | performance |
| R-DSP-7 | 4.0 | performance |
| R-AI-4 | 3.9 | performance |
| R-WER-1 | 3.8 | performance |
| R-BUD-1 | 3.0 | evidence |
| R-AI-6 | 2.9 | evidence |

Channel what-ifs (single seed-7 runs in a scratch copy; table in design §15):

- Restoring all worker channel and latency values reproduces the baseline exactly (0.923 / 0.842 / 0.14).
- The largest single drops come from the well and count/detail changes.
- Raising step fp to 0.38/min would *raise* before-commit to 0.827. This is the simulator flaw, and it was not used.

Housekeeping: the fixer briefly copied scratch files into a pre-existing shared scratchpad `fix/` directory, then moved them to its own directory. Same-named stale files of another agent there may have been overwritten. Nothing in the repo was affected.

## Issues left

1. **Evidence is 46.2%, below 50% (acceptance 6).** There are 79 leaves at about 36.5 grade-points; 50% needs 39.5, so +3.0 points are required, for example six leaves from 0 to 0.5 or three from 0 to 1.0.
   - Candidates: the driver-board mass and power from the quote; the frame mass from the print CAD; cable masses from vendor pages; the J4012 power from a primary Seeed or NVIDIA page; tool.p if Norbar publishes a delivery spec.
   - Acceptance: the private run shows evidence ≥ 50% with no merged leaves and no new ASSUMED value.
2. **BOM grade-1.0 share is 22.4% (target ≥ 80%), and one line grades 0 (acceptance 3).**
   - Read primary price pages: www.norbar.com is allowed but answers 403; www.seeedstudio.com is allowed but behind Cloudflare. Or obtain written quotes for the NorTronic 43536, ME203E and J4012 ($5,471, 55% of dollars).
   - Price each small part to replace the $300 allowance.
   - Acceptance: the calc BOM check gives ≥ 80% of dollars at 1.0, every line ≥ 0.5, and a total ≤ $10,000.
3. **The binocular driver board is quote-only.** Its price, side-by-side mode, buffering, mass and power are unknown.
   - Acceptance: a quote record in `data/hifi-parts.yaml` with a grade-1.0 price; kill fact a6 closed (side-by-side, ≤ 1 frame of buffering); the total re-checked against the $1,084 break-even.
4. **R-DSP-7 misses (0.504°).**
   - Acceptance: FM-5 measures MTP and the residual on the built chain, and `registration_err` ≤ 0.3° with measured inputs. Otherwise a rev-2 display chain with a direct DP input and late warp brings MTP to ≤ 28 ms (constant-rate) or ≤ 34 ms (constant-acceleration).
5. **Safety FMs must run before anyone wears it.**
   - FM-1: lab Z87.1 impact with the head unit installed, plus seal.
   - FM-21: heat and fog.
   - Acceptance: logged MEASURED results in the repo; `safety.z87` keeps true only if FM-1 passes.
6. **The JetPack split (g2b).**
   - Acceptance: FM-20 runs the IMX519 at 4656x3496 and Qwen3-VL-4B TensorRT-Edge-LLM together on one JetPack 7.2 image on the J4012 at 25 W, with the VLM path ≤ 1.5 s. Otherwise the fallback runtime's R-AI-2 is recomputed.
7. **Head mass is 380 g (R-WER-1 credit 0.10).**
   - Acceptance: rev 2 has mass.head ≤ 300 g with FM-2 measured values, for example a board-level stereo module or a lighter Z87.1 protector for aviation-only work.
8. **Simulator flaws (owner: `assistant/`).**
   - (a) `path: fast` ignores step-recogniser delay (20.4 s for the cited recogniser).
   - (b) A higher step `fp_per_min` raises before-commit catch.
   - (c) Connected-tool kinds have no value range, so AM-1's 150 lbf·ft is credited to a 147.5 lbf·ft wrench.
   - Acceptance: tests show (a) a per-channel delay modelled, (b) the before-commit rate not increasing with step fp, and (c) out-of-range tool readings not credited.
9. **The scorer counts the bare `revision` as a grade-0 leaf (owner: `eval/`).**
   - Acceptance: `eval/score.py` evidence() skips `revision` (and `name`), with a test; the integrator logs the rule.
10. **Cross-track grading of extract prices.** HiFi now stores extract prices as `UNVERIFIED: search extract of <URL>` (0.5). `data/lofi-parts.yaml` stores them as bare URLs (1.0).
    - Acceptance: the integrator logs one rule in CYCLE.md or data/README.md, and `calc.sources` lint flags a URL price_src followed by "(search extract".
11. **Dependency on `data/perception-channels.yaml`**, which is untracked and owned by perception-channel-records.
    - Acceptance: integrate both items in the same commit; `calc.sources` reports 0 errors afterwards.

## Follow-ups

For data owners (not done here; the item does not own these files):

- **`data/sensing-compute-power.yaml#shokz-opencomm2`:** add mass_g 35 (https://shokz.com/pages/opencomm2, search extract, UNVERIFIED) and a sourced price for the $199. Acceptance: HiFi `audio_headset` can cite the record spec; calc.sources reports 0 errors.
- **`data/sensing-compute-power.yaml#seeed-recomputer-j4012`:** set price_usd with a CONFLICT note. Seeed lists $1,451.99 ($1,408.43 sale) and RobotShop US $1,668.18 (both search extracts). Acceptance: the BOM can cite `.price_usd` within 5%.
- **`data/sensing-compute-power.yaml#norbar-nortronic` (parent):** note that 43506 is 915 MHz and 43536 is BLE, and that the Bluetooth versions connect through the #43513 USB adapter (catalogue 07436 and handbook extracts). Acceptance: the note is present; lint passes.
- **`data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna`:** apply the worker's additions (fov_h 42.4, fov_v 26.5, luminance 700, eyebox 9x10, exit pupil 22, mass 25, refresh 60, ppd 45.3), plus a note that H/V are a linear split of the 50° diagonal and that "105 in @ 3 m" may be a screen-size equivalent. Acceptance: calc.sources reports 0 errors.
- **`data/optics-components-diy.yaml#stack-hifi-a-2x-arm-105` and `#displaymodule-arm-105`:** mark them not in the store listing on 2026-12-04. Acceptance: availability changed, with a note.
- The worker's other follow-ups stand: OAK-D SR mass src and power; IMX519 FOV 66x49.5; IEC 62471 secondary source; FM-1 and FM-5 first; rev-2 mass.
- **Integrator:** decide the extract-price convention (issue 10) and whether an ORed bank pair can ever count as "one battery" for R-WER-2. If so, log it as a rule change with a source; this fix assumes not.

## Open questions

1. Driver board: what are the DMGTX binocular board's quote and lead time? Does it take a side-by-side 3840x1200 or two-input stream, and does it buffer a frame? What are its mass and power?
2. Uvex Stealth OTG: what are its internal clearance, the S3971HS VLT and USD price, and does this SKU carry the Z87+ and D3 marks? Hosts that would verify: **ca.pipglobal.com** (PIP spec sheets) and **sps.honeywell.com**, neither allowed.
3. Lensabl (**lensabl.com**, refused): will it, or a local lab, edge into a printed PA12 carrier, and what do polycarbonate/Trivex and AR add?
4. Is there an IMX519 driver and a Seeed J401 BSP for JetPack 7.2? **www.seeedstudio.com** and **www.arducam.com** answer 403 to curl.
5. Norbar (**www.norbar.com** answers 403 and its PDF URLs 404): what are the NorTronic 43536 US price and the #43513 adapter price, and is a GATT profile available?
6. What does each small part cost (the $300 allowance)?
7. J4012 market price: Seeed $1,451.99 or RobotShop US $1,668.18?
8. DMGTX datasheet (panel power, eyebox orientation, image distance): it is on **cdn.shopify.com**, which the proxy refuses.
9. Does DisplayModule's $149 DM-ADTTR-028 HDMI-to-dual-LVDS board (listed for the DM-OLEDC070-661 only) support the ECX343? It would save about $650 and may remove a buffered frame.
10. What does a test lab charge for Z87.1 high-velocity and high-mass impacts on the goggle with the head unit installed?
11. Rift DK2 comparison (Seo 2017) aside, is there a published MTP for an HDMI → USB-C DP → LVDS micro-OLED chain?
