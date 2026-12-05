# Wrong-well errors: how they happen, what could catch them, and a simulator channel spec (WL-1 wrong_well_mm recall 0)

- **Topic:** a sourced catch path for WL-1 `wrong_well_mm` (recall 0.0 in both tiers) and `wrong_well_tpl`. Together they are 0.74 expected wrong-well errors per WL-1 run (2 × 0.37), 0.94 of WL-1's sourced 0.789 errors per run (`data/error-base-rates.yaml#base-rates-summary.wrong_well_type_sum_sourced` and `.wl1_expected_errors_per_run_sourced`). Targets: R-AI-4, R-AI-5, critique #6 (`cycles/c003/critique.md`), P9(d) (`cycles/c003/rule-review/P9.md`).
- **Date researched:** 2026-12-05
- **Role:** researcher (cycle-3 side lane, item `wrong-well-catch-path-research`)
- **Cycle:** 3
- **Method:** four scouts searched the web and the repo. The worker re-read every decisive number at its cited page on 2026-12-05: arXiv PDFs with pdftotext, PubMed abstracts through eutils, Crossref metadata, the Lange thesis through raw.githubusercontent.com, the White 2010 full text through the PMC OAI API, www.eppendorf.com with curl, www.sartorius.com with WebFetch. Three red-team lenses then checked it; the fixer re-read the AEGIS PDF (p.7, p.9), the Lange thesis p.91, the Snyder and M.A.P.L.E. abstracts, the White full text and the arXiv 2610.02668 title page, and recomputed every derived value. Tags: **R** = re-read at the cited page; **E** = search-engine extract only (host refused), `UNVERIFIED`. Web searches: worker 1, fixer 0.
- **Structured records:** `data/wrong-well-catch.yaml` (10 records, ids `wwc-*`). Only `wwc-sim-channel-fill` and `wwc-sim-channel-guide` hold values meant for a design or simulator leaf; the rest is evidence.
- **Not edited:** designs, `assistant/sim/model.yaml`, `assistant/sim/perception.py`, `assistant/procedures/`, other data files, `research/INDEX.md` (the integrator should rerun `python3 research/make_index.py`).

## Summary

No published source measures a detection rate for wrong-well errors in manual pipetting. Light-guided plate maps cut how often they happen (reduction 0.88, 95% CI 0.47-0.99, tablet; 0.81, 0.34-0.96, AR) but detect nothing. A dispense count is blind to the simulator's injected mode. Tip tracking at today's sigmas gives 12 (HiFi) to 92 (LoFi) false wrong-well reads per WL-1 run. The one path that can catch `wrong_well_mm` before the seal is a prompted head-camera snapshot of a dyed plate after each wells step. Pixels suffice (≥ 39 px LoFi, ≥ 32 px HiFi per 96-well opening at 500 mm); an unprompted view angle does not. Every rate is an analogue or `ASSUMED`. Expected `wrong_well_mm` recall is 0.17-0.94 (planning 0.51), no floor, and only once a measured false-flag rate passes the alert gate (≤ 0.0030 LoFi, ≤ 0.0013 HiFi) and the scorer matches flags by well.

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
| What operators report | "finding and keeping track of well positions" 18 of 48; causes: monotony ("lost position, forgot tip change, redoing steps") 14, disruptions 13; aids used: permanent-marker plate marks 25, printed or digital plate layout 10 | interviews | [1] Table 5.14, p.91 | R |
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
| 1 | **Dyed mix + prompted head-camera plate snapshot (fill / colour check)** at the end of `dispense_mm` and `add_template` | per well 0.23-0.986 with dye, `ASSUMED` (analogues: AEGIS dyed partial dispense 3/5, Wilson 95% 0.23-0.88, cascade; 5/5 always-VLM; its cue is dye left in a robot tip, not the well contents [6]; phone colorimetric reader diagnostic accuracy 98.6-99.6% in a transmitted-light fixture [7]); 0-0.2 without dye (AEGIS water 0/5, 1/5 [6]); × P(usable view) 0.74-0.95 prompted (`UNVERIFIED` compliance mapping), about 0 unprompted (`ASSUMED`, F3) | per well 0.004-0.014, `ASSUMED` (1 − Berg diagnostic accuracy [7]), one-sided: AEGIS's front-view scorer flagged 6 of 10 normal wells offline [6] p.7, and its VLM paused once on a normal water well live [6] p.9 | before: the `dispense_mm` snapshot lands ≥ 300 s before the seal; the `add_template` snapshot must alert within the 5 s commit grace on the fast path (local CV, not a 9.5 s VLM call [6]) and fires on the engine's own step-end trigger, which is on time in about 0.51 of runs today (F4a) | no glasses hardware; dyed master mix (consumable; Bio-Rad Precision Blue add-in, QuantiNova, PowerTrack, Forget-Me-Not: E, `UNVERIFIED`, no price found); plate-registration and colour-classifier code | LoFi ≥ 39 px and HiFi rev 2 ≥ 32 px per 96-well opening at 500 mm (F3). The limit is the view angle: about 20-29° from vertical into a 5.46 mm well (cylinder bound). The HSP9601 geometry used here (WL-1 names no plate model; white-well qPCR plates are also common) has clear wells in a white shell [8], so dye may also show through the wall (`ASSUMED`, WWC-B2) |
| 2 | **Human re-check that names the well** (second person, or the wearer checking a flagged well) | 0.82 when the check says what and where (115/140 [9]); 0.777 for independent double checks [10]; THERP checker miss 0.1 [11]; **0-0.6 when the item is unspecific** (patient ID 3/20, order-label 9/20 and 12/20, clinical decision 0/30 [9]) | not published | before, if done at the seal gate | staff time; a two-operator manual baseline of ≥ 2 h per plate is `UNVERIFIED` [12] | — (needs path 1 or a plate reader to name the well; Lange confirmed flagged wells by eye: a 24 µL deviation is "visible to the eye when visually inspecting wells labeled as possible errors" [1] p.63) |
| 3 | **Light-guided plate map** (tablet or screen under the plate, LED panel, world-locked AR rings) | detection 0 (not a detector). Prevention: tablet 0.88 (95% CI 0.47-0.99), AR rings 0.81 (0.34-0.96) [1]. M.A.P.L.E. LED panels: no rate in either abstract [17][18] | — | before (the error is not made) | Pipette Show software $0 + a tablet (unpriced); Well-Lit US$550-600 to build [12]; M.A.P.L.E. open source, unpriced [17]; Gilson TRACKMAN about US$1,482-2,120, TRACKMAN Connected about EUR 2,031 (E, `UNVERIFIED`) | not needed; HiFi rings need ≤ 0.64° registration at 40 cm (`research/wetlab-domain.md`) |
| 4 | **Tip-over-well tracking** (today's `ai.channels.well`) | flagged as a mismatch with p 0.52 (LoFi) and 0.94 (HiFi), correctly localised 0.045 / 0.871 (2 of 3 frames, sigma 9.7 / 2.89 mm; a wrong read of well `w + 1` is reported as `w + 2`, still a mismatch, `assistant/sim/perception.py`) | each correct dispense flagged with p 0.478 (LoFi) / 0.064 (HiFi): 92 / 12 false wrong-well reads per WL-1 run (192 dispenses); LoFi's flag carries almost no information. Unusable until a per-event sigma ≤ 1.6 mm | during the act | HiFi markers or IR tool tracking not in either BOM | resolution is enough; the hand-held tip from a head camera is unpublished; RoboCulture's robot camera gets 570/576 insertions [13] |
| 5 | **Dispense count or column tally** (connected pipette log, Sartorius Picus 2 plate tracker [14], a voice "column n done") | **0** for the injected mode (count unchanged); catches only an omitted or extra dispense | — | before | Picus 2 1-channel 5-120 µL: US$1,150 2024 US suggested list (`data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.list_price_usd_2024`); the product page shows only customer-specific pricing [14]. HiFi rev 2 already carries one (LH-747041, host-commanded): count and a possible step-end trigger, no position. Gilson PIPETMAN M Connected: not recorded | — |
| 6 | **Barcode tube or plate tracking** | **0** for position; identity errors OR 4.39 (95% CI 3.05-6.32) for barcoding systems and 5.93 (5.28-6.67) for point-of-care testing (17 studies: 10 patient-specimen, 7 point-of-care), about 77% fewer [15] | — | before (identity) | scanner class; already the program's barcode channel | — |
| 7 | **Post-run readout** (dye on a plate reader, backlit plate inspection, qPCR NTC and Ct QC, genotype checks) | Lange's method finds all classes (reader flag at 15% deviation plus a visual check) [1] p.63; sex checks found "only a small portion" [2]; M.A.P.L.E. names QC use for "visualizing well formatting errors", no rate [17] | — | **after** the commit (the run is spent) | plate reader time | — |

Ranking. Paths 1 and 2 are the only ones that can see the injected mode before the seal, and path 2 needs something to name the well. So path 1 carries the channel spec (F4), and path 2 is how its flag is acted on. Path 3 is the best-evidenced aid, but as prevention, not recall (F4b). Paths 4-6 score 0 or worse on this mode at today's evidence. Path 7 is after commit, and is the ground truth the pilot already uses (`research/pilot-protocol.md`, WL-1 row 7).

**Critique #6 as proposed** (a column-by-column cue with a per-column confirm, and a column-count check at the seal gate) is path 5 plus path 3's cue. Against the injected mode the count has hit 0. Any simulated recall it showed would come from adding `dispense_mm` to a verify gate, i.e. an ASK that names no well, credited at `p_notice` 0.8. White's unspecific items were found 0/30 to 12/20 (`assistant/sim/model.yaml` p_notice note gives 9/20 and 12/20). That is the lever critique #7 and rule P3 guard, not a catch.

### F3. What the design cameras resolve on a plate

px/mm = W / (2 d tan(HFOV/2)): LoFi IMX708 4,608 px over 66°; HiFi rev 2 OAK-FFC IMX378 4,056 px over 69° (`designs/hifi/params.yaml` camera; `wwc-pixel-budget`).

| d (mm) | px/mm LoFi / HiFi | 96-well pitch 9 mm (px) | 96-well opening 5.46 mm (px) | 384-well pitch 4.5 mm (px) | 384-well side 3.63 mm (px) |
|---|---|---|---|---|---|
| 300 | 11.83 / 9.84 | 106 / 89 | 65 / 54 | 53 / 44 | 43 / 36 |
| 400 | 8.87 / 7.38 | 80 / 66 | 48 / 40 | 40 / 33 | 32 / 27 |
| 500 | 7.10 / 5.90 | 64 / 53 | 39 / 32 | 32 / 27 | 26 / 21 |

LoFi is 3.5-5.9× the program's `ASSUMED` 2 px/mm (96-well) threshold and 1.8-3.0× the 4 px/mm (384-well) threshold; HiFi rev 2 (about 17% fewer px/mm than LoFi) is 3.0-4.9× and 1.5-2.5×.

Line of sight into a well is the real limit. Liquid at depth h below the rim of an opening D is visible only within atan(D/h) of vertical:

| Well | Cone from vertical |
|---|---|
| Bio-Rad HSP9601, liquid at the full 14.81 mm depth | 20.2° |
| Bio-Rad HSP9601, liquid 10 mm below the rim (`ASSUMED` depth, WWC-B6) | 28.6° |
| 384-well, full depth | 17.6° |

A PCR well tapers, and the height of 15-20 µL in it is not in the Opentrons definition read here [8], so the real cone is unknown and narrower (WWC-B6). The corner wells sit 58.7 mm from the plate centre (8.3° at 400 mm). So every well is inside the cone only if the camera is within about 89 mm (full depth) to 160 mm (10 mm depth) of the plate centre horizontally, at an `ASSUMED` 400 mm height. For LoFi (camera 10° below the head axis, `designs/lofi/params.yaml`; 41° vertical field) that means the head pitched about 46-55° or more below horizontal. An operator standing at a bench normally sees the plate further off vertical (`ASSUMED`). So the channel is specified with a prompt ("look down at the plate"), `view_ok` is a compliance-type parameter, and the unprompted value is taken as 0 until WWC-B1 measures it.

### F4. Simulator channel spec

#### F4a. `ai.channels.fill`: a prompted plate snapshot of a dyed plate at the end of each wells step

**Evidence it needs:**

- the per-well hit and false-flag rates of a head-worn snapshot on a dyed plate (WWC-B2);
- the share of usable snapshots, prompted and unprompted (WWC-B1);
- dye compatibility with the WL-1 probe assay (WWC-B3).

None is published. Until they are measured, every planning value is `ASSUMED`, and the brackets are analogues tagged `UNVERIFIED`.

**Parameters** (`data/wrong-well-catch.yaml#wwc-sim-channel-fill`):

| Parameter | Planning v | Bracket (src) | Replaced by |
|---|---|---|---|
| `view_ok`: P(a snapshot after a "look down at the plate" prompt shows all 96 wells unoccluded, at an angle that shows the contents) | 0.85 `ASSUMED` (= `model.yaml` in_view as a stand-in; optimistic, since in_view ignores the cone, F3) | 0.74-0.95 (prompted-action compliance: checklist audit 0.74 to required scan confirmation 0.95, `data/perception-channels.yaml`, both `UNVERIFIED`; no geometric basis) | WWC-B1 prompted arm |
| `view_ok_unprompted` | 0 `ASSUMED` (F3 geometry) | — | WWC-B1 unprompted arm |
| `hit_per_well_dyed`: P(a well that missed its master mix is flagged) | 0.6 `ASSUMED` (the AEGIS point estimate, not a bound) | 0.23-0.986 (AEGIS 3/5 Wilson lower bound [6]; Berg lowest accuracy [7]) | WWC-B2 |
| `hit_per_well_tpl_dyed`: P(a well that missed its template is flagged; blue where green is expected) | 0.6 `ASSUMED` (= `hit_per_well_dyed`; a smaller hue cue that no analogue measures) | mapped from the row above | WWC-B2 blue-vs-green arm |
| `hit_per_well_undyed` | 0 `ASSUMED` | 0-0.2 (AEGIS water 0/5, 1/5 [6]) | WWC-B2, undyed arm |
| `fa_per_well`: P(a correct well is flagged), per snapshot (no vote credit: a still plate's glare or bubble repeats in every frame) | 0.014 `ASSUMED` (high end of an analogue, not a bound) | 0.004-0.014 (1 − Berg accuracy [7]); one-sided: AEGIS flagged 6 of 10 normal wells offline [6] p.7 | WWC-B2 |
| **Alert gate**: `fa_per_well` ceiling that keeps WL-1's own FA/h at the R-AI-6 target | — | LoFi 0.0030, HiFi 0.0013 (pooled, for reference only: 0.0185 / 0.0068) | a design may switch alerts on only at or below the WL-1 ceiling |
| snapshots / prompts per WL-1 run; wells per snapshot | 2 / 2; 96 | `wl1_qpcr.yaml` wells steps | — |
| latency budget | ≤ 5 s, fast path, including the trigger | `commit_grace` in `assistant/sim/trace.py` | — |
| trigger on time (`add_template` snapshot) | LoFi 0.509, HiFi 0.519 | b0 / r0 of today's `wrong_well_tpl` (the seal-gate ASK uses the same trigger), `eval/sim_<tier>.json` | cycle-4 private run |

**Mapping for `wrong_well_mm` and `wrong_well_tpl`** (a cycle-4 engineer item: `assistant/sim/perception.py`, `assistant/engine.py`, `assistant/sim/run.py`, a test; logged under rule 3 with the private before/after):

1. **Trigger and prompt.** At the end of `dispense_mm` and of `add_template`, the engine knows only its own step-end evidence (voice "next", a step recognition, or on HiFi rev 2 the Picus 2 completed-action report). On it, the engine gives a "look down at the plate" prompt and takes one snapshot after the fast latency. The simulator times that snapshot at the trigger event, not at the true `s.end`. Periodic snapshots during `add_template` are the alternative; they multiply false flags. The prompt is a CUE but not an info pre-cue of the next step, or `run.py` would credit `cue_prevention` to that step's preventable modes (WL-1 `omit_seal`). Then make one `view_ok` draw per snapshot.
2. **Per-well flags.** Draw them from a generator of their own, seeded by one draw of the main stream, as perception.py already does for spurious step recognitions. Then the channel moves no other draw. For every well, compare what it received in this step with the plate map:
   - `wrong_well_mm`: the `(w + 1) mod n` injection leaves well `w` with no mix. It is flagged with `hit_per_well_dyed`.
   - `wrong_well_tpl`: well `w` stays blue (mix only) where green is expected (blue mix + yellow template buffer, the two-dye scheme). It is flagged with `hit_per_well_tpl_dyed`.
   - The doubled neighbour (`w + 1`) is not credited: telling 30 µL from 15 µL is not shown by any source.
   - Every other well is flagged with `fa_per_well`.
3. **Routes.** A flag becomes a `well` observation from channel `fill` that does not match the plate map.
   - **Route A (ALERT):** `ALERT wrong_well` under a new `ai.policy.fill_alerts`. A design may set it true only if a measured `fa_per_well` is at or below its tier's WL-1 ceiling (0.0030 / 0.0013). Every value in the analogue bracket (0.004-0.014) is above both, so Route A stays off until WWC-B2. Today's `well_alerts` flag stays with the tip channel.
   - **Route B (targeted ASK):** "Well C5 looks empty, please check", credited `p_notice` 0.8. This is White's specific case [9]. Its precision at planning values is about 0.02-0.09 (below), so it is not a credible fallback either until WWC-B2.
4. **Scorer well match (required).** `score_run` in `assistant/sim/run.py` credits an injection to any compatible ALERT, or noticed ASK, about the same step, whatever the well. At `fa_per_well` 0.014, P(at least one false flag among 95 correct wells) = 1 − 0.986^95 = 0.738. Without a fix, a simulator built to this spec would report `wrong_well_mm` recall v·(h + (1 − h)·0.738): 0.59-0.95, planning 0.76 instead of 0.51, and recall would rise with `fa_per_well`. The scorer must credit a fill flag only when its evidence well is the well that missed its dispense (index `bad` in `trace.py`); flags on any other well count as false alarms, also in error runs. This is a scorer rule change and needs its own Rule-changes entry. The same gap exists today for the tip channel's ALERTs (inactive while `well_alerts` is false).
5. **Mapping M2 (default until WWC-B2):** the channel emits only flags; unflagged wells are not wells evidence, so the seal-gate ASK "I could not confirm every well in add_template" stays. **M1:** unflagged wells add to `wells_ok`, so the engine's `well_evidence_frac` 0.9 rule (`assistant/engine.py`) suppresses that ASK. M1 may be used only once measured `hit_per_well_tpl_dyed` ≥ today's `wrong_well_tpl` recall (0.762 LoFi, 0.770 HiFi); below that it lowers `wrong_well_tpl` recall (v·h + (1 − v)·r0 < r0). Under either mapping the assistant says at most "no empty well seen in the snapshot", never that the plate is verified (CYCLE.md rule 5).
6. **Procedure.** The procedure must declare the dye on both wells steps. That is a world value under rule 3, so it needs a source or `ASSUMED`. The two-dye scheme also needs every template (or its dilution plate) pre-mixed with a yellow buffer, a new WL-1 step with its own error modes, logged under rule 3. A step without dye uses `hit_per_well_undyed`. NTC wells that get undyed water are blind to the colour check (their share of a plate is set by the plate map, `ASSUMED`).

**Expected recall.** v = `view_ok`, h = hit rate. b0 / r0 are today's `wrong_well_tpl` before-commit / recall (LoFi 0.388 / 0.762, HiFi 0.400 / 0.770, `eval/sim_<tier>.json`); q = trigger on time (LoFi 0.509, HiFi 0.519). The `wrong_well_mm` snapshot lands ≥ 300 s before the seal, so its recall = before = v·h (Route A) or v·h·0.8 (Route B). The `add_template` snapshot and the seal-gate ASK share the trigger, so M2 before = q·(1 − (1 − v·h)(1 − r0)) and M1 before = q·(v·h + (1 − v)·r0). Both tiers give the same v·h. The engine must also see the move into the next step at all (today about 0.95 of runs, r0 / p_notice); that factor is not applied.

| Case | v | h | `wrong_well_mm` A / B | `wrong_well_tpl` M2 recall LoFi / HiFi | M2 before LoFi / HiFi | M1 recall LoFi / HiFi | M1 before LoFi / HiFi |
|---|---|---|---|---|---|---|---|
| unprompted | 0 | — | 0 / 0 | 0.762 / 0.770 (today) | 0.388 / 0.400 | — | — |
| low (Wilson lower bound) | 0.74 | 0.23 | 0.170 / 0.136 | 0.803 / 0.809 | 0.409 / 0.420 | 0.368 / 0.370 | 0.188 / 0.192 |
| low (point estimate) | 0.74 | 0.6 | 0.444 / 0.355 | 0.868 / 0.872 | 0.442 / 0.453 | 0.642 / 0.644 | 0.327 / 0.335 |
| planning | 0.85 | 0.6 | 0.510 / 0.408 | 0.883 / 0.887 | 0.450 / 0.461 | 0.624 / 0.626 | 0.318 / 0.325 |
| high | 0.95 | 0.986 | 0.937 / 0.749 | 0.985 / 0.985 | 0.502 / 0.512 | 0.975 / 0.975 | 0.496 / 0.507 |
| no dye (max) | 0.95 | 0.2 | 0.19 / 0.15 | — | — | — | — |

None of these is a floor. The low rows multiply analogue values; unprompted, recall is 0.

**Effect on the scored rows** (severity-weighted over 48 modes, total weight 123; `wrong_well_mm` has severity 2, `wrong_well_tpl` severity 3), if Route A were allowed:

- R-AI-4 (recall): +(2·mm + 3·Δtpl)/123. M2: LoFi +0.004 to +0.021 (planning +0.011), HiFi +0.004 to +0.020 (planning +0.011). M1: LoFi −0.007 to +0.020 (planning +0.005), HiFi −0.007 to +0.020.
- R-AI-5 (before commit), trigger-timed: M2 +0.003 to +0.018 in both tiers (planning +0.010); M1 LoFi −0.002 to +0.018 (planning +0.007), HiFi −0.002 to +0.018. If the `add_template` snapshot were always on time (truth-timed, an upper bound), M2 would give +0.005 to +0.029 and M1 about 0 to +0.029.
- R-AI-8 (protected) moves by the same amount as R-AI-5: wrong_well is not in `PREVENTABLE` (`assistant/sim/run.py`), so p_prevented is 0 and protected = before.
- Route B, `wrong_well_mm` only: R-AI-4 = R-AI-5 = R-AI-8 = +0.002 to +0.012 at `p_notice` 0.8. Route B's effect on `wrong_well_tpl` depends on whether its ASK shares the "wells" notice draw with the seal-gate ASK (`score_run` draws one notice per check of the step).
- Route B precision at planning values: true flags per WL-1 run (0.05 + 0.05, `wl1_qpcr.yaml` errors[].rate, `ASSUMED`) × 0.51 = 0.051 against 2.29 false, so 0.022; 0.086 with the 0.37 per-run rate of `data/error-base-rates.yaml#rate-wl1-wrong_well_mm`. Under `sensitivity.ask_probability_matching` (critique #5; LoFi ASK compliance 0.0208 today) Route B's `wrong_well_mm` recall would be about v·h × precision = 0.01-0.04. The cycle-4 run must report Route B under that sensitivity.
- R-AI-6 (FA/h), Route A at planning values:
  - false flags per WL-1 run = 2 × 0.85 × 96 × 0.014 = 2.29;
  - pooled FA/h rises by 2.29 × 300 / 927 = +0.74: LoFi 0.91 → 1.65, HiFi 0.60 → 1.34;
  - inside WL-1 it would be 0.34 + 2.29 / 0.327 ≈ 7.3/h (LoFi; HiFi about 7.3 too), so the pooled LoFi value meets 2.0 only by dilution;
  - at `fa_per_well` 0.004: +0.21/h pooled.
  So a design may use Route A only once WWC-B2 shows f ≤ 0.0030 (LoFi) or ≤ 0.0013 (HiFi).
- R-AI-7 (asks/h): Route B flags become asks, about +0.74/h pooled and about +7/h inside WL-1 at planning values (12.05 → about 19.0 under M2). The prompts add nothing if issued as CUEs; as ASKs they would add 2 × 300 / 927 = 0.65/h pooled (6.1/h inside WL-1). M1 also removes up to one whole-plate ASK per usable snapshot (about −0.27/h pooled).
- P9(d): c*(s = 0.5) = a/(1 − a) on the protected basis, so a mode leaves the P9(d) list only once a ≥ 0.231. At the AEGIS point estimate (0.444) c* is 0.80 (Route A) or 0.55 (Route B). At the AEGIS Wilson lower bound (h 0.23, v 0.74, a 0.17) c* is 0.21 (Route B 0.16), and unprompted it is 0. So `wrong_well_mm` stays on the list until a private sim run with measured WWC-B1/B2 values shows protected ≥ 0.231. `wrong_well_tpl` (today a 0.388, c* 0.63) stays off the list in every M2 case (lowest a 0.409, c* 0.69). Under M1 at the Wilson bound its a falls to 0.188 (c* 0.23 < 0.3), which would put it on the list: another reason M2 is the default.

These are expectations from the formulas above, not simulator runs. No model constant, design or procedure was changed, so no private run was made. A cycle-4 item gets its numbers from the private run that rule 3 requires.

#### F4b. `ai.channels.guide`: a lit-well guide driven by the assistant's plate map

A guide is prevention: credit it as `p_prevented` for the wrong_well mode of a wells step. Today `PREVENTABLE` in `assistant/sim/run.py` excludes wrong_well. The credit moves only R-AI-8 (protected); recall and before-commit do not move.

| Parameter | v | src |
|---|---|---|
| `prevention`, tablet or screen under the plate | 0.47 `ASSUMED` | the lower 95% bound of 0.88 (0.468) [1], taken at the bound. `model.yaml` cue_prevention sets 0.3, just below the AR bound 0.345, because Lange pools wrong-well, skip and repeat errors on a first-time protocol and trained staff on routine work may gain less (Funk 2017, cited there). WWC-B4 replaces it |
| `prevention`, world-locked rings (HiFi) | 0.3 `ASSUMED` | `model.yaml` cue_prevention, below the AR lower bound 0.345 [1]. WWC-B4 replaces it |

Expected `wrong_well_mm` protected = p + (1 − p)·a:

- 0.47 with the tablet guide alone (a = 0; `ASSUMED`);
- 0.30 with world-locked rings alone (`ASSUMED`);
- 0.74 with the tablet guide plus the fill check at planning values (a = 0.51, `ASSUMED` inputs, Route A, which the gate keeps off until WWC-B2).

Transfer to a uniform master-mix dispense, which needs no plate-map lookup, is unmeasured (WWC-B4).

## Implications

**LoFi (≤ $1k)**

- The fill check needs no new hardware. The IMX708 gives ≥ 39 px per well opening at 500 mm. It needs a dyed master mix (a reagent choice), a "look down at the plate" prompt, plate registration (plate corners to a 96-well template), and a local colour classifier on the Pi on the fast path. A cloud VLM call would miss the 5 s grace at the seal.
- Route A stays gated off at every `fa_per_well` in the analogue bracket (0.004-0.014 is above the WL-1 ceiling 0.0030). The pooled 1.65/h meets 2.0 only by dilution: inside WL-1 it would be about 7.3/h. Measure (WWC-B2) before switching alerts on, and keep M2 (seal-gate ASK kept) until the measured hit rate reaches 0.762.
- A light guide costs more than the LoFi headroom: the worst case is US$970.15 (`cycles/c003/rule-review.md` P1), and Well-Lit is US$550-600. A guide on LoFi therefore depends on the user answering P10: do site-owned bench instruments count?
- Without a dye, the check's ceiling is about 0.19 recall. Do not adopt it without the dye.

**HiFi (≤ $10k)**

- The same fill check works with the rev-2 OAK-FFC IMX378 (5.9 px/mm and ≥ 32 px per opening at 500 mm, about 17% fewer px/mm than LoFi). The planned AprilTag plate frame (FM-18) gives the plate registration. The Picus 2 LH-747041 the design already carries could supply the step-end trigger for the snapshot (commanded mode, `UNVERIFIED`, FM-12).
- HiFi's tighter FA target (1.0/h) means Route A needs a measured `fa_per_well` ≤ 0.0013 (WL-1's own FA/h, the gate). Until WWC-B2 shows that, neither route is credible: Route B's ASK precision is about 0.02-0.09.
- A world-locked well ring can be credited only as prevention (0.3 planning, `ASSUMED`), and only after the 0.64° registration holds. Tip tracking stays advisory until a per-event sigma of ≤ 1.6 mm is measured (FM-18).

## Open questions

Each line names the measurement or host that would answer it.

1. **WWC-B1 `view_ok`.** In ≥ 20 operators × WL-1 runs with the LoFi and HiFi rev-2 head mounts, what share of end-of-step snapshots shows all 96 wells unoccluded at an angle that shows the contents? Test unprompted and with a "look down at the plate" prompt; log camera height and head pitch. Report a Wilson 95% CI.
2. **WWC-B2 per-well hit and false-flag rates.**
   - Plates: Bio-Rad HSP9601 (clear wells) and an opaque white PCR plate, 15 µL blue mix ± 5 µL yellow template buffer. Seed empty, blue-only and doubled wells at known positions.
   - Conditions: head camera (LoFi IMX708, HiFi IMX378) at 300 / 400 / 500 mm, 0-60° from vertical, 500 and 1,000 lx. Score against the plate map.
   - Sample size: zero false flags in ≥ 2,400 correct wells (about 25 plates) shows f ≤ 0.00125 at 95%, below HiFi's ceiling. About 300 seeded wells give h to about ± 0.05.
   - Run an undyed arm and a blue-vs-green (template) arm too.
3. **WWC-B3 dye compatibility.** Run the WL-1 GAPDH probe assay with and without the dye on the program's qPCR instrument and report the Ct shift. The vendor claims (QuantiNova, PowerTrack, Precision Blue) are `UNVERIFIED`, because www.qiagen.com, www.thermofisher.com, www.bio-rad.com and biotium.com are refused here. Is there a dyed probe-format mix?
4. **WWC-B4 light guide on routine work.** A/B test with n ≥ 20 operators per arm: a uniform master-mix dispense and a template per plate map, single- and 8-channel, scored on a plate reader as Lange did. Does the 0.81-0.88 reduction hold without a lookup per act?
5. **WWC-B5 multichannel offsets, rotation and interruptions.** Run 8-channel 12-column dispenses with dyed mix, with and without a scripted 3-5 s interruption, scored by plate photo. No published rate exists for column or row offsets or 180° rotation.
6. **WWC-B6 fill geometry.** Measure the liquid height of 15 and 20 µL in an HSP9601 well (depth gauge or section drawing), then recompute the line-of-sight cone.
7. **Lange per-class split.** How many of Lange's 16/3/2 errors were wrong-well rather than skip or repeat? Ask the author, or get the per-participant Excel sheets. This would replace the pooled 0.0048.
8. **Well-Lit preprint full text** (measured error rate, 2 h baseline): needs www.biorxiv.org allowed. **M.A.P.L.E. JoVE full text** (a red-team search extract reports 0% plate errors with the guide vs 6% for one novice with a work list, `UNVERIFIED`): needs www.jove.com allowed.
9. **Commercial claims.** Gilson TRACKMAN / PipettePilot (www.gilson.com), PlatR's "0% pipetting errors" (biosistemika.com), Labrat d'Or Well-Watcher (which senses the tip-entered well; www.the-scientist.com) and a dyed-mix price (www.bio-rad.com) are all on refused hosts and stay `UNVERIFIED`.
10. **Pilot protocol interaction.** `research/pilot-protocol.md` allows at most one marker dye per master mix, and its truth readout uses dyes. A blue tracking dye in the mix (and a yellow template buffer) would need that owner to re-check the readout.
11. **Simulator p_notice for unspecific ASKs.** The whole-plate seal-gate ASK names no well, yet it is credited at `p_notice` 0.8, a value mapped from White's *specific* checklist items; unspecific items were found 0-60% [9] (patient ID 3/20 on the old checklist; order-label mismatch 9/20 and 12/20; clinical decision 0/30). This inflates today's `wrong_well_tpl` recall (0.762). A `model.yaml` analyst item should decide whether p_notice depends on whether the ASK names its target.
12. **Trigger timing.** What share of `add_template` ends does the engine see within 5 s, by voice, step recognition, or (HiFi) a connected-pipette completed-action report? Today's proxy is 0.51 / 0.52 (b0 / r0); the cycle-4 private run measures it in the simulator.

## Sources

1. Lange, S. (2023). Evaluating the Effect of AR Assistance on Task Performance in Manual Liquid Handling Scenarios (master's thesis, Univ. Würzburg). https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (pages 30, 47, 63, 71, 79, 91)
2. Broman, K. W. et al. (2015). Identification and correction of sample mix-ups in expression genetic data: a case study. G3 5(10). https://arxiv.org/pdf/1402.2633v3 (PDF p.25-27)
3. Altmann, E. M., Trafton, J. G., Hambrick, D. Z. (2014). Momentary interruptions can derail the train of thought. J Exp Psychol Gen 143(1):215-226. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=23294345
4. Eppendorf Lab Academy, "Pipetting small volumes: how to tame the 384-well beast". https://www.eppendorf.com/us-en/lab-academy/life-science/cell-biology/pipetting-small-volumes-how-to-tame-the-384-well-beast
5. Qiu, J. J. et al. (2026). A Passive AI System for Verifying Physical State on Automated Liquid Handlers (arXiv 2610.02668). https://arxiv.org/pdf/2610.02668 (p.1, DeckCheck limits; 97.73% labware classification)
6. AEGIS (2026). https://arxiv.org/pdf/2607.15620 (p.4 setup; p.7 offline F1 and 6 false positives on 10 normal wells; p.8 drift; p.9 Table 2, Wilson intervals, false pause, latency, cost)
7. Berg, B. et al. (2015). Cellphone-based hand-held microplate reader for point-of-care testing of ELISA. ACS Nano 9(8):7857-66. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=26159546
8. Opentrons labware definition, Bio-Rad 96-well 200 µL PCR plate (HSP9601, "white-clear"). https://raw.githubusercontent.com/Opentrons/opentrons/edge/shared-data/labware/definitions/2/biorad_96_wellplate_200ul_pcr/1.json
9. White, R. E. et al. (2010). Simulated chemotherapy double checks. Qual Saf Health Care. https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/
10. Westbrook, J. I. et al. (2026). Is independent double-checking superior to single-checking in medication administration error detection? BMJ Qual Saf. https://api.crossref.org/works/10.1136/bmjqs-2025-019743
11. NUREG/CR-1278 (THERP), Chapter 20 HEPs, via `data/error-base-rates.yaml#nureg-cr-1278-ch20-heps`. https://www.osti.gov/servlets/purl/5752058
12. Gómez-Sjöberg, R., Cabrera, Cote (2021). Well-Lit: a programmable and customizable assistant for manual multi-well plate pipetting (bioRxiv). https://api.crossref.org/works/10.1101/2021.12.17.473010; manual baseline via `data/wetlab-domain.yaml#czbiohub-welllit` (`UNVERIFIED`)
13. RoboCulture (2025). https://arxiv.org/pdf/2505.14941 (Table II, p.6)
14. Sartorius Picus 2 product page. https://www.sartorius.com/en/products/pipetting/electronic-pipettes/picus-2; 2024 US list price via `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041` (Sartorius promo PDF https://www.sartorius.com/resource/blob/1589348/d7848328d6d1f3f0c1771428db9ac770/link-promo-pipette-upgrade-data.pdf)
15. Snyder, S. R. et al. (2012). Effectiveness of barcoding for reducing patient specimen and laboratory testing identification errors. Clin Biochem 45(13-14):988-98. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=22750145
16. ProBio (2023). https://arxiv.org/pdf/2311.00556 (Table 3, p.7: transparent-solution status, CLS 57.22% best vision-only, 62.43% protocol-guided)
17. Baillargeon, P., Spicer, T. P., Scampavia, L. (2019). Applications for Open Source Microplate-Compatible Illumination Panels (M.A.P.L.E.). J Vis Exp (152). https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=31633701
18. Baillargeon, P. et al. (2019). Design of Microplate-Compatible Illumination Panels for a Semiautomated Benchtop Pipetting System. SLAS Technol 24(4):399-407. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=30698997
19. Search extracts only (`UNVERIFIED`; hosts refused): Bio-Rad Precision Blue 1725555 (www.bio-rad.com); QuantiNova (www.qiagen.com); PowerTrack (www.thermofisher.com); Forget-Me-Not (biotium.com); Gilson TRACKMAN prices (gilson.com, weberscientific.com, geneseesci.com).
