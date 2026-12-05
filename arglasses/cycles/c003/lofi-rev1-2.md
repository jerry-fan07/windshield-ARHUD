# Cycle 3 item lofi-rev1-2: LoFi rev 1.2: route C (nothing on the protector), primary reads of the Z87 marking and the 0.5-graded prices, Pi re-price, gateway display path and RAM lines, BSL-2 protocol, rev 1.2 order sheet within $1,000

Fixer report (red-team fixes on the worker's rev 1.2), 2026-12-05.

## Summary

The three lenses (sources q3, engineering q3, integrity q4) refuted 9 of the worker's claims and raised 35 problems.
I checked each one. Most held and are fixed in the four owned files. Two review points are rejected (below).

Headline after fixes:

- **BOM $952.44 over 14 lines** (was $945.35 over 13). The three fixer changes:
  - the adult Chums cord at $9.99 (Campmor); the worker's $8.99 Sportsman's listing is the youth model;
  - the Condor pouch at its $19.25 minimum advertised price, not the $16.95 CONFLICT extract;
  - a new 7 ft 24 AWG Cat6 link cable, $3.79. The kit cable is too short for the route C path: the ANSUR II lower bound
    is 855 mm at p50 and 948 mm at p99, before pouch run and slack.
- **Worst case $984.27** under the cycle-2 ruling. Headroom under $1,000 is $15.73. This is $9.27 over the $975 margin.
  Counting the seller-unknown listings too gives $1,001.26, $1.26 over (open question 6).
- **`safety.retained` is back to ASSUMED.** The cord's grip on the G2 tip is unpublished, the strap assembly is held only
  by its band, and the protector is not retained. R-SAF-4 evidence goes 0.5 → 0, −0.40 points.
- **Display path corrected.** Fast text goes to one full-screen container, and the newest pending text replaces older
  ones. The old text claimed one container per cue class.
- **Other text fixes:** BSL-2 reasoning, enterprise-firmware wording, slip sources, the stale wear-gate hash and the
  B-57(6) count.
- **Engineering gaps closed:** gateway RAM line, temple-tap limits, D3 goggle steps, aim parallax, carrier drawing, G2
  battery and M1 full load.

Private score on HEAD-f6af679 copies: before (rev 1.1) 63.5 → worker 63.0 → after 62.6. Evidence 52.2% → 54.3% → 53.6%.
No hard fail. A repeat run on a HEAD-798e649 copy gave the same 62.6. All regressions are honest:

- R-WER-1 −1.37: the strap's 80 g, the carrier and the protector's own mass;
- R-SAF-4 back to 0;
- R-BUD-1 −0.02 for the three 0.5-graded fixes.

**Acceptance is not fully met:**

- Clause 4, B-56: no Approved Reseller offer page was read, and the Newegg seller is still unnamed.
- Clause 9: pytest has 1 failure, in an unowned test.
- Clause 8, B-57(6): five or six sourced leaves, depending on how replaced leaves count (integrator's call).

## Files

Owned, edited:

- `arglasses/designs/lofi/design.md`: sections 0-11 revised. Section 9 is rewritten with the before / worker / after
  numbers.
- `arglasses/designs/lofi/params.yaml`: `safety.retained` is ASSUMED. Notes corrected: gateway_queue,
  aim_pitch_deg, cable_head_share, hot_swap. The RAM comment and the label_matcher comment are updated.
- `arglasses/designs/lofi/bom.csv`:
  - 14 rows; new line 14 is the Cat6 cable; Chums $9.99; pouch $19.25;
  - the Pi note quotes the maker's maximum-price line;
  - refusal notes name the sandbox proxy;
  - the PETG line is `head_worn` true as the carrier's priced line (acceptance 2).
- `arglasses/data/lofi-parts.yaml`:
  - new record `monoprice-cat6-patch-7ft-2306`;
  - Chums moved to the adult model from Campmor; Condor at its MAP price;
  - the Pi `list_price_usd` source quotes "abide by our official published maximum prices";
  - every 0.5 `price_src` names host, tool and error, plus the WebFetch result or "WebFetch not tried";
  - `z87_plus` adds connect.mcrsafety.com (HTTP 000) and the WebFetch ENOTFOUND results for www.mcrsafety.com and
    mcrsafety.com;
  - TELESIN thumbscrew from B&H.
- This report.

Not touched: everything else. No git commit, push, checkout, reset or stash. Nothing was written under build/.

## Claims

Verdicts are listed in lens order sources / engineering / integrity: C confirmed, R refuted, U unverifiable, P raised as
a problem only, — not reviewed. "My check" is my own verdict.

| # | Claim (worker) | Source | S / E / I | My check | Fix |
|---|---|---|---|---|---|
| 1 | BOM nominal $945.35, 13 lines | bom.csv | C / C / C | holds for the draft | now $952.44, 14 lines (fixer changes 13, 32, 33 below) |
| 2 | Pi line grades 1.0 via the read list price; R-BUD-1 0.82 → 0.86 | `rpi-5-2gb.list_price_usd` | R / P / P | holds, pending Q9 | kept; the record and the BOM note quote "These trusted partners abide by our official published maximum prices" (re-read via WebFetch 2026-12-05); "Acceptance 4's B-56 clause is not met" is now stated; S option 1 rejected (below) |
| 3 | Worst case $980.48; headroom $19.52 | design §5b | C / C / C | held for the draft | now $984.27 (14-term sum in §5b); headroom $15.73 |
| 4 | Seller-unknown listings counted: $997.47 | §5b | C / C / C | held for the draft | now $1,001.26, over by $1.26; §5b says the trigger switches off if the integrator counts them (Q6) |
| 5 | $5.48 over the $975 margin | §5b | C / — / C | held for the draft | now $9.27 over |
| 6 | PiShop is an Approved Reseller; Seeed and Newegg are not | reseller list (read) | C / C / C | holds | none |
| 7 | Pi list $77.50 from 2026-10-01; Seeed $85.25 read | raspberrypi.com post; Seeed page | C / C / C | holds | none |
| 8 | Seeed ships the SKU first-party from US warehouses | Seeed page | U / — / — | unverifiable | reworded: a generic badge, ship-from of this SKU not stated, counted conservatively |
| 9 | OG110AF Z87+ marking only in reseller extracts; edition CONFLICT | `mcr-safety-og110af.z87_plus` | U / C / C | holds | 3 more hosts tried and named; M26 |
| 10 | Z87.1-2020 §3 / §5.6 make added items accessories needing an as-worn test | standard text (read) | C / C / C | holds | §5.6 sentence quoted in §1a and Q4 |
| 11 | No MCR retainer is named anywhere | design §1a | — / R / — | refuted: MCR sells cord 222 | §1a corrected (222 exists); not added, because §5.6 also covers OEM accessories not sold with the device (E fix rejected, below) |
| 12 | TELESIN GP-HMS-T04 $7.34, 80 g, 38 mm band | B&H extract | C / C / C | holds | thumbscrew: B&H "3-Prong Action Camera Mount with Screw" (S P7) |
| 13 | Chums 3 mm $8.99 at Sportsman's, 8.5 g, worst $9.99 | Sportsman's p262281 | C / — / R | refuted: youth model, MPN 12111100 | order line Campmor adult $9.99; youth model excluded; worst $9.99 |
| 14 | Head mass 218.8 g | params mass.head | C / C / C | holds | none (cable_head_share src names the Cat6 cable) |
| 15 | Gateway on stock fw v2.2.20; POST enqueues; 100 ms loop; 0.0.0.0:8765; blank key disables auth | men-g2-ble-gateway source | C / C / C | holds | none |
| 16 | One container per cue class, so an ALERT never overwrites an unsent CUE | design §2a | R / R / — | refuted: one full-screen container, newest text per container kept | §2a rewritten; engine ordering rule (no lower-class cue within one interval of an unsent ALERT; a merged text puts the ALERT first; a replaced ALERT is re-POSTed); M1 covers it; params gateway_queue note |
| 17 | `startOta` cannot install the first enterprise image; Even supplies the firmware | SDK README | C / — / C | holds; "Even installs" overstated (S P8, I P8) | every "Even installs" changed to "Even supplies … install route unpublished"; Q1 |
| 18 | R-AI-1 sums 583 / 633 / 533 / 543 / 450; M1 pass 260 ms | params latency | C / C / C | holds | M1 now runs under full load (mic stream + crop uploads, E P12) |
| 19 | Vosk ~300 MB; RAM 1,009 MB (53% free) / 1,272 MB (41%) | alphacep | C / C / C | holds, but the gateway line was missing (E P5) | gateway ASSUMED 80 MB row (M28): 1,089 MB, 49% free; 1,352 MB, 37% free; margins 414 / 151 MB |
| 20 | ANSUR II head circumference 500-635 mm | mirror | C / C / C | holds | same mirror gives the cable-path budget (row 33) |
| 21 | CM3 board outline and holes = CM2 | RPi drawings | C / C / C | holds; sensor module differs (E P9) | lens aperture ASSUMED, checked on the board (M8); screwless capture pockets; collar clip in the print list; datum on the camera plate |
| 22 | Hot swap fails: $1,001.97 | params power.hot_swap | C / C / C | held for the draft | now $1,005.76 |
| 23 | SF3701 contingency $994.71 / $976.42; 4 GB fallback | §5d, §2d | C / C / C | held for the draft | now $998.50 / $980.21; 4 GB $984.94 / $1,029.02 |
| 24 | BSL-2 option (c) meets BMBL B.5 without disinfecting the G2 | eyepro-bsl finding | R / P / R | refuted: B.5 also requires routine and after-splash decontamination | §7a quotes B.5 in full; (c) holds only with (b) splash cover and the institution's risk assessment. Scope added (E P10): second head unit ≈ $713 worst case, belt node handling, lens-face wipe, no gloved touch, goggle at splash steps. The finding's notes sentence is flagged for its owner |
| 25 | Wear-gate config_sha256 3d99fde4…d192 | design §6a | R / R / R | refuted | literal removed; §6a says to take it from `python3 -m calc.weargate --sha lofi` on the day (now 398e02f2…7e77) |
| 26 | Head straps slip less than frames but do slip (Niehorster 2020; Zimmer 2026) | papers | R / — / — | refuted: neither measures strap slip | reworded to what each source says; "no source measures a strap's own slip" |
| 27 | EPIC-KITCHENS donning check centres the hands | dataset | C / — / — | holds | none |
| 28 | G2 Chain $79; temple tip holds antenna, processor, battery; G2 A $599 | Even pages (read) | C / — / — | holds | G2 Chain worst now $1,053.28 |
| 29 | Seeed Active Cooler $5.00 | Seeed (read) | C / — / — | holds | none |
| 30 | `safety.retained` derived (0.5) | params | R / P / P | refuted: assumed inputs, breakaway cable, unretained protector | ASSUMED with M12, M23 and Q4 named; R-SAF-4 evidence 0 |
| 31 | Private scores 65.5 → 64.8 at ee48086 | worker runs | U / C / C | held at ee48086; superseded | re-run at HEAD f6af679: 63.5 → 63.0 → 62.6 (section 9) |
| 32 | Isolation: step fp back to 0.1 returns R-AI-4..8 to baseline | worker probe | — / U / U | confirmed by re-run | on the fixed copy: exact baseline values; 62.4 / 88.9 / 52.9% |
| 33 | The 1 m kit cable reaches forehead → belt | design §4 | — / P / — | not shown: path lower bound 855-948 mm (p50-p99) before slack | new BOM line 14, Monoprice 2306 7 ft 24 AWG $3.79; length budget in §4; M10 ≥ 100 mm slack at full flexion |
| 34 | B-57(6) met: 7 of 15 leaves sourced | design §9 | — / — / R | refuted: counts two deleted relay leaves | §9 says five existing (six if replaced leaves count); integrator's call |

Problems raised without a claim verdict, all checked and fixed:

- S P9: refusals blamed on vendors. Now worded as the sandbox proxy's 403, no connection, or WebFetch ENOTFOUND.
- S P10: the gateway drops duplicate audio packets. The decoder pads 10 ms silence; M27 counts frames per second.
- E P2: the temple-tap fallback is limited. Never at BSL-2; elsewhere only if M23 passes with gloves through the OG110AF.
  Section 7 and section 5e follow this.
- E P6: the B-56 "not met" sentence is added.
- E P7 and I P11: a D3 goggle-steps paragraph is added in §1a, plus a §3b column and M29 criteria.
- E P8: aim parallax at the forehead. ASSUMED 70 mm / 20 mm gives about +20° to −20° at 40 cm and −17° at 30 cm.
  Sweep in M20.
- E P11: G2 battery 0.744 Wh (UNVERIFIED), "up to 2 days". System runtime is min(bank, G2); M16 logs it.
- E P12: even-g2-rs is named as the Linux BlueZ fallback. Firmware is recorded before onboarding (M27).
- I P5: pouch CONFLICT. Nominal back to the MAP price; $16.95 is substitute S9 only.
- I P6: the label_matcher comment now names the unscored live replay reader.
- I P9: each 0.5 `price_src` states the WebFetch result or "WebFetch not tried".
- E P13 and I P12: the pytest failure is in an unowned test (Checks).

## Rule changes

none

Rulings requested (not rule changes): Q4 (does R-SAF-4 cover the protector), Q6 (does the $975 margin apply, and are
seller-unknown listings counted), Q9 (may a maker's published maximum back a reseller order line) and the B-57(6)
counting.

## Fixes made

1. `safety.retained` changed from derived to ASSUMED, naming the cord, band, latch-cut RJ45, unretained protector, M12,
   M23 and Q4. R-SAF-4 evidence 0.5 → 0. (S P3, I P1, E P4)
2. Fast-text container corrected (single full-screen container, newest text kept). A cue ordering rule is added, and the
   gateway_queue notes are updated. (S P1, E P1)
3. "Even installs the first enterprise image" changed to "Even supplies Enterprise-enabled firmware after approval;
   install route unpublished" everywhere. (S P8, I P8)
4. BSL-2 §7a: full B.5 quote; (c) holds only with (b) and the risk assessment. Scope added: second head unit ≈ $713,
   belt node, lens-face wipe, gloved-touch ban. (S P4, I P2, E P10)
5. Stale wear-gate hash literal removed. (S P5, E V19, I P10)
6. Slip-source sentence corrected. (S P6)
7. TELESIN thumbscrew cited from the B&H extract. (S P7)
8. Proxy wording for every refusal, in records and BOM notes. (S P9)
9. Gateway duplicate-audio suppression handled in §2a and M27. (S P10)
10. Chums line moved to the adult model: Campmor $9.99, worst $9.99. G2 Chain is now $1,053.28. (I P3)
11. Pouch at its MAP price, $19.25; $16.95 is substitute S9 only. (I P5)
12. label_matcher comment names live_run.py. (I P6)
13. B-57(6) count corrected. (I P7)
14. WebFetch result, or "not tried", recorded per host; MCR hosts added to z87_plus. (I P9)
15. Temple-tap fallback limits added in §2d, §5e, §7 and M23. (E P2)
16. Cat6 7 ft link cable added: record, BOM line 14, §4 length budget, M10 numeric slack, breakaway on the Cat6. (E P3)
17. Gateway RAM row added, ASSUMED 80 MB (M28); sums recomputed. (E P5)
18. B-56 "not met" stated. (E P6)
19. D3 goggle steps covered in §1a, §3b and M29. (E P7, I P11)
20. Aim parallax added to the params note, kill fact (f) and M20. (E P8)
21. Carrier drawing gaps closed: lens aperture ASSUMED (M8), screwless capture pockets, collar clip, datum on the camera
    plate, no loose fasteners. (E P9)
22. G2 battery and min(bank, G2) runtime added; M16 extended. (E P11)
23. Display bring-up: even-g2-rs named, firmware recorded before onboarding, M1 under full load. (E P12)
24. Seeed warehouse wording narrowed. (S V8)
25. Section 9 rewritten with three-way private runs, unrounded per-row deltas, isolation probe and updated leaves
    table. Open questions 1, 2, 4, 6, 7, 9, 11 and 14 and section 11 updated.
26. PETG line set to `head_worn` true as the printed carrier's priced line (plan acceptance 2), with the note explaining
    why.

## Rejected review points

- **Sources P2, option 1 (move line 2 back to `rpi-5-2gb.price_usd`, 0.5).** Rejected.
  - The same maker post, read via WebFetch on 2026-12-05, says "These trusted partners abide by our official published
    maximum prices". So $77.50 is a read ceiling at PiShop, an Approved Reseller on the read list.
  - The integrity lens (I P4) proposed exactly this quote as the fix.
  - The line is kept at 1.0, and the record and BOM note quote the line.
  - "Acceptance 4's B-56 clause is not met" is stated, because PiShop's own offer and stock are unread.
  - If the integrator rules otherwise (Q9), the cost is −0.32 points.
- **Engineering P4 preferred fix (add MCR cord 222 on the OG110AF as a head-worn line).** Rejected; the factual part was
  accepted.
  - Z87.1-2020 §5.6 (read) requires "All original equipment manufacturers (OEM) and non-OEM aftermarket components or
    accessories not sold with the original device" to be "tested assembled with the original complete device in the
    as-worn condition".
  - The 222 is sold separately, so being made by MCR is not enough without an MCR statement that it was tested with
    the OG110AF.
  - It stays a conditional line ($3.59, worst case $987.86) in section 11 and Q7.
- **Engineering P3 suggested product (Monoprice 47546, $4.09).** Replaced by product 2306 (24 AWG, $3.79).
  - My search extract describes 47546 as the ultra-slim 30 AWG cable.
  - Whether the Rx board powers the Tx board over the cable, and so the voltage drop, is unpublished (M17).
  - The fix itself (a longer cable line) is accepted.
- **Integrity P1 suggestion to set `safety.retained` v false if the protector is covered.** Not applied now. The value
  stays true pending the integrator's Q4 ruling, as the lens itself allows.

## Checks

- **`python3 -m calc.sources`:** 0 source errors, 1 warning, 708 data records. The warning is in
  `assistant/sim/model.yaml` `inject_p`, which is not owned.
- **YAML and CSV:** `designs/lofi/params.yaml` and `data/lofi-parts.yaml` load (`yaml.safe_load`). bom.csv parses as 14
  rows totalling $952.44, with column counts unchanged.
- **Markdown tables in design.md:** column counts are consistent.
- **`python3 -m pytest -q`:** 1 failed, 796 passed. The failure is
  `eval/test_sources.py::test_url_and_placeholders` (`assert 0.0 == 0.5`). It comes from the P11(c) change in
  `calc/sources.py` (another item). Not owned; left alone. A patch exists at
  `cycles/c003/patches/eval_test_sources.patch` (another item's).
- **`python3 -m calc.weargate --sha lofi`:**
  - a1cdbc74…bacc before the fixes;
  - now `398e02f26a4304637bf6957a25dfccf3a16b8f39309cd1b515e70457d9cc7e77`;
  - `python3 -m calc.weargate` reports "wear gate closed: no build/lofi/safety/wear-gate.yaml".
- **Private sim and score, never in eval/.**
  - Setup: `git archive` copies of `arglasses/` in my scratchpad, each with its own `ARGLASSES_OUT=$(mktemp -d)`. Each
    ran `python3 -m assistant.sim.run --tier lofi --runs 100`, then `--tier hifi --runs 100` (seed 7), then
    `python3 -m eval.score`.
  - Copies at HEAD f6af679:

    | | Score | Claimed | Evidence | Hard fails | BOM |
    |---|---|---|---|---|---|
    | Before (rev 1.1) | 63.5 | 92.0 | 52.2% (14/67) | none | $941 |
    | Worker (rev 1.2 draft) | 63.0 | 88.9 | 54.3% (14/70) | none | $945 |
    | After (fixed) | 62.6 | 88.9 | 53.6% (14/70) | none | $952 |

  - HiFi: 60.8 in all three runs.
  - Repeat after the final edits, on a copy of HEAD 798e649 plus the four files: 62.6 / 88.9 / 53.6%, HiFi 60.8. The
    commits since f6af679 touch no scored file outside the four owned files.
  - Unrounded weighted-point deltas (100 x W x Δ[credit x conf] / 93):

    | Row | Worker − before | After − worker |
    |---|---|---|
    | R-BUD-1 | +0.320 | −0.021 |
    | R-AI-4 | +0.041 | 0 |
    | R-AI-5 | +0.041 | 0 |
    | R-AI-6 | +0.031 | 0 |
    | R-AI-7 | +0.016 | 0 |
    | R-AI-8 | +0.021 | 0 |
    | R-WER-1 | −1.366 | 0 |
    | R-SAF-4 | +0.403 | −0.403 |
    | **Sum** | **−0.493** | **−0.425** |

    After − before: −0.918.
  - Grades: R-BUD-1 0.818 → 0.858 → 0.855. R-SAF-4 0 → 0.5 → 0. R-WER-1 credit 0.98 → 0.26, evidence 0.29 → 0.38.
    R-AI-4..8 evidence 0.345 → 0.351, values 0.822 / 0.717 / 0.97 / 3.64 / 0.738 → 0.813 / 0.707 / 0.97 / 3.50 / 0.729.
    R-AI-1 543 → 583 ms. R-SAF-1 0.50 unchanged.
  - Isolation probe on the fixed copy with `ai.channels.step.fp_per_min` = 0.1: R-AI-4..8 return exactly to baseline;
    62.4 / 88.9 / 52.9%.
- **Web budget:** 4 of 4 searches used. Downloads went into fresh scratch directories.

## Issues left

1. **R-SAF-1 marking read (B-57 / M26).**
   - Allow shop.mcrsafety.com, www.mcrsafety.com, mcrsafety.com, connect.mcrsafety.com or my.arbill.com, or read the
     marking on the delivered part (M26).
   - Acceptance: `mcr-safety-og110af.z87_plus` is a read URL or M26 record with the quoted marking and edition. The
     2020 / 2025 CONFLICT is resolved. R-SAF-1 evidence is 1.0 in a private run.
2. **B-56 Pi offer.**
   - Read an Approved Reseller's Pi 5 2 GB page (allow www.pishop.us), or name the Newegg $95.99 seller.
   - Acceptance: `rpi-5-2gb.price_src` is a read page with price and stock, or the seller is named, or the Q9 ruling is
     recorded in the integration notes.
3. **Integrator rulings Q4, Q6, Q9 and the B-57(6) count.**
   - Acceptance: each ruling is recorded. If Q4 = covered, `safety.retained` v false or a tested retainer is named. If
     seller-unknown listings count, the worst case is ≤ $1,000 by a named cut (e.g. pouch S9 or PETG S3). If Q9 = no,
     line 2 cites `.price_usd`.
4. **eval/test_sources.py:9 (owner: grading-hygiene or the integrator).**
   - Expect 0.0 for a reference-free UNVERIFIED; add a URL-naming case graded 0.5.
   - Acceptance: `python3 -m pytest -q` 0 failed.
5. **`data/eye-protection-integration.yaml#eyepro-bsl-headworn-decon-finding` notes (owner of that file).**
   - Replace "(c) … meets B.5 without disinfecting it" with the full B.5 text and the (c)+(b) condition.
   - Acceptance: the notes no longer say a lab-only G2 meets B.5 by itself.
6. **B-57(5), the OCR crop localisation rule.**
   - Acceptance: the rule is in design.md. Its latency leaf is in the R-AI-1 path in params (sourced, or ASSUMED with
     an M-id), and the detector input size is stated.
7. **B-57(7), a seven-segment / Otsu step for LCD digits.**
   - Acceptance: a step with a source or bench result for digit displays is in design.md and params.
   - The Croakies end-size part is moot (cord removed). The Chums end size is covered by M12 / M23.
8. **P8 confirm switch (cycle 4).**
   - Acceptance: an off-head, glove-operable switch on its own `head_worn` false line, at worst price ≤ $15.73, or with
     a named cut. `device_ok` and `false_press_per_hour` come only from a glove log.

## Follow-ups

- **Wear-gate hash:** it has changed twice this cycle (now 398e02f2…). The user's wear-gate record, when written, must
  take the hash on the day.
- **Hosts to allow (Q14):** each turns extracts into reads.
  - MCR (4 hosts) and my.arbill.com
  - www.pishop.us, www.adafruit.com and www.robotshop.com
  - baseus.com and www.bhphotovideo.com
  - www.campmor.com and www.academy.com
  - www.monoprice.com, www.evike.com and www.zoro.com
  - www.newegg.com and www.klarna.com
  - pip.raspberrypi.com and apps.dtic.mil
- **Ask MCR (Q7)** whether cord 222 was tested with the OG110AF as worn. If yes, it is a $3.59 line, worst case $987.86,
  and Q4 is answered.
- **Ask Even (Q1, Q10):** the first enterprise-image install route and a permitted disinfectant.
- **First-article measurements:**
  - M1 under full load;
  - M10 cable slack;
  - M12 / M23 cord grip and gloves;
  - M16 G2 runtime;
  - M20 aim sweep at 30-45 cm;
  - M27 firmware before onboarding;
  - M28 gateway RSS.
- **Budget review if a BSL-2 site is served:** a second head unit costs about $713 at worst case.

## Open questions

1. Q4: does R-SAF-4 ("Glasses are tethered or retained") cover the OG110AF?
2. Q6: does the $975 margin or the $1,000 build-readiness line apply on order day? Are seller-unknown listings counted?
   The latter puts the worst case at $1,001.26.
3. Q9: may the maker's published maximum price back a reseller order line at grade 1.0?
4. B-57(6): do removed-and-replaced leaves count toward "6 of 15 sourced"? The count is five existing, six with the
   relay leaves' replacement.
5. Q1: how does the first Enterprise-enabled image reach a retail G2 A?
6. Q3: does the gateway work on the delivered G2 firmware? The gateway names v2.2.20; current firmware is 2.4.0,
   UNVERIFIED.
