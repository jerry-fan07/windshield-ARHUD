# State after cycle 4

Date: 2026-12-05 (cycle 4 integrated). Cycle log: [`cycles/cycle-004.md`](cycles/cycle-004.md).
Scorecard: [`eval/scorecard.md`](eval/scorecard.md).

| Track | Score | Claimed | Evidence | Hard fails | BOM | Design |
|---|---|---|---|---|---|---|
| LoFi | **60.9** (was 62.6) | 85.5 (88.9) | 52.5% (48.5%*) | none | $952 | rev 1.3: Even G2 A + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node; nothing on the protector |
| HiFi | **58.4** (was 61.0) | 89.5 (92.0) | 47.2% (47.4%*) | none | $8,619 | rev 2.1 "Bench-Ramp": 2x DMGTX waveguides, OAK-FFC 4P + IMX378 AF, J4012, NorTronic + Picus 2, late warp |

\* **Series break (P13).** Summed subtrees are now one value-weighted entry each. On the cycle-3 designs the cycle-4
rules re-base Evidence % to 52.0% / 49.2% (score 62.0 / 59.0). The cycle-4 history line is the "P13 series break" row.

Both falls are honest. The AI rows now score live step attribution, not the oracle step (P4b: about -2.7 / -3.0, of
which the attributor II won back +0.4 / +0.9). LoFi rev 1.3 kept an R-AI-1 miss (664 ms on an ASSUMED detect) and a
sourced R-SAF-4 fail (protector unretained). HiFi rev 2.1 nearly closed R-DSP-7 (0.301 deg), but its evidence halved
because the MTP terms are ASSUMED. **The scored AI rows assume 0 voice false accepts per hour.**

## Largest weighted gaps (weight x (1 - credit x confidence), from the scorecard)

| LoFi | Gap | Kind | HiFi | Gap | Kind |
|---|---|---|---|---|---|
| R-AI-4 recall 0.716 (0.75) | 4.2 | performance | R-AI-5 before commit 0.732 (0.85) | 4.9 | performance |
| R-AI-5 before commit 0.576 (0.6) | 4.1 | performance | R-AI-4 recall 0.802 (0.9) | 4.8 | performance |
| R-WER-1 head mass 219 g (130) | 3.4 | performance | R-DSP-7 0.301 deg (0.3), grade 0.25 | 4.5 | performance (mostly the 0.25 grade) |
| R-AI-6 false alarms 1.20/h | 2.9 | evidence | R-WER-1 head mass 358 g (200) | 3.6 | performance |
| R-AI-8 protected 0.598 (0.7) | 2.5 | performance | R-AI-6 false alarms 0.89/h | 2.8 | evidence |
| R-SNS-5 no connected tool | 2.0 | performance | R-AI-8 protected 0.747 (0.9) | 2.7 | performance |

Simulated-row grade 0.35 / 0.37 = half design-input grade (0.423 / 0.466) + half model grade (0.281, raised only by
measurement, B-50 to B-52). Oracle recall / before-commit / protected: LoFi 0.829/0.726/0.753, HiFi 0.882/0.839/0.859.

R-AI-7 on real timelines (CaptainCook4D replay, DRYRUN, unscored until P16-2): **LoFi 12.99/h [12.34, 13.53], HiFi
11.50/h [11.07, 11.89]** against targets of 10 / 5. The switch at the cycle-5 integration costs about -0.3 / -0.6.

## Top risks

Technical
1. **The scored AI rows are below target in both tiers, and the headline is still optimistic.** It assumes 0 voice false
   accepts per hour (at 10/h, R-AI-4 fell to 0.579 / 0.514 in cycle 3). Rule (b)'s stale-display cost is unmodelled.
   Real timelines give 1.3x / 2.3x the R-AI-7 target. No engine gate option passed the P16 checks.
2. **A known optimistic scored leaf:** LoFi `mass.head.carrier` is ASSUMED 8 g, but the drawn carrier estimates 25.97 g
   (DRYRUN). R-WER-1 is already 219 g against 130 g. Cycle-5 rule question P17 asks for a rule that catches this.
3. **Open grader levers:** deleting or understating ASSUMED summands still pays +1.1 / +1.5 (P13 residual), and a
   URL-led z87 src grades 1.0 (P12 residual); B-96 to B-99, P17-P24.
4. **HiFi registration and display chain.** R-DSP-7 0.301 deg rests on an ASSUMED buffered frame. The driver board is
   quote-only. Monado direct mode on the J4012 is unverified.
5. **Silent confirms and OCR.** The simulator still assumes exact matching; on real IC15 crops v5m gets 24-36% of words
   wrong (B-29, B-52). Wrong well still has a = 0 in both tiers (B-82).
6. **LoFi latency.** R-AI-1 is 664 ms against 600 on an ASSUMED 264 ms detect; M5 or a smaller window decides it.

Safety
1. **P12 is in force.** No MEASURED, `build/` or `measurements/` token may appear in the z87 chain. The z87 grade rises
   above 0.5 only through a maker page read on a host the user allows. Only the user writes `build/<tier>/safety/`, and
   the wear gate is closed in both tiers.
2. **LoFi protector unretained** (Q4 ruled; `safety.retained` false). FOD risk in the hangar. Route (a), a retained
   OTG, needs a host. The §9.10 check needs a headform, a lab, or the safety officer's written acceptance.
3. **HiFi FM-1** (4 high-mass + 12 high-velocity) and **FM-21** (heat, fog) gate any wear; no lab quote yet (B-67).
4. **Decontamination:** neither design passes R-SAF-2. **Hangar confirm:** LoFi voice works only to 63.8 dBA, and
   there is no glove-operable switch until P8 (B-78).
5. **Head-worn vendor fields carry seller text;** the wear-gate hash binds vendor, so fix them first (B-66).

Schedule
1. **Hosts.** 87 refused hosts are in `cycle/refused_hosts.txt`; agents never fetch them. The marking reads (about +2.0
   LoFi, +1.55 HiFi), reseller pages and kit prices need the user to allow hosts (B-53).
2. **LoFi budget.** The worst case is $984.27 (headroom $15.73). A fitted BLE dongle ($1,006.49-1,015.26) or the 10 m
   Arducam kit ($1,014.52) would break $1,000 (B-100). Landed at 7.53% tax: $1,024.16, unscored.
3. **HiFi budget.** Conflicts-high $9,609.46; landed $9,267.90. The driver board must quote at or below $1,091.54.
4. **P16-2** is due at the cycle-5 integration, never later than cycle 6. **Magic Leap 2** resellers stop on
   2026-12-31 (user decision this month).

## Build status

**LoFi: build-triggered (P1); orderable today.** Trigger recorded at rev 1.1 on 2026-12-05, kept at rev 1.2 and 1.3
(same order sheet): 14 lines, $952.44 + shipping; worst case $984.27 <= $1,000 (named-seller rule). The order kill
facts killed nothing: (A) unknown, (B) go, (C) unknown for line 6 only (ask Arducam which SKU is the CM3 kit), (D) go.
- **Order day:** re-price every line (dated copy) and apply a named cut if over $1,000. Apply for Even alpha access
  or rent a G2 A ($49/month) before buying the $599 unit. Also needed: an Android 12+ phone (not in the BOM) and a
  PETG printer.
- **Ready now (hardware-free; DRYRUN until delivery):** gateway runtime and bring-up (`build/lofi/runtime/`, `bringup/`)
  and the M28 logger; route-C carrier, lid and strap-clip CAD with dimension tests, STL notes, wiring list and DOT
  (`build/lofi/cad/`, `wiring/`); the M1 probe and analyser, M3 frame-drop counter and M4 timer (`build/lofi/measure/`).
- **Not ready:** the Android relay backend and phone leg of bring-up, and the live camera/OCR input loop (B-11); more M1
  cases and automated scope capture (B-103). The unretained protector (Q4) is a sourced R-SAF-4 fail, not a blocker.
- **First on delivery** (`data/lofi-first-article-kit.yaml`): M27 (firmware first), then M1, M3, M28, M23, M7-M10; M9
  weighs the carrier against the 25.97 g estimate; M8, then the CAD constants; M12-HF and M5. M26 is the user's
  wear-gate marking read, never a MEASURED src.

**HiFi: not build-triggered; not orderable as a kit today.** The binocular driver board is still a $701 proxy line
waiting on the DisplayModule quote; the IMX378 AF is priced at $79.99 (UNVERIFIED extract, grade 0.5). 29 of 30 lines
could be ordered today ($7,917.90 of the $8,618.90 nominal; the J4012 is owned, costed at $1,452). Plan O, the ARM-101
kit fallback (55.9 / 84.9 / 47.2%), is a user decision. `build/hifi/registration/` is a dry-run harness; there is no
NorTronic parser, VIO adapter or frame CAD yet (B-87).

## User decisions (B-53)

- **Order** the LoFi kit or rent a G2; on order day ask Arducam whether U6248 is the CM3 kit. **Request** the
  DisplayModule driver-board quote. **Decide** on Plan O and on the ML2 (before 2026-12-31). Send the B-71 questions.
- **Hosts (P12):** allow a maker or vendor host to raise z87 above 0.5 (refused list: `cycle/refused_hosts.txt`).
- **Budget scope (P10):** shipping, tax, site-owned instruments (B-43), a light guide, a second LoFi head unit (~$713).
- **Cloud egress (P6)** at LoFi sites: egress off drops LoFi 0.813 / 0.707 / 0.728 -> 0.672 / 0.548 / 0.591 (rev 1.3,
  oracle mode, 100 runs).
- **Wear gate (P5, P12):** only the user writes `build/<tier>/safety/` (marking read, fit, site acceptance under 29 CFR
  1910.132(d)(2)); the hash is frozen from the first record. Accept a mannequin in writing, buy a headform, or use a
  lab (B-67: the Z87.1-2025 text, quotes).

## What cycle 5 should attack, and why

1. **LoFi builder slot (P1): B-11**, the relay backend and the live input loop, now the largest "Not ready" entries
   (the CAD and harnesses exist). Then B-103.
2. **P16-2 (B-92) with B-106:** scheduled and due this cycle; an honest -0.3 / -0.6 that puts real timelines into
   R-AI-7. Rule question P18 comes first.
3. **LoFi rev 1.4 (B-76, B-100, B-101):** the carrier leaf (a Rule 4 obligation); R-AI-1 back under 600 ms with a
   sourced time (worth up to about +0.7); a named budget cut for the order-day risks.
4. **The R-AI performance gaps (the largest in both tiers):** B-93 (P4a, the attribution hold, the P19 step-tag guard;
   HiFi "never" gave about +0.07-0.09 on R-AI-4/5/8), then B-94 / B-95 and B-28.
5. **HiFi rev 2.2 (B-77):** the 50 mm layout rule (R-DSP-7 pass) and the driver-board quote (grade 0.25, gap 4.5).
6. **The cycle-5 rule review (P17-P24)**, then the grader remainders (B-75, B-46, B-79).
