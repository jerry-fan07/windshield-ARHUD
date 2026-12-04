# Cycle 2 item eye-protection-integration: Eye protection and decontamination from the standard text: Z87.1 requirements, modified-PPE status, fit matrix, BSL-1/2 cleaning of head-worn electronics (B-13, research half of B-41)

Fixer report, 2026-12-04. Role of the item: researcher. Backlog: B-13, B-41 (research half).

## Summary

The worker read both Z87.1 texts on law.resource.org (2003 and 2020) in full. It settled the goggle high-velocity speed at **76.2 m/s (250 ft/s)** in both editions. It wrote 20 `eyepro-` records and a research note covering:

- the Z87.1 requirements;
- the 2025 edition as current, a CONFLICT with the plan;
- the modified-PPE finding;
- a 7 × 4 fit matrix, with all 28 cells unknown because no protector publishes inside dimensions;
- BSL-1/2 decontamination options for a G2 that cannot take alcohol;
- the kill-fact verdicts (LoFi e narrowed, HiFi f1 narrowed).

Three red-team lenses (sources, engineering, integrity) confirmed every standard-text value, refuted 3 claims, and raised 33 problems, 10 of them major.

I checked each point against the primary texts. I re-read:
- Z87.1-2020 §5.2-5.6, §7.1, §9.7, §9.10-9.12, Table 3, Annex A and the roster;
- 29 CFR 1910.1030 and 21 CFR 801.410 on eCFR;
- the Even /smart-glasses spec block;
- Grzelak 2021;
- the OSHA 2006-04-17 and 2007-01-29 letters (WebFetch).

I also re-sectioned both Brilliant STLs. Almost every point held, and I applied the fixes inside the two owned files.

The two score-gaming vectors are closed:
- **Standard-text records as the src of the boolean `safety.z87`.** The note now forbids this, and each protector now has an honest `z87` bool spec graded 0.5.
- **Protector `transmittance_min` graded 1.0.** These are now tagged UNVERIFIED and conditional, graded 0.5.

Content changes:
- The modified-PPE scope now covers every attachment on the LoFi protector, including the rev 1.1 G2 tether clips, and the full §5.6 test scope (Sections 5-8, including ignition).
- M12's 1.5 mm rod check moved to a headform, because the standard's method directs a probe at the eye.
- FM-1 now follows the standard's own prescription-lens-carrier method (4 high-mass + 12 high-velocity).

calc.sources reports 0 errors and pytest passes (314).

## Files

- `/home/user/windshield-ARHUD/arglasses/research/eye-protection-integration.md` (owned; edited)
- `/home/user/windshield-ARHUD/arglasses/data/eye-protection-integration.yaml` (owned; edited; still 20 records, all `eyepro-`)
- `/home/user/windshield-ARHUD/arglasses/cycles/c002/eye-protection-integration.md` (this report)

No other file was touched. An integrator WIP snapshot (commits 6586481, 8126854) has already captured part of these edits.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity. conf = confirmed, ref = refuted, unv = unverifiable, — = not reviewed by that lens.

| Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|
| Z87.1-2003 goggle HV speed 76.2 m/s (250 ft/s), §8.2.1.2 line 1457, §8.3.1.2 lines 1545-1546 | law.resource.org 2003 PDF #page=29-30 | conf | conf | conf | none |
| 68.6 is not a speed; the only 68.60 is CIE Illuminant A at 2520 nm; no 225 ft/s | 2003 line 3047 #page=57; 2020 line 2370 #page=44 | conf | conf / **ref** on the cause ("table misread") | conf, cause misattributed | **Fixed.** The cause is now "recalled". `data/aviation-mx-domain.yaml#ansi-isea-z87-1-2020-impact-tests` notes say "68.6 (225 ft/s, recalled)", and 225 ft/s × 0.3048 = 68.58 m/s; the 68.60 is a coincidence. Changed in the Summary, F2 and the 2003 record notes. |
| 2020 Table 6: 45.7 / 76.2 / 91.4 m/s (6.35 mm); 50.9 / 84.7 / 101.5 m/s (6.00 mm) | 2020 #page=20 | conf | conf | conf | none |
| High mass 500 g / 127 cm, 4 devices; tip radius 1 mm (2003), 3.18 mm (2020) | 2003 #page=46; 2020 #page=19, 29-30 | conf | conf | conf | none |
| Spectacle 45.7 and faceshield 91.4 m/s in both editions | 2003 #page=25, 33; 2020 #page=20 | conf | conf (with derived energies) | conf | none |
| No lateral opening > 1.5 mm, 1.5 mm rod at 6 positions; M12 uses a 3 mm feeler | 2020 #page=19 §7.1.3, #page=29 §9.10; designs/lofi/design.md M12 | conf | conf, but it is a headform method | conf | **Fixed.** Added `lateral_test_is_headform_method`. M12 now runs the rod on a headform only; on users it checks contact, displacement and visible gaps and never probes toward an eye. ASSUMED headform. |
| §5.6: accessories tested as worn; claimant responsible | 2020 #page=18 | conf, scope wider | conf, scope wider | conf, scope wider | **Fixed.** Added `as_worn_test_scope` (Sections 5-8), `ignition_each_exposed_material`, `corrosion_metal_components_excl_electrical`, `tests_required_all_protectors` and `drop_ball_exempt_after_impact_series`. Route B, the lab-quote scope, F8 and OQ8 now include 1 ignition device and corrosion. |
| Annex A impact claim: lateral 1, high mass 4, high velocity 6 | 2020 #page=39 | conf | conf; also Rx carrier 12, ignition 1, corrosion 1 | conf | **Fixed.** Rx-carrier and all-protector tests added. `impact_claim_samples_min` = 11 kept, as its label is correct. |
| 2020 tests never had rigid parts between lens and headform (F4) | note F4 (no source) | — | **ref** | — | **Fixed.** Added `rx_lens_carrier_hm_devices` 4, `rx_lens_carrier_hv_devices` 12 and `rx_carrier_headform_contact_is_failure` false. F4, FM-1 and F8 now use 4 + 12. The 2003 notes now say "in the 2003 edition". |
| OSHA 2007-01-29: "any modification ... would need to meet ... ANSI" | osha.gov letter (WebFetch) | conf, context: painting side shields | conf | conf | **Fixed.** The src and F4 now state the context and that the use is an analogy. |
| 1910.133(b)(1) editions 2010/2003/1989; (b)(2); (a)(3) | eCFR 2026-12-01 | conf | conf | conf | (b)(2) wording fixed (integrity problem; see below) |
| Current edition is Z87.1-2025, published 2026-01-08 | ISEA post via WP API | conf | conf | conf | none |
| D3 test for goggles only; does not evaluate face fit | 2020 #page=25, #page=34 | conf | conf | conf | none |
| Table 3 marking rules | 2020 #page=16 | conf | conf; note 2 matters for M26 | conf | **Fixed.** Added `marking_complete_device_one_set`. The M26 pass criterion now accepts one set of marks on a complete device (2020 note 2; 2003 §7.10.3). |
| Over-Rx rule (2003 "shall", 2020 K.6 "should") | 2003 #page=24; 2020 #page=63 | conf | conf | conf | none |
| BMBL 6 BSL-2 C.2 and B.5 | cdc.gov BMBL #page=69 | conf | conf | conf | none |
| BMBL has no BSL-1/2 rule on electronics; alcohol intermediate, quats low | BMBL full text; #page=435-436 | conf | conf | conf | none |
| 1910.1030(d)(2)(xiv) label for non-feasible decon | eCFR 1910.1030 | conf, scope is servicing/shipping | conf; (d)(4)(ii)(B) unused | conf, see problem | **Fixed.** Option (a) now says discard or keep in the lab, and the label covers only servicing or shipping. Added `osha_bbp_protective_covering_allowed` and option (e), a disposable wrap. |
| Rokid 146.3 / 49 × 44 / 155 mm | global.rokid.com (read) | conf | conf | conf | none |
| G2 A lens 47.7, bridge 22.6 | evenrealities.com/products/g2-a | conf | conf | — | none |
| Brilliant Frame/Halo dimensions from STL | docs.brilliant.xyz STLs (sectioned) | conf, windows differ | conf; Halo thick section is 85-105 mm | conf, windows differ | **Fixed** after my own re-sectioning: Frame `front_width_mm` 135.2 → 136.6 (frontmost 15 mm, the same window as Halo 134.0). Halo thick section is now 8.6-9.1 mm at 85-105 mm. The try-on order is relabelled as mixed measures, and overall width across the temples is added. |
| XREAL One Pro frame size unpublished; Vuzix Z100 page gone | xreal.com, vuzix.com | conf | — | — | none |
| No inside dimensions published for the 4 protectors; 28 cells unknown | search extracts; hosts refused | unv | — | unv | none (conservative) |
| OG110AF ≤ 57.3 g with packaging | globalindustrial extract | unv | conf (arithmetic) | unv | none; tagged UNVERIFIED |
| 3M 334 40661 $5.84, 34 in stock, D3 unconfirmed | Stauffer extract | unv; $6.36 and edition conflicts | unv | unv | **Fixed.** price_src records the $6.36 and 10 EA/case CONFLICT. `z87_marking` is tagged CONFLICT (listings cite 2020, 2015 or 2003). |
| Uvex S3970HS availability CONFLICT; S3970HSF substitute $27.59 | Zoro / dkhardware / Motion extracts | unv; dkhardware page shows in stock $47.14 | unv; same body per Honeywell extract | unv | **Fixed.** dkhardware wording corrected, the HSF price CONFLICT is recorded, the same-body extract is noted, and HSF T 0.92 (UNVERIFIED) and mass 96 g (CONFLICT) are carried from S3970HS. |
| PETG pigmented < 5%, unpigmented ~20% (53.98 → 45.11 MPa) | PMC OAI 8432493 | conf | — | conf; numbers give 0.164 | **Fixed.** v 0.20 → 0.164, with the URL first and the arithmetic in the src. Notes now give the paper title ("Chemical Disinfection by Alcohol") and Gigasept Instru AF. Re-read. |
| ICS, SEI and UL on the Z87 committee; ICS is the 2003 apparatus source | 2020 #page=4-5; 2003 #page=64 | conf; SEI is a certifier | conf; page 4-5 | conf; page 4-5 | **Fixed.** src is now #page=4 and #page=5. Added `sei_approved_z87_2020_test_labs` (ICS, Colts, Intertek, INSPEC; UNVERIFIED search extract). F8 now calls SEI a certifier. |
| SEI fees $618 base / $257 variant | SEI Section 21 extract | conf (extract) | — | unv | **Fixed.** Added `sei_accessory_model_fee_usd` 139 (UNVERIFIED; confirmed in my own search extract). |
| HiFi FM-1: "real head unit costs about $9.9k" | — | — | **ref** | — | **Fixed.** The head-worn parts are about **$3,224 per set** at designs/hifi/bom.csv prices read 2026-12-04 (2 × $899 + $701 + 2 × $127 + $329 + $24.99 + $69.20 + $48). That makes 16 sets about $51.6k and 10 sets about $32.2k. |
| EU 2016/425 Art. 12 (importer or distributor) | eur-lex (WebFetch by worker; empty to curl) | unv | — | conf; note widens it to "whoever" | **Fixed.** F4 and the record notes now say importer or distributor; user duties are under Directive 89/656/EEC Art. 4. |
| OSHA interpretation index (27 letters, none on electronics); 1976 and 2006 letters | osha.gov (WebFetch) | conf | — | conf; 2006 letter recommends "specifically designed" liners | **Fixed.** I re-read the 2006 letter and quote it verbatim: a garment that detracts "may no longer meet the specification requirements" and "permit only liners that are specifically designed". Added to F4, the FM-1 acceptance text and the record notes. |
| 1910.132(d)(2) written certification; App. B "sealed to the face" | eCFR Subpart I | conf | — | — | none |
| CDC keyboard: 300 applications, no damage | CDC guideline #page=53 | — | — | conf | none |
| pytest 216; calc.sources 0 errors; 20 records | local runs | — | — | conf | re-run below (314 passed now) |

## Rule changes

None.

## Fixes made

1. **Score gaming, `safety.z87` (E major, I major).**
   - F1 and the LoFi and HiFi implications now say the standard-text records are test limits, never the src of the boolean `safety.z87`.
   - Added a `z87` bool spec to all five protector records. Each copies that record's z87_marking extract and is tagged UNVERIFIED, so it grades 0.5.
   - Verified: `calc.sources.check('...#eyepro-ansi-isea-z87-1-2020-text.hv_spectacle_mps', True)` returns (1.0, None); this was the vector. `...#eyepro-mcr-og110af.z87` returns (0.5, None).
2. **Score gaming, `transmittance_min` (I major).** All five protector `transmittance_min` specs are now tagged UNVERIFIED. Their src is the bare data reference followed by "(conditional: holds only if this product's z87_marking ... is genuine; M26 reads the mark, M13 measures T)". Graded 0.5 (was 1.0).
3. **§5.6 scope (S, E and I).** New specs:
   - on the 2020 record: `as_worn_test_scope`, `ignition_each_exposed_material`, `corrosion_metal_components_excl_electrical` (§5.2.3 excludes electrical components), `tests_required_all_protectors`, `drop_ball_exempt_after_impact_series`;
   - on the finding record: `as_worn_test_scope`.

   Route B, LoFi checklist step 3, the F8 next step, OQ8 and the test-labs notes all include ignition and corrosion.
4. **Route A (S minor).** Route A is now §5.6 documentation of an as-worn test of this attachment with this protector. Because MCR has not tested a custom clip, route A in practice needs the route B test.
5. **All attachments on the LoFi protector (I major).** The rev 1.1 G2 tether clips, the cable clips and the retainer are now in scope. Route C removes every attachment, and G2 retention then needs another route. Added `tether_clips_on_protector_are_accessories` (derived, 0.5).
6. **Prescription-lens-carrier method (E major).** Three new specs. F4, the HiFi checklist, F8 and the HiFi implications now use 4 high-mass + 12 high-velocity. The no-contact criterion is labelled as a project criterion stricter than §7.1.4.1.
7. **M12 probe on live wearers (E major).** The rod check runs on a headform only. On users the check is contact, displacement and visible gaps. The headform is marked ASSUMED, not in the BOM, and is new open question 14.
8. **G2 lens impact resistance (E major).**
   - Added `eyepro-dims-even-g2-a.lens_impact_resistance` (v null, ASSUMED), citing 21 CFR 801.410(c)(1) and (d)(2), which I read on eCFR.
   - Added `rx_lens_material`: "MR Series (Mitsui Chemicals)", read on evenrealities.com/smart-glasses. This corrects the reviewer's "no lens material published".
   - New LoFi checklist item 5. The question is added to OQ5 and to the F8 LoFi (e) row.
9. **Dummy screen (E major, I major).** Dummies must carry the real eye-side PC/Trivex lens and its carrier, plus a 1.5 mm glass blank at 22 mm (designs/hifi/design.md §8). Acceptance is the site safety officer's decision under 1910.132(d); the line "It is acceptable because the goggle is unmodified" is removed. The OSHA 2006 "specifically designed" recommendation is cited.
10. **Interpretation stated as fact (I major).**
    - F4's answer for the HiFi head unit is now "Probably not, by analogy". This is the researcher's reading; ISEA §2.4 or the goggle maker would settle it.
    - F8 LoFi (e) now reads "analogous to ... 1910.133(a)(3) allows; no regulator has ruled".
    - The `head_unit_under_goggle_is_accessory` src now says it is the researcher's interpretation by analogy. I left the word "ASSUMED" out of that src (see Rejected review points).
11. **LoFi camera at goggle steps (E major).** Added to F7 option (b), the decontamination record notes and the LoFi implications.
12. **Decontamination option (a) and the cover (S, E and I minor).** Option (a) now says the G2 stays in the lab or is discarded, and that the (d)(2)(xiv) label covers only servicing or shipping. Added `osha_bbp_protective_covering_allowed`, re-read on eCFR. Added option (e), a disposable wrap, with its residual risks.
13. **The cause of 68.6 m/s (E ref, I minor).** Recorded as "recalled" in the Summary, F2 and the 2003 record notes.
14. **$9.9k cost (E ref).** Replaced with $3,224 per set from the current bom.csv head-worn lines.
15. **EU Art. 12 scope and 1910.133(a)(2) wording (S, I).** Both corrected.
16. **(b)(2) overstated (I minor).** Corrected in F3, the HiFi implications and the editions notes.
17. **SEI and labs (S minor, E, I).**
    - Roster citation is now page 4-5.
    - Added `sei_approved_z87_2020_test_labs` and `sei_accessory_model_fee_usd` 139, both UNVERIFIED.
    - SEI is described as a certifier.
18. **3M 334 and Uvex conflicts (S minor).**
    - 3M 334: the $6.36 and 10 EA/case price CONFLICT is recorded, and the edition is tagged CONFLICT.
    - S3970HS: the dkhardware in-stock wording is corrected.
    - S3970HSF: the price CONFLICT is recorded; T and mass are carried from S3970HS with the same-body extract noted.
19. **OG110AF market price (S minor).** v $7.00 is kept as conservative. The red-team market range ($4.19-6.55) is appended to price_src, and the Hisco Z87.1-2025 extract to z87_marking.
20. **"2020 adds" wording (S minor).** Now reads "differences from the 2003 text", with D3 dated to 2010 and §5.6 to 2015 (UNVERIFIED), in F3 and the 2020 record notes.
21. **M26 criterion (E minor).** Now accepts any marking form the claimed edition allows.
22. **Budget (E minor).** Uses current design.md §5 numbers:
    - base: $949.07 at order prices, worst case $970.15;
    - +3M 334: $954.91, worst case $976.51;
    - +S3970HSF: $976.66, worst case about $997.74.

    Both stay under the $1,000 cap but push the worst case past the design's own $975 line.
23. **Brilliant windows and Halo temple (S, E, I).** Both front widths now use the frontmost 15 mm (Frame 136.6, Halo 134.0). The Halo thick temple section is 8.6-9.1 mm at 85-105 mm, confirmed by my own plane sections. Overall width across the temples is added to the try-on order.
24. **Grzelak (I minor).** v 0.164, as derived above; the title is noted. The F7 row now reads 16-20%.
25. **`even_g2_permitted_disinfectant` (I minor).** Now tagged ASSUMED, with an "ASSUMED:" src.
26. **OSHA 2007 context (S, E optional).** The src now says the letter answered a question about painting side shields, applied here by analogy.

## Rejected review points

- **Sources lens problem 8, the 10 mm window (Halo 134.0 → 130.1).** Partly rejected. Both the sources and integrity lenses agree that the two records must use the same window; they differ only on which. I used the frontmost 15 mm (the hinge region, where an OTG temple passes) for both, as the integrity lens proposed, so Frame becomes 136.6 and Halo stays 134.0. I recomputed both values from the STLs.
- **Integrity lens, `head_unit_under_goggle_is_accessory` src.** Partly rejected. The proposed text would append "ASSUMED until ..." to a src that starts with "derived:". calc.sources `_form_grade` grades a "derived" src that contains "assumed" as 0, not the 0.5 the reviewer said it would keep. I wrote "researcher's interpretation by analogy ... to be replaced by an ISEA §2.4 interpretation or the goggle maker's statement". It stays at 0.5, as the reviewer intended.
- **Engineering lens problem 5, "Even publishes no lens material".** Partly wrong. evenrealities.com/smart-glasses (Detailed specifications, read 2026-12-04) gives "Prescription lens material MR™ Series from Mitsui Chemicals". The impact rating and the waveguide material are unpublished, so the fix was applied with that correction.
- **Engineering lens, the $3,145 per set and the $988.57 LoFi base.** Superseded, not rejected. The figures were stale against files under concurrent edit. bom.csv now prices the two Lensabl pairs at $127 each, giving $3,224.19 per set, and LoFi design.md §5 now totals $949.07 (worst case $970.15). The current figures are used.
- **Integrity lens, wording of the 2006-04-17 letter ("its use would violate §1926.100").** My WebFetch re-read returns "may no longer meet the specification requirements in these ANSI standards" and the "specifically designed" recommendation. The note now quotes those words rather than paraphrasing a violation.
- **Sources lens, EU Art. 12 "unverifiable", and integrity lens "confirmed via curl".** eur-lex returned an empty body to my curl too. The narrowed wording (importer or distributor) is applied because it matches the worker's WebFetch read and the Article title. Re-read Art. 12 if the host answers.

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/eye-protection-integration.yaml`: parses; 20 records, all ids `eyepro-`.
- `python3 -m calc.sources`: **0 source errors; 635 data records**.
- Per-spec check of every non-null spec and price in the file with `calc.sources.check`: 0 errors.
  - Spot grades: `eyepro-mcr-og110af.transmittance_min` 0.5 (was 1.0); `.z87` 0.5; `eyepro-uvex-stealth-otg-s3970hsf.transmittance` 0.5 and `.mass_g` 0.5; `eyepro-modified-ppe-finding.head_unit_under_goggle_is_accessory` 0.5; `.tether_clips_on_protector_are_accessories` 0.5; `eyepro-disinfectant-material-compat.petg_unpigmented_tensile_loss_4pct_48h_frac` 1.0 (URL first, arithmetic on read numbers).
- Every `data/...#...` reference and backticked `eyepro-` field in the research note resolves to a record and spec.
- `python3 -m pytest -q`: **314 passed** in 52 s. No Python was changed by this item.
- Private ARGLASSES_OUT sim/score check: **not run**. No design, param or sim-model file changed, so there are no score numbers to report. The expected effect is no score change this cycle.
- Primary re-reads in this pass:
  - Z87.1-2020 PDF pages 4, 5, 11, 14, 15, 16, 18, 19, 28, 29, 30, 31 and 39 (pdftotext);
  - Z87.1-2003 pages 28-29 (§7.10);
  - eCFR 29 CFR 1910.1030 and 21 CFR 801.410;
  - the Even G2 A and /smart-glasses pages;
  - PMC OAI 8432493;
  - OSHA 2006-04-17-0 and 2007-01-29 (WebFetch);
  - Brilliant frame.stl and halo.stl (re-downloaded and plane-sectioned).
- Searches: 2 of the fixer budget of 4, for the SEI approved labs and the SEI Section 21 fee table.
- git status: this pass changed only the two owned files plus this report.

## Issues left

1. **designer-lofi, M12 and the attachment route.**
   - Rewrite M12:
     - side gaps on a headform with a 1.5 mm rod at the six §9.10 positions, citing `data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.lateral_opening_max_mm` and `.lateral_test_is_headform_method`;
     - user try-on checks only contact, displacement and visible gaps.
   - State the attachment route (A/B/C) for the camera and Tx mount, the cable clips and the tether clips together.
   - Acceptance: design.md M12 says 1.5 mm, a headform, and no probe toward a wearer's eye; §6 step 9 names the route and lists all attachments; a headform line is priced or marked ASSUMED; calc.sources shows 0 errors.
2. **designer-lofi, `safety.z87` must not cite standard-text records.**
   - Acceptance: `designs/lofi/params.yaml` `safety.z87.src` is a protector-marking record (e.g. `data/eye-protection-integration.yaml#eyepro-mcr-og110af.z87` or the existing lofi-parts record) or a MEASURED M26 log, and its calc grade is ≤ 0.5 until M26 is logged.
   - Same rule for HiFi `safety.z87`.
3. **designer-hifi, FM-1 protocol.**
   - Use the Z87.1-2020 Rx-lens-carrier model: 4 high-mass + 12 high-velocity at 76.2 m/s.
   - Use dummies carrying the real eye-side lens and its carrier plus a 1.5 mm glass blank at 22 mm, with the safety officer's acceptance as a named step.
   - Add the S3970HSF substitute.
   - Acceptance: design.md §11 FM-1 cites `eyepro-ansi-isea-z87-1-2020-text.rx_lens_carrier_hv_devices` and `.hv_goggle_mps`; calc.sources shows 0 errors.
4. **researcher, the Even G2 lens and disinfectant.** Get Even's written answer on:
   - G2 lens and waveguide impact resistance (21 CFR 801.410);
   - any permitted disinfectant;
   - a temple wrap.

   Acceptance: `eyepro-dims-even-g2-a.lens_impact_resistance` and `eyepro-bsl-headworn-decon-finding.even_g2_permitted_disinfectant` carry non-null values with a read source.
5. **researcher, protector marks and status.** Verify:
   - the 3M 334 40661 D3 mark and its edition;
   - the S3970HS discontinued status and the same-body claim for the S3970HSF.

   This needs www.3m.com, sps.honeywell.com or ca.pipglobal.com allowed, or the parts in hand. Acceptance: `eyepro-3m-334-splash-goggle-40661.d3_splash` and the S3970HS/HSF availability and body notes cite a read page or a MEASURED M26 log.
6. **researcher, headform source and price for the §9.10 check.** Acceptance: a data record with a price, a URL and a statement of its fit to the Z87.1 headform dimensions, or an ASSUMED line naming what would replace it.
7. **researcher or builder, lab quotes.** Get quotes from ICS, Colts or Intertek for:
   - LoFi: 4 high-mass + 6 high-velocity + 1 lateral + 1 ignition + corrosion;
   - HiFi: 4 high-mass + 12 high-velocity screen with dummies.

   Acceptance: `eyepro-z87-test-labs` carries a quoted price with the source and date.
8. **analyst, R-SAF-2 scope.** Decide whether "head-worn parts" covers a display fully under a goggle that can be decontaminated, or under a disposable wrap (option e). Acceptance: requirements.yaml carries the decision with a source, listed under Rule changes, or the decision is no change.
9. **integrator, research index.** Rebuild research/INDEX.md (`python3 research/make_index.py`). Acceptance: the index lists research/eye-protection-integration.md.
10. **researcher, Z87.1-2025 and Z87.1-2010 texts.** Not on any allowed host. Acceptance: the impact values and the accessory clause for those editions are recorded with a read source, or kept UNVERIFIED with the host named.

## Follow-ups

- **designer-lofi:** Issues 1 and 2.
- **designer-lofi (B-41):** state BSL-2 protocol (a), (c) or (e) from the note's F7, citing:
  - `eyepro-bsl-headworn-decon-finding.bmbl_bsl2_equipment_decon_before_removal`;
  - `.bmbl_bsl2_eye_protection_decon_after_use`;
  - `.osha_bbp_protective_covering_allowed`.

  Also state where the camera goes at D3 goggle steps. Acceptance: the design.md Cleaning section cites these fields, R-SAF-2 stays false, and the goggle-step camera carrier is named.
- **designer-lofi, budget:** if a D3 goggle is added, re-sum bom.csv. The S3970HSF pushes the worst case to about $997.74, over the design's $975 order-safe line. Acceptance: the worst case is stated against $975 and $1,000.
- **designer-hifi:** Issue 3.
- **builder or measurement:** run on delivered parts:
  - M12 (calipers on the protector's inside width and lens height, and on the G2 temple thickness; headform lateral check);
  - M26 (read the marks on the OG110AF, S3970HS/HSF and 3M 334);
  - FM-1.

  Acceptance: MEASURED logs that the eyepro protector records' `inner_width_hinge_mm` and `z87` fields can cite.
- **researcher:** Issues 4-7 and 10.
- **analyst:** Issue 8.
- **integrator:** rebuild research/INDEX.md.

## Open questions

1. Do the Z87.1-2025 and -2010 texts keep 45.7 / 76.2 / 91.4 m/s and 500 g / 127 cm, and when did the §5.6 accessory rule enter? Not on law.resource.org.
2. What are the protector marks and inside dimensions? Hosts refused: mcrsafety.com, shop.mcrsafety.com, www.3m.com, multimedia.3m.com, sps.honeywell.com, automation.honeywell.com, ca.pipglobal.com, www.zoro.com, www.motion.com, www.fishersci.com, www.stauffersafety.com.
3. Does the 3M 334 40661 frame carry D3, and to which edition is it marked?
4. Is the S3970HS discontinued, and is the S3970HSF the same body?
5. Even: is any disinfectant permitted, is the G2 lens and waveguide impact-resistant (21 CFR 801.410), and what is the waveguide material? Would Even accept a temple wrap? support.evenrealities.com is refused.
6. Will MCR document the camera mount and tether clips as OG110AF accessories, and on what test? Will PIP/Uvex state whether a head unit inside the Stealth OTG affects its protection?
7. Will ISEA give a written §2.4 interpretation on a display worn inside an unmodified goggle?
8. What do ICS, Colts or Intertek charge for the LoFi and HiFi test sets, and will they accept lens-carrying dummies? assets.contentstack.io and www.seinet.org are not reachable.
9. 300-cycle wipe test of 70% ethanol and quat on a strained PETG clip on an OG110AF temple. Primary chemical-resistance tables are refused (www.eastman.com, solutions.covestro.com).
10. Does R-SAF-2 "head-worn parts" include a display under a goggle that can be decontaminated, or under a wrap? This is for the requirements owner.
11. What are the outer dimensions of the XREAL One Pro, Meta Ray-Ban Display and Vuzix Z100? tutorials.xreal.com is refused and www.meta.com does not resolve.
12. What does the WHO Laboratory Biosafety Manual, 4th ed., say on personal electronics? iris.who.int is refused.
13. research/INDEX.md needs a rebuild. This item does not own it.
14. Where can a Z87.1-style headform be bought or borrowed for the §9.10 check, and at what price?
15. EU 2016/425 Art. 12 needs a re-read: eur-lex returned an empty body to curl in this pass.
