# Cycle 2 item perception-gap-records: Perception-gap records: published numbers for the ASSUMED channel leaves (zone recall, VLM step false detections, trained count error, connected-tool delivery rate)

Side lane, role researcher, backlog B-33 and B-52. Worker, three red-team lenses (sources, engineering, integrity) and this fixer report, 2026-12-04.

## Summary

The item now offers **two** citable candidate values and **three** documented null results. The worker had offered four candidates and one null result.

The red team refuted two candidates, and the fixer re-read the sources and confirmed both refutations:
- **LoFi zone.recall 0.477** is withdrawn. Its source metric is a per-track boundary F-measure. On that metric, a predictor that never detects a contact onset scores 0.394 (Yagi 2021 Table 1, "Fixed"), so 0.477 is not per-onset recall.
- **HiFi count.fp 0.137** is withdrawn. The simulator uses count.fp as P(wrong count | unresolved), while 0.137 is a resolved-but-wrong share. Its source's per-image accuracies are also not attainable on 146 images (CONFLICT).

What remains:

| Leaf | Result | Value | Pre-cycle design value |
|---|---|---|---|
| LoFi step.fp_per_min | candidate | **1.96**, at the LoFi's own one-crop-every-5-s cadence (was 1.20 at an 8-s clip cadence the LoFi does not use) | 0.1 |
| HiFi zone.recall | candidate | **0.57** | 0.85 |
| LoFi zone.recall | null result | none | 0.5 |
| HiFi count.fp | null result | none | 0.05 |
| HiFi tool.p | null result | none | 0.99 |

Both candidates grade 0.5 (derived, UNVERIFIED), and both are honest regressions in the simulator:
- HiFi zone 0.85 → 0.57: R-AI-4 −0.010.
- LoFi step 0.1 → 1.96: R-AI-4 −0.007.

The red team also found that context values stored in 0-1 units graded 1.0 when cited at a nearby design value. For example, 0.836 cited for HiFi zone.recall 0.85, or 0.505 for LoFi's 0.5. All context values are now stored in percent, per-hour or count units. A check of every spec at every current `ai.*` design value of both tiers finds no context key that grades above 0.

The concurrent HiFi design item already carries zone.recall 0.57, which this note supports, and count.fp 0.137, which it does not. The latter is reported under Issues left.

## Files

- `arglasses/data/perception-gaps.yaml`: 6 records, rewritten. Specs that back a design leaf: `gap-zone-interaction-headworn-enigma51.recall` (0.570) and `gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` (1.96). Everything else is context.
- `arglasses/research/perception-gaps.md`: F1-F6, rewritten. Null results list the verbatim queries, taken from the scout and worker transcripts. F5 holds a 5-seed re-run. F6 is the final leaf → record → grade table.
- `arglasses/cycles/c002/perception-gap-records.md`: this report.

No other file was touched. `designs/`, `assistant/`, `data/perception-channels.yaml`, `research/perception-channels.md`, `assistant/sim/model.yaml` and `research/INDEX.md` are unchanged by this item.

## Claims

Lens verdicts: S = sources, E = engineering, I = integrity. C = confirmed, R = refuted, U = unverifiable.

| # | Claim (worker) | Source | S | E | I | Fix (fixer) |
|---|---|---|---|---|---|---|
| 1 | Yagi 2021: Shan-Full Boundary Score 0.477, in-domain 0.681, balanced frame accuracy 0.746 / 0.836; "hand mask and object box given from ground truth" | https://arxiv.org/pdf/2110.10174v1#page=8 Table 1; #page=16 A.3 | C (values); R (ground-truth wording) | C (Fixed row omitted) | C | Values kept as `_pct` context. Fixed-baseline 39.4 and frame accuracy 50.0 added. Track counts 284 / 246 / 670 added from A.3 p. 16. Wording now says the masks are given as inputs: boxes annotated, hand masks from the authors' segmentation network. Fixer re-read Table 1 and A.3. |
| 2 | LoFi zone.recall candidate 0.477 (Boundary Score read as per-onset recall), grade 0.5 | same, Table 1 | R | R | C (grade arithmetic) with problem: Fixed 0.394 omitted | **Withdrawn.** The `recall` key is deleted, and LoFi zone.recall is a null result in F1 and F6. The per-onset bound on tracks with a change, 0.14-0.79 (derived), is too wide to back a value. |
| 3 | ENIGMA-51: HoloLens 2, 22 h, 14,036 interactions; first contact vs de-contact p-mAP 56.97 / 59.93 / 66.09 / 74.02, mean 66.41; AP Hand+State 73.31 | https://arxiv.org/pdf/2309.14809v2#page=8 Tables 3-4; #page=5; #page=7 | C (p-mAP is a two-class mean) | C (66.41 is the mean of all ten thresholds) | C | The src and notes say p-mAP is the mean over the first-contact and de-contact classes, and that 66.41 is the mean over the ten thresholds. Matching rule confirmed: \|predicted − true\| ≤ t (p. 7). |
| 4 | HiFi zone.recall candidate 0.57 (p-mAP at 1 s) vs ASSUMED 0.85 | same | C | C (rationale wrong) | C (rationale wrong) | Kept at 0.570. The 1-s rationale is reworded: the scorer credits a detection anywhere in the rest of the step, so 1 s is the conservative end, but looser p-mAP thresholds also credit predictions before the event, which the scorer refuses. |
| 4b | "Every trained egocentric contact figure found is 0.57-0.74; HiFi's 0.85 is optimistic by 0.11-0.28" | md F1; VISOR https://arxiv.org/pdf/2209.13064 (PDF p. 9 Table 4) | R | n/a | n/a | Now reads: event p-mAP 0.57-0.74, Yagi 0.68, per-frame VISOR 0.787, so optimistic by 0.06-0.28. Fixer re-read VISOR Table 4. |
| 5 | GlovEgo-HOI AP Hand+State 42.85-51.16 (30.25 zero-shot), so "gloves likely lower it further" | https://arxiv.org/pdf/2601.09528v1#page=6 Table 3; #page=4 Table 2 | R (inference) | C (values; inference unsupported) | C (values; inference unsupported) | Inference removed. The note now says only 16.56% of test hands are gloved, the real training set is 1,010 images, the base dataset (EgoISM-HOI) differs, and no glove penalty can be derived. Also added: GlovEgo Table 1 (p. 3) lists ENIGMA-51 without PPE annotations. |
| 6 | HoloLens 2 glove page: white / purple / blue nitrile pass, black fails; informational only | https://learn.microsoft.com/en-us/hololens/hololens-gloves | C | C | C | none |
| 7 | Pro2 Bench class counts reproduce the Table 6 constant baselines | https://arxiv.org/pdf/2606.04970v2#page=16, #page=17 | C | C | C | none |
| 8 | Zero-shot no-plan false interrupts per silent decision: GPT-5.6 0.168, Gemini 0.159, Opus 5 0.280 (EgoProactive); 0.370 / 0.357 / 0.533 (HoloAssist) | #page=22 Table 16, #page=21 Table 15, #page=16 Table 5 | C (0.168 is 3rd-lowest of 8) | C | C | Fixer re-solved all eight no-plan rows: 0.150, 0.159, 0.168, 0.280, 0.385, 0.560, 0.582, 0.612. Added `fp_per_silent_decision_median_all8` 0.332, the eight-row table in F2, and caveat (7): the rate is a lower bound. |
| 9 | LoFi step.fp_per_min candidate 1.20 (one decision per 8-s clip); 2.02 at the 5-s cadence | #page=3, #page=22; designs/lofi/design.md section 11 | C (arithmetic) with problem: wrong cadence, inconsistent 2.02 | R (cadence) | C (arithmetic) with problem: same | **`fp_per_min` = 1.96** = 0.168 × (12 − 0.346). 1.20 is renamed `fp_per_min_8s_clip` (context). 2.02 is deleted. Benchmark density is stored as 24.4 false interrupts per video-hour, with 31.4 h confirmed on p. 3. |
| 10 | Feldman: fine-tuned online VLM on EgoPER, step F1@0.5 93.6, 724 vs 694; untuned mistake F1@0.5 8.9; "5-s windows at 1 fps" | https://arxiv.org/pdf/2611.25567v1#page=7 | C (wording nit) | C | C | Now reads "growing windows whose end is extended by 5 s per call, sampled at 1 fps". Fixer re-read Sec. 3. |
| 11 | Wang 2025: count accuracy is the per-image exact-count share; YOLOv10-PVT + shearing 86.27 test; 146 images, 3,700 rebars | https://pmc.ncbi.nlm.nih.gov/articles/PMC12480898/ Tables 1-6 | C | C (transcription) but values inconsistent with the definition | C | `count_acc_*` tagged **CONFLICT**. Notes give the arithmetic: 0 of the 15 distinct test values are k/146, and each is 0.981-0.991 × AP50. They also note a validation set that the 80/20 split does not contain. Record renamed from "handheld" to "manually flown drone". Fixer re-read all tables and the text. |
| 12 | HiFi count.fp candidate 0.137 (1 − 0.8627) vs ASSUMED 0.05 | same; assistant/sim/perception.py counts block | C | R | C (arithmetic) with problem: do not cite | **Withdrawn.** The `fp` key is deleted; HiFi count.fp is a null result under the current semantics (F3). The share is kept as `wrong_count_share_resolved_pct_n25` 13.7, CONFLICT. All per-N shares are now in percent. |
| 13 | Ishikura: 3,064 TP, 6 FN, 0 FP of 3,070; wrong-count share 0.046 at N=24 | https://arxiv.org/pdf/2603.29363#page=10, #page=7 | C | C | C | Shares moved to percent (4.6% at N=24). The FN count moved to the notes, because a spec of 6 would pass the value check for HiFi `text.frames` 6. |
| 14 | Deol: 200 test images, 2,655 tools, 2,693 predictions, 41 FP, 3 FN; about 0.20 wrong-count share | https://pmc.ncbi.nlm.nih.gov/articles/PMC11265075/ | C | C (add locator) | C | Every src now carries "Results section, first paragraph", plus Table 1 and Fig. 2 in the notes. Share in percent (19.7). The FN count of 3 moved to the notes, because it would pass the check for `well.frames` 3. |
| 15 | Baumann: Mercedes-Benz line, 18 Bluetooth tools, "severe message loss", no rate | https://arxiv.org/pdf/2010.09087#page=5 | C | C | C | none |
| 16 | Tipparaju: 0% loss at 120 B / 9.5 Hz; under 1% with a microwave on | https://pmc.ncbi.nlm.nih.gov/articles/PMC8533907/ | C | C (wording) | C | Now reads "Fig. 6: most hosts reporting zero loss; zero for all hosts in the power-mode test". Fixer re-read. |
| 17 | tool.p null result; no record | data/perception-channels.yaml#chan-tool-ble; queries | U | C | C | The verbatim queries from scout 4 and the worker are now listed in F4. |
| 18 | Private what-if (300 runs, seed 7): LoFi R-AI-4 0.800 → 0.793; HiFi 0.858 → 0.852; count.fp 0.78 raises HiFi R-AI-4 | MEASURED in scratch | C (LoFi drift) | C (LoFi drift) | C | The fixer re-ran on the 2026-12-04 tree with 5 seeds × 300 runs, in memory (F5). The old numbers are superseded, and the table is labelled as a snapshot. |
| 19 | Each candidate grades 0.5 at its value; calc.sources 0 errors; pytest 216 passed | calc.sources.check | C | (blocker: context grades 1.0) | (major: same) | Context moved to percent, per-hour or count units. A collision loop over every spec × every current `ai.*` design value now finds only the intended `enigma51.recall` at 0.57. |

## Rule changes

none

## Fixes made

1. **Blocker, score-gaming path closed.** Every Yagi context value is now stored as `_pct`: 47.7, 39.4, 51.6, 44.0, 50.5, 68.1, 50.0, 74.6, 83.6. The Pro2 F1 values are `_pct` (60.2, 68.6). The rebar, screw and surgical shares are `_pct`, and the per-rebar error is per 1,000 (5.8). The benchmark false-interrupt density is per video-hour (24.4), and silent points per video-hour (145.3). Three small integer counts collided with integer design leaves (HiFi `text.frames` 6, `well.frames` 3): Yagi's 6-frame tolerance and the two FN counts. They are now in the notes. The YAML header states the rule.
2. **LoFi zone.recall withdrawn → null result.** The `recall` key is deleted from `gap-zone-contact-offtheshelf-epic`, and the record is relabelled context. Added: the Fixed-baseline 39.4 and the track counts. Notes, F1, Summary, F6 and Implications are rewritten. The worker's line "LoFi's 0.5 is about right" is deleted.
3. **HiFi count.fp withdrawn → null result.** The `fp` key is deleted. The resolved-but-wrong share is kept as `wrong_count_share_resolved_pct_n25` 13.7 (CONFLICT). The `count_acc_*` and derived per-N specs are tagged CONFLICT, with the k/146 and 0.98 × AP50 arithmetic in the notes. "Published directly" becomes "reports as". F3 explains the simulator semantics, the program convention (`chan-count-vlm-crop.fp` = 1.0) and the cycle-1 LoFi ruling.
4. **LoFi step.fp_per_min moved to the design's cadence.** It is now 1.96 = 0.168 × (12 − 0.346). 1.20 is kept as `fp_per_min_8s_clip`. The inconsistent 2.02 is deleted.
5. **Step caveats added.** A silent point excludes the 8 s after and the 2 s before each boundary (p. 3), so 0.168 is a lower bound. 0.168 is also the third-lowest of eight models. At the 5-s cadence, Opus 5 gives 3.26/min and the all-eight median gives 3.88/min. Added the eight-row table, `fp_per_silent_decision_median_all8` 0.332, `video_h_egoproactive` 31.4, and the authors' 500 ms decision loop (p. 6).
6. **ENIGMA recall src.** It now says p-mAP is the mean over two classes, and the 1-s rationale is rewritten against `score_run`. A new caveat (6) covers the two-class mean. The range now reads 0.57-0.74 event and 0.787 per-frame, optimistic by 0.06-0.28.
7. **Glove inference removed** from the md F1 bullet and the ENIGMA caveat (4).
8. **Wording fixes.** Yagi inputs now read "given as inputs (hand masks from the authors' segmentation network)". The rebar camera is a "manually flown drone". The Feldman windows are "growing". Tipparaju now reads "most hosts zero" (Fig. 6).
9. **Locators added** to every Deol src.
10. **Verbatim queries.** F1, F2, F3 and F4 now list the literal search strings of scouts 1-4 and the worker, extracted from the workflow transcripts (`wf_ca6443a5-e18`).
11. **F5 re-run.** 5 seeds × 300 runs, in memory, on the current tree, with deltas reported. The table is labelled a snapshot, and the record notes carry the new numbers. F5 also reports that a higher count.fp raises count-type recall and R-AI-4, which is a simulator artifact.
12. **F6 and Implications** state that the concurrent HiFi item's count.fp 0.137 is not supported. New open question 7 asks about the Wang metric.

## Rejected review points

- **Engineering problem 3**, "rename fp to `wrong_count_share_resolved_n25`, keeping v 0.137": applied in part. A CONFLICT tag grades 0.5, the same as UNVERIFIED, so a 0-1 value of 0.137 would still give the count.fp leaf a 0.5 path. The share is stored as 13.7 in a `_pct` key instead.
- **Integrity problem 2** offered keeping the 0.477 recall with a caveat, and **integrity problem 3** offered keeping count.fp 0.137 marked "do not cite until the assistant/ fix". Not adopted. Both keep a citable value that the source does not support. The sources and engineering lenses' null results are the stronger fix, and acceptance 2 still holds: 2 candidates plus 3 documented null results cover all 5 leaves.
- **Engineering problem 2's alternative**, the chance-corrected recall 0.137 = (0.477 − 0.394)/0.606: rejected. A chance-corrected F-measure is still not per-onset recall, and the derived per-onset bound is 0.14-0.79. Picking a value inside it has no written mapping, which the item instructions forbid.
- **Sources problem 3**: the all-eight median is 0.332, not 0.333. From unrounded rates, (0.2798 + 0.3852)/2 = 0.3325.
- **Sources problem 2**: the benchmark density is stored as 24.4 per video-hour, not 0.41 per minute. A per-minute value would be a second, lower `fp_per_min`-shaped number citable for the LoFi leaf at grade 0.5.
- **Engineering problem 3**, "none of the 10 test-set count accuracies": there are 15 distinct test values across Tables 4 and 6. Table 6 is on the test set: its Shearing-baseline row equals Table 4's test 87.71 / 68.53 / 86.27. 0 of 15 are k/146.
- **Sources verdict on claim 6 (md F1)** cites VISOR as "p.8 Table 4". The table is on PDF page 9, and the program's `#page=` anchors are PDF pages, so p. 9 is kept.
- **Sources problem 1's statement** that "tracks with no contact change get credit when nothing is predicted" is an inference: the paper does not define the no-boundary case. The fixer uses it only as a hedged bound ("if the 39.4 floor is the share of no-change test tracks"). The refutation does not depend on it: a predictor with per-onset recall 0 scores 0.394.
- **Sources lens's description** "silent points exclude the 2 s before a boundary" is incomplete. A silent point also has no interrupt point inside its own 8-s clip, so the 8 s after a boundary is excluded too (p. 3). The engineering lens's fuller version is used.

## Checks

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/perception-gaps.yaml` → ok. 6 records with unique ids, and every spec v is a number.
- `python3 -m calc.sources` → `0 source errors; 635 data records`.
- `python3 -m pytest -q` → **314 passed**. A first run had 1 failure in `assistant/tests/test_real_procedures.py` (NTSB page pairs in `assistant/procedures/real/README.md`, a concurrent item's files). It passed on re-run after that item's edit landed.
- `calc.sources.check` collision loop: every spec of the file × every current `ai.*` numeric leaf of both designs, plus 0.5 / 0.1 / 0.85 / 0.05 / 0.99 / 0.137 / 0.477. Exactly one key grades above 0: `gap-zone-interaction-headworn-enigma51.recall` at 0.57 → 0.5, as intended. `enigma51.recall` at 0.57 → (0.5, None). `step...fp_per_min` at 1.96 → (0.5, None). The withdrawn keys now fail (`...offtheshelf-epic.recall` at 0.477 → no spec; `...rebar-uav-trained.fp` at 0.137 → no spec). The old gaming paths fail too (`frame_acc_balanced_trained_in_domain_pct` at 0.85 → 0, says 83.6; `boundary_f_iou_heuristic_pct` at 0.5 → 0).
- Primary sources re-read by the fixer with curl + pdftotext or the PMC OAI API: arXiv 2110.10174v1 (Table 1 p. 8, Secs. 4.2-4.4, A.3 p. 16); 2309.14809v2 (Sec. 4.1 p. 7, Table 3 p. 8); 2209.13064 (Table 4, PDF p. 9); 2601.09528v1 (Tables 1-3, pp. 3, 4, 6); 2606.04970v2 (pp. 3, 6, 22); 2611.25567v1 (Sec. 3); PMC12480898 (Tables 1-6, metric, split, drone); PMC11265075 (Results); PMC8533907 (Secs. 3.1-3.2). Web searches used: 0.
- **Private what-if (F5)**: `simulate(tier, 300, seed, write=False, params=<in-memory copy>)` with `ARGLASSES_OUT` in scratch. Mean of seeds 7-11 (seed-7 value in brackets):

  | Tier | Params | R-AI-4 | R-AI-5 | Other |
  |---|---|---|---|---|
  | LoFi | as is | 0.794 (0.797) | 0.703 (0.700) | FA/h 0.90, asks/h 3.39 |
  | LoFi | step 1.96 | 0.786 (0.790) | 0.696 (0.694) | asks/h 3.28 |
  | HiFi | pre-cycle (0.85, 0.05) | 0.865 (0.865) | 0.793 (0.797) | aseptic-type recall 0.887 |
  | HiFi | zone 0.57, count 0.05 | 0.855 (0.857) | 0.784 (0.791) | aseptic-type recall 0.673 |
  | HiFi | current tree (0.57, 0.137) | 0.854 (0.855) | 0.783 (0.789) | count-type recall 0.950, against 0.944 at 0.05 |
  | HiFi | count.fp 0.78 | 0.857 | n/a | count-type recall 0.984, FA/h 0.70 |
  | HiFi | count.fp 1.0 | 0.859 | n/a | count-type recall 1.000, FA/h 0.73 |

  Seed-to-seed SD of R-AI-4: 0.002-0.006.
- **Private scorecard** (BRIEF command, 100 runs, current tree with concurrent edits, nothing written to `eval/`): LoFi **66.6** (claimed 92.1, evidence 54.5%); HiFi **60.7** (claimed 89.6, evidence 51.3%). Simulated rows:
  - LoFi: R-AI-4 0.822, R-AI-5 0.717, R-AI-6 0.97/h.
  - HiFi: R-AI-4 0.863, R-AI-5 0.781, R-AI-6 0.62/h.

  No design cites a `perception-gaps.yaml` key yet, so this item's files do not move the score this cycle.

## Issues left

1. **designer-hifi: `designs/hifi/params.yaml` `ai.channels.count.fp` is 0.137**, set by the concurrent HiFi item with a derived src citing Wang 2025. That value has no simulator meaning: count.fp = P(wrong | unresolved). The source's accuracies are also CONFLICT, and in the simulator the change raises count-type recall (0.944 → 0.950) instead of costing anything. Fix: revert to ASSUMED (FM-16), or use the always-answer convention 1.0 with the counter's abstention rule stated. Acceptance: the count.fp src no longer derives from PMC12480898, `python3 -m calc.sources` reports 0 errors, and design.md says what the counter emits when the gate is not found.
2. **engineer (`assistant/sim/perception.py`): count model.** Add a resolved-but-wrong branch that grows with N (anchors: the Ishikura power rule; Wang, CONFLICT), and draw the unresolved wrong count independently of the true count. Acceptance: a test at a fixed seed shows that raising count.fp never raises count-type recall or R-AI-4, and that count.fp 1.0 does not score above 0.
3. **designer-lofi: re-cite `ai.channels.step.fp_per_min`** as `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min` with v 1.96. Acceptance: calc.sources 0 errors, the leaf grades 0.5, `trust_sequence` stays false, and design.md states the 5-s cadence and that 1.96 is a lower bound.
4. **designer-hifi: re-cite `ai.channels.zone.recall`** as `data/perception-gaps.yaml#gap-zone-interaction-headworn-enigma51.recall` (v 0.57), so the src carries the 1-s rationale and the two-class caveat. Acceptance: the leaf grades 0.5 and calc.sources reports 0 errors.
5. **integrator: rebuild `research/INDEX.md`** to list `research/perception-gaps.md`. Acceptance: INDEX lists the note.

## Follow-ups

- **researcher:** obtain ICMI 2026 "Great! The Next Step Is..." (DOI 10.1145/3776574.3831228) once erichorvitz.com or dl.acm.org (without the browser challenge) is reachable, and add a direct VLM step false-detection record. Acceptance: a record whose `fp_per_min` src cites a table in that paper.
- **researcher:** ask the Wang 2025 authors, or find their code, for how rebar-count accuracy was computed and where the validation set came from. Acceptance: the CONFLICT tags are resolved or kept with the authors' answer quoted.
- **measurement (M25 / FM-17):** staged gloved hand-in-zone breaches in a biosafety cabinet. This replaces the LoFi null result and the HiFi candidate.
- **measurement (M25):** Haiku 5.5 at one crop per 5 s, with and without a 2-of-3 debounce, counting false "step complete" answers per silent poll, including polls just after a boundary.
- **measurement (FM-16):** per-gate exact-count share and empty-bay nonzero share for the tiled YOLO26s, and what it emits when the gate is not found.
- **measurement (FM-12):** delivered vs applied readings for the wrench and the balance.

## Open questions

1. Which `fp_per_silent_decision` should back the LoFi? GPT-5.6's 0.168 (the stored value, median of the three proprietary models), Opus 5's 0.280 (same vendor as Haiku 5.5; 3.26/min) or the all-eight median 0.332 (3.88/min)? Only a Haiku 5.5 measurement settles it.
2. Did ENIGMA-51 and FineBio participants wear gloves? GlovEgo-HOI's Table 1 says only that ENIGMA-51 has no PPE annotations. Check the FineBio GitHub dataset card and the ENIGMA-51 supplementary material.
3. Hosts that would verify more:
   - media.norbar.com (NorTronic handbooks 34472 / 34399);
   - mt.com (MT-SICS manual);
   - link.springer.com (Rondón et al. 2017: is its BLE loss measured or simulated?);
   - amslaurea.unibo.it, ispe.org, ceur-ws.org and ai.jmir.org (see the md, open question 8).
4. Concurrency note: the HiFi params changed during this item. The F5 numbers are a snapshot, and the integrator should rerun on the final tree.
