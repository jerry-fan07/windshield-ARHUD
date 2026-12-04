# Cycle 2 item sim-honesty-2: Simulator honesty part 2 (B-23): no early credit from the step channel and gates, step-report delay after completion, connected-tool ranges, no reward for step noise

Role: engineer. Backlog: B-23. Targets: R-AI-4, R-AI-5, R-AI-7, R-AI-8, STATE technical risk 1 (simulator realism).
Fixer pass 2026-12-04, after the worker and three red-team lenses (sources, engineering, integrity).

## Summary

The simulator can no longer credit catches it cannot make through these levers:
- the step channel and its gates;
- alerts that fire before their error;
- a step-report time before the step is complete;
- connected tools reading values outside their range, or on a step they cannot reach;
- tools with no known range.

Raising step `fp_per_min` no longer raises recall, before-commit or protected on either tier.

The fixer acted on all 19 review problems:
- **2 major integrity problems fixed.** A tool that cannot reach a step's expected value is not on that step. A tool kind with no range found now gets no tool credit.
- **1 major sources problem fixed.** LoFi's step delay is marked ASSUMED in the sim output.
- **Count and detail readings now confirm the engine's position** (engineering lens).
- **An entry range can narrow a record's range but never widen it.**
- **Smaller fixes:**
  - a negative design delay is refused;
  - wrong_order errors get the right error time;
  - record tags are kept in the sim output;
  - wording and test corrections.
- **One refuted claim corrected.** The trust_sequence residual has been re-measured on the final code.

Honest regression for the whole item, on the current tree (300 runs, seed 7; before = HEAD 20dad34 versions of engine.py, perception.py and run.py; one scratch copy):

| Tier | Score before -> after | R-AI-5 before-commit | Mean change over seeds 7-10 |
|---|---|---|---|
| HiFi | 61.0 -> 60.5 | 0.788 -> 0.774 | -0.016 |
| LoFi | 66.6 -> 66.6 (all credits stay 1.00) | 0.733 -> 0.700 | -0.030 |

The absolute scores include concurrent BOM and design edits by other items. Only the deltas belong to this item.

## Files

Edited (all owned):
- `assistant/engine.py`
- `assistant/sim/perception.py`
- `assistant/sim/run.py`
- `assistant/tests/test_sim_honesty.py` (new in this item; 18 test functions, 22 test cases)

Not edited: `assistant/tests/test_engine.py`, `test_sim.py` and `test_sim_coverage.py` pass unchanged. Nothing was edited in model.yaml, events.py, designs/, data/, requirements/ or procedures/. No YAML was written.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity.

| # | Claim (worker) | Source | S | E | I | Fix / current status |
|---|---|---|---|---|---|---|
| 1 | On HEAD code at 150 runs per procedure, seed 7: 102/2,110 LoFi and 78/1,903 HiFi ASKs fired before their step started | MEASURED, scratch early.py on HEAD 20dad34 code | confirmed | confirmed | confirmed | No change. Final code: 0 early ASKs; every refused early alert is an aseptic ALERT |
| 2 | HEAD rewarded step noise (LoFi before-commit 0.724/0.746/0.761/0.791 over fp 0/0.1/0.3/1.0; HiFi 0.798 -> 0.833) | MEASURED, sweep on HEAD copy, 300 runs, seed 7 | confirmed | confirmed | confirmed (LoFi half) | No change |
| 3 | After the change the sweep falls steadily | MEASURED, sweep on worker code | confirmed | confirmed | confirmed | Re-measured on the final code (Rule changes, "Noise sweep"). Still monotone falling on both tiers |
| 4 | Run by run, a higher step fp_per_min yields a subset of the alerts | test_step_noise_only_removes_alerts_per_run; poisson_quantile nesting | - | confirmed (structure) | confirmed | No change; the test still passes |
| 5 | HiFi step delay 20.4 s by rule (ii) | data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s (https://arxiv.org/pdf/2310.17323v1#page=8 Table 4) | confirmed (note: 22.4 s on all recordings, a 2 s optimism on clean runs) | confirmed | confirmed | No change. Follow-up for designer-hifi |
| 6 | LoFi delay 15.5 s by rule (iii); smallest psr_delay_s in the data file | data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s (https://arxiv.org/pdf/2510.12385v1#page=14 Table 1) | confirmed as worded | confirmed | confirmed as worded | The src now starts with "ASSUMED:" (problem S-1) |
| 6b | Docstring: 15.5 s is "the smallest published delay" | same | **refuted**: 14.2 s (STORM-PSR spatio-temporal stream) and 14.9 / 14.4 s (IndustReal B1) are published | - | refuted in a problem (I-5) | Reworded to "the delay of the best-F1 published recogniser (F1 0.901), the smallest psr_delay_s recorded in data/". Lower-F1 variants are named. The test assertion `d == min(published)` was removed. The fixer re-read both PDFs with pdftotext: 14.2 / 15.5 / 88.6 s and 14.9 / 14.4 / 22.4 / 20.4 s |
| 7 | No published completion-to-report delay for a VLM step recogniser | scout (arXiv 2510.16989v1, 2605.04227, 2506.00717v2, 2611.25567, 2406.11816v1) | confirmed (all five papers checked) | unverifiable | unverifiable | Marked ASSUMED in step_delay_src and the docstring |
| 8 | NorTronic torque_ftlb range [14.75, 147.5]; AM-1 150 lies outside it, so the tool delivers nothing | data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range (UNVERIFIED) | confirmed | confirmed | confirmed but incomplete: the seat wrong value 75 lies inside the range and was still tool-read | Fixed: a tool is on a step only if the step's expected value is in its range (problem I-1). The UNVERIFIED tag is now kept in the src (S-4) |
| 8b | Out of range, the NorTronic delivers no reading | modelling rule (plan) | unverifiable (norbar.com 403/404) | - | - | Still unverified. Researcher follow-up: overload behaviour |
| 9 | ME203E mass_g has no range and is credited unbounded | data/hifi-parts.yaml#mettler-toledo-me203e | confirmed | confirmed | confirmed; flagged as an optimistic default | Fixed: no range found = no tool credit (I-2 / E-5). The current HiFi design has switched to the Sartorius BCE323i, whose record has mass_g_range [0.001, 320], so there is no effect on the live tree |
| 10 | Rule changes table (300 runs, seed 7): HiFi 58.2 -> 57.8, LoFi 65.1 -> 65.1, ... | MEASURED, scratch copy | confirmed (LoFi absolute 64.1 on the tree at review time) | confirmed | confirmed | Superseded by the final-code tables below. The fixer reproduced the worker's table exactly (H_PRE, H_WRK) |
| 11 | Scratch input hashes equal HEAD 20dad34 | sha256sum | confirmed | confirmed | confirmed | The live tree has since moved; both input sets are reported below |
| 12 | Early alerts refused: LoFi 23, HiFi 25, all aseptic ALERTs; 5 / 4 injections only early | sim_<tier>.json early_alerts | confirmed | confirmed | confirmed | Unchanged on the final code (HiFi 6 injections only early on the current tree) |
| 13 | Mean deltas over seeds 7-10 (LoFi recall -0.063, ...; HiFi -0.032, ...) | MEASURED | confirmed | confirmed | confirmed | Reproduced exactly (H PRE -> WRK). Final-code deltas are below |
| 14 | Attribution at seed 7 (engine rule main driver; tool range costs HiFi wrong_value before-commit 0.832 -> 0.806) | leave-one-out | confirmed | confirmed | confirmed | The fixer's own leave-one-out is below |
| 15 | With trust_sequence true, noise raises before-commit 0 -> 0.1/min (LoFi 0.713 -> 0.714, HiFi 0.814 -> 0.819) | MEASURED, scratch sweep | - | **refuted** (LoFi 0.713 -> 0.718, HiFi 0.814 -> 0.815) | **refuted** (same figures) | Re-measured on the final code, 150 runs, seed 7. HEAD-20dad34 inputs: LoFi 0.713 -> 0.717, protected 0.735 -> 0.740, FA/h 3.62 -> 4.33; HiFi 0.804 -> 0.803 (no residual), FA/h 1.67 -> 2.73. Current tree: LoFi 0.703 -> 0.708, protected 0.725 -> 0.730; HiFi 0.782 -> 0.783, protected 0.805 -> 0.806 |
| 16 | Both designs set trust_sequence false | designs/*/params.yaml ai.policy.trust_sequence | confirmed | confirmed | confirmed | Still true on the live tree |
| 17 | Every summary key eval/score.py and calc/metrics.py read is still present | key-set comparison | confirmed | confirmed | confirmed | Re-checked on the final code: nothing missing. New keys: early_alerts, step_delay_s, step_delay_src, tool_ranges, summary.early_alerts_refused |
| 18 | Each fix has a test that fails when reverted | mutation runs | - | confirmed | confirmed | Re-run for every fixer change (Checks) |
| 19 | pytest 216 passed; calc.sources 0 errors | runs | confirmed | confirmed | - | Now 314 passed (concurrent tests added); 0 source errors on 636 records |

## Rule changes

All changes are in simulator and engine code. No model.yaml constant, requirement or design value changed. Each rule is listed with its source; effects are at 300 runs, seed 7.

Worker rules, kept:
1. **Scoring (run.py).** An alert matches an injected error only if alert.t >= the error's time. For an omission that is the start of the omitted step. An early ALERT is a false alarm. The count is reported unscored as `summary.early_alerts_refused`. Source: B-23; the plan's measurement, reproduced.
2. **Engine (engine.py).** A step_seen never moves the confirmed position `cur`, so it opens no gate, shows no pre-cue and starts no timer. Source: B-23. Before this item, the HEAD noise sweep raised LoFi before-commit from 0.724 to 0.791. PSR recognisers report 15.5-22.4 s after completion, and IndustReal Eq. 5 counts an earlier report as a false positive (https://arxiv.org/pdf/2310.17323v1#page=4).
3. **Perception (perception.py).** A true step_seen arrives at step end + delay + path latency. The delay is resolved in this order: design `ai.channels.step.delay_s`, else the psr_delay_s of the record that `step.recall.src` cites, else #chan-step-ondevice-stormpsr.psr_delay_s.
4. **Perception.** A tool delivers a value only inside its range. Out of range, the camera text path reads it.
5. **Random numbers.** Spurious recognitions come from their own nested generator. Notice draws are made once per check.

Fixer rules, new or changed. Each effect is measured by leave-one-out against the final code, on HEAD-20dad34 inputs:

6. **Engine: count and detail readings confirm the engine position**, like object, value and well readings.
   - Why: each is read from the work of that step. The simulator emits them only for a performed step (perception.py `if not s.performed: continue`). The item's list of confirming signals includes "evidence for the commit step or a later step".
   - LoFi: R-AI-4 0.800 -> 0.822, omission recall 0.527 -> 0.625, R-AI-7 3.52 -> 3.72. R-AI-5, R-AI-6 and R-AI-8 are unchanged.
   - HiFi: R-AI-4 0.848 -> 0.852, R-AI-7 3.70 -> 3.74. R-AI-5 and R-AI-8 are unchanged.
   - It does not touch the step channel, so the noise sweep stays monotone.
7. **Perception: a connected tool is on a step only if the step's expected value lies inside its range.** It reads only if the true value is inside the same tool's range too.
   - Why: a wrench that cannot reach the specified 150 lbf ft is not the wrench used for that step. Without this rule, the NorTronic read AM-1 seat_torque_wrong (75) in 298 of 300 HiFi runs while never reading the correct 150 (integrity lens). The tool appeared only when the error did.
   - Sources: data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range [14.75, 147.5] (UNVERIFIED); assistant/procedures/am1_wheel.yaml torque_seat expected 150 / wrong 75.
   - HiFi, HEAD-20dad34 inputs, rule off -> on: R-AI-4 0.860 -> 0.852, R-AI-5 0.789 -> 0.779, R-AI-8 0.811 -> 0.803, score 57.8 -> 57.6, claimed 91.3 -> 91.0. seat_torque_wrong before-commit 0.987 -> 0.632, protected 0.705 after.
   - HiFi, current tree, rule off -> on: R-AI-5 0.789 -> 0.774, score 60.8 -> 60.5.
   - LoFi has no tools.
8. **Perception: a tool kind with no range found gets no tool credit.** It was credited unbounded.
   - Why: instruction 5 says "a tool credits a value only if the true value lies inside the tool's range". An unknown range cannot show that. This also closes a lever: a design could repoint `kinds.src` at a record without a range and regain unbounded credit.
   - HiFi on HEAD-20dad34 inputs (ME203E balance, no mass_g_range): R-AI-5 0.784 -> 0.779, R-AI-8 0.808 -> 0.803, R-AI-7 3.47 -> 3.74. WL-4 asks/h 3.29 -> 6.58; wrong_mass before-commit 0.99 -> 0.816.
   - Current tree: no effect. The HiFi design now uses the Sartorius BCE323i, and data/hifi-parts.yaml#sartorius-entris-ii-bce323i-1s.mass_g_range is [0.001, 320].
9. **Perception: an optional entry `range:` is intersected with the record's `<kind>_range`.** It can narrow the range, never widen it. An entry range alone is used only when the record has none. No score effect: neither design sets an entry range.
10. **Perception: a design `ai.channels.step.delay_s` < 0 raises ValueError.** A report before completion is a false positive (IndustReal Eq. 5, https://arxiv.org/pdf/2310.17323v1#page=4). No score effect.
11. **Perception: output strings.**
    - step_delay_src for rule (iii) starts with "ASSUMED:" and says no VLM delay is published.
    - Tool range srcs keep the record's tag, e.g. "(UNVERIFIED)".
    - No score effect.
12. **Scoring (run.py): for wrong_order the error time is the earlier start of the swapped pair** (`error_time()`). trace.py sets inj.t to the later start, which would have refused a true sequence ALERT as early. Latency uses the same time. No score effect: no procedure injects wrong_order.

### Table A: current tree (the spec's measurement)

One scratch copy of the live tree, taken 2026-12-04 about 23:20 UTC. Input sha256 in the copy:
- model.yaml: b03324eca23b6b4fdfd20682561a2111dda716e7b3f52fccd6c6b17b597d7c99
- designs/lofi/params.yaml: 94e76af116643091f96f8f6a84bd948fba25fed19dd868389b0f36202cbe54fc
- designs/hifi/params.yaml: 4d43e37cb7fe9c92cdb9c6dd689c444f7e7aa77980a18bc5c5197b912a746b62

The three code versions:
- **before**: engine.py, perception.py and run.py from `git show 20dad34:...`;
- **worker**: the same three files from the 6586481 snapshot. That snapshot's perception.py already holds the fixer's source-string edits and the entry-range intersection, but still the worker's tool_reads and engine. It is functionally the worker's code: on HEAD-20dad34 inputs it reproduces the worker's 300-run table and seed deltas exactly;
- **after**: the final working tree.

Credit is in brackets.

| Metric | LoFi before | LoFi worker | LoFi after | HiFi before | HiFi worker | HiFi after |
|---|---|---|---|---|---|---|
| R-AI-4 recall | 0.856 (1.00) | 0.797 (1.00) | 0.819 (1.00) | 0.884 (0.96) | 0.855 (0.89) | 0.848 (0.87) |
| R-AI-5 before commit | 0.733 (1.00) | 0.700 (1.00) | 0.700 (1.00) | 0.788 (0.86) | 0.789 (0.86) | 0.774 (0.83) |
| R-AI-6 FA/h | 0.92 (1.00) | 0.91 (1.00) | 0.91 (1.00) | 0.62 (1.00) | 0.60 (1.00) | 0.60 (1.00) |
| R-AI-7 asks/h | 4.48 (1.00) | 3.46 (1.00) | 3.68 (1.00) | 4.11 (1.00) | 3.47 (1.00) | 3.59 (1.00) |
| R-AI-8 protected | 0.761 (1.00) | 0.725 (1.00) | 0.725 (1.00) | 0.812 (0.78) | 0.810 (0.78) | 0.798 (0.75) |
| Score / claimed | 66.6 / 92.1 | 66.6 / 92.1 | 66.6 / 92.1 | 61.0 / 90.1 | 60.7 / 89.7 | 60.5 / 89.2 |
| Omission recall / before | 0.720 / 0.492 | 0.527 / 0.422 | 0.625 / 0.422 | 0.760 / 0.593 | 0.685 / 0.611 | 0.681 / 0.592 |
| Wrong value recall / before | 0.900 / 0.726 | 0.830 / 0.665 | 0.861 / 0.665 | 0.940 / 0.791 | 0.912 / 0.794 | 0.912 / 0.781 |
| Early alerts refused (unscored) | - | 23 | 23 (all aseptic ALERTs; 5 injections only early) | - | 25 | 25 (all aseptic ALERTs; 6 injections only early) |
| step_delay_s | - | 15.5 | 15.5 (ASSUMED stand-in) | - | 20.4 | 20.4 |

Per procedure, asks/h then FA/h, before -> after:

| Procedure | LoFi | HiFi |
|---|---|---|
| AM-1 | 2.39, 0.64 -> 1.89, 0.58 | 1.26, 0.12 -> 1.53, 0.12 |
| AM-2 | 2.78, 0.88 -> 1.28, 0.97 | 3.33, 0.26 -> 2.77, 0.15 |
| AM-3 | 2.29, 0.45 -> 1.27, 0.44 | 2.39, 0.12 -> 1.65, 0.13 |
| AM-4 | 3.00, 0.16 -> 2.06, 0.21 | 3.22, 0.02 -> 2.63, 0.02 |
| WL-1 | 12.37, 0.20 -> 12.05, 0.34 | 11.75, 0.35 -> 11.35, 0.31 |
| WL-2 | 15.78, 1.80 -> 14.82, 1.50 | 18.92, 1.05 -> 14.29, 0.94 |
| WL-3 | 3.73, 5.85 -> 3.09, 5.67 | 3.46, 5.55 -> 3.27, 5.70 |
| WL-4 | 7.05, 0.47 -> 6.42, 0.40 | 4.15, 0.24 -> 3.22, 0.16 |

### Table B: HEAD-20dad34 inputs (continuity with the worker's and reviewers' tables)

Built with `git archive 20dad34`. Input sha256:
- model.yaml: 16ab198f09be1be09cd10c81cd0889192207cf570d5b555acf800c0c717f3229
- designs/lofi/params.yaml: c3868bc7ae088868f749210433abee8be25d9e6232e8ae830ba59d27476f87c0
- designs/hifi/params.yaml: 232c25e15b24ad919be8cd9346c2a297f5469da8ba092157c8aaf6a4eb4560f9

| Metric | LoFi before | LoFi worker | LoFi after | HiFi before | HiFi worker | HiFi after |
|---|---|---|---|---|---|---|
| R-AI-4 | 0.862 (1.00) | 0.800 (1.00) | 0.822 (1.00) | 0.894 (0.98) | 0.858 (0.89) | 0.852 (0.88) |
| R-AI-5 | 0.746 (1.00) | 0.711 (1.00) | 0.711 (1.00) | 0.802 (0.89) | 0.794 (0.88) | 0.779 (0.84) |
| R-AI-6 | 0.92 | 0.91 | 0.91 | 0.58 | 0.62 | 0.63 |
| R-AI-7 | 4.48 | 3.52 | 3.72 | 4.08 | 3.42 | 3.74 |
| R-AI-8 | 0.773 (1.00) | 0.736 (1.00) | 0.736 (1.00) | 0.826 (0.81) | 0.816 (0.79) | 0.803 (0.76) |
| Score / claimed | 65.1 / 93.3 | 65.1 / 93.3 | 65.1 / 93.3 | 58.2 / 92.2 | 57.8 / 91.4 | 57.6 / 91.0 |
| Omission recall / before | 0.724 / 0.496 | 0.527 / 0.422 | 0.625 / 0.422 | 0.785 / 0.615 | 0.691 / 0.611 | 0.672 / 0.585 |
| Wrong value recall / before | 0.899 / 0.733 | 0.836 / 0.675 | 0.864 / 0.675 | 0.934 / 0.800 | 0.916 / 0.806 | 0.911 / 0.773 |
| Early alerts refused | - | 23 | 23 | - | 25 | 25 (4 injections only early) |

Per procedure on these inputs, asks/h then FA/h, after:
- LoFi: AM-1 1.89, 0.58; AM-2 1.28, 0.97; AM-3 1.27, 0.44; AM-4 2.06, 0.21; WL-1 12.05, 0.34; WL-2 14.82, 1.50; WL-3 3.67, 5.67; WL-4 6.42, 0.40.
- HiFi: AM-1 1.52, 0.12; AM-2 2.46, 0.12; AM-3 1.61, 0.16; AM-4 2.56, 0.01; WL-1 10.78, 0.41; WL-2 14.34, 0.91; WL-3 3.20, 5.84; WL-4 6.58, 0.15.
- HiFi WL-4 asks/h is high on these inputs only because the ME203E balance has no range (rule 8).
- The "before" and "worker" rows are in the worker's report and reproduce it exactly.

### Mean change over seeds 7-10 (300 runs per seed)

| Comparison | Tier | Recall | Before-commit | Protected | Asks/h | FA/h |
|---|---|---|---|---|---|---|
| Whole item, current tree (before -> after) | LoFi | -0.042 | -0.030 | -0.035 | -0.83 | -0.01 |
| | HiFi | -0.029 | -0.016 | -0.015 | -0.59 | -0.01 |
| Whole item, HEAD-20dad34 inputs | LoFi | -0.042 | -0.031 | -0.036 | -0.80 | -0.02 |
| | HiFi | -0.033 | -0.022 | -0.022 | -0.31 | +0.02 |
| Fixer pass alone (worker -> after, HEAD-20dad34 inputs) | LoFi | +0.021 | 0.000 | 0.000 | +0.22 | 0.00 |
| | HiFi | -0.001 | -0.012 | -0.010 | +0.36 | +0.01 |

Seed spreads for the fixer pass alone:
- LoFi recall: +0.018 to +0.024.
- HiFi before-commit: -0.017 to -0.004.

Worker -> after is the most robust measure of what the fixer changed.

### Noise sweep, final code

fp_per_min 0 / 0.1 / 0.3 / 1.0, 300 runs, seed 7, common random numbers, in-memory params. Recall, before-commit and protected fall monotonically on both tiers and both input sets.

| Inputs | Tier | Recall | Before-commit | Protected | Asks/h | FA/h |
|---|---|---|---|---|---|---|
| Current tree | LoFi | 0.821 / 0.819 / 0.817 / 0.814 | 0.702 / 0.700 / 0.697 / 0.695 | 0.727 / 0.725 / 0.722 / 0.720 | 3.71 -> 3.57 | 0.91 flat |
| | HiFi | 0.849 / 0.847 / 0.844 / 0.841 | 0.776 / 0.774 / 0.770 / 0.767 | 0.800 / 0.797 / 0.794 / 0.791 | 3.60 -> 3.50 | 0.60 flat |
| HEAD-20dad34 | LoFi | 0.824 -> 0.816 | 0.712 -> 0.705 | 0.738 -> 0.731 | - | - |
| | HiFi | 0.853 -> 0.843 | 0.780 -> 0.771 | 0.804 -> 0.795 | - | - |

The fall in asks/h as noise rises is the remaining R-AI-7 lever (Issues left).

With trust_sequence true (neither design), 150 runs, seed 7, fp 0 -> 0.1 -> 1.0:

| Inputs | Tier | Before-commit | Protected | FA/h |
|---|---|---|---|---|
| Current tree | LoFi | 0.703 -> 0.708 -> 0.689 | 0.725 -> 0.730 -> 0.711 | 3.61 -> 4.33 -> 4.88 |
| | HiFi | 0.782 -> 0.783 -> 0.770 | 0.805 -> 0.806 -> 0.792 | 1.66 -> 2.76 -> 4.40 |
| HEAD-20dad34 | LoFi | 0.713 -> 0.717 | 0.735 -> 0.740 | - |
| | HiFi | 0.804 -> 0.803 | 0.827 -> 0.826 | - |

Against the plan's expected effect:
- HiFi R-AI-5: -0.014 at seed 7 on the current tree and -0.016 mean, inside the expected -0.01 to -0.05.
- HiFi score: -0.5 on the current tree and -0.6 on HEAD-20dad34 inputs, at the edge of the expected -0.1 to -0.5.
- LoFi credits stay 1.00.
- R-AI-7 fell rather than rose, because gate ASKs no longer fire early.

## Fixes made

1. **S-1 (major), I-5: LoFi step_delay_src is now marked ASSUMED.**
   - The rule (iii) src reads: "ASSUMED: data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s as a stand-in (fallback: the record ai.channels.step.recall cites has no psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports 88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log".
   - The test asserts the "ASSUMED:" prefix.
2. **S-2, I-5: "smallest published delay" corrected** in the perception.py docstring, the FALLBACK_STEP_DELAY_REF comment and the test.
   - New wording: the best-F1 published recogniser, and the smallest psr_delay_s recorded in data/.
   - The docstring names the lower-F1 14.2-14.9 s variants and cites https://arxiv.org/pdf/2510.12385v1#page=14 and https://arxiv.org/pdf/2310.17323v1#page=8. The fixer verified both PDFs.
   - `assert d == min(published)` was removed.
3. **S-3, E-2, I-4: the test no longer locks in falling asks/h.**
   - The assertion that asks/h falls with step noise was replaced by a neutral non-vacuity check: the count of spurious recognitions is non-decreasing over the sweep, and greater than 0 at fp 1.0.
   - E-2's `len(set(asks)) > 1` was not used, because it would still tie the test to asks responding to noise.
4. **S-4: tool range sources keep their record tag.** `_record_spec` appends a spec tag, so sim_hifi.json reads "data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range (UNVERIFIED)". New test: test_tool_range_src_keeps_the_record_tag.
5. **E-1: count and detail readings confirm the engine position** (rule 6). Engine docstring and `_start` docstring updated. New tests on AM-4 and AM-1:
   - test_count_reading_confirms_the_position_and_opens_the_gate: a count on 'safety' with no voice opens the gate and ASKs about tension_dn, while a recognition of 'safety' does not.
   - test_detail_reading_confirms_the_position: a detail on 'lock' opens the gate for both torque steps.
6. **E-3: a negative design delay_s raises ValueError.** A test case was added to test_step_delay_resolution_order.
7. **E-4: wrong_order error time.** New `run.error_time()`, used by the early-match rule and by latency. Module docstring and early_alerts.rule updated. New test: test_wrong_order_error_time_is_the_earlier_start.
8. **I-1 (major): a tool must reach the expected value to be on the step** (rule 7).
   - `Perception.tool_reads(kind, value, expected)` requires one covering tool whose known range holds both values. This is stricter than I-1's suggested `tool_reads(expected) and tool_reads(value)`, which could mix two tools.
   - New test: test_tool_that_cannot_reach_the_expected_value_is_not_on_the_step (seat_torque_wrong 75: no tool reading, text reading of 75 present).
9. **I-2 (major), E-5 option (a): no range found = no tool credit** (rule 8).
   - `tool_reads` no longer accepts `r is None`. The src text reads "... : not credited (camera text path)".
   - The test asserts no tool readings.
10. **I-3: an entry range is intersected with the record range** (rule 9). An empty intersection credits nothing and says so in the src.
    - The test was rewritten as test_tool_range_on_the_entry_narrows_but_never_widens_the_record, covering three cases: [20, 30] narrows; [10, 200] does not widen to 150; an entry range alone is used when the record has none.
11. **I-7: stale `_start` comment fixed** ("a check reading may skip several").
12. **E-7: engine docstring no longer over-generalises.** It now says the PSR recognisers with a published delay report 15.5-22.4 s after completion (data records cited; IndustReal Eq. 5), and that no VLM delay is published, so LoFi uses the STORM-PSR stand-in.
13. **E-6, I and E refutations of claim 15:** the trust_sequence numbers were re-measured on the final code (Rule changes; Issues left).
14. **S-5:** the report states that the absolute LoFi score moves with concurrent design and BOM edits. On the copied tree it is 66.6 before and after. This item's LoFi score delta is 0.0.

## Rejected review points

No review point was rejected outright. Every problem was checked and either applied, or reported as an issue or follow-up when it lies outside the item's files: I-6 data notes, E-6 the trust_sequence lever, and the 8b NorTronic overload behaviour.

Two suggested code fixes were replaced by stricter equivalents:
- **I-1:** one tool must hold both the expected and the true value, not "any tool for each".
- **E-2:** the asks assertion was replaced by a count of spurious recognitions rather than `len(set(asks)) > 1`.

Measurement note: the fixer's "worker" baseline is the 6586481 snapshot. That snapshot already captured part of this fixer pass in perception.py (source strings, the delay check, the entry-range intersection), but not `tool_reads` or the engine. These pieces do not change any sim number for the current designs, and the snapshot reproduces the worker's and reviewers' 300-run tables exactly.

## Checks

| Check | Result |
|---|---|
| `cd arglasses && python3 -m pytest -q` (live tree, after all edits) | 314 passed. 216 at the worker's time; the rest are tests added concurrently by other items. All pass |
| `python3 -m pytest -q assistant/tests/test_sim_honesty.py` | 22 passed. Acceptance (a) to (e): test_step_noise_never_raises_catch_rates, test_step_noise_only_removes_alerts_per_run, test_true_step_reports_arrive_after_completion_plus_delay, test_out_of_range_tool_value_falls_back_to_text, test_no_simulated_match_precedes_its_error, test_alert_before_the_error_is_not_matched, test_spurious_early_gate_does_not_silence_the_true_gate, plus the fixer's new tests |
| Owned tests test_engine.py, test_sim.py, test_sim_coverage.py | pass unchanged |
| `python3 -m calc.sources` | 0 source errors; 636 data records |
| YAML validation | no YAML written by this item |
| Line length | no line over 120 characters in the 4 edited files |
| Mutation checks (scratch copy) | Each fixer change reverted makes its own test fail: count/detail start, detail start, expected-in-range, strict no-range, intersection, wrong_order time, tag, negative delay. Each worker fix reverted fails as well: engine rule (8 tests), early-match (3), mid-step reporting (2) |
| Private sim/score check | `ARGLASSES_OUT=<scratch> python3 -m assistant.sim.run --tier both --runs 300 --seed 7 && python3 -m eval.score --quiet`, run in one copy of the live tree and one `git archive 20dad34` copy, with before / worker / after code. Results are in Tables A and B. HiFi score 61.0 -> 60.5 (current tree) and 58.2 -> 57.6 (HEAD-20dad34 inputs). LoFi 66.6 -> 66.6 and 65.1 -> 65.1 |
| Seeds 8-10 | run for before, worker and after; mean deltas above |
| Leave-one-out of rules 6, 7 and 8 | on both input sets at 300 runs, seed 7; figures in Rule changes |
| Noise sweeps | with and without trust_sequence, on both input sets |
| sim_*.json key sets, before vs after | no key missing; new: early_alerts, step_delay_s, step_delay_src, tool_ranges, summary.early_alerts_refused |
| `git status` | no file outside the item's owned set was edited by this item. Snapshot commits by the orchestrator captured the edits; no git write was made by this item |

## Issues left

1. **trust_sequence noise lever (engineer, B-27 alert policy).** With `ai.policy.trust_sequence` true, step noise 0 -> 0.1/min still raises before-commit slightly. Current tree: LoFi 0.703 -> 0.708 and protected 0.725 -> 0.730; HiFi 0.782 -> 0.783. At the same time FA/h rises by about 0.7-1.1. Neither design uses trust_sequence, and closing the lever changes what trust_sequence means: for example, a sequence ALERT only once a confirmed position passes an unseen step, allowing for the recogniser delay. Acceptance: test_step_noise_never_raises_catch_rates also passes with `ai.policy.trust_sequence {v: true}` on both tiers, with before/after R-AI-4..8.
2. **R-AI-7 noise lever (engineer).** A single unconfirmed recognition marks a 'step'-only check as seen and silences its ASK. Asks/h therefore falls as fp_per_min rises: on the current tree LoFi 3.71 -> 3.57 and HiFi 3.60 -> 3.50 at 0 -> 1.0/min. There is no credit effect at today's targets. Acceptance: a test that asks/h does not fall as fp_per_min rises (common random numbers), or a sourced rule for when a recognition may satisfy a 'step' check, with before/after R-AI-4..8.
3. **Evidence weight of connected_tools (analyst, calc/metrics.py).** connected_tools is not in SIM_INPUTS. An ASSUMED `kinds` or ASSUMED entry range (where the record has none) therefore still credits tool readings at full evidence weight for R-AI-4..8. Acceptance: SIM_INPUTS includes connected_tools, and a test shows that an ASSUMED entry range lowers R-AI-4..8 evidence.
4. **NorTronic over-range behaviour (researcher, data/hifi-parts.yaml).** It is not sourced whether the wrench displays or transmits a reading above 100 % of capacity (147.5 lbf ft); the S lens found norbar.com answering 403/404. Acceptance: data/hifi-parts.yaml#norbar-nortronic-43536 gains an over-range spec citing the Norbar operator's handbook, or torque_ftlb_range loses its UNVERIFIED tag from a primary Norbar page.
5. **Stale simulator descriptions in data notes (researcher, data/perception-channels.yaml).** Records #chan-step-ondevice-psr, #-errorruns and #-stormpsr still say the simulator emits step_seen at 30-90 % of the step and credits mid-step detections. Acceptance: `grep -n '30-90%' data/perception-channels.yaml` returns nothing, and the notes describe step end + psr_delay_s + path latency, and that a recognition never opens a gate.

## Follow-ups

- **designer-lofi:** state `ai.channels.step.delay_s` {v, src} for the zero-shot VLM path from a bench log (M25 / FM-17), or record in design.md that the 15.5 s STORM-PSR stand-in is ASSUMED for a VLM. Acceptance: sim_lofi.json step_delay_src names the design leaf, or design.md states the ASSUMED stand-in.
- **designer-hifi:**
  - Update the notes that describe the old simulator:
    - the ai.channels.step.recall note ("path fast ... credits detections earlier");
    - the fp_per_min note ("the simulator rewards a higher step fp_per_min");
    - the NorTronic kinds note and design.md ("the sim credits all torque_ftlb values").
  - Note that AM-1 seat torque (150) is now read by the camera text path, not the NorTronic, which reaches 147.5 lbf ft at most.
  - Decide whether rule (ii)'s 20.4 s (the recall record, error runs) or 22.4 s (all recordings, #chan-step-ondevice-psr.psr_delay_s) is the right delay, and state `delay_s` if the latter.
  - Acceptance: the notes match the sim behaviour, and sim_hifi.json step_delay_src names the chosen record.
- **researcher:** the ME203E balance no longer matters on the live tree (HiFi switched to the Sartorius BCE323i, which has mass_g_range). If any design cites the ME203E again, add mass_g_range to #mettler-toledo-me203e first; otherwise it gets no tool credit.
- **events.py owner (assistant-safety-guard):** reword the step_seen comment to say a recogniser reports a step after completion for published recognisers. Acceptance: the comment matches sim/perception.py.
- **trace.py owner:** set inj.t for wrong_order to the earlier start of the swapped pair. run.error_time() compensates today. Acceptance: test_wrong_order_error_time_is_the_earlier_start still passes, and error_time() reduces to inj.t.
- **integrator:** rerun into eval/. Expected effect of this item on the current tree: HiFi -0.5 score, LoFi 0.0. Absolute scores depend on concurrent design and BOM edits.

## Open questions

- Published PSR delays are means over true positives only, with no spread, so the simulator uses a constant delay. Compute latency is added on top. IndustReal's tau is measured on video time, and B3 runs at 178 fps on a V100 (S lens), so adding path latency is conservative. Is a spread worth modelling once M25 / FM-17 logs exist?
- Count and detail readings now confirm a position. A detail or count model that reads the wrong step (VLM misattribution) is not simulated. Should the perception model gain a misattribution rate for these channels, like `association_err` for labels?
- With rule 7, a tool is "on the step" only if it reaches the expected value. A real technician might use the connected wrench for a step it nearly reaches. Is a tolerance margin (for example 100-110 % of capacity) sourced anywhere? Norbar handbook access (norbar.com) would settle it.
