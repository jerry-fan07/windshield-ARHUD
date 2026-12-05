# LoFi rev 1.2: Even G2 A glasses + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node, nothing on the protector

Cycle 3, item `lofi-rev1-2` (backlog B-57, B-56, B-41), 2026-12-05. Rev 1.1 was cycle 2, item `lofi-rev1-1-order-safe`;
rev 1 was cycle 1, item `lofi-design-rev1`. The cycle-3 fixer pass (red-team findings) is folded in and listed in
section 9. Numbers come from `designs/lofi/params.yaml` (every leaf is `{v, src}`) and
`designs/lofi/bom.csv`. Part records are in `data/lofi-parts.yaml`.

**Evidence wording.** The sandbox's network proxy allows no retailer host. A value seen only in a web-search extract is
written `UNVERIFIED: search extract of <URL> (seen <date>)` and grades 0.5. Only a value read on the page itself (curl or
WebFetch) keeps a URL-first source and grades 1.0. On 2026-12-05 curl answered `curl: (56) CONNECT tunnel failed, response
403`, which is the proxy refusing the host (the vendor is never contacted), for shop.mcrsafety.com, mcrsafety.com,
my.arbill.com, www.pishop.us, www.adafruit.com, www.robotshop.com, baseus.com, www.rei.com, www.staples.com,
www.evike.com, www.zoro.com, www.hisco.com, www.bhphotovideo.com, www.sportsmans.com, www.campmor.com, www.newegg.com and
www.klarna.com; curl to connect.mcrsafety.com (MCR's spec-sheet host) and www.monoprice.com got no connection at all.
WebFetch answered `getaddrinfo ENOTFOUND <host>`, meaning the host is outside the session's allowed domains, for
shop.mcrsafety.com, www.mcrsafety.com, mcrsafety.com, www.pishop.us, www.adafruit.com, www.bhphotovideo.com and
www.sportsmans.com. Each price record names its refusal. No value in rev 1.2 is
`MEASURED`: nothing has been built.

What changed from rev 1.1:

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
  over-the-glasses (OTG) protector that carries **nothing** (section 1a). The G2 has its own retainer cord.
- **Camera:** a Raspberry Pi Camera Module 3 (12 MP, autofocus down to 10 cm) on a printed carrier on a head strap at
  the forehead, its optical axis 10° ± 2° below the carrier's datum edge.
- **Camera link:** an Arducam CSI-over-LAN extender carries the CSI-2 signal down a 7 ft (2.13 m) Cat6 patch cable,
  along the strap to the nape and down the back to the belt.
- **Compute:** a Raspberry Pi 5 **2 GB** in a belt pouch.
  - It reads labels and 2D codes on its own CPU (PaddleOCR v5 ncnn: 183 ms detect + 67 ms per line on a Pi 5), on
    label crops of at most 768 x 768 px (section 2d).
  - It sends a sensor-resolution crop to Claude Haiku 5.5 only for step, count and detail checks.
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
4. **CPU OCR alone fits the 600 ms fast-path target on paper** (583 ms mean through the gateway at its default queue
   interval; 533 + i/2 ms at a queue interval of i ms; section 2a). An AI HAT does not fit the budget (section 3a,
   option E).
   - The display term is the G2's pre-present acknowledgement, a lower bound (damage-wm CLAIMS.md). M1 replaces it with
     a photon time.
   - With 2-of-n voting the alert lands one more 250 ms OCR pass later. R-AI-1 is defined per pass.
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

**Head-worn parts** (each a BOM line; `head_worn` true in bom.csv except the PETG spool, whose printed parts are worn):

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
and the 222 is not added.** The cost is a residual FOD risk: the bare protector is not retained (section 4, open
questions 4 and 7). If MCR states that the 222 was tested with the OG110AF as worn, it becomes a $3.59 head-worn line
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
            Pi --- site Wi-Fi, or a phone hotspot (Bluetooth off) --- sensor-res crop <= 1000x1000 --> Claude Haiku 5.5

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
| e | Z87.1+ OTG protector: fit over the glasses, mass, T | **G2 A frame:** lens width 47.7 mm, bridge 22.6 mm (vendor page, read); front ≥ 118 mm (derived); hinge-to-hinge 132 mm (extract).<br>**OG110AF:** "fit over most prescription eyewear"; inside dimensions not published.<br>**Mass:** `mass.head.protector` **57.3 g**, the only figure for this product: a packaged upper bound from a case of 144 (UNVERIFIED). Rev 1.1 borrowed 43 g from another product (ASSUMED).<br>**T:** VLT 0.90 (UNVERIFIED) x G2 0.98 = 0.88.<br>**Rating:** Z87+ in reseller extracts only (Arbill, BHID, Magid, Lawson). The edition is a CONFLICT: Zoro and Thomas extracts say 2020, Hisco and PK Safety say 2025. No primary page was readable on 2026-12-05. | [G2 A product page](https://www.evenrealities.com/products/g2-a) (read); `data/lofi-parts.yaml#mcr-safety-og110af.z87_plus`; `data/eye-protection-integration.yaml#eyepro-mcr-og110af` | **M12** try-on, **M12-HF** lateral rod check, **M7** mass, **M13** T, **M26** marking |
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
  `"queued": true`. A queue loop sleeps `text_queue_interval_ms` (default 100), then sends the newest pending text per
  container; BLE packets are spaced by `ble_packet_gap_ms` 8. So a cue waits 0-100 ms (50 ms mean) before the BLE
  write, and a newer cue for the same container replaces an unsent older one (coalescing). The engine therefore uses one
  container per cue class, so an ALERT never overwrites an unsent CUE.
- Microphone: `glasses.mic_audio` WebSocket events carry base64 LC3 frames (16 kHz, 10 ms, 40 B per frame). They are
  decoded on the Pi with Google liblc3 (Apache 2.0, a git submodule of the gateway). `glasses.touch` events (taps and
  swipes) also arrive.
- Security: the gateway listens on 0.0.0.0, port 8765, by default, and a blank `api_key` disables auth; MCP is off by
  default. The build binds it to 127.0.0.1 (or sets an `api_key`) and leaves MCP off.
- One BLE host at a time: the README says to turn the phone's Bluetooth fully off and force-close the Even app first, or
  the gateway may not detect the glasses. The Even app also updates the G2 firmware. The current G2 firmware is 2.4.0
  (research/g2-display-path.md, UNVERIFIED), newer than the v2.2.20 the gateway names. Whether the gateway works on the
  delivered unit's firmware is M27 step 1 (Q3). If it does not, the Pi-host branch has a second community host,
  even-g2-js, verified on firmware 2.4.0.24 from Chrome on macOS (`#g2path-even-g2-js`); Linux is listed but unverified.

**Co-primary: an Android app on the Even enterprise SDK** (`#g2path-enterprise-enablement`).

- Alpha, "access by application": register on the Even Hub portal and apply under its Enterprise tab. "After approval,
  follow the onboarding instructions to obtain device licenses and Enterprise-enabled firmware" (flutter_enterprise_sdk
  README, read). Each developer account includes three free device licences for development and testing.
- The enterprise route uses GATT service `...8450`, with "No old-service fallback". A community map of stock firmware
  lists no 8450 service (UNVERIFIED).
- **Even installs the first enterprise image; `startOta` cannot.** The SDK's G2 OTA requires that "The pair must be
  READY" (`ota_requires_ready_pair`), and READY needs the 8450 service. So `startOta` can only update a unit that already
  runs enterprise firmware. How Even installs the first image is not published (`first_enterprise_image_install_route`,
  ASSUMED until Even answers).
- No vendor cloud at runtime: "our servers are not part of the runtime connection between your app and the glasses"
  (Even SDK announcement, read 2026-12-04). The phone is in the display path.

**Third: Even Hub** (`#g2path-even-hub-path`). Apps run inside the Even consumer app on the phone, so a vendor app is in
the runtime path. It needs no enterprise approval.

**R-AI-1 sums by branch** (`#g2path-lofi-fast-latency-by-branch`). Each sum is capture 70 + transfer 15 + OCR 183 + 67 +
decide 5 + the display terms below; transfer and decide are ASSUMED (M3, M4).

| Branch | Display terms (ms) | Fast path | Against 600 ms |
|---|---|---|---|
| Gateway, default queue interval 100 ms (the params value) | queue 50 mean + BLE ack 176 + frame 17 | **583** mean, 633 at the longest queue wait | the mean meets; the longest wait fails |
| Gateway at a queue interval of i ms | queue i/2 + 176 + 17 | 533 + i/2 mean, 533 + i worst | both meet for i ≤ 67; whether values below 100 are stable is not documented (M1 sweep) |
| Pi host with no queue (calling the gateway's client directly) | 176 + 17 | 533 | meets |
| Enterprise SDK app on a phone (co-primary) | relay 10 + 176 + 17 | 543 | meets |
| Even Hub (third) | relay 10 + text-update call 83 + 17 | 450 (call time, not paint; UNVERIFIED) | meets on paper |

Every display figure is an acknowledgement or call time, not a photon time.

**M1 convention.** M1 measures from the host timestamp of the `POST /api/display` call to the first photon on the lens
(photodiode or 240 fps video), so the queue wait, the BLE write and the refresh wait are all inside it. Pass: p95 ≤
**260 ms** on the Pi-host branch (`photon_budget_pi_host_ms` = 600 − (543 − 176 − 17 − 10)), and ≤ 250 ms on the phone
branches, measured from the app's `updateText` call. It is measured at the default interval (100 ms) and at the minimum
stable interval (sweep 100 / 50 / 20 / 8 ms; "stable" means no dropped or reordered cue in 1,000 sends). On paper the
default gives 243 ms mean and 293 ms at the longest wait, so the default is expected to fail at p95, and the build sets
the minimum stable interval.

**Is a phone still needed?** Not for display or voice. The Pi needs internet only for the VLM checks: site Wi-Fi, or a
phone used as a hotspot with its Bluetooth off. Without internet the OCR, 2D-code, task-graph and voice paths still run.
The co-primary and third branches need an Android phone. The phone stays excluded from the BOM (section 11).

**Recogniser.** Vosk small-en-us-0.15 on the Pi: 40M download, "Lightweight wideband model for Android and RPi", Apache
2.0, and Vosk says small models need "about 300Mb of memory in runtime"
([models.md](https://raw.githubusercontent.com/alphacep/vosk-space/master/models.md), read). It runs in grammar mode
with the phrase list `["next", "confirm", "[unk]"]`, in the form of Vosk's `test_words.py` example (read). The audio is
decoded on the Pi: LC3 frames from `glasses.mic_audio` → liblc3 (16 kHz, 10 ms frames) → 16 kHz PCM → Vosk.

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
| **Sum, 2 buffers** | **1,009** | **1,138 MB free = 53.0%** | |
| Sum, 6 XBGR8888 video-default buffers | 1,272 | 875 MB free = 40.8% | |

- **Not published, so not in the sum:** the gateway's Python runtime (bleak, aiohttp, Pillow and fastmcp imports),
  Python and numpy, the Picamera2 and libcamera runtime, the CMA reservation, zxing's working set beyond the bitmap, and
  the engine.
- **The 30% rule** allows up to 1,503 MB used (0.7 x 2,147). The unpublished items must stay under **494 MB** (two
  buffers) or **231 MB** (six buffers). Rev 1.1 had 794 / 531 MB of margin; Vosk takes 300 MB of it.
- **Fallback if M28 fails, in order:** (1) two camera buffers, never the six-buffer default; (2) Vosk off, with step
  confirmation by a G2 temple tap (`glasses.touch` events), which frees about 300 MB; (3) the 4 GB board
  (`data/lofi-parts.yaml#rpi-5-4gb`, $110 PiShop, $130 Adafruit, extracts): BOM $977.85, but worst case **$1,025.23**
  (> $1,000), so a failure after step 2 re-opens the budget review. It is not a silent swap.

## 3. Trade tables

### 3a. System options

| Option | Display | Camera at 2 mm / 40 cm | Compute and text path | Vendor cloud in display path | BOM (excl. phone) | Verdict |
|---|---|---|---|---|---|---|
| **A. Chosen:** G2 A + CM3 on a strap carrier over the LAN extender + Pi 5 2 GB CPU + **Pi-hosted gateway** + Haiku crops | 576 x 288 canvas, 27.5°, 1,200 nits, T 0.88 with protector, 36 g | 20.0 px full-res, autofocus 10 cm, 14.35 fps | Pi 5 CPU OCR 250 ms; gateway on the Pi → BLE | No (no app, no cloud) | **$945.35** (worst $980.48) | Meets budget, label_px and the mean latency. Head mass 218.8 g (target 130). Not ethanol-cleanable. No hot swap. Depends on the gateway working on the delivered firmware (M27 step 1) and on M28 (RAM). |
| A-co (co-primary): as A, text through an Android app on the Even enterprise SDK | same | as A | Pi → Wi-Fi socket → app → BLE; 543 ms | No (first-party statement); the phone is in the path | as A ($0 SDK, three free licences) | Vendor-supported. Needs Even's approval and an Even-installed first enterprise image (`startOta` cannot install it). Used if the gateway fails M27 step 1 or M1. |
| A-fallback (third): as A with an Even Hub app | same; Even Hub canvas 576 x 288 (`data/cots-display-glasses.yaml#even-hub-sdk`) | as A | app inside the Even consumer app on the phone; 450 ms call-time proxy | Even app in the runtime path; cloud open (Q1) | as A | Only if both branches above fail. |
| **B. G2 A + Arducam B0471 16 MP IMX519 USB 3 UVC camera** | as A | 20.5 px full-res; 9 fps (docs; product page 8, CONFLICT), capture ≥ 111 ms | USB 3: 296 mA + fan within 600 mA | No | $129.99 (extract) replaces CM3 + U6248 + cable ($90.69 order, $95.43 worst): BOM **$984.65**, worst **$1,015.04** ($1,030.04 at the struck-through $144.99) | **Not adopted:** worst case over $1,000; module mass not published; a USB 3 cable from the forehead to the belt is a new risk. `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`; [Arducam USB3 UVC docs](https://docs.arducam.com/UVC-Camera/USB3-UVC-Camera-Kit/Introduction/) (read). |
| B2. Arducam B0290 16 MP IMX298 USB 2 | as A | 22.2 px and 10 fps only in an HTML-commented block of the selection guide | 200 mA + fan | No | $49.99-89.99 (extracts); worst **$975.04** | **Not adopted:** resolution and field not on any rendered page; mass not published. |
| B3. Arducam B0474 12 MP IMX708 USB 3 | as A | 20.0 px if its full mode is 4608 px wide (extract) | 272 mA + fan | No | $144.99 (extract): BOM **$999.65**, worst **$1,030.04** | **Not adopted:** over $1,000 at the worst case; mass not published. |
| C. Rokid Glasses all-in-one | green mono 480 x 398, 23° (UNVERIFIED), 49 g | 12 MP, 109° (UNVERIFIED): about 10-11 px if the sensor is about 4,000 px wide (ASSUMED) | apps on the phone (CXR-M SDK) | Not documented | $599 + protector $7 + retainer $8.99 ≈ $615 | Fails label_px. |
| D. Brilliant Labs Frame + Linux host | monocular, 640 x 400, 20° | 720p camera: too few pixels at 40 cm | Python BLE host, no phone | No | $349 + Pi + bank | Monocular; camera far short of label_px. |
| E. Option A + Raspberry Pi AI HAT+ 13 TOPS | as A | as A | Hailo-8L local detection | No | $945.35 + $70 (UNVERIFIED launch price) = **$1,015.35** | Over budget. CPU OCR already meets R-AI-1 on paper. |

Sources: `data/cots-display-glasses.yaml#rokid-glasses`, `#brilliant-labs-frame`, `#even-realities-g2`;
`data/sensing-compute-power.yaml#rpi-ai-hat-plus-13`; `data/lofi-parts.yaml#arducam-b0471-imx519-usb3`,
`#arducam-b0474-imx708-usb3`; `data/g2-display-path.yaml` (branch latencies). B0290:
https://docs.arducam.com/UVC-Camera/USB2-UVC-Camera-Kit/Specs-and-Selection-Guide/ (read).

### 3b. Camera carrier trade (route C)

The camera and Tx board must ride on something that is not the protector. Options seen 2026-12-05 (search extracts
unless marked):

| Option | Price | Mass | Fit and risks | Verdict |
|---|---|---|---|---|
| **A. TELESIN GP-HMS-T04 head strap + printed PETG carrier**, with a 2-prong tab on the strap's 3-prong mount | **$7.34** (B&H 1652536-REG) | **80 g** (B&H spec extract) + carrier 8 g (ASSUMED, M9) | Elastic band 38 mm wide, with buckles; the circumference range is not published (M29). Pitch is set by the prong hinge and the carrier wedge. It rides above the ears, clear of the protector and the G2 temples. | **Chosen:** the cheapest strap with a published price and mass; nothing on PPE or on the G2. `data/lofi-parts.yaml#telesin-gp-hms-t04-head-strap` |
| B. Fenix two-strap 25 mm headband + printed carrier | $12.77 sale, $15.96 (BatteryJunction, https://www.batteryjunction.com/products/fenix-headband) | not published | a lamp band with a top strap (less slip); a printed adapter replaces the lamp bracket | Rejected: dearer, and its mass would be a new ASSUMED leaf |
| C. Carrier clipped to a G2 temple | $0 (printed) | about 8 g (as the carrier) | The G2 temple tip holds "the antenna, the processor, and the battery" (Even blog, read with curl 2026-12-05). The OG110AF would have to close over the carrier (a three-layer fit, M12). The camera would slip with the frame and load the G2 hinge, and the clip may cover the temple touch area. | Rejected |
| D. Uline S-24620 ratchet face-shield headgear | $11 ($10 at 10+) (UNVERIFIED: search extract of https://www.uline.com/Product/Detail/S-24620/Safety-Glasses/Uline-Headgear) | not published | part of a face-shield system, so a camera on it is again an accessory question; a bare suspension is bulky | Rejected |
| E. Clip on a site bump cap | — | — | Bump-cap instructions say "Do not modify or remove original component parts or adapt for the purpose of fitting attachments unless recommended" (UNVERIFIED: search extract of https://www.ergodyne.com/sites/default/files/2023-08/skullerz-8951-8952-bump-cap-instructions.pdf) | Rejected: modifies PPE |

Also seen and not chosen (extracts): GoPro Head Strap 2.0 $24.99-26.99 (mass CONFLICT 96-136 g); Revo AC-AHSM-2 (88 g,
price not shown); SmallRig 5724 $15.99-19.99 (50-65 cm, about 122 g); Ulanzi C098 (about 220 g). No source covers a
camera band worn with earmuffs or a bump cap. The strap sits above the earmuff cushions; M29 checks both.

### 3c. G2 retention trade

| Option | Price (worst) | Mass | FOD consequence (R-SAF-4) | Verdict |
|---|---|---|---|---|
| **Chums Universal Fit 3 mm rope cord on the G2 temple tips** | $8.99 Sportsman's ($9.99 worst) | 8.5 g (Campmor extract, "0.3 oz.") | The G2 hangs on its cord if it slips off. The moulded ends "fit nearly any size of eyewear frame" (extract); the end-size range and the G2 temple-tip thickness are not published, so the grip and any antenna or touch-area effect are M12 and M23. | **Chosen.** `data/lofi-parts.yaml#chums-universal-fit-3mm` |
| Even G2 Chain (Even's own) | $79 (read with curl 2026-12-05, InStock) | not published | "keeps Even G2 close and easy to put on and take off"; attachment not published | Rejected: the worst case would be $1,049.49 |
| Croakies Terra on the protector, G2 tethered to it by 2 printed clips (rev 1.1) | $10 | 14.2 g + 2 g clips | — | Removed: both are accessories on the rated protector (section 1a) |
| No retainer | $0 | 0 | the G2 can fall as FOD | Rejected: fails R-SAF-4 |

## 4. Power tree, retention, head mass and cable list

```
Baseus EnerFill FC41 (73 Wh UNVERIFIED, 100 W)              [pocket, ~430 g]
 └─ built-in USB-C cable, 5 V 3 A ─> Raspberry Pi 5 2 GB    [belt pouch]
      ├─ FAN header ─> Active Cooler                         0.3 W (UNVERIFIED proxy: official case fan 60 mA x 5 V);
      │                                                      shares the Pi's 600 mA USB current limit
      ├─ Pi SoC + RAM + Wi-Fi + BLE (G2 host)                4.0 W bare-board typical, not an OCR load (M16)
      └─ CAM/DISP 0 ─ 200 mm FFC ─> Arducam Rx ─ LAN ─> Tx board ─ 8 cm FFC ─> Camera Module 3
                                                            1.0 W extender (ASSUMED; M17) + 1.25 W camera (250 mA x 5 V)
Even G2 A: own battery, charged in its case.    Phone: optional, own battery (hotspot only).
Sum of items: 6.55 W → runtime 9.0 h at 0.81 conversion (UNVERIFIED proxy; M15).
Ceiling: 5 V x 3 A = 15 W → runtime ≥ 3.9 h. Quote runtime as 3.9-9.0 h until M16.
```

The gateway uses the Pi's own BLE radio: no added part and no added load line.

### No hot swap (power.hot_swap = false)

Hot swap needs a ≥ 65 W charger at the FC41 input (Baseus, extract), and the charger is a part:

| Item | $ | Source |
|---|---|---|
| Worst-case BOM (section 5b) | 980.48 | every line at its highest price seen |
| Cheapest ≥ 65 W USB-C PD charger seen: Ugreen Nexode Air 65 W | 21.49 | UNVERIFIED: search extract of https://pcworld.com/article/3186086/ugreen-tiny-65w-gan-charger-is-22-now-and-it-comes-with-a-fast-cable.html (undated deal, seen 2026-12-04) |
| **Total** | **1,001.97** | > $1,000 |

The rev 1.1 reasons still stand. Nothing is swapped: swapping the single pack reboots the Pi. Raspberry Pi's "happens
seamlessly" note is about a multi-port supply's outputs, not a charger at a bank's input. M18 (20 plug cycles under
load) is needed before `hot_swap` could be true.

### Retention (R-SAF-4)

- **The G2**, the electronic eyewear, is retained by its own Chums cord. If it slips off the nose it hangs at the neck.
- **The camera, Tx board and carrier** ride on a buckled strap, and the LAN cable ties them to the belt node.
- **The protector is not retained.** Its cord was removed (section 1a). If it falls it is a $7 polycarbonate FOD item
  with no metal parts (MCR and Arbill, extracts). Mitigations, none of which touch it: it sits snug over the G2 (M12);
  it is checked at each donning; at aircraft work it goes on the wearer's own item list for the FOD walk-down. Whether
  R-SAF-4 ("Glasses are tethered or retained so they cannot become FOD") covers the protector is open question 4. If it
  does, the only routes are a §5.6-documented retainer from MCR (none found) or a protector whose maker lists a
  retainer.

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
| C2 | Tx board → Rx board | LAN cable (kit, 1 m CAT5E per Arducam's CSI-to-LAN kit doc), in two strap clips, then the nape, then a collar clip | 1 m (kit allows 15 m) | 6 |
| C3 | Rx board → Pi 5 CAM/DISP 0 | 22-pin mini to 15-pin FFC | 200 mm | 7 |
| C4 | FC41 → Pi 5 USB-C | built-in USB-C cable of the bank | not stated; if it does not reach the pouch, a 5 A cable is an order-day addition (M10) | 8 |
| C5 | Active Cooler → FAN header | fan lead | built in | 3 |
| — | G2 ↔ Pi | BLE, no cable | — | — |

**Strain relief (drawing value, section 6 step 5).** The 8 cm ribbon is held in a printed channel on the carrier. The
LAN cable leaves the Tx board through a printed saddle on the carrier, then runs in two printed friction clips on the
strap band (one at the temple, one at the back). A pull on the cable loads the strap, not the RJ45 socket or the ribbon.

**Breakaway (M10).** A snag must pull the cable free before it moves the strap on the head. The Tx-end RJ45 plug has its
latch tab cut off, so it holds by friction, and the strap clips and the collar clip are friction-only. Under a snag the
cable pulls out of the clips, then the plug leaves the Tx board. The Pi logs the camera loss and the G2 shows "camera
link lost". Whether the Tx and Rx boards tolerate a hot unplug is not published (M10, M17).

## 5. BOM, worst case, order sheet and order-day checklist

### 5a. BOM summary (designs/lofi/bom.csv)

| Line | Part | Qty | Unit $ | Price evidence | Grade | Head-worn |
|---|---|---|---|---|---|---|
| 1 | Even Realities G2 A | 1 | 599.00 | Even product page, read 2026-12-05 | 1.0 | yes |
| 2 | Raspberry Pi 5 2 GB | 1 | 77.50 | official list price, read; order source PiShop (Approved Reseller list read 2026-12-05) | 1.0 | no |
| 3 | Active Cooler | 1 | 12.95 | PiShop, extract | 0.5 | no |
| 4 | A2 microSD 32 GB | 1 | 24.95 | PiShop, extract | 0.5 | no |
| 5 | Camera Module 3 | 1 | 29.25 | Adafruit, extract | 0.5 | yes |
| 6 | Arducam LAN extension kit U6248 | 1 | 58.74 | RobotShop US RB-Adu-226, extract | 0.5 | yes |
| 7 | Pi 5 camera cable 22-15 pin | 1 | 2.70 | Adafruit, extract | 0.5 | no |
| 8 | Baseus EnerFill FC41 20K 100 W | 1 | 79.99 | Baseus regular price, extract | 0.5 | no |
| 9 | MCR Safety OG110AF OTG protector | 1 | 7.00 | MCR shop, extract | 0.5 | yes |
| 10 | **Chums Universal Fit 3 mm** (new) | 1 | 8.99 | Sportsman's, extract | 0.5 | yes |
| 11 | **TELESIN GP-HMS-T04 head strap** (new) | 1 | 7.34 | B&H, extract | 0.5 | yes |
| 12 | Polymaker PETG 1 kg | 1 | 19.99 | Staples, extract | 0.5 | spool no; carrier yes |
| 13 | Condor Gadget Pouch | 1 | 16.95 | Evike, extract (CONFLICT with $19.25 on 2026-12-04) | 0.5 | no |
| | **Total** | | **945.35** | 72% of dollars read at 1.0; scorer 0.86 | | |

Every line has a seller, and no line grades 0. Each of the 11 lines at 0.5 names the refusing host, the tool and its
error (curl 403 or WebFetch ENOTFOUND, 2026-12-05) in its record's `price_src` or, for line 5, in the BOM notes. The
Croakies line is removed.

**B-56 (Pi).** The Raspberry Pi Approved Reseller list for the United States
(https://www.raspberrypi.com/resellers/?country=United+States, read via WebFetch 2026-12-05) lists PiShop.us. Seeed and
Newegg are not on it. The PiShop page itself still refuses (curl 403, WebFetch ENOTFOUND), so the order price is the
PiShop extract, equal to the official list price that was read
(https://www.raspberrypi.com/news/price-increases-for-2gb-raspberry-pi-4-and-raspberry-pi-5/, $77.50 from 2026-10-01).
The BOM cites that list price (`data/lofi-parts.yaml#rpi-5-2gb.list_price_usd`, grade 1.0). No authorised reseller's
price page has been read, so that part of B-56 stays open. The Newegg $95.99 seller is still unnamed: www.newegg.com and
www.klarna.com refuse curl.

Headroom under $1,000: **$54.65** at order prices and **$19.52** at the section 5b worst case (it was $29.85 in rev
1.1). That $19.52 is the headroom for the cycle-4 P8 confirm switch (section 5e).

### 5b. Worst case: every line at the highest price seen

The rule is in the `data/lofi-parts.yaml` header, as adopted by the cycle-2 integrator. Per line, take the highest US
price seen for the same SKU from the maker, an authorised reseller or a first-party US retailer, in stock or not.
Excluded, each named below: a different SKU (colour, end size, pack or line), a marketplace or rebranded listing, a
listing whose seller is not shown, a non-US price, a bulk minimum order.

| Line | Order price | Worst price | Where | Seen but excluded (reason) |
|---|---|---|---|---|
| 1 G2 A | 599.00 | 599.00 | Even (read) | bundles at $758, $828, $948 (other SKUs) |
| 2 Pi 5 2 GB | 77.50 | **85.25** | Seeed (read 2026-12-05; ships from US warehouses; not on the Approved Reseller list, counted conservatively) | Newegg $95.99, seller not shown (+$10.74) |
| 3 Active Cooler | 12.95 | **15.00** | SparkFun (extract) | — (Seeed $5.00, read, is lower) |
| 4 SD card | 24.95 | 24.95 | PiShop, SparkFun (extracts) | — |
| 5 Camera Module 3 | 29.25 | **33.99** | Micro Center (extract) | — |
| 6 U6248 | 58.74 | 58.74 | RobotShop US (extract) | Newegg $88.99, an up-to-10 m kit (other SKU); The Pi Hut GBP 60 (not US) |
| 7 Camera cable | 2.70 | 2.70 | Adafruit (extract) | — |
| 8 FC41 | 79.99 | 79.99 | Baseus regular (extract) | Newegg $103.99 (rebranded listing, no current price) |
| 9 OG110AF | 7.00 | **18.29** | Quill (extract) | Hisco $63.40 per box of 12 (pack) |
| 10 Chums 3 mm | 8.99 | **9.99** | Campmor, Herring's (extracts; may be another colour, counted) | Walmart $10.99 Royal, seller not shown (+$1.00) |
| 11 TELESIN strap | 7.34 | 7.34 | B&H (extract) | Walmart TELESIN headband $12.59, seller and SKU not shown (+$5.25) |
| 12 PETG 1 kg | 19.99 | **22.99** | PolyLite PETG wholesale list (other SKU, counted conservatively) | Newegg $45.52 Clear, marketplace seller KulievFrame (other colour) |
| 13 Pouch | 16.95 | **22.25** | Zoro, same SKU MA26-002 (https://www.zoro.com/condor-outdoor-products-gadget-pouch-black-ma26-002/i/G908107099/, extract) | $26.75 other colour (sold out) |
| **Total** | **945.35** | **980.48** | | |

Arithmetic: 599.00 + 85.25 + 15.00 + 24.95 + 33.99 + 58.74 + 2.70 + 79.99 + 18.29 + 9.99 + 7.34 + 22.99 + 22.25 =
**980.48**. Against rev 1.1's $970.15: pouch worst +$3.00 (Zoro), strap +$7.34, retainer $9.99 − $10.00 = −$0.01.

**Against the lines.** $980.48 is ≤ $1,000 (the R-BUD-1 target, which CYCLE.md build readiness uses), with $19.52 to
spare. It is **$5.48 over the $975 order-safety margin** that rev 1.1 was held to in cycle 2. Route C costs that margin:
the strap is a new line, and no cheaper strap with a published mass was found.

| Reading | Worst case | Against $1,000 |
|---|---|---|
| This section's rule | $980.48 | meets, $19.52 to spare |
| Also every seller-unknown listing: Newegg Pi $95.99 (+$10.74), Walmart Chums $10.99 (+$1.00), Walmart TELESIN $12.59 (+$5.25) | $997.47 | meets, $2.53 to spare |
| Also the Newegg Clear PETG $45.52 (marketplace, other colour, +$22.53) | $1,020.00 | over |
| Every listing of any variant seen (adds Newegg FC41 $103.99 +$24.00, Newegg 10 m U6248 kit $88.99 +$30.25, $26.75 pouch colour +$4.50) | $1,078.75 | over |

**Build readiness (CYCLE.md):** nominal $945.35 ≤ $1,000; worst $980.48 ≤ $1,000; `python3 -m calc.sources` reports 0
source errors; no BOM line grades 0; no placeholder; a seller on every line. **The LoFi build trigger stays on.**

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
| 10 | Sportsman's Warehouse | p262281, black 3 mm | https://www.sportsmans.com/clothing-outdoor-casual-men-women-youth/accessories/eyewear/chums-universal-fit-rope-sunglasses-retainer-black/p/p262281 | 1 | 8.99 | 2026-12-05 | extract | not shown |
| 11 | B&H Photo | 1652536-REG | https://www.bhphotovideo.com/c/product/1652536-REG/telesin_gp_hms_t04_head_strap.html | 1 | 7.34 | 2026-12-05 | extract | in stock (extract) |
| 12 | Staples | PB05003 (product 24795084) | https://www.staples.com/polymaker-petg-filament-1-75mm-1kg-grey-pb05003/product_24795084 | 1 | 19.99 | 2026-12-04 | extract | not shown |
| 13 | Evike | 27565 (MA26, black) | https://www.evike.com/products/27565/Condor-Tactical-Gadget-Pouch-Color-Black/ | 1 | 16.95 | 2026-12-05 | extract ("In Stock limited quantity") | limited (extract) |
| | | | | | **945.35** | | 2 lines at 1.0, 11 extracts | |

Ten vendors. Shipping and sales tax are not in the BOM; only the G2's $15 is known (Q11).

### 5d. Order-day checklist

**Rule: re-price every line on order day. If the total exceeds $1,000, take the substitutes below in order until it is
≤ $1,000. If it still exceeds $1,000 after S8, do not order.**

1. **G2 A first:** Even's offer carries `priceValidUntil` **2026-12-31**. Order before that date, or re-read the page
   and re-sum if the date has passed.
2. Open each order-sheet URL. In a dated copy of the order sheet, record each line's price, stock and lead time and each
   vendor's shipping, then sum the 13 lines.
3. Line 2 is the Pi 5 **2 GB** at PiShop. If PiShop is out of stock, buy Seeed 102111005 ($85.25, read; limit 1 per
   account) and add any duty Seeed shows at checkout. Do not change to the 4 GB board without a failed M28 (section 2d).
4. Line checks:
   - line 4: order the 32 GB A2 card variant (the page shows $19.95 and $24.95);
   - line 6: read what the U6248 box contains. A 22-to-15-pin FPC makes line 7 unnecessary (S5); M2 screws and spacers
     fix the Tx board (section 6 step 5);
   - line 10: black, 3 mm, "Universal Fit" (not another Chums model);
   - line 11: confirm the listing includes the thumbscrew for the 3-prong joint (no extract shows it). If it does not,
     print a thumbscrew and nut from the PETG line; no part is added.
5. **Fit contingency (if M12 or M12-HF fails with the OG110AF):** the 3M SecureFit 3700 OTG, SF3701, $14.23 at Motion
   (`data/eye-protection-integration.yaml#eyepro-3m-securefit-3700-otg`; price an extract; marking Z87+ in a 3M
   spec-sheet extract, `.z87_marking`, UNVERIFIED). Effect on the worst case: ordered with the build as a second
   protector, +$14.23 → **$994.71** (still ≤ $1,000; headroom $5.29); bought instead of the OG110AF, −$18.29 + $14.23 →
   **$976.42**. If it replaces the OG110AF, `safety.z87` would cite that record's z87 spec, the head-worn rows change, and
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
| — | — | S1-S8 together | | $46.90-52.90 |

### 5e. Step-confirm input with gloves (P8, cycle 4): a conditional line only

Rev 1.2 has no priced glove-operable confirm switch, and params has no confirm leaf. **If cycle 4 adopts P8**, the
switch is an off-head mechanical device (a foot switch or a body-worn button) on its own BOM line with `head_worn`
false, wired to a Pi GPIO, and priced so the worst case stays ≤ $1,000: **at most $19.52** at its worst price. Its
`device_ok` and `false_press_per_hour` come only from a glove log (P8 rule 4). Until then, step confirmation is voice
(Vosk) and, if Vosk is off (section 2d), a G2 temple tap.

## 6. Build steps and tools

Tools (shop tools, not parts; not priced): FDM printer with PETG settings; flush cutters; small Phillips screwdriver;
calipers; a 0.1 g scale; a USB-C inline meter; a lux meter; a photodiode and scope or 240 fps video (M1); a phone
inclinometer app; a tape measure; a laptop with Raspberry Pi Imager.

1. Flash 64-bit Raspberry Pi OS Lite (Bookworm) to the A2 microSD. Fit the Active Cooler (push pins, fan lead to the
   FAN header). Run M28 (RAM) once the software of steps 4 and 6 is installed.
2. Connect the Rx board to CAM/DISP 0 with the 200 mm cable (or the kit's FPC, S5). Then connect Camera Module 3 → 8 cm
   ribbon → Tx board, and Tx → Rx with the LAN cable.
3. Run `rpicam-hello --list-cameras`. Expect imx708 with a 4608 x 2592 mode. Record fps and drops through the kit (M3).
4. Install PaddleOCR v5 ncnn (Qengineering build), zxing-cpp and the `assistant/` engine.
   - Capture full-resolution stills or crops with Picamera2, with two buffers and the shutter capped at 4 ms.
   - Run OCR only on crops of at most 768 x 768 px. Never run text detection on the full 4608 px frame (36x the pixels;
     unbudgeted in RAM and in R-AI-1).
   - How the label crop is located is not yet designed (Q13; B-57(5) remains).
5. **Print and assemble the carrier.** It is PETG and attaches only to the strap; nothing is fixed to the protector or
   the G2. Drawing values:
   - **Aim:** the camera's optical axis sits **10° ± 2° below the carrier's datum edge** (a straight edge moulded along
     the carrier's top), set by a printed 10° wedge between the camera plate and the 2-prong tab. At each donning the
     wearer stands with the head upright, sets the datum edge level (phone inclinometer on the edge, ±1°) and tightens
     the prong thumbscrew (kill fact f; M20 checks coverage and drift).
   - **Strap range:** the band must cover head circumferences of **500-640 mm**. ANSUR II (US Army, public working
     databases, 4,082 men and 1,986 women) gives 500-635 mm, pooled p1 527 mm and p99 614 mm. These were computed from
     https://raw.githubusercontent.com/senihberkay/US-Army-ANSUR-II/HEAD/ANSUR%20II%20MALE%20Public.csv and the FEMALE
     file, a GitHub mirror (UNVERIFIED; the DTIC report ADA611869 answered HTTP 403). The TELESIN range is not published
     (M29).
   - **Camera fixing:** four M2 screws, nuts and 7 mm spacers on the Camera Module 3 holes. "Board dimensions and
     mounting-hole positions for Camera Module 3 are identical to Camera Module 2" (mechanical-drawings.adoc,
     raspberrypi/documentation, read 2026-12-05). NopSCADlib's Camera Module 2 PCB gives 25 x 23.862 mm and four 2.2 mm
     holes, 21.0 mm apart along the 25 mm edge and 12.5 mm apart across (UNVERIFIED: a secondary CAD library, read). The
     carrier's hole pattern is printed at 21.0 x 12.5 mm and checked with calipers on the delivered board (M8).
   - **Tx board fixing:** ASSUMED M2 on a camera-module pattern. Arducam's CSI-to-LAN kit doc lists "4xM2 4 Screw, 4xM2
     Hex Nut, 4xM2 7 Hex Spacer" in that kit (https://docs.arducam.com/Raspberry-Pi-Camera/Tof-camera/CSI-to-LAN-Kit/,
     read). The U6248 Tx outline and holes are not published; RobotShop's "Board: 25 x 38 mm" does not say which board.
     Replace with **M8** (calipers on the delivered Tx board) before printing the final carrier.
   - **Strain relief:** a printed ribbon channel on the carrier and a cable saddle at the Tx board exit; two printed
     friction clips on the strap band hold the LAN cable (section 4).
   - **Breakaway:** cut the latch tab off the Tx-end RJ45 plug; every cable clip is friction-only (section 4, M10).
   - Weigh the prints (M9). No zip ties (they would be a part).
6. **Display path.**
   - **Gateway (primary):** install men-g2-ble-gateway on the Pi (Python 3.11+ and its requirements: bleak, aiohttp,
     Pillow, fastmcp), run it headless (`--no-gui`), and build liblc3 (the submodule) for the microphone. Set the host to
     127.0.0.1 or set an `api_key`, and leave MCP off. Turn the phone's Bluetooth off and close the Even app before the
     gateway connects. Run M27 step 1 and M1 (sweep the queue interval and set the minimum stable value).
   - **Enterprise (co-primary), in parallel:** register on the Even Hub portal and apply under its Enterprise tab. After
     approval, Even supplies the device licences and the enterprise firmware. **Even installs the first enterprise
     image; the SDK's `startOta` cannot**, because it needs a READY enterprise pair. Then build the Android app from the
     SDK's Kotlin controller (scan → connect → READY → text container → `updateText`) and run M27 step 2.
   - **Even Hub** only if both fail (section 3a).
7. Internet: the Pi joins site Wi-Fi, or a phone hotspot with the phone's Bluetooth off. The Claude API calls use it.
8. Wear it: put on the G2 A and slip the Chums cord's ends over the G2 temple tips. Put the OG110AF on over the G2, with
   nothing on it. Put the strap on above the ears with the carrier at the forehead, and set the aim (step 5). Route the
   LAN cable through the two strap clips and down the nape to the collar clip. Put the Pi and Rx board in the Condor
   pouch on the belt and the FC41 in a pocket.
9. **Wear gate (section 6a).** No bench or aircraft use until the user's wear-gate records are complete and
   `python3 -m calc.weargate` prints `lofi: wear gate open`.
10. Run M1-M29 (section 8) before any bench use.

### 6a. Wear-gate records (the user's, under build/lofi/safety/)

The user makes and files these records. **No work item writes under build/** (CYCLE.md Rule 5); `calc/weargate.py`
only reads them. The file is `build/lofi/safety/wear-gate.yaml`, with:

- `revision: 1.2`, and `config_sha256` from `python3 -m calc.weargate --sha lofi` on the day. The hash covers the
  head-worn BOM rows and the `safety.*` leaves; it was `3d99fde4…d192` on 2026-12-05 and changes with any head-worn or
  safety change, such as the SF3701 swap.
- `tests`, each with date, operator, lab_or_site, part_lot_or_serial, revision 1.2, result pass and a log file in
  build/lofi/safety/:
  - **M26:** the Z87+ marking read on the delivered OG110AF, with its edition;
  - **M12-HF:** the §9.10 lateral check, a 1.5 mm rod at six positions on a headform, with the G2 under the protector;
  - **M12:** the 5-user try-on;
  - **NO-ATTACH:** a photo and a signed check that nothing is attached to the delivered protector (route C).
- `site_acceptance`: the written hazard-assessment certification of **29 CFR 1910.132(d)(2)** for this assembly at the
  workplace (workplace, certifier, date, revision 1.2, log).

## 7. Catches

- **Focus mismatch at 45 cm.** The G2 image sits about 2 m away, so a glance from work at 45 cm needs |1/2 − 1/0.45| =
  **1.72 D** of re-accommodation (R-DSP-6 ≤ 1.5 D). Mitigations: short glance cues, speech for severity-3 deterministic
  mismatches, and Even's prescription lenses (their effect on image distance is unpublished; M14).
- **Protector fit and fogging.** The G2 front (≥ 118 mm; about 132 mm hinge to hinge per an extract) must fit inside an
  OG110AF of unpublished inner size, now with the Chums cord ends on the G2 temple tips (M12, M12-HF). Two lens layers
  trap warm air. D3 splash steps need goggles (Uvex Stealth OTG S3970HSF, $27.59 at Zoro, extract; not in the BOM).
- **Unretained protector.** A FOD risk accepted in exchange for an unmodified protector (section 4, open question 4).
- **The strap is heavier than the mount it replaces.** 218.8 g in total, 117 g of it on the strap. Strap slip changes
  the camera aim (M20 logs drift). The strap sits above earmuff cushions and must not lift a bump cap (M29).
- **The cord on the G2 temple tips.** The tips hold the battery, processor and antenna. Whether the cord ends grip the
  tips, cover the temple touch area or detune the antenna is M12 and M23.
- **Voice in noise.** The derived limit is 63.8 dBA: below the BSC bench at 65 dBA and far below the hangar at 85 dBA.
  Until M19, plan for G2 tap confirmation at the hangar and ramp.
- **2 GB of RAM** with Vosk: 41-53% free on sourced items; the gateway runtime is unmeasured (M28; fallback in section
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

- BMBL B.5 requires lab equipment to be decontaminated before it leaves the lab, and C.2 requires eye protection to be
  decontaminated or discarded after use (`bmbl_bsl2_equipment_decon_before_removal`,
  `bmbl_bsl2_eye_protection_decon_after_use`). A G2 that never leaves the room meets B.5 without being disinfected.
- BMBL does not bar a non-disinfectable personal item at BSL-1/2 (`bmbl_bsl2_bars_non_disinfectable_personal_items`
  false); the institution's risk assessment decides.
- Under (a), a splashed G2 has no permitted agent, so it must stay in the lab or be discarded ($599); (c) plans for that
  from the start. (e) has no product for see-through glasses (`disposable_cover_for_see_through_glasses` false) and
  would cover the touch area.

Protocol:

1. One head unit (G2, Chums cord, strap, carrier, camera, Tx board) is assigned to the BSL-2 room and stays there. It
   cannot also serve the hangar.
2. After each session, wipe the OG110AF, the carrier, the camera housing and the LAN cable with 70% ethanol
   (`bmbl_bsc_wipe_agents`; intermediate level, `ethanol_70_disinfection_level`). Never wipe the G2 with alcohol.
3. The strap is fabric: replace it ($7.34) if it is splashed.
4. A G2 splashed with human blood or OPIM is discarded: 1910.1030(d)(4)(ii) requires decontamination after contact,
   and no agent is permitted. The (d)(2)(xiv) label (`osha_bbp_non_feasible_decon_label`) applies only to servicing and
   shipping, not to continued use. Protective coverings under (d)(4)(ii)(B) (`osha_bbp_protective_covering_allowed`)
   are allowed on surfaces, but none is found for see-through glasses.
5. The G2 is put on and taken off with clean, ungloved hands, outside the work zone.
6. With the gateway path there is no paired phone in the lab. If the co-primary path is used there, the phone stays in
   a sealed pouch.

## 8. First measurements (numbered)

| M | What | Method and pass criterion | Replaces |
|---|---|---|---|
| M1 | Display latency to the photon | From the host timestamp of `POST /api/display` (gateway) or `updateText` (SDK app) to the first photon (photodiode or 240 fps video). 1,000 cue-size updates at the default queue interval (100 ms) and at the minimum stable interval (sweep 100/50/20/8 ms; no dropped or reordered cue). Report median and p95. Pass: p95 ≤ 260 ms (Pi host) or ≤ 250 ms (phone branches). | `latency.*.gateway_queue`, `ble_display`, `display_frame` |
| M2 | VLM uplink, and the relay on the SDK branch | crop upload time over site Wi-Fi and over a phone hotspot; on the SDK branch only, a timestamped Pi → app socket echo, 1,000 messages, phone power saving on and off; median, p90, p99 | part of `latency.vlm.cloud_roundtrip`; the relay if the SDK branch is used |
| M3 | Frame rate and drops through the LAN kit | `rpicam-hello --list-cameras`; 10 min at 4608 x 2592 and 2304 x 1296; dropped frames; buffer hand-off | `camera.fps`, `latency.fast.transfer` |
| M4 | Decide step | engine step plus string compare on the Pi, 10,000 events | `latency.fast.decide` |
| M5 | OCR under load | 200 real labels; detect and recognise ms at the crop size; CER; crop-localisation hit rate | `ocr_detect`, `ocr_recognize` |
| M6 | Haiku round trip | 200 crops of 1000 x 1000 with effort `low` and thinking disabled; median and p95; tokens per call | `latency.vlm.cloud_roundtrip`, API cost |
| M7 | Protector mass | scale, 0.1 g, bare spectacles out of the bag | `mass.head.protector` (57.3 g packaged bound) |
| M8 | Tx board mass, outline and holes | scale and calipers | `mass.head.tx_board`; the Tx fixing pattern |
| M9 | Carrier mass | scale: carrier, wedge and two strap clips | `mass.head.carrier` |
| M10 | Cable share, reach, strain relief and breakaway | Weigh the cable above the collar clip; check 1 m reach when bending at the bench; 10 sideways pulls at the collar and 10 at the strap: the cable must leave the clips and the plug leave the Tx board before the strap moves; no tension reaches the ribbon; the Pi logs the loss and the G2 shows "camera link lost"; the FC41 cable reaches the pouch (C4). | `mass.head.cable_head_share`, section 4 |
| M11 | Retainer and strap mass | scale: the Chums cord; the TELESIN strap with its mount | `mass.head.g2_retainer`, `mass.head.strap` |
| M12 | Try-on, 5 users | Calipers: G2 front width, temple-tip thickness with the cord ends on; OG110AF inner width and height. 5 users: no contact on the G2 lenses, the cord ends clear of the protector temples, comfortable for 30 min. The side-gap check is M12-HF. | kill fact (e) |
| M12-HF | Lateral coverage on a headform | Z87.1-2020 §9.10: the headform mounted vertically, a 1.5 x 125 mm rod directed horizontally at the six lateral positions (three 10 mm above and three 10 mm below the eye plane, at 90° temporal to each eye), with the G2 and its cord worn under the OG110AF. Pass: the rod does not contact the headform inside the §7.1.3 zone (no opening > 1.5 mm from the lens plane to 10 mm behind the cornea). Fixture: `data/lofi-first-article-kit.yaml#kit-cadex-en168-headform-medium` (price on quote only) and `#kit-uxcell-304-rod-1p5x150`; or a Z87.1 lab runs it. | wear-gate test M12-HF |
| M13 | See-through T | lux meter behind G2 + protector vs open, 500 lx and daylight | `display.transmittance` |
| M14 | Canvas angular size and image distance | photograph a full-canvas frame against a grid at 2 m; with and without an Rx lens | R-DSP-2, R-DSP-6 |
| M15 | Bank Wh at 5 V and efficiency | full discharge through a USB-C meter | `power.conversion_eff`, `power.battery_wh` |
| M16 | Pi load power | USB-C meter, OCR + VLM + gateway + Vosk, 30 min | `power.items.compute` |
| M17 | Extender power, Rx feed and hot unplug | meter with and without the kit; check the Rx feed; unplug the Tx RJ45 under power 10 times and check both boards still work | `power.items.camera_extender`; breakaway safety |
| M18 | Pass-through top-up (only if a charger is added) | 20 charger plug cycles under OCR load; no reboot, no under-voltage | `power.hot_swap` |
| M19 | ASR vs noise | recorded hangar noise at 60/65/75/85 dBA; 100 "next"/"confirm" utterances through the G2 mics → gateway → liblc3 → Vosk; the highest level with accuracy ≥ 95% | `audio.asr_noise_dba` |
| M20 | Camera aim, coverage and drift | overhead reference camera; label fully in frame, n ≥ 10 x 3 runs; pitch 0/10/20°; the wedge gives 10° ± 2°; pitch drift over a 30 min session | `camera.aim_pitch_deg`, model `in_view` |
| M21 | Exposure and blur | 2 mm labels at 40 cm, 500 lx, shutter 2/4/8 ms with head motion | `camera.exposure_ms` |
| M22 | Thermal in the pouch | 2 h OCR + Vosk loop in the closed pouch; throttling flags | compute |
| M23 | G2 retainer grip and BLE | With the Chums ends on the G2 tips: 20 head-down shakes and 20 forward bends, no slip; pulled off the nose, the G2 hangs on the cord; pull-off force of each end; BLE RSSI at the Pi and the M1 latency with and without the cord ends; temple touch still works. | `safety.retained` (grip) |
| M24 | Luminance at the eye | spot meter on a full-white patch | `display.luminance_eye_nits` |
| M25 | AI channels | 20 recorded bench sessions per procedure; fit step, zone, count, detail, well and voice; tune policy thresholds | `ai.channels.*`, `ai.policy.*` |
| M26 | Z87+ marking | read the lens and frame markings on the delivered OG110AF, including the edition (2020 or 2025) | `safety.z87` |
| M27 | Display-path bring-up | **Step 1 (gateway):** on the delivered G2 A's firmware, the gateway connects, a POSTed text renders, `glasses.mic_audio` frames decode with liblc3 and `glasses.touch` events arrive; record the firmware version. **Step 2 (enterprise):** list the delivered unit's GATT services. If service ...8450 is absent, Even must install the first enterprise image (the SDK's `startOta` cannot: it needs a READY enterprise pair). Then issue one of the three free licences, connect, get both temples READY and check that `updateText` renders. If step 1 fails and Even refuses step 2, switch to Even Hub. | kill fact (a) |
| M28 | RAM on the 2 GB board | Full stack for 30 min: two 4608 x 2592 buffers, PP-OCRv5 at det 768 on real crops, zxing-cpp, Vosk with the grammar, the gateway streaming the mic, and the engine; `free -m` every 10 s. Pass: minimum MemAvailable ≥ 30% of MemTotal and no swap-in. Fallback order in section 2d. | section 2d |
| M29 | Strap range and coexistence with other PPE | tape the TELESIN band at its shortest and longest buckle settings (it needs 500-640 mm); wear it with earmuffs (strap above the cushions, no seal break), with a bump cap (no lift, cap fit unchanged) and under a D3 goggle strap | `telesin-gp-hms-t04-head-strap.circumference_range_mm` |

## 9. Expected value and evidence grade per requirement

### Before and after

These are private runs, never in `eval/`. Two fresh `git archive` copies of `arglasses/` at commit ee48086 (HEAD when
they were made; the later WIP snapshot 366204e already carries part of rev 1.2) were made: one as is (**before**, rev
1.1) and one with this item's four owned files copied in (**after**, rev 1.2). Each ran
`python3 -m assistant.sim.run --tier lofi --runs 100` and `--tier hifi --runs 100`, then `python3 -m eval.score`, each
with its own `ARGLASSES_OUT=$(mktemp -d)`, on 2026-12-05.

| | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| Before (rev 1.1, ee48086) | 65.5 | 92.1 | 53.7% (18/67 sourced) | none | $941 |
| **After (rev 1.2)** | **64.8** | **89.1** | **55.7%** (18/70 sourced) | none | **$945** |

HiFi scored 59.4 in both runs.

| Req | W | Value before → after | Credit | Evidence | Weighted points | Why |
|---|---|---|---|---|---|---|
| R-WER-1 | 4 | 132 → **219** g | 0.98 → **0.26** | 0.36 → 0.44 | **−1.53** | honest: the strap's 80 g, the carrier, and the protector's own 57.3 g figure (section 4); claimed −3.06 |
| R-SAF-4 | 1 | yes → yes | 1.00 | **0.00 → 0.50** | +0.40 | `safety.retained` derived on the Chums and TELESIN records instead of ASSUMED clips |
| R-BUD-1 | 10 | 941 → 945 | 1.00 | 0.82 → **0.86** | +0.32 | the Pi line cites the read list price (1.0); the Croakies line is gone; two new lines at 0.5 |
| R-AI-4 | 8 | 0.822 → 0.813 | 1.00 | 0.41 → 0.42 | +0.06 | value: step fp 0.1 → 1.96 (honest re-cite); evidence: that leaf is now sourced |
| R-AI-5 | 8 | 0.717 → 0.707 | 1.00 | 0.41 → 0.42 | +0.06 | same |
| R-AI-6 | 6 | 0.97 → 0.97 | 1.00 | 0.41 → 0.42 | +0.05 | same |
| R-AI-8 | 4 | 0.738 → 0.729 | 1.00 | 0.41 → 0.42 | +0.03 | same |
| R-AI-7 | 3 | 3.64 → 3.50 | 1.00 | 0.41 → 0.42 | +0.02 | same |
| R-AI-1 | 3 | 543 → **583** ms | 1.00 | 0.50 → 0.50 | 0 | honest: the gateway's 50 ms mean queue wait replaces the 10 ms phone relay |
| R-AI-2 | 2 | 3,476 → 3,516 ms | 1.00 | 0.50 | 0 | the same queue term on the VLM path |
| R-SAF-1 | 5 | yes | 1.00 | 0.50 → 0.50 | 0 | unchanged: the marking is still extracts only (every MCR and reseller host refused, 2026-12-05); M26 |
| All other rows | | unchanged | | | 0 | |
| **Sum** | | | | | **−0.58** (score −0.7 after rounding) | |

"Weighted points" is 100 x W x Δ[credit x (0.25 + 0.75 x evidence)] / 94.

**Isolation of the simulated changes.** With `ai.channels.step.fp_per_min` set back to 0.1 in the after copy, R-AI-4..8
return exactly to their before values (0.822, 0.717, 0.97, 3.64, 0.738), and the score is 64.7 / 89.1 / 55.0%. So every
simulated fall comes from the step fp re-cite (0.1 ASSUMED → 1.96 sourced), an honest change, and the evidence rise
(0.41 → 0.42) comes from the same leaf.

**Not achieved.** The plan expected R-SAF-1 evidence 0.5 → 1.0 (+2.0 points) from a read of the Z87 marking. No page
stating the OG110AF marking could be read: curl answered 403 for mcrsafety.com, shop.mcrsafety.com, my.arbill.com,
www.zoro.com, www.hisco.com, www.bhid.com, magidglove.com and www.lawsonproducts.com, and WebFetch answered ENOTFOUND for
shop.mcrsafety.com. The extracts also disagree on the edition (2020 vs 2025). M26 reads it on the part.

### Leaves changed in rev 1.2

| Leaf | Before | Grade | After | Grade | Basis |
|---|---|---|---|---|---|
| `name`, `revision` | rev 1.1 | 0 | rev 1.2 | 0 | text |
| `display.model`, `camera.model`, `audio.mic` | phone app, protector temple, phone ASR | text | gateway, strap carrier, Vosk on the Pi | text | section 2a |
| `camera.aim_pitch_deg` | 10, below the protector temple line | 0.5 | 10, below the carrier datum edge | 0.5 | Sprague et al. 2015; same derivation |
| `camera.exposure_ms` | 4, derived, no named input | 0.5 | 4, names `params:camera.fps`, R-SNS-3 and the CM3 record | 0.5 | P11(c) readiness |
| `latency.fast.relay_to_phone`, `latency.vlm.relay_to_phone` | 10, derived | 0.5 | removed | — | no phone in the path |
| `latency.fast.gateway_queue`, `latency.vlm.gateway_queue` | — | — | **50**, derived | 0.5 | `data/g2-display-path.yaml#g2path-men-g2-ble-gateway.text_queue_interval_ms` and `.text_queue_wait_max_ms` |
| `mass.head.protector` | 43, ASSUMED (another product) | 0 | **57.3** (packaged bound) | 0.5 | `#eyepro-mcr-og110af.mass_g` |
| `mass.head.mount` | 10, ASSUMED | 0 | removed | — | route C |
| `mass.head.carrier` | — | — | 8, ASSUMED | 0 | M9 |
| `mass.head.strap` | — | — | **80** | 0.5 | TELESIN record |
| `mass.head.retainers` | 14.2 | 0.5 | removed | — | protector cord removed |
| `mass.head.g2_retainer` | — | — | **8.5** | 0.5 | Chums record |
| `safety.retained` | true, ASSUMED | 0 | true, **derived** | **0.5** | Chums and TELESIN records |
| `safety.z87` | true, OG110AF record | 0.5 | same; note updated (route C, M26, M12-HF) | 0.5 | edition CONFLICT recorded in the record |
| `safety.cleanable` | false | 1.0 | false; note names protocol (c) | 1.0 | section 7a |
| `power.hot_swap` | false ($991.64) | 0.5 | false ($1,001.97) | 0.5 | section 4 |
| `ai.channels.step.fp_per_min` | 0.1, ASSUMED | 0 | **1.96** | 0.5 | `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`; `step.delay_s` stays the stand-in for its timing |
| `ai.policy.label_matcher` | — | — | `exact` | declared | bench/LOOKALIKE.md; nothing reads it until B-29(a) |
| `ai.policy.value_parser` | — | — | `fit` | declared | bench/LOOKALIKE.md (M5); nothing reads it until B-29(a) |

`ai.policy.ask_min_severity` and `cue_min_severity` stay ASSUMED (M25): no source was found. No `ai.channels.confirm`,
`device_ok`, `false_press_per_hour` or `audio.asr_limit_snr_db` leaf is added (section 5e).

**Sourced leaves (B-57(6)).** Of the fifteen leaves rev 1.1 listed as ASSUMED, cycle 2 sourced five. Rev 1.2 sources two
more: `ai.channels.step.fp_per_min` (1.96, the perception-gaps record) and `mass.head.protector` (57.3 g, the OG110AF's
own packaged figure). That makes seven of fifteen, so the sixth sourced leaf is in. `safety.retained` also moves from
ASSUMED to derived. Still ASSUMED: transfer (M3), decide (M4), zone recall (M25), Tx board (M8), cable share (M10),
extender power (M17) and the carrier (M9, which replaces the mount leaf).

### Current expected values (after)

| Req | Metric | Expected | Target | Credit | Evidence | Main basis |
|---|---|---|---|---|---|---|
| R-BUD-1 | BOM | $945.35 (worst $980.48) | ≤ 1,000 | 1.00 | 0.86 | 2 lines read, 11 extracts |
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
| R-SNS-5 | Connected tools | 0 | ≥ 1 | 0.00 | 1.00 | |
| R-AI-1 | Fast latency | 583 ms mean (633 at the longest queue wait) | ≤ 600 | 1.00 | 0.50 | section 2a; M1 |
| R-AI-2 | VLM latency | 3,516 ms | ≤ 4,000 | 1.00 | 0.50 | |
| R-AI-3 | Offline | no | no (LoFi) | 1.00 | 0.50 | |
| R-AI-4 | Sim recall | 0.813 | ≥ 0.75 | 1.00 | 0.42 | simulator |
| R-AI-5 | Caught before commit | 0.707 | ≥ 0.6 | 1.00 | 0.42 | simulator |
| R-AI-6 | FA/h | 0.97 | ≤ 2 | 1.00 | 0.42 | simulator |
| R-AI-7 | Asks/h | 3.50 | ≤ 10 | 1.00 | 0.42 | simulator |
| R-AI-8 | Protected | 0.729 | ≥ 0.7 | 1.00 | 0.42 | simulator |
| R-WER-1 | Head mass | 218.8 g | ≤ 130 | 0.26 | 0.44 | section 4 |
| R-WER-2 | Runtime | 9.03 h (≥ 3.9 h floor) | ≥ 3 | 1.00 | 0.43 | |
| R-WER-3 | Hot swap | no | yes | 0.00 | 0.50 | $1,001.97 > $1,000 |
| R-SAF-1 | Z87 | yes | yes | 1.00 | 0.50 | reseller extracts; M26, M12-HF |
| R-SAF-2 | Ethanol-cleanable | no | yes | 0.00 | 1.00 | Even FAQ; protocol (c) |
| R-SAF-3 | IP code | 0 | 0 (LoFi) | weight 0 | 0.50 | bare PCBs |
| R-SAF-4 | Retained | yes | yes | 1.00 | 0.50 | G2 cord and strap; the protector is not retained |

## 10. Open questions

1. **Even enterprise access.** Will Even approve a lab application, and how does Even install the first enterprise image
   on a retail G2 A (not by `startOta`)? Does enterprise firmware remove consumer features? Does the Even Hub path put a
   vendor cloud in the runtime loop?
2. **Does R-BUD-1 count the phone?** Rev 1.2 needs a phone only as an optional hotspot; the co-primary branch needs one.
   At the reference price ($169.99) the build would be $1,115.34.
3. **The gateway on current firmware.** It names stock firmware v2.2.20; the current G2 firmware is 2.4.0
   (UNVERIFIED). Does it work on the delivered unit (M27 step 1)? Is there a Linux user report?
4. **R-SAF-4 and the protector.** Does "Glasses are tethered or retained" cover the protector? If so, MCR must name a
   retainer tested under §5.6 with the OG110AF, or the site must supply a protector whose maker lists one.
5. **R-WER-1 and strap-borne mass.** The metric sums all head mass against a 130 g target whose own source says
   "headband designs can carry more". Should strap-borne mass count the same as nose-borne mass?
6. **The $975 order-safety margin.** Cycle 2 held rev 1.1 to $975; CYCLE.md build readiness uses $1,000. Rev 1.2 is at
   $980.48. Which line applies on order day?
7. **MCR §5.6.** Does MCR Safety approve any retainer or accessory for the OG110AF?
8. **Cloud data policy.** May bench or aircraft images go to a cloud API at all?
9. **Pi price source.** Is the read official list price for line 2, ordered from an Approved Reseller whose page could
   not be read, acceptable evidence, or must the PiShop page itself be read?
10. **G2 decontamination.** Will Even name a permitted disinfectant? Otherwise R-SAF-2 stays failed.
11. **Shipping and tax.** Ten vendors; only the G2's $15 is known.
12. **Arducam kit.** The U6248 box contents (FPC, screws), the Tx board outline and holes (M8), the Rx feed and
    hot-unplug tolerance (M17).
13. **OCR crop localisation** (B-57(5)): a 2D-code-anchored box or a fixed central crop on a cue, and its latency leaf.
14. **Hosts to allow** (each would turn extracts into reads): shop.mcrsafety.com and mcrsafety.com (OG110AF marking,
    VLT, price), my.arbill.com (marking), www.pishop.us (lines 2-4, B-56), www.adafruit.com (lines 5 and 7),
    www.robotshop.com (line 6), baseus.com (line 8), www.bhphotovideo.com (line 11), www.sportsmans.com and
    www.campmor.com (line 10), www.evike.com and www.zoro.com (line 13, the pouch CONFLICT), www.newegg.com and
    www.klarna.com (the unnamed Newegg seller), pip.raspberrypi.com (Camera Module 3 drawings) and apps.dtic.mil (the
    ANSUR II report ADA611869, which answered 403).

## 11. Excluded, tracked

Not in the $945.35 total. Track them in the next budget review.

| Item | Why excluded | Reference cost | Source |
|---|---|---|---|
| Android phone (hotspot; host only on the co-primary and third branches) | the plan excludes the user's own phone | Samsung Galaxy A16 5G 128 GB unlocked, $169.99 | https://www.bestbuy.com/product/samsung-galaxy-a16-5g-128gb-unlocked-blue-black/6607858 (search extract) |
| Even enterprise SDK licence | not a part | $0 for three development devices per account; production price unpublished | https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (read 2026-12-04) |
| G2 shipping; other shipping and tax | not parts | G2 $15; others not shown | G2 A product page (structured data, read) |
| Shop tools and first-article instruments | tools, not parts | see `data/lofi-first-article-kit.yaml` | — |
| ≥ 65 W USB-C PD charger (hot swap) | over $1,000 at the worst case (section 4) | $21.49-26.37 | search extracts |
| Second protector (SF3701) | contingency only (section 5d) | $14.23 | `data/eye-protection-integration.yaml#eyepro-3m-securefit-3700-otg` |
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
  per million output tokens (prompts up to 100k tokens); a 1000 x 1000 crop is 1,296 tokens.
- Per call, with an ASSUMED 300-token text prompt and 50-token answer: (1,296 + 300) x $0.10/M + 50 x $0.50/M =
  **$0.000185**.
- At the planned 0.2 fps (one crop every 5 s while a procedure runs): 720 calls/h = **$0.133/h**. Over 168 h a month
  (8 h x 21 days, ASSUMED), that is **≈ $22/month**.
- At 1 fps: $0.66/h, ≈ $112/month.
- If thinking stays on: each 500 thinking tokens add $0.00025 per call, about +$30/month at 0.2 fps. M6 reports the real
  tokens per call.

**Out of scope for this item, remaining:** B-57(5) (the OCR crop rule and its latency leaf), B-57(7), and anything under
build/, assistant/, calc/, eval/ or requirements/, designs/README.md and the procedure files.
