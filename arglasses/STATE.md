# State after cycle 3

Date: 2026-12-05. Cycle log: [`cycles/cycle-003.md`](cycles/cycle-003.md). Scorecard: [`eval/scorecard.md`](eval/scorecard.md).

| Track | Score | Claimed | Evidence | Hard fails | BOM | Design |
|---|---|---|---|---|---|---|
| LoFi | **62.6** (was 65.5) | 88.9 (92.1) | 48.5% (53.7%*) | none | $952 | rev 1.2: Even G2 A + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node; nothing on the protector |
| HiFi | **61.0** (was 59.6) | 92.0 (89.4) | 47.4% (50.6%*) | none | $8,624 | rev 2 "Bench-Ramp": 2x DMGTX waveguides, OAK-FFC 4P + IMX378 AF, J4012, NorTronic + Picus 2 |

\* **Series break (P11(a)).** Evidence % is now the union mean of the metrics' read sets. Cycle-3 rules on the
cycle-2 designs re-base it to 46.9% / 45.1% (score 63.5 / 58.7).

LoFi fell for honest reasons: -2.0 from rules that stopped paying for unread and unmeasured leaves, and -0.9 from
route C, which took the camera off the Z87.1 protector onto an 80 g strap (R-WER-1 132 -> 219 g). HiFi rev 2 gained
+2.3 over its rules-only baseline (R-AI-5 0.781 -> 0.839, R-SNS-2 sourced, $790 cheaper). The wear gate is closed in
both tiers: no user record exists in `build/<tier>/safety/`.

## Largest weighted gaps (weight x (1 - credit x confidence), from the scorecard)

| LoFi | Gap | Kind | HiFi | Gap | Kind |
|---|---|---|---|---|---|
| R-AI-4 recall 0.813 | 3.9 | evidence | R-DSP-7 registration 0.504 deg (target 0.3) | 4.0 | performance |
| R-AI-5 before commit 0.694 | 3.9 | evidence | R-AI-4 recall 0.882 (0.9; credit 0.95) | 3.9 | performance (mostly evidence) |
| R-WER-1 head mass 219 g (target 130) | 3.4 | performance | R-AI-5 before commit 0.839 (0.85; credit 0.98) | 3.9 | performance (mostly evidence) |
| R-AI-6 false alarms 0.91/h | 2.9 | evidence | R-WER-1 head mass 358 g (target 200) | 3.6 | performance |
| R-SNS-5 no connected tool | 2.0 | performance | R-AI-6 false alarms 0.60/h | 2.8 | evidence |
| R-SAF-2 G2 cannot be wiped with alcohol | 2.0 | performance | R-BUD-1 BOM evidence 0.69 | 2.3 | evidence |

Simulated-row evidence is 0.35 (LoFi) / 0.37 (HiFi): half the read-set design-input grade (0.436 / 0.483), half the
model grade (0.267, which only measurement can raise: pilot, B-50 to B-52).

Unscored but decisive: **live step attribution** gives LoFi 0.667 / 0.521 / 0.565 and HiFi 0.759 / 0.691 / 0.750
(recall / before-commit / protected; oracle 0.813 / 0.694 / 0.719 and 0.882 / 0.839 / 0.859; the cycle-4 switch is
-2.6 / -2.8). **CaptainCook4D real timelines** give design false ASKs of 20-31/h against R-AI-7 targets of 10 / 5.

## Top risks

Technical
1. **Scored AI rows rest on the oracle step and an assumed ASK compliance.** The P4b switch and B-28 are owed. Real
   timelines give 5-9x the simulated ASK rate, and step-only gates ask about 42-53% of the steps that were done.
2. **Open grader levers:** 16 URL-sourced 0.001-value pads lift LoFi +3.2 and HiFi +1.5 (P13); the model grade pays
   for inert constants (B-46); an UNVERIFIED src naming an ASSUMED input grades 0.5 (P15). Until these close, a rise
   in evidence alone is not progress.
3. **HiFi registration and display chain.** 0.504 deg against 0.3 deg. The 0.20 deg pose term holds only in the tag
   plane (it is exceeded 50 mm or more off-plane). The binocular driver board is quote-only.
4. **Silent confirms.** The designs declare matcher and parser (LoFi pipettes `fit`), but the simulator does not use
   them yet (B-29(a)), so recall overstates wrong-value catches. The PP-OCR bench (late cycle-3 side lane, synthetic)
   retires the short-code false alarm: on detector boxes `exact` rejects S1 / S2 in 0-0.12% (Tesseract 55.9%), so
   `norm` (0 silent confirms) is safe to adopt once each design declares its crop rule and DB unclip (v6t <= 1.6).
5. **Wrong well,** the most frequent sourced wet-lab error, has a = 0 in both tiers. The only path found, a prompted
   dyed-plate snapshot, gives an expected recall of 0.17-0.94 with no floor.
6. **LoFi display path.** The gateway runtime is dry-run only, and the gateway names firmware v2.2.20 while current is
   2.4.0 (UNVERIFIED). R-AI-1 has 17 ms of headroom (583 against 600 ms).

Safety
1. **No design may cite a MEASURED src in the safety.z87 chain** until the P5 condition 3 vs P2(a) ruling (P12).
   Only the user writes `build/<tier>/safety/`, and the wear gate opens only on those records.
2. **LoFi protector retention.** Q4 ruled that R-SAF-4 covers the OG110AF, which is unretained. A cord counts only
   with MCR's as-worn statement (§5.6). The §9.10 check needs a headform, a lab, or the safety officer's written
   acceptance of a mannequin.
3. **HiFi FM-1** (4 high-mass + 12 high-velocity) and **FM-21** (heat, fog) gate any wear; no lab quote, no frame CAD.
4. **Decontamination.** Neither design passes R-SAF-2 (LoFi's BSL-2 protocol is stated); R-SAF-2 tests only ethanol.
5. **Hangar step confirm.** LoFi voice works to 63.8 dBA in an 85 dBA hangar; no glove-operable confirm yet (P8).

Schedule
1. **Hosts.** Marking reads (R-SAF-1: about +2.0 LoFi, +1.55 HiFi), reseller pages and kit prices need hosts the
   sandbox refuses (B-53).
2. **LoFi budget.** Worst case $984.27 (headroom $15.73; $9.27 over the old $975 margin). Landed at 7.53% tax:
   $1,024.16 (unscored). The measurement tools come to at least $1,563.93 more.
3. **HiFi budget.** Conflicts-high $9,609.46; landed at the conflicts high $10,333.05. The driver board must quote at
   or below $1,091.54.
4. **Magic Leap 2** resellers may deliver only until 2026-12-31 (user decision this month).

## Build status

**LoFi: build-triggered (P1); orderable today.** Recorded at rev 1.1 on 2026-12-05, kept at rev 1.2 (ruling Q6).
- Orderable today: the whole 14-line order sheet (design.md §5), $952.44 + shipping. Worst case $984.27 <= $1,000
  under the named-seller rule; counting seller-unknown listings gives $1,001.26.
- Order day: re-price every line (dated copy); over $1,000, apply a named cut (pouch or PETG). Before the $599 G2 A,
  apply for Even alpha access or rent one ($49/month, Whim). Needs an Android 12+ phone (not in BOM) and a printer.
- Ready now (hardware-free tests): runtime, gateway path dry-run ready (`build/lofi/runtime/`); bring-up, gateway
  path dry-run ready (`build/lofi/bringup/`), plus the M28 RAM logger.
- Not ready: route-C carrier, strap mount and cable-clip CAD, STL notes and wiring diagram (B-8); runtime (B-11), the
  Android relay backend and phone leg; M1/M3 timing harnesses; the live camera/OCR input loop; the protector
  retainer (Q4).
- First on delivery: M27 (firmware first), M1, M3, M28, M23, M7-M10, M12-HF, M26
  (kit: `data/lofi-first-article-kit.yaml`).

**HiFi: not build-triggered; not orderable as a kit today.** The IMX378 AF line ($84.99) grades 0 (ASSUMED price) and
the binocular driver board is a $701 proxy line awaiting the DisplayModule quote. Only the other 28 of 30 lines could
be ordered today ($7,837.91 of the $8,623.90 nominal; J4012 owned, costed at $1,452). Gating function: Picus 2 command
form and 0.1 uL acceptance (FM-12), Norbar BLE profile, Lensabl edging, OAK-FFC 5 V lead. `build/hifi/registration/`
is a dry-run harness (tag pose, SPAAM, SBS, FM-5); no NorTronic parser, VIO adapter or frame CAD yet.

## User decisions (B-53)

- **Budget scope (P10).** Do $1,000 / $10,000 include shipping, sales tax, site-owned instruments, or a bench light
  guide?
- **Cloud egress (P6).** Is it allowed at LoFi sites? With egress off, LoFi misses R-AI-4/5/8 (0.695 / 0.566 /
  0.609 at 300 runs; 0.409 before-commit if the phone ASR is a cloud service). HiFi is unaffected.
- **Wear gate (P5).** Only the user adds `build/<tier>/safety/` records: marking read, fit, and site acceptance under
  29 CFR 1910.132(d)(2). The hash changed this cycle; take it on the day. Also decide on a mannequin headform: accept
  it in writing, buy a headform, or use a lab.
- **Orders and vendors.** Order the LoFi kit or rent a G2; request the DisplayModule quote; send the B-71 questions;
  decide on the ML2 before 2026-12-31; allow the hosts in B-53.

## What cycle 4 should attack, and why

1. **LoFi builder slot (required by P1):** route-C carrier, mount and clip CAD with dimension tests (B-8). It retires
   the largest "Not ready" entry and is what the printer needs on delivery.
2. **P4b switch plus the score_run pre-cue lower bound** (B-74, pre-approved). An honest -2.6 / -2.8 that makes the
   R-AI rows score attribution a design can do. Add P4a's real-SOP set in the same `run.py` pass if it fits.
3. **Rule review P12-P16, then the grader items** (B-75, B-46). Close the pad lever before a design uses it, and fix
   the z87 MEASURED form before the first wear-gate record.
4. **B-28 ASK compliance and heed** (critique #5), then the sim-live-constants patch after B-46.
5. **LoFi rev 1.3** (B-76): a lighter route-C carrier (170 g is worth about +0.9), Q4 retention (about -0.3 if not
   retained), B-57(5)(6)(7), the named ASR engine and zone-check site, and the P8 confirm switch once P8 lands (B-78).
6. **Engine on real timelines** (B-80): DAG-aware gate and deferred step-only ASKs on the CaptainCook4D replay; then
   the wrong-well fill channel (B-82).
