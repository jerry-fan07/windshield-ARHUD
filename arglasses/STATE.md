# State after cycle 0 (bootstrap)

Date: 2026-12-04.

| Track | Score | Claimed | Evidence | Notes |
|---|---|---|---|---|
| LoFi | 24.0 | 96.2 | 0% | rev 0 placeholder: every number ASSUMED |
| HiFi | 24.8 | 99.3 | 0% | rev 0 placeholder: every number ASSUMED |

The scorer weights credit by evidence, so the placeholders score about a quarter of what they claim. The program's
machinery exists and is tested: requirements, calc, scorer, assistant engine, eight procedures, simulator, cycle
workflow. Cycle 0's research fan-out (9 topics) produced `research/` and `data/`.

## Largest gaps

Both tracks: every requirement is an evidence gap, and the simulator's model constants (`assistant/sim/model.yaml`)
are all ASSUMED, which caps every simulated metric.

## Top risks

1. **Display choice for LoFi.** Cheap glasses with a camera API are rare. Birdbath glasses are dark. Waveguide glance
   displays often have no camera.
2. **Near-focus overlays.** Bench work is at 30–60 cm. Most AR optics focus at 1–4 m (focus mismatch, requirement R-DSP-6).
3. **Error-detection performance is unproven.** The simulator's channel qualities are assumptions. Published
   procedural-mistake detection numbers are modest.
4. **Eye protection.** A display that is not Z87.1-rated must be worn under or behind rated protection.
5. **HiFi optics availability.** Waveguide engines that an individual can buy, at the needed FOV and brightness.

## Next focus (cycle 1)

Replace both placeholder designs with researched designs that cite `data/` records. Source the simulator's model
constants that the research supports. Turn the research open questions into backlog items.
