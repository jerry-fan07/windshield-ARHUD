# Eye protection and decontamination: Z87.1 from the standard text, modified-PPE status, fit matrix, BSL-1/2 cleaning of head-worn electronics

- **Topic:** what ANSI/ISEA Z87.1 actually requires (read from the incorporated-by-reference texts), whether the LoFi printed camera clip and the HiFi head unit under a goggle change the protector's status, which display glasses fit under which over-the-glasses (OTG) protectors, and how a G2 that cannot take alcohol can be used at a BSL-1/2 bench. Backlog B-13 and the research half of B-41.
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 2 (item `eye-protection-integration`)
- **Records:** `data/eye-protection-integration.yaml` (20 records, ids `eyepro-*`).
- **Method:** I read both Z87.1 PDFs on law.resource.org in full with `pdftotext -layout`: the 2003 edition (73 pp.) and the 2020 edition (1.79 MB). Earlier records said that host was refused; it is reachable now. I also read the 29 CFR 1910.132, 1910.133, Subpart I Appendix B and 1910.1030 text through the eCFR versioner API (2026-12-01 snapshot), BMBL 6 on www.cdc.gov, ISEA's Z87.1-2025 release post (safetyequipment.org WordPress API), the OSHA 2007-01-29 letter (WebFetch; curl gets a 403), EU 2016/425 on eur-lex (WebFetch), the Rokid and Even product pages, the Brilliant Labs STL models (sectioned here) and Grzelak 2021 (PMC OAI API).
  - Four scouts gathered the rest. Scout values I did not re-open are marked "read by a scout".
  - Retailer and vendor hosts (MCR, 3M, Honeywell/PIP, Zoro, Motion, Fisher, support.evenrealities.com) refuse the proxy, so their values are search extracts and are tagged `UNVERIFIED`.
  - I used 6 web searches.
  - **Fixer pass (cycle 2, 2026-12-04).** Three red-team lenses reviewed the note. I re-read the cited Z87.1-2020 clauses (§5.2-5.6, §7.1, §9.7, §9.10-9.12, Table 3, Annex A, roster), 29 CFR 1910.1030 and 21 CFR 801.410 on eCFR, the Even /smart-glasses spec block, Grzelak 2021, the OSHA 2006-04-17 and 2007-01-29 letters (WebFetch), and re-sectioned both Brilliant STLs. Two web searches (SEI labs, SEI fee table). Values a reviewer saw only in its own search extracts are marked "red-team extract".
  - Page convention for the 2003 PDF: printed page = PDF page − 3. For the 2020 PDF: "Page N" is the printed page and `#page=` is the PDF page.

## Summary

- **Goggle impact speed is 76.2 m/s (250 ft/s)** in Z87.1-2003 and -2020 (spectacles 45.7, faceshields 91.4; 500 g / 127 cm drop). "68.6 m/s (225 ft/s)" was a recalled value (`data/aviation-mx-domain.yaml#ansi-isea-z87-1-2020-impact-tests` notes); the only 68.60 in either text is a CIE Illuminant A table entry (2003 line 3047), a coincidence.
- OSHA incorporates the 2010, 2003 and 1989 editions. The current edition is 2025.
- **Everything attached to the LoFi protector is a §5.6 accessory:** the camera and Tx mount, the cable clips and the two rev 1.1 G2 tether clips. They need an as-worn test to all applicable Sections 5-8 requirements (at least 4 high-mass, 6 high-velocity, 1 lateral and 1 ignition device), maker documentation backed by that test, or removal of every attachment.
- **A HiFi head unit under an unmodified goggle is probably a fit question**, by analogy with prescription glasses under an OTG protector (researcher's reading; no regulator has ruled). The nearest Z87.1 method is the prescription-lens-carrier test (4 high-mass + 12 high-velocity). FM-1 must still show the unit does not defeat the goggle.
- **No protector publishes its inside dimensions:** all 28 fit cells are unknown until M12 / FM-1.
- **BMBL 6 does not ban an undisinfectable G2,** but lab equipment must be decontaminated before leaving the lab. R-SAF-2 fails as written.
- **The standard-text records are test limits, not compliance evidence.** `safety.z87` must keep citing the protector's own marking (0.5) until M26.

## Findings

All rows seen 2026-12-04.

### F1. Z87.1 requirements, read from the text

| Requirement | Z87.1-2003 (OSHA-incorporated) | Z87.1-2020 (revision of 2015) | Record |
|---|---|---|---|
| High-velocity (HV) ball | 6.35 mm, 1.06 g, 45.7-91.4 m/s rig; speed measured ≤ 25 cm from the eye, SD ≤ 2% over 30 shots (§14.2.2, p.43, [1]#page=46) | 6.35 mm 1.04 g, **or** 6.00 mm 0.86 g "designed to provide impacts of comparable kinetic energy" (§9.12.2 and Table 6 note, Page 13/23, [2]#page=20, #page=30) | `eyepro-ansi-z87-1-2003-text.hv_ball_mm`, `eyepro-ansi-isea-z87-1-2020-text.hv_ball_mm` |
| HV speed, spectacles | **45.7 m/s (150 ft/s)**: §7.2.2 frames, p.22, line 1233; §7.4.2.1.2 p.23; §7.5.2.1 p.24 | **45.7 m/s** (6.35 mm) / 50.9 m/s (6.00 mm), Table 6, Page 13 | `.hv_spectacle_mps` |
| HV speed, goggles | **76.2 m/s (250 ft/s)**: §8.2.1.2 frames, p.26, line 1457; §8.3.1.2 high impact, p.27, lines 1545-1546 | **76.2 m/s** / 84.7 m/s, Table 6 (also full-facepiece respirators) | `.hv_goggle_mps` |
| HV speed, faceshields | **91.4 m/s (300 ft/s)**: §9.2.1.2, §9.3.1.2, p.30 | **91.4 m/s** / 101.5 m/s, Table 6 | `.hv_faceshield_mps` |
| HV procedure | Alderson 50th-percentile headform; device "mounted ... in the manner in which the device was designed to be worn"; 20 devices, 15° nasal to 90° temporal (§14.2.3, p.44) | 6 devices at 6 sites (2 frontal, 2 at +30°, ±10 mm at +90°) (§9.12.3, Page 24) | `.hv_devices_tested` |
| HV energy (derived, ½mv²) | 1.11 / 3.08 / 4.43 J | 1.09 / 3.02 / 4.34 J (6.35 mm); 1.11 / 3.09 / 4.43 J (6.00 mm) | notes |
| High mass | Steel missile, 500 g, 25.4 mm diameter, 30° cone, 1 mm tip radius, dropped **127 cm** onto the eye centre of a face-up headform. Base ≥ 30 kg; deflection ≤ 2 mm under 20 kg; 4 devices (§14.1, p.43, [1]#page=46). Applies to all spectacle and goggle frames and to faceshields (§7.2.1, §8.2.1.1, §9.2.1.1) | ≥ 500 g pointed projectile from ≥ 127 cm (§7.1.4.2, Page 12). 25 mm diameter, 3.18 mm tip radius (§9.11.2, Page 22). 4 devices within a 20 mm circle (§9.11.3, Page 23). Energy 6.23 J (derived) | `.high_mass_g`, `.high_mass_drop_cm` |
| Pass criteria | No eye contact (contact paste), no inner-surface spall, lens retained, lens nearest the eye not fractured (§14.2.5, p.44) | Fail if any part detaches from the inner surface, fracture, penetration, lens not retained, or paste contact (§7.1.4.1, Page 12) | — |
| Basic impact | 25.4 mm ball (68 g) dropped 127 cm (§7.3.1, p.22) | Drop ball, 4 samples, required for all protectors (Annex A, Page 32) | `.basic_impact_ball_mm` |
| Lateral coverage | Not a numeric limit | Impact-rated protectors: **no opening > 1.5 mm**, from the lens plane to ≥ 10 mm behind the cornea, ±10 mm vertically. **Headform method:** a 1.5 mm × 125 mm rod is directed horizontally at 6 lateral positions on the device worn by a vertical headform; "the probe shall not contact the headform" (§7.1.3 Page 12, §9.10 Page 22) | `.lateral_opening_max_mm`, `.lateral_test_is_headform_method` |
| Prescription lens carrier | None | "A lens housing for mounting prescription lenses behind a protective lens" (§3, Page 4). High mass: 4 devices with −5.0 D and +5.0 D lenses behind the plano lens (§9.11.3.3, Page 23). High velocity: **12 devices**, two per site (§9.12.3.3, Page 24). Carrier contact with the headform "does not constitute a failure" (§7.1.4.1, Page 12). This is the standard's nearest method for rigid parts inside a protector | `.rx_lens_carrier_hm_devices`, `.rx_lens_carrier_hv_devices`, `.rx_carrier_headform_contact_is_failure` |
| Tests for all protectors | — | Annex A (Page 32): minimum coverage 1, optical tests 1 each, drop ball 4 (exempt once §7.1.4 is met, §5.2.1 Page 7), **ignition 1** (§5.2.2: "each externally exposed material", §9.7: 650 °C rod for 5 s), corrosion 1 (metal parts; "electrical components are excluded", §5.2.3) | `.tests_required_all_protectors`, `.ignition_each_exposed_material` |
| Clear-lens transmittance | ≥ 85% (Table 1, p.40, [1]#page=43) | ≥ 85%; haze ≤ 3% (§5.1.2-5.1.3, Page 6) | `.transmittance_clear_min` |
| Markings | "Z87" = compliant; "+" = high impact on a spectacle lens, "Z87+" on goggle and faceshield lenses; "Z87-2" = Rx frame; shade, S, V. Non-removable-lens products carry one combined mark. Annex G locations: spectacles front + temple + sideshields; goggles frame + lens housing (§7.10, p.25; §8.12, p.29; Annex G, p.63). **No D3/D4/D5** | Table 3 (Page 9): Z87 / Z87-2, H, "+" (spectacle lens), Z87+ (other lenses, plano frames), Z87-2+ (Rx frames), O2, W/U/R/L, V, S, X anti-fog. **D3/D4/D5 appear only in the Frame and Complete-device columns**. A complete device with no replaceable parts needs only one set of marks, "on the lens or the frames or both" (Table 3 note 2). Markings must appear in sequence (§5.3.2, Page 8) | `.marking_rules`, `.marking_complete_device_one_set` |
| Splash | No test. Indirect vents have "no direct, straight line passage" (§8.9.2, p.28); direct vents not recommended for splash (§6.1.2) | D3 droplet test **for goggles only** (§7.3.1 / §9.17.1). Faceshields get a laser-coverage test (§7.3.2). The goggle test "is not intended to evaluate the fit of the protector to the wearer's face" (§9.17.1.1, Page 27). Spectacles are not listed for splash (Annex J, Page 50) | `.d3_test_device_types`, `.d3_test_covers_face_fit` |
| Over prescription eyewear | §6.2.4.2 (p.21, "shall"): incorporate the Rx, or be wearable over it "without disrupting either the prescription eyewear or the protective eye wear". §6.1.2: cover goggles "may be worn over spectacles". §6.2.5: "spectacles with goggles" may not be compatible | Same wording, now informative "should" (K.6, Page 56). K.11 (Page 57): compatibility and tight goggle fit | `.rx_over_eyewear_rule`, `.compatibility_rule` |
| Components and accessories | §2.3.2 all components comply; §2.3.3 compliance "cannot always be assured when replacement components are used"; §2.3.4 Z87 parts not used with non-complying parts (pp.9-10) | §3 defines "accessory"; §2.3.2 manufacturer-installed accessories must not cause failure; §2.3.3 compliance "cannot always be assured when components are replaced or accessories are added"; **§5.6 aftermarket accessories "shall be tested assembled with the original complete device in the as-worn condition"** (Page 11) | `.components_rule`, `.accessory_must_be_tested_as_worn` |
| Care | §14.8 cleanability: maker's instructions, else mild soap at 43-49 °C for 10 min (pp.47-48). No disinfectant is tested. §13.3: discard after any impact | §10.2 pass on the maker's instructions; §10.3 discard after impact; §10.4 maintain per maker; shared protectors cleaned and disinfected per the maker (Page 31) | `.cleanability_test` |
| Scope | Excludes bloodborne pathogens (§2.4.1, p.10) | Same (§2.1, Page 1). Blood and OPIM are covered by ANSI/ISEA Z87.62-2021 (scout, ISEA post) | — |

These values **confirm**, from a read primary text, the values held `UNVERIFIED` in `data/aviation-mx-domain.yaml#ansi-isea-z87-1-2020-impact-tests`, `data/wetlab-domain.yaml#ansi-isea-z87-1-2020-lab-splash` and `data/display-human-factors.yaml#ansi-isea-z87-1-2020-lens-transmittance`. They also confirm that a spectacle cannot carry D3 (`d3_on_spectacles: false`). I did not edit those records. Designers can cite the `eyepro-` standard-text records (grade 1.0) for test limits and protocols in M12, M26 and FM-1. **They are not evidence that any product or assembly complies:** never cite them as the src of `safety.z87` (calc.sources does not value-check a boolean against a number, so such a citation would lift R-SAF-1 evidence without any proof of compliance).

### F2. 76.2 vs 68.6 m/s: settled

- **76.2 m/s (250 ft/s) is the goggle speed in both editions.**
  - 2003: §8.2.1.2 "a velocity of76.2 m/s (250 ft/s)" (pdftotext line 1457, [1]#page=29) and §8.3.1.2 (lines 1545-1546, [1]#page=30).
  - 2020: Table 6, Page 13 ([2]#page=20).
- **"68.6" is not a speed in either text.** It occurs once in each, as "68.60" in the CIE Illuminant A relative spectral emittance table at λ = 2520 nm:
  - 2003: Annex A Table A3, pdftotext line 3047, [1]#page=57, printed p.54;
  - 2020: line 2370, [2]#page=44, Page 37.
- No "225 ft/s" appears in either text.
- **Cause.** The cycle-0/1 record marked 68.6 m/s (225 ft/s) as recalled: `data/aviation-mx-domain.yaml#ansi-isea-z87-1-2020-impact-tests` notes say "hv_goggle_mps was 68.6 (225 ft/s, recalled)". 225 ft/s × 0.3048 = 68.58 m/s, a unit conversion of a remembered figure. No such speed exists in either text. The 68.60 at line 3047 is a coincidence, not the source.

### F3. Editions

| Fact | Value | Source |
|---|---|---|
| Editions OSHA incorporates | ANSI/ISEA Z87.1-2010, ANSI Z87.1-2003, ANSI Z87.1-1989 (R-1998) (1910.133(b)(1)). (b)(2) accepts devices the employer shows are "at least as effective" | eCFR [3] (read) |
| Current edition | **ANSI/ISEA Z87.1-2025**, published 2026-01-08. This is a **CONFLICT** with the plan, which named 2020 | ISEA post [7] (read via the WP API) |
| 2025 changes | Clearer standardized markings; updated performance language for impact testing, lens performance and minimum coverage; alignment with Z87.62-2021 (blood/OPIM) | [7] |
| 2020 changes | Anti-fog (X), relaxed optics (O2), wrap-lens transmittance, more welding shades, minimum coverage vs the headform | ISEA 2020 post (scout); [2] |
| 2020 text against the 2003 text | The 6.00 mm ball option, 6 HV devices, the 1.5 mm lateral rule, Rx-lens-carrier tests, D3/D4/D5 and §5.6. These are differences from 2003, not changes made in 2020: D3 dates from 2010 and the §5.6 language from 2015 (rows below, `UNVERIFIED`) | [1], [2] |
| 2015 changes | Frame-marking language; Rx test lens ≥ 2.0 mm; aftermarket-component language (§5.6) | search extracts (ishn.com, MSA), `UNVERIFIED` |
| 2010 changes | Hazard-based layout; D3/D4/D5 introduced; impact "+" scheme | search extracts (ohsonline.com), `UNVERIFIED` |
| 2025 text | Not on any allowed host. Whether it keeps 45.7 / 76.2 / 91.4 m/s and 500 g / 127 cm is **not read** | — |

In the US, a protector marked to 2020 or 2025 can be accepted under 1910.133(b)(2) only if the employer demonstrates it is at least as effective as a device built to an incorporated edition (for 2025 that needs the unread 2025 text, open question 1), or through its own conformity to an incorporated edition. In March 2026 ISEA petitioned OSHA to add the 2025, 2020 and 2015 editions (petition PDF, read by a scout).

### F4. Modified-PPE finding

**Is the LoFi clamp-on camera clip a modification?** Yes, in the standard's own terms. So is everything else LoFi rev 1.1 attaches to the OG110AF: the two printed G2 tether clips (closed loops captive on the protector temples), the cable clips and the retainer (designs/lofi/design.md §6 step 5; the design itself calls the protector "modified PPE").

- Z87.1-2020 §3 defines an accessory as "an item that is added to a complete device that may or may not affect the performance of that complete device" ([2]#page=9).
- §5.6 (Page 11, [2]#page=18) says aftermarket accessories "shall be tested assembled with the original complete device in the as-worn condition to show compliance with **all applicable requirements in Sections 5, 6, 7 and 8** as claimed for the original device". It also says "the entity claiming compliance of the component or accessory is responsible for testing ... and shall provide evidence of compliance upon request". The scope therefore includes the §5.2.2 ignition test of "each externally exposed material" (§9.7: a 650 °C rod pressed 5 s on "each additional externally exposed part of the protector as worn"), which the PETG clips and lid, the camera and Tx boards and the cable jacket are.
- The 2003 edition, which OSHA incorporates, says the same less directly:
  - "All components ... shall comply" (§2.3.2);
  - Z87 parts "shall not be used with non-complying components" (§2.3.4).
- OSHA's letter of 2007-01-29 says "any modification made to the glasses would need to meet the specifications in the aforementioned ANSI standard to be in compliance with the OSHA standard" [6].
  - It was read via WebFetch.
  - The only add-on the rule text names as acceptable is detachable side shields "meeting the pertinent requirements" (1910.133(a)(2)).
- OSHA has issued no letter on cameras, electronics or head-mounted displays on PPE (scout read the 27-letter index).
- In the EU, whoever "modifies PPE already placed on the market in such a way that compliance ... may be affected" becomes the manufacturer (Reg. 2016/425 Art. 12 [9], read via WebFetch).

**Is the HiFi head unit under an unmodified goggle a modification?** No.

- It is not added to the goggle. It is worn inside it, like prescription spectacles under an OTG protector.
- The rules that apply:
  - 1910.133(a)(3): worn over Rx lenses "without disturbing the proper position of the prescription lenses or the protective lenses";
  - Z87.1-2020 K.6 and K.11 (compatibility; tight goggle fit);
  - Subpart I Appendix B item 6: splash protection "sealed to the face" [3].
- The goggle's marking stays valid. But its tests never had glass or rigid parts between lens and headform, so the mark says nothing about them.
- OSHA's 2006-04-17 hard-hat letter is the closest analogy (scout, WebFetch): an item worn inside PPE that detracts from its protection makes that use a violation.
- **The fallback brow plate clamped to the goggle frame would be a §5.6 accessory.**

**What the site safety officer needs.** In every case: a written hazard-assessment certification (1910.132(d)(2), read). Then one of these routes:

- (A) the protector maker's written approval listing the accessory (the §5.6 list of approved devices);
- (B) a lab report on the as-worn assembly. This needs ≥ 4 high-mass + 6 high-velocity new assemblies (destroyed) and 1 lateral sample (Annex A, Page 32);
- (C) keep the item off the protector, so the protector stays unmodified.

**Acceptance checklist, LoFi (M12, M26).**

1. **M26.** Read on the delivered OG110AF the maker's mark (1910.133(a)(4)) and "Z87+" on frame and temple. Z87.1-2020 Table 3 puts the "+" on the spectacle lens and Z87+ on the frame.
2. **Hazard assessment.** Name the tasks. Splash steps (D3) need a goggle, not the OG110AF (a spectacle cannot be D3 tested, §7.3).
3. **Clip route.** Choose (A), (B) or (C).
   - (B) means the OG110AF + PETG clip + Camera Module 3 + Tx board as worn, at the spectacle speed of 45.7 m/s.
   - (C) means moving the camera to a non-PPE carrier such as a headband, at the cost of aim stability. That is a designer decision.
4. **M12 fit, revised.** Calipers: OG110AF inside width at the hinge line and inner lens height, against G2 A hinge-to-hinge (132 mm, extract) and lens height (41.3 mm, extract). Then 5 users:
   - no contact between the OG110AF and the G2 lenses;
   - the G2 is not pushed out of position;
   - **no lateral opening over 1.5 mm, probed with a 1.5 mm rod** at the six §9.10 positions. The design's 3 mm feeler is twice the standard's limit.
5. **M10 breakaway.** The RJ45 or collar clip releases before the protector moves.
6. **Training and inspection.** Train on the limitations (1910.132(f)), inspect before each use, and discard the protector after any impact (Z87.1-2020 §10.3).

**Acceptance checklist, HiFi (FM-1).**

1. Read Z87+ and D3 on the delivered S3970HS (or S3970HSF). Both marks are unconfirmed for the SKU (F6).
2. Fit: head unit installed with no contact with the goggle lens; caliper clearance ≥ the measured lens deflection.
3. Seal: a light-leak check and a §9.17.1-style droplet screen at the cable exits, as an in-house screen only. The D3 test does not cover face fit (§9.17.1.1).
4. Lab impact on the goggle with the head unit installed:
   - 4 high-mass at 127 cm and 6 high-velocity at 76.2 m/s, on new assemblies;
   - pass per §7.1.4.1, plus no contact between the goggle lens and the waveguide, engines or OAK-D SR.
   - The real head unit costs about $9.9k, so 10 destroyed units is not affordable. Use mass- and geometry-matched dummies. That makes it an engineering screen, not a §5.6 claim (ASSUMED: lab to confirm). It is acceptable because the goggle is unmodified.
5. If the brow-plate fallback is used, run (4) as a §5.6 accessory test, then the written hazard assessment and training.

### F5. Fit matrix: 7 display glasses × 4 OTG protectors

**Display glasses, outer dimensions** (records `eyepro-dims-*`):

| Glasses | Front width | Lens / front height | Temple thickness | Mass | Source, status |
|---|---|---|---|---|---|
| Even G2 A | ≥ 118.0 mm (derived 2 × 47.7 + 22.6); hinge-to-hinge 132 mm | 41.3 mm | unpublished: measure (M12) | 36 g | lens 47.7 and bridge 22.6 read on the vendor page [10]; 132 / 41.3 from the support-page search extract, `UNVERIFIED` |
| Rokid Glasses | hinge-to-hinge 146.3 mm | 44 mm (lens width 49) | unpublished: measure (M12) | 49 g | vendor spec table, read [11] |
| Brilliant Labs Frame | 135.2 mm (frontmost 10 mm; 136.6 at the hinges) | 49.6 mm | 3.1-3.2 mm | 39 g (`UNVERIFIED`) | derived by sectioning the vendor STL [12] (unitless, read as mm) |
| Brilliant Labs Halo | 134.0 mm (frontmost 15 mm) | 44.8 mm | 4.8-5.7 mm, 9.1 mm locally 95-100 mm back | 40 g (`UNVERIFIED`) | derived from the vendor STL [13] |
| XREAL One Pro | unpublished: measure (M12) | unpublished | unpublished (front 11 mm thick, extract) | 87 g | xreal.com gives no frame size (scout) |
| Meta Ray-Ban Display | 150 mm | 48 mm | unpublished | 69 g (`CONFLICT`) | vrarwiki search extract, `UNVERIFIED` |
| Vuzix Z100 | unpublished | unpublished | unpublished | 35 g (`CONFLICT`) | vendor page gone (scout) |

**Protectors** (one record each; every inside dimension is **unpublished: measure (M12 / FM-1)**):

| Protector | Type | Z87 marking | D3 | VLT | Mass | Price, availability |
|---|---|---|---|---|---|---|
| MCR OG110AF (`eyepro-mcr-og110af`) | OTG spectacle | Z87+ (extract) | no (spectacle) | 0.90 (extract) | ≤ 57.3 g with packaging (case of 144 = 18.198 lb, extract) | $7.00, shipping (extract) |
| Uvex Stealth OTG S3970HS (`eyepro-uvex-stealth-otg-s3970hs`) | indirect-vent OTG goggle | Z87+ / Z87.1-2015 (extracts) | line claims D3 (extract) | 0.92 (brochure extract) | 96 g vs 68 g (`CONFLICT`) | $30.38 Motion factory order; Zoro "discontinued" (`CONFLICT`) |
| 3M SecureFit 3700 OTG, SF3701 (`eyepro-3m-securefit-3700-otg`) | OTG spectacle | Z87+ (one variant "Z87+ U6") (extract) | no (spectacle) | unpublished (≥ 0.85 by the standard) | 43 g family figure (extract) | $14.23 Motion; Fisher $42.65-56.30 each by the case (`CONFLICT`) |
| 3M 334 anti-fog 40661 (`eyepro-3m-334-splash-goggle-40661`) | indirect-vent splash goggle, fits over eyewear | impact-rated to Z87.1-2020 (extract) | **not confirmed** | unpublished (≥ 0.85) | ≤ 86.6 g shipped (extract, 40660) | $5.84, 34 in stock at Stauffer (extract) |

**Verdict per cell.** No protector publishes an inside width, lens height or temple clearance, so no cell can be decided by dimension. All 28 cells are unknown.

| Glasses \ protector | OG110AF | Uvex Stealth OTG | SecureFit 3700 OTG | 3M 334 goggle |
|---|---|---|---|---|
| Even G2 A | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| Rokid Glasses | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| Brilliant Frame | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| Brilliant Halo | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| XREAL One Pro | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| Meta Ray-Ban Display | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |
| Vuzix Z100 | unknown: M12 | unknown: M12 | unknown: M12 | unknown: M12 |

**Try-on order, narrowest first.**

- By front width: G2 A (132 extract; ≥ 118 derived) ≈ Halo 134.0 < Frame 135.2 < Rokid 146.3 < Meta 150 (extract).
- By height: G2 41.3 < Rokid 44 ≈ Halo 44.8 < Meta 48 < Frame 49.6.
- The Halo's 9 mm temple section sits where an OTG temple passes, so measure its temple gap first.

**Pass criteria for a cell:**

- no contact between the protector and the display lenses or waveguide;
- the display is not displaced (1910.133(a)(3) by analogy);
- no lateral opening over 1.5 mm with the 1.5 mm rod (§7.1.3);
- for goggles, a continuous face seal.

### F6. Goggle picks for LoFi splash steps, and the S3970HS successor

- **Cheapest in-stock Z87+ D3 OTG goggle: no product has all four properties confirmed.**
  - **Cheapest candidate: 3M 334 anti-fog 40661 at $5.84.** The extracts say it is in stock (Stauffer, 34 units), fits over eyewear and is impact-rated to Z87.1-2020. **Its D3 mark is not confirmed** for this SKU: one retailer listed D3 for the uncoated 40660, and a search on 2026-12-04 found no D3 statement for the 40661. Read "D3" on the frame on delivery (M26-style) before using it at a splash step.
  - **Cheapest with D3 stated in a listing: Uvex Stealth OTG S3970HSF at $27.59** (Zoro extract; stock not shown; Cobalt CA out of stock). It is already named in LoFi design.md §7.
  - Other D3 goggles seen in extracts:
    - Fisher p-3203194 PVC goggle (Z87+ D3 D4, fits over Rx, no price);
    - VWR indirect-vent goggle at $6.25 (Z87+ D3, OTG not stated).
- **S3970HS successor: none is named in any source.**
  - Zoro and dkhardware mark the S3970HS discontinued; Motion sells it as a factory-order item.
  - Honeywell's US page still lists the Stealth OTG line: S3970HS, S3970HSF, S3971HS, S3972HS, S740HS.
  - The practical substitute is the **S3970HSF**. Its listing title gives the same clear HydroShield lens with a fabric band; that the body is identical is `UNVERIFIED`.
  - The S3970D, S3970DF and S3971D are discontinued (extracts).

### F7. Decontamination at BSL-1/2 for a G2 that cannot take alcohol

| Source | What it says | Read |
|---|---|---|
| BMBL 6 BSL-1 C.3 (p.36) and BSL-2 C.2 (p.41) | Eye and face protection for splash or spray work is "disposed of with other contaminated laboratory waste or decontaminated after use" | [5]#page=64, #page=69, read |
| BMBL 6 BSL-2 B.5 (p.41) | "Laboratory equipment is decontaminated routinely; after spills, splashes, or other potential contamination; and before repair, maintenance, or removal from the laboratory" | [5]#page=69, read |
| BMBL 6, whole text | No BSL-1/2 clause on personal electronics or on items that cannot be disinfected. Personal eyeglasses are addressed only at BSL-4 | full-text search of [5] |
| BMBL 6 App. A (p.380) | BSC surfaces wiped with "70% ethanol (EtOH), a 1:100 dilution of household bleach ... or other disinfectant as determined by the investigator" | [5]#page=408, read |
| BMBL 6 App. B Table 1 (pp.407-408) | 70% alcohols: intermediate level. H2O2 3-6%: intermediate to high. Quaternary ammonium: low level | [5]#page=435-436, read |
| 29 CFR 1910.1030 (human material) | (d)(2)(xiv): decontaminate equipment before servicing or shipping, unless the employer shows it is not feasible; then label which parts stay contaminated. (d)(4)(ii): all equipment cleaned and decontaminated after contact with blood or OPIM. (d)(3)(x): goggles, or glasses with solid side shields, where splashes are anticipated | eCFR [4], read |
| Even G2 FAQ | No alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners or rinsing; prohibited cleaning voids the warranty; **no disinfectant named as permitted** | `data/cots-display-glasses.yaml#even-realities-g2.alcohol_wipe_permitted` (read in cycle 2) |
| Institutional practice | PHAC: local risk assessment. Windsor: lab-only device, or a sealed bag decontaminated on exit. Edinburgh: sealable pouch. UVM: no use while working | search extracts, `UNVERIFIED` |
| Disposable covers | Only VR face-cushion covers exist. None found for see-through smart glasses | search extract, `UNVERIFIED` |
| Materials | Pigmented PETG lost < 5% tensile strength, unpigmented ~20%, after 48 h immersion in a high-level disinfectant (Grzelak 2021). Quats and 70% IPA did no harm to keyboards over 300 applications (CDC guideline, scout). 3M allows 60-70% IPA on its PC eyewear but warns of faster anti-fog wear (extract; a distributor guide disagrees, `CONFLICT`) | `eyepro-disinfectant-material-compat` |

**Is the G2 usable at a BSL-2 bench?** Yes, under the institution's risk assessment, but only in one of these ways:

| Option | What it does | Residual risk |
|---|---|---|
| (a) Protector-only wipe protocol | 70% ethanol on the OG110AF, clip, camera and cable. The G2 is personal eyewear, never touched with gloves, and cleaned per Even | A splash that reaches the G2 has no permitted agent. Label it as contaminated (1910.1030) or discard it ($599) |
| (b) D3 goggle or faceshield over goggles at splash steps | Keeps droplets off the G2 | Aerosol settling; gloved-hand contact when donning and doffing; fit unmeasured (M12) |
| (c) Dedicated lab-only G2 | Meets B.5 without disinfecting the G2, because it never leaves | The paired phone also needs a sealed pouch; the device costs more |
| (d) Alcohol-free quaternary-ammonium wipe on a cloth | Low-level disinfection; not forbidden by name | The FAQ forbids "corrosive solvents"; warranty risk; Even has not approved it. Measure 300 wipe cycles on a spare unit and on the strained PETG clip first |

R-SAF-2 ("Wipe-down with 70% ethanol does not damage the head-worn parts") **fails for the G2 under every option**. Whether a G2 kept fully under a goggle that can be decontaminated counts as a "head-worn part" is a requirements question; I make no rule change here.

### F8. Kill-fact verdicts and HiFi open question 10

| Kill fact | Verdict | What this item settled | What closes it |
|---|---|---|---|
| **LoFi (e)**: Z87.1+ OTG protector fit over the G2; its mass and T | **Narrowed** | Requirement values read (45.7 m/s spectacle, 1.5 mm lateral limit, marking rules). The G2 under the OG110AF is the Rx-under-OTG configuration that regulators accept; the printed clip is a §5.6 accessory (routes A/B/C). OG110AF mass ≤ 57.3 g with packaging (extract). Inside dimensions confirmed unpublished | **M12** (calipers, plus 5-user try-on with a 1.5 mm rod at the six §9.10 positions); M7 (mass); M13 (T); **M26** (read Z87+ on the part); the safety officer's acceptance of route A, B or C |
| **HiFi f1**: Z87.1 protector | **Narrowed** | Goggle HV speed 76.2 m/s and high mass 500 g / 127 cm read; sample counts 4 + 6 (+1 lateral); the D3 test does not cover face fit; the head unit inside is a compatibility question, the brow plate an accessory. S3970HS availability CONFLICT; no named successor, S3970HSF substitute | **FM-1**: fit, seal, and a lab high-mass (4) and high-velocity (6, at 76.2 m/s) series on the goggle with the head unit or matched dummies installed; read Z87+ and D3 on the delivered goggle |

**HiFi open question 10.** Who runs a Z87.1 impact test on a modified assembly, and at what cost?

- **Candidates:**
  - ICS Laboratories, Inc. It sits on the Z87 committee and is the 2003 Annex E source for all test apparatus ([2]#page=4, [1]#page=64).
  - The Safety Equipment Institute and UL LLC, both committee members.
  - QIMA, which lists Z87.1 high-velocity testing (extract).
- **Cost:** not published by any lab found. The SEI programme manual extract gives annual certification fees of $618 per base model and $257 per variant (`UNVERIFIED`). Those are certification fees, not the test price.
- **Next step:** ask ICS and SEI for a quote covering 4 high-mass + 6 high-velocity + 1 lateral tests on a customer-supplied goggle-plus-insert assembly.

## Implications

**LoFi (≤ $1k)**

- `safety.z87` can now cite a read primary source for the requirement values (`data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.hv_spectacle_mps`, `.lateral_opening_max_mm`). The protector's own Z87+ mark is still a search extract (0.5) until **M26**. The modified-PPE acceptance (F4 checklist) remains a precondition of bench use.
- **M12 should use a 1.5 mm rod, not a 3 mm feeler** (Z87.1-2020 §7.1.3, §9.10).
- If no clip route (A or B) is affordable, route (C) removes the modification: move the camera to a non-PPE carrier. That costs aim stability (M20).
- `mass.head.protector` (43 g ASSUMED, the SecureFit figure) can be bracketed by the OG110AF's packaged ≤ 57.3 g (`eyepro-mcr-og110af.mass_g`, UNVERIFIED) until M7.
- For D3 splash steps, buy a goggle. The 3M 334 40661 ($5.84) is the cheapest candidate if its frame reads D3; otherwise the S3970HSF ($27.59). Both fits are unknown (M12).
- **R-SAF-2 stays failed.** The design can state protocol (a) or (c) from F7 with BMBL and 1910.1030 sources (B-41).

**HiFi (≤ $10k)**

- The goggle speed in FM-1 is 76.2 m/s from the read text (`eyepro-ansi-isea-z87-1-2020-text.hv_goggle_mps`). The test needs 4 + 6 new assemblies. Budget dummies, not 10 head units.
- The S3970HS may be discontinued; S3970HSF is the same-name substitute. The gray S3971HS for the ramp has the same availability question.
- The brow-plate tracker fallback would turn an unmodified goggle into an accessory case (§5.6). Prefer keeping everything inside.
- The 2025 edition exists. A product marked to 2025 is fine in the US through 1910.133(b)(2), but the 2025 impact text is unread.

## Open questions

1. **Z87.1-2025 and Z87.1-2010 texts.** Do they keep 45.7 / 76.2 / 91.4 m/s and 500 g / 127 cm? Did 2010 already contain a §5.6-style accessory rule? Neither text is on law.resource.org. ISEA sells 2025 at $65.
2. **Protector marks and inside dimensions.** Read them on delivered parts (M26, M12, FM-1) or from spec sheets. Hosts refused: mcrsafety.com, shop.mcrsafety.com, www.3m.com, multimedia.3m.com, sps.honeywell.com, automation.honeywell.com, ca.pipglobal.com, www.zoro.com, www.motion.com, www.fishersci.com, www.stauffersafety.com.
3. **3M 334 40661 D3.** Does the frame carry D3? Read the part, or allow www.3m.com.
4. **S3970HS status.** Is it discontinued, and is the S3970HSF the same body? Allow ca.pipglobal.com or sps.honeywell.com.
5. **Even.** Is any disinfectant permitted on the G2 (an alcohol-free quat on a cloth, or 0.5% accelerated H2O2), and does it void the warranty? Ask Even directly. support.evenrealities.com is refused, and allowing it would also verify the G2 hinge-to-hinge 132 mm and lens height 41.3 mm.
6. **MCR approval.** Will MCR state in writing whether a temple clip is an approved OG110AF accessory (route A)? Read the leaflet shipped with the part (Z87.1-2020 §10.2).
7. **ISEA interpretation.** Ask the ISEA secretariat in writing (Z87.1-2020 §2.4) whether a display worn inside an unmodified goggle affects its compliance claim.
8. **Lab quote.** What do ICS Laboratories, SEI or UL charge for 4 high-mass + 6 high-velocity + 1 lateral tests on a customer assembly? Do they accept mass- and geometry-matched dummies? assets.contentstack.io, which hosts the SEI manual, was refused.
9. **Wipe-cycle measurement.** Run 300 cycles of 70% ethanol (and quat) on the grey PETG clip clamped on an OG110AF temple. Check for crazing at the clamp and for anti-fog haze. Primary chemical-resistance tables were refused: www.eastman.com, solutions.covestro.com.
10. **R-SAF-2 definition.** Does "head-worn parts" include a display fully under a goggle that can be decontaminated? This is for the requirements owner. No rule change is made here.
11. **Missing dimensions.** XREAL One Pro, Meta Ray-Ban Display and Vuzix Z100 outer dimensions are unpublished or extract-only. Measure them, or allow tutorials.xreal.com. www.meta.com does not resolve.
12. **WHO Laboratory Biosafety Manual, 4th ed.** What does it say on personal electronic devices? iris.who.int was refused.
13. **Index.** `research/INDEX.md` needs a rebuild (`python3 research/make_index.py`) to include this note. This item does not own that file.

## Sources

1. ANSI Z87.1-2003, Occupational and Educational Personal Eye and Face Protection Devices (IBR copy): https://law.resource.org/pub/us/cfr/ibr/002/ansi.z87.1.2003.pdf (read in full 2026-12-04)
2. ANSI/ISEA Z87.1-2020 (IBR copy): https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf (read in full 2026-12-04)
3. 29 CFR 1910.133 and Subpart I with Appendix B (1910.132): https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-29.xml?part=1910&section=1910.133 and https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-29.xml?part=1910&subpart=I (read)
4. 29 CFR 1910.1030: https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-29.xml?part=1910&section=1910.1030 (read)
5. CDC/NIH BMBL 6th ed.: https://www.cdc.gov/labs/pdf/SF__19_308133-A_BMBL6_00-BOOK-WEB-final-3.pdf (read)
6. OSHA letter of interpretation 2007-01-29: https://www.osha.gov/laws-regs/standardinterpretations/2007-01-29 (read via WebFetch). Also 1976-12-09, 2006-04-17-0 and the 1910.133 interpretation index, read by a scout.
7. ISEA, "ISEA Releases Updated ANSI/ISEA Z87.1 Standard", 2026-01-08: https://safetyequipment.org/isea-releases-updated-ansi-isea-z87-1-standard-for-eye-and-face-protection/ (read via https://safetyequipment.org/wp-json/wp/v2/posts)
8. ISEA standards page and 2020 release (scout): https://safetyequipment.org/eye-face-protection-standard/ ; https://safetyequipment.org/isea-publishes-ansi-isea-z87-1-eye-and-face-protection-standard-update/
9. Regulation (EU) 2016/425: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0425 (Art. 12, Annex II 1.4(c), read via WebFetch); Directive 89/656/EEC and Blue Guide 2022 (scout)
10. Even G2 A / G2 B product pages: https://www.evenrealities.com/products/g2-a ; https://www.evenrealities.com/products/g2-b (read); Even support specs (extract): https://support.evenrealities.com/hc/en-us/articles/13499229138959-Specs
11. Rokid Glasses: https://global.rokid.com/products/rokid-glasses (read)
12. Brilliant Labs Frame STL: https://docs.brilliant.xyz/frame/frame.stl (downloaded and sectioned)
13. Brilliant Labs Halo STL: https://docs.brilliant.xyz/halo/halo.stl (downloaded and sectioned)
14. Grzelak et al. 2021, Materials 14:4823, PMC8432493: https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:8432493&metadataPrefix=pmc (read)
15. CDC Guideline for Disinfection and Sterilization: https://www.cdc.gov/infection-control/media/pdfs/Guideline-Disinfection-H.pdf (scout)
16. MCR OG110AF (extracts): https://mcrsafety.com/safety-equipment/glasses/og110af/specsheet ; https://www.globalindustrial.com/p/crews-og110af-law-over-the-glasses-safety-glasses-clear-anti-fog-lens ; https://my.arbill.com/product/mcr-safety-og110af
17. Uvex Stealth OTG (extracts): https://www.zoro.com/uvex-stealth-series-indirect-safety-goggles-goggles-elastomer-frame-clear-lens-s3970hs/i/G8096545/ ; https://www.dkhardware.com/honeywell-safety-s3970hs-uvex-stealth-otg-product-discontinued-3634113.html ; https://www.motion.com/products/sku/07476735 ; https://www.zoro.com/uvex-safety-goggles-otg-clear-lens-hydroshield-anti-fog-indirect-vent-elastomer-frame-uvex-stealth-s3970hsf/i/G8096606/ ; https://automation.honeywell.com/us/en/products/safety/head-eye-and-face-protection/safety-goggles/uvex-stealth-otg
18. 3M SecureFit 3700 (extracts): https://www.motion.com/products/sku/09507328 ; https://www.fishersci.com/shop/products/securefit-3700-series-protective-eyewear-18/p-7163270 ; https://multimedia.3m.com/mws/media/1710352O/3m-securefit-3700otg-tds-eu-en-lr-pdf.pdf
19. 3M 334 goggle (extracts): https://www.stauffersafety.com/Brands/3m/Catalog/All/3m-40661-00000-10-332-and-334-series-goggles-574461 ; https://rspsupply.com/p-469587-3m-7000002378-3m-334-splash-safety-goggles-anti-fog-40661-00000-10-clear-anti-fog-lens.aspx ; https://zoro.com/3m-safety-splash-goggle-334-clear-lens-40660-00000-10/i/G103522734
20. Test labs (extracts): https://qima.com/testing/eye-protectors ; SEI programme manual Section 21: https://assets.contentstack.io/v3/assets/bltd03f75990e2d722f/blt4b6ccd44ab32841d/698d7a94e5bb21c9dd3cb0d5/Section_21_Eye_and_Face_Protection_Program.pdf
21. Meta Ray-Ban Display and XREAL dimensions (extracts): https://vrarwiki.com/wiki/Ray-Ban_Display ; https://vrarwiki.com/wiki/XREAL_One_Pro ; https://newtech.att.com/xreal-one-ar-glasses.html
