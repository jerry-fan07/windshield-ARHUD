# Cycle 3 item live-step-attribution: P4b live untagged step attribution: assistant/live attributor and matchers, an untagged simulator wrapper and a live-mode report, with no edit to the scored simulator files

Fixer report, 2026-12-05. Role: engineer. Backlog: B-24. Targets: critique #2 (blocker) and #8, rule P4b items 1, 2,
4 and 5 (cycles/c003/rule-review/P4.md). Expected score effect this cycle: 0.0 (the scored output stays oracle).
Measured: 0.0. No file outside the item's own changed. The P4b 6 switch patch, which moves both designs onto live
mode in cycle 4, is verified below: LoFi 63.0 -> 60.4, HiFi 61.0 -> 58.2. It touches run.py, perception.py,
model.yaml and reads.py.

## Summary

In live mode the engine never sees a true step id. Untagged reads (a label string, a display or tool value, a count,
a detail answer, a voice 'next') go through `assistant/live/attribute.py`, the module the glasses run. It keeps its
own position and emits engine Obs with an attributed step, or nothing. `assistant/sim/untagged.py` turns the
simulator's oracle Obs into such reads:

- it replaces the 'NEIGHBOUR ITEM' and 'MISREAD' sentinels with real strings;
- it adds background label reads at an ASSUMED 0.5 per minute;
- it can add voice false accepts.

`assistant/sim/live_run.py` writes `sim_<tier>_live.json` with both modes, the sweeps and the sensitivities. It is
unscored. run.py, perception.py, trace.py, model.yaml, engine.py, procedure.py, the procedures and eval/ are
unchanged by this item. Acceptance (a)-(j) pass: 40 tests in `assistant/tests/test_live_attribution.py`, and the
whole suite passes except one test owned by another item.

The three red-team lenses all passed the worker's report (acceptance met, quality 4 each). This fix pass changed
behaviour in four places. Each was measured at 300 runs:

1. **Matcher.** The default label matcher is now `exact`, and the simulator uses the design's declared
   `ai.policy.label_matcher` (both designs declare `exact`). Before, it ran `norm` for both designs, a matcher
   neither declares. `exact` silently confirms the fewest lookalikes on the bench (2 frames against norm's 6 and
   aware's 12, of 86,832; bench/LOOKALIKE.md finding 2). In the simulator `exact` and `norm` give identical results.
2. **Repeated values.** A value read again at an already-confirmed step (a pipette still showing 84.5 uL) no longer
   confirms a later step with the same spec. Before, it did (WL-1 mm_primer_r, AM-4 tension_dn), and an omitted
   later step then went unasked. A wrong value read after the current step is confirmed now goes to the next step
   that takes that value, instead of being suppressed.
3. **Due rule (`due` "tool").** A connected tool reading that misses the current step's due value but equals a
   later step's spec now raises wrong_value for the current step. Example: AM-1 torque_seat wrenched to
   torque_final's 40 ft-lb. Before, it silently confirmed the later step. A camera reading still takes the later
   step: this is a documented limit, pinned by a test.
4. **Pre-cue diagnostic.** A new `precue_check` block shows how much live R-AI-8 comes from run.score_run's
   pre-cue overlay. The overlay has no lower bound, so it credits CUEs that fire before the step starts. At
   0.5 reads/min, counting only CUEs at or after the step start, live R-AI-8 is 0.541 instead of 0.565 (LoFi) and
   0.706 instead of 0.750 (HiFi). The LoFi rise in protected at 10 false 'next's per hour comes from this overlay,
   not from ASK credit as the worker said. The fix belongs in run.py and is a cycle-4 hook.

Other changes: wording and number fixes in the data notes and docstrings, and an `AttributedSource` perception
adapter. The cycle-4 switch patch is now in this report, with a sampling fix. Fixes made, below, lists everything.

### Oracle vs live

300 runs, seed 7, background 0.5 reads/min in every setting (ASSUMED), matcher exact (design), hold skip, due tool,
k_confirm 2, max_jump 3. Private output `/tmp/tmp.Mw65iyKUzB/sim_<tier>_live.json`, tree as of 2026-12-05 03:44 UTC.

| Tier | Mode | R-AI-4 recall | R-AI-5 before commit | R-AI-6 FA/h | R-AI-7 asks/h | R-AI-8 protected | ASK precision at base rates | R-AI-8 with cue lower bound |
|---|---|---|---|---|---|---|---|---|
| LoFi | oracle | 0.813 | 0.694 | 0.91 | 3.56 | 0.719 | 0.026 | 0.719 |
| LoFi | live | 0.667 | 0.521 | 1.26 | 3.58 | 0.565 | 0.029 | 0.541 |
| HiFi | oracle | 0.882 | 0.839 | 0.60 | 3.70 | 0.859 | 0.027 | 0.859 |
| HiFi | live | 0.759 | 0.691 | 0.94 | 4.79 | 0.750 | 0.027 | 0.706 |

Before this fix pass, live was LoFi 0.666 / 0.517 / 1.27 / 3.54 / 0.561 and HiFi 0.759 / 0.689 / 0.94 / 4.79 / 0.749.
The small gains come from the repeat fix (item 2 above).

Asks/h and FA/h per procedure (oracle -> live):

| Procedure | LoFi asks/h | LoFi FA/h | HiFi asks/h | HiFi FA/h |
|---|---|---|---|---|
| AM-1 | 1.89 -> 1.45 | 0.58 -> 0.57 | 1.99 -> 3.26 | 0.11 -> 0.22 |
| AM-2 | 1.28 -> 1.59 | 0.97 -> 1.43 | 2.91 -> 4.08 | 0.10 -> 0.47 |
| AM-3 | 1.27 -> 0.68 | 0.44 -> 0.47 | 2.22 -> 2.69 | 0.16 -> 0.20 |
| AM-4 | 2.06 -> 2.17 | 0.21 -> 0.21 | 2.79 -> 2.72 | 0.01 -> 0.01 |
| WL-1 | 10.91 -> 11.47 | 0.34 -> 0.59 | 9.28 -> 10.19 | 0.33 -> 0.88 |
| WL-2 | 14.82 -> 23.32 | 1.50 -> 3.31 | 7.35 -> 17.73 | 1.25 -> 3.45 |
| WL-3 | 3.09 -> 1.99 | 5.67 -> 6.16 | 3.50 -> 6.62 | 5.60 -> 5.23 |
| WL-4 | 6.42 -> 5.90 | 0.40 -> 2.63 | 6.63 -> 6.07 | 0.12 -> 2.35 |

- **Spoken FA/h** rises 0.07 -> 0.26 (LoFi) and 0.07 -> 0.31 (HiFi). Background label reads come in on the
  deterministic 'text' channel, so their false ALERTs are spoken.
- **WL-4.** weigh1 and weigh2 declare each other's labels as lookalikes (assistant/procedures/wl4_buffer.yaml:9,
  14), so a background read of the other bottle raises an R2 wrong_object ALERT. WL-1's mm_primer_r declares
  mm_primer_f's label 'GAPDH-F 10uM' as its lookalike. That one is one-directional: mm_primer_f's lookalike is
  'ACTB-F 10uM' (wl1_qpcr.yaml:20, 25).
- **Sentinels:** 142 (LoFi) and 133 (HiFi) in the oracle Obs, 0 in the reads.

### Sweeps (live, hold skip)

| Tier | Sweep point | Recall | Before commit | Protected | Prevented | R-AI-8 with cue lower bound | FA/h | Asks/h |
|---|---|---|---|---|---|---|---|---|
| LoFi | bg 0 | 0.704 | 0.550 | 0.576 | 0.098 | 0.573 | 0.97 | 3.52 |
| LoFi | bg 0.5 | 0.667 | 0.521 | 0.565 | 0.120 | 0.541 | 1.26 | 3.58 |
| LoFi | bg 2 | 0.602 | 0.454 | 0.528 | 0.142 | 0.469 | 1.70 | 3.83 |
| HiFi | bg 0 | 0.863 | 0.801 | 0.824 | 0.197 | 0.823 | 0.56 | 3.83 |
| HiFi | bg 0.5 | 0.759 | 0.691 | 0.750 | 0.214 | 0.706 | 0.94 | 4.79 |
| HiFi | bg 2 | 0.643 | 0.563 | 0.658 | 0.227 | 0.574 | 1.48 | 5.63 |
| LoFi | false 'next' 0/h | 0.667 | 0.521 | 0.565 | 0.120 | 0.541 | 1.26 | 3.58 |
| LoFi | false 'next' 10/h | 0.579 | 0.471 | **0.584** | 0.211 | 0.483 | 1.36 | 6.35 |
| LoFi | false 'next' 30/h | 0.431 | 0.347 | 0.509 | 0.247 | 0.353 | 1.30 | 8.98 |
| HiFi | false 'next' 0/h | 0.759 | 0.691 | 0.750 | 0.214 | 0.706 | 0.94 | 4.79 |
| HiFi | false 'next' 10/h | 0.514 | 0.457 | 0.593 | 0.251 | 0.465 | 1.12 | 7.44 |
| HiFi | false 'next' 30/h | 0.395 | 0.333 | 0.503 | 0.258 | 0.338 | 1.18 | 9.53 |

- **Background sweep (P4b 4/5):** monotone on both tiers. The 100-run CRN test (h) also passes. The reviewers
  re-ran it at seeds 1, 2, 3 and 11, and it was monotone at each.
- **Voice false-accept sweep (critique #8, unscored):** not monotone on LoFi. Protected rises 0.565 -> 0.584 at
  10/h, and FA/h falls 1.36 -> 1.30 from 10 to 30/h.
- **Why protected rises:** the rise is the pre-cue overlay. Prevented goes 0.120 -> 0.211, and early ASKs refused
  go 73 -> 780. caught_before_commit falls 0.521 -> 0.471, so the early gate ASKs earn no credit.
- **With the overlay fixed:** with the cue lower bound, R-AI-8 is monotone in every sweep on both tiers.
- **Count of affected catches (bg 0.5):** CUEs that fire only before the step started earn the prevention credit
  for 512 of the 1,670 credited injections on LoFi and 1,104 of 3,023 on HiFi. In oracle mode the count is 0 on
  both tiers.

### Where live mode loses catches

Live vs oracle, LoFi then HiFi. Each cell reads "lost / caught by oracle", with catches gained in brackets.

| Error type | LoFi | HiFi |
|---|---|---|
| aseptic | 48 / 111 (2) | 19 / 112 |
| count | 57 / 344 | 21 / 328 |
| detail | 96 / 550 (15) | 51 / 674 (8) |
| omission | 52 / 295 (1) | 33 / 421 (3) |
| timing | 2 / 90 (5) | 0 / 84 (2) |
| wrong_object | 242 / 1021 (5) | 307 / 1044 (3) |
| wrong_value | 104 / 851 (8) | 80 / 952 |
| wrong_well | 1 / 61 | 5 / 60 (1) |

Largest per-error recall losses (oracle -> live):

- **LoFi:** AM-2 wrong_fastener 0.966 -> 0.368, AM-3 wrong_oil 0.911 -> 0.422, WL-3 wrong_medium 0.979 -> 0.543,
  WL-3 breach_aspirate 0.588 -> 0.196, AM-1 final_torque_wrong 0.935 -> 0.571.
- **HiFi:** WL-3 wrong_medium 1.000 -> 0.291, AM-3 wrong_oil 0.956 -> 0.289, AM-2 wrong_fastener 0.968 -> 0.389,
  AM-1 wrong_wheel 0.788 -> 0.212.

Mechanisms:

- **wrong_object.** A background read of a not-yet-done step's correct label confirms that step early and moves the
  position there (R3 from step p-1). The person's real 'next' then overshoots by one. The later wrong-item read
  falls behind the position, on a step whose object is already confirmed. R6 does not apply, because R6 needs p-1
  unconfirmed. R8 drops the read (counted as label:drop_nonstep or label:drop_completed).
  - The sources lens replayed HiFi at bg 0.5 (100 runs, seed 7, pre-fix code; the label rules are unchanged by this
    pass). Of 106 lost catches, 86 were R8 drops, 7 were object:drop_suppressed (a background read of the expected
    label since the position entered the step), and in 11 no lookalike read reached the attributor.
  - Hold 'never' gives HiFi overall recall 0.833 against 0.759 for skip at bg 0.5. That is overall recall, not
    wrong_object recall.
- **Concentration in AM-1 and AM-2.** AM-1 and AM-2 have one labelled step each, so every background read there is
  that step's correct label. This concentration, not the rate alone, drives AM-2 wrong_fastener.
- **AM-1 final_torque_wrong (LoFi, camera).** The injected wrong final torque (150 ft-lb) equals torque_seat's spec.
  When the 'next' into torque_final is missed, the attributor sits at back_off. The 150 read is then dropped as a
  repeat of the confirmed torque_seat. A unit replay confirms this path (AM-1, nav to torque_seat, two 150 reads,
  'next', two 150 reads: 0 ALERTs, value:drop_repeat 2). Its share of the loss was not measured.
- **Current step's own label.** The background pool excludes it. With it included (one unscored point,
  `bg_include_current`), wrong_object recall falls 0.722 -> 0.645 (LoFi) and 0.648 -> 0.611 (HiFi). Live
  wrong_object recall is therefore an upper bound in this respect.
- **Critique anchor.** The critique's untagged anchor, LoFi before-commit 0.717 -> 0.664
  (/tmp/tmp.Y2SHesE3CC/exp.py `exp_assoc`), re-attributed only work readings. Voice step_start kept its true step
  id. It is not comparable with this item's bg-0 live before-commit of 0.550, which also attributes 'next'.

### Sensitivities (live, bg 0.5 unless stated)

- **Matchers:**
  - exact and norm give the same results: LoFi 0.667, HiFi 0.759 recall, identical counters.
  - lev1 gives 0.609 / 0.697, with wrong_object recall 0.511 / 0.423.
  - aware gives 0.664 / 0.758.
- **Holds:** recall at bg 0 / 0.5 / 2.

  | Hold | LoFi | HiFi | Monotone |
  |---|---|---|---|
  | none | 0.741 / 0.553 / 0.482 | 0.860 / 0.534 / 0.434 | yes |
  | skip | 0.704 / 0.667 / 0.602 | 0.863 / 0.759 / 0.643 | yes |
  | strict | 0.680 / 0.664 / 0.619 | 0.858 / 0.809 / 0.727 | not on LoFi (protected 0.547 -> 0.549) |
  | never | 0.683 / 0.630 / 0.598 | 0.860 / 0.833 / 0.809 | yes |

- **Hold choice.** skip is kept. Among holds monotone on both tiers, it gives the highest worst-tier R-AI-4 at the
  ASSUMED 0.5/min: 0.667, against never's 0.630 and strict's 0.664 (strict is not monotone). It costs HiFi 0.050
  recall against strict and 0.074 against never. The worker called skip "the middle choice". That wording was wrong
  and is replaced by this criterion.
- **Due:**
  - "tool" and "never" give identical summaries on both tiers at 300 runs. "tool" fires 3 times in HiFi and 0 in
    LoFi.
  - "always" costs FA/h, LoFi 1.26 -> 1.33 and HiFi 0.94 -> 0.96, and LoFi recall, 0.667 -> 0.664.
  - The simulator never injects a wrong value equal to another step's spec. So no due setting can gain a catch in
    the simulator.

### Acceptance

- **(a)** The WL-1 sequence gives 0 ALERTs under every matcher. The critique's naive adapter gives 3.
  - Under exact (the default), the lot-line and case-variant reads are dropped, so mm_mix is not confirmed and its
    gate will ask.
  - Under norm, lev1 and aware, mm_mix is confirmed.
- **(b)** k reads of 'GAPDH-F 10uM' at mm_primer_r give exactly 1 wrong_object ALERT naming mm_primer_r.
- **(c)** Fewer than k reads of the omitted mm_probe's label do not mark it ok, and the gate ASKs.
  - At k or more reads, the omitted step is confirmed (under R3, R1 or R4) and the gate stays silent. This is a
    documented limit: a label read cannot tell a tube in hand from a tube used.
- **(d)** No sentinel reaches the attributor. A leak test replaces every work and voice Obs's step: live alerts do
  not change, and oracle alerts do.
- **(e)** An ast check finds no import from assistant.sim or bench in assistant/live/, including the new source.py.
- **(f)** All four matchers agree with bench.lookalike.match on every label_pairs() pair.
- **(g)** Oracle mode equals run.run_once per run (100 runs, seed 7, both tiers) and equals run.simulate's summary.
- **(h)** The 100-run CRN sweep is monotone on both tiers.
- **(i)** git diff ee48086 on perception.py, run.py, trace.py, engine.py, model.yaml, the procedures and eval/ shows
  no change.
  - procedure.py changed by +11 lines in commit 366204e, the rule-reports item's P3 guard. Plan.json gives that file
    to rule-reports, not to this item.
- **(j)** Both sim_<tier>_live.json files exist in the private out dir, tabulated above.

## Files

Owned by this item (all paths under arglasses/):

- `assistant/live/__init__.py`: exports, including the new AttributedSource, DUES and DEFAULT_DUE.
- `assistant/live/attribute.py`: the Attributor (position, votes, label rules R1-R8, value, count, well, detail and
  zone rules, hold, due).
- `assistant/live/match.py`: the matchers exact, norm, lev1 and aware. Default exact. Bounded caches.
- `assistant/live/source.py` (new this pass): AttributedSource, a perception Source (assistant/perception/base.py)
  that feeds Reads to one Attributor.
- `assistant/sim/untagged.py`: oracle Obs to untagged Reads (sentinel substitution, background reads, false
  accepts, CONFUSIONS).
- `assistant/sim/live_run.py`: CLI and report, with run_once_mode, simulate_mode, live_report, modes_block,
  matcher_for, precue_check and HOOKS_FOR_CYCLE4.
- `assistant/tests/test_live_attribution.py`: 40 tests.
- `data/live-attribution.yaml`: records live-bg-read-rate, live-attribution-sweeps, live-attributor-policy,
  kws-uav-rotor-false-alarms and nasa-clarissa-side-talk-rejection.
- `cycles/c003/live-step-attribution.md`: this report.

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens. c = confirmed, r = refuted, u = unverifiable,
"-" = not reviewed. "Re-run" means this pass replaced the number with the 300-run figure from the post-fix tree
(/tmp/tmp.Mw65iyKUzB).

| Claim (worker) | Source | S | E | I | Fix |
|---|---|---|---|---|---|
| Oracle vs live, 300 runs, seed 7, bg 0.5: LoFi live 0.666/0.517/1.27/3.54/0.561/0.029, HiFi live 0.759/0.689/0.94/4.79/0.749/0.027 (oracle as above) | sim_<tier>_live.json modes.*.summary | c | c | c | Re-run: LoFi live 0.667/0.521/1.26/3.58/0.565/0.029, HiFi 0.759/0.691/0.94/4.79/0.750/0.027; oracle unchanged |
| Background sweep 0/0.5/2 monotone on both tiers, with the stated values | bg_sweep | c | c | c | Re-run (table above); still monotone |
| Acceptance (h) passes at 100 runs, CRN | test_h_background_reads_never_help | c | c | c (also seeds 1, 2, 3, 11) | Passes on the post-fix code |
| Voice false-accept sweep values; LoFi protected non-monotone | false_accept_sweep | c | c | c | Re-run; values within 0.001-0.004 of the worker's |
| (Open question) LoFi protected rises at 10/h because extra early gate ASKs earn protected credit | worker's reading of the sweep | - | **r** | - | Rewritten: the rise is run.score_run's pre-cue prevention overlay. Prevented goes 0.120 -> 0.211 while before-commit falls 0.521 -> 0.471, and early ASKs refused go 73 -> 780. New precue_check block and run.py hook. |
| Catches lost by type, live vs oracle | lost_by_type | c | c | c | Re-run (table above): wrong_object 244 -> 242 LoFi, 308 -> 307 HiFi; wrong_value 106 -> 104 LoFi |
| Largest recall losses (LoFi list: AM-2 wrong_fastener, AM-3 wrong_oil, WL-3 breach_aspirate) | per_procedure | **r** | **r** | c (with fix) | Added WL-3 wrong_medium 0.979 -> 0.543 as the third LoFi loss, and AM-1 final_torque_wrong 0.935 -> 0.571 with its mechanism |
| wrong_object loss mechanism: early confirm, overshoot, the later wrong read "dropped by R6" | decision logs, diag2.py | c (R8, not R6) | c (R8, not R6) | u | R8 drops it, because R6 needs p-1 unconfirmed. Added the sources lens's 86 / 7 / 11 of 106 split. "never 0.832 vs 0.759" relabelled as overall HiFi recall (now 0.833 vs 0.759). |
| Hold sensitivity values (none / skip / strict / never) | hold_sensitivity | c (docstring stale) | c | c | Re-run (table above). The attribute.py docstring's stale 100-run LoFi figures are replaced by the 300-run values. |
| Matchers in sim: exact = norm; lev1 0.607 / 0.696; aware 0.663 / 0.757 | matcher_sensitivity | c | c | c | Re-run: lev1 0.609 / 0.697, aware 0.664 / 0.758 |
| Default matcher norm; bench figures | bench/LOOKALIKE.md | c (figures), major problem (choice) | minor problem (reason) | c | Default is now exact (finding 2: 2 / 6 / 12 of 86,832). live_run uses the design's label_matcher (exact in both). The match.py and data src no longer claim that acceptance (a) needs norm. |
| Live asks/h and FA/h per procedure (WL-2, AM-1, WL-4) | per_procedure | c | c | c | Re-run: WL-2 asks/h 23.32 / 17.73 live; WL-4 FA/h 2.63 / 2.35 live |
| (Open question) WL-4 and WL-1 primer_f/primer_r declare each other's labels | procedures | **r** (WL-1 one-directional) | - | **r** | Reworded: WL-4 is mutual. Only WL-1 mm_primer_r declares mm_primer_f's label. |
| Spoken FA/h 0.07 -> 0.27 / 0.31 | modes.*.summary | c | c | c | Re-run: 0.26 (LoFi), 0.31 (HiFi) |
| Score effect of the switch: LoFi 63.0 / 62.8 / 60.3, HiFi 61.0 / 60.9 / 58.2 | worker's scratch dirs | c | c | c (cite a re-run on final code) | Re-run on a fresh 2026-12-05 03:49 snapshot with the corrected patch: LoFi 63.0 / 62.8 / 60.4, HiFi 61.0 / 60.9 / 58.2 (Checks) |
| Critique reviewers' naive associator: LoFi 60.9, HiFi 53.4 at 0.5/min | rule-review/P4.md:55-57 | c | c | c | None. These are unrerun reviewer figures. |
| Sentinels: 142 / 133 in oracle Obs, 0 reach the attributor | modes.live.sentinels | c | c | c | Re-run: same |
| Oracle mode reproduces run.run_once per run | test_g_* | c | c | c | Passes post-fix |
| Acceptance (a), (b), (c) | test_a/b/c | c | c | c | (a) now runs under every matcher. Default exact gives 0 ALERTs without confirming mm_mix; norm confirms it. |
| Switched suite: 723 passed except eval/test_sources.py | worker's 63-test subset | c (observed 780 + 1 failed) | c (780 + 1 deselected) | c | Observed on the corrected 4-file patch over the 03:49 snapshot: 802 passed, 1 failed (eval/test_sources.py). "723" was inferred, never observed. |
| UAV KWS 1.1 / 27 / 143 FA/h, 3.8 per 100 words; Clarissa 96 % rejected | arXiv 2609.31699 p.4; NTRS 20050009949 p.4 | c | c | c | Added the note that the running text beside Fig. 2 gives 0.8/h for plain log-mel at 0.7 (re-read with curl) |
| No published per-minute incidental label-read rate; EgoTextVQA "kept 1,800 of 5,063" | arXiv 2502.07411v2 p.3 | **r** | c | c | Re-read p.3 with curl: 1,800 passed the automatic > 5 % filter, and 933 were kept after manual filtering. Corrected in the data notes. |
| Absence of a per-minute background rate | scout 1 | u | - | c | Stays ASSUMED |
| bg 0.5 ASSUMED, src = P4b 3 text; sweep points from P4b 4 and critique #8; max_jump 3 = Policy default; k_confirm 2 = design | critique.md:44, 50; P4.md:22-23; engine.py:52; designs | c | - | - | None |
| CONFUSIONS come from bench/README.md h >= 16 px lines and LOOKALIKE finding 3 | bench/README.md:254-264 | **r** ('0'->'6', 'S'->'5') | - | problem ('0'->'6', '1'->'l', 'S'->'5') | Removed '0'->'6' and 'S'->'5'. Kept '1'->'l', which finding 3 shows (S1 read as Sl). The comment now lists every measured pair. |
| Sweeps note: two orders of magnitude between a bare spotter and a gated wake word | data notes | **r** | **r** | - | Replaced with what the two records measure, and stated that no gated or wake-word per-hour rate was found |
| calc.sources: 0 errors | calc.sources | c | - | - | Re-run at 03:45: 0 errors. The final re-run shows 2 errors in another item's in-progress files (designs/lofi/bom.csv against data/lofi-parts.yaml) and none in this item's (Checks). |
| Acceptance (i): no change to the frozen files | git diff ee48086 | c | - | c | Re-checked: same |
| attribute.py Hold docstring 100-run figures | docstring | (problem) | **r** | **r** | Replaced with the 300-run hold_sensitivity values and the criterion |
| "skip was kept as the middle choice" | worker's report | - | - | **r** | Replaced with the criterion: the highest worst-tier R-AI-4 at 0.5/min among holds monotone on both tiers |

## Rule changes

These are new constants and model choices for the P3 (4) Rule-changes log. All are live mode only, and unscored
until the P4b 6 switch. Each is listed with where it lives.

| Constant or choice | Value | Status and source | Where |
|---|---|---|---|
| bg_read_per_min_lab_bench / _bsc / _hangar / _ramp | 0.5 reads/min each | ASSUMED. src is the P4b 3 text. 0.5 is critique #2's exp2 value (critique.md:44). Replace with a B-7 bench log. | data/live-attribution.yaml#live-bg-read-rate |
| bg_read_sweep_per_min | [0, 0.5, 2] | derived, simulation design choice: the P4b 4 sweep points | #live-attribution-sweeps |
| voice_false_accept_sweep_per_hour | [0, 10, 30] | derived: critique #8's 10/h and 30/h, plus 0 | #live-attribution-sweeps |
| voice_false_accept_per_hour_default | 0 | ASSUMED: the headline adds no false accepts. Replace with a B-51 measurement. | #live-attribution-sweeps |
| max_jump | 3 | ASSUMED: engine Policy.max_jump default, which neither design sets. Replace with the largest forward jump in the B-7 pilot logs. | #live-attributor-policy |
| k_confirm | 2 | Design ai.policy.k_confirm, read at run time. Documented only. src research/procedural-error-detection-ai.md#f9. | #live-attributor-policy |
| matcher_default | **exact** (was norm) | bench/LOOKALIKE.md finding 2 (2 / 6 / 12 of 86,832), and both designs' ai.policy.label_matcher. The fallback for a design that declares none. | #live-attributor-policy; match.DEFAULT_MATCHER |
| Label matcher in the sim | design's ai.policy.label_matcher (exact in both) | The design's declared value | live_run.matcher_for |
| hold_default | skip | derived, simulation design choice. Criterion above; four holds, 300 runs. | #live-attributor-policy; attribute.DEFAULT_HOLD |
| due (new) | "tool" | Code design choice. Values never / tool / always; no measured input. Sim effect 0 at 300 runs. | attribute.DEFAULT_DUE |
| Repeat rule (new) | A value agreeing with the confirmed current step is dropped; a wrong value after p is confirmed goes to the next unconfirmed step that takes it | Structural rule | attribute._numeric |
| Attribution window | [p-1, p+max_jump] | Structural rule | attribute.py |
| Event-channel votes | A tool, count, detail or zone reading counts as k_confirm votes | Structural rule | attribute.EVENT_CHANNELS |
| Frame expansion | A frame-voted reading (text, barcode, well) is expanded into k_confirm frame reads | Sim model choice | untagged.FRAME_CHANNELS |
| CONFUSIONS | Measured pairs only. Removed 0->6 and S->5. Uniform draw, not weighted by count. | bench/README.md:254-264; LOOKALIKE.md finding 3 | untagged.CONFUSIONS |
| Misread fallback | Delete one character when the label has no confusable character | ASSUMED | untagged.misread |
| NEIGHBOUR substitution | The nearest object step before or after, drawn 50/50. With no other object step (AM-1, AM-2), the step's declared lookalike. | Sim model choice | untagged.neighbour_label |
| Background string pool | Other steps' expected labels, uniform; the current step excluded (P4b 2 wording); not-yet-done and omitted steps included | Sim model choice (upper bound for wrong_object; bg_include_current sensitivity) | untagged.background_reads |
| Background read timing and channel | Uniform over the run; perception's 'fast' latency; channel 'text'; only designs with a text channel | Sim model choice | untagged.background_reads |
| Voice false accepts | Uniform over the run, VOICE_LATENCY_S, channel 'voice'; only designs with a voice channel | Sim model choice | untagged.false_accepts |
| Side-stream seeding | Each stream seeded from (seed, procedure, run, stream); Poisson quantile of one uniform, so rates are nested | Sim model choice | untagged.stream_rng |

Context records, not used by the sim:

- kws-uav-rotor-false-alarms: 1.1, 27 and 143 FA/h, and 3.8 firings per 100 non-command words (arXiv 2609.31699
  p.4). The running text gives 0.8/h on rotor noise.
- nasa-clarissa-side-talk-rejection: 0.96 (NTRS 20050009949 p.4).

## Fixes made

1. **Matcher (sources lens, major; engineering lens, minor).**
   - `match.DEFAULT_MATCHER` is now `exact`.
   - live_run's new `matcher_for(params)` uses the design's `ai.policy.label_matcher` (exact in both designs) and
     falls back to the data record. run_once_mode, simulate_mode, live_report and modes_block use it.
   - The data record matcher_default is now `exact`, with src finding 2 and the designs. Its notes say it is the
     fallback.
   - The match.py docstring rationale is rewritten. It no longer claims acceptance (a) needs norm, and it notes that
     exact = norm in the sim.
   - test_a now runs under every matcher. New tests: test_a_default_matcher_is_exact and
     test_live_run_uses_the_designs_label_matcher.
   - Re-run: exact and norm give identical results at 300 runs, so no headline number moved because of this.
   - Consequence for the switch: once live mode is scored, the read of `ai.policy.label_matcher` must be declared in
     assistant/sim/reads.py. The patch does this (fix 5).
2. **Repeat values (engineering lens, major).**
   - `_numeric` drops a reading that agrees with the confirmed current step (value:drop_repeat). Before, that
     reading confirmed a later step with the same spec.
   - A wrong reading at a confirmed p now goes to the nearest unconfirmed step ahead (rule "ahead") instead of being
     suppressed as p's.
   - Tests: test_value_repeat_of_confirmed_step_does_not_confirm_a_later_step (WL-1),
     test_tool_repeat_of_confirmed_step_does_not_confirm_a_later_step (AM-4) and
     test_wrong_value_after_a_confirmed_step_goes_to_the_next_step (WL-1, one wrong_value ALERT naming
     mm_primer_r).
   - Effect at 300 runs: live before-commit LoFi 0.517 -> 0.521, HiFi 0.689 -> 0.691. Still monotone.
3. **Due rule (engineering lens, major).**
   - New `due` setting (DUES never / tool / always, DEFAULT_DUE "tool"). A tool reading that misses p's due value
     but equals a later step's spec is wrong_value for p ("due"), unless it also agrees with an unconfirmed p-1.
   - Camera reads keep the old behaviour. That is documented in the attribute.py docstring and pinned by
     test_camera_value_equal_to_a_later_spec_jumps_documented_limit.
   - Test: test_tool_value_equal_to_a_later_spec_is_the_current_steps_wrong_value (AM-1 torque_seat with 40 ft-lb
     raises one ALERT, and torque_final is not confirmed).
   - Measured never / tool / always at 100 and 300 runs (Sensitivities).
4. **Pre-cue overlay (engineering lens, major).**
   - New `precue_check` in every mode's output and in every sweep point's brief: injections_cued,
     cued_only_before_step_start, prevented and protected with and without the lower bound.
   - markdown() shows the prevented and "R-AI-8 with cue lower bound" columns. monotone() reports prevented as
     information, not as an assertion.
   - The worker's open question 2 is rewritten.
   - The score_run change (`s.start <= a.t <= lead`) is a cycle-4 hook for the run.py owner, logged under Rule 3.
     This item cannot edit run.py.
5. **Switch patch durability and sampling (all lenses; engineering lens, major).**
   - The patch is pasted verbatim below and HOOKS_FOR_CYCLE4 points here, not at the scratch path.
   - The patch's run_once takes `seed=None, run=None`. A caller with only rng gets seed = crc32 of the generator
     state, read without drawing. Before, every such caller's runs shared the (0, proc, 0) background stream.
   - The patch now also declares `ai.policy.label_matcher` in assistant/sim/reads.py SIM_READS, as
     `LIT("exact")`. live_run reads that key after fix 1. Without the declaration, the switched suite failed
     calc/test_read_sets.py::test_sim_read_set_both_ways (801 passed, 2 failed). With it, the suite passes except
     the eval/test_sources failure. The declaration moves neither score at one decimal.
   - Re-verified: git apply --check on the main tree, the full suite on a switched copy, and scores.
6. **CONFUSIONS (sources and integrity lenses, minor).** Removed '0'->'6' and 'S'->'5', which no bench line shows.
   Kept '1'->'l' (finding 3: S1 read as Sl). The comment now lists every measured pair. The misread fallback is
   marked ASSUMED. Re-run: sentinel counts unchanged (142 / 133). No headline moved.
7. **Sweeps note (sources and engineering lenses, minor).** Replaced the "two orders of magnitude" sentence with what
   the two records measure, and stated that no per-hour rate for a gated or wake-word spotter was found.
8. **EgoTextVQA (sources lens, minor).** "1,800 passed the automatic > 5 % filter; 933 were kept after manual
   filtering". Verified on arXiv 2502.07411v2 p.3 with curl.
9. **Hold rationale (all lenses, minor).**
   - The attribute.py docstring now quotes the 300-run hold_sensitivity for all four holds and states the criterion.
   - The data hold_default src lists none / skip / strict / never, 300 runs, with the criterion and values.
   - "Middle choice" is gone.
10. **Background model limits (engineering and integrity lenses, minor).**
    - The untagged.py docstring and the live-bg-read-rate notes now state two limits: the current-step exclusion
      (wrong_object recall is an upper bound) and the per-setting concentration in AM-1 and AM-2.
    - New `bg_include_current` option in background_reads, convert, run_once_mode and simulate_mode.
    - live_report gains an unscored `bg_include_current` point.
    - Test: test_background_pool_excludes_the_current_step_unless_asked.
11. **Well and detail residue (integrity lens, minor).** The untagged.py docstring now states two things:
    - a well read's 'expected' and a detail read's 'ok' come from perception.py's true step;
    - test_d does not perturb either.

    Listed under Issues left with an acceptance check.
12. **AttributedSource (engineering lens, minor).**
    - New `assistant/live/source.py` (perception Source adapter), exported in `__init__`.
    - New hook: lofi_cue_inputs must send Read('next') to the attributor.
    - Test: test_attributed_source_yields_attributed_obs_in_order. The ast check (e) covers the new file.
13. **Bounded caches (engineering lens, minor).** match.py's three `lru_cache`s use maxsize=65536. Results are
    unchanged and test_f still passes.
14. **KWS note (sources lens, optional).** Added the running text's 0.8/h beside Table 2's 1.1/h.
15. **Report wording (all lenses).**
    - Added WL-3 wrong_medium to the LoFi largest losses.
    - The mechanism now says R8, not R6, with the 86 / 7 / 11 split.
    - "never 0.833 vs 0.759" is labelled as overall recall.
    - The WL-1 lookalike is one-directional.
    - The switched suite count is observed, not inferred.
    - Added a line on why the critique's 0.664 anchor is not comparable. Verified: its exp_assoc leaves voice
      step_start with the true step id.

## Rejected review points

- **Integrity lens: "'1'->'l' is not in the cited bench lines".** Kept. bench/LOOKALIKE.md finding 3 reports `S1`
  read as `Sl`, a 1->l substitution. The CONFUSIONS comment now cites it explicitly.
- **Engineering and integrity lenses: EgoTextVQA "kept 1,800 of 5,063" confirmed.** Overruled by the sources lens
  and by my own read of arXiv 2502.07411v2 p.3: "After automatic filtering, we obtain ... 1,800 from EgoSchema ...
  we further filter the unqualified videos ... we obtain 933/700 videos from Ego4D/RoadTextVQA". The data note is
  corrected.
- **Engineering lens: persist the patch as a `SWITCH_PATCH` string in live_run.py.** Not done in that form. The
  patch is persisted verbatim in this report, a repo file, as the sources and integrity lenses asked, and
  HOOKS_FOR_CYCLE4 points to it. A second copy as a Python string would go stale silently, and no code reads it.
- **Engineering lens: apply the "due" rule to every channel.** Adopted for the connected-tool channel only:
  - For tools the measured sim cost is 0.
  - For camera reads it costs FA/h (+0.07 LoFi, +0.02 HiFi) and LoFi recall (-0.003) at 300 runs, with no injected
    error in the sim that it could catch.
  - A missed camera reading followed by the next step's correct value is as likely as a wrong value that happens
    to equal the next spec.

  The camera case is documented, pinned by a test, and listed under Issues left. The reviewer offered this
  alternative.

## Checks

| Command | Result |
|---|---|
| `python3 -m calc.sources` (main tree) | 03:45: 0 source errors, 1 warning (assistant/sim/model.yaml inject_p, not this item's), 707 data records. Final re-run, before 03:58 UTC: 2 source errors, both in designs/lofi/bom.csv against data/lofi-parts.yaml (Chums retainer and Condor pouch prices). Both files are being edited by another item right now; neither is this item's. 0 errors in data/live-attribution.yaml. |
| `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/live-attribution.yaml` | ok |
| `python3 -m pytest -q assistant/tests/test_live_attribution.py` (private ARGLASSES_OUT) | 40 passed |
| `python3 -m pytest -q` (main tree, private ARGLASSES_OUT, 2026-12-05 03:45) | 796 passed, 1 failed. The failure is eval/test_sources.py::test_url_and_placeholders (`check('UNVERIFIED: ...')` returns 0.0, expects 0.5), in calc/sources.py, another item's file |
| `ARGLASSES_OUT=/tmp/tmp.Mw65iyKUzB python3 -m assistant.sim.live_run --tier {lofi,hifi} --runs 300 --seed 7` | Wrote sim_lofi_live.json and sim_hifi_live.json (acceptance (j)); tables above |
| due never / always at 300 runs (scratch script) | Tool = never on both tiers; always: FA/h +0.07 / +0.02 |
| git diff ee48086 on the frozen files | Only procedure.py +11 (commit 366204e, rule-reports) |
| `git apply --check` from the repo root, on the patch extracted from this report's diff block (4 files), main tree 2026-12-05 | ok (checked 03:49 for the first three files and again after adding the reads.py hunk) |
| Full suite on the switched copy (snapshot 03:49 plus the 4-file patch, private ARGLASSES_OUT) | 802 passed, 1 failed (eval/test_sources.py, as in the main tree). With only the first three files patched (no reads.py hunk): 801 passed, 2 failed. The extra failure was calc/test_read_sets.py::test_sim_read_set_both_ways, an undeclared read of `ai.policy.label_matcher`. |
| Private score check, snapshot 2026-12-05 03:49, `assistant.sim.run --runs 300 --seed 7` for both tiers, then `eval.score` | Baseline (oracle, as committed): LoFi **63.0**, HiFi **61.0**. model.yaml bg_read_per_min entry only (baseline sims scored in the switched tree): LoFi 62.8, HiFi 60.9. Switched (live default): LoFi **60.4**, HiFi **58.2**. Each of these is the same with and without the reads.py hunk. The switched sim_<tier>.json summary equals the live summary above, and its bg_sweep is monotone. Dirs: /tmp/tmp.iTWoYgQ7vy (baseline), /tmp/tmp.Dkaix7mSsM (switched sims). |

The default scored output is unchanged by this item (acceptance (i)). This pass ran no `eval/` write.

## Issues left

1. **Pre-cue overlay lower bound (run.py owner, cycle 4).**
   - Change: in `assistant/sim/run.py` score_run, `cued = any(... and s.start <= a.t <= lead ...)`, logged under
     Rule 3 with before / after, with or before the P4b 6 switch.
   - Acceptance:
     - oracle R-AI-8 unchanged at 300 runs, seed 7 (LoFi 0.719, HiFi 0.859);
     - live protected equals sim_<tier>_live.json `precue_check.protected_with_lower_bound` (0.541 / 0.706 on
       today's tree);
     - R-AI-8 is monotone in both live sweeps.
2. **Per-design attributor hold (open question 1).**
   - Change: put the hold in designs/*/params.yaml ai.policy and have live_run read it.
   - Acceptance:
     - hold_sensitivity is monotone for the chosen hold on that tier;
     - R-AI-4 at bg 0.5 is at least skip's (LoFi 0.667, HiFi 0.759).
3. **Attributor resync.**
   - Change: a 'next' that follows a label-driven forward move within the same step confirms that move instead of
     advancing again.
   - Acceptance:
     - HiFi wrong_object lost at bg 0.5 drops below 307 of 1044;
     - the bg sweep stays monotone (test_h);
     - no tier's R-AI-4 or R-AI-5 at bg 0 falls below skip's (LoFi 0.704 / 0.550, HiFi 0.863 / 0.801).
   - Evidence and expected effect:
     - The engineering lens's scratch resync gave HiFi bg 0.5 recall 0.742 -> 0.782 but LoFi bg 0 before-commit
       0.570 -> 0.549 (100 runs). This may need a per-design key.
     - It addresses the R8 drops (about 80 % of lost wrong_object catches in the sources lens's replay). It does not
       address the 7 % suppressed by a background read of the expected label, or the 10 % with no lookalike read.
4. **R2 wrong_object on a neighbour's declared lookalike.**
   - Change: require an in-hand cue (hand-object association or a pick event) before alerting on a lookalike that is
     also another step's correct item.
   - Acceptance: WL-4 live FA/h at bg 0.5 below 1.0 (today 2.63 LoFi, 2.35 HiFi), with weigh1 and weigh2 recall not
     lower.
5. **Well and detail residue.**
   - Change: Attributor._well computes 'expected' from the attributed step's plate map and its own dispense counter.
     The VLM detail question names the attributed step.
   - Acceptance: test_d also replaces Obs.data['expected'] on well Obs (and the detail truth source) with a bogus
     value, and live alerts are unchanged.
6. **Camera value repeat ambiguity (AM-1 final_torque_wrong LoFi 0.935 -> 0.571).**
   - The problem: a camera reading equal to a confirmed earlier step's spec is dropped as a repeat, even when it is a
     new wrong application.
   - A related gap: an idle or intermediate display value read at a step with no value check (say 0 during
     back_off) is blamed on the next value step as a wrong reading (rule "ahead"). The simulator never emits such
     reads, so this is unmeasured.
   - Change: a display-history and settle rule.
     - A reading equal to a confirmed step's spec is a repeat only if the display has not changed since the
       confirmation.
     - A wrong reading needs the display to have settled at the step that takes it.
   - Acceptance:
     - unit tests: AM-1, 150 confirmed at torque_seat, then 'next' to back_off. A display that changes and then
       settles at 150 gives one wrong_value ALERT for torque_final. A lingering 150 gives none. An idle 0 at
       back_off gives none.
     - no live sim summary falls.

     The sim emits one value per step, so it needs a display-history model before it can show the gain.
7. **Camera reads of a later step's spec (due for camera).**
   - The problem: a camera value equal to a later step's spec moves the position with no ALERT (pinned by
     test_camera_value_equal_to_a_later_spec_jumps_documented_limit).
   - Acceptance: the camera rule raises wrong_value in that test, with live FA/h at bg 0.5 up by no more than 0.02 on
     either tier at 300 runs.
8. **LoFi runtime position tracker (build/lofi owner).**
   - Change: build/lofi/runtime/lofi_cue_inputs.py sends Read('next') through `assistant.live.AttributedSource`
     instead of building Obs(step=engine.cur + 1).
   - Acceptance: a replay test shows a single position tracker. The engine's step_start ids equal the attributor's
     position after every 'next'.
9. **Background rate and pool (B-7 bench lane).**
   - Change: log non-step label reads per minute per setting, and per labelled item in view, with the LoFi camera at
     a dressed bench (strings that pass the OCR gate and the k-of-n vote). Also log whether the step's own correct
     item is in view while a wrong one is in hand.
   - Acceptance:
     - the four bg_read_per_min_* values in data/live-attribution.yaml carry a measurements/ src instead of
       ASSUMED;
     - the bg_include_current point is replaced by the measured share.
10. **Voice false accepts (B-51 / voice lane).**
    - Change: measure false 'next' accepts per hour at 65 and 85 dBA with two people talking, using the design
      recogniser.
    - Acceptance: voice_false_accept_per_hour_default is sourced, and false_accept_sweep is re-run with that point.
11. **eval/test_sources.py::test_url_and_placeholders fails in the working tree.** calc/sources.py belongs to another
    item. Acceptance: the full suite is green.

## Follow-ups

- **Cycle 4, P4b 6 switch** (the analyst who owns run.py, perception.py and model.yaml, plus assistant/sim/reads.py
  for the read-set entry).
  - Apply the patch in "Cycle-4 switch patch" below, from the repo root.
  - Land the score_run lower bound (Issues left 1) with or before it, logged under Rule 3.
  - live_run.constants() already reads model.yaml first, and test_g already asks for oracle by name when run_once
    takes step_tag, so this item's files need no edit at the switch.
  - Acceptance: python3 -m pytest -q green except eval/test_sources.py, and scores near LoFi 60.4 and HiFi 58.2 on
    today's tree, before the score_run change.
- Issues left 2-10 above, each with its acceptance check.

## Cycle-4 switch patch

Verified on 2026-12-05:

- `git apply --check` passes from the repo root against the working tree (03:49 UTC).
- Applied to a fresh copy of that tree, it gives the switched scores above.
- The full suite on that copy: 802 passed, 1 failed. The failure is eval/test_sources.py::test_url_and_placeholders,
  which fails in the main tree too.

Compared with the worker's scratch patch, this one makes two changes:

- run_once's `seed` and `run` default to None, and the side streams are seeded from the generator's state for
  callers that pass only rng.
- A fourth file is patched: assistant/sim/reads.py declares `ai.policy.label_matcher`.

The switch item therefore needs reads.py in its owned files, together with run.py, perception.py and model.yaml.

```diff
--- a/arglasses/assistant/sim/run.py
+++ b/arglasses/assistant/sim/run.py
@@ -99,7 +99,24 @@
     return alerts
 
 
-def run_once(proc, params, ref, rng, inject):
+# The scored step tagging (rule P4b, cycles/c003/rule-review/P4.md): "oracle" gives every reading its true step;
+# "live" sends untagged reads through assistant/live/attribute.py (assistant/sim/live_run.py run_once_mode).
+STEP_TAG = "live"
+STEP_TAGS = ("oracle", "live")
+
+
+def run_once(proc, params, ref, rng, inject, step_tag: str = STEP_TAG, *, seed: int | None = None,
+             run: int | None = None, bg_per_min=None):
+    if step_tag not in STEP_TAGS:
+        raise ValueError(f"step_tag {step_tag!r}: one of {STEP_TAGS}")
+    if step_tag == "live":
+        from .live_run import run_once_mode
+        from .perception import BG_READ_PER_MIN
+        if seed is None:  # a caller with only rng: seed the side streams from its state, without drawing from it
+            import zlib
+            seed, run = zlib.crc32(repr(rng.bit_generator.state).encode()), 0
+        return run_once_mode(proc, params, ref, rng, inject, "live", seed=seed, run=run or 0,
+                             bg_per_min=BG_READ_PER_MIN if bg_per_min is None else bg_per_min)
     tr = make_trace(proc, rng, inject)
     obs = Perception(params, ref, proc, rng).observe(tr)
     eng = Engine(proc, policy_for(params))
@@ -375,9 +392,11 @@
     return {k: round(v / scale, nd) for k, v in out.items()}
 
 
-def simulate(tier: str, runs: int, seed: int, verbose=False, write=True, params=None):
+def simulate(tier: str, runs: int, seed: int, verbose=False, write=True, params=None, step_tag: str = STEP_TAG,
+             bg_per_min=None):
     """Run the Monte Carlo; write eval/sim_<tier>.json unless write is False (tests must not overwrite it).
-    `params` replaces the design's params.yaml (an in-memory copy, for sweeps and tests)."""
+    `params` replaces the design's params.yaml (an in-memory copy, for sweeps and tests). `step_tag`: STEP_TAG
+    (module comment); the written file also carries the other mode and the live bg sweep (P4b 4)."""
     params = params if params is not None else load_params(tier)
     ref = load_requirements()["reference"]
     rng = np.random.default_rng(seed)
@@ -391,13 +410,13 @@
     early = dict(refused=0, by_level=defaultdict(int), by_type=defaultdict(int), injections_only_early=0)
     for proc in procs:
         hours = fa = asks = 0.0
-        for _ in range(runs):
+        for ri in range(runs):
             inject, used_steps = [], set()
             for e in proc.errors:
                 if e.step not in used_steps and rng.random() < INJECT_P:
                     inject.append(e)
                     used_steps.add(e.step)
-            tr, alerts = run_once(proc, params, ref, rng, inject)
+            tr, alerts = run_once(proc, params, ref, rng, inject, step_tag, seed=seed, run=ri, bg_per_min=bg_per_min)
             res, f, a = score_run(tr, alerts, rng)
             ins.add(proc, tr, alerts, res)
             tot_alerts += sum(x.level == "ALERT" for x in alerts)
@@ -478,7 +497,10 @@
                                        key=lambda x: -x["per_hour"])[:10],
                per_channel=per_channel, asks=asks_prec, modality=mod,
                sensitivity=ins.sensitivity(asks_prec["precision_at_base_rates"], per_channel))
+    out["step_tag"] = step_tag
     if write:
+        from .live_run import modes_block
+        out.update(modes_block(tier, runs, seed, step_tag, params=params))
         (out_dir() / f"sim_{tier}.json").write_text(json.dumps(out, indent=1) + "\n")
     if verbose:
         print(json.dumps(dict(tier=tier, summary=summary, by_type=out["by_type"],
--- a/arglasses/assistant/sim/perception.py
+++ b/arglasses/assistant/sim/perception.py
@@ -79,6 +79,7 @@
 ASR_OK_OVER_SPEC = MODEL["asr_ok_over_spec"]
 OCR_W = MODEL["ocr_logistic_width_px"]
 BARCODE_PPM = MODEL["barcode_min_ppm"]
+BG_READ_PER_MIN = MODEL["bg_read_per_min"]  # {setting: background label reads per minute}; live mode only (P4b 3)
 # rule (iii) of step_delay(): the completion-to-report delay of the best-F1 published recogniser (STORM-PSR on
 # IndustReal), read from the record at run time; ASSUMED for any recogniser whose record has no psr_delay_s
 FALLBACK_STEP_DELAY_REF = "data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s"
--- a/arglasses/assistant/sim/model.yaml
+++ b/arglasses/assistant/sim/model.yaml
@@ -94,4 +94,9 @@
   src: "derived: detection rate of seeded errors by an independent second checker whose checklist item says what to look for and where, mapped to an operator re-checking their own step after an ASK that names the step and the item. A self-check is the case most exposed to the confirmation bias the independent check is designed to avoid ('the person checking the medication is likely to see what they expect to see'), so 0.8 is the upper end of the mapping. White et al. 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC3002832/ (doi 10.1136/qshc.2009.032862, simulated chemotherapy double checks by 10 nurses): 'When the checklist included specific instructions detailing what to look for and where to look ... detection rates were much higher (80-90%)'; pump-programming errors 51/60 and 48/60, patient-identification errors 16/20 with a specific item vs 3/20 without (pooled specific checks 115/140 = 0.82). A larger RCT of standard five-rights checks not directed at the specific embedded error gives 0.722 overall, 0.663 for single checks and 0.777 for independent double checks (Westbrook et al. 2026, https://doi.org/10.1136/bmjqs-2025-019743, 82 nurses, 640 detection opportunities). No self-check detection rate was found"
   note: "The paper reports 51/60 as '90%' (it is 85%). White's order-label mismatch errors, whose checklist item was not made specific, were found 9/20 and 12/20. p_notice is live: it drives R-AI-4, -5 and -8 (cycle-2 live-tree; earlier figures here came from older sim code and designs): at 0.4 / 0.66 / 0.70 / 1.0, LoFi R-AI-4 0.819 -> 0.705 / 0.780 / 0.791 / 0.870, R-AI-5 0.700 -> 0.643 / 0.682 / 0.688 / 0.729, R-AI-8 0.725 -> 0.671 / 0.708 / 0.714 / 0.752; HiFi R-AI-4 0.848 -> 0.732 / 0.809 / 0.819 / 0.908, R-AI-5 0.774 -> 0.693 / 0.748 / 0.754 / 0.816, R-AI-8 0.798 -> 0.724 / 0.773 / 0.780 / 0.837. R-AI-6 and R-AI-7 do not move. HiFi is below its R-AI-4, -5 and -8 targets (0.90 / 0.85 / 0.90) already at 0.8; LoFi stays above its targets (0.75 / 0.6 / 0.7) at 0.66. Replace with: bench self-check test, n >= 20 operators x 10 seeded errors each in wl1 and am2, the operator performs the step, then receives an ASK naming the step and item; p_notice = share of seeded errors found, Wilson 95% CI."
 
+bg_read_per_min:
+  v: {lab_bench: 0.5, bsc: 0.5, hangar: 0.5, ramp: 0.5}
+  src: "ASSUMED: replace with a bench log of non-step label reads per minute from the LoFi camera at a dressed bench (bench lane / B-7)"
+  note: "Rule P4b 3 (cycles/c003/rule-review/P4.md): background label reads per minute of procedure time, one value per SETTING, the same for both tiers; live mode only (assistant/sim/untagged.py background_reads; oracle mode ignores it). Moved from data/live-attribution.yaml#live-bg-read-rate at the P4b 6 switch. 0.5 is the value critique #2's exp2 used (cycles/c003/critique.md line 44, itself ASSUMED). Unit: one read = k_confirm agreeing frame reads of another step's expected label (steps not yet done and omitted included). Sweep 0 / 0.5 / 2 in sim_<tier>.json bg_sweep."
+
 inject_p: {v: 0.3, src: "derived: simulation design choice, not a physical constant (excluded from the model grade)"}
--- a/arglasses/assistant/sim/reads.py
+++ b/arglasses/assistant/sim/reads.py
@@ -76,6 +76,9 @@
     ("ai.channels.text.frames", LIT(5), None),
     *[(f"ai.channels.{c}.{k}", fb, CHANNEL(c)) for c, k, fb in _CH],
     *_policy_reads(),
+    # live step attribution (P4b 6): assistant/sim/live_run.matcher_for reads the design's label matcher; a design
+    # that declares none gets data/live-attribution.yaml#live-attributor-policy.matcher_default (exact)
+    ("ai.policy.label_matcher", LIT("exact"), None),
     # connected tools: tool_ranges() and Perception.tool_kinds
     ("connected_tools[*].kinds", NONE, None),
     ("connected_tools[*].range", NONE, None),
```

## Open questions

1. **Hold per design?** 'never' is far better for HiFi: recall 0.833 vs 0.759 at bg 0.5, and 0.809 vs 0.643 at
   bg 2. It is worse for LoFi: 0.630 vs 0.667. Should the hold be a per-design ai.policy key (Issues left 2)?
2. **Should the score_run lower bound land with the switch?**
   - The LoFi rise in protected at 10 false 'next's per hour (0.565 -> 0.584) comes from the pre-cue overlay
     crediting CUEs fired before the step starts. It does not come from ASK credit: early ASKs are refused (73 ->
     780) and before-commit falls.
   - The same overlay adds 0.024 (LoFi) and 0.044 (HiFi) to live R-AI-8 at bg 0.5.
   - Recommendation: land the lower bound with or before the switch, so noise earns no credit.
3. **Is R2 a real hazard?** WL-4's weigh1 and weigh2 declare each other's labels as lookalikes, and WL-1's
   mm_primer_r declares mm_primer_f's label. A background read of the neighbouring bottle raises an R2 wrong_object
   ALERT (WL-4 FA/h 0.40 -> 2.63 on LoFi). Is that a hazard to alert on, or does R2 need an in-hand cue the glasses
   do not have yet (Issues left 4)?
4. **Should "due" extend to camera value reads?** It would catch a next step's spec applied at the current step, at
   a sim cost of FA/h +0.07 (LoFi) for an error type the sim does not inject (Issues left 7).
5. **eval/test_sources.py::test_url_and_placeholders** fails in the working tree. calc/sources.py belongs to
   another item. It was left alone.
