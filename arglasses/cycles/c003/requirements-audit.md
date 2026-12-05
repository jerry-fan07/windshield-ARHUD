# Cycle 3 item requirements-audit: Requirements audit (B-4, the red-team-heavy item due in cycle 3), carrying the adopted P6 R-AI-3 line and the P10 tax reference

Fixer report, 2026-12-05. Role: analyst. Backlog: B-4. Owned files: `requirements/requirements.yaml`,
`requirements/use-cases.md`, `data/requirement-sources.yaml` (new).

**Base for before/after:** `ee48086`, the commit before the item. The worker's files were snapshotted into
`366204e`. The fixer's edits were snapshotted into `e935fd4`, which is now HEAD. HEAD therefore cannot serve as the
"before".

**Score effect:** expected about 0. Measured on `ee48086` plus the final three files (100 runs, seed 7):
- LoFi 65.5 / 92.1 → 65.5 / 92.0 (P6 R-AI-3 line).
- HiFi 59.4 / 89.2, unchanged.
- Simulator JSON byte-identical in both tiers.

## Summary

The worker did the following:
- Applied the adopted P6 line (R-AI-3 LoFi target null, weight 0) and the P10 items (`reference.sales_tax_rate:
  0.0753`, UNVERIFIED; the parts-only, pre-tax comment on R-BUD-1).
- Answered all ten B-4 questions.
- Tightened R-DSP-6 HiFi from 0.6 to 0.548 D, from the Shibata 2011 zone at 0.45 m.
- Relabelled use-cases AM-4 "Steps skipped without authorization", citing NTSB AAR-04/01 pp. 22-23 and p. 100.
- Added 11 source records in `data/requirement-sources.yaml`.

All three red-team lenses rated the work quality 4 with acceptance met. They confirmed every primary-source quote the
worker read (FAA AM-25/07, THERP, Facchinetti, Westbrook, NTSB, CDC MMWR, Poudel, Poletti, Shibata, arXiv
2504.13060).

They found several requirement srcs that say more than their sources. All of those are fixed here, as text only:
- R-DSP-5 LoFi presented 0.6 as derived from a bench range that use-cases.md does not give. Now ASSUMED, with the
  bracket stated correctly.
- R-DSP-3 called recommended HWD contrasts "detection thresholds". Zeros now ASSUMED, with the rows quoted as printed.
- R-SAF-2 paraphrased 29 CFR 1910.1030 as not crediting covers. Now quoted correctly: (d)(4)(ii)(B) accepts
  coverings. The scope is labelled a judgement, the wrong M12 citation is replaced, and the agent-scope gap is
  recorded.
- R-AI-5 and R-AI-8 LoFi were anchored on confidence-interval bounds. Restored to ASSUMED, with the point estimates
  as context.
- R-AI-6 cited Wickens & Dixon's 0.70 as fact. Now tagged UNVERIFIED.
- The ocr_min_px comment and the R-SNS-1 src held only for 66 deg cameras. Both tiers' cameras are now covered,
  including the HiFi rev 2 IMX378 at 69 deg (16.8 sim px); the "inert" conclusion stands.
- Missing disclosures are added: the R-DSP-6 Shibata caveats and the 0.3 D design target, the full HWD contrast range
  for R-DSP-4 LoFi, and the lower-case label caveat for R-SNS-3.
- Data records are corrected: the Aria record (no walking in the paper; two printed facts added), the Poletti
  record (its selection rule), and the FAA record (Cupero row, Martinsen attribute).

No target, zero or weight changed in this fix pass.

## Files

| File | Change |
|---|---|
| `requirements/requirements.yaml` | Worker: R-AI-3 (P6), `reference.sales_tax_rate` (P10), R-BUD-1 comment (P10), R-DSP-6 HiFi 0.6 → 0.548, new srcs or comments on R-DSP-3/4/5/6, R-SNS-1/3, R-AI-5/6/8, R-SAF-2, `read_head_rate_dps`, `ocr_min_px`, `well_pitch_mm`, and the display convention. Fixer: src and comment text only, on R-DSP-3/4/5/6, R-SNS-1/3, R-AI-5/6/8, R-SAF-2, `read_head_rate_dps`, `ocr_min_px` |
| `requirements/use-cases.md` | Worker: AM-4 row 3 relabelled, its evidence, commit-point and catch-by columns rewritten, and a note paragraph added. Fixer: none |
| `data/requirement-sources.yaml` | Worker: new file, 11 records. Fixer: two keys added to the FAA record (`hwd_cr_legibility_havig_2001`) and the Aria record (`head_still_threshold_dps`, `rotation_speed_p35_dps_min`); Martinsen src completed; notes corrected (FAA Cupero/Havig/table heading, Poletti selection rule, Aria activity wording, Shibata caveat) |
| `cycles/c003/requirements-audit.md` | This report |

28 requirement ids, in the same order as `ee48086`. R-WER-1 and R-SNS-4 are untouched. No row was added.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity (C confirmed, R refuted, U unverifiable, `-` not judged).
Claims 1-27 are the worker's. Claims 28-42 are the reviewers' findings about text in the item files.

| # | Claim | Source | S / E / I | Fix |
|---|---|---|---|---|
| 1 | R-AI-3 is target {lofi: null, hifi: true}, weight {lofi: 0, hifi: 4}, with the P6 rule-1 src verbatim | `cycles/c003/rule-review/P6.md` rule 1 | C / C / C | none |
| 2 | `reference.sales_tax_rate` 0.0753 carries the P10 §4 UNVERIFIED comment; R-BUD-1's metric, target, zero, weight and hard flag are unchanged, and it carries the parts-only comment | `P10.md` §1, §4; field diff against `ee48086` (re-run by the fixer) | C / C / C | none (the value stays UNVERIFIED: taxfoundation.org is not allowed) |
| 3 | FAA AM-25/07 Table 4: HUD 1.5:1 'required (monochromatic)' (Weintraub & Ensing 1992); HWD 1.4:1 (Rash 1998); PDF p. 25 | https://www.faa.gov/data_research/research/med_humanfacs/oamtechreports/media/202507.pdf#page=25 | C / C / C | none |
| 4 | Same table: HUD minimum 1.15/1 over 0-8,000 fL; Patterson 1.2:1; Rash 1996 > 1.5:1 at 3,000 fL; 4:1 recommended at low background (p. 22) | same PDF #page=26, #page=22 | C / C / C | none |
| 5 | bg_ramp 8,000 cd/m2 = 2,335 fL, inside 0-8,000 fL | derived, 1 fL = 3.4263 cd/m2 | C / C / C | none |
| 6 | R-DSP-6 HiFi 0.548 D: the Shibata zone at 0.45 m spans 1.674-2.951 D (0.548 D with the image behind the work, 0.729 D in front) | PMC3369815 Eq. 2; `data/requirement-sources.yaml#reqsrc-shibata-zone-at-work-045m` | C / C / C | Caveats appended (S problem): the zone is an estimate ("do not definitively specify"; widths assumed 0.3-0.8 D); the 0.3 D depth-of-focus design target is disclosed and not adopted |
| 7 | The R-DSP-6 change has no score effect (HiFi 0.0505 D) | `designs/hifi/params.yaml` virtual_image_m 0.44 | C / C / C | none |
| 8 | Private before/after: LoFi 65.5/92.1 → 65.5/92.0; HiFi 59.4/89.2; sim JSON byte-identical | worker scratch runs | C (read) / C (re-run) / C (re-run on `ee48086`) | Fixer re-ran on `ee48086` plus the final files: identical scorecard |
| 9 | Live tree: landed line LoFi $1,012.20, HiFi $10,123.25 | worker live run | - / - / - | Superseded: the fixer's live run gives LoFi $1,016.53 (tax $71.18) and HiFi $9,273.28 (tax $649.38; HiFi rev 2 BOM $8,624 from another item) |
| 10 | Probes at ocr_min_px 6.0 / 14.2 and read_head_rate_dps 2.7 / 12.8 leave the sim unchanged; R-SNS-3 becomes 0.0377 / 0.179 | worker probes | - / C (working-tree probe, HiFi rev 2) / C (by code) | none |
| 11 | Bench: adapt-stock 50 % at 5.284 px and 99 % at 7.086 px; raw-stock 8.895 / 12.59 px (99 % reached in 78.5 % of resamples) | `bench/results/ocr_main.json` fits[10], fits[6] | C / C / C | The 78.5 % caveat was added to the `ocr_min_px` comment and the R-SNS-1 src (I problem) |
| 12 | Simulator px are 1.1275 x real px at the centre of a 66 deg frame | tan(33 deg)/(33 deg in rad); `bench/README.md` trap 2 | C (66 deg only) / C (66 deg only) / C | 69 deg (1.14 x) added for HiFi rev 2 |
| 13 | Bench motion blur: 90 % points 0.24-0.32, half points 0.35-0.40 of character height | `bench/results/ocr_degrade.json` | C / C / C | Cap-height caveat added to R-SNS-3 (I problem) |
| 14 | Poudel 2023 -1.6 +-3.6 deg/s while reading; Poletti 2015 49'/s yaw, 41'/s pitch | PMC10080958, PMC4733666 (OAI) | C / C / C | Poletti's selection rule added to the record and comment (S problem; fixer re-read PMC4733666) |
| 15 | Aria prints no median; general egocentric motion including walking | arXiv 2504.13060 | C (but 'walking' is not in the paper) / - / C | Wording corrected; printed 3 deg/s head-still threshold and p35 > 6.7 deg/s bound added (fixer re-read the PDF) |
| 16 | THERP Table 20-22 items 1, 2, 3, 4, 8; inspectors 30-90 %; no self-check credit; HEP / 2 | https://www.osti.gov/servlets/purl/5752058 pp. 517, 458, 455, 460 | C / C / C | none |
| 17 | Facchinetti 1999: 87.7 % vs 82.1 % on 812 seeded errors | PMID 10413391 | C / C / C | none |
| 18 | Westbrook 2026 strata (IDC experienced 82.5 %; single 66.3 %; overall 72.2 %) | Crossref 10.1136/bmjqs-2025-019743 | C / C / C | none |
| 19 | NTSB AAR-04/01: nine steps skipped with QA concurrence (pp. 22-23); not authorized (p. 100); no handover named | AAR0401.pdf #page=34, 35, 112 | C / C / C | none |
| 20 | CDC MMWR 2012 §3.2.1, §3.16.2, §3.14.2 | https://www.cdc.gov/mmwr/preview/mmwrhtml/su6101a1.htm | C / C / C | none |
| 21 | WHO LBM4: devices 'protected by a physical barrier or decontaminated before leaving the laboratory' | search extracts only | U / U / U | Already UNVERIFIED in record and src |
| 22 | Both tiers wear the protector on the world side; CR = 1 + L/(bg·T) is physical; 5.90 / 1.153 does not apply | `designs/lofi/design.md` l. 79, 103; `designs/hifi/design.md` l. 234-236; `calc/metrics.py` _contrast | C / C / C | none |
| 23 | HiFi display.transmittance 0.708 includes the goggle's 0.92 | `designs/hifi/params.yaml` | C / C / C | none |
| 24 | fa_per_hour_clean_steps: LoFi 1.08 vs 0.91, HiFi 0.66 vs 0.60 | `eval/sim_*.json` (300 runs) | C / C / C | none |
| 25 | SIM_KEYS has no clean-step key, so R-AI-6 cannot switch inside the item | `calc/metrics.py:507` | C / C / C | none |
| 26 | Every data/ reference in requirements.yaml resolves; calc.sources 0 errors | `calc.sources.check` | C / C / C | Fixer re-check: 35 refs in the item files, 0 errors |
| 27 | Pytest: overlay 314 passed; the live failure is another item's | pytest | C / C / C | Fixer re-run: overlay 314 passed; live 2 failed (see Checks) |
| 28 | R-DSP-5 src: LoFi 0.6 'derived' on an '800-1,000 lx bench (use-cases.md)', T 0.625-0.50, '0.6 lies in that range' | `requirements/use-cases.md` l. 12 gives 500-1,000 lx | R / R / R | Rewritten: LoFi 0.6 is ASSUMED and bracketed only. It needs T >= 0.625 at the 800 lx reference bench and >= 0.50 at 1,000 lx; no T < 1 works at 500 lx; 0.6 holds only from 833 lx up |
| 29 | R-DSP-3 src: zeros 'lie in the HWD detection thresholds of 1.09-1.2:1' | FAA p. 26 'Suggested or Recommended Value'; Martinsen 'recommended for colored symbology legibility' (fixer re-read) | R / R / R | Zeros ASSUMED; rows quoted as printed; the Martinsen record src now carries the full attribute text |
| 30 | R-SAF-2 src: 29 CFR 1910.1030(d)(4)(ii) coverings 'not credited to the equipment' | eCFR 1910.1030(d)(4)(ii)(B) (fixer re-read 2026-12-05) | R / - / - | Quoted correctly: (B) accepts coverings that are replaced; scope labelled a judgement; revisit condition names (B) and CDC §3.2.1 |
| 31 | `ocr_min_px` comment: 'every procedure read is >= 20 simulator px' | `designs/hifi/params.yaml` rev 2 (4056 px / 69 deg) gives 16.8 px | R / R / R (conclusion holds) | Per-tier figures given: LoFi 20.0, HiFi rev 2 16.8; read rate >= 0.998 for any centre from 6 to 14.4 at width 0.36 |
| 32 | R-AI-6 src: aids below about 70 % reliability do worse than no aid (Wickens & Dixon 2007) | `research/procedural-error-detection-ai.md` l. 114, 273, 331 mark it UNVERIFIED | U / - / - | Tagged UNVERIFIED with the secondary (PMC4221095); www.tandfonline.com answered 403 to the fixer |
| 33 | R-AI-5 LoFi 0.6 'about the lower 95 % bound'; R-AI-8 LoFi 0.7 'inside the 95 % CI' | Westbrook point estimates 0.663 / 0.722 | - / problem / R | Both restored to ASSUMED, with the point estimates given as context and the pilot measurement that would replace them |
| 34 | Z87.1-2020 §5.1.2 clear lens >= 85 % | law.resource.org PDF p. 13 | C / - / - | none |
| 35 | ISO 12312-1 category 0 > 80 %, < 75 % not for twilight driving, 'via Mello 2021' | PMC8086354 Table 1 | C (values), attribution wrong / - / - | This report names the secondary as Loureiro & Ventura 2021 (Crossref 10.1186/s12938-021-00881-9 lists Artur D. Loureiro and Liliane Ventura). The item files cite the record id only. The record's "Mello" note is a follow-up for its owner |
| 36 | P6 egress question copied verbatim | `cycles/c003/rule-review.md` l. 70-71 | C / - / C | none |
| 37 | Valenstein 2006: 85 % of errors detected before release | PMID 16879009 | C / - / - | none |
| 38 | R-SAF-2 src: 'a goggle leaves temples and back open (M12)' | M12 is the LoFi protector try-on (`designs/lofi/design.md` l. 157, 608) | - / problem / - | Replaced with the F7 option (b) residual risks (aerosol settling, gloved-hand contact at donning and doffing), which hold for both tiers |
| 39 | R-DSP-4 LoFi src cites only the HUD minimum 1.15 | FAA p. 25-26 HWD rows | - / - / problem | Full HWD span 1.09-1.4 disclosed (new key `hwd_cr_legibility_havig_2001`); the reason for keeping 1.15 is stated; the 1.2 probe is reported; the decision is left to the integrator |
| 40 | R-SNS-3 bracket omits the cap-height class caveat | `assistant/sim/model.yaml` blur_frac_max src | - / - / problem | Appended: about 0.18-0.24 of cap height for lower-case labels; LoFi 0.3 lies above that band |
| 41 | use-cases AM-4 is more than a relabel | `git diff ee48086 -- requirements/use-cases.md` | - / - / problem | Rule-changes entry below lists every column changed (text only; matches `assistant/procedures/am4_rigging.yaml` travel_skipped `commit: rii`) |
| 42 | `research/aviation-mx-domain.md` l. 58 and 196 still pair 5481 with shift handover | that file (not owned) | - / problem / problem | Follow-up for the research owner |

## Rule changes

Draft for the cycle log. Before = `ee48086`; after = `ee48086` plus the final three files; 100 runs, seed 7.

1. **R-AI-3 (P6 rule 1, adopted).**
   - Change: LoFi target false → null, LoFi weight 1 → 0. HiFi stays true at weight 4. The src is replaced with the
     P6 text. Source: `cycles/c003/rule-review/P6.md`.
   - LoFi: 65.5 / 92.1 → 65.5 / 92.0.
   - HiFi: 59.4 / 89.2, unchanged.
   - Simulator JSON byte-identical in both tiers, so these are unchanged:
     - R-AI-4..8: LoFi 0.822 / 0.717 / 0.97 / 3.64 / 0.738; HiFi 0.845 / 0.773 / 0.61 / 3.61 / 0.796.
     - R-SNS-1: LoFi 20, HiFi 20.2.
     - R-SNS-3: 0.14 on both tiers.
2. **R-DSP-6 HiFi target 0.6 → 0.548 D** (tightened, not lowered).
   - Source: the Shibata et al. 2011 zone of comfort evaluated at 0.45 m
     (`data/requirement-sources.yaml#reqsrc-shibata-zone-at-work-045m.mismatch_symmetric_d_max`, from
     `data/display-human-factors.yaml#shibata-2011-zone-of-comfort`, PMC3369815 Eq. 2). The zone is an estimate;
     the caveats are in the src.
   - Before/after: no change. HiFi is 0.0505 D, credit 1.00 against both targets. The LoFi row is unchanged at
     1.72 D, credit 0.78.
   - Scores: LoFi 65.5 / 92.0, HiFi 59.4 / 89.2.
3. **`reference.sales_tax_rate` added: 0.0753** (P10 §4; UNVERIFIED Tax Foundation midyear 2026 extract).
   - Not read by `ee48086` calc, so no score effect in either tier.
   - In the working tree it is read only by the unscored landed-cost line (fixer live run 2026-12-05):
     - LoFi landed $1,016.53 = parts $945.35 + tax $71.18.
     - HiFi landed $9,273.28 = parts $8,623.90 + tax $649.38.
4. **Text only, no score effect.**
   - New or corrected srcs: R-DSP-3, R-DSP-4, R-DSP-5, R-DSP-6, R-SNS-1, R-SNS-3, R-AI-5, R-AI-6, R-AI-8, R-SAF-2.
   - Comments: R-BUD-1 (P10), the display convention (R-DSP-3/4/5), `read_head_rate_dps`, `ocr_min_px`,
     `well_pitch_mm`.
   - `requirements/use-cases.md` AM-4 row 3, all text only; there is no procedure change, and it matches
     `assistant/procedures/am4_rigging.yaml` (travel_skipped `commit: rii`):
     - Relabelled "Steps skipped without authorization" (NTSB AAR-04/01 pp. 22-23, p. 100).
     - Evidence column → "step tracker: every manual step seen done, or marked skipped against a recorded deviation
       approval".
     - Commit point "return to service" → "the RII and return to service".
     - Catch by "at the handover" → "before the RII request".
     - New note paragraph: the assistant never approves a deviation; handover loss is a separate pattern (2574).
5. **No change made.** `ocr_min_px` stays 12 and `read_head_rate_dps` stays 10.
   - Worker probes (100 runs, seed 7): `ocr_min_px` 6.0 / 14.2 and `read_head_rate_dps` 2.7 / 12.8 left every
     simulator summary key and both scores unchanged (R-SNS-3 0.0377 / 0.179).
   - Engineering lens probe on a working-tree copy: HiFi rev 2 is identical at 12 and 14.2.

## Fixes made

All in owned files. All are text, comments or data-record keys. No target, zero, weight or hard flag changed in this
pass.

1. **R-DSP-5 LoFi.** The src now calls 0.6 ASSUMED and bracketed only:
   - T >= 0.625 is needed at the 800 lx reference bench (reference.bg_lab_cdm2) and T >= 0.50 at 1,000 lx, the top
     of use-cases' 500-1,000 lx range.
   - No T < 1 works at 500 lx.
   - 0.6 holds only from 833 lx up.
   - It names the measured floor that would replace it.
2. **R-DSP-3 zeros.** ASSUMED. The FAA rows are quoted as "suggested or recommended" values (Martinsen "recommended
   for colored symbology legibility"; Patterson 1.2:1), not detection thresholds. `hwd_cr_martinsen_2002.src` now
   carries the full printed attribute.
3. **R-DSP-4.** Discloses the full HWD span in Table 4:
   - Martinsen 1.09-1.13; Havig 2001 legibility 1.13-1.17 (new key `hwd_cr_legibility_havig_2001`); Havig 2003 1.18
     (night-vision goggles); Patterson and Cupero 1.2; Rash 1998 1.4.
   - Why LoFi keeps the HUD 1.15: it is the only row whose background range contains bg_ramp.
   - The LoFi G2 at 1.17 meets Havig's green 1.16 but not 1.18, 1.2 or 1.4.
   - The fixer's 1.2 probe: LoFi 65.5 / 92.0 → 65.4 / 91.9, R-DSP-4 credit 1.00 → 0.85; HiFi unchanged.
4. **R-DSP-6.** Appended Shibata's caveats ('do not definitively specify the positions and shapes of the
   boundaries'; widths assumed 0.3-0.8 D, re-read in PMC3369815). Disclosed the 0.3 D depth-of-focus HiFi design
   target in `data/display-human-factors.yaml#stat-display-hf-design-targets.hifi_focus_mismatch_d_max` and why it
   is not the requirement target. The same caveat was added to the record notes.
5. **R-SNS-1 and the `ocr_min_px` comment.**
   - The pixel conversion now covers both 66 deg (1.13 x) and 69 deg (1.14 x). The bench points become 6.0 / 10.0 /
     14.2 sim px at 66 deg and 6.0 / 10.2 / 14.4 at 69 deg; R-SNS-1 gets 8.0 / 14.2 and 8.1 / 14.4.
   - The 78.5 % resample caveat is added.
   - The "inert" sentence is now per tier: the smallest reads (2 mm at 400 mm in wl1 and wl2; 3 mm at 600 mm in am1)
     are 20.0 sim px on LoFi and 16.8 on HiFi rev 2. At width 0.36 the read rate is >= 0.998 for any centre from 6
     to 14.4 (sigmoid((16.84 - 14.4) / 0.36) = 0.9989).
6. **R-SNS-3.** Appended the cap-height class caveat: 13 of 17 object labels contain lower-case words, whose 90 %
   points fall to about 0.18-0.24 of the cap height (from `assistant/sim/model.yaml` blur_frac_max). LoFi 0.3 lies
   above that band, so the margin stays ASSUMED.
7. **R-AI-5 and R-AI-8 LoFi.** Restored to ASSUMED ("no source gives 0.6 / 0.7"). Westbrook 0.663 (single check) and
   0.722 (all nurses) are given as context, not as sources, with the pilot measurement that would replace each. The
   HiFi anchors (THERP 0.9; the trained-checker band for 0.85) stay as declared cross-domain judgements.
8. **R-AI-6.** The Wickens & Dixon 0.70 crossover is tagged UNVERIFIED, with the secondary McBride, Rogers & Fisk
   2013 (PMC4221095). The fixer's curl to www.tandfonline.com returned 403 on 2026-12-05.
9. **R-SAF-2.**
   - The scope is labelled "a judgement, not a requirement of the texts below".
   - 1910.1030(d)(4)(ii) and (d)(4)(ii)(B) are now quoted correctly: (B) accepts protective coverings that are
     replaced (eCFR re-read 2026-12-05).
   - The src states plainly that the cited texts accept a cover. The scope stays because no enclosing cover for
     see-through glasses exists, and a goggle does not enclose the display (F7 option (b) residual risks).
   - The wrong "(M12)" is replaced.
   - Agent-scope note added: alcohols do not inactivate nonenveloped viruses, so a site may require bleach; this is
     a cycle-4 rule proposal.
   - The revisit condition names an intact enclosing cover that is itself disinfected or replaced.
   - All refs are written in full; none are `.key` continuations.
10. **`read_head_rate_dps` comment.**
    - Poletti is described as "selected steady fixation, seated, N = 4, a lower bound".
    - Aria is described as "navigating their environment and performing everyday activities" (no walking).
    - Added the printed bound (fewer than 35 % of samples below 6.7 deg/s) and the paper's own 3 deg/s head-still
      split, with reading named as head-stabilized.
11. **`data/requirement-sources.yaml`.**
    - Aria record: notes corrected; two keys added, `head_still_threshold_dps` 3 (Sec. 4.2.2, Supplement C) and
      `rotation_speed_p35_dps_min` 6.7 (derived from Eq. 8 and the printed 35 % at 5 ms / 2 arcmin).
    - Poletti notes: the selection rule.
    - FAA notes: the Cupero row read correctly (27,400 cd/m2 is the image luminance); the table heading quoted; the
      Havig 2003 night-vision-goggle context added.
12. **Report wording.**
    - The ISO 12312-1 secondary is named Loureiro & Ventura 2021 (PMC8086354), not "Mello 2021".
    - The AM-4 Rule-changes entry lists every changed column.

## Rejected review points

- **Integrity, R-DSP-4: "The HWD rows of the same table are higher ... LoFi meets none of these."** Partly wrong. The
  HWD rows span 1.09-1.4:1. Martinsen (1.09-1.13) and Havig 2001 (1.12-1.17) are at or below the G2's 1.17, which
  meets Havig's green legibility value of 1.16 (the G2 is monochrome green). The disclosure was applied with the full
  span, not "higher". The suggested raise to 1.2 was not made; it is left to the integrator. 1.15 is the only row
  tied to a background range that contains bg_ramp (0-8,000 fL vs 2,335 fL), and the target was 1.15 before the
  audit.
- **Engineering and integrity, optional R-DSP-5 LoFi raise to 0.625.** Not adopted. The derivation's inputs are
  EN 12464-1 500 lx (UNVERIFIED) and the 800 lx bench (ASSUMED). Over the 500-1,000 lx bench range in use-cases.md
  the bracket runs from "no T works" to 0.50. A Rule-3 target change on those inputs would not have a source. 0.6
  stays, honestly labelled ASSUMED.
- **Engineering, optional R-AI-5 / R-AI-8 LoFi raise to 0.663 / 0.722.** Not adopted. Those are nursing point
  estimates from another domain, and transferring them is a judgement. Labelling the targets ASSUMED is the honest
  state; a raise would be a Rule-3 change on cross-domain anchors.
- **Engineering, R-SAF-2 replacement text "a goggle leaves the temples and the back of the head unit open".** Not
  used. In HiFi the goggle covers the whole head unit (`designs/hifi/design.md` l. 10, 234), so that geometry would be
  wrong for one tier. The F7 option (b) residual risks were used instead (aerosol settling; gloved-hand contact at
  donning and doffing). They hold for both tiers and are sourced.
- **Integrity, `ocr_min_px` fix "with ocr_logistic_width_px 0.358 ... >= 0.999".** Adjusted. `assistant/sim/model.yaml`
  sets `ocr_logistic_width_px` v 0.36, which `perception.py` applies; 0.358 is the unrounded fit. At the 69 deg raw
  99 % point (14.4 sim px) the rate at 16.84 px is 0.9989. The text therefore says ">= 0.998 for any centre from 6 to
  14.4".
- **Integrity, "live tree 716 passed, 2 failed incl. `calc/test_grading.py::test_unit_id_must_be_listed_in_units_yaml`".**
  Not wrong when written, but outdated. In the fixer's run that test passes, and the second failure was a transient
  `build/lofi` test (see Checks).

## Checks

| Command | Result |
|---|---|
| `python3 -c "import yaml; yaml.safe_load(...)"` on both YAML files | load: 13 reference keys, 28 requirements in the `ee48086` order; 11 records |
| `python3 -m calc.sources` (live tree) | `0 source errors; 1 warnings; 707 data records` (the warning is `assistant/sim/model.yaml inject_p`, not an item file) |
| `calc.sources.check()` on every `data/...#id.key` in requirements.yaml and use-cases.md | 35 refs, 0 errors; the 4 refs inside the data file also resolve |
| Private before: `git archive ee48086`, `python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score --quiet` | LoFi **65.5** / 92.1; HiFi **59.4** / 89.2 |
| Private after: `ee48086` plus the final 3 files, same commands | LoFi **65.5** / 92.0; HiFi **59.4** / 89.2. `cmp` shows `sim_lofi.json` and `sim_hifi.json` byte-identical to before. Scorecard diff: only the LoFi R-AI-3 row removed and HiFi R-DSP-6 target 0.6 → 0.548. LoFi R-AI-4..8 0.822 / 0.717 / 0.97 / 3.64 / 0.738, R-SNS-1 20, R-SNS-3 0.14, R-DSP-4 1.17. HiFi R-AI-4..8 0.845 / 0.773 / 0.61 / 3.61 / 0.796, R-SNS-1 20.2, R-SNS-3 0.14 |
| Variant (score only, same sim): LoFi R-DSP-4 target 1.2 | LoFi 65.4 / 91.9 (R-DSP-4 credit 0.85); HiFi 59.4 / 89.2 |
| `python3 -m pytest -q` on `ee48086` plus the 3 files | 314 passed |
| `python3 -m eval.score --quiet` on the live tree under a private ARGLASSES_OUT (after `assistant.sim.run --runs 100 --seed 7`) | runs. LoFi 63.0 / 88.9, HiFi 60.8 / 91.6; these reflect other items' WIP (HiFi rev 2, LoFi kit), not this item. Landed line: LoFi $1,016.53 (tax $71.18 at 0.0753), HiFi $9,273.28 (tax $649.38). HiFi R-SNS-1 16.8, R-DSP-6 0.0505 vs 0.548 |
| `python3 -m pytest -q` on the live tree | 777 passed, 2 failed. (1) `eval/test_sources.py::test_url_and_placeholders`: expects 0.5 for 'UNVERIFIED: forum post' and gets 0.0. It comes from the P11(c) change in `calc/sources.py`, another item's file, and was failing before this item. (2) `build/lofi/tests/test_lofi_bringup.py::test_check_dry_run_cli_passes_camera_gateway_and_hello`: transient while the LoFi builder edits its files; a rerun gives 12 passed. It reads no item file |
| Sources re-read by the fixer (curl) | FAA AM-25/07 pp. 25-26; eCFR 1910.1030 (versioner API, compressed); arXiv 2504.13060 Sec. 4.2 and Supplement C; PMC4733666 and PMC3369815 (OAI); Crossref 10.1186/s12938-021-00881-9. www.tandfonline.com (Wickens & Dixon) answered 403. No web searches used |

## Issues left

Each item is actionable, with an acceptance check.

1. **Live-tree pytest red.** `eval/test_sources.py::test_url_and_placeholders` fails because of the uncommitted
   P11(c) change in `calc/sources.py`, which this item does not own. Owner: the grader-measured-ladder item or the
   integrator. Acceptance: full `python3 -m pytest -q` green on the integrated tree.
2. **R-DSP-4 LoFi: HUD 1.15 or an HWD value.** This is a Rule-3 decision, with the span and the reason in the src.
   Acceptance: an integrator ruling in the cycle log, with before/after for both tiers (probe: LoFi 65.5 / 92.0 →
   65.4 / 91.9 at 1.2).
3. **R-SAF-2 agent scope.** The requirement tests only 70 % ethanol, though alcohols do not inactivate nonenveloped
   viruses. Acceptance: a cycle-4 rule proposal that names the agents (BMBL 1:100 bleach, quaternary) with sources,
   plus private before/after for both tiers.
4. **ASSUMED targets with named replacements:**
   - R-DSP-5 LoFi 0.6 and HiFi 0.7: an as-worn acuity or task floor at 300 lx.
   - R-DSP-3 HiFi 2.0 and the zeros: a legibility test over a 250 cd/m2 white bench.
   - R-AI-5 LoFi 0.6 and R-AI-8 LoFi 0.7: pilot human-checker catch and protected rates on the same seeded errors.

   Acceptance: an FM or pilot protocol row for each, and after delivery a MEASURED record valid under
   `calc.sources.measurement()`.

## Follow-ups

1. **Cycle-4 metrics analyst (R-AI-6 basis).** Add `fa_per_hour_clean_steps` to `calc/metrics.py` SIM_KEYS and point
   R-AI-6 at it, with a Rule-changes entry. Acceptance: private before/after for both tiers (expected LoFi about 1.08
   vs 0.91/h and HiFi about 0.66 vs 0.60/h, credit still 1.0) and pytest green.
2. **Owner of `research/aviation-mx-domain.md`.** Lines 58 and 196 still list Air Midwest 5481 under shift
   handover. Remove it there or qualify it (NTSB AAR-04/01 p. 100 fn. 131), and move it to an "unauthorized step
   skip" row citing pp. 22-23 and p. 100. Acceptance: the file agrees with `requirements/use-cases.md` AM-4.
3. **Owner of `data/display-human-factors.yaml`:**
   - Change the `iso-12312-1-sunglass-categories` notes from "Mello et al." to the Crossref authors, Loureiro &
     Ventura 2021 (doi 10.1186/s12938-021-00881-9).
   - Re-cite `ansi-isea-z87-1-2020-lens-transmittance` to
     `data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.transmittance_clear_min` and drop its
     UNVERIFIED tag.

   Acceptance: `calc.sources` reports 0 errors and the notes name the authors correctly.
4. **Owner of `data/g2-display-path.yaml`.** Correct the `g2path-contrast-thresholds` note that "the protector also
   dims the display light": a world-side OTG protector dims only the background. Acceptance: the note matches the
   requirements.yaml display convention.
5. **R-DSP-2 LoFi.** The target is 25 ppd; the research value is 26.2
   (`data/display-human-factors.yaml#stat-ppd-for-legible-text`, UNVERIFIED HFES 100 recall). Verify HFES 100-2007,
   then decide under Rule 3. Acceptance: a sourced decision with private before/after.
6. **Calc owner (optional).** Make `focus_mismatch` side-aware, so the image-in-front (0.729 D) and image-behind
   (0.548 D) limits are scored separately. Acceptance: tests at vid 0.40 and 0.60 m, and before/after for both tiers.
7. **Bench owner.** Render lower-case labels (x-height blur and OCR) so the R-SNS-3 bracket and `blur_frac_max`
   cover 13 of the 17 object labels. Acceptance: an `ocr_degrade.json` curve for a lower-case class, cited in the
   R-SNS-3 src.
8. **Pilot and measurement:**
   - Log the head-IMU rate during label reads; this replaces `read_head_rate_dps`.
   - Run the real-camera printed-chart OCR test; this replaces `ocr_min_px` and the R-SNS-1 margins.

   Acceptance: a `measurements/` record valid under `calc.sources.measurement()`, and the requirement comments
   updated.

## Open questions

- **P10, for the user (B-53), verbatim from `cycles/c003/rule-review/P10.md` §2:** "Does the $1,000 / $10,000 budget
  include (a) shipping, (b) sales tax? (c) May a design rely on a site-owned instrument without pricing it, as the
  phone is excluded (B-43)?"
  - P10's context: "at 7.53% both tiers hard-fail today (LoFi 65.5 → 32.2, HiFi 59.6 → 29.6)".
  - Fixer's live-tree update, 2026-12-05: with the HiFi rev 2 BOM ($8,623.90) the HiFi landed total is $9,273.28,
    under $10,000. The LoFi landed total is $1,016.53, which would still hard-fail.
  - If the user says yes to (a) or (b), the metric becomes the landed total with target and zero unchanged, logged
    under Rule changes.
- **P6, for the user (B-53), verbatim from `cycles/c003/rule-review.md`:** "with all cloud traffic off (a site that
  forbids egress), LoFi's simulated before-commit catch rate falls from 0.717 to 0.551. Is cloud egress allowed at
  the sites the LoFi kit is meant for?"
- **Hosts that would close UNVERIFIED items:**
  - **taxfoundation.org:** the 0.0753 sales tax rate.
  - **iris.who.int or www.who.int (9789240011311-eng.pdf):** the WHO LBM4 barrier-or-decontaminate text. With an
    enclosing cover product, it could justify rescoping R-SAF-2.
  - **www.tandfonline.com** (answers 403 to curl): the Wickens & Dixon 2007 0.70 crossover (R-AI-6 context).
  - **apps.dtic.mil** (AD1197234): the only candidate source for HiFi R-DSP-3 2.0.
  - **projectaria.com** (Aria Everyday Activities "Read and wait" IMU): a reading-specific head-rate median for
    `read_head_rate_dps`.
  - **www.iso.org and cdn.standards.iteh.ai:** the ISO 12312-1:2022 category-0 bound. It is known only in the 2013
    edition, via Loureiro & Ventura 2021 (PMC8086354).
