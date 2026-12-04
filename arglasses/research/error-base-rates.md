# Error base rates for the 48 simulated failure modes, and the real error-class mix

- **Topic:** sourced per-run base rates for every failure mode in `assistant/procedures/*.yaml` (48 modes), the error-class mixes of real aviation-maintenance, bench and public procedural datasets, and how much of each real mix the simulator's error types cover.
- **Date researched:** 2026-12-04
- **Role:** researcher (side lane `error-base-rates-mix`)
- **Cycle:** 2
- **Method note (read first):** No web search was used by the worker. Four scouts located the sources. The worker then re-read every decisive value in the primary file on 2026-12-04:
  - the NUREG/CR-1278 scan on www.osti.gov (THERP Chapter 20 tables; Tables 20-10 and 20-12 also checked against the page images);
  - the UK CAA CAP 1367 and CAA Paper 2009/05 PDFs, and FAA report AM-02/23;
  - PubMed abstracts through eutils;
  - the CaptainCook4D annotation JSON, recounted, with sha256 checked;
  - the Assembly101 annotation CSVs (git clone), recounted;
  - the EgoPER and Assembly101 papers;
  - HEART through PMC OAI. HEART is a secondary source and stays `UNVERIFIED`.

  Tags:
  - **derived**: computed here from those values. The mapping (which THERP row fits a step) is a judgement, written out in F1.
  - **ASSUMED**: no source covers the failure mode; the measurement that would replace it is named.
  - **CONFLICT**: two sources disagree; both values are given.

  Structured records are in `data/error-base-rates.yaml`.

## Summary

The procedures carry 48 bare `ASSUMED` per-run rates. This note derives 40 of them, mostly from THERP per-opportunity error probabilities (NUREG/CR-1278, Swain and Guttmann 1983, Chapter 20, read in the OSTI scan) and from one measured bench rate (Lange 2023). The other 8 (timing, aseptic, pH, tools and FOD left, missing fastener, double gasket) stay `ASSUMED`, each with the measurement that would replace it.

What changes:
- Value-setting errors fall 20-fold, to 0.001 per setting.
- Detail errors fall 1.7–10-fold.
- Wrong-well errors on a 96-well plate rise 7-fold, to 0.37 per step. Lange's paper-protocol rate of 0.0048 per act says so.

In a private what-if run, precision at base rates falls:
- text channel: from 0.43 to 0.23 (LoFi);
- detail channel: from 0.15 to 0.03 (LoFi).

ASK precision rises from 0.028 to 0.047.

The simulator's types fit aviation mixes best: 94% of the Graeber & Marx mix, 47–70% of the CAA Paper 2009/05 MORs and 30–60% of the CAP 1367 MORs. They cover only 31–49% of the CaptainCook4D mix and 15% of the Assembly101 mix, because no mode is an ordering error.

## Findings

All values seen 2026-12-04. `[n]` = numbered source below.

### F1. Method and mappings (item part a)

**Quantity.** `per_run_rate` = the probability that the failure mode happens in one run of the procedure, before any recovery or check. This is the `rate` that `assistant/sim/run.py` multiplies by the matched-alert share to get true positives per run (`BASE_RATE_SRC`). THERP nominal HEPs exclude recovery factors and assume zero dependence between items [1, Table 20-7 footnote]. The assistant is the recovery being modelled, so recovery is not taken off.

**Formula.** per_run = 1 − (1 − HEP)^n, where:
- HEP is the per-opportunity human error probability;
- n is the number of opportunities per run. n comes from the procedure file: one act per step, or the step's `wells.n` or `count.expected`.

**Uncertainty.** Each THERP HEP is the median of a lognormal distribution. Its 5th percentile is HEP/EF and its 95th percentile is HEP × EF, where EF is the error factor [1, p. 6-19 to 6-20, PDF p. 210-211]. For compound mappings, the bounds put every input at its low bound, then every input at its high bound. That corner range is wider than a 5–95% interval.

**Conditions.**
- Skilled staff (6 months or more in the task) at optimum load: Table 20-16 item 2, multiplier ×1 [1, PDF p. 511]. A heavy task load would double the THERP-based rates (Table 20-16 item 4a, ×2) [1].
- THERP values describe US nuclear plant operators [1, p. 6-20]. Applying them to a bench or a hangar is the main judgement. F3 checks it against domain rates.

| Rule (judgement) | THERP row | HEP (EF) | Modes |
|---|---|---|---|
| **Omission** of one item of instruction. P = p_nonuse × 0.05 + (1 − p_nonuse) × HEP_list, i.e. the procedure is either not used, or used without per-step check-off | Table 20-6 item 7: maintenance procedures not used, 0.3 (5). Table 20-6 item 6: test/calibration procedures not used (bench protocol), 0.05 (5). Table 20-7 item 5: item omitted when the procedure is not used, 0.05 (5). Table 20-7 items 3 and 4: no check-off, short list ≤ 10 items 0.003 (3), long list > 10 items 0.01 (3) [1, PDF p. 501-502] | Aviation, short list: **0.0171**. Bench, short list: **0.00535**. Bench, long list (WL-1, 12 steps): **0.012** | 7 omission modes + `skip_mix1/2` |
| **Wrong item, ambiguous label**: the label differs from its lookalike by ≤ 2 characters (P/N dash numbers, F/R, 1 vs 10 mg/mL, S1/S2), on parts or tubes that are otherwise identical | Table 20-13 item 5 (unclearly or ambiguously labelled, group similar in all features) [1, PDF p. 508] | 0.01 (3) | 7 |
| **Wrong item, clear label**: the labels differ by a word (edit distance 4–9) | Table 20-12 item 2 (similar controls identified by labels only) [1, PDF p. 507]; Table 20-13 item 2 gives the same 0.003 | 0.003 (3) | 5 |
| **Value set** on a pipette or torque-wrench dial | Table 20-12 item 9 (set a rotary control to an incorrect setting) | 0.001 (10) | 8 |
| **Value read** from a digital display (balance) | Table 20-10 item 2 [1, PDF p. 505] | 0.001 (3) | `wrong_mass` |
| **Cable tension**: tensiometer dial plus the tension-for-temperature chart. AC 43.13-1B para 7-153 requires the temperature correction [20] | Table 20-10 items 1 (analog meter, 0.003) and 5 (graph, 0.01) | 1 − 0.997 × 0.99 = **0.013** | `tension_low_up` |
| **Calculation** (seeding): count to cells/mL, then cells/mL to volume, n = 2 | Table 20-10 item 10 (simple arithmetic) | 0.01 (3) per calculation, **0.0199** per run | `seeding_math` |
| **Locking feature** not engaged (cotter pin, safety wire, cap lock, turnbuckle safety) | Table 20-12 item 13 (improperly mate a connector, including failure to seat it completely or to test its locking features) | 0.003 (3); n = 4 for the 4 turnbuckles | 4 |
| **Label** omitted or written wrong | Bench omission (above) plus Table 20-5 item 3 (write an item incorrectly on a tag, ≤ 5 items) [1, PDF p. 500] | 1 − (1 − 0.00535)(1 − 0.003) = **0.00833** | `unlabelled`, `no_label` |
| **Wrong well** in a 96-well plate step, n = 96 | Lange 2023, paper condition: 16 errors in 16 runs of 208 steps, 0.0048 per act [2] (`data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study.error_rate_per_step_paper`). Exact Poisson 95% interval: 9.15–25.98 errors | 0.0048 (0.0027–0.0078) | 2 |
| No mapping fits | — | `ASSUMED` | 8 |

Why each mapping is approximate:
- **Lange's rate** counts wrong-well, skipped and repeated acts together. It is therefore an upper bound for wrong-well alone.
- **Lange's 208 steps** include substance and volume changes as well as transfers, so the rate per transfer is somewhat higher [2]. Check: 1 − (1 − 0.0048)^208 = 0.63 against the 11 of 16 paper runs (0.69) that had an error (derived).
- **Locking features** are an analogy. A cotter pin is not a connector, but THERP's row explicitly covers "failure to test locking features".
- **Ambiguity threshold.** "≤ 2 characters" is this note's rule for "ambiguously labelled". Under it, `wrong_wheel`, `wrong_fastener`, `wrong_filter`, `wrong_primer_r`, `wrong_mix`, `wrong_stock` and `wrong_tube_t2` take 0.01. `wrong_oil`, `wrong_primer_f`, `wrong_pbs`, `wrong_medium` and `wrong_salt` take 0.003. A label-legibility study would settle it.

### F2. THERP inputs (record `nureg-cr-1278-ch20-heps`)

Source: NUREG/CR-1278, scan at https://www.osti.gov/servlets/purl/5752058 [1]. The file is 711 pages, 35,180,884 bytes, sha256 `38e562f9…6c639d71`; printed August 1983, with Addendum #1 of 1985. The www.nrc.gov ADAMS copy answers plain curl with HTTP 403.

| HEP | Value | EF | Table / item | PDF page |
|---|---|---|---|---|
| Omit item, short list, check-off used | 0.001 | 3 | 20-7 / 1 | 502 |
| Omit item, long list, check-off used | 0.003 | 3 | 20-7 / 2 | 502 |
| Omit item, short list, no check-off | 0.003 | 3 | 20-7 / 3 | 502 |
| Omit item, long list, no check-off | 0.01 | 3 | 20-7 / 4 | 502 |
| Omit item, procedure not used | 0.05 | 5 | 20-7 / 5 | 502 |
| Fail to use written maintenance procedures | 0.3 | 5 | 20-6 / 7 | 501 |
| Fail to use written test or calibration procedures | 0.05 | 5 | 20-6 / 6 | 501 |
| Fail to use a checklist properly | 0.5 | 5 | 20-6 / 8 | 501 |
| Write an item incorrectly on a tag | 0.003 | 5 | 20-5 / 3 | 500 |
| Read analog meter / digital readout / graph | 0.003 / 0.001 / 0.01 | 3 | 20-10 / 1, 2, 5 | 505 |
| Simple arithmetic; miss an out-of-range result | 0.01; 0.05 | 3; 5 | 20-10 / 10, 11 | 505 |
| Wrong control, labels only; functional groups | 0.003; 0.001 | 3 | 20-12 / 2, 3 | 507 |
| Rotary control set to an incorrect setting | 0.001 | 10 | 20-12 / 9 | 507 |
| Improperly mate a connector (locking features) | 0.003 | 3 | 20-12 / 13 | 507 |
| Wrong valve, clear label in a similar group; ambiguous label, similar in all features | 0.003; 0.01 | 3 | 20-13 / 2, 5 | 508 |
| Checker using written material misses another's error | 0.1 | 5 | 20-22 / 1 | 517 |
| Heavy task load, step-by-step: skilled ×2, novice ×4 | — | — | 20-16 / 4 | 511 |

**Correction for the owner of `data/wetlab-domain.yaml`.** Record `nureg-cr-1278-therp` holds the same six values, tagged `UNVERIFIED` as "unreachable". The source is now readable at the OSTI URL. The record's `hep_read_digital_display` cites "Table 20-10/20-12"; the right citation is Table 20-10 item 2 (or 20-11 item 1). This lane does not own that file.

### F3. Domain rates used as cross-checks (records `domrate-*`)

| Measure | Value | Denominator | Src | What it says about the mapping |
|---|---|---|---|---|
| Plate errors (wrong well, skip, repeat), paper protocol | 0.0048 per act; 11 of 16 runs | 16 runs × 208 steps | [2] | the source of the 2 wrong-well rates |
| Syringe dose deviation > 20% (gravimetric) | mean 0.71% per dose (site range 0.21–1.27%); > 10%: 2.25% (0.49–5.04%) | 759,060 doses, 10 centres | [7] | 7× the THERP setting HEP (0.001). The deviation includes technique as well as setting slips, so it is an upper-side check on the 4 pipette-setting modes |
| IV compounding, wrong item caught by barcode | 292 / 15,843 = 1.84% per dose | 15,843 doses | [8] | 2–6× the THERP selection HEPs (0.003–0.01). A dose has more than one pick, and a barcode catch includes scanning slips |
| IV compounding, any preparation or documentation error | 0.68% per dose | 425,683 doses | [9] | — |
| Contaminated media fill (complex, medium risk) | 5.2% per preparation (pharmacists 4.4%, technicians 6.2%) | 539 evaluations | [10] | an outcome, not a breach rate; the 2 aseptic modes stay `ASSUMED` (0.03 each) |
| Stat-lab mistakes | 0.47% per analysis (1997); 3,092 ppm (2007) | 40,490 and 51,746 analyses | [11][12] | — |
| Surgical-pathology mislabelling | 1.0–1.7 per 1,000 items | 1,811 events, 136 institutions | [14] | after the lab's own checks; the derived label rate (0.0083) is 5–8× higher |
| Specimen mislabelling at collection | median 6.1 per 1,000 samples | > 690,000 samples | `data/wetlab-domain.yaml#dzik-2003-wrong-blood-in-tube` (notes) | close to the derived label rate (0.0083) |
| Released patient-ID errors | 55 per million tests; 85% caught before release | 120 labs | [13] | — |

None of these is a per-opportunity rate for the same act. They bound the mapping; they do not replace it.

### F4. The 48 modes: current `ASSUMED` rate vs sourced rate (item part b)

Columns:
- **Now**: the bare number in the procedure file (`ASSUMED`).
- **Sourced**: `per_run_rate` in `data/error-base-rates.yaml` (derived, or `ASSUMED` where marked).
- **Ratio**: Sourced divided by Now.
- **HEP × n**: per-opportunity HEP × opportunities per run.
- **Bounds**: from F1.

| Proc | Mode | Type | Now | Sourced | Ratio | HEP × n | Bounds | Mapping | Record |
|---|---|---|---|---|---|---|---|---|---|
| AM-1 | `wrong_wheel` | wrong_object | 0.005 | **0.01** | 2× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-am1-wrong_wheel` |
| AM-1 | `seat_torque_wrong` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-am1-seat_torque_wrong` |
| AM-1 | `final_torque_wrong` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-am1-final_torque_wrong` |
| AM-1 | `seat_skipped` | omission | 0.01 | **0.0171** | 1.7× | 0.0171 × 1 | 0.0015–0.25 | T20-6 + T20-7 omission | `rate-am1-seat_skipped` |
| AM-1 | `no_cotter` | detail | 0.01 | **0.003** | 0.3× | 0.003 × 1 | 0.001–0.009 | T20-12 #13 locking feature | `rate-am1-no_cotter` |
| AM-1 | `tool_left` | count | 0.01 | 0.01 `ASSUMED` | — | — | — | ASSUMED | `rate-am1-tool_left` |
| AM-2 | `fod_left` | count | 0.02 | 0.02 `ASSUMED` | — | — | — | ASSUMED | `rate-am2-fod_left` |
| AM-2 | `wrong_fastener` | wrong_object | 0.02 | **0.01** | 0.5× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-am2-wrong_fastener` |
| AM-2 | `missing_fastener` | count | 0.03 | 0.03 `ASSUMED` | — | — | — | ASSUMED | `rate-am2-missing_fastener` |
| AM-2 | `torque_wrong` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-am2-torque_wrong` |
| AM-3 | `double_gasket` | detail | 0.005 | 0.005 `ASSUMED` | — | — | — | ASSUMED | `rate-am3-double_gasket` |
| AM-3 | `wrong_filter` | wrong_object | 0.01 | **0.01** | 1× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-am3-wrong_filter` |
| AM-3 | `filter_torque` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-am3-filter_torque` |
| AM-3 | `bad_wire` | detail | 0.03 | **0.003** | 0.1× | 0.003 × 1 | 0.001–0.009 | T20-12 #13 locking feature | `rate-am3-bad_wire` |
| AM-3 | `wrong_oil` | wrong_object | 0.01 | **0.003** | 0.3× | 0.003 × 1 | 0.001–0.009 | T20-12 #2 labels only | `rate-am3-wrong_oil` |
| AM-3 | `cap_off` | detail | 0.005 | **0.003** | 0.6× | 0.003 × 1 | 0.001–0.009 | T20-12 #13 locking feature | `rate-am3-cap_off` |
| AM-3 | `cap_skipped` | omission | 0.005 | **0.0171** | 3.4× | 0.0171 × 1 | 0.0015–0.25 | T20-6 + T20-7 omission | `rate-am3-cap_skipped` |
| AM-4 | `tension_low_up` | wrong_value | 0.02 | **0.013** | 0.65× | 0.013 × 1 | 0.0043–0.039 | T20-10 #1 + #5 meter + graph | `rate-am4-tension_low_up` |
| AM-4 | `tension_skipped_dn` | omission | 0.01 | **0.0171** | 1.7× | 0.0171 × 1 | 0.0015–0.25 | T20-6 + T20-7 omission | `rate-am4-tension_skipped_dn` |
| AM-4 | `travel_skipped` | omission | 0.01 | **0.0171** | 1.7× | 0.0171 × 1 | 0.0015–0.25 | T20-6 + T20-7 omission | `rate-am4-travel_skipped` |
| AM-4 | `unsafetied` | count | 0.02 | **0.0119** | 0.6× | 0.003 × 4 | 0.004–0.036 | T20-12 #13 locking feature | `rate-am4-unsafetied` |
| WL-1 | `wrong_primer_f` | wrong_object | 0.01 | **0.003** | 0.3× | 0.003 × 1 | 0.001–0.009 | T20-12 #2 labels only | `rate-wl1-wrong_primer_f` |
| WL-1 | `wrong_primer_r` | wrong_object | 0.01 | **0.01** | 1× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-wl1-wrong_primer_r` |
| WL-1 | `wrong_mix` | wrong_object | 0.005 | **0.01** | 2× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-wl1-wrong_mix` |
| WL-1 | `omit_probe` | omission | 0.01 | **0.012** | 1.2× | 0.012 × 1 | 0.0034–0.085 | T20-6 + T20-7 omission | `rate-wl1-omit_probe` |
| WL-1 | `vol_water` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-wl1-vol_water` |
| WL-1 | `vol_primer_f` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-wl1-vol_primer_f` |
| WL-1 | `wrong_well_mm` | wrong_well | 0.05 | **0.37** | 7.4× | 0.0048 × 96 | 0.23–0.53 | Lange 2023 per act | `rate-wl1-wrong_well_mm` |
| WL-1 | `wrong_well_tpl` | wrong_well | 0.05 | **0.37** | 7.4× | 0.0048 × 96 | 0.23–0.53 | Lange 2023 per act | `rate-wl1-wrong_well_tpl` |
| WL-1 | `omit_seal` | omission | 0.005 | **0.012** | 2.4× | 0.012 × 1 | 0.0034–0.085 | T20-6 + T20-7 omission | `rate-wl1-omit_seal` |
| WL-2 | `wrong_stock` | wrong_object | 0.01 | **0.01** | 1× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-wl2-wrong_stock` |
| WL-2 | `vol_t1` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-wl2-vol_t1` |
| WL-2 | `skip_mix1` | detail | 0.05 | **0.00535** | 0.11× | 0.00535 × 1 | 0.0011–0.069 | T20-6 + T20-7 omission | `rate-wl2-skip_mix1` |
| WL-2 | `wrong_tube_t2` | wrong_object | 0.02 | **0.01** | 0.5× | 0.01 × 1 | 0.0033–0.03 | T20-13 #5 ambiguous label | `rate-wl2-wrong_tube_t2` |
| WL-2 | `skip_mix2` | detail | 0.05 | **0.00535** | 0.11× | 0.00535 × 1 | 0.0011–0.069 | T20-6 + T20-7 omission | `rate-wl2-skip_mix2` |
| WL-2 | `vol_t3` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.0001–0.01 | T20-12 #9 setting | `rate-wl2-vol_t3` |
| WL-3 | `wrong_pbs` | wrong_object | 0.02 | **0.003** | 0.15× | 0.003 × 1 | 0.001–0.009 | T20-12 #2 labels only | `rate-wl3-wrong_pbs` |
| WL-3 | `wrong_medium` | wrong_object | 0.02 | **0.003** | 0.15× | 0.003 × 1 | 0.001–0.009 | T20-12 #2 labels only | `rate-wl3-wrong_medium` |
| WL-3 | `trypsin_overtime` | timing | 0.1 | 0.1 `ASSUMED` | — | — | — | ASSUMED | `rate-wl3-trypsin_overtime` |
| WL-3 | `breach_aspirate` | aseptic | 0.03 | 0.03 `ASSUMED` | — | — | — | ASSUMED | `rate-wl3-breach_aspirate` |
| WL-3 | `breach_seed` | aseptic | 0.03 | 0.03 `ASSUMED` | — | — | — | ASSUMED | `rate-wl3-breach_seed` |
| WL-3 | `seeding_math` | wrong_value | 0.03 | **0.0199** | 0.66× | 0.01 × 2 | 0.0067–0.059 | T20-10 #10 arithmetic | `rate-wl3-seeding_math` |
| WL-3 | `unlabelled` | detail | 0.03 | **0.00833** | 0.28× | 0.00833 × 1 | 0.0017–0.083 | T20-6/7 omission + T20-5 #3 writing | `rate-wl3-unlabelled` |
| WL-4 | `wrong_salt` | wrong_object | 0.02 | **0.003** | 0.15× | 0.003 × 1 | 0.001–0.009 | T20-12 #2 labels only | `rate-wl4-wrong_salt` |
| WL-4 | `wrong_mass` | wrong_value | 0.02 | **0.001** | 0.05× | 0.001 × 1 | 0.00033–0.003 | T20-10 #2 digital readout | `rate-wl4-wrong_mass` |
| WL-4 | `ph_wrong` | wrong_value | 0.03 | 0.03 `ASSUMED` | — | — | — | ASSUMED | `rate-wl4-ph_wrong` |
| WL-4 | `ph_skipped` | omission | 0.02 | **0.00535** | 0.27× | 0.00535 × 1 | 0.0011–0.069 | T20-6 + T20-7 omission | `rate-wl4-ph_skipped` |
| WL-4 | `no_label` | detail | 0.05 | **0.00833** | 0.17× | 0.00833 × 1 | 0.0017–0.083 | T20-6/7 omission + T20-5 #3 writing | `rate-wl4-no_label` |

40 of the 48 rates are derived and 8 stay `ASSUMED` (record `base-rates-summary`). Of the 40 derived:
- 27 are lower than the current number;
- 10 are higher: 6 of the 7 omissions (all but `ph_skipped`), `wrong_wheel`, `wrong_mix` and the 2 wrong-well modes;
- 3 are unchanged.

Totals by type (sum of per-run rates, now → sourced; derived from the table):

| Type | Modes | Now | Sourced | Main driver |
|---|---|---|---|---|
| wrong_well | 2 | 0.10 | 0.74 | Lange 0.0048 per act × 96 acts |
| omission | 7 | 0.07 | 0.098 | the procedure-non-use term (0.3 maintenance, 0.05 bench) |
| wrong_object | 12 | 0.16 | 0.085 | 0.003–0.01 per pick |
| wrong_value | 12 | 0.26 | 0.072 | 0.001 per setting; 1 of the 12 still `ASSUMED` (`ph_wrong` 0.03) |
| count | 4 | 0.08 | 0.072 | 3 of the 4 still `ASSUMED` |
| detail | 8 | 0.23 | 0.041 | 0.003 per locking feature; 0.005–0.008 per mix or label step |
| timing | 1 | 0.10 | 0.10 | `ASSUMED` |
| aseptic | 2 | 0.06 | 0.06 | `ASSUMED` |

Expected modelled errors per run, now → sourced:

| Procedure | Now | Sourced |
|---|---|---|
| AM-1 | 0.075 | 0.042 |
| AM-2 | 0.09 | 0.061 |
| AM-3 | 0.085 | 0.042 |
| AM-4 | 0.06 | 0.059 |
| WL-1 | 0.18 | 0.79 |
| WL-2 | 0.17 | 0.033 |
| WL-3 | 0.26 | 0.19 |
| WL-4 | 0.14 | 0.048 |

Source: `data/error-base-rates.yaml#base-rates-summary`. The `ASSUMED` modes enter the sourced sums at their current values.

**Check of the aviation rates against the observed class mix** (record `mix-aviation-derived-vs-graeber-marx`). The 21 AM-* modes are grouped into the Graeber & Marx classes, with Reason's omission sub-types counted as omissions [3]. Shares of the derived rate mass:

| Class | Derived rates | Graeber & Marx (observed) |
|---|---|---|
| Omission | 62% | 60% |
| Incorrect installation | 14% | 32% |
| Wrong parts | 24% | 8.5% |

The observed shares are renormalised over the three classes: 56 + 30 + 8 = 94 of the 100 percentage points of the 122 errors. Omission matches. The mapping under-weights wrong settings and over-weights wrong parts. Two readings are possible:
- THERP's 0.001 per setting is low for torque work in a hangar. CAA Paper 2009/05 has "not set correctly" (747 MORs) ahead of "not fitted" (396) [5].
- The 0.01 rate for ambiguous labels is high for parts with dash-number labels.

The 21 modes were picked as notable failures, not sampled from real work, so this check is indicative only. It is open question 1.

### F5. What the sourced rates do to precision at base rates (private what-if run; no repo file changed)

Method: `assistant.sim.run.simulate(tier, runs=100, seed=7, write=False)` was run twice per tier at the working tree of 2026-12-04, once with the procedures' rates and once with each `errors[].rate` replaced in memory by `per_run_rate` from this file. The injector does not use the rates, so the injections, false alarms per run and recall are identical in both runs; only the true-positive weight changes. Other lanes were editing the engine and the perception model that day, so the "now" column differs from `eval/sim_*.json` (for example HiFi count 0.836 here, 0.625 there). Compare columns within this table only.

| Channel | LoFi now | LoFi sourced | HiFi now | HiFi sourced | Why |
|---|---|---|---|---|---|
| text | 0.434 | **0.233** | 0.460 | **0.272** | value and wrong-item modes are rarer (TP per run 0.283 → 0.112 LoFi) |
| barcode | 0.186 | 0.132 | 0.295 | 0.184 | wrong-item modes 0.16 → 0.085 in total |
| detail | 0.150 | **0.032** | 0.418 | **0.119** | detail modes 0.23 → 0.041 in total |
| count | 0.107 | 0.098 | 0.836 | 0.822 | 3 of the 4 count modes are still `ASSUMED` |
| zone | 0.027 | 0.027 | 0.042 | 0.042 | the aseptic modes are still `ASSUMED` |
| tool (HiFi) | — | — | 1.0 | 1.0 | no clean-step false alarms (TP per run 0.059 → 0.003) |
| ASK | 0.028 | **0.047** | 0.028 | **0.043** | wrong-well rises 0.05 → 0.37 per step |

Reading: with sourced rates, a LoFi detail alert is right about 1 time in 31 and a text alert about 1 time in 4. Speaking either aloud is harder to justify than the `ASSUMED` rates made it look: backlog item B-27 gates a spoken text or barcode alert on precision at base rates ≥ 0.75. The engineer follow-up should point `errors[].rate` at these records, then re-run.

### F6. Real error-class mixes, with counts and denominators

#### Aviation maintenance (reported occurrences; none has an exposure denominator)

| Source | n | Mix | Src |
|---|---|---|---|
| Graeber & Marx 1993, one airline, 1989–91 | 122 errors | omission 56%, incorrect installation 30%, wrong parts 8%, other 6%. CONFLICT: CAP 716 prints other = 8% | `data/aviation-mx-domain.yaml#graeber-marx-1993-maintenance-error-types` [3] |
| Reason 1997, omission sub-types | share of omissions; base not stated, sum 86% | fastenings undone or incomplete 22%, items left locked or pins not removed 13%, caps loose or missing 11%, items loose or disconnected 10%, items missing 10%, tools or spare fastenings not removed 10%, lubrication 7%, panels left off 3% | [3] CAP 716 App. D p. 6 |
| UK CAA CAP 1367, large aircraft MORs 2005–11 | 1,890 stated (the categories sum to 1,896, CONFLICT) | installation 834 (44.1%), approved data not followed 534 (28.3%), servicing 222 (11.7%), poor maintenance practices 147 (7.8%), poor inspection 104 (5.5%), misinterpreted data 41 (2.2%), troubleshooting 14 (0.7%). Installation factors: non-adherence 325, poor inspection 158, wrong part 96 (5.1%), part not fitted 73 (3.9%), wrong orientation 54, cross connection 35, wrong location 10. Foreign objects 78 (4.1%) | [4] PDF p. 27, 33–35; `mix-aviation-ukcaa-cap1367-large-aircraft` |
| UK CAA Paper 2009/05, jet MORs 1996–2006 | 3,284 in scope (of 3,982) | incorrect maintenance action 1,744 (53.1%), maintenance control 861 (26.2%), incomplete maintenance 679 (20.7%). Across both error types: not fitted 396 (12.1%), not set correctly 747 (22.7%), not removed 142 (4.3%), incorrect fit 666 (20.3%), incorrect part 172 (5.2%); inadequate tool control 89 (2.7%) | [5] PDF p. 16–17; `mix-aviation-ukcaa-paper-2009-05` |
| FAA AM-02/23, NTSB general-aviation accidents 1988–97 | 1,474 maintenance-related of 20,884 (7.1%); 295 installation | installation errors: attachment 83 (28.8%), connection 64 (22.2%), omission 63 (21.9%), wrong part 49 (17.0%), reversed 29 (10.1%). Shares are of 288; the printed total of 290 is a CONFLICT | [6] PDF p. 6, 8, 9; `mix-aviation-faa-am-02-23-ga-installation` |

#### Bench and clinical-lab proxies

| Source | n | Mix | Src |
|---|---|---|---|
| Reece 2016, IV compounding | 1,126 errors in 15,843 doses | wrong item (barcode) 292 (25.9%), volume (gravimetric) 797 (70.8%), reconstitution 37 (3.3%) | [8]; `domrate-reece-2016-iv-compounding-errors` |
| Plebani & Carraro 1997, stat lab | 189 in 40,490 analyses | pre-analytical 68.2%, analytical 13.3%, post-analytical 18.5% (a phase mix, not a class mix) | [11] |
| Carraro & Plebani 2007 | 160 in 51,746 | 61.9 / 15 / 23.1% | [12] |
| Lange 2023, 96-well plate | 16 errors | wrong well, skip and repeat are counted together; no split published | [2] |

#### Public procedural datasets

| Dataset | n | Mix | Natural or induced | Src |
|---|---|---|---|---|
| **CaptainCook4D**, recomputed from `error_annotations.json` | 2,574 tags on 1,964 steps of 220 error recordings (384 recordings, 5,700 step entries) | Order 795 (30.9%), Technique 502 (19.5%), Preparation 410 (15.9%), Measurement 331 (12.9%), Missing Step 285 (11.1%), Timing 177 (6.9%), Temperature 66 (2.6%), Other 8 (0.3%). The seven named counts equal the paper's Fig. 3 | induced: 60% of steps in error recordings carry an error | [15]. File sha256 `52a9c304a32bb7f01aebe0b9c28ed5b93ad291487ee4b15f6c057023e6cacc53`, git blob `238867b5…`, repo HEAD `a8a920a3…` (2024-08-06); `mix-captaincook4d-error-tags` |
| **Assembly101**, recounted from 328 CSVs | 707 mistakes in 3,964 coarse actions; 190 of 328 sequences (57.9%) have a mistake | unnecessary (detach) 377 (53.3%), wrong order 163 (23.1%), wrong position 108 (15.3%), previous-is-mistake 59 (8.3%). CONFLICT: paper Table 1 gives 726 mistakes (misorientation 156) and order 27.4% | natural (unscripted) | [16]. Repo HEAD `6f3a9532…`; `mix-assembly101-mistakes` |
| **EgoPER** | 173 error videos; about 991 error instances (derived from Table 1) | types: omission, addition, modification, slip, correction. No per-type counts published; `annotation.json` is released only on request | scripted | [17]; `mix-egoper-error-counts` |
| **HoloAssist** | about 6% of fine-grained actions are mistakes | correctness labels only (corrected by instructor, corrected by performer, not corrected); no class taxonomy | natural | `data/procedural-error-detection-ai.yaml#holoassist-dataset.mistake_pct_fine_actions` |

CaptainCook4D category definitions [15, PDF p. 5]:
- preparation: soiled utensils or hands, wrong utensil or ingredient, insufficient draining, cutting without peeling;
- measurement: wrong count, quantity or size;
- technique: wrong cutting, peeling or stirring, and spilling;
- temperature: wrong heat or microwave power;
- timing: wrong cooking time.

Its mix is shaped by the error-induction protocol. Use it for class shares only, never for rates.

### F7. Coverage: real error classes vs the engine's error types (item part c)

`ERROR_TYPES` in `assistant/procedure.py`: omission, wrong_order, wrong_object, wrong_value, timing, aseptic, wrong_well, count, detail. Channel names follow the designs' `ai.channels` and the engine's connected tools.

Shares are of each source's n. A dash means the class is not separable in that source.

| Real class | Engine type | Modes using it (of 48) | Channels that could see it | CaptainCook4D | Assembly101 | Graeber & Marx | CAA 2009/05 | CAP 1367 large | FAA GA installation | Reece IV |
|---|---|---|---|---|---|---|---|---|---|---|
| Omission (a step or part left out) | omission; count and detail for small parts | 7 (+ `unsafetied`, `missing_fastener`) | step, voice; gate checks on count, detail and tool | Missing Step 11.1% | — | 56% | not fitted 12.1% | part not fitted 3.9% | 21.9% | — |
| Order | wrong_order | **0** | step, voice | 30.9% | 31.4% (23.1 + 8.3) | — | (procedure not adhered 2.7%, in part) | — | — | — |
| Wrong item or part | wrong_object | 12 | text (OCR), barcode | part of Preparation (wrong ingredient or utensil) | — | 8% | incorrect part 5.2% | wrong part 5.1%, wrong location 0.5% | 17.0% | 25.9% |
| Wrong value, quantity or setting | wrong_value (count for counts) | 12 | tool (connected pipette, torque wrench, balance), text (display OCR) | Measurement 12.9% | — | part of incorrect installation 30% | not set correctly 22.7% | servicing 11.7% (mostly oil overfill) | — | 74.1% |
| Technique | none (detail sees a few) | 0 (`skip_mix1/2`, `bad_wire` are near) | detail | 19.5% | — | — | part of incorrect fit 20.3% (seals damaged on fit) | — | — | — |
| Preparation | wrong_object, aseptic or omission, in part | — | text, zone | 15.9% | — | — | — | — | — | — |
| Orientation, connection, attachment | detail | 8 detail modes (none is orientation) | detail | — | wrong position 15.3% | part of 30% | part of incorrect fit (cross connections) | orientation 2.9%, cross connection 1.9% | 28.8% + 22.2% + reversed 10.1% | — |
| Timing | timing | 1 | timer (step clock) | 6.9% | — | — | — | — | — | — |
| Temperature | wrong_value (set point) | 0 | tool, text | 2.6% | — | — | — | — | — | — |
| Contamination or aseptic | aseptic | 2 | zone | part of Preparation (soiled utensils or hands) | — | — | — | — | — | — |
| Tip reuse | none | 0 | detail (tip eject); a pipette tip sensor if one exists | — | — | — | — | — | — | — |
| Plan arithmetic | wrong_value | 1 (`seeding_math`) | text (written value), a calculator in the app | — | — | — | — | — | — | — |
| Handover across shifts | none (needs a ledger that persists across sessions and people) | 0 | record | — | — | — | — | unrecorded work 0.7% (related) | — | — |
| Tools, FOD or blanks left behind | count | 2 (`tool_left`, `fod_left`) | count | — | — | Reason: 10% of omissions | not removed 4.3%, tool control 2.7% | foreign objects 4.1% | — | — |
| Unnecessary or added action | none | 0 | step | — | 53.3% | — | — | — | — | — |
| Out of scope by design: inspection, records, planning, repair, data use | none | — | — | Other 0.3% | — | other 6% | maintenance control except tools 23.5%; repair 2.2%; wrong procedure 0.9%; poor practice 3.3% | approved data not followed 28.3%; poor inspection 5.5%; misinterpretation 2.2%; troubleshooting 0.7% | — | — |

The class-to-type mapping is a judgement. Other sources for the rows:
- Tip reuse: Lange's interviews name "forgot tip change" under monotony (14 mentions) [2], via `research/wetlab-domain.md` F2.
- Handover: the Continental Express 2574 case in `research/aviation-mx-domain.md` F3.

**In-scope shares** (record `coverage-sim-error-types-in-real-mixes`):
- **Strict** counts only classes whose definition maps wholly onto a type.
- **Broad** adds classes that map in part.
- **Sim modes** drops wrong_order, which no mode uses.

| Mix | Engine types, strict | Engine types, broad | Sim modes, strict | Sim modes, broad |
|---|---|---|---|---|
| CaptainCook4D (2,574 tags) | 61.7% | 80.2% | **30.8%** | 49.3% |
| Assembly101 (707) | 46.7% | 46.7% | **15.3%** | 15.3% |
| Graeber & Marx (122) | 94% | 94% | 94% | 94% |
| CAA 2009/05 (3,284) | 47.1% | 70.1% | 47.1% | 70.1% |
| CAP 1367 large aircraft (1,890) | 30.1% | 60.0% | 30.1% | 60.0% |
| FAA GA installation errors (288) | 100% | 100% | 100% | 100% |
| Reece IV compounding (1,126) | 100% | 100% | 100% | 100% |

What falls outside:
- **Ordering errors.** No mode is an ordering error, yet ordering is 31% of both public video mixes and the largest class in CaptainCook4D.
- **Unnecessary actions.** They are 53% of Assembly101 and have no type.
- **Technique.** It is 19.5% of CaptainCook4D and has no type.
- **Cause categories.** Aviation's "approved data not followed" (28% of CAP 1367) is a cause, not an observable act. It stays out unless the act it produced can be seen.

## Implications

### LoFi (≤ $1,000)

- With sourced rates, the LoFi detail channel's precision at base rates is 0.03. It should never drive speech, and its cue should stay silent (glance only) until it is measured on our own sessions (F5).
- Text-channel precision falls to 0.23. A spoken wrong-value or wrong-item alert needs a deterministic confirmation behind it: a connected tool or a 2D code.
- Wrong-well is the largest error mass on the bench: 0.37 per 96-well step on a paper protocol [2]. The well channel is advisory and off in LoFi (`well_alerts: false`). This is where an aid has a measured benefit: Lange measured 0.125 errors per run with a tablet light guide (record `lange-2023-arpas-v2-pipetting-study`). Showing the plate map is worth more than detecting the error.

### HiFi (≤ $10,000)

- HiFi count (0.82) and tool (1.0) precision barely move, but the base rates under them are mostly `ASSUMED` or now tiny (tool TP 0.059 → 0.003 per run). The case for connected tools now rests on preventing rare errors of high severity, not on alert volume.
- Detail precision falls from 0.42 to 0.12. A HiFi detail alert is still wrong 7 times in 8.

### Both

- Add wrong_order modes (for example, the WL-1 master-mix order, and a reassembly order step in AM-1 or AM-3). Ordering is 31% of both public video mixes and is not simulated at all.
- Add a real-mix-weighted recall using the shares in F7 (engineer follow-up, unscored at first).

## Open questions

1. **Aviation per-opportunity rates.** No reachable source gives errors per torque setting, per fastener or per part pick in maintenance. Hobbs & Williamson 2002 (Ergonomics 45(4):290-308, doi 10.1080/00140130110116100) normalised 99 errors by opportunities from a task analysis; the full text on www.tandfonline.com is paywalled. Reading its per-opportunity table would replace the THERP transfer for the AM-* modes and test the F4 under-weighting of wrong settings.
2. **Lange's class split.** The thesis publishes no per-class counts (wrong well vs skip vs repeat) and no transfer count behind the 208 steps [2]. Ask the author for the per-participant sheets in section 4.6.2; they would turn the wrong-well rate from an upper bound into a point value.
3. **Timing** (`trypsin_overtime`): time-stamped bench observation of trypsin exposure against the 300 s maximum, over at least 50 passages by at least 5 people.
4. **Aseptic** (`breach_aspirate`, `breach_seed`): video-coded BSC sessions counting zone violations per step (at least 50 sessions). Trissel's 5.2% contaminated media fills per complex preparation [10] is an outcome, not a breach rate.
5. **pH** (`ph_wrong`): pH-meter logs over at least 100 buffer preparations, checked with an independent calibrated meter and with calibration status recorded. The reading-only floor is 0.001.
6. **Hangar QA logs** (`tool_left`, `fod_left`, `missing_fastener`, `double_gasket`): per-job findings from tool-crib or shadow-board audits, FOD and close-up checks, independent inspections and filter-change records (at least 200–300 jobs each). The share sources (CAP 1367, CAA 2009/05, Reason) have no exposure denominator.
7. **Label ambiguity rule.** Is "≤ 2 characters" the right line between THERP's clear and ambiguous labels? A legibility or mis-pick study with tube labels that differ by 1, 2 and 4 characters would settle it. Mis-picks per 1,000 picks of identical-looking tubes, by label distance, is a cheap bench study.
8. **Pipette setting vs syringe deviation.** THERP gives 0.001 per setting; Terkola's > 20% syringe deviation rate is 7× higher [7]. Log connected-pipette set volumes against the protocol over at least 1,000 transfers to settle the WL `vol_*` modes.
9. **HEART primary.** Williams 1988 (IEEE Conf. Human Factors and Power Plants, pp. 436–450) and Kirwan 1994 were not reachable. The PLOS ONE reproduction has at least one typo in the bounds (GTT E). HSE RR679 on www.hse.gov.uk (host not on the allowlist) would verify the table; HEART is not used in any rate here.
10. **HoloAssist per-class counts** need `data-annotation-trainval-v1_1.json` from hl2data.z5.web.core.windows.net or the Hugging Face CDN us.aws.cdn.hf.co. Both hosts were refused by the proxy. **EgoPER** per-type counts need `annotation.json`, which is released on e-mail request.
11. **Conflicts to settle:**
    - Assembly101: the released CSVs give 707 mistakes and 108 wrong-position; paper Table 1 gives 726 and 156.
    - CAP 1367: the categories sum to 1,896 against the stated n of 1,890.
    - FAA AM-02/23: the counts sum to 288 against a printed 290.
    - Reece 2016: the denominator is 15,843 doses in the abstract; scout 3 reports 51,037 in Hedlund 2017 Table 3. The worker did not re-read Hedlund.
12. **Owners of other files:**
    - `data/wetlab-domain.yaml#nureg-cr-1278-therp` can become verified, citing https://www.osti.gov/servlets/purl/5752058, and should fix its "Table 20-10/20-12" citation (F2).
    - `data/aviation-mx-domain.yaml#ukcaa-cap1367` can cite `mix-aviation-ukcaa-cap1367-large-aircraft` instead of carrying empty specs.

## Sources

1. Swain, A. D. & Guttmann, H. E. (1983). *Handbook of Human Reliability Analysis with Emphasis on Nuclear Power Plant Applications*, NUREG/CR-1278 (SAND80-0200), with Addendum #1 (1985). https://www.osti.gov/servlets/purl/5752058 (record https://www.osti.gov/biblio/5752058). Read 2026-12-04.
2. Lange, S. (2023). *Evaluating the Effect of AR Assistance on Task Performance in Manual Liquid Handling Scenarios*, master's thesis, Universität Würzburg. https://raw.githubusercontent.com/saschalange/saschalange.github.io/master/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (record `data/wetlab-domain.yaml#lange-2023-arpas-v2-pipetting-study`).
3. UK CAA CAP 716 (2003), Appendix D. https://www.caa.co.uk/publication/download/12242#page=153; CAP 718 (2002). https://www.caa.co.uk/publication/download/12248#page=17 (record `data/aviation-mx-domain.yaml#graeber-marx-1993-maintenance-error-types`).
4. UK CAA CAP 1367 (2016), *Aircraft Maintenance Incident Analysis*. https://www.caa.co.uk/publication/download/15541. Read 2026-12-04.
5. UK CAA Paper 2009/05, *Aircraft Maintenance Incident Analysis*. https://www.caa.co.uk/publication/download/13757. Read 2026-12-04.
6. Goldman, S. M., Fiedler, E. R. & King, R. E. (2002). *General Aviation Maintenance-Related Accidents: A Review of Ten Years of NTSB Data*, DOT/FAA/AM-02/23. https://www.faa.gov/sites/faa.gov/files/data_research/research/med_humanfacs/oamtechreports/0223.pdf. Read 2026-12-04.
7. Terkola, R. et al. (2017). J Clin Pharm Ther 42:446-453. PMID 28429389. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=28429389
8. Reece, K. M. et al. (2016). Am J Health Syst Pharm 73:165-173. PMID 26796911. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=26796911
9. Moniz, T. T. et al. (2014). Am J Health Syst Pharm 71:1311-1317. PMID 25027539. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=25027539
10. Trissel, L. A. et al. (2005). Am J Health Syst Pharm 62:285-288. PMID 15719586. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=15719586
11. Plebani, M. & Carraro, P. (1997). Clin Chem 43:1348-1351. PMID 9267312. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=9267312
12. Carraro, P. & Plebani, M. (2007). Clin Chem 53:1338-1342. PMID 17525103. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=17525103
13. Valenstein, P. N. et al. (2006). Arch Pathol Lab Med 130:1106-1113. PMID 16879009. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=16879009
14. Nakhleh, R. E. et al. (2011). Arch Pathol Lab Med 135:969-974. PMID 21809987. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=21809987
15. CaptainCook4D annotations, `annotation_json/error_annotations.json`. https://raw.githubusercontent.com/CaptainCook4D/annotations/main/annotation_json/error_annotations.json; paper arXiv 2312.14556v4. https://arxiv.org/pdf/2312.14556v4
16. Assembly101 mistake-detection annotations. https://github.com/assembly-101/assembly101-mistake-detection; paper "Every Mistake Counts in Assembly". https://arxiv.org/pdf/2307.16453
17. Lee, S.-P. et al. (2024). Error Detection in Egocentric Procedural Task Videos, CVPR 2024. https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_Error_Detection_in_Egocentric_Procedural_Task_Videos_CVPR_2024_paper.pdf
18. HoloAssist (record `data/procedural-error-detection-ai.yaml#holoassist-dataset`).
19. Aghaei, H. et al. (2021). PLOS ONE 16(7):e0253827 (HEART tables, secondary). https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:8248607&metadataPrefix=pmc
20. FAA AC 43.13-1B with change 1, para 7-153 (cable tension adjustment, temperature). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf#page=348
