# State after cycle 1

Date: 2026-12-04. Cycle log: [`cycles/cycle-001.md`](cycles/cycle-001.md). Scorecard: [`eval/scorecard.md`](eval/scorecard.md).

| Track | Score | Claimed | Evidence | Hard fails | BOM | Design |
|---|---|---|---|---|---|---|
| LoFi | **65.1** (was 24.0) | 93.3 (96.2) | 50.0% | none | $989 | rev 1: Even G2 A + Camera Module 3 over a LAN extender + Pi 5 belt node |
| HiFi | **58.3** (was 24.8) | 92.2 (99.3) | 46.2% | none | $9,917 | rev 1 "Bench-Ramp": 2x DMGTX waveguides, -/+2 D near focus, OAK-D SR tags, J4012 |

Both scores rose because the rev-1 designs cite sourced records. Both claimed scores fell honestly: the placeholders
claimed what rev-1 parts cannot do. The simulator (per-event camera coverage) and the evidence grader (a citation
grades no higher than the record's own source) both got stricter in the same cycle; they cost HiFi about 3.3 points.
LoFi's score is about 1.5 points generous: its search-extract prices grade 1.0, while the program's rule (ruled this
cycle) is UNVERIFIED, 0.5.

## Largest weighted gaps (weight x (1 - credit x confidence), from the scorecard)

| LoFi | Gap | Kind | HiFi | Gap | Kind |
|---|---|---|---|---|---|
| R-AI-4 recall 0.862 | 3.9 | evidence | R-AI-5 before commit 0.802 (target 0.85) | 4.3 | performance |
| R-AI-5 before commit 0.746 | 3.9 | evidence | R-DSP-7 registration 0.504° (target 0.3) | 4.0 | performance |
| R-AI-6 false alarms 0.92/h | 3.0 | evidence | R-AI-4 recall 0.894 (target 0.9) | 3.9 | performance |
| R-WER-1 head mass 144 g (target 130) | 2.2 | performance | R-WER-1 head mass 380 g (target 200) | 3.8 | performance |
| R-SNS-5 no connected tool | 2.0 | performance | R-BUD-1 BOM evidence 0.60 | 3.0 | evidence |
| R-SAF-2 G2 cannot be wiped with alcohol | 2.0 | performance | R-AI-6 false alarms 0.58/h | 2.9 | evidence |

The simulated rows' evidence is 0.34 (LoFi) / 0.36 (HiFi) = half design inputs (0.49 / 0.52) + half model grade
(0.20). Published work cannot raise the model grade much further: 9 of 15 constants are ASSUMED and none can reach
1.0 without a MEASURED log. **The next large evidence gains need hardware and people.**

## Top risks

Technical
1. **Simulator realism.** Known flaws: spurious step events raise the catch rate; step-recogniser latency (15-22 s
   published) is not modelled; tool readings have no range; misreads are treated as independent across frames while
   the B-14 bench measures P(repeat) 0.84, and random lot numbers misread 17% of frames on Tesseract. Until fixed
   (B-23, B-29), the R-AI rows can be gamed or be wrong in either direction.
2. **Alert precision at real base rates.** ASKs are right 2.5-2.8% of the time; spoken text / barcode ALERTs
   16-42%; zone alerts 3-5%. WL-3 runs at 5.7 / 5.6 false alarms per hour (LoFi / HiFi). Alert fatigue is likely.
3. **HiFi registration.** 0.504° vs 0.3°: MTP 46.7 ms through HDMI -> USB-C -> LVDS. A mirror-only driver board would
   miss by 1-4°; the board's side-by-side input mode is unpublished (kill fact a6).
4. **LoFi display path.** Whether a retail G2 A is enterprise-enabled is unknown (M27); the fallback (Even Hub)
   reopens the no-vendor-cloud question.
5. **HiFi software stack.** JetPack 7.2 (needed for the on-device VLM) vs the IMX519 driver documented only to L4T
   35.x (FM-20).

Safety
1. **Eye protection with parts inside or on it.** HiFi: the goggle's Z87.1 rating does not cover the glass and rigid
   parts inside it; FM-1 (lab impact test with the head unit installed) must pass before anyone wears it. LoFi: a
   camera mount on the OG110AF makes it modified PPE; the site safety officer must accept it (M12, M26). The Z87.1
   impact values in our records are still UNVERIFIED (standard unread).
2. **Heat and fog under the HiFi goggle** (FM-21) and the idle-bank hot-swap brown-out (FM-8).
3. **Wet-lab disinfection.** Even's FAQ forbids alcohol on the G2 (LoFi R-SAF-2 fails); HiFi's ethanol and IP54 claims
   are unmeasured (FM-13, FM-14).
4. **Assistant invariants** (never sign off, never close an RII, never say "airworthy") are template-enforced only;
   a code guard (B-35) must land before any LLM-generated cue text (B-10, B-11).

Schedule
1. **LoFi budget headroom $11.43.** The worst case over open price conflicts is $1,003.57, which fails the hard
   R-BUD-1 and would halve the score. HiFi margin is $83 with the driver-board price unknown (break-even $1,084).
2. **Evidence needs hardware.** Most retail hosts refuse the sandbox (prices cap at 0.5); MEASURED logs need the
   $989 LoFi kit, then people for the human-factors benches. Both are user decisions.
3. **Magic Leap 2** resellers may deliver only until 2026-12-31: buying one as a HiFi benchmark is a user decision
   this month.

## Build status

**LoFi: orderable today, behind an order-day price gate.** All 12 BOM lines were listed as available at the prices
seen on 2026-12-04 (G2 A $599 InStock on the vendor page; 11 prices and their stock seen only in search extracts).
Gate (design.md §5): re-price lines 2, 3, 4, 6 and 8 and substitute a sourced microSD if the total exceeds $1,000.
Not yet ready: the printed camera and Tx-board mount CAD and the bring-up script (B-8), the runtime (B-11). Needs an
Android 12+ phone (excluded, tracked) and printer access. First on delivery: M27 (enterprise enablement), M1 (display
latency), M3 (fps through the extender), M7-M11 (head masses).

**HiFi: not orderable as a whole.** Orderable now from a read store page: 2x DMGTX0068WUNA ($899 each) and the
DM-ADTTR-019 ($99). Listed but priced only from search extracts or recall, stock not re-checked: OAK-D SR, IMX519 +
LAN kit, Anker banks, Shokz headset (recall price), ME203E balance (possibly contract pricing). The Uvex S3970HS
goggle's availability is a CONFLICT (Zoro: discontinued; Motion: in stock) and the gray S3971HS price was not found.
Blocking: the binocular driver board is quote-only (price, side-by-side mode, buffering unknown); $300 of small parts
unpriced; NorTronic 43536 price is a proxy. The J4012 is owned (costed at market). Safety FMs (FM-1, FM-21) gate any
wear.

## What cycle 2 should attack, and why

1. **B-21 LoFi order-safety** (worst case <= $975, no CONFLICT prices, extract prices re-tagged): retires the
   hard-fail risk; an honest -1.5.
2. **B-22 HiFi rev 1.1 evidence and BOM pass** (evidence >= 50%, >= 80% of BOM dollars at 1.0, AR-coated lenses for
   R-DSP-5): about +2.5 to +3.5, and finishes B-2's acceptance.
3. **B-23 simulator honesty part 2** (step-fp reward, step latency, tool ranges): removes levers a design could tune
   against before rev 2s are written. Likely an honest regression for HiFi (its step recogniser reports 20 s late).
4. **B-15 bench to model** with a red-team pass over the unreviewed B-14 bench: model grade +0.1 (about +1 per track)
   and value changes in both directions.
5. **B-7 measurement plan**: one protocol per ASSUMED constant and design leaf that matters, so the hardware order
   pays off at once.
6. **B-4 requirements audit**, unblocked now that the verification lanes landed (R-DSP-5 source, Shibata
   correction, ocr_min_px against the bench, R-AI-6 basis).

User decisions that unblock the most: order the LoFi kit; request the DisplayModule binocular driver-board quote;
widen the host allowlist (retailer and standards hosts listed in B-53); decide on the ML2 before 2026-12-31.

Side lane in flight: B-54 verifies cots-display-glasses, enterprise-ar-headsets, optics-components-diy and
sensing-compute-power (`research/` and `data/` files reserved until it lands; B-37 / B-38 wait for it).
