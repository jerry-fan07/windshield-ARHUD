# Cycle 3 item rule-reports: Adopted rule owner items: P3 procedure validate guard, P6 egress-off report, P9 net-benefit report

Fixer report, 2026-12-05. Base HEAD `ee48086` (it differs from the plan's `d8b91be` only in `cycles/c003/runs.json`).
Role: engineer. Expected score effect: 0.0 in both tiers. Measured effect: 0.0. The sim JSON is byte-identical before
and after at 100 and 300 runs.

## Summary

The item adds three things. None of them changes a score.

- **P3 item B.** `procedure.validate()` now rejects any step check-dict key that is a top-level key of
  `assistant/sim/model.yaml` (16 keys today, among them `in_view`). This closes the `value.in_view` bypass of a Rule-3
  constant.
- **P6.** `python3 -m assistant.sim.egress` writes the unscored `egress_off.json`. Tests keep `ai.offline_capable`
  honest.
- **P9.** `python3 -m assistant.sim.net_benefit` writes the unscored `net_benefit_<tier>.json` with break-even
  complacency per mode.

All three reviewer lenses passed the worker's report (acceptance met, quality 4). Of their 52 verdicts, 51 confirmed
and 1 refuted: the THERP paraphrase in a docstring. This fix pass changed the following:

- Corrected the THERP docstring.
- Closed a rule-3 evasion: an extra key on a cloud latency leaf hid its citation.
- Stated the on-site assumptions in `egress_off.json`: voice's speech recogniser is not named in params.
- Added a labelled `--also-offsite` what-if run, so the caveat figures for B-53 come from a committed command.
- Added `n` and `a_threshold` to the P9 backlog flags.
- Made test (c) independent of the LoFi leaf's committed name.
- Removed a duplicate consistency assertion from net-benefit test (5).

pytest results:
- HEAD with the six files overlaid: 456 passed.
- Live working tree: 717 passed, 1 failed. The failure is in another item's file.

Main finding for B-53. With egress off, LoFi misses all three seed-row targets, not only R-AI-5.

| Runs (seed 7) | Recall (R-AI-4, target 0.75) | Before-commit (R-AI-5, target 0.6) | Protected (R-AI-8, target 0.7) |
|---|---|---|---|
| 100 | 0.672 | 0.551 | 0.593 |
| 300 | 0.695 | 0.566 | 0.609 |

These figures assume that the zone check and the phone ASR run on site. Each is unconfirmed:
- If the ASR is a cloud service, before-commit falls to 0.412.
- If the zone check is the cloud VLM, it falls to 0.525.
- Both figures are at 100 runs.

## Files

All paths are under `/home/user/windshield-ARHUD/arglasses/`. No other file was touched.

| File | State | What |
|---|---|---|
| `assistant/procedure.py` | modified, 11 lines added inside `validate()` only (`git diff --stat`: 11 insertions, 0 deletions) | P3 guard: no step check-dict key may be a top-level `model.yaml` key; the key set is read from `model.yaml` on every call |
| `assistant/tests/test_procedure_rules.py` | new, 112 tests | P3 (i) `value.in_view` 1.0 fails load (fixture and a copy of a scored file); (ii) 16 keys x 6 check kinds fail; a key added to `model.yaml` is rejected without code change; (iii) 8 scored and 2 `real/` files load and use no model key |
| `assistant/sim/egress.py` | new | P6 rules 2-3: off-site set, `offline_flag_check`, `on_site_assumptions`, egress-off rerun through `simulate(write=False, params=<copy>)`, optional labelled `what_if` |
| `assistant/tests/test_egress_off.py` | new, 19 tests | P6 (a)-(e), plus prefix and control tests, the extra-key evasion test, the assumptions test, the what-if test, and a drift guard against the simulator's vlm-path channels |
| `assistant/sim/net_benefit.py` | new | P9 (b)-(d): gain and c* per mode on both bases at s 0.25, 0.5, 0.75; severity-weighted shares for c* < 0.1 and c* < 0.3; backlog flags with `n` and `a_threshold` |
| `assistant/tests/test_net_benefit.py` | new, 11 tests | P9 (1)-(8) and an exact severity-weighting and flag-threshold check |

## Claims

Verdict columns: S = sources lens, E = engineering lens, I = integrity lens. "conf" means confirmed. "-" means the lens
gave no verdict on that claim.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | `model.yaml` has 16 top-level keys (f_still, in_view, in_view_display, assoc_err, blur_frac_max, defocus_px_factor, misread_base, ocr_logistic_width_px, barcode_min_ppm, voice_latency_s, asr_ok_in_spec, asr_ok_over_spec, cue_prevention, cue_lead_frac, p_notice, inject_p). `validate()` rejects each one as a check-dict key. No scored or `real/` procedure uses any of them. | `yaml.safe_load(assistant/sim/model.yaml).keys()`; `test_procedure_rules.py` (112 passed); `perception.py:312` is the only check-dict read that falls back to a model constant | conf | conf | conf | none |
| 2 | The `procedure.py` diff touches only `validate()`: 11 lines added. | `git diff -- assistant/procedure.py` | conf | conf | conf | none |
| 3 | Score unchanged: 100 runs, seed 7, LoFi 65.5 / 92.1, HiFi 59.4 / 89.2; 300 runs, LoFi 65.5 / 92.1, HiFi 59.6 / 89.4. Sim JSON byte-identical. | Private runs on a pure HEAD copy and on HEAD plus the six files (worker, all three lenses, and this fixer: `cmp` at 100 runs vs pure HEAD, and at 300 runs vs `eval/sim_*.json` at HEAD) | conf | conf | conf | none |
| 4 | The plan's "HiFi 59.6 / 89.4" is the 300-run figure. At 100 runs HiFi is 59.4 / 89.2. | `eval/scorecard.md` and `eval/history.jsonl` at HEAD; `eval/sim_hifi.json` `summary.runs` 300; `P3.md` | conf | conf | conf | none |
| 5 | P3 no-verify baseline, LoFi (36 verify entries emptied): 65.5 -> 63.2, claimed 92.1 -> 88.1 (all row values under Rule changes). | Worker's `noverify.py`; independent scripts from all three lenses; `P3.md` (6) | conf | conf | conf | none |
| 6 | P3 no-verify baseline, HiFi: 59.4 -> 55.3, claimed 89.2 -> 81.8. | Same as #5 | conf | conf | conf | none |
| 7 | LoFi's off-site set is count, detail and step. The evidence is `latency.vlm.cloud_roundtrip`: its key contains "cloud" and its src cites `data/software-platforms.yaml#anthropic-claude-haiku-5-5`. HiFi's off-site set is empty. Both designs satisfy `offline_capable == (off-site set empty)`. | `designs/lofi/params.yaml:57`, `designs/hifi/params.yaml`; `egress_off.json`; test (a) | conf (caveat: zone) | conf | conf | Caveat now stated in `on_site_assumptions` and measurable with `--also-offsite zone` (Issues left #2) |
| 8 | Egress-off LoFi, 100 runs: recall 0.822 -> 0.672; before-commit 0.717 -> 0.551; protected 0.738 -> 0.593; FA/h 0.97 -> 0.59; asks/h 3.64 -> 4.81. HiFi unchanged at 0.845 / 0.773 / 0.796 / 0.61 / 3.61. Identical to `P6.md`. | `python3 -m assistant.sim.egress --runs 100` (worker, three lenses, and this fixer after the fixes) | conf | conf | conf | Fixer: the B-53 line must name R-AI-4 and R-AI-8 as well (Follow-ups) |
| 9 | Egress-off LoFi, 300 runs: recall 0.819 -> 0.695, before-commit 0.700 -> 0.566, protected 0.725 -> 0.609, FA/h 0.91 -> 0.55, asks/h 3.68 -> 5.11. HiFi unchanged at 0.852 / 0.781 / 0.804 / 0.60 / 3.51. | `--runs 300` (worker, S, E, I, fixer) | conf | conf | conf | none |
| 10 | WL-1:wrong_well_mm has a = 0 on both bases in both tiers, so c* = 0 at every s. It is the only P9 (d) backlog item at 100 runs. | `net_benefit_*.json`, 100 runs. Fixer rerun: LoFi n 41, HiFi n 30; at 300 runs LoFi n 86, HiFi n 96 | conf | conf | conf | `n` now in each flag row |
| 11 | Net benefit, 100 runs, protected basis, c* < 0.3: s 0.5: LoFi 0.016, HiFi 0.016. s 0.75: LoFi 0.146 (7 modes), HiFi 0.057 (3 modes). Before-commit basis at s 0.5: LoFi 0.033, HiFi 0.016. | `net_benefit_*.json`; `P9.md` | conf | conf | conf | none |
| 12 | Net benefit, 300 runs, protected basis, c* < 0.3: s 0.5: LoFi 0.041 (AM-4:tension_skipped_dn with c* 0.233 and a 0.189; WL-1:wrong_well_mm), HiFi 0.016. s 0.75: LoFi 0.187 (9 modes), HiFi 0.041. | `net_benefit_*.json` at 300 runs | conf (marginal) | conf (marginal) | conf | AM-4 is near the line: a 0.189 at n 90 (300 runs) vs a 0.393 at n 28 (100 runs), against `a_threshold` 0.2308. Flag rows now carry `n` and `a_threshold`. |
| 13 | Scorecard identical with and without `egress_off.json` and `net_benefit_*.json` in out_dir. | `test_net_benefit.py` (5); fixer diff of a 100-run scorecard re-scored after both reports ran (identical, and identical to pure HEAD) | conf | conf | conf | none |
| 14 | Nothing in `calc/` or `eval/` mentions net_benefit. `net_benefit.py` uses no RNG and reads only `sim_<tier>.json`. `sim_model_grade()` is unchanged (0.26666). | `test_net_benefit.py` (6), (7); grep | conf | conf | conf | none |
| 15 | THERP, NUREG/CR-1278 p. 19-2 (OSTI purl 5752058, PDF p. 455), is cited for self-check recovery credit. | https://www.osti.gov/servlets/purl/5752058 PDF p. 455: "We take the conservative view that not much, if any, recovery credit should be given for a person checking his own work. Such cases should be handled individually" (S and I read it) | conf | - | conf | none |
| 16 | `net_benefit.py` docstring: THERP "gives no recovery credit for checking one's own work". | Same page as #15 | **refuted** | - | (conf, see Rejected) | **Fixed:** the docstring now quotes the source: takes "the conservative view that not much, if any, recovery credit should be given for a person checking his own work" and says such cases "should be handled individually". |
| 17 | Skitka et al., NASA NCC 2-986, pp. 5-6: aided participants missed 2.44 of 6 unprompted events, unaided 0.18. | https://ntrs.nasa.gov/api/citations/19980048379/downloads/19980048379.pdf p. 6 | conf | (copied from P9.md) | conf | none |
| 18 | Parasuraman & Manzey 2010, doi 10.1177/0018720810376055. | api.crossref.org: Human Factors 52(3):381-410 | conf | conf | conf | none |
| 19 | `model.yaml` `p_notice` src says no self-check detection rate was found. | `assistant/sim/model.yaml` | conf | - | - | none |
| 20 | pytest 453 passed; calc.sources 0 errors, 641 records. | HEAD plus overlay | conf | conf | conf | After the fixes: 456 passed (3 new tests) on HEAD plus overlay. The live tree fails `eval/test_sources.py::test_url_and_placeholders`, which is not this item's file (Issues left #5). |
| 21 | The worker changed only its six owned files. | `git status`; `files_changed` | - | - | conf | Fixer also changed only those six files plus this report |
| 22 | (Fixer, new) An extra non-schema key on a cloud latency leaf no longer hides its citation. | `calc/params.py:67-81` (`_is_leaf_dict`, `_walk`); `test_an_extra_key_on_the_leaf_cannot_hide_its_cloud_citation`. The test fails when `_src_text` is replaced by the old `leaf.src` read (checked). | - | problem raised | - | Fixed (see Fixes made) |
| 23 | (Fixer, new) With voice also off-site, LoFi at 100 runs: recall 0.489, before-commit 0.412, protected 0.412, FA/h 0.59, asks/h 1.74. At 300 runs: 0.481 / 0.409 / 0.410 / 0.62 / 1.57. | `python3 -m assistant.sim.egress --tier lofi --runs {100,300} --also-offsite voice` on HEAD plus overlay. The 100-run figures equal the E and I lens probes. | - | probe | probe | none |
| 24 | (Fixer, new) With zone also off-site, LoFi at 100 runs: recall 0.646, before-commit 0.525, protected 0.569, FA/h 0.11, asks/h 4.77. At 300 runs: 0.665 / 0.537 / 0.581 / 0.10 / 5.11. With voice and zone both off: 0.467 / 0.390 / 0.390 (100 runs) and 0.450 / 0.380 / 0.381 (300 runs). | `--also-offsite zone` and `--also-offsite voice,zone`. The 100-run zone figures equal the S lens probe. | probe | - | - | none |

## Rule changes

The three Rule-changes entries the integrator logs, with their figures. No rule text is changed by this item. No model
constant, requirement, procedure, params or SETTINGS value changed.

- **P3 (3) enforcement** (source: `cycles/c003/rule-review/P3.md` owner item B; CYCLE.md Rule 3 (3)).
  - `procedure.validate()` now rejects any step check-dict key that is a top-level key of `assistant/sim/model.yaml`
    (16 keys today).
  - Private before and after runs (100 runs, seed 7) are identical: LoFi 65.5 / 92.1, HiFi 59.4 / 89.2, sim JSON
    byte-identical.
  - No-verify baseline (100 runs, seed 7, all 36 verify entries emptied in memory):

    | Measure | LoFi | HiFi |
    |---|---|---|
    | Score | 65.5 -> 63.2 | 59.4 -> 55.3 |
    | Claimed | 92.1 -> 88.1 | 89.2 -> 81.8 |
    | R-AI-4 (credit) | 0.822 -> 0.598 (1.0 -> 0.662) | 0.845 -> 0.616 (0.862 -> 0.29) |
    | R-AI-5 (credit) | 0.717 -> 0.587 (1.0 -> 0.967) | 0.773 -> 0.612 (0.829 -> 0.471) |
    | R-AI-6 | 0.97 -> 0.97 | 0.61 -> 0.61 |
    | R-AI-7 | 3.64 -> 0.0 | 3.61 -> 0.0 |
    | R-AI-8 (credit) | 0.738 -> 0.617 (1.0 -> 0.793) | 0.796 -> 0.649 (0.74 -> 0.373) |
    | Confidence (no-verify run) | 0.56 | 0.565 |
    | `ask_probability_matching` recall | 0.604 -> 0.598 | 0.622 -> 0.616 |

  - asks/h per procedure, all falling to 0.0 with no verify:

    | Tier | AM-1 | AM-2 | AM-3 | AM-4 | WL-1 | WL-2 | WL-3 | WL-4 |
    |---|---|---|---|---|---|---|---|---|
    | LoFi | 1.91 | 1.30 | 1.05 | 2.10 | 12.64 | 14.63 | 2.54 | 6.27 |
    | HiFi | 1.49 | 2.53 | 1.75 | 2.91 | 11.11 | 13.21 | 3.67 | 3.23 |

  - Sources: worker's `/tmp/claude-0/s/889169790501/scratchpad/rr/noverify.out`. The engineering and integrity lenses
    reproduced every figure with independent scripts.
- **P6 rules 2-3 report** (source: `cycles/c003/rule-review/P6.md`).
  - New unscored `egress_off.json` from `assistant/sim/egress.py`. Score change: 0.0.
  - Figures are in the Summary table and Claims #8, #9, #23 and #24.
  - The R-AI-3 LoFi line belongs to the requirements-audit item, not this one.
  - Rule 3 (4) audit: `egress.py` adds the constants `CLOUD_RECORD`, `PLATFORM_RECORD`, `VLM_ALWAYS` and `KEYS`. None
    of them feeds a scored metric.
- **P9 report** (source: `cycles/c003/rule-review/P9.md` (b)-(d)).
  - New unscored `net_benefit_<tier>.json` from `assistant/sim/net_benefit.py`. Score change: 0.0 in both tiers.
  - No value of s or c entered `model.yaml`, params or scored code.
  - Rule 3 (4) audit: `S_POINTS`, `C_THRESHOLDS` and `FLAG_*` are sweep points from `P9.md` (c) and (d). None of them
    feeds a scored metric.

## Fixes made

1. **`assistant/sim/net_benefit.py` docstring, THERP (refuted by S).** "gives no recovery credit for checking one's own
   work" became a quote: takes "the conservative view that not much, if any, recovery credit should be given for a
   person checking his own work" and says such cases "should be handled individually" (NUREG/CR-1278 p. 19-2, PDF
   p. 455). The change is text only.
2. **`net_benefit.py` backlog flags (S, E).**
   - Each `backlog_design_items.modes` row now carries `n`, the mode's injected-error count.
   - `backlog_design_items.a_threshold` = c s / ((1 - s) + c s) = 0.2308 is derived from the c* formula by the new
     function `a_threshold()`.
   - The reader can now tell a robust flag (WL-1:wrong_well_mm, a = 0 at n 86) from a marginal one
     (AM-4:tension_skipped_dn, a 0.189 at n 90 against 0.2308).
   - `test_shares_are_severity_weighted_and_name_their_modes` asserts both fields, and that c* < 0.3 exactly when
     a < a_threshold.
3. **`assistant/sim/egress.py`: an extra key no longer hides a cloud citation (E).**
   - The problem: `calc.params._is_leaf_dict` accepts only {v, src, tag, note}. Any other key makes `_walk` split the
     dict into `<name>.v` (the vlm path still sums it) and `<name>.src` (citation in `.v`, `.src` None), and
     `offsite()` read only `leaf.src`.
   - New `_src_text(path, leaf)` also reads the value of a `.src` leaf. Both the `latency.vlm` loop and the `audio`
     loop use it.
   - New test `test_an_extra_key_on_the_leaf_cannot_hide_its_cloud_citation`. I checked that it fails with the old
     read.
4. **`egress.py`: on-site assumptions made visible (E major, I).**
   - Each tier's report gains `on_site_assumptions`. It lists the channels counted as on-site only because rule 2 reads
     nothing else.
   - When voice is not off-site and no `audio.*` leaf cites any `data/software-platforms.yaml` record, it adds: "voice
     counts as on-site because no audio.* leaf names its speech recogniser ...". It does so today for both tiers.
   - New test `test_on_site_assumptions_name_an_unnamed_speech_recogniser`.
   - `offsite()` and its evidence list are unchanged, so test (d)'s `offsite(hifi) == {channels: [], evidence: []}`
     still holds.
5. **`egress.py --also-offsite CH[,CH]` (E, I, S).**
   - The flag adds a `what_if` block per tier, with a note, `also_offsite`, `channels_removed`, `values` and `delta`.
     The block says plainly that it is "not P6.md rule 2".
   - The rule-2 `egress_off` values are unchanged. The block is absent by default.
   - The voice and zone caveat figures for the B-53 line now come from a committed command, not from red-team scratch
     probes.
   - New test `test_what_if_is_labelled_and_only_on_request`.
6. **`assistant/tests/test_egress_off.py` (c) no longer depends on the committed LoFi leaf (E, I).**
   - New fixture `_lofi_with_cloud_leaf()`. It uses the committed `cloud_roundtrip` when that still cites Haiku 5.5, and
     otherwise a stand-in leaf citing it.
   - (c) and its control compare against `vlm_channels(base)`.
   - Only (a) and (b) track the committed files, so a LoFi revision that renames the leaf or changes vendor no longer
     turns (c) red.
7. **`assistant/tests/test_net_benefit.py` (5) (I).** `assert egress.main(["--runs", "2"]) == 0` became a plain call.
   Design consistency is test (a)'s job. The next line still checks that `egress_off.json` was written.
8. **Generic assumption wording.** The first draft said "a channel the simulator times on the fast path is on-site".
   That is wrong for HiFi, whose count and detail run on an on-site vlm path. The wording now says "P6.md rule 2 marks a
   channel off-site only from latency.vlm.* keys and srcs and audio.* srcs, whatever the design text says".

## Rejected review points

- **Integrity lens, verdict "confirmed" on "THERP ... says no recovery credit should be given".** Rejected in favour of
  the sources lens's refutation. The integrity lens's own quote reads "not much, if any". A flat zero overstates a
  hedged source, so the docstring was corrected (Fix 1).
- **Engineering lens, severity "major" for the voice assumption.** The substance is accepted and fixed (Fixes 4 and 5).
  The severity is overstated for two reasons:
  - The assumption is the design's own stated position, not a silent one. `designs/lofi/design.md` "Cloud dependency"
    says "OCR, 2D codes, the task graph and voice still run on the Pi and the phone".
  - Q10 names only on-device options ("on-device Android recogniser or an offline model").

  The gap is that no params leaf pins the engine, so rule 2 cannot check it. The 0.412 figure is a bound for the case
  the design rules out, not the expected value.
- **Engineering lens, optional fix (3) `voice_engine_cited: bool`.** Not adopted in that form. `on_site_assumptions`
  carries the same information as text, and it names the cited record when there is one.
- **Integrity lens, optional evidence entry inside `offsite()`.** Not adopted there. Adding a non-off-site entry to
  `evidence` would conflate evidence for off-site with assumptions for on-site, and would break test (d)'s exact check.
  The note lives in `on_site_assumptions` instead.
- **Integrity lens, widening the cloud-record list (Snap Remote Service Gateway) and scope (`latency.fast`,
  `ai.channels`).** Not done here, because it is a rule change. The record is confirmed: the
  `data/software-platforms.yaml#snap-lens-studio-remote-service-gateway` notes say "The RSG relays OpenAI Realtime and
  Gemini Live over WebSocket with mic audio and camera frames". It is listed under Open questions.
- **Sources lens and integrity lens: "fix inside calc/sources.py or eval/test_sources.py".** Not this item's files
  (Issues left #5).

## Checks

| Command | Where | Result |
|---|---|---|
| `python3 -m pytest -q` | HEAD `ee48086` copy with the six item files overlaid (`/tmp/claude-0/s/889169790501/scratchpad/fx/ov`) | **456 passed** (314 at HEAD plus 142 new) |
| `python3 -m pytest -q` | live working tree | 717 passed, **1 failed**: `eval/test_sources.py::test_url_and_placeholders` (`assert 0.0 == 0.5`). Not this item's file; the E lens traced it to the concurrent `calc/sources.py` edit (grader-measured-ladder). All 142 of this item's tests pass on the live tree. |
| `python3 -m pytest -q` on the three item test files | live working tree | 142 passed (112 + 19 + 11) |
| `python3 -m calc.sources` | overlay | 0 source errors; 641 data records (same as HEAD) |
| `python3 -m calc.sources` | live working tree | 0 source errors; 1 warning; 707 data records (other items' data additions) |
| YAML validation | - | No YAML written by this item |
| Private sim and score, 100 runs, seed 7 | pure HEAD copy (`.../fx/base100`) vs overlay (`.../fx/out100`) | LoFi **65.5 / 92.1**, HiFi **59.4 / 89.2** in both. `cmp` sim_lofi.json and sim_hifi.json identical; scorecard `diff` empty. |
| Private sim and score, 300 runs, seed 7 | overlay (`.../fx/out300`) | LoFi **65.5 / 92.1**, HiFi **59.6 / 89.4**. sim_*.json `cmp`-identical to `eval/sim_*.json` at HEAD. |
| Scorecard with the report files present | `.../fx/out100`: score, then egress and net_benefit, then score again | `diff` empty |
| `python3 -m assistant.sim.egress --runs 100 --also-offsite voice` | overlay | LoFi 0.717 -> 0.551 (rule 2) and 0.412 (what-if voice); HiFi unchanged under rule 2 (what-if voice 0.773 -> 0.630); both tiers consistent |
| `python3 -m assistant.sim.egress --tier lofi --runs {100,300} --also-offsite {zone,voice,voice,zone}` | overlay | Claims #23 and #24 |
| `python3 -m assistant.sim.net_benefit` | after the 100- and 300-run sims | Backlog flags: 100 runs, both tiers: WL-1:wrong_well_mm (a 0, n 41 / 30). 300 runs, LoFi: AM-4:tension_skipped_dn (c* 0.233, a 0.189, n 90) and WL-1:wrong_well_mm (n 86); HiFi: WL-1:wrong_well_mm (n 96). `a_threshold` 0.2308. |
| `git diff --stat -- assistant/procedure.py` | live | 11 insertions, 0 deletions, one hunk in `validate()` |
| `git status` | live | No change under `eval/`, `assistant/procedures/`, `model.yaml`, `run.py`, `perception.py` or `designs/lofi/` from this item |
| Web searches | - | 0 used |

## Issues left

1. **P9 (d) backlog design item: WL-1:wrong_well_mm** (designer, both tiers).
   - a = 0 on both bases in both tiers (n 86 LoFi, 96 HiFi at 300 runs), so c* = 0: any complacency makes the
     assistant worse than an unaided wearer on this mode.
   - Acceptance: after a 300-run sim, `python3 -m assistant.sim.net_benefit` no longer lists WL-1:wrong_well_mm under
     `backlog_design_items`, or the design records why the mode cannot be caught.
2. **LoFi zone check: on site or cloud?** (LoFi designer, lofi-rev1-2 or later).
   - `designs/lofi/design.md` contradicts itself. Q9 calls zone a "zero-shot VLM at 0.2 fps", and option E says
     "Revisit if count or zone must run offline". The "Cloud dependency" section lists only step, count and detail.
   - The simulator times zone on the fast path, and no zone leaf cites a cloud record, so rule 2 counts it on-site.
   - Acceptance: design.md section 1 / Q9 states where the zone check runs. If it is Claude Haiku 5.5, a P6 rule
     question is opened (see Open questions), and the B-53 line uses `--also-offsite zone` (before-commit 0.525 at 100
     runs, 0.537 at 300 runs).
3. **Name the phone ASR engine in LoFi params** (LoFi designer).
   - Add an `audio.*` leaf whose src cites a `data/software-platforms.yaml` record for the recogniser. An on-device
     engine needs a new record. A cloud engine is then caught by rule 2 automatically.
   - Acceptance: `egress_off.json` LoFi `on_site_assumptions` no longer contains "voice counts as on-site because no
     audio.* leaf names its speech recogniser". The same applies to HiFi.
4. **AM-4:tension_skipped_dn (LoFi) is a marginal P9 flag.**
   - Protected a is 0.189 at n 90 (300 runs) and 0.393 at n 28 (100 runs), against `a_threshold` 0.2308.
   - Acceptance: the integrator's 300-run `eval/net_benefit_lofi.json` row is quoted with its `n`, and any backlog item
     made from it says it is within about one standard error of the threshold.
5. **Live-tree red test** (owner of `calc/sources.py` / `eval/test_sources.py`, grader-measured-ladder; integrator to
   route).
   - `eval/test_sources.py::test_url_and_placeholders` expects 0.5 for "UNVERIFIED: forum post" and gets 0.0 under the
     P11(c) change.
   - Acceptance: full `python3 -m pytest -q` green on the integrated tree.

## Follow-ups

- **Integrator, eval runs.** After `assistant.sim.run` into `eval/`, run:
  - `python3 -m assistant.sim.egress --runs 300 --also-offsite voice`
  - `python3 -m assistant.sim.net_benefit`

  Acceptance: `eval/egress_off.json` and `eval/net_benefit_{lofi,hifi}.json` exist, and `eval/scorecard.md` is
  unchanged by them. Note that `--also-offsite voice` adds only the labelled `what_if` block. For the zone figure, run
  `--also-offsite voice,zone` into a private dir, or quote this report.
- **Integrator, STATE.md B-53 line** (proposed text, 300-run figures, the integrator's run count):
  > B-53 egress: LoFi with egress off (count, detail and step removed; eval/egress_off.json, 300 runs, seed 7) misses
  > all three seed-row targets: recall 0.819 -> 0.695 (R-AI-4 target 0.75, credit 0.878), before-commit 0.700 -> 0.566
  > (R-AI-5 target 0.6, credit 0.915), protected 0.725 -> 0.609 (R-AI-8 target 0.7, credit 0.773). FA/h 0.55 and
  > asks/h 5.11 stay within target. This assumes the phone ASR and the zone check run on site. If the ASR is a cloud
  > service, before-commit is 0.409 (`--also-offsite voice`). If the zone check is the cloud VLM, it is 0.537
  > (`--also-offsite zone`). HiFi has no off-site channel and is unchanged.

  At 100 runs the same line reads 0.672 / 0.551 / 0.593 (credits 0.827 / 0.878 / 0.733), voice 0.412, zone 0.525.
  Targets are from `requirements/requirements.yaml` R-AI-4/5/8 (lofi 0.75 / 0.6 / 0.7), unchanged in the working tree;
  credits are from `eval.score.credit`.
- **Engineer, after a rule change adopts it:** extend the off-site detection to `latency.fast.*` and `ai.channels.*`
  srcs, and to relay records (see Open questions). Acceptance: a test where a `latency.vlm` leaf citing
  `data/software-platforms.yaml#snap-lens-studio-remote-service-gateway` is off-site, and a test where a fast-path step
  channel citing an `openai-*` record is off-site, while test (a) still passes on the committed designs.
- **Optional engineering hardening:** `calc.sources` could reject a `{v, src}` dict with non-schema keys, which would
  close the `_walk` split at its root. That is `calc/`, which this item does not own. Acceptance: a params leaf with
  `seen:` beside `v` and `src` is reported as an error.

## Open questions

1. **P6 rule 2 scope (rule question for the next rule review).** Rule 2 reads only `latency.vlm.*` keys and srcs and
   `audio.*` srcs. It misses three cases:
   - a cloud call on the fast path;
   - a cloud record cited only in a note;
   - a relay record such as `snap-lens-studio-remote-service-gateway`, which relays to OpenAI Realtime and Gemini Live.

   Should rule 2 widen to any software-platforms record that relays to a cloud API, and to `latency.fast.*` and
   `ai.channels.*` srcs? Alternatively, should a design declare each channel's site (`ai.channels.<ch>.offsite`)?
2. **Which run count is the check figure?** The plan's check figure "HiFi 59.6 / 89.4" is the 300-run value. The BRIEF's
   100-run private check gives 59.4 / 89.2, both before and after this item. The integrator should compare like with
   like.
3. **Concurrent LoFi params edits.** lofi-rev1-2 owns `designs/lofi/params.yaml` this cycle. Test (a) reads the current
   files and passed on the live tree at the time of this run. If that item renames `cloud_roundtrip` or changes the
   cloud model, (a) and (b) still bind: (c) no longer depends on the leaf's name. If it drops `ai.offline_capable` or
   makes it inconsistent, (a) turns red by design, and that item must fix its params.
