# Cycle 4 item live-attribution-ii: Live attribution II: attributor-only fixes that recover live catches (resync, camera-value settle rule, well and detail residue, 'due' for camera reads)

Fixer report, 2026-12-05. Worker result, three red-team lenses (sources, engineering, integrity) and the fixer pass.
Backlog B-83. Owned files: `assistant/live/attribute.py`, `assistant/live/match.py` (unchanged), `assistant/live/source.py`,
`assistant/tests/test_live_attribution_ii.py`, `data/live-attribution-ii.yaml`.

## Summary

The worker implemented three of the four rules in `assistant/live/` only. All three are global, for both tiers:
- (a) resync, default "late";
- (b) a display-history settle rule for value reads;
- (c) the plate-map counter and the detail question.

(d), a 'due' rule for camera reads, was not done. All three lenses confirmed every measured claim and passed
acceptance (quality 4 each).

The fixer checked every problem and fixed these in the owned files:
- the "late" resync guard: it skipped neighbour-lookalike pairs, and both WL-1 GAPDH-F and WL-2 S2 cases were
  reproduced;
- a plate-map counter that a single far wrong well desynced for good, fixed with a confirmed-jump rule (the lens's
  literal fix would itself break LoFi's counter, see Rejected review points);
- detail answers with 'what' going to a confirmed step;
- srcs that said "derived:" for assumptions;
- the undocumented stale-display false alarms of rule (b): three documented-limit tests and a private sensitivity
  run that sizes the cost;
- the plate-shift, misread, idle-0 and item-just-used limits: pinned as tests;
- stale docstrings.

The resync choice was re-measured with the final code at 300 runs on seed 7 and on held-out seed 11. "late" keeps
the same ordering on both seeds.

Final result, 300 runs, seed 7, background 0.5 per minute, in a private copy of 1eccb8a plus the cycle-4 switch
patch:
- HiFi wrong_object catches lost against oracle: 307 -> **175** of 1,044. LoFi: 242 -> 206 of 1,021.
- The background sweeps stay monotone on both tiers.
- Background-0 R-AI-4/R-AI-5: LoFi 0.707/0.553 and HiFi 0.867/0.804, against floors of 0.704/0.550 and 0.863/0.801.
- LoFi AM-1 final_torque_wrong live recall: 0.571 -> 0.623.
- LoFi live FA/h: 1.26 -> 1.22.
- Scored, 100 runs, seed 7 (score/claimed): LoFi 60.3/84.8 -> **60.7/85.6**, HiFi 57.9/86.3 -> **58.8/88.0**.

**Main caveat for the integrator.** Rule (b)'s AM-1 gain, and its apparent zero FA/h cost, hold only because the
simulator never re-reads a display that has not been re-set yet (the FA/h fall itself comes from the resync).
- With an ASSUMED 0.5 re-read probability, rule (b) costs +0.10 (LoFi) and +0.15 (HiFi) FA/h against the cycle-3
  repeat rule.
- The acceptance bound "FA/h up by no more than 0.02" is therefore met only vacuously for (b).
- Whether to keep (b) is a planner decision (Open questions 2).

## Files

| File | State | What changed (worker, then fixer) |
|---|---|---|
| `assistant/live/attribute.py` | modified | Worker: resync (never/next/late, provisional entries), display history (settle_s), plate-map counter, detail_question()/expected_well(), what-routing, bad detail settles. Fixer: late-resync guard -> `rule != "R1"`; plate-map far-skip with two-dispense confirmation (WELL_MAX_SKIP, stats well:far_unconfirmed / jump_confirmed / behind); `_detail_step(what)` prefers unconfirmed steps; docstrings (Resync why/limits, Value history limits, Due, Well reads, Detail reads) corrected with final numbers. |
| `assistant/live/source.py` | modified (worker) | AttributedSource.detail_question(), expected_well(); docstring. Fixer: unchanged. |
| `assistant/live/match.py` | unchanged | |
| `assistant/tests/test_live_attribution_ii.py` | new (worker), extended (fixer) | Worker 23 collected tests; fixer adds 8 test functions (11 collected with parametrization; 34 in total): two neighbour-lookalike resync tests, item-just-used documented limit, three stale-display documented limits, idle-0 documented limit, far wrong well, run of missed dispenses, plate-shift/misread documented limits, detail-what preference, data-record checks for work_checks / well_max_skip and ASSUMED srcs. |
| `data/live-attribution-ii.yaml` | new (worker), revised (fixer) | Record live-attributor-ii-policy: settle_s, resync_default, provisional_checks (ASSUMED now), work_checks and well_max_skip (new, ASSUMED); notes rewritten. |
| `cycles/c004/live-attribution-ii.md` | new (fixer) | This report. |

`assistant/tests/test_live_attribution.py` is unedited by this item. Note: other agents' snapshot commits during the
fixer pass (a7de19d, 47f4d23, ...) swept parts of the in-progress owned files into HEAD; `git diff HEAD` on the owned
paths therefore shows only the last docstring and YAML edits. Nothing in the item was committed by the item.

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens (C confirmed, U unverifiable, - not reviewed).
Worker numbers are from `/tmp/claude-0/s/889169790501/scratchpad/after.la2/`; fixer numbers from
`/tmp/claude-0/s/889169790501/scratchpad/la2fixer/after/` (same base: 1eccb8a + the 4-file "Cycle-4 switch patch"
of `cycles/c003/live-step-attribution.md`; the copies differ only in the owned files).

| # | Claim (worker) | Source | S | E | I | Fix / fixer value |
|---|---|---|---|---|---|---|
| 1 | HiFi wrong_object lost vs oracle, bg 0.5, 300 runs seed 7: 307 -> 177 of 1,044 | lost_by_type in base.HyW8 and after.la2 out_live/sim_hifi_live.json | C | C | C | Fixer final: **175** of 1,044 (LoFi 242 -> 206 of 1,021); la2fixer/after/out_live/sim_hifi_live.json |
| 2 | bg sweep R-AI-4 0/0.5/2: LoFi 0.704/0.667/0.602 -> 0.707/0.681/0.614, HiFi 0.863/0.759/0.643 -> 0.866/0.801/0.690; monotone | bg_sweep in sim_<tier>_live.json | C | C | C | Fixer: LoFi 0.707/0.682/0.615, HiFi 0.867/0.802/0.691; monotone.ok True both |
| 3 | bg-0 R-AI-4/5 after LoFi 0.707/0.553, HiFi 0.866/0.804; R-AI-8 LoFi 0.576->0.579, HiFi 0.824->0.826 | bg_sweep point 0 | C | C | C | Fixer: LoFi 0.707/0.553/0.579, HiFi 0.867/0.804/0.827. Margins over the floors are +0.003 (noise-level; seed 11 below) |
| 4 | LoFi AM-1 final_torque_wrong 0.571 -> 0.623; LoFi FA/h 1.26 -> 1.23; HiFi 0.785 -> 0.86 | per_procedure AM-1 modes | C | C | C (true only in the sim) | Fixer: same recall; LoFi FA/h 1.22. Unreported costs added (Rule changes): LoFi seat_torque_wrong 0.744 -> 0.733, seat_skipped 0.58 -> 0.551; HiFi seat_skipped 0.831 -> 0.797, no_cotter 0.827 -> 0.80, final_torque_wrong median latency 36.7 -> 69.3 s. The FA/h figure does not test rule (b) (stale reads not simulated; sensitivity in Checks) |
| 5 | Live summary bg 0.5, 300 runs, before -> after (both tiers) | modes.live.summary | C | C | C | Fixer: LoFi 0.682/0.537/0.577/1.22/3.43, HiFi 0.802/0.732/0.779/0.89/4.38 (R-AI-4/5/8/FA/h/asks/h) |
| 6 | Scored 100 runs seed 7: LoFi 60.3/84.8 -> 60.7/85.7, HiFi 57.9/86.3 -> 58.8/88.0, R-AI-4..8 | out_score/scorecard.md | C | C | C | Fixer rerun: LoFi 60.7/85.6, HiFi 58.8/88.0 (table in Rule changes) |
| 7 | LoFi per-type lost/gained, 300 runs bg 0.5 | lost_by_type | C | C | C | Fixer: wrong_object 209 -> 206; others unchanged |
| 8 | HiFi per-type lost/gained | lost_by_type | C | C | C | Fixer: wrong_object 177 -> 175, wrong_value 67 -> 66. wrong_well gained 7 are gate ASKs caused by counter mismatches, not detections |
| 9 | Resync choice never/next/late at 300 runs; next below HiFi bg-0 floor, late not | la2tools/var300.json | C (source text wrong) | C | C (held-out seeds 11, 13 same order) | Src text fixed: private scratch script, not live_run.py. Re-measured with final code, seed 7 and held-out seed 11 (Checks). Same ordering |
| 10 | Detail answers in the provisional preference: LoFi bg-0 0.721 -> 0.717, HiFi bg-0.5 0.785 -> 0.796 (100 runs) | var100h/f/g.json | C | C | C | provisional_checks src now ASSUMED (noise-level difference) |
| 11 | settle_s = 10 s ASSUMED; 2/10/30 s identical in the sim | var100g.json | C | C | C | Shows the sim cannot measure the window's cost; fixer sensitivity in Checks |
| 12 | due 'always' costs LoFi FA/h 1.03 -> 1.09 (bg 0), 1.28 -> 1.33 (bg 0.5); HiFi unchanged | var100e.json | C (HiFi bg 0 FA/h 0.59 -> 0.60) | C | C | Docstring states HiFi unchanged at 0.5 and 2/min, 0.59 -> 0.60 at bg 0 |
| 13 | Bogus Obs.data['expected'] leaves live alerts and well readings unchanged | test_bogus_expected_in_perception_leaves_live_mode_unchanged | C | C | C | Still passes |
| 14 | Attribution counts: resync_late 157/423, new_setting 610/945, drop_map_done 1,741/4,978 | modes.live.attribution | C | C | C | Fixer: resync_late 170/429, new_setting 610/945, drop_map_done 1,458/4,707 |
| 15 | After-run code is the final code apart from docstrings | AST compare | C | C | C | Superseded: the fixer's after-run code equals the final main-tree file apart from docstrings and one comment (AST compare, Checks) |
| 16 | test_live_attribution.py unedited; 23 new tests pass; full suite green with one deselect | pytest | C | C | C | Fixer full-suite result in Checks |
| 17 | build/lofi test_without_build123d failed in the main tree | first pytest -x run | U | U | U | Not reproduced (passes in all three lenses' runs): transient during concurrent edits. Follow-up dropped |
| 18 | calc.sources: 0 errors, 1 warning (model.yaml inject_p), 749 records | python3 -m calc.sources | C | C | C | Fixer: still 0 errors, same 1 warning (not owned); all 5 item srcs grade 0.0 as ASSUMED with no warnings |
| 19 | YAML notes: at bg 0 late vs never moves R-AI-4/5/8 by at most +0.001, HiFi asks/h 3.88 -> 3.84 | var300.json | C | - | - | Final code: at most +0.002 (HiFi R-AI-4 0.865 -> 0.867), HiFi asks/h 3.88 -> 3.84 (fixvar 300 runs) |
| 20 | settle_s notes: "no published figure ... was found (none searched for)" | YAML notes | U (self-contradictory) | - | - | Rewritten; NorTronic peak-hold behaviour cited as UNVERIFIED (lens's search extract; norbar.com answered 403 to the fixer) |
| 21 | Worker changed only owned files; no sim/engine/calc/eval edits; no replay-tuned values | git diff 804270f | - | - | C | Fixer likewise: no file outside the owned set edited; no replay output used |

## Rule changes

The live attributor is glasses code, and after the P4b switch it is scored. Every rule below is global and the
same for both tiers:
- (a) resync "late", with the fixer's guard fix;
- (b) display history, settle_s 10 s ASSUMED;
- (c) plate-map counter: own counter, WELL_MAX_SKIP 1 ASSUMED, two-dispense confirmation of far jumps;
- (c) detail answers routed by 'what', unconfirmed first;
- a reported-bad detail settles its step.

New constants, all {v, src} in `data/live-attribution-ii.yaml#live-attributor-ii-policy`, all ASSUMED:
settle_s 10, resync_default late, provisional_checks [value, count, wells], work_checks [value, count, detail,
wells], well_max_skip 1.

**Scored, private copy of 1eccb8a plus the cycle-4 switch patch, 100 runs, seed 7.** Commands:
`ARGLASSES_OUT=<private> python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet`.
Values are before -> worker -> fixer final.

| Metric | LoFi | HiFi |
|---|---|---|
| Score | 60.3 -> 60.7 -> **60.7** | 57.9 -> 58.8 -> **58.8** |
| Claimed | 84.8 -> 85.7 -> **85.6** | 86.3 -> 88.0 -> **88.0** |
| R-AI-4 recall | 0.672 -> 0.687 -> **0.687** | 0.742 -> 0.785 -> **0.785** |
| R-AI-5 before commit | 0.537 -> 0.556 -> **0.554** | 0.68 -> 0.724 -> **0.725** |
| R-AI-6 FA/h | 1.31 -> 1.28 -> **1.28** | 1.07 -> 0.98 -> **0.97** |
| R-AI-7 asks/h | 3.53 -> 3.42 -> **3.43** | 4.88 -> 4.42 -> **4.41** |
| R-AI-8 protected | 0.58 -> 0.595 -> **0.593** | 0.741 -> 0.772 -> **0.773** |

Sources: `/tmp/claude-0/s/889169790501/scratchpad/base.HyW8/out_score/scorecard.md`,
`/tmp/claude-0/s/889169790501/scratchpad/after.la2/out_score/scorecard.md`,
`/tmp/claude-0/s/889169790501/scratchpad/la2fixer/after/out_score/scorecard.md`.

The fixer's 100-run LoFi R-AI-5 -0.002 against the worker's comes from the guard fix. The engineering lens measured
the same at 100 runs. At 300 runs the guard fix is neutral to positive: LoFi bg 0.5 R-AI-5 0.536 -> 0.537.

**Live, 300 runs, seed 7, background 0.5 per minute.** Command: `python3 -m assistant.sim.live_run --runs 300
--seed 7` in the private copy. Values are before -> fixer final.

| Metric | LoFi | HiFi |
|---|---|---|
| R-AI-4 | 0.667 -> 0.682 | 0.759 -> 0.802 |
| R-AI-5 | 0.521 -> 0.537 | 0.691 -> 0.732 |
| R-AI-8 | 0.565 -> 0.577 | 0.750 -> 0.779 |
| FA/h | 1.26 -> 1.22 | 0.94 -> 0.89 |
| asks/h | 3.58 -> 3.43 | 4.79 -> 4.38 |
| bg 0 R-AI-4 / R-AI-5 / R-AI-8 | 0.704/0.550/0.576 -> 0.707/0.553/0.579 | 0.863/0.801/0.824 -> 0.867/0.804/0.827 |
| bg 2 R-AI-4 | 0.602 -> 0.615 | 0.643 -> 0.691 |
| bg_include_current R-AI-4 (unscored) | 0.648 -> 0.659 | 0.752 -> 0.776 |
| WL-1 asks/h | 11.47 -> 11.42 | 10.19 -> 10.40 |

With the current step's own label in the background pool (bg_include_current), the gain is about half the headline
on HiFi (+0.024 against +0.043). The headline pool excludes the right item still in view, so its gain is an upper
bound.

**Lost / gained against oracle by error type** (300 runs, bg 0.5; before -> fixer; oracle_caught in brackets):

| Type | LoFi | HiFi |
|---|---|---|
| aseptic | 48/2 -> 48/2 (111) | 19/0 -> 19/0 (112) |
| count | 57/0 -> 28/0 (344) | 21/0 -> 7/0 (328) |
| detail | 96/15 -> 98/13 (550) | 51/8 -> 51/4 (674) |
| omission | 52/1 -> 55/0 (295) | 33/3 -> 35/0 (421) |
| timing | 2/5 -> 2/5 (90) | 0/2 -> 0/2 (84) |
| wrong_object | 242/5 -> 206/5 (1,021) | 307/3 -> 175/3 (1,044) |
| wrong_value | 104/8 -> 102/7 (851) | 80/0 -> 66/0 (952) |
| wrong_well | 1/0 -> 1/0 (61) | 5/1 -> 0/7 (60) |

HiFi wrong_well "gained 7" does not come from seeing the wrong well:
- counter mismatches hold add_template's wells_ok below 0.9 x 96, so the seal gate asks;
- well_alerts is false in both designs.

**AM-1 per error mode, live recall before -> fixer.**
- LoFi:
  - final_torque_wrong 0.571 -> 0.623 (median latency 263 -> 203 s);
  - seat_torque_wrong 0.744 -> 0.733;
  - seat_skipped 0.58 -> 0.551;
  - tool_left 0.796 -> 0.786;
  - wrong_wheel 0.598 -> 0.609.
- HiFi:
  - final_torque_wrong 0.785 -> 0.86 (median latency 36.7 -> 69.3 s);
  - seat_torque_wrong 0.865 -> 0.899;
  - seat_skipped 0.831 -> 0.797;
  - no_cotter 0.827 -> 0.80;
  - wrong_wheel 0.212 -> 0.624.
- Source: modes.live.per_procedure.AM-1 in the before and fixer `sim_<tier>_live.json`.

**Rule (b) caveat.** Rule (b)'s FA cost is not modelled, so the acceptance bound "FA/h up by no more than 0.02" is
met only vacuously for (b). The simulator emits one value reading per value step and none of a display that has not
been re-set. The private sensitivity run in Checks puts a size on it under an ASSUMED re-read rate. The AM-1 gain is
conditional on the simulator's omission of stale reads.

**Attribution counts** (fixer, 300 runs, bg 0.5, LoFi / HiFi):

| Count | LoFi | HiFi |
|---|---|---|
| next:resync_late | 170 | 429 |
| label:resync_ok / resync_wrong | 264 / 76 | 572 / 286 |
| object:emit_wrong_resync | 37 | 143 |
| value:new_setting | 610 | 945 |
| value:emit_wrong_due | 0 | 5 |
| well emits, ok / mismatched | 13,319 / 15,054 | 39,372 / 9,456 |
| well mismatches behind the counter | 3,420 | 3,518 |
| well:far_unconfirmed | 6,380 | 365 |
| well:jump_confirmed | 4,504 | 184 |
| well:drop_map_done | 1,458 | 4,707 |

The worker's counter gave LoFi 11,745 ok / 16,345 mismatched and HiFi 39,123 / 9,434.

## Fixes made

1. **Late-resync guard** (engineering, major). Verified: both cases reproduced in the main tree.
   - WL-1: a false wrong_object ALERT on mm_primer_r.
   - WL-2: no ALERT, and t3's object confirmed wrongly.
   - Fix: the guard `(verdict == "drop" or j == q)` became `rule != "R1"`, plus two tests.
   - At 300 runs, seed 7, the fix is neutral or positive on every point: LoFi bg 0.5 0.681/0.536 -> 0.682/0.537;
     HiFi bg 0 0.866/0.826 -> 0.867/0.827; wrong_object lost LoFi 209 -> 206, HiFi 177 -> 175. Kept.
2. **Plate-map counter far skip** (sources, major). Verified: wells 0, 1, 50, 3, 4, 5, 6 gave expected
   0, 1, 2, 51, 51, 51, 51.
   - Fix: WELL_MAX_SKIP = 1. A dispense more than 1 place ahead moves the counter only if the previous dispense sat
     at most 2 places before it (two in a row agree: a run of missed reads). Otherwise it is place c's dispense
     into a wrong well, and the counter moves to c + 1.
   - Result: 0, 1, 50, 3, 4 gives 0, 1, 2, 3, 4 and expected_well 5.
   - Record well_max_skip is ASSUMED, with stats far_unconfirmed, jump_confirmed and behind. Two tests added.
   - At 300 runs the summaries are identical to the worker's: the `late_oldguard` variant equals the worker's
     "late" row in every summary figure.
3. **Detail 'what' routing** (engineering, minor). `_detail_step(what)` now prefers unconfirmed steps. A test was
   added: at a confirmed WL-2 mix2, the question names mix3, and the answer goes to mix3 (before the fix it went to
   mix2).
4. **work_checks** (engineering, minor). Added to the record as ASSUMED, and the data test checks it.
5. **provisional_checks** (sources, integrity, engineering). The src is now ASSUMED, the tag is ASSUMED, and the
   replacing measurement is named. The src also notes that wells is inert in the current procedures (verified: no
   wells step has an object, value, count or detail check, so a move from one is never provisional).
6. **resync_default src** (sources, integrity). The prefix is now ASSUMED, and the src names the private scratch
   script, not live_run.py, which has no resync option. It gives the final-code numbers for seed 7 and held-out
   seed 11 and says the margins are within noise. The attribute.py "Why late" docstring is corrected the same way.
7. **settle_s notes** (sources). The self-contradiction is removed. The NorTronic peak-hold behaviour is added as
   UNVERIFIED (the lens's search extract; norbar.com answered 403 to the fixer), along with AM-1 back_off's
   20-40 s duration.
8. **Stale-display false alarms of rule (b)** (engineering major, integrity major).
   - Verified: all three cases reproduce. WL-1 422 at mm_mix and 1056 at mm_primer_f each give a false wrong_value;
     AM-1 150 at back_off gives one and moves p to torque_final. settle_s = inf gives none.
   - The docstring and YAML notes are widened (pipette dial, click wrench, peak hold).
   - A parametrized documented-limit test covers all three cases.
   - Private sensitivity run (Checks): +0.10 LoFi and +0.15 HiFi FA/h against settle_s = inf at an ASSUMED 0.5
     re-read rate.
   - This report says the FA bound is met only vacuously for (b).
9. **Plate shift and misread limits** (engineering). Verified: wells 1..95, then 0, gives 1 mismatch and
   wells_ok 94, so the gate does not ask. The limit is documented and pinned in a test, and a sim follow-up was
   added.
10. **Idle 0 at back_off** (engineering). This is the settle half of cycle-3 follow-up 6. Verified: it still raises
    wrong_value for torque_final. Not implemented here: it is pinned as a documented-limit test, with an issue and
    an open question.
11. **Item just used still in view after a genuine 'next'** (engineering). Added to the docstring's "What resync
    cannot tell" and pinned as a documented-limit test. The B-7 follow-up is extended.
12. **Counter side effects** (integrity). The docstring gives the fixer's mismatch counts by cause. This report
    states that HiFi wrong_well "gained 7" are gate ASKs. The runtime follow-up is amended.
13. **bg_include_current sensitivity** (sources, integrity). Added to this report and the YAML notes.
14. **Due docstring** (integrity). Corrected:
    - the only wrong value equal to another step's spec is AM-1's earlier torque_seat 150;
    - with the cycle-4 rules, "tool" fires 5 times in HiFi and 0 in LoFi;
    - it now gives the cycle-4 "always" costs.
15. **Detail docstring** (integrity). It now says the simulator's 'ok' is still computed from the true step, so
    detail_question() does not move the scored numbers.
16. **Unreported costs** (sources). The AM-1 per-mode costs, the HiFi latency and the bg_include_current half-gain
    are listed in Rule changes.
17. **Stale follow-up** (all lenses). The test_lofi_cad follow-up is dropped; that failure was transient.
18. **Seed 7 only** (sources). Held-out seed 11 was run at 300 runs with the final code. The integrity lens's seeds
    11 and 13 on the worker code agree.

## Rejected review points

1. **Sources, plate-map fix as written, rejected in part.** The lens's rule had no two-dispense confirmation, and the
   lens said "the simulator's ±1 errors fall within the skip, so the numbers should not move".
   - That rule leaves the counter lagging for good after any run of two or more missed dispenses: every later
     dispense is a mismatch. The lens overlooked that the simulator misses dispenses too (perception.py, the
     `continue` branch).
   - Measured, 100 runs, seed 7, bg 0.5 (`/tmp/claude-0/s/889169790501/scratchpad/la2fixer/wellrule100.jsonl`):
     the summaries are indeed identical, but the well readings are not.

     | Well readings, ok / mismatched | Lens rule | Final rule |
     |---|---|---|
     | LoFi | 254 / 9,795 | 4,380 / 5,221 |
     | HiFi | 10,728 / 5,460 | 12,769 / 3,058 |

   - That would make the expected_well() cue wrong almost always in LoFi.
   - The final rule gives the lens's own test result.
2. **Engineering, detail test scenario.** The lens's scenario (mix1 confirmed, p at t2) does not show the defect:
   both paths already name mix2. The defect shows at a confirmed mix2, where the question names mix3 and the answer
   was filed under mix2. The fix was applied, and the test uses that scenario.
3. **Integrity, "Most mismatches come from dispenses the camera missed", rejected in part.**
   - In HiFi, 3,518 of 9,456 mismatches are behind the counter: misreads one behind, the second dispense of a
     misread pair, or another wells step's dispenses attributed here.
   - The forward ones include +1 misreads (perception.py's p_wrong branch).
   - The docstring now gives counts by cause instead of "missed".
4. **Integrity, runtime follow-up acceptance "a missed dispense leaves expected_well() at the next unfilled well".**
   The attributor alone cannot achieve this: an unseen dispense produces no reading. The follow-up is amended to
   need a fill-state reading, or to label the cue as "next well by count".
5. **Engineering vs sources on grading** ("data/ derived srcs are not graded" vs "graded 0.0 with warnings"). Moot:
   all five srcs are ASSUMED now. `calc.sources.check` grades each 0.0 with no warning.

## Checks

| Check | Result |
|---|---|
| `python3 -m calc.sources` (main tree) | `0 source errors; 1 warnings; 749 data records`. The warning is `assistant/sim/model.yaml inject_p` (not owned). The item's 5 srcs grade 0.0 (ASSUMED) with no warning (`calc.sources.check(..., warnings=w)`). |
| YAML | `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/live-attribution-ii.yaml`: parses. The notes were re-wrapped with content checked identical. |
| Attribution tests (main tree) | `python3 -m pytest -q assistant/tests/test_live_attribution.py assistant/tests/test_live_attribution_ii.py`: 63 passed before the fixer's new tests. After them, `test_live_attribution_ii.py -k "not bogus"`: 32 passed, 2 deselected (the bogus-expected test runs in the full suite). |
| Full suite (main tree) | `python3 -m pytest -q -p no:cacheprovider` at HEAD a661dad with the working tree: **1408 passed, 1 skipped, 0 failed**, nothing deselected, in 339 s. build/lofi/tests/test_lofi_cad.py::test_without_build123d passes. |
| Code identity | AST compare with docstrings blanked: `la2fixer/after/arglasses/assistant/live/attribute.py` equals the main-tree file (the only later code edit is a comment); source.py is byte-identical. |
| Private live run, 300 runs, seed 7 | `python3 -m assistant.sim.live_run --runs 300 --seed 7` in `/tmp/claude-0/s/889169790501/scratchpad/la2fixer/after/arglasses` (ARGLASSES_OUT=`.../la2fixer/after/out_live`). Numbers are in Rule changes; bg sweeps monotone; hold_sensitivity unchanged in kind. |
| Private scored run, 100 runs, seed 7 | `sim.run` and `eval.score --quiet` in the same copy (out: `.../la2fixer/after/out_score/scorecard.md`): LoFi 60.7/85.6, HiFi 58.8/88.0 (table in Rule changes). |
| Resync variants, final code, 300 runs, seed 7 | `fixvar.py 300 7 late,late_oldguard,next,never` (`.../la2fixer/var300_s7.json`), R-AI-4 at bg 0/0.5/2. LoFi: never 0.706/0.668/0.603, next 0.704/0.680/0.616, late 0.707/0.682/0.615. HiFi: never 0.865/0.762/0.647, next 0.862/0.798/0.692, late 0.867/0.802/0.691. R-AI-5 at bg 0 (never/next/late): LoFi 0.552/0.550/0.553, HiFi 0.804/0.799/0.804. late_oldguard equals the worker's late row. |
| Held-out seed 11, 300 runs | `fixvar.py 300 11 late,next,never 0,0.5` (`.../la2fixer/var300_s11.json`), R-AI-4 at bg 0/0.5. LoFi: never 0.706/0.663, next 0.704/0.677, late 0.707/0.679. HiFi: 0.857/0.755, 0.854/0.793, 0.857/0.794. R-AI-5 at bg 0: LoFi 0.563/0.559/0.564, HiFi 0.794/0.790/0.794. wrong_object lost at 0.5: LoFi 210/172/176 of 942, HiFi 302/170/173 of 1,027. Same ordering as seed 7. |
| Stale-display sensitivity, 100 runs, seed 7, bg 0.5 | `stale.py` monkeypatches `live_run.convert` in-process; no repo file changes (`.../la2fixer/stale_p05.jsonl`, `stale_p0.jsonl`). After each performed value step whose display the camera read, with ASSUMED probability P the display is read again (k frames) 12 s into the next step, still showing that value, if that falls before the next step's own reading of the same kind. Results in the table below. |
| Lens well rule vs final, 100 runs | `wellrule.py 100` (`.../la2fixer/wellrule100.jsonl`); see Rejected review points 1. |
| Main-tree preview, 100 runs, seed 7 | `ARGLASSES_OUT=<private> python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet` in the main tree at HEAD a661dad, with the switch landed, the other items' in-progress files and this item's final files (`.../la2fixer/main_preview/scorecard.md`). LoFi rev1.3 61.1/85.8: R-AI-4 0.721, R-AI-5 0.585, R-AI-6 1.25, R-AI-7 3.74, R-AI-8 0.607. HiFi rev2.1 58.2/89.1: 0.785, 0.725, 0.97, 4.41, 0.738. A preview only: it has no matching "before", and the integrator's rerun replaces it. |
| git status | The item's own edits are only in the owned files. Other paths are modified by concurrent items. |

Stale-display sensitivity results (100 runs, seed 7, bg 0.5):

| P | settle_s | LoFi FA/h | LoFi R-AI-4/5 | HiFi FA/h | HiFi R-AI-4/5 | AM-1 final_torque_wrong LoFi/HiFi |
|---|---|---|---|---|---|---|
| 0 | 10 | 1.28 | 0.687/0.554 | 0.97 | 0.785/0.725 | 0.719/0.767 |
| 0 | inf | 1.28 | 0.686/0.550 | 0.97 | 0.783/0.721 | 0.656/0.700 |
| 0.5 | 10 | 1.49 | 0.680/0.549 | 1.22 | 0.780/0.719 | 0.656/0.667 |
| 0.5 | inf | 1.39 | 0.679/0.545 | 1.07 | 0.780/0.718 | 0.625/0.700 |

So rule (b) costs +0.10 (LoFi) and +0.15 (HiFi) FA/h against the cycle-3 repeat rule at P = 0.5. That cost scales
roughly with P, which suggests a break-even near P of 0.1 (LoFi) and 0.07 (HiFi) against the +0.02 bound; this is
an extrapolation, not a run. At P = 0.5 rule (b) even lowers HiFi AM-1 final_torque_wrong recall (0.700 -> 0.667).

## Issues left

1. **Rule (b) stale-display cost.** Planner decision plus a simulator model.
   - The simulator owner adds re-reads of a display still showing the previous value step's value, per value kind,
     at an ASSUMED rate that B-7 replaces.
   - The live report then gives FA/h with settle_s 10 and with settle_s inf.
   - Acceptance: keep the time-gap inference only if LoFi live FA/h at bg 0.5, 300 runs, rises by no more than
     0.02 against settle_s = inf. Otherwise, restrict the new-setting inference to tool-channel readings, or to
     camera reads after a different number of that kind was seen since j was confirmed, and report AM-1
     final_torque_wrong recall.
2. **Settle half of cycle-3 follow-up 6** (an idle or intermediate display value at a step with no value check).
   - Acceptance: the replay AM-1 nav(4), values(150, 10), nxt(15), values(0, 25) gives no ALERT.
   - test_am1_final_torque_set_to_the_seat_value_alerts still alerts.
   - No live summary falls at 300 runs, seed 7.
   - test_idle_display_at_a_step_without_a_value_check_alerts_documented_limit is updated in the same change.
3. **(d) 'due' for camera reads.**
   - Acceptance: test_camera_value_equal_to_a_later_spec_jumps_documented_limit raises wrong_value after a rule
     review by its owner.
   - Live FA/h at bg 0.5 rises by no more than 0.02 on either tier at 300 runs.
   - The worker measured 'always' at +0.06 LoFi FA/h at bg 0 (100 runs), so a gated rule, for example gated by the
     display history, is needed.
4. **In-hand cue for R2 lookalikes.** Needs an assistant/sim generator change: label Reads say whether the item is
   in hand or only in view.
   - Acceptance: HiFi wrong_object lost at bg 0.5, 300 runs, seed 7, below 175 of 1,044.
   - Background-0 R-AI-4/5 stay at or above LoFi 0.707/0.553 and HiFi 0.867/0.804.
5. **Simulator residue.** untagged.convert still passes the well 'expected' and the detail 'ok' from the true step,
   and its residue note is stale.
   - Acceptance: no 'expected' key in well Reads.
   - Detail answers are computed for the step that AttributedSource.detail_question() names.
   - test_live_attribution_ii.py stays green.
6. **Dispenses after a plate map is used up are dropped** (well:drop_map_done LoFi 1,458, HiFi 4,707 at 300 runs,
   bg 0.5).
   - Route them to the next wells step ahead, moving p.
   - Acceptance: drop_map_done falls, with no background-0 R-AI-4/5 loss on either tier.
7. **Far wrong well and plate-offset error types in the simulator.**
   - Acceptance: live recall reported next to oracle's for each.
   - The pinned plate-shift limit either stays documented or is fixed with a fill-state cue.
8. **Planner ruling on spec (a).** The default is the deferred "late" rule, not the literal "next" rule.
   - Acceptance: the ruling is recorded in the cycle log.
   - If "next" is chosen, DEFAULT_RESYNC is flipped and the background-0 shortfall is logged (HiFi background-0 R-AI-4
     for "next": seed 7 0.862, below the skip floor 0.863 and never's 0.865; seed 11 0.854, below never's 0.857).

## Follow-ups

- **assistant/sim owner** (live_run.py, untagged.py, perception.py):
  - write `resync: attribute.DEFAULT_RESYNC` and `settle_s: attribute.DEFAULT_SETTLE_S` next to hold and due in the
    live report and the scored brief. Acceptance: both keys appear in sim_<tier>_live.json and sim_<tier>.json;
  - the stale re-read model (Issues left 1), the residue fix (Issues left 5) and the new error types (Issues left
    7).
- **B-7 pilot logging.** Log, per session with logged step boundaries:
  - the gap between consecutive reads of one unchanged display value at one step (settle_s);
  - the share of display reads at a step that show the previous step's value (the stale re-read rate);
  - label reads of the previous step's item within 30 s after each 'next' (the late-resync false-positive rate);
  - the longest run of consecutive missed tip-over-well reads (well_max_skip);
  - which reading kinds belong to the step left after a label-driven move (provisional_checks, work_checks).
  - Acceptance: each record in data/live-attribution-ii.yaml#live-attributor-ii-policy gets a MEASURED or URL src.
- **build/lofi owner.** The runtime (build/lofi/runtime/lofi_cue_inputs.py) takes the VLM question and the plate-map
  cue from AttributedSource.detail_question() and expected_well().
  - The cue is labelled "next well by count", because after a missed dispense it still shows the filled well until
    the next seen dispense.
  - Acceptance: a runtime test shows the cue's well equals the attributor's.
- **Per-design ai.policy.resync key**, only if pilot data show the tiers need different settings. Acceptance:
  live_run reads the design's value and reports the 300-run sweeps per setting.

## Open questions

1. **Spec (a).** It literally asks for the eager rule: a 'next' after a label move confirms it. The default is
   "late", with "next" kept as an option.
   - "next" falls below "never" at background 0 on both tiers, on both seeds: seed 7 HiFi 0.862 vs 0.865, seed 11
     0.854 vs 0.857. On seed 7 it is also below the HiFi skip floor (0.862 < 0.863; R-AI-5 0.799 < 0.801).
   - The margins are 0.001-0.003, which is within noise.
   - Does the planner accept "late" as satisfying (a)?
2. **Rule (b).** Should rule (b)'s time-gap inference stay on before the simulator models stale re-reads?
   - At an ASSUMED 0.5 re-read probability it costs +0.10/+0.15 FA/h (LoFi/HiFi) against the cycle-3 repeat rule.
   - Restricting it to tool readings would remove most of the LoFi AM-1 gain, since LoFi reads the wrench display by
     camera. With settle_s = inf, LoFi final_torque_wrong falls 0.719 -> 0.656 at 100 runs; the cycle-3 value at
     300 runs is 0.571. The acceptance bullet would then be reported unmet.
3. **Plate-map counter.** It changes HiFi WL-1 asks/h (10.19 -> 10.40) and the wrong_well "gains" (lost 5 -> 0,
   gained 1 -> 7) only through the wells_ok gate, since well_alerts is false in both designs. Is that acceptable as
   an honest effect of removing the residue?
4. **Measurement base.** All before/after numbers come from 1eccb8a plus the cycle-4 switch patch. The switch has
   since landed in the main tree (47f4d23) with the pre-cue lower bound and other items' constants, so the
   integrator's rerun will give different absolute numbers. The main-tree preview is in Checks.
