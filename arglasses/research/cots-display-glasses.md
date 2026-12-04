# COTS display glasses for the LoFi build (buyable now, about $1,000 or less)

- **Topic:** consumer and developer display glasses (and their cameras and SDKs) that could be the LoFi display, and possibly the LoFi camera
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebSearch only. WebFetch could not resolve vendor hosts from this sandbox (tutorials.xreal.com, roadtovr.com, evenrealities.com, wearables.developer.meta.com all failed DNS), so values come from search-engine extracts of the cited pages, not from reading the pages in full. Vendor URLs below are primary sources seen through search extracts. Review or retailer values are tagged `UNVERIFIED`. Every `[n]` resolves to the numbered Sources list. All values were seen on 2026-12-04. Later the same day, verification passes read many vendor pages in full with curl (sources [136] to [146] and [201] to [214]); see the verification logs at the end.

## Summary

No product under $1k combines a see-through display bright enough for the ramp, raw camera frames for third-party apps, a camera that focuses on a label at 40 cm, and an open SDK free of the vendor cloud. Plan LoFi as display glasses plus a separately chosen camera path. Best single devices: Rokid Glasses ($699 on the Rokid store, out of stock in its US listing on 2026-12-04 [145]; binocular green waveguide, 12 MP camera, CXR SDK) and Meta Ray-Ban Display ($799; DAT 1.0 stream capped at 720x1280 at 30 fps, 600x600 web-app HUD, phone required, publishing gated). Best open display-only option: Even G2 ($599; Enterprise SDK of 2026-11-10 talks direct over BLE with no Even server at runtime; no camera; 576x288 green canvas, 4-bit `UNVERIFIED`; Even's care FAQ forbids alcohol and names no permitted disinfectant [136]). Birdbath/prism glasses (XREAL, VITURE, RayNeo Air) are bright and wide but see-through is dark (about 25%, UNVERIFIED), which is wrong for a biosafety cabinet or hangar. No vendor publishes camera autofocus or minimum focus distance.

## Findings

### F1. Display optics and mass (all display-bearing products in or near budget)

| Product | Optics | Mono/bino | Res per eye (px) | FOV (deg, diag) | Luminance to eye (nits) | See-through | Virtual image | Mass (g) | Price (USD) | Availability 2026-12-04 | src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XREAL 1S | birdbath `ASSUMED` (One used birdbath [134]; vendor does not name the 1S optics [141]) | bino | 1920x1200 ("1200P" [141]) | 52 [141] | 700 peak [141] | electrochromic, auto-adjusting; % not published | 154" equivalent at 4 m [141] | 82 [141] | 449 [141] | shipping | [1][8][9][141] |
| XREAL One Pro | "X-Prism" flat prism [141] | bino | 1920x1080 (0.55" Sony micro-OLED) | 57 [141] | 700 peak [141] | electrochromic, 3 levels; % not published | 171" equivalent at 4 m [141] `CONFLICT` heise: 6 m (XREAL's own footnote: 4 m is the distance of the screen-size equivalent, not a stated image distance [141]) | 87 [141] | 599 [141] (was "649 list / 599 sale `CONFLICT`", recalled) | shipping (superseded by 1 Pro+, still listed) | [2][3][4][5][141] |
| XREAL 1 Pro+ | X Prism flat prism [142] | bino | 1920x1080 [142] | 57 [142] | 1,200 peak [142] | electrochromic, % not published | not published | not published | 599 (not re-read) | shipping since 2026-10-15 | [6][7][142] |
| XREAL Aura (Android XR) | X Prism [144] | bino | 1920x1200 Sony micro-OLED, 120 Hz, 32 ppd [144] | 70 [144] | 1,050 peak [144] | 5-level electrochromic [144]; % not published | not published | 95 glasses + puck 265 [144] (vendor now publishes the puck mass) | 1,099 launch to end Dec 2026; 1,279 regular [144] | shipping from mid-Nov 2026 (US/CA/JP/KR) | [17][18][19][20][144] |
| VITURE Luma | birdbath-class `ASSUMED` | bino | 1920x1200 | 50 | 1,000 | not published | not published | not published | 399 `CONFLICT` 400 | shipping | [23][25] |
| VITURE Luma Pro | as above | bino | 1920x1200 | 52 | 1,000 | electrochromic | 152" (distance not given) | 79 (R) / 81 (L) | 499 | shipping | [24][28] |
| VITURE Luma Ultra | as above | bino | 1920x1200 | 52 | 1,500 `CONFLICT` 1,250 | electrochromic | 152" | 83 | 599 | shipping | [23][27][28] |
| VITURE The Beast | as above | bino | 1920x1200 | 58 | 1,250 | not published | not published | not published | 549 (pre-order) | shipping `UNVERIFIED` | [24][26] |
| RayNeo Air 4 Pro | birdbath `ASSUMED` | bino | 0.6" micro-OLED, HDR10, 120 Hz | 47 `CONFLICT` 46 | 1,200 | none (no tint options) | 135" at 4 m to 201" at 6 m | 76 | 299 | shipping | [48][49][50] |
| Rokid Max 2 | birdbath `ASSUMED` (Rokid Max was birdbath [134]) | bino [147] | 1920x1200 per eye (1920x1080 by default; 1200 with Station 2 or when the source is set to 1200p) [147]; up to 120 Hz, 90 Hz with Station 2 [147] (was "120 vs 90 Hz `CONFLICT`") | 50 [147] (was `UNVERIFIED`) | 600 `UNVERIFIED` (no vendor figure found [147]) | not published; no electrochromic dimming (a blackout cover instead) [147] | not published | 75 | 179 / 199 glasses alone (out of stock in the US store); 359 with Station 2 (AR Spatial, in stock) [146]; was "529 MSRP / 399 street" (recalled) | shipping as the AR Spatial bundle | [40][41][146][147] |
| Rokid Glasses | microLED + waveguide, green mono ("1 Micro LED + waveguide", binocular) [145] | bino | 480 x 640 [145] (was 480x398, recalled) | 30 [145] (was 23) | 1,500 [145] | high (waveguide); % not published | not published | 49 [145] | 699 [145] (was "599 `CONFLICT` 499", recalled) | US listing out of stock; EU/DE/ES listings in stock [145] | [30][31][32][33][145] |
| Rokid Glasses 2 | microLED + waveguide, green mono | single display per [37] `CONFLICT` | 480x380 `CONFLICT` 480x398 carry-over | 25 | 1,500 | not published | not published | not published | CNY 3,699 (about 555) | China only; international at CES 2027 | [37][38][39] |
| RayNeo X3 Pro | full-colour microLED + diffractive waveguide (Applied Materials) | bino | 640x480 | 30 | 6,000 peak / 3,500 avg | not published | not published | 76 | 1,169 sale / 1,299 list; 1,013 Black Friday `UNVERIFIED` | shipping | [43][44][45][46] |
| INMO Air 3 | full-colour "array" waveguide, Sony 0.44" OLED | bino `ASSUMED` | 1920x1080 | 36 | not published | not published | not published | 48 `CONFLICT` about 135 | 799 VIP / 1,099 MSRP `CONFLICT` 899 Kickstarter | shipping (INMO site, Amazon) | [113][114][115][116][118] |
| Even Realities G1 | microLED + waveguide, green [64] | bino | 640x200 [64] | 25 [64] | 1,000 [64] | 98% "passthrough" (vendor) [64] | about 2 m (vendor FAQ) [64] | 44 `UNVERIFIED` | 599 (G1 B, G1 A Grey) / 499 (G1 A Brown and Green) vendor list [138]; the old "599 `CONFLICT` 499" was a colour difference | **discontinued**: "Even G1 is no longer available for purchase", existing units stay supported (vendor G1 A / G1 B pages [138]); was "shipping" (recalled), then "out of stock" | [63][64][65][66][138] |
| Even Realities G2 | microLED + waveguide, green [136]; 4-bit (16 levels) `UNVERIFIED` (review extract; the SDKs give border colour 0-15, text brightness 0-4 and an "imageToGray4" image step, but no bit depth [139][212]) | bino [136] | 576x288 addressable: Even's developer post says "The display is 576 by 288 pixels" [211] and the SDK canvas is 576x288 [139] (settled 2026-12-04; was `CONFLICT`); the marketing figures still disagree with each other: 640x350 (visible spec block, four locales [136]) vs 640x400 (schema.org only, "100% increase from Even G1" [137]) | 27.5 [136] | 1,200 [136] | 98% "passthrough" [136]; "98% light transmission" (prescription page [148]); vendor figures, method not stated; reflections in bright light | about 2 m (vendor FAQ) [136] | 36 [136] | 599 [137] | shipping (InStock) [137] | [52][53][54][56][61][136][137][139] |
| Vuzix Z100 | microLED + waveguide, green mono | mono (right) | 640x480 `UNVERIFIED` | 30 `UNVERIFIED` | not published | high; % not published | not published | 35 `CONFLICT` 36 / 38 | 499.99 (earlier vendor listing, not re-readable) | **not on the vendor store** on 2026-12-04 (product URL redirects to a page listing only LX1 and M400) [201]; discontinuation not announced in what could be read | [78][79][82][83][201] |
| Meta Ray-Ban Display | full-colour LCOS + geometric reflective waveguide (Lumus design, Schott glass) | mono (right) | 600x600 [204], 42 ppd | 20 (14 H x 14 V) | 30 to 5,000 `UNVERIFIED` | Transitions lenses; % not published | not published | 69 `UNVERIFIED` [89] `CONFLICT` 68 [42] | 799 incl. Neural Band (UK 749 GBP, CA 1,149 CAD, DE/FR/IT 899 EUR) | shipping | [42][84][85][86][87][88][89] |
| Brilliant Labs Frame | 0.23" micro-OLED + prism [205] | mono (one display) [205] | 640x400 [205] | 20 (axis not stated) [205] | not published | not published | not published | 39 `UNVERIFIED` | 349 (store not readable) | unknown: store refused by the proxy; search extracts say sold out, no discontinuation notice read | [67][68][71][205] |
| Brilliant Labs Halo | 0.2" colour OLEDoS, 640x480 panel with a 256x256 drawable area, top of frame [206] | not published | 256x256 drawable [206] | not published | not published (panel peak 5,000 nits, not at the eye [206]) | not published | diopter +2 to -6 adjustable | just over 40 `UNVERIFIED` | 299 `CONFLICT` 349 / 399 | shipping batches after 2026 delays `UNVERIFIED` | [72][73][74][75][206] |
| Halliday G1 | 3.6 mm green microLED "DigiWindow" above right eye | mono | not published | not published | not published | clear Rx lens | 3.5" equivalent | 35 | 489 | shipped 2025 | [120] |
| Halliday G2 | dual waveguides | bino `UNVERIFIED` | not published | not published | not published | not published | not published | not published | 599 `CONFLICT` 499 | planned Sept 2026; shipping not confirmed | [121][122][123] |

### F2. Camera: what a third-party app can actually get

| Product | Camera | FOV (deg) | AF / min focus | Third-party raw access | Rate / latency | Mics / speakers | src |
|---|---|---|---|---|---|---|---|
| Meta Ray-Ban Display (and Ray-Ban Meta Gen 1/2, Oakley HSTN/Vanguard) | 12 MP ultra-wide; stills 3024x4032; video 3K30, 1080p30/60, 720p120 (Gen 2 figures; Display-specific `UNVERIFIED`) | 100 | not published; users report close text blurry `UNVERIFIED` | **Yes, via DAT** (1.1.0 current [202]; phone app, iOS 17.2+/Android 10+): stream tiers 720x1280, 504x896, 360x640, cropped to 9:16, distortion-corrected, stabilised, HEVC over Bluetooth Classic, no intrinsics reported [203]; photo up to FULL 4032x3024 native sensor, **beta, apps using it cannot be published yet**, and not while streaming [203] | 2/7/15/24/30 fps only; auto-fallback lowers res then fps, never below 15 fps [203]; latency not published | mic count not published; DAT mic via BT HFP mono 16 or 8 kHz (negotiated); beta in-stream PCM audio [203] (was 8 kHz `UNVERIFIED`) | [95][96][97][98][101][102][202][203] |
| Rokid Glasses | 12 MP Sony IMX681, F2.25; stills 3024x4032; video up to 3K30 [145] | 109 "ultra-wide" [145] (H or diagonal not stated) | not published | CXR-M (phone, Android Maven `com.rokid.cxr:client-m`) does photo, video, audio capture and real-time audio/visual data `UNVERIFIED` (docs host not reachable; vendor page says only "SDK supported" [145]); community RTMP receiver exists | not published | 4-mic array, dual speakers [145] | [31][34][35][36][145] |
| Rokid Glasses 2 | 12 MP, 4K30 video | not published | not published | presumed CXR (not confirmed) | not published | 4 mics + bone-conduction mic | [37][39] |
| RayNeo X3 Pro | 12 MP Sony IMX681 + mono tracking camera; 1440p video (3K by OTA) | camera FOV not published | not published | Android glass OS + ARDK (Android, Unity); camera API not documented in extracts | about 30 min continuous recording before battery empty (measured) | not published | [43][44][45][47] |
| INMO Air 3 | 16 MP | 120 | not published | Android 14; "Open API & SDK for developers" | not published | not published | [113][114][115] |
| XREAL Eye (for One / One Pro / 1S) | 12 MP [143], f/2.25, EIS; 1.35 g [143] (was 1.5 g, recalled); 99 USD (not re-read) | not published | not published | **Yes**: XREAL SDK 3.x `XREALRGBCameraTexture`, YUV_420_888, Unity on an Android host; Android `CAMERA` permission | 1080p60 `CONFLICT` 4K60 | n/a (glasses: Bose audio, 4-mic array on 1S [11]) | [7][10][11][12][13][14][15][16] |
| XREAL Aura | 2 world-facing tracking cameras + 1 high-resolution camera with privacy LED [144] | not published | not published | Android XR model: world camera = `camera_id=0` via Camera2/CameraX with user permission; **not confirmed on Aura** (open forum question) | not published | 4-mic array, Bose-tuned audio [144] | [19][21][22][144] |
| VITURE Luma Ultra | 1 RGB + 2 depth (greyscale fisheye) | not published | not published | Unity XR SDK camera API (colour images, hand tracking); tracking cameras only on Windows, Mac, Pro Neckband | not published | built-in mic | [23][28][29] |
| VITURE Luma Pro | single RGB camera "basic tracking" `UNVERIFIED` | not published | not published | not published | not published | not published | [28] |
| Mentra Live (no display) | 12 MP `UNVERIFIED`, 1080p video (vendor SDK docs: "Camera: 1080p with streaming support" [228]; photo sizes are tiers low/medium/high/max with no pixel counts [208]) | settable 62 to 118 (axis not stated) [208] (was 119 `CONFLICT` 112) | not published | **Yes**, two ways [208]: (1) Mentra Bluetooth SDK (Android, iOS, native macOS, React Native): direct BLE, photos to your own webhook, RTMP/SRT/WebRTC to your own ingest, no Mentra cloud; (2) Miniapp SDK (beta, inside the Mentra App): `takePhoto`, `startStream()` managed by Mentra (SRT about 10-20 s latency; WHIP sub-second via a phone relay) or direct to your own URL | stream fps is set per call (examples 15 and 30); 1280x720 at 30 fps appears only as a recording-defaults example [208] | 3 mics `UNVERIFIED`, stereo speakers | [104][105][107][108][109][110][208] |
| Brilliant Labs Frame | OmniVision OV09734; captured 1280x720, cropped to 720x720 YCbCr for BLE [205] | not published | not published | Yes: Lua `camera` module on device; Python (`frame-sdk`, `frame-ble`) and Flutter host SDKs over BLE | BLE MTU-limited; throughput not published | 1 mic (TDK ICS-41351) [205] | [68][69][70][205] |
| Brilliant Labs Halo | PixArt PAG7982J1, 640x480 **global shutter** [206] | 81.2 H [206] | not published | Open source (Zephyr + Lua); Python host SDK `brilliant-msg` returns `RxPhoto` JPEGs, audio and IMU [209] | not published | 2 mics, 2 bone-conduction speakers [206] | [72][75][76][77][206][209] |
| Even G1 / G2, Vuzix Z100, Halliday G1/G2, RayNeo Air 4 Pro, Rokid Max 2, XREAL 1 Pro+ (without Eye) | **no camera** | n/a | n/a | n/a | n/a | G1: 2 mics [64]; G2: 4 mics [136], no speakers; Z100: no camera, no speakers | [54][61][64][6][83][136] |

### F3. Compute, host link, battery, SDK openness

| Product | Compute | Host link | Runtime | SDK / licence | Runs without a phone? | src |
|---|---|---|---|---|---|---|
| XREAL 1S / One Pro / 1 Pro+ | X1 chip (3DoF on glasses) | USB-C video in (DP alt `ASSUMED`) | host-powered | XREAL SDK 3.x (Unity, Android); NRSDK legacy | Yes as a display: any USB-C DP source. Eye camera SDK needs an Android host | [6][15][16] |
| XREAL Aura | Snapdragon Reality Elite + X1S; puck "AI Processing 48 TOPS" [144] (precision not stated); 12 GB/256 GB or 16 GB/512 GB | cable to own puck (USB-C glasses port; second USB-C takes charging and DP-alt input [144]) | puck battery 4,455 mAh / 34.84 Wh [144]; hours not published | Android XR: Jetpack XR, Unity, Godot, Unreal, OpenXR | Yes (own puck) | [19][20][144] |
| VITURE Luma family | none on glasses | USB-C video | host-powered | Unity XR SDK (hand tracking, camera) | Yes as a display | [29] |
| RayNeo Air 4 Pro, Rokid Max 2 | none | USB-C video | host-powered | not researched | Yes as a display | [48][40] |
| Rokid Glasses | Snapdragon AR1, 2 GB RAM / 32 GB [145] | BT 5.3 / Wi-Fi 6 to phone [145] | about 8 to 10 h of daily use, 210 mAh (vendor FAQ [145]; was "up to 8 h" `UNVERIFIED`, Notebookcheck); case up to 10 full charges [145] | CXR-M (phone) + CXR-S (glasses); 30,000 registered devs `UNVERIFIED`; Python port of client-m exists (community) | Standalone AI features yes; custom apps phone-side | [31][34][35][36] |
| RayNeo X3 Pro | Snapdragon AR1 Gen 1, 4 GB/32 GB | Wi-Fi/BT; standalone Android | 245 mAh; 5 h claimed; about 30 min of recording measured | RayNeo ARDK (Android, Unity) | Yes (standalone Android) | [44][45][47] |
| INMO Air 3 | 8-core Snapdragon, 8 GB/128 GB, Android 14 | standalone + Ring 3 | 660 mAh; 2 h heavy / 7 h standby claimed | "Open API & SDK" | Yes (standalone Android) | [113][115][117] |
| Even G2 | MCU; apps run on phone | BLE 5.4 [136] | 192 mAh / 0.744 Wh `UNVERIFIED` (vendor gives no mAh); up to 2 days; case holds 7 full charges [136] | Even Hub SDK (TypeScript, `@evenrealities/even_hub_sdk`, simulator) + **Enterprise SDK (2026-11-10)**: Flutter, native iOS/Android, direct BLE, Even servers not in runtime path, licences checked on glasses [58]; source now published on GitHub under Apache 2.0 [139] (was "planned, no date"); public releases iOS 0.1.0-beta.15 / Android 0.1.0-beta.14, so beta is confirmed [139]; three free development device licences per developer account [58] | No: SDK lives in a mobile app (Android/iOS only; protocol contracts are published [139]) | [53][56][57][58][59][60][136][139] |
| Even G1 | MCU | BLE 5.2 [64] | 1.5 days [64] | no SDK, but Even publishes the G1 BLE protocol in an official demo app [140] (was "no official SDK found"); MentraOS official support has ended [207] (was "supported by MentraOS") | No | [64][111][140] |
| Vuzix Z100 | MCU | BLE | up to 48 h `UNVERIFIED` (product page gone [201]; Vuzix's "Ultralite HUD OEM Platform", which the page does not call the Z100, gives "up to 48 hours" and 38 g [226]) | Ultralite SDK, Android + iOS (GitHub) | No: SDK is Android/iOS | [78][80][226] |
| Meta Ray-Ban Display | SoC not published in extracts | Bluetooth Classic to the Meta AI app (camera stream) [203] | about 6 h mixed `UNVERIFIED`; case to 30 h `CONFLICT` 24 h; Neural Band 18 h `UNVERIFIED` | DAT 1.0 launched at Connect 2026 (rollout 2026-09-30), **1.1.0 current** [202] (re-read 2026-12-04, page updated Nov 27, 2026); iOS/Android, including DAT display integrations (native layouts rendered on the glasses, 600x600 [224]), + Web Apps (HTML/CSS/JS, 600 × 600 additive display, Neural Band and cap-touch with directional navigation [204][225]); Meta AI app v272+ for Web Apps; one private invite-only Beta release channel per integration [210]; only one third-party app registered at a time **in Developer Mode** [210]; from 2026-12-09 Developer Mode needs business or identity verification [204] | No: needs a phone running the Meta AI app | [89][90][91][92][93][94][97][100][202][203][204][210] |
| Mentra Live | MediaTek MTK8766, Android (not re-read) | BLE to your own Android/iOS/macOS app (Bluetooth SDK 3.4.1) or to the Mentra App (Miniapp SDK); streams leave over the glasses' Wi-Fi [208] | 260 mAh glasses, 2,200 mAh case `CONFLICT` | MentraOS (Apache 2.0, miniapp store); **officially supports Mentra Live and Even G2 only**; support for Even G1, Vuzix Z100 and Mentra Mach1 has ended [207] | Phone or Mac required as the BLE host; no Mentra cloud needed for direct streams; a Linux host is not documented [208] | [104][106][107][111][112][207][208] |
| Brilliant Labs Frame | nRF52 + FPGA, Lua VM | BLE | not published | open source; Lua, Python, Flutter | **Yes**: BLE Python host on Linux (`frame-ble`) | [68][69][70] |
| Brilliant Labs Halo | Alif Balletto B1 (Cortex-M55 + Ethos-U55 NPU), Zephyr + Lua [206] | Bluetooth LE 5.3 [206] (was BLE `ASSUMED`) | up to 14 h (not re-read); 300 mAh [206] | fully open source (GitHub); Python (`brilliant-ble` over Bleak, `brilliant-msg`), Flutter, Web Bluetooth [209] | **Yes**: Python BLE host SDK [209] (was "Probably" `ASSUMED`); Linux use rests on Bleak, not tested | [72][75][76][77][206][209] |
| Halliday G1 / G2 | not published | BLE to phone | G1: 8 h | **no SDK found** | No | [120][121] |

### F4. Meta Wearables Device Access Toolkit (DAT): exact limits

| Item | Value | src |
|---|---|---|
| Status | 1.0 launched at Connect 2026; rollout from 2026-09-30; **1.1.0 is current** (firmware V130+, Meta AI app V292+) [202]. Distribution: one private, invite-only "Beta" release channel per integration [210]; standalone photo capture and in-stream audio are beta and cannot ship in a published app yet [203] | [90][91][202][203][210] |
| Devices | Ray-Ban Meta Gen 1 and Gen 2, Ray-Ban Meta Optics, "Meta glasses", Meta Ray-Ban Display, Oakley Meta HSTN, Oakley Meta Vanguard; Gen 3 not named [202] (was [100] `UNVERIFIED`) | [202] |
| Camera stream tiers (px) | 720x1280 (high), 504x896 (medium), 360x640 (low) | [96][97][203] |
| Camera stream fps | 2, 7, 15, 24, 30 only | [203] |
| Bandwidth fallback | resolution down one step first, then fps; never below 15 fps | [203] |
| Quality note | Meta: lower res and fps can give better visual quality because of less per-frame compression over Bluetooth Classic | [203] |
| Stream processing | glasses crop to 9:16 (narrower FOV than a photo), correct distortion, stabilise and encode HEVC; no camera intrinsics reported | [203] |
| Photo (beta) | SMALL/MEDIUM/LARGE size classes and FULL 4032 x 3024 native sensor; JPEG or HEIC; not while a stream runs; apps that use it cannot be published yet | [203] |
| Audio in | HFP mono 16 or 8 kHz (negotiated); beta in-stream 16-bit PCM at a chosen rate | [203] |
| Transport | Bluetooth Classic is the stated stream constraint [203]; "Wi-Fi for high-bandwidth streaming on iOS" and the local-network note were not found on the pages read (iOS integration page not re-read) | [97][99][203] |
| Registration | only one third-party app can stay registered at a time **in Developer Mode**; registering another unregisters the first; from 2026-12-09 Developer Mode requires business or identity verification | [204][210] |
| Older figure | forum: samples limited to 1440x1080 `CONFLICT` with 720p ceiling | [135] |
| Display (Ray-Ban Display only) | Two paths, both 600x600. (1) **DAT display integrations** (page updated Nov 5, 2026): the phone app builds Swift/Kotlin layouts from FlexBox, Text, Image, Button, Icon and Video components; the SDK serialises them to the glasses over Bluetooth; the user starts the session and the app has exclusive display control while it runs; videos under 400 px per side and 70,000 px [224] (was "HUD only through Web Apps"). (2) Web Apps: 600 × 600 additive-light display [225]; scrolling is allowed and should be intentional, one scroll owner per axis [225] (was "no scrolling", not re-read); touchpad and Neural Band arrive as ArrowUp/Down/Left/Right and Enter key events driving Chromium spatial navigation [225]; IMU motion/orientation, phone location, local storage; on-glasses handwriting/dictation composer for text fields (not re-read) | [93][94][224][225] |
| Raw IMU / eye / depth | Web Apps get DeviceMotionEvent (acceleration in m/s², rotation rate in deg/s, reported interval, not a fixed rate) and DeviceOrientationEvent, behind one sensor permission [225] (was "not offered (only device motion/orientation)"); eye tracking and depth: none found in the pages read | [93][225] |
| Region | full capabilities only in countries where AI glasses are supported | [91] |

### F5. Even G2 Enterprise SDK (announced 2026-11-10)

| Item | Value | src |
|---|---|---|
| Runs in | the customer's own mobile app; connects to glasses directly over BLE | [58][59] |
| Platforms | Flutter, native iOS, native Android | [58] |
| Accounts | staff need no consumer app or personal account; developers register on developer portal | [58] |
| Cloud | Even servers not in the runtime connection; device licences checked on the glasses (vendor blog, read 2026-12-04) | [58][59] |
| Licence | was "to be published under Apache 2.0; no date" [58]; on 2026-12-04 the repository `even-realities/enterprise_sdk` is public under Apache 2.0 (LICENSE file), with Android/iOS guides, protocol contracts and example apps | [139] |
| Maturity | beta confirmed: public releases iOS 0.1.0-beta.15 and Android 0.1.0-beta.14 (the Android guide targets beta.15 from a local Maven bundle) | [139] |
| Licensing per device | each glasses serial number needs a signed licence; firmware must expose the enterprise G2 service; each registered developer account includes three free device licences for development and testing; production licence price not published | [58][139] |
| Canvas and containers (Enterprise SDK) | 576x288 canvas; up to 8 text, 4 list and 4 image containers (1 to 12 in total); text/list width 1-576 and height 1-288; images 20-288 x 20-144 px in firmware format; border colour 0-15 | [139] |
| Display model (Even Hub) | 576x288, "one color, monochrome green" [211]; 16 grey levels `UNVERIFIED` (hub docs refused by the proxy; the npm SDK caps text brightness at 0-4 [212]); max 4 image and 8 text containers, 1 to 12 per page [212]; one event-capture container; `zOrderIndex` added in SDK 0.0.12 [212]; apps run sandboxed on the phone inside the Even Realities app [211] | [56][57][211][212] |
| Even Hub store open | March 2026, vendor: "In March 2026 ... We opened Even Hub inside the Even Realities app" [211] (was `CONFLICT` with 2026-04-03 and about 50 apps [61], not re-read) | [61][62][211] |
| Input | temple touch; R1 ring 249 USD, InStock (vendor schema.org Offer [223]; was a review figure [53]); G2 Clip & Pouch 99 to 149 USD [223] | [53][223] |

### F6. Can the camera read a tube or task-card label at 40 cm? (derived, not sourced)

Assumptions (`ASSUMED`): label glyph height 2 mm at 400 mm, so it subtends 0.29 deg. Sampling is taken as pixels across the long side divided by the published FOV. Where the published FOV is diagonal this understates px/deg by about 20%. Reliable OCR is taken to need about 10 to 20 px of glyph height. Focus is assumed adequate, though no vendor publishes it.

| Path | px across | FOV (deg) | px/deg | px on a 2 mm glyph | Verdict |
|---|---|---|---|---|---|
| Meta DAT stream, high (720 short side) | 720 | 100 | 7.2 | 2.1 | cannot read |
| Meta DAT stream, high (1280 long side) | 1280 | 100 | 12.8 | 3.7 | cannot read |
| Meta 12 MP still (4032; through DAT only as the beta FULL photo, not yet publishable [203]) | 4032 | 100 | 40 | 11.6 | marginal; needs focus |
| Mentra Live RTMP 1280x720 | 1280 | 118 (widest settable FOV [208]; was 119) | 10.8 | 3.1 | cannot read |
| Mentra / Rokid 12 MP still (4032) | 4032 | 118 / 109 | 34 / 37 | 9.8 / 10.6 | marginal |
| INMO Air 3 16 MP still (4608 `ASSUMED` 4:3) | 4608 | 120 | 38 | 11.0 (was 11.1: arithmetic, 38.4 px/deg x 0.286 deg) | marginal |

Conclusion: an ultra-wide glasses camera reads labels only from a full-resolution still, and then only marginally. Live streams cannot read labels. Error checks that depend on labels need a narrow-FOV or autofocus camera, or the AI must ask the user to bring the item closer to the camera.

### F7. Over budget or not launched (context for HiFi)

| Product | Price (USD) | Key numbers | Status | src |
|---|---|---|---|---|
| Snap Specs (consumer) | 2,195 | 51 deg FOV; 132 g (47 mm) / 136 g (52 mm); standalone, dual Snapdragon; about 45 min AR-on, about 4 h mixed (Snap claim); Lens Studio + NDK | shipping to pre-order customers (reviews 2026-12-03) | [124][125][126][127][128][129] |
| XREAL Aura | 1,099 (launch, to end Dec 2026) / 1,279 [144] | see F1 | shipping | [17][18][144] |
| Samsung "Intelligent Eyewear" (Android XR; Warby Parker / Gentle Monster) | 395 / 449 to 489 | **no display**; Snapdragon AR1 Gen 1, 12 MP, 9 h, 64 GB `UNVERIFIED` | pre-order; ships 2026-12-10 (US) | [130][131] |
| Android XR display glasses (Samsung + Google partners) | not published | Jetpack Compose Glimmer UI for display glasses; prototype only via Developer Catalyst program | announced; no date | [132][133] |
| Ray-Ban Meta Gen 3 (camera only) | 449 (not re-read) | 12 MP, 3K video, 9 h `UNVERIFIED`; **not in Meta's DAT device list** [202] | shipping | [88][202] |
| Ray-Ban Meta Gen 2 (camera only) | 379 (launch, not re-read) | 12 MP (DAT FULL photo 4032 x 3024 [203]), 100 deg (not re-read), 3K30; in the DAT device list [202] | shipping | [101][102][103][202][203] |

### F8. Optics class properties (secondary)

| Property | Value | src |
|---|---|---|
| Birdbath real-world transmission | about 25% (behaves like dark sunglasses) `UNVERIFIED` (wiki not on the proxy allowlist; the Xiong et al. 2021 review [213] describes birdbath optics but gives no figure; Qiao et al. 2026 [227] call birdbath transmittance "low" without a number, and give geometric array waveguides "over 85%" visible transmittance, 86% measured on their 1.7 mm prototype) | [134][213][227] |
| Birdbath panel-to-eye efficiency | about 10 to 15% of panel nits `UNVERIFIED` (same) | [134][213] |
| Meta Ray-Ban Display waveguide | each partial mirror reflects about 5% of the light passing through it `UNVERIFIED` (ifixit.com not on the proxy allowlist; not re-read) | [86] |
| Waveguide transmittance (diffractive) | 97% claim `UNVERIFIED`, not measured | [134] |

## Ranked LoFi shortlist (budget includes buying a host if the SDK needs one; the owned Jetson Orin NX and x86 mini PCs are free)

| Rank | Pick | Est. cost (USD) | Why | Catch |
|---|---|---|---|---|
| 1 | **Rokid Glasses** | 699 [145] (was 599, recalled) | Binocular see-through waveguide at 1,500 nits; 49 g; 12 MP camera; phone SDK can capture photo, video and audio; global retail | US store listing out of stock on 2026-12-04 (EU/DE/ES listings in stock) [145]; green mono 480 x 640, 30 deg [145]; SDK docs mostly Chinese; stream fps, latency and focus not published; custom apps need an Android phone (buy one; price not researched); Glasses 2 arrives internationally at CES 2027 |
| 2 | **Meta Ray-Ban Display + Neural Band** | 799 + phone | Only sub-$1k product with a colour HUD, a documented camera API (DAT 1.0) and a wrist EMG input that may work with gloved hands (untested, see Q10) | Stream max 720x1280 at 30 fps and compressed, so it cannot read labels; mono 20 deg; HUD through 600x600 Web Apps or DAT display integrations (phone-side layouts sent over Bluetooth [224]; was "only through web apps"); phone + Meta AI app + Meta account required; store publishing still gated; one third-party app registered at a time in Developer Mode [210]; data leaves via Meta's phone app, a governance issue for labs and MRO |
| 3 | **Even G2 + Mentra Live as camera** | 599 + 299 = 898 + phone | Best see-through and comfort (36 g); Enterprise SDK has no vendor cloud at runtime; Mentra Live gives an open RTMP/SRT/WebRTC/photo camera that its Bluetooth SDK can drive from your own app to your own endpoint, with no Mentra cloud [208]; MentraOS officially supports both devices [207] | Two devices; Mentra Live price 299 `CONFLICT` 449 (incl. case and cable); G2 has no camera or speaker and a 576x288 green canvas (4-bit `UNVERIFIED`); Mentra Live 1280x720 stream cannot read labels; the phone pushes total cost to about $1k |
| 4 | **XREAL 1S + XREAL Eye** | 449 + 99 = 548 | Bright 1200p, 52 deg; camera SDK exposes YUV frames; video input works from any USB-C DP host (mini PC) | Dark see-through (about 25% `UNVERIFIED`), so it blocks the cabinet or work view; tethered by cable; Eye SDK targets an Android host, not the Jetson; head-locked only (3DoF) without Eye |
| 5 | **RayNeo X3 Pro** | 1,013 to 1,299 | Binocular full colour at 6,000 nits peak (best ramp candidate); standalone Android, so camera reachable from your own app `ASSUMED` | At or over the cap; about 30 min of recording per charge measured; 640x480 30 deg; camera FOV not published |
| 6 | **INMO Air 3** | 799 to 1,099 | 1080p colour waveguide 36 deg; Android 14; 16 MP 120 deg; open SDK | Weight `CONFLICT` (48 vs about 135 g); 2 h heavy use; crowdfunded origin; brightness not published |
| 7 | **Brilliant Labs Frame** | 349 (not re-read) | Fully open; BLE Python host runs on Linux, so it can talk straight to the Jetson with no phone | 640x400 single-eye 20 deg [205]; 720x720 camera crop [205]; BLE image transfer is MTU-limited (speed not published); brightness not published; availability unknown (reportedly sold out, store not readable) |
| 8 | **Vuzix Z100** | 499.99 (earlier listing) | 35 g, 48 h, open Android SDK [214] | No camera; mono green 640x480 `UNVERIFIED`; **no longer on the vendor store** [201]; MentraOS support has ended [207] |
| 9 | **Brilliant Labs Halo** | 299 `CONFLICT` 349 / 399 | Open source, colour, global-shutter camera, Python BLE host [209], 14 h (not re-read) | 256x256 drawable display area; display FOV not published; 640x480 camera, 81.2° H [206]; shipping history slipped |
| — | Not recommended | — | Halliday G1/G2 (no SDK, G2 camera-free); Snap Specs (2,195); Samsung Intelligent Eyewear (no display) | — |

## Implications

### LoFi (≤ $1,000)

- Budget the **camera path separately from the display**. Label reading at 40 cm needs a full-res still or a narrow-FOV close-focus camera. None of the glasses streams can do it (F6).
- **Phone-free hosts matter.** Owned compute (Jetson, mini PCs) can drive USB-C DP glasses (XREAL/VITURE/RayNeo Air) and BLE-Python glasses (Brilliant Frame, and Halo via `brilliant-ble` [209]) directly. Rokid, Even, Vuzix and Meta SDKs are mobile-only, and Mentra's Bluetooth SDK adds macOS but not Linux [208], so a cheap Android phone has to come out of the $1k.
- For **biosafety cabinet and hangar** work, prefer waveguide see-through (Rokid, Even, Vuzix, Meta, RayNeo X3) over birdbath/prism (about 25% transmission `UNVERIFIED`), because users must see the pipette tip and FOD.
- For the **outdoor ramp** under $1k, only RayNeo X3 Pro (6,000 nits peak) and Meta Ray-Ban Display (up to 5,000 nits `UNVERIFIED`) publish high brightness. The 1,200 to 1,500 nit green waveguides may wash out; measure them.
- **UI budget:** design the HUD for the worst case. That is 576x288 green, 4-bit `UNVERIFIED` (Even G2) or 480 x 640 green (Rokid, vendor figure [145]; was 480x398, recalled): about 3 to 5 short lines and icon-scale glyphs. Colour cues (red/green go/no-go) are not available on green-mono devices.
- **Governance:** Meta DAT routes through the Meta AI app and Meta account. Even's Enterprise SDK and Brilliant's open firmware keep data local. That is relevant to GLP/21 CFR Part 11 and MRO records.
- **Decontamination (Even G2, R-SAF-2):** Even permits only "alcohol- and fragrance-free lens cleaning wipes or a slightly damp microfiber cloth", and for deeper cleaning "a small amount of mild soapy water or lens cleaning solution to the cloth"; it forbids alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners, rinsing and submerging, and liquid damage from prohibited cleaning voids the warranty [136]. No disinfectant is named as permitted, so a 70% ethanol wipe-down of the G2 is outside the vendor's care terms (Even's Help Center hosts were refused by the proxy, so a separate care article, if any, was not read). The IP65 rating [136][137] does not change this.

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
9. When will the Even Enterprise SDK source (Apache 2.0) and protocol docs be published, and does the protocol allow a Linux BLE host (no phone)? Watch the evenrealities GitHub. (Partly answered 2026-12-04: the source, guides and protocol contracts are public under Apache 2.0 [139]; the shipped SDKs are Android/iOS only, so a Linux BLE host is still undocumented.)
10. Does the Meta Neural Band work through nitrile gloves and in a biosafety cabinet with the sash down? Search accessibility and glove reports, or test.
11. Partly answered (2026-12-04): the one-app limit applies in Developer Mode, and distributed builds reach users through one private invite-only release channel per integration [210]. Still open: is there any public or enterprise distribution beyond that channel, and what tester limit applies? Read the DAT terms and the Developer Center channel page.
12. Resolve INMO Air 3 mass (48 vs about 135 g) and brightness: search the INMO official spec page or a scale-measured review.
13. Partly answered (2026-12-04): Halo camera 640x480 global shutter, 81.2° H; panel 640x480 with a 256x256 drawable area [206]. Still open: display FOV, luminance at the eye, mass and runtime from a primary source.
14. Partly answered (2026-12-04): the Z100 is no longer on the Vuzix store [201]. Still open: is it end-of-life (the 10-K on ir.vuzix.com was refused by the proxy), and what is the status of the Ultralite Pro / Ultralite Color OEM platforms (announced 2026-11-18, OEM-only, not re-read)?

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
136. https://www.evenrealities.com/smart-glasses (Even G2 spec block and FAQ: Waveguides, Binocular, Passthrough 98%, 640*350, FoV 27.5°, 60Hz, 1200 nits, Micro LED green, Four Microphones, BLE 5.4, IP65, "Just 36 grams", up to 2 days, ~2 m; FAQ "How should I clean my Even G2 glasses?" (alcohol- and fragrance-free lens wipes or a damp microfiber cloth; mild soapy water or lens cleaning solution on the cloth; no alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners, rinsing or submerging; prohibited cleaning voids the warranty); read with curl 2026-12-04, re-read by cycle-2 verifier A)
137. https://www.evenrealities.com/products/g2-a (schema.org Offer 599 USD InStock, priceValidUntil 2026-12-31; additionalProperty "Display Resolution 640×400", IP65; read with curl 2026-12-04)
138. https://www.evenrealities.com/products/g1-a and https://www.evenrealities.com/products/g1-b (schema.org Offers: G1 A Grey 599 / 749 USD, G1 A Brown and Green 499 / 658 USD, G1 B 599 / 749 USD (without prescription / single vision), all OutOfStock; /products/g1 redirects to the G2 frame selection; both pages say "Even G1 is no longer available for purchase" (re-read by cycle-2 verifier A); read with curl 2026-12-04)
139. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/README.md, .../LICENSE and .../docs/enterprise/enterprise-android-sdk.md (Apache 2.0; iOS 0.1.0-beta.15, Android 0.1.0-beta.14; 576×288 canvas and container limits; read 2026-12-04)
140. https://raw.githubusercontent.com/even-realities/EvenDemoApp/HEAD/README.md (official G1 demo app and BLE protocol: dual BLE, 1-bit 576×136 BMP, text width 488 px; read 2026-12-04)
141. https://www.xreal.com/us/1s (XREAL 1S page and product compare table: 1S $449.00, 82 g, 700 nits, 52°, 154" at 4 m, 120 Hz; One Pro $599.00, 87 g, 700 nits, 57°, 171" at 4 m; read with curl 2026-12-04). https://www.xreal.com/us/one-pro footnote 2: "This data represents the screen size equivalent to a projection from a 4-meter distance" (re-read by cycle-2 verifier A)
142. https://www.xreal.com/us/1-pro-plus (X Prism 57°, 1,200 nits peak, 1080p per eye, 120 Hz; no price shown; read with curl 2026-12-04)
143. https://www.xreal.com/us/eye (12 MP camera, "Weighs only 1.35g"; read with curl 2026-12-04)
144. https://www.xreal.com/us/aura (spec sheet: X Prism 70°, 1920×1200, 1050 nits, 32 PPD, 95 g glasses, 265 g puck, 4,455 mAh / 34.84 Wh, 48 TOPS; launch offer $1,099 / $1,299; read with curl 2026-12-04)
145. https://global.rokid.com/products/rokid-glasses (Specifications: 49 g, binocular Micro LED waveguide, single green, 30°, 1500 nits, 480 x 640, 12 MP IMX681 F2.25, 109°, 4 mics, 210 mAh, IPX4; schema.org 699.00 USD OutOfStock; EU listing https://global.rokid.com/products/eu-rokid-glasses-with-display InStock; FAQ "about 8-10 hours of daily use"; read with curl 2026-12-04, re-read by cycle-2 verifier A)
146. https://global.rokid.com/products/rokid-max-2-ar-glasses and https://global.rokid.com/products/rokid-ar-spatial (Max 2 alone 179 / 199 USD OutOfStock; AR Spatial bundle with Station 2 359 USD available; catalogue https://global.rokid.com/products.json; read with curl 2026-12-04)
147. https://global.rokid.com/blogs/max-2 (Rokid's Max 2 FAQ, entries dated 2024-06-20): .../what-is-the-display-resolution-of-the-rokid-max-2 ("The default resolution of max and max2 is 1920*1080, and it can reach 1920*1200 when connected to station 2"; "1920*1200 Pixels per eye"), .../1-what-difference-this-new-fov-makes-compared-to-other-products ("Rokid Max 2 has 50 degree of Fov"), .../what-is-the-refresh-rate-of-the-rokid-max-2 ("up to 120Hz (adjustable between 60 Hz and 120 Hz)"; "Max 2 + Station 2 would be a global 90Hz refresh rate"), .../what-the-improvements-are-in-the-rokid-max-2-glasses ("Max2 and Max have identical display capabilities") and .../the-rokid-max-2-had-electrocromatoc-dimming-or-just-the-cap-like-the-rokid-max (no dimming; "The package comes with a blackout cover"); no brightness figure; read with curl 2026-12-04 by cycle-2 verifier A
148. https://www.evenrealities.com/prescription-smart-glasses ("98% light transmission" for the prescription lens fused with the display waveguide) and https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (re-read: dateline November 10, 2026; "our servers are not part of the runtime connection between your app and the glasses. Device licenses are verified locally on the glasses themselves"; "Each registered developer account includes three free device licenses for development and testing"); read with curl 2026-12-04 by cycle-2 verifier A

Sources added by verifier B (numbered from 201 so they cannot collide with verifier A's additions; all read with curl 2026-12-04):

201. https://www.vuzix.com/pages/smart-glasses (target of the 301 from https://www.vuzix.com/products/z100-smart-glasses; lists LX1 and M400 only), https://www.vuzix.com/sitemap.xml (products sitemap: no Z100 glasses, only the Z100 charging cable) and https://www.vuzix.com/search?q=z100 (one product: Z100 USB-A magnetic charging cable, $29.99)
202. https://wearables.developer.meta.com/docs/develop/dat/getting-started-toolkit/ (supported devices; iOS 17.2+, Android 10+) and https://wearables.developer.meta.com/docs/develop/dat/version-dependencies/ (releases 1.1.0 back to 0.3.0; 1.1.0 needs Meta AI app V292 and glasses firmware V130)
203. https://wearables.developer.meta.com/docs/develop/dat/streaming/ (updated Nov 27, 2026: tiers, 2/7/15/24/30 fps, Bluetooth Classic ladder, never below 15 fps), https://wearables.developer.meta.com/docs/develop/dat/camera-stream-processing/ (9:16 crop, distortion correction, stabilisation, HEVC, no intrinsics), https://wearables.developer.meta.com/docs/develop/dat/camera-capture/ (photo FULL 4032 x 3024, beta, not publishable) and https://wearables.developer.meta.com/docs/develop/dat/microphones-and-speakers/ (HFP 16 or 8 kHz; beta in-stream PCM)
204. https://wearables.developer.meta.com/docs/develop/webapps (capabilities list), https://wearables.developer.meta.com/docs/develop/webapps/build/ ("600 × 600 additive-light display") and https://wearables.developer.meta.com/docs/develop/webapps/setup/ (Meta AI app v272+; developer verification from 2026-12-09)
205. https://docs.brilliant.xyz/frame/hardware/ (Frame: 0.23" micro OLED, 640x400, prism, 20° FOV, OV09734 1280x720 cropped to 720x720, nRF52840, CrossLink-NX FPGA, one ICS-41351 mic, 210 mAh)
206. https://docs.brilliant.xyz/halo/hardware/ (Halo: 0.2" VGA020 OLEDoS 640x480, 256x256 drawable, panel peak 5,000 nits; PAG7982J1 640x480 global shutter, 81.2° H; dual T5838 mics; stereo bone conduction; Alif Balletto B1; BLE 5.3; 300 mAh)
207. https://raw.githubusercontent.com/Mentra-Community/MentraOS/HEAD/README.md (Apache 2.0; "Officially supported: Mentra Live and Even Realities G2"; support for G1, Z100 and Mach1 ended)
208. https://docs.mentraglass.com/llms.txt and the pages it lists: bluetooth-sdk/overview.md, bluetooth-sdk/camera-streaming.md (FOV 62-118, RTMP/SRT/WHIP to your own ingest), bluetooth-sdk/hardware.md, app-devs/core-concepts/stream.md (managed SRT about 10-20 s, WHIP sub-second via phone relay, direct streaming), app-devs/core-concepts/camera/photos.md
209. https://docs.brilliant.xyz/halo/halo-sdk-python/ (brilliant-ble over Bleak; brilliant-msg RxPhoto, RxAudio, RxIMU)
210. https://wearables.developer.meta.com/docs/develop/dat/permissions-requests/ (one third-party app registered at a time in Developer Mode) and https://wearables.developer.meta.com/docs/develop/dat/set-up-release-channels (one private invite-only Beta channel per integration)
211. https://www.evenrealities.com/en-PL/blogs/even-insider/the-unfinished-glasses (Even Insider, 2026-08-07: Even Hub opened March 2026; display 576 by 288, monochrome green; apps run sandboxed on the phone inside the Even Realities app; TypeScript SDK; .ehpk)
212. https://registry.npmjs.org/@evenrealities/even_hub_sdk and the 0.0.16 tarball (MIT; README: 1 to 12 containers, at most 8 text; zOrderIndex added in 0.0.12; dist/index.d.ts: Image_Object max_count 4, Text_Object max_count 8, image 20-288 x 20-144, text brightness 0-4)
213. https://pmc.ncbi.nlm.nih.gov/articles/PMC8546092/ (Xiong et al. 2021, "Augmented reality and virtual reality displays: emerging technologies and future perspectives", read through the PMC OAI API; describes birdbath optics, no transmittance figure)
214. https://raw.githubusercontent.com/Vuzix/ultralite-sdk-android/HEAD/README.md (Ultralite SDK for Android 12+, JitPack; text, notifications and images to the Z100)

Sources added by cycle-2 verifier B (numbered from 221 so they cannot collide with verifier A's additions; all read with curl 2026-12-04):

221. https://www.evenrealities.com/smart-glasses FAQ "Usage & care" ("How should I clean my Even G2 glasses?": alcohol- and fragrance-free lens wipes or a damp microfiber cloth; mild soapy water or lens cleaning solution on the cloth; no alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners, rinsing or submerging; prohibited cleaning voids the warranty; IP65 "under laboratory test conditions"), the spec block "Resolution 640*350" on /smart-glasses, /en-GB/, /de-DE/ and /ja-JP/smart-glasses, and https://www.evenrealities.com/products/g2-b (schema.org 599 USD InStock; "Display Resolution 640×400 (100% increase from Even G1)", as on /products/g2-a)
222. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/native/protocol/evenhub_commands.json (shared command contract: xPosition 0..576, yPosition 0..288, width 1..576, height 1..288, image 20..288 x 20..144, textColor 0..4) and .../docs/enterprise/enterprise-ios-sdk.md (borderColor 0...15, textColor 0...4; no bit depth stated)
223. https://www.evenrealities.com/products/r1 (schema.org Offer 249 USD InStock) and https://www.evenrealities.com/products/g2-clip-and-pouch (schema.org lowPrice 99, highPrice 149 USD, InStock)
224. https://wearables.developer.meta.com/docs/develop/dat/display-overview/ (updated Nov 5, 2026: DAT display integrations for Meta Ray-Ban Display; FlexBox, Text, Image, Button, Icon, Video components serialised to the glasses over Bluetooth; user-started sessions with exclusive display control; "The display resolution is 600x600"; videos under 400 px per side and 70,000 px)
225. https://wearables.developer.meta.com/docs/develop/webapps/build/overview/ (updated Dec 2, 2026; /webapps/build/ redirects here: "The device has a 600 × 600 additive-light display"), .../webapps/build/display-and-layout/ (Sep 19, 2026: 600 × 600 as a validation target; intentional scrolling, one scroll owner per axis), .../webapps/build/input-and-navigation/ (Sep 27, 2026: touchpad and Neural Band arrive as ArrowUp/Down/Left/Right and Enter) and .../webapps/build/sensors-and-location/ (Sep 19, 2026: DeviceMotionEvent acceleration m/s², rotation rate deg/s, interval; DeviceOrientationEvent; one sensor permission)
226. https://www.vuzix.com/pages/vuzix-ultralite-oem-platform (Ultralite Pro, Color, Audio and HUD OEM platforms; HUD: 38 g, MI-30 single monochrome waveguide, single microLED projector, no camera, no audio, up to 48 hours; the Z100 is not named)
227. Qiao et al. 2026, "Wide-FOV Single-Layer 2D Pupil-Expansion Geometric Array Waveguide for Augmented Reality Near-Eye Displays: Design, Fabrication, and Verification", Nanophotonics 15, e70365, doi 10.1002/nap2.70365 (Crossref metadata checked), full text via the PMC OAI API, PMC13824650 (birdbath: "large volume and low transmittance", no number; geometric array waveguides "over 85%"; prototype 86%)
228. https://docs.mentraglass.com/bluetooth-sdk/hardware.md (Mentra Live: "Camera: 1080p with streaming support", microphone, speaker, buttons, RGB and white privacy LEDs, Wi-Fi; no MP, mass or mic count)

## Verification log (verifier B, 2026-12-04)

Scope: data records even-realities-g2 to stat-birdbath-transmittance (second half of data/cots-display-glasses.yaml), skipping the fields designs cite and the records verifier A had already reworked (even-realities-g2, even-realities-g2-enterprise-sdk), then the note's tables without a record (F4 extra rows, F6, F7, F8, shortlist). Web searches used: 5 of 10. Vendor hosts read: wearables.developer.meta.com, docs.brilliant.xyz, docs.mentraglass.com, www.vuzix.com, www.evenrealities.com, raw.githubusercontent.com, registry.npmjs.org, pmc.ncbi.nlm.nih.gov. Refused or unresolvable: www.meta.com, developers.meta.com, ir.vuzix.com, brilliant.xyz, mentraglass.com, hub.evenrealities.com; review sites (Tom's Guide, UploadVR, Engadget, Notebookcheck, 9to5google, retailers) are not on the proxy allowlist, so values sourced only there stay `UNVERIFIED`.

Corrected:
- `mentraos.supported_glasses`: was Mentra Live, Mach1, Vuzix Z100, Even G1, Even G2; now Mentra Live and Even G2 only (support for the others ended) [207].
- `mentra-live.camera_hfov_deg`: was 119 `CONFLICT` 112; now 118, the widest settable FOV (axis not stated) [208]. F6 rows recomputed (9.8 px instead of 9.7 for the Mentra still).
- `mentra-live` runtime path: was "phone app + Mentra cloud"; the Bluetooth SDK drives the glasses from your own Android/iOS/macOS app and streams to your own endpoint [208]. `stream_res` 1280x720 downgraded to `UNVERIFIED` (only a recording-defaults example remains).
- `meta-wearables-dat.audio_in_khz`: was 8 `UNVERIFIED`; now [8, 16] (HFP, negotiated) [203]. Current DAT release is 1.1.0, not 1.0 [202]. The one-app limit applies in Developer Mode [210].
- `meta-ray-ban-display.raw_camera_access`: was "compressed over BT/Wi-Fi"; the stream is HEVC over Bluetooth Classic, and a beta full-sensor photo (4032 x 3024) exists but cannot be published yet [203].
- `vuzix-z100.availability`: was shipping; now unknown, the Z100 is gone from the vendor store [201]. `runtime_h` downgraded to `UNVERIFIED` (its source page is gone).
- `brilliant-labs-frame.availability`: was shipping; now unknown (store refused; search extracts say sold out).
- `even-hub-sdk.grey_levels`: tag null downgraded to `UNVERIFIED` (hub docs refused; npm SDK text brightness is 0-4). Store opening resolved to March 2026 from the vendor [211].
- F6 INMO row: 11.1 → 11.0 px (arithmetic).

Confirmed (src now a page read on 2026-12-04): Frame optics, monocular, 640x400, 20°, 720 camera rows [205]; Halo panel 0.2", 2 mics [206]; Meta Display 600x600 [204]; DAT tiers, fps set, 15 fps floor, 600x600 viewport [203][204]; Ray-Ban Meta Gen 2 12 MP and 3024x4032 stills (DAT FULL photo) [203]; Even Hub canvas 576x288 [211], 4 image / 8 text containers and $0 (public MIT npm package) [212]; MentraOS price 0 (Apache 2.0) [207].

Not reachable (kept `UNVERIFIED` or tag unchanged, reason appended to src): Meta Display luminance, mass, runtime, camera FOV and price; Ray-Ban Meta Gen 3 price and specs; Mentra Live price, MP, mass, mics; Frame mass and price; Halo runtime, mass and price (299 `CONFLICT` 349 / 399); Vuzix Z100 optics, resolution, FOV, mass; Halliday G2; Snap Specs; Samsung Intelligent Eyewear; birdbath transmittance and efficiency (no primary figure found [213]).

### Values cited elsewhere that changed

None. The only record in this half cited outside this note is `even-hub-sdk` (designs/lofi/design.md, A-fallback row: canvas 576 x 288 and the $0 SDK price); both values are unchanged and now cite pages that were read. A fact relevant to that row's open question Q1: Even's own post says Even Hub apps run sandboxed on the phone inside the Even Realities app [211], so the Even consumer app is in the runtime path of the fallback. design.md option D cites `brilliant-labs-frame` for 640 x 400, 20° and monocular as `UNVERIFIED`; those are now confirmed from the vendor hardware docs [205], unchanged in value, and the record's availability is now unknown.

## Verification log (2026-12-04)

Audit of the two verifier passes above (verifier A: Even, XREAL, Rokid records; verifier B: the rest). Auditor role; web searches used: 0 of 6. Every sampled source was re-read with curl on 2026-12-04 (hosts: www.evenrealities.com, raw.githubusercontent.com, registry.npmjs.org, www.xreal.com, global.rokid.com, www.vuzix.com, wearables.developer.meta.com, docs.mentraglass.com, docs.brilliant.xyz). A spot check on the same day confirmed that the hosts the verifiers called unreachable (www.viture.com, hub.evenrealities.com, us.shop.xreal.com, www.notebookcheck.net, vrarwiki.com, brilliant.xyz, mentraglass.com, www.meta.com, developers.meta.com, ir.vuzix.com, www.rayneo.com, www.inmoxr.com, docs.xreal.com, support.evenrealities.com, www.rokid.com) return no response through the proxy.

### Counts by outcome (96 verifier checks)

| Outcome | Count |
|---|---|
| confirmed | 44 |
| corrected | 22 |
| unreachable | 26 |
| not_found | 4 |

### Sample audited: 56 of the 66 confirmed or corrected checks

Chosen to cover every value that designs or other data files cite (designs/lofi/params.yaml and bom.csv: `even-realities-g2` price, FOV, luminance, mass, resolution `CONFLICT`; design.md: `even-realities-g2-enterprise-sdk` free licences and vendor cloud, `even-hub-sdk`, `rokid-glasses`, `brilliant-labs-frame`; data/display-human-factors.yaml: `xreal-one-pro.virtual_image_m`), then every correction.

| Checks (record.field) | Re-read source | Result |
|---|---|---|
| even-realities-g2 price 599 InStock, shipping 15 USD; IP65; 640×400 schema property; "15% lighter than G1" | /products/g2-a schema.org [137] | upheld |
| even-realities-g2 FoV 27.5, 1,200 nits, 36 g, 60 Hz, passthrough 98%, about 2 m, four mics, up to 2 days, waveguide/micro LED/green/binocular, 640*350 | /smart-glasses spec block and FAQ [136] | upheld, except "4-bit" in `optics` (below) |
| even-realities-g2 576×288 `CONFLICT` | enterprise Android SDK doc container schema [139] | upheld |
| even-realities-g2-enterprise-sdk: no Even server at runtime, licences checked on glasses, three free development licences, 2026-11-10 | vendor blog [58] | upheld |
| even-realities-g2-enterprise-sdk: Apache 2.0, iOS beta.15 / Android beta.14 | GitHub README and LICENSE [139] | upheld |
| even-realities-g1 640*200, 25°, 1,000 nits, 20 Hz, 98%, two mics, BLE 5.2, 1.5 days, about 2 m, R1 G2-only | /en-GB/g1 [64] | upheld |
| even-realities-g1 availability unknown (all offers OutOfStock; /products/g1 301 to the G2 frame selection) | /products/g1-a, /products/g1-b [138] | upheld |
| even-realities-g1 price "599; every offer 599/749; 499 cut stays `UNVERIFIED`" | /products/g1-a, /products/g1-b [138] | **wrong**: G1 A Brown and Green are listed at 499 (658 with single-vision lenses); fixed |
| even-realities-g1 SDK note (official demo app: dual BLE, 1-bit 576×136 BMP, 488 px text width, LC3) | EvenDemoApp README [140] | upheld |
| even-hub-sdk canvas 576×288, March 2026 store, 4 image / 8 text containers, MIT 0.0.16, price 0 | Even Insider post [211]; npm tarball [212] | upheld |
| xreal-1s 449, 82 g, 700 nits, 52°, 120 Hz, 1200P | /us/1s page and compare-table JSON [141] | upheld |
| xreal-one-pro 599, 87 g, 700 nits, 57°, 171" at 4 m, 120 Hz, 0.55" Sony micro-OLED | /us/1s compare table [141]; /us/one-pro meta description | upheld |
| xreal-1-pro-plus X Prism 57°, 1,200 nits, 1080p per eye, 120 Hz | /us/1-pro-plus [142] | upheld |
| xreal-eye 1.35 g (was 1.5), 12 MP | /us/eye [143] | upheld |
| xreal-aura 1,099 / 1,279 launch offer, 1,050 nits, 265 g puck, 34.84 Wh, 48 TOPS, 95 g, 1920×1200, 70°, 120 Hz, 32 ppd | /us/aura spec sheet [144] | upheld |
| rokid-max-2 359 (AR Spatial = Max 2 + Station 2, available); glasses alone 179/199 not available | Shopify product JSON for both pages [146] | upheld |
| rokid-glasses 699 (US not available, EU available), 480 x 640, 30°, 1,500 nits, 49 g, 12 MP IMX681, 109°, 3K30, 4 mics, 2 GB, IPX4 | product page specifications and Shopify JSON [145] | upheld |
| vuzix-z100 availability unknown; MentraOS support ended | 301 to /pages/smart-glasses (LX1, M400 only), store search [201]; MentraOS README [207] | upheld |
| mentraos supported glasses (Live and G2 only) | MentraOS README [207] | upheld |
| mentra-live FOV 62-118 (presets 82/102/118); RTMP/SRT/WHIP to own ingest; 1280x720 only as a recording-defaults example | camera-streaming.md [208] | upheld |
| meta-wearables-dat tiers 720x1280 / 504x896 / 360x640, fps 2/7/15/24/30, never below 15 fps, Bluetooth Classic, updated Nov 27, 2026; HFP 16 or 8 kHz; device list without Gen 3; iOS 17.2+ / Android 10+; developer verification from December 9, 2026; Meta AI app v272+ | streaming, microphones-and-speakers, getting-started-toolkit and webapps/setup pages [202][203][204] | upheld |
| brilliant-labs-frame 0.23" micro OLED + prism, 640x400, 20°, 1280x720 cropped to 720x720; brilliant-labs-halo 0.2" panel, stereo (dual T5838) mics, no display FOV | docs.brilliant.xyz hardware pages [205][206] | upheld |
| F6 INMO 11.0 px and Mentra 118° / 9.8 px | arithmetic (4608/120 × 0.2865 = 11.0; 4032/118 × 0.2865 = 9.8; 1280/118 × 0.2865 = 3.1) | upheld |

Result: 54 of 56 upheld, 2 fixed:

1. `even-realities-g1` price: the vendor schema lists 499 USD for the G1 A in Brown and Green (658 with single-vision lenses) next to 599 / 749 for Grey and for the G1 B, all out of stock. `price_usd` stays 599 (G1 B and Grey G1 A). `price_src`, notes, the F1 row and source [138] now give both prices, and the "499 cut `UNVERIFIED`" note is removed: it was a colour difference, not a cut.
2. `even-realities-g2.optics`: the verifier moved the src from Tom's Guide to the vendor spec block and justified "4-bit" by the enterprise SDK's border colour 0-15. The vendor pages do not state a bit depth. The SDKs give border colour 0-15, text brightness 0-4 and an image result named `imageToGray4Failed` [212], which does not say whether Gray4 means 4 bits or 4 levels. `optics` is now "microLED + waveguide (green)" (vendor), and the depth moved to a new spec `grey_bits: 4` tagged `UNVERIFIED` (Tom's Guide, recalled). The Summary, F1, shortlist and Implications now say "4-bit `UNVERIFIED`". No design or data file cites the G2 grey depth.

Also fixed (stale text that the verifiers' own findings contradict): the G1 record notes and the F3 G1 row still said "supported by MentraOS", though the MentraOS README says G1 support has ended [207]. Shortlist rank 2 still said "one third-party app at a time `UNVERIFIED`", though [210] confirms it for Developer Mode. The method note now points to the verification passes.

### Values cited elsewhere that changed

None. The values designs cite (`even-realities-g2` price 599, FoV 27.5, 1,200 nits, 36 g, 576x288 `CONFLICT`; enterprise SDK three free licences and no vendor cloud at runtime; `even-hub-sdk` canvas and $0; `rokid-glasses`; `brilliant-labs-frame`) and `xreal-one-pro.virtual_image_m` 4 `CONFLICT` (data/display-human-factors.yaml) all re-read correctly and are unchanged.

### Hosts the verifiers wanted (open question: allow them on the proxy)

- www.viture.com: VITURE Luma, Luma Pro, Luma Ultra and The Beast specs (nits, resolution, mass), prices, camera SDK
- www.rayneo.com and rayneo.gitbook.io: RayNeo Air 4 Pro FOV and virtual image, X3 Pro price, the X3 Pro Unity "sharecamera" camera API page
- www.inmoxr.com: INMO Air 3 FOV, mass (48 vs 135 g), price, runtime
- us.shop.xreal.com: XREAL 1 Pro+ price, Eye $99 and the $648 bundle, stock status
- docs.xreal.com, developer.xreal.com, tutorials.xreal.com: XREAL Eye RGB camera API (`XREALRGBCameraTexture`, YUV_420_888), Eye aperture, FOV and video mode
- hub.evenrealities.com: Even Hub display guide (576x288, 16 grey levels / 4-bit, container limits for the consumer SDK)
- support.evenrealities.com: Even G2 battery mAh / Wh
- www.rokid.com and developer.aliyun.com: Rokid Glasses 2 specs; CXR-M continuous camera stream
- vrarwiki.com: Rokid Max 2 display specs, Even G1 mass
- notebookcheck.net / www.notebookcheck.net: Rokid Glasses runtime, Even G2 0.744 Wh battery, Halo 14 h runtime
- www.meta.com: Meta Ray-Ban Display and Ray-Ban Meta Gen 2 / Gen 3 current US price, stock, mass, brightness, battery
- developers.meta.com: DAT FAQ (pricing, publishing and region limits)
- ir.vuzix.com: Vuzix 10-K and press releases (Z100 end-of-life status, mass 35 g)
- brilliant.xyz: Frame and Halo current price and stock; the Halo $299 / $349 / $399 conflict
- mentraglass.com: Mentra Live price ($299 vs $449), camera MP, mass, mic count
- www.snap.com or developers.snap.com: Snap Specs FOV, mass, runtime

### What remains `UNVERIFIED` (47 specs in 22 records), `CONFLICT` (13) and `ASSUMED` (4)

- `UNVERIFIED`: xreal-1s mic_count; viture-luma luminance; viture-luma-pro resolution, luminance, mass; viture-the-beast luminance; rayneo-air-4-pro virtual_image_m; rokid-max-2 resolution, FOV, luminance; rokid-glasses runtime_h, raw_camera_access; rokid-glasses-2 FOV, luminance, mic_count; inmo-air-3 FOV, runtime_h; even-realities-g1 mass_g; even-realities-g2 grey_bits (new), battery_wh; even-hub-sdk grey_levels; vuzix-z100 optics, binocular, resolution, FOV, runtime_h; meta-ray-ban-display luminance, runtime_h, camera_hfov_deg; ray-ban-meta-gen-3 camera_mp, runtime_h; mentra-live camera_mp, stream_res, mass_g, mic_count; brilliant-labs-frame mass_g; brilliant-labs-halo mass_g; halliday-g2 binocular; snap-specs-2026 FOV, mass_g; samsung-intelligent-eyewear camera_mp, runtime_h; stat-birdbath-transmittance transmittance, panel_to_eye_efficiency.
- `CONFLICT`: xreal-one-pro virtual_image_m (4 m vendor vs 6 m heise); xreal-eye camera_fps; viture-luma-ultra luminance; rayneo-air-4-pro FOV; rokid-glasses-2 resolution; rayneo-x3-pro runtime_h; inmo-air-3 mass_g; even-realities-g2 resolution (576x288 SDK vs 640x350 / 640x400 marketing); vuzix-z100 mass_g; meta-ray-ban-display mass_g; snap-specs-2026 runtime_h.
- `ASSUMED`: xreal-1s optics and transmittance; rayneo-air-4-pro optics; rokid-max-2 optics.
- Prices not re-read (sources unreachable): XREAL 1 Pro+ 599, XREAL Eye 99, VITURE (all four), RayNeo Air 4 Pro 299 and X3 Pro 1,169, INMO Air 3 799, Meta Ray-Ban Display 799, Ray-Ban Meta Gen 3 449 and Gen 2 379, Mentra Live 299 `CONFLICT` 449, Brilliant Frame 349, Halo 299 `CONFLICT` 349 / 399, Vuzix Z100 499.99 (product page gone), Halliday G2, Snap Specs, Samsung Intelligent Eyewear.

## Verification log (cycle 2, verifier A, 2026-12-04)

Scope: every value designs cite (`even-realities-g2` FoV, luminance, mass and the G2 A price in designs/lofi/params.yaml and bom.csv), the B-38 display items (G2 resolution, transmittance, virtual image, IP rating, refresh, price page, cleaning terms; enterprise SDK vendor-cloud and free licences; Rokid Glasses FOV and resolution), then the first-half records xreal-1s to even-realities-g1. Web searches used: 1 of 10. Hosts read with curl: www.evenrealities.com, raw.githubusercontent.com, registry.npmjs.org, www.xreal.com, global.rokid.com. Refused by the proxy on 2026-12-04: support.evenrealities.com, even-support-com.zendesk.com, hub.evenrealities.com, www.viture.com, www.rayneo.com, uk.rayneo.com, www.inmoxr.com, vrarwiki.com, www.notebookcheck.net, us.shop.xreal.com, docs.xreal.com, tutorials.xreal.com, www.tomshardware.com, www.rokid.com, developer.aliyun.com.

Confirmed (page re-read): G2 price 599 InStock and 640×400 schema property [137]; FoV 27.5, 1,200 nits, 36 g, 60 Hz, IP65, about 2 m, passthrough 98%, 640*350 in four locales [136]; "98% light transmission" [148]; 576x288 canvas and display [139][211]; enterprise SDK date, BLE-direct, no Even server at runtime, three free development licences [148], Apache 2.0, iOS beta.15 / Android beta.14 [139]; Rokid Glasses 480 x 640, 30°, 1,500 nits, 49 g, 699 (US out of stock, EU in stock) [145]; XREAL 1S, One Pro, 1 Pro+, Eye and Aura vendor figures [141]-[144]; Rokid Max 2 prices [146]; Even G1 spec block, prices and offers [64][138].

Corrected:
- `rokid-max-2` resolution 1920x1200, binocular and 50° now cite Rokid's Max 2 FAQ (were vrarwiki, `UNVERIFIED`); refresh: was "120 Hz vs 90 Hz `CONFLICT`", now `refresh_hz` 120 (60-120 Hz to any host; 90 Hz global with Station 2) [147].
- `rokid-glasses.runtime_h` 8: now cites the vendor FAQ "about 8-10 hours of daily use" (was Notebookcheck, `UNVERIFIED`) [145].
- `even-realities-g1.availability`: was unknown ("no discontinuation notice was found"); now discontinued: "Even G1 is no longer available for purchase" [138].
- `xreal-one-pro.virtual_image_m` stays 4 `CONFLICT`, but XREAL's footnote shows that 4 m is the screen-size convention, not a stated image distance [141].

Settled by verifier B in the same pass and upheld here: G2 resolution 576x288 (tag CONFLICT removed; the marketing figures 640x350 and 640x400 still disagree) and the new `alcohol_wipe_permitted: false` spec. Cleaning answer for LoFi R-SAF-2: Even's care FAQ permits only alcohol- and fragrance-free lens wipes, a damp microfiber cloth, or mild soapy water / lens cleaning solution on the cloth; it forbids alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners, rinsing and submerging, and names no disinfectant [136]. R-SAF-2 stays a fail for the bare G2.

Not reachable (kept as tagged): xreal-1s mic_count (vendor says only "Multi-microphone array layout"); xreal-1-pro-plus and xreal-eye prices; xreal-eye aperture and video mode; all VITURE, RayNeo, INMO and Rokid Glasses 2 values; rokid-max-2 luminance (no vendor figure on global.rokid.com) and mass; rokid-glasses raw_camera_access (developer.aliyun.com refused); even-realities-g1 mass; even-realities-g2 grey_bits and battery_wh.

Design citations: values unchanged. designs/lofi/params.yaml (display block comment) still says the record "tags these CONFLICT"; the record now tags res_h_px / res_v_px 576 / 288 with no tag. The cited values (576, 288, 27.5, 1,200, 36, 599) are unchanged.

## Verification log (cycle 2, verifier B, 2026-12-04)

Scope: the B-38 display items (G2 resolution, transmittance, virtual image, IP rating, refresh, price page, cleaning terms; enterprise SDK vendor cloud and free licences; Rokid Glasses FOV and resolution), then the second half of data/cots-display-glasses.yaml (even-realities-g2 to stat-birdbath-transmittance), then the note's rows without a record (F4 extra rows, F5 Input, F8, shortlist rank 2). Web searches used: 4 of 10. Hosts read with curl: www.evenrealities.com (with curl's default user agent; a browser user agent gets a bot check), raw.githubusercontent.com, registry.npmjs.org, global.rokid.com, wearables.developer.meta.com, docs.mentraglass.com, docs.brilliant.xyz, www.vuzix.com, pmc.ncbi.nlm.nih.gov, api.crossref.org. Refused by the proxy on 2026-12-04: support.evenrealities.com and even-support-com.zendesk.com (Even's Help Center, which a search shows has a "How to Clean Your Lens and Frame" article), hub.evenrealities.com, www.meta.com, brilliant.xyz, mentraglass.com, communityforums.atmeta.com, uploadvr.com, www.ifixit.com, vrarwiki.com, techcrunch.com, www.engadget.com, www.snap.com, developers.snap.com, android-developers.googleblog.com; dl.acm.org answered 403 (bot check).

Settled or corrected:
- `even-realities-g2.res_h_px` / `res_v_px` 576 / 288: tag `CONFLICT` removed. The addressable display is 576x288 in Even's own developer post [211], the enterprise SDK container schema [139] and the shared protocol contract [222]. The two marketing figures still disagree: 640x350 in the visible spec block in four locales and 640×400 only in the schema.org data of /products/g2-a and /products/g2-b [221]. Neither is drawable, so the record keeps 576x288.
- New spec `even-realities-g2.alcohol_wipe_permitted: false` [221]. The R-SAF-2 answer: Even's care FAQ permits only alcohol- and fragrance-free lens wipes, a slightly damp microfiber cloth, or mild soapy water / lens cleaning solution applied to the cloth. It forbids alcohol, bleach, acetone, corrosive solvents, steam, ultrasonic cleaners, rinsing and submerging, and liquid damage from prohibited cleaning voids the warranty. No disinfectant is named as permitted. The Help Center care article could not be read (host refused).
- `even-realities-g2` accessories: R1 249 USD confirmed; the clip was "$99" (review) and is now G2 Clip & Pouch 99 to 149 USD [223].
- `meta-ray-ban-display` and `meta-wearables-dat`: earlier passes said third-party display was "only via Web Apps". DAT now also has display integrations (native layouts rendered on the glasses at 600x600) [224]. F3, F4 and shortlist rank 2 are updated. The 600x600 sources now cite the DAT display page, plus the Web Apps page at its new URL (/webapps/build/ redirects to /webapps/build/overview/) [225].
- F4 Display row: was "no scrolling (not re-read)". Meta's layout guide allows intentional scrolling [225].
- F4 Raw IMU row: was "not offered". Web Apps get DeviceMotionEvent (acceleration in m/s², rotation rate in deg/s) and DeviceOrientationEvent behind one permission [225].
- F3 Vuzix row: runtime 48 h now `UNVERIFIED`, matching the record (its source page is gone [201]).

Confirmed (page re-read 2026-12-04):
- Even G2 [221][137]: transmittance 0.98 ("Passthrough 98%", four locales); virtual image about 2 m (FAQ); IP65 (spec block, FAQ, schema.org); 60 Hz; price 599 USD InStock on /products/g2-a, and the same on /products/g2-b.
- Enterprise SDK [148]: dateline November 10, 2026; "connects to the glasses directly over Bluetooth"; Flutter / iOS / Android; "our servers are not part of the runtime connection"; "three free device licenses". Apache 2.0, iOS beta.15 and Android beta.14 [139].
- Rokid Glasses [145]: "Field of view 30°" and "Display resolution 480 x 640", the only display figures on the page (109° is the camera). The EU listing gives the same.
- Even Hub: 576 by 288 [211].
- DAT [202][203]: 1.1.0 is still the newest release in the version table (updated Nov 27, 2026); device list without Gen 3; stream tiers and the 2/7/15/24/30 fps set (Nov 27, 2026); FULL photo 4032 × 3024, still beta and not publishable (page updated Dec 4, 2026).
- MentraOS supports Mentra Live and Even G2 only [207].
- Mentra Live FOV 62 to 118 [208].
- Brilliant Frame 640x400, 20°, prism [205]; Halo camera 81.2° H [206].

Not found on reachable primary pages:
- `even-realities-g2.grey_bits` and `even-hub-sdk.grey_levels`: the Android and iOS SDK guides and the protocol contract give borderColor 0-15 and textColor 0-4 but no bit depth [222].
- Mentra Live MP, mass and mic count: the vendor docs say only "Camera: 1080p" [228].
- Frame mass; Halo mass and runtime: not in the hardware docs.
- Birdbath transmittance and efficiency: Qiao et al. 2026 [227] give no number.

Unreachable (kept as tagged):
- `even-realities-g2.battery_wh`
- Meta Ray-Ban Display luminance, mass, runtime, camera FOV and price; optics, ppd and FOV still rest on UploadVR (tag null, not re-read: host refused)
- Ray-Ban Meta Gen 3 and Gen 2 price, Gen 2 FOV
- Mentra Live price (299 `CONFLICT` 449)
- Frame and Halo prices
- Vuzix Z100 optics, resolution, FOV, mass and runtime; the vendor OEM page [226] does not name the Z100
- Halliday G1/G2, Snap Specs, Samsung Intelligent Eyewear
- F7 Android XR display glasses; F8 Meta waveguide 5% mirror and diffractive 97%

### Values cited elsewhere that changed

No cited value changed. One design comment is now stale: designs/lofi/params.yaml, in the comment above `display.res_h_px`, says data/cots-display-glasses.yaml#even-realities-g2 "tags these CONFLICT", but the record now has no tag on 576 / 288. The params cite the SDK URL directly, and the value is unchanged. No design or other data file repeats the "display only via Web Apps" claim. data/software-platforms.yaml#meta-wearables-dat-1-1 already lists a DAT `display` module, which agrees with [224].

## Verification log (2026-12-04)

Cycle-2 auditor pass over the two cycle-2 verifier logs above (verifier A: 41 checks; verifier B: 33 checks). Web searches used: 0 of 6. Every sampled source was re-opened with curl on 2026-12-04 from these hosts: www.evenrealities.com (also /en-GB/, /de-DE/, /ja-JP/smart-glasses), raw.githubusercontent.com, global.rokid.com, www.xreal.com, wearables.developer.meta.com, www.vuzix.com, docs.mentraglass.com, pmc.ncbi.nlm.nih.gov and api.crossref.org.

### Counts by outcome (74 verifier checks; several G2 and SDK fields were checked by both verifiers)

| Outcome | Count |
|---|---|
| confirmed | 40 |
| corrected | 9 |
| unreachable | 18 |
| not_found | 7 |

### Sample audited: 42 of the 49 confirmed or corrected checks

The sample takes every value that designs or other data files cite first: designs/lofi/params.yaml (`even-realities-g2` FoV, luminance, mass, the 576x288 canvas and its tag), designs/lofi/bom.csv (G2 A price and shipping; enterprise SDK free licences), designs/lofi/design.md (`even-hub-sdk`, `rokid-glasses`), data/display-human-factors.yaml (`xreal-one-pro.virtual_image_m`) and requirements R-SAF-2 (70% ethanol wipe-down: the G2 cleaning terms). It then takes every correction.

| Checks (record.field) | Re-read source | Result |
|---|---|---|
| even-realities-g2 price 599 USD InStock, priceValidUntil 2026-12-31, shipping 15 USD; /products/g2-b also 599 InStock (bom.csv) | /products/g2-a and /products/g2-b schema.org Offers [137][221] | upheld |
| even-realities-g2 FoV 27.5°, 1,200 nits, 36 g (params.yaml); 60 Hz; passthrough 98%; 640*350 spec block in four locales | /smart-glasses spec block; /en-GB/, /de-DE/ ("27,5°", "1.200 nits", "98 %") and /ja-JP/ ("640 x 350", "1,200ニト") [136][221] | upheld |
| even-realities-g2 res 576 x 288, tag `CONFLICT` removed (params.yaml cites the SDK) | Even Insider 2026-08-07: "The display is 576 by 288 pixels, one color, monochrome green" [211]; Android guide "Bounds must fit the 576×288 canvas" [139]; iOS guide "xPosition + width <= 576"; protocol contract x 0..576, y 0..288 [222]; schema.org "640×400 (100% increase from Even G1)" [137] | upheld. The record value is the addressable canvas, stated by the vendor itself; the two marketing panel figures still disagree with each other and stay in the notes |
| even-realities-g2 transmittance 0.98; "98% light transmission" on the prescription page | /smart-glasses spec block; /prescription-smart-glasses [148] | upheld (vendor figures; method not stated) |
| even-realities-g2 virtual_image_m 2.0 | /smart-glasses FAQ "Notifications are projected approximately 2 meters in front of you" [136] | upheld |
| even-realities-g2 ip_rating IP65 (no `CONFLICT`) | spec block "Water and dust resistance IP65"; FAQ "rated IP65 ... under laboratory test conditions"; schema.org "Water Resistance" IP65 [136][137] | upheld |
| even-realities-g2 alcohol_wipe_permitted false (R-SAF-2) | /smart-glasses FAQ "How should I clean my Even G2 glasses?" [136][221] | upheld: permits "alcohol- and fragrance-free lens cleaning wipes or a slightly damp microfiber cloth", and "mild soapy water or lens cleaning solution" on the cloth; forbids "ultrasonic cleaners, alcohol, bleach, acetone, or corrosive solvents"; "liquid damage caused by prohibited cleaning methods will void the warranty". The page never uses the words disinfect, sanitize, ethanol or isopropyl |
| even-realities-g2 accessories: R1 249 USD InStock; G2 Clip & Pouch 99 to 149 USD InStock (corrected); F5 Input row | /products/r1 and /products/g2-clip-and-pouch schema.org [223] | upheld |
| even-realities-g2-enterprise-sdk: 2026-11-10, BLE direct, Flutter / iOS / Android, no Even server at runtime, licences checked on the glasses, three free development licences (bom.csv) | vendor blog [148] | upheld |
| even-realities-g2-enterprise-sdk: Apache 2.0, iOS 0.1.0-beta.15 / Android 0.1.0-beta.14 | GitHub README and LICENSE [139] | upheld |
| even-hub-sdk canvas 576 / 288 | Even Insider post [211] | upheld |
| even-realities-g1 availability discontinued (corrected) | /products/g1-a and /products/g1-b: "Even G1 is no longer available for purchase" [138] | upheld |
| rokid-glasses 480 x 640, 30°, 1,500 nits, 49 g; EU listing identical | US and [EU] product pages, Specifications [145] | upheld |
| rokid-glasses price 699 (US not available, EU available) | Shopify product JSON for both listings (69900, available false / true) [145] | upheld |
| rokid-glasses runtime_h 8, tag removed (corrected) | product FAQ: "210 mAh battery designed for about 8-10 hours of daily use" [145] | upheld (8 is the low end of a mixed-use figure, as the src says) |
| rokid-max-2 1920 x 1200 per eye, binocular, 50°, refresh 120 Hz (90 Hz with Station 2) (corrected) | Rokid Max 2 FAQ entries dated 2024-06-20: resolution, FOV ("Rokid Max 2 has 50 degree of Fov"), refresh rate, Max vs Max 2 ("identical display capabilities"), dimming ("The package comes with a blackout cover") [147] | upheld |
| rokid-max-2 price 359 | Shopify JSON: AR Spatial / Silver 35900 available; Max 2 alone 17900 / 19900 not available [146] | upheld |
| xreal-1s 449, 82 g, 700 nits, 52°, 120 Hz, 1200P; xreal-one-pro 599, 87 g, 57°, 171" at 4 m | /us/1s compare-table JSON and display spec block; /us/one-pro [141] | upheld |
| meta-ray-ban-display res 600 x 600 and meta-wearables-dat display_viewport_px; DAT display integrations (corrected: was "only via Web Apps") | DAT display-overview (updated Nov 5, 2026: Swift or Kotlin layouts; FlexBox, Text, Image, Button, Icon, Video; serialised over Bluetooth; user-started sessions; exclusive display control; "The display resolution is 600x600"; videos "under 400px per side and 70,000 total pixels") [224]; /webapps/build/ redirects to /webapps/build/overview/ ("The device has a 600 × 600 additive-light display", updated Dec 2, 2026) [225] | upheld |
| F4 Display row: intentional scrolling, one scroll owner per axis; ArrowUp/Down/Left/Right and Enter from the touchpad and Neural Band (corrected) | Web Apps display-and-layout (Sep 19, 2026) and input-and-navigation (Sep 27, 2026) [225] | upheld |
| F4 Raw IMU row: DeviceMotionEvent (m/s², deg/s, interval in ms) and DeviceOrientationEvent behind one sensor permission (corrected) | Web Apps sensors-and-location (Sep 19, 2026) [225] | upheld |

Also re-opened, outside the confirmed/corrected set, because the verifiers added text or sources there: `xreal-one-pro.virtual_image_m` (footnote 2 on /us/one-pro, "This data represents the screen size equivalent to a projection from a 4-meter distance": upheld, value and `CONFLICT` unchanged); the Vuzix OEM note and the F3 48 h `UNVERIFIED` tag ([226]: 38 g, MI-30 single monochrome waveguide, up to 48 hours, no mention of the Z100: upheld); Qiao et al. 2026 [227] (Crossref: Nanophotonics 15, e70365, 2026; PMC13824650 full text: BirdBath "large volume and low transmittance", geometric array waveguides "over 85%", prototype 86%: upheld); `mentra-live.camera_mp` (see below).

Result: 42 of 42 sampled checks upheld. One fix, in an adjacent not_found check:

1. `mentra-live.camera_mp` src credited the photo size tiers to bluetooth-sdk/hardware.md. That page says only "Camera: 1080p with streaming support". The tiers ("JPEG size tier: `low`, `medium`, `high`, or `max`") are on bluetooth-sdk/camera-streaming.md. The src now names that page. The value stays 12 `UNVERIFIED`.

Not re-opened (7 checks): xreal-1-pro-plus display figures, xreal-eye camera and mass, xreal-aura spec sheet, the Even G1 spec block, the DAT version and stream pages, the Mentra Live FOV and MentraOS support, and the Brilliant Labs hardware pages. The earlier audit above (the first "Verification log (2026-12-04)") re-read all of them on the same day, and neither cycle-2 verifier changed their values.

### Values cited elsewhere that changed

No cited value changed: 599, 27.5, 1,200, 36, 576 x 288, three free licences, no vendor cloud and 4 m `CONFLICT` all re-read correctly. Two items for other owners: (1) designs/lofi/params.yaml, in the comment above `display.res_h_px`, still says this record "tags these CONFLICT". The record no longer tags 576 / 288, so the comment is stale (the value and its SDK citation are unaffected). (2) During this pass `python3 -m calc.sources` first reported one error in another item's file, data/sensing-compute-power.yaml#stack-scp-lofi-pi5-belt (`data/lofi-parts.yaml#condor-gadget-pouch.price_usd.` does not exist). By the end of the pass it reported 0 source errors in 454 records, and `python3 -m pytest -q eval` passed (6 tests).

### Hosts the verifiers wanted (open question: allow them on the proxy)

- support.evenrealities.com and even-support-com.zendesk.com: the Even Help Center care article "How to Clean Your Lens and Frame" (13755130259599). It would show whether any disinfectant (for example quaternary ammonium or hydrogen peroxide wipes) is permitted on the G2, which decides LoFi R-SAF-2. It may also give the G2 battery mAh.
- hub.evenrealities.com: the Even Hub display guide (grey levels or bit depth of the 576x288 canvas; 16 levels / 4-bit for the G2)
- developer.aliyun.com and the Rokid developer docs: whether CXR-M exposes a continuous camera stream
- vrarwiki.com or www.rokid.com: Rokid Max 2 brightness (600 nits); Rokid Glasses 2 specs
- www.viture.com: VITURE Luma family brightness, resolution, mass and prices
- www.rayneo.com and uk.rayneo.com: RayNeo Air 4 Pro FOV and virtual image; X3 Pro price
- www.inmoxr.com: INMO Air 3 FOV, mass, runtime and price
- us.shop.xreal.com, docs.xreal.com and tutorials.xreal.com: XREAL 1 Pro+ and Eye prices; Eye aperture and video mode
- www.notebookcheck.net: the Even G2 0.744 Wh battery
- www.meta.com: Meta Ray-Ban Display and Ray-Ban Meta Gen 2 / Gen 3 price, mass, brightness, battery and camera FOV
- uploadvr.com: Meta Ray-Ban Display optics, ppd and the 20° (14 x 14) FOV, which still rest on an unread review
- mentraglass.com: Mentra Live price (299 vs 449), camera MP, mass and mic count
- brilliant.xyz: Frame and Halo price and stock; the Halo 299 / 349 / 399 conflict
- ir.vuzix.com: Z100 end-of-life status and the 35 g mass
- www.snap.com and developers.snap.com: Snap Specs FOV, mass and runtime
- vrarwiki.com and www.ifixit.com: birdbath transmittance; the Meta waveguide 5% mirror figure
- dl.acm.org (on the allowlist, but it answers 403 with a bot check): Itoh et al. 2021 OST-HMD survey, for a birdbath transmittance figure

### What remains `UNVERIFIED` (43 specs in 22 records), `CONFLICT` (11 specs in 10 records) and `ASSUMED` (4)

- `UNVERIFIED`: xreal-1s mic_count; viture-luma luminance; viture-luma-pro resolution, luminance, mass; viture-the-beast luminance; rayneo-air-4-pro virtual_image_m; rokid-max-2 luminance (resolution and FOV are now vendor-sourced); rokid-glasses raw_camera_access (runtime_h is now vendor-sourced); rokid-glasses-2 FOV, luminance, mic_count; inmo-air-3 FOV, runtime_h; even-realities-g1 mass_g; even-realities-g2 grey_bits, battery_wh; even-hub-sdk grey_levels; vuzix-z100 optics, binocular, resolution, FOV, runtime_h; meta-ray-ban-display luminance, runtime_h, camera_hfov_deg; ray-ban-meta-gen-3 camera_mp, runtime_h; mentra-live camera_mp, stream_res, mass_g, mic_count; brilliant-labs-frame mass_g; brilliant-labs-halo mass_g; halliday-g2 binocular; snap-specs-2026 FOV, mass_g; samsung-intelligent-eyewear camera_mp, runtime_h; stat-birdbath-transmittance transmittance, panel_to_eye_efficiency.
- `CONFLICT`: xreal-one-pro virtual_image_m (4 m vendor screen-size convention vs 6 m heise); xreal-eye camera_fps; viture-luma-ultra luminance; rayneo-air-4-pro FOV; rokid-glasses-2 resolution; rayneo-x3-pro runtime_h; inmo-air-3 mass_g; vuzix-z100 mass_g; meta-ray-ban-display mass_g; snap-specs-2026 runtime_h. The even-realities-g2 resolution `CONFLICT` is settled at 576x288 (above).
- `ASSUMED`: xreal-1s optics and transmittance; rayneo-air-4-pro optics; rokid-max-2 optics.
- Prices not re-read (sources unreachable), unchanged from the earlier audit: XREAL 1 Pro+ 599, XREAL Eye 99, VITURE (all four), RayNeo Air 4 Pro 299 and X3 Pro 1,169, INMO Air 3 799, Meta Ray-Ban Display 799, Ray-Ban Meta Gen 3 449 and Gen 2 379, Mentra Live 299 `CONFLICT` 449, Brilliant Frame 349, Halo 299 `CONFLICT` 349 / 399, Vuzix Z100 499.99 (product page gone), Halliday G2, Snap Specs, Samsung Intelligent Eyewear.
- Not settled by any reachable page: whether any disinfectant is acceptable on the G2. The vendor FAQ names none, so R-SAF-2 (70% ethanol wipe-down) remains a fail for the bare G2 unless the Help Center article says otherwise.
