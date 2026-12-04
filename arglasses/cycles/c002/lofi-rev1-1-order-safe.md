# Cycle 2 item lofi-rev1-1-order-safe: LoFi rev 1.1: order-safe BOM (worst case <= $975, no CONFLICT, extract prices re-tagged, order sheet), sourcing of ASSUMED sim-input/latency/mass/power leaves, option B priced (B-21, B-42)

Fixer report, 2026-12-04. Role designer-lofi, backlog B-21 and B-42.

## Summary

The worker produced LoFi rev 1.1, with these changes:

- a Pi 5 2 GB, backed by a RAM budget;
- one retainer plus two printed G2 tether clips;
- every search-extract price re-tagged UNVERIFIED, and both cycle-1 CONFLICT prices settled;
- a 12-line order sheet and an order-day checklist;
- option B priced and not adopted.

Three red-team lenses agreed on four major problems, and all four held:

1. `safety.retained` still cited a cord that no longer holds the G2.
2. The worst case met $975 only under an exclusion rule narrower than the plan's.
3. The PETG worst-case price came from a different SKU on a wholesale-only store.
4. `power.conversion_eff` was a cross-product proxy written as `derived:`.

The Pi order line was also the dearest source, chosen because its page was readable. The OCR RAM figure holds only for detection inputs of at most 768 px. Every reviewer point was checked, and the fixes were made inside the four owned files.

Headline after fixes:

- **BOM: $941.32** (Pi now PiShop $77.50; it was Seeed $85.25).
- **Worst case: $970.15** under the stated rule (maker, authorised reseller or first-party US retailer; same SKU). It is **$980.89 under the plan's literal rule**, which counts a Newegg Pi listing whose seller is not shown.
- **No BOM price source carries CONFLICT.**
- **5 of 15** listed ASSUMED leaves are sourced, not 6.
- **Private score:** LoFi 66.2 (rev 1) → 66.6 (worker) → **65.8** (after fixes), with no hard fail. The −0.72 from the fixes is an honest regression (R-SAF-4 −0.40, Pi order source −0.32).

Acceptance is **not fully met**:

- **Acceptance 5 fails:** 5 of 15 leaves are sourced, and 6 are required.
- **Acceptance 1 holds only if the integrator adopts the narrowed worst-case rule.** The rule is listed under Rule changes.

## Files

All edits are inside the item's four owned files plus this report:

- `/home/user/windshield-ARHUD/arglasses/designs/lofi/design.md`: sections 0-11. Sections 2d, 5b-5d and 9 were rewritten, and Q15-Q18 were added.
- `/home/user/windshield-ARHUD/arglasses/designs/lofi/params.yaml`:
  - `safety.retained`, `power.conversion_eff`, both `relay_to_phone` terms, `audio.asr_noise_dba` (note and comment), `camera.exposure_ms` and the `mass.head.retainers` note;
  - the header and `power.items` comments.
- `/home/user/windshield-ARHUD/arglasses/designs/lofi/bom.csv`: line 2 goes from $85.25 to $77.50, with new notes on lines 1, 2, 6, 10 and 11.
- `/home/user/windshield-ARHUD/arglasses/data/lofi-parts.yaml`:
  - the worst-case header rule is restated;
  - the `rpi-5-2gb` order source moves to PiShop (Seeed duties quoted; Newegg listings recorded);
  - notes revised for the SD-card variant, the U6248 Newegg URL and Arducam post, the Baseus proxy and cable, the Croakies listings and the PETG SKUs;
  - new record `arducam-b0474-imx708-usb3`.

Not edited:

- `data/sensing-compute-power.yaml` and `data/perception-channels.yaml` (side lanes);
- `eval/`;
- any Python.

The orchestrator's WIP snapshot commit 1e455a2 caught a mid-fix state of params/bom/parts while this fixer was working. The working tree is the final state.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity. "conf" = confirmed, "ref" = refuted, "unv" = unverifiable, "—" = not reviewed by that lens.

| # | Claim (worker) | Source | S / E / I | Fix |
|---|---|---|---|---|
| 1 | Pi 5 2 GB is USD$85.25 at Seeed, SKU 102111005, limit 1 per account, no stock shown | Seeed page (WebFetch) | conf / conf / conf | The order line moved to PiShop $77.50 (extract). Seeed stays as the worst case and the stock fallback. The page's "Shipping and duties calculated at checkout" is now quoted. |
| 2 | Official list price of the 2 GB is $77.50 since 2026-10-01 | raspberrypi.com news post (WebFetch) | conf / — / conf | none |
| 3 | Active Cooler $5 is the 2023 launch list price; current US retail $9.99-15.00 | launch post (read); retail extracts | unv / unv / conf | none: retail prices already UNVERIFIED |
| 4 | SD card $24.95 at PiShop and SparkFun; no US retailer at $9.95 | extracts | unv / unv / unv | Added the order-day check of which PiShop variant is $19.95 or $24.95, and substitute S8 |
| 5 | BOM 12 lines $949.07, no CONFLICT, evidence 0.86 | bom.csv, calc.sources | conf / conf / conf | Superseded: $941.32, evidence 0.82 |
| 6 | Worst case $970.15, every line at the highest same-SKU US price | record notes | unv / ref / ref | **Fixed.** The PETG $22.99 is relabelled a cross-SKU ceiling (PolyLite, $1,000 wholesale minimum). The rule is restated as narrower than plan step 2c. A sensitivity table now shows $980.89 under the literal rule. Croakies and Newegg Pi listings recorded. |
| 7 | Counting Newegg PETG $45.52 gives $992.68 | extract; arithmetic | conf / conf / conf | Arithmetic is right. The listing is the Clear colour from a marketplace seller (S), so it is a different SKU and excluded for that reason. |
| 8 | With the 4 GB board the worst case is $1,014.90 | arithmetic | conf / conf / conf | none |
| 9 | PP-OCRv5 ncnn peaks at 335.7 MB on a Pi 4B | avafly README at 611e5bf (read) | conf / conf / conf | Added the config.json source (max_side_len 768, fp16 false, cls on; re-read by the fixer). The figure is stated as valid only for crops of at most 768 px. |
| 10 | Picamera2 buffer 47.8 MB; 6 buffers 286.7 MB | picamera2.py (read) | ref / conf / — | **Fixed.** The fixer re-read picamera2.py lines 917-939: the video default is buffer_count=6, XBGR8888. Six full-resolution buffers come to 358.3 MB. |
| 11 | zxing BitMatrix is 1 B/px | BitMatrix.h (read) | conf / conf / — | none |
| 12 | Pi OS Lite idle 266 MB | extracts | unv / unv / — | Added a units note (177 MiB = 185.6 MB) |
| 13 | RAM 709 MB (67% free); 900 MB (58%) with 6 buffers; margins 794 / 603 MB | arithmetic | ref / conf / conf | **Fixed:** 972 MB, 55% free, margin 531 MB. MemTotal caveat added; the 55-67% range is carried through design.md, params, bom and record. |
| 14 | Hot swap: $970.15 + $21.49 = $991.64 > $975 | extract; arithmetic | conf / conf / conf | none |
| 15 | B0471: 4656 px, 65° H, motorised focus, 9 fps, 1.48 W | docs.arducam.com (curl) | conf / conf / conf | Added the B3 row and record for B0474 (fixer re-read the docs row: 66° H, motorised focus, 1.36 W max) |
| 16 | B0471 $129.99; mass not published | extract | unv / — / — | none |
| 17 | B0471 label_px 20.5; worst case $1,004.71-1,019.71 | derived | conf / conf / conf | BOM figure updated to $980.62 |
| 18 | Pi 5 on a 3 A source limits USB to 600 mA; fan shares it | raspberrypi/documentation (read) | conf / conf / conf | none |
| 19 | asr_noise_dba 63.8 dBA derived | NASA CR-3547, sii.py, arXiv 2403.19217, IEC table, arXiv 2109.07930 | conf / conf / conf | Wording: "not a bound" instead of "a lower estimate". The +10 dB threshold is an unweighted mix SNR, and "satisfactorily" describes noise-trained networks (Fig. 4). The fixer re-read the arXiv text; Fig. 1's caption says only that accuracy "decreases significantly". |
| 20 | aim_pitch 10° from Sprague et al. 2015 | PMC4507831 (read) | conf / conf / conf | none |
| 21 | relay_to_phone 10 ms | arXiv 2003.03584v1; WiFiSeer (read) | conf / conf / conf | Topology difference appended to both srcs (Pi is the hotspot client). M2 now tests Pi power save on and off. |
| 22 | conversion_eff 0.81 as a derived proxy | mi.com extracts | unv / ref / unv | **Fixed.** Re-tagged `UNVERIFIED: proxy, not a derivation` (the FC41 is a 4S 14.6 V pack). Grade unchanged at 0.5. Acceptance 5 is now 5 of 15. |
| 23 | well.frames 3 from the research note F8 L1 row | research note | conf / conf / conf | none |
| 24 | Head mass 132.2 g; runtime 3.9-9.0 h | params; arithmetic | conf / conf / — | none |
| 25 | Scorecards 65.1/93.3/50.0% → 65.4/92.1/54.5% | worker scratch runs | conf / conf / conf | Superseded by the fixer's three-way run on today's simulator (Checks) |
| 26 | Per-row deltas sum +0.38 | scorecards | — / conf / conf | The fixer reproduced +0.38 (rev 1 → worker) |
| 27 | Grade points 33.5 → 36.5 | calc.params + leaf_grade | — / conf / — | Now 36.0 (`safety.retained` 0.5 → 0) |
| 28 | sha256 of the worker's copy | sha256sum | conf / — / conf | none |
| 29 | U6248 docs: up to 15 m, Pi 5 and CM V3, no software | docs.arducam.com (curl) | conf / — / — | none |
| 30 | Newegg $88.99 10 m kit is at /p/0SE-06D9-00001 | record notes | ref / — / — | **Fixed:** the URL is /p/3C6-02VD-009A9 (red-team extract). 0SE-06D9-00001 is a CSI-to-HDMI module. |
| 31 | G2 A $599; $758 and $828 are bundles | evenrealities.com (curl) | conf (but $948 missing) / — / — | Added the $948 bundle (the fixer re-read the page: offers 599, 758, 828, 948) |

New claims added by the fixer, each with its source:

- Picamera2 `create_video_configuration`: buffer_count=6, main "XBGR8888" (https://raw.githubusercontent.com/raspberrypi/picamera2/main/picamera2/picamera2.py, read 2026-12-04).
- avafly config.json: `"max_side_len": 768`, `"fp16": false`, cls `"enable": true` (raw.githubusercontent at 611e5bf, read).
- G2 A page carries four offers, 599/758/828/948 (curl, read).
- B0474 docs row: "75°(D)x66°(H)x41°(V) Motorized Focus 5 V +/- 5% Max: 1.36W , Min: 0.75W" (docs.arducam.com, curl).
- B0474 price $144.99 and 4608x2592@10fps (red-team search extract, UNVERIFIED).
- https://www.arducam.com/?p=81345: curl returns the Arducam home page (title "Simplifying embedded vision for all"), so no price can be read there.
- Newegg Pi 5 2 GB $95.99 from a Klarna price-comparison extract with no seller shown; Newegg $89.99 on a garbled category-page extract (search extracts, 2026-12-04).
- Croakies Terra System XXL ends $16.00 at Ecology Sports (search extract). Zoro's "Extra Large, Assorted" unit could not be settled (one search, no result).
- No FC41 rated capacity at 5 V was found in search; listings give only "20000mah (5000mah x 4pcs), 14.6V/73Wh" and 5 V 3 A outputs.

## Rule changes

One proposed interpretation, not adopted on the fixer's own authority. **The integrator must rule.** No requirement target, weight or simulator constant was changed.

- **R-BUD-1 order-safety worst case (plan step 2c, acceptance 1).** The proposed reading: every line at the highest US price seen for the same SKU from the maker, an authorised reseller or a first-party US retailer. Excluded, each named with its reason in design.md section 5b:
  - a different SKU (colour, end size, pack or product line);
  - a third-party or rebranded marketplace listing;
  - a listing whose seller is not shown;
  - a non-US price;
  - a bulk-minimum offer.

  Effect:
  - Under this reading the worst case is $970.15 (meets ≤ $975).
  - Under the plan's literal reading ("the highest price any of your sources shows for it") the Newegg Pi 5 2 GB at $95.99 (seller not shown) counts, giving **$980.89, which fails**.
  - Also counting the Zoro Croakies listing as the same SKU gives $1,002.18.
  - Plan step 2c's cut order (pouch, retainers, PETG spool) has no sourced cut left. If the literal reading is ruled, acceptance 1 is failed. It must not be met by re-defining the rule.

## Fixes made

1. **`safety.retained` set to ASSUMED** (all three lenses).
   - src now: `ASSUMED: the G2 is retained only through two printed PETG tether clips ... replace with M23`.
   - `tag: UNVERIFIED` and the stale rev-1 note removed.
   - R-SAF-4 evidence 0.50 → 0.00 (−0.40). design.md sections 1, 4, 7 and 9 updated.
2. **Pi order line moved to PiShop $77.50** (E, major; S minor). Plan step 2b asks for the cheapest in-stock Pi.
   - No reseller shows stock for certain. PiShop sells at the official list price, read on raspberrypi.com. Seeed's page (re-read by the reviewers) says "Shipping and duties calculated at checkout".
   - Seeed $85.25 (read) stays as the worst case and as the stock fallback, with duties added at checkout (section 5d step 2). SparkFun $70 (probably stale) is substitute S2.
   - BOM $949.07 → $941.32. R-BUD-1 evidence 0.86 → 0.82 (−0.32).
3. **PETG worst case relabelled** (E, major).
   - $22.99 is PolyLite PETG on the Polymaker wholesale store, which has a $1,000 minimum. It is kept as a conservative cross-SKU ceiling; the only same-SKU price seen is $19.99.
   - S3 changed from the wholesale sale price to Staples white $18.99 (saves $1.00).
   - The Newegg $45.52 is re-described as the Clear colour from marketplace seller KulievFrame (S, minor).
4. **Worst-case rule made consistent and honest** (E and I, major).
   - The data-file header and design.md 5b now state the same rule.
   - The rule is flagged as narrower than plan step 2c, with a five-row sensitivity table: $970.15 / $980.89 / $1,002.18 / $1,024.71 / $1,086.46.
   - Listed as a proposed rule change, and Q15 rewritten.
5. **Croakies listings recorded** (S, major).
   - Zoro "Terra System Extra Large, Assorted" $31.29: unit and end size not shown, so not counted. It is +$21.29 in the sensitivity table.
   - REI 174104 indexed as "Terra XL".
   - Target 12-inch $9.95.
   - Ecology Sports XXL ends $16.00 (found by the fixer).
   - Order-day end-size check added (section 5d step 3), plus Q17.
6. **Newegg Pi listings recorded** (I): $95.99 via a Klarna extract, seller not shown; $89.99 on a garbled category-page extract. Both feed the sensitivity table.
7. **U6248:**
   - Newegg URL corrected to https://www.newegg.com/p/3C6-02VD-009A9 (S).
   - Arducam ?p=81345 recorded as unreadable (curl returns the home page). An order-day check was added and no price is entered.
   - "No cheaper same-SKU source" sentence corrected.
8. **`power.conversion_eff` re-tagged** `UNVERIFIED: proxy, not a derivation` (S and E). It states the 4S 14.6 V versus 3.7 V-class difference and follows the `cooler_fan` precedent. Grade unchanged at 0.5. Acceptance 5 is reported as 5 of 15, not met.
9. **RAM budget (2d):**
   - Six-buffer case corrected to XBGR8888: 358.3 MB, total 972 MB, 55% free, margin 531 MB (S).
   - config.json added as the source of the 768 px, fp32 and classifier-on details (S).
   - "Valid only at det max_side_len 768" stated (E).
   - MemTotal and MiB note added (E).
   - The "55-67%" range carried through design.md, params, bom and the record.
10. **OCR crop condition** (E, major).
    - Section 6 step 4 now says: OCR runs on crops of at most 768 x 768 px, never full-frame detection (36x the pixels, about 24 tiled passes).
    - The crop-location rule is left open with named candidates (Q16).
    - M5 adds the localisation hit rate. M28 adds max_side_len 768 on real crops and a two-buffer allocation check.
11. **relay_to_phone:** topology note appended to both srcs. M2 now toggles the Pi's and the phone's power save (S).
12. **audio.asr_noise_dba:** note changed to "not a bound". It states the unweighted mix-SNR threshold, the noise-trained Fig. 4 context and the replaced G2 mic position. The comment says Fig. 1 was read from the figure. Kill fact (g) updated (S and E).
13. **camera.exposure_ms:** src shortened to the design setting. The blur check, with the 10 dps marked as the ASSUMED R-SNS-3 reference, moved to the note. Added to section 9's leaves-changed table (S and I).
14. **G2 bundles:** "$758, $828 and $948" in bom.csv line 1 and section 5b (S).
15. **Option B3 (B0474)** row added to the section 3 trade table, with new record `arducam-b0474-imx708-usb3`:
    - 20.0 px if 4608 px wide;
    - 272 mA;
    - worst case $1,019.71;
    - not adopted (S and E).
16. **Order sheet:**
    - per-row Seen column;
    - nine vendors, with lines 2-4 consolidated at PiShop;
    - shipping-per-vendor and consolidation step;
    - SD-variant check and substitute S8 (PiShop $19.95, if it is the same card);
    - S1-S8 save $39.95-45.95 (S and E).
17. **Cable C4:** the FC41 built-in cable length is not published. An order-day cable line is named if it does not reach the pouch, and M10 checks the reach (E).
18. **Section 9:** re-measured from one scratch copy as before / worker / after. Every number in sections 1, 3, 5, 10 and 11 follows ($941.32, $58.68 headroom, phone total $1,111.31, option E $1,011.32).

## Rejected review points

- **E's and I's "confirmed" on the six-buffer RAM figure (286.7 MB, 900 MB, 58%).** Rejected. picamera2.py `create_video_configuration` (lines 917-939, read by the fixer) defaults main to XBGR8888 at 4 B/px, so the sources lens is right: 358.3 MB, 972 MB, 55%.
- **E's and I's premise that the Newegg $45.52 PETG is a "same-SKU" listing**, so that the plan's rule gives $992.68. Rejected. The sources lens's extract titles it "Polymaker PETG Filament 1.75mm 1kg Clear ... PolyLite PETG" from seller KulievFrame. That is another colour and line than the BOM's grey PB05003, so even the literal rule ("the highest price ... for it") does not reach it. The literal-rule figure is $980.89, driven by the Newegg Pi listing, not $992.68.
- **S's example fix "substitute a single-SKU retainer such as the Target 12-inch Terra at $9.95".** Not applied:
  - it is a search extract with no mass;
  - it is a different cord from the Terra System whose mass the head-mass leaf cites;
  - it would not resolve the Zoro question;
  - the line stays REI 174104, with an order-day end-size check.
- **E's suggested ROI rule ("e.g. a fixed label zone from the 10 deg aim, or a 2D-code-anchored box") as a stated design rule.** Applied only as a constraint (≤ 768 px crops, no full-frame detection) with named candidates. Choosing one now would be an unsourced design claim, so it is open question Q16, decided by M5 and M20.
- **E's characterisation of the Seeed choice as "score gaming".** Not adopted as a finding of intent. The worker's stated reason was conservatism: the highest price, readable. The fix was still applied, because the plan asked for the cheapest in-stock source and the buyer pays Seeed's duties.

## Checks

| Command | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` | `0 source errors; 637 data records` |
| `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))"` on `data/lofi-parts.yaml` and `designs/lofi/params.yaml` | both parse |
| BOM check (python csv + `calc.sources.check`) | 12 lines, total **$941.32**; grades G2 1.0, the other 11 lines 0.5; dollar-weighted 0.818; no BOM source or cited record price_src contains CONFLICT |
| Derived-src check over `calc.params.load_params('lofi')` | no params src starting with "derived" contains "assum" |
| `python3 -m pytest -q` | **314 passed** in 25.6 s (no Python changed) |
| Leaf grades (`calc.params` + `calc.sources.leaf_grade`) | rev 1 33.5 pts (18 at 1.0, 25 at 0) → worker 36.5 (18, 19) → after **36.0** (18, 20). Diffs: the six leaves 0 → 0.5; `safety.retained` 0.5 → 0.5 → 0. |
| Private sim/score, one scratch copy `/tmp/claude-0/s/889169790501/scratchpad/fixrun.s063`, 300 runs, seed 7, `--tier both`, private `ARGLASSES_OUT` per run, owned files swapped to rev 1 (33c14e6), worker (6586481) and after (working tree) | LoFi **66.2 / 93.3 / 50.0%** ($989) → **66.6 / 92.1 / 54.5%** ($949) → **65.8 / 92.1 / 53.7%** ($941). No hard fail in any. HiFi 60.5 in all three. |
| Per-row deltas, rev 1 → after (weighted points) | R-BUD-1 −1.36 (re-tag −1.04, Pi source −0.32); R-SAF-4 −0.40; R-SNS-4 −0.20; R-AI-4 +0.26; R-AI-5 +0.26; R-WER-1 +0.22; R-AI-6 +0.19; R-WER-2 +0.17; R-AI-2 +0.16; R-AI-1 +0.14; R-AI-8 +0.13; R-AI-7 +0.10; others 0. Sum −0.34 (worker +0.38, fixes −0.72). |
| sha256 (first 16 hex) of the copy | engine.py 43469db59f4eec14; sim/perception.py 3adf5c951e30f7b5; sim/run.py a1a9436986d8b5da; sim/trace.py 54df5c725d54d59c; sim/model.yaml b03324eca23b6b4f; calc/sources.py f01d7eb94d6017fe; calc/metrics.py 0d07e1ec79d12ae9; eval/score.py f198280ae027e041 |

Nothing was written to `eval/`. No git commit, push, checkout, reset or stash was run.

The fixer used 4 of its 4 web searches:

1. Zoro Croakies: no result.
2. Newegg Pi 5 2 GB seller: Klarna $95.99, seller not shown.
3. FC41 5 V rated capacity: not published.
4. Croakies Terra XL: Ecology Sports XXL $16.00; Zoro unresolved.

Hosts refused: zoro.com and www.newegg.com (DNS not resolved). The integrity reviewer noted an earlier scratch-path collision in `.../scratchpad/rt`. This fixer used only fresh `mktemp` directories (`fixrun.s063`, `out.*`) and never touched `rt`.

## Issues left

1. **Integrator ruling on the worst-case rule (acceptance 1).**
   - Record in `cycles/cycle-002.md` whether seller-unknown or marketplace listings count.
   - Acceptance: if they count, mark acceptance 1 failed and open a backlog item: "Pi 5 2 GB re-priced on a readable page and the Newegg $95.99 seller identified; worst case ≤ $975 under the ruled reading or the order deferred".
2. **Acceptance 5, 5 of 15.** Source a sixth leaf honestly, most likely `power.conversion_eff` from the FC41's own rated 5 V capacity, read on the delivered unit's label or the manual.
   - Acceptance: the leaf's src cites only FC41 inputs (a URL, or `MEASURED: <label photo/log>`), with no other product in the chain.
   - Alternatives: M3 or M4 measured on the Pi.
3. **OCR crop localisation (Q16).** Choose and document how the ≤ 768 px label crop is found.
   - Acceptance:
     - design.md section 6 states the rule;
     - its time is added to the R-AI-1 path in params (a new latency leaf, sourced or ASSUMED with its M#);
     - M5 logs the localisation hit rate on 200 real labels, with ≥ 95% of labels fully inside the crop.
4. **R-SAF-4 retention (M23).** Print the clips and run M23 (20 shakes and 20 bends, both clips then one clip, pull-off force per clip).
   - Acceptance: `safety.retained` cites `MEASURED: <log>` and the safety officer's signed acceptance force. Evidence returns to ≥ 0.5.
5. **Croakies variant (Q17).** Settle the end size that fits the OG110AF temple (M12), whether REI 174104 is the XL cord, and whether the Zoro "Extra Large, Assorted" $31.29 is one cord.
   - Acceptance: the record notes give the unit and end size of every Terra listing, and the worst case is recomputed.
6. **RAM on the 2 GB board (M28).**
   - Acceptance: a committed 30-min `free -m` log with minimum MemAvailable ≥ 30% of MemTotal and no swap-in, using two 4608 x 2592 buffers and OCR at max_side_len 768, cited as MEASURED.
   - If it fails, re-open the budget (4 GB worst case $1,014.90).
7. **Order day (section 5d).**
   - Acceptance: a dated copy of the order sheet with all 12 lines re-priced, shipping per vendor, the line 4/6/10 checks done, and total ≤ $1,000 after any S1-S8.
8. **Option B2 (B0290).** Rendered or datasheet specs and a weighed module mass.
   - Acceptance: a data record with read specs and a measured mass, and the trade row re-evaluated. Its worst case would be about $964.71.

## Follow-ups

- **Side lane, owner of `data/sensing-compute-power.yaml`.** In `stack-scp-lofi-pi5-belt.price_src`, the quoted lofi-parts prices are stale. Fix them:
  - item (5) cooler: $15 "(CONFLICT $5 / $15, higher used)" → $12.95;
  - item (6) SD: $9.95 "(CONFLICT ...)" → $24.95;
  - items (7) FC41 "(vendor page)" and (9) pouch "(Evike)": the records are now UNVERIFIED search extracts;
  - re-sum.

  Acceptance: the itemised total matches the cited records.
- **calc owner.** `calc.sources` does not check prices quoted inside other records' derived price_src strings, which is how the stale prices above pass.
  - Acceptance: the lint flags a > 5% mismatch between a quoted `data/<file>.yaml#<id>.price_usd` figure and the record.
- **calc owner (known loophole).** `check()` grades any params src starting with `derived` at 0.5 even when it names an assumed input. The fixer removed the only LoFi instance (`camera.exposure_ms`).
  - Acceptance: `check()` returns 0 for a params `derived:` src that contains "ASSUMED" or cites a reference constant tagged ASSUMED.
- **First measurements:**
  - M7-M10 kitchen-scale masses: about +4.0 grade points, LoFi evidence about 60%;
  - M19 ASR versus noise at 60/65/75/85 dBA;
  - M2 relay with Pi and phone power save toggled;
  - M15 FC41 Wh at 5 V.

  Each is accepted when its leaf cites a committed MEASURED log.

## Open questions

1. Worst-case reading (design.md Q15): does plan step 2c count seller-unknown and marketplace listings? It is $970.15 versus $980.89.
2. Hosts to allow, so extracts become reads:
   - retail: pishop.us, adafruit.com, sparkfun.com, canakit.com, microcenter.com, robotshop.com, baseus.com, shop.mcrsafety.com, rei.com, staples.com, evike.com, quill.com, zoro.com, us-wholesale.polymaker.com;
   - added by the fixer: www.newegg.com, target.com, www.klarna.com, ecologysports.com, bhphotovideo.com, matterhackers.com;
   - vendor and docs: www.arducam.com product pages (they return 403 or the home page), files.seeedstudio.com, magazine.raspberrypi.com, www.mi.com.
3. Shipping and sales tax across nine vendors are not in R-BUD-1; only the G2's $15 is known. Should the budget rule count them? (Q14)
4. Does R-BUD-1 count the user's phone? At $169.99 the build is $1,111.31. (Q2)
5. G2 microphone positions and the SDK's array gain are unpublished. Both bound R-SNS-4, and 63.8 dBA is not a bound in either direction. (Q10)
6. The OG110AF mass and Z87+ marking have no readable primary page, so `safety.z87` stays UNVERIFIED and `mass.head.protector` stays ASSUMED (M7, M26; plan step 7).
7. Is the FC41 built-in USB-C cable long enough to reach the belt pouch from a pocket? (C4, M10)
