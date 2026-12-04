# Cycle 2 item error-base-rates-mix: Sourced error base rates for the 48 failure modes and the real error-class mix

Side lane, researcher item, fixer pass of 2026-12-04. Owned files: `research/error-base-rates.md` and `data/error-base-rates.yaml`.

## Summary

The worker derived 40 of the 48 per-run base rates from THERP (NUREG/CR-1278 Chapter 20, OSTI scan) and Lange 2023. The other 8 stay `ASSUMED`, each naming the measurement that would replace it. The worker also recounted the class mixes of the aviation, wet-lab-proxy and public video datasets, and measured coverage. All three red-team lenses confirmed the source values. The fixer re-checked every refuted claim and every reported problem in the cached primary files, and all but three framing points held. Fixes made:

- **Coverage.** The coverage shares were overstated. CAP 1367 servicing is not "mostly oil overfill": the overfills are most of 43 engine-oil events out of 222. CAA 2009/05 "not set correctly" means valve, latch and breaker positions. The strict/broad rule was applied unevenly, and "sim modes" counted classes no mode represents. All shares are recomputed: CAA 24–47%, CAP 1367 13–55%, Graeber & Marx 64–94%, Assembly101 0%, FAA 68%, Reece 29–100%.
- **Two mappings.** `final_torque_wrong` is a wrench not re-set, so it is 0.0181, not 0.001. The two label modes are a missing label, so they are 0.00535; per-item wrong content is kept as a variant.
- **Conditions and variants.** The value-setting rate (0.001) is now stated as covering the setting act only, with the Terkola proxy (0.0071) and a what-if. The omission rates carry THERP's "second nature" footnote and procedure-in-use variants. The wrong-well rate is presented as a paper-condition point value with AR-guided (0.083) and 8-channel (0.056) variants. That 0.083 shows the ASK precision rise depends on it.
- **What-if.** F5 was re-run on the current tree, with a sensitivity table and a snapshot record.

The acceptance criteria are still met. There is no score change, because no code reads the file.

## Files

- `arglasses/data/error-base-rates.yaml`: now 68 records; the new one is `whatif-precision-at-sourced-rates-2026-12-04`. Edited records:
  - `nureg-cr-1278-ch20-heps`: new spec `hep_omit_procedure_not_used_second_nature`; srcs and notes for Tables 20-5 and 20-12.
  - `domrate-reece-2016-iv-compounding-errors`: renamed as the wet-lab proxy class mix.
  - `domrate-nakhleh-2011-mislabelling`.
  - `mix-aviation-ukcaa-cap1367-large-aircraft`: 4 servicing ATA specs; notes.
  - `mix-aviation-ukcaa-paper-2009-05`: notes.
  - `mix-aviation-faa-am-02-23-ga-installation`: page count.
  - `mix-captaincook4d-error-tags`: `CONFLICT` with the paper's Table 17; 2 new paper specs.
  - `base-rates-summary`: rewritten.
  - `mix-aviation-derived-vs-graeber-marx`: recomputed.
  - `coverage-sim-error-types-in-real-mixes`: rewritten.
  - 25 `rate-*` records: `per_opportunity_hep` src reworded as a derived mapping.
  - 7 value-setting records: src condition added; 4 of them also get `per_run_rate_domain_proxy`.
  - `rate-am1-final_torque_wrong`.
  - The 9 omission-formula records: `per_run_rate_second_nature` and `per_run_rate_procedure_in_use` added.
  - The 2 label records and the 2 wrong-well records.
  - `rate-wl3-breach_seed`, `rate-am4-tension_low_up` and `rate-wl3-wrong_medium`.
- `arglasses/research/error-base-rates.md`: Summary rewritten (140 words). F1 to F7, Implications and Open questions updated.
- `arglasses/cycles/c002/error-base-rates-mix.md`: this report.

Note: the orchestrator's WIP snapshot commit `4fa69b4` (23:30) captured the YAML part-way through this pass. The working tree holds the final state.

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens. C = confirmed, R = refuted, U = unverifiable, P = a problem raised against it.

| Claim | Source | Verdict per lens | Fix |
|---|---|---|---|
| THERP nominal HEPs (Tables 20-5/6/7/10/12/13) | https://www.osti.gov/servlets/purl/5752058 PDF p. 500-508 | S C, E C, I C | None to the values. Added the Table 20-7 "second nature" value 0.01 (PDF p. 502). Tables 20-5 (per item, ≤ 5 items) and 20-12 (commission only) noted in srcs |
| HEP is a lognormal median; bounds HEP/EF and HEP × EF | THERP p. 6-19/20 (#page=210-211) | S C, E C, I C | Added the authors' "err on the conservative side ... somewhat pessimistic" (PDF p. 211) to F1 and the record |
| Omission per run: 0.0171 / 0.00535 / 0.012 | Tables 20-6, 20-7 | S C, E C (P), I C (P) | Added `per_run_rate_second_nature` (0.0051 / 0.00335 / 0.0100) and `per_run_rate_procedure_in_use` (0.003 / 0.003 / 0.01) to 9 records. F1 states the unaided baseline. Omission total is now 0.044–0.098 |
| Wrong well 0.0048 per act, 0.37 per 96-well step (0.23–0.53) | `data/wetlab-domain.yaml#lange-2023-...error_rate_per_step_paper` | S C (caveats), E C (P), I C (P) | Value kept. "Upper bound" wording replaced: direction unknown, since the class mix biases it up and the 208-step denominator biases it down. Added `per_run_rate_ar_guided` 0.083 and `per_run_rate_8_channel` 0.056. F5 shows the ASK rise depends on it |
| 40 derived, 8 `ASSUMED`; 27 lower, 10 higher, 3 unchanged | derived | S C, E C, I C | Counts re-verified after the fixes: unchanged |
| Expected errors per run (AM-1 0.042 … WL-4 0.048) | derived | S C, E C (P), I C (P) | AM-1 0.042 → 0.059 (final torque), WL-3 0.194 → 0.191, WL-4 0.048 → 0.045 (labels). Sums that include `ASSUMED` modes are tagged `ASSUMED`; `*_derived_only` specs added. "(0 of them ASSUMED)" became "(all derived)" |
| CaptainCook4D 2,574 tags, sha256 52a9c304… | recount of the JSON | S C (P), E C, I C | `error_recordings_n` (220) tagged `CONFLICT`. Added the paper's Table 17 counts: 211 error and 173 normal recordings (#page=51, checked) |
| Assembly101 707 mistakes (paper says 726, `CONFLICT`) | recount of the CSVs | S C, E C, I C | none |
| CAP 1367 counts (n 1,890 …) | caa.co.uk/…/15541 | S C, E C, I C | none to the counts |
| CAP 1367 servicing is "mostly oil overfill", so strict wrong_value | #page=34-35, paras 5.18-5.19 | S R, E P, I P | Checked: engine oil is 43 of 222, and the overfills are most of those 43. Notes rewritten; 4 ATA specs added. Strict share 0.301 → 0.183 |
| CAA 2009/05 counts (3,284 in scope …) | caa.co.uk/…/13757 | S C, E C, I C | none |
| CAA "not set correctly" (747) supports the torque reading and is strict wrong_value | App. 2, #page=47-48 | S R | Checked: it means valve, latch and breaker positions. F4 sentence replaced. Strict share 0.471 → 0.243; sim-modes broad 0.701 → 0.474 (no mode represents a valve position) |
| FAA AM-02/23 counts | faa.gov 0223.pdf p. 6-9 | S C (P), E C, I C | "10 pages" → 14 (pdfinfo) |
| Derived aviation mix 62/14/24% vs observed 60/32/8.5% | derived | S C, E C, I C | Recomputed after the final-torque fix: 55/24/21% |
| In-scope coverage shares | derived | S R, E R, I R | Rewritten (see Fixes made). The sim-modes scope is now class level |
| Private what-if precisions | private run | S C, E C, I C (HiFi stale) | Re-run on the current tree with 9 rate sets; new F5 table plus a sensitivity table; snapshot record added |
| Domain cross-checks (Terkola, Reece, Nakhleh, Trissel, …) | eutils abstracts | S C (P), E C, I C | Nakhleh: errors detected by the lab's checks, so a lower bound (abstract re-read) |
| `data/wetlab-domain.yaml` "Table 20-10/20-12" should be 20-10 item 2 | THERP p. 505 | S C, E C, I C | none (other owner; listed under Issues left) |
| Value setting = Table 20-12 item 9 (0.001) | THERP #page=507, #page=210 | S U | Conditioned: "setting act only" added to 7 srcs (p. 6-19 multiposition switch; commission-only footnote, both checked). `per_run_rate_domain_proxy` 0.0071 (`CONFLICT`) on the 4 vol_* modes. F5 sensitivity: LoFi text 0.249 → 0.272 (proxy), 0.286 (torque what-if) |
| Label = 0.00535 + one Table 20-5 writing error (0.00833) | THERP #page=500 | S R, E P, I P | Checked: Table 20-5 is per item, ≤ 5 items. Base is now 0.00535 (the mode is a missing label); `per_run_rate_incl_wrong_content` is 0.0143 (WL-3, 3 items) and 0.0172 (WL-4, 4 items) |
| `final_torque_wrong` = setting act, 0.001 | record note; am1_wheel.yaml (wrong 150 = seat torque) | E P, I P | 0.0181 = 1 − (1 − 0.0171)(1 − 0.001). Bounds 0.0016–0.26. Setting-only, second-nature and procedure-in-use variants kept |
| AC 43.13-1B para 7-153 "requires" the temperature correction | AC #page=348 (text checked) | S R | Now reads "advises taking the area temperature into consideration ... on large aircraft" |
| EgoPER 213/173 videos, about 991 errors | CVPR PDF p. 3 | S C | none |
| No mode has type wrong_order | `assistant/procedure.py` line 24 | S C | none |
| Hobbs & Williamson 2002 normalised 99 errors by opportunities | crossref (title only) | S U | Marked `UNVERIFIED` in open question 1 |

Tallies: 24 unique claims; my verdicts are 17 confirmed, 5 refuted (fixed), 2 unverifiable (conditioned or marked). Across the lens verdicts: 46 confirmed, 7 refuted, 2 unverifiable.

## Rule changes

none

## Fixes made

1. **CAP 1367 servicing.** The 222 events break down as engine oil 43 (mostly overfills), landing gear 23, oxygen 17 and hydraulics 11 (#page=34-35). Specs and notes added. Engine strict share 0.301 → 0.183; sim-modes 0.131 / 0.548.
2. **CAA 2009/05 "not set correctly".** It is valve, latch and breaker positions (App. 2). Strict share 0.471 → 0.243; sim-modes broad 0.474. The F4 sentence that used it for torque was replaced.
3. **Coverage consistency.**
   - Graeber & Marx strict 0.94 → 0.64 (incorrect installation is broad, like CAA incorrect fit and CAP installation).
   - Reece strict 1.0 → 0.292 (gravimetric deviations include technique).
   - The sim-modes scope is now class level: a class counts only if a mode represents it. Assembly101 0.153 → 0; FAA 1.0 → 0.677; CaptainCook4D broad 0.493 → 0.467.
   - New F7 rows: valve/latch position; attachment/locking feature (4 modes); orientation/connection/position (0 modes).
4. **Value setting.** The "setting act only" condition is in 7 srcs and in F1. `per_run_rate_domain_proxy` 0.0071 is on the 4 pipette modes. The Summary and F4 present 0.001 as the THERP switch-setting mapping, with the proxy 7× higher.
5. **`final_torque_wrong` 0.001 → 0.0181** (wrench not re-set; the omission formula plus the setting slip).
6. **Label modes 0.00833 → 0.00535.** The mode is a missing label. The wrong-content variant is 0.0143 / 0.0172, per item under Table 20-5.
7. **Omission variants.** "Second nature" (Table 20-7 footnote) and procedure-in-use specs are on the 9 omission-formula records, the 2 label records and the final-torque record. F1 states that `per_run_rate` is the unaided baseline. The THERP record has the new 0.01 spec.
8. **Wrong well.**
   - Wording: a paper-condition point value with unknown direction, not an upper bound. It is still the rate to use for unaided work.
   - New variants: AR-guided 0.083 and 8-channel 0.056.
   - The note says that `wrong_well_mm` moves no precision (0.05 leaves every channel unchanged), and that the ASK rise is entirely `wrong_well_tpl`. At the AR-guided rate, ASK is 0.021 / 0.022, below today's 0.028.
9. **Summary sums.** Tagged `ASSUMED` where they include `ASSUMED` modes. Added the `*_derived_only`, omission and type totals. The "(0 of them ASSUMED)" text, which zeroed its own grade, became "(all derived)".
10. **`per_opportunity_hep` srcs.** The 25 that cited a THERP field directly (grade 1.0) now read "derived: THERP value … mapped to this step" (grade 0.5), because the mapping is a judgement.
11. **Small source mismatches.**
    - FAA page count 14.
    - CaptainCook4D 220 vs the paper's 211: tagged `CONFLICT`.
    - Nakhleh counts detected errors, so a lower bound.
    - AC 43.13-1B "advises".
    - Edit distance "4 or more (4–10)"; `wrong_medium` is 10.
    - `breach_seed` names its replacing measurement.
    - The recovery-factor citation now points to the Table 20-5 note (PDF p. 500); zero dependence to the Table 20-7 footnote.
    - Hobbs & Williamson method marked `UNVERIFIED`.
12. **F5 re-run on the 2026-12-04 tree.** The HiFi columns are refreshed: now 0.365 / 0.406 / 0.433 for text / detail / count. The Implications are worded relative to the snapshot. A sensitivity table and the record `whatif-precision-at-sourced-rates-2026-12-04` were added. B-27's "or a lookalike check passes" clause is added to the reading.
13. **Wet lab.** The Reece record is renamed as the wet-lab proxy class mix. F6 is retitled and says that no bench-research class mix with counts exists.
14. **Summary** cut to 140 words (the limit is 150) and its numbers updated. The THERP "conservative" bullet was added to F1.

## Rejected review points

- **Engineering and integrity: present wrong-well as "≤ 0.37" and WL-1 as "≤ 0.79".** Not adopted as a bound. Lange divides by all 208 steps, which include substance and volume changes, so the rate per transfer is higher than 0.0048; that bias runs down, against the class-mix bias that runs up. The sources lens makes the same point. The caveats and both variants (AR-guided, 8-channel) were adopted instead.
- **Sources and engineering: make the per-item writing rate (0.0143 / 0.0172) the base for the label modes.** Kept as the variant `per_run_rate_incl_wrong_content`. The base follows integrity's option A (0.00535), which engineering also offered: the modes are `unlabelled` / `no_label`, a missing label that the detail channel checks for. Open question 10 asks whether the channel checks the label's content.
- **Integrity: keep `final_torque_wrong` at 0.001 and add an "if re-set omitted" spec.** Took engineering's 0.0181 as the base instead, because the record's own mechanism is a re-set not done. 0.001 is kept as `per_run_rate_setting_only`.
- **Engineering: CAP 1367 sim-modes strict = 257/1890 = 0.136, counting wrong location (10).** Used 247/1890 = 0.131. No mode represents a part fitted in the wrong location, so the same class-level rule excludes it.
- **Integrity: "THERP-derived base rates lean high, so precision at base rates leans optimistic", stated without qualification.** Added with a qualifier. The value-setting mapping leaves out the target-value lookup, so for those modes the bias runs the other way. The Terkola proxy is 7× the THERP value.

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/error-base-rates.yaml`: loads; 68 records, 48 `rate-*`.
- `cd arglasses && python3 -m calc.sources`: `0 source errors; 636 data records`. A final re-run gave `0 source errors; 637 data records`. One run in between showed 1 error that was gone on the re-run. It was not in this item's files: another lane was editing `data/lofi-parts.yaml` and `designs/lofi/params.yaml` at the time.
- `cd arglasses && python3 -m pytest -q`: 314 passed in 25.33 s. This item changed no Python.
- Consistency script:
  - all 48 (proc, error_id) pairs in `assistant/procedures/*.yaml` have a record, and `procedure_rate_now` equals `errors[].rate`;
  - 40 `per_run_rate` srcs are derived, and none mentions "assumed";
  - 8 are `ASSUMED`, each naming a measurement;
  - no spec with `tag: null` grades 0 under `calc.sources.src_form_grade`;
  - 27 lower, 10 higher and 3 equal, as before.
- **Primary sources re-read in the cached files** (`/tmp/claude-0/s/889169790501/scratchpad/ebr/`, downloaded by the worker; sha256 values are in the records):
  - CAP 1367: PDF p. 33-34, paras 5.18-5.20.
  - CAA 2009/05: Appendix 2, PDF p. 47-48 (48 pages).
  - THERP: PDF p. 500-502 (Tables 20-5, 20-6, 20-7 and footnotes), p. 507 (Table 20-12 and footnotes), p. 210-211 (multiposition switch; "conservative ... pessimistic").
  - FAA 0223.pdf: 14 pages.
  - CaptainCook4D paper: Table 17 totals 173 / 211 (PDF p. 51).
  - Nakhleh abstract (PMID 21809987).
  - AC 43.13-1B para 7-153 text.
  - Label edit distances recomputed: 1, 17 (full label; 1 on the bolt part), 2, 6, 4, 1, 1, 1, 1, 4, 10, 4.
- **Private what-if.** Script `/tmp/claude-0/s/889169790501/scratchpad/fix_ebr/whatif_fix.py`, output `/tmp/claude-0/s/889169790501/scratchpad/fix_ebr/out100.json`. It runs `simulate(tier, 100, 7, write=False)` with the rates patched in memory and writes no repo file. Recall is identical for every rate set (LoFi 0.822, HiFi 0.863).

  | | LoFi text | LoFi detail | LoFi barcode | LoFi ASK | HiFi text | HiFi detail | HiFi count | HiFi ASK |
  |---|---|---|---|---|---|---|---|---|
  | now | 0.434 | 0.150 | 0.186 | 0.028 | 0.365 | 0.406 | 0.433 | 0.029 |
  | worker rates | 0.233 | 0.032 | 0.132 | 0.047 | 0.195 | 0.114 | 0.405 | 0.044 |
  | sourced (fixer) | 0.249 | 0.027 | 0.132 | 0.048 | 0.208 | 0.097 | 0.405 | 0.045 |
  | vol proxy 0.0071 | 0.272 | 0.027 | 0.132 | 0.049 | 0.228 | 0.097 | 0.405 | 0.046 |
  | vol + torque 0.0071 | 0.286 | 0.027 | 0.132 | 0.049 | 0.238 | 0.097 | 0.405 | 0.046 |
  | wrong-well AR 0.083 | 0.249 | 0.027 | 0.132 | 0.021 | 0.208 | 0.097 | 0.405 | 0.022 |
  | wrong_well_mm 0.05 | 0.249 | 0.027 | 0.132 | 0.048 | 0.208 | 0.097 | 0.405 | 0.045 |
  | second nature | 0.238 | 0.020 | 0.132 | 0.043 | 0.199 | 0.073 | 0.405 | 0.040 |
  | procedure in use | 0.236 | 0.018 | 0.132 | 0.043 | 0.197 | 0.069 | 0.405 | 0.040 |

- **Private sim and score check**, run as `export ARGLASSES_OUT=$(mktemp -d)`, then `python3 -m assistant.sim.run --tier lofi|hifi --runs 100`, then `python3 -m eval.score --quiet`.
  - Scorecard on the current tree: LoFi **66.6** (claimed 92.1, evidence 54.5%); HiFi **60.7** (claimed 89.6, evidence 51.3%).
  - This item cannot move the score: a grep found no Python or eval code that reads `data/error-base-rates.yaml`.
- `git status`: only `data/error-base-rates.yaml`, `research/error-base-rates.md` and this report changed. No web searches were used (budget 4).

## Issues left

1. **Wire the rates into the simulator** (engineer; files owned by other lanes). Point each `errors[].rate` in `assistant/procedures/*.yaml` at `data/error-base-rates.yaml#rate-<proc>-<id>.per_run_rate` (or load it in `run.py`), and update `BASE_RATE_SRC`. Acceptance: BASE_RATE_SRC no longer says every rate is `ASSUMED`; `eval/sim_*.json` is re-run on the integrated tree with both rate sets; and the per-channel precision delta is reported next to F5.
2. **Rates for the 28 modes of the two real SOPs** (researcher). `assistant/procedures/real/ac43_cable_rigging.yaml` has 12 modes and `cdc_rtpcr_setup.yaml` has 16, all with bare rates. Acceptance: `rate-ac43cable-*` and `rate-cdcrtpcr-*` records with `per_run_rate {v, src}` for all 28, at least 14 derived with the F1 mappings, and `calc.sources` at 0 errors.
3. **wrong_order modes** (engineer). Add at least 3 (the WL-1 master-mix order; a reassembly order step in AM-1 or AM-3) with an engine check. Acceptance: at least 3 modes of type wrong_order, recall reported for them, and CaptainCook4D sim-modes strict coverage rising from 0.308 to at least 0.617 in `coverage-sim-error-types-in-real-mixes`.
4. **Orientation or connection mode** (engineer). For example, a reversed part in AM-3 or swapped cables in AM-4. Acceptance: at least 1 mode represents orientation or connection; FAA sim-modes coverage 0.677 → 1.0; Assembly101 0 → 0.153 (wrong position).
5. **Measurements for the 8 `ASSUMED` modes** (test plan). Trypsin timing over at least 50 passages; video-coded BSC breaches over at least 50 sessions; pH logs from at least 100 preparations; hangar tool, FOD, close-up and filter-change audits over at least 200 jobs. Acceptance: each of the 8 `rate-*` records names a test-plan item ID in its src.
6. **Value-setting measurement** (test plan). A connected-pipette set-volume log over at least 1,000 transfers, and a torque-wrench log over at least 200 jobs. Acceptance: the 8 value-setting `per_run_rate` srcs cite `MEASURED:` logs, and the `CONFLICT` with Terkola is resolved.
7. **B-27 alert policy at sourced rates** (engineer). No text, barcode or detail channel reaches 0.75 (LoFi text 0.25–0.29, detail 0.03). Acceptance: spoken-alert precision at sourced base rates is at least 0.75 in both tiers via a lookalike check or a deterministic confirmation, with the recall cost reported.
8. **Other owners.** In `data/wetlab-domain.yaml#nureg-cr-1278-therp`, set the tag to verified with the OSTI URL and fix the "Table 20-10/20-12" citation to 20-10 item 2. `data/aviation-mx-domain.yaml#ukcaa-cap1367` should cite `mix-aviation-ukcaa-cap1367-large-aircraft`. Acceptance: both records changed and `calc.sources` at 0 errors.

## Follow-ups

- Engineer: an unscored real-mix-weighted recall in `eval/sim_*.json`. Weight per-type recall by the F7 shares (CaptainCook4D, CAA 2009/05). Acceptance: `recall_real_mix_weighted` with its src pointing at `coverage-sim-error-types-in-real-mixes`.
- Integrator: re-run the what-if (`whatif_fix.py` pattern) on the integrated tree and refresh `whatif-precision-at-sourced-rates-2026-12-04`, or supersede it once issue 1 lands.
- Researcher: read Hobbs & Williamson 2002 (needs www.tandfonline.com past its Cloudflare challenge) to replace the THERP transfer for the AM-* modes.

## Open questions

1. Hobbs & Williamson 2002: did it normalise errors by opportunities (`UNVERIFIED`)? The paper is paywalled behind a Cloudflare challenge on www.tandfonline.com.
2. Lange 2023 class split and transfer count. The author's per-participant sheets would give a misplacement-only rate per transfer.
3. Are any of the 8 procedures "second nature" for the intended users (Table 20-7 footnote)? The answer moves the omission total between 0.044 and 0.098. Ask at least 10 technicians per domain.
4. Does the detail channel check label content or only presence? Content would mean the label modes use 0.0143 / 0.0172.
5. Is the label-ambiguity line (≤ 2 characters, which decides 0.01 vs 0.003 for 12 modes) right? A bench mis-pick study by label distance would settle it.
6. Conflicts to settle:
   - Assembly101: 707 mistakes in the files vs 726 in the paper.
   - CaptainCook4D: 220 error recordings in the JSON vs 211 in the paper.
   - CAP 1367: categories sum to 1,896 vs the stated 1,890.
   - FAA AM-02/23: 288 vs a printed 290.
   - Reece: 15,843 doses in the abstract vs 51,037 reported from Hedlund 2017.
7. HoloAssist per-class counts (hosts hl2data.z5.web.core.windows.net and us.aws.cdn.hf.co were refused). EgoPER per-type counts need `annotation.json`, released on e-mail request.
8. HEART primary sources (Williams 1988; HSE RR679 on www.hse.gov.uk) were not reachable. HEART is not used in any rate.
