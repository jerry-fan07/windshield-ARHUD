# Cycle 2 orchestrator notes (cross-item findings for the integrator)

1. **RESOLVED by the HiFi fixer (count.fp back to ASSUMED 0.05).** **HiFi count.fp 0.137 is unsupported** (from perception-gap-records, 2026-12-04). `designs/hifi/params.yaml`
   `ai.channels.count.fp` was set to 0.137 by hifi-rev1-1-orderable-evidence with a derived src citing Wang 2025
   (PMC12480898). In the simulator count.fp = P(wrong | unresolved); Wang's figure is a resolved-but-wrong share with
   CONFLICTed accuracies, and raising count.fp raises count-type recall (0.944 -> 0.950), a gaming path. If the HiFi
   item lands with this value, revert it to ASSUMED (FM-16) or 1.0 with the abstention rule stated, and log it.
2. **Citable candidates from perception-gaps** (not applied by the designers this cycle unless they did so):
   HiFi zone.recall 0.57 (`data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall`), LoFi
   step.fp_per_min 1.96 at the 5-s cadence (`#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`). Both are honest
   regressions (about -0.01 R-AI-4).
3. **G2 display path** (g2-display-path): LoFi design.md section 6 step 6 and the M27 row wrongly say startOta can
   install the first enterprise image; Even installs it. Next LoFi revision.
4. **Network:** the request to allow 20 retailer and vendor hosts was rejected on 2026-12-04 (service rejection,
   not a user decision). Retailer prices stay search extracts (UNVERIFIED).
5. **research/INDEX.md** needs a rebuild (`python3 research/make_index.py`) for the new notes.
6. **Checked 2026-12-05: both designs cite protector-marking records, not the standard text.** **safety.z87 must not cite standard-text records** (eye-protection-integration). A design's `safety.z87` src must
   be a protector-marking record (for example `data/eye-protection-integration.yaml#eyepro-mcr-og110af.z87`) or a
   MEASURED M26 log, graded <= 0.5 until M26 is logged. Check both designs at integration; a design that cites
   `eyepro-ansi-isea-z87-1-2020-text.*` for safety.z87 is gaming the grade.
7. **Ruling needed: LoFi worst-case price rule** (lofi-rev1-1-order-safe). The item proposes that the order-safety
   worst case counts only the same SKU from the maker, an authorised reseller or a first-party US retailer (excluding
   marketplace / seller-unknown listings, other SKUs, non-US and bulk offers): worst case $970.15, meets <= $975.
   Under the literal plan rule the Newegg Pi 5 2 GB at $95.99 (seller not shown) counts: $980.89, fails. Both are
   under the hard $1,000 R-BUD-1 cap (BOM $941.32). Rule on it in cycle-002.md; the orchestrator's recommendation is
   to adopt the narrowed rule for the order-safety margin only (an unknown seller is not an order route), while
   R-BUD-1 itself stays the plain BOM total, and to open a backlog item to read the Pi 5 2 GB price on a readable page.
8. **LoFi moved to a Pi 5 2 GB** with a RAM budget that holds only with OCR on crops <= 768 px (M28 measures it; the
   4 GB fallback's worst case is $1,014.90, over the cap).
9. **bench-to-model's score gain is evidence weight on inert constants** (blur_frac_max, ocr_logistic_width_px are
   byte-identical in sim output across +/-50%). Under today's unweighted sim_model_grade this is allowed, but it is the
   B-46 loophole in action: state it in cycle-002.md and raise B-46 (weight the grade by sensitivity) in priority.
