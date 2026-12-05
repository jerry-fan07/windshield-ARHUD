# LoFi first-article kit: instruments and fixtures for M1-M28, the M12-HF wear-gate check and the B-69 pilot items

- **Topic:** which instrument or fixture each LoFi first-article measurement (M1-M28, `designs/lofi/design.md` section 8)
  and the user's wear-gate lateral check M12-HF (`cycles/c003/rule-review/P5.md` (b)) uses, what it costs, and the
  four B-69 pilot items. Each instrument is a citable record so that a P2(a) measurement record's `instrument` field
  resolves (`cycles/c003/rule-review/P2.md` (a)).
- **Date researched:** 2026-12-05
- **Role:** researcher (cycle 3 side lane `lofi-first-article-kit`; backlog B-69, B-67, B-48)
- **Cycle:** 3
- **Structured records:** `data/lofi-first-article-kit.yaml`, 24 records, ids `kit-*`. Each has `kind`: tool (P10
  section 5: used only to test the unit, outside R-BUD-1), pilot-equipment, reference or excluded-phone. Each also has
  `serves`, the M-ids it is the instrument for.
- **Method note.** Four scouts researched first. Marks used below:
  - **R**: re-read by this worker on 2026-12-05 from the primary page. That covers Z87.1-2020 §3, §7.1.3, §9 intro,
    §9.10-9.11 and Annex B with Figure B1 (the figure was rendered); NIOSH HETA 2000-0408-2825; the km003c-rs,
    fnirsi logger and OpenHantek6022 READMEs; the Raspberry Pi docs; the AprilTag source and licence.
  - **S**: read by a scout from the primary page and not re-read here.
  - **E**: a search-engine extract only, so `UNVERIFIED`. Vendor and retailer hosts are refused by this sandbox: zoro,
    walmart, bestbuy, staples, homedepot, omega, hioki, cadexinc, samsung and ebay (WebFetch to www.zoro.com failed
    ENOTFOUND). www.thorlabs.com is allowed but serves a 1.5 kB JavaScript shell with no product data (curl). So
    every price here is an extract.
  - `derived` is arithmetic in this note. `ASSUMED` means unknown, and names what replaces it.
  - Web searches used by this worker: 14 of 15.
- **Price rule:** `price_usd` is the lowest price seen at a named US seller listing the item new and not marked out of
  stock. A marketplace (eBay) price is used only when no retailer price was seen. The high case uses the highest
  mainstream US price seen.

## Summary

All but two LoFi first-article measurements can run on delivery day with buyable tools. The 13 core tools cost
**$1,563.93** at the lowest prices seen ($1,817.02 high case), plus $241.80 for an overhead reference node shared with
the pilot. Tools stay outside R-BUD-1 (P10).

- **M12-HF is blocked.** Z87.1-2020 §9.10 uses the EN 168:2001 headform (12 mm, 50 IRHD skin). No price is published
  and no source accepts a retail mannequin. Annex B allows another headform only if "demonstrated to give equivalent
  results", so a substitute needs the site safety officer's written acceptance, or a lab.
- **M24 is deferred:** no classed luminance meter under $300 was found.
- **M1:** the reference phone (Galaxy A16 5G) films slow motion at 120 fps, not 240. Use a photodiode and scope with a
  Pi GPIO time reference.
- **M19:** NIOSH measured a repair hangar at ≥ 73.2 dB(A).

## Findings

### F1. The §9.10 headform and the 1.5 mm probe (M12-HF)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Headform the standard defines | "Apparatus constructed in accordance with EN168:2001, Section 17" (§3; refers to Annex B) | [1] #page=10 | 2026-12-05 | R |
| Section 9 mounting | "devices are mounted on one of two headforms of the type defined by EN 168:2001, Section 17 and referenced in Annex B"; one size (medium or small) throughout | [1] #page=26 (§9, Page 19) | 2026-12-05 | R |
| Equivalence clause, section 9 | "Alternative measurement methods are acceptable if shown to perform equivalently to the reference test methods cited in this section." | [1] #page=26 | 2026-12-05 | R |
| §9.10.2 apparatus | "the headform mounted vertically and a probe device such as a rod of 1.5 mm (0.06 in.) diameter, 125 mm (4.9 in.) long. Other suitable probes may be used, but this is the reference method." H-marked protectors use the smaller headform | [1] #page=29 (Page 22) | 2026-12-05 | R |
| §9.10.3 procedure | Device "placed on the headform in the designated wearing position". The probe is directed horizontally at 6 positions in the §7.1.3 area: 3 including a point 10 mm (small headform: 8 mm) above, and 3 including a point 10 mm below, the eye plane at 90° temporal to each eye. One complete device | [1] #page=29 | 2026-12-05 | R |
| Pass rule (§7.1.3) | No opening > 1.5 mm, from the lens plane to ≥ 10 mm behind the cornea, ±10 mm (8 mm) about the eye plane. "The probe shall not contact the headform within the defined coverage area." | [1] #page=19; `data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.lateral_opening_max_mm` | 2026-12-05 | R |
| Mass or stiffness for §9.10 | None stated. The 30 kg base and the 2 mm deflection under 20 kg belong to the high-mass test (§9.11.2) | [1] #page=29 | 2026-12-05 | R |
| Annex B sizes | Medium approximates a 50th-percentile adult male; small a 60th-percentile 12-year-old. Medium unless the maker specifies otherwise | [1] #page=40 (Page 33) | 2026-12-05 | R |
| Annex B construction | "an internal core covered by a nominal 12 mm thick layer of polyurethane of hardness (50 ± 5) IRHD" | [1] #page=40 | 2026-12-05 | R |
| Annex B equivalence | "Other headforms may be used if known or demonstrated to give equivalent results." | [1] #page=40 | 2026-12-05 | R |
| Figure B1, medium (mm) | a 218 (head length), k 156 (head breadth), l 64 (eye-centre separation), b = h 111 (vertex to eye line), e 45 (eye line to nose tip), c 144, d 178, f 18, g 60, j 58, m 52, n 134, eye radius i 10. Metric values take precedence. Dimension meanings are read from the drawing | [1] #page=41 (Page 34) | 2026-12-05 | R (figure rendered) |
| Supplier named in the 2020 text | None. The 2003 edition's Annex E named First Technology Safety Systems for its Alderson headform | `data/eye-protection-integration.yaml#eyepro-z87-test-labs` (apparatus_sources_2003) | 2026-12-04 | S |
| EN 168 headform for sale | Cadex Inc. (QC, Canada), "EN168 headform": urethane over an internal core, small and medium, data sheet included. **Price on quote only.** A 2011 sheet names model SB078 | [2] | 2026-12-05 | E |
| Other headforms | Humanetics Eyeglass Headform ATD-3215 (50th percentile), tied to Z87.1-1989, not the EN 168 geometry. ISO 18526-4 headforms (NIOSH-based, 6 sizes) are not the EN 168 geometry Z87.1-2020 cites. No price for any | scout 1 extracts [3] | 2026-12-05 | E |
| 1.5 mm rod | Uxcell 304 stainless, 1.5 × 150 mm, 20-pack, **$8.49** (Walmart). Diameter tolerance not published | `kit-uxcell-304-rod-1p5x150` | 2026-12-05 | E |
| 1.50 mm gauge pin | Vermont Gage Class ZZ plus pin 112101500, **$4.79** (Zoro). 50.8 mm long, so it needs a pin vise. Tolerance "+.005/-.000", unit not stated | `kit-vermont-gage-pin-1p50mm` | 2026-12-05 | E |

**Headform answer.**

1. **What §9.10 specifies.** The EN 168:2001 §17 headform (Annex B), medium size, mounted vertically, with a nominal
   12 mm skin of (50 ± 5) IRHD polyurethane over a core. The probe is a 1.5 mm × 125 mm rod at six horizontal
   positions; "other suitable probes may be used". §9.10 sets no mass or stiffness [1].
2. **Is a retail mannequin head acceptable?** No source says so. The only route the standard gives is equivalence:
   "known or demonstrated to give equivalent results" (Annex B), and alternative methods "shown to perform
   equivalently" (§9 intro). A retail mannequin has none of the specified skin. Mannequin geometry near the eyes and
   temples decides where the protector sits. **ASSUMED: a mannequin is not acceptable until accepted in writing.**
3. **What would settle it**, in order of cost:
   - (a) **The site safety officer.** The officer accepts, in writing, a mannequin whose a, k, l, b and e dimensions
     (calipers and tape) fall within a stated tolerance of Figure B1. The tolerance is the officer's to set; no source
     gives one. The acceptance becomes part of the user's wear-gate records under `build/lofi/safety/`, which only the
     user writes (CYCLE.md Rule 5).
   - (b) **A lab.** ICS Laboratories, Colts or Intertek runs the one-device §9.10 test on its own EN 168 medium
     headform with the G2 + OG110AF as worn. Annex A needs 1 device. No lab publishes a price
     (`data/eye-protection-integration.yaml#eyepro-z87-test-labs`).
   - (c) **Buy the headform.** A Cadex EN 168 medium headform, on quote.
4. **Probe.** Use a Uxcell rod measured at ≤ 1.50 mm with the calipers, held at 125 mm. A wider probe (1/16 in =
   1.5875 mm, or a 1.55 mm drill blank) cannot enter an opening just over 1.5 mm, so it passes a protector that should
   fail (derived from §7.1.3). The gauge pin checks the caliper zero at 1.50 mm.

### F2. Electrical and timing instruments (M1, M2, M15-M18, M22)

| Record | Key specs (mark) | Price | Mark |
|---|---|---|---|
| `kit-chargerlab-power-z-km003c` | PC streaming at 2/10/50/1000 SPS; energy integrated on the host; Linux (R, km003c-rs README [4]). 0-50 V, 0-6 A, 240 W EPR (E). Two USB-C ports for the current path plus a USB-C HID port for the PC (E). Accuracy **not published** | $109.99 Best Buy | E |
| `kit-thorlabs-det36a2` | 350-1100 nm, 14 ns rise, 25 MHz, 13 mm², 0.65 A/W peak near 970 nm (E) | $140.91; CONFLICT $150.77 | E |
| `kit-hantek-6022be` | 2 channels; 100 S/s-30 MS/s (24 and 30 CH1-only; 48 MS/s unsupported); ±500 mV most sensitive range; Single trigger; CSV/JSON export; Raspberry Pi packages (R, OpenHantek6022 README [5]). 20 MHz, 8-bit (E); 1 LSB ≈ 3.9 mV (derived) | $64.84 eBay (Abra $129.95) | E |
| `kit-samsung-galaxy-a16-5g` (the user's phone, excluded) | Slow motion **120 fps @HD**; video FHD@30 (E [6]); 8.33 ms per slow-motion frame (derived) | $169.99 (excluded from R-BUD-1) | E |
| `data/lofi-parts.yaml#rpi-5-2gb` (already in the BOM) | `vcgencmd measure_temp` (SoC sensor), `measure_temp pmic`; `get_throttled` bits 0x1 undervoltage, 0x4 throttled, 0x8 soft temperature limit, 0x10000-0x80000 "has occurred". `pmic_read_adc` excludes USB current, so whole-node power needs an inline meter (R [7]). Arm cores throttle progressively from 80 to 85 °C (R [8]) | in the BOM | R |
| `kit-omega-om-el-usb-tc` (optional) | Type K, −200 to 1300 °C, ±1.0 °C | $134.43 Omega | E |

**M1 method (recommended).**

- **Set-up.** CH2 of the scope carries the DET36A2 at the G2 eyebox; `updateText` toggles a full-white canvas patch.
  CH1 carries a Pi GPIO line that the Pi toggles when it writes the cue to the phone socket.
- **What it measures.** Pi send → photon. That is the relay's one-way time plus the app plus BLE plus present, an
  **upper bound** on the `ble_display` leaf. The bound suits a ≤ 260 ms check: if the bound passes, M1 passes. M2's
  round trip estimates the relay part. Using half the round trip assumes a symmetric path (ASSUMED).
- **The Pi-hosted gateway path.** On the community path the GPIO toggles at the gateway's own BLE write, so the
  interval is M1 itself, on one clock.
- **Error.**
  - Sampling at 100 kS/s gives 0.01 ms per sample (derived).
  - The detector rise (14 ns) is negligible.
  - The G2's 60 Hz refresh (`data/cots-display-glasses.yaml#even-realities-g2.refresh_hz`) adds up to 16.7 ms of real
    jitter. The 100 updates measure that jitter; it is not an instrument error.
- **Fallback.** The phone films the eyebox and a Pi-driven LED in one 120 fps frame. Each event is quantised to 8.33
  ms, so a difference carries up to ±8.3 ms, 3.2% of 260 ms (derived).
- **Correction to the design.** The phone that calls `updateText` cannot film its own call time. design.md
  section 6's "240 fps" does not hold for the reference phone.
- **ASSUMED (check on the bench):** the photodiode signal level at the G2 and the Hantek record length at 50 ms/div.

**M15-M17.** The meter sits between the FC41's built-in USB-C plug and the Pi.

- It covers the node's 5 V × 3 A (`data/lofi-parts.yaml#baseus-enerfill-fc41-20k.usb_c_5v_max_a`).
- Whether each measured port is a plug or a receptacle is not stated. If both are receptacles, a 3 A C-C cable is
  needed (not priced).
- The insertion drop is unpublished. Run M16 with and without the meter and compare `get_throttled` 0x1.

### F3. Mass, length, angle, force and light instruments (M7-M14, M20, M21, M23, M24)

| Record | Key specs | Price | Mark |
|---|---|---|---|
| `kit-aws-100-cal-scale` | 100 g × 0.01 g, ±0.01 g readout, 100 g calibration weight included, linearity not published | $23.75 Aztek (special order); $37.19 Zoro | E |
| `kit-mitutoyo-500-196-30-caliper` | 0-150 mm, 0.01 mm resolution, ±0.02 mm | $129.98 Walmart; CONFLICT $48.50-226.87 | E |
| `kit-stanley-33-425d-tape` | 25 ft; no accuracy class | $12.97 Home Depot | E |
| `kit-pesola-41000-medio-1000g` | 1000 g (9.81 N, derived) × 10 g, ±0.3% of load, no peak hold | $64.24 Global Test Supply | E |
| `kit-klein-935dag-angle-gauge` | ±0.1° near 0/90/180°, **±0.2° elsewhere** (so at the 10° wedge) | $30.59 Zoro | E |
| `kit-hioki-ft3424-lux-meter` | **DIN 5032-7 class B, JIS C 1609-1:2006 general class AA**. 20-200,000 lx, 0.01 lx, linearity ±2% rdg (×1.5 above 3,000 lx), cosine ±2% at 30°. Sensor separable on the optional L9820 2 m cable (not included) | $655.38 Test Equipment Depot | E |
| `kit-extech-lt300-light-meter` | ±5%, no class found (low-budget alternative) | $122.38 TEquipment | E |
| `kit-sekonic-l-858d-u` (optional) | 1° spot, 0.1-980,000 cd/m² (CONFLICT on the fL low end), no photometric class | $689.00 Full Compass | E |

- **Scale.** The 0.01 g scale exceeds design.md's 0.1 g, but its 100 g capacity means weighing each head-borne item on
  its own.
- **Force (M23).** No digital peak-hold force gauge under $100 with a stated accuracy turned up. Mark-10 Series 2 50 N
  is $495 and PCE-FM 50N is $488.99 (E). The Pesola spring scale, read from a phone video at release, is the
  low-cost choice. The site safety officer sets the acceptance force.
- **Luminance (M24).** No luminance meter under $300 had specs: a Vituord tester at $326.93 and a TES-137 at $459,
  both Newegg with URLs not captured (scout 3, E).
- **M24 validity.** A near-eye display needs an entrance pupil like the eye's (IEC 63145-20-10 §5.2.1, not read). P2(b)
  keeps `display.luminance_eye_nits` off the ladder. **M24 is deferred**, or done with a borrowed lab meter.

### F4. Acoustic set-up and hangar-noise levels (M19)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Hangar level, NIOSH REL settings (85 dB criterion, 80 dB threshold, 3 dB exchange) | LAVG **73.2 dB(A)** over 1 h 05 min (TWA(8) 64.5) in the Bradley International aircraft repair hangar | [9] Table 1, p. 7 | 2026-12-05 | R |
| Same, OSHA AL / PEL settings | 65.2 / 48.7 dB(A) | [9] Table 1 | 2026-12-05 | R |
| Hangar sources | "power tools, paint spraying, and aircraft taxiing past the hanger" | [9] p. 3 | 2026-12-05 | R |
| Lower bound on the hangar Leq | ≥ 73.2 dB(A): the dosimeter ignores samples below the 80 dB threshold, so LAVG ≤ Leq | derived from [9] p. 3 | 2026-12-05 | derived |
| Ramp | Portland a.m. NIOSH-REL LAVG 90.9 dB(A); two activities > 100 dB(A) 1-min average | [9] Table 1, p. 3 | 2026-12-05 | R |
| Spectra or audio in the report | none | [9] | 2026-12-05 | R |
| Open hangar recording | none found: Freesound 432491 is CC0 but a factory ambience; 268634 is hangar doors only (attribution, no stock use); AeroSonicDB is outdoor flyovers; BBC RemArc is non-commercial | scout 4 extracts | 2026-12-05 | E |
| Report licence | no licence statement in the text. **ASSUMED:** public domain as a US government work (17 U.S.C. 105, not read). Only its levels are used | [9] | 2026-12-05 | R / ASSUMED |
| `kit-reed-r8050-sound-level-meter` | Type 2, ±1.4 dB (datasheet extract); A and C weighting; fast/slow; 0.1 dB; 30-130 dB; IEC 61672-1 class 2 named only by a retailer. $189.00 | E (CONFLICT on weighting and range across extracts) | 2026-12-05 | E |
| `kit-reed-r8090-calibrator` (optional) | 114 dB at 1 kHz for 1/2 in microphones; $179.10 Home Depot; sold as the R8050-KIT, which shows the two fit | E | 2026-12-05 | E |
| `kit-jbl-305p-mkii` | 94 dB max continuous (conditions not stated), 108 dB peak, 49 Hz-20 kHz ±3 dB; $129 sale ($149 list) | E | 2026-12-05 | E |

- **Recommended M19 route (ASSUMED until the host and the safety officer agree in writing).**
  1. Record noise at the host hangar with the phone or `kit-adafruit-3367-usb-mic` while logging the R8050.
  2. Replay it through the JBL at ≤ 1 m.
  3. Set each of 60/65/75/85 dBA at the wearer's head with the meter (A weighting, slow).

  The calibration then rests on the meter, not on the file.
- **Why these levels.** The NIOSH hangar figure (≥ 73.2 dB(A)) lies between the 65 and 75 dBA points. The design's
  derived `audio.asr_noise_dba` of 63.8 lies below it.

### F5. B-69 pilot items

| Record | Pilot list line (research/pilot-protocol.md section 7) | ASSUMED there | Found | Mark |
|---|---|---|---|---|
| `kit-adafruit-3367-usb-mic` | 7, qty 2 | $25 | $5.95 (Adafruit, DigiKey, Mouser); sensitivity not published | E |
| `kit-smallrig-4862-clamp-arm` | 10, qty 2 | $40 | $76.70 B&H sale ($99.99 list); clamp 15 kg, arm 3 kg, 1/4 in-20 and 3/8 in-16 | E |
| `kit-samsung-t7-2tb` | 11, qty 3 | $100 | $149.99, CONFLICT up to $399.99 for the same gray SKU; USB 3.2 Gen 2, 1,050 / 1,000 MB/s | E |
| `kit-avery-22806-labels` | 19 (label printer + labels) | $200 | $17.35 Zoro for 300 × 2 in labels, printed on any office printer. Tag images BSD 2-Clause; tag36h11 has 587 codes, 10 modules total with an 8-module black border (R [10]); 40.6 mm black square on a full label (derived) ≥ 30 mm | E / R |
| `kit-reed-r8050-sound-level-meter` | 18, qty 1 | $250 | $189.00 | E |

B-69's acceptance asks for `pilot-eq-*` ids. This item's spec required `kit-*` ids, so the integrator decides whether
these count.

### F6. Per-M table (design.md section 8, plus M12-HF from P5)

"Kit first" means the measurement needs the delivered LoFi parts. "People" means it needs participants beyond one
operator. Costs are the tool's `price_usd`, counted once at its first use.

| M | What | Instrument record id(s) | Tool cost (USD) | Kit first | People | Status |
|---|---|---|---|---|---|---|
| M1 | G2 text-update latency | `kit-thorlabs-det36a2` + `kit-hantek-6022be`, time reference `rpi-5-2gb` GPIO; fallback `kit-samsung-galaxy-a16-5g` (120 fps) | 205.75 | yes (G2, Pi, app; M27 first) | no | ready on purchase |
| M2 | Pi → phone relay | `rpi-5-2gb` (socket echo) | 0 | yes | no | ready |
| M3 | frame rate and drops | `rpi-5-2gb` | 0 | yes | no | ready |
| M4 | decide step | `rpi-5-2gb` | 0 | Pi only | no | ready |
| M5 | OCR under load | `rpi-5-2gb`; 200 real labels from the host | 0 | yes | no (host supplies labels) | needs host labels |
| M6 | Haiku round trip | `rpi-5-2gb` | 0 (API spend tracked separately) | yes | no | ready |
| M7 | protector mass | `kit-aws-100-cal-scale` | 23.75 | yes | no | ready |
| M8 | Tx board mass and size | `kit-aws-100-cal-scale`, `kit-mitutoyo-500-196-30-caliper` | 129.98 | yes | no | ready |
| M9 | printed parts mass | `kit-aws-100-cal-scale` | 0 | prints | no | ready |
| M10 | cable share, reach, breakaway | `kit-aws-100-cal-scale`, `kit-stanley-33-425d-tape` (pull by hand) | 12.97 | yes | 1 wearer | ready |
| M11 | retainer mass | `kit-aws-100-cal-scale` | 0 | yes | no | ready |
| M12 | protector fit over G2 | `kit-mitutoyo-500-196-30-caliper`; 5-user try-on with no probe near the eyes (the 3 mm feeler is dropped, per eye-protection-integration.md M12 revised) | 0 | yes | **5 users** | ready |
| M12-HF | §9.10 lateral, 1.5 mm rod on a headform | `kit-cadex-en168-headform-medium` (price null), `kit-uxcell-304-rod-1p5x150`, `kit-vermont-gage-pin-1p50mm`, caliper | 13.28 + headform quote | yes (G2 + OG110AF as worn) | no (lab or safety officer witness) | **blocked: headform** |
| M13 | see-through T | `kit-hioki-ft3424-lux-meter` (or `kit-extech-lt300-light-meter`) | 655.38 | yes | no | ready |
| M14 | canvas angular size, image distance | `kit-samsung-galaxy-a16-5g` (user's phone), printed grid, `kit-stanley-33-425d-tape` | 0 (phone excluded) | yes | no | ready |
| M15 | bank Wh at 5 V | `kit-chargerlab-power-z-km003c` | 109.99 | yes | no | ready |
| M16 | Pi load power | `kit-chargerlab-power-z-km003c` | 0 | yes | no | ready |
| M17 | extender power | `kit-chargerlab-power-z-km003c` | 0 | yes | no | ready |
| M18 | pass-through top-up | `kit-chargerlab-power-z-km003c`, `rpi-5-2gb` kernel log | 0 | only if a 65 W charger is added | no | conditional |
| M19 | ASR vs noise | `kit-reed-r8050-sound-level-meter`, `kit-jbl-305p-mkii`, levels `kit-niosh-heta-2000-0408-hangar-noise` (+ `kit-reed-r8090-calibrator` optional) | 318.00 | yes (G2 + phone ASR) | ≥ 1 speaker | **partly blocked: hangar recording needs host consent** |
| M20 | camera aim and coverage | `kit-klein-935dag-angle-gauge`; overhead node (`rpi-camera-module-3-wide` on `kit-smallrig-4862-clamp-arm`) | 30.59 (+ 241.80 shared with the pilot) | yes | 1 wearer | ready |
| M21 | exposure and blur | `kit-hioki-ft3424-lux-meter` (500 lx) | 0 | yes | 1 wearer | ready |
| M22 | thermal in the pouch | `rpi-5-2gb` (`vcgencmd`); `kit-omega-om-el-usb-tc` optional | 0 (+134.43) | yes | no | ready |
| M23 | retention and tether | `kit-pesola-41000-medio-1000g` | 64.24 | yes | 1 wearer; officer sets the force | ready |
| M24 | luminance at the eye | `kit-sekonic-l-858d-u` (optional) | (689.00 optional) | yes | no | **deferred** |
| M25 | AI channels | pilot node, `kit-adafruit-3367-usb-mic`, `kit-samsung-t7-2tb` | pilot equipment | yes | **bench participants** | needs people and host |
| M26 | Z87+ marking | none (visual read) | 0 | yes | no | ready |
| M27 | enterprise enablement | none (software) | 0 | yes | no | ready |
| M28 | RAM on 2 GB | `rpi-5-2gb` | 0 | yes | no | ready |

The `rpi-5-2gb` and `rpi-camera-module-3-wide` ids are `data/lofi-parts.yaml#rpi-5-2gb` and
`data/sensing-compute-power.yaml#rpi-camera-module-3-wide`. A P2(a) record's `instrument` field takes the bare id. Every
M-id therefore has an instrument record, or needs none (M26, M27).

### F7. Tools total (P10, separate from parts)

**Total tools cost (not in R-BUD-1): $1,563.93** at the lowest prices seen ($1,817.02 at the high case). This is the
sum of the 13 core tools in F6:

| Tool | USD |
|---|---|
| KM003C | 109.99 |
| DET36A2 | 140.91 |
| Hantek 6022BE | 64.84 |
| AWS scale | 23.75 |
| Mitutoyo caliper | 129.98 |
| FT3424 | 655.38 |
| R8050 | 189.00 |
| JBL 305P MkII | 129.00 |
| Klein 935DAG | 30.59 |
| Pesola | 64.24 |
| Tape | 12.97 |
| Gauge pin | 4.79 |
| Rods | 8.49 |

Beyond the core set:

- **Shared with the pilot:** one overhead reference node, $241.80 (derived). That is Pi 5 2 GB $77.50, Camera Module 3
  Wide $35, PSU $12.00, cable $2.70, microSD $24.95 and cooler $12.95, all from their records, plus the clamp arm
  $76.70. Core plus node: $1,805.73.
- **Optional:** $1,002.53, made of the R8090 $179.10, the OM-EL-USB-TC $134.43 and the Sekonic $689.00.
- **Lean variant:** $825.18. It drops the photodiode and scope (M1 by 120 fps video) and uses the LT300 instead of
  the FT3424 (no class).
- **Not priced:**
  - the headform (quote only), a head stand and a pin vise;
  - BNC cable and holder for the DET36A2;
  - a 3 A C-C cable if the meter needs one;
  - an audio cable and playback device;
  - a camera case with a 1/4 in-20 thread.
- **B-69 pilot items:** $632.62 for 2 mics, 2 clamp arms, 3 SSDs and 1 label pack. The high case is $1,442.84; the
  SSD sets the swing. The ASSUMED $630 for the same four lines in research/pilot-protocol.md section 7 is close only
  by chance: the SSD is higher and the label printer is gone.
- **The FT3424 is 42% of the core total** (derived). The lux meter is the main lever on tool cost.

**Blocked or deferred for lack of buyable equipment:**

- **M12-HF:** headform, no price.
- **M24:** no classed luminance meter under $300, and validity on a waveguide unknown.
- **M19, partly:** no open hangar recording; the on-site recording needs host consent.
- **Not equipment-blocked:** M5 needs host labels, and M25 needs participants.

## Implications

**LoFi (≤ $1k)**

- design.md section 6 can cite these records instead of "not priced". Tools stay outside R-BUD-1 (P10 §1, §5).
- **M1:** replace "a phone with slow-motion video" with the photodiode-and-scope method and its Pi GPIO time
  reference. The reference phone films at 120 fps.
- **M12:** the try-on uses no feeler. The lateral check is M12-HF on a headform, blocked until a headform, a lab or the
  safety officer's written acceptance of a substitute.
- **M20:** the Klein gauge (±0.2°) replaces the phone inclinometer, whose accuracy is unpublished.
- **M19:** the NIOSH hangar level (≥ 73.2 dB(A)) supports testing up to 85 dBA.

**HiFi (≤ $10k)**

- The FT3424, KM003C, scale, calipers and R8050 serve HiFi first-article checks too.
- FM-1 still needs a lab series (`eye-protection-integration.md`). The same EN 168 headform question applies to any
  HiFi lateral check.

## Open questions

1. **Headform price and lead time.**
   - Ask Cadex for a quote on the EN 168 medium headform (SB078 or the current part) and Humanetics on the ATD-3215.
     Allowing www.cadexinc.com would let a researcher read the data sheet.
   - Alternatively, get a quote from ICS, Colts or Intertek for only the one-device §9.10 test on G2 + OG110AF.
2. **Safety officer decision.** Will the officer accept a mannequin head measured against Figure B1 (a 218, k 156,
   l 64, b 111, e 45 mm) within a stated tolerance? No source settles this. Its answer belongs in the user's
   `build/lofi/safety/` records.
3. **Z87.1-2025.** Does it keep the EN 168:2001 §17 headform or move to ISO 18526-4? The 2025 text was not read.
4. **KM003C connectors.** Are the measured ports plugs or receptacles? What is the insertion drop? Read the delivered
   unit, and compare `get_throttled` 0x1 with and without the meter.
5. **M1 bench checks.** Two unknowns:
   - the DET36A2 signal at the G2 eyebox (load resistor; whether ±500 mV suffices);
   - the Hantek record length at 50 ms/div. A bench check on delivery settles both.
6. **FT3424 sensor head.** Its diameter, against the 47.7 mm G2 lens. Read the Hioki manual (valuetronics.com or
   hioki.com, not allowed).
7. **R8050 manual.** Do A weighting and IEC 61672-1 class 2 hold, and what is the exact range? Read the REED R8050
   manual (cdn.shopify.com, not allowed).
8. **JBL figure.** Under what conditions is the 305P MkII's 94 dB continuous SPL stated? Read the JBL sell sheet.
9. **Hangar recording.** Will the host allow one, and what is its spectrum? Ask the host and the safety officer. An
   octave-band log with a Type 1 or Type 2 analyser would also show how much the JBL's 49 Hz roll-off matters.
10. **Peak-hold force gauge.** Is there one under $100 with a stated accuracy? One search found none.
11. **Unverified prices.** Every price here is a search extract. Allowing these hosts would let a verifier read them:
    www.zoro.com, www.walmart.com, www.bestbuy.com, www.staples.com, www.homedepot.com, omega.com,
    www.globaltestsupply.com, www.testequipmentdepot.com and www.bhphotovideo.com. Also needed: a non-JavaScript
    route to www.thorlabs.com prices.
12. **SSD price.** The Samsung T7 2 TB price spread ($149.99-399.99) needs a dated checkout on order day.

## Sources

1. ANSI/ISEA Z87.1-2020, full text: https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf
   (#page=10 §3, #page=19 §7.1.3, #page=26 §9, #page=29 §9.10-9.11, #page=40-41 Annex B and Figure B1; read
   2026-12-05)
2. Cadex EN168 headform: https://www.cadexinc.com/equipment/headforms/en168-headform/ and
   https://cadexinc.com/wp-content/uploads/2022/05/Headform_EN168.pdf (search extracts, scout 1, 2026-12-05; host
   refused)
3. Humanetics eyeglass headform:
   https://www.humaneticsgroup.com/products/anthropomorphic-test-devices/specialty/headforms/eyeglass-headform (search
   extract, scout 1, 2026-12-05)
4. km003c-rs README: https://raw.githubusercontent.com/okhsunrog/km003c-rs/main/README.md (read 2026-12-05). FNIRSI
   logger README: https://raw.githubusercontent.com/baryluk/fnirsi-usb-power-data-logger/master/README.md (read
   2026-12-05)
5. OpenHantek6022 README: https://raw.githubusercontent.com/OpenHantek/OpenHantek6022/main/README.md (read 2026-12-05)
6. Samsung Galaxy A16 5G spec page:
   https://www.samsung.com/hk_en/smartphones/galaxy-a/galaxy-a16-5g-light-gray-128gb-sm-a1660zagtgy (search extract,
   2026-12-05)
7. Raspberry Pi docs, vcgencmd:
   https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/os/graphics-utilities.adoc
   (read 2026-12-05)
8. Raspberry Pi docs, frequency management:
   https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/raspberry-pi/frequency-management.adoc
   (read 2026-12-05)
9. NIOSH HETA 2000-0408-2825: https://www.cdc.gov/niosh/hhe/reports/pdfs/2000-0408-2825.pdf (read 2026-12-05)
10. AprilTag tag36h11 source: https://raw.githubusercontent.com/AprilRobotics/apriltag/master/tag36h11.c and image
    licence https://raw.githubusercontent.com/AprilRobotics/apriltag-imgs/master/LICENSE (read 2026-12-05)
11. Price and spec extracts (all seen 2026-12-05, hosts refused or not allowed):
    - KM003C, Best Buy:
      https://www.bestbuy.com/product/chargerlab-power-z-km003c-portable-usb-c-fast-charging-tester-pd3-1-qc5-0-digital-voltmeter-ammeter-power-bank-tester-black/CZWLLZRQ7L/sku/10191320
    - KM003C specs, AnandTech:
      https://www.anandtech.com/show/18944/usbc-power-metering-with-the-chargerlab-km003c-a-google-twinkie-alternative/2
    - DET36A2:
      https://thorlabs.com/NewGroupPage9_PF.cfm?Category_ID=77&Guide=10&ObjectGroup_ID=1295 and
      https://www.thorlabs.com/thorproduct.cfm?partnumber=DET36A2
    - Hantek 6022BE: https://www.ebay.com/itm/135371892088 and https://www.hantek.com/products/detail/118
    - AWS-100-CAL: https://www.zoro.com/american-weigh-scales-digital-kitchen-pocket-scale-black-small-aws-100-cal/i/G916317152
    - Mitutoyo 500-196-30: https://www.walmart.com/ip/246923693 and https://uk.rs-online.com/web/p/calipers/2455676
    - Pesola 41000: https://www.globaltestsupply.com/product/pesola-medio-line-metric-spring-scales
    - Mark-10 Series 2: https://mark-10.com/products/force-gauges/series-2/
    - Stanley 33-425D: https://www.homedepot.com/p/Stanley-25-ft-PowerLock-Tape-Measure-33-425D/100019154
    - Uxcell rods: https://www.walmart.com/ip/Uxcell-304-Stainless-Steel-Round-Rods-1-5mm-x-150mm-for-DIY-Craft-Model-Car-20-pack/568274817
    - Vermont Gage pin: https://www.zoro.com/vermont-gage-pin-gage-plus-class-zz-150mm-112101500/i/G9974645/
    - Hioki FT3424:
      https://www.testequipmentdepot.com/hioki-ft3424-light-meter-with-broad-coverage-from-low-to-high-illuminance.html,
      https://www.hioki.com/in-en/products/field-measuring/light-lux/id_5892 and https://www.hioki.com/download/32871
    - Extech LT300: https://www.tequipment.net/Extech/radiometric/light-meters-illuminance-meters/
    - Sekonic L-858D-U: https://www.fullcompass.com/prod/535860-sekonic-l-858d-u-speedmaster-light-meter
    - REED R8050:
      https://www.staples.com/reed-instruments-sound-level-meter-type-2-30-to-130-db-r8050/product_2313783,
      https://www.transcat.com/media/pdf/ReedR8050Datasheet.pdf and
      https://manuals.plus/reed/r8050-dual-range-sound-level-meter-manual
    - REED R8090: https://homedepot.com/p/REED-Instruments-Sound-Level-Calibrator-R8090/306221696
    - JBL 305P MkII: https://www.zzounds.com/item--JBLLSR305PMKII and https://global.jbl.com/studio-monitors/305PMKII.html
    - Klein 935DAG: https://zoro.com/klein-tools-digital-angle-gauge-and-level-935dag/i/G0292967
    - Omega OM-EL-USB-TC: https://omega.com/en-us/p/OM-EL-USB-TC
    - Adafruit 3367: https://www.adafruit.com/product/3367
    - SmallRig 4862: https://www.bhphotovideo.com/c/product/1853319-REG/smallrig_4862_super_clamp_with_magic.html
    - Samsung T7: https://www.samsung.com/us/computing/memory-storage/portable-solid-state-drives/portable-ssd-t7-usb-3-2-2tb--gray--mu-pc2t0t-am
    - Avery 22806: https://www.zoro.com/avery-dennison-avery-square-labels-w-sure-feed-trueblock-2-x-2-white-300pk-22806/i/G910793747
