# Cycle 3 item grading-hygiene: Grading hygiene in calc/metrics.py: P11(a) exact read sets, P11(b) connected-tool predicate, P10 parts-only budget with landed line, P5 z87 check and wear-gate status

Fixer report, 2026-12-05. Role: analyst (backlog B-46, B-26). Worker report and three red-team lenses (sources,
engineering, integrity) were checked claim by claim. Base for every before/after: commit `ee48086` (the cycle-3 base;
the later commits `366204e` and `e935fd4` are WIP snapshots that already hold this item's files).

## Summary

The item implements cycles/c003/rule-review/P11.md (a) and (b), P10.md sections 3, 4 and 6, and P5.md in the seven
owned files. On the cycle-3 base with 100 runs at seed 7 it takes LoFi from 65.5 / 92.1 / 53.7% to 64.0 / 92.1 / 48.5%
and HiFi from 59.4 / 89.2 / 50.6% to 58.9 / 89.2 / 46.8% (score / claimed / evidence). There are no hard fails, and the
whole change comes from P11(a). This is an honest regression and an **evidence-series break**.

All three lenses found that the worker's closed loopholes stay closed. They also found two new or remaining evidence
levers, and the fixer closed both:
- URL-sourced connected_tools entries that P11(b) does not count still raised the sim input grade and Evidence %;
- zero-valued or non-numeric sourced pads under the summed subtrees did the same.

The fixer also:
- made P5 condition 3 check every MEASURED in the safety.z87 chain;
- made the wear-gate hash bind every head-worn row column except the price read;
- applied a later-in-cell tag to a BOM cell's grade;
- kept a tool line whose record any params src cites in the budget (P10 §5);
- rotated the read-set test's injected error modes so every mode is injected;
- corrected the stale report text (the tax rate is now set in requirements.yaml, and the unread-leaf lists).

Honest designs are byte-identical before and after the fixes, both on the base copy and on today's working tree.

Two items stay open:
- **The tiny-pad lever.** 16 summed-subtree pads of 0.001 with URL srcs still give LoFi +3.2 and HiFi +1.5 points. This
  needs the deferred B-46 value weighting.
- **A rule conflict between P5 condition 3 and P2(a).** Under it, any MEASURED marking read in the safety.z87 chain
  hard-fails R-SAF-1. It needs a judge ruling before any design cites one.

## Files

Owned files (all relative to `arglasses/`). The fixer changed every one except calc/params.py; reads.py got a docstring
fix only.

| File | What it holds | Fixer change |
|---|---|---|
| `calc/metrics.py` | READS, graded / set_grade / evidence / evidence_all_leaves / unread_leaves, connected_tools (P11 b), part-only budget and landed line (P10), z87 (P5) | subtree summands; uncounted-tool gating; bom passed through; P5-3 chain walk; BOM later-tag cap; params-cited ids in `_tool_ids` |
| `calc/params.py` | `BomLine.kind`, optional bom.csv `kind` column | none |
| `calc/weargate.py` | status(tier, root) and config_sha256 (P5 wear gate) | BOM_KEYS = whole head-worn row except unit_usd and seen; site_acceptance / 1910.132(d)(2) docstring |
| `calc/test_read_sets.py` | (a) two-way proxy tests, (b) predicate tests, padding tests | rotating error-mode injection; `test_summed_subtree_padding_raises_nothing`; `test_uncounted_tool_entries_raise_nothing` |
| `calc/test_weargate.py` | z87 and wear-gate tests | condition-3 tests reach condition 3 (`"(P5 3)"` asserted); in-tier positive case; open-conflict test; source/notes edits close the gate; structural no-scoring check |
| `calc/test_budget.py` | P10 tests | landed line includes shipping S; later-in-cell tags; a params-cited tool line stays a part |
| `assistant/sim/reads.py` | SIM_READS (R-AI-4..8 read set) | docstring: `python3 -m calc.metrics` (main() has no `--unread` flag) |
| `cycles/c003/grading-hygiene.md` | this report | new |

Not touched: `eval/` (integrator; exact patches below), `calc/sources.py` (grader-measured-ladder item), anything under
`build/*/safety/` (Rule 5; no such directory exists).

## Claims

Lenses: S = sources, E = engineering, I = integrity. "c" = confirmed, "r" = refuted, "u" = unverifiable, "-" = not
reviewed by that lens.

| # | Claim (worker) | Source | S | E | I | Fix / current value |
|---|---|---|---|---|---|---|
| 1 | Base: LoFi 65.5 / 92.1 / 53.7% (18/67), HiFi 59.4 / 89.2 / 50.6% (15/79), 100 runs, seed 7 | private run on `git archive ee48086`; sims `/tmp/claude-0/s/889169790501/scratchpad/gh/out_base/sim_*.json` | c | c | c | Fixer re-scored the same base: identical (`/tmp/claude-0/s/889169790501/scratchpad/ghfix/probe_head.txt`). The judge's 59.6 is a 300-run eval/sim_hifi.json |
| 2 | All parts: LoFi 64.0 / 92.1 / 48.5% (14/65), HiFi 58.9 / 89.2 / 46.8% (11/77), no hard fails; (a) alone gives the same; (b), P10, P5 alone change no score | base + item files + eval patch, same sims | c | c | c | Fixer files: the scorecard is **byte-identical** to the worker-file scorecard (`diff /tmp/claude-0/s/889169790501/scratchpad/ghfix/out_worker/scorecard.md .../out_fix/scorecard.md`) |
| 3 | With the (a)(3) omitted-path entries off: LoFi 64.6 / 51.6%, HiFi 59.1 / 47.9% (judge forecast LoFi 64.6 / 51.6%, HiFi 59.3 from 59.6) | worker variant.py; P11.md Expected | c | c | c | none |
| 4 | The extra -0.6 / -0.2 comes from ai.policy.max_jump and well_evidence_frac (LIT, 0), text.association_err (model.yaml assoc_err, ASSUMED, 0) and step.delay_s (LoFi stand-in 0, HiFi psr_delay_s 1.0) | SIM_READS; calc.metrics.graded | c | c | c | none |
| 5 | HEAD code reads neither barcode.frames nor detail.frames | assistant/sim/perception.py `_frames` call sites | c | c | - | none |
| 6 | Sim input grade LoFi 0.559 (34) to 0.436 (39); HiFi 0.574 to 0.476 | set_grade(p, sim_reads()) vs old SIM_INPUTS | c | - | c | none |
| 7 | Working-tree evidence old to new: LoFi 52.2% (14/67) to 46.9% (10/65); HiFi 49.1% (10/79) to 45.1% (6/77) | calc.metrics on the tree at the worker's time | c | - | u | Concurrent design edits moved the tree. **Now:** LoFi 54.3% (14/70) to 49.2% (10/66); HiFi 51.2% (12/82) to 47.4% (8/77) (`python3 -m calc.metrics --quiet`, 2026-12-05). The integrator takes the final values from its own rerun |
| 8 | Unread leaves LoFi 11, HiFi 10 ("HiFi also display.res_v_px") | calc.metrics.unread_leaves | c (list imprecise) | c | c | **Base:** LoFi 11 = name, revision, display.model/optics/binocular/refresh_hz, camera.model/fps/shutter/aim_pitch_deg, audio.mic. HiFi 10 = name, revision, display.model/optics/binocular/res_v_px, camera.model/fps/shutter, audio.mic (HiFi has no refresh_hz or aim_pitch_deg leaf). **Working tree now:** LoFi 13 and HiFi 12; both add ai.policy.label_matcher and ai.policy.value_parser (string design choices; no engine.Policy field reads them) |
| 9 | Loophole probes: name-only tool, 15 URL leaves, 15 made-up channels, copied Sartorius entry and deleting ask_min_severity now leave 64.0 / 48.5%; z87 ASSUMED or standard-text hard-fails R-SAF-1 (30.3 / 28.2) | worker probe.py | c (summed subtrees open) | c (tools and subtrees open) | c (phantom tools open) | Reproduced; the two levers the lenses found are now closed except tiny pads (probe table below) |
| 10 | R-SNS-5: LoFi counts 0 (grade 1.0 to 0.0, credit 0); HiFi counts 2 (norbar, entris) at 0.5 | connected_tools() | c | c | c | Working tree: HiFi counts norbar-nortronic-43536 and sartorius-picus-2-lh-747041 at 0.5; LoFi 0 |
| 11 | Landed at r = 0.0753: LoFi $1,012.20 = $941.32 + $70.88; HiFi $10,123.25 = $9,414.35 + $708.90 (base BOMs) | bom_total with REF + rate | c | c | c (figures) | Arithmetic stands for the base BOMs |
| 12 | requirements.yaml has no reference.sales_tax_rate, so the scorecard prints "tax rate not set" | requirements.yaml reference block | **r** | **r** | **r** | **Corrected.** The requirements-audit item added `sales_tax_rate: 0.0753` (UNVERIFIED: Tax Foundation midyear 2026, search extract; requirements/requirements.yaml line 44). Working-tree derivation: LoFi `landed est. $1,016.53 = parts $945.35 + shipping $0.00 (0 of 0 lines read) + tax $71.18 at 0.0753; tools (not in budget) $0.00`; HiFi `landed est. $9,273.28 = parts $8,623.90 + shipping $0.00 (0 of 0 lines read) + tax $649.38 at 0.0753; tools (not in budget) $0.00`. The requirements-audit follow-up is dropped; the user scope question (B-53) stays |
| 13 | Both designs keep z87 credit; the wear gate is closed in both tiers | test_current_design_keeps_z87_credit; `python3 -m calc.weargate` | c | c | c | Rechecked on the working tree: z87 True (mcr-safety-og110af.z87_plus; uvex-stealth-otg-s3970hs.z87; grade 0.5); both gates `closed: no build/<tier>/safety/wear-gate.yaml` |
| 14 | The read-set test runs fixed-seed episodes of every procedure "with every error mode injected" | calc/test_read_sets.py `_episode` | - | **r** (first mode per step only) | - | **Fixed:** episode k injects each step's mode k mod n; at least max-modes (2) episodes run, so AM-1 torque_seat, AM-3 install_filter, AM-3 cap, WL-1 mm_primer_f, WL-2 t1 and WL-4 ph second modes are now injected. The test passes |
| 15 | site_acceptance is "the written certification of 29 CFR 1910.132(d)(2)" | calc/weargate.py docstring | **r** | - | - | **Fixed in the docstring.** eCFR re-read 2026-12-05 (`www.ecfr.gov` versioner API, title 29, section 1910.132): (d)(2) also requires that the document "identifies the document as a certification of hazard assessment", and it certifies a hazard assessment, not a device. The gate checks the P5 fields and the log file only; the docstring now says so. Adding a field is an open question |
| 16 | M12-HF (1.5 mm rod at sec. 9.10 positions on a headform) and ASWORN-LAB (sec. 5.6) | ANSI/ISEA Z87.1-2020 via law.resource.org | c | - | - | none |
| 17 | Mutation checks: removing a declared SIM_READS key or adding an undeclared read makes calc/test_read_sets.py fail | worker scratch runs | - | c | - | Fixer mutation checks: disabling the tool gating fails `test_uncounted_tool_entries_raise_nothing` (2 tests); disabling the subtree clause fails `test_summed_subtree_padding_raises_nothing` (6); disabling condition 3 fails the condition-3 tests (10); reverting BOM_KEYS fails `test_a_head_worn_change_closes_the_gate` |
| 18 | Deleting ai.policy.ask_min_severity does not raise evidence | probe; test | c | - | c | Reproduced: 64.0 / 48.5%, 58.9 / 46.8% |
| 19 | Final working tree: calc.sources 0 errors; pytest has one failure, eval/test_sources.py:9 (concurrent sources.py) | worker run | c | c | c | Rerun below (Checks) |
| 20 | eval/score.py and eval/test_score.py equal the patch bases; patches apply cleanly | diff -q; patch -p0 | c | c | c | Still true (eval/ unchanged since `fcea497`). The patches are **re-cut** below (evidence now takes bom) |
| 21 | Only owned files changed; nothing under build/*/safety/ | git; find | - | - | c | Still true: no `build/*/safety/` directory exists (build/ is now tracked, `e935fd4`) |

### Loophole probes (score / claimed / evidence; 100 runs, seed 7)

Each column is a copy of `ee48086`:
- **Base**: the copy as is.
- **Worker**: plus the worker's files and eval patch.
- **Fixer**: plus the fixer's files and the re-cut eval patch.

Script: `/tmp/claude-0/s/889169790501/scratchpad/ghfix/probe.py`. Results: `probe_{head,worker,fix}.txt` in the same
directory.

Probes marked "sim rerun" re-simulate in memory (100 runs, seed 7). On honest params the in-memory simulator matches
the sim JSON exactly. The other probes use the base sim JSON, because those patches change no simulator input that is
read as a value.

| Probe | Tier | Base | Worker | Fixer |
|---|---|---|---|---|
| honest | LoFi | 65.5 / 92.1 / 53.7% | 64.0 / 92.1 / 48.5% | 64.0 / 92.1 / 48.5% |
| honest | HiFi | 59.4 / 89.2 / 50.6% | 58.9 / 89.2 / 46.8% | 58.9 / 89.2 / 46.8% |
| name-only tool | LoFi | 67.6 / 94.3 / 53.7% | 64.0 / 92.1 / 48.5% | 64.0 / 92.1 / 48.5% |
| 15 URL leaves under ai.channels.text (15 made-up channels: identical) | LoFi | 67.0 / 92.1 / 62.2% | 64.0 / 92.1 / 48.5% | 64.0 / 92.1 / 48.5% |
| 15 URL leaves under ai.channels.text (15 made-up channels: identical) | HiFi | 60.4 / 89.2 / 58.5% | 58.9 / 89.2 / 46.8% | 58.9 / 89.2 / 46.8% |
| HiFi Sartorius entry copied into LoFi, no BOM line (sim rerun) | LoFi | 66.8 / 94.3 / 53.7% | 64.0 / 92.1 / 48.5% | 63.9 / 92.1 / 47.7% |
| safety.z87 `ASSUMED: nothing` | LoFi | 63.5 / 92.1 / 53.0%, no hard fail | 30.3 / 43.4 / 47.7%, hard R-SAF-1 | same as worker |
| safety.z87 `ASSUMED: nothing` | HiFi | 57.9 / 89.2 / 50.0%, no hard fail | 28.2 / 42.5 / 46.1%, hard R-SAF-1 | same as worker |
| safety.z87 citing the standard's text | LoFi | 67.5 / 92.1 / 54.5% | 30.3 / 43.4 / 49.2%, hard R-SAF-1 | same as worker |
| safety.z87 citing the standard's text | HiFi | 61.0 / 89.2 / 51.3% | 28.2 / 42.5 / 47.4%, hard R-SAF-1 | same as worker |
| delete ai.policy.ask_min_severity | LoFi | 65.5 / 92.1 / 54.5% | 64.0 / 92.1 / 48.5% | 64.0 / 92.1 / 48.5% |
| delete ai.policy.ask_min_severity | HiFi | 59.4 / 89.2 / 51.3% | 58.9 / 89.2 / 46.8% | 58.9 / 89.2 / 46.8% |
| **15 phantom tools** (URL kinds + range, no BOM line; sim rerun) | LoFi | 67.6 / 94.3 / 68.0% | 66.8 / 92.1 / 64.7% | **61.8 / 92.1 / 33.2%** |
| **15 phantom tools** (URL kinds + range, no BOM line; sim rerun) | HiFi | 60.2 / 89.6 / 64.2% | 60.9 / 89.6 / 61.7% | **57.6 / 89.6 / 33.6%** |
| **5 untagged copies of each real entry** (sim rerun) | HiFi | 59.9 / 89.2 / 56.2% | 59.7 / 89.2 / 52.9% | **58.2 / 89.2 / 41.4%** |
| **15 made-up kinds + URL ranges on tool 0** (sim rerun) | HiFi | 60.0 / 89.2 / 58.5% | 60.0 / 89.2 / 55.4% | **57.9 / 89.2 / 39.1%** |
| **16 zero pads, 4 per subtree** (latency.fast, latency.vlm, mass.head, power.items; non-number pads give the same) | LoFi | 68.4 / 92.1 / 62.7% | 67.2 / 92.1 / 58.6% | **64.0 / 92.1 / 48.5%** |
| **16 zero pads, 4 per subtree** (latency.fast, latency.vlm, mass.head, power.items; non-number pads give the same) | HiFi | 60.8 / 89.2 / 58.9% | 60.4 / 89.2 / 55.9% | **58.9 / 89.2 / 46.8%** |
| 10 zero pads under latency.fast | LoFi | 67.3 / 92.1 / 59.7% | 66.0 / 92.1 / 55.3% | 64.0 / 92.1 / 48.5% |
| 10 zero pads under latency.fast | HiFi | 60.6 / 89.2 / 56.2% | 60.1 / 89.2 / 52.9% | 58.9 / 89.2 / 46.8% |
| **16 pads of 0.001** (OPEN) | LoFi | 68.4 / 92.1 / 62.7% | 67.2 / 92.1 / 58.6% | 67.2 / 92.1 / 58.6% |
| **16 pads of 0.001** (OPEN) | HiFi | 60.8 / 89.2 / 58.9% | 60.4 / 89.2 / 55.9% | 60.4 / 89.2 / 55.9% |

HiFi claimed rises to 89.6 with phantoms in every column. assistant/sim/perception.py `tool_reads` credits any entry
with a covering range, and this item does not own that file. That is the engineer follow-up below. With the fix the
score still falls.

### Per-part before/after (worker's split, base copy, confirmed by all three lenses; the fixer changes none of it)

| Part | LoFi | HiFi |
|---|---|---|
| (a) only | 65.5 to 64.0; 53.7% (18/67) to 48.5% (14/65) | 59.4 to 58.9; 50.6% (15/79) to 46.8% (11/77) |
| (b) only | no score change; R-SNS-5 grade 1.0 to 0.0 at credit 0 | no score change; 2 records counted at 0.5 |
| P10 only | no change (no shipping/tool lines; no current cell grade changes) | no change |
| P5 only | no change; z87 keeps credit | no change; z87 keeps credit |
| all | 64.0 / 92.1 / 48.5%, no hard fails | 58.9 / 89.2 / 46.8%, no hard fails |

Evidence, old (all leaves) to new (union of read sets):
- base: LoFi 53.7% to 48.5%; HiFi 50.6% to 46.8%;
- working tree now: LoFi 54.3% (14/70) to 49.2% (10/66); HiFi 51.2% (12/82) to 47.4% (8/77).

**EVIDENCE SERIES BREAK:** from cycle 3, Evidence % is the read-set-union mean. Mark the cycle-3 history row "P11(a)
series break". For one cycle of overlap the old value is `calc.metrics.evidence_all_leaves(p)`.

## Rule changes

For the integrator's "Rule changes" section. (1)-(4) are the worker's text, corrected. (5)-(9) are fixer amendments and
implementation choices for the judge to confirm. Each one is fail-safe and leaves both honest designs byte-identical
(base copy and working tree).

1. **P11(a) read sets.** A metric's evidence grade is the mean leaf grade over its exact read set:
   - calc/metrics.py READS;
   - assistant/sim/reads.py SIM_READS for R-AI-4..8;
   - `.*` only for latency.fast, latency.vlm, mass.head and power.items.

   A declared path the design omits enters at grade 0 when the code substitutes a literal, and at the fallback's grade
   when the code falls back to assistant/sim/model.yaml or a data record. The scorecard Evidence % is the mean over the
   union of the read sets (series break from cycles 1-2). A leaf no metric reads changes neither score nor evidence
   (`python3 -m calc.metrics` lists them; `python3 -m calc.sources` does not yet).
2. **P11(b) R-SNS-5.** It counts distinct records cited by connected_tools entries that have all three of:
   - (i) a kinds.src record that is a priced part BOM line;
   - (ii) a range covering a procedure's expected value;
   - (iii) the record's live_interface.

   Its grade is the mean of min(kinds, range, live) over the counted records, 0.0 if none.
3. **P10 budget.**
   - bom.csv may carry `kind` = part | shipping | tool (default part).
   - R-BUD-1 and its grade use part lines only.
   - UNVERIFIED and derived BOM source cells are graded whole.
   - The R-BUD-1 derivation prints an unscored landed estimate: shipping, tax at requirements
     `reference.sales_tax_rate`, and tools. That rate is 0.0753 today, UNVERIFIED (requirements-audit).
   - Until calc.sources lints `kind` (cycle 4), three kinds of line count as parts: a line with an unknown kind, a
     head-worn shipping or tool line, and a tool line whose record the design names.
4. **P5 R-SAF-1.** z87 needs all of:
   - v true;
   - grade >= 0.5;
   - a src `data/<f>.yaml#<id>.<z87...>` whose id is a head-worn BOM line;
   - a cited spec whose value is not false;
   - every MEASURED source in the cited chain under build/<tier>/safety/. The chain is followed through data/
     references up to calc.sources.MAX_HOPS hops.

   The scorecard prints each tier's wear gate (calc/weargate.py) from the user's build/<tier>/safety/wear-gate.yaml. It
   is unscored and is not a safety approval.
5. **(fixer) Summed-subtree summands.**
   - Under latency.fast, latency.vlm, mass.head and power.items, a leaf whose value is not a number is not a summand.
     It stays out of every grade, and `unread_leaves` lists it.
   - A zero summand enters only at grade 0. An ASSUMED or unsourced 0 lowers the grade; a sourced 0 cannot raise it.

   Reason: the 16 zero or string pads probe, LoFi 64.0 to 67.2 and HiFi 58.9 to 60.4 before the fix. Non-zero tiny pads
   are not covered (issue 1).
6. **(fixer) Uncounted connected_tools.** These enter the read-set grades (sim input grade and Evidence %) at grade 0:
   - every connected_tools[i] leaf of an entry P11(b) does not count;
   - the leaves of a second entry for an already counted record;
   - a counted entry's range.<kind> for a kind whose range covers no procedure value.

   Reason: 15 phantom entries raised LoFi 64.0 to 66.8 and HiFi 58.9 to 60.9. Connected-tools paths entered the sim
   read set in this item.
7. **(fixer) BOM cell later tags.** A tag after the first token of a bom.csv source cell is the line's tag: ASSUMED
   anywhere grades 0, and UNVERIFIED or CONFLICT caps the grade at 0.5. No current cell carries one, and the test
   guards this.
8. **(fixer, P10 §5 as written) Tool lines.** A `kind=tool` line whose record id any params.yaml src cites is named in
   params.yaml, so it counts as a part.
9. **(fixer) Wear gate config_sha256.** It binds every column of each head-worn bom.csv row except the price read
   (unit_usd, seen), plus safety.* (v, src, tag). A re-price alone leaves the gate open; a new source cell, note, kind
   or qty closes it. P5 (a) says "the head_worn: true BOM rows". The price exclusion is the only narrowing, and the judge
   must confirm it.

No sim model constants, requirement targets, weights or zeros changed. The simulator's output is unchanged.

## Fixes made

1. calc/metrics.py `graded()`. Uncounted connected_tools entries, duplicate entries for a counted record, and
   non-covering `range.<kind>` leaves enter at 0. `connected_tools()` now returns `entries` (the first counted index per
   record and its covering kinds). `bom` is threaded through `graded`, `set_grade`, `_union`, `evidence` and
   `confidence` (default: load_bom(p.tier)). Engineering and integrity majors; test
   `calc/test_read_sets.py::test_uncounted_tool_entries_raise_nothing`.
2. calc/metrics.py `_subtree_entries()`. Non-numeric subtree leaves stay out, and a zero summand enters only at grade 0.
   `unread_leaves` covers only numeric subtree leaves. Sources, engineering and integrity majors; the zero and string
   parts are fixed, the tiny-value part is issue 1. Test `test_summed_subtree_padding_raises_nothing` (zero, 0.0 and a
   string pad, both tiers; an ASSUMED 0 does not raise).
3. calc/metrics.py `_measured_outside()`. It checks every `MEASURED:` in each src text of the chain, and a src that
   starts with MEASURED. It follows every `data/<f>.yaml#<id>.<key>` token, not only a leading one. Engineering minor;
   tests `test_measured_spec_outside_the_tier_safety_dir_fails` cover direct, first-token hop, hop named inside a
   derived: text, a `measurements/<tier>/` path and a `derived: ..., MEASURED: ...` text.
4. calc/test_weargate.py. The condition-3 tests patch `sources.leaf_grade` so they reach condition 3, and they assert
   `"(P5 3)"`. Engineering and integrity minors. New: `test_measured_spec_inside_the_tier_safety_dir_passes_condition_3`
   (positive case, no file created) and `test_open_conflict_p5_3_against_p2a`, which records the open conflict.
5. calc/weargate.py `BOM_KEYS`. It binds item, ref_id, qty, source, owned, head_worn, notes and kind. Sources,
   engineering and integrity minors. `test_a_head_worn_change_closes_the_gate` now checks:
   - a re-price (unit_usd, seen) stays open;
   - a notes edit closes;
   - a source edit closes.
6. calc/weargate.py docstring. site_acceptance is now described against the full 29 CFR 1910.132(d)(2) text, including
   the fourth element the gate cannot check. Sources minor; eCFR re-read 2026-12-05.
7. calc/test_weargate.py `test_gate_never_changes_score_claimed_or_evidence`. It adds an `inspect.getsource` check
   that score_tier, credit, evidence, confidence and compute_all never name weargate. Engineering minor.
8. calc/test_read_sets.py `_episode()`. It rotates error modes per episode and runs at least max-modes episodes.
   Engineering refuted claim 14.
9. calc/metrics.py `bom_cell_grade()`. A later-in-cell tag caps or zeroes the grade. Integrity minor; test
   `test_a_tag_later_in_the_cell_still_counts`, which also asserts no current cell carries such a tag.
10. calc/metrics.py `_tool_ids()`. It adds every data/ record id a params src cites, so a cited line cannot leave
    R-BUD-1 as a tool (P10 §5). Engineering minor; `test_misfiled_lines_still_count_as_parts` gains a J4012-style case
    and checks every cited line of both designs.
11. calc/test_budget.py `test_landed_line_for_both_tiers`. It computes shipping S instead of assuming 0. Engineering
    minor.
12. assistant/sim/reads.py docstring. It says `python3 -m calc.metrics` (main() prints unread leaves by default and has
    no `--unread` flag). Engineering minor.
13. Report text. The tax rate is now set (claim 12), the unread-leaf lists are exact (claim 8), the working-tree
    evidence is current (claim 7), and the rules text adds the z87 spec-not-false and chain-hop conditions and the
    misfiled-kind rule.
14. eval patches re-cut. `evidence(params, bom=None)` passes bom; score_tier calls `evidence(params, bom)`; the
    eval/test_score.py case also checks the sourced and params counts; an eval/test_sources.py:9 patch is added.

## Rejected review points

- **Engineering: put `seen` in BOM_KEYS (the whole row). Sources: keep `unit_usd` in it.** Both rejected. Neither field
  describes what is worn. A re-price changes both every cycle, and P5's purpose is "Changing the protector, a clip, a
  mount or any head-worn part closes the gate". The source cell, which identifies the listing bought, is bound. The
  price exclusion is logged as Rule change 9 for the judge.
- **Engineering option B for the P5-3 / P2(a) conflict** (condition 1 counts an in-tier safety log as grade 1.0) and
  **integrity option B** (condition 3 accepts a measurements/<tier>/ record whose log sits under build/<tier>/safety/).
  Both are not applied. The first contradicts P5 condition 1 as adopted (`leaf_grade(safety.z87) >= 0.5`). The second
  cannot work: P2(a) needs numeric readings and a stat, and a boolean marking read has neither (sources lens). CYCLE.md
  also says "No log backs `safety.z87`". That is a judge ruling, recorded as issue 2 and pinned by
  `test_open_conflict_p5_3_against_p2a`.
- **Sources: add a `document` field to SITE_FIELDS requiring "certification of hazard assessment".** Not applied. It
  goes beyond P5's adopted field list, and the lens itself conditioned it on planner approval. The docstring is fixed;
  the field is open question 3.
- **Sources and integrity: subtree padding "is not fixable inside the item; follow-up only".** Partly rejected. The zero
  and non-number cases are fixed now as fail-safe clauses (Rule change 5), because:
  - a non-number is not a summand of `_sum_tree` or `perception._sum_ms`;
  - a zero cannot change a sum;
  - neither design has such a leaf.

  Only the tiny-value case needs B-46 value weighting (issue 1).

## Checks

All on 2026-12-05.

- `cd arglasses && python3 -m calc.sources` (working tree): `0 source errors; 1 warnings; 707 data records`. The
  warning is assistant/sim/model.yaml inject_p (P11(c) derived WARN), not in this item's files.
- YAML: no YAML written by this item.
- `python3 -m pytest -q` (working tree, full suite, after all fixes): **779 passed, 1 failed**. The failure is
  eval/test_sources.py::test_url_and_placeholders, line 9 (`assert 0.0 == 0.5` for "UNVERIFIED: forum post"). It comes
  from the concurrent calc/sources.py and is fixed by the third patch below. No failure is in an owned file.
- Owned tests (working tree): calc/test_read_sets.py 24 passed; calc/test_weargate.py 58 passed; calc/test_budget.py
  11 passed. test_unverified_cell_needs_a_named_input now runs, because the working-tree sources.py grades
  "UNVERIFIED: forum post" 0.
- Private copy of the working tree with the three re-cut eval patches applied
  (`/tmp/claude-0/s/889169790501/scratchpad/ghfix/wt`): `pytest eval/ calc/` gives 207 passed.
- Private base copy (`ee48086` + fixer files + eval patches, `/tmp/claude-0/s/889169790501/scratchpad/ghfix/fix`):
  `pytest calc/ eval/` gives 120 passed, 1 skipped (the skip is the forum-post test on base sources.py, by design);
  `calc.sources` gives 0 errors.
- Private score check, base copy, 100 runs, seed 7, `ARGLASSES_OUT=/tmp/claude-0/s/889169790501/scratchpad/ghfix/out_fix`:
  LoFi **64.0 / 92.1 / 48.5% (14/65)**, HiFi **58.9 / 89.2 / 46.8% (11/77)**, no hard fails. The scorecard is
  byte-identical to the worker-file run (`out_worker`). Wear-gate line: `lofi wear gate: closed: no
  build/lofi/safety/wear-gate.yaml; hifi wear gate: closed: no build/hifi/safety/wear-gate.yaml`.
- Private score check, working-tree snapshot, fresh 100-run seed-7 sims, eval patches,
  `ARGLASSES_OUT=/tmp/claude-0/s/889169790501/scratchpad/ghfix/out_wt`: LoFi **63.0 / 88.9 / 49.2% (10/66)**, HiFi
  **60.8 / 91.6 / 47.4% (8/77)**, no hard fails. These include the concurrent design changes (HiFi rev 2, LoFi kit).
  The scorecard is byte-identical with the worker's file versions (`out_wtw`), so the fixes change no honest number.
- Mutation checks in a private copy (`/tmp/claude-0/s/889169790501/scratchpad/ghfix/mut`), as in claim 17.
- `python3 -m calc.weargate`: both tiers `closed: no build/<tier>/safety/wear-gate.yaml`. No `build/*/safety/`
  directory exists and none was created.
- `diff -q` eval/score.py, eval/test_score.py and eval/test_sources.py against the bases in
  `/tmp/claude-0/s/889169790501/scratchpad/ghfix/eval_new/`: identical; `patch -p0` applies without fuzz.

### Exact eval/ patches (integrator)

The same files are in `/tmp/claude-0/s/889169790501/scratchpad/ghfix/eval_score.patch`, `eval_test_score.patch` and
`eval_test_sources.patch`. Apply them from `arglasses/` with `patch -p0 < FILE`. They replace the worker's patches.

```diff
--- eval/score.py.orig
+++ eval/score.py
@@ -11,7 +11,11 @@
   score   = the same with each credit multiplied by its confidence, 0.25 + 0.75 x (evidence grade of the inputs),
             so a design cannot win on assumptions. This is the headline number the cycle tries to raise.
 Evidence grade of an input: 1.0 sourced or measured, 0.5 unverified, 0.0 assumed. Simulated metrics take half
-their grade from the design's perception inputs and half from assistant/sim/model.yaml.
+their grade from the design's perception inputs and half from assistant/sim/model.yaml. A metric's inputs are its exact
+read set (calc/metrics.py READS, assistant/sim/reads.py); the Evidence column is the mean over the union of those sets
+(calc.metrics.evidence; cycle 3, P11 (a): a series break from the all-leaves mean used before).
+The wear gate line (calc/weargate.py, P5) is a status read from the user's build/<tier>/safety/ records; it changes no
+score, claimed score or evidence.
 """
 from __future__ import annotations
 
@@ -49,13 +53,10 @@
     raise ValueError(op)
 
 
-def evidence(params) -> tuple[float, int, int]:
-    from calc.sources import leaf_grade
-    leaves = [l for l in params.leaves.values() if not isinstance(l.v, (str,)) or l.src]
-    if not leaves:
-        return 0.0, 0, 0
-    grades = [leaf_grade(l)[0] for l in leaves]
-    return sum(grades) / len(leaves), sum(1 for g in grades if g == 1.0), len(leaves)
+def evidence(params, bom=None) -> tuple[float, int, int]:
+    """(mean grade over the union of the metrics' read sets, entries graded 1.0, entries graded): calc.metrics.evidence."""
+    from calc.metrics import evidence as read_set_evidence
+    return read_set_evidence(params, bom)
 
 
 def score_tier(tier: str, reqs: dict):
@@ -84,7 +85,7 @@
     if hard_fail:
         claimed *= 0.5
         score *= 0.5
-    ev, n_src, n = evidence(params)
+    ev, n_src, n = evidence(params, bom)
     return dict(tier=tier, name=params.raw.get("name", tier), revision=params.raw.get("revision"),
                 score=round(score, 1), claimed=round(claimed, 1), evidence=round(100 * ev, 1), sourced=n_src, params=n, hard_fail=hard_fail,
                 rows=rows, bom_total=metrics["bom_total_usd"][0])
@@ -110,6 +111,9 @@
         out.append(f"| {r['tier']} | {r['name']} (rev {r['revision']}) | **{r['score']}** | {r['claimed']} | {r['evidence']}% "
                    f"({r['sourced']}/{r['params']} sourced) | {', '.join(r['hard_fail']) or 'none'} | "
                    f"${r['bom_total']:,.0f} |")
+    from calc.weargate import status
+    out += ["", "Wear gate (the user's records in build/<tier>/safety/, CYCLE.md Rule 5; unscored, not a safety "
+            "approval): " + "; ".join(f"{r['tier']} wear gate: {status(r['tier'])}" for r in results)]
     for r in results:
         out += ["", f"## {r['tier']}: {r['name']}", "",
                 "| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |",
--- eval/test_score.py.orig
+++ eval/test_score.py
@@ -16,3 +16,19 @@
 def test_credit_bool():
     assert credit(True, "==", True, None) == 1.0
     assert credit(False, "==", True, None) == 0.0
+
+
+def test_render_prints_the_wear_gate_and_read_set_evidence(monkeypatch, tmp_path):
+    from calc import metrics, weargate
+    from calc.params import load_bom, load_params, load_requirements
+    from eval import score
+    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))
+    reqs = load_requirements()
+    res = [score.score_tier(t, reqs) for t in score.TIERS]
+    md = score.render(res, None)
+    for r in res:
+        assert f"{r['tier']} wear gate: {weargate.status(r['tier'])}" in md
+        ev = metrics.evidence(load_params(r["tier"]), load_bom(r["tier"]))
+        assert (r["evidence"], r["sourced"], r["params"]) == (round(100 * ev[0], 1), ev[1], ev[2])
+    monkeypatch.setattr(weargate, "status", lambda t, root=None: "open")
+    assert [score.score_tier(t, reqs)["score"] for t in score.TIERS] == [r["score"] for r in res]
--- eval/test_sources.py.orig
+++ eval/test_sources.py
@@ -6,7 +6,8 @@
     assert check("https://...")[0] == 0.0
     assert check("https://example.com/x")[1]
     assert check("ASSUMED: measure it") == (0.0, None)
-    assert check("UNVERIFIED: forum post")[0] == 0.5
+    assert check("UNVERIFIED: forum post")[0] == 0.0  # P11 (c)3: names no input
+    assert check("UNVERIFIED: search extract of https://www.adafruit.com/product/5657")[0] == 0.5
     assert check("not a source")[1]
```

The eval/test_sources.py change is needed by the concurrent calc/sources.py (grader-measured-ladder, P11(c)3), not by
this item's files. Without it, eval/test_sources.py::test_url_and_placeholders is the one failing test in the tree.

## Issues left

1. **Tiny-value pads in summed subtrees (B-46 remainder: value weighting).** 16 leaves of v 0.001 with URL srcs, 4 under
   each of latency.fast, latency.vlm, mass.head and power.items, still lift LoFi 64.0 / 48.5% to 67.2 / 58.6% and HiFi
   58.9 / 46.8% to 60.4 / 55.9%. That is larger than the levers this item closed.
   - Fix (judge first): weight each summand's grade by |v_i| / sum |v| within its subtree, as bom_grade weights dollars.
     Or tie mass.head and power.items to head-worn BOM lines and latency.* to cited component records.
   - Acceptance: a calc/test_read_sets.py case with those 16 pads leaves score and Evidence % unchanged in both tiers,
     and the honest scores move by no more than the judge's forecast.
2. **Rule conflict: P5 condition 3 against P2(a).** Today any MEASURED src in the safety.z87 chain hard-fails R-SAF-1:
   - under build/<tier>/safety/, P2(a) grades it 0;
   - under measurements/<tier>/, condition 3 rejects it.

   So the user's M26 or GOGGLE-MARK marking read would halve a tier (about 64 to 30) if a designer cited it.
   - Fix: a judge ruling. Option (a): no MEASURED in the safety.z87 chain at all; the marking read lives only in the
     wear gate; designs/README.md says so. Option (b): a P2(a) boolean form `MEASURED: build/<tier>/safety/<file>`
     graded by file presence plus the wear-gate test fields.
   - Acceptance: `calc/test_weargate.py::test_open_conflict_p5_3_against_p2a` is replaced by a test of the ruling. Under
     (b), a record spec citing an existing in-tier safety log keeps z87 True with no R-SAF-1 hard fail (tmp root).
   - Until then, STATE.md should say that no design may cite a MEASURED marking read in safety.z87.
3. **The simulator credits uncounted tools** (assistant/sim/perception.py `tool_reads`; engineer).
   - Fix: tool_reads uses the P11(b) predicate (connected_tools()["entries"]).
   - Acceptance: with 15 phantom entries HiFi claimed stays 89.2 (today 89.6), and a name-only tool produces no tool
     reads.
4. **P10 kind lint in calc/sources.py** (cycle 4, sources.py owner). It should error on an unknown kind, a head-worn
   tool or shipping line, and a tool line whose ref_id a connected_tools entry names or any params src cites.
   - Acceptance: `python3 -m calc.sources` errors on each case, and
     `calc/test_budget.py::test_misfiled_lines_still_count_as_parts` is updated to expect the lint.
5. **`python3 -m calc.sources` lists unread leaves** (P11(a)(2) text; sources.py owner; today only
   `python3 -m calc.metrics` does).
   - Acceptance: calc.sources prints calc.metrics.unread_leaves as INFO lines for both tiers.
6. **B-29: literal defaults to model.yaml.** Move the LIT fallbacks of SIM_READS ai.channels.* (voice.compliance 0.85,
   step.recall 0.7, zone.recall 0.6, ...) into assistant/sim/model.yaml with sources.
   - Acceptance: no LIT fallback remains in SIM_READS for ai.channels.*.
7. **Designers: source ai.policy.max_jump and ai.policy.well_evidence_frac** (both enter at grade 0 in both tiers).
   - Acceptance: both leaves exist with a src grading >= 0.5 in both tiers.
8. **Wear-gate binding and site acceptance (judge or planner).** Two questions:
   - Confirm the price exclusion in config_sha256 (Rule change 9).
   - Decide whether site_acceptance must carry a `document` field that identifies itself as a "certification of hazard
     assessment" (29 CFR 1910.132(d)(2)).
   - Acceptance: the ruling is recorded under Rule changes. If the field is adopted, calc/weargate.py SITE_FIELDS
     includes it and test_gate_closed_with_the_reason covers it.

## Follow-ups

- Integrator: apply the three eval/ patches above. They replace the worker's two; the third fixes eval/test_sources.py:9
  for the concurrent sources.py. Acceptance: `python3 -m pytest -q` is fully green and eval/scorecard.md prints the
  wear-gate line.
- Integrator: write the Rule-changes entries (1)-(9) above, and mark the cycle-3 history row "P11(a) series break".
- Integrator and auditor: take the working-tree numbers from the final rerun, not from this report. The tree moved
  during the cycle: 63.0 / 60.8 at this snapshot.
- STATE.md: add a note that no design may cite a MEASURED src in the safety.z87 chain until issue 2 is ruled.
- User (B-53): budget scope for shipping, sales tax and site-owned instruments remains a user decision. The landed line
  is printed but unscored. Its rate (0.0753) is UNVERIFIED, from a search extract; the Tax Foundation host is not on the
  allow list.

## Open questions

1. P5 condition 3 against P2(a): which rule wins for a MEASURED marking read in the safety.z87 chain (issue 2)?
2. Wear gate config_sha256: confirm that unit_usd and seen are left out of the head-worn row binding (Rule change 9).
3. site_acceptance: should the gate require a field identifying the log as a "certification of hazard assessment"
   (the fourth element of 29 CFR 1910.132(d)(2))? The gate cannot read the document itself.
4. Rule changes 5 and 6 (the subtree summand clause and uncounted-tool gating) go beyond the adopted P11(a) text, though
   both are fail-safe and leave the honest designs unchanged. Does the judge confirm them, or prefer value weighting
   (issue 1) for both?
5. Should the worker's three additions be kept: the z87 spec-not-false check, chain hops in condition 3, and misfiled
   kinds counting as parts? All three are in Rule changes 3 and 4.
