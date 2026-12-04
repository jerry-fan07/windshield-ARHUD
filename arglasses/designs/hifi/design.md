# HiFi rev 1 "Bench-Ramp": a buildable binocular design for $9,917

This is a binocular see-through head unit and a belt computer. It uses:

- two DisplayModule DMGTX0068WUNA 50° array-waveguide engines;
- a -2.00 / +2.00 D push-pull lens pair, which puts the overlay at the 45 cm work distance. The eye-side lens is polycarbonate (or Trivex), so it also shields the eye from the glass waveguide;
- an OAK-D SR global-shutter stereo camera with an IMU, which tracks AprilTags on the plate or fixture;
- an IMX519 16 MP autofocus camera for reading labels;
- a Jetson Orin NX belt unit (owned reComputer J4012), which runs detection, OCR, ASR and a Qwen3-VL-4B VLM fully offline;
- two worn 99.75 Wh banks, ORed for hot swap;
- a certified Uvex Stealth OTG Z87.1 goggle over the whole head unit. A gray goggle of the same model is swapped in before going onto the ramp.

Every number below is graded in `designs/hifi/params.yaml`. FM-n refers to the numbered first measurements in section 11. Section 15 lists what the cycle-1 red-team fix changed and why each claimed value fell.

## 1. Budget (market price, owned items included)

The ramp dimmer, the on-prem VLM host and the eye tracker are deliberately $0 (see section 3).

| Group | Parts (BOM lines) | USD | Price grade |
|---|---|---:|---|
| Optics pair | 2x DMGTX0068WUNA $899 (store JSON read); USB-C binocular driver board $701 (quote only, proxy); DM-ADTTR-019 HDMI→USB-C $99 (read) | 2,598.00 | 1.0 / 0.5 / 1.0 |
| Near-focus lenses | 2x Lensabl single-vision pair, $97 "starting at" each: -2.00 D polycarbonate/Trivex (eye side) and +2.00 D CR-39 54 x 45 mm (world side) | 194.00 | 0.5 (search extract) |
| Dimmer | Uvex Stealth OTG S3971HS **gray** goggle, swapped in for the ramp (price proxy) | 30.38 | 0.5 |
| Tracker | Luxonis OAK-D SR (2x OV9782 global shutter, BMI270 IMU) | 329.00 | 1.0 |
| **Eye tracking** | **None**: per-user SPAAM stylus calibration plus a near virtual image (decision below) | 0.00 | n/a |
| World camera | Arducam B0371 IMX519 AF $24.99 + LAN extension kit for Orin NX $49.99 | 74.98 | 0.5 (search extracts) |
| Compute | reComputer J4012 Orin NX 16GB, **owned=true, at market price** $1,668.18 (highest figure seen; CONFLICT, see g1); Intel AX210 kit $27.99 | 1,696.17 | 0.5 (search extracts) |
| On-prem VLM host | None: Qwen3-VL-4B INT4 runs on the belt Orin NX (6,023 MB, 31.7 tok/s) | 0.00 | n/a |
| Batteries | 2x Anker Prime 26K 99.75 Wh $229.99; Pololu #5398 ideal-diode pair $9.95; 2x Adafruit HUSB238 $5.95 | 481.83 | 0.5 (search extracts) |
| Audio | Shokz OpenComm2 boom-mic headset | 199.00 | 0.5 (record recall) |
| Connected tools | Norbar NorTronic **43536** BLE wrench $1,677.95 (proxy: the 915 MHz 43506's price); Mettler Toledo ME203E RS232 balance $2,125.30 | 3,803.25 | 0.5 (proxy / search extract) |
| Protector | Uvex Stealth OTG S3970HS clear, Z87.1 | 30.38 | 0.5 (search extract) |
| Frame/CAD and cables | MJF PA12 frame and two lens carriers, 3 iterations (derived $144); StarTech 2 m USB-C 100 W 4K60 $35.99; CAD in-house $0 | 179.99 | 0.5 / 0.5 |
| Small parts (not yet priced) | Norbar #43513 USB Bluetooth Smart adapter, USB-RS232 adapter, 2 m USB 3 cable for the OAK-D SR, 15 V→5 V 3 A USB-C supply for the DM-ADTTR-019, DC pigtail, Ethernet cable, J4012 splash pouch, AprilTag targets, SPAAM stylus, hardware | 300.00 | 0 (ASSUMED allowance) |
| **Total** | 21 BOM lines | **9,916.98** | 22.4% of dollars grade 1.0; BOM grade 0.60 |

The cap is $10,000, which leaves a margin of **$83**. R-BUD-1 (hard) fails if the driver-board quote plus the small parts exceed $701 + $300 + $83 = $1,084. Request the driver-board quote and price the small parts before ordering anything else. The J4012 is priced at the highest figure seen; at Seeed's own $1,451.99 list (search extract) the margin would be $299.

Price evidence:

- Read directly with curl on 2026-12-04: $2,226 (22.4%): the two engines, the adapter, and the OAK-D SR record's store URL.
- Every other price was seen only in a search-engine extract of a vendor page the sandbox cannot fetch. Those prices now carry `UNVERIFIED: search extract of <URL>` and grade 0.5, like the specs from the same extracts. Before the cycle-1 fix they were stored URL-first and graded 1.0, which gave "88.8% of dollars at grade 1.0". That figure was not honest, and acceptance (3)'s 80% is not met.
- The $300 small-parts allowance is ASSUMED and grades 0.

### Eye-tracking decision: none

Gaze cannot close registration, and the parallax that eye tracking would fix is small at a near virtual image.

**Cost.**

- Pupil Neon starts at EUR 6,250 (item brief; the record `pupil-labs-neon` has no price). Adding it to this BOM's $2,598 optics path and $1,668 compute passes $10,000 at any rate above 0.92 USD/EUR.
- A DIY IR rig (`pupil-core-diy-ir`) costs little, but its accuracy is not published, and it adds an IR illuminator next to the eye (section 8).

**Accuracy.** Gaze accuracy is worse than the 0.3° R-DSP-7 budget:

| Source | Gaze accuracy | Ratio to the 0.3° budget |
|---|---|---|
| Neon (`data/sensing-compute-power.yaml#pupil-labs-neon.gaze_accuracy_deg`, UNVERIFIED) | 1.8° | 6x worse |
| Pupil Core (`#pupil-labs-core.gaze_accuracy_deg`, UNVERIFIED) | 0.6° | 2x worse |

Registration needs the eye's position more than its gaze direction, so this comparison is loose; the parallax numbers below carry the decision. Among published OST calibrations (rcICP Table 3, which compiles different studies and HMDs), the eye-tracking-based INDICA reaches 14.49 arcmin = 0.24°. That is worse than stylus SPAAM (Moser and Swan 2016) at 9.57 arcmin = 0.16° (`data/hifi-parts.yaml#rcicp-ost-calibration-benchmark`).

**What registration loses without eye tracking.**

1. **No dynamic eye-position correction.** A 3 mm eye or frame slip shifts the overlay by:
   - 0.05° for a virtual image at 0.45 m and an object at 0.40 m;
   - 0.095° for an object at 0.60 m (`data/display-human-factors.yaml#stat-eye-position-parallax-error`).
   This rev places the image at 0.44 m, so the error is about the same. Added in quadrature to the 0.504° budget, it gives 0.507-0.513°. Slip after calibration is measured in FM-4.
2. **No gaze-intent signal for the assistant.** It cannot know which well or fastener the user is looking at.
3. **SPAAM must be repeated at each donning** and after a goggle swap. This takes about 1-2 min (FM-4).

## 2. What and why

| Requirement | How this design meets it |
|---|---|
| R-DSP-1/-2: 45° FOV and 35 ppd | The DMGTX0068WUNA is the 50°, 1920 px engine found in the DisplayModule store. The DMHYX0060FHNA ($1,099) publishes no optics type, see-through T or eye luminance. The 40° ARM-105 that `stack-hifi-a-2x-arm-105` relied on is no longer in the 278-product store listing (read 2026-12-04). |
| R-DSP-6: near focus | A push-pull pair moves the overlay to about 0.44 m without changing the world. |
| R-DSP-7: registration | AprilTags on the plate or fixture are tracked by a global-shutter stereo camera with an IMU, and a stylus SPAAM calibration is done per user. The honest budget **misses** 0.3° (0.504°, section 6); the mitigation is to cut motion-to-photon latency. |
| R-AI-3: offline | An on-device VLM is benchmarked by NVIDIA on exactly this module. |
| R-SAF-1: Z87.1 | It is met only by wearing a certified goggle over everything. A custom frame cannot claim Z87.1. |
| R-BUD-1 | The two connected tools take 38% of the budget. They are what makes R-SNS-5 and the tool channel real. |

### Connected tools

Both tools are live, not record-only. Each is a `connected_tools` entry in params.yaml.

| Tool | ref_id (parent record) | kinds | Live interface | BOM line |
|---|---|---|---|---|
| Norbar NorTronic **43536**, 1/2 in, 20-200 N·m (14.75-147.5 lbf·ft), Bluetooth LE | `norbar-nortronic`; SKU record `data/hifi-parts.yaml#norbar-nortronic-43536` | `{v: [torque_ftlb], src: data/hifi-parts.yaml#norbar-nortronic-43536, tag: UNVERIFIED}` | "ASCII mode" through Norbar's USB Bluetooth Smart adapter #43513, read as a USB serial stream on the J4012 (handbook 34472, search extract). Direct BLE from the AX210 only if Norbar supplies the GATT profile (one search extract says "on request"). Norbar documents (search extracts) list the same-range **43506** as the 915 MHz radio version, which the worker had picked: it cannot talk BLE. | $1,677.95 (43506 price as a proxy) |
| Mettler Toledo ME203E, 220 g x 1 mg | `mettler-toledo-mt-sics`; SKU record `data/hifi-parts.yaml#mettler-toledo-me203e` | `{v: [mass_g], src: data/hifi-parts.yaml#mettler-toledo-me203e, tag: UNVERIFIED}` | RS-232 MT-SICS at 9600 8N1, CR LF, with stable/immediate weight commands, from an open-source driver README (raw.githubusercontent.com/Atlantis-Software/mt-sics). That this model answers MT-SICS is FM-12. | $2,125.30 |

The tool channel's `tool.p` 0.99 holds only if a step stays open until its reading arrives, or the tool buffers and resends (research/perception-channels.md F8). The engine is configured to gate the torque and mass steps on the reading.

**Record-only and not listed:**

- Gilson PIPETMAN M Connected and Sartorius Picus 2: no public live API was found.
- Snap-on ConnecTorq: no public API.
- Atlas Copco Saltus: Open Protocol through an industrial controller, priced on quote.

**Kinds no tool covers:**

- `torque_inlb` (AM-2, 25 lbf·in: below the 43536's range);
- `pipette_volume` (WL-1, WL-2);
- `ph` (WL-4).

## 3. Alternatives considered

| Option | Why not (numbers) | Source |
|---|---|---|
| Magic Leap 2 as the base ($3,999 reseller) | End of life: resellers until 2026-12-31, support ends 2027-12-31. z87 is false. | `research/enterprise-ar-headsets.md` (Summary, F1); `data/enterprise-ar-headsets.yaml#magicleap-ml2` |
| HoloLens 2 / Industrial ($3,500 / $4,950) | Production ended Oct 2024; updates stop 2027-12-31. 566 g. | `research/enterprise-ar-headsets.md` F1; `#microsoft-hololens-2` |
| 2x ARM-105 (stack-hifi-a) | Not in the store listing on 2026-12-04, so not buildable. 40° anyway. | store JSON read; `data/optics-components-diy.yaml#stack-hifi-a-2x-arm-105` |
| ARM-101 binocular kit ($2,699, kit includes a driver) | 30° diagonal: fails R-DSP-1 (target 45, zero 25). | `data/optics-components-diy.yaml#displaymodule-arm-101.fov_diag_deg` |
| DisplayModule DM-ADTTR-028 HDMI→dual-LVDS adapter ($149, read) instead of the quoted USB-C board + DM-ADTTR-019 ($800) | Listed only for the DM-OLEDC070-661 1920x1080 panel, not the DMGTX's ECX343. Would save about $650 if DisplayModule confirms ECX343 support (open question 9). | https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1 (read 2026-12-04) |
| Electrochromic or LC dimmer film | EC clear state about 0.6 caps R-DSP-5 below 0.5 with the waveguide; response about 5 s. The LC-Tec ND212-AR clear state is 0.125. No buyable eyewear-size dimmer was found. | `data/optics-components-diy.yaml#stat-ar-dimmer-ec-vs-lc`, `#lc-tec-polarview-nd212-ar` |
| On-prem VLM host: AGX Orin dev kit $3,499 | $9,917 + $3,499 is over the cap. It is kept as the upgrade if GPU contention on the NX is measured (FM-10). | https://developer.nvidia.com/embedded/faq (read) |
| Pupil Neon or DIY IR eye tracking | See section 1. | — |
| NorTronic 43537 (33-330 N·m, covers 150 lbf·ft; BLE per the catalogue extract) | $2,506.94: with the balance the total is about $10,746. | `data/hifi-parts.yaml#norbar-nortronic-43536` notes |
| Connected pipette (Gilson PIPETMAN M Connected, Sartorius Picus 2) | No public live API found. Record-only, so not listed as a live tool. | `data/sensing-compute-power.yaml#gilson-pipetman-m-connected`, `#sartorius-picus-2` |
| Snap-on ConnecTorq, Atlas Copco Saltus | No public API, or controller-only Open Protocol with an industrial quote. | `#snap-on-connectorq`, `#atlas-copco-saltus-mwr-ta` |

## 4. Block diagram

```
 HEAD (inside the Uvex Stealth OTG goggle, Z87.1)                   BELT
 +---------------------------------------------------+              +-----------------------------------------+
 | world <- goggle lens (clear S3970HS / gray S3971HS)|              | reComputer J4012 (Orin NX 16GB, 25 W)   |
 |   +2.00 D CR-39 lens 54x45 mm (carrier 2, ~27 mm)  |   USB-C 2 m  |  HDMI -> DM-ADTTR-019 -> USB-C DP Alt   |
 |   DMGTX waveguide (L, R), 22 mm eye relief         |<-------------|  (side-by-side 3840x1200 needed: a6)   |
 |   -2.00 D polycarbonate lens (carrier 1, ~15 mm)   |              |  YOLO26 + PP-OCR + Whisper + Qwen3-VL-4B |
 | 2x engine 47x22x19 mm  <- LVDS <- binocular driver |   USB 3 2 m  |  task-graph engine, policy, logging     |
 | OAK-D SR (stereo GS + BMI270 IMU) ----------------|------------->|  USB-A: OAK-D SR; M.2 E: AX210 (BT)     |
 | IMX519 AF 16 MP -> LAN adapter -------------------|--Ethernet--->|  CSI: LAN adapter -> IMX519             |
 | Shokz OpenComm2 (Bluetooth)  <~~~~~~~~~~~~~~~~~~~~|~~~~~ BT ~~~~>|  AX210 Bluetooth <- Shokz              |
 +---------------------------------------------------+              |  USB-RS232 -> ME203E balance (MT-SICS)  |
                                                                    |  USB #43513 BLE <~~ NorTronic 43536     |
                                                                    | 15 V bus <- Pololu #5398 OR <- 2x HUSB238 <- 2x Anker 99.75 Wh |
                                                                    +-----------------------------------------+
```

## 5. Kill-fact table (a)-(g)

S = sourced (link or record). FM = first measurement, with its procedure in section 11.

| # | Kill fact | Value | Status |
|---|---|---|---|
| a1 | Optics availability | DMGTX0068WUNA $899, available; lead time not published | S: store JSON read 2026-12-04, https://www.displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses. Lead time comes with the driver-board quote (open question 1). |
| a2 | Driver input | LVDS 1920x1200 at 60 Hz, rails 1.8 / 3.3 / -6.6 V. No boxed EVK. "One board can drive both displays" (USB-C input, no PD negotiation). HDMI sources need an HDMI-to-USB-C converter. | S: same page (spec table and FAQ). Board price: quote, with a $701 proxy (`data/hifi-parts.yaml#displaymodule-dmgtx-binocular-driver-proxy`). |
| a3 | Mass | ~25 g per engine ("varies with waveguide shape"); engine 47 x 22 x 19 mm | S: same page |
| a4 | Eyebox and eye relief | 9 x 10 mm² (which side is horizontal is not published); exit pupil distance 22 mm | S: same page; orientation FM-19 |
| a5 | IPD fit | Vendor recommends 64 mm IPD for binocular use. With the engines fixed at 64 mm, each eye may sit ±4.5 mm (or ±5 mm) from its eyebox centre, so the fixed engines cover an IPD of about 55-73 mm (54-74 mm) at zero slip margin. The frame gets ±6 mm slotted engine mounts. | S (64 mm, eyebox); FM-19 (users' IPD vs slot range, eyebox orientation) |
| a6 | **Binocular input mode** | World-locked overlays need each eye to get its own image with the right disparity, so the board must take a side-by-side 3840x1200 (or two-input) stream. 3840 x 1200 x 60 Hz x 24 bpp is about 6.6 Gb/s, within DP 1.2. Whether the quoted board takes it or only mirrors one 1920x1200 image is **not published**. With a mirrored image and parallel engines, an overlay at 0.45 m is off by atan(32/450) = 4.07° per eye; with engines toed in to 0.45 m it is still about 1.0° per eye at 0.60 m. Either fails R-DSP-7. | Open, on the driver quote (open question 1); side-by-side support is a purchase condition (build step 1); FM-5 checks it |
| b1 | Near-focus lenses | Eye side: -2.00 D single vision in **polycarbonate or Trivex, CT ≥ 2.0 mm** (impact shield, section 8). World side: +2.00 D CR-39, edged to 54 x 45 mm so that from 27 mm it covers the eye-side lens's 90° x 80° field. Lensabl edges one set of lenses per frame (FAQ, search extract), so the two pairs go in two printed carriers, each mailed as its own frame. $97 each is the "starting at" price; the material upcharge and AR are not confirmed. | S: `data/hifi-parts.yaml#lensabl-sv-cr39-ar-pair` (search extract, UNVERIFIED) |
| b2 | virtual_image_m | 1/(1/3 m + 2.00 D) = 0.429 m behind the lens, +0.015 m to the eye = **0.44 m**, giving \|1/0.44 - 1/0.45\| = **0.05 D** ≤ 0.6. This reads "105 in @ 3 m" as an image at 3 m. The same vendor's ARM-101 page gives "55 inch@ 3M" together with "optically infinite imaging distance", so "@ 3 m" may only be a screen-size equivalent. If the bare image is at infinity: 0.515 m and 0.28 D, which still passes. | derived, UNVERIFIED reading; FM-6 measures the image distance with a focusable camera |
| b3 | World through the pair | P = P1 + P2 - t P1 P2 = +0.048 D for t = 12 mm (lenses at 15 and 27 mm). The world is magnified about x1.025 through the pair; SPAAM absorbs it inside the lens aperture. The display is minified by 1/(1 + 0.015 x 2) = 0.971, giving 41.3° H x 25.8° V, a 47.6° diagonal in tangent space (46.5 ppd). The vendor's H 42.4 / V 26.5 are a linear split of its 50° diagonal (their own tangent-space diagonal is 48.8°), so the smaller H/V pair is used. | derived |
| b4 | Lens T and mass | Uncoated bounds: polycarbonate n = 1.586 gives 0.9487 per surface, **0.900 per lens**; CR-39 n = 1.50 gives **0.9216 per lens** (indices are recall). AR coatings raise both. Mass: eye side 2 x 1.53 g (30 x 25 mm ellipse, CT 2.0 mm, PC 1.20 g/cm³, recall); world side 2 x 4.64 g (54 x 45 mm ellipse, ET 1.0 mm, CT 2.46 mm, CR-39 1.32 g/cm³, recall); **12.3 g** total. | derived; FM-6 (T), FM-2 (mass) |
| b5 | stack-hifi-a ASSUMED values replaced | virtual_image 0.55 → 0.44 (derived); transmittance 0.80 → 0.610 (derived); dimming 0.15 → 0.119 (derived). That record's ARM-105 is unbuyable (a1). | derived; followup for the data owner |
| c1 | Ramp shade | Uvex Stealth OTG **S3971HS gray**, swapped for the clear goggle before the ramp. Its VLT is **not published for this SKU**. Honeywell's generic Uvex lens-tint trifold gives standard gray at about 15% (search extract, UNVERIFIED), which is ISO 12312-1 category 3. The design uses the category-3 upper bound **0.18**. The worker's earlier 14% came from uvex-safety.com, the German UVEX SAFETY GROUP, a different company. | `data/hifi-parts.yaml#uvex-stealth-otg-s3971hs.transmittance` (UNVERIFIED); `data/display-human-factors.yaml#iso-12312-1-sunglass-categories.transmittance_cat2_min`; FM-7 measures T |
| c2 | Clear T of the protector | 0.92 (uvex clear) | S: `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.transmittance` (UNVERIFIED) |
| c3 | display.dimming_min_transmittance | 0.80 x 0.900 x 0.9216 x 0.18 = **0.119** | derived |
| c4 | display.transmittance (clear product) | 0.80 waveguide x 0.900 PC lens x 0.9216 CR-39 lens x 0.92 goggle = **0.610**: misses R-DSP-5's 0.7. With AR coatings near 0.99 per surface it would be about 0.71. | derived; FM-6 |
| c5 | Ramp contrast | L at the eye = 700 x 0.900 = 630 nit. CR = 1 + 630 / (8000 x 0.119) = **1.66** ≥ 1.4. It is 1.79 at 15%, 1.52 at 23%, and **1.28 (fail)** if the S3971HS were category 2 (T up to 0.43). | derived; FM-7 with a luminance meter on the ramp |
| d | Registration | Budget in section 6: **0.504°, misses** 0.3. It passes only if motion-to-photon stays at about 28 ms (constant-rate prediction) or 34 ms (constant-acceleration prediction), and the 30 ms chain floor is already about that. | 3 of 4 inputs at grade 0.5 (derived or a derived record), 1 derived from UNVERIFIED values; not shown to pass until FM-5 |
| e | IEC 62471 | No head-worn IR illuminator. Corneal IR irradiance from illuminators = 0 W/m² vs the 100 W/m² Exempt limit. | S: OAK-D SR docs (dot projector no, IR no); IMX519 650 nm IR-cut; PMC13196475 (section 8) |
| f1 | Z87.1 protector | Uvex Stealth OTG S3970HS (PIP, formerly Honeywell): ANSI Z87.1 and CSA Z94.3 (search extracts); the "Z87+" mark and D3 are claimed by a Honeywell page extract but not confirmed for this SKU. T 0.92, mass 96 g (CONFLICT: 68 g in another listing). Availability CONFLICT (Zoro: discontinued; Motion: in stock). Clearance is not published. The goggle's rating does **not** cover the rigid and glass parts inside it (section 8). | S (extracts, UNVERIFIED); FM-1 measures clearance, seal and impact with the head unit installed |
| f2 | IP54 (R-SAF-3) | Not rated. The head unit sits under the goggle with gasketed cable exits. The J4012 has a fan and needs a splash pouch. | ASSUMED: FM-14 (IEC 60529 IP5X + IPX4) |
| f3 | Ethanol (R-SAF-2) | PA12 frame and carriers, PC and CR-39 lenses, waveguide AR, OAK housing, HydroShield goggle | ASSUMED: FM-13 (100 wipes of 70% ethanol) |
| g1 | Compute | reComputer J4012 owned, priced at $1,668.18 (RobotShop US search extract, not re-found by a reviewer). CONFLICT: Seeed's own listing $1,451.99 ($1,408.43 sale) and RobotShop CA CA$1,364-1,404 (reviewer search extracts); $899 at launch. The highest figure is kept because R-BUD-1 is hard. Orin NX 16GB module $999 1KU+. | UNVERIFIED (BOM source); https://developer.nvidia.com/embedded/faq (read) |
| g2 | On-device VLM | Qwen3-VL-4B INT4 AWQ on Orin NX 16GB: ViT 77.4 ms (265 image tokens), prefill 217.2 ms (292-token prompt), decode 31.7 tok/s, 6,023 MB. Needs JetPack 7.2. Power mode not stated; the J4012 runs at 25 W. R-AI-2 holds while the text prompt stays under about 600 tokens (or is a cached prefix): the 427 ms of headroom to 1,500 ms allows 644 ms of prefill in all, about 866 tokens at 1,344 tok/s (292 tokens / 217.2 ms), of which 265 are image tokens. | S: `data/hifi-parts.yaml#tensorrt-edge-llm-orin-nx-qwen3-vl-4b` (raw GitHub, read) |
| g2b | **JetPack 7.2 on the J401 carrier with a CSI camera** | Seeed's wiki lists R39.2.0 (JetPack 7.2) for the J401 carrier, but Seeed staff said Orin 7.x adaptation was still planned, and a user reports the IMX477 CSI overlay that worked on R36.4.3 fails on R39.2.0 on a J4012 (reviewer search extracts, UNVERIFIED). The IMX519 driver is documented only to L4T 35.x (docs.arducam.com, read). Fallback consequence: on JetPack 6, Qwen3.5-4B decodes at 10.2 tok/s with llama.cpp and 21.6 tok/s with multi-token prediction on the Orin Nano (`data/procedural-error-detection-ai.yaml#qwen3-5-4b-jetson`; the Orin NX 16GB has similar memory bandwidth, recall), 1.96 s or 0.93 s for 20 tokens alone, so R-AI-2 would be marginal or fail. If NVIDIA's benchmark ran at a higher power mode than 25 W, ViT and prefill grow by about 1.28x (GPU clock ratio, recall) and the VLM path is about 1,155 ms (still a pass). | FM-20 |
| g3 | Batteries | 2 x 99.75 Wh, each under 100 Wh per battery (`data/sensing-compute-power.yaml#faa-lithium-battery-carry-on`; FAA PackSafe page read on www.faa.gov) | S (record UNVERIFIED; FAA page read) |
| g4 | Per-consumer draw and runtime | 25 + 3.5 + 2.0 + 1.5 + 2.0 = 34.0 W. **Per battery** (R-WER-2's metric): 99.75 x 0.85 / 34 = **2.49 h** (credit 0.75). The two ORed banks run about 4.99 h before the first swap. | section 9; 3 of 5 draws ASSUMED: FM-8 |
| g5 | Alternatives | ML2 and HoloLens 2 are end of life (section 3) | S: research note |

## 6. Registration error budget (R-DSP-7)

The formula is `calc/metrics.py registration_err` = rss(pose, calib, 30 °/s x MTP x residual). Each input was set from its source before the total was computed. Nothing was tuned to pass. The cycle-1 fix corrected two optimistic inputs (MTP and the prediction horizon), so the honest total now misses.

| Term | Value | How | Grade |
|---|---:|---|---|
| pose_err_deg | 0.20 | atan(1.402 mm / 400 mm). 1.402 mm is the mean AprilTag 36h11 position error in TopoTag Table 3 (global-shutter 1280x960, 98° D camera on a robot arm). That table is the error between adjacent robot positions (Sec. 5.4.1, 10 positions, out-of-plane rotations up to 75°, 5 cm tag), at an unstated distance, so reading it as a lateral error at 400 mm is an approximation. Table 4's rotation jitter is 0.133° mean, 0.416° max. FM-3 measures the absolute error at 0.40 m. | 0.5 (derived; `topotag-apriltag-pose-benchmark`) |
| calib_err_deg | 0.16 | Stylus SPAAM, median 9.57 arcmin, from Moser and Swan 2016 as tabulated in rcICP Table 3 (https://arxiv.org/pdf/2108.10603). The table's rows are different studies on different HMDs; only rcICP's own row is HoloLens 1. The stylus row's IQR (6.13-14.80) exceeds its max (13.09). | 0.5 (derived record spec; it was 1.0 by citing the URL directly) |
| motion_to_photon_ms | 46.7 | 30 ms floor (5 ms IMU period at 200 Hz, DepthAI Basalt VIO example + 16.7 ms render frame + 8.3 ms half scan-out) + 16.7 ms for one buffered frame in the DM-ADTTR-019 / driver-board chain. The floor leaves out VIO/tag compute, render time, the converter, the DP-to-LVDS driver board and compositor buffering, none published. The Oculus Rift DK2, a simpler direct-HDMI chain, measured 44.6-47.05 ms (Seo et al. 2017, PMC5470788). | 0.5 (derived) |
| prediction_residual | 0.31 | LaValle et al. 2014 constant-rate ratio 0.194° / 1.463° = 0.133 at a **20 ms** horizon (OCR copy, UNVERIFIED), scaled to the 46.7 ms horizon: constant-rate error grows as t², unpredicted error as t, so the ratio grows as t. 0.133 x 46.7/20 = 0.31. | 0.5 (derived) |
| lag = 30 x 0.0467 x 0.31 | 0.434 | | |
| **RSS** | **0.504°** | sqrt(0.20² + 0.16² + 0.434²) | target ≤ 0.3: **miss** (credit 0.80) |

Sensitivities:

| Case | MTP (ms) | Residual | Registration | Result |
|---|---:|---:|---:|---|
| Rev-1 as first submitted: 30 ms floor with the 20 ms ratio | 30 | 0.13 | 0.282° | pass, but optimistic twice |
| 30 ms floor, ratio scaled to 30 ms | 30 | 0.20 | 0.31° | fail |
| 30 ms floor, constant-acceleration predictor (0.076/1.463 = 0.052 at 20 ms, ratio ~t²) | 30 | 0.117 | 0.277° | pass |
| One buffered frame, 20 ms ratio unscaled | 46.7 | 0.13 | 0.314° | fail |
| One buffered frame, constant-acceleration predictor | 46.7 | 0.28 | 0.47° | fail |
| **This budget** | 46.7 | 0.31 | **0.504°** | fail |
| Break-even with constant-rate prediction | 28 | 0.19 | 0.300° | |
| Break-even with constant-acceleration prediction | 34 | 0.15 | 0.300° | |
| Mirror-only driver board, engines toed in to 0.45 m (a6) | — | — | about 1.0° per eye at 0.60 m | fail |
| Adding the 3 mm eye-slip term (no eye tracking) | 46.7 | 0.31 | 0.507-0.513° | fail |
| Goggle re-don or clear-to-gray swap without recalibration | — | — | not known | measure (FM-4) |

**Mitigation (not applied to the numbers).** MTP is the term to measure first (FM-5), and the design must cut it to about 30 ms:

1. Make a non-buffering (line-buffered) side-by-side driver board a purchase condition (build step 1).
2. Sample the pose at the last moment before render submit and late-warp the frame on the GPU.
3. Use a constant-acceleration (or filtered) predictor; at 30 ms it gives 0.277°.
4. If the converter chain still buffers, replace it: a direct DP output to the board, or a DisplayModule HDMI-to-dual-LVDS board if it supports the ECX343 (open question 9).

## 7. Optics stack (eye to world)

| # | Element | Distance from eye | T (world path) | Display path |
|---|---|---|---|---|
| 1 | -2.00 D **polycarbonate** (or Trivex) lens, CT ≥ 2.0 mm, 30 x 25 mm edged, carrier 1 | ~15 mm | 0.900 (uncoated bound) | 0.900; minifies x0.971 |
| 2 | DMGTX array waveguide, 1.5 mm glass, eyebox 9 x 10 mm | 22 mm (exit pupil distance) | 0.80 | source: 700 nit, 50° D, image at 3 m (or infinity, b2) |
| 3 | +2.00 D CR-39 lens, 54 x 45 mm edged, carrier 2 | ~27 mm | 0.9216 (uncoated bound) | — |
| 4 | Uvex Stealth OTG lens (clear 0.92 / gray ≤ 0.18) | ~35-45 mm (FM-1) | 0.92 / 0.18 | — |

The world lens is sized so that from 27 mm it covers the eye-side lens's field (eye side subtends about 90° x 80° at 15 mm; 30 x 25 mm x 27/15 = 54 x 45 mm). Otherwise a band of the world would be seen through the -2.00 D lens alone, needing 2 D of extra accommodation, with a prism jump at the world lens's edge.

Centration: each eye-side lens is ordered with its optical centre at the user's pupil distance. By Prentice's rule a 3 mm decentration of a 2.00 D lens gives 0.6 prism dioptres, 0.34° of display shift per eye. SPAAM absorbs the static part, but the vergence error remains, so the lenses are per user (FM-19 checks decentration).

The cameras (OAK-D SR at the brow, IMX519 at the brow centre) also look through element 4. They are calibrated through it (FM-3).

## 8. Eye protection and IR safety

**Z87.1 (R-SAF-1, hard).** A custom frame cannot self-claim Z87.1, so this one claims nothing.

**Protector.** The certified protector is the Uvex Stealth OTG goggle (Uvex brand of PIP, formerly Honeywell):

- On the bench and indoors: S3970HS, clear, $30.38.
- On the ramp: S3971HS, gray. It carries the same certification claims.
- Ratings: ANSI Z87.1 and CSA Z94.3 (PIP spec sheet and Fisher, search extracts); "Z87+ high impact" (Honeywell CA page extract) and D3 splash (Honeywell US page extract) are not confirmed for this SKU. The hosts refuse curl; ca.pipglobal.com is the likely primary source (open question 2).

It is worn over the whole head unit. Its effect on the numbers:

- T 0.92 is part of `display.transmittance`.
- Its 96 g is part of `mass.head`. This is the CONFLICT value; another listing says 68 g.

**What the goggle's rating does not cover.** Z87.1 tests the goggle on a headform. Inside this goggle sit a 1.5 mm glass waveguide 22 mm from the eye, two lens carriers and a 72 g aluminium OAK-D SR. A high-impact hit that deflects the goggle lens can drive them toward the eye or shatter the waveguide glass. Therefore:

- The eye-side -2.00 D lens is polycarbonate or Trivex with CT ≥ 2.0 mm (the usual impact-resistant Rx practice, recall, UNVERIFIED), so it also shields the eye from waveguide fragments. Its uncoated T (0.900) is in `display.transmittance` and `luminance_eye_nits`.
- FM-1's pass criterion is no contact between the goggle lens and the waveguide, engines or OAK-D SR in a Z87.1 high-velocity and high-mass impact test of the goggle with the head unit installed (test lab; cost is open question 10), and a static gap larger than the measured deflection. The worker's "≥ 2 mm gap" had no source.

**Goggle swap.** Swapping clear for gray removes the only Z87.1 protection for the duration of the swap and re-routes cables under the seal. Swap only in a designated area away from the aircraft and ramp hazards, never on the ramp, and redo the 0.4 m reprojection check after the swap (FM-4).

**Clearance (FM-1).** The internal clearance is not published. The head unit must fit inside the goggle:

- two 47 x 22 x 19 mm engines at the temples;
- the lens stack about 30 mm deep, with 54 mm-wide world lenses;
- the OAK-D SR, 56 x 36 x 25.4 mm, at the brow;
- the B0371, about 25 x 24 mm.

The cables must leave under the elastomer seal without opening a splash gap; R-SAF-1 says "without gaps", so `safety.z87` carries a note that this is not shown until FM-1 finds a continuous seal.

**Heat and fog inside the goggle (FM-21).** About 6 W of electronics sits inside an indirect-vent goggle against the brow: the OAK-D SR (3.5 W), the engines, the head-side driver board, the IMX519 and the head-side LAN board. Nothing yet covers skin-contact temperature, fogging of the waveguide, lenses or camera windows, or OAK-D SR thermal shutdown. Luxonis gives an RVC2 ambient operating range of -20 to 50 °C at full VPU load, and the depthai library shuts the device down at a 105 °C die temperature (https://docs.luxonis.com/hardware/products/OAK-D%20SR.md, read). On the belt, the DM-ADTTR-019 is rated only 0-40 °C (store page, read), which a sunlit ramp can exceed.

**If the OAK-D SR does not fit or runs hot,** the fallback is one of:

- move the tracker outside on a rigid brow plate that clamps the goggle frame. This costs extrinsic stability, so FM-3 is rerun.
- use a smaller board-level global-shutter stereo module. This is a new part and needs pricing.

**IEC 62471.** There is no head-worn IR illuminator:

- The OAK-D SR has no dot projector and no IR illumination (Luxonis docs product data: `dotProjector: false`, `infrared: false`).
- The IMX519 B0371 has a 650 nm IR-cut filter (docs.arducam.com).
- The displays are visible micro-OLED.

The corneal IR irradiance from illuminators is therefore 0 W/m². The limits it is compared against:

| Limit | Value | Source |
|---|---|---|
| IEC 62471 Exempt IR (cornea/lens) | 100 W/m² | Read from PMC13196475 (HardwareX 2026) via the PMC OAI API: "Exempt Group limit of 100 W·m⁻²", "defined directly in terms of irradiance". It is a peer-reviewed secondary source, and the primary IEC table remains unread. The >1000 s condition and the 780-3000 nm band are recall (`data/display-human-factors.yaml#iec-62471-photobiological-safety`, UNVERIFIED). |
| Program design cap | 10 W/m² | ASSUMED in that record |
| Retinal-thermal weak-stimulus limit | L_IR ≤ 6000/α W·m⁻²·sr⁻¹ (780-1400 nm) | Recall, UNVERIFIED. It is moot with no IR source. If an IR source is ever added, it needs the source's radiance and angular size α, which LED datasheets rarely give. |

The rejected DIY eye-tracking option would have failed the cap. With E = ΣI / d² and an SFH 4050 at 9 mW/sr (UNVERIFIED datasheet extract):

- at 20 mm, one LED gives 22.5 W/m² and two give 45 W/m²;
- that is below the 100 W/m² Exempt limit but 4.5x the 10 W/m² cap.

The only published fiducial pipette-tip route (STTAR, `data/perception-channels.yaml#chan-well-marker-tool`) uses an active-IR depth camera with retro-reflective markers. Adopting it would add a head-worn IR source and need this check with the camera's measured irradiance.

## 9. Power tree and cables

| Consumer | W | Source |
|---|---:|---|
| Orin NX module, 25 W mode | 25.0 | `data/sensing-compute-power.yaml#seeed-recomputer-j4012.power_w` (UNVERIFIED) |
| OAK-D SR: 2.5-3 W base + 0.5 W stereo, no on-device AI | 3.5 | derived from the docs (read) |
| 2 micro-OLEDs + driver board + DM-ADTTR-019 | 2.0 | ASSUMED, FM-8 |
| IMX519 + 2 LAN extension boards | 1.5 | ASSUMED, FM-8 |
| AX210, USB-RS232, Norbar #43513 adapter, carrier overhead | 2.0 | ASSUMED, FM-8 |
| **Total** | **34.0** | **Per battery** (R-WER-2): 99.75 Wh x 0.85 (ASSUMED) / 34 = **2.49 h**. The two ORed banks give about 4.99 h before the first swap. |

`power.battery_wh` is the per-bank 99.75 Wh, because R-WER-2 is "Runtime per battery". The worker had summed both banks (199.5 Wh, 4.99 h, credit 1.0); that redefined "battery" as the ORed pair without a logged rule change.

Power path: 2x Anker Prime 26K → HUSB238 (15 V) each → Pololu #5398 ideal-diode OR → J4012 DC input (input range 9-19 V, record UNVERIFIED). Either bank can be pulled under load. The headset runs on its own battery.

**Hot-swap risks (FM-8):**

- whether the J4012 rides through a 15 V input transient;
- the HUSB238 current at 15 V (34 W needs 2.3 A);
- whether the banks share load at equal voltage;
- **idle-bank auto-off:** at equal nominal voltage the PD tolerance decides which bank carries the load, so the standby bank sits at about 0 A, and many power banks switch their output off at low current. When the active bank is pulled, the standby bank must restart and renegotiate PD from 5 V, and the J4012 browns out. FM-8 therefore idles the standby bank for 30 min before each pull. If it fails, add a per-bank bleed load sized to the bank's keep-alive current (ASSUMED until measured) or a dual-input buffer/UPS board (needs pricing). `power.hot_swap` is contingent on FM-8.

| Cable | Run | Part |
|---|---|---|
| Video + 5 V | belt → head driver board | StarTech USB315CCV2M, USB-C, 2 m |
| Tracker | belt USB-A → OAK-D SR | USB 3 USB-C to A, 2 m (small-parts line; the boxed 1 m cable is too short to reach the belt) |
| World camera | belt CSI → head IMX519 | Arducam LAN extension + Ethernet cable (inclusion unconfirmed; small-parts line) |
| Power | banks → triggers → OR → J4012 | wires + 5.5 mm DC pigtail (small-parts line) |
| Adapter supply | 15 V bus → DM-ADTTR-019 | 15 V → 5 V 3 A USB-C supply (small-parts line) |
| Balance | J4012 USB → ME203E RS-232 | USB-RS232 adapter (small-parts line) |
| Wrench | NorTronic 43536 BLE → J4012 USB | Norbar USB Bluetooth Smart adapter #43513 (small-parts line) |
| Headset | radio | Shokz Bluetooth to the AX210 |

## 10. Build steps

1. Request the binocular driver board quote. **Purchase conditions:** a side-by-side 3840x1200 (or two-input) mode with no frame buffering (a6, section 6); its lead time, mass and power. Then order the DMGTX0068WUNA pair. Ask whether the $149 DM-ADTTR-028 HDMI-to-dual-LVDS board supports the ECX343 (open question 9).
2. Print frame v1 in MJF PA12:
   - engine pockets with ±6 mm IPD slots;
   - **two separate lens carriers**, one with -2.00 D rims at about 15 mm and one with 54 x 45 mm +2.00 D rims at about 27 mm, because Lensabl edges one set of lenses per frame;
   - a brow bar for the OAK-D SR and the B0371;
   - temple arms;
   - cable channels to one temple exit.
3. Mail each carrier to the optical lab as its own frame: the eye-side pair in polycarbonate or Trivex, CT ≥ 2.0 mm, centred on the user's pupil distance; the world-side pair in CR-39. If the lab refuses a printed carrier, use a local lab or cut the Newport/Edmund fallbacks (glass is not acceptable on the eye side).
4. Bring up the J4012:
   - flash JetPack 7.2 and check the Seeed J401 BSP; run TensorRT-Edge-LLM Qwen3-VL-4B at 25 W with the real prompt length, then the IMX519 driver over the LAN kit. If the IMX519 has no JetPack 7 driver, use the USB3 IMX519 or stay on JetPack 6 with a different VLM runtime, and recheck R-AI-2 (g2b, FM-20);
   - OAK-D SR with DepthAI v3 Basalt VIO and AprilTag, with a constant-acceleration predictor and a late pose sample before render;
   - AX210 Bluetooth for the headset.
5. Wire the power path: HUSB238s at 15 V → Pololu #5398 → J4012. Pull-test each bank 20 times under load after 30 min idle (FM-8).
6. Display chain: J4012 HDMI (3840x1200 custom mode) → DM-ADTTR-019 → USB-C → driver board → engines. Check per-eye disparity, then measure MTP (FM-5).
7. Calibrate the cameras through the goggle lens. Do a SPAAM stylus calibration per user (FM-4) and a tag-pose accuracy run at 0.40 m (FM-3).
8. Tools:
   - pair the NorTronic 43536 with the Norbar #43513 USB adapter and parse ASCII-mode readings from its USB serial stream; ask Norbar for the GATT profile only if direct BLE is wanted;
   - query the ME203E with MT-SICS `I0`, `S` and `SI` at 9600 8N1 (FM-12);
   - gate the torque and mass steps on the reading.
9. Goggle fit, seal, splash and impact at the cable exits (FM-1); heat and fog (FM-21); IP and ethanol tests (FM-13, FM-14); retention (FM-15).
10. Pilot runs of the four AM and four WL procedures for the channel measurements (FM-16 to FM-18). Train the per-procedure step recogniser, tiled count detector and detail classifier on the pilot video.

## 11. First measurements (replace every ASSUMED value)

| FM | Measures | Replaces | Procedure | Pass |
|---|---|---|---|---|
| 1 | Goggle clearance, seal and impact | f1 clearance; the `safety.z87` "without gaps" note | Fit the assembled head unit under the S3970HS. Check the seal with a light-leak and D3-style splash test at the cable exits, and the camera FOV for vignetting. A test lab runs the Z87.1 high-velocity and high-mass impacts on the goggle with the head unit installed. | No contact between the goggle lens and the waveguide, engines or OAK-D SR; static gap larger than the measured deflection; continuous seal |
| 2 | Head mass parts | mass.head: driver board, lenses, camera + adapter, frame, cables | 0.1 g scale per sub-assembly | sum ≤ 400 g (zero point) |
| 3 | Tag pose error at 0.40 m | pose_err_deg | 5 cm 36h11 tag on a breadboard at known poses; OAK-D SR through the goggle lens; 200 poses; absolute error, not adjacent-pose error | mean ≤ 0.20° |
| 4 | SPAAM calibration error, slip and goggle swap | calib_err_deg | Camera-in-eye rig; 5 users x 3 donnings; reprojection at 0.4 m; repeat after 30 min of work, after a goggle re-don and after a clear-to-gray swap, without recalibrating | median ≤ 0.16°; slip ≤ 3 mm; swap shift reported |
| 5 | Motion to photon, prediction residual and binocular mode | motion_to_photon_ms, prediction_residual, a6 | Photodiode + rotary platform (Seo et al. 2017 method) with prediction off, constant-rate and constant-acceleration; per-eye disparity check with a stereo camera pair | MTP ≤ 30 ms with a residual giving R-DSP-7 ≤ 0.3°; per-eye images confirmed |
| 6 | Lens T, eye luminance, image distance | transmittance, luminance, virtual_image_m | Lux meter through each lens and the full stack; luminance meter at the eye position; focus a camera on the overlay | T ≥ 0.70 with AR; image 0.40-0.50 m |
| 7 | Gray goggle T and swap time | dimming_min_transmittance | Lux meter through the S3971HS (category 3 needs T ≤ 0.18); time the swap with gloves in the designated area; ramp CR with a luminance meter | T ≤ 0.18; CR ≥ 1.4 |
| 8 | Power draw, efficiency, hot swap | power.items (3), conversion_eff, hot_swap | USB-C power meters on both banks under VLM + YOLO load; Wh in vs out; 20 pulls of the active bank under full load, each after the standby bank has idled ≥ 30 min | no reboot; ≥ 2.5 h per bank |
| 9 | Exposure for OCR | camera.exposure_ms | Sweep exposure at 500 lux (bench) and on the ramp; OCR 2 mm labels at 0.4 m | ≤ 5.7 ms at OCR ≥ 0.9 |
| 10 | Pipeline sub-latencies | latency transfer, OCR, decide, vlm.transfer; GPU contention | Timestamps from sensor to detection, OCR on the label crop, decision and render, with the VLM running concurrently | fast ≤ 250 ms, VLM ≤ 1.5 s |
| 11 | ASR in noise | asr_noise_dba | Babble or hangar noise at 85/90/95 dBA; 100 task phrases through the OpenComm2 boom; Whisper fine-tuned; also measure mouth-to-mic distance | WER ≤ 15% at the claimed level |
| 12 | Tool links | tool.p; ME203E MT-SICS; 43536 radio | 50 NorTronic tightenings through the #43513 adapter; 50 ME203E stable weights over RS-232 | ≥ 0.99 received and parsed |
| 13 | Ethanol wipe | safety.cleanable | 100 wipes of 70% ethanol on each head-worn material | no haze, crazing or coating loss |
| 14 | Ingress | safety.ip_code | IEC 60529 IP5X dust + IPX4 splash on the head unit under the goggle | IP54 |
| 15 | Retention | safety.retained | Bend-over and head-shake protocol, 20 cycles | no displacement |
| 16 | OCR, count, detail | text.frames, count, detail | Our camera on 2 mm labels, fastener counts and safety wire at 0.4 m; tiled YOLO26s count; detail classifier false-reject rate on good parts | per-frame OCR ≥ 0.82; count min_px ≤ 14; detail fp ≤ 0.074 |
| 17 | Step, zone, voice, severity thresholds | step, zone, voice, ask/cue severities | 10 recorded runs per procedure, labelled; log step-event delay after completion | recall ≥ 0.82, step delay reported; zone fp ≤ 0.32/min |
| 18 | Well localisation | well.sigma_mm, well_alerts | Plate tags + tip fiducial; 96 tip placements; per-event tip error | well_alerts back to true only if ≤ 1.6 mm per event |
| 19 | IPD fit and centration | a4, a5 | 10 users' IPD vs the ±6 mm slot range and the eyebox (orientation); lens-centre-to-pupil decentration | full overlay visible for all users; decentration ≤ 1 mm |
| 20 | JetPack stack | g2, g2b, camera driver | Seeed J401 BSP on JetPack 7.2; IMX519 at 4656x3496 and Qwen3-VL-4B TensorRT-Edge-LLM on one image, J4012 at 25 W, real prompt length | both run together; VLM path ≤ 1.5 s |
| 21 | Heat and fog | (new) | Full pipeline 60 min under the goggle at 25 °C and 35 °C ambient; thermocouples on the OAK-D SR housing, brow pads and goggle air; log fog on the waveguide, lenses and camera windows; belt adapter temperature in sun | skin-contact surfaces ≤ 43 °C (IEC 62368-1 long-contact limit, recall: verify); no fog; no OAK shutdown; DM-ADTTR-019 ≤ 40 °C |

## 12. Catches

1. **Head mass is 380 g against a 200 g target (credit 0.10).** The biggest weights are the goggle (96 g), the OAK-D SR (72 g) and the frame (60 g, ASSUMED). Options, all for rev 2:
   - for aviation-only work, a lighter Z87.1 OTG spectacle, since D3 is only needed at the wet bench;
   - a board-level stereo module instead of the boxed OAK;
   - a lighter frame.
2. **Registration misses (0.504°).** It passes only if MTP comes down to about 30 ms with a constant-acceleration predictor (section 6). The HDMI→USB-C converter and driver-board latencies are unpublished.
3. **The binocular driver board is quote-only.** Its price ($701 proxy), side-by-side mode (a6), mass, power and lead time are unknown. A mirror-only board breaks world-locked overlays.
4. **Goggle clearance, impact and cable exits (FM-1)** could force the tracker outside the goggle. Rigidity then becomes the problem.
5. **Heat and fog under the goggle (FM-21).** About 6 W sits inside an indirect-vent goggle; the belt adapter is rated only to 40 °C.
6. **JetPack split (g2b).** The VLM benchmark is on JetPack 7.2; the IMX519 driver is verified on L4T 35.x; CSI overlays are reported broken on R39.2.0. The JetPack 6 fallback may fail R-AI-2.
7. **One Orin NX runs everything.** The VLM (6 GB), tiled counting and the vision/ASR workloads share the GPU. The AGX Orin upgrade breaks the budget.
8. **Clear T is 0.610, which misses R-DSP-5's 0.7.** AR-coated lenses may reach about 0.71 (FM-6).
9. **Tool coverage.**
   - The NorTronic tops out at 147.5 lbf·ft, but AM-1 needs 150. The simulator credits every `torque_ftlb` value, so the sim overstates AM-1 by one step.
   - AM-2's 25 lbf·in and the WL pipette volumes have no live tool.
   - The wrench's radio SKU and its #43513 adapter come from search extracts (FM-12).
10. **Voice.** The ramp procedures run at 95 dBA, above the derived 88 dBA usable-ASR level (FM-11). "Next" is a navigation command, never a sign-off.
11. **Well alerts are off.** The only published fiducial tip error (2.84 mm simulator-equivalent) would give about 3 false alarms per hour. Wrong-well reads are advisory until FM-18 shows ≤ 1.6 mm per event.
12. **Step timing is not modelled.** The cited step recogniser reports a step 20.4 s after completion; the simulator's `path: fast` credits it within the step. The simulator also rewards a higher step `fp_per_min` (research/perception-channels.md F1). Both are open issues for `assistant/`.
13. **Belt mass.** Two banks weigh 1.2 kg, plus the J4012. The J4012 has a fan, so it is not IP54.
14. **Lab edging.** Lensabl edges one set per frame, so two carriers are mailed; whether it edges into a printed carrier is unconfirmed.
15. **The world camera is rolling shutter at 9 fps** in the full-resolution mode used for reading. A 1080p60 mode would cut capture and voting latency but drops label_px.
16. **Budget margin is $83** with an ASSUMED $300 small-parts allowance and a proxy driver-board price.

## 13. Per-requirement table

Values are from the fixer's private run on 2026-12-04 (100 runs, seed 7, on the working tree including other items' concurrent simulator and `model.yaml` edits). The grade is the evidence grade of the inputs as the scorer computes it. Score 58.4, claimed 92.5, evidence 46.2%, no hard fail.

| Req | Expected value | Target | Credit | Evidence grade |
|---|---|---|---:|---:|
| R-BUD-1 (hard) | $9,917 | ≤ 10,000 | 1.00 | 0.60 |
| R-DSP-1 | 47.6° | ≥ 45 | 1.00 | 0.50 |
| R-DSP-2 | 46.5 ppd | ≥ 35 | 1.00 | 0.62 |
| R-DSP-3 | 5.13 | ≥ 2.0 | 1.00 | 0.50 |
| R-DSP-4 | 1.66 | ≥ 1.4 | 1.00 | 0.50 |
| R-DSP-5 | 0.610 | ≥ 0.7 | 0.78 | 0.50 |
| R-DSP-6 | 0.05 D | ≤ 0.6 | 1.00 | 0.50 |
| R-DSP-7 | 0.504° | ≤ 0.3 | 0.80 | 0.50 |
| R-SNS-1 | 20.2 px | ≥ 16 | 1.00 | 1.00 |
| R-SNS-2 | yes (AF, 100 mm) | yes | 1.00 | 0.75 |
| R-SNS-3 | 0.14 | ≤ 0.2 | 1.00 | 0.67 |
| R-SNS-4 | 88 dBA | ≥ 90 | 0.90 | 0.50 |
| R-SNS-5 | 2 tools | ≥ 2 | 1.00 | 0.50 |
| R-AI-1 | 383 ms | ≤ 250 | 0.82 | 0.43 |
| R-AI-2 | 1,073 ms | ≤ 1,500 | 1.00 | 0.58 |
| R-AI-3 | yes | yes | 1.00 | 1.00 |
| R-AI-4 | 0.895 | ≥ 0.9 | 0.99 | 0.36 |
| R-AI-5 | 0.814 | ≥ 0.85 | 0.92 | 0.36 |
| R-AI-6 | 0.58 /h | ≤ 1 | 1.00 | 0.36 |
| R-AI-7 | 4.23 /h | ≤ 5 | 1.00 | 0.36 |
| R-AI-8 | 0.838 | ≥ 0.9 | 0.84 | 0.36 |
| R-WER-1 | 380 g | ≤ 200 | 0.10 | 0.33 |
| R-WER-2 | 2.49 h per battery | ≥ 3 | 0.75 | 0.25 |
| R-WER-3 | yes | yes | 1.00 | 0.50 |
| R-SAF-1 (hard) | yes (Uvex Z87.1) | yes | 1.00 | 0.50 |
| R-SAF-2 | yes | yes | 1.00 | 0.00 (FM-13) |
| R-SAF-3 | 54 | ≥ 54 | 1.00 | 0.00 (FM-14) |
| R-SAF-4 | yes | yes | 1.00 | 0.50 |

## 14. Open questions

1. What do the DMGTX binocular driver board quote and lead time come to? Does it take a side-by-side 3840x1200 (or two-input) stream, and does it buffer a frame? What are its mass and power?
2. What are the internal clearance of the Uvex Stealth OTG, the VLT of the gray S3971HS, its USD price, and whether this SKU carries the Z87+ and D3 marks? ca.pipglobal.com (PIP spec sheets) and sps.honeywell.com would verify them; neither is an allowed host.
3. Will Lensabl, or a local lab, edge into a printed PA12 carrier, and what do a polycarbonate/Trivex upgrade and AR cost? lensabl.com was refused.
4. Is there an IMX519 Jetson driver for JetPack 7.2, and a Seeed J401 BSP for it? Does the Arducam LAN kit carry IMX519 at 4656x3496?
5. What does the NorTronic 43536 cost in the US, and does Norbar's #43513 USB Bluetooth Smart adapter (price unknown) come with it? www.norbar.com answers 403 and its PDF URLs 404.
6. What do the small parts cost (Norbar #43513, USB-RS232 adapter, 2 m USB 3 cable, 15 V→5 V 3 A USB-C supply, DC pigtail, Ethernet cable, splash pouch, tags, stylus, hardware)? They sit in a $300 ASSUMED allowance.
7. What is the J4012 market price? Seeed's page is Cloudflare-blocked (403 to the fixer); RobotShop US $1,668.18 vs Seeed $1,451.99 (search extracts).
8. What is the DMGTX0068WUNA's panel power, eyebox orientation and image distance? The vendor datasheet is on cdn.shopify.com, which is not an allowed host.
9. Does DisplayModule's $149 DM-ADTTR-028 HDMI-to-dual-LVDS board support the ECX343? It would replace about $800 of quoted board and converter and may cut one buffered frame.
10. What does a test lab charge for the Z87.1 high-velocity and high-mass impacts on the goggle with the head unit installed (FM-1)?

## 15. Cycle-1 fix: what changed and why the claimed score fell

The three red-team lenses found optimistic inputs and grading. Every change below lowers or keeps a claimed value; none was made to raise the score. Private run on the same working tree: before the fix 62.1 / claimed 95.9 / evidence 42.1%; after 58.4 / 92.5 / 46.2%. (The worker's 63.6 was before another item's concurrent `assistant/sim/model.yaml` change, which lowered the sim rows' evidence.)

| Change | Why | Effect on the claimed value |
|---|---|---|
| MTP 30 → 46.7 ms; prediction residual 0.13 → 0.31 | 30 ms was the chain floor; 0.13 was LaValle's 20 ms ratio applied at a longer horizon | R-DSP-7 0.282° → 0.504°, credit 1.00 → 0.80 |
| calib_err cites the derived record spec, not the URL | a comparable from a different study and HMD, like pose_err | R-DSP-7 evidence 0.62 → 0.50 |
| power.battery_wh 199.5 → 99.75 | R-WER-2 is runtime per battery | 4.99 h → 2.49 h, credit 1.00 → 0.75 |
| latency.fast + OCR 130 ms + vote 111.1 ms | the fast path runs PP-OCR and needs a second agreeing frame | R-AI-1 142 → 383 ms, credit 1.00 → 0.82; no effect on the simulated rows |
| Eye-side lens CR-39 → polycarbonate; world lens 30 x 25 → 54 x 45 mm; fov_v added | impact shield inside the goggle; world lens must cover the eye lens's field; vendor H/V and diagonal disagree | T 0.625 → 0.610 (R-DSP-5 credit 0.81 → 0.78); luminance 645 → 630 nit (ramp CR stays 1.66); mass 373 → 380 g (credit 0.14 → 0.10); FOV 48.7° → 47.6° (still a pass) |
| Shokz mass ASSUMED → vendor 35 g (UNVERIFIED) | the vendor publishes it | evidence only |
| Search-extract prices UNVERIFIED; J4012 UNVERIFIED; $300 ASSUMED small-parts line | consistent grading; the BOM missed parts | BOM $9,617 → $9,917; R-BUD-1 evidence 0.94 → 0.60 |
| Wrench 43506 → 43536 | 43506 is the 915 MHz version | none |
| Channels cite data/perception-channels.yaml: voice 0.9 → 0.74; step 0.85 / 0.03 → 0.816 / 0.064; zone fp 0.01 → 0.32; count min_px 12 → 14 (tiled), fp 0.02 → 0.05 (ASSUMED); detail min_px 10 → 14, fp 0.02 → 0.074; well sigma 1.0 → 2.84 and well_alerts true → false | the ASSUMED values were optimistic against every published result | R-AI-4 0.923 → 0.895 (credit 0.99); R-AI-5 0.842 → 0.814 (0.98 → 0.92); R-AI-8 0.867 → 0.838 (0.92 → 0.84); R-AI-6 0.14 → 0.58/h and R-AI-7 3.67 → 4.23/h (both still pass) |
| ask/cue severity thresholds research note → ASSUMED | the note gives no threshold value | evidence only |

Channel what-ifs on the fixed design (100 runs, seed 7; single runs, so differences under about 0.01 are noise):

| Scenario | Recall | Before commit | FA/h | Asks/h |
|---|---:|---:|---:|---:|
| Fixed design | 0.895 | 0.814 | 0.58 | 4.23 |
| Worker's well (1.0 mm, alerts on) | 0.916 | 0.828 | 0.61 | 3.86 |
| Well 2.84 mm with alerts on | 0.919 | 0.841 | 3.18 (fails R-AI-6) | 3.95 |
| Worker's step (0.85 / 0.03) | 0.891 | 0.796 | 0.56 | 4.08 |
| Step fp 0.38/min (IndustReal's step rate) | 0.901 | 0.827 | 0.53 | 5.12 |
| Worker's zone fp 0.01 | 0.893 | 0.809 | 0.20 | 4.11 |
| Worker's count and detail | 0.904 | 0.818 | 0.56 | 4.15 |
| Worker's voice 0.9 | 0.888 | 0.822 | 0.55 | 4.36 |
| All worker channel and latency values | 0.923 | 0.842 | 0.14 | 3.67 |

The step row shows the simulator flaw: a higher step `fp_per_min` raises the before-commit catch. The design uses the program-rate 0.064/min, not IndustReal's 0.38/min, which would raise the score further.
