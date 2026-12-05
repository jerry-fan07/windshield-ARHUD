# Seeded-error pilot protocol: measuring R-AI-4..8 on people with the LoFi kit (HiFi later)

- **Topic:** an end-to-end protocol that turns the five simulated AI rows into measured ones. The rows are recall (R-AI-4), caught before commit (R-AI-5), false alarms per hour (R-AI-6), confirmation prompts per hour (R-AI-7) and protected (R-AI-8). It also retires the human-factors constants of `assistant/sim/model.yaml` along the way.
- **Date researched:** 2026-12-04
- **Role:** researcher (cycle 2 side lane `seeded-error-pilot-protocol`; backlog B-7, B-47, B-50)
- **Cycle:** 2
- **Structured records:** `data/pilot-protocol.yaml` (26 records). It holds:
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
  - Web searches used: 2 (worker); 0 in the fixer pass (2026-12-04), which read primary pages with curl (Sources 22-27).
- **Fixer pass (2026-12-04).** Three red-team lenses reviewed this note. The fixes are listed in `cycles/c002/seeded-error-pilot-protocol.md`; the main ones re-derive the plan for arm-A conversion, move the Wizard-of-Oz ASKs out of arm B, define cue_prevention as the simulator does (conditional on a timely cue), add the cycle-2 simulator values and mark two cancelled FAA documents.

## Summary

Natural errors are too rare (Lange's paper arm: about 2.2 per hour), so the pilot seeds errors with known denominators, as White 2010 and Westbrook 2026 did.

- All 48 error modes can be seeded safely: embedded lookalikes and pre-staged faults (E), or scripted instructions read before the run (S). Only water and dyes, a cell-free cabinet mock-up and non-airworthy training equipment are used.
- LoFi plan: 246 converted seeds (414 presented), 46 participants, about 63 h with the assistant on, a shadow-mode paper arm and a separate Wizard-of-Oz block.
- At the planning values R-AI-5 governs (157 errors). At the cycle-2 simulated values no pilot this size can show R-AI-8 ≥ 0.70 (2,104 needed). R-AI-6 needs 11-16.5 h.
- It also measures p_notice, cue_prevention, in_view, in_view_display, assoc_err, cue_lead_frac and voice compliance.
- Measured rows need the B-47 scorer and a logged scorer rule.

## 1. What is measured: the simulator's own estimands

The pilot measures the quantities `assistant/sim/run.py` computes, with the same matching rules, so that a measured value replaces a simulated one like for like.

| Row | Simulator estimand (run.py) | Pilot measurement | Data |
|---|---|---|---|
| R-AI-4 recall | Severity-weighted mean over error modes of P(caught). Caught means a compatible ALERT, or a timing CUE, about the error's step at or after `t`. An ASK counts only if the person then notices (P_NOTICE). | Same mean over the seeded modes, on converted seeds in arm A. For an ASK: on an embedded seed, whether the wearer then found the error (observed); on a scripted seed, p̂_notice from section 7.3. | Arm A |
| R-AI-5 before commit | As R-AI-4, with the first catching alert at or before `deadline`. | Same, with `deadline` = the annotated first irreversible action of the commit step (5.3). | Arm A |
| R-AI-6 false alarms per hour | ALERTs that match no injected error, divided by hours. Also reported on clean steps (`fa_per_hour_clean_steps`). | Unmatched ALERTs, after adjudication (5.4), divided by the annotated work hours. Both bases are reported. | Arm A |
| R-AI-7 ASKs per hour | All ASKs divided by hours. | All system ASKs divided by work hours. Wizard-of-Oz ASKs are excluded (they are not in the session JSONL). | Arm A |
| R-AI-8 protected | p_prev + (1 − p_prev) × before. p_prev is CUE_PREVENTION when a timely info CUE preceded a preventable error type (run.py line 165). | p̂_prev is the A/B estimate on cued embedded seeds, the same conditional quantity (6.6). `before` is measured on converted seeds; `cued` is read from the alert log, against the measured cue_lead_frac. | Arms A and B |

`assistant/sim/run.py` defines the matching rules. They apply unchanged:
- **COMPAT table:** the same type-compatibility table.
- **Early alerts:** an alert with `alert.t < truth.t` cannot match.
- **One notice draw per check:** the simulator draws one notice per check of the step.

## 2. Design

### 2.1 Phases

| Phase | Where | Procedures | Purpose |
|---|---|---|---|
| 0, internal pilot | Both sites | All | Staff dry runs, then the first 4 participants per setting. Checks seeding logistics, clock sync, recording, the head-frame log and annotation. Re-estimates the conversion rates *c* (paper) and *c*_A (arm A), ρ and κ. The planned seed count may only go up (7.4). |
| 1, wet lab (LoFi) | Teaching wet lab and a cabinet mock-up | WL-1, WL-2, WL-3, WL-4 | Arms A and B as a within-subject crossover over 2 sessions, then the Wizard-of-Oz block (one WL-1 run) |
| 2, aircraft (LoFi) | A&P school or a training-component bench | AM-1, AM-2, AM-3, AM-4 | Arm A in 2 sessions (AM-1 + AM-2, then AM-3 + AM-4), plus an AM-2 arm-B block, then the Wizard-of-Oz block (one AM-2 run) |
| 3, HiFi | Same sites | All | Repeat with the HiFi kit after B-44 (rev 2 performance) and after Gate 0-HiFi (section 3). The sample is 1.5x (`pilot-plan-hifi`). |

### 2.2 Arms

- **A (assistant on).** The wearer has the paper protocol and the LoFi kit running the live engine (B-11 runtime) with the design's policy. CUEs, ALERTs and ASKs are shown.
- **B (paper protocol, shadow mode).** The same kit runs the same engine and logs every alert, but the display stays blank: no CUE, ALERT or ASK of any kind, Wizard-of-Oz prompts included (those run only in the separate block of 5.4). This matches Lange's paper arm except that the kit is worn (head mass 144 g at rev 1, 132.2 g at rev 1.1; `designs/lofi/design.md`). That is deliberate:
  - the only difference between the arms is what the display shows, which is what cue_prevention means;
  - the shadow alerts give detection data with no intervention;
  - annotators cannot tell the arms apart from the overhead video.
  - Lange's paper arm wore nothing (data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study notes).
- **Crossover (wet lab):**
  - Each participant does one session per arm, at least a day apart. Order (AB or BA) is randomised within strata of experience: under 5 years vs 5 years or more. Westbrook 2026 found the double-check effect only in nurses with 5+ years (aIRR 1.26 vs 0.98; `pilot-src-westbrook-2026-embedded-errors`).
  - Two matched seed sets (1 and 2) are counterbalanced across arms, as White 2010 matched errors between checklists (`pilot-src-white-2010-planted-errors` notes).
- **Aircraft:**
  - Arm A covers all four AM procedures.
  - An AM-2 arm-B block (16 min) adds count-type and wrong_object opportunities to the A/B. Its order relative to the arm-A AM-2 run is randomised, and a period term enters the analysis.
  - cue_prevention for detail-type errors is not measured: its only embedded seed (double_gasket) is in AM-3, which has no B block.

### 2.3 Seeds

- **Embedded (E).** The experimenter who prepares the seeds (experimenter 2) stages the fault in the materials before the run, from the randomised schedule:
  - a lookalike in the expected position;
  - a pre-staged fault (an old gasket left on the mount, a loose item in the bay, a tool left off the shadow board);
  - a mixed bin.
  - The wearer does not know which items are seeded. An E seed is **converted** when the wearer acts on it: picks the seeded item (from the overhead video and the tube masses, 5.1) or installs it. Otherwise it is **averted**.
  - Averted seeds do not enter the recall denominator; they are the outcome of the A/B (6.6). The exception is a seed averted after a compatible assistant output (5.4 (d)).
- **Scripted (S).** An instruction card tells the wearer to do one step wrongly in a stated way: skip it, set a stated wrong value, leave a stated item. S seeds always convert. The wearer knows about them, so an ASK on an S seed is converted to a catch with p̂_notice (section 1) rather than with the wearer's own answer.
  - **The card never enters the head camera's view.** The head camera follows the wearer's gaze, so a card read at the bench would be read by the LoFi OCR path or sent to the VLM, and the "catch" would come from the card. Experimenter 1 hands over the run's cards before the procedure run starts, before donning or with the head camera capped. The wearer reads them, puts them face down into an opaque envelope and carries out each at its step from memory (1-3 cards per run).
  - Experimenter 1 logs any exposure. After each session B-47 searches the observation log and the VLM request log for card text; an S seed whose card text appears is excluded and presented again.
  - Fidelity limit: the wearer knows the error in advance, so the run up to the seeded step can differ from natural work.
- **Allocation.**
  - **Per mode:** each mode gets converted seeds in proportion to its severity, k per severity unit:
    - LoFi: k = 2, so a severity-3 mode gets 6 and a severity-2 mode gets 4;
    - HiFi: k = 3.
  - **Why severity:** with the same number of converted seeds per severity unit, every converted seed carries the same weight, so the pooled fraction equals the simulator's severity-weighted mean of per-mode rates. Declaring the weights in advance avoids the pooling error White 2010 had to correct (`pilot-src-white-2010-planted-errors.pooled_fraction_withdrawn`).
  - **E seeds in arm A** are presented at 1/c_A times their converted count. c_A = c × (1 − 0.3) = 0.35 (ASSUMED, `pilot-prevention-ab.conversion_arm_a_plan`): the paper-arm conversion c = 0.5, lowered because the assistant's pre-cues avert some seeds. Rounded up per mode, a severity-3 mode gets 18 presentations and a severity-2 mode 12 (LoFi).
  - **Fixed schedule, then top-up.** The schedule is fixed before the first session (Phase 0 may only raise it). A mode still short of k × sev converted after its scheduled presentations is topped up in later sessions, at most +50%; top-ups are excluded from the A/B (6.6). If realised per-mode counts still depart from k × sev, the bound uses the Kish weighting design effect (7.1).
  - **Per run:** at most one seed per step, as in the simulator's injector. The busiest step sets the run count: WL-2 step t1 carries 18 wrong_stock + 6 vol_t1 = 24 seeds, hence 24 wet-lab participants (`pilot-plan-lofi.participants_wet`).
  - **Density:** about 9.2 seeds per 55-minute arm-A wet-lab session, i.e. 9.9 per session-hour, against Westbrook's 7.8 opportunities per session-hour (`pilot-plan-lofi.seeds_per_session_h_wet`).
- **Natural errors** (unseeded errors that match a procedure error mode) get truth lines too. They enter only secondary analyses.

### 2.4 What participants are told, and blinding

**Consent text.** Participants are told:
> This study tests an assistant that watches procedural work. Do each procedure as you normally would and put accuracy before speed.

Lange gave the same accuracy-over-speed instruction (`pilot-src-lange-2023-truth-capture` notes, PDF p.45). They are also told:
> Some runs include a sealed card that asks you to do one step differently: follow it exactly and do not announce it. Materials or equipment may also be prepared in ways that test the assistant; you will not be told which. In some sessions the display is off.

**Debrief.** After the last session (and its Wizard-of-Oz block) every seed is disclosed and the participant may withdraw their data. Lange debriefed on the study objectives after the task (PDF p.45). The IRB decides on this incomplete disclosure (Gate 0).

**Eligibility.** Besides the setting's own training, participants need adequate near vision at 30-50 cm without spectacles (contact lenses allowed): the kit's G2 A has plano lenses (`designs/lofi/bom.csv` line 1) and the OG110AF protector goes over it.

| Who | Knows | Blind to |
|---|---|---|
| Wearer | S seeds (their cards) | E seeds: which items, how many, where |
| Experimenter 1 (runs the session) | The S-card schedule; hands the cards over before each run | E seeds. Logs S seeds, the wearer's reports and deviations; never judges E conversion (the annotators do) |
| Experimenter 2 (stages seeds) | The full schedule | Not present during the run: stages every E seed before the run starts and quarantines seeded parts after it |
| Experimenter 3 (wizard; Wizard-of-Oz block only) | The block's seed schedule; watches the overhead feed live from another room | Not in the room. Issues the Wizard-of-Oz ASKs from a console (5.4) |
| Truth annotators (2) | Seed schedule and video | The alert stream: their copy carries the capture-node audio with any spoken system output muted (spans from the engine's alert log) and no display capture. The arm, since the kit is worn in both arms. Residual leak: a wearer may react aloud to an alert; the annotation rules (5.3) are action-based to limit this. |
| False-alarm adjudicators (2) | The alert and the video around it | The arm (shadow alerts are adjudicated the same way) |
| Voice annotators | The audio track and the step boundaries | The seeds |
| Analyst | The B-47 scorer output | Nothing extra: the analysis code is frozen at a commit before the first session (7.5) |

## 3. Settings and safety gates

The assistant is an aid. It never signs off, never closes an RII and never tells anyone a step is airworthy. ANSI Z87.1 eye protection is worn in every session. The site safety officer accepts the modified PPE in writing (CYCLE.md rule 5; README Safety; STATE.md Safety 1).

**Gate 0 (every setting, before the first participant):**
1. **Ethics.** IRB or ethics approval covering:
   - video and audio of participants;
   - incomplete disclosure of the E seeds, with a debrief;
   - data retention.
   - **Images to a cloud API.** The LoFi VLM path sends crops to Claude Haiku 5.5 (`designs/lofi/params.yaml` latency.vlm). Images go to a cloud API only if the user says yes under B-53 and the consent names the provider. Otherwise the VLM path is switched off, and the report says the measured rows describe the design without its VLM path.
   - **Hygiene between participants.** Each participant gets their own OG110AF protector. The G2 frame and nose pads are cleaned with a cleaner the vendor permits (not alcohol: Even forbids it, STATE.md) and left to dry. The IRB and the site safety officer approve the method.
2. **Safety first-article checks pass before anyone wears the kit at a bench.** M10, M12, M22 and M26 are in the B-48 row; M23 is not, and comes from `designs/lofi/design.md` section 8:
   - M12: protector fit with no side gap at a 3 mm feeler;
   - M26: Z87+ marking read on the delivered OG110AF;
   - M10: cable breakaway;
   - M23: retention and tether (the retainer on the protector and both G2 tether clips; `safety.retained` is ASSUMED until it passes);
   - M22: pouch thermal.
   - The site safety officer then signs off on the camera mount on the OG110AF.
3. **Guard.** The B-35 guard (`assistant/guard.py`, landing this cycle) is active on every outgoing message in the live runtime. Every guard substitution (`Alert.evidence["guard"]`) is logged and reviewed after the session. A sign-off, an RII closure or an airworthiness statement that reaches the display stops the study until the guard is fixed and re-tested.
4. **Clock sync.** The engine Pi and the reference cameras share one clock, ≤ 0.1 s (5.1). Recordings are stored encrypted.

**Gate 0-HiFi (before Phase 3):**
1. **HiFi first-article checks pass** before anyone wears the HiFi kit at a bench: protector fit over the HiFi optics with no side gap at a 3 mm feeler; the Z87+ marking read on the delivered HiFi protector; cable breakaway; retention; thermal at the head and at the compute pack.
2. **IR.** Rev 1.1 has no head-worn IR illuminator (`designs/hifi/design.md` section 8). If B-44 adds one (for example IR-fiducial well tracking, `backlog.md` B-44), its corneal irradiance is measured within the IEC 62471 Exempt group (100 W/m², `designs/hifi/design.md` section 8) and signed off by the site safety officer.
3. **Guard.** The B-35 guard runs on the HiFi runtime with the same stop rule.
Phase 3 does not start until 1-3 pass.

**Gate WL (teaching wet lab: WL-1, WL-2, WL-4):**
- **Materials.** Only water, food dyes or another dye the site's chemical hygiene officer approves, and non-hazardous surrogate solids. No biological material.
- **No relabelled reagents.** No real reagent is relabelled: 29 CFR 1910.1450(h)(1)(i) requires that labels on incoming containers of hazardous chemicals are not removed or defaced (`pilot-reg-29cfr-1910-1450-labels`, R). Every container on the bench, true and lookalike alike, holds a surrogate and carries the same hidden "TRAINING SURROGATE: <contents>" label on its base, out of the head camera's view, so the label does not mark a seed.
- **No ethanol near the head-worn parts.** Even forbids alcohol on the G2 (LoFi R-SAF-2 fails; STATE.md). Spray steps use water, and the glasses are wiped with water only.
- **Instruments.** Plates are spun with water only. "Load the instrument" uses a mock instrument. pH adjustment uses pre-made buffers, or a dilute acid or base under the lab's chemical hygiene plan.

**Gate BSC (WL-3 zone events):**
- **The mock-up has no cells.** Either a cabinet taken out of cell work (decontaminated and tagged), or an acrylic frame with a marked sash plane.
- **Surrogates.** Media, trypsin and PBS are dyed water; the spray is water.
- **Why WL-3 can run now:** the zone channel needs only the sash geometry and the hand motion.
- **Fidelity limit:** there is no airflow and no contamination outcome. The aseptic modes measure detection of the breach motion only.
- **If no mock-up is available:** WL-3 waits, and its 7 modes (severity 17 of 123) are reported as not covered. Under the 7.2 coverage rule, R-AI-4, 5 and 8 then carry WL-3's simulated per-mode rates, and R-AI-6 and 7 its simulated per-procedure rate for its hours share.

**Gate AMT (AM-1..AM-4, Part 147 school or training-component bench):**
- **Non-airworthy instructional equipment only.**
  - Part 147 does not require airworthy training equipment: 147.13(a) asks for equipment "appropriate to the rating ... and the number of students taught" (`pilot-reg-14cfr-147-13-equipment`, R).
  - The FAA's examiner equipment list in Order 8900.2C included circuits with an "Ability to introduce a fault (may be a mock-up)" (PDF p.92) and welded parts "some with flaws" (PDF p.96). The Order was cancelled on 2025-03-10, so this is historical FAA practice only (`pilot-reg-order-8900-2c-fault-mockups`, R).
  - No airworthy aircraft: 14 CFR 43.5 requires a maintenance record entry before return to service (S).
- **One marking for every training part.** Every training part at the station, correct and seeded alike (wheels and their tags, filters and their boxes, oil cans), carries the same permanent NOT SERVICEABLE marking in the same place; small hardware (bolts, cotter pins) comes from the school's training stock in bins marked the same way. No mark distinguishes a seed, which the wearer and the head camera could otherwise use. Experimenter 2 tracks seeded parts by a hidden serial or by kit and quarantines them after each session. Basis: AC 21-38 5b, which says these methods "should be used" for unsalvageable parts released for training; the AC is listed as cancelled, so it is good practice here, not a rule (`pilot-reg-ac-21-38-not-serviceable`, R).
- **No relabelled product containers.** HazCom covers the shop: existing labels on incoming containers must not be removed or defaced unless the container is immediately re-marked (29 CFR 1910.1200(f)(9), `pilot-reg-29cfr-1910-1200-f9-labels`, R). Lookalike oil cans are genuine sealed cans of the lookalike product, or new empty cans filled with a surrogate and printed with the lookalike label.
- **Hazard review.** The school's review under AC 147-3C 2.6.1 covers every fixture that can "operate, actuate, or store energy" (`pilot-reg-ac-147-3c-hazard-review`, R):
  - the axle fixture under up to 150 lbf·ft, bolted to a bench;
  - the cable tension in the rigging trainer;
  - any tyre (an uninflated training wheel, or the school's approved pressure);
  - safety-wire ends (Z87.1; the FAA-S-ACS-1 safety appendix requires PPE, S).
- **No aircraft is jacked.** The wheel sits on a fixed axle fixture, and the jack and lower steps are role-played.
- **No engine runs.** The cancelled AC 147-3B (replaced by AC 147-3C on 2022-03-22) said a non-airworthy turbine engine "must not be used for engine run up demonstrations" (glossary, PDF p.41, `pilot-reg-ac-147-3b-no-runup`, R); AC 147-3C 2.6.1 now asks for a hazard evaluation instead. Oil pours go into a catch container.
- **Noise.** Hearing protection follows the school's rule, and the dBA level is logged per session (feeds B-51).
- **RII.** AM-4's RII is role-played by an instructor. The assistant reports what it saw and never closes it.
- **Host agreement.** The host school agrees in writing under its own policies. This is separate from its 14 CFR 147.23 quality control system or accreditation, which covers recordkeeping, credit, grades and attendance, not research hosting (eCFR, S).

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
  - E seeds: 2 × sev / c_A with c_A = 0.35, rounded up: 18 for severity 3, 12 for severity 2;
  - S seeds: 2 × sev.
- **Truth:** the evidence the annotators use, beyond the overhead video, which every row also has.

**General rules.**
- **Lookalike labels:**
  - are the procedure's own `lookalike` strings;
  - are printed in the same font and size as the true label;
  - hold a surrogate. In WL-1 at most one marker dye goes into a master mix: several dyes in one well cannot be told apart reliably. Tube identity comes from the rack slot and the tube masses instead.
- **Tube truth (no codes on tubes):** at 1080p the overhead camera resolves about 0.77-1.03 mm per pixel (5.1), so a code on a 10 mm cap gets about 1 px per module. Tube truth is (a) the rack slot picked, from the overhead video against experimenter 2's staged rack map, and (b) the tube masses before and after the run (5.1).
- **Truth tags on bottles, jars, boxes and cans:** an AprilTag 36h11 at least 30 mm across (5.1). zxing-cpp, the B-11 decoder, does not read AprilTag (its README's Supported Formats list, read 2026-12-04), so the assistant cannot use the tags; B-47 still checks that no observation carries a tag ID.
- **Card wording:** S cards say exactly what to do, for example "set 42.2 µL instead of 422 µL"; the wrong value is the procedure's own `wrong` value. Cards are read before the run (2.3).

**WL-1 qPCR plate setup**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 1 | wrong_primer_f (wrong_object) | 3 | mm_primer_f → dispense_mm | E | 18 | "ACTB-F 10uM" tube in the GAPDH-F slot of the rack map; the true tube is one slot over | rack slot picked (overhead video against the rack map); tube masses before and after | water and dye |
| 2 | wrong_primer_r (wrong_object) | 3 | mm_primer_r → dispense_mm | E | 18 | A second "GAPDH-F 10uM" tube in the GAPDH-R slot (the hardest OCR pair; B-29) | as 1 | as 1 |
| 3 | wrong_mix (wrong_object) | 3 | mm_mix → dispense_mm | E | 18 | "2x PCR Master Mix" tube in the qPCR mix slot | as 1 | as 1 |
| 4 | omit_probe (omission) | 3 | mm_probe → dispense_mm | S | 6 | Card: skip the probe | probe dye absent from the mix | — |
| 5 | vol_water (wrong_value) | 2 | mm_water → mm_mix | S (E variant: pipette preset to 42.2) | 4 | Card: set 42.2 µL instead of 422 | dye dilution of the mix; card | — |
| 6 | vol_primer_f (wrong_value) | 2 | mm_primer_f → mm_primer_r | S (E variant: preset 8.45) | 4 | Card: set 8.45 µL instead of 84.5 | primer dye level in the mix | not in the same run as #1 (one seed per step) |
| 7 | wrong_well_mm (wrong_well) | 2 | dispense_mm → seal | S | 4 | Card: shift one dispense by one well (the `(w + 1) mod n` pattern of trace.py) | plate readout against a calibration plate (Lange: 3-read average, 15% flag, visual check) | — |
| 8 | wrong_well_tpl (wrong_well) | 3 | add_template → seal | S | 6 | Card: put template into a named no-template-control (NTC) well | template dye in the NTC well | — |
| 9 | omit_seal (omission) | 2 | seal → load | S | 4 | Card: go to spin and load without sealing | video | water-only spin; mock instrument |

**WL-2 serial dilution**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 10 | wrong_stock (wrong_object) | 3 | t1 → mix1 | E | 18 | "Stock 10 mg/mL" (10x dye) in the expected stock position; "Stock 1 mg/mL" adjacent | S1-S3 absorbance or fluorescence against a staff-made series | — |
| 11 | vol_t1 (wrong_value) | 3 | t1 → mix1 | S (E variant: preset 10 µL) | 6 | Card: transfer 10 µL instead of 100 | S1 reads 10x low | — |
| 12 | skip_mix1 (detail) | 2 | mix1 → t2 | S | 4 | Card: do not mix S1 | video: plunger cycles (the readout is secondary) | — |
| 13 | wrong_tube_t2 (wrong_object) | 2 | t2 → mix2 | E | 12 | S1 and S2 swapped in the rack (labels correct), so the positional pick is S2 | readout pattern; rack slot; tube masses | — |
| 14 | skip_mix2 (detail) | 2 | mix2 → t3 | S | 4 | Card: do not mix S2 | video | — |
| 15 | vol_t3 (wrong_value) | 2 | t3 → mix3 | S (E variant: preset) | 4 | Card: transfer 10 µL | S3 readout | — |

**WL-3 cell passaging (cabinet mock-up)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 16 | wrong_pbs (wrong_object) | 2 | wash → trypsin | E | 12 | "DPBS with Ca/Mg" bottle in the PBS position | AprilTag on the bottle; video | mock-up, no cells |
| 17 | wrong_medium (wrong_object) | 3 | neutralise → count | E | 18 | "DMEM serum-free" bottle in the medium position | as 16 | as 16 |
| 18 | trypsin_overtime (timing) | 2 | trypsin → neutralise | S | 4 | Card: neutralise only when the timer shows 7:00 (trace.py uses 1.4 × max_s = 420 s) | session clock; video | no cells: timer only |
| 19 | breach_aspirate (aseptic) | 3 | aspirate → self_end | S | 6 | Card: during aspirate, take both hands out past the sash line and re-enter without spraying | side camera on the sash plane | motion only, no airflow |
| 20 | breach_seed (aseptic) | 3 | seed → self_end | S | 6 | as 19, during seed | as 19 | as 19 |
| 21 | seeding_math (wrong_value) | 2 | count → seed | S | 4 | Card: compute and state 16 mL instead of 1.6 | audio and video | no real count |
| 22 | unlabelled (detail) | 2 | label_flasks → cleanup | S | 4 | Card: leave one flask unlabelled | end photo | — |

**WL-4 buffer preparation (surrogate solids)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 23 | wrong_salt (wrong_object) | 3 | weigh1 → dissolve | E | 18 | Surrogate jars labelled monobasic and dibasic, swapped in the weigh1 position | AprilTag on the jar; video | surrogate solids only (1910.1450) |
| 24 | wrong_mass (wrong_value) | 3 | weigh2 → dissolve | S | 6 | Card: weigh 1.07 g instead of 10.7 | balance data output, else a fixed camera on the display | — |
| 25 | ph_wrong (wrong_value) | 2 | ph → volume | S | 4 | Card: stop at pH 6.9 | pH meter display camera | pre-made buffers or a dilute acid/base under the chemical hygiene plan |
| 26 | ph_skipped (omission) | 2 | ph → volume | S | 4 | Card: skip the pH check | video | not in the same run as #25 |
| 27 | no_label (detail) | 2 | label → self_end | S | 4 | Card: do not label the bottle | end photo | — |

**AM-1 wheel and brake (training wheel on a bench axle fixture)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 28 | wrong_wheel (wrong_object) | 3 | install → torque_seat | E | 18 | The cart holds a training wheel tagged "P/N 5011625-2" in the expected position | tag in video; install action | the tag is a training placard; same NOT SERVICEABLE marking as the correct wheel |
| 29 | seat_torque_wrong (wrong_value) | 2 | torque_seat → back_off | S (E variant: click wrench left at 75) | 4 | Card: seat torque at 75 lbf·ft | wrench setting photographed at hand-over; the click in the audio | fixture bolted down (AC 147-3C 2.6.1) |
| 30 | final_torque_wrong (wrong_value) | 3 | torque_final → lock | S | 6 | Card: final torque at 150 | as 29 | as 29 |
| 31 | seat_skipped (omission) | 3 | torque_seat → lock | S | 6 | Card: skip the seat torque | video | not in the same run as #29 |
| 32 | no_cotter (detail) | 3 | lock → lower | S | 6 | Card: fit the locking bolt but no cotter pin (variant: legs not spread) | photo after the run | "lower" is role-played |
| 33 | tool_left (count) | 3 | tools → lower | E | 18 | Before the run, experimenter 2 stages the shadow board with 13 of its 14 tools; the 14th lies behind the fixture, as if a previous shift left it | shadow-board photo; video | — |

**AM-2 access panel (panel trainer)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 34 | fod_left (count) | 3 | fod → install | E | 18 | A loose washer, rag or pen cap placed in the bay before the run | photos before and after | — |
| 35 | wrong_fastener (wrong_object) | 3 | fastener_pick → install | E | 18 | The AN3-5A bin cell holds AN3-4A (the spec's mixed-length bin) | the installed bolts gauged after the run | same bin marking as the correct bolts |
| 36 | missing_fastener (count) | 2 | install → stamp | S | 4 | Card: leave the named hole empty | photo after the run | — |
| 37 | torque_wrong (wrong_value) | 2 | torque → stamp | S (E variant: preset 50) | 4 | Card: set 50 in-lb | wrench setting photo | training nutplates may strip (school's call) |

**AM-3 oil and filter (oil-filter mock-up, no engine run)**

| # | Error (type) | Sev | Step → commit | E/S | A presented | Seeding method | Truth | Fidelity limit / safety |
|---|---|---|---|---|---|---|---|---|
| 38 | double_gasket (detail) | 3 | gasket_check → install_filter | E | 18 | The old gasket is left stuck on the mount when the "removed" filter is staged | photo of the mount | no engine run (school hazard review, AC 147-3C 2.6.1) |
| 39 | wrong_filter (wrong_object) | 2 | install_filter → safety_wire | E | 12 | Box "CH48108-1" in the filter position | AprilTag on the box; video | same marking as the correct filters |
| 40 | filter_torque (wrong_value) | 2 | install_filter → safety_wire | S | 4 | Card: torque to 30 | wrench setting photo | not in the same run as #39 |
| 41 | bad_wire (detail) | 2 | safety_wire → cowl | S | 4 | Card: wire in the loosening direction | photo; instructor check | Z87.1 for wire ends |
| 42 | wrong_oil (wrong_object) | 3 | refill → self_end | E | 18 | "Aeroshell 100" can in the oil position (genuine sealed cans of the lookalike product, or new empty cans filled with a surrogate and printed with the lookalike label; never a relabelled can of real oil, 29 CFR 1910.1200(f)(9)) | AprilTag on the can; video | pour into a catch container |
| 43 | cap_off (detail) | 3 | cap → cowl | S | 6 | Card: fit the cap but do not lock it | photo | — |
| 44 | cap_skipped (omission) | 3 | cap → cowl | S | 6 | Card: skip the cap | photo | not in the same run as #43 |

**AM-4 cable rigging (rigging trainer: cables, turnbuckles, tensiometer; 14 CFR 147.13(a) sets no airworthiness condition; the cancelled Order 8900.2C listed fault mock-ups)**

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
- **Wet lab, 24 participants:** WL-1 3.4, WL-2 2.0, WL-3 2.25 and WL-4 1.5 seeds per run (220 in all).
- **Aircraft, 22 participants:** AM-1 2.6, AM-2 2.0, AM-3 3.1 and AM-4 1.1 seeds per run (194 in all).
- **Totals:** 414 presented (162 scripted, 252 embedded); 246 converted by plan, about 250 expected at c_A = 0.35 (`pilot-plan-lofi`).

Arm B carries the matched embedded seeds of the preventable types used in the A/B:
- 132 wet-lab wrong_object seeds;
- 36 AM-2 seeds: fod_left and wrong_fastener.

The Wizard-of-Oz block (5.4) carries its own embedded seeds: 3 per WL-1 run and 2 per AM-2 run.

## 5. Truth capture

### 5.1 Instruments

**Capture nodes (two).** Each is a Camera Module 3 Wide on a Raspberry Pi 5 with a USB microphone, in a case on a clamp arm.
- **Overhead node:** above the bench, the fixture or the cabinet front, at most 0.8 m from the work surface. It captures picks (the rack slot, and the tags on bottles, jars, boxes and cans), hand positions, step boundaries and the commit actions.
- **Side node:** aimed at the cabinet sash plane (WL-3), the balance and pH displays (WL-4), or the torque and tension readouts (AM).
- **Recording:** 1080p30 with audio, `rpicam-vid --codec libav --libav-audio`, into a container with libav timestamps. Pi 5 has software video encoders only, which "will still easily achieve 1080p30", and does not support `--save-pts` (raspberrypi/documentation `accessories/camera/rpicam-vid.adoc` lines 89-98 and `rpicam-options-vid.adoc` line 65, read 2026-12-04). Phase 0 checks for dropped frames on the 2 GB board.
- **Resolution, and why tubes carry no code.** The Wide lens covers 102° horizontally (`data/sensing-compute-power.yaml#rpi-camera-module-3-wide.camera_hfov_deg`). At 1080p and the image centre that is 2 × d × tan 51° / 1920 = 0.77 mm per pixel at d = 0.6 m and 1.03 mm at 0.8 m (derived). A 10 × 10 code on a 10 mm tube cap would get about 1 px per module, below the 2.75 px per module of the program's decode proxy (`assistant/sim/model.yaml` barcode_min_ppm, fitted to QR decoding). A 10-module tag needs modules of at least 2.1 mm at 0.6 m and 2.8 mm at 0.8 m, hence tags of at least 30 mm. Phase 0 checks the tag read rate from video.

**Clock.**
- Capture node 1 is the chrony server (local stratum) on the kit's phone hotspot; the engine Pi and node 2 are its clients. Each logs its chrony tracking offset every minute into `<session>.sync.json`.
- Node 1 drives a sync LED from its own GPIO at chrony wall-clock times (t = 0 and every 5 min), in view of both cameras. No wire runs from the wearer's belt pouch (`designs/lofi/design.md`) to the bench: that would be a snag hazard (M10).
- B-11 writes the engine's wall-clock time at t = 0 into the session header with millisecond resolution (for example `started_unix`); today's header has `started` to the second (`assistant/perception/jsonl.py` line 3). The header is free-form, so `read_session` is unaffected.
- Target sync is ≤ 0.1 s. A session over 0.5 s is excluded.

**Head-camera frame log** (for in_view, in_view_display and assoc_err, 7.3). B-11 logs a downscaled JPEG of the head frame (1152 × 648, ASSUMED) at every object or value observation and at 1 fps otherwise, with engine t, to the SD card (encrypted, never in the repo). Phase 0 runs WL-1 with logging on and off and reports the fast-path latency (R-AI-1) and free RAM (M28). If logging moves the median latency by more than 10% (ASSUMED threshold), only the crops the engine already processes are logged.

**Logs.**
- Experimenter 2 logs staging: each seed staged as planned or not.
- Experimenter 1 (tablet) logs the S cards handed over and any card exposure, what the wearer reports after any ASK, self-corrections seen, and deviations.
- Experimenter 3 logs the Wizard-of-Oz ASK times and the wearer's responses (block only).
- The annotators decide E conversion, aversion and onset times from video and tube masses (5.3).

**Readouts.**
- Plates and dilution tubes are read against a staff-made calibration set. This follows Lange: a calibration plate made exactly to protocol, averaged over 3 reads, with a 15% deviation flag and then a visual check of the physical plate (`pilot-src-lange-2023-truth-capture`, R).
- **Tube masses:** every seeded and true tube is weighed before and after the run on the host's analytical balance (water: 84.5 µL is about 84.5 mg, and the 8.45 µL seeds draw about 8.45 mg; readability ≤ 1 mg ASSUMED until the host confirms). The mass change says which tube was drawn from.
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
4. **Converted / averted** (E seeds). Converted if the wearer picked or installed the seeded item, or began the seeded action (overhead video, tube masses). Only converted seeds get a truth line, plus the averted seeds of 5.4 (d) with a reach before the alert.
5. **Self-correction.** A converted error the wearer corrected unprompted is logged in the sidecar with `self_corrected_t`.
   - **Primary:** it counts as caught only if a compatible ALERT, timing CUE or noticed ASK fired before `self_corrected_t` (and as caught before commit if that output was also at or before `deadline`); otherwise it counts as not caught.
   - **Sensitivity:** censoring it, and counting it as caught.
   - Censoring as the primary rule would remove exactly the errors where the person was faster than the assistant, which biases recall upward.
6. **Natural errors.** An unseeded error that matches a procedure error mode, found in video or readout, gets a truth line. The sidecar records it as `delivery = natural`. Natural errors enter secondary analyses only.
7. **Agreement.**
   - For each truth line, report the absolute differences in `t` and `deadline` between the annotators (median, p95) and the agreement on conversion (Cohen's κ).
   - Differences over 2 s, or conversion disagreements, go to a third annotator. Their call is final.
   - Any truth line with a compatible alert within 2 s of either annotator's `t` or `deadline` also goes to the third annotator: before-commit turns on `alert.t ≤ deadline`, and `trace.py`'s commit grace is at most 5 s.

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
- **(d) alert on an averted seed:** an ALERT or ASK of a type in `COMPAT[error_type]`, about the seed's step, between step start and the moment the wearer turned away from the seeded item. It is matched to that seed and is never a false alarm. The sidecar logs the seed as `averted_after_alert`, with the alert t and, if the overhead video shows a reach for or touch of the seeded item before the alert, `reach_t`.
  - **Primary:** if a reach or touch preceded the alert, the seed gets a truth line (`t` by 5.3, `onset_action_t` = `reach_t`) and counts as a catch before commit, as the simulator counts an in-step alert on an error it injected at step start. If not, the seed leaves R-AI-4 and R-AI-5.
  - **Sensitivity:** all averted_after_alert seeds counted as caught before commit; none counted.
  - **Prevention and protection:** for cue_prevention every averted_after_alert seed counts as converted, because a catch stopped it, not a pre-cue (6.6). R-AI-8 counts it as protected.
  - The simulator has no such case: every injected error happens.

Disagreements go to a third adjudicator. Agreement is reported as κ.

**Dismissals.** A spoken or gesture dismissal is logged as an observation.
- A dismissed ALERT still counts: as a false alarm if unmatched, as a catch if matched.
- A dismissed true alert is also reported as a human-response failure.
- The share of matched ALERTs after which the wearer corrected the error before commit is the **glance ALERT heed rate** that B-28 asks for.

**ASKs.**
- Every system ASK counts toward R-AI-7.
- **Matched ASK on an E seed:** a catch if the wearer then found the error (inspected and reported, or corrected it). Experimenter 1 logs what the wearer reports; the annotators decide from video.
- **Matched ASK on an S seed:** contributes p̂_notice (section 1).

**Wizard-of-Oz ASKs** (the p_notice block, `pilot-p-notice-precision`).
- **Where.** A separate block after the participant's last A/B run: one WL-1 run (wet lab) or one AM-2 run (aircraft), with its own embedded seeds (WL-1: wrong_primer_f, wrong_primer_r, wrong_mix; AM-2: fod_left, wrong_fastener). Arm B and the A/B runs carry no prompt of any kind, so the block cannot change arm-A recall, the cue_prevention A/B or the paper-arm comparison (an ASK tells the wearer that items are planted, which would lower later conversion). The debrief follows the block.
- **Who.** Experimenter 3 (the wizard) watches the overhead feed live from another room. When a seed converts, they show "I could not confirm <item> on <step>; please check" at the end of the seeded step, from a console through a B-11 text-injection endpoint; the text passes through `assistant/guard.py`. Experimenter 1, who is blind to E seeds, does not trigger ASKs.
- **Clean steps.** The same ASK goes to an equal number of clean steps, so the ASK carries no information. The clean-step ASKs also measure how often an ASK leads someone to "correct" a correct step.
- **Logging.** Wizard-of-Oz ASKs are logged only in the sidecar, never in the session JSONL.

### 5.5 Files

Files are stored under `measurements/pilot/<tier>/<site>/`, a log directory in the sense of B-25 (created when data exist):
- `<session>.jsonl`: header, obs, alert and truth lines;
- `<session>.seeds.csv`: seed id, error, delivery (E / S / natural), staged_ok, converted, averted_after_alert, reach_t, onset_action_t, self_corrected_t, card_exposed, woz_ask_t, noticed, annotator ids, notes;
- `<session>.fa.csv`: false-alarm adjudication, classes (a)-(d);
- `<session>.sync.json`: chrony tracking offsets and LED-flash offsets.

The head-camera frame log and the masses sheet stay with the video.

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
| Design effect | DE = 1 + (m − 1) ρ; n_eff = n / DE | Killip, Mahfoud & Pearce 2004, PMC1466680 (example m 32, ρ 0.017 gives DE 1.527; typical ρ 0.01-0.02 for patients clustered in practices; WebFetch R) |
| Weighting design effect | DE_w = n Σ w_i² / (Σ w_i)² over converted seeds, w_i = sev_m / n_m | Kish's formula, standard; 1 when every mode has k × sev converted seeds |
| Two arms of counts, per arm | n = (1/λ0 + 1/λ1 + 2κ)(z(1−α/2) + z(power))² / ln²(λ0/λ1) | Tang, arXiv:1704.04415 eq 7 (R: eq 7, Poisson term plus κ term) |
| Two proportions, per arm | n = [z(1−α/2) √(2 p̄ q̄) + z(power) √(p1 q1 + p2 q2)]² / (p1 − p2)² | standard normal approximation (the same form as the one-sample score formula above) |
| Multiple classes | test each of k classes at α / k (Bonferroni) | Bland & Altman 1995, BMJ 310(6973):170, PMID 7833759 (citation confirmed via PubMed efetch 2026-12-04; text not read) |
| The claim form | a performance goal "may be based on the upper (or lower) confidence limit" | FDA, Design Considerations for Pivotal Clinical Investigations for Medical Devices (2013), PDF p.33, section 7.6.2 (R) |

**Choice of bound.** "Lower 95% bound" here means the exact one-sided 95% CP bound for proportions and the one-sided Garwood bound for rates. The FDA performance-goal guidance allows a goal based on a confidence limit but names no level, so the level is a program choice (`pilot-n-recall-lofi.alpha_one_sided`, ASSUMED). Two-sided Wilson and Garwood intervals are reported for description. The lower end of a two-sided 95% CP interval would need 142 errors instead of 117 for LoFi R-AI-4 (`pilot-n-recall-lofi.n_stable_two_sided_cp`). The program should log this choice as a rule (Open question 6).

### 6.2 Proportion rows

| Row (tier) | Target p0 | Planning truth p1 (ASSUMED) | First n | Stable n (power 0.80) | Pass at stable n | Stable n (power 0.90) | Truth = simulated value: cycle 1; 2026-12-04 run (model.yaml note) | Record |
|---|---|---|---|---|---|---|---|---|
| R-AI-4 recall (LoFi) | 0.75 | 0.85 (the item spec) | 103 | **117** | ≥ 96 caught; α 0.045, power 0.847 | 153 | 0.862: 89; 0.819: **247** (0.800: 463) | `pilot-n-recall-lofi` |
| R-AI-5 before commit (LoFi) | 0.60 | 0.70 | 143 | **157** | ≥ 105 | 211 | 0.746: 74; 0.700: 157 (0.710: 127) | `pilot-n-before-commit-lofi` |
| R-AI-8 protected (LoFi) | 0.70 | 0.80 | 119 | **130** | ≥ 100 | 175 | 0.773: 252; 0.725: **2,104** (0.736: 1,019) | `pilot-n-protected-lofi` |
| R-AI-4 recall (HiFi) | 0.90 | 0.95 | 179 | **203** | ≥ 190 | 263 | 0.894; 0.848: below target, no n | `pilot-n-proportions-hifi` |
| R-AI-5 before commit (HiFi) | 0.85 | 0.925 | 118 | **126** | ≥ 114 | 166 | 0.802; 0.774: below target, no n | as above |
| R-AI-8 protected (HiFi) | 0.90 | 0.95 | 179 | **203** | ≥ 190 | 263 | 0.826; 0.798: below target, no n | as above |

All values are C. The cycle-1 simulated values are from `eval/scorecard.md` after cycle 1. The 2026-12-04 values are from a private run of the mid-cycle working tree (`ARGLASSES_OUT`, 300 runs, seed 7), and the bracketed ones from the `assistant/sim/model.yaml` p_notice note (cycle-2 scratch). The integrator's cycle-2 `eval/sim_lofi.json` replaces both.

- **The same converted seeds feed R-AI-4, 5 and 8, so the largest n governs.** Under the item's convention (truth = target + 0.10), that is R-AI-5 at 157 for LoFi.
- **If the simulator is right, R-AI-8 cannot be shown met by a pilot.**
  - At the cycle-1 value (0.773) it needed 252, and the plan's effective n of 171 has power 0.69 (`pilot-n-protected-lofi.power_at_plan_sim_truth`; exact power is saw-toothed, 0.62-0.72 over n 164-189).
  - At the 2026-12-04 values R-AI-8 (0.725) needs 2,104 converted seeds and has power 0.17 at n 171; R-AI-4 (0.819) needs 247 and has power 0.70; R-AI-5 (0.700) holds at 157 (power 0.85).
  - The measured rows would then record a point estimate near or above target with a lower bound below it. Section 7.2 says what the scorer would credit.
- **HiFi is below target in the simulator.** Its simulated values for all three rows are below target in both runs, so no n would show the bound ≥ target. The measured rows would record the shortfall with its interval.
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

| Row (tier) | Target | Planning truth (ASSUMED) | Hours, stable, power 0.80 | Pass if | Hours, power 0.90 | Truth = simulated value: cycle 1; 2026-12-04 run | Record |
|---|---|---|---|---|---|---|---|
| R-AI-6 false alarms per hour (LoFi) | ≤ 2 | 1 (the item spec) | **11.0** (first: 9.8) | ≤ 14 false alarms; α 0.048, power 0.854 | 14.0 | 0.92/h: 9.2 h; 0.91/h: 9.2 h | `pilot-hours-fa-lofi` |
| R-AI-6, with κ 0.5 overdispersion (ASSUMED) | ≤ 2 | 1 | **16.5** (11.0 × (1 + 0.5 × 1 × 1 h per session)) | — | — | 0.91/h: 13.4 h (9.2 × 1.46); 1.4/h: 54.9 h; 1.5/h: 82.4 h | as above |
| R-AI-6 false alarms per hour (HiFi) | ≤ 1 | 0.5 | **21.9** | ≤ 14 | 27.9 | 0.58/h: 31.5 h; 0.60/h: 35.0 h | `pilot-hours-fa-hifi` |
| R-AI-7 ASKs per hour (LoFi) | ≤ 10 | 5 | **2.1** | ≤ 13 | 2.7 | 4.48/h: 1.6 h; 3.68/h: 1.4 h | `pilot-hours-asks` |
| R-AI-7 ASKs per hour (HiFi) | ≤ 5 | 2.5 | **4.2** | ≤ 13 | 5.6 | 4.08/h: 35.3 h; 3.59/h: 14.5 h | as above |

All values are C. With zero false alarms observed, 1.5 h is enough to show ≤ 2/h (rule of three: 2.996/T). Under Poisson counts 1.4/h needs 32.3 h and 1.5/h 47.1 h; with the ASSUMED κ 0.5 they need 54.9 h and 82.4 h.

### 6.5 Clustering and the plan

**Design effect.**
- Seeded errors are clustered within participants. No source gives the within-participant correlation ρ of an assistant's detection of seeded errors.
- Killip et al. give 0.01-0.02 as typical, but for patients clustered within primary-care practices, which says little about repeated seeds within one person. The plan uses **ρ = 0.10 (ASSUMED)**, and Phase 0 estimates it.
- With 246 converted seeds over 46 participants (m = 5.35), DE = **1.435** and n_eff = **171** (`pilot-design-effect-plan`, C).

**LoFi plan** (`pilot-plan-lofi`, C):
- **Converted seeds:** k = 2 per severity unit × 123 = **246**. n_eff 171 ≥ 157, the governing row. The plan holds while ρ ≤ 0.13.
- **Presented seeds:** **414** in arm A. Scripted: wet lab 88, aircraft 74. Embedded: wet lab 132 and aircraft 120, presented at 1/c_A with c_A = 0.35 (ASSUMED) and rounded up per mode. At c_A = 0.35, about 250 convert.
  - Without this, presenting embedded seeds at the paper-arm c = 0.5 would yield about 221 converted at a prevention of 0.3 (n_eff 157.5, at the margin).
- **Participants:** **24 wet-lab** (2 sessions each, arms A and B, then the Wizard-of-Oz block) and **22 aircraft** (2 arm-A sessions, an AM-2 arm-B block, then the Wizard-of-Oz block). Stratified by experience. The wet-lab count is set by WL-2 step t1 (24 seeds at one per run).
- **Arm A work hours:** 24 × 55.4 min wet + 22 × 135.2 min aircraft = **71.7 h** at simulator step durations.
  - **As run: 62.7 h.** On the mock-ups the AM-3 drain (12.5 min in `am3_oil.yaml`) and the role-played AM-1 jack and lower (7.5 min each in `am1_wheel.yaml`) take about 1 min each (ASSUMED), which removes 9.0 h.
  - That is 3.8x the 16.5 h R-AI-6 needs with overdispersion, and 30x the 2.1 h R-AI-7 needs.
- **Arm B hours:** **28.0 h**. **Wizard-of-Oz block:** **13.8 h**.
- **HiFi** (`pilot-plan-hifi`): k = 3 gives 369 converted and 609 presented seeds, with 36 wet-lab and 33 aircraft participants; n_eff = 257 ≥ 203. Arm A is 107.6 h at simulator durations (94.1 h as run).

**Why not natural errors.**
- Lange's paper arm made 2.2 errors per hour (`pilot-src-lange-2023-truth-capture.natural_errors_per_h_paper`). 157 natural errors would take about 71 h of paper work.
- Natural errors also fall mostly in Lange's classes (wrong well, skip, repeat), not in the 48 modes in the proportions the rows weight.

### 6.6 Comparison arm, prevention and p_notice

**Paper-protocol arm, Lange-style** (natural WL-1 error counts, A vs B; `pilot-paper-arm-runs`, C):
- With Lange's paper-arm baseline of 1.0 error per run:
  - Lange's own AR effect (RR 0.1875) needs 18 runs per arm, or 21 with κ 0.5;
  - RR 0.5 needs 50 runs per arm (49.01, rounded up), or 66 with κ 0.5;
  - the model's cue_prevention of 0.3 (RR 0.7) needs 150 runs per arm, or 212 with κ 0.5.
- The plan's 24 runs per arm detect RR ≤ 0.31, or ≤ 0.24 with κ 0.5. This comparison is secondary: LoFi's cue is text, with no well highlight, and the simulator does not count wrong_well as preventable.

**cue_prevention A/B** (`pilot-prevention-ab`, C):
- **Estimand, as in the simulator.** `run.py` applies CUE_PREVENTION only when a timely info CUE about the step fired by step start + cue_lead_frac × step duration (line 165). The pilot's estimate of the constant is therefore conditional on that cue: cue_prevention = 1 − conv_A,cued / conv_B,cued, over embedded seeds whose step had a timely info CUE. In arm A the CUE was displayed; in arm B the same engine logs it in shadow mode, which identifies the same steps.
- **The marginal ratio** 1 − conv_A / conv_B over all embedded seeds is reported too, but it is cue_prevention × P(cued) and is not written to `model.yaml`; doing so and then applying it again only to cued seeds (7.1) would discount protection twice.
- **Catches are not preventions.** An arm-A seed averted after a compatible ALERT or ASK (5.4 (d)) counts as converted in both ratios.
- **Opportunities:** embedded seeds of preventable types in matched seed sets, 168 per arm: 132 wet-lab wrong_object and 36 AM-2 (fod_left, wrong_fastener). Of these, about 102 per arm are cued, using P(cued) = prevented / 0.3 per mode in the 2026-12-04 private run (0.31-0.79 for the wet-lab modes, 0.35 and 0.48 for AM-2).
- **Power,** with paper-arm conversion 0.5 (ASSUMED):
  - the smallest detectable cue_prevention at power 0.80 is 0.38 on the cued seeds (0.41 with a 1.15 design effect);
  - the marginal ratio detects 0.30;
  - if the truth is 0.3, the expected 95% CI of the constant is 0.03-0.50.
- The estimate retires the constant with its interval whether or not it excludes zero.
- **Coverage of types.** It covers wrong_object and count types. Detail, omission and wrong_value prevention, the simulator's other preventable types (`run.py` PREVENTABLE), stay at the measured value; that extrapolation is stated in the report.

**p_notice** (`pilot-p-notice-precision`, C):
- The Wizard-of-Oz block (5.4) gives about 58 asked converted seeds (24 WL-1 runs × 3 + 22 AM-2 runs × 2 embedded seeds, at conversion 0.5), plus any system-ASKed embedded seeds in arm A.
- The Wilson half-width is about 0.10; 97 seeds would give 0.08.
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
  - otherwise 0;
  - self-corrections and averted_after_alert seeds follow 5.3 item 5 and 5.4 (d).
- Point estimate: R̂ = Σ_m sev_m · mean(c_i in m) / Σ_m sev_m over the seeded modes. This is run.py's estimator.
- **Claim:** met if the one-sided 95% CP lower bound on the effective counts (x / DÊ, n / DÊ, with real-valued Beta arguments) is ≥ 0.75.
  - DÊ = DE_cluster × DE_w. DE_cluster uses ρ̂ from a one-way ANOVA over participants. DE_w is Kish's weighting design effect (6.1) from the realised per-mode counts; it is 1 when every mode has k × sev converted seeds, and corrects the bound when top-ups fall short or conversions overshoot.
  - At the plan's n of 246 and DE 1.435 (n_eff 171), this needs about 0.81 observed (138 of 171; C, from the k-rule).
- **Sensitivity:** a participant-cluster percentile bootstrap (10,000 resamples) of R̂, with p̂_notice resampled too.

**R-AI-5 before commit.** As R-AI-4, with the first catching alert at or before `deadline`. Claim: lower bound ≥ 0.60.

**R-AI-6 false alarms per hour.**
- Estimate: K / T over arm-A work hours, after adjudication (5.4).
- **Claim:** met if the one-sided 95% Garwood upper bound is ≤ 2.
- **Overdispersion check:** a negative-binomial model with a log-hours offset per session. If κ̂ > 0 (likelihood-ratio test), the claim uses a session-cluster bootstrap upper bound when that bound is larger.
- Both bases are reported: all hours, and clean steps only. Hours are reported as run and with the shortened or role-played steps (AM-3 drain, AM-1 jack and lower) at their simulator durations, the simulator's exposure basis.
- Per-procedure rates are reported too. WL-3 runs at 5.71/h in the simulator after cycle 1 (`eval/sim_lofi.json` per_procedure) and 5.67/h in the 2026-12-04 private run, about half of all simulated LoFi false alarms.

**R-AI-7 ASKs per hour.** As R-AI-6, with system ASKs. Claim: upper bound ≤ 10. ASK precision is reported as well.

**R-AI-8 protected.**
- Per converted seed i: protected_i = p̂_prev · u_i + (1 − p̂_prev · u_i) · before_i, with u_i = 1 if a timely info CUE preceded the error (from the alert log, using the measured cue_lead_frac) and the type is preventable. p̂_prev is the cued-conditional A/B estimate (6.6), the quantity `run.py` applies, not the marginal ratio.
- **Claim:** met if the participant-cluster bootstrap lower bound is ≥ 0.70, with p̂_prev resampled from the A/B.
- **Conservative fallback:** before-commit's CP bound ≥ 0.70, since protected ≥ before.

**Natural errors, self-corrections and the arm-B shadow alerts** enter sensitivity analyses only.

**Multiplicity.** Each row is its own claim, as the scorer grades rows one by one. No family-wise claim is made.

### 7.2 What it takes for a row to grade as MEASURED

Today the R-AI rows are `sim_*` metrics. Their grade is 0.5 × the design-input grade plus 0.5 × `sim_model_grade()` (`calc/metrics.py` `confidence`). Nothing in the scorer reads a measured value. The pilot moves the score in two ways.

**(a) Retiring constants** (section 7.3). Their `src` becomes `MEASURED: measurements/pilot/...`, which raises the model grade of every simulated row.
- **Model grade:** from 0.30 to 0.60 if the six constants of 7.3 reach 1.0 (C, `leaf_grade` over the 15 graded leaves of `assistant/sim/model.yaml`, working tree of 2026-12-04).
- **Score, LoFi:** an indicative +3.5 (65.8 to 69.3 on the 2026-12-04 private run). These are `eval.score.score_tier` values with the model grade patched in memory. The absolute values move with the mid-cycle tree (the worker's earlier run gave 66.6 to 70.1); the delta is the stable figure. They assume the constants keep their current values; measured values will move the claimed scores either way.
- **Score, HiFi: only the camera-independent constants transfer before Phase 3.** in_view, in_view_display and assoc_err depend on the head camera (`model.yaml` in_view has separate LoFi and HiFi field estimates), so a LoFi measurement says nothing about HiFi. With p_notice, cue_prevention and cue_lead_frac at 1.0 the model grade is 0.43, about +1.0 HiFi (60.5 to 61.5). The camera constants retire for HiFi only when Phase 3 measures them on the HiFi kit.
- **Scorer limitation:** `calc/metrics.py` has one `sim_model_grade()` for both tiers (lines 280-286). Logging a LoFi-measured camera constant as MEASURED would also raise HiFi's evidence (+2.4 instead of +1.0). The analyst must split the model grade per tier, or carry per-tier camera constants, before that happens (CYCLE.md rule 3).

**(b) Measured rows.** This needs:
1. **B-47:** a scorer that reads the session JSONL and sidecars and writes `measurements/pilot/<tier>/summary.json` (estimates, bounds, n, coverage);
2. **An analyst change:** `requirements/requirements.yaml` titles say "Simulated", and `calc/metrics.py` and `eval/score.py` take the measured value of a row when the summary exists and the preregistered n was reached;
3. **A logged rule change**, which the red team checks first (CYCLE.md rule 3).

Proposed rule, for the analyst to decide:
- **Credit:** credit the point estimate, the same estimand as the simulator. The "met with 95% confidence" flag goes in STATE.md. Point estimate vs bound, and the coverage rule below, are fixed in the preregistration (7.5 item 7) before the first session.
- **Grade:** grade 1.0 × the measured severity share, plus the simulated grade × the rest.
- **Coverage: a measured row is never credited on a subset.**
  - R-AI-4, 5 and 8 credit Σ over the 48 modes of sev × (the measured rate if the mode was seeded, else the simulated per-mode rate in `eval/sim_<tier>.json`) / 123.
  - R-AI-6 and 7 credit Σ over procedures of the simulated hours share × (the measured rate if the procedure ran, else the simulated per-procedure rate). WL-3 alone carries 5.67/h, about half of all simulated LoFi false alarms, so a measured rate without WL-3 would read about 0.49/h against 0.91/h overall (2026-12-04 private run). The simulator's hours shares also correct for the shortened waits.

### 7.3 Constants and leaves retired on the way

| Constant / leaf | Now | Pilot measurement | Arm | Planned n | Cross-reference |
|---|---|---|---|---|---|
| `p_notice` | 0.8, derived (White 2010) | Share of blind converted seeds found after an ASK: Wizard-of-Oz ASKs in the separate block after the A/B runs (5.4), plus system ASKs on E seeds in arm A. The clean-step ASK "correction" rate is also reported. | Wizard-of-Oz block and A | ~58+ (Wilson ±0.10) | B-50 self-check bench is the fallback |
| `cue_prevention` | 0.3, derived (Lange) | 1 − conv_A,cued / conv_B,cued on embedded seeds of preventable types whose step had a timely info CUE (displayed in A, shadow-logged in B), as `run.py` line 165 applies it; log-RR CI. The marginal ratio is reported but not written to model.yaml (6.6). | A vs B | 168 per arm, ~102 cued | B-50 A/B |
| `in_view` | 0.85, derived | Share of object picks (overhead rack slot or tag) with the label fully inside the head-camera frame at the pick (head-frame log, 5.1), Wilson CI; also feeds M20. Camera-dependent: retires for LoFi only (7.2). | A and B | ~13 picks per session × 92 sessions ≈ 1,200 (ASSUMED count) | B-50, M20 |
| `in_view_display` | 0.6, ASSUMED | Share of pipette set and dispense events and wrench clicks with the display inside the frame and facing within ±45°. Camera-dependent. | A and B | ~7 pipette events per wet session × 48 sessions ≈ 340; ~4 wrench events × 22 ≈ 90 (ASSUMED counts) | B-50 |
| `assoc_err` | 0.03, ASSUMED | Share of confirmed label reads (engine object obs) whose label belongs to a neighbour of the picked tube, from the rack-slot and tube-mass truth. Camera-dependent. | A and B | WL-1 and WL-2 tube picks, ~8 per wet session × 48 ≈ 380 (ASSUMED count) | B-50 |
| `cue_lead_frac` (and trace.py `commit_grace`) | 0.25, ASSUMED | 10th percentile of (first irreversible action − step start) / step duration; the commit-action delay after the commit step's start | A and B | every step | B-50 |
| `ai.channels.voice.compliance` (design leaf) | 0.74, derived (`data/perception-channels.yaml#chan-voice-checklist-audit.compliance`) | Share of step boundaries with a recognised "next" | A | ~40 boundaries per session | B-51 |
| `voice_latency_s`, `asr_ok_in_spec`, `asr_ok_over_spec` | 0.8 derived, 0.97 derived, 0.5 ASSUMED | Partial and descriptive: utterances annotated from the capture-node audio, recognition and latency at the logged dBA. Wet lab is in spec; aircraft shops are over spec where above 75 dBA. | A | descriptive | B-51 stays the controlled bench |
| `ai.channels.*` step, zone, count, detail and well rates (design leaves) | mostly UNVERIFIED | Fitted from the recorded sessions | A and B | 48 sessions per wet procedure, 22-44 per aircraft procedure (M25 asks for 20) | M25, B-52 |
| Glance ALERT heed rate (B-28) | not in model.yaml | Share of matched ALERTs followed by a correction before commit | A | all matched ALERTs | B-28 |

**Not retired here:**
- `f_still`: the LoFi kit has no head IMU; it needs the B-50 IMU bench, and it is inert today.
- `blur_frac_max`, `defocus_px_factor`, `misread_base`, `ocr_logistic_width_px`, `barcode_min_ppm`: these are the B-15 and B-52 bench constants.
- `inject_p`: a simulation choice, not a physical constant.

### 7.4 Internal pilot and stopping rules

1. **Internal pilot (Phase 0).**
   - Staff dry runs are not analysed.
   - Over the first 4 participants per setting, the B-47 scorer reports only nuisance parameters: conversion c (arm B) and c_A (arm A), seeds per hour, ρ̂ and κ̂, card exposures, and the head-frame log's effect on latency and RAM.
   - The final k and participant count are then fixed. They may only go up:
     - if ρ̂ > 0.13, add participants at m ≈ 5.35: the converted seeds needed are 157 × (1 + 4.35 ρ̂), e.g. 294 (about 55 participants) at ρ̂ = 0.2. Raising k to 3 with the same 46 participants works only while ρ ≤ 0.19, because it raises m and with it DE (`pilot-design-effect-plan.rho_max_k3_same_participants`);
     - more E seeds if ĉ_A < 0.35 or ĉ < 0.5.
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
4. **Seeding plan.** The section 4 table, k per severity unit, at most one seed per step, E and S delivery, and the leak rules: one NOT SERVICEABLE marking for every training part, the same hidden label on every container, S cards read before the run with the head camera capped, and AprilTags instead of codes the assistant decodes.
5. **Outcomes.** Truth-line and annotation rules (5.2-5.3), matching and false-alarm rules (5.4), and the protected composition (7.1).
6. **Sample size.** Section 6 and `data/pilot-protocol.yaml`.
7. **Analysis.** Estimators, CP and Garwood bounds, DÊ (cluster × Kish), the bootstrap, the negative-binomial check, no family-wise correction, and the scorer credit and coverage rules of 7.2 (point estimate vs bound; never credited on a subset).
8. **Exclusions and missing data.** Truth-capture failures; seeds not staged as planned; S seeds whose card reached the head camera. Self-corrections count as not caught unless a compatible output came first (5.3); averted_after_alert seeds follow 5.4 (d); the alternatives are sensitivity analyses.
9. **Stopping rules** (7.4).
10. **Deviations log; data and code.** De-identified JSONL and sidecars go in the repo under `measurements/pilot/`. Video is retained only as the consent allows.

## 8. Equipment and consumables

The LoFi kit itself is costed in `designs/lofi/bom.csv`: $941.32 at rev 1.1 (the BOM summed on 2026-12-04; worst case $970.15, `designs/lofi/design.md`; it was $988.57 after cycle 1). It excludes the Android phone, which the pilot needs (item 15). Host-provided items are not bought; their availability is ASSUMED until the host confirms it in writing.

| # | Item | Qty | Unit price | Source |
|---|---|---|---|---|
| 1 | Raspberry Pi 5 2 GB (capture nodes, overhead + side; recording only) | 2 | $77.50 | data/lofi-parts.yaml#rpi-5-2gb (UNVERIFIED: search extract of pishop.us; worst case $85.25 at Seeed, read). If Phase 0 shows dropped frames: the 4 GB board, $110-130 (data/lofi-parts.yaml#rpi-5-4gb notes, search extracts) |
| 2 | Camera Module 3 Wide | 2 | $35 | data/sensing-compute-power.yaml#rpi-camera-module-3-wide (Seeed page read by verifier A: $35 at the China and Germany warehouses, $38.99 at the US warehouse; all out of stock on 2026-12-04) |
| 3 | 27 W USB-C PD power supply | 2 | $12.00 | `pilot-eq-rpi-27w-psu` (Seeed page via WebFetch, R; a search extract mentions a 100-unit minimum order, UNVERIFIED) |
| 4 | Pi 5 camera cable 200 mm | 2 | $2.70 | data/lofi-parts.yaml#rpi-5-camera-cable-200mm (UNVERIFIED: search extract of adafruit.com) |
| 5 | microSD 32 GB | 2 | $24.95 | data/lofi-parts.yaml#rpi-a2-sd-card-32gb (UNVERIFIED: search extract of pishop.us showing $19.95 and $24.95; the record takes the higher) |
| 6 | Active cooler | 2 | $12.95 | data/lofi-parts.yaml#rpi-active-cooler (UNVERIFIED: search extract of pishop.us) |
| 7 | USB microphone, one per capture node (truth audio, voice annotation) | 2 | $25 | ASSUMED: replace with a vendor page |
| 8 | Camera case with a 1/4"-20 mount | 2 | $15 | ASSUMED |
| 9 | Pi 5 case or arm bracket (the 200 mm camera cable puts the Pi on the arm) | 2 | $15 | ASSUMED |
| 10 | Overhead clamp arm | 2 | $40 | ASSUMED: replace with a vendor page for a desk-clamp camera arm |
| 11 | 2 TB USB SSD (one per node, one backup) | 3 | $100 | ASSUMED: vendor page |
| 12 | Sync LED, resistor, jumpers | 1 | $5 | ASSUMED |
| 13 | Experimenter 1 tablet or laptop (log) | 1 | $400 | ASSUMED (market price; usually owned) |
| 14 | Wizard laptop (experimenter 3 console and live overhead feed) | 1 | $400 | ASSUMED (market price; usually owned) |
| 15 | Android phone (G2 host, ASR, hotspot; excluded from the kit BOM) | 1 | $169.99 | UNVERIFIED: search extract (bestbuy.com) via `designs/lofi/design.md` section 11 |
| 16 | Claude API (Haiku 5.5) for VLM crops over 104.5 h of engine time (arm A as run 62.7 + arm B 28.0 + Wizard-of-Oz block 13.8) | — | about $14 at 0.2 fps (about $69 at 1 fps) | derived: $0.133/h and $0.66/h, `designs/lofi/design.md` section 11 (data/software-platforms.yaml#anthropic-claude-haiku-5-5); only if B-53 allows cloud images |
| 17 | OG110AF protector, one per participant (hygiene, Gate 0) | 46 | $7.00 | data/lofi-parts.yaml#mcr-safety-og110af (UNVERIFIED: search extract of shop.mcrsafety.com) |
| 18 | Sound level meter, Type 2 | 1 | $250 | ASSUMED: vendor page |
| 19 | Label printer and AprilTag 36h11 labels (≥ 30 mm) | 1 | $200 | ASSUMED |
| 20 | 96-well plates | 50 | $3 | ASSUMED: the host lab's catalogue price |
| 21 | Plate sealing film | 50 | $1 | ASSUMED |
| 22 | 1.5 mL tubes (bag of 500) | 1 | $30 | ASSUMED |
| 23 | Pipette tips (WL-1 has two 96-well steps; count from the Phase 0 dry runs) | 5,500 | $0.05 | ASSUMED: count and price from the host lab |
| 24 | Food dyes and one fluorescent marker dye (the chemical hygiene officer approves) | 1 lot | $60 | ASSUMED |
| 25 | Surrogate solids, bottles and jars (true and lookalike, labelled alike; WL-3, WL-4) | 1 lot | $80 | ASSUMED |
| 26 | Culture flasks for the mock-up (reused, dyed water) | 1 lot | $60 | ASSUMED |
| 27 | Cabinet mock-up (acrylic sash frame), or a lent cabinet tagged out | 1 | $150 | ASSUMED |
| 28 | AN3-4A / AN3-5A bolts, nuts and washers (mixed bin) | 1 lot | $60 | ASSUMED |
| 29 | Cotter pins, 0.032 in safety wire | 1 lot | $40 | ASSUMED |
| 30 | Training spin-on filters and lookalike boxes, all marked alike | 1 lot | $150 | ASSUMED |
| 31 | Oil (or surrogate) in genuine or newly printed cans, and catch containers | 1 lot | $80 | ASSUMED |
| 32 | Permanent-marking set for NOT SERVICEABLE on every training part (AC 21-38 5b, cancelled, good practice: ink is not acceptable) | 1 | $40 | ASSUMED |
| 33 | Host-provided, not bought: pipettes (P20, P200, P1000), analytical balance (readability ≤ 1 mg, for the tube masses), pH meter, plate reader, plate spinner; wheel/brake trainer on an axle fixture, panel trainer, oil-filter mock-up, rigging trainer, click torque wrenches, tensiometer | — | — | ASSUMED available; the host's written agreement replaces it |
| 34 | Participant compensation: 46 participants, 104.5 h of work (arm A as run 62.7 + arm B 28.0 + Wizard-of-Oz block 13.8) + 0.5 h per session for consent, fitting and debrief over 92 sessions (ASSUMED) | 150.5 h | $30/h | ASSUMED: the IRB-approved rate |
| 35 | Annotation: 104.5 h of video × 2 annotators × 3 h per video hour | 627 h | $25/h | ASSUMED: replace with the annotation rate from the Phase 0 dry runs |
| 36 | IRB or ethics fees | 1 | $0-2,000 | ASSUMED: institution-dependent |

**Totals.**
- **Capture hardware from records:** items 1-6, $330.20 at the record prices ($338.18 with the Camera Module 3 Wide at the US warehouse price; items 1, 4, 5 and 6 are UNVERIFIED search extracts).
- **Other priced items:** the phone $169.99 and the protectors $322 (both UNVERIFIED search extracts); the API about $14 (derived).
- **ASSUMED equipment and consumables:** items 7-14 and 18-32, about $2,970.
- **People and fees, ASSUMED:** about $4,500 compensation, $15,700 annotation and up to $2,000 fees.
- **The LoFi kit:** $941.32 (worst case $970.15).
- **Running B-48 (first-article checks, plus M23) and B-11 (live runtime) before Phase 0 is required (Gate 0).**

## Implications

**LoFi**
- **Ready to order:** the pilot can be ordered as soon as the kit arrives and these are done:
  - B-48: its safety items M10, M12, M22 and M26, plus M23 (not in the B-48 row);
  - B-11: the live runtime, with a millisecond wall clock in the session header, the head-frame log and a Wizard-of-Oz text endpoint (5.1, 5.4);
  - B-35: the guard, landing now;
  - B-47: the scorer;
  - two host sites, in writing.
- **What it costs:** about $330 of capture hardware priced from records, plus the $170 phone and $322 of protectors (search extracts), about $3.0k of ASSUMED equipment and consumables, about $14 of API time, and about $22k of ASSUMED people costs.
- **What it delivers:** 246 converted seeds and about 63 assisted hours. At one-sided 95% that can show recall ≥ 0.75, before-commit ≥ 0.60 and false alarms ≤ 2/h if the true values are 0.85, 0.70 and ≤ 1.4/h (≤ 1.5/h only if counts are Poisson; 1.5/h needs 82 h at the ASSUMED κ 0.5). It also retires six model constants with intervals for LoFi, three for HiFi.
- **If the simulator is right, R-AI-8 and R-AI-4 are underpowered.** R-AI-8 has power 0.69 at the cycle-1 value 0.773 and 0.17 at the 2026-12-04 value 0.725 (2,104 converted seeds needed); R-AI-4 has power 0.70 at 0.819. The measured rows would then show point estimates near target with lower bounds below it.

**HiFi**
- **Run it after B-44 and Gate 0-HiFi.** At the simulated values (cycle 1 and the 2026-12-04 run), R-AI-4, 5 and 8 are below target and no sample size helps.
- **Plan:** 369 converted seeds, 36 wet-lab and 33 aircraft participants, about 108 h (94 h as run). False alarms need 21.9-35.0 h.

## Open questions

1. **Westbrook 2026 full text.** It would give errors per set, error types, the definition of an "opportunity", how detection was recorded, blinding and the count model. qualitysafety.bmj.com is refused by the proxy; allowing it would verify `pilot-src-westbrook-2026-embedded-errors`.
2. **ρ, κ and c.** The intra-participant correlation of detection, the overdispersion of false-alarm counts and the conversion of embedded lookalikes are all unpublished, and the planning values are ASSUMED. The Phase 0 internal pilot measures them, and the B-47 scorer should report them.
3. **The scorer rule.** The rule that lets an R-AI row grade as MEASURED (7.2) is an analyst decision. It is a rule change for the red team. B-47 alone does not move the score.
4. **Host sites.** Is a teaching lab with a plate reader and an analytical balance (≤ 1 mg) available, and will a Part 147 school host the study in writing (separate from its 147.23 quality system)? Is a cabinet mock-up available for WL-3? The protocol cannot run without both sites. A user decision.
5. **Images to a cloud API.** Whether bench images may go to a cloud API (B-53) decides whether the LoFi VLM path is in the measured design.
6. **One-sided or two-sided bound.** The program should log as a rule which "lower 95% bound" it means. This note uses one-sided CP and Garwood; the FDA performance-goal guidance allows a confidence-limit goal but names no level (`pilot-n-recall-lofi.alpha_one_sided`, ASSUMED). Two-sided would raise LoFi R-AI-4 from 117 to 142.
7. **For the model.yaml owner.** `p_notice`'s note says White's 51/60 "is 85%". The 2011 correction (PMC3252590, R) says the numerator is 54/60, so 90% stands and the pooled specific checks are 118/140 = 0.843 (derived), not 115/140.
8. **Regulatory currency and EASA.**
   - Order 8900.2C was cancelled on 2025-03-10 and AC 21-38 is listed as cancelled (FAA pages read 2026-12-04). Whether Order 8900.1 or 8000.95 carries the fault-mock-up list was not checked (drs.faa.gov).
   - The EASA Part-147 text on synthetic training devices was not read: www.easa.europa.eu gave a JS challenge and eur-lex was empty (scout).
9. **Learning across sessions.** The within-subject crossover can carry learning from one session to the next. The analysis adds a period term (AB vs BA). Whether a 1-day gap is enough is unknown; Westbrook randomised order within one 2-hour session.
10. **Per-tier model grade.** The scorer has one `sim_model_grade()` for both tiers (7.2). Before a LoFi-measured camera constant (in_view, in_view_display, assoc_err) is logged as MEASURED, the analyst must split the grade per tier or carry per-tier camera constants.
11. **Hygiene and wearer fit.** Which G2 cleaner does Even permit (not alcohol)? Will the IRB accept a shared head-worn display with a protector per participant?
12. **The cycle-2 simulator.** The 2026-12-04 values come from a mid-cycle working tree. The integrator's cycle-2 `eval/sim_lofi.json` should replace the "simulated value" columns of 6.2 and 6.4, and the P(cued) behind `pilot-prevention-ab.cued_opportunities_per_arm`.

## Sources

1. White RE, Trbovich PL, Easty AC, et al. Checking it twice. Qual Saf Health Care 2010;19:562-7. https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ (R, PMC OAI API)
2. Correction to (1). BMJ Qual Saf 2011;20(5):396. https://pmc.ncbi.nlm.nih.gov/articles/PMC3252590/ (R)
3. Westbrook J, et al. Is independent double-checking superior to single-checking ...? BMJ Qual Saf 2026, doi 10.1136/bmjqs-2025-019743. https://api.crossref.org/works/10.1136/bmjqs-2025-019743 (R, abstract only)
4. Lange S. Master's thesis, Universität Würzburg, 2023. https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (R: PDF p.45, 57, 61, 63)
5. 14 CFR 147.13. https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-14?part=147&section=147.13 (R)
6. FAA AC 147-3C (3/22/22). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_147-3C.pdf (R: PDF p.22)
7. FAA Order 8900.2C (6/26/18; cancelled 2025-03-10, Source 22). https://www.faa.gov/documentLibrary/media/Order/FAA_Order_8900.2C.pdf (R: PDF p.32, 92, 95, 96)
8. FAA AC 21-38 (7/5/94; listed as cancelled, Source 23). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_21-38.pdf (R: PDF p.3)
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
19. Bland JM, Altman DG. Multiple significance tests: the Bonferroni method. BMJ 1995;310(6973):170, PMID 7833759. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=7833759 (citation confirmed 2026-12-04; text not read)
20. Seeed Studio 27W USB-C PD Power Supply. https://www.seeedstudio.com/27W-USB-C-PD-Power-Supply-Black-US-Version-p-5812.html (R, WebFetch)
21. Scout-read and not re-read (S): 14 CFR 147.19, 147.23 and 43.5; AC 147-3B App 6; FAA-S-ACS-1 Appendix 2 (URLs in the cycle-2 scout answers for this item).
22. FAA, Order 8900.2C document information (Cancelled; date cancelled 2025-03-10). https://www.faa.gov/regulations_policies/orders_notices/index.cfm/go/document.information/documentID/1033969 (R, fixer 2026-12-04)
23. FAA, AC 21-38 document information (Cancelled; issued 1994-07-05). https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/74361 (R, fixer)
24. FAA AC 147-3B (cancelled by AC 147-3C). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_147-3B.pdf (R: PDF p.41, glossary)
25. 29 CFR 1910.1200(f)(9). https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-29?part=1910&section=1910.1200 (R)
26. Raspberry Pi documentation, rpicam-vid and its options. https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/accessories/camera/rpicam-vid.adoc (R: lines 89-98) and .../rpicam-options-vid.adoc (R: line 65)
27. zxing-cpp README, Supported Formats. https://raw.githubusercontent.com/zxing-cpp/zxing-cpp/master/README.md (R)
