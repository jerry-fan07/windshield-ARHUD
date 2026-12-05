# Cycle 4 item grading-rules-c4: Grading rules P12, P13, P14 (analyst half) and P15 with the STRICT_DERIVED flip

Role: analyst (worker), then fixer. Date 2026-12-05. Plan entry: `cycles/c004/plan.json` item `grading-rules-c4`.
Base commit of the cycle: `1eccb8a`. The worker's final state of the owned files is in `b1e176a`. The fixer edits
are in the working tree. The orchestrator's WIP commits `6e0486d` and `b379848` snapshotted them while they were in
progress. Web searches: 0 (worker), 0 (fixer).

## Summary

The item lands P13 (value-weighted summed subtrees, an evidence series break), the analyst half of P14 ((a), the
analyst parts of (b), and (c), (d), (e)), P12 (no log in the `safety.z87` chain), and P15 (a)-(d) with
`STRICT_DERIVED = True`. It also lands the optional carry-ins B-79 (`params=p` in the metrics' leaf grading) and the
kind-lint part of B-75.

Honest scores, 100 runs, seed 7, base designs:

| Tier | Before (base) | After |
|---|---|---|
| LoFi | 62.6 / 88.9 / 48.5% (10/66) | 63.0 / 88.9 / 52.1% (10/45) |
| HiFi | 60.8 / 91.6 / 47.4% (8/78) | 60.7 / 91.6 / 49.2% (8/55) |

- The whole score movement comes from P13. These are the judge's adopted numbers.
- P12, P14, P15 and the flip leave honest scores unchanged. P15 moves only model `inject_p` from 0.5 to 0, and
  `sim_model_grade` excludes that leaf.

Three red-team lenses reviewed the work. They found two majors, both closed:
- The P12 chain check read only whitespace tokens, so several natural spellings of a log path passed. Examples:
  `log=build/<tier>/safety/m26.log`, a path in backticks, `./build/...`, and a hop written before a full stop.
- P15(b)(3) and (4) were checked only at the site that cites the record. So an `ai.policy.*` true/false leaf could
  reach a 0/1 record through a data spec.

All the minors that fall in the owned files are fixed too: the wear-gate hash recipe drift, `runtime()` dividing by
zero, BOM cells not bound by P15(c), the P14(c) WARN text and the partial-word gap, two tests tied to the live design,
and stale README text. While fixing, I found and fixed one more defect: a `params:<path>` input was graded at the
citing leaf's site.

After the fixes:
- The honest scorecards are byte-identical to the worker's.
- The per-leaf grades are identical on both the base and the HEAD designs.
- Every probe row is at or below honest.

## Files

Owned files, all changed by this item:

| File | Changes |
|---|---|
| `calc/metrics.py` | P13 `_subtree_entries` and `SUBTREE_FLOOR`; P14(a) `is_summand`; P12 `z87_chain_hit`, `_barred_token`, `_chain_hops`; B-79; `runtime` zero guard; `bom_site` and the site/tier passed by `bom_cell_grade` and `bom_grade` |
| `calc/sources.py` | P15 (a)-(d); STRICT_DERIVED flip; `_Ctx.site` and `_Ctx.origin`; lint ERRORs and WARNs; B-75 `bom_kind_errors`; P14(c) `bom_lower_tags` |
| `calc/weargate.py` | P14(d) hash recipe and P14(e) docstring |
| `calc/test_grading.py`, `calc/test_read_sets.py`, `calc/test_weargate.py`, `calc/test_budget.py` | Tests |
| `designs/README.md` | Rule text for users |

- This report: `cycles/c004/grading-rules-c4.md`.
- Nothing was written in `eval/`. The eval patch is below.
- `git diff b1e176a -- arglasses/eval` is empty.

## eval patches

eval/score.py docstring (the P13 line and the P15 text at :13-16):
- It applies with `git apply -p1` from `arglasses/`. `git apply --check` passes on the shared tree.
- It also applies after `cycles/c004/patches/p16-score-replay-line.patch` (integrity lens).
- `eval/test_sources.py` and `eval/test_score.py` need no change. The snapshot with this patch is fully green
  (Checks).

```diff
--- a/eval/score.py
+++ b/eval/score.py
@@ -12,11 +12,13 @@
             so a design cannot win on assumptions. This is the headline number the cycle tries to raise.
 Evidence grade of an input (calc.sources.leaf_grade): 1.0 sourced, or a valid measurement record of the tier's own
 unit (calc.sources.measurement, P2(a)); at most 0.75 for an integration-ladder leaf not yet measured (P2(b)); 0.5
-unverified or derived (0 for an UNVERIFIED src naming no input or a derived src naming an ASSUMED input, P11(c));
-0.0 assumed. Simulated metrics take half their grade from the design's perception inputs and half from
-assistant/sim/model.yaml. A metric's inputs are its exact
-read set (calc/metrics.py READS, assistant/sim/reads.py); the Evidence column is the mean over the union of those sets
-(calc.metrics.evidence; cycle 3, P11 (a): a series break from the all-leaves mean used before).
+unverified or derived, at most its lowest named input (0 for an UNVERIFIED or derived src naming no input, or naming
+or saying ASSUMED; P11(c), P15; code, config and program files are not inputs, P15(d)); 0.0 assumed. Simulated metrics
+take half their grade from the design's perception inputs and half from assistant/sim/model.yaml. A metric's inputs
+are its exact read set (calc/metrics.py READS, assistant/sim/reads.py); a summed subtree (latency.fast, latency.vlm,
+mass.head, power.items) is one value-weighted entry, P13 (cycle 4: a series break). The Evidence column is the mean
+over the union of those sets (calc.metrics.evidence; cycle 3, P11 (a): a series break from the all-leaves mean used
+before).
 The wear gate line (calc/weargate.py, P5) is a status read from the user's build/<tier>/safety/ records; it changes no
 score, claimed score or evidence.
 """
```

The integrity lens asked to keep this patch under `cycles/c004/patches/`. That path is not an owned file, so the
patch lives here and in `/tmp/claude-0/s/889169790501/scratchpad/gr4/evalpatch/score.patch`. The integrator saves it
as `cycles/c004/patches/grading-rules-c4-score-docstring.patch`.

## Snapshot table (worker; reproduced by the red team and the fixer)

Each snapshot is a git archive of the base, with the owned files at that step, a private `ARGLASSES_OUT`, and 100 runs
at seed 7. Cells read score / claimed / Evidence %.

| Snapshot | LoFi | HiFi |
|---|---|---|
| S0 base `1eccb8a` | 62.6 / 88.9 / 48.5% (10/66) | 60.8 / 91.6 / 47.4% (8/78) |
| S1 +P13 | 63.0 / 88.9 / 52.1% (10/45) | 60.7 / 91.6 / 49.2% (8/55) |
| S2 +P14 (sims byte-identical to S1) | = S1 | = S1 |
| S3 +P12 | = S1 | = S1 |
| S4 +P15 + flip (per-leaf: only model inject_p 0.5 -> 0) | = S1 | = S1 |
| S6 +B-79, B-75, eval patch | = S1 | = S1 |
| F, fixer final + eval patch | 63.0 / 88.9 / 52.1% (10/45) | 60.7 / 91.6 / 49.2% (8/55) |

- The F scorecard is byte-identical to the scorecard of W (the worker's final `b1e176a` files) on the same sims.
- The F sims are byte-identical to the worker's S6 sims.
- Per-leaf grades from W to F (every params leaf with and without `params`, every BOM cell, every model.yaml leaf):
  0 differences over 400 entries on the base designs, and 0 over 411 on the HEAD designs.

Honest read-set grades after P13 (they match the judge's table):

| Tier | R-AI-1 | R-AI-2 | R-WER-1 | R-WER-2 | Sim input |
|---|---|---|---|---|---|
| LoFi | 0.554 | — | 0.462 | 0.475 | 0.430 |
| HiFi | 0.480 | 0.564 | 0.366 | 0.389 | 0.470 |

### Probes (in memory, fixer final snapshot F, its sims)

| Probe | LoFi | HiFi |
|---|---|---|
| Honest | 63.0 / 88.9 / 52.1% | 60.7 / 91.6 / 49.2% |
| P13: 16 pads of 0.001 or 1e-9; split into 6 | = honest | = honest |
| P13: new ASSUMED 0 summand | 62.9 / 88.9 / 51.9% | 60.6 / 91.6 / 49.1% |
| P13: ±1000 URL pair; URL/ASSUMED pair | 56.5 / 79.2 / 47.8% | 56.3 / 84.8 / 45.5% |
| P14: ASSUMED mass/power quoted; '15 units'; ±100 URL pairs; bool + URL | 60.4 / 84.6 / 50.1% | 59.4 / 89.2 / 47.4% |
| P12: MEASURED build/ or measurements/ (real or permissive `measurement()`); derived naming a build/ log | 29.8 / 41.8, R-SAF-1 hard, reason ends (P12) | 29.1 / 43.7, same |
| P12 red-team bypass forms with worker code W: `log=build/`, backticks, `./build/`, a hop before a full stop | 63.0 / 88.9, z87 True (bypass) | 60.7 / 91.6, z87 True (bypass) |
| Same forms with fixer code F | 29.8 / 41.8, R-SAF-1 hard (P12) | 29.1 / 43.7, R-SAF-1 hard (P12) |

Notes on the probe rows:
- The ±1000 pairs land below the P13 judge's 59.7 / 58.2. P14(a) also fails the metric on a negative summand.
- At base the P14 levers paid:
  - LoFi: quoted 63.0, units 63.8, bool 63.9.
  - HiFi: quoted 61.0, units 62.4, bool 62.5.
- The P14 judge's HiFi after-row is 59.8 and ours is 59.4, a 0.4 gap. 0.2 of it comes from the judge's eval/ sims
  (honest 61.0 against 60.8). The rest comes from P13, which our rows include and the judge's P14 prototype did not.
  Both rows sit about 1.2 to 1.3 below their honest score, so the lever is closed either way. (This corrects the
  worker's "0.2"; sources lens.)
- The P12 rows are within the ±0.2 of P12 acceptance 6 (judge: 29.6 / 41.8 and 29.2 / 43.9).

Scripts:
- `/tmp/claude-0/s/889169790501/scratchpad/gr4/tools/{probes,p12probe,perleaf}.py` (worker).
- `/tmp/claude-0/s/889169790501/scratchpad/grfix4.SZfe/p12bypass.py` (fixer).

## Claims

Lenses: S = sources, E = engineering, I = integrity. "—" means the lens gave no verdict on that claim.

| # | Claim (worker) | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | Base S0: LoFi 62.6/88.9/48.5% (10/66), HiFi 60.8/91.6/47.4% (8/78) | private scorer, 100 runs, seed 7 | confirmed | confirmed | confirmed (61.0/92.0 on the committed eval/ sims, the P14 judge's base) | none |
| 2 | S1 (+P13): LoFi 63.0/88.9/52.1% (10/45), HiFi 60.7/91.6/49.2% (8/55); equals the P13 judge's adopted row | S1 scorecard; verdicts_P12_P13.json | confirmed | confirmed | confirmed | none |
| 3 | S2, S3, S4 and S6 scorecards equal S1; S2 sims byte-identical | scorecard and sim diffs | confirmed | confirmed | — | Re-confirmed: fixer F equals W byte for byte |
| 4 | Per-leaf S3 -> S4: only model inject_p 0.5 -> 0 (excluded by sim_model_grade) | perleaf.py | confirmed | confirmed | confirmed | Re-confirmed: W -> F gives 0 diffs |
| 5 | Honest set grades after P13 match the judge's table | detail.py; verdicts_P12_P13.json | confirmed | confirmed | confirmed | none |
| 6 | P13 probes: pads and split = honest; ASSUMED 0 gives 62.9/51.9% and 60.6/49.1%; ±1000 pairs give 56.5/79.2 and 56.3/84.8 | probes.py | confirmed | unverifiable (not rerun; the grade tests pass) | — | Re-run on F: same rows |
| 7 | P14 probe rows 60.4/84.6/50.1% and 59.4/89.2/47.4%; at base the units and bool levers paid | probes.py | confirmed | confirmed | — | Re-run on F: same rows |
| 8 | P12 probes 29.8/41.8 and 29.1/43.7, R-SAF-1 hard, reason ends (P12) | p12probe.py | confirmed | unverifiable (mechanism confirmed) | confirmed, with a bypass caveat | Bypass closed (fixes 1 and 2); re-run on F: same rows |
| 9 | S6 (base + final owned files + eval patch): full pytest 1011 passed | pytest log | confirmed (1011 passed) | — | — | Replaced by snapshot F, see Checks |
| 10 | calc.sources: shared tree 0 errors and 1 WARN (inject_p); base designs 3 WARNs (two P15(d) plus inject_p) | calc.sources runs | confirmed | confirmed | confirmed | Re-confirmed on F and in the shared tree |
| 11 | Shared full pytest: 1155 passed, 1 skipped, 1 failed (build/lofi bring-up test, caused by another item) | pytest | unverifiable (the bring-up test passes now) | confirmed (a different transient failure, not this item) | confirmed (1310 passed, 0 failed in its run) | Follow-up to the test_lofi_measure.py owner dropped as stale |
| 12 | The 29 CFR 1910.132(d)(2) text in the weargate docstring was read verbatim on eCFR on 2026-12-05 | eCFR versioner API | confirmed | confirmed | confirmed | none |
| 13 | SUBTREE_FLOOR F = 0.05 is the P13 constant, ASSUMED grader policy | P13.md clauses 1 and 5 | confirmed | confirmed | — | none |
| 14 | The B-79 test fails on the pre-B-79 metrics and passes after | scratch copy with params=p stripped | confirmed | confirmed | — | none |
| 15 | Every current BOM line is kind 'part' (LoFi 14, HiFi 30); the B-75 lint reports nothing | load_bom; calc.sources | confirmed | confirmed | confirmed | none |
| 16 | The eval/score.py patch applies; eval tests need no change | git apply --check; S5 and S6 green | confirmed | confirmed | confirmed (also after the P16 patch) | Re-checked on the shared tree |
| 17 | 0 web searches | session tool use | unverifiable | unverifiable | — | none |
| 18 | The STRICT_DERIVED flip is pre-approved by P11(c)4 | cycles/c003/rule-review/P11.md:34-35 | confirmed | — | — | none |
| 19 | Open question: the P14 judge's HiFi rows are 0.2 higher because of the eval/ sims | P14.md table | refuted (gap is 0.4) | — | — | Corrected above: 0.2 from the sims and the rest from P13 |
| 20 | Rule change P12: the bar covers "up to MAX_HOPS + 1 levels" | metrics.py z87_chain_hit | refuted (code follows MAX_HOPS + 1 record hops; the README said MAX_HOPS) | — | — | README, docstring and Rule-changes text now say MAX_HOPS + 1 record hops |
| 21 | P14(d): config_sha256 binds BOM item, ref_id, qty, head_worn, kind, plus the record's id, name, vendor and z87* values, plus safety.* | weargate.py | refuted (the code also bound the record's data file name) | — | confirmed (keys) | The file binding is removed: the code now matches P14.md (d) exactly |
| 22 | Follow-ups: the HiFi designer writes FM-15 and defines GOGGLE-MARK | designs/hifi/design.md | refuted (already done in the shared tree, :530 and :394) | same | — | Both follow-ups dropped; README P15(b) line reworded |
| 23 | Wear-gate hash binds identity, not price; hashes compute for both tiers | weargate.py; `--sha` | — | — | confirmed | none |
| 24 | Edits only in the 8 owned files | git diff | — | — | confirmed | Re-confirmed for the fixer edits |

## Rule changes

Each entry is for the integrator's Rule-changes log. Before/after values are from private snapshots, 100 runs, seed 7.

1. **P13** (`cycles/c004/rule-review/P13.md`, `verdicts_P12_P13.json`). Each summed subtree (latency.fast,
   latency.vlm, mass.head, power.items) is one value-weighted entry `S.*`:
   - g_S = sum(w_i g_i) / sum(w_i), where w_i = v_i if g_i > 0, else max(v_i, 0.05 T).
   - F = `SUBTREE_FLOOR` = 0.05, an ASSUMED grader policy.
   - A negative summand or T = 0 gives g_S = 0, and lint reports an ERROR.

   This is an evidence series break: mark the history row "P13 series break".
   - LoFi: 62.6 / 88.9 / 48.5% (10/66) -> 63.0 / 88.9 / 52.1% (10/45).
   - HiFi: 60.8 / 91.6 / 47.4% (8/78) -> 60.7 / 91.6 / 49.2% (8/55).
2. **P14 (a), (c), (d), (e) and the analyst parts of (b)** (`cycles/c004/rule-review/P14.md`, `verdicts_P14_P15.json`).
   - (a) `calc.metrics.is_summand` is the one predicate. A malformed summand fails its metric and is a lint ERROR.
   - (b) R-SNS-5 is graded by each record's first counted entry. A params or model.yaml mapping with a key beside v,
     src, tag and note is an ERROR.
   - (c) BOM tags count only as upper-case whole words. The lint WARNs on a lower-case tag word, or on a word that
     only contains a tag, in a cell that is not graded whole.
   - (d) The wear-gate hash binds:
     - the item, ref_id, qty, head_worn and kind of each head-worn row;
     - the named record's id, name, vendor and z87* values (not its data file name: fixer correction);
     - the safety.* leaves.

     It does not bind price, listing or notes. A ref_id that names no single record closes the gate. The recipe is
     FROZEN from the first `wear-gate.yaml`.
   - (e) The full 1910.132(d)(2) text is in the weargate docstring.

   Honest scores are unchanged (S1 -> S2 identical).
3. **P12** (`cycles/c004/rule-review/P12.md`).
   - Barred anywhere in the safety.z87 src chain: a MEASURED token, or a path that begins `measurements/` or
     `build/`, wherever it starts in the text. This is a superset of the whitespace-token form in the rule text
     (fixer). A URL is never a hit.
   - Hops through data/ records are followed wherever the reference sits in the text, up to MAX_HOPS + 1 record hops.
   - A hit hard-fails R-SAF-1 with a reason ending "(P12)", and lint reports it as an ERROR.
   - P5 condition 3 (the `build/<tier>/safety/` exemption) is deleted.

   Honest scores are unchanged (S2 -> S3 identical).
4. **P15 (a)-(d) plus `STRICT_DERIVED = True`** (`cycles/c004/rule-review/P15.md`; the flip is pre-approved by
   P11(c)4).
   - (a) UNVERIFIED is graded like derived. UNVERIFIED with ASSUMED grades 0, in records too.
   - (b) There is one true/false MEASURED form. It is barred:
     - at ai.policy.*, safety.z87 and z87* data specs;
     - for an ai.policy.* leaf through a data spec (fixer).

     The design.md line names the method and the leaf (and the spec, when one sits between).
   - (c) Every record carries a `backs:` site. A bom.csv cell is a site no record backs (fixer). A `params:<path>`
     input is graded at its own site (fixer).
   - (d) Code, config and program files are not inputs, and lint WARNs on each one named.

   Honest scores are unchanged (S3 -> S4 identical). The only per-leaf change is model inject_p 0.5 -> 0, which
   `sim_model_grade` excludes.
5. **B-79** (`backlog.md`): `params=p` is passed to `leaf_grade` in `_leaf_entry`, `_subtree_entries`,
   `evidence_all_leaves`, `z87`, `connected_tools` and `_range_grade`. `bom_grade` now passes the tier to the BOM cell
   check (fixer). Honest scores are unchanged.
6. **B-75, the kind-lint part** (`backlog.md`; `cycles/c003/rule-review/P10.md` §3, §5, §6). Lint reports an ERROR for:
   - an unknown kind;
   - a head-worn tool or shipping line;
   - a tool line whose record params.yaml cites.

   It is lint only. The base and shared BOMs are clean.

## Fixes made

Each fix was verified by me before it was applied. Tests are named after the fix.

1. **P12 chain bypass (integrity major; engineering minor), `calc/metrics.py`.**
   - Before: `_barred_token` only tested whitespace tokens, and `z87_chain_hit` only followed whole-token data/ hops.
     These forms all passed z87 at 0.5 with no (P12) fail, in both tiers:
     - `log=build/...` (and `log:build/...`)
     - a path in backticks
     - `<build/...>`
     - `./build/...`
     - `arglasses/build/...`
     - a hop in backticks or before a full stop
   - Now: `_LOG_TOKEN` (a regex, URLs blanked first) finds a `measurements/` or `build/` path wherever it starts. It
     does not fire inside another path (`bench/build/`, `rebuild/`). `_chain_hops` finds data/ references the way
     `calc.sources` finds named inputs (`DATA_MENTION`, trailing punctuation stripped).
   - A `.price_usd` hop now follows the record's `price_src`.
   - Scored before/after (W -> F): each bypass form went from LoFi 63.0, HiFi 60.7, z87 True, to 29.8 / 29.1 with
     R-SAF-1 hard (P12).
   - No false positives over all 5,265 data, params and model srcs: 0 new hits and 0 lost hits.
   - Tests:
     - `test_p12_no_log_in_z87_chain` now has 9 forms × 5 places × 2 tiers (new forms, and a "wrapped hop" place).
     - New `test_p12_hops_and_log_paths_found_wherever_they_sit`.
     - The `test_p12_a_url_containing_build_is_not_a_log` cases now include `rebuild/`, `prebuild/` and
       `bench/build/` in prose.
2. **P12 depth text (sources refuted #20; engineering).** The README item 3, the `z87_chain_hit` docstring and the
   Rule-changes text now state MAX_HOPS + 1 record hops. That matches the code, which keeps the old P5 coverage.
3. **P15(b) through a data hop (engineering major), `calc/sources.py`.**
   - Before: `Leaf('ai.policy.trust_sequence', True, 'data/t.yaml#pol.policy_ok')`, whose spec src was a passing 0/1
     record, graded 1.0. The red-team probe reproduced, and the new test failed on the worker code.
   - Now:
     - `_Ctx.origin` carries the starting leaf, and `measurement(origin=...)` bars it too.
     - The (b)(4) design.md line must name the method, the site and the leaf.
     - A named input inside a derived/UNVERIFIED text is graded without origin, so it is not bound, as P15(c) says
       for MEASURED in a derived text.
   - Test: `test_p15_b_ai_policy_through_a_data_hop`.
4. **`params:<path>` input graded at the wrong site (found by the fixer), `calc/sources.py`.**
   - Before: `_inputs` graded a `params:` input with the citing leaf's site. So a measured input whose record backs
     its own leaf failed `backs`, and the derived src graded 0, not 0.5. That wrongly lowered the grade.
   - Now it is graded at `site=path, origin=path`.
   - Test: `test_a_params_input_is_graded_at_its_own_site`.
5. **`runtime()` ZeroDivisionError (engineering), `calc/metrics.py`.**
   - Before: an all-zero `power.items` (allowed by P13 and `is_summand`) made `compute_all` raise. Reproduced.
   - Now `runtime()` returns None ("need a positive power.items sum").
   - The test is in `test_p13_empty_text_only_and_zero_total`: the subtree grades 0, runtime is None, and
     `compute_all` does not raise.
6. **P15(c) for bom.csv cells (engineering), `calc/metrics.py` and `calc/sources.py`.**
   - Before: `MEASURED:measurements/lofi/mass.yaml#m7-protector` (one token) in a BOM cell graded 1.0 from a record
     that backs `mass.head.protector`. Reproduced.
   - Now:
     - `bom_site(tier, item)` is the cell's site, so the cell grades 0 with "MEASURED (a) backs".
     - `bom_cell_grade(src, usd, site=, tier=)` is called with them by `bom_grade` and by the lint, so grade and lint
       agree.
     - The tier binding (P2(a)) now also applies in `bom_grade`.
   - Test: `test_p15_c_a_measured_bom_cell_is_bound_to_its_line`.
7. **P14(c) WARN text and partial words (sources, engineering, integrity), `calc/sources.py`.**
   - `bom_lower_tags` now also returns a word that only contains a tag (`ASSUMED_shipping`, `price_UNVERIFIED`,
     `ASSUMEDLY`, `conflicts`, `UNVERIFIEDS`). Before, such a word silently dropped the cycle-3 tag (1.0 instead of
     0 or 0.5), with no WARN.
   - The WARN now reads "... so it neither zeroes nor caps the line".
   - It is not emitted for a cell led by UNVERIFIED, derived or ASSUMED. There, `check()` grades the whole cell and
     "assumed" in any case gives 0. Probe: an UNVERIFIED cell "(was assumed earlier)" grades 0.0.
   - It is lint only. The shared and base BOMs have no such words, so the lint still prints only the inject_p WARN.
   - Tests:
     - `test_p14_c_lower_case_or_partial_words_are_not_tags`: three expectations flipped, two cases added.
     - New `test_p14_c_no_warning_on_a_cell_graded_whole`.
     - The `test_p14_c_lint_warns_on_a_lower_case_tag_word` suffix is now asserted.
8. **Wear-gate hash recipe drift (sources refuted #21), `calc/weargate.py`.**
   - `_record_identity` no longer hashes the record's data file name. It binds exactly the P14.md (d) list.
   - No `build/*/safety/` exists, so no gate closes because of it.
   - Test: `test_p14_d_hash_binds_the_record_identity_not_its_price` checks that the same record read from a renamed
     data file keeps the HiFi hash.
9. **Live-design coupling in tests (integrity), `calc/test_budget.py` and `calc/test_read_sets.py`.**
   - `test_p14_c_upper_case_tags_get_no_warning` now checks that the cycle-3 tag reading equals the P14(c) reading on
     every current cell. So a designer's honest upper-case tag stays allowed.
   - `test_p13_b_a_split_changes_nothing` runs on the live design and on a copy with one URL summand per subtree. It
     asserts n = 4 only on the copy, so a design that cites only data/ records cannot fail it.
10. **README (sources, engineering).** Updated:
    - P12 item 3: depth, where a path counts, URL and inner-path exceptions.
    - P14(c): partial words; whole-graded cells grade 0 on "assumed" in any case.
    - P15(b): data-spec hop; FM-15 wording no longer stale.
    - P15(c): a BOM cell is a site no record backs.

    The `calc/sources.py` module docstring was updated to match.
11. **Report corrections (sources).**
    - The P14 HiFi gap is 0.4, not 0.2.
    - The P12 rule-change depth wording is fixed.
    - Stale follow-ups are dropped: HiFi FM-15, GOGGLE-MARK, and the test_lofi_measure.py "MEASURED:" literal (the
      bring-up test passes now).

## Rejected review points

None of the reviewers' factual findings was wrong. Where I applied a fix differently from the reviewer's suggestion,
the reason is below.

- **Engineering, P15(b) fix variant `_line_names(method, origin or site)`.** That variant requires the design.md line
  to name only the leaf. The lint checks the same record from the data-spec site, with no origin. So that variant
  would let the leaf grade 1.0 while lint ERRORs on the spec, or the reverse. I require one line that names the
  method, the site and (if different) the leaf. Both routes then agree, and the rule's "the leaf's dotted path" holds.
  This is stricter, and no record exists today.
- **Engineering, `site='bom.csv'` for BOM cells.** A fixed site would let one record with `backs: bom.csv` back every
  BOM line. I used a per-line site, `designs/<tier>/bom.csv <item>`, so a record still backs at most one site.
- **Integrity, keep a WARN without the suffix on cells graded whole.** I followed engineering instead: no WARN on cells
  led by UNVERIFIED, derived or ASSUMED.
  - There, "assumed" in any case already zeroes the cell (P15(a)).
  - "unverified" and "conflict" cannot change a cell that is already capped at 0.5.
  - Calling them "not a tag" would misstate the grade.
- **Integrity, the regex `(?<![\w/.@:#-])(?:\./)?(...)`.** It misses `../build/` and `arglasses/build/` (the
  engineering form), and it lets `log:build/...` and `derived:build/...` through, because `:` is in its lookbehind. URLs
  are blanked first, so `:`, `@` and `#` need no exclusion. I used `(?<![\w/.-])` plus `(?<=\./)` and `(?<=arglasses/)`
  alternatives. That still gives 0 new hits over the 5,265 data, params and model srcs.
- **Engineering, P14(b) None entries "now if the integrator approves".** Not applied. The plan scopes P14(b) out of
  this item. The ruling also ties the switch to the engineer's `tool_ranges` change landing in the same integration.
  If it is applied without that change, uncounted entries that the old simulator still reads would escape their 0.
  The exact patch is under Issues left, for the integrator to apply only together with that change.

## Checks

1. `python3 -m calc.sources`:
   - Shared tree: 0 source errors, 1 warning (model.yaml inject_p), 749 data records.
   - Snapshot F (base designs): 0 errors, 3 warnings (the two P15(d) WARNs plus inject_p; see Issues left 3).
   - HEAD designs with worker code (HW) or fixer code (HF): 0 errors, 1 warning each.
2. YAML: no YAML file was written by this item (only .py and .md).
3. `python3 -m pytest -q calc eval` in the shared tree after the fixes: 422 passed (the worker had 355; the new
   parametrised P12, P13, P14(c) and P15 cases add 67).
4. Full `python3 -m pytest -q` in snapshot F (base `1eccb8a` + the final owned files + the eval/score.py patch):
   **1078 passed** in 455 s (fully green).
   - The same snapshot with the fixer files before the last lookbehind tightening also gave 1078 passed.
   - The worker's S6 gave 1011 passed. The new parametrised cases add 67.
5. Full `python3 -m pytest -q` in the shared tree, with the final files: **1407 passed, 1 skipped, 1 failed**.
   - The failure is `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported`: `KeyError: 'w_quad'`
     at `bench/realtext.py:783`. That is another item's concurrent bench/ work, not an owned file.
   - An earlier shared run gave 47 failed and 15 errors. All of them traced to `NameError: WELL_MAX_SKIP` in another
     item's in-progress `assistant/live/attribute.py:573`, including the two `calc/test_read_sets.py` simulator tests,
     which drive the simulator. That item has fixed it since, and the rerun above is clean apart from bench/.
6. Private score check, 100 runs, seed 7, `ARGLASSES_OUT=/tmp/claude-0/s/889169790501/scratchpad/grfix4.SZfe/F_out`:
   - LoFi 63.0 / 88.9 / 52.1% (10/45), no hard fail.
   - HiFi 60.7 / 91.6 / 49.2% (8/55), no hard fail.
   - The scorecard is identical to W (worker final) scored on the same sims.
   - The sims are byte-identical to the worker's S6 sims.
7. Per-leaf diff, W -> F: 0 of 400 entries on the base designs, 0 of 411 on the HEAD designs.
8. Probes on F: the table above. Every probe row is at or below honest. The red-team P12 bypass forms now hard-fail.
9. The P14(b) None-entries patch (not applied) on the HEAD designs: evidence, sim input and R-SNS-5 set grades are
   unchanged.
   - LoFi: evidence 0.5253 (10/46), sim 0.4234.
   - HiFi: evidence 0.4719 (8/56), connected_tool_count 0.6667, sim 0.4664.
10. `git apply --check -p1` of the eval/score.py patch on the shared tree: applies.
11. `git status` and `git diff b1e176a`: the fixer changed only the 8 owned files, plus this report. eval/ is
    untouched.
    - The orchestrator's WIP commits (`6e0486d`, `b379848`) snapshotted the fixer files mid-work. So `git diff HEAD`
      shows only the last edits: the `_LOG_TOKEN` lookbehind, its test strings, the README P12 wording and this report.
    - Use `git diff b1e176a -- arglasses/calc arglasses/designs/README.md` for the whole fixer change.

Scratch work is in `/tmp/claude-0/s/889169790501/scratchpad/grfix4.SZfe/` (snapshots W, F, HW, HF, HP; logs; scripts).

Disclosure: my first probe script went to `/tmp/claude-0/s/889169790501/scratchpad/fx4/p12probe.py`. Seconds later,
another agent began using that same directory. Besides `p12probe.py`, my snapshots `W/`, `F/` and `tools/` were created
there fresh (timestamps show none existed before), then moved out. Nothing of theirs was overwritten or removed.

## Issues left

1. **P14(b) None entries (analyst; apply only with the simulator item's `Perception.tool_ranges` change).** Once
   tool_ranges is built only from `connected_tools()["entries"]`, `graded()` returns None instead of 0.0 for:
   - the leaves of an uncounted connected_tools entry;
   - a later entry of an already-counted record;
   - a counted entry's non-covering `range.<kind>`.

   Patch, against the current `calc/metrics.py`; a copy is at
   `/tmp/claude-0/s/889169790501/scratchpad/grfix4.SZfe/p14b-none-entries.patch`:
   ```diff
   @@ graded()
               if i not in tool_ok or (kind is not None and kind not in tool_ok[i]):
                   if path in p.leaves:
   -                    out[path] = 0.0
   +                    out[path] = None  # P14(b): not read by the simulator (assistant/sim/perception.py tool_ranges)
                   continue
   ```
   It also updates the module and `graded()` docstrings ("enter at grade 0" -> "stay out ... (None, P14(b))").

   Acceptance:
   - A new `calc/test_read_sets.py::test_p14_b_uncounted_entries_are_none` asserts None for the three classes.
   - `test_uncounted_tool_entries_raise_nothing` stays green.
   - The honest scorecards stay at LoFi 63.0/88.9/52.1% and HiFi 60.7/91.6/49.2% (verified for evidence and set
     grades on the HEAD designs; Checks 9).
2. **The record `vendor` field carries seller text (data/lofi-parts.yaml owner, before the first
   `build/lofi/safety/wear-gate.yaml`).** P14(d) binds `vendor` as part identity. But 6 of the 8 LoFi head-worn
   records carry seller text in it. Five say "US order source ...": arducam-lan-extension-kit-u6248,
   mcr-safety-og110af, chums-universal-fit-3mm, telesin-gp-hms-t04-head-strap, polymaker-petg-1kg. A sixth,
   monoprice-cat6-patch-7ft-2306, says "maker and US first-party seller". So a seller change would close the gate. That
   is fail-safe, but not the ruling's intent.

   Fix: move the order-source text into `notes`, so that `vendor` names the maker.

   Acceptance: no head-worn record's `vendor` contains "order source" or "seller", and `python3 -m calc.weargate --sha`
   still computes for both tiers. List it next to B-48.
3. **Integration order for the calc.sources acceptance (integrator).** "Only WARN is inject_p" holds only together with
   the designer items. Those items rewrite LoFi `ai.policy.label_matcher` (which names `assistant/engine.py` at base)
   and HiFi `display.fov_diag_deg` (which names `calc/metrics.py` at base).

   Acceptance: on the integrated tree, `python3 -m calc.sources` prints exactly 1 WARN (inject_p). If either designer
   change is dropped, log its P15(d) WARN as expected. The grades do not move, because both srcs name other inputs.
4. **B-75 remainder (analyst, cycle 5).**
   - Print `unread_leaves` as INFO in calc.sources.
   - Replace `PILOT_FORM_GRADE` with a pilot content check.
   - Add the B-26 record-chain lint: cycles, more than 3 hops, and a mismatch.
   - Delete the stale `Leaf.grade`.

   Acceptance: one test per part, and a pilot summary missing the B-47 fields grades 0.
5. **B-79 remainder (cycle-5 rule changes).**
   - P2(c) DEM, with an eval/score.py print-line patch.
   - R-AI-6 moves to `fa_per_hour_clean_steps`.

   Acceptance: the P2.md (c) item 3 tests, plus a before/after for both tiers.
6. **P13 text-only subtree reading (judge).** I applied P14(a)'s fail-loud reading whenever a leaf exists: the metric
   is None, `S.*` = 0, and lint reports an ERROR. P13 clause 4's fallback is used only for an empty S.

   Acceptance: the judge confirms this reading in the cycle-5 rule review, or names the other one. No honest design is
   affected.

## Follow-ups

- **Integrator.**
  - Apply the eval/score.py patch above (after `p16-score-replay-line.patch`), and save it as
    `cycles/c004/patches/grading-rules-c4-score-docstring.patch`.
  - Add the six Rule-changes entries above, with the "P13 series break" history note.
  - Rerun the scorer. Acceptance: `git apply --check -p1` passes, and the scorecard is LoFi 63.0/88.9/52.1% and HiFi
    60.7/91.6/49.2% at the base designs (designs from other items move it from there).
- **Integrator.** B-48 drops M26 from "MEASURED logs replace". Add the P12 user decision (the z87 grade rises only
  through a maker page read on a host the user allows) to STATE.md / B-53.
- **Orchestrator.** CYCLE.md: add P15(e) and `backs:` ("Dry runs are not measurements" and Rule 2), as P15.md asks.
- **Owner of `bench/realtext.py` (not this item).** `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported`
  fails in the shared tree with `KeyError: 'w_quad'` at `bench/realtext.py:783`. Acceptance: that test passes in the
  shared tree.
- **Designer-lofi (text only, P12).** In `designs/lofi/design.md`:
  - the M26 target becomes "wear gate (user record)";
  - the R-SAF-1 rows name "maker page (user host decision)" in place of M26.

  Acceptance: grep finds no line mapping M26 to a `safety.z87` src.

## Open questions

- **Text-only summed subtree (P13 clause 4 against P14(a)).** See Issues left 6.
- **Integration order.** Will the simulator item's `tool_ranges` change land this cycle? If so, the integrator applies
  the P14(b) None patch in the same integration (Issues left 1).
- **B-79 test placement.** B-79 asks for "grade 0 inside compute_all". `compute_all` returns values only, so the test
  checks the grading path the scorer runs beside it: `graded`, `confidence('head_mass_g')`, the evidence union and
  `evidence_all_leaves`.
