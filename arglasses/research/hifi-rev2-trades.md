# HiFi rev 2 trades: display chain and registration (a6), JetPack and world camera (g2b), head mass, runtime, and R-AI-5 / R-AI-8 options

- **Topic:** options for HiFi rev 2 (B-44) and the DisplayModule quote (B-53). Part A covers the display chain, buffering and R-DSP-7 (kill fact a6). Part B covers the JetPack / camera / VLM support matrix and USB world cameras (kill fact g2b). Part C covers head mass (R-WER-1) and runtime (R-WER-2). Part D covers R-AI-5 and R-AI-8. The note ends with the cost, mass, power and score delta of every option, a ranking, and the params leaves the designer would change.
- **Date researched:** 2026-12-04
- **Role:** worker (researcher), item `hifi-rev2-research`
- **Cycle:** 2
- **Records:** `data/hifi-rev2-options.yaml` (ids `rev2-*`).
- **Method:** four scouts read sources first. This worker re-read every decisive fact from the primary file:
  - www.displaymodule.com: the store catalogue `products.json` and the PDFs
  - wiki.seeedstudio.com and docs.arducam.com
  - raw.githubusercontent.com: TensorRT-Edge-LLM, the Luxonis OAK-D Pro datasheet, the picus2 driver and nvpmodel.conf
  - docs.luxonis.com, www.sartorius.com, developer.nvidia.com and gitlab.freedesktop.org
  - arxiv.org and the PMC OAI API, and pypi.org

  Five web searches were used.

  Confidence marks:
  - **R:** re-read today from the cited page.
  - **E:** search-engine extract only (host not allowed or not fetched), so `UNVERIFIED`.
  - **D:** `derived` in this note with the `calc/metrics.py` formulas or the scorer.
  - **ASSUMED:** an unknown, given with the measurement that replaces it.

  Score deltas come from `eval.score.score_tier` run on a scratch copy with edited params (marked "scorer"), or from the formula row = w × credit × (0.25 + 0.75 g) / 121 × 100 (marked "formula"). Both use the working-tree grades of 2026-12-04.

## Summary

- **a6 is narrowed, not resolved.**
  - The J401 has only HDMI, and no listed board is shown to drive two ECX343 panels with a per-eye image and no frame buffer.
  - The $149 DM-ADTTR-028 is the only HDMI-to-LVDS board. It is listed for a 1080p panel.
  - The boards that document a left/right split output MIPI.
  - With the design's residual scaling, even a zero-buffer 60 Hz chain gives 0.312°. Reaching 0.3° needs a late warp on a zero-buffer chain (0.262°) or 120 Hz with at most one buffered frame (0.288°).
- **g2b is narrowed.** On JetPack 7.2 (L4T 39.2.0, the J401 image), the IMX519 CSI driver is unconfirmed. A USB camera (UVC, or an OAK with an aarch64 DepthAI wheel) avoids the driver question.
- **Head mass:** about 300 g needs three unproven swaps. 200 g is not reachable from sourced masses.
- **Runtime:** 15 W mode, a 5-token VLM answer and depth off reach 3.6 h. VLM latency is then 1,189-1,435 ms (derived).
- **R-AI-5** reaches 0.87 with a Picus 2 pipette pair, enforced voice confirmation and the balance dropped, within $10k.
- **R-AI-8** stays at 0.889. Reaching 0.9 needs an unevidenced ≤1.6 mm wrong-well channel.

## Findings

### Part A: display chain and registration (R-DSP-7, kill fact a6)

**F1. The J401 host has one video output, HDMI 2.1, so every chain to the LVDS panels starts with an HDMI receiver.** (R, high)

| Fact | Value | Source | Mark |
|---|---|---|---|
| J401 video out | 1x HDMI 2.1. No DP, no USB-C DP Alt, no DSI. | [1] spec table | R |
| DMGTX0068WUNA panel interface | LVDS: 2 clock pairs (pins 20-21 LVCLK0, 45-46 LVCLK1) and 10 data pairs (LV0-LV9, pins 22-44) | [2] PDF p.6 pin table | R |
| Per-eye stream size needed (a6) | 3840x1200 side-by-side at 60 Hz, about 6.6 Gb/s (design.md a6) | design.md §5 | D |
| Pixel latency / buffering of the panel | not published. The only timing given is "V sync reflected time Ref_V 10 *clock" (register writes). | [2] PDF p.8 | R |
| 120 Hz | The power table has "60Hz Drive WUOGA" and "120Hz Drive WUAGGA" columns. The product spec says 60 Hz. | [2] PDF p.9 §3.6; [3] | R, `CONFLICT` |
| Module mass | "about 19.5g" (PDF p.3 text) against about 25 g (p.4 table and product page) | [2], [3] | R, `CONFLICT` |

**F2. DisplayModule store products that could sit in the chain (products.json read 2026-12-04 about 22:43 UTC; prices are store prices).** (R, high for the listed facts; every latency figure is unpublished)

| Product (handle; variant) | Price | In → out | Per-eye image? | Buffering | Mass / power | Fits DMGTX? |
|---|---|---|---|---|---|---|
| DM-ADTTR-028 (`display-adapter-for-hdmi-to-lvds-1`; "for Double Screen") | $149 ($99 single) | Micro-HDMI → 2x LVDS. PDF sec. 1.3 says "type-c" (`CONFLICT`). 1920x1080. | not published | not published | Mass not published (store grams 0). 2 W typ; 5 V ≥ 800 mA. | **unconfirmed**: the listed panel is DM-OLEDC070-661 1920x1080, not the 1920x1200 DMGTX. |
| DM-ADTTR-019 (rev 1, HDMI → USB-C DP Alt + PD) | $99 | HDMI → USB-C | n/a | not published | 18 g | feeds the quote-only board |
| USB-C binocular eval board (DMGTX FAQ) | quote only (rev 1 proxy $701) | USB-C DP Alt → 2x LVDS | "one board drives both modules"; mode not published | not published | not published (20 g `ASSUMED`) | yes (the vendor's own board) |
| DM-ADTTR-016 (`display-adapter-driver-board-for-hdmi-to-mipi-dsi-single-screen-or-dual-screen`) | $109 ($99 single) | HDMI → 2x MIPI DSI (Toshiba TC358870, max "4086*2160") | **yes**: "Double screen switching between divided display and display same content" | not published | 24 g (Shopify grams, `UNVERIFIED`); 500 mA | **no**: MIPI out |
| DM-ADTTR-041 (`type-c-to-mipi-adapter-for-micro-oled`) | $299 | USB-C → MIPI; 2D ≤1600x1200@60, 3D ≤3200x1200@60 | **yes**: "3D mode: Input content is divided into left and right parts" | not published | not published | **no**: MIPI out |
| DMRXHMA/HMB/HRA/HRB HDMI micro driver | $199 each | Micro-HDMI → FPC | not published | not published | not published | panels not listed |

Sources: [3]-[8]. The LT7911B adapter page says "LVDS, eDP, and HDMI interface requirements can be discussed as custom display solution requests" [9]. The custom route is the quote in F5.

**F3. Ranked display-chain configurations for 2x DMGTX0068WUNA.** (D. Every MTP below is itemised as IMU 5 ms + render 16.7 ms + half scan-out 8.3 ms + 16.7 ms per buffered frame, the design's own §6 items.)

| Rank | Configuration | Input / per-eye image | Interface match | Buffering → MTP | R-DSP-7 (constant-rate) | Price | Mass (head) | Power |
|---|---|---|---|---|---|---|---|---|
| 1 | J401 HDMI → **DM-ADTTR-028** → 2x LVDS | HDMI. Listed only at 1920x1080, so a 3840x1200 side-by-side input is unconfirmed. Per eye: not published. | LVDS yes. Panel resolution and pair count unconfirmed. | 0 frames: 5 + 16.7 + 8.3 = **30.0 ms**. 1 frame: 46.7 ms. | **0.312°** (credit 0.987) / 0.504° | $149 (saves $651 against rev 1) | not published (replaces the 20 g `ASSUMED` board) | 2 W typ board + 2 x 0.85 W panels (derived record) |
| 2 | J401 HDMI → DM-ADTTR-019 → USB-C binocular eval board → 2x LVDS (rev 1) | DP Alt over USB-C. Per eye: not published. | yes | 2 receivers. 1 frame: **46.7 ms**. 2 frames: 63.4 ms. | **0.504°** / 0.840° (credit 0.46) | $99 + quote ($701 proxy) = $800 | 20 g `ASSUMED` (+18 g DM-ADTTR-019 on the belt) | not published (2.0 W `ASSUMED` item) |
| 3 | J401 HDMI → DM-ADTTR-016 (TC358870, divided) → 2x MIPI → [MIPI-to-LVDS bridge per eye, none found] → 2x LVDS | HDMI up to 4K. Per eye: **yes**. | **no** without a bridge | not published (+ bridge) | n/a | $109 + bridges (not found) | 24 g (`UNVERIFIED`) + bridges | 5 V x 500 mA = 2.5 W max (D) |
| 4 | J401 HDMI → DM-ADTTR-019 → DM-ADTTR-041 (3D split) → MIPI → [bridge] → LVDS | USB-C. Per eye: **yes** (3D mode). | **no** | not published | n/a | $99 + $299 + bridges | not published | not published |

Modifiers that apply to rank 1 or 2:
- **Late warp.** Monado has a rotation-only "3dof timewarp" to the scan-out poses [10]. Its NVIDIA direct-mode display timing "hasn't been tested on nVidia and may be broken" [11]. Warp time is 3 ms, `ASSUMED`.
  - With 0 buffers, MTP is 5 + 3 + 8.3 = 16.3 ms, giving **0.262°**.
  - With 1 buffer, MTP is 33.0 ms, giving 0.335°.
- **120 Hz drive.** This exists only as a datasheet power column (F1), and no driver offers it.
  - With 0 buffers, MTP is 17.5 ms, giving 0.263°.
  - With 1 buffer, MTP is 25.8 ms, giving **0.288°**.

**F4. Registration recomputed with `calc.metrics.registration_err`** (pose 0.20°, calib 0.16°, 30°/s; error floor 0.256°). (D)

| Case | MTP (ms) | Constant-rate residual 0.133 x t/20 (design §6) | Constant-acceleration 0.052 x (t/20)² | Constant ratio 0.133 (linear error growth, Gul 2020 [12] p.7 Fig. 9) |
|---|---|---|---|---|
| 60 Hz, 0 buffers | 30.0 | 0.312 | 0.277 | 0.283 |
| 60 Hz, 1 buffer (rev 1) | 46.7 | **0.504** | 0.472 | 0.316 |
| 60 Hz, 2 buffers | 63.4 | 0.840 | 1.025 | 0.359 |
| Late warp, 0 buffers | 16.3 | **0.262** | 0.257 | 0.264 |
| Late warp, 1 buffer | 33.0 | 0.335 | 0.292 | 0.288 |
| 120 Hz, 1 buffer | 25.8 | **0.288** | 0.265 | 0.276 |
| Break-even MTP for 0.3° | | 28.0 | 34.2 | about 45 |

- Gul et al. observe that "both position error and angular error increase linearly with increasing LAT" [12]. That supports a constant residual *ratio*, which is far more forgiving than the design's constant-rate scaling. This is a `CONFLICT` in the residual model that FM-5 settles.
- Scorer deltas (R-DSP-7, weight 8, grade 0.5):

  | Case | Score | Claimed |
  |---|---|---|
  | 0 buffers, 30.0 ms | +0.8 | +1.3 |
  | Late warp 0 buffers, or 120 Hz with 1 buffer | +0.9 | +1.3 |
  | 2 buffers | −1.3 | −2.2 |

- The honest grade of a late-warp MTP leaf is `ASSUMED` until FM-5. Tagged that way, the tracking grade falls to 0.375 and the gain is only about +0.2.

**F5. Verdict on kill fact a6: NARROWED.** (R/D, medium)
- Resolved:
  - Every chain needs an HDMI receiver (F1).
  - No listed DisplayModule board both outputs LVDS and documents a per-eye mode (F2).
  - A mirror-only board fails R-DSP-7 at about 1.0° per eye (design §6), so a per-eye mode is still a purchase condition.
  - Even a zero-buffer 60 Hz chain misses 0.3° under the design's residual model. The rev 2 chain therefore needs a late warp, or 120 Hz, or the constant-ratio residual (FM-5) to pass.
- Remaining tests:
  1. the B-53 quote answers (below);
  2. **FM-5**: a photodiode MTP measurement with prediction off, constant-rate and constant-acceleration, plus a stereo-camera disparity check of the per-eye image.

**Quote request to DisplayModule (B-53), ready to send:**

> Subject: Quote request, binocular driver for 2x DMGTX0068WUNA (0.68 in micro-OLED, 1920x1200, LVDS)
>
> We plan to buy two DMGTX0068WUNA waveguide modules for a binocular AR prototype driven from a Jetson host whose only video output is HDMI 2.1. Please quote a driver solution and answer each point:
> 1. **Per-eye mode.** Can one board accept a 3840x1200 side-by-side (or 2x 1920x1200 two-input) signal at 60 Hz and send the left half to one module and the right half to the other? A mode that mirrors one image to both eyes does not work for us.
> 2. **Input.** Is HDMI input possible? Alternatively, is the USB-C (DP Alt) board in the DMGTX FAQ the only option? Can the DM-ADTTR-028 HDMI-to-dual-LVDS adapter drive two DMGTX0068WUNA (ECX343, 2 LVDS clock + 10 data pairs, 1920x1200)? If so, with which cable or firmware?
> 3. **Buffering and latency.** Does the board buffer whole frames (how many) or pass lines through? What is the delay from the last input line of a frame to the start of panel scan-out?
> 4. **Refresh.** Does the module or board support 120 Hz (the datasheet power table has a "120Hz Drive" column)?
> 5. **ECX343 support:** confirmation that the board's firmware and FPC match the DMGTX0068WUNA panel.
> 6. **Price** for 1 board (and for 2 modules + 1 board), and the **lead time**.
> 7. **Mass** of the board (and cable), and its **power** draw and supply voltage with two modules at about 700 nits to the eye.
> 8. Integration documentation (pinout, brightness control interface) and the return policy if the board does not work with our host.

### Part B: JetPack, camera driver and VLM support (kill fact g2b, FM-20)

**F6. Support matrix: J401 BSP × JetPack × Arducam IMX519 CSI × TensorRT-Edge-LLM Qwen3-VL-4B.** (R unless marked)

| JetPack (L4T) | Seeed J401 image | Arducam IMX519 CSI (Orin NX/Nano table) | TensorRT-Edge-LLM | Qwen3-VL-4B Orin NX latency |
|---|---|---|---|---|
| 5.1.3 (35.x), as shipped | yes: units ship with 5.1.3 [1] | yes: 35.3.1-35.6.2, some releases with the low-speed driver [13] | not listed (v0.10.0 needs JetPack 6.2+) [14] | unknown |
| 6.2 (36.4.3) | yes: image listed, sha256 b9529f00… [1]. The note "this update does not include" J4011/J4012 is ambiguous. | yes at 36.4.3 [13] | v0.10.0: "Compatible, JetPack 6.2+" [14]. main: not listed. | unknown (all benchmarks are JetPack 7.2) [15] |
| 7.2 (39.2.0) | yes: image 2026-08-28, sha256 af580015… [1] | **blank = unconfirmed** [13]. IMX477 and IMX708 ticked. | **Official**, JetPack 7.2, CUDA 13.2 [16] | 77.4 ms ViT, 217.2 ms prefill, 31.7 tok/s; power mode not stated [15] |
| 7.2.1 (39.2.1) | **no image listed** [1] | yes [13] | unknown (main names "JetPack 7.2") | unknown |
| USB camera (UVC or OAK) on any of the above | n/a | no CSI driver: UVC "without requiring additional drivers" [17]. DepthAI 3.13.0 ships a manylinux_2_28 aarch64 wheel [18]. | as the row | as the row |

- IMX519 on the J401's 2-lane 15-pin CSI ports: **unknown**. The Arducam table is for NVIDIA's carrier.
- Arducam checked its release assets on October 28, 2026 [13].

**F7. World-camera options that avoid an unsupported CSI driver.** (`label_px` = 0.2865° × px/deg; target ≥ 16.)

| Rank | Option | label_px | Close focus | Full-res fps | Mass | Power | Price | IR emitter | Replaces OAK-D SR **and** IMX519+LAN? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Luxonis OAK-FFC 4P + 2x OAK-FFC-OV9282 + OAK-FFC-IMX378 AF** | 16.84 (4056 px / 69°) | 100 mm (Luxonis AF) [19] | 30 (12 MP) [20] | board 41 g [21]; modules not published | 2.5-3 W base [21] | $209 + 2 x $59.99 + $84.99 (FF) = $413.97 (E) | none | **yes** |
| 2 | **Luxonis OAK-D Pro AF** | 17.61 (4056 / 66°) [22] | 100 mm [19] | 30 [20] | 91 g (E) | 6 W typ, 7.5 W max (datasheet); docs: up to 15 W (`CONFLICT`) [22], [23] | $429 (E) | **940 nm flood LED (IEC 62471:2006) + Class 1 dot projector** [23] | **yes** |
| 3 | Luxonis OAK-D S2 AF | 17.61 [24] | 100 mm | 30 | 91 g vs 72 g (E, `CONFLICT`) | 2.5-3 W base [24] | about $329 (E) | none [24] | yes |
| 4 | Arducam B0471 USB3 IMX519 UVC | 20.52 (4656 / 65°) [17] | not published | 9 [17] | not published | 1.48 W max [17] | $129.99 (E) | none | no: camera only, the OAK-D SR stays |
| 5 | Arducam B0474 USB3 IMX708 UVC | 20.0 (4608 px `UNVERIFIED` / 66°) | not published | not published | not published | 1.36 W max [17] | $144.99 (E) | none | no |
| — | Arducam B0459 USB3 IMX477 M12 | **15.49: fails** | manual | 10 | — | 1.31 W | — | none | no |

- The OAK options keep the 9 fps → 30 fps gain. The design's capture and vote items (111.1 ms each at 9 fps) would become 33.3 ms. That moves R-AI-1 (383 ms against 250 ms) to about 228 ms plus a USB frame transfer that is not published (D; `ASSUMED` until FM-10).
- **Cost of the OAK swap:** the OAK stereo pairs have a 75 mm baseline (OAK-D Pro/S2) or are freely placed (FFC). The Pro's MinZ is about 20 cm at 400P with extended disparity [22], against the OAK-D SR's 10 cm.

**F8. Verdict on kill fact g2b: NARROWED.** (R/D, medium-high)
- **Path A (recommended).** JetPack 7.2 (L4T 39.2.0) with a USB world camera, so no CSI driver is needed.
  - The Seeed J401 image and TensorRT-Edge-LLM "Official" support both exist [1], [16].
  - The published Qwen3-VL-4B figures were measured on JetPack 7.2 [15].
- **Path B.** JetPack 6.2 with the CSI IMX519.
  - The driver is ticked for L4T 36.4.3 [13].
  - TensorRT-Edge-LLM is only "Compatible" (v0.10.0) [14].
  - No JetPack 6 latency is published, and the IMX519 on the J401 device tree is unknown.
- The CSI IMX519 on JetPack 7.2 (39.2.0) is unconfirmed by Arducam. It is supported on 39.2.1, for which Seeed lists no J401 image.
- **Remaining test (FM-20):**
  1. flash the J401 JetPack 7.2 image;
  2. install DepthAI (or open the UVC camera) and stream 4056x3040 at 30 fps;
  3. run Qwen3-VL-4B with the real prompt at the chosen power mode, all at once;
  4. pass if the VLM path is ≤ 1.5 s and the camera holds its frame rate.

### Part C: head mass and runtime

**F9. Head mass (R-WER-1: 380 g; credit = (400 − m)/200; each gram saved is worth +0.0083 score at grade 0.333).** (D; masses R or E as marked)

| Option | Δ g | Head mass | Credit | Score / claimed (scorer) | Cost | Evidence |
|---|---|---|---|---|---|---|
| M1: DMGTX at 19.5 g each (datasheet text) | −11 | 369 | 0.155 | +0.1 / +0.2 | $0 | `CONFLICT` within the datasheet [2]; FM-2 weighs it |
| M2: 3M GoggleGear 500 instead of the Uvex Stealth OTG | −47 | 333 | 0.335 | +0.4 / +0.8 | price not found | 49 g (E). **Not an OTG model**: it may not clear the engines (FM-1). |
| M3: OAK-FFC 4P set instead of the OAK-D SR + IMX519/LAN | −46 + modules | 334-358 (modules 0-24 g) | 0.21-0.33 | +0.2 to +0.4 / +0.4 to +0.8 | +$9.99 (E) | board 41 g (R) [21]; module masses not published (FM-2) |
| M1 + M2 + M3 (modules + cables ≤ 24 g) | −80 | **300** | 0.50 | +0.7 / +1.3 | +$9.99 + goggle | three unproven items |
| OAK-D Pro AF instead of the OAK-D SR + IMX519/LAN | +4 | 384 | 0.08 | 0.0 / −0.1 | +$25.02 (E) | 91 g (E) |
| Outside-in tracking (fixed camera; scout) with M1 + M2 | −130 | 250 | 0.75 | +1.07 (formula) | not costed | R-DSP-7 pose error for outside-in head tracking not published; not recommended |

**≤ 200 g is not reachable from sourced masses** in this architecture. After M1 to M3 the remaining items are:
- frame 60 g, cables 20 g and driver board 20 g, all `ASSUMED`;
- lenses 12 g (derived);
- headset 35 g. The scout found no lighter boom-mic headset.

The scout's 200 g path also needs the driver board moved off the head (−20), the frame cut to 40 g (−20) and the cables cut to 10 g (−10), all `ASSUMED`.

**F10. Runtime (R-WER-2) and the VLM latency each power mode costs (R-AI-2 ≤ 1,500 ms).** (D, from R and `UNVERIFIED` inputs)
- Clocks: Orin NX 16GB GPU 918 MHz original and 1173 MHz Super [25]. A third-party copy of NVIDIA's nvpmodel.conf [26] gives:

  | Mode | TPCs | GPU clock | Memory (EMC) |
  |---|---|---|---|
  | 25 W | 4 | 408 MHz | uncapped |
  | 15 W | 2 | 612 MHz | uncapped |
  | 10 W | 2 | 612 MHz | capped at 2133 MHz |

  All of these are `UNVERIFIED`.
- The TensorRT-Edge-LLM benchmark states no power mode [15]. On the same table the Orin Nano 8GB is 1.79x slower than the NX on Qwen3-VL-2B prefill. So the NX ran well above 25 W-mode clocks. **The design's 1,073 ms at 25 W is optimistic.**
- Measured slowdowns on the Orin NX (arXiv 2412.15352 Table III) [27]: 1.56x at 25 W, 1.90x at 15 W and 1.92x at 10 W against MAXN.
- The Orin NX draws 14.1-14.8 W in 15 W mode during VLM inference, and output tokens dominate latency (arXiv 2607.09520) [28].

| Option | Load | Runtime / bank | VLM path, MAXN basis / Super basis | Score / claimed (scorer, at the grade the derived leaves give) |
|---|---|---|---|---|
| 25 W, today's leaves (1,073 ms) | 34.0 W | 2.49 h | 1,073 (benchmark clocks) | 0 |
| 25 W, honest latency | 34.0 W | 2.49 h | 1,441.5 / 1,625.7 | −0.6 / −0.1 (R-AI-2 grade 0.583 → 0.417; sim rows 0.407 → 0.393) |
| OAK-D SR depth off only | 33.5 W | 2.53 h | unchanged | +0.02 (formula) |
| 15 W, 20-token answer | 24.0 W | 3.53 h | 1,662.5 / **1,908.0** | −0.4 / +0.3 |
| **15 W + 5-token answer cap + depth off** | 23.5 W | **3.61 h** | 1,189.3 / **1,434.8** | −0.1 / +0.6 (+0.5 / +0.7 against the honest 25 W row) |
| 10 W + 5-token cap | 19.0 W | 4.46 h | 1,268 / 1,514 (decode x 3200/2133) | −0.2 / +0.6 |
| Bigger bank | — | ≤ 2.50 h at 34 W | — | none: the FAA 100 Wh cap [29] |

Notes on the table:
- A 3 h runtime needs a load of 28.26 W or less.
- Decode may also slow at 15 W (1.90x in [27]). At 5 tokens that adds at most about 142 ms (D). The Super-basis total would then be about 1,577 ms, which fails by about 77 ms. FM-20 measures it.
- The fast path (YOLO 6.41 ms, OCR 130 ms) also slows in the 15 W mode by an unpublished factor. R-AI-1 is not re-derived here.
- The simulator is insensitive to the VLM latency change: in the same scratch copy, 15 W + cap gave the same R-AI rows as the base, asks 3.43 against 3.42 per hour.

### Part D: R-AI-5 (0.802 → 0.85) and R-AI-8 (0.826 → 0.9)

**F11. Connected electronic pipette: Sartorius Picus 2 is the only one found with a third-party-usable live interface.** (R unless marked)
- Interface:
  - It connects "both wireless via Bluetooth and wired with USB" [30].
  - It "can receive commands / instructions from an external system and report back completed actions" [31].
  - In semi-automated mode "the pipette waits for user input to complete the commands" [30].
  - Integration documentation is given on request [30].
  - An MIT open driver speaks line-based JSON over USB-CDC or Bluetooth SPP at 230,400 baud [32]. It is third-party, so `UNVERIFIED` as a protocol spec.
- Hardware:
  - "only 100 grams" for the 1,000 µL model; a battery lasts a full working day [31].
  - It is hand-held, not head-worn.
- Ranges: LH-747041 covers 5-120 µL and LH-747101 covers 100-5,000 µL. The Sartorius 2024 US "Sugg. List" is $1,150.00 each [33].
- 2026 listing prices for LH-747041 (E, `CONFLICT`):

  | Seller | Price |
  |---|---|
  | pipettesupplies.com | $988 |
  | pipette.com | $1,170 ($1,116.41 sale) |
  | Genesee | $1,403.02 |
  | Fisher US punchout | $1,698 |
  | Cenmed | $1,716.04 |

  Fisher US lists LH-747081 (50-1,000 µL) at $1,751 (E).
- Not found:
  - **Latency is not published.**
  - Gilson PIPETMAN M Connected has no public API (existing record).
  - Eppendorf Xplorer connect exports only PDF (scout).

**F12. IR-fiducial well tracking: published accuracy does not meet the 1.6 mm per-event bound once the tip lever arm is counted.** (R; D for σ)
- Source: von Haxthausen et al. 2022 [34], Table 1, retro-reflective markers on the HoloLens 2 depth camera against an NDI Polaris reference.

  | Setting (with Kalman filter) | Median translation error | Median rotation error |
  |---|---|---|
  | Static | 1.98 mm | 1.81° |
  | Dynamic | 2.81 mm | 1.70° |

  The dynamic case has a maximum of 16.15 mm and an RMS of 3.76 mm.
- Per-axis σ = median / 1.538 gives 1.29 mm (static) and 1.83 mm (dynamic). The simulator-equivalent σ, by the `chan-well-marker-tool` method, is 1.725 mm and 2.306 mm. The 1.6 mm bound maps to 2.069 mm.
- **The tip is not the marker.** At an `ASSUMED` 100 mm marker-to-tip lever arm, 1.7-1.8° adds about 3.0-3.2 mm. The per-event error is then above the bound.
- The OAK-D Pro (F7) is the only candidate with a head-worn IR illuminator. Its marker accuracy is not published (FM-18).

**F13. IEC 62471 exempt-group screen of the OAK-D Pro flood LED.** (R for the vendor facts, D/`ASSUMED` for the irradiance)
- Vendor facts:
  - The flood LED is 940 nm SFH 4725AS, FOI 80°, "Compliance IEC 62471:2006" (no risk group stated) [23].
  - Power is "up to 1W" [22].
  - The dot projector is Class 1 to IEC 60825-1:2014 [23].
- Screen: taking 1 W as the optical output, spread uniformly over the 80° cone, gives E_IR 45 W/m² at 100 mm and 5 W/m² at 300 mm. These are below the 100 W/m² exempt limit for t ≥ 1000 s (`data/optics-components-diy.yaml#iec-62471-exempt-ir-eye-limit.e_ir_exempt_w_m2`) beyond about 67 mm. Both the optical power and the uniform spread are `ASSUMED`.
- The LED faces away from the wearer, so the nearest eye is a bystander's.
- The retinal-thermal (weak visual stimulus) check needs the SFH 4725AS radiance and source size. They were not read.
- Verdict: plausibly exempt at bench distances, **not shown**.

**F14. Scratch simulations (300 runs, seed 7).** (D, high for the method, medium for transfer to eval)
- Method:
  1. Copy the repo.
  2. Edit the copy's `designs/hifi/params.yaml`.
  3. Run `python3 -m assistant.sim.run --tier hifi --runs 300 --seed 7` with a private `ARGLASSES_OUT`.
  4. Compare with the unmodified params in the same copy.
- Two copies were run.
  - **Copy 1:**

    | File | sha256 |
    |---|---|
    | engine.py | 34dcb178dd03eb76c87ca472de542b99c2f3b281253ceddc21ebad0f336ff404 |
    | sim/perception.py | 8731b4279583d18090296a5ee18d07f5ed7f8296fe3d67fda81aab7e8a643d8c |
    | sim/run.py | ba06c2c23d6bfa02eb0bf39aad929d3b75f665a72c304816a1b3498791cb94de |
    | sim/trace.py | 54df5c725d54d59cc19e70f9bc363dda680423fc3c2216d2fffe71f8575859a2 |
    | sim/__init__.py | e3b0c442… (empty) |
    | sim/model.yaml | 16ab198f09be1be09cd10c81cd0889192207cf570d5b555acf800c0c717f3229 |

  - **Copy 2:** the working tree later on 2026-12-04, with sim-honesty-2 edits further along.

    | File | sha256 |
    |---|---|
    | engine.py | 4e6d72cd58d47e9e8a676f4cc3246e44a0f2c98325cae626b11f2b72f51c6fe4 |
    | sim/perception.py | 61feacaed04c508f4fe9491eac7ca10121e00a6f796374a683e34c739e0ab439 |
    | sim/run.py | d290fdd60db5842877004dd640b84f1db8377a03a62cd41f59ff34edbafff05c |
    | sim/trace.py | 54df5c72… (as copy 1) |
    | sim/model.yaml | b03324eca23b6b4fdfd20682561a2111dda716e7b3f52fccd6c6b17b597d7c99 |

  Every variant run in both copies gave identical numbers.
- The scratch baseline (CBC 0.794, protected 0.816) differs from `eval/` (0.802 / 0.826) because of other items' in-progress simulator edits. "Projected" adds each variant's delta to the eval value.
- **The Picus entries cite the new records with no explicit range**, so the simulator took `pipette_volume_range` from `data/hifi-rev2-options.yaml` (variant `pip2rec2`). The results match the explicit-range runs exactly.

| Variant (params change) | recall | CBC (R-AI-5) | protected (R-AI-8) | FA/h | asks/h | Projected CBC / protected | Score / claimed, all sim rows (formula, grade 0.407) |
|---|---|---|---|---|---|---|---|
| base | 0.858 | 0.794 | 0.816 | 0.62 | 3.42 | 0.802 / 0.826 | 0 |
| pip2: Picus 2 LH-747041 + LH-747101 | 0.869 | 0.822 | 0.838 | 0.61 | 2.70 | 0.830 / 0.848 | +0.38 / +0.69 |
| pip1: LH-747041 only (5-120 µL) | 0.869 | 0.821 | 0.837 | 0.63 | 2.84 | 0.829 / 0.847 | +0.37 / +0.67 |
| pip1, the 422 µL vol_water mode not credited | — | 0.815 | 0.832 | — | — | 0.823 / 0.842 | +0.30 / +0.54 |
| voice95: enforced spoken confirmation, compliance 0.74 → 0.95 | 0.888 | 0.838 | 0.861 | 0.62 | 3.87 | 0.846 / 0.871 | +0.62 / +1.12 |
| nobal: ME203E balance removed | 0.857 | 0.789 | 0.811 | 0.62 | 3.69 | 0.797 / 0.821 | −0.07 / −0.13 |
| wellA: IR static, sim σ 1.725, alerts on | 0.885 | 0.828 | 0.850 | 0.66 | 3.27 | 0.836 / 0.860 | +0.49 / +0.88 |
| wellB: IR dynamic, sim σ 2.306, alerts on | 0.886 | 0.828 | 0.851 | **1.22** | 3.25 | 0.836 / 0.861 | +0.37 / +0.66 (fails R-AI-6 ≤ 1.0) |
| wellC: 1.6 mm bound, sim σ 2.069, alerts on | 0.887 | 0.828 | 0.850 | 0.81 | 3.17 | 0.836 / 0.860 | +0.49 / +0.88 |
| pip2 + voice95 | 0.895 | 0.865 | 0.881 | 0.61 | 3.03 | 0.873 / 0.891 | +0.75 / +1.34 |
| **pip2 + nobal + voice95 (fits $10k)** | 0.892 | **0.862** | 0.879 | 0.62 | 3.29 | **0.870** / **0.889** | **+0.74 / +1.33** |
| pip1 + nobal + voice95 | 0.892 | 0.864 | 0.880 | 0.63 | 3.41 | 0.872 / 0.890 | +0.74 / +1.33 |
| pip2 + nobal + voice95 + wellA | 0.917 | 0.892 | 0.909 | 0.63 | 3.04 | 0.900 / 0.919 | +0.79 / +1.42 |
| pip2 + nobal + voice95 + wellC | 0.919 | 0.895 | 0.911 | 0.81 | 2.98 | 0.903 / 0.921 | +0.79 / +1.42 |

Mode-level results:
- pip2 lifts the four WL-1 pipette-volume modes from 0.60-0.70 to about 0.98.
- voice95 lifts the omission modes:

  | Mode | Before | After |
  |---|---|---|
  | AM-1 seat_skipped | 0.625 | 0.812 |
  | AM-3 cap_skipped | 0.528 | 0.736 |
  | AM-4 tension_skipped_dn | 0.598 | 0.713 |
  | AM-4 travel_skipped | 0.590 | 0.730 |
  | WL-1 omit_seal | 0.546 | 0.670 |
  | WL-4 ph_skipped | 0.614 | 0.762 |

- After the budget set, the largest severity-weighted misses are:
  - WL-1 wrong_well_mm (0.0 protected) and wrong_well_tpl (0.419), as long as well alerts stay off;
  - the four AM omissions (0.71-0.81).
- R-AI-8 needs 0.9 − 0.879 = 0.021 x 123 severity units, about 2.6 units, in the scratch copy. Only the well channel supplies that.
- voice95 evidence:
  - The 0.95 figure is barcode-medication scanning on a ward where the scan was required (`data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`, derived).
  - In Dutch hospitals workarounds occurred in 66% of administrations (same record).
  - It needs a UI that will not advance without the spoken confirmation, and FM-17 measures it.

**F15. Verdict for Part D.** (D)
- **R-AI-5 reaches its target** with pip2 + nobal + voice95: projected 0.870 (scratch 0.862 ≥ 0.85).
- **R-AI-8 does not reach 0.9 with evidenced options.** The best evidenced result is a projected 0.889.
  - Every variant that crosses 0.9 turns on wrong-well alerts at a per-event error of 1.29-1.6 mm.
  - No source shows a head-worn tracker achieving that once the pipette-tip lever arm is included (F12).
  - Some untested channels might add part of the missing 1.35 severity units (eval terms): a connected pH meter for WL-4 ph_skipped, or a step recogniser with higher recall for the AM omissions. They were not researched for lack of searches.

## Options across the four misses: cost, mass, power, metric, score delta

The grade is the one the option's sources would give (scorer runs, or the formula at the current grade).

| Miss | Option | Δ $ (BOM) | Δ head g | Δ power | Metric | Score / claimed |
|---|---|---|---|---|---|---|
| R-DSP-7 | D1: DM-ADTTR-028, zero-buffer, if confirmed | −$651 (R) | ≈0 (unknown board mass replaces the 20 g `ASSUMED` board) | +1.7 W at most if the 2.0 W item becomes 2 W board + 2 x 0.85 W panels (D) | 0.312° | +0.8 / +1.3 (scorer) |
| R-DSP-7 | D2: late warp on a zero-buffer chain | $0 | 0 | GPU pass, not measured | 0.262° | +0.9 / +1.3 after FM-5. About +0.2 while tagged `ASSUMED`. |
| R-DSP-7 | D3: 120 Hz drive, ≤ 1 buffer | unknown (quote) | 0 | panel IVCATH same in both columns [2] | 0.288° | +0.9 / +1.3 (scorer) |
| R-DSP-7 | D0: rev 1 board if it holds 2 frames | $0 | 0 | — | 0.840° | −1.3 / −2.2 (scorer) |
| R-WER-1 | M1: 19.5 g engines | $0 | −11 | 0 | 369 g | +0.1 / +0.2 |
| R-WER-1 | M2: GoggleGear 500 | unknown (Uvex $30.38 removed) | −47 | 0 | 333 g | +0.4 / +0.8 |
| R-WER-1 | M3: OAK-FFC 4P set | +$9.99 (E) | −46 + modules | −2.0 W (3.0 against 3.5 + 1.5) | 334-358 g | +0.2 to +0.4 / +0.4 to +0.8 |
| R-WER-2 | P1d: 15 W + 5-token cap + depth off | $0 | 0 | −10.5 W | 3.61 h; VLM 1,435 ms | −0.1 / +0.6 (scorer; includes the honest latency-grade drop) |
| R-WER-2 | P2: depth off only | $0 | 0 | −0.5 W | 2.53 h | +0.02 / +0.05 |
| R-WER-2 | P3: 10 W + cap | $0 | 0 | −15 W | 4.46 h; VLM 1,514 ms | −0.2 / +0.6 |
| R-WER-2 | M3 power side effect at 25 W | (as M3) | (as M3) | −2.0 W | 2.65 h | +0.09 (formula) |
| R-AI-5/8 | pip2 | +$2,320 (list level) to +$3,449 (Fisher level) | 0 | 0 on the head (hand-held, battery) | 0.830 / 0.848 | +0.38 / +0.69 |
| R-AI-5/8 | voice95 | $0 | 0 | 0 | 0.846 / 0.871 | +0.62 / +1.12 |
| R-AI-5/8 | IR well (OAK-D Pro AF + markers), if ≤ 1.6 mm | +$25.02 (E) + markers (`ASSUMED`) | +4 | +1.0 W (6 W typ against 5 W) + LED duty | 0.836 / 0.860 | +0.49 / +0.88 (not evidenced) |
| R-AI-5/8 | nobal (enabler) | −$2,125.30 | 0 | 0 | 0.797 / 0.821 | −0.07 / −0.13 |
| Budget | J4012 at Seeed's own price $1,451.99 (`data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd`, URL grade) instead of $1,668.18 (`UNVERIFIED`) | −$216.19 | 0 | 0 | BOM | R-BUD-1 evidence up |

### Ranking within $10,000

The current margin is $83.02. Break-even for the quoted driver board plus small parts is $1,084.

1. **Free, positive:**
   - voice95: +0.62.
   - P1d: +0.5 against the honest 25 W row; −0.1 against today's optimistic leaves.
   - M1: +0.1.
   - P2: +0.02.
   - D2: +0.9 after FM-5. It needs a zero-buffer chain.
2. **Saves money if confirmed:**
   - D1 DM-ADTTR-028: −$651 and +0.8. Dominant if the quote confirms ECX343 support and no frame buffer.
   - The J4012 reprice: −$216.19 at no score cost.
3. **Paid, per $1,000:**
   - M3 (OAK-FFC 4P set): +0.2 to +0.4 for $9.99 (E), about 20-40 per $1k. It also resolves g2b path A and saves 2 W.
   - pip2: +0.38 for $2,320, 0.16 per $1k (0.11 at Fisher-level prices). It fits only if the ME203E goes (−$2,125.30) **and** the J4012 is repriced: $9,916.98 + 2,320 − 2,125.30 − 216.19 = **$9,895.49**.
   - pip2 does **not** fit at Fisher-level prices ($3,449) even with D1 as well ($10,373.49).
4. **Per gram:** every R-WER-1 option is linear at +0.0083 per gram saved, so the order is by grams: M2 (47), M3 (22-46), M1 (11).
5. **Not recommended now:**
   - the IR well option: unevidenced accuracy, +4 g and +1 W;
   - outside-in tracking: R-DSP-7 effect unknown;
   - GoggleGear 500, until FM-1 shows it clears the engines.

**Recommended rev 2 package:** voice95 + pip2 + nobal + J4012 reprice + M3 + M1 + P1d, plus the B-53 quote (D1/D2/D3 decided on the answer).
- BOM: $9,916.98 − 2,125.30 + 2,320 − 216.19 + 9.99 = **$9,905.48** (margin $94.52).
- If the BOM is also brought to the current `data/hifi-parts.yaml` prices, add +$62.50: Lensabl $127 against $97 twice, and the gray goggle $32.88 against $30.38. The LAN kit change drops out with M3. That gives $9,967.98.
- Expected deltas (sum of the scorer and formula figures, not run together):
  - Part D: about +0.74 score / +1.33 claimed.
  - P1d: −0.1 / +0.6.
  - M1 + M3: about +0.3 to +0.5 / +0.6 to +1.0.
  - The display rows wait for the quote: D1 adds +0.8 / +1.3.

## Params leaves each recommended option changes (and what to cite)

- **voice95** (`ai.channels.voice.compliance`): 0.74 → 0.95, src `data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`. The note must state that the UI blocks advancing until the spoken confirmation (FM-17).
- **pip2** (`connected_tools`): add two entries, each with `kinds: {v: [pipette_volume], src: ...}`:
  - `ref_id: rev2-sartorius-picus-2-lh-747041`, src `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041`. The simulator reads `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.pipette_volume_range` [5, 120].
  - `ref_id: rev2-sartorius-picus-2-lh-747101`, src `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747101` (range [100, 5000]).
  - BOM lines:
    - $1,170, `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.price_usd`;
    - $1,150, `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747101.price_usd`.

  Both price_src values are `UNVERIFIED`. `ai.channels.tool.p` (FM-12) now covers the Picus link too.
- **nobal:** remove the `mettler-toledo-mt-sics` entry from `connected_tools` and the ME203E BOM line. R-SNS-5 stays at 3 tools.
- **J4012 reprice:** BOM unit $1,451.99, source `data/sensing-compute-power.yaml#seeed-recomputer-j4012.price_usd`.
- **P1d:**
  - `power.items.compute` 25 → 15, src `data/sensing-compute-power.yaml#seeed-recomputer-j4012.power_modes_w`.
  - `power.items.tracker_oak_d_sr` 3.5 → 3.0, src https://docs.luxonis.com/hardware/products/OAK-D%20SR.md (base 2.5-3 W, depth off). With M3 this becomes the 4P item below.
  - `latency.vlm.vit` 77.4 → 296.7, src `data/hifi-rev2-options.yaml#rev2-vlm-latency-per-power-mode.vit_ms_15w_super_basis`, tag UNVERIFIED.
  - `latency.vlm.prefill` 217.2 → 832.6, src `...#rev2-vlm-latency-per-power-mode.prefill_ms_15w_super_basis`, tag UNVERIFIED.
  - `latency.vlm.decode` 630.9 → 157.7, src `...#rev2-vlm-latency-per-power-mode.decode_ms_5_tokens`, tag UNVERIFIED. This is a design change: a 5-token yes/no/unsure answer.
- **M3 (OAK-FFC 4P + 2x OV9282 + IMX378 AF):**
  - `mass.head`: replace `tracker_oak_d_sr` 72 and `world_camera_and_lan_adapter` 15 with `tracker_oak_ffc_4p` 41 (`data/hifi-rev2-options.yaml#rev2-luxonis-oak-ffc-4p.mass_g`) and `ffc_camera_modules_and_cables` (`ASSUMED: FM-2, weigh`).
  - `camera.res_h_px` 4056 (`#rev2-luxonis-oak-ffc-imx378.res_h_px`).
  - `camera.hfov_deg` 69 (`.camera_hfov_deg`).
  - `camera.af` true (`.camera_af`).
  - `camera.min_focus_mm` 100 (`.camera_min_focus_mm`).
  - `camera.fps` 30 (`.camera_fps`).
  - `camera.shutter` rolling (`.shutter`).
  - `latency.fast.capture`, `latency.fast.vote` and `latency.vlm.capture` 111.1 → 33.3 (derived from `.camera_fps`).
  - `latency.fast.transfer` and `latency.vlm.transfer`: USB transfer, `ASSUMED: FM-10`.
  - `power.items`: tracker 3.0 (`#rev2-luxonis-oak-ffc-4p.power_w`), world camera item removed.
  - BOM: remove the OAK-D SR, B0371 and LAN kit; add the 4P ($209), 2x OV9282 ($59.99) and IMX378 ($84.99), all price_src `UNVERIFIED`.
  - Tracking: the OAK-D SR's 20 mm baseline becomes a freely placed FFC stereo pair (MinZ depends on placement); `tracking.pose_err_deg` is unchanged (AprilTag-based).
- **M1:** `mass.head.optical_engines` 50 → 39, src `derived: 2 x 19.5 g (data/hifi-rev2-options.yaml#rev2-dmgtx0068wuna-interface.mass_g)`, tag CONFLICT.
- **After the quote (D1):**
  - `tracking.motion_to_photon_ms` 30.0 (`#rev2-registration-recompute.mtp_ms_60hz_0buf`) and `tracking.prediction_residual` 0.199 (derived).
  - BOM: DM-ADTTR-028 $149 (`#rev2-displaymodule-dm-adttr-028.price_usd`) replaces the driver proxy and DM-ADTTR-019.
  - `power.items.displays_and_driver` → 2 W board (`#rev2-displaymodule-dm-adttr-028.power_w`) + 2 x 0.85 W panels (`data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.panel_power_w`).

## Implications

- **LoFi (≤ $1k):** none directly.
  - The DepthAI aarch64 wheel [18] and the Arducam UVC no-driver route [17] apply to any Linux host.
  - The Picus 2 is far above the LoFi budget.
- **HiFi (≤ $10k):**
  - Send the B-53 quote now. Its answer decides D1/D2/D3 and a6.
  - Move the world camera to USB (OAK-FFC 4P set) and plan on JetPack 7.2, which takes g2b off the CSI driver.
  - Run the J4012 at 15 W with a 5-token VLM answer, and correct R-AI-2 to the derived per-mode latency. The 25 W figure in rev 1 overstates both speed and evidence.
  - Add the Picus 2 pair, drop the ME203E, reprice the J4012 to Seeed's own listing, and make the spoken step confirmation mandatory in the UI.
  - Keep `well_alerts` off. R-AI-8 0.9 waits for FM-18 with a fiducial tip measurement.

## Still unknown

- Every bridge's frame buffering and latency, the per-eye mode of the DM-ADTTR-028 and of the USB-C eval board, and whether either drives the ECX343 (B-53, FM-5).
- Monado late-warp timing on the Orin NX (its NVIDIA display-timing path is untested) (FM-5).
- The prediction residual model (constant-rate against linear error growth) (FM-5).
- IMX519 on the J401 device tree under any L4T. TensorRT-Edge-LLM latency on JetPack 6.2. Whether Seeed will publish a 39.2.1 image (FM-20).
- Which power mode the TensorRT-Edge-LLM benchmark used. NVIDIA's own Orin NX power-mode table (only a third-party nvpmodel copy was read). Decode slowdown at 15 W (FM-20).
- Masses of the OAK-FFC modules and cables, the OAK-D Pro (91 g is a store extract) and the GoggleGear 500 (FM-2). GoggleGear clearance (FM-1).
- Picus 2 command-to-acknowledgement latency, a 2026 price for LH-747101, and the vendor API manual (FM-12).
- Marker-to-tip tracking error with the OAK-D Pro IR pair (FM-18). SFH 4725AS radiance for the retinal-thermal check.
- Whether 0.95 spoken-confirmation compliance holds when the UI blocks on it (FM-17).

## Open questions

1. Ask DisplayModule (quote text above): per-eye mode, buffering, ECX343 support for DM-ADTTR-028 and the USB-C board, 120 Hz, price, lead time, mass, power.
2. FM-5: measure MTP for the chosen chain at 0 and 1 buffers, with and without late warp, and fit the residual model (constant-rate against constant ratio).
3. FM-20: on the J4012 at 15 W and at 25 W, JetPack 7.2, measure the Qwen3-VL-4B ViT, prefill and decode time with the real prompt and a 5-token answer, while an OAK streams 4056x3040 at 30 fps. Pass at ≤ 1.5 s.
4. Hosts to allow, and what each would verify:

   | Host | What it would verify |
   |---|---|
   | shop.luxonis.com | OAK-FFC 4P, module and OAK-D Pro prices and masses |
   | www.arducam.com | B0471/B0474 prices, masses and close focus |
   | docs.nvidia.com | NVIDIA's Orin NX power-mode clock table |
   | www.3m.com | GoggleGear 500 mass and OTG fit |
   | ams-osram.com | SFH 4725AS radiant intensity and source size, for the IEC 62471 retinal check |
   | pipette.com or fishersci.com | current Picus 2 prices for LH-747041 and LH-747101 |

5. Research a connected pH meter (WL-4) and higher-recall step recognisers (AM omissions) as R-AI-8 channels that do not need the well tracker.
6. **Integrator:** `research/INDEX.md` needs a rebuild for this note (`python3 research/make_index.py`).

## Sources

1. Seeed wiki, reComputer J4012 flash JetPack (spec table, JP6.2 and JP7.2 tabs): https://wiki.seeedstudio.com/reComputer_J4012_Flash_Jetpack/ (read 2026-12-04)
2. DMGTX0068WUNA datasheet: https://www.displaymodule.com/cdn/shop/files/DMGTX0068WUNA_Datasheet.pdf (pp.3, 6, 8, 9)
3. DMGTX0068WUNA product page: https://www.displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses
4. DisplayModule store catalogue: https://www.displaymodule.com/products.json?limit=250&page=1 and &page=2 (read 2026-12-04 about 22:43 UTC)
5. DM-ADTTR-028 page and PDF: https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1 ; https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-028.pdf
6. DM-ADTTR-016 PDF: https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-016.pdf
7. DM-ADTTR-041 PDF: https://www.displaymodule.com/cdn/shop/files/ADTTR-041.pdf
8. DM-ADTTR-019 page: https://www.displaymodule.com/products/display-adapter-driver-board-for-hdmi-to-type-c-with-dp-and-pd-function
9. DisplayModule Type-C to MIPI adapter (LT7911) page body (custom LVDS/eDP/HDMI requests): https://www.displaymodule.com/products/type-c-to-mipi-adapter-for-micro-oled-one
10. Monado comp_render_gfx.c (lines 418, 542-552): https://gitlab.freedesktop.org/monado/monado/-/raw/main/src/xrt/compositor/util/comp_render_gfx.c
11. Monado comp_window_direct_nvidia.c (line 101): https://gitlab.freedesktop.org/monado/monado/-/raw/main/src/xrt/compositor/main/comp_window_direct_nvidia.c
12. Gul et al. 2020, Kalman filter-based head motion prediction for cloud-based MR: https://arxiv.org/pdf/2007.14084 (p.7, Fig. 9)
13. Arducam Jetson camera support table: https://docs.arducam.com/Nvidia-Jetson-Camera/Introduction-to-Arducam-Jetson-Cameras/
14. TensorRT-Edge-LLM v0.10.0 support matrix: https://raw.githubusercontent.com/NVIDIA/TensorRT-Edge-LLM/v0.10.0/docs/source/user_guide/getting_started/support-matrix.md
15. TensorRT-Edge-LLM performance benchmarks: https://raw.githubusercontent.com/NVIDIA/TensorRT-Edge-LLM/main/docs/source/user_guide/performance/performance-benchmarks.md
16. TensorRT-Edge-LLM support matrix (main) and supported models: https://raw.githubusercontent.com/NVIDIA/TensorRT-Edge-LLM/main/docs/source/user_guide/getting_started/support-matrix.md ; https://raw.githubusercontent.com/NVIDIA/TensorRT-Edge-LLM/main/docs/source/user_guide/getting_started/supported-models.md
17. Arducam USB3 UVC camera kit introduction (comparison and product tables): https://docs.arducam.com/UVC-Camera/USB3-UVC-Camera-Kit/Introduction/
18. DepthAI on PyPI (3.13.0, aarch64 wheel): https://pypi.org/pypi/depthai/json
19. Luxonis focus types (AF 10 cm to infinity): https://docs.luxonis.com/hardware/platform/sensors/focus-type.md
20. Luxonis IMX378 sensor page (12 MP at 30 fps): https://docs.luxonis.com/hardware/sensors/IMX378.md
21. Luxonis OAK-FFC 4P: https://docs.luxonis.com/hardware/products/oak-ffc-4p.md ; modules: https://docs.luxonis.com/hardware/products/oak-ffc-imx378.md , https://docs.luxonis.com/hardware/products/oak-ffc-ov9282.md
22. Luxonis OAK-D Pro docs: https://docs.luxonis.com/hardware/products/OAK-D%20Pro.md
23. OAK-D Pro datasheet (Dec 2021): https://raw.githubusercontent.com/luxonis/oak-hardware/master/DM9098_OAK-D-Pro/Datasheet/OAK-D-Pro_Datasheet.pdf
24. Luxonis OAK-D S2 docs: https://docs.luxonis.com/hardware/products/OAK-D%20S2.md
25. NVIDIA JetPack 6.2 Super-mode post, Table 1: https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/
26. nvpmodel.conf (third-party copy, NVIDIA 2024 header): https://raw.githubusercontent.com/limshoonkit/handheld_mapper/main/scripts/nvpmodel.conf
27. arXiv 2412.15352, Table III (Orin NX power modes): https://arxiv.org/pdf/2412.15352
28. arXiv 2607.09520, "Seeing is Free, Speaking is Not" (Orin NX 15 W mode): https://arxiv.org/abs/2607.09520
29. FAA lithium battery carry-on limit (existing record): `data/sensing-compute-power.yaml#faa-lithium-battery-carry-on`
30. Sartorius OEM dispensing page: https://www.sartorius.com/en/products/oem/dispensing
31. Sartorius Picus 2 page and FAQ: https://www.sartorius.com/en/products/pipetting/electronic-pipettes/picus-2
32. picus2 open driver README: https://raw.githubusercontent.com/kelvinchow23/picus2/main/README.md
33. Sartorius 2024 US pipette upgrade promotion (list prices and SKUs): https://www.sartorius.com/resource/blob/1589348/d7848328d6d1f3f0c1771428db9ac770/link-promo-pipette-upgrade-data.pdf
34. von Haxthausen et al. 2022, UltrARsound (Int J CARS), Table 1: https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:9515035&metadataPrefix=pmc
35. Search extracts (`UNVERIFIED`), 2026-12-04:
    - OAK-FFC 4P $209 and OV9282 $59.99: shop.luxonis.com
    - OAK-D Pro $429 (shop.luxonis.com) and 91 g (Roboflow store)
    - Picus 2 LH-747041 listings: pipette.com, pipettesupplies.com, Genesee, Fisher US, Cenmed
    - OAK-FFC IMX378 $84.99
    - Arducam B0471 $129.99 and B0474 $144.99 (scout)
    - GoggleGear 500 49 g (scout)
