# Cycle 4 item engine-real-timeline-gates: Engine gates for real timelines (B-80): opt-in deferred step-only ASKs, a DAG gate and a session-end gate, evaluated on CaptainCook4D without corpus tuning

## Summary

B-80 is done as an opt-in engine change. `engine.Policy` is unchanged (6 fields). A frozen
`GateOptions(step_ask_defer_s=None, gate_mode='list', end_gate=False)` sits outside Policy. The signature is now
`Engine(proc, policy=None, *, opts=None, preds=None)`. The fixer pass adds one check: passing `preds` without
`gate_mode='dag'` raises ValueError. Two methods are new: `Engine.finish(t)` and `Engine.confirm(step, t)`.
`_start` and `_gate` keep their signatures. With default options the alerts are identical:

- the 13-observation golden episode, produced by the engine at 1eccb8a;
- the simulator, 100 runs, seed 7, both tiers, byte-identical (re-checked by the fixer on a current HEAD snapshot);
- replay D, checked alert for alert against captaincook.replay.

`assistant/replay/dag_gate.py` writes `dag_gate_<tier>.json` (first line DRYRUN).

No option passes every check in either tier:

- **dag** fails P16 5(a) narrowly. LoFi is 13.02 against D 12.99 (current tree); HiFi is 11.53 against D 11.50. Its
  oracle rate of 3.52/h is inside [2.18, 4.74].
- **dag** loses Missing Step before-commit beyond the P16 item 8 tolerance of 0.05. LoFi falls 0.477 → 0.258 (−0.219);
  HiFi falls 0.611 → 0.523 (−0.088).
- **dag is no worse than a list gate without the order leak.** The new mode L is variant L, the canonical list.
  - Before-commit: dag 0.258 vs L 0.247 (LoFi), 0.523 vs 0.449 (HiFi).
  - Oracle false ASKs: dag 3.52/h vs L 8.94/h.
  - D's surplus comes from its true-order list.
- **Deferral** sends Missing Step and Order Error before-commit to 0 in both tiers. Its replay false-ASK cut is an upper
  bound, because the replay feed's report delay is a constant equal to the deferral's delay term.
  - In the simulator it drops no ASK.
  - In the HiFi simulator it removes WL-1 seal-omission protection (0.739 → 0).
- **The end gate** catches 91 of the 92 oracle Missing Steps that no list-mode step gate reaches (descendant-only 47/47, END-only 26/27, none performed 18/18). It still exceeds D's value.

The fixer pass changed these:

- re-derived LoFi's deferral for the integration tree (LoFi rev 1.3, 7.586 s);
- corrected the "not lost detection" narrative;
- disclosed the constant-delay best case, with a sensitivity block;
- added the L baseline, the Order Error cost and a manifest fail-close;
- downgraded the engine-choice srcs to ASSUMED;
- re-cited the DAG scope to the DTGL primary.

## Files

Owned files changed (paths relative to `arglasses/`):

- `assistant/engine.py`:
  - GateOptions, Engine(opts, preds), finish(), confirm(), dag mode, deferral;
  - fixer: preds-without-dag check, docstring corrections.
- `assistant/tests/test_engine_gates.py`: 13 tests. Fixer: an assert for the preds check.
- `assistant/replay/dag_gate.py`:
  - new, unscored, DRYRUN;
  - fixer: mode L, defer_delay_sensitivity, Order Error trade-off, renamed diagnostic window, manifest fail-close,
    recorded_code_state, other record values.
- `data/engine-gates.yaml`: 3 records. Fixer: lofi_defer_s re-derived, base value kept, ASSUMED tags, DTGL citation,
  caveats.
- `cycles/c004/engine-real-timeline-gates.md`: this report.

`assistant/tests/test_engine.py` was not touched.

Note for the integrator: other lanes' commits picked up the fixer's edits to the owned files from the shared working
tree. The fixer ran no git write command. The commits were:

- d40861e (pilot-session-scorer): engine.py, test_engine_gates.py and part of dag_gate.py;
- 8803d49 (guard-procedure-text) and 23f7c31 (sim-model-constants-c4): the rest of dag_gate.py and data/engine-gates.yaml.

At 6e0486d the four owned files show no uncommitted change. Only this report is untracked. Other modified paths seen
during the pass (bench/, build/lofi/, calc/, data/sim-model-constants-c4.yaml, research/) belong to concurrent items.

Evidence files (private, not in the repo; scratch = `/tmp/claude-0/s/889169790501/scratchpad`):

- `fx4/out/dag_gate_lofi.json`, `fx4/out/dag_gate_hifi.json` and `fx4/run2.log`: the fixer's run on the current tree,
  `git 8803d49, dirty`, manifest verified.
- `w5/base_out/dag_gate_lofi.json`: the worker's run at 1eccb8a plus the item's files.
- `w5/out/head_*/check.json` and `sim_*.json`: the worker's simulator opt-in runs.
- `fx4/sim_old.log` and `fx4/sim_new.log`: the fixer's simulator byte-identity check.

## Claims

Lenses: S = sources, E = engineering, I = integrity. C = confirmed, R = refuted, U = unverifiable, — = not reviewed.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | engine.Policy is unchanged (6 fields). The options are only on frozen GateOptions. Signature: `Engine(proc, policy=None, *, opts=None, preds=None)`. | test_policy_has_no_new_field_and_options_are_validated; git diff 1eccb8a -- assistant/engine.py; calc/test_read_sets.py unedited, passes | C | C | C | Fixer: preds without gate_mode 'dag' now raises ValueError (E problem 6); the test asserts it. |
| 2 | Default options reproduce the 1eccb8a engine's alerts on the 13-observation golden episode, for Policy() and Policy(trust_sequence=True). finish() without options returns []. | test_default_options_reproduce_todays_alerts_on_a_fixed_episode; reviewers ran the episode through a 1eccb8a git-archive engine (12 and 18 alerts) | C | C | C | none |
| 3 | The simulator at default options is byte-identical (100 runs, seed 7, both tiers). | Worker: 1eccb8a snapshots, LoFi 86dcf70f…, HiFi 92a66dc0…. Integrity: HEAD snapshot. Fixer, current HEAD snapshot, 1eccb8a engine.py vs this item's engine.py: LoFi 350828a21e111cd2 = 350828a21e111cd2, HiFi 1a794cc182e1e967 = 1a794cc182e1e967 (`fx4/sim_old.log`, `fx4/sim_new.log`) | C | C | C (worker hashes at another state) | none |
| 4 | Simulator opt-in effects at 1eccb8a (100 runs, seed 7). **defer:** LoFi identical (0 held); HiFi 60.7/91.3, R-AI-5 0.831→0.819, R-AI-8 0.851→0.839. **dag:** only CUE:glance/h changes. **end:** LoFi R-AI-7 3.50→3.52; HiFi R-AI-4 0.868→0.875, R-AI-7 3.67→3.85. ask_probability_matching recall is unchanged. | `w5/out/head_*/check.json` | — | C | C (defer part re-run) | Fixer: added the omitted fact. HiFi defer holds 32, drops 0, emits 32, so R-AI-7 stays 3.67; WL-1 omit_seal before-commit and protected go 0.739 → 0.0 (`head_defer/sim_hifi.json`). Recorded in engine-gates.yaml notes and in Rule changes. |
| 5 | Per-procedure asks/h with end or all (LoFi WL-3 2.54→2.78; HiFi WL-3 3.35→4.66; …). | `w5/out/head_plain` vs `head_end`, `head_all` | — | C | U (needs a wrapped runner) | none |
| 6 | LoFi deferral holds 0 ASKs in the simulator. WL-1 seal is the only step-only verified step, and spurious recognitions at fp 1.96 mark it seen. | load_all(); worker diagnostic `w5/diag/diag.py` | C | C | C | none |
| 7 | LoFi replay at base 1eccb8a: D 13.89, D-own 11.23, dag 13.90, defer 10.94, end 15.31, all 12.37. Before-commit: 0.477 / 0.258 / 0 / 0.477 / 0. | `w5/base_out/dag_gate_lofi.json` | — | C | C | Fixer: added the integration-tree row (claim 9 and Rule changes). |
| 8 | HiFi replay: D 11.50, D-own 11.14, dag 11.53, defer 4.31, end 11.80, all 4.67. Design feed 26.92 / 27.00 / 9.99 / 27.62 / 10.84 per hour. Before-commit 0.611 / 0.523 / 0 / 0.611 / 0. The 20.813 s deferral matches the record. | `fx4/out/dag_gate_hifi.json` (fixer rerun, identical) | C | C | C | none |
| 9 | LoFi replay in the shared tree (rev 1.3, delay_s 4.07): defer recomputes to 7.586 s, window [10.43, 12.99], dag 13.02, defer 10.94, all 12.37, D 8.39/h on the design feed. | `fx4/out/dag_gate_lofi.json` | C | C | C | Fixer: lofi_defer_s re-derived to 7.586, so matches_record is now true. The base value 19.016 is kept as lofi_defer_s_base_1eccb8a (S1/E2/I7). |
| 10 | dag fails P16 5(a) narrowly: LoFi 1627 vs 1625 ASKs at f=0 (base) or 1524 vs 1520 (current tree); HiFi 1349 vs 1346. Its oracle rate of 3.52/h is inside [2.18, 4.74]; participant CI [2.27, 5.14]. | dag_gate JSON p16_5a, fp_sweep_check | C | C | C | none |
| 11 | dag's before-commit drop (LoFi 0.477 → 0.258) "is a scoring-window effect plus a list-order leak in D, not lost detection". | dag_gate JSON; worker diagnostic | **R** | C (with the variant-L caveat) | C (with caveat; the window is post hoc) | **Withdrawn.** Corrected statement under "Fixes made" (F2). On the LoFi design feed (fp 1.96) dag loses detection against D under either window: direct 0.258 vs 0.477; any-descendant diagnostic 0.364 vs 0.420; recall 0.311 vs 0.622. A leak-free list gate (mode L) is no better: 0.247 / 0.350 / 0.297. On the oracle and the HiFi design feed, dag is ahead under the diagnostic window (0.834 vs 0.569; 0.774 vs 0.527). That window is not a P16 metric. |
| 12 | dag mode is list-order invariant: 0 recordings differ between the D and L orders. | dag_gate JSON list_order_invariance (fixer run: 0 in both tiers, dag and all) | — | C | C | none |
| 13 | On the oracle the end gate catches 47/47 descendant-only and 26/27 end-only misses. Direct-successor misses stay with the gates (188/191). | dag_gate JSON runs.end.oracle.missing_reach (fixer run identical; also none_performed 18/18) | C | C | C | Fixer: none_performed 18/18 added here. |
| 14 | False ASKs fall as fp rises in every mode, including D, so the non-decreasing check fails. LoFi base D: 1625/1487/1077/433/58. | dag_gate JSON fp_sweep_check (current tree: D 1520/1393/1002/398/56; L 1624/1513/1171/608/249; dag 1524/1395/1004/404/62; defer 1280/1159/817/308/34) | C | C | C | none (reported; this is the P16 item-1 / issue-2 artefact) |
| 15 | Deferral sends Missing Step before-commit to 0 in both tiers. The 7.6–21 s deferral exceeds commit_grace = min(5 s, 0.25·duration). | dag_gate JSON before_commit_tradeoff; assistant/sim/trace.py | C | C | C (incomplete) | Fixer: Order Error before-commit also goes to 0 (LoFi 0.324 → 0, HiFi 0.446 → 0); dag lowers it to 0.294 and 0.397. Now in before_commit_tradeoff and the printed summary (I problem 2). |
| 16 | Deferral rule: mean true-positive delay + path latency (IndustReal Eq. 8 p.5). LoFi 15.5 + 3.516 = 19.016 s (base); HiFi 20.4 + 0.41291 = 20.81291 s. | https://arxiv.org/pdf/2310.17323v1#page=5; data/perception-channels.yaml; designs/*/params.yaml latency | C (LoFi stale) | C (LoFi stale) | C | Fixer: LoFi is 4.07 + 3.516 = 7.586 s in the integration tree (UNVERIFIED input). The rule text now says "nominal (summed) latency", drawn × U(0.8, 1.25) with mean 1.025× (E problem 8). |
| 17 | The replay deferral cut (HiFi 26.92 → 9.99/h, LoFi 9.13 → 6.18/h) shows the option's effect. | dag_gate JSON | (minor: constant delay) | — | **problem (major): optimistic by construction** | Fixer: disclosed as an upper bound. defer_delay_sensitivity was added to dag_gate.py. With the deferral held fixed, HiFi defer is 3.93 / 4.31 / 6.58 at feed delays 15.5 / 20.4 / 22.4 s (D 11.04 / 11.50 / 11.62). LoFi (7.586 s) is 13.34 / 13.77 / 13.86 (D 13.89 / 14.10 / 14.21). |
| 18 | DAG gate scope: pre-condition matching on the task graph (ESTANet p.11). | https://arxiv.org/pdf/2606.25317#page=11 | C (quote), secondary only | C | **R** (transitive part) | Fixer: re-cited to the DTGL primary, https://arxiv.org/pdf/2406.01486v3#page=8 (Sec. 4.2) and #page=18 (App. C.8: pre-conditions are transitive), both read by the fixer. The engine-specific part (the closure is checked at the next opened gate, because an unconfirmed gate never opens) is marked ASSUMED; tag ASSUMED. |
| 19 | End-gate timing: omissions are finalized at the video end (arXiv 2611.25567 p.5 Sec. 3.5). | https://arxiv.org/pdf/2611.25567#page=5 | C | C | C | none |
| 20 | Published delays are means with no spread (IndustReal Table 4; STORM-PSR Table 1). | https://arxiv.org/pdf/2310.17323v1#page=8; https://arxiv.org/pdf/2510.12385v1#page=14 | C (single delays vary far beyond the mean) | — | — | Fixer: added STORM-PSR Fig. 7 (765 frames, p.15) and IndustReal's 10 fps (p.6), both read by the fixer, to the notes. |
| 21 | Bailey and Iqbal, ACM TOCHI 14(4) Article 21, 2008. | doi 10.1145/1314683.1314689 | U (article number) | C | — | Fixer: Crossref gives vol 14, issue 4, pp. 1-28 and no article number, so "Article 21" became "pp. 1-28 per Crossref". |
| 22 | Horvitz et al. UM 2005 "bounded deferral" via survey arXiv 1711.10171 p.12 (UNVERIFIED). | https://arxiv.org/pdf/1711.10171#page=12 | C | — | — | none |
| 23 | Engine docstring: "published step recognisers report a step 15.5-22.4 s after it is complete". | IndustReal Table 4; STORM-PSR Table 1 | **R** (overgeneralised) | — | — | Fixer: narrowed to the IndustReal-trained recognisers. Added MECCANO 88.6 s. The value a design uses is its own ai.channels.step.delay_s. The module docstring now says "a design without a declared delay_s gets the STORM-PSR stand-in". |
| 24 | The P16 5(a) oracle band is [2.18, 4.74]. | cycles/c003/captaincook4d-replay.md; RESULTS.md Table 1b; P16.md | C | — | — | none |
| 25 | engine-gates.yaml free choices cite non-corpus sources (derived srcs for alert_time, distance_rule, evidence_rule, severity_min). | data/engine-gates.yaml | — | (distance_rule is a free choice) | **problem: code is not an input (P11(c))** | Fixer: all four are now `ASSUMED: engine design choice, no replay output used; replace with …`, tag ASSUMED. distance_rule names the alternatives and the argument for shortest path (E problem 5). |
| 26 | calc.sources: 0 errors, 1 warning (assistant/sim/model.yaml inject_p, not owned), 749 records. engine-gates.yaml has 3 records. | python3 -m calc.sources | C | C | C | Fixer rerun: unchanged. |
| 27 | Full pytest: 1268 passed, 1 skipped, 1 failed (build/lofi, not owned). | worker log | — | C (now 1304 passed) | C (now 1304 passed) | Fixer rerun under Checks. |
| 28 | Replay CLI, design D: LoFi 8.39/h (shared tree), HiFi 26.92/h. | python3 -m assistant.replay.captaincook | — | C | C | Fixer rerun: identical. |
| 29 | dag_gate main(): --code-state text replaces the recorded code state; no manifest check. | dag_gate.py | — | problem 7 | problem 6 | Fixer: code_state = cc.recorded_code_state(a.code_state). cc.corpus_problems(corpus) now fails closed unless --allow-other-commit. The JSON records corpus.manifest_verified and manifest_problems (fixer run: true, []). |

## Rule changes

Entry B-80, engine rule input `assistant/engine.py` (P16 item 6, Rule 3(4)). Scope of this entry:

- Requirement targets, weights, zeros and simulator model constants do not change.
- The engine default does not change. No design sets any option this cycle.
- None of the opt-ins is adopted.

**Paths:**

- `assistant/engine.py`:
  - new `GateOptions` with defaults `step_ask_defer_s=None`, `gate_mode="list"`, `end_gate=False`;
  - keyword-only `opts` and `preds`, with preds without dag mode refused;
  - `Engine.finish(t)` and `Engine.confirm(step, t)`;
  - defaults reproduce 1eccb8a.
- `assistant/replay/dag_gate.py`: new, unscored, DRYRUN.
- `data/engine-gates.yaml`: new, 3 records.

**Simulator before/after (Rule 3(1)), 100 runs, seed 7:**

- **Default options:** byte-identical.
  - 1eccb8a: LoFi 62.6/88.9, HiFi 60.8/91.6, before and after.
  - Current HEAD snapshot: LoFi sha 350828a21e111cd2 and HiFi 1a794cc182e1e967, for both engines.
- **Opt-ins, not adopted (1eccb8a snapshot, wrapped Engine):**
  - **defer:** LoFi identical (0 held).
    - HiFi 60.7/91.3; R-AI-5 0.831 → 0.819; R-AI-8 0.851 → 0.839.
    - HiFi holds 32, drops 0, emits 32. R-AI-7 stays 3.67 (no false-ASK reduction).
    - HiFi WL-1 omit_seal before-commit and protected go 0.739 → 0.0.
  - **dag:** scores unchanged. Only CUE:glance/h changes (LoFi 11.751 → 10.446, HiFi 11.969 → 11.787).
  - **end:**
    - LoFi 62.6/88.9, R-AI-7 3.50 → 3.52.
    - HiFi 60.9/91.7, R-AI-4 0.868 → 0.875, R-AI-7 3.67 → 3.85.
  - **all:** HiFi 60.7/91.4.
  - ask_probability_matching recall is unchanged (0.604 / 0.626).

**Replay: P16 per-step value A/S×R, and Missing Step and Order Error before-commit at the design fp.**

LoFi, integration tree (git 8803d49, dirty, with LoFi rev 1.3; deferral 7.586 s; `fx4/out/dag_gate_lofi.json`). P16
window [D-own 10.43, D 12.99].

| Mode | Value | Design /h | Oracle /h | MS before | MS recall | OE before |
|---|---|---|---|---|---|---|
| D | 12.99 | 8.39 | 3.31 | 0.477 | 0.622 | 0.324 |
| D-own | 10.43 | 7.06 | 3.31 | 0.477 | 0.484 | 0.328 |
| L (baseline) | 13.88 | 12.82 | 8.94 | 0.247 | 0.297 | 0.256 |
| defer | 10.94 | 6.49 | 1.29 | 0 | 0.618 | 0 |
| dag | 13.02 | 8.52 | 3.52 | 0.258 | 0.311 | 0.294 |
| end | 14.41 | 9.02 | 3.33 | 0.477 | 0.633 | 0.324 |
| dag+defer | 10.96 | 6.62 | 1.52 | 0 | 0.304 | 0 |
| all | 12.37 | 7.25 | 1.54 | 0 | 0.307 | 0 |

LoFi, base 1eccb8a plus this item's files (deferral 19.016 s; `w5/base_out/dag_gate_lofi.json`). P16 window [D-own
11.23, D 13.89].

| Mode | Value | Design /h | Oracle /h | MS before | MS recall | OE before |
|---|---|---|---|---|---|---|
| D | 13.89 | 9.13 | 3.31 | 0.477 | 0.622 | 0.324 |
| D-own | 11.23 | 7.78 | — | 0.477 | — | — |
| dag | 13.90 | 9.25 | 3.52 | 0.258 | — | — |
| defer | 10.94 | 6.18 | 1.05 | 0 | — | — |
| end | 15.31 | 9.76 | 3.33 | 0.477 | — | — |
| dag+defer | 10.96 | 6.30 | 1.24 | 0 | — | — |
| all | 12.37 | 6.94 | 1.26 | 0 | — | — |

HiFi (identical at base and in the integration tree; deferral 20.81291 s). P16 window [D-own 11.14, D 11.50].

| Mode | Value | Design /h | Oracle /h | MS before | MS recall | OE before |
|---|---|---|---|---|---|---|
| D | 11.50 | 26.92 | 3.31 | 0.611 | 0.664 | 0.446 |
| D-own | 11.14 | 26.06 | 3.31 | 0.611 | — | — |
| L (baseline) | 12.92 | 30.57 | 8.94 | 0.449 | 0.477 | 0.341 |
| defer | 4.31 | 9.99 | 1.05 | 0 | — | 0 |
| dag | 11.53 | 27.00 | 3.52 | 0.523 | 0.555 | 0.397 |
| end | 11.80 | 27.62 | 3.33 | 0.611 | — | — |
| dag+defer | 4.37 | 10.14 | 1.24 | 0 | — | — |
| all | 4.67 | 10.84 | 1.26 | 0 | — | 0 |

**Results:**

- **P16 5(a):** no mode passes in either tier.
  - dag: value 13.02 > 12.99 (LoFi), 11.53 > 11.50 (HiFi).
  - end: value above D.
  - defer / dag+defer / all: oracle rate below the band. HiFi values are also below D-own.
- **P16 item 8 (0.05 tolerance):** every mode except end fails. dag is −0.219 (LoFi) and −0.088 (HiFi) under the P16
  direct-successor window.
- **The deferral benefit is an upper bound.** The design feed's report delay is a constant equal to the deferral's delay
  term.
  - With the HiFi deferral fixed at 20.813 s and the feed delay at 22.4 s (the same recogniser on all recordings,
    data/perception-channels.yaml#chan-step-ondevice-psr.psr_delay_s), the value is 6.58, not 4.31.
  - The design-feed rate is 15.20/h, not 9.99/h.
  - Source: dag_gate_hifi.json defer_delay_sensitivity.
  - In the simulator the deferral drops no HiFi ASK.

## Fixes made

F1. **`data/engine-gates.yaml` lofi_defer_s** (S1, E2, I7):

- Re-derived for the integration tree: 4.07 s (designs/lofi/params.yaml ai.channels.step.delay_s, LoFi rev 1.3, from
  data/lofi-rev1-3.yaml#sigmacollab-end-state-delay-image.step_delay_s_lofi_5s_poll) + 3.516 s (latency.vlm) = 7.586 s.
- Tag UNVERIFIED, because the 4.07 s input is UNVERIFIED in its record.
- The base value 19.016 s is kept as `lofi_defer_s_base_1eccb8a` (ASSUMED).
- dag_gate.py records `other_record_values` and `matches_other_records`. If rev 1.3 is not integrated, swap the two
  values; no new choice is involved.
- Fixer run: LoFi matches_record true.

F2. **Narrative correction** (S2, E4, I3). The worker's sentence "a scoring-window effect plus a list-order leak in D,
not lost detection" is withdrawn. The replacement:

> Under the P16 direct-successor window dag loses Missing Step before-commit beyond the 0.05 tolerance (LoFi
> 0.477 → 0.258, HiFi 0.611 → 0.523). On the LoFi design feed (fp 1.96) dag also loses detection under the any-descendant
> diagnostic window (0.364 vs D 0.420; recall 0.311 vs 0.622). A leak-free list gate (mode L, the canonical list) does
> no better (before 0.247, diagnostic 0.350, recall 0.297), so D's surplus comes from its true-order list. The integrity
> lens's private leak count supports this: Missing Steps marked seen by a spurious recognition at LoFi f 1.96 are D 37,
> dag 152, L 149 of 283. On the oracle and the HiFi design feed dag is ahead under the diagnostic window (0.834 vs 0.569;
> 0.774 vs 0.527). That window is not a P16 metric.

The JSON key was renamed `missing_any_descendant_window_diagnostic` and now carries a note: "diagnostic, not a P16
metric: window defined after viewing replay output (P16 item 7); never use it for 5(a) or item 8". The printed summary
shows Missing Step recall and the diagnostic value next to before-commit, and prints every P16 item-8 failure.

F3. **Mode L in dag_gate.py** (E4). Engine without options on captaincook variant L's list. It is reported in values,
runs, fp sweep and trade-off. It is not a P16 bound, and the run checks it alert for alert against captaincook.replay.

F4. **Constant-delay disclosure and sensitivity** (S3, I1):

- `defer_delay_sensitivity` holds the deferral fixed and rebuilds the design feed at every psr_delay_s in
  data/perception-channels.yaml (15.5, 20.4, 22.4 s). These are read via calc.sources.records(); no value is chosen.
- A JSON note and a summary line say "defer value is an upper bound".
- engine-gates.yaml notes state that both feeds use a constant delay. They cite STORM-PSR Fig. 7 (765 frames at 10 fps,
  76.5 s) and give the sensitivity numbers.
- The engine docstring says the hold uses the zero-spread best case.

F5. **Simulator outcome of the deferral** (E1). Added to engine-gates.yaml notes and Rule changes:

- HiFi holds 32, drops 0, emits 32; R-AI-7 is unchanged.
- WL-1 seal protection goes 0.739 → 0.0. Seal is verified at load, two steps later across spin (60–90 s), so the true
  report has arrived by the gate.
- The engine docstring now says the hold helps only when the gate directly follows the verified step.

A cycle-5 alternative (hold anchored at t_pass) is in Follow-ups.

F6. **Order Error cost** (I2). before_commit_tradeoff now has `order_error_before_frac` and `order_error_delta_vs_D`,
and the summary prints them. defer, dag+defer and all send Order Error before-commit to 0 (LoFi from 0.324, HiFi from
0.446).

F7. **gate_scope citation** (S4, I problem on claim 18):

- Re-cited to the DTGL primary: https://arxiv.org/pdf/2406.01486v3#page=8 Sec. 4.2 and #page=18 App. C.8, both read by
  the fixer with pdftotext. ESTANet stays as the secondary.
- The engine-specific part is ASSUMED: the closure is checked at the next opened gate because an unconfirmed gate never
  opens. Tag ASSUMED.

F8. **Derived srcs that name only code** (I5, E5). alert_time, distance_rule, evidence_rule and severity_min are now
"ASSUMED: engine design choice, no replay output used; replace with …", tag ASSUMED. distance_rule names the
chain-equivalent alternatives (1 + unpassed ancestors) and the argument for shortest path, which was chosen on that
argument and not on replay output.

F9. **Rule text latency** (E8). The rule text now says "nominal (summed) latency". It adds: drawn × U(0.8, 1.25), mean
1.025×, P(U > 1) = 0.556, shortfall 0.088 s (LoFi) and 0.010 s (HiFi). The number is unchanged.

F10. **Engine docstring** (S5). The 15.5–22.4 s range is narrowed to the IndustReal-trained recognisers, and MECCANO
88.6 s is added; the fixer read both at https://arxiv.org/pdf/2510.12385v1#page=14. A design uses its own delay_s. The
B-23 paragraph no longer says no VLM delay is published; it says "a design without a declared delay_s gets the STORM-PSR
stand-in".

F11. **preds without dag mode** (E6). Engine raises `ValueError("preds needs GateOptions(gate_mode='dag'); ...")`. A
test covers None, GateOptions() and a deferral+end options object.

F12. **dag_gate main()** (E7, I6). `code_state = cc.recorded_code_state(a.code_state)`, so inside git the commit and
dirty flag are always recorded and the text is a note. `cc.corpus_problems(corpus)` fails closed unless
--allow-other-commit. The JSON records `corpus.manifest_verified` and `manifest_problems`.

F13. **Bailey and Iqbal** (S, unverifiable). "Article 21" became "pp. 1-28 per Crossref"; the fixer checked
api.crossref.org.

F14. **This report** (I4, I8). The Rule-changes entry names the paths and gives the integration-tree LoFi row. Open
questions 1 and 2 are labelled corpus-informed.

## Rejected review points

- **S1 / I7, tag null for the re-derived lofi_defer_s: not taken.**
  - The 4.07 s input, data/lofi-rev1-3.yaml#sigmacollab-end-state-delay-image.step_delay_s_lofi_5s_poll, is tagged
    UNVERIFIED in its record. A value derived from it is therefore tagged UNVERIFIED, not null.
- **S4, gate_scope as tag null "derived": partly not taken.** The derivation is kept in the src, but the tag is
  ASSUMED, as the integrity lens asked.
  - DTGL checks the direct edges of each observed action at that action.
  - That the engine checks the transitive closure at the next opened gate, because an unconfirmed step's gate never
    opens, is the engine's own choice.
- **I (claim 18), "neither source supports the transitive extension": partly rejected.**
  - DTGL App. C.8 (https://arxiv.org/pdf/2406.01486v3#page=18, read by the fixer) says "Due to the transitivity of the
    pre-conditions, we can remove the edge…". Every transitive predecessor is therefore a pre-condition in the source.
  - What is unsupported is only where the check happens. That part is now ASSUMED.
- **I1, the HiFi figure "6.60/h at 22.4 s": corrected, not rejected.**
  - The reviewer's 6.60 was a per-step value at a 22.44 s feed delay (+10%).
  - At the record's 22.4 s the fixer's sensitivity gives value 6.58 and design rate 15.20/h.
  - The notes use the record value.
- **Worker's open questions 1 and 2 (drop the D upper bound for dag; any-descendant scoring window): kept, but labelled
  corpus-informed.** Not removed: they are questions for the rule owner, not adopted directions (I4).

No other review point was found wrong. Every refuted claim (11, 18, 23) and every listed problem was checked and fixed
as above.

## Checks

| Check | Result |
|---|---|
| `python3 -m calc.sources` | 0 source errors; 1 warning (assistant/sim/model.yaml inject_p, not owned); 749 data records. No finding in data/engine-gates.yaml. |
| `yaml.safe_load(data/engine-gates.yaml)` | 3 records. Specs of the deferral record: rule, lofi_defer_s 7.586, lofi_defer_s_base_1eccb8a 19.016, hifi_defer_s 20.81291, alert_time. |
| `python3 -m pytest -q assistant/tests/test_engine_gates.py assistant/tests/test_engine.py` | 23 passed |
| `python3 -m pytest -q assistant/tests/test_engine_gates.py assistant/tests/test_engine.py assistant/tests/test_replay_captaincook.py calc/test_read_sets.py` | 151 passed, then 153 after the shared tree grew (test_replay_captaincook and calc/test_read_sets unedited) |
| `python3 -m pytest -q` (full, current tree) | 1353 passed, 1 skipped, 2 failed, 13 errors, all in build/lofi/tests (concurrent item, not owned); details below |
| `python3 -m assistant.replay.captaincook --tier lofi --feed design --variant D --seed 7` | LoFi design D: false ASKs/h 8.39 [7.59, 9.26]; Missing Step before-commit 0.477; Order before-commit 0.324 |
| `python3 -m assistant.replay.captaincook --tier hifi --feed design --variant D --seed 7` | HiFi design D: false ASKs/h 26.92 [25.46, 28.44]; Missing Step before-commit 0.611; Order before-commit 0.446 |
| `ARGLASSES_OUT=<scratch>/fx4/out python3 -m assistant.replay.dag_gate --tier all --seed 7` | Wrote dag_gate_lofi.json and dag_gate_hifi.json (DRYRUN) in 24 s. LoFi deferral 7.586 s (record 7.586, match True); HiFi 20.813 s (match True). D, D-own and L equal captaincook.replay. List-order invariance: 0 differing (dag, all). Manifest verified. Code state "git 8803d49, dirty: yes". |
| Private simulator byte-identity: current HEAD `git archive` snapshot, `simulate(tier, 100, 7, write=False)` with 1eccb8a's engine.py vs this item's engine.py | LoFi 350828a21e111cd2 / 350828a21e111cd2; HiFi 1a794cc182e1e967 / 1a794cc182e1e967 (identical) |
| Private score check (eval.score) | Not re-run. No design or simulator model changed, and engine defaults are byte-identical. Worker's 1eccb8a numbers: LoFi 62.6/88.9, HiFi 60.8/91.6, unchanged by defaults. |
| `git status` | At 6e0486d the owned files are clean: other lanes' commits d40861e, 8803d49 and 23f7c31 swept the fixer's edits in. Only this report is untracked. The fixer changed no non-owned file. |

Full pytest (`python3 -m pytest -q -p no:cacheprovider`, current shared tree): 1353 passed, 1 skipped, 2 failed, 13 errors in 518 s. Every failure and error is in `build/lofi/tests/`: test_lofi_cad.py (`KeyError: 'cm3_overall_t'` at build/lofi/cad/lofi_params.py:317, plus test_without_build123d) and test_lofi_measure.py::test_probe_below_interval_reports_the_replacement_limitation. Those files are being edited by a concurrent build/lofi item (uncommitted changes in build/lofi/cad and build/lofi/tests). Not owned; left alone. No test in assistant/, calc/ or eval/ fails. After the fixer's last edits the targeted set (test_engine_gates, test_engine, test_replay_captaincook, calc/test_read_sets) gives 153 passed.

## Issues left

1. **Every opt-in fails a P16 check.** dag and end fail 5(a). defer, dag+defer and all fail the oracle band, and HiFi
   values fall below D-own. Every mode except end fails item 8. No option can replace variant D at the cycle-5 P16 switch
   as is.
   - Acceptance for any future proposal: dag_gate_<tier>.json p16_5a.<mode>.fails is empty and
     before_commit_tradeoff.<mode>.within_tol is true in both tiers, at the integration code state.
2. **The replay deferral benefit is an upper bound.** The constant-delay feed cancels the deferral exactly.
   - Acceptance: a design-feed variant with a delay spread taken from a non-corpus source (bench logs M25/FM-17, or a
     published per-step delay distribution).
   - dag_gate then reports defer value and before-commit under that spread next to the constant case.
3. **The deferral hold starts at gate time.** At a gate two or more steps after the verified step it is pure delay (HiFi
   simulator WL-1 seal: 0.739 → 0).
   - Acceptance: an anchored hold, due = max(gate_t, t_pass + defer), where t_pass is the first confirming signal of any
     later step (or DAG descendant).
   - The HiFi simulator keeps WL-1 omit_seal protected at 0.739, and replay defer values are unchanged within 0.01.
4. **fp-sweep monotonicity fails in every mode, D and L included.** Spurious recognitions mark unperformed or verified
   steps as seen and suppress gate ASKs.
   - Acceptance: an evidence-window rule for step recognitions, proposed with a non-corpus source.
   - Then dag_gate fp_sweep_check.<mode>.non_decreasing is true over {0.1, 0.5, 1.96} for D, dag and defer in LoFi.
5. **lofi_defer_s depends on whether LoFi rev 1.3 is integrated.**
   - Acceptance: after integration, `python3 -m assistant.replay.dag_gate --tier lofi` writes
     step_ask_defer_s.matches_record true. If rev 1.3 is reverted, swap lofi_defer_s and lofi_defer_s_base_1eccb8a.
6. **The end gate is not wired into the simulator.** assistant/sim/run.py never calls finish(), so the simulator
   end-mode numbers come from a private wrapped runner.
   - Acceptance: run.py calls Engine.finish(t_end); the default simulator is byte-identical; the end mode reproduces HiFi
     R-AI-4 0.875 at 100 runs, seed 7.

## Follow-ups

- **Cycle 5 (reads.py owner):** propose promoting any adopted GateOptions field into engine.Policy and reads.py, with a
  Rule-changes entry. Acceptance: calc/test_read_sets is green and the default simulator stays byte-identical.
- **Procedure owner (P3):** add a procedure DAG field (e.g. `after`) so the simulator can run dag mode on real graphs.
  Acceptance: load_all() still validates, and preds=None stays equal to list order.
- **Simulator owner:** run.py calls Engine.finish(t_end) when end_gate is set (Issue 6).
- **Engine (next owner):** anchored deferral hold (Issue 3), and a bounded deferral ≤ commit_grace (≤ 5 s). Acceptance
  for the bounded deferral: dag_gate reports Missing Step and Order Error before-commit within 0.05 of D and states the
  false-ASK change, or states it is ineffective.
- **Engine and perception:** an evidence-window rule for step recognitions (Issue 4).
- **captaincook owner:** keep the P16 direct-successor window as the metric. The any-descendant window stays a
  diagnostic only, because it was defined after dag results were seen.
- **Bench (M25/FM-17):** a delay-spread input for the step recogniser (Issue 2), and a measured LoFi
  ai.channels.step.delay_s to replace the UNVERIFIED 4.07 s.

## Open questions

1. **Corpus-informed (P16 item 7): needs a non-corpus rationale and its own rule review before any adoption; not evidence
   for 5(a).** Should P16 5(a)'s upper bound D apply to dag mode? D is an upper bound only because it uses the true
   order. dag exceeds it by 2–4 ASKs per tier with no order information, and it beats the leak-free L list on every
   Missing Step measure.
2. **Corpus-informed (P16 item 7): needs a non-corpus rationale and its own rule review before any adoption; not evidence
   for 5(a).** Should score_recording credit a gate ASK raised at any performed DAG descendant before commit, not only at
   the direct successor? The fixer's rerun shows this window would not rescue dag on the LoFi design feed (0.364 vs D
   0.420).
3. Is the fp-sweep monotonicity check meant for a design feed with common random numbers, where spurious recognitions
   suppress gate ASKs? It fails for D itself.
4. LoFi rev 1.3: is it integrated this cycle? This decides which lofi_defer_s value stands (Issue 5).
