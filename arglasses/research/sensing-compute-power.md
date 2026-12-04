# Sensing, compute, power and audio for a head-worn work assistant

- **Topic:** cameras small enough for a temple or clip, depth/6DoF and VIO, IMUs, eye tracking, compute pucks (Pi 5 + Hailo, Jetson, Snapdragon AR, RK3588, phones), belt-pack power and hot swap, speech input in 85-100 dBA noise and hearing-protection compatibility, connected torque wrenches, pipettes and balances; recommended LoFi and HiFi stacks with mass, power and cost.
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0 (second pass; the first researcher was interrupted after writing the data file)
- **Method note (read first):** the shared WebSearch budget was used up, and WebFetch could not resolve www.raspberrypi.com or arxiv.org (session network allowlist). Vendor documentation that lives in the vendor's own GitHub repository (Raspberry Pi docs source, Hailo Model Zoo, Pupil Labs docs, Ultralytics docs, OpenAI Whisper, Moonshine) **was** readable and is the backbone of the verified rows. Evidence marks in the tables:
  - **V** = read today (2026-12-04) by this pass from the cited source.
  - **W** = read today by the first pass through a web-search extract of the cited page.
  - **S** = read today by a sibling cycle-0 note; the record id is given.
  - **R** = recalled from the cited page, not re-read today: tagged `UNVERIFIED`.
  - `derived` = arithmetic in this note; `ASSUMED` = a design input, not a sourced fact.
  Records: `data/sensing-compute-power.yaml` (cite as `data/sensing-compute-power.yaml#<id>.<spec_key>`).

## Summary

Camera Module 3 (4 g, 66 x 41 deg, autofocus from about 10 cm, from $25 V) is the LoFi camera. At full resolution it puts 20 px across a 2 mm character at 40 cm. Its 56 fps video mode gives only 10 px, and full resolution runs at 14.35 fps (V), so labels need full-resolution stills. LoFi compute is a Pi 5 8 GB ($192.50 in stock at Seeed, an approved reseller, V; the official list is $175, derived from three 2025-26 price-rise posts; was $95 `CONFLICT` $80; 4 W bare) plus an AI HAT+ (YOLO11s at 92-111 FPS) on a 74-99 Wh belt bank: 6-8 h at about 10 W. VLM checks go to the owned Orin NX: about 21 tok/s for Gemma 4 E2B, by proxy. HiFi draws about 25 W, so 3.4 h per 99 Wh pack: hot swap is required. Its 1.5 s VLM checks need an AGX-Orin-class server; with the owned J4012 costed at market ($1,451.99, V), that server takes the HiFi build to about $10.1k, over the cap (derived, F9). Hangar voice needs a boom or bone-conduction mic. No pipette or BLE-wrench API was verified. MT-SICS balances and Atlas Copco Open Protocol are the documented live feeds.

## Findings

`[n]` = numbered source below. All rows seen 2026-12-04. Mark column: V / W / S / R as defined above.

### F1. Head-mountable cameras (vendor table unless marked)

Derived pixels per 2 mm character at 400 mm: the character subtends 0.286 deg; px = (res_h / HFOV) x 0.286. Requirement R-SNS-1: LoFi >= 12 px, HiFi >= 16 px.

| Camera (record id) | Sensor | Res (px) | HFOV x VFOV (deg) | Focus | Near focus (mm) | Video modes | Mass (g) | Price (USD) | px/char @400 mm (derived) | Mark | Src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Pi Camera Module 3 (`rpi-camera-module-3`) | IMX708, 1.4 um, F1.8, 4.74 mm | 4608x2592 | 66 x 41 | motorised AF: PDAF (visible) + CDAF (visible+IR) | about 100 | 2304x1296p56, 2304x1296p30 HDR, 1536x864p120 | 4 (25x24x11.5 mm) | from 25 (V, product page [60]; Seeed 25, US warehouse 27.99, out of stock [69]) | 20 full res; 10 in p56 mode | V | [1][60][69] |
| Pi Camera Module 3 Wide (`rpi-camera-module-3-wide`) | IMX708, F2.2, 2.75 mm | 4608x2592 | 102 x 67 | motorised AF | about 50 | as above | 4 (12.4 mm deep) | 35 (V, Seeed; US warehouse 38.99; out of stock [69]) | 12.9 full res; 6.5 in p56 | V | [1][69] |
| Pi Camera Module 2 (`rpi-camera-module-2-imx219`) | IMX219, 1.12 um, F2.0; **IMX355 in modules made from Nov 2026** | 3280x2464 | 62.2 x 48.8 | adjustable (manual) | about 100 | 1080p47 (crop), 1640x1232p41, 640x480p206 (V, docs list-cameras example [61]) | 3 | 15 (V, Seeed, IMX219 V2; US warehouse 16.99 [69]; the listing now shows "Discontinued" (auditor), so this is a last listed price, not a buyable one; was 25, recalled; no price on the vendor page) | 15 full res and 1080p crop; 7.6 binned | V | [1][69] |
| Pi AI Camera (`rpi-ai-camera-imx500`) | IMX500 with on-sensor inference, F1.79 | 4056x3040 | 66 x 52.3 (+/- 3) | adjustable (manual) | about 200 | 2028x1520p30, 4056x3040p10 | 6 | 70 (V, product page [60]) | 17.6 full res; 8.8 at 2028 | V | [1] |
| Pi HQ Camera (`rpi-hq-camera-imx477`) | IMX477, C/CS or M12 | 4056x3040 | lens-dependent | lens | lens | 2028x1080p50, 2028x1520p40, 1332x990p120 | 30.4 without lens | 50 (V, Seeed; US warehouse 55.99 [69]) | lens-dependent | V | [1][69] |
| Pi Global Shutter (`rpi-global-shutter-camera-imx296`) | IMX296, 3.45 um, global shutter | 1456x1088 | lens-dependent | lens | lens | 1456x1088p60 | 34 (41 with adaptor) | 50 (V, Seeed; US warehouse 55.99 [69]) | lens-dependent | V | [1][69] |
| Arducam IMX519 AF (`arducam-imx519-16mp-af`) | IMX519, 1.22 um, 1/2.53 in, rolling | 4656x3496 | 66 x 49.5 (B0371 stock lens, docs AF table; V) | AF (B0371) | not recorded | not recorded | not recorded | not recorded (www.arducam.com Cloudflare challenge) | 70.5 px/deg = 1.01x CM3 (derived) | V | [62][72] |
| Arducam 64 MP Hawkeye (`arducam-ov64a40-64mp-af`) | 64 MP, 0.8 um, 1/1.7 in, rolling (OV64A40 identity R) | 9152x6944 | 72 x 54.6 (B0399 stock lens) | motorised AF | not recorded | stills-class | not recorded | not recorded | 36 full res (derived) | V | [62] |
| Arducam OV9281 (`arducam-ov9281-global-shutter`) | OV9281 mono, 3 um, 1/4 in, global | 1280x800 | M12 lens | fixed | lens | 120 fps `UNVERIFIED` (not on the Arducam page) | not recorded | not recorded | tracking camera, not OCR | V (fps R) | [62] |
| Sony IMX586 (`sony-imx586`) | 48 MP Quad Bayer, 0.8 um | 8000x6000 class | module-dependent | module | module | module | module | module | n/a | R | [28] |

Notes:
- Only Camera Module 3 meets R-SNS-1 (LoFi 12 px) and R-SNS-2 (focus at 300-400 mm) with autofocus, and only in its full-resolution mode. The full-resolution rate is 14.35 fps, from the `rpicam-hello --list-cameras` example in the Pi docs (V, [70]). All Pi cameras except the GS Camera are rolling shutter (V, [70]). The AI Camera reaches 17.6 px at full res, but its focus must be set by hand once.
- Jetson: NVIDIA's JetPack has no stock IMX708 driver (R). The IMX219 path stops working with the IMX355 switch (V, [1]). For the owned J4012, plan on a UVC camera or a camera behind a Pi (open question 3).
- Motion blur (R-SNS-3), derived: keeping blur at or below 0.3 of a character (0.086 deg) at a 20 deg/s head scan needs exposure <= 4.3 ms. HiFi (0.2) needs <= 2.9 ms. At 5 deg/s fixation drift, 17 ms and 11 ms. The scan rates are `ASSUMED`.

### F2. Depth, VIO and IMUs

| Item (record id) | Key numbers | Price (USD) | Mark | Src |
|---|---|---|---|---|
| Luxonis OAK-D SR (`luxonis-oak-d-sr`) | 2x OV9782 global-shutter colour, 20 mm baseline, MinZ 100 mm at 800P (50 mm at 480P; was 200, recalled); ideal range 100-1000 mm (docs now match the shop: `CONFLICT` resolved); 1280x800, 89.5 / 80 / 55 deg D/H/V; 2.5-3 W base with streaming, about 5 W with AI, depth and encoder (derived); 1.4 TOPS for AI; 72 g and 60 fps `UNVERIFIED` (reseller page 403); no eMMC after May 2026 | 329 `UNVERIFIED` (`CONFLICT` 229 / 199 older; store refused) | V (docs), W (price) | [16][17][18] |
| Luxonis OAK-D Pro (`luxonis-oak-d-pro`) | up to 15 W (docs; was 7.5 W max, recalled); 6 W typical `UNVERIFIED` (not on the docs page); IMU is a BNO086 | 349-429 (plan range) | V (max W), repo doc 2026-10 | [33][63] |
| Luxonis OAK-D Lite (`luxonis-oak-d-lite`) | 13 MP colour (IMX214, 4208x3120), 75 mm baseline, 1.4 TOPS for AI, BMI270 IMU; 61 g `UNVERIFIED` | 149 `UNVERIFIED` (store refused) | V (specs), R (mass, price) | [63] |
| Luxonis OAK4 D (`luxonis-oak4-d`) | RVC4 (QCS8550) 48 INT8 TOPS (was 52, recalled), 12 FP16 TOPS NPU + 4 FP16 TOPS GPU, about 25 W peak; 48 MP colour and 8 GB `UNVERIFIED` (OAK4 D docs page 404) | not recorded | V (RVC4 page), R | [63] |
| Intel/RealSense D405 (`intel-realsense-d405`) | 70-500 mm depth, 87 x 58 deg, global shutter, 60 g, 42 x 42 x 23 mm, no IMU (Seeed reseller spec table, `UNVERIFIED`); RealSense spun out of Intel in 2025 | 467.99 (V, Seeed US warehouse, in stock; 419.99 CN/DE [69]) | R / reseller (specs), V (price) | [30][69] |
| Arducam ToF (`arducam-tof-camera`) | 240x180, 2 m near / 4 m far modes, 70 deg diagonal, 3.5 W TDP (Pi supply >= 5 V 4 A): hand-presence only | 50 MSRP (Kickstarter 29.99) | V | [62] |
| ORB-SLAM3 (`orb-slam3`) | stereo-inertial ATE 3.6 cm (EuRoC drone), 9 mm (TUM-VI room, hand-held); GPLv3 | 0 | V (arXiv abstract; corrected from 3.5 cm in the second pass) | [12] |
| OpenVINS (`openvins`) / Basalt (`basalt-vio`) | MSCKF, GPL-3.0 / BSD-3-Clause (used by Monado); EuRoC ATE not recorded | 0 | V (licences) | [13][14] |
| TDK ICM-42688-P (`tdk-icm-42688-p`) | gyro 0.0028 dps/rtHz, accel 70 ug/rtHz (Z; 65 X/Y), 0.88 mA (6-axis LN), +/-2000 dps, 2.5x3x0.91 mm | chip roughly $4-8 (R) | V (datasheet DS-000347 rev 1.5) | [64] |
| Bosch BMI270 (`bosch-bmi270`) | gyro 0.007 dps/rtHz in performance mode (0.010 normal; was 0.008, recalled), accel 160 ug/rtHz, 0.685 mA (accel + gyro, normal mode), +/-2000 dps, 2.5x3.0x0.83 mm | chip roughly $2-5 (R) | V (datasheet rev 1.5) | [65] |
| CEVA BNO085 on Adafruit 4754 (`ceva-bno085`) | on-chip fusion: rotation / game / gyro-integrated rotation vector; rotation vector 3.5 deg dynamic (2.0 static); game rotation vector 2.5 deg dynamic (1.5 static), 0.5 deg/min drift; +/-2000 dps; noise density not published | 24.95 `UNVERIFIED` (www.adafruit.com refused) | V (BNO08X datasheet v1.16), R (price) | [32][66] |

Derived: 9 mm VIO error at 0.45 m is 1.15 deg. That is above the HiFi 0.3 deg registration target and close to a 96-well pitch (1.29 deg), so plate overlays need object-anchored registration (fiducials or model tracking) on top of VIO. A head IMU is still worth fitting in LoFi: a BNO085 gives 3DoF pose for gating blurry frames and stabilising head-locked UI for $25.

### F3. Eye tracking

| Item (record id) | Rate | Accuracy | Cameras | Integration | Price | Mark | Src |
|---|---|---|---|---|---|---|---|
| Pupil Labs Neon (`pupil-labs-neon`) | gaze up to 200 Hz on newer Companion phones; about 120 Hz on a OnePlus 8 | 1.8 deg uncalibrated, about 1.3 deg with offset correction `UNVERIFIED` (white paper doi:10.5281/zenodo.10420388, cited by the Neon docs; only a search extract agrees; zenodo.org and pupil-labs.com refused) | 2x IR 192x192 @ 200 Hz, 850 nm LEDs; scene 1600x1200 @ 30 Hz, 103 x 77 deg; 9-DoF IMU @ 110 Hz; 1 mic | Android Companion phone over USB-C (power and compute); "Bare Metal" kit (nest PCB + cable) and CAD for custom frames | several thousand EUR, not recorded | V (specs) | [7][8][9] |
| Pupil Core (`pupil-labs-core`) | 200 Hz (V) | 0.6 deg calibrated, lab conditions (V: Pupil platform paper, arXiv:1405.0006, 2014, which gives 0.08 deg precision); precision 0.02 deg `UNVERIFIED` and `CONFLICT` with the paper's 0.08 (pupil-labs.com refused). The Core docs say only "< 1 deg" for the 2D pipeline under ideal conditions and "~1.0-2.0 deg" for 3D (V) | UVC eye cameras; open source (LGPL-3.0, V) | wired to a PC | not recorded; sales status unknown | V (rate, 0.6 deg accuracy, docs accuracy, licence), R (0.02 deg) | [34][67][71] |
| DIY IR cameras + Pupil Core software (`pupil-core-diy-ir`) | camera-dependent | not published: MEASURE | 2 UVC IR cameras + 850 nm LEDs within IEC 62471 exempt limits | Linux PC or Jetson | not priced; the Pupil docs say the DIY kit "is not for commercial use or commercial clients" (V) | R | [34][67] |

Derived: 1.3-1.8 deg is 10-14 mm at 0.45 m. That identifies the tube, rack or panel region, not the well. Neon's scene camera gives 4.5 px per character, so it cannot be the OCR camera. A bought Companion phone counts against the budget.

### F4. Compute options

| Option (record id) | AI throughput | Memory | Power | Price (USD) | Mark | Src |
|---|---|---|---|---|---|---|
| Raspberry Pi 5 8 GB (`rpi-5-8gb`) | CPU only | 8 GB | 27 W (5 A) PSU recommended; **800 mA typical bare board (4.0 W derived)**; USB peripherals capped at 600 mA on a non-5 A supply | 192.50 in stock at Seeed, an approved reseller (V, [69]; record value). Official list 175 (derived: 80 at launch, raised to 95 on 2025-12-01, +30 on 2026-02-02, +50 on 2026-04-01; the 16 GB at 305 on the product page fits the same chain; the 2026-10-01 rise covers only the 2 GB variants); Seeed charges 1.1x list on the 1-8 GB boards | V (power, price) | [3][35][69] |
| Pi Zero 2 W (`rpi-zero-2-w`) | CPU; H.264 1080p30 encode (V) | 0.5 GB | 2 A PSU; 350 mA typical (1.75 W) | 15 | V | [3][36] |
| Compute Module 5 (`rpi-cm5`) | as Pi 5 | 2-16 GB; 55 x 40 x 4.7 mm | not recorded | from 67.50 (2 GB; was 45, recalled) | V (product page) | [35] |
| AI HAT+ 13 TOPS (`rpi-ai-hat-plus-13`) | Hailo-8L 13 TOPS INT8; YOLO11s 91.9 FPS bs1 / 190 bs8; YOLOv8s 110 FPS | none (uses Pi RAM); no LLM/VLM | not published | 70 (V, product page "from $70"; Seeed 13 TOPS listing 70, US 75.99 [69]) | V | [2][4][35][69] |
| AI HAT+ 26 TOPS (`rpi-ai-hat-plus-26`) | Hailo-8 26 TOPS INT8; YOLO11s 111 FPS bs1 / 303 bs8; YOLOv8s 491 FPS | none; no LLM/VLM | Hailo-8 chip 2.5 W typical `UNVERIFIED` (www.hailo.ai redirects to a refused host) | 110 (V, Seeed; US warehouse 119.99 [69]; the listing now shows "Discontinued" (auditor), so find another approved reseller before buying) | V (throughput, price) | [2][5][69] |
| AI HAT+ 2 (`rpi-ai-hat-plus-2`) / Hailo-10H M.2 (`hailo-10h-m2`) | Hailo-10H 40 TOPS INT4; LLM/VLM "up to ~6 billion parameters" | 8 GB on the AI HAT+ 2 (V); M.2 module RAM `UNVERIFIED` | ~2.5 W `UNVERIFIED` | 200 for the AI HAT+ 2 (product page; Seeed 200, US 216.99, in stock [69]; launch press price 130; `CONFLICT` resolved, though 130 + the 2026-04-01 rise of 50 gives 180) | V (specs, price) | [2][19][20][69] |
| Jetson Orin Nano Super dev kit (`nvidia-jetson-orin-nano-super-devkit`) | 67 TOPS; YOLO26s FP16 7.17 ms | 8 GB, 102 GB/s | 7 / 15 / 25 W | 399 MSRP today (NVIDIA Jetson FAQ); 249 at the Dec 2024 launch | V (specs, price) | [6][37] |
| **Orin NX 16 GB, reComputer J4012 (owned)** (`seeed-recomputer-j4012`) | 100 TOPS; YOLO26s FP16 6.41 ms on this exact model | 16 GB, 102.4 GB/s | nvpmodel 10 / 15 / 25 W + MAXN; 9-19 V input; Seeed warns not to enable MAXN SUPER on this carrier | owned; market 1,451.99 on Seeed's own page (US warehouse, in stock; 1,399 from CN/DE), which settles the HiFi design's 1,451.99 vs 1,668.18 `CONFLICT` | V (Ultralytics, Seeed wiki, NVIDIA JetPack 6.2 post, Seeed store [69]) | [6][37][58][69] |
| Jetson AGX Orin 64 GB dev kit (`nvidia-jetson-agx-orin-64gb-devkit`) | 275 TOPS | 64 GB, 204.8 GB/s | 15-60 W | 3,499 MSRP today (NVIDIA Jetson FAQ; was 1,999, recalled) | V (specs, price) | [6][37][38] |
| Jetson AGX Thor dev kit (`nvidia-jetson-agx-thor-devkit`) | 2,070 TFLOPS (FP4 sparse) | 128 GB, 273 GB/s | 40-130 W | 5,499 MSRP today (NVIDIA Jetson FAQ); 3,499 at launch (Aug 2025) | V (NVIDIA Jetson modules page, FAQ, launch blog) | [38] |
| Snapdragon AR1+ Gen 1 (`qualcomm-snapdragon-ar1-plus-gen1`) | not published | n/a | n/a | in Rokid Glasses 2: CNY 3,699, China only; international launch planned at CES 2027 | S (`data/cots-display-glasses.yaml#rokid-glasses-2`) | [23][24] |
| Snapdragon XR2+ Gen 2 (`qualcomm-snapdragon-xr2-plus-gen2`) | not published | n/a | n/a | via Galaxy XR, $1,799 (S, `data/enterprise-ar-headsets.yaml#samsung-galaxy-xr`) | S / R (4.3K per eye at 90 fps, 12+ cameras: search extract only, www.qualcomm.com refused) | [39] |
| Rockchip RK3588 (`rockchip-rk3588`) | 6 TOPS INT8 NPU; RKLLM w8a8 decode: Gemma 4 E2B 11.1 tok/s; Qwen2.5-VL-3B image encoder 2.93 s + prefill 1.12 s + 8.66 tok/s (RKLLM benchmark) | board-dependent | 9-19 V DC input (reComputer RK3588-30); typical draw not recorded | 279 for the Seeed reComputer RK3588-30 box (V, store page via WebFetch; the page's SKU table ties the priced SKU 100071234 to 8 GB RAM, auditor); bare boards (Orange Pi 5, ROCK 5) are on hosts this sandbox cannot reach | V | [40][81] |
| Pixel 10 / iPhone 17 (`google-pixel-10`, `apple-iphone-17`) | NPU TOPS not published; MiniCPM-V 4.7 (35B-A3B) 13 tok/s on iPhone 17 Pro Max (vendor claim; S, `data/procedural-error-detection-ai.yaml#minicpm-v-4-7`) | not recorded | not recorded | 799 each `UNVERIFIED` (launch prices: Pixel 10 128 GB, iPhone 17 256 GB; search extracts only, vendor stores refused by the proxy and by WebFetch) | R / S | [41] |

### F5. Measured throughput that sizes the pipeline

| Workload | Hardware | Number | Unit | Mark | Src |
|---|---|---|---|---|---|
| YOLO11s 640 px, batch 1 (hardware mAP 45.1) | Hailo-8L (13 TOPS) | 91.9 | FPS | V | [4] |
| YOLO11s 640 px, batch 1 | Hailo-8 (26 TOPS) | 111 | FPS | V | [5] |
| YOLO11s 640 px, batch 8 | Hailo-8L / Hailo-8 | 190 / 303 | FPS | V | [4][5] |
| Note: Hailo measured on an x86 host over PCIe Gen 3 x4; the Pi 5 gives the HAT one lane | | | | V | [4][5] |
| YOLO26s TensorRT FP16, inference only | Orin NX 16 GB (J4012) / Orin Nano Super | 6.41 / 7.17 | ms | V | [6] |
| YOLO11s TensorRT FP16 | Orin NX 16 GB | 7.31 (was 7.9 from the repo doc; no Ultralytics table gives 7.9) | ms | V (`ultralytics-yolo11s`) | [56] |
| Gemma 4 E2B decode, batch 1 (llama.cpp / with MTP) | Orin Nano Super (same 102 GB/s as our NX) | 21.3 / 43.4 | tok/s | V ([15] re-read 2026-12-04; S `data/procedural-error-detection-ai.yaml#gemma-4-e2b-jetson`) | [15] |
| Qwen3.5-4B decode, batch 1 (llama.cpp / with MTP) | Orin Nano Super | 10.2 / 21.6 | tok/s | V ([15] re-read; S `#qwen3-5-4b-jetson`) | [15] |
| Gemma 4 E2B decode (vLLM / with MTP) | AGX Orin | 51.0 / 134 | tok/s | V ([15] re-read) | [15] |
| Gemma 4 E2B / Qwen3.5-4B decode (vLLM) | AGX Thor | 69.4 / 56.1 | tok/s | V ([15] re-read) | [15] |
| LLM on Hailo-10H vs Pi 5 CPU | AI HAT+ 2 | the Pi 5 CPU was faster; the NPU was slightly more energy-efficient | qualitative | W (not re-read: www.jeffgeerling.com is not on the allowed host list; the test's GitHub issue, read via WebFetch, has no token/s figures, only a commenter's "Hailos 10H eat ~3W each" and Geerling's remark that the PCIe power limit is "5W as rated by Raspberry Pi") | [21][85] |

Derived latency budget. A 30-token verdict decodes in about 1.4 s on the J4012 (Gemma 4 E2B, llama.cpp proxy), 0.6 s on an AGX Orin with vLLM and 0.2 s with MTP. Image prefill and encoding are not published and come on top. LoFi R-AI-2 (4 s) is reachable on the owned J4012. HiFi R-AI-2 (1.5 s) needs AGX-Orin-class hardware or very short outputs. The fast path (detector at 6-9 ms on Jetson, 9-11 ms per frame on Hailo) fits R-AI-1 (600 / 250 ms) with a wide margin, so the latency is the camera, the network and the rule logic.

### F6. Power: packs, runtime and hot swap

| Item (record id) | Number | Unit | Mark | Src |
|---|---|---|---|---|
| USB PD 3.1 (`usb-pd-3-1`) | SPR 100 (20 V 5 A); EPR 240 (48 V 5 A); PPS about 3.3-21 V | W | R (100/240 W and 28/36/48 V agree with a search extract of the USB-IF PD 3.1 announcement; www.usb.org refused; search extracts of the EU common-charger texts on eur-lex also give "up to 240 Watts" at 48 V max, but eur-lex returns an empty page to curl and WebFetch) | [42][84] |
| FAA spare lithium batteries (`faa-lithium-battery-carry-on`) | <= 100 Wh without approval; 101-160 Wh with airline approval, max 2 spares; carry-on only | Wh | R | [43] |
| 20,000 mAh bank (`stat-power-bank-energy`) | 74 (3.7 V) | Wh | derived | - |
| Anker 737 / PowerCore 24K (`anker-737-power-bank-24k`) | 86.4 Wh, 140 W max, about 630 g (137 Wh/kg derived) | Wh, W, g | R (agrees with search extracts of anker.com; 607-632 g across Anker pages; host refused) | [44] |
| Pi 5 power input | 5 V only; a 5 V 3 A bank works with a 600 mA USB cap | V, A | V | [3] |
| J4012 power input | 9-19 V: needs a PD trigger at 15 V (or 12 V), never 20 V | V | V (Seeed wiki, reComputer J30/40 spec table) | [58] |
| LoFi load (`stat-belt-pack-runtime.load_lofi_w`) | about 10 (Pi 5 6 `ASSUMED` + HAT 2.5 + sensors 1 + glasses 0.5) | W | `ASSUMED` | - |
| HiFi load (`stat-belt-pack-runtime.load_hifi_w`) | about 25 (J4012 15 W mode + 5 cameras/IMU/IR 4 + display 4 + DC-DC 2) | W | `ASSUMED` | - |

Runtime, derived as runtime_h = Wh x 0.85 / W:

| Pack | LoFi 10 W | LoFi-B thin node 2.5 W | HiFi 25 W |
|---|---|---|---|
| 37 Wh (10,000 mAh; the current LoFi BOM line) | 3.1 h | 12.6 h | 1.3 h |
| 74 Wh (20,000 mAh) | 6.3 h | 25 h | 2.5 h |
| 99 Wh (26,800 mAh, airline limit) | 8.4 h | 34 h | 3.4 h |

Hot swap (R-WER-3). A plain power bank renegotiates USB-PD when a charger or second load is attached, and the output can drop for a moment. This is `ASSUMED`; MEASURE it per bank. For HiFi, OR two PD sources onto a 15 V bus with an ideal-diode controller, and add a small buffer cell or supercapacitor so the Jetson rides through a swap (design `ASSUMED`). LoFi can avoid hot swap altogether by using one 99 Wh pack per shift.

### F7. Audio in noise

| Item (record id) | Number | Unit | Mark | Src |
|---|---|---|---|---|
| OSHA PEL / action level / exchange (`osha-1910-95-noise`) | 90 / 85 / 5 | dBA, dB | V (eCFR, Table G-16 and (c)(2)) | [45] |
| NIOSH REL / exchange (`niosh-rel-noise`) | 85 / 3 | dBA, dB | V (criteria document) | [46] |
| NRR derating for dBA (S, `data/aviation-mx-domain.yaml#osha-1910-95-appb-nrr-derating`) | NRR - 7 | dB | V (eCFR, 1910.95 Appendix B) | [45] |
| Biosafety cabinet noise limit (`nsf-ansi-49-bsc-noise`) | 67 (access opening < 12 in, background <= 57 dBA; 69 for larger openings) | dBA | R (search extract of an NSF ballot and an NIH spec agree; standard paywalled, hosts refused). Secondary, V: a 2026 field study of 1,803 cabinet tests applies the same 67 dB(A) limit under Chinese standards and measured median 64.2 / 65.1 dB(A) (domestic / imported) | [47][82] |
| Speech at 1 m, normal / raised / loud / shout (`ansi-s3-5-speech-levels`) | 62.35 / 68.34 / 74.85 / 82.30 | dB SPL | R `UNVERIFIED` (standard paywalled); cross-check: a power sum of the Table 3 band spectra as transcribed in Google's open SII code gives 62.36 / 68.28 / 74.86 / 82.36 dB, within 0.06 dB (V, secondary) | [48][68] |
| Hangar / ramp noise (repo design inputs) | 75-95 / 85-110 | dBA | `ASSUMED` | S |
| R-SNS-4 ASR target | 75 (LoFi) / 90 (HiFi) | dBA | requirement | repo |

Derived speech-to-noise ratio at the mic, raised voice. Distance gain is 20 log10(100 cm / d), free field, `ASSUMED`. The calculation mixes overall dB SPL speech with dBA noise, so it is approximate:

| Mic | Distance | Speech at mic (dB) | SNR at 67 dBA (lab BSC) | at 75 dBA | at 95 dBA (hangar) |
|---|---|---|---|---|---|
| Close-talk boom (`shokz-opencomm2`, `3m-peltor-ws-alert-xpi`) | 2.5 cm | 100 | +33 | +25 | +5, before the boom's noise-cancelling gain |
| Glasses-frame air mic | 10 cm | 88 | +21 | +13 | -7 |
| Bench beam-forming array (`seeed-respeaker-xvf3800`) | 75 cm | 71 | +4 | -4 | -24 |
| Bone-conduction sensor on frame (`st-lis25ba`) | skull | not airborne: SNR set by coupling | high (R) | high (R) | high, but band-limited (R) |

| ASR model (record id) | Size | Accuracy | Edge notes | Mark | Src |
|---|---|---|---|---|---|
| Whisper large-v2 (`openai-whisper-large-v2`) | 1550 M params, ~10 GB VRAM | 2.7% WER LibriSpeech test-clean (paper Table D.1.1, greedy); WER rises steeply below about 10 dB SNR (paper Figure 5, not transcribed) | turbo 809 M, ~6 GB, ~8x faster; small 244 M ~2 GB; base 74 M; tiny 39 M; .en better at tiny/base | V | [10][49] |
| NVIDIA Parakeet TDT 0.6B v2 (`nvidia-parakeet-tdt-0.6b-v2`) | 600 M | 6.05% average WER, Open ASR Leaderboard; with MUSAN noise 6.95% at 10 dB SNR, 11.88% at 0 dB, 20.26% at -5 dB; RTFx 3380 (batch 128, datacentre GPU) | Jetson throughput not recorded | V (model card) | [50] |
| Moonshine (`useful-sensors-moonshine`) | tiny 27.1 M / base 61.5 M (2024 paper, Table 1); now streaming models down to ~1 MB | vendor: largest model "higher accuracy than Whisper Large V3" (no table) | pip `moonshine-voice`; Pi, Linux, Android, iOS; MIT for streaming models | V (README, paper) | [11][57] |
| whisper.cpp (`whisper-cpp`) | runtime | n/a | CPU/CUDA; MIT; README lists Raspberry Pi; MEASURE on Pi 5 and J4012 | V (licence, README) | [51] |

Hearing protection. The Shokz OpenComm2 (bone-conduction playback, boom mic, $199 `UNVERIFIED`: shokz.com refused; US retailer search extracts show $199.95 and Shokz UK lists up to 16 h talk time; a later extract of Shokz's own pages gives $159.95 for the Bluetooth-only 2025 Upgrade vs $199.95 for the UC version with the USB dongle, `CONFLICT`, and 33-35 g `UNVERIFIED`) leaves the ear canal free for earplugs. Its UC version has a USB dongle that avoids Bluetooth HFP on Linux (R). The 3M PELTOR WS ALERT XPI (Bluetooth earmuff with a boom mic, NRR 25 dB `UNVERIFIED`: no US NRR found; 3M's EU datasheet gives SNR 30 dB for the headband, by search extract) is the ramp option. Glasses temples break the earmuff seal and cut real attenuation; the size of the loss is not recorded. So the HiFi frame needs thin, flat temples.

### F8. Connected tools and instruments: can a third party read the value live?

| Tool (record id) | Link | Live third-party feed | Evidence | Mark | Src |
|---|---|---|---|---|---|
| METTLER TOLEDO balances, MT-SICS (`mettler-toledo-mt-sics`) | RS-232 / USB / Ethernet | **Yes**: documented ASCII command set (stable and immediate weight) | vendor reference manual (not reachable); third-party libraries implement it over RS-232 | R (vendor), V (library README, secondary) | [52][59] |
| Sartorius balances (SBI; Cubis II) | serial / USB; Cubis II: USB, RS-232 (not on high-capacity micro balances) and Ethernet, WLAN via USB | SBI: yes, documented (R). Cubis II: Sartorius says it is "standard-equipped to support ASCII and SICS communication protocols" and can "communicate with other manufacturers' software" (V) | Cubis II interfaces page (www.sartorius.com answers curl with 403; read via WebFetch, 2026-12-04); SBI manual not read | V (Cubis II), R (SBI) | [52][83] |
| Atlas Copco Saltus MWR-TA Wi-Fi wrench (`atlas-copco-saltus-mwr-ta`) | Wi-Fi to tightening controller | **Yes at the controller**: Atlas Copco Open Protocol (TCP, example port 4545, last-tightening subscription), implemented by third parties for PowerFocus 4000/6000, PowerMacs, Stanley Alpha 4; whether the MWR-TA reaches it directly is not verified | third-party library README; GE engine-assembly pilot (+8-12% efficiency, real-time torque check) | V (library, secondary `UNVERIFIED`), S (pilot) | [22][25] |
| Snap-on ConnecTorq (`snap-on-connectorq`) | Bluetooth LE to the ConnecTorq app (search extract of the app listing) | not found: no GATT spec, SDK or export found | app listing extract | R | [53] |
| Norbar NorTronic (`norbar-nortronic`) | Bluetooth model with a "plaintext protocol"; TDS PC software over USB or wireless (search extract of Norbar's product page; was "stores and downloads to a PC", recalled) | **possibly yes**: Norbar says the Bluetooth model streams live torque and angle to your own software (extract only; www.norbar.com answers curl with a Cloudflare 403). Part numbers, all from search extracts (`UNVERIFIED`): 43536 = 1/2 in 20-200 N m BLE, 43506 = same range on 915 MHz (no BLE), live ASCII mode via the USB Bluetooth Smart adapter #43513; a B-37 search found only Norbar's 868/915 MHz USB Wireless Adapter sheet (34400) and RS's 43508 (868 MHz adapter) | product listing extract | R (extract, `UNVERIFIED`) | [53] |
| CDI (Snap-on), Mountz, Tohnichi, Stahlwille | not researched this cycle | unknown | - | - | - |
| Gilson PIPETMAN M Connected (`gilson-pipetman-m-connected`) | Bluetooth to PipettePilot / TRACKMAN Connected (R) | no public BLE GATT spec or SDK found | none read | R | [54] |
| Gilson TRACKMAN Connected (`gilson-trackman-connected`) | tablet-guided pipetting and records (R) | unknown (www.gilson.com refused) | none read | R | [54] |
| Sartorius Picus 2 (`sartorius-picus-2`) | not verified | unknown | none read | R | [55] |
| Eppendorf, Integra (VIAFLO / VOYAGER) | not researched this cycle | unknown | - | - | - |

Reading: R-SNS-5 LoFi (>= 1 connected instrument) is met by a lab balance over MT-SICS or SBI, with no BLE work. R-SNS-5 HiFi (>= 2) has one documented torque feed: Atlas Copco Open Protocol via a controller, at industrial prices. A second candidate needs checking: the Norbar NorTronic Bluetooth, which Norbar's product listing (search extract only) says streams live torque and angle over a plaintext Bluetooth protocol to the user's own software. A connected pipette with an open API is not confirmed. The fallback is OCR of the pipette volume display (3-4 mm digits, so the full-res camera mode).

### F9. Recommended stacks (sensing + compute + power + audio; display optics excluded)

| Stack (record id) | Head-borne add (g) | Belt (g) | Power (W) | Pack (Wh) | Runtime (h) | Cost (USD) | Meets | Misses / risk |
|---|---|---|---|---|---|---|---|---|
| **LoFi-A (recommended)** (`stack-scp-lofi-pi5-belt`): Camera Module 3 on the temple; Pi 5 8 GB + AI HAT+ 26 TOPS + active cooler on the belt; 74 Wh PD bank; wired boom headset | 15 `ASSUMED` | 650 `ASSUMED` | 10 `ASSUMED` | 74 | 6.3 (8.4 on 99 Wh) | 506.69, itemised in the record (9 lines; Pi 5 8 GB 192.50 and AI HAT+ 26 TOPS 110 at Seeed; cooler, microSD, 73 Wh Baseus bank and pouch from `data/lofi-parts.yaml`; clip/flex and headset `ASSUMED`). Was 435, and 355 before that. With a $599 display and $7 Z87 OTG spectacles: $1,112.69, over the $1k cap; the 13 TOPS HAT gives $1,072.69; the display limit is $486.31 (derived). The optional VLM server is excluded | R-SNS-1/2 (full-res stills: 20 px), R-AI-1 offline, R-WER-2/3, R-SNS-5 via balance | 1 m CSI ribbon from temple to belt is fragile (needs an extender or UVC); VLM needs the owned J4012 over Wi-Fi; hangar voice not covered |
| **LoFi-B** (`stack-scp-lofi-thin-node`): Camera Module 3 + Pi Zero 2 W streaming H.264 over Wi-Fi to the owned J4012 / mini PC | 25 on the strap (15 if the Zero is in a pocket) `ASSUMED` | 250 `ASSUMED` | 2.5 `ASSUMED` (1.75 bare, V) | 37 | 12.6 | 1,606.94 with the J4012 at market ($1,451.99), as README.md requires for owned items; the worn and carried parts are $154.95 (was 145 with compute at $0; microSD added). Over the LoFi cap, so a bench rig, not a LoFi build | lightest; all AI on the J4012 | needs a local AP (ramp) and is network-dependent; the latency added by Wi-Fi and encoding is not measured; 2.4 GHz-only Wi-Fi |
| **HiFi** (`stack-scp-hifi-orin-belt`): world AF camera + 2x OV9281 global-shutter + ICM-42688-P + 2 DIY IR eye cameras on the frame; owned J4012 at 15 W on the belt; AGX Orin 64 GB on-prem; 3x 99 Wh packs with an ideal-diode OR and buffer; PELTOR XPI (ramp) + OpenComm2 (lab) | 45 `ASSUMED` | J4012 mass not published + about 630-730 per pack | 25 `ASSUMED` | 99 per pack | 3.4 per pack; hot swap for 8 h | 6,739.96, itemised in the record (10 lines, excluding connected tools): the J4012 now at market ($1,451.99) and 3 Anker Prime 26K packs ($689.97, `UNVERIFIED`); 5 lines stay `ASSUMED`. Was 4,928 with the J4012 at $0 and packs at $330 `ASSUMED`, and 3,428 with the AGX Orin at $1,999. With about $3.4k of optics the build is about $10.1k, over the $10k cap; AGX Thor instead adds $2,000 (derived) | R-AI-2 1.5 s (AGX Orin decode 51-134 tok/s), R-AI-3 offline, R-SNS-4 90 dBA with a boom mic, R-WER-2 | J4012 on a belt is heavy and needs airflow; DIY eye-tracking accuracy unmeasured; second open connected tool not confirmed; prices recall |

## Implications

### LoFi (<= $1k)

- Buy Camera Module 3 (standard, not Wide). Read labels and pipette displays from full-resolution frames (about 14 fps) or stills on demand. Run activity and hand tracking from the 2304x1296p56 mode. The Wide variant fails R-SNS-1 in every mode (12.9 px at most).
- Use the AI HAT+ 26 TOPS ($110) only if two networks must run at once (e.g. a hand/pose model plus the object detector). Batch-8 throughput is 59% higher. For one detector at camera rate the 13 TOPS HAT ($70) is within 21% and saves $40.
- Replace the BOM's "10 Ah" bank. At 37 Wh it gives about 3.1 h at 10 W, just over R-WER-2. A 74 Wh bank gives 6.3 h and a 99 Wh bank covers the shift (8.4 h). A 74-99 Wh bank weighs about 450-730 g (derived at 137-160 Wh/kg). 5 V 3 A banks are fine for a Pi 5 with a CSI camera and HAT, but USB is capped at 600 mA.
- Plan VLM checks on the owned J4012 over Wi-Fi: about 1.4 s for a 30-token Gemma 4 E2B verdict plus image prefill, inside the 4 s LoFi target. Do not count on the AI HAT+ 2 for VLM latency.
- Connected instrument: integrate a lab balance over MT-SICS or SBI first. It is documented and has no BLE risk. Read pipette volumes by OCR.
- Audio: a wired close-talk boom headset gives about +25 dB SNR at 75 dBA (derived), which meets R-SNS-4 LoFi. A glasses-frame mic does not work in the hangar.
- Build LoFi-B first as a bench rig. Its worn and carried parts cost $154.95; it runs on the owned J4012, which at market ($1,451.99) puts the stack at $1,606.94, so it is a measurement rig, not a LoFi build (derived). It gives the first latency and recognition measurements.

### HiFi (<= $10k)

- Run the fast path on the owned Orin NX at 15 W: YOLO26s at 6.4 ms, VIO, eye tracking and ASR. Run the slow path on an AGX Orin 64 GB server ($3,499 MSRP, V; was $1,999, recalled): 51 tok/s Gemma 4 E2B, 134 with MTP. AGX Thor ($5,499 MSRP, V; $3,499 at launch; 69 tok/s) breaks the $10k total with about $3.4k of optics. With the owned J4012 costed at market ($1,451.99, V), the AGX Orin stack is $6,739.96 and also breaks it, at about $10.1k with the optics (derived), so an on-prem server fits only with cheaper optics or a cheaper line elsewhere.
- For VIO, use 2x OV9281 global shutter + ICM-42688-P (gyro noise 0.0028 vs 0.007 dps/rtHz: about 2.5x lower than a BMI270 in performance mode, 3.6x in normal mode; both datasheets, V) with Basalt (BSD) rather than ORB-SLAM3 (GPLv3). Expect about 1 cm ATE, not 0.3 deg overlay accuracy. Add fiducials on plates and fixtures for registration.
- Eye tracking: Neon is the bought benchmark (200 Hz, Bare Metal kit for custom frames, needs a Companion phone). DIY IR cameras on Pupil Core software are the budget path, and their accuracy must be measured. At 1.3-1.8 deg, gaze can select a rack or panel region, not a well.
- Power: about 25 W means 3.4 h per 99 Wh pack. Use three airline-legal packs or two plus a mid-shift charge, with a 15 V ideal-diode OR and a buffer for no-reboot swaps (R-WER-3).
- Ramp voice: hearing-protection Bluetooth headset with a boom mic (about +5 dB raw SNR at 95 dBA, plus its noise cancelling). Use thin flat temples so the muff seals. Bone-conduction sensing (LIS25BA-class) is a frame-integrated option to prototype and MEASURE.
- Connected tools: budget for an Atlas Copco Open Protocol path (controller-based) or a wrench with a documented BLE/serial feed. The $600 wrench and $900 pipette BOM lines are unsupported until an API is found.

## Open questions

1. What do raspberrypi.com product pages list today for Pi 5 8 GB, CM5, Camera Module 3, AI Camera and AI HAT+ 13/26/2 prices? Confirm or replace the $95 (Pi 5) and $130 vs $200 (AI HAT+ 2) CONFLICTs. Partly answered by verifier A 2026-12-04: Pi 5 8 GB $175 (derived from the price-rise posts), CM5 from $67.50, Camera Module 3 from $25, AI Camera $70, AI HAT+ (13 TOPS) from $70, AI HAT+ 2 $200. Answered by verifier A's B-37 pass (Seeed Studio store pages, [69]): Camera Module 3 Wide $35, Camera Module 2 $15 (out of stock; was $25 recalled), HQ $50, GS $50, AI HAT+ 13 TOPS $70, AI HAT+ 26 TOPS $110, AI HAT+ 2 $200, Pi 5 8 GB $192.50 (1.1x the $175 list). Still open: a page that states the official Pi 5 8 GB list price, and why the AI HAT+ 2 is $200 when $130 + $50 = $180.
2. What is the full-resolution frame rate and rolling-shutter readout time of the IMX708 on a Pi 5? Run `rpicam-hello --list-cameras` and a strobe test. Is 14 fps at 4608x2592 enough for pipette-display OCR during motion?
3. Which autofocus camera works on the J4012 (JetPack 6.2, J401 carrier) without custom kernel work? Check the Arducam IMX519 Jetson driver, an IMX708 or IMX519 UVC module, and the IMX355 Camera Module 2 against the Seeed wiki.
4. Does a 1.0-1.2 m CSI-2 flex (or a CSI-to-HDMI extender) carry the IMX708 at 2304x1296p56 reliably from temple to belt? MEASURE frame drops.
5. What is the measured Pi 5 + AI HAT+ 26 TOPS + Camera Module 3 draw (W) running YOLO11s at 30 fps, and the YOLO11s FPS through the Pi's single PCIe lane? MEASURE with a USB-C power meter.
6. What are the J4012's mass (g) and wall draw at 15 W mode with cameras attached? Weigh and MEASURE.
7. What image prefill (time to first token) do Gemma 4 E2B and Qwen3.5-4B take for one 640-1024 px frame on the J4012? This decides R-AI-2. MEASURE with llama.cpp and vLLM.
8. What WER do Whisper turbo, Parakeet TDT 0.6B and Moonshine reach on speech recorded through (a) a boom mic and (b) a frame mic, under 75, 85 and 95 dBA hangar-noise playback? Record a 50-phrase command set.
9. Does a bone-conduction accelerometer (ST LIS25BA or a Sonion or Knowles voice pick-up) on a glasses nose pad or temple give usable ASR input? Check its bandwidth (Hz) and SNR in 95 dBA. Read the datasheet, then MEASURE.
10. How much does a glasses temple reduce the real attenuation of the PELTOR XPI and similar earmuffs? Search 3M technical bulletins or published studies on spectacles and earmuff attenuation.
11. Which electronic torque wrenches publish a BLE GATT profile, SDK or serial protocol, and at what price? Check Snap-on ConnecTorq, CDI, Norbar, Mountz, Tohnichi (CEM-BTD) and Stahlwille, and whether the Atlas Copco MWR-TA reaches Open Protocol without a PowerFocus controller.
12. Do the Gilson PIPETMAN M Connected, Sartorius Picus 2, Eppendorf or Integra VIAFLO expose live volume and step events to third-party software (BLE spec, SDK, LIMS export)? Ask vendor support.
13. What are the gyro and accel noise densities and the current draw on the BMI270 and ICM-42688-P datasheets, and the BNO085 rotation-vector accuracy? Read the Bosch, TDK and CEVA datasheets. Answered by verifier A 2026-12-04 (F2, [64]-[66]); TDK's newest datasheet revision (invensense.tdk.com, refused) was not compared.
14. What do 99 Wh USB-C PD banks with 15 V output weigh (g), and do they drop output when a charger is plugged in? Weigh two candidates and MEASURE with an oscilloscope on the 15 V rail.
15. Can an individual buy a Snapdragon AR1+ development kit, or only glasses (Rokid Glasses 2 outside China after CES 2027)?
16. What are the current OAK-D SR, OAK4 D and RealSense D405 prices, masses (g) and power (W)? Check the Luxonis and RealSense stores. Partly answered (verifier A, B-37 pass): D405 $467.99 at Seeed's US warehouse ($419.99 CN/DE), 60 g and 42 x 42 x 23 mm on the reseller page ([69]); OAK-D SR power 2.5-3 W base (Luxonis docs). OAK prices and the OAK-D SR mass still need shop.luxonis.com or cdn.shopify.com (refused).

## Sources

1. Raspberry Pi documentation source, camera hardware specification: https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/hardware-specification.adoc (V)
2. Raspberry Pi documentation source, AI HAT+: https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/ai-hat-plus/about.adoc (V)
3. Raspberry Pi documentation source, power supplies: https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc (V)
4. Hailo Model Zoo, Hailo-8L object detection: https://github.com/hailo-ai/hailo_model_zoo/blob/master/docs/public_models/HAILO8L/HAILO8L_object_detection.rst (V)
5. Hailo Model Zoo, Hailo-8 object detection: https://github.com/hailo-ai/hailo_model_zoo/blob/master/docs/public_models/HAILO8/HAILO8_object_detection.rst (V)
6. Ultralytics, NVIDIA Jetson guide (docs source): https://github.com/ultralytics/ultralytics/blob/main/docs/en/guides/nvidia-jetson.md (V)
7. Pupil Labs docs, Neon data streams: https://github.com/pupil-labs/pupil-docs/blob/master/neon/data-collection/data-streams/index.md (V)
8. Pupil Labs docs, Neon module technical overview: https://github.com/pupil-labs/pupil-docs/blob/master/neon/hardware/module-technical-overview/index.md (V)
9. Pupil Labs docs, make your own frame: https://github.com/pupil-labs/pupil-docs/blob/master/neon/hardware/make-your-own-frame/index.md (V)
10. OpenAI Whisper README: https://github.com/openai/whisper/blob/main/README.md (V)
11. Moonshine README: https://github.com/usefulsensors/moonshine/blob/main/README.md (V)
12. Campos et al., ORB-SLAM3: https://arxiv.org/abs/2007.11898 (abstract: 3.6 cm EuRoC, 9 mm TUM-VI; V, verifier A) and https://github.com/UZ-SLAMLab/ORB_SLAM3 (GPLv3; V)
13. OpenVINS: https://github.com/rpng/open_vins/blob/master/ReadMe.md (GPL-3.0; V, verifier A)
14. Basalt: https://gitlab.com/VladyslavUsenko/basalt; licence read in the GitHub mirror https://github.com/VladyslavUsenko/basalt-mirror/blob/master/LICENSE (BSD-3-Clause; V, verifier A)
15. NVIDIA Jetson AI Lab benchmarks (read by the sibling note `procedural-error-detection-ai`): https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/data/benchmarks.json (S)
16. Luxonis OAK-D SR docs: https://docs.luxonis.com/hardware/products/OAK-D%20SR.md (MinZ, ideal range, OV9782 FOV, power; V, verifier A)
17. Luxonis store, OAK-D SR: https://new-store.luxonis.com/products/oak-d-sr (W)
18. Arducam, OAK-D SR listing: https://www.arducam.com/oak-d-sr.html (W, reseller `UNVERIFIED`)
19. Raspberry Pi AI HAT+ 2 product page: https://www.raspberrypi.com/products/ai-hat-plus-2 (W)
20. The Register, AI HAT+ 2 launch: https://www.theregister.com/2026/01/15/pi_5_ai_hat_2/ (W)
21. Jeff Geerling, AI HAT+ 2 test: https://www.jeffgeerling.com/blog/2026/raspberry-pi-ai-hat-2 (W)
22. node-open-protocol README (Atlas Copco Open Protocol library, ST-One): https://github.com/st-one-io/node-open-protocol/blob/master/README.md (V, secondary)
23. Notebookcheck, Rokid Glasses 2 launch (AR1+): https://notebookcheck.net/Rokid-Glasses-2-launch-with-upgraded-design-bigger-battery-and-Dolby-Audio-support.1435436.0.html (S)
24. Android Headlines, Rokid Glasses 2: https://www.androidheadlines.com/2026/10/rokid-glasses-2-rokid-color-smart-glasses.html (S)
25. Aviation Week, GE Aviation / Upskill pilot with Wi-Fi wrench: https://aviationweek.com/upskill-unveils-ge-aviation-smart-glasses-pilot (S)
26. Ultralytics Jetson guide (rendered): https://docs.ultralytics.com/guides/nvidia-jetson/ (R)
27. Arducam (product pages for IMX519, OV64A40, OV9281, ToF): https://www.arducam.com (R; superseded by the Arducam docs pages in [62])
28. Sony IMX586 announcement (July 2018): https://www.sony-semicon.com (R)
29. Luxonis docs (OAK-D Lite, OAK4): https://docs.luxonis.com (R; see the deep links in [63])
30. RealSense D405: https://www.realsenseai.com (R)
31. TDK ICM-42688-P and Bosch BMI270 datasheets: https://invensense.tdk.com and https://www.bosch-sensortec.com (R; vendor hosts refused, the datasheets were read from copies in [64][65])
32. Adafruit BNO085 breakout: https://www.adafruit.com/product/4754 (R; host refused, price not re-read)
33. Repository build guide (read 2026-10): docs/arhud-build-src/parts/02b_bom.html, 04_b2.html, 05_b3.html, 06_b4.html (repo)
34. Pupil Labs Core: https://pupil-labs.com/products/core (R; host refused) and https://github.com/pupil-labs/pupil (LGPL-3.0; V); Core docs in [67]
35. Raspberry Pi price-rise posts, read by verifier A via WebFetch (curl refused): https://www.raspberrypi.com/news/1gb-raspberry-pi-5-now-available-at-45-and-memory-driven-price-rises/ (2025-12-01: Pi 5 8 GB $80 to $95), https://www.raspberrypi.com/news/more-memory-driven-price-rises/ (2026-02-02: +$30 for 8 GB), https://www.raspberrypi.com/news/a-new-3gb-raspberry-pi-4-for-83-75-and-more-memory-driven-price-increases/ (2026-04-01: +$50 for 8 GB, +$50 for the AI HAT+ 2), https://www.raspberrypi.com/news/price-increases-for-2gb-raspberry-pi-4-and-raspberry-pi-5/ (2026-10-01: only the 2 GB variants, +$12.50; 8 GB unchanged; read by the auditor); product pages https://www.raspberrypi.com/products/raspberry-pi-5/ (16 GB "$305"), https://www.raspberrypi.com/products/compute-module-5/ ("from $67.50"), https://www.raspberrypi.com/products/ai-hat/ ("from $70"), https://www.raspberrypi.com/products/ai-hat-plus-2/ ("$200") (V, verifier A)
36. Raspberry Pi Zero 2 W: https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/ ("$15", 512 MB, H.264 1080p30 encode; V, verifier A)
37. NVIDIA Jetson modules and Orin Nano Super dev kit: https://developer.nvidia.com/embedded/jetson-modules and https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/nano-super-developer-kit/ (R; www.nvidia.com refused). Read instead by verifier A: https://developer.nvidia.com/embedded/faq (MSRP table: Orin Nano Super Developer Kit $399, AGX Orin 64GB Developer Kit $3,499), https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/ (67 TOPS, 8 GB, 102 GB/s, 7/15/25 W, $249 launch), https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/ (Table 1, Orin NX 16 GB modes), https://developer.nvidia.com/blog/delivering-server-class-performance-at-the-edge-with-nvidia-jetson-orin/ (AGX Orin 275 TOPS, 15-60 W, 204.8 GB/s) and https://wiki.seeedstudio.com/reComputer_J4012_Flash_Jetpack/ (J4012 spec table) (V)
38. NVIDIA Jetson Thor: https://developer.nvidia.com/embedded/jetson-modules (Thor series and T5000 spec table), https://developer.nvidia.com/embedded/faq (MSRP table: AGX Thor Developer Kit $5,499, AGX Orin Developer Kit $3,499) and https://developer.nvidia.com/blog/introducing-nvidia-jetson-thor-the-ultimate-platform-for-physical-ai/ (launch price $3,499) (V, verifiers A and B)
39. Sibling record `data/enterprise-ar-headsets.yaml#samsung-galaxy-xr` (S)
40. Rockchip RKLLM: https://github.com/airockchip/rknn-llm and its https://github.com/airockchip/rknn-llm/blob/main/benchmark.md (V, verifier B); NPU 6 TOPS@INT8 from the Radxa NX5 (RK3588S) spec, https://github.com/radxa-docs/docs/blob/main/i18n/en/docusaurus-plugin-content-docs/current/som/nx/nx5/README.md (V)
41. Sibling record `data/procedural-error-detection-ai.yaml#minicpm-v-4-7`, from https://github.com/OpenBMB/MiniCPM-o (S)
42. USB-IF, USB Power Delivery: https://www.usb.org/usb-charger-pd (R)
43. FAA PackSafe, lithium batteries: https://www.faa.gov/hazmat/packsafe/lithium-batteries (R)
44. Anker 737 Power Bank (PowerCore 24K, model A1289): https://www.anker.com (R)
45. OSHA 29 CFR 1910.95 (Table G-16, (c)(2), Appendix B), read on eCFR because www.osha.gov answers 403: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-G/section-1910.95 (V, verifier B); in the B-37 pass the proxy refused that HTML page and the same text was read through the eCFR renderer API, https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-29?part=1910&section=1910.95 (free to read: record price $0)
46. NIOSH 98-126 criteria document (abstract p. 7, Table 1-1): https://www.cdc.gov/niosh/docs/98-126/pdfs/CriteriaDoc_98-126.pdf (V, verifier B)
47. NSF/ANSI 49, biosafety cabinetry: https://www.nsf.org (R; in the B-37 pass www.nsf.org answered curl with 403 and WebFetch could not resolve it; secondary corroboration in [82])
48. ANSI/ASA S3.5-1997 (R2017), Speech Intelligibility Index, Table 3: https://webstore.ansi.org (R)
49. Radford et al., Whisper paper (Appendix D.1.1, pdf p. 22): https://arxiv.org/pdf/2212.04356 (V, verifier B)
50. NVIDIA Parakeet TDT 0.6B v2 model card (Performance section) and Open ASR Leaderboard: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 and https://huggingface.co/spaces/hf-audio/open_asr_leaderboard (V for the model card, verifier B)
51. whisper.cpp: https://github.com/ggml-org/whisper.cpp and its LICENSE (MIT) (V, verifier B)
52. METTLER TOLEDO MT-SICS reference manual: https://www.mt.com (R)
53. Snap-on Industrial and Norbar product pages: https://www.snapon.com and https://www.norbar.com (R)
54. Gilson PIPETMAN M Connected and TRACKMAN Connected: https://www.gilson.com (R)
55. Sartorius Picus 2: https://www.sartorius.com (R)
56. Ultralytics NVIDIA Jetson guide at tag v8.3.250, the last YOLO11 benchmark tables (section NVIDIA Jetson Orin NX 16GB, tab YOLO11s): https://github.com/ultralytics/ultralytics/blob/v8.3.250/docs/en/guides/nvidia-jetson.md (V, verifier B)
57. Jeffries et al., Moonshine (arXiv 2410.15608, Table 1, pdf p. 4): https://arxiv.org/pdf/2410.15608 (V, verifier B)
58. Seeed Studio wiki source, reComputer J30/40 getting started (spec table: Power 9-19V): https://github.com/Seeed-Studio/wiki-documents/blob/docusaurus-version/sites/en/docs/Edge/NVIDIA_Jetson/reComputer_Jetson_Series/reComputer_J30_40/reComputer_J30_40_with_Jetson_getting_start.md (V, verifier B)
59. Third-party MT-SICS library README (Atlantis-Software): https://github.com/Atlantis-Software/mt-sics/blob/master/README.md (V, secondary)
60. Raspberry Pi camera product pages, read by verifier A via WebFetch: https://www.raspberrypi.com/products/camera-module-3/ ("Available from $25"; one figure for all four variants), https://www.raspberrypi.com/products/ai-camera/ ("Available now for $70."); https://www.raspberrypi.com/products/camera-module-v2/, https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/ and https://www.raspberrypi.com/products/raspberry-pi-global-shutter-camera/ show no USD price (V)
61. Raspberry Pi documentation source, rpicam common options (`--list-cameras` example output for the IMX219): https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/rpicam-options-common.adoc (V, verifier A)
62. Arducam documentation: https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/16MP-IMX519/, https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/64MP-Hawkeye/, https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/Global-Shutter/1MP-OV9281-OV9282/ and https://docs.arducam.com/Raspberry-Pi-Camera/Tof-camera/TOF-Camera/ (spec tables; V, verifier A)
63. Luxonis documentation: https://docs.luxonis.com/hardware/products/OAK-D%20Lite.md, https://docs.luxonis.com/hardware/products/OAK-D%20Pro.md ("Pro devices can consume up to 15W") and https://docs.luxonis.com/hardware/platform/rvc/rvc4.md ("AI: 48 INT8, 12 FP16 TOPS"; about 25 W peak) (V, verifier A)
64. TDK InvenSense ICM-42688-P datasheet DS-000347 rev 1.5 (copy in a driver repository; pp. 11-13): https://github.com/finani/ICM42688/blob/master/extras/InvenSense-ICM-42688-P-datasheet.pdf (V, verifier A)
65. Bosch BMI270 datasheet BST-BMI270-DS000-07 rev 1.5 (copy in the SparkFun library; pp. 11-14): https://github.com/sparkfun/SparkFun_BMI270_Arduino_Library/blob/main/documents/BMI270-Datasheet.pdf (V, verifier A)
66. CEVA BNO080/BNO085 datasheet v1.16 (copy in the SparkFun BNO086 repository; section 6.7): https://github.com/sparkfun/SparkFun_VR_IMU_Breakout_BNO086_QWIIC/blob/main/docs/assets/component_documentation/BNO080_085-Datasheet_v1.16.pdf (V, verifier A)
67. Pupil Labs docs source, Core: https://github.com/pupil-labs/pupil-docs/blob/master/core/hardware/index.md (200 Hz eye camera), https://github.com/pupil-labs/pupil-docs/blob/master/core/best-practices/index.md (2D "< 1 deg", 3D "~1.0-2.0 deg") and https://github.com/pupil-labs/pupil-docs/blob/master/core/diy/index.md (DIY kit not for commercial use) (V, verifier A)
68. Google, open Speech Intelligibility Index implementation (ANSI S3.5-1997 Table 3 band levels transcribed in code): https://github.com/google/speech_intelligibility_index/blob/master/speech_intelligibility_index/sii.py (V, secondary; the standard itself was not read)
69. Seeed Studio store pages (Raspberry Pi approved reseller; also the J4012's maker), schema.org offers read with curl by verifier A on 2026-12-04 (prices per warehouse: China / US / Germany): Pi 5 8GB https://www.seeedstudio.com/Raspberry-Pi-5-8GB-p-5810.html (192.50 / 192.50 / 192.50, in stock; 1GB, 2GB, 4GB and 16GB pages 49.50, 85.25, 121, 423.50), RealSense D405 https://www.seeedstudio.com/RealSense-D405-3D-Camera-p-6758.html (419.99 / 467.99 / 419.99, in stock; reseller spec table: ideal range 7-50 cm, depth FOV 87 x 58 deg, global shutter, 42 x 42 x 23 mm, 60 g), Camera Module 3 https://www.seeedstudio.com/Raspberry-Pi-Camera-3-p-5574.html (25 / 27.99 / 25), Camera Module 3 Wide https://www.seeedstudio.com/Raspberry-Pi-Camera-3-Wide-p-5576.html (35 / 38.99 / 35), Camera Module V2 https://www.seeedstudio.com/Raspberry-Pi-Camera-Module-V2.html (15 / 16.99 / 15), HQ Camera https://www.seeedstudio.com/Raspberry-Pi-High-Quality-Cam-p-4463.html (50 / 55.99 / 50), GS Camera https://www.seeedstudio.com/Raspberry-Pi-Global-Shutter-Camera-p-5591.html (50 / 55.99 / 50), AI Camera https://www.seeedstudio.com/Raspberry-Pi-AI-Camera-p-5939.html (70 / 77.99 / 70), AI HAT+ 13 TOPS https://www.seeedstudio.com/Raspberry-Pi-AI-HAT-13TOPS-p-6716.html (70 / 75.99 / 70), AI HAT+ 26 TOPS https://www.seeedstudio.com/Raspberry-Pi-Al-HAT-26-TOPS-p-6243.html (110 / 119.99 / 110), AI HAT+ 2 https://www.seeedstudio.com/Raspberry-Pi-Al-HAT-2-p-6648.html (200 / 216.99 / 200), Pi Zero 2 W https://www.seeedstudio.com/Raspberry-Pi-Zero-2-W-p-5197.html (16.50, out of stock), reComputer J4012 https://www.seeedstudio.com/reComputer-J4012-p-5586.html (1,399 / 1,451.99 / 1,399, in stock), reComputer Super J4012 https://www.seeedstudio.com/reComputer-Super-J4012-p-6443.html (1,449 / 1,503.99 / 1,449). Stock status as of that day; several camera listings were out of stock (V, verifier A, B-37 pass)
70. Raspberry Pi documentation source: Compute Module camera page with an `rpicam-hello --list-cameras` example listing imx708 modes 1536x864 at 120.13 fps (cropped), 2304x1296 at 56.03 fps and 4608x2592 at 14.35 fps: https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc; Global Shutter Camera page ("Most digital cameras, including our other Camera Modules, use a rolling shutter"): https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/global-shutter-camera.adoc; power-supply page (Camera Module typical draw 250 mA): https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc (V, verifier A, B-37 pass)
71. Kassner, Patera and Bulling, "Pupil: An Open Source Platform for Pervasive Eye Tracking and Mobile Gaze-based Interaction", UbiComp 2014 Adjunct, doi:10.1145/2638728.2641695 (Crossref checked), abstract read at https://arxiv.org/abs/1405.0006: 0.6 deg accuracy, 0.08 deg precision, 0.045 s pipeline latency (V, verifier A, B-37 pass)
72. Arducam IMX519 documentation, "Guide for Autofocus Cameras" table (B0371 stock lens 66 x 49.5 deg): https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/16MP-IMX519/#guide-for-autofocus-cameras (V, verifier A, B-37 pass)
81. Seeed Studio store pages read by verifier B via WebFetch on 2026-12-04 (curl got a Cloudflare challenge on this pass; WebFetch shows one warehouse's price): ReSpeaker XVF3800 https://www.seeedstudio.com/ReSpeaker-XVF3800-USB-Mic-Array-p-6488.html ("USD$54.90", SKU 101991441, 4 PDM mics, 16 kHz max, 108 x 108 x 18 mm); reComputer RK3588-30 https://www.seeedstudio.com/reComputer-RK3588-30-p-6817.html ("USD$279.00", SKU 100071234, "6 TOPS NPU", 9-19 V DC); reComputer J4012 https://www.seeedstudio.com/reComputer-J4012-p-5586.html ("USD$1399.00", the China/Germany warehouse figure in [69]) (V, verifier B, B-37 pass)
82. Song et al., "Performance evaluation of biological safety cabinets: a real-world analysis", Front. Bioeng. Biotechnol. 2026, doi:10.3389/fbioe.2026.1801944 (Crossref checked), PMC13212249, read through the PMC OAI API: Methods (noise at 300 mm in front and 380 mm above the work surface, A-weighted, qualified at <= 67 dB under JG 170-2005 / YY 0569-2011) and Results (median 64.2 / 65.1 dB) (V, secondary for NSF/ANSI 49, verifier B)
83. Sartorius Cubis II interfaces page, read via WebFetch (curl gets 403): https://www.sartorius.com/products/weighing/laboratory-balances/cubis-ii/balance-hardware/interfaces ("standard-equipped to support ASCII and SICS communication protocols"; USB, RS-232, Ethernet) (V, verifier B)
84. EU common-charger texts, located by search but not readable (eur-lex.europa.eu returns HTTP 202 with an empty body to curl and an empty page to WebFetch): Directive (EU) 2022/2380, https://eur-lex.europa.eu/eli/dir/2022/2380/oj/eng, and Commission Delegated Regulation (EU) 2023/1717, https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32023R1717 (search extract only)
85. Jeff Geerling's AI HAT+ 2 test issue, read via WebFetch: https://github.com/geerlingguy/raspberry-pi-pcie-devices/issues/794 (no LLM benchmark figures in the thread) (V, verifier B)

## Verification log (verifier A, 2026-12-04)

Scope: every value of this note cited by `designs/*/params.yaml`, `designs/*/bom.csv`, `requirements/requirements.yaml` or `assistant/sim/model.yaml`, then records 1-36 of `data/sensing-compute-power.yaml` (`rpi-camera-module-3` to `nvidia-jetson-agx-thor-devkit`) and the matching F1-F4, F7, Summary and Implications text. Read with curl: raw.githubusercontent.com (Raspberry Pi docs, Hailo Model Zoo, Ultralytics, Jetson AI Lab benchmarks, Pupil docs, IMU datasheet PDFs, Google SII code), docs.luxonis.com, docs.arducam.com, developer.nvidia.com, wiki.seeedstudio.com, arxiv.org. Read with WebFetch (curl refused by the site): www.raspberrypi.com product pages and news posts. 7 web searches, used only to locate pages; no value was upgraded from a search extract.

- **Confirmed:** Camera Module 3 specs cited by the LoFi design (4608 px, 66 deg HFOV, AF, 100 mm near focus, F1.8, 4 g) and its "from $25" price; Pi 5 power (27 W / 5 A PSU, 5 V input, 800 mA typical bare = 4.0 W, 600 mA USB cap on a 3 A supply) and the Pi Zero 2 W ($15, 512 MB, H.264 1080p30, 350 mA); AI Camera $70; AI HAT+ (13 TOPS) from $70; Hailo Model Zoo YOLO11s 91.9 / 190 FPS (Hailo-8L) and 111 / 303 FPS (Hailo-8); Hailo-10H 40 TOPS INT4 and the AI HAT+ 2's 8 GB; Camera Module 2 modes (1080p47 crop, 1640x1232p41, 640x480p206, full res 21.19 fps); HQ 1.55 um pixel and no autofocus; GS camera global shutter; Orin Nano Super 67 TOPS, 8 GB, 102 GB/s, 7/15/25 W; J4012 100 TOPS, 16 GB, 102.4 GB/s, 10/15/25 W modes, 9-19 V (the HiFi design's 25 W citation); AGX Orin 275 TOPS, 64 GB, 204.8 GB/s, 15-60 W; Jetson AI Lab tok/s (Orin Nano: Gemma 4 E2B 21.3 / 43.4 MTP, Qwen3.5-4B 10.2 / 21.6; AGX Orin vLLM 51.0 / 134); YOLO26s 6.41 / 7.17 ms; OAK-D SR baseline, FOV, 1280x800, global shutter, BMI270 IMU; OAK-D Lite 13 MP, 75 mm, 1.4 TOPS; Arducam IMX519, 64 MP Hawkeye, OV9281 and ToF spec tables; ORB-SLAM3 ATE 3.6 cm / 9 mm; OpenVINS GPL-3.0; Basalt BSD-3-Clause; ICM-42688-P (0.0028 dps/rtHz, 70 ug/rtHz, 0.88 mA, +/-2000 dps, 2.5x3x0.91 mm); BMI270 accel 160 ug/rtHz; BNO085 fusion outputs; Pupil Core 200 Hz and LGPL-3.0.
- **Corrected:** Pi 5 8 GB $95 (`CONFLICT` $80) → $175 (derived from three official price-rise posts; the 16 GB at $305 on the product page fits the same chain); CM5 from $45 → from $67.50; AI HAT+ 2 $130 (`CONFLICT` $200) → $200; Orin Nano Super dev kit $249 → $399 MSRP ($249 was the Dec 2024 launch price); AGX Orin 64 GB dev kit $1,999 → $3,499 MSRP; AGX Thor dev kit price in the record $3,499 → $5,499 MSRP (matching verifier B's note row); OAK-D SR MinZ 200 → 100 mm (800P), range `CONFLICT` resolved to 100-1000 mm; OAK-D Pro max 7.5 → 15 W; OAK4 D 52 → 48 INT8 TOPS; BMI270 gyro 0.008 → 0.007 dps/rtHz (performance mode; 0.010 normal); Arducam ToF price not recorded → $50 MSRP. Added from the same sources: OAK-D SR power 2.5-3 W, BMI270 0.685 mA and size, BNO085 rotation-vector accuracy, CM5 size, Arducam pixel sizes and FOV.
- **Not found / unreachable (kept `UNVERIFIED`, reason in src):** Camera Module 3 Wide, Camera Module 2, HQ, GS and AI HAT+ 26 TOPS per-variant prices (no figure on the product pages); IMX708 full-res fps and rolling shutter (not stated in the docs); AI HAT+ 2 20 INT8 TOPS (heise.de refused); Hailo-8 / Hailo-10H power and the M.2 module's RAM (hailo.ai refused); OAK-D SR price, mass, size and fps, OAK-D Lite price and mass, OAK-D Pro 6 W typical, OAK4 D camera and RAM (store and reseller refused; OAK4 D docs page 404); OV9281 120 fps (www.ovt.com refused); Sony IMX586 and RealSense D405 specs (hosts refused); BNO085 Adafruit price (www.adafruit.com refused); Neon 1.8 / 1.3 deg (zenodo.org and pupil-labs.com refused; a search extract of the white paper agrees); Pupil Core 0.6 / 0.02 deg and 22.75 g (pupil-labs.com refused); ANSI S3.5 speech levels (standard paywalled; the open SII transcription of Table 3 agrees within 0.06 dB); Shokz OpenComm2 $199 and 16 h (shokz.com refused; retailer and Shokz UK extracts agree).

### Values cited elsewhere that changed (verifier A)

No value cited by a design param, BOM row, requirement or `assistant/sim/model.yaml` changed. The cited values were confirmed (Camera Module 3 specs and price, `rpi-5-8gb.power_typical_bare_w` 4.0, `seeed-recomputer-j4012.power_w` 25) or kept unchanged as `UNVERIFIED` (`luxonis-oak-d-sr.price_usd` 329, `shokz-opencomm2.price_usd` 199, `ansi-s3-5-speech-levels.spl_db_at_1m_raised` 68.34). For designers:
- Prices corrected in records that no design cites today: Pi 5 8 GB $175, CM5 from $67.50, AI HAT+ 2 $200, Orin Nano Super $399, AGX Orin 64 GB $3,499, AGX Thor $5,499. Verifier B updated the `stack-scp-hifi-orin-belt` and `stack-scp-lofi-pi5-belt` totals for these.
- `designs/hifi/bom.csv` row 8 (OAK-D SR) says "docs read 2026-12-04: 72 g". The Luxonis docs page does not give a mass; 72 g is the reseller figure and stays `UNVERIFIED`. The BMI270 IMU in that row is confirmed by the docs. The OAK-D SR now focuses from 100 mm (was 200 mm), which helps a bench mount close to the plate.

## Verification log (2026-12-04)

Auditor pass over the two verifiers' 96 checks of this note and `data/sensing-compute-power.yaml`.

**Outcomes reported by the verifiers:** 47 confirmed, 17 corrected, 21 unreachable, 11 not found.

**Sample audited (33 confirmed or corrected checks, every value that a design param or BOM row cites first).** I re-opened each source myself and checked the value, the unit and the product variant. Tools: curl on raw.githubusercontent.com, developer.nvidia.com, docs.luxonis.com, docs.arducam.com, arxiv.org and www.ecfr.gov; WebFetch for www.raspberrypi.com, which refuses curl. I used 3 web searches, all on the Pi 5 price.

- **Cited by designs, all upheld:**
  - `rpi-camera-module-3`: 4608 px, 66 deg HFOV, PDAF/CDAF autofocus, about 10 cm near focus, F1.8, 4 g (docs table) and "from $25" (product page).
  - `rpi-5-8gb`: power figures (5.0 A PSU, 1.6 A USB or 600 mA on a 3 A supply, 800 mA typical bare board = 4.0 W).
  - `seeed-recomputer-j4012`: power_w 25 and modes 10/15/25 W + MAXN. NVIDIA JetPack 6.2 post, Table 1, Orin NX 16GB row; the same post gives 100 sparse INT8 TOPS and 102 GB/s.
- **Prices, all upheld:**
  - NVIDIA Jetson FAQ MSRP table: Orin Nano Super Developer Kit $399, AGX Orin Developer Kit $3499 ("with 64GB of memory is $3499"), AGX Thor Developer Kit $5499.
  - CM5 "from $67.50" with 55 x 40 x 4.7 mm; AI HAT+ 2 "$200", 40 TOPS INT4, 8 GB.
  - Pi 5 8 GB $175, derived. I re-read the three price-rise posts: $80 to $95 on 2025-12-01, +$30 on 2026-02-02, +$50 on 2026-04-01. The product page shows 16 GB at $305, which fits the same chain.
  - A search found a later post, https://www.raspberrypi.com/news/price-increases-for-2gb-raspberry-pi-4-and-raspberry-pi-5/ (2026-10-01). It raises only the 2 GB variants (Pi 5 2 GB to $77.50), so $175 stands. I added it to `rpi-5-8gb.price_src` and to source [35].
  - Search extracts disagree on this price: TechRadar and OMG Ubuntu give about $175; a Tom's Hardware table gives $130. Nothing was changed on that basis.
- **Corrected values, all upheld:**
  - OAK-D SR MinZ "10cm (800P), 5cm (480P)", ideal range "10cm - 1m", base power 2.5-3 W.
  - OAK-D Pro "can consume up to 15W"; RVC4 "48 INT8, 12 FP16 TOPS".
  - Arducam ToF: "$50 – MSRP" (Kickstarter $29.99), 240x180, 4 m far mode, TDP 3.5 W, 70 deg diagonal.
  - BMI270 (BST-BMI270-DS000-07 rev 1.5): gyro 0.007 dps/rtHz in performance mode and 0.010 in normal mode; accel 0.16 mg/rtHz.
  - Ultralytics guide at v8.3.250, Orin NX 16GB, YOLO11s: TensorRT FP16 7.31 ms, INT8 5.33 ms with mAP 0.5735.
  - Moonshine Table 1: Tiny 27.1 M, Base 61.5 M parameters.
  - Stack totals recomputed: LoFi-A 25+15+175+110+5+45+40+20 = 435; with a $599 display and $15 Z87 glasses that is $1,049. HiFi 25+150+25+400+3499+330+50+250+199 = 4,928. Thor adds 5,499 - 3,499 = 2,000.
- **Other confirmed checks, all upheld:**
  - Hailo Model Zoo YOLO11s: 91.9 / 190 FPS on Hailo-8L, 111 / 303 FPS on Hailo-8. YOLOv8s 110 and 491 FPS also match.
  - Orin Nano Super post: 67 sparse TOPS, 8 GB, 102 GB/s, 7/15/25 W, $249 at launch.
  - ORB-SLAM3 abstract: 3.6 cm EuRoC and 9 mm TUM-VI room.
  - RKLLM benchmark: RK3588 w8a8 Gemma 4 E2B 11.12 tok/s. Qwen2.5-VL-3B: encoder 2.93 s, prefill 1120 ms, 8.66 tok/s. Qwen3-VL-2B: encoder 2.08 s, 14.91 tok/s.
  - eCFR 1910.95: Table G-16 90 dBA for 8 h, 95 dBA for 4 h (5 dB exchange), 85 dB action level, "Subtract 7 dB from the NRR".
  - `norbar-nortronic.ble`: www.norbar.com still answers curl with a Cloudflare 403, so the `UNVERIFIED` tag stays.

**Result:** every sampled value was upheld. Four records changed:

1. `luxonis-oak-d-sr.price_src` (cited by `designs/hifi/bom.csv` row 8) now starts with `UNVERIFIED:`. Verifier A reported "UNVERIFIED-reason appended", but the src still began with the store URL, so it graded as a primary source. Nobody has read the $329 on the page: it is a first-pass search extract, and new-store.luxonis.com does not resolve from this sandbox. This is an honest evidence regression for that BOM row. The HiFi BOM note "docs read 2026-12-04: 72 g" is also not supported (see verifier A's list above). That BOM file is owned by the HiFi designer.
2. `rpi-camera-module-3.price_src` and `rpi-ai-hat-plus-13.price_src` now say that putting the "from" price on the standard lens or the 13 TOPS variant is an inference. Both pages cover several variants and give no per-variant price. The values are unchanged.
3. `rpi-5-8gb.price_src`: the 2026-10-01 post was added.

ANSI S3.5 cross-check (a not-found item; both designs cite 68.34 dB). Summing the Google SII Table 3 band levels over exact one-third-octave bandwidths gives 62.35 / 68.28 / 74.86 / 82.36 dB. Verifier A gave 62.36 for normal. The largest difference from the record is still 0.06 dB, and the record stays `UNVERIFIED`.

**Hosts the verifiers wanted (not on the allowed list, or refusing curl):**
- **Raspberry Pi**
  - pip.raspberrypi.com (datasheets.raspberrypi.com redirects there): Pi product briefs, per-variant camera prices and the AI HAT+ 26 TOPS price.
  - pip-assets.raspberrypi.com (auditor): the November 2026 Pi 5 product brief with per-RAM prices, which would replace the derived $175.
- **Accelerators and compute**
  - hailo.ai: Hailo-8 / Hailo-10H power, Hailo-10H M.2 RAM.
  - www.nvidia.com / marketplace.nvidia.com: current Jetson store prices and dev-kit pages.
  - heise.de: AI HAT+ 2 INT8 TOPS.
  - www.jeffgeerling.com: AI HAT+ 2 LLM test.
  - www.qualcomm.com: XR2+ Gen 2 specs.
  - notebookcheck.net: AR1+ in Rokid Glasses 2.
- **Cameras and depth**
  - shop.luxonis.com and new-store.luxonis.com (auditor): OAK-D SR / Lite / Pro / OAK4 prices and masses.
  - www.arducam.com (403 to curl): OAK-D SR mass, size and fps; Arducam prices.
  - www.ovt.com: OV9281 frame rate.
  - www.sony-semicon.com / www.sony.com: IMX586 press release.
  - www.realsenseai.com / dev.intelrealsense.com: D405 range, FOV and shutter.
- **IMUs and eye tracking**
  - invensense.tdk.com: latest ICM-42688-P datasheet revision.
  - www.bosch-sensortec.com: BMI270 datasheet from the vendor.
  - www.adafruit.com: BNO085 breakout price.
  - pupil-labs.com and zenodo.org: Neon accuracy white paper; Core accuracy, precision and mass.
- **Audio, noise and hearing protection**
  - shokz.com: OpenComm2 price and talk time.
  - webstore.ansi.org: ANSI S3.5 Table 3 speech levels.
  - www.3m.com and multimedia.3m.com: US NRR for the PELTOR WS ALERT XPI headband.
  - standards.nsf.org or ors.od.nih.gov: NSF/ANSI 49 BSC noise limit of 67 dBA.
  - www.st.com: LIS25BA bandwidth and noise floor.
  - www.seeedstudio.com (Cloudflare challenge): ReSpeaker XVF3800 price.
- **Power and phones**
  - www.usb.org: USB PD 3.1 SPR 100 W / EPR 240 W.
  - www.anker.com: Anker 737 capacity, output and mass.
  - store.google.com and www.apple.com: current Pixel 10 and iPhone 17 prices.
- **Connected tools and instruments**
  - www.mt.com: MT-SICS reference manual.
  - www.norbar.com (allowed by the proxy but behind a Cloudflare challenge): NorTronic Bluetooth plaintext protocol and live streaming, which may give R-SNS-5 HiFi a second live torque feed.
  - www.snapon.com and apps.apple.com: ConnecTorq BLE and any data API.
  - www.gilson.com: TRACKMAN Connected and PIPETMAN M Connected APIs.
  - aviationweek.com and www.atlascopco.com: the MWR-TA Wi-Fi link and the Open Protocol specification.
  - www.sartorius.com (answers 403): SBI balance protocol.

**Still `UNVERIFIED` or `CONFLICT` after this pass (record: field):**
- **Cameras and depth**
  - `rpi-camera-module-3`: camera_fps_full_res, shutter.
  - `rpi-camera-module-3-wide`: price_usd, shutter.
  - `rpi-hq-camera-imx477`: price_usd, shutter.
  - `rpi-global-shutter-camera-imx296`: price_usd.
  - `rpi-camera-module-2-imx219`: price_usd, shutter.
  - `arducam-ov9281-global-shutter`: camera_fps.
  - `sony-imx586`: camera_mp, pixel_um.
  - `luxonis-oak-d-sr`: price_usd (this pass), camera_fps, mass_g, size_mm.
  - `luxonis-oak-d-lite`: price_usd, mass_g.
  - `luxonis-oak-d-pro`: price_usd, power_w.
  - `luxonis-oak4-d`: camera_mp, ram_gb.
  - `intel-realsense-d405`: depth_min_mm, depth_max_mm, camera_hfov_deg, shutter.
- **IMU and eye tracking**
  - `ceva-bno085`: price_usd.
  - `pupil-labs-neon`: gaze_accuracy_deg.
  - `pupil-labs-core`: gaze_accuracy_deg, gaze_precision_deg, mass_g.
- **Compute and phones**
  - `rpi-ai-hat-plus-26`: price_usd, power_w.
  - `rpi-ai-hat-plus-2`: tops_int8.
  - `hailo-10h-m2`: power_w, ram_gb.
  - `qualcomm-snapdragon-ar1-plus-gen1`: in_product.
  - `google-pixel-10`: price_usd.
  - `apple-iphone-17`: price_usd.
- **Power**
  - `usb-pd-3-1`: max_w, spr_max_w.
  - `faa-lithium-battery-carry-on`: battery_wh.
  - `anker-737-power-bank-24k`: battery_wh, max_w, mass_g.
- **Audio and noise**
  - `ansi-s3-5-speech-levels`: all four levels.
  - `shokz-opencomm2`: price_usd, runtime_h.
  - `3m-peltor-ws-alert-xpi`: nrr_db.
  - `nsf-ansi-49-bsc-noise`: limit_dba.
- **Connected tools**
  - `gilson-pipetman-m-connected`, `snap-on-connectorq`, `norbar-nortronic`: ble.
  - `atlas-copco-saltus-mwr-ta`: wireless, controller_protocol.
  - `mettler-toledo-mt-sics`: public_api.

## Verification log (verifier B, B-37 pass, 2026-12-04)

Scope: records 35-69 of `data/sensing-compute-power.yaml` that no design, requirement or sim constant cites (the cited ones, `faa-lithium-battery-carry-on`, `ansi-s3-5-speech-levels`, `shokz-opencomm2`, `gilson-pipetman-m-connected`, `sartorius-picus-2`, `snap-on-connectorq`, `norbar-nortronic`, `atlas-copco-saltus-mwr-ta` and `mettler-toledo-mt-sics`, are verifier A's), the F5, F7 and F8 rows with no record, and the F9 stacks. Read with curl: developer.nvidia.com, huggingface.co, raw.githubusercontent.com, global.rokid.com, www.cdc.gov, the eCFR renderer API, the PMC OAI API and api.crossref.org. Read with WebFetch because curl got a 403: www.seeedstudio.com and www.sartorius.com. 6 web searches, used only to locate pages.

- **Confirmed:** AGX Orin 64 GB dev kit $3,499 and AGX Thor dev kit $5,499 (Jetson FAQ MSRP table re-read); Parakeet TDT 0.6B v2: 6.05% average WER, RTFx 3380 at batch 128, 600 M parameters and the noise table (6.95 / 8.23 / 11.88 / 20.26% at 10 / 5 / 0 / -5 dB SNR); Whisper large 1550 M, ~10 GB; whisper.cpp MIT; Moonshine MIT; YOLO11s TensorRT FP16 7.31 ms on the Orin NX 16 GB (guide v8.3.250); OSHA (c)(2) 85 dB action level.
- **Corrected or added:**
  - `seeed-respeaker-xvf3800` price: not recorded → $54.90, plus 16 kHz and 108 x 108 x 18 mm in the notes [81].
  - `rockchip-rk3588` price: not recorded → $279 for the reComputer RK3588-30 box. This is not the cheapest RK3588 device [81].
  - `osha-1910-95-noise` and `niosh-rel-noise` price: "standard" → $0, with a fetchable URL.
  - The three stacks are itemised line by line in their records:
    - LoFi-A: $435 → $506.69 (sourced cooler, bank and pouch; microSD added; Pi 5 8 GB at $192.50).
    - LoFi-B: $145 → $1,606.94, because the J4012 is costed at market as README.md requires. The worn parts alone are $154.95.
    - HiFi: $4,928 → $6,739.96 (J4012 at market; packs from the Anker Prime 26K record). That is about $10.1k with the optics.
- **Not found / unreachable (kept `UNVERIFIED`, reason in the src):**
  - Pixel 10 and iPhone 17 prices: WebFetch cannot resolve store.google.com or www.apple.com.
  - USB PD 100 / 240 W: www.usb.org refused; eur-lex answers HTTP 202 with an empty body; www.ti.com is not allowed.
  - NSF/ANSI 49 67 dBA: www.nsf.org answers 403 and WebFetch cannot resolve it. A PMC field study corroborates the limit under Chinese standards [82].
  - AR1+ in Rokid Glasses 2: still not on global.rokid.com.
  - Not on allowed hosts: Anker 737 specs, PELTOR XPI NRR and LIS25BA bandwidth.
  - F5 Hailo-10H vs CPU: www.jeffgeerling.com is not allowed, and the GitHub issue [85] has no figures.
  - NorTronic part numbers 43506 / 43536 / #43513: www.norbar.com answers 403 to curl and to WebFetch, and one search found nothing. The record is cited by the HiFi design, so it is left to verifier A.
- **Values cited by designs:** none changed by this pass.

## Verification log (verifier A, B-37 pass, 2026-12-04)

Scope: every value of this note and `data/sensing-compute-power.yaml` that `designs/*/params.yaml`, `designs/*/bom.csv`, `requirements/requirements.yaml` or `assistant/sim/model.yaml` cites, the B-37 list, then records 1-35 of the data file (`rpi-camera-module-3` to `nvidia-jetson-agx-thor-devkit`). Tools: curl on www.seeedstudio.com (schema.org offers, per warehouse), raw.githubusercontent.com (Raspberry Pi docs), docs.arducam.com, docs.luxonis.com, developer.nvidia.com, arxiv.org and api.crossref.org; WebFetch on www.raspberrypi.com; 5 web searches, used only to find where a fact lives.

- **Confirmed:**
  - Design-cited values: Camera Module 3 4608 px, 66 deg HFOV, motorised AF, about 10 cm near focus, F1.8, 4 g (docs table); `rpi-5-8gb.power_typical_bare_w` 4.0 (800 mA typical bare board); `seeed-recomputer-j4012.power_w` 25 (NVIDIA JetPack 6.2 post, Table 1: Orin NX 16GB "10W, 15W, 25W, MAXN"); OAK-D SR power 2.5-3 W base (Luxonis docs).
  - Camera Module 3: full-resolution 14.35 fps and the 56.03 / 120.13 fps modes ([70], tag dropped); rolling shutter for Camera Module 3, 3 Wide, 2 and the HQ Camera ("Most digital cameras, including our other Camera Modules, use a rolling shutter", [70], tags dropped).
  - Prices on Seeed's pages [69]: Camera Module 3 Wide $35, HQ $50, GS $50, AI HAT+ 26 TOPS $110 (all four were `UNVERIFIED` recalls), AI HAT+ 13 TOPS $70 per variant, AI HAT+ 2 $200, AI Camera $70, Camera Module 3 $25, NoIR variants at the same prices. Seeed's China and Germany warehouse prices equal the Raspberry Pi list; its US warehouse charges 8-13% more on these parts (derived).
  - Pupil Core 0.6 deg accuracy (Pupil platform paper, arXiv:1405.0006 [71]; tag dropped).
  - `faa-lithium-battery-carry-on.battery_wh` 100, cited by the HiFi design (g3). Read with curl on https://www.faa.gov/hazmat/packsafe/lithium-batteries: "Lithium ion (rechargeable) batteries are limited to a rating of 100 watt hours (Wh) per battery". The page also gives 101-160 Wh with airline approval, at most two spares. Tag dropped.
- **Corrected or added:**
  - `rpi-5-8gb` price $175 (official list, derived) → $192.50, in stock at Seeed, a Raspberry Pi approved reseller, read on the page. No Raspberry Pi page states the 8 GB price. Seeed charges 1.1x list on the 1-8 GB boards, which corroborates the $175 list chain.
  - `rpi-camera-module-2-imx219` price $25 (recalled) → $15 (Seeed, IMX219 V2, out of stock).
  - `seeed-recomputer-j4012` price null ("owned, $0") → $1,451.99 at market (Seeed's own page, US warehouse, in stock; $1,399 CN/DE). This settles the HiFi design's `CONFLICT` ($1,451.99 vs $1,668.18) in favour of the vendor figure.
  - `intel-realsense-d405` price null → $467.99 (Seeed US warehouse; $419.99 CN/DE). Its range, FOV, shutter, 60 g and 42 x 42 x 23 mm match the Seeed spec table, but Seeed is a reseller, so those specs keep `UNVERIFIED`.
  - `arducam-imx519-16mp-af`: FOV 66 x 49.5 deg added for the AF B0371 (docs "Guide for Autofocus Cameras" table [72]).
  - `rpi-camera-module-3.power_w` null → 1.25 W, derived from the Pi docs' generic 250 mA "Camera Module" draw at 5 V.
  - Stacks: verifier B itemised all three in the same pass with the prices above (see B's log). Verifier A's own LoFi-A note was withdrawn to avoid two versions.
- **Not found / unreachable (kept `UNVERIFIED`, reason in src):**
  - OAK-D SR price, mass and size: shop.luxonis.com and cdn.shopify.com (Luxonis spec-sheet PDF) are refused, www.arducam.com product pages show a Cloudflare challenge, and Seeed lists no OAK. A search extract agrees on 72 g and 56 x 36 x 25.5 mm.
  - Shokz OpenComm2: Shokz's own pages, as extracted by search, show a `CONFLICT`: $159.95 for the Bluetooth 2025 Upgrade vs $199.95 for the UC version. 33-35 g has been added as `UNVERIFIED`. All shokz.com hosts are refused.
  - NorTronic 43536 / 43506 / #43513: www.norbar.com has moved to a new store where every page is behind a Cloudflare 403, and the old PDF paths return 404. A search found only Norbar's 868/915 MHz USB Wireless Adapter sheet 34400 and RS's 43508. Part numbers stay as search extracts; the record's notes list them.
  - ANSI S3.5 speech levels (paywalled; not in the law.resource.org CFR manifest); Neon 1.8 deg (zenodo.org refused; a second extract agrees); Pupil Core 0.02 deg precision (`CONFLICT` with the paper's 0.08 deg); AI HAT+ 2 20 INT8 TOPS (not in the Pi docs); Hailo-8 / 10H power (no Hailo GitHub page gives it); OV9281 fps (not on the Arducam page); Arducam prices (Cloudflare).
- **Values cited by designs:** none changed. For designers (no design file edited):
  - `designs/hifi/bom.csv`, J4012 row: it could cite `data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd` at $1,451.99 (grade 1.0) instead of the $1,668.18 RobotShop extract. That would lower the BOM by $216.19 and raise the $83 margin to $299.19.
  - `designs/lofi/bom.csv`, Camera Module 3 row: the note calls the record's $25 "a recall"; it is the vendor's "from $25", and Seeed lists the same price.
  - `designs/hifi/bom.csv`, OAK-D SR row: "docs read: 72 g" is still wrong. The Luxonis docs give no mass.

## Verification log (2026-12-04)

Auditor pass over the B-37 / B-55 verifiers' 55 checks of this note and `data/sensing-compute-power.yaml` (verifier A and verifier B logs above). This is the second audit of the day; the earlier "Verification log (2026-12-04)" section covers the first verify pass.

**Outcomes reported by the verifiers:** 23 confirmed, 14 corrected, 14 unreachable, 4 not found.

**Sample audited: 27 confirmed or corrected checks, all values that a design or the sim cites first.** I re-opened each source myself and checked the value, the unit and the product variant. Tools: curl on raw.githubusercontent.com (Raspberry Pi docs source), developer.nvidia.com, www.faa.gov, arxiv.org, docs.arducam.com, docs.luxonis.com, www.ecfr.gov, www.cdc.gov and huggingface.co. www.seeedstudio.com now answers plain curl with a Cloudflare "Just a moment..." challenge (HTTP 403), so I read the Seeed pages with WebFetch, which shows one warehouse's price only. 1 web search (D405 price).

- **Cited by designs or the sim, all upheld:**
  - `rpi-camera-module-3` (LoFi params): 4608 px, 66 deg HFOV, motorised PDAF/CDAF autofocus, about 10 cm to infinity, F1.8, 4 g (docs table, `hardware-specification.adoc`).
  - `rpi-5-8gb.power_typical_bare_w` 4.0 (LoFi params): the Pi 5 row gives 800 mA typical bare-board current (`power-supplies.adoc`).
  - `seeed-recomputer-j4012.power_w` 25 (HiFi params): JetPack 6.2 post, Table 1, Orin NX 16GB existing modes "10W, 15W, 25W,MAXN".
  - `faa-lithium-battery-carry-on.battery_wh` 100 (HiFi g3): "Lithium ion (rechargeable) batteries are limited to a rating of 100 watt hours (Wh) per battery".
  - `rpi-ai-hat-plus-13.price_usd` 70 (LoFi design.md): Seeed "Raspberry Pi AI HAT+ | Hailo-8L AI Accelerator 13TOPS", SKU 100064063, "USD$70.00".
  - `arducam-imx519-16mp-af` FOV (LoFi design.md): the "Guide for Autofocus Cameras" table lists B0371, 15/Bottom, Stock Lens, "66°(H) x 49.5°(V)", AutoFocus.
- **Other camera and compute checks, all upheld:**
  - Camera Module 3 at full resolution: "4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]" for imx708 (`cmio-camera.adoc`).
  - Rolling shutter for the four non-GS cameras: "Most digital cameras, including our other Camera Modules, use a **rolling shutter**" (`global-shutter-camera.adoc`).
  - Camera Module 3 power_w 1.25 W, derived: the docs' table of onboard interfaces and accessories lists "Camera Module | 250 mA". It is a generic figure, as the src says.
  - OAK-D SR power_w 3.0: "Base consumption + camera streaming: 2.5W - 3W".
  - Pupil Core 0.6 deg: the arXiv:1405.0006 abstract says "average gaze estimation accuracy of 0.6 degree of visual angle (0.08 degree precision)". The 0.08 deg figure confirms the `CONFLICT` kept on `gaze_precision_deg` (0.02).
  - NVIDIA Jetson FAQ: "price of the Jetson AGX Orin developer kit with 64GB of memory is $3499". The MSRP table lists AGX Orin Developer Kit $3499 and AGX Thor Developer Kit $5499.
  - Parakeet TDT 0.6B v2 model card: RTFx 3380 at batch 128, 6.05 average WER, 11.88 / 20.26 at SNR 0 / -5.
- **Prices on Seeed, values upheld (WebFetch):**
  - `rpi-5-8gb` $192.50, SKU 102110919. The page's FAQ still says the 8 GB "costs USD 125.00". That is the list price after the 2026-02-02 rise, so the FAQ is stale and it supports the list-price chain. The "in stock" claim could not be re-seen; the page shows "limited to the purchase of 1 unit per account".
  - `seeed-recomputer-j4012` $1,451.99. WebFetch shows "USD$1399.00", the China/Germany figure that verifier A also recorded. The $1,451.99 US figure matches the HiFi reviewers' independent search extract in `designs/hifi/bom.csv` ("seeedstudio.com lists $1,451.99").
  - `seeed-respeaker-xvf3800` $54.90, SKU 101991441, 16 kHz, 108 x 108 x 18 mm.
  - `rockchip-rk3588` $279, SKU 100071234. The page's SKU table ties that SKU to the 8 GB version (100086238 is the 16 GB), so the record now says $279 is the 8 GB box. Verifier B had "RAM option not stated".
- **Status mismatches, values kept:**
  - `rpi-camera-module-2-imx219` $15 and `rpi-ai-hat-plus-26` $110: the prices are on the pages, but both Seeed listings show "Discontinued", where the verifier wrote "out of stock". Both `price_src` fields, the F1 and F4 rows and the LoFi-A stack's notes now say this.
  - For the Camera Module 2, $15 is a last listed price for old IMX219 stock. No buyable price was read for the IMX355 modules.
  - For LoFi-A, line 4 (the 26 TOPS HAT at $110) cannot be bought at Seeed today.
- **Upheld in part: `intel-realsense-d405` $467.99.** WebFetch of the page and a search extract of Seeed's datasheet (100000540.pdf, updated 2026-11-11) both give $419.99, the China/Germany figure. The $467.99 US-warehouse figure rests on verifier A's single curl read of the schema.org offers, and I could not reproduce it. Verifier A's per-warehouse reads were right wherever they could be cross-checked (the J4012 above), so the value stays. `price_src` now records the gap. The four reseller specs (7-50 cm, 87 x 58 deg, global shutter, 42 x 42 x 23 mm, 60 g) match the page and stay `UNVERIFIED`.
- **Regulations and stacks, upheld:**
  - `osha-1910-95-noise` $0: the cited eCFR renderer URL now answers 302, and its target answers 200 with "(2) For purposes of paragraphs (c) through (n) ... an 8-hour time-weighted average of 85 decibels or a dose of fifty percent shall also be referred to as the action level". The redirect target is now in `price_src`.
  - `niosh-rel-noise` $0: the CDC PDF answers 200 as application/pdf, 7,184,633 bytes.
  - The three itemised stacks were recomputed from the records they cite: 25 + 15 + 192.50 + 110 + 15 + 9.95 + 79.99 + 40 + 19.25 = 506.69, and the display limit is 1,000 - 506.69 - 7 = 486.31. The LoFi-B worn parts are 154.95, or 1,606.94 with the J4012. HiFi is 25 + 150 + 25 + 400 + 1,451.99 + 3,499 + 3 x 229.99 + 50 + 250 + 199 = 6,739.96. The cited lofi-parts and hifi-parts prices match their records (FC41 73 Wh, 430 g). README.md lines 18-19 do say owned items are "costed at market price".

**Result:** no value was wrong, so nothing was reverted. 26 of 27 sampled checks were upheld in full. One (D405 $467.99) was upheld in part: its source could not be re-read for the US figure. Six records gained auditor notes: CM2 and AI HAT+ 26 are discontinued at Seeed; RK3588 is the 8 GB SKU; the D405 US figure was not reproduced; the J4012 US figure is corroborated; the eCFR redirect is recorded; and the Pi 5 FAQ is stale. The LoFi-A stack notes were updated too. No value cited by a design changed.

**Hosts the verifiers wanted (not allowed, or refusing curl):**
- pip.raspberrypi.com (datasheets.raspberrypi.com redirects there, and it is refused): official product briefs, the per-variant Pi 5 8GB list price and the AI HAT+ 2 price history.
- shop.luxonis.com, new-store.luxonis.com and cdn.shopify.com: OAK-D SR / Lite / Pro prices and the 72 g mass on the OAK-D SR spec sheet.
- shokz.com and the regional shokz hosts: OpenComm2 / OpenComm2 UC price ($159.95 vs $199.95) and mass (33 vs 35 g).
- www.norbar.com (allowed, but Cloudflare blocks both curl and WebFetch, new /uk_en/ store): NorTronic 43506 / 43536 / #43513 part numbers and prices, and the ASCII/GATT Bluetooth plaintext live-stream protocol for R-SNS-5 HiFi.
- www.arducam.com product pages (Cloudflare challenge): IMX519 B0371 and OAK reseller prices.
- zenodo.org and pupil-labs.com: the Neon accuracy report (1.8 deg), Pupil Core precision (0.02 vs 0.08) and the Core's mass and price.
- hailo.ai (www.hailo.ai fetches gave no figures): Hailo-8 / Hailo-10H module power.
- heise.de: AI HAT+ 2 INT8 TOPS.
- www.realsenseai.com: the D405 vendor spec sheet (range, FOV, mass, size).
- www.adafruit.com: BNO085 (product 4754) price.
- webstore.ansi.org: the ANSI S3.5-1997 Table 3 raised-voice level.
- www.ovt.com: OV9281 frame rates.
- www.sony-semicon.com: IMX586 specs.
- www.canakit.com: the Camera Module 3 $26.95 cited in `designs/lofi/bom.csv`.
- www.nsf.org (curl 403, WebFetch cannot resolve it): the NSF/ANSI 49 BSC noise limit of 67 dBA.
- eur-lex.europa.eu (allowed, but HTTP 202 with an empty body to curl and WebFetch): the EU common-charger texts stating USB PD up to 240 W / 48 V.
- www.usb.org or www.ti.com: USB PD 3.1 SPR 100 W / EPR 240 W at 28 / 36 / 48 V.
- store.google.com and www.apple.com: current Pixel 10 and iPhone 17 prices.
- www.anker.com: Anker 737 capacity, output, mass and price.
- www.3m.com and multimedia.3m.com: the US NRR of the PELTOR WS ALERT XPI.
- www.st.com: LIS25BA bandwidth and noise floor.
- www.jeffgeerling.com: AI HAT+ 2 (Hailo-10H) LLM vs Pi 5 CPU figures.
- The www.ecfr.gov /current/... HTML path (refused by the proxy this pass; the /api/renderer path works).
- Auditor additions:
  - www.seeedstudio.com is on the allowed list but now answers plain curl with a Cloudflare challenge. Per-warehouse schema.org prices (the US figures for the D405 and J4012) can no longer be re-read.
  - files.seeedstudio.com: Seeed product PDFs that carry prices (D405 100000540.pdf).

**Still `UNVERIFIED` or `CONFLICT` after this pass (record: field):**
- **Cameras and depth**
  - `arducam-ov9281-global-shutter`: camera_fps.
  - `sony-imx586`: camera_mp, pixel_um.
  - `luxonis-oak-d-sr`: price_usd (cited by `designs/hifi/bom.csv`), camera_fps, mass_g, size_mm.
  - `luxonis-oak-d-lite`: price_usd, mass_g.
  - `luxonis-oak-d-pro`: price_usd, power_w.
  - `luxonis-oak4-d`: camera_mp, ram_gb.
  - `intel-realsense-d405`: depth_min_mm, depth_max_mm, camera_hfov_deg, camera_vfov_deg, shutter, mass_g, size_mm.
- **IMU and eye tracking**
  - `ceva-bno085`: price_usd.
  - `pupil-labs-neon`: gaze_accuracy_deg (cited by `designs/hifi/design.md`).
  - `pupil-labs-core`: gaze_precision_deg (`CONFLICT` 0.02 vs 0.08), mass_g.
- **Compute and phones**
  - `rpi-ai-hat-plus-26`: power_w.
  - `rpi-ai-hat-plus-2`: tops_int8.
  - `hailo-10h-m2`: power_w, ram_gb.
  - `qualcomm-snapdragon-ar1-plus-gen1`: in_product.
  - `google-pixel-10`: price_usd.
  - `apple-iphone-17`: price_usd.
- **Power**
  - `usb-pd-3-1`: max_w, spr_max_w.
  - `anker-737-power-bank-24k`: battery_wh, max_w, mass_g.
- **Audio and noise**
  - `ansi-s3-5-speech-levels`: all four levels (raised is cited by both designs' `asr_noise_dba`).
  - `shokz-opencomm2`: price_usd (cited by `designs/hifi/bom.csv`; `CONFLICT` $159.95 vs $199.95), runtime_h, mass_g.
  - `3m-peltor-ws-alert-xpi`: nrr_db.
  - `nsf-ansi-49-bsc-noise`: limit_dba.
- **Connected tools**
  - `gilson-pipetman-m-connected`, `snap-on-connectorq`, `norbar-nortronic`: ble. The NorTronic part numbers are unconfirmed search extracts.
  - `atlas-copco-saltus-mwr-ta`: wireless, controller_protocol.
  - `mettler-toledo-mt-sics`: public_api.
- **No price recorded:** `arducam-imx519-16mp-af`, `pupil-labs-neon` and `pupil-labs-core`.
