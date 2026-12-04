# COTS display glasses for the LoFi build (buyable now, about $1,000 or less)

- **Topic:** consumer and developer display glasses (and their cameras and SDKs) that could be the LoFi display, and possibly the LoFi camera
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebSearch only. WebFetch could not resolve vendor hosts from this sandbox (tutorials.xreal.com, roadtovr.com, evenrealities.com, wearables.developer.meta.com all failed DNS), so values come from search-engine extracts of the cited pages, not from reading the pages in full. Vendor URLs below are primary sources seen through search extracts. Review or retailer values are tagged `UNVERIFIED`. Every `[n]` resolves to the numbered Sources list. All values were seen on 2026-12-04.

## Summary

No product under $1k combines a see-through display bright enough for the ramp, raw camera frames for third-party apps, a camera that focuses on a label at 40 cm, and an open SDK free of the vendor cloud. Plan LoFi as display glasses plus a separately chosen camera path. Best single devices: Rokid Glasses ($599; binocular green waveguide, 12 MP camera, CXR SDK) and Meta Ray-Ban Display ($799; DAT 1.0 stream capped at 720x1280 at 30 fps, 600x600 web-app HUD, phone required, publishing gated). Best open display-only option: Even G2 ($599; Enterprise SDK of 2026-11-10 talks direct over BLE with no Even server at runtime; no camera; 576x288 4-bit canvas). Birdbath/prism glasses (XREAL, VITURE, RayNeo Air) are bright and wide but see-through is dark (about 25%, UNVERIFIED), which is wrong for a biosafety cabinet or hangar. No vendor publishes camera autofocus or minimum focus distance.

## Findings

### F1. Display optics and mass (all display-bearing products in or near budget)

| Product | Optics | Mono/bino | Res per eye (px) | FOV (deg, diag) | Luminance to eye (nits) | See-through | Virtual image | Mass (g) | Price (USD) | Availability 2026-12-04 | src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XREAL 1S | birdbath `ASSUMED` (One used birdbath [134]) | bino | 1920x1200 | 52 | 700 `UNVERIFIED` | electrochromic, auto-adjusting; % not published | not published | 82 (2.9 oz) `UNVERIFIED` | 449 | shipping | [1][8][9][10][11] |
| XREAL One Pro | "X-Prism" flat prism | bino | 1920x1080 (0.55" Sony micro-OLED) | 57 | 700 perceived | electrochromic, 3 levels; % not published | 171" at 4 m `CONFLICT` heise: 6 m | 87 | 649 list / 599 sale `CONFLICT` | shipping (superseded by 1 Pro+) | [2][3][4][5] |
| XREAL 1 Pro+ | flat prism (carry-over) | bino | 1920x1080 | 57 | 1,200 peak | not published | not published | not published | 599 | shipping since 2026-10-15 | [6][7] |
| XREAL Aura (Android XR) | not published in extracts | bino | 1920x1200 Sony micro-OLED, 120 Hz | 70 | 1,050 `UNVERIFIED` | not published | not published | 95 glasses + puck 265 `UNVERIFIED` (vendor: not published [19]) | 1,099 launch to end Dec 2026; 1,279 regular | shipping from mid-Nov 2026 (US/CA/JP/KR) | [17][18][19][20] |
| VITURE Luma | birdbath-class `ASSUMED` | bino | 1920x1200 | 50 | 1,000 | not published | not published | not published | 399 `CONFLICT` 400 | shipping | [23][25] |
| VITURE Luma Pro | as above | bino | 1920x1200 | 52 | 1,000 | electrochromic | 152" (distance not given) | 79 (R) / 81 (L) | 499 | shipping | [24][28] |
| VITURE Luma Ultra | as above | bino | 1920x1200 | 52 | 1,500 `CONFLICT` 1,250 | electrochromic | 152" | 83 | 599 | shipping | [23][27][28] |
| VITURE The Beast | as above | bino | 1920x1200 | 58 | 1,250 | not published | not published | not published | 549 (pre-order) | shipping `UNVERIFIED` | [24][26] |
| RayNeo Air 4 Pro | birdbath `ASSUMED` | bino | 0.6" micro-OLED, HDR10, 120 Hz | 47 `CONFLICT` 46 | 1,200 | none (no tint options) | 135" at 4 m to 201" at 6 m | 76 | 299 | shipping | [48][49][50] |
| Rokid Max 2 | birdbath `ASSUMED` (Rokid Max was birdbath [134]) | bino | 1920x1200 | 50 | 600 | not published | not published | 75 | 529 MSRP / 399 street | shipping | [40][41] |
| Rokid Glasses | microLED + waveguide, green mono | bino | 480x398 | 23 | 1,500 | high (waveguide); % not published | not published | 49 | 599 `CONFLICT` 499 intl store [32] | shipping (US, DE, Amazon) | [30][31][32][33] |
| Rokid Glasses 2 | microLED + waveguide, green mono | single display per [37] `CONFLICT` | 480x380 `CONFLICT` 480x398 carry-over | 25 | 1,500 | not published | not published | not published | CNY 3,699 (about 555) | China only; international at CES 2027 | [37][38][39] |
| RayNeo X3 Pro | full-colour microLED + diffractive waveguide (Applied Materials) | bino | 640x480 | 30 | 6,000 peak / 3,500 avg | not published | not published | 76 | 1,169 sale / 1,299 list; 1,013 Black Friday `UNVERIFIED` | shipping | [43][44][45][46] |
| INMO Air 3 | full-colour "array" waveguide, Sony 0.44" OLED | bino `ASSUMED` | 1920x1080 | 36 | not published | not published | not published | 48 `CONFLICT` about 135 | 799 VIP / 1,099 MSRP `CONFLICT` 899 Kickstarter | shipping (INMO site, Amazon) | [113][114][115][116][118] |
| Even Realities G1 | microLED + waveguide, green | bino | 640x200 | 25 | 1,000 | high; % not published | not published | 44 `UNVERIFIED` | 599 `CONFLICT` 499 `UNVERIFIED` | shipping (succeeded by G2) | [63][64][65][66] |
| Even Realities G2 | microLED + waveguide, green, 4-bit (16 levels) | bino | 640x350 marketing `CONFLICT` 576x288 SDK canvas | 27.5 | 1,200 | high; % not published; reflections in bright light | not published | 36 | 599 | shipping | [52][53][54][56][61] |
| Vuzix Z100 | microLED + waveguide, green mono | mono (right) | 640x480 `UNVERIFIED` | 30 `UNVERIFIED` | not published | high; % not published | not published | 35 `CONFLICT` 36 / 38 | 499.99 (store says out of stock) | shipping `UNVERIFIED` stock | [78][79][82][83] |
| Meta Ray-Ban Display | full-colour LCOS + geometric reflective waveguide (Lumus design, Schott glass) | mono (right) | 600x600, 42 ppd | 20 (14 H x 14 V) | 30 to 5,000 `UNVERIFIED` | Transitions lenses; % not published | not published | 69 `UNVERIFIED` [89] `CONFLICT` 68 [42] | 799 incl. Neural Band (UK 749 GBP, CA 1,149 CAD, DE/FR/IT 899 EUR) | shipping | [42][84][85][86][87][88][89] |
| Brilliant Labs Frame | micro-OLED + prism | mono (right) | 640x400 | about 20 | not published | not published | not published | 39 `UNVERIFIED` | 349 | listed for sale | [67][68][71] |
| Brilliant Labs Halo | 0.2" colour micro-OLED, peripheral | not published | not published | not published | not published | not published | diopter +2 to -6 adjustable | just over 40 | 299 | shipping batches after 2026 delays `UNVERIFIED` | [72][73][74][75] |
| Halliday G1 | 3.6 mm green microLED "DigiWindow" above right eye | mono | not published | not published | not published | clear Rx lens | 3.5" equivalent | 35 | 489 | shipped 2025 | [120] |
| Halliday G2 | dual waveguides | bino `UNVERIFIED` | not published | not published | not published | not published | not published | not published | 599 `CONFLICT` 499 | planned Sept 2026; shipping not confirmed | [121][122][123] |

### F2. Camera: what a third-party app can actually get

| Product | Camera | FOV (deg) | AF / min focus | Third-party raw access | Rate / latency | Mics / speakers | src |
|---|---|---|---|---|---|---|---|
| Meta Ray-Ban Display (and Ray-Ban Meta Gen 1/2, Oakley HSTN/Vanguard) | 12 MP ultra-wide; stills 3024x4032; video 3K30, 1080p30/60, 720p120 (Gen 2 figures; Display-specific `UNVERIFIED`) | 100 | not published; users report close text blurry `UNVERIFIED` | **Yes, via DAT 1.0** (phone app, iOS/Android): stream tiers 720x1280, 504x896, 360x640; decoded frames or HEVC; photo capture | 2/7/15/24/30 fps only; auto-fallback lowers res then fps, never below 15 fps; latency not published | mic count not published in extracts; DAT mic via BT HFP 8 kHz `UNVERIFIED` | [95][96][97][98][101][102] |
| Rokid Glasses | 12 MP Sony IMX681 | 109 `UNVERIFIED` | not published | CXR-M (phone, Android Maven `com.rokid.cxr:client-m`) does photo, video, audio capture and real-time audio/visual data; community RTMP receiver exists | not published | mics and speakers not published in extracts | [31][34][35][36] |
| Rokid Glasses 2 | 12 MP, 4K30 video | not published | not published | presumed CXR (not confirmed) | not published | 4 mics + bone-conduction mic | [37][39] |
| RayNeo X3 Pro | 12 MP Sony IMX681 + mono tracking camera; 1440p video (3K by OTA) | camera FOV not published | not published | Android glass OS + ARDK (Android, Unity); camera API not documented in extracts | about 30 min continuous recording before battery empty (measured) | not published | [43][44][45][47] |
| INMO Air 3 | 16 MP | 120 | not published | Android 14; "Open API & SDK for developers" | not published | not published | [113][114][115] |
| XREAL Eye (for One / One Pro / 1S) | 12 MP, f/2.25, EIS; 1.5 g; 99 USD | not published | not published | **Yes**: XREAL SDK 3.x `XREALRGBCameraTexture`, YUV_420_888, Unity on an Android host; Android `CAMERA` permission | 1080p60 `CONFLICT` 4K60 | n/a (glasses: Bose audio, 4-mic array on 1S [11]) | [7][10][11][12][13][14][15][16] |
| XREAL Aura | 2 tracking cameras + 1 RGB camera with privacy LED | not published | not published | Android XR model: world camera = `camera_id=0` via Camera2/CameraX with user permission; **not confirmed on Aura** (open forum question) | not published | not published | [19][21][22] |
| VITURE Luma Ultra | 1 RGB + 2 depth (greyscale fisheye) | not published | not published | Unity XR SDK camera API (colour images, hand tracking); tracking cameras only on Windows, Mac, Pro Neckband | not published | built-in mic | [23][28][29] |
| VITURE Luma Pro | single RGB camera "basic tracking" `UNVERIFIED` | not published | not published | not published | not published | not published | [28] |
| Mentra Live (no display) | 12 MP, 1080p video | 119 `CONFLICT` 112 | not published | **Yes**: MentraOS TypeScript SDK `requestPhoto()`, `startStream({rtmpUrl})` (exclusive camera), managed cloud streams (HLS/DASH, optional WebRTC; SRT path has higher latency) | docs example 1280x720 at 30 fps | 3 mics, stereo speakers | [104][105][107][108][109][110] |
| Brilliant Labs Frame | OmniVision OV09734, 720p | not published | not published | Yes: Lua `camera` module on device; Python (`frame-sdk`, `frame-ble`) and Flutter host SDKs over BLE | BLE MTU-limited; throughput not published | not published in extracts | [68][69][70] |
| Brilliant Labs Halo | camera + low-power optical sensor; resolution not published | not published | not published | Open source (Zephyr + Lua) | not published | 2 mics, 2 bone-conduction speakers | [72][75][76][77] |
| Even G1 / G2, Vuzix Z100, Halliday G1/G2, RayNeo Air 4 Pro, Rokid Max 2, XREAL 1 Pro+ (without Eye) | **no camera** | n/a | n/a | n/a | n/a | G1: 2 mics; G2: no speakers; Z100: no camera, no speakers | [54][61][64][6][83] |

### F3. Compute, host link, battery, SDK openness

| Product | Compute | Host link | Runtime | SDK / licence | Runs without a phone? | src |
|---|---|---|---|---|---|---|
| XREAL 1S / One Pro / 1 Pro+ | X1 chip (3DoF on glasses) | USB-C video in (DP alt `ASSUMED`) | host-powered | XREAL SDK 3.x (Unity, Android); NRSDK legacy | Yes as a display: any USB-C DP source. Eye camera SDK needs an Android host | [6][15][16] |
| XREAL Aura | Snapdragon Reality Elite + X1S; puck NPU 48 TOPS `UNVERIFIED` (precision not stated) | cable to own puck | puck battery 4,455 mAh / 34.84 Wh; hours not published | Android XR: Jetpack XR, Unity, Godot, Unreal, OpenXR | Yes (own puck) | [19][20] |
| VITURE Luma family | none on glasses | USB-C video | host-powered | Unity XR SDK (hand tracking, camera) | Yes as a display | [29] |
| RayNeo Air 4 Pro, Rokid Max 2 | none | USB-C video | host-powered | not researched | Yes as a display | [48][40] |
| Rokid Glasses | Snapdragon AR1 Gen 1 | BT/Wi-Fi to phone | up to 8 h `UNVERIFIED` | CXR-M (phone) + CXR-S (glasses); 30,000 registered devs `UNVERIFIED`; Python port of client-m exists (community) | Standalone AI features yes; custom apps phone-side | [31][34][35][36] |
| RayNeo X3 Pro | Snapdragon AR1 Gen 1, 4 GB/32 GB | Wi-Fi/BT; standalone Android | 245 mAh; 5 h claimed; about 30 min of recording measured | RayNeo ARDK (Android, Unity) | Yes (standalone Android) | [44][45][47] |
| INMO Air 3 | 8-core Snapdragon, 8 GB/128 GB, Android 14 | standalone + Ring 3 | 660 mAh; 2 h heavy / 7 h standby claimed | "Open API & SDK" | Yes (standalone Android) | [113][115][117] |
| Even G2 | MCU; apps run on phone | BLE | 192 mAh / 0.744 Wh; up to 2 days; case recharges 7 times | Even Hub SDK (TypeScript, `@evenrealities/even_hub_sdk`, simulator) + **Enterprise SDK (2026-11-10)**: Flutter, native iOS/Android, direct BLE, Even servers not in runtime path, licences checked on glasses, Apache 2.0 source "planned" (no date), GitHub version beta `UNVERIFIED` | No: SDK lives in a mobile app | [53][56][57][58][59][60] |
| Even G1 | MCU | BLE 5.2 | 1.5 days | no official SDK found; supported by MentraOS | No | [64][111] |
| Vuzix Z100 | MCU | BLE | up to 48 h | Ultralite SDK, Android + iOS (GitHub) | No: SDK is Android/iOS | [78][80] |
| Meta Ray-Ban Display | SoC not published in extracts | BT + Wi-Fi to Meta AI app | about 6 h mixed; case to 30 h `CONFLICT` 24 h; Neural Band 18 h `UNVERIFIED` | DAT 1.0 (launched Connect 2026, rollout 2026-09-30; iOS/Android) + Web Apps (HTML/CSS/JS, 600x600 viewport, Neural Band and cap-touch become arrow/Enter keys); firmware v21+; store submission "coming soon"; only one third-party app registered at a time `UNVERIFIED` | No: needs a phone running the Meta AI app | [89][90][91][92][93][94][97][100] |
| Mentra Live | MediaTek MTK8766, Android | Wi-Fi/BT to phone app + Mentra cloud | 260 mAh glasses, 2,200 mAh case `CONFLICT` | MentraOS (open source, TypeScript SDK, app store); supports Even G1, Even G2, Vuzix Z100, Mentra Mach1, Mentra Live | No: phone app + cloud | [104][106][107][111][112] |
| Brilliant Labs Frame | nRF52 + FPGA, Lua VM | BLE | not published | open source; Lua, Python, Flutter | **Yes**: BLE Python host on Linux (`frame-ble`) | [68][69][70] |
| Brilliant Labs Halo | low-power AI processor, Zephyr + Lua | BLE `ASSUMED` | up to 14 h | fully open source (GitHub) | Probably, as with Frame `ASSUMED` | [72][75][76][77] |
| Halliday G1 / G2 | not published | BLE to phone | G1: 8 h | **no SDK found** | No | [120][121] |

### F4. Meta Wearables Device Access Toolkit (DAT): exact limits

| Item | Value | src |
|---|---|---|
| Status | 1.0 launched at Connect 2026; rollout from 2026-09-30; publishing/submission "more information coming soon" | [90][91] |
| Devices | Ray-Ban Meta Gen 1 and Gen 2, Meta Ray-Ban Display, Oakley Meta HSTN, Oakley Meta Vanguard (Gen 3 not confirmed) | [100] `UNVERIFIED` |
| Camera stream tiers (px) | 720x1280 (high), 504x896 (medium), 360x640 (low) | [96][97] |
| Camera stream fps | 2, 7, 15, 24, 30 only | [95] |
| Bandwidth fallback | resolution down one step first, then fps; never below 15 fps | [95] |
| Quality note | Meta: lower res and fps give better visual quality because of less Bluetooth compression | [95][97] |
| Transport | Bluetooth Classic; Wi-Fi for high-bandwidth streaming on iOS; denying local-network access leaves BLE only and no streaming | [97][99] |
| Older figure | forum: samples limited to 1440x1080 `CONFLICT` with 720p ceiling | [135] |
| Display (Ray-Ban Display only) | Web Apps: fixed 600x600 viewport, no scrolling; inputs: Neural Band + cap-touch become arrow/Enter keys; no mouse/touch/keyboard; IMU motion/orientation, phone location, local storage; on-glasses handwriting/dictation composer for text fields | [93][94] |
| Raw IMU / eye / depth | not offered (only device motion/orientation in Web Apps) | [93] |
| Region | full capabilities only in countries where AI glasses are supported | [91] |

### F5. Even G2 Enterprise SDK (announced 2026-11-10)

| Item | Value | src |
|---|---|---|
| Runs in | the customer's own mobile app; connects to glasses directly over BLE | [58][59] |
| Platforms | Flutter, native iOS, native Android | [58] |
| Accounts | staff need no consumer app or personal account; developers register on developer portal | [58] |
| Cloud | Even servers not in the runtime connection; device licences checked on the glasses | [59] |
| Licence | source to be published under Apache 2.0 with protocol docs and samples; no date | [58] |
| Maturity | beta version number on GitHub `UNVERIFIED` | [60] |
| Display model (Even Hub docs) | 576x288 per eye, 4-bit greyscale (16 green levels), absolute pixel containers, max 4 image + 8 other containers per page, one event-capture container; `zOrderIndex` from SDK 0.0.12 | [56][57] |
| Even Hub store open | March 2026 [62] `CONFLICT` 2026-04-03 with about 50 apps [61] | [61][62] |
| Input | temple touch; R1 ring (249 USD) | [53] |

### F6. Can the camera read a tube or task-card label at 40 cm? (derived, not sourced)

Assumptions (`ASSUMED`): label glyph height 2 mm at 400 mm, so it subtends 0.29 deg. Sampling is taken as pixels across the long side divided by the published FOV. Where the published FOV is diagonal this understates px/deg by about 20%. Reliable OCR is taken to need about 10 to 20 px of glyph height. Focus is assumed adequate, though no vendor publishes it.

| Path | px across | FOV (deg) | px/deg | px on a 2 mm glyph | Verdict |
|---|---|---|---|---|---|
| Meta DAT stream, high (720 short side) | 720 | 100 | 7.2 | 2.1 | cannot read |
| Meta DAT stream, high (1280 long side) | 1280 | 100 | 12.8 | 3.7 | cannot read |
| Meta 12 MP still (4032) | 4032 | 100 | 40 | 11.6 | marginal; needs focus |
| Mentra Live RTMP 1280x720 | 1280 | 119 | 10.8 | 3.1 | cannot read |
| Mentra / Rokid 12 MP still (4032) | 4032 | 119 / 109 | 34 / 37 | 9.7 / 10.6 | marginal |
| INMO Air 3 16 MP still (4608 `ASSUMED` 4:3) | 4608 | 120 | 38 | 11.1 | marginal |

Conclusion: an ultra-wide glasses camera reads labels only from a full-resolution still, and then only marginally. Live streams cannot read labels. Error checks that depend on labels need a narrow-FOV or autofocus camera, or the AI must ask the user to bring the item closer to the camera.

### F7. Over budget or not launched (context for HiFi)

| Product | Price (USD) | Key numbers | Status | src |
|---|---|---|---|---|
| Snap Specs (consumer) | 2,195 | 51 deg FOV; 132 g (47 mm) / 136 g (52 mm); standalone, dual Snapdragon; about 45 min AR-on, about 4 h mixed (Snap claim); Lens Studio + NDK | shipping to pre-order customers (reviews 2026-12-03) | [124][125][126][127][128][129] |
| XREAL Aura | 1,099 (launch, to end Dec 2026) / 1,279 | see F1 | shipping | [17][18] |
| Samsung "Intelligent Eyewear" (Android XR; Warby Parker / Gentle Monster) | 395 / 449 to 489 | **no display**; Snapdragon AR1 Gen 1, 12 MP, 9 h, 64 GB `UNVERIFIED` | pre-order; ships 2026-12-10 (US) | [130][131] |
| Android XR display glasses (Samsung + Google partners) | not published | Jetpack Compose Glimmer UI for display glasses; prototype only via Developer Catalyst program | announced; no date | [132][133] |
| Ray-Ban Meta Gen 3 (camera only) | 449 | 12 MP, 3K video, 9 h `UNVERIFIED` | shipping | [88] |
| Ray-Ban Meta Gen 2 (camera only) | 379 (launch) | 12 MP, 100 deg, 3K30 | shipping | [101][102][103] |

### F8. Optics class properties (secondary)

| Property | Value | src |
|---|---|---|
| Birdbath real-world transmission | about 25% (behaves like dark sunglasses) `UNVERIFIED` | [134] |
| Birdbath panel-to-eye efficiency | about 10 to 15% of panel nits `UNVERIFIED` | [134] |
| Meta Ray-Ban Display waveguide | each partial mirror reflects about 5% of the light passing through it | [86] |
| Waveguide transmittance (diffractive) | 97% claim `UNVERIFIED`, not measured | [134] |

## Ranked LoFi shortlist (budget includes buying a host if the SDK needs one; the owned Jetson Orin NX and x86 mini PCs are free)

| Rank | Pick | Est. cost (USD) | Why | Catch |
|---|---|---|---|---|
| 1 | **Rokid Glasses** | 599 | Binocular see-through waveguide at 1,500 nits; 49 g; 12 MP camera; phone SDK can capture photo, video and audio; global retail | Green mono 480x398, 23 deg; SDK docs mostly Chinese; stream fps, latency and focus not published; custom apps need an Android phone (buy one; price not researched); Glasses 2 arrives internationally at CES 2027 |
| 2 | **Meta Ray-Ban Display + Neural Band** | 799 + phone | Only sub-$1k product with a colour HUD, a documented camera API (DAT 1.0) and a wrist EMG input that may work with gloved hands (untested, see Q10) | Stream max 720x1280 at 30 fps and compressed, so it cannot read labels; mono 20 deg; HUD only through 600x600 web apps; phone + Meta AI app + Meta account required; store publishing still gated; one third-party app at a time `UNVERIFIED`; data leaves via Meta's phone app, a governance issue for labs and MRO |
| 3 | **Even G2 + Mentra Live as camera** | 599 + 299 = 898 + phone | Best see-through and comfort (36 g); Enterprise SDK has no vendor cloud at runtime; Mentra Live gives an open RTMP/photo camera | Two devices; G2 has no camera or speaker and a 576x288 4-bit canvas; Mentra Live 1280x720 stream cannot read labels; the phone pushes total cost to about $1k |
| 4 | **XREAL 1S + XREAL Eye** | 449 + 99 = 548 | Bright 1200p, 52 deg; camera SDK exposes YUV frames; video input works from any USB-C DP host (mini PC) | Dark see-through (about 25% `UNVERIFIED`), so it blocks the cabinet or work view; tethered by cable; Eye SDK targets an Android host, not the Jetson; head-locked only (3DoF) without Eye |
| 5 | **RayNeo X3 Pro** | 1,013 to 1,299 | Binocular full colour at 6,000 nits peak (best ramp candidate); standalone Android, so camera reachable from your own app `ASSUMED` | At or over the cap; about 30 min of recording per charge measured; 640x480 30 deg; camera FOV not published |
| 6 | **INMO Air 3** | 799 to 1,099 | 1080p colour waveguide 36 deg; Android 14; 16 MP 120 deg; open SDK | Weight `CONFLICT` (48 vs about 135 g); 2 h heavy use; crowdfunded origin; brightness not published |
| 7 | **Brilliant Labs Frame** | 349 | Fully open; BLE Python host runs on Linux, so it can talk straight to the Jetson with no phone | 640x400 single-eye 20 deg; 720p camera; BLE image transfer is MTU-limited (speed not published); brightness not published |
| 8 | **Vuzix Z100** | 499.99 | 35 g, 48 h, open Android/iOS SDK, supported by MentraOS | No camera; mono green 640x480 `UNVERIFIED`; store shows out of stock |
| 9 | **Brilliant Labs Halo** | 299 | Open source, colour, camera, 14 h | Resolution, FOV and camera specs not published; shipping history slipped |
| — | Not recommended | — | Halliday G1/G2 (no SDK, G2 camera-free); Snap Specs (2,195); Samsung Intelligent Eyewear (no display) | — |

## Implications

### LoFi (≤ $1,000)

- Budget the **camera path separately from the display**. Label reading at 40 cm needs a full-res still or a narrow-FOV close-focus camera. None of the glasses streams can do it (F6).
- **Phone-free hosts matter.** Owned compute (Jetson, mini PCs) can drive USB-C DP glasses (XREAL/VITURE/RayNeo Air) and BLE-Python glasses (Brilliant Frame) directly. Rokid, Even, Vuzix and Meta SDKs are mobile-only, so a cheap Android phone has to come out of the $1k.
- For **biosafety cabinet and hangar** work, prefer waveguide see-through (Rokid, Even, Vuzix, Meta, RayNeo X3) over birdbath/prism (about 25% transmission `UNVERIFIED`), because users must see the pipette tip and FOD.
- For the **outdoor ramp** under $1k, only RayNeo X3 Pro (6,000 nits peak) and Meta Ray-Ban Display (up to 5,000 nits `UNVERIFIED`) publish high brightness. The 1,200 to 1,500 nit green waveguides may wash out; measure them.
- **UI budget:** design the HUD for the worst case. That is 576x288 green 4-bit (Even G2) or 480x398 green (Rokid): about 3 to 5 short lines and icon-scale glyphs. Colour cues (red/green go/no-go) are not available on green-mono devices.
- **Governance:** Meta DAT routes through the Meta AI app and Meta account. Even's Enterprise SDK and Brilliant's open firmware keep data local. That is relevant to GLP/21 CFR Part 11 and MRO records.

### HiFi (≤ $10,000)

- XREAL Aura ($1,099 to $1,279) is the cheapest shipping 6DoF, 70 deg, puck-powered Android XR device. Before committing, verify that an app can get Camera2/CameraX frames from the Aura RGB camera.
- Snap Specs ($2,195, 51 deg, standalone) is the shipping standalone see-through 6DoF option, but battery is about 45 min AR-on. Plan tethered power or hot-swap.
- No sub-$10k shipping device in this survey publishes eye tracking. Eye tracking needs a headset or a custom build; see other topics.
- Rokid Glasses 2 / Rokid Color (international at CES 2027) and Android XR display glasses are 2027 candidates. Re-check next cycle.

## Open questions (for a later cycle)

1. Measure camera minimum focus distance and MTF at 40 cm for Rokid Glasses, Ray-Ban Meta Gen 2 / Display, Mentra Live and XREAL Eye (bench: print a 2 mm label; capture full-res stills at 30/40/60 cm). Search for any teardown naming the lens module.
2. What end-to-end latency (photon to phone frame) does DAT 1.0 deliver at 720x1280 at 30 fps over Wi-Fi vs BT? Search MetaStream / Photon Fusion sample measurements, or measure with an LED-flash rig.
3. Does the Rokid CXR-M SDK expose a continuous camera stream (resolution, fps), or only photo/video capture? Read `com.rokid.cxr:client-m` API docs or the pyrokid port.
4. Does the XREAL Eye enumerate as a UVC device on Linux (Jetson), or does it need the XREAL SDK on Android? Plug into a Linux host and run `v4l2-ctl --list-devices`.
5. Does the Seeed reComputer J4012 have a USB-C DP-alt or DP output, or only HDMI? Which HDMI-to-USB-C adapter drives XREAL/VITURE glasses? Check the Seeed datasheet.
6. Measured see-through transmittance (%) for XREAL 1S, VITURE Luma Pro (clear setting), RayNeo Air 4 Pro, Rokid Glasses, Even G2, Meta Ray-Ban Display: search for a Yole "AR glasses performance comparison 2025" excerpt or measure with a lux meter.
7. Real-world luminance at the eye outdoors for Rokid Glasses, Even G2, Vuzix Z100 and Meta Ray-Ban Display: measure contrast against 10,000 cd/m^2 sky / concrete background.
8. Can MentraOS drive a display glasses unit (Even G2) and Mentra Live at the same time from one phone? Check MentraOS docs and issues.
9. When will the Even Enterprise SDK source (Apache 2.0) and protocol docs be published, and does the protocol allow a Linux BLE host (no phone)? Watch the evenrealities GitHub.
10. Does the Meta Neural Band work through nitrile gloves and in a biosafety cabinet with the sash down? Search accessibility and glove reports, or test.
11. Is the Meta DAT "one third-party app registered at a time" limit current in 1.0, and can an enterprise sideload without store approval? Read the DAT 1.0 FAQ and terms.
12. Resolve INMO Air 3 mass (48 vs about 135 g) and brightness: search the INMO official spec page or a scale-measured review.
13. Halo camera resolution, display resolution and FOV: search the docs.brilliant.xyz/halo hardware page.
14. Is Vuzix Z100 still in stock? What is the 2026 status of the Z100 vs Ultralite Pro / Ultralite Color OEM platforms (announced 2026-11-18, OEM-only)?

## Sources

All seen 2026-12-04 (through search-engine extracts; see method note).

1. https://www.bloomberg.com/news/articles/2026-01-04/xreal-launches-upgraded-less-expensive-1s-smart-glasses-for-449
2. https://xreal.com/one-pro
3. https://us.shop.xreal.com/products/xreal-one-pro
4. https://www.tomshardware.com/peripherals/wearable-tech/xreal-one-pro-review
5. https://heise.de/-10475644
6. https://roadtovr.com/xreal-1-pro-plus-release-date-price/
7. https://9to5google.com/2026/10/15/xreal-1-pro-plus-upgrades-price/
8. https://9to5google.com/2026/01/04/xreal-1s-delivers-big-display-upgrades-for-450-ahead-of-aura-android-xr/
9. https://www.androidcentral.com/gaming/virtual-reality/xreal-1s-brings-1200p-visuals-and-a-lower-price-to-the-best-ar-glasses
10. https://www.xreal.com/blog/1s&neo-release-en
11. https://www.digit.in/?p=1204292
12. https://tutorials.xreal.com/docs/accessories/eye/spec
13. https://www.bestbuy.com/product/eye-detachable-camera-for-ar-glasses-12mp-1080p-60fps-video-6-dof-for-xreal-one-and-xreal-one-pro-black/CZTVG22G83
14. https://www.androidcentral.com/gaming/virtual-reality/xreal-one-pro-and-xreal-eye-deliver-a-new-vision-for-smart-glasses
15. https://docs.xreal.com/Camera/Access%20RGB%20Camera
16. https://docs.xreal.com/Release%20Note/XREAL%20SDK%203.1.0
17. https://www.androidcentral.com/gaming/virtual-reality/launch-day-xreal-aura-is-here
18. https://9to5google.com/2026/10/27/xreal-aura-is-coming-in-november-with-a-special-200-off-launch-discount/
19. https://mixed-news.com/en/xreal-aura-spec-sheet-1920x1200-1050-nits-95g-48-tops-puck/
20. https://tomshardware.com/peripherals/wearable-tech/xreal-aura-review
21. https://forums.unrealengine.com/t/accessing-the-rgb-camera-feed-from-unreal-on-android-xr-wired-glasses-xreal-aura/2849586
22. https://roadtovr.com/google-android-xr-passthrough-camera-access/
23. https://www.uploadvr.com/viture-luma-viture-the-beast-display-glasses-announce-preorders/
24. https://www.androidcentral.com/gaming/virtual-reality/vitures-new-smart-glasses-lineup-is-here-and-its-not-holding-back
25. https://heise.de/-10482368
26. https://hypebeast.com/2026/1/viture-the-beast-advanced-xr-smart-glasses-ces-2026-info
27. https://www.viture.com/product/viture-luma-ultra-xr-glasses
28. https://idevice.com/versus/viture-luma-pro-vs-viture-luma-ultra
29. https://www.viture.com/developer/unity-sdk/unity
30. https://www.tomsguide.com/computing/smart-glasses/rokid-glasses-review
31. https://www.notebookcheck.net/Rokid-Glasses-are-lightweight-AR-smart-glasses-with-Micro-LED-displays-and-a-499-price-tag.1098756.0.html
32. https://vr.org/articles/rokid-glasses-open-ai-ecosystem-beats-meta-display
33. https://www.notebookcheck.com/Rokid-Glasses-mit-Display-bei-Amazon-guenstiger-erhaeltlich-wir-testen-die-AR-Brille.1328601.0.html
34. https://adg.csdn.net/696f3618437a6b403369a6e6.html
35. https://developer.aliyun.com/article/1715203
36. https://github.com/Anezium/awesome-rokid
37. https://www.androidheadlines.com/2026/10/rokid-glasses-2-rokid-color-smart-glasses.html
38. https://notebookcheck.net/Rokid-Glasses-2-launch-with-upgraded-design-bigger-battery-and-Dolby-Audio-support.1435436.0.html
39. https://tech.ifeng.com/c/8xZ9WGXV1uU
40. https://vrarwiki.com/wiki/Rokid_Max_2
41. https://www.androidcentral.com/gaming/virtual-reality/rokid-ar-lite-rokid-max-2-announcement
42. https://www.ray-ban.com/usa/l/discover-meta-ray-ban-display
43. https://www.rayneo.com/products/rayneo-x3-pro
44. https://www.tomshardware.com/peripherals/wearable-tech/rayneo-x3-pro-ar-glasses-review
45. https://www.notebookcheck.net/Rayneo-X3-Pro-review-Promising-AR-smart-glasses-with-one-big-limitation.1190970.0.html
46. https://www.digitalcitizen.life/rayneo-x3-pro-rokid-ai-glasses-black-friday-ray-ban-meta-alternatives/
47. https://www.qualcomm.com/developer/project/get-started-with-rayneo-x3-pro-ar-development
48. https://www.tomshardware.com/peripherals/wearable-tech/rayneo-air-4-pro-ar-glasses-review
49. https://uk.rayneo.com/products/rayneo-air-4-pro-ar-glasses
50. https://www.bhphotovideo.com/c/product/803487403-USE/rayneo_rayneo_air_4_pro_air_4_pro_ar.html/reviews
51. https://support.evenrealities.com/hc/en-us/articles/13499229138959-Specs
52. https://heise.de/-11076939
53. https://www.notebookcheck.net/Even-G2-Smart-Glasses-with-1-200-nits-micro-LED-display-now-available.1269318.0.html
54. https://www.tomsguide.com/computing/smart-glasses/even-realities-g2-smart-glasses-review
55. https://www.engadget.com/mobile/even-realities-g2-first-look-this-years-best-looking-new-smart-glasses-still-need-work-151500132.html
56. https://hub.evenrealities.com/docs/guides/display
57. https://hub.evenrealities.com/docs/getting-started/first-app
58. https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk
59. https://idevice.com/even-realities-opens-the-g2-glasses-to-company-built-apps
60. https://www.smarthomeassistent.de/even-g2-enterprise-sdk/
61. https://www.techradar.com/computing/virtual-reality-augmented-reality/even-realities-g2-review
62. https://www.evenrealities.com/en-PL/blogs/even-insider/the-unfinished-glasses
63. https://www.tomsguide.com/computing/smart-glasses/even-realities-g1-smart-glasses-review
64. https://www.evenrealities.com/en-GB/g1
65. https://vrarwiki.com/wiki/Even_Realities_G1
66. https://aiwiki.ai/wiki/even_realities
67. https://brilliant.xyz/products/frame
68. https://docs.brilliant.xyz/frame/hardware
69. https://docs.brilliant.xyz/frame/frame-sdk-lua/
70. https://frame-ble-python.readthedocs.io/en/latest/api.html
71. https://9to5google.com/2024/02/08/brilliant-labs-frame-glasses-ai/
72. https://www.brilliant.xyz/products/halo
73. https://roadtovr.com/brilliant-labs-halo-smart-glasses-price-release-date/
74. https://gamesbeat.com/brilliant-labs-is-betting-on-gamification-to-bring-smart-glasses-to-the-masses/
75. https://www.notebookcheck.net/Brilliant-Labs-unveils-new-Halo-AI-smart-glasses-with-built-in-display-lightweight-design-and-14-hours-of-runtime.1073945.0.html
76. https://heise.de/-10506039
77. https://docs.brilliant.xyz/halo/halo-sdk-lua/
78. https://www.vuzix.com/products/z100-smart-glasses
79. https://ir.vuzix.com/news-events/press-releases/detail/2060/vuzix-introduces-z100-smart-glasses-to-seamlessly-connect
80. https://github.com/Vuzix/ultralite-sdk-android
81. https://www.knoxlabs.com/products/vuzix-z100-enterprise-ai-glasses
82. https://mixed-news.com/en/the-new-vuzix-z100-are-rugged-36g-smart-glasses-designed-to-streamline-workflow/
83. https://www.xboom.in/shop/xboom/vuzix-z100-smart-glasses
84. https://uploadvr.com/meta-ray-ban-display-review
85. https://hackaday.com/2025/10/09/the-fascinating-waveguide-technology-inside-metas-ray-ban-display-glasses
86. https://www.ifixit.com/News/113543
87. https://mixed-news.com/en/meta-ray-ban-display-uk-749-germany-899-five-markets/
88. https://www.engadget.com/2267230/everything-announced-at-meta-connect-2026/
89. https://www.tomsguide.com/computing/smart-glasses/meta-ray-ban-display-glasses-features-neural-link-price-and-availability
90. https://developers.meta.com/blog/meta-connect-recap/
91. https://developers.meta.com/wearables/faq/
92. https://wearables.developer.meta.com/docs/develop/dat/display-overview/
93. https://wearables.developer.meta.com/docs/develop/webapps
94. https://wearables.developer.meta.com/docs/develop/webapps/build/
95. https://wearables.developer.meta.com/docs/build-integration-android/
96. https://wearables.developer.meta.com/docs/reference/ios_swift/dat/0.6/mwdatcamera_streamingresolution
97. https://mixed-news.com/en/meta-dat-camera-720x1280-lower-resolution-higher-quality/
98. https://www.uploadvr.com/meta-wearables-device-access-toolkit-public-preview/
99. https://wearables.developer.meta.com/docs/develop/dat/build-integration-ios/
100. https://vr.org/articles/meta-glasses-three-tiers-wearables-toolkit-publishing-connect-2026
101. https://m.gsmarena.com/meta_rayban_display_and_rayban_meta_gen_2_smart_glasses_debut-news-69560.php
102. https://ray-ban.com/usa/discover-ray-ban-meta-ai-glasses/clp
103. https://www.aol.com/articles/meta-ray-bans-gen-2-000700614.html
104. https://9to5google.com/2026/01/15/mentra-live-smart-glasses-youtube-livestream/
105. https://www.engadget.com/wearables/mentras-first-smart-glasses-are-open-source-and-come-with-their-own-app-store-150021126.html
106. https://idevice.com/guide-text/mentra-live.md
107. https://thegadgetflow.com/product/mentra-live-ai-glasses/specs/
108. https://docs.mentraglass.com/camera/rtmp-streaming
109. https://docs.mentraglass.com/app-devs/core-concepts/app-session/device-control
110. https://docs.mentraglass.com/reference/managers/camera
111. https://hackaday.com/2025/12/13/mentra-brings-open-smart-glasses-os-with-cross-compat
112. https://www.moguravr.com/?p=314905
113. https://www.inmoxr.com/pages/inmo-air3-specs
114. https://inmoxr.com/products/inmo-air3-ar-glasses-all-in-one-full-color-waveguide
115. https://smhn.info/202512-inmo-air3-spec
116. https://gizmodo.com/these-1080p-smart-glasses-can-be-controlled-with-a-touch-sensitive-ring-2000653198
117. https://www.androidfaithful.com/inmo-air3-review-android-apps-on-your-face-but-the-battery-cant-keep-up/
118. https://www.geeky-gadgets.com/inmo-air-3-smart-glasses-review/
119. https://heise.de/-11079986
120. https://techcrunch.com/2025/01/08/hallidays-489-smart-glasses-beam-a-tiny-screen-to-your-eye/
121. https://www.androidauthority.com/halliday-g2-smart-glasses-launch-3689649/
122. https://the-gadgeteer.com/2026/07/22/halliday-g2-smart-glasses-camera-free/
123. https://www.newsbytesapp.com/news/science/halliday-unveils-2nd-generation-smart-glasses-with-dual-waveguides/tldr
124. https://roadtovr.com/snap-specs-2026-ar-glasses-release-date-price
125. https://uploadvr.com/snap-specs-design-revealed-preorders-open-price/
126. https://www.geeky-gadgets.com/snap-specs-ar-glasses-review/
127. https://9to5mac.com/2026/12/03/snapchat-snap-specs-ar-glasses-review/
128. https://www.engadget.com/2334218/snap-specs-review/
129. https://www.redsharknews.com/snap-specs-ar-glasses-price-problem?hs_amp=true
130. https://www.talkandroid.com/534903-samsung-intelligent-eyewear-smart-glasses-preorder-price/
131. https://www.counterpointresearch.com/en/insights/samsung-google-finally-enter-ai-glasses-prioritizing-focused-launch-over-scale
132. https://android-developers.googleblog.com/2026/05/android-xr-sdk-developer-preview-4-updates.html
133. https://android-developers.googleblog.com/2025/12/start-building-for-glasses-new-devices.html
134. https://vrarwiki.com/wiki/Birdbath_optics
135. https://communityforums.atmeta.com/discussions/Questions_Discussions/camera-access-limitations-in-the-meta-wearable-device-toolkit/1365415
