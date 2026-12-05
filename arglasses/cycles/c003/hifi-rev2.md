# Cycle 3 item hifi-rev2: HiFi rev 2: apply the researched package (B-44), read the goggle Z87 marking and the large BOM prices, and conform to P10, P11(b) and P11(c)

Fixer report, 2026-12-05. Role: designer-hifi (backlog B-44). The worker's report and the three red-team lenses
(sources, engineering, integrity) were checked claim by claim against primary pages read again today. Scorer base for
the acceptance check: HEAD **81aafc4** (it carries 366204e's and later grading changes). The cycle-3 base ee48086 is
reported as well.

## Summary

HiFi rev 2 applies the B-44 package:

- the UI requires the spoken step confirmation before it advances (voice compliance 0.95, now tagged UNVERIFIED);
- one Sartorius Picus 2 LH-747041 is added as the second connected tool, kinds [pipette_volume], range [5, 120] uL;
- the Entris II balance and its USB-RS232 converter are removed;
- the OAK-FFC 4P with two OV9282 modules and an IMX378 AF module, over USB, replaces the OAK-D SR, the Arducam IMX519,
  the U6279 LAN kit and the Cat6 cable;
- step delay 20.4 s is declared;
- the label matcher (exact) and value parser (fit) are declared;
- P10 (ref_id) and P11(b)/(c) conformance.

The fixer confirmed the worker's arithmetic and runs. It accepted 2 refuted claims and 22 of the 24 distinct problems
in full; the other two (engineering's new 5 V lead row and Micro-USB cable row) were applied by another route, given
under Rejected review points. The material fixes:

- **The OAK-FFC 4P is now powered from the belt.** Luxonis "always recommend[s]" external power for this board. The
  lead is built from two parts already bought, so the BOM total is unchanged.
- **The Picus live interface no longer joins two modes.** The record now separates Sartorius's semi-automated mode
  from the open driver's auto-confirmed Protocol mode.
- **The Picus command unit is checked before use.** The open driver states its microlitre unit for the 5,000 uL model
  only, so a 10x unit risk on the 120 uL model is named and checked gravimetrically at FM-12.
- **The FFC module masses come from the docs catalog** (4 g each, UNVERIFIED).
- **Two new price highs are carried:** the IMX378 AF at Newegg $117.99 and the Anker regular price $259.99.

**Budget.**
- Nominal: $8,623.90 (30 lines), unchanged.
- Conflicts-high: $9,516.46 → **$9,609.46** (margin $390.54).
- Driver-board ceiling: **$1,091.54** at conflicts high ($2,077.10 at nominal).
- Landed estimate: $9,273.28 nominal. At conflicts high it is $10,333.05, over the cap, so the P10 §8 order-day gate
  applies (unscored).

**Private runs** (100 runs, seed 7, `--tier hifi`):

| Scorer | Before (rev 1.1): score / claimed / evidence | After (rev 2): score / claimed / evidence |
|---|---|---|
| HEAD 81aafc4 | 58.5 / 89.2 / 49.1% | **60.8 / 91.6 / 51.2%** |
| ee48086 | 59.4 / 89.2 / 50.6% | 61.9 / 91.6 / 53.0% |

Acceptance (1) on the current HEAD misses the score target by 0.2. It is explained per row: every row that differs
between the two scorers comes from the later scorer changes. All other acceptance criteria are met.

**Not mine:** pytest has one failure, eval/test_sources.py:9, the known P11(c) test the integrator patches.

## Files

All under `/home/user/windshield-ARHUD/arglasses/`. The fixer changed all four owned files. No other file in the repo
was touched.

| File | Fixer change |
|---|---|
| `data/hifi-parts.yaml` | **luxonis-oak-ffc-4p** gains:<br>- barrel_jack (5.5 x 2.5 mm, 5 V ±10%, oak-hardware README);<br>- external_power_recommended;<br>- package_includes;<br>- the latency definition and the 2.5 Gbps downlink in its srcs;<br>- notes on the 5 V lead.<br>**luxonis-oak-ffc-imx378-af:**<br>- mass_g 4 (UNVERIFIED), size_mm, ffc_cable_included and af_vibration_tolerance;<br>- the module-specific min-focus quote;<br>- Newegg high and stock CONFLICT; availability unknown.<br>**luxonis-oak-ffc-ov9282:** mass_g 4 (UNVERIFIED), size_mm, ffc_cable_included and binned_mode_400p.<br>**sartorius-picus-2-lh-747041:**<br>- live_interface rewritten;<br>- caveats added to open_driver, driver_volume_rounding and command_timeout_s;<br>- mass_g "not published", with mass_g_1000ul_model 100 for the other model;<br>- usb_port Micro-USB (UNVERIFIED);<br>- re-read notes;<br>- price_src notes that WebFetch reads www.sartorius.com.<br>**uvex-stealth-otg-s3970hs.z87:** two more refusing hosts.<br>**anker-prime-26k-a110a:** price CONFLICT.<br>**Seeed C-to-A cable and Jameco 5-pack:** notes on the new lead.<br>**Header:** Sartorius access corrected. |
| `designs/hifi/params.yaml` | - mass.head.ffc_camera_modules_and_cables (24 g ASSUMED) split into ffc_camera_modules 12 g (derived) and ffc_cables 12 g (ASSUMED);<br>- notes: head_cables (three cables), power.items.oak_ffc_4p_set and conversion_eff (DFR0884 load);<br>- voice.compliance tag UNVERIFIED and its note;<br>- connected_tools[1] note (mode, wire unit);<br>- latency.fast.transfer src and note;<br>- camera.fps note;<br>- count.min_px note (102 → 89 px);<br>- near_focus_lenses src (densities and geometry not sourced);<br>- safety.z87 note (hosts);<br>- header.<br>Every value is unchanged. |
| `designs/hifi/bom.csv` | Item text and notes only: Seeed C-to-A (second cable for the OAK 5 V lead), Jameco (spare plug), OAK-FFC 4P, OV9282, IMX378, Picus, Anker. Columns, quantities and prices are unchanged; 30 rows, $8,623.90. |
| `designs/hifi/design.md` | - Section 1: high-value table, risk rows, landed estimate, ceilings, OV9282 row, "not in any total".<br>- Section 1a: line 9b and Picus order conditions (4) and (5).<br>- Section 2: Picus interface cell, WL-4 wording, timeout.<br>- Section 3: figures.<br>- Section 4: diagram.<br>- Section 8: ±5.0 D test lenses, goggles consumed, module sizes, three cable exits.<br>- Section 9: external power, DFR0884 load, cable rows.<br>- Section 10: steps 4, 5 and 8.<br>- Section 11: FM-1, 2, 3, 5, 8, 12 and 20.<br>- Section 12: catches 1, 6, 10 and 16, plus new catches 21 (AF vibration) and 22 (Picus unit and mode).<br>- Section 14: open questions 2, 4 and 6.<br>- Section 17: before/after on 81aafc4, per-row shortfall table, fixer-changes table, refusals. |
| `cycles/c003/hifi-rev2.md` | this report (new) |

## Claims

Verdicts per lens: S = sources, E = engineering, I = integrity. "c" = confirmed, "R" = refuted, "u" = unverifiable,
"-" = not reviewed. The fixer re-checked every refuted or problem-bearing claim.

| Claim | Source | S / E / I | Fix |
|---|---|---|---|
| Nominal BOM $8,623.90 over 30 lines (rev 1.1 $9,414.35, 32 lines); bom.csv header unchanged | sum of qty x unit_usd in designs/hifi/bom.csv; header vs `git show ee48086:` | c / c / c | none; rechecked after the fixer edits: 30 rows, $8,623.90, 9 columns each |
| Conflicts-high worst case $9,516.46 (margin $483.54) | design.md section 1 table; record price_srcs | R / c / c | **corrected to $9,609.46 (margin $390.54)**: + IMX378 AF at Newegg $117.99 (+33.00; red-team and fixer extracts 2026-12-05) and + 2x Anker at the $259.99 regular price implied by a "Save $30.00" tag (+60.00) |
| Driver-board ceiling $1,184.54 at conflicts high, $2,077.10 nominal; proxy line unchanged | $701 + margins | c / c / c (via the refuted high) | ceiling now **$1,091.54**; nominal ceiling and proxy line unchanged |
| Picus 2 LH-747041 range [5, 120] uL covers WL-1 84.5 and WL-2 100; 422 and 1,056 outside | Sartorius 2024 promo PDF (re-read by the sources reviewer); assistant/procedures | c / c / c | none |
| Picus price $1,170 UNVERIFIED; pipette.com and shop.sartorius.com refused; www.sartorius.com Akamai 403 | price_src; curl 2026-12-05 | c (but WebFetch reads www.sartorius.com) / c / c | refusal text corrected everywhere: curl gets the Akamai 403, WebFetch reads the site (the fixer re-read the Picus 2 and OEM pages on 2026-12-05), and no page shows a price |
| Picus live interface is host-commanded (semi-automated) mode; the pipette waits for the user's trigger; command set from the third-party driver | OEM page, FAQ, kelvinchow23/picus2 README | c (driver is another mode) / c (caveat) / **R** | **rewritten**: Sartorius describes semi-automated (waits for user input) and full automation (executes at once) modes (OEM page, WebFetch 2026-12-05); the open driver implements Protocol mode, auto-dismissing the "Motor control has been requested" prompt (README, curl 2026-12-05). The design needs the semi-automated form: order condition (5), FM-12. The host never auto-confirms the prompt |
| Third-party driver sends int(round(volume_ul)), 84.5 → 84; timeout 30 s | pipette.py (curl 2026-12-05) | c / c (unit caveat) / c | added: the docstring ties the uL unit to "the model default unit for a 5000 µL pipette", so on the 120 uL model 84 may mean 8.4 uL; order condition (4); FM-12 gravimetric check (84.0-85.0 mg). The 30 s timeout is "for motor moves" |
| OAK-FFC 4P: 41 g, 62x38x22 mm, 2.5-3 W, BNO086, no IR, -20 to 50 °C | docs.luxonis.com oak-ffc-4p.md | c / c / c | none; added barrel_jack from https://raw.githubusercontent.com/luxonis/oak-hardware/master/DD2090FFC_DepthAI_4-camera_FFC/README.md ("accepts 5V (+/-10%) from a 5.5m x 2.5mm barrel jack") |
| IMX378 AF: 4056x3040, HFOV 69°, AF from 10 cm, rolling; R-SNS-1 16.8 px | IMX378 docs pages | c (generic focus page) / c / c (generic) | min-focus src now quotes the module's own catalog entry, "Focus: Auto-Focus: 10cm - ∞" (sku A00358, page HTML, curl 2026-12-05), with the platform page as agreement |
| FFC module masses are not published | docs .md renderings | **R** / - / - | **fixed**: the page HTML catalog gives 4 g and 25x24 mm per module, and packageIncludes a 15 cm FFC cable (IMX378 and OV9282 pages, curl 2026-12-05). Tagged UNVERIFIED: most modules show 4, though the AR0234 shows 13 |
| IMX378 AF price $84.99 ASSUMED | price_src | c / c / c | kept ASSUMED (plan rule). Newegg $117.99 is now the high; stock CONFLICT (Luxonis checkout out of stock or unclear; Roboflow 51-100; Knox Labs in stock); availability unknown |
| Three streams at 15 fps need 2.47 Gb/s, below the 2.6 Gb/s row; 12 MP at 30 fps 4.44 Gb/s | optimizing.md | c / c / c (2.5 Gbps omitted) | added "USB3 downlink should be about 2.5 Gbps" (usb-deployment-guide.md, curl 2026-12-05) to the bandwidth spec, camera.fps and transfer notes and catch 6 |
| Transfer 123.4 ms; R-AI-1 412.9 ms; R-AI-2 1,154.9 ms, holds to 468 ms | params latency leaves | c (latency gloss wrong) / c / c | src wording now quotes the page: latency is "time between frame timestamp (imgFrame.getTimestamp()) and host timestamp when the frame is received (dai.Clock.now())" |
| Head 358 g; power 36.2 W; runtime 2.34 h | sums of params leaves | c / c / c | unchanged; the 24 g leaf is split 12 g derived + 12 g ASSUMED |
| Voice compliance 0.95 from data/perception-channels.yaml#chan-voice-scan-confirmation.compliance; 0.816-0.819 at 0.85 | the record; research/hifi-rev2-trades.md | c (wording) / c (fallback) / c (caveats) | tag UNVERIFIED; note and design.md now say 0.95 is a bypassable required scan (243 of 255, 12 unscanned), the record's "upper end", van der Veen 2018 (66% workarounds); a non-voice fallback input where ASR fails, counted as non-compliance by FM-17 |
| Step delay 20.4 s; sim_hifi step_delay_src names the record | sim_hifi.json | c / c / c | none; the fixer's run on 81aafc4 reports the same src |
| Goggle Z87 marking not read; safety.z87 cites the S3970HS z87 key (head_worn line), UNVERIFIED, hosts named | data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87 | c / c / c | added automation.honeywell.com and ca.pipglobal.com (both proxy-refused, fixer 2026-12-05) |
| FM-1 follows the Rx-lens-carrier method (4 HM + 12 HV at 76.2 m/s); about $3,215 per real set, so dummies are used | data/eye-protection-integration.yaml rx_lens_carrier_* | c (lens powers, goggle) / c / c | added: the standard's -5.0 D / +5.0 D test lenses (§9.11.3.3, §9.12.3.3) or a stated departure; 16 goggles consumed ($486.08, $754.24 at the high) |
| R-SNS-5 = 2 under P11(b); connected_tools[0].ref_id = norbar-nortronic-43536 | p11b_check.py; calc.metrics.connected_tools | c / c / c | rerun after the fixes: 2 (both) |
| Private run on ee48086: 59.4 → 61.9 / 89.2 → 91.6; no hard fail | private scorecards | - / c / c | the fixer's rerun of the fixed files gives 61.9 / 91.6 / 53.0% (18/83) |
| Private run on 366204e: 58.5 → 60.8; the drop comes from other items' scorer changes | private scorecards | c / c (table incomplete) / c | rerun on HEAD 81aafc4: 58.5 → 60.8 / 89.2 → 91.6 / 49.1% → 51.2%. The shortfall table now lists every differing row, including R-AI-2, R-DSP-2 and R-DSP-6 |
| Grade-1.0 dollars $3,362.34 (39.0%); 77.3 / 79.8 / 81.6% with more reads | bom.csv | c / c / c | none |
| label_matcher exact, value_parser fit, citing bench/LOOKALIKE.md | bench/LOOKALIKE.md | c / c / c | none |
| A tool read needs the performed and expected values in range, so AM-1's 150 is a camera read | assistant/sim/perception.py | c / c / c | none |
| NorTronic price not read: www.norbar.com Cloudflare 403; protorquetools.com refused | price_src; curl | c / c / c | none |
| OAK-FFC 4P $209 (UNVERIFIED extract) | price_src | c / - / - | none |
| Shokz $159.95 (UNVERIFIED extract) | price_src | c / - / - | none |
| Anker $229.99 (UNVERIFIED extract) | price_src | **u** / - / - | fixer search extract 2026-12-05: Anker's US page shows "$229.99 Save $30.00" (implied $259.99), while eufy and soundcore list $229.99. Carried as a CONFLICT and a +$60.00 high |
| calc.sources 0 errors; YAML loads; pytest 1 failure not owned | commands | c / - / c | rerun: see Checks |

## Rule changes

none

## Fixes made

1. **FFC module masses** (sources, major).
   - Records: `mass_g` 4 (UNVERIFIED, possible catalog default), `size_mm` [25, 24] and `ffc_cable_included` (15 cm)
     for both modules, from the docs page HTML catalog.
   - params: `mass.head.ffc_camera_modules` 12 g, derived from the two records; `mass.head.ffc_cables` 12 g ASSUMED
     (FM-2). The head total stays 358 g.
   - design.md: sections 1, 3, 8, 11, 12, 14 and 17.
2. **OAK-FFC 4P external power** (engineering, major). Luxonis's USB guide says "We always recommend externally
   powering your OAK camera, either via: Barrel jack - on devices that have the barrel jack (... OAK-FFC 4P ...)", and
   warns of spikes up to 2 W. The oak-hardware README gives the jack: 5 V ±10%, 5.5 x 2.5 mm.
   - The lead: the DFR0884's second USB-A output, through the second Seeed USB-C to A cable with its USB-C end cut off,
     to a spare 5.5 x 2.5 mm plug from the Jameco 5-pack. Both parts are already bought, so the total is unchanged.
   - DFR0884 load: 9.2 W of 15 W (11.2 W with a spike).
   - Third cable under the goggle seal (FM-1).
   - Centre polarity is not stated, so build step 5 checks it against the Luxonis supply label.
   - FM-8 now logs barrel voltage and DFR0884 current.
   - FM-20 logs the negotiated USB speed.
3. **Picus port is Micro-USB** (engineering, integrity).
   - The second Seeed cable is no longer called the Picus fallback.
   - Record `usb_port` added: Micro-USB, from the third-party README, UNVERIFIED.
   - The Micro-USB cable is listed under "not in any total" (whether one ships with the pipette is not read).
   - Diagram, cable table and section 2 corrected.
4. **Picus mode and unit** (integrity major, engineering major, sources minor).
   - `live_interface` v and src rewritten to separate the two modes, quoting the README's auto-dismissal sentence.
   - `open_driver` and `driver_volume_rounding` gain the mode and unit caveats.
   - `command_timeout_s` is now the motor-move wait.
   - `external_control` quotes both modes.
   - Order conditions (4) unit and (5) semi-automated command added; the host never auto-confirms the prompt.
   - Build step 8 and FM-12: GET_MODEL / GET_NOMINAL_VOLUME / GET_MIN_VOLUME, then a commanded 84.5 uL weighed on the
     lab's own balance (pass 84.0-85.0 mg).
   - New catch 22; params connected_tools[1] note.
5. **IMX378 high price and stock** (sources): price_src, BOM note, order line 9b, a +$33.00 high row, availability
   unknown, open question 6.
6. **Anker price conflict** (sources, unverifiable; fixer extract): price_src CONFLICT, BOM note, a +$60.00 high row.
7. **Budget figures** recomputed in sections 1, 1a, 3 and 12, and in design.md's section 17 table:
   - conflicts-high $9,609.46; margin $390.54; ceiling $1,091.54;
   - risk rows $10,512.36, $10,340.79-$10,924.21, $9,800.14 and $9,649.46;
   - second Picus $10,759.46.
8. **Landed estimate** (integrity): stated in section 1 and catch 16 (nominal $9,273.28; conflicts high $10,333.05,
   over the cap, so the P10 §8 order-day gate applies).
9. **FM-1** (sources): the ±5.0 D test lenses (or a stated departure), and 16 goggles consumed ($486.08 / $754.24).
10. **www.sartorius.com is WebFetch-readable** (sources): refusal text corrected in sections 1, 14 and 17 and in the
    record header and srcs; the Picus 2 and OEM pages were re-read with WebFetch on 2026-12-05.
11. **Voice compliance** (sources, integrity, engineering): tag UNVERIFIED, caveats, non-voice fallback (sections 12
    and 17, params note).
12. **Latency definition and 2.5 Gbps downlink** (sources, integrity): src wording and notes.
13. **Buildability** (engineering):
    - build step 4: board config and camera-to-IMU calibration (Kalibr);
    - catch 21: AF vibration tolerance "Low", quoted from focus-type.md;
    - FM-3 and FM-5 at 15 fps;
    - OV9282 640 x 400 binned mode as an option (record `binned_mode_400p`).
14. **Minor fixes:**
    - min_px note 102 → 89 px;
    - WL-4 weighings 2.62 g / 10.7 g;
    - OV9282 row in the $100 table;
    - Picus mass_g → "not published", plus mass_g_1000ul_model;
    - module-specific min-focus quote;
    - near_focus_lenses src states that densities and geometry are not sourced (still grades 0.5);
    - two more goggle hosts;
    - the section 17 shortfall table now lists every differing row.

## Rejected review points

- **Engineering: "add a bom.csv row" for the OAK 5 V lead, priced from a read page.** The intent is adopted, by
  another route. Neither a Seeed search (WebFetch shows no products on the JS search page; a WebSearch restricted to
  www.seeedstudio.com found only a discontinued jack) nor any other allowed host sells a USB-A to 5.5 x 2.5 mm lead.
  The lead is built from parts already on the BOM instead: the second Seeed cable, now free, and a spare plug of the
  Jameco 5-pack. Hook-up wire stays unpriced, as for the J4012 leads. No unsourced row was invented.
- **Engineering: "add a Micro-USB to USB-A data cable line priced on www.seeedstudio.com".** Not added. No Seeed page
  was read (fixer search budget), the cable serves only the fallback link and bench bring-up, and whether one ships
  with the pipette is not read. It is named as unpriced (the integrity lens's alternative).
- **Integrity alternative: "set qty 2 → 1" on the Seeed cable.** Not applied: the second cable is now the OAK 5 V lead.
- **Sources: "change availability: shipping to unknown and add order sources" for the IMX378.** Applied. The fixer's
  own extract does not confirm "Out of stock" on the Luxonis checkout (it says stock is unclear), so the record keeps
  both readings.
- **Engineering E9: "a belt button" as the non-voice fallback.** A belt button is not on the BOM. The design names a
  headset button event over Bluetooth as the candidate, marked not sourced (FM-11), and FM-17 counts its use as
  non-compliance. That is the same rule without inventing a part.
- **Reviewer-side claim: "R-SNS-5 evidence 0.67" (worker's ee48086 figure) as a design property.** Not a design
  issue: on HEAD 81aafc4 it is 0.50, because both kinds tags stay UNVERIFIED as the plan requires. It is explained in
  the shortfall table, not changed.

## Checks

All from `/home/user/windshield-ARHUD/arglasses/`.

- `python3 -m calc.sources`: **0 source errors; 1 warning; 707 data records.** The warning is
  `assistant/sim/model.yaml inject_p` (not this item's).
- YAML: `yaml.safe_load` passes on `data/hifi-parts.yaml` and `designs/hifi/params.yaml`.
- bom.csv:
  - every row has 9 columns;
  - the header equals ee48086's (item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes);
  - 30 rows, total $8,623.90.
- `python3 -m pytest -q`: **796 passed, 1 failed** (working tree, 2026-12-05). The failure is eval/test_sources.py::test_url_and_placeholders
  (`assert 0.0 == 0.5` at line 9). That file is in eval/, not this item's; the P11(c) change in calc/sources.py makes
  `check("UNVERIFIED: forum post")` return 0.0. No test fails in this item's files.
- P11(b) check script (the 10 lines in design.md section 17;
  `PYTHONPATH=. python3 /tmp/claude-0/s/889169790501/scratchpad/fix/p11b_check.py`):
  - script output: `R-SNS-5 under P11(b): 2 [('norbar-nortronic-43536', ..., ['torque_ftlb']), ('sartorius-picus-2-lh-747041', ..., ['pipette_volume'])]`;
  - `calc.metrics.connected_tools(load_params('hifi'), load_bom('hifi'))` gives count 2, both counted at 0.5,
    skipped [].
- **Private sim/score, HEAD 81aafc4.** Method: `git archive HEAD arglasses` with this item's four files overlaid
  (after) or ee48086's (before); `ARGLASSES_OUT` private; `python3 -m assistant.sim.run --tier hifi --runs 100 &&
  python3 -m eval.score --quiet`.
  - before: **58.5 / 89.2 / 49.1% (10/79)**, $9,414, no hard fail;
  - after: **60.8 / 91.6 / 51.2% (12/83)**, $8,624, no hard fail;
  - R-BUD-1 derivation: "landed est. $9,273.28 = parts $8,623.90 + shipping $0.00 (0 of 0 lines read) + tax $649.38
    at 0.0753";
  - sim_hifi.json step_delay_s 20.4, step_delay_src "design ai.channels.step.delay_s
    (data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s)".

  Rows, before → after (value / credit / evidence):

  | Row | Before | After |
  |---|---|---|
  | BOM grade | 0.68 | 0.69 |
  | R-SNS-1 | 20.2 / 1.00 / 1.00 | 16.8 / 1.00 / 1.00 |
  | R-SNS-2 | yes / 1.00 / 0.75 | yes / 1.00 / 1.00 |
  | R-SNS-5 | 2 / 1.00 / 0.50 | 2 / 1.00 / 0.50 |
  | R-SAF-1 | yes / 1.00 / 0.50 | yes / 1.00 / 0.50 |
  | R-WER-1 | 380 / 0.10 / 0.31 | 358 / 0.21 / 0.33 |
  | R-WER-2 | 2.22 / 0.61 / 0.32 | 2.34 / 0.67 / 0.42 |
  | R-AI-1 | 479 / 0.70 | 413 / 0.78 |
  | R-AI-2 | 1,184 | 1,155 |
  | R-AI-4 | 0.845 / 0.86 | 0.868 / 0.92 |
  | R-AI-5 | 0.773 / 0.83 | 0.831 / 0.96 |
  | R-AI-6 | 0.61 | 0.63 |
  | R-AI-7 | 3.61 | 3.67 |
  | R-AI-8 | 0.796 / 0.74 | 0.851 / 0.88 |
  | R-AI evidence | 0.36 | 0.37 |

- **Private sim/score, ee48086 (fixer files):** 61.9 / 91.6 / 53.0% (18/83), no hard fail. Before, per the worker
  and reproduced by the engineering lens: 59.4 / 89.2 / 50.6%.
- **Shortfall per row** (after design, ee48086 → 81aafc4):
  - R-AI-4..8 evidence 0.43 → 0.37;
  - R-AI-2 0.67 → 0.58;
  - R-AI-1 0.50 → 0.46;
  - R-SNS-5 0.67 → 0.50;
  - R-WER-2 0.50 → 0.42;
  - R-WER-1 0.35 → 0.33;
  - R-DSP-2 0.62 → 0.75 (up);
  - R-DSP-6 target 0.6 → 0.548 (credit unchanged).

  All are scorer changes: the P2(b) ladder cap, P11(a)/(b) and the requirements audit. The design's values are
  identical on both scorers.

## Issues left

1. **B-29(a): the simulator reads `ai.policy.label_matcher` and `value_parser`.** Acceptance: sim_hifi.json reports
   both, and WL-1 mm_water 422 / 42.2 shows as a silent confirm under fit.
2. **Picus 2 command interface (order condition, FM-12).** Get Sartorius's semi-automated command form, the LH-747041
   command unit and whether 0.1 uL volumes are accepted, in writing or from the API Integration Manual. Acceptance:
   data/hifi-parts.yaml#sartorius-picus-2-lh-747041 gains sourced specs for the semi-automated command, the volume
   unit and the increment; FM-12's gravimetric 84.5 uL check passes (84.0-85.0 mg).
3. **IMX378 AF price and stock.** Acceptance: `#luxonis-oak-ffc-imx378-af.price_src` is a read URL, or an UNVERIFIED
   extract of the AF listing, and availability is a single sourced status; the BOM line no longer grades 0.
4. **FFC module and cable masses (FM-2).** Acceptance: `mass.head.ffc_camera_modules` and `ffc_cables` cite
   measurements or a per-module datasheet mass, and the 12 g ASSUMED cable leaf is gone.
5. **OAK-FFC 4P 5 V lead.** Polarity, reach and voltage under load (build step 5, FM-8). Acceptance: the barrel
   polarity is recorded from the Luxonis supply label, and the barrel voltage under VLM + YOLO load is 4.5-5.5 V.
6. **Goggle Z87+ / D3 marking read (R-SAF-1 evidence).** Acceptance: `#uvex-stealth-otg-s3970hs.z87` cites a read
   maker or reseller page with quote, tool and date, and no UNVERIFIED tag (needs a host allowlist, for example
   sps.honeywell.com or ca.pipglobal.com).
7. **B-67: lab quote for the FM-1 Rx-lens-carrier screen.** 4 HM + 12 HV at 76.2 m/s on dummies, with ±5.0 D test
   lenses or a stated departure, plus 16 goggles. Acceptance: a quoted price in
   data/eye-protection-integration.yaml#eyepro-z87-test-labs and in design.md section 8.
8. **Landed gate at conflicts high ($10,333.05 > $10,000).** Acceptance: a dated order-day checkout copy per P10 §8,
   or the user's ruling on the landed scope (B-53).
9. **Out-of-scope remainders (plan section E):**
   - OCR detector input size;
   - LCD or seven-segment recogniser;
   - 1080p60 / ROI mode latency;
   - bank cables;
   - the DM-ADTTR-019 HDMI connector;
   - the 15 W mode (FM-20);
   - late warp;
   - a connected pH meter (B-65);
   - registration software (cycle 4);
   - anything under build/, assistant/, calc/ or eval/.

   Each acceptance is as in its backlog entry.

## Follow-ups

- **Integrator:** change eval/test_sources.py:9 to `assert check("UNVERIFIED: forum post")[0] == 0.0`, per the P11(c)
  rule in calc/sources.py (grading-hygiene item). Acceptance: `python3 -m pytest -q` is green.
- **Integrator:** rerun HiFi into eval/ on HEAD. Expected about 60.8 / 91.6 / 51.2% for rev 2 on the 81aafc4 scorer.
- **Camera-read pipette volumes:** a counter-separator detector or pipette model identification for WL-1 422 and
  1,056 uL. Acceptance: bench/LOOKALIKE.md reports the 422 / 42.2 silent-confirm rate below 100% with the chosen
  method.
- **FM-20 / FM-10 (builder, B-49):** stream the IMX378 at 4056x3040 / 15 fps and two OV9282 at 15 fps over the 2 m
  cable and adapter while Qwen3-VL-4B runs, logging the negotiated USB speed. Acceptance: a measured capture-to-host
  latency replaces latency.fast.transfer 123.4 ms.
- **FM-9 / FM-16:** OCR on 2 mm labels while walking and during wrench use, for the AF vibration risk (catch 21).
  Acceptance: OCR ≥ 0.82 per frame in motion, or the -FF fallback is evaluated.

## Open questions

- **Picus 2.** Does Sartorius offer a semi-automated command in which the pipette waits for the user's trigger? What
  is the LH-747041's command volume unit, and does it accept 0.1 uL? Does the completed-action report carry the
  volume? Will the OEM team supply the API Integration Manual? Does a Micro-USB cable ship with it? What is the current
  US price ($1,170, $1,310.19 or $1,716.04)? pipette.com and shop.sartorius.com refuse the proxy; www.sartorius.com is
  readable with WebFetch but shows no price.
- **IMX378 AF.** What does the AF module cost, and is it in stock (A00358: $79.99 at Luxonis, Newegg $117.99)? Hosts
  that would verify: shop.luxonis.com, checkout.luxonis.com, store.roboflow.com, www.newegg.com.
- **Anker A110A.** Is the US regular price $229.99 or $259.99? www.anker.com is refused.
- **Goggle marking.** Does the delivered Uvex S3970HS (or S3970HSF) carry Z87+ and D3 marks? Hosts that would verify:
  sps.honeywell.com, safety.honeywell.com, www.pipglobal.com, us.pipglobal.com, ca.pipglobal.com,
  automation.honeywell.com, www.uline.com, www.motion.com.
- **OAK-FFC 4P jack polarity.** What is the barrel jack's centre polarity? The oak-hardware README does not state it.
  The schematic on GitHub (repos/luxonis/oak-hardware) could not be listed: `gh api` access to that repo is not
  enabled in this session.
- **FM-1 dummies.** Will the test lab and the site safety officer accept dummies carrying the real -2.00 D eye-side
  lens instead of the standard's ±5.0 D test lenses?
