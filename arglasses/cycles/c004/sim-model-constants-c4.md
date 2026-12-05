# Cycle 4 item sim-model-constants-c4: Model-gap research: sourced derivations for the ASSUMED simulator constants, with a ready model.yaml patch for cycle 5

Fixer report, 2026-12-05. Role: researcher side item, backlog B-28, B-31, B-50. The integrator reads this report.
The research is in `research/sim-model-constants-c4.md`, the records in `data/sim-model-constants-c4.yaml`.

## Summary

The worker found one constant with a ready model.yaml hunk, `f_still` 0.5 -> 0.84, and graded it derived (0.5). All
three red-team lenses rejected the "lower bound" mapping behind that grade. Two of them called it a major problem.

The fixer agrees. 0.84 is a sourced number: the share of Wrench whole-task head-rotation samples (arXiv 2407.02636v2,
Table III row E) below each camera read's critical speed, 0.38 x character angle / 4 ms. But whether frames during a
label read are stiller or faster than the whole task is not established:
- reading stabilises the head;
- head translation (the same paper's row D), the hand-held item, and reads that fire while the item is being handled
  all move the image.

Under CYCLE.md P15 that makes the value an assumption.

**Result.** The default hunk now carries ASSUMED (grade 0, no score change). A derived alternative (grade 0.5) is
spelled out for the integrator to adopt only if it rules the mapping derived. The fixer advises against that ruling.
- **Inert in both tiers.** The constant is still inert at HEAD 65b92c3: sims are byte-identical at 0, 0.5, 0.84 and
  1.0, both tiers.
- **Why it is inert.** The fixer found that the current per-frame blur model saturates the k-of-n vote.
- **Engineer specification.** One still/moving draw per read event, previewed privately at two seeds. It makes the
  constant live in LoFi: at 0.84, R-AI-5 falls by about 0.03 and R-AI-8 by about 0.03; at 0.5 they fall by about 0.1.

The other fixes:
- the Wrench hours (3 x 10 min per volunteer, not 45 h);
- the unsourced headset mass, removed;
- the B-31 "artifact" wording;
- the HOI-DETR metric mixing;
- Chan's augmentation-plus-background-class condition and its read-loss caveat;
- the BioVL-QR wording, and its unverifiable zenodo DOI, withdrawn;
- the in_view_display double-count caveat;
- the defocus restatement and the HiFi f-number gap.

**Rule 7 cut-down stands.** No constant reaches a graded ready hunk by default.

## Files

| File | Change |
|---|---|
| `research/sim-model-constants-c4.md` | Fixer pass: Summary, Finding 0 (new base 65b92c3), Finding 1 (mapping, caveats, per-event specification and preview), Findings 2-6 wording fixes, the hunk (default ASSUMED, derived alternative in precondition 4), the text-only additions, the Rules-changes draft, Rule 7, Implications, Open questions, Sources |
| `data/sim-model-constants-c4.yaml` | 7 records. Wrench record: name, recording_h src, 5 new specs (wrench_minutes_per_volunteer, wrench_lateral_velocity_p50_mps, wrench_lateral_weibull_shape, wrench_lateral_weibull_scale_mps, angvel_running_avg_0p1s_retained_frac), notes. Critical-speed record: input paths on two derived specs, mapping notes rewritten. Chan notes. HOI-DETR: vendor, 2 new specs (f1_h1st_iou_heuristic_pct, f1_h1st_joint_pct), notes. BioVL-QR: name, `coded_objects_per_min_max` renamed `objects_per_min_max`, recall src, notes |
| `cycles/c004/sim-model-constants-c4.md` | this report |

No other repo file was edited. Concurrent lanes' WIP commits (b1e176a, d40861e) captured intermediate versions of the
two item files. The working tree holds the final versions.

## Claims

Lenses: S = sources, E = engineering, I = integrity. C = confirmed, R = refuted, U = unverifiable.

| # | Claim (worker) | Source | S / E / I | Fix |
|---|---|---|---|---|
| 1 | f_still is inert at HEAD: the moving share is evaluated at 10 deg/s, blur 0.14 of the smallest character < 0.38, so moving_ok = 1; sims byte-identical at 0-1.0 | perception.py p_text_frame; private runs | C / C / C | None. The fixer re-confirmed at 65b92c3: byte-identical at 0, 0.5, 0.84, 1.0, both tiers |
| 2 | Wrench Table III row E: P50 10 ... P100 550 deg/s, log-normal 1.38 / 10.20, KS 0.01; 33 volunteers, 45 h, 500 Hz | arXiv 2407.02636v2 | C (45 h flagged) / C / R (45 h) | Fixed: 45 h is the whole three-application dataset. Each volunteer spent 3 x 10 min in Wrench (Fig. 3), about 16.5 h in all. New spec `wrench_minutes_per_volunteer` |
| 3 | Critical speed 27.2-96.8 deg/s; read mean 0.838 (0.761-0.948); HiFi camera reads 0.829 | derived from procedures, designs, Wrench fit | C / C / C | None. Fixer recomputed at 65b92c3 with the P14(b) counted tools: 36 reads, 0.8385; HiFi 29 reads, 0.8285 (same 7 tool reads) |
| 4 | f_still hunk (derived) raises sim_model_grade 0.267 -> 0.300, LoFi 62.6 -> 63.0, HiFi 60.8 -> 61.1, claimed unchanged; src grades 0.5 | private runs, calc.sources | C / C (numbers) / C (numbers) + I problem 1 major | Fixed: the default block's src now starts "ASSUMED:" (grade 0, no score change). The derived alternative is kept as precondition 4, conditional on an integrator ruling. New numbers at 65b92c3 in Checks |
| 5 | Per-frame engineer preview (moving_ok 0.2): f 0.5 LoFi R-AI-4/5/8 0.790/0.667/0.690 ...; f 0.84 ...; per-read form ... | private patched copies, seed 7 | C (per-read U) / numbers C, inference R / U | Fixed: labelled "superseded". The inference "the per-read form is the better model" is withdrawn: under the per-frame vote the two forms differ by 0.1 % in read success. Replaced by a per-event preview at two seeds |
| 6 | Reading is head-stabilised and seated reading gives yaw -1.6 +- 3.6 deg/s, so 0.84 is a lower bound for reads | arXiv 2504.13060; Poudel record | U / R / R | Fixed: "lower bound" removed everywhere. The direction is stated as not established, with both sides (row D translation, item handling, read timing) and an ASSUMED Monte Carlo illustration (0.84 -> 0.75). Poudel worded as a one-axis signed mean with unstated spread |
| 7 | Chan 2024 visibility 231/265, 143/265, 72/72, 32/37; wrong label 0.013 / 0.008 with the background class, vial 0.147 and pooled 0.064 without | PMC11496812 | C / C (+ caveat) / C (+ wording) | Fixed: "with image augmentation and a background image class" throughout. The vial denominator 143 -> 123 caveat is added (likely a 14 % read loss; the paper does not say) |
| 8 | HOI-DETR F1inter 90.7 / 95.5; nearest-box 86.1, so interaction error 0.045-0.139 | arXiv 2606.17384v1 | F1inter C, nearest-box R / C (+ metric caveat) / C (label wrong) | Fixed: 1 - F1inter (Table 2) is kept separate from 1 - F1 h->1st (Table 8). IoU 93.0 and joint 95.6 added as specs. Fouhey added; "Tables 2, 5, 8" -> "Tables 2 and 8" |
| 9 | Loft 2013 Table 1: PM error 0.12 -> 0.01, 0.38 -> 0.04; 2.40-4.56 s; 20 s window | PMC4428576 | C / C / C | None |
| 10 | B-31 absolute-window preview (0.88 / 1.86 s) raises R-AI-8 only through an omission-cue artifact | private run.py patch, 1eccb8a | numbers C, framing U / U / U | Fixed: "artifact" replaced. The rise comes from omission cues whose timeliness rests on the unsourced 0.5 s omission trace duration, and Loft 2013 suggests such a cue may be timely. Labelled as 1eccb8a numbers, not rerun |
| 11 | EgoTextVQA 1,800 / 5,063; BioVL-QR 0.85-2.93 coded objects/min, Micro QR recall 60.9 % | arXiv 2502.07411v2; 2404.03161v3 | C (+ 2 wording caveats; DOI U) / C / C | Fixed: "objects" not "coded objects" (spec renamed). Recall columns quoted as the paper heads them, with the caption's cm2. The zenodo DOI is withdrawn as UNVERIFIED; the project page is named instead |
| 12 | Land 1999: fewer than 5 % of fixations to irrelevant parts | GitHub copy p.1315 | C / - / C | None |
| 13 | Defocus thin-lens specification; LoFi factor 0.26 at 90 mm; inert | rpi-camera-module-3 record; ocr_degrade.json | C (restatement) / C (HiFi focal length derivable) / C | Fixed: Finding 6 now opens by saying it restates model.yaml's relation. HiFi focal length is about 4.57 mm, derivable (under a stated assumption); only the f-number is missing |
| 14 | calc.sources 0 errors; one warning, inject_p | run | C / C / C | None (fixer rerun: 0 errors, 1 warning inject_p, 749 records) |
| - | Headset weighs about 0.85 kg (in note and record) | none | U / problem / problem | Removed. "Heavier than glasses, mass not stated in the paper; net bias direction unknown" |
| F1 | (fixer) Per-event draw at 0.84, q = 1: read success 0.882 (2 of 5), 0.895 (2 of 6); per-frame 0.9988 / 0.99982 | binomial arithmetic | - | New, in Finding 1 and the hunk note |
| F2 | (fixer) Wrench row D, median 0.076 m/s, isotropic (ASSUMED): transverse image rate 5.3-10.7 deg/s at 600-300 mm; with rotation, read mean 0.84 -> 0.754 | arXiv 2407.02636v2 Table III row D; Monte Carlo, 400,000 samples | - | New, labelled ASSUMED illustration |
| F3 | (fixer) Per-event preview at 65b92c3, seeds 7 and 8 (table in Finding 1); f_still = 1 byte-identical to HEAD | private patched copies | - | New |
| F4 | (fixer) HiFi IMX378 focal length about 4.57 mm = 4056 x 1.55 um / 2 / tan 34.5 deg, if the 69 deg HFOV spans the full width (rectilinear) | data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af | - | New, the assumption stated |

## Rule changes

None applied; model.yaml belongs to the simulator item this cycle. Proposed for cycle 5 (Rules-changes draft in the
note):
- `f_still`: v 0.5 -> 0.84. The src stays ASSUMED and now carries the sourced inputs, the reasons it is ASSUMED and
  the B-50 replacement measurement. Grade 0 -> 0. Derived alternative: grade 0.5, only on an integrator ruling.
- Text only: note additions for `in_view_display`, `assoc_err` and `cue_lead_frac`, and replacement-measurement src
  text for `bg_read_per_min` (it stays ASSUMED). No value changes.

## Fixes made

1. **f_still mapping (I major, E major, S minor).** The default hunk src now opens "ASSUMED: 0.84 is the whole-task
   head-rotation share ... the direction of the difference ... is not established". It names every input (Wrench row
   E fit, row D translation, the critical-speed record) and keeps the B-50 "Replace with". The derived alternative is
   given as two exact string replacements (precondition 4). The fixer tested both: the default grades 0 and the
   alternative 0.5 at 65b92c3, no warnings. "Lower bound" was removed from the Summary, Finding 1, the Rules-changes
   draft, Rule 7, Implications, Open question 1 and the data notes. The cue_prevention precedent is distinguished.
2. **Translation and read timing (E).** Finding 1 and the data notes now give the two sides. Row D specs were added to
   the Wrench record, plus the ASSUMED Monte Carlo illustration (0.84 -> 0.75; fixer-reproduced; the reviewer's
   0.83 -> 0.74 was over HiFi's 29 reads).
3. **Per-frame saturation (E major).** The engineer follow-up now specifies one still/moving draw per read event.
   The "mean is the right aggregate because p_text_frame is linear" sentence is replaced: linear under a per-event
   draw, not under the per-frame vote. The "per-read form is the better model" inference is withdrawn. A per-event
   preview was run at seeds 7 and 8 (Finding 1 table). The patch's own generator is seeded from the main stream's
   state without consuming it, so f_still = 1 is byte-identical to HEAD (checked).
4. **Wrench hours (S, I).** 45 h is the whole dataset. Wrench is 3 x 10 min per volunteer (Fig. 3), about 16.5 h.
   Fixed in the record name, `recording_h` src, the new spec, notes, Finding 1 and the hunk src.
5. **Headset mass (S, E, I).** Removed from the record notes and Finding 1. Both effects of the headset are now stated
   as unmeasured, with the net sign unknown.
6. **Poudel wording (S).** Now a one-axis signed mean whose spread type is not stated; it no longer supports a bound.
   Added the paper's own aim ("possibly adverse", "rapid head rotation"; abstract "high degree of user mobility").
7. **Exposure sentence (E).** Implications now say: with a per-event draw, 2 mm-label read success would rise from
   0.82 to 0.92 going from 4 ms to 2 ms; under the current per-frame model, by under 0.6 %.
8. **B-31 framing (S, I).** "Artifact" is replaced in Finding 2 and the cue_lead_frac text addition. B-31 must decide
   the omission rule and source the omitted step's duration. The preview is labelled as 1eccb8a numbers.
9. **HOI-DETR (S, E, I).** Metrics separated (Table 2 F1inter vs Table 8 F1 h->1st). IoU 93.0 and joint 95.6 specs
   added. Authors and Sources fixed. Finding 4 table and the assoc_err text updated.
10. **Chan condition (I) and read loss (E).** "Image augmentation and a background image class" everywhere. The
    143 -> 123 vial-denominator caveat is added to the record notes, Finding 4, the assoc_err text and Implications.
11. **in_view_display double count (S, E, I).** Finding 3 and the ready-to-paste text now say the product holds only
    if Chan's rate is part (b) alone; otherwise the bracket is Chan's own 0.54-0.87.
12. **BioVL-QR (S).** "Objects" (spec renamed `objects_per_min_max`; no other file cites it). Recall columns quoted as
    in the paper. The zenodo DOI is withdrawn (UNVERIFIED) and replaced by the project page the paper names.
13. **Defocus (S, E).** Finding 6 opens as a restatement. The HiFi gap is narrowed to the f-number; the focal length is
    about 4.57 mm, with its assumption stated. Open question 8 is narrowed.
14. **bg_read_per_min CI (E).** The Poisson +/-0.05 is qualified (one setting, no clustering). The planned-n cell and
    the src text now ask for a negative-binomial or session-bootstrap CI.
15. **Input paths (E).** `wrench_share_below_wcrit_hifi_camera_reads` and `..._xheight_variant` now name data-record
    inputs. The x-height variant is marked context only.
16. **Base moved.** HEAD moved during the cycle, so the private runs were repeated on 65b92c3 (Finding 0, Rules-changes
    draft). The worker's 1eccb8a tables are kept and labelled superseded. Stale "working tree" references were updated
    (the P4b block and the cue-window lower bound are at HEAD).

## Rejected review points

- **S problem 6, partly: "Table 3's columns are code sizes in cm^2, not cm".** The paper is inconsistent. Sec. 3.1 says
  "three sizes of QR Codes: 1cm, 2cm, and 3cm", and Table 3's header reads "1cm 2cm 3cm"; only the caption says
  "measuring 1cm2". The spec now quotes the header and notes the caption, rather than relabelling the columns as areas.
- **I problem 1, framing only: "0.84 is a pick at the end of a one-sided bracket [0.84, 1]".** With E's translation
  point there is no established one-sided bracket; the direction is unknown in both senses. The outcome (ASSUMED) is
  the same.
- **I problem 1 fix option "keep v 0.5".** The default block uses v 0.84 with an ASSUMED src. 0.84 is the one sourced
  estimate of the quantity's size, and 0.5 has no source; the constant is inert, so the value changes no number today.
  The integrator can still choose 0.5 (the block's src would then need its "Inputs" sentence reworded).
- **E problem 7, partly: "the focal length can be derived: 4.57 mm".** The arithmetic is right. It assumes the vendor's
  69 deg HFOV spans the full 4056-px width with a rectilinear lens, which the Luxonis page does not state. So it is
  recorded as derivable under that assumption, not as a recorded value.
- **E Chan caveat, partly: "the background class turned about 20 wrong labels into no-label events".** The paper does
  not say why the vial denominator falls from 143 to 123. The note gives this as the likely reading, not as a fact.
- **E refutation of claim 5, on the preview's sensitivity.** The fixer accepts that the per-frame mean-vs-per-read gap
  was noise. Under the specified per-event draw the question reopens: HiFi R-AI-5 is lower per read at both seeds by
  0.016-0.019, while LoFi shows no consistent gap. So the note says "not resolved" rather than "noise".
- **S problem 1 fix (keep derived, reword Poudel).** Superseded by the stronger I/E fix (ASSUMED). The Poudel
  rewording was applied anyway.

## Checks

| Command / check | Result |
|---|---|
| `cd arglasses && python3 -m calc.sources` (working tree, final files) | 0 source errors; 1 warning (assistant/sim/model.yaml inject_p, not this item's); 749 data records |
| `yaml.safe_load(data/sim-model-constants-c4.yaml)` + every spec has v and src | list of 7 records; all specs {v, src} |
| `python3 -m pytest -q eval/test_sources.py assistant/tests/test_sim_honesty.py calc/test_weargate.py` | 123 passed. No Python was changed, so the full suite was not rerun; the integrity reviewer ran it on the worker draft: 1280 passed, 1 skipped |
| Embedded hunk vs tested block | byte-equal; its src equals the src run in the `hdef` snapshot. The precondition-4 replacement of the embedded src equals the `hder` src |
| `calc.sources.check(src, 0.84, scope='model')` at 65b92c3 | default (0.0, None); derived alternative (0.5, None) |
| `calc.sources` in both hunk snapshots (65b92c3 + fixed data file) | 0 errors, 1 warning (inject_p), 749 records each |
| `calc.metrics.sim_model_grade()` at 65b92c3 | HEAD 0.28125 (4.5/16); default block 0.28125; derived alternative 0.3125 (5.0/16) |
| Read statistics (scipy, procedures at 65b92c3) | 36 reads (17 labels, 19 values); w_crit 27.2-96.8; mean F 0.8385 (0.7615-0.9485); HiFi tool_reads = 7 (AM-1 torque_final, AM-3 install_filter, WL-1 primer f/r, WL-2 t1-t3), camera mean 0.8285; LoFi k 2 of n 5, HiFi k 2 of n 6 |

**Private sim/score runs** (`git archive 65b92c3` in scratch dirs, `ARGLASSES_OUT=$(mktemp -d)`,
`python3 -m assistant.sim.run --runs 100 --seed S` then `python3 -m eval.score --quiet`; "identical" = `cmp` of
sim_<tier>.json against the HEAD run at the same seed):

| Variant | Seed | LoFi score / claimed | LoFi R-AI-4/5/6/7/8 | HiFi score / claimed | HiFi R-AI-4/5/6/7/8 | Sims vs HEAD |
|---|---|---|---|---|---|---|
| HEAD 65b92c3 (f_still 0.5) | 7 | 62.2 / 86.1 | 0.721 / 0.588 / 1.25 / 3.73 / 0.609 | 59.6 / 89.0 | 0.785 / 0.724 / 0.98 / 4.42 / 0.737 | - |
| f_still 0 | 7 | 62.2 / 86.1 | same | 59.6 / 89.0 | same | identical both |
| f_still 1.0 | 7 | 62.2 / 86.1 | same | 59.6 / 89.0 | same | identical both |
| default hunk (ASSUMED, 0.84) | 7 | 62.2 / 86.1 | same | 59.6 / 89.0 | same | identical both |
| derived alternative (0.84) | 7 | 62.6 / 86.1 | same (evidence 0.37 -> 0.38) | 59.9 / 89.0 | same (evidence 0.38 -> 0.39) | identical both |
| HEAD 65b92c3 | 8 | 61.8 / 85.2 | 0.715 / 0.565 / 1.31 / 3.73 / 0.585 | 59.8 / 89.3 | 0.79 / 0.731 / 0.93 / 4.39 / 0.745 | - |
| per-event patch, f_still 1.0 | 7 | 62.2 / 86.1 | same as HEAD | 59.6 / 89.0 | same as HEAD | identical both |
| per-event patch, f_still 0.84 | 7 | 61.4 / 84.6 | 0.697 / 0.557 / 1.19 / 4.19 / 0.576 | 59.7 / 89.2 | 0.797 / 0.723 / 0.83 / 4.76 / 0.737 | changed |
| per-event patch, f_still 0.5 | 7 | 59.9 / 81.6 | 0.665 / 0.481 / 1.33 / 5.21 / 0.507 | 59.1 / 88.0 | 0.774 / 0.686 / 0.96 / 5.58 / 0.708 | changed |
| per-event patch, per-read F(w_crit) | 7 | 61.0 / 83.7 | 0.691 / 0.532 / 1.37 / 4.34 / 0.556 | 59.3 / 88.5 | 0.775 / 0.704 / 0.87 / 4.91 / 0.724 | changed |
| per-event patch, f_still 0.84 | 8 | 61.1 / 83.9 | 0.694 / 0.537 / 1.31 / 4.21 / 0.559 | 59.8 / 89.4 | 0.796 / 0.73 / 0.87 / 4.77 / 0.747 | changed |
| per-event patch, f_still 0.5 | 8 | 59.8 / 81.4 | 0.652 / 0.482 / 1.25 / 5.06 / 0.511 | 59.0 / 87.9 | 0.769 / 0.687 / 0.91 / 5.63 / 0.706 | changed |
| per-event patch, per-read F(w_crit) | 8 | 61.1 / 84.0 | 0.698 / 0.537 / 1.26 / 4.24 / 0.561 | 59.5 / 88.8 | 0.786 / 0.714 / 0.88 / 4.75 / 0.73 | changed |

**Re-check at the latest HEAD, 8803d49.** HEAD moved again while the fixer worked: engine.py and LoFi params.yaml
changed, while perception.py and model.yaml are unchanged. Seed 7, 100 runs, fixed data file overlaid:
- HEAD: LoFi 61.2 / 85.9, HiFi 59.6 / 89.0, R-AI-4..8 as at 65b92c3.
- f_still 1.0: sims byte-identical in both tiers.
- Derived alternative: sims byte-identical; LoFi 61.5 / 85.9 (R-AI evidence 0.35 -> 0.37), HiFi 59.9 / 89.0 (0.38 ->
  0.39); sim_model_grade 0.28125 -> 0.3125.

The constant is still inert, and the default block still changes nothing.

The per-event patch and the f_still settings exist only in scratch copies; nothing under `assistant/` was edited.
No web searches were used (0 of 4).

## Issues left

1. **Engineer, per-event blur draw (B-28 / B-50).** Replace the per-frame `F_STILL x q + (1 - F_STILL) x q x
   moving_ok` with one still/moving draw per read event in `perception.observe`. The draw needs its own generator so
   that f_still = 1 reproduces HEAD. Still probability is f_still, or the per-read F(0.38 x char angle / exposure).
   Moving frames read at 0.2 q.
   *Acceptance:* a unit test shows read success at f_still 0.84, q = 1, 2 of 5 is 0.882 +/- 0.01 over 10^5 draws; f_still
   = 1 gives byte-identical sims to the pre-change HEAD at seed 7; a seeds-7-and-8, 100-run before/after per tier is
   logged as a fidelity change (preview: LoFi score about -0.7 to -0.8 at 0.84).
2. **Cycle-5 model.yaml owner: apply the default `f_still` block** from `research/sim-model-constants-c4.md`
   ("Proposed model.yaml hunk") verbatim.
   *Acceptance:* calc.sources 0 errors; f_still grades 0; sims byte-identical at 0.5 / 0.84 / 1.0 at cycle-5 HEAD (or,
   if item 1 landed, R-AI-4..8 reported per tier); sim_model_grade unchanged.
3. **Integrator ruling on open question 1** (adopt the derived alternative or not).
   *Acceptance:* the ruling is recorded in the cycle-5 log with its reason. If derived, precondition 4's two
   replacements are applied, calc.sources grades 0.5, and the gain (+0.031 sim_model_grade) is logged as evidence-only
   non-progress in both tiers.
4. **Cycle-5 model.yaml owner: text-only additions** for `in_view_display`, `assoc_err` and `cue_lead_frac`, and the
   `bg_read_per_min` src replacement.
   *Acceptance:* calc.sources 0 errors; values unchanged; sims byte-identical; the bg_read_per_min src still contains
   ASSUMED.
5. **Pilot-protocol owner (B-50).** Add the `bg_read_per_min` row to `research/pilot-protocol.md` 7.3. In 7.3 "Not
   retired here", extend the `f_still` bullet with the per-read definition: the share of gyro samples below 0.38 x
   character angle / exposure within the read's frames, plus head translation logged alongside. The 5 deg/s split
   lives only in model.yaml's current f_still src, which the cycle-5 block replaces.
   *Acceptance:* both texts present, naming B-50, the planned n and a negative-binomial or session-bootstrap CI.
6. **B-31 engineer.** Decide whether an injected omission's 0.8 s voice cue can be timely, and source the omitted
   step's 0.5 s trace duration, before adopting an absolute cue window (0.88-1.86 s, Keshava 2024).
   *Acceptance:* a test shows an omitted step's cue is credited only under the stated rule; R-AI-8 before/after per
   tier.
7. **Designers (LoFi, HiFi).** Declare the text-channel association method (augmentation and background class,
   hand-object association, nearest box) and whether the wearer is instructed to present displays.
   *Acceptance:* a key in both params.yaml files with a src; the sim note maps assoc_err and in_view_display to a
   stated Chan 2024 row.
8. **HiFi designer.** Record the IMX378 module's f-number (and its focal length, if published) in `data/hifi-parts.yaml`
   with a URL.
   *Acceptance:* the record exists; calc.sources 0 errors.

## Follow-ups

- Issues 1, 2 and 4 are for the cycle-5 simulator / model.yaml owner, and issue 3 for the integrator. Apply 2 before 1
  so the f_still value is in place when the constant goes live.
- Re-run the B-31 absolute-window preview (Finding 2) at cycle-5 HEAD. The 1eccb8a numbers predate live step tagging
  and the cue window's lower bound.
- Host requests for the user (STATE.md decision): zenodo.org (refused; Wrench raw data, records/10836884, for the
  empirical share below each critical speed and the image-plane rate at a point ahead of the head);
  static-content.springer.com (Chan 2024 Supplementary Fig. 2: GoPro field and tilt); nishi10mo.github.io (BioVL-QR
  videos; the sources reviewer could not reach it); core.ac.uk or lup.lub.lu.se (Hansson 2006 assembly head
  velocity); www.cis.rit.edu (Gaze-in-the-Wild per-task head speeds).

## Open questions

1. Integrator: adopt the derived alternative for f_still (grade 0.5) or keep the default ASSUMED block? The fixer
   advises keeping ASSUMED: the read-vs-task direction is not established, and P15 refutes a derived src that
   describes an assumption without the word ASSUMED.
2. Do head translation and head counter-rotation during label reads cancel or add in the camera image? Only the
   Wrench raw data (zenodo) or the B-50 IMU bench with a translation log can say.
3. Mean or per-read f_still under a per-event draw? HiFi R-AI-5 is lower per read at two seeds (0.016-0.019); LoFi
   shows no consistent gap. More seeds are needed once issue 1 lands.
4. Can an injected omission earn a timely step_start voice cue (0.8 s) when its trace step lasts 0.5 s (unsourced)?
5. Chan 2024's GoPro field (Supplementary Fig. 2), which decides whether its visibility rate is part (b) alone.
6. The IMX378 module's f-number, and whether the 69 deg HFOV spans the full sensor width.
