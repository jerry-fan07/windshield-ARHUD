# Real procedures: two public SOPs as task graphs

The eight procedures in `assistant/procedures/*.yaml` cite only `requirements/use-cases.md`, and two of them say
their values are illustrative (WL-1 "volumes illustrative", AM-1 "torque values illustrative"); every step is in a
single strict order. The two files here are written line by line from public documents, so that:

- we can see whether the task-graph format (`assistant/procedure.py`) and the engine (`assistant/engine.py`) hold a real
  SOP, and where they do not (the gap list below);
- B-10 (LLM authoring of task graphs) has a hand-authored gold reference to score its drafts against;
- B-34 (engine-derived checks) has a sourced basis for the cable-tension check.

`assistant.procedure.load_all()` globs only `procedures/*.yaml`, so these files are **not** in the simulator's set of
8 procedures and change no score. Load them with `assistant.procedure.load(path)`.

| File | Procedure | Source read | Steps | Error modes |
|---|---|---|---|---|
| `cdc_rtpcr_setup.yaml` (`CDC-RTPCR`) | CDC 2019-nCoV rRT-PCR Diagnostic Panel: master mix and plate set-up, TaqPath, Figure 1/2 layout, 10 samples | CDC-006-00019 Rev 08 (2023-03-07) IFU, https://www.fda.gov/media/134922/download, pp.5-20, 26-37 | 25 | 16 |
| `ac43_cable_rigging.yaml` (`AC43-CABLE`) | Control-cable tension, turnbuckles, lock clips and cotter pins | FAA AC 43.13-1B chg 1 ch. 7, https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf; type values from Beech 1900D AMM 27-30-02 (rev. 2003-02-12) as printed in NTSB AAR-04/01 section 1.6.3.3, https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf | 18 | 12 |

All three documents were downloaded and read on 2026-12-04 (HTTP 200).

## How the files are written

- Every check dict (`object`, `value`, `wells`, `count`, `detail`) has a `src`. A `value` also has `tol_src`, and a
  `wrong_src` when it has a `wrong` value. `sense_src` covers the simulated camera geometry (`char_mm`, `dist_mm`,
  `size_mm`, `barcode`). The engine and simulator ignore these keys. Steps with no check dict carry a YAML comment
  that quotes the SOP step.
- An expected value or tolerance either quotes the document (paragraph or page, and a `#page=` link) or says
  `ASSUMED: <what replaces it>`. In the AC file, the tension, travel and turnbuckle count are the AMM's: AC 7-153 gives no
  value ("in accordance with the airframe manufacturer's recommendations"), so their `src` names that paragraph and then
  the AMM value.
- Commit points follow `requirements/use-cases.md` and the SOP. Each is justified in a comment above the error. The step
  named as commit point lists the error's step in `verify`, so the engine asks before the commit (procedure.py: "A commit
  step lists in `verify` the earlier steps whose evidence must exist before it may start"). The one exception is
  `wrong_well_tpl` (gap G10).
- Every `rate` is a bare number, i.e. ASSUMED. Every `dur_s` is ASSUMED. Severity uses an ASSUMED scale: 3 = a silent
  wrong result or a flight-control defect that can stay in place; 2 = a control, the analysis, a later check or the RII
  will likely catch it.

### What is sourced and what is not

| | CDC-RTPCR | AC43-CABLE |
|---|---|---|
| Expected values from the document | all 9 volumes (IFU p.17-19; the N x volumes derived from the IFU's own rule), the plate well counts (Figures 1-2), the primer/probe and control labels (IFU p.6) | tension 66 +/- 8 lb, travel 20 and 14 deg +1/-0, 2 turnbuckles (AMM via NTSB); cotter, thread-exposure and lock-clip criteria (AC 7-127, 7-166, 7-179, 7-184) |
| ASSUMED | every pipetting tolerance (the IFU publishes none); the label text of the lab's own water aliquot | the castle-nut torque row (bolt size not in the excerpt), the witness-hole pass criterion (AC 7-167 gives none), the cable size behind the thread pitch, the injected wrong tension |
| Readings of the document that a reviewer should check | n counted per primer/probe set (n = 12, N = 13); strict order water -> primer/probe -> master mix; the stricter glove rule (p.11 over p.19) | 66 lb applies near the graph's reference temperature only (at 55 F the pre-2003 graph read 61 +/- 8, NTSB p.7 fn 14) |

## What the format and engine cannot express (gap list)

Each row quotes the SOP and names the change it needs. "procedure.py" means a schema field, "engine" means
`assistant/engine.py` logic, "Obs" means a new observation kind in `assistant/events.py`.

| # | Gap | SOP text (paragraph or page) | How the file works around it | Change needed |
|---|---|---|---|---|
| G1 | **Per-sample loops with sample identity** | IFU p.19 template steps 4-7: "Carefully pipette 5.0 µL of the first sample into all the wells labeled for that sample (i.e. Sample "S1" down column #2) ... Repeat steps #4 and #5 for the remaining samples." | one step `tpl_add` with `wells: {n: 30}` stands for ten samples | procedure.py: `repeat: {over: samples, count: n, body: [step ids]}`; engine: per-iteration state; Obs: `sample_id` on `object` and `well` |
| G2 | **Plate map content and control-well placement** | IFU p.18 Figure 1 (row A = N1, B = N2, C = RP) and p.19 Figure 2 (column 1 NTC, 2-11 S1-S10, 12 nCoV PC; footnote a: column 11 may be HSC) | `wells` holds only a count; which mix or sample goes in which well is in the step name | procedure.py: `wells.map: {A1: NTC, A2: S1, ...}` with content per well; engine: alert on content mismatch (template into an NTC well, N2 mix in row A), not just on index |
| G3 | **Quantities computed from the run** | IFU p.17 step 5: "If number of samples (n) including controls equals 1 through 14, then N = n + 1 ... 15 or greater, then N = n + 2"; table "N x 8.5 µL" | N = 13 and 110.5 / 19.5 / 65.0 µL written out by hand for one plate | procedure.py: run parameters (`n`) set at start and `expected: {expr: "N*8.5"}`; engine: evaluate at step start and show the computed value in the pre-cue |
| G4 | **Partial order** | IFU p.17 tables number the reagents 'Step #' 1-3 but never say the order is mandatory; step 7: "Dispense reagents into each respective labeled 1.5 mL microcentrifuge tube" | one strict order (water, N1, N2, RP, master mix) | procedure.py: `after: [step ids]` (a DAG) instead of list order; engine: sequence checks and gates against predecessors, not list index |
| G5 | **Conditional re-measure loops** | AMM q (NTSB p.26): "If the combined tension load is above the maximum range, start the procedures over ... and repeat Steps l through p"; AMM aa (p.27): "If these requirements are not met, repeat this rigging procedure in its entirety"; AC 7-40f NOTE: "change washer or nut and try again" | one pass; a reading out of band is an ALERT and nothing more | procedure.py: `on_fail: {goto: step, max_loops}`; engine: reopen the steps (clear `ok`/`bad`/`asked`) and keep every attempt in the record |
| G6 | **Expected values from a table, a temperature or several readings** | AC 7-153: "take the temperature of the immediate area into consideration ... use the average of two or three temperature readings"; AMM o-p: "Tc = (T up + T down) / 2 ... Compare the combined tension load to cable tension graph"; AC 7-40d: "Add the friction drag torque to the desired torque" | `tension_avg` checks the reported Tc against the fixed 66 +/- 8; `temp` has no check; torque ignores drag | procedure.py: `expected: {table: <file#id>, input: temp_c}` and derived values (`mean` of named readings, `sum` with a measured drag); engine: hold readings by kind and compute; a sourced table file |
| G7 | **Multi-instance checks** | AC 7-179: "Safety all turnbuckles"; 7-184 NOTE: "Repeat the above steps to safety lock the opposite end"; AMM aa: both elevators; IFU p.17: one water/master-mix setting dispensed into three tubes | instances lumped into one step (one value, one detail) or a count (`lock_clips` expected 2); the AMM's compound steps (`rig_mech`, `rig_remaining`) hold many numbered limits with no check at all | procedure.py: `instances: [ANU, AND]` on a step and several value checks per step; Obs: `instance`; engine: `ok`/`bad` per instance and an ASK per missing instance |
| G8 | **Glove, tip and contamination rules** | IFU p.11: "Change gloves between samples and whenever contamination is suspected", "Change aerosol barrier pipette tips between all manual liquid transfers", "Keep reagent and reaction tubes capped or covered as much as possible"; p.19: "Keep other sample wells covered during addition. Change tips after each addition." | comments only; p.11 vs p.19 conflict resolved to the stricter rule in a comment | procedure.py: procedure-level `rules` (between two sample iterations require `tip_eject`; between samples require `glove_change`); Obs: `tip_eject`, `glove_change`, `cover_state`; engine: rule checker across steps |
| G9 | **Work areas and one-way flow** | IFU p.11: "Workflow in the laboratory should proceed in a unidirectional manner. Maintain separate areas for assay setup and handling of nucleic acids"; p.18 step 11 (assay preparation area), step 13, p.19 step 9 (move to the next area) | the moves are plain steps (`move_na`, `move_pc`) | procedure.py: `area:` per step and an allowed area order; Obs: `area_enter`; engine: alert on an action seen in the wrong area or on a backward move (the existing `zone` is one aseptic boundary, a bool) |
| G10 | **Commit points inside a step** | IFU p.19 template step 5: "Securely cap the column to which the sample has been added" (after every sample); step 10: the first of 36 dispenses | the pipette settings are split into their own steps (`mm_set_vol`, `tpl_set_vol`) so their commit is the next step's start; `wrong_well_tpl` keeps `self_end`, which is optimistic, and its before-commit is 0 in the simulation | procedure.py: `commit: {event: cap, per: sample}` or a commit at the first `well` Obs; engine and sim: deadlines from events, not step boundaries |
| G11 | **Standing conditions and timers between steps** | IFU p.11: "Primers, probes (including aliquots), and enzyme master mix must be thawed and maintained on a cold block at all times"; p.14: nCoVPC "hold on ice until adding to plate. Discard any unused portion". The IFU gives no numeric limit | comments only; the per-step `timer` cannot hold "at all times" or a time from one step to another | procedure.py: `hold: {state: cold, from: step, until: step}` and `timer: {from: step_a, to: step_b, max_s}`; Obs: `item_state` (on ice / off ice) |
| G12 | **Prohibited actions and consumable history** | IFU p.18 step 7: "Do not vortex"; AC 7-38: "Do not reuse cotter pins or safety wire"; 7-124g(2): "Never twist the wire ends off with pliers"; 7-184 NOTE: "do not reverse wire locking clips"; IFU p.11: "Always check the expiration date ... Do not substitute or mix reagents from different kit lots" | comments only | procedure.py: `forbid: [action]` per step and `object.new_only`, `object.lot_expiry`; Obs: `action` (vortex, twist-off), `object.lot`/`expiry` fields; engine: alert on a forbidden action, an expired lot or a reused part |
| G13 | **Conditional steps and alternative methods** | IFU p.19 step 8: "If necessary, add 5 µL of Human Specimen Control (HSC)", Figure 2 footnote a "Replace the sample in this column with extracted HSC if necessary", "HSC must be tested at least once per day"; p.19: strips "10-15 seconds" or plates "30 seconds at 500 x g"; AC 7-167 "Some manufacturers ... incorporate a witness hole"; AC 7-179: "either the double or single-wrap method, or ... any appropriately approved special safetying device" | `required: false` on `hsc` and `witness` (the engine uses `required` only for trusted sequence alerts); the lock-clip branch is chosen because the 1900D AMM uses clips; Table 7-8 wire rules live in a comment | procedure.py: `when: <condition>` and `alternatives: [{method, checks}]`; engine: pick the branch from an Obs or a run parameter and check that branch's items (the plate map changes with HSC) |
| G14 | **One-sided limits** | AC 7-166 / 7-179: "not more than three threads ... exposed"; 7-166: "not ... more than four threads" inside on initial installation; AMM aa: "14 deg +1 deg/-0 deg"; AC Table 7-1: maximum allowable tightening torque | thread exposure is a pass/fail `detail` with `max_threads: 3` as a note; the AMM band is held as midpoint +/- half | procedure.py: `value.min` / `value.max` and `count.max`; engine: compare against the bound |
| G15 | **Geometry of a fitted part** | AC 7-127 NOTE: the prong bent over the bolt is "seated firmly against the bolt shank, and does not exceed bolt diameter"; the prong over the nut "does not contact the surface of the washer"; AC 7-123 CAUTION: "not to confuse steel with aluminum wire" | one boolean `detail` per step | procedure.py: `detail.criteria: [..]` with one result each; Obs: `detail` with per-criterion results and the frame for the record |
| G16 | **Direction of motion** | AC 7-149j NOTE: "check for parallel cables twisted around each other, or cables connected in reverse" | not encoded | Obs: `motion` {input direction, surface direction}; procedure.py: `motion: {input: aft, surface: up}`; engine: alert on reversal |
| G17 | **Hold points and the independent inspector's role** | AC 43.13-1B defines no RII (full-text search); Air Midwest's manual: "The rigging of elevator cables is identified in the manual as an RII" (NTSB p.7 fn 16); 14 CFR 121.371(c): "no person may perform a required inspection if [that person] performed the item of work" | a plain final step `inspection` with a gate | procedure.py: `hold: rii` and `role: inspector` on a step; engine: stop cueing past the hold, export the evidence package, and never mark the hold closed (CYCLE.md safety invariant) |
| G18 | **A late gate needs a signal that its own step started** (engine) | AMM aa: "If these requirements are not met, repeat this rigging procedure in its entirety"; Air Midwest's Maintenance Procedures Manual: RIIs are items that "must be inspected before [the aircraft's] return to service" (NTSB p.7 fn 16). The gate at the RII request has to fire even if the mechanic never says "next" | the RII request is placed before `close_up` (ASSUMED order, see the file), so a later step can still open the gate | engine: a hold step's gate opens on a time or session-end trigger as well (all unasked checks are asked, and flagged if the session ends first); procedure.py: `hold: true` makes a step require an explicit start |

## Private simulation

Seed 7, 100 runs per procedure and design, each procedure with its own random stream, using `run_once` and
`score_run` from `assistant.sim.run` read-only (same injection rule and scoring as `simulate`). Nothing was written to
`eval/`. Recall and before-commit are severity-weighted over error modes, as in `simulate`. The WL-1 and AM-4 numbers
come from the same per-procedure streams, so they differ slightly from `eval/sim_*.json`, which shares one stream
across all 8 procedures. Run on 2026-12-04 against the working tree, which already held the in-progress cycle-2 edits
to `engine.py`, `sim/perception.py` and `sim/run.py` (item sim-honesty-2: a gate now opens only on a confirmed signal,
not on a step recognition); rerun after that item lands.

| Design | Procedure | Steps | Modes | Recall | Before commit | FA/h | Asks/h |
|---|---|---|---|---|---|---|---|
| LoFi | CDC-RTPCR (real) | 25 | 16 | 0.914 | 0.708 | 0.28 | 13.84 |
| LoFi | WL-1 (illustrative) | 12 | 9 | 0.769 | 0.662 | 0.37 | 12.64 |
| LoFi | AC43-CABLE (real) | 18 | 12 | 0.710 | 0.457 | 0.31 | 1.82 |
| LoFi | AM-4 (illustrative) | 7 | 4 | 0.617 | 0.580 | 0.17 | 1.21 |
| HiFi | CDC-RTPCR (real) | 25 | 16 | 0.896 | 0.750 | 0.27 | 11.23 |
| HiFi | WL-1 (illustrative) | 12 | 9 | 0.801 | 0.703 | 0.37 | 11.32 |
| HiFi | AC43-CABLE (real) | 18 | 12 | 0.774 | 0.647 | 0.03 | 2.06 |
| HiFi | AM-4 (illustrative) | 7 | 4 | 0.784 | 0.670 | 0.00 | 2.63 |

What the numbers say (model output from ASSUMED constants, not measurements):

- **CDC** gets higher recall than WL-1 because most of its modes are label and pipette-window reads. The plate-well
  modes are the weak point. `wrong_well_tpl` is caught before its commit in 0 runs for both designs, because that
  commit (the column cap) is inside the step (G10) and both designs have `well_alerts` off. WL-1's `wrong_well_tpl`
  scores 0.42 (LoFi) and 0.39 (HiFi) before commit only because its commit is the seal, which comes after the gate.
  `wrong_well_mm` scores 0.21 / 0.27: the gate at `ntc` asks, but only once that step is confirmed.
- **AC43** has the lowest before-commit in the set for LoFi. The skipped-AMM-step modes (`rig_mech_skipped`,
  `rig_remaining_skipped`, `travel_skipped`) are the Air Midwest pattern. In LoFi they are caught before commit in 11-29%
  of the runs where they were injected; in HiFi, 43-65%. An omitted step with no check dict is seen only by the gate
  ASK at `inspection`. That gate opens only on a confirmed signal for `inspection` or a later step. In a diagnostic
  run (300 injections per mode) it had opened by the commit deadline in 34-36% of LoFi runs and 70-76% of HiFi runs.
  LoFi's ASR is rated for 75 dBA, against 85 dBA in the hangar, so its voice "next" is unreliable there (G18). In
  14-22% of runs a spurious step recognition also marks the omitted step as seen, which the gate takes as evidence
  that it was done.
  `no_cotter`: 0.41 (LoFi) vs 0.72 (HiFi). A 1.6 mm pin at 500 mm is about 13 px on both cameras: far below the LoFi detail
  channel's 19 px midpoint and just below HiFi's 14 px, so HiFi also relies on the gate ASK.
- These two files are not in the scored set, so no score changes.

The script that produced the table is not kept in the repo; `assistant/tests/test_real_procedures.py` runs a short
smoke version of the same loop.

## Open questions

- IFU p.17: is n counted per primer/probe set (N = 13 for Figure 2) or across all wells? Is the reagent order mandatory?
  The lab's SOP, or CDC, would settle both.
- AC 7-167 states no witness-hole pass/fail criterion; the turnbuckle maker's data would.
- The 1900D elevator cable size, the pushrod attach bolt and nut, the Figure 203 tension graph and the current AMM
  revision are not in the NTSB excerpt; the current Textron AMM 27-30-02 would replace every ASSUMED in the AC file.
- AC Table 7-8 prints "0.0512" for 5/32 in and larger cable, double wrap, copper/brass, with no footnote 2: 0.051 in
  with a stray marker, or 0.0512 in? Not used here (the example uses lock clips).
- The figure numbers of AC chapter 7 section 9-10 differ between the contents list and the captions (7-166 cites
  "figure 7-25" and "figure 7-23A"); the files cite paragraphs and pages, not figure numbers.
