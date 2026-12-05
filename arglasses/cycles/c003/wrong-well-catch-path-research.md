# Cycle 3 item wrong-well-catch-path-research: Research a sourced catch path for wrong-well errors (wrong_well_mm recall 0) and specify a simulator channel

Role: fixer (cycle-3 side lane). Date: 2026-12-05. Web searches used by the fixer: 0 (every re-check used curl on allowed hosts).

## Summary

The worker's note and data file survive the red team in substance. No published study measures a wrong-well detection rate. Light guides prevent errors but do not detect them. Count, tally and barcode checks are blind to the injected mode. A dyed-plate head-camera snapshot is the only path that can catch `wrong_well_mm` before the seal.

The fixer confirmed eight refuted or overstated points and corrected them in the two owned files:

- The HiFi pixel budget now uses the rev-2 OAK-FFC IMX378 that `designs/hifi/params.yaml` carries (≥ 32 px per 96-well opening at 500 mm, not 39).
- The expected `wrong_well_mm` recall has no floor. The hit bracket's low end is the AEGIS Wilson lower bound (0.23), and unprompted views are about 0 by geometry. The range is now 0.17-0.94 (planning 0.51), and `wrong_well_mm` stays on the P9(d) list until measured values clear it.
- The false-flag bracket is marked one-sided. AEGIS flagged 6 of 10 normal wells offline.
- The spec now requires:
  - the scorer to match a fill flag to the missed well (today's `score_run` would inflate recall to about 0.76 at planning);
  - the `add_template` snapshot to be timed by the engine's own trigger (on time in about 0.51 of runs);
  - mapping M2 (seal-gate ASK kept) as the default;
  - Route A alerts gated off until a measured false-flag rate is ≤ 0.0030 (LoFi) / ≤ 0.0013 (HiFi).
- The tip-channel flag probability is 0.52 / 0.94, not 0.045 / 0.871.
- The Picus 2 has a published 2024 list price (US$1,150).
- The guide's prevention values are now ASSUMED (world-locked 0.3, as `model.yaml`).

No scored row moves this cycle.

## Files

- `/home/user/windshield-ARHUD/arglasses/research/wrong-well-catch.md` (rewritten by the fixer; the summary is 145 words)
- `/home/user/windshield-ARHUD/arglasses/data/wrong-well-catch.yaml` (10 records, 147 specs, ids `wwc-*`)
- This report.

No other file was touched. The orchestrator's WIP snapshots (e935fd4, 678cf95) already contain the fixed versions, and `git diff HEAD` on the two files is empty.

## Claims

Verdicts by lens: S = sources, E = engineering, I = integrity (C confirmed, R refuted, U unverifiable). The last column says what the fixer did after re-checking.

| # | Claim | Source | S / E / I | Fix applied |
|---|---|---|---|---|
| 1 | Lange v2 pools wrong-well, skip and repeat errors; plate-reader flag, then a visual check; one misplacement = one error | thesis PDF p.71 | C / C / C | none |
| 2 | Lange participants used single-channel pipettes | thesis p.47 | C / C / C | none |
| 3 | A 24 µL deviation is "visible to the eye when visually inspecting wells labeled as possible errors" | thesis p.63 | C / C / C | none |
| 4 | Interviews: well positions 18, monotony 14, disruptions 13, marker plate marks 25 | thesis p.91, Table 5.14 | C / C / C | md: "printed or digital plate layout 10" (re-read p.91) |
| 5 | Tablet 0.125 (CI 0.014-0.53), AR 0.188 (0.035-0.66); prevention 0.88 (0.47-0.99), 0.81 (0.34-0.96) | derived from `data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study` | C / C / C | none |
| 6 | v1 pilot 5/270 = 0.0185 (exact Poisson CI 0.0060-0.0432), CONFLICT with v2 | thesis p.30; derived | C / C / C | src names its input record now (P11(c) warning removed) |
| 7 | ≥ 18% of 554 samples mixed up; bulk on 2 of 7 plates as off-by-one/two runs | arXiv 1402.2633v3 p.25-27 | C / C / C | none |
| 8 | 4.4 s interruptions tripled, 2.8 s doubled sequence errors | PMID 23294345 | C / C / C | none |
| 9 | AEGIS dyed 3/5 and 5/5, water 0/5 and 1/5, 9.5 s, 13.27 s, $1.63, top-down view motivated | arXiv 2607.15620 p.9 | C / C / C | added the Wilson CI key, the offline 6-of-10 false positives (p.7) and the live false pause (p.9); noted the cue is dye retained in a robot tip (re-read p.7, p.9) |
| 10 | Berg phone reader 98.6-99.6% on 571 blind samples | PMID 26159546 | C / C / C | keys renamed `berg_diagnostic_accuracy_*`; "upper bound" replaced by "analogue, not a bound" (transmitted-light fibre fixture, diagnostic accuracy) |
| 11 | ProBio vision-only 57.22%, protocol-guided 62.43% | arXiv 2311.00556 p.7 | C / C / C | none |
| 12 | The WL-1 reference plate (HSP9601) has a white shell with clear wells | Opentrons JSON brand.links | C / R / C | the colour holds; "WL-1 reference plate" is wrong (WL-1 names no plate model). Key renamed `hsp9601_well_colour`; md says "the HSP9601 geometry used here" |
| 13 | LoFi 8.87 / HiFi 8.96 px/mm at 400 mm; ≥ 39 px per 96-well opening in both tiers | derived from camera records | R / R / R | HiFi now uses the IMX378 (4056 px, 69°): 9.84 / 7.38 / 5.90 px/mm; 32 px per opening, 21 px per 384-well side at 500 mm; threshold ratios corrected (LoFi 3.5-5.9× / 1.8-3.0×, HiFi 3.0-4.9× / 1.5-2.5×) |
| 14 | Line of sight 20.2° / 28.6° / 17.6° | derived atan(D/h) | C / C / C | the 10 mm depth is tagged `ASSUMED` (WWC-B6); corner-well geometry added (camera within 89-160 mm of the plate centre; LoFi head pitch ≥ 46-55°) |
| 15 | Tip channel hit 0.045 / 0.871; 91.7 / 12.4 false reads per run; 1.6 mm sigma needed | derived from `perception.py` | R / R / C | re-read `perception.py` lines 324-339: a p_wrong read of the injected well is reported as w+2, still a mismatch. Added `p_flag_wrong_well_lofi` 0.522 and `_hifi` 0.936; md row 4 corrected. The conclusion (unusable) stands |
| 16 | A count or tally scores 0 on the injected mode | `assistant/sim/trace.py` (w+1) % n | C / C / C | none |
| 17 | Picus 2 plate tracker; no error figure and no list price published | sartorius.com product page | R / R / C | a list price exists: added `picus2_lh747041_list_price_usd_2024` 1150 (`data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.list_price_usd_2024`); noted that HiFi rev 2 already carries an LH-747041 (count and step-end trigger, no position) |
| 18 | White 2010: 0.82 specific, 0.15 unspecific | PMC3002832 | C / C / C | added `detect_unspecific_range` [0, 0.6] (clinical decision 0/30, re-read via the OAI API); md "0-60%" |
| 19 | Independent double checks 77.7% (72.9-81.9), single 66.3% | Crossref 10.1136/bmjqs-2025-019743 | C / C / C | none |
| 20 | Barcoding OR 4.39 (3.05-6.32) | PMID 22750145 | C / C / C | src now quotes the abstract (17 studies, 10 patient-specimen + 7 POC; 4.39 for barcoding systems, 5.93 for POC) |
| 21 | Well-Lit US$550-600 | Crossref 10.1101/2021.12.17.473010 | C / C / C | none |
| 22 | Eppendorf: alternate-well pipetting "error-prone" | eppendorf.com essay | C / C / C | none |
| 23 | Tecan DeckCheck cannot flag 180° plates | arXiv 2610.02668 p.1 | C / C / C | md source 5 retitled "A Passive AI System for Verifying Physical State on Automated Liquid Handlers" (re-read p.1) |
| 24 | RoboCulture 570/576 (0.990) | arXiv 2505.14941 p.6 | C / C / C | none |
| 25 | Expected `wrong_well_mm` recall 0.444-0.937 (planning 0.51) via alerts, 0.355-0.749 via ASKs | derived v·h | U / R / R | low end is now the AEGIS Wilson bound: 0.17-0.937 (A), 0.136-0.749 (B); unprompted 0 (`ASSUMED`). Added `scorer_well_match: required` (without it the simulator would show 0.59-0.95). Route A is gated off at every analogue false-flag rate. Route B precision is 0.022-0.086, so recall is about 0.01-0.04 under ask_probability_matching |
| 26 | R-AI-4 +0.004..+0.020, R-AI-5 +0.011..+0.029 (M1) | derived from `eval/sim_*.json` | C / R / C | the `add_template` snapshot is now trigger-timed (q = b0/r0 = 0.509 / 0.519). M2 is the default: R-AI-4 +0.004..+0.021, R-AI-5 = R-AI-8 +0.003..+0.018 (planning +0.011 / +0.010). M1 is now −0.007..+0.020 and −0.002..+0.018. Truth-timed values are kept as upper bounds |
| 27 | Pooled FA/h +0.74 at planning; ceilings 0.0030 / 0.0185 and 0.0013 / 0.0068 | derived from `eval/sim_*.json` | C / C / C | one gate everywhere: the WL-1 ceiling (inside WL-1 the planning FA/h is about 7.3 in both tiers); pooled values for reference only |
| 28 | P9(d): 0.444 gives c* 0.80, so the mode leaves the list ("recall floor") | `cycles/c003/rule-review/P9.md` | R (summary claim) / R / R | at h 0.23 and v 0.74: a 0.17, c* 0.21 (B 0.16), so the mode stays on the list. Added `p9d_protected_threshold` 0.231 and `c_star_mm_alert_low_ci` 0.21. M1 at the Wilson bound would put `wrong_well_tpl` on the list too (c* 0.23) |
| 29 | Dyed qPCR mixes and add-in dyes exist; no price | search extracts, vendor hosts refused | U / U / U | none (already `UNVERIFIED`) |
| 30 | No published study measures a wrong-well detection rate in manual pipetting | absence claim | U / — / — | none; the red-team searches found no counterexample. M.A.P.L.E. added as a guide with a QC use and no rate |
| 31 | wrong_well is "0.74 of the expected errors per run" (topic line) | `data/error-base-rates.yaml` | R / — / — | topic line: 0.74 expected wrong-well errors per WL-1 run (2 × 0.37), 0.94 of WL-1's 0.789 (`#base-rates-summary`) |

Fixer's totals: 21 confirmed (some with wording fixes), 8 refuted (12, 13, 15, 17, 25, 26, 28, 31), 2 unverifiable (29, 30).

## Rule changes

None. No requirement, model constant, procedure, design, simulator or scorer file was changed. The spec names two future rule changes for a cycle-4 item: the scorer well-match rule and the fill channel itself (rule 3 run required).

## Fixes made

`data/wrong-well-catch.yaml`:

- **Header:** a fixer-pass comment.
- **`wwc-path-light-guide`:** M.A.P.L.E. notes. Both PubMed abstracts were read and give no rate. The JoVE 0%-vs-6% extract is `UNVERIFIED` and not stored.
- **`wwc-path-dyed-fill-check`:**
  - added `aegis_partial_dispense_recall_dyed_cascade_ci95` [0.23, 0.88], `aegis_offline_false_positive_frac_normal_wells` 0.6 and `aegis_live_false_pauses_normal_wells` 1;
  - renamed `berg_well_accuracy_*` to `berg_diagnostic_accuracy_*`, with the caveat;
  - renamed `wl1_plate_well_colour` to `hsp9601_well_colour`, with the WL-1 caveat;
  - notes rewritten.
- **`wwc-pixel-budget`:**
  - HiFi keys moved to the IMX378: 9.84 / 7.38 / 5.90;
  - added `well96_opening_px_500mm_hifi` 32 and `well384_side_px_500mm_hifi` 21;
  - `line_of_sight_deg_96_10mm` tagged `ASSUMED`;
  - added `corner_well_offset_mm_96` 58.7, `camera_offset_max_mm_400mm_full_depth` 89 and `_10mm` 160 (`ASSUMED`), and `head_pitch_min_deg_below_horizontal_lofi` [46, 55] (`ASSUMED`);
  - dropped the 67° CONFLICT clause; notes rewritten.
- **`wwc-path-tip-tracking`:** added `p_flag_wrong_well_lofi` 0.522 and `_hifi` 0.936; notes corrected.
- **`wwc-path-count-and-tally`:** added `picus2_lh747041_list_price_usd_2024` 1150; plate-tracker src corrected; note on the HiFi rev-2 Picus 2.
- **`wwc-path-second-check`:** added `detect_unspecific_range` [0, 0.6]; notes "0-60%".
- **`wwc-path-barcode-identity`:** Snyder src quotes the abstract.
- **`wwc-sim-channel-fill`** (rewritten):
  - `view_ok` is defined as prompted; added `view_ok_unprompted` 0 (`ASSUMED`);
  - `hit_per_well_dyed_range` is [0.23, 0.986]; added `hit_per_well_tpl_dyed` 0.6 (`ASSUMED`);
  - `fa_per_well` is no longer called conservative, and `fa_per_well_range` is marked one-sided;
  - one alert gate (WL-1 ceilings); added `fa_per_hour_wl1_planning_lofi` 7.3;
  - added `scorer_well_match` (required) and `expected_recall_mm_alert_without_well_match` [0.591, 0.947];
  - added `prompts_per_wl1_run` 2 (a CUE, not an info pre-cue); `latency_budget_s` includes the trigger; added `trigger_on_time_frac_lofi` 0.509, `_hifi` 0.519 and `trigger_fires_frac` 0.95 (not applied);
  - recall keys: low_ci 0.17, low 0.444 (not a floor), planning 0.51, high 0.937, unprompted 0, ASK [0.136, 0.749], ASK precision [0.022, 0.086], ASK under probability matching [0.011, 0.044];
  - M2 (default) and M1 tpl recall, before-commit and ΔR-AI-4/5 keys (R-AI-8 = R-AI-5), with truth-timed upper bounds; `m1_min_hit_for_noninferior_tpl_recall` [0.762, 0.770]; Route B mm-only Δ [0.0022, 0.0122];
  - P9(d) threshold 0.231 and c* 0.21;
  - notes rewritten as a six-step mapping: trigger and prompt, flags with their own generator, routes and gate, scorer well match, M2 default with the CYCLE.md rule-5 wording, procedure dye and template-dye step under rule 3.
- **`wwc-sim-channel-guide`:**
  - tablet 0.47 tagged `ASSUMED` (taken at the bound, without model.yaml's margin);
  - world-locked 0.34 → 0.3 `ASSUMED` (= `model.yaml` cue_prevention);
  - `expected_protected_mm_tablet_only` tagged `ASSUMED`; added `expected_protected_mm_world_locked_only` 0.3.

`research/wrong-well-catch.md` was rewritten to match:

- **Header:** topic line corrected.
- **Summary** (145 words): no floor, alert gate, well match.
- **F1:** "printed or digital".
- **F2:**
  - row 1: hit 0.23-0.986, prompted / unprompted view, one-sided false alarms, trigger timing, LoFi 39 / HiFi 32 px, HSP9601 caveat;
  - row 2: 0-0.6 unspecific;
  - row 3: M.A.P.L.E.;
  - row 4: flag 0.52 / 0.94;
  - row 5: Picus price and the HiFi rev-2 pipette;
  - row 6: Snyder wording;
  - row 7: backlit inspection.
- **F3:** IMX378 table, corrected ratios, corner-well geometry and head pitch.
- **F4a** (rewritten): parameter table with the gate and the trigger, a six-step mapping, an expected-recall table (unprompted, Wilson-low, point-low, planning, high, no dye; M2 and M1; trigger-timed), and score effects including R-AI-8, Route B precision, WL-1 FA/h, the R-AI-7 prompt cost and P9(d) for both modes.
- **F4b:** ASSUMED values.
- **Implications:** IMX378; gate-off; M2 until h ≥ 0.762; Picus trigger.
- **Open questions:** added the jove.com host, 0-60%, and question 12 (trigger timing).
- **Sources:** title of [5] fixed; [14] adds the price PDF; [17] [18] M.A.P.L.E. added.

## Rejected review points

- **Integrity lens, claim 17 (Picus 2 "no list price", verdict confirmed).** Wrong. A Sartorius-hosted 2024 US promo PDF gives a US$1,150 suggested list for the 1-channel model. The program records it at `data/hifi-rev2-options.yaml#rev2-sartorius-picus-2-lh-747041.list_price_usd_2024`, as the sources and engineering lenses found.
- **Integrity lens, claim 15 (tip channel, verdict confirmed).** Wrong. In `assistant/sim/perception.py` (lines 331-339) a p_wrong read of the injected well becomes `actual + 1 = w + 2`, which still differs from the expected `w`. The flag probability is therefore p_ok + p_wrong (0.522 / 0.936), as the other two lenses found.
- **Engineering lens, problem 5: "about 60-70° of head pitch".** Partly rejected. That figure assumes the plate is centred in the frame. If the plate may sit at the lower edge of the LoFi 41° vertical field, the bound is about 46° (10 mm depth) to 55° (full depth) of head pitch below horizontal. The conclusion (an unprompted usable view is rare) is accepted.
- **Engineering lens, problem 5: count the "look at the plate" prompt in R-AI-7 as +0.65 asks/h.** Partly rejected. The spec makes the prompt a CUE, not an ASK, so it adds no asks. The note still gives the +0.65 / +6.1 per hour cost if a design issues it as an ASK. The fixer added a requirement the reviewers did not raise: the prompt must not be an info pre-cue of the next step. Otherwise `run.py` would credit `cue_prevention` to WL-1 `omit_seal`.
- **Integrity lens, problem 3: tag world-locked 0.3 `UNVERIFIED`.** Changed to `ASSUMED` instead, because it is a planning choice with a named replacement (WWC-B4), the same as the tablet value. The value change is accepted.
- **Engineering lens, problem 11: "M2 default".** Accepted, with a correction the reviewer did not make. M1 is not a new design choice. It is what the current engine does if the fill channel emits OK reads (`assistant/engine.py` `well_evidence_frac` 0.9 suppresses the gate ASK). M2 therefore means the channel emits only flags.
- **Integrity lens, minor: "Route B R-AI-5 upper 0.0215, not 0.022".** Superseded. Route B numbers are now given for `wrong_well_mm` only (+0.002 to +0.012). Route B's effect on `wrong_well_tpl` depends on whether it shares the "wells" notice draw with the seal-gate ASK.
- **Sources lens, problem 1: "If the HiFi design item is not integrated, keep the IMX519 values".** Moot. HEAD's `designs/hifi/params.yaml` already carries the IMX378, so the IMX519 values were replaced.

## Checks

- `cd /home/user/windshield-ARHUD/arglasses && python3 -m calc.sources`: 0 source errors, 1 warning, 707 data records. The warning is `assistant/sim/model.yaml inject_p`, not in this item's files.
- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/wrong-well-catch.yaml`: parses; 10 records, 147 specs.
- `calc.sources.check(src, v)` on every spec of the new file: no error message and no warning. Derived and UNVERIFIED srcs grade 0.5; ASSUMED srcs grade 0 by design. Two P11(c) "derived: names no input" warnings were fixed (`per_transfer_rate_paper_v1_ci95`, `m1_min_hit_for_noninferior_tpl_recall`).
- `python3 -m pytest -q`: 777 passed, 2 failed, neither in this item's files.
  - `eval/test_sources.py::test_url_and_placeholders` fails: the test expects `check('UNVERIFIED: forum post')` to grade 0.5, and the concurrently changed `calc/sources.py` (P11(c)) grades it 0.
  - `build/lofi/tests/test_lofi_bringup.py::test_check_dry_run_cli_passes_camera_gateway_and_hello` passed on an immediate rerun (`build/lofi/` is being edited concurrently).
- Summary word count: 145 (limit 150).
- Private ARGLASSES_OUT sim/score check: **not run, not required**. No design, model, procedure, simulator or scorer file changed. `grep` finds nothing outside the data file that reads a `wwc-*` id; `calc/sources.py` loads all data records only for lookups. Every score effect in the note is a formula expectation from `eval/sim_lofi.json` and `eval/sim_hifi.json` (300 runs): WL-1 `wrong_well_tpl` r0 / b0 0.762 / 0.388 (LoFi), 0.770 / 0.400 (HiFi); WL-1 FA/h 0.34 / 0.30; pooled FA/h 0.91 / 0.60; hours 927.1 / 925.6. The fixer recomputed every derived value with a scratch script.

## Issues left

1. **Engineer, cycle 4: implement `ai.channels.fill` per `data/wrong-well-catch.yaml#wwc-sim-channel-fill`.**
   - Scope: trigger-timed prompted snapshot (CUE, not an info pre-cue), a separate generator, `hit_per_well_dyed` / `_tpl_dyed` / `fa_per_well`, `ai.policy.fill_alerts` gated by the WL-1 ceiling, M2 by default.
   - Acceptance:
     - a private sim (100 runs, seed 7) for both tiers shows `wrong_well_mm` recall within the Wilson CI of trigger_fires × v·h for the inputs used;
     - a test shows that raising `fa_per_well` never raises `wrong_well` recall;
     - a test shows that a flag on a non-missed well is a false alarm even in an error run;
     - a test shows the prompt earns no `cue_prevention`;
     - the Rule-changes entry gives before/after R-AI-4..8 and `sensitivity.ask_probability_matching.recall`, at `view_ok` 0.74 and 0.85.
2. **Engineer or rule owner: scorer well match.** `assistant/sim/run.py` `score_run` credits a `wrong_well` injection only to a flag whose evidence well is the missed well.
   - Acceptance: a Rule-changes entry with before/after in both tiers. Today's numbers should not move, because `well_alerts` is false in both designs.
3. **Bench lane: WWC-B1 and WWC-B2** (prompted and unprompted arms; LoFi IMX708 and HiFi IMX378 mounts; dyed, undyed and blue-vs-green arms).
   - Acceptance: measurement records with Wilson CIs that replace `view_ok`, `view_ok_unprompted`, `hit_per_well_dyed`, `hit_per_well_tpl_dyed` and `fa_per_well`. Zero false flags in ≥ 2,400 correct wells is needed to clear the HiFi gate.
4. **Procedure owner, Rule 3:** a dye key on WL-1 `dispense_mm` and `add_template`, plus a template-dye step with its error modes.
   - Acceptance: `procedure.validate` passes, and a Rule-changes entry gives the private before/after for both tiers and the WL-1 asks/h.
5. **Analyst, `model.yaml`: decide whether `p_notice` depends on whether an ASK names its target** (White 2010: 0.82 specific vs 0-0.6 unspecific).
   - Acceptance: a Rule-changes entry with before/after on `wrong_well_tpl` recall.
6. **Engineer and analyst: credit `ai.channels.guide` as `p_prevented` for `wrong_well`** (tablet 0.47, world-locked 0.3, both `ASSUMED`).
   - Acceptance: only R-AI-8 moves, and a test shows a design without the guide is unchanged.
7. **P9(d) backlog item for WL-1 `wrong_well_mm` stays open.**
   - Acceptance: a private run with measured WWC-B1/B2 inputs shows protected ≥ 0.231 in both tiers.
8. **Outside this item: `eval/test_sources.py::test_url_and_placeholders` fails against the P11(c) `calc/sources.py`.**
   - Acceptance: the `calc/sources.py` owner updates the test, and `python3 -m pytest -q` is green.

## Follow-ups

- Integrator: rerun `python3 research/make_index.py` for the note (the item does not own `research/INDEX.md`).
- The cycle-4 run must report `wrong_well_mm` recall at `view_ok` 0.74 and 0.85, and Route B under `sensitivity.ask_probability_matching`.
- Hosts to allow:
  - `www.biorxiv.org` (Well-Lit error rate and 2 h baseline);
  - `www.jove.com` (M.A.P.L.E. full text);
  - `www.gilson.com` (TRACKMAN / PipettePilot claims and price);
  - `www.bio-rad.com` (Precision Blue price and Ct claim);
  - `www.the-scientist.com` (Well-Watcher sensing method).
- Pilot-protocol owner: re-check the dye-based truth readout if a blue tracking dye and a yellow template buffer are adopted (`research/pilot-protocol.md` allows one marker dye per master mix).
- P10 user question: does a bench-side light guide (Well-Lit US$550-600) count in R-BUD-1? The LoFi worst case of US$970.15 leaves no room for it.

## Open questions

1. WWC-B1: share of usable end-of-step snapshots, prompted and unprompted, over ≥ 20 operators, with camera height and head pitch logged.
2. WWC-B2: per-well hit and false-flag rates.
   - Dyed, undyed and blue-vs-green arms.
   - Clear (HSP9601) and white plates.
   - 300 / 400 / 500 mm, 0-60° from vertical, 500 / 1,000 lx.
   - ≥ 2,400 clean wells.
3. WWC-B3: does a blue tracking dye (and a yellow template buffer) shift Ct in the WL-1 GAPDH probe assay?
4. WWC-B4: does the light-guide reduction hold for a uniform master-mix dispense and for 8-channel work by trained staff?
5. WWC-B5: multichannel column or row offset and 180° rotation rates (none published).
6. WWC-B6: liquid height of 15 / 20 µL in an HSP9601 well, to fix the line-of-sight cone.
7. Lange per-class split (wrong-well vs skip vs repeat).
8. Trigger timing: what share of `add_template` ends does the engine see within 5 s, by voice, by step recognition, or (HiFi) from a Picus 2 completed-action report? Today's proxy is 0.51 / 0.52.
9. Should `p_notice` for the unspecific whole-plate seal-gate ASK stay at 0.8? It supports today's `wrong_well_tpl` recall of 0.762.
