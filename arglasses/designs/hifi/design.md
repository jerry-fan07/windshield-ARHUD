# HiFi rev 2.1 "Bench-Ramp": a buildable binocular design for $8,619

This is a binocular see-through head unit and a belt computer. It uses:

- two DisplayModule DMGTX0068WUNA 50° array-waveguide engines;
- a -2.00 / +2.00 D push-pull lens pair, both AR coated, which puts the overlay at the 45 cm work distance. The eye-side lens is polycarbonate (or Trivex), so it also shields the eye from the glass waveguide;
- **rev 2:** a Luxonis OAK-FFC 4P USB base board (RVC2, BNO086 IMU) carrying two OV9282 global-shutter modules, which track AprilTags on the plate or fixture, and one OAK-FFC-IMX378 **auto-focus** 12 MP module for reading labels. It replaces the OAK-D SR, the Arducam IMX519, its U6279 LAN kit and the Cat6 cable, and moves the world camera from CSI to USB;
- a Jetson Orin NX belt unit (owned reComputer J4012), which runs detection, OCR, ASR and a Qwen3-VL-4B VLM fully offline;
- two worn 99.75 Wh banks, ORed for hot swap;
- a certified Uvex Stealth OTG Z87.1 goggle over the whole head unit. A gray goggle of the same model is swapped in before going onto the ramp;
- two live connected tools: a Norbar NorTronic 43536 BLE torque wrench and, **rev 2**, a Sartorius Picus 2 LH-747041 5-120 µL electronic pipette in host-commanded mode. The Entris II balance and its USB-RS232 converter are removed;
- **rev 2:** the UI requires the spoken step confirmation before it advances (voice compliance 0.95);
- **rev 2.1:** a late GPU warp and a constant-acceleration head predictor, budgeted with the pose term 0-100 mm off a tag plane and within 100 mm laterally of a tag centre; registration is 0.301°, 0.001° over the 0.3° target, with two ASSUMED terms in motion-to-photon (section 6).

Every number below is graded in `designs/hifi/params.yaml`. FM-n refers to the numbered first measurements in section 11. Section 1a is the order sheet. Section 15 lists what the cycle-1 red-team fix changed, section 16 what cycle 2 (rev 1.1) changed, section 17 what rev 2 (cycle 3, item hifi-rev2, backlog B-44) changed, and **section 18 what rev 2.1 (cycle 4, item hifi-rev2-1, backlog B-77) changed, with its before/after scores**.

## 1. Budget (market price, owned items included)

The ramp dimmer, the on-prem VLM host and the eye tracker are deliberately $0 (see section 3). Every line is in `designs/hifi/bom.csv` and cites a record in `data/`; the order sheet (section 1a) gives vendor, SKU, URL, stock and lead time per line.

| Group | Parts (BOM lines) | USD | Price grade |
|---|---|---:|---|
| Optics pair | 2x DMGTX0068WUNA $899 (store JSON read); USB-C binocular driver board $701 (**blocking quote**, proxy, unchanged); DM-ADTTR-019 HDMI→USB-C $99 (read) | 2,598.00 | 1.0 / 0.5 / 1.0 |
| Video link and adapter supply | Seeed flat HDMI 1 m $3.95 (read; J4012 → DM-ADTTR-019); StarTech USB315CCV2M 2 m USB-C $35.99; DFRobot DFR0884 15 V→5 V 3 A buck $8.50; 2x Seeed USB-C to A 1 m $2.50 (read; the second is cut for the OAK-FFC 4P 5 V lead, fixer) | 53.44 | 1.0 / 0.5 / 0.5 / 1.0 |
| Near-focus lenses | Lensabl -2.00 D polycarbonate/Trivex AR pair $127 (eye side); Lensabl +2.00 D CR-39 AR pair $127, 54 x 45 mm (world side) | 254.00 | 0.5 (search extracts; $77/$97/$127 seen, settled at the high; lensabl.com refused) |
| Tracker and world camera (rev 2) | Luxonis OAK-FFC 4P $209; 2x OAK-FFC-OV9282 $59.99; OAK-FFC-IMX378 AF $79.99 (rev 2.1: the AF product's search extract, UNVERIFIED; was the FF product's $84.99, ASSUMED); StarTech USB315CCV2M 2 m $35.99; StarTech USB31CAADP C-to-A adapter $14.99 | 459.95 | 0.5 / 0.5 / 0.5 / 0.5 / 0.5 |
| Protector and dimmer | Uvex Stealth OTG S3970HS clear $30.38 (Motion extract); S3971HS gray $32.88 (derived proxy) | 63.26 | 0.5 |
| Frame, targets, hardware | MJF PA12 frame and two lens carriers, 3 iterations $144 (derived); SPAAM stylus + 3 tag plates $44 (derived); 2x Seeed Grove M2 screw packs $2.20 (read) | 192.40 | 0.5 / 0.5 / 1.0 |
| Audio | Shokz OpenComm2 2025 Upgrade (Bluetooth-only) | 159.95 | 0.5 |
| Compute | reComputer J4012 Orin NX 16GB, **owned, at market** $1,451.99 (Seeed US warehouse, read); Intel AX210 kit $27.99 | 1,479.98 | 1.0 / 0.5 |
| Batteries and power path | 2x Anker Prime 26K 99.75 Wh $229.99; Pololu #5398 $9.95; 2x Adafruit HUSB238 $5.95; Jameco 2.5 mm DC plug 5-pack $3.95 (a spare plug ends the OAK-FFC 4P 5 V lead); Adafruit #369 2.1 mm DC plug $2.00; Condor MA8-008 belt pouch $22.19 | 509.97 | 0.5 |
| Connected tools (rev 2) | Norbar NorTronic 43536 BLE $1,677.95 (proxy: the 43506's price); Sartorius Picus 2 LH-747041 $1,170 (pipette.com extract) | 2,847.95 | 0.5 / 0.5 |
| **Total** | 30 BOM lines, no allowance line | **8,618.90** | **39.0% of dollars at grade 1.0; BOM grade 0.70 (0.695; private scorecard, R-BUD-1 evidence); no line at grade 0** |

**Margin.** At the prices used the total is **$8,618.90** (rev 2: $8,623.90; rev 1.1: $9,414.35) and the margin **$1,381.10**. It meets the $8,700 aim by $81.10. With every price conflict at its high value (**conflicts-high worst case**) the total is **$9,609.46** and the margin **$390.54**, unchanged by rev 2.1: the IMX378 nominal fell $5.00 and its high-value row rose by the same $5.00 (the cycle-3 worker's draft had $9,516.46; the cycle-3 fixer added the IMX378 and Anker highs from red-team extracts):

| High-value sensitivity | Add |
|---|---:|
| Picus 2 LH-747041 at Cenmed $1,716.04 (search extract; Cenmed's own list $1,906.72) instead of pipette.com's $1,170 | +546.04 |
| J4012 at RobotShop US $1,668.18 (never re-found) instead of Seeed's $1,451.99 | +216.19 |
| NorTronic at the 43506 extract's MSRP $1,775.61 (same extract as the $1,677.95 'Now' price) | +97.66 |
| S3970HS at DK Hardware $47.14 (search extract, URL marked discontinued) instead of Motion's $30.38 | +16.76 |
| S3971HS proxy at the same $47.14 instead of $32.88 | +14.26 |
| Adafruit #369 at DigiKey US $3.14 | +1.14 |
| Seeed accessories ($13.35) at +3.79%, the J4012's US-over-CN/DE warehouse ratio (1,451.99 / 1,399) | +0.51 |
| IMX378 AF at Newegg $117.99 (red-team and fixer search extracts 2026-12-05; a similarly named $123.99 listing is not confirmed as the AF module; newegg.com refused) instead of the $79.99 carried (rev 2.1) | +38.00 |
| 2x Anker A110A at $259.99, the regular price implied by a 'Save $30.00' tag next to $229.99 on Anker's US page (extracts 2026-12-05; eufy and soundcore list $229.99; anker.com refused) | +60.00 |
| OAK-FFC 4P ($209 against a $199 VAT-inclusive listing), Lensabl pairs, Pololu, HDMI cable: already at the high of their conflicts | 0 |

The Picus nominal is the options record's $1,170 (data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041); Sartorius's own 2026 US suggested list is $1,310.19 (flyer extract, special $917.13), which would make the nominal total **$8,759.09**, $59.09 over the $8,700 aim and still $1,240.91 under the cap.

Risks not in the total (unconfirmed or not a same-SKU US price), each with its effect on the conflicts-high total:

| Risk | Effect |
|---|---|
| NorTronic 43536 priced like RS UK's 868 MHz 43502 (GBP 1,984.08 ex VAT, about $2,678.51 at 1.35 USD/GBP, recall; different market and radio) | +902.90: **$10,512.36, R-BUD-1 fails at high values** |
| NorTronic 43537 (33-330 N·m) so that AM-1's 150 lbf·ft becomes a tool read: $2,506.94 or $3,090.36 (extracts, CONFLICT) in place of the 43536 | $10,340.79-$10,924.21, fails |
| Picus 2 at Cenmed's list $1,906.72 instead of its $1,716.04 | +190.68: $9,800.14 |
| Shokz OpenComm2 UC with USB dongle ($199.95) if BlueZ HFP fails on L4T (build step 4) | +40.00: $9,649.46 |
| Second Picus 2 LH-747101 (100-5,000 µL, $1,150 stale 2024 list) to put WL-1 mm_water 422 and mm_mix 1056 on a tool | nominal $9,768.90; conflicts-high $10,759.46 |

Not in any total because no figure exists: the Lensabl polycarbonate/Trivex upcharge; any NorTronic 43536 premium over the 43506; the Norbar #43513 USB Bluetooth Smart adapter if Norbar does not supply the BLE profile; the hook-up wire that extends the OAK-FFC 4P 5 V lead if the cut 1 m Seeed cable does not reach the brow; a Micro-USB to USB-A cable for the Picus 2 USB-CDC fallback and bench bring-up (the pipette's port is Micro-USB per the third-party driver; whether one ships with the pipette is not read); two USB-C to C cables (3 A) from the banks to the HUSB238 triggers if the A110A box has none; a Premium High Speed HDMI cable if the $3.95 one drops the 3840x1200 link; hook-up wire; shipping and tax. The ChArUco target for the OV9282 stereo calibration is printed in-house on the calibration plate (record hifi-mjf-stylus-and-tag-plates; the AndyMark board, $51 pre-order extract, is the alternative). A USB-C PD charger for the banks is support equipment and is excluded. In the boxes (docs catalog, read with curl 2026-12-05): each FFC module ships with a 15 cm FFC cable, and the OAK-FFC 4P with a mains supply and a 1 m USB-C to A cable (neither used on the belt).

**Driver-board ceiling.** The DisplayModule driver-board proxy line is unchanged ($701, quote B-53). R-BUD-1 (hard) holds if the quote stays under $701 + $390.54 = **$1,091.54** with conflicts high (or $701 + $1,381.10 = **$2,082.10** at the prices used; rev 2: $2,077.10). Rev 1.1's ceilings were $791.54 and $1,286.65; the cycle-3 worker's draft had $1,184.54.

**Landed estimate (P10, unscored; R-BUD-1 is pre-tax parts).** Nominal $9,267.90 = $8,618.90 + tax $649.00 at 7.53% (`requirements/requirements.yaml` reference.sales_tax_rate, UNVERIFIED); shipping is not read. At conflicts high it is $9,609.46 x 1.0753 = **$10,333.05, over $10,000**, so the P10 §8 order-day landed gate applies: a dated checkout copy of each vendor's shipping and tax, and if it is over the cap, substitute or stop and ask the user (B-53).

Price evidence:

- **Grade 1.0 (read on the vendor's page): $3,362.34, 39.0% of dollars**, below the 80% target. Read with curl: the two engines, the DM-ADTTR-019 and the J4012 (Seeed US warehouse, B-37). Read with WebFetch where curl got a Cloudflare 403: the Seeed HDMI cable, two USB-C to A cables and Grove packs.
- Grade 0.5: every other line. Most are prices seen only in a search-engine extract of a vendor page that the proxy refuses (`UNVERIFIED: search extract of <URL>`); four lines are derived (driver-board proxy, the two MJF prints, gray goggle).
- Grade 0: none since rev 2.1. The IMX378 AF line (was $84.99, the fixed-focus product's price, ASSUMED) now carries the AF product's $79.99 search extract with every host tried named (UNVERIFIED, 0.5; `data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af.price_src`).
- **Every line of $100 or more below grade 1.0 now names why** (rev 2, B(2) of the plan; the record's price_src carries host, tool and error, all seen 2026-12-05 unless marked "scout"):

| Line | USD | Status of the read |
|---|---:|---|
| NorTronic 43536 | 1,677.95 | www.norbar.com (an allowed host) answers curl with a Cloudflare 403 "Attention Required!" page and WebFetch with 403; protorquetools.com: proxy CONNECT 403 to curl, WebFetch ENOTFOUND (scout) |
| Picus 2 LH-747041 | 1,170.00 | pipette.com and shop.sartorius.com: proxy CONNECT 403 to curl ("no rule or network setting allows this host"); www.sartorius.com: Akamai 403 "Access Denied" to curl, and WebFetch reads it but its Picus 2 and OEM pages show no price (fixer, 2026-12-05); shop.sartorius.com WebFetch ENOTFOUND (scout) |
| Binocular driver board | 701.00 | derived from two prices read on www.displaymodule.com; the board itself is quote-only (unchanged by rule D) |
| 2x Anker Prime 26K | 459.98 | www.anker.com: proxy CONNECT 403 to curl; WebFetch ENOTFOUND (scout) |
| Lensabl pairs (2 lines) | 254.00 | www.lensabl.com: proxy CONNECT 403 to curl; WebFetch ENOTFOUND (scout) |
| OAK-FFC 4P | 209.00 | shop.luxonis.com: proxy CONNECT 403 to curl; WebFetch ENOTFOUND (scout). The docs host is open and was read (mass, power, USB) |
| 2x OAK-FFC-OV9282 | 119.98 | shop.luxonis.com: proxy CONNECT 403 to curl (record price_src); WebFetch ENOTFOUND (scout) |
| Shokz OpenComm2 2025 Upgrade | 159.95 | shokz.com: proxy CONNECT 403 to curl; WebFetch ENOTFOUND (scout) |
| MJF frame (derived) | 144.00 | team.ucdavis.edu: proxy CONNECT 403 to curl; jlc3dp.com: proxy CONNECT 403 (scout); a print-service quote would replace it |

Lines under $100 keep their rev 1.1 host notes (StarTech, Uvex, AX210, Pololu, Adafruit, DFRobot, Jameco, Condor). Reading the NorTronic, Picus and Anker prices on a vendor page would lift the grade-1.0 share to 77.4%; adding the OAK-FFC 4P, 79.8%; adding the Shokz headset as well, 81.7%.

### Eye-tracking decision: none

Gaze cannot close registration, and the parallax that eye tracking would fix is small at a near virtual image.

**Cost.**

- Pupil Neon starts at EUR 6,250 (item brief; the record `pupil-labs-neon` has no price). Adding it to this BOM's $2,598 optics path and $1,451.99 compute alone passes $10,000 at any rate above 0.95 USD/EUR; added to the $8,619 total it passes the cap at any rate above 0.22 USD/EUR.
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
   This rev places the image at 0.44 m, so the error is about the same. Added in quadrature to the rev 2.1 budget of 0.301°, it gives 0.305-0.315° (it is not in the R-DSP-7 metric). Slip after calibration is measured in FM-4.
2. **No gaze-intent signal for the assistant.** It cannot know which well or fastener the user is looking at.
3. **SPAAM must be repeated at each donning** and after a goggle swap. This takes about 1-2 min (FM-4).

## 1a. Order sheet

Seen date 2026-12-04 for every line kept from rev 1.1, 2026-12-05 for the four rev 2 lines (9, 9a, 9b, 28). "Read" = the price was read on the vendor's own page (curl, or WebFetch where curl got a 403); "extract" = seen only in a search-engine extract. Stock is as shown in the source; "not shown" means the source gives no stock wording. Lead times are not published by any source unless stated.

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
| 9 | Luxonis | OAK-FFC 4P (USB) | https://shop.luxonis.com/products/oak-ffc-4p | 1 | 209.00 | extract (one listing $199 VAT included, CONFLICT) | shipping (data/hifi-rev2-options.yaml) | not published |
| 9a | Luxonis | OAK-FFC-OV9282 | https://shop.luxonis.com/products/oak-ffc-ov9282 | 2 | 59.99 | extract | shipping (as line 9) | not published |
| 9b | Luxonis | OAK-FFC-IMX378 **AF** (SKU A00358; not -FF, not -W) | https://shop.luxonis.com/products/oak-ffc-imx378 | 1 | 79.99 | extract (rev 2.1: the AF product at $79.99 in the Luxonis shop extract, Knox Labs $79.99 corroborates; was the FF product's $84.99; Newegg $117.99 is the high; every host tried is named in the record) | **CONFLICT** (extracts 2026-12-05): Luxonis shop '51 units in stock' (undated) and Knox Labs in stock, against Luxonis checkout out of stock (cycle-3 red team); Roboflow store (https://store.roboflow.com/products/oak-ffc-imx378) '51-100' in stock; Arducam on request | Knox Labs 'ships in 1-3 business days' (extract); **order condition**: AF module, price and stock at order |
| 10 | Newegg (StarTech) | USB31CAADP | https://www.newegg.com/STARTECH-USB-Cables/BrandSubCat/ID-1762-2840 | 1 | 14.99 | extract | not shown | not published |
| 13 | Motion (PIP/Uvex) | S3970HS (Motion 07476735) | https://www.motion.com/products/sku/07476735 | 1 | 30.38 | extract | **In Stock** at Motion; Zoro and DK Hardware flag the SKU discontinued | "shipping time may vary"; fallbacks: S3970HSF (fabric band, Zoro $27.59 extract, data/eye-protection-integration.yaml#eyepro-uvex-stealth-otg-s3970hsf) or Uline S-20753 $27 "ships today" |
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
| 27 | Pro Torque Tools (Norbar) | 43536 (priced as 43506) | https://protorquetools.com/1-2-dr-14-75-147-5-ft-lbs-20-200-nm-norbar-nortronic-electronic-torque-wrench-43506 | 1 | 1,677.95 (proxy) | extract (MSRP $1,775.61 in the same extract) | not shown | not published; distributor confirms; **order condition**: BLE profile or #43513 price in writing |
| 28 | Pipette.com (Sartorius) | Picus 2 LH-747041, 1-channel 5-120 µL | https://pipette.com/LH-747041.html | 1 | 1,170.00 | extract ("original price"; sale $1,116.41) | shipping (data/hifi-rev2-options.yaml) | not published; **order condition**: decimal command volumes and the API manual, below |

Lines 11, 12, 12a and 29 of rev 1.1 (Arducam B0371, U6279 LAN kit, Cat6 cable, Seeed USB-RS232) are gone, and so is the Sartorius Entris II (old line 28). Order line 4 (qty 2) covers two bom.csv rows (the video link and the OAK-FFC 4P cable), so the sheet has 29 lines (1-10 and 13-28, plus 3a, 9a and 9b) for the 30 BOM rows.

**The blocking quote (line 2, backlog B-53).** It is the only price that cannot be read from a page; the line is unchanged in rev 2. (Other lines carry order conditions that gate a function rather than a price: see below.) Purchase conditions, all in writing from DisplayModule before the DMGTX pair is ordered:

1. price, and lead time for the board and the two engines together;
2. input mode: side-by-side 3840x1200 (or two inputs) at 60 Hz giving each eye its own image (a6); a mirror-only board is refused;
3. no frame buffering (line-buffered), or its added latency in ms (section 6);
4. power draw at 5 V (the design carries the $149 DM-ADTTR-028's 2 W as a proxy) and mass (FM-2);
5. whether the DM-ADTTR-028 dual-LVDS board drives the ECX343 (open question 9), which could replace lines 2 and 3.

If the quote exceeds **$1,091.54** (conflicts high) or **$2,082.10** (prices used), R-BUD-1 fails. The exact questions to send are open question 1 (section 14). The first recovery is the DM-ADTTR-028 route (about $650 less, if it drives the ECX343; section 3).

Order conditions that gate a function:

- **Norbar BLE data path (line 27), blocking for the live torque link.** Norbar's BLE (GATT/ASCII) data profile in writing, or a written price for the USB Bluetooth Smart adapter #43513, the only documented live-data path (handbook 34472, extract), whose price is found nowhere. Without one, `connected_tools[0]` is not buildable live. The distributor also confirms the 43536 price.
- **Picus 2 command interface (line 28), blocking for the live pipette link (rev 2).** In writing from Sartorius's OEM team ("Contact Us for Integration Help and Documentation", OEM dispensing page, read 2026-12-04 per data/hifi-rev2-options.yaml) or in its API Integration Manual: (1) that a host-commanded aspirate or dispense takes a 0.1 µL volume (84.5 µL; the only open driver read sends whole microlitres, so 84.5 goes out as 84, `data/hifi-parts.yaml#sartorius-picus-2-lh-747041.driver_volume_rounding`); (2) that the completed-action report carries the volume; (3) the Bluetooth SPP or USB-CDC link from a Linux host; (4) the command volume unit of the LH-747041 (GET_NOMINAL_VOLUME / GET_MIN_VOLUME; the open driver's microlitre unit is stated only for the 5,000 µL model, `#sartorius-picus-2-lh-747041.driver_volume_rounding`); (5) a documented semi-automated command in which the pipette waits for the user's trigger (the open driver implements only Protocol mode, which moves the piston at once and auto-confirms the on-device prompt; a host-timed aspirate on a hand-held pipette is unusable, because the host does not know when the tip is in the liquid). The host never auto-confirms the motor-control prompt. Without (1), WL-1's two 84.5 µL primer steps go back to the camera, where 84.5 and 8.45 collide (section 17). Confirm the US price (the $1,170 is an extract; Sartorius's 2026 suggested list is $1,310.19 by extract).
- **Lensabl (lines 7-8), blocking for R-DSP-5 and the eye-side impact shield.** A written yes that it edges into a 3D-printed full-rim carrier, the polycarbonate/Trivex upcharge, and the per-surface reflectance of its standard AR coating (R-DSP-5 needs ≤ 1.246%). The fallbacks lose what the lenses are for: glass is not acceptable on the eye side, Newport KPC064 is uncoated N-BK7 glass, and Edmund #45-289 is single-layer MgF2 coated; a local optical lab is unpriced.
- **IMX378 (line 9b).** Order the auto-focus module: the fixed-focus -FF focuses only from 50 cm (`#luxonis-oak-ffc-imx378-af.ff_variant_min_focus_mm`) and would defocus 2 mm labels at 40 cm. Rev 2.1: its price is the AF product's $79.99 search extract (UNVERIFIED), confirmed at order. Stock is a CONFLICT: if Luxonis is out, Knox Labs and the Roboflow store list it in stock (extracts). Fit: the docs catalog says the module fits 'any of the RVC2 OAK-FFC baseboards (OAK-FFC 3P, OAK-FFC 4P, ...)' and ships with its 15 cm FFC cable. The 4P has 'two 2-lane MIPI and two 4-lane MIPI' camera ports (docs read with curl 2026-12-05); the page does not say which sockets are 4-lane, so the silkscreen is checked at build step 4 and the IMX378 goes on a 4-lane socket (cycle-4 fixer: the worker's 'ports A or D' was not on the page). The named alternative, the Arducam B0414 IMX378 AF module ($29.99 extract, on request; 17.5 px per character, 10 cm focus), is not adopted: its fit to the 4P without a carrier or Arducam's 22-to-26-pin cable is not published (`data/hifi-rev2-1.yaml#hifi-rev2-1-arducam-b0414`).
- Shokz (line 18): the Bluetooth-only headset puts the microphone on BlueZ HFP over the AX210 (build step 4); the UC version with USB dongle (+$40) is the fallback.

## 2. What and why

| Requirement | How this design meets it |
|---|---|
| R-DSP-1/-2: 45° FOV and 35 ppd | The DMGTX0068WUNA is the 50°, 1920 px engine found in the DisplayModule store. The DMHYX0060FHNA ($1,099) publishes no optics type, see-through T or eye luminance. The 40° ARM-105 that `stack-hifi-a-2x-arm-105` relied on is no longer in the 278-product store listing (read 2026-12-04). |
| R-DSP-6: near focus | A push-pull pair moves the overlay to about 0.44 m without changing the world. |
| R-DSP-7: registration | AprilTags on the plate or fixture are tracked by two OV9282 global-shutter modules on the OAK-FFC 4P (rev 2; BNO086 IMU on the board), and a stylus SPAAM calibration is done per user. Rev 2.1: a late GPU warp at Monado's default schedule and a constant-acceleration predictor bring the budget to **0.301°** (section 6; rev 2: 0.504°, a miss; the cycle-4 worker's draft had 0.297° before the lateral pose lever was added). It misses by 0.001° on comparables from other systems with two ASSUMED terms (one buffered frame kept, the J4012 meeting the warp lead), passes with overlays within 50 mm of a tag centre (0.298°), and fails with a second buffered frame, a constant-rate predictor (Monado's stock one) or the worst-case predictor ratio; FM-3 and FM-5 decide. |
| R-SNS-1/-2: label pixels and focus | Rev 2: the OAK-FFC-IMX378 AF gives 4056 px over 69° H, **16.8 px** per 2 mm character at 40 cm (target 16; the IMX519's 20.2 is given up), and focuses from 10 cm (Luxonis focus-type page, read). It moves the world camera from CSI to USB, which removes the CSI-on-JetPack-7 risk (g2b) and the LAN kit. |
| R-AI-3: offline | An on-device VLM is benchmarked by NVIDIA on exactly this module. |
| R-AI-4/-5/-8: catches | Rev 2: the UI requires a spoken step confirmation before it advances (voice compliance 0.95, section 17), and the Picus 2 takes the WL-1 primer and WL-2 transfer volumes off the camera. |
| R-SAF-1: Z87.1 | It is met only by wearing a certified goggle over everything. A custom frame cannot claim Z87.1. |
| R-BUD-1 | The two connected tools take $2,847.95, 28% of the cap (rev 1.1: $3,621.85 with the balance and its converter). They are what makes R-SNS-5 and the tool channel real. |

### Connected tools

Both tools are live, not record-only. Each is a `connected_tools` entry in params.yaml whose `kinds.src` is the SKU record of a priced BOM line, whose record has a sourced `live_interface`, and whose range covers a procedure value (the P11(b) predicate; the check script is in section 17).

| Tool | ref_id (record) | kinds and range | Live interface | Procedure values covered | BOM line |
|---|---|---|---|---|---|
| Norbar NorTronic **43536**, 1/2 in, 20-200 N·m (14.75-147.5 lbf·ft), Bluetooth LE | `norbar-nortronic-43536` (rev 2, P10: was the parent `norbar-nortronic`) | `[torque_ftlb]`, src `data/hifi-parts.yaml#norbar-nortronic-43536`, tag UNVERIFIED; range from the record's `torque_ftlb_range` | **Direct BLE** from the J4012's AX210, with Norbar's data profile requested with the order (one search extract says Norbar gives the GATT profile on request). The ASCII-mode USB Bluetooth Smart adapter #43513 (handbook 34472, search extract) has no price anywhere found, so it is the quoted fallback, not a BOM line; the live link is an order condition (section 1a). Norbar documents (search extracts) list the same-range **43506** as the 915 MHz radio version: it cannot talk BLE. | AM-1 torque_final 40 and AM-3 18 lbf·ft. **AM-1's seat torque 150 lbf·ft is outside the range, so it is a camera read of the wrench display** (the simulator gives the tool no credit there: `assistant/sim/perception.py` tool_ranges and tool_reads) | $1,677.95 (43506 price as a proxy) |
| Sartorius **Picus 2 LH-747041**, 1-channel, 5-120 µL (rev 2) | `sartorius-picus-2-lh-747041` (parent record, cycle 1: `data/sensing-compute-power.yaml#sartorius-picus-2`) | `[pipette_volume]`, src `data/hifi-parts.yaml#sartorius-picus-2-lh-747041`, tag UNVERIFIED; range `[5, 120]` from `#sartorius-picus-2-lh-747041.pipette_volume_range` (Sartorius 2024 US promotion PDF, product table) | **Host-commanded mode** over Bluetooth SPP from the AX210, USB-CDC over the pipette's Micro-USB port as the fallback (`#sartorius-picus-2-lh-747041.usb_port`, from the third-party driver; cable not priced): the assistant sends the step volume as the aspirate or dispense command and the pipette returns a result line for the completed action. Sartorius describes a semi-automated mode in which the pipette waits for user input and a full automation mode that executes every command at once (OEM page and Picus 2 FAQ, re-read with WebFetch 2026-12-05); the only open command set (a third-party MIT driver, read with curl 2026-12-05, UNVERIFIED) is the Protocol (motor-control) mode, which moves the piston at once and auto-confirms the on-device prompt. The design needs the semi-automated form (order condition (5), section 1a; FM-12). It does **not** report a volume the user sets by hand (`#sartorius-picus-2-lh-747041.user_set_volume_reporting`, UNVERIFIED). So the check is "commanded volume = procedure value, action completed", not a gravimetric check. | WL-1 mm_primer_f and mm_primer_r **84.5 µL** (wrong 8.45) and WL-2 t1-t3 **100 µL** (wrong 10). WL-1 mm_water 422 µL and mm_mix 1,056 µL are outside 5-120 µL and stay camera reads | $1,170 (pipette.com extract) |

**Why a pipette and not the balance (rev 2, B-44).** Rev 1.1's Entris II balance covered only `mass_g` (WL-4's 2.62 g and 10.7 g weighings, tolerances 0.02 g and 0.05 g) and cost $1,943.90 with its converter, at a June 2024 list price. The Picus 2 costs $1,170 at the nominal extract, covers four pipette steps that the camera reads poorly (the 84.5 / 8.45 and 100 / 10 counter-digit collisions of bench/LOOKALIKE.md), and its interface is the maker's own (research/hifi-rev2-trades.md). The balance records stay in data/hifi-parts.yaml as evidence; `mass_g` now has no tool.

The tool channel's `tool.p` 0.99 holds only if a step stays open until its reading arrives, or the tool buffers and resends (research/perception-channels.md F8). The engine is configured to gate the torque and pipette steps on the reading; the Picus's completed-action report arrives after the user's trigger in the semi-automated mode, so the step waits for it (no timeout for the semi-automated wait is published; the open driver's 30 s `command_timeout_s` is its wait for a motor move; FM-12 sets it).

**Record-only and not listed:**

- Gilson PIPETMAN M Connected: no public live API was found.
- A second Picus 2, LH-747101 (100-5,000 µL, $1,150 2024 list), would put WL-1's 422 and 1,056 µL on a tool; it takes the nominal total to $9,768.90 and the conflicts-high total to $10,759.46 (section 1), so it is not adopted.
- Snap-on ConnecTorq: no public API.
- Atlas Copco Saltus: Open Protocol through an industrial controller, priced on quote.

**Kinds and values no tool covers:**

- `torque_inlb` (AM-2, 25 lbf·in: below the 43536's range);
- `torque_ftlb` 150 (AM-1 seat: above it);
- `pipette_volume` 422 and 1,056 µL (WL-1 water and mix: above the Picus's 120 µL);
- `mass_g` (WL-4 weigh1 2.62 g and weigh2 10.7 g: the balance is removed);
- `ph` (WL-4; a connected pH meter is B-65, out of scope);
- `temp_c`, `tension_lb`, `travel_deg` (AM-4) and `seeding_volume_ml` (WL-3), as in rev 1.1.

## 3. Alternatives considered

| Option | Why not (numbers) | Source |
|---|---|---|
| Magic Leap 2 as the base ($3,999 reseller) | End of life: resellers until 2026-12-31, support ends 2027-12-31 (dates and price rest on search extracts). FOV 44° x 53° (H x V; PMC10088349 Table 1, read via the PMC API), 33 ppd (1440 px / 44°, derived in the record). z87 is false. | `research/enterprise-ar-headsets.md` (Summary, F1); `data/enterprise-ar-headsets.yaml#magicleap-ml2` |
| HoloLens 2 / Industrial ($3,500 / $4,950) | No longer manufactured as of December 2024, serviced through December 2027 (Microsoft Learn, read). 566 g. | `research/enterprise-ar-headsets.md` F1; `data/enterprise-ar-headsets.yaml#microsoft-hololens-2` |
| 2x ARM-105 (stack-hifi-a) | Not in the store listing on 2026-12-04, so not buildable. 40° anyway. | store JSON read; `data/optics-components-diy.yaml#stack-hifi-a-2x-arm-105` |
| ARM-101 binocular kit ($2,699, kit includes a driver) | 30° diagonal: fails R-DSP-1 (target 45, zero 25). It is the cheapest binocular see-through chain orderable without a quote: Plan O, section 18. | `data/optics-components-diy.yaml#displaymodule-arm-101.fov_diag_deg` |
| DisplayModule DM-ADTTR-028 HDMI→dual-LVDS adapter ($149, read) instead of the quoted USB-C board + DM-ADTTR-019 ($800) | Listed only for the DM-OLEDC070-661 1920x1080 panel, not the DMGTX's ECX343. Would save about $650 if DisplayModule confirms ECX343 support (open question 9). Its published 2 W typical draw is the power proxy for the quoted board. | https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1 (read 2026-12-04) |
| Electrochromic or LC dimmer film | EC clear state about 0.6 caps R-DSP-5 below 0.5 with the waveguide; response about 5 s. The LC-Tec ND212-AR clear state is 0.125. No buyable eyewear-size dimmer was found. | `data/optics-components-diy.yaml#stat-ar-dimmer-ec-vs-lc`, `#lc-tec-polarview-nd212-ar` |
| On-prem VLM host: AGX Orin dev kit $3,499 | $8,619 + $3,499 = $12,118 is over the cap. It is kept as the upgrade if GPU contention on the NX is measured (FM-10). | https://developer.nvidia.com/embedded/faq (read) |
| Pupil Neon or DIY IR eye tracking | See section 1. | — |
| **Rev 1.1 tracker and world camera: OAK-D SR + Arducam B0371 IMX519 AF + U6279 LAN kit + Cat6 cable** ($481.50 with the two USB parts) | Replaced in rev 2 by the OAK-FFC 4P set ($464.95). The rev 1.1 set weighed 72 g + 15 g (ASSUMED) against 41 g + 12 g of modules (docs catalog, UNVERIFIED) + 12 g of FFC cables (ASSUMED) now; its CSI IMX519 on JetPack 7.2 is unconfirmed (g2b), while a USB camera needs no CSI driver; it kept R-SNS-1 at 20.2 px against 16.8 px now. The OAK-D SR's factory-calibrated 20 mm stereo pair and 10 cm minimum depth are given up for a freely placed, user-calibrated OV9282 pair (FM-3). | research/hifi-rev2-trades.md Part B F7-F8 and Part C (option M3); `data/hifi-parts.yaml#luxonis-oak-ffc-4p` |
| OAK-D Pro AF in place of the rev 1.1 set | 91 g (extract), +4 g against rev 1.1; saves $1.52. | research/hifi-rev2-trades.md Part C |
| Arducam B0471 USB3 IMX519 (camera only) | 20.52 px, 9 fps at full resolution, close focus not published; the OAK-D SR would stay, so no mass gain. | research/hifi-rev2-trades.md Part B table |
| 3M GoggleGear 500 in place of the Uvex Stealth OTG | 49 g (extract) would save 47 g, but it is **not an OTG model**, its Z87.1 rating is a distributor extract and its price was not found. Not adopted. | research/hifi-rev2-trades.md Part C (option M2) |
| NorTronic 43537 (33-330 N·m, covers AM-1's 150 lbf·ft; BLE per the catalogue extract) | $2,506.94 or $3,090.36 (extracts, CONFLICT). In place of the 43536 the nominal total is $9,447.89-$10,031.31 and the conflicts-high total $10,340.79-$10,924.21, over the cap. | `data/hifi-parts.yaml#norbar-nortronic-43536` notes |
| Sartorius Entris II BCE323I-1S balance (rev 1.1's second tool) with the Seeed USB-RS232 converter | Removed in rev 2: $1,943.90 at a June 2024 list (not a current price; Rice Lake's disputed $2,650 would have failed R-BUD-1 at high values), and it covers only `mass_g` (WL-4). Keeping it next to the Picus 2 gives $10,584.35 on rev 1.1 (research/hifi-rev2-trades.md Part D) and $10,562.80 on rev 2.1, a hard R-BUD-1 fail. | `data/hifi-parts.yaml#sartorius-entris-ii-bce323i-1s`, `#seeed-usb-rs232-isolated-103990383` (kept as evidence) |
| Mettler Toledo ME203E balance ($2,125.30, the cycle-1 choice) | Fisher web promotional price (extract); Mettler's list not readable; MT-SICS on this model unconfirmed. | `data/hifi-parts.yaml#mettler-toledo-me203e` |
| Second pipette: Picus 2 LH-747101 (100-5,000 µL) for WL-1's 422 and 1,056 µL | $1,150 (2024 list, stale): nominal $9,768.90, conflicts-high $10,759.46. One tool more does not raise R-SNS-5 (already 2). | research/hifi-rev2-trades.md Part D (pip2) |
| Gilson PIPETMAN M Connected | No public live API found. Record-only. | `data/sensing-compute-power.yaml#gilson-pipetman-m-connected` |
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
 | OAK-FFC 4P (RVC2 + BNO086 IMU) -------------------|------------->|  USB-A: OAK-FFC 4P; M.2 E: AX210 (BT)   |
 |   FFC: 2x OV9282 GS (tag pair) + IMX378 AF 12 MP   |  (2.47 Gb/s) |                                         |
 |   5 V barrel jack (5.5 x 2.5 mm) <---------------|-- 5 V lead --|  DFR0884 2nd USB-A (cut Seeed cable)    |
 | Shokz OpenComm2 (Bluetooth)  <~~~~~~~~~~~~~~~~~~~~|~~~~~ BT ~~~~>|  AX210 Bluetooth <- Shokz (HFP)        |
 +---------------------------------------------------+              |  AX210 BLE <~~ NorTronic 43536 (direct) |
                                                                    |  AX210 SPP <~~> Picus 2 (commanded)     |
                                                                    |   (USB-CDC via Micro-USB: fallback)     |
                                                                    | 15 V bus <- Pololu #5398 OR <- 2x HUSB238 <- 2x Anker 99.75 Wh |
                                                                    | 15 V bus -> DFR0884 5 V 3 A -> DM-ADTTR-019 + OAK 5 V lead |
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
| d | Registration | Budget in section 6 (rev 2.1, cycle-4 fixer): **0.301°, over** 0.3 by 0.001° with a late GPU warp (MTP 33.3 ms, one buffered frame kept) and a constant-acceleration predictor (residual 0.144), pose 0.210° (worst case 0-100 mm off the tag plane and 0-100 mm lateral of its centre). Break-even MTP 33.2 ms (26.8 ms with constant-rate prediction). Rev 2: 0.504°, a miss. | pose and calibration at grade 0.5 (derived records); MTP and residual at grade 0 (MTP carries two ASSUMED terms, the residual names it); not shown to pass until FM-3 and FM-5 |
| e | IEC 62471 | No head-worn IR illuminator. Corneal IR irradiance from illuminators = 0 W/m² vs the 100 W/m² Exempt limit. | S: OAK-FFC 4P docs ('Dot projector \| No', 'Infrared \| No', read with curl 2026-12-05; `data/hifi-parts.yaml#luxonis-oak-ffc-4p.ir_emitter`); the OV9282 and IMX378 modules carry no emitter; PMC13196475 (section 8) |
| f1 | Z87.1 protector | Uvex Stealth OTG S3970HS (PIP, formerly Honeywell): ANSI Z87.1+ (2015 edition) and CSA Z94.3, D3 at line level (PIP and Honeywell spec-sheet search extracts; `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87`, `.z87_marking`, UNVERIFIED). Rev 2: **no maker or reseller page could be read**; the refusing hosts are named in the record and in section 8. T 0.92, mass 96 g (CONFLICT: 68 g in another listing). Availability: Motion lists it **In Stock** at $30.38 (extract), but Zoro ($25.89) and DK Hardware ($47.14, in stock, URL marked discontinued) flag the SKU discontinued; the **S3970HSF** (same goggle, fabric band; Z87+ and D3 per extracts, `data/eye-protection-integration.yaml#eyepro-uvex-stealth-otg-s3970hsf`) is the named substitute, and Uline S-20753 ($27, in stock) another fallback. Vent type is not in any source read. Clearance is not published. The goggle's rating does **not** cover the rigid and glass parts inside it (section 8). | S (extracts, UNVERIFIED); FM-1 reads the marking on the delivered goggle (its GOGGLE-MARK step, section 8) and runs the Rx-lens-carrier impact screen with the head unit installed |
| f2 | IP54 (R-SAF-3) | Not rated, and not derivable: the OAK-FFC 4P is a bare board in the printed frame, the FFC modules publish no IP rating, and a cable grommet's rating holds only in its own tested frame. The head unit sits under the goggle with gasketed cable exits. The J4012 has a fan; it rides in a Condor MA8-008 pouch as a splash cover with the fan side open, which is not part of the head-worn code. | ASSUMED: FM-14 (IEC 60529 IP5X + IPX4); no derivation exists, so the value stays ASSUMED |
| f3 | Ethanol (R-SAF-2) | **False (since rev 1.1).** Lensabl's lens protection plan excludes damage from cleaning with anything but a non-alcohol spray and a microfiber cloth (search extract of lensabl.zendesk.com), so the AR-coated lenses are not shown to take 70% ethanol. No sourced ethanol rating exists for the PA12 frame, the waveguide or the bare OAK-FFC board and modules either. | `data/hifi-parts.yaml#lensabl-sv-pc-ar-pair.alcohol_cleaning_covered` (UNVERIFIED); FM-13 is the recovery test |
| g1 | Compute | reComputer J4012 owned, priced at market **$1,451.99** (Seeed US warehouse, read with curl, B-37; corroborated by the B-55 lane). CONFLICT settled: RobotShop US $1,668.18 was never re-found and is carried only as the high-value sensitivity (+$216.19, section 1). Orin NX 16GB module $999 1KU+. | S: `data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd` (grade 1.0); https://developer.nvidia.com/embedded/faq (read) |
| g2 | On-device VLM | Qwen3-VL-4B INT4 AWQ on Orin NX 16GB: ViT 77.4 ms (265 image tokens), prefill 217.2 ms (292-token prompt), decode 31.7 tok/s, 6,023 MB. Needs JetPack 7.2. Power mode not stated; the J4012 runs at 25 W. Rev 2: R-AI-2 holds while the text prompt stays under about **490 tokens** (or is a cached prefix): the VLM path is **1,154.9 ms** with the 146.0 ms USB frame transfer and conversion, so the 345.1 ms of headroom to 1,500 ms allows 562.3 ms of prefill in all, about 756 tokens at 1,344 tok/s (292 tokens / 217.2 ms), of which 265 are image tokens. With a saturated USB link (transfer 246 ms) the headroom is 245 ms and the text must stay under about 360 tokens. | S: `data/hifi-parts.yaml#tensorrt-edge-llm-orin-nx-qwen3-vl-4b` (raw GitHub, read); transfer from https://docs.luxonis.com/software/depthai/optimizing.md (read, scaled: UNVERIFIED) |
| g2b | **JetPack 7.2 on the J401 carrier** (rev 2: USB camera) | Rev 1.1's risk was the CSI IMX519 on R39.2.0 (Arducam documents its driver to L4T 35.x; a CSI overlay is reported broken on R39.2.0 on a J4012, reviewer extracts). Rev 2 takes path A of research/hifi-rev2-trades.md F8: the world camera is on USB through the OAK-FFC 4P, so no CSI driver is needed; the Seeed J401 JetPack 7.2 image and TensorRT-Edge-LLM support exist and the Qwen3-VL-4B figures were measured on JetPack 7.2 (F8). The risk moves to the USB link: 12 MP at 30 fps needs 4.44 Gb/s on the 5 Gb/s Gen 1 link that DepthAI uses by default (`#luxonis-oak-ffc-4p.usb_default_gbps`, read), so the camera runs at **15 fps** and the three streams need 2.47 Gb/s, under the docs' unsaturated 2.6 Gb/s row (UNVERIFIED derivation); 10 Gb/s needs a USB 3.2 Gen 2 cable and port. If NVIDIA's benchmark ran at a higher power mode than 25 W, ViT and prefill grow by about 1.28x (GPU clock ratio, recall) and the VLM path is about 1,237 ms (1,337 ms with a saturated link): still a pass. | FM-20: DepthAI streaming 4056x3040 at 15 fps over the 2 m cable while Qwen3-VL-4B runs, on the J401 JetPack 7.2 image |
| g3 | Batteries | 2 x 99.75 Wh, each under 100 Wh per battery (`data/sensing-compute-power.yaml#faa-lithium-battery-carry-on`; FAA PackSafe page read on www.faa.gov) | S (record UNVERIFIED; FAA page read) |
| g4 | Per-consumer draw and runtime | 25 + **3.0** + 6.2 + 2.0 = **36.2 W** (rev 2: the OAK-FFC set's 3.0 W, docs basis, replaces the OAK-D SR's 3.5 W and the IMX519 + LAN kit's 1.5 W ASSUMED). **Per battery** (R-WER-2's metric): 99.75 x 0.85 / 36.2 = **2.34 h** (credit 0.67; rev 1.1 2.22 h, 0.61). The two ORed banks run about 4.68 h in total; at equal voltage one bank normally carries the load and empties after about 2.34 h. On the OAK-D Pro datasheet basis (4-6 W for an RVC2 with similar sensors) the set would draw about rev 1.1's 5.0 W and the runtime falls back to about 2.22 h. | section 9; 1 of 4 draws and conversion_eff ASSUMED: FM-8 |
| g5 | Alternatives | ML2 and HoloLens 2 are end of life (section 3) | S: research note |

## 6. Registration error budget (R-DSP-7)

The formula is `calc/metrics.py registration_err` = rss(pose, calib, 30 °/s x MTP x residual). Each input was set from its source before the total was computed; nothing was tuned to pass. **Rev 2.1 (cycle 4)** changes the chain, not the target: a late GPU warp takes the render frame out of motion-to-photon, a constant-acceleration predictor replaces the constant-rate one, and the pose term is budgeted over the working volume around a tag. **Cycle-4 fixer:** the pose term now takes the lateral (roll) lever as well as the off-plane one, so the total is **0.301°, 0.001° over the 0.3° target** (credit 0.9993; the worker's draft had 0.297°, off-plane lever only). The buffered frame and the J4012 meeting the 3.33 ms warp lead are now tagged ASSUMED (P15(e)), so MTP and the residual grade 0. The sensitivity table shows how little it takes to move the number; FM-3 and FM-5 replace every input below. Records: `data/hifi-rev2-1.yaml` (`#hifi-rev2-1-registration-budget` holds each derived number).

| Term | Value | How | Grade |
|---|---:|---|---|
| pose_err_deg | 0.210 | Worst case over the working volume, 0-100 mm off a tag plane and within 100 mm laterally of a tag centre (per-layout table below): rss of the 0.20° position term, the off-plane lever and the lateral (roll) lever. The position term is atan(1.402 mm / 400 mm), the mean AprilTag 36h11 position error in TopoTag Table 3 (global-shutter 1280x960, 98° D camera on a robot arm, 5 cm tag), read as a lateral error at 400 mm; Table 3 is the error between adjacent robot positions (Sec. 5.4.1, 10 positions, out-of-plane rotations up to 75°) at an unstated distance, so this is an approximation. The levers are atan(L tan 0.133° / (400 - L)) for a point L mm toward the viewer and atan(r tan 0.133° / (400 - L)) for a point r mm from the tag centre, with Table 4's mean rotation jitter read per axis (a per-position standard deviation; 0.416° max). Single-tag figures: a multi-tag plate is not claimed until FM-3. | 0.5 (derived; `topotag-apriltag-pose-benchmark` specs) |
| calib_err_deg | 0.16 | Stylus SPAAM, median 9.57 arcmin, from Moser and Swan 2016 as tabulated in rcICP Table 3 (https://arxiv.org/pdf/2108.10603). The table's rows are different studies on different HMDs; only rcICP's own row is HoloLens 1. The stylus row's IQR (6.13-14.80) exceeds its max (13.09). Unchanged. | 0.5 (derived record spec) |
| motion_to_photon_ms | 33.3 | Late-warp chain: **5 ms** IMU period (200 Hz, DepthAI Basalt VIO example) + **3.33 ms** warp lead + **8.33 ms** half scan-out (60 Hz) + **16.67 ms** one buffered frame = 33.33 ms. The warp lead is Monado's fake-pacer schedule: the compositor wakes at the desired present (scan-out start) minus max(20% of the frame, 3.0 ms), samples the pose and re-projects (u_pacing_compositor_fake.c lines 41-43, 316, 501-511; the fake pacer runs whenever VK_GOOGLE_display_timing is absent, comp_target_swapchain.c lines 94-104, and is forced in NVIDIA direct mode, comp_window_direct_nvidia.c lines 101-102; read with curl 2026-12-05). **ASSUMED:** that the J4012's warp pass fits in the 3.33 ms lead (cycle 3 already tagged this warp time ASSUMED) and that the DM-ADTTR-019 + driver-board chain holds exactly one frame (no read source publishes its buffering; zero and two frames are rows below). The 16.7 ms render frame drops out: the warp re-projects the finished frame with the late pose. | **0** (ASSUMED terms, P15(e); ladder cap 0.75; FM-5) |
| prediction_residual | 0.144 | Constant-acceleration ratio 0.076° / 1.463° = 0.0519 at a **20 ms** horizon (LaValle et al. 2014, OCR copy, UNVERIFIED), scaled to the 33.3 ms horizon by (33.3/20)² = 2.78. **Scaling:** a constant-acceleration predictor leaves the third-order Taylor term, so its error grows as t³, while the unpredicted error grows as t, so the ratio grows as t². (A constant-rate predictor leaves the t² term: ratio ∝ t.) The predictor is custom code: Monado's stock predictor is constant-rate (below). | **0** (names `params:tracking.motion_to_photon_ms`, ASSUMED terms) |
| lag = 30 x 0.0333 x 0.144 | 0.144 | | |
| **RSS** | **0.301°** | sqrt(0.210² + 0.16² + 0.144²) = sqrt(0.0441 + 0.0256 + 0.0207) = 0.3007 | target ≤ 0.3: **over by 0.001** (credit 0.9993; worker draft 0.297°, credit 1.00; rev 2: 0.504°, credit 0.80) |

R-DSP-7 evidence: two of its four inputs (pose, calib) grade 0.5 and two (MTP, residual) grade 0, so the read set's mean is 0.25 (it was 0.50 with the two assumptions unlabelled).

**Pose per layout.** The chosen plate is a 5 cm AprilTag 36h11 tag set laser-printed and bonded flat to the MJF plates (`data/hifi-parts.yaml#hifi-mjf-stylus-and-tag-plates`), viewed at 400 mm. Content sits in the plate plane or above it (a tube in a rack, a fastener head), and beside the tag (a well 50-100 mm from the tag on a 128 x 86 mm plate). The budget therefore takes points 0, 50 and 100 mm off the tag plane toward the viewer (points behind the plane have smaller levers, 400 + L) and 0, 50 and 100 mm laterally from the tag centre. The cycle-4 worker's table had only the off-plane lever (the r = 0 column); the lateral (roll) lever is the fixer's addition (engineering red team), and the synthetic dry run below shows the same effect in the plane.

| Offset off the tag plane L | Off-plane lever | Lateral lever at r = 50 / 100 mm | pose_err_deg at r = 0 / 50 / 100 mm | R-DSP-7 at r = 100 mm | pose at r = 100 mm, max jitter 0.416° |
|---|---:|---:|---:|---:|---:|
| 0 mm (in the plane) | 0 | 0.017 / 0.033 | 0.200 / 0.201 / 0.203 | 0.296° | 0.225 |
| 50 mm | 0.019 | 0.019 / 0.038 | 0.201 / 0.202 / 0.205 | 0.297° | 0.240 |
| 100 mm | 0.044 | 0.022 / 0.044 | 0.205 / 0.206 / **0.210** | **0.300°** (0.301° with 0.210 rounded) | 0.280 |

The figure exceeds 0.20 away from the tag centre, so the budget uses the worst case over the working volume, 0.210 (0.2096; source: `data/hifi-parts.yaml#topotag-apriltag-pose-benchmark` pose_err_deg_at_400mm, pose_rotation_jitter_deg_mean and _max; `data/hifi-rev2-1.yaml#hifi-rev2-1-registration-budget.pose_err_deg_worst_working_volume`). Keeping every overlay point within 50 mm laterally of a tag centre would give 0.206 and 0.298°; that is a layout rule the design does not yet claim (FM-3 checks it). FM-3 replaces the term.

Sensitivities (each row changes one thing from the budget; pose 0.210 and calib 0.16 unless stated):

| Case | MTP (ms) | Residual | Registration | Result |
|---|---:|---:|---:|---|
| **This budget: late warp, one buffered frame, constant acceleration, pose worst case 100 mm off and 100 mm lateral** | 33.3 | 0.144 | **0.301°** | over by 0.001 (credit 0.9993) |
| **Buffered vs not:** no buffered frame (a line-buffered board, purchase condition 3) | 16.7 | 0.036 | 0.265° | pass |
| Buffered vs not: two buffered frames (converter and board each hold one) | 50.0 | 0.325 | 0.554° | fail |
| **Constant rate vs constant acceleration:** constant-rate predictor at the same horizon, 0.1326 x 33.3/20; this is Monado's stock predictor (`m_predict.c` line 46: angular acceleration compiled out as "way too noisy") | 33.3 | 0.221 | 0.344° | fail |
| LaValle's worst-case constant-acceleration ratio, 0.359 / 4.78 = 0.0751 (OCR placement uncertain) | 33.3 | 0.209 | 0.336° | fail |
| Gul et al. 2020: error linear in look-ahead, so the 20 ms ratio holds (`data/hifi-rev2-options.yaml#rev2-gul-2020-head-prediction`) | 33.3 | 0.052 | 0.269° | pass |
| **Per-layout pose:** over the tag centre, in the plane (0.200) | 33.3 | 0.144 | 0.294° | pass |
| Per-layout pose: 100 mm off the plane over the tag centre (0.205, the worker's budget) | 33.3 | 0.144 | 0.297° | pass |
| Per-layout pose: 100 mm off, 50 mm lateral (0.206; a layout rule, not claimed) | 33.3 | 0.144 | 0.298° | pass |
| Per-layout pose: 100 mm off, 100 mm lateral (0.210, the budget) | 33.3 | 0.144 | 0.301° | over by 0.001 |
| Per-layout pose: 100 / 100 mm, terms added linearly (0.289) | 33.3 | 0.144 | 0.360° | fail |
| Per-layout pose: 100 / 100 mm with Table 4's max jitter 0.416° (0.280) | 33.3 | 0.144 | 0.353° | fail |
| **Prediction target:** Monado's default present-to-display offset, 4.0 ms, no scan-out compensation: every row predicted to present + 4 ms, 21 ms of the mid-screen row's 33.3 ms unpredicted | 33.3 | — | 0.690° | fail |
| Prediction target: default 4.0 ms offset with ROLLING scan-out compensation (12.7 ms unpredicted at mid-screen) | 33.3 | — | 0.491° | fail |
| Prediction target: predicted only to scan-out start (present), 25 ms unpredicted | 33.3 | — | 0.797° | fail |
| Pacer not phase-locked to vblank (no VK_EXT_display_control vblank events; the fake pacer free-runs): a frame waits a mean 8.33 ms for the real scan-out | 41.7 | 0.226 | 0.386° | fail |
| Warp misses vsync under the VLM + YOLO + OCR GPU load (frame repeated; ILLIXR's Jetson Sponza std dev 10.7 ms) | 50.0 | 0.325 | 0.554° | fail |
| Full-persistence emission (sample-and-hold; duty not published), predictor aimed at mid-emission (aiming at onset gives the same metric value) | 41.7 | 0.226 | 0.386° | fail |
| Monado real pacer at its start, 10% + 1 ms margin = 2.67 ms lead | 32.7 | 0.139 | 0.297° | pass |
| Monado real pacer at its ceiling, 30% + 1 ms = 6.0 ms lead | 36.0 | 0.168 | 0.321° | fail |
| ILLIXR's measured IMU age + reprojection + swap on a Jetson AGX Xavier, 10 W mode (`#hifi-rev2-1-illixr-jetson-mtp`), in place of the 8.33 ms: AR Demo 5.6 ms | 30.6 | 0.122 | 0.287° | pass |
| ILLIXR Sponza 13.5 ms (mean; std dev 10.7) | 38.5 | 0.192 | 0.345° | fail |
| Global-emission panel (the ECX343 scan mode is not published): a full frame in place of the half scan-out; Monado's scan-out compensation does not apply to GLOBAL panels | 41.7 | 0.226 | 0.386° | fail |
| +1 ms IMU transport to the host (not published; DepthAI batches IMU packets, `setBatchReportThreshold`) | 34.3 | 0.153 | 0.308° | fail |
| Option, not adopted: gyro at 400 Hz (DepthAI IMU docs: "BNO086, maximum frequency for gyroscope is 1000Hz, but up to 400Hz is stable"), 2.5 ms in place of 5 ms | 30.8 | 0.123 | 0.288° | pass |
| Option, not adopted: the panel's "120Hz Drive" mode (DMGTX datasheet §3.6 power table); 3.0 ms lead + 4.17 ms half scan-out + 8.33 ms frame; needs the board and HDMI/DP chain to carry 3840x1200 at 120 Hz (not shown; the DM-ADTTR-019 is listed to 4K60) | 20.5 | 0.055 | 0.266° | pass |
| Break-even MTP, constant acceleration (pose 0.210) | 33.2 | 0.143 | 0.300° | (33.7 ms with pose 0.205) |
| Break-even MTP, constant rate (pose 0.210) | 26.8 | 0.178 | 0.300° | (27.4 ms with pose 0.205) |
| Rev 2 budget: no warp, constant rate (pose 0.20) | 46.7 | 0.31 | 0.504° | fail |
| No warp, constant acceleration | 46.7 | 0.283 | 0.477° | fail |
| Adding the 3 mm eye-slip term (no eye tracking; not in the metric) | 33.3 | 0.144 | 0.305-0.315° | fail |
| Mirror-only driver board, engines toed in to 0.45 m (a6) | — | — | about 1.0° per eye at 0.60 m | fail |
| Goggle re-don or clear-to-gray swap without recalibration | — | — | not known | measure (FM-4) |

**What the budget leaves out, or assumes without a number.**

- **Prediction target (cycle-4 fixer).** The 0.144 residual assumes the warp predicts each row's pose to its photon time. In this chain a row lights one buffered frame plus its scan-out offset after present: present + 16.67 ms for the top row, + 25 ms for mid-screen (`#hifi-rev2-1-monado-frame-pacing.present_to_photon_ms_this_chain`). Monado predicts to desired present + `U_PACING_COMP_PRESENT_TO_DISPLAY_OFFSET_MS`, default 4.0 ms ("An arbitrary guess, that happens to be based on Index"; u_pacing_compositor_fake.c lines 41, 199-203, 490), and spreads begin/end poses over the scan-out only for a ROLLING, TOP_TO_BOTTOM panel (comp_renderer.c lines 276-311, 339-342). Built on the defaults, 12.7-21 ms stays unpredicted and R-DSP-7 is 0.49-0.69° (rows above). Build step 4 sets the offset.
- **The predictor is custom code.** Monado's `m_predict_relation` is constant angular velocity: "We don't want the angular acceleration, it's way too noisy." (m_predict.c line 46). The 0.144 needs a constant-acceleration predictor written for this build, on a 200 Hz BNO086, where LaValle had a 1 kHz IMU. With the stock predictor R-DSP-7 is 0.344°. FM-5 must show the custom predictor beats constant rate.
- **Vblank lock and GPU contention.** The 3.33 ms lead assumes the pacer is phase-locked to the real vblank and the warp wins the GPU in time. Monado's fake pacer locks only through VK_EXT_display_control vblank events in direct mode (u_pacing_compositor_fake.c lines 431-437, 514; comp_target_swapchain.c lines 640-656, 930-933); otherwise it free-runs (0.386°). The Orin NX GPU also runs Qwen3-VL-4B, YOLO26s and OCR; a missed vsync repeats a frame (0.554°). ILLIXR's own Jetson Sponza standard deviation of 10.7 ms and its Sec. 3.5 ("If reprojection misses vsync, the additional latency is captured in t_swap") show this happens on a Jetson.
- **Emission duty.** The budget counts MTP to the row's emission onset (the photodiode definition). A sample-and-hold 60 Hz panel holds each row for up to 16.7 ms, a 0.5° smear at 30 °/s; the ECX343's duty is not published (Q1 item 3).
- **IMU transport.** The 5 ms term is the 200 Hz sample period only; BNO086 → RVC2 → XLink/USB → host VIO transport is not published, and the margin to break-even is about zero.
- **Translation.** Monado's warp is rotation-only (`data/hifi-rev2-options.yaml#rev2-monado-late-warp` timewarp_type), so translation keeps the render frame's age plus the buffered frame. The R-DSP-7 metric has no translation term (only the 30 °/s head rate), so this is not in the number.
- **The warp lead is a schedule, not a measurement.** 3.33 ms is Monado's default when no display timing exists, not a measured Orin NX re-projection time. Whether Monado runs on the J4012's L4T display path was not checked; build step 4 uses an application GPU pass on the same schedule as the fallback. FM-5 measures the lead.
- **The pose fed to the warp** is the newest IMU-propagated VIO pose. Drift between 15 fps tag updates is in neither term; FM-3 and FM-5 see it.

**Cross-check (synthetic dry run, not a source).** `build/hifi/registration/out/dryrun_results.json` (first line DRYRUN, seed 7; OAK-D SR camera model, the rev 1.1 tracker: 1280 x 800 over 80° x 55°, the same as each OV9282 module, `data/hifi-parts.yaml#luxonis-oak-ffc-ov9282` camera_hfov_deg and res_h_px) is quoted here only as a cross-check. It is never a src and never MEASURED.

- **Off-plane and in-plane levers.** At 1 px Gaussian corner noise, one 5 cm tag at 0.40 m gives a mean overlay error of 0.070 / 0.125 / 0.279° in the plane at 0 / 50 / 100 mm from the tag, and 0.713 / 1.473° at 50 / 100 mm off it. The in-plane growth (4x at 100 mm) is the lateral lever the worker's budget left out. The off-plane mean reaches 0.20° at about 0.32 px (50 mm) and 0.16 px (100 mm) of corner noise.
- **Which TopoTag table it matches.** In that harness, TopoTag Table 3's position error corresponds to about 0.43 px of corner noise and Table 4's rotation jitter to about 0.02 px. This budget's rotation levers (Table 4 mean jitter) match the 0.02 px reading. At the 0.43 px reading, the off-plane error alone would be several tenths of a degree and R-DSP-7 would fail.
- **A multi-tag plate.** An ASSUMED 4-tag plate fused in one PnP gives 0.188° at 100 mm off the plane at 1 px. A layout that spans the content cuts both levers, but the design does not claim it.
- **Arithmetic.** The FM-5 harness recovers a 30 ms fixture latency within 0.12 ms and gives 0.277° with the constant-acceleration scaling at 30 ms, the same arithmetic as here.

So the pose term is the least certain input, and MTP carries two assumptions. **FM-3** measures the absolute tag-pose error at 0.40 m, the overlay error at 0, 50 and 100 mm off the plate and 50 and 100 mm laterally from the tag centre, and the corner noise through the goggle lens. **FM-5** measures MTP with the warp on and off under the FM-20 load, the configured present-to-display offset, the missed-vsync rate and the residual for each predictor. Neither has run.

**What would bring it under 0.3° (in order).**

1. Make a line-buffered side-by-side driver board a purchase condition (section 1a, condition 3; open question 1): 0.265°.
2. Keep every overlay point within 50 mm laterally of a tag centre (0.298°), or put a tag next to each content area; FM-3 checks it. A multi-tag plate goes into the budget only after FM-3 measures it.
3. Build step 4 as written: late warp predicted to each row's photon time (offset 16.67 ms with ROLLING compensation), a custom constant-acceleration predictor, a pacer locked to vblank and a high-priority warp queue.
4. A 400 Hz gyro, once FM-5 shows Basalt VIO runs at it (0.288°); the panel's 120 Hz drive mode if the board and chain carry it (0.266°; Q1 item 9).
5. If the converter chain buffers two frames, replace it: a direct DP output to the board, or a DisplayModule HDMI-to-dual-LVDS board if it supports the ECX343 (open question 9).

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

The cameras (rev 2: the two OV9282 tracking modules and the IMX378 AF world camera on the brow bar, on FFC cables to the OAK-FFC 4P) also look through element 4. They are calibrated through it (FM-3).

## 8. Eye protection and IR safety

**Z87.1 (R-SAF-1, hard).** A custom frame cannot self-claim Z87.1, so this one claims nothing.

**Protector.** The certified protector is the Uvex Stealth OTG goggle (Uvex brand of PIP, formerly Honeywell):

- On the bench and indoors: S3970HS, clear, $30.38 at Motion, In Stock (search extract, 2026-12-04); Zoro and DK Hardware flag the SKU discontinued. If it is unavailable, the **S3970HSF** (the same Stealth OTG with a fabric band; Z87+ and D3 per extracts, `data/eye-protection-integration.yaml#eyepro-uvex-stealth-otg-s3970hsf`) is bought, and FM-1 runs on it; Uline S-20753 and Airgas HONS3970HS are further fallbacks.
- On the ramp: S3971HS, gray. It carries the same certification claims. No listing shows its price; it is carried at the S3970HS list price ($32.88, derived proxy).
- Ratings: ANSI Z87.1+ (2015 edition) and CSA Z94.3, with D3 at line level (PIP and Honeywell spec-sheet search extracts, cycle-3 scout 2026-12-05; `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87_marking`, UNVERIFIED); "Z87+ High Impact" also in a Honeywell CA page extract.
- **Rev 2 read attempt: no maker or reseller page could be read.** sps.honeywell.com and www.pipglobal.com gave WebFetch `getaddrinfo ENOTFOUND` (cycle-3 scout); sps.honeywell.com, safety.honeywell.com, us.pipglobal.com, www.uline.com and www.motion.com refused curl through the session proxy (CONNECT 403, 2026-12-05). So `safety.z87` cites `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87`, the z87 key of the record of a head_worn BOM line (P5), as UNVERIFIED with those hosts named, and FM-1's GOGGLE-MARK step reads the mark moulded on the delivered goggle (open question 2).

**GOGGLE-MARK (rev 2.1): FM-1's marking step.** GOGGLE-MARK is the user's own reading of the Z87+ (and D3) marks on the delivered goggle (the S3970HS, or the S3970HSF if that is the one bought), done first in FM-1, before the head unit is fitted. It is recorded only in the user's `build/hifi/safety/wear-gate.yaml`, as the test entry named `GOGGLE-MARK` that the wear gate requires next to `FM-1` (`calc/weargate.py` REQUIRED for hifi), with the gate's test fields (date, operator, lab or site, part lot or serial, revision, result, log). That folder belongs to the user (Rule 5): no work item writes it. The reading can only lower `safety.z87`, never raise it (P12, Downward only): if the user's read for the current revision is not `pass`, if the goggle lacks the Z87+ mark the cited spec claims, or if it is another product, the integrator records it in STATE.md and the next plan holds a designer item that sets `safety.z87.v` false or replaces the protector line; the goggle is not worn meanwhile. A mark that is present changes no value, src, tag or grade: the read never enters a src, grade, score, claimed value or evidence %, and a design may only quote it in a `note`. A different Z87.1 edition on a Z87+ part is not a failure. The z87 grade rises only through a maker or vendor page read on a host the user allows (a STATE.md user decision). No MEASURED, measurements/ or build/ token may enter the `safety.z87` src chain (P12): the chain stays `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87` (search extracts, UNVERIFIED), and the reading lives only in the user's wear-gate record.

It is worn over the whole head unit. Its effect on the numbers:

- T 0.92 is part of `display.transmittance`.
- Its 96 g is part of `mass.head`. This is the CONFLICT value; another listing says 68 g.

**What the goggle's rating does not cover.** Z87.1 tests the goggle on a headform. Inside this goggle sit a 1.5 mm glass waveguide 22 mm from the eye, two lens carriers, and (rev 2) the 41 g OAK-FFC 4P board with its three camera modules on the brow bar. A high-impact hit that deflects the goggle lens can drive them toward the eye or shatter the waveguide glass. Therefore:

- The eye-side -2.00 D lens is polycarbonate or Trivex with CT ≥ 2.0 mm (the usual impact-resistant Rx practice, recall, UNVERIFIED), so it also shields the eye from waveguide fragments. Its AR-coated T (0.9805) is in `display.transmittance` and `luminance_eye_nits`.
- **FM-1 follows the prescription-lens-carrier method of Z87.1-2020** (rev 2), the nearest method for parts worn behind a plano protective lens (research/eye-protection-integration.md §F4, HiFi checklist). A test lab impacts the goggle **with the head unit installed**: 4 high-mass devices at 127 cm (§9.11.3.3; `data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.rx_lens_carrier_hm_devices`) and **12 high-velocity devices at 76.2 m/s**, two per §9.12.3 impact site (§9.12.3.3; `.rx_lens_carrier_hv_devices`), each on a new assembly. The standard fits the carriers with -5.0 D and +5.0 D test lenses, half each (§9.11.3.3, §9.12.3.3, law.resource.org PDF pp.30-31; `.rx_lens_carrier_hm_devices` src), so either the dummy carriers take ±5.0 D test lenses, or carrying the real -2.00 D lens is a stated departure from the method (the lab and the site safety officer decide; B-67). Pass per §7.1.4.1, plus the project's stricter criterion: no contact between the goggle lens and the waveguide, engines or OAK-FFC parts, and a static gap larger than the measured deflection. §7.1.4.1 itself does not fail carrier-to-headform contact. The cycle-1 worker's "≥ 2 mm gap" had no source.
- 16 destroyed sets of real head-worn parts would cost about $3,215 each at rev 2 BOM prices (2 x DMGTX $899 + driver board $701 + two Lensabl pairs $254 + OAK-FFC 4P set $413.97 + one PA12 print $48), about $51.4k in all, over the $10k cap (the research note's $3,224 per set and $51.6k are at rev 1.1 prices). So the screen uses **dummies** that carry the real eye-side polycarbonate/Trivex lens in its real carrier and a glass blank of the waveguide's 1.5 mm thickness at its 22 mm position; the engines and the OAK-FFC parts may be mass dummies. ASSUMED: the lab and the site safety officer accept this substitute; it is an engineering screen, not a §5.6 claim, and whether it is enough is the site safety officer's decision under 29 CFR 1910.132(d) (research §F4). No lab publishes a price (`data/eye-protection-integration.yaml#eyepro-z87-test-labs`; open question 10); the quote is B-67 and the test B-49, outside the BOM. Each of the 16 devices also consumes a goggle: 16 x $30.38 = $486.08 (at DK Hardware's $47.14, $754.24), part of the B-67 quote.
- If the S3970HS is unavailable, the **S3970HSF** is bought, and its marking read and the whole FM-1 series run on it.

**Goggle swap.** Swapping clear for gray removes the only Z87.1 protection for the duration of the swap and re-routes cables under the seal. Swap only in a designated area away from the aircraft and ramp hazards, never on the ramp, and redo the 0.4 m reprojection check after the swap (FM-4).

**Clearance (FM-1).** The internal clearance is not published. The head unit must fit inside the goggle:

- two 47 x 22 x 19 mm engines at the temples;
- the lens stack about 30 mm deep, with 54 mm-wide world lenses;
- the OAK-FFC 4P board, 62 x 38 x 22 mm (`#luxonis-oak-ffc-4p.size_mm`, read), at the brow;
- two OV9282 modules and the IMX378 AF module, 25 x 24 mm each, on 15 cm FFC cables (docs catalog, read with curl 2026-12-05; `#luxonis-oak-ffc-imx378-af.size_mm`, `#luxonis-oak-ffc-ov9282.size_mm`).

The three belt cables (video USB-C, OAK-FFC 4P USB-C and, since the cycle-3 fixer, the OAK-FFC 4P 5 V lead) must leave under the elastomer seal without opening a splash gap; R-SAF-1 says "without gaps", so `safety.z87` carries a note that this is not shown until FM-1 finds a continuous seal.

**Heat and fog inside the goggle (FM-21).** About 6.7-8.7 W of electronics sits inside an indirect-vent goggle against the brow: the OAK-FFC 4P set (3.0 W on the docs basis, about 5 W on the OAK-D Pro datasheet basis), the two panels (2 x 0.85 W) and the head-side driver board (2 W proxy). Nothing yet covers skin-contact temperature, fogging of the waveguide, lenses or camera windows, or RVC2 thermal shutdown. Luxonis gives the OAK-FFC 4P an ambient operating range of -20 to 50 °C when fully using the VPU, and the RVC2 runs continuously to 105 °C (`data/hifi-parts.yaml#luxonis-oak-ffc-4p.operating_temp_c`, docs read with curl 2026-12-05). The bare board has no housing of its own: the printed brow bar is its enclosure. On the belt, the DM-ADTTR-019 is rated only 0-40 °C (store page, read), which a sunlit ramp can exceed.

**If the OAK-FFC board does not fit or runs hot,** the fallback is one of:

- move the board and cameras outside on a rigid brow plate that clamps the goggle frame. This costs extrinsic stability, so FM-3 is rerun, and the plate becomes a Z87.1-2020 §5.6 accessory, tested as one (research/eye-protection-integration.md §F4 step 5);
- keep the RVC2's AI, stereo-depth and encoder subsystems off (already the design basis) and run the cameras at a lower frame rate, at a latency cost (FM-21).

**IEC 62471.** There is no head-worn IR illuminator:

- The OAK-FFC 4P has no dot projector and no IR illumination (Luxonis docs: 'Dot projector | No', 'Infrared | No', read with curl 2026-12-05; `data/hifi-parts.yaml#luxonis-oak-ffc-4p.ir_emitter`).
- The OV9282 and IMX378 FFC modules are cameras only; neither carries an emitter.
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
| OAK-FFC 4P set (rev 2): base + camera streaming 2.5-3 W with the AI, stereo-depth and encoder subsystems off; fed from the DFR0884 over the 5 V lead (fixer) | 3.0 | `data/hifi-parts.yaml#luxonis-oak-ffc-4p.power_w` (docs read with curl 2026-12-05); on the OAK-D Pro datasheet basis (4-6 W typ for an RVC2) it would be about 5 W (FM-8) |
| 2 micro-OLEDs: 2 x 0.85 W cathode power at 5,000 cd/m² panel luminance (datasheet, derived in `data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.panel_power_w`) | 1.7 | derived (logic and LVDS interface current not published) |
| Binocular driver board: proxy = DisplayModule DM-ADTTR-028 dual-LVDS adapter, "2W typical" (store JSON read; one figure for a page selling Single $99 and Double Screen $149 variants, so it may be the single-screen board's) | 2.0 | proxy until the B-53 quote; may err low or high |
| DM-ADTTR-019: proxy = DisplayModule DM-ADTTR-016 HDMI-to-MIPI bridge, 500 mA typical at 5 V (store JSON read; one figure for Single $99 and Double Screen $109 variants) | 2.5 | proxy; the 019's own draw is not published |
| AX210 (Wi-Fi; Bluetooth HFP to the headset, BLE to the wrench, SPP to the Picus 2), carrier overhead | 2.0 | ASSUMED, FM-8 (rev 2: the Seeed USB-RS232 converter is gone) |
| **Total** | **36.2** | **Per battery** (R-WER-2): 99.75 Wh x 0.85 (ASSUMED) / 36.2 = **2.34 h**. The two ORed banks give about 4.68 h in total; at equal voltage one bank normally carries the load and empties after about 2.34 h. |

Rev 2 replaces the OAK-D SR's 3.5 W and the ASSUMED 1.5 W for the IMX519 and its LAN boards with the OAK-FFC set's 3.0 W read on the Luxonis docs, so the draw falls from 38.2 to 36.2 W and the runtime rises from 2.22 h to 2.34 h (R-WER-2 credit 0.61 → 0.67). The radio and carrier draw and the 0.85 conversion efficiency stay ASSUMED (FM-8): no AX210 power figure was readable (the Intel datasheet host is refused), and Anker publishes no rated output energy. USB 3 gives the OAK-FFC 4P up to 900 mA (4.5 W), and Luxonis "always recommend[s] externally powering your OAK camera" through the barrel jack on the OAK-FFC 4P, because of current spikes of up to 2 W and voltage drop on long cables (`#luxonis-oak-ffc-4p.external_power_recommended`, read with curl 2026-12-05); the design's 3.0 W plus a 2 W spike is 5 W, above the 4.5 W budget, on a 2 m cable through an adapter. **Cycle-3 fixer: the board is powered from the belt.** The DFR0884's second USB-A output feeds the second Seeed USB-C to A cable, cut at its USB-C end, whose VBUS and GND are landed on a spare 5.5 x 2.5 mm plug of the Jameco 5-pack (the 4P's barrel jack takes 5 V ±10% at 5.5 x 2.5 mm, `#luxonis-oak-ffc-4p.barrel_jack`, oak-hardware README read with curl 2026-12-05), extended with hook-up wire (not priced) if 1 m does not reach the brow. Both parts are already bought, so the BOM total is unchanged. **DFR0884 load:** the DM-ADTTR-019 path (6.2 W: the 019, driver board and panels) plus the OAK set at 3.0 W is 9.2 W, 1.84 A of the buck's 3 A at 5 V; with a 2 W OAK spike, 11.2 W (2.24 A). The README does not state the jack's centre polarity: check it against the supplied Luxonis supply's label before connecting (build step 5). R-WER-2's 3 h would need about 28.3 W at 0.85; the 15 W Orin NX power mode (`data/sensing-compute-power.yaml#seeed-recomputer-j4012.power_modes_w`) would reach it at a VLM and detector latency cost that no source gives (not adopted; FM-20, out of scope for rev 2).

`power.battery_wh` is the per-bank 99.75 Wh, because R-WER-2 is "Runtime per battery".

Power path: 2x Anker Prime 26K → HUSB238 (15 V) each → Pololu #5398 ideal-diode OR → J4012 DC input (input range 9-19 V, record UNVERIFIED). Either bank can be pulled under load. The headset and the Picus 2 run on their own batteries (the Picus "a full working day; recharged in an hour", `#sartorius-picus-2-lh-747041.battery`).

**Hot-swap risks (FM-8):**

- whether the J4012 rides through a 15 V input transient;
- **bus current**: 36.2 W of loads is 2.41 A at 15 V before the DFR0884 and J4012-input losses (which `conversion_eff` does not separately cover downstream of the bus), against a 3 A ceiling for a 15 V USB PD contract (USB PD power rules, recall, UNVERIFIED; the J4012 accepts at most 19 V, so 15 V is the highest usable PDO). One bank normally carries all of it at about 80% of its PDO limit before those losses, so a load peak can trip the bank and brown out the J4012 (FM-8 logs the peak);
- whether the banks share load at equal voltage;
- **idle-bank auto-off:** at equal nominal voltage the PD tolerance decides which bank carries the load, so the standby bank sits at about 0 A, and many power banks switch their output off at low current. When the active bank is pulled, the standby bank must restart and renegotiate PD from 5 V, and the J4012 browns out. FM-8 therefore idles the standby bank for 30 min before each pull. If it fails, add a per-bank bleed load sized to the bank's keep-alive current (ASSUMED until measured) or a dual-input buffer/UPS board (needs pricing). `power.hot_swap` is contingent on FM-8.

| Cable | Run | Part |
|---|---|---|
| Video (belt) | J4012 HDMI → DM-ADTTR-019 | Seeed flat HDMI male to male, 1 m (rated 4096x2160 at 30 Hz, about the 296 MHz pixel clock of 3840x1200 at 60 Hz: at its limit; the 019's HDMI connector type is not published, a fit check out of scope for rev 2) |
| Video + 5 V | belt → head driver board | StarTech USB315CCV2M, USB-C, 2 m |
| Tracker and world camera (rev 2) | belt USB-A → OAK-FFC 4P | second StarTech USB315CCV2M 2 m USB-C cable + StarTech USB31CAADP USB-C (f) to USB-A (m) adapter, USB 3.1 Gen 1. Luxonis warns that 'a long (>2m) USB cable might cause issues' (`data/hifi-parts.yaml#startech-usb315ccv2m` notes), so this 2 m run is at the limit; FM-20 checks the frame rate and the negotiated USB speed at the Jetson. Head side: three 15 cm FFC cables from the board to the two OV9282 modules and the IMX378 AF, one shipped with each module (docs catalog, read with curl 2026-12-05) |
| OAK-FFC 4P power (fixer) | DFR0884 second USB-A → OAK-FFC 4P barrel jack | the second Seeed USB-C to A cable, USB-C end cut off, VBUS/GND on a spare Jameco 5.5 x 2.5 mm plug; hook-up wire to reach the brow (not priced); the third cable under the goggle seal (FM-1) |
| Power | banks → triggers → OR → J4012 | two USB-C to C cables (3 A) from the banks to the HUSB238 receptacles: not priced, and whether the A110A box includes one is not read (bank cables are out of scope for rev 2); Jameco 2.5 x 5.5 mm plug-to-screw-terminal 5-pack and an Adafruit #369 2.1 mm plug (the J4012 barrel size is not published, so both sizes are bought); hook-up wire not priced |
| Adapter supply | 15 V bus → DM-ADTTR-019 | DFRobot DFR0884 5 V 3 A buck (12-24 V in) → first Seeed USB-C to A cable → 019 USB-C power input (its second USB-A output feeds the OAK 5 V lead); USB-A gives no PD contract, so the 019 drawing 3 A from it is a build check (step 5) |
| Pipette (rev 2) | Picus 2 → J4012 | Bluetooth SPP from the AX210 (no cable); USB-CDC over the pipette's Micro-USB port is the fallback (https://raw.githubusercontent.com/kelvinchow23/picus2/main/README.md: "Connect the pipette to the host via Micro-USB → USB-A", read with curl 2026-12-05); whether a cable ships with the pipette is not read and none is priced (the Picus is hand-held, so the cable is used only for bench bring-up and charging) |
| Wrench | NorTronic 43536 BLE → J4012 | direct BLE from the AX210 (no cable), given Norbar's profile in writing; Norbar #43513 USB adapter is the fallback (unpriced; order condition) |
| Hardware | frame, mounts | 2x Seeed Grove M2 nylon screw-and-nut packs (no M3 is specified) |
| Headset | radio | Shokz Bluetooth to the AX210: microphone over BlueZ HFP (16 kHz wideband at best, per data/sensing-compute-power.yaml#shokz-opencomm2 notes), sharing the radio with the wrench's BLE and the pipette's SPP links; the UC version's USB dongle (+$40) is the fallback |

## 10. Build steps

1. Order from the order sheet (section 1a). Request the binocular driver board quote first, with its **purchase conditions** (section 1a): a side-by-side 3840x1200 (or two-input) mode with no frame buffering (a6, section 6); price, lead time, mass and power. Then order the DMGTX0068WUNA pair. Ask whether the $149 DM-ADTTR-028 HDMI-to-dual-LVDS board supports the ECX343 (open question 9). Ask Lensabl for a written yes on printed carriers, the polycarbonate/Trivex price and the per-surface reflectance of its AR coating (≤ 1.246% needed); ask the Norbar distributor for the 43536 price and the BLE data profile, or a #43513 price; ask Sartorius's OEM team for the Picus 2 API Integration Manual and a written yes on 0.1 µL command volumes (section 1a); order the OAK-FFC-IMX378 **AF** module, not the -FF.
2. Print frame v1 in MJF PA12:
   - engine pockets with ±6 mm IPD slots;
   - **two separate lens carriers**, full-rim, one with -2.00 D rims at about 15 mm and one with 54 x 45 mm +2.00 D rims at about 27 mm, because Lensabl edges one set of lenses per frame and offers no CR-39 for rimless frames;
   - a brow bar carrying the OAK-FFC 4P board (62 x 38 x 22 mm), the two OV9282 modules at a fixed baseline and the IMX378 AF at the centre, with FFC cable channels (rev 2);
   - temple arms;
   - cable channels to one temple exit;
   - the SPAAM stylus and three tag plates (tags laser-printed in-house and bonded), and a ChArUco board printed in-house for the stereo calibration.
3. Mail each carrier to the optical lab as its own frame: the eye-side pair in polycarbonate or Trivex, AR coated, CT ≥ 2.0 mm, centred on the user's pupil distance; the world-side pair in CR-39, AR coated. If the lab refuses a printed carrier, use a local lab or cut the Newport/Edmund fallbacks (glass is not acceptable on the eye side).
4. Bring up the J4012:
   - flash the Seeed J401 JetPack 7.2 image; run TensorRT-Edge-LLM Qwen3-VL-4B at 25 W with the real prompt length, and at the same time DepthAI streaming the IMX378 at 4056x3040 / 15 fps plus both OV9282 at 1280x800 / 15 fps over the 2 m cable and C-to-A adapter (FM-20); no CSI driver is needed (g2b);
   - fit the AX210 in the M.2 Key E slot and check its Linux driver;
   - write an OAK-FFC board configuration for the brow-bar camera positions (sockets and camera poses; check on the 4P's silkscreen which two sockets are the 4-lane MIPI ports and put the IMX378 on one) and calibrate the OV9282 pair with the ChArUco board (the OAK-D SR's factory stereo calibration is gone); calibrate the camera-to-IMU extrinsics against the board's BNO086 (for example with Kalibr) for Basalt VIO; then run DepthAI v3 Basalt VIO and AprilTag on the OV9282 pair with the BNO086 IMU and a constant-acceleration predictor (rev 2.1);
   - **late warp (rev 2.1; cycle-4 fixer corrections):** after each frame is rendered, a GPU re-projection pass samples the newest IMU-propagated pose at the desired present minus max(20% of a frame, 3.0 ms), 3.33 ms at 60 Hz, **predicts it to each row's photon time** and re-projects the frame (rotation only), on Monado's compositor schedule when no display timing is available (`data/hifi-rev2-1.yaml#hifi-rev2-1-monado-frame-pacing`). The photon time is the desired present + 16.67 ms (the buffered frame) + the row's scan-out offset, present + 25 ms at mid-screen. In Monado, set `U_PACING_COMP_PRESENT_TO_DISPLAY_OFFSET_MS=16.7` (default 4.0 ms, u_pacing_compositor_fake.c line 41; calc_display_time adds it to the present, lines 199-203) and have the device report a ROLLING, TOP_TO_BOTTOM panel with a 16.67 ms scan-out so each row gets its own pose (comp_renderer.c lines 276-311, 339-342); with the scan mode unknown, use 25 ms (mid-screen). Monado's stock predictor is constant-rate (m_predict.c line 46), so write the constant-acceleration predictor for this build (angular acceleration from the BNO086 gyro, filtered). The pass needs a per-frame vblank timestamp (Monado direct mode with VK_EXT_display_control, or DRM/KMS vblank events; the fake pacer otherwise free-runs) and a high-priority GPU queue ahead of the VLM, YOLO and OCR work; check both on L4T. Whether Monado itself runs on the J4012's L4T display path was not checked; an application pass on the same schedule is the fallback. Log the pose-sample, vblank and photodiode times and the configured offset for FM-5;
   - AX210 Bluetooth for the headset: pair the OpenComm2 over HFP (mSBC) with BlueZ/PipeWire on the J4012 and record 100 task phrases while the NorTronic BLE and Picus SPP links are active; if HFP fails, switch to the UC version with its USB dongle (+$40).
5. Wire the power path: HUSB238s at 15 V → Pololu #5398 → J4012 through the matching DC plug (2.5 or 2.1 mm, whichever fits); 15 V bus → DFR0884 → Seeed C-to-A cable → DM-ADTTR-019, and check that the 019 passes 5 V / 3 A to the head without a PD contract on its input. Make the OAK-FFC 4P 5 V lead (the second Seeed cable cut at its USB-C end, VBUS/GND on a spare Jameco 5.5 x 2.5 mm plug); check its centre polarity against the label of the Luxonis supply in the 4P box and the voltage at the barrel under load (5 V ±10%) before connecting. Pull-test each bank 20 times under load after 30 min idle (FM-8), with a USB-C meter on the head-unit and OAK-FFC draws.
6. Display chain: J4012 HDMI (3840x1200 custom mode) → 1 m HDMI cable → DM-ADTTR-019 → USB-C → driver board → engines; if the link drops out at 296 MHz, use a Premium High Speed cable. Check per-eye disparity, then measure MTP with the late warp on and off and the residual with prediction off, constant-rate and constant-acceleration, with the FM-20 load (Qwen3-VL-4B + YOLO26s + OCR) running (FM-5).
7. Calibrate the cameras through the goggle lens: the OV9282 pair's extrinsics to the display, and the IMX378 AF focus at 0.4 m. Do a SPAAM stylus calibration per user (FM-4) and a tag-pose accuracy run at 0.40 m with the OV9282 pair (FM-3).
8. Tools:
   - pair the NorTronic 43536 directly over BLE from the AX210 with Norbar's data profile; if Norbar does not supply it, buy the #43513 USB adapter (quoted fallback) and parse ASCII-mode readings from its USB serial stream;
   - pair the Picus 2 over Bluetooth SPP (USB-CDC over its Micro-USB port as the fallback) and put it in the semi-automated host-commanded mode from Sartorius's manual (order condition (5)); the engine never auto-dismisses the pipette's motor-control prompt, the user confirms on the device. Before any live use read GET_MODEL, GET_NOMINAL_VOLUME and GET_MIN_VOLUME, then dispense a commanded 84.5 µL of water into a tared tube on the lab's own balance (about 1 mg/µL; pass 84.0-85.0 mg) to fix the command unit (FM-12). For each WL-1 primer and WL-2 transfer step the engine sends the procedure volume as the aspirate or dispense command and waits for the completed-action report;
   - gate the torque and pipette steps on the reading; AM-1's 150 lbf·ft seat torque and WL-1's 422 and 1,056 µL stay camera reads.
9. Goggle marking (GOGGLE-MARK, recorded by the user in build/hifi/safety/wear-gate.yaml only), fit, seal and splash at the cable exits, then the lab impact screen on dummies (FM-1, Rx-lens-carrier method); heat and fog (FM-21), including the J4012 temperature inside the Condor pouch; IP and ethanol tests (FM-13, FM-14); retention (FM-15).
10. Pilot runs of the four AM and four WL procedures for the channel measurements (FM-16 to FM-18), with the spoken step confirmation required before the UI advances (FM-17 measures the compliance). Train the per-procedure step recogniser, tiled count detector and detail classifier on the pilot video.

## 11. First measurements (replace every ASSUMED value)

| FM | Measures | Replaces | Procedure | Pass |
|---|---|---|---|---|
| FM-1 | Goggle marking, clearance, seal and impact | f1 clearance and marking; the `safety.z87` "without gaps" note | **GOGGLE-MARK** (the marking step, section 8): read Z87+ (and D3) on the delivered S3970HS, or on the S3970HSF if the S3970HS is unavailable; the user records it only in build/hifi/safety/wear-gate.yaml. It can only lower `safety.z87` (P12, Downward only): a read that is not `pass`, a missing Z87+ mark or another product is recorded by the integrator in STATE.md, and the next plan holds a designer item that sets `safety.z87.v` false or replaces the protector line; the goggle is not worn meanwhile. Fit the assembled head unit under it; light-leak and droplet screen at the cable exits (in-house only: the D3 test does not cover face fit); camera FOV for vignetting. A test lab then runs the **Rx-lens-carrier method** of Z87.1-2020 on the goggle **with the head unit installed**: 4 high-mass at 127 cm (§9.11.3.3) and **12 high-velocity at 76.2 m/s**, two per §9.12.3 site (§9.12.3.3), each on a new assembly, with the standard's -5.0 D / +5.0 D test lenses in the carriers (half each) or a stated departure if the real -2.00 D lens is carried; dummies carry the eye-side carrier and a 1.5 mm glass blank at 22 mm (section 8); 16 goggles are consumed | marks present; pass per §7.1.4.1, and no contact between the goggle lens and the waveguide blank, engines or OAK-FFC parts; static gap larger than the measured deflection; continuous seal |
| FM-2 | Head mass parts | mass.head: driver board, OAK-FFC modules (12 g, docs catalog 4 g each, UNVERIFIED) and FFC cables (12 g ASSUMED), frame, cables (now three, including the OAK 5 V lead) | 0.1 g scale per sub-assembly | sum ≤ 400 g (zero point) |
| FM-3 | Tag pose error at 0.40 m | pose_err_deg | 5 cm 36h11 tag on a breadboard at known poses, with overlay check points 0, 50 and 100 mm off the tag plane and 0, 50 and 100 mm laterally from the tag centre (rev 2.1; lateral points added by the cycle-4 fixer) and the corner noise through the goggle lens; the user-calibrated OV9282 pair through the goggle lens (rev 2: no factory stereo calibration); 200 poses at the 15 fps design rate; absolute error, not adjacent-pose error; also the near limit of stereo depth at the chosen baseline; optionally the OV9282 binned 640 x 400 mode at 30 fps (0.12 Gb/s for the pair; `#luxonis-oak-ffc-ov9282.binned_mode_400p`) as a registration-versus-pose-error trade | mean ≤ 0.210° over 0-100 mm off the tag plane and 0-100 mm lateral (≤ 0.20° at the tag centre in the plane); report the 50 mm-lateral worst case (≤ 0.206° keeps R-DSP-7 under 0.3°) |
| FM-4 | SPAAM calibration error, slip and goggle swap | calib_err_deg | Camera-in-eye rig; 5 users x 3 donnings; reprojection at 0.4 m; repeat after 30 min of work, after a goggle re-don and after a clear-to-gray swap, without recalibrating | median ≤ 0.16°; slip ≤ 3 mm; swap shift reported |
| FM-5 | Motion to photon, warp lead, prediction residual and binocular mode | motion_to_photon_ms (and its ASSUMED 3.33 ms warp lead and buffered frame), prediction_residual, a6 | At the 15 fps tracking rate, **with the FM-20 load (Qwen3-VL-4B + YOLO26s + OCR) running**: photodiode + rotary platform (Seo et al. 2017 method) with the late warp on and off, and prediction off, constant-rate and constant-acceleration; log pose-sample, vblank and photodiode times, the photodiode pulse width (emission duty), IMUPacket getTimestampDevice() against the host receive time (IMU transport) and the configured present-to-display offset; set the offset from the measured present-to-photodiode delay and re-run; report the missed-vsync rate; per-eye disparity check with a stereo camera pair | MTP ≤ 33.2 ms (break-even with pose 0.210; 33.3 ms in the budget) and a constant-acceleration residual ≤ 0.143 at that horizon, beating constant rate, so R-DSP-7 ≤ 0.3°; missed vsyncs reported; per-eye images confirmed |
| FM-6 | Lens T, eye luminance, image distance | transmittance, luminance, virtual_image_m | Lux meter through each lens and the full stack; luminance meter at the eye position; focus a camera on the overlay | each AR surface ≤ 1.246% reflectance; goggle T ≥ 0.910; stack T ≥ 0.70 measured through the actual S3970HS; image 0.40-0.50 m |
| FM-7 | Gray goggle T and swap time | dimming_min_transmittance | Lux meter through the S3971HS (category 3 needs T ≤ 0.18); time the swap with gloves in the designated area; ramp CR with a luminance meter | T ≤ 0.18; CR ≥ 1.4 |
| FM-8 | Power draw, efficiency, hot swap | power.items (1 ASSUMED, 2 proxies, the OAK-FFC set on the docs basis), conversion_eff, hot_swap | USB-C power meters on both banks and on the OAK-FFC 4P link under VLM + YOLO load; Wh in vs out; 20 pulls of the active bank under full load, each after the standby bank has idled ≥ 30 min; the OAK-FFC 4P on the belt 5 V lead, logging the barrel voltage and the DFR0884 output current | no reboot; ≥ 3 h per bank; peak 15 V bus current ≤ 2.7 A logged over 60 min of VLM + YOLO load; barrel 4.5-5.5 V under load; DFR0884 ≤ 3 A |
| FM-9 | Exposure and gain for OCR | camera.exposure_ms (derived light check) | Sweep exposure and analogue gain on the IMX378 AF through the RVC2 ISP at 300, 500 and 1,000 lux and on the ramp; OCR 2 mm labels at 0.4 m | ≤ 5.7 ms at OCR ≥ 0.9, including 8.0x gain at 500 lx (the Raspberry Pi tuning file's normal-mode cap) and 13.2x at 300 lx (a custom mode); record the RVC2's maximum analogue gain, which Luxonis does not publish |
| FM-10 | Pipeline sub-latencies | latency transfer (UNVERIFIED, scaled from the Luxonis docs row), OCR, decide, vlm.transfer; GPU contention | Timestamps from the DepthAI capture time to the host buffer over the 2 m USB 3 cable, then to detection, OCR on the label crop, decision and render, with the VLM running concurrently | capture-to-host ≤ 468 ms (R-AI-2 break-even; 123.4 ms in the design, 223 ms if the link saturates); fast ≤ 250 ms, VLM ≤ 1.5 s |
| FM-11 | ASR in noise | asr_noise_dba | Babble or hangar noise at 85/90/95 dBA; 100 task phrases through the OpenComm2 boom over BlueZ HFP (the Bluetooth-only headset's only microphone path) with the NorTronic BLE link active; Whisper fine-tuned; also measure mouth-to-mic distance | WER ≤ 15% at the claimed level |
| FM-12 | Tool links | tool.p; Picus 2 commanded mode and 0.1 µL volumes; 43536 radio and BLE profile | 50 NorTronic tightenings over direct BLE (or the #43513 fallback); first GET_MODEL / GET_NOMINAL_VOLUME / GET_MIN_VOLUME and a gravimetric check of a commanded 84.5 µL on the lab's balance; then 50 Picus 2 commanded aspirate/dispense cycles over SPP at 84.5 and 100 µL in the semi-automated mode, reading back the commanded volume and the completed-action report | ≥ 0.99 received and parsed; the commanded 84.5 µL weighs 84.0-85.0 mg (water) and is not rounded to 84 or read as 8.4 |
| FM-13 | Ethanol wipe | safety.cleanable (now false on a sourced exclusion) | 100 wipes of 70% ethanol on each head-worn material, the AR-coated lenses included (spare pair) | no haze, crazing or coating loss; only then back to true |
| FM-14 | Ingress | safety.ip_code | IEC 60529 IP5X dust + IPX4 splash on the head unit under the goggle | IP54 |
| FM-15 | Retention | safety.retained | Bend-over and head-shake protocol, 20 cycles | no displacement |
| FM-16 | OCR, count, detail | text.frames, count, detail | Our camera on 2 mm labels, fastener counts and safety wire at 0.4 m; tiled YOLO26s count; detail classifier false-reject rate on good parts | per-frame OCR ≥ 0.82; count min_px ≤ 14, with the wrong-count rate and the abstention (unresolved) rate both reported at N = 24 (count.fp is P(wrong count given unresolved) in the simulator); detail fp ≤ 0.074 |
| FM-17 | Step, zone, voice, severity thresholds | step (recall 0.816, delay 20.4 s), zone (recall 0.57: ENIGMA-51 mean p-mAP over first contact and de-contact, offline, read as recall), voice compliance 0.95 with the blocking UI, ask/cue severities | 10 recorded runs per procedure, labelled, gloved; log step-event delay after completion, per-breach zone hits, and the share of step boundaries at which the spoken confirmation is given before the UI advances | recall ≥ 0.82, step delay reported; zone recall ≥ 0.57 and fp ≤ 0.32/min; voice compliance ≥ 0.95 (at 0.85 R-AI-5 falls to about 0.82) |
| FM-18 | Well localisation | well.sigma_mm, well_alerts | Plate tags + tip fiducial; 96 tip placements; per-event tip error | well_alerts back to true only if ≤ 1.6 mm per event |
| FM-19 | IPD fit and centration | a4, a5 | 10 users' IPD vs the ±6 mm slot range and the eyebox (orientation); lens-centre-to-pupil decentration | full overlay visible for all users; decentration ≤ 1 mm |
| FM-20 | JetPack stack and USB link | g2, g2b, camera frame rate | Seeed J401 image on JetPack 7.2; DepthAI with the IMX378 at 4056x3040 / 15 fps and two OV9282 at 1280x800 / 15 fps over the 2 m cable, with Qwen3-VL-4B TensorRT-Edge-LLM on one image, J4012 at 25 W, real prompt length; log the negotiated USB speed through the C-to-A adapter (the docs name a link stuck at USB2 as most often the cable or port) | USB3 negotiated; all three streams hold 15 fps at the Jetson while the VLM runs; VLM path ≤ 1.5 s |
| FM-21 | Heat and fog | (new in rev 1) | Full pipeline 60 min under the goggle at 25 °C and 35 °C ambient; thermocouples on the OAK-FFC 4P board, the camera modules, brow pads and goggle air; log fog on the waveguide, lenses and camera windows; belt adapter temperature in sun | skin-contact surfaces ≤ 43 °C (IEC 62368-1 long-contact limit, recall: verify); no fog; no OAK shutdown; DM-ADTTR-019 ≤ 40 °C |

## 12. Catches

1. **Head mass is 358 g against a 200 g target (credit 0.21; rev 1.1 380 g, 0.10).** The biggest weights are the goggle (96 g), the frame (60 g, ASSUMED) and the two engines (50 g). Rev 2's OAK-FFC set saves 22 g with 12 g for its three modules (4 g each in the docs catalog, UNVERIFIED) and 12 g ASSUMED for their three 15 cm FFC cables (FM-2). Remaining options, none adopted:
   - for aviation-only work, a lighter Z87.1 OTG spectacle, since D3 is only needed at the wet bench;
   - the 3M GoggleGear 500 (49 g, extract), which is not an OTG model and has no read marking;
   - the DMGTX at the datasheet's 19.5 g (CONFLICT; FM-2 weighs it);
   - a lighter frame.
   ≤ 200 g is not reachable from sourced masses in this architecture (research/hifi-rev2-trades.md Part C).
2. **Registration is 0.301°, 0.001° over the 0.3° target (rev 2.1, cycle-4 fixer; the worker's draft had a 0.003° pass at 0.297°).** A late GPU warp on Monado's default schedule (3.33 ms lead) and a constant-acceleration predictor bring MTP to 33.3 ms and the residual to 0.144, with the pose term at its worst case over 0-100 mm off and 0-100 mm lateral of a tag, 0.210° (section 6). It rests on comparables from other systems (TopoTag on a robot arm, Moser and Swan's SPAAM on another HMD, LaValle's OCR-copied Rift values, Monado's default schedule) and on two ASSUMED terms: one buffered frame and the J4012 meeting the warp lead. It also needs a warp that predicts to each row's photon time (on Monado's 4.0 ms default offset it is 0.49-0.69°), a custom constant-acceleration predictor (Monado's stock one is constant-rate: 0.344°), a vblank-locked pacer (0.386° free-running) and no missed vsyncs under the VLM load (0.554°). It also fails with a second buffered frame (0.554°), LaValle's worst-case ratio (0.336°), ILLIXR's Sponza warp latency (0.345°), Monado's real-pacer ceiling (0.321°), a global-emission or full-persistence panel (0.386°), 1 ms of IMU transport (0.308°) or the maximum pose jitter (0.353°). Overlays within 50 mm of a tag centre (0.298°), a line-buffered board (0.265°), a 400 Hz gyro (0.288°) or the panel's 120 Hz mode (0.266°) bring it under. The HDMI→USB-C converter and driver-board latencies are unpublished. FM-3 and FM-5 decide.
3. **The binocular driver board is quote-only.** Its price ($701 proxy), side-by-side mode (a6), mass, power and lead time are unknown. A mirror-only board breaks world-locked overlays.
4. **Goggle marking, clearance, impact and cable exits (FM-1).** The Z87+ marking is not read on any maker page (section 8); the Rx-lens-carrier screen needs 16 sacrificial assemblies, so it runs on dummies, and the lab price is unknown (B-67). A failed fit could force the tracker outside the goggle, where it becomes a §5.6 accessory and rigidity becomes the problem.
5. **Heat and fog under the goggle (FM-21).** About 6.7-8.7 W sits inside the goggle (its vent type is not sourced); the belt adapter is rated only to 40 °C.
6. **USB link (g2b, rev 2).** The CSI risk is gone, but all three cameras share one USB 3 Gen 1 link at 2.47 Gb/s against the docs' unsaturated 2.6 Gb/s, over a 2 m cable at the limit of Luxonis's guidance; the same guide says a USB3 downlink "should be about 2.5 Gbps", so the rev 2 load is within about 1% of the typical downlink. If the link saturates, the frame transfer is about 223 ms and R-AI-1 rises to 512 ms (credit 0.65). The 12 MP world camera runs at 15 fps, not its 30 fps maximum.
7. **One Orin NX runs everything.** The VLM (6 GB), tiled counting and the vision/ASR workloads share the GPU. The AGX Orin upgrade breaks the budget.
8. **Clear T is 0.708 with AR lenses, 0.008 above R-DSP-5's 0.70.** The AR figure is the higher of two lab sol-gel samples on glass (PMC9716534), not Lensabl's coating, and the goggle's 0.92 is a generic Honeywell clear figure. It holds only if Lensabl's coating reflects ≤ 1.246% per surface and the goggle transmits ≥ 0.910; bare polycarbonate gives at most 0.901 (0.693, fail), and the Z87.1 0.85 floor 0.654 (FM-6).
9. **Tool coverage (rewritten for the current simulator).**
   - The NorTronic tops out at 147.5 lbf·ft and AM-1's seat torque is 150. The simulator reads each tool's range (`assistant/sim/perception.py` tool_ranges, from the record's `torque_ftlb_range`) and credits a tool read only when both the performed value and the step's expected value lie inside it (tool_reads), so the 150 is a **camera read** of the wrench display in the simulator as in the design. AM-1 torque_final 40 and AM-3 18 are tool reads, except that a wrong 150 at torque_final is itself out of range and falls to the camera. The Picus range holds both the expected and the wrong value of each covered step (84.5 / 8.45, 100 / 10).
   - The Picus 2 covers WL-1's 84.5 µL primers and WL-2's 100 µL transfers in commanded mode only; WL-1's 422 and 1,056 µL, AM-2's 25 lbf·in, WL-4's masses and pH have no live tool.
   - The third-party Picus driver sends whole microlitres (84.5 → 84, at the edge of the 0.5 µL tolerance); whether the firmware takes 0.1 µL is an order condition and FM-12.
   - The wrench's radio SKU and BLE profile come from search extracts; the direct BLE link needs Norbar's profile in writing, or the unpriced #43513 adapter (an order condition, section 1a; FM-12).
10. **Voice.** The ramp procedures run at 95 dBA, above the derived 88 dBA usable-ASR level (FM-11). "Next" is a navigation command, never a sign-off. Rev 2's compliance of 0.95 assumes the UI blocks until the confirmation is heard; at 0.85 R-AI-5 is about 0.82 (FM-17). The 0.95 is a barcode-scan rate on a ward where scanning was required but could be bypassed (12 of 255 scannable doses given unscanned), which the cited record calls the upper end; van der Veen et al. 2018 found workarounds in 66% of administrations. A strict voice-only block would stall the user where ASR fails (the ramp at 95 dBA), so a non-voice fallback input is needed there: a headset button event over Bluetooth is the candidate (not sourced; FM-11), and FM-17 counts its use as non-compliance.
11. **Well alerts are off.** The only published fiducial tip error (2.45 mm per event, 2.89 mm simulator-equivalent) would give about 3 false alarms per hour or more. Wrong-well reads are advisory until FM-18 shows ≤ 1.6 mm per event.
12. **Step timing (rewritten for the current simulator).** The cited step recogniser reports a step 20.4 s after completion (IndustReal B3 on recordings with errors). The simulator now emits a true step report at step end + the delay + path latency (`assistant/sim/perception.py` step_delay), so it no longer credits a detection at step end; rev 2 declares `ai.channels.step.delay_s` 20.4 s from the same record as the recall, and the run reports that record as `step_delay_src`. Spurious step reports come from their own nested generator, so a higher step `fp_per_min` only adds false reports; it is no longer rewarded (the cycle-1 table in section 15 shows the old behaviour).
13. **Belt mass.** Two banks weigh 1.2 kg, plus the J4012. The J4012 has a fan, so it is not IP54.
14. **Lab edging.** Lensabl edges one set per frame, so two carriers are mailed; whether it edges into a printed carrier is unconfirmed.
15. **The world camera is rolling shutter at 15 fps** in the full-resolution mode used for reading (rev 1.1: 9 fps). R-SNS-1 is 16.8 px against 16, a 0.8 px margin, so any lower-resolution read mode would take it below 16. The scorer uses the average pixels per degree (4056 px / 69°); by pinhole geometry at the image centre, where labels are read, f = 2028 / tan 34.5° = 2,951 px and a 2 mm character at 400 mm is 14.8 px, below 16 (cycle-4 engineering red team; lens distortion, not published, moves it either way). FM-16 reads 2 mm labels at the centre and at the edge. A 1080p60 or ROI mode would cut capture and voting latency but drops label_px; no mode-switch latency is sourced, so it is not claimed (out of scope for rev 2).
16. **Budget margin is $1,381.10 ($390.54 with conflicts high)**, with the driver board still a $701 proxy (ceiling $1,091.54 with conflicts high) and the Lensabl material upcharge, the NorTronic 43536 premium, the #43513 adapter, a Micro-USB cable for the Picus fallback, hook-up wire and the bank USB-C cables unpriced. Two risks fail R-BUD-1 at high values: the NorTronic priced like RS UK's 43502 ($10,512.36) and the 43537 swap ($10,340.79-$10,924.21). The landed estimate with conflicts high is $10,333.05, over the cap (P10 §8 order-day gate, section 1). The Picus 2 is the largest conflict: $1,170 nominal against Cenmed's $1,716.04.
17. **R-SAF-2 fails (claimed, since rev 1.1).** The lens supplier excludes alcohol cleaning, so `safety.cleanable` is false. Recovery needs an alcohol-rated lens coating or a procedure that keeps ethanol off the lenses, then FM-13.
18. **R-AI-1 is 413 ms (rev 1.1: 479 ms).** 15 fps capture and voting (66.7 ms each) replace 9 fps (111.1 ms), but the USB frame transfer is 123.4 ms: the Luxonis docs' 83 ms for a 4K ISP stream at 26 fps on USB 3 Gen 1, scaled by the pixel ratio (a modelling step, UNVERIFIED). The research note's 323 ms assumed 30 fps and an unscaled transfer, which the USB link does not carry. R-AI-2 holds while transfer ≤ 468 ms. Rev 2.1: the 130 ms OCR term maps the A100 end-to-end full-image time onto one label crop on the Orin NX at scale 1.0, an ASSUMED scale since the cycle-4 fixer (section 18); the T4 module times (one detection per benchmark image plus one text-line recognition, inference only) scaled to the Orin NX (20-41 ms) would give 303-324 ms, and the A100 time scaled by the Orin NX / T4 ratio (333 ms) 616 ms. No Orin-class PP-OCR time is published; FM-10 measures it.
19. **The zone channel is worse than assumed.** Zone recall 0.85 → 0.57 rests on a published trained detector (ENIGMA-51 mean p-mAP over first contact and de-contact, offline ActionFormer, read as recall: a mapping), a stand-in for gloved zone breaches. count.fp stays ASSUMED 0.05 (research/perception-gaps.md F3).
20. **Camera-read pipette volumes collide (rev 2).** Under the declared `value_parser: fit`, a camera read of the pipette counter cannot tell 422 from 42.2 µL (WL-1 mm_water): rev 2 reads neither the counter's separator nor the pipette model, so that wrong volume is a structural silent confirm (bench/LOOKALIKE.md). The Picus takes the other two collisions (84.5 / 8.45, 100 / 10) off the camera. The simulator does not read the matcher or parser until B-29 (a).
21. **Auto-focus on a head-worn camera (fixer).** Luxonis rates its auto-focus modules' vibration tolerance "Low" against "High" for fixed focus: "In high vibrations, this electromagnetic force is overpowered and the lens vibrates all over the place", and "even if you set manual focus, the AF coil ... won't be able to keep" the lens in place (https://docs.luxonis.com/hardware/platform/sensors/focus-type.md, read with curl 2026-12-05; `#luxonis-oak-ffc-imx378-af.af_vibration_tolerance`). FM-9 and FM-16 therefore check OCR on 2 mm labels while walking and during wrench use. The fixed-focus -FF module is the fallback only if labels are always read beyond 50 cm, which this design does not assume.
22. **Picus command unit and mode (fixer).** The only open command set says its microlitre unit is "the model default unit for a 5000 µL pipette", so on the 5-120 µL LH-747041 a command of 84 might mean 8.4 µL, the very error the pipette is bought to remove; and it implements only the Protocol mode, which moves the piston at once and auto-confirms the on-device prompt. FM-12 fixes the unit gravimetrically before the tool is trusted, and the semi-automated form is an order condition (section 1a).

## 13. Per-requirement table

This is the cycle-2 (rev 1.1) table, kept as history. The rev 2 before/after run is in section 17.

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

1. **The driver-board quote (B-53, the one blocking price).** Rev 2.1: the questions to send DisplayModule, as written (item 9 and the duty question in item 3 added by the cycle-4 fixer):
   1. Does the USB-C binocular driver board for two DMGTX0068WUNA drive both panels over their dual-link LVDS inputs (2 clock + 10 data pairs per panel, 1.8 V) at 1920x1200 and 60 Hz?
   2. Does it accept one 3840x1200 side-by-side stream at 60 Hz (or two inputs) and send the left half to one panel and the right half to the other? If it only mirrors one 1920x1200 image, please say so.
   3. Does the board, or the panel's controller, hold a full frame before scan-out? What is the delay in ms from the last input line of a frame to the first panel row lit? Is the ECX343's emission rolling (row by row) or global? What is the panel's emission duty (persistence) per frame at 60 Hz, and can it be reduced?
   4. What is the board's mass in grams, with and without its cables?
   5. What does the board draw at 5 V, in W, with both panels at 3,500 cd/m2?
   6. What is the lead time for the board and two DMGTX0068WUNA modules ordered together?
   7. What is the unit price? (R-BUD-1 holds while it stays at or below $1,091.54 with every price conflict at its high value, $2,082.10 at the prices used.)
   8. Does the $149 DM-ADTTR-028 dual-LVDS adapter drive the ECX343 (question 9)?
   9. Can the board drive both panels in the '120Hz Drive' mode of the DMGTX0068WUNA datasheet (section 3.6 power table), and at what input timing (3840x1200 at 120 Hz over HDMI or DP Alt Mode)? (Cycle-4 fixer; it would cut motion-to-photon to about 20.5 ms, section 6.)
2. What are the internal clearance of the Uvex Stealth OTG, the measured VLT of the clear S3970HS (0.92 is Honeywell's generic clear figure; Z87.1's floor is 0.85) and the gray S3971HS, the S3971HS's USD price, and does the delivered goggle carry the Z87+ and D3 marks? sps.honeywell.com and www.pipglobal.com (WebFetch ENOTFOUND), and sps.honeywell.com, safety.honeywell.com, us.pipglobal.com, www.uline.com and www.motion.com (proxy CONNECT 403), and automation.honeywell.com and ca.pipglobal.com (the PIP spec sheet; proxy refused, 2026-12-05) would verify the marking on a maker or reseller page; none could be read.
3. Will Lensabl, or a local lab, edge into a printed PA12 carrier; what is the polycarbonate/Trivex upcharge; what reflectance does its standard AR coating have (R-DSP-5 needs ≤ 1.246% per surface); and is any of its coatings rated for 70% ethanol (R-SAF-2)? lensabl.com and lensabl.zendesk.com are refused.
4. Rev 2: does the Picus 2 firmware take 0.1 µL command volumes over its host interface (the only open driver read rounds to whole microlitres), what is the LH-747041's command volume unit (the driver's microlitre unit is stated for the 5,000 µL model), is there a semi-automated command in which the pipette waits for the user's trigger (the open driver implements only the auto-confirmed Protocol mode), does its completed-action report carry the volume, and will Sartorius's OEM team supply the API Integration Manual? What is its current US price (pipette.com $1,170, Sartorius 2026 list $1,310.19 and Cenmed $1,716.04, all extracts)? pipette.com and shop.sartorius.com refuse the proxy; www.sartorius.com answers curl with an Akamai 403 but WebFetch reads it, and its pages show no price.
5. What does the NorTronic 43536 cost in the US, and will Norbar supply its BLE data profile for a direct link? www.norbar.com answers curl and WebFetch with a Cloudflare 403; protorquetools.com is refused.
6. Rev 2.1: the OAK-FFC-IMX378 **AF** module is carried at its $79.99 search extract (Luxonis shop and Knox Labs; Newegg $117.99 is the high), not read on a vendor page. Is it in stock (Luxonis '51 units in stock' in an undated extract against 'Out of stock' at checkout in a cycle-3 extract; Knox Labs and Roboflow in stock)? What do the three modules and their FFC cables actually weigh (the docs catalog gives 4 g per module, possibly a default; no cable mass)? shop.luxonis.com, new-store.luxonis.com, checkout.luxonis.com, store.roboflow.com and newegg.com are refused; allowing shop.luxonis.com or new-store.luxonis.com would let the price be read (grade 1.0). The FFC cables ship with the modules (docs catalog, read).
7. Rev 2: what is the capture-to-host latency of a 4056x3040 ISP frame at 15 fps over the OAK-FFC 4P's USB 3 Gen 1 link with both OV9282 streams running (123.4 ms scaled from the docs' 83 ms 4K row, or 223 ms if the link saturates)? FM-10 and FM-20 measure it.
8. What do the DM-ADTTR-019 and the AX210 draw, and what does the OAK-FFC set draw in this configuration (3.0 W docs basis against about 5 W on the OAK-D Pro datasheet basis)? cdrdv2-public.intel.com is refused.
9. Does DisplayModule's $149 DM-ADTTR-028 HDMI-to-dual-LVDS board support the ECX343? It would replace about $800 of quoted board and converter and may cut one buffered frame.
10. What does a test lab charge for the Rx-lens-carrier impact screen (4 high-mass + 12 high-velocity at 76.2 m/s) on the goggle with a dummy head unit installed (FM-1), and will the lab and the site safety officer accept dummies? (B-67; `data/eye-protection-integration.yaml#eyepro-z87-test-labs`: no lab price published.)
11. Which hosts would lift the BOM's grade-1.0 share from 39.0% to 80%? A readable page for the NorTronic (www.norbar.com or a distributor), the Picus 2 (shop.sartorius.com, pipette.com or a readable distributor) and the Anker banks (anker.com) would reach 77.4%; adding shop.luxonis.com for the OAK-FFC 4P, 79.8%; and shokz.com for the headset, 81.7%, past the target (section 1).
12. Which HDMI connector does the DM-ADTTR-019 take (full size, mini or micro), and does the A110A ship with a USB-C to C cable? The 019 store page names neither; anker.com is refused. (Out of scope for rev 2.)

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

## 17. Cycle 3 (rev 2): the B-44 package, evidence reads and rule conformance

Item hifi-rev2 (backlog B-44, cycles/c003/plan.json), 2026-12-05. It applies the package researched in research/hifi-rev2-trades.md (voice95 + pip1 + nobal + M3) and data/hifi-rev2-options.yaml, whose facts were copied with their srcs and re-read where a host allowed it. Values that got worse were kept worse.

### What changed

| Change | Source | Effect |
|---|---|---|
| `ai.channels.voice.compliance` 0.74 → **0.95** (tag UNVERIFIED): the UI blocks advancing until the spoken confirmation is heard (0.95 is the scan rate on a BCMA ward where scanning was required but could be bypassed: 243 of 255 scannable doses, PMC7560167 Sec. 3.4; that a blocking spoken confirmation does at least as well is a judgement, FM-17; the record calls it the upper end) | `data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`; conditional on FM-17 | R-AI-5 and R-AI-8 rise most. Sensitivity (research note, private runs): at 0.85, R-AI-5 is 0.816-0.819; at 0.74, 0.793 |
| One Sartorius **Picus 2 LH-747041** (5-120 µL) in host-commanded mode as the second connected tool; kinds `[pipette_volume]`, range [5, 120] from the record | `data/hifi-parts.yaml#sartorius-picus-2-lh-747041` (range: Sartorius 2024 US promotion PDF; interface: OEM page and FAQ; driver: raw GitHub, read with curl 2026-12-05) | +$1,170; covers WL-1 84.5 µL and WL-2 100 µL (section 2) |
| Entris II balance, its `connected_tools` entry and the Seeed USB-RS232 converter removed | records kept as evidence | -$1,943.90; `mass_g` has no tool |
| OAK-FFC 4P + 2x OV9282 + IMX378 AF over USB replace the OAK-D SR, Arducam B0371 IMX519, U6279 LAN kit and Cat6 cable (option M3) | `data/hifi-parts.yaml#luxonis-oak-ffc-4p`, `#luxonis-oak-ffc-ov9282`, `#luxonis-oak-ffc-imx378-af` (docs.luxonis.com read with curl 2026-12-05; prices are extracts, the IMX378 AF price ASSUMED) | -$16.55; head mass 380 → 358 g; power 38.2 → 36.2 W; R-SNS-1 20.2 → 16.8 px; camera 9 → 15 fps; CSI risk gone, USB bandwidth risk added (g2b) |
| `camera.min_focus_mm` 100, read on the kept camera's primary page (the OAK-FFC-IMX378 product page's catalog entry, "Focus: Auto-Focus: 10cm - ∞", fixer; the platform focus-type page: Auto-Focus "10 cm to infinity") | `#luxonis-oak-ffc-imx378-af.camera_min_focus_mm` | R-SNS-2 evidence 0.75 → 1.00 |
| `camera.exposure_ms` 4 re-derived from the IMX378 libcamera tuning file (gain 8.0x at 500 lx, 4.1x at 1,000 lx, 13.2x at 300 lx) | raw.githubusercontent.com, read with curl 2026-12-05 | value unchanged; R-SNS-3 0.14 |
| `latency.fast.transfer` 100.4 → 123.4 ms (Luxonis docs row scaled by pixels, UNVERIFIED); capture and vote 111.1 → 66.7 ms (15 fps); `latency.vlm.transfer` 130.2 → 146.0 ms | https://docs.luxonis.com/software/depthai/optimizing.md (read) | R-AI-1 479 → 413 ms; R-AI-2 1,184 → 1,155 ms |
| `ai.channels.step.delay_s` 20.4 s declared (choice between 20.4 s and 22.4 s; the same record and recordings as the recall) | `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s` | the run's `step_delay_src` is now "design ai.channels.step.delay_s (data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s)"; value unchanged |
| `ai.policy.label_matcher: exact` and `value_parser: fit` declared (below) | bench/LOOKALIKE.md | no simulator effect until B-29 (a) |
| P10: `connected_tools[0].ref_id` norbar-nortronic → **norbar-nortronic-43536** | cycles/c003/rule-review/P10.md | none |
| P11(c): seven `derived:` srcs re-cited so each names its inputs (`display.fov_h_deg`, `fov_diag_deg`, `virtual_image_m`, `latency.fast.render`, `latency.vlm.render`, `mass.head.optical_engines`, `mass.head.near_focus_lenses`), values unchanged | data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.{fov_h_deg, virtual_image_m, refresh_hz, mass_g}, data/hifi-parts.yaml#lensabl-sv-pc-ar-pair and #lensabl-sv-cr39-ar-pair, params:display.fov_h_deg and params:display.fov_v_deg | heads off the STRICT_DERIVED flip on these leaves |
| Old-simulator notes rewritten: step recall no longer "credits earlier" (the delay is applied); `fp_per_min` is no longer "rewarded" (nested generator); the NorTronic no longer "credits all torques" (AM-1's 150 is a camera read) | `assistant/sim/perception.py` (step_delay, tool_ranges, tool_reads, spurious-step generator), read 2026-12-05 | notes only (sections 2 and 12) |
| Goggle Z87 marking: not readable on any maker page; the record's z87 src now says "search extracts, not a read page" and names every refusing host; `z87_marking` added | `data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87`, `.z87_marking` (UNVERIFIED) | R-SAF-1 evidence stays 0.50 |
| Every BOM line of $100 or more below grade 1.0 names its refusing host, tool and error | `data/hifi-parts.yaml` price_srcs (section 1 table) | R-BUD-1 evidence 0.68 → 0.69 (BOM grade) |
| FM-1 rewritten to the Rx-lens-carrier method (section 8) | research/eye-protection-integration.md §F4; `data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.rx_lens_carrier_hm_devices`, `.rx_lens_carrier_hv_devices` | test cost to B-67 / B-49 |

Left as they were: `ask_min_severity` and `cue_min_severity` stay ASSUMED (no source gives a threshold, FM-17); the driver-board proxy line ($701, B-53); the bom.csv columns. Rev 1.1's ASSUMED `world_camera_and_lan_adapter` 15 g is replaced by `mass.head.ffc_camera_modules` 12 g (derived from the docs catalog's 4 g per module, UNVERIFIED; cycle-3 fixer) and the ASSUMED `mass.head.ffc_cables` 12 g (no cable mass published; FM-2); the worker's draft had one ASSUMED 24 g leaf for both.

### Label matcher and value parser (B-57(9) form, for B-29 (a))

- `label_matcher: exact`. On the silent-confirm bench (bench/LOOKALIKE.md), exact silently confirms no one-edit lookalike (0.0%, upper CI ≤ 0.1%) but rejects the right label in 16.5% of one-edit frames, driven by the two-character codes S1 / S2; lev1 silently confirms 94.9%; aware guards only the step's listed lookalike. Exact is chosen because a silent confirm is worse than a false alarm in this work, and it is what `assistant/engine.py` does today, so the simulated wrong_object recall stays valid. The cost is false alarms on two-character tube codes; the 2D code (`ai.channels.barcode`) carries those reads where present.
- `value_parser: fit`. Strict needs the decimal position, but the pipette counter draws no "." (a separator bar and stacked digits), so strict without a separator detector reads 084.5 as 845 and false-alarms on every correct volume. Fit (digits only, decimal re-inserted) has no silent confirm except the counter-digit collisions 422 / 42.2 and 84.5 / 8.45 (structural) and 100 / 10 (on 7 of 12 pipette model pairs).
- **Value kinds the tool channel reads in rev 2:** `torque_ftlb` (NorTronic, 14.75-147.5 lbf·ft) and `pipette_volume` (Picus 2 in commanded mode, 5-120 µL). The parser does not affect tool reads.
- **How a camera-read pipette volume's model or separator is read:** it is not. Rev 2 has no separator detector and no model identification (no colour-code or label read of the pipette model), so under fit the wrong 42.2 µL on WL-1 mm_water is invisible to the text channel (a structural silent confirm the bench measured at 100%), while 1,056 / 528 does not collide. The Picus takes the 84.5 / 8.45 and 100 / 10 steps off the camera. A separator detector or model read is a followup.
- Nothing in the simulator reads either key until B-29 (a) lands.

### P11(b) check (R-SNS-5 under the predicate)

Run from `arglasses/` with `PYTHONPATH=.` (scratch script, not in the repo):

```python
import csv, yaml; from calc.params import load_params, Params; from assistant.sim.perception import tool_ranges; from assistant.procedure import load_all
p = load_params("hifi"); recs = {r["id"]: r for r in yaml.safe_load(open("data/hifi-parts.yaml"))}
priced = {r["ref_id"] for r in csv.DictReader(open("designs/hifi/bom.csv")) if float(r["qty"]) * float(r["unit_usd"]) > 0}
vals = [(s.value["kind"], float(s.value["expected"])) for pr in load_all() for s in pr.steps if s.value and isinstance(s.value.get("expected"), (int, float))]
ok = []
for t in p.raw["connected_tools"]:
    src = t["kinds"]["src"]; rid = src.split("#")[1].split(".")[0]; li = (recs.get(rid) or {}).get("specs", {}).get("live_interface") or {}
    cover = [k for k in t["kinds"]["v"] for r in tool_ranges(Params("hifi", {"connected_tools": [t]}, {})).get(k, []) if r["range"] and any(kk == k and r["range"][0] <= e <= r["range"][1] for kk, e in vals)]
    if src.startswith("data/hifi-parts.yaml#") and rid in priced and li.get("v") and li.get("src") and cover: ok.append((t["ref_id"], rid, cover))
print("R-SNS-5 under P11(b):", len(ok), ok)
```

Output on the working tree and on the private HEAD copy with the four rev 2 files: `R-SNS-5 under P11(b): 2`, for `norbar-nortronic-43536` (`torque_ftlb`: AM-1 40, AM-3 18) and `sartorius-picus-2-lh-747041` (`pipette_volume`: 84.5 and 100). The working tree's own P11(b) code in `calc/metrics.py` (another item's change) also counts 2.

### Before / after

Private runs, 100 runs, seed 7, `--tier hifi`, on `git archive` copies with only this item's four files overlaid ("after") or the rev 1.1 files from ee48086 ("before"). No hard fail in any.

**On the current HEAD scorer (81aafc4, 2026-12-05; it carries 366204e's and later grading changes: P2(b) ladder cap, P11(a)-(c), P10, P5, the requirements audit). Re-run by the cycle-3 fixer with the fixed files.**

| | Before (rev 1.1) | After (rev 2, fixed) |
|---|---:|---:|
| Score | 58.5 | **60.8** |
| Claimed | 89.2 | **91.6** |
| Evidence | 49.1% (10/79 sourced) | 51.2% (12/83 sourced) |
| BOM | $9,414 | $8,624 (landed est. $9,273.28 with tax at 0.0753, scorecard derivation) |
| BOM grade (R-BUD-1 evidence) | 0.68 | 0.69 |

| Req | Target | Value: before / after | Credit: before / after | Evidence: before / after | Why it moved |
|---|---|---|---|---|---|
| R-BUD-1 (hard) | <= 10000 | 9,414 / 8,624 | 1.00 / 1.00 | 0.68 / 0.69 | balance and converter out, Picus in, OAK-FFC set; read dollars 36.0% → 39.0% of a smaller total |
| R-SNS-1 | >= 16 | 20.2 / 16.8 | 1.00 / 1.00 | 1.00 / 1.00 | IMX378 4056 px / 69° (honest fall, still a pass) |
| R-SNS-2 | == yes | yes / yes | 1.00 / 1.00 | 0.75 / 1.00 | min focus 100 mm read on the Luxonis module catalog entry and the focus-type page |
| R-SNS-3 | <= 0.2 | 0.14 / 0.14 | 1.00 / 1.00 | 0.83 / 0.83 | |
| R-SNS-5 | >= 2 | 2 / 2 | 1.00 / 1.00 | 0.50 / 0.50 | P11(b): 2 counted, each graded min(kinds, range, live_interface) = 0.5 |
| R-SAF-1 (hard) | == yes | yes / yes | 1.00 / 1.00 | 0.50 / 0.50 | marking still not read (hosts named) |
| R-WER-1 | <= 200 | 380 / 358 | 0.10 / 0.21 | 0.31 / 0.33 | OAK-FFC 4P 41 g + 12 g modules (catalog) + 12 g cables (ASSUMED) against 72 g + 15 g |
| R-WER-2 | >= 3 | 2.22 / 2.34 | 0.61 / 0.67 | 0.32 / 0.42 | 36.2 W, the OAK-FFC draw read on the docs |
| R-AI-1 | <= 250 | 479 / 413 | 0.70 / 0.78 | 0.46 / 0.46 | 15 fps capture and vote; USB transfer 123.4 ms |
| R-AI-2 | <= 1500 | 1,184 / 1,155 | 1.00 / 1.00 | 0.58 / 0.58 | |
| R-AI-4 | >= 0.9 | 0.845 / 0.868 | 0.86 / 0.92 | 0.36 / 0.37 | voice 0.95 and the Picus |
| R-AI-5 | >= 0.85 | 0.773 / 0.831 | 0.83 / 0.96 | 0.36 / 0.37 | as R-AI-4 |
| R-AI-6 | <= 1 | 0.61 / 0.63 | 1.00 / 1.00 | 0.36 / 0.37 | single-seed noise |
| R-AI-7 | <= 5 | 3.61 / 3.67 | 1.00 / 1.00 | 0.36 / 0.37 | single-seed noise |
| R-AI-8 | >= 0.9 | 0.796 / 0.851 | 0.74 / 0.88 | 0.36 / 0.37 | as R-AI-4 |

Every other row is unchanged (R-DSP-1 to -7, R-SNS-4, R-AI-3, R-WER-3, R-SAF-2 to -4). The sim run reports `step_delay_src` "design ai.channels.step.delay_s (data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s)".

**On the cycle-3 base scorer (ee48086).** The worker's run: before 59.4 / 89.2 / 50.6% (15/79 sourced), after 61.9 / 91.6 / 53.0% (18/82); the fixer's rerun of the fixed files gives 61.9 / 91.6 / 53.0% (18/83), with R-WER-1 evidence 0.35 (the worker's 0.33: the module masses now cite the docs catalog). The research note expected +1.6 score / +2.9 claimed on the rev 1.1 tree (61.2 / 92.3); the gain here is +2.5 / +2.4 on ee48086 and +2.3 / +2.4 on 81aafc4. The claimed gain is smaller mainly because R-AI-1 is 413 ms here, not the note's 323 ms (section 12, catch 18).

**Acceptance (1): score ≥ 61.0 and claimed ≥ 91.5.** Claimed 91.6 is met on both scorers. The score is met on ee48086 (61.9) and misses by 0.2 on the current HEAD (60.8). The shortfall comes from the later scorer changes, which lower before and after alike (before 59.4 → 58.5), not from this design. Every row of the after design that differs between the two scorers:

| Row (after) | ee48086 | 81aafc4 | Cause |
|---|---:|---:|---|
| R-AI-4 to R-AI-8 (evidence) | 0.43 | 0.37 | sim-input grades: latency leaves capped at 0.75 (P2(b)) and P11(a) exact read sets |
| R-AI-2 (evidence, weight 3) | 0.67 | 0.58 | latency leaves capped at 0.75 (P2(b)) |
| R-AI-1 (evidence) | 0.50 | 0.46 | latency leaves capped at 0.75 (P2(b)) |
| R-SNS-5 (evidence) | 0.67 | 0.50 | the P11(b) code grades each counted tool at min(kinds, range, live_interface); both kinds tags stay UNVERIFIED (0.5), as the plan requires |
| R-WER-2 (evidence) | 0.50 | 0.42 | power leaves capped at 0.75 (P2(b)) |
| R-WER-1 (evidence) | 0.35 | 0.33 | mass leaves capped at 0.75 (P2(b)) |
| R-DSP-2 (evidence) | 0.62 | 0.75 | raised by the later grading changes (offsets part of the drop) |
| R-DSP-6 (target) | <= 0.6 | <= 0.548 | requirements audit tightened the HiFi target; value 0.0505 and credit 1.00 unchanged |

Under the current P11(c) every `derived:` leaf of this design names its inputs and grades 0.5; no leaf grades 0 except the ASSUMED ones. The integrator's rerun into `eval/` is authoritative.

### Refusals met in this item

All on 2026-12-05 unless marked: pipette.com, shop.sartorius.com, shop.luxonis.com, www.anker.com, www.lensabl.com, shokz.com, protorquetools.com, team.ucdavis.edu, sps.honeywell.com, safety.honeywell.com, us.pipglobal.com, www.uline.com and www.motion.com refused curl through the session proxy (CONNECT 403), and so did (fixer) checkout.luxonis.com, store.roboflow.com, www.newegg.com, automation.honeywell.com and ca.pipglobal.com; www.sartorius.com (allowed) answered curl with an Akamai 403 "Access Denied", but WebFetch reads it (the Picus 2 and OEM pages, re-read by the fixer; no price shown; the pipetting catalogue PDF exceeds WebFetch's 10 MB limit, per the sources reviewer); www.norbar.com (allowed) answered curl with a Cloudflare 403 "Attention Required!" and WebFetch with 403; WebFetch gave ENOTFOUND for shop.sartorius.com, shop.luxonis.com, sps.honeywell.com and www.pipglobal.com (cycle-3 scout). Read with curl: docs.luxonis.com (seven pages, plus the page HTML of three product pages for the catalog weights, sizes and box contents), raw.githubusercontent.com (the IMX378 tuning file, the Picus driver and, fixer, the OAK-FFC 4P hardware README).

### Cycle-3 fixer changes (red-team findings)

| Finding (lens) | Change | Effect |
|---|---|---|
| FFC module masses are published in the docs catalog (sources) | `#luxonis-oak-ffc-imx378-af.mass_g` and `#luxonis-oak-ffc-ov9282.mass_g` 4 g (UNVERIFIED: maybe a catalog default), sizes 25 x 24 mm, 15 cm FFC cable in each box; the ASSUMED 24 g leaf split into `ffc_camera_modules` 12 g (derived) and `ffc_cables` 12 g (ASSUMED) | head mass unchanged at 358 g; R-WER-1 evidence 0.31 → 0.33 on 81aafc4 |
| OAK-FFC 4P external power left out, though Luxonis "always recommend[s]" it for this board (engineering) | 5 V lead from the DFR0884's second USB-A output, made from the second Seeed cable (cut) and a spare 5.5 x 2.5 mm Jameco plug (oak-hardware README read); DFR0884 load 9.2 W of 15 W; third cable under the goggle seal | BOM total unchanged; FM-1, FM-8 and build step 5 updated |
| Picus port is Micro-USB, not USB-C (engineering, integrity) | the second Seeed C-to-A cable is no longer the Picus fallback; the Micro-USB cable is named as unpriced | none |
| Picus live interface joined two modes; wire unit not shown for the 120 µL model (engineering, integrity, sources) | `live_interface` rewritten (semi-automated per Sartorius; the open driver's Protocol mode auto-confirms); `driver_volume_rounding`, `open_driver`, `command_timeout_s` caveats; order conditions (4) unit and (5) semi-automated command; FM-12 gravimetric check of a commanded 84.5 µL; the host never auto-confirms the prompt | none (tags stay UNVERIFIED) |
| IMX378 AF not at the high of its conflicts; stock conflicting (sources) | Newegg $117.99 as the high (+$33.00); availability unknown, order sources named | conflicts-high $9,516.46 → $9,609.46 with the Anker row |
| Anker 'Save $30.00' tag (sources, unverifiable) | $259.99 implied regular price carried as a high (+$60.00 for two) | margin $390.54; driver-board ceiling $1,091.54 |
| Landed estimate not stated (integrity) | section 1: nominal $9,273.28; conflicts high $10,333.05, over the cap, so the P10 §8 order-day gate applies | unscored |
| FM-1 omitted the ±5.0 D test lenses and the goggle per impact (sources) | both added to section 8 and FM-1 | test cost to B-67 |
| www.sartorius.com is readable with WebFetch (sources) | refusal text corrected; Picus page and OEM page re-read 2026-12-05 | none |
| Voice compliance untagged and over-stated (sources, integrity, engineering) | tag UNVERIFIED; wording: a bypassable required scan on a ward, the record's 'upper end' and van der Veen 2018; a non-voice fallback input where ASR fails, counted as non-compliance | grade unchanged (the record caps it at 0.5) |
| Latency definition, 2.5 Gbps typical downlink (sources, integrity) | transfer src quotes the page's definition; the downlink sentence added to the bandwidth spec, `camera.fps` and `latency.fast.transfer` notes and catch 6 | none |
| AF vibration, board config and camera-IMU calibration, 15 fps tracking (engineering) | catch 21; build step 4; FM-3 and FM-5 at 15 fps, with the OV9282 640 x 400 binned mode as an option | none |
| Smaller items (all lenses) | 102 → 89 px whole-frame threshold; WL-4 weighings 2.62 g / 10.7 g; OV9282 row in the $100 table; Picus `mass_g` is the 1,000 µL model's (moved to `mass_g_1000ul_model`); module-specific min-focus quote; two more refusing goggle hosts; the near-focus lens src states that densities and geometry are not sourced inputs | none |

### Remainders (out of scope for this item)

- the OCR detector input size;
- an LCD or seven-segment recogniser;
- the 1080p60 / ROI mode latency;
- the bank USB-C cables;
- the DM-ADTTR-019 HDMI connector;
- the 15 W Orin NX mode (FM-20);
- the late warp (done in rev 2.1: sections 6 and 18);
- a connected pH meter (B-65);
- registration software (cycle 4);
- anything under build/, assistant/, calc/ or eval/;
- the FM-1 lab quote and test (B-67, B-49).

## 18. Cycle 4 (rev 2.1): late-warp registration, safety text, IMX378 price, OCR mapping, Plan O

Item hifi-rev2-1 (cycles/c004/plan.json). The new numbers live in `data/hifi-rev2-1.yaml`; the registration budget is section 6.

### What changed

| Leaf or text | Was | Now | Source | Effect |
|---|---|---|---|---|
| `tracking.motion_to_photon_ms` | 46.7 (IMU 5 + a 16.7 ms render frame + 8.3 half scan-out + 16.7 buffered frame, no warp) | **33.3**: 5 ms IMU period + 3.33 ms warp lead + 8.33 ms half scan-out + 16.67 ms buffered frame; **tagged ASSUMED by the cycle-4 fixer** (the buffered frame and the J4012 meeting the warp lead, P15(e)) | `data/hifi-rev2-1.yaml#hifi-rev2-1-registration-budget.motion_to_photon_ms_late_warp`; Monado fake-pacer lead `#hifi-rev2-1-monado-frame-pacing.warp_lead_ms_60hz`; one frame ASSUMED (`#hifi-rev2-1-display-chain-buffering.one_frame_buffer_kept`) | R-DSP-7 lag term; MTP and residual grade 0.5 → 0 |
| `tracking.prediction_residual` | 0.31 (constant rate, 46.7 ms) | **0.144** (constant acceleration): 0.0519 x (33.33 / 20)^2, the residual ratio growing with t^2 because the predictor leaves the t^3 term while the unpredicted error grows with t | `#hifi-rev2-1-registration-budget.prediction_residual_constant_accel_33ms` from `data/hifi-parts.yaml#lavalle-2014-head-prediction` (UNVERIFIED) | R-DSP-7 lag term |
| `tracking.pose_err_deg` | 0.20 | **0.210**, worst case over 0-100 mm off the tag plane and 0-100 mm lateral of the tag centre (the worker's 0.205 had the off-plane lever only; the cycle-4 fixer added the lateral lever) | `#hifi-rev2-1-registration-budget.pose_err_deg_worst_working_volume`; TopoTag Tables 3-4 via `data/hifi-parts.yaml#topotag-apriltag-pose-benchmark` | R-DSP-7 pose term |
| `latency.fast.ocr` | 130 | 130, mapping now stated (scale 1.0); **tagged ASSUMED by the cycle-4 fixer** (no source pairs the slower GPU with the smaller crop, P15(e)) | `#hifi-rev2-1-ocr-orin-mapping` | R-AI-1 413 ms unchanged; its evidence falls (ASSUMED summand) |
| IMX378 AF price | ASSUMED (grade 0) | $79.99, UNVERIFIED search extract of the Luxonis shop (grade 0.5); Newegg $117.99 stays the high | `data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af.price_usd` | no BOM line grades 0; R-BUD-1 evidence 0.69 → 0.70 |
| `display.fov_diag_deg` src | named `calc/metrics.py` | names "the fov_diag rule of the R-DSP-1 scorer" (P15(d): code is not an input) | | none |
| Section 8 / FM-1 | | **GOGGLE-MARK** defined as FM-1's marking step, recorded only by the user in `build/hifi/safety/wear-gate.yaml`; it can only lower `safety.z87`; the `safety.z87` src chain carries no MEASURED, measurements/ or build/ token (P12) | CYCLE.md Rule 5; calc/weargate.py REQUIRED | wear gate unchanged (closed: no file) |
| Section 11 labels | | every row "FM-n"; retention row is FM-15 (`safety.retained`) | | |
| Section 8 / FM-1 wording (cycle-4 fixer) | | GOGGLE-MARK's downward path in P12's words: a non-pass read, a missing Z87+ mark or another product goes to STATE.md and the next plan's designer item sets `safety.z87.v` false or replaces the protector line | `cycles/c004/rule-review/P12.md` (Downward only) | none |
| Section 10 / 11 | | build step 4 late warp, step 6 MTP with warp on/off and per predictor, step 9 GOGGLE-MARK; FM-3 at 0 / 50 / 100 mm; FM-5 warp on/off. Cycle-4 fixer: step 4 predicts to each row's photon time (offset 16.7 ms, ROLLING compensation), a custom predictor, vblank lock and a priority GPU queue; FM-3 adds lateral points (pass ≤ 0.210°); FM-5 runs under the FM-20 load and logs offset, duty, IMU transport and missed vsyncs (pass MTP ≤ 33.2 ms, residual ≤ 0.143) | | |
| Section 14 Q1 | one line | eight exact questions for the driver-board quote (worker); the cycle-4 fixer added emission duty to item 3 and a ninth item, the 120 Hz drive mode | DMGTX datasheet §3.6 '120Hz Drive' column | |

### R-DSP-7

0.504° (credit 0.80) → **0.301°** (credit 0.9993), 0.001° over the target (the worker's draft: 0.297°, a pass by 0.003°, before the cycle-4 fixer added the lateral pose lever). Its evidence falls from 0.50 to 0.25: MTP carries two ASSUMED terms and the residual names it. Section 6 lists what moves it: one more buffered frame (0.554°), a constant-rate predictor, which is Monado's stock one (0.344°), Monado's default 4.0 ms prediction offset (0.49-0.69°), a free-running pacer or a global-emission panel (0.386°), Monado's real pacer at its 6.0 ms upper lead (0.321°); and what brings it under: overlays within 50 mm of a tag centre (0.298°), a line-buffered board (0.265°). The DRYRUN in `build/hifi/registration/out/` is quoted in section 6 as a cross-check only; no leaf cites it. FM-3 and FM-5 replace the budget.

### OCR mapping (R-AI-1)

No PP-OCR timing on an Orin-class Jetson is published on a readable host. The design keeps the A100 full-image 130 ms as the time of one label crop on the Orin NX (scale 1.0): the Orin NX is slower (YOLO26s 6.41 ms on the J4012 against 2.5 ms on a T4, x2.564) and a crop is far smaller than a full image; no source pairs the two, so the scale is ASSUMED (cycle-4 fixer, P15(e)) and the leaf grades 0. The T4 module rows below are not adopted: they are inference only, without pre- and post-processing, and their detection time is per benchmark image, not per label crop. Credits below are the scorer's linear rule between target 250 and zero 1000 (it gives 0.78 at 413).

| OCR basis | OCR ms | R-AI-1 ms | Credit |
|---|---:|---:|---:|
| Design: A100 full image, scale 1.0 | 130 | **413** | 0.78 |
| T4, one detection per benchmark image (PaddleOCR 3.0 test set of full images, input size not stated) + one text-line recognition, high-performance mode, x2.564 (inference only) | 20.05 | 303 | 0.93 |
| The same in FP32, x2.564 (inference only) | 41.28 | 324 | 0.90 |
| A100 full image x2.564 (lower bound for a full image) | 333 | 616 | 0.51 |
| NVIDIA forum report, 8 camera streams on one Orin NX dropping from about 200 FPS aggregate to 8 FPS per camera with PaddleOCR: about 9-11 ms of added GPU time per frame in aggregate (search extract, UNVERIFIED; multi-stream throughput, not a single-crop latency; the worker's '75-85 ms per frame' misread it) | about 9-11 | about 292-294 | 0.94 |

Sources: `data/hifi-rev2-1.yaml#hifi-rev2-1-ocr-orin-mapping`, `#hifi-rev2-1-paddleocr-t4-module-latency` (PaddleOCR docs, T4, TensorRT 8.6.1.6), `#hifi-rev2-1-yolo26-t4-latency` (Ultralytics docs macro), `data/procedural-error-detection-ai.yaml#yolo26-orin-nx.latency_ms`, `#pp-ocrv6.s_per_image_a100_tiny`. R-AI-1 before / after: 413 / 413 ms (credit 0.78); its evidence falls with the ASSUMED scale (before / after in the table below). FM-10 times detection plus one 3x48x320 recognition crop with TensorRT FP16 on the J4012.

### Before / after

Private runs by the cycle-4 fixer, `--tier hifi --runs 100 --seed 7`, on `git archive HEAD arglasses` copies of HEAD b379848 (the scorer and simulator as of the fixer pass; the worker's runs were on 1eccb8a, whose scorer gave 60.8 / 91.6 → 61.7 / 92.9 and has since changed). "Rev 2" overlays the rev 2 files (d6d261f); "rev 2 labelled" is the same with P15(e)'s labels applied to what rev 2 already assumed without the word (the buffered frame in `tracking.motion_to_photon_ms`, the scale 1.0 in `latency.fast.ocr`), the like-for-like base; "worker draft" overlays the worker's five files; "rev 2.1" is this item as fixed.

| | Rev 2 | Rev 2 labelled | Worker draft | **Rev 2.1 (fixed)** |
|---|---:|---:|---:|---:|
| Score | 58.8 | 58.0 | 59.6 | **58.1** |
| Claimed | 87.7 | 87.7 | 89.0 | **89.0** |
| Evidence | 49.2% (8/56 sourced) | 48.1% | 49.2% | **47.2%** (8/56) |
| BOM | $8,624 | $8,624 | $8,619 | $8,619 |

| Req | Value: rev 2 / labelled / worker / **2.1** | Credit | Evidence | Why |
|---|---|---|---|---|
| R-DSP-7 | 0.504 / 0.504 / 0.297 / **0.301** | 0.80 / 0.80 / 1.00 / 1.00 (0.9993) | 0.50 / 0.38 / 0.50 / **0.25** | rss(pose 0.2 → 0.21, calib 0.16, lag 30 dps x 46.7 → 33.3 ms x 0.31 → 0.144); MTP ASSUMED (buffered frame, warp lead) and the residual named on it, grade 0 |
| R-AI-1 | 413 / 413 / 413 / **413** | 0.78 | 0.48 / 0.33 / 0.48 / **0.33** | `latency.fast.ocr` ASSUMED (scale 1.0) |
| R-BUD-1 (hard) | 8,624 / 8,624 / 8,619 / **8,619** | 1.00 | 0.69 / 0.69 / 0.70 / **0.70** | IMX378 ASSUMED → extract; landed $9,273.28 → $9,267.90 |
| R-WER-2 | 2.34 (all four) | 0.67 | 0.39 | unchanged |

R-AI-2 1,155, R-WER-1 358, R-SNS-1 16.8 and every other HiFi row are unchanged. Against the like-for-like base the item gives +0.1 score and +1.3 claimed; against rev 2 as committed, -0.7 score, because labelling the two assumptions lowers evidence more than R-DSP-7's credit gain adds. The plan's expected +0.6 to +0.83 score is not reached: the per-layout pose offset it foresaw is taken (0.210), and the two ASSUMED labels it did not foresee cost R-DSP-7 and R-AI-1 evidence. The HiFi weighted gap of R-DSP-7 is 4.0 (rev 2), 3.0 (worker draft) and 4.5 (rev 2.1; 4.6 for rev 2 labelled).

### Budget and build trigger

- **Nominal** $8,618.90 (was $8,623.90); margin $1,381.10. **Conflicts high** $9,609.46 (unchanged: the IMX378 high was already Newegg's $117.99). Landed estimate $9,267.90 (tax $649.00 at 0.0753); with conflicts high $10,333.05, over the cap, so the P10 §8 order-day gate stays.
- **CYCLE.md Build readiness (a):** `calc.sources` reports no error on `bom.csv`: holds. No BOM line grades 0: **now holds** (the IMX378 line was the last grade-0 line). No placeholder line: **fails**, BOM line 2 (bom.csv row 3): item text contains `QUOTE` and ref_id `displaymodule-dmgtx-binocular-driver-proxy` contains `proxy`.
- **(b):** the order sheet (section 1a) names a seller for every line (DisplayModule for line 2, price a proxy): holds. Worst case $9,609.46 ≤ $10,000: holds.
- **Not triggered.** The driver-board quote (section 14 Q1) is the only blocker. Plan O below would clear it.

### Plan O (orderable without a quote): recommendation, not adopted

**Chain.** The DisplayModule DM-ARM-101-K binocular development kit (two ARM-101 LCoS waveguide engines and one driver board, $2,699, store JSON) fed by the DM-ADTTR-019 already in the BOM (J4012 HDMI to USB-C DP Alt Mode; the kit FAQ says any USB-C host with DP Alt Mode 'should be able to drive' it and that it is 'designed to be plug-and-play', vendor wording that the integrity lens noted is softer than 'drives it'; check it on the J4012 and DM-ADTTR-019 before ordering, risk 4). It replaces the two DMGTX0068WUNA ($899 each) and the quote-only board ($701 proxy). Facts: `data/optics-components-diy.yaml#displaymodule-arm-101`, `data/hifi-rev2-1.yaml#hifi-rev2-1-arm-101-datasheet`.

**BOM.** +$200: nominal $8,818.90, conflicts high (worst case) $9,809.46 ≤ $10,000; landed $9,482.96 ($10,548.11 with conflicts high, over the cap as now).

**Snapshot.** A scratch copy of the "after" tree with fallback params: display 1280 x 720; FOV 26.16 x 14.71° x 0.971 spectacle magnification = 25.4 x 14.3°, diagonal 28.9°; luminance 800 x 0.9805 = 784 nit; T 0.85 x 0.9805^2 x 0.92 = 0.752; dimmed 0.85 x 0.9805^2 x 0.18 = 0.147; image at 3 m (datasheet p.2 table, 'Virtual screen 55 inch@ 3M'; `data/hifi-rev2-1.yaml#hifi-rev2-1-arm-101-datasheet.virtual_image_m`; the worker's draft had optical infinity, 0.515 m, corrected by the cycle-4 fixer) through the -2.00 D lens at 15 mm, 1/(2.00 + 0.333) + 0.015 = 0.444 m; engines 2 x 10.9 g; kit board 20 g (ASSUMED, as now); display chain 2 x 0.86 W (800 nit, interpolated on the datasheet's 0.83 W at 740 and 0.95 W at 980) + 2.0 W kit-board proxy + 2.5 W DM-ADTTR-019 proxy = 6.2 W. Tracking leaves unchanged (60 Hz as the DMGTX). A second copy, Plan O colour-sequential, also sets MTP 41.7 ms and residual 0.226 (the section 6 global-emission row; risk 2). Both runs on HEAD b379848, 100 runs, seed 7. `calc.sources`: 0 errors on the scratch copy.

| Req | Rev 2.1 | Plan O (rolling, as the DMGTX) | Plan O (colour-sequential) | Credit: 2.1 / O / O colour-seq. |
|---|---:|---:|---:|---|
| R-DSP-1 diagonal FOV (≥ 45, zero 25) | 47.6 | **28.9** | **28.9** | 1.00 / **0.20** / **0.20** |
| R-DSP-2 ppd (≥ 35) | 46.5 | 50.4 | 50.4 | 1.00 / 1.00 / 1.00 |
| R-DSP-3 lab CR (≥ 2) | 4.88 | 5.17 | 5.17 | 1.00 / 1.00 / 1.00 |
| R-DSP-4 ramp CR (≥ 1.4) | 1.62 | 1.67 | 1.67 | 1.00 / 1.00 / 1.00 |
| R-DSP-5 transmittance (≥ 0.70) | 0.708 | 0.752 | 0.752 | 1.00 / 1.00 / 1.00 |
| R-DSP-6 focus mismatch (≤ 0.548 D) | 0.0505 | 0.03 | 0.03 | 1.00 / 1.00 / 1.00 |
| R-DSP-7 registration (≤ 0.3) | 0.301 | 0.301 | **0.387** (0.386 unrounded) | 1.00 / 1.00 / **0.91** |
| R-WER-1 head mass (≤ 200) | 358 | 330 | 330 | 0.21 / 0.35 / 0.35 |
| R-WER-2 runtime (≥ 3 h) | 2.34 | 2.34 | 2.34 | 0.67 / 0.67 / 0.67 |
| R-BUD-1 | 8,619 | 8,819 | 8,819 | 1.00 (evidence 0.70 / 0.74 / 0.74) |
| **Total** | **58.1 / 89.0 / 47.2%** | **56.2 / 85.5 / 47.2%** | **55.9 / 84.9 / 47.2%** | score / claimed / evidence |

R-DSP-6 moves 0.0505 → 0.03 D (pass; the worker's draft had 0.28 D from the infinity reading). R-DSP-1 becomes the largest HiFi gap (5.3). The colour-sequential column is the more likely one (risk 2), so Plan O costs about -2.2 score and -4.1 claimed (-1.9 and -3.5 if the engine emitted like a rolling panel).

**Build trigger under Plan O.** (a) holds: no `QUOTE` or `proxy` line, no grade-0 line, no source error. (b) holds: DisplayModule named, worst case $9,809.46. Plan O is the only path found to a HiFi build trigger without a quote, at about -2.2 score and -4.1 claimed (colour-sequential case).

**Risks that the snapshot does not score.**

1. **Fit:** the sheet asks for at most 18 mm from eye to LOE (`#hifi-rev2-1-arm-101-datasheet.eye_to_loe_max_mm`); the design's -2.00 D eye-side lens sits at 15 mm, which leaves about 3 mm for a 2 mm lens and its mount. Without the eye-side lens the image stays at 3 m and R-DSP-6 is |1/3 - 1/0.45| = 1.89 D, a fail.
2. **Emission timing (scored in the colour-sequential column):** the datasheet's block diagram shows one OVP2200 LCoS panel per eye lit by RGB LEDs on the OVP921's 'RGB PWM' channels (`data/hifi-rev2-1.yaml#hifi-rev2-1-arm-101-datasheet.illumination`, UNVERIFIED reading of the diagram): colour-sequential emission of a whole buffered frame, not a rolling scan, so Monado's ROLLING scan-out compensation does not apply and the section 6 global-emission row (0.386°, credit 0.91) is the expected case until FM-5 measures. Colour break-up at 30 °/s is a further risk the metric does not see. OmniVision's OVP921 shows a frame buffer (search extract, UNVERIFIED), which matches the one buffered frame already in the budget.
3. **Brightness CONFLICT:** the page says 800 nit and the datasheet 500-1500 nit.
4. **Kit board unknowns:** the input mode (per-eye or mirrored, the same question as kill fact a6), mass and power are not published.

**Recommendation.** Keep rev 2.1 and send Q1 now. Switch to Plan O if any of these holds:

- the quote does not arrive by the order date;
- the quote prices the board above the $1,091.54 conflicts-high ceiling;
- the user prefers a build trigger now over R-DSP-1.

The switch is a user and planner decision. Before ordering, check the 18 mm fit on the printed frame.

### Other optional items

- **(c) J4012 15 W mode: not adopted.** R-WER-2 would reach 3.24 h (84.79 Wh / 26.2 W, `data/hifi-rev2-options.yaml#rev2-runtime-options.runtime_h_15w_m3`, ASSUMED through `power.conversion_eff`). The same mode puts R-AI-2's VLM path somewhere between about 1,118 and 1,687 ms (`#rev2-vlm-latency-per-power-mode` notes), a range that straddles 1,500 and rests on an ASSUMED linear TPC x MHz model. No source gives YOLO26 or PP-OCR throughput per Orin NX power mode, so R-AI-1 and R-AI-2 at 15 W cannot be reported from sources. FM-20 measures.
- **(d) `ai.policy.max_jump` / `well_evidence_frac`: not declared.** No source outside engine code or the CaptainCook4D replay corpus gives either value, and P16 item 7 bars both. LoFi declares them ASSUMED at the engine defaults (`designs/lofi/params.yaml`). The same here would add a grade-0 leaf with no change of value.
- **(e) Audio recogniser: cycle-5 follow-up.** The egress rule reads `audio.*` leaves that cite `data/software-platforms.yaml` records. No record gives an on-device ASR's latency or word error on the Orin NX; the llama.cpp and TensorRT Edge-LLM records only list speech models. An `audio.recogniser` leaf needs such a record first.

### Refusals and hosts

Read with curl in this item:

- gitlab.freedesktop.org (Monado);
- arxiv.org (ILLIXR 2004.04643v2, TopoTag 1908.01450);
- raw.githubusercontent.com (PaddleOCR module docs; the Ultralytics `yolo-det-perf.md` docs macro);
- docs.luxonis.com (Basalt VIO example, 200 Hz IMU);
- www.displaymodule.com (DM-ADTTR-019, DMGTX and ARM-101 datasheets, ARM-101 page FAQ).

The following were not reachable, so their facts are search extracts marked UNVERIFIED:

- shop.luxonis.com and new-store.luxonis.com (proxy-refused; the IMX378 price);
- www.framos.com (ENOTFOUND; ECX343E 120 Hz);
- www.ovt.com (not allowed; OVP921 frame buffer);
- forums.developer.nvidia.com (not allowed; PaddleOCR on Orin NX);
- www.arducam.com product pages (Cloudflare 403; B0414).

### Cycle-4 fixer changes (red-team findings)

Three lenses (sources, engineering, integrity) reviewed the worker's draft; the full table is in `cycles/c004/hifi-rev2-1.md`. Changes, all inside this item's five files:

- **Prediction target (sources 1, engineering 1).** Build step 4 now predicts each row to its photon time (present + 16.67 ms with ROLLING scan-out compensation, or 25 ms mid-frame without it), not to scan-out start; Monado's 4.0 ms default offset gives 0.49-0.69°. New specs `display_time_rule`, `scanout_compensation_span`, `present_to_photon_ms_this_chain` (ASSUMED) in `#hifi-rev2-1-monado-frame-pacing`.
- **Stock predictor (engineering 2).** Monado's predictor is constant angular velocity (`stock_pose_predictor`); the 0.144 residual needs a custom constant-acceleration predictor, and the stock one gives 0.344°.
- **Vblank lock, GPU contention, emission duty, IMU transport (engineering 3, 7, 8).** Stated in section 6 with their sensitivities (0.386°, 0.554°, duty in Q1 item 3, 0.308°); FM-5 runs under the FM-20 load and logs each.
- **Lateral pose lever (engineering 4).** `tracking.pose_err_deg` 0.205 → 0.210; R-DSP-7 0.297 → 0.301, a miss by 0.001°; FM-3 adds lateral points.
- **P15(e) labels (integrity 1-2, sources 7, engineering 6).** `tracking.motion_to_photon_ms`, `one_frame_buffer_kept` and `latency.fast.ocr` / `scale_used_in_design` are tagged ASSUMED; values unchanged. R-DSP-7 evidence 0.50 → 0.25, R-AI-1 0.48 → 0.33.
- **Named inputs (engineering 5, integrity 6).** Every derived spec in `#hifi-rev2-1-registration-budget` names its inputs; the only grade-0 specs in `data/hifi-rev2-1.yaml` are the six ASSUMED ones.
- **Before/after restated (integrity 3)** on HEAD b379848 with a labelled rev 2 base.
- **Plan O (sources 2-3, engineering 10, integrity 4).** Image at 3 m (0.444 m, R-DSP-6 0.03 D; 1.89 D without the lens); R-DSP-7 scored colour-sequential (0.387, credit 0.91); new specs `virtual_image_m`, `illumination`; kit input in the vendor's own softer words.
- **GOGGLE-MARK wording (integrity 5):** P12's Downward-only path (section 8, FM-1).
- **Sources wording (sources 4-6, 8; engineering 9).** The NVIDIA forum report is multi-stream throughput (about 9-11 ms per frame in aggregate), not 75-85 ms; the DMGTX datasheet §3.6 has '60Hz Drive' and '120Hz Drive' columns, so the ECX343E 120 Hz is UNVERIFIED (corroborated), not a CONFLICT, and Q1 item 9 asks for the mode; the 4P's 4-lane sockets are not named in the docs (silkscreen check at step 4); the PaddleOCR T4 detection times are per benchmark image, not per crop (keys renamed `ocr_image_det_plus_line_rec_ms_orin_est_hp` / `_fp32`).
- **R-SNS-1 at the image centre (engineering 11).** Catch 15: rectilinear geometry gives about 14.8 px at the centre against the scorer's 16.8 px average; the metric is an analyst item, not changed here.
- **Not applied:** the sources lens's Monado line renumbering (lines 36 and 37 are right as served on 2026-12-05).
