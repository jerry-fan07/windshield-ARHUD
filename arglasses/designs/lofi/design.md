# LoFi rev 1: Even G2 A glasses + Camera Module 3 over a LAN extender + Pi 5 belt node

Cycle 1, item `lofi-design-rev1`, 2026-12-04. Replaces the rev-0 placeholder. Numbers come from
`designs/lofi/params.yaml` (every leaf is `{v, src}`) and `designs/lofi/bom.csv`. New part records are in
`data/lofi-parts.yaml`. "Search extract" means a retailer or vendor host refused this sandbox, so the value was read
from a web-search extract of the cited page, not from the page itself.

Revised after the cycle-1 red team (same day): Arducam and Baseus re-priced (total $959.82 → **$988.57**), hot swap
dropped (its charger does not fit the budget), count and detail false-positive rates corrected, camera frame rate and
shutter cited to primary Raspberry Pi pages, protector mass relabelled ASSUMED, retainer mass sourced (head mass 132 →
144 g), Even's free development licences and the enterprise-firmware question (M27) added.

## 1. What it is and why

This is a glance-cue assistant you can order today for **$988.57** at the prices seen on 2026-12-04 (worst case over
the open price conflicts: $1,003.57, section 5). Its display can only show text and symbols
(green, 576 x 288 drawable canvas). It has:

- **Display:** Even Realities G2 A (36 g, binocular green microLED waveguide, 98% passthrough), worn under a $7 Z87+
  over-the-glasses (OTG) protector.
- **Camera:** a Raspberry Pi Camera Module 3 (12 MP, autofocus down to 10 cm) on a printed mount on the protector's
  temple.
- **Camera link:** an Arducam CSI-over-LAN extender carries the CSI-2 signal down a 1 m LAN cable to the belt.
- **Compute:** a Raspberry Pi 5 (4 GB) in a belt pouch.
  - It reads labels and 2D codes on its own CPU (PaddleOCR v5 ncnn: 183 ms detect + 67 ms per line on a Pi 5).
  - It sends a sensor-resolution crop to Claude Haiku 5.5 only for step, count and detail checks.
- **Text path to the display:** the Pi sends text to an Android app on the user's phone, which draws it on the G2
  through Even's enterprise SDK over BLE. No vendor cloud is in that path (Even: "our servers are not part of the
  runtime connection between your app and the glasses").
- **Power:** a 73 Wh Baseus power bank on the belt (4.1-9.5 h). No hot swap in rev 1 (section 4).

Why this shape:

1. **The G2 has the lightest display, the most see-through and a vendor SDK that needs no vendor cloud.**
   - Display: 36 g, 98% passthrough, 1,200 nits.
   - SDK: Apache-2.0 Android/iOS SDK, "connects an Android App directly to enterprise-enabled Even G2 glasses".
     Each registered developer account includes three free device licences for development and testing.
   - Catches: it has no camera, and a retail G2 A may need enterprise firmware from Even before the SDK sees it (M27).
2. **Label reading sets the camera.** R-SNS-1 needs at least 12 px across a 2 mm character at 40 cm.
   - The Camera Module 3 gives 20 px in its full-resolution mode.
   - It gives only 10 px in the 2304 x 1296 binned video mode.
   - So the design reads labels from full-resolution frames or crops.
3. **A CSI camera cannot reach the belt directly.** A CSI run that long is too long, so the extender is a BOM line.
4. **CPU OCR alone meets the 600 ms fast-path target (543 ms for one pass).** That freed the budget an AI HAT would
   take (section 3, option E). The 543 ms is one OCR pass with the G2's pre-present acknowledgement as the display
   term, which damage-wm CLAIMS.md calls a lower bound. With the design's 2-of-n voting the alert lands about 0.8 s
   after the event (one more 250 ms OCR pass). R-AI-1 is defined per pass, so its credit is unchanged.

### Block diagram

```
HEAD                                              BELT / POCKET                         PHONE (excluded, tracked)
[Camera Module 3]--8 cm FFC--[Arducam Tx]==1 m LAN==[Arducam Rx]--200 mm 22-15 FFC--[Pi 5 4 GB + Active Cooler]
 (protector temple, 10 deg down, ASSUMED)                                                  |
                                                                      Picamera2 full-res frame / crop
                                                                          |                |
                                                             PaddleOCR v5 ncnn (CPU)   zxing-cpp 2D codes
                                                                          \               /
                                                                    assistant engine (task graph, k-of-n,
                                                                    policy, pre-cues, gates)  <--- VLM verdicts
                                                                          |                         ^
                                       Wi-Fi socket (phone hotspot)       |    sensor-res crop <= 1000x1000
                                                                          v                         |
[Even G2 A display, 576x288, ~2 m]<--BLE (Even enterprise SDK)--[Android app]--(phone data)--> Claude Haiku 5.5
[G2 4 microphones]--BLE processed audio--------------------------->[Android app: ASR "next"/"confirm"]--> engine
```

The fast path is camera → Pi → OCR or decoder → engine → phone → G2. The VLM path takes the same route but goes
through the cloud for the check. Voice goes from the G2 microphones to the phone app to the engine.

## 2. Kill facts

| # | Kill fact | Finding | Source | Status |
|---|---|---|---|---|
| a | Text path with no vendor cloud: host, SDK, latency | **Host:** a Kotlin Android app on the user's phone (Android 12+ BLE permissions; API 23-30 also supported).<br>**SDK:** Even Devices Android SDK (enterprise_sdk, Apache 2.0). Public releases are Android 0.1.0-beta.14 and iOS 0.1.0-beta.15.<br>**Connection:** BLE GATT straight to both temples. The licence is a signed per-serial-number proof shipped as an app asset and validated natively, so there is no runtime cloud.<br>**Limits:** `updateText` takes 0-1,999 UTF-8 bytes; containers must fit the 576 x 288 canvas. Firmware must expose the enterprise service, and audio needs the firmware STREAM service.<br>**No vendor cloud, first-party:** "our servers are not part of the runtime connection between your app and the glasses. Device licenses are verified locally on the glasses themselves."<br>**Licence:** "Each registered developer account includes three free device licenses for development and testing", so $0 for this build; the production licence price is unpublished.<br>**Enablement (open):** the SDK targets "enterprise-enabled" G2 whose firmware exposes the enterprise service, and the README says the examples need "physical enterprise glasses". Nothing says a retail G2 A arrives enabled; the SDK can push firmware (`startOta`) only if Even supplies an enterprise image.<br>**Latency:** not published. Community figure: median image-ack latency 176 ms on stock firmware 2.2.2, and the ack is sent before the image is presented (a lower bound). | [Android guide](https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/docs/enterprise/enterprise-android-sdk.md) (read); [README](https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/README.md) (read); [Even SDK announcement](https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk) (read 2026-12-04); [damage-wm CLAIMS.md](https://raw.githubusercontent.com/expectbugs/damage-wm/HEAD/CLAIMS.md) (read, UNVERIFIED) | SDK, licence and no-cloud path sourced.<br>Enterprise enablement of a retail G2 A → **M27** (fallback: option A-fallback, section 3).<br>Latency → **M1**, relay → **M2**. |
| b | Camera close focus and label_px ≥ 12 | **Focus:** Camera Module 3 has autofocus and focuses from 10 cm, so 40-45 cm work is in range.<br>**Resolution:** 4608 px / 66° = 69.8 px/deg, so a 2 mm character at 400 mm is **20.0 px**. In the 2304 x 1296 p56 binned mode it is 10.0 px (fails).<br>**Frame rate:** the full-resolution mode runs at 14.35 fps and the 2304 x 1296 mode at 56.03 fps (imx708 mode list). | `data/sensing-compute-power.yaml#rpi-camera-module-3` (Raspberry Pi docs on GitHub); [cmio-camera.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc) (read, `rpicam-hello --list-cameras` example); calc `label_px` | Resolved for full-res frames and crops.<br>fps through the extender → **M3**. |
| c | No CSI run > 500 mm unless an extender is a BOM line | Every segment is short:<br>- camera → Tx board: 8 cm FFC<br>- Tx → Rx: 1 m LAN cable (not CSI)<br>- Rx → Pi 5: 200 mm 22-to-15-pin FFC<br>The longest CSI run is 200 mm. The Arducam U6248 kit is BOM line 6 and is documented as working with the Pi 5, Camera Module V3 and runs up to 15 m. | [Arducam docs](https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/) (read); `data/lofi-parts.yaml#arducam-lan-extension-kit-u6248` | Resolved |
| d | Compute and power | **No 5 A source:** the FC41 offers 5 V 3 A at the 5 V level (no 5 V 5 A profile listed), so the Pi 5 limits its USB ports to **600 mA**. The design puts nothing on USB (CSI camera; on-board Wi-Fi and BLE), so the limit does not bite.<br>**Loads (Raspberry Pi power doc):** Camera Module 250 mA; case fan 60 mA at 5 V; Pi 5 bare board 800 mA typical.<br>**Runtime: 4.1-9.5 h.** 73 Wh x 0.85 / 6.55 W = 9.5 h, but 6.55 W uses the Pi 5 *bare-board* typical current (800 mA), not an OCR load. A 5 V 3 A source caps the node at 15 W, so the floor is ≥ 4.1 h whatever the load (M16 measures it).<br>**Latency:** OCR timings are sourced (Qengineering, Pi 5 at 2450 MHz). Transfer, decide and relay are ASSUMED and become M2-M4.<br>**hot_swap: false.** The FC41 supports pass-through, but stable pass-through needs a ≥ 65 W charger at its input. Priced as a part ($26.37) it takes the build over $1,000 (section 4). | [power-supplies.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc) (read); [Qengineering README](https://github.com/Qengineering/PaddleOCR-Lite-Document/blob/main/README.md) (read); `data/lofi-parts.yaml#baseus-enerfill-fc41-20k` (search extract, UNVERIFIED) | Resolved on paper; hot swap not met.<br>Load power → **M16**; Wh → **M15**; pass-through (for a later revision) → **M18**. |
| e | Z87.1+ OTG protector fit against the glasses; its mass in mass.head, its T in display.transmittance | **G2 A frame:** lens width 47.7 mm and bridge 22.6 mm (vendor product page, read), so the front is at least 118 mm wide (derived). Search extract of Even's support page: lens height 41.3 mm, hinge-to-hinge 132 mm.<br>**OG110AF:** "fit over most prescription eyewear", with no inside dimensions published.<br>**Mass:** not published by MCR. `mass.head.protector` is 43 g, **ASSUMED**: the 3M SecureFit 3700 spec-sheet mass (a different product, search extract). OG110AF retail listings give 0.13 lb (about 59 g) per pair, probably shipped weight, so head mass may be up to 16 g higher than stated.<br>**Transmittance:** OG110AF VLT 0.90 (UNVERIFIED) x G2 passthrough 0.98 = 0.88, entered in `display.transmittance`.<br>**Rating:** Z87+ per Arbill and Airgas extracts (UNVERIFIED). | [G2 A product page](https://www.evenrealities.com/products/g2-a) (read); `data/lofi-parts.yaml#mcr-safety-og110af` | **First measurement M12** (fit, side gaps), **M7** (mass), **M13** (T), **M26** (marking) |
| f | Camera aim angle | Mount pitched 10° below the protector's line of sight (a design choice). Coverage of labels and hands is unknown.<br>**How `in_view` depends on it:** `assistant/sim/model.yaml` `in_view` is 0.85 for both tracks, a discount below its own gaze-in-field estimate. That estimate assumes Sprague et al.'s scene cameras "pitched 10° downward"; for the 66 x 41° Camera Module 3 field it gives 0.98 / 0.97 / 0.935 / 0.90 at 0 / 5 / 8 / 10° mean downward gaze relative to the camera axis. How far bench gaze at 30-50 cm sits below the head axis is not sourced here (ASSUMED; M20 measures it), so 10° is treated as the minimum pitch: if bench gaze sits more than 10° below the camera axis, 0.85 is optimistic. A temple camera also has parallax: at a 70 mm offset the model note gives 0.88 at 400 mm and 0.86 at 300 mm. | ASSUMED (`camera.aim_pitch_deg`); `assistant/sim/model.yaml#in_view` src and note | **First measurement M20** (compare 0 / 10 / 20° against an overhead reference camera) |

## 3. Trade table

| Option | Display | Camera at 2 mm / 40 cm | Compute and text path | Vendor cloud in display path | BOM (excl. phone) | Verdict |
|---|---|---|---|---|---|---|
| **A. Chosen:** G2 A + Camera Module 3 over LAN extender + Pi 5 CPU + Android relay + Haiku crops | 576 x 288 canvas, 27.5°, 1,200 nits, T 0.88 with protector, 36 g | 20 px full-res, autofocus 10 cm | Pi 5 CPU OCR 250 ms; Android app → BLE | No (enterprise SDK; first-party statement) | **$988.57** | Meets budget, label_px, latency. Head mass 144 g (target 130). Not ethanol-cleanable. No hot swap. Depends on enterprise enablement of a retail G2 A (M27). |
| A-fallback (only if M27 fails): G2 A + Even Hub SDK instead of the enterprise SDK | same glasses; Even Hub canvas also 576 x 288 (`data/cots-display-glasses.yaml#even-hub-sdk`) | as A | apps run inside the Even consumer app on the phone (TypeScript, `.ehpk` packages) | Not documented: whether the Even app or a vendor cloud sits in the runtime path is open (Q1) | as A ($0 SDK, `price_src` hub.evenrealities.com) | Keeps the hardware if enterprise access is refused; the no-vendor-cloud kill fact (a) would then be open again. |
| B. G2 A + USB UVC autofocus camera (Arducam B0471 16 MP IMX519, from a cycle-1 scout) straight to the Pi | as A | 78° D / 65° H, motorised focus; label_px not derived (resolution in the 4,656-px class, recall) | as A, no Tx board on the head | No | not priced (no sourced price; `arducam-imx519-16mp-af` has none) | Removes the head-side Tx board and the extender. Must stay under the Pi's 600 mA USB limit. Rejected this cycle for want of a sourced price and mass. |
| C. Rokid Glasses all-in-one (camera + display) | green mono 480 x 398, 23° (UNVERIFIED), 49 g | 12 MP, 109° (UNVERIFIED, may be diagonal): about 10-11 px if the sensor is about 4,000 px wide (ASSUMED). Continuous-stream fps undocumented | Apps run on the phone (CXR-M SDK, docs mostly in Chinese) | Not documented | $599 + protector + retainers ≈ $626 | Fails label_px. Camera stream access unclear. |
| D. Brilliant Labs Frame + phone-free Linux host | monocular micro-OLED + prism, 640 x 400, 20° (UNVERIFIED) | 720p camera (OV09734): too few pixels at the 40 cm label distance | Python BLE host, no phone | No | $349 + Pi + bank... | Monocular. Production status unconfirmed. Camera far short of label_px. |
| E. Option A + Raspberry Pi AI HAT+ 13 TOPS for local detection | as A | as A | Hailo-8L, YOLO11s 91.9 fps at batch 1 (x86 host figure) | No | $988.57 + $70 (UNVERIFIED launch price) = $1,058.57 | Over budget. CPU OCR already meets R-AI-1. Revisit if count or zone must run offline. |

Sources: `data/cots-display-glasses.yaml#rokid-glasses`, `#brilliant-labs-frame`, `#even-realities-g2`;
`data/sensing-compute-power.yaml#rpi-ai-hat-plus-13`, `#arducam-imx519-16mp-af`.

## 4. Power tree and cable list

```
Baseus EnerFill FC41 (73 Wh UNVERIFIED, 100 W)              [pocket, ~430 g]
 └─ built-in USB-C cable, 5 V 3 A ─> Raspberry Pi 5 4 GB    [belt pouch]
      ├─ FAN header ─> Active Cooler                         0.3 W (UNVERIFIED proxy: official case fan 60 mA x 5 V)
      ├─ Pi SoC + RAM + Wi-Fi + BLE                          4.0 W bare-board typical, not an OCR load (M16)
      └─ CAM/DISP 0 ─ 200 mm FFC ─> Arducam Rx board ─ LAN ─> Tx board ─ 8 cm FFC ─> Camera Module 3
                                                            1.0 W extender (ASSUMED; M17) + 1.25 W camera (250 mA x 5 V)
         Rx/Tx board feed: through the FFC, the GPIO header or USB? Not published (M17). If GPIO 5 V or USB, it adds
         to the node load (and a USB feed counts against the Pi's 600 mA USB limit).
Even G2 A: own battery, "up to 2 days", charged in its case (vendor page).    Phone: own battery.
Sum of items: 6.55 W → runtime 9.5 h at 0.85 conversion (ASSUMED).
Ceiling: 5 V x 3 A = 15 W → runtime ≥ 4.1 h. Quote runtime as 4.1-9.5 h until M16.
```

### No hot swap in rev 1 (power.hot_swap = false)

The FC41 supports pass-through charging (Baseus page, search extract), so in principle a charger plugged into its input
keeps the Pi running while the bank recharges. Rev 1 does not claim this, for three reasons found by the cycle-1 red
team:

1. **The charger is a part.** Baseus says stable pass-through needs at least 65 W at the input, and an input under 30 W
   can interrupt high-power outputs (search extract). The cheapest sourced ≥ 65 W USB-C PD charger is the StarTech 65 W
   GaN at $26.37 (Staples, search extract). As a BOM line it takes the build to **$1,014.94**, over the hard $1,000
   limit. A second FC41 ($79.99) is over too ($1,068.56).
2. **Nothing is swapped.** The pack never leaves the Pi; the procedure is a mains-tethered top-up in place. At an
   aircraft on the ramp or the hangar floor there is usually no outlet within cable reach, so the 4.1-9.5 h runtime
   must cover the task anyway.
3. **Unproven.** Raspberry Pi's note that USB-PD renegotiation "happens seamlessly" when the Pi is powered is about
   plugging another device into a multi-port supply's *outputs*, not a charger into a power bank's *input*
   (power-supplies.adoc), so it says nothing about the FC41's output staying up.

Upgrade path, if headroom appears (cheaper Pi 5 or resolved price conflicts): buy the 65 W charger and pass **M18**
(20 plug/unplug cycles of the charger at the FC41 input under OCR load, no reboot, no under-voltage entry in the kernel
log; the Pi flags < 4.63 V). Only then set `power.hot_swap` true, scoped to "at a bench with mains".

### Cable list (every cable is a BOM line or part of one)

| # | From → to | Cable | Length | BOM line |
|---|---|---|---|---|
| C1 | Camera Module 3 → Arducam Tx board | 15-pin ribbon (kit) | 8 cm (CM3 kit listing; U6248 length not published) | 6 (Arducam kit) |
| C2 | Tx board → Rx board | LAN cable (kit, 1 m CAT5E per Arducam's CSI-to-LAN kit doc), clipped at the collar | 1 m (kit allows up to 15 m; Arducam advises ≤ 10 m) | 6 |
| C3 | Rx board → Pi 5 CAM/DISP 0 | 22-pin mini to 15-pin FFC | 200 mm | 7 (bought because U6248's FPC contents are not documented) |
| C4 | FC41 → Pi 5 USB-C | built-in USB-C cable of the bank | built in | 8 (FC41) |
| C5 | Active Cooler → Pi 5 FAN header | fan lead (part of the cooler) | built in | 3 |
| — | Phone ↔ G2 and phone ↔ Pi | BLE and Wi-Fi, no cable | — | — |

Mounts, straps and protector, all BOM lines:

- printed PETG mount and cable clips (line 11);
- 2 Croakies Terra retainers (line 10);
- MCR OG110AF protector (line 9);
- Condor pouch (line 12).

**Breakaway (design requirement, checked in M10).** The 1 m LAN cable runs from the temple to the belt and can snag on
aircraft structure. A snag must never pull the protector off. The RJ45 plug must pull out of the Tx board (or out of a
collar clip) before the protector moves; the printed collar clip holds the cable by friction only.

**Open risk:** 1 m of LAN cable from the temple to the belt is tight for a tall user bending over a bench (M10). A
longer standard LAN cable is supported by the kit but has no sourced price this cycle.

## 5. BOM summary (designs/lofi/bom.csv)

| Line | Part | Qty | Unit $ | Source grade | Head-worn |
|---|---|---|---|---|---|
| 1 | Even Realities G2 A | 1 | 599.00 | 1.0 (vendor page, read) | yes |
| 2 | Raspberry Pi 5 4 GB | 1 | 130.00 | 1.0 (Adafruit, extract; SparkFun $110 is out of stock) | no |
| 3 | Active Cooler | 1 | 15.00 | **0.5** (SparkFun, extract; CONFLICT $5) | no |
| 4 | A2 microSD 32 GB | 1 | 9.95 | **0.5** (SparkFun, extract; CONFLICT $24.95) | no |
| 5 | Camera Module 3 | 1 | 26.95 | 1.0 (CanaKit, extract) | yes |
| 6 | Arducam LAN extension kit U6248 | 1 | 58.74 | 1.0 (RobotShop US, extract, tariffs included) | Tx board yes |
| 7 | Pi 5 camera cable 22-15 pin 200 mm | 1 | 2.70 | 1.0 (Adafruit, extract) | no |
| 8 | Baseus EnerFill FC41 20K 100 W | 1 | 79.99 | 1.0 (Baseus, extract; regular price) | no |
| 9 | MCR Safety OG110AF OTG protector | 1 | 7.00 | 1.0 (MCR shop, extract) | yes |
| 10 | Croakies Terra System retainer | 2 | 10.00 | 1.0 (REI, extract) | yes |
| 11 | Polymaker PETG 1 kg | 1 | 19.99 | 1.0 (Staples, extract) | spool no; printed mount yes |
| 12 | Condor Gadget Pouch | 1 | 19.25 | 1.0 (Evike, extract) | no |
| | **Total** | | **988.57** | 97.5% of dollars at 1.0 (scorer: 0.99) | |

Headroom under the hard $1,000 limit: **$11.43**. The plan's ≤ $950 aim is missed.

Price risk (each line re-priced on the order date):

| Line | Price used | Other price seen | Change | Note |
|---|---|---|---|---|
| 4 SD card | $9.95 | $24.95 (another SparkFun page, launch post) | +$15.00 | the only conflict that can break the limit on its own |
| 3 Active Cooler | $15.00 | $5.00 (SparkFun listings) | −$10.00 | higher side used |
| 2 Pi 5 4 GB | $130.00 | $110.00 (SparkFun, out of stock) | −$20.00 | higher in-stock side used |
| 8 FC41 | $79.99 regular | $59.99 Black Friday sale; Amazon "from $53.99" | −$20.00 to −$26.00 | regular price used |
| 6 Arducam | $58.74 RobotShop US | $49.99 on an Arducam post that does not show U6248 | −$8.75 | duty-paid US price used |
| 1 G2 shipping | not a part | $15 (vendor structured data) | +$15.00 | not counted in R-BUD-1 |

- Worst case over the open conflicts (SD card at $24.95, everything else as used): **$1,003.57**, a hard fail.
- Best case, if every lower price were orderable: $923.82-929.82 (FC41 at $53.99-59.99).
- **Order-day gate:** re-price lines 2, 3, 4, 6 and 8 on the order date. If the total exceeds $1,000, substitute a
  sourced A2 microSD of 32 GB or more first; do not order until the total is ≤ $1,000.
- Eleven of the twelve prices are search extracts (retailer hosts refuse this sandbox); the scorer grades a URL
  `price_src` at 1.0 whether the page was read or only extracted (follow-up for `calc/`).

## 6. Build steps and tools

Tools (shop tools, not parts; not priced):

- FDM 3D printer with PETG settings (owned or makerspace);
- flush cutters, small Phillips screwdriver;
- digital calipers, kitchen scale (0.1 g);
- USB-C inline power meter, lux meter;
- a phone with slow-motion video or a photodiode and scope (for M1);
- a laptop with Raspberry Pi Imager and Android Studio.

1. Flash 64-bit Raspberry Pi OS (Bookworm) to the A2 microSD. Fit the Active Cooler (push pins, fan lead to the FAN
   header).
2. Connect the Rx board to CAM/DISP 0 with the 200 mm cable. Then connect Camera Module 3 → 8 cm ribbon → Tx board
   and Tx → Rx with the LAN cable.
3. Run `rpicam-hello --list-cameras`. Expect imx708 with a 4608 x 2592 mode. Record fps and drops through the kit
   (M3).
4. Install PaddleOCR v5 ncnn (Qengineering build), zxing-cpp and the `assistant/` engine.
   - Capture full-resolution stills or crops with Picamera2, with the shutter capped at 4 ms.
   - Run OCR only on stable crops.
5. Print the mount in PETG. It needs no fasteners and no consumables:
   - it clamps to the OG110AF right temple by a printed snap clip, with no drilling or heating of the protector and no
     contact with its lens;
   - the camera board sits on four printed pegs through its M2 mounting holes under a snap-on lid; the Tx board slides
     into a printed slot (if the kit ships M2 screws, they may replace the pegs);
   - it holds the camera pitched 10° down (ASSUMED, M20) with strain relief for the 8 cm ribbon;
   - printed friction clips hold the LAN cable behind the ear and at the collar (breakaway, section 4).
   Weigh the print (M9). Zip ties are not used: they would be a part.
6. Enterprise access:
   - Register an Even developer account (developer portal). Each account includes three free device licences for
     development and testing (Even SDK announcement, read 2026-12-04). Issue the signed licence export for the G2's
     serial number.
   - Build the Android app from the SDK's Kotlin controller. It does scan → connect → `G2AuthEvent.ready` → create a
     text container → `updateText`, and turns on the microphone with `audioControl`.
   - Run **M27**: if the retail G2 A does not advertise the enterprise service, ask Even for an enterprise firmware
     image and flash it through the SDK (`startOta`). If Even refuses, fall back to option A-fallback (section 3).
7. Phone link: the Pi joins the phone's hotspot, and the app opens a local socket to the Pi. The phone hotspot also
   carries the Claude API calls.
8. Wear it: G2 A, then the OG110AF over it (fit check M12), with a Croakies retainer on each. Route the LAN cable
   behind the right ear and clip it at the collar. Put the Pi and Rx board in the Condor pouch on the belt and the
   FC41 in a pocket.
9. Have the site safety officer accept the modified protector (printed clip on a certified Z87+ frame) before any
   bench or aircraft use (README safety review).
10. Run M1-M27 (section 8) before any bench use.

## 7. Catches

- **Focus mismatch at 45 cm.** The G2 image sits about 2 m away, so a glance from work at 45 cm needs
  |1/2 − 1/0.45| = **1.72 D** of re-accommodation. That misses R-DSP-6 (≤ 1.5 D). Older users will not refocus.
  Mitigations:
  - short glance cues (expected value or item, ✓/✗);
  - speech for severity-3 mismatches from deterministic channels;
  - prescription lenses: Even offers "custom prescription lenses integrated with the display optics" (SDK
    announcement); whether they change the image distance is not published (ASSUMED unchanged; M14 measures the
    image distance through an Rx lens).
- **Protector fit and fogging.**
  - Fit: the G2 A front (≥ 118 mm, about 132 mm hinge to hinge per an extract) must fit inside an OG110AF whose inner
    size is unpublished. Side gaps would break "without gaps" in R-SAF-1. Measure before use (M12).
  - Fogging: two lens layers trap warm air. The OG110AF has an anti-fog coat, but the G2 lens does not claim one.
    In a cold hangar or under a face mask expect fog on the G2 itself.
  - Aim: the camera rides on the protector, so its aim moves whenever the protector shifts.
  - D3 splash steps need goggles (Uvex Stealth OTG S3970HSF, $27.59 at Zoro, search extract; not in the BOM).
    Whether the G2 fits under them is unmeasured.
- **Cleaning.**
  - The G2 FAQ forbids alcohol, bleach, acetone, steam and rinsing. Clean it with "mild soapy water ... on the cloth",
    never sprayed on. So `safety.cleanable` is **false** and R-SAF-2 fails.
  - Protocol: wipe the protector, mount, camera housing and cable with 70% ethanol. Treat the G2 as a covered personal
    item, not a decontaminable one.
  - Bare camera and Tx PCBs: IP code 0.
- **Phone dependency.**
  - The Even enterprise SDK runs only on Android or iOS; a Linux BLE host is not documented. So the display, the
    microphones and the internet link all depend on the user's phone.
  - A dead phone means no cues: the Pi keeps logging, but the wearer sees nothing.
  - The phone is excluded from the BOM (section 9) and is the largest single scope risk.
- **Cloud dependency.**
  - Step, count and detail checks need the internet (Claude Haiku 5.5), so `ai.offline_capable` is false. That is
    allowed for LoFi (R-AI-3).
  - A ramp or hangar with no signal loses those checks. OCR, 2D codes, the task graph and voice still run on the Pi
    and the phone.
  - Frames leave the site: lab IP and aviation data policy apply (Q8).
  - Haiku 5.5 runs adaptive thinking by default ("Adaptive thinking is on by default", default effort `medium`,
    https://platform.claude.com/docs/en/models/haiku-5-5/overview). Thinking tokens bill as output and add latency, so
    the app must send `output_config.effort: "low"` and `thinking: {"type": "disabled"}` (accepted on Haiku 5.5 at
    `high` effort or below, https://platform.claude.com/docs/en/build-with-claude/thinking). Otherwise the cost in
    section 11 and the 3,203 ms latency proxy are understated.
- **Full-resolution mode is mandatory for labels.** In the 2304 x 1296 video mode a 2 mm character is 10 px (< 12).
  Use full-res stills or sensor-resolution crops; the full-resolution mode runs at 14.35 fps (Raspberry Pi
  cmio-camera.adoc mode list), and the rate through the LAN extender is M3.
- **USB limit on a 3 A source:** 600 mA total for the Pi's USB ports. Do not add a USB camera or headset without
  re-checking it.
- **Head mass 144 g** against a 130 g target (credit 0.88). Four of the seven entries are ASSUMED (protector, Tx board,
  mount, cable share; M7-M10) and the retainers are a conflicting retailer figure taken at its high side (M11). If the
  protector weighs the 59 g of its shipping listing, head mass is about 160 g.
- **Licence, firmware and beta.** The SDK is beta (0.1.0-beta.14). A per-serial-number licence is required: three are
  free per developer account for development and testing, the production price is unpublished. Whether a retail G2 A
  runs the enterprise service without an Even-supplied firmware is open (M27).
- **Modified PPE.** A printed clip, a bare Tx board and an RJ45 plug ride on a certified Z87+ protector. The clip must
  not drill, heat or touch the lens, and the site safety officer must accept the modified protector before bench or
  aircraft use. The temple-to-belt cable needs a breakaway (section 4) so a snag never pulls the protector off.
- **Simulated channels use evidence that lowers quality.** Rev 1 cites `data/perception-channels.yaml`:
  - voice 0.74 (was 0.85);
  - step recall 0.433 (was 0.6);
  - count fp **1.0** (was 0.05): the always-answer value of `chan-count-vlm-crop`, because LoFi has no abstention rule;
  - detail fp **0.30** (was 0.03): the record's median of five commercial MLLMs, not the 0.11 of Claude-3.5-sonnet,
    whose low false-reject rate comes with a 31% defect hit rate while the simulator assumes a perfect hit;
  - min_px 19 for count and detail (was 15 and 14), from `chan-count-vlm-crop` (a lower bound for detail);
  - zone fp 0.32/min (was 0.05) and well sigma 9.7 mm (was 3).

  Simulated recall 0.854, caught before commit 0.737, false alarms 0.93/h (0.85/h glance, 0.08/h spoken), all within
  target overall. WL-3 is the outlier at 5.79 false alarms/h (zone 0.44/h and detail 0.23/h are the largest channels
  across all procedures).
  These values depend on another cycle-1 item's file; if it is not merged, see Q11.

## 8. First measurements (numbered)

| M | What | Method and pass criterion | Replaces |
|---|---|---|---|
| M1 | G2 text-update latency | Photodiode on the lens (or 240 fps video) plus a host timestamp at `updateText`. 100 updates of < 100 B. Report median and p95 to the photon, not to the ack (the community 176 ms is an ack before present, a lower bound). | `latency.*.ble_display` |
| M2 | Pi → phone relay latency | Timestamped socket echo over the phone hotspot, 1,000 messages | `latency.*.relay_to_phone` |
| M3 | Frame rate and drops through the LAN kit | `rpicam-hello --list-cameras`; 10 min at 4608 x 2592 and at 2304 x 1296 p56; count dropped frames; buffer hand-off time | `camera.fps`, `latency.fast.transfer` |
| M4 | Decide step | Time engine step plus string compare on the Pi, 10,000 events | `latency.fast.decide` |
| M5 | OCR under load | PaddleOCR v5 ncnn on 200 real tube and part labels; detect and recognise ms at the crop size used; CER | `ocr_detect`, `ocr_recognize` |
| M6 | Haiku round trip | 200 crops of 1000 x 1000 over the phone hotspot with the request config of section 11 (effort `low`, thinking disabled); median and p95 latency, and input, output and thinking tokens per call | `latency.vlm.cloud_roundtrip`, API cost |
| M7 | Protector mass | Scale, 0.1 g, bare spectacles out of the bag (listing weight 0.13 lb is probably packaged) | `mass.head.protector` |
| M8 | Tx board mass and size | Scale and calipers | `mass.head.tx_board` |
| M9 | Printed mount mass | Scale | `mass.head.mount` |
| M10 | Head-borne cable share, reach and breakaway | Weigh the cable above the collar clip; check 1 m reach when bending at the bench; pull the cable sideways at the collar 10 times: the RJ45 or the clip must release before the protector moves | `mass.head.cable_head_share`, section 4 breakaway |
| M11 | Retainer mass | Scale, 2 units | `mass.head.retainers` |
| M12 | Protector fit over G2 A | Calipers: G2 front width, lens height, temple thickness; OG110AF inner width and height. Try-on by 5 users: no contact on the G2 lenses, no side gap with a 3 mm feeler | Kill fact (e) |
| M13 | See-through T | Lux meter behind G2 + protector vs open, at 500 lx and in daylight | `display.transmittance` |
| M14 | Canvas angular size and image distance | Photograph a full-canvas frame through the lens against a grid at 2 m; compute ppd of the 576 x 288 canvas. Even's pages give two panel figures (640 x 350 smart-glasses spec block; 640 x 400 G2 A structured data): ppd would be 26.4 at 640 px if the canvas filled the panel. Measure the image distance with and without an Rx lens | `display.res_*` vs FOV, R-DSP-6 |
| M15 | Bank Wh at 5 V and conversion efficiency | Full discharge into the node through a USB-C meter | `power.conversion_eff`, `power.battery_wh` |
| M16 | Pi load power | USB-C meter during OCR plus VLM sessions, 30 min | `power.items.compute` |
| M17 | Extender power and Rx feed | Meter Pi power with and without the kit; check whether the Rx board needs its own feed | `power.items.camera_extender` |
| M18 | Pass-through top-up (only if a 65 W charger is later added) | 20 plug/unplug cycles of a ≥ 65 W charger at the FC41 input under OCR load. No reboot and no under-voltage entry in the kernel log. | `power.hot_swap` (false in rev 1) |
| M19 | ASR vs noise | Recorded hangar noise at 65/75/85 dBA; 100 "next"/"confirm" utterances via G2 mics → phone ASR; accuracy ≥ 95% | `audio.asr_noise_dba` |
| M20 | Camera aim and coverage | Overhead reference camera; share of picks with the label fully in frame, n ≥ 10 × 3 runs; vary the pitch 0/10/20° | `camera.aim_pitch_deg`, model `in_view` |
| M21 | Exposure and blur | 2 mm labels at 40 cm, 500 lx, shutter 2/4/8 ms with head motion; OCR success and noise | `camera.exposure_ms` |
| M22 | Thermal in the pouch | 2 h OCR loop in the closed pouch; `vcgencmd measure_temp` and throttling flags | Compute |
| M23 | Retainer grip | Croakies on the G2 temples: 20 head-down shakes, no slip | `safety.retained` |
| M24 | Luminance at the eye | Spot meter on a full-white canvas patch | `display.luminance_eye_nits` |
| M25 | AI channels | 20 recorded bench sessions per procedure; fit step, zone, count, detail, well and voice rates; tune policy thresholds | `ai.channels.*`, `ai.policy.*` |
| M26 | Z87+ marking | Read the lens and frame markings on the delivered OG110AF | `safety.z87` |
| M27 | Enterprise enablement of a retail G2 A | Register an Even developer account; issue one of the three free licences for the delivered serial; run the SDK scan → `connectG2`. Pass: the enterprise advertisement is seen, both temples reach READY and `updateText` renders. If not, request an enterprise firmware image from Even (`startOta`); if refused, switch to option A-fallback | Kill fact (a) |

## 9. Expected value and evidence grade per requirement

Private run after the cycle-1 red-team fixes (100 runs per procedure, seed 7, `ARGLASSES_OUT` scratch directory, working
tree of 2026-12-04 including other cycle-1 items' uncommitted `assistant/sim/model.yaml` and `calc/sources.py`). The
evidence grade is the scorer's grade of the params feeding each metric.

| Req | Metric | Expected | Target | Credit | Evidence | Main basis |
|---|---|---|---|---|---|---|
| R-BUD-1 | BOM | $988.57 | ≤ 1,000 | 1.00 | 0.99 | 12 lines, all URL-backed; 2 CONFLICT prices grade 0.5; worst case $1,003.57 (section 5) |
| R-DSP-1 | FOV diag | 27.5° | ≥ 20 | 1.00 | 1.00 | heise via record; vendor page |
| R-DSP-2 | ppd | 23.3 (576 px canvas) | ≥ 25 | 0.87 | 1.00 | SDK canvas; Even's pages say 640 x 350 and 640 x 400 for the panel; 640 px would give 26.4 (M14) |
| R-DSP-3 | CR lab | 6.45 | ≥ 1.5 | 1.00 | 0.75 | 1,200 nits; T 0.88 derived |
| R-DSP-4 | CR ramp | 1.17 | ≥ 1.15 | 1.00 | 0.75 | same |
| R-DSP-5 | T | 0.88 | ≥ 0.6 | 1.00 | 0.50 | 0.98 x 0.90 (UNVERIFIED) |
| R-DSP-6 | Focus mismatch | 1.72 D | ≤ 1.5 | 0.78 | 1.00 | vendor "about 2 m" |
| R-SNS-1 | label_px | 20.0 | ≥ 12 | 1.00 | 1.00 | Pi docs (full-res mode) |
| R-SNS-2 | Near focus | yes | yes | 1.00 | 1.00 | Pi docs |
| R-SNS-3 | Blur | 0.14 | ≤ 0.3 | 1.00 | 0.83 | 4 ms shutter (setting with blur and light derivation, M21) |
| R-SNS-4 | ASR noise | 75 dBA | ≥ 75 | 1.00 | 0.00 | ASSUMED mic distance (M19); hangar 85 dBA exceeds it |
| R-SNS-5 | Connected tools | 0 | ≥ 1 | 0.00 | 1.00 | none fits the budget |
| R-AI-1 | Fast latency | 543 ms (one pass; about 0.8 s with 2-of-n voting) | ≤ 600 | 1.00 | 0.44 | OCR sourced; BLE ack UNVERIFIED and a lower bound; 3 terms ASSUMED |
| R-AI-2 | VLM latency | 3,476 ms | ≤ 4,000 | 1.00 | 0.40 | proxy GPT-4o mini 3,203 ms; Haiku thinking must be off (section 7) |
| R-AI-3 | Offline | no | no (LoFi) | 1.00 | 0.50 | cloud VLM |
| R-AI-4 | Sim recall | 0.854 | ≥ 0.75 | 1.00 | 0.34 | simulator |
| R-AI-5 | Caught before commit | 0.737 | ≥ 0.6 | 1.00 | 0.34 | simulator |
| R-AI-6 | FA/h | 0.93 | ≤ 2 | 1.00 | 0.34 | simulator; count fp 1.0, detail fp 0.30; WL-3 alone 5.79/h |
| R-AI-7 | Asks/h | 4.50 | ≤ 10 | 1.00 | 0.34 | simulator |
| R-AI-8 | Protected | 0.761 | ≥ 0.7 | 1.00 | 0.34 | simulator |
| R-WER-1 | Head mass | 144 g | ≤ 130 | 0.88 | 0.36 | 36 g G2 and 4 g camera sourced; retainers 28.4 g CONFLICT; protector, Tx board, mount, cable ASSUMED |
| R-WER-2 | Runtime | 9.47 h (≥ 4.1 h floor) | ≥ 3 | 1.00 | 0.36 | 73 Wh (UNVERIFIED), eff ASSUMED, compute is a bare-board figure |
| R-WER-3 | Hot swap | no | yes | 0.00 | 0.50 | the 65 W charger pass-through needs does not fit the budget (section 4) |
| R-SAF-1 | Z87 | yes | yes | 1.00 | 0.50 | reseller extracts; M12, M26 |
| R-SAF-2 | Ethanol-cleanable | no | yes | 0.00 | 1.00 | Even FAQ forbids alcohol |
| R-SAF-3 | IP code | 0 | 0 (LoFi) | weight 0 | 0.50 | bare PCBs |
| R-SAF-4 | Retained | yes | yes | 1.00 | 0.50 | Croakies (fit M23) |

Header of the private run: score **65.1**, claimed 93.3, evidence **50.0%** (33.5 grade points over 67 leaves; 18 at
1.0), no hard fail, BOM $989. The worker's pre-review run was 67.7 / 94.8 / 48.5%; rev 0 scored 24.1 with evidence 0%.
The fall from 67.7 is honest: R-WER-3 now fails (−1 weight), head mass rose to 144 g, false alarms rose with the
corrected count and detail rates, and other items' model changes lowered the simulated rows' evidence (0.41 → 0.34).

Evidence sits **exactly on the 50% target**, with no margin. Any one downgrade (for example a `perception-channels`
record changing, Q11) takes it below. The rest is 17 ASSUMED leaves that only a bench measurement or session data can
replace, plus the bare `revision` leaf, which the scorer counts as a zero. The 17 are:

- four head masses (protector, Tx board, mount, cable share);
- three latency terms (four leaves);
- extender power;
- conversion efficiency;
- ASR noise;
- camera aim;
- five channel or policy values.

M7-M11 alone (a kitchen scale) would lift evidence to about 57% (38.0 of 67).

## 10. Open questions

1. **Even enterprise access and firmware.** Does a retail G2 A bought from the store advertise the enterprise service,
   or must Even supply an enterprise firmware image (M27)? Is a lab accepted on the developer portal? Licences: three
   free per developer account for development and testing; the production price is unpublished. Does enterprise
   firmware remove consumer features? If access is refused, does the Even Hub path (option A-fallback) put the Even app
   or a vendor cloud in the runtime loop?
2. **Does R-BUD-1 count the user's phone?** The plan excludes it. Counted at the reference price ($169.99) the build
   is $1,158.56, over budget and a hard fail.
3. **Linux BLE host for the G2.** Not documented. It would remove the phone from the display path. The community
   protocol work (damage-wm) is not vendor-supported.
4. **Connected instrument.** No BLE pipette, balance or torque wrench with a documented interface fits the remaining
   $11.43.
5. **G2 decontamination.** Ask Even whether any disinfectant is allowed (the FAQ forbids alcohol). Otherwise R-SAF-2
   stays failed.
6. **Arducam kit.**
   - What does the U6248 retail box contain (a 15-to-22 pin FPC or not, screws or not)? The contents list used so far
     is from the Camera-Module-3 kit listing and the ToF-bundle doc.
   - What does U6248 cost from Arducam direct? The $49.99 post (?p=95847) does not show U6248; the docs link
     https://www.arducam.com/product/15-meter-cable-extension-kit-2/ answers a Cloudflare challenge.
   - How are the Rx and Tx boards powered (M17)?
7. **Baseus FC41.** What Wh does it deliver at 5 V (M15)? If a charger is later added: does its output stay up when the
   input is connected or removed under load (M18)?
8. **Cloud data policy.** May bench or aircraft images go to a cloud API at all? If not, the VLM checks need an
   on-prem model, which is a HiFi-class cost.
9. **Zone channel.** The LoFi has no glove-trained zone detector. `zone.recall` 0.5 (ASSUMED) may be optimistic for a
   zero-shot VLM at 0.2 fps (research/perception-channels.md F4).
10. **Phone ASR engine.** Not chosen (on-device Android recogniser or an offline model). M19 depends on it.
11. **Cross-item dependency.** Eight `ai.channels` leaves cite `data/perception-channels.yaml` (item
    perception-channel-records, uncommitted at the time of writing): voice.compliance, step.recall, zone.fp_per_min,
    count.min_px, count.fp, detail.min_px, detail.fp, and well.sigma_mm (through its derivation). Merge that item first.
    If it is not merged, or a value moves by more than 2%, `calc.sources` fails on those leaves; then cite the papers
    directly as `derived:` (same values, same 0.5 grade) rather than reverting to the rev-0 optimistic values.
12. **Hosts to allow** to verify extracts: support.evenrealities.com, hub.evenrealities.com, mcrsafety.com,
    shop.mcrsafety.com, baseus.com, adafruit.com, sparkfun.com, canakit.com, rei.com, robotshop.com, 3m.com,
    pip.raspberrypi.com (product briefs).
13. **Budget headroom.** $11.43 under a hard limit, against the plan's $950 aim. A sourced cheaper Pi 5 or the resolved
    SD-card and cooler conflicts would make room for the 65 W charger (hot swap) or a longer LAN cable.

## 11. Excluded, tracked

Not in the $988.57 total. Track them in the next budget review.

| Item | Why excluded | Reference cost | Source |
|---|---|---|---|
| Android phone (display host, microphones, ASR, internet) | the plan excludes the user's own phone | Samsung Galaxy A16 5G 128 GB unlocked, $169.99 | https://www.bestbuy.com/product/samsung-galaxy-a16-5g-128gb-unlocked-blue-black/6607858 (search extract) |
| Even enterprise SDK licence (per serial number) | not a part; $0 for this build | $0 for up to three development devices per registered developer account; production price unpublished | https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (read 2026-12-04) |
| G2 shipping | not a part | $15 | https://www.evenrealities.com/products/g2-a (structured data, read) |
| Shop tools: printer access, calipers, scale, USB-C meter, lux meter | tools, not parts | not priced | — |
| **Claude API (Haiku 5.5) at the planned rate** | running cost | see below | `data/software-platforms.yaml#anthropic-claude-haiku-5-5` |

Not in the design and not counted: a ≥ 65 W USB-C PD charger for pass-through top-up (StarTech 65 W GaN, $26.37,
https://www.staples.com/startech-65w-usb-c-gan-laptop-wall-charger-white-1065nw-wall-charger/product_IM1190V31, search
extract). It is a part, so adding it would put it in the BOM ($1,014.94); rev 1 claims no hot swap instead (section 4).

**Monthly API cost.**

- Request config: model `claude-haiku-5-5`, `output_config.effort: "low"`, `thinking: {"type": "disabled"}`
  (https://platform.claude.com/docs/en/build-with-claude/thinking: Haiku 5.5 accepts "disabled" at `high` effort or
  below; https://platform.claude.com/docs/en/models/haiku-5-5/overview: "Adaptive thinking is on by default", default
  effort `medium`). The figures below hold only with thinking off.
- Inputs, all from `data/software-platforms.yaml#anthropic-claude-haiku-5-5`:
  - $0.10 per million input tokens and $0.50 per million output tokens (prompts up to 100k tokens);
  - a 1000 x 1000 crop is 1,296 tokens.
- Per call, with an ASSUMED 300-token text prompt and 50-token answer:
  (1,296 + 300) x $0.10/M + 50 x $0.50/M = **$0.000185**.
- At the **planned 0.2 fps** (one crop every 5 s while a procedure runs): 720 calls/h = **$0.133/h**. Over 168 h a
  month (8 h x 21 days, ASSUMED) that is **≈ $22/month**.
- At 1 fps: $0.66/h, ≈ $112/month.
- If thinking stays on: each 500 thinking tokens add $0.00025 per call, about +$30/month at 0.2 fps. M6 reports the
  real tokens per call.
