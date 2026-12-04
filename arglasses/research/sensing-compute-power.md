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

Camera Module 3 (4 g, 66 x 41 deg, autofocus from about 10 cm, $25 R) is the LoFi camera. At full resolution it puts 20 px across a 2 mm character at 40 cm. Its 56 fps video mode gives only 10 px, so labels need full-resolution stills. LoFi compute is a Pi 5 ($95 `CONFLICT` $80; 4 W bare) plus an AI HAT+ (YOLO11s at 92-111 FPS) on a 74-99 Wh belt bank: 6-8 h at about 10 W. VLM checks go to the owned Orin NX: about 21 tok/s for Gemma 4 E2B, by proxy. HiFi draws about 25 W, so 3.4 h per 99 Wh pack: hot swap is required. Its 1.5 s VLM checks need an AGX-Orin-class server. Hangar voice needs a boom or bone-conduction mic. No pipette or BLE-wrench API was verified. MT-SICS balances and Atlas Copco Open Protocol are the documented live feeds.

## Findings

`[n]` = numbered source below. All rows seen 2026-12-04. Mark column: V / W / S / R as defined above.

### F1. Head-mountable cameras (vendor table unless marked)

Derived pixels per 2 mm character at 400 mm: the character subtends 0.286 deg; px = (res_h / HFOV) x 0.286. Requirement R-SNS-1: LoFi >= 12 px, HiFi >= 16 px.

| Camera (record id) | Sensor | Res (px) | HFOV x VFOV (deg) | Focus | Near focus (mm) | Video modes | Mass (g) | Price (USD) | px/char @400 mm (derived) | Mark | Src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Pi Camera Module 3 (`rpi-camera-module-3`) | IMX708, 1.4 um, F1.8, 4.74 mm | 4608x2592 | 66 x 41 | motorised AF: PDAF (visible) + CDAF (visible+IR) | about 100 | 2304x1296p56, 2304x1296p30 HDR, 1536x864p120 | 4 (25x24x11.5 mm) | 25 `UNVERIFIED` (R) | 20 full res; 10 in p56 mode | V | [1] |
| Pi Camera Module 3 Wide (`rpi-camera-module-3-wide`) | IMX708, F2.2, 2.75 mm | 4608x2592 | 102 x 67 | motorised AF | about 50 | as above | 4 (12.4 mm deep) | 35 `UNVERIFIED` (R) | 12.9 full res; 6.5 in p56 | V | [1] |
| Pi Camera Module 2 (`rpi-camera-module-2-imx219`) | IMX219, 1.12 um, F2.0; **IMX355 in modules made from Nov 2026** | 3280x2464 | 62.2 x 48.8 | adjustable (manual) | about 100 | 1080p47 (crop), 1640x1232p41, 640x480p206 | 3 | 25 `UNVERIFIED` (R) | 15 full res and 1080p crop; 7.6 binned | V | [1] |
| Pi AI Camera (`rpi-ai-camera-imx500`) | IMX500 with on-sensor inference, F1.79 | 4056x3040 | 66 x 52.3 (+/- 3) | adjustable (manual) | about 200 | 2028x1520p30, 4056x3040p10 | 6 | 70 `UNVERIFIED` (R) | 17.6 full res; 8.8 at 2028 | V | [1] |
| Pi HQ Camera (`rpi-hq-camera-imx477`) | IMX477, C/CS or M12 | 4056x3040 | lens-dependent | lens | lens | 2028x1080p50, 2028x1520p40, 1332x990p120 | 30.4 without lens | 50 `UNVERIFIED` (R) | lens-dependent | V | [1] |
| Pi Global Shutter (`rpi-global-shutter-camera-imx296`) | IMX296, 3.45 um, global shutter | 1456x1088 | lens-dependent | lens | lens | 1456x1088p60 | 34 (41 with adaptor) | 50 `UNVERIFIED` (R) | lens-dependent | V | [1] |
| Arducam IMX519 AF (`arducam-imx519-16mp-af`) | IMX519 | 4656x3496 `UNVERIFIED` | not recorded | AF | not recorded | not recorded | not recorded | not recorded | 1.01x CM3 per deg if FOV equal (derived) | R | [27] |
| Arducam 64 MP Hawkeye (`arducam-ov64a40-64mp-af`) | OV64A40 | 9152x6944 `UNVERIFIED` | not recorded | AF | not recorded | stills-class | not recorded | not recorded | n/a | R | [27] |
| Arducam OV9281 (`arducam-ov9281-global-shutter`) | OV9281 mono, 3 um, global | 1280x800 `UNVERIFIED` | M12 lens | fixed | lens | 120 fps `UNVERIFIED` | not recorded | not recorded | tracking camera, not OCR | R | [27] |
| Sony IMX586 (`sony-imx586`) | 48 MP Quad Bayer, 0.8 um | 8000x6000 class | module-dependent | module | module | module | module | module | n/a | R | [28] |

Notes:
- Only Camera Module 3 meets R-SNS-1 (LoFi 12 px) and R-SNS-2 (focus at 300-400 mm) with autofocus, and only in its full-resolution mode. The full-resolution rate is about 14 fps, from the libcamera mode list (R). The AI Camera reaches 17.6 px at full res, but its focus must be set by hand once.
- Jetson: NVIDIA's JetPack has no stock IMX708 driver (R). The IMX219 path stops working with the IMX355 switch (V, [1]). For the owned J4012, plan on a UVC camera or a camera behind a Pi (open question 3).
- Motion blur (R-SNS-3), derived: keeping blur at or below 0.3 of a character (0.086 deg) at a 20 deg/s head scan needs exposure <= 4.3 ms. HiFi (0.2) needs <= 2.9 ms. At 5 deg/s fixation drift, 17 ms and 11 ms. The scan rates are `ASSUMED`.

### F2. Depth, VIO and IMUs

| Item (record id) | Key numbers | Price (USD) | Mark | Src |
|---|---|---|---|---|
| Luxonis OAK-D SR (`luxonis-oak-d-sr`) | 2x OV9782 global-shutter colour, 20 mm baseline, MinZ 200 mm; ideal range `CONFLICT` 300-1000 mm (docs) vs 100-1000 mm (shop); 1280x800, 80 x 55 deg `UNVERIFIED`; 72 g `UNVERIFIED`; no eMMC after May 2026 | 329 (`CONFLICT` 229 / 199 older) | W | [16][17][18] |
| Luxonis OAK-D Pro (`luxonis-oak-d-pro`) | 6 W typical, 7.5 W max with IR emitters (Luxonis rating via repo build guide) | 349-429 (plan range) | repo doc 2026-10 | [33] |
| Luxonis OAK-D Lite (`luxonis-oak-d-lite`) | 13 MP colour, 75 mm baseline, 61 g, 1.4 TOPS for AI | 149 | R | [29] |
| Luxonis OAK4 D (`luxonis-oak4-d`) | RVC4 (QCS8550) 52 TOPS, 48 MP colour, 8 GB | not recorded | R | [29] |
| Intel/RealSense D405 (`intel-realsense-d405`) | 70-500 mm depth, 87 deg HFOV; RealSense spun out of Intel in 2025 | not recorded | R | [30] |
| Arducam ToF (`arducam-tof-camera`) | 240x180, 2 m / 4 m modes: hand-presence only | not recorded | R | [27] |
| ORB-SLAM3 (`orb-slam3`) | stereo-inertial ATE 3.6 cm (EuRoC drone), 9 mm (TUM-VI room, hand-held); GPLv3 | 0 | R (corrected from 3.5 cm) | [12] |
| OpenVINS (`openvins`) / Basalt (`basalt-vio`) | MSCKF, GPL-3.0 / BSD-3-Clause (used by Monado); EuRoC ATE not recorded | 0 | R | [13][14] |
| TDK ICM-42688-P (`tdk-icm-42688-p`) | gyro 0.0028 dps/rtHz, accel 70 ug/rtHz, 0.88 mA (6-axis LN), +/-2000 dps, 2.5x3x0.91 mm | chip roughly $4-8 (R) | R | [31] |
| Bosch BMI270 (`bosch-bmi270`) | gyro 0.008 dps/rtHz, accel 160 ug/rtHz (low-confidence recall) | chip roughly $2-5 (R) | R | [31] |
| CEVA BNO085 on Adafruit 4754 (`ceva-bno085`) | on-chip fusion: rotation / game / gyro-integrated rotation vector; noise density not published | 24.95 `UNVERIFIED` | R | [32] |

Derived: 9 mm VIO error at 0.45 m is 1.15 deg. That is above the HiFi 0.3 deg registration target and close to a 96-well pitch (1.29 deg), so plate overlays need object-anchored registration (fiducials or model tracking) on top of VIO. A head IMU is still worth fitting in LoFi: a BNO085 gives 3DoF pose for gating blurry frames and stabilising head-locked UI for $25.

### F3. Eye tracking

| Item (record id) | Rate | Accuracy | Cameras | Integration | Price | Mark | Src |
|---|---|---|---|---|---|---|---|
| Pupil Labs Neon (`pupil-labs-neon`) | gaze up to 200 Hz on newer Companion phones; about 120 Hz on a OnePlus 8 | 1.8 deg uncalibrated, about 1.3 deg with offset correction `UNVERIFIED` (white paper not read) | 2x IR 192x192 @ 200 Hz, 850 nm LEDs; scene 1600x1200 @ 30 Hz, 103 x 77 deg; 9-DoF IMU @ 110 Hz; 1 mic | Android Companion phone over USB-C (power and compute); "Bare Metal" kit (nest PCB + cable) and CAD for custom frames | several thousand EUR, not recorded | V (specs) | [7][8][9] |
| Pupil Core (`pupil-labs-core`) | 200 Hz | 0.6 deg calibrated, lab conditions; precision 0.02 deg | UVC eye cameras; open source (LGPL-3.0) | wired to a PC | not recorded; sales status unknown | R | [34] |
| DIY IR cameras + Pupil Core software (`pupil-core-diy-ir`) | camera-dependent | not published: MEASURE | 2 UVC IR cameras + 850 nm LEDs within IEC 62471 exempt limits | Linux PC or Jetson | not priced | R | [34] |

Derived: 1.3-1.8 deg is 10-14 mm at 0.45 m. That identifies the tube, rack or panel region, not the well. Neon's scene camera gives 4.5 px per character, so it cannot be the OCR camera. A bought Companion phone counts against the budget.

### F4. Compute options

| Option (record id) | AI throughput | Memory | Power | Price (USD) | Mark | Src |
|---|---|---|---|---|---|---|
| Raspberry Pi 5 8 GB (`rpi-5-8gb`) | CPU only | 8 GB | 27 W (5 A) PSU recommended; **800 mA typical bare board (4.0 W derived)**; USB peripherals capped at 600 mA on a non-5 A supply | 95 `CONFLICT` 80 (launch) | V (power), R (price) | [3][35] |
| Pi Zero 2 W (`rpi-zero-2-w`) | CPU; H.264 1080p30 encode (R) | 0.5 GB | 2 A PSU; 350 mA typical (1.75 W) | 15 `UNVERIFIED` | V (power) | [3][36] |
| Compute Module 5 (`rpi-cm5`) | as Pi 5 | 2-16 GB | not recorded | from 45 (floor) | R | [35] |
| AI HAT+ 13 TOPS (`rpi-ai-hat-plus-13`) | Hailo-8L 13 TOPS INT8; YOLO11s 91.9 FPS bs1 / 190 bs8; YOLOv8s 110 FPS | none (uses Pi RAM); no LLM/VLM | not published | 70 `UNVERIFIED` | V | [2][4] |
| AI HAT+ 26 TOPS (`rpi-ai-hat-plus-26`) | Hailo-8 26 TOPS INT8; YOLO11s 111 FPS bs1 / 303 bs8; YOLOv8s 491 FPS | none; no LLM/VLM | Hailo-8 chip 2.5 W typical `UNVERIFIED` | 110 `UNVERIFIED` | V | [2][5] |
| AI HAT+ 2 (`rpi-ai-hat-plus-2`) / Hailo-10H M.2 (`hailo-10h-m2`) | Hailo-10H 40 TOPS INT4; LLM/VLM "up to ~6 billion parameters" | 8 GB on board | ~2.5 W `UNVERIFIED` | 130 `CONFLICT` 200 | V (specs), W (price) | [2][19][20] |
| Jetson Orin Nano Super dev kit (`nvidia-jetson-orin-nano-super-devkit`) | 67 TOPS; YOLO26s FP16 7.17 ms | 8 GB, 102 GB/s | 7-25 W `UNVERIFIED` | 249 `UNVERIFIED` | V (specs, via Ultralytics), R | [6][37] |
| **Orin NX 16 GB, reComputer J4012 (owned)** (`seeed-recomputer-j4012`) | 100 TOPS; YOLO26s FP16 6.41 ms on this exact model | 16 GB, 102.4 GB/s | nvpmodel 10 / 15 / 25 W + MAXN; Super mode not supported on this Classic unit | owned | V (Ultralytics), repo doc | [6][33] |
| Jetson AGX Orin 64 GB dev kit (`nvidia-jetson-agx-orin-64gb-devkit`) | 275 TOPS | 64 GB, 204.8 GB/s | 15-60 W `UNVERIFIED` | 1,999 `UNVERIFIED` | V (Ultralytics), R | [6][37] |
| Jetson AGX Thor dev kit (`nvidia-jetson-agx-thor-devkit`) | 2,070 TFLOPS (FP4 sparse) | 128 GB, 273 GB/s | 40-130 W | 3,499 `UNVERIFIED` | V (Ultralytics), R | [6][38] |
| Snapdragon AR1+ Gen 1 (`qualcomm-snapdragon-ar1-plus-gen1`) | not published | n/a | n/a | in Rokid Glasses 2: CNY 3,699, China only; international launch planned at CES 2027 | S (`data/cots-display-glasses.yaml#rokid-glasses-2`) | [23][24] |
| Snapdragon XR2+ Gen 2 (`qualcomm-snapdragon-xr2-plus-gen2`) | not published | n/a | n/a | via Galaxy XR, $1,799 (S, `data/enterprise-ar-headsets.yaml#samsung-galaxy-xr`) | S / R | [39] |
| Rockchip RK3588 (`rockchip-rk3588`) | 6 TOPS NPU; RKLLM for small LLMs; no measured VLM figure found | board-dependent | not recorded | not recorded | R | [40] |
| Pixel 10 / iPhone 17 (`google-pixel-10`, `apple-iphone-17`) | NPU TOPS not published; MiniCPM-V 4.7 (35B-A3B) 13 tok/s on iPhone 17 Pro Max (vendor claim; S, `data/procedural-error-detection-ai.yaml#minicpm-v-4-7`) | not recorded | not recorded | 799 each `UNVERIFIED` | R / S | [41] |

### F5. Measured throughput that sizes the pipeline

| Workload | Hardware | Number | Unit | Mark | Src |
|---|---|---|---|---|---|
| YOLO11s 640 px, batch 1 (hardware mAP 45.1) | Hailo-8L (13 TOPS) | 91.9 | FPS | V | [4] |
| YOLO11s 640 px, batch 1 | Hailo-8 (26 TOPS) | 111 | FPS | V | [5] |
| YOLO11s 640 px, batch 8 | Hailo-8L / Hailo-8 | 190 / 303 | FPS | V | [4][5] |
| Note: Hailo measured on an x86 host over PCIe Gen 3 x4; the Pi 5 gives the HAT one lane | | | | V | [4][5] |
| YOLO26s TensorRT FP16, inference only | Orin NX 16 GB (J4012) / Orin Nano Super | 6.41 / 7.17 | ms | V | [6] |
| YOLO11s TensorRT FP16 | Orin NX 16 GB | 7.9 | ms | repo doc (`ultralytics-yolo11s`) | [33] |
| Gemma 4 E2B decode, batch 1 (llama.cpp / with MTP) | Orin Nano Super (same 102 GB/s as our NX) | 21.3 / 43.4 | tok/s | S (`data/procedural-error-detection-ai.yaml#gemma-4-e2b-jetson`) | [15] |
| Qwen3.5-4B decode, batch 1 (llama.cpp / with MTP) | Orin Nano Super | 10.2 / 21.6 | tok/s | S (`#qwen3-5-4b-jetson`) | [15] |
| Gemma 4 E2B decode (vLLM / with MTP) | AGX Orin | 51.0 / 134 | tok/s | S | [15] |
| Gemma 4 E2B / Qwen3.5-4B decode (vLLM) | AGX Thor | 69.4 / 56.1 | tok/s | S | [15] |
| LLM on Hailo-10H vs Pi 5 CPU | AI HAT+ 2 | the Pi 5 CPU was faster; the NPU was slightly more energy-efficient | qualitative | W | [21] |

Derived latency budget. A 30-token verdict decodes in about 1.4 s on the J4012 (Gemma 4 E2B, llama.cpp proxy), 0.6 s on an AGX Orin with vLLM and 0.2 s with MTP. Image prefill and encoding are not published and come on top. LoFi R-AI-2 (4 s) is reachable on the owned J4012. HiFi R-AI-2 (1.5 s) needs AGX-Orin-class hardware or very short outputs. The fast path (detector at 6-9 ms on Jetson, 9-11 ms per frame on Hailo) fits R-AI-1 (600 / 250 ms) with a wide margin, so the latency is the camera, the network and the rule logic.

### F6. Power: packs, runtime and hot swap

| Item (record id) | Number | Unit | Mark | Src |
|---|---|---|---|---|
| USB PD 3.1 (`usb-pd-3-1`) | SPR 100 (20 V 5 A); EPR 240 (48 V 5 A); PPS about 3.3-21 V | W | R | [42] |
| FAA spare lithium batteries (`faa-lithium-battery-carry-on`) | <= 100 Wh without approval; 101-160 Wh with airline approval, max 2 spares; carry-on only | Wh | R | [43] |
| 20,000 mAh bank (`stat-power-bank-energy`) | 74 (3.7 V) | Wh | derived | - |
| Anker 737 / PowerCore 24K (`anker-737-power-bank-24k`) | 86.4 Wh, 140 W max, about 630 g (137 Wh/kg derived) | Wh, W, g | R | [44] |
| Pi 5 power input | 5 V only; a 5 V 3 A bank works with a 600 mA USB cap | V, A | V | [3] |
| J4012 power input | 9-19 V: needs a PD trigger at 15 V (or 12 V), never 20 V | V | repo doc | [33] |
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
| OSHA PEL / action level / exchange (`osha-1910-95-noise`) | 90 / 85 / 5 | dBA, dB | R | [45] |
| NIOSH REL / exchange (`niosh-rel-noise`) | 85 / 3 | dBA, dB | R | [46] |
| NRR derating for dBA (S, `data/aviation-mx-domain.yaml#osha-1910-95-appb-nrr-derating`) | NRR - 7 | dB | R | [45] |
| Biosafety cabinet noise limit (`nsf-ansi-49-bsc-noise`) | 67 | dBA | R | [47] |
| Speech at 1 m, normal / raised / loud / shout (`ansi-s3-5-speech-levels`) | 62.35 / 68.34 / 74.85 / 82.30 | dB SPL | R | [48] |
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
| Whisper large-v2 (`openai-whisper-large-v2`) | 1550 M params, ~10 GB VRAM | 2.7% WER LibriSpeech test-clean `UNVERIFIED`; WER rises steeply below about 10 dB SNR (paper figure, not transcribed) | turbo 809 M, ~6 GB, ~8x faster; small 244 M ~2 GB; base 74 M; tiny 39 M; .en better at tiny/base | V (sizes), R (WER) | [10][49] |
| NVIDIA Parakeet TDT 0.6B v2 (`nvidia-parakeet-tdt-0.6b-v2`) | 600 M | 6.05% average WER, Open ASR Leaderboard; RTFx 3380 (datacentre GPU) | Jetson throughput not recorded | R | [50] |
| Moonshine (`useful-sensors-moonshine`) | tiny 27 M / base 61 M (2024, R); now streaming models down to ~1 MB | vendor: largest model "higher accuracy than Whisper Large V3" (no table) | pip `moonshine-voice`; Pi, Linux, Android, iOS; MIT for streaming models | V (README), R (sizes) | [11] |
| whisper.cpp (`whisper-cpp`) | runtime | n/a | CPU/CUDA; MEASURE on Pi 5 and J4012 | R | [51] |

Hearing protection. The Shokz OpenComm2 (bone-conduction playback, boom mic, $199 `UNVERIFIED`) leaves the ear canal free for earplugs. Its UC version has a USB dongle that avoids Bluetooth HFP on Linux (R). The 3M PELTOR WS ALERT XPI (Bluetooth earmuff with a boom mic, NRR 25 dB `UNVERIFIED`) is the ramp option. Glasses temples break the earmuff seal and cut real attenuation; the size of the loss is not recorded. So the HiFi frame needs thin, flat temples.

### F8. Connected tools and instruments: can a third party read the value live?

| Tool (record id) | Link | Live third-party feed | Evidence | Mark | Src |
|---|---|---|---|---|---|
| METTLER TOLEDO balances, MT-SICS (`mettler-toledo-mt-sics`) | RS-232 / USB / Ethernet | **Yes**: documented ASCII command set (stable and immediate weight) | vendor reference manual | R | [52] |
| Sartorius balances (SBI) | serial / USB | Yes, documented (R) | vendor manual | R | [52] |
| Atlas Copco Saltus MWR-TA Wi-Fi wrench (`atlas-copco-saltus-mwr-ta`) | Wi-Fi to tightening controller | **Yes at the controller**: Atlas Copco Open Protocol (TCP, example port 4545, last-tightening subscription), implemented by third parties for PowerFocus 4000/6000, PowerMacs, Stanley Alpha 4; whether the MWR-TA reaches it directly is not verified | third-party library README; GE engine-assembly pilot (+8-12% efficiency, real-time torque check) | V (library, secondary `UNVERIFIED`), S (pilot) | [22][25] |
| Snap-on ConnecTorq (`snap-on-connectorq`) | Bluetooth (R) | not found | none read | R | [53] |
| Norbar NorTronic (`norbar-nortronic`) | stores and downloads to a PC (R) | post-hoc only (record channel, not a catch) | none read | R | [53] |
| CDI (Snap-on), Mountz, Tohnichi, Stahlwille | not researched this cycle | unknown | - | - | - |
| Gilson PIPETMAN M Connected (`gilson-pipetman-m-connected`) | Bluetooth to PipettePilot / TRACKMAN Connected (R) | no public BLE GATT spec or SDK found | none read | R | [54] |
| Gilson TRACKMAN Connected (`gilson-trackman-connected`) | tablet-guided pipetting and records (R) | unknown | none read | R | [54] |
| Sartorius Picus 2 (`sartorius-picus-2`) | not verified | unknown | none read | R | [55] |
| Eppendorf, Integra (VIAFLO / VOYAGER) | not researched this cycle | unknown | - | - | - |

Reading: R-SNS-5 LoFi (>= 1 connected instrument) is met by a lab balance over MT-SICS or SBI, with no BLE work. R-SNS-5 HiFi (>= 2) has one documented torque feed: Atlas Copco Open Protocol via a controller, at industrial prices. A connected pipette with an open API is not confirmed. The fallback is OCR of the pipette volume display (3-4 mm digits, so the full-res camera mode).

### F9. Recommended stacks (sensing + compute + power + audio; display optics excluded)

| Stack (record id) | Head-borne add (g) | Belt (g) | Power (W) | Pack (Wh) | Runtime (h) | Cost (USD) | Meets | Misses / risk |
|---|---|---|---|---|---|---|---|---|
| **LoFi-A (recommended)** (`stack-scp-lofi-pi5-belt`): Camera Module 3 on the temple; Pi 5 8 GB + AI HAT+ 26 TOPS + active cooler on the belt; 74 Wh PD bank; wired boom headset | 15 `ASSUMED` | 650 `ASSUMED` | 10 `ASSUMED` | 74 | 6.3 (8.4 on 99 Wh) | 355 (with a $599 display and $15 Z87 glasses: $969) | R-SNS-1/2 (full-res stills: 20 px), R-AI-1 offline, R-WER-2/3, R-SNS-5 via balance | 1 m CSI ribbon from temple to belt is fragile (needs an extender or UVC); VLM needs the owned J4012 over Wi-Fi; hangar voice not covered |
| **LoFi-B** (`stack-scp-lofi-thin-node`): Camera Module 3 + Pi Zero 2 W streaming H.264 over Wi-Fi to the owned J4012 / mini PC | 25 on the strap (15 if the Zero is in a pocket) `ASSUMED` | 250 `ASSUMED` | 2.5 `ASSUMED` (1.75 bare, V) | 37 | 12.6 | 145 | lightest and cheapest; all AI on owned hardware | needs a local AP (ramp) and is network-dependent; the latency added by Wi-Fi and encoding is not measured; 2.4 GHz-only Wi-Fi |
| **HiFi** (`stack-scp-hifi-orin-belt`): world AF camera + 2x OV9281 global-shutter + ICM-42688-P + 2 DIY IR eye cameras on the frame; owned J4012 at 15 W on the belt; AGX Orin 64 GB on-prem; 3x 99 Wh packs with an ideal-diode OR and buffer; PELTOR XPI (ramp) + OpenComm2 (lab) | 45 `ASSUMED` | J4012 mass not published + about 630-730 per pack | 25 `ASSUMED` | 99 per pack | 3.4 per pack; hot swap for 8 h | 3,428 (excluding connected tools; AGX Thor instead adds $1,500) | R-AI-2 1.5 s (AGX Orin decode 51-134 tok/s), R-AI-3 offline, R-SNS-4 90 dBA with a boom mic, R-WER-2 | J4012 on a belt is heavy and needs airflow; DIY eye-tracking accuracy unmeasured; second open connected tool not confirmed; prices recall |

## Implications

### LoFi (<= $1k)

- Buy Camera Module 3 (standard, not Wide). Read labels and pipette displays from full-resolution frames (about 14 fps) or stills on demand. Run activity and hand tracking from the 2304x1296p56 mode. The Wide variant fails R-SNS-1 in every mode (12.9 px at most).
- Use the AI HAT+ 26 TOPS ($110) only if two networks must run at once (e.g. a hand/pose model plus the object detector). Batch-8 throughput is 59% higher. For one detector at camera rate the 13 TOPS HAT ($70) is within 21% and saves $40.
- Replace the BOM's "10 Ah" bank. At 37 Wh it gives about 3.1 h at 10 W, just over R-WER-2. A 74 Wh bank gives 6.3 h and a 99 Wh bank covers the shift (8.4 h). A 74-99 Wh bank weighs about 450-730 g (derived at 137-160 Wh/kg). 5 V 3 A banks are fine for a Pi 5 with a CSI camera and HAT, but USB is capped at 600 mA.
- Plan VLM checks on the owned J4012 over Wi-Fi: about 1.4 s for a 30-token Gemma 4 E2B verdict plus image prefill, inside the 4 s LoFi target. Do not count on the AI HAT+ 2 for VLM latency.
- Connected instrument: integrate a lab balance over MT-SICS or SBI first. It is documented and has no BLE risk. Read pipette volumes by OCR.
- Audio: a wired close-talk boom headset gives about +25 dB SNR at 75 dBA (derived), which meets R-SNS-4 LoFi. A glasses-frame mic does not work in the hangar.
- Build LoFi-B first as a bench rig. It costs $145, uses the owned compute and gives the first latency and recognition measurements.

### HiFi (<= $10k)

- Run the fast path on the owned Orin NX at 15 W: YOLO26s at 6.4 ms, VIO, eye tracking and ASR. Run the slow path on an AGX Orin 64 GB server ($1,999 `UNVERIFIED`): 51 tok/s Gemma 4 E2B, 134 with MTP. AGX Thor ($3,499 `UNVERIFIED`, 69 tok/s) breaks the $10k total with about $3.4k of optics.
- For VIO, use 2x OV9281 global shutter + ICM-42688-P (gyro noise about 3x lower than BMI270) with Basalt (BSD) rather than ORB-SLAM3 (GPLv3). Expect about 1 cm ATE, not 0.3 deg overlay accuracy. Add fiducials on plates and fixtures for registration.
- Eye tracking: Neon is the bought benchmark (200 Hz, Bare Metal kit for custom frames, needs a Companion phone). DIY IR cameras on Pupil Core software are the budget path, and their accuracy must be measured. At 1.3-1.8 deg, gaze can select a rack or panel region, not a well.
- Power: about 25 W means 3.4 h per 99 Wh pack. Use three airline-legal packs or two plus a mid-shift charge, with a 15 V ideal-diode OR and a buffer for no-reboot swaps (R-WER-3).
- Ramp voice: hearing-protection Bluetooth headset with a boom mic (about +5 dB raw SNR at 95 dBA, plus its noise cancelling). Use thin flat temples so the muff seals. Bone-conduction sensing (LIS25BA-class) is a frame-integrated option to prototype and MEASURE.
- Connected tools: budget for an Atlas Copco Open Protocol path (controller-based) or a wrench with a documented BLE/serial feed. The $600 wrench and $900 pipette BOM lines are unsupported until an API is found.

## Open questions

1. What do raspberrypi.com product pages list today for Pi 5 8 GB, CM5, Camera Module 3, AI Camera and AI HAT+ 13/26/2 prices? Confirm or replace the $95 (Pi 5) and $130 vs $200 (AI HAT+ 2) CONFLICTs.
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
13. What are the gyro and accel noise densities and the current draw on the BMI270 and ICM-42688-P datasheets, and the BNO085 rotation-vector accuracy? Read the Bosch, TDK and CEVA datasheets.
14. What do 99 Wh USB-C PD banks with 15 V output weigh (g), and do they drop output when a charger is plugged in? Weigh two candidates and MEASURE with an oscilloscope on the 15 V rail.
15. Can an individual buy a Snapdragon AR1+ development kit, or only glasses (Rokid Glasses 2 outside China after CES 2027)?
16. What are the current OAK-D SR, OAK4 D and RealSense D405 prices, masses (g) and power (W)? Check the Luxonis and RealSense stores.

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
12. Campos et al., ORB-SLAM3: https://arxiv.org/abs/2007.11898 and https://github.com/UZ-SLAMLab/ORB_SLAM3 (R)
13. OpenVINS: https://github.com/rpng/open_vins (R)
14. Basalt: https://gitlab.com/VladyslavUsenko/basalt (R)
15. NVIDIA Jetson AI Lab benchmarks (read by the sibling note `procedural-error-detection-ai`): https://github.com/NVIDIA-AI-IOT/jetson-generative-ai-playground/blob/main/src/data/benchmarks.json (S)
16. Luxonis OAK-D SR docs: https://docs.luxonis.com/hardware/products/OAK-D%20SR.md (W)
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
27. Arducam (product pages for IMX519, OV64A40, OV9281, ToF): https://www.arducam.com (R)
28. Sony IMX586 announcement (July 2018): https://www.sony-semicon.com (R)
29. Luxonis docs (OAK-D Lite, OAK4): https://docs.luxonis.com (R)
30. RealSense D405: https://www.realsenseai.com (R)
31. TDK ICM-42688-P and Bosch BMI270 datasheets: https://invensense.tdk.com and https://www.bosch-sensortec.com (R)
32. Adafruit BNO085 breakout: https://www.adafruit.com/product/4754 (R)
33. Repository build guide (read 2026-10): docs/arhud-build-src/parts/02b_bom.html, 04_b2.html, 05_b3.html, 06_b4.html (repo)
34. Pupil Labs Core: https://pupil-labs.com/products/core and https://github.com/pupil-labs/pupil (R)
35. Raspberry Pi 5 / CM5 product pages and news (2025-12-01 price rise): https://www.raspberrypi.com/products/raspberry-pi-5/ and https://www.raspberrypi.com/news/ (R)
36. Raspberry Pi Zero 2 W: https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/ (R)
37. NVIDIA Jetson modules and Orin Nano Super dev kit: https://developer.nvidia.com/embedded/jetson-modules and https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/nano-super-developer-kit/ (R)
38. NVIDIA Jetson Thor: https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/ (R)
39. Sibling record `data/enterprise-ar-headsets.yaml#samsung-galaxy-xr` (S)
40. Rockchip RKLLM: https://github.com/airockchip/rknn-llm (R)
41. Sibling record `data/procedural-error-detection-ai.yaml#minicpm-v-4-7`, from https://github.com/OpenBMB/MiniCPM-o (S)
42. USB-IF, USB Power Delivery: https://www.usb.org/usb-charger-pd (R)
43. FAA PackSafe, lithium batteries: https://www.faa.gov/hazmat/packsafe/lithium-batteries (R)
44. Anker 737 Power Bank (PowerCore 24K, model A1289): https://www.anker.com (R)
45. OSHA 29 CFR 1910.95: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.95 (R)
46. NIOSH 98-126: https://www.cdc.gov/niosh/docs/98-126/ (R)
47. NSF/ANSI 49, biosafety cabinetry: https://www.nsf.org (R)
48. ANSI/ASA S3.5-1997 (R2017), Speech Intelligibility Index, Table 3: https://webstore.ansi.org (R)
49. Radford et al., Whisper paper: https://arxiv.org/abs/2212.04356 (R)
50. NVIDIA Parakeet TDT 0.6B v2 model card and Open ASR Leaderboard: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 and https://huggingface.co/spaces/hf-audio/open_asr_leaderboard (R)
51. whisper.cpp: https://github.com/ggml-org/whisper.cpp (R)
52. METTLER TOLEDO MT-SICS reference manual: https://www.mt.com (R)
53. Snap-on Industrial and Norbar product pages: https://www.snapon.com and https://www.norbar.com (R)
54. Gilson PIPETMAN M Connected and TRACKMAN Connected: https://www.gilson.com (R)
55. Sartorius Picus 2: https://www.sartorius.com (R)
