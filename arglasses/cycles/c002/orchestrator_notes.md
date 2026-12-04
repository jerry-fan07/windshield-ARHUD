# Cycle 2 orchestrator notes (cross-item findings for the integrator)

1. **HiFi count.fp 0.137 is unsupported** (from perception-gap-records, 2026-12-04). `designs/hifi/params.yaml`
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
