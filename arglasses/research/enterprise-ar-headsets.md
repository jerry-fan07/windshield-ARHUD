# Enterprise and high-fidelity AR headsets: HiFi base candidates and the benchmark to beat

- **Topic:** off-the-shelf enterprise / high-fidelity AR devices buyable for <= $10,000 that could be the HiFi base or the benchmark (optical see-through, monocular assisted-reality, video-passthrough).
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebFetch could not resolve vendor hosts from this session (magicleap.care, forum.magicleap.cloud, vr.org failed DNS), so every value below was read through web-search extraction of the cited page. Vendor pages and datasheets are treated as primary; reseller listings, wikis, review sites and aggregators are tagged `UNVERIFIED`. "derived" means computed here from published numbers.

## Summary

Both benchmark optical see-through (OST) headsets are at end of life. Magic Leap 2 resellers may deliver only until 2026-12-31, and support ends 2027-12-31 (both dates rest on Magic Leap pages this sandbox cannot read; search extracts agree, see F1). HoloLens 2 updates stop 2027-12-31, and its Guides and Remote Assist apps stop on 2026-12-31. No current OST product matches ML2 on all of: 70° FOV, 2,000 nits with 0.3% segmented dimming, 60 Hz eye tracking, and raw access to every sensor. In-production options each drop something. XREAL AURA ($1,099–1,499) publishes no eye tracking or camera-frame API. Snap Specs ($2,195) has no eye tracking and lasts about 1 h measured. DigiLens ARGO has no published price. Monocular devices win on ruggedness: RealWear Navigator 520 (IP66, hot-swap) and Vuzix M400 (IP67, hot-swap, >2,000 nits, $1,499.99, supported to 2028-12-31); the see-through Vuzix M4000 is >1,000 nits per its 2025 sheet (not 5,000, corrected at verification) and is no longer listed by Vuzix. Passthrough headsets fail at the bench and aircraft: opaque on failure, no Z87.1 rating, 515–800 g, and measured loss of acuity and head movement. A $10k custom build is justified.

## Findings

All rows seen 2026-12-04. `[n]` = numbered source below. Structured records: `data/enterprise-ar-headsets.yaml`. XREAL AURA and Snap Specs 2026 are recorded once, as `xreal-aura` and `snap-specs-2026` in `data/cots-display-glasses.yaml`, and are not duplicated.

### F1. Sales and support status (decides whether a device can be a base at all)

| Device | Status on 2026-12-04 | Price USD (cheapest config) | End of support / key date | Src |
|---|---|---|---|---|
| Magic Leap 2 | Direct sales ended 2026-03-31. Resellers may deliver until 2026-12-31. Units sold after 2026-12-31 have no support or warranty. EU and Japan sales stopped earlier (not re-read at verification: every Magic Leap host and channelxr.com refused by the proxy; refused again in pass 2, by curl and WebFetch. Pass 2 search extracts agree and upgrade nothing: terms of sale revised 2026-02-19, resellers deliver through 2026-12-31, later units may lose support and warranty; the support page says "no longer for sale") | Launch: $3,299 Base, $4,099 Dev Pro, $4,999 Enterprise ($3,299 also in peer-reviewed tables [A7][A15]; the Dev Pro and Enterprise prices rest on the unread launch release [3]). Reseller: $3,999 `UNVERIFIED`, listing undated (pass 2 search extracts show undated CDW listings at $4,282–4,293) | Support and warranty through 2027-12-31 | [1][2][3][4][5] |
| Magic Leap (company) | Reported exit from first-party headsets, with 193 layoffs (2026-07-25) `UNVERIFIED` (vr.org, roadtovr.com, uctoday.com, techcrunch.com, floridajobs.org and warntracker.com refused at verification; search extracts tie the 193 to a Florida WARN notice for the Plantation, FL headquarters filed in July 2026, and report the company moving to waveguide supply; no primary read) | n/a | n/a | [6] |
| Microsoft HoloLens 2 | No longer manufactured as of December 2024 and out of stock in all geographies (Microsoft Learn, verified; was "production ended Oct 2024, sold while stock lasts", press) | $3,500 (launch list price, verified in peer-reviewed tables [A15][A7] and [A22]; techradar.com refused). Not sold new | Final feature release Nov 2024; monthly security servicing through December 2027 (verified; re-read in pass 2, release notes dated 2026-11-10). UK PSTI minimum: 2028-02-28 for units bought until 2025-02-28 | [7][8][9][A1][A2] |
| HoloLens 2 Industrial Edition | Same end of life as HoloLens 2. UK Microsoft Store: "currently not available", out of stock (verified) | $4,950 (not re-read) | December 2027 | [10][11][A1][A4] |
| Trimble XR10 (HoloLens 2 inside) | Was `CONFLICT` (Trimble "Order now $4,950" vs Microsoft Store "not available"). On 2026-12-04 the Microsoft Store XR10 page returns HTTP 404 ("Page cannot be found"); trimble.com refused by the proxy, not re-read. Pass 2: no Trimble end-of-sale notice found; the HoloLens 2 inside is no longer manufactured and out of stock everywhere [A2], so new units depend on remaining stock | $4,950 (not re-read) | Bound to HoloLens 2: December 2027 (derived from [A1]) | [12][13][A1][A3] |
| Dynamics 365 Guides / Remote Assist | Sales and renewals ended 2025-11-01 (verified: "subscriptions may be purchased or renewed until November 1, 2025") | n/a | Apps stop on 2026-12-31 (verified: end of support, "apps will no longer be functional"; data kept in Dataverse). Microsoft names no successor; it points to Marketplace apps and Teams Mobile spatial annotation | [14][15]; Microsoft Lifecycle: https://learn.microsoft.com/en-us/lifecycle/announcements/dynamics-365-guides-remote-assist-end-of-support |
| Snap Spectacles (5th gen, developer kit) | Developer rental only | $99/month, 12-month minimum ($1,188 total, derived) | not published | [16][17] |
| Snap Specs (2026 consumer) | Shipping began 2026-12-03 (52 mm size first). New orders ship early 2027 | $2,195 | not published | [18][19][20] |
| XREAL AURA (Android XR) | Orders opened 2026-10-28. Shipping from mid-Nov 2026 | List $1,279 (12/256 GB) and $1,499 (16/512 GB). Launch price $1,099 until the end of 2026 | not published | [21][22][23] |
| Samsung Galaxy XR | Shipping since Oct 2025. Android Enterprise features added Apr 2026 | $1,799 (launch). A 2026 price change is not verified | not published | [24][25][26] |
| Apple Vision Pro (M5) | Shipping. Price raised 2026-06-25, citing memory costs | $3,699 (was $3,499) | not published | [27][28][29] |
| Meta Quest 3 | Consumer only. Commercial SKUs and Horizon Managed Services sales ended 2026-02-20 | $599.99 (512 GB, since 2026-04-19) | Existing HMS customers supported to 2030-01-04 | [30][31][32] |
| Pico 4 Ultra Enterprise | Shipping via resellers | $899 / $877.99 `UNVERIFIED` | not published | [33][34] |
| Varjo XR-4 (PC-tethered) | Shipping. No 2026 price found | $3,990 Standard; $9,990 Focal Edition (2023 launch prices) | not published | [35][36] |
| Vuzix M400 | Shipping (both kits in stock on vuzix.com, verified) | $1,499.99 (Xtreme or Extended Wear kit, vuzix.com, verified; was $1,699.99 from the Remote Assist kit page, now 404); kits $1,799.99 at resellers (not re-read) | Product and technical support through 2028-12-31; OS stays on Android 13 with no routine OS security updates (verified) | [37][A10] |
| Vuzix M4000 | Was "shipping". On 2026-12-04 the Vuzix product URL redirects to a page that lists only LX1 and M400, and the whole Vuzix store catalogue has no M4000 [A20]; no end-of-sale notice found, so availability is unknown | $2,499.99 MSRP `UNVERIFIED` (reseller; shi.com refused); launched 2020 at $2,499 | not published | [39][40][A14] |
| Vuzix Blade 2 | Was `CONFLICT` (Vuzix page live vs CDW "discontinued 2024-07-12"). The Vuzix product URL now redirects to a page that lists only LX1 and M400: no longer offered by Vuzix (verified 2026-12-04; not in the store catalogue either [A20]) | $1,299.99 (2022 launch; ir.vuzix.com refused, not re-read) | not published | [41][42][43][A14][A20] |
| Vuzix LX1 (warehouse) | Launched Aug 2025. In stock on vuzix.com (verified) | $2,199.99 (verified) | OS "Android 15 upgradable, SoC to 2030" (compare page) | [44][45][A10][A12] |
| RealWear Navigator 520 | Shipping. Receiving Ari OS | `CONFLICT`: $3,150 (RealWear shop) vs $2,700 MSRP (SHI); about €3,500 in a 2026 peer-reviewed table [A18]. RealWear hosts, resellers and datasheet mirrors refused in pass 2, US price not re-read | not published | [46][47][48][A18] |
| RealWear Arc 3 | Announced 2025-10-28. Shipping | $2,950 (shop); $2,462.99 (CDW); or $149/month with 12-month minimum | not published | [49][50][51] |
| RealWear Navigator Z1 (intrinsically safe) | Shipping | $6,250 (1 yr support); $6,850 (2 yr) | not published | [52][53] |
| DigiLens ARGO | Sold through sales contact only. The company has about 44 staff `UNVERIFIED` | Price not published | not published | [54][55][56] |
| Lenovo ThinkReality A3 | Discontinued (CDW 2023-10-12). Lenovo XR business unit shut down | n/a | Support pages remain | [57][58] |
| Meta Aria Gen 2 (research, no display) | Allocated to approved academic and corporate applicants. Broad rollout targeted Q2 2026; completion not confirmed | Not sold; price not published | n/a | [59][60] |
| Lynx R2 (open sensors) | Reported as never launched `UNVERIFIED`. Search extracts report the company entered liquidation before launch (VRARWiki: Nanterre court, 2026-03-04); roadtovr.com, uploadvr.com and lynx-r.com refused, not re-read | Never published | n/a | [61][62] |
| ThirdEye X2 MR | Status in 2026 unknown | $1,950 at launch; $2,450 at a reseller `UNVERIFIED` (all source hosts refused; search extracts agree) | n/a | [63] |

### F2. Optics, display, luminance and dimming

| Device | Optics | FOV | Resolution | Luminance | Transmittance / dimming | Src |
|---|---|---|---|---|---|---|
| Magic Leap 2 | Binocular OST waveguide, LCoS | 70° diag; 44° H × 53° V (two peer-reviewed spec tables [A16][A15], pass 2; corrected from 44.6° × 53.6°, an unread aggregator value) | 1440×1760 per eye (verified in two peer-reviewed spec tables [A6][A7]) at 120 Hz (about 33 ppd, derived from 1440 / 44; was 32) | 2,000 nits `UNVERIFIED` (secondary sources; not in [A6][A7]) | Global and segmented dimming. `CONFLICT`: range 0.3–20% (spec sheet) vs 22% down to 0.3% (2022 SPIE talk) | [64][65][66][67][132][A6][A7] |
| HoloLens 2 | Binocular OST waveguide, MEMS laser scan; "2k 3:2 light engines" | 52° diag; 43° H × 29° V (peer-reviewed spec table [A5]; Microsoft's hardware page publishes no display FOV; was `UNVERIFIED` press) | not published | `CONFLICT`: 16–538 nits measured at centre, Microsoft claim about 500 [68]; vs 2,366 cd/m² max in a medical display study [69] (neither host reachable at verification) | `CONFLICT`: blocks about 60%, so T ≈ 0.40 [68]; "40% transmissivity" in [A5]; vs attenuation k = 0.286 [70] (par.nsf.gov refused). No active dimming | [9][68][69][70][A5] |
| Snap Spectacles 5 | Binocular OST waveguide, LCoS | 46° diag | 37 ppd | not published | Auto-tint for indoor and outdoor use | [16][17] |
| Snap Specs 2026 | Binocular OST waveguide, LCoS | 51° | not published | not published | Electrochromic, clear to tinted in 10 s | [18][71] |
| XREAL AURA | Binocular OST, Sony micro-OLED (combiner type not retrieved) | 70° | 1920×1200 per eye at 120 Hz (about 32 ppd, approx. derived) | 1,050 nits | Electrochromic dimming; number of levels not published | [21][22] |
| DigiLens ARGO | Binocular holographic waveguide | `CONFLICT`: 30° landscape [72] / 50° [73] / about 52° diag (executive quote) [74] | 1280×720 vs "HD" `UNVERIFIED` | 2,500 nits `UNVERIFIED` | not published | [54][72][73][74][75] |
| Vuzix M4000 | Monocular OST waveguide, DLP | 28° diag | 854×480 (about 35 ppd, derived) | >1,000 nits (Vuzix product sheet v6, 2025; corrected from `CONFLICT` 5,000 vs >1,000) | not published; see-through contrast >500:1 | [39][76][A9] |
| Vuzix M400 | Monocular occluding OLED | 16.8° diag | nHD (product sheet) | >2,000 nits (product sheet) | Occluding (not see-through) | [37][A8][A10] |
| RealWear Navigator 520 | Monocular occluding boom display | `CONFLICT`: 24° (RealWear) vs 20° (some resellers) | 1280×720 (about 61 ppd, derived) | not published | Not see-through | [46][48] |
| RealWear Arc 3 | Monocular see-through micro-OLED, 95% DCI-P3 | 22° | 1920×1080 (about 100 ppd, derived) | Vendor says "outdoor visible"; nits not published | not published | [49][50] |
| RealWear Navigator Z1 | Monocular LCoS, not see-through | 24° | 1280×720 | not published | Not see-through | [53] |
| Galaxy XR (VST) | Micro-OLED with pancake lens | 109° H × 100° V | 3552×3840 per eye | n/a | Opaque | [24][77][134] |
| Vision Pro M5 (VST) | Micro-OLED, 7.5 µm pixel pitch | not published | 23 M pixels total; up to 120 Hz | n/a | Opaque | [27][78] |
| Quest 3 (VST) | LCD with pancake lens | 110° H × 96° V | 2064×2208 per eye; passthrough 18 ppd | n/a | Opaque | [79] |

**Daylight contrast check (derived; `ASSUMED` sunlit ramp background of 10,000 cd/m²).** Contrast = 1 + L_display / (T × L_bg). Magic Leap 2 at T = 0.003: 1 + 2000/30 ≈ 68:1. Magic Leap 2 at T = 0.20: about 2:1. HoloLens 2 (500 nits, T ≈ 0.4): about 1.1:1, effectively invisible. The ramp case therefore needs active dimming to ≤ about 5% transmittance, or about 5,000 nits at the eye.

### F3. Sensing, eye tracking and raw camera access (the proactive-AI requirement)

| Device | Eye tracking | Head tracking / depth | World camera | Raw sensor access for enterprise apps | Src |
|---|---|---|---|---|---|
| Magic Leap 2 | 4 IR eye cameras, about 60 Hz gaze ray. Accuracy best within about 15° of neutral gaze. Raw eye-camera frames available (experimental API) | 6DoF; 3 world cameras plus 1 depth camera | 12.6 MP RGB with autofocus; 4K30 or 1080p60 `UNVERIFIED` [133] | Pixel Sensor API (`XR_ML_pixel_sensor`, experimental, number 476) exposes RGB, 3 world, depth (raw and radial-metres) and 4 eye cameras with per-camera 6DoF pose. Depth and eye cameras need a "dangerous" permission (partly verified in Magic Leap's Unity SDK on GitHub: extension string `XR_ML_pixel_sensor`, four `/pixelsensor/eye/nasal|temple/left|right` paths, `EYE_CAMERA` and `DEPTH_CAMERA` permissions at level "dangerous"; developer-docs.magicleap.cloud refused, so number 476 not re-read) | [65][80][81][82] |
| HoloLens 2 | 2 IR cameras. Standard API about 30 Hz combined gaze. Extended API gives per-eye gaze at 30/60/90 fps | 4 visible-light tracking cameras, 1 MP time-of-flight depth, IMU | 8 MP stills; 1080p30 video | Research Mode (build 19041.1364+) exposes the 4 visible-light tracking cameras (640×480 at 30 fps via hl2ss), depth (AHAT 45 fps and long-throw 1–5 fps) and IMU. hl2ss streams them, the front camera and extended eye tracking (30/60/90 fps) to a PC; its README says multiple streams can run at once (the earlier "front camera and AHAT cannot run together" was recalled and is not in the README; dropped). Research Mode uses more battery and lowers device security | [9][83][84][85][86] |
| Snap Spectacles / Specs | Not published or not mentioned | 6DoF and hand tracking (2 cameras on Specs 2026) | Camera Module: streams up to 30 fps `UNVERIFIED` (developers.snap.com refused; a docs search showed frame rates per `getSupportedStreams` entry, not a fixed 30 fps); stills 3200×2400 for OCR (search extract agrees) | Lens (TypeScript) gets frames as texture or raw bytes. Camera plus internet needs a user permission prompt (experimental Lenses) | [18][87][88] |
| XREAL AURA | Not mentioned | 6DoF via 2 tracking cameras; hand tracking | Separate RGB camera with an LED privacy indicator | Third-party frame access is undocumented. An open developer question (Unreal forum) is unanswered | [22][89][90] |
| Galaxy XR (VST) | 4 eye-tracking cameras (also iris ID) | 6 tracking cameras | 2 passthrough cameras; 6.5 MP 3D capture | Google: world-facing camera through standard Camera2/CameraX with user permission | [25][91] |
| Vision Pro (VST) | Yes (built in) | Yes | Stereo main cameras, 18 mm f/2.0 | Main-camera access needs the `main-camera-access` entitlement plus an Enterprise License (business use only) and gives the stereo pair only (verified in [92][93]; before visionOS 26 only in an immersive space). Since WWDC25, UVC video and Neural Engine access need no enterprise licence (verified: https://developer.apple.com/videos/play/wwdc2025/223/ transcript) | [27][92][93] |
| Quest 3 (VST) | No | Yes | 2 RGB cameras | Passthrough Camera API via Camera2: 1280×960 or 1280×1280 (HzOS v83+). `CONFLICT` on capture latency: 20–40 ms (current docs) vs 40–60 ms (launch). developers.meta.com and uploadvr.com refused at verification; Meta's GitHub sample confirms Quest 3/3S, HzOS v74+, `horizonos.permission.HEADSET_CAMERA`, both cameras with pose, and a 1280×960 request (https://raw.githubusercontent.com/oculus-samples/Unity-PassthroughCameraApiSamples/main/README.md) | [94][95] |
| Pico 4 Ultra Enterprise (VST) | not published | 4 tracking cameras plus iToF depth | 2 × 32 MP see-through cameras | Passthrough API not found | [33] |
| Varjo XR-4 (VST) | Yes (Focal Edition uses gaze-driven autofocus) | Yes | 2 × 20 MP passthrough cameras; about 22 ms passthrough latency | Through PC SDK (not reviewed here) | [35][96] |
| RealWear 520 / Arc 3 / Z1 | No | 3DoF head tracking, no world registration (assisted reality) | 520: 48 MP, up to 1080p, 6× zoom (peer-reviewed table [A18], pass 2; was reseller only). Arc 3: 50 MP 82° plus 8 MP 120°, 4K30 | Android (AOSP 13 on Arc 3) with standard camera API | [47][49][A18] |
| Vuzix M400 / M4000 | No | No world registration | M400: 12 MP, 1080p60 (compare page) / "up to 13-megapixel stills" (sheet); M4000: up to 12.8 MP stills, 4K30 video (sheet) | Android with standard camera API | [37][39][A8][A9][A10] |
| Meta Aria Gen 2 | Yes (2 eye-tracking cameras) | 4 CV cameras (119°×119°, 512×512 global-shutter HDR) for on-device SLAM; 2 IMUs, barometer, magnetometer, GNSS | 12 MP RGB (Sony IMX681, 133°×99°, 4032×3024 at 24 fps) | Research SDK and datasets. No display. On-device SLAM, eye and hand tracking, and speech | [59][60]; hardware spec read on GitHub: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/device/hardware.mdx |

### F4. Compute, mass, power

| Device | Compute | RAM | Head-borne mass | Off-head mass | Runtime | Hot-swap | Src |
|---|---|---|---|---|---|---|---|
| Magic Leap 2 | AMD Zen 2 x86, up to 2.4 GHz; RDNA 2 GPU; Android 10 AOSP; OpenXR | 16 GB | 260 g ([A7][A15]; `CONFLICT`: about 248 g headset only in [A6]) | Compute pack 420 g; controller 140 g `UNVERIFIED` | 3.5 h typical (peer-reviewed spec tables [A7][A15]; was `UNVERIFIED` reseller) | No | [64][97][A7][A15] |
| HoloLens 2 | Snapdragon 850 plus custom HPU 2 | 4 GB LPDDR4x (verified) | 566 g, all-in-one (verified) | 0 | 2–3 h active (verified on Microsoft Learn) | No | [9] |
| Trimble XR10 | As HoloLens 2 | as HL2 | 790 g; 1.25 kg with hardhat and mobiWAN | 0 | as HL2 | No | [99] |
| Snap Spectacles 5 | Dual Snapdragon (unnamed) | not published | 226 g `UNVERIFIED` (gsmarena.com and Snap hosts refused) | 0 | About 45 min (verified in [A13]); USB-C power bank extends it | No | [16][17][A13] |
| Snap Specs 2026 | Dual Snapdragon (vision and Lenses) | not published | 132 g (47 mm) / 136 g (52 mm); 138 g measured | Case gives about 20 h total | `CONFLICT`: 4 h mixed claimed vs about 1 h measured (about 2%/min) | No | [18][19][20] |
| XREAL AURA | Snapdragon "Reality Elite" puck `UNVERIFIED` name | 12 or 16 GB | About 95 g | Puck 265 g `UNVERIFIED`; 4,455 mAh | `CONFLICT`: 4–5 h vs not published | No | [21][22][23] |
| DigiLens ARGO | Snapdragon XR2 | not published | not published | 0 | About 2 h; 6 Wh internal | Yes `UNVERIFIED` | [54][75] |
| Vuzix M400 | Snapdragon XR1 octa-core 2.52 GHz | 6 GB | `CONFLICT`: about 180 g in two peer-reviewed spec tables [A17][A18] (pass 2; neither says which battery or mount is included) vs <85 g (wiki, unread) vs about 99 g (reseller) | External batteries: 1,000 mAh (IP67) or 3,200 mAh Xtreme | 2–3 h with the standard battery or with video; 12+ h with an external pack ([A17][A18], pass 2). Vuzix pages and the M400 sheet give no hours | Yes (135 mAh internal bridge) | [37][38][100][A17][A18] |
| Vuzix M4000 | Snapdragon XR1; Android 11 | 6 GB | Viewer < 3.5 oz (99 g) (sheet, verified) | External battery: 1,000 mAh IP67 or 4,800 mAh power bank | 2–12 h depending on battery (sheet, verified) | Yes (135 mAh internal battery) | [39][76][A9] |
| Vuzix LX1 | Qualcomm octa-core 2.4 GHz (QCS4490 per the compare page); Android 15 | 6 GB LPDDR5 | not published | 7,000 mAh removable | 10 h (press release, not re-read: ir.vuzix.com refused); Vuzix now says "full shift" | not published | [44][45][A10][A11] |
| RealWear Navigator 520 | Snapdragon 662 | 4 GB | About 270 g (peer-reviewed table [A18], pass 2, matching the RealWear page; 274 g at CDW; was `CONFLICT`) | 0 | About 8 h mixed use ([A18], pass 2; was 6–8 h `UNVERIFIED`, review) | Yes, 2,600 mAh | [46][48][135][A18] |
| RealWear Arc 3 | Snapdragon 662; Ari OS (Android 13 AOSP) | 4 GB | 179 g (`CONFLICT`: 175 g older sheet) | Arc Base charger | 2–3 h `UNVERIFIED`; 2,000 mAh | No | [49][50][101] |
| RealWear Navigator Z1 | Qualcomm Dragonwing QCS6490 | 8 GB | 383 g | 0 | not retrieved | not retrieved | [53] |
| Galaxy XR (VST) | Snapdragon XR2+ Gen 2 | 16 GB | 545 g (with forehead cushion) | Battery 302 g | 2 h general; 2.5 h video | No | [24][77] |
| Vision Pro M5 (VST) | M5 (10-core CPU and GPU) plus R1 | 16 GB | 750–800 g | Battery (not retrieved) | 2.5 h general; 3 h video | No | [27] |
| Quest 3 (VST) | Snapdragon XR2 Gen 2 | not retrieved | 515 g | 0 | not retrieved | No | [79] |
| Pico 4 Ultra Ent. (VST) | Snapdragon XR2 Gen 2 | 12 GB | `CONFLICT`: 580 g vs 560 g | 0 | not retrieved | No | [33][34] |
| Varjo XR-4 (VST) | Tethered PC | PC | `CONFLICT`: 665 g headset plus 356 g headband vs 1,021 g | PC | Mains | n/a | [35][96][137] |
| Meta Aria Gen 2 | Meta custom co-processor | not published | About 75 g `UNVERIFIED` (meta.com refused; not in Meta's Aria hardware docs on GitHub) | 0 | 6–8 h continuous recording (verified in Meta's Aria docs source on GitHub) | No | [59] |

### F5. Ruggedness, eye protection, hazardous-location variants

| Device | IP | ANSI Z87.1 / eye PPE | Hazardous location | Operating temperature | Other certifications | Src |
|---|---|---|---|---|---|---|
| Magic Leap 2 | not published. Indoor use only; keep from liquids | Not certified. A Magic Leap regulatory document says Z87.1 testing is "ongoing"; lenses pass the 21 CFR 801.4 impact test. Pass 2 search extract (hosts refused, not read): spec sheet v6.2 (2025) still says "ongoing", and the safety guide warns "Magic Leap 2 does not provide eye protection" | No | `CONFLICT`: 10–30 °C vs 10–25 °C | First device certified to UL 8400 (AR/VR/MR equipment safety) `UNVERIFIED` (www.ul.com refused; OSHA's listing of UL 8400 itself is verified [B1]). IEC 60601 for operating-room use | [102][103][104][105] |
| HoloLens 2 | IP50, dust protected (Microsoft comparison table, verified; was "not published") | Visor meets basic impact requirements of ANSI Z87.1, CSA Z94.3 and EN 166 (verified) | Industrial Edition and Trimble XR10 only | not retrieved | — | [9][A3] |
| HoloLens 2 Industrial Ed. | IP50 (verified) | As HoloLens 2 | UL Class I Div 2, Groups A–D (verified) | not retrieved | Cleanroom `CONFLICT` inside Microsoft's own pages: ISO 14644-1 Class 5 (comparison table, store FAQ) vs "ISO Class 6 through ISO Class 8" (Learn intro). 2-year warranty and Rapid Replacement (verified) | [10][11][A3][A4] |
| Trimble XR10 | IP50 (Microsoft comparison table, verified; was "not published") | Visor: ANSI Z87.1-2015, CSA Z94.3-07, EN 166, AS/NZS 1337.1 (basic impact). Not full peripheral coverage (Trimble sources refused at verification, not re-read) | UL Class I Div 2, Groups A–D (Microsoft comparison table, verified; was "No") | 10–27 °C (not re-read) | Hardhat ANSI/ISEA Z89.1-2014 Type 1 Class E; CSA Z94.1; EN 397. Microsoft: "PPE compliant in 40+ countries/regions"; 1-year warranty via Trimble | [12][13][99][A3] |
| DigiLens ARGO | IP65 `UNVERIFIED` | Claims Z87.1 `UNVERIFIED` (pass 2: DigiLens's own tech FAQ [A23] lists "IP65, ANSI Z87.1, MIL-STD-810G" in a search extract; www.digilens.com refused, not read) | No | not published | MIL-STD-810G (tech FAQ) or 810H (brochure) `UNVERIFIED` | [75][A23] |
| Vuzix M400 / M4000 | IP67 (M400 with the 3,200 mAh battery; M4000 "Longevity Series") (verified) | Not on the glasses: no Z87.1 among the M400 certifications on the compare page. Vuzix sells M-Series safety frame kits ($29.99) that "can be fitted for safety rated prescriptions"; the Shield/Rx Z87.1 claim was not re-read | No | −20 to 45 °C for both (sheets and compare page, verified; the M400 `CONFLICT` with −20 to 50 °C is resolved) | M400: drop safe to 2 m, IEC 60601-1-2, ISO 14644-1 Class 2 cleanroom. M4000: drop safe to 1 m, IEC 60601 | [37][100][106][107][A8][A9][A10] |
| Vuzix Blade 2 (discontinued) | not retrieved | "ANSI Z87.1 safety certifications" and full UV-protection lenses (Vuzix launch blog, 2022-09-28 [A19], verified in pass 2; was `UNVERIFIED` because the product page redirects). Lens marking and certificate not seen | No | not retrieved | — | [41][A14][A19] |
| Vuzix LX1 | IP54 (corrected: was IP67 `UNVERIFIED`; Vuzix FAQ, compare page and sales sheet say IP54) | not confirmed for LX1 | No | −20 to 45 °C; freezer rated (verified) | Multiple 6 ft drops and 1,000+ 3 ft tumbles; EN 18031 cybersecurity | [44][45][A10][A11][A12] |
| RealWear Navigator 520 | IP66 | Worn with the user's own safety glasses; Z87.1 not published | No | −20 to 50 °C `UNVERIFIED` | MIL-STD-810H. Hardhat clips (MSA, Honeywell, 3M, Petzl) | [47][48][108][136] |
| RealWear Arc 3 | IP54; 1 m drop | not published | No | −20 to 45 °C | — | [49][50] |
| RealWear Navigator Z1 | IP66 | not published | ATEX Zone 1, IECEx, CSA C1/D1 | −20 to 55 °C | MIL-STD-810H | [52][53] |
| ThirdEye X2 MR | not retrieved | ANSI Z87.1 (vendor claim via press) `UNVERIFIED` (thearea.org refused; a search found no Z87.1 mention) | No | not retrieved | — | [63] |
| VST headsets (Galaxy XR, Vision Pro, Quest 3, Pico, Varjo) | not published | None claim Z87.1 | No | not retrieved | Apple: never use while operating heavy machinery or "in uncontrolled environments requiring attention to safety" | [109] |

### F6. Video-passthrough (VST) headsets at a lab bench or on an aircraft

| Factor | Evidence (number) | Consequence for bench / hangar / ramp | Src |
|---|---|---|---|
| Fail-safe | VST is opaque when power, compute or thermal fails; the user is blind until removal. An OST lens stays see-through (ML2 unpowered dimmer state: not published) | A mid-transfer pipette or torque step continues blind; not acceptable for error-intolerant work | design reasoning; [109] |
| Vendor use restrictions | Apple: not for operating machinery or uncontrolled environments; the device "won't detect all obstacles" | Hangar and ramp are uncontrolled environments | [109] |
| Eye protection | No VST headset claims Z87.1. HoloLens 2 and XR10 do; so did the discontinued Vuzix Blade 2 (vendor blog [A19], verified in pass 2); ThirdEye X2 and ARGO claims are `UNVERIFIED` | Splash and impact PPE rules are unmet | F5 |
| Mass | 515 g (Quest 3) to 750–800 g (Vision Pro); Galaxy XR 545 g plus 302 g battery; vs Specs 132 g and ML2 260 g | Neck load over hours of bench work; snag risk in a biosafety cabinet sash | [24][27][79] |
| Acuity and contrast | Natural vision significantly outperformed Vision Pro, Quest 3 and Quest Pro in acuity (logMAR) and contrast sensitivity (logCS); none reached normal acuity (logMAR ≤ 0) in either light level. Colour (TES) was significantly worse only for Quest 3 and Quest Pro (was "acuity, contrast and colour" for all devices, recalled). Quest 3 in low light and Quest Pro in both light levels reached logCS ≤ 1.0, "visual disability" (verified, [110] v2 PDF p.7; published as IEEE ISMAR 2026 pp. 777–787 [B3]). Median logMAR from the authors' data (derived [B4], 12 participants per light level): Quest 3 0.34 (about 20/44) in normal light and 0.61 (about 20/82) in low light; Vision Pro 0.30 (20/40) and 0.44 (about 20/56); naked eye −0.15. Was "Quest 3 is about 20/40" (review, roadtovr.com refused), which holds for normal light only | Reading meniscus lines, vial labels, safety-wire twist and torque stripe is degraded | [110][111][112] |
| Head-movement behaviour | N = 110 (Meta Quest 3 passthrough vs natural, block assembly): mean head rotational velocity fell from 133.30 to 33.41 deg/s (about 4×, p.7). Head rotation between fixations was 30.79° natural vs 16.08° passthrough (p.8). Verified | Slower scanning for FOD, tool control and walk-around inspections | [113] |
| Latency | Vision Pro R1: 12 ms photon-to-photon. Varjo about 22 ms. Quest app-side camera frames 20–40 ms | Display latency is acceptable; the AI pipeline sees frames 20–60 ms late | [27][35][94] |
| Hygiene | A pilot metagenomic study found viable pathogenic microbes on shared VR headsets after sanitation, most on surfaces closest to the eyes and on the internal facial interface (27 pathogenic species, 4 ESKAPE; MicrobiologyOpen 2026, doi 10.1002/mbo3.70255; verified via the PMC OAI record; the abstract does not say "foam") | Face-sealed headsets conflict with aseptic and biosafety practice | [114] |
| Enterprise program risk | Meta stopped commercial Quest sales on 2026-02-20 | Fleet management is consumer-grade only | [31] |

Verdict: VST headsets are acceptable for off-bench training, procedure authoring and the remote-expert station. They are not acceptable as the worn device at a live bench, in a biosafety cabinet, or on or under an aircraft.

### F7. Published field results (labs and aviation MRO)

| Setting | Device | Result | Evidence quality | Src |
|---|---|---|---|---|
| GE Aviation engine assembly; torque with a Wi-Fi wrench (Atlas Copco) | Glass EE plus Upskill Skylight | Mechanic efficiency +8–12% (GE / Upskill: 8–11%). The system checks the wrench value in real time before the next step. 85% agreed it "will reduce errors". No measured error rate. Not re-read: every source host refused at verification; search extracts put 8–12% in the Upskill release, 8–11% on the Atlas Copco page, and the 85% among 15 mechanics (`UNVERIFIED`) | Vendor pilot | [115][116][117] |
| MRO Holdings inspections | Vuzix M400 plus Telepresenz | Inspection turnaround −90%; 100% digital audit trail `UNVERIFIED` (telepresenz.com refused; no other copy found) | Vendor case study | [118] |
| HAECO MRO remote collaboration | Smart glasses plus other devices (Telepresenz) | Expert response time −80%; redundant inspections and revisits −70% `UNVERIFIED` (telepresenz.com refused) | Vendor case study | [119] |
| Aircraft-maintenance students, AR vs paper manual (IIUM) | not named | Completion time −54% to −71% across 3 tasks; AR group made 1 error in total `UNVERIFIED` (irep.iium.edu.my refused; a search extract names the paper: Johaidi, Abdullah, Mohd Ali 2026, J. Aeronautics, Astronautics and Aviation, but no numbers) | Small pilot | [120] |
| FAA CAMI-linked maintenance study (HCII 2022) with The Boeing Company and United Airlines (verified in the FAA REDAC slides [B2]; was "Part 121 operator plus manufacturer", recalled, which is consistent) | Head-worn MR "3D holographic model" app; headset model not named in [B2] (HoloLens `UNVERIFIED`) | "Preliminary Findings: Application of Maintenance Instructions Displayed in Augmented Reality" (Key, Ma, Towne, Choi, Hu, Franzman, Aguilar, Schroeder, Avers; LNCS VAMR 2022, pp. 221–232; title and authors verified on Crossref). Phase 1 per [B2]: AMTs with task experience, B777 main landing gear and actuating-mechanism lubrication (160+ fittings per side, about 4 h); measures were usability, ergonomics/comfort and workplace safety only; "more research is needed"; a Phase 2 traditional-vs-AR comparison with Boeing was planned for 12/2022. [B2] lists this chapter as the project's published Phase 1 evaluation (6/2022), and its contacts (Key, Avers) are authors of it (auditor). No error or time effect sizes. [122] is not this study: it is the FAA CAMI review DOT/FAA/AM-25/07 (Jan 2025), "Operational Human Factors Considerations for Head-Worn Display (HWD) Usage in Civil Aviation", a cockpit-display literature review (verified) | Preliminary | [121][122] |
| Review of aviation-maintenance AR/VR (2025) | various | Time −30% to −40%; errors −20% to −25% (pooled from other studies) | Secondary review `UNVERIFIED` (www.researchgate.net refused; a Crossref title query and a web search found no other copy or DOI) | [123] |
| Manual pipetting, Univ. Würzburg master's thesis (Lange, 2023) | HoloLens 2 vs tablet vs paper | Verified in [125]. Pilot (ARPAS v1): 30 transfers on a 96-well plate, 9 PhD students, within-subject Paper vs AR: errors 5 vs 0 in total, mean 391 s vs 345 s, no inferential statistics (Table 2.1, p.16). Main study (ARPAS v2): 48 lab professionals, 16 per group, about 30-min inter-container protocol scored by uranine fluorescence: errors AR 3, Paper 16, Tablet 2 in total (Kruskal–Wallis p < .001; Paper vs AR p = .004); mean time AR 1,620 s, Paper 1,633 s, Tablet 1,153 s (Tablet faster than both, AR vs Paper n.s., p = 0.995) (Tables 5.1–5.5, pp.63–66). AR cut errors like the tablet but saved no time | Master's thesis plus pilot | [124][125] (read via https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf) |
| LabOS AI-XR co-scientist (Stanford / Princeton, bioRxiv 2025) | Viture glasses (<85 g, 2+ h) streaming to a local GPU server or the cloud | Verified in arXiv 2510.14861v2: 5–10 s video segments at 4 frames/s to the VLM (7B–235B), structured JSON back to the glasses (p.10; p.8). End-to-end loop latency is not stated (was "feedback loop about 5–10 s", a misreading of the segment length). Novices with 1 week of training matched experts on a protein-expression procedure (`UNVERIFIED`: not in the arXiv text; scientificamerican.com refused). Deviations such as broken sterile technique flagged in a stem-cell workflow | Preprint | [126][127][128][129]; https://arxiv.org/pdf/2510.14861v2 |
| Novo Nordisk GMP manufacturing | HoloLens 2 | More than 1,000 employees in the pilot; paper processes replaced; no deviation-rate figure `UNVERIFIED` (news.microsoft.com refused) | Vendor story | [130] |
| Non-AR baseline: Well-Lit plate-pipetting assistant | 12.3-inch touchscreen, barcode scanner and small PC, about US$550–600 (was "LED light table"; Crossref abstract) | Manual 96-well filling with two-operator cross-check took ≥ 2 h per plate `UNVERIFIED` (not in the Crossref abstract; www.biorxiv.org answered 503) | Preprint | [131]; Crossref 10.1101/2021.12.17.473010 |

### F8. What a $10k custom HiFi build must beat (best off-the-shelf value per axis)

| Axis | Best off-the-shelf value | Device | Status | Src |
|---|---|---|---|---|
| FOV (OST, binocular) | 70° diag | Magic Leap 2; XREAL AURA | ML2 end of life; AURA shipping | [64][21] |
| Luminance at the eye (OST) | >1,000 nits monocular (corrected from 5,000 at verification); 2,000 nits binocular `UNVERIFIED` | Vuzix M4000; Magic Leap 2 | not listed by Vuzix (2026-12-04); end of life | [A9][A14][132] |
| Dimming | 0.3% minimum transmittance, segmented | Magic Leap 2 | end of life | [65] |
| Eye tracking | 4 cameras, 60 Hz with raw frames; 90 Hz per-eye gaze | Magic Leap 2; HoloLens 2 extended API | both end of life | [80][84] |
| Raw sensor access | All cameras including depth and eye, with pose | ML2 Pixel Sensor API; HoloLens 2 Research Mode | end of life | [81][83] |
| Head-borne mass (binocular, world-locked) | 95 g plus 265 g puck; 132 g standalone; 260 g plus 420 g pack | XREAL AURA; Snap Specs; Magic Leap 2 | shipping; shipping; end of life | [21][23][18][64] |
| Runtime | 10 h (LX1, press release; Vuzix now says "full shift"); about 8 h mixed use with hot-swap (Navigator 520, peer-reviewed table [A18]; was 6–8 h `UNVERIFIED`); 2–12 h with hot-swap (M4000 sheet); M400 2–3 h per standard battery, 12+ h with an external pack ([A17][A18]; not on Vuzix pages) | Vuzix / RealWear (monocular) | shipping | [44][48][37][A9][A17][A18] |
| Motion-to-photon latency (OST) | 13 ms | Snap Spectacles 5 | dev kit | [16] |
| Ingress protection | IP67 / IP66 | Vuzix M400 (M4000 no longer listed); RealWear 520/Z1 | shipping | [37][47][A10] |
| Eye-protection rating | ANSI Z87.1-2015 basic impact (visor) | HoloLens 2 / XR10 | end of life | [9][12] |
| Hazardous location | ATEX Zone 1 / C1D1; UL C1D2 Groups A–D (HoloLens 2 Industrial Edition and Trimble XR10) | RealWear Navigator Z1; HoloLens 2 Industrial / XR10 | shipping; end of life | [52][A3] |
| Price of the benchmark | $3,299–4,999 (ML2 launch); $3,500–4,950 (HoloLens 2 / XR10) | — | — | [3][7][10] |

### F9. Best off-the-shelf HiFi fallback (as of 2026-12-04)

1. **Bench (biosafety cabinet, plate work):** the closest technical match is Magic Leap 2. It is world-locked, offers 0.3% segmented dimming, 60 Hz eye tracking and raw access to all sensors, and has an x86 compute pack. Units must be delivered by 2026-12-31 to keep support, which ends 2027-12-31. Treat it as a development and benchmark rig, not a product base.
2. **In-production binocular OST:** XREAL AURA, $1,099–1,499, 70°, 1,050 nits, electrochromic dimming, 6DoF, Android XR. Weaknesses: tethered puck, eye tracking not published, third-party camera-frame access undocumented. Snap Specs is second: standalone, 132 g, Camera Module at 30 fps. It has about 1 h measured runtime, no eye tracking, and a closed Lens Studio runtime.
3. **Ramp and hangar (daylight, rain, drops):** no binocular OST device is both IP-rated and in clear supply. The fallback is monocular assisted reality: Vuzix M400 (IP67, hot-swap, >2,000 nits but occluding, $1,499.99) or RealWear Navigator 520 (IP66, hot-swap, about 8 h mixed use [A18]; no Z87.1 rating is listed for either (M400: not among its certifications [A10]; 520: not published), so both are worn with safety glasses or a safety frame). The see-through Vuzix M4000 (IP67, hot-swap) is only >1,000 nits per its 2025 sheet and no longer listed by Vuzix (verification, 2026-12-04). Both are head-locked with no world registration. DigiLens ARGO would fit (IP65, Z87.1, 2,500 nits, hot-swap, all `UNVERIFIED`) if a quote and delivery can be obtained.

## Implications

### LoFi (<= $1,000)
- No enterprise device in this survey fits under $1,000 new. The cheapest relevant one is the Snap Spectacles developer rental at $99/month, a 12-month commitment ($1,188), which breaks the budget and requires returning the device.
- The LabOS preprint shows a lab copilot working with sub-$1,000-class glasses: Viture, <85 g, about 2 h, 4 fps video to a local GPU. LoFi can copy this, with the owned Jetson Orin NX 16 GB or a mini PC as the "local GPU".
- Benchmarks to cite for a LoFi head-locked display come from monocular enterprise units: 16.8–28° FOV, >1,000 nits (M4000, see-through) to >2,000 nits (M400, occluding), IP67, hot-swappable external battery (Vuzix M400/M4000; the 5,000-nit M4000 figure was corrected at verification). These set the ruggedness bar a LoFi build will probably not meet.
- The GE/Upskill result (+8–12% efficiency, real-time torque-value check) came from head-locked glanceable glasses plus a connected wrench. World-locking is not required to catch torque errors when the tool reports its value.
- Monocular, occluding displays (M400, Navigator 520) keep one eye unobstructed, which reduces the risk when a display fails.

### HiFi (<= $10,000)
- Do not base HiFi on Magic Leap 2 or HoloLens 2 as a product. Both lose support by 2027-12-31, and HoloLens 2 workflow apps (Guides, Remote Assist) stop on 2026-12-31. One or two ML2 units bought before 2026-12-31 are a good benchmark rig and data-collection device: Pixel Sensor API, eye cameras, depth.
- A custom build must beat ML2 on availability and ruggedness, and match it on these targets: ≥ 50° FOV (ideally 70°); ≥ 2,000 nits with dimming down to ≤ 5% (or ~0.3% segmented); 60 Hz eye tracking with raw frames; head-borne mass ≤ 260 g; ≥ 3.5 h runtime with hot-swap; Z87.1 basic impact; IP54 or better for the ramp.
- On-prem AI: HoloLens 2 (hl2ss) and Magic Leap 2 (Pixel Sensor) can stream raw frames to the owned Jetson Orin NX or mini PCs. XREAL AURA and Vision Pro cannot without an undocumented API (AURA) or an Apple Enterprise License (Vision Pro).
- Passthrough headsets (Galaxy XR $1,799, Quest 3 $599.99, Vision Pro $3,699) should be excluded from the worn device at the bench and on aircraft. Reasons: blind on failure, no Z87.1, 515–800 g, measured acuity and contrast loss, 4× slower head rotation, hygiene of shared face-sealed facial interfaces. Use them only for training or authoring stations.
- Daylight: HoloLens-class 500 nits without dimming gives about 1.1:1 contrast against an `ASSUMED` 10,000 cd/m² background. HiFi needs active dimming or 5,000-nit-class engines; no device in this survey publishes 5,000 nits at the eye (the M4000 figure was corrected to >1,000 nits at verification).
- Memory-price inflation raised Vision Pro (+$200) and Quest 3 (+$100) prices in 2026. Budget for 10–20% component price drift on RAM-heavy compute (`ASSUMED` range).
- Intrinsic safety (fuel-tank or HAZLOC work) is available only as RealWear Navigator Z1 ($6,250, ATEX Zone 1/C1D1, monocular) or HoloLens 2 Industrial Edition and Trimble XR10 (UL C1D2, end of life; out of stock or delisted). A custom HiFi build should declare non-HAZLOC scope.

## Open questions

1. What is the Magic Leap 2 dimmer's transmittance when unpowered or crashed? Search the ML2 spec sheet v6.x or developer docs for "dimmer default state", or measure with a lux meter behind the lens at power-off.
2. Can XREAL AURA third-party apps read RGB camera frames (Camera2/CameraX), and at what resolution, fps and latency? Check developer.android.com/develop/xr for "wired XR glasses camera", or test on hardware.
3. Does XREAL AURA have eye tracking or an eye-camera API? Check the XREAL AURA spec sheet on xreal.com.
4. What are Snap Specs 2026 brightness (nits), resolution and ppd? Check the Snap developer docs or a teardown review after 2026-12-03.
5. What is the DigiLens ARGO price, delivery lead time, FOV (30° vs 50° vs 52°) and weight? Request a quote at digilens.com and the current ARGO tech spec PDF.
6. What are the exact misplacement-error counts and times in the Würzburg AR-pipetting thesis? Read the PDF tables at saschalange.github.io. *(Answered at verification: see the F7 Würzburg row.)*
7. What end-to-end latency did LabOS measure (video to cue), and which Viture model did it use? Read the bioRxiv 2025.10.16.679418 methods. *(Partly answered: arXiv 2510.14861v2 states 5–10 s segments at 4 frames/s but no end-to-end latency and no Viture model name.)*
8. What is Magic Leap 2 measured luminance and contrast in sunlight? Search Karl Guttag or SID papers for ML2 nits and a measured dimming range.
9. Is Galaxy XR still $1,799 after the 2026 memory-price increases, and does Samsung sell an enterprise SKU with camera access? Check samsung.com/us/business/xr.
10. Can Magic Leap 2 units still be ordered from authorized resellers for delivery before 2026-12-31, and at what price? Contact Knoxlabs or ChannelXR.
11. Which classification (e.g., Class I Div 1 / ATEX Zone 1) applies to equipment inside aircraft fuel tanks during maintenance? Search FAA AC 120-xx, SAE ARP or OEM fuel-tank entry procedures.
12. Has any RealWear or Vuzix aviation deployment published a measured error-rate change (not only time)? Search Aviation Week MRO, AMT magazine and the FAA A11G.HF.10 human-factors project outputs.
13. Did Meta Aria Gen 2 ship to researchers in 2026, and can a lab/aviation project qualify? Check meta.com/blog for Aria Gen 2 updates after Q2 2026.
14. Is the Vuzix Blade 2 still orderable from Vuzix in 2026? Check vuzix.com product availability or ask Vuzix sales.

## Sources

All seen 2026-12-04.

1. https://www.magicleap.com/legal/terms-of-sale
2. https://www.magicleap.care/hc/en-us/articles/42141361534093-Magic-Leap-2-Availability
3. https://www.magicleap.com/news/magic-leap-announces-pricing-and-us-general-availability-date-for-magic-leap-2
4. https://channelxr.com/products/magic-leap-2
5. https://forum.magicleap.cloud/t/magic-leap-2-no-longer-for-sale-in-japan/6888
6. https://vr.org/articles/magic-leap-193-layoffs-waveguide-supplier-pivot-2026
7. https://www.techradar.com/pro/microsoft-hololens-is-officially-dead-so-buy-one-now-while-stocks-last
8. https://www.uploadvr.com/microsoft-discontinuing-hololens-2/
9. https://learn.microsoft.com/hololens/hololens2-hardware
10. https://learn.microsoft.com/en-US/hololens/hololens2-options-industrial-edition
11. https://www.windowscentral.com/hololens-2-industrial-edition-now-available
12. https://trimble.com/en/products/building-construction-field-systems/xr10
13. https://www.microsoft.com/en-US/store/d/trimble-xr10-with-hololens-2/8smjj5mx7zt7
14. https://www.directionsonmicrosoft.com/reports/dynamics-365-retiring-guides-and-remote-assist-move-before-dec-2026/
15. https://learn.microsoft.com/en-us/dynamics365/mixed-reality/guides/overview
16. https://newsroom.snap.com/sps-2024-spectacles-snapos
17. https://www.neowin.net/news/snap-announces-the-fifth-generation-of-spectacles-with-45-minutes-battery-life/
18. https://roadtovr.com/snap-specs-2026-ar-glasses-release-date-price/
19. https://www.androidauthority.com/snap-specs-preview-hands-on-impressions-3742580/
20. https://www.socialmediatoday.com/news/snap-confirms-initial-shipments-of-specs-glasses/876378/
21. https://9to5google.com/2026/10/07/xreal-aura-with-android-xr-start-at-1279/
22. https://www.techrepublic.com/article/news-xreal-aura-android-xr-glasses-specs-price/
23. https://www.tomshardware.com/peripherals/wearable-tech/xreal-aura-review
24. https://news.samsung.com/uk/samsung-galaxy-xr-arrives-in-the-uk
25. https://www.androidcentral.com/gaming/virtual-reality/samsung-glasses
26. https://www.uctoday.com/immersive-workplace-xr-tech/samsung-galaxy-xr-review-ten-months-on/
27. https://www.apple.com/ca/apple-vision-pro/specs/
28. https://www.macrumors.com/2026/06/25/apple-vision-pro-just-got-even-more-expensive/
29. https://roadtovr.com/apple-raises-price-of-vision-pro-by-200-amid-ram-storage-shortage/
30. https://www.meta.com/blog/update-meta-quest-pricing/
31. https://www.meta.com/blog/an-update-on-meta-for-work/
32. https://www.tomshardware.com/virtual-reality/meta-raising-quest-headset-prices-due-to-ai-driven-ram-shortage-quest-3-to-cost-usd600-quest-3s-usd350-from-april-19
33. https://www.picoxr.com/global/products/pico4-ultra-enterprise/specs
34. https://www.cdw.com/product/pico-4-ultra-enterprise-12g-256g/8040180
35. https://roadtovr.com/varjo-xr-4-announcement-specs-price-release-date/
36. https://varjo.com/products/xr-4/
37. https://www.vuzix.com/products/m400-smart-glasses
38. https://www.vuzix.com/products/remote-assist-kit
39. https://www.vuzix.com/products/m4000-smart-glasses
40. https://venturebeat.com/2020/01/07/vuzix-announces-m4000-enterprise-ar-glasses-with-optical-waveguide
41. https://www.vuzix.com/products/vuzix-blade-2-smart-glasses
42. https://ir.vuzix.com/news-events/press-releases/detail/1989/vuzix-announces-general-availability-of-blade-2-smart
43. https://www.cdw.com/product/vuzix-blade-2-smart-glasses-40-gb/7254638
44. https://www.vuzix.com/en-ca/products/vuzix-lx1-smart-glasses
45. https://ir.vuzix.com/news-events/press-releases/detail/2143/vuzix-introduces-lx1-smart-glasses-designed-specifically
46. https://shop.realwear.com/pages/realwear-navigator-520-specifications
47. https://www.shi.com/product/45890740/RealWear-Navigator-520
48. https://shop.realwear.com/products/realwear-navigator-520
49. https://shop.realwear.com/products/realwear-arc-3
50. https://support.realwear.com/knowledge/arc3/specifications
51. https://www.cdw.com/product/realwear-arc-3-ar-headset/9134094
52. https://shop.realwear.com/products/realwear-navigator-z1
53. https://shop.realwear.com/pages/realwear-navigator-z1-specifications
54. https://www.digilens.com/argo/
55. https://www.businesswire.com/news/home/20230103005022/en/DigiLens-Inc.-Introduces-ARGO%E2%84%A2
56. https://www.startuphub.ai/startups/digilens
57. https://www.uctoday.com/devices-workspace-tech/lenovo-xr-business-unit-shutdown-ai-wearables/
58. https://www.cdw.com/product/lenovo-thinkreality-a3-smart-glass/7390666
59. https://www.meta.com/blog/aria-gen-2-updates/
60. https://www.meta.com/blog/project-aria-gen-2-next-generation-egocentric-research-glasses-reality-labs-ai-robotics/
61. https://vrarwiki.com/wiki/Lynx_R2
62. https://www.uploadvr.com/lynx-r2-standalone-specs-announced
63. https://vrarwiki.com/wiki/ThirdEye_X2
64. https://www.shi.com/product/45289423/Magic-Leap-2-Smart-glasses
65. https://www.tdsynnex.com/na/us/magic-leap/wp-content/uploads/sites/85/2024/05/Magic-Leap-2_Full-Technology-Specifications_190224_English_5.9.pdf
66. https://www.arcompare.com/ar-glasses/magic-leap-2/
67. https://www.roadtovr.com/magic-leap-2-details-dynamic-dimming-kevin-curtis/
68. https://kguttag.com/2020/08/01/hololens-display-evaluation-part-5-poor-intensity-control/
69. https://matdisc.unitech.ac.pg/Record/doaj-art-fd9ff2997c114fb38cd07ffc97d06466/Description
70. https://par.nsf.gov/servlets/purl/10275660
71. https://newsroom.snap.com/introducing-specs-augmented-reality-glasses
72. https://mixed-news.com/en/digilens-argo-is-a-standalone-ar-headset-with-voice-control/
73. https://www.reality-atlas.com/hardware/digilens-argo
74. https://www.xrtoday.com/?p=43558
75. https://www.arcompare.com/ar-glasses/digilens-argo/
76. https://pdf.medicalexpo.com/pdf/vuzix/vuzix-m4000/306008-272798.html
77. https://www.ifixit.com/Device/Galaxy_XR
78. https://www.apple.com/newsroom/2025/10/apple-vision-pro-upgraded-with-the-m5-chip-and-dual-knit-band/
79. https://www.meta.com/in/quest/quest-3/
80. https://developer-docs.magicleap.cloud/docs/guides/features/eye-tracking/
81. https://developer-docs.magicleap.cloud/docs/guides/openxr/experimental-extensions/XR_ML_pixel_sensor/
82. https://www.magicleap.care/hc/en-us/articles/23630055927437
83. https://learn.microsoft.com/en-us/windows/mixed-reality/research-mode
84. https://learn.microsoft.com/en-us/windows/mixed-reality/develop/unity/extended-eye-tracking-unity
85. https://github.com/jdibenes/hl2ss
86. https://arxiv.org/abs/2008.11239
87. https://developers.snap.com/spectacles/about-spectacles-features/apis/camera-module
88. https://developers.snap.com/lens-studio/api/lens-scripting/classes/Built-In.CameraModule
89. https://forums.unrealengine.com/t/accessing-the-rgb-camera-feed-from-unreal-on-android-xr-wired-glasses-xreal-aura/2849586
90. https://skarredghost.com/2026/08/27/xreal-aura-hands-on-impressions/
91. https://roadtovr.com/google-android-xr-passthrough-camera-access/
92. https://developer.apple.com/documentation/visionos/accessing-the-main-camera
93. https://developer.apple.com/documentation/visionos/building-spatial-experiences-for-business-apps-with-enterprise-apis
94. https://developers.meta.com/horizon/documentation/unity/unity-pca-overview/
95. https://www.uploadvr.com/quest-passthrough-camera-api-experimental-out-now/
96. https://www.uploadvr.com/varjo-xr-4-hands-on/
97. https://vr-compare.com/headset/magicleap2
98. https://roadtovr.com/hololens-2-specs-resolution-field-of-view-battery-life/
99. https://sti.eduscol.education.fr/sites/eduscol.education.fr.sti/files/ressources/pedagogiques/15650/15650-fichetechnique-trimblexr10-anglais.pdf
100. https://store.vuzix.com/products/m400-smart-glasses
101. https://wideum.com/realwear-arc3/
102. https://www.magicleap.care/hc/en-us/article_attachments/33734272340493
103. https://www.ul.com/news/ul-solutions-issues-first-virtual-augmented-and-mixed-reality-technology-equipment-safety
104. https://fcc.report/FCC-ID/2AM5N-ML2M2/5935609.pdf
105. https://forum.magicleap.com/news/magic-leap-2-is-the-first-ar-device-to-receive-60601-certification-for-use-in-the-operating-room
106. https://vuzix.com/en-ca/pages/compare-smart-glasses
107. https://www.vuzix.com/products/m-series-safety-frame-kit-prescription-ready
108. https://shop.realwear.com/products/hard-hat-clips-for-msa-front-brim
109. https://support.apple.com/guide/apple-vision-pro/c0c84db82a44/
110. https://arxiv.org/abs/2601.02805
111. https://www.themoonlight.io/review/the-perceptual-gap-between-video-see-through-displays-and-natural-human-vision
112. https://roadtovr.com/meta-quest-3-review-mixed-reality/
113. https://arxiv.org/pdf/2609.25002
114. https://pmc.ncbi.nlm.nih.gov/articles/PMC12933406/
115. https://www.ge.com/news/reports/smart-specs-ok-glass-fix-jet-engine
116. https://aviationweek.com/upskill-unveils-ge-aviation-smart-glasses-pilot
117. https://artillry.co/wp-content/uploads/2020/08/Upskill-GE-Aviation-Case-Study.pdf
118. https://telepresenz.com/wp-content/uploads/tp-legacy/casestudies/casestudies-aviation-tp-aviation-1.pdf
119. https://telepresenz.com/case-studies/haeco-aviation-mro-remote-collaboration/
120. https://irep.iium.edu.my/130940/
121. https://api.crossref.org/works/10.1007%2F978-3-031-06015-1_16
122. https://www.faa.gov/dataresearch/research/medhumanfacs/oamtechreports/operational-human-factors-considerations-head
123. https://www.researchgate.net/publication/394402997_A_Review_and_Innovation_Proposal_on_VRAR_Technologies_for_Aircraft_Maintenance_Training_and_Operations
124. https://hci.uni-wuerzburg.de/topics/20230620-mt-lange-ar-pipetting-assistance
125. https://saschalange.github.io/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf
126. https://www.biorxiv.org/content/10.1101/2025.10.16.679418v1.full
127. https://www.scientificamerican.com/article/how-labos-ai-powered-smart-goggles-could-reduce-human-error-in-science/
128. https://www.alphaxiv.org/abs/2510.14861v2
129. https://api.emergentmind.com/papers/2510.14861
130. https://news.microsoft.com/europe/features/hololens-2-helps-novo-nordisk-employees-see-work-in-new-ways/
131. https://www.biorxiv.org/content/10.1101/2021.12.17.473010v2.full
132. https://www.reality-atlas.com/hardware/magic-leap-2
133. https://vrarwiki.com/wiki/Magic_Leap_2
134. https://heise.de/-10793691
135. https://bitnamic.net/realwear-navigator-520-review/?hsLang=en
136. https://www.galaxus.ch/en/s1/product/realwear-navigator-520-ar-glasses-24935232
137. https://www.adorama.com/us1931810.html
138. https://www.elvac.eu/ipc/download/elvacipc/datasheet/HoloLens2.pdf

Sources added by verifier A (read with curl on 2026-12-04; labelled A1–A14 so they do not collide with other additions):

- [A1] https://learn.microsoft.com/en-us/hololens/hololens-release-notes (no longer manufactured as of Dec 2024; final feature release Nov 2024; security servicing through Dec 2027; UK PSTI minimum 2028-02-28)
- [A2] https://learn.microsoft.com/en-us/hololens/hololens2-purchase ("no longer being manufactured and is currently out of stock in all geographies")
- [A3] https://learn.microsoft.com/en-us/hololens/hololens2-options (edition comparison table: IP50 for all editions; UL Class I Div 2 Groups A–D for Industrial Edition and Trimble XR10; ISO 14644-1 Class 5 for Industrial Edition)
- [A4] https://www.microsoft.com/en-GB/p/hololens-2-industrial-edition/8mqn5pzp01x5 (UK store: "currently not available", out of stock; tech specs weight 566 g)
- [A5] https://pmc.ncbi.nlm.nih.gov/articles/PMC10054537/ (Zari et al., Sensors 2023, doi 10.3390/s23063040: HoloLens 2 52° diag, 43° H × 29° V, Table 1; "HoloLens 2 has 40% transmissivity")
- [A6] https://pmc.ncbi.nlm.nih.gov/articles/PMC12934502/ (Healthcare Technology Letters 2026, doi 10.1049/htl2.70037, Table 1: Magic Leap 2 1440×1760 per eye, ~70° diag, ~248 g headset only, citing Magic Leap technical specifications)
- [A7] https://pmc.ncbi.nlm.nih.gov/articles/PMC13766375/ (Sensors 2026, doi 10.3390/s26216966, Table 1 and Discussion: Magic Leap 2 1440×1760 per eye, 70° diag, 260 g; Table 1 also gives ML2 battery life 3.5 h typical and launch prices $3,299 (ML2) and $3,500 (HoloLens 2), read at audit)
- [A8] https://vuzix-website.s3.amazonaws.com/files/Content/product-sheets/Vuzix-M400-Smart-Glasses.pdf (M400 product sheet)
- [A9] https://vuzix-website.s3.amazonaws.com/files/Content/product-sheets/Vuzix-M4000-Smart-Glasses.pdf (M4000 product sheet v6, created 2025-05-05)
- [A10] https://www.vuzix.com/pages/compare-smart-glasses (LX1 vs M400 comparison, with prices)
- [A11] https://vuzix-website.s3.us-east-1.amazonaws.com/files/assets/sales-sheets/Vuzix-LX1-Smart-Glasses.pdf (LX1 sales sheet v2.8 11/26)
- [A12] https://www.vuzix.com/products/vuzix-lx1-smart-glasses (LX1 store page and FAQ)
- [A13] https://arxiv.org/html/2611.23534v1 (smart-glasses survey, Sec. 4.1: Snap Spectacles battery life 45 min)
- [A14] https://www.vuzix.com/pages/smart-glasses (lists only LX1 and M400; the M4000 and Blade 2 product URLs redirect here)

Sources added by verifier B, pass 2 (read with curl on 2026-12-04; labelled B1–B4):

- [B1] https://www.federalregister.gov/api/v1/documents/2024-00623.json (OSHA, 89 FR 2647, 2024-01-16: UL LLC NRTL expansion effective 2024-01-16; its standards table adds "UL 8400 Virtual Reality, Augmented Reality and Mixed Reality Technology Equipment" to the NRTL list of appropriate test standards; proposal 88 FR 73874, document 2023-23734. The HTML pages redirect to a bot check; the API JSON and its term-search excerpts were read)
- [B2] https://www.faa.gov/about/office_org/headquarters_offices/ang/redac/redac-as-202208-A11G.HF.10.pdf (FAA REDAC slides, Aug 2022, project A11G.HF.10; reached from https://www.faa.gov/media/85021: "AR Instructions Phase 1" with Boeing and United Airlines, B777 MLG lubrication, usability, comfort and safety measures)
- [B3] https://api.crossref.org/works/10.1109/ISMAR70079.2026.00088 ([110] as published: IEEE ISMAR 2026, pp. 777–787, Wang, Ping, Xu, Li, Liang)
- [B4] https://raw.githubusercontent.com/Chaosikaros/VST-Visual-Perception-Benchmark/main/Dataset/summary.csv (the authors' per-participant logMAR, logCS and TES for [110]; 24 participants × 4 viewing conditions; medians computed here)

Sources added by verifier A, pass 2 (read with curl on 2026-12-04 unless marked; PMC full texts via the PMC OAI API, bibliographic data via api.crossref.org; labelled A15–A23):

- [A15] https://pmc.ncbi.nlm.nih.gov/articles/PMC9611914/ (Palumbo, "Microsoft HoloLens 2 in Medical and Healthcare Context", Sensors 2022, doi 10.3390/s22207709, Table 2: Magic Leap 2 44 × 53° FOV, 260 g, 3.5 h continuous / 7 h sleep, $3,299; HoloLens 2 43 × 29°, 566 g, $3,500)
- [A16] https://pmc.ncbi.nlm.nih.gov/articles/PMC10088349/ ("Extended reality for biomedicine", Nature Reviews Methods Primers 2023, doi 10.1038/s43586-023-00208-z, Table 1: Magic Leap 2 visible FOV 44 / 53 / 70° H/V/diag)
- [A17] https://pmc.ncbi.nlm.nih.gov/articles/PMC12701215/ ("Smart Glasses in Dentistry", Biomedical Engineering and Computational Biology 2025, doi 10.1177/11795972251404258, Table 1: Vuzix M400 about 180–182 g, about 2–3 h internal and 12+ h with an external pack, 16.8°, IP67)
- [A18] https://pmc.ncbi.nlm.nih.gov/articles/PMC13262107/ (Kingma et al., Scand J Trauma Resusc Emerg Med 2026, doi 10.1186/s13049-026-01612-6, Table 1: RealWear Navigator 520 48 MP, about 8 h mixed use, about 270 g, about €3,500; Vuzix M400 12.8 MP, 2–3 h with video, about 180 g, about €2,100)
- [A19] https://www.vuzix.com/blogs/vuzix-blog/vuzix-blade-2-now-available-here-s-what-you-need-to-know (Vuzix blog, 2022-09-28: Blade 2 "full UV protection lenses, plus ANSI Z87.1 safety certifications")
- [A20] https://www.vuzix.com/products.json (Vuzix store catalogue, 2026-12-04: the only smart glasses are LX1 $2,199.99 and M400 $1,499.99 (Xtreme and Extended Wear kits, in stock); no M4000 or Blade 2 unit)
- [A21] https://pmc.ncbi.nlm.nih.gov/articles/PMC12451013/ (Light: Science & Applications 2025, doi 10.1038/s41377-025-02027-1, Table 3: Quest 3 2064 × 2208, 515 g; HoloLens 2 transparency about 30%, 566 g)
- [A22] https://pmc.ncbi.nlm.nih.gov/articles/PMC13202509/ (Harari et al., JMIR XR and Spatial Computing 2025, doi 10.2196/66222, Table 2: HoloLens 2 US $3,500; Vuzix M400 US $1,799 at the time)
- [A23] https://www.digilens.com/wp-content/uploads/2024/08/DL-ARGO-Tech-FAQ-v2.pdf (DigiLens ARGO tech FAQ; located by a search, NOT read: www.digilens.com refused by the proxy)

## Verification log (verifier B, 2026-12-04)

Scope: the second half of `data/enterprise-ar-headsets.yaml` (from `lynx-r2` to `ul-8400`, plus a notes-only addition to `meta-aria-gen-2`) and the findings rows with no record of their own (F7 rows, F6 rows backed by statistic records). Read with curl: learn.microsoft.com, developer.apple.com (doc JSON and WWDC transcript), arxiv.org, PMC OAI, api.crossref.org, www.faa.gov, raw.githubusercontent.com. Refused by the proxy (values kept `UNVERIFIED` or left as tagged, with the reason in `src`): developers.meta.com, developers.snap.com, developer-docs.magicleap.cloud, www.ul.com, irep.iium.edu.my, telepresenz.com, www.ge.com, aviationweek.com, atlascopco.com, roadtovr.com, uploadvr.com, vrarwiki.com, thearea.org, www.researchgate.net, news.microsoft.com, www.scientificamerican.com, meta.com; www.biorxiv.org answered 429/503. 9 web searches were used, only to locate pages; no value was upgraded from a search extract.

- **Confirmed:** Dynamics 365 Guides / Remote Assist end of support 2026-12-31 and last purchase or renewal 2025-11-01 (Microsoft Lifecycle page, now the record's src). HoloLens 2 Research Mode build 19041.1364, sensors, battery and security warning (Microsoft Learn; hl2ss README). visionOS main-camera entitlement, licence, business-only use, stereo pair; WWDC25 UVC and Neural Engine without a licence. Passthrough rigidity: N = 110, 133.30 → 33.41 deg/s (ratio 0.25), 30.79° (arXiv 2609.25002 pp.1, 7, 8; device Quest 3). Perceptual cost: Quest 3 low-light logCS in the visual-disability range (was `UNVERIFIED`, now read on p.8 of arXiv 2601.02805v2). LabOS 4 frames/s, < 85 g, 2+ h (arXiv 2510.14861v2 p.10; `video_fps_to_server` tag dropped). Aria Gen 2 runtime 6–8 h. VR-HMD microbial study bibliographic data. Würzburg 30-transfer task (pilot).
- **Corrected:** `labos-ai-xr-copilot.feedback_loop_s` 7.5 s removed and replaced by `video_segment_s` [5, 10]: the 5–10 s is the length of the video segments sent to the server, and the paper states no loop latency. Würzburg: the "beat paper on speed" claim was wrong (AR vs paper time p = 0.995); error counts added (AR 3, Paper 16, Tablet 2 of 48 professionals; pilot 0 vs 5). Perceptual cost: colour was significantly worse only for Quest 3 and Quest Pro, not all VST devices. hl2ss: "front camera and AHAT cannot run together" is not in the README (dropped). F7 HCII row: [122] is an FAA cockpit HWD review, not the maintenance study. Well-Lit: a touchscreen, barcode scanner and PC device (~US$550–600), not an "LED light table".
- **Downgraded:** `snap-spectacles-camera-module.camera_fps` (30) now `UNVERIFIED`: host refused, and the docs search showed per-stream frame rates rather than a fixed 30 fps.
- **Not found / unreachable (kept `UNVERIFIED`, reason in src):** ThirdEye X2 (FOV, mass with conflicting extracts, Z87.1), Telepresenz MRO Holdings figures, IIUM figures, GE/Upskill figures (left as tagged), Meta PCA resolution and latency (left as tagged), Magic Leap eye-tracking 60 Hz and extension number 476 (left as tagged), Snap still resolution (left as tagged), Lynx R2 status, UL 8400 first certification.

### Values cited elsewhere that changed

No design, requirement or `assistant/sim/model.yaml` cites a value changed here. Other research notes repeat the LabOS "feedback loop about 5–10 s": `research/procedural-error-detection-ai.md` (F3 LabOS row and the L3 row "LabOS loop 5–10 s") and `research/software-platforms.md` (LabOS row). It should read "5–10 s video segments at 4 frames/s; loop latency not stated". `research/wetlab-domain.md` already carries the correction. No file cites `labos-ai-xr-copilot.feedback_loop_s` by spec key.

## Verification log (verifier B, pass 2, 2026-12-04)

Scope: the second half of `data/enterprise-ar-headsets.yaml` (`lenovo-thinkreality-a3` to `ul-8400`) and the F1, F6 and F7 rows with no record of their own. 7 web searches, used only to locate pages; nothing was upgraded from a search extract. Read with curl: www.federalregister.gov (API JSON only; document pages redirect to a bot check), www.faa.gov, api.crossref.org, arxiv.org, raw.githubusercontent.com, learn.microsoft.com, developer.apple.com.

- **Confirmed:** OSHA added UL 8400 (VR/AR/MR equipment) to UL's NRTL scope and to the NRTL list of appropriate test standards, effective 2024-01-16 [B1] (was a search extract). Dynamics 365 Guides / Remote Assist end of support 2026-12-31 and last purchase or renewal 2025-11-01 (Lifecycle page re-read; updated 2026-07-15; no extension). WWDC25 session 223: UVC video and Neural Engine "without an enterprise license or an entitlement" (transcript re-read; the earlier audit had not). The HCII 2022 study partners are Boeing and United Airlines [B2].
- **Corrected or added:** F6 acuity: "Quest 3 about 20/40" (review) is true only in normal light; the authors' data give median logMAR 0.34 normal and 0.61 low light for Quest 3 [B4] (derived). [110] is now published at IEEE ISMAR 2026 [B3]. F7 HCII row: task, participants and measures added from [B2]; the headset model is not named there.
- **Downgraded:** `meta-aria-gen-2.mass_g` (75 g) to `UNVERIFIED`: meta.com refused, not in Meta's GitHub hardware docs.
- **Not reachable (kept `UNVERIFIED` or as tagged, reason added):** Lenovo A3 discontinued status (cdw.com, uctoday.com, Lenovo hosts); Magic Leap layoffs (vr.org, roadtovr.com, uctoday.com, floridajobs.org); ThirdEye X2 FOV, mass and Z87.1 (no spec sheet found; all hosts refused); Meta Passthrough Camera API latency (developers.meta.com); Snap Camera Module fps (developers.snap.com); IIUM figures (irep.iium.edu.my; not on Crossref); 2025 aviation AR/VR review (no DOI found); GE/Upskill, Telepresenz, HAECO, Novo Nordisk, LabOS "1 week" and Well-Lit ≥ 2 h (www.biorxiv.org now serves a Cloudflare challenge); UL 8400 first certification of Magic Leap 2 (www.ul.com).
- **Values cited elsewhere:** no design param, BOM row, requirement or simulator constant cites a record changed in this pass.

## Verification log (verifier A, pass 2, 2026-12-04)

Scope: the first half of `data/enterprise-ar-headsets.yaml` (`magicleap-ml2` to `digilens-argo`) and the matching F1–F6, F8 and F9 text, with priority on what a buyer acts on this month. No file in `designs/*/params.yaml`, `designs/*/bom.csv`, `requirements/requirements.yaml` or `assistant/sim/model.yaml` cites this note or its records (grep). Read with curl: learn.microsoft.com, www.vuzix.com (pages, Shopify product JSON, full catalogue `products.json`, blog), PMC full texts through the OAI API (searched with eutils), api.crossref.org, arxiv.org. 8 web searches, used only to locate pages; nothing was upgraded from a search extract. Sources added: [A15]–[A23].

- **Confirmed:** HoloLens 2 no longer manufactured (Dec 2024), out of stock in all geographies, security servicing through December 2027, PSTI 2028-02-28 (release notes re-read, page dated 2026-11-10); HoloLens 2 $3,500 launch list price (now cited to [A15], with [A7][A22]); Magic Leap 2 mass 260 g and 3.5 h ([A15] adds a second table); Vuzix M400 $1,499.99 for both kits, in stock, support to 2028-12-31 on Android 13 (re-read); Vuzix Blade 2 ANSI Z87.1 (vendor blog [A19]; was `UNVERIFIED`); RealWear Navigator 520 48 MP camera and about 270 g ([A18]; the mass `CONFLICT` with a 274 g reseller figure is resolved); Quest 3 2064 × 2208 and 515 g ([A21]).
- **Corrected:** Magic Leap 2 FOV 44.6° × 53.6° (aggregator, unread) → 44° × 53° H × V ([A16][A15]); ppd 32 → 33 (derived); Navigator 520 runtime 7 h (midpoint of an unread review) → about 8 h mixed use ([A18]); Vuzix M400 mass 85 g (wiki, unread) → about 180 g, still `CONFLICT` because neither table says what is included ([A17][A18]); M400 runtime 12 h is now cited as a best case with an external pack (2–3 h per standard battery).
- **Availability:** Magic Leap 2 stays `discontinued` (support page "no longer for sale", search extract); HoloLens 2 and Industrial Edition `discontinued` (Microsoft Learn); Blade 2 `discontinued`; M4000 stays `unknown` (not in the Vuzix catalogue [A20], but no end-of-sale notice); Trimble XR10 stays `unknown` (no Trimble notice found; its HoloLens 2 is out of stock everywhere).
- **Not reachable (kept as tagged; reason added in `src` or notes):** every Magic Leap host (curl and WebFetch), channelxr.com, knoxlabs.com, shi.com, tdsynnex.com, fcc.report, manuals.plus: the 2026-12-31 reseller deadline, 2026-03-31 direct-sales end, 2027-12-31 support end, $3,999 reseller and $4,099/$4,999 launch prices, Z87.1 "ongoing", luminance, dimming, eye tracking, temperature. Search extracts agree with every recorded date and launch price, show undated CDW listings at $4,282–4,293, and quote the 2025 spec sheet v6.2 (Z87.1 testing "ongoing") and the safety guide ("does not provide eye protection"). All RealWear hosts, cdw.com, galaxus.ch and three datasheet mirrors: Navigator 520 IP66, −20 to 50 °C, US price, FOV; Arc 3; Z1. www.digilens.com: ARGO IP65, Z87.1, MIL-STD-810G and 30° appear in its own tech FAQ [A23] (search extract only). trimble.com, Snap, Samsung, Apple, Meta, PICO and Varjo hosts: their values were not re-read.

### Values cited elsewhere that changed (verifier A, pass 2)

No design param, BOM row, requirement or simulator constant cites a value changed here, so there is no design citation mismatch. `designs/hifi/design.md` line 110 (ML2 $3,999 reseller, resellers until 2026-12-31, support to 2027-12-31, z87 false) matches the records, but its date and price facts still rest on Magic Leap and reseller pages this sandbox cannot read; line 111 still says "Production ended Oct 2024" (Microsoft Learn: no longer manufactured as of December 2024).

## Verification log (verifier A, 2026-12-04)

Scope: the first half of `data/enterprise-ar-headsets.yaml` (`magicleap-ml2` to `digilens-argo`) and the matching F1–F5, F8, F9, Summary and Implications text. No file in `designs/*/params.yaml`, `designs/*/bom.csv`, `requirements/requirements.yaml` or `assistant/sim/model.yaml` cites this note or its records. Read with curl: learn.microsoft.com, www.microsoft.com (UK store), www.vuzix.com and its S3 product sheets, developer.apple.com (documentation JSON), pmc.ncbi.nlm.nih.gov (OAI), arxiv.org, raw.githubusercontent.com (Khronos `xr.xml`), api.crossref.org. 5 web searches, used only to locate pages. Sources added: [A1]–[A14] in the Sources list.

- **Confirmed:** HoloLens 2 mass 566 g, 8 MP / 1080p30 camera, 2–3 h runtime, Z87.1/CSA Z94.3/EN 166 basic impact, 90 fps extended eye tracking (30 Hz standard), servicing through December 2027 (Microsoft Learn); HoloLens 2 FOV 52° diag (43° × 29°) and 40% transmissivity (peer-reviewed table [A5]; Microsoft publishes no display FOV); Industrial Edition UL C1D2 Groups A–D, 2-year warranty, out of stock, mass 566 g (was `ASSUMED`); Magic Leap 2 1440×1760 per eye and 70° diag (two peer-reviewed spec tables [A6][A7]); Snap Spectacles 5 about 45 min (survey [A13]); visionOS main-camera access (entitlement plus licence, business use only, stereo pair); Vuzix M400 16.8°, >2,000 nits, 6 GB, IP67, hot-swap, no Z87.1; Vuzix M4000 28°, 854×480, see-through, 12.8 MP, <3.5 oz, 2–12 h, IP67 (all from the 2025 sheet, were `UNVERIFIED` wiki values); LX1 $2,199.99 and −20 to 45 °C. The Khronos registry reserves OpenXR extension number 476 for Magic Leap as a disabled placeholder (`XR_ML_extension_476`), consistent with an experimental `XR_ML_pixel_sensor`.
- **Corrected:** Vuzix M4000 luminance 5,000 → >1,000 nits (2025 product sheet; this changes the Summary, F8, F9 and Implications); M4000 availability shipping → unknown (product URL redirects to a page listing only LX1 and M400); Vuzix M400 price $1,699.99 → $1,499.99 (vuzix.com; the Remote Assist kit page is 404), support through 2028-12-31 on Android 13 added; M400 camera 12.8 MP (reseller) → 12 MP (compare page; sheet says "up to 13 MP", tagged `CONFLICT`); M400 operating temperature `CONFLICT` resolved to −20 to 45 °C; Vuzix LX1 IP67 → IP54, "4K camera" → 12 MP / 1080p60; Vuzix Blade 2 availability unknown → discontinued (Vuzix URL redirects); HoloLens 2 "production ended Oct 2024, sold while stock lasts" → no longer manufactured as of December 2024 and out of stock in all geographies; HoloLens 2 RAM "not retrieved" → 4 GB; HoloLens 2, Industrial Edition and XR10 IP "not published" → IP50; Trimble XR10 hazardous location "No" → UL Class I Div 2 Groups A–D (Microsoft comparison table); XR10 support end `ASSUMED` → derived from the HoloLens 2 servicing date; Microsoft Store XR10 page now 404.
- **Downgraded to `UNVERIFIED`:** M400 runtime 12 h (no hours on any current Vuzix page or sheet); Blade 2 Z87.1 (source page gone); Spectacles 5 camera 30 fps (host refused; matches verifier B's finding on the Camera Module record).
- **Not re-read (hosts refused by the proxy, values kept with the reason in src or text):** every Magic Leap host, channelxr.com, tdsynnex.com and fcc.report (ML2 dates, reseller deadline 2026-12-31, prices, luminance, dimming, transmittance, eye tracking 60 Hz, camera, pack mass, runtime, temperature, Z87.1 status); techradar.com, windowscentral.com, kguttag.com, par.nsf.gov (HoloLens 2 prices and luminance); trimble.com, fieldtech.trimble.com, eduscol.education.fr (XR10 price, mass, temperature, Z87.1); Snap, gsmarena.com, neowin.net (Spectacles price, mass, ppd, latency); Samsung, heise.de, ifixit.com, androidcentral.com (Galaxy XR); apple.com, support.apple.com, macrumors.com (Vision Pro price and specs); meta.com, picoxr.com, knoxlabs.com, cdw.com, varjo.com, roadtovr.com, adorama.com (Quest 3, Pico, Varjo); all RealWear hosts, shi.com, bitnamic.net, galaxus.ch, wideum.com (Navigator 520, Arc 3, Z1); digilens.com, arcompare.com, reality-atlas.com, mixed-news.com, skillsive.com (ARGO); ir.vuzix.com (Blade 2 price, LX1 10 h).

### Values cited elsewhere that changed (verifier A)

No design param, BOM row, requirement or simulator constant cites a value changed here. Text elsewhere that repeats a corrected value:
- `research/display-human-factors.md` line 70: "Vuzix M4000 (monocular) | 5,000 `CONFLICT` >1,000" should read >1,000 nits (2025 sheet [A9]).
- `research/INDEX.md` line 19 repeats the old Summary: "Vuzix M4000 (5,000 nits, IP67)".
- `designs/hifi/design.md` line 111: "HoloLens 2 ... Production ended Oct 2024" should read "no longer manufactured as of December 2024; out of stock in all geographies" ([A1][A2]); "updates stop 2027-12-31" and 566 g are confirmed.

## Verification log (2026-12-04)

Auditor pass over the two verifiers' reports (verifier A: `magicleap-ml2` to `digilens-argo` and F1–F5, F8, F9; verifier B: `lynx-r2` to `ul-8400` and F6–F7). The auditor re-opened every sampled source with curl and read the value, unit and product variant. Hosts read: learn.microsoft.com, www.microsoft.com (UK store, US store), www.vuzix.com (product pages, Shopify `.js` product JSON, compare page, smart-glasses listing), vuzix-website.s3 (M400, M4000 and LX1 sheets, OCR of page 2 with tesseract), pmc.ncbi.nlm.nih.gov (OAI API), arxiv.org, raw.githubusercontent.com, developer.apple.com (documentation JSON), api.crossref.org and www.faa.gov. One web search was used, and only to cross-check the Magic Leap 2 dates; it upgraded nothing.

**Counts by outcome (88 checks reported):** confirmed 35, corrected 20, unreachable 29, not found 4.

**Sample audited: 54 of the 55 confirmed or corrected checks.** The one left out is the Magic Leap Unity SDK permission table, which no other file cites. The sample favoured the values `designs/hifi/design.md` lines 110–111 cite: HoloLens 2 status, servicing end, 566 g and the Industrial Edition. Result: all 54 values were upheld. Six needed a citation or wording fix, and none needed a value reverted.

| Check (verifier outcome) | Auditor result |
|---|---|
| HoloLens 2: no longer manufactured as of December 2024, out of stock everywhere (corrected) | Upheld: release notes ("As of December 2024, HoloLens devices are no longer manufactured") and the purchase page. `designs/hifi/design.md` line 111 still says "Production ended Oct 2024" (that file is not owned here) |
| HoloLens 2 support end 2027-12-31; PSTI 2028-02-28 (confirmed) | Upheld: "monthly security servicing updates continue through December 2027" |
| HoloLens 2: 566 g, 8 MP / 1080p30, 2–3 h, 4 GB LPDDR4x, Z87.1 / CSA Z94.3 / EN 166 basic impact (confirmed and corrected) | Upheld (hardware page) |
| HoloLens 2: extended eye tracking 30/60/90 fps; Research Mode build 19041.1364, extra battery use and lower security (confirmed) | Upheld (Learn pages) |
| HoloLens 2 FOV 52° diag (43° × 29°) and 40% transmissivity, PMC10054537 (confirmed) | Upheld (OAI full text, Table 1 and Discussion; doi 10.3390/s23063040) |
| IP50 for all editions; UL C1D2 Groups A–D for Industrial, Industrial with Remote Assist and Trimble XR10 (corrected) | Upheld: the comparison table HTML was parsed cell by cell |
| Industrial Edition: 566 g, "currently not available", out of stock; cleanroom `CONFLICT` (Class 5 vs Class 6–8) (confirmed) | Upheld: the UK store's tech-spec block reads 566g, and the Learn page has both Class statements |
| XR10 support end derived from HoloLens 2 (confirmed); Microsoft Store XR10 page gone (corrected) | Upheld. Fixed wording: the page is a generic HTTP 404, "Page cannot be found", not "page no longer available" |
| Vuzix M4000: >1000 nits; 28°, 854×480 16:9, see-through; up to 12.8 MP; viewer <3.5 oz; 2–12 h; IP67 (Longevity Series); −20 to 45 °C; 35 ppd derived (corrected and confirmed) | Upheld: sheet OCR (PDF created 2025-05-05) matches every value; 854 / (28 × 16/√337) = 35.0 |
| M4000 availability unknown; Blade 2 discontinued (corrected) | Upheld: both product URLs return 301 to /pages/smart-glasses, which links only M400, LX1 and "in development" |
| Vuzix M400: $1,499.99 for the Xtreme and Extended Wear kits, both available; support to 2028-12-31 on Android 13 (corrected) | Upheld: product JSON and the "M400 Product Support Commitment" text |
| M400: 16.8°, 6 GB, IP67 with the 3,200 mAh battery, no Z87.1, 12 MP (compare page) vs up to 13 MP (sheet), >2000 nits, 135 mAh hot-swap, −20 to 45 °C (confirmed and corrected) | Upheld. Fixed residue: the M400 notes and the F4 row still said "2–12 h depending on battery" without a tag. That figure is on the M4000 sheet, not the M400's, so it is now `UNVERIFIED` |
| Vuzix LX1: IP54, $2,199.99, −20 to 45 °C, up to 12 MP / 1080p60 (corrected and confirmed) | Upheld (FAQ, product JSON, sheet OCR) |
| Magic Leap 2: 1440×1760 per eye, 70° diag, mass `CONFLICT` 260 g vs ~248 g (confirmed) | Upheld (PMC12934502 and PMC13766375 OAI). The auditor added: PMC13766375 Table 1 gives 3.5 h typical battery life, so `magicleap-ml2.runtime_h` moves from `UNVERIFIED` to a cited value, and it gives the $3,299 (ML2) and $3,500 (HoloLens 2) launch prices |
| OpenXR number 476 reserved for Magic Leap (confirmed) | Upheld: `XR_ML_extension_476`, `supported="disabled"`, in the Khronos `xr.xml` |
| Spectacles 5 runtime 45 min, arXiv 2611.23534v1 (confirmed) | Upheld: "battery life of just 45 minutes" in Sec. 4.1, Hardware Platforms (HTML section S4.SS1) |
| visionOS main-camera access: entitlement, licence, business use only, no individual enrollees, stereo pair, immersive space before visionOS 26 (confirmed) | Upheld (documentation JSON). The WWDC25 transcript was not re-read |
| Dynamics 365 Guides and Remote Assist end 2026-12-31; renewals until 2025-11-01 (confirmed) | Upheld (Lifecycle announcement) |
| hl2ss: "Multiple streams can be active at the same time"; the AHAT/front-camera claim dropped (corrected) | Upheld (README, "Known issues and limitations") |
| LabOS: 4 frames/s, 5–10 s segments, <85 g, 2+ h, Viture (confirmed and corrected) | Upheld (arXiv 2510.14861v2 p.10 and p.14). The "1 week" claim is now flagged `UNVERIFIED` inline in the record notes |
| Würzburg: 30 transfers; pilot 0 vs 5 errors, 391 vs 345 s; main study errors 3 / 16 / 2, time p = 0.995, H = 15.375 (confirmed and corrected) | Upheld. Fixed citation: section 2.5.2 is on printed p.13, not p.15. Table 2.1 is on p.16 and Tables 5.1–5.5 are on pp.63–66 |
| Perceptual cost: visual-disability logCS; colour worse only for Quest 3 and Quest Pro (confirmed and corrected) | Upheld. Fixed citation: the passage is on PDF p.7 of 2601.02805v2, not p.8 |
| Passthrough rigidity: N = 110, 133.30 → 33.41 deg/s, 30.79° vs 16.08°, Quest 3, York (confirmed) | Upheld (p.1, p.7, p.8) |
| Microbial-reservoir study: bibliographic data; abstract says "facial interface" (confirmed) | Upheld. Fixed residue: the record's first sentence and the HiFi Implications said "foam". Foam appears only in the body text, as one of several materials |
| HCII 2022 title, authors, pp.221–232 (confirmed); [122] is FAA DOT/FAA/AM-25/07, Jan 2025, an HWD literature review (corrected) | Upheld (Crossref; FAA page) |
| Aria Gen 2: 6–8 h of continuous recording (confirmed) | Upheld (`hardware.mdx` on GitHub) |
| Well-Lit: touchscreen, PC and barcode scanner, about US$550–600 (corrected) | Upheld. Fixed wording: "under the plate" is not in the Crossref abstract, which says "12.3” touch screen" |

**Hosts the verifiers wanted (all refused by the proxy; this pass re-checked and confirmed the refusal for magicleap.care, magicleap.com, developer-docs.magicleap.cloud, shi.com and ir.vuzix.com):**
- www.magicleap.care / www.magicleap.com / developer-docs.magicleap.cloud: ML2 reseller deadline 2026-12-31, support end 2027-12-31, launch prices, Z87.1 "ongoing" status, eye tracking 60 Hz, Pixel Sensor API
- www.tdsynnex.com (ML2 spec sheet v5.9 PDF): ML2 FOV H/V, 0.3–20% dimming, 16 GB RAM, luminance
- fcc.report: ML2 operating temperature (10–25 vs 10–30 °C)
- channelxr.com / www.knoxlabs.com: ML2 and Pico reseller prices and availability
- shop.realwear.com / support.realwear.com: Navigator 520, Arc 3 and Z1 prices, IP ratings, runtime, mass, HAZLOC
- www.apple.com / support.apple.com: Vision Pro price ($3,699), mass, runtime, safety warning
- www.meta.com: Quest 3 price; end of commercial SKUs and HMS (2026-02-20)
- news.samsung.com: Galaxy XR specs and price
- trimble.com / fieldtech.trimble.com: XR10 price, mass, temperature, Z87.1 datasheet
- newsroom.snap.com / developers.snap.com: Spectacles 5 FOV and latency; Camera Module frame rate (30 fps) and 3200×2400 still size
- www.digilens.com: ARGO price, FOV, IP65, Z87.1
- kguttag.com / par.nsf.gov: HoloLens 2 measured luminance and transmittance
- ir.vuzix.com: LX1 10 h runtime, Blade 2 launch price
- www.shi.com / www.cdw.com: reseller prices for M4000, Navigator 520 and Pico
- varjo.com: XR-4 price and passthrough latency
- developers.meta.com: Passthrough Camera API resolution (1280×1280 from HzOS v83) and capture latency (20–40 vs 40–60 ms)
- developer-docs.magicleap.cloud: ML2 eye tracking 60 Hz and the `XR_ML_pixel_sensor` extension number 476
- www.ul.com: UL 8400 first certification (Magic Leap 2, 2023)
- irep.iium.edu.my: IIUM AR maintenance pilot task time (−54% to −71%) and error counts
- telepresenz.com: MRO Holdings −90% turnaround and 100% auditability; HAECO −80% / −70%
- www.ge.com, aviationweek.com, atlascopco.com: GE/Upskill efficiency 8–12% vs 8–11%, and 85% of 15 mechanics
- www.biorxiv.org (429/503): Well-Lit ≥ 2 h per plate baseline; LabOS bioRxiv methods
- www.scientificamerican.com: LabOS novices matched experts after 1 week
- roadtovr.com / uploadvr.com: Lynx R2 FOV and liquidation; Quest 3 20/40 acuity
- vrarwiki.com, thearea.org, thirdeyegen.com: ThirdEye X2 FOV, mass, Z87.1
- meta.com: Aria Gen 2 mass (75 g) and rollout status
- news.microsoft.com: Novo Nordisk HoloLens 2 pilot; www.researchgate.net: 2025 aviation AR/VR review

**Still `UNVERIFIED`, or still resting on an unread source:**
- **Magic Leap 2:** the dates and the $3,999 reseller price that `designs/hifi/design.md` line 110 cites (2026-03-31, 2026-12-31, 2027-12-31). One search extract agrees with all three dates but upgrades nothing. Also luminance 2,000 nits, transmittance and dimming range, eye tracking 60 Hz, camera, FOV H/V, pack mass, operating temperature, Z87.1 status, and extension number 476.
- **HoloLens 2:** luminance (`CONFLICT`). The prices $3,500 and $4,950 rest on an unread price_src; the $3,500 launch price is corroborated by [A7].
- **Trimble XR10:** price, mass, temperature, Z87.1 datasheet.
- **Vuzix:** M4000 price; M400 mass (`CONFLICT`) and runtime; LX1 10 h; Blade 2 Z87.1 and price.
- **Spectacles 5:** price, ppd, mass, latency, Camera Module 30 fps.
- **Other headsets:** every Galaxy XR, Vision Pro, Quest 3, Pico, Varjo, RealWear, DigiLens, ThirdEye and Lynx value tagged `UNVERIFIED` or `CONFLICT`. Also the Meta Passthrough Camera API resolution and latency.
- **Studies and other claims:** the GE/Upskill, Telepresenz/HAECO, IIUM, Novo Nordisk and 2025-review figures; the LabOS "1 week" claim; the Well-Lit ≥ 2 h baseline; the UL 8400 first certification; the Aria Gen 2 mass.

**Values cited elsewhere:**
- `designs/hifi/design.md` line 111: "Production ended Oct 2024" should read "no longer manufactured as of December 2024" (owner: HiFi designer).
- `research/display-human-factors.md` line 70 and `research/INDEX.md` line 19 still give the M4000 5,000-nit figure.
- No data-record citation (`src: data/enterprise-ar-headsets.yaml#...`) uses a key changed in this pass.

## Verification log (2026-12-04)

Auditor pass 2, over verifier A pass 2 (`magicleap-ml2` to `digilens-argo`, F1–F6, F8, F9) and verifier B pass 2 (`lenovo-thinkreality-a3` to `ul-8400`, F1, F6, F7). The auditor re-opened every sampled source with curl and checked the value, unit and product variant. Hosts read: pmc.ncbi.nlm.nih.gov (OAI API: PMC9611914, PMC10088349, PMC12934502, PMC13766375, PMC13202509, PMC12451013, PMC12701215, PMC13262107), learn.microsoft.com (HoloLens release notes, purchase, hardware and options pages; Lifecycle announcement), www.vuzix.com (M400 product JSON and page, compare page, Blade 2 blog, `products.json?limit=250`), www.federalregister.gov (API JSON and term search; the full-text page redirects to unblock.federalregister.gov, which the proxy refuses), api.crossref.org, arxiv.org (abs page and v2 PDF), raw.githubusercontent.com (VST benchmark `summary.csv` and README), www.faa.gov (REDAC A11G.HF.10 PDF) and developer.apple.com (WWDC25 session 223 transcript). No web searches were used.

**Counts by outcome (58 checks reported in pass 2):** confirmed 21, corrected 6, unreachable 24, not found 7. One "unreachable" check is a downgrade: `meta-aria-gen-2.mass_g` (75 g) moved from no tag to `UNVERIFIED`.

**Sample audited: all 27 confirmed or corrected checks.** Priority went to the values `designs/hifi/design.md` lines 110–111 cite (HoloLens 2 status, servicing end, $3,500, 566 g). No `designs/*/params.yaml`, `designs/*/bom.csv`, `requirements/` file or `assistant/sim/model.yaml` cites this data file (grep). Result: all 27 upheld, none reverted. Four wording fixes and two cautions follow the table.

| Check (verifier outcome) | Auditor result |
|---|---|
| ML2 launch price $3,299 Base (confirmed) | Upheld: PMC9611914 Table 2 "Price … $3299" (ML2 column, status "Upcoming"); PMC13766375 Table 1 "Price (Launch) $3299" |
| ML2 `fov_h_deg` 44.6 → 44 and `fov_v_deg` 53.6 → 53 (corrected) | Upheld: PMC10088349 Table 1 "Magic Leap 2 … 44 / 53 / 70" (horizontal / vertical / diagonal); PMC9611914 Table 2 "44 × 53°". Caution: the same PMC10088349 table gives HoloLens 2 as 43 / 39 / 52, where 39 is inconsistent with 52° diagonal and with 43 × 29 in [A5][A15]. The ML2 value rests on two tables agreeing, not on this table alone |
| ML2 `ppd` 32 → 33 (corrected, derived) | Upheld: 1440 px (PMC12934502 Table 1, 1440 × 1760 per eye) / 44° = 32.7 |
| ML2 mass 260 g, second source (confirmed; `CONFLICT` kept) | Upheld: PMC9611914 Table 2 "260 g"; PMC12934502 still gives "∼248 g (headset only)" |
| ML2 runtime 3.5 h (confirmed) | Upheld: PMC9611914 Table 2 "3.5-h continuous use 7-h sleep mode"; PMC13766375 Table 1 "3.5 h typical use (7 h in sleep mode)" |
| HoloLens 2 discontinued, servicing through December 2027, PSTI 2028-02-28 (confirmed) | Upheld: release notes (ms.date 2026-11-10): "As of December 2024, HoloLens devices are no longer manufactured", "monthly security servicing updates continue through December 2027", PSTI "February 28, 2028"; purchase page: "no longer being manufactured and is currently out of stock in all geographies" |
| HoloLens 2 $3,500, price_src moved to PMC9611914 (confirmed) | Upheld: PMC9611914 Table 2 "$3500"; PMC13766375 Table 1 "Price (Launch) … $3500"; PMC13202509 Table 2 "V2 (2019); US $3500". It is the 2019 launch list price; the device is not sold new, so no current market price exists |
| HoloLens 2 566 g, 2.5 h, Z87.1 / CSA Z94.3 / EN 166 (confirmed) | Upheld: hardware page "566 grams", "2-3 hours of active use", "conforms to the basic impact protection requirements of ANSI Z87.1, CSA Z94.3 and EN 166" |
| Industrial Edition and Trimble XR10 IP50, UL C1D2 Groups A–D (confirmed) | Upheld: options comparison table, HAZLOC row ticked for Industrial, Industrial with Remote Assist and XR10; IP50 row ticked for all six editions |
| HoloLens 2 transparency about 30% added to the transmittance `CONFLICT` (confirmed) | Upheld: PMC12451013 Table 3 "Microsoft Hololens 2 … ~30 … 566" |
| Quest 3 2064 × 2208, 515 g (confirmed) | Upheld: PMC12451013 Table 3 "Meta Quest 3 … 2064 × 2208 … 515". The table does not say "per eye"; the record's meta.com src does |
| Vuzix M400 $1,499.99 and support to 2028-12-31 (confirmed) | Upheld: product JSON, both variants (Xtreme, Extended Wear) 1499.99 and available; product page "support is planned to continue through December 31, 2028", OS stays on Android 13 |
| M400 mass 85 → 180 g, `CONFLICT` kept (corrected) | Upheld: PMC12701215 Table 1 "≈180-182 g"; PMC13262107 Table 1 "~ 180 g". Neither says what is included |
| M400 runtime 12 h, tag dropped (confirmed) | Upheld: PMC12701215 Table 1 "≈2-3 h internal; 12+ h with external pack"; PMC13262107 "2–3 h (with video), extendable with external power pack". Caution: 12 h is the external-pack best case and is not comparable with the per-battery runtimes of other records |
| M400 no Z87.1, IP67, 16.8° (confirmed) | Upheld: compare page "Field of View16.8°", "IP67 Waterproof with 3,200mAh Battery", "CertificationsIEC60601-1-2:2014 Medical Device, ISO Class 2 Cleanroom" |
| Blade 2 Z87.1 (confirmed) | Upheld: Vuzix blog dated September 28, 2022 (`dateModified` 2022-09-28; the JSON-LD `datePublished` reads 2026-07-01, a re-publish stamp): "full UV protection lenses, plus ANSI Z87.1 safety certifications". Vendor claim for a discontinued product; no certificate seen |
| Blade 2 discontinued, catalogue evidence (confirmed) | Upheld: `products.json?limit=250` lists 33 products; the only "Smart Glasses" are LX1 ($2,199.99) and M400 ($1,499.99, two variants); Blade 2 appears only as the collar power bank |
| Navigator 520 48 MP; 270 g (`CONFLICT` resolved); runtime 7 → 8 h (confirmed, confirmed, corrected) | Upheld: PMC13262107 Table 1 "48 MP; up to 1080p video; 6 × zoom", "~ 270 g", "~ 8 h (mixed use)", "~ €3,500" |
| UL 8400 added to UL's NRTL scope (confirmed) | Upheld: Federal Register API: 89 FR 2647, 2024-01-16, effective 2024-01-16, document 2024-00623; term-search excerpt "UL 8400 * Virtual Reality, Augmented Reality and Mixed Reality Technology Equipment", with the asterisk marking standards added to the NRTL list; proposal 88 FR 73874 (2023-10-27, document 2023-23734) |
| VST perceptual cost: median logMAR by light level (corrected, derived) | Upheld: recomputed from `summary.csv` (24 participants, 12 per light level): Quest 3 0.341 / 0.614, Vision Pro 0.301 / 0.444, Quest Pro 0.839 / 1.184, eyes −0.149 / −0.154 (normal / low); logCS Quest 3 1.334 / 0.148, Vision Pro 1.333 / 1.605. The light coding (1 = normal) agrees with the v2 PDF: "Vision Pro instead shows higher contrast sensitivity in the low-light group", and Quest 3 reaches logCS ≤ 1.0 only in low light |
| VST venue IEEE ISMAR 2026 (confirmed) | Upheld: Crossref 10.1109/ISMAR70079.2026.00088, same title as arXiv 2601.02805, pp. 777–787, Wang, Ping, Xu, Li, Liang, published 2026-10 |
| HCII 2022 study partners Boeing and United Airlines (confirmed) | Upheld: REDAC slide "Closer Look: AR Instructions Phase 1": "Collaborative study with colleagues at The Boeing Company and United Airlines", B777 MLG lubrication, 160+ fittings per side (~4 h), usability, comfort and safety measures. Added: the same slides list the HCII chapter title as the published Phase 1 evaluation (6/2022), and the contacts (Kylie Key, Katrina Avers) are its authors, so the link between [B2] and [121] is now shown, not assumed |
| Dynamics 365 Guides / Remote Assist end 2026-12-31 (confirmed) | Upheld: Lifecycle page (`updated_at` 2026-07-15): end of support December 31, 2026; purchase or renew until November 1, 2025; "The apps will no longer be functional" |
| WWDC25: UVC video and Neural Engine without an enterprise licence (confirmed) | Upheld: session 223 transcript: "access UVC video and Neural Engine without an enterprise license or an entitlement" |

**Wording fixes made in this audit (no value changed):**
- Summary: the Magic Leap 2 reseller and support dates now say they rest on Magic Leap pages this sandbox cannot read.
- F5 Magic Leap 2 row and the `magicleap-ml2` notes: "first device certified to UL 8400" is now marked `UNVERIFIED` (www.ul.com refused). The record `ul-8400` already said so.
- F4 Aria Gen 2 row: the 75 g mass is now `UNVERIFIED`, matching the record.
- F7 HCII row and `iium-aircraft-maintenance-ar-pilot` notes: the evidence that the REDAC slides [B2] describe the same project as [121] has been added.

**Hosts the verifiers wanted (all refused by the proxy in pass 2):**
- www.magicleap.care / www.magicleap.com: ML2 terms of sale (reseller deadline 2026-12-31), availability page (support end 2027-12-31), launch prices $4,099/$4,999, regulatory doc and spec sheet v6.2 (Z87.1 "ongoing")
- channelxr.com / www.knoxlabs.com / www.cdw.com: current ML2 reseller price and stock ($3,999 vs $4,282–4,293)
- www.tdsynnex.com: ML2 spec sheet v5.9 (dimming 0.3–20%, luminance, RAM, FOV)
- manuals.plus: ML2 safety guide mirror ("does not provide eye protection")
- fcc.report: ML2 operating temperature 10–25 vs 10–30 °C
- shop.realwear.com / support.realwear.com: Navigator 520 IP66, −20 to 50 °C, US price, FOV 24 vs 20°; Arc 3 and Navigator Z1 specs and prices
- cot.de / www.alloys.com.au / www.santec.com: RealWear Navigator 520 datasheet PDFs
- www.digilens.com: ARGO tech FAQ PDF (IP65, Z87.1, MIL-STD-810G, 30° FOV, mass)
- trimble.com / fieldtech.trimble.com: XR10 availability, price, mass, Z87.1 datasheet
- ir.vuzix.com: LX1 10 h runtime, Blade 2 launch price
- www.shi.com: Vuzix M4000 price
- www.windowscentral.com: HoloLens 2 Industrial $4,950
- www.ul.com: confirm Magic Leap 2 was the first device certified to UL 8400 (2023)
- www.meta.com or facebookresearch.github.io: Aria Gen 2 mass (75 g, or 74–76 g) and rollout status
- www.cdw.com / psref.lenovo.com: Lenovo ThinkReality A3 discontinued dates
- www.thirdeyegen.com / vrarwiki.com / thearea.org: ThirdEye X2 FOV, mass and Z87.1 claim
- developers.meta.com: Passthrough Camera API latency (20–40 vs 40–60 ms) and the 1280×1280 resolution
- developers.snap.com: Camera Module frame rate (30 fps) and 3200×2400 stills
- irep.iium.edu.my: IIUM pilot task time (−54% to −71%) and error counts
- telepresenz.com: MRO Holdings −90% turnaround and 100% auditability; HAECO −80% / −70%
- www.ge.com / aviationweek.com / atlascopco.com: GE/Upskill 8–12% vs 8–11% efficiency and 85% of 15 mechanics
- www.biorxiv.org (Cloudflare challenge): Well-Lit ≥ 2 h per plate baseline and LabOS methods
- www.scientificamerican.com: LabOS "novices matched experts after 1 week"
- floridajobs.org / vr.org / roadtovr.com: Magic Leap 193-person WARN notice and exit from headsets
- link.springer.com (JavaScript challenge): HCII 2022 chapter abstract, to see whether it names HoloLens
- www.researchgate.net: the 2025 aviation-maintenance AR/VR review figures
- news.microsoft.com: Novo Nordisk HoloLens 2 pilot
- github.com / api.github.com (gh token invalid, github.com 403): directory listings for Aria docs and Snap samples; raw files only work at known paths
- unblock.federalregister.gov (seen by this audit): the Federal Register full-text pages; the API JSON was enough

**Still `UNVERIFIED`, or still resting on a source nobody here could read:**
- **Magic Leap 2:** direct-sales end 2026-03-31, reseller deadline 2026-12-31, support end 2027-12-31 (tag null, but the src was never read in this sandbox; search extracts agree); $3,999 reseller price; $4,099 / $4,999 launch prices; luminance 2,000 nits; transmittance and dimming (`CONFLICT`); eye tracking 60 Hz; camera; compute-pack mass; operating temperature (`CONFLICT`); the exact Z87.1 "ongoing" wording; first UL 8400 certification.
- **HoloLens 2 family:** luminance and transmittance (`CONFLICT`); Industrial Edition $4,950.
- **Trimble XR10:** availability (unknown), price, mass, temperature, Z87.1 datasheet.
- **Vuzix:** M4000 price and availability (unknown); LX1 10 h; Blade 2 price; M400 mass (`CONFLICT`: about 180 g vs <85 g vs about 99 g).
- **RealWear:** Navigator 520 IP66, −20 to 50 °C, US price (`CONFLICT`) and FOV (`CONFLICT`); every Arc 3 and Navigator Z1 value.
- **Other headsets:** DigiLens ARGO (IP65, Z87.1, MIL-STD, FOV, mass, price); Spectacles 5, Galaxy XR, Vision Pro, Pico 4 Ultra Enterprise and Varjo XR-4 values tagged `UNVERIFIED` or `CONFLICT`; ThirdEye X2 FOV, mass and Z87.1; Lenovo A3 discontinued status; Lynx R2 status; Aria Gen 2 mass and rollout.
- **APIs:** Meta Passthrough Camera API latency (`CONFLICT`) and resolution; Snap Camera Module 30 fps and still size.
- **Studies and claims:** IIUM figures; the headset model in the HCII study; GE/Upskill, Telepresenz/HAECO and Novo Nordisk figures; the 2025 aviation review; LabOS "1 week"; Well-Lit ≥ 2 h per plate; Magic Leap's 193 layoffs and exit from headsets.

**Values cited elsewhere:**
- `designs/hifi/design.md` line 110 (ML2 $3,999, 2026-12-31, 2027-12-31, z87 false) matches the records, but its dates and price still rest on unread Magic Leap and reseller pages. Line 111: $3,500, 2027-12-31 and 566 g are confirmed; $4,950 is not re-read; "Production ended Oct 2024" should read "no longer manufactured as of December 2024" (owner: HiFi designer).
- `research/display-human-factors.md` line 151 gives "Magic Leap 2 ~32" ppd; with the corrected 44° horizontal FOV it is about 33 (owner of that note).
- No `src: data/enterprise-ar-headsets.yaml#…` citation in a design, BOM, requirement or simulator constant uses a value changed in pass 2.
