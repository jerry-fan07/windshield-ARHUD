# State after cycle 2

Date: 2026-12-05. Cycle log: [`cycles/cycle-002.md`](cycles/cycle-002.md). Scorecard: [`eval/scorecard.md`](eval/scorecard.md).

| Track | Score | Claimed | Evidence | Hard fails | BOM | Design |
|---|---|---|---|---|---|---|
| LoFi | **65.5** (was 65.1) | 92.1 (93.3) | 53.7% (50.0%) | none | $941 | rev 1.1: Even G2 A + Camera Module 3 over a LAN extender + Pi 5 2 GB belt node |
| HiFi | **59.6** (was 58.3) | 89.4 (92.2) | 50.6% (46.2%) | none | $9,414 | rev 1.1 "Bench-Ramp": 2x DMGTX waveguides, AR-coated -/+2 D near focus, OAK-D SR tags, J4012 |

Small net gains over large honest moves. LoFi re-tagged its search-extract prices (R-BUD-1 -1.35) and lost its
retention claim until M23 (-0.4); HiFi's simulated rows fell 0.6 when the simulator stopped crediting early step
reports and out-of-range tool readings, and its cleanability claim became a sourced fail (-1.65 claimed). The gains are
sourced design leaves (both tracks' evidence +3.7 / +3.8 points), AR-coated HiFi lenses (R-DSP-5 now passes) and +0.8
/ +0.5 of model-grade evidence on constants that do not move any simulated row (the B-46 loophole).

## Largest weighted gaps (weight x (1 - credit x confidence), from the scorecard)

| LoFi | Gap | Kind | HiFi | Gap | Kind |
|---|---|---|---|---|---|
| R-AI-4 recall 0.819 | 3.5 | evidence | R-AI-5 before commit 0.781 (target 0.85) | 4.2 | performance |
| R-AI-5 before commit 0.700 | 3.5 | evidence | R-AI-4 recall 0.852 (target 0.9) | 4.0 | performance |
| R-AI-6 false alarms 0.91/h | 2.6 | evidence | R-DSP-7 registration 0.504° (target 0.3) | 4.0 | performance |
| R-SNS-5 no connected tool | 2.0 | performance | R-WER-1 head mass 380 g (target 200) | 3.8 | performance |
| R-SAF-2 G2 cannot be wiped with alcohol | 2.0 | performance | R-AI-6 false alarms 0.60/h | 2.6 | evidence |
| R-WER-1 head mass 132 g (target 130) | 2.0 | performance | R-BUD-1 BOM evidence 0.68 | 2.4 | evidence |

Simulated-row evidence is 0.41 (LoFi) / 0.42 (HiFi) = half design inputs (0.559 / 0.574) + half model grade (0.267).
The live model constants (p_notice, in_view, in_view_display, assoc_err, cue_prevention, cue_lead_frac, the ASR pair)
can only be raised by measurement; the pilot protocol (`research/pilot-protocol.md`) is written and needs the kit
and people.

## Top risks

Technical
1. **HiFi AI targets may be out of reach under $10k.** Rev-2 research found no evidenced package that reaches R-AI-5
   0.85 (best 0.836-0.839) or R-AI-8 0.9 (best 0.858-0.859); only unevidenced well-alert variants pass.
2. **HiFi registration and display chain.** 0.504° vs 0.3°; the binocular driver board is quote-only, the cheap
   DM-ADTTR-028 is single-link, and a 30 ms zero-buffer chain is an ASSUMED floor until FM-5.
3. **Simulator structure.** Known levers remain (trust_sequence and ASK counts move with step noise); OCR is not per
   class and frames are independent (bench repeat P 0.84); pixel counts are 1.13x high; count.fp lacks a
   resolved-but-wrong branch. Fixes are likely honest regressions.
4. **Grader loopholes.** Model grade is unweighted (inert constants pay like live ones), a `derived:` src naming an
   ASSUMED input grades 0.5, connected-tool ranges are not graded as sim inputs.
5. **Alert precision at sourced base rates:** LoFi text alerts right 25-29%, detail 3%, ASKs about 3%; real SOPs ask
   13.8/h (CDC, LoFi). Alert fatigue is likely.
6. **LoFi display path.** Enterprise mode needs Even's alpha approval, a per-serial licence and an Even-installed
   image; the Pi-hosted community BLE gateway is the fallback (583 / 633 ms paper sums vs 600 ms).
7. **Silent confirms** (synthetic bench): a one-edit label matcher accepts the one-edit lookalikes in 94.9% of
   design-size frames and a digits-only parser accepts pipette-counter collisions 100%. The simulated recalls hold
   only for an exact, normalised or lookalike-aware label check and a value parser that reads the decimal position;
   neither design declares its checks (B-29, B-57, B-44; bench part 2 B-73).

Safety
1. **Modified eye protection.** Z87.1 §5.6: every attachment on the LoFi protector (camera mount, tether clips)
   makes it modified PPE, needing the maker's approval, an as-worn lab test or the camera off the protector. HiFi
   FM-1 (Rx-lens-carrier method, 4 high-mass + 12 high-velocity) must pass before anyone wears it; FM-21 heat and fog.
2. **Decontamination.** Neither design passes R-SAF-2: Even forbids alcohol on the G2, Lensabl excludes it for the
   HiFi lenses. LoFi needs a stated BSL-2 protocol (cover, wrap or no-contact) before wet-lab use.
3. **Retention.** LoFi relies on two unbuilt PETG tether clips (M23). HiFi IP54 is unmeasured (FM-14).
4. **Assistant invariants** are now enforced on every Alert (pattern guard); LLM-generated text (B-10, B-11) still
   needs template slots or a semantic check, and procedure text is not checked at load.

Schedule
1. **Evidence needs hardware and hosts.** The request to allow retailer hosts was rejected; prices stay UNVERIFIED
   (HiFi grade-1.0 share 36%). The largest remaining evidence gains need the LoFi kit and people.
2. **HiFi budget:** margin $585.65, but $90.54 with every price conflict at its high; the driver board must quote
   <= $791.54.
3. **Magic Leap 2** resellers may deliver only until 2026-12-31: a user decision this month.

## Build status

**LoFi: orderable today.** The 12-line order sheet (design.md §5) totals $941.32 + shipping; worst case $970.15
under the cycle-2 ruling (same SKU, named sellers). Order-day checks: re-price all 12 lines, confirm the Pi 5 2 GB at
PiShop $77.50 (a seller-unknown Newegg listing at $95.99 is excluded, B-56), and stay <= $1,000 after any
substitution. Before buying the $599 G2 A: register an Even developer account and apply for alpha access, or rent
one for $49/month (Whim, contiguous US) for M27 steps 2-3. Needs an Android 12+ phone (excluded) and printer access.
Not ready: mount and clip CAD, bring-up script (B-8), runtime (B-11). First on delivery: M27, M1, M3, M28 (RAM),
M23 (retention), M7-M10 (masses), M12 on a headform, M26 (marks).

**HiFi: orderable except the driver board.** 32 lines with vendor pages, $9,414.35 (J4012 owned, costed at
$1,452). Blocking: the DisplayModule binocular driver-board quote (side-by-side or dual-link input, buffering, mass,
power). Gating function, not price: Norbar's BLE data profile or a priced #43513 adapter for the live torque link;
Lensabl's written yes to edging into printed carriers and its per-surface AR reflectance. Uvex S3970HS availability is
a CONFLICT (Uline / Airgas S3970HSF alternative). FM-1 and FM-21 gate any wear.

## What cycle 3 should attack, and why

1. **B-44 HiFi rev 2**: apply the researched package (voice95 + Picus 2 + no balance + OAK-FFC 4P): about +1.6
   score, +2.9 claimed, BOM about $8,624, with the old-simulator notes and the FM-1 protocol fixed. Largest sourced
   gain on the board.
2. **B-46 + B-26 + B-25 grader integrity, red team first**: sensitivity-weighted, per-tier model grade; connected
   tools in SIM_INPUTS; a measured-row rule; derived-from-ASSUMED and nested-price checks. Honest regressions that
   close the loopholes used or found this cycle.
3. **B-4 requirements audit** (the red-team-heavy item CYCLE.md requires every third cycle): ocr_min_px from the
   bench, R-DSP-5 source, R-SAF-2 scope, shipping and the phone in R-BUD-1, R-AI-6 basis.
4. **B-57 LoFi rev 1.2 + B-56**: correct the G2 path and M12 text, state the BSL-2 protocol and attachment route,
   re-cite step.fp_per_min 1.96, add the OCR crop rule and a sixth sourced leaf, re-price the Pi.
5. **Simulator structure (B-29, B-58, B-33, B-59)**, including the label matcher and value parser with the
   silent-confirm-bench constants, before alert-policy work (B-27), so policy is tuned on a model without known levers.
6. **B-7 measurement plan** merged with the pilot protocol, ready for the kit.

User decisions that unblock the most (B-53): order the LoFi kit or rent the G2 first; request the DisplayModule
quote; send the vendor questions (B-71); allow the hosts listed in B-53; decide on the ML2 before 2026-12-31; say
whether bench or aircraft images may go to a cloud API.

No side lane in flight: silent-confirm-bench landed after the cycle-2 integration (quality 4, no score change;
`cycles/cycle-002.md` Side lanes), so `bench/` is free to assign.
