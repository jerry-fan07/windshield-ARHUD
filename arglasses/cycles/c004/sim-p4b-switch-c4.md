# Cycle 4 item sim-p4b-switch-c4: Simulator: P14(b)/(a) tool ranges and summand predicate, the P4b live-attribution switch with the score_run pre-cue lower bound, and the ready asr_ok_over_spec patch

Fixer report, 2026-12-05. Worker result, three red-team lenses (sources, engineering, integrity) and the fixer pass.

## Summary

All four Rule-3 changes are in, each measured on its own frozen snapshot: `git archive 1eccb8a` (LoFi rev 1.2, HiFi
rev 2) plus the item's files, seed 7.

- (1) P14(b)/(a): Perception uses only connected-tool entries that `calc.metrics.connected_tools` counts, and
  `_sum_ms` uses `calc.metrics.is_summand`. Honest sims are byte-identical.
- (2)+(3) Live attribution is the scored mode, with the score_run pre-cue lower bound. This is an honest regression
  (Rule 4). At 300 runs: LoFi 62.6 -> 59.9 and HiFi 61.0 -> 58.0.
- (4) asr_ok_over_spec goes 0.5 (ASSUMED) -> 0.75 (derived). LoFi gains +1.2. HiFi's sim is byte-identical; its +0.2
  is evidence-only (B-28).
- Final state at 300 runs: LoFi 61.1/85.8 and HiFi 58.2/86.5. HEAD (1eccb8a) was 62.6/88.9 and 61.0/92.0.

All three lenses passed acceptance (quality 4 each). The fixer verified every problem and fixed these in the owned
files:
- the refuted asr_ok_in_spec premise and the under-disclosed asr_ok_over_spec live effect, with ±50 % and the
  ASK-rule split re-measured;
- an oracle-headline lever: `--step-tag oracle` wrote the scored file;
- the ASSUMED scored voice false-accept rate (0/h), which was not named anywhere;
- a dead data-record fallback for bg_read_per_min;
- stale or overclaiming docstrings.

**Correction to the worker's report.** The acceptance figures "oracle R-AI-8 0.719/0.859" and "live 0.541/0.706"
are S2b values (switch + bound, asr 0.5). In the final state (asr 0.75):
- oracle R-AI-8 is **0.753 (LoFi) / 0.859 (HiFi)**;
- live R-AI-8 is **0.582 / 0.706**.
The LoFi oracle rise comes from change (4), not the bound. In the final state, oracle `cued_only_before_step_start`
is 0 and protected is the same with and without the bound. One fix was not applied: the P14(a) latency floor. It
contradicts the adopted P14(a) text ("1000 ms fallback, unchanged"), so it goes to rule review as an issue left.

The fixer's edits sit in the working tree. The orchestrator's sweep commit 23f7c31 ("sim-model-constants-c4 side lane
landed") picked them up; this fixer ran no git write command. The reviewed item state is d810b6b. The fixer diff is
`git diff d810b6b 23f7c31 -- arglasses/assistant/sim arglasses/assistant/tests/test_p4b_switch.py`.

## Files

Owned files the worker changed (in WIP commits 48cbf40 / d810b6b):
- assistant/sim/perception.py
- assistant/sim/run.py
- assistant/sim/model.yaml
- assistant/sim/reads.py
- assistant/sim/live_run.py
- assistant/sim/egress.py
- assistant/sim/net_benefit.py
- assistant/tests/test_sim_honesty.py
- assistant/tests/test_egress_off.py
- assistant/tests/test_net_benefit.py
- assistant/tests/test_p4b_switch.py (new)

Owned files the fixer changed:

| File | Change |
|---|---|
| assistant/sim/model.yaml | Text only, grade-neutral (per-constant listing below). asr_ok_in_spec src: the recogniser premise is corrected. asr_ok_over_spec src: the curve choice is marked optimistic for LoFi's named Vosk, and the hangar setting is marked as a scenario input with its use-cases.md range. asr_ok_over_spec note: base commit named 1eccb8a, the live ±50 % row, the ASK-rule split, the claimed/score effect and per-procedure values. |
| assistant/sim/run.py | Docstring: residue disclosure (B-83) and the ASSUMED scored false-accept rate. New `out_name()`: only the scored step tag at the model's background rate writes `sim_<tier>.json`; other writes go to `sim_<tier>_<tag>[_bg].json`. No numeric change. |
| assistant/sim/live_run.py | `constants()` reads bg_read_per_min only from model.yaml and raises KeyError without it; the dead data-record fallback is removed. New `SCORED_FALSE_ACCEPT_PER_HOUR = 0.0` is the named default of `run_once_mode` / `simulate_mode`, at the same value. `modes_block` writes `false_accept_per_hour` (v, src, scored, where, note) into sim_<tier>.json. Docstrings updated. |
| assistant/sim/untagged.py | Docstring: the background rate now comes from model.yaml, not the data record. |
| assistant/tests/test_p4b_switch.py | Assertions added, none weakened. An oracle write leaves the scored file unchanged and goes to `sim_<tier>_oracle.json`. The false-accept block is named and equals the code default and the data record. New tests: `test_only_the_scored_tag_at_the_model_rate_writes_the_scored_file` and `test_bg_rate_is_read_only_from_model_yaml`. |

Not changed: assistant/live/, engine.py, replay/, procedure.py, procedures/, calc/ (calc/test_read_sets.py
unedited), designs/, eval/, data/.

## Rule-changes tables (worker, 100 runs, seed 7; verdicts in the Claims table)

Columns: score / claimed | R-AI-4 / R-AI-5 / R-AI-6 FA/h / R-AI-7 asks/h / R-AI-8 | apm recall | asks/h for AM-1,
AM-2, AM-3, AM-4, WL-1, WL-2, WL-3, WL-4. (apm = `sensitivity.ask_probability_matching.recall`.)

| Snapshot | Tier | Score / claimed | R-AI-4..8 | apm | asks/h per procedure |
|---|---|---|---|---|---|
| S0 HEAD 1eccb8a (oracle) | LoFi | 62.6 / 88.9 | .813 / .707 / .97 / 3.50 / .729 | .604 | 1.91 1.30 1.05 2.10 11.33 14.63 2.54 6.27 |
| S0 | HiFi | 60.8 / 91.6 | .868 / .831 / .63 / 3.67 / .851 | .626 | 1.93 2.71 2.20 3.14 9.09 7.00 3.35 6.18 |
| S1 (1) P14(b)/(a) | both | sim json and scorecard byte-identical to S0 | = S0 | = S0 | = S0 |
| S2m (bg_read_per_min entry only) | both | 62.4 / 88.9 and 60.7 / 91.6 (grade 4/15 -> 4/16) | = S0 | = S0 | = S0 |
| S2a (2) switch, no bound | LoFi | 60.3 / 84.8 | .672 / .537 / 1.31 / 3.53 / .580 | .471 | 1.49 1.57 0.57 2.14 11.33 25.98 1.39 5.60 |
| S2a | HiFi | 57.9 / 86.3 | .742 / .680 / 1.07 / 4.88 / .741 | .460 | 3.41 4.49 2.57 3.09 10.44 18.28 6.05 5.58 |
| S2b (3) + lower bound | LoFi | 60.2 / 84.5 | as S2a, R-AI-8 .555 | .471 | as S2a |
| S2b | HiFi | 57.7 / 85.9 | as S2a, R-AI-8 .693 | .460 | as S2a |
| S3 (4) asr 0.75 + text blocks | LoFi | 61.3 / 86.1 | .702 / .568 / 1.28 / 3.88 / .589 | .478 | 2.00 2.05 1.05 2.32 11.33 25.98 2.14 5.60 |
| S3 | HiFi | 57.9 / 85.9 | sim_hifi.json byte-identical to S2b | .460 | as S2a |

Final state, 300 runs, seed 7 (SF = the item's files at d810b6b):

| Tier | Score / claimed | R-AI-4..8 (live, scored) | apm | Oracle brief (R-AI-4 / 5 / 6 / 7 / 8) | Live R-AI-8 without bound |
|---|---|---|---|---|---|
| LoFi | 61.1 / 85.8 | .699 / .559 / 1.24 / 3.96 / .582 | .461 | .829 / .726 / .91 / 3.76 / **.753** | .611 |
| HiFi | 58.2 / 86.5 | .759 / .691 / .94 / 4.79 / .706 | .484 | .882 / .839 / .60 / 3.70 / **.859** | .750 |

HEAD at 300 runs:
- LoFi 62.6 / 88.9 | .813 / .694 / .91 / 3.56 / .719 | apm .600
- HiFi 61.0 / 92.0 | .882 / .839 / .60 / 3.70 / .859 | apm .633

Other results at 300 runs, all confirmed by the lenses:
- The bg sweep 0 / 0.5 / 2 is monotone on both tiers.
  - LoFi: R-AI-4 .754 / .699 / .630, R-AI-8 .629 / .582 / .503, FA/h .94 / 1.24 / 1.68.
  - HiFi: R-AI-4 .863 / .759 / .643, R-AI-8 .823 / .706 / .574, FA/h .56 / .94 / 1.48.
- hold_sensitivity is monotone for all four holds on both tiers.
- The per-type losses tables are in the worker result.

## Claims

Lens verdicts: c = confirmed, r = refuted, u = unverifiable, - = not checked.

| # | Claim | Source | Sources | Engineering | Integrity | Fix |
|---|---|---|---|---|---|---|
| 1 | (1) leaves honest sims byte-identical (S0 vs S1, 100 runs) | cmp out/S0_100 vs S1_100 | - | c | c (indirect: tool_kinds/ranges and _sum_ms equal) | none |
| 2 | Phantom probe: HEAD 60.9/92.0/46.2 %; after P14(b) 60.6/91.6/46.2 % | scratchpad phantom.py, S0p/S1p | u (tests pass) | u (tests pass) | - | none |
| 3 | bg_read_per_min entry alone: 62.4/60.7, grade 4/15 -> 4/16 | S2m | - | c | - | none |
| 4 | Switch without bound (S2a) numbers | S2a | - | c | - | none |
| 5 | Lower bound at 100 runs: R-AI-8 .580 -> .555, .741 -> .693; oracle unchanged | S2b | - | c | - | none |
| 6 | asr 0.5 -> 0.75 at 100 runs: LoFi .672 -> .702 etc.; HiFi byte-identical | S3 vs S2b | c | c | c (apm split omitted) | Note now gives the apm split, the live ±50 % row and the claimed effect. The fixer re-measured them (Checks). |
| 7 | Final state at 300 runs (SF) and HEAD at 300 | SF_300, S0_300 | c (rerun) | c | u (load) | none |
| 8 | Oracle R-AI-8 with bound = 0.719/0.859, equal to HEAD | S2b_300 | c, caveat | c, caveat | u | **Corrected**: true at S2b (asr 0.5); final state 0.753/0.859 (fixer read SF_300 sim_lofi.json modes.oracle). |
| 9 | Live protected with bound 0.541/0.706 = HEAD live_run precue lower bound | S2b_300 vs S0_300_live | c | c | u (300); c at 100 | **Relabelled** S2b. Final: live .582/.706 = precue_check.protected_with_lower_bound (without bound .611/.750). |
| 10 | Oracle cued_only_before_step_start = 0 | sim json precue_check | - | c | c | none |
| 11 | bg sweep monotone at 300 runs | SF_300 bg_sweep | c | c | c at 100 | none |
| 12 | Hold sensitivity values, all monotone | SF_300_live | c | c | - | none |
| 13 | Per-type losses oracle vs live | SF_300_live lost_by_type | c | - | - | none |
| 14 | sim_model_grade 4.5/16 = 0.2812 under the HEAD and working-tree graders | grade.py listings | c | c | c | Fixer re-listed after the text fixes: unchanged. |
| 15 | Preconditions: HiFi asr_noise_dba 88 >= 85, LoFi 63.8 < 65 | designs/*/params.yaml | c | c | c | none |
| 16 | asr mapping recomputes to 0.754 | arXiv 2211.10565v2 Table 1 | c | c | c | none |
| 17 | Picovoice bench.py default SNR list range(24, 3, -3), line 30 | raw.githubusercontent.com | c | c | c | none |
| 18 | Over-limit boundaries: 30 (AM-1..4) + 9 (WL-3) | procedure.load_all, SETTINGS | c | c | c | none |
| 19 | Expected vs measured: switch+bound -2.7/-3.0 (plan -2.6/-2.8); asr +1.2/+0.2 (plan +0.3/+0.2) | plan.json line 169 | c | - | - | none |
| 20 | egress.py runs at run.STEP_TAG ('live'), net_benefit copies the sim's step_tag | code, tests | - | c | - | none |
| 21 | bg_read_per_min 0.5 = critique #2 exp2 value, itself ASSUMED | cycles/c003/critique.md:44 | c | c | c | none |
| 22 | Text-only blocks: White 2010 51 -> 54/60; Loft 2011 .14 -> .02; 100DOH Table 4; Mørk Table 5; own-voice gain | PMC3252590, PMC3066451, arXiv 2006.06669, 2403.18560, 2403.19217 | c | c (White, Loft) | c (White) | none |
| 23 | asr_ok_in_spec src: recogniser premise "(neither design names one)" | 1eccb8a designs/lofi/params.yaml audio.mic | **r** | - | - | **Fixed**: "(HiFi names none; LoFi rev 1.2 names Vosk small-en-us-0.15 with a two-word grammar in its audio.mic, whose accuracy on this benchmark is not published)". Grade unchanged. |
| 24 | Full pytest: 1239 passed, 1 skipped, 1 failed (concurrent file) | worker log | u | partly c (209 item tests) | c (1310 passed, 0 failed) | Fixer re-ran (Checks). |
| 25 | calc.sources: 0 errors, only WARN model.yaml inject_p | calc.sources | c | c | c | Fixer re-ran: same. |
| 26 | Working-tree private check: LoFi 62.2/86.1, HiFi 59.6/89.0 | worker run | u | - | u | Fixer re-ran on the moving tree: LoFi 61.2/85.9, HiFi 58.4/89.0 (Checks). |

### Problems raised and how each was handled

| Lens / severity | Problem | Verified? | Disposition |
|---|---|---|---|
| Engineering (major), Sources (minor) | Report labels S2b values (0.719/0.859, 0.541/0.706) as final-state acceptance | Yes. SF_300: oracle .753/.859, live .582/.706 | Report corrected (Summary, tables, rule changes). No code change. |
| Integrity (major) | `--step-tag oracle` / `simulate(step_tag='oracle', write=True)` overwrote the scored `sim_<tier>.json`; calc sim_metric ignores step_tag (calc/metrics.py:614-620) | Yes | **Fixed** in run.py (`out_name`), with tests. Calc-side guard handed to the calc owner (Issues left 2). |
| Integrity (major), Sources (minor) | asr_ok_over_spec live effect under-disclosed: no live ±50 %, no apm split, no claimed effect | Yes, re-measured; numbers equal both reviewers' to the last digit | **Fixed** in the note (text only). |
| Integrity (major) | ASSUMED voice false accepts 0/h entered the scored path with the switch and were named nowhere | Yes (run.run_once passes none; run_once_mode default 0.0; data record ASSUMED) | **Fixed** by disclosure: run.py docstring, the named constant `SCORED_FALSE_ACCEPT_PER_HOUR`, a `false_accept_per_hour` block in sim_<tier>.json, a Rule-changes line, and a follow-up. Not moved to model.yaml: the P4 judge rejected that placement (P4.md "Rejected"). |
| Sources (refuted) / Sources (minor) | asr_ok_in_spec "(neither design names one)"; asr_ok_over_spec curve choice rests on it | Yes: LoFi names Vosk small-en-us-0.15 at 1eccb8a and in the working tree | **Fixed** (both srcs). Grade unchanged. |
| Sources (minor), Integrity (minor) | Hangar 85 dBA is an ASSUMED scenario input, but the src reads as fully sourced | Yes (procedure.py SETTINGS comment; use-cases.md row 14: 75-95 dBA) | **Fixed**: the src names it a scenario input with the requirements/use-cases.md range (0.87 to 0.39 over it) and the bsc range 60-67 dBA. Grade stays 0.5 (use-cases.md is a 0.5 input under not_an_input). Whether such a constant should grade 0.5 is an open question for the P15 owner. |
| Sources (minor) | "private snapshot of HEAD" no longer names the base | Yes (HEAD moved) | **Fixed**: "commit 1eccb8a". |
| Sources, Engineering (minor) | untagged.py docstring cites the data record for the background rate | Yes | **Fixed**. |
| Engineering (minor) | live_run.constants() reads the data record unconditionally, and its fallback is dead; retiring the record would crash | Yes (perception.BG_READ_PER_MIN raises at import without the key) | **Fixed**: the fallback is removed; KeyError with a P4b 3 message; test with the record deleted. |
| Sources, Integrity (minor) | run.py "No work reading carries its true step" overclaims; detail 'ok' and well 'expected' come from the true step | Yes (perception.py:398, 427) | **Fixed**: residue stated in the run.py docstring. The code fix is outside the item (assistant/live, B-83): Issues left 3. |
| Engineering (minor) | P14(a): a non-summand latency.vlm leaf gives a 1000 ms VLM path, faster than honest LoFi 3516 / HiFi 1155 ms | Yes (fixer: `_sum_ms` gives 3516.0 / 1154.9 at 1eccb8a and in the working tree; the fast path, 664 / 413, does pay) | **Not applied**: the adopted P14(a) text fixes "existing 1000 ms fallback, unchanged", and the reviewer says the fix is a P14(a) amendment. Exact patch in Issues left 1. |
| Engineering (minor) | One boundary-weighted constant: hangar procedures 0.694, wl3 0.954 | Yes (from the src arithmetic) | **Fixed** in the note; the per-procedure computation stays a follow-up. |
| Sources (minor) | data/live-attribution.yaml live-bg-read-rate duplicate; hold_default note stale | Yes | Outside the item (data owner): Issues left 4. |
| Integrity (minor) | Rule-changes "text-only" line omits that the in_view_display and assoc_err replacement measurements changed | Yes (in_view_display now counts the value set and read frames over k_confirm of n, per tier; assoc_err per tier) | **Fixed** in Rule changes below. |
| Engineering (minor) | Detail/well truth residue now scored | Yes | Issues left 3 (live-attribution-ii / B-83). |

## Rule changes

Worker's entries, as reviewed, with the corrected acceptance figures:

1. **Rule 3, (1) P14(b)/(a).**
   - perception.py builds Perception.tool_kinds and .tool_ranges only from the entries that
     `calc.metrics.connected_tools(p, bom)["entries"]` counts, for their covering kinds.
   - `_sum_ms` uses `calc.metrics.is_summand`, with a byte-equivalent local fallback.
   - Honest sims are byte-identical (S0/S1).
   - Source: cycles/c004/rule-review/P14.md.
2. **Rule 3, (2) P4b 6 switch.**
   - `run.STEP_TAG = "live"` is the scored mode. Oracle is asked for by name.
   - sim_<tier>.json carries step_tag, modes.oracle / modes.live and the bg sweep 0 / 0.5 / 2 with a monotonicity
     check.
   - This is an honest regression (Rule 4). At 300 runs: LoFi 62.6 -> 59.9 and HiFi 61.0 -> 58.0 (with (3)).
   - Source: cycles/c003/rule-review/P4.md, using the 4-file patch in cycles/c003/live-step-attribution.md. The patch
     adds the reads.py `ai.policy.label_matcher` read, so evidence goes 10/66 -> 10/67 (LoFi) and 8/78 -> 8/79 (HiFi).
3. **Model constant added: bg_read_per_min.**
   - Value: {lab_bench, bsc, hangar, ramp: 0.5}/min, ASSUMED, grade 0.
   - sim_model_grade goes 4/15 -> 4/16.
   - Source: P4b 3; value from cycles/c003/critique.md line 44.
4. **Rule 3, (3) score_run pre-cue lower bound.** A CUE counts only if `s.start <= a.t <= lead`.
   - Oracle R-AI-8 is unchanged by (3): 0.719 / 0.859 at S2b (asr 0.5), 300 runs, seed 7. In the final state with
     asr 0.75 it is 0.753 / 0.859, and the bound still changes nothing in oracle mode (cued_only_before_step_start 0).
   - Live R-AI-8 at S2b goes 0.565 / 0.750 -> 0.541 / 0.706. Final: 0.582 / 0.706.
5. **Model constant changed: asr_ok_over_spec 0.5 (ASSUMED) -> 0.75 (derived; grade 0 -> 0.5).**
   - sim_model_grade goes 4/16 -> 4.5/16 = 0.281. HiFi's sim is byte-identical (evidence-only, +0.2, B-28).
   - LoFi at 100 runs: 60.2 / 84.5 -> 61.3 / 86.1. This moves claimed, not only evidence.
   - apm recall .471 -> .478, against current_rule .673 -> .704: about 3/4 of the gain rides on the ASK-compliance
     rule (B-28 / P4c).
   - Live ±50 % for LoFi (0.375 / 0.75 / 1.0): R-AI-4 .644 / .702 / .719, R-AI-5 .516 / .568 / .604,
     R-AI-6 1.31 / 1.28 / 1.28, R-AI-7 3.34 / 3.88 / 4.36, R-AI-8 .532 / .589 / .628, apm .462 / .478 / .476.
   - Source: research/sim-live-constants.md "Proposed model.yaml patch";
     data/sim-live-constants.yaml#stat-kws-accuracy-snr-lopez-espejo-2023; Picovoice bench.py.
6. **Text only (no v or grade change).** These are the in_view_display, assoc_err, cue_lead_frac and p_notice src/note
   blocks from research/sim-live-constants.md, with stale line numbers and statements corrected. Two of them change
   the measurement each "Replace with" asks for:
   - in_view_display: the measurement now labels the value set/read frames as well as the plunger-press (wrench-click)
     frame, counts an event when both conditions hold in at least k_confirm of the n frames the design's text read
     uses, and is per tier.
   - assoc_err: the replacement measurement is now per tier.
   The research note's Rules-changes draft requires this to be logged.

Fixer's entries:

7. **Rule 3(4), sim code, no numeric change: run.py `out_name`.**
   - `simulate(write=True)` writes the scored `sim_<tier>.json` only for `step_tag == STEP_TAG` and
     `bg_per_min is None`.
   - Otherwise it writes `sim_<tier>_<step_tag>.json`, or `sim_<tier>_<step_tag>_bg.json` with a bg override.
   - This closes the "--step-tag oracle restores the oracle headline" lever, about +2.7 LoFi / +3.0 HiFi.
   - Scored output is unchanged: the fixed snapshot's sim jsons equal the worker's S3 except the new key.
8. **Rule 3(4), named scored default: voice false 'next' accepts in scored live mode = 0 per hour, ASSUMED.**
   - The constant is `live_run.SCORED_FALSE_ACCEPT_PER_HOUR`, from
     data/live-attribution.yaml#live-attribution-sweeps.voice_false_accept_per_hour_default.
   - It entered the headline with the switch. Its value is unchanged and it is not in sim_model_grade.
   - sim_<tier>.json now names it (`false_accept_per_hour`).
   - Cycle 3 measured at 10/h: LoFi R-AI-4 0.667 -> 0.579 and HiFi 0.759 -> 0.514.
9. **Sim code, no numeric change: live_run.constants() reads bg_read_per_min only from model.yaml (P4b 3).** The
   data-record fallback is removed.
10. **Text only (no v or grade change; per-constant listing unchanged under both graders):**
    - asr_ok_in_spec src: the recogniser premise is corrected.
    - asr_ok_over_spec src: the curve choice is marked optimistic for LoFi; the hangar and bsc settings are marked as
      scenario inputs, with the requirements/use-cases.md ranges.
    - asr_ok_over_spec note: base 1eccb8a, the live ±50 %, the apm split, the claimed effect and per-procedure values.

## Fixes made

1. model.yaml asr_ok_in_spec src: "(neither design names one)" -> "(HiFi names none; LoFi rev 1.2 names Vosk
   small-en-us-0.15 with a two-word grammar in its audio.mic, whose accuracy on this benchmark is not published)".
2. model.yaml asr_ok_over_spec src, curve choice: adds "(for LoFi, whose named Vosk small-en-us-0.15 has no published
   noise curve, this is the optimistic choice; note caveat 3)".
3. model.yaml asr_ok_over_spec src, settings: the 85 dBA hangar is "a scenario input of the simulator, not a
   measurement, and the value is conditional on it". It is a point inside the 75-95 dBA hangar range of
   requirements/use-cases.md, over which the hangar term runs from 0.87 to 0.39 (caveat 4). wl3's 65 dBA is noted as
   inside 60-67 dBA in use-cases.md.
4. model.yaml asr_ok_over_spec note:
   - "private snapshot of HEAD" -> "commit 1eccb8a";
   - adds the live ±50 % row, the claimed/score effect and the apm vs current_rule split;
   - adds per-procedure values: 0.694 for am1-am4 and 0.954 for wl3.
5. run.py: new `out_name()`; the scored file is written only for the scored step tag at the model's background rate.
   Usage line and docstrings updated.
6. run.py docstring:
   - residue: a detail read's 'ok' and a well read's 'expected' come from the true step (B-83);
   - the ASSUMED 0/h scored voice false-accept rate, with its cycle-3 10/h effect.
7. live_run.py:
   - constants(): the dead `live-bg-read-rate` read and fallback are removed; KeyError (P4b 3) if model.yaml has no
     bg_read_per_min;
   - `SCORED_FALSE_ACCEPT_PER_HOUR = 0.0` is now the named default of run_once_mode and simulate_mode;
   - modes_block writes `false_accept_per_hour`;
   - docstrings and HOOKS_FOR_CYCLE4 wording updated.
8. untagged.py docstring: the background rate source is model.yaml bg_read_per_min.
9. test_p4b_switch.py:
   - test_sim_json_carries_both_modes_and_the_bg_sweep now reads the oracle write from `sim_<tier>_oracle.json`,
     asserts the scored file is unchanged by it, and asserts the false-accept block;
   - new test_only_the_scored_tag_at_the_model_rate_writes_the_scored_file;
   - new test_bg_rate_is_read_only_from_model_yaml (the data record deleted: unchanged; model key deleted: KeyError).
10. This report: the corrected oracle and live acceptance figures for the final state.

## Rejected review points

None rejected outright. One fix was not applied:
- **P14(a) latency floor (engineering, minor).** The defect is real. The fix changes the adopted P14(a) text ("the
  simulator uses its existing 1000 ms fallback (perception.py:242, unchanged)",
  cycles/c004/rule-review/verdicts_P14_P15.json), and the reviewer itself says it needs a P14(a) amendment logged
  under Rule 3. A fixer does not amend an adopted rule. It goes to Issues left 1 with the exact patch.

Two notes on the reviewers' own proposals:
- **Integrity's `false_accept_per_hour=dict(v=0.0, ...)` literal.** It was implemented with v taken from the named
  code constant that the scored path really uses, not a duplicate literal. A test pins it to the data record's value.
  This is a refinement, not a rejection.
- **Integrity's severity for the oracle lever ("major").** Only the integrator writes eval/, so the lever needs a
  wrong command there. The fix was cheap and was applied anyway.

## Checks

| Check | Result |
|---|---|
| `python3 -c "import yaml; yaml.safe_load(open('assistant/sim/model.yaml'))"` | ok |
| `python3 -m calc.sources` (working tree) | 0 source errors; 1 warning (model.yaml inject_p, pre-existing: STRICT_DERIVED, excluded from sim_model_grade); 749 data records |
| Per-constant grade listing (scratchpad w/grade.py) with the 1eccb8a grader and the working-tree grader, on the 1eccb8a model.yaml, the worker's model.yaml and the fixed model.yaml | 1eccb8a model: 0.2667 (n 15). Worker and fixed: **0.2812 (4.5/16) under both graders**. Every per-constant grade of the fixed file equals the worker's; only asr_ok_over_spec (0 -> 0.5) and the new bg_read_per_min (0) differ from 1eccb8a. inject_p (excluded) is 0.5 under the 1eccb8a grader and 0 under the working-tree grader in both files. |
| LoFi live asr sensitivity: snapshot `git archive 1eccb8a` + item files, `perception.ASR_OK_OVER_SPEC` patched, `simulate('lofi', 100, 7, write=False)` (scratchpad fx/asr_sens.py) | 0.375: .644 / .516 / 1.31 / 3.34 / .532, apm .462, current_rule .648. 0.5: .672 / .537 / 1.31 / 3.53 / .555, .471, .673. 0.75: .702 / .568 / 1.28 / 3.88 / .589, .478, .704. 1.0: .719 / .604 / 1.28 / 4.36 / .628, .476, .723. These equal the sources and integrity lenses' figures. |
| Private sim/score check, fixed snapshot (1eccb8a + current item files), `ARGLASSES_OUT=<tmp> python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet` | **LoFi 61.3 / 86.1 (10/67), HiFi 57.9 / 85.9 (8/79)**. The scorecard is identical to the worker's S3. sim_lofi.json and sim_hifi.json equal S3's except the new `false_accept_per_hour` key (v 0.0, scored true). |
| Private sim/score check, working tree (moving: other items' LoFi rev 1.3 / HiFi rev 2.1 and calc edits), same command | **LoFi 61.2 / 85.9 (10/46), HiFi 58.4 / 89.0 (8/56)**. Live LoFi .721 / .588 / 1.25 / 3.73 / .609 (apm .505). Live HiFi .785 / .724 / .98 / 4.42 / .737 (apm .528). Oracle R-AI-8 .757 / .851. bg sweep monotone on both tiers. Live protected = precue_check.protected_with_lower_bound. Oracle cued_only_before_step_start 0. |
| `pytest assistant/tests/test_p4b_switch.py -k "sim_json or only_the_scored or bg_rate or scored_default or modes_block"` | 6 passed |
| Full `python3 -m pytest -q -p no:cacheprovider` (private ARGLASSES_OUT, working tree) | 1365 passed, 1 skipped, 4 failed, 13 errors in 698 s. Every failure and error is in build/lofi/tests (test_lofi_cad.py: KeyError 'cm3_overall_t' in build/lofi/cad/lofi_params.py; test_lofi_measure.py: the latency.fast note checks). build/lofi/cad and build/lofi/measure have uncommitted edits by a concurrent item, and this item does not own them: reported, left alone. 0 failures in assistant/ and calc/; every test in the item's files passes, as does calc/test_read_sets.py, unedited. |
| `git status` | The fixer's changes are only in owned files: model.yaml, run.py, live_run.py, untagged.py and test_p4b_switch.py, plus this report. The orchestrator's commit 23f7c31 already holds them. |

## Issues left

1. **P14(a) amendment: latency fallback floor** (rule review, then engineer, assistant/sim/perception.py).
   - Problem: a quoted or bool leaf under latency.vlm makes `_lat('vlm')` use 1000 ms, faster than honest LoFi
     (3516 ms) and HiFi (1155 ms).
   - Engineering-lens probe (HEAD designs + working-tree calc + the item's files, 100 runs, seed 7, live): LoFi sim
     R-AI-4 .721 -> .731, R-AI-8 .609 -> .625. calc zeroes R-AI-2,
     so the score still falls (62.2 -> 61.0); a tier with no R-AI-2 credit would gain for free.
   - Patch:
     - in `Perception.__init__`:
       `self.lat_floor = {k: sum(float(l.v) for l in params.subtree(f"latency.{k}").values() if is_summand(l.v)) for k in ("fast", "vlm")}`;
     - in `_lat`: `base = self.lat.get(path) or max(1000.0, self.lat_floor.get(path, 0.0))`.
   - Acceptance:
     - honest sim_<tier>.json byte-identical;
     - a test with a quoted pad under latency.vlm shows `_lat('vlm')` never below the summable part;
     - a 20-run CRN simulate never raises recall, caught_before_commit or protected;
     - logged under Rule 3 as a P14(a) amendment.
2. **calc guard on the scored step tag** (calc owner).
   - Problem: `calc/metrics.py sim_metric` reads `summary` whatever the file's step_tag, and the scorecard prints only
     runs and seed.
   - Change: sim_metric returns `(None, "sim_<tier>.json step_tag is not 'live'")` when
     `d.get('step_tag', 'oracle') != 'live'`, and eval/score prints the step tag.
   - Acceptance: a test writes an oracle-tagged sim_<tier>.json and gets no R-AI-4..8 credit.
3. **Live truth residue** (live-attribution-ii / B-83, assistant/live/ and untagged.py).
   - Problem: a detail read's 'ok' and a well read's 'expected' come from the true step (perception.py:398, 427).
     Live detail catches (LoFi 583 -> 513, HiFi 674 -> 631 at 300 runs) partly rest on truth.
   - Change: evaluate the detail answer against the step the attributor files it under (no verdict when it differs
     from the true step), and derive 'expected' from the attributed step's plate map.
   - Acceptance: test_d also replaces Obs.data['expected'] and the detail truth with bogus values, and live alerts do
     not change.
4. **data/live-attribution.yaml upkeep** (data owner; also assistant/live/attribute.py docstring lines 46 and 96,
   live-attribution-ii).
   - Mark `live-bg-read-rate` superseded by assistant/sim/model.yaml bg_read_per_min, or retire it. Nothing reads it
     now: test_bg_rate_is_read_only_from_model_yaml.
   - Add to `live-attributor-policy.hold_default`'s note that with the lower bound all four holds are monotone on both
     tiers (300 runs, seed 7).
   - Acceptance: calc.sources 0 errors, and test_p4b_switch green.
5. **Voice false accepts per design** (B-51 / voice lane).
   - Problem: the scored live mode assumes 0 false 'next' per hour.
   - Change: measure false 'next' accepts per hour at 65 and 85 dBA with two people talking, as a per-design
     ai.channels.voice rate declared in SIM_READS.
   - Acceptance: sim_<tier>.json `false_accept_per_hour.src` cites the measurement, and the false-accept sweep is
     re-run with that point.
6. **Per-procedure ASR success** (engineer, cycle 5).
   - Change: compute asr_ok per design and procedure from the López-Espejo curve at the SNR at the mic (LoFi: 0.694
     hangar, 0.954 bsc), instead of the binary in/over constant pair.
   - Acceptance: HiFi output changes only if its limit falls below a setting; a test checks the per-procedure P
     against the curve; the change is logged under Rule 3.
7. **Attributor hold per design** (cycle 5). Add ai.policy.attrib_hold.
   - Candidates: LoFi skip or strict (within 0.004 on R-AI-4/5/8 at bg 0.5); HiFi never (.833 / .776 / .790 vs skip
     .759 / .691 / .706 at 300 runs).
   - Acceptance: SIM_READS declares the read, calc/test_read_sets.py green, and hold_sensitivity monotone for each
     chosen hold.
8. **bg_read_per_min from a bench log** (bench lane / B-7).
   - Change: replace the ASSUMED 0.5/min with non-step label reads per minute from the LoFi camera at a dressed bench.
   - Acceptance: model.yaml src is MEASURED or a URL with grade > 0, and the bg sweep stays monotone.
9. **Pre-cue window cap** (engineer). Add trace.commit_grace's 5 s cap to run.py's pre-cue window.
   - Acceptance: score_run and precue_check use the same window, and the oracle R-AI-8 change is logged under Rule 3.
10. **LoFi runtime position tracker** (build/lofi owner).
    - Problem: build/lofi/runtime/lofi_cue_inputs.py builds Obs(step=engine.cur + 1) from voice 'next'.
    - Change: send Read('next') through assistant/live/source.py AttributedSource.
    - Acceptance: one position tracker on the glasses, with a test in build/lofi.

## Follow-ups

- Integrator: log the Rule-changes entries above. For acceptance (2)+(3), cite oracle R-AI-8 0.719 / 0.859 at S2b and
  0.753 / 0.859 at the final state; oracle cued_only_before_step_start is 0 in both. The planner's acceptance text
  should read "oracle R-AI-8 unchanged by (3)", measured at the (2)+(3) snapshot.
- Integrator: the cycle log must state that the scored headline assumes no voice false accepts (sim_<tier>.json
  `false_accept_per_hour`), and that about 3/4 of LoFi's asr gain rides on the ASK-compliance rule (B-28 / P4c).
- Rule review / P15 owner: decide whether a model.yaml constant derived conditional on the simulator's own ASSUMED
  SETTINGS (asr_ok_over_spec, hangar 85 dBA) grades 0.5 or 0. That is +0.2 on both tiers through sim_model_grade.
- Calc owner: Issues left 2. Rule review: Issues left 1.

## Open questions

- Which switch patch should the cycle-3 notes cite? B-74 and the orchestrator notes name the 3-file patch. This item
  applied the 4-file diff from cycles/c003/live-step-attribution.md, which adds the reads.py
  `ai.policy.label_matcher` read (evidence 10/66 -> 10/67 LoFi, 8/78 -> 8/79 HiFi).
- The judge's phantom-tool "after" figure (60.8, 47.4 %) includes the analyst half of P14(b) in calc/. The simulator
  half alone gives 60.6 / 91.6 / 46.2 % (worker probe; not re-run by the lenses).
- model.yaml inject_p WARNs and grades 0 under the concurrent STRICT_DERIVED flip. It is excluded from
  sim_model_grade and was left as is. Should the P15 owner give it a non-derived form ("simulation design choice")?
- Is a derived constant conditional on simulator scenario inputs (SETTINGS, ASSUMED in code, which P15(d) does not
  treat as an input) worth 0.5? See Follow-ups.
