# HiFi rev 2 trades: display chain and registration (a6), JetPack and world camera (g2b), head mass, runtime, and R-AI-5 / R-AI-8 options

- **Topic:** options for HiFi rev 2 (B-44) and the DisplayModule quote (B-53). Part A covers the display chain, buffering and R-DSP-7 (kill fact a6). Part B covers the JetPack / camera / VLM support matrix and USB world cameras (kill fact g2b). Part C covers head mass (R-WER-1) and runtime (R-WER-2). Part D covers R-AI-5 and R-AI-8. The note ends with the cost, mass, power and score delta of every option, a ranking, and the params leaves the designer would change.
- **Date researched:** 2026-12-04. Fixer revision 2026-12-05.
- **Role:** worker (researcher), item `hifi-rev2-research`. Revised by the cycle-2 fixer after the three red-team lenses.
- **Cycle:** 2
- **Records:** `data/hifi-rev2-options.yaml` (ids `rev2-*`).
- **Basis:** the HiFi rev 1.1 tree as committed in 3d1d219:
  - `designs/hifi/params.yaml` sha256 1ed4791e…
  - `designs/hifi/bom.csv` 26e3c67c…, BOM **$9,414.35** (margin $585.65)
  - `assistant/sim/model.yaml` 9c4daa02…

  The worker draft used an earlier working tree (BOM $9,916.98, then $9,403.07; rev 1 leaves). Every number below was redone on the committed tree.
- **Method:** four scouts read sources first. The worker re-read every decisive fact from the primary file:
  - www.displaymodule.com: the store catalogue `products.json` and the PDFs
  - wiki.seeedstudio.com and docs.arducam.com
  - raw.githubusercontent.com: TensorRT-Edge-LLM, the Luxonis OAK-D Pro datasheet, the picus2 driver and nvpmodel.conf
  - docs.luxonis.com, www.sartorius.com, developer.nvidia.com and gitlab.freedesktop.org
  - arxiv.org and the PMC OAI API, and pypi.org

  The worker used five web searches and the fixer one more. The fixer re-read the DisplayModule catalogue, the NVIDIA Super-mode post, arXiv 2412.15352, nvpmodel.conf, the OAK-D Pro datasheet and docs, the OAK-FFC pages and the picus2 repository on 2026-12-05.

  Confidence marks:
  - **R:** re-read from the cited page.
  - **E:** search-engine extract only (host not allowed or not fetched), so `UNVERIFIED`.
  - **D:** `derived` in this note with the `calc/metrics.py` formulas or the scorer.
  - **ASSUMED:** an unknown, given with the measurement that replaces it.

  Score deltas come from `eval.score.score_tier` run on a scratch copy of the committed tree with edited params and BOM (marked "scorer"; base 59.6 score / 89.4 claimed). A few come from the formula row = w × credit × (0.25 + 0.75 g) / 121 × 100 (marked "formula").

## Summary

**a6 narrowed:**
- The J401 has only HDMI.
- No listed board is shown to give two ECX343 panels per-eye images unbuffered.
  - As listed, the $149 DM-ADTTR-028 HDMI-to-LVDS board does not fit. It drives a single-link 1920x1080 panel (1 clock + 4 data pairs per screen), against the DMGTX's 2 clock + 10 data pairs at 1920x1200. Only a custom build could fit.
  - The split-capable boards output MIPI.
- Under the design's residual model, even a zero-buffer 60 Hz chain at its 30 ms floor (`ASSUMED`) gives 0.312°. Reaching 0.3° needs one of:
  - a late warp (0.262°);
  - 120 Hz (0.288°);
  - the constant-ratio residual (FM-5).

**g2b narrowed:**
- On JetPack 7.2 the IMX519 CSI driver is unconfirmed. A USB OAK camera avoids it.
- 12 MP at 30 fps is not shown over the rev 1.1 USB 3.1 Gen 1 link. The ceiling is about 23 fps (D).

**Head mass:** it reaches about 300 g only with three unproven swaps. 200 g is not reachable.

**Runtime:**
- A 3 h runtime needs 28.3 W or less, against 38.2 W today.
- The 15 W mode with a 5-token VLM answer gives 3.06 h (3.24 h with the OAK-FFC set).
- Its VLM path is 1,118-1,687 ms under assumed clock scaling, so it may fail R-AI-2. FM-20 decides.

**R-AI:** on the committed tree (sim 0.781 / 0.804), no evidenced package within $10k reaches R-AI-5 0.85.
- The best is one Picus 2 (LH-747041) + an enforced spoken confirmation + dropping the Entris II balance:
  - 0.836 alone, 0.839 with the OAK-FFC set;
  - 0.816-0.819 if compliance is 0.85 rather than 0.95.
- R-AI-8 stays at 0.859 or below unless a wrong-well channel is added, and none is evidenced.
- The recommended package (voice95 + pip1 + nobal + M3) scores 61.2 / 92.3 (+1.6 / +2.9) at a BOM of $8,623.90.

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

**F2. DisplayModule store products that could sit in the chain.** The catalogue `products.json` was read 2026-12-04 at about 22:43 UTC and re-read 2026-12-05. Prices are store prices. (R, high for the listed facts; every latency figure is unpublished)

| Product (handle; variant) | Price | In → out | Per-eye image? | Buffering | Mass / power | Fits DMGTX? |
|---|---|---|---|---|---|---|
| DM-ADTTR-028 (`display-adapter-for-hdmi-to-lvds-1`; "for Double Screen") | $149 ($99 single). A custom dual-link build is not priced. | Micro-HDMI → 2x LVDS. PDF sec. 1.3 says "type-c" (`CONFLICT`). 1920x1080. Listed panel: DM-OLEDC070-661, "4-Lane Data RXIN0± to RXIN3± 1-Lane Clock CLKIN±" per screen [4]. | not published. A side-by-side split of a 1920x1080 input would give at most 960x1080 per eye (D). | not published | Mass not published (store grams 0). 2 W typ. Needs a 5 V supply of at least 800 mA; the J401's HDMI 5 V current is not published, so plan a separate lead. | **no, as listed**: single-link 1 clock + 4 data pairs at 1920x1080 against 2 clock + 10 data pairs at 1920x1200 (F1). Custom build only (B-53). |
| DM-ADTTR-019 (rev 1, HDMI → USB-C DP Alt + PD) | $99 | HDMI → USB-C | n/a | not published | 18 g (Shopify grams, which may be a shipping weight; `UNVERIFIED`) | feeds the quote-only board |
| USB-C binocular eval board (DMGTX FAQ) | quote only (rev 1 proxy $701) | USB-C DP Alt → 2x LVDS | "one board drives both modules"; mode not published | not published | not published (20 g `ASSUMED`) | yes (the vendor's own board) |
| DM-ADTTR-016 (`display-adapter-driver-board-for-hdmi-to-mipi-dsi-single-screen-or-dual-screen`) | $109 ($99 single) | HDMI → 2x MIPI DSI (Toshiba TC358870, max "4086*2160") | **yes**: "Double screen switching between divided display and display same content" | not published | 24 g (Shopify grams, `UNVERIFIED`); 500 mA typ | **no**: MIPI out |
| DM-ADTTR-041 (`type-c-to-mipi-adapter-for-micro-oled`; variant "for 0.5 in Micro Display") | $299 | USB-C → MIPI. PDF: 2D ≤ 1600x1200@60, 3D ≤ 3200x1200@60. Store page: 2D up to 2560x2560@60, 3D up to 3840x1920@75. These are a `CONFLICT`. | **yes**: "3D mode: Input content is divided into left and right parts". Per eye 1600x1200 on the PDF basis (below the panel), 1920x1920 on the store basis. | not published | not published | **no**: MIPI out |
| DMRXHMA/HMB/HRA/HRB HDMI micro driver | $199 each | Micro-HDMI → FPC | not published | not published | not published | panels not listed |

Sources: [3]-[8]. The LT7911B adapter page says "LVDS, eDP, and HDMI interface requirements can be discussed as custom display solution requests" [9]. The custom route is the quote in F5.

**F3. Ranked display-chain configurations for 2x DMGTX0068WUNA.** (D)

Every MTP below is itemised as IMU 5 ms + render 16.7 ms + half scan-out 8.3 ms + 16.7 ms per buffered frame, which are the design's own §6 items. The 30.0 ms zero-buffer figure is a floor: it has zero converter, VIO and compositor time (`ASSUMED`). The rev 1.1 `tracking.motion_to_photon_ms` note cites a measured DK2 chain at 44.6-47.05 ms.

| Rank | Configuration | Input / per-eye image | Interface match | Buffering → MTP | R-DSP-7 (constant-rate) | Price | Mass (head) | Power |
|---|---|---|---|---|---|---|---|---|
| 1 | J401 HDMI → **custom dual-link build of DM-ADTTR-028** → 2x LVDS | HDMI. As listed only 1920x1080. A 3840x1200 side-by-side input and the per-eye mode are not published. | **no as listed**; custom build only (F2) | 0 frames: **30.0 ms** (floor). 1 frame: 46.7 ms. | **0.312°** (credit 0.987) / 0.504° | $149 if a custom build sells at the listed price (saves $651 against rev 1.1), plus an HDMI-to-Micro-HDMI cable and a 5 V lead (not priced) | not published (replaces the 20 g `ASSUMED` board) | 2 W typ board + 2 x 0.85 W panels = 3.7 W, against 6.2 W in rev 1.1 |
| 2 | J401 HDMI → DM-ADTTR-019 → USB-C binocular eval board → 2x LVDS (rev 1.1) | DP Alt over USB-C. Per eye: not published. | yes | 2 receivers. 1 frame: **46.7 ms**. 2 frames: 63.4 ms. | **0.504°** / 0.840° (credit 0.46) | $99 + quote ($701 proxy) = $800 | 20 g `ASSUMED` (+18 g DM-ADTTR-019 on the belt, Shopify grams) | 6.2 W (rev 1.1 item: 1.7 W panels + 2.0 W board proxy + 2.5 W DM-ADTTR-019 proxy, `UNVERIFIED`) |
| 3 | J401 HDMI → DM-ADTTR-016 (TC358870, divided) → 2x MIPI → [MIPI-to-LVDS bridge per eye, none found] → 2x LVDS | HDMI up to 4K. Per eye: **yes**. | **no** without a bridge | not published (+ bridge) | conditional: 0.312° if the board and bridge hold no frame (floor), 0.504° at 1 frame, 0.840° at 2 | $109 + bridges (not found) | 24 g (`UNVERIFIED`) + bridges | 5 V x 500 mA typ = 2.5 W typ (D) + bridges |
| 4 | J401 HDMI → DM-ADTTR-019 → DM-ADTTR-041 (3D split) → MIPI → [bridge] → LVDS | USB-C. Per eye: **yes** (3D mode), at 1600x1200 on the PDF basis, below the panel (1920x1920 on the store basis, `CONFLICT`). | **no** | not published (two boards + bridge) | conditional: 0.312° at 0 frames (floor), 0.504° at 1, 0.840° at 2 | $99 + $299 + bridges | not published | not published |

Modifiers that apply to rank 1 or 2:
- **Late warp.** Monado has a rotation-only "3dof timewarp" to the scan-out poses [10]. Its NVIDIA direct-mode display timing "hasn't been tested on nVidia and may be broken" [11]. Warp time is 3 ms, `ASSUMED`.
  - With 0 buffers, MTP is 5 + 3 + 8.3 = 16.3 ms, giving **0.262°**.
  - With 1 buffer, MTP is 33.0 ms, giving 0.335°.
- **120 Hz drive.** This exists only as a datasheet power column (F1), and no driver offers it.
  - With 0 buffers, MTP is 17.5 ms, giving 0.263°.
  - With 1 buffer, MTP is 25.8 ms, giving **0.288°**.

**F4. Registration recomputed with `calc.metrics.registration_err`.** Inputs: pose 0.20°, calib 0.16°, 30°/s; the error floor is 0.256°. (D)

| Case | MTP (ms) | Constant-rate residual 0.133 x t/20 (design §6) | Constant-acceleration 0.052 x (t/20)² | Constant ratio 0.133 (linear error growth, Gul 2020 [12] p.7 Fig. 9) |
|---|---|---|---|---|
| 60 Hz, 0 buffers (floor, `ASSUMED`) | 30.0 | 0.312 | 0.277 | 0.283 |
| 60 Hz, 1 buffer (rev 1.1) | 46.7 | **0.504** | 0.472 | 0.316 |
| 60 Hz, 2 buffers | 63.4 | 0.840 | 1.025 | 0.359 |
| Late warp, 0 buffers | 16.3 | **0.262** | 0.257 | 0.264 |
| Late warp, 1 buffer | 33.0 | 0.335 | 0.292 | 0.288 |
| 120 Hz, 1 buffer | 25.8 | **0.288** | 0.265 | 0.276 |
| Break-even MTP for 0.3° | | 28.0 | 34.2 | 39.2 |

- Gul et al. observe that "both position error and angular error increase linearly with increasing LAT" [12]. That supports a constant residual *ratio*, which is far more forgiving than the design's constant-rate scaling. This is a `CONFLICT` in the residual model that FM-5 settles.
- Scorer deltas for R-DSP-7 (weight 8; today's grade 0.5):

  | Case | Score | Claimed |
  |---|---|---|
  | 0 buffers at the 30.0 ms floor, leaf `ASSUMED` (honest today; grade 0.375) | +0.2 | +1.3 |
  | 0 buffers, if FM-5 measures 30.0 ms | +0.8 | +1.3 |
  | Late warp 0 buffers: `ASSUMED` / after FM-5 | +0.2 / +0.8 | +1.4 |
  | 120 Hz with 1 buffer (`UNVERIFIED` leaf) | +0.8 | +1.4 |
  | 2 buffers | −1.4 | −2.2 |

**F5. Verdict on kill fact a6: NARROWED.** (R/D, medium)
- Resolved:
  - Every chain needs an HDMI receiver (F1).
  - No listed DisplayModule board both outputs LVDS that matches the ECX343 and documents a per-eye mode (F2).
  - A mirror-only board fails R-DSP-7 at about 1.0° per eye (design §6), so a per-eye mode is still a purchase condition.
  - Even a zero-buffer 60 Hz chain at its floor misses 0.3° under the design's residual model. The rev 2 chain therefore needs one of:
    - a late warp;
    - 120 Hz;
    - the constant-ratio residual (FM-5).
- Remaining tests:
  1. the B-53 quote answers (below);
  2. **FM-5**: a photodiode MTP measurement with prediction off, fitting the constant-rate, constant-acceleration and constant-ratio models, plus a stereo-camera disparity check of the per-eye image.

**Quote request to DisplayModule (B-53), ready to send:**

> Subject: Quote request, binocular driver for 2x DMGTX0068WUNA (0.68 in micro-OLED, 1920x1200, LVDS)
>
> We plan to buy two DMGTX0068WUNA waveguide modules for a binocular AR prototype driven from a Jetson host whose only video output is HDMI 2.1. Please quote a driver solution and answer each point:
> 1. **Per-eye mode.** Can one board accept a 3840x1200 side-by-side (or 2x 1920x1200 two-input) signal at 60 Hz and send the left half to one module and the right half to the other? A mode that mirrors one image to both eyes does not work for us.
> 2. **Input and link.** Is HDMI input possible? Alternatively, is the USB-C (DP Alt) board in the DMGTX FAQ the only option? The DM-ADTTR-028 HDMI-to-dual-LVDS adapter lists the DM-OLEDC070-661 panel (1920x1080, 4 data pairs + 1 clock pair per screen). Can a custom build of it output **dual-link LVDS per screen (2 clock + 10 data pairs, 1.8 V, 1920x1200)** for two DMGTX0068WUNA (ECX343)? If so, with which cable, firmware and price?
> 3. **Buffering and latency.** Does the board buffer whole frames (how many) or pass lines through? What is the delay from the last input line of a frame to the start of panel scan-out?
> 4. **Refresh.** Does the module or board support 120 Hz (the datasheet power table has a "120Hz Drive" column)?
> 5. **ECX343 support:** confirmation that the board's firmware and FPC match the DMGTX0068WUNA panel.
> 6. **Price** for 1 board (and for 2 modules + 1 board), and the **lead time**.
> 7. **Mass** of the board (and cable), and its **power** draw and supply voltage with two modules at about 700 nits to the eye. Can it be powered from the HDMI 5 V line, or does it need a separate 5 V supply?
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
| 1 | **Luxonis OAK-FFC 4P + 2x OAK-FFC-OV9282 + OAK-FFC-IMX378 AF** | 16.84 (4056 px / 69°) | 100 mm (Luxonis AF) [19]. The docs list one IMX378 variant, Focus Auto [21]. A fixed-focus module focuses only from 50 cm and must not be ordered. | 30 sensor maximum (12 MP) [20]. Not shown over the rev 1.1 USB 3.1 Gen 1 link (about 23 fps ceiling, D, below). | board 41 g [21]; modules not published | 2.5-3 W base [21] (the OAK-D Pro datasheet gives 4 W min / 6 W typ for a unit with the same chips) | $209 + 2 x $59.99 + $84.99 = $413.97. The OV9282 price is E. The IMX378 AF price is `ASSUMED`: the $84.99 extract names an FF variant, and a $79.99 extract gives $408.97. | none | **yes** |
| 2 | **Luxonis OAK-D Pro AF** | 17.61 (4056 / 66°) [22] | 100 mm [19]. Datasheet: "Auto Focus 8cm - ∞" [23] (`CONFLICT`; 100 mm kept). | 30 [20]; same link limit | 91 g (E) | 6 W typ, 7.5 W max (datasheet); docs: up to 15 W (`CONFLICT`) [22], [23] | $429 (E) | **940 nm flood LED (IEC 62471:2006) + Class 1 dot projector** [23] | **yes** |
| 3 | Luxonis OAK-D S2 AF | 17.61 [24] | 100 mm | 30 | 91 g vs 72 g (E, `CONFLICT`) | 2.5-3 W base [24] | about $329 (E) | none [24] | yes |
| 4 | Arducam B0471 USB3 IMX519 UVC | 20.52 (4656 / 65°) [17] | not published | 9 [17] | not published | 1.48 W max [17] | $129.99 (E) | none | no: camera only, the OAK-D SR stays |
| 5 | Arducam B0474 USB3 IMX708 UVC | 20.0 (4608 px `UNVERIFIED` / 66°) | not published | not published | not published | 1.36 W max [17] | $144.99 (E) | none | no |
| — | Arducam B0459 USB3 IMX477 M12 | **15.49: fails** | manual | 10 | — | 1.31 W | — | none | no |

- **Link bandwidth (D).** Uncompressed 12 MP NV12 at 30 fps is 4056 x 3040 x 1.5 B x 30 = 4.44 Gb/s. Two 1280x800 OV9282 streams add about 0.49 Gb/s.
  - The rev 1.1 OAK link adapter is USB 3.1 Gen 1 (`data/hifi-parts.yaml#startech-usb31caadp.usb_gen`, `UNVERIFIED`). Its payload is 4.0 Gb/s, so the full-resolution ceiling is about 23 fps before protocol overhead.
  - Ways to reach 30 fps:
    - a USB Gen 2 head-to-belt path (the 4P lists "up to 10 Gbps" [21]);
    - on-device encoding (listed only to "4K/30FPS" [21]);
    - a crop.
  - FM-20 measures the frame rate at the Jetson.
- **Latency (D).** If 30 fps holds, the design's capture and vote items (111.1 ms each at 9 fps) become 33.3 ms.
  - R-AI-1 moves from 478.7 ms to 323.1 ms against 250 ms, or about 253 ms if the frame transfer also scaled. The USB transfer is `ASSUMED` until FM-10.
  - R-AI-2 moves from 1,183.5 to 1,105.7 ms.
  - In the scorer the 33.3 ms leaves are tagged `ASSUMED: FM-20`.
- **BOM (D).** The rev 1.1 lines that the OAK swap removes:

  | Line | Price |
  |---|---|
  | OAK-D SR | $329 |
  | B0371 | $24.99 |
  | LAN kit | $69.20 |
  | Monoprice Cat6 patch cable | $7.33 |
  | **Total** | **$430.52** |

  - The FFC set saves $16.55 ($21.55 at $79.99). That excludes unpriced extras, all `ASSUMED`: FFC cables, a printed enclosure, a 5 V lead and a ChArUco calibration print.
  - The OAK-D Pro saves $1.52.
- **Other costs of the OAK swap:** the OAK stereo pairs have a 75 mm baseline (OAK-D Pro/S2) or are freely placed (FFC). The Pro's MinZ is about 20 cm at 400P with extended disparity [22], against the OAK-D SR's 10 cm. R-SNS-1 drops from 20.2 to 16.8 px, which still passes ≥ 16.

**F8. Verdict on kill fact g2b: NARROWED.** (R/D, medium-high)
- **Path A (recommended).** JetPack 7.2 (L4T 39.2.0) with a USB world camera, so no CSI driver is needed.
  - The Seeed J401 image and TensorRT-Edge-LLM "Official" support both exist [1], [16].
  - The published Qwen3-VL-4B figures were measured on JetPack 7.2 [15].
  - The USB route moves the risk to link bandwidth (F7). 12 MP at 30 fps is not shown on the rev 1.1 Gen 1 link.
- **Path B.** JetPack 6.2 with the CSI IMX519.
  - The driver is ticked for L4T 36.4.3 [13].
  - TensorRT-Edge-LLM is only "Compatible" (v0.10.0) [14].
  - No JetPack 6 latency is published, and the IMX519 on the J401 device tree is unknown.
- The CSI IMX519 on JetPack 7.2 (39.2.0) is unconfirmed by Arducam. It is supported on 39.2.1, for which Seeed lists no J401 image.
- **Remaining test (FM-20):**
  1. Flash the J401 JetPack 7.2 image.
  2. Install DepthAI (or open the UVC camera) and stream 4056x3040 at 30 fps over the chosen USB path.
  3. At the same time, run Qwen3-VL-4B with the real prompt at the chosen power mode.
  4. Pass if the VLM path is ≤ 1.5 s and the camera holds its frame rate at the Jetson.

### Part C: head mass and runtime

**F9. Head mass (R-WER-1).** Today's head mass is 380 g; credit = (400 − m)/200. Each gram saved is worth +0.0083 score at grade 0.333. (D; masses R or E as marked)

| Option | Δ g | Head mass | Credit | Score / claimed (scorer) | Cost | Evidence |
|---|---|---|---|---|---|---|
| M1: DMGTX at 19.5 g each (datasheet text) | −11 | 369 | 0.155 | +0.1 / +0.2 | $0 | `CONFLICT` within the datasheet [2]; FM-2 weighs it |
| M2: 3M GoggleGear 500 instead of the Uvex Stealth OTG | −47 (−19 if the Uvex is 68 g, its own `CONFLICT`) | 333 (361) | 0.335 | +0.4 / +0.8 | price not found (Uvex line removed) | 49 g (1.8 oz) from a spec-sheet extract (E). Z87.1-2020 impact-rated only in a distributor extract (`UNVERIFIED`). **Not an OTG model.** Needs a Z87.1 marking read on a primary page and FM-1 clearance before adoption. |
| M3: OAK-FFC 4P set instead of the OAK-D SR + IMX519/LAN | −46 + modules | 334-358 (modules 0-24 g) | 0.21-0.33 | Mass only: +0.2 to +0.4 / +0.4 to +0.8. With its camera, latency and power effects: +0.5 / +0.9 (24 g modules), +0.6 / +1.1 (12 g). | −$16.55 (F7) + unpriced extras | board 41 g (R) [21]; module masses not published (FM-2) |
| M1 + M2 + M3 (modules + cables ≤ 24 g) | −80 | **300** | 0.50 | +1.0 / +1.9 | as above + goggle | three unproven items |
| OAK-D Pro AF instead of the OAK-D SR + IMX519/LAN | +4 | 384 | 0.08 | 0.0 / −0.1 (formula) | −$1.52 (E) | 91 g (E) |
| Outside-in tracking (fixed camera; scout) with M1 + M2 | −130 | 250 | 0.75 | about +1.1 (formula) | not costed | R-DSP-7 pose error for outside-in head tracking not published; not recommended |

**≤ 200 g is not reachable from sourced masses** in this architecture. After M1 to M3 the remaining items are:
- frame 60 g, cables 20 g and driver board 20 g, all `ASSUMED`;
- lenses 12 g (derived);
- headset 35 g. The scout found no lighter boom-mic headset.

The scout's 200 g path also needs three more cuts, all `ASSUMED`:
- the driver board moved off the head (−20 g);
- the frame cut to 40 g (−20 g);
- the cables cut to 10 g (−10 g).

**F10. Runtime (R-WER-2) and the VLM latency each power mode costs (R-AI-2 ≤ 1,500 ms).** (D, from R and `UNVERIFIED` inputs)

- **Load.** The rev 1.1 load is 38.2 W:

  | Item | W |
  |---|---|
  | Compute | 25 |
  | Displays and driver | 6.2 |
  | Radios | 2.0 |
  | OAK-D SR | 3.5 |
  | World camera | 1.5 |

  At 99.75 Wh × 0.85 (`ASSUMED`, FM-8) that gives 2.22 h. A 3 h runtime needs a load of 28.26 W or less.
- **Clocks.** The Orin NX 16GB GPU runs at 918 MHz original and 1173 MHz Super, and the Orin Nano 8GB at 625 / 1020 MHz (NVIDIA Super-mode post, Table 2 [25]).
- **Power-mode caps.** A third-party copy of nvpmodel.conf [26] gives:

  | Mode | TPCs | GPU clock | Memory (EMC) |
  |---|---|---|---|
  | 25 W | 4 | 408 MHz | uncapped |
  | 15 W | 2 | 612 MHz | uncapped |
  | 10 W | 2 | 612 MHz | capped at 2133 MHz |

  - All of these are `UNVERIFIED`.
  - The file is NVIDIA's MAXN SUPER flashing config (ID 0 MAXN_SUPER, ID 4 40W at 1173 MHz) with three non-NVIDIA modes added (IDs 5-7, DEFAULT=5).
  - Seeed says MAXN SUPER must not run on the J401. The non-Super config in Seeed's image was not read.
- **Benchmark clocks.** The TensorRT-Edge-LLM benchmark states no power mode [15].
  - The Orin Nano 8GB / Orin NX ratios on its Qwen3-VL-2B rows are 1.83x ViT, 1.79x prefill and 1.62x decode.
  - These lie above NVIDIA's own measured ViT ratios for Nano-original against NX-original (1.41-1.72x over seven ViTs). They lie inside Nano-original against NX-Super (1.66-2.13x) [25] Tables 12 and 14.
  - So they favour the Super basis. **The design's 1,183.5 ms at 25 W uses benchmark clocks and is optimistic.**
- **Scaling model (`ASSUMED`).** ViT and prefill time are taken as linear in 1 / (active TPCs × GPU MHz). This is an upper bound on the slowdown:
  - NVIDIA's Table 14 shows Orin NX 16GB ViT Super gains of only 1.10-1.25x for a 1.278x clock [25].
  - arXiv 2412.15352 Table III (Orin NX 16GB, Pythia-1.4b, 4-bit column) measured 1.56x at 25 W, 1.90x at 15 W and 1.92x at 10 W against MAXN. The unquantized column gives 2.12x / 2.30x / 2.43x [27]. The model predicts 2.25x and 3.0x.
  - Decode left unscaled is a lower bound (`CONFLICT`).
- The Orin NX draws 14.1-14.8 W in 15 W mode during VLM inference, and output tokens dominate latency (arXiv 2607.09520) [28].

| Option | Load | Runtime / bank | VLM path (ms), MAXN basis / Super basis | Score / claimed (scorer) |
|---|---|---|---|---|
| 25 W, rev 1.1 leaves | 38.2 W | 2.22 h | 1,183.5 (benchmark clocks) | 0 |
| 25 W, honest latency | 38.2 W | 2.22 h | 1,551.7 / 1,735.9 | −1.2 / −0.1 (Super basis) |
| P2: OAK-D SR depth off only | 37.7 W | 2.25 h | unchanged | +0.1 / +0.1 |
| P1: 15 W, 20-token answer | 28.2 W | 3.01 h | 1,772.7 / **2,018.2** | −0.8 / +0.6 |
| **P1d: 15 W + 5-token answer cap + depth off** | 27.7 W | **3.06 h** | Decode unscaled: 1,299.5 / **1,545.0**. Decode × 1.90: 1,441.9 / 1,687.4. All parts × 1.90: 1,118.5. | −0.5 / +1.0 (Super basis; MAXN basis the same; decode-scaled −0.5 / +0.9) |
| P1d with M3 | 26.2 W | 3.24 h | 1,467.2 (Super basis, 30 fps capture) | −0.1 / +1.7 |
| P3: 10 W + 5-token cap | 23.2 W | 3.66 h | 1,623.9 (Super basis, decode × 3200/2133) | −0.9 / +0.9 |
| D1 power only (DM-ADTTR-019 proxy dropped) | 35.7 W | 2.38 h | unchanged | +0.1 / +0.2 |
| M3 power at 25 W | 36.2 W | 2.34 h | 1,105.7 | inside M3's +0.5 / +0.9 |
| Bigger bank | — | ≤ 2.23 h at 38.2 W | — | none: the FAA 100 Wh cap [29] |

Notes on the table:
- **P1d score.** The 15 W rows lose score because the per-mode VLM leaves are `ASSUMED`: R-AI-2 grade falls from 0.667 to 0.333 while its credit stays about 1 (0.987 at 1,545 ms). The claimed score rises from R-WER-2.
  - Against the honest 25 W row, P1d is +0.7.
  - On the Super basis P1d fails R-AI-2 by 45-187 ms. On the MAXN or uniform-1.90x basis it passes.
  - FM-20 decides, so P1d is not in the recommended package.
- **Fast path.** The fast path (YOLO 6.41 ms, OCR 130 ms) also slows in the 15 W mode, by an unpublished factor. R-AI-1 is not re-derived here.
- **Simulator.** The simulator is insensitive to the VLM latency change. In the same scratch copy, P1d gave 0.780 / 0.804 and P3 gave 0.780 / 0.804, against 0.781 / 0.804.

### Part D: R-AI-5 (0.781 → 0.85) and R-AI-8 (0.804 → 0.9) on the committed rev 1.1 tree

**F11. Connected electronic pipette: Sartorius Picus 2 is the only one found with a third-party-usable live interface.** (R unless marked)
- Interface:
  - It connects "both wireless via Bluetooth and wired with USB" [30].
  - It "can receive commands / instructions from an external system and report back completed actions" [31].
  - In semi-automated mode "the pipette waits for user input to complete the commands" [30].
  - Integration documentation is given on request [30].
  - A third-party open driver (MIT licence per its pyproject.toml [36]) speaks line-based JSON over USB-CDC or Bluetooth SPP at 230,400 baud. It drives a host-commanded Protocol mode with aspirate / dispense / blow-out commands in µL [32]. Because it is third-party, it is `UNVERIFIED` as a protocol spec.
- **Mode the design must use:** every source describes host-commanded operation (commands in, completed actions out).
  - No source shows the pipette reporting a volume the user set by hand (`UNVERIFIED`; the vendor API Integration Manual was not read; FM-12).
  - So the assistant must send the step volume and wait for the completed-action report. The simulator's connected-tool reading stands in for that.
  - This is not a gravimetric check.
- Hardware:
  - "only 100 grams" for the 1,000 µL model; a battery lasts a full working day [31].
  - It is hand-held, not head-worn.
- Ranges: LH-747041 covers 5-120 µL and LH-747101 covers 100-5,000 µL. The Sartorius 2024 US "Sugg. List" is $1,150.00 each [33].
  - The LH-747101 price is stale: no 2026 listing was read.
  - 2026 listings of sister SKUs are higher.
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

**F12. IR-fiducial well tracking: no published accuracy meets the 1.6 mm per-event bound.** (R; D for σ)
- **Primary evidence.** The only published tool-tip-to-target figure in the repo is 2.45 mm per event (STTAR: retro-reflective markers on a HoloLens 2 depth camera; `data/perception-channels.yaml#chan-well-marker-tool`, 2.89 simulator-equivalent). It is already above the 1.6 mm bound, and it is what rev 1.1 uses (`well.sigma_mm` 2.89, alerts off).
- **Tracker-only figures.** Source: von Haxthausen et al. 2022 [34], Table 1. These are retro-reflective markers on the HoloLens 2 depth camera, measured against an NDI Polaris reference.

  | Setting (with Kalman filter) | Median translation error | Median rotation error |
  |---|---|---|
  | Static | 1.98 mm | 1.81° |
  | Dynamic | 2.81 mm | 1.70° |

  The dynamic case has a maximum of 16.15 mm and an RMS of 3.76 mm.
- Per-axis σ = median / 1.538 gives 1.29 mm (static) and 1.83 mm (dynamic).
  - The simulator-equivalent σ, by the `chan-well-marker-tool` method, is 1.725 mm and 2.306 mm.
  - The 1.6 mm bound maps to 2.069 mm.
- **The tip is not the marker** (secondary, `ASSUMED`). At a 100 mm marker-to-tip lever arm, 1.7-1.8° adds about 3.0-3.2 mm.
- The OAK-D Pro (F7) is the only candidate with a head-worn IR illuminator. Its marker accuracy is not published (FM-18).

**F13. IEC 62471 exempt-group screen of the OAK-D Pro flood LED.** (R for the vendor facts, D/`ASSUMED` for the irradiance)
- Vendor facts:
  - The flood LED is 940 nm SFH 4725AS, FOI 80°, "Compliance IEC 62471:2006" (no risk group stated) [23].
  - Power is "up to 1W", and the emitters are "disabled by default" [22].
  - The dot projector is Class 1 to IEC 60825-1:2014 [23]. Under Laser Safety, the docs add: "No magnifying optical elements, such as eye loupes and magnifiers, are allowed" [22]. Loupes and magnifiers are common at both benches.
- **Screen.** Assume 1 W of optical output spread at uniform intensity over the 80° cone. Both the output and the uniform spread are `ASSUMED`.
  - The cone's solid angle is Ω = 2π(1 − cos 40°) = 1.470 sr, so I = 0.680 W/sr.
  - On-axis E_IR is 68.0 W/m² at 100 mm, 17.0 at 200 mm and 7.6 at 300 mm.
  - The 100 W/m² exempt limit for t ≥ 1000 s (`data/optics-components-diy.yaml#iec-62471-exempt-ir-eye-limit.e_ir_exempt_w_m2`) is met beyond about 82 mm.
  - The first pass divided by the lit disk area instead of the solid angle. That gave 45 / 5 W/m² and 67 mm, which understated irradiance about 1.5x. It is corrected here.
- The LED faces away from the wearer, so the nearest eye is a bystander's.
- The retinal-thermal (weak visual stimulus) check needs the SFH 4725AS radiance and source size. They were not read.
- **Verdict:** plausibly exempt at bench distances, **not shown**. On the head-worn unit the flood and the dot projector stay disabled until an exempt-group assessment with the SFH 4725AS radiance is shown (CYCLE.md safety invariants).

**F14. Scratch simulations (300 runs, seed 7) on the committed rev 1.1 tree.** (D, high for the method, medium for transfer to eval)
- Method:
  1. Copy the committed tree (HEAD 3d1d219) to a scratch directory.
  2. Edit the copy's `designs/hifi/params.yaml`. For scorer runs, also edit `designs/hifi/bom.csv`, adding or removing the BOM lines the option changes.
  3. Run `python3 -m assistant.sim.run --tier hifi --runs 300 --seed 7` with a private `ARGLASSES_OUT`. Then score with `eval.score.score_tier`.
  4. Compare with the unmodified files in the same copy.
- Files (sha256):

  | File | sha256 |
  |---|---|
  | assistant/engine.py | 43469db59f4eec147ef57d2e43c84be6d943cf42a120f38a7bc1f1e2f1e7b148 |
  | assistant/sim/perception.py | 3adf5c951e30f7b5aab4c529ca28af1265f1410c3c56ecefdc179ee62d3bffc2 |
  | assistant/sim/run.py | a1a9436986d8b5daab671cebb7db97a83b50827a8b1049b3ddf352657478e611 |
  | assistant/sim/trace.py | 54df5c725d54d59cc19e70f9bc363dda680423fc3c2216d2fffe71f8575859a2 |
  | assistant/sim/__init__.py | e3b0c442… (empty) |
  | assistant/sim/model.yaml | 9c4daa02f3ef2974f0269d53bdc1a4581f7749ffbd5fc003def774b373a6e68a |
  | designs/hifi/params.yaml | 1ed4791e41888b1f3a48a4015b86f724a0b8c41a1c054b2266a708de3045452f |
  | designs/hifi/bom.csv | 26e3c67c78461d1fb2adba2e9a2fda046e70d1cf59392894dbc7da4f79038d70 |

- **Superseded runs.** The worker's first-pass runs used earlier simulator code and the rev 1 params, with the ME203E balance and a base of 0.794 / 0.816. Every number from them is superseded. They are kept only as `superseded_first_pass` in `data/hifi-rev2-options.yaml#rev2-sim-r-ai-options`.
- **Committed `eval/`.** `eval/sim_hifi.json` still shows cycle 1's 0.802 / 0.826. The integrator's re-run replaces it. The scratch base 0.781 / 0.804 is the committed-tree value: 0.774 / 0.798 before the bench-to-model `model.yaml`.
- **Picus entries.** They cite the new records with no explicit range, so the simulator takes `pipette_volume_range` from `data/hifi-rev2-options.yaml`.
- **Noise.** Each variant is one seed. Tier-level differences under about 0.01, for example nobal −0.006, M3 −0.008 and pip2 against pip1 +0.001, are not resolved. Per-mode differences of about ±0.05 are run-to-run noise.

| Variant (params change) | recall | CBC (R-AI-5) | protected (R-AI-8) | FA/h | asks/h | BOM | Score / claimed (scorer) |
|---|---|---|---|---|---|---|---|
| base (rev 1.1) | 0.852 | 0.781 | 0.804 | 0.60 | 3.51 | $9,414.35 | 59.6 / 89.4 |
| pip2: Picus 2 LH-747041 + LH-747101 | 0.853 | 0.799 | 0.818 | 0.60 | 2.79 | $11,734.35 (over) | not run |
| pip1: LH-747041 only (5-120 µL) | 0.859 | 0.798 | 0.818 | 0.61 | 2.97 | $10,584.35 (over) | not run |
| voice95: enforced spoken confirmation, compliance 0.74 → 0.95 | 0.878 | 0.821 | 0.846 | 0.60 | 3.93 | $9,414.35 | 60.4 / 90.8 |
| voice85: compliance 0.85 (sensitivity, `ASSUMED`) | 0.868 | 0.804 | 0.828 | 0.60 | 3.75 | $9,414.35 | not run |
| nobal: Entris II balance and its USB-RS232 converter removed | 0.850 | 0.775 | 0.799 | 0.60 | 3.77 | $7,470.45 | not run |
| pip1 + nobal | 0.856 | 0.793 | 0.814 | 0.61 | 3.25 | $8,640.45 | 59.9 / 89.8 |
| pip2 + nobal | 0.850 | 0.793 | 0.813 | 0.61 | 3.06 | $9,790.45 | not run |
| pip1 + voice95, balance kept | 0.882 | 0.839 | 0.860 | 0.61 | 3.27 | $10,584.35 | 29.6 / 44.8 (R-BUD-1 hard fail) |
| pip2 + voice95, balance kept | 0.875 | 0.837 | 0.857 | 0.60 | 3.10 | $11,734.35 | over budget |
| **pip1 + nobal + voice95** | 0.879 | **0.836** | **0.858** | 0.61 | 3.55 | $8,640.45 | **60.6 / 91.2** |
| pip1 + nobal + voice85 | 0.869 | 0.816 | 0.837 | 0.61 | 3.43 | $8,640.45 | 60.2 / 90.5 |
| pip2 + nobal + voice95 | 0.873 | 0.834 | 0.855 | 0.61 | 3.37 | $9,790.45 | 60.4 / 91.0 |
| pip2 + nobal + voice85 | 0.864 | 0.816 | 0.837 | 0.61 | 3.25 | $9,790.45 | not run |
| M3 alone (OAK-FFC set, 24 g modules) | 0.852 | 0.773 | 0.797 | 0.59 | 3.62 | $9,397.80 | 60.1 / 90.3 |
| **Package: voice95 + pip1 + nobal + M3** | 0.882 | **0.839** | **0.859** | 0.60 | 3.70 | $8,623.90 | **61.2 / 92.3** |
| Package with voice85 | 0.873 | 0.819 | 0.838 | 0.60 | 3.58 | $8,623.90 | 60.8 / 91.7 |
| wellA: IR static, sim σ 1.725, alerts on | 0.872 | 0.809 | 0.832 | 0.63 | 3.30 | marker cost `ASSUMED` | not run (unevidenced) |
| wellB: IR dynamic, sim σ 2.306, alerts on | 0.873 | 0.813 | 0.837 | **1.20** | 3.31 | — | fails R-AI-6 ≤ 1.0 |
| wellC: 1.6 mm bound, sim σ 2.069, alerts on | 0.873 | 0.810 | 0.833 | 0.80 | 3.23 | — | not run (unevidenced) |
| pip2 + nobal + wellC | 0.874 | 0.820 | 0.841 | 0.80 | 2.81 | — | not run |
| pip2 + voice95 + wellC | 0.898 | 0.865 | 0.886 | 0.80 | 2.87 | over | not run |
| pip2 + nobal + voice95 + wellA | 0.897 | 0.862 | 0.883 | 0.62 | 3.09 | — | not run |
| pip2 + nobal + voice95 + wellB | 0.899 | 0.866 | 0.886 | 1.20 | 3.03 | — | fails R-AI-6 |
| pip2 + nobal + voice95 + wellC | 0.895 | 0.860 | 0.882 | 0.80 | 3.11 | — | not run |

Mode-level results (base → variant):
- **pip1** (package run): WL-1 vol_primer_f 0.580 → 1.000, WL-2 vol_t1 0.710 → 0.985, WL-2 vol_t3 0.589 → 0.978. WL-1 vol_water (422 µL, outside 5-120 µL) went 0.554 → 0.518, which is noise.
- **voice95** lifts the omission modes:

  | Mode | Before | After |
  |---|---|---|
  | AM-1 seat_skipped | 0.554 | 0.692 |
  | AM-3 cap_skipped | 0.516 | 0.703 |
  | AM-4 tension_skipped_dn | 0.598 | 0.713 |
  | AM-4 travel_skipped | 0.590 | 0.730 |
  | WL-1 omit_seal | 0.490 | 0.706 |
  | WL-4 ph_skipped | 0.638 | 0.828 |

- After the package, the largest severity-weighted misses are:
  - WL-1 wrong_well_mm (0 protected) and wrong_well_tpl (0.40 → 0.50), as long as well alerts stay off;
  - the AM omissions (about 0.69-0.73 with voice95).
- R-AI-8 needs (0.9 − 0.858) × 123 severity units, about 5.2 units, in the scratch copy. Only the well channel came close.
- voice95 evidence:
  - The 0.95 figure is barcode-medication scanning on a ward where the scan was required (`data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`, derived).
  - In Dutch hospitals, workarounds occurred in 66% of administrations (same record).
  - It needs a UI that will not advance without the spoken confirmation. FM-17 measures the compliance actually reached.
  - voice85 is a sensitivity midpoint (`ASSUMED`), not a source.

**F15. Verdict for Part D.** (D)
- **R-AI-5 does not reach 0.85 with any evidenced package within $10,000** on the committed tree.
  - The best is pip1 + nobal + voice95 at 0.836, or 0.839 with M3. It falls to 0.816-0.819 if compliance is 0.85, and to 0.793 without the voice change.
  - Keeping the balance with pip1 + voice95 gives the same 0.839 at $10,584.35, a hard R-BUD-1 fail. It would fit only if a D1 custom build sells at the listed $149 and M3 holds ($9,916.80).
  - Only the well variants (0.860-0.866) cross 0.85, and they turn on wrong-well alerts at 1.29-1.6 mm per event. No source shows that for a head-worn tracker (F12).
- **R-AI-8 does not reach 0.9 with any variant run.**
  - The best evidenced is 0.858-0.859.
  - The well variants reach 0.882-0.886 and still fall short.
- Untested channels might add part of the missing 5.2 severity units:
  - a connected pH meter for WL-4 ph_skipped;
  - a step recogniser with higher recall for the AM omissions.

  They were not researched for lack of searches.

## Options across the four misses: cost, mass, power, metric, score delta

All score deltas are scorer runs against 59.6 / 89.4 on the committed tree unless marked.

| Miss | Option | Δ $ (BOM) | Δ head g | Δ power | Metric | Score / claimed |
|---|---|---|---|---|---|---|
| R-DSP-7 | D1: custom dual-link DM-ADTTR-028, zero-buffer, if B-53 confirms | −$651 only if sold at the listed $149 (not quoted), plus a cable and a 5 V lead (not priced) | ≈0 (unknown board mass replaces the 20 g `ASSUMED` board) | −2.5 W (the DM-ADTTR-019 proxy drops out) | 0.312° at the 30 ms floor (`ASSUMED`) | +0.2 / +1.3 while the MTP is `ASSUMED`; +0.8 / +1.3 after FM-5; power alone +0.1 / +0.2 |
| R-DSP-7 | D2: late warp on a zero-buffer chain | $0 | 0 | GPU pass, not measured | 0.262° | +0.2 / +1.4 while `ASSUMED`; +0.8 / +1.4 after FM-5 |
| R-DSP-7 | D3: 120 Hz drive, ≤ 1 buffer | unknown (quote) | 0 | panel IVCATH same in both columns [2] | 0.288° | +0.8 / +1.4 |
| R-DSP-7 | D0: rev 1.1 chain if it holds 2 frames | $0 | 0 | — | 0.840° | −1.4 / −2.2 |
| R-WER-1 | M1: 19.5 g engines | $0 | −11 | 0 | 369 g | +0.1 / +0.2 |
| R-WER-1 | M2: GoggleGear 500 | unknown (Uvex line removed) | −47 (−19) | 0 | 333 g | +0.4 / +0.8 |
| R-WER-1 | M3: OAK-FFC 4P set | −$16.55 (−$21.55) + unpriced extras | −46 to −22 | −2.0 W (3.0 against 3.5 + 1.5 on the docs basis; about equal on the datasheet basis) | 334-358 g; R-AI-1 323 ms; R-SNS-1 16.8 px | +0.5 / +0.9 (24 g modules) |
| R-WER-2 | P1d: 15 W + 5-token cap + depth off | $0 | 0 | −10.5 W | 3.06 h; VLM 1,118-1,687 ms | −0.5 / +1.0 |
| R-WER-2 | P1d with M3 | as M3 | as M3 | −12.0 W | 3.24 h; VLM 1,467 ms | −0.1 / +1.7 |
| R-WER-2 | P2: depth off only | $0 | 0 | −0.5 W | 2.25 h | +0.1 / +0.1 |
| R-WER-2 | P3: 10 W + cap | $0 | 0 | −15 W | 3.66 h; VLM 1,624 ms | −0.9 / +0.9 |
| R-AI-5/8 | voice95 (UI blocks advancing; FM-17) | $0 | 0 | 0 | 0.821 / 0.846 | +0.8 / +1.4 |
| R-AI-5/8 | pip1 + nobal | −$773.90 | 0 | 0 on the head (hand-held, battery) | 0.793 / 0.814 | +0.3 / +0.4 |
| R-AI-5/8 | pip2 + nobal | +$376.10 | 0 | 0 on the head | 0.793 / 0.813 | not run (no simulated gain over pip1) |
| R-AI-5/8 | IR well (OAK-D Pro AF + markers), if ≤ 1.6 mm | −$1.52 + markers (`ASSUMED`) | +4 | +1.0 W (6 W typ against 5 W) + LED duty | 0.809 / 0.832 (wellA) | not run (unevidenced; flood stays off, F13) |
| R-AI-5/8 | nobal alone (enabler) | −$1,943.90 | 0 | 0 | 0.775 / 0.799 | not run |

### Ranking within $10,000

The current margin is $585.65 on the committed BOM ($9,414.35).

1. **Free, positive:**
   - voice95: +0.8 / +1.4. It is conditional on a UI that blocks advancing; FM-17 measures it.
   - D2: +0.8 after FM-5 (+0.2 while `ASSUMED`). It needs a zero-buffer chain.
   - M1: +0.1, after FM-2.
   - P2: +0.1.
2. **Saves money:**
   - nobal: −$1,943.90, about −0.006 CBC (not resolved). It is the enabler for a Picus.
   - M3: −$16.55 and +0.5 / +0.9. It also resolves g2b path A and saves 2 W. Conditions:
     - USB bandwidth for 30 fps (FM-20);
     - the AF module price;
     - unpriced extras;
     - module masses (FM-2).
   - D1: −$651 and +0.2 (+0.8 after FM-5), only if a custom dual-link build sells at the listed price (B-53).
3. **Paid:**
   - pip1 ($1,170) with nobal: the package's R-AI-5 is +0.015 over voice95 alone, for a net BOM saving of $773.90.
   - pip2 adds $1,150 for no simulated gain (0.834 against 0.836).
   - The Picus pair fits only up to $2,546.10 in total with nobal and M3: $10,000 − (9,414.35 − 1,943.90 − 16.55).
     - At list level ($2,320) it fits: $9,773.90.
     - At Fisher-level prices ($3,449) it does not: $10,902.90, or $10,251.90 even with D1.
4. **Per gram:** every R-WER-1 option is linear at +0.0083 per gram saved, so the order is by grams: M2 (19-47), M3 (22-46), M1 (11).
5. **Not recommended now:**
   - P1d: −0.5 score. On the Super basis it fails R-AI-2 at 1,545-1,687 ms. Wait for FM-20.
   - The IR well option: unevidenced accuracy, +4 g, +1 W, and the flood stays off.
   - Outside-in tracking: R-DSP-7 effect unknown.
   - GoggleGear 500, until FM-1 and a primary Z87.1 marking.
   - Keeping the balance with a Picus: a hard budget fail.

**Recommended rev 2 package:** voice95 (conditional, FM-17) + pip1 + nobal + M3, plus the B-53 quote (D1/D2/D3 decided on the answer).
- **BOM:** $9,414.35 − 1,943.90 + 1,170 − 16.55 = **$8,623.90** (margin $1,376.10).
- **Scorer, run together: 61.2 / 92.3 (+1.6 / +2.9).**

  | Metric | Value |
  |---|---|
  | R-AI-5 | 0.839 |
  | R-AI-8 | 0.859 |
  | R-WER-1 | 358 g |
  | R-WER-2 | 2.34 h |
  | R-AI-1 | 323.1 ms (`ASSUMED` capture) |
  | R-AI-2 | 1,105.7 ms |
  | R-SNS-1 | 16.8 px |

- **With voice85:** 60.8 / 91.7 (CBC 0.819).
- **Neither reaches R-AI-5 0.85 or R-AI-8 0.9.**
- **Gated options:**
  - M1 only after FM-2 weighs the engines.
  - M2 only after FM-1 and a primary Z87.1 marking.
  - P1d only after FM-20 shows ≤ 1.5 s at 15 W. With M3 it would reach 3.24 h: −0.1 / +1.7 today, more once the per-mode leaves are measured.
- The display rows wait for the quote. D1 adds +0.2 / +1.3 at today's grade, or +0.8 / +1.3 after FM-5.

## Params leaves each recommended option changes (and what to cite)

- **voice95** (`ai.channels.voice.compliance`): 0.74 → 0.95, src `data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`.
  - The note must state that the UI blocks advancing until the spoken confirmation (FM-17).
  - It must also state that 0.85 gives R-AI-5 0.816-0.819.
- **pip1** (`connected_tools`): add one entry:
  - `ref_id: rev2-sartorius-picus-2-lh-747041`
  - `kinds: {v: [pipette_volume], src: data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041, tag: UNVERIFIED}`
  - The simulator reads `...#rev2-sartorius-picus-2-lh-747041.pipette_volume_range` [5, 120].
  - The note must say the design uses the host-commanded mode: the assistant sends the step volume and the pipette reports the completed action. Passive reporting of a user-set volume is not shown (FM-12).
  - BOM line: $1,170, `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.price_usd` (`UNVERIFIED`).
  - `ai.channels.tool.p` (FM-12) now covers the Picus link too.
  - The optional pip2 entry is `rev2-sartorius-picus-2-lh-747101` (range [100, 5000], $1,150, a stale 2024 list).
- **nobal:**
  - Remove the `sartorius-entris-ii-bce323i-1s` entry from `connected_tools`.
  - Remove the Entris II ($1,920) and Seeed isolated USB-RS232 ($23.90) BOM lines.
  - Update the `radios_and_carrier` and `ai.channels.tool.p` notes that name them.
  - R-SNS-5 keeps 2 tools (NorTronic + Picus) against ≥ 2.
- **M3 (OAK-FFC 4P + 2x OV9282 + IMX378 AF):**
  - `mass.head`: replace `tracker_oak_d_sr` 72 and `world_camera_and_lan_adapter` 15 with:
    - `tracker_oak_ffc_4p` 41 (`data/hifi-rev2-options.yaml#rev2-luxonis-oak-ffc-4p.mass_g`);
    - `ffc_camera_modules_and_cables` (`ASSUMED: FM-2, weigh`).
  - Camera leaves, each cited to `#rev2-luxonis-oak-ffc-imx378`:

    | Leaf | Value | Spec |
    |---|---|---|
    | `camera.res_h_px` | 4056 | `.res_h_px` |
    | `camera.hfov_deg` | 69 | `.camera_hfov_deg` |
    | `camera.af` | true | `.camera_af` |
    | `camera.min_focus_mm` | 100 | `.camera_min_focus_mm` |
    | `camera.fps` | 30 | `.camera_fps`, tag `UNVERIFIED` (sensor maximum, not shown over USB 3.1 Gen 1) |
    | `camera.shutter` | rolling | `.shutter` |

  - `latency.fast.capture`, `latency.fast.vote` and `latency.vlm.capture`: 111.1 → 33.3, `ASSUMED: FM-20` (one frame at 30 fps if the USB path carries it).
  - `latency.fast.transfer` and `latency.vlm.transfer`: USB transfer, `ASSUMED: FM-10`.
  - `power.items`: remove `tracker_oak_d_sr` 3.5 and `world_camera_and_extension` 1.5. Add the tracker set at 3.0 (`#rev2-luxonis-oak-ffc-4p.power_w`). Note that on the OAK-D Pro datasheet basis (4 W min, 6 W typ for a unit with the same chips) the set would draw about today's 5 W.
  - BOM, remove: the OAK-D SR, B0371, LAN kit and Monoprice Cat6.
  - BOM, add:

    | Part | Price | price_src |
    |---|---|---|
    | 4P | $209 | `UNVERIFIED` |
    | 2x OV9282 | $59.99 each | `UNVERIFIED` |
    | IMX378 AF | $84.99 | `ASSUMED`: the AF price is not confirmed |

  - The IMX378 order note must say AF only.
  - Tracking: the OAK-D SR's 20 mm baseline becomes a freely placed FFC stereo pair, so MinZ depends on placement. `tracking.pose_err_deg` is unchanged (AprilTag-based). Add a ChArUco stereo calibration step.
- **M1:** `mass.head.optical_engines` 50 → 39, src `derived: 2 x 19.5 g (data/hifi-rev2-options.yaml#rev2-dmgtx0068wuna-interface.mass_g)`, tag CONFLICT. Only after FM-2.
- **P1d (only after FM-20):**
  - `power.items.compute` 25 → 15, src `data/sensing-compute-power.yaml#seeed-recomputer-j4012.power_modes_w`.
  - `latency.vlm.vit` and `latency.vlm.prefill` take the measured FM-20 values, or meanwhile `...#rev2-vlm-latency-per-power-mode.vit_ms_15w_super_basis` / `.prefill_ms_15w_super_basis` (`ASSUMED`).
  - `latency.vlm.decode` 630.9 → 157.7, `...#rev2-vlm-latency-per-power-mode.decode_ms_5_tokens` (`CONFLICT`, lower bound). This is a design change: a 5-token yes/no/unsure answer.
- **After the quote (D1):**
  - `tracking.motion_to_photon_ms` 30.0 (`#rev2-registration-recompute.mtp_ms_60hz_0buf`, `ASSUMED` floor until FM-5).
  - `tracking.prediction_residual` 0.199 (derived).
  - BOM: the quoted custom build replaces the driver proxy and DM-ADTTR-019.
  - `power.items.displays_and_driver` 6.2 → 3.7 W: 2 W board (`#rev2-displaymodule-dm-adttr-028.power_w`) + 2 x 0.85 W panels (`data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.panel_power_w`).

## Implications

- **LoFi (≤ $1k):** none directly.
  - The DepthAI aarch64 wheel [18] and the Arducam UVC no-driver route [17] apply to any Linux host.
  - The Picus 2 is far above the LoFi budget.
- **HiFi (≤ $10k):**
  - Send the B-53 quote now, including the dual-link question. Its answer decides D1/D2/D3 and a6.
  - Move the world camera to USB (OAK-FFC 4P set) and plan on JetPack 7.2, which takes g2b off the CSI driver. Check the USB bandwidth in FM-20.
  - Add one Picus 2 (LH-747041) in commanded mode, drop the Entris II, and make the spoken step confirmation mandatory in the UI.
  - Keep the 25 W mode until FM-20 measures the 15 W VLM path. The rev 1.1 R-AI-2 figure uses benchmark clocks, so it overstates both speed and evidence.
  - Keep `well_alerts` off and the OAK-D Pro emitters (if ever used) disabled. R-AI-8 0.9 waits for FM-18 with a fiducial tip measurement, or for a channel this note did not research.

## Still unknown

- **Display chain (B-53, FM-5):**
  - every bridge's frame buffering and latency;
  - the per-eye mode of the DM-ADTTR-028 and of the USB-C eval board;
  - whether a custom dual-link build drives the ECX343.
- Monado late-warp timing on the Orin NX; its NVIDIA display-timing path is untested (FM-5).
- The prediction residual model: constant-rate against linear error growth (FM-5).
- **JetPack and camera (FM-20):**
  - IMX519 on the J401 device tree under any L4T;
  - TensorRT-Edge-LLM latency on JetPack 6.2;
  - whether Seeed will publish a 39.2.1 image;
  - the full-resolution frame rate of an OAK over the rev 1.1 USB 3.1 Gen 1 path.
- **VLM clocks (FM-20):**
  - which power mode the TensorRT-Edge-LLM benchmark used;
  - the non-Super nvpmodel config in Seeed's J401 image;
  - the ViT, prefill and decode slowdown at 15 W.
- **Masses and prices:**
  - masses of the OAK-FFC modules and cables, the OAK-D Pro (91 g is a store extract) and the GoggleGear 500 (FM-2);
  - GoggleGear clearance (FM-1) and its Z87.1 marking on a primary page;
  - the OAK-FFC IMX378 AF price.
- **Picus 2 (FM-12):**
  - command-to-acknowledgement latency;
  - a 2026 price for LH-747101;
  - the vendor API manual;
  - whether a user-set volume is reported.
- **Well tracking:** marker-to-tip tracking error with the OAK-D Pro IR pair (FM-18), and the SFH 4725AS radiance for the retinal-thermal check.
- Whether 0.95 spoken-confirmation compliance holds when the UI blocks on it (FM-17).

## Open questions

1. Ask DisplayModule (quote text above): per-eye mode, dual-link LVDS for the ECX343, buffering, 120 Hz, price, lead time, mass, power and the 5 V supply.
2. FM-5: measure MTP for the chosen chain at 0 and 1 buffers, with and without late warp, and fit the residual model (constant-rate against constant ratio).
3. FM-20: on the J4012 at 15 W and at 25 W, with JetPack 7.2:
   - measure the Qwen3-VL-4B ViT, prefill and decode time with the real prompt and a 5-token answer;
   - meanwhile, have an OAK stream 4056x3040 at 30 fps over the planned USB path (Gen 1 adapter, or a Gen 2 cable).
   - Pass at ≤ 1.5 s and the full frame rate.
4. Hosts to allow, and what each would verify:

   | Host | What it would verify |
   |---|---|
   | shop.luxonis.com | OAK-FFC 4P, module (IMX378 AF) and OAK-D Pro prices and masses |
   | www.arducam.com | B0471/B0474 prices, masses and close focus |
   | docs.nvidia.com | NVIDIA's Orin NX power-mode clock table |
   | www.3m.com or images.salsify.com | GoggleGear 500 mass, Z87.1 marking and OTG fit |
   | ams-osram.com | SFH 4725AS radiant intensity and source size, for the IEC 62471 retinal check |
   | pipette.com or fishersci.com | current Picus 2 prices for LH-747041 and LH-747101 |

5. Research a connected pH meter (WL-4) and higher-recall step recognisers (AM omissions) as R-AI-8 channels that do not need the well tracker.
6. **Integrator:** `research/INDEX.md` needs a rebuild for this note (`python3 research/make_index.py`).

## Sources

1. Seeed wiki, reComputer J4012 flash JetPack (spec table, JP6.2 and JP7.2 tabs): https://wiki.seeedstudio.com/reComputer_J4012_Flash_Jetpack/ (read 2026-12-04)
2. DMGTX0068WUNA datasheet: https://www.displaymodule.com/cdn/shop/files/DMGTX0068WUNA_Datasheet.pdf (pp.3, 6, 8, 9)
3. DMGTX0068WUNA product page: https://www.displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses
4. DisplayModule store catalogue: https://www.displaymodule.com/products.json?limit=250&page=1 and &page=2 (read 2026-12-04 about 22:43 UTC; re-read 2026-12-05 for DM-OLEDC070-661, handle `0-7-inch-micro-oled-high-brightness-display-1920x1080-3000nits-with-lvds`, and the DM-ADTTR-041 store body)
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
19. Luxonis focus types (AF 10 cm to infinity, FF 50 cm to infinity): https://docs.luxonis.com/hardware/platform/sensors/focus-type.md
20. Luxonis IMX378 sensor page (12 MP at 30 fps): https://docs.luxonis.com/hardware/sensors/IMX378.md
21. Luxonis OAK-FFC 4P (power, USB up to 10 Gbps, encoder 4K/30): https://docs.luxonis.com/hardware/products/oak-ffc-4p.md ; modules: https://docs.luxonis.com/hardware/products/oak-ffc-imx378.md (one variant, Focus Auto), https://docs.luxonis.com/hardware/products/oak-ffc-ov9282.md
22. Luxonis OAK-D Pro docs (emitters up to 1 W, disabled by default; Laser Safety loupe line): https://docs.luxonis.com/hardware/products/OAK-D%20Pro.md
23. OAK-D Pro datasheet (Dec 2021; RGB "Auto Focus 8cm - ∞"): https://raw.githubusercontent.com/luxonis/oak-hardware/master/DM9098_OAK-D-Pro/Datasheet/OAK-D-Pro_Datasheet.pdf
24. Luxonis OAK-D S2 docs: https://docs.luxonis.com/hardware/products/OAK-D%20S2.md
25. NVIDIA JetPack 6.2 Super-mode post, Table 2 (Orin NX 16GB 918 / 1173 MHz; Orin Nano 8GB 625 / 1020 MHz), Tables 12 and 14 (ViT throughput, original and Super): https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/
26. nvpmodel.conf (third-party copy of NVIDIA's MAXN SUPER flashing config with user modes 5-7): https://raw.githubusercontent.com/limshoonkit/handheld_mapper/main/scripts/nvpmodel.conf
27. arXiv 2412.15352, Table III (Orin NX 16GB power modes, Pythia-1.4b, 4-bit and unquantized columns): https://arxiv.org/pdf/2412.15352
28. arXiv 2607.09520, "Seeing is Free, Speaking is Not" (Orin NX 15 W mode): https://arxiv.org/abs/2607.09520
29. FAA lithium battery carry-on limit (existing record): `data/sensing-compute-power.yaml#faa-lithium-battery-carry-on`
30. Sartorius OEM dispensing page: https://www.sartorius.com/en/products/oem/dispensing
31. Sartorius Picus 2 page and FAQ: https://www.sartorius.com/en/products/pipetting/electronic-pipettes/picus-2
32. picus2 open driver README: https://raw.githubusercontent.com/kelvinchow23/picus2/main/README.md
33. Sartorius 2024 US pipette upgrade promotion (list prices and SKUs): https://www.sartorius.com/resource/blob/1589348/d7848328d6d1f3f0c1771428db9ac770/link-promo-pipette-upgrade-data.pdf
34. von Haxthausen et al. 2022, UltrARsound (Int J CARS), Table 1: https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:9515035&metadataPrefix=pmc
35. Search extracts (`UNVERIFIED`), 2026-12-04 and 2026-12-05:
    - OAK-FFC 4P $209 and OV9282 $59.99: shop.luxonis.com
    - OAK-D Pro $429 (shop.luxonis.com) and 91 g (Roboflow store)
    - Picus 2 LH-747041 listings: pipette.com, pipettesupplies.com, Genesee, Fisher US, Cenmed
    - OAK-FFC IMX378 FF $84.99 (shop) and OAK-FFC IMX378 $79.99 (new-store.luxonis.com)
    - Arducam B0471 $129.99 and B0474 $144.99 (scout)
    - GoggleGear 500: 49 g (1.8 oz) from the spec sheet on images.salsify.com; Z87.1-2020 impact-rated from a distributor listing
36. picus2 pyproject.toml (MIT licence): https://raw.githubusercontent.com/kelvinchow23/picus2/main/pyproject.toml
