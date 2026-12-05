# Cycle 2 item hifi-rev2-research: HiFi rev-2 research (B-44 prep): kill facts a6 (per-eye display drive and buffering) and g2b (JetPack/camera stack), and sourced options for R-DSP-7, R-WER-1, R-WER-2 and R-AI-5/R-AI-8

Fixer report, 2026-12-05.

## Summary

The worker's research was right on sources but built on a stale tree. All three lenses agreed on that: the BOM, the 34 W load, the 20 ms VLM transfer and the old simulator were out of date. That made the headline result wrong. "R-AI-5 reaches 0.85 within $10k" does not hold.

**Rebase.** The fixer rebased every number on the HiFi rev 1.1 tree as committed in 3d1d219. The basis is:
- params 1ed4791e…, bom 26e3c67c…, model.yaml 9c4daa02…;
- BOM $9,414.35;
- private sim 0.781 / 0.804;
- score 59.6 / 89.4.

All sim and score runs were redone on a scratch copy of that tree.

**Results after the rebase:**
- **a6: narrowed.** The $149 DM-ADTTR-028 does not fit the ECX343 as listed: it is single-link 1 clock + 4 data per screen. Only a custom dual-link build could fit, and the B-53 quote now asks for one. The 30 ms zero-buffer MTP is a floor and is tagged `ASSUMED`, so D1 is worth only +0.2 / +1.3 until FM-5.
- **g2b: narrowed.** The USB OAK route avoids the CSI driver. But 12 MP at 30 fps is not shown over the rev 1.1 USB 3.1 Gen 1 link (about a 23 fps ceiling).
- **R-WER-2.** 3 h needs ≤ 28.3 W against 38.2 W. The 15 W + 5-token option (P1d) gives 3.06 h, but its VLM path is 1,118-1,687 ms, so it may fail R-AI-2. It scores −0.5 / +1.0 and waits for FM-20.
- **R-AI-5 / R-AI-8: not reached** by any evidenced package within $10k:
  - pip1 + nobal + voice95 gives 0.836 / 0.858;
  - with M3 it gives 0.839 / 0.859;
  - at a voice compliance of 0.85 it gives 0.816-0.819.
  - Only unevidenced well-alert variants pass 0.85. None reaches 0.9.
- **Recommended package:** voice95 (conditional on FM-17) + pip1 + nobal + M3, plus the B-53 quote.
  - BOM $8,623.90; scorer 61.2 / 92.3 (+1.6 / +2.9).
  - M1 waits for FM-2, M2 for FM-1 and Z87.1, and P1d for FM-20.

## Files

- **`research/hifi-rev2-trades.md`** (owned, rewritten throughout):
  - summary and F2-F5 (display: interface mismatch, floor, conditional R-DSP-7 for configs 3/4, quote item 2);
  - F7-F8 (USB bandwidth, AF price, BOM delta $430.52);
  - F9-F10 (Z87 caveat, rebased loads/runtimes/VLM totals, Table 2, nvpmodel provenance, 4-bit/unquantized columns, scaling bounds);
  - F11 (commanded mode), F12 (2.45 mm primary), F13 (solid-angle correction, emitters off, loupe);
  - F14-F15 (committed-tree sim table and hashes, no "projected");
  - options table, ranking, package, params leaves, implications, unknowns, sources ([25] Table 2, new [36]).
- **`data/hifi-rev2-options.yaml`** (owned): rebased header, and these records:
  - `rev2-displaymodule-dm-adttr-028` (listed lanes, interface match, per-eye split, 5 V);
  - `-041` (CONFLICT store limits, variant);
  - `rev2-registration-recompute` (ASSUMED floor, tags, 39.2 ms);
  - `rev2-orin-nx-power-modes` (Table 2, Nano clocks, Super ViT gains, nvpmodel provenance, 4-bit and unquantized columns);
  - `rev2-vlm-latency-per-power-mode` (rebased to 258.0 ms, bounds, ranges);
  - `rev2-runtime-options` (38.2 W, ASSUMED);
  - `rev2-luxonis-oak-d-pro-af`, `-oak-ffc-4p`, `-oak-ffc-imx378` (min focus CONFLICT, fps UNVERIFIED, link bandwidth, AF price ASSUMED, BOM deltas, power fix +1.0 W);
  - `rev2-3m-goggle-gear-500` (49 g, z87, otg);
  - `rev2-sartorius-picus-2-*` (commanded mode, licence, stale price);
  - `rev2-ir-marker-tracking-hololens2`;
  - `rev2-oak-d-pro-ir-flood-iec62471-check`;
  - `rev2-sim-r-ai-options`: committed-tree values for 25 variants (including M3 and the package with voice 0.95 and 0.85) plus hashes; first pass kept as superseded.
- **`cycles/c002/hifi-rev2-research.md`**: this report.
- **Not touched:** designs/, data/hifi-parts.yaml, research/INDEX.md and eval/. `git diff` also shows `bench/lookalike.py` and `bench/tests/test_lookalike.py` modified. Another concurrent item owns those; this item did not touch them.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity. A dash means the lens had no verdict for that claim.

| # | Claim (worker) | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | J401 has 1x HDMI 2.1, no DP/DP Alt/DSI | Seeed wiki J4012 spec table | confirmed | confirmed | confirmed | none |
| 2 | DMGTX0068WUNA is LVDS, 2 clock + 10 data pairs | DMGTX datasheet p.6 | confirmed | confirmed | confirmed | none |
| 3 | DM-ADTTR-028 $149, Micro-HDMI → 2x LVDS 1920x1080, listed panel DM-OLEDC070-661; per-eye, buffering, mass not published | products.json; DM-ADTTR-028 PDF | confirmed | confirmed | confirmed | E problem 4 held: the listed panel is single-link (1 clock + 4 data per screen, re-read 2026-12-05). The board is now "no as listed; custom build only". Specs added for listed lanes, interface match, a 960x1080 split and the 5 V lead. The quote asks for dual-link. |
| 4 | DM-ADTTR-016 per-eye but MIPI; DM-ADTTR-041 3D split, MIPI | DM-ADTTR-016/041 PDFs | confirmed | confirmed | confirmed | S problem 10 held: the 041 store page gives 2560x2560@60 and 3840x1920@75, so max_input_2d/3d are now CONFLICT. The SKU is the "for 0.5 in" variant. F3 rank 4 gives 1600x1200 per eye (PDF). |
| 5 | registration_err 0.312/0.504/0.840/0.262/0.288°; break-even 28.0/34.2/39.3 ms | calc.metrics; design §6 | confirmed | confirmed | confirmed | I problem 3 held: 30 ms is a floor. mtp/err at 0 buffers and late warp are ASSUMED; the rest are UNVERIFIED. Configs 3/4 get conditional figures (E problem 7). The constant-ratio break-even recomputes to 39.15, so it is now **39.2**. |
| 6 | Prediction error grows linearly with look-ahead (Gul 2020) | arXiv 2007.14084 Fig. 9 | confirmed | confirmed | confirmed | none |
| 7 | Monado warp is 3DoF; NVIDIA timing untested | Monado source | confirmed | confirmed | confirmed | none |
| 8 | R-DSP-7 scorer deltas +0.8/+1.3, +0.9/+1.3, −1.3/−2.2 | scorer | unverifiable | — | confirmed | Re-run on the committed tree. D1 +0.2/+1.3 at the ASSUMED MTP, +0.8/+1.3 after FM-5. D2 +0.2 → +0.8 / +1.4. D3 +0.8/+1.4. D0 −1.4/−2.2. |
| 9 | Arducam IMX519 blank at 39.2.0, ticked at 39.2.1 and 36.x | Arducam table | confirmed | confirmed | confirmed | none |
| 10 | Seeed J401 images: 7.2 = 39.2.0, no 39.2.1, 6.2 = 36.4.3 | Seeed wiki | confirmed | confirmed | confirmed | none |
| 11 | TensorRT-Edge-LLM Official on JP 7.2; Orin NX Qwen3-VL-4B 77.4/217.2 ms, 31.7 tok/s | Edge-LLM docs | confirmed | confirmed | confirmed | none |
| 12 | Orin NX GPU 918 / 1173 MHz | NVIDIA Super-mode post | confirmed (but Table 2) | — | confirmed (cites Table 1) | Cite Table 2 (re-read). Added Nano 8GB 625/1020 MHz. The I evidence "Table 1 GPU row" is rejected (below). |
| 13 | Power-mode caps 25 W 4 TPC/408 MHz, 15 W 2/612, 10 W EMC 2133 | third-party nvpmodel.conf | unverifiable | confirmed | confirmed | S problem 4 held. Provenance is stated in each src and the notes: MAXN SUPER config plus user modes 5-7, DEFAULT=5. Stays UNVERIFIED. |
| 14 | VLM path 25 W 1,441.5/1,625.7; 15 W 1,662.5/1,908.0; 15 W 5-token 1,189.3/1,434.8 ms | derived | **refuted** | **refuted** | **refuted** | Rebased to the 258.0 ms non-model time: 25 W 1,551.7/1,735.9; 15 W 1,772.7/2,018.2; 15 W 5-token 1,299.5/1,545.0, decode-scaled 1,441.9/1,687.4, uniform 1.90x 1,118.5. ViT/prefill are ASSUMED (upper-bound model, I problem 9). Decode unscaled is CONFLICT (lower bound). The Super basis is preferred (Nano/NX ratios). |
| 15 | Orin NX generation 1.56x/1.90x/1.92x slower than MAXN | arXiv 2412.15352 Table III | confirmed | confirmed | confirmed | S problem 6: the src names the 4-bit column. Unquantized 2.12x/2.30x/2.43x added. |
| 16 | Orin NX draws 14.1-14.8 W in 15 W mode; output tokens dominate | arXiv 2607.09520 | confirmed | confirmed | confirmed | none |
| 17 | Runtime 3.533 h (15 W), 3.608 h (+depth off), 4.462 h (10 W); ≤ 28.26 W for 3 h; FAA ≤ 2.50 h at 34 W | calc.metrics.runtime | confirmed | **refuted** | **refuted** | Rebased on 38.2 W: 2.220 / 2.249 / 3.007 / 3.061 / 3.655 h; OAK-D Pro 2.904; M3 3.236; M3+D1 3.578; FAA 2.225 h at 38.2 W. All ASSUMED (eff 0.85, FM-8). |
| 18 | OAK-D Pro AF 17.61 px, AF 10 cm, 12 MP 30 fps, flood IEC 62471:2006, 6 W typ | Luxonis docs and datasheet | confirmed | — | confirmed | min focus is CONFLICT (datasheet "Auto Focus 8cm - ∞", S problem 7). camera_fps is UNVERIFIED (sensor max; Gen 1 link, I problem 13). Loupe caveat and emitters-off rule added. Power delta corrected to +1.0 W. |
| 19 | OAK-FFC 4P 41 g, 2.5-3 W; IMX378 69° AF, 16.84 px; $209 + 2x $59.99 + $84.99 | Luxonis docs; search extracts | confirmed | confirmed | confirmed | IMX378 price_src is ASSUMED: the $84.99 extract names FF; $79.99 is a second extract; the docs list AF only (E problem 6, I problem 5, S problem 8). E problem 5: USB Gen 1 bandwidth spec added. E problem 8: power-basis and extras caveat added. M3 BOM delta −$16.55 against $430.52. |
| 20 | Arducam B0471 UVC 4656x3496 at 9 fps, 20.52 px, 1.48 W; B0459 15.49 px | Arducam UVC docs | confirmed | — | confirmed | none |
| 21 | DepthAI 3.13.0 aarch64 wheel | PyPI JSON | confirmed | confirmed | confirmed | none |
| 22 | Picus 2 BT + USB, external commands, LH-747041 5-120 µL, LH-747101 100-5000 µL, 2024 list $1,150 | Sartorius pages, promo PDF | confirmed | unverifiable (PDF 403) | confirmed | Commanded mode stated, and user-set volume reporting "not shown" (S problem 13, I problem 12). Licence per pyproject (S problem 14). LH-747101 price marked stale (I problem 10). The Picus `kinds` leaf carries UNVERIFIED in the params instructions. |
| 23 | LH-747041 2026 listings $988-$1,716.04 | search extracts | confirmed | — | unverifiable | none (already UNVERIFIED/CONFLICT) |
| 24 | HoloLens 2 marker tracking: static 1.98 mm/1.81°, dynamic 2.81 mm/1.70° | PMC9515035 Table 1 | confirmed | confirmed | confirmed | S problem 12: F12 and the record now lead with the repo's 2.45 mm per-event STTAR figure. The lever arm is secondary and ASSUMED. |
| 25 | IEC 62471 screen: 45 W/m² at 100 mm, 5 at 300 mm, exempt beyond 67 mm | derived | confirmed | **refuted** | **refuted** | Ω = 1.470 sr, I = 0.680 W/sr: 68.0 / 17.0 / 7.6 W/m² at 100/200/300 mm; exempt beyond 82 mm. All ASSUMED. Flood and dot projector stay off until assessed (I problem 8). |
| 26 | Scratch sim: base 0.794/0.816; pip2 0.822/0.838; voice95 0.838/0.861; pip2+nobal+voice95 0.862/0.879, projected 0.870/0.889 | scratch sim | unverifiable | **refuted** | **refuted** | Re-run on the committed tree (hashes in F14): base 0.781/0.804; pip2 0.799/0.818; voice95 0.821/0.846; pip2+nobal+voice95 0.834/0.855; pip1+nobal+voice95 0.836/0.858; package 0.839/0.859; wells 0.860-0.866 / 0.882-0.886. "Projected" dropped. |
| 27 | R-AI-5 reaches 0.85 within $10k (projected 0.870) | F15 | **refuted** | **refuted** (in #18) | refuted (in #25) | F15 and the summary now say it is not reached: best evidenced 0.836-0.839, or 0.816-0.819 at voice 0.85. voice95 is conditional on FM-17 (I problem 4). |
| 28 | R-AI-8 0.9 not reached with evidenced options | F15 | confirmed | — | confirmed | Numbers updated: best evidenced 0.858-0.859; wells 0.882-0.886, still < 0.9. Needs about 5.2 severity units. |
| 29 | Pipette pair fits only with ME203E dropped and J4012 repriced: $9,895.49; package $9,905.48 | BOM arithmetic | **refuted** | **refuted** | **refuted** | Rebased on $9,414.35 (Entris II, J4012 $1,451.99, Cat6 already in). nobal −$1,943.90. Package (pip1, M3) $8,623.90. Picus pair fits up to $2,546.10 in total. The J4012 reprice and the "+$62.50" paragraph were removed. |
| 30 | Scorer: P1d −0.1/+0.6; honest 25 W −0.6/−0.1; M1+M2+M3 +0.7/+1.3 | scorer | unverifiable | — | unverifiable | Re-run: P1d −0.5/+1.0 (fails R-AI-2 on the Super basis); honest 25 W −1.2/−0.1; M1+M2+M3 +1.0/+1.9 (M3 full effects). |
| 31 | ≤ 200 g head mass not reachable from sourced masses | F9 | confirmed | — | confirmed | none |
| 32 | calc.sources 0 errors, YAML parses, pytest passes | checks | — | confirmed | — | Re-run (below). |

**Lens totals:**

| Lens | Confirmed | Refuted | Unverifiable |
|---|---|---|---|
| Sources | 24 | 3 | 4 |
| Engineering | 16 | 5 | 1 |
| Integrity | 23 | 5 | 2 |
| **All** | **63** | **13** | **7** |

All 13 refutations held, and all were fixed. Five of the 7 unverifiables were resolved or addressed:
- re-runs: S's R-DSP-7 scorer deltas (claim 8), sim numbers (claim 26) and P1d scorer deltas (claim 30), and I's scorer deltas (claim 30);
- S's nvpmodel caps (claim 13): provenance now stated, still UNVERIFIED.

The other two stay UNVERIFIED:
- the Sartorius PDF, which returned 403 to the engineering lens;
- the LH-747041 listings, which are search extracts.

## Rule changes

none

## Fixes made

1. **Rebase.** Every BOM, power, latency, sim and score figure was rebased on the committed rev 1.1 tree (3d1d219). The basis is BOM $9,414.35, load 38.2 W, VLM 1,183.5 ms, fast path 478.7 ms and sim 0.781 / 0.804. Base hashes are in the YAML header, F14 and `rev2-sim-r-ai-options.sim_code_sha256` (S problem 1, E problems 1-3, I problems 1-2).
2. **R-AI-5 verdict reversed.** No evidenced package within $10k reaches 0.85.
   - Absolute committed-tree values replace "projected" figures for 25 variants: 4 new (pip1+nobal+voice85, M3, the package, the package with voice85); the worker's well and other variants re-run.
   - voice95 is conditional (FM-17), and the voice85 sensitivity is shown (S problem 3, E problem 3, I problems 1 and 4).
3. **VLM per-mode totals rebased** to the 258.0 ms non-model time.
   - ViT/prefill scaling is ASSUMED (an upper bound, contradicted by NVIDIA Table 14 and arXiv Table III). Decode unscaled is CONFLICT (a lower bound). The 1.90x-scaled decode and the uniform 1.90x totals were added. The 15 W 5-token range is 1,118-1,687 ms.
   - The Super basis is argued from the Nano/NX ratios. P1d is out of the package until FM-20 (S problem 2, E problems 2 and 9, I problem 9).
4. **Runtime rebased** to 38.2 W. All runtime specs are ASSUMED (eff 0.85, FM-8). M3, M3+D1 and D1-power rows were added (E problem 2, I problem 11).
5. **DM-ADTTR-028:** "no as listed" (single-link 1 + 4 per screen against 2 + 10). Custom build only. The quote now asks for dual-link and about the 5 V supply. The cable and the 5 V lead are noted (E problem 4).
6. **DM-ADTTR-041:** max inputs are CONFLICT against the store page (2560x2560@60, 3840x1920@75). Variant named (S problem 10).
7. **Registration:** the zero-buffer MTP is an ASSUMED floor (DK2 44.6-47.05 ms per the rev 1.1 note). D1 is +0.2/+1.3 until FM-5. Configs 3/4 get conditional R-DSP-7 figures. Constant-ratio break-even 39.3 → 39.2. Derived err/MTP specs are tagged (I problem 3, E problem 7, S problem 9).
8. **NVIDIA post:** Table 1 → Table 2. Orin Nano 8GB 625/1020 MHz and NX 16GB ViT Super gains 1.10-1.25x (Table 14) added (S problem 5).
9. **nvpmodel provenance** stated: MAXN SUPER flashing config with user modes 5-7, DEFAULT=5. Seeed forbids Super on the J401 (S problem 4).
10. **arXiv 2412.15352:** 4-bit column named. Unquantized column added: 46.230/98.056/106.109/112.441 s, i.e. 2.12x/2.30x/2.43x (S problem 6).
11. **OAK-D Pro:** min focus CONFLICT (datasheet 8 cm). camera_fps UNVERIFIED. Loupe caveat on the dot projector. Emitters stay disabled until an IEC 62471 assessment. Power delta corrected from +1.5 to +1.0 W. BOM delta −$1.52 (S problem 7, I problems 8 and 13).
12. **OAK-FFC 4P:**
    - USB 3.1 Gen 1 bandwidth spec added (4.44 + 0.49 Gb/s against 4.0 Gb/s payload; about 23 fps ceiling).
    - Barrel jack, USB up to 10 Gbps and encoder 4K/30 added.
    - Power-basis caveat and unpriced extras noted (FFC cables, enclosure, 5 V lead, ChArUco).
    - BOM delta −$16.55 against $430.52, including the Cat6 (E problems 5 and 8, S problem 8).
    - In the scorer, M3's 33.3 ms capture leaves are ASSUMED (FM-20).
13. **IMX378:** price_src is ASSUMED (AF price not confirmed; FF $84.99 and $79.99 extracts). The docs list AF only. FF minimum focus 500 mm added. Order AF only (E problem 6, I problem 5, S problem 8).
14. **GoggleGear 500:** 49 g (1.8 oz spec-sheet extract), z87 (Z87.1-2020 impact-rated, distributor extract, UNVERIFIED), D3/D4 and otg false added. The saving is −19 to −47 g against the Uvex CONFLICT. Admissible only with a primary Z87.1 marking and FM-1 (S problem 11, I problem 7).
15. **Picus 2:**
    - The host-commanded mode is required; user-set volume reporting is "not shown" (UNVERIFIED).
    - MIT licence per pyproject.toml.
    - LH-747101 $1,150 marked a stale 2024 list.
    - The params instructions give the `kinds` leaf an UNVERIFIED tag.

    (S problems 13-14, I problems 10 and 12.)
16. **F12:** the repo's 2.45 mm per-event STTAR figure is now the primary evidence; the lever arm is secondary and ASSUMED (S problem 12).
17. **IEC 62471:** solid-angle formula (Ω 1.470 sr): 68.0/17.0/7.6 W/m², exempt beyond 82 mm. The first-pass error is explained (E and I refutations, I problem 8).
18. **M1:** removed from the recommended package. Adopted only after FM-2 weighs the engines (E problem 11, I problem 6).
19. **Small mistakes:** DM-ADTTR-016 2.5 W typ (500 mA typ). DM-ADTTR-019 18 g with a shipping-weight caveat (S problem 14).
20. **Tagging:** every derived spec without a URL is now tagged UNVERIFIED, CONFLICT or ASSUMED, per the header rule. The fixer lint found 0 untagged non-URL specs and 0 null values (E problem 10, I problem 11, S problem 9).
21. **Options and package rebuilt:**
    - Options table, ranking and package rebuilt with committed-tree scorer runs, all run together where stated.
    - The J4012 reprice (already applied) and the stale "+$62.50" paragraph were removed.
    - The params-leaf instructions name the Entris II and Seeed USB-RS232 lines and the Cat6 for M3.

## Rejected review points

1. **Integrity verdict on 918/1173 MHz.** It says the figures are in "the Table 1 GPU row" of the NVIDIA Super-mode post. Re-read 2026-12-05: they are in Table 2. Table 1 is the power-mode list. The sources lens was right, and the note now cites Table 2.
2. **The reviewers' rebased numbers.** The direction of these points was accepted, but the numbers were not used. They are:
   - BOM $9,403.07; package $9,769.95, margin $230.05;
   - Picus pair ≤ $2,550.05; M3 −$9.22;
   - sim base 0.774/0.798; pip2+nobal 0.791/0.811; package 0.834/0.855; wellC 0.862/0.883.

   They were computed on the pre-commit working tree: params 4d43e37c, bom b418b145 and model.yaml b03324ec, before the bench-to-model model.yaml and the final rev 1.1 BOM, which adds the $7.33 Cat6. On the committed tree (3d1d219) the figures are:
   - BOM $9,414.35; Picus pair ≤ $2,546.10; M3 −$16.55;
   - base 0.781/0.804; pip2+nobal 0.793/0.813; pip2+nobal+voice95 0.834/0.855; with wellC 0.860/0.882.
3. **Engineering P1d and honest-25 W scorer deltas.** The engineering lens gave P1d +0.1/+1.0 (MAXN) and 0.0/+1.0 (Super), and honest 25 W −0.7/−0.1. These hold only if the per-mode ViT/prefill leaves keep a derived (0.5) grade. Integrity problem 9 (accepted) shows that the TPC×MHz model is an upper bound contradicted by its own sources, so those specs are now ASSUMED. With that honest tag, the scorer gives P1d −0.5/+1.0 and honest 25 W −1.2/−0.1.
4. **Engineering wording "3.06 h at 1,300-1,545 ms".** This was not adopted as written. Decode left unscaled is a lower bound (engineering 9, integrity 9) and TPC×MHz an upper bound, so the note carries 1,118-1,687 ms. Within that, 1,299.5/1,545.0 is the decode-unscaled pair.
5. **Engineering problem 10, read literally.** It asks for "a URL src or an UNVERIFIED/CONFLICT tag on every spec". 37 derived specs carry ASSUMED instead, because they rest on ASSUMED inputs:
   - conversion_eff 0.85;
   - the 3 ms warp;
   - the zero-buffer floor;
   - the TPC×MHz model;
   - 1 W optical output and uniform spread.

   The file header rule and integrity problem 11 require ASSUMED here. UNVERIFIED would overstate their grade (0.5 against 0). The point is accepted in substance: every spec is now flagged.

## Checks

| Check | Result |
|---|---|
| `cd /home/user/windshield-ARHUD/arglasses && python3 -m calc.sources` | `0 source errors; 641 data records` (0 in the item's files) |
| YAML: `yaml.safe_load(data/hifi-rev2-options.yaml)` | parses; 28 records, unique `rev2-` ids |
| Fixer lint: every spec has a URL src or a tag, no null v | 0 issues. 156 URL-sourced (137 untagged + 11 UNVERIFIED + 8 CONFLICT); 117 non-URL tagged (112 UNVERIFIED, 5 CONFLICT); 37 ASSUMED. |
| `python3 -m pytest -q` | `314 passed in 25.20s` (no Python changed by this item) |
| Private score check on the real tree, `ARGLASSES_OUT=$(mktemp -d)`, `python3 -m assistant.sim.run --tier hifi --runs 300 --seed 7` then lofi, then `python3 -m eval.score --quiet` | See the next table. No design or sim file changed, so no score change from this item. |
| Scratch variant runs | Copy of 3d1d219 (params 1ed4791e, bom 26e3c67c, model.yaml 9c4daa02, engine.py 43469db5, perception.py 3adf5c95, run.py a1a94369, trace.py 54df5c72). 300 runs, seed 7. Score with `eval.score.score_tier` and edited params and BOM. Results in F14 and the options table. |
| Read-only git | `git status` / `git diff --stat`: this item changed only its two owned files plus this report. `bench/*` changes belong to another concurrent item. |

The private score check gave:

| Tier | Score | Claimed | Evidence | BOM | Sim |
|---|---|---|---|---|---|
| HiFi | **59.6** | 89.4 | 50.6% | $9,414 | CBC 0.781, protected 0.804, FA 0.60/h, asks 3.51/h |
| LoFi | 65.5 | 92.1 | — | $941 | not this item |

## Issues left

1. **B-53 DisplayModule quote:** send the text in research/hifi-rev2-trades.md (now with the dual-link and 5 V questions). Acceptance: the answers on per-eye mode, dual-link LVDS for the ECX343, buffering, 120 Hz, price, lead time, mass and power are in a data record with the reply reference, and a6 is marked resolved or failed.
2. **FM-20:** on the J4012 with the J401 JetPack 7.2 image, measure Qwen3-VL-4B ViT, prefill and decode at 15 W and 25 W with the real prompt and a 5-token answer. Meanwhile, stream an OAK at 4056x3040 over the planned USB path (Gen 1 adapter and a Gen 2 cable). Acceptance: MEASURED logs replace the ASSUMED per-mode leaves and the ASSUMED 33.3 ms capture leaf, and P1d is accepted (VLM ≤ 1.5 s) or dropped.
3. **FM-5:** measure MTP for the chosen chain at 0 and 1 buffered frames, with and without late warp, and fit the residual model. Acceptance: a MEASURED log feeds `tracking.motion_to_photon_ms` and `prediction_residual`, and R-DSP-7 is recomputed.
4. **HiFi designer (B-44 rev 2):** apply the recommended package:
   - voice 0.95 with a blocking-UI note and the voice85 sensitivity;
   - one Picus 2 LH-747041 entry in commanded mode, with the `kinds` leaf UNVERIFIED;
   - the Entris II and Seeed USB-RS232 removed;
   - the OAK-FFC 4P set, with the Cat6 removed and the IMX378 price_src ASSUMED.

   Acceptance: a private scorer run gives about 61.2 / 92.3 (±0.3) at a BOM ≤ $8,700, R-SNS-1 ≥ 16 and R-SNS-5 ≥ 2, with calc.sources at 0 errors. M1, M2 and P1d are not applied until FM-2, FM-1 + Z87.1 and FM-20.
5. **R-AI-8 channels:** research a connected pH meter (WL-4 ph_skipped) and higher-recall step recognisers (AM omissions). Acceptance: at least one sourced option whose scratch sim (300 runs, seed 7, committed tree) gives protected ≥ 0.9, or R-AI-5 ≥ 0.85, with `well_alerts` false and FA ≤ 1.0/h.
6. **FM-2:** weigh the OAK-FFC 4P with 2x OV9282, the IMX378 and cables, the OAK-D Pro AF, and the DMGTX engines. Acceptance: MEASURED masses replace the ASSUMED module mass, the UNVERIFIED 91 g and the 19.5/25 g CONFLICT.
7. **Prices.** Read the shop.luxonis.com IMX378 AF price, a 2026 LH-747101 price and a primary 3M Z87.1 marking for the GoggleGear 500. Acceptance: URL-graded specs replace the ASSUMED/UNVERIFIED ones in `rev2-luxonis-oak-ffc-imx378`, `rev2-sartorius-picus-2-lh-747101` and `rev2-3m-goggle-gear-500`.
8. **Integrator:** rebuild research/INDEX.md with `python3 research/make_index.py`. Acceptance: INDEX.md lists research/hifi-rev2-trades.md.
9. **Planner:** acceptance 10 of this item reads "URL src or an UNVERIFIED or CONFLICT tag". Acceptance: the plan template accepts ASSUMED as a flag, or states that derived specs resting on ASSUMED inputs must carry ASSUMED.

## Follow-ups

- B-53 quote (issue 1); FM-5 (issue 3); FM-20 with a Gen 2 cable option (issue 2).
- FM-2 masses (issue 6); FM-1 GoggleGear clearance.
- FM-17 spoken-confirmation compliance with a blocking UI.
- FM-12 Picus latency, API manual and user-set volume reporting.
- FM-18 OAK-D Pro IR marker-to-tip accuracy (only if the well channel is pursued); an IEC 62471 assessment with the SFH 4725AS radiance before any emitter use.
- The integrator re-run of eval/ will show HiFi R-AI-5 0.781 / R-AI-8 0.804 (eval/sim_hifi.json still has cycle 1's 0.802 / 0.826).
- research/INDEX.md rebuild.

## Open questions

1. Will DisplayModule build a dual-link (2 + 10 pair) LVDS variant of DM-ADTTR-028 at about the listed price, and does it buffer frames?
2. Which clocks did the TensorRT-Edge-LLM Orin NX benchmark run at, and what does Seeed's non-Super nvpmodel config cap at 15 W and 25 W?
3. Does an OAK hold 12 MP at 30 fps over the rev 1.1 USB 3.1 Gen 1 link, or is a Gen 2 path (or encode or crop) needed?
4. Does the Picus 2 report a user-set volume at all, or only completed commanded actions?
5. What spoken-confirmation compliance does a blocking UI actually reach at the bench (0.85 against 0.95 moves R-AI-5 by about 0.02)?
