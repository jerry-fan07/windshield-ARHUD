# Cycle 4 item lofi-order-killfacts: LoFi order-week kill-fact check (G2 onboarding and firmware, shared Pi 5 radio, U6248 autofocus and supply, priced Z87.1 §9.10 wear-gate route)

Fixer report, 2026-12-05. Role: researcher (side item). Backlog: B-53(1), B-67.

## Summary

The fixer checked every refuted claim and every red-team problem against the primary files. All three lenses were
largely right. Two of their proposed fixes were wrong in detail and were corrected (the M3 driver path, and the
attribution of the "lens haze" quote).

Changes that move the order decision:

- **Dongle budget.** Under design.md §5b, each line goes at the highest named-seller price seen. A fitted USB BLE
  dongle therefore takes the worst case to **$1,006.49-1,015.26**, over $1,000. The worker's "$2.74 of headroom" mixed
  an order price with the worst-case basis. The dongle stays off the order sheet, and fitting it needs a named cut.
- **Camera kit (C).** Arducam's own IMX708 page recommends U6279, not U6248. Order line (C) is now
  "unknown, not a hold for the other 13 lines": order line 6 once Arducam names the CM3 kit in writing. If that kit is
  the up-to-10 m one, the worst case is $1,014.52.
- **G2 connection parameters.** The community map lists them (interval 7.5-30 ms, 2000 ms supervision timeout). M1
  now runs worn, with the camera streaming, and has ASSUMED pass lines.
- **Corrected quotes.** Three misread or misattributed quotes are fixed: the Even account "precondition", the
  Z87.1-2025 change text, and the g2flash update sentence.

Nothing found kills the order. The four go/hold/unknown lines are now:

- (A) unknown, not a hold;
- (B) go;
- (C) unknown, not a hold for 13 lines, with line 6 waiting on Arducam's written answer;
- (D) go for purchase, route cost unknown.

## Files

- `/home/user/windshield-ARHUD/arglasses/research/lofi-order-risks.md` (summary 149 words; sources [1]-[66], 4 added: [63]-[66])
- `/home/user/windshield-ARHUD/arglasses/data/lofi-order-risks.yaml` (18 records; 147 specs, 137 before the fixer)
- `/home/user/windshield-ARHUD/arglasses/cycles/c004/lofi-order-killfacts.md` (this report)

No other file was edited. The orchestrator's WIP snapshot commits (latest d810b6b, 2026-12-05 07:08) already include
the two item files, so `git diff HEAD` on them is empty. The fixer ran no git write command.

## Claims

Verdicts are listed per lens as S (sources), E (engineering) and I (integrity): C = confirmed, R = refuted,
U = unverifiable, — = the lens did not rule.

| Claim | Source | S / E / I | Fix applied |
|---|---|---|---|
| Even's API was seen offering G2 2.5.0.14 (4,591,169 B) on 2026-12-04 and 2.4.1.4 on 2026-11-19; offers depend on the app version (minAppVer) | raw.githubusercontent.com rayriffy/even-g2-thai docs/rebases/2.5.0.14.md, 2.4.1.4.md, docs/firmware-rebase.md (third-party record, UNVERIFIED) | C / C / C | "offered on" → "seen offered on". The date is when a third party queried the API, not a release date (yaml `newest_offered_date`; md rows A, summary, §2a proposal) |
| Newest firmware any host states support for is 2.4.0.24; the gateway states v2.2.20 and has no version gate | even-g2-js README l.49; gateway README l.11 and client.py l.1956-1959 @ea00f2b | C / C / C | none |
| Gateway sends an onboarding skip on every connect and reports both temples' firmware in GET /api/status | gateway @ea00f2b client.py, onboarding.py, constants.py, API.md | C / C / C | Marked the docstring quote as a translation from Japanese (fixer re-read). The readout fills only after the right temple answers the device-info request: last init step, right temple only (client.py l.290-297, 582, 906), repeated every 10th heartbeat (l.952). Listed the other state writes on every connect (l.515-582, 870-906) |
| Even's first run is app + account; app pairing fails if no account is linked; the app checks firmware right after pairing; the update needs the case and > 50% | hub.evenrealities.com quickstart and support.evenrealities.com articles (extracts) | U / U / **R** | The support article covers a failure case on a first-time add; it does not state a precondition (fixer search confirmed: "G2 cannot be found during setup", re-pair fixes). Spec renamed `app_pairing_needs_linked_account` → `app_pairing_failure_first_add` (no other file referenced it); md row and "New since" item 3 reworded. Added the stale-firmware clause to `app_checks_firmware_after_pairing` and to the Reading |
| No Linux/Pi text run on stock firmware has been published | scout 1 README reads | U / U / U | Added ithinkthisiscool/even-g2-protocol (bleak + dbus-fast, BlueZ fast path; no firmware or run stated; fixer read) to `lofirisk-community-hosts-firmware` and source [63]. The absence still holds |
| even-g2-rs filters 5401 only inside service 6E400001 (CONFLICT with gateway and i-soxi) | even-g2-rs bluez.rs l.15, 161-170 | C / C / C | none |
| Pi 5 BT and Wi-Fi share one CYW43455 with btc_mode=1 | bcm2712-rpi-5-b.dts; brcmfmac43455-sdio.txt | C / C / C | none |
| Bleak: "may be due to wifi interference on the chip level"; rfkill test; USB adapter; first powered adapter | bleak troubleshooting.rst, manager.py | C / C / C | none |
| G2 mic stream is 100 LC3 frames/s and 32 kbit/s per streaming temple | gateway example_pcm_record.py (arithmetic) | C / C / C | Added the ithinkthisiscool README's "205-byte microphone data bursts": about 5 frames per notification, about 20/s (inference). Added that the gateway drops identical notifications (client.py l.1965-1982) |
| Linux LE defaults: 100% duty discovery/connect scan, 30-50 ms interval, 420 ms timeout | hci_core.h, hci_core.c, bluez main.conf | C / C / C | none |
| The G2's requested connection parameters are not published (ASSUMED) | — | — / **R** / — | Replaced with the i-soxi map's "Connection Parameters" (7.5-30 ms, latency 0, 2000 ms, MTU 512), re-read by the fixer (ble-uuids.md l.43-50); UNVERIFIED, btmon confirms. Added the 4-6.7x connection-event arithmetic and the 2000 ms vs 420 ms timeout to the Risk paragraph |
| TP-Link UB500 $12.99 B&H, $19.99-22.22 elsewhere; $2.74 of headroom left at $12.99; $4.76 over at $20.49 | search extracts; design.md §5a | **R** / C (arithmetic; flagged $22.22) / **R** | Under §5b the worst price is $22.22 (Barcodes Inc) to $30.99 (Staples US; seen by two lenses and in a fixer search). New `worst_case_headroom_after_dongle_usd` [-15.26, -6.49] (worst case $1,006.49-1,015.26). Added `order_price_headroom_after_dongle_usd` 34.57 ($47.56 − $12.99; order total $965.43). Updated md summary, mitigations cost cell, budget bullet, M1 proposal (a named cut), table E (d) and Implications |
| Pi 5 RTL8761BU "-110" failure fixed by an RP1 firmware update (issue closed 2024-11-10) | github.com raspberrypi/linux#6141 | C / C / C | none |
| A USB 2.0 dongle plus the fan is at most 560 mA, under 600 mA | power-supplies.adoc; composite.c | C / C / **R** | Reworded to "about 560 mA at the fan's typical draw". 60 mA is the official case fan's typical figure, a proxy for the Active Cooler, whose maximum and inrush are unpublished. Not an upper bound (yaml src, md bullet, table E) |
| Arducam lists U6248 with V3 and Pi 5, no configuration; no autofocus test published | docs.arducam.com Ethernet-Extension-Kit (fixer re-read: U6248 section lists V3 and IMX708) | C / C ("nothing contradicts it" overstated) / C | Order line (C) and table E (b)/(c) rewritten (see Fixes 6) |
| The CM3 VCM (dw9817, 0x0c) shares the sensor's I2C bus and regulator | imx708.dtsi | C / C / C | Corrected the M3 probe check: driver name `dw9807` (see Rejected points) |
| imx708 2-lane 450 MHz in all modes; 14.35 fps full-res (1.714 Gbit/s), 56.02 fps binned | imx708.c mode table (arithmetic) | C / C / C | Noted that rpicam reports 56.03 (rounding), citing `data/sensing-compute-power.yaml#rpi-camera-module-3` |
| U6248 draw and hot-unplug tolerance unpublished; Arducam says power off before connecting; libcamera timeout and recovery; autosuspend 5000 ms | docs.arducam.com CSI-to-LAN-Kit; pipeline_base.cpp; imx708.c | C / C / C | Relabelled the power-off quote as from Arducam's "ToF Camera & CSI-to-LAN Kit" guide (fixer re-read title); the U6248 page states no connect procedure |
| RobotShop US $58.74 with a restock notice; Arducam $49.99 for an unclear SKU; The Pi Hut GBP 48 against GBP 60 (CONFLICT) | search extracts | U / U / C | Restock notice: in two of three extracts; RobotShop JP "Only 1 unit left" added. Arducam $49.99 page title is U6248's product name. Pi Hut: both extracts (GBP 48 / 60) recorded as CONFLICT; the record's GBP 60 stays. Data-owner follow-up reworded; lofi-parts.yaml already records the restock notice |
| Arducam docs conflict: U6279 is described as for Jetson Orin, but its slug and the IMX708 page call it the CM3 kit | docs.arducam.com kit and IMX708 pages | C / C / C | Added `u6248_retail_titles_name_v3` (CONFLICT) and `cm3_kit_substitution_worst_case_usd` 1014.52. Caveat on the 2023-05-25 vendor note: it may announce U6279 (image paths 2023/05 vs 2022/03, fixer read); now UNVERIFIED |
| B0091 CSI-to-HDMI supports V3/IMX708 and Pi 5 at 3-5 m; V3Link has only an IMX219 release | docs.arducam.com search_index.json | C / C / C | none |
| Cadex EN 168 headform is quote-only; no lab publishes a per-test §9.10 price | extracts; data/lofi-first-article-kit.yaml | U / U / U | none |
| Nearest published lab fee is ICS $360/$455 per model; $396.00-500.50 with SEI's 10% | SEI/NOCSAE ND045-17, ND035-11 (extracts) | U / U / U (unit CONFLICT) | The fixer's search extract confirms per-size tables and an unclear lab mapping for $360. Spec now a text value tagged CONFLICT; surcharge range [357.5, 500.5] (325 x 1.1 to 455 x 1.1). md row D, route 2 and table E updated |
| Z87.1-2020 §2.3.3, §2.3.4 and the §2.4 interpretation route | law.resource.org Z87.1-2020 PDF | C / C / C | none |
| Z87.1-2025 released 2026-01-08 with "Updated testing language for impact resistance, lens haze, and minimum coverage requirements" (cited to the ISEA post) | safetyequipment.org | **R** / — / **R** | Fixer read both pages via the WordPress API. The post says "Updated performance language for impact testing, lens performance, and minimum coverage"; the "lens haze" sentence is on https://safetyequipment.org/eye-face-protection-standard/ (modified 2026-11-13). Both quotes are now attributed in the yaml src and notes, md row D, the next-steps bullet and source [53] |
| The wear gate blocks bench and aircraft use, not purchase | design.md §6 step 9 | C / C / C | none |
| Baseline: 14 lines, $952.44, worst $984.27, headroom $15.73 | design.md §5a/5b | C / — / — | Added the $47.56 order-price headroom. Noted that a concurrent item is revising design.md to rev 1.3, with unchanged totals on re-read |
| Checks: calc.sources 0 errors; YAML 18 records | repo | — / — / C | Re-run (see Checks) |

## Rule changes

none

## Fixes made

1. **Dongle worst case (S, E, I).** Recomputed under design.md §5b: worst case $1,006.49 at $22.22 (Barcodes Inc) and
   $1,015.26 at $30.99 (Staples US). Added the order-price headroom of $34.57. The summary, section B, the M1 proposal
   (named cut), table E and Implications now match. The notes add the $3.59 cord 222 contingency, which competes for
   the same headroom.
2. **G2 connection parameters (E).** `g2_requested_conn_params` now holds the community map (UNVERIFIED). Added
   `conn_event_rate_vs_kernel_default` (arithmetic 4-6.7x) and `worn_link_margin` (ASSUMED, M1 worn). The Risk paragraph
   and open question 8 were updated, and open question 9 (body shadowing) was added.
3. **M27 step-1 proposal (E, I, S).**
   - (1a) wakes the unit with the case closed then opened, and falls back to USB power.
   - (1b) reads DIS 0x2A26 if present.
   - (1c) records whether a factory version was read.
   - (1d) warns that the gateway drops duplicate notifications, so notifications are counted in btmon.
   - (1e) runs even-g2-js in Chrome on a laptop. Raspberry Pi OS Lite has no browser, and Web Bluetooth needs the
     browser's device picker.
   - (1f) records the installed version before any update.
4. **Gateway record (E).** `auth_payload` added (no account- or key-derived field; dev_settings.py l.10-22).
   `connect_sequence` now lists all writes, and `phone_preparation` quotes the README exactly. `firmware_readout_without_app`
   states when the fields fill. The skip_onboarding docstring is marked as translated from Japanese.
5. **First setup (I, S).** Spec renamed to `app_pairing_failure_first_add` and reworded as a failure case, not a
   precondition. The stale-firmware clause was added. `shipping_mode_wake` now records both extract versions. The md
   Reading now weighs the stale-firmware statement against the factory-firmware route.
6. **Camera (E, S, I).**
   - Order line (C) is now "unknown (which SKU, autofocus, supply); not a hold for the other 13 lines". Line 6 is ordered
     once Arducam names the CM3 kit in writing; at Newegg's $88.99 for the 10 m kit, the worst case would be $1,014.52.
   - Table E (b) is no longer "go (unknown until tested)".
   - The 2023 vendor note is caveated, `u6248_retail_titles_name_v3` (CONFLICT) was added, and
     `cm3_kit_substitution_worst_case_usd` was added.
   - The supply specs were rewritten with all extracts.
7. **M3 proposal (S, E).** The probe check now uses `/sys/bus/i2c/drivers/dw9807/` plus a dmesg check for dw9807 I2C
   failure lines after the run. The autofocus targets moved to 150 mm and 400 mm (LensPosition about 6.7 and 2.5), away
   from the 10 cm minimum-focus end stop. New spec `vcm_driver_and_logging`, source [66].
8. **Camera as a radio source (S).** The fixer read the Camera Module 3 RFI note in raspberrypi/documentation
   (camera-module-3.adoc l.27) and the imx708 `link-frequency` options in the overlay README. Added specs
   `cm3_csi_rfi_statement` and `link_frequency_options_mhz` and an md row. The M1 proposal now runs with the camera
   streaming, with a `link-frequency=447000000` retry.
9. **M1 pass lines (E).** Proposed pass lines: 0 temple disconnects in 30 min and LC3 frames ≥ 99/s in every minute.
   Both are ASSUMED thresholds; the designer replaces them with a Vosk frame-loss tolerance.
10. **Fees (S, I).** ICS fee spec tagged CONFLICT and described per size with an unclear lab mapping; the surcharge
    range is now $357.50-500.50.
11. **Z87.1-2025 quote (S, I).** Both ISEA quotes are now attributed to the right page (yaml src and notes; md rows,
    bullet and [53]).
12. **Absence srcs to ASSUMED (I).** `pi5_combined_load_measurement_published`, `marketplace_headform_price` and
    `sei_guidance_found` now carry ASSUMED srcs that name their replacement (CYCLE.md P11(c)/P15).
13. **560 mA (I).** Stated as typical, not an upper bound.
14. **g2flash (I).** The full quote now carries its scope: it is said of units running custom firmware.
15. **Small fixes.**
    - The power-off quote is labelled as from the ToF guide (S, I).
    - 56.03 is noted as rpicam's rounding (S).
    - Route 1 now names the retail mannequin head as unpriced, ASSUMED (E), and open question 16 was added.
    - Order line (A) carries the used-unit refund risk from research/g2-display-path.md (I).
    - Implications no longer say that lofi-parts.yaml lacks the restock notice (E).
16. **Disclosure.** A fixer row was added to "Hosts tried". Open questions were renumbered 1-18.

## Rejected review points

- **Sources lens, M3 fix: `ls /sys/bus/i2c/drivers/dw9807-vcm/`.** Wrong directory. The i2c driver's `.name` is
  `"dw9807"` (dw9807-vcm.c line 446), so sysfs lists `/sys/bus/i2c/drivers/dw9807/`. Binding also proves nothing about
  the I2C path through the kit, because probe performs no I2C transfer (l.319-385). The applied check adds the
  driver's own failure lines ("I2C write CTL fail", l.176, written when the camera regulator switches on, l.204-226) and
  the visible focus change.
- **Integrity lens, "'lens haze' appears nowhere in the source".** True only of the release post. The fixer read the
  phrase verbatim on ISEA's standard page, https://safetyequipment.org/eye-face-protection-standard/ (WordPress API,
  modified 2026-11-13). The paraphrases "ISEA says 2025 updated the minimum-coverage testing language" are therefore
  supported. They were kept with the correct attribution, not replaced with the post's wording.
- **Sources lens, dongle range [-4.76, -15.26].** −4.76 uses Newegg's $20.49. Under §5b the worst price is the highest
  qualifying one, and Barcodes Inc's $22.22 is higher, so the low end is −6.49. Newegg's seller is not shown, so §5b
  may exclude it anyway.
- **Integrity lens, dongle v −6.49 only.** Not adopted as a single value. Staples is a first-party US retailer and its
  $30.99 appears in two red-team extracts and the fixer's search, so the range [−15.26, −6.49] is kept. Both ends are
  over $1,000, so the order effect is the same.
- **Engineering lens, (1c) "no version is recorded" if init fails.** Partly. The heartbeat loop re-requests device info
  every 10th heartbeat while the right temple is connected (client.py l.952), so a version can still arrive after a
  stalled init. The applied text says the readout fills only when the right temple answers, and asks M27 to record
  whether it did.
- **Engineering lens, "design.md kill fact b's 56.03 fps is a rounding slip in the design".** Not a slip: 56.03 is
  what `rpicam-hello --list-cameras` prints (`data/sensing-compute-power.yaml#rpi-camera-module-3`). Both are noted.
- **Integrity lens, shipping mode "(battery isolated)".** Not adopted. No extract the fixer could see states battery
  isolation. The close-then-open step was recorded as the red team's extract.
- **Engineering lens, "hold line 6".** Adopted in substance, as "order line 6 once Arducam names the CM3 kit in writing
  (or the order-day page read settles it)". This is not a hold on the whole order, and the docs' U6248 section does
  list V3 and IMX708.

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/lofi-order-risks.yaml` → loads; 18 records,
  147 specs.
- Spec-shape script → ids unique; every spec has exactly {v, src[, tag]}; every src starts with http, UNVERIFIED or
  ASSUMED; ASSUMED tags and srcs agree; `bad = []`.
- Note reference check → every [n] cited in the body exists in Sources ([1]-[66], none unused). Every
  `data/<file>.yaml#<id>[.<key>]` and every `lofirisk-*[.key]` reference resolves.
- Summary length → 149 words (limit 150).
- `cd /home/user/windshield-ARHUD/arglasses && python3 -m calc.sources` → `0 source errors; 1 warnings; 749 data
  records`. The warning is assistant/sim/model.yaml inject_p, not this item's file.
- `python3 -m pytest -q calc/` (the tests that load data/ and research/) → `348 passed in 283.07s` (exit 0, run 2026-12-05 after all edits). No Python changed, so the
  full suite was not run. An earlier foreground run hit the 580 s timeout while other agents' tests were running.
- Private ARGLASSES_OUT sim/score check: **not run**. This item changes no design, no params, no BOM and no sim
  model, and it has no direct score effect (the item's expected effect). There are no score numbers to report.
- `git status --short` → no entry for the item's files. The orchestrator's WIP snapshot commits hold the current
  content, so `git diff HEAD` on the two files is empty. Other agents' modified files are listed and were not touched.
- Web searches used by the fixer: 3 of 4 (TP-Link UB500 Staples price; SEI ND045-17 fee schedule; Even support
  "App And G2 Connection Failure").
- Hosts the fixer fetched:
  - raw.githubusercontent.com: 200.
  - github.com: a git sparse clone of raspberrypi/documentation, to locate camera-module-3.adoc.
  - docs.arducam.com: 200.
  - safetyequipment.org: 200 (WordPress API). The BRIEF and the item's scout question list it as allowed. B-53 names it
    only among hosts to allow; it is not refused. The worker had avoided it.
  - No B-53 refused host was fetched by the fixer.
- **Acceptance (4), read literally, is not met at item level.** Scout 1 retried hub.evenrealities.com and
  support.evenrealities.com, both refused. Scout 2's datasheets.raspberrypi.com request redirected to
  pip.raspberrypi.com. The worker and the fixer fetched none of them. This is disclosed in the note's "Hosts tried"
  section. Acceptance (1), (2), (3), (5) and (6) are met.

## Issues left

1. **Designer (lofi), next cycle: apply the proposed procedure edits** from research/lofi-order-risks.md:
   - M27 step 1 (1a)-(1g);
   - M1: three radio conditions, worn, camera streaming, pass lines, link-frequency retry, named cut if a dongle is fitted;
   - M3: the dw9807 check, LensPosition at 150 and 400 mm, a 10 min full-res run;
   - M17: recovery and bank meter;
   - §5d items 1 and 4;
   - the §2a firmware sentence.

   Acceptance: design.md §8 rows M27, M1, M3 and M17 contain the steps; §2a cites
   `data/lofi-order-risks.yaml#lofirisk-g2-stock-firmware-offers`; `python3 -m calc.sources` reports 0 errors.
2. **User (B-53(1)): settle the CM3 kit SKU before ordering line 6.** Ask Arducam in writing whether U6248 or U6279 is
   the Raspberry Pi Camera Module 3 kit. On order day, read RobotShop's U6248 page and
   https://www.arducam.com/product/15-meter-cable-extension-kit-2/ for stock. Acceptance: a dated written answer, or a
   dated page read, recorded in `data/lofi-parts.yaml#arducam-lan-extension-kit-u6248`. If the answer is the up-to-10 m
   kit, a designer item names a cut that keeps the §5b worst case ≤ $1,000; it is $1,014.52 without one.
3. **Designer or analyst: source the M1 pass thresholds.** The ≥ 99 LC3 frames/s and 0 disconnects in 30 min are
   ASSUMED. Measure the frame-loss rate at which Vosk still recognises the LoFi command words (bench, recorded audio
   with dropped 10 ms frames). Acceptance: the M1 thresholds cite a bench result or a data record; the proposed text
   loses its ASSUMED tag.
4. **Data owner of data/g2-display-path.yaml: refresh the firmware version.** Set
   `g2path-community-ble-path.current_consumer_firmware` to the 2.5.0.14 offer seen on 2026-12-04 (UNVERIFIED, citing
   the even-g2-thai record or `data/lofi-order-risks.yaml#lofirisk-g2-stock-firmware-offers`). Acceptance: the record
   names 2.5.0.14 with a src; calc.sources reports 0 errors.
5. **Data owner of data/lofi-parts.yaml: record the Pi Hut conflict.** Two 2026-12-05 extracts disagree (GBP 48
   "only 4 left" and GBP 60 "Only 6 units left"). Keep GBP 60 until read. Acceptance: the spec carries a CONFLICT tag
   naming both, or a dated read.
6. **User (B-67, B-71): price the wear-gate routes.**
   - Buy the Z87.1-2025 text ($65).
   - Request written quotes from Cadex (EN 168 medium headform, lead time) and from ICS, Colts and Intertek (one-device
     §9.10 on G2 + OG110AF).
   - Record a dated retail price for a mannequin head and the site safety officer's written answer on route 1.

   Acceptance: dated quotes replace the ASSUMED specs `lofirisk-z87-headform-price.dated_headform_price_usd` and
   `lofirisk-z87-lab-route.dated_lab_quote_usd`.
7. **Environment and user: allow the verification hosts.** Allow hub.evenrealities.com, support.evenrealities.com,
   www.arducam.com, www.robotshop.com, www.staples.com, www.barcodesinc.com, assets.contentstack.io, www.seinet.org and
   www.infineon.com. Acceptance: each answers 200, and the matching UNVERIFIED or CONFLICT specs in
   data/lofi-order-risks.yaml are re-sourced as read (or ASSUMED is replaced).
8. **Workflow owner: list the refused hosts in scout prompts (acceptance (4) process gap).** Scout prompts in
   `cycle/item.workflow.js` should list the B-53 refused hosts, and the redirect datasheets.raspberrypi.com →
   pip.raspberrypi.com. Acceptance: the cycle-5 scout prompt text contains the list, and no cycle-5 item report
   discloses a scout fetch of a B-53 refused host.

## Follow-ups

- Designer (lofi): apply the edits in issue 1. This is the main value of this note for the order.
- User on order day: settle the SKU (issue 2), read the store listing for the Even app version (open question 4), and
  keep the Even app off every phone until M27 step 1 has run.
- Data owners: issues 4 and 5 (report only; not edited here).
- User: the wear-gate quotes and purchases in issue 6.
- Integrator: rule on acceptance (4). It holds for the worker and the fixer, not for scouts 1 and 2 (disclosed).

## Open questions

1. Can a G2 A that has never met the Even app be driven by men-g2-ble-gateway after its onboarding skip, and which
   firmware does it ship with? (M27 (1c)-(1d))
2. Can the post-pairing firmware update be declined, and is Even app 2.5.0 in the stores so that a store app pushes
   2.5.0.14?
3. Is the 5401 write characteristic inside service 6E400001 on hardware (even-g2-rs)? (M27 (1b))
4. Does BlueZ accept the G2's community-mapped 7.5 ms interval and 2000 ms timeout? Does BT still time-share with
   5 GHz WLAN on the CYW43455 (datasheet §5.9)? (M1 btmon)
5. How much body loss is there between the belt-pouch Pi and the temples? (M1 worn)
6. Is U6248 or U6279 the CM3 kit? Does the 2023-05-25 Arducam note refer to U6279? What are U6248's Tx/Rx draw and
   hot-unplug behaviour? (Arducam in writing; M3, M17)
7. Does any Camera Module 3 CSI harmonic at 450 MHz reach 2.4 GHz? (M1 with the camera streaming, link-frequency
   447 MHz retry)
8. Does Z87.1-2025 change the §9.10 method or the Annex B headform? What do the Cadex headform and a one-device lab
   §9.10 test cost?
