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
  - Web searches used by this worker: 14 of 15. The cycle-3 fixer re-read the NIOSH report and the OpenHantek6022
    README and used 4 of 4 fixer searches (T7, Mitutoyo, KM003C manual, FT3424); marks **F** below are the fixer's.
- **Price rule:** `price_usd` is the lowest price seen at a named US seller listing the item new and not marked out of
  stock. A marketplace (eBay) price is used only when no retailer price was seen. The **high case** takes the highest
  current (not "was") price seen at a named US retailer or distributor listing the same part new and not out of
  stock. Marketplaces are excluded. Single listings that an extract could not tie to the bare part are named in the
  record but not used. The per-tool high prices are in the F7 table.

## Summary

Every M-id except M12-HF and M24 has a buyable instrument. M19 also needs the host's consent to record, M5 host labels,
and M12 and M25 people. The 13 core **measurement** tools cost **$1,563.93** at the lowest prices seen ($1,853.57 high
case), plus $241.80 for an overhead reference node shared with the pilot. The design.md section 6 fabrication tools
(FDM printer, flush cutters, screwdriver) are not priced, and the laptop stays excluded (P10 §1), so P10's tools total
is at least $1,563.93. Tools stay outside R-BUD-1 (P10).

- **M12-HF is blocked.** Z87.1-2020 §9.10 uses the EN 168:2001 headform (12 mm, 50 IRHD skin). No price is published
  and no source accepts a retail mannequin. Annex B allows another headform only if "demonstrated to give equivalent
  results", so a substitute needs the site safety officer's written acceptance, or a lab.
- **M24 is deferred:** no classed luminance meter under $300 was found.
- **M1:** the reference phone (Galaxy A16 5G) films Slow Motion at 120 fps on regional spec pages, not 240; the US
  model's Super Slow Motion rate is unstated (CONFLICT). Use a photodiode and scope with a Pi GPIO time reference. The
  M1 pass line is ≤ 250 ms on the phone paths and ≤ 260 ms with the Pi as host.
- **M19:** NIOSH measured a repair hangar at LAVG 73.2 dB(A), so its Leq was at least that, and an aircraft engine
  repair facility at ≥ 81.7 dB(A).
- **B-69 pilot items:** $857.02 for the four lines, against $630 ASSUMED in research/pilot-protocol.md section 8.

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
| 1.50 mm gauge pin | Vermont Gage Class ZZ plus pin 112101500, **$4.79** (Zoro). 50.8 mm long. Tolerance "+.005/-.000", unit not stated. A plus pin is at or over 1.50 mm, so it is a **caliper check only**, never the probe | `kit-vermont-gage-pin-1p50mm` | 2026-12-05 | E |

**Headform answer.**

1. **What §9.10 specifies.** The EN 168:2001 §17 headform (Annex B), medium size, mounted vertically, with a nominal
   12 mm skin of (50 ± 5) IRHD polyurethane over a core. The probe is a 1.5 mm × 125 mm rod at six horizontal
   positions; "other suitable probes may be used". §9.10 sets no mass or stiffness [1].
2. **Is a retail mannequin head acceptable?** No source says so. The only route the standard gives is equivalence:
   "known or demonstrated to give equivalent results" (Annex B), and alternative methods "shown to perform
   equivalently" (§9 intro). A retail mannequin has none of the specified skin. Mannequin geometry near the eyes and
   temples decides where the protector sits. **ASSUMED: a mannequin is not acceptable until accepted in writing.**
   This is more conservative than, and conflicts with, the ASSUMED in `research/eye-protection-integration.md` (M12
   revised) that "a mannequin headform approximates the Z87.1 headform"; that note's owner should align it
   (follow-up).
3. **What would settle it**, in order of cost:
   - (a) **The site safety officer.** The officer accepts, in writing, a mannequin whose a, k, l, b and e dimensions
     (calipers and tape) fall within a stated tolerance of Figure B1. The tolerance is the officer's to set; no source
     gives one. The officer must also accept the missing 12 mm (50 ± 5) IRHD polyurethane skin (Annex B, [1]
     #page=40). The result is a site acceptance record (CYCLE.md Rule 5; P5 (c)), not a Z87.1 §9.10 result, and it
     does not make the assembly Z87.1-compliant. The acceptance becomes part of the user's wear-gate records under
     `build/lofi/safety/`, which only the user writes (CYCLE.md Rule 5).
   - (b) **A lab.** ICS Laboratories, Colts or Intertek runs the one-device §9.10 test on its own EN 168 medium
     headform with the G2 + OG110AF as worn. Annex A needs 1 device. No lab publishes a price
     (`data/eye-protection-integration.yaml#eyepro-z87-test-labs`).
   - (c) **Buy the headform.** A Cadex EN 168 medium headform, on quote.
4. **Probe.** Use a Uxcell rod that reads ≤ 1.48 mm on the calipers (1.50 mm less the caliper's ±0.02 mm), held at
   125 mm. A wider probe (1/16 in = 1.5875 mm, a 1.55 mm drill blank, or the plus gauge pin) cannot enter an opening
   just over 1.5 mm, so it passes a protector that should fail (derived from §7.1.3). A thinner rod only makes the
   check stricter. The gauge pin checks the caliper reading at 1.50 mm and is not a probe.
5. **Standard-text specs are not conformance.** The `standard_*` specs on `kit-cadex-en168-headform-medium` and
   `kit-uxcell-304-rod-1p5x150` state what Z87.1-2020 requires, not what those products meet. Never cite them as
   evidence of conformance or as the src of `safety.z87` (the same warning as `research/eye-protection-integration.md`
   gives for the `eyepro-` standard-text records).
6. **Edition.** Z87.1-2025 is the current edition (published 2026-01-08, `research/eye-protection-integration.md`).
   M12-HF follows the 2020 text that P5 cites until the 2025 text is read.

### F2. Electrical and timing instruments (M1, M2, M15-M18, M22)

| Record | Key specs (mark) | Price | Mark |
|---|---|---|---|
| `kit-chargerlab-power-z-km003c` | PC streaming at 2/10/50/1000 SPS; energy integrated on the host; Linux (R, km003c-rs README [4]). 0-50 V, 0-6 A, 240 W EPR (E). Two USB-C ports for the current path, reportedly one plug and one receptacle, plus a USB-C HID port for the PC (E; the plug/receptacle detail is a red-team extract of the user manual, not re-seen by the fixer). Accuracy: no % of reading found; the manual's reported "accuracy" figures (0.00002 V, 0.000003 A) read as resolution (CONFLICT, E) | $109.99 Best Buy listing (seller not captured) | E |
| `kit-thorlabs-det36a2` | 350-1100 nm, 14 ns rise, 25 MHz, 13 mm², 0.65 A/W peak near 970 nm (E) | $140.91; CONFLICT $150.77 | E |
| `kit-hantek-6022be` | 2 channels; 100 S/s-30 MS/s (24 and 30 CH1-only; 48 MS/s unsupported); ±500 mV most sensitive range; Single trigger; CSV/JSON export; Raspberry Pi packages (R, OpenHantek6022 README [5]). 20 MHz, 8-bit (E); 1 LSB ≈ 3.9 mV (derived) | $64.84 eBay (Abra $129.95) | E |
| `kit-samsung-galaxy-a16-5g` (the user's phone, excluded) | Slow Motion **120 fps @HD** on regional pages (SM-A1660, SM-A166E/B/P); video FHD@30 (E [6]); 8.33 ms per slow-motion frame (derived). CONFLICT for the US SM-A166U: Samsung US's camera guide lists a Super Slow Motion mode at an unstated, higher rate (red-team extract) | $169.99 (excluded from R-BUD-1) | E |
| `data/lofi-parts.yaml#rpi-5-2gb` (already in the BOM) | `vcgencmd measure_temp` (SoC sensor), `measure_temp pmic`; `get_throttled` bits 0x1 undervoltage, 0x4 throttled, 0x8 soft temperature limit, 0x10000-0x80000 "has occurred". `pmic_read_adc` excludes USB current, so whole-node power needs an inline meter (R [7]). Arm cores throttle progressively from 80 to 85 °C (R [8]) | in the BOM | R |
| `kit-omega-om-el-usb-tc` (optional) | Type K, −200 to 1300 °C, ±1.0 °C | $134.43 Omega | E |

**M1 method (recommended).**

- **Set-up.** CH2 of the scope carries the DET36A2 at the G2 eyebox; `updateText` toggles a full-white canvas patch.
  CH1 carries a Pi GPIO line that the Pi toggles when it writes the cue to the phone socket.
- **What it measures.** Pi send → photon. That is the relay's one-way time plus the app plus BLE plus present, an
  **upper bound** on the photon figure that replaces both `ble_display` and `display_frame`
  (`research/g2-display-path.md` F2). M1's pass lines are **≤ 250 ms on the phone paths** and ≤ 260 ms with the Pi
  as host (same source). This route is a phone path, so a bound ≤ 250 ms passes M1; between 250 and 260 ms, M2's
  relay figure decides. M2's round trip estimates the relay part. Using half the round trip assumes a symmetric path
  (ASSUMED).
- **The Pi-hosted gateway path.** The GPIO toggles immediately before the `POST /api/display` call, where
  `research/g2-display-path.md` (decision-tree step 3) timestamps M1, so the interval includes the gateway's 0-100 ms
  text queue. Run at the lowest stable `text_queue_interval_ms` and at the default 100. The line here is ≤ 260 ms.
- **Window.** Set the scope window longer than the slowest expected update, not just the pass line: 50 ms/div × 10
  div = 500 ms (the 10-division screen is ASSUMED).
- **Error.**
  - The OpenHantek6022 README says a 10-100 ms/div timebase gives 100-10 kS/s [5] (F), so at 50 ms/div expect about
    20 kS/s, 0.05 ms per sample, and about 10,000 samples per screen (derived).
  - The detector rise (14 ns) is negligible.
  - The G2's 60 Hz refresh (`data/cots-display-glasses.yaml#even-realities-g2.refresh_hz`) adds up to 16.7 ms of real
    jitter. The 100 updates measure that jitter; it is not an instrument error.
- **Bench set-up (ASSUMED, check on the bench).** Run OpenHantek6022 on the design.md section 6 laptop, not on the node
  Pi under test: the GUI needs OpenGL [5], and its load would perturb M1 and M28. Run in a dark room or with an
  opaque shroud over the G2's outer lens face, because room light through the see-through lens adds photocurrent
  that could swamp or saturate the ±500 mV range.
- **Fallback.** The phone films the eyebox and a Pi-driven LED in one 120 fps frame. Each event is quantised to 8.33
  ms, so a difference carries up to ±8.3 ms, 3.3% of the 250 ms phone-path line (derived: 8.33 / 250). ASSUMED: the
  same phone can film at 120 fps while it runs the app that calls `updateText`; otherwise a second camera is needed
  (not priced).
- **Correction to the design.** The phone that calls `updateText` cannot film its own call time. design.md section 8
  M1's "240 fps video" is not confirmed for the reference phone (section 6 asks only for "a phone with slow-motion
  video"). Check the Super Slow Motion rate on the delivered SM-A166U.
- **ASSUMED (check on the bench):** the photodiode signal level at the G2 and the Hantek record length at 50 ms/div.

**M15-M17.** The meter sits between the FC41's built-in USB-C plug and the Pi.

- It covers the node's 5 V × 3 A (`data/lofi-parts.yaml#baseus-enerfill-fc41-20k.usb_c_5v_max_a`).
- A user-manual extract (red team, UNVERIFIED) reports one plug and one receptacle on the measured path: then the
  FC41 plug goes into the meter and the meter's plug into the Pi 5, with no extra cable. Only if the delivered unit
  has two receptacles is a 3 A C-C cable needed (not priced).
- The insertion drop is unpublished. Run M16 with and without the meter and compare `get_throttled` 0x1.

### F3. Mass, length, angle, force and light instruments (M7-M14, M20, M21, M23, M24)

| Record | Key specs | Price | Mark |
|---|---|---|---|
| `kit-aws-100-cal-scale` | 100 g × 0.01 g, ±0.01 g readout, 100 g calibration weight included, linearity not published | $23.75 Aztek (special order); $37.19 Zoro | E |
| `kit-mitutoyo-500-196-30-caliper` | 0-150 mm, 0.01 mm resolution, ±0.02 mm. **Discontinued** per dealers; MRM Metrology names the 500-196-32 as its replacement (E, F). Price the successor on order day (ASSUMED) | $129.98 Walmart (remaining stock); CONFLICT $48.50-226.87 | E |
| `kit-stanley-33-425d-tape` | 25 ft; no accuracy class | $12.97 Home Depot | E |
| `kit-pesola-41000-medio-1000g` | 1000 g (9.81 N, derived) × 10 g, ±0.3% of load, no peak hold | $64.24 Global Test Supply | E |
| `kit-klein-935dag-angle-gauge` | ±0.1° near 0/90/180°, **±0.2° elsewhere** (so at the 10° wedge) | $30.59 Zoro | E |
| `kit-hioki-ft3424-lux-meter` | **DIN 5032-7 class B, JIS C 1609-1:2006 general class AA**. 5 ranges from 20 lx to 200,000 lx full scale (reading ASSUMED until the manual is read), 0.01 lx resolution, linearity ±2% rdg (×1.5 above 3,000 lx), cosine ±2% at 30°. Sensor separable on the optional L9820 2 m cable (not included) | $655.38 Test Equipment Depot; $731.00 TestEquity (F) | E |
| `kit-extech-lt300-light-meter` | ±5%, no class found (low-budget alternative) | $122.38 TEquipment | E |
| `kit-sekonic-l-858d-u` (optional) | 1° spot, 0.1-980,000 cd/m² (CONFLICT on the fL low end), no photometric class | $689.00 Full Compass | E |

- **Scale.** The 0.01 g scale exceeds design.md's 0.1 g, but its 100 g capacity means weighing each head-borne item on
  its own.
- **Force (M23).** No digital peak-hold force gauge under $100 with a stated accuracy turned up. Mark-10 Series 2 50 N
  is $495 (E). A PCE-FM 50N was seen near the same price, but its listing URL was not captured, so no price is kept.
  The Pesola spring scale, read from a phone video at release, is the low-cost choice. The site safety officer sets
  the acceptance force.
- **Angle (M20).** The Klein gauge is far larger than the camera board, so read it on a flat reference face printed
  parallel to the board and on a straightedge along the datum line, and take the difference. Face alignment, not the
  gauge's ±0.2°, sets the uncertainty: repeat 5 times and report the spread (ASSUMED method).
- **Luminance (M24).** The scout found no luminance meter under $300 with specs. The cheapest it saw (a Vituord tester
  and a TES-137, both on Newegg above $300) have no captured listing URL, so no prices are kept (scout 3, E). The
  finding rests on the absence statement.
- **M24 validity.** A near-eye display needs an entrance pupil like the eye's (IEC 63145-20-10 §5.2.1, not read). P2(b)
  keeps `display.luminance_eye_nits` off the ladder. **M24 is deferred**, or done with a borrowed lab meter.

### F4. Acoustic set-up and hangar-noise levels (M19)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Hangar level, NIOSH REL settings (85 dB criterion, 80 dB threshold, 3 dB exchange) | LAVG **73.2 dB(A)** over 1 h 05 min (TWA(8) 64.5) in the Bradley International aircraft repair hangar | [9] Table 1, p. 7 | 2026-12-05 | R |
| Same, OSHA AL / PEL settings | 65.2 / 48.7 dB(A) | [9] Table 1 | 2026-12-05 | R |
| Hangar sources | "power tools, paint spraying, and aircraft taxiing past the hanger" | [9] p. 3 | 2026-12-05 | R |
| Lower bound on the hangar Leq | ≥ 73.2 dB(A): the dosimeter ignores samples below the 80 dB threshold, so LAVG ≤ Leq | derived from [9] p. 3 | 2026-12-05 | derived |
| Aircraft engine repair facility | NIOSH-REL LAVG **81.7 dB(A)** over 00:51 (OSHA-AL 79.3); so Leq ≥ 81.7 by the same threshold argument | [9] Table 1, p. 7 | 2026-12-05 | R (F) |
| Airport inspection samples (ramp and terminal time) | NIOSH-REL LAVG 76.5 (Bedford) to 90.9 dB(A) (Portland a.m., which includes terminal time); at Portland a.m. two activities exceeded a 1-min average of 100 dB(A). The report does not say which (the logged activities were APU-powered jets, a GPU-powered turboprop and an unpowered turboprop) | [9] Table 1, p. 3 | 2026-12-05 | R (F) |
| Spectra or audio in the report | none | [9] | 2026-12-05 | R |
| Open hangar recording | none found: Freesound 432491 is CC0 but a factory ambience; 268634 is hangar doors only (attribution, no stock use); AeroSonicDB is outdoor flyovers; BBC RemArc is non-commercial | scout 4 extracts | 2026-12-05 | E |
| Report licence | "This report is not copyrighted and may be freely reproduced." Only its levels are used | [9] PDF p. 2 (Acknowledgments and Availability of Report) | 2026-12-05 | R (F) |
| `kit-reed-r8050-sound-level-meter` | Type 2, ±1.4 dB (datasheet extract); A and C weighting; fast/slow; 0.1 dB; 30-130 dB; IEC 61672-1 class 2 named only by a retailer. $189.00 | E (CONFLICT on weighting and range across extracts) | 2026-12-05 | E |
| `kit-reed-r8090-calibrator` (optional) | 114 dB at 1 kHz for 1/2 in microphones; $179.10 Home Depot; sold as the R8050-KIT, which shows the two fit | E | 2026-12-05 | E |
| `kit-jbl-305p-mkii` | 94 dB max continuous (conditions not stated), 108 dB peak, 49 Hz-20 kHz ±3 dB; $129 sale ($149 list) | E | 2026-12-05 | E |

- **Recommended M19 route (ASSUMED until the host and the safety officer agree in writing).**
  1. Record noise at the host hangar with the phone or `kit-adafruit-3367-usb-mic` while logging the R8050.
  2. Replay it through the JBL at ≤ 1 m.
  3. Set each of 60/65/75/85 dBA at the wearer's head with the meter (A weighting, slow).

  The calibration then rests on the meter, not on the file.
- **Why these levels.** The hangar's Leq is at least 73.2 dB(A), above the 65 dBA point (a lower bound, not a point
  value). The engine repair facility (≥ 81.7 dB(A)) and the airport inspection samples (76.5-90.9 dB(A)) span the 75
  and 85 dBA points. The design's derived `audio.asr_noise_dba` of 63.8 lies below all of them.
- **Recogniser.** design.md rev 1.1 section 8 M19 routes the G2 mics to phone ASR; `designs/lofi/params.yaml` rev 1.2
  (committed) moves recognition to Vosk on the Pi through the gateway. The instruments are the same either way.

### F5. B-69 pilot items

| Record | Pilot list line (research/pilot-protocol.md section 8) | ASSUMED there | Found | Mark |
|---|---|---|---|---|
| `kit-adafruit-3367-usb-mic` | 7, qty 2 | $25 | $5.95 (Adafruit, DigiKey, Mouser); sensitivity not published | E |
| `kit-smallrig-4862-clamp-arm` | 10, qty 2 | $40 | $76.70 B&H sale ($99.99 list); clamp 15 kg, arm 3 kg, 1/4 in-20 and 3/8 in-16 | E |
| `kit-samsung-t7-2tb` | 11, qty 3 | $100 | $224.79 Staples (F). CONFLICT: $149.99 on a T5-slug Samsung page (probably stale, not used), $339.99 canonical Samsung page, $359.99 Best Buy, $399.99 Walmart and Abt; USB 3.2 Gen 2, 1,050 / 1,000 MB/s | E |
| `kit-avery-22806-labels` | 19 (label printer + labels) | $200 | $17.35 Zoro for 300 × 2 in labels, printed on an office printer (not priced). Tag images BSD 2-Clause; tag36h11 has 587 codes, 10 modules total with an 8-module black border (R [10]). A full-label tag is 50.8 mm across 10 modules (5.08 mm modules, 40.6 mm black square; derived), above the protocol's 30 mm total width and 2.8 mm module minimum (research/pilot-protocol.md section 5.1) | E / R |
| `kit-reed-r8050-sound-level-meter` | 18, qty 1 | $250 | $189.00 | E |

B-69's acceptance asks for `pilot-eq-*` ids. This item's spec required `kit-*` ids, so the integrator decides whether
these count.

### F6. Per-M table (design.md section 8, plus M12-HF from P5)

"Kit first" means the measurement needs the delivered LoFi parts. "People" means it needs participants beyond one
operator. Costs are the tool's `price_usd`, counted once at its first use.

| M | What | Instrument record id(s) | P2 `instrument` value (one id per record) | Tool cost (USD) | Kit first | People | Status |
|---|---|---|---|---|---|---|---|
| M1 | G2 text-update latency | `kit-thorlabs-det36a2` + `kit-hantek-6022be`, time reference `rpi-5-2gb` GPIO; fallback `kit-samsung-galaxy-a16-5g` (120 fps) | `kit-hantek-6022be` (video fallback: `kit-samsung-galaxy-a16-5g`) | 205.75 | yes (G2, Pi, app; M27 first) | no | ready on purchase |
| M2 | Pi → phone relay | `rpi-5-2gb` (socket echo) | `rpi-5-2gb` | 0 | yes | no | ready |
| M3 | frame rate and drops | `rpi-5-2gb` | `rpi-5-2gb` | 0 | yes | no | ready |
| M4 | decide step | `rpi-5-2gb` | `rpi-5-2gb` | 0 | Pi only | no | ready |
| M5 | OCR under load | `rpi-5-2gb`; 200 real labels from the host | `rpi-5-2gb` | 0 | yes | no (host supplies labels) | needs host labels |
| M6 | Haiku round trip | `rpi-5-2gb` | `rpi-5-2gb` | 0 (API spend tracked separately) | yes | no | ready |
| M7 | protector mass | `kit-aws-100-cal-scale` | `kit-aws-100-cal-scale` | 23.75 | yes | no | ready |
| M8 | Tx board mass and size | `kit-aws-100-cal-scale`, `kit-mitutoyo-500-196-30-caliper` | two records: mass `kit-aws-100-cal-scale`, size `kit-mitutoyo-500-196-30-caliper` | 129.98 | yes | no | ready (caliper discontinued: buy the successor) |
| M9 | printed parts mass | `kit-aws-100-cal-scale` | `kit-aws-100-cal-scale` | 0 | prints | no | ready |
| M10 | cable share, reach, breakaway | `kit-aws-100-cal-scale`, `kit-stanley-33-425d-tape` (pull by hand) | mass `kit-aws-100-cal-scale`; reach `kit-stanley-33-425d-tape` | 12.97 | yes | 1 wearer | ready |
| M11 | retainer mass | `kit-aws-100-cal-scale` | `kit-aws-100-cal-scale` | 0 | yes | no | ready |
| M12 | protector fit over G2 | `kit-mitutoyo-500-196-30-caliper`; 5-user try-on with no probe near the eyes (the 3 mm feeler is dropped, per eye-protection-integration.md M12 revised) | caliper sizes: `kit-mitutoyo-500-196-30-caliper`; the try-on is a P5 (b) wear-gate test record | 0 | yes | **5 users** | ready |
| M12-HF | §9.10 lateral, 1.5 mm rod on a headform | `kit-cadex-en168-headform-medium` (price null), `kit-uxcell-304-rod-1p5x150` (rod ≤ 1.48 mm on the caliper), `kit-vermont-gage-pin-1p50mm` (caliper check only), caliper | none: a P5 (b) wear-gate test record (`date`, `operator`, `lab_or_site`, `part_lot_or_serial`, `revision`, `result`, `log`; no `instrument` field) under `build/lofi/safety/`, user-only; name the probe and headform in its log | 13.28 + headform quote | yes (G2 + OG110AF as worn) | no (lab or safety officer witness) | **blocked: headform** |
| M13 | see-through T | `kit-hioki-ft3424-lux-meter` (or `kit-extech-lt300-light-meter`) | `kit-hioki-ft3424-lux-meter` | 655.38 | yes | no | ready |
| M14 | canvas angular size, image distance | `kit-samsung-galaxy-a16-5g` (user's phone), printed grid, `kit-stanley-33-425d-tape`. Image distance by parallax: move a target along the tape until it shows no parallax against the canvas as the phone camera shifts across the eyebox (ASSUMED method; a camera with a focus-distance scale is the alternative, not priced) | ppd `kit-samsung-galaxy-a16-5g`; image distance `kit-stanley-33-425d-tape` | 0 (phone excluded) | yes | no | ppd ready; image distance: method ASSUMED |
| M15 | bank Wh at 5 V | `kit-chargerlab-power-z-km003c` | `kit-chargerlab-power-z-km003c` | 109.99 | yes | no | ready |
| M16 | Pi load power | `kit-chargerlab-power-z-km003c` | `kit-chargerlab-power-z-km003c` | 0 | yes | no | ready |
| M17 | extender power | `kit-chargerlab-power-z-km003c` | `kit-chargerlab-power-z-km003c` | 0 | yes | no | ready |
| M18 | pass-through top-up | `kit-chargerlab-power-z-km003c`, `rpi-5-2gb` kernel log | `kit-chargerlab-power-z-km003c` | 0 | only if a 65 W charger is added | no | conditional |
| M19 | ASR vs noise | `kit-reed-r8050-sound-level-meter`, `kit-jbl-305p-mkii`, levels `kit-niosh-heta-2000-0408-hangar-noise` (+ `kit-reed-r8090-calibrator` optional) | `kit-reed-r8050-sound-level-meter` | 318.00 | yes (G2 + ASR: phone in design.md rev 1.1, Vosk on the Pi in params.yaml rev 1.2) | ≥ 1 speaker | **partly blocked: hangar recording needs host consent** |
| M20 | camera aim and coverage | `kit-klein-935dag-angle-gauge`; overhead node (`rpi-camera-module-3-wide` on `kit-smallrig-4862-clamp-arm`) | aim `kit-klein-935dag-angle-gauge`; coverage `rpi-camera-module-3-wide` | 30.59 (+ 241.80 shared with the pilot) | yes | 1 wearer | ready |
| M21 | exposure and blur | `kit-hioki-ft3424-lux-meter` (500 lx) | OCR result `rpi-5-2gb`; the 500 lx set-point `kit-hioki-ft3424-lux-meter` | 0 | yes | 1 wearer | ready |
| M22 | thermal in the pouch | `rpi-5-2gb` (`vcgencmd`); `kit-omega-om-el-usb-tc` optional | `rpi-5-2gb` | 0 (+134.43) | yes | no | ready |
| M23 | retention and tether | `kit-pesola-41000-medio-1000g` | `kit-pesola-41000-medio-1000g` | 64.24 | yes | 1 wearer; officer sets the force | ready |
| M24 | luminance at the eye | `kit-sekonic-l-858d-u` (optional) | `kit-sekonic-l-858d-u` | (689.00 optional) | yes | no | **deferred** |
| M25 | AI channels | pilot node, `kit-adafruit-3367-usb-mic`, `kit-samsung-t7-2tb` | `rpi-camera-module-3-wide` (pilot capture node) | pilot equipment | yes | **bench participants** | needs people and host |
| M26 | Z87+ marking | none (visual read) | none: a P5 (b) wear-gate test record | 0 | yes | no | ready |
| M27 | enterprise enablement | none (software) | none (pass/fail) | 0 | yes | no | ready |
| M28 | RAM on 2 GB | `rpi-5-2gb` | `rpi-5-2gb` | 0 | yes | no | ready |

The `rpi-5-2gb` and `rpi-camera-module-3-wide` ids are `data/lofi-parts.yaml#rpi-5-2gb` and
`data/sensing-compute-power.yaml#rpi-camera-module-3-wide`. A P2(a) record's `instrument` field takes **exactly one**
bare id (or `data/<file>.yaml#<id>`): `calc/sources.py` `_instrument_ok()` runs `str()` on the field, so a list
resolves to no record and the record grades 0. Measurements with two quantities (M8, M10, M20, M21) get one record per
quantity. Every M-id therefore has an instrument record, or needs none (M26, M27, and M12-HF as a wear-gate test).

**Design revision caveat.** The rows follow design.md section 8 at HEAD (rev 1.1). `designs/lofi/params.yaml` at HEAD
is already rev 1.2: the camera moves to a head strap, the printed tether clips go, the G2 gets its own retainer, and ASR
moves to Vosk on the Pi. Once design.md rev 1.2 lands, re-check the M9 (no clips), M19 (recogniser), M20 (wedge datum)
and M23 (retainer, not clips) rows against the new section 8; the instruments do not change.

### F7. Tools total (P10, separate from parts)

**Measurement-instrument tools (not in R-BUD-1): $1,563.93** at the lowest prices seen ($1,853.57 at the high case),
the 13 core tools in F6. **P10 total tools cost: at least $1,563.93.** It also needs the fabrication tools listed
under "Not priced" below and the headform (quote only).

| Tool | Low USD (`price_usd`) | High USD | High-case seller |
|---|---|---|---|
| KM003C | 109.99 | 109.99 | Best Buy listing (Newegg third-party sellers excluded as marketplace) |
| DET36A2 | 140.91 | 150.77 | Thorlabs (CONFLICT between extracts) |
| Hantek 6022BE | 64.84 | 129.95 | Abra Electronics, US$ listing (whether it is US-based was not checked) |
| AWS scale | 23.75 | 37.19 | Zoro |
| Mitutoyo caliper | 129.98 | 226.87 | PartsSource (model discontinued; successor not priced) |
| FT3424 | 655.38 | 731.00 | TestEquity (F); Global Test Supply regular price is the same |
| R8050 | 189.00 | 189.00 | Staples / eBay new |
| JBL 305P MkII | 129.00 | 149.00 | zZounds list |
| Klein 935DAG | 30.59 | 37.92 | Crescent Electric |
| Pesola | 64.24 | 64.24 | Global Test Supply (Avinet $78.00 shown unavailable, excluded) |
| Tape | 12.97 | 14.36 | Home Depot (second extract) |
| Gauge pin | 4.79 | 4.79 | Zoro |
| Rods | 8.49 | 8.49 | Walmart |
| **Total** | **1,563.93** | **1,853.57** | derived |

The worker's earlier high case ($1,817.02) took the FT3424 at Global Test Supply's $694.45 sale price; under the
stated rule TestEquity's current $731.00 is the high. Not used: a Transcat page at $993.00 and TEquipment at $852.00,
which the extracts did not tie to the bare unit.

Beyond the core set:

- **Shared with the pilot:** one overhead reference node, $241.80 (derived). That is Pi 5 2 GB $77.50, Camera Module 3
  Wide $35, PSU $12.00, cable $2.70, microSD $24.95 and cooler $12.95, all from their records, plus the clamp arm
  $76.70. Core plus node: $1,805.73. Its clamp arm is one of the two B-69 clamp arms below: do not add the node and
  the B-69 total together without removing $76.70.
- **Optional:** $1,002.53, made of the R8090 $179.10, the OM-EL-USB-TC $134.43 and the Sekonic $689.00.
- **Lean variant:** $825.18. It drops the photodiode and scope (M1 by 120 fps video) and uses the LT300 instead of
  the FT3424 (no class).
- **Not priced:**
  - the design.md section 6 fabrication tools: an FDM 3D printer with PETG settings (a tool under P10 §7, since the
    PETG is a part line in `designs/lofi/bom.csv`), flush cutters and a small Phillips screwdriver. ASSUMED owned or
    makerspace (design.md section 6); P10 §5 spends no search only to price tools. The laptop with Raspberry Pi
    Imager and Android Studio (also used for OpenHantek6022 and KM003C logging) stays excluded (P10 §1);
  - the office printer for the AprilTag labels (ASSUMED owned or site-provided);
  - the headform (quote only), a head stand and a pin vise;
  - BNC cable, holder and light shroud for the DET36A2;
  - a 3 A C-C cable, only if the delivered meter has two receptacles;
  - an audio cable and playback device;
  - a camera case with a 1/4 in-20 thread;
  - a successor caliper (500-196-32 or equivalent), if the 500-196-30 stock is gone.
  P10's tools total is incomplete until these are priced.
- **B-69 pilot items: $857.02** for 2 mics, 2 clamp arms, 3 SSDs at Staples $224.79 and 1 label pack (derived). The
  high case is **$1,443.64**: 2 × 5.95, 2 × 99.99 (SmallRig list), 3 × 399.99 (Walmart and Abt T7) and 31.79 (Quill
  labels). The SSD sets the swing: at the doubtful $149.99 the four lines would cost $632.62, and at the canonical
  Samsung page's $339.99 they cost $1,202.62 (derived). The ASSUMED $630 for the same four lines in
  research/pilot-protocol.md section 8 is $227.02 below the low case: the SSD costs more and the label printer is
  gone.
- **The FT3424 is 42% of the core low total** (derived: 655.38 / 1,563.93). The lux meter is the main lever on tool
  cost.

**Blocked or deferred for lack of buyable equipment:**

- **M12-HF:** headform, no price.
- **M24:** no classed luminance meter under $300, and validity on a waveguide unknown.
- **M19, partly:** no open hangar recording; the on-site recording needs host consent.
- **Not equipment-blocked:** M5 needs host labels, M12 five users, and M25 participants. M14's image-distance method
  is ASSUMED.

## Implications

**LoFi (≤ $1k)**

- design.md section 6 can cite these records instead of "not priced", stating $1,563.93 as the measurement-tool
  subtotal with the fabrication tools (printer, cutters, screwdriver) listed as not priced. Tools stay outside
  R-BUD-1 (P10 §1, §5).
- **M1:** replace "a phone with slow-motion video" and section 8's "240 fps video" with the photodiode-and-scope
  method and its Pi GPIO time reference, judged against ≤ 250 ms on the phone paths and ≤ 260 ms with the Pi as host
  (gateway: timestamp at the POST call). The reference phone's Slow Motion mode films at 120 fps.
- **M12:** the try-on uses no feeler. The lateral check is M12-HF on a headform, blocked until a headform, a lab or the
  safety officer's written acceptance of a substitute.
- **M20:** the Klein gauge (±0.2°) replaces the phone inclinometer, whose accuracy is unpublished; face alignment,
  not the gauge, sets the uncertainty.
- **M19:** the NIOSH hangar level (≥ 73.2 dB(A)) supports the 65 and 75 dBA points; the engine-repair (≥ 81.7 dB(A))
  and airport inspection (up to 90.9 dB(A)) levels support testing up to 85 dBA.
- **P2 records:** each measurement record names exactly one instrument id (F6 column).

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
3. **Z87.1-2025.** It is the current edition (published 2026-01-08, `research/eye-protection-integration.md`); M12-HF
   follows the 2020 text that P5 cites until the 2025 text is read (ISEA sells it at $65, same note). Does 2025 keep
   the EN 168:2001 §17 headform or move to ISO 18526-4?
4. **KM003C connectors and accuracy.** A user-manual extract reports one plug and one receptacle and "accuracy"
   figures that read as resolution; manuals.plus is refused. Confirm on the delivered unit. What is the insertion
   drop? Compare `get_throttled` 0x1 with and without the meter.
5. **M1 bench checks.** Three unknowns:
   - the DET36A2 signal at the G2 eyebox (load resistor; whether ±500 mV suffices; ambient light through the lens);
   - the Hantek record length at 50 ms/div (about 10,000 samples per screen is derived from the README, ASSUMED);
   - whether the reference phone can film at 120 fps while running the display app, and the Super Slow Motion rate
     on the delivered SM-A166U.
   A bench check on delivery settles all three.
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
12. **SSD price.** The Samsung T7 2 TB price spread ($224.79-399.99 not marked out of stock; $149.99 on a doubtful T5-slug page)
    needs a dated checkout on order day.
13. **Caliper successor.** The 500-196-30 is discontinued per dealers. Price the 500-196-32 (or an equivalent
    0-150 mm, ±0.02 mm caliper) on order day.
14. **M14 image distance.** Is the parallax method adequate for the G2's virtual image, or is a camera with a
    focus-distance scale needed?
15. **Design rev 1.2.** Re-check the F6 rows for M9, M19, M20 and M23 once design.md rev 1.2 lands.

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
5. OpenHantek6022 README: https://raw.githubusercontent.com/OpenHantek/OpenHantek6022/main/README.md (read 2026-12-05;
   re-read by the fixer 2026-12-05: offset-calibration step 3, "10..100 ms/div, resulting sample rate is 100..10 kS/s",
   and the OpenGL requirement)
6. Samsung Galaxy A16 5G spec page:
   https://www.samsung.com/hk_en/smartphones/galaxy-a/galaxy-a16-5g-light-gray-128gb-sm-a1660zagtgy (search extract,
   2026-12-05)
7. Raspberry Pi docs, vcgencmd:
   https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/os/graphics-utilities.adoc
   (read 2026-12-05)
8. Raspberry Pi docs, frequency management:
   https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/raspberry-pi/frequency-management.adoc
   (read 2026-12-05)
9. NIOSH HETA 2000-0408-2825: https://www.cdc.gov/niosh/hhe/reports/pdfs/2000-0408-2825.pdf (read 2026-12-05;
   re-read by the fixer 2026-12-05: PDF p. 2 availability statement, p. 3 results, Table 1 p. 7)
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
    - Mitutoyo 500-196-30: https://www.walmart.com/ip/246923693 and https://uk.rs-online.com/web/p/calipers/2455676;
      discontinued: https://mrmmetrology.com/product/500-196-30-mitutoyo-caliper-digimatic/,
      https://rapidonline.com/mitutoyo-500-196-30-absolute-aos-digimatic-caliper-150mm-6in-84-5104 and
      https://selectumllc.com/i/mitutoyo-500-196-30 (fixer extracts)
    - Pesola 41000: https://www.globaltestsupply.com/product/pesola-medio-line-metric-spring-scales
    - Mark-10 Series 2: https://mark-10.com/products/force-gauges/series-2/
    - Stanley 33-425D: https://www.homedepot.com/p/Stanley-25-ft-PowerLock-Tape-Measure-33-425D/100019154
    - Uxcell rods: https://www.walmart.com/ip/Uxcell-304-Stainless-Steel-Round-Rods-1-5mm-x-150mm-for-DIY-Craft-Model-Car-20-pack/568274817
    - Vermont Gage pin: https://www.zoro.com/vermont-gage-pin-gage-plus-class-zz-150mm-112101500/i/G9974645/
    - Hioki FT3424:
      https://www.testequipmentdepot.com/hioki-ft3424-light-meter-with-broad-coverage-from-low-to-high-illuminance.html,
      https://www.hioki.com/in-en/products/field-measuring/light-lux/id_5892 and https://www.hioki.com/download/32871;
      high case https://www.testequity.com/product/10012061-FT3424 (fixer extract)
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
    - Samsung T7: https://www.staples.com/samsung-t7-2tb-usb-3-2-portable-solid-state-drive-gray-mu-pc2t0t-am/product_IM17UM630
      (low, fixer extract), https://www.samsung.com/us/computing/memory-storage/portable-solid-state-drives/portable-ssd-t7-usb-3-2-2tb--gray--mu-pc2t0t-am
      and https://www.walmart.com/ip/448154962 (high)
    - KM003C user manual (red-team extract only; host refused):
      https://manuals.plus/m/1bf47b09e519855ee177f4ed9169fd5ef6ce8c37fd4277e45968e428f176eefe
    - Samsung US A-series camera guide (red-team extract): https://www.samsung.com/us/support/answer/ANS10004543/
    - Avery 22806: https://www.zoro.com/avery-dennison-avery-square-labels-w-sure-feed-trueblock-2-x-2-white-300pk-22806/i/G910793747
