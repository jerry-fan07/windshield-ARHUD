# Software platforms and stacks for the proactive assistant on glasses

- **Topic:** glasses OSes/SDKs (what a third party gets from camera, mic, display, compute), XR runtimes and engines, streaming multimodal AI APIs, on-prem VLM serving on Jetson, sensor-graph buses, ELN/LIMS and MRO integration points, licences, and a recommended LoFi and HiFi software stack
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** The shared WebSearch budget was used up before this note started, and WebFetch/curl could not reach most vendor hosts (ai.google.dev, docs.benchling.com, developer.nvidia.com, huggingface.co, dl.google.com, gitlab.freedesktop.org, packages.unity.com were refused by the session proxy). Values were therefore read from primary files that were reachable: vendor GitHub repositories (raw files), package registries (PyPI, npm, NuGet, crates.io, including package contents), and platform.claude.com. Gemini and OpenAI prices come only from the community LiteLLM price table, which cites the vendor pricing pages; they are tagged `UNVERIFIED`. Rows marked "(sibling)" reuse values, URLs and tags from `research/cots-display-glasses.md` and `research/enterprise-ar-headsets.md`, which were also seen 2026-12-04 through search extracts. `ASSUMED` marks my own assumptions; "derived" marks arithmetic on cited numbers. All values seen 2026-12-04. `[n]` refers to the Sources list.

## Summary

No glasses SDK under $1k gives full-rate raw camera, mic and display to a Linux edge box without a phone app in between. Closest: Brilliant Frame (Python BLE host on Linux; JPEG stills ≤ 720x720) and MentraOS miniapps (Apache-2.0; streams go straight to your own WHIP/RTMP/SRT ingest; Mentra's managed SRT relay adds 10–20 s). Meta DAT 1.1 (2026-11-20) streams ≤ 720x1280 at 30 fps, but photo, audio and speech are experimental and cannot ship. Cloud: Gemini 4 Live (16 kHz audio, JPEG ≤ 1 fps), OpenAI gpt-realtime-2.1 and gpt-live-1.1, Claude (images only; a 1 MP frame is 1,296 tokens, so Haiku 5.5 at 1 fps costs $0.47/h). On-prem: Qwen3.5-4B and Gemma 4 E2B/E4B support Orin NX 16 but have no benchmark there; decode is 28–51 tok/s on AGX Orin and 10–21 on Orin Nano Super. Recommendation: deterministic procedure engine plus local VLM checks; cloud optional.

## Findings

### F1. Glasses and device SDKs: what a third-party app can do

| Platform (version, date) | Camera frames | Microphone | Display | Where the app runs / compute | Transport, host | Licence | Catch | Src |
|---|---|---|---|---|---|---|---|---|
| **MentraOS + `@mentra/miniapp` 3.4.1** (2026-12-02) | `takePhoto` sizes low/medium/high/max. `mode:"text"` captures at max quality and "optimizes BLE delivery for readable text". `transferMethod` is auto (direct Wi-Fi upload, falls back to BLE), direct, or ble. `setFov` presets narrow/standard/wide; base is the full sensor at 118 deg (`CONFLICT` sibling: 119 / 112). Video: `startUnmanaged` publishes to your own rtmp/rtmps/srt/whip URL. `startManaged` uses the Mentra relay. Width, height, bitrate and fps are settable | Transcription stream (`transcription:auto`, cloud auto-detect); mic module | `display.render` boxes in raw device px (example 576x288) | JS miniapp runs on the phone inside the Mentra Runtime. Several apps share one glasses connection | Phone app over BLE + Wi-Fi; physical phone required (no BLE in emulators) | Apache-2.0 (OS and SDK) | `takePhoto` resolves only after delivery "through the phone/cloud upload path". `permissions.has()` does not report the OS grant. The older cloud SDK `@mentra/sdk` is at 2.1.29, with 3.0.0-alpha.4 dated 2026-04-30 | [1][2][3][4][5] |
| MentraOS supported glasses | Mentra Live (camera, no display); Even G2, Vuzix Z100, Even G1 (display, no camera); NIMO "coming soon" | — | — | — | — | — | Display + camera therefore means two devices | [1] |
| **Brilliant Labs Frame** (`frame-sdk` 1.2.4, 2025-01-22; `frame-ble` 1.1.1; `frame-msg` 5.2.1) | OV09734, 1280x720 sensor. JPEG stills only, square 100–720 px, pan ±140, 5 quality levels. Manual exposure, gain and register access. No video stream | ICS-41351 MEMS, 4–20 kHz, 4–16 bit, streamed in MTU-size chunks | 0.23" micro-OLED, 640x400, 20 deg FOV, 255 colours (YCbCr) | Lua on nRF52840 (Cortex-M4F 64 MHz, 1 MB flash) + Lattice CrossLink-NX FPGA | BLE 5.3. Python host runs on Linux, so it can pair directly with a Jetson | frame-sdk MIT; frame-ble, frame-msg BSD | Photo transfer time not published. 210 mAh battery | [6][7][8][9][10][11] |
| **Even Realities G1** (EvenDemoApp protocol) | none | Right-arm mic only. LC3 audio stream. Max 30 s per Even AI recording | Text pages (488 px wide, 5 lines per screen in the demo). Images: 576x136 1-bit BMP in 194-byte packets + CRC | Phone app | Two BLE links, one per arm; send left first, then right after its ACK | Demo app BSD-2-Clause | Protocol is reverse-documented demo code, not a supported SDK | [12] |
| **Even Hub SDK 0.0.16** (2026-09-24) for G2 | none on glasses (`captureImageFromCamera` uses the phone camera) | `audioControl(true, Glasses or Phone)`: processed PCM frames, each with a raw int16 direction label | 576x288, 4-bit, container model (sibling) | Runs in the Even App WebView on the phone. IMU reports at pace P100–P1000 | BLE via Even App | MIT | Consumer app path. Enterprise SDK below avoids the Even App | [13][16] |
| **Even G2 Enterprise SDK** (announced 2026-11-10) | none | glasses mic (as above, `ASSUMED`) | as above | Your own Flutter/iOS/Android app | Direct BLE; no Even server at runtime (sibling) | Apache-2.0 source "planned", no date (sibling) | Mobile only; Linux host not documented | [14][15] |
| **Meta Wearables DAT 1.1.0** (Android and iOS, 2026-11-20; 1.0.0 was 2026-09-24) | Stream 720x1280, 504x896 or 360x640 at 2/7/15/24/30 fps, HEVC or decoded (sibling). `[Experimental]` photo capture with transfer progress | `[Experimental]` camera audio stream; on-device speech transcription | Display module (flexbox UI, buttons) for Ray-Ban Display | Phone app. Glasses report thermal, battery, don and hinge state | BT Classic + Wi-Fi (sibling); Maven Central `com.meta.wearable` | Proprietary Meta Wearables Developer Terms | Experimental features: "apps using them cannot be published yet". Analytics and crash reporting are on unless the app opts out. New stream errors in 1.1: `HINGE_CLOSED`, `THERMAL_HOT`, `BATTERY_LOW`, `PEAK_POWER_LIMIT` | [17][18][19][20] |
| **Android XR, Jetpack XR Projected** (`androidx.xr.projected`) | Glasses camera reached through a projected-device `Context` (`createProjectedDeviceContext`, API 34+); input action `TOGGLE_APP_CAMERA`. Frame API itself not checked | via projected device audio | `ProjectedDisplayController` presentation modes `AUDIO_ON` / `VISUALS_ON`; capability `CAPABILITY_VISUAL_UI` | App runs on the phone and projects to the glasses | Phone ↔ glasses | AndroidX Apache-2.0; samples Apache-2.0 | 27 API elements are `@ExperimentalProjectedApi`. Display glasses are dev-only through the Developer Catalyst program (sibling) | [21][22][23][24] |
| **Snap Spectacles / Specs** (Lens Studio ≥ 5.15 for AI samples) | Camera Module up to 30 fps; stills 3200x2400 (sibling) | Mic frames → Base64 PCM16 for the realtime APIs | Binocular OST, Lens UI | Lens (TypeScript) runs on glasses (Snap OS). SnapML on-device models | Remote Service Gateway (RSG) relays **OpenAI Realtime** and **Gemini Live** over WebSocket with audio + camera. Snap Cloud (Supabase). Spectacles Mobile Kit (BLE to a phone app) | Proprietary | Needs an RSG token from Snap. Camera + internet needs a user prompt (experimental Lenses, sibling). Specs $2,195 (sibling) | [25][26][27][28] |
| **Vuzix Ultralite SDK** (Z100) | none | none | Notifications, text, images | Android 12+ app; **requires the Vuzix Connect app** | BLE | not retrieved (repo LICENSE 404) | Phone-bound | [29] |
| Vuzix M400/M4000, RealWear Arc 3/Navigator 520 | Standard Android camera API (sibling) | Android audio | Monocular Android | On-glasses Android (M400 Snapdragon XR1; RealWear Snapdragon 662, AOSP 13) | Wi-Fi/BT | vendor | 3DoF only; no world registration (sibling) | [30][31] |
| Magic Leap 2 | `XR_ML_pixel_sensor` (experimental): RGB, world, depth, eye cameras with poses (sibling) | yes | 70 deg OST, OpenXR | On-device AMD x86 | Wi-Fi | vendor | Resellers until 2026-12-31; support ends 2027-12-31 (sibling) | [32] |

### F2. Transfer, latency and bandwidth figures

| Path | Figure | Unit | Tag | Src |
|---|---|---|---|---|
| Frame BLE MTU | 27 to 251 | bytes per packet (depends on host OS/BT) | — | [8] |
| Frame raw-data payload | MTU − 4 | bytes per notification | — | [8] |
| Frame photo | ≤ 720x720 JPEG; transfer time **not published** | — | — | [7] |
| Even G1 image upload | 576x136x1 bit = 9,792 bytes = 51 packets of 194 B, sent to each arm | bytes, packets | derived | [12] |
| Even G1 mic | max 30 s per AI recording; LC3 codec | s | — | [12] |
| Mentra managed stream, SRT (default) | "~10–20 s" via LL-HLS | s | — | [2] |
| Mentra managed stream, WHIP | "sub-second" WebRTC playback; no recording | s | — | [2] |
| Mentra `takePhoto` default timeout | 60 | s | — | [2] |
| Mentra SDK design note | an assistant turn "racing a capture against a ~1s latency cap" | s | design intent, not a measurement | [2] |
| Meta DAT stream | max 30 fps; floor 15 fps on bandwidth fallback; latency not published | fps | (sibling) | [19][20] |
| Gemini Live input limit (Gemini 4 Live) | images/video as JPEG at ≤ 1 fps; audio 16-bit PCM, 16 kHz | fps, kHz | — | [71] |
| Gemini Live reference sample | 1 frame/s, JPEG ≤ 1024 px long edge; audio in 16 kHz PCM, out 24 kHz, 1,024-sample chunks | fps, kHz | — | [39] |
| Gemini Live context compression in sample | trigger 25,600 → target 12,800 | tokens | — | [39] |
| OpenAI Realtime (Snap sample) | 24 kHz in and out | kHz | — | [26] |
| OpenAI Live API sessions | connected calls ≤ 2 h; ringing ≤ 3 min; ephemeral client secret 10–7,200 s (default 600) | s | — | [43] |
| Claude image limits | ≤ 8000x8000 px; ≤ 10 MB base64 per image; ≤ 600 images per request; 128 MB request | — | — | [45] |
| Claude image tokens | ⌈w/28⌉ x ⌈h/28⌉; cap 4,784 tokens / 2,576 px long edge (Claude 4.7+), 1,568 on older models | tokens | — | [45] |
| LabOS lab copilot (reference system) | 4 fps video to an on-prem VLM; feedback about 5–10 s | fps, s | `UNVERIFIED` (sibling) | [70] |

### F3. XR runtimes, engines and toolkits (for custom HiFi hardware)

| Item | Version / date | What it gives | Platforms | Licence | Src |
|---|---|---|---|---|---|
| Khronos OpenXR SDK (loader, headers) | 1.1.65, 2026-10-16 | Standard API between app and runtime | Windows, Linux, Android | Several licences, declared per file | [33] |
| Monado (open-source OpenXR runtime) | not checked (host unreachable) | Runtime and driver framework for custom headsets on Linux/Android | Linux, Android | BSL-1.0 `ASSUMED` | [38] |
| StereoKit | 0.4.0-preview.3902 (NuGet) | C# mixed-reality library on OpenXR; runtime asset loading | Quest, Android XR, WMR, SteamVR, Varjo, **Monado**; binaries for Linux x64/ARM64 and Android | MIT | [34][35] |
| Godot + `godot_openxr_vendors` | current master | Engine + vendor OpenXR extensions | Android XR, Meta, Pico, any OpenXR runtime | MIT (some vendor parts licensed separately) | [36][37] |
| Unity XR (OpenXR, Android XR) | **not verified this cycle** (registry blocked) | — | — | Unity terms (proprietary) | — |
| Android XR (Jetpack XR, Unity, Godot, Unreal, OpenXR) | DP4 2026-05 (sibling) | Headset + glasses; Glimmer UI for display glasses | Android XR devices | Apache-2.0 (Jetpack) | [23][24] |
| Snap Lens Studio | ≥ 5.15 | Lens authoring, SnapML, RSG | Spectacles / Specs only | Proprietary | [25][26] |

### F4. Cloud streaming multimodal APIs

| API | Model IDs seen | Inputs → outputs | Price (USD per 1M tokens unless noted) | Retention, residency, on-prem | Src |
|---|---|---|---|---|---|
| **Gemini Live API** | `gemini-4-live` and `gemini-4-live-translate` (Google Live API examples). `gemini-3.8-live`, `gemini-3.8-live-extended-thinking`, `gemini-3.1-flash-live-preview` (Google cookbook). LiteLLM names `gemini-4-live` as the successor to 3.8 (`UNVERIFIED`) | Text, 16 kHz PCM audio, JPEG frames ≤ 1 fps → audio (24 kHz) + transcripts. Gemini 4 Live: `thinking_level` MINIMAL (default) to HIGH; proactive audio always on; optional `proactiveVideo` lets it speak unprompted on camera frames. Tools: Google Search, code execution, function calling; non-blocking async tools by default on 3.8. Session resumption; context-window compression | `UNVERIFIED`, same for 3.8 Live and 4 Live: text in 0.75; audio in 3.00; image in 1.00; text out 4.50; audio out 12.00; max input 131,072 tokens. 3.8 Live also lists video at $0.12 per hour | Retention, free-tier data use and on-prem (Google Distributed Cloud) **not verified this cycle**. Vertex `gemini-live-2.5-flash-native-audio` deprecation 2026-12-13 (`UNVERIFIED`) shows how fast models are replaced | [39][40][41][42][71] |
| **OpenAI Realtime API** | `gpt-realtime-2.1`, `gpt-realtime-2.1-mini`, `gpt-realtime-2`, `gpt-realtime-1.5`, `gpt-realtime` (OpenAPI spec) | Text, audio, `input_image` (base64 PNG/JPEG data URL, detail low/high/auto) → audio + text. WebRTC, WebSocket, SIP | `UNVERIFIED`: 2.1 text 4 / 24, audio 32 / 64, image 5; 2.1-mini text 0.60 / 2.40, audio 10 / 20, image 0.80; max input 128,000. `gpt-realtime` deprecation 2027-01-20 | Retention, ZDR and residency **not verified this cycle**; no on-prem option found | [42][43] |
| **OpenAI Live API** (`/v1/live/sessions`) | `gpt-live-1`, `gpt-live-1.1` | Voice sessions over WebRTC or SIP; Responses-style tools. Image/video input **not confirmed** | `UNVERIFIED`: $0.000833 per second = $3.00 per hour | as above | [42][43] |
| **Claude API (Messages, vision)** | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` | Text + images (JPEG/PNG/GIF/WebP) → streamed text; tool use. **No audio input** (no audio, voice or speech page in the docs index) | Haiku 5.5: 0.10 / 0.50 for prompts ≤ 100k tokens, 0.50 / 2.50 above. Sonnet 5.5: 2 / 10. Opus 5.5: 4 / 20. Fable 5.2: 8 / 40. Batch −50%; US-only inference ×1.1 | Conversation content not retained by default, except "Covered Models" (Fable/Mythos), which need 30-day retention. Legacy ZDR by arrangement; HIPAA-ready with a BAA. Also on Bedrock, Vertex and Foundry. **No on-prem model**: the self-hosted Managed Agents server still calls the Claude API with a key | [44][45][46][47][48][49] |
| Comparative latency (Claude) | Haiku 5.5 "Fastest", Sonnet 5.5 "Fast", Opus 5.5 "Moderate"; TTFT in ms not published | — | — | — | [47] |
| SDKs (PyPI) | `google-genai` 3.7.0 (2026-12-02), `openai` 3.63.0 (2026-12-03), `anthropic` 2.17.0 (2026-12-03) | — | — | All Apache-2.0 | [73] |

### F5. Cost per hour of continuous vision (input tokens only)

Assumptions (`ASSUMED`): one frame per interval, a fresh image every time (no cache hits), output tokens ignored.

| Option | Frame | Tokens per frame | 1 fps (USD/h) | 0.25 fps (USD/h) | Basis |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 1000x1000 | 1,296 | 0.47 | 0.12 | derived [44][45] |
| Claude Haiku 5.5 | 512x512 | 361 | 0.13 | 0.03 | derived |
| Claude Haiku 5.5 | 1920x1080 (high-res tier) | 2,691 | 0.97 | 0.24 | derived |
| Claude Sonnet 5.5 | 1000x1000 | 1,296 | 9.33 | 2.33 | derived |
| Claude Opus 5.5 | 1000x1000 | 1,296 | 18.66 | 4.67 | derived |
| Gemini 3.8 Live | video stream | n/a | 0.12 (video only; audio extra) | — | `UNVERIFIED` [42] |
| OpenAI `gpt-live-1.1` | voice session | n/a | 3.00 (per-second billing) | — | `UNVERIFIED` [42] |

Haiku 5.5 bills a whole request at 5x once its prompt exceeds 100k tokens [44]. Keep each request to a short frame window, not the whole session.

### F6. On-prem VLM serving on Jetson

**F6a. Engines**

| Engine | Version / date | Jetson status | Multimodal | Licence | Src |
|---|---|---|---|---|---|
| vLLM | 0.34.0, 2026-11-16 | Jetson AI Lab serves Orin AGX, **Orin NX 16** and Nano 8 with the stock `vllm/vllm-openai:latest` container and W4A16 checkpoints | Qwen3.5, Gemma 4 (image, video, audio) | Apache-2.0 | [50][51][54] |
| llama.cpp (`llama-server`, libmtmd) | master | Jetson AI Lab llama.cpp containers for Orin NX 16, AGX, Nano | GGUF lists include Gemma 4 E2B/E4B/26B/31B, Qwen2.5-VL 3B–72B, SmolVLM / SmolVLM2 (256M–2.2B), InternVL3, Qwen3-Omni, Qwen3-ASR; OpenAI-compatible `/chat/completions` | MIT (`llama-cpp-python` 0.3.38: MIT) | [51][55][72] |
| TensorRT Edge-LLM | 0.12.0, 2026-11-14 | C++ runtime for text, vision, audio, speech and action models. **Jetson Orin is official only on JetPack 7.2 / CUDA 13.2.** Orin runs FP16, INT8 and INT4 only (no FP8/FP4 compute). OpenAI-compatible server is experimental | Gemma 4 family, Qwen3-Omni, Cosmos3-Edge | Apache-2.0 | [56][57] |
| jetson-containers | master | Tested on JetPack 6.2 (CUDA 12.6) and JetPack 7 (CUDA 13.x). Orin gets the Arm SBSA CUDA toolkit from CUDA 13.2 | NanoLLM, VILA, LLaVA and others (legacy) | NVIDIA MIT-style | [53] |

**F6b. Measured decode throughput, single stream (c1, tokens/s).** "AGX Orin" is the benchmark JSON key `orin`, read as AGX Orin 64 GB from the site's device labels (`ASSUMED`). "Nano S" is `orin-nano` (Orin Nano Super 8 GB). **No Orin NX 16 rows exist.** MTP = multi-token-prediction speculative decoding.

| Model (released) | Type | Precision on page | AGX Orin vLLM | AGX Orin vLLM + MTP | AGX Orin llama.cpp | Nano S llama.cpp (+MTP) | Orin NX 16 listed? | Licence (per page) | Src |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-0.8B (2026-02-28) | VLM (text, image, video) | — | 83.5 (c8: 327) | 83.5 | — | — | yes | Apache-2.0 | [50][51] |
| Qwen3.5-4B (2026-02-27) | VLM, 256k context | NVFP4 / W4A16, 2.5 GB | 27.9 (c8: 92.1) | 47.5 | — | 10.2 (21.6) | yes | Apache-2.0 | [50][51] |
| Qwen3.5-9B (2026-02-27) | VLM | — | 16.8 | 30.1 | — | 3.5 | not checked | — | [50] |
| Gemma 4 E2B (2026-04-02) | text, image, video, audio in | W4A16 QAT / Q4_0 GGUF, 5.0 GB | 51.0 (c8: 163) | 134 | 38.3 | 21.3 (43.4) | yes | Apache-2.0 (`UNVERIFIED`: NVIDIA page, not Google) | [50][51] |
| Gemma 4 E4B (2026-04-02) | text, image, video, audio in; 128k | W4A16 QAT / Q4_0, 5.3 GB | 28.6 (c8: 92.0) | 81.3 | 21.9 | 9.5 (25.7) | yes | Apache-2.0 (`UNVERIFIED`) | [50][51] |
| Gemma 4 12B | multimodal | — | 13.2 | 32.8 | 11.0 | — | not checked | — | [50] |
| Gemma 4 26B-A4B (MoE) | multimodal | — | 25.7 | 52.1 | 18.1 | — | not checked | — | [50] |
| Qwen3.6-35B-A3B (2026-04-25) | — | — | 25.2 | 46.4 | — | — | not checked | — | [50] |
| Cosmos3-Edge (2026-07-18) | NVIDIA VLM | — | 38.9 | — | — | — | not checked | — | [50] |
| Cosmos3-Nano 16B (2026-05-30) | reasoning VLM | NVFP4 (page minimum: Thor) | 9.6 | — | — | — | no | NVIDIA Open Model License | [50][51] |

**F6c. Older VLM table on Orin Nano Super** (MLC/NanoLLM era, "end-to-end pipeline ... continuous streaming"; **the page text gives no unit**): VILA1.5-3B 1.06, LLaVA-1.6-7B 0.57, Qwen2-VL-2B 4.4, InternVL2.5-4B 5.1, PaliGemma2-3B 21.6, SmolVLM-2B 12.9 [52]. **Image-prefill latency (time to first token with an image) is not published for any Jetson + VLM pair.**

Owned unit: the J4012 is the "Classic" variant. Its record says Super mode is not supported (`seeed-recomputer-j4012` in `data/sensing-compute-power.yaml`). Orin NX 16 should therefore land between the Nano S and AGX Orin rows above (`ASSUMED`; measure).

### F7. Sensor graph and message buses

| Item | Version / dates | Key facts | Licence | Src |
|---|---|---|---|---|
| ROS 2 Jazzy Jalisco | 2024-05-23 to May 2029 | Ubuntu 24.04 Noble Tier 1 (matches JetPack 7's Ubuntu 24.04, `ASSUMED`); rmw_fastrtps and rmw_cyclonedds Tier 1 | Apache-2.0 (ROS core, `ASSUMED`) | [58][59] |
| ROS 2 Lyrical Luth | 2026-05-22 to May 2031 | Newest LTS. Not yet in REP-2000 on GitHub; platform tiers not verified | — | [58][59] |
| ROS 2 Kilted Kaiju | 2025-05-23 to Nov 2026 (EOL now) | `rmw_zenoh_cpp` Tier 1, all platforms. The ROS docs page prints the EOL as "November 31, 2026" (not a real date) | — | [58][59] |
| ROS 2 Humble | to May 2027 | Ubuntu 22.04 (JetPack 6) | — | [58] |
| rmw_zenoh | per-distro branches (jazzy etc.) | Needs a Zenoh router for discovery by default (multicast off). `ZENOH_ROUTER_CHECK_ATTEMPTS` sets how a node waits for the router | Apache-2.0 / EPL-2.0 (Zenoh) | [60] |
| Eclipse Zenoh | 1.10.2, 2026-10-28 | Pub/sub + query; optional shared memory; zenoh-pico for MCUs | EPL-2.0 OR Apache-2.0 | [61] |
| MQTT (paho-mqtt) | 2.2.0, 2026-11-04 | Broker-based telemetry | EPL-2.0 OR BSD-3-Clause | [62] |
| NATS (nats-py) | 2.17.0, 2026-11-17 | Broker-based messaging | Apache-2.0 | [63] |
| LiveKit / LiveKit Agents | 1.3.0 / 1.9.1 (2026-12-02) | WebRTC media server + realtime multimodal agent framework | Apache-2.0 | [64] |
| Pipecat | 1.17.0, 2026-11-22 | Realtime voice/video agent pipelines. Speech-to-speech services include Gemini Live and OpenAI Realtime; LLMs include Anthropic, Ollama, NVIDIA NIM; WebSocket and WebRTC transports; multi-agent bus | BSD-2-Clause | [65] |
| Ultralytics (YOLO) | 8.4.226, 2026-12-02 | Common detector stack | **AGPL-3.0** (licence risk if shipped) | [74] |

### F8. ELN / LIMS integration points

| System | API facts | Events | Licence / hosting | Src |
|---|---|---|---|---|
| **Benchling** | REST base `/api/v2`. Python SDK `benchling-sdk` 1.25.0 (1.26.0a3 on 2026-11-04). Auth: API key, bearer token, OAuth2 client credentials (Benchling Apps). Rate-limit headers `X-Rate-Limit-Limit/-Remaining/-Reset` (legacy `X-RateLimit-*`); **numeric limits not in SDK**. Services include notebook entries, plates, containers, locations, assay runs/results, workflow tasks, lab automation, instrument query, events, audit | Webhooks v0: `EntryCreated`, `EntryUpdatedFields`, `EntryUpdatedReviewRecord`, `WorkflowTaskCreated / UpdatedStatus / UpdatedFields / UpdatedAssignee`, `AssayRunCreated`, `EntityRegistered`, `Request*`, `AutomationFileTransform*`, `Canvas*` (App UI), `App*` | SDK Apache-2.0; Benchling is SaaS | [66] |
| eLabFTW | Public REST API v2; `elabapi-python` client | not checked | **AGPL-3.0**; self-hosted with Docker, ≥ 512 MB RAM (1 GB recommended); trusted and blockchain timestamping | [67] |
| SENAITE LIMS | Plone-based LIMS (API not checked) | — | GPL-2.0 | [68] |

### F9. MRO and technical-data integration points

| Item | Facts found | Tag | Src |
|---|---|---|---|
| S1000D | Open-source s1kd-tools target Issue 7 and support 6, 5.0 and 4.x. Data-module codes carry info codes: 400 fault isolation, 500 disconnect/remove, 520 remove procedure, 600 repair, 700 assemble/install, 720 install procedure. A **procedural** schema lists steps | Issue 7 status `UNVERIFIED` (tool README, not the S1000D body) | [69] |
| ATA iSpec 2200, ATA Spec 2000 | **not verified this cycle** (no reachable source) | — | — |
| CAMP, Trax, AMOS (MRO/M&E systems) | **not verified this cycle**: API availability, data model and licensing unknown | — | — |

### F10. Recommended software stacks

**LoFi (≤ $1k; head-locked glanceable display; owned Jetson Orin NX + mini PCs)**

| Layer | Choice | Licence | Why | Risky dependency |
|---|---|---|---|---|
| Glasses I/O, option A (no phone) | Brilliant Frame + `frame-ble` / `frame-msg` Python on the Jetson | MIT/BSD | Only option seen where a Linux host talks to the glasses directly (camera, mic, display, IMU tap) | Stills only (≤ 720x720), BLE throughput unmeasured, 20 deg mono display; Frame's production status unconfirmed (sibling) |
| Glasses I/O, option B (phone required) | MentraOS miniapp: Mentra Live camera + Even G2 or Z100 display | Apache-2.0 | WHIP/RTMP straight to a local ingest (no Mentra relay); "text" photo mode | Photo path goes through phone/cloud; phone has to be bought; two devices; Mentra cloud for transcription |
| Ingest on the edge | MediaMTX- or LiveKit-style WHIP/RTMP ingest on the mini PC (LiveKit is Apache-2.0); frames → bus | Apache-2.0 | Keeps video local | MediaMTX not checked this cycle |
| Bus | Zenoh (or ROS 2 Jazzy + rmw_zenoh if robot tooling is wanted) | EPL-2.0/Apache-2.0 | Light, works on Jetson and MCUs | Router needed for discovery |
| Procedure engine | Deterministic state machine over the task card or protocol steps; the VLM only answers bounded checks ("is the tip on well A3?") | own code | Error-intolerant work needs auditable logic | — |
| Local VLM | Gemma 4 E2B or Qwen3.5-4B (W4A16) on Orin NX via vLLM or llama.cpp | Apache-2.0 | Listed for Orin NX 16; Gemma 4 also takes audio | NX speed unmeasured; J4012 Classic cannot use Super mode |
| Voice | Pipecat pipeline (local ASR/LLM; cloud optional) | BSD-2 | Swap between local and Gemini Live / OpenAI without rewriting | — |
| Optional cloud | Gemini 4 Live (voice + ≤ 1 fps vision) or Claude Haiku 5.5 for per-step checks ($0.13–0.47/h at 1 fps) | proprietary | Better accuracy for hard frames | Data leaves site; retention terms vary; models replaced within months |
| Record | Benchling API (entries, results, workflow tasks) or eLabFTW self-hosted | SDK Apache-2.0 / AGPL | Writes steps, timestamps and photos into the ELN | Benchling rate limits unknown |

**HiFi (≤ $10k; world-locked overlays, daylight, eye tracking, fully on-prem AI)**

| Layer | Choice | Licence | Why | Risky dependency |
|---|---|---|---|---|
| Runtime | OpenXR 1.1 with Monado as the runtime for the custom headset; app in StereoKit (C#) or Godot | BSL-1.0 (`ASSUMED`), MIT, MIT | Open, Linux-native, engine-agnostic | Monado driver work for custom optics and eye tracking; Monado not checked this cycle |
| Sensor graph | ROS 2 Jazzy (to May 2029, Ubuntu 24.04) + rmw_zenoh; time-synced camera, IMU, eye, tool topics; MCAP-style logging (`ASSUMED`) | Apache-2.0 / EPL-2.0 | LTS lifetime matches the program; record and replay for validation | Lyrical tier support on Jetson unverified |
| Perception | Jetson Orin NX at the body for detection and tracking (TensorRT); avoid AGPL detectors unless the licence is accepted | — | Low latency | Ultralytics AGPL |
| On-prem VLM / LLM | vLLM OpenAI-compatible server on a bigger on-prem GPU or Jetson AGX-class box (AGX Orin: Gemma 4 E4B 28.6 tok/s, 81.3 with MTP); TensorRT Edge-LLM where JetPack 7.2 is available | Apache-2.0 | No data leaves site (GLP / Part 11, aviation records) | TensorRT Edge-LLM needs JetPack 7.2 on Orin; Seeed J4012 BSP for JP 7.2 unknown |
| Voice | Pipecat or LiveKit Agents with local ASR/TTS and a local LLM | BSD-2 / Apache-2.0 | Same pipeline swaps between local and cloud | — |
| Integration | Benchling webhooks (`WorkflowTaskUpdatedStatus`, `EntryUpdatedFields`) to pull the step context; write results back. MRO: map task cards onto S1000D procedural data modules (info codes 520/720) | Apache-2.0 | Standard data shapes | MRO system APIs (CAMP/Trax/AMOS) unverified |

## Implications

**LoFi**
- Plan the software around a **bridge process on the owned Jetson or mini PC** that terminates every glasses SDK and republishes frames, audio and display commands on one bus (Zenoh). Phone-bound SDKs (DAT, Even, Vuzix, Mentra, Android XR Projected) need a phone bought from the $1k; only Brilliant Frame pairs straight to Linux [7][10].
- Do **not** use Mentra's managed SRT relay for cues (10–20 s latency). Use `startUnmanaged` WHIP/RTMP to a local ingest, or WHIP managed only for remote viewing [2].
- Budget for **stills, not video**, at the decision points (tip in well, torque value on a wrench display). Frame gives ≤ 720x720 JPEG [7]. Mentra has a "text" photo mode built for readable text [2]. Meta DAT at 720x1280 cannot read labels (sibling).
- At ≈1 decision per second, the on-prem budget on an Orin-class box is about 10–50 tok/s decode [50]. Keep VLM answers to a few tokens (yes/no + reason code) and let a deterministic engine own the procedure state.
- Cloud fallback is cheap for sparse checks: Claude Haiku 5.5 at 0.25 fps with 1 MP frames is about $0.12/h input [44][45]. Gemini 3.8 Live video is $0.12/h (`UNVERIFIED`) [42]. Keep each Haiku prompt under 100k tokens to avoid the 5x price [44].
- Licences fit a closed product for MentraOS (Apache-2.0), Frame SDKs (MIT/BSD), Zenoh, vLLM, llama.cpp and Pipecat. Meta DAT is proprietary, analytics are on by default, and its experimental features cannot be published [17][18].

**HiFi**
- A fully on-prem assistant is feasible with open components: OpenXR + Monado (`ASSUMED`) + StereoKit/Godot; ROS 2 Jazzy + Zenoh; vLLM / TensorRT Edge-LLM; Pipecat/LiveKit. The only proprietary links left are the ELN (Benchling SaaS) and the MRO system.
- The owned Orin NX 16 is a **perception and small-VLM node**, not the reasoning server. Gemma 4 E4B decodes 28.6 tok/s on AGX Orin (vLLM, W4A16) and 81.3 with MTP. Orin NX will be slower (`ASSUMED`) [50]. Budget a larger on-prem GPU box within the $10k for 9B–35B-class models.
- TensorRT Edge-LLM (fastest NVIDIA path) supports Orin **only on JetPack 7.2 / CUDA 13.2** [56]. Confirm a JetPack 7.2 BSP for the Seeed J4012 before relying on it; otherwise stay on vLLM / llama.cpp under JetPack 6.2.
- ROS 2 Jazzy (to May 2029) is the safe LTS. Kilted reaches EOL this month [58]. Humble (JetPack 6 / Ubuntu 22.04) ends May 2027.
- Claude, Gemini and OpenAI offer no on-prem model. Claude's self-hosted Managed Agents server still calls the Claude API [48]. A HiFi "fully on-prem" mode must not depend on any of them.
- Use Magic Leap 2 (Pixel Sensor API, OpenXR) only as a data-collection and benchmark rig; support ends 2027-12-31 (sibling) [32].

## Open questions

1. What is the end-to-end time from tap to JPEG on the host for Brilliant Frame at 720x720 and each quality level, on the J4012 (BlueZ) versus a phone? Measure with `frame-msg` and timestamps; record the negotiated MTU (`frame.bluetooth.max_length()`).
2. What is Mentra Live `takePhoto` latency for `transferMethod` direct versus ble and `mode:"text"`? Can the photo path run with no Mentra cloud (local upload URL)? Read `sdk/docs/` in the MentraOS repo and measure.
3. What glass-to-host latency does Mentra `startUnmanaged` WHIP give into a local WHIP server (for example MediaMTX) at 1280x720 / 15 fps? Measure with an LED-flash rig.
4. What decode tok/s and image time-to-first-token do Gemma 4 E2B/E4B and Qwen3.5-4B/0.8B reach on the owned J4012 (Orin NX 16, no Super mode) with vLLM W4A16 and llama.cpp Q4_0, with one 1 MP image? Run the Jetson AI Lab serve commands and log `prompt_tokens`, TTFT and decode rate.
5. Does Seeed ship a JetPack 7.2 BSP for the reComputer J4012, so TensorRT Edge-LLM 0.12 can run? Check Seeed wiki/downloads; check the Edge-LLM Orin support matrix for JP 6.2.
6. What are the Gemini 4 Live session limits (audio-only vs audio+video duration, frames per second processed, tokens per frame and per second of audio), data retention, and the on-prem / Google Distributed Cloud option? Read ai.google.dev/gemini-api/docs/live and /pricing once that host is allowed.
7. What is `gemini-4-live`'s official price per hour of audio + 1 fps video, and is it GA or preview? Google's Live API examples name it; the price comes only from LiteLLM. Check ai.google.dev/gemini-api/docs/pricing#gemini-4-live and /docs/models. Also: what does `proactiveVideo` cost and how fast does it react?
8. Does the OpenAI Live API (`gpt-live-1.1`) accept image or video input? What are OpenAI's retention and ZDR terms for Realtime/Live? Read developers.openai.com/api/docs/guides/live-prompting and the data-controls page.
9. What are Benchling's numeric API rate limits, and does it offer event delivery other than webhooks (for example AWS EventBridge)? Read docs.benchling.com/docs/rate-limits and the events docs.
10. Which ATA iSpec 2200 / Spec 2000 chapters and S1000D issue do the target MRO systems (CAMP, Trax, AMOS) import and export? Do those systems have APIs to read task cards and write sign-offs? Ask the vendors; check ata.org publications.
11. What is Monado's licence today, and does it support a custom see-through display with external eye tracking (driver model, `XR_EXT_eye_gaze_interaction`)? Read monado.freedesktop.org and the gitlab repo.
12. Do Android XR Projected apps get Camera2/CameraX frames from the glasses through `createProjectedDeviceContext`, and at what resolution and rate? Read developer.android.com/develop/xr/jetpack-xr-sdk (projected) and test on the Samsung glasses (ships 2026-12-10, sibling).
13. When can Meta DAT apps that use experimental photo, audio and speech features be published, and can an enterprise distribute them without the Meta store? Watch the DAT CHANGELOG and developer terms.
14. In the older Orin Nano Super VLM table (SmolVLM 12.9, PaliGemma2 21.6), are the units frames/s or tokens/s? Check the NVIDIA Dec-2024 Orin Nano Super blog figure captions.
15. What are Unity's current OpenXR / Android XR package versions and licence fees for a small team? Check packages.unity.com and unity.com/pricing once reachable.

## Sources

1. https://github.com/Mentra-Community/MentraOS/blob/main/README.md
2. https://www.npmjs.com/package/@mentra/miniapp (v3.4.1 package: README.md, src/modules/camera.ts, src/modules/stream.ts)
3. https://www.npmjs.com/package/@mentra/sdk
4. https://github.com/Mentra-Community/MentraOS/blob/main/mobile/README.md
5. https://docs.mentraglass.com/app-devs/core-concepts/app-session/device-control (sibling)
6. https://docs.brilliant.xyz/frame/hardware (source: https://github.com/brilliantlabsAR/docs/blob/main/frame/hardware.md)
7. https://docs.brilliant.xyz/frame/frame-sdk-lua/ (source: brilliantlabsAR/docs frame/frame-sdk-lua.md)
8. https://docs.brilliant.xyz/frame/frame-sdk-bluetooth-specs/ (source: brilliantlabsAR/docs frame/frame-sdk-bluetooth-specs.md)
9. https://pypi.org/project/frame-sdk/
10. https://pypi.org/project/frame-ble/ and https://pypi.org/project/frame-msg/
11. https://github.com/brilliantlabsAR/noa-flutter
12. https://github.com/even-realities/EvenDemoApp
13. https://www.npmjs.com/package/@evenrealities/even_hub_sdk
14. https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (sibling)
15. https://idevice.com/even-realities-opens-the-g2-glasses-to-company-built-apps (sibling)
16. https://hub.evenrealities.com/docs/guides/display (sibling)
17. https://github.com/facebook/meta-wearables-dat-android (README.md, CHANGELOG.md, LICENSE)
18. https://github.com/facebook/meta-wearables-dat-ios/blob/main/CHANGELOG.md
19. https://wearables.developer.meta.com/docs/build-integration-android/ (sibling)
20. https://mixed-news.com/en/meta-dat-camera-720x1280-lower-resolution-higher-quality/ (sibling)
21. https://github.com/androidx/androidx/blob/androidx-main/xr/projected/projected/api/current.txt
22. https://github.com/android/xr-samples
23. https://android-developers.googleblog.com/2026/05/android-xr-sdk-developer-preview-4-updates.html (sibling)
24. https://android-developers.googleblog.com/2025/12/start-building-for-glasses-new-devices.html (sibling)
25. https://github.com/Snapchat/Spectacles-Sample
26. https://github.com/Snapchat/Spectacles-Sample/blob/main/AI%20Playground/README.md
27. https://developers.snap.com/spectacles/about-spectacles-features/apis/camera-module (sibling)
28. https://roadtovr.com/snap-specs-2026-ar-glasses-release-date-price (sibling)
29. https://github.com/Vuzix/ultralite-sdk-android
30. https://www.vuzix.com/products/m400-smart-glasses (sibling)
31. https://shop.realwear.com/products/realwear-arc-3 (sibling)
32. https://developer-docs.magicleap.cloud/docs/guides/openxr/experimental-extensions/XR_ML_pixel_sensor/ (sibling)
33. https://github.com/KhronosGroup/OpenXR-SDK (CHANGELOG.SDK.md, COPYING.adoc)
34. https://github.com/StereoKit/StereoKit
35. https://www.nuget.org/packages/StereoKit
36. https://github.com/godotengine/godot
37. https://github.com/GodotVR/godot_openxr_vendors
38. https://monado.freedesktop.org/ (not reachable this cycle)
39. https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI.py
40. https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI.ipynb
41. https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI_tools.ipynb
42. https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json (secondary; entries cite https://ai.google.dev/gemini-api/docs/pricing and https://developers.openai.com/api/docs/pricing)
43. https://github.com/openai/openai-openapi (openapi.yaml, master)
44. https://platform.claude.com/docs/en/about-claude/pricing
45. https://platform.claude.com/docs/en/build-with-claude/vision
46. https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
47. https://platform.claude.com/docs/en/models/overview
48. https://platform.claude.com/docs/en/managed-agents/self-hosted/quickstart
49. https://platform.claude.com/llms.txt
50. https://github.com/NVIDIA-AI-IOT/jetson-ai-lab/blob/main/src/data/benchmarks.json (renders on https://www.jetson-ai-lab.com)
51. https://github.com/NVIDIA-AI-IOT/jetson-ai-lab/tree/main/src/content/models (qwen3-5-4b.md, qwen3-5-0-8b.md, gemma4-e2b.md, gemma4-e4b.md, cosmos3-nano.md)
52. https://www.jetson-ai-lab.com/archive/benchmarks.html (source: jetson-ai-lab public/archive/benchmarks.html)
53. https://github.com/dusty-nv/jetson-containers
54. https://pypi.org/project/vllm/
55. https://github.com/ggml-org/llama.cpp (README.md, docs/multimodal.md)
56. https://github.com/NVIDIA/TensorRT-Edge-LLM (README.md, docs/source/user_guide/getting_started/support-matrix.md)
57. https://pypi.org/project/tensorrt-edgellm/
58. https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases.rst
59. https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst
60. https://github.com/ros2/rmw_zenoh
61. https://github.com/eclipse-zenoh/zenoh and https://crates.io/crates/zenoh
62. https://pypi.org/project/paho-mqtt/
63. https://pypi.org/project/nats-py/
64. https://pypi.org/project/livekit/ and https://pypi.org/project/livekit-agents/
65. https://pypi.org/project/pipecat-ai/
66. https://pypi.org/project/benchling-sdk/ (wheel 1.25.0: benchling.py, helpers/response_helpers.py, models/webhooks/v0)
67. https://github.com/elabftw/elabftw
68. https://github.com/senaite/senaite.core
69. https://github.com/kibook/s1kd-tools (README.md, TUTORIAL.md)
70. https://www.biorxiv.org/content/10.1101/2025.10.16.679418v1.full (sibling)
71. https://github.com/google-gemini/gemini-live-api-examples (README.md)
72. https://pypi.org/project/llama-cpp-python/
73. https://pypi.org/project/google-genai/ , https://pypi.org/project/openai/ , https://pypi.org/project/anthropic/
74. https://pypi.org/project/ultralytics/
