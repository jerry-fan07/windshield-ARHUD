# LoFi rev 1.3: Even G2 A glasses + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node, nothing on the protector

Cycle 4, item `lofi-rev1-3` (P12 text follow-ons, integrator ruling Q4, B-57(5) crop rule, the B-57 simulator read
set, the named recogniser), 2026-12-05. Rev 1.2 was cycle 3, item `lofi-rev1-2` (backlog B-57, B-56, B-41); rev 1.1 was
cycle 2, item `lofi-rev1-1-order-safe`; rev 1 was cycle 1, item `lofi-design-rev1`. The cycle-3 and cycle-4 fixer
passes (red-team findings) are folded in and listed in section 9. Numbers come from `designs/lofi/params.yaml` (every leaf is `{v, src}`) and
`designs/lofi/bom.csv`. Part records are in `data/lofi-parts.yaml`; the records new in rev 1.3 are in
`data/lofi-rev1-3.yaml`.

**Evidence wording.** The sandbox's network proxy allows no retailer host. A value seen only in a web-search extract is
written `UNVERIFIED: search extract of <URL> (seen <date>)` and grades 0.5. Only a value read on the page itself (curl or
WebFetch) keeps a URL-first source and grades 1.0. On 2026-12-05 curl answered `curl: (56) CONNECT tunnel failed, response
403`, which is the proxy refusing the host (the vendor is never contacted), for shop.mcrsafety.com, mcrsafety.com,
my.arbill.com, www.pishop.us, www.adafruit.com, www.robotshop.com, baseus.com, www.rei.com, www.staples.com,
www.evike.com, www.zoro.com, www.hisco.com, www.bhphotovideo.com, www.sportsmans.com, www.campmor.com, www.newegg.com and
www.klarna.com; curl to connect.mcrsafety.com (MCR's spec-sheet host) and www.monoprice.com got no connection at all.
WebFetch answered `getaddrinfo ENOTFOUND <host>`, meaning the host is outside the session's allowed domains, for
shop.mcrsafety.com, www.mcrsafety.com, mcrsafety.com, www.pishop.us, www.adafruit.com, www.bhphotovideo.com and
www.sportsmans.com. Each price record names its refusal. No value in rev 1.3 is
`MEASURED`: nothing has been built.

What changed from rev 1.2 (no part, price or drawing value changes; the BOM stays $952.44, worst $984.27):

| Change | Rev 1.2 | Rev 1.3 | Why |
|---|---|---|---|
| P12 wording | M26 "reads the mark"; R-SAF-1 rows named M26 | M26 is the user's wear-gate record and can only lower `safety.z87`; the R-SAF-1 rows name a maker page read on a host the user allows (section 6a) | P12: no MEASURED, measurements/ or build/ token in the `safety.z87` chain |
| `safety.retained` | true, ASSUMED (0) | **false**, derived (0.5): the protector is not retained | integrator ruling Q4: R-SAF-4 covers the protector (section 4 "Retention"); route (a) searched and not taken; R-SAF-4 fails (honest) |
| OCR crop rule (B-57(5)) | not designed (Q13) | **fixed 768 x 768 px crop on the cue, centred 115 px below the frame centre**; new leaf `latency.fast.crop_localise` = 0 ms, ASSUMED (fixer: the hand-off to the resident detector process is untimed); port and DB setting named (Qengineering ncnn with fp16 arithmetic, 0.3 / 0.5 / 1.6, no classifier); the recogniser reads only the detector's boxes, nearest the window centre first | section 6 step 4; RAM +0 MB (section 2d) |
| `latency.fast.ocr_detect` (fixer) | 183 ms, Qengineering README (0.75) | **264 ms, ASSUMED**: the README states no input size and both of its example inputs are smaller than the window; 183 ms scaled by detector input pixels from the README's system example (x 1.44; 538 ms from its det example) | R-AI-1 583 → **664 ms**, an honest miss (section 2a); M5 times it |
| Head strap | TELESIN GP-HMS-T04 | unchanged: no lighter strap met the mount, band, mass and seller tests | section 3d |
| `ai.channels.step.delay_s` | undeclared (the simulator's STORM-PSR stand-in, 15.5 s, ASSUMED) | **4.07 s**, derived (0.5) from the SigmaCollab end-state benchmark at this design's 5 s poll | B-57 read set; R-AI-4..8 values unchanged; read-set grade +0.0128 (section 9) |
| `ai.channels.zone.recall` | 0.5 ASSUMED | 0.5 ASSUMED; the src says why the head-worn record does not apply | the ENIGMA-51 record is the HiFi class (trained, offline, 30 fps) |
| `ai.channels.zone.fp_per_min` (fixer) | 0.32, `data/perception-channels.yaml#chan-zone-fixed-depth.fp_per_min` (0.5) | 0.32, **ASSUMED** | the record is fixed overhead Kinect cameras on a bed zone, not this design's cloud-VLM zone check (the zone.recall objection); no egocentric rate is published |
| `ai.policy.max_jump`, `well_evidence_frac` | absent (engine defaults) | declared at the engine defaults, 3 and 0.9, ASSUMED with the reason | not searched in cycle 4 (no scout question covered them); code and the replay corpus are barred (P16 item 7) |
| `audio.asr_engine` | absent (recogniser named only in text) | `vosk-model-small-en-us-0.15`, `data/lofi-rev1-3.yaml#vosk-model-small-en-us-0-15.model` | names the recogniser; on the Pi (section 2a) |
| Zone check site | unnamed | **off-site**, in the Haiku 5.5 poll, on the full frame downscaled to 1000 px wide (fixer) | section 2a; egress consequence in section 9 |

What changed from rev 1.1 to rev 1.2:

| Change | Rev 1.1 | Rev 1.2 | Why |
|---|---|---|---|
| Protector attachments | printed camera and Tx mount on the OG110AF right temple, 2 printed G2 tether clips captive on its temples, a cable clip, 1 Croakies cord on its temples | **nothing attached** (route C, section 1a) | B-57: each was a Z87.1-2020 §3 accessory needing a §5.6 as-worn test (`data/eye-protection-integration.yaml#eyepro-modified-ppe-finding`) |
| Camera carrier | clamp on the protector temple | **printed PETG carrier on a TELESIN GP-HMS-T04 head strap** ($7.34, line 11) | route C; trade in section 3b |
| G2 retention | held only by the two printed tether clips (`safety.retained` ASSUMED, grade 0) | **Chums Universal Fit 3 mm cord, adult, on the G2 temple tips** ($9.99, line 10); `safety.retained` stays ASSUMED (0): the grip on the G2 temple tip is unpublished (M12, M23) | a sold retainer instead of untested clips; trade in section 3c |
| Protector retention | Croakies cord ($10) | **none**: the cord is removed and its BOM line dropped | no §5.6 basis: MCR sells its own retainers (222), but §5.6 also covers OEM accessories not sold with the device, and no MCR statement says the 222 was tested with the OG110AF (section 1a); residual FOD risk in section 4 |
| Display path | Android app on the Even enterprise SDK (enterprise firmware needed) | **Pi-hosted men-g2-ble-gateway on stock firmware, primary**; enterprise SDK app co-primary; Even Hub third | the gateway needs no Even approval (section 2a); Even supplies the first enterprise image after approval by an unpublished route, and `startOta` cannot install it |
| Voice | G2 mics → phone app → phone recogniser | **G2 mics → LC3 frames over BLE to the Pi → liblc3 → Vosk** with a two-word grammar | no phone in the voice path |
| R-AI-1 fast path | 543 ms (relay to phone 10 ms) | **583 ms** mean (gateway text queue 50 ms); 633 ms at the longest queue wait | the gateway's 100 ms default queue interval, not counted before (honest) |
| Head mass | 132.2 g | **218.8 g** (101.8 g at the face, 117 g on the strap) | the strap, and the protector's own figure; R-WER-1 credit 0.98 → 0.26 (honest) |
| LAN cable | the kit's cable (1 m, UNVERIFIED) from the protector temple | **Monoprice Cat6 7 ft, 24 AWG** ($3.79, line 14); the kit cable is a spare | the forehead-to-belt path is at least 855 mm at p50 and 920 mm at p95 (ANSUR II, section 4) |
| BOM | $941.32, worst $970.15 | **$952.44, worst $984.27** | section 5 |
| Pi price source (B-56) | PiShop extract (0.5) | the official list price, read (1.0), which Approved Resellers "abide by" as a published maximum (same post); PiShop confirmed on the Raspberry Pi Approved Reseller list (read 2026-12-05) | B-56; PiShop's own page is unreachable, so the B-56 acceptance clause is not met (section 5a, open question 9) |
| `ai.channels.step.fp_per_min` | 0.1, ASSUMED | **1.96**, `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` | re-cite; the simulated R-AI-4..8 falls come wholly from it (section 9) |
| `ai.policy.label_matcher`, `value_parser` | absent | `exact`, `fit` (bench/LOOKALIKE.md) | declared; the scored simulator does not read them until B-29(a); the unscored live replay reads `label_matcher` |
| `camera.exposure_ms` src | named no inputs | names `params:camera.fps`, R-SNS-3 and the CM3 record | P11(c) readiness |
| BSL-2 protocol | undecided | **option (c)**, a dedicated lab-only head unit (section 7a) | R-SAF-2 stays failed; `safety.cleanable` stays false |
| Pouch price | $19.25 | $19.25 (Evike, 2026-12-04, the maker's minimum advertised price); the $16.95 extract of 2026-12-05 (CONFLICT) is order-day substitute S9; worst $22.25 at Zoro | no CONFLICT price in the BOM (cycle-2 order-safe rule) |

## 1. What it is and why

This is a glance-cue assistant you can order today for **$952.44** at the prices seen on 2026-12-04/05. With every line
at the highest price seen from the maker, an authorised reseller or a first-party US retailer, it costs **$984.27**
(section 5b). Its display shows only text and symbols (green, 576 x 288 drawable canvas). It has:

- **Display:** Even Realities G2 A (36 g, binocular green microLED waveguide, 98% passthrough), worn under a $7 Z87+
  over-the-glasses (OTG) protector that carries **nothing** (section 1a). The G2 has its own retainer cord; the
  protector is not retained, so R-SAF-4 fails (section 4, ruling Q4).
- **Camera:** a Raspberry Pi Camera Module 3 (12 MP, autofocus down to 10 cm) on a printed carrier on a head strap at
  the forehead, its optical axis 10° ± 2° below the carrier's datum edge.
- **Camera link:** an Arducam CSI-over-LAN extender carries the CSI-2 signal down a 7 ft (2.13 m) Cat6 patch cable,
  along the strap to the nape and down the back to the belt.
- **Compute:** a Raspberry Pi 5 **2 GB** in a belt pouch.
  - It reads labels and 2D codes on its own CPU (PaddleOCR v5 ncnn on a Pi 5: 183 ms detect on an unstated input,
    an ASSUMED 264 ms on this design's window, + 67 ms per line), on a fixed 768 x 768 px crop taken on the cue
    (section 6 step 4; RAM in section 2d).
  - It sends Claude Haiku 5.5 one image every 5 s, only for step, zone, count and detail checks: a sensor-resolution
    crop for a count or detail check, else the full frame downscaled to 1000 px wide (the zone check is off-site,
    section 2a).
- **Text path to the display:** the Pi itself is the G2's BLE host. The men-g2-ble-gateway (MIT, Python) runs on the Pi
  and draws text on stock G2 firmware; the engine POSTs cue text to it on 127.0.0.1. No phone and no vendor app are in
  the display path (section 2a).
- **Voice:** the G2 microphones stream LC3 frames to the gateway; the Pi decodes them (liblc3) and recognises "next" and
  "confirm" (Vosk small-en-us-0.15, grammar mode).
- **Internet:** site Wi-Fi, or a phone used only as a hotspot with its Bluetooth off (section 2a).
- **Power:** a 73 Wh Baseus power bank in a pocket, giving 3.9-9.0 h. There is no hot swap (section 4).

Why this shape:

1. **The G2 has the lightest display, the most see-through, and a stock-firmware host that runs on the Pi.**
   - Display: 36 g, 98% passthrough, 1,200 nits.
   - Host: men-g2-ble-gateway, "No custom firmware required. works on official firmware(v2.2.20)", so it needs no
     approval from Even. Even's enterprise SDK stays co-primary: it is vendor-supported but alpha, by application, and a
     retail unit needs the Enterprise-enabled firmware Even supplies after approval, by a route it has not published
     (section 2a).
   - Catch: it has no camera.
2. **Label reading sets the camera.** R-SNS-1 needs at least 12 px across a 2 mm character at 40 cm.
   - The Camera Module 3 gives 20 px in its full-resolution mode, and only 10 px in the 2304 x 1296 binned video mode.
   - So the design reads labels from full-resolution frames or crops.
3. **A CSI camera cannot reach the belt directly.** The extender is a BOM line (kill fact c).
4. **CPU OCR fits the 600 ms fast-path target only on the README's detect figure** (583 ms mean through the gateway
   at its default queue interval; 533 + i/2 ms at a queue interval of i ms). That figure states no input size, and on
   this design's 768 px window the ASSUMED detect time gives **664 ms**, an honest miss; M5 settles it (section 2a).
   An AI HAT does not fit the budget (section 3a, option E).
   - The display term is the G2's pre-present acknowledgement, a lower bound (damage-wm CLAIMS.md). M1 replaces it with
     a photon time.
   - With 2-of-n voting the alert lands one more OCR pass later (250 ms on the README figures, 331 ms at the ASSUMED
     detect time). R-AI-1 is defined per pass.
5. **2 GB of RAM is enough on paper.** The sourced items with the recogniser, plus an ASSUMED 80 MB for the gateway
   process, come to 1,089 MB of 2,147 MB (49% free), or 1,352 MB (37% free) with the six-buffer camera default
   (section 2d). M28 checks it on the board.
6. **Nothing on the protector (route C).** Every rev 1.1 attachment was a Z87.1 accessory needing an as-worn lab test
   that no one has run (section 1a). The camera moves to a head strap, and the G2 gets its own cord.

### 1a. Route C: no attachment to the rated protector

**Rule.** Nothing is attached to the MCR Safety OG110AF: no mount, clip, clamp, tie, cord, tape, adhesive, label or
print, and nothing is drilled, heated or printed onto it. It is worn as delivered, over the G2. It can be swapped for
another OTG Z87+ protector that fits (section 5d), under the same rule.

**Basis.** Z87.1-2020 §3 defines an accessory as "An item that is added to a complete device", and §5.6 requires
accessories to be tested "assembled with the original complete device in the as-worn condition"
(`data/eye-protection-integration.yaml#eyepro-modified-ppe-finding.clamp_on_bracket_is_accessory`,
`.accessory_needs_as_worn_test`, `.tether_clips_on_protector_are_accessories`;
`#eyepro-ansi-isea-z87-1-2020-text.accessory_must_be_tested_as_worn`). That record's notes give three acceptance routes:
(A) §5.6 documentation from the protector maker, (B) a lab report on the full as-worn assembly (at least 4 high-mass + 6
high-velocity + 1 lateral + 1 ignition device), or (C) remove every attachment. Rev 1.2 takes (C). The wear gate records
it as NO-ATTACH (section 6a).

**Head-worn parts** (each a BOM line with `head_worn` true in bom.csv; the PETG line is marked true because it is the priced source of the printed carrier and strap clips, though the spool stays at the printer):

| Part | BOM line | Rides on | Touches the protector? |
|---|---|---|---|
| Even G2 A | 1 | nose and ears, under the protector | only by contact inside it (fit, M12) |
| Chums Universal Fit 3 mm cord | 10 | the G2 temple tips, hanging behind the neck | no: it runs behind the protector temples |
| MCR OG110AF protector | 9 | over the G2, on nose and ears | it is the protector; nothing attached |
| TELESIN GP-HMS-T04 head strap | 11 | the head, above the ears (band 38 mm) | no |
| Printed PETG carrier and 2 strap cable clips | 12 (spool) | the strap's 3-prong mount; the clips on the band | no |
| Camera Module 3 | 5 | the carrier | no |
| Arducam Tx board and its 8 cm ribbon | 6 | the carrier | no |
| LAN cable (Monoprice Cat6 7 ft), head end | 14 | the strap clips, then the nape and the collar | no |

**Removed from rev 1.1** (none of these may be made or fitted):

1. the printed camera and Tx mount clamped to the OG110AF right temple, with its 10° wedge;
2. the two printed G2 tether clips, closed loops captive on the protector temples;
3. the printed cable clip behind the ear on the protector temple (cable clips now sit on the strap and the collar);
4. the Croakies Terra System cord on the protector temples (BOM line removed, −$10.00).

**The protector cord.** The cord could stay only with a §5.6 basis. MCR does sell its own eyewear retainers: the 222 is
a 26 in break-away cord with foam slip-on ends and no metal parts (UNVERIFIED: search extract of
https://www.mcrsafety.com/eye-face-protection/222, seen 2026-12-05; Zoro $3.59 and Pointman $2.20, extracts). But §5.6
reads "All original equipment manufacturers (OEM) and non-OEM aftermarket components or accessories not sold with the
original device shall be tested assembled with the original complete device in the as-worn condition"
(https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf#page=18, re-read with curl 2026-12-05). So an
MCR cord bought separately is also an accessory needing that test, and no readable MCR statement says the 222 was tested
with the OG110AF (MCR's hosts are not reachable from the sandbox: proxy 403, WebFetch ENOTFOUND). **The cord is removed,
and the 222 is not added.** The cost is a residual FOD risk: the bare protector is not retained, and since rev 1.3
`safety.retained` is false (section 4, ruling Q4; open question 7). If MCR states that the 222 was tested with the OG110AF as worn, it becomes a $3.59 head-worn line
(worst case $987.86) and the NO-ATTACH record names it.

**D3 goggle steps.** At a chemical-splash step the OG110AF comes off and an OTG indirect-vent goggle (Uvex Stealth OTG
S3970HSF, $27.59 at Zoro, extract; site PPE, not in the BOM) goes over the G2, which keeps its Chums cord. The camera
stays on the TELESIN carrier, so no PPE changes for the camera. The goggle strap runs below or over the 38 mm band at the
back of the head. Two risks, both checked in M29: the carrier's lower edge must sit wholly above the goggle's top frame,
with nothing under the goggle's seal or strap (R-SAF-1 "without gaps"); and the goggle frame must not occlude the lower
part of the camera image (the axis is 10° down).

### Block diagram

```
HEAD, STRAP-BORNE (TELESIN band)                     BELT / POCKET
[Camera Module 3]-8 cm FFC-[Arducam Tx]==2.13 m Cat6 (2 strap clips, nape, collar)==[Arducam Rx]-200 mm FFC-[Pi 5 2 GB + Active Cooler]
 on the printed carrier, axis 10 +/- 2 deg below the carrier datum                                         |
                                                                                       Picamera2 full-res frame / crop
HEAD, NOSE-BORNE                                                                            |                  |
[OG110AF protector]  nothing attached                                          PaddleOCR v5 ncnn (CPU)   zxing-cpp
[Even G2 A]--Chums cord on the G2 temple tips                                               \                  /
   ^   |                                                                   assistant engine (task graph, k-of-n, policy,
   |   | LC3 mic frames (glasses.mic_audio)                                pre-cues, gates) <--- VLM verdicts
   |   v                                                                         |   ^ "next"/"confirm"         ^
   |  BLE (the Pi's own radio)                  POST /api/display on 127.0.0.1   |   |                          |
   +-------------------------------- men-g2-ble-gateway (Python, bleak) <---------+   +-- Vosk <-- liblc3       |
                                                                                                                |
            Pi --- site Wi-Fi, or a phone hotspot (Bluetooth off) --- one image per call (crop <= 1000x1000, or the
                                                       frame downscaled to 1000 px wide) --> Claude Haiku 5.5

Co-primary, once Even grants enterprise access and the unit runs Enterprise-enabled firmware (install route unpublished):
            Pi --- Wi-Fi socket ---> Android app (Even enterprise SDK) --- BLE ---> G2 (phone in the display path)
Third (A-fallback): an Even Hub app inside the Even consumer app on a phone.
```

The fast path is camera → Pi → OCR or decoder → engine → gateway → G2, all on the Pi. The VLM path goes out to the cloud
for the check and returns the same way. Voice goes G2 microphones → gateway → liblc3 → Vosk → engine, all on the Pi.

## 2. Kill facts

| # | Kill fact | Finding | Source | Status |
|---|---|---|---|---|
| a | Text path with no vendor cloud: host, SDK, latency | Section 2a. **Primary:** the Pi hosts men-g2-ble-gateway on stock firmware v2.2.20; no phone, app or vendor cloud in the path. **Co-primary:** an Android app on the Even enterprise SDK (alpha, by application; Even supplies the first enterprise image after approval, by an unpublished route; `startOta` cannot install it). **Third:** Even Hub. | `data/g2-display-path.yaml#g2path-men-g2-ble-gateway`, `#g2path-enterprise-enablement`, `#g2path-even-hub-path`, `#g2path-lofi-fast-latency-by-branch` | Gateway on the delivered unit's firmware → **M27** step 1; latency → **M1**; enterprise route → **M27** step 2 |
| b | Camera close focus and label_px ≥ 12 | **Focus:** autofocus from 10 cm, so 40-45 cm work is in range.<br>**Resolution:** 4608 px / 66° = 69.8 px/deg, so a 2 mm character at 400 mm is **20.0 px**; in the 2304 x 1296 binned mode it is 10.0 px (fails).<br>**Frame rate:** 14.35 fps at full resolution, 56.03 fps at 2304 x 1296 (imx708 mode list). | `data/sensing-compute-power.yaml#rpi-camera-module-3`; [cmio-camera.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc) (read); calc `label_px` | Resolved for full-res frames and crops; fps through the extender → **M3** |
| c | No CSI run > 500 mm unless an extender is a BOM line | Camera → Tx: 8 cm FFC; Tx → Rx: 2.13 m Cat6 patch cable (not CSI; line 14); Rx → Pi 5: 200 mm 22-to-15-pin FFC. The longest CSI run is 200 mm. The U6248 kit is BOM line 6; Arducam says it works with the Pi 5 and Camera Module V3, up to 15 m. | [Arducam docs](https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/) (read); `data/lofi-parts.yaml#arducam-lan-extension-kit-u6248`, `#rpi-5-camera-cable-200mm` | Resolved |
| d | Compute, RAM and power | **Board:** Pi 5 2 GB; RAM in section 2d (37-49% free on sourced items plus an ASSUMED gateway line; rule ≥ 30%).<br>**No 5 A source:** the FC41 gives 5 V 3 A, so the Pi 5 limits its USB ports to **600 mA**, and "The fan connector pulls from the same current limit as USB peripherals". Nothing is on USB; BLE and Wi-Fi are on-board.<br>**Runtime 3.9-9.0 h:** 73 Wh x 0.81 / 6.55 W = 9.0 h on the bare-board typical current; 73 x 0.81 / 15 W = 3.9 h at the 5 V 3 A ceiling (M16).<br>**Conversion 0.81:** an UNVERIFIED proxy from other banks' 5 V ratings (`power.conversion_eff`).<br>**hot_swap: false** ($1,005.76 > $1,000, section 4). | [power-supplies.adoc](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc) (read); frequency-management.adoc (read); `data/lofi-parts.yaml#baseus-enerfill-fc41-20k` (extracts) | RAM → **M28**; load → **M16**; Wh and efficiency → **M15** |
| e | Z87.1+ OTG protector: fit over the glasses, mass, T | **G2 A frame:** lens width 47.7 mm, bridge 22.6 mm (vendor page, read); front ≥ 118 mm (derived); hinge-to-hinge 132 mm (extract).<br>**OG110AF:** "fit over most prescription eyewear"; inside dimensions not published.<br>**Mass:** `mass.head.protector` **57.3 g**, the only figure for this product: a packaged upper bound from a case of 144 (UNVERIFIED). Rev 1.1 borrowed 43 g from another product (ASSUMED).<br>**T:** VLT 0.90 (UNVERIFIED) x G2 0.98 = 0.88.<br>**Rating:** Z87+ in reseller extracts only (Arbill, BHID, Magid, Lawson). The edition is a CONFLICT: Zoro and Thomas extracts say 2020, Hisco and PK Safety say 2025. No primary page was readable on 2026-12-05. | [G2 A product page](https://www.evenrealities.com/products/g2-a) (read); `data/lofi-parts.yaml#mcr-safety-og110af.z87_plus`; `data/eye-protection-integration.yaml#eyepro-mcr-og110af` | **M12** try-on, **M12-HF** lateral rod check, **M7** mass, **M13** T; marking: **M26**, the user's wear-gate record, can only lower `safety.z87`; the grade rises only by a maker page read on a host the user allows (P12) |
| f | Camera aim angle | **Design setting:** the carrier holds the optical axis **10° ± 2°** below its datum edge, which is set level with the head upright at each donning (section 6 step 5).<br>**Basis:** Sprague et al. 2015 pitched head-mounted scene cameras 10° down; their eye-in-head vertical SD was 8.0°, rarely beyond about 15°.<br>**Coverage:** with the 41° vertical field, directions from 10.5° above to 30.5° below the camera's horizontal stay in frame. For a camera at eye level, as in Sprague's rig, that is also the eye-gaze range.<br>**Parallax (new):** the camera sits at the forehead, above the eyes. With its optical centre about 70 mm above and 20 mm ahead of the eyes (ASSUMED: the carrier is not drawn; M20), eye gaze at 40 cm is in frame from about 20° up to about 20° down, and only to about 17° down at 30 cm, so the downward bias of Sprague's 10° is lost. M20 sweeps the wedge (0/10/20°) and keeps the one that centres bench work at 30-45 cm.<br>**New risk:** a strap can shift on the head. Glasses-form head-worn eye trackers slip enough to add 0.8-3.1° of gaze error in some systems (Niehorster et al. 2020, PMID 31898290), and a head strap is proposed to mitigate slippage (Zimmer et al. 2026, arXiv 2604.24331); no source measures a strap's own slip, so M20 logs pitch drift over 30 min. | [PMC4507831](https://pmc.ncbi.nlm.nih.gov/articles/PMC4507831/) (read via the PMC OAI API); `data/sensing-compute-power.yaml#rpi-camera-module-3.camera_vfov_deg` | Derived design setting (0.5); coverage and drift → **M20** |
| g | Voice in hangar noise (R-SNS-4) | **63.8 dBA**, derived in cycle 2 from the speech level at 1 m (NASA CR-3547), the ANSI S3.5 raised-effort spectrum, a measured own-voice gain on another glasses frame (arXiv 2403.19217) and +10 dB SNR for keyword spotters (arXiv 2109.07930). Rev 1.2 moves recognition to Vosk on the Pi. Vosk publishes only a clean-speech WER for this model (9.85% on LibriSpeech test-clean), no noise figure, so the limit is unchanged and stays a derivation, not a bound. | params `audio.asr_noise_dba`; Vosk [models.md](https://raw.githubusercontent.com/alphacep/vosk-space/master/models.md) (read) | **M19** at 60/65/75/85 dBA through the gateway and Vosk |

### 2a. Display path: gateway primary, enterprise SDK co-primary, Even Hub third

**Primary: men-g2-ble-gateway on the Pi** (`data/g2-display-path.yaml#g2path-men-g2-ble-gateway`; README, API.md,
`mentraos/g2/client.py`, `gateway_config.py`, `requirements.txt` and `example_pcm_record.py` in
raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway, read 2026-12-04/05).

- Licence MIT, $0. Python on bleak; the BLE layer is ported from MentraOS G2.kt. The README says: "No custom firmware
  required. works on official firmware(v2.2.20)". Its usage steps are written for Windows; Linux appears only in the
  liblc3 build steps (`linux_tested`: not stated).
- Text: `POST /api/display {text}`, "Fast text (lowest latency)". The call only enqueues the text and returns
  `"queued": true`. A queue loop sleeps `text_queue_interval_ms` (default 100), then pops one pending container update
  (the oldest-queued container, holding its newest text) and sends it; BLE packets are spaced by `ble_packet_gap_ms` 8.
  Fast text always writes the single full-screen container (`_display_fast_text` →
  `_queue_even_hub_command(container_id=text_container_id)` in `mentraos/g2/client.py`; API.md: "Clients cannot provide
  containerID values"), so a cue waits 0-100 ms (50 ms mean) before the BLE write, and a newer POST replaces any unsent
  one. A POST equal to the text already shown is skipped.
- **Cue ordering rule (engine).** Because one container carries every cue, the engine never POSTs a lower-class cue
  within one queue interval of an unsent ALERT. If both are due together it posts one merged text, ALERT first, and it
  re-POSTs an ALERT that a later POST replaced. Separate containers would need the layout path (`POST /api/display
  {elements}`), where each extra pending container waits one more interval (up to 2i); that path is not used.
- Page rebuilds: `_display_fast_text` also calls `_ensure_startup_page` and `_force_rebuild_if_dashboard_visible`, so the
  first cue after connecting, and any cue sent while the G2 dashboard is up, rebuilds the page first. M1 times both.
- Microphone: `glasses.mic_audio` WebSocket events carry base64 LC3 data (16 kHz, 10 ms, 40 B per frame; up to 200 B
  per event, `frame_size`). They are decoded on the Pi with Google liblc3 (Apache 2.0, a git submodule of the gateway).
  The gateway drops an audio packet identical to the one before ("Duplicate consecutive audio frames are suppressed",
  API.md; `_handle_audio_data` in client.py), so steady sound such as silence can leave gaps: the decoder inserts
  silence for each missing 10 ms frame before Vosk, and M27 step 1 counts decoded frames per second against 100.
  `glasses.touch` events (taps and swipes) also arrive.
- Security: the gateway listens on 0.0.0.0, port 8765, by default, and a blank `api_key` disables auth; MCP is off by
  default. The build binds it to 127.0.0.1 (or sets an `api_key`) and leaves MCP off.
- One BLE host at a time: the README says to turn the phone's Bluetooth fully off and force-close the Even app first, or
  the gateway may not detect the glasses. The Even app also updates the G2 firmware. The current G2 firmware is 2.4.0
  (research/g2-display-path.md, UNVERIFIED), newer than the v2.2.20 the gateway names. Whether the gateway works on the
  delivered unit's firmware is M27 step 1 (Q3). So, on arrival and before any Even-app pairing if setup allows, record
  the firmware version and run the gateway; record the version again after onboarding (research/g2-display-path.md,
  arrival step 2). If the gateway fails, the Pi-host branch has two other community hosts: even-g2-rs (Rust, "real Even
  G2 hardware over Linux BlueZ", `#g2path-even-g2-rs`; firmware not stated), the better fit for a Pi, and even-g2-js,
  verified on firmware 2.4.0.24 from Chrome on macOS (`#g2path-even-g2-js`; Linux listed but unverified).

**Co-primary: an Android app on the Even enterprise SDK** (`#g2path-enterprise-enablement`).

- Alpha, "access by application": register on the Even Hub portal and apply under its Enterprise tab. "After approval,
  follow the onboarding instructions to obtain device licenses and Enterprise-enabled firmware" (flutter_enterprise_sdk
  README, read). Each developer account includes three free device licences for development and testing.
- The enterprise route uses GATT service `...8450`, with "No old-service fallback". A community map of stock firmware
  lists no 8450 service (UNVERIFIED).
- **`startOta` cannot install the first enterprise image.** The SDK's G2 OTA requires that "The pair must be READY"
  (`ota_requires_ready_pair`), and READY needs the 8450 service. So `startOta` can only update a unit that already runs
  enterprise firmware. Even supplies Enterprise-enabled firmware after approval (README step 3); how, and by whom, the
  first image is installed on a retail unit is not published (`first_enterprise_image_install_route`, ASSUMED until
  Even answers).
- No vendor cloud at runtime: "our servers are not part of the runtime connection between your app and the glasses"
  (Even SDK announcement, read 2026-12-04). The phone is in the display path.

**Third: Even Hub** (`#g2path-even-hub-path`). Apps run inside the Even consumer app on the phone, so a vendor app is in
the runtime path. It needs no enterprise approval.

**R-AI-1 sums by branch** (`#g2path-lofi-fast-latency-by-branch`). Each sum is capture 70 + transfer 15 + crop 0 + OCR
detect + recognise 67 + decide 5 + the display terms below; transfer, crop and decide are ASSUMED (M3, M5, M4).

- **The detect term (cycle-4 fixer).** The record's sums use the Qengineering README's detect time, 183 ms, which
  states no input size. The rev 1.3 crop rule fixes the detector's input at the 768 x 768 window (589,824 px;
  `max_side_len` 960 leaves it unscaled). Both README examples reach the detector smaller: the system example
  WillekePass.jpg (863 x 546) at 800 x 512 = 409,600 px, and the det example 11.jpg (500 x 500) at 448 x 448 = 200,704
  px (`DetResizeImg` in src/main.cpp; code and images read 2026-12-05 from
  raw.githubusercontent.com/Qengineering/PaddleOCR-Lite-Document). Scaled by pixels (ASSUMED), the window takes 264 ms
  (x 1.44) to 538 ms (x 2.94). The README's Pi 5 figures are also exactly half its Pi 4 ones (366 / 134 ms), and
  main.cpp prints no timing. So `latency.fast.ocr_detect` is an ASSUMED **264 ms**, the lower end. That adds 81 ms to
  every branch: **R-AI-1 = 664 ms against 600, an honest miss** (Rule 4), and up to 938 ms at the det-example scaling.
- **The crop term.** Cutting the window costs no search and no copy (a numpy view), but handing it to the resident
  detector process (section 6 step 4) is untimed, so `crop_localise` is an ASSUMED 0 ms.
- **Levers, in order.** M5 times cue to boxes on the real window. If the miss holds, `max_side_len` 640 on the same
  window gives the detector 640 x 640 = 409,600 px, the system example's input; detector text is then 16.7 px tall
  (unbenched), and the recogniser still crops its boxes from the full-resolution window (`system()` in main.cpp). M1
  and the gateway queue interval trim the display terms; `gateway_queue` does not change without a source.

| Branch | Display terms (ms) | Fast path, detect 264 ms (ASSUMED) | On the README's 183 ms | Against 600 ms |
|---|---|---|---|---|
| Gateway, default queue interval 100 ms (the params value) | queue 50 mean + BLE ack 176 + frame 17 | **664** mean, 714 at the longest queue wait | 583 mean, 633 | fails (on the README figure the mean meets) |
| Gateway at a queue interval of i ms | queue i/2 + 176 + 17 | 614 + i/2 mean, 614 + i worst | 533 + i/2, 533 + i | fails for every i (on the README figure both meet for i ≤ 67; whether values below 100 are stable is not documented, M1 sweep) |
| Pi host with no queue (a patched gateway that writes the BLE command directly; the stock fast-text path always queues) | 176 + 17 | 614 | 533 | fails (meets on the README figure) |
| Enterprise SDK app on a phone (co-primary) | relay 10 + 176 + 17 | 624 | 543 | fails (meets on the README figure) |
| Even Hub (third) | relay 10 + text-update call 83 + 17 | 531 (call time, not paint; UNVERIFIED) | 450 | meets on paper |

Every display figure is an acknowledgement or call time, not a photon time.

**M1 convention.** M1 measures from the host timestamp of the `POST /api/display` call to the first photon on the lens
(photodiode or 240 fps video), so the queue wait, the BLE write and the refresh wait are all inside it. Pass: p95 ≤
**260 ms** on the Pi-host branch (`photon_budget_pi_host_ms` = 600 − (543 − 176 − 17 − 10)), and ≤ 250 ms on the phone
branches, measured from the app's `updateText` call. Both lines rest on the README's 183 ms detect. At the ASSUMED
264 ms they shrink by 81 ms, to 179 and 169 ms, below the 243 ms that the default's display terms take on paper. So M5
runs first, and the M1 line is 600 − (capture + transfer + the M5 cue-to-boxes time + recognise + decide), less the
10 ms relay on the phone branches. It is measured at the default interval (100 ms) and at the minimum
stable interval (sweep 100 / 50 / 20 / 8 ms; "stable" means no dropped or reordered cue in 1,000 sends). On paper the
default gives 243 ms mean and 293 ms at the longest wait, so the default is expected to fail at p95, and the build sets
the minimum stable interval. M1 also times: an ALERT then a CUE posted 20 ms apart (the ALERT must render, under the
ordering rule above); the first cue after connecting; a cue sent while the G2 dashboard is visible (both rebuild the
page); and every run under full load, with `glasses.mic_audio` streaming and a crop upload every 5 s over 2.4 GHz
Wi-Fi, because the Pi 5's one radio carries both BLE and Wi-Fi.

**Is a phone still needed?** Not for display or voice. The Pi needs internet only for the VLM checks: site Wi-Fi, or a
phone used as a hotspot with its Bluetooth off. Without internet the OCR, 2D-code, task-graph and voice paths still run.
The co-primary and third branches need an Android phone. The phone stays excluded from the BOM (section 11).

**Recogniser.** Vosk small-en-us-0.15 on the Pi: 40M download, "Lightweight wideband model for Android and RPi", Apache
2.0, and Vosk says small models need "about 300Mb of memory in runtime"
([models.md](https://raw.githubusercontent.com/alphacep/vosk-space/master/models.md), read). It runs in grammar mode
with the phrase list `["next", "confirm", "[unk]"]`, in the form of Vosk's `test_words.py` example (read). The audio is
decoded on the Pi: LC3 frames from `glasses.mic_audio` → liblc3 (16 kHz, 10 ms frames) → 16 kHz PCM → Vosk.
Rev 1.3 names it in a leaf: `audio.asr_engine` = `vosk-model-small-en-us-0.15`, citing
`data/lofi-rev1-3.yaml#vosk-model-small-en-us-0-15.model` (models.md row, read with curl 2026-12-05). Voice never
leaves the Pi. The unscored egress report (P6 rule 2) still lists voice as on-site only by assumption, because it
recognises a named recogniser only through a `data/software-platforms.yaml` record; moving the record there is a
cycle-5 follow-up.

**Zone check site (rev 1.3).** The aseptic-zone check (`ai.channels.zone`) runs **off-site**, in the same Claude Haiku
5.5 poll as the step check: one image every 5 s, judged in the cloud. The Pi runs no hand or zone detector (sections
2d and 6 step 4 budget only OCR, zxing and Vosk).

- **Image per call (cycle-4 fixer).** A sensor-resolution crop (at most 1000 x 1000 px) spans at most 1000 / 69.8 =
  14.3°, about 100 mm at 400 mm: too narrow to show the hands and a zone boundary (a cabinet sash or a sterile field)
  together. So when a count or detail check is due, the call carries the sensor-resolution crop of the gate region
  (`ai.channels.count.min_px` note); otherwise it carries the full 4608 x 2592 frame downscaled to 1000 x 563 px (66°),
  for the step and zone checks. That is 36 x 21 = 756 image tokens by the ceil(w/28) x ceil(h/28) rule in the notes of
  `data/software-platforms.yaml#anthropic-claude-haiku-5-5`, fewer than a 1000 x 1000 crop's 1,296. One image per
  call either way, so the one-image round-trip proxy (`latency.vlm.cloud_roundtrip`) and the per-call cost bound in
  section 11 still hold. The zone check is skipped on a poll that carries a count or detail crop. The step check's
  sources were also measured on whole egocentric views (SigmaCollab single frames, `data/lofi-rev1-3.yaml`; Pro2
  Bench 8 s smart-glasses clips, `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses`), not on crops.

Consequences:

- **Egress.** With no internet the zone check stops with count, detail and step. Cycle 3's what-if for an off-site
  zone check gave before-commit **0.537** (cycles/cycle-003.md, egress section), under R-AI-5's 0.6. The rev 1.3
  rerun is in section 9.
- **What the egress report cannot see.** P6 rule 2 marks off-site only the channels on the vlm latency path and
  `audio.*` leaves that cite a cloud record. The simulator times zone breaches on the fast path, so the report counts
  zone as on-site whatever this text says. The fix is in the simulator (route zone by a `path` key, as step is
  routed), a cycle-5 follow-up for its owner; this design adds no unread key for it.
- **Timing.** In the simulator a zone breach is reported after the fast-path latency (the `latency.fast` sum, 664 ms).
  In this design it waits
  for the next 5 s poll and the VLM round trip (R-AI-2, 3,516 ms), so the simulated zone timing is optimistic, as is
  `zone.recall` 0.5 (ASSUMED; research/perception-gaps.md F1 calls it probably optimistic for a 0.2 fps VLM).

### 2d. RAM budget for the Pi 5 2 GB

The 2 GB board is used only while the sourced items fit with at least 30% of RAM free. 2 GB = 2,147 MB (2^31 B).
MemTotal on the board is lower (firmware and kernel reservations, not published); M28 checks against MemTotal.

| Item | MB | Basis | Source and grade |
|---|---|---|---|
| Raspberry Pi OS Lite (64-bit) at idle | 266 | highest secondary figure (another gives 177 MiB = 185.6 MB) | UNVERIFIED, CONFLICT: search extracts of https://magazine.raspberrypi.com/articles/make-your-ram-go-further-raspberry-pi-os-memory-optimisation-tips and https://www.fast.io/resources/openclaw-raspberry-pi-os-lite-headless-setup-agent/ (seen 2026-12-04) |
| PP-OCRv5 mobile (ncnn) peak | 335.7 | Raspberry Pi 4B, fp32, det `max_side_len` 768, classifier on. **Valid only on crops of at most 768 px.** | read: https://raw.githubusercontent.com/avafly/paddleocr-ncnn-cpp/611e5bf8a3551917c832b524a4968991905c6756/README.md and its config.json |
| Picamera2 full-resolution buffers, 2 | 95.6 | 4608 x 2592 x (3 B BGR888 + 1 B packed raw) per buffer | derived from `data/sensing-compute-power.yaml#rpi-camera-module-3.res_h_px` and picamera2.py (read) |
| zxing-cpp binarised image | 11.9 | 1 B/px at 4608 x 2592; a lower bound | read: https://raw.githubusercontent.com/zxing-cpp/zxing-cpp/master/core/src/BitMatrix.h |
| **Vosk small-en-us-0.15 runtime** (new) | **300** | "about 300Mb of memory in runtime" for small models | read: https://raw.githubusercontent.com/alphacep/vosk-space/master/models.md |
| **liblc3 decoder state** (new) | 0.003 | about 3 kB per channel: `LC3_DECODER_MEM_T(10000, 16000)`, 740 float entries plus the struct; liblc3 "does not rely on any dynamic memory allocation" | derived from https://raw.githubusercontent.com/google/liblc3/main/include/lc3.h and lc3_private.h (read 2026-12-05; LP64 assumed on aarch64) |
| **men-g2-ble-gateway process, MCP off** (new, fixer) | 80 | CPython with aiohttp, bleak, Pillow and PyYAML; `gateway_mcp` (fastmcp) is imported only when MCP is enabled (`gateway_server.py` line 183, read 2026-12-05). Context, not a Pi figure: importing those four packages in CPython 3.13.18 on x86_64 in this sandbox took RSS from 10.7 to 39.8 MB (fixer; a red-team run saw 50.1 MB) | ASSUMED: not published; replace with M28 (`ps` RSS of the gateway process) (0) |
| **Sum, 2 buffers** | **1,089** | **1,058 MB free = 49.3%** | |
| Sum, 6 XBGR8888 video-default buffers | 1,352 | 795 MB free = 37.0% | |

- **The OCR crop (rev 1.3, B-57(5)) adds 0 MB.** The fixed 768 x 768 window is a numpy basic slice, which is a
  view of the still already counted in the Picamera2 line ("All arrays generated by basic slicing are always views of
  the original array",
  [basics.indexing.rst](https://raw.githubusercontent.com/numpy/numpy/main/doc/source/user/basics.indexing.rst), read
  2026-12-05). The detector's own copies of the window (the 1.77 MB shared-memory copy the resident detector process
  takes, section 6 step 4; `img.copyTo`; the ncnn input) are part of the OCR working set. The 335.7 MB line stands in for that set: it is the avafly port at `max_side_len` 768 with its
  classifier on, a proxy for the Qengineering port the build uses (DB 0.3 / 0.5 / 1.6, classifier off, section 6 step
  4), whose own peak is unpublished. Because the window is 768 px, the proxy's "valid only on crops of at most 768 px"
  condition holds by construction. M28 reads the real peak.
- **Not published, so not in the sum:** the engine's Python and numpy, the Picamera2 and libcamera runtime, the CMA
  reservation and zxing's working set beyond the bitmap. Also not in the sum, though small: the VLM poll's downscaled
  frame (1000 x 563 x 3 B = 1.7 MB, section 2a) and its JPEG encoding buffer.
- **The 30% rule** allows up to 1,503 MB used (0.7 x 2,147). The unpublished items must stay under **414 MB** (two
  buffers) or **151 MB** (six buffers). Rev 1.1 had 794 / 531 MB of margin; Vosk takes 300 MB of it and the gateway
  line 80 MB.
- **Fallback if M28 fails, in order:** (1) two camera buffers, never the six-buffer default; (2) Vosk off, with step
  confirmation by a G2 temple tap (`glasses.touch` events), which frees about 300 MB, but only where the tap is allowed
  and works: never at BSL-2 (section 7a step 5: no gloved hands on a G2 that cannot be disinfected), and elsewhere only
  if M23 shows the touch area reachable past the OG110AF temple with nitrile and mechanic's gloves. Otherwise a failed
  M28 goes straight to (3); (3) the 4 GB board (`data/lofi-parts.yaml#rpi-5-4gb`, $110 PiShop, $130 Adafruit,
  extracts): BOM $984.94, but worst case **$1,029.02** (> $1,000), so a failure at this step re-opens the budget
  review. It is not a silent swap.

## 3. Trade tables

### 3a. System options

| Option | Display | Camera at 2 mm / 40 cm | Compute and text path | Vendor cloud in display path | BOM (excl. phone) | Verdict |
|---|---|---|---|---|---|---|
| **A. Chosen:** G2 A + CM3 on a strap carrier over the LAN extender + Pi 5 2 GB CPU + **Pi-hosted gateway** + Haiku crops | 576 x 288 canvas, 27.5°, 1,200 nits, T 0.88 with protector, 36 g | 20.0 px full-res, autofocus 10 cm, 14.35 fps | Pi 5 CPU OCR 250 ms on the README figures (331 ms at the ASSUMED 264 ms detect); gateway on the Pi → BLE | No (no app, no cloud) | **$952.44** (worst $984.27) | Meets budget and label_px; meets the mean latency only on the README's detect figure (664 ms at the ASSUMED detect, section 2a). Head mass 218.8 g (target 130). Not ethanol-cleanable. No hot swap. Depends on the gateway working on the delivered firmware (M27 step 1) and on M28 (RAM). |
| A-co (co-primary): as A, text through an Android app on the Even enterprise SDK | same | as A | Pi → Wi-Fi socket → app → BLE; 543 ms (624 at the ASSUMED detect) | No (first-party statement); the phone is in the path | as A ($0 SDK, three free licences) | Vendor-supported. Needs Even's approval and Enterprise-enabled firmware on the unit, which Even supplies by an unpublished route (`startOta` cannot install it). Used if the gateway fails M27 step 1 or M1. |
| A-fallback (third): as A with an Even Hub app | same; Even Hub canvas 576 x 288 (`data/cots-display-glasses.yaml#even-hub-sdk`) | as A | app inside the Even consumer app on the phone; 450 ms call-time proxy (531 at the ASSUMED detect) | Even app in the runtime path; cloud open (Q1) | as A | Only if both branches above fail. |
| **B. G2 A + Arducam B0471 16 MP IMX519 USB 3 UVC camera** | as A | 20.5 px full-res; 9 fps (docs; product page 8, CONFLICT), capture ≥ 111 ms | USB 3: 296 mA + fan within 600 mA | No | $129.99 (extract) replaces CM3 + U6248 + camera cable + Cat6 cable ($94.48 order, $99.22 worst): BOM **$987.95**, worst **$1,015.04** ($1,030.04 at the struck-through $144.99) | **Not adopted:** worst case over $1,000; module mass not published; a USB 3 cable from the forehead to the belt is a new risk. `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`; [Arducam USB3 UVC docs](https://docs.arducam.com/UVC-Camera/USB3-UVC-Camera-Kit/Introduction/) (read). |
| B2. Arducam B0290 16 MP IMX298 USB 2 | as A | 22.2 px and 10 fps only in an HTML-commented block of the selection guide | 200 mA + fan | No | $49.99-89.99 (extracts); worst **$975.04** | **Not adopted:** resolution and field not on any rendered page; mass not published. |
| B3. Arducam B0474 12 MP IMX708 USB 3 | as A | 20.0 px if its full mode is 4608 px wide (extract) | 272 mA + fan | No | $144.99 (extract): BOM **$1,002.95**, worst **$1,030.04** | **Not adopted:** over $1,000 at order prices and at the worst case; mass not published. |
| C. Rokid Glasses all-in-one | green mono 480 x 398, 23° (UNVERIFIED), 49 g | 12 MP, 109° (UNVERIFIED): about 10-11 px if the sensor is about 4,000 px wide (ASSUMED) | apps on the phone (CXR-M SDK) | Not documented | $599 + protector $7 + retainer $9.99 ≈ $616 | Fails label_px. |
| D. Brilliant Labs Frame + Linux host | monocular, 640 x 400, 20° | 720p camera: too few pixels at 40 cm | Python BLE host, no phone | No | $349 + Pi + bank | Monocular; camera far short of label_px. |
| E. Option A + Raspberry Pi AI HAT+ 13 TOPS | as A | as A | Hailo-8L local detection | No | $952.44 + $70 (UNVERIFIED launch price) = **$1,022.44** | Over budget. CPU OCR meets R-AI-1 on paper only on the README's detect figure (section 2a); the HAT stays out on budget. |

Sources: `data/cots-display-glasses.yaml#rokid-glasses`, `#brilliant-labs-frame`, `#even-realities-g2`;
`data/sensing-compute-power.yaml#rpi-ai-hat-plus-13`; `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`,
`#arducam-b0474-imx708-usb3`; `data/g2-display-path.yaml` (branch latencies). B0290:
https://docs.arducam.com/UVC-Camera/USB2-UVC-Camera-Kit/Specs-and-Selection-Guide/ (read).

### 3b. Camera carrier trade (route C)

The camera and Tx board must ride on something that is not the protector. Options seen 2026-12-05 (search extracts
unless marked):

| Option | Price | Mass | Fit and risks | D3 goggle steps | Verdict |
|---|---|---|---|---|---|
| **A. TELESIN GP-HMS-T04 head strap + printed PETG carrier**, with a 2-prong tab on the strap's 3-prong mount | **$7.34** (B&H 1652536-REG) | **80 g** (B&H spec extract) + carrier 8 g (ASSUMED, M9) | Elastic band 38 mm wide, with buckles; the circumference range is not published (M29). Pitch is set by the prong hinge and the carrier wedge. It rides above the ears, clear of the protector and the G2 temples. | yes: the band and carrier stay on; the goggle strap runs below or over the band at the back; the carrier's lower edge must sit wholly above the goggle's top frame (M29) | **Chosen:** the cheapest strap with a published price and mass; nothing on PPE or on the G2. `data/lofi-parts.yaml#telesin-gp-hms-t04-head-strap` |
| B. Fenix two-strap 25 mm headband + printed carrier | $12.77 sale, $15.96 (BatteryJunction, https://www.batteryjunction.com/products/fenix-headband) | not published | a lamp band with a top strap (less slip); a printed adapter replaces the lamp bracket | as A | Rejected: dearer, and its mass would be a new ASSUMED leaf |
| C. Carrier clipped to a G2 temple | $0 (printed) | about 8 g (as the carrier) | The G2 temple tip holds "the antenna, the processor, and the battery" (Even blog, read with curl 2026-12-05). The OG110AF would have to close over the carrier (a three-layer fit, M12). The camera would slip with the frame and load the G2 hinge, and the clip may cover the temple touch area. | no: the clip would sit under the goggle's seal or strap, a gap and a three-layer fit | Rejected |
| D. Uline S-24620 ratchet face-shield headgear | $11 ($10 at 10+) (UNVERIFIED: search extract of https://www.uline.com/Product/Detail/S-24620/Safety-Glasses/Uline-Headgear) | not published | part of a face-shield system, so a camera on it is again an accessory question; a bare suspension is bulky | no: face-shield headgear is a separate PPE system worn with or instead of the goggle | Rejected |
| E. Clip on a site bump cap | — | — | Bump-cap instructions say "Do not modify or remove original component parts or adapt for the purpose of fitting attachments unless recommended" (UNVERIFIED: search extract of https://www.ergodyne.com/sites/default/files/2023-08/skullerz-8951-8952-bump-cap-instructions.pdf) | no: a camera on a bump cap is a PPE modification at every step | Rejected: modifies PPE |

Also seen and not chosen (extracts): GoPro Head Strap 2.0 $24.99-26.99 (mass CONFLICT 96-136 g); Revo AC-AHSM-2 (88 g,
price not shown); SmallRig 5724 $15.99-19.99 (50-65 cm, about 122 g); Ulanzi C098 (about 220 g). No source covers a
camera band worn with earmuffs or a bump cap. The strap sits above the earmuff cushions; M29 checks both.

### 3c. G2 retention trade

| Option | Price (worst) | Mass | FOD consequence (R-SAF-4) | Verdict |
|---|---|---|---|---|
| **Chums Universal Fit 3 mm rope cord (adult) on the G2 temple tips** | $9.99 Campmor ($9.99 worst); the $8.99 Sportsman's p262281 listing is the youth size (MPN 12111100), excluded | 8.5 g (Campmor extract, "0.3 oz.") | The G2 hangs on its cord if it slips off. The moulded ends "fit nearly any size of eyewear frame" (extract); the end-size range and the G2 temple-tip thickness are not published, so the grip and any antenna or touch-area effect are M12 and M23. | **Chosen.** `data/lofi-parts.yaml#chums-universal-fit-3mm` |
| Even G2 Chain (Even's own) | $79 (read with curl 2026-12-05, InStock) | not published | "keeps Even G2 close and easy to put on and take off"; attachment not published | Rejected: the worst case would be $1,053.28 |
| Croakies Terra on the protector, G2 tethered to it by 2 printed clips (rev 1.1) | $10 | 14.2 g + 2 g clips | — | Removed: both are accessories on the rated protector (section 1a) |
| No retainer | $0 | 0 | the G2 can fall as FOD | Rejected: fails R-SAF-4 |

### 3d. Lighter strap search (rev 1.3): none qualifies, the TELESIN stays

Rev 1.3 replaces the TELESIN only with a strap that has the same 3-prong mount (so the carrier's 2-prong tab fits
unchanged), a band about 38 mm wide per its own source, a published mass clearly under 80 g at grade 0.5 or better,
and a named US seller with a price. A cycle-4 scout spent 15 web searches (2026-12-05), and the cycle-4 red team
added two light candidates (Sabrent GP-HDST, HUMBLE), neither of which publishes its band width. Nothing met all four, so the
TELESIN GP-HMS-T04 stays (`data/lofi-parts.yaml#telesin-gp-hms-t04-head-strap`, 80 g, 38 mm, $7.34; record and the
carrier drawing unchanged), and `mass.head.strap` and R-WER-1 do not move. Every entry below is a search extract
(UNVERIFIED). The scout kept no extract URLs, so each row says where its extract came from, or that the URL was not
recorded.

| Candidate | Mount | Band | Mass | US seller, price | Fails on | Extract |
|---|---|---|---|---|---|---|
| Intova HEL-MT2N (B&H 1053381-REG) | 3-prong thumbscrew | 1.6 in / 4 cm | 3.3 oz / 93.6 g | B&H | mass | scout, URL not recorded, 2026-12-05 |
| GoPro Head Strap + QuickClip ACHOM-001 | GoPro | 1.5 in (Crutchfield, Pack4Back) | 150 g (GoPro datasheet via rs-online), 100 g (Bike24), about 91 g (Pack4Back): CONFLICT, all over 80 g; B&H "Not Specified by Manufacturer" | B&H | mass | scout, URL not recorded, 2026-12-05 |
| DigitalFoto OA-H01 (B&H 1490055-REG) | 3-prong | not given | 3.5 oz / 100 g | B&H | mass, width | scout, URL not recorded, 2026-12-05 |
| TELESIN GP-HMS-T06 dual mount (B&H 1652537-REG) | 2 x 3-prong | — | 5.5 oz / 157 g | B&H | mass | scout, URL not recorded, 2026-12-05 |
| Hama 00004359 | GoPro | — | 84 g | no US seller seen | mass | scout, URL not recorded, 2026-12-05 |
| Sametop head strap | GoPro | — | 85 g (review roundup, no URL) | — | mass, source | scout, URL not recorded, 2026-12-05 |
| Ulanzi Go-Quick II CM027 / C020GBB1 | quick-release | — | 109 g ± 10 g | B&H | mass | scout, URL not recorded, 2026-12-05 |
| Sony BLT-HB1, BLT-UHM1 | Sony, not 3-prong | — | 91 g; 85 / 75 g | B&H | mount | scout, URL not recorded, 2026-12-05 |
| Neewer GP-71 | 3-prong | not published | not published | neewer.com $15.99 | mass, width | scout, URL not recorded, 2026-12-05 |
| MaxxMove MXM-W-HSTR24 | — | not published | package 0.3 lb (136 g with packing) only | B&H $15.00, special order | mass, width | scout, URL not recorded, 2026-12-05 |
| Xventure XV1-566-2 | — | not published | package 0.35 lb (159 g) only | B&H | mass, width | scout, URL not recorded, 2026-12-05 |
| Insta360 CINSTAV/D | two 2-prong mounts | not published | "0.33 oz" (Shopabunda; implausible) | B&H, out of stock | mount (a 2-prong mount does not take the 2-prong tab) | scout, URL not recorded, 2026-12-05 |
| Smatree, SUREWO, YI 88114 | — | not found | not found | — | mass, width | scout, URL not recorded, 2026-12-05 |
| "Action Pro Head Strap Mount" | "works with GoPro models" | not published | 30 g | desertcart.com.ar only (cross-border reseller), brand not identified | no named US seller | scout, URL not recorded, 2026-12-05 |
| Sabrent GP-HDST | GoPro thumb-screw mount (a review says an adapter is needed) | not published | about 2 oz (57 g); package about 0.09 kg | sabrent.com/products/gp-hdst | width, mount | red team, sabrent.com/products/gp-hdst and retailer extracts, 2026-12-05 |
| HUMBLE head strap mount | GoPro | not published | 60 g | desertcart only (cross-border) | width, seller | red team, URL not recorded, 2026-12-05 |

A package weight is only an upper bound and cannot show a mass under 80 g. The earlier exclusions in section 3b
(GoPro Head Strap 2.0, Revo AC-AHSM-2, SmallRig 5724, Ulanzi C098, Fenix) still stand. A strap that would qualify
needs a maker page with a net mass; M11 weighs the TELESIN with its mount on arrival, which is the quickest way to move
`mass.head.strap` off its extract.

## 4. Power tree, retention, head mass and cable list

```
Baseus EnerFill FC41 (73 Wh UNVERIFIED, 100 W)              [pocket, ~430 g]
 └─ built-in USB-C cable, 5 V 3 A ─> Raspberry Pi 5 2 GB    [belt pouch]
      ├─ FAN header ─> Active Cooler                         0.3 W (UNVERIFIED proxy: official case fan 60 mA x 5 V);
      │                                                      shares the Pi's 600 mA USB current limit
      ├─ Pi SoC + RAM + Wi-Fi + BLE (G2 host)                4.0 W bare-board typical, not an OCR load (M16)
      └─ CAM/DISP 0 ─ 200 mm FFC ─> Arducam Rx ─ LAN ─> Tx board ─ 8 cm FFC ─> Camera Module 3
                                                            1.0 W extender (ASSUMED; M17) + 1.25 W camera (250 mA x 5 V)
Even G2 A: own battery, 0.744 Wh (UNVERIFIED), charged in its case.    Phone: optional, own battery (hotspot only).
Sum of items: 6.55 W → runtime 9.0 h at 0.81 conversion (UNVERIFIED proxy; M15).
Ceiling: 5 V x 3 A = 15 W → runtime ≥ 3.9 h. Quote runtime as 3.9-9.0 h until M16.
```

The gateway uses the Pi's own BLE radio: no added part and no added load line.

**The G2's own battery may set the shift.** The G2 holds 0.744 Wh
(`data/cots-display-glasses.yaml#even-realities-g2.battery_wh`, UNVERIFIED); Even's FAQ says it "lasts up to 2 days on a
single charge" (`#even-realities-g2.runtime_h`), for its own typical use. Rev 1.2 streams its microphones continuously over BLE to the gateway and updates text every few seconds, a load
whose runtime is not published. System runtime is min(bank, G2); M16 logs the G2 battery every 10 min.

### No hot swap (power.hot_swap = false)

Hot swap needs a ≥ 65 W charger at the FC41 input (Baseus, extract), and the charger is a part:

| Item | $ | Source |
|---|---|---|
| Worst-case BOM (section 5b) | 984.27 | every line at its highest price seen |
| Cheapest ≥ 65 W USB-C PD charger seen: Ugreen Nexode Air 65 W | 21.49 | UNVERIFIED: search extract of https://pcworld.com/article/3186086/ugreen-tiny-65w-gan-charger-is-22-now-and-it-comes-with-a-fast-cable.html (undated deal, seen 2026-12-04) |
| **Total** | **1,005.76** | > $1,000 |

The rev 1.1 reasons still stand. Nothing is swapped: swapping the single pack reboots the Pi. Raspberry Pi's "happens
seamlessly" note is about a multi-port supply's outputs, not a charger at a bank's input. M18 (20 plug cycles under
load) is needed before `hot_swap` could be true.

### Retention (R-SAF-4)

**Rev 1.3: `safety.retained` is false.** The cycle-3 integrator ruled on open question 4 that R-SAF-4 covers the
protector: it is head-worn eyewear and falls the same way the G2 does. The ruling left two routes: retain the
OG110AF without creating a §5.6 accessory, or set `safety.retained` false. Rev 1.3 takes route (b). The leaf is a
`derived:` false that names the ruling, this section and the OG110AF record, so R-SAF-4 now fails honestly (credit 0)
instead of passing on an ASSUMED true.

- **The G2**, the electronic eyewear, is retained by its own Chums cord. If it slips off the nose it hangs at the neck.
  Whether the cord's ends grip the G2 temple tips is unpublished (end-size range and temple-tip thickness), so this
  half is untested until M12 and M23.
- **The camera, Tx board and carrier** ride on a buckled strap and are held only by it. The LAN cable is designed to pull
  out of the Tx board under a snag (breakaway, below); it then stays plugged at the Rx end and hangs from the belt, and
  the strap assembly stays on the head. Nothing on the carrier is a loose fastener (section 6 step 5).
- **The protector is not retained.** Its cord was removed (section 1a). If it falls it is a $7 polycarbonate FOD item
  with no metal parts (MCR and Arbill, extracts). Mitigations, none of which touch it: it sits snug over the G2 (M12);
  it is checked at each donning; at aircraft work it goes on the wearer's own item list for the FOD walk-down. These
  lower the risk but do not retain it, so R-SAF-4 is not met.
- **MCR cord 222: not added.** It stays out until MCR states that the 222 was tested with the OG110AF as worn
  (section 1a, open question 7). With that statement it is a $3.59 line (worst case $987.86).

**Route (a), a Z87+ OTG protector sold with its retainer in the same SKU, was searched and not taken.** Z87.1-2020
§5.6 applies to accessories "not sold with the original device", so a cord in the same box is not a §5.6 aftermarket
accessory (§2.3.2 covers accessories installed by the maker; whether a boxed cord the user fits counts as installed is
for the maker's leaflet to say). The one candidate that meets the three tests on paper is the **Bollé Safety Override
OTG, clear anti-fog, part 40054**. Every fact below is a search extract (UNVERIFIED); no maker or retailer page was read.
The scout kept no extract URLs: each cell names the sellers whose extracts it quotes, and reads "UNVERIFIED: search
extract, URL not recorded, seen 2026-12-05".

| Test | Override OTG 40054 (extracts, cycle-4 scout, URLs not recorded, seen 2026-12-05) | Holds? |
|---|---|---|
| Retainer in the same SKU | "Neck cord included", "adjustable cord" (Fisher, GovEts); "Supplied With: CORD" | on paper |
| Marking | frame Z87+, lens Z87+ U6; edition given as ANSI Z87.1-2010 with CSA Z94.3 | on paper (2010 edition) |
| Fit over the G2 A | "fits over prescription eyewear up to 135 mm wide"; G2 hinge-to-hinge 132 mm (extract, `data/eye-protection-integration.yaml#eyepro-dims-even-g2-a.hinge_to_hinge_mm`) | 3 mm margin, and only if both are the same measure: the G2's overall front width with end pieces is unpublished; no fit height against the G2's 41.3 mm lens height |
| Worst case ≤ $1,000 | $9.49 (Safety Glasses USA, Fullsource) to $21.00 (COPS+, backorder): 984.27 − 18.29 + 21.00 = **$986.98** | yes |
| Mass | 43 g (COPS+, Fisher) against 112.8 g and 68 g listings (CONFLICT, probably packed weights); the cord's mass is unpublished | no source for the cord |

Why not now: (1) every row is an extract, so `safety.z87` would drop from the OG110AF record's chain to a new extract
record at the same 0.5 at best, and the wear-gate hash would change; (2) the 3 mm fit margin rests on two unpublished
measures; (3) `safety.retained` true would still rest on the Chums grip on the G2 temple tip (M12, M23), which the
cycle-3 red team showed is unpublished, so the leaf would stay ASSUMED (grade 0) and R-SAF-4 would score credit 1 on an
assumption; (4) the cord's mass would enter `mass.head` as an ASSUMED summand (P13); (5) two cords would run behind the
neck. The Override becomes the rev 1.4 candidate if a host the user allows confirms the cord, the 135 mm fit and the
mass, and M12 passes with it over the G2.

### Head mass (R-WER-1)

| Leaf | g | Source | Borne by |
|---|---|---|---|
| `display_glasses` (G2 A) | 36 | `data/cots-display-glasses.yaml#even-realities-g2.mass_g` | nose and ears |
| `protector` (OG110AF) | 57.3 | `data/eye-protection-integration.yaml#eyepro-mcr-og110af.mass_g` (packaged upper bound, UNVERIFIED) | nose and ears |
| `g2_retainer` (Chums) | 8.5 | `data/lofi-parts.yaml#chums-universal-fit-3mm.mass_g` (UNVERIFIED) | G2 temples and neck |
| `camera` | 4 | `data/sensing-compute-power.yaml#rpi-camera-module-3.mass_g` | strap |
| `tx_board` | 15 | ASSUMED: M8 | strap |
| `carrier` (PETG carrier and 2 strap clips) | 8 | ASSUMED: M9 | strap |
| `strap` (TELESIN) | 80 | `data/lofi-parts.yaml#telesin-gp-hms-t04-head-strap.mass_g` (UNVERIFIED) | strap |
| `cable_head_share` | 10 | ASSUMED: M10 | strap |
| **Total** | **218.8** | | 101.8 g at the face, 117 g on the strap |

This is an **honest rise** from 132.2 g. The strap adds 80 g, and the protector now carries the only figure published
for this product (57.3 g, an upper bound) instead of another product's 43 g. R-WER-1 credit falls from 0.98 to 0.26. The
target's own source says "glasses-form comfort; headband designs can carry more" (requirements/requirements.yaml
R-WER-1), but the metric sums all head-borne mass, so strap-borne grams count the same as nose-borne ones (open question
5). M7-M11 weigh the parts.

### Cable list (every cable is a BOM line or part of one)

| # | From → to | Cable | Length | BOM line |
|---|---|---|---|---|
| C1 | Camera Module 3 → Tx board | 15-pin ribbon (kit) | 8 cm | 6 |
| C2 | Tx board → Rx board | Monoprice Cat6 patch cable, 24 AWG, in two strap clips, then the nape, then a collar clip, down the back to the pouch; the kit's own cable (1 m by analogy with Arducam's CSI-to-LAN bundle, UNVERIFIED) is a spare | 2.13 m (kit allows 15 m) | 14 |
| C3 | Rx board → Pi 5 CAM/DISP 0 | 22-pin mini to 15-pin FFC | 200 mm | 7 |
| C4 | FC41 → Pi 5 USB-C | built-in USB-C cable of the bank | not stated; if it does not reach the pouch, a 5 A cable is an order-day addition (M10) | 8 |
| C5 | Active Cooler → FAN header | fan lead | built in | 3 |
| — | G2 ↔ Pi | BLE, no cable | — | — |

**Length budget (C2).** The cable runs forehead → strap band → back of the head → nape → down the back → belt pouch.
A lower bound on that path from ANSUR II (half the head circumference + (stature − cervicale height − tragion to top of
head) + waist back length; n 6,068; computed 2026-12-05 from the GitHub mirror cited in section 6 step 5, UNVERIFIED) is
**855 mm at p50, 920 mm at p95, 948 mm at p99 and 993 mm at the maximum**, before the run inside the pouch to the Rx
board and any slack for head flexion. A 1 m cable leaves under 100 mm at p95, so the link is the 2.13 m Cat6 cable (line
14) and the spare length coils loose in the pouch (no ties). M10 checks it with a numeric pass line.

**Strain relief (drawing value, section 6 step 5).** The 8 cm ribbon is held in a printed channel on the carrier. The
LAN cable leaves the Tx board through a printed saddle on the carrier, then runs in two printed friction clips on the
strap band (one at the temple, one at the back). A pull on the cable loads the strap, not the RJ45 socket or the ribbon.

**Breakaway (M10).** A snag must pull the cable free before it moves the strap on the head. The Tx-end RJ45 plug has its
latch tab cut off (on the Cat6 cable, not the spare kit cable), so it holds by friction, and the strap clips and the
collar clip are friction-only. Under a snag the
cable pulls out of the clips, then the plug leaves the Tx board. The Pi logs the camera loss and the G2 shows "camera
link lost". Whether the Tx and Rx boards tolerate a hot unplug is not published (M10, M17).

## 5. BOM, worst case, order sheet and order-day checklist

### 5a. BOM summary (designs/lofi/bom.csv)

| Line | Part | Qty | Unit $ | Price evidence | Grade | Head-worn |
|---|---|---|---|---|---|---|
| 1 | Even Realities G2 A | 1 | 599.00 | Even product page, read 2026-12-05 | 1.0 | yes |
| 2 | Raspberry Pi 5 2 GB | 1 | 77.50 | official list price, read, which Approved Resellers "abide by" as a published maximum; order source PiShop (Approved Reseller list read 2026-12-05); PiShop's own offer unread | 1.0 | no |
| 3 | Active Cooler | 1 | 12.95 | PiShop, extract | 0.5 | no |
| 4 | A2 microSD 32 GB | 1 | 24.95 | PiShop, extract | 0.5 | no |
| 5 | Camera Module 3 | 1 | 29.25 | Adafruit, extract | 0.5 | yes |
| 6 | Arducam LAN extension kit U6248 | 1 | 58.74 | RobotShop US RB-Adu-226, extract | 0.5 | yes |
| 7 | Pi 5 camera cable 22-15 pin | 1 | 2.70 | Adafruit, extract | 0.5 | no |
| 8 | Baseus EnerFill FC41 20K 100 W | 1 | 79.99 | Baseus regular price, extract | 0.5 | no |
| 9 | MCR Safety OG110AF OTG protector | 1 | 7.00 | MCR shop, extract | 0.5 | yes |
| 10 | **Chums Universal Fit 3 mm, adult** (new) | 1 | 9.99 | Campmor, extract | 0.5 | yes |
| 11 | **TELESIN GP-HMS-T04 head strap** (new) | 1 | 7.34 | B&H, extract | 0.5 | yes |
| 12 | Polymaker PETG 1 kg | 1 | 19.99 | Staples, extract | 0.5 | yes (`head_worn` true: the carrier's priced line; the spool stays at the printer) |
| 13 | Condor Gadget Pouch | 1 | 19.25 | Evike, extract (2026-12-04, minimum advertised price) | 0.5 | no |
| 14 | **Monoprice Cat6 7 ft patch cable, 24 AWG** (new, fixer) | 1 | 3.79 | Monoprice, extract | 0.5 | yes (head end) |
| | **Total** | | **952.44** | 71% of dollars at 1.0; scorer 0.86 | | |

Every line has a seller, and no line grades 0. Each of the 12 lines at 0.5 names the refusing host, the tool and its
error (curl 403 from the sandbox proxy, no connection, or WebFetch ENOTFOUND, 2026-12-05; or "WebFetch not tried") in
its record's `price_src` or, for line 5, in the BOM notes. The Croakies line is removed.

**B-56 (Pi).** The Raspberry Pi Approved Reseller list for the United States
(https://www.raspberrypi.com/resellers/?country=United+States, read via WebFetch 2026-12-05) lists PiShop.us. Seeed and
Newegg are not on it. The PiShop page itself is not reachable (proxy 403, WebFetch ENOTFOUND), so the order price is
the PiShop extract, equal to the official list price that was read
(https://www.raspberrypi.com/news/price-increases-for-2gb-raspberry-pi-4-and-raspberry-pi-5/, $77.50 from 2026-10-01).
The same post says "These trusted partners abide by our official published maximum prices" (re-read via WebFetch
2026-12-05), so $77.50 is a read ceiling at PiShop, and the BOM cites it (`data/lofi-parts.yaml#rpi-5-2gb.list_price_usd`,
grade 1.0). **Acceptance 4's B-56 clause is not met:** no Approved Reseller's offer page was read (so PiShop's stock is
unknown) and the Newegg $95.99 seller is still unnamed (www.newegg.com and www.klarna.com: proxy 403). Whether a maker's
published maximum may back a reseller order line is open question 9; if the integrator rules not, the source column
goes back to `.price_usd` (0.5) and R-BUD-1 evidence falls from 0.86 to 0.82.

Headroom under $1,000: **$47.56** at order prices and **$15.73** at the section 5b worst case (it was $29.85 in rev
1.1). That $15.73 is the headroom for the cycle-4 P8 confirm switch (section 5e).

### 5b. Worst case: every line at the highest price seen

The rule is in the `data/lofi-parts.yaml` header, as adopted by the cycle-2 integrator. Per line, take the highest US
price seen for the same SKU from the maker, an authorised reseller or a first-party US retailer, in stock or not.
Excluded, each named below: a different SKU (colour, end size, pack or line), a marketplace or rebranded listing, a
listing whose seller is not shown, a non-US price, a bulk minimum order.

| Line | Order price | Worst price | Where | Seen but excluded (reason) |
|---|---|---|---|---|
| 1 G2 A | 599.00 | 599.00 | Even (read) | bundles at $758, $828, $948 (other SKUs) |
| 2 Pi 5 2 GB | 77.50 | **85.25** | Seeed (read 2026-12-05; ship-from location of this SKU not stated; not on the Approved Reseller list; counted conservatively) | Newegg $95.99, seller not shown (+$10.74) |
| 3 Active Cooler | 12.95 | **15.00** | SparkFun (extract) | — (Seeed $5.00, read, is lower) |
| 4 SD card | 24.95 | 24.95 | PiShop, SparkFun (extracts) | — |
| 5 Camera Module 3 | 29.25 | **33.99** | Micro Center (extract) | — |
| 6 U6248 | 58.74 | 58.74 | RobotShop US (extract) | Newegg $88.99, an up-to-10 m kit (other SKU); The Pi Hut GBP 60 (not US) |
| 7 Camera cable | 2.70 | 2.70 | Adafruit (extract) | — |
| 8 FC41 | 79.99 | 79.99 | Baseus regular (extract) | Newegg $103.99 (rebranded listing, no current price) |
| 9 OG110AF | 7.00 | **18.29** | Quill (extract) | Hisco $63.40 per box of 12 (pack) |
| 10 Chums 3 mm, adult | 9.99 | 9.99 | Campmor, Academy, Herring's (extracts; some may be another colour, counted) | Sportsman's $8.99, youth size (other SKU); Walmart $10.99 Royal, seller not shown (+$1.00) |
| 11 TELESIN strap | 7.34 | 7.34 | B&H (extract) | Walmart TELESIN headband $12.59, seller and SKU not shown (+$5.25) |
| 12 PETG 1 kg | 19.99 | **22.99** | PolyLite PETG wholesale list (other SKU, counted conservatively) | Newegg $45.52 Clear, marketplace seller KulievFrame (other colour) |
| 13 Pouch | 19.25 | **22.25** | Zoro, same SKU MA26-002 (https://www.zoro.com/condor-outdoor-products-gadget-pouch-black-ma26-002/i/G908107099/, extract) | $26.75 other colour (sold out) |
| 14 Cat6 7 ft | 3.79 | 3.79 | Monoprice (extract; the only price seen for product 2306) | slim 30 AWG 47546 $4.09 and snagless 50524 $6.99 (other SKUs); Newegg SlimRun $10.63 (other SKU, seller not shown) |
| **Total** | **952.44** | **984.27** | | |

Arithmetic: 599.00 + 85.25 + 15.00 + 24.95 + 33.99 + 58.74 + 2.70 + 79.99 + 18.29 + 9.99 + 7.34 + 22.99 + 22.25 +
3.79 = **984.27**. Against rev 1.1's $970.15: pouch worst +$3.00 (Zoro), strap +$7.34, retainer $9.99 − $10.00 = −$0.01,
LAN cable +$3.79.

**Against the lines.** $984.27 is ≤ $1,000 (the R-BUD-1 target, which CYCLE.md build readiness uses), with $15.73 to
spare. It is **$9.27 over the $975 order-safety margin** that rev 1.1 was held to in cycle 2. Route C costs that margin:
the strap and the longer cable are new lines, and no cheaper strap with a published mass was found.

| Reading | Worst case | Against $1,000 |
|---|---|---|
| This section's rule | $984.27 | meets, $15.73 to spare |
| Also every seller-unknown listing: Newegg Pi $95.99 (+$10.74), Walmart Chums $10.99 (+$1.00), Walmart TELESIN $12.59 (+$5.25) | **$1,001.26** | **over by $1.26** |
| Also the Newegg Clear PETG $45.52 (marketplace, other colour, +$22.53) | $1,023.79 | over |
| Every listing of any variant seen (adds Newegg FC41 $103.99 +$24.00, Newegg 10 m U6248 kit $88.99 +$30.25, $26.75 pouch colour +$4.50, Newegg SlimRun cable $10.63 +$6.84) | $1,089.38 | over |

**Build readiness (CYCLE.md):** nominal $952.44 ≤ $1,000; worst $984.27 ≤ $1,000; `python3 -m calc.sources` reports 0
source errors; no BOM line grades 0; no placeholder; a seller on every line. **The LoFi build trigger stays on** under
the cycle-2 ruling. Counting the seller-unknown listings too gives $1,001.26, $1.26 over: the ruling excludes them, but
if the integrator counts them, the trigger switches off unless a line is cut (open question 6). The fixer's three
changes (adult cord +$1.00 nominal, pouch at its MAP price +$2.30 nominal, LAN cable +$3.79) moved this reading from
$997.47 to over the line.

### 5c. Order sheet

"Extract" means a search-engine extract of the page, not the page. No vendor showed a lead time.

| Line | Vendor | SKU | URL | Qty | Unit $ | Seen | Read / extract | Stock shown |
|---|---|---|---|---|---|---|---|---|
| 1 | Even Realities | G2 A, 48-23, plano | https://www.evenrealities.com/products/g2-a | 1 | 599.00 | 2026-12-05 | read (schema.org Offer, priceValidUntil 2026-12-31) | InStock; shipping $15 (not in BOM) |
| 2 | PiShop.us | SC1110 | https://www.pishop.us/product/raspberry-pi-5-2gb/ | 1 | 77.50 | 2026-12-05 | extract, equal to the list price (read) | not shown |
| 3 | PiShop.us | SC1148 | https://www.pishop.us/product/raspberry-pi-active-cooler/ | 1 | 12.95 | 2026-12-04 | extract | not shown |
| 4 | PiShop.us | Raspberry Pi A2 SD 32 GB | https://www.pishop.us/product/raspberry-pi-sd-card-32gb/ | 1 | 24.95 | 2026-12-04 | extract ($19.95 and $24.95 shown) | not shown |
| 5 | Adafruit | 5657 | https://www.adafruit.com/product/5657 | 1 | 29.25 | 2026-12-04 | extract | in stock (extract) |
| 6 | RobotShop (US) | RB-Adu-226 (Arducam U6248) | https://www.robotshop.com/es/products/kit-de-extension-de-cable-arducam-para-modulos-de-camara-rpi-serie-v1-v2-hq-arducam | 1 | 58.74 | 2026-12-05 | extract (tariffs included; one extract says restock pending) | not shown |
| 7 | Adafruit | 5818 | https://www.adafruit.com/products/5818 | 1 | 2.70 | 2026-12-04 | extract | not shown |
| 8 | Baseus | EnerFill FC41 20,000 mAh 100 W | https://baseus.com/products/enerfill-fc41-digital-display-power-bank-20000mah-100w | 1 | 79.99 | 2026-12-04 | extract (regular price) | not shown |
| 9 | MCR Safety shop | OG110AF | https://shop.mcrsafety.com/products/og110af-law-otg-clear | 1 | 7.00 | 2026-12-05 | extract ("In stock, ready to ship") | in stock (extract) |
| 10 | Campmor | Chums Universal Fit 3 mm (adult) | https://www.campmor.com/collections/eyewear/products/chums-universal-fit-3mm | 1 | 9.99 | 2026-12-05 | extract | not shown |
| 11 | B&H Photo | 1652536-REG | https://www.bhphotovideo.com/c/product/1652536-REG/telesin_gp_hms_t04_head_strap.html | 1 | 7.34 | 2026-12-05 | extract | in stock (extract) |
| 12 | Staples | PB05003 (product 24795084) | https://www.staples.com/polymaker-petg-filament-1-75mm-1kg-grey-pb05003/product_24795084 | 1 | 19.99 | 2026-12-04 | extract | not shown |
| 13 | Evike | 27565 (MA26, black) | https://www.evike.com/products/27565/Condor-Tactical-Gadget-Pouch-Color-Black/ | 1 | 19.25 | 2026-12-04 | extract (Evike stated the maker's minimum advertised price; $16.95 on 2026-12-05 is substitute S9) | limited (2026-12-05 extract) |
| 14 | Monoprice | 2306 (Cat6, 7 ft, 24 AWG, white) | https://www.monoprice.com/product?p_id=2306 | 1 | 3.79 | 2026-12-05 | extract | not shown |
| | | | | | **952.44** | | 1 offer read (line 1); line 2 cites the read maker maximum price; 12 extracts | |

Eleven vendors. Shipping and sales tax are not in the BOM; only the G2's $15 is known (Q11).

### 5d. Order-day checklist

**Rule: re-price every line on order day. If the total exceeds $1,000, take the substitutes below in order until it is
≤ $1,000. If it still exceeds $1,000 after S9, do not order.**

1. **G2 A first:** Even's offer carries `priceValidUntil` **2026-12-31**. Order before that date, or re-read the page
   and re-sum if the date has passed.
2. Open each order-sheet URL. In a dated copy of the order sheet, record each line's price, stock and lead time and each
   vendor's shipping, then sum the 14 lines.
3. Line 2 is the Pi 5 **2 GB** at PiShop. If PiShop is out of stock, buy Seeed 102111005 ($85.25, read; limit 1 per
   account) and add any duty Seeed shows at checkout. Do not change to the 4 GB board without a failed M28 (section 2d).
4. Line checks:
   - line 4: order the 32 GB A2 card variant (the page shows $19.95 and $24.95);
   - line 6: read what the U6248 box contains. A 22-to-15-pin FPC makes line 7 unnecessary (S5). The boards sit in
     screwless printed pockets (section 6 step 5); any screws in the box are not fitted on the head;
   - line 10: the adult Chums Universal Fit 3 mm (MPN series 12103), not the Kids/Youth 12111 model that Sportsman's
     p262281 sells; any colour. M12 checks that the cord reaches round the neck behind the protector temples;
   - line 11: B&H's spec extract lists "3-Prong Action Camera Mount with Screw"; confirm the thumbscrew on delivery. If
     it is missing, print a thumbscrew and a captive nut from the PETG line; no part is added;
   - line 14: Cat6 7 ft, 24 AWG, product 2306 (not the 30 AWG ultra-slim 47546).
5. **Fit contingency (if M12 or M12-HF fails with the OG110AF):** the 3M SecureFit 3700 OTG, SF3701, $14.23 at Motion
   (`data/eye-protection-integration.yaml#eyepro-3m-securefit-3700-otg`; price an extract; marking Z87+ in a 3M
   spec-sheet extract, `.z87_marking`, UNVERIFIED). Effect on the worst case: ordered with the build as a second
   protector, +$14.23 → **$998.50** (still ≤ $1,000; headroom $1.50); bought instead of the OG110AF, −$18.29 + $14.23 →
   **$980.21**. If it replaces the OG110AF, `safety.z87` would cite that record's z87 spec, the head-worn rows change, and
   the wear-gate hash changes (section 6a). Nothing is attached to it either.
6. If the total is ≤ $1,000, order and keep the copy as the BOM evidence. Otherwise take substitutes in this order,
   re-summing after each:

| Step | Line | Substitute (same part, other source or variant) | Price seen | Saves vs order price |
|---|---|---|---|---|
| S1 | 8 FC41 | Baseus sale price, or Amazon US "from $53.99" (extracts) | $59.99 / $53.99 | $20.00-26.00 |
| S2 | 2 Pi 5 2 GB | SparkFun, only if the page confirms $70.00 in stock (extract; below list, probably stale) | $70.00 | $7.50 |
| S3 | 12 PETG | Staples white Polymaker PETG (extract) | $18.99 | $1.00 |
| S4 | 5 Camera Module 3 | CanaKit (cycle-1 extract) | $26.95 | $2.30 |
| S5 | 7 camera cable | drop the line if the U6248 box has a 22-to-15-pin FPC | $0 | $2.70 |
| S6 | 3 Active Cooler | Seeed (read via WebFetch 2026-12-05, no minimum-order wording; add its shipping) | $5.00 | $7.95 |
| S7 | 9 OG110AF | Zoro (extract) | $6.55 | $0.45 |
| S8 | 4 SD card | PiShop $19.95 variant, only if it is the same 32 GB A2 card | $19.95 | $5.00 |
| S9 | 13 pouch | Evike, only if the page shows $16.95 again (2026-12-05 extract, CONFLICT with the $19.25 MAP price) | $16.95 | $2.30 |
| — | — | S1-S9 together | | $49.20-55.20 |

### 5e. Step-confirm input with gloves (P8, cycle 4): a conditional line only

Rev 1.2 has no priced glove-operable confirm switch, and params has no confirm leaf. **If cycle 4 adopts P8**, the
switch is an off-head mechanical device (a foot switch or a body-worn button) on its own BOM line with `head_worn`
false, wired to a Pi GPIO, and priced so the worst case stays ≤ $1,000: **at most $15.73** at its worst price. Its
`device_ok` and `false_press_per_hour` come only from a glove log (P8 rule 4). Until then, step confirmation is voice
(Vosk). A G2 temple tap is a fallback only where section 2d allows it: never at BSL-2, and elsewhere only if M23 shows
it works with gloves through the OG110AF.

## 6. Build steps and tools

Tools (shop tools, not parts, outside R-BUD-1 under P10): FDM printer with PETG settings; flush cutters; small Phillips
screwdriver; calipers; a 0.1 g scale; a USB-C inline meter; a lux meter; a photodiode and scope or 240 fps video (M1); a
phone inclinometer app; a tape measure; a laptop with Raspberry Pi Imager. The fabrication tools (printer, cutters,
screwdriver) and the laptop are not priced. The 13 core measurement tools are priced in
`data/lofi-first-article-kit.yaml` (ids accepted by cycle-3 ruling B-69): `kit-chargerlab-power-z-km003c`,
`kit-thorlabs-det36a2`, `kit-hantek-6022be`, `kit-aws-100-cal-scale`, `kit-mitutoyo-500-196-30-caliper`,
`kit-hioki-ft3424-lux-meter`, `kit-reed-r8050-sound-level-meter`, `kit-jbl-305p-mkii`, `kit-klein-935dag-angle-gauge`,
`kit-pesola-41000-medio-1000g`, `kit-stanley-33-425d-tape`, `kit-vermont-gage-pin-1p50mm` and
`kit-uxcell-304-rod-1p5x150`: **$1,563.93** at the lowest prices seen, $1,853.57 at the high case
(research/lofi-first-article-kit.md F7; 109.99 + 140.91 + 64.84 + 23.75 + 129.98 + 655.38 + 189.00 + 129.00 + 30.59 +
64.24 + 12.97 + 4.79 + 8.49 = 1,563.93). M12-HF also needs a headform (`kit-cadex-en168-headform-medium`), which has no
published price (quote only; research/lofi-first-article-kit.md F6 marks M12-HF "blocked: headform"), so the
measurement tools cost $1,563.93 plus that quote. The scorecard's R-BUD-1 "tools (not in budget)" figure ($0.00)
counts only bom.csv lines of kind tool; this kit is priced in `data/lofi-first-article-kit.yaml`, not in bom.csv.

1. Flash 64-bit Raspberry Pi OS Lite (Bookworm) to the A2 microSD. Fit the Active Cooler (push pins, fan lead to the
   FAN header). Run M28 (RAM) once the software of steps 4 and 6 is installed.
2. Connect the Rx board to CAM/DISP 0 with the 200 mm cable (or the kit's FPC, S5). Then connect Camera Module 3 → 8 cm
   ribbon → Tx board, and Tx → Rx with the 7 ft Cat6 cable (line 14; the kit's own cable is a spare).
3. Run `rpicam-hello --list-cameras`. Expect imx708 with a 4608 x 2592 mode. Record fps and drops through the kit (M3).
4. Install PaddleOCR v5 ncnn (Qengineering build), zxing-cpp and the `assistant/` engine.
   - Capture full-resolution stills or crops with Picamera2, with two buffers and the shutter capped at 4 ms.
   - Run OCR only on crops of at most 768 x 768 px. Never run text detection on the full 4608 px frame (36x the pixels;
     unbudgeted in RAM and in R-AI-1).
   - **Crop rule (rev 1.3, B-57(5)): a fixed crop on the cue.** When a step's label check is due, the cue tells the
     wearer to look at the label. The engine takes a full-resolution still and cuts a fixed 768 x 768 px window,
     centred on the frame's middle column and **115 px below the frame centre** (rows 1,027-1,795 and columns
     1,920-2,688 of 4608 x 2592, image upright; why below: Coverage). It is a numpy slice: 0 ms of search and 0 MB
     (`latency.fast.crop_localise`, section 2d). Nothing searches for the label: no 2D-code anchor and no detector pass
     on a downscaled frame. The window is about 11.0° wide at the design's mean scale of 69.8 px/deg
     (`camera.res_h_px` / `camera.hfov_deg`); at the lens centre a rectilinear lens gives about 12.4°.
   - **Port and DB setting:** Qengineering PaddleOCR-Lite-Document (PP-OCRv5 mobile, ncnn with fp16 arithmetic per its
     `loadModel`, `use_fp16_arithmetic = true`; the README command's FP32 is a legacy Paddle argument that `det()`
     ignores; 4 threads), with its own `config.txt`: `max_side_len` 960 (so the 768 px window is not downscaled),
     `det_db_thresh` 0.3, `det_db_box_thresh` 0.5, `det_db_unclip_ratio` 1.6, `use_direction_classify` 0 (README and
     src/main.cpp, read 2026-12-05). The DB detector runs on the window, and **the recogniser reads only the detector's
     own boxes, never the padded window**: bench/PPOCR.md finding 2 shows a padded crop makes v5m read `S1` as `s1` in
     90.8% of frames, and table S1 gives v5m at this setting (`qengineering_1.6`) 0.0% [0.0, 0.2] exact rejects of
     `S1` / `S2`, 4.1% exact false alarms and 2.6% any-wrong on the other labels. The bench ran RapidAI's ONNX
     conversion of v5m under onnxruntime FP32 on isolated labels (bench/PPOCR.md Method), so S1 covers the DB setting,
     not the port's fp16 numerics; M5 checks the read on real crops.
   - **Interface (cycle-4 fixer).** The Qengineering code is a command-line demo: it loads its models at each start
     (`loadModel`) and reads images from disk (`cv::glob`, `cv::imread`). The build compiles its `RunDetModel` and
     `RunRecModel` (src/main.cpp, BSD-3-Clause) into one resident process that loads the models once at boot and takes
     each 768 x 768 BGR window from the engine over shared memory (ASSUMED design: Qengineering publishes no Python
     API). The engine never spawns `./ocr` per check. The hand-off (one 1.77 MB copy and the IPC) is untimed:
     `crop_localise` is an ASSUMED 0 ms until M5 times cue to boxes with it included.
   - **One box per pass (cycle-4 fixer).** The Qengineering recogniser reads every DB box (the `RunRecModel` loop) at
     67 ms each, and the window spans about 77 mm at 400 mm (10 px per mm at R-SNS-1's 20 px per 2 mm character), so a
     neighbouring label, a rack marking or a second label line adds boxes. The resident process recognises the DB box
     whose centre is nearest the window centre first, and further boxes, nearest first, only while the reads do not
     fit the step's expected label format (its length and character set). R-AI-1 (section 2a) holds for one
     recognised box; each further box adds 67 ms. M5 records boxes per window.
   - **Coverage, and why below the centre.** The camera's optical centre sits about 70 mm above and 20 mm ahead of the
     eyes (ASSUMED, kill fact f; M20), pitched 10° down, so its axis meets the eyes' straight-ahead line about
     70 / tan 10° = 397 mm in front of the camera. A label the wearer turns the head to face at 300-450 mm from the eyes
     is 280-430 mm from the camera, so it lies between 4.0° below and 0.75° above the optical axis (atan(70/280) − 10° =
     4.0°; atan(70/430) − 10° = −0.75°). A window centred on the axis (±5.5° at the mean scale) holds that band only
     with the aim exact: the carrier's 10° ± 2° tolerance (step 5) puts a 300 mm label at up to 6.0°, and strap slip is
     unmeasured (M20). So the window is centred on the band's mid-point, 1.65° below the axis (1.65 x 69.8 = 115 px),
     which puts the band at ±2.4° and leaves 1.1° beyond the ±2° tolerance. A label read with the eyes lowered and the
     head still, the downward bias the 10° pitch was chosen for (kill fact f), falls outside: 10° of eye depression at
     400 mm puts it 10.5° below the axis (atan(139.5 / 373.9) − 10°). The engine takes a new still each pass until a
     box is found; a step whose label never lands in the window ends in a confirm prompt rather than a guess. The
     simulator does not model a crop miss: each miss is extra passes, and at worst a confirm prompt (R-AI-7) and an
     unread label; M5 and M20 report the hit rate. If labels miss at the bench, the M5 option is a 1,280 px window
     (18.3°) with `max_side_len` 768: the detector sees 768 x 768 (12 px characters at 400 mm, R-SNS-1's floor, and the
     same detector input as today), and the recogniser still crops its boxes from the full-resolution window (20 px;
     `system()` in main.cpp); at `max_side_len` 960 the detector would see 960 x 960.
5. **Print and assemble the carrier.** It is PETG and attaches only to the strap; nothing is fixed to the protector or
   the G2. Drawing values:
   - **Aim:** the camera's optical axis sits **10° ± 2° below the carrier's datum edge**. The datum is a straight edge
     moulded along the top of the camera plate, on the camera side of the prong pivot; the camera board sits on a
     printed 10° wedge inside that plate. So levelling the datum sets the camera's pitch whatever the strap does. At
     each donning the wearer stands with the head upright, sets the datum edge level (phone inclinometer on the edge,
     ±1°) and tightens the prong thumbscrew (kill fact f; M20 checks coverage, parallax and drift).
   - **Strap range:** the band must cover head circumferences of **500-640 mm**. ANSUR II (US Army, public working
     databases, 4,082 men and 1,986 women) gives 500-635 mm, pooled p1 527 mm and p99 614 mm. These were computed from
     https://raw.githubusercontent.com/senihberkay/US-Army-ANSUR-II/HEAD/ANSUR%20II%20MALE%20Public.csv and the FEMALE
     file, a GitHub mirror (UNVERIFIED; the DTIC report ADA611869 answered HTTP 403). The TELESIN range is not published
     (M29).
   - **Camera fixing:** a screwless capture pocket for the 25 x 23.862 mm board with a snap lid, the four holes used
     only as printed locating pins, so no screw or nut can fall off the head (FOD). "Board dimensions and mounting-hole
     positions for Camera Module 3 are identical to Camera Module 2" (mechanical-drawings.adoc, raspberrypi/documentation,
     read 2026-12-05). NopSCADlib's Camera Module 2 PCB gives 25 x 23.862 mm and four 2.2 mm holes, 21.0 mm apart along
     the 25 mm edge and 12.5 mm apart across (UNVERIFIED: a secondary CAD library, read). The pins are printed at 21.0 x
     12.5 mm and checked with calipers on the delivered board (M8).
   - **Lens aperture:** the same Raspberry Pi note says that "due to changes in the size and position of the sensor
     module" the Camera Module 3 does not fit the Pi Zero case's camera lid, so the CM2 model cannot place the lens. The
     aperture is ASSUMED centred on the CM2 lens position with a generous keep-out, and is set from calipers on the
     delivered board (**M8**) before the final print.
   - **Tx board fixing:** a screwless capture pocket like the camera's, sized from calipers on the delivered Tx board
     (**M8**): the U6248 Tx outline and holes are not published (RobotShop's "Board: 25 x 38 mm" does not say which
     board). Arducam's CSI-to-LAN kit doc lists "4xM2 4 Screw, 4xM2 Hex Nut, 4xM2 7 Hex Spacer" in that other kit
     (https://docs.arducam.com/Raspberry-Pi-Camera/Tof-camera/CSI-to-LAN-Kit/, read); if the U6248 box has them, they
     are not fitted on the head.
   - **Strain relief:** a printed ribbon channel on the carrier and a cable saddle at the Tx board exit; two printed
     friction clips on the strap band and one printed collar clip hold the LAN cable (section 4).
   - **Breakaway:** cut the latch tab off the Tx-end RJ45 plug of the Cat6 cable; every cable clip is friction-only
     (section 4, M10).
   - **Printed parts:** the carrier (camera plate with datum edge, wedge and board pockets, 2-prong tab), two strap
     clips and the collar clip, all PETG. Weigh them (M9). No zip ties (they would be a part).
   - **No loose fasteners on the head:** the board pockets are screwless; the strap's prong thumbscrew stays threaded in
     its mount; the carrier and thumbscrew go on the wearer's FOD walk-down list.
6. **Display path.**
   - **Gateway (primary):** install men-g2-ble-gateway on the Pi (Python 3.11+ and its requirements: bleak, aiohttp,
     Pillow, fastmcp), run it headless (`--no-gui`), and build liblc3 (the submodule) for the microphone. Set the host to
     127.0.0.1 or set an `api_key`, and leave MCP off (`fastmcp` is installed with the requirements but only imported
     with MCP on). Turn the phone's Bluetooth off and close the Even app before the gateway connects. On arrival, before
     any Even-app pairing if setup allows, record the firmware version. Run M27 step 1 and M1 (sweep the queue interval
     and set the minimum stable value). Implement the cue ordering rule (section 2a) in the engine's display adapter.
   - **Enterprise (co-primary), in parallel:** register on the Even Hub portal and apply under its Enterprise tab. After
     approval, Even supplies the device licences and Enterprise-enabled firmware; how the first image reaches a retail
     unit, and who installs it, is not published (ASSUMED until Even answers). **The SDK's `startOta` cannot install
     it**, because it needs a READY enterprise pair. Then build the Android app from the
     SDK's Kotlin controller (scan → connect → READY → text container → `updateText`) and run M27 step 2.
   - **Even Hub** only if both fail (section 3a).
7. Internet: the Pi joins site Wi-Fi, or a phone hotspot with the phone's Bluetooth off. The Claude API calls use it.
8. Wear it: put on the G2 A and slip the Chums cord's ends over the G2 temple tips. Put the OG110AF on over the G2, with
   nothing on it. Put the strap on above the ears with the carrier at the forehead, and set the aim (step 5). Route the
   Cat6 cable through the two strap clips and down the nape to the collar clip. Put the Pi and Rx board in the Condor
   pouch on the belt, coil the spare cable loose in the pouch (no ties), and put the FC41 in a pocket.
9. **Wear gate (section 6a).** No bench or aircraft use until the user's wear-gate records are complete and
   `python3 -m calc.weargate` prints `lofi: wear gate open`.
10. Run M1-M29 (section 8) before any bench use.

### 6a. Wear-gate records (the user's, under build/lofi/safety/)

**Only the user writes under `build/lofi/safety/`.** The user makes and files these records; no work item, agent,
builder slot or fixer writes there (CYCLE.md Rule 5), and `calc/weargate.py` only reads them. A wear gate that reads
"open" means the user's records are complete and bound to this revision; it is not a safety approval and never changes
a score.

**The marking read can only lower `safety.z87`, never raise it (P12).** M26, the read of the Z87+ mark on the delivered
OG110AF, is the user's record in `build/lofi/safety/wear-gate.yaml` and nowhere else. It never enters a src, a grade,
the score, the claimed value or the evidence %, and no `MEASURED`, `measurements/` or `build/` token may appear in the
`safety.z87` src chain (params leaf, `data/lofi-parts.yaml#mcr-safety-og110af.z87_plus` and any record it names). If the
user's read for this revision is not `pass`, the part lacks the Z87+ mark the cited spec claims, or the part is another
product, the integrator records it in STATE.md and the next plan holds a designer item that sets `safety.z87.v` false
or replaces line 9. A Z87+ part marked to another Z87.1 edition is not a failure (the record's edition CONFLICT is
settled in its note, no grade change). The z87 grade (0.5 today, reseller extracts) rises only through a maker page read
on a host the user allows (a STATE.md user decision); no item retries the refused MCR or Arbill hosts.

The file is `build/lofi/safety/wear-gate.yaml`, with:

- `revision: 1.3`, and `config_sha256` from `python3 -m calc.weargate --sha lofi` on the day. The hash covers the
  head-worn BOM rows (except the price read) and the `safety.*` leaves, and it also depends on `calc/weargate.py`, so
  take it from the tool on the day; no literal value is kept here. It changes with any head-worn or safety change, such
  as the SF3701 swap. **Rev 1.3 changes it:** `safety.retained` is now false with a new src (section 4), so any hash
  taken on rev 1.2 is stale. Under P14(d) as the cycle-4 grader implements it, the line 9 note edit alone would not
  change it (notes are not bound); under `calc/weargate.py` at 1eccb8a, notes were bound.
- `tests`, each with date, operator, lab_or_site, part_lot_or_serial, revision 1.3, result pass and a log file in
  build/lofi/safety/:
  - **M26:** the Z87+ marking read on the delivered OG110AF, with its edition (the user's record only; see the P12
    rule above);
  - **M12-HF:** the §9.10 lateral check, a 1.5 mm rod at six positions on a headform, with the G2 under the protector;
  - **M12:** the 5-user try-on;
  - **NO-ATTACH:** a photo and a signed check that nothing is attached to the delivered protector (route C).
- `site_acceptance`: the written hazard-assessment certification of **29 CFR 1910.132(d)(2)** for this assembly at the
  workplace (workplace, certifier, date, revision 1.3, log).

## 7. Catches

- **Focus mismatch at 45 cm.** The G2 image sits about 2 m away, so a glance from work at 45 cm needs |1/2 − 1/0.45| =
  **1.72 D** of re-accommodation (R-DSP-6 ≤ 1.5 D). Mitigations: short glance cues, speech for severity-3 deterministic
  mismatches, and Even's prescription lenses (their effect on image distance is unpublished; M14).
- **Protector fit and fogging.** The G2 front (≥ 118 mm; about 132 mm hinge to hinge per an extract) must fit inside an
  OG110AF of unpublished inner size, now with the Chums cord ends on the G2 temple tips (M12, M12-HF). Two lens layers
  trap warm air. D3 splash steps need goggles (Uvex Stealth OTG S3970HSF, $27.59 at Zoro, extract; not in the BOM),
  worn over the G2 with the camera carrier wholly above the goggle frame (section 1a, D3 goggle steps; M29).
- **Unretained protector.** A FOD risk taken in exchange for an unmodified protector. Since rev 1.3 it is scored:
  `safety.retained` is false and R-SAF-4 fails (section 4, ruling Q4).
- **The strap is heavier than the mount it replaces.** 218.8 g in total, 117 g of it on the strap. Strap slip changes
  the camera aim (M20 logs drift). The strap sits above earmuff cushions and must not lift a bump cap (M29).
- **The cord on the G2 temple tips.** The tips hold the battery, processor and antenna. Whether the cord ends grip the
  tips, cover the temple touch area or detune the antenna is M12 and M23.
- **Voice in noise.** The derived limit is 63.8 dBA: below the BSC bench at 65 dBA and far below the hangar at 85 dBA.
  Until M19 and a cycle-4 confirm switch (P8), the hangar has no verified glove-operable confirm input; a G2 tap counts
  only if M23 passes with gloves through the OG110AF.
- **2 GB of RAM** with Vosk: 37-49% free on sourced items with an ASSUMED 80 MB gateway line (M28; fallback in section
  2d).
- **Community software in the display path.** The gateway is one person's MIT project, written for Windows and stock
  firmware v2.2.20. An Even firmware update through the phone app can break it. Keep the delivered G2's firmware fixed
  once M27 step 1 passes (do not open the Even app with the G2 in range), and keep the enterprise application going in
  parallel.
- **Security.** The gateway defaults to 0.0.0.0:8765 with no key. Bind it to 127.0.0.1 or set `api_key`.
- **Cloud dependency.** Step, count and detail checks need the internet (Claude Haiku 5.5), so `ai.offline_capable` is
  false (allowed for LoFi, R-AI-3). Frames leave the site (Q8). Send `output_config.effort: "low"` and
  `thinking: {"type": "disabled"}` (section 11).
- **Full-resolution mode is mandatory for labels** (10 px in the binned mode).
- **USB limit on a 3 A source:** 600 mA for USB and the fan together.
- **Simulated channels.** Rev 1.2 cites `data/perception-gaps.yaml` for the step channel's false interrupts (1.96 per
  minute, a zero-shot proactive VLM at one poll every 5 s) instead of the ASSUMED 0.1. That lowers simulated recall and
  before-commit (section 9).

### 7a. BSL-2 decontamination protocol: option (c), a dedicated lab-only head unit

This is chosen from the five options in `data/eye-protection-integration.yaml#eyepro-bsl-headworn-decon-finding`
(notes). `safety.cleanable` stays **false** and **R-SAF-2 stays failed**: the Even FAQ forbids alcohol
(`even_g2_alcohol_permitted` false) and names no permitted disinfectant (`even_g2_permitted_disinfectant`, ASSUMED until
Even answers).

Why (c):

- BMBL B.5 requires that "Laboratory equipment is decontaminated routinely; after spills, splashes, or other potential
  contamination; and before repair, maintenance, or removal from the laboratory" (`bmbl_bsl2_equipment_decon_before_removal`;
  BMBL 6, printed p.41), and C.2 requires eye protection to be decontaminated or discarded after use
  (`bmbl_bsl2_eye_protection_decon_after_use`). A lab-only G2 removes only the removal trigger. Routine and after-splash
  decontamination still have no permitted agent (`even_g2_permitted_disinfectant` ASSUMED), so (c) meets B.5 only
  together with keeping splashes off the G2 (option (b): an indirect-vent goggle or a faceshield over it at splash
  steps) and the institution's risk assessment accepting the residual (aerosol settling on the G2). The notes of
  `data/eye-protection-integration.yaml#eyepro-bsl-headworn-decon-finding` say "(c) ... meets B.5 without disinfecting
  it"; that sentence overstates B.5 and is for that file's owner to correct.
- BMBL does not bar a non-disinfectable personal item at BSL-1/2 (`bmbl_bsl2_bars_non_disinfectable_personal_items`
  false); the institution's risk assessment decides.
- Under (a), a splashed G2 has no permitted agent, so it must stay in the lab or be discarded ($599); (c) plans for that
  from the start. (e) has no product for see-through glasses (`disposable_cover_for_see_through_glasses` false) and
  would cover the touch area.

Protocol:

1. One head unit (G2, Chums cord, strap, carrier, camera, Tx board, Cat6 cable) is assigned to the BSL-2 room and
   stays there. It cannot also serve the hangar: the $952.44 build then serves one site, and serving the hangar as well
   needs a second head unit, about $713 at worst-case prices (G2 $599 + cord $9.99 + strap $7.34 + Camera Module 3
   $33.99 + a second U6248 kit $58.74 + Cat6 $3.79), plus the site's protector. That is over the $1,000 LoFi budget
   with the first build, so it is a budget-review item, not part of this BOM.
2. After each session, wipe the OG110AF, the carrier, the camera board's lens face and the LAN cable with 70% ethanol
   (`bmbl_bsc_wipe_agents`; intermediate level, `ethanol_70_disinfection_level`). The Camera Module 3 and Tx board
   are bare PCBs (`safety.ip_code`), so wipe only the lens face and the carrier around them. Never wipe the G2 with
   alcohol.
3. The strap is fabric: replace it ($7.34) if it is splashed.
4. A G2 splashed or otherwise contaminated with any BSL-2 agent, human blood or OPIM is discarded as contaminated lab
   waste: B.5 requires decontamination after splashes, 1910.1030(d)(4)(ii) after contact with blood or OPIM, and no
   agent is permitted. The (d)(2)(xiv) label (`osha_bbp_non_feasible_decon_label`) applies only to servicing and
   shipping, not to continued use. Protective coverings under (d)(4)(ii)(B) (`osha_bbp_protective_covering_allowed`)
   are allowed on surfaces, but none is found for see-through glasses.
5. The G2 is put on and taken off with clean, ungloved hands, outside the work zone. It is never touched with gloved
   hands, so the G2 temple tap is not a confirm input at BSL-2 (section 2d).
6. At splash steps an indirect-vent goggle or a faceshield goes over the G2 (option (b)), so splashes stay off it.
7. The belt node (Pi, Active Cooler, Rx board in the fabric pouch) and the FC41 either stay in the room with the head
   unit, or are wiped with 70% ethanol before they leave (B.5 removal clause); a splashed fabric pouch is replaced
   ($19.25).
8. With the gateway path there is no paired phone in the lab. If the co-primary path is used there, the phone stays in
   a sealed pouch.

## 8. First measurements (numbered)

| M | What | Method and pass criterion | Replaces |
|---|---|---|---|
| M1 | Display latency to the photon | From the host timestamp of `POST /api/display` (gateway) or `updateText` (SDK app) to the first photon (photodiode or 240 fps video). 1,000 cue-size updates at the default queue interval (100 ms) and at the minimum stable interval (sweep 100/50/20/8 ms; no dropped or reordered cue). Report median and p95. Run under full load: `glasses.mic_audio` streaming and a crop upload every 5 s over 2.4 GHz Wi-Fi (one shared radio). Also time an ALERT then a CUE posted 20 ms apart (the ALERT must render), the first cue after connecting, and a cue sent while the G2 dashboard is visible (both rebuild the page). Pass: p95 ≤ 260 ms (Pi host) or ≤ 250 ms (phone branches) on the README's 183 ms detect; after M5 the line is 600 − (capture + transfer + the M5 cue-to-boxes time + recognise + decide), 179 / 169 ms at the ASSUMED 264 ms (section 2a). | `latency.*.gateway_queue`, `ble_display`, `display_frame` |
| M2 | VLM uplink, and the relay on the SDK branch | crop upload time over site Wi-Fi and over a phone hotspot; on the SDK branch only, a timestamped Pi → app socket echo, 1,000 messages, phone power saving on and off; median, p90, p99 | part of `latency.vlm.cloud_roundtrip`; the relay if the SDK branch is used |
| M3 | Frame rate and drops through the LAN kit | `rpicam-hello --list-cameras`; 10 min at 4608 x 2592 and 2304 x 1296; dropped frames; buffer hand-off | `camera.fps`, `latency.fast.transfer` |
| M4 | Decide step | engine step plus string compare on the Pi, 10,000 events | `latency.fast.decide` |
| M5 | OCR under load | 200 real labels; detect and recognise ms on the 768 x 768 window (rev 1.3, 115 px below the frame centre) in the resident detector process, timed from the cue's still to the boxes, including the shared-memory hand-off and `img.copyTo`; boxes per window and how many reach the recogniser; CER on the port's fp16 build; crop-localisation hit rate (label boxes inside the window). If detect exceeds 183 ms, repeat at `max_side_len` 640 (section 2a levers) | `crop_localise`, `ocr_detect` (ASSUMED 264), `ocr_recognize` |
| M6 | Haiku round trip | 200 crops of 1000 x 1000 and 200 full frames downscaled to 1000 x 563 (the step and zone image, section 2a) with effort `low` and thinking disabled; median and p95; tokens per call | `latency.vlm.cloud_roundtrip`, API cost |
| M7 | Protector mass | scale, 0.1 g, bare spectacles out of the bag | `mass.head.protector` (57.3 g packaged bound) |
| M8 | Tx board mass, outline and holes; camera lens position | scale and calipers: Tx board outline, holes and connector positions; Camera Module 3 lens centre and sensor-module outline (it differs from the CM2) | `mass.head.tx_board`; the Tx and camera pockets and the lens aperture |
| M9 | Carrier mass | scale: carrier, wedge and two strap clips | `mass.head.carrier` |
| M10 | Cable share, reach, strain relief and breakaway | Weigh the cable above the collar clip; on the tallest available user, with the pouch where it is worn, at full forward head flexion and when bending at the bench, at least 100 mm of slack remains between the collar clip and the pouch; 10 sideways pulls at the collar and 10 at the strap: the cable must leave the clips and the plug leave the Tx board before the strap moves; no tension reaches the ribbon; the Pi logs the loss and the G2 shows "camera link lost"; the FC41 cable reaches the pouch (C4). | `mass.head.cable_head_share`, section 4 |
| M11 | Retainer and strap mass | scale: the Chums cord; the TELESIN strap with its mount | `mass.head.g2_retainer`, `mass.head.strap` |
| M12 | Try-on, 5 users | Calipers: G2 front width, temple-tip thickness with the cord ends on; OG110AF inner width and height. 5 users: no contact on the G2 lenses, the cord ends clear of the protector temples, the adult Chums cord reaches round the neck behind the protector temples, comfortable for 30 min. The side-gap check is M12-HF. | kill fact (e) |
| M12-HF | Lateral coverage on a headform | Z87.1-2020 §9.10: the headform mounted vertically, a 1.5 x 125 mm rod directed horizontally at the six lateral positions (three 10 mm above and three 10 mm below the eye plane, at 90° temporal to each eye), with the G2 and its cord worn under the OG110AF. Pass: the rod does not contact the headform inside the §7.1.3 zone (no opening > 1.5 mm from the lens plane to 10 mm behind the cornea). Fixture: `data/lofi-first-article-kit.yaml#kit-cadex-en168-headform-medium` (price on quote only) and `#kit-uxcell-304-rod-1p5x150`; or a Z87.1 lab runs it. | wear-gate test M12-HF |
| M13 | See-through T | lux meter behind G2 + protector vs open, 500 lx and daylight | `display.transmittance` |
| M14 | Canvas angular size and image distance | photograph a full-canvas frame against a grid at 2 m; with and without an Rx lens | R-DSP-2, R-DSP-6 |
| M15 | Bank Wh at 5 V and efficiency | full discharge through a USB-C meter | `power.conversion_eff`, `power.battery_wh` |
| M16 | Pi load power and G2 runtime | USB-C meter, OCR + VLM + gateway + Vosk, 30 min; log the G2 battery % every 10 min for 60 min with `glasses.mic_audio` streaming and a cue every 5 s | `power.items.compute`; system runtime = min(bank, G2) |
| M17 | Extender power, Rx feed and hot unplug | meter with and without the kit; check the Rx feed; unplug the Tx RJ45 under power 10 times and check both boards still work | `power.items.camera_extender`; breakaway safety |
| M18 | Pass-through top-up (only if a charger is added) | 20 charger plug cycles under OCR load; no reboot, no under-voltage | `power.hot_swap` |
| M19 | ASR vs noise | recorded hangar noise at 60/65/75/85 dBA; 100 "next"/"confirm" utterances through the G2 mics → gateway → liblc3 → Vosk; the highest level with accuracy ≥ 95% | `audio.asr_noise_dba` |
| M20 | Camera aim, coverage and drift | overhead reference camera; label fully in frame, n ≥ 10 x 3 runs; pitch 0/10/20°; the wedge gives 10° ± 2°; pitch drift over a 30 min session | `camera.aim_pitch_deg`, model `in_view` |
| M21 | Exposure and blur | 2 mm labels at 40 cm, 500 lx, shutter 2/4/8 ms with head motion | `camera.exposure_ms` |
| M22 | Thermal in the pouch | 2 h OCR + Vosk loop in the closed pouch; throttling flags | compute |
| M23 | G2 retainer grip and BLE | With the Chums ends on the G2 tips: 20 head-down shakes and 20 forward bends, no slip; pulled off the nose, the G2 hangs on the cord; pull-off force of each end; BLE RSSI at the Pi and the M1 latency with and without the cord ends; temple touch still works, bare-handed and with nitrile and mechanic's gloves, with the OG110AF on. | the G2 half of `safety.retained` (grip); the leaf stays false until the protector is retained (section 4) |
| M24 | Luminance at the eye | spot meter on a full-white patch | `display.luminance_eye_nits` |
| M25 | AI channels | 20 recorded bench sessions per procedure; fit step, zone, count, detail, well and voice; tune policy thresholds | `ai.channels.*`, `ai.policy.*` |
| M26 | Z87+ marking | read the lens and frame markings on the delivered OG110AF, including the edition (2020 or 2025); the user files it in `build/lofi/safety/wear-gate.yaml` (section 6a). It never enters a src or grade and can only lower `safety.z87` (P12) | wear gate (user record) |
| M27 | Display-path bring-up | **Step 1 (gateway):** on arrival, before any Even-app pairing if setup allows, record the firmware version; then on that firmware the gateway connects, a POSTed text renders, `glasses.mic_audio` frames decode with liblc3 (count decoded 10 ms frames per second against 100; the gateway drops duplicate packets) and `glasses.touch` events arrive; record the version again after any onboarding. **Step 2 (enterprise):** list the delivered unit's GATT services. If service ...8450 is absent, the unit needs the Enterprise-enabled firmware Even supplies after approval, by a route Even has not published (the SDK's `startOta` cannot install it: it needs a READY enterprise pair). Then issue one of the three free licences, connect, get both temples READY and check that `updateText` renders. If step 1 fails and Even refuses step 2, switch to Even Hub. | kill fact (a) |
| M28 | RAM on the 2 GB board | Full stack for 30 min: two 4608 x 2592 buffers, PP-OCRv5 at det 768 on real crops, zxing-cpp, Vosk with the grammar, the gateway streaming the mic, and the engine; `free -m` every 10 s and `ps` RSS of the gateway process (replaces its ASSUMED 80 MB line). Pass: minimum MemAvailable ≥ 30% of MemTotal and no swap-in. Fallback order in section 2d. | section 2d |
| M29 | Strap range and coexistence with other PPE | tape the TELESIN band at its shortest and longest buckle settings (it needs 500-640 mm); wear it with earmuffs (strap above the cushions, no seal break), with a bump cap (no lift, cap fit unchanged) and with a D3 goggle (the Uvex S3970HSF over the G2: the carrier stays undisturbed and wholly above the goggle's top frame, nothing under its seal or strap, no seal gap; an overhead-reference frame shows no goggle-frame occlusion in the lower 10° of the camera image) | `telesin-gp-hms-t04-head-strap.circumference_range_mm` |

## 9. Expected value and evidence grade per requirement

### Rev 1.3 before and after (cycle 4)

Private runs, never in `eval/`. **Before** is a fresh `git archive HEAD` copy of `arglasses/` at commit 1eccb8a (rev
1.2 as integrated). After each point of the item, a new `git archive` copy of 1eccb8a got this item's owned files as
they stood at that point (S1-S6, the worker; F1-F4, the cycle-4 fixer pass, after each fix). Each copy ran
`python3 -m assistant.sim.run --tier lofi --runs 100 --seed 7` and `python3 -m eval.score --quiet` with its own
`ARGLASSES_OUT=$(mktemp -d)`. Simulated rows: value, then credit / evidence.

| Copy | Score | Claimed | Evidence | R-SAF-4 | R-AI-1 | R-AI-4 | R-AI-5 | R-AI-6 | R-AI-8 | R-AI-7 | Sim evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Before (rev 1.2) | 62.6 | 88.9 | 48.5% (10/66) | yes, 1.00 / 0.00 | 583 ms, 1.00 / 0.44 | 0.813 | 0.707 | 0.97 | 0.729 | 3.5 | 0.35 |
| S1: P12 wording | 62.6 | 88.9 | 48.5% | yes, 1.00 / 0.00 | 583 | same | same | same | same | same | 0.35 |
| S2: `safety.retained` false (Q4) | **62.3** | **87.9** | 49.2% | **no, 0.00 / 0.50** | 583 | same | same | same | same | same | 0.35 |
| S3: crop rule, `crop_localise` 0 ms (derived) | 62.3 | 87.9 | 49.2% | no | 583, 1.00 / 0.44 | same | same | same | same | same | 0.35 |
| S4: strap kept (section 3d) | 62.3 | 87.9 | 49.2% | no | 583 | same | same | same | same | same | 0.35 |
| S5: `step.delay_s`, zone src, policy leaves | 62.5 | 87.9 | 50.0% | no | 583 | 0.813 | 0.707 | 0.97 | 0.729 | 3.5 | 0.36 |
| S6: the worker's rev 1.3 | 62.5 | 87.9 | 50.0% (10/66) | no, 0.00 / 0.50 | 583, 1.00 / 0.44 | 0.813 | 0.707 | 0.97 | 0.729 | 3.5 | 0.36 |
| F1: `zone.fp_per_min` ASSUMED | **62.3** | 87.9 | 49.2% | no | 583, 1.00 / 0.44 | same | same | same | same | same | **0.35** |
| F2: `crop_localise` ASSUMED | **62.1** | 87.9 | 48.5% (10/67) | no | 583, 1.00 / **0.39** | same | same | same | same | same | 0.35 |
| F3: `ocr_detect` 264 ms ASSUMED | **61.6** | **87.7** | 47.4% (10/67) | no | **664, 0.95 / 0.31** | 0.813 | 0.707 | 0.97 | **0.728** | 3.5 | **0.34** |
| **F4 = after (rev 1.3 with the fixer's text-only edits)** | **61.6** | **87.7** | **47.4%** (10/67) | **no, 0.00 / 0.50** | **664, 0.95 / 0.31** | **0.813** | **0.707** | **0.97** | **0.728** | **3.5** | **0.34** |

R-WER-1 (219 g, 0.26 / 0.38), R-SAF-1 (yes, 1.00 / 0.50), R-AI-2 (3,516 ms) and R-BUD-1 ($952, 1.00 / 0.86) are the
same in every copy. On the current HEAD (8803d49, which carries other cycle-4 grader and simulator changes; rev 1.2's
owned files from 1eccb8a, the worker's from 65b92c3) the same three states give 62.3 / 87.2 (rev 1.2), 62.2 / 86.1
(the worker's rev 1.3) and **61.2 / 85.9** (with the fixer pass), with R-AI-1 664 ms at 0.95 / 0.28.

| Req | W | Value | Credit | Evidence | Points | Why |
|---|---|---|---|---|---|---|
| R-SAF-4 | 1 | yes → **no** | 1.00 → **0.00** | 0.00 → 0.50 | **−0.269** | ruling Q4, route (b): the protector is not retained (section 4); honest. Claimed −1.075 (weight 1 of 93) |
| R-AI-1 | 3 | 583 → **664** ms | 1.00 → **0.954** | 0.4375 → 0.3056 | **−0.390** | fixer: `ocr_detect` 183 → 264 ms ASSUMED (the README's figure states no input size, section 2a) and `crop_localise` ASSUMED (hand-off untimed); honest. Claimed −0.148 |
| R-AI-4 | 8 | 0.813 | 1.00 | 0.3513 → 0.3365 | −0.096 | `step.delay_s` sourced (+), `zone.fp_per_min` and the two latency leaves to ASSUMED (−) |
| R-AI-5 | 8 | 0.707 | 1.00 | same | −0.096 | same |
| R-AI-6 | 6 | 0.97 | 1.00 | same | −0.072 | same |
| R-AI-8 | 4 | 0.729 → 0.728 | 1.00 | same | −0.048 | same; the 81 ms slower fast path moves one simulated catch |
| R-AI-7 | 3 | 3.5 | 1.00 | same | −0.036 | same |
| **Sum** | | | | | **−1.005** | score 62.6 → 61.6, claimed 88.9 → 87.7 |

"Points" is 100 x W x Δ[credit x (0.25 + 0.75 x evidence)] / 93, from the scorer's unrounded rows. Of the −1.005,
the worker's points give −0.119 (R-SAF-4 −0.269; R-AI-4..8 +0.150 from `step.delay_s`) and the fixer pass −0.886
(F1 −0.150, F2 −0.245, F3 −0.492).

**Why R-AI-4..8 do not move with the delay.** `step.delay_s` went from the simulator's 15.5 s stand-in to 4.07 s, and
the two 100-run outputs differ only in `step_delay_s` and its src. In the engine a step report is unconfirmed evidence:
it marks the step seen and moves the furthest-recognised index used by the `max_jump` filter, and with
`trust_sequence` false it never moves the current step, opens a gate or raises an alert (assistant/engine.py module
docstring). So its timing reaches no scored row in this design. Read-set grade (`calc.metrics.set_grade` over the
simulator read set, 1eccb8a): 0.4359 before; 0.4487 after the worker (`delay_s` 0 → 0.5); 0.4359 after F1
(`zone.fp_per_min` 0.5 → 0); 0.4250 after F2 (`crop_localise` enters at 0, 40 entries); 0.4062 after F3 (`ocr_detect`
0.75 → 0). `max_jump`, `well_evidence_frac` and `zone.recall` stay 0 as declared ASSUMED leaves. The simulated rows'
evidence is half that grade plus half the model grade (0.2667): 0.3513 → 0.3577 → **0.3365**.

**Egress (unscored, P6; 100 runs, seed 7; the after copy F4).** As designed: recall 0.813, before-commit 0.707,
protected 0.728. Egress off (count, detail and step removed): 0.672 / 0.548 / 0.591, FA/h 0.59, asks/h 4.81. With the
zone check also off-site, as section 2a now states it is: **0.646 / 0.523 / 0.567**, FA/h 0.11, asks/h 4.77, so with no
internet R-AI-4, R-AI-5 and R-AI-8 all fail (0.75 / 0.6 / 0.7). Zone false alarms are about 0.48 of the 0.59 FA/h
with egress off. The worker's copy gave 0.551 / 0.593 and 0.525 / 0.569; the 81 ms slower fast path moves a few
before-commit catches. Cycle 3's 0.537 before-commit was a 300-run figure. The voice what-if (0.489 / 0.412 / 0.412,
the worker's run) does not apply: Vosk runs on the Pi. The report still counts zone and voice as on-site, because its
rule reads only `latency.vlm.*` keys and `audio.*` leaves that cite `data/software-platforms.yaml` (section 2a;
cycle-5 follow-ups).

**Not achieved in rev 1.3.** R-SAF-4 now fails, by the ruling. R-AI-1 now misses, at 664 ms on the ASSUMED detect time
(section 2a). No strap gain (section 3d). R-SAF-1 evidence stays 0.5: no maker page for the OG110AF marking was
reachable. The G2 A offer was re-read on 2026-12-05 (curl, HTTP 200, by the fixer; the worker's earlier attempt that
day met a Cloudflare challenge, `cf-mitigated: challenge`): schema.org Offer 599 USD, InStock, priceValidUntil
2026-12-31, unchanged from line 1 and section 5d (the $758, $828 and $948 offers are bundles). No U6248 substitute was
looked for.

### Leaves changed in rev 1.3

| Leaf | Before | Grade | After | Grade | Basis |
|---|---|---|---|---|---|
| `name`, `revision` | rev 1.2 | — | rev 1.3 | — | text |
| `safety.z87` | true, OG110AF record | 0.5 | same src; note says M26 is the user's record and can only lower it | 0.5 | P12 |
| `safety.retained` | true, ASSUMED | 0 | **false**, derived | 0.5 | ruling Q4; section 4 |
| `latency.fast.crop_localise` | — | — | **0 ms, ASSUMED** (the worker's derived 0; fixer) | 0 (P13: at least 5% of `latency.fast`) | locating the window is a numpy view; the hand-off to the resident detector process is untimed (M5) |
| `latency.fast.ocr_detect` | 183 ms, README | 0.75 | **264 ms, ASSUMED** (fixer); note names the port (ncnn fp16) and DB setting | 0 | README 183 ms on an unstated input, scaled x 1.44 by detector input pixels from its system example (section 2a) |
| `latency.fast.ocr_recognize` | 67 ms, note "one line per check assumed" | 0.75 | same value; note: one recognised box per pass, nearest the window centre first | 0.75 | section 6 step 4 |
| `ai.channels.step.delay_s` | — (simulator stand-in 15.5 s, ASSUMED) | 0 | **4.07 s**, derived; src names the benchmark's dialog context | 0.5 | `data/lofi-rev1-3.yaml#sigmacollab-end-state-delay-image.step_delay_s_lofi_5s_poll` |
| `ai.channels.step.fp_per_min` | 1.96 | 0.5 | same; note updated | 0.5 | — |
| `ai.channels.zone.recall` | 0.5, ASSUMED | 0 | 0.5, ASSUMED; src gives why no record applies | 0 | `data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51` is the HiFi class; F1 null result |
| `ai.channels.zone.fp_per_min` | 0.32, `chan-zone-fixed-depth` record | 0.5 | 0.32, **ASSUMED** (fixer) | 0 | the record is fixed overhead Kinect cameras, not this design's cloud-VLM zone check; research/perception-gaps.md F1: no egocentric rate |
| `ai.policy.max_jump` | — (engine default 3) | 0 | 3, ASSUMED with the reason | 0 | not searched in cycle 4; code and the replay corpus are barred (P16 item 7) |
| `ai.policy.well_evidence_frac` | — (engine default 0.9) | 0 | 0.9, ASSUMED with the reason | 0 | same |
| `ai.policy.label_matcher` | src named a code file (lint WARN, P15(d)) | 0.5 | the engine claim moved from the src to the note (fixer; code is not an input) | 0.5 | bench/LOOKALIKE.md |
| `ai.offline_capable` | false, derived | 0.5 | same; src adds the zone check (fixer) | 0.5 | section 2a |
| `audio.asr_engine` | — | — | `vosk-model-small-en-us-0.15` | 1.0 (no metric reads it) | `data/lofi-rev1-3.yaml#vosk-model-small-en-us-0-15.model` |

No BOM price, part or drawing value changed. bom.csv line 9 (OG110AF) keeps its place and price; only its note changed
(P12 wording; not retained under Q4).

### Rev 1.2 before and after (cycle 3)

These are private runs, never in `eval/`. Three fresh `git archive` copies of `arglasses/` at commit f6af679 were made
on 2026-12-05: one with the rev 1.1 design files (**before**), one with the cycle-3 worker's rev 1.2 draft (**worker**)
and one with this item's four owned files as fixed (**after**). Each ran `python3 -m assistant.sim.run --tier lofi
--runs 100` and `--tier hifi --runs 100` (seed 7), then `python3 -m eval.score`, each with its own
`ARGLASSES_OUT=$(mktemp -d)`. The commits since f6af679 (664726e, 798e649) change no scored file outside this item's
own four (`assistant/sim/live_run.py` and `assistant/live/attribute.py` are the unscored live replay). The worker's
draft quoted 65.5 / 64.8 at commit ee48086; the tree under it has moved since, so those numbers are superseded.

| | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| Before (rev 1.1) | 63.5 | 92.0 | 52.2% (14/67 sourced) | none | $941 |
| Worker draft (rev 1.2) | 63.0 | 88.9 | 54.3% (14/70 sourced) | none | $945 |
| **After (rev 1.2, fixed)** | **62.6** | **88.9** | **53.6%** (14/70 sourced) | none | **$952** |

HiFi scored 60.8 in all three runs. A last run on a copy of HEAD 798e649 with the final four files gave the same
62.6 / 88.9 / 53.6% (14/70) and HiFi 60.8.

| Req | W | Value before → after | Credit before → after | Evidence before → worker → after | Points worker − before | Points after − worker | Why |
|---|---|---|---|---|---|---|---|
| R-WER-1 | 4 | 132.2 → **218.8** g | 0.98 → **0.26** | 0.29 → 0.38 → 0.38 | **−1.366** | 0 | honest: the strap's 80 g, the carrier, and the protector's own 57.3 g figure (section 4) |
| R-SAF-4 | 1 | yes → yes | 1.00 | 0.00 → 0.50 → **0.00** | +0.403 | **−0.403** | the worker derived `safety.retained`; the red team showed its inputs do not support it (the cord's grip on the G2 tip is unpublished, the strap assembly is held only by its band, the protector is not retained), so it is ASSUMED again |
| R-BUD-1 | 10 | $941.32 → **$952.44** | 1.00 | 0.82 → 0.86 → 0.86 | +0.320 | −0.021 | the Pi line cites the read list price (1.0); the fixer's three changes (adult Chums $9.99, pouch at its $19.25 MAP, a $3.79 Cat6 line) are all at 0.5 |
| R-AI-4 | 8 | 0.822 → 0.813 | 1.00 | 0.345 → 0.351 → 0.351 | +0.041 | 0 | value: step fp 0.1 → 1.96 (honest re-cite); evidence: that leaf is now sourced |
| R-AI-5 | 8 | 0.717 → 0.707 | 1.00 | same | +0.041 | 0 | same |
| R-AI-6 | 6 | 0.97 → 0.97 | 1.00 | same | +0.031 | 0 | same |
| R-AI-8 | 4 | 0.738 → 0.729 | 1.00 | same | +0.021 | 0 | same |
| R-AI-7 | 3 | 3.64 → 3.50 | 1.00 | same | +0.016 | 0 | same |
| R-AI-1 | 3 | 543 → **583** ms | 1.00 | 0.44 | 0 | 0 | honest: the gateway's 50 ms mean queue wait replaces the 10 ms phone relay |
| R-AI-2 | 2 | 3,476 → 3,516 ms | 1.00 | 0.50 | 0 | 0 | the same queue term on the VLM path |
| R-SAF-1 | 5 | yes | 1.00 | 0.50 | 0 | 0 | unchanged: the marking is still extracts only; maker page (user host decision) |
| All other rows | | unchanged | | | 0 | 0 | |
| **Sum** | | | | | **−0.493** | **−0.425** | after − before **−0.918** (score 63.5 → 62.6) |

"Points" is 100 x W x Δ[credit x (0.25 + 0.75 x evidence)] / 93, unrounded, from the private score runs.

**Isolation of the simulated changes.** With `ai.channels.step.fp_per_min` set back to 0.1 (ASSUMED) in the after copy,
R-AI-4..8 return exactly to their before values (0.822, 0.717, 0.97, 3.64, 0.738) and the score is 62.4 / 88.9 /
52.9%. So every simulated fall comes from the step fp re-cite (0.1 ASSUMED → 1.96 sourced), an honest change that costs
no credit (all five rows stay at 1.00), and the evidence rise (0.345 → 0.351) comes from the same leaf.

**Not achieved.** The plan expected R-SAF-1 evidence 0.5 → 1.0 (+2.0 points) from a read of the Z87 marking. No page
stating the OG110AF marking could be read: curl answered 403 (the sandbox proxy's refusal) for mcrsafety.com,
shop.mcrsafety.com, my.arbill.com, www.zoro.com, www.hisco.com, www.bhid.com, magidglove.com and
www.lawsonproducts.com, and no connection (HTTP 000) for connect.mcrsafety.com; WebFetch answered ENOTFOUND for
shop.mcrsafety.com, www.mcrsafety.com and mcrsafety.com. The extracts also disagree on the edition (2020 vs 2025). The
user's wear-gate read (M26) records the mark on the part but never raises the grade; only a maker page read on a host
the user allows can (P12, section 6a). The plan's R-SAF-4 gain (+0.40) is also withdrawn (row above).

### Leaves changed in rev 1.2

| Leaf | Before | Grade | After | Grade | Basis |
|---|---|---|---|---|---|
| `name`, `revision` | rev 1.1 | 0 | rev 1.2 | 0 | text |
| `display.model`, `camera.model`, `audio.mic` | phone app, protector temple, phone ASR | text | gateway, strap carrier, Vosk on the Pi | text | section 2a |
| `camera.aim_pitch_deg` | 10, below the protector temple line | 0.5 | 10, below the carrier datum edge; note adds the forehead-to-eye parallax (ASSUMED 70 mm / 20 mm, M20) | 0.5 | Sprague et al. 2015; same derivation |
| `camera.exposure_ms` | 4, derived, no named input | 0.5 | 4, names `params:camera.fps`, R-SNS-3 and the CM3 record | 0.5 | P11(c) readiness |
| `latency.fast.relay_to_phone`, `latency.vlm.relay_to_phone` | 10, derived | 0.5 | removed | — | no phone in the path |
| `latency.fast.gateway_queue`, `latency.vlm.gateway_queue` | — | — | **50**, derived | 0.5 | `data/g2-display-path.yaml#g2path-men-g2-ble-gateway.text_queue_interval_ms` and `.text_queue_wait_max_ms`; note: fast text goes to one full-screen container, newest text per container kept |
| `mass.head.protector` | 43, ASSUMED (another product) | 0 | **57.3** (packaged bound) | 0.5 | `#eyepro-mcr-og110af.mass_g` |
| `mass.head.mount` | 10, ASSUMED | 0 | removed | — | route C |
| `mass.head.carrier` | — | — | 8, ASSUMED | 0 | M9 |
| `mass.head.strap` | — | — | **80** | 0.5 | TELESIN record |
| `mass.head.retainers` | 14.2 | 0.5 | removed | — | protector cord removed |
| `mass.head.g2_retainer` | — | — | **8.5** | 0.5 | Chums record (adult Universal Fit 3 mm) |
| `mass.head.cable_head_share` | 10, ASSUMED (a third of the 1 m kit cable) | 0 | 10, ASSUMED (about 0.4 m of the 7 ft Cat6 link) | 0 | M10 |
| `safety.retained` | true, ASSUMED | 0 | true, **ASSUMED** (names the cord, the band, the latch-cut RJ45 and the unretained protector; replaced by M12, M23 and open question 4) | 0 | the worker's derived version graded 0.5; withdrawn (see R-SAF-4 above) |
| `safety.z87` | true, OG110AF record | 0.5 | same; note updated (route C, M26, M12-HF) | 0.5 | edition CONFLICT recorded in the record |
| `safety.cleanable` | false | 1.0 | false; note names protocol (c) | 1.0 | section 7a |
| `power.hot_swap` | false ($991.64) | 0.5 | false ($1,005.76) | 0.5 | section 4 |
| `ai.channels.step.fp_per_min` | 0.1, ASSUMED | 0 | **1.96** | 0.5 | `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`; `step.delay_s` stays the stand-in for its timing |
| `ai.policy.label_matcher` | — | — | `exact` | declared | bench/LOOKALIKE.md; the scored simulator and calc do not read it; the unscored live replay (`assistant/sim/live_run.py` `matcher_for`) does, and `exact` is also its default |
| `ai.policy.value_parser` | — | — | `fit` | declared | bench/LOOKALIKE.md (M5); nothing reads it until B-29(a) |

`ai.policy.ask_min_severity` and `cue_min_severity` stay ASSUMED (M25): no source was found. No `ai.channels.confirm`,
`device_ok`, `false_press_per_hour` or `audio.asr_limit_snr_db` leaf is added (section 5e).

**Sourced leaves (B-57(6)).** B-57's acceptance asks for six of the fifteen leaves rev 1.1 listed as ASSUMED to be
sourced. Of those fifteen, five that still exist are now sourced: `camera.aim_pitch_deg`, `audio.asr_noise_dba`,
`ai.channels.well.frames` (cycle 2), and `ai.channels.step.fp_per_min` (1.96, the perception-gaps record) and
`mass.head.protector` (57.3 g, the OG110AF's own packaged figure) (rev 1.2). The two `relay_to_phone` leaves were not
sourced but removed, and their place in the latency sums is taken by the derived `gateway_queue` leaves (0.5); the
mount leaf was replaced by the ASSUMED carrier leaf. Counting the replaced relay leaves gives six; counting only leaves
that still exist gives five. Which count B-57(6) means is the integrator's call. Still ASSUMED: transfer (M3), decide
(M4), zone recall (M25), Tx board (M8), cable share (M10), extender power (M17), the carrier (M9) and
`safety.retained` (M12, M23). Rev 1.3: `safety.retained` is now a derived false (section 4), not ASSUMED.

### Current expected values (after, rev 1.3)

| Req | Metric | Expected | Target | Credit | Evidence | Main basis |
|---|---|---|---|---|---|---|
| R-BUD-1 | BOM | $952.44 (worst $984.27) | ≤ 1,000 | 1.00 | 0.86 | 2 lines read (G2 page; Pi published maximum), 12 extracts |
| R-DSP-1 | FOV diag | 27.5° | ≥ 20 | 1.00 | 1.00 | record |
| R-DSP-2 | ppd | 23.3 | ≥ 25 | 0.87 | 1.00 | 576 px canvas (M14) |
| R-DSP-3 | CR lab | 6.45 | ≥ 1.5 | 1.00 | 0.75 | |
| R-DSP-4 | CR ramp | 1.17 | ≥ 1.15 | 1.00 | 0.75 | |
| R-DSP-5 | T | 0.88 | ≥ 0.6 | 1.00 | 0.50 | 0.98 x 0.90 (UNVERIFIED) |
| R-DSP-6 | Focus mismatch | 1.72 D | ≤ 1.5 | 0.78 | 1.00 | |
| R-SNS-1 | label_px | 20.0 | ≥ 12 | 1.00 | 1.00 | |
| R-SNS-2 | Near focus | yes | yes | 1.00 | 1.00 | |
| R-SNS-3 | Blur | 0.14 | ≤ 0.3 | 1.00 | 0.83 | |
| R-SNS-4 | ASR noise | 63.8 dBA | ≥ 75 | 0.25 | 0.50 | derived (M19) |
| R-SNS-5 | Connected tools | 0 | ≥ 1 | 0.00 | 0.00 | |
| R-AI-1 | Fast latency | **664 ms** mean (714 at the longest queue wait) on the ASSUMED 264 ms detect; 583 ms on the README's 183 ms; up to 938 ms at the det-example scaling | ≤ 600 | 0.95 | 0.31 | section 2a; honest miss; M5, M1 |
| R-AI-2 | VLM latency | 3,516 ms | ≤ 4,000 | 1.00 | 0.50 | |
| R-AI-3 | Offline | no | no (LoFi) | 1.00 | 0.50 | |
| R-AI-4 | Sim recall | 0.813 | ≥ 0.75 | 1.00 | 0.34 | simulator (read-set grade 0.4062) |
| R-AI-5 | Caught before commit | 0.707 | ≥ 0.6 | 1.00 | 0.34 | simulator |
| R-AI-6 | FA/h | 0.97 | ≤ 2 | 1.00 | 0.34 | simulator |
| R-AI-7 | Asks/h | 3.50 | ≤ 10 | 1.00 | 0.34 | simulator |
| R-AI-8 | Protected | 0.728 | ≥ 0.7 | 1.00 | 0.34 | simulator |
| R-WER-1 | Head mass | 218.8 g | ≤ 130 | 0.26 | 0.38 | section 4 |
| R-WER-2 | Runtime | 9.03 h (≥ 3.9 h floor) | ≥ 3 | 1.00 | 0.42 | |
| R-WER-3 | Hot swap | no | yes | 0.00 | 0.50 | $1,005.76 > $1,000 |
| R-SAF-1 | Z87 | yes | yes | 1.00 | 0.50 | reseller extracts; maker page (user host decision); M12-HF in the wear gate |
| R-SAF-2 | Ethanol-cleanable | no | yes | 0.00 | 1.00 | Even FAQ; protocol (c) |
| R-SAF-3 | IP code | 0 | 0 (LoFi) | weight 0 | 0.50 | bare PCBs |
| R-SAF-4 | Retained | **no** | yes | **0.00** | 0.50 | derived false: the protector is not retained (ruling Q4, section 4) |

## 10. Open questions

1. **Even enterprise access.** Will Even approve a lab application, and how is the first Enterprise-enabled image put on
   a retail G2 A? The SDK README (step 3) says approved users obtain "device licenses and Enterprise-enabled firmware";
   it does not say who installs the first image or how, and `startOta` cannot (section 2a). Does enterprise firmware remove consumer
   features? Does the Even Hub path put a vendor cloud in the runtime loop?
2. **Does R-BUD-1 count the phone?** Rev 1.2 needs a phone only as an optional hotspot; the co-primary branch needs one.
   At the reference price ($169.99) the build would be $1,122.43.
3. **The gateway on current firmware.** It names stock firmware v2.2.20; the current G2 firmware is 2.4.0
   (UNVERIFIED). Does it work on the delivered unit (M27 step 1)? Is there a Linux user report?
4. **R-SAF-4 and the protector: ruled (cycle 3, Q4), applied in rev 1.3.** R-SAF-4 covers the protector.
   `safety.retained` is false (section 4 "Retention", route (b)). Left open: whether a host the user allows can confirm
   the Bollé Override OTG 40054's in-box cord, its "up to 135 mm" fit and its mass (route (a), section 4), and whether
   MCR answers question 7. Either, with M12 and M23, would let rev 1.4 set it true.
5. **R-WER-1 and strap-borne mass.** The metric sums all head mass against a 130 g target whose own source says
   "headband designs can carry more". Should strap-borne mass count the same as nose-borne mass?
6. **The $975 order-safety margin.** Cycle 2 held rev 1.1 to $975; CYCLE.md build readiness uses $1,000. Rev 1.2 is at
   $984.27 under the cycle-2 rule ($9.27 over $975) and $1,001.26 if the seller-unknown listings (Newegg Pi, Walmart Chums,
   Walmart TELESIN) are counted too (section 5b). Which line applies on order day?
7. **MCR §5.6.** Does MCR Safety state that its cord 222, or any other retainer or accessory, was tested with the
   OG110AF as worn? If it does, adding cord 222 ($3.59, worst case $987.86) would retain the protector without a lab
   test (section 4).
8. **Cloud data policy.** May bench or aircraft images go to a cloud API at all?
9. **Pi price source.** The maker's post (read) says Approved Resellers "abide by our official published maximum
   prices". Is that read ceiling acceptable evidence for line 2, ordered from PiShop whose page could not be read, or
   must the PiShop page itself be read? If not, line 2 goes back to `.price_usd` (0.5) and R-BUD-1 evidence falls 0.86
   → 0.82 (−0.32 points).
10. **G2 decontamination.** Will Even name a permitted disinfectant? Otherwise R-SAF-2 stays failed.
11. **Shipping and tax.** Eleven vendors; only the G2's $15 is known.
12. **Arducam kit.** The U6248 box contents (FPC, screws), the Tx board outline and holes (M8), the Rx feed and
    hot-unplug tolerance (M17).
13. **OCR crop localisation** (B-57(5)): answered in rev 1.3, a fixed 768 px crop on the cue, 115 px below the frame
    centre (`latency.fast.crop_localise` = 0 ms, ASSUMED; section 6 step 4). Left open: the detector time on a 768 px
    window (M5; ASSUMED 264 ms, R-AI-1 664 ms, section 2a), the hand-off to the resident detector process, and
    whether head-pointed labels land in the window (M20).
14. **Hosts to allow** (each would turn extracts into reads): shop.mcrsafety.com, mcrsafety.com, www.mcrsafety.com
    and connect.mcrsafety.com (OG110AF marking, VLT, price, the cord 222 statement), my.arbill.com (marking), www.pishop.us (lines 2-4, B-56), www.adafruit.com (lines 5 and 7),
    www.robotshop.com (line 6), baseus.com (line 8), www.bhphotovideo.com (line 11), www.campmor.com and
    www.academy.com (line 10), www.monoprice.com (line 14), www.evike.com and www.zoro.com (line 13, the pouch CONFLICT), www.newegg.com and
    www.klarna.com (the unnamed Newegg seller), pip.raspberrypi.com (Camera Module 3 drawings) and apps.dtic.mil (the
    ANSUR II report ADA611869, which answered 403).

## 11. Excluded, tracked

Not in the $952.44 total. Track them in the next budget review.

| Item | Why excluded | Reference cost | Source |
|---|---|---|---|
| Android phone (hotspot; host only on the co-primary and third branches) | the plan excludes the user's own phone | Samsung Galaxy A16 5G 128 GB unlocked, $169.99 | https://www.bestbuy.com/product/samsung-galaxy-a16-5g-128gb-unlocked-blue-black/6607858 (search extract) |
| Even enterprise SDK licence | not a part | $0 for three development devices per account; production price unpublished | https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (read 2026-12-04) |
| G2 shipping; other shipping and tax | not parts | G2 $15; others not shown | G2 A product page (structured data, read) |
| Shop tools and first-article instruments | tools, not parts | see `data/lofi-first-article-kit.yaml` | — |
| ≥ 65 W USB-C PD charger (hot swap) | over $1,000 at the worst case (section 4) | $21.49-26.37 | search extracts |
| Second protector (SF3701) | contingency only (section 5d): added, worst case $998.50; replacing the OG110AF, $980.21 | $14.23 | `data/eye-protection-integration.yaml#eyepro-3m-securefit-3700-otg` |
| Second head unit for protocol (c) (lab-only G2 A, camera, Tx board, strap, cord, carrier) | only if the site has BSL-2 steps (section 7a) | about $713 at worst-case prices (G2, cord, strap, Camera Module 3, a second U6248 kit, Cat6) plus the site's protector | section 7a |
| MCR cord 222 on the OG110AF | only if MCR states it was tested with the OG110AF (open question 7) | $3.59 (worst case $987.86) | Zoro extract (section 1a) |
| Bollé Override OTG 40054 (protector with in-box cord) replacing line 9 | route (a) not taken in rev 1.3: extracts only, 3 mm fit margin on unpublished measures, cord mass unpublished (section 4) | $9.49-21.00 (worst case $986.98) | search extracts (section 4) |
| Option B cameras | not adopted (section 3a) | B0471 $129.99; B0290 $49.99-89.99 | `data/lofi-parts.yaml` |
| **Claude API (Haiku 5.5) at the planned rate** | running cost | see below | `data/software-platforms.yaml#anthropic-claude-haiku-5-5` |

**Monthly API cost.**

- Request config: model `claude-haiku-5-5`, `output_config.effort: "low"`, `thinking: {"type": "disabled"}`.
  - https://platform.claude.com/docs/en/build-with-claude/thinking: Haiku 5.5 accepts "disabled" at `high` effort or
    below.
  - https://platform.claude.com/docs/en/models/haiku-5-5/overview: "Adaptive thinking is on by default", default effort
    `medium`.
  - The figures below hold only with thinking off.
- Inputs, all from `data/software-platforms.yaml#anthropic-claude-haiku-5-5`: $0.10 per million input tokens and $0.50
  per million output tokens (prompts up to 100k tokens); a 1000 x 1000 crop is 1,296 tokens, and the step and zone
  polls' 1000 x 563 frame (section 2a) is 36 x 21 = 756 tokens by the record notes' ceil(w/28) x ceil(h/28) rule.
- Per call, with an ASSUMED 300-token text prompt and 50-token answer: a crop call costs (1,296 + 300) x $0.10/M + 50 x
  $0.50/M = **$0.000185**, the upper bound used below; a frame call costs (756 + 300) x $0.10/M + 50 x $0.50/M =
  $0.000131.
- At the planned 0.2 fps (one crop every 5 s while a procedure runs): 720 calls/h = **$0.133/h** with every call at
  the crop bound. Over 168 h a month (8 h x 21 days, ASSUMED), that is **≈ $22/month** at most.
- At 1 fps: $0.66/h, ≈ $112/month.
- If thinking stays on: each 500 thinking tokens add $0.00025 per call, about +$30/month at 0.2 fps. M6 reports the real
  tokens per call.

**Out of scope for this item, remaining:** B-57(7), and anything under
build/, assistant/, calc/, eval/ or requirements/, designs/README.md and the procedure files.
