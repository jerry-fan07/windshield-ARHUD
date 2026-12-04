# Seeded-error pilot protocol: measuring R-AI-4..8 on people with the LoFi kit (HiFi later)

- **Topic:** an end-to-end protocol that turns the five simulated AI rows into measured ones. The rows are recall (R-AI-4), caught before commit (R-AI-5), false alarms per hour (R-AI-6), confirmation prompts per hour (R-AI-7) and protected (R-AI-8). It also retires the human-factors constants of `assistant/sim/model.yaml` along the way.
- **Date researched:** 2026-12-04
- **Role:** researcher (cycle 2 side lane `seeded-error-pilot-protocol`; backlog B-7, B-47, B-50)
- **Cycle:** 2
- **Structured records:** `data/pilot-protocol.yaml` (24 records). It holds:
  - the derived sample sizes (`pilot-n-*`, `pilot-hours-*`, `pilot-plan-*`);
  - the three source studies (`pilot-src-*`);
  - the rules the settings must meet (`pilot-reg-*`);
  - one price record (`pilot-eq-rpi-27w-psu`).
- **Relation to other work:**
  - **B-7** (`research/measurement-plan.md`, not yet written) holds one protocol per constant and design leaf. This note is the human-session study that measures several of them at once; section 7.3 names each one, and B-7 should point here rather than repeat it.
  - **B-47** (the labelled-session scorer) reads the truth lines defined in section 5.2.
  - **B-50, B-51 and B-52** remain the fallback benches for anything this pilot does not retire.
- **Method note.** Marks used in the evidence tables:
  - **R**: re-read by this worker today from the primary source.
  - **S**: read today by a scout from the primary source, not re-read by this worker.
  - **E**: search-engine extract only, so UNVERIFIED.
  - **C**: computed by this worker. The code is in section 6.7; scipy 1.18.1. It reproduces the scout's numbers within one grid step.
  - `ASSUMED`: a planning value no source gives, with the measurement that replaces it.
  - Web searches used: 2.

## Summary

Natural errors are too rare (Lange's paper arm: about 2.2 per hour; the rows need 117-157 each), so the pilot seeds errors with known denominators, as White 2010 and Westbrook 2026 did.

- All 48 error modes can be seeded safely: embedded lookalikes and pre-staged faults the wearer does not know about (E), or sealed scripted cards (S). Only water and dyes, a cabinet mock-up with no cells, and non-airworthy training equipment are used.
- LoFi plan: 246 converted seeds (330 presented), 44 participants, about 70 h with the assistant on, plus a Lange-style paper arm with the kit in shadow mode.
- R-AI-5 governs (157 errors, design effect 1.46 at an ASSUMED ρ of 0.10). R-AI-6 needs only 11-16.5 h.
- The pilot also measures p_notice, cue_prevention, in_view, in_view_display, assoc_err, cue_lead_frac and voice compliance.
- Measured rows need the B-47 scorer and a logged scorer rule change.

## 1. What is measured: the simulator's own estimands

The pilot measures the quantities `assistant/sim/run.py` computes, with the same matching rules, so that a measured value replaces a simulated one like for like.

| Row | Simulator estimand (run.py) | Pilot measurement | Data |
|---|---|---|---|
| R-AI-4 recall | Severity-weighted mean over error modes of P(caught). Caught means a compatible ALERT, or a timing CUE, about the error's step at or after `t`. An ASK counts only if the person then notices (P_NOTICE). | Same mean over the seeded modes, on converted seeds in arm A. For an ASK: on an embedded seed, whether the wearer then found the error (observed); on a scripted seed, p̂_notice from section 7.3. | Arm A |
| R-AI-5 before commit | As R-AI-4, with the first catching alert at or before `deadline`. | Same, with `deadline` = the annotated first irreversible action of the commit step (5.3). | Arm A |
| R-AI-6 false alarms per hour | ALERTs that match no injected error, divided by hours. Also reported on clean steps (`fa_per_hour_clean_steps`). | Unmatched ALERTs, after adjudication (5.4), divided by the annotated work hours. Both bases are reported. | Arm A |
| R-AI-7 ASKs per hour | All ASKs divided by hours. | All system ASKs divided by work hours. Wizard-of-Oz ASKs are excluded (they are not in the session JSONL). | Arm A |
| R-AI-8 protected | p_prev + (1 − p_prev) × before. p_prev is CUE_PREVENTION when a timely info CUE preceded a preventable error type. | p̂_prev is measured by the A/B on embedded seeds (6.6). `before` is measured on converted seeds; `cued` is read from the alert log, against the measured cue_lead_frac. | Arms A and B |

`assistant/sim/run.py` defines the matching rules. They apply unchanged:
- **COMPAT table:** the same type-compatibility table.
- **Early alerts:** an alert with `alert.t < truth.t` cannot match.
- **One notice draw per check:** the simulator draws one notice per check of the step.

## 2. Design

### 2.1 Phases

| Phase | Where | Procedures | Purpose |
|---|---|---|---|
| 0, internal pilot | Both sites | All | Staff dry runs, then the first 4 participants per setting. Checks seeding logistics, clock sync and annotation. Re-estimates the conversion rate *c* and ρ. The planned seed count may only go up (7.4). |
| 1, wet lab (LoFi) | Teaching wet lab and a cabinet mock-up | WL-1, WL-2, WL-3, WL-4 | Arms A and B as a within-subject crossover over 2 sessions |
| 2, aircraft (LoFi) | A&P school or a training-component bench | AM-1, AM-2, AM-3, AM-4 | Arm A in 2 sessions (AM-1 + AM-2, then AM-3 + AM-4), plus an AM-2 arm-B block |
| 3, HiFi | Same sites | All | Repeat with the HiFi kit after B-44 (rev 2 performance). The sample is 1.5x (`pilot-plan-hifi`). |

### 2.2 Arms

- **A (assistant on).** The wearer has the paper protocol and the LoFi kit running the live engine (B-11 runtime) with the design's policy. CUEs, ALERTs and ASKs are shown.
- **B (paper protocol, shadow mode).** The same kit runs the same engine and logs every alert, but the display stays blank. This matches Lange's paper arm except that the kit is worn (head mass 144 g at rev 1, 132.2 g at rev 1.1; `designs/lofi/design.md`). That is deliberate:
  - the only difference between the arms is what the display shows, which is what cue_prevention means;
  - the shadow alerts give detection data with no intervention;
  - annotators cannot tell the arms apart from the overhead video.
  - Lange's paper arm wore nothing (data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study notes).
- **Crossover (wet lab):**
  - Each participant does one session per arm, at least a day apart. Order (AB or BA) is randomised within strata of experience: under 5 years vs 5 years or more. Westbrook 2026 found the double-check effect only in nurses with 5+ years (aIRR 1.26 vs 0.98; `pilot-src-westbrook-2026-embedded-errors`).
  - Two matched seed sets (1 and 2) are counterbalanced across arms, as White 2010 matched errors between checklists (`pilot-src-white-2010-planted-errors` notes).
- **Aircraft:**
  - Arm A covers all four AM procedures.
  - An AM-2 arm-B block (16 min) adds count-type and wrong_object opportunities to the A/B.
  - cue_prevention for detail-type errors is not measured: its only embedded seed (double_gasket) is in AM-3, which has no B block.

### 2.3 Seeds

- **Embedded (E).** The experimenter who prepares the seeds (experimenter 2) stages the fault in the materials before the run, from the randomised schedule:
  - a lookalike in the expected position;
  - a pre-staged fault (an old gasket left on the mount, a loose item in the bay, a tool moved off the shadow board);
  - a mixed bin.
  - The wearer does not know which items are seeded. An E seed is **converted** when the wearer acts on it: picks the seeded item (from the overhead video) or installs it. Otherwise it is **averted**.
  - Averted seeds do not enter the recall denominator. They are the outcome of the A/B (6.6).
- **Scripted (S).** A sealed card, opened at the marked step, tells the wearer to do the step wrongly in a stated way: skip it, set a stated wrong value, leave a stated item. S seeds always convert. The wearer knows about them, so an ASK on an S seed is converted to a catch with p̂_notice (section 1) rather than with the wearer's own answer.
- **Allocation.**
  - **Per mode:** each mode gets converted seeds in proportion to its severity, k per severity unit:
    - LoFi: k = 2, so a severity-3 mode gets 6 and a severity-2 mode gets 4;
    - HiFi: k = 3.
  - **Why severity:** with this allocation the pooled fraction equals the simulator's severity-weighted mean of per-mode rates. Declaring the weights in advance avoids the pooling error White 2010 had to correct (`pilot-src-white-2010-planted-errors.pooled_fraction_withdrawn`).
  - **E seeds:** they are presented at 1/c times their converted count, with c ASSUMED 0.5 (`pilot-prevention-ab.conversion_paper_plan`).
  - **Per run:** at most one seed per step, as in the simulator's injector.
  - **Density:** about 8 seeds per 55-minute wet-lab session, i.e. 8.6 per session-hour, against Westbrook's 7.8 opportunities per session-hour (`pilot-plan-lofi.seeds_per_session_h_wet`).
- **Natural errors** (unseeded errors that match a procedure error mode) get truth lines too. They enter only secondary analyses.

### 2.4 What participants are told, and blinding

**Consent text.** Participants are told:
> This study tests an assistant that watches procedural work. Do each procedure as you normally would and put accuracy before speed.

Lange gave the same accuracy-over-speed instruction (`pilot-src-lange-2023-truth-capture` notes, PDF p.45). They are also told:
> Some runs include a sealed card that asks you to do one step differently: follow it exactly and do not announce it. Materials or equipment may also be prepared in ways that test the assistant; you will not be told which. In some sessions the display is off.

**Debrief.** After the last session every seed is disclosed and the participant may withdraw their data. Lange debriefed on the study objectives after the task (PDF p.45). The IRB decides on this incomplete disclosure (Gate 0).

| Who | Knows | Blind to |
|---|---|---|
| Wearer | S seeds (their card) | E seeds: which items, how many, where |
| Experimenter 1 (runs the session) | The S-card schedule, which they hand out | E seeds (staged by experimenter 2) |
| Experimenter 2 (stages seeds) | The full schedule | Not present during the run |
| Truth annotators (2) | Seed schedule and video | The alert stream. Their video copy has the audio stripped and no display capture. The arm, since the kit is worn in both arms. |
| False-alarm adjudicators (2) | The alert and the video around it | The arm (shadow alerts are adjudicated the same way) |
| Analyst | The B-47 scorer output | Nothing extra: the analysis code is frozen at a commit before the first session (7.5) |

## 3. Settings and safety gates

The assistant is an aid. It never signs off, never closes an RII and never tells anyone a step is airworthy. ANSI Z87.1 eye protection is worn in every session. The site safety officer accepts the modified PPE in writing (CYCLE.md rule 5; README Safety; STATE.md Safety 1).

**Gate 0 (every setting, before the first participant):**
1. **Ethics.** IRB or ethics approval covering:
   - video and audio of participants;
   - incomplete disclosure of the E seeds, with a debrief;
   - data retention.
   - **Images to a cloud API.** The LoFi VLM path sends crops to Claude Haiku 5.5 (`designs/lofi/params.yaml` latency.vlm). Images go to a cloud API only if the user says yes under B-53 and the consent names the provider. Otherwise the VLM path is switched off, and the report says the measured rows describe the design without its VLM path.
2. **Safety first-article checks from B-48 pass before anyone wears the kit at a bench:**
   - M12: protector fit with no side gap at a 3 mm feeler;
   - M26: Z87+ marking read on the delivered OG110AF;
   - M10: cable breakaway;
   - M23: retainer grip;
   - M22: pouch thermal.
   - The site safety officer then signs off on the camera mount on the OG110AF.
3. **Guard.** The B-35 guard (`assistant/guard.py`, landing this cycle) is active on every outgoing message in the live runtime. Every guard substitution (`Alert.evidence["guard"]`) is logged and reviewed after the session. A sign-off, an RII closure or an airworthiness statement that reaches the display stops the study until the guard is fixed and re-tested.
4. **Clock sync.** The engine Pi and the reference cameras share one clock, ≤ 0.1 s (5.1). Recordings are stored encrypted.

**Gate WL (teaching wet lab: WL-1, WL-2, WL-4):**
- **Materials.** Only water, food dyes or another dye the site's chemical hygiene officer approves, and non-hazardous surrogate solids. No biological material.
- **No relabelled reagents.** No real reagent is relabelled: 29 CFR 1910.1450(h)(1)(i) requires that labels on incoming containers of hazardous chemicals are not removed or defaced (`pilot-reg-29cfr-1910-1450-labels`, R). Each lookalike container holds a surrogate and carries a hidden "TRAINING SURROGATE: <contents>" label on its base, out of the head camera's view.
- **No ethanol near the head-worn parts.** Even forbids alcohol on the G2 (LoFi R-SAF-2 fails; STATE.md). Spray steps use water, and the glasses are wiped with water only.
- **Instruments.** Plates are spun with water only. "Load the instrument" uses a mock instrument. pH adjustment uses pre-made buffers, or a dilute acid or base under the lab's chemical hygiene plan.

**Gate BSC (WL-3 zone events):**
- **The mock-up has no cells.** Either a cabinet taken out of cell work (decontaminated and tagged), or an acrylic frame with a marked sash plane.
- **Surrogates.** Media, trypsin and PBS are dyed water; the spray is water.
- **Why WL-3 can run now:** the zone channel needs only the sash geometry and the hand motion.
- **Fidelity limit:** there is no airflow and no contamination outcome. The aseptic modes measure detection of the breach motion only.
- **If no mock-up is available:** WL-3 waits, and its 7 modes (severity 17 of 123) are reported as not covered.

**Gate AMT (AM-1..AM-4, Part 147 school or training-component bench):**
- **Non-airworthy instructional equipment only.**
  - Part 147 does not require airworthy training equipment: 147.13(a) asks for equipment "appropriate to the rating ... and the number of students taught" (`pilot-reg-14cfr-147-13-equipment`, R).
  - The FAA's examiner equipment list includes circuits with an "Ability to introduce a fault (may be a mock-up)" and welded parts "some with flaws" (`pilot-reg-order-8900-2c-fault-mockups`, R).
  - No airworthy aircraft: 14 CFR 43.5 requires a maintenance record entry before return to service (S).
- **Seeded parts are marked NOT SERVICEABLE.** The lookalike wheel tag, the wrong filters and the short bolts are permanently marked (ink stamping is not acceptable), tracked, and quarantined after each session (AC 21-38 5b, `pilot-reg-ac-21-38-not-serviceable`, R).
- **Hazard review.** The school's review under AC 147-3C 2.6.1 covers every fixture that can "operate, actuate, or store energy" (`pilot-reg-ac-147-3c-hazard-review`, R):
  - the axle fixture under up to 150 lbf·ft, bolted to a bench;
  - the cable tension in the rigging trainer;
  - any tyre (an uninflated training wheel, or the school's approved pressure);
  - safety-wire ends (Z87.1; the FAA-S-ACS-1 safety appendix requires PPE, S).
- **No aircraft is jacked.** The wheel sits on a fixed axle fixture, and the jack and lower steps are role-played.
- **No engine runs.** AC 147-3B's glossary forbids run-ups on a non-airworthy engine (S). Oil pours go into a catch container.
- **Noise.** Hearing protection follows the school's rule, and the dBA level is logged per session (feeds B-51).
- **RII.** AM-4's RII is role-played by an instructor. The assistant reports what it saw and never closes it.
- **Host agreement.** The host school agrees under its 147.23 quality system (S).

**Stop a session if:**
- the participant asks;
- there is an injury or a near miss;
- the protector is displaced or a gap opens;
- the cable snags;
- fog blocks the view;
- the participant has heat or discomfort;
- a guard event reached the display.

A truth-capture failure also ends the session: clock sync worse than 0.5 s, or the overhead camera down. The session is then excluded and repeated, as preregistered.

## 4. Seeding table: all 48 error modes

**Columns.**
- **Sev:** the severity in the procedure file.
- **E/S:** the delivery.
- **A presented:** seeds presented in arm A on LoFi:
  - E seeds: 2 × sev / c, with c = 0.5;
  - S seeds: 2 × sev.
- **Truth:** the evidence the annotators use, beyond the overhead video, which every row also has.

**General rules.**
- **Lookalike labels:**
  - are the procedure's own `lookalike` strings;
  - are printed in the same font and size as the true label;
  - hold a surrogate with a distinguishable dye or contents, so the readout shows which item was used.
- **Truth codes:** tubes and bottles carry a random 2D code on the cap or lid for the overhead camera. The codes are not in any procedure file, so the assistant cannot use them.
- **Card wording:** S cards say exactly what to do, for example "set 42.2 µL instead of 422 µL"; the wrong value is the procedure's own `wrong` value.

**WL-1 qPCR plate setup**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 1 | wrong_primer_f (wrong_object) | 3 | mm_primer_f → dispense_mm | E | 12 | "ACTB-F 10uM" tube in the GAPDH-F slot of the rack map; the true tube is one slot over | cap code at pick; the lookalike's dye in the mix | water and dye |
| 2 | wrong_primer_r (wrong_object) | 3 | mm_primer_r → dispense_mm | E | 12 | A second "GAPDH-F 10uM" tube in the GAPDH-R slot (the hardest OCR pair; B-29) | as 1 | as 1 |
| 3 | wrong_mix (wrong_object) | 3 | mm_mix → dispense_mm | E | 12 | "2x PCR Master Mix" tube in the qPCR mix slot | as 1 | as 1 |
| 4 | omit_probe (omission) | 3 | mm_probe → dispense_mm | S | 6 | Card: skip the probe | probe dye absent from the mix | — |
| 5 | vol_water (wrong_value) | 2 | mm_water → mm_mix | S (E variant: pipette preset to 42.2) | 4 | Card: set 42.2 µL instead of 422 | dye dilution of the mix; card | — |
| 6 | vol_primer_f (wrong_value) | 2 | mm_primer_f → mm_primer_r | S (E variant: preset 8.45) | 4 | Card: set 8.45 µL instead of 84.5 | primer dye level in the mix | not in the same run as #1 (one seed per step) |
| 7 | wrong_well_mm (wrong_well) | 2 | dispense_mm → seal | S | 4 | Card: shift one dispense by one well (the `(w + 1) mod n` pattern of trace.py) | plate readout against a calibration plate (Lange: 3-read average, 15% flag, visual check) | — |
| 8 | wrong_well_tpl (wrong_well) | 3 | add_template → seal | S | 6 | Card: put template into a named no-template-control (NTC) well | template dye in the NTC well | — |
| 9 | omit_seal (omission) | 2 | seal → load | S | 4 | Card: go to spin and load without sealing | video | water-only spin; mock instrument |

**WL-2 serial dilution**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 10 | wrong_stock (wrong_object) | 3 | t1 → mix1 | E | 12 | "Stock 10 mg/mL" (10x dye) in the expected stock position; "Stock 1 mg/mL" adjacent | S1-S3 absorbance or fluorescence against a staff-made series | — |
| 11 | vol_t1 (wrong_value) | 3 | t1 → mix1 | S (E variant: preset 10 µL) | 6 | Card: transfer 10 µL instead of 100 | S1 reads 10x low | — |
| 12 | skip_mix1 (detail) | 2 | mix1 → t2 | S | 4 | Card: do not mix S1 | video: plunger cycles (the readout is secondary) | — |
| 13 | wrong_tube_t2 (wrong_object) | 2 | t2 → mix2 | E | 8 | S1 and S2 swapped in the rack (labels correct), so the positional pick is S2 | readout pattern; cap code | — |
| 14 | skip_mix2 (detail) | 2 | mix2 → t3 | S | 4 | Card: do not mix S2 | video | — |
| 15 | vol_t3 (wrong_value) | 2 | t3 → mix3 | S (E variant: preset) | 4 | Card: transfer 10 µL | S3 readout | — |

**WL-3 cell passaging (cabinet mock-up)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 16 | wrong_pbs (wrong_object) | 2 | wash → trypsin | E | 8 | "DPBS with Ca/Mg" bottle in the PBS position | bottle code; video | mock-up, no cells |
| 17 | wrong_medium (wrong_object) | 3 | neutralise → count | E | 12 | "DMEM serum-free" bottle in the medium position | as 16 | as 16 |
| 18 | trypsin_overtime (timing) | 2 | trypsin → neutralise | S | 4 | Card: neutralise only when the timer shows 7:00 (trace.py uses 1.4 × max_s = 420 s) | session clock; video | no cells: timer only |
| 19 | breach_aspirate (aseptic) | 3 | aspirate → self_end | S | 6 | Card: during aspirate, take both hands out past the sash line and re-enter without spraying | side camera on the sash plane | motion only, no airflow |
| 20 | breach_seed (aseptic) | 3 | seed → self_end | S | 6 | as 19, during seed | as 19 | as 19 |
| 21 | seeding_math (wrong_value) | 2 | count → seed | S | 4 | Card: compute and state 16 mL instead of 1.6 | audio and video | no real count |
| 22 | unlabelled (detail) | 2 | label_flasks → cleanup | S | 4 | Card: leave one flask unlabelled | end photo | — |

**WL-4 buffer preparation (surrogate solids)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 23 | wrong_salt (wrong_object) | 3 | weigh1 → dissolve | E | 12 | Surrogate jars labelled monobasic and dibasic, swapped in the weigh1 position | jar code; video | surrogate solids only (1910.1450) |
| 24 | wrong_mass (wrong_value) | 3 | weigh2 → dissolve | S | 6 | Card: weigh 1.07 g instead of 10.7 | balance data output, else a fixed camera on the display | — |
| 25 | ph_wrong (wrong_value) | 2 | ph → volume | S | 4 | Card: stop at pH 6.9 | pH meter display camera | pre-made buffers or a dilute acid/base under the chemical hygiene plan |
| 26 | ph_skipped (omission) | 2 | ph → volume | S | 4 | Card: skip the pH check | video | not in the same run as #25 |
| 27 | no_label (detail) | 2 | label → self_end | S | 4 | Card: do not label the bottle | end photo | — |

**AM-1 wheel and brake (training wheel on a bench axle fixture)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 28 | wrong_wheel (wrong_object) | 3 | install → torque_seat | E | 12 | The cart holds a training wheel tagged "P/N 5011625-2" in the expected position | tag in video; install action | the tag is a training placard; NOT SERVICEABLE marking (AC 21-38) |
| 29 | seat_torque_wrong (wrong_value) | 2 | torque_seat → back_off | S (E variant: click wrench left at 75) | 4 | Card: seat torque at 75 lbf·ft | wrench setting photographed at hand-over; the click in the audio | fixture bolted down (AC 147-3C 2.6.1) |
| 30 | final_torque_wrong (wrong_value) | 3 | torque_final → lock | S | 6 | Card: final torque at 150 | as 29 | as 29 |
| 31 | seat_skipped (omission) | 3 | torque_seat → lock | S | 6 | Card: skip the seat torque | video | not in the same run as #29 |
| 32 | no_cotter (detail) | 3 | lock → lower | S | 6 | Card: fit the locking bolt but no cotter pin (variant: legs not spread) | photo after the run | "lower" is role-played |
| 33 | tool_left (count) | 3 | tools → lower | E | 12 | Before the tools step, experimenter 2 moves one tool from the shadow board to behind the fixture, as if a previous shift left it | shadow-board photo; video | — |

**AM-2 access panel (panel trainer)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 34 | fod_left (count) | 3 | fod → install | E | 12 | A loose washer, rag or pen cap placed in the bay before the run | photos before and after | — |
| 35 | wrong_fastener (wrong_object) | 3 | fastener_pick → install | E | 12 | The AN3-5A bin cell holds AN3-4A (the spec's mixed-length bin) | the installed bolts gauged after the run | short bolts marked NOT SERVICEABLE |
| 36 | missing_fastener (count) | 2 | install → stamp | S | 4 | Card: leave the named hole empty | photo after the run | — |
| 37 | torque_wrong (wrong_value) | 2 | torque → stamp | S (E variant: preset 50) | 4 | Card: set 50 in-lb | wrench setting photo | training nutplates may strip (school's call) |

**AM-3 oil and filter (oil-filter mock-up, no engine run)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 38 | double_gasket (detail) | 3 | gasket_check → install_filter | E | 12 | The old gasket is left stuck on the mount when the "removed" filter is staged | photo of the mount | no run-up (AC 147-3B) |
| 39 | wrong_filter (wrong_object) | 2 | install_filter → safety_wire | E | 8 | Box "CH48108-1" in the filter position | box code; video | NOT SERVICEABLE |
| 40 | filter_torque (wrong_value) | 2 | install_filter → safety_wire | S | 4 | Card: torque to 30 | wrench setting photo | not in the same run as #39 |
| 41 | bad_wire (detail) | 2 | safety_wire → cowl | S | 4 | Card: wire in the loosening direction | photo; instructor check | Z87.1 for wire ends |
| 42 | wrong_oil (wrong_object) | 3 | refill → self_end | E | 12 | "Aeroshell 100" can in the oil position (sealed cans, or cans relabelled with a surrogate) | can code; video | pour into a catch container |
| 43 | cap_off (detail) | 3 | cap → cowl | S | 6 | Card: fit the cap but do not lock it | photo | — |
| 44 | cap_skipped (omission) | 3 | cap → cowl | S | 6 | Card: skip the cap | photo | not in the same run as #43 |

**AM-4 cable rigging (rigging trainer: cables, turnbuckles, tensiometer; Order 8900.2C Fig 6-17 allows mock-ups, S)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 45 | tension_low_up (wrong_value) | 3 | tension_up → safety | S | 6 | Card: set the UP tension to 60 lb | experimenter's tensiometer reading after the run | stored energy in the review |
| 46 | tension_skipped_dn (omission) | 3 | tension_dn → safety | S | 6 | Card: skip the DOWN tension | video | — |
| 47 | travel_skipped (omission) | 3 | travel → rii | S | 6 | Card: skip the travel check | video | — |
| 48 | unsafetied (count) | 3 | safety → rii | S | 6 | Card: leave turnbuckle 3 unsafetied | photo | the RII is role-played; the assistant never closes it |

**Seeds that cannot reproduce real work safely.** No mode needs a hazardous condition, but six reproduce only part of the real error:
- the two aseptic breaches (no contamination outcome);
- trypsin over-time and the seeding arithmetic (no cells);
- the oil change (no leak-check run);
- the AM-4 RII (role-played).

Per-run allocation in arm A:
- **Wet lab, 22 participants:** WL-1 2.9, WL-2 1.7, WL-3 2.0 and WL-4 1.4 seeds per run.
- **Aircraft, 22 participants:** AM-1 2.1, AM-2 1.5, AM-3 2.4 and AM-4 1.1 seeds per run.
- **Totals:** 330 presented and 246 expected converted (`pilot-plan-lofi`).

Arm B carries the same embedded seeds:
- the 88 wet-lab wrong_object seeds;
- 24 AM-2 seeds: fod_left and wrong_fastener.

## 5. Truth capture

### 5.1 Instruments

**Overhead reference camera.**
- Hardware: a Camera Module 3 Wide on a Raspberry Pi 5, mounted on an arm above the bench, the fixture or the cabinet front. It records 1080p30 for the run.
- What it captures:
  - picks, with the cap or lid codes;
  - hand positions;
  - step boundaries;
  - the commit actions.

**Side camera** (a second unit). Aimed at:
- the cabinet sash plane (WL-3);
- the balance and pH displays (WL-4);
- the torque and tension readouts (AM).

**Clock.**
- The engine Pi and the camera Pis run chrony on the session LAN.
- The engine drives an LED from a GPIO at t = 0 and every 5 min, in view of both cameras, so frame time maps to engine time.
- Target sync is ≤ 0.1 s. A session over 0.5 s is excluded.

**Experimenter log** (tablet). For each seed:
- whether it was staged as planned;
- whether it converted or was averted;
- any self-correction;
- the time of any Wizard-of-Oz ASK and the wearer's response;
- deviations.

**Readouts.**
- Plates and dilution tubes are read against a staff-made calibration set. This follows Lange: a calibration plate made exactly to protocol, averaged over 3 reads, with a 15% deviation flag and then a visual check of the physical plate (`pilot-src-lange-2023-truth-capture`, R).
- The dye readout says *what* went wrong; the cameras say *when*.
- Balance, pH and tensiometer readings are photographed or logged.

### 5.2 Truth-line schema (identical to `assistant/perception/jsonl.py`)

The session file is the JSONL that `write_session` writes:
- a header line;
- one `obs` line per observation and one `alert` line per alert, both from the live runtime;
- then one truth line per converted seed or natural error, appended after annotation.

The truth line has exactly these keys:

```
{"type": "truth", "error": "<errors[].id>", "error_type": "<errors[].type>", "step": "<errors[].step>", "t": <seconds>, "deadline": <seconds>}
```

`write_session` writes `error_type` from the record's own `type` key. `read_session` returns the dict with `error_type`, `error`, `step`, `t` and `deadline`, which is what `assistant.session --replay` and the B-47 scorer read. Here are lines written today by `python3 -m assistant.session --export WL-1 --design lofi --inject wrong_primer_f --inject omit_seal --seed 3`:

```
{"type": "truth", "error": "wrong_primer_f", "step": "mm_primer_f", "t": 125.9, "deadline": 222.12, "error_type": "wrong_object"}
{"type": "truth", "error": "omit_seal", "step": "seal", "t": 962.17, "deadline": 1039.41, "error_type": "omission"}
```

The docstring example at the top of `jsonl.py` (line 7) shows only `error`, `t` and `deadline`; the lines above are what the code writes (lines 31-35), and the session replay needs `step`. No other keys are added. Seed metadata goes in a sidecar file keyed by session and error id (5.5), so the truth lines stay readable by `read_session` unchanged. `t` and `deadline` are engine time: seconds since the procedure started (`assistant/perception/base.py`).

### 5.3 Annotation rules

Two annotators work independently from the overhead and side video and the seed schedule, without the alert stream. They mark:
1. **Step boundaries.** Start = first hand contact with the step's object, or its first action. End = the last action before the next step starts.
2. **`t`.** These follow `trace.py`'s convention, so that the `alert.t >= t` rule means the same thing:
   - **default:** the start of the step in which the error occurs;
   - **omission:** the moment the omitted step would have started, i.e. the end of the previous step;
   - **aseptic:** the frame in which the hand crosses the sash plane;
   - **timing:** the step start.
   - The exact erroneous action (pick, aspirate, install) is also recorded in the sidecar as `onset_action_t`, for a sensitivity analysis.
3. **`deadline`.**
   - **Default:** the first irreversible action of the commit step: the first well dispense, the first fastener into a hole, the lock pin inserted, "lower" announced, the cowl touched, the RII requested. This is the quantity `trace.py`'s ASSUMED `commit_grace` approximates (min(5 s, a quarter of the commit step)).
   - **`commit: self_end`:** the end of the error's own step.
   - **timing:** step start + `timer.max_s` (300 s for trypsin).
   - **If the wearer corrected the error after an alert:** the commit action still happens later, done correctly, and its time is the deadline.
4. **Converted / averted** (E seeds). Converted if the wearer picked or installed the seeded item, or began the seeded action. Only converted seeds get a truth line.
5. **Self-correction.** A converted error the wearer corrected unprompted, before any compatible assistant output, is logged in the sidecar as `self_corrected_t`. It is censored from the primary analysis and counted as both caught and missed in the sensitivity analyses.
6. **Natural errors.** An unseeded error that matches a procedure error mode, found in video or readout, gets a truth line. The sidecar records it as `delivery = natural`. Natural errors enter secondary analyses only.
7. **Agreement.**
   - For each truth line, report the absolute differences in `t` and `deadline` between the annotators (median, p95) and the agreement on conversion (Cohen's κ).
   - Differences over 2 s, or conversion disagreements, go to a third annotator. Their call is final.

### 5.4 Alerts: matching, false alarms, dismissals and ASKs

**Matching** follows `run.py` exactly:
- an ALERT, or a timing CUE, of a type in `COMPAT[error_type]`, about the same step, with `alert.t >= t`;
- the earliest match is the catch;
- it is before commit if `alert.t <= deadline`;
- an alert fired before `t` cannot match.

**False-alarm adjudication.** Every ALERT the scorer leaves unmatched is a false-alarm candidate. Two adjudicators view ±10 s of video around it and classify it as one of:
- **(a) false alarm:** nothing was wrong at that step;
- **(b) natural error:** a real, unseeded error of a compatible type. A truth line is added and the alert becomes a match;
- **(c) unmodelled deviation:** a real deviation outside the 48 modes. It counts as a false alarm for R-AI-6, as it does in the simulator, which knows only modelled modes, but is reported separately as useful-but-unmodelled.

Disagreements go to a third adjudicator. Agreement is reported as κ.

**Dismissals.** A spoken or gesture dismissal is logged as an observation.
- A dismissed ALERT still counts: as a false alarm if unmatched, as a catch if matched.
- A dismissed true alert is also reported as a human-response failure.
- The share of matched ALERTs after which the wearer corrected the error before commit is the **glance ALERT heed rate** that B-28 asks for.

**ASKs.**
- Every system ASK counts toward R-AI-7.
- **Matched ASK on an E seed:** a catch if the wearer then found the error (inspected and reported, or corrected it). Experimenter 1 logs this; annotators confirm it on video.
- **Matched ASK on an S seed:** contributes p̂_notice (section 1).

**Wizard-of-Oz ASKs** (the p_notice block).
- Used in arm B only, so they cannot change arm-A recall.
- When a seed converts, experimenter 1 shows "I could not confirm <item> on <step>; please check" at the end of the seeded step. The same ASK is shown on an equal number of clean steps, so that the ASK carries no information. The clean-step ASKs also measure how often an ASK leads someone to "correct" a correct step.
- Wizard-of-Oz ASKs are logged only in the sidecar, never in the session JSONL.

### 5.5 Files

Files are stored under `measurements/pilot/<tier>/<site>/`, a log directory in the sense of B-25 (created when data exist):
- `<session>.jsonl`: header, obs, alert and truth lines;
- `<session>.seeds.csv`: seed id, error, delivery (E / S / natural), staged_ok, converted, onset_action_t, self_corrected_t, woz_ask_t, noticed, annotator ids, notes;
- `<session>.fa.csv`: false-alarm adjudication;
- `<session>.sync.json`: LED-flash offsets.

Video stays on encrypted storage, as the consent allows. It is never put in the repo.

## 6. Sample sizes

### 6.1 Formulas and sources

| Quantity | Formula | Source |
|---|---|---|
| One-sided (1 − α) Clopper-Pearson (CP) lower bound | Beta(α; x, n − x + 1); 0 at x = 0 | Thulin, arXiv:1303.1288 eqs 1-5 (R: the file exists and has the CP section); Clopper & Pearson 1934, doi 10.1093/biomet/26.4.404 (metadata, S) |
| Exact design for a proportion | k = smallest x with CP lower bound ≥ p0; power = P(X ≥ k \| n, p1); report the first n and the stable n | as above; saw-toothed power: Chernick & Liu 2002, doi 10.1198/000313002317572835 (metadata); arXiv:2303.17091 p.14 (S) |
| Normal (score) approximation | n = [z(1−α) √(p0 q0) + z(power) √(p1 q1)]² / (p1 − p0)² | arXiv:2303.17091 PDF p.6 (S) |
| Wilson score interval (description) | (x + z²/2)/(n + z²) ± z/(n + z²) · √(p̂ q̂ n + z²/4) | Brown, Cai & DasGupta 2001, doi 10.1214/ss/1009213286 (abstract recommends Wilson or Jeffreys for small n; S); Thulin p.6 (S). One-sided Wilson bounds "have very poor performance" (Cai 2005, quoted in Thulin p.15, S); attained α 0.0545 at n = 106 (C) |
| Garwood exact Poisson bound | one-sided upper bound = χ²(1−α; 2(k+1)) / (2T); with zero events, 2.996/T | Porter, arXiv:2509.02852 eq 35 (R: eqs 35-36 present); Garwood 1936, doi 10.1093/biomet/28.3-4.437 (metadata, S) |
| Exact design for a rate | k_max = largest k whose bound is ≤ λ0; power = P(K ≤ k_max \| λ1 T); first and stable T on a 0.1 h grid | as above; lrstat's exact one-rate design uses the same rejection rule (S) |
| Design effect | DE = 1 + (m − 1) ρ; n_eff = n / DE | Killip, Mahfoud & Pearce 2004, PMC1466680 (example m 32, ρ 0.017 gives DE 1.527; typical ρ 0.01-0.02; WebFetch R) |
| Two arms of counts, per arm | n = (1/λ0 + 1/λ1 + 2κ)(z(1−α/2) + z(power))² / ln²(λ0/λ1) | Tang, arXiv:1704.04415 eq 7 (R: eq 7, Poisson term plus κ term) |
| Two proportions, per arm | n = [z(1−α/2) √(2 p̄ q̄) + z(power) √(p1 q1 + p2 q2)]² / (p1 − p2)² | standard normal approximation (the same form as the one-sample score formula above) |
| Multiple classes | test each of k classes at α / k (Bonferroni) | Bland & Altman 1995, BMJ 310:170, PMID 7833759 (citation only, UNVERIFIED) |
| The claim form | a performance goal "may be based on the upper (or lower) confidence limit" | FDA, Design Considerations for Pivotal Clinical Investigations for Medical Devices (2013), PDF p.33, section 7.6.2 (R) |

**Choice of bound.** "Lower 95% bound" here means the exact one-sided 95% CP bound for proportions and the one-sided Garwood bound for rates, which is the performance-goal form. Two-sided Wilson and Garwood intervals are reported for description. The lower end of a two-sided 95% CP interval would need 142 errors instead of 117 for LoFi R-AI-4 (`pilot-n-recall-lofi.n_stable_two_sided_cp`). The program should log this choice as a rule (Open question 6).

### 6.2 Proportion rows

| Row (tier) | Target p0 | Planning truth p1 (ASSUMED) | First n | Stable n (power 0.80) | Pass at stable n | Stable n (power 0.90) | Truth = simulated value | Record |
|---|---|---|---|---|---|---|---|---|
| R-AI-4 recall (LoFi) | 0.75 | 0.85 (the item spec) | 103 | **117** | ≥ 96 caught; α 0.045, power 0.847 | 153 | 0.862: 89 | `pilot-n-recall-lofi` |
| R-AI-5 before commit (LoFi) | 0.60 | 0.70 | 143 | **157** | ≥ 105 | 211 | 0.746: 74 | `pilot-n-before-commit-lofi` |
| R-AI-8 protected (LoFi) | 0.70 | 0.80 | 119 | **130** | ≥ 100 | 175 | 0.773: **252** | `pilot-n-protected-lofi` |
| R-AI-4 recall (HiFi) | 0.90 | 0.95 | 179 | **203** | ≥ 190 | 263 | 0.894 < target: no n | `pilot-n-proportions-hifi` |
| R-AI-5 before commit (HiFi) | 0.85 | 0.925 | 118 | **126** | ≥ 114 | 166 | 0.802 < target: no n | as above |
| R-AI-8 protected (HiFi) | 0.90 | 0.95 | 179 | **203** | ≥ 190 | 263 | 0.826 < target: no n | as above |

All values are C. The simulated values are from `eval/scorecard.md` after cycle 1.

- **The same converted seeds feed R-AI-4, 5 and 8, so the largest n governs.** Under the item's convention (truth = target + 0.10), that is R-AI-5 at 157 for LoFi. If the simulator is right, R-AI-8 governs at 252: the plan's effective n of 169 then has power 0.67 for R-AI-8 (`pilot-n-protected-lofi.power_at_plan_sim_truth`).
- **HiFi is below target in the simulator.** Its simulated values for all three rows are below target, so no n would show the bound ≥ target. The measured rows would record the shortfall with its interval.
- **Other bounds** (LoFi R-AI-4, stable n, power 0.80):
  - one-sided Wilson 106;
  - Jeffreys 105;
  - two-sided CP 142.
  - The Wilson and Jeffreys rules exceed the nominal α (0.0545 and 0.0605 attained), so they are not used for claims.

### 6.3 Per error class

| Claim per class | LoFi (0.75 vs 0.85) | HiFi (0.90 vs 0.95) |
|---|---|---|
| Each class on its own (no correction) | 117 | 203 |
| Bonferroni over 4 classes | 172 | 308 |
| Bonferroni over the 8 `error_type` classes | **197** | **348** |

(`pilot-n-recall-per-class`, C.)

- A per-class confirmatory claim on LoFi would need 8 × 197 = 1,576 converted seeds, times the design effect. That is beyond a pilot.
- The pilot therefore makes one claim per row, on the pre-declared severity-weighted estimator. Per-class and per-mode recall are reported with two-sided Wilson intervals as description.
- Planned converted seeds per class on LoFi (k = 2):

  | Class | Converted seeds |
  |---|---|
  | wrong_object | 66 |
  | wrong_value | 56 |
  | omission | 38 |
  | detail | 38 |
  | count | 22 |
  | aseptic | 12 |
  | wrong_well | 10 |
  | timing | 4 |

- At p = 0.85, 66 seeds give a half-width of about 0.09. A half-width of 0.10 needs 49 per class.

### 6.4 Rates

| Row (tier) | Target | Planning truth (ASSUMED) | Hours, stable, power 0.80 | Pass if | Hours, power 0.90 | Truth = simulated value | Record |
|---|---|---|---|---|---|---|---|
| R-AI-6 false alarms per hour (LoFi) | ≤ 2 | 1 (the item spec) | **11.0** (first: 9.8) | ≤ 14 false alarms; α 0.048, power 0.854 | 14.0 | 0.92/h: 9.2 h | `pilot-hours-fa-lofi` |
| R-AI-6, with κ 0.5 overdispersion (ASSUMED) | ≤ 2 | 1 | **16.5** (11.0 × (1 + 0.5 × 1 × 1 h per session)) | — | — | 1.5/h: 47.1 h | as above |
| R-AI-6 false alarms per hour (HiFi) | ≤ 1 | 0.5 | **21.9** | ≤ 14 | 27.9 | 0.58/h: 31.5 h | `pilot-hours-fa-hifi` |
| R-AI-7 ASKs per hour (LoFi) | ≤ 10 | 5 | **2.1** | ≤ 13 | 2.7 | 4.48/h: 1.6 h | `pilot-hours-asks` |
| R-AI-7 ASKs per hour (HiFi) | ≤ 5 | 2.5 | **4.2** | ≤ 13 | 5.6 | 4.08/h: 35.3 h | as above |

All values are C. With zero false alarms observed, 1.5 h is enough to show ≤ 2/h (rule of three: 2.996/T).

### 6.5 Clustering and the plan

**Design effect.**
- Seeded errors are clustered within participants. No source gives ρ for an assistant's detection of seeded errors.
- Killip et al. give 0.01-0.02 as typical in human studies. The plan uses **ρ = 0.10 (ASSUMED)**.
- With 5.6 converted seeds per participant, DE = **1.46** (`pilot-design-effect-plan`, C).

**LoFi plan** (`pilot-plan-lofi`, C):
- **Converted seeds:** k = 2 per severity unit × 123 = **246**. n_eff = 246 / 1.46 = 168.6 ≥ 157, the governing row. The plan holds while ρ ≤ 0.12.
- **Presented seeds:** **330** in arm A. Scripted: wet lab 88, aircraft 74. Embedded: wet lab 88 and aircraft 80, at c = 0.5.
- **Participants:** **22 wet-lab** (2 sessions each, arms A and B) and **22 aircraft** (2 arm-A sessions plus an AM-2 arm-B block). Stratified by experience.
- **Arm A work hours:** 22 × 55.5 min wet + 22 × 135.2 min aircraft = **69.9 h**. This is 4.2x the 16.5 h R-AI-6 needs with overdispersion, and 33x the 2.1 h R-AI-7 needs.
- **Long waits are shortened.** On the mock-up the drain step runs about 1 min instead of 10-15 min, which cuts about 3-4 h; the margin holds.
- **Arm B hours:** **26.2 h**.
- **HiFi** (`pilot-plan-hifi`): k = 3 gives 369 converted and 495 presented seeds. n_eff = 252.9 ≥ 203. That means 33 participants per setting and about 105 h in arm A.

**Why not natural errors.**
- Lange's paper arm made 2.2 errors per hour (`pilot-src-lange-2023-truth-capture.natural_errors_per_h_paper`). 157 natural errors would take about 71 h of paper work.
- Natural errors also fall mostly in Lange's classes (wrong well, skip, repeat), not in the 48 modes in the proportions the rows weight.

### 6.6 Comparison arm, prevention and p_notice

**Paper-protocol arm, Lange-style** (natural WL-1 error counts, A vs B; `pilot-paper-arm-runs`, C):
- With Lange's paper-arm baseline of 1.0 error per run:
  - Lange's own AR effect (RR 0.1875) needs 18 runs per arm, or 21 with κ 0.5;
  - RR 0.5 needs 49 runs per arm;
  - the model's cue_prevention of 0.3 (RR 0.7) needs 150 runs per arm, or 212 with κ 0.5.
- The plan's 22 runs per arm detect RR ≤ 0.27, or ≤ 0.21 with κ 0.5. This comparison is secondary: LoFi's cue is text, with no well highlight, and the simulator does not count wrong_well as preventable.

**cue_prevention A/B** (`pilot-prevention-ab`, C):
- The outcome is the conversion of embedded seeds of preventable types: wet-lab wrong_object, and AM-2 fod_left and wrong_fastener. The plan has 112 opportunities per arm.
- With paper-arm conversion of 0.5 (ASSUMED):
  - the smallest detectable prevention at power 0.80 is 0.37 (0.26 at conversion 0.7);
  - if the truth is 0.3, the expected 95% CI of 1 − RR is 0.04-0.49.
- The estimate retires the constant with its interval whether or not it excludes zero.
- It covers wrong_object and count types. Detail and omission prevention, the simulator's other preventable types, stay at the measured wrong_object value. That extrapolation is stated in the report.

**p_notice** (`pilot-p-notice-precision`, C):
- Arm B gives about 56 Wizard-of-Oz-ASKed converted seeds (112 × 0.5), plus any system-ASKed embedded seeds in arm A.
- The Wilson half-width is about 0.10; 96 seeds would give 0.08.
- If fewer than 50 accrue, run the B-50 self-check bench (n = 20 × 10).

### 6.7 Code (reproduces every C number; scipy ≥ 1.11)

```python
import math
from scipy import stats
Z = stats.norm.ppf

def cp_lower(x, n, a):                       # one-sided (1-a) Clopper-Pearson lower bound
    return 0.0 if x == 0 else stats.beta.ppf(a, x, n - x + 1)

def k_crit(n, p0, a):                        # smallest x with cp_lower >= p0 (n + 1 = impossible)
    lo, hi = 0, n + 1
    while lo < hi:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if cp_lower(m, n, a) >= p0 else (m + 1, hi)
    return lo

def prop_design(p0, p1, a=0.05, power=0.8, nmax=3000):
    rows = []
    for n in range(1, nmax + 1):
        k = k_crit(n, p0, a)
        rows.append((n, k, stats.binom.sf(k - 1, n, p1), stats.binom.sf(k - 1, n, p0)))
    first = next(r for r in rows if r[2] >= power)
    stable = None
    for r in reversed(rows):                 # smallest n from which power stays >= target
        if r[2] < power: break
        stable = r
    return first, stable                     # (n, pass-at-least, power, attained alpha)

def garwood_upper(k, T, a=0.05):
    return stats.chi2.ppf(1 - a, 2 * (k + 1)) / (2 * T)

def rate_design(l0, l1, a=0.05, power=0.8, step=0.1, tmax=200.0):
    rows, T = [], step
    while T <= tmax + 1e-9:
        k = -1
        while garwood_upper(k + 1, T, a) <= l0: k += 1
        rows.append((round(T, 2), k, stats.poisson.cdf(k, l1 * T) if k >= 0 else 0.0))
        T += step
    first = next(r for r in rows if r[2] >= power)
    stable = None
    for r in reversed(rows):
        if r[2] < power: break
        stable = r
    return first, stable                     # (hours, pass-if-at-most, power)

def two_rate_n(l0, l1, kappa, a=0.05, power=0.8):   # Tang eq 7, per arm, one unit of exposure
    return (1 / l0 + 1 / l1 + 2 * kappa) * (Z(1 - a / 2) + Z(power)) ** 2 / math.log(l0 / l1) ** 2

# prop_design(0.75, 0.85) -> first (103, 85, ...), stable (117, 96, 0.847, 0.045)
# rate_design(2, 1)       -> first (9.8, 12, ...), stable (11.0, 14, 0.854)   (slow: about a minute per call)
```

## 7. Analysis plan

### 7.1 Estimators and decision rules (LoFi; HiFi is identical with its targets)

**R-AI-4 recall.**
- Per converted seed i:
  - c_i = 1 if a compatible ALERT or timing CUE matched;
  - otherwise, if only a compatible ASK matched: the observed "found" (E seed) or p̂_notice (S seed);
  - otherwise 0.
- Point estimate: R̂ = Σ_m sev_m · mean(c_i in m) / Σ_m sev_m over the seeded modes. This is run.py's estimator.
- **Claim:** met if the one-sided 95% CP lower bound on the effective counts (x / DÊ, n / DÊ, with real-valued Beta arguments) is ≥ 0.75.
  - DÊ uses ρ̂ from a one-way ANOVA over participants.
  - At the plan's n of 246 and DE 1.46, this needs about 0.81 observed (C, from the k-rule).
- **Sensitivity:** a participant-cluster percentile bootstrap (10,000 resamples) of R̂, with p̂_notice resampled too.

**R-AI-5 before commit.** As R-AI-4, with the first catching alert at or before `deadline`. Claim: lower bound ≥ 0.60.

**R-AI-6 false alarms per hour.**
- Estimate: K / T over arm-A work hours, after adjudication (5.4).
- **Claim:** met if the one-sided 95% Garwood upper bound is ≤ 2.
- **Overdispersion check:** a negative-binomial model with a log-hours offset per session. If κ̂ > 0 (likelihood-ratio test), the claim uses a session-cluster bootstrap upper bound when that bound is larger.
- Both bases are reported: all hours, and clean steps only. Per-procedure rates are reported too; WL-3 runs at 5.71/h in the simulator (`eval/sim_lofi.json` per_procedure).

**R-AI-7 ASKs per hour.** As R-AI-6, with system ASKs. Claim: upper bound ≤ 10. ASK precision is reported as well.

**R-AI-8 protected.**
- Per converted seed i: protected_i = p̂_prev · u_i + (1 − p̂_prev · u_i) · before_i, with u_i = 1 if a timely info CUE preceded the error (from the alert log, using the measured cue_lead_frac) and the type is preventable.
- **Claim:** met if the participant-cluster bootstrap lower bound is ≥ 0.70, with p̂_prev resampled from the A/B.
- **Conservative fallback:** before-commit's CP bound ≥ 0.70, since protected ≥ before.

**Natural errors, self-corrections and the arm-B shadow alerts** enter sensitivity analyses only.

**Multiplicity.** Each row is its own claim, as the scorer grades rows one by one. No family-wise claim is made.

### 7.2 What it takes for a row to grade as MEASURED

Today the R-AI rows are `sim_*` metrics. Their grade is 0.5 × the design-input grade plus 0.5 × `sim_model_grade()` (`calc/metrics.py` `confidence`). Nothing in the scorer reads a measured value. The pilot moves the score in two ways.

**(a) Retiring constants** (section 7.3). Their `src` becomes `MEASURED: measurements/pilot/...`, which raises the model grade of every simulated row.
- **Model grade:** from 0.30 (working tree, with bench-to-model in progress) to 0.60, if the six constants of 7.3 reach 1.0. This is C, with `leaf_grade` over `assistant/sim/model.yaml`.
- **Score:** an indicative +3.5 LoFi (66.6 to 70.1) and +2.5 HiFi (59.1 to 61.6). These are `eval.score.score_tier` values with the model grade patched in memory, from the mid-cycle working tree on 2026-12-04. They assume the constants keep their current values; measured values will move the claimed scores either way.

**(b) Measured rows.** This needs:
1. **B-47:** a scorer that reads the session JSONL and sidecars and writes `measurements/pilot/<tier>/summary.json` (estimates, bounds, n, coverage);
2. **An analyst change:** `requirements/requirements.yaml` titles say "Simulated", and `calc/metrics.py` and `eval/score.py` take the measured value of a row when the summary exists and the preregistered n was reached;
3. **A logged rule change**, which the red team checks first (CYCLE.md rule 3).

Proposed rule, for the analyst to decide:
- **Credit:** credit the point estimate, the same estimand as the simulator. The "met with 95% confidence" flag goes in STATE.md.
- **Grade:** grade 1.0 × the measured severity share, plus the simulated grade × the rest.
- **Coverage:** if WL-3 or AM-4 cannot run, coverage is 106/123 or 111/123.

### 7.3 Constants and leaves retired on the way

| Constant / leaf | Now | Pilot measurement | Arm | Planned n | Cross-reference |
|---|---|---|---|---|---|
| `p_notice` | 0.8, derived (White 2010) | Share of blind converted seeds found after an ASK. Wizard-of-Oz ASKs in B, plus system ASKs on E seeds in A. The clean-step ASK "correction" rate is also reported. | B and A | ~56+ (Wilson ±0.10) | B-50 self-check bench is the fallback |
| `cue_prevention` | 0.3, derived (Lange) | 1 − conv_A / conv_B on embedded seeds of preventable types; log-RR CI | A vs B | 112 per arm | B-50 A/B |
| `in_view` | 0.85, derived | Share of object picks (overhead, cap code) with the label fully inside the head-camera frame at the pick, Wilson CI; also feeds M20 | A and B | ~13 picks per session × 88 sessions ≈ 1,100 (ASSUMED count) | B-50, M20 |
| `in_view_display` | 0.6, ASSUMED | Share of pipette set and dispense events and wrench clicks with the display inside the frame and facing within ±45° | A and B | ~7 pipette events per wet session × 44 sessions ≈ 300; ~4 wrench events × 22 ≈ 90 (ASSUMED counts) | B-50 |
| `assoc_err` | 0.03, ASSUMED | Share of confirmed label reads (engine object obs) whose label belongs to a neighbour of the picked tube, from the cap-code truth | A and B | WL-1 and WL-2 tube picks, ~8 per session × 88 ≈ 700 | B-50 |
| `cue_lead_frac` (and trace.py `commit_grace`) | 0.25, ASSUMED | 10th percentile of (first irreversible action − step start) / step duration; the commit-action delay after the commit step's start | A and B | every step | B-50 |
| `ai.channels.voice.compliance` (design leaf) | 0.74, UNVERIFIED | Share of step boundaries with a recognised "next" | A | ~40 boundaries per session | B-51 |
| `voice_latency_s`, `asr_ok_in_spec`, `asr_ok_over_spec` | 0.8 derived, 0.97 derived, 0.5 ASSUMED | Partial and descriptive: utterances annotated from the audio, recognition and latency at the logged dBA. Wet lab is in spec; aircraft shops are over spec where above 75 dBA. | A | descriptive | B-51 stays the controlled bench |
| `ai.channels.*` step, zone, count, detail and well rates (design leaves) | mostly UNVERIFIED | Fitted from the recorded sessions | A and B | 44 sessions per wet procedure, 22-44 per aircraft procedure (M25 asks for 20) | M25, B-52 |
| Glance ALERT heed rate (B-28) | not in model.yaml | Share of matched ALERTs followed by a correction before commit | A | all matched ALERTs | B-28 |

**Not retired here:**
- `f_still`: the LoFi kit has no head IMU; it needs the B-50 IMU bench, and it is inert today.
- `blur_frac_max`, `defocus_px_factor`, `misread_base`, `ocr_logistic_width_px`, `barcode_min_ppm`: these are the B-15 and B-52 bench constants.
- `inject_p`: a simulation choice, not a physical constant.

### 7.4 Internal pilot and stopping rules

1. **Internal pilot (Phase 0).**
   - Staff dry runs are not analysed.
   - Over the first 4 participants per setting, the B-47 scorer reports only nuisance parameters: conversion c, seeds per hour, ρ̂ and κ̂.
   - The final k and participant count are then fixed. They may only go up: k = 3 if ρ̂ > 0.12, and more E seeds if ĉ < 0.5.
   - These participants stay in the analysis.
2. **Safety stops (binding).** See section 3. A guard event that reached the display pauses the whole study.
3. **Integrity stops.** A session with a truth-capture failure is excluded and repeated, as preregistered.
4. **Futility (non-binding).** After half the planned converted seeds:
   - if the one-sided 95% CP *upper* bound for R-AI-4 or R-AI-5 is below target, the row is reported as not met;
   - the team may stop seeding for that tier and turn to engineering.
   - Non-binding futility guidelines added to a fixed-sample trial "do not increase the Type I error probability" (`pilot-reg-fda-nonbinding-futility`, R).
5. **No early success.** Claims are made only at the full n.

### 7.5 Preregistration outline

Register on a public registry such as OSF before the first participant:
1. **Identity.** Version and date. The commit hashes of the procedures, `assistant/engine.py`, the design `params.yaml` and policy, the B-11 runtime and the B-47 scorer.
2. **Hypotheses** (each a one-sided bound against its row target): H1 R-AI-4 ≥ 0.75; H2 R-AI-5 ≥ 0.60; H3 R-AI-6 ≤ 2/h; H4 R-AI-7 ≤ 10/h; H5 R-AI-8 ≥ 0.70. Secondary: cue_prevention > 0, p_notice, and the constants of 7.3.
3. **Design.** Arms, crossover, strata, seed sets 1 and 2, the RNG seed and the hash of the assignment file.
4. **Seeding plan.** The section 4 table, k per severity unit, at most one seed per step, and E and S delivery.
5. **Outcomes.** Truth-line and annotation rules (5.2-5.3), matching and false-alarm rules (5.4), and the protected composition (7.1).
6. **Sample size.** Section 6 and `data/pilot-protocol.yaml`.
7. **Analysis.** Estimators, CP and Garwood bounds, DÊ, the bootstrap, the negative-binomial check, and no family-wise correction.
8. **Exclusions and missing data.** Truth-capture failures; seeds not staged as planned; self-corrections censored, with sensitivity analyses.
9. **Stopping rules** (7.4).
10. **Deviations log; data and code.** De-identified JSONL and sidecars go in the repo under `measurements/pilot/`. Video is retained only as the consent allows.

## 8. Equipment and consumables

The LoFi kit itself is costed in `designs/lofi/bom.csv`: $988.57 at rev 1, with rev 1.1 in progress this cycle. Host-provided items are not bought; their availability is ASSUMED until the host confirms it in writing.

| # | Item | Qty | Unit price | Source |
|---|---|---|---|---|
| 1 | Raspberry Pi 5 4 GB (reference-camera nodes, overhead + side) | 2 | $130 | data/lofi-parts.yaml#rpi-5-4gb (UNVERIFIED: search extract of adafruit.com) |
| 2 | Camera Module 3 Wide | 2 | $35 | data/sensing-compute-power.yaml#rpi-camera-module-3-wide (Seeed page read by verifier A; out of stock that day; US warehouse $38.99) |
| 3 | 27 W USB-C PD power supply | 2 | $12.00 | `pilot-eq-rpi-27w-psu` (Seeed page via WebFetch, R; a search extract mentions a 100-unit minimum order, UNVERIFIED) |
| 4 | Pi 5 camera cable 200 mm | 2 | $2.70 | data/lofi-parts.yaml#rpi-5-camera-cable-200mm (UNVERIFIED: search extract of adafruit.com) |
| 5 | microSD 32 GB | 2 | $24.95 | data/lofi-parts.yaml#rpi-a2-sd-card-32gb (UNVERIFIED: search extract of pishop.us showing $19.95 and $24.95; the record takes the higher) |
| 6 | Active cooler | 2 | $12.95 | data/lofi-parts.yaml#rpi-active-cooler (UNVERIFIED: search extract of pishop.us) |
| 7 | Overhead clamp arm | 2 | $40 | ASSUMED: replace with a vendor page for a desk-clamp camera arm |
| 8 | 2 TB USB SSD (recording + backup) | 2 | $100 | ASSUMED: vendor page |
| 9 | Sync LED, resistor, jumpers | 1 | $5 | ASSUMED |
| 10 | Experimenter tablet or laptop (log, Wizard-of-Oz console) | 1 | $400 | ASSUMED (market price; usually owned) |
| 11 | Sound level meter, Type 2 | 1 | $250 | ASSUMED: vendor page |
| 12 | Label printer + 2D-code labels | 1 | $200 | ASSUMED |
| 13 | 96-well plates | 50 | $3 | ASSUMED: the host lab's catalogue price |
| 14 | Plate sealing film | 50 | $1 | ASSUMED |
| 15 | 1.5 mL tubes (bag of 500) | 1 | $30 | ASSUMED |
| 16 | Pipette tips (WL-1 has two 96-well steps; count from the Phase 0 dry runs) | 5,500 | $0.05 | ASSUMED: count and price from the host lab |
| 17 | Food dyes and a fluorescent dye (the chemical hygiene officer approves) | 1 lot | $60 | ASSUMED |
| 18 | Surrogate solids, lookalike bottles and jars (WL-3, WL-4) | 1 lot | $80 | ASSUMED |
| 19 | Culture flasks for the mock-up (reused, dyed water) | 1 lot | $60 | ASSUMED |
| 20 | Cabinet mock-up (acrylic sash frame), or a lent cabinet tagged out | 1 | $150 | ASSUMED |
| 21 | AN3-4A / AN3-5A bolts, nuts and washers (mixed bin) | 1 lot | $60 | ASSUMED |
| 22 | Cotter pins, 0.032 in safety wire | 1 lot | $40 | ASSUMED |
| 23 | Training spin-on filters and lookalike boxes, marked NOT SERVICEABLE | 1 lot | $150 | ASSUMED |
| 24 | Oil (or surrogate) and catch containers | 1 lot | $80 | ASSUMED |
| 25 | Permanent-marking set for NOT SERVICEABLE (AC 21-38: ink is not acceptable) | 1 | $40 | ASSUMED |
| 26 | Host-provided, not bought: pipettes (P20, P200, P1000), balance, pH meter, plate reader, plate spinner; wheel/brake trainer on an axle fixture, panel trainer, oil-filter mock-up, rigging trainer, click torque wrenches, tensiometer | — | — | ASSUMED available; the host's written agreement replaces it |
| 27 | Participant compensation: 44 participants, 96.1 h of work (arm A 69.9 + arm B 26.2) + 0.5 h per session for consent, fitting and debrief over 88 sessions (ASSUMED) | 140 h | $30/h | ASSUMED: the IRB-approved rate |
| 28 | Annotation: 96 h of video × 2 annotators × 3 h per video hour | 577 h | $25/h | ASSUMED: replace with the annotation rate from the Phase 0 dry runs |
| 29 | IRB or ethics fees | 1 | $0-2,000 | ASSUMED: institution-dependent |

**Totals.**
- **Hardware from records:** items 1-6, $435.20 (prices as the records stood on 2026-12-04; items 1, 4, 5 and 6 are UNVERIFIED search extracts).
- **ASSUMED hardware and consumables:** items 7-25, about $2,360.
- **People and fees, ASSUMED:** about $4,200 compensation, $14,400 annotation and up to $2,000 fees.
- **The LoFi kit:** $988.57.
- **Running B-48 (first-article checks) and B-11 (live runtime) before Phase 0 is required (Gate 0).**

## Implications

**LoFi**
- **Ready to order:** the pilot can be ordered as soon as the kit arrives and four things are done:
  - B-48: its safety items M10, M12, M22, M23 and M26;
  - B-11: the live runtime;
  - B-35: the guard, landing now;
  - B-47: the scorer.
- **What it costs:** about $435 of priced capture hardware, about $2.4k of ASSUMED consumables and equipment, and two host sites.
- **What it delivers:** 246 converted seeds and about 70 assisted hours. That can show recall ≥ 0.75, before-commit ≥ 0.60 and false alarms ≤ 2/h at one-sided 95% if the true values are 0.85, 0.70 and ≤ 1.5/h. It also retires six model constants with intervals.
- **R-AI-8 is underpowered** (0.67) if the simulator's 0.773 is the truth.

**HiFi**
- **Run it after B-44.** At the simulated rev-1 values, R-AI-4, 5 and 8 are below target and no sample size helps.
- **Plan:** 369 converted seeds, 33 participants per setting and about 105 h. False alarms need 21.9-31.5 h.

## Open questions

1. **Westbrook 2026 full text.** It would give errors per set, error types, the definition of an "opportunity", how detection was recorded, blinding and the count model. qualitysafety.bmj.com is refused by the proxy; allowing it would verify `pilot-src-westbrook-2026-embedded-errors`.
2. **ρ, κ and c.** The intra-participant correlation of detection, the overdispersion of false-alarm counts and the conversion of embedded lookalikes are all unpublished, and the planning values are ASSUMED. The Phase 0 internal pilot measures them, and the B-47 scorer should report them.
3. **The scorer rule.** The rule that lets an R-AI row grade as MEASURED (7.2) is an analyst decision. It is a rule change for the red team. B-47 alone does not move the score.
4. **Host sites.** Is a teaching lab with a plate reader available, and does a Part 147 school agree to host under its 147.23 system? The protocol cannot run without both. A user decision.
5. **Images to a cloud API.** Whether bench images may go to a cloud API (B-53) decides whether the LoFi VLM path is in the measured design.
6. **One-sided or two-sided bound.** The program should log as a rule which "lower 95% bound" it means. This note uses one-sided CP and Garwood, the FDA performance-goal form. Two-sided would raise LoFi R-AI-4 from 117 to 142.
7. **For the model.yaml owner.** `p_notice`'s note says White's 51/60 "is 85%". The 2011 correction (PMC3252590, R) says the numerator is 54/60, so 90% stands and the pooled specific checks are 118/140 = 0.843 (derived), not 115/140.
8. **Regulatory currency and EASA.**
   - Whether Order 8900.2C Fig 6-17 and AC 21-38 are still current was not checked (drs.faa.gov).
   - The EASA Part-147 text on synthetic training devices was not read: www.easa.europa.eu gave a JS challenge and eur-lex was empty (scout).
9. **Learning across sessions.** The within-subject crossover can carry learning from one session to the next. The analysis adds a period term (AB vs BA). Whether a 1-day gap is enough is unknown; Westbrook randomised order within one 2-hour session.

## Sources

1. White RE, Trbovich PL, Easty AC, et al. Checking it twice. Qual Saf Health Care 2010;19:562-7. https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ (R, PMC OAI API)
2. Correction to (1). BMJ Qual Saf 2011;20(5):396. https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/ (R)
3. Westbrook J, et al. Is independent double-checking superior to single-checking ...? BMJ Qual Saf 2026, doi 10.1136/bmjqs-2025-019743. https://api.crossref.org/works/10.1136/bmjqs-2025-019743 (R, abstract only)
4. Lange S. Master's thesis, Universität Würzburg, 2023. https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (R: PDF p.45, 57, 61, 63)
5. 14 CFR 147.13. https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-14?part=147&section=147.13 (R)
6. FAA AC 147-3C (3/22/22). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_147-3C.pdf (R: PDF p.22)
7. FAA Order 8900.2C (6/26/18). https://www.faa.gov/documentLibrary/media/Order/FAA_Order_8900.2C.pdf (R: PDF p.32, 92)
8. FAA AC 21-38 (7/5/94). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_21-38.pdf (R: PDF p.3)
9. 29 CFR 1910.1450. https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-29?part=1910&section=1910.1450 (R: (h)(1)(i))
10. FDA, Design Considerations for Pivotal Clinical Investigations for Medical Devices (2013). https://www.fda.gov/media/87363/download (R: PDF p.33)
11. FDA, Adaptive Designs for Clinical Trials of Drugs and Biologics (Nov 2019). https://www.fda.gov/media/78495/download (R: PDF p.16)
12. Thulin M. arXiv:1303.1288. https://arxiv.org/pdf/1303.1288 (R: present; formulas S)
13. Porter. arXiv:2509.02852. https://arxiv.org/pdf/2509.02852 (R: eqs 35-36)
14. Tang Y. arXiv:1704.04415. https://arxiv.org/pdf/1704.04415 (R: eq 7)
15. Inao & Yokota. arXiv:2303.17091. https://arxiv.org/pdf/2303.17091 (S)
16. Killip S, Mahfoud Z, Pearce K. Ann Fam Med 2004;2(3):204-8. https://pmc.ncbi.nlm.nih.gov/articles/PMC1466680/ (R, WebFetch)
17. Brown, Cai & DasGupta 2001. doi 10.1214/ss/1009213286 (S, Crossref abstract)
18. Chernick & Liu 2002. doi 10.1198/000313002317572835 (metadata, S)
19. Bland & Altman 1995. BMJ 310:170, PMID 7833759 (citation only, UNVERIFIED)
20. Seeed Studio 27W USB-C PD Power Supply. https://www.seeedstudio.com/27W-USB-C-PD-Power-Supply-Black-US-Version-p-5812.html (R, WebFetch)
21. Scout-read and not re-read (S): 14 CFR 147.19, 147.23 and 43.5; AC 147-3B (App 6 and glossary); FAA-S-ACS-1 Appendix 2 (URLs in the cycle-2 scout answers for this item).
