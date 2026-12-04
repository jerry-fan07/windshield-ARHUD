# Cycle 1 item lofi-design-rev1: LoFi rev 1: an orderable, fully sourced ≤ $1,000 design with every kill fact resolved or made a first measurement

Role: designer-lofi (worker), then fixer after three red-team lenses (sources, engineering, integrity). Date 2026-12-04.

## Summary

LoFi rev 1 is a researched design that can be ordered this month:

- **Display:** Even Realities G2 A glasses, driven over BLE by an Android app through the Even enterprise SDK, with no vendor cloud in the runtime loop.
- **Camera:** Raspberry Pi Camera Module 3 on a printed PETG mount on an MCR OG110AF Z87+ over-the-glasses protector.
- **Camera link:** an Arducam U6248 LAN extender. No CSI run is longer than 200 mm.
- **Compute:** a Raspberry Pi 5 (4 GB) in a belt pouch doing CPU OCR and 2D-code reads. Claude Haiku 5.5 checks sensor-resolution crops for step, count and detail.
- **Power:** a Baseus FC41 73 Wh bank.

Red-team fixes changed the build in these ways:

- **Prices:** the Arducam kit was re-priced to $58.74 and the FC41 to its regular $79.99. The total rose from $959.82 to **$988.57**, which leaves $11.43 under the hard $1,000 limit. If the SD card's price conflict resolves to the higher price, the worst case is $1,003.57.
- **Hot swap dropped:** `power.hot_swap` is now false. The ≥ 65 W charger that pass-through needs is a part, and as a BOM line it takes the build over $1,000.
- **Count and detail false positives corrected:** count fp went from 0.24 to 1.0, and detail fp from 0.11 to 0.30.
- **Camera fps and shutter** are now cited to primary Raspberry Pi pages.
- **Mass:** the protector mass is relabelled ASSUMED, and the retainer mass is now sourced (CONFLICT). Head mass rose from 132 g to 144 g.
- **Even licensing:** Even's three free development licences are documented, and enterprise enablement of a retail G2 A is a new first measurement, M27, with a fallback path.

Private run after the fixes:

| Score | Claimed | Evidence | Hard fail | BOM |
|---|---|---|---|---|
| 65.1 | 93.3 | **50.0%** (33.5/67, 18 leaves at 1.0) | none | $989 |

`calc.sources` reports 0 errors and pytest passes (53).

All 8 acceptance checks pass. Two caveats:

- Evidence sits exactly on the 50% line.
- Eight channel leaves depend on the uncommitted `data/perception-channels.yaml` from item perception-channel-records.

## Files

Owned and changed:

- `designs/lofi/params.yaml`: revision 1. Every leaf is `{v, src}` except `revision`.
- `designs/lofi/bom.csv`: 12 lines, $988.57.
- `designs/lofi/design.md`: sections 1-11 (new file).
- `data/lofi-parts.yaml`: 10 part records (new file).
- `cycles/c001/lofi-design-rev1.md`: this report.

No other file was touched. The `git status` changes in `assistant/`, `bench/`, `calc/`, `designs/hifi/`, `data/hifi-parts.yaml`, `data/perception-channels.yaml` and `research/` belong to other cycle-1 items.

Data records cited in params or the BOM:

| File | Records and specs |
|---|---|
| `data/cots-display-glasses.yaml` | `#even-realities-g2`: `fov_diag_deg`, `luminance_eye_nits`, `mass_g` |
| `data/sensing-compute-power.yaml` | `#rpi-camera-module-3`: `res_h_px`, `camera_hfov_deg`, `camera_af`, `camera_min_focus_mm`, `mass_g`; also `f_number` in the exposure derivation<br>`#rpi-5-8gb`: `power_typical_bare_w`<br>`#ansi-s3-5-speech-levels`: inside an ASSUMED src |
| `data/lofi-parts.yaml` | `#baseus-enerfill-fc41-20k`: `battery_wh`, `pass_through`, `pass_through_min_input_w`<br>`#mcr-safety-og110af`: `z87_plus`, `transmittance`<br>`#croakies-terra-system`: the record, and `mass_g`<br>`price_usd` of every BOM record: `rpi-5-4gb`, `rpi-active-cooler`, `rpi-a2-sd-card-32gb`, `arducam-lan-extension-kit-u6248`, `rpi-5-camera-cable-200mm`, `baseus-enerfill-fc41-20k`, `mcr-safety-og110af`, `croakies-terra-system`, `polymaker-petg-1kg`, `condor-gadget-pouch` |
| `data/perception-channels.yaml` | `#chan-voice-checklist-audit.compliance`<br>`#chan-step-vlm-zeroshot.recall`<br>`#chan-zone-fixed-depth.fp_per_min`<br>`#chan-count-vlm-crop.min_px` (used for count and detail) and `.fp`<br>`#chan-detail-mllm-1shot.fp`<br>`#chan-well-handpose-hot3d.mkpe_mm_single_view` (in a derivation) |
| `data/software-platforms.yaml` | `#anthropic-claude-haiku-5-5` |

Cited only in design.md:

- `data/cots-display-glasses.yaml`: `#even-hub-sdk`, `#even-realities-g2-enterprise-sdk`, `#rokid-glasses`, `#brilliant-labs-frame`.
- `data/sensing-compute-power.yaml`: `#rpi-ai-hat-plus-13`, `#arducam-imx519-16mp-af`.

Acceptance (5): each cited record spec and the form of its own src. Specs that grade 1.0 cite a URL src with tag null:

| Cited spec | Its own src | Param grade |
|---|---|---|
| `even-realities-g2.fov_diag_deg` | https://heise.de/-11076939 (URL, tag null) | 1.0 |
| `even-realities-g2.luminance_eye_nits` | https://heise.de/-11076939 (URL, tag null) | 1.0 |
| `even-realities-g2.mass_g` | https://www.evenrealities.com/en-NL/smart-glasses (URL, tag null) | 1.0 |
| `rpi-camera-module-3`: `res_h_px`, `camera_hfov_deg`, `camera_af`, `camera_min_focus_mm`, `mass_g` | raspberrypi/documentation hardware-specification.adoc on GitHub (URL, tag null) | 1.0 |
| `rpi-5-8gb.power_typical_bare_w` | `derived:` | 0.5 |
| `baseus-enerfill-fc41-20k.battery_wh` | URL, tag UNVERIFIED | 0.5 |
| `mcr-safety-og110af.z87_plus` | URL, tag UNVERIFIED | 0.5 |
| `croakies-terra-system` (bare record) | — (param tag UNVERIFIED) | 0.5 |
| All seven `perception-channels` specs | `derived:`, tag UNVERIFIED | 0.5 |

- `camera.fps` and `camera.shutter` no longer cite the record specs `camera_fps_full_res` (src "UNVERIFIED: recall") and `shutter` (tag UNVERIFIED). They cite the primary Raspberry Pi pages directly.
- No param cites a derived, recall, "not ..." or UNVERIFIED spec at full grade.

BOM sources:

- 10 lines grade 1.0 (URL `price_src`).
- `rpi-active-cooler` and `rpi-a2-sd-card-32gb` grade 0.5 (`CONFLICT:` `price_src`).
- 97.5% of BOM dollars are at 1.0; the scorer's BOM grade is 0.99.

## Claims

Lenses: S = sources, E = engineering, I = integrity. F = the fixer's own check this pass.

| Claim | Source | Verdict per lens | Fix |
|---|---|---|---|
| G2 drawable canvas 576 x 288; text width 1-576, height 1-288; `updateText` 0-1,999 bytes | https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/docs/enterprise/enterprise-android-sdk.md | S confirmed; E confirmed; I confirmed | none |
| SDK is Apache 2.0, Android 0.1.0-beta.14 / iOS 0.1.0-beta.15, signed per-serial licence | https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/README.md | S, E, I confirmed. E: "enterprise-enabled" glasses are required, and retail enablement is unstated | M27 and an A-fallback row added (design.md §2a, §3, §8) |
| Licence price "unpublished / unknown" (design.md Q1, §11, BOM line 1) | — | S **refuted**; E **refuted**; F confirmed the refutation by reading https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk: "Each registered developer account includes three free device licenses for development and testing"; "our servers are not part of the runtime connection" | Licence is $0 for this build and the production price is unpublished; quotes added to §1, §2a, §6, §10 Q1, §11 and BOM line 1 |
| Vendor page: passthrough 98%, 640*350, FoV 27.5°, 60 Hz, 1,200 nits, 36 g, about 2 m, IP65; FAQ forbids alcohol | https://www.evenrealities.com/smart-glasses | S confirmed; E unverifiable (Cloudflare 403); I confirmed; F fetched it with curl, HTTP 200, and read 640*350 | 640 x 400 from the G2 A page's structured data recorded as a conflict (params comment, §9, M14) |
| G2 A $599, in stock, $15 shipping, lens 47.7 / bridge 22.6 mm | https://www.evenrealities.com/products/g2-a | S confirmed; I confirmed; F saw "Display Resolution 640×400" on the same page | as above |
| FoV 27.5° and 1,200 nits via record | data/cots-display-glasses.yaml#even-realities-g2 | confirmed (script) | none |
| Image-ack latency median 176 ms, ack sent before present | https://raw.githubusercontent.com/expectbugs/damage-wm/HEAD/CLAIMS.md | S, E, I confirmed (I: a lower bound) | M1 now measures to the photon; R-AI-1 is noted as a single pass that becomes about 0.8 s with voting |
| PaddleOCR v5 ncnn on Pi 5: detect 183 ms, recognise 67 ms per line | https://raw.githubusercontent.com/Qengineering/PaddleOCR-Lite-Document/main/README.md | S, E, I confirmed | none |
| Pi 5 power doc: 600 mA USB on a 3 A supply; camera 250 mA; fan 60 mA; 800 mA bare; 4.63 V; "seamless" renegotiation | https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc | S, E, I confirmed; F re-read it. The "seamless" note covers a multi-port supply's outputs only | §4 now says the note does not support hot swap |
| Arducam U6248: 15 m, Pi 5 and CM V3 support, no software needed | https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/ | S, E, I confirmed; F re-read it. The docs do not give the power feed | Rx/Tx feed unknown is now in the power tree (M17) |
| Arducam kit price $49.99 at https://www.arducam.com/?p=95847 | search extract | S **refuted**; E confirmed $49.99 exists; I unverifiable; F curled ?p=95847 (home page, no product). F's search: $49.99 belongs to a "Raspberry Pi/NVIDIA Jetson" post; RobotShop lists the U6248 at $58.74 | **Re-priced to $58.74**, `price_src` set to the RobotShop US listing (search extract) |
| Kit contents (1 m LAN, 8 cm ribbons, 7.3 cm FPCs) | CM3 10 m kit listing (search extract) | S: wrong SKU; F read https://docs.arducam.com/Raspberry-Pi-Camera/Tof-camera/CSI-to-LAN-Kit/: Tx, Rx, 1 m CAT5E, 2 ribbons, screws | Record notes and BOM line 6 corrected; `lan_cable_m` now cites the CSI-to-LAN doc (UNVERIFIED) |
| CM3: 4608 px, 66° HFOV, AF, 10 cm, 4 g | data/sensing-compute-power.yaml#rpi-camera-module-3 | S, E, I confirmed | none |
| CM3 full-res 14.35 fps (record "UNVERIFIED: recall") | record | S confirmed (primary exists); E confirmed; I unverifiable; F read cmio-camera.adoc lines 197-200 | `camera.fps` cites https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc (grade 1.0) |
| CM3 rolling shutter (record tag UNVERIFIED) | record | E confirmed; F read global-shutter-camera.adoc line 15 | `camera.shutter` cites https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/global-shutter-camera.adoc |
| label_px 20.0 full-res, 10.0 binned | derived (calc) | S, E, I confirmed | none |
| FC41 $59.99 sale, regular $79.99; pass-through needs ≥ 65 W | baseus.com (search extract) | S unverifiable (a Black Friday price); I confirmed but fragile | **BOM uses the regular $79.99** |
| FC41 73 Wh, 5 V 3 A; mass 430 g | PB Tech, Notebookcheck (search extracts) | I unverifiable | unchanged; tagged UNVERIFIED |
| OG110AF $7, VLT 0.90, Z87+ | MCR and reseller search extracts | S unverifiable; I confirmed (extracts) | unchanged; M26 and M13 |
| Protector 43 g as a `derived:` proxy from 3M SecureFit 3700 | 3M spec (search extract) | S unverifiable, wrong label; E: label it UNVERIFIED; I: label it ASSUMED | **Relabelled ASSUMED**, noting the 59 g listing (0.13 lb), with M7 |
| T 0.88 = 0.98 x 0.90 | derived | S, E, I confirmed | none |
| Pi 5 4 GB $130 at Adafruit | search extract | S confirmed; I unverifiable | Note: SparkFun's $110 is out of stock, so not orderable |
| CM3 $26.95 at CanaKit | search extract | S confirmed | none |
| Cooler $15 (vs $5); SD $9.95 (vs $24.95); cable, Croakies, PETG, pouch prices | search extracts | S: grade the conflicts 0.5; E: worst case $1,003.57; I unverifiable; F's search kept the SD conflict open | `price_src` of the cooler and SD card set to `CONFLICT:` (0.5); worst-case table and order-day gate in §5 |
| BOM $959.82, 100% of dollars at 1.0 | calc | E, I confirmed the arithmetic, but the conflicts were graded 1.0 | Now **$988.57**, 97.5% at 1.0 |
| Croakies retainer mass not published (ASSUMED 16 g for two) | — | E **refuted** (REI 0.5 oz); F's search found Terra listings of 0.1-0.5 oz and one of 4 oz | `mass_g` 14.2 g added, tag CONFLICT; `mass.head.retainers` = 28.4 g (derived, 0.5) |
| VLM round trip 3,203 ms (GPT-4o mini proxy) | https://arxiv.org/pdf/2607.16318 Table 1 | S, E, I confirmed | none |
| Haiku 5.5: $0.10/$0.50 per MTok; 1,296 tokens per 1 MP image; $0.000185 per call; about $22/month | platform.claude.com | S, E, I confirmed. E: adaptive thinking is on by default; F read the overview ("Adaptive thinking is on by default", default effort medium) and the thinking page ("disabled" accepted on Haiku 5.5) | §7, §11 and M6: effort `low`, thinking disabled |
| Latency sums 543 / 3,476 ms | calc | E, I confirmed | §1 and §9: single pass, about 0.8 s with voting |
| Runtime 9.47 h; ≥ 4.1 h floor | derived | E, I confirmed the arithmetic; I: the headline is optimistic | Headline is now 4.1-9.5 h (§2d, §4, §9, compute note) |
| Channels: voice 0.74, step 0.433, zone fp 0.32, count fp 0.24, detail fp 0.11, well 9.7 mm | data/perception-channels.yaml | I **refuted** (`calc.sources` error on count.fp; detail cherry-picked); F confirmed both against the records | count.fp = 1.0 (`chan-count-vlm-crop.fp`); detail.fp = 0.30 (`chan-detail-mllm-1shot.fp`); both `min_px` cite `chan-count-vlm-crop.min_px` |
| trust_sequence false, well_alerts false, k_confirm 2, text frames 5 | research notes | I confirmed | none |
| Private run 67.7 / 48.5% | worker run | E, S confirmed then; I could not reproduce it (65.6 / 47.8% with the count.fp error) | Re-run after the fixes: **65.1 / 93.3 / 50.0%** |
| No 1.0-graded param cites a derived, recall or UNVERIFIED spec | script | S, E, I confirmed; F re-ran it after the fixes | none |
| `calc.sources` 0 errors | run | I **refuted** (count.fp error after the channel record changed) | Fixed: 0 errors |
| pytest 53 passed | run | E, I confirmed | 53 passed after the fixes |
| Excluded references: phone $169.99, charger $26.37 | search extracts | not checked by any lens | The charger is no longer "excluded": it is a part not in the design (§11) |

## Rule changes

None. No requirement target, weight or zero, no `assistant/sim/model.yaml` constant, and no simulator or scorer code was changed. Only design inputs changed.

Every changed `ai.channels` value lowers quality and cites the record's mapped value:

- `count.fp`: 0.24 → 1.0.
- `detail.fp`: 0.11 → 0.30.

## Fixes made

1. **Arducam U6248 price.** $49.99 → **$58.74**.
   - `price_src` is now RobotShop US, https://www.robotshop.com/es/products/kit-de-extension-de-cable-arducam-para-modulos-de-camara-rpi-serie-v1-v2-hq-arducam (search extract, tariffs included).
   - The record notes why ?p=95847 is rejected: curl returns the home page, and the post is indexed as a Pi/Jetson or Jetson Orin kit.
   - The contents list was corrected; `lan_cable_m` cites the CSI-to-LAN kit doc.
   - Changed: `data/lofi-parts.yaml`, `bom.csv` line 6, design.md §3 and §5.
2. **Baseus FC41 price.** $59.99 sale → **$79.99 regular**, because R-BUD-1 is hard and the sale may have ended. Changed: record, BOM line 8.
3. **Hot swap dropped.** `power.hot_swap` true → **false**.
   - New src: `derived:` (grade 0.5). A charger line would make the total $1,014.94 > $1,000; a second pack would make it $1,068.56.
   - The charger was removed from the power tree and from cable C6.
   - §4 explains why (charger cost, mains-tethered top-up, the Raspberry Pi note's scope) and gives the upgrade path through M18.
   - R-WER-3 now fails honestly (weight 1).
4. **count.fp** 0.24 → **1.0**, citing `chan-count-vlm-crop.fp` (the always-answer value). `count.min_px` now cites `chan-count-vlm-crop.min_px`. This fixes the `calc.sources` error.
5. **detail.fp** 0.11 → **0.30**, citing `chan-detail-mllm-1shot.fp` (the record's median). `detail.min_px` cites `chan-count-vlm-crop.min_px` as a lower bound.
6. **camera.fps** now cites cmio-camera.adoc and **camera.shutter** cites global-shutter-camera.adoc (both read). Both `latency.*.capture` srcs cite cmio-camera.adoc. design.md §2b and §7 no longer say "recall, UNVERIFIED".
7. **Protector mass label.** `mass.head.protector` src `derived: proxy` → **ASSUMED** (value 43 g kept). It names the 3M proxy, the 59 g (0.13 lb) listing and M7.
8. **Retainer mass sourced.**
   - `croakies-terra-system.mass_g` = 14.2 g, tag CONFLICT.
   - `mass.head.retainers` 16 g ASSUMED → **28.4 g derived**.
   - Head mass 132 → **144 g**; R-WER-1 credit 0.98 → 0.88.
9. **Cooler fan label.** `power.items.cooler_fan` src `derived: proxy` → `UNVERIFIED: proxy` (same 0.5 grade, honest label).
10. **Price conflicts graded 0.5.** The cooler and SD card `price_src` now start with `CONFLICT:`. design.md §5 has a worst-case table ($1,003.57 if the SD card is $24.95), a best case and an order-day gate.
11. **Exposure derivation.** `camera.exposure_ms` src adds the light check t = K N² / (L S):
    - 2.7 ms at 150 cd/m² and 1.35 ms at 300 cd/m² (bench), so 4 ms needs no added gain;
    - hangar 50 cd/m² needs about 2x gain;
    - K = 12.5 is stated as a design assumption.
12. **Kill fact (a).** Adds Even's first-party no-runtime-cloud quote and the three free licences. It now states enterprise enablement of a retail G2 A as open. New **M27**, and a new trade-table row **A-fallback** (Even Hub SDK).
13. **Kill fact (f).** States how `in_view` (0.85) depends on the camera pitch, using `assistant/sim/model.yaml`'s own estimate:
    - 0.98 / 0.97 / 0.935 / 0.90 at 0 / 5 / 8 / 10° gaze below the camera axis;
    - parallax 0.88 / 0.86.
    - An unsourced "gaze usually sits > 10° below" was reworded as ASSUMED (M20).
14. **Haiku 5.5 thinking.** Request config: effort `low`, `thinking: {"type": "disabled"}`; cost caveat in §11 (+$30/month per 500 thinking tokens per call at 0.2 fps); M6 extended to report tokens.
15. **Runtime headline** is 4.1-9.5 h, with the bare-board caveat (§2d, §4, §9, params note).
16. **Latency.** R-AI-1 is described as a single pass with an ack lower bound, about 0.8 s with 2-of-n voting (§1, §9). M1 measures to the photon.
17. **Display resolution.** 640 x 350 vs 640 x 400 on Even's two pages is recorded in the params comment, §9 R-DSP-2 and M14.
18. **Safety and assembly.**
    - Modified-PPE and breakaway catches added: the cable must pull free before the protector moves (§4, §7, M10); the safety officer accepts the modified protector before use (build step 9).
    - The mount is fastener-free (printed pegs and snap clips); zip ties were removed from the tools list.
    - The PETG spool's `head_worn` is set to false.
19. **Prescription lenses.** The unsourced "prescription inserts do not move the image distance" now quotes Even ("custom prescription lenses integrated with the display optics"), marks the image distance ASSUMED and adds it to M14.
20. **Stale numbers refreshed:**
    - header and §9 table (65.1 / 93.3 / 50.0%; recall 0.854, before-commit 0.737, FA 0.93/h, asks 4.50/h, protected 0.761);
    - totals ($988.57 everywhere; the phone-included figure is $1,158.56);
    - Q4 remaining budget ($11.43);
    - option E ($1,058.57).

## Rejected review points

- **E: "evenrealities.com/smart-glasses answers a Cloudflare 403; specs unverifiable."** Rejected. Plain curl returned HTTP 200 and the spec block (640*350, FoV 27.5°, 60 Hz, 1,200 nits) on 2026-12-04. S and I read it too.
- **E: Arducam `price_src` → https://www.arducam.com/product/15-meter-cable-extension-kit-2/ at $49.99.** Rejected.
  - That page answers a Cloudflare challenge.
  - The fixer's search extract shows no price for it; $49.99 appears only on the ?p=95847 Pi/Jetson post.
  - RobotShop is the only extract tying a price to the U6248 SKU.
- **S: RobotShop URL `https://www.robotshop.com/products/arducam-cable-extension-kit-rpi-camera-modules-v1-v2hqarducam-series`.** Not used. The fixer's search did not return that URL. The Spanish-locale U6248 listing it did return was used, the same one E and I cite.
- **E: `mass.head.protector` as `UNVERIFIED: proxy` (grade 0.5).** Rejected in favour of S and I (ASSUMED).
  - The value is a different vendor's product.
  - The OG110AF's own listing (0.13 lb) contradicts it.
  - Acceptance (2) permits ASSUMED for a mass the vendor does not publish, with a numbered measurement (M7).
- **I, implied: give `power.items.cooler_fan` the same treatment as the protector.** Not taken to ASSUMED; relabelled `UNVERIFIED: proxy` as E proposed.
  - The figure is Raspberry Pi's own typical draw for its official fan accessory on the same Pi 5 FAN header.
  - No evidence contradicts it.
  - The grade (0.5) is unchanged.
- **E: retainers = 28.3 g as a clean `derived:` from 0.5 oz.** Accepted with a change: the record spec is tagged CONFLICT, and the value is 2 x 14.2 = 28.4 g.
  - The fixer's search found Terra listings at 0.1, 0.32 and 0.5 oz, plus a 4 oz Reg/XL listing.
  - 0.5 oz is the high side of the plausible values, so head mass is not understated.
- **E and I: put the 65 W charger in the BOM ($986.19 / $994.94).** Not possible under the hard limit once the Arducam and FC41 prices were corrected ($1,014.94). Hot swap was dropped instead; both lenses offered this alternative.
- **E: "if the planner rules the charger part of the excluded laptop, say so".** Rejected. BRIEF says to price every part even if owned. README excludes the phone or laptop, not power accessories.
- **E (problem 6): if perception-channel-records is not merged, restore the rev-0 values (voice 0.85, count fp 0.05, ...) as ASSUMED.** Rejected as the fallback.
  - Those values are more optimistic than the published evidence, and "never raise a channel quality without a source" forbids that.
  - The fallback is to cite the same papers directly as `derived:` with the same values (design.md Q11).
- **I (problem 5): write "R-BUD-1 holds only if the per-serial licence costs ≤ $1,000 - BOM".** Superseded. The licence is $0 for up to three development devices (Even blog, read). The real open risk is enterprise enablement, which is now M27 with a fallback.
- **I (problem 8) alternative: set `power.items.compute` to the 15 W remainder.** Not taken. The sourced bare-board leaf was kept and the headline changed to 4.1-9.5 h until M16.

## Checks

| Command | Result |
|---|---|
| `python3 -c "import yaml,sys; ..." data/lofi-parts.yaml designs/lofi/params.yaml` | ok (also validated the scratch copies before an atomic cp-and-mv into place) |
| `python3 -m calc.sources` | **0 source errors; 453 data records** |
| `python3 -m pytest -q` | **53 passed** (no Python changed by this item) |
| `export ARGLASSES_OUT=$(mktemp -d) && python3 -m assistant.sim.run --tier lofi --runs 100 && python3 -m eval.score --quiet` | Out dirs `/tmp/claude-0/s/889169790501/scratchpad/tmp.PKJq7wOUfm` and `tmp.vgXYfRXC38`, identical results. Header row below |
| Script: evidence | 33.5 grade points / 67 leaves = 0.500; 18 at 1.0; zero-grade leaves = 17 ASSUMED + `revision` |
| Script: BOM | 12 lines; 10 grade 1.0, 2 grade 0.5 (CONFLICT); `bom_grade` 0.987; total $988.57 |

Scorecard header row from the private run:

```
| lofi | LoFi rev1: Even G2 A glasses + Camera Module 3 over a LAN extender + Pi 5 belt node (rev 1) | **65.1** | 93.3 | 50.0% (18/67 sourced) | none | $989 |
```

LoFi table (value; credit; evidence; weight):

| Req | Value | Credit | Evidence | Weight |
|---|---|---|---|---|
| R-SNS-5 | 0 | 0.00 | 1.00 | 2 |
| R-SAF-2 | no | 0.00 | 1.00 | 2 |
| R-WER-3 | no | 0.00 | 0.50 | 1 |
| R-SNS-4 | 75 | 1.00 | 0.00 | 2 |
| R-WER-1 | 144 | 0.88 | 0.36 | 4 |
| R-AI-4 | 0.854 | 1.00 | 0.34 | 8 |
| R-AI-5 | 0.737 | 1.00 | 0.34 | 8 |
| R-AI-6 | 0.93 | 1.00 | 0.34 | 6 |
| R-AI-8 | 0.761 | 1.00 | 0.34 | 4 |
| R-AI-7 | 4.5 | 1.00 | 0.34 | 3 |
| R-WER-2 | 9.47 | 1.00 | 0.36 | 3 |
| R-AI-2 | 3,476 | 1.00 | 0.40 | 2 |
| R-AI-1 | 543 | 1.00 | 0.44 | 3 |
| R-SAF-1 | yes | 1.00 | 0.50 | 5 |
| R-DSP-5 | 0.88 | 1.00 | 0.50 | 4 |
| R-AI-3 | no | 1.00 | 0.50 | 1 |
| R-SAF-4 | yes | 1.00 | 0.50 | 1 |
| R-DSP-6 | 1.72 | 0.78 | 1.00 | 2 |
| R-DSP-3 | 6.45 | 1.00 | 0.75 | 4 |
| R-DSP-4 | 1.17 | 1.00 | 0.75 | 1 |
| R-DSP-2 | 23.3 | 0.87 | 1.00 | 3 |
| R-SNS-3 | 0.14 | 1.00 | 0.83 | 2 |
| R-BUD-1 | 989 | 1.00 | 0.99 | 10 |
| R-SNS-1 | 20 | 1.00 | 1.00 | 6 |
| R-SNS-2 | yes | 1.00 | 1.00 | 4 |
| R-DSP-1 | 27.5 | 1.00 | 1.00 | 3 |

Top gaps (weight x (1 - credit x confidence)):

- R-AI-4: 3.9 (evidence)
- R-AI-5: 3.9 (evidence)
- R-AI-6: 3.0 (evidence)
- R-WER-1: 2.2 (performance)
- R-SNS-5: 2.0 (performance)
- R-SAF-2: 2.0 (performance)

Simulator detail:

- False alarms: 0.85/h glance and 0.08/h spoken.
- Per channel: zone 0.44/h, detail 0.23/h, count 0.15/h, text 0.10/h.
- **WL-3 alone runs at 5.79/h**.

Score history: rev 0 scored 24.1 (evidence 0%). The worker's pre-review run scored 67.7 / 94.8 / 48.5%. After the fixes it is 65.1 / 93.3 / 50.0%. The fall is honest:

- R-WER-3 now fails.
- Head mass rose.
- Count and detail false positives were corrected.
- Other items' model changes lowered the simulated rows' evidence from 0.41 to 0.34.

Acceptance:

1. Met.
2. Met: the ASSUMED masses carry M7-M10; `battery_wh` and `z87` are UNVERIFIED, not ASSUMED.
3. Met: $988.57; all lines ≥ 0.5; 97.5% of dollars at 1.0; the charger is no longer in the power tree; the extender is a BOM line.
4. Met.
5. Met (table above).
6. Met.
7. Met: 65.1, no hard fail, evidence **50.0%**, exactly at the threshold.
8. Met.

## Issues left

1. **Bench-weigh the head parts (M7-M11).** Weigh the protector, Tx board, printed mount, head-side cable share and two retainers, and commit the logs under `build/` or `bench/`.
   - Acceptance: the five `mass.head.*` leaves cite `MEASURED: <log>`; `calc.sources` reports 0 errors; the private run shows LoFi evidence ≥ 55% (expected about 57%).
2. **Enterprise enablement of a retail G2 A (M27).**
   - Acceptance: a log shows the delivered G2 A's serial with one of the three free licences reaching READY on both temples, with `updateText` rendered. Kill fact (a) becomes "measured". If enablement fails, design.md switches to A-fallback with the Even Hub runtime path documented.
3. **Budget headroom.** The total is $988.57 against a hard $1,000, with a worst case of $1,003.57.
   - Resolve the SD card ($9.95 vs $24.95) and cooler ($15 vs $5) conflicts from readable pages, or substitute a sourced A2 microSD.
   - Find an in-stock Pi 5 price below $130.
   - Acceptance: worst-case total ≤ $975 with no `CONFLICT:` `price_src` left.
4. **Hot swap, if headroom appears.** Add the ≥ 65 W charger as a BOM line, run M18 (20 plug/unplug cycles under OCR load, no reboot, no under-voltage entry), then set `power.hot_swap` true, scoped to bench use.
   - Acceptance: BOM ≤ $1,000 including the charger; `power.hot_swap` cites `MEASURED: <M18 log>`.
5. **WL-3 false alarms are 5.79/h** in the LoFi simulation (overall 0.93/h).
   - Acceptance: a per-channel breakdown for WL-3 names the source (zone or detail), and a design or policy change (for example a detail gate or k_confirm for zone) brings WL-3 to ≤ 2/h without raising any channel quality unsourced.
6. **Display latency and camera link (M1, M3).** Run M1 (G2 `updateText` to photon) and M3 (frame rate through the extender) on delivered hardware.
   - Acceptance: `latency.*.ble_display`, `camera.fps` and `latency.fast.transfer` cite `MEASURED:` logs.
7. **Option B (USB UVC camera, no head-side Tx board).** Price it and record its mass.
   - Acceptance: an `arducam-imx519-16mp-af` (B0471) record with a URL `price_src`, `mass_g` and `res_h_px`; the design.md trade table row is scored with label_px.

## Follow-ups

- **Integrator (merge order):** merge perception-channel-records before this item, then rerun `python3 -m calc.sources` and the private LoFi run.
  - If that item is not merged, or a cited value moves by more than 2%, re-cite the eight `ai.channels` leaves to the papers directly as `derived:` with the same values. Do not restore rev-0 values.
  - Acceptance: `calc.sources` reports 0 errors.
  - Evidence sits at exactly 50.0%, so any downgrade fails acceptance (7).
- **Researcher:** set `data/sensing-compute-power.yaml#rpi-camera-module-3` `camera_fps_full_res` src to https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/compute-module/cmio-camera.adoc and `shutter` src to https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/global-shutter-camera.adoc (tag null both). Update the price to $26.95 (CanaKit).
  - Acceptance: both srcs are URLs with tag null.
- **Researcher:** update `data/cots-display-glasses.yaml#even-realities-g2`:
  - add the 640 x 400 figure (https://www.evenrealities.com/products/g2-a structured data) to the resolution CONFLICT note;
  - add transmittance 0.98 and virtual_image_m 2 citing https://www.evenrealities.com/smart-glasses;
  - set price_src to https://www.evenrealities.com/products/g2-a;
  - add the no-alcohol cleaning note.
  - Acceptance: `calc.sources` 0 errors.
- **Researcher:** set `data/cots-display-glasses.yaml#even-realities-g2-enterprise-sdk` `vendor_cloud_in_runtime` src to https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (tag null) and add the three-free-licences fact.
  - Acceptance: the spec src is a URL with tag null.
- **Analyst (calc/):** cap a URL `price_src` or spec src annotated "search extract" at 0.5, or add an `evidence:` field the grader reads. 11 of 12 LoFi prices grade 1.0 on extracts.
  - Acceptance: `calc/test_grading.py` covers it, and the LoFi BOM grade reflects extracts.
- **Researcher:** re-check the stale `rpi-5-8gb` price (record $95, recall) against today's prices (4 GB is $130 at Adafruit).
  - Acceptance: `price_src` is a URL seen in cycle 2.

## Open questions

1. Does a retail G2 A advertise the enterprise service, or must Even supply enterprise firmware (M27)? Is a lab accepted on the developer portal? What is the production licence price?
2. Does R-BUD-1 count the user's phone? With the phone the build is $1,158.56.
3. Is there a Linux BLE host for the G2? One would remove the phone from the display path.
4. Does Even allow any disinfectant on the G2? The FAQ forbids alcohol, so R-SAF-2 fails.
5. Arducam U6248:
   - What is the retail box content?
   - What is Arducam's direct price for the U6248?
   - How are the Rx and Tx boards powered (M17)?
6. May bench or aircraft images go to a cloud API at all (lab IP, aviation data policy)?
7. Is zone.recall 0.5 achievable without a glove-trained detector?
8. Which phone-side ASR engine should be used? M19 depends on it.
9. Hosts to allow so the extracts can be checked:
   - support.evenrealities.com and hub.evenrealities.com: G2 fit dimensions and Even Hub runtime path.
   - mcrsafety.com and shop.mcrsafety.com: OG110AF mass, VLT, Z87 and price.
   - baseus.com: FC41 price, pass-through and Wh.
   - adafruit.com, sparkfun.com and canakit.com: Pi, cooler, SD and camera prices.
   - rei.com: Croakies mass.
   - robotshop.com: Arducam price.
   - 3m.com: proxy mass.
   - pip.raspberrypi.com: product briefs.

Search budget used this fixer pass: 3 of 4. Sources of those searches:

- https://www.rei.com/product/174104/croakies-terra-system-eyewear-retainer
- https://rei.com/product/218270/croakies-terra-system-adjustable-eyewear-retainer-reg-and-xl-ends
- https://www.arducam.com/?p=95847
- https://www.robotshop.com/es/products/kit-de-extension-de-cable-arducam-para-modulos-de-camara-rpi-serie-v1-v2-hq-arducam
- https://www.sparkfun.com/raspberry-pi-a2-class-sd-card-32gb.html
- https://news.sparkfun.com/12087
