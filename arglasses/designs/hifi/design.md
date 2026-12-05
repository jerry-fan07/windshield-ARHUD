# HiFi rev 1.1 "Bench-Ramp": a buildable binocular design for $9,414

This is a binocular see-through head unit and a belt computer. It uses:

- two DisplayModule DMGTX0068WUNA 50° array-waveguide engines;
- a -2.00 / +2.00 D push-pull lens pair, both **AR coated** (rev 1.1), which puts the overlay at the 45 cm work distance. The eye-side lens is polycarbonate (or Trivex), so it also shields the eye from the glass waveguide;
- an OAK-D SR global-shutter stereo camera with an IMU, which tracks AprilTags on the plate or fixture;
- an IMX519 16 MP autofocus camera for reading labels;
- a Jetson Orin NX belt unit (owned reComputer J4012), which runs detection, OCR, ASR and a Qwen3-VL-4B VLM fully offline;
- two worn 99.75 Wh banks, ORed for hot swap;
- a certified Uvex Stealth OTG Z87.1 goggle over the whole head unit. A gray goggle of the same model is swapped in before going onto the ramp;
- two live connected tools: a Norbar NorTronic 43536 BLE torque wrench and a Sartorius Entris II BCE323I-1S balance (rev 1.1, replaces the Mettler ME203E).

Every number below is graded in `designs/hifi/params.yaml`. FM-n refers to the numbered first measurements in section 11. Section 1a is the order sheet. Section 15 lists what the cycle-1 red-team fix changed; section 16 lists what cycle 2 (rev 1.1) changed, including the cycle-2 red-team fixes, and its before/after scores.

## 1. Budget (market price, owned items included)

The ramp dimmer, the on-prem VLM host and the eye tracker are deliberately $0 (see section 3). Every line is in `designs/hifi/bom.csv` and cites a record in `data/`; the order sheet (section 1a) gives vendor, SKU, URL, stock and lead time per line.

| Group | Parts (BOM lines) | USD | Price grade |
|---|---|---:|---|
| Optics pair | 2x DMGTX0068WUNA $899 (store JSON read); USB-C binocular driver board $701 (**blocking quote**, proxy); DM-ADTTR-019 HDMI→USB-C $99 (read) | 2,598.00 | 1.0 / 0.5 / 1.0 |
| Video link and adapter supply | Seeed flat HDMI 1 m $3.95 (read; J4012 → DM-ADTTR-019); StarTech USB315CCV2M 2 m USB-C $35.99; DFRobot DFR0884 15 V→5 V 3 A buck $8.50; 2x Seeed USB-C to A 1 m $2.50 (read) | 53.44 | 1.0 / 0.5 / 0.5 / 1.0 |
| Near-focus lenses | Lensabl -2.00 D polycarbonate/Trivex AR pair $127 (eye side); Lensabl +2.00 D CR-39 AR pair $127, 54 x 45 mm (world side) | 254.00 | 0.5 (search extracts; $77/$97/$127 seen, settled at the high) |
| Tracker | Luxonis OAK-D SR $329; StarTech USB315CCV2M 2 m $35.99; StarTech USB31CAADP C-to-A adapter $14.99 | 379.98 | 0.5 |
| World camera | Arducam B0371 IMX519 AF $24.99; Arducam U6279 LAN extension kit $69.20 (settled at the high of three); Monoprice Cat6 7 ft (2.13 m) patch cable $7.33 for the head-to-belt run | 101.52 | 0.5 |
| Protector and dimmer | Uvex Stealth OTG S3970HS clear $30.38 (Motion, In Stock); S3971HS gray $32.88 (derived proxy) | 63.26 | 0.5 |
| Frame, targets, hardware | MJF PA12 frame and two lens carriers, 3 iterations $144 (derived); SPAAM stylus + 3 tag plates $44 (derived); 2x Seeed Grove M2 screw packs $2.20 (read) | 192.40 | 0.5 / 0.5 / 1.0 |
| Audio | Shokz OpenComm2 2025 Upgrade (Bluetooth-only) | 159.95 | 0.5 |
| Compute | reComputer J4012 Orin NX 16GB, **owned, at market** $1,451.99 (Seeed US warehouse, read); Intel AX210 kit $27.99 | 1,479.98 | 1.0 / 0.5 |
| Batteries and power path | 2x Anker Prime 26K 99.75 Wh $229.99; Pololu #5398 $9.95; 2x Adafruit HUSB238 $5.95; Jameco 2.5 mm DC plug 5-pack $3.95; Adafruit #369 2.1 mm DC plug $2.00; Condor MA8-008 belt pouch $22.19 | 509.97 | 0.5 |
| Connected tools | Norbar NorTronic 43536 BLE $1,677.95 (proxy: the 43506's price); Sartorius Entris II BCE323I-1S $1,920 (June 2024 US list, read; not a current price); Seeed isolated USB-RS232 $23.90 (read) | 3,621.85 | 0.5 / 0.5 / 1.0 |
| **Total** | 32 BOM lines, no allowance line | **9,414.35** | **36.0% of dollars at grade 1.0; BOM grade 0.68** |

**Margin.** At the prices used the margin is **$585.65**. With every confirmed price conflict at its high value the total is **$9,909.46** and the margin **$90.54** (cycle-2 fixer: the red team found higher same-SKU prices for the goggle and the balance that the worker's $9,624.16 left out):

| High-value sensitivity | Add |
|---|---:|
| J4012 at RobotShop US $1,668.18 (never re-found) instead of Seeed's $1,451.99 | +216.19 |
| Sartorius BCE323I-1S at Krackeler $2,157.80 (search-result summary; model attribution not confirmed) instead of the June 2024 list $1,920 | +237.80 |
| S3970HS at DK Hardware $47.14 (search extract, in stock, URL marked discontinued) instead of Motion's $30.38 | +16.76 |
| S3971HS proxy at the same $47.14 instead of $32.88 | +14.26 |
| Arducam B0371 at The Pi Hut GBP 24.10 (the only stocked listing found; DigiKey US out of stock) at 1.35 USD/GBP (recall, UNVERIFIED) = $32.54 instead of $24.99 | +7.55 |
| Seeed accessories ($37.25) at +3.79%, the J4012's US-over-CN/DE warehouse ratio (1,451.99 / 1,399), in case WebFetch showed a non-US price | +1.41 |
| Adafruit #369 at DigiKey US $3.14 | +1.14 |
| Lensabl pairs, U6279, Pololu, Cat6 cable, HDMI cable: already at the high of their conflicts | 0 |

Risks not in the total (unconfirmed or not a same-SKU US price), each with its effect on the conflicts-high total:

| Risk | Effect |
|---|---|
| Sartorius at Rice Lake's list: one reviewer extract quotes $2,650 for part 197396 (the BCE323I-1S); the fixer's and another reviewer's extracts of the same 2026 sheet show "Consult" (www.ricelake.com does not resolve here) | +492.20 more: **$10,401.66, R-BUD-1 fails at high values** |
| NorTronic 43536 priced like RS UK's 868 MHz 43502 (GBP 1,984.08 ex VAT, about $2,679 at 1.35 USD/GBP; different market and radio) | +1,000.56: $10,910.02, fails |
| Shokz OpenComm2 UC with USB dongle ($199.95) if BlueZ HFP fails on L4T (build step 4) | +40.00: $9,949.46 |

Not in any total because no figure exists: the Lensabl polycarbonate/Trivex upcharge; any NorTronic 43536 premium over the 43506; the Norbar #43513 USB Bluetooth Smart adapter if Norbar does not supply the BLE profile; two USB-C to C cables (3 A) from the banks to the HUSB238 triggers if the A110A box has none (box contents not read); a DB9 gender changer if the balance port needs one; a Premium High Speed HDMI cable if the $3.95 one drops the 3840x1200 link; hook-up wire; shipping and tax. A USB-C PD charger for the banks is support equipment and is excluded. R-BUD-1 (hard) holds if the **driver-board quote** stays under $701 + $90.54 = **$791.54** with confirmed conflicts high (or $1,286.65 at the prices used).

Price evidence:

- **Grade 1.0 (read on the vendor's page): $3,386.24, 36.0% of dollars**, below the 80% target. Read with curl: the two engines, the DM-ADTTR-019 and the J4012 (Seeed US warehouse, B-37). Read with WebFetch where curl got a Cloudflare 403: the four Seeed accessories (HDMI cable, two USB-C to A cables, Grove packs, RS232 converter).
- Grade 0.5: every other line. Most are prices seen only in a search-engine extract of a vendor page that the proxy refuses (`UNVERIFIED: search extract of <URL>`); four lines are derived (driver-board proxy, the two MJF prints, gray goggle). The Sartorius $1,920 was read on www.sartorius.com but is a June 2024 promotional-list price whose offer expired 2024-12-31, so it grades 0.5 as `UNVERIFIED` (cycle-2 fixer; the worker graded it 1.0, which gave 56.4% and BOM grade 0.78).
- The cycle-1 $300 ASSUMED small-parts allowance is gone: it is itemised into ten priced lines (section 1a), and the fixer added the HDMI and Cat6 cables the itemisation had missed. No line grades 0.

**Blocking hosts.** Each line below grade 1.0 and the host that would lift it (all refused by the proxy or by the site):

| Line(s) | USD | Host that would verify it |
|---|---:|---|
| Sartorius BCE323I-1S (dated 2024 list) | 1,920.00 | shop.sartorius.com (current eShop, refused), www.ricelake.com (does not resolve), krackeler.com, labfilterz.com |
| NorTronic 43536 | 1,677.95 | www.norbar.com (403 to curl), protorquetools.com, a US distributor quote |
| Binocular driver board | 701.00 | none: quote only (DisplayModule sales) |
| 2x Anker Prime 26K | 459.98 | anker.com |
| OAK-D SR | 329.00 | shop.luxonis.com, new-store.luxonis.com (does not resolve) |
| Lensabl pairs | 254.00 | lensabl.com, lensabl.zendesk.com |
| MJF frame, stylus and plates (derived) | 188.00 | team.ucdavis.edu, jlc3dp.com (or a print quote) |
| Shokz OpenComm2 2025 Upgrade | 159.95 | shokz.com |
| StarTech USB315CCV2M x2 | 71.98 | staples.com (or www.startech.com) |
| Arducam U6279, B0371 | 94.19 | robotshop.com, www.arducam.com (403), uctronics.com |
| Uvex S3970HS, S3971HS | 63.26 | www.motion.com, zoro.com, ca.pipglobal.com, sps.honeywell.com |
| Intel AX210 kit | 27.99 | cdw.com |
| Condor pouch | 22.19 | zoro.com |
| StarTech USB31CAADP | 14.99 | newegg.com |
| Pololu #5398 | 9.95 | www.pololu.com |
| HUSB238 x2, #369 | 13.90 | www.adafruit.com |
| DFR0884 | 8.50 | www.dfrobot.com |
| Jameco 5-pack | 3.95 | www.jameco.com |
| Monoprice Cat6 7 ft | 7.33 | www.walmart.com (or www.monoprice.com) |

Reading the NorTronic and Anker prices on a vendor page would lift the share to 58.7%; adding the OAK-D SR, 62.2%; a current Sartorius price read on a vendor page as well would reach 82.6%, past the 80% target.

### Eye-tracking decision: none

Gaze cannot close registration, and the parallax that eye tracking would fix is small at a near virtual image.

**Cost.**

- Pupil Neon starts at EUR 6,250 (item brief; the record `pupil-labs-neon` has no price). Adding it to this BOM's $2,598 optics path and $1,451.99 compute alone passes $10,000 at any rate above 0.95 USD/EUR; added to the $9,414 total it passes the cap at any rate above 0.09 USD/EUR.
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

## 1a. Order sheet

Seen date 2026-12-04 for every line. "Read" = the price was read on the vendor's own page (curl, or WebFetch where curl got a 403); "extract" = seen only in a search-engine extract. Stock is as shown in the source; "not shown" means the source gives no stock wording. Lead times are not published by any source unless stated.

| # | Vendor | SKU | URL | Qty | Unit USD | Read / extract | Stock | Lead time |
|---|---|---|---|---:|---:|---|---|---|
| 1 | DisplayModule | DMGTX0068WUNA | https://www.displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses | 2 | 899.00 | read (store JSON) | available | not published; ask with the quote |
| 2 | DisplayModule | **binocular USB-C driver board (quote)** | sales quote; proxy from https://www.displaymodule.com/products/ar-module-arm-101 | 1 | 701.00 (proxy) | derived | quote | **blocking**: see purchase conditions below |
| 3 | DisplayModule | DM-ADTTR-019 | https://www.displaymodule.com/products/display-adapter-driver-board-for-hdmi-to-type-c-with-dp-and-pd-function | 1 | 99.00 | read | available | not published |
| 3a | Seeed Studio | 109990056 flat HDMI male to male, 1 m | https://www.seeedstudio.com/Flat-HDMI-Male-to-Male-Cable-1M-Support-3D-For-HDTV-computer-tablets-cable-p-2142.html | 1 | 3.95 | read (WebFetch; $2.77 sale, $3.95 original used) | not shown | not published |
| 4 | Staples (StarTech) | USB315CCV2M | https://www.staples.com/startech-com-6-56-display-port-power-cable-black-gray-usb315ccv2m/product_IM19RG263 | 2 | 35.99 | extract | not shown | not published |
| 5 | DFRobot | DFR0884 | https://www.dfrobot.com/product-2375.html | 1 | 8.50 | extract | not shown | not published |
| 6 | Seeed Studio | 106990248 | https://www.seeedstudio.com/USB-3-1-Type-C-to-A-Cable-1-Meter-3-1A-p-4085.html | 2 | 2.50 | read (WebFetch) | not shown | not published |
| 7 | Lensabl | SV -2.00 D polycarbonate/Trivex, AR | https://www.lensabl.com/choose-my-lenses | 1 pair | 127.00 | extract | made to order | about 10 days (cycle-1 Lensabl FAQ extract); confirm |
| 8 | Lensabl | SV +2.00 D CR-39, AR, 54 x 45 mm | https://www.lensabl.com/choose-my-lenses | 1 pair | 127.00 | extract | made to order | as line 7 |
| 9 | Luxonis | OAK-D SR | https://new-store.luxonis.com/products/oak-d-sr | 1 | 329.00 | extract | not confirmed | not published |
| 10 | Newegg (StarTech) | USB31CAADP | https://www.newegg.com/STARTECH-USB-Cables/BrandSubCat/ID-1762-2840 | 1 | 14.99 | extract | not shown | not published |
| 11 | Arducam | B0371 | https://www.arducam.com/imx519-autofocus-camera-module-for-raspberry-pi-arducam-b0371.html | 1 | 24.99 | extract | DigiKey US out of stock; The Pi Hut 4 left (scout 1); no stocked US listing found | not published |
| 12 | RobotShop (Arducam) | U6279 | https://robotshop.com/products/arducam-lan-cable-extension-kit-camera-module-on-nvidia-jetson-orin-nano-nx | 1 | 69.20 | extract | RobotShop CA "re-stocking soon" | not published |
| 12a | Walmart (Monoprice) | Cat6 patch cable, 7 ft | https://www.walmart.com/ip/48605240 | 1 | 7.33 | extract | not shown | not published |
| 13 | Motion (PIP/Uvex) | S3970HS (Motion 07476735) | https://www.motion.com/products/sku/07476735 | 1 | 30.38 | extract | **In Stock** at Motion; Zoro and DK Hardware flag the SKU discontinued | "shipping time may vary"; fallback Uline S-20753 $27 "ships today" |
| 14 | PIP/Uvex (Fisher, GoVets) | S3971HS | no priced listing; proxy https://www.motion.com/products/sku/07476735 | 1 | 32.88 (proxy) | derived | GoVets "In stock" (extract) | not published |
| 15 | MJF print service | frame + 2 carriers, 3 iterations | https://team.ucdavis.edu/mjf-3d-printing (rate) | 1 | 144.00 | derived | print to order | about 72 h turnaround (cycle-1 JLC3DP extract) |
| 16 | MJF print service | SPAAM stylus + 3 tag plates | as line 15 | 1 | 44.00 | derived | print to order | as line 15 |
| 17 | Seeed Studio | 114020101 | https://www.seeedstudio.com/Grove-Screw-Nut-Pack-20-Sets-p-2913.html | 2 | 2.20 | read (WebFetch) | not shown | not published |
| 18 | Shokz | OpenComm2 2025 Upgrade | https://shokz.com/products/opencomm2-2025-upgrade | 1 | 159.95 | extract | not shown | not published |
| 19 | Seeed Studio (owned) | reComputer J4012, 110110145 | https://www.seeedstudio.com/reComputer-J4012-p-5586.html | 1 | 1,451.99 | read | in stock (US warehouse) | owned; market price only |
| 20 | Anker | A110A Prime 26K 300W | https://www.anker.com/products/a110a-anker-prime-26k-300w-power-bank | 2 | 229.99 | extract | not shown | not published |
| 21 | Pololu | 5398 | https://www.pololu.com/product/5398 | 1 | 9.95 | extract | not shown | not published |
| 22 | Adafruit | 5807 | https://www.adafruit.com/product/5807 | 2 | 5.95 | extract | not shown | not published |
| 23 | Jameco | AT-03042B-5PK (2153887) | https://www.jameco.com/z/AT-03042B-5PK-Jameco-ValuePro-2-5mm-x-5-5mm-Male-DC-Jack-to-Screw-Terminal-5-Pack-_2153887.html | 1 | 3.95 | extract | not shown | not published |
| 24 | Adafruit | 369 | https://www.adafruit.com/products/369 | 1 | 2.00 | extract | some resellers list it retired | not published |
| 25 | Zoro (Condor) | MA8-008 (Zoro G108106540) | https://zoro.com/condor-outdoor-products-utility-pouch-multicam-ma8-008/i/G108106540 | 1 | 22.19 | extract | not shown (Evike sold out) | not published |
| 26 | CDW (Intel) | AX210 IoT kit (CDW 8157144) | https://www.cdw.com/product/intel-wi-fi-6e-ax210-iot-embedded-kit-network-adapter-m.2-2230/8157144 | 1 | 27.99 | extract | restock 9-11 days on the bare-card listing | 9-11 days if out |
| 27 | Pro Torque Tools (Norbar) | 43536 (priced as 43506) | https://protorquetools.com/1-2-dr-14-75-147-5-ft-lbs-20-200-nm-norbar-nortronic-electronic-torque-wrench-43506 | 1 | 1,677.95 (proxy) | extract | not shown | not published; distributor confirms; **order condition**: BLE profile or #43513 price in writing |
| 28 | Sartorius | BCE323I-1S | https://www.sartorius.com/resource/blob/1589380/93cc5d27f85aa4979a91cd58f3c8c479/link-promo-entris-ii-pricing-data.pdf | 1 | 1,920.00 | **dated list (2024)**: PDF of 2024-06-14 read with WebFetch; not a current price | not shown | not published; confirm price at order |
| 29 | Seeed Studio | 103990383 | https://www.seeedstudio.com/USB-TO-RS232--RS485--TTL-Industrial-Isolated-Converter-p-3231.html | 1 | 23.90 | read (WebFetch) | not shown | not published |

Order line 4 (qty 2) covers two bom.csv rows (the video link and the OAK-D SR cable), so the sheet has 31 lines (1-29 plus 3a and 12a, added by the cycle-2 fixer) for the 32 BOM rows.

**The blocking quote (line 2, backlog B-53).** It is the only price that cannot be read from a page. (Two other lines carry order conditions that gate a function rather than a price: see below.) Purchase conditions, all in writing from DisplayModule before the DMGTX pair is ordered:

1. price, and lead time for the board and the two engines together;
2. input mode: side-by-side 3840x1200 (or two inputs) at 60 Hz giving each eye its own image (a6); a mirror-only board is refused;
3. no frame buffering (line-buffered), or its added latency in ms (section 6);
4. power draw at 5 V (the design carries the $149 DM-ADTTR-028's 2 W as a proxy) and mass (FM-2);
5. whether the DM-ADTTR-028 dual-LVDS board drives the ECX343 (open question 9), which could replace lines 2 and 3.

If the quote exceeds $791.54 (confirmed conflicts high) or $1,286.65 (prices used), R-BUD-1 fails. The cheapest recovery found is the external-calibration BCE323-1S ($1,630 list in the same PDF, $290 less) plus a calibration weight that is not priced here.

Order conditions that gate a function (cycle-2 fixer: the worker's "single blocking quote" hid them):

- **Norbar BLE data path (line 27), blocking for the live torque link.** Norbar's BLE (GATT/ASCII) data profile in writing, or a written price for the USB Bluetooth Smart adapter #43513, the only documented live-data path (handbook 34472, extract), whose price is found nowhere. Without one, R-SNS-5's torque tool and `connected_tools[0]` are not buildable live. The distributor also confirms the 43536 price.
- **Lensabl (lines 7-8), blocking for R-DSP-5 and the eye-side impact shield.** A written yes that it edges into a 3D-printed full-rim carrier, the polycarbonate/Trivex upcharge, and the per-surface reflectance of its standard AR coating (R-DSP-5 needs ≤ 1.246%). The fallbacks lose what the lenses are for: glass is not acceptable on the eye side, Newport KPC064 is uncoated N-BK7 glass, and Edmund #45-289 is single-layer MgF2 coated; a local optical lab is unpriced.
- Sartorius (line 28): current US price and lead time (the eShop is refused by the proxy; the 2024 list is dated, see section 1).
- Shokz (line 18): the Bluetooth-only headset puts the microphone on BlueZ HFP over the AX210 (build step 4); the UC version with USB dongle (+$40) is the fallback.

## 2. What and why

| Requirement | How this design meets it |
|---|---|
| R-DSP-1/-2: 45° FOV and 35 ppd | The DMGTX0068WUNA is the 50°, 1920 px engine found in the DisplayModule store. The DMHYX0060FHNA ($1,099) publishes no optics type, see-through T or eye luminance. The 40° ARM-105 that `stack-hifi-a-2x-arm-105` relied on is no longer in the 278-product store listing (read 2026-12-04). |
| R-DSP-6: near focus | A push-pull pair moves the overlay to about 0.44 m without changing the world. |
| R-DSP-7: registration | AprilTags on the plate or fixture are tracked by a global-shutter stereo camera with an IMU, and a stylus SPAAM calibration is done per user. The honest budget **misses** 0.3° (0.504°, section 6); the mitigation is to cut motion-to-photon latency. |
| R-AI-3: offline | An on-device VLM is benchmarked by NVIDIA on exactly this module. |
| R-SAF-1: Z87.1 | It is met only by wearing a certified goggle over everything. A custom frame cannot claim Z87.1. |
| R-BUD-1 | The two connected tools and the RS232 converter take $3,621.85, 36% of the cap. They are what makes R-SNS-5 and the tool channel real. |

### Connected tools

Both tools are live, not record-only. Each is a `connected_tools` entry in params.yaml.

| Tool | ref_id (parent record) | kinds | Live interface | BOM line |
|---|---|---|---|---|
| Norbar NorTronic **43536**, 1/2 in, 20-200 N·m (14.75-147.5 lbf·ft), Bluetooth LE | `norbar-nortronic`; SKU record `data/hifi-parts.yaml#norbar-nortronic-43536` | `{v: [torque_ftlb], src: data/hifi-parts.yaml#norbar-nortronic-43536, tag: UNVERIFIED}` | Rev 1.1: **direct BLE** from the J4012's AX210, with Norbar's data profile requested with the order (one search extract says Norbar gives the GATT profile on request). The ASCII-mode USB Bluetooth Smart adapter #43513 (handbook 34472, search extract) has no price anywhere found, so it is the quoted fallback, not a BOM line; the live link is therefore an order condition (section 1a): the profile or a #43513 price in writing. Norbar documents (search extracts) list the same-range **43506** as the 915 MHz radio version: it cannot talk BLE. | $1,677.95 (43506 price as a proxy) |
| Sartorius Entris II Essential **BCE323I-1S**, 320 g x 1 mg, internal isoCAL adjustment | `sartorius-entris-ii-bce323i-1s` (no parent record; SKU record `data/hifi-parts.yaml#sartorius-entris-ii-bce323i-1s`) | `{v: [mass_g], src: data/hifi-parts.yaml#sartorius-entris-ii-bce323i-1s, tag: UNVERIFIED}` | SBI over the RS232 9-pin port (default 9600 baud; data output to the PC, ESC commands from it) through the Seeed isolated USB-RS232 converter; the same SBI menu exists on the USB-C port (fallback, via the Seeed C-to-A cable). Read in the Entris II brochure and the BCE precision-model manual (www.sartorius.com, WebFetch); the BCE323I's own manual was not read, so FM-12 sends an SBI print command on arrival. | $1,920 (June 2024 US list, read; not a current price) + $23.90 converter (read) |

**Why the balance changed (rev 1.1).** The Mettler ME203E's $2,125.30 is Fisher's web promotional price (search extract), Mettler's own list was not readable, and MT-SICS on that model was unconfirmed. The Entris II BCE323I-1S is $205.30 cheaper at Sartorius's own June 2024 US list (a 2024 list against a 2026 web promotional price; 2026 extracts for the same SKU run $1,640.72-$2,157.80, section 1), its capacity, readability and 2024 list price are read on the maker's pages, and its PC protocol is documented for the line. Its 320 g capacity and 1 mg readability cover WL-4's 0.02 g and 0.05 g tolerances. The `mass_g_range` [0.001, 320] the simulator reads comes from the brochure row.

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
| Magic Leap 2 as the base ($3,999 reseller) | End of life: resellers until 2026-12-31, support ends 2027-12-31 (dates and price rest on search extracts). FOV 44° x 53° (H x V; PMC10088349 Table 1, read via the PMC API), 33 ppd (1440 px / 44°, derived in the record). z87 is false. | `research/enterprise-ar-headsets.md` (Summary, F1); `data/enterprise-ar-headsets.yaml#magicleap-ml2` |
| HoloLens 2 / Industrial ($3,500 / $4,950) | No longer manufactured as of December 2024, serviced through December 2027 (Microsoft Learn, read). 566 g. | `research/enterprise-ar-headsets.md` F1; `data/enterprise-ar-headsets.yaml#microsoft-hololens-2` |
| 2x ARM-105 (stack-hifi-a) | Not in the store listing on 2026-12-04, so not buildable. 40° anyway. | store JSON read; `data/optics-components-diy.yaml#stack-hifi-a-2x-arm-105` |
| ARM-101 binocular kit ($2,699, kit includes a driver) | 30° diagonal: fails R-DSP-1 (target 45, zero 25). | `data/optics-components-diy.yaml#displaymodule-arm-101.fov_diag_deg` |
| DisplayModule DM-ADTTR-028 HDMI→dual-LVDS adapter ($149, read) instead of the quoted USB-C board + DM-ADTTR-019 ($800) | Listed only for the DM-OLEDC070-661 1920x1080 panel, not the DMGTX's ECX343. Would save about $650 if DisplayModule confirms ECX343 support (open question 9). Its published 2 W typical draw is the rev 1.1 power proxy for the quoted board. | https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1 (read 2026-12-04) |
| Electrochromic or LC dimmer film | EC clear state about 0.6 caps R-DSP-5 below 0.5 with the waveguide; response about 5 s. The LC-Tec ND212-AR clear state is 0.125. No buyable eyewear-size dimmer was found. | `data/optics-components-diy.yaml#stat-ar-dimmer-ec-vs-lc`, `#lc-tec-polarview-nd212-ar` |
| On-prem VLM host: AGX Orin dev kit $3,499 | $9,414 + $3,499 = $12,913 is over the cap. It is kept as the upgrade if GPU contention on the NX is measured (FM-10). | https://developer.nvidia.com/embedded/faq (read) |
| Pupil Neon or DIY IR eye tracking | See section 1. | — |
| NorTronic 43537 (33-330 N·m, covers 150 lbf·ft; BLE per the catalogue extract) | $2,506.94: in place of the 43536 the total is $10,243.34, over the cap. | `data/hifi-parts.yaml#norbar-nortronic-43536` notes |
| Mettler Toledo ME203E balance ($2,125.30, the cycle-1 choice) | Fisher web promotional price (extract); Mettler's list not readable; MT-SICS on this model unconfirmed. The Entris II BCE323I-1S is $205.30 cheaper at a read, but June 2024, list price with a documented SBI protocol. | `data/hifi-parts.yaml#mettler-toledo-me203e`, `#sartorius-entris-ii-bce323i-1s` |
| Connected pipette (Gilson PIPETMAN M Connected, Sartorius Picus 2) | No public live API found. Record-only, so not listed as a live tool. | `data/sensing-compute-power.yaml#gilson-pipetman-m-connected`, `#sartorius-picus-2` |
| Snap-on ConnecTorq, Atlas Copco Saltus | No public API, or controller-only Open Protocol with an industrial quote. | `#snap-on-connectorq`, `#atlas-copco-saltus-mwr-ta` |

## 4. Block diagram

```
 HEAD (inside the Uvex Stealth OTG goggle, Z87.1)                   BELT
 +---------------------------------------------------+              +-----------------------------------------+
 | world <- goggle lens (clear S3970HS / gray S3971HS)|              | reComputer J4012 (Orin NX 16GB, 25 W)   |
 |   +2.00 D CR-39 lens 54x45 mm (carrier 2, ~27 mm)  |   USB-C 2 m  |  HDMI 1 m -> DM-ADTTR-019 -> USB-C DP Alt|
 |   DMGTX waveguide (L, R), 22 mm eye relief         |<-------------|  (side-by-side 3840x1200 needed: a6)   |
 |   -2.00 D polycarbonate lens (carrier 1, ~15 mm)   |              |  YOLO26 + PP-OCR + Whisper + Qwen3-VL-4B |
 | 2x engine 47x22x19 mm  <- LVDS <- binocular driver |   USB 3 2 m  |  task-graph engine, policy, logging     |
 | OAK-D SR (stereo GS + BMI270 IMU) ----------------|------------->|  USB-A: OAK-D SR; M.2 E: AX210 (BT)     |
 | IMX519 AF 16 MP -> LAN adapter -------------------|--Cat6 2.1 m->|  CSI: LAN adapter -> IMX519             |
 | Shokz OpenComm2 (Bluetooth)  <~~~~~~~~~~~~~~~~~~~~|~~~~~ BT ~~~~>|  AX210 Bluetooth <- Shokz              |
 +---------------------------------------------------+              |  USB-RS232 (Seeed) -> Entris II (SBI)   |
                                                                    |  AX210 BLE <~~ NorTronic 43536 (direct) |
                                                                    | 15 V bus <- Pololu #5398 OR <- 2x HUSB238 <- 2x Anker 99.75 Wh |
                                                                    | 15 V bus -> DFR0884 5 V 3 A -> DM-ADTTR-019 |
                                                                    +-----------------------------------------+
```

## 5. Kill-fact table (a)-(g)

S = sourced (link or record). FM = first measurement, with its procedure in section 11.

| # | Kill fact | Value | Status |
|---|---|---|---|
| a1 | Optics availability | DMGTX0068WUNA $899, available; lead time not published | S: store JSON read 2026-12-04, https://www.displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses. Lead time comes with the driver-board quote (open question 1). |
| a2 | Driver input | LVDS 1920x1200 at 60 Hz, rails 1.8 / 3.3 / -6.6 V. No boxed EVK. "One board can drive both displays" (USB-C input, no PD negotiation). HDMI sources need an HDMI-to-USB-C converter. | S: same page (spec table and FAQ). Board price: quote, with a $701 proxy (`data/hifi-parts.yaml#displaymodule-dmgtx-binocular-driver-proxy`). |
| a3 | Mass | ~25 g per engine ("varies with waveguide shape"); engine 47 x 22 x 19 mm | S: same page |
| a4 | Eyebox and eye relief | **9 mm horizontal x 10 mm vertical**; exit pupil distance 22 mm | S: datasheet (https://www.displaymodule.com/cdn/shop/files/DMGTX0068WUNA_Datasheet.pdf, p.3 text and p.4 table; `data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.eyebox_h_mm`) |
| a5 | IPD fit | Vendor recommends 64 mm IPD for binocular use. With the engines fixed at 64 mm, each eye may sit ±4.5 mm horizontally from its eyebox centre (9 mm horizontal eyebox, a4), so the fixed engines cover an IPD of about 55-73 mm at zero slip margin. The frame gets ±6 mm slotted engine mounts. | S (64 mm, eyebox); FM-19 (users' IPD vs slot range) |
| a6 | **Binocular input mode** | World-locked overlays need each eye to get its own image with the right disparity, so the board must take a side-by-side 3840x1200 (or two-input) stream. 3840 x 1200 x 60 Hz x 24 bpp is about 6.6 Gb/s, within DP 1.2. Whether the quoted board takes it or only mirrors one 1920x1200 image is **not published**. With a mirrored image and parallel engines, an overlay at 0.45 m is off by atan(32/450) = 4.07° per eye; with engines toed in to 0.45 m it is still about 1.0° per eye at 0.60 m. Either fails R-DSP-7. | Open, on the driver quote (open question 1); side-by-side support is a purchase condition (build step 1); FM-5 checks it |
| b1 | Near-focus lenses | Eye side: -2.00 D single vision in **polycarbonate or Trivex, CT ≥ 2.0 mm** (impact shield, section 8). World side: +2.00 D CR-39, edged to 54 x 45 mm so that from 27 mm it covers the eye-side lens's 90° x 80° field. Lensabl edges one set of lenses per frame (FAQ, search extract), so the two pairs go in two printed carriers, each mailed as its own frame. Rev 1.1: both pairs **AR coated** (standard on every Lensabl lens, search extract), $127 each (the high of $77/$97/$127, CONFLICT); the polycarbonate/Trivex upcharge is not published and comes out of the margin. Lensabl's written yes to printed carriers and its per-surface AR reflectance are order conditions (section 1a). | S: `data/hifi-parts.yaml#lensabl-sv-pc-ar-pair`, `#lensabl-sv-cr39-ar-pair` (search extracts, UNVERIFIED) |
| b2 | virtual_image_m | 1/(1/3 m + 2.00 D) = 0.429 m behind the lens, +0.015 m to the eye = **0.44 m**, giving \|1/0.44 - 1/0.45\| = **0.05 D** ≤ 0.6. This reads "105 in @ 3 m" as an image at 3 m. The same vendor's ARM-101 page gives "55 inch@ 3M" together with "optically infinite imaging distance", so "@ 3 m" may only be a screen-size equivalent. If the bare image is at infinity: 0.515 m and 0.28 D, which still passes. | derived, UNVERIFIED reading; FM-6 measures the image distance with a focusable camera |
| b3 | World through the pair | P = P1 + P2 - t P1 P2 = +0.048 D for t = 12 mm (lenses at 15 and 27 mm). The world is magnified about x1.025 through the pair; SPAAM absorbs it inside the lens aperture. The display is minified by 1/(1 + 0.015 x 2) = 0.971, giving 41.3° H x 25.8° V, a 47.6° diagonal in tangent space (46.5 ppd). The vendor's H 42.4 / V 26.5 are a linear split of its 50° diagonal (their own tangent-space diagonal is 48.8°), so the smaller H/V pair is used. | derived |
| b4 | Lens T and mass | **AR coated (rev 1.1): 0.9805 per lens** = (1 - 0.0098)², at 0.98% per surface, the higher of two two-layer sol-gel AR samples spin-coated on glass in a review of industrial sol-gel coatings (0.95-0.98% single side, PMC9716534 Table 2, read via the PMC API; lab samples, not a spectacle coating and not Lensabl's); eyeglass multilayer AR is 0.5% per surface (Revak 1979, PubMed abstract read), giving 0.990 per lens; ISO 8980-4 permits up to 2.5% (Hoya extract, not read), giving 0.951. Lensabl's own coating reflectance is not published (order condition). Uncoated, for reference: polycarbonate 0.900 per lens, CR-39 0.9216 (indices are recall). Mass: eye side 2 x 1.53 g (30 x 25 mm ellipse, CT 2.0 mm, PC 1.20 g/cm³, recall); world side 2 x 4.64 g (54 x 45 mm ellipse, ET 1.0 mm, CT 2.46 mm, CR-39 1.32 g/cm³, recall); **12.3 g** total. | derived from `data/hifi-parts.yaml#ar-coating-reflectance-spectacle-lens`; FM-6 (T), FM-2 (mass) |
| b5 | stack-hifi-a ASSUMED values replaced | virtual_image 0.55 → 0.44 (derived); transmittance 0.80 → 0.708 (derived, rev 1.1 with AR lenses); dimming 0.15 → 0.138 (derived). That record's ARM-105 is unbuyable (a1). | derived; followup for the data owner |
| c1 | Ramp shade | Uvex Stealth OTG **S3971HS gray**, swapped for the clear goggle before the ramp. Its VLT is **not published for this SKU**. Honeywell's generic Uvex lens-tint trifold gives standard gray at about 15% (search extract, UNVERIFIED), which is ISO 12312-1 category 3. The design uses the category-3 upper bound **0.18**. The worker's earlier 14% came from uvex-safety.com, the German UVEX SAFETY GROUP, a different company. | `data/hifi-parts.yaml#uvex-stealth-otg-s3971hs.transmittance` (UNVERIFIED); `data/display-human-factors.yaml#iso-12312-1-sunglass-categories.transmittance_cat2_min`; FM-7 measures T |
| c2 | Clear T of the protector | 0.92 (Honeywell Uvex clear-lens figure, not a per-SKU test; R.S. Hughes lists VLT 92% for the sibling S3970DF, extract). R-DSP-5 needs the goggle at **≥ 0.910**. The lens is polycarbonate, whose bare Fresnel transmittance is at most 0.901 (n 1.590 at 546 nm, Sultanova 2009 via the refractiveindex.info database, read), which would give 0.693 and fail, so 0.92 rests on the goggle's coatings; at uvex-safety.com's 0.91 (extract) the stack is 0.700, at the limit. ANSI Z87.1's clear-lens floor is 0.85; at that floor display.transmittance would be 0.654 | S: `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.transmittance` (UNVERIFIED); FM-6 measures it |
| c3 | display.dimming_min_transmittance | 0.80 x 0.9805 x 0.9805 x 0.18 = **0.138** | derived |
| c4 | display.transmittance (clear product) | 0.80 waveguide x 0.9805 AR PC lens x 0.9805 AR CR-39 lens x 0.92 goggle = **0.708**: passes R-DSP-5's 0.70 by 0.008, on three values that are not per-SKU (lab AR samples, a generic goggle figure). It passes only while each delivered AR surface reflects ≤ **1.246%** and the goggle transmits ≥ 0.910; at multilayer 0.5% it is 0.721; at the 2.5% ISO 8980-4 cap (Hoya white-paper extract, not read) it is 0.665. Bulk absorption of the lens materials is not sourced and is left out. | derived (UNVERIFIED goggle T); FM-6 measures each lens and the stack |
| c5 | Ramp contrast | L at the eye = 700 x 0.9805 = 686 nit. CR = 1 + 686 / (8000 x 0.138) = **1.62** ≥ 1.4. It is 1.74 at 15%, 1.48 at 23%, and **1.26 (fail)** if the S3971HS were category 2 (T up to 0.43). Lab bench CR = 1 + 686 / (250 x 0.708) = 4.88. | derived; FM-7 with a luminance meter on the ramp |
| d | Registration | Budget in section 6: **0.504°, misses** 0.3. It passes only if motion-to-photon stays at about 28 ms (constant-rate prediction) or 34 ms (constant-acceleration prediction), and the 30 ms chain floor is already about that. | 3 of 4 inputs at grade 0.5 (derived or a derived record), 1 derived from UNVERIFIED values; not shown to pass until FM-5 |
| e | IEC 62471 | No head-worn IR illuminator. Corneal IR irradiance from illuminators = 0 W/m² vs the 100 W/m² Exempt limit. | S: OAK-D SR docs (dot projector no, IR no); IMX519 650 nm IR-cut; PMC13196475 (section 8) |
| f1 | Z87.1 protector | Uvex Stealth OTG S3970HS (PIP, formerly Honeywell): ANSI Z87.1 and CSA Z94.3 (search extracts); the "Z87+" mark and D3 are claimed by a Honeywell page extract but not confirmed for this SKU. T 0.92, mass 96 g (CONFLICT: 68 g in another listing). Rev 1.1 availability: Motion lists it **In Stock** at $30.38 (extract), but Zoro ($25.89) and DK Hardware ($47.14, in stock, URL marked discontinued) flag the SKU discontinued, so availability is not settled; Uline S-20753 ($27, in stock), Airgas HONS3970HS ($22.22) and the S3970HSF fabric-band version (Airgas $25.35) are like-for-like fallbacks (extracts). Vent type is not in any source read. Clearance is not published. The goggle's rating does **not** cover the rigid and glass parts inside it (section 8). | S (extracts, UNVERIFIED); FM-1 measures clearance, seal and impact with the head unit installed |
| f2 | IP54 (R-SAF-3) | Not rated, and not derivable: the OAK-D SR and the B0371 publish no IP rating, and a cable grommet's rating holds only in its own tested frame. The head unit sits under the goggle with gasketed cable exits. The J4012 has a fan; it rides in a Condor MA8-008 pouch as a splash cover with the fan side open, which is not part of the head-worn code. | ASSUMED: FM-14 (IEC 60529 IP5X + IPX4); no derivation exists, so the value stays ASSUMED |
| f3 | Ethanol (R-SAF-2) | **Rev 1.1: false.** Lensabl's lens protection plan excludes damage from cleaning with anything but a non-alcohol spray and a microfiber cloth (search extract of lensabl.zendesk.com), so the AR-coated lenses are not shown to take 70% ethanol. No sourced ethanol rating exists for the PA12 frame, waveguide or OAK-D SR housing either. | `data/hifi-parts.yaml#lensabl-sv-pc-ar-pair.alcohol_cleaning_covered` (UNVERIFIED); FM-13 is the recovery test |
| g1 | Compute | reComputer J4012 owned, priced at market **$1,451.99** (Seeed US warehouse, read with curl, B-37; corroborated by the B-55 lane). CONFLICT settled: RobotShop US $1,668.18 was never re-found and is carried only as the high-value sensitivity (+$216.19, section 1). Orin NX 16GB module $999 1KU+. | S: `data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd` (grade 1.0); https://developer.nvidia.com/embedded/faq (read) |
| g2 | On-device VLM | Qwen3-VL-4B INT4 AWQ on Orin NX 16GB: ViT 77.4 ms (265 image tokens), prefill 217.2 ms (292-token prompt), decode 31.7 tok/s, 6,023 MB. Needs JetPack 7.2. Power mode not stated; the J4012 runs at 25 W. R-AI-2 holds while the text prompt stays under about 450 tokens (or is a cached prefix): the VLM path is 1,183.5 ms with the 130.2 ms frame transfer, so the 316.5 ms of headroom to 1,500 ms allows 533.7 ms of prefill in all, about 717 tokens at 1,344 tok/s (292 tokens / 217.2 ms), of which 265 are image tokens. At 3 frames of transfer (section 12 item 18) the headroom is 84 ms and the text must stay under about 140 tokens. (Cycle-2 fixer: the worker kept the 600-token limit from the 20 ms transfer.) | S: `data/hifi-parts.yaml#tensorrt-edge-llm-orin-nx-qwen3-vl-4b` (raw GitHub, read) |
| g2b | **JetPack 7.2 on the J401 carrier with a CSI camera** | Seeed's wiki lists R39.2.0 (JetPack 7.2) for the J401 carrier, but Seeed staff said Orin 7.x adaptation was still planned, and a user reports the IMX477 CSI overlay that worked on R36.4.3 fails on R39.2.0 on a J4012 (reviewer search extracts, UNVERIFIED). The IMX519 driver is documented only to L4T 35.x (docs.arducam.com, read). Fallback consequence: on JetPack 6, Qwen3.5-4B decodes at 10.2 tok/s with llama.cpp and 21.6 tok/s with multi-token prediction on the Orin Nano (`data/procedural-error-detection-ai.yaml#qwen3-5-4b-jetson`; the Orin NX 16GB has similar memory bandwidth, recall), 1.96 s or 0.93 s for 20 tokens alone, so R-AI-2 would be marginal or fail. If NVIDIA's benchmark ran at a higher power mode than 25 W, ViT and prefill grow by about 1.28x (GPU clock ratio, recall) and the VLM path is about 1,266 ms (still a pass; 1,499 ms with 3 frames of transfer, at the limit). | FM-20 |
| g3 | Batteries | 2 x 99.75 Wh, each under 100 Wh per battery (`data/sensing-compute-power.yaml#faa-lithium-battery-carry-on`; FAA PackSafe page read on www.faa.gov) | S (record UNVERIFIED; FAA page read) |
| g4 | Per-consumer draw and runtime | 25 + 3.5 + **6.2** + 1.5 + 2.0 = **38.2 W** (rev 1.1: display chain sourced, 2.0 → 6.2 W). **Per battery** (R-WER-2's metric): 99.75 x 0.85 / 38.2 = **2.22 h** (credit 0.61). The two ORed banks run about 4.44 h in total; at equal voltage one bank normally carries the load and empties after about 2.22 h. | section 9; 2 of 5 draws and conversion_eff ASSUMED: FM-8 |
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
| 1 | -2.00 D **polycarbonate** (or Trivex) lens, AR coated, CT ≥ 2.0 mm, 30 x 25 mm edged, carrier 1 | ~15 mm | 0.9805 (AR at the PMC9716534 two-layer sample, 0.98%) | 0.9805; minifies x0.971 |
| 2 | DMGTX array waveguide, 1.5 mm glass, eyebox 9 mm H x 10 mm V | 22 mm (exit pupil distance) | 0.80 | source: 700 nit, 50° D, image at 3 m (or infinity, b2) |
| 3 | +2.00 D CR-39 lens, AR coated, 54 x 45 mm edged, carrier 2 | ~27 mm | 0.9805 (AR at the PMC9716534 two-layer sample, 0.98%) | — |
| 4 | Uvex Stealth OTG lens (clear 0.92 / gray ≤ 0.18), polycarbonate | ~35-45 mm (FM-1) | 0.92 / 0.18 (≥ 0.910 needed for R-DSP-5) | — |

Product: 0.80 x 0.9805 x 0.9805 x 0.92 = **0.708** clear, 0.138 with the gray goggle at 0.18.

The world lens is sized so that from 27 mm it covers the eye-side lens's field (eye side subtends about 90° x 80° at 15 mm; 30 x 25 mm x 27/15 = 54 x 45 mm). Otherwise a band of the world would be seen through the -2.00 D lens alone, needing 2 D of extra accommodation, with a prism jump at the world lens's edge.

Centration: each eye-side lens is ordered with its optical centre at the user's pupil distance. By Prentice's rule a 3 mm decentration of a 2.00 D lens gives 0.6 prism dioptres, 0.34° of display shift per eye. SPAAM absorbs the static part, but the vergence error remains, so the lenses are per user (FM-19 checks decentration).

The cameras (OAK-D SR at the brow, IMX519 at the brow centre) also look through element 4. They are calibrated through it (FM-3).

## 8. Eye protection and IR safety

**Z87.1 (R-SAF-1, hard).** A custom frame cannot self-claim Z87.1, so this one claims nothing.

**Protector.** The certified protector is the Uvex Stealth OTG goggle (Uvex brand of PIP, formerly Honeywell):

- On the bench and indoors: S3970HS, clear, $30.38 at Motion, In Stock (search extract, 2026-12-04); Zoro and DK Hardware flag the SKU discontinued, so Uline S-20753 and Airgas HONS3970HS are the in-stock fallbacks.
- On the ramp: S3971HS, gray. It carries the same certification claims. No listing shows its price; it is carried at the S3970HS list price ($32.88, derived proxy).
- Ratings: ANSI Z87.1 and CSA Z94.3 (PIP spec sheet and Fisher, search extracts); "Z87+ high impact" (Honeywell CA page extract) and D3 splash (Honeywell US page extract) are not confirmed for this SKU. The hosts refuse curl; ca.pipglobal.com is the likely primary source (open question 2).

It is worn over the whole head unit. Its effect on the numbers:

- T 0.92 is part of `display.transmittance`.
- Its 96 g is part of `mass.head`. This is the CONFLICT value; another listing says 68 g.

**What the goggle's rating does not cover.** Z87.1 tests the goggle on a headform. Inside this goggle sit a 1.5 mm glass waveguide 22 mm from the eye, two lens carriers and a 72 g aluminium OAK-D SR. A high-impact hit that deflects the goggle lens can drive them toward the eye or shatter the waveguide glass. Therefore:

- The eye-side -2.00 D lens is polycarbonate or Trivex with CT ≥ 2.0 mm (the usual impact-resistant Rx practice, recall, UNVERIFIED), so it also shields the eye from waveguide fragments. Its AR-coated T (0.9805) is in `display.transmittance` and `luminance_eye_nits`.
- FM-1's pass criterion is no contact between the goggle lens and the waveguide, engines or OAK-D SR in a Z87.1 high-velocity and high-mass impact test of the goggle with the head unit installed (test lab; cost is open question 10), and a static gap larger than the measured deflection. The worker's "≥ 2 mm gap" had no source.

**Goggle swap.** Swapping clear for gray removes the only Z87.1 protection for the duration of the swap and re-routes cables under the seal. Swap only in a designated area away from the aircraft and ramp hazards, never on the ramp, and redo the 0.4 m reprojection check after the swap (FM-4).

**Clearance (FM-1).** The internal clearance is not published. The head unit must fit inside the goggle:

- two 47 x 22 x 19 mm engines at the temples;
- the lens stack about 30 mm deep, with 54 mm-wide world lenses;
- the OAK-D SR, 56 x 36 x 25.4 mm, at the brow;
- the B0371, about 25 x 24 mm.

The cables must leave under the elastomer seal without opening a splash gap; R-SAF-1 says "without gaps", so `safety.z87` carries a note that this is not shown until FM-1 finds a continuous seal.

**Heat and fog inside the goggle (FM-21).** About 7-9 W of electronics sits inside an indirect-vent goggle against the brow: the OAK-D SR (3.5 W), the two panels (2 x 0.85 W) and the head-side driver board (2 W proxy), the IMX519 and the head-side LAN board (part of a 1.5 W ASSUMED budget). Nothing yet covers skin-contact temperature, fogging of the waveguide, lenses or camera windows, or OAK-D SR thermal shutdown. Luxonis gives an RVC2 ambient operating range of -20 to 50 °C at full VPU load, and the depthai library shuts the device down at a 105 °C die temperature (https://docs.luxonis.com/hardware/products/OAK-D%20SR.md, read). On the belt, the DM-ADTTR-019 is rated only 0-40 °C (store page, read), which a sunlit ramp can exceed.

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
| 2 micro-OLEDs: 2 x 0.85 W cathode power at 5,000 cd/m² panel luminance (datasheet, derived in `data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.panel_power_w`) | 1.7 | derived (logic and LVDS interface current not published) |
| Binocular driver board: proxy = DisplayModule DM-ADTTR-028 dual-LVDS adapter, "2W typical" (store JSON read; one figure for a page selling Single $99 and Double Screen $149 variants, so it may be the single-screen board's) | 2.0 | proxy until the B-53 quote; may err low or high |
| DM-ADTTR-019: proxy = DisplayModule DM-ADTTR-016 HDMI-to-MIPI bridge, 500 mA typical at 5 V (store JSON read; one figure for Single $99 and Double Screen $109 variants) | 2.5 | proxy; the 019's own draw is not published |
| IMX519 + 2 LAN extension boards | 1.5 | ASSUMED, FM-8 |
| AX210 (Wi-Fi, Bluetooth to the headset, BLE to the wrench), Seeed USB-RS232, carrier overhead | 2.0 | ASSUMED, FM-8 |
| **Total** | **38.2** | **Per battery** (R-WER-2): 99.75 Wh x 0.85 (ASSUMED) / 38.2 = **2.22 h**. The two ORed banks give about 4.44 h in total; at equal voltage one bank normally carries the load and empties after about 2.22 h. |

Rev 1.1 sourced the display chain (`power.items.displays_and_driver` 2.0 ASSUMED → 6.2 derived), which raises the draw and lowers the runtime from 2.49 h to 2.22 h (R-WER-2 credit 0.75 → 0.61). The camera, radio and carrier draws and the 0.85 conversion efficiency stay ASSUMED (FM-8): no IMX519 module, LAN-kit or AX210 power figure was readable (the Arducam and Intel datasheet hosts are refused), and Anker publishes no rated output energy. R-WER-2's 3 h would need about 28.3 W at 0.85, which the 15 W Orin NX power mode (`data/sensing-compute-power.yaml#seeed-recomputer-j4012.power_modes_w`) would reach (28.2 W), at a VLM and detector latency cost that no source gives (not adopted).

`power.battery_wh` is the per-bank 99.75 Wh, because R-WER-2 is "Runtime per battery". The worker had summed both banks (199.5 Wh, 4.99 h, credit 1.0); that redefined "battery" as the ORed pair without a logged rule change.

Power path: 2x Anker Prime 26K → HUSB238 (15 V) each → Pololu #5398 ideal-diode OR → J4012 DC input (input range 9-19 V, record UNVERIFIED). Either bank can be pulled under load. The headset runs on its own battery.

**Hot-swap risks (FM-8):**

- whether the J4012 rides through a 15 V input transient;
- **bus current**: 38.2 W of loads is 2.55 A at 15 V before the DFR0884 and J4012-input losses (which `conversion_eff` does not separately cover downstream of the bus), against a 3 A ceiling for a 15 V USB PD contract (USB PD power rules, recall, UNVERIFIED; the J4012 accepts at most 19 V, so 15 V is the highest usable PDO). One bank normally carries all of it at roughly 85-97% of its PDO limit, so a load peak can trip the bank and brown out the J4012 (FM-8 logs the peak);
- whether the banks share load at equal voltage;
- **idle-bank auto-off:** at equal nominal voltage the PD tolerance decides which bank carries the load, so the standby bank sits at about 0 A, and many power banks switch their output off at low current. When the active bank is pulled, the standby bank must restart and renegotiate PD from 5 V, and the J4012 browns out. FM-8 therefore idles the standby bank for 30 min before each pull. If it fails, add a per-bank bleed load sized to the bank's keep-alive current (ASSUMED until measured) or a dual-input buffer/UPS board (needs pricing). `power.hot_swap` is contingent on FM-8.

| Cable | Run | Part |
|---|---|---|
| Video (belt) | J4012 HDMI → DM-ADTTR-019 | Seeed flat HDMI male to male, 1 m (rated 4096x2160 at 30 Hz, about the 296 MHz pixel clock of 3840x1200 at 60 Hz: at its limit; the 019's HDMI connector type is not published, a fit check) |
| Video + 5 V | belt → head driver board | StarTech USB315CCV2M, USB-C, 2 m |
| Tracker | belt USB-A → OAK-D SR | second StarTech USB315CCV2M 2 m USB-C cable + StarTech USB31CAADP USB-C (f) to USB-A (m) adapter, USB 3.1 Gen 1 (the boxed 1 m cable is too short to reach the belt; the J4012 wiki text read names 4x USB 3.2 without the connector type, so the adapter is bought in case the ports are Type-A) |
| World camera | belt CSI → head IMX519 | Arducam U6279 LAN extension kit over a Monoprice Cat6 7 ft (2.13 m) patch cable (the kit's included 1 m cable, per a RobotShop extract, is the same length as the OAK-D SR cable judged too short, so it is the spare); Arducam's docs (read) claim up to 15 m |
| Power | banks → triggers → OR → J4012 | two USB-C to C cables (3 A) from the banks to the HUSB238 receptacles: not priced, and whether the A110A box includes one is not read; Jameco 2.5 x 5.5 mm plug-to-screw-terminal 5-pack and an Adafruit #369 2.1 mm plug (the J4012 barrel size is not published, so both sizes are bought); hook-up wire not priced |
| Adapter supply | 15 V bus → DM-ADTTR-019 | DFRobot DFR0884 5 V 3 A buck (12-24 V in) → Seeed USB-C to A cable → 019 USB-C power input; USB-A gives no PD contract, so the 019 drawing 3 A from it is a build check (step 5) |
| Balance | J4012 USB → Entris II RS232 9-pin | Seeed isolated USB-RS232 converter (FT232RL, DB9 male); a gender changer or null-modem adapter, if the balance's pinout needs one, is not priced; USB-C SBI over the second Seeed C-to-A cable is the fallback |
| Wrench | NorTronic 43536 BLE → J4012 | direct BLE from the AX210 (no cable), given Norbar's profile in writing; Norbar #43513 USB adapter is the fallback (unpriced; order condition) |
| Hardware | frame, mounts | 2x Seeed Grove M2 nylon screw-and-nut packs (no M3 is specified) |
| Headset | radio | Shokz Bluetooth to the AX210: microphone over BlueZ HFP (16 kHz wideband at best, per data/sensing-compute-power.yaml#shokz-opencomm2 notes), shared with the wrench's BLE link; the UC version's USB dongle (+$40) is the fallback |

## 10. Build steps

1. Order from the order sheet (section 1a). Request the binocular driver board quote first, with its **purchase conditions** (section 1a): a side-by-side 3840x1200 (or two-input) mode with no frame buffering (a6, section 6); price, lead time, mass and power. Then order the DMGTX0068WUNA pair. Ask whether the $149 DM-ADTTR-028 HDMI-to-dual-LVDS board supports the ECX343 (open question 9). Ask Lensabl for a written yes on printed carriers, the polycarbonate/Trivex price and the per-surface reflectance of its AR coating (≤ 1.246% needed); ask the Norbar distributor for the 43536 price and the BLE data profile, or a #43513 price; confirm the Sartorius price and lead time (the list read is June 2024).
2. Print frame v1 in MJF PA12:
   - engine pockets with ±6 mm IPD slots;
   - **two separate lens carriers**, full-rim, one with -2.00 D rims at about 15 mm and one with 54 x 45 mm +2.00 D rims at about 27 mm, because Lensabl edges one set of lenses per frame and offers no CR-39 for rimless frames;
   - a brow bar for the OAK-D SR and the B0371;
   - temple arms;
   - cable channels to one temple exit;
   - the SPAAM stylus and three tag plates (tags laser-printed in-house and bonded).
3. Mail each carrier to the optical lab as its own frame: the eye-side pair in polycarbonate or Trivex, AR coated, CT ≥ 2.0 mm, centred on the user's pupil distance; the world-side pair in CR-39, AR coated. If the lab refuses a printed carrier, use a local lab or cut the Newport/Edmund fallbacks (glass is not acceptable on the eye side).
4. Bring up the J4012:
   - flash JetPack 7.2 and check the Seeed J401 BSP; run TensorRT-Edge-LLM Qwen3-VL-4B at 25 W with the real prompt length, then the IMX519 driver over the U6279 LAN kit (Arducam asks for NVIDIA carrier boards, so J401 support is a check here). If the IMX519 has no JetPack 7 driver, use the USB3 IMX519 or stay on JetPack 6 with a different VLM runtime, and recheck R-AI-2 (g2b, FM-20);
   - fit the AX210 in the M.2 Key E slot and check its Linux driver;
   - OAK-D SR with DepthAI v3 Basalt VIO and AprilTag over the 2 m cable and C-to-A adapter, with a constant-acceleration predictor and a late pose sample before render;
   - AX210 Bluetooth for the headset: pair the OpenComm2 over HFP (mSBC) with BlueZ/PipeWire on the J4012 and record 100 task phrases while the NorTronic BLE link is active; if HFP fails, switch to the UC version with its USB dongle (+$40).
5. Wire the power path: HUSB238s at 15 V → Pololu #5398 → J4012 through the matching DC plug (2.5 or 2.1 mm, whichever fits); 15 V bus → DFR0884 → Seeed C-to-A cable → DM-ADTTR-019, and check that the 019 passes 5 V / 3 A to the head without a PD contract on its input. Pull-test each bank 20 times under load after 30 min idle (FM-8), with a USB-C meter on the head-unit draw.
6. Display chain: J4012 HDMI (3840x1200 custom mode) → 1 m HDMI cable → DM-ADTTR-019 → USB-C → driver board → engines; if the link drops out at 296 MHz, use a Premium High Speed cable. Check per-eye disparity, then measure MTP (FM-5).
7. Calibrate the cameras through the goggle lens. Do a SPAAM stylus calibration per user (FM-4) and a tag-pose accuracy run at 0.40 m (FM-3).
8. Tools:
   - pair the NorTronic 43536 directly over BLE from the AX210 with Norbar's data profile; if Norbar does not supply it, buy the #43513 USB adapter (quoted fallback) and parse ASCII-mode readings from its USB serial stream;
   - connect the Entris II over RS232 through the Seeed converter (9600 baud, menu DEVICE / RS232, DAT.REC. SBI) and send an SBI print command (FM-12); USB-C SBI is the fallback;
   - gate the torque and mass steps on the reading.
9. Goggle fit, seal, splash and impact at the cable exits (FM-1); heat and fog (FM-21), including the J4012 temperature inside the Condor pouch; IP and ethanol tests (FM-13, FM-14); retention (FM-15).
10. Pilot runs of the four AM and four WL procedures for the channel measurements (FM-16 to FM-18). Train the per-procedure step recogniser, tiled count detector and detail classifier on the pilot video.

## 11. First measurements (replace every ASSUMED value)

| FM | Measures | Replaces | Procedure | Pass |
|---|---|---|---|---|
| 1 | Goggle clearance, seal and impact | f1 clearance; the `safety.z87` "without gaps" note | Fit the assembled head unit under the S3970HS. Check the seal with a light-leak and D3-style splash test at the cable exits, and the camera FOV for vignetting. A test lab runs the Z87.1 high-velocity and high-mass impacts on the goggle with the head unit installed. | No contact between the goggle lens and the waveguide, engines or OAK-D SR; static gap larger than the measured deflection; continuous seal |
| 2 | Head mass parts | mass.head: driver board, lenses, camera + adapter, frame, cables | 0.1 g scale per sub-assembly | sum ≤ 400 g (zero point) |
| 3 | Tag pose error at 0.40 m | pose_err_deg | 5 cm 36h11 tag on a breadboard at known poses; OAK-D SR through the goggle lens; 200 poses; absolute error, not adjacent-pose error | mean ≤ 0.20° |
| 4 | SPAAM calibration error, slip and goggle swap | calib_err_deg | Camera-in-eye rig; 5 users x 3 donnings; reprojection at 0.4 m; repeat after 30 min of work, after a goggle re-don and after a clear-to-gray swap, without recalibrating | median ≤ 0.16°; slip ≤ 3 mm; swap shift reported |
| 5 | Motion to photon, prediction residual and binocular mode | motion_to_photon_ms, prediction_residual, a6 | Photodiode + rotary platform (Seo et al. 2017 method) with prediction off, constant-rate and constant-acceleration; per-eye disparity check with a stereo camera pair | MTP ≤ 30 ms with a residual giving R-DSP-7 ≤ 0.3°; per-eye images confirmed |
| 6 | Lens T, eye luminance, image distance | transmittance, luminance, virtual_image_m | Lux meter through each lens and the full stack; luminance meter at the eye position; focus a camera on the overlay | each AR surface ≤ 1.246% reflectance; goggle T ≥ 0.910; stack T ≥ 0.70 measured through the actual S3970HS; image 0.40-0.50 m |
| 7 | Gray goggle T and swap time | dimming_min_transmittance | Lux meter through the S3971HS (category 3 needs T ≤ 0.18); time the swap with gloves in the designated area; ramp CR with a luminance meter | T ≤ 0.18; CR ≥ 1.4 |
| 8 | Power draw, efficiency, hot swap | power.items (2 ASSUMED, 2 proxies), conversion_eff, hot_swap | USB-C power meters on both banks under VLM + YOLO load; Wh in vs out; 20 pulls of the active bank under full load, each after the standby bank has idled ≥ 30 min | no reboot; ≥ 3 h per bank; peak 15 V bus current ≤ 2.7 A logged over 60 min of VLM + YOLO load |
| 9 | Exposure and gain for OCR | camera.exposure_ms (derived light check) | Sweep exposure and analogue gain at 300, 500 and 1,000 lux and on the ramp; OCR 2 mm labels at 0.4 m | ≤ 5.7 ms at OCR ≥ 0.9, including 11.0x gain at 500 lx (a custom exposure mode: the Raspberry Pi tuning file caps normal-mode gain at 8x); record the Jetson driver's maximum analogue gain |
| 10 | Pipeline sub-latencies | latency transfer (derived, CONFLICT), OCR, decide, vlm.transfer; GPU contention | Timestamps from sensor end-of-frame to application buffer over the LAN kit, then to detection, OCR on the label crop, decision and render, with the VLM running concurrently | end-of-frame to application ≤ 417 ms (R-AI-2 break-even; 100.4 ms assumed in the design); fast ≤ 250 ms, VLM ≤ 1.5 s |
| 11 | ASR in noise | asr_noise_dba | Babble or hangar noise at 85/90/95 dBA; 100 task phrases through the OpenComm2 boom over BlueZ HFP (the Bluetooth-only headset's only microphone path) with the NorTronic BLE link active; Whisper fine-tuned; also measure mouth-to-mic distance | WER ≤ 15% at the claimed level |
| 12 | Tool links | tool.p; Entris II SBI; 43536 radio and BLE profile | 50 NorTronic tightenings over direct BLE (or the #43513 fallback); 50 Entris II stable weights over RS232 SBI | ≥ 0.99 received and parsed |
| 13 | Ethanol wipe | safety.cleanable (now false on a sourced exclusion) | 100 wipes of 70% ethanol on each head-worn material, the AR-coated lenses included (spare pair) | no haze, crazing or coating loss; only then back to true |
| 14 | Ingress | safety.ip_code | IEC 60529 IP5X dust + IPX4 splash on the head unit under the goggle | IP54 |
| 15 | Retention | safety.retained | Bend-over and head-shake protocol, 20 cycles | no displacement |
| 16 | OCR, count, detail | text.frames, count, detail | Our camera on 2 mm labels, fastener counts and safety wire at 0.4 m; tiled YOLO26s count; detail classifier false-reject rate on good parts | per-frame OCR ≥ 0.82; count min_px ≤ 14, with the wrong-count rate and the abstention (unresolved) rate both reported at N = 24 (count.fp is P(wrong count given unresolved) in the simulator); detail fp ≤ 0.074 |
| 17 | Step, zone, voice, severity thresholds | step, zone (recall now 0.57: ENIGMA-51 mean p-mAP over first contact and de-contact, offline, read as recall), voice, ask/cue severities | 10 recorded runs per procedure, labelled, gloved; log step-event delay after completion and per-breach zone hits | recall ≥ 0.82, step delay reported; zone recall ≥ 0.57 and fp ≤ 0.32/min |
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
5. **Heat and fog under the goggle (FM-21).** About 7-9 W sits inside the goggle (its vent type is not sourced); the belt adapter is rated only to 40 °C.
6. **JetPack split (g2b).** The VLM benchmark is on JetPack 7.2; the IMX519 driver is verified on L4T 35.x; CSI overlays are reported broken on R39.2.0. The JetPack 6 fallback may fail R-AI-2.
7. **One Orin NX runs everything.** The VLM (6 GB), tiled counting and the vision/ASR workloads share the GPU. The AGX Orin upgrade breaks the budget.
8. **Clear T is 0.708 with AR lenses, 0.008 above R-DSP-5's 0.70.** The AR figure is the higher of two lab sol-gel samples on glass (PMC9716534), not Lensabl's coating, and the goggle's 0.92 is a generic Honeywell clear figure. It holds only if Lensabl's coating reflects ≤ 1.246% per surface and the goggle transmits ≥ 0.910; bare polycarbonate gives at most 0.901 (0.693, fail), and the Z87.1 0.85 floor 0.654 (FM-6).
9. **Tool coverage.**
   - The NorTronic tops out at 147.5 lbf·ft, but AM-1 needs 150. The simulator credits every `torque_ftlb` value, so the sim overstates AM-1 by one step.
   - AM-2's 25 lbf·in and the WL pipette volumes have no live tool.
   - The wrench's radio SKU and BLE profile come from search extracts; the direct BLE link needs Norbar's profile in writing, or the unpriced #43513 adapter (an order condition, section 1a; FM-12).
10. **Voice.** The ramp procedures run at 95 dBA, above the derived 88 dBA usable-ASR level (FM-11). "Next" is a navigation command, never a sign-off.
11. **Well alerts are off.** The only published fiducial tip error (2.45 mm per event, 2.89 mm simulator-equivalent) would give about 3 false alarms per hour or more. Wrong-well reads are advisory until FM-18 shows ≤ 1.6 mm per event.
12. **Step timing is not modelled.** The cited step recogniser reports a step 20.4 s after completion; the simulator's `path: fast` credits it within the step. The simulator also rewards a higher step `fp_per_min` (research/perception-channels.md F1). Both are open issues for `assistant/`.
13. **Belt mass.** Two banks weigh 1.2 kg, plus the J4012. The J4012 has a fan, so it is not IP54.
14. **Lab edging.** Lensabl edges one set per frame, so two carriers are mailed; whether it edges into a printed carrier is unconfirmed.
15. **The world camera is rolling shutter at 9 fps** in the full-resolution mode used for reading. A 1080p60 mode would cut capture and voting latency but drops label_px.
16. **Budget margin is $585.65 ($90.54 with confirmed conflicts high)**, with the driver board still a $701 proxy (ceiling $791.54 with conflicts high) and the Lensabl material upcharge, the NorTronic 43536 premium, the #43513 adapter and the bank USB-C cables unpriced. The Sartorius price is a June 2024 list; if Rice Lake's disputed $2,650 list is confirmed, the conflicts-high total is $10,401.66 and R-BUD-1 fails at high values (cheapest recovery: the external-calibration BCE323-1S, $1,630 in the same 2024 list, plus an unpriced calibration weight).
17. **R-SAF-2 now fails (claimed).** The lens supplier excludes alcohol cleaning, so `safety.cleanable` is false; the claimed score falls by about 1.65 (weight 2 of 121). Recovery needs an alcohol-rated lens coating or a procedure that keeps ethanol off the lenses, then FM-13.
18. **R-AI-1 got slower (383 → 479 ms).** The 5 ms ASSUMED frame transfer was replaced by a user's Argus reading (43 ms end-of-readout to application at 21 fps, search extract re-found by the fixer) scaled to 9 fps (100.4 ms, the favourable end; the frame-period scaling is a modelling step). NVIDIA treats 4-6 frames glass-to-glass as normal (extract), which includes capture and display and implies roughly 1-3 frames (111-333 ms) of transfer at 9 fps. At 3 frames the fast path is 712 ms (R-AI-1 credit 0.38, about -0.8 claimed) and the VLM path 1,416 ms; R-AI-2 holds while transfer ≤ 417 ms. A 1080p60 read mode or ROI capture would cut capture, transfer and vote, but no mode-switch latency is sourced, so it is not claimed.
19. **The zone channel is worse than assumed.** Zone recall 0.85 → 0.57 rests on a published trained detector (ENIGMA-51 mean p-mAP over first contact and de-contact, offline ActionFormer, read as recall: a mapping), a stand-in for gloved zone breaches. count.fp stays ASSUMED 0.05: the worker's 0.137 from rebar counting was withdrawn by the fixer (a resolved-but-wrong share the simulator has no slot for, and a larger count.fp raises simulated count recall; research/perception-gaps.md F3).

## 13. Per-requirement table

Private run by the cycle-2 fixer on 2026-12-05 (cycle day 2026-12-04): 300 runs, seed 7, `--tier both`, three copies of one scratch tree (other items' concurrent simulator and `model.yaml` edits included; sha256 engine.py 43469db5..., sim/perception.py 3adf5c95..., sim/run.py a1a94369..., sim/model.yaml 9c4daa02..., calc/sources.py f01d7eb9...). "Before" has this item's four files from git commit e77b8be (the last commit before this item); "worker" has them from 3f3cb40 (the worker's draft as the red team reviewed it); "rev 1.1" is the fixed design. HiFi: **before 58.1 score / 91.0 claimed / 46.8% evidence, $9,917; worker 60.2 / 89.2 / 51.3%, $9,403; rev 1.1 59.6 / 89.4 / 50.6%, $9,414**; no hard fail in any. The worker's own run (an earlier `model.yaml`) gave 58.4 → 60.5. LoFi read 65.5 / 92.1 / 53.7% in all three copies (concurrent LoFi edits; the worker's 66.6 / 92.1 / 54.5% is from its earlier tree). The grade is the evidence grade of the inputs as the scorer computes it.

| Req | Target | Value: before / worker / rev 1.1 | Credit: before / worker / rev 1.1 | Evidence: before / worker / rev 1.1 |
|---|---|---|---|---|
| R-BUD-1 (hard) | <= 10000 | 9,917 / 9,403 / 9,414 | 1.00 / 1.00 / 1.00 | 0.58 / 0.78 / 0.68 |
| R-DSP-1 | >= 45 | 47.6 / 47.6 / 47.6 | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-DSP-2 | >= 35 | 46.5 / 46.5 / 46.5 | 1.00 / 1.00 / 1.00 | 0.62 / 0.62 / 0.62 |
| R-DSP-3 | >= 2 | 5.13 / 4.88 / 4.88 | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-DSP-4 | >= 1.4 | 1.66 / 1.62 / 1.62 | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-DSP-5 | >= 0.7 | 0.61 / 0.708 / 0.708 | 0.78 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-DSP-6 | <= 0.6 | 0.0505 / 0.0505 / 0.0505 | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-DSP-7 | <= 0.3 | 0.504 / 0.504 / 0.504 | 0.80 / 0.80 / 0.80 | 0.50 / 0.50 / 0.50 |
| R-SNS-1 | >= 16 | 20.2 / 20.2 / 20.2 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| R-SNS-2 | == yes | yes / yes / yes | 1.00 / 1.00 / 1.00 | 0.75 / 0.75 / 0.75 |
| R-SNS-3 | <= 0.2 | 0.14 / 0.14 / 0.14 | 1.00 / 1.00 / 1.00 | 0.67 / 0.83 / 0.83 |
| R-SNS-4 | >= 90 | 88 / 88 / 88 | 0.90 / 0.90 / 0.90 | 0.50 / 0.50 / 0.50 |
| R-SNS-5 | >= 2 | 2 / 2 / 2 | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-AI-1 | <= 250 | 383 / 479 / 479 | 0.82 / 0.70 / 0.70 | 0.43 / 0.50 / 0.50 |
| R-AI-2 | <= 1500 | 1,073 / 1,184 / 1,184 | 1.00 / 1.00 / 1.00 | 0.58 / 0.67 / 0.67 |
| R-AI-3 | == yes | yes / yes / yes | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| R-AI-4 | >= 0.9 | 0.852 / 0.848 / 0.852 | 0.88 / 0.87 / 0.88 | 0.39 / 0.43 / 0.42 |
| R-AI-5 | >= 0.85 | 0.779 / 0.774 / 0.781 | 0.84 / 0.83 / 0.85 | 0.39 / 0.43 / 0.42 |
| R-AI-6 | <= 1 | 0.63 / 0.6 / 0.6 | 1.00 / 1.00 / 1.00 | 0.39 / 0.43 / 0.42 |
| R-AI-7 | <= 5 | 3.74 / 3.59 / 3.51 | 1.00 / 1.00 / 1.00 | 0.39 / 0.43 / 0.42 |
| R-AI-8 | >= 0.9 | 0.803 / 0.798 / 0.804 | 0.76 / 0.75 / 0.76 | 0.39 / 0.43 / 0.42 |
| R-WER-1 | <= 200 | 380 / 380 / 380 | 0.10 / 0.10 / 0.10 | 0.33 / 0.33 / 0.33 |
| R-WER-2 | >= 3 | 2.49 / 2.22 / 2.22 | 0.75 / 0.61 / 0.61 | 0.31 / 0.38 / 0.38 |
| R-WER-3 | == yes | yes / yes / yes | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-SAF-1 (hard) | == yes | yes / yes / yes | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |
| R-SAF-2 | == yes | yes / no / no | 1.00 / 0.00 / 0.00 | 0.00 / 0.50 / 0.50 |
| R-SAF-3 | >= 54 | 54 / 54 / 54 | 1.00 / 1.00 / 1.00 | 0.00 / 0.00 / 0.00 |
| R-SAF-4 | == yes | yes / yes / yes | 1.00 / 1.00 / 1.00 | 0.50 / 0.50 / 0.50 |

The fixer's changes against the worker draft: R-BUD-1 evidence 0.78 → 0.68 (the Sartorius 2024 list no longer grades as a current price) and the BOM +$11.28 (HDMI and Cat6 cables); count.fp back to ASSUMED (simulated rows' evidence 0.43 → 0.42; their values move by single-seed noise and the count.fp change, 0.848 → 0.852 on R-AI-4). The latency, transmittance and exposure values are unchanged; their wording and sensitivities changed.

## 14. Open questions

1. What do the DMGTX binocular driver board quote and lead time come to? Does it take a side-by-side 3840x1200 (or two-input) stream, and does it buffer a frame? What are its mass and power? (The one blocking quote, B-53; purchase conditions in section 1a.)
2. What are the internal clearance of the Uvex Stealth OTG, the measured VLT of the clear S3970HS (0.92 is Honeywell's generic clear figure; Z87.1's floor is 0.85) and the gray S3971HS, the S3971HS's USD price, and whether this SKU carries the Z87+ and D3 marks? ca.pipglobal.com, sps.honeywell.com and www.motion.com would verify them; none is an allowed host.
3. Will Lensabl, or a local lab, edge into a printed PA12 carrier; what is the polycarbonate/Trivex upcharge; what reflectance does its standard AR coating have (R-DSP-5 needs ≤ 1.246% per surface); and is any of its coatings rated for 70% ethanol (R-SAF-2)? lensabl.com and lensabl.zendesk.com are refused.
4. Is there an IMX519 Jetson driver for JetPack 7.2, and a Seeed J401 BSP for it? Does the Arducam U6279 LAN kit carry IMX519 at 4656x3496 on the Seeed J401 carrier (Arducam asks for NVIDIA carriers)?
5. What does the NorTronic 43536 cost in the US, and will Norbar supply its BLE data profile for a direct link? www.norbar.com answers 403 and its PDF URLs 404; protorquetools.com is refused.
6. What is the Sartorius Entris II BCE323I-1S price today (the list read is from June 2024; 2026 extracts run $1,640.72-$2,157.80, and Rice Lake's list is either 'Consult' or $2,650), its lead time, and does its own manual confirm SBI on RS232 and USB-C? shop.sartorius.com is refused and www.ricelake.com does not resolve.
7. What is the end-of-frame-to-application latency of Argus on the Orin NX at 4656x3496 / 9 fps over the LAN kit: about one frame (the 43 ms reading scaled) or 3-6 frames (NVIDIA replies)? forums.developer.nvidia.com and docs.nvidia.com would show the primary text; both are refused.
8. What does the DM-ADTTR-019 draw itself, and what are the IMX519 module, LAN-kit and AX210 draws? The Arducam and Intel datasheet hosts (www.arducam.com 403, cdrdv2-public.intel.com) are refused.
9. Does DisplayModule's $149 DM-ADTTR-028 HDMI-to-dual-LVDS board support the ECX343? It would replace about $800 of quoted board and converter and may cut one buffered frame.
10. What does a test lab charge for the Z87.1 high-velocity and high-mass impacts on the goggle with the head unit installed (FM-1)?
11. Which hosts would lift the BOM's grade-1.0 share from 36.0% to 80%? www.norbar.com (or a distributor page), anker.com, shop.luxonis.com and a current Sartorius price page (shop.sartorius.com) would together cover $4,386.93 of grade-0.5 dollars and reach 82.6% (section 1).
12. Which HDMI connector does the DM-ADTTR-019 take (full size, mini or micro), and does the A110A ship with a USB-C to C cable? The 019 store page names neither; anker.com is refused.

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
| Channels cite data/perception-channels.yaml: voice 0.9 → 0.74; step 0.85 / 0.03 → 0.816 / 0.064; zone fp 0.01 → 0.32; count min_px 12 → 14 (tiled), fp 0.02 → 0.05 (ASSUMED); detail min_px 10 → 14, fp 0.02 → 0.074; well sigma 1.0 → 2.84 (2.89 since cycle 2: 2.45 mm per event, simulator-equivalent 2.89) and well_alerts true → false | the ASSUMED values were optimistic against every published result | R-AI-4 0.923 → 0.895 (credit 0.99); R-AI-5 0.842 → 0.814 (0.98 → 0.92); R-AI-8 0.867 → 0.838 (0.92 → 0.84); R-AI-6 0.14 → 0.58/h and R-AI-7 3.67 → 4.23/h (both still pass) |
| ask/cue severity thresholds research note → ASSUMED | the note gives no threshold value | evidence only |

Channel what-ifs on the fixed design (100 runs, seed 7; single runs, so differences under about 0.01 are noise):

| Scenario | Recall | Before commit | FA/h | Asks/h |
|---|---:|---:|---:|---:|
| Fixed design | 0.895 | 0.814 | 0.58 | 4.23 |
| Worker's well (1.0 mm, alerts on) | 0.916 | 0.828 | 0.61 | 3.86 |
| Well 2.84 mm with alerts on (cycle-1 value; 2.89 since cycle 2) | 0.919 | 0.841 | 3.18 (fails R-AI-6) | 3.95 |
| Worker's step (0.85 / 0.03) | 0.891 | 0.796 | 0.56 | 4.08 |
| Step fp 0.38/min (IndustReal's step rate) | 0.901 | 0.827 | 0.53 | 5.12 |
| Worker's zone fp 0.01 | 0.893 | 0.809 | 0.20 | 4.11 |
| Worker's count and detail | 0.904 | 0.818 | 0.56 | 4.15 |
| Worker's voice 0.9 | 0.888 | 0.822 | 0.55 | 4.36 |
| All worker channel and latency values | 0.923 | 0.842 | 0.14 | 3.67 |

The step row shows the simulator flaw: a higher step `fp_per_min` raises the before-commit catch. The design uses the program-rate 0.064/min, not IndustReal's 0.38/min, which would raise the score further.

## 16. Cycle 2 (rev 1.1): orderable BOM and evidence

Item hifi-rev1-1-orderable-evidence (backlog B-22, B-2), 2026-12-04. Every change below is sourced or derived from sourced inputs; values that got worse were kept worse.

| Change | Source | Effect |
|---|---|---|
| $300 ASSUMED small-parts line itemised into ten priced lines (DFR0884, Seeed C-to-A x2, second StarTech cable, USB31CAADP, Jameco and Adafruit DC plugs, Condor pouch, MJF stylus and plates, Grove M2 packs, Seeed USB-RS232); Norbar #43513 dropped (no price found; direct BLE, #43513 as quoted fallback) | `data/hifi-parts.yaml` (3 read, 6 extracts, 1 derived) | no ASSUMED price line left |
| J4012 CONFLICT settled at Seeed's US $1,451.99 (read); RobotShop $1,668.18 kept as the high-value sensitivity | `data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd` | -$216.19; grade 1.0 |
| Mettler ME203E ($2,125.30 web promo, extract) → Sartorius Entris II BCE323I-1S ($1,920 June 2024 US list, read) with SBI | `data/hifi-parts.yaml#sartorius-entris-ii-bce323i-1s` | -$205.30; grade 0.5 after the fixer (a dated list, not a current price); `connected_tools` still 2 kinds; its `mass_g_range` [0.001, 320] lets the simulator credit WL-4 mass steps to the balance (the ME203E record had none): about +0.002-0.006 on R-AI-4/5/8 and +0.1 score (fixer run: 59.5 without the range, 59.6 with it) |
| Shokz OpenComm2 ($199 record recall) → OpenComm2 2025 Upgrade, Bluetooth-only ($159.95, extract) | `data/hifi-parts.yaml#shokz-opencomm2-2025-upgrade` | -$39.05 |
| Both near-focus lens pairs AR coated (standard, extract), $127 each (high of the $77/$97/$127 conflict) | `data/hifi-parts.yaml#lensabl-sv-pc-ar-pair`, `#lensabl-sv-cr39-ar-pair` | +$60 |
| display.transmittance 0.610 → 0.708, luminance 630 → 686 nit, dimming 0.119 → 0.138, at 0.98% per surface, the higher of two lab two-layer sol-gel AR samples on glass (PMC9716534; not Lensabl's coating); passes only with each surface ≤ 1.246% and the goggle ≥ 0.910 | `data/hifi-parts.yaml#ar-coating-reflectance-spectacle-lens` (PMC9716534, Revak 1979; read) | R-DSP-5 0.78 → 1.00; R-DSP-4 1.66 → 1.62; R-DSP-3 5.13 → 4.88 |
| Protector: S3970HS In Stock at Motion $30.38 (extract), VLT 0.92, 96 g (CONFLICT); gray S3971HS at a derived $32.88. Zoro and DK Hardware flag the SKU discontinued (fixer), so availability is not settled; in-stock fallbacks named | `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs`, `#uvex-stealth-otg-s3971hs` | +$2.50 |
| U6279 LAN kit at the $69.20 high (was $49.99) | `data/hifi-parts.yaml#arducam-lan-extension-orin` | +$19.21 |
| camera.exposure_ms ASSUMED → derived light check (libcamera IMX519 tuning, interpolated AGC target: 11.0x gain at 500 lx, 18.2x at 300 lx; 16x sensor cap; Raspberry Pi stack, Jetson gain range is FM-9) | raw.githubusercontent.com (read) | R-SNS-3 evidence 0.67 → 0.83 |
| latency.fast.transfer 5 ASSUMED → 100.4 (UNVERIFIED extract scaled by frame period, CONFLICT); latency.vlm.transfer 20 ASSUMED → 130.2 (UNVERIFIED) | Argus forum and VPI table extracts | R-AI-1 383 → 479 ms (credit 0.82 → 0.70; 712 ms and 0.38 at 3 frames); R-AI-2 1,073 → 1,184 ms (a pass while transfer ≤ 417 ms; text prompt under about 450 tokens) |
| power.items.displays_and_driver 2.0 ASSUMED → 6.2 derived | DMGTX datasheet panel power; DM-ADTTR-028 and -016 store pages (read) | R-WER-2 2.49 → 2.22 h (credit 0.75 → 0.61) |
| safety.cleanable true ASSUMED → **false** | Lensabl lens-plan exclusion (extract) | R-SAF-2 credit 1.00 → 0.00 (claimed about -1.65) |
| ai.channels.zone.recall 0.85 ASSUMED → 0.57, citing `data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall`: mean p-mAP 56.97% over first contact and de-contact at 1 s (arXiv 2309.14809 Table 3, offline ActionFormer), read as recall at P = R (a mapping). count.fp: the worker's 0.137 was withdrawn by the fixer and stays ASSUMED 0.05 (research/perception-gaps.md F3) | `data/perception-gaps.yaml` (side item) | rev 1.1 against before: R-AI-4/5/8 0.852 / 0.781 / 0.804 against 0.852 / 0.779 / 0.803 (with the balance range above), R-AI-6/7 0.60 and 3.51 /h against 0.63 and 3.74 |
| well.sigma_mm 2.84 → 2.89 (2.45 mm per event) | `data/perception-channels.yaml#chan-well-marker-tool.sigma_mm` (side lane) | none: well alerts stay off |
| HoloLens 2, ML2 and eyebox text corrected (side lane) | `data/enterprise-ar-headsets.yaml`, DMGTX datasheet | none |

Left ASSUMED, each with its FM: tool.p (FM-12; the perception-gaps search found no published delivery rate), count.fp (FM-16; F3 null result), fast.decide (FM-10), conversion_eff and the camera and radio draws (FM-8), ip_code (FM-14; no derivation exists for the head unit), four head-mass parts (FM-2), the two severity thresholds (FM-17). No new ASSUMED leaf was added. Evidence 37.0 → 40.0 grade points of 79 leaves (46.8% → 50.6%; the worker's 40.5 / 51.3% counted count.fp). BOM grade 0.58 → 0.68; dollars at grade 1.0 19.1% → 36.0% (target 80% not met; blocking hosts in section 1; the worker's 56.4% graded the 2024 Sartorius list as a current price). The ROI capture mode for R-AI-1 was not adopted: no mode-switch latency is sourced.

**Cycle-2 red-team fixes (fixer, 2026-12-04).** Three lenses (sources, engineering, integrity) reviewed the worker's draft; these changes followed:

| Finding | Change |
|---|---|
| count.fp 0.137 not supported by the record it cited; resolved-but-wrong share with no simulator slot; source CONFLICT (engineering, integrity) | back to ASSUMED 0.05 (pre-cycle value); FM-16 pass reports wrong-count and abstention rates |
| Sartorius $1,920 graded 1.0 though a June 2024 promo-list price (all three) | price_src UNVERIFIED (grade 0.5); same-SKU 2026 extracts listed; grade-1.0 share 56.4% → 36.0%, BOM grade 0.78 → 0.68 |
| High-value table left out same-SKU highs (sources, integrity) | added DK Hardware $47.14 for both goggles, Krackeler $2,157.80 for the balance, The Pi Hut for the B0371; conflicts-high total $9,624.16 → $9,909.46, margin $90.54, driver-board ceiling $791.54; risk rows for Rice Lake's disputed $2,650 (fails), the 43502-priced NorTronic (fails) and the Shokz UC fallback |
| "Single blocking quote" hid the Norbar BLE data path and Lensabl's written yes (all three) | both are now named order conditions in section 1a; the driver board stays the only blocking price quote |
| HDMI cable and a head-to-belt Cat6 cable missing (engineering, integrity) | Seeed flat HDMI 1 m $3.95 (read) and Monoprice Cat6 7 ft $7.33 (extract) added; total $9,403.07 → $9,414.35 |
| "Worst published two-layer AR" overstated a lab sol-gel sample; goggle break-even unstated (sources, integrity, engineering) | wording narrowed everywhere; goggle ≥ 0.910 needed, bare polycarbonate 0.901; Lensabl's per-surface Rv is an order condition |
| fast.transfer 'derived' from an extract plus an unsourced scaling; optimistic end of a CONFLICT; R-AI-2 limits stale (all three) | src now UNVERIFIED (43 ms re-found in an extract), CONFLICT note says glass-to-glass is a different quantity; break-evens (≤ 417 ms) and the 3-frame sensitivity stated; prompt limit 600 → 450 tokens; g2b 1,155 → 1,266 ms |
| exposure_ms used a flat y_target (sources) | interpolated target: 11.0x at 500 lx, 18.2x at 300 lx, 4.55 ms at 16x; the tuning file's normal-mode gain cap is 8x, so a custom exposure mode is needed; Jetson gain range is FM-9 |
| zone.recall wording (sources, integrity) | cites the side item's record; mean over two classes, offline, AP-as-recall mapping stated |
| Stale 4.99 h, bus current, proxy power, HFP path, unsourced vent type, unpriced bank cables (engineering, integrity) | corrected or stated as checks and unpriced items in sections 1, 9, 10 and 11 |


