# Software platforms and stacks for the proactive assistant on glasses

- **Topic:** glasses OSes/SDKs (what a third party gets from camera, mic, display, compute), XR runtimes and engines, streaming multimodal AI APIs, on-prem VLM serving on Jetson, sensor-graph buses, ELN/LIMS and MRO integration points, licences, and a recommended LoFi and HiFi software stack
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** The shared WebSearch budget was used up before this note started, and WebFetch/curl could not reach most vendor hosts (ai.google.dev, docs.benchling.com, developer.nvidia.com, huggingface.co, dl.google.com, gitlab.freedesktop.org, packages.unity.com were refused by the session proxy). Values were therefore read from primary files that were reachable: vendor GitHub repositories (raw files), package registries (PyPI, npm, NuGet, crates.io, including package contents), and platform.claude.com. Gemini and OpenAI prices come only from the community LiteLLM price table, which cites the vendor pricing pages; they are tagged `UNVERIFIED`. Rows marked "(sibling)" reuse values, URLs and tags from `research/cots-display-glasses.md` and `research/enterprise-ar-headsets.md`, which were also seen 2026-12-04 through search extracts. `ASSUMED` marks my own assumptions; "derived" marks arithmetic on cited numbers. All values seen 2026-12-04. `[n]` refers to the Sources list.
- **Verification (verifier A, 2026-12-04):** the records `mentra-miniapp-sdk` through `alibaba-qwen3-5-0-8b-jetson` in `data/software-platforms.yaml` were re-read against their primary pages (npm tarball and registry, PyPI JSON, docs.brilliant.xyz, raw GitHub files, platform.claude.com, Hugging Face model cards, the Jetson AI Lab repo). Corrected: Snap sample licence (MIT, not all proprietary), Vuzix SDK licence (proprietary agreement, was "not retrieved"). Upgraded: Meta DAT 720x1280 / 30 fps (CHANGELOG), Qwen3.5-0.8B licence. Still `UNVERIFIED`: Gemini prices (ai.google.dev docs redirect to aistudio.google.com, refused), OpenAI prices (developers.openai.com refused); Monado licence still `ASSUMED` (host refused). docs.mentra.glass redirects to docs.mentraglass.com, also refused.

## Summary

No glasses SDK under $1k gives full-rate raw camera, mic and display to a Linux edge box without a phone app in between. Closest: Brilliant Frame (Python BLE host on Linux; JPEG stills ≤ 720x720) and MentraOS miniapps (Apache-2.0; streams go straight to your own WHIP/RTMP/SRT ingest; Mentra's managed SRT relay adds 10–20 s). Meta DAT 1.1 (2026-11-20) streams ≤ 720x1280 at 30 fps, but photo, audio and speech are experimental and cannot ship. Cloud: Gemini 4 Live (16 kHz audio, JPEG ≤ 1 fps), OpenAI gpt-realtime-2.1 and gpt-live-1.1, Claude (images only; a 1 MP frame is 1,296 tokens, so Haiku 5.5 at 1 fps costs $0.47/h). On-prem: Qwen3.5-4B and Gemma 4 E2B/E4B support Orin NX 16 but have no benchmark there; decode is 28–51 tok/s on AGX Orin and 10–21 on Orin Nano 8 GB (site label; Super mode not stated). Recommendation: deterministic procedure engine plus local VLM checks; cloud optional.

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
| **Meta Wearables DAT 1.1.0** (Android and iOS, 2026-11-20; 1.0.0 was 2026-09-24) | Stream 720x1280, 504x896 or 360x640 at 2/7/15/24/30 fps, HEVC or decoded. 720x1280, 504x896, the five frame rates and compressed-HEVC streaming confirmed in the DAT CHANGELOGs [17][18] by verifier A (2026-12-04; were sibling); 360x640 still sibling. `[Experimental]` photo capture with transfer progress | `[Experimental]` camera audio stream; on-device speech transcription | Display module (flexbox UI, buttons) for Ray-Ban Display | Phone app. Glasses report thermal, battery, don and hinge state | BT Classic + Wi-Fi (sibling); Maven Central `com.meta.wearable` | Proprietary Meta Wearables Developer Terms | Experimental features: "apps using them cannot be published yet". Analytics and crash reporting are on unless the app opts out. New stream errors in 1.1: `HINGE_CLOSED`, `THERMAL_HOT`, `BATTERY_LOW`, `PEAK_POWER_LIMIT` | [17][18][19][20] |
| **Android XR, Jetpack XR Projected** (`androidx.xr.projected`) | Glasses camera reached through a projected-device `Context` (`createProjectedDeviceContext`, API 34+); input action `TOGGLE_APP_CAMERA`. Frame API itself not checked | via projected device audio | `ProjectedDisplayController` presentation modes `AUDIO_ON` / `VISUALS_ON`; capability `CAPABILITY_VISUAL_UI` | App runs on the phone and projects to the glasses | Phone ↔ glasses | AndroidX Apache-2.0; samples Apache-2.0 | 27 API elements are `@ExperimentalProjectedApi`. Display glasses are dev-only through the Developer Catalyst program (sibling) | [21][22][23][24] |
| **Snap Spectacles / Specs** (Lens Studio ≥ 5.15 for AI samples) | Camera Module up to 30 fps; stills 3200x2400 (sibling) | Mic frames → Base64 PCM16 for the realtime APIs | Binocular OST, Lens UI | Lens (TypeScript) runs on glasses (Snap OS). SnapML on-device models | Remote Service Gateway (RSG) relays **OpenAI Realtime** and **Gemini Live** over WebSocket with audio + camera. Snap Cloud (Supabase). Spectacles Mobile Kit (BLE to a phone app) | Sample projects MIT; Lens Studio and Specs platform under the Specs Developer Terms and Lens Studio License Agreement (repo `LICENSE.md`, read by verifier A 2026-12-04; was "Proprietary" for all) | Needs an RSG token from Snap. Camera + internet needs a user prompt (experimental Lenses, sibling). Specs $2,195 (sibling) | [25][26][27][28] |
| **Vuzix Ultralite SDK** (Z100) | none | none | Notifications, text, images | Android 12+ app; **requires the Vuzix Connect app** | BLE | Proprietary: Vuzix Software Development Kit License and Confidentiality Agreement (repo `LICENSE.md`, read by verifier A 2026-12-04; was "not retrieved") | Phone-bound | [29] |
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
| Meta DAT stream | max 30 fps; floor 15 fps on bandwidth fallback; latency not published | fps | 30 fps max confirmed in the Android CHANGELOG 0.2.0 ("30, 24, 15, 7 and 2 fps") by verifier A; 15 fps floor still (sibling) | [17][19][20] |
| Gemini Live input limit (Gemini 4 Live) | images/video as JPEG at ≤ 1 fps; audio 16-bit PCM, 16 kHz | fps, kHz | — | [71] |
| Gemini Live reference sample | 1 frame/s, JPEG ≤ 1024 px long edge; audio in 16 kHz PCM, out 24 kHz, 1,024-sample chunks | fps, kHz | — | [39] |
| Gemini Live context compression in sample | trigger 25,600 → target 12,800 | tokens | — | [39] |
| OpenAI Realtime (Snap sample) | 24 kHz in and out | kHz | — | [26] |
| OpenAI Live API sessions | connected calls ≤ 2 h; ringing ≤ 3 min; ephemeral client secret 10–7,200 s (default 600) | s | — | [43] |
| Claude image limits | ≤ 8000x8000 px; ≤ 10 MB base64 per image; ≤ 600 images per request; 128 MB request | — | — | [45] |
| Claude image tokens | ⌈w/28⌉ x ⌈h/28⌉; cap 4,784 tokens / 2,576 px long edge (Claude 4.7+), 1,568 on older models | tokens | — | [45] |
| LabOS lab copilot (reference system) | 4 fps video to an on-prem VLM; feedback about 5–10 s | fps, s | `UNVERIFIED` (sibling; citation confirmed on Crossref: "LabOS: The AI-XR Co-Scientist That Sees and Works With Humans", Cong et al., bioRxiv, posted 2025-10-19; the figures are not in the abstract and the full text host www.biorxiv.org is refused by the proxy) | [70] |

### F3. XR runtimes, engines and toolkits (for custom HiFi hardware)

| Item | Version / date | What it gives | Platforms | Licence | Src |
|---|---|---|---|---|---|
| Khronos OpenXR SDK (loader, headers) | 1.1.65, 2026-10-16 | Standard API between app and runtime | Windows, Linux, Android | Several licences, declared per file | [33] |
| Monado (open-source OpenXR runtime) | not checked (host unreachable: monado.freedesktop.org and gitlab.freedesktop.org refused by the proxy again on 2026-12-04, no GitHub mirror found) | Runtime and driver framework for custom headsets on Linux/Android | Linux, Android | BSL-1.0 `ASSUMED` | [38] |
| StereoKit | 0.4.0-preview.3902 (NuGet) | C# mixed-reality library on OpenXR; runtime asset loading | Quest, Android XR, WMR, SteamVR, Varjo, **Monado**; binaries for Linux x64/ARM64 and Android | MIT | [34][35] |
| Godot + `godot_openxr_vendors` | current master | Engine + vendor OpenXR extensions | Android XR, Meta, Pico, any OpenXR runtime | MIT (some vendor parts licensed separately) | [36][37] |
| Unity XR (OpenXR, Android XR) | **not verified this cycle** (registry blocked) | — | — | Unity terms (proprietary) | — |
| Android XR (Jetpack XR, Unity, Godot, Unreal, OpenXR) | DP4 2026-05 (sibling) | Headset + glasses; Glimmer UI for display glasses | Android XR devices | Apache-2.0 (Jetpack) | [23][24] |
| Snap Lens Studio | ≥ 5.15 | Lens authoring, SnapML, RSG | Spectacles / Specs only | Proprietary (Lens Studio License Agreement; the sample projects are MIT) | [25][26] |

### F4. Cloud streaming multimodal APIs

| API | Model IDs seen | Inputs → outputs | Price (USD per 1M tokens unless noted) | Retention, residency, on-prem | Src |
|---|---|---|---|---|---|
| **Gemini Live API** | `gemini-4-live` and `gemini-4-live-translate` (Google Live API examples). `gemini-3.8-live`, `gemini-3.8-live-extended-thinking`, `gemini-3.1-flash-live-preview` (Google cookbook). LiteLLM names `gemini-4-live` as the successor to 3.8 (`UNVERIFIED`) | Text, 16 kHz PCM audio, JPEG frames ≤ 1 fps → audio (24 kHz) + transcripts. Gemini 4 Live: `thinking_level` MINIMAL (default) to HIGH; proactive audio always on; optional `proactiveVideo` lets it speak unprompted on camera frames. Tools: Google Search, code execution, function calling; non-blocking async tools by default on 3.8. Session resumption; context-window compression | `UNVERIFIED`, same for 3.8 Live and 4 Live: text in 0.75; audio in 3.00; image in 1.00; text out 4.50; audio out 12.00; max input 131,072 tokens. 3.8 Live also lists video at $0.12 per hour. Verifier A (2026-12-04): LiteLLM re-read and matches, but Google's page could not be read: every ai.google.dev/gemini-api/docs/* URL now 301-redirects to aistudio.google.com, which the proxy refuses. A search extract of that pricing page (not read directly) shows 3.8 Live output $4.50 text / $12.00 audio and audio billed at 25 tokens/s | Retention, free-tier data use and on-prem (Google Distributed Cloud) **not verified this cycle**. Vertex `gemini-live-2.5-flash-native-audio` deprecation 2026-12-13 (`UNVERIFIED`) shows how fast models are replaced | [39][40][41][42][71] |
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

**F6b. Measured decode throughput, single stream (c1, tokens/s).** "AGX Orin" is the benchmark JSON key `orin`, labelled "AGX Orin, 64 GB" in the site code (`src/lib/benchmarks.ts` [75]; was `ASSUMED`, now confirmed). "Nano S" is `orin-nano`, labelled "Orin Nano, 8 GB" there; the label does not say Super (MAXN SUPER) mode, so read "Nano S" as Orin Nano 8 GB, power mode not stated (verifier B 2026-12-04; was "Orin Nano Super 8 GB"). **No Orin NX 16 rows exist.** MTP = multi-token-prediction speculative decoding. Plain columns are the site's "Throughput" benchmark (2K input, 128 output tokens); MTP columns are its "SPEED-Bench" (writing and summarization, up to 256 output tokens) [75], so the two are not the same workload.

| Model (released) | Type | Precision on page | AGX Orin vLLM | AGX Orin vLLM + MTP | AGX Orin llama.cpp | Nano S llama.cpp (+MTP) | Orin NX 16 listed? | Licence (per page) | Src |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-0.8B (2026-02-28) | VLM (text, image, video) | — | 83.5 (c8: 327) | 83.5 | — | — | yes | Apache-2.0 (confirmed on Qwen's model card [85]) | [50][51][85] |
| Qwen3.5-4B (2026-02-27) | VLM, 256k context | NVFP4 / W4A16, 2.5 GB | 27.9 (c8: 92.1) | 47.5 | — | 10.2 (21.6) | yes | Apache-2.0 | [50][51] |
| Qwen3.5-9B (2026-02-27) | VLM | — | 16.8 | 30.1 | — | 3.5 | not checked | — | [50] |
| Gemma 4 E2B (2026-04-02) | text, image, video, audio in | W4A16 QAT / Q4_0 GGUF, 5.0 GB | 51.0 (c8: 163) | 134 | 38.3 | 21.3 (43.4) | yes | Apache-2.0 (confirmed on Google's model card [76]) | [50][51][76] |
| Gemma 4 E4B (2026-04-02) | text, image, video, audio in; 128k | W4A16 QAT / Q4_0, 5.3 GB | 28.6 (c8: 92.0) | 81.3 | 21.9 | 9.5 (25.7) | yes | Apache-2.0 (confirmed on Google's model card [76]) | [50][51][76] |
| Gemma 4 12B | multimodal | — | 13.2 | 32.8 | 11.0 | — | not checked | — | [50] |
| Gemma 4 26B-A4B (MoE) | multimodal | — | 25.7 | 52.1 | 18.1 | — | not checked | — | [50] |
| Qwen3.6-35B-A3B (2026-04-25) | — | — | 25.2 | 46.4 | — | — | not checked | — | [50] |
| Cosmos3-Edge (2026-07-18) | NVIDIA VLM | — | 38.9 | — | — | — | not checked | — | [50] |
| Cosmos3-Nano 16B (2026-05-30) | reasoning VLM | NVFP4 (page minimum: Thor) | 9.6 | — | — | — | no | NVIDIA Open Model License | [50][51] |

**F6c. Older VLM table on Orin Nano Super** (MLC/HF Transformers era, Dec 2024), in **tokens/s**: VILA1.5-3B 1.06, LLaVA-1.6-7B 0.57, Qwen2-VL-2B 4.4, InternVL2.5-4B 5.1, PaliGemma2-3B 21.6, SmolVLM-2B 12.9 [52][77]. NVIDIA's launch blog captions the same table "Table 3. Benchmark performance in tokens\sec for popular VLMs" (VILA and LLaVA INT4 with MLC; the rest FP4 with Hugging Face Transformers) [77]. Was "the page text gives no unit" (the archive page omits the caption; its "end-to-end pipeline ... continuous streaming" sentence belongs to the AGX Orin section). **Image-prefill latency (time to first token with an image) is not published for any Jetson + VLM pair.**

Owned unit: the J4012 is the "Classic" variant. Its record says Super mode is not supported (`seeed-recomputer-j4012` in `data/sensing-compute-power.yaml`). Orin NX 16 should therefore land between the Nano S and AGX Orin rows above (`ASSUMED`; measure).

### F7. Sensor graph and message buses

| Item | Version / dates | Key facts | Licence | Src |
|---|---|---|---|---|
| ROS 2 Jazzy Jalisco | 2024-05-23 to May 2029 | Ubuntu 24.04 Noble Tier 1 (amd64 and arm64); this matches JetPack 7, which NVIDIA says is "built on Linux Kernel 6.8 and Ubuntu 24.04 LTS" with "full support for the NVIDIA Jetson Orin and Thor" [78] (was `ASSUMED`); rmw_fastrtps and rmw_cyclonedds Tier 1 | Apache-2.0 (rclcpp and rcl `jazzy` LICENSE files [79]; was `ASSUMED`) | [58][59][78][79] |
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
| **Benchling** | REST base `/api/v2`. Python SDK `benchling-sdk` 1.25.0 (1.26.0a3 on 2026-11-04). Auth: API key, bearer token, OAuth2 client credentials (Benchling Apps). Rate-limit headers `X-Rate-Limit-Limit/-Remaining/-Reset` (legacy `X-RateLimit-*`). **V2 default request limits** (docs, was "numeric limits not in SDK"): 60 requests / 30 s per tenant for all user API keys (2/s), 300 / 30 s per app key (10/s), 1000 / 30 s per tenant for all apps; `429` on excess, not queued; a dynamic throughput limit "generally allows" tens of thousands of created/updated objects an hour; pageSize ≤ 100; most `:bulk-create` ≤ 1000 entities; payload ≤ 100 MB [80]. Benchling now files V2 under "Legacy APIs" and recommends the **V3 API** (`/api/v3`, stable tier with 90-day breaking-change notice) for new work; V3 limits are per-user/per-app plus tenant budgets with `Retry-After`, numbers not published [81][82]. Services include notebook entries, plates, containers, locations, assay runs/results, workflow tasks, lab automation, instrument query, events, audit | Webhooks v0: `EntryCreated`, `EntryUpdatedFields`, `EntryUpdatedReviewRecord`, `WorkflowTaskCreated / UpdatedStatus / UpdatedFields / UpdatedAssignee`, `AssayRunCreated`, `EntityRegistered`, `Request*`, `AutomationFileTransform*`, `Canvas*` (App UI), `App*` (all listed in the docs' v2 webhook index [83]). Events are also delivered through **AWS EventBridge** (hydrated payloads, 256 KB max) [84] | SDK Apache-2.0; Benchling is SaaS | [66][80][81][82][83][84] |
| eLabFTW | Public REST API v2; `elabapi-python` client | not checked | **AGPL-3.0**; self-hosted with Docker, ≥ 512 MB RAM (1 GB recommended); trusted and blockchain timestamping | [67] |
| SENAITE LIMS | Plone-based LIMS (API not checked) | — | GPL-2.0 (setup.py: "version 2", `license="GPLv2"`) | [68] |

### F9. MRO and technical-data integration points

| Item | Facts found | Tag | Src |
|---|---|---|---|
| S1000D | Open-source s1kd-tools target Issue 7 and support 6, 5.0 and 4.x. Data-module codes carry info codes: 400 fault isolation, 500 disconnect/remove, 520 remove procedure, 600 repair, 700 assemble/install, 720 install procedure (520 and 720 as example DMCs in the s1kd-tools tutorial). A **procedural** schema lists steps (`proceduralStep`). s1kd-tools itself is GPL-3.0 (COPYING) | Issue 7 status `UNVERIFIED` (tool README, not the S1000D body; s1000d.org and s-series.org refused by the proxy; a search extract of s-series.org/s1000d says the latest released issue is Issue 6, undated, so it may be stale) | [69] |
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
| Record | Benchling API (entries, results, workflow tasks) or eLabFTW self-hosted | SDK Apache-2.0 / AGPL | Writes steps, timestamps and photos into the ELN | Benchling V2 limits 2 req/s per tenant for user keys, 10 req/s per app key [80] (use an App, batch writes); V2 is now "legacy", V3 recommended [81] |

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
- ROS 2 Jazzy (to May 2029) is the safe LTS. Kilted reached EOL in November 2026 (the docs print "November 31, 2026") [58]. Humble (JetPack 6 / Ubuntu 22.04) ends May 2027.
- Claude, Gemini and OpenAI offer no on-prem model. Claude's self-hosted Managed Agents server still calls the Claude API [48]. A HiFi "fully on-prem" mode must not depend on any of them.
- Use Magic Leap 2 (Pixel Sensor API, OpenXR) only as a data-collection and benchmark rig; support ends 2027-12-31 (sibling) [32].

## Open questions

1. What is the end-to-end time from tap to JPEG on the host for Brilliant Frame at 720x720 and each quality level, on the J4012 (BlueZ) versus a phone? Measure with `frame-msg` and timestamps; record the negotiated MTU (`frame.bluetooth.max_length()`).
2. What is Mentra Live `takePhoto` latency for `transferMethod` direct versus ble and `mode:"text"`? Can the photo path run with no Mentra cloud (local upload URL)? Read `sdk/docs/` in the MentraOS repo and measure.
3. What glass-to-host latency does Mentra `startUnmanaged` WHIP give into a local WHIP server (for example MediaMTX) at 1280x720 / 15 fps? Measure with an LED-flash rig.
4. What decode tok/s and image time-to-first-token do Gemma 4 E2B/E4B and Qwen3.5-4B/0.8B reach on the owned J4012 (Orin NX 16, no Super mode) with vLLM W4A16 and llama.cpp Q4_0, with one 1 MP image? Run the Jetson AI Lab serve commands and log `prompt_tokens`, TTFT and decode rate.
5. Does Seeed ship a JetPack 7.2 BSP for the reComputer J4012, so TensorRT Edge-LLM 0.12 can run? Check Seeed wiki/downloads; check the Edge-LLM Orin support matrix for JP 6.2.
6. What are the Gemini 4 Live session limits (audio-only vs audio+video duration, frames per second processed, tokens per frame and per second of audio), data retention, and the on-prem / Google Distributed Cloud option? Read ai.google.dev/gemini-api/docs/live and /pricing once that host is allowed. Still open (verifier A, 2026-12-04): ai.google.dev is now allowed but its /gemini-api/docs/* pages 301-redirect to aistudio.google.com (for example /docs/pricing → aistudio.google.com/docs/pricing, /docs/live-guide → aistudio.google.com/docs/live-api/capabilities), which the proxy refuses; allowing `aistudio.google.com` would verify the Gemini Live limits and prices.
7. What is `gemini-4-live`'s official price per hour of audio + 1 fps video, and is it GA or preview? Google's Live API examples name it; the price comes only from LiteLLM. Check ai.google.dev/gemini-api/docs/pricing#gemini-4-live and /docs/models. Also: what does `proactiveVideo` cost and how fast does it react?
8. Does the OpenAI Live API (`gpt-live-1.1`) accept image or video input? What are OpenAI's retention and ZDR terms for Realtime/Live? Read developers.openai.com/api/docs/guides/live-prompting and the data-controls page.
9. ~~What are Benchling's numeric API rate limits, and does it offer event delivery other than webhooks?~~ Answered by verifier B (2026-12-04): V2 defaults 60 req / 30 s per tenant for user keys, 300 / 30 s per app key, 1000 / 30 s per tenant for all apps [80]; events also via AWS EventBridge [84]. Still open: V3 numeric budgets (not published [82]) and whether the program should build on V3 rather than the V2 SDK.
10. Which ATA iSpec 2200 / Spec 2000 chapters and S1000D issue do the target MRO systems (CAMP, Trax, AMOS) import and export? Do those systems have APIs to read task cards and write sign-offs? Ask the vendors; check ata.org publications.
11. What is Monado's licence today, and does it support a custom see-through display with external eye tracking (driver model, `XR_EXT_eye_gaze_interaction`)? Read monado.freedesktop.org and the gitlab repo.
12. Do Android XR Projected apps get Camera2/CameraX frames from the glasses through `createProjectedDeviceContext`, and at what resolution and rate? Read developer.android.com/develop/xr/jetpack-xr-sdk (projected) and test on the Samsung glasses (ships 2026-12-10, sibling).
13. When can Meta DAT apps that use experimental photo, audio and speech features be published, and can an enterprise distribute them without the Meta store? Watch the DAT CHANGELOG and developer terms.
14. ~~In the older Orin Nano Super VLM table (SmolVLM 12.9, PaliGemma2 21.6), are the units frames/s or tokens/s?~~ Answered by verifier B (2026-12-04): tokens/s, per Table 3 of the NVIDIA blog [77].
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
70. https://www.biorxiv.org/content/10.1101/2025.10.16.679418v1.full (sibling; metadata checked at https://api.crossref.org/works/10.1101/2025.10.16.679418 by verifier B; full text host refused)
71. https://github.com/google-gemini/gemini-live-api-examples (README.md)
72. https://pypi.org/project/llama-cpp-python/
73. https://pypi.org/project/google-genai/ , https://pypi.org/project/openai/ , https://pypi.org/project/anthropic/
74. https://pypi.org/project/ultralytics/
75. https://github.com/NVIDIA-AI-IOT/jetson-ai-lab/blob/main/src/lib/benchmarks.ts (device labels: thor = AGX Thor 128 GB, orin = AGX Orin 64 GB, orin-nano = Orin Nano 8 GB; Throughput = 2K input / 128 output tokens; SPEED-Bench up to 256 output tokens) (verifier B, read 2026-12-04)
76. https://huggingface.co/google/gemma-4-E4B-it and https://huggingface.co/google/gemma-4-E2B-it (Google model cards: license apache-2.0, license_link https://ai.google.dev/gemma/docs/gemma_4_license; that link redirects to gemma.ai, refused by the proxy) (verifier B, read 2026-12-04)
77. https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/ (Table 3, "Benchmark performance in tokens\sec for popular VLMs") (verifier B, read 2026-12-04)
78. https://developer.nvidia.com/embedded/jetpack (JetPack 7 overview) (verifier B, read 2026-12-04)
79. https://github.com/ros2/rclcpp/blob/jazzy/LICENSE and https://github.com/ros2/rcl/blob/jazzy/LICENSE (Apache License 2.0) (verifier B, read 2026-12-04)
80. https://docs.benchling.com/docs/rate-limiting ("V2 Limits": data limits, request and throughput rate limits) (verifier B, read 2026-12-04)
81. https://docs.benchling.com/docs/v3-api-overview (V3 base path /api/v3, stable/beta tiers) (verifier B, read 2026-12-04)
82. https://docs.benchling.com/docs/v3-rate-limits (V3 budgets, Retry-After) (verifier B, read 2026-12-04)
83. https://docs.benchling.com/docs/api/v2-webhooks/llms.txt (v2 webhook index) (verifier B, read 2026-12-04)
84. https://docs.benchling.com/docs/events-reference (webhooks vs AWS EventBridge delivery) (verifier B, read 2026-12-04)
85. https://huggingface.co/Qwen/Qwen3.5-0.8B (model card: license apache-2.0; LICENSE file Apache 2.0) (verifier A, read 2026-12-04)

## Verification log (2026-12-04)

Two verifiers (A: records `mentra-miniapp-sdk` to `alibaba-qwen3-5-0-8b-jetson` and the F1–F4 note rows; B: the rest) reported 70 checks. An auditor then re-opened a sample of their sources. The auditor used no web searches: everything was read with curl on allowed hosts.

**Counts by outcome (70 checks):** confirmed 51, corrected 9, unreachable 8, not_found 2.

- Corrected (9): Snap sample licence (MIT samples; platform under Specs Developer Terms / Lens Studio License Agreement); Vuzix Ultralite SDK licence (Vuzix SDK License and Confidentiality Agreement); s1kd-tools licence (GPL-3.0); Benchling `rate_limit_per_s` (null → 10, i.e. 300 requests / 30 s per app key); the unit of the Orin Nano VLM table (tokens/s); F6b device labels (`orin` = AGX Orin 64 GB, `orin-nano` = Orin Nano 8 GB with power mode not stated); F6c and open question 14; F8 Benchling, F10 Record row and open question 9; the F1–F4 / F6b / Q6 note rows aligned with the records.
- Unreachable (8): Mentra camera FOV (`CONFLICT` kept); Monado licence (`ASSUMED` kept); Gemini 3.8 Live prices and max input tokens (record and F4 row); OpenAI realtime/live prices; S1000D current issue; F9 S1000D row; LabOS 4 fps / 5–10 s figures.
- Not found (2): the two recommended-stack records (own design choices, `ASSUMED`), and the F3 Unity / Android XR DP4, F9 ATA iSpec 2200 / Spec 2000 and CAMP / Trax / AMOS rows (no allowed host carries them).

**Audit sample: 31 confirmed or corrected checks re-opened, 31 upheld.** No design, requirement or `assistant/sim/model.yaml` cites `software-platforms.yaml` yet (grep, 2026-12-04), so the sample favoured values the stacks and other notes lean on (prices, licences, rate limits, Jetson throughput) and every correction.

| Check | Source re-read by the auditor | Result |
|---|---|---|
| `mentra-miniapp-sdk` version / date / licence | registry.npmjs.org/@mentra/miniapp: latest 3.4.1, 2026-12-02T20:14:58Z, Apache-2.0 | upheld |
| `mentra-miniapp-sdk` SRT 10–20 s, WHIP sub-second, 60 s photo timeout, 576x288 example, presets 82/102/118 | miniapp-3.4.1.tgz: `src/modules/stream.ts` ("~10-20s latency via LL-HLS", "sub-second WebRTC"), `src/modules/camera.ts` ("default 60s"), README | upheld |
| `brilliant-labs-frame-sdk` BLE MTU 27–251, payload MTU − 4 | docs.brilliant.xyz/frame/frame-sdk-bluetooth-specs/ (both anchors exist; hardware `#camera`, `#microphone`, `#display` anchors exist too) | upheld |
| `meta-wearables-dat-1-1` 1.1.0 / 2026-11-20 | Android CHANGELOG.md `[1.1.0] - 2026-11-20` | upheld |
| `meta-wearables-dat-1-1.stream_res_max_px` 720x1280 | Android CHANGELOG 0.5.0: "High resolution (720x1280) video can be requested"; iOS CHANGELOG has the same line and Medium 504x896. "Max" reads the High tier as the top one; no larger stream size appears in either CHANGELOG | upheld |
| `meta-wearables-dat-1-1.camera_fps` 30 | Android CHANGELOG 0.2.0: "Valid values include 30, 24, 15, 7 and 2 fps" | upheld |
| `snap-lens-studio-remote-service-gateway.licence` (corrected) | Spectacles-Sample LICENSE.md: "The sample projects in this repository are made available under the MIT License"; Specs Developer Terms and Lens Studio License Agreement reproduced below | upheld |
| `vuzix-ultralite-sdk-android.licence` (corrected) | ultralite-sdk-android LICENSE.md: "distributed under the VUZIX® SOFTWARE DEVELOPMENT KIT LICENSE AND CONFIDENTIALITY AGREEMENT" | upheld |
| `khronos-openxr-sdk` 1.1.65 / 2026-10-16 | CHANGELOG.SDK.md top entry "OpenXR SDK 1.1.65 (2026-10-16)" | upheld |
| Gemini Live cookbook values (1 fps, 1024 px, 25,600 tokens) and line anchors | Get_started_LiveAPI.py: L99 `trigger_tokens=25600`, L223 `img.thumbnail([1024, 1024])`, L244 `asyncio.sleep(1.0)`, MODEL "gemini-3.8-live" | upheld |
| F2 Gemini 4 Live input limits | gemini-live-api-examples README: audio 16-bit PCM 16 kHz in, 24 kHz out; "JPEG <= 1FPS" | upheld |
| `openai-gpt-realtime-2-1.client_secret_ttl_s_default` 600; `openai-gpt-live-1-1.call_max_h` 2 | openai-openapi master openapi.yaml: "between 10 and 7200 ... default to 600 seconds"; create-live "connected calls to 2 hours" | upheld |
| `anthropic-claude-haiku-5-5` prices and `image_tokens_1000x1000` | pricing.md Model pricing rows ($0.10 / $0.50 up to 100k; $0.50 / $2.50 over); vision.md table 1000x1000 = 1,296 | upheld; src anchor fixed (see below) |
| `anthropic-claude-sonnet-5-5` 2 / 10, 1M context | pricing.md; models/overview.md | upheld |
| `anthropic-claude-opus-5-5` 4 / 20, 1M, 128K output, fast mode 8 / 40 | pricing.md `#model-pricing` and `#fast-mode-pricing`; models/overview.md | upheld |
| `stat-claude-vision-cost-per-hour` 0.47 / 0.13 / 0.97 / 9.33 / 18.66 | vision.md tokens (1,296; 361 by formula; 2,691 high-res tier, Claude 4.7+) × 3,600 × pricing.md base input; recomputed 0.4666, 0.1300, 0.9688, 9.331, 18.662 | upheld (tag `ASSUMED` for the usage assumption is right) |
| `alibaba-qwen3-5-0-8b-jetson` 83.5 / 327 / 110 | jetson-ai-lab `src/data/benchmarks.json` (orin vLLM throughput c1 83.5, c8 327; thor c1 110); `src/lib/benchmarks.ts` (orin = AGX Orin 64 GB) | upheld |
| `alibaba-qwen3-5-0-8b-jetson.licence` (tag dropped) | huggingface.co/api/models/Qwen/Qwen3.5-0.8B: license apache-2.0; LICENSE is Apache 2.0 | upheld |
| `google-gemma-4-e4b-jetson` tok/s 9.5 / 25.7 / 28.6 / 81.3 / 21.9 / 42.7, 5.3 GB, 8 GB RAM | benchmarks.json `gemma4-e4b`; `src/content/models/gemma4-e4b.md` (`model_size: "5.3GB"`, `memory_requirements: "8GB RAM"`) | upheld |
| `google-gemma-4-e4b-jetson.licence` (tag dropped) | huggingface.co/api/models/google/gemma-4-E4B-it and google/gemma-4-E4B: license apache-2.0 | upheld |
| `jetson-ai-lab-vlm-archive-orin-nano` unit tokens/s (corrected) and all five values | developer.nvidia.com blog: "Table 3. Benchmark performance in tokens\sec for popular VLMs": SmolVLM 2B 12.9, PaliGemma2 3B 21.6, Qwen2 VL 2B 4.4, InternVL2.5 4B 5.1, VILA 1.5 3B 1.06 (Super column) | upheld |
| F6c and open question 14 (corrected) | same blog table | upheld |
| `vllm-vllm` 0.34.0 / 2026-11-16 / Apache-2.0 | pypi.org/pypi/vllm/json | upheld |
| `nvidia-tensorrt-edge-llm` 0.12.0 / 2026-11-14; Orin needs JetPack 7.2 / CUDA 13.2 | pypi.org/pypi/tensorrt-edgellm/json; support-matrix.md row "Jetson Orin, Official, JetPack 7.2, 13.2, ... FP16, INT8, and INT4 models; FP8 KV cache" | upheld |
| `ros2-jazzy-jalisco`, `ros2-lyrical-luth` dates and EOL | Releases.rst (Jazzy May 23, 2024 to May 2029; Lyrical May 22, 2026 to May 2031; Kilted EOL "November 31, 2026") | upheld |
| F7 Jazzy row: Ubuntu 24.04 = JetPack 7 | developer.nvidia.com/embedded/jetpack: "Built on Linux Kernel 6.8 and Ubuntu 24.04 LTS"; "full support for the NVIDIA Jetson Orin and Thor platform" | upheld |
| `benchling-api-v2.rate_limit_per_s` 10 (corrected) | docs.benchling.com/docs/rate-limiting.md ("V2 Limits"): 60 / 30 s per tenant for all user keys, 300 / 30 s per app key, 1000 / 30 s per tenant for all apps; 429 not queued; pageSize max 100; bulk-create mostly 1000; payload 100 MB | upheld |
| F8 Benchling row, F10 Record row, open question 9 (corrected) | V2 Limits page is listed under "Legacy APIs" in docs/api-guides/legacy-ap-is/llms.txt; v3-api-overview.md "Use V3 for new development", 90-day breaking-change window; v3-rate-limits.md budgets and `Retry-After`, no numbers; events-reference.md EventBridge 256 KB maximum | upheld |
| `s1000d-issue-7` info codes 520 / 720 | s1kd-tools TUTORIAL.md: BIKE-DA0-20-00-00A-520A-A "Rear wheel - Remove procedure"; BIKE-A-DA1-10-00-00B-720A-D "Installation procedures for brake pads" | upheld |
| `kibook-s1kd-tools.licence` GPL-3.0 (corrected) | s1kd-tools COPYING: "GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007" | upheld |

The auditor also re-checked two of the "unreachable" reasons: `https://ai.google.dev/gemini-api/docs/pricing` answers 301 → `https://aistudio.google.com/docs/pricing` (refused), and `https://docs.mentra.glass/` answers 301 → `https://docs.mentraglass.com/`. Both hold.

**Auditor fixes:**
1. `anthropic-claude-haiku-5-5.image_tokens_1000x1000` src anchor `vision#evaluate-image-size` does not exist on the current vision page; changed to `vision#resolution-and-token-cost`, the heading that carries the 1000x1000 = 1,296 row. The value is unchanged.
2. Implications (HiFi): "Kilted reaches EOL this month" was wrong on 2026-12-04. It now says Kilted reached EOL in November 2026, which matches the F7 row and Releases.rst.

No verifier edit was reverted.

**Hosts the verifiers wanted (open questions):**
- `aistudio.google.com`: every ai.google.dev/gemini-api/docs/* page (pricing, live, models) 301-redirects there. It would verify Gemini 3.8 Live and Gemini 4 Live prices, max input tokens, session limits and GA/preview status, replacing the LiteLLM-derived `UNVERIFIED` prices. Both verifiers asked for it.
- `developers.openai.com`: would verify gpt-realtime-2.1, gpt-realtime-2.1-mini and gpt-live-1.1 prices.
- `docs.mentraglass.com` (docs.mentra.glass redirects there): would settle the Mentra Live camera FOV `CONFLICT` (118 vs 119 / 112) and the photo transfer path.
- `monado.freedesktop.org` / `gitlab.freedesktop.org`: would verify the Monado licence (BSL-1.0 `ASSUMED`) and version.
- `wearables.developer.meta.com`: would verify the Meta DAT 360x640 size and the 15 fps bandwidth floor.
- `s1000d.org` or `s-series.org`: would confirm whether S1000D Issue 7 is released (a search extract of s-series.org says Issue 6 is the latest, undated).
- `www.biorxiv.org`: full text of the LabOS preprint, for the 4 fps / 5–10 s feedback figures.
- `gemma.ai` (target of ai.google.dev/gemma/docs/gemma_4_license): the Gemma 4 licence text itself. The licence is already confirmed from Google's Hugging Face model cards.
- `wiki.seeedstudio.com`: whether a JetPack 7.2 BSP exists for the reComputer J4012 (needed for TensorRT Edge-LLM on Orin).

**Still not verified after this pass (31 tagged specs in `data/software-platforms.yaml`):**
- `UNVERIFIED` (21): Gemini 3.8 Live prices and max input tokens (7, LiteLLM only); OpenAI gpt-realtime-2.1 (6), gpt-realtime-2.1-mini (5) and gpt-live-1.1 (2) prices (LiteLLM only); S1000D `current_issue` (1).
- `ASSUMED` (9): Monado licence; Even G1 `image_packets_per_arm` (derived, ignores header bytes); the five `stat-claude-vision-cost-per-hour` values (inputs confirmed; the tag covers the 1 fps / no-cache usage assumption); the two stack `cloud_dependency` values.
- `CONFLICT` (1): Mentra `camera_fov_base_deg` 118.
- In the note only: Meta DAT 360x640 and 15 fps floor (sibling); LabOS 4 fps / 5–10 s (`UNVERIFIED`); Even G2 Enterprise SDK rows (sibling); Gemini 4 Live as the successor to 3.8 Live and the Vertex 2026-12-13 deprecation (LiteLLM); Unity XR, Android XR DP4, ATA iSpec 2200 / Spec 2000 and CAMP / Trax / AMOS (not verified); Orin NX 16 throughput (no benchmark rows, `ASSUMED` to fall between the Orin Nano and AGX Orin rows).
