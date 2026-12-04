# LoFi rev 1.1: Even G2 A glasses + Camera Module 3 over a LAN extender + Pi 5 2 GB belt node

Cycle 2, item `lofi-rev1-1-order-safe` (backlog B-21, B-42), 2026-12-04. Rev 1 was cycle 1, item `lofi-design-rev1`.
Numbers come from `designs/lofi/params.yaml` (every leaf is `{v, src}`) and `designs/lofi/bom.csv`. Part records are in
`data/lofi-parts.yaml`.

**Evidence wording.** Almost every retailer host refuses this sandbox. A value seen only in a web-search extract is
written `UNVERIFIED: search extract of <URL> (seen 2026-12-04)` and grades 0.5. Only a value read on the page itself
(curl or WebFetch) keeps a URL-first source and grades 1.0. Rev 1 gave extracts URL-first sources; rev 1.1 re-tags all of
them (cycle-1 integrator ruling).

What changed from rev 1:

| Change | Rev 1 | Rev 1.1 | Why |
|---|---|---|---|
| Compute board | Pi 5 4 GB, $130 | **Pi 5 2 GB, $77.50** (PiShop, extract; worst case $85.25 at Seeed, read) | worst case must be ≤ $975; the RAM budget (section 2d) leaves 55-67% free with OCR on crops of at most 768 px |
| Retention | 2 Croakies retainers | **1 retainer** on the protector, G2 tethered to it by 2 printed clips | worst-case cut (retainers, plan step 2c); head mass 144 → 132.2 g; `safety.retained` is ASSUMED until M23 (the clips are untested) |
| Price conflicts | cooler $5/$15, SD $9.95/$24.95 | settled: cooler $12.95 (order) / $15 (worst); SD $24.95 | no CONFLICT in BOM prices |
| Price sources | 11 of 12 extracts graded 1.0 | extracts tagged UNVERIFIED (0.5); only the G2 price is read | evidence rule |
| BOM total | $988.57 (worst $1,003.57) | **$941.32** (worst **$970.15** under the section 5b rule; $980.89 under the plan's literal rule) | order-safe only under the section 5b rule (integrator ruling pending) |
| Sourced leaves | — | 5 of the 15 listed ASSUMED leaves now cite sources | evidence pass (section 9); plan acceptance 5 asks for 6, so it is not met |
| ASR noise limit | 75 dBA (ASSUMED) | **63.8 dBA** (derived) | honest regression (section 2, kill fact g) |
| Conversion efficiency | 0.85 (ASSUMED) | **0.81** (UNVERIFIED proxy from other banks, not a derivation) | runtime 3.9-9.0 h |
| Option B (USB UVC camera) | not priced | priced and evaluated, not adopted | section 3 |

## 1. What it is and why

This is a glance-cue assistant you can order today for **$941.32** at the prices seen on 2026-12-04. With every line at
the highest price seen from the maker, an authorised reseller or a first-party US retailer, it costs **$970.15**.
Counting a Newegg Pi listing whose seller is not shown, as the plan's literal rule does, it costs $980.89 (section 5b). Its display shows only text and symbols
(green, 576 x 288 drawable canvas). It has:

- **Display:** Even Realities G2 A (36 g, binocular green microLED waveguide, 98% passthrough), worn under a $7 Z87+
  over-the-glasses (OTG) protector.
- **Camera:** a Raspberry Pi Camera Module 3 (12 MP, autofocus down to 10 cm) on a printed mount on the protector's
  temple, pitched 10° ± 2° down.
- **Camera link:** an Arducam CSI-over-LAN extender carries the CSI-2 signal down a 1 m LAN cable to the belt.
- **Compute:** a Raspberry Pi 5 **2 GB** in a belt pouch.
  - It reads labels and 2D codes on its own CPU (PaddleOCR v5 ncnn: 183 ms detect + 67 ms per line on a Pi 5), on
    label crops of at most 768 x 768 px (section 2d).
  - It sends a sensor-resolution crop to Claude Haiku 5.5 only for step, count and detail checks.
- **Text path to the display:** the Pi sends text to an Android app on the user's phone. The app draws it on the G2
  through Even's enterprise SDK over BLE. No vendor cloud is in that path (Even: "our servers are not part of the
  runtime connection between your app and the glasses").
- **Power:** a 73 Wh Baseus power bank in a pocket, giving 3.9-9.0 h. There is no hot swap (section 4).
- **Retention:** one Croakies retainer on the protector. The G2 is held to the protector by two printed tether clips
  (section 4). The clips are untested, so `safety.retained` is ASSUMED until M23.

Why this shape:

1. **The G2 has the lightest display, the most see-through and a vendor SDK that needs no vendor cloud.**
   - Display: 36 g, 98% passthrough, 1,200 nits.
   - SDK: Apache-2.0 Android/iOS SDK, "connects an Android App directly to enterprise-enabled Even G2 glasses". Each
     registered developer account includes three free device licences for development and testing.
   - Catches: it has no camera, and a retail G2 A may need enterprise firmware from Even before the SDK sees it (M27,
     researched this cycle by item g2-display-path; the display path is unchanged in rev 1.1).
2. **Label reading sets the camera.** R-SNS-1 needs at least 12 px across a 2 mm character at 40 cm.
   - The Camera Module 3 gives 20 px in its full-resolution mode.
   - It gives only 10 px in the 2304 x 1296 binned video mode.
   - So the design reads labels from full-resolution frames or crops.
3. **A CSI camera cannot reach the belt directly.** A CSI run that long is too long, so the extender is a BOM line.
4. **CPU OCR alone meets the 600 ms fast-path target (543 ms for one pass).** That freed the budget an AI HAT would
   take (section 3, option E).
   - The 543 ms is one OCR pass, with the G2's pre-present acknowledgement as the display term. damage-wm CLAIMS.md
     calls that term a lower bound.
   - With the design's 2-of-n voting, the alert lands about 0.8 s after the event (one more 250 ms OCR pass).
   - R-AI-1 is defined per pass, so its credit is unchanged.
5. **2 GB of RAM is enough for this software, on paper.** OCR peak, two full-resolution camera buffers, a 2D-code
   bitmap and the OS come to 709 MB of 2,147 MB, leaving 67% free (section 2d). That holds only if OCR detection runs on
   crops of at most 768 px. The 2 GB board's worst-case price is $44.75 below the 4 GB board's, which brings the worst
   case under $975. M28 checks it on the board.

### Block diagram

```
HEAD                                              BELT / POCKET                         PHONE (excluded, tracked)
[Camera Module 3]--8 cm FFC--[Arducam Tx]==1 m LAN==[Arducam Rx]--200 mm 22-15 FFC--[Pi 5 2 GB + Active Cooler]
 (protector right temple, 10 +/- 2 deg down)                                               |
 [G2 A]--2 printed tether clips--[OG110AF protector]--1 Croakies retainer       Picamera2 full-res frame / crop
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
| a | Text path with no vendor cloud: host, SDK, latency | **Host:** a Kotlin Android app on the user's phone (Android 12+ BLE permissions; API 23-30 also supported).<br>**SDK:** Even Devices Android SDK (enterprise_sdk, Apache 2.0). Public releases are Android 0.1.0-beta.14 and iOS 0.1.0-beta.15.<br>**Connection:** BLE GATT straight to both temples. The licence is a signed per-serial-number proof, shipped as an app asset and validated natively, so there is no runtime cloud.<br>**Limits:** `updateText` takes 0-1,999 UTF-8 bytes; containers must fit the 576 x 288 canvas. Firmware must expose the enterprise service, and audio needs the firmware STREAM service.<br>**No vendor cloud, first-party:** "our servers are not part of the runtime connection between your app and the glasses. Device licenses are verified locally on the glasses themselves."<br>**Licence:** "Each registered developer account includes three free device licenses for development and testing", so $0 for this build. The production licence price is unpublished.<br>**Enablement (open):** the SDK targets "enterprise-enabled" G2 whose firmware exposes the enterprise service, and the README says the examples need "physical enterprise glasses".<br>**Latency:** not published. Community figure: median image-ack latency 176 ms on stock firmware 2.2.2, and the ack is sent before the image is presented (a lower bound). | [Android guide](https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/docs/enterprise/enterprise-android-sdk.md) (read); [README](https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/README.md) (read); [Even SDK announcement](https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk) (read 2026-12-04); [damage-wm CLAIMS.md](https://raw.githubusercontent.com/expectbugs/damage-wm/HEAD/CLAIMS.md) (read, UNVERIFIED) | SDK, licence and no-cloud path sourced.<br>Enterprise enablement of a retail G2 A → **M27** (fallback: option A-fallback, section 3). Unchanged in rev 1.1 (item g2-display-path owns it).<br>Latency → **M1**; relay → **M2**. |
| b | Camera close focus and label_px ≥ 12 | **Focus:** Camera Module 3 has autofocus and focuses from 10 cm, so 40-45 cm work is in range.<br>**Resolution:** 4608 px / 66° = 69.8 px/deg, so a 2 mm character at 400 mm is **20.0 px**. In the 2304 x 1296 p56 binned mode it is 10.0 px (fails).<br>**Frame rate:** the full-resolution mode runs at 14.35 fps and the 2304 x 1296 mode at 56.03 fps (imx708 mode list). | `data/sensing-compute-power.yaml#rpi-camera-module-3` (Raspberry Pi docs on GitHub); [cmio-camera.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc) (read, `rpicam-hello --list-cameras` example); calc `label_px` | Resolved for full-res frames and crops.<br>fps through the extender → **M3**. |
| c | No CSI run > 500 mm unless an extender is a BOM line | Every segment is short:<br>- camera → Tx board: 8 cm FFC<br>- Tx → Rx: 1 m LAN cable (not CSI)<br>- Rx → Pi 5: 200 mm 22-to-15-pin FFC<br>The longest CSI run is 200 mm. Every official Pi 5 camera cable length (200, 300, 500 mm) also keeps it ≤ 500 mm. The Arducam U6248 kit is BOM line 6; its docs say it works with the Pi 5 and Camera Module V3, over runs up to 15 m. | [Arducam docs](https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/) (read); `data/lofi-parts.yaml#arducam-lan-extension-kit-u6248`, `#rpi-5-camera-cable-200mm` | Resolved |
| d | Compute, RAM and power | **Board:** Pi 5 2 GB. Its RAM budget is in section 2d: 55-67% free on sourced items, with OCR on crops of at most 768 px (rule: ≥ 30%).<br>**No 5 A source:** the FC41 offers 5 V 3 A at the 5 V level, with no 5 V 5 A profile listed. So the Pi 5 limits its USB ports to **600 mA**, and "The fan connector pulls from the same current limit as USB peripherals". The design puts nothing on USB (CSI camera; on-board Wi-Fi and BLE). Only the Active Cooler draws on that limit.<br>**Loads (Raspberry Pi power doc):** Camera Module 250 mA; case fan 60 mA at 5 V; Pi 5 bare board 800 mA typical.<br>**Runtime: 3.9-9.0 h.** The top figure is 73 Wh x 0.81 / 6.55 W = 9.0 h, but 6.55 W uses the Pi 5 *bare-board* typical current (800 mA), not an OCR load. A 5 V 3 A source caps the node at 15 W, so the floor is 73 x 0.81 / 15 = 3.9 h whatever the load (M16 measures it).<br>**Conversion 0.81:** an UNVERIFIED proxy, not a derivation: the lowest 5 V rating ratio of other ~74 Wh banks (0.811-0.878). Those are 3.7 V-class packs that step up to 5 V; the FC41 is a 4S 14.6 V pack that steps down, so its efficiency may differ either way (params `power.conversion_eff`). Baseus publishes no rated capacity at 5 V.<br>**Latency:** OCR timings are sourced (Qengineering, Pi 5 at 2450 MHz). The Pi-to-phone relay is derived (10 ms, section 9). Transfer and decide stay ASSUMED (M3, M4).<br>**hot_swap: false** (section 4: $991.64 > $975). | [power-supplies.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc) (read); frequency-management.adoc (raspberrypi/documentation, read); [Qengineering README](https://github.com/Qengineering/PaddleOCR-Lite-Document/blob/main/README.md) (read); `data/lofi-parts.yaml#baseus-enerfill-fc41-20k` (search extracts, UNVERIFIED) | Resolved on paper; hot swap not met.<br>RAM → **M28**; load power → **M16**; Wh and efficiency → **M15**; pass-through → **M18**. |
| e | Z87.1+ OTG protector fit against the glasses; its mass in mass.head, its T in display.transmittance | **G2 A frame:** lens width 47.7 mm and bridge 22.6 mm (vendor product page, read), so the front is at least 118 mm wide (derived). An extract of Even's support page gives lens height 41.3 mm and hinge-to-hinge 132 mm.<br>**OG110AF:** "fit over most prescription eyewear"; no inside dimensions are published.<br>**Mass:** not published by MCR. `mass.head.protector` is 43 g, **ASSUMED**: the 3M SecureFit 3700 spec-sheet mass, a different product (search extract). OG110AF retail listings give 0.13 lb (about 59 g) per pair, probably the shipped weight, so head mass may be up to 16 g higher than stated.<br>**Transmittance:** OG110AF VLT 0.90 (UNVERIFIED) x G2 passthrough 0.98 = 0.88, entered in `display.transmittance`.<br>**Rating:** Z87+ per Arbill and Airgas extracts (UNVERIFIED). `safety.z87` is left as it is (plan step 7): no readable primary page states the OG110AF marking, and the camera mount and tether clips still ride on the protector (modified PPE). | [G2 A product page](https://www.evenrealities.com/products/g2-a) (read); `data/lofi-parts.yaml#mcr-safety-og110af` | **First measurements M12** (fit, side gaps), **M7** (mass), **M13** (T), **M26** (marking) |
| f | Camera aim angle | **Design setting:** the mount holds the camera's optical axis **10° ± 2°** below the protector's temple line (drawing value, section 6 step 5).<br>**Basis:** Sprague et al. 2015 pitched the head-mounted scene cameras of their everyday-task gaze study 10° down "to maximize the field of view that was common to the tracker and cameras". Their eye-in-head vertical version had an SD of 8.0° and rarely exceeded about 15°.<br>**Coverage:** with the 41° vertical field, a 10° pitch keeps fixations from 10.5° above to 30.5° below the head's straight-ahead axis in frame. That covers ±15° of vertical version, except upward gaze beyond 10.5°.<br>**Open:** how far bench gaze at 30-50 cm sits below the head axis is not sourced. If it sits much lower, the model's `in_view` of 0.85 is optimistic. A temple camera also has parallax (model note: 0.88 at 400 mm, 0.86 at 300 mm for a 70 mm offset). | [Sprague et al. 2015, PMC4507831](https://pmc.ncbi.nlm.nih.gov/articles/PMC4507831/) (read via the PMC OAI API); `data/sensing-compute-power.yaml#rpi-camera-module-3.camera_vfov_deg`; `assistant/sim/model.yaml#in_view` | Derived design setting (grade 0.5).<br>Coverage at the bench → **M20** (0 / 10 / 20° against an overhead reference camera). |
| g | Voice in hangar noise (R-SNS-4) | **Rev 1.1 derives 63.8 dBA** (rev 1 claimed 75 dBA on an ASSUMED 10 cm mouth-to-mic distance). This is an honest regression: R-SNS-4 credit falls from 1.00 to 0.25.<br>**Speech level at 1 m:** V3 = 0.36 N + 40.2 dB, fitted over 65-85 dBA of background N (NASA CR-3547 Fig. 14).<br>**Spectrum:** ANSI S3.5 raised-effort one-third-octave shape.<br>**Own-voice gain at a glasses-frame microphone:** +14 dB at or below 1 kHz, +4 dB to 6.3 kHz, 0 dB at 8 kHz re 1 m (arXiv 2403.19217, an 8-mic research frame, not the G2).<br>**Weighting:** IEC 61672 A-weights.<br>**Threshold:** +10 dB SNR, where keyword spotters "perform satisfactorily under moderate noise (~10dB range)" (arXiv 2109.07930). The paper says this of noise-trained networks (Fig. 4), and its SNR is an unweighted digital-mix SNR; clean-trained networks lose about 10 points at +10 dB (Fig. 1).<br>**Result:** SNR_A = 50.8 − 0.64 N. That is +9.2 dB at 65 dBA, +2.8 dB at 75 dBA, and +10 dB at 63.8 dBA (66.1 dBA with +14 dB in every band).<br>**Not counted:** the G2's own 4-mic processing gain and the microphone position, neither published.<br>**Sim effect:** the BSC procedures (65 dBA) now sit over the ASR limit in the simulator; the hangar (85) and ramp (95) did before too. | params `audio.asr_noise_dba` (full citation chain: NASA NTRS 19820014927, Google `sii.py`, arXiv 2403.19217, python-acoustics IEC 61672 table, arXiv 2109.07930) | Not a bound. The G2's unpublished array gain would raise it. The +10 dB threshold (below M19's 95% criterion for clean-trained networks) and A-weighted rather than broadband SNR in low-frequency hangar noise would lower it.<br>**M19** measures accuracy at 60/65/75/85 dBA. |

### 2d. RAM budget for the Pi 5 2 GB (plan step 2b)

The 2 GB board is used only because the sourced items fit with at least 30% of RAM free. 2 GB = 2,147 MB (2^31 B).
MemTotal on the board is lower than 2,147 MB (firmware and kernel reservations, not published); M28 checks against
MemTotal. Units: 177 MiB = 185.6 MB.

| Item | MB | Basis | Source and grade |
|---|---|---|---|
| Raspberry Pi OS Lite (64-bit) at idle | 266 | Highest of the secondary figures found: 266 MB used (720 MB available) on a 1 GB Pi 5 in command-line mode; another gives 177 MiB. No official figure. | UNVERIFIED, CONFLICT: search extracts of https://magazine.raspberrypi.com/articles/make-your-ram-go-further-raspberry-pi-os-memory-optimisation-tips and https://www.fast.io/resources/openclaw-raspberry-pi-os-lite-headless-setup-agent/ (seen 2026-12-04) |
| PP-OCRv5 mobile (ncnn) peak | 335.7 | Peak memory on a complex image, Raspberry Pi 4B, fp32, 768 px detection limit, text-line classifier on: "PP-OCRv5 \| 387.05 ms / 98.95 MB \| 6740.93 ms / 335.7 MB". The current README of the same repo moved the benchmark to x86: 106.1 / 292.2 MB. A different ncnn port from the Qengineering build the design runs; Qengineering publishes no RAM figure. **Valid only at det `max_side_len` 768:** OCR runs on crops of at most 768 x 768 px (section 6 step 4); full-frame detection at 4608 px (36x the pixels) is not budgeted. | read: https://raw.githubusercontent.com/avafly/paddleocr-ncnn-cpp/611e5bf8a3551917c832b524a4968991905c6756/README.md (figures); https://raw.githubusercontent.com/avafly/paddleocr-ncnn-cpp/611e5bf8a3551917c832b524a4968991905c6756/config.json (`"max_side_len": 768`, `"fp16": false`, classifier `"enable": true`; read by the cycle-2 fixer) |
| Picamera2 full-resolution buffers, 2 | 95.6 | Derived: per buffer, 4608 x 2592 x 3 B (BGR888 main) = 35.83 MB + 4608 x 2592 x 1 B (Pi 5 packed raw) = 11.94 MB = 47.8 MB. Two buffers let one be processed while the next fills. Picamera2's video configuration defaults to six buffers in XBGR8888 (4 B/px, `create_video_configuration`); six such full-resolution buffers are 6 x (47.78 + 11.94) = 358.3 MB. | derived from `data/sensing-compute-power.yaml#rpi-camera-module-3.res_h_px`, https://raw.githubusercontent.com/raspberrypi/picamera2/main/picamera2/picamera2.py (read) and rpicam-options-common.adoc (raspberrypi/documentation, read) |
| zxing-cpp binarised image | 11.9 | One byte per pixel (`using data_t = uint8_t`) at 4608 x 2592; a lower bound (downscaled passes add smaller copies) | read: https://raw.githubusercontent.com/zxing-cpp/zxing-cpp/master/core/src/BitMatrix.h |
| **Sum, 2 buffers** | **709** | **1,438 MB free = 67%** | |
| Sum, 6 XBGR8888 buffers | 972 | 1,175 MB free = 55% | |

- **Not published, so not in the sum:** Python, numpy, Picamera2 and libcamera runtime; the firmware and kernel CMA
  reservation; zxing's working set beyond the bitmap; the engine and socket app.
- **Margin:** the 30% rule allows up to 1,503 MB used. The unpublished items would have to exceed **794 MB** (2 buffers)
  or **531 MB** (6 buffers) to break it.
- **First measurement M28** (section 8) runs the full stack on the delivered 2 GB board.
- **Fallback if M28 fails:** the 4 GB board (`data/lofi-parts.yaml#rpi-5-4gb`, $110 PiShop, $130 Adafruit). The BOM
  would be $973.82-993.82, but the worst case would be $1,014.90, over the $975 order-safe line. So a failed M28
  re-opens the budget review; it is not a silent swap.

## 3. Trade table

| Option | Display | Camera at 2 mm / 40 cm | Compute and text path | Vendor cloud in display path | BOM (excl. phone) | Verdict |
|---|---|---|---|---|---|---|
| **A. Chosen:** G2 A + Camera Module 3 over LAN extender + Pi 5 2 GB CPU + Android relay + Haiku crops | 576 x 288 canvas, 27.5°, 1,200 nits, T 0.88 with protector, 36 g | 20.0 px full-res, autofocus 10 cm, 14.35 fps | Pi 5 CPU OCR 250 ms; Android app → BLE | No (enterprise SDK; first-party statement) | **$941.32** (worst $970.15) | Meets budget with the order-day buffer, label_px and latency. Head mass 132.2 g (target 130). Not ethanol-cleanable. No hot swap. Depends on enterprise enablement of a retail G2 A (M27) and on M28 (RAM). |
| A-fallback (only if M27 fails): G2 A + Even Hub SDK instead of the enterprise SDK | same glasses; Even Hub canvas also 576 x 288 (`data/cots-display-glasses.yaml#even-hub-sdk`) | as A | apps run inside the Even consumer app on the phone (TypeScript, `.ehpk` packages) | Not documented: whether the Even app or a vendor cloud sits in the runtime path is open (Q1) | as A ($0 SDK) | Keeps the hardware if enterprise access is refused; kill fact (a) would then be open again. |
| **B. G2 A + Arducam B0471 16 MP IMX519 USB 3 UVC camera straight to the Pi** (no extender) | as A | **20.5 px** at full resolution (4656 px / 65° H = 71.6 px/deg; 16.9 px at 3840 x 2160, 10.2 px at 2320 x 1748). Motorised focus, "10cm-∞" (product page, extract; a datasheet extract says "Default Focus Range 3m~∞"). **9 fps** at 4656 x 3496 YUY2 (docs; the product page says 8, CONFLICT), so capture ≥ **111 ms** (one frame; capture latency not published) against 70 ms, giving about 584 ms fast path. Blur with a 4 ms shutter: 0.14 (passes R-SNS-3). | as A. **USB current: 1.48 W max / 5 V = 296 mA**, plus the cooler fan on the same 600 mA limit (official case fan 60 mA typical): about 356 mA ≤ 600 mA. Must sit on a USB 3 port: on USB 2 the docs list only 1280 x 720 at 10 fps (about 5.6 px). | No | **$129.99** (extract; struck-through $144.99). Replaces CM3 + U6248 + cable ($90.69 order, $95.43 worst): BOM **$980.62** (+$39.30), worst **$1,004.71-1,019.71** (+$34.56 to +$49.56). **Mass not published:** the product page's 0.1 kg is the boxed product with a 1 m cable and a tripod adapter. | **Not adopted.** It meets R-SNS-1, R-SNS-2 (at 0.5 evidence) and R-SNS-3, and stays within the USB limit. It **fails two criteria:** it raises the worst case over $975 instead of lowering it, and it would turn the sourced 4 g camera-mass leaf into an ASSUMED module mass. A smaller head-mass claim cannot be made without that mass. Sources: `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`; [Arducam USB3 UVC docs](https://docs.arducam.com/UVC-Camera/USB3-UVC-Camera-Kit/Introduction/) (read). |
| B2. As B with the Arducam B0290 16 MP IMX298 USB 2 camera | as A | 22.2 px (4656 px / 60° H) and 10 fps MJPG at full resolution, but **both figures come only from an HTML-commented (hidden) block** of the USB2 UVC selection guide. The rendered table says autofocus, "5cm-infinite"; the hidden block says 0.1 m. Max 200 mA at 5 V. | as A; 200 mA + fan within 600 mA | No | $49.99 Arducam, $64.99 RobotShop, $89.99 Newegg (all extracts; highest $89.99). Worst case about **$964.71** (−$5.44). | **Not adopted.** It would lower the worst case, but its resolution and field are not on any rendered page (UNVERIFIED at best) and its module mass is not published (a new ASSUMED leaf). Re-evaluate if Arducam publishes the specs and a mass, or after weighing one (a follow-up). |
| B3. As B with the Arducam B0474 12 MP IMX708 USB 3 camera (the UVC version of the Camera Module 3 sensor) | as A | **20.0 px** if its full mode is 4608 px wide (4608 x 2592 at 10 fps per a search extract; the docs page has no B0474 mode table) at 66° H; motorised focus (docs, read) | as A; **1.36 W max / 5 V = 272 mA** + fan within 600 mA; USB 3 port | No | **$144.99** (UNVERIFIED extract). BOM $995.62, worst **$1,019.71** | **Not adopted:** dearer than B0471 and above $975 at the worst case; module mass not published. Sources: `data/lofi-parts.yaml#arducam-b0474-imx708-usb3`; [Arducam USB3 UVC docs](https://docs.arducam.com/UVC-Camera/USB3-UVC-Camera-Kit/Introduction/) (read: "B0474 YUY2 IMX708 12MP USB 3.2 Gen 1&Type-C Stock Lens 75°(D)x66°(H)x41°(V) Motorized Focus 5 V +/- 5% Max: 1.36W"). |
| C. Rokid Glasses all-in-one (camera + display) | green mono 480 x 398, 23° (UNVERIFIED), 49 g | 12 MP, 109° (UNVERIFIED, may be diagonal): about 10-11 px if the sensor is about 4,000 px wide (ASSUMED). Continuous-stream fps undocumented | Apps run on the phone (CXR-M SDK, docs mostly in Chinese) | Not documented | $599 + protector + retainer ≈ $616 | Fails label_px. Camera stream access unclear. |
| D. Brilliant Labs Frame + phone-free Linux host | monocular micro-OLED + prism, 640 x 400, 20° (UNVERIFIED) | 720p camera (OV09734): too few pixels at the 40 cm label distance | Python BLE host, no phone | No | $349 + Pi + bank... | Monocular. Production status unconfirmed. Camera far short of label_px. |
| E. Option A + Raspberry Pi AI HAT+ 13 TOPS for local detection | as A | as A | Hailo-8L, YOLO11s 91.9 fps at batch 1 (x86 host figure) | No | $941.32 + $70 (UNVERIFIED launch price) = $1,011.32 | Over budget. CPU OCR already meets R-AI-1. Revisit if count or zone must run offline. |

Sources: `data/cots-display-glasses.yaml#rokid-glasses`, `#brilliant-labs-frame`, `#even-realities-g2`;
`data/sensing-compute-power.yaml#rpi-ai-hat-plus-13`; `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`. B0290: the
USB2 UVC docs at https://docs.arducam.com/UVC-Camera/USB2-UVC-Camera-Kit/Specs-and-Selection-Guide/ (read, including
the commented-out block), with prices from search extracts.

## 4. Power tree, retention and cable list

```
Baseus EnerFill FC41 (73 Wh UNVERIFIED, 100 W)              [pocket, ~430 g]
 └─ built-in USB-C cable, 5 V 3 A ─> Raspberry Pi 5 2 GB    [belt pouch]
      ├─ FAN header ─> Active Cooler                         0.3 W (UNVERIFIED proxy: official case fan 60 mA x 5 V);
      │                                                      shares the Pi's 600 mA USB current limit
      ├─ Pi SoC + RAM + Wi-Fi + BLE                          4.0 W bare-board typical, not an OCR load (M16)
      └─ CAM/DISP 0 ─ 200 mm FFC ─> Arducam Rx board ─ LAN ─> Tx board ─ 8 cm FFC ─> Camera Module 3
                                                            1.0 W extender (ASSUMED; M17) + 1.25 W camera (250 mA x 5 V)
         Rx/Tx board feed: through the FFC, the GPIO header or USB? Not published (a Botland extract says the Rx board
         uses a row of GPIO pins; M17). A GPIO 5 V or USB feed adds to the node load, and a USB feed counts against the
         600 mA limit.
Even G2 A: own battery, "up to 2 days", charged in its case (vendor page).    Phone: own battery.
Sum of items: 6.55 W → runtime 9.0 h at 0.81 conversion (UNVERIFIED proxy from other banks; M15).
Ceiling: 5 V x 3 A = 15 W → runtime ≥ 3.9 h. Quote runtime as 3.9-9.0 h until M16.
```

### No hot swap in rev 1.1 (power.hot_swap = false)

Plan step 4 allows hot swap only if the worst-case BOM plus the cheapest ≥ 65 W charger is ≤ $975. It is not:

| Item | $ | Source |
|---|---|---|
| Worst-case BOM (section 5) | 970.15 | every line at its highest price seen |
| Cheapest ≥ 65 W USB-C PD charger seen: Ugreen Nexode Air 65 W | 21.49 | UNVERIFIED: search extract of https://pcworld.com/article/3186086/ugreen-tiny-65w-gan-charger-is-22-now-and-it-comes-with-a-fast-cable.html (undated deal, seen 2026-12-04) |
| **Total** | **991.64** | > $975 |

Other 65 W chargers seen (search extracts, stock not confirmed): Anker 65 W 3-port $22.79 (Amazon deal,
https://www.androidauthority.com/anker-65w-3-port-usb-c-charger-deal-3720477/); Anker 65 W GaN Prime 3-port $23.99
(Target). The cycle-1 figure was StarTech 65 W GaN, $26.37 (Staples).

Three reasons stand even if headroom appears:

1. **The charger is a part.** Baseus says stable pass-through needs at least 65 W at the input, and an input under 30 W
   can interrupt high-power outputs (search extract).
2. **Nothing is swapped.** The pack never leaves the Pi; the procedure is a mains-tethered top-up in place. On the ramp
   or the hangar floor there is usually no outlet within cable reach, so the 3.9-9.0 h runtime must cover the task
   anyway. Swapping the single pack reboots the Pi.
3. **Unproven.** Raspberry Pi's note that USB-PD renegotiation "happens seamlessly" is about plugging another device
   into a multi-port supply's *outputs*. It is not about a charger at a power bank's *input* (power-supplies.adoc).

Upgrade path: once the worst case plus the charger is ≤ $975, buy the 65 W charger and pass **M18**. M18 is 20
plug/unplug cycles of the charger at the FC41 input under OCR load, with no reboot and no under-voltage entry in the
kernel log (the Pi flags < 4.63 V). Only then set `power.hot_swap` true, scoped to "at a bench with mains".

### Retention and head mass (R-SAF-4, R-WER-1; plan step 5)

Rev 1 had 144 g against the 130 g target. Head mass is the sum of the `mass.head` leaves.

| Option | Head mass | Price effect | FOD consequence (R-SAF-4) | Decision |
|---|---|---|---|---|
| Rev 1: one Croakies on the G2 and one on the protector | 144 g (retainers 2 x 14.2 g, CONFLICT high side) | +$10 vs rev 1.1 | Each eyewear is retained independently by its own cord. If either slips off the head it hangs on its cord. | Replaced: worst case $980.15 > $975 with it. |
| **Rev 1.1 (adopted): one Croakies on the protector; the G2 held to the protector by two printed PETG tether clips** | **132.2 g** (−14.2 g retainer, +2 g clips, ASSUMED; M9) | −$10 (worst case $970.15) | The protector is retained by its cord. The G2 is retained only through the clips. Each clip is captive on a protector temple (a closed printed loop, not a hook) and grips the G2 temple behind the hinge. The G2 can fall free only if **both** clips release; one clip alone still holds it to the retained protector. When the protector is taken off, the G2 comes off with it. Residual risk: a clip cracks, or the G2 temple slides out of a clip under a sideways knock. Acceptance is **M23** (both clips, then one clip, shake and pull tests) plus a clip check at every donning. `safety.retained` stays true but is **ASSUMED (grade 0) until M23 passes**: the cited cord now holds only the protector, and the clips are unbuilt and untested. | **Adopted.** |
| A lighter retainer: Chums Orbiter stainless-steel retainer | not published | $11.99 at Best Buy (search extract), +$1.99 | Same as the rev 1.1 cord: one retained protector plus clips. | **Rejected:** no sourced mass and dearer. No retainer for thin temples with both a price and a mass was found. |
| Option B camera (section 3) | unknown: removes the 15 g Tx board (ASSUMED) and the extender, adds an unweighed USB module and a USB cable | +$39.30 BOM | Unchanged for the eyewear. The USB plug at the Pi becomes the breakaway, and a heavier module on the protector temple loads the one retainer more. | **Rejected** (section 3). |

Mass is still 2.2 g over the target (credit 0.98). Four of the seven entries are ASSUMED (protector, Tx board, mount
and clips, cable share; M7-M10), and the retainer is a conflicting retailer figure at its high side (M11). If the
protector weighs the 59 g of its shipping listing, head mass is about 148 g.

### Cable list (every cable is a BOM line or part of one)

| # | From → to | Cable | Length | BOM line |
|---|---|---|---|---|
| C1 | Camera Module 3 → Arducam Tx board | 15-pin ribbon (kit) | 8 cm (CM3 kit listing; U6248 length not published) | 6 (Arducam kit) |
| C2 | Tx board → Rx board | LAN cable (kit, 1 m CAT5E per Arducam's CSI-to-LAN kit doc), clipped at the collar | 1 m (kit allows up to 15 m) | 6 |
| C3 | Rx board → Pi 5 CAM/DISP 0 | 22-pin mini to 15-pin FFC | 200 mm (UNVERIFIED; every official length ≤ 500 mm) | 7 (bought because the U6248 FPC contents are not documented) |
| C4 | FC41 → Pi 5 USB-C | built-in USB-C cable of the bank | length not stated in any source seen; if it does not reach the pouch from the pocket, add a 5 A-rated USB-C cable line, priced on order day (not in the BOM; M10) | 8 (FC41) |
| C5 | Active Cooler → Pi 5 FAN header | fan lead (part of the cooler) | built in | 3 |
| — | Phone ↔ G2 and phone ↔ Pi | BLE and Wi-Fi, no cable | — | — |

Mounts, straps and protector, all BOM lines:

- printed PETG camera and Tx mount, two G2 tether clips and the cable clips (line 11);
- one Croakies Terra retainer, on the protector (line 10);
- MCR OG110AF protector (line 9);
- Condor pouch (line 12).

**Breakaway (design requirement, checked in M10).** The 1 m LAN cable runs from the temple to the belt and can snag on
aircraft structure. A snag must never pull the protector off. The RJ45 plug must pull out of the Tx board (or out of a
collar clip) before the protector moves; the printed collar clip holds the cable by friction only.

**Open risk:** 1 m of LAN cable from the temple to the belt is tight for a tall user bending over a bench (M10). A
longer standard LAN cable is supported by the kit but has no sourced price this cycle.

## 5. BOM, worst case, order sheet and order-day checklist

### 5a. BOM summary (designs/lofi/bom.csv)

| Line | Part | Qty | Unit $ | Price evidence | Grade | Head-worn |
|---|---|---|---|---|---|---|
| 1 | Even Realities G2 A | 1 | 599.00 | Even product page, read | 1.0 | yes |
| 2 | Raspberry Pi 5 2 GB | 1 | 77.50 | PiShop, extract (equal to the official list price, read) | 0.5 | no |
| 3 | Active Cooler | 1 | 12.95 | PiShop, extract | 0.5 | no |
| 4 | A2 microSD 32 GB | 1 | 24.95 | PiShop, extract | 0.5 | no |
| 5 | Camera Module 3 | 1 | 29.25 | Adafruit, extract | 0.5 | yes |
| 6 | Arducam LAN extension kit U6248 | 1 | 58.74 | RobotShop US, extract (tariffs included) | 0.5 | Tx board yes |
| 7 | Pi 5 camera cable 22-15 pin | 1 | 2.70 | Adafruit, extract | 0.5 | no |
| 8 | Baseus EnerFill FC41 20K 100 W | 1 | 79.99 | Baseus regular price, extract | 0.5 | no |
| 9 | MCR Safety OG110AF OTG protector | 1 | 7.00 | MCR shop, extract | 0.5 | yes |
| 10 | Croakies Terra System retainer | **1** | 10.00 | REI, extract (cycle 1; not re-checked) | 0.5 | yes |
| 11 | Polymaker PETG 1 kg | 1 | 19.99 | Staples, extract | 0.5 | spool no; printed parts yes |
| 12 | Condor Gadget Pouch | 1 | 19.25 | Evike, extract | 0.5 | no |
| | **Total** | | **941.32** | 64% of dollars read at 1.0 (scorer: 0.82) | | |

No BOM price carries a CONFLICT. The cycle-1 conflicts are settled in the records:

- **Active Cooler:** $5 is the 2023 launch list price (raspberrypi.com launch post, read), not a current US retail
  price.
- **SD card:** no US retailer showed $9.95 on 2026-12-04.

Headroom under the hard $1,000 limit: **$58.68** at order prices, **$29.85** at the section 5b worst case ($19.11 under
the plan's literal rule).

Cycle-2 fix: line 2 moved from Seeed ($85.25, read, grade 1.0) to PiShop ($77.50, extract, grade 0.5). Plan step 2b
asks for the cheapest in-stock Pi 5. No reseller shows stock for certain; PiShop sells at the official list price, and
Seeed's page says "Shipping and duties calculated at checkout". The move lowers R-BUD-1 evidence from 0.86 to 0.82, an
honest regression: the order source is chosen for the buyer, not for the evidence grade.

### 5b. Worst case: every line at the highest price seen (≤ $975 under this section's rule)

The rule (also in the `data/lofi-parts.yaml` header):

- Per line, take the highest US price seen for the same SKU. A source counts if it is the maker, an authorised reseller
  or a first-party US retailer, in stock or not.
- Excluded, each named below: a different SKU (other colour, end size, pack or product line); a third-party or
  rebranded marketplace listing, with or without a current price; a listing whose seller is not shown; a non-US price; a
  bulk minimum order.
- **This rule is narrower than plan step 2c**, which says "every line at the highest price any of your sources shows for
  it". The cycle-2 item report lists it as a rule change for the integrator to rule on. **Acceptance 1 holds only under
  this rule**; under the literal rule the worst case is $980.89 (sensitivity below).

| Line | Order price | Highest price seen | Where | Seen but excluded (reason) |
|---|---|---|---|---|
| 1 G2 A | 599.00 | 599.00 | Even (read) | $758, $828 and $948 offers on the same page are bundles (different SKUs) |
| 2 Pi 5 2 GB | 77.50 | **85.25** | Seeed (read; duties shown at checkout not included) | Newegg $95.99 via a Klarna price-comparison extract, seller not shown (+$10.74 if counted); Newegg $89.99 on a garbled category-page extract (lower) |
| 3 Active Cooler | 12.95 | **15.00** | SparkFun (extract) | Seeed $5.00 with a 400-unit minimum order (bulk) |
| 4 SD card | 24.95 | 24.95 | PiShop, SparkFun (extracts) | — |
| 5 Camera Module 3 | 29.25 | **33.99** | Micro Center (extract; listing about 1,365 days old, counted to stay conservative) | — |
| 6 U6248 | 58.74 | 58.74 | RobotShop US (extract) | Newegg $88.99 (https://www.newegg.com/p/3C6-02VD-009A9, an up-to-10 m kit, a different SKU); The Pi Hut GBP 60 (not US); the Arducam $49.99 posts (?p=95847, ?p=81345) return the home page when fetched, so no Arducam price was read |
| 7 Camera cable | 2.70 | 2.70 | Adafruit (extract) | — |
| 8 FC41 | 79.99 | 79.99 | Baseus regular (extract) | Newegg $103.99 (cycle-1 figure): cycle 2 found only third-party or rebranded listings with no current price |
| 9 OG110AF | 7.00 | **18.29** | Quill (extract) | — |
| 10 Croakies x 1 | 10.00 | 10.00 | REI 174104 (cycle-1 extract, indexed as "Terra XL") | Zoro "Terra System Extra Large, Assorted" $31.29: unit (one cord or an assortment) and end size not shown (+$21.29 if counted); Ecology Sports XXL ends $16.00 (other end size); Target 12-inch Terra $9.95 (lower) |
| 11 PETG 1 kg | 19.99 | **22.99** | PolyLite PETG wholesale list (extract): a different SKU with a $1,000 minimum order, counted conservatively; the only same-SKU price seen is $19.99 | Newegg $45.52, the Clear colour from marketplace seller KulievFrame (other colour and line) |
| 12 Pouch | 19.25 | 19.25 | Evike, maker's minimum advertised price (extract) | other colour SKUs, $23.95 and $26.75 (sold out) |
| **Total** | **941.32** | **970.15** | | ≤ $975 under this section's rule, with $4.85 to spare. Not under the literal rule (below). |

How it got under $975 (plan step 2c):

- The 2 GB board was the main step: $85.25 instead of $130 at the worst case, −$44.75.
- Then the cut order:
  - **Pouch:** no cut. No cheaper pouch of at least 140 x 102 x 64 mm was found.
  - **Retainers:** 2 → 1, −$10. This took the worst case from $980.15 to $970.15.
  - **PETG spool:** not needed. No smaller spool was found anyway.
- With the 4 GB board the worst case would be $1,014.90.

**Sensitivity to the exclusions (worst case under other readings):**

| Reading | Worst case | Against $975 |
|---|---|---|
| This section's rule | $970.15 | meets, $4.85 to spare |
| Plan step 2c literal rule: also the Newegg Pi 5 2 GB $95.99 (same item, seller not shown); the Zoro Croakies unit is unresolved and not counted | $980.89 | over by $5.89 |
| As above, with the Zoro Croakies $31.29 counted as the same SKU | $1,002.18 | over, and over $1,000 |
| Also the Newegg Clear PETG $45.52 (other colour, marketplace) | $1,024.71 | over |
| Every listing of any variant seen (adds Newegg FC41 $103.99 with no current price, the Newegg 10 m U6248 kit $88.99 and the $26.75 pouch colour) | $1,086.46 | over |

The cut order of plan step 2c (pouch, retainers, PETG spool size) has no further sourced cut: no cheaper pouch of the
size was found, one retainer is the minimum that retains the protector, and no smaller PETG spool is sold. So if the
integrator rules that seller-unknown or marketplace listings count, acceptance 1 is not met. The answer then is the
order-day re-price of section 5d against the hard $1,000 line, not a narrower rule written after the fact (Q15).

### 5c. Order sheet

No vendor showed a lead time. "Extract" means a search-engine extract of the page, not the page. Row 10's price is a
cycle-1 scout extract that cycle 2 did not re-check.

| Line | Vendor | SKU | URL | Qty | Unit $ | Seen | Read / extract | Stock shown | Lead time |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Even Realities | G2 A, 48-23, plano lenses | https://www.evenrealities.com/products/g2-a | 1 | 599.00 | 2026-12-04 | read (schema.org Offer, priceValidUntil 2026-12-31) | InStock | not shown; shipping $15 (not in BOM) |
| 2 | PiShop.us | SC1110 (Pi 5 2 GB) | https://www.pishop.us/product/raspberry-pi-5-2gb/ | 1 | 77.50 | 2026-12-04 | extract (equal to the official list price, read on raspberrypi.com) | not shown (stock fallback: Seeed, section 5d step 2) | not shown |
| 3 | PiShop.us | SC1148 | https://www.pishop.us/product/raspberry-pi-active-cooler/ | 1 | 12.95 | 2026-12-04 | extract | not shown | not shown |
| 4 | PiShop.us | Raspberry Pi A2 SD card 32 GB (shop SKU not in the extract; variant to confirm, section 5d step 3) | https://www.pishop.us/product/raspberry-pi-sd-card-32gb/ | 1 | 24.95 | 2026-12-04 | extract (page shows $19.95 and $24.95; the higher is taken) | not shown | not shown |
| 5 | Adafruit | 5657 | https://www.adafruit.com/product/5657 | 1 | 29.25 | 2026-12-04 | extract | in stock (extract) | not shown |
| 6 | RobotShop (US) | Arducam U6248 | https://www.robotshop.com/es/products/kit-de-extension-de-cable-arducam-para-modulos-de-camara-rpi-serie-v1-v2-hq-arducam | 1 | 58.74 | 2026-12-04 | extract (sale price, US tariffs included) | not shown | not shown |
| 7 | Adafruit | 5818 | https://www.adafruit.com/products/5818 | 1 | 2.70 | 2026-12-04 | extract | not shown | not shown |
| 8 | Baseus | EnerFill FC41 20,000 mAh 100 W | https://baseus.com/products/enerfill-fc41-digital-display-power-bank-20000mah-100w | 1 | 79.99 | 2026-12-04 | extract (regular price) | not shown | not shown |
| 9 | MCR Safety shop | OG110AF | https://shop.mcrsafety.com/products/og110af-law-otg-clear | 1 | 7.00 | 2026-12-04 | extract ("Regular price $7.00 / Pair") | not shown | not shown |
| 10 | REI | 174104 (end size to confirm against the OG110AF temple, M12) | https://www.rei.com/product/174104/croakies-terra-system-eyewear-retainer | 1 | 10.00 | 2026-12-04 (cycle-1 scout) | extract (not re-checked in cycle 2) | not shown | not shown |
| 11 | Staples | PB05003 (Staples product 24795084) | https://www.staples.com/polymaker-petg-filament-1-75mm-1kg-grey-pb05003/product_24795084 | 1 | 19.99 | 2026-12-04 | extract | not shown | not shown |
| 12 | Evike | 27565 (MA26, black) | https://www.evike.com/products/27565/Condor-Tactical-Gadget-Pouch-Color-Black/ | 1 | 19.25 | 2026-12-04 | extract | not shown | not shown |
| | | | | | **941.32** | | 1 read, 11 extracts | | |

Nine vendors. Lines 2-4 now share one reseller (PiShop) and lines 5 and 7 share Adafruit. Shipping and sales tax are not
in the BOM; only the G2's $15 shipping is known (Q14).

### 5d. Order-day checklist

**Rule: re-price every line on order day. If the total exceeds $1,000, take the named substitutes in the listed order
until it is ≤ $1,000. If it still exceeds $1,000 after S8, do not order.**

1. Open each order-sheet URL on the order day. In a dated copy of the order sheet, record each line's price, stock and
   lead time and each vendor's shipping, then sum the twelve lines. If a Raspberry Pi line costs less landed (price plus
   shipping) at a reseller already in the order, move it there.
2. Line 2 is the Pi 5 **2 GB** (PiShop SC1110). If PiShop is out of stock, buy Seeed 102111005 ($85.25, read; limit 1
   per account) and add the duties Seeed shows at checkout to line 2 before summing. Do not change to the 4 GB board
   without a failed M28 and a budget review (section 2d).
3. Line checks before ordering:
   - line 4: confirm on the page which variant (32 GB unprogrammed or pre-programmed) is $19.95 and which is $24.95, and
     order the 32 GB A2 card;
   - line 6: open https://www.arducam.com/?p=81345 and the Arducam store; if U6248 is sold there for the US at a price
     the page shows, record it (no Arducam price is entered until it is read);
   - line 10: confirm the Terra System end size (regular, XL or XXL) that fits the OG110AF temple (M12) and re-price it.
4. If the total is ≤ $1,000, order and keep the copy as the BOM evidence. Otherwise take substitutes in this order,
   re-summing after each:

| Step | Line | Substitute (same part, other source or variant) | Price seen 2026-12-04 | Saves vs order price |
|---|---|---|---|---|
| S1 | 8 FC41 | Baseus sale price, or Amazon US "from $53.99" (search extracts) | $59.99 / $53.99 | $20.00-26.00 |
| S2 | 2 Pi 5 2 GB | SparkFun, only if the page confirms $70.00 in stock (search extract of https://www.sparkfun.com/raspberry-pi-5-2gb.html; below the $77.50 list, probably stale) | $70.00 | $7.50 |
| S3 | 11 PETG | Staples white Polymaker PETG, same line, other colour (search extract) | $18.99 | $1.00 |
| S4 | 5 Camera Module 3 | CanaKit (cycle-1 extract) | $26.95 | $2.30 |
| S5 | 7 camera cable | Drop the line if the U6248 box contains a 22-to-15-pin FPC: order line 6 first and read its packing list | $0 | $2.70 |
| S6 | 3 Active Cooler | CanaKit (https://www.canakit.com/raspberry-pi-5-active-cooler.html) | $11.95 | $1.00 |
| S7 | 9 OG110AF | Zoro (https://www.zoro.com/mcr-safety-law-otg-safety-glasses-anti-fog-clear-lens-gray-frame-frameless-og110af/i/G5047507) | $6.55 | $0.45 |
| S8 | 4 SD card | PiShop $19.95 variant, only if it is the same 32 GB A2 card (step 3) | $19.95 | $5.00 |
| — | — | S1-S8 together | | $39.95-45.95 |

All substitute prices are search extracts. Re-price each substitute too before using it. Lines 1, 10 and 12 have no
cheaper same-SKU source seen; line 6 may have an Arducam direct listing (unread, step 3).

## 6. Build steps and tools

Tools (shop tools, not parts; not priced):

- FDM 3D printer with PETG settings (owned or makerspace);
- flush cutters, small Phillips screwdriver;
- digital calipers, kitchen scale (0.1 g);
- USB-C inline power meter, lux meter;
- a phone with slow-motion video, or a photodiode and scope (for M1);
- a laptop with Raspberry Pi Imager and Android Studio.

1. Flash 64-bit Raspberry Pi OS Lite (Bookworm) to the A2 microSD. Fit the Active Cooler (push pins, fan lead to the
   FAN header). Run M28 (RAM) once the software of step 4 is installed.
2. Connect the Rx board to CAM/DISP 0 with the 200 mm cable (or the kit's FPC, if the box has one; order-day S5). Then
   connect Camera Module 3 → 8 cm ribbon → Tx board, and Tx → Rx with the LAN cable.
3. Run `rpicam-hello --list-cameras`. Expect imx708 with a 4608 x 2592 mode. Record fps and drops through the kit (M3).
4. Install PaddleOCR v5 ncnn (Qengineering build), zxing-cpp and the `assistant/` engine.
   - Capture full-resolution stills or crops with Picamera2, with two buffers and the shutter capped at 4 ms.
   - Run OCR only on stable crops of at most 768 x 768 px, the configuration behind the RAM figure (section 2d). Never
     run text detection on the full 4608 px frame: that is 36x the pixels, unbudgeted in RAM and, tiled at 768 px,
     about 24 detect passes, which would break the 543 ms R-AI-1 path.
   - How the label crop is located is not yet designed (Q16). Candidates: a box anchored on a 2D code that zxing-cpp
     finds in the full frame, or a fixed central crop on a "look at the label" cue. M5 measures the localisation hit
     rate and M20 the coverage.
5. Print the mount and clips in PETG. They need no fasteners and no consumables. Drawing values:
   - **camera pitch:** the optical axis sits **10° ± 2°** below the protector's temple line, set by a printed 10° wedge
     (kill fact f; checked with a phone inclinometer against the temple line, M20);
   - **camera mount:** it clamps to the OG110AF right temple by a printed snap clip, with no drilling or heating of the
     protector and no contact with its lens. The camera board sits on four printed pegs through its M2 mounting holes
     under a snap-on lid. The Tx board slides into a printed slot (if the kit ships M2 screws, they may replace the
     pegs). The mount includes strain relief for the 8 cm ribbon;
   - **G2 tether clips (2):** each is a closed printed loop around one protector temple, with a friction slot that grips
     the G2 temple behind its hinge. Size the slot from the G2 temple thickness measured in M12. No adhesive is used,
     and the clip must not press on the G2 lenses or hinge;
   - **cable clips:** printed friction clips hold the LAN cable behind the ear and at the collar (breakaway, section 4).
   Weigh the prints (M9). Zip ties are not used: they would be a part.
6. Enterprise access:
   - Register an Even developer account (developer portal). Each account includes three free device licences for
     development and testing (Even SDK announcement, read 2026-12-04). Issue the signed licence export for the G2's
     serial number.
   - Build the Android app from the SDK's Kotlin controller. It does scan → connect → `G2AuthEvent.ready` → create a
     text container → `updateText`, and it turns on the microphone with `audioControl`.
   - Run **M27**: if the retail G2 A does not advertise the enterprise service, ask Even for an enterprise firmware image
     and flash it through the SDK (`startOta`). If Even refuses, fall back to option A-fallback (section 3).
7. Phone link: the Pi joins the phone's hotspot, and the app opens a local socket to the Pi. The phone hotspot also
   carries the Claude API calls.
8. Wear it: put on the G2 A, then the OG110AF over it (fit check M12). Snap the two tether clips onto the G2 temples and
   fit the one Croakies retainer to the protector. Route the LAN cable behind the right ear and clip it at the collar.
   Put the Pi and Rx board in the Condor pouch on the belt, and the FC41 in a pocket.
9. Have the site safety officer accept the modified protector (printed mount and clips on a certified Z87+ frame)
   before any bench or aircraft use (README safety review).
10. Run M1-M28 (section 8) before any bench use.

## 7. Catches

- **Focus mismatch at 45 cm.** The G2 image sits about 2 m away, so a glance from work at 45 cm needs
  |1/2 − 1/0.45| = **1.72 D** of re-accommodation. That misses R-DSP-6 (≤ 1.5 D). Older users will not refocus.
  Mitigations:
  - short glance cues (expected value or item, ✓/✗);
  - speech for severity-3 mismatches from deterministic channels;
  - prescription lenses: Even offers "custom prescription lenses integrated with the display optics" (SDK
    announcement). Whether they change the image distance is not published (ASSUMED unchanged; M14 measures it through
    an Rx lens).
- **Protector fit and fogging.**
  - Fit: the G2 A front (≥ 118 mm; about 132 mm hinge to hinge per an extract) must fit inside an OG110AF whose inner
    size is unpublished. Side gaps would break "without gaps" in R-SAF-1. Measure before use (M12).
  - Fogging: two lens layers trap warm air. The OG110AF has an anti-fog coat, but the G2 lens does not claim one. In a
    cold hangar or under a face mask, expect fog on the G2 itself.
  - Aim: the camera rides on the protector, so its aim moves whenever the protector shifts.
  - D3 splash steps need goggles (Uvex Stealth OTG S3970HSF, $27.59 at Zoro, search extract; not in the BOM). Whether
    the G2 fits under them is unmeasured.
- **Retention now depends on two clips.** The G2 has no cord of its own in rev 1.1. A cracked or loose tether clip is a
  FOD path, so the clips are checked at every donning and replaced on any crack (M23). Until M23 passes,
  `safety.retained` is ASSUMED (grade 0).
- **Voice in noise is weaker than rev 1 claimed.** The derived limit is 63.8 dBA: below the BSC bench at 65 dBA, and
  far below the hangar at 85 dBA. The G2's array processing may recover some of it, but that gain is unpublished. Until
  M19, plan for touch or phone confirmation at the hangar and ramp, and treat voice confirmation there as unreliable.
- **2 GB of RAM.** The sourced items leave 55-67% free with OCR on crops of at most 768 px, but the Python, libcamera
  and CMA terms are unmeasured. Use two
  camera buffers, not the six-buffer video default, and run M28 before the first bench session.
- **Cleaning.**
  - The G2 FAQ forbids alcohol, bleach, acetone, steam and rinsing. Clean it with "mild soapy water ... on the cloth",
    never sprayed on. So `safety.cleanable` is **false** and R-SAF-2 fails (unchanged; item eye-protection-integration
    researches it this cycle).
  - Protocol: wipe the protector, mount, clips, camera housing and cable with 70% ethanol. Treat the G2 as a covered
    personal item, not a decontaminable one.
  - Bare camera and Tx PCBs: IP code 0.
- **Phone dependency.**
  - The Even enterprise SDK runs only on Android or iOS; a Linux BLE host is not documented. So the display, the
    microphones and the internet link all depend on the user's phone.
  - A dead phone means no cues: the Pi keeps logging, but the wearer sees nothing.
  - The phone is excluded from the BOM (section 11) and is the largest single scope risk.
- **Cloud dependency.**
  - Step, count and detail checks need the internet (Claude Haiku 5.5), so `ai.offline_capable` is false. That is
    allowed for LoFi (R-AI-3).
  - A ramp or hangar with no signal loses those checks. OCR, 2D codes, the task graph and voice still run on the Pi and
    the phone.
  - Frames leave the site: lab IP and aviation data policy apply (Q8).
  - Haiku 5.5 runs adaptive thinking by default ("Adaptive thinking is on by default", default effort `medium`,
    https://platform.claude.com/docs/en/models/haiku-5-5/overview). Thinking tokens bill as output and add latency. So
    the app must send `output_config.effort: "low"` and `thinking: {"type": "disabled"}` (accepted on Haiku 5.5 at
    `high` effort or below, https://platform.claude.com/docs/en/build-with-claude/thinking). Otherwise the cost in
    section 11 and the 3,203 ms latency proxy are understated.
- **Full-resolution mode is mandatory for labels.** In the 2304 x 1296 video mode a 2 mm character is 10 px (< 12). Use
  full-res stills or sensor-resolution crops. The full-resolution mode runs at 14.35 fps (Raspberry Pi cmio-camera.adoc
  mode list); the rate through the LAN extender is M3.
- **USB limit on a 3 A source:** 600 mA in total for the Pi's USB ports and the fan header. Do not add a USB camera or
  headset without re-checking it (option B would use about 356 mA of it).
- **Head mass 132.2 g** against a 130 g target (credit 0.98). See section 4.
- **Wi-Fi relay tail.** The 10 ms relay term is a median-class figure. One-hop Wi-Fi has a 99th percentile around
  250 ms (WiFiSeer), and a dozing phone radio can add up to a beacon interval. M2 logs p90 and p99. Disable phone power
  saving for the hotspot if the tail breaks R-AI-1.
- **Licence, firmware and beta.** The SDK is beta (0.1.0-beta.14). A per-serial-number licence is required: three are
  free per developer account for development and testing, and the production price is unpublished. Whether a retail
  G2 A runs the enterprise service without an Even-supplied firmware is open (M27).
- **Modified PPE.** A printed mount, two tether clips, a bare Tx board and an RJ45 plug ride on a certified Z87+
  protector. The parts must not drill, heat or touch the lens, and the site safety officer must accept the modified
  protector before bench or aircraft use. The temple-to-belt cable needs a breakaway (section 4), so a snag never pulls
  the protector off.
- **Simulated channels use evidence that lowers quality.** Rev 1.1 cites `data/perception-channels.yaml`:
  - voice 0.74;
  - step recall 0.433;
  - count fp **1.0** (the always-answer value; LoFi has no abstention rule);
  - detail fp **0.30**;
  - min_px 19 for count and detail;
  - zone fp 0.32/min;
  - well sigma 9.7 mm.
  Rev 1.1 adds one sourced channel value: well frames 3, the low end of the researched 3-6 frame voting window.

## 8. First measurements (numbered)

| M | What | Method and pass criterion | Replaces |
|---|---|---|---|
| M1 | G2 text-update latency | Photodiode on the lens (or 240 fps video) plus a host timestamp at `updateText`. 100 updates of < 100 B. Report median and p95 to the photon, not to the ack (the community 176 ms is an ack before present, a lower bound). | `latency.*.ble_display` |
| M2 | Pi → phone relay latency | Timestamped socket echo over the phone hotspot, 1,000 messages of the cue size (a few hundred bytes), with the phone's and the Pi's Wi-Fi power saving each on and off (the source's 5 ms saving came from the client's power save; here the Pi is the client). Report median, p90 and p99. | `latency.*.relay_to_phone` (derived 10 ms) |
| M3 | Frame rate and drops through the LAN kit | `rpicam-hello --list-cameras`; 10 min at 4608 x 2592 and at 2304 x 1296 p56; count dropped frames; buffer hand-off time | `camera.fps`, `latency.fast.transfer` |
| M4 | Decide step | Time the engine step plus string compare on the Pi, 10,000 events | `latency.fast.decide` |
| M5 | OCR under load | PaddleOCR v5 ncnn on 200 real tube and part labels; detect and recognise ms at the crop size used; CER; the hit rate of the crop-localisation rule (Q16) | `ocr_detect`, `ocr_recognize` |
| M6 | Haiku round trip | 200 crops of 1000 x 1000 over the phone hotspot, with the request config of section 11 (effort `low`, thinking disabled). Median and p95 latency; input, output and thinking tokens per call. | `latency.vlm.cloud_roundtrip`, API cost |
| M7 | Protector mass | Scale, 0.1 g, bare spectacles out of the bag (listing weight 0.13 lb is probably packaged) | `mass.head.protector` |
| M8 | Tx board mass and size | Scale and calipers | `mass.head.tx_board` |
| M9 | Printed mount and tether clips mass | Scale: camera and Tx mount, and the two tether clips | `mass.head.mount` |
| M10 | Head-borne cable share, reach and breakaway | Weigh the cable above the collar clip; check 1 m reach when bending at the bench; pull the cable sideways at the collar 10 times: the RJ45 or the clip must release before the protector moves; check that the FC41's built-in USB-C cable reaches the belt pouch from the pocket (C4) | `mass.head.cable_head_share`, section 4 breakaway |
| M11 | Retainer mass | Scale, 1 unit | `mass.head.retainers` |
| M12 | Protector fit over G2 A | Calipers: G2 front width, lens height, temple thickness (sizes the tether-clip slot); OG110AF inner width and height. Try-on by 5 users: no contact on the G2 lenses, no side gap with a 3 mm feeler. | Kill fact (e), tether clip drawing |
| M13 | See-through T | Lux meter behind G2 + protector vs open, at 500 lx and in daylight | `display.transmittance` |
| M14 | Canvas angular size and image distance | Photograph a full-canvas frame through the lens against a grid at 2 m; compute the ppd of the 576 x 288 canvas. Measure the image distance with and without an Rx lens. | R-DSP-2, R-DSP-6 |
| M15 | Bank Wh at 5 V and conversion efficiency | Full discharge into the node through a USB-C meter | `power.conversion_eff` (UNVERIFIED proxy 0.81), `power.battery_wh` |
| M16 | Pi load power | USB-C meter during OCR plus VLM sessions, 30 min | `power.items.compute` |
| M17 | Extender power and Rx feed | Meter Pi power with and without the kit; check whether the Rx board needs its own feed | `power.items.camera_extender` |
| M18 | Pass-through top-up (only if a 65 W charger is later added) | 20 plug/unplug cycles of a ≥ 65 W charger at the FC41 input under OCR load. No reboot and no under-voltage entry in the kernel log. | `power.hot_swap` (false) |
| M19 | ASR vs noise | Recorded hangar noise at 60/65/75/85 dBA; 100 "next"/"confirm" utterances via the G2 mics → phone ASR. Report the highest level with accuracy ≥ 95%. | `audio.asr_noise_dba` (derived 63.8) |
| M20 | Camera aim and coverage | Overhead reference camera; share of picks with the label fully in frame, n ≥ 10 x 3 runs; vary the pitch 0/10/20°; check the printed wedge gives 10° ± 2° | `camera.aim_pitch_deg`, model `in_view` |
| M21 | Exposure and blur | 2 mm labels at 40 cm, 500 lx, shutter 2/4/8 ms with head motion; OCR success and noise | `camera.exposure_ms` |
| M22 | Thermal in the pouch | 2 h OCR loop in the closed pouch; `vcgencmd measure_temp` and throttling flags | Compute |
| M23 | Retention and tether | Retainer on the protector, both tether clips fitted: 20 head-down shakes and 20 forward bends, no slip. Then remove one clip and repeat: the G2 must stay attached to the protector. Record the pull-off force of each clip; the site safety officer sets the acceptance force. Inspect clips for cracks after the test. | `safety.retained` |
| M24 | Luminance at the eye | Spot meter on a full-white canvas patch | `display.luminance_eye_nits` |
| M25 | AI channels | 20 recorded bench sessions per procedure; fit step, zone, count, detail, well and voice rates; tune policy thresholds | `ai.channels.*`, `ai.policy.*` |
| M26 | Z87+ marking | Read the lens and frame markings on the delivered OG110AF | `safety.z87` |
| M27 | Enterprise enablement of a retail G2 A | Register an Even developer account; issue one of the three free licences for the delivered serial; run the SDK scan → `connectG2`. Pass: the enterprise advertisement is seen, both temples reach READY and `updateText` renders. If not, request an enterprise firmware image from Even (`startOta`); if refused, switch to option A-fallback. | Kill fact (a) |
| M28 | RAM on the 2 GB board | Run the full stack for 30 min on the delivered board: Picamera2 with two 4608 x 2592 buffers (they must configure and start without a dma-buf or CMA allocation error), PP-OCRv5 ncnn at det `max_side_len` 768 on real label crops of the size used, zxing-cpp, the engine and the phone socket. Log `free -m` every 10 s. Pass: minimum MemAvailable ≥ 30% of MemTotal, and no swap-in. If it fails, the 4 GB fallback re-opens the budget review (section 2d). | Section 2d RAM budget; the 2 GB choice |

## 9. Expected value and evidence grade per requirement

### Before and after (plan acceptance 11)

Measured by the cycle-2 fixer in one scratch copy of the working tree (300 runs per procedure, seed 7, private
`ARGLASSES_OUT`), never in `eval/`. The four owned files (this file, `params.yaml`, `bom.csv`, `data/lofi-parts.yaml`)
were swapped in three times: **before** = cycle-1 rev 1 (commit 33c14e6), **worker** = the rev 1.1 worker version
(commit 6586481), **after** = rev 1.1 with the red-team fixes. Other cycle-2 items changed the simulator since the
worker's own run (which gave 65.1 → 65.4 on an older model), so only these three runs are compared. The copy's hashes
(sha256, first 16 hex) were:

- `assistant/engine.py` 43469db59f4eec14;
- `assistant/sim/perception.py` 3adf5c951e30f7b5;
- `assistant/sim/run.py` a1a9436986d8b5da;
- `assistant/sim/trace.py` 54df5c725d54d59c;
- `assistant/sim/model.yaml` b03324eca23b6b4f;
- `calc/sources.py` f01d7eb94d6017fe;
- `calc/metrics.py` 0d07e1ec79d12ae9;
- `eval/score.py` f198280ae027e041.

| | Score | Claimed | Evidence | Leaves at 1.0 | Hard fails | BOM |
|---|---|---|---|---|---|---|
| Before (rev 1, commit 33c14e6) | 66.2 | 93.3 | 50.0% (33.5 of 67 grade points) | 18 | none | $989 |
| Worker (rev 1.1, commit 6586481) | 66.6 | 92.1 | 54.5% (36.5 of 67) | 18 | none | $949 |
| **After (rev 1.1 with fixes)** | **65.8** | **92.1** | **53.7%** (36.0 of 67) | 18 | none | **$941** |

HiFi scored 60.5 in all three runs.

| Req | W | Value before → after | Credit before → after | Evidence before → worker → after | Weighted points (before → after) | Why |
|---|---|---|---|---|---|---|
| R-BUD-1 | 10 | 989 → 941 | 1.00 → 1.00 | 0.99 → 0.86 → **0.82** | −1.36 | extracts tagged UNVERIFIED (−1.04); the Pi order line moved from Seeed (read) to the cheaper PiShop (extract) (−0.32) |
| R-SAF-4 | 1 | yes → yes | 1.00 → 1.00 | 0.50 → 0.50 → **0.00** | −0.40 | `safety.retained` ASSUMED: the G2 is held only by untested printed clips (M23) |
| R-SNS-4 | 2 | 75 → **63.8** | 1.00 → **0.25** | 0.00 → 0.50 → 0.50 | −0.20 | honest derivation (kill fact g) |
| R-AI-4 | 8 | 0.822 → 0.819 | 1.00 → 1.00 | 0.39 → 0.43 → 0.43 | +0.26 | sim inputs better sourced; 65 dBA BSC now over the ASR limit |
| R-AI-5 | 8 | 0.711 → 0.700 | 1.00 → 1.00 | 0.39 → 0.43 → 0.43 | +0.26 | same |
| R-WER-1 | 4 | 144 → 132 | 0.88 → 0.98 | 0.36 → 0.36 → 0.36 | +0.22 | one retainer plus tether clips |
| R-AI-6 | 6 | 0.91 → 0.91 | 1.00 → 1.00 | 0.39 → 0.43 → 0.43 | +0.19 | same as R-AI-4 |
| R-WER-2 | 3 | 9.47 → 9.03 h | 1.00 → 1.00 | 0.36 → 0.43 → 0.43 | +0.17 | conversion 0.81, an UNVERIFIED proxy (0.5 either way) |
| R-AI-2 | 2 | 3,476 → 3,476 | 1.00 → 1.00 | 0.40 → 0.50 → 0.50 | +0.16 | relay derived |
| R-AI-1 | 3 | 543 → 543 | 1.00 → 1.00 | 0.44 → 0.50 → 0.50 | +0.14 | relay derived |
| R-AI-8 | 4 | 0.736 → 0.725 | 1.00 → 1.00 | 0.39 → 0.43 → 0.43 | +0.13 | same as R-AI-4 |
| R-AI-7 | 3 | 3.72 → 3.68 | 1.00 → 1.00 | 0.39 → 0.43 → 0.43 | +0.10 | same as R-AI-4 |
| R-SNS-5 | 2 | 0 → 0 | 0.00 | 1.00 | 0 | no connected tool |
| R-SAF-2 | 2 | no → no | 0.00 | 1.00 | 0 | left alone (step 7) |
| R-WER-3 | 1 | no → no | 0.00 | 0.50 | 0 | $991.64 > $975 |
| R-SAF-1 | 5 | yes | 1.00 | 0.50 | 0 | left alone (step 7) |
| R-DSP-5 | 4 | 0.88 | 1.00 | 0.50 | 0 | |
| R-AI-3 | 1 | no | 1.00 | 0.50 | 0 | |
| R-DSP-6 | 2 | 1.72 D | 0.78 | 1.00 | 0 | |
| R-DSP-3 | 4 | 6.45 | 1.00 | 0.75 | 0 | |
| R-DSP-4 | 1 | 1.17 | 1.00 | 0.75 | 0 | |
| R-DSP-2 | 3 | 23.3 | 0.87 | 1.00 | 0 | canvas 576 px re-checked |
| R-SNS-3 | 2 | 0.14 | 1.00 | 0.83 | 0 | |
| R-SNS-1 | 6 | 20.0 | 1.00 | 1.00 | 0 | label_px re-checked |
| R-SNS-2 | 4 | yes | 1.00 | 1.00 | 0 | |
| R-DSP-1 | 3 | 27.5° | 1.00 | 1.00 | 0 | |
| **Sum** | 94 | | | | **−0.34** (worker +0.38, fixes −0.72) | |

"Weighted points" is 100 x W x Δ[credit x (0.25 + 0.75 x evidence)] / 94, computed from the scorecards. The fall from
the worker's 66.6 to 65.8 is an honest regression: the R-SAF-4 evidence and the Pi order source were overstated.

### Leaves changed in rev 1.1

| Leaf | Before | Grade | After | Grade | Basis |
|---|---|---|---|---|---|
| `camera.aim_pitch_deg` | 10, ASSUMED | 0 | 10, derived design setting | 0.5 | Sprague et al. 2015 (PMC4507831) + record vfov 41° |
| `latency.fast.relay_to_phone` | 10, ASSUMED | 0 | 10, derived | 0.5 | Galanopoulos et al. 2020 (arXiv 2003.03584v1 Sec. III-C); WiFiSeer cross-check; topology difference stated (M2) |
| `latency.vlm.relay_to_phone` | 10, ASSUMED | 0 | 10, derived | 0.5 | same |
| `audio.asr_noise_dba` | 75, ASSUMED | 0 | **63.8**, derived | 0.5 | kill fact (g); not a bound |
| `ai.channels.well.frames` | 3, ASSUMED | 0 | 3, research note | 0.5 | research/procedural-error-detection-ai.md F8 L1 (3-6 frames) |
| `power.conversion_eff` | 0.85, ASSUMED | 0 | **0.81**, UNVERIFIED proxy (tagged like `power.items.cooler_fan`) | 0.5 | four mi.com spec pages (search extracts) for other banks; not a derivation (the FC41 is a 4S pack) |
| `camera.exposure_ms` | 4, derived (light check in src) | 0.5 | 4, derived design setting (blur and light checks in the note) | 0.5 | value and grade unchanged; the src no longer names the ASSUMED 10 dps reference |
| `safety.retained` | true, Croakies record (UNVERIFIED) | 0.5 | true, **ASSUMED** until M23 | **0** | the cited cord now holds only the protector |
| `mass.head.retainers` | 28.4 (2 units) | 0.5 | **14.2** (1 unit) | 0.5 | `data/lofi-parts.yaml#croakies-terra-system.mass_g` (CONFLICT high side) |
| `mass.head.mount` | 8, ASSUMED | 0 | **10**, ASSUMED | 0 | +2 g tether clips (M9) |
| `name`, `revision` | rev 1 | 0 | rev 1.1 | 0 | text leaves |

Unchanged but re-checked: `display.res_h_px` / `res_v_px` (576 / 288) now cite the settled record
`data/cots-display-glasses.yaml#even-realities-g2` (grade 1.0); the stale CONFLICT comment above them is replaced.
`display_ppd` 23.3 and `label_px` 20.0 are unchanged. `power.hot_swap` stays false with an updated derivation ($991.64).

**Evidence pass (plan step 3): 5 of the 15 ASSUMED leaves are sourced** (aim pitch, both relay terms, ASR noise, well
frames). Plan acceptance 5 asks for 6, so **it is not met**. `power.conversion_eff` moved from ASSUMED (0) to an
UNVERIFIED proxy (0.5); the cycle-2 red team refuted calling it `derived:` because it transfers other banks' ratings to
the FC41. It counts toward acceptance 5 only with a published FC41 5 V rated capacity (label or manual), which a
cycle-2 search did not find. These 9 stay `ASSUMED: <M#>`, because no page states them and a derivation would need an
assumed input:

- `latency.fast.transfer` (M3) and `latency.fast.decide` (M4);
- `ai.channels.step.fp_per_min` and `ai.channels.zone.recall` (M25; kept ASSUMED as the plan says);
- `mass.head.protector` (M7), `mass.head.tx_board` (M8), `mass.head.mount` (M9) and `mass.head.cable_head_share` (M10);
- `power.items.camera_extender` (M17).

No `derived:` src in params names an assumed input (script check). Besides these, `safety.retained` (M23), two policy
leaves (`ask_min_severity`, `cue_min_severity`, M25) and the free-text leaves (`name`, `revision`, model strings,
`tracking.mode`) grade 0. M7-M10 alone (a kitchen scale), logged as `MEASURED: <log file>` sources (1.0 under
calc/sources.py), would add 4.0 grade points (evidence about 60%); M23 passing would add 0.5 more.

### Current expected values (after)

| Req | Metric | Expected | Target | Credit | Evidence | Main basis |
|---|---|---|---|---|---|---|
| R-BUD-1 | BOM | $941.32 (worst $970.15 under the section 5b rule; $980.89 under the literal rule) | ≤ 1,000 | 1.00 | 0.82 | 1 line read, 11 extracts; no CONFLICT |
| R-DSP-1 | FOV diag | 27.5° | ≥ 20 | 1.00 | 1.00 | heise via record; vendor page |
| R-DSP-2 | ppd | 23.3 (576 px canvas) | ≥ 25 | 0.87 | 1.00 | settled record (M14) |
| R-DSP-3 | CR lab | 6.45 | ≥ 1.5 | 1.00 | 0.75 | 1,200 nits; T 0.88 derived |
| R-DSP-4 | CR ramp | 1.17 | ≥ 1.15 | 1.00 | 0.75 | same |
| R-DSP-5 | T | 0.88 | ≥ 0.6 | 1.00 | 0.50 | 0.98 x 0.90 (UNVERIFIED) |
| R-DSP-6 | Focus mismatch | 1.72 D | ≤ 1.5 | 0.78 | 1.00 | vendor "about 2 m" |
| R-SNS-1 | label_px | 20.0 | ≥ 12 | 1.00 | 1.00 | Pi docs (full-res mode) |
| R-SNS-2 | Near focus | yes | yes | 1.00 | 1.00 | Pi docs |
| R-SNS-3 | Blur | 0.14 | ≤ 0.3 | 1.00 | 0.83 | 4 ms shutter (M21) |
| R-SNS-4 | ASR noise | 63.8 dBA | ≥ 75 | 0.25 | 0.50 | derived, not a bound (M19) |
| R-SNS-5 | Connected tools | 0 | ≥ 1 | 0.00 | 1.00 | none fits the budget |
| R-AI-1 | Fast latency | 543 ms (one pass on one ≤ 768 px crop; about 0.8 s with 2-of-n voting) | ≤ 600 | 1.00 | 0.50 | OCR sourced; relay derived; BLE ack UNVERIFIED lower bound; transfer and decide ASSUMED; crop location open (Q16) |
| R-AI-2 | VLM latency | 3,476 ms | ≤ 4,000 | 1.00 | 0.50 | proxy GPT-4o mini 3,203 ms; Haiku thinking must be off (section 7) |
| R-AI-3 | Offline | no | no (LoFi) | 1.00 | 0.50 | cloud VLM |
| R-AI-4 | Sim recall | 0.819 | ≥ 0.75 | 1.00 | 0.43 | simulator |
| R-AI-5 | Caught before commit | 0.700 | ≥ 0.6 | 1.00 | 0.43 | simulator |
| R-AI-6 | FA/h | 0.91 | ≤ 2 | 1.00 | 0.43 | simulator |
| R-AI-7 | Asks/h | 3.68 | ≤ 10 | 1.00 | 0.43 | simulator |
| R-AI-8 | Protected | 0.725 | ≥ 0.7 | 1.00 | 0.43 | simulator |
| R-WER-1 | Head mass | 132.2 g | ≤ 130 | 0.98 | 0.36 | G2 and camera sourced; retainer CONFLICT; protector, Tx board, mount, cable ASSUMED |
| R-WER-2 | Runtime | 9.03 h (≥ 3.9 h floor) | ≥ 3 | 1.00 | 0.43 | 73 Wh UNVERIFIED; eff UNVERIFIED proxy; compute is a bare-board figure |
| R-WER-3 | Hot swap | no | yes | 0.00 | 0.50 | $991.64 > $975 (section 4) |
| R-SAF-1 | Z87 | yes | yes | 1.00 | 0.50 | reseller extracts; M12, M26 |
| R-SAF-2 | Ethanol-cleanable | no | yes | 0.00 | 1.00 | Even FAQ forbids alcohol |
| R-SAF-3 | IP code | 0 | 0 (LoFi) | weight 0 | 0.50 | bare PCBs |
| R-SAF-4 | Retained | yes | yes | 1.00 | 0.00 | ASSUMED: one retainer on the protector + two untested tether clips (M23) |

## 10. Open questions

1. **Even enterprise access and firmware.** Does a retail G2 A advertise the enterprise service, or must Even supply an
   enterprise firmware image (M27)? Is a lab accepted on the developer portal? Three licences are free per developer
   account for development and testing; the production price is unpublished. Does enterprise firmware remove consumer
   features? If access is refused, does the Even Hub path (option A-fallback) put the Even app or a vendor cloud in the
   runtime loop?
2. **Does R-BUD-1 count the user's phone?** The plan excludes it. Counted at the reference price ($169.99), the build is
   $1,111.31, over budget and a hard fail.
3. **Linux BLE host for the G2.** Not documented. It would remove the phone from the display path. The community
   protocol work (damage-wm) is not vendor-supported.
4. **Connected instrument.** No BLE pipette, balance or torque wrench with a documented interface fits the $4.85 left
   under the $975 worst-case line.
5. **G2 decontamination.** Ask Even whether any disinfectant is allowed (the FAQ forbids alcohol). Otherwise R-SAF-2
   stays failed.
6. **Arducam kit.**
   - What does the U6248 retail box contain: a 15-to-22-pin FPC or not, screws or not? (Order-day S5 depends on it.)
   - What does U6248 cost from Arducam direct?
   - How are the Rx and Tx boards powered (M17)?
7. **Baseus FC41.** What Wh does it deliver at 5 V, and at what efficiency (M15)? If a charger is later added, does its
   output stay up when the input is connected or removed under load (M18)?
8. **Cloud data policy.** May bench or aircraft images go to a cloud API at all? If not, the VLM checks need an on-prem
   model, which is a HiFi-class cost.
9. **Zone channel.** The LoFi has no glove-trained zone detector. `zone.recall` 0.5 (ASSUMED) may be optimistic for a
   zero-shot VLM at 0.2 fps (research/perception-channels.md F4).
10. **G2 microphones and the phone ASR engine.** Where are the four G2 microphones, and what array gain does the SDK's
    processed stream carry? Neither is published, and both bound R-SNS-4 (kill fact g). Which ASR engine runs on the
    phone (on-device Android recogniser or an offline model)? M19 depends on all three.
11. **OS idle RAM.** No official figure; the secondary figures found disagree (177 MiB to 266 MB). M28 settles it on
    the board.
12. **Hosts to allow** to turn extracts into reads (each would lift BOM lines from 0.5 to 1.0):
    - retail: pishop.us, adafruit.com, sparkfun.com, canakit.com, microcenter.com, robotshop.com, baseus.com,
      shop.mcrsafety.com, mcrsafety.com, rei.com, staples.com, evike.com, quill.com, zoro.com, us-wholesale.polymaker.com;
    - vendor: www.arducam.com product pages (Cloudflare 403), files.seeedstudio.com (Seeed datasheets);
    - docs: magazine.raspberrypi.com (OS RAM), www.mi.com (power-bank ratings), support.evenrealities.com,
      hub.evenrealities.com, pip.raspberrypi.com.
13. **Budget headroom.** $58.68 at order prices and $4.85 under the $975 worst-case line (section 5b rule). The 65 W charger (hot swap)
    needs $16.64 more at the worst case.
14. **Shipping and tax.** Nine vendors; only the G2's $15 shipping is known. If PiShop is out of stock, Seeed adds
    duties at checkout (section 5d step 2). R-BUD-1 counts parts only, but a real order
    pays both. Should the budget rule count them?
15. **Worst-case exclusions (integrator ruling).** Section 5b counts the maker, authorised resellers and first-party US
    retailers, same SKU only. Under the plan's literal rule ("the highest price any of your sources shows") the Newegg
    Pi 5 2 GB at $95.99 (seller not shown) counts and the worst case is $980.89, over $975. Which reading applies? If
    the literal one, acceptance 1 is not met and no sourced cut remains (section 5b).
16. **How is the OCR label crop located?** The RAM budget and the 543 ms R-AI-1 figure hold only for detection on a
    crop of at most 768 px. Candidates: a 2D-code-anchored box (zxing-cpp on the full frame; its full-frame time is not
    in R-AI-1) or a fixed central crop on a "look at the label" cue. M5 and M20 decide.
17. **Croakies Terra System variant.** Which end size (regular, XL or XXL) fits the OG110AF temple, is REI 174104 the
    XL-end cord, and is the Zoro "Extra Large, Assorted" listing ($31.29) one cord or an assortment? Counted as the same
    SKU, it lifts the worst case by $21.29.
18. **Hosts to allow (cycle-2 additions):** www.newegg.com, zoro.com, target.com, www.klarna.com, ecologysports.com,
    bhphotovideo.com and matterhackers.com would settle the listings in section 5b (none resolves from the sandbox).

## 11. Excluded, tracked

Not in the $941.32 total. Track them in the next budget review.

| Item | Why excluded | Reference cost | Source |
|---|---|---|---|
| Android phone (display host, microphones, ASR, internet) | the plan excludes the user's own phone | Samsung Galaxy A16 5G 128 GB unlocked, $169.99 | https://www.bestbuy.com/product/samsung-galaxy-a16-5g-128gb-unlocked-blue-black/6607858 (search extract) |
| Even enterprise SDK licence (per serial number) | not a part; $0 for this build | $0 for up to three development devices per registered developer account; production price unpublished | https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (read 2026-12-04) |
| G2 shipping; other vendors' shipping and tax | not parts | G2 $15; others not shown | https://www.evenrealities.com/products/g2-a (structured data, read) |
| Shop tools: printer access, calipers, scale, USB-C meter, lux meter | tools, not parts | not priced | — |
| ≥ 65 W USB-C PD charger (hot swap) | does not fit the worst case (section 4) | $21.49 (Ugreen), $22.79 (Anker), $23.99 (Anker, Target), $26.37 (StarTech) | search extracts (section 4) |
| Option B camera | not adopted (section 3) | B0471 $129.99; B0290 $49.99-89.99 | `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`; search extracts |
| **Claude API (Haiku 5.5) at the planned rate** | running cost | see below | `data/software-platforms.yaml#anthropic-claude-haiku-5-5` |

**Monthly API cost.**

- Request config: model `claude-haiku-5-5`, `output_config.effort: "low"`, `thinking: {"type": "disabled"}`.
  - https://platform.claude.com/docs/en/build-with-claude/thinking: Haiku 5.5 accepts "disabled" at `high` effort or
    below.
  - https://platform.claude.com/docs/en/models/haiku-5-5/overview: "Adaptive thinking is on by default", default effort
    `medium`.
  - The figures below hold only with thinking off.
- Inputs, all from `data/software-platforms.yaml#anthropic-claude-haiku-5-5`:
  - $0.10 per million input tokens and $0.50 per million output tokens (prompts up to 100k tokens);
  - a 1000 x 1000 crop is 1,296 tokens.
- Per call, with an ASSUMED 300-token text prompt and 50-token answer:
  (1,296 + 300) x $0.10/M + 50 x $0.50/M = **$0.000185**.
- At the **planned 0.2 fps** (one crop every 5 s while a procedure runs): 720 calls/h = **$0.133/h**. Over 168 h a
  month (8 h x 21 days, ASSUMED), that is **≈ $22/month**.
- At 1 fps: $0.66/h, ≈ $112/month.
- If thinking stays on: each 500 thinking tokens add $0.00025 per call, about +$30/month at 0.2 fps. M6 reports the real
  tokens per call.
