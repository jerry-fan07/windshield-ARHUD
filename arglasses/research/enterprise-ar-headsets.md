# Enterprise and high-fidelity AR headsets: HiFi base candidates and the benchmark to beat

- **Topic:** off-the-shelf enterprise / high-fidelity AR devices buyable for <= $10,000 that could be the HiFi base or the benchmark (optical see-through, monocular assisted-reality, video-passthrough).
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebFetch could not resolve vendor hosts from this session (magicleap.care, forum.magicleap.cloud, vr.org failed DNS), so every value below was read through web-search extraction of the cited page. Vendor pages and datasheets are treated as primary; reseller listings, wikis, review sites and aggregators are tagged `UNVERIFIED`. "derived" means computed here from published numbers.

## Summary

Both benchmark optical see-through (OST) headsets are at end of life. Magic Leap 2 resellers may deliver only until 2026-12-31, and support ends 2027-12-31. HoloLens 2 updates stop 2027-12-31, and its Guides and Remote Assist apps stop on 2026-12-31. No current OST product matches ML2 on all of: 70° FOV, 2,000 nits with 0.3% segmented dimming, 60 Hz eye tracking, and raw access to every sensor. In-production options each drop something. XREAL AURA ($1,099–1,499) publishes no eye tracking or camera-frame API. Snap Specs ($2,195) has no eye tracking and lasts about 1 h measured. DigiLens ARGO has no published price. Monocular devices win on ruggedness: RealWear Navigator 520 (IP66, hot-swap) and Vuzix M4000 (5,000 nits, IP67). Passthrough headsets fail at the bench and aircraft: opaque on failure, no Z87.1 rating, 515–800 g, and measured loss of acuity and head movement. A $10k custom build is justified.

## Findings

All rows seen 2026-12-04. `[n]` = numbered source below. Structured records: `data/enterprise-ar-headsets.yaml`. XREAL AURA and Snap Specs 2026 are recorded once, as `xreal-aura` and `snap-specs-2026` in `data/cots-display-glasses.yaml`, and are not duplicated.

### F1. Sales and support status (decides whether a device can be a base at all)

| Device | Status on 2026-12-04 | Price USD (cheapest config) | End of support / key date | Src |
|---|---|---|---|---|
| Magic Leap 2 | Direct sales ended 2026-03-31. Resellers may deliver until 2026-12-31. Units sold after 2026-12-31 have no support or warranty. EU and Japan sales stopped earlier | Launch: $3,299 Base, $4,099 Dev Pro, $4,999 Enterprise. Reseller: $3,999 `UNVERIFIED`, listing undated | Support and warranty through 2027-12-31 | [1][2][3][4][5] |
| Magic Leap (company) | Reported exit from first-party headsets, with 193 layoffs (2026-07-25) `UNVERIFIED` | n/a | n/a | [6] |
| Microsoft HoloLens 2 | Production ended Oct 2024. Sold only while stock lasts | $3,500 (launch) | Security and regression fixes until 2027-12-31 | [7][8][9] |
| HoloLens 2 Industrial Edition | Same end of life as HoloLens 2. Some regional store listings were out of stock | $4,950 | 2027-12-31 | [10][11] |
| Trimble XR10 (HoloLens 2 inside) | `CONFLICT`: the Trimble page says "Order now $4,950"; the Microsoft Store says "not available" | $4,950 | Bound to HoloLens 2: 2027-12-31 | [12][13] |
| Dynamics 365 Guides / Remote Assist | Sales and renewals ended 2025-11-01 | n/a | Apps stop on 2026-12-31. Microsoft names no successor | [14][15] |
| Snap Spectacles (5th gen, developer kit) | Developer rental only | $99/month, 12-month minimum ($1,188 total, derived) | not published | [16][17] |
| Snap Specs (2026 consumer) | Shipping began 2026-12-03 (52 mm size first). New orders ship early 2027 | $2,195 | not published | [18][19][20] |
| XREAL AURA (Android XR) | Orders opened 2026-10-28. Shipping from mid-Nov 2026 | List $1,279 (12/256 GB) and $1,499 (16/512 GB). Launch price $1,099 until the end of 2026 | not published | [21][22][23] |
| Samsung Galaxy XR | Shipping since Oct 2025. Android Enterprise features added Apr 2026 | $1,799 (launch). A 2026 price change is not verified | not published | [24][25][26] |
| Apple Vision Pro (M5) | Shipping. Price raised 2026-06-25, citing memory costs | $3,699 (was $3,499) | not published | [27][28][29] |
| Meta Quest 3 | Consumer only. Commercial SKUs and Horizon Managed Services sales ended 2026-02-20 | $599.99 (512 GB, since 2026-04-19) | Existing HMS customers supported to 2030-01-04 | [30][31][32] |
| Pico 4 Ultra Enterprise | Shipping via resellers | $899 / $877.99 `UNVERIFIED` | not published | [33][34] |
| Varjo XR-4 (PC-tethered) | Shipping. No 2026 price found | $3,990 Standard; $9,990 Focal Edition (2023 launch prices) | not published | [35][36] |
| Vuzix M400 | Shipping | $1,699.99 (Vuzix Remote Assist kit); kits $1,799.99 at resellers | not published | [37][38] |
| Vuzix M4000 | Shipping | $2,499.99 MSRP `UNVERIFIED` (reseller); launched 2020 at $2,499 | not published | [39][40] |
| Vuzix Blade 2 | `CONFLICT`: the Vuzix page is live; CDW says "discontinued 2024-07-12" | $1,299.99 (2022 launch) | not published | [41][42][43] |
| Vuzix LX1 (warehouse) | Launched Aug 2025 | $2,199.99 | not published | [44][45] |
| RealWear Navigator 520 | Shipping. Receiving Ari OS | `CONFLICT`: $3,150 (RealWear shop) vs $2,700 MSRP (SHI) | not published | [46][47][48] |
| RealWear Arc 3 | Announced 2025-10-28. Shipping | $2,950 (shop); $2,462.99 (CDW); or $149/month with 12-month minimum | not published | [49][50][51] |
| RealWear Navigator Z1 (intrinsically safe) | Shipping | $6,250 (1 yr support); $6,850 (2 yr) | not published | [52][53] |
| DigiLens ARGO | Sold through sales contact only. The company has about 44 staff `UNVERIFIED` | Price not published | not published | [54][55][56] |
| Lenovo ThinkReality A3 | Discontinued (CDW 2023-10-12). Lenovo XR business unit shut down | n/a | Support pages remain | [57][58] |
| Meta Aria Gen 2 (research, no display) | Allocated to approved academic and corporate applicants. Broad rollout targeted Q2 2026; completion not confirmed | Not sold; price not published | n/a | [59][60] |
| Lynx R2 (open sensors) | Reported as never launched `UNVERIFIED` | Never published | n/a | [61][62] |
| ThirdEye X2 MR | Status in 2026 unknown | $1,950 at launch; $2,450 at a reseller `UNVERIFIED` | n/a | [63] |

### F2. Optics, display, luminance and dimming

| Device | Optics | FOV | Resolution | Luminance | Transmittance / dimming | Src |
|---|---|---|---|---|---|---|
| Magic Leap 2 | Binocular OST waveguide, LCoS | 70° diag; 44.6° H × 53.6° V | 1440×1760 per eye at 120 Hz (about 32 ppd, derived) | 2,000 nits `UNVERIFIED` (secondary sources) | Global and segmented dimming. `CONFLICT`: range 0.3–20% (spec sheet) vs 22% down to 0.3% (2022 SPIE talk) | [64][65][66][67][132] |
| HoloLens 2 | Binocular OST waveguide, MEMS laser scan; "2k 3:2 light engines" | 52° diag `UNVERIFIED` (press) | not published | `CONFLICT`: 16–538 nits measured at centre, Microsoft claim about 500 [68]; vs 2,366 cd/m² max in a medical display study [69] | `CONFLICT`: blocks about 60%, so T ≈ 0.40 [68]; vs attenuation k = 0.286 [70]. No active dimming | [9][68][69][70] |
| Snap Spectacles 5 | Binocular OST waveguide, LCoS | 46° diag | 37 ppd | not published | Auto-tint for indoor and outdoor use | [16][17] |
| Snap Specs 2026 | Binocular OST waveguide, LCoS | 51° | not published | not published | Electrochromic, clear to tinted in 10 s | [18][71] |
| XREAL AURA | Binocular OST, Sony micro-OLED (combiner type not retrieved) | 70° | 1920×1200 per eye at 120 Hz (about 32 ppd, approx. derived) | 1,050 nits | Electrochromic dimming; number of levels not published | [21][22] |
| DigiLens ARGO | Binocular holographic waveguide | `CONFLICT`: 30° landscape [72] / 50° [73] / about 52° diag (executive quote) [74] | 1280×720 vs "HD" `UNVERIFIED` | 2,500 nits `UNVERIFIED` | not published | [54][72][73][74][75] |
| Vuzix M4000 | Monocular OST waveguide, DLP | 28° diag | 854×480 (about 35 ppd, derived) | `CONFLICT`: 5,000 nits (Vuzix) vs >1,000 (older catalogue) | not published | [39][76] |
| Vuzix M400 | Monocular occluding OLED | 16.8° diag | not retrieved | >2,000 nits | Occluding (not see-through) | [37] |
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
| Magic Leap 2 | 4 IR eye cameras, about 60 Hz gaze ray. Accuracy best within about 15° of neutral gaze. Raw eye-camera frames available (experimental API) | 6DoF; 3 world cameras plus 1 depth camera | 12.6 MP RGB with autofocus; 4K30 or 1080p60 `UNVERIFIED` [133] | Pixel Sensor API (`XR_ML_pixel_sensor`, experimental, number 476) exposes RGB, 3 world, depth (raw and radial-metres) and 4 eye cameras with per-camera 6DoF pose. Depth and eye cameras need a "dangerous" permission | [65][80][81][82] |
| HoloLens 2 | 2 IR cameras. Standard API about 30 Hz combined gaze. Extended API gives per-eye gaze at 30/60/90 fps | 4 visible-light tracking cameras, 1 MP time-of-flight depth, IMU | 8 MP stills; 1080p30 video | Research Mode exposes the visible-light tracking cameras, depth (AHAT and long-throw) and IMU. hl2ss streams them to a PC, but the front camera and AHAT cannot run together on current OS. Research Mode lowers device security | [9][83][84][85][86] |
| Snap Spectacles / Specs | Not published or not mentioned | 6DoF and hand tracking (2 cameras on Specs 2026) | Camera Module: streams up to 30 fps; stills 3200×2400 for OCR | Lens (TypeScript) gets frames as texture or raw bytes. Camera plus internet needs a user permission prompt (experimental Lenses) | [18][87][88] |
| XREAL AURA | Not mentioned | 6DoF via 2 tracking cameras; hand tracking | Separate RGB camera with an LED privacy indicator | Third-party frame access is undocumented. An open developer question (Unreal forum) is unanswered | [22][89][90] |
| Galaxy XR (VST) | 4 eye-tracking cameras (also iris ID) | 6 tracking cameras | 2 passthrough cameras; 6.5 MP 3D capture | Google: world-facing camera through standard Camera2/CameraX with user permission | [25][91] |
| Vision Pro (VST) | Yes (built in) | Yes | Stereo main cameras, 18 mm f/2.0 | Main-camera access needs the `main-camera-access` entitlement plus an Enterprise License (business use only) and gives the stereo pair only | [27][92][93] |
| Quest 3 (VST) | No | Yes | 2 RGB cameras | Passthrough Camera API via Camera2: 1280×960 or 1280×1280 (HzOS v83+). `CONFLICT` on capture latency: 20–40 ms (current docs) vs 40–60 ms (launch) | [94][95] |
| Pico 4 Ultra Enterprise (VST) | not published | 4 tracking cameras plus iToF depth | 2 × 32 MP see-through cameras | Passthrough API not found | [33] |
| Varjo XR-4 (VST) | Yes (Focal Edition uses gaze-driven autofocus) | Yes | 2 × 20 MP passthrough cameras; about 22 ms passthrough latency | Through PC SDK (not reviewed here) | [35][96] |
| RealWear 520 / Arc 3 / Z1 | No | 3DoF head tracking, no world registration (assisted reality) | 520: 48 MP. Arc 3: 50 MP 82° plus 8 MP 120°, 4K30 | Android (AOSP 13 on Arc 3) with standard camera API | [47][49] |
| Vuzix M400 / M4000 | No | No world registration | 12.8 MP (Vuzix: "up to 13 MP") | Android with standard camera API | [37][39] |
| Meta Aria Gen 2 | Yes (eye-tracking cameras) | 6DoF SLAM cameras on-device; IMU, barometer, magnetometer, GNSS | RGB | Research SDK and datasets. No display. On-device SLAM, eye and hand tracking, and speech | [59][60] |

### F4. Compute, mass, power

| Device | Compute | RAM | Head-borne mass | Off-head mass | Runtime | Hot-swap | Src |
|---|---|---|---|---|---|---|---|
| Magic Leap 2 | AMD Zen 2 x86, up to 2.4 GHz; RDNA 2 GPU; Android 10 AOSP; OpenXR | 16 GB | 260 g (`CONFLICT`: 248 g preview) | Compute pack 420 g; controller 140 g `UNVERIFIED` | 3.5 h `UNVERIFIED` | No | [64][97] |
| HoloLens 2 | Snapdragon 850 plus custom HPU 2 | not retrieved | 566 g, all-in-one | 0 | 2–3 h active (press) | No | [9][98][138] |
| Trimble XR10 | As HoloLens 2 | as HL2 | 790 g; 1.25 kg with hardhat and mobiWAN | 0 | as HL2 | No | [99] |
| Snap Spectacles 5 | Dual Snapdragon (unnamed) | not published | 226 g | 0 | About 45 min; USB-C power bank extends it | No | [16][17] |
| Snap Specs 2026 | Dual Snapdragon (vision and Lenses) | not published | 132 g (47 mm) / 136 g (52 mm); 138 g measured | Case gives about 20 h total | `CONFLICT`: 4 h mixed claimed vs about 1 h measured (about 2%/min) | No | [18][19][20] |
| XREAL AURA | Snapdragon "Reality Elite" puck `UNVERIFIED` name | 12 or 16 GB | About 95 g | Puck 265 g `UNVERIFIED`; 4,455 mAh | `CONFLICT`: 4–5 h vs not published | No | [21][22][23] |
| DigiLens ARGO | Snapdragon XR2 | not published | not published | 0 | About 2 h; 6 Wh internal | Yes `UNVERIFIED` | [54][75] |
| Vuzix M400 | Snapdragon XR1 octa-core 2.52 GHz | 6 GB | <85 g `UNVERIFIED` / about 99 g `CONFLICT` | External batteries: 1,000 mAh (IP67) or 3,200 mAh Xtreme | 2–12 h depending on battery | Yes (135 mAh internal bridge) | [37][38][100] |
| Vuzix M4000 | Snapdragon XR1 | not retrieved | About 99 g `UNVERIFIED` | External battery | Up to 12 h `UNVERIFIED` | Yes (as M400) | [39][76] |
| Vuzix LX1 | Qualcomm (unnamed); Android 15 | not published | not published | 7,000 mAh | 10 h | not published | [44][45] |
| RealWear Navigator 520 | Snapdragon 662 | 4 GB | `CONFLICT`: 270 g (RealWear) vs 274 g (CDW) | 0 | 6–8 h `UNVERIFIED` | Yes, 2,600 mAh | [46][48][135] |
| RealWear Arc 3 | Snapdragon 662; Ari OS (Android 13 AOSP) | 4 GB | 179 g (`CONFLICT`: 175 g older sheet) | Arc Base charger | 2–3 h `UNVERIFIED`; 2,000 mAh | No | [49][50][101] |
| RealWear Navigator Z1 | Qualcomm Dragonwing QCS6490 | 8 GB | 383 g | 0 | not retrieved | not retrieved | [53] |
| Galaxy XR (VST) | Snapdragon XR2+ Gen 2 | 16 GB | 545 g (with forehead cushion) | Battery 302 g | 2 h general; 2.5 h video | No | [24][77] |
| Vision Pro M5 (VST) | M5 (10-core CPU and GPU) plus R1 | 16 GB | 750–800 g | Battery (not retrieved) | 2.5 h general; 3 h video | No | [27] |
| Quest 3 (VST) | Snapdragon XR2 Gen 2 | not retrieved | 515 g | 0 | not retrieved | No | [79] |
| Pico 4 Ultra Ent. (VST) | Snapdragon XR2 Gen 2 | 12 GB | `CONFLICT`: 580 g vs 560 g | 0 | not retrieved | No | [33][34] |
| Varjo XR-4 (VST) | Tethered PC | PC | `CONFLICT`: 665 g headset plus 356 g headband vs 1,021 g | PC | Mains | n/a | [35][96][137] |
| Meta Aria Gen 2 | Meta custom co-processor | not published | About 75 g | 0 | 6–8 h | No | [59] |

### F5. Ruggedness, eye protection, hazardous-location variants

| Device | IP | ANSI Z87.1 / eye PPE | Hazardous location | Operating temperature | Other certifications | Src |
|---|---|---|---|---|---|---|
| Magic Leap 2 | not published. Indoor use only; keep from liquids | Not certified. A Magic Leap regulatory document says Z87.1 testing is "ongoing"; lenses pass the 21 CFR 801.4 impact test | No | `CONFLICT`: 10–30 °C vs 10–25 °C | First device certified to UL 8400 (AR/VR/MR equipment safety). IEC 60601 for operating-room use | [102][103][104][105] |
| HoloLens 2 | not published | Visor meets basic impact requirements of ANSI Z87.1, CSA Z94.3 and EN 166 | Industrial Edition only | not retrieved | — | [9] |
| HoloLens 2 Industrial Ed. | not published | As HoloLens 2 | UL Class I Div 2, Groups A–D | not retrieved | Cleanroom `CONFLICT`: ISO 14644-1 Class 5–8 vs 6–8. 2-year warranty | [10][11] |
| Trimble XR10 | not published | Visor: ANSI Z87.1-2015, CSA Z94.3-07, EN 166, AS/NZS 1337.1 (basic impact). Not full peripheral coverage | No | 10–27 °C | Hardhat ANSI/ISEA Z89.1-2014 Type 1 Class E; CSA Z94.1; EN 397 | [12][13][99] |
| DigiLens ARGO | IP65 `UNVERIFIED` | Claims Z87.1 `UNVERIFIED` | No | not published | MIL-STD-810H `UNVERIFIED` | [75] |
| Vuzix M400 / M4000 | IP67 | Not on the glasses. Vuzix sells M-Series safety frame kits; its Z87.1 claim covers the Shield and Rx inserts | No | M400 `CONFLICT`: −20 to 45 °C vs −20 to 50 °C | Drop tested to 2 m | [37][100][106][107] |
| Vuzix Blade 2 | not retrieved | ANSI Z87.1 (vendor) | No | not retrieved | — | [41] |
| Vuzix LX1 | IP67 `UNVERIFIED` | not confirmed for LX1 | No | −20 to 45 °C; freezer rated | — | [44][45] |
| RealWear Navigator 520 | IP66 | Worn with the user's own safety glasses; Z87.1 not published | No | −20 to 50 °C `UNVERIFIED` | MIL-STD-810H. Hardhat clips (MSA, Honeywell, 3M, Petzl) | [47][48][108][136] |
| RealWear Arc 3 | IP54; 1 m drop | not published | No | −20 to 45 °C | — | [49][50] |
| RealWear Navigator Z1 | IP66 | not published | ATEX Zone 1, IECEx, CSA C1/D1 | −20 to 55 °C | MIL-STD-810H | [52][53] |
| ThirdEye X2 MR | not retrieved | ANSI Z87.1 (vendor claim via press) | No | not retrieved | — | [63] |
| VST headsets (Galaxy XR, Vision Pro, Quest 3, Pico, Varjo) | not published | None claim Z87.1 | No | not retrieved | Apple: never use while operating heavy machinery or "in uncontrolled environments requiring attention to safety" | [109] |

### F6. Video-passthrough (VST) headsets at a lab bench or on an aircraft

| Factor | Evidence (number) | Consequence for bench / hangar / ramp | Src |
|---|---|---|---|
| Fail-safe | VST is opaque when power, compute or thermal fails; the user is blind until removal. An OST lens stays see-through (ML2 unpowered dimmer state: not published) | A mid-transfer pipette or torque step continues blind; not acceptable for error-intolerant work | design reasoning; [109] |
| Vendor use restrictions | Apple: not for operating machinery or uncontrolled environments; the device "won't detect all obstacles" | Hangar and ramp are uncontrolled environments | [109] |
| Eye protection | No VST headset claims Z87.1. HoloLens 2, XR10, Blade 2, ThirdEye X2 and ARGO (`UNVERIFIED`) do | Splash and impact PPE rules are unmet | F5 |
| Mass | 515 g (Quest 3) to 750–800 g (Vision Pro); Galaxy XR 545 g plus 302 g battery; vs Specs 132 g and ML2 260 g | Neck load over hours of bench work; snag risk in a biosafety cabinet sash | [24][27][79] |
| Acuity and contrast | All VST devices tested are worse than natural vision in acuity, contrast and colour. Quest 3 contrast in low light falls in a range described as visual disability (`UNVERIFIED`, secondary summary). Quest 3 is about 20/40 (review) | Reading meniscus lines, vial labels, safety-wire twist and torque stripe is degraded | [110][111][112] |
| Head-movement behaviour | N = 110: head rotational velocity fell about 4× in passthrough. Natural gaze shifts used about 30.8° of head rotation | Slower scanning for FOD, tool control and walk-around inspections | [113] |
| Latency | Vision Pro R1: 12 ms photon-to-photon. Varjo about 22 ms. Quest app-side camera frames 20–40 ms | Display latency is acceptable; the AI pipeline sees frames 20–60 ms late | [27][35][94] |
| Hygiene | A pilot metagenomic study found viable pathogenic microbes on shared VR headsets (foam face interfaces) | Face-sealed headsets conflict with aseptic and biosafety practice | [114] |
| Enterprise program risk | Meta stopped commercial Quest sales on 2026-02-20 | Fleet management is consumer-grade only | [31] |

Verdict: VST headsets are acceptable for off-bench training, procedure authoring and the remote-expert station. They are not acceptable as the worn device at a live bench, in a biosafety cabinet, or on or under an aircraft.

### F7. Published field results (labs and aviation MRO)

| Setting | Device | Result | Evidence quality | Src |
|---|---|---|---|---|
| GE Aviation engine assembly; torque with a Wi-Fi wrench (Atlas Copco) | Glass EE plus Upskill Skylight | Mechanic efficiency +8–12% (GE / Upskill: 8–11%). The system checks the wrench value in real time before the next step. 85% agreed it "will reduce errors". No measured error rate | Vendor pilot | [115][116][117] |
| MRO Holdings inspections | Vuzix M400 plus Telepresenz | Inspection turnaround −90%; 100% digital audit trail | Vendor case study | [118] |
| HAECO MRO remote collaboration | Smart glasses plus other devices (Telepresenz) | Expert response time −80%; redundant inspections and revisits −70% | Vendor case study | [119] |
| Aircraft-maintenance students, AR vs paper manual (IIUM) | not named | Completion time −54% to −71% across 3 tasks; AR group made 1 error in total | Small pilot | [120] |
| Part 121 operator plus manufacturer (FAA-linked, HCII 2022) | HoloLens | "Preliminary" utility of AR maintenance instructions; no effect sizes published | Preliminary | [121][122] |
| Review of aviation-maintenance AR/VR (2025) | various | Time −30% to −40%; errors −20% to −25% (pooled from other studies) | Secondary review `UNVERIFIED` | [123] |
| Manual pipetting: 30 transfers into one 96-well plate (Univ. Würzburg) | HoloLens 2 vs tablet vs paper | AR and tablet both significantly reduced errors vs paper. The tablet was fastest. Exact counts not retrieved | Master's thesis plus pilot | [124][125] |
| LabOS AI-XR co-scientist (Stanford / Princeton, bioRxiv 2025) | Viture glasses (<85 g, about 2 h) streaming to local GPU | Video at 4 fps to an on-prem VLM (7B–235B). Feedback loop about 5–10 s `UNVERIFIED`. Novices with 1 week of training matched experts on a protein-expression procedure. CRISPR workflow deviations flagged | Preprint | [126][127][128][129] |
| Novo Nordisk GMP manufacturing | HoloLens 2 | More than 1,000 employees in the pilot; paper processes replaced; no deviation-rate figure | Vendor story | [130] |
| Non-AR baseline: Well-Lit plate-pipetting assistant | LED light table | Manual 96-well filling with two-operator cross-check took ≥ 2 h per plate | Preprint | [131] |

### F8. What a $10k custom HiFi build must beat (best off-the-shelf value per axis)

| Axis | Best off-the-shelf value | Device | Status | Src |
|---|---|---|---|---|
| FOV (OST, binocular) | 70° diag | Magic Leap 2; XREAL AURA | ML2 end of life; AURA shipping | [64][21] |
| Luminance at the eye (OST) | 5,000 nits monocular; 2,000 nits binocular `UNVERIFIED` | Vuzix M4000; Magic Leap 2 | shipping; end of life | [39][132] |
| Dimming | 0.3% minimum transmittance, segmented | Magic Leap 2 | end of life | [65] |
| Eye tracking | 4 cameras, 60 Hz with raw frames; 90 Hz per-eye gaze | Magic Leap 2; HoloLens 2 extended API | both end of life | [80][84] |
| Raw sensor access | All cameras including depth and eye, with pose | ML2 Pixel Sensor API; HoloLens 2 Research Mode | end of life | [81][83] |
| Head-borne mass (binocular, world-locked) | 95 g plus 265 g puck; 132 g standalone; 260 g plus 420 g pack | XREAL AURA; Snap Specs; Magic Leap 2 | shipping; shipping; end of life | [21][23][18][64] |
| Runtime | 10 h (LX1); 6–8 h with hot-swap (Navigator 520); 2–12 h with hot-swap (M400) | Vuzix / RealWear (monocular) | shipping | [44][48][37] |
| Motion-to-photon latency (OST) | 13 ms | Snap Spectacles 5 | dev kit | [16] |
| Ingress protection | IP67 / IP66 | Vuzix M400/M4000; RealWear 520/Z1 | shipping | [37][47] |
| Eye-protection rating | ANSI Z87.1-2015 basic impact (visor) | HoloLens 2 / XR10 | end of life | [9][12] |
| Hazardous location | ATEX Zone 1 / C1D1 | RealWear Navigator Z1 | shipping | [52] |
| Price of the benchmark | $3,299–4,999 (ML2 launch); $3,500–4,950 (HoloLens 2 / XR10) | — | — | [3][7][10] |

### F9. Best off-the-shelf HiFi fallback (as of 2026-12-04)

1. **Bench (biosafety cabinet, plate work):** the closest technical match is Magic Leap 2. It is world-locked, offers 0.3% segmented dimming, 60 Hz eye tracking and raw access to all sensors, and has an x86 compute pack. Units must be delivered by 2026-12-31 to keep support, which ends 2027-12-31. Treat it as a development and benchmark rig, not a product base.
2. **In-production binocular OST:** XREAL AURA, $1,099–1,499, 70°, 1,050 nits, electrochromic dimming, 6DoF, Android XR. Weaknesses: tethered puck, eye tracking not published, third-party camera-frame access undocumented. Snap Specs is second: standalone, 132 g, Camera Module at 30 fps. It has about 1 h measured runtime, no eye tracking, and a closed Lens Studio runtime.
3. **Ramp and hangar (daylight, rain, drops):** no binocular OST device is both IP-rated and in clear supply. The fallback is monocular assisted reality: Vuzix M4000 (5,000 nits, IP67, hot-swap) or RealWear Navigator 520 (IP66, hot-swap, 6–8 h). Both are head-locked with no world registration. DigiLens ARGO would fit (IP65, Z87.1, 2,500 nits, hot-swap, all `UNVERIFIED`) if a quote and delivery can be obtained.

## Implications

### LoFi (<= $1,000)
- No enterprise device in this survey fits under $1,000 new. The cheapest relevant one is the Snap Spectacles developer rental at $99/month, a 12-month commitment ($1,188), which breaks the budget and requires returning the device.
- The LabOS preprint shows a lab copilot working with sub-$1,000-class glasses: Viture, <85 g, about 2 h, 4 fps video to a local GPU. LoFi can copy this, with the owned Jetson Orin NX 16 GB or a mini PC as the "local GPU".
- Benchmarks to cite for a LoFi head-locked display come from monocular enterprise units: 16.8–28° FOV, >2,000–5,000 nits, IP67, hot-swappable external battery (Vuzix M400/M4000). These set the ruggedness bar a LoFi build will probably not meet.
- The GE/Upskill result (+8–12% efficiency, real-time torque-value check) came from head-locked glanceable glasses plus a connected wrench. World-locking is not required to catch torque errors when the tool reports its value.
- Monocular, occluding displays (M400, Navigator 520) keep one eye unobstructed, which reduces the risk when a display fails.

### HiFi (<= $10,000)
- Do not base HiFi on Magic Leap 2 or HoloLens 2 as a product. Both lose support by 2027-12-31, and HoloLens 2 workflow apps (Guides, Remote Assist) stop on 2026-12-31. One or two ML2 units bought before 2026-12-31 are a good benchmark rig and data-collection device: Pixel Sensor API, eye cameras, depth.
- A custom build must beat ML2 on availability and ruggedness, and match it on these targets: ≥ 50° FOV (ideally 70°); ≥ 2,000 nits with dimming down to ≤ 5% (or ~0.3% segmented); 60 Hz eye tracking with raw frames; head-borne mass ≤ 260 g; ≥ 3.5 h runtime with hot-swap; Z87.1 basic impact; IP54 or better for the ramp.
- On-prem AI: HoloLens 2 (hl2ss) and Magic Leap 2 (Pixel Sensor) can stream raw frames to the owned Jetson Orin NX or mini PCs. XREAL AURA and Vision Pro cannot without an undocumented API (AURA) or an Apple Enterprise License (Vision Pro).
- Passthrough headsets (Galaxy XR $1,799, Quest 3 $599.99, Vision Pro $3,699) should be excluded from the worn device at the bench and on aircraft. Reasons: blind on failure, no Z87.1, 515–800 g, measured acuity and contrast loss, 4× slower head rotation, hygiene of face-sealing foam. Use them only for training or authoring stations.
- Daylight: HoloLens-class 500 nits without dimming gives about 1.1:1 contrast against an `ASSUMED` 10,000 cd/m² background. HiFi needs active dimming or 5,000-nit-class engines (M4000 shows this is possible in monocular).
- Memory-price inflation raised Vision Pro (+$200) and Quest 3 (+$100) prices in 2026. Budget for 10–20% component price drift on RAM-heavy compute (`ASSUMED` range).
- Intrinsic safety (fuel-tank or HAZLOC work) is available only as RealWear Navigator Z1 ($6,250, ATEX Zone 1/C1D1, monocular) or HoloLens 2 Industrial Edition (C1D2, end of life). A custom HiFi build should declare non-HAZLOC scope.

## Open questions

1. What is the Magic Leap 2 dimmer's transmittance when unpowered or crashed? Search the ML2 spec sheet v6.x or developer docs for "dimmer default state", or measure with a lux meter behind the lens at power-off.
2. Can XREAL AURA third-party apps read RGB camera frames (Camera2/CameraX), and at what resolution, fps and latency? Check developer.android.com/develop/xr for "wired XR glasses camera", or test on hardware.
3. Does XREAL AURA have eye tracking or an eye-camera API? Check the XREAL AURA spec sheet on xreal.com.
4. What are Snap Specs 2026 brightness (nits), resolution and ppd? Check the Snap developer docs or a teardown review after 2026-12-03.
5. What is the DigiLens ARGO price, delivery lead time, FOV (30° vs 50° vs 52°) and weight? Request a quote at digilens.com and the current ARGO tech spec PDF.
6. What are the exact misplacement-error counts and times in the Würzburg AR-pipetting thesis? Read the PDF tables at saschalange.github.io.
7. What end-to-end latency did LabOS measure (video to cue), and which Viture model did it use? Read the bioRxiv 2025.10.16.679418 methods.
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
