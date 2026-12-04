# Cycle 2 item real-sop-task-graphs: Author two real public SOPs into task graphs (CDC rRT-PCR plate setup; AC 43.13-1B cable tension, turnbuckle safetying and cotter pins) and list what the format cannot express

Role: engineer (side lane). Fixer pass on 2026-12-04 after three red-team lenses (sources, engineering, integrity).

## Summary

Two public SOPs are task graphs in `assistant/procedures/real/`. `CDC-RTPCR` has 25 steps and 16 error modes, from the
CDC 2019-nCoV rRT-PCR IFU Rev 08. `AC43-CABLE` has 18 steps and 12 error modes, from FAA AC 43.13-1B ch. 7, with Beech
1900D AMM 27-30-02 values as summarized in NTSB AAR-04/01. Both load with `assistant.procedure.load`, and
`load_all()` still returns 8, so no score moves. The README lists 18 format and engine gaps (G1-G18), each with an
SOP quote and the change it needs.

The fixer confirmed every major red-team finding against the primary PDFs and fixed it:

- The NTSB page offset is +12, not +11. About 30 printed-page citations were corrected, and a new test checks every
  printed/PDF pair (NTSB +12, IFU +1). Run against the pre-fix file, the test flags all 17 bad pairs.
- The Air Midwest causal gloss was wrong and has been rewritten.
- The CDC-vs-WL-1 recall explanation was wrong. The gap comes from the authored verify gates, not from sensing.
- The tension check would alert on the AMM's own example of acceptable work. This is now documented as gap G6, with a
  test.
- The README now compares the results with the R-AI targets.

The private sim was rerun on a fixed code state (commit 6586481 plus this item's files). LoFi results: CDC
0.914/0.710 and AC43 0.710/0.457. HiFi results: CDC 0.882/0.708 and AC43 0.766/0.655. The full suite passes (314),
and calc.sources reports 0 errors.

## Files

- `/home/user/windshield-ARHUD/arglasses/assistant/procedures/real/cdc_rtpcr_setup.yaml` (CDC-RTPCR)
- `/home/user/windshield-ARHUD/arglasses/assistant/procedures/real/ac43_cable_rigging.yaml` (AC43-CABLE)
- `/home/user/windshield-ARHUD/arglasses/assistant/procedures/real/README.md` (conventions, gap list G1-G18, private sim)
- `/home/user/windshield-ARHUD/arglasses/assistant/tests/test_real_procedures.py`: 19 tests, plus the `private_sim`
  helper. `python3 -m assistant.tests.test_real_procedures` prints the README table.

Two orchestrator WIP snapshot commits (6586481, 8126854) captured these files at intermediate states. The final state
is the working tree at the end of this pass.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity (c = confirmed, r = refuted, u = unverifiable, - = not
assessed). "Fixer" is the fixer's own check against the PDFs: IFU https://www.fda.gov/media/134922/download, AC
https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf, NTSB
https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf.

| # | Claim | Source | S | E | I | Fixer / fix |
|---|---|---|---|---|---|---|
| 1 | N = n + 1 for n = 1-14; Figure 2 has 12 reactions per primer/probe set, so N = 13 | IFU p.17 (PDF 18) step 5; Figure 2 p.19 (PDF 20) | c | c | c | confirmed; the reading of n per set stays flagged as an interpretation |
| 2 | TaqPath per-reaction volumes 8.5 / 1.5 / 5.0 uL (15 uL per tube), template 5 uL; x13 = 110.5 / 19.5 / 65.0 | IFU p.17 (PDF 18) table; p.8 (PDF 9) | c | c | c | confirmed. Step 7 is on p.18 (PDF 19), not p.17; the comment now reads "TaqPath table, p.17 (PDF 18); step 7, p.18 (PDF 19)" |
| 3 | Labels 2019-nCoV_N1, 2019-nCoV_N2, RP; N1/N2 differ by one character | IFU p.6 (PDF 7) | c | c | c | confirmed |
| 4 | Figure 1 is 3 x 12 = 36 master-mix wells; NTC 3, samples 30, nCoVPC 3 | IFU pp.18-19 (PDF 19-20) | c | c | c | confirmed |
| 5 | The IFU cautions (one-way workflow, separate areas, tips, gloves, cold block, covered tubes, "Do not vortex") are used as error modes | IFU p.11, p.14, p.18 step 7, p.19 | c | r | c | refuted as worded. Those cautions are README gaps G8, G9, G11 and G12; only decon_skipped and ntc_uncapped come from cautions. The files were already correct, and the README states it |
| 6 | Pipette tolerances ASSUMED, sized like the ISO 8655-2 MPE (record UNVERIFIED) | data/wetlab-domain.yaml#iso-8655-2-pipette-mpe | c | c | c | confirmed |
| 7 | 10-32 shear nut 12-15 in-lb (13.5 +/- 1.5); bolt size ASSUMED | AC Table 7-1, p.7-9 (PDF 321) | c | c | c | confirmed |
| 8 | AC 7-153: temperature of the immediate area, average 2-3 temperature readings; tension delegated to the manufacturer | AC 7-153, p.7-39 (PDF 348) | c | c | c | confirmed |
| 9 | 1900D AMM Tc = 66 +/- 8 lb; "the graph value at 55 F is 61 +/- 8 lb" | NTSB fn 14-15 p.6 (PDF 18); step o p.25 (PDF 37) | c | c | r | 66 +/- 8 confirmed. The 61 lb is "the mechanic stated that he plotted 55 F on the graph" (fn 14), and the graph is not reproduced. Reworded in the yaml, README and test comment. Pages corrected from p.7 and p.26 to p.6 and p.25 |
| 10 | Travel up 20 / down 14 deg +1/-0; repeat the whole rigging if not met | NTSB p.26 (PDF 38) step aa; AC 7-149j | c | c | c | confirmed; printed page corrected from p.27 to p.26 |
| 11 | About 7 deg nose-down travel on the accident airplane (injected travel_dn value) | data/aviation-mx-domain.yaml#accident-air-midwest-5481; NTSB finding 5, p.128 (PDF 140) | c | c | c | confirmed |
| 12 | One ANU and one AND turnbuckle, so lock-clip count 2 | NTSB p.17 (PDF 29); AMM r | c | c | c | confirmed; page corrected from p.18 to p.17 |
| 13 | At most three threads exposed; witness hole where fitted | AC 7-165..7-167, p.7-41 (PDF 349); 7-179 | c | c | c | confirmed |
| 14 | 1/8 in cable uses a 1/4-28 thread, so the pitch is 0.907 mm | AC Table 7-9, p.7-47 (PDF 354) | c | c | c | confirmed |
| 15 | Do not reuse cotter pins; the prong must not exceed the bolt diameter | AC 7-38 (PDF 318); 7-127 NOTE (PDF 335) | c | c | c | confirmed |
| 16 | AC defines no RII; the operator's manual made elevator rigging an RII | AC full text; NTSB fn 16 p.6 (PDF 18) | c | c | c | confirmed. "required inspection" occurs once (par 5-93, p.5-43, PDF 260, ultrasonic "required inspection sensitivity"), so the wording is now "no 'required inspection item'". Page corrected from p.7 to p.6 |
| 17 | No stand-alone tension procedure; AMM steps skipped | NTSB p.8 (PDF 20); pp.22-23 (PDF 34-35) | c | c | c | confirmed; pages corrected from p.9 and "p.23, PDF 34" |
| 18 | Every rate and severity ASSUMED | files | c | c | c | confirmed |
| 19 | Private sim LoFi: CDC 0.914/0.708, 0.28, 13.84; AC43 0.710/0.457, 0.31, 1.82; WL-1 0.769/0.662; AM-4 0.617/0.580 | worker script | c | c | c | reproduced. After the vol_pp_n1 severity change (3), CDC before-commit is 0.710 |
| 20 | Private sim HiFi: CDC 0.896/0.750, 0.27, 11.23; AC43 0.774/0.647, 0.03, 2.06 | worker script | c | c | c | reproduced on the reviewers' tree, then superseded by committed HiFi design edits. Now CDC 0.882/0.708, 0.18, 10.97 and AC43 0.766/0.655, 0.05, 1.95 |
| 21 | CDC wrong_well_tpl before-commit 0; wrong_well_mm 0.21 / 0.27; well_alerts false in both designs | per-mode output; designs/*/params.yaml | c | c | c | confirmed; wrong_well_mm HiFi is now 0.22 |
| 22 | AC skipped-step modes before-commit 11-29% LoFi, 43-65% HiFi; inspection gate open by the deadline 34-36% / 70-76%; LoFi ASR rated 75 dBA | worker diagnostic (not kept) | u | c | u | The per-mode figures are reproduced (HiFi now 42-63%). The diagnostic is labelled unverified, with the engineering reviewer's independent 32-35% / 70-72%. The ASR wording now cites audio.asr_noise_dba (63.8 at 6586481; 75 in cycle 1) and asr_ok_over_spec 0.5 |
| 23 | pytest green; calc.sources 0 errors; both load; load_all() = 8 | commands | c | c | c | confirmed again: 314 passed; 0 source errors (635 records); load_all() = 8 |
| 24 | ac43 header: "PDF = printed + 11" | NTSB page headers | r | r | r | refuted: PDF 16 prints 4, PDF 37 prints 25, PDF 140 prints 128, so the offset is +12. Every pair was corrected, and a test was added |
| 25 | rig_mech_skipped comment: skipping step g caused the 7 deg restriction | NTSB p.97 (PDF 109), p.100 (PDF 112), findings 4-5 | r | r | r | refuted and rewritten. The turnbuckle (and possibly other) adjustments caused it. The skipped step NTSB says "would have likely alerted" them is old u (FDR calibration), which is revised z, in rig_remaining |
| 26 | ac43 header: the AMM procedure is "reproduced in" section 1.6.3.3 | NTSB p.23 (PDF 35) | r | - | - | refuted ("summarized below and presented in its entirety in appendix D"); reworded |
| 27 | "66 is right only near the graph's reference temperature" | NTSB fn 14-15 | u | - | r | an inference NTSB does not state. Replaced with "the excerpt does not say ... how step o's band and step p's graph combine (ASSUMED: Figure 203 replaces 66)" |
| 28 | README: "CDC gets higher recall than WL-1 because most of its modes are label and pipette-window reads" | reviewer decomposition | - | - | r | refuted and reproduced by the fixer on 6586481. With no verify lists, CDC vs WL-1 recall is 0.448 vs 0.434 (LoFi) and 0.452 vs 0.446 (HiFi), with asks/h 0. The gap is the authored gates (CDC 15/16 modes gated, WL-1 6/9) |
| 29 | Documents current: IFU Rev 08 (03/07/2023); AC 43.13-1B chg 1 active | FDA EUA list; faa.gov | c | - | - | confirmed. The fixer fetched the FDA molecular EUA list on 2026-12-04, and it shows "03/07/2023 ... CDC 2019-nCoV Real-Time RT-PCR Diagnostic Panel". The CDC 07/21/2021 withdrawal alert is from search extracts only (the CDC page answered 404), so it is marked UNVERIFIED in the yaml and README |

## Rule changes

None. No requirement, weight or `assistant/sim/model.yaml` constant was touched. The real procedures are outside
`load_all()`, so no score changes.

## Fixes made

ac43_cable_rigging.yaml:
- Header: NTSB "PDF = printed + 12" with header evidence. "summarized in ... section 1.6.3.3, pp.23-26 (PDF 35-38);
  full text in appendix D". The `source:` key was updated to match.
- Every NTSB printed page was corrected: p.9 to 8; p.25 to 24; p.26 to 25; p.27 to 26; p.18 to 17; p.5 to 4; p.7 to
  6; p.21 fn 31 to p.20 fn 31, PDF 32. "p.23, PDF 34" became pp.22-23, PDF 34-35, or p.23, PDF 35 for step n.
  Missing PDF numbers were added so that the new test checks them.
- The rig_mech_skipped comment was rewritten to the NTSB mechanism (p.97, PDF 109; p.100, PDF 112; finding 5). The
  rig_remaining and rig_remaining_skipped comments now name old step u (revised z) as the step that "would have likely
  alerted" them.
- rig_mech now covers AMM d-i (was d-j, which double-counted step j with pushrod_nut).
- Torque rule: the AC 7-40f NOTE (p.7-7, PDF 319) is cited as the castle-nut rule, with 7-124g(1) labelled as the
  same rule for safety-wire holes. Changed in the pushrod_nut comment, wrong_src and the nut_torque_wrong comment and
  note.
- tension_avg:
  - The comment now quotes AMM step o's example (57 / 75, Tc 66 acceptable) and gives the 61 lb as the mechanic's
    stated reading.
  - The fixed band plus graph is marked as not reconciled (ASSUMED: Figure 203 replaces it).
  - sense_src now says the value is Tc as stated or written, and that a tensiometer camera read gives one cable (G6).
- travel_up and travel_dn tol_src now name AC 7-149j (no tolerance) and then the AMM band. They also state that the
  closed band is held exactly, and the comment notes that the pre-cue shows the midpoint (G14).
- Gap cross-references were corrected: threads G15 to G14; lock clips G14 to G13.
- AC RII search wording: "no 'required inspection item' ...; 'required inspection' occurs once (par 5-93, p.5-43,
  PDF 260)".
- lock_clips sense_src now says the 5 mm is copied from am4_rigging.yaml, is not the clip, and is to be replaced from
  the MS21256 drawing; the README notes that the `unsafetied` 1.00 rests on it.
- tb_install comment: the Air Midwest misrig was a length difference between the ANU and AND turnbuckles (NTSB p.97,
  PDF 109; p.37, PDF 49), seen by the AMM's z and aa, and modelled as travel_dn_short.
- Header conventions: gates fire only when a confirming signal reaches the commit step; count and detail reads do not
  confirm (engine.py docstring, G18). An AUTHORING note says the verify lists are added for the engine.

cdc_rtpcr_setup.yaml:
- Status line: still on FDA's EUA list (rev 03/07/2023, fetched). CDC withdrawal after 2021-12-31 marked UNVERIFIED.
  The file is a public example, not a current method.
- Conventions: the confirming-signal condition on gates. AUTHORING note: mm_set_vol, tpl_set_vol and all 18 verify
  entries are not IFU text, and a B-10 extraction should be scored without them.
- PPE quote (IFU p.11, PDF 12) added as a G11 standing condition, with Z87.1 (CYCLE.md rule 5).
- Step 7 page: "TaqPath table, p.17 (PDF 18); step 7, p.18 (PDF 19)".
- Wrong-object commit comment: the citation of use-cases.md "Component omitted" was replaced. The comment now states
  the departure from the WL-1 "Wrong primer/probe tube picked" row (commit "aspirate from the tube"), and that the file
  matches wl1_qpcr.yaml (commit dispense_mm) for comparability. The self_end variant numbers are in the README.
- Volume-slip severities were made consistent with the file's scale (all ASSUMED):
  - Water slip: 93.0 uL per tube against 180 uL per row; the tube runs dry, so severity 2.
  - Enzyme slip: 135.0 uL against 180 uL; also severity 2.
  - Primer/probe slip: 177.0 uL, with N1 at 1/13 strength. The nCoVPC passes at any Ct below 40.00 (p.34, PDF 35),
    so the slip can be silent: vol_pp_n1 goes from severity 2 to 3.
  - A test checks the tube arithmetic.

README.md:
- NTSB pages fixed; the appendix D wording; the reading cell for 66 lb and 61 lb rewritten.
- Commit-point departure and gate condition stated; AUTHORING bullet added.
- G6: adds the step o example and its acceptance test. G11: adds PPE. G14: rewritten, since the bands are exact and the
  cost is the pre-cue. G18: adds the structural cause (count and detail reads do not confirm) and the engine change.
- Private sim:
  - The code is now in the repo (`private_sim`). The reproducible code state is named (6586481 plus item files), along
    with working-tree drift (AM-4 only) and the worker's earlier HiFi figures.
  - Added a comparison with the R-AI-4, R-AI-5, R-AI-6 and R-AI-7 targets.
  - The CDC-vs-WL-1 explanation was corrected (gates, with the ungated numbers), and the self_end commit variant
    (0.689 / 0.680) was added.
  - The ASR wording now cites the parameter and model constant. The diagnostic figures are marked unverified.
  - Added a note that the unsafetied figure is an artefact of the assumed geometry.
- Open questions: CDC alert 404, NTSB appendix D not read, MS21256 drawing, and the use-cases.md AM-4 label.

test_real_procedures.py (14 tests before this pass, 19 now):
- CITES was tightened to IFU or AC paragraph/table/page, or ASSUMED. AMM or NTSB alone no longer passes.
- New `test_printed_and_pdf_page_numbers_agree` covers the AC yaml, the README (NTSB +12) and the CDC yaml (IFU +1).
- New `test_gap_g6_single_cable_readings_alert_on_compliant_work` and
  `test_engine_holds_the_amm_travel_band_exactly`.
- Tube-total assertions were added to the volume test.
- The 61 lb comment now reads "the mechanic's stated reading".
- `private_sim` plus a `__main__` table printer; the smoke test uses it.

## Rejected review points

- **Integrity lens: add a `tb_unequal` detail error on tb_install, citing "NTSB p.97: AND turnbuckle 7.30 in vs ANU
  5.54 in".** Rejected as framed. Those are the overall lengths of two different turnbuckles, the ANU and the AND (NTSB
  p.97, PDF 109; p.37, PDF 49). AC 7-166's "an equal amount" rule concerns the two terminals inside one barrel. As
  found, the AND had one thread visible and the ANU none, both within 7-166/7-179, so a per-barrel equal-engagement
  check would not have seen the Air Midwest misrig. A comment at tb_install now records the real mechanism and where
  the AMM catches it (z, aa). travel_dn_short already models the downstream effect. No new error mode, so the sim set
  is unchanged.
- **Engineering lens: "pdftotext of the full AC: 0 hits for 'required inspection'".** Wrong. After joining hyphenated
  line breaks, there is one hit ("required inspec-/tion sensitivity", par 5-93, p.5-43, PDF 260). The sources lens was
  right, and the yaml now says so.
- **Engineering lens: the proposed severity-2 wording for vol_pp_n1 and vol_enzyme ("a 13x short primer/probe or
  enzyme volume is expected to fail that marker's nCoVPC").** Not adopted for primer/probe: no source says the nCoVPC
  fails, and its acceptance is any Ct below 40.00 (IFU p.34, PDF 35). vol_pp_n1 is now severity 3. Water and enzyme
  stay at severity 2, on the visible tube shortfall, which is arithmetic from the file's own volumes.
- **Engineering lens: lock clips are "a sub-2 mm feature".** That number has no source, so it was not written in. The
  text says "a smaller feature", and the MS21256 drawing is named as the replacement.
- **Sources lens: cite "75 at HEAD, 63.8 in the pending LoFi edit".** Overtaken: HEAD (6586481, 8126854) now holds 63.8.
  The README cites 63.8 at 6586481 and 75 in the cycle-1 design.
- **Integrity lens: switch the wrong-object commits to self_end.** The documented alternative was taken instead. The
  file keeps dispense_mm, matching wl1_qpcr.yaml, so the real and illustrative procedures stay comparable. The comment
  and README state the departure from use-cases.md and its cost (before-commit 0.689 / 0.680 instead of
  0.710 / 0.708).

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))"` on both real YAML files: ok.
- `assistant.procedure.load`: CDC-RTPCR 25 steps / 16 errors; AC43-CABLE 18 / 12. `load_all()` returns 8.
- `python3 -m calc.sources`: 0 source errors; 635 data records. It scans data/*.yaml only; the data references inside
  the procedure files were checked by hand.
- `python3 -m pytest -q -p no:cacheprovider`: 314 passed (19 in test_real_procedures.py).
- Regression check of the new page test against the 6586481 versions of the files: 17 of 17 NTSB pairs flagged in the
  old AC file, 0 of 49 IFU pairs in the old CDC file.
- Private sim (`python3 -m assistant.tests.test_real_procedures`; seed 7, 100 runs per procedure and design,
  read-only run_once/score_run, run from a `git archive` copy of 6586481 plus this item's files in the scratchpad;
  nothing written to eval/):

| Design | Procedure | Recall | Before commit | FA/h | Asks/h |
|---|---|---|---|---|---|
| LoFi | CDC-RTPCR | 0.914 | 0.710 | 0.28 | 13.84 |
| LoFi | WL-1 | 0.769 | 0.662 | 0.37 | 12.64 |
| LoFi | AC43-CABLE | 0.710 | 0.457 | 0.31 | 1.82 |
| LoFi | AM-4 | 0.617 | 0.580 | 0.17 | 1.21 |
| HiFi | CDC-RTPCR | 0.882 | 0.708 | 0.18 | 10.97 |
| HiFi | WL-1 | 0.757 | 0.661 | 0.33 | 11.02 |
| HiFi | AC43-CABLE | 0.766 | 0.655 | 0.05 | 1.95 |
| HiFi | AM-4 | 0.757 | 0.633 | 0.00 | 2.44 |

  - The same run on the live working tree gave identical CDC, WL-1 and AC43 rows. AM-4 differed (LoFi
    0.734 / 0.580 / 0.17 / 1.77; HiFi asks/h 2.53) from concurrent sim edits by other items.
  - Decomposition with every verify list emptied: CDC 0.448 / WL-1 0.434 (LoFi) and 0.452 / 0.446 (HiFi); AC43 0.250
    / 0.283; asks/h 0.
  - self_end variant for the four CDC wrong-object modes: before-commit 0.689 (LoFi) and 0.680 (HiFi).
- Per-mode highlights:
  - CDC wrong_well_tpl before-commit 0.00 / 0.00; wrong_well_mm 0.21 / 0.22.
  - AC43 skipped steps (rig_mech, rig_remaining, travel): LoFi 0.29 / 0.11 / 0.24; HiFi 0.42 / 0.50 / 0.63.
  - tension_skipped: LoFi recall 0.92 but before-commit 0.24.
  - no_cotter 0.41 / 0.76; unsafetied 1.00 / 0.93.
  - Feature sizes on the camera: about 70 px/deg in both designs, so the 1.6 mm cotter at 500 mm is 12.8-12.9 px and
    the 5 mm clip feature about 40 px.
- Against the targets (scored over all 8 procedures, so indicative only):
  - CDC misses R-AI-7 asks/h in both tiers.
  - AC43 misses R-AI-5 in both tiers and R-AI-4 in LoFi.
  - Both real procedures miss the HiFi R-AI-4 (0.9) and R-AI-5 (0.85) targets.
  - FA/h meets R-AI-6 everywhere.

## Issues left

1. **Engine gap G18: late gates open only on voice "next".** The work is to let count and detail observations confirm
   a step start, or let a hold step's gate fire on a time or session-end trigger (owner: assistant/engine.py).
   Acceptance: in `private_sim` on AC43 LoFi, before-commit is at least 0.5 for rig_mech_skipped,
   rig_remaining_skipped and travel_skipped, and at least 0.6 for tension_skipped. FA/h stays at or below 2.
2. **Gap G6: mean of named readings, and a table or graph by temperature.** Acceptance:
   `test_gap_g6_single_cable_readings_alert_on_compliant_work` is inverted (T up 57 and T down 75 raise no alert,
   Tc 66 is computed), and the tension check uses a sourced Figure 203 table.
3. **Gaps G2 and G10: plate-map content, and a commit on an event inside a step.** Acceptance: CDC wrong_well_tpl
   before-commit above 0 in `private_sim` with well_alerts on, and a test where a template in an NTC well alerts.
4. **Gap G14: value.min and value.max, with the pre-cue showing the range.** Acceptance: travel_dn is encoded as min
   14, max 15, and the CUE text reads "14-15" instead of 14.5.
5. **use-cases.md AM-4 mislabel (owner: requirements).** Relabel "Steps skipped across a shift handover (Air Midwest
   5481 pattern)" as steps skipped by the mechanic's and QA inspector's decision without authorization, citing NTSB
   pp.22-23 (PDF 34-35) and p.100 (PDF 112). Acceptance: the row cites NTSB, and the handover pattern, if kept, is a
   separate row.
6. **CDC asks/h above R-AI-7 (13.84 LoFi, 10.97 HiFi).** Decide whether the 18 authored verify gates should be
   pruned, or the ASK policy raised to severity 3, for real SOPs. Acceptance: CDC asks/h at or below 10 (LoFi) with
   before-commit at or above 0.6 in `private_sim`.
7. **Sourced geometry and current data.** Use the MS21256 clip drawing (lock_clips size_mm), the current Textron AMM
   27-30-02 (cable size, pushrod hardware, Figure 203) and NTSB appendix D. Acceptance: the ASSUMED sense_src and src
   entries for these are replaced by sourced values, and the tests still pass.
8. **Rerun the private sim after the cycle-2 items land.** Acceptance: the README table carries the landed commit id
   and matches `python3 -m assistant.tests.test_real_procedures`.

## Follow-ups

- B-10: score LLM-drafted task graphs of the same two SOPs against these files step by step, excluding the AUTHORING
  parts (mm_set_vol, tpl_set_vol and the verify lists).
- Gaps G1 and G7: per-sample repeats and per-instance checks (ANU and AND, both elevators), with one ASK per missing
  instance.
- Gap G3: computed quantities. `expected: {expr: "N*8.5"}`, with n set at run start; a test at n = 12 gives 110.5.
- Optional: keep the gate-open-by-deadline diagnostic as code beside `private_sim`, so the G18 figures become
  reproducible.

## Open questions

- IFU p.17: is n counted per primer/probe set (N = 13) or across all wells, and is the reagent order mandatory? The
  lab's SOP or CDC would settle both.
- CDC 07/21/2021 lab alert (www.cdc.gov/locs/2021/...): the page answered 404, and the withdrawal wording rests on
  search extracts. An archived copy would settle it.
- AC 7-167 gives no witness-hole pass/fail criterion; the turnbuckle maker's data would.
- The 1900D cable size, the pushrod hardware, Figure 203 and the current AMM revision are not in the NTSB excerpt.
  NTSB appendix D was not read.
- The MS21256 drawing is not on an allowed host. Wanted: a host that serves MIL-spec drawings (for example
  quicksearch.dla.mil) to source the clip wire diameter.
- AC Table 7-8 "0.0512" (5/32 in, double wrap, copper/brass): 0.051 with a stray marker, or 0.0512? Unused.
- AC chapter 7 figure numbers differ between the contents list and the captions; the files cite paragraphs and pages.
