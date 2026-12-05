# Wrong-well errors: how they happen, what could catch them, and a simulator channel spec (WL-1 wrong_well_mm recall 0)

- **Topic:** a sourced catch path for WL-1 `wrong_well_mm` (recall 0.0 in both tiers) and `wrong_well_tpl`, the error type that is 0.74 of the expected errors per run (`data/error-base-rates.yaml`, `wrong_well_type_sum_sourced`). Targets: R-AI-4, R-AI-5, critique #6 (`cycles/c003/critique.md`), P9(d) (`cycles/c003/rule-review/P9.md`).
- **Date researched:** 2026-12-05
- **Role:** researcher (cycle-3 side lane, item `wrong-well-catch-path-research`)
- **Cycle:** 3
- **Method:** four scouts searched the web and the repo. The worker re-read every decisive number at its cited page on 2026-12-05: arXiv PDFs with pdftotext, PubMed abstracts through eutils, Crossref metadata, the Lange thesis through raw.githubusercontent.com, the White 2010 full text through the PMC OAI API, www.eppendorf.com with curl, www.sartorius.com with WebFetch. Tags: **R** = re-read by the worker at the cited page; **E** = search-engine extract only (host refused), `UNVERIFIED`. The worker used 1 web search (a dye price; none found).
- **Structured records:** `data/wrong-well-catch.yaml` (10 records, ids `wwc-*`). Only `wwc-sim-channel-fill` and `wwc-sim-channel-guide` hold values meant for a design or simulator leaf; the rest is evidence.
- **Not edited:** designs, `assistant/sim/model.yaml`, `assistant/sim/perception.py`, `assistant/procedures/`, other data files, `research/INDEX.md` (the integrator should rerun `python3 research/make_index.py`).

## Summary

No published source measures a detection rate for wrong-well errors in manual pipetting. Light-guided plate maps cut how often they happen (errors per run: paper 1.0, tablet 0.125, AR 0.188; reduction 95% CI 0.47-0.99 and 0.34-0.96) but detect nothing. A dispense count is blind to the simulator's injected mode (one dispense shifted by one well keeps the count). Tip tracking at today's sigmas gives 12 (HiFi) to 92 (LoFi) false wrong-well reads per WL-1 run. The one path that can catch `wrong_well_mm` before the seal is a head-camera snapshot of a dyed plate at the end of each wells step. Both cameras give a 96-well opening at least 39 px at 500 mm, so line of sight, not pixels, is the limit. Its per-well hit (0.6-0.986) and false-flag (0.004-0.014) rates are analogues, ASSUMED until a bench test. Expected `wrong_well_mm` recall: 0.44-0.94 in both tiers (planning value 0.51), from 0.

## Findings

All rows seen 2026-12-05. `[n]` = numbered source below.

### F1. Mechanisms: how wrong-well errors happen, with the real rates

| Mechanism | Number | Design / scope | Src | Tag |
|---|---|---|---|---|
| Wrong well + skipped step + repeat, pooled, paper protocol | 0.0048 per step (16 errors / 3,328 steps); 1.0 errors per run; 11 of 16 runs had ≥ 1 | 48 professionals, between subjects, 16 per arm, 208-step 96-well protocol, single-channel pipettes (thesis p.47); no split by class (p.71) | [1] via `data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study` | R |
| Same, earlier pilot, per transfer | 0.0185 (5 / 270; exact Poisson 95% CI 0.0060-0.0432); AR 0 / 270 | 9 PhD students, within subjects, 30 transfers (thesis p.30) | [1] | R, `CONFLICT` with the row above (denominator: transfers only vs all 208 steps; different population). Keep both |
| Per-run rate on WL-1 if Lange's per-step rate holds | 0.37 per 96-dispense step single-channel; 0.056 per step with an 8-channel pipette (12 column acts), but each column error moves 8 wells | derived | `data/error-base-rates.yaml#rate-wl1-wrong_well_mm` | — |
| Errors cluster and propagate | ≥ 18% of 554 DNA samples mixed up (5 duplicates + 84 fixable + 12 unfixable = 101); the bulk on 2 of 7 plates as "a long series of off-by-one and off-by-two errors indicative of single-channel pipetting mistakes"; sex checks found "only a small portion" because neighbours were often the same sex | observational case study, one lab | [2] PDF p.25-27 | R |
| Loss of place after interruptions | sequence errors ×3 after 4.4 s interruptions, ×2 after 2.8 s; non-sequence errors unchanged | lab sequential task, not pipetting | [3] | R |
| What operators report | "finding and keeping track of well positions" 18 of 48; causes: monotony ("lost position, forgot tip change, redoing steps") 14, disruptions 13; aids used: permanent-marker plate marks 25, printed plate layout 10 | interviews | [1] Table 5.14, p.91 | R |
| 384-well with 8/12-channel heads | "alternate well pipetting" is "error-prone"; 16/24-channel heads process full columns, "protecting you from accidental well misidentification"; non-coaxial 12-channel tips "a well-known issue". No number | vendor essay | [4] | R |
| 180° plate rotation | the well array is unchanged by a 180° turn; Tecan DeckCheck cannot flag plates rotated by 180° (robot deck). No rate published | | [5] p.1 | R |
| Multichannel column / row offset rate | not published (scout 3: 13 searches plus PubMed) | | — | — |

What this means for a catch path:

- A lost place in a column-by-column dispense shows up as one skipped well (or column) plus one doubled well, and a shifted run has the same signature at its two ends. That is what the simulator injects for one act: dispense `w` lands in `w + 1` (`assistant/sim/trace.py`), so well `w` is empty and `w + 1` holds two dispenses.
- A count of dispenses (96 wells, 12 columns) is unchanged by this signature, by a swap and by a rotated plate.
- An 8-channel column error empties or doubles 8 wells at once, which makes it easier for any per-well fill check than the single-well case the simulator injects.

### F2. Catch paths, ranked by sourced detection rate and cost

"Commit" is the seal step for both modes (`assistant/procedures/wl1_qpcr.yaml`). "Hit" is P(an injected wrong well is flagged) for the simulator's mode.

| # | Path | Hit on the injected mode | False alarms | Timing vs commit | Cost class | What the head camera could see |
|---|---|---|---|---|---|---|
| 1 | **Dyed mix + head-camera plate snapshot (fill / colour check)** at the end of `dispense_mm` and `add_template` | per well 0.6-0.986 with dye, `ASSUMED` (analogues: AEGIS dyed partial dispense 3/5 cascade, 5/5 always-VLM [6]; phone colorimetric plate reader 98.6-99.6% under controlled light [7]); 0-0.2 without dye (AEGIS water 0/5, 1/5 [6]); × P(usable view) 0.74-0.95 `ASSUMED` | per well 0.004-0.014, `ASSUMED` (1 − Berg accuracy [7]) | before: the `dispense_mm` snapshot lands ≥ 300 s before the seal; the `add_template` snapshot must alert within the 5 s commit grace, so it must run on the fast path (local CV), not a 9.5 s VLM call [6] | no glasses hardware; dyed master mix (consumable; Bio-Rad Precision Blue add-in, QuantiNova, PowerTrack, Forget-Me-Not: E, `UNVERIFIED`, no price found); plate-registration and colour-classifier code | ≥ 39 px per 96-well opening and ≥ 26 px per 384-well well at 500 mm, both tiers (F3). The limit is the view angle: about 20-29° from vertical into a 5.46 mm well (cylinder bound). The WL-1 plate has clear wells in a white shell [8], so dye may also show through the wall (`ASSUMED`, WWC-B2) |
| 2 | **Human re-check that names the well** (second person, or the wearer checking a flagged well) | 0.82 when the check says what and where (115/140 [9]); 0.777 for independent double checks [10]; THERP checker miss 0.1 [11]; **0.15 when the item is unspecific** (3/20 [9]) | not published | before, if done at the seal gate | staff time; a two-operator manual baseline of ≥ 2 h per plate is `UNVERIFIED` [12] | — (needs path 1 or a plate reader to name the well; Lange confirmed flagged wells by eye: a 24 µL deviation is "visible to the eye when visually inspecting wells labeled as possible errors" [1] p.63) |
| 3 | **Light-guided plate map** (tablet or screen under the plate, world-locked AR rings) | detection 0 (not a detector). Prevention: tablet 0.88 (95% CI 0.47-0.99), AR rings 0.81 (0.34-0.96) [1] | — | before (the error is not made) | Pipette Show software $0 + a tablet (unpriced); Well-Lit US$550-600 to build [12]; Gilson TRACKMAN about US$1,482-2,120, TRACKMAN Connected about EUR 2,031 (E, `UNVERIFIED`) | not needed; HiFi rings need ≤ 0.64° registration at 40 cm (`research/wetlab-domain.md`) |
| 4 | **Tip-over-well tracking** (today's `ai.channels.well`) | LoFi 0.045, HiFi 0.871 per wrong well (2 of 3 frames, sigma 9.7 / 2.89 mm) | LoFi 92, HiFi 12 false wrong-well reads per WL-1 run (192 correct dispenses × 0.478 / 0.0644): unusable until a per-event sigma ≤ 1.6 mm | during the act | HiFi markers or IR tool tracking not in either BOM | resolution is enough; the hand-held tip from a head camera is unpublished; RoboCulture's robot camera gets 570/576 insertions [13] |
| 5 | **Dispense count or column tally** (connected pipette log, Sartorius Picus 2 plate tracker [14], a voice "column n done") | **0** for the injected mode (count unchanged); catches only an omitted or extra dispense | — | before | Picus 2: no list price published [14]; Gilson PIPETMAN M Connected: not recorded | — |
| 6 | **Barcode tube or plate tracking** | **0** for position; identity errors OR 4.39 (95% CI 3.05-6.32), about 77% fewer [15] | — | before (identity) | scanner class; already the program's barcode channel | — |
| 7 | **Post-run readout** (dye on a plate reader, qPCR NTC and Ct QC, genotype checks) | Lange's method finds all classes (reader flag at 15% deviation plus a visual check) [1] p.63; sex checks found "only a small portion" [2] | — | **after** the commit (the run is spent) | plate reader time | — |

Ranking. Paths 1 and 2 are the only ones that can see the injected mode before the seal, and path 2 needs something to name the well. So path 1 carries the channel spec (F4), and path 2 is how its flag is acted on. Path 3 is the best-evidenced aid, but as prevention, not recall (F4b). Paths 4-6 score 0 or worse on this mode at today's evidence. Path 7 is after commit, and is the ground truth the pilot already uses (`research/pilot-protocol.md`, WL-1 row 7).

**Critique #6 as proposed** (a column-by-column cue with a per-column confirm, and a column-count check at the seal gate) is path 5 plus path 3's cue. Against the injected mode the count has hit 0. Any simulated recall it showed would come from adding `dispense_mm` to a verify gate, i.e. an ASK that names no well, credited at `p_notice` 0.8. White's unspecific items were found 3/20 (and 9/20, 12/20 for order-label items, `assistant/sim/model.yaml` p_notice note). That is the lever critique #7 and rule P3 guard, not a catch.

### F3. What the design cameras resolve on a plate

px/mm = W / (2 d tan(HFOV/2)): LoFi IMX708 4,608 px over 66°, HiFi IMX519 4,656 px over 66° (`wwc-pixel-budget`).

| d (mm) | px/mm LoFi / HiFi | 96-well pitch 9 mm (px) | 96-well opening 5.46 mm (px) | 384-well pitch 4.5 mm (px) | 384-well side 3.63 mm (px) |
|---|---|---|---|---|---|
| 300 | 11.83 / 11.95 | 106 / 108 | 65 / 65 | 53 / 54 | 43 / 43 |
| 400 | 8.87 / 8.96 | 80 / 81 | 48 / 49 | 40 / 40 | 32 / 33 |
| 500 | 7.10 / 7.17 | 64 / 65 | 39 / 39 | 32 / 32 | 26 / 26 |

That is 3.5-6× the program's ASSUMED 2 and 4 px/mm well thresholds. The HiFi HFOV `CONFLICT` (67° in a product extract) lowers its values by about 2%.

Line of sight into a well is the real limit. Liquid at depth h below the rim of an opening D is visible only within atan(D/h) of vertical:

| Well | Cone from vertical |
|---|---|
| Bio-Rad HSP9601, liquid at the full 14.81 mm depth | 20.2° |
| Bio-Rad HSP9601, liquid 10 mm below the rim (illustrative) | 28.6° |
| 384-well, full depth | 17.6° |

A PCR well tapers, and the height of 15-20 µL in it is not in the Opentrons definition read here [8], so the real cone is unknown (WWC-B6). A head-worn camera over a bench plate looks 20-40° or more off vertical (`ASSUMED`; the LoFi camera is aimed 10° below the head axis, `designs/lofi/params.yaml`). So a usable snapshot may need the wearer to look straight down at the plate on a prompt. That is why `view_ok` is a compliance-type parameter.

### F4. Simulator channel spec

#### F4a. `ai.channels.fill`: a plate snapshot of a dyed plate at the end of each wells step

**Evidence it needs:**

- the per-well hit and false-flag rates of a head-worn snapshot on a dyed plate (WWC-B2);
- the share of usable snapshots (WWC-B1);
- dye compatibility with the WL-1 probe assay (WWC-B3).

None is published. Until they are measured, every planning value is `ASSUMED`, and the brackets are analogues tagged `UNVERIFIED`.

**Parameters** (`data/wrong-well-catch.yaml#wwc-sim-channel-fill`):

| Parameter | Planning v | Bracket (src) | Replaced by |
|---|---|---|---|
| `view_ok`: P(a snapshot shows all 96 wells unoccluded, at an angle that shows the contents) | 0.85 `ASSUMED` (= `model.yaml` in_view as a stand-in) | 0.74-0.95 (prompted-action compliance: checklist audit 0.74 to required scan confirmation 0.95, `data/perception-channels.yaml`, both `UNVERIFIED`) | WWC-B1 |
| `hit_per_well_dyed`: P(a well that missed its dispense is flagged) | 0.6 `ASSUMED` (low end) | 0.6-0.986 (AEGIS dyed 3/5 [6]; Berg lowest accuracy [7]) | WWC-B2 |
| `hit_per_well_undyed` | 0 `ASSUMED` | 0-0.2 (AEGIS water 0/5, 1/5 [6]) | WWC-B2, undyed arm |
| `fa_per_well`: P(a correct well is flagged), per snapshot (no vote credit: a still plate's glare or bubble repeats in every frame) | 0.014 `ASSUMED` (high end) | 0.004-0.014 (1 − Berg accuracy [7]) | WWC-B2 |
| `fa_per_well` ceiling that keeps WL-1's own FA/h at the R-AI-6 target | — | LoFi 0.0030, HiFi 0.0013 (pooled: 0.0185 / 0.0068) | a design may switch alerts on only below this |
| snapshots per WL-1 run / wells per snapshot | 2 / 96 | `wl1_qpcr.yaml` wells steps | — |
| latency budget | ≤ 5 s, fast path | `commit_grace` in `assistant/sim/trace.py` | — |

**Mapping for `wrong_well_mm` and `wrong_well_tpl`** (a cycle-4 engineer item: `assistant/sim/perception.py`, `assistant/engine.py`, a test; logged under rule P3 with the private before/after):

1. At the end of `dispense_mm`, and of `add_template` (when the next step starts), make one `view_ok` draw per snapshot. Draw the per-well flags from a generator of their own, seeded by one draw of the main stream, as perception.py already does for spurious step recognitions. Then the channel moves no other draw.
2. For every well, compare what it received in this step with the plate map:
   - `wrong_well_mm`: the `(w + 1) mod n` injection leaves well `w` with no mix. It is flagged with `hit_per_well_dyed`.
   - `wrong_well_tpl`: well `w` stays blue (mix only) where green is expected (blue mix + yellow template buffer, the two-dye scheme). It is flagged with `hit_per_well_dyed`.
   - The doubled neighbour (`w + 1`) is not credited: telling 30 µL from 15 µL is not shown by any source.
   - Every other well is flagged with `fa_per_well`. Unflagged wells count as wells evidence (`wells_ok`).
3. A flag becomes a `well` observation from channel `fill` that does not match the plate map. Two routes:
   - **Route A (ALERT):** `ALERT wrong_well` under a new `ai.policy.fill_alerts`. A design may set it true only if `fa_per_well` is at or below its tier's ceiling. Today's `well_alerts` flag stays with the tip channel.
   - **Route B (targeted ASK):** "Well C5 looks empty, please check", credited `p_notice` 0.8. This is White's specific case [9]; the current whole-plate ASK is the unspecific one.
4. **Mapping M1 (recommended):** a usable snapshot with no flag verifies the wells, so the seal-gate ASK "I could not confirm every well in add_template" does not fire. **M2 (sensitivity):** that ASK stays.
5. The procedure must declare the dye on both wells steps. That is a world value under rule P3, so it needs a source or `ASSUMED`. A step without dye uses `hit_per_well_undyed`. NTC wells that get undyed water are blind to the colour check (their share of a plate is set by the plate map, `ASSUMED`).

**Expected recall, both tiers** (both cameras resolve the same, so the brackets are the same; b0 and r0 are today's `wrong_well_tpl` before-commit and recall from `eval/sim_<tier>.json`: LoFi 0.388 / 0.762, HiFi 0.400 / 0.770):

| Case | v | h | `wrong_well_mm` recall = before (A: v·h; B: v·h·0.8) | `wrong_well_tpl` before, M1 A: v·h + (1−v)·b0 (LoFi / HiFi) | `wrong_well_tpl` recall, M1 A: v·h + (1−v)·r0 |
|---|---|---|---|---|---|
| low | 0.74 | 0.6 | A 0.444; B 0.355 | 0.545 / 0.548 | 0.642 / 0.644 |
| planning | 0.85 | 0.6 | A 0.510; B 0.408 | 0.568 / 0.570 | 0.624 / 0.626 |
| high | 0.95 | 0.986 | A 0.937; B 0.749 | 0.956 / 0.957 | 0.975 / 0.976 |
| no dye (max) | 0.95 | 0.2 | A 0.19 | — | — |

- Under M1, `wrong_well_tpl` recall *falls* at the low and planning ends (0.762 → 0.64), because a snapshot that misses the error also stops the whole-plate ASK, which the simulator credits at 0.8. Its before-commit still rises (0.388 → 0.55-0.96).
- Under M2 (ASK kept, Route A), `wrong_well_tpl` before-commit is 1 − (1 − v·h)(1 − b0): LoFi 0.660 / 0.700 / 0.961 at low / planning / high. Recall is 0.868 / 0.883 / 0.985.

**Effect on the scored rows** (severity-weighted over 48 modes, total weight 123; `wrong_well_mm` has severity 2, `wrong_well_tpl` severity 3):

- R-AI-4 (recall): +(2·mm + 3·Δtpl)/123. Route A, M1: LoFi +0.004 to +0.020, HiFi +0.004 to +0.020. Route B: +0.001 to +0.013.
- R-AI-5 (before commit): LoFi +0.011 to +0.029, HiFi +0.011 to +0.029 (Route A, M1). Route B: +0.007 to +0.022. Under M2, the planning case gives about +0.011 (R-AI-4) and +0.016 (R-AI-5).
- R-AI-6 (FA/h), Route A at planning values:
  - false flags per WL-1 run = 2 × 0.85 × 96 × 0.014 = 2.29;
  - pooled FA/h rises by 2.29 × 300 / 927 = +0.74: LoFi 0.91 → 1.65 (target 2.0, met), HiFi 0.60 → 1.34 (target 1.0, **missed**);
  - at `fa_per_well` 0.004: +0.21/h (LoFi 1.12, HiFi 0.81).
  So HiFi may use Route A only once WWC-B2 shows f ≤ 0.0068 (pooled) or ≤ 0.0013 (WL-1's own FA/h).
- R-AI-7 (asks/h), Route B: flags become asks, about +0.74/h pooled at planning values. M1 also removes up to one whole-plate ASK per usable snapshot (about −0.27/h). Both tiers stay under their targets (10 / 5).
- P9(d): c*(s = 0.5) = a/(1 − a) on the protected basis, so a mode leaves the P9(d) list once a ≥ 0.231. `wrong_well_mm` at the low end gives c* 0.80 (Route A) or 0.55 (Route B), so it would leave the list in both tiers.

These are expectations from the formulas above, not simulator runs. No model constant, design or procedure was changed, so no private run was made. A cycle-4 item gets its numbers from the private run that rule P3 requires.

#### F4b. `ai.channels.guide`: a lit-well guide driven by the assistant's plate map

A guide is prevention: credit it as `p_prevented` for the wrong_well mode of a wells step. Today `PREVENTABLE` in `assistant/sim/run.py` excludes wrong_well. The credit moves only R-AI-8 (protected); recall and before-commit do not move.

| Parameter | v | src |
|---|---|---|
| `prevention`, tablet or screen under the plate | 0.47 | the lower 95% bound of 0.88 [1]. This is the same rule as `model.yaml` cue_prevention, set at or below the lower bound because Lange pools wrong-well, skip and repeat errors on a first-time protocol |
| `prevention`, world-locked rings (HiFi) | 0.34 | the lower bound of 0.81 [1] |

Expected `wrong_well_mm` protected = p + (1 − p)·a:

- 0.47 with the tablet guide alone (a = 0);
- 0.74 with the tablet guide plus the fill check at planning values (a = 0.51, `ASSUMED` inputs).

Transfer to a uniform master-mix dispense, which needs no plate-map lookup, is unmeasured (WWC-B4).

## Implications

**LoFi (≤ $1k)**

- The fill check needs no new hardware. The IMX708 gives ≥ 39 px per well opening at 500 mm. It needs a dyed master mix (a reagent choice), plate registration (plate corners to a 96-well template), and a local colour classifier on the Pi on the fast path. A cloud VLM call would miss the 5 s grace at the seal.
- Route A fits LoFi's FA budget even at the conservative `fa_per_well` (pooled 1.65/h ≤ 2.0). But WL-1's own FA/h would pass 2.0 above f ≈ 0.003, so measure before switching alerts on.
- A light guide costs more than the LoFi headroom: the worst case is US$970.15 (`cycles/c003/rule-review.md` P1), and Well-Lit is US$550-600. A guide on LoFi therefore depends on the user answering P10: do site-owned bench instruments count?
- Without a dye, the check's ceiling is about 0.19 recall. Do not adopt it without the dye.

**HiFi (≤ $10k)**

- The same fill check works with the IMX519 (same pixel budget). The planned AprilTag plate frame (FM-18) gives the plate registration.
- HiFi's tighter FA target (1.0/h) means Route A needs `fa_per_well` ≤ 0.0068 (pooled). Until WWC-B2 shows that, use Route B (ASKs naming the well).
- A world-locked well ring can be credited only as prevention (0.34 planning), and only after the 0.64° registration holds. Tip tracking stays advisory until a per-event sigma of ≤ 1.6 mm is measured (FM-18).

## Open questions

Each line names the measurement or host that would answer it.

1. **WWC-B1 `view_ok`.** In ≥ 20 operators × WL-1 runs with the LoFi and HiFi head mounts, what share of end-of-step snapshots shows all 96 wells unoccluded at an angle that shows the contents? Test unprompted and with a "look at the plate" prompt. Report a Wilson 95% CI.
2. **WWC-B2 per-well hit and false-flag rates.**
   - Plates: Bio-Rad HSP9601 (clear wells) and an opaque white PCR plate, 15 µL blue mix ± 5 µL yellow template buffer. Seed empty, blue-only and doubled wells at known positions.
   - Conditions: head camera at 300 / 400 / 500 mm, 0-60° from vertical, 500 and 1,000 lx. Score against the plate map.
   - Sample size: zero false flags in ≥ 2,400 correct wells (about 25 plates) shows f ≤ 0.00125 at 95%, below HiFi's ceiling. About 300 seeded wells give h to about ± 0.05.
   - Run an undyed arm too.
3. **WWC-B3 dye compatibility.** Run the WL-1 GAPDH probe assay with and without the dye on the program's qPCR instrument and report the Ct shift. The vendor claims (QuantiNova, PowerTrack, Precision Blue) are `UNVERIFIED`, because www.qiagen.com, www.thermofisher.com, www.bio-rad.com and biotium.com are refused here. Is there a dyed probe-format mix?
4. **WWC-B4 light guide on routine work.** A/B test with n ≥ 20 operators per arm: a uniform master-mix dispense and a template per plate map, single- and 8-channel, scored on a plate reader as Lange did. Does the 0.81-0.88 reduction hold without a lookup per act?
5. **WWC-B5 multichannel offsets, rotation and interruptions.** Run 8-channel 12-column dispenses with dyed mix, with and without a scripted 3-5 s interruption, scored by plate photo. No published rate exists for column or row offsets or 180° rotation.
6. **WWC-B6 fill geometry.** Measure the liquid height of 15 and 20 µL in an HSP9601 well (depth gauge or section drawing), then recompute the line-of-sight cone.
7. **Lange per-class split.** How many of Lange's 16/3/2 errors were wrong-well rather than skip or repeat? Ask the author, or get the per-participant Excel sheets. This would replace the pooled 0.0048.
8. **Well-Lit preprint full text** (measured error rate, 2 h baseline): needs www.biorxiv.org allowed.
9. **Commercial claims.** Gilson TRACKMAN / PipettePilot (www.gilson.com), PlatR's "0% pipetting errors" (biosistemika.com), Labrat d'Or Well-Watcher (which senses the tip-entered well; www.the-scientist.com) and a dyed-mix price (www.bio-rad.com) are all on refused hosts and stay `UNVERIFIED`.
10. **Pilot protocol interaction.** `research/pilot-protocol.md` allows at most one marker dye per master mix, and its truth readout uses dyes. A blue tracking dye in the mix would need that owner to re-check the readout.
11. **Simulator p_notice for unspecific ASKs.** The whole-plate seal-gate ASK names no well, yet it is credited at `p_notice` 0.8, a value mapped from White's *specific* checklist items; unspecific items were found 15-60% [9]. This inflates today's `wrong_well_tpl` recall (0.762). A `model.yaml` analyst item should decide whether p_notice depends on whether the ASK names its target.

## Sources

1. Lange, S. (2023). Evaluating the Effect of AR Assistance on Task Performance in Manual Liquid Handling Scenarios (master's thesis, Univ. Würzburg). https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (pages 30, 47, 63, 71, 79, 91)
2. Broman, K. W. et al. (2015). Identification and correction of sample mix-ups in expression genetic data: a case study. G3 5(10). https://arxiv.org/pdf/1402.2633v3 (PDF p.25-27)
3. Altmann, E. M., Trafton, J. G., Hambrick, D. Z. (2014). Momentary interruptions can derail the train of thought. J Exp Psychol Gen 143(1):215-226. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=23294345
4. Eppendorf Lab Academy, "Pipetting small volumes: how to tame the 384-well beast". https://www.eppendorf.com/us-en/lab-academy/life-science/cell-biology/pipetting-small-volumes-how-to-tame-the-384-well-beast
5. Labware Setup Checker (2026). https://arxiv.org/pdf/2610.02668 (p.1, DeckCheck limits; 97.73% labware classification)
6. AEGIS (2026). https://arxiv.org/pdf/2607.15620 (p.4 setup; p.7 offline F1; p.8 drift; p.9 Table 2, latency, cost)
7. Berg, B. et al. (2015). Cellphone-based hand-held microplate reader for point-of-care testing of ELISA. ACS Nano 9(8):7857-66. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=26159546
8. Opentrons labware definition, Bio-Rad 96-well 200 µL PCR plate (HSP9601, "white-clear"). https://raw.githubusercontent.com/Opentrons/opentrons/edge/shared-data/labware/definitions/2/biorad_96_wellplate_200ul_pcr/1.json
9. White, R. E. et al. (2010). Simulated chemotherapy double checks. Qual Saf Health Care. https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/
10. Westbrook, J. I. et al. (2026). Is independent double-checking superior to single-checking in medication administration error detection? BMJ Qual Saf. https://api.crossref.org/works/10.1136/bmjqs-2025-019743
11. NUREG/CR-1278 (THERP), Chapter 20 HEPs, via `data/error-base-rates.yaml#nureg-cr-1278-ch20-heps`. https://www.osti.gov/servlets/purl/5752058
12. Gómez-Sjöberg, R., Cabrera, Cote (2021). Well-Lit: a programmable and customizable assistant for manual multi-well plate pipetting (bioRxiv). https://api.crossref.org/works/10.1101/2021.12.17.473010; manual baseline via `data/wetlab-domain.yaml#czbiohub-welllit` (`UNVERIFIED`)
13. RoboCulture (2025). https://arxiv.org/pdf/2505.14941 (Table II, p.6)
14. Sartorius Picus 2 product page. https://www.sartorius.com/en/products/pipetting/electronic-pipettes/picus-2
15. Snyder, S. R. et al. (2012). Effectiveness of barcoding for reducing patient specimen and laboratory testing identification errors. Clin Biochem 45(13-14):988-98. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=22750145
16. ProBio (2023). https://arxiv.org/pdf/2311.00556 (Table 3, p.7: transparent-solution status, CLS 57.22% best vision-only, 62.43% protocol-guided)
17. Search extracts only (`UNVERIFIED`; hosts refused): Bio-Rad Precision Blue 1725555 (www.bio-rad.com); QuantiNova (www.qiagen.com); PowerTrack (www.thermofisher.com); Forget-Me-Not (biotium.com); Gilson TRACKMAN prices (gilson.com, weberscientific.com, geneseesci.com).
