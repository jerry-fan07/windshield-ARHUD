# Cycle 4: live attribution scored, value-weighted evidence, route-C CAD and measurement harnesses, and honest misses in both designs

Date: 2026-12-05. Run in the split form of CYCLE.md. Before planning, a rule review adopted P12-P16, all as modified
(`cycles/c004/rule-review.md`), and the orchestrator applied their CYCLE.md, BRIEF and workflow text. Then came
`plan.workflow.js` (8 items, including the LoFi builder slot under P1), eight concurrent `item.workflow.js` runs
(worker, three red-team lenses, fixer), and seven side lanes through the same item workflow. All fifteen landed before
this integration.

The scored tree is `6589719` plus this integration's changes: the three `cycles/c004/patches/` (two in `eval/score.py`,
one in `calc/metrics.py`), the P14(b) acceptance test in `calc/test_read_sets.py`, `research/INDEX.md`, and the
regenerated `eval/` outputs (sims, `replay_<tier>.json`, scorecard, history, dashboard). Inputs:
`cycles/c004/plan.json`, `results.json`, `side_lanes.json`, `runs.json`, `orchestrator_notes.md` (notes 1-16),
`patches/README.md` and the item reports. Items were diffed by owned files against `base_ref` 804270f (note 16). The
integrator made no web search and touched nothing under `cycles/c005/` (the concurrent cycle-5 rule review).

## Summary

- **Scores: LoFi 62.6 -> 60.9, HiFi 61.0 -> 58.4. Both are honest regressions** (Rule 4). Claimed 88.9 -> 85.5 and
  92.0 -> 89.5. Evidence 48.5% -> 52.5% and 47.4% -> 47.2%, across a **P13 series break** (re-base on the cycle-3
  designs: 52.0% / 49.2%). The replay value for R-AI-7, unscored, is **LoFi 12.99/h [12.34, 13.53]** and **HiFi
  11.50/h [11.07, 11.89]** against targets of 10 and 5.
- **The AI rows now score live step attribution (P4b), not the oracle step.**
  - The switch and the pre-cue lower bound cost about -2.7 LoFi and -3.0 HiFi.
  - The live attributor II recovers +0.4 / +0.9; HiFi wrong_object lost falls 307 -> 175 of 1,044.
  - A derived asr_ok_over_spec adds +1.2 to LoFi.
  - R-AI-4, -5 and -8 are now performance gaps in both tiers, not evidence gaps.
  - The headline assumes 0 voice false accepts per hour; at 10/h cycle 3 measured LoFi R-AI-4 0.667 -> 0.579 and HiFi
    0.759 -> 0.514.
- **The grader closed four levers.**
  - P12: no MEASURED token or `build/` / `measurements/` path anywhere in the z87 chain.
  - P13: value-weighted summed subtrees, which close the tiny-pad lever.
  - P14: one summand predicate, upper-case BOM tags, and a wear-gate hash bound to part identity.
  - P15 with STRICT_DERIVED: UNVERIFIED naming an ASSUMED input grades 0. On honest designs only P13 moves a number.
- **The designers kept their misses.**
  - LoFi rev 1.3 declares the OCR crop rule, but on an ASSUMED 264 ms detect, so R-AI-1 is 664 ms against 600.
  - Q4 is ruled: `safety.retained` is false, and R-SAF-4 is now a sourced fail.
  - A derived step delay moves the replay 13.89 -> 12.99/h.
  - HiFi rev 2.1 brings R-DSP-7 0.504 -> 0.301 deg (a 0.001 deg miss), but its evidence halves because the MTP terms
    are honestly ASSUMED.
  - Neither BOM changed materially: LoFi $952.44 (worst case $984.27), HiFi $8,618.90.
- **LoFi build track: two "Not ready" entries retired.**
  - The route-C carrier, lid and strap-clip CAD with dimension tests, STL notes and the wiring list (builder slot).
  - The M1 / M3 / M4 harnesses (side lane).
  - The drawing exposed a **known optimistic scored leaf**: the printed parts estimate 25.97 g against the ASSUMED 8 g
    `mass.head.carrier`. It is logged for the cycle-5 LoFi designer (B-76(1)); the integrator does not edit `designs/`.
- **Other lanes, none of which moves a score:**
  - P16-1 replay tooling, with a corpus manifest and the scorecard line.
  - Opt-in engine gates; none passes P16 5(a) and item 8, so none is adopted.
  - A load-time guard on procedure text.
  - The pilot labelled-session scorer.
  - An EgoOops second replay.
  - A real-image OCR gap study.
  - LoFi order kill facts: none kills the order, but two order-day substitutions would break $1,000 (B-100).
- **Integration.**
  - The three `eval/` and `calc/` patches were applied, and the P14(b) acceptance test was added. pytest: 1,409 passed,
    0 failed. Nothing was reverted.
  - The backlog gains B-92 to B-108; Done gains the cycle-4 rows; B-53 now points to `cycle/refused_hosts.txt`.

## Items

Verdict counts are the fixer's final counts over the three red-team lenses (confirmed / refuted / unverifiable).
Quality is the item workflow's 1-5 rating. Per orchestrator note 16, each item was diffed by its owned files against
`base_ref` 804270f: WIP snapshot commits swept some items' files into other lanes' commits (named in the reports).

### lofi-route-c-cad (builder slot, B-8 CAD part): done, quality 4, verdicts 58 / 2 / 10

- **What changed.** New `build/lofi/cad/` and `build/lofi/wiring/`.
  - build123d parts: the route-C carrier (CM3 capture pocket on a 10 deg wedge, Tx-board pocket, ribbon channel and
    guard, cable saddle, 2-prong tab for the TELESIN 3-prong mount), a snap lid and two strap clips. Every constant
    sits in `lofi_params.py` with a provenance string; each ASSUMED one names its M-id.
  - `lofi_carrier.py --out DIR` writes STL (and STEP) plus a manifest that starts with DRYRUN; it refuses repository
    and `measurements/` paths. STL notes in `build/lofi/cad/README.md`.
  - `lofi_wiring.py`: the C1-C5 connection list plus the G2 BLE link and the Chums cord, a text diagram and Graphviz
    DOT. 32 tests, none needing hardware.
- **Fixes after review.** All three majors held and were fixed:
  - the lens axis now sits on the pivot line (it was 22.35 mm off);
  - the CM3 rear relief covers the 3.76 mm connector projection;
  - a printed guard covers the ribbon's U-turn.
  Also: clip and tab-root values tagged ASSUMED, the Cat6 OD CONFLICT recorded, pivot clearance 0.10, print settings
  naming the BOM's filament, stronger tests.
- **Known optimistic leaf (orchestrator note 13).** The head-worn printed parts estimate **25.97 g** (DRYRUN; ceiling
  27.28 g) against the ASSUMED 8 g `mass.head.carrier` in `designs/lofi/params.yaml`. The leaf may not cite `build/`
  (P1), so the drawing cannot move the grade, and lofi-rev1-3 did not touch the carrier (the plan forbade it). The
  integrator does not edit `designs/`. It is an open issue below and the acceptance of B-76(1) for the cycle-5 LoFi
  designer.
- **Acceptance:** met. Retires STATE.md "Not ready: route-C carrier, strap mount and cable-clip CAD, STL notes and
  wiring diagram". The phone leg of bring-up stays with B-11.
- Report: [cycles/c004/lofi-route-c-cad.md](c004/lofi-route-c-cad.md)

### grading-rules-c4 (analyst, P12 + P13 + P14 analyst half + P15 + STRICT_DERIVED, B-75 / B-46 / B-79 parts): done, quality 4, verdicts 41 / 4 / 5

- **What changed** (`calc/metrics.py`, `calc/sources.py`, `calc/weargate.py`, the calc tests, `designs/README.md`):
  - **P12:** a MEASURED token, or a path starting `measurements/` or `build/`, anywhere in the safety.z87 chain hard-
    fails R-SAF-1 "(P12)" and is a lint ERROR; hops are followed to MAX_HOPS + 1 record hops; P5 condition 3 is gone.
  - **P13:** each summed subtree (latency.fast, latency.vlm, mass.head, power.items) is one value-weighted entry S.*
    with SUBTREE_FLOOR 0.05 (ASSUMED grader policy); a negative summand or T = 0 gives 0 and a lint ERROR.
  - **P14 (a), (c), (d), (e), analyst part of (b):** one `is_summand` predicate; R-SNS-5 graded by the first counted
    entry; an extra key beside `v` is an ERROR; BOM tags only as upper-case whole words; the wear-gate hash binds part
    identity, frozen from the first wear-gate.yaml.
  - **P15 + STRICT_DERIVED = True:** UNVERIFIED grades min(0.5, lowest named input), 0 if it says ASSUMED; the
    true/false form; `backs:`; code and config are not named inputs.
  - The B-75 kind lint and the B-79 parts.
- **Fixes after review.** All 13 issues in owned files fixed, including both majors: the P12 log-path and hop
  bypasses, which passed z87 at honest score under the worker code and now hard-fail; and the P15(b) ai.policy check
  through a data hop. Also a runtime division by zero, P15(c) for BOM cells, partial tag words, the wear-gate hash
  file binding and two design-coupled tests.
- **Effect** (1eccb8a base designs, 100 runs, the item's private run): P13 alone LoFi 62.6 / 88.9 / 48.5% (10/66) ->
  63.0 / 88.9 / 52.1% (10/45); HiFi 60.8 / 91.6 / 47.4% (8/78) -> 60.7 / 91.6 / 49.2% (8/55). P12, P14 and P15 leave
  the honest scores unchanged; the flip moves only model.yaml `inject_p` 0.5 -> 0, outside sim_model_grade.
- **Acceptance:** met. The P14(b) None-entries half was handed over as an exact patch; the integrator applied it
  (Rule changes C).
- Report: [cycles/c004/grading-rules-c4.md](c004/grading-rules-c4.md)

### sim-p4b-switch-c4 (engineer, B-74 + B-84 part + B-28 patch): done, quality 4, verdicts 53 / 1 / 5

- **What changed** (`assistant/sim/run.py`, `perception.py`, `model.yaml`, `reads.py`, `live_run.py`, tests):
  - (1) P14(b)/(a): Perception builds tool kinds and ranges only from the entries `calc.metrics.connected_tools`
    counts; `_sum_ms` uses `is_summand`. Honest sims byte-identical.
  - (2) **The P4b switch:** `run.STEP_TAG = "live"` is the scored mode; oracle is asked for by name.
    `sim_<tier>.json` carries the step tag, both modes and the bg sweep.
  - (3) The score_run pre-cue lower bound: a CUE counts only if `s.start <= a.t <= lead`.
  - New model constant `bg_read_per_min` 0.5/min ASSUMED (sim_model_grade 4/15 -> 4/16).
  - `asr_ok_over_spec` 0.5 ASSUMED -> 0.75 derived (grade 0 -> 0.5; sim_model_grade 4.5/16 = 0.281).
- **Fixes after review.** 13 of 15 problems fixed, all grade-neutral: an oracle-headline write lever
  (`--step-tag oracle` wrote the scored file; now `run.out_name` writes `sim_<tier>.json` only for the scored tag);
  the unnamed 0/h scored voice false-accept rate (now `live_run.SCORED_FALSE_ACCEPT_PER_HOUR`, named in the sim
  json); the asr_ok_in_spec premise; a dead bg-rate fallback; stale docstrings. The worker's acceptance figures were
  corrected: oracle R-AI-8 0.719 / 0.859 at the switch-plus-bound state, **0.753 / 0.859** final; final live R-AI-8
  **0.582 / 0.706**.
- **Effect** (300 runs, seed 7, 1eccb8a base): switch + bound LoFi 62.6 -> 59.9, HiFi 61.0 -> 58.0 (an honest
  regression, Rule 4); final with asr 0.75: LoFi 61.1 / 85.8, HiFi 58.2 / 86.5. About 3/4 of LoFi's asr gain rides on
  the ASK-compliance rule (ask_probability_matching .471 -> .478 vs current_rule .673 -> .704; B-28 / P4c).
- **The scored live headline assumes 0 voice false accepts per hour** (`sim_<tier>.json` `false_accept_per_hour`).
  At 10/h the cycle-3 sweep gave LoFi R-AI-4 0.667 -> 0.579 and HiFi 0.759 -> 0.514. B-51 measures it.
- **Acceptance:** met with the corrected figures. The P14(a) latency floor was not applied: it amends adopted rule
  text, so it is a rule question (B-98).
- Report: [cycles/c004/sim-p4b-switch-c4.md](c004/sim-p4b-switch-c4.md)

### lofi-rev1-3 (designer-lofi, B-76): done, quality 4, verdicts 51 / 4 / 10

- **What changed** (`designs/lofi/*`, `data/lofi-parts.yaml`, new `data/lofi-rev1-3.yaml`):
  - P12 text: the M26 row targets "wear gate (user record)", the R-SAF-1 rows name "maker page (user host
    decision)", and section 6a says the marking read can only lower safety.z87.
  - **Q4 ruled, route (b):** `safety.retained` false with a derived src naming the cycle-3 ruling (R-SAF-4 now a
    sourced fail; the OG110AF is unretained). No cord: MCR's as-worn statement is on refused hosts.
  - B-57(5) OCR crop rule: a DB text detector on a 768 x 768 central window (Qengineering ncnn port), with a new
    `latency.fast.crop_localise` leaf (ASSUMED) and `ocr_detect` 183 -> 264 ms ASSUMED, because the README timing
    states no input size. **R-AI-1 is now 664 ms against 600: an honest miss** (credit 0.95).
  - `ai.channels.step.delay_s` 4.07 s derived (SigmaCollab end-state benchmark at the 5 s poll), replacing the
    simulator's 15.5 s ASSUMED stand-in; `zone.fp_per_min` ASSUMED (the Kinect record is another class); max_jump
    and well_evidence_frac declared at the engine defaults with the reason no source applies.
  - `audio.asr_engine` names Vosk small-en-us-0.15 on the Pi; the zone check's site is stated.
  - TELESIN strap kept (no lighter qualifying strap). BOM unchanged: $952.44, worst case $984.27.
- **Fixes after review.** All 30 problems held and were fixed; three are the honest regressions above. Text fixes:
  fp16, the SigmaCollab dialog context, a crop offset for aim tolerance, one box per pass, a resident detector process,
  one image per call for zone and step, the G2 A re-read.
- **Effect** (the item's frozen 1eccb8a runs): LoFi 62.6 / 88.9 / 48.5% -> 61.6 / 87.7 / 47.4% (-1.005: R-SAF-4
  -0.269, R-AI-1 -0.390, R-AI-4..8 -0.348).
- **Acceptance:** met (the item's table). The lighter carrier (B-76(1)) was out of scope this cycle.
- Report: [cycles/c004/lofi-rev1-3.md](c004/lofi-rev1-3.md)

### hifi-rev2-1 (designer-hifi, B-77): done, quality 4, verdicts 47 / 4 / 9

- **What changed** (`designs/hifi/*`, `data/hifi-parts.yaml`):
  - R-DSP-7 rebuilt for a late-warp chain with a constant-acceleration predictor: 0.504 -> **0.301 deg** (target
    0.3; a 0.001 deg miss, credit 0.9993). Its evidence falls 0.50 -> 0.25: the MTP buffered frame and warp lead and
    the OCR scale are now tagged ASSUMED (P15(e)).
  - GOGGLE-MARK (FM-1's marking step, a user wear-gate record under P12) and FM-15 defined.
  - IMX378 AF priced $79.99 from a search extract (UNVERIFIED, grade 0.5); the line no longer grades 0.
  - Section 6 budget with pose error at 0 / 50 / 100 mm; Plan O (ARM-101 kit fallback) costed.
  - BOM $8,618.90; conflicts-high $9,609.46; landed $9,267.90.
- **Fixes after review.** Every problem accepted except the Monado line renumbering. The lateral pose lever moved
  R-DSP-7 from the worker's 0.297 (a pass) to the honest 0.301; Plan O re-scored with the image at 3 m and
  colour-sequential emission (55.9 / 84.9 / 47.2%, not the worker's 59.7).
- **Effect** (b379848 frozen runs): rev 2 58.8 / labelled base 58.0 -> 58.1 / 89.0 / 47.2%.
- **Acceptance:** met for the design points; HiFi is still not build-triggered (BOM line 2, the driver-board proxy).
- Report: [cycles/c004/hifi-rev2-1.md](c004/hifi-rev2-1.md)

### live-attribution-ii (engineer, B-83): done, quality 4, verdicts 18 / 0 / 2

- **What changed** (`assistant/live/`, `data/live-attribution-ii.yaml`, tests): a 'late' resync (a 'next' after a
  label-driven move confirms it) with the fixer's neighbour-lookalike guard; a camera display history with settle_s
  10 s ASSUMED; a plate-map counter of its own (WELL_MAX_SKIP 1 ASSUMED, far jumps need two dispenses); detail answers
  routed by 'what', unconfirmed steps first.
- **Fixes after review.** The resync guard missed neighbour-lookalike pairs; the plate-map counter desynced for good
  after a far wrong well; detail answers went to a confirmed step; srcs called assumptions derived. Rule (b)'s
  stale-display false alarms are now documented, pinned in tests and costed at +0.10 / +0.15 FA/h under an ASSUMED
  re-read rate; the simulator does not model them (B-94).
- **Effect** (300 runs, seed 7, bg 0.5): HiFi wrong_object lost 307 -> 175 of 1,044; LoFi 242 -> 206. Scored at 100
  runs on a private copy: LoFi 60.3 / 84.8 -> 60.7 / 85.6, HiFi 57.9 / 86.3 -> 58.8 / 88.0.
- **Planner decisions left open** (orchestrator note 14; B-95): keep or restrict rule (b); keep 'late' or switch to the
  literal 'next' (HiFi background-0 R-AI-4 0.862 at seed 7).
- **Acceptance:** met; the "FA/h up <= 0.02" bound holds only vacuously for rule (b), as the report says.
- Report: [cycles/c004/live-attribution-ii.md](c004/live-attribution-ii.md)

### replay-r-ai-7 (engineer, P16-1, B-81 part): done, quality 4, verdicts 17 / 5 / 0

- **What changed** (`assistant/replay/`): `captaincook.py --score-json` (P16 items 1-2) writes
  `replay_<tier>.json` with replay_asks_per_hour = max over f in {design fp, 0} of (A_f / S) x R (S 2,432, R 20.78/h),
  a 95% interval, the design fingerprint, the step-delay rule and the code state; a hashing corpus loader with
  `corpus_manifest.json` (sha256 of the 29 parsed files at a8a920a); fails closed. The eval/score.py line was handed
  over as a patch (Rule changes C).
- **Fixes after review.** All five refuted points: a stale file on seed refusal, a brittle scorer test, a hidden
  rule-iii delay fallback, the README commit claim, a wrong shared-tree explanation. The fixer also re-tightened the
  import guard, stopped `--code-state` from replacing the git state, and added the design fingerprint.
- **Values:** at HEAD designs LoFi 13.89/h [13.38, 14.32], HiFi 11.50/h [11.07, 11.89]. No score moves.
- **Acceptance:** met. P16-2 (the switch) is due at the cycle-5 integration (B-92).
- Report: [cycles/c004/replay-r-ai-7.md](c004/replay-r-ai-7.md)

### engine-real-timeline-gates (engineer, B-80): done, quality 4, verdicts 57 / 3 / 2

- **What changed** (`assistant/engine.py`, new `assistant/replay/dag_gate.py`, new `data/engine-gates.yaml`):
  opt-in `GateOptions` (step-ASK deferral, a DAG gate, a session-end gate); defaults byte-identical in the simulator and
  the replay. LoFi `lofi_defer_s` re-derived for rev 1.3: 7.586 s (UNVERIFIED; the 1eccb8a value 19.016 s kept).
- **Fixes after review.** Withdrew the refuted "dag is not lost detection" narrative and added a leak-free baseline;
  disclosed that the replay deferral cut is an upper bound under constant-delay feeds (HiFi defer 6.58/h, not 4.31, at
  a 22.4 s true delay); added the deferral's Order Error cost and its simulator effect (HiFi WL-1 omit_seal protected
  0.739 -> 0); re-cited the DAG scope; dag_gate fails closed on the corpus manifest.
- **Result:** **no opt-in passes P16 5(a) and item 8**, so none is adopted; every mode fails the fp-sweep
  monotonicity check. The remainder is B-102.
- **Acceptance:** partly met (the target of design-feed false ASKs below R-AI-7 is not reached by any adoptable mode).
- Report: [cycles/c004/engine-real-timeline-gates.md](c004/engine-real-timeline-gates.md)

## Side lanes

Seven side lanes ran through the same item workflow (worker, three lenses, fixer) outside the plan. All landed before
this integration, all at quality 4. None changes a score. (The `ppocr-procedure-strings-bench` lane that orchestrator
note 8 names had already landed in cycle 3, `069948b`, and is folded into `cycles/cycle-003.md`; it is not a cycle-4
lane.)

### lofi-order-killfacts (researcher, B-53(1) research, B-67 part): verdicts 17 / 5 / 6

- Order-day kill facts for the LoFi kit (`data/lofi-order-risks.yaml`, `research/lofi-order-risks.md`). **Nothing kills
  the order:** (A) unknown, (B) go, (C) unknown for line 6 only, (D) go for purchase.
- Budget risk (orchestrator note 11): a fitted USB BLE dongle (the M1 shared-radio cut) puts the 5b worst case at
  $1,006.49-1,015.26, and the up-to-10 m Arducam kit (if U6248 is not the CM3 kit) at $1,014.52. Neither is in the
  order, so no score moves; B-100 asks the LoFi designer for a cut that keeps either case <= $1,000.
- Fixes: the account precondition, the Z87.1-2025 quote, the g2flash quote, the SEI fee unit, the M3 VCM check
  (driver 'dw9807'); M1 now runs worn with the camera streaming.
- **Ruling on acceptance (4)** (orchestrator note 10): two scouts retried B-53 refused hosts before
  `cycle/refused_hosts.txt` existed. That is a process gap, closed by the list and the BRIEF / item.workflow change, not
  an item failure.
- Report: [cycles/c004/lofi-order-killfacts.md](c004/lofi-order-killfacts.md)

### lofi-m1-m3-harness (builder, B-86): verdicts 38 / 8 / 5

- `build/lofi/measure/`: the M1 probe (cue-size POSTs at set queue intervals; non-DRYRUN only with `--unit-id` on a
  Pi 5) and analyser on both time bases, the M3 frame-drop counter, the M4 engine-step timer (cue render and guard
  included), and a stdlib `--ws-raw` logger for the gateway's raw-packet channel. 37 tests; every record DRYRUN.
- Fixes: a write model derived from the gateway code, width-coded anchors for non-contiguous exports, guards for
  ripple, missed events, truncation and debounce, the M3 run margin and transfer-backs rule.
- Retires STATE.md "Not ready: M1/M3 timing harnesses".
- **Ruling (its issue 6):** an M4 compute-time record from replayed simulator sessions may **not** lose DRYRUN. CYCLE.md
  "Dry runs are not measurements": a record that times the engine on replayed, simulated sessions measures no unit in
  the field; M4 becomes non-DRYRUN only on the Pi 5 with `--unit-id` and real session input.
- Report: [cycles/c004/lofi-m1-m3-harness.md](c004/lofi-m1-m3-harness.md)

### guard-procedure-text (engineer, B-62 part): verdicts 49 / 2 / 5; done = false (part)

- `procedure.validate()` runs `guard.check` on the title, step names and every string in a step's check dicts (except
  src, *_src and note), per field and joined per step; `load()` raises `ProcedureTextError` with the rule ids. A step
  named "RII closed - aircraft airworthy" fails load; all committed and replay procedures load.
- New guard rule `b.person_closed_rii` (59 -> 60 rules; 14 CFR 121.371 and 121.380, eCFR 2026-12-02); the fixer closed
  13 bypasses (sign and stamp verbs). Sims byte-identical for both tiers.
- Part 3 (the per-line ASK exemption) needs `build/lofi/tests/test_lofi_render.py`, which the lane did not own, so it
  stays in B-62 (a) with (b), the engine's read-text span.
- Report: [cycles/c004/guard-procedure-text.md](c004/guard-procedure-text.md)

### pilot-session-scorer (engineer, B-47): verdicts 12 / 2 / 3

- `assistant/pilot/` scorer b47-1.1 per `research/pilot-protocol.md` 7.1, 5.3 and 5.4. A real pilot can no longer
  lower R-AI-6 or raise recall through labels alone or missing records; no claim from DRYRUN input or the ASSUMED
  planning rho; R-AI-8 uses protocol 7.1's fallback; p_notice per seed.
- Reproduces the simulator exactly on the 1eccb8a snapshot and within 0.0033 on the shared tree. No score change.
- Report: [cycles/c004/pilot-session-scorer.md](c004/pilot-session-scorer.md)

### sim-model-constants-c4 (researcher, B-28 / B-31 / B-50 research parts): verdicts 9 / 4 / 1

- Proposes f_still 0.5 -> 0.84 with the src kept **ASSUMED** (whether read frames are stiller than the whole Wrench
  task is not established), plus text-only notes; nothing applied (model.yaml belonged to the simulator item).
- Found that the per-frame blur model saturates the k-of-n vote, so f_still is inert; specified a per-event still /
  moving draw (preview at 0.84: LoFi R-AI-5 and R-AI-8 about -0.03). B-105.
- **Ruling (its open question 1):** keep f_still ASSUMED, as the fixer advises (P15(e)); the derived alternative is not
  adopted.
- Report: [cycles/c004/sim-model-constants-c4.md](c004/sim-model-constants-c4.md)

### egooops-lab-replay (engineer, B-81 EgoOops part): verdicts 22 / 2 / 1

- `assistant/replay/egooops.py` and `EGOOOPS.md` (DRYRUN, unscored): a second real-timeline replay on EgoOops lab
  recordings (CC BY-SA 4.0). Oracle 2.90 false ASKs/h; design feed LoFi 24.69 / HiFi 45.87/h; a P16-like per-step
  reading 15.60 / 16.07/h. Most HiFi false ASKs (238 of 286) come before the step's delayed report arrives.
- A new test guards that no `designs/`, `assistant/sim/` or engine file cites the corpus (no tuning on it).
- EGOOOPS.md must be regenerated at the integrated commit (B-106); the fetch-pinning question is B-99(d).
- Report: [cycles/c004/egooops-lab-replay.md](c004/egooops-lab-replay.md)

### real-image-ocr-gap (builder, B-52 / B-64 parts): verdicts 47 / 5 / 3

- `bench/realtext.py` and `bench/REALTEXT.md`: PP-OCR on ICDAR 2015 incidental-text crops (285 vertical or rotated
  quads excluded). v5m any-wrong 0.235 for caps / digits, 0.355 for mixed case, 0.278 for all words; a read-rate
  ceiling fit (pmax 0.76-0.78). Proposed srcs for misread_base and ocr_min_px stay ASSUMED with brackets.
- No score change (no model or design changed). B-29 takes the ceiling term; B-64 the remainder.
- Report: [cycles/c004/real-image-ocr-gap.md](c004/real-image-ocr-gap.md)

## Scores

| Tier | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| LoFi before (history line, cycle 3) | 62.6 | 88.9 | 48.5% (10/66 at 1.0) | none | $952 |
| LoFi, cycle-4 rules, simulator and attributor on the cycle-3 design | 62.0 | 86.7 | 52.0% (10/46) | none | $952 |
| LoFi after | **60.9** | 85.5 | 52.5% (10/46) | none | $952 |
| HiFi before (history line, cycle 3) | 61.0 | 92.0 | 47.4% (8/78) | none | $8,624 |
| HiFi, cycle-4 rules, simulator and attributor on the cycle-3 design | 59.0 | 88.2 | 49.2% (8/56) | none | $8,624 |
| HiFi after | **58.4** | 89.5 | 47.2% (8/56) | none | $8,619 |

**Method.**
- `python3 -m pytest -q` on the integrated tree: **1,409 passed, 1 skipped, 0 failed** (1,408 before the three patches
  and the new P14(b) test). No file was reverted.
- `python3 -m calc.sources`: 0 errors, 1 WARN (model.yaml `inject_p`, the expected STRICT_DERIVED one), 749 records.
- `research/make_index.py`; `assistant.sim.run --runs 300` (seed 7); `assistant.replay.captaincook --score-json` for
  both tiers (the corpus cache was present, so no `--fetch`); `eval.score --cycle 4 --log --quiet` once;
  `eval.export_dashboard`.
- The middle rows: the integrator copied the integrated tree to scratch, restored `designs/{lofi,hifi}/{params.yaml,
  bom.csv}` from `804270f` (the cycle-4 base; no design file changed between the cycle-3 scored commit `8c8aeea` and
  it), and reran the simulator (300 runs, seed 7) and the scorer there. So "rules" below means everything that is not a
  design file: the grader (P12-P15), the scored live mode and the model constants, and the live attributor.
- Row deltas are 100 x weight x credit x confidence / total weight, with confidence = 0.25 + 0.75 x grade, from the
  scorecards' two-decimal grades; each sum is within 0.1 of the scorer. Item-level splits are the items' private runs
  (100 or 300 runs, on the 1eccb8a base), so they overlap and are approximate.
- **Evidence series break (P13).** Each summed subtree is now one value-weighted entry, so the entry count falls
  (LoFi 66 -> 46, HiFi 78 -> 56) and Evidence % rises by the rule alone. Compare 52.5% / 47.2% with the 52.0% / 49.2%
  re-base, not with the cycle-3 48.5% / 47.4%. **The cycle-4 history line is the "P13 series break" row**;
  `eval/history.jsonl` has no note field, so the mark is here and in STATE.md.
- **The scored AI rows assume 0 voice false accepts per hour** (`sim_<tier>.json` `false_accept_per_hour`, ASSUMED).
  At 10/h cycle 3 measured LoFi R-AI-4 0.667 -> 0.579 and HiFi 0.759 -> 0.514.
- The wear gate is closed in both tiers (no `build/<tier>/safety/wear-gate.yaml`). It is unscored.

**R-AI-7 and the real-timeline replay (P16; DRYRUN, unscored this cycle).** The scorecard's R-AI-7 rows now end with
the replay value:

| Tier | Scored R-AI-7 (simulator) | Target | replay_asks_per_hour, 95% interval | Binding f |
|---|---|---|---|---|
| LoFi | 3.77/h | <= 10 | **12.99/h [12.34, 13.53]** | 0 (A_0 1,520 of S 2,432) |
| HiFi | 4.38/h | <= 5 | **11.50/h [11.07, 11.89]** | 0 (A_0 1,346) |

Both exceed their targets. LoFi moved from 13.89/h at the cycle-3 designs because rev 1.3 declares
`ai.channels.step.delay_s` 4.07 s (the replay used an ASSUMED 15.5 s stand-in); the item-8 paired guard passes
(Integrator rulings 4). HiFi rev 2.1 leaves it unchanged. Missing Step before-commit (variant D, n 283): LoFi 0.477
(f 1.96) / 0.498 (f 0); HiFi 0.611 / 0.615. It becomes scored with P16-2 at the cycle-5 integration (never later than
cycle 6): at these designs and grades that costs about LoFi -0.3 (credit 0.85) and HiFi -0.6 (credit 0.57) (B-92).

### LoFi: -1.7 score, -3.4 claimed, evidence +4.0 points (honest regression)

- **Rules, simulator and attributor: -0.6 score, -2.2 claimed, evidence +3.5 points (series break).**
  - Simulated rows R-AI-4..8: -0.97 score, -2.33 claimed. Live attribution is now scored (P4b): recall 0.813 -> 0.716
    (credit 0.92), before-commit 0.694 -> 0.576 (0.94), FA/h 0.91 -> 1.20, asks/h 3.56 -> 3.77, protected 0.719 ->
    0.598 (0.74). Oracle at the same state: 0.829 / 0.726 / 0.91 / 3.76 / 0.753 (asr_ok_over_spec 0.75 raised it).
    Grade 0.35 -> 0.36 (model 0.267 -> 0.281). Item split: switch + bound about -2.7, asr_ok_over_spec +1.2 (3/4 of it
    through the ASK-compliance rule, B-28), live-attribution-ii +0.4.
  - P13 on the other rows: +0.46. R-AI-1 +0.27 (grade 0.44 -> 0.55), R-WER-2 +0.12 (0.42 -> 0.47), R-WER-1 +0.07
    (0.38 -> 0.46). The item's own P13 figure on the base designs is +0.4.
  - P12, P14, P15 and the P14(b) patch: 0.
- **Rev 1.3: -1.1 score, -1.2 claimed, evidence +0.5 points.** All three moves are honest regressions (Rule 4).
  - R-AI-1 -0.73 score, -0.16 claimed: 583 -> 664 ms against 600 (credit 0.95), grade 0.55 -> 0.28; the ASSUMED
    264 ms detect is now the largest summand of latency.fast.
  - R-SAF-4 -0.27 score, -1.08 claimed: `safety.retained` false (Q4 ruling); credit 1 -> 0, evidence 0 -> 0.5 (a
    sourced fail replaces an ASSUMED pass).
  - Simulated rows -0.21: grade 0.36 -> 0.35 (zone.fp_per_min ASSUMED against step.delay_s derived). The values are
    identical: the simulator's LoFi summary is the same at step delay 15.5 s and 4.07 s at 300 runs, seed 7.
- **Still failing** (credit < 1): R-SNS-5 (0; no connected tool), R-SAF-2 (0; sourced), R-WER-3 (0), R-SAF-4 (0; new),
  R-WER-1 (0.26; 219 g, and the carrier leaf is known optimistic), R-SNS-4 (0.25), R-AI-8 (0.74), R-DSP-6 (0.78),
  R-DSP-2 (0.87), R-AI-4 (0.92), R-AI-5 (0.94), R-AI-1 (0.95).

### HiFi: -2.6 score, -2.5 claimed, evidence -0.2 points (honest regression)

- **Rules, simulator and attributor: -2.0 score, -3.8 claimed, evidence +1.8 points (series break).**
  - Simulated rows: -1.83 score, -3.78 claimed. Live: recall 0.882 -> 0.802 (credit 0.76), before-commit 0.839 ->
    0.732 (0.74), FA/h 0.60 -> 0.89, asks/h 3.70 -> 4.38, protected 0.859 -> 0.747 (0.62). Oracle unchanged at 0.882 /
    0.839 / 0.60 / 3.70 / 0.859 (asr_ok_over_spec does not move HiFi's sim). Grade 0.37 -> 0.38. Item split: switch +
    bound about -3.0, live-attribution-ii +0.9, asr +0.2 (evidence only).
  - P13 on the other rows: about -0.03 (R-AI-1 +0.03, R-WER-1 +0.02, R-AI-2 -0.04, R-WER-2 -0.04); the item's own
    figure is -0.1.
- **Rev 2.1: -0.6 score, +1.3 claimed, evidence -2.0 points.**
  - R-DSP-7 -0.41 score, +1.32 claimed: 0.504 -> 0.301 deg (credit 0.80 -> 0.9993) while its grade halves, 0.50 ->
    0.25, because the MTP buffered frame and warp lead are now honestly ASSUMED (P15(e)). The claimed gain becomes score
    only when FM-5 or the driver-board quote sources the MTP.
  - R-AI-1 -0.22: grade 0.48 -> 0.33 (the OCR scale 1.0 tagged ASSUMED).
  - R-BUD-1 +0.06 (grade 0.69 -> 0.70: the IMX378 AF line priced from an UNVERIFIED extract instead of grading 0).
  - Simulated rows -0.14: grade 0.38 -> 0.37; values unchanged.
- **Still failing:** R-SAF-2 (0), R-WER-1 (0.21; 358 g), R-AI-8 (0.62), R-WER-2 (0.67), R-AI-5 (0.74), R-AI-4 (0.76),
  R-AI-1 (0.78), R-SNS-4 (0.90), R-DSP-7 (0.9993).

**Reading the cycle.** Both tiers fell for honest reasons: the AI rows now score attribution a design can actually do
(P4b), and both designers replaced optimistic leaves with ASSUMED ones and kept the misses (R-AI-1 LoFi, R-DSP-7 HiFi,
R-SAF-4 LoFi). The only rises are P13's evidence re-base, the attributor (+0.4 / +0.9) and one derived model constant.
LoFi still carries one known optimistic leaf (`mass.head.carrier`, Issues left 1).

## Rule changes

Each entry names its source. Score effects are the items' private runs unless the integrator says otherwise; the
integrated effect of all of them together is under Scores.

### A. Orchestrator, before planning (no score effect from the text itself)

Source: `cycles/c004/rule-review.md` "Applied by the orchestrator" and the verdict files
`cycles/c004/rule-review/P12.md` to `P16.md` (all five adopted as modified).

1. `CYCLE.md` Rule 3(4): the audit path list adds `assistant/replay/` and `assistant/engine.py` (P16).
2. `CYCLE.md` "Dry runs are not measurements": the `backs:` binding (P15(c)) and the P15(b) true/false form; "No log
   backs `safety.z87`" rewritten as the P12 chain bar, the user-only marking read, downward-only, and no host retries.
3. `CYCLE.md` new bullets: "Derived and UNVERIFIED srcs (P11(c), P15)" with the integrity-lens duty (P15(e)), and
   "Summed subtrees (P13)" with the review duty on summands carrying >= 25% of the weight (P13 clause 6).
4. `cycle/integrate.workflow.js`: the audit diff adds `assistant/replay/ assistant/engine.py`; step 2 runs the replay
   after the simulator and before the scorer, and logs it next to R-AI-7 (P16).
5. `cycle/BRIEF.md` "Commands": the replay command, `--fetch` once on a fresh machine, "never tune to the 384
   recordings".
6. **Refused hosts** (orchestrator note 10, added during the cycle): `cycle/refused_hosts.txt` (87 hosts the proxy
   refused on 2026-12-05, six more that answer 403 from the site); `cycle/BRIEF.md` and the scout prompt in
   `cycle/item.workflow.js` forbid fetching a listed host (applies to workflows launched after the note). Source:
   c004/lofi-order-killfacts issue 8.

### B. Grader (grading-rules-c4; source `cycles/c004/rule-review/P12.md` to `P15.md`)

1. **P12**: no MEASURED token and no `measurements/` or `build/` path anywhere in the safety.z87 chain (R-SAF-1 hard
   fail "(P12)", lint ERROR); hops followed to MAX_HOPS + 1 record hops; P5 condition 3 deleted. Honest scores
   unchanged.
2. **P13 (evidence series break)**: value-weighted summed subtrees, SUBTREE_FLOOR 0.05 (ASSUMED grader policy).
   Its own effect, on the unchanged base designs: LoFi 62.6 / 88.9 / 48.5% (10/66) -> 63.0 / 88.9 / 52.1% (10/45);
   HiFi 60.8 / 91.6 / 47.4% (8/78) -> 60.7 / 91.6 / 49.2% (8/55) (100 runs; the history line's HiFi 61.0 is the
   300-run value). The entry count falls because each subtree is now one entry.
3. **P14 (a), (c), (d), (e) and the analyst part of (b)**: `is_summand`; R-SNS-5 graded by the first counted entry;
   an extra key beside `v` is an ERROR; BOM tags only as upper-case whole words; the wear-gate hash binds part identity
   (row, record id, name, vendor, z87 values, safety.*), frozen from the first wear-gate.yaml. Honest scores unchanged.
4. **P15 (a)-(d) and STRICT_DERIVED = True** (the flip was pre-approved): only model.yaml `inject_p` moves (0.5 -> 0,
   outside sim_model_grade); it is the one WARN `calc.sources` prints on the integrated tree.
5. **B-79 part** (`params=p` passed to `leaf_grade` in the P5 / P11(b) helpers; the weargate rulings) and the **B-75
   kind lint** (unknown kind, head-worn tool or shipping line, a tool line named by connected_tools). Honest scores
   unchanged.

### C. Applied by the integrator (orchestrator note 5; `cycles/c004/patches/README.md`)

1. `p16-score-replay-line.patch` (replay-r-ai-7): `eval/score.py` `replay_line(tier)` appends "CaptainCook4D replay
   (DRYRUN, unscored): v/h [lo, hi]" to the R-AI-7 row's derivation, or "replay not run" when `replay_<tier>.json` is
   missing, not DRYRUN, for another tier, or its `design.params_raw_sha256` does not match the design. Unscored.
2. `grading-rules-c4-score-docstring.patch`: the P13 and P15 lines in the `eval/score.py` docstring. Text only.
3. `p14b-none-entries.patch` (grading-rules-c4, P14(b) analyst half; lands with sim-p4b-switch-c4's
   `Perception.tool_ranges` change, as the README requires): `calc.metrics.graded()` leaves out (None, not 0.0) the
   leaves of an uncounted connected_tools entry, a later entry of an already counted record, and a counted entry's
   non-covering `range.<kind>`. The integrator added the acceptance test the patch named,
   `calc/test_read_sets.py::test_p14_b_uncounted_entries_are_none` (it fails on the unpatched code and passes with
   the patch), and aligned the `connected_tools()` docstring, which still said "at grade 0". Honest evidence and set
   grades are identical before and after (LoFi 0.5253 / 46 entries, HiFi 0.4719 / 56; checked on the integrated
   designs); `test_uncounted_tool_entries_raise_nothing` stays green.

### D. Simulator (sim-p4b-switch-c4; Rule 3; source `cycles/c003/rule-review/P4.md`, P14.md)

1. Rule 3 (1) **P14(b)/(a)**: tool kinds and ranges only from counted entries; `_sum_ms` uses `is_summand`. Sims
   byte-identical.
2. Rule 3 (2) **P4b switch**: `run.STEP_TAG = "live"` is scored (pre-approved in cycle 3). Honest regression at 300
   runs with (3): LoFi 62.6 -> 59.9, HiFi 61.0 -> 58.0 (cycle-3 estimate -2.6 / -2.8). It used the 4-file patch of
   `cycles/c003/live-step-attribution.md`, which adds a new sim read with a default to `assistant/sim/reads.py`:
   `("ai.policy.label_matcher", LIT("exact"), None)` (the default is
   `data/live-attribution.yaml#live-attributor-policy.matcher_default`); evidence entries LoFi 10/66 -> 10/67, HiFi
   8/78 -> 8/79 before P13. Source: `cycles/c003/rule-review/P4.md`, c004/sim-p4b-switch-c4 Rule changes 2.
3. Rule 3 (3) **score_run pre-cue lower bound** (`s.start <= a.t <= lead`). Oracle R-AI-8 unchanged by it (0.719 /
   0.859 at the switch state; 0.753 / 0.859 final, oracle cued_only_before_step_start 0); live R-AI-8 0.565 / 0.750 ->
   0.541 / 0.706 at the switch state, 0.582 / 0.706 final.
4. Model constant added: **bg_read_per_min** 0.5/min per setting, ASSUMED (P4b 3); sim_model_grade 4/15 -> 4/16.
5. Model constant changed: **asr_ok_over_spec** 0.5 ASSUMED -> 0.75 derived (grade 0 -> 0.5; sim_model_grade 0.281).
   LoFi 60.2 / 84.5 -> 61.3 / 86.1 at 100 runs; HiFi sim byte-identical (+0.2 evidence only). Source:
   `research/sim-live-constants.md`, `data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023`.
6. Rule 3(4) `run.out_name`: only the scored tag writes `sim_<tier>.json` (closes a +2.7 / +3.0 oracle-headline
   lever). No numeric change.
7. Rule 3(4) named scored default: `live_run.SCORED_FALSE_ACCEPT_PER_HOUR` = 0 voice false accepts per hour, ASSUMED
   (`data/live-attribution.yaml#live-attribution-sweeps.voice_false_accept_per_hour_default`), now printed in the sim
   json. The scored headline rests on it (Scores).
8. `live_run.constants()` reads bg_read_per_min only from model.yaml. Text-only model.yaml blocks (in_view_display,
   assoc_err, cue_lead_frac, p_notice, asr srcs and notes): no value or grade change.
9. Report-only and text-only sim code (Rule 3(4) path, no numeric change, no score effect): `assistant/sim/egress.py`
   runs at `run.STEP_TAG` and writes `step_tag` into its report; `assistant/sim/net_benefit.py` copies the sim's
   `step_tag` into its report; `assistant/sim/untagged.py` docstring names model.yaml bg_read_per_min as the
   background rate. Source: c004/sim-p4b-switch-c4 claims 20 and fixes 8.

### E. Live attributor (live-attribution-ii; glasses code, scored since D2; both tiers)

`assistant/live/attribute.py`: resync 'late' with the fixer's guard; display history with settle_s 10 s ASSUMED;
a plate-map counter with WELL_MAX_SKIP 1 ASSUMED and two-dispense confirmation of far jumps; detail answers routed by
'what', unconfirmed steps first; a reported-bad detail answer settles its step. Private 100-run effect: LoFi 60.3 /
84.8 -> 60.7 / 85.6, HiFi 57.9 / 86.3 -> 58.8 / 88.0. Source: `data/live-attribution-ii.yaml`, c004/live-attribution-ii.

### F. Replay, engine, procedures and guard

1. **P16-1** (replay-r-ai-7; Rule 3(4) path `assistant/replay/`): `--score-json`, the hashing loader, the new rule input
   `assistant/replay/corpus_manifest.json` (29 sha256 at a8a920a), the design fingerprint, the step-delay-rule field.
   CORPUS_COMMIT, SEED 7, SETTING (lab_bench, ASSUMED), SEVERITY 3 and the false-ASK definition unchanged. No score
   moves. Source: `cycles/c004/rule-review/P16.md`.
2. **B-80 engine opt-ins** (engine-real-timeline-gates; Rule 3(4) path `assistant/engine.py`): `GateOptions`
   (step_ask_defer_s None, gate_mode 'list', end_gate False by default), kw-only `opts` / `preds`, `finish()`,
   `confirm()`; new `assistant/replay/dag_gate.py` (DRYRUN) and `data/engine-gates.yaml` (3 records). Defaults
   reproduce 1eccb8a byte for byte; **no opt-in is adopted** (none passes P16 5(a) and item 8).
3. **Procedure text guard** (guard-procedure-text; Rule 3(4) path `assistant/procedure.py`): `validate()` runs
   `guard.check` on procedure text; no procedure file, step, error key or setting changed; sims byte-identical
   (frozen 1eccb8a snapshot, 100 runs, seed 7: LoFi 62.6 / 88.9, R-AI-4..8 0.813 / 0.707 / 0.97 / 3.5 / 0.729,
   ask_probability_matching recall 0.604; HiFi 60.8 / 91.6, 0.868 / 0.831 / 0.63 / 3.67 / 0.851, recall 0.626;
   every procedure's asks/h unchanged, table in c004/guard-procedure-text).
4. **Safety guard** `assistant/guard.py` (not a Rule 3(4) path): new rule `b.person_closed_rii` (59 -> 60 rules).
   Source: 14 CFR 121.371(a), (c), (d) and 121.380(a)(1), eCFR 2026-12-02.
5. **EgoOops replay files** (egooops-lab-replay; Rule 3(4) path `assistant/replay/`): new unscored `egooops.py`,
   `EGOOOPS.md`, one data record no design reads, and a no-tuning guard test. No score effect; any later use needs its
   own entry plus a non-EgoOops source or a held-out video half (P16 item 7).

### G. Proposed, not applied (sim-model-constants-c4; source `research/sim-model-constants-c4.md`)

1. `f_still` 0.5 -> 0.84 with the src kept ASSUMED (grade 0 -> 0); not applied this cycle (model.yaml belonged to
   sim-p4b-switch-c4); the derived alternative is not adopted (Integrator rulings 3). Inert under today's per-frame
   blur model; it goes live with the per-event draw (B-105).
2. Text only: note additions for `in_view_display`, `assoc_err` and `cue_lead_frac`, and the replacement-measurement
   src text for `bg_read_per_min` (stays ASSUMED). Not applied; B-105.

## Integrator rulings

1. **lofi-order-killfacts acceptance (4):** a process gap, closed by `cycle/refused_hosts.txt`; not an item failure
   (orchestrator note 10).
2. **M4 DRYRUN (lofi-m1-m3-harness issue 6):** a compute-time record from replayed simulator sessions keeps DRYRUN
   (CYCLE.md "Dry runs are not measurements").
3. **f_still (sim-model-constants-c4 open question 1):** stays ASSUMED; the derived alternative is not adopted
   (P15(e); the fixer's advice).
4. **P16 item 8 paired guard for lofi-rev1-3's `ai.channels.step.delay_s`:** the LoFi replay value moves 13.89 ->
   12.99/h, a drop of 0.90, more than the 0.47 half-width, so the guard applies. Missing Step before-commit (variant D)
   goes 0.502 -> 0.498 at f 0 (-0.004, inside the 0.05 limit) and stays 0.477 at f 1.96, and the change replaces an
   ASSUMED stand-in (15.5 s) with a better-sourced input (4.07 s derived). **Item 8: passes.**
5. **Cross-item tests (orchestrator note 12):** (a) the `MEASURED:` literal conflict between
   `test_lofi_bringup.py::test_no_measured_src_in_this_items_files` and `test_lofi_measure.py` was fixed by the
   harness lane (the literal is built at run time); the bring-up test was not rescoped. (b) egooops' `import hashlib`
   passes with replay-r-ai-7's allowance; `test_p16_the_scorer_never_reads_results_md` passes. The full suite is green
   on the integrated tree (Scores, Method).
6. **Planner decisions not taken here** (orchestrator note 14): rule (b) and 'late' vs 'next' go to B-95 for the cycle-5
   planner.

## Issues left

Each is in `backlog.md` under the id given.

1. **Known optimistic scored leaf: LoFi `mass.head.carrier` ASSUMED 8 g against a drawn 25.97 g** (DRYRUN; orchestrator
   note 13; CYCLE.md Rule 4). Not raised this cycle: lofi-rev1-3 was barred from the carrier and the integrator does not
   edit `designs/`. Raising it to the drawn estimate adds about 18 g to R-WER-1 (219 -> about 237 g against 130 g), a
   further honest regression. B-76(1) is the cycle-5 LoFi designer's acceptance.
2. **The scored AI rows assume 0 voice false accepts per hour** (`sim_<tier>.json` `false_accept_per_hour`); at 10/h
   cycle 3 measured LoFi R-AI-4 0.667 -> 0.579 and HiFi 0.759 -> 0.514. B-51 (bench), B-94.
3. **Rule (b)'s stale-display cost is unmodelled** (+0.10 / +0.15 FA/h at an ASSUMED 0.5 re-read rate), and the live
   mode still reads truth for the well 'expected' and the detail verdict. B-94, then B-95 with the planner decisions
   (rule (b); 'late' vs 'next').
4. **R-AI-1 LoFi misses (664 ms against 600)** on an ASSUMED 264 ms detect; `data/g2-display-path.yaml` still sums with
   183 ms. B-76(2), B-48 (M5), B-66.
5. **R-DSP-7 HiFi misses by 0.001 deg** (0.301); the 50 mm layout rule gives 0.298. Its evidence fell to 0.25 because
   the MTP buffered frame is ASSUMED until the driver-board quote. B-77, B-53(5).
6. **P16-2 is due at the cycle-5 integration**; the judge's three rulings and a code fingerprint come first. B-92.
7. **No engine gate option passes P16 5(a) and item 8**; the fp-sweep artefact (spurious recognitions confirming
   steps) is unfixed, so the replay's f = 0 floor stays. B-102.
8. **P4a and the per-design attribution hold** did not fit in the switch item; HiFi "never" is worth R-AI-4/5/8 about
   +0.07-0.09 live. B-93.
9. **Grader remainders and rule questions:** B-75 (unread_leaves INFO, pilot content check, record-chain lint), B-46
   (sensitivity weighting, crediting measured AI rows), B-79 (DEM, clean-step FA), the P12 / P13 / P14 residuals
   (B-96-B-98: a URL-led z87 src grading 1.0; deleting ASSUMED summands still pays +1.1 / +1.5; the mass.head BOM
   anchor; misfiled BOM kinds; the P14(a) latency floor), and the P15 / dry-run form questions (B-99).
10. **Head-worn record vendor fields carry seller text** (6 of 8 LoFi); P14(d) binds vendor into the wear-gate hash, so
    fix before the first wear-gate record. B-66.
11. **LoFi budget:** a fitted BLE dongle or the 10 m Arducam kit pushes the worst case over $1,000 ($1,006.49-1,015.26,
    $1,014.52); line 6 waits on Arducam naming the CM3 kit. B-100, B-53(10).
12. **Replay result files** (`assistant/replay/RESULTS.md`, `EGOOOPS.md`) can only read "dirty: no" at a commit, so
    they are regenerated right after the cycle-4 commit. B-106.
13. **B-62 remainder** (per-line ASK exemption; the engine's read-text span) needs one item owning guard.py and the
    build/lofi render test. B-62.
14. **Measurement-side follow-ups** from the harness, CAD and OCR lanes wait on delivery or hosts: B-48, B-103, B-64,
    B-52, B-90 (hosts in `cycle/refused_hosts.txt` and B-53).
15. **HiFi stays not build-triggered:** the driver-board proxy line and the IMX378 AF price (UNVERIFIED) remain; Plan O
    (55.9) is a user decision. B-53(5), B-53(9), B-77.

## Next focus

Cycle 5, in this order (ranking in `backlog.md`):

1. **LoFi builder slot (required by P1): B-11.** The Android relay backend and the live camera/OCR input loop are now
   the largest "Not ready" entries: CAD and harnesses are done. Then B-103 (more M1 cases, automated scope capture).
2. **P16-2, the R-AI-7 replay switch (B-92), with the replay files at the integrated commit (B-106).** Scheduled and
   due at the cycle-5 integration (never later than cycle 6). Both tiers' replay values exceed their targets: an honest
   -0.3 / -0.6. The cycle-5 rule question P18 has to settle the judge's open points first.
3. **LoFi rev 1.4 (B-76 with B-100 and B-101).** Raise `mass.head.carrier` to at least the drawn 25.97 g, or land a
   lighter carrier (Rule 4). Bring R-AI-1 back under 600 ms with a sourced time. Name the budget cut for the dongle and
   10 m-kit cases.
4. **The R-AI rows are now performance gaps** (the largest in both tiers: LoFi 4.2 / 4.1, HiFi 4.9 / 4.8).
   - B-93: P4a, the per-design attribution hold and the step-tag guard (P19). HiFi "never" was worth about
     +0.07-0.09 on R-AI-4/5/8 in the item's runs.
   - B-94 then B-95: live residue, stale displays, and the planner's calls on rule (b) and 'late' vs 'next'.
   - B-28: ASK compliance, which carries 3/4 of the asr gain.
5. **HiFi rev 2.2 (B-77).**
   - The 50 mm layout rule makes R-DSP-7 a pass.
   - The driver-board quote raises its 0.25 grade (gap 4.5).
   - Keep or switch to Plan O (B-53(9)).
6. **Grader and rule questions** through the cycle-5 rule review (P17-P24 cover B-96 to B-99 and the carrier-leaf
   gap), then the B-75, B-46 and B-79 remainders.
