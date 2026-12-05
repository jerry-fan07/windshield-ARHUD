# Cycle 3 item lofi-first-article-kit: Instruments and fixtures for LoFi first-article measurements (M1-M28) and the wear-gate records, as citable data records

Role: fixer (cycle 3 side lane, researcher item; backlog B-69, B-67, B-48). Date 2026-12-05.

## Summary

The worker's 24 `kit-*` records and research note stand. The fixer checked every refuted claim and every problem from
the three red-team lenses (sources, engineering, integrity) against the repo and the primary sources, and applied
nearly all of them inside the two owned files. Main corrections:

- **M1 pass line.** The note now uses ≤ 250 ms for the phone paths and ≤ 260 ms only with the Pi as host
  (`research/g2-display-path.md` F2). On the gateway path the GPIO toggles before `POST /api/display`, so the
  measurement includes the 0-100 ms text queue.
- **Tools total.** $1,563.93 is now labelled the measurement-tool subtotal. P10's tools total is "at least $1,563.93":
  the design.md section 6 fabrication tools (FDM printer, flush cutters, screwdriver) and the office printer are listed
  as not priced, and the laptop stays excluded under P10 §1. The high case is itemised per tool and restated as
  $1,853.57 (FT3424 at TestEquity's $731.00).
- **B-69 pilot items.** The Samsung T7 low price moves from a doubtful $149.99 to Staples' $224.79. The four lines now
  cost $857.02 (high $1,443.64), $227.02 above the $630 ASSUMED in `research/pilot-protocol.md` section 8 (not
  section 7).
- **P2 records.** A single-id `instrument` column is added to the per-M table, because `calc/sources.py`
  `_instrument_ok()` accepts one id only. M12-HF is a P5 (b) wear-gate test record and has no `instrument` field.
- **NIOSH.** The licence is "not copyrighted and may be freely reproduced" (PDF p. 2). The engine-repair row (81.7
  dB(A)) is added, and the APU/GPU attribution the report does not make is removed.
- **Probe.** Only rods that read ≤ 1.48 mm on the ±0.02 mm calipers are used. The plus gauge pin is a caliper check,
  never the probe.
- **Downgrades.**
  - The Mitutoyo 500-196-30 is discontinued.
  - KM003C accuracy moves from tag null to CONFLICT.
  - Galaxy A16 `slow_motion_fps` becomes CONFLICT for the US SM-A166U.
  - Hioki `range_lx` is re-read as full-scale ranges.
  - Dollar figures with no captured URL are dropped.

No score change: no design, simulator or calc file was touched.

## Files

- `/home/user/windshield-ARHUD/arglasses/data/lofi-first-article-kit.yaml` (owned; 24 records, edited)
- `/home/user/windshield-ARHUD/arglasses/research/lofi-first-article-kit.md` (owned; edited)
- `/home/user/windshield-ARHUD/arglasses/cycles/c003/lofi-first-article-kit.md` (this report)

## Claims

Verdicts per lens: S = sources, E = engineering, I = integrity; c = confirmed, r = refuted, u = unverifiable, — = not
reviewed. "Fixer" is the fixer's own check.

| # | Claim | Source | S / E / I | Fixer | Fix applied |
|---|---|---|---|---|---|
| 1 | Z87.1-2020 §9.10.2 apparatus: vertical headform, 1.5 × 125 mm rod; "other suitable probes may be used" | law.resource.org Z87.1-2020 #page=29 | c / c / c | c | none |
| 2 | §9.10.3: 6 lateral positions, 10 mm (8 mm small) above/below the eye plane, 1 device | same #page=29 | c / c / c | c | none |
| 3 | Headform = EN 168:2001 §17 (Annex B), medium, 12 mm (50 ± 5) IRHD skin; equivalence clause | #page=40, #page=26 | c / c / c | c | none |
| 4 | Figure B1 medium dimensions | #page=41 | c / c / c | c | none |
| 5 | §9.10 sets no mass or stiffness (30 kg / 2 mm belong to §9.11) | #page=29 | c / c / c | c | none |
| 6 | Cadex EN 168 headform on quote only | UNVERIFIED extract, cadexinc.com refused | u / u / u | u | none (price_usd stays null) |
| 7 | No source accepts a retail mannequin (ASSUMED not acceptable) | ASSUMED; Annex B and §9 clauses | u / u / c | u | note: conflicts with eye-protection-integration.md's ASSUMED; route (a) must also accept the missing skin and is a site acceptance record, not a §9.10 result |
| 8 | A probe wider than 1.5 mm is lenient; use rods ≤ 1.50 mm | derived from §7.1.3 #page=19 | c / c / c (rule not enforceable) | c | rods must read ≤ 1.48 mm on the ±0.02 mm caliper; the plus pin is a caliper check only |
| 9 | Galaxy A16 5G slow motion 120 fps @HD, not 240 | UNVERIFIED regional Samsung extracts | u / c / c | u | tag CONFLICT: the US SM-A166U guide lists Super Slow Motion at an unstated rate; check on the delivered phone |
| 10 | ±8.3 ms is 3.2% of the 260 ms M1 limit | derived | r / r / r | r | 3.3% of the 250 ms phone-path line (3.2% of 260 ms Pi-host) in both files |
| 11 | Pi `pmic_read_adc` excludes USB current, so an inline meter is needed | raspberrypi/documentation graphics-utilities.adoc | c / c / c | c | none |
| 12 | KM003C streams at 2/10/50/1000 SPS, integrates on the host, runs on Linux | km003c-rs README | c / c / c | c | none |
| 13 | KM003C $109.99 at Best Buy; accuracy not published | UNVERIFIED extract | u / u / r | u (the fixer's search did not show the manual extract) | vendor reads "Best Buy listing; seller of record not captured"; accuracy tag null → CONFLICT with the reported manual figures; ports note the reported plug + receptacle (UNVERIFIED); the cable is conditional |
| 14 | Hantek 6022BE under OpenHantek6022 specs | OpenHantek6022 README | c / c / c | c (re-read) | sample rate at 50 ms/div corrected to about 20 kS/s (README: 10-100 ms/div gives 100-10 kS/s); run on the laptop, not the node Pi |
| 15 | Pi throttle bits and the 80-85 °C throttle | Pi docs | c / c / c | c | none |
| 16 | NIOSH hangar LAVG 73.2 dB(A) over 1 h 05; airport 76.5-90.9 | cdc.gov HETA 2000-0408 Table 1 | c / c / c | c (re-read) | "airport-ramp" → "airport inspection (ramp and terminal time)"; engine-repair 81.7 dB(A) row added |
| 17 | Hangar Leq ≥ 73.2 dB(A) (threshold drops samples) | derived, p. 3 | c / c / c | c | "between 65 and 75" and "supports 85" wording fixed: a lower bound, not a point |
| 18 | No openly licensed hangar recording found | scout extracts | u / u / u | u | none |
| 19 | REED R8050 Type 2 ±1.4 dB, A/C, 30-130 dB, $189 | UNVERIFIED/CONFLICT extracts | u / u / u | u | none |
| 20 | Hioki FT3424 class B / AA, ±2%, $655.38 | UNVERIFIED extracts | u / u / c | u | `range_lx` becomes "5 ranges, 20-200,000 lx full scale" (ASSUMED reading); TestEquity $731.00 added as the high case |
| 21 | No luminance meter under $300 with specs; M24 deferred | scout extracts | u / u / u | u | the URL-less Vituord and TES-137 prices are dropped; the finding rests on the absence statement |
| 22 | Pesola 41000 ±0.3%, $64.24; no peak-hold gauge under $100 | UNVERIFIED extracts | u / u / u | u | the URL-less PCE-FM price is dropped |
| 23 | Klein 935DAG ±0.2° at 10°, $30.59 | UNVERIFIED extract | u / u / u | u | method rewritten: reference faces, alignment-limited, 5 repeats (ASSUMED) |
| 24 | AprilTag tag36h11: 587 codes, 10/8 modules, BSD-2; 40.6 mm square ≥ 30 mm | apriltag source and LICENSE | c / c / c | c | compares the 50.8 mm total and 5.08 mm modules with the 30 mm total and 2.8 mm module minimum (pilot-protocol.md §5.1) |
| 25 | Core tools $1,563.93 low / $1,817.02 high; node $241.80; optional $1,002.53; lean $825.18 | derived | c / c / c (high case undocumented) | c (recomputed) | high case itemised per tool and restated as $1,853.57 (FT3424 $731.00); relabelled as the measurement-tool subtotal; fabrication tools listed as not priced |
| 26 | B-69 four lines $632.62 / $1,442.84 vs $630 in pilot-protocol.md section 7 | derived | r / r / r | r | section 8; T7 at $224.79 gives $857.02 low and $1,443.64 high (Quill labels $31.79, T7 $399.99); $632.62 and $1,202.62 shown as sensitivities |
| 27 | Samsung T7 2 TB prices conflict ($149.99 / $339.99 / $399.99) | CONFLICT extracts | c / c / c | c (fixer search) | price_usd 149.99 → 224.79 (Staples); $149.99 flagged as a T5-slug page |
| 28 | NIOSH report has no licence statement (ASSUMED public domain) | YAML licence spec | r / — / r | r (PDF p. 2) | v "not copyrighted; may be freely reproduced", tag null, src #page=2 |
| 29 | design.md section 6 asks for 240 fps | research note F2 | r / — / r (minor) | r (design.md line 514 is section 8) | attributed to section 8 M1 in both files |
| 30 | On the gateway path the GPIO at the BLE write gives M1 itself | DET36A2 notes, F2 | r / — / — | r (g2-display-path.md step 3: timestamp at POST) | GPIO before `POST /api/display`; includes the 0-100 ms queue; run at the lowest stable and the default 100 |
| 31 | Mitutoyo 500-196-30 availability: shipping | YAML | r / — / — | r (fixer search: MRM, Rapid, Selectum, Zoro mark it discontinued) | availability: discontinued; the successor 500-196-32 is ASSUMED, to be priced on order day |

Problems that were not claims, all checked and applied:

- **P2 one-id rule (E, major).** Confirmed: `_instrument_ok()` runs `str()` on the field. F6 gains a single-id
  column; M8, M10, M20 and M21 get one record per quantity; M12-HF and M26 are wear-gate records.
- **Tools-total scope (S, E, I).** Confirmed against design.md section 6 and P10 §1, §5 and §7. Fixed as in the
  Summary.
- **KM003C connectors (E).** Applied as a conditional (see Rejected).
- **Hioki range contradiction (E).** Fixed.
- **M14 image distance has no method (E).** An ASSUMED parallax method was added; the status is now "ppd ready; image
  distance: method ASSUMED".
- **M1 bench gaps (E).**
  - Scope run on the laptop.
  - Dark room or shroud.
  - Sample rate corrected.
  - Same-phone filming marked ASSUMED.
- **NIOSH ramp peaks (S, E).** No attribution is made.
- **Standard-text specs on product records (I).** A no-conformance warning was added to both records.
- **Headform skin and site-acceptance wording (I).** Added.
- **Readiness wording in the Summary and Implications (I).** Rewritten.
- **Clamp-arm double count (I).** A note was added in F7 and the SmallRig record.
- **Figures with no URL (I).** SparkFun, PCE-FM, Extech 407732, PreSonus, Vituord, TES-137, FNB58 and 240 fps phones:
  the prices were dropped and the text kept qualitative.
- **Z87.1-2025 (S).** It is the current edition (eye-protection-integration.md line 71; ISEA $65 at line 275).
  Recorded in F1 and open question 3.
- **Design rev 1.2 drift (I).** A caveat paragraph after F6 covers M9, M19, M20 and M23.

## Rule changes

none

## Fixes made

YAML (`data/lofi-first-article-kit.yaml`):

- **Header.** Section 7 → section 8; the high-case price rule is stated.
- **kit-chargerlab-power-z-km003c.**
  - vendor: Best Buy listing, seller not captured.
  - accuracy: CONFLICT.
  - ports: reported plug and receptacle (UNVERIFIED).
  - The cable is needed only if the unit has two receptacles; the URL-less FNB58 and Newegg prices were dropped.
- **kit-thorlabs-det36a2 notes.**
  - Upper bound on the photon figure that replaces `ble_display` and `display_frame`.
  - The gateway GPIO toggles before the POST.
  - M1 lines are 250 and 260 ms.
  - Dark room or shroud (ASSUMED).
- **kit-hantek-6022be notes.**
  - Window of 500 ms.
  - About 20 kS/s at 50 ms/div and about 10,000 samples per screen (derived from the README; 10 divisions ASSUMED).
  - Run on the laptop.
  - The SparkFun price was dropped.
- **kit-samsung-galaxy-a16-5g.**
  - `slow_motion_fps` tag CONFLICT, with the US guide's Super Slow Motion mode.
  - The notes attribute 240 fps to section 8 M1 and use 3.3% of 250 ms.
  - Same-phone filming marked ASSUMED; the unsourced 240 fps phone list was removed.
- **kit-mitutoyo-500-196-30-caliper.** availability: discontinued, with dealer URLs; the successor is ASSUMED.
- **kit-pesola-41000-medio-1000g.** The PCE-FM price was dropped; a rev 1.2 retainer note was added.
- **kit-cadex-en168-headform-medium.** A no-conformance warning and the Z87.1-2025 edition note were added.
- **kit-uxcell-304-rod-1p5x150.** Rods must read ≤ 1.48 mm, with the strict-side fallback and a no-conformance
  warning.
- **kit-vermont-gage-pin-1p50mm.** Name and notes now say caliper check only, never the probe.
- **kit-hioki-ft3424-lux-meter.** `range_lx` re-read as full-scale ranges; TestEquity $731.00 added to price_src as
  the high case; the $993 and $852 listings named but not used.
- **kit-sekonic-l-858d-u.** The URL-less Newegg prices were dropped.
- **kit-reed-r8050-sound-level-meter.** Section 8 item 18; the Extech price was dropped.
- **kit-jbl-305p-mkii.** The PreSonus price and spec were dropped.
- **kit-niosh-heta-2000-0408-hangar-noise.**
  - The licence is now read from the report (tag null).
  - New specs `engine_repair_lavg_niosh_rel_dba` (81.7) and `airport_lavg_range_niosh_rel_dba` ([76.5, 90.9]).
  - `ramp_peaks` no longer attributes the peaks to APU or GPU.
  - The notes treat the hangar figure as a lower bound; the name was widened.
- **kit-klein-935dag-angle-gauge.** Method rewritten (reference faces, alignment-limited, 5 repeats, ASSUMED); rev 1.1
  and 1.2 datums.
- **kit-adafruit-3367-usb-mic.** Section 8.
- **kit-smallrig-4862-clamp-arm.** Double-count note added.
- **kit-samsung-t7-2tb.**
  - price_usd 149.99 → 224.79 (Staples).
  - Conflict list with URLs; the high case is $399.99.
- **kit-avery-22806-labels.** Module-based size comparison; the office printer is not priced.

Research note (`research/lofi-first-article-kit.md`):

- **Header.** Fixer marks (F) and the high-case rule.
- **Summary.** Readiness wording, measurement-tool subtotal, the "at least" P10 total, the M1 lines, the NIOSH lower
  bound and engine repair, and the B-69 $857.02.
- **F1.**
  - Plus-pin row.
  - The mannequin ASSUMED conflicts with eye-protection-integration.md.
  - Route (a) needs skin acceptance and is a site acceptance record, not a §9.10 result.
  - Probe ≤ 1.48 mm.
  - New items 5 (standard text is not conformance) and 6 (edition).
- **F2.**
  - KM003C and A16 rows.
  - M1 method: upper bound on the photon figure; the 250 and 260 ms lines; gateway timestamp at the POST; the window;
    corrected sample rate; bench set-up; 3.3%; the 240 fps attribution moved to section 8; the cable is conditional.
- **F3.**
  - Mitutoyo discontinued.
  - FT3424 range and high price.
  - Force and luminance without URL-less prices.
  - New Angle (M20) bullet.
- **F4.**
  - Engine-repair row.
  - Airport inspection row without the APU/GPU attribution.
  - Licence read (p. 2).
  - "Why these levels" rewritten; recogniser note.
- **F5.** Section 8; the T7 row; the label size comparison.
- **F6.**
  - New single-id P2 `instrument` column.
  - M8, M10, M20 and M21 split by quantity.
  - M12, M12-HF and M26 as wear-gate records.
  - M14 parallax method (ASSUMED) and status.
  - M19 recogniser.
  - Paragraph on `_instrument_ok()`.
  - Design rev 1.2 caveat.
- **F7.**
  - Renamed to the measurement-tool subtotal plus the "at least" P10 total.
  - Per-tool low and high table ($1,853.57).
  - Explanation of the earlier $1,817.02.
  - Node double-count note.
  - Fabrication tools, office printer, shroud and successor caliper added to "Not priced".
  - B-69 restated: $857.02, high $1,443.64, sensitivities $632.62 and $1,202.62, $227.02 above the ASSUMED $630.
  - Blocked list updated.
- **Implications.** M1 lines, tool-subtotal wording, M19 levels, the P2 one-id rule.
- **Open questions.** 3 (2025 edition), 4 (KM003C), 5 (bench) revised; 13-15 added (caliper successor, M14 method,
  rev 1.2).
- **Sources.** NIOSH p. 2 and Table 1 re-read, OpenHantek re-read, the Mitutoyo discontinued URLs, the TestEquity
  FT3424 URL, the T7 Staples, Samsung and Walmart URLs, the KM003C manual URL and the Samsung US guide URL.

## Rejected review points

- **S: set the Galaxy A16 `seen` to 2026-12-04.** Not applied. data/README.md defines `seen` as "date the record was
  checked", and the record's specs were checked 2026-12-05. The price date (2026-12-04, not re-read) is stated in
  price_src, and a note now says so.
- **S: use 3 × $479.99 for the T7 high case ($1,682.84).** Rejected. The $479.99 Samsung page is "Notify me", which
  is out of stock per the integrity lens's own extract. Under the high-case rule (current price, not out of stock)
  the high is $399.99 (Walmart, Abt), so B-69's high is $1,443.64.
- **E: KM003C has one plug and one receptacle, so drop the C-C cable as settled.** Applied only as a conditional. The
  fixer's own search (2026-12-05) did not show the manual extract, and manuals.plus is refused by the proxy (curl
  000). The claim is recorded as UNVERIFIED, and the cable stays "only if two receptacles".
- **I: KM003C claim "refuted".** Only partly accepted. The fixer could not see the manual's "accuracy" figures, so
  the claim is not counted refuted. It is downgraded from tag null to CONFLICT, because "not published" with tag null
  overstated an absence drawn from extracts.
- **E: count the laptop with Raspberry Pi Imager and Android Studio among the tools to price.** Not applied as a
  price. P10 §1 keeps the laptop excluded (README.md:15), so it is named and marked excluded.
- **S: price the fabrication tools with UNVERIFIED extracts.** Not done. P10 §5 says "no search is spent only to
  price them", and the fixer budget was 4 searches. They are listed as not priced, and the P10 total is stated as a
  lower bound.
- **E: M21's instrument is `kit-hioki-ft3424-lux-meter`.** Refined, not adopted as is. M21's measured output is OCR
  success and noise (logged by `rpi-5-2gb`); the 500 lx set-point is a separate record on the FT3424.
- **I: no change needed for the rev 1.2 drift.** A short caveat paragraph was still added in F6. It costs nothing and
  tells the integrator which rows to re-check.

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/lofi-first-article-kit.yaml`: parses; 24
  records, all `kit-*`; every spec is a {v, src} dict (structure script: 0 bad specs); price_usd is null only for
  kit-cadex-en168-headform-medium (quote only).
- `cd arglasses && python3 -m calc.sources` (working tree): `0 source errors; 1 warnings; 707 data records`. The
  warning is `assistant/sim/model.yaml inject_p`, not an owned file.
- `python3 -m pytest -q` (working tree): `1 failed, 774 passed`. The failure is
  `eval/test_sources.py::test_url_and_placeholders` (`check('UNVERIFIED: forum post')` 0.0 ≠ 0.5), caused by another
  item's uncommitted P11(c) change to `calc/sources.py`. This item does not own it.
- Private HEAD copy (`git archive HEAD arglasses` into the scratchpad) with only the two owned files overlaid:
  - `calc.sources`: 0 source errors.
  - `pytest eval/test_sources.py calc/`: 27 failed, 135 passed.
  - The same command on pure HEAD gives 27 failed, 135 passed, and the FAILED lists are **identical** (diff empty).
    The 27 failures are pre-existing at HEAD (the WIP snapshot's `calc/test_grading.py` and related tests), not
    caused by this item.
- Primary re-reads by the fixer:
  - NIOSH HETA 2000-0408-2825 PDF via curl and pdftotext: p. 2 availability statement, p. 3 results, Table 1 p. 7.
  - OpenHantek6022 README via raw.githubusercontent.com: the offset-calibration step, sample-rate list, roll mode and
    OpenGL.
  - Repo cross-checks:
    - `research/g2-display-path.md` lines 47-51 and 176;
    - `research/pilot-protocol.md` section 8 (line 739) and §5.1 (line 326);
    - `designs/lofi/design.md` at HEAD, lines 383-390 and 514;
    - `cycles/c003/rule-review/P10.md` §1, §5 and §7, and P5.md (b);
    - `calc/sources.py` `_instrument_ok`;
    - `research/eye-protection-integration.md` lines 71, 124 and 275;
    - `designs/lofi/params.yaml` revision 1.2.
- Web searches: 4 of 4 (fixer budget):
  - T7 Staples: $224.79 confirmed;
  - Mitutoyo 500-196-30: discontinued confirmed;
  - KM003C manual: not confirmed;
  - FT3424 TestEquity: $731.00 confirmed.
- Private sim/score check: not applicable. No design, simulator or calc file changed, so there is no score change and
  no ARGLASSES_OUT run was needed.

## Issues left

1. **B-67 remainder: headform route.** Get a dated quote for an EN 168 medium headform (Cadex SB078 or current;
   Humanetics), or a lab quote (ICS, Colts, Intertek) for the one-device §9.10 test on G2 + OG110AF. Acceptance:
   `kit-cadex-en168-headform-medium.price_usd` is non-null with a dated quote src, or a new record holds the lab quote.
2. **User decision: mannequin substitute.** The site safety officer accepts or refuses, in writing, a mannequin
   measured against Figure B1 within a stated tolerance, including the missing 12 mm (50 ± 5) IRHD skin. Filed by the
   user under `build/lofi/safety/`. Acceptance: the M12-HF route is recorded as headform bought, lab, or accepted
   substitute.
3. **Verifier: read the prices.** Allow www.zoro.com, www.walmart.com, www.bestbuy.com, www.staples.com,
   www.homedepot.com, omega.com, www.globaltestsupply.com, www.testequipmentdepot.com, www.testequity.com,
   www.bhphotovideo.com and manuals.plus, then run the verifier on this slug. Acceptance: at least 10 `kit-*`
   price_src fields move from UNVERIFIED extracts to read pages, or each failed host is named.
4. **Order day.**
   - Price the Mitutoyo 500-196-32 (or an equivalent 0-150 mm, ±0.02 mm caliper) and the T7 with a dated checkout.
   - Confirm the KM003C connectors and accuracy on the delivered unit.
   Acceptance: kit-mitutoyo and kit-samsung-t7-2tb carry dated checkout srcs, and the KM003C ports and accuracy specs
   lose their UNVERIFIED/CONFLICT tags.
5. **Integrator: B-69 ids.** B-69 asks for `pilot-eq-*` ids; this item's spec required `kit-*`. Acceptance: the
   integrator records whether `kit-*` ids satisfy B-69, or a follow-up adds `pilot-eq-*` aliases in
   `data/pilot-protocol.yaml`.
6. **Pre-existing failures at HEAD.** The 27 `calc/` test failures at HEAD come from the WIP snapshot. Acceptance:
   `python3 -m pytest -q calc/ eval/test_sources.py` passes on HEAD after the P11(c)/#10 items land (owner: the calc
   items).

## Follow-ups

- **designer-lofi.**
  - Section 6: cite the `kit-*` ids and state $1,563.93 as the measurement-tool subtotal; the fabrication tools stay
    "not priced"; the laptop stays excluded.
  - Section 8 M1: photodiode and scope with a Pi GPIO time reference, judged against ≤ 250 ms on the phone paths and
    ≤ 260 ms with the Pi as host (gateway: timestamp at the POST); drop "240 fps video" or mark it unconfirmed for
    the A16.
  - Drop the 3 mm feeler from M12, add an M12-HF row, use `kit-klein-935dag-angle-gauge` in M20, and add an
    image-distance method to M14.
  - Acceptance: design.md cites `data/lofi-first-article-kit.yaml` ids, M12-HF appears in section 8, and
    `python3 -m calc.sources` reports 0 errors.
- **Owner of `research/eye-protection-integration.md`.** Align line 124's ASSUMED ("a mannequin headform approximates
  the Z87.1 headform") with this item's more conservative ASSUMED (not acceptable until accepted in writing).
  Acceptance: the two notes no longer conflict.
- **Builder (build/lofi): M1 timing harness.**
  - Toggles a Pi GPIO before the cue write or the POST call.
  - Parses OpenHantek6022 CSV exports into median and p95 for Pi-send-to-photon.
  - Tests run on a DRYRUN fixture.
  - Acceptance: pytest passes without hardware, and every output file starts with DRYRUN.
- **Owner of `calc/sources.py` (P11(c)).** Update `eval/test_sources.py::test_url_and_placeholders` to the new rule.
  Acceptance: `python3 -m pytest -q` is green.
- **Integrator: rev 1.2 re-check.** Once design.md rev 1.2 lands, re-check the F6 rows for M9, M19, M20 and M23.

## Open questions

1. Headform price and lead time (Cadex, Humanetics), or the price of a one-device §9.10 lab test. Allowing
   www.cadexinc.com would let a researcher read the data sheet.
2. Will the site safety officer accept a Figure B1-measured mannequin, including the missing skin?
3. Does Z87.1-2025 (current, published 2026-01-08; ISEA $65) keep the EN 168 headform or move to ISO 18526-4?
4. KM003C: are the plug and receptacle confirmed, are the manual's "accuracy" figures resolution, and what is the
   insertion drop?
5. M1 bench:
   - DET36A2 signal level and the effect of ambient light;
   - the Hantek record length at 50 ms/div (about 10,000 samples per screen derived, ASSUMED);
   - whether the A16 films at 120 fps while running the display app, and its Super Slow Motion rate.
6. FT3424 sensor head diameter against the 47.7 mm G2 lens.
7. REED R8050: A weighting, IEC 61672-1 class 2, and the exact range.
8. Conditions of the JBL 305P MkII 94 dB continuous SPL figure.
9. Will the host allow a hangar recording, and what is its spectrum?
10. Is there a peak-hold force gauge under $100 with a stated accuracy?
11. Is the parallax method adequate for the G2's virtual-image distance (M14)?
12. Every price is a search extract; see issue 3 for the hosts.
