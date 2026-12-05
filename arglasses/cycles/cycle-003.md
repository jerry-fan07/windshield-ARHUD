# Cycle 3: an orderable LoFi with the camera off the protector, HiFi rev 2, a grader that cannot be fed fake measurements, and the first build code

Date: 2026-12-05. Run in the split form of CYCLE.md. Before planning, a rule review adopted the 11 critique proposals
P1-P11, all as modified (`cycles/c003/rule-review.md`). Then came `plan.workflow.js` (8 items, including the first
builder slot under P1), eight concurrent `item.workflow.js` runs (worker, 3 red-team lenses, fixer), and six side
lanes through the same item workflow. Then came this integration. Five lanes landed before it; the sixth,
`ppocr-procedure-strings-bench`, was still running then. It landed afterwards (`069948b`, 2026-12-05), is added under
Side lanes and changes no score.

The scored tree is `8c8aeea` plus this integration's `eval/` (scorer patches, sims, reports) and `research/INDEX.md`.
Inputs: `cycles/c003/plan.json`, `results.json`, `side_lanes.json`, `side_items.json`, `orchestrator_notes.md`, the
item reports and `cycles/c003/critique.md`.

## Summary

- **The rules changed first, and they cost points honestly.** P1 adopted a build trigger: an orderable BOM within
  budget, not a score above 70. P2 brought the measurement form and the integration-ladder cap. P11 brought exact read
  sets and named inputs for derived sources. P10 made the budget parts-only and added a landed line, P5 added the
  z87 check and the wear gate, and P6 dropped R-AI-3 for LoFi. Applied to the unchanged cycle-2 designs, these rules
  move LoFi 65.5 -> 63.5 and HiFi 59.6 -> 58.7. **Evidence % is a new series:** it is now the mean over the union of
  the metrics' read sets. Under the old all-leaves mean it would read 53.6% / 51.2% today.
- **LoFi rev 1.2 (route C)** puts nothing on the Z87.1 protector. A TELESIN head strap carries the Camera Module 3 and
  the transmitter board, which removes the §5.6 modified-PPE blocker (critique #4).
  - The cost is 87 g on the head: R-WER-1 is 219 g against 130 g, an honest -1.4.
  - BOM $952.44 over 14 lines; worst case $984.27 under the named-seller rule. **LoFi stays build-triggered**
    (ruling below).
  - Acceptance is partly met: the Pi offer is unread (B-56), and only 5 of the 15 leaves are sourced (ruled below).
- **HiFi rev 2** applies the B-44 package:
  - voice compliance 0.95 (UNVERIFIED);
  - a Picus 2 LH-747041 as the second connected tool;
  - OAK-FFC 4P tag tracking with an IMX378 AF camera;
  - the Entris balance removed.
  BOM $9,414 -> $8,624, and R-AI-5 0.781 -> 0.839. The score rises +2.3 over the rules-only baseline. HiFi is
  **not** build-triggered: the IMX378 AF line grades 0 (ASSUMED price), and the $701 driver-board proxy line
  remains.
- **The first builder slot landed.** `build/lofi/` now holds a replay runtime with a G2 gateway backend, a dry-run
  bring-up check and the M28 RAM logger: 58 hardware-free tests, all output DRYRUN. It retires the gateway halves of
  "runtime (B-11)" and "bring-up (B-8)". The HiFi registration harness landed as a side lane (`build/hifi/registration/`,
  45 tests).
- **AI honesty, unscored this cycle.**
  - A live step-attribution mode (`assistant/live/`) ties reads to steps without the oracle. At 300 runs it gives LoFi
    0.667 / 0.521 / 0.565 and HiFi 0.759 / 0.691 / 0.750 (recall / before-commit / protected), against oracle 0.813 /
    0.694 / 0.719 and 0.882 / 0.839 / 0.859. The pre-approved cycle-4 switch costs LoFi 63.0 -> 60.4 and HiFi 61.0
    -> 58.2 on the reporting tree.
  - With egress off, LoFi misses R-AI-4, R-AI-5 and R-AI-8.
  - On real CaptainCook4D step timelines, the design gates ask 20-31 times an hour, against R-AI-7 targets of 10 and 5.
- **Integrity.** A fake-MEASURED src that paid +7.8 / +5.9 now costs -8.3 / -6.5. Name-only connected tools, unread
  leaves, zero or string pads and an ASSUMED z87 marking no longer pay. One lever is still open: 16 URL-sourced
  0.001-value pads lift LoFi +3.2 and HiFi +1.5 (P13, cycle-4 rule review).

Scores (history line before -> after):

| Tier | Score | Claimed | Evidence |
|---|---|---|---|
| LoFi | 65.5 -> **62.6** | 92.1 -> 88.9 | 53.7% -> 48.5% |
| HiFi | 59.6 -> **61.0** | 89.4 -> 92.0 | 50.6% -> 47.4% |

The LoFi fall is an honest regression: -2.0 from rules that stopped paying for unread and unmeasured leaves, and -0.9
from the design moving its camera off the protector. The HiFi gain is design progress: rev 2 +2.3, rules -0.9.

Critique findings addressed (`cycles/c003/critique.md`):
- Fully: #1 (the build trigger and builder slot), #4 (route C), #10 (loopholes; the tiny pads remain) and #14
  (R-AI-3 LoFi, sources for the targets).
- In part:
  - #2 (live attribution, unscored until cycle 4);
  - #3 (gateway path; the Android relay remains);
  - #6 (the wrong-well path is specified, not built);
  - #7 (P3 validate guard and baseline);
  - #8 (false 'next' sweep in live mode);
  - #12 (registration harness; the NorTronic parser, VIO adapter and FM-5 analyser remain);
  - #13 (the egress report shows the cloud dependency);
  - #16 (unscored landed line and kit tools total; the user question is open).
- Not addressed: #5 (B-28), #9 (P8 confirm switch, cycle 4), #11, #15 and #17.

## Items

Verdict counts are the fixer's final counts over the three red-team lenses (confirmed / refuted / unverifiable).
Quality is the item workflow's 1-5 rating.

### lofi-gateway-runtime (builder slot, B-11 gateway half + B-8 bring-up part): done, quality 4, verdicts 15 / 2 / 1

- **What changed.** New `build/lofi/{runtime, bringup, tests, README.md}`.
  - `lofi_runtime.py` replays a session JSONL through `assistant.session` and the cue renderer into a `mock`,
    `gateway` (men-g2-ble-gateway HTTP, route 4a) or `console` backend.
  - `lofi_bringup.py check` covers host, camera, gateway status, HELLO render and throttling; `m28` logs
    MemAvailable and swap-in. Each writes a DRYRUN P2(a)-form record.
  - Voice-word and HID foot-switch inputs map to `step_start`.
  - 58 tests, none needing hardware.
- **Fixes after review.**
  - Held ALERT and ASK blocks were dropped silently. Same-gate ASKs now merge, the RII ASK is placed last to keep its
    guard exemption, and every remaining drop is logged. In the 8-procedure x 49 sweep, silent drops went 127 -> 19,
    all reported.
  - Also fixed: long-token splitting, POSTs bypassing `http_proxy`, retry timing, provenance hashes, M28 `swpin_zero`
    and the README scope.
- **Acceptance:** met. "Runtime (B-11)" is retired for the gateway path; the Android relay remains. "Bring-up (B-8)"
  is retired for the gateway path; the phone leg and mount/clip CAD remain.
- Report: [cycles/c003/lofi-gateway-runtime.md](c003/lofi-gateway-runtime.md)

### lofi-rev1-2 (designer-lofi, B-57 + B-56): done, acceptance partly met, quality 4, verdicts 24 / 9 / 1

- **What changed.** `designs/lofi/{design.md, params.yaml, bom.csv}`, `data/lofi-parts.yaml`.
  - **Route C:** nothing is attached to the MCR OG110AF. A TELESIN GP-HMS-T04 strap carries the CM3, the Tx board
    and a printed carrier (head mass 132 -> 219 g).
  - **BOM:** 14 lines, $952.44.
    - New Monoprice Cat6 7 ft link cable ($3.79). Chums adult cord at $9.99 (Campmor). Condor pouch at its MAP
      price, $19.25. The Pi line is at the maker's read maximum price (Q9).
    - Worst case $984.27; headroom $15.73. That is $9.27 over the cycle-2 $975 margin, and $1,001.26 if
      seller-unknown listings count.
  - **Text and params:**
    - the G2 path text is corrected (Even installs the first enterprise image) and the community BLE gateway comes
      first;
    - M12 is a 1.5 mm rod on a headform;
    - BSL-2 protocol with B.5 quoted;
    - D3 goggle steps and parallax;
    - a gateway RAM row (ASSUMED 80 MB);
    - the label matcher and value parser are declared;
    - `step.fp_per_min` 1.96 re-cited.
  - R-AI-1 543 -> 583 ms (the Pi gateway's 50 ms queue replaces the 10 ms phone relay), still within 600 ms.
- **Fixes after review.**
  - `safety.retained` is back to ASSUMED (inputs assumed, breakaway cable, unretained protector).
  - Also corrected: the gateway container, the BSL-2 B.5 text, the enterprise firmware wording, the youth Chums cord
    and the pouch CONFLICT.
  - Engineering gaps closed: the Cat6 line, the gateway RAM line, temple-tap limits, the G2 battery and the carrier
    drawing.
- **Acceptance.** Order sheet: met (ruling below). Not met:
  - B-56 (PiShop's own offer and stock are unread);
  - B-57(5), the OCR crop rule;
  - B-57(6), 5 of 15 leaves (ruled below);
  - B-57(7), the seven-segment step.
  Private score 63.5 -> 63.0 -> 62.6 (the integrator's overlay reproduces 63.5 -> 62.6).
- Report: [cycles/c003/lofi-rev1-2.md](c003/lofi-rev1-2.md)

### hifi-rev2 (designer-hifi, B-44): done, acceptance partly met, quality 4, verdicts 25 / 3 / 1

- **What changed.** `designs/hifi/{design.md, params.yaml, bom.csv}`, `data/hifi-parts.yaml`.
  - Voice compliance 0.95, UNVERIFIED (FM-17 with a blocking UI).
  - A Sartorius Picus 2 LH-747041 (5-120 uL) in commanded mode is the second connected tool beside the NorTronic.
    The Entris II and the USB-RS232 adapter are removed.
  - The OAK-FFC 4P with 2x OV9282 and an IMX378 AF over USB, powered externally, replaces the OAK-D SR, the IMX519
    and the LAN kit.
  - Nominal BOM $8,623.90 over 30 lines. Conflicts-high $9,609.46 (margin $390.54). The driver board must quote at
    or below $1,091.54.
  - Landed: $9,273.28 nominal; at the conflicts high, $10,333.05 is over the cap.
  - Notes describing the old simulator are rewritten; the label matcher and value parser are declared.
- **Fixes after review.** The OAK-FFC 4P runs on Luxonis's recommended external power. The Picus record separates its
  two control modes, with a gravimetric check of the command unit. FFC module masses come from the docs catalog.
  IMX378 and Anker price highs are added.
- **Acceptance.**
  - BOM <= $8,700, R-SNS-1 16.8 >= 16, R-SNS-5 = 2 and calc.sources at 0 errors: met.
  - Private score 60.8 on the `81aafc4` scorer: 0.2 under the 61.0 target, because of later scorer changes (report
    §17). Integrated: 61.0 / 92.0.
  - Plan-E remainders: OCR detector input size, LCD recogniser, 1080p60/ROI latency, bank cables, DM-ADTTR-019 HDMI
    connector, 15 W mode and late warp.
- Report: [cycles/c003/hifi-rev2.md](c003/hifi-rev2.md)

### grader-measured-ladder (analyst, P2 a/b + P11 c + P1 grader half): done, quality 4, verdicts 16 / 1 / 0

- **What changed.** `calc/sources.py`, `calc/test_grading.py` (107 tests) and `designs/README.md`.
  - `measurement()` validates a P2(a) record and checks DRYRUN.
  - The integration ladder caps at LADDER_CAP 0.75.
  - P11(c) named inputs; STRICT_DERIVED stays False until the cycle-4 flip.
- **Fixes after review.** P2(a) tier binding, the acquired-date format, unit serial and measured-after-delivery checks,
  DRYRUN as a JSON key or behind a BOM, readings symlinks, per-tier method ids and the first-token ladder hop.
- **Effect.** The fake-MEASURED exploit now costs -8.3 / -6.5 instead of paying +7.8 / +5.9. The ladder alone takes
  LoFi 65.5 -> 64.8 and HiFi 59.4 -> 59.0 (item report, 100 runs). The "sourced" count falls (LoFi 18 -> 14, HiFi
  15 -> 10) with no src changed.
- Report: [cycles/c003/grader-measured-ladder.md](c003/grader-measured-ladder.md)

### grading-hygiene (analyst, P11 a/b + P10 + P5): done, quality 4, verdicts 39 / 5 / 1

- **What changed.** `calc/metrics.py`, `calc/params.py`, new `calc/weargate.py`, `assistant/sim/reads.py`,
  `calc/test_read_sets.py`, `calc/test_weargate.py` and `calc/test_budget.py`; patches to `eval/` (applied by the
  integrator).
  - P11(a): exact read sets, with a recording-proxy test both ways.
  - P11(b): an R-SNS-5 tool counts only with a priced part line, a covering range and a live interface.
  - P10: kind column, parts-only total, whole-cell BOM grading, unscored landed line.
  - P5: z87 check, plus a wear-gate status line on the scorecard.
- **Fixes after review.** Closed two levers: uncounted connected_tools entries, and zero or string pads in summed
  subtrees. P5 condition 3 is tightened. The wear-gate hash binds whole head-worn rows except the price read.
  Later-in-cell BOM tags are applied. Four interpretations await a judge ruling (Rule changes, J).
- **Effect on its base:** LoFi 65.5 -> 64.0 / 48.5%, HiFi 59.4 -> 58.9 / 46.8%.
- **Open:** the 0.001-pad lever (P13), and the P5 condition 3 vs P2(a) conflict (P12).
- Report: [cycles/c003/grading-hygiene.md](c003/grading-hygiene.md)

### requirements-audit (analyst, B-4, the red-team-heavy audit): done, quality 4, verdicts 72 / 11 / 4

- **What changed.**
  - In `requirements/requirements.yaml`:
    - R-AI-3 LoFi target null, weight 0 (P6);
    - R-DSP-6 HiFi 0.6 -> 0.548 D (tightened);
    - `reference.sales_tax_rate` 0.0753 (UNVERIFIED);
    - sources for R-DSP-3/4/5/6, R-SNS-1/3, R-AI-5/6/8 and R-SAF-2.
  - New `data/requirement-sources.yaml` (11 records).
  - The use-cases.md AM-4 row is relabelled "steps skipped without authorization" (NTSB AAR-04/01).
  - Kept, with probes: `ocr_min_px` 12 and `read_head_rate_dps` 10.
- **Fixes after review.** All in text, comments or data records; no target, zero or weight changed in the fix pass.
- **Effect:** LoFi 65.5 / 92.1 -> 65.5 / 92.0; HiFi unchanged. The R-DSP-4 ruling is below.
- Report: [cycles/c003/requirements-audit.md](c003/requirements-audit.md)

### live-step-attribution (engineer, P4b + critique #2): done, quality 4, verdicts 21 / 8 / 1

- **What changed.** New `assistant/live/` (attribute, match, source), `assistant/sim/untagged.py`,
  `assistant/sim/live_run.py`, `data/live-attribution.yaml` and 40 tests. Live mode runs with no oracle step and real
  strings only, and it is unscored.
- **Fixes after review.**
  - The design-declared exact matcher is used.
  - A repeated value no longer confirms a later step.
  - A tool reading of a later step's spec raises wrong_value.
  - A diagnostic shows that the unbounded pre-cue overlay inflates live R-AI-8 by 0.024 (LoFi) and 0.044 (HiFi).
- **Result:** live mode at 300 runs and bg 0.5/min, per the Summary. The cycle-4 switch patch is saved at
  `cycles/c003/patches/p4b-live-switch.patch` (not applied).
- Report: [cycles/c003/live-step-attribution.md](c003/live-step-attribution.md)

### rule-reports (engineer, P3 guard + P6 egress report + P9 net-benefit report): done, quality 4, verdicts 51 / 1 / 0

- **What changed.**
  - `assistant/procedure.py`: `validate()` rejects step check-dict keys that are top-level model.yaml keys.
  - New `assistant/sim/egress.py` (writes `eval/egress_off.json`).
  - New `assistant/sim/net_benefit.py` (writes `eval/net_benefit_{lofi,hifi}.json`).
  - Tests.
- **Fixes after review.** The THERP docstring. An extra leaf key had hidden a cloud citation; that evasion is closed.
  The reports state their on-site assumptions, and the P9 flags carry n.
- **Effect:** 0. The P3 no-verify baseline is LoFi 65.5 -> 63.2 and HiFi 59.4 -> 55.3, which is what the hand-authored
  verify gates carry.
- Report: [cycles/c003/rule-reports.md](c003/rule-reports.md)

## Side lanes

| Lane | Role, backlog | Verdicts | Quality | Result |
|---|---|---|---|---|
| [hifi-registration-sw](c003/hifi-registration-sw.md) | builder; B-49, critique #12 | 17 / 4 / 1 | 4 | `build/hifi/registration/`: tag pose (LM refined), SPAAM, SBS render and FM-5 analysis, 45 tests, DRYRUN. The B-44 pose verdict is now conditional: 0.20 deg holds in the tag plane, but is exceeded 50 mm or more off-plane at about 0.43 px corner noise. FM-4 needs >= 12 SPAAM alignments per eye. |
| [lofi-first-article-kit](c003/lofi-first-article-kit.md) | researcher; B-69, B-67, B-48 | 15 / 6 / 10 | 4 | `research/lofi-first-article-kit.md`, `data/lofi-first-article-kit.yaml` (24 kit-* records). Measurement-tool subtotal $1,563.93 (high $1,853.57). B-69's four lines cost $857.02 against $630 ASSUMED. The M1 pass lines are 250 ms (phone) and 260 ms (Pi host). The headform route waits on a quote or the user's acceptance. |
| [captaincook4d-replay](c003/captaincook4d-replay.md) | engineer; critique #13, P16 | 63 / 6 / 1 | 4 | `assistant/replay/`: CaptainCook4D on real step timelines, DRYRUN. Oracle D gives 3.31 false ASKs/h (participant bootstrap [2.18, 4.74]). Design feeds give 25.4-31.4/h (LoFi) and 20.2-23.3/h (HiFi). At `366204e` two artefacts appear: LoFi fp_per_min 1.96 gives 9.1/h, and HiFi's 0.95 voice compliance gives 26.9/h. RESULTS.md was not regenerated after integration (not integrator-owned; backlog). |
| [wrong-well-catch-path-research](c003/wrong-well-catch-path-research.md) | researcher; critique #6, P9 | 21 / 8 / 2 | 4 | `research/wrong-well-catch.md`, `data/wrong-well-catch.yaml`. The prompted dyed-plate snapshot is the only path. Expected wrong_well_mm recall is 0.17-0.94 with no floor, and 0 unprompted. Specifies `ai.channels.fill` and a by-well scorer match for cycle 4. |
| [sim-live-constants](c003/sim-live-constants.md) | researcher; B-28, B-66 | 21 / 6 / 2 | 3 | **Cut down (Rule 7).** 1 of 4 constants honestly re-sourced (2 required): asr_ok_over_spec 0.5 -> 0.75, proposed as a cycle-4 model.yaml patch with preconditions. Remainders: in_view_display and assoc_err -> B-50, cue_lead_frac -> B-31. Private model grade 0.267 -> 0.300; HiFi's share is evidence only, because its sim is byte-identical. |
| [ppocr-procedure-strings-bench](c003/ppocr-procedure-strings-bench.md) | builder; B-64 (part), B-29 | 13 / 6 / 1 | 4 | **Landed after the integration** (full entry below). PP-OCR on the procedures' labels, lookalikes and values: with the text detector's own box, `exact` rejects S1 / S2 in 0-0.12% of design frames, against Tesseract's 55.9% on the same images. Acceptance (d) blocked by a bench test the lane did not own. No score change. |

Orchestrator fix outside the lanes: the repo-root `.gitignore` line `build/` hid `arglasses/build/`. The orchestrator
added `!arglasses/build/` (commit `e935fd4`). `git status --short arglasses/build` is clean and lists no `.pyc`.

**Late side lane: ppocr-procedure-strings-bench** (builder, B-64 part, feeds B-29; spec in `side_items.json`): status
done, quality 4, red-team verdicts 13 / 6 / 1 (confirmed / refuted / unverifiable). It was still running at this
integration (WIP snapshot `8e38636` during its fixer pass) and landed on 2026-12-05 (`069948b`); this entry was added
afterwards. Report: [cycles/c003/ppocr-procedure-strings-bench.md](c003/ppocr-procedure-strings-bench.md); write-up
`bench/PPOCR.md`. **It changes no score:** `bench/` is not imported by `assistant/sim`, `eval` or `calc`, and no
design, simulator, model.yaml, procedure or scorer file changed. Every figure below is synthetic render-bench output
(cite as `derived: bench/results/ppocr/<file>.json, <key>`, never MEASURED).

- **What it built:** `bench/ppocr.py`, `bench/tests/test_ppocr.py` (20 tests; the model tests skip cleanly without
  onnxruntime), `bench/requirements.txt`, `bench/results/ppocr/{ppocr.json, raw.csv.gz, supplement.json,
  supplement_raw.csv.gz}` and `bench/PPOCR.md`. It reuses the B-14 renderer and `bench/lookalike.py` cells, seeds and
  matchers read-only. Three PP-OCR families run from PyPI wheels under onnxruntime FP32 on an x86 CPU:
  - PP-OCRv4 mobile (v4m): a proxy that no design runs.
  - PP-OCRv5 mobile (v5m): the LoFi family. The files are RapidAI's conversion, not PaddlePaddle's own export.
  - PP-OCRv6 tiny (v6t): the model HiFi's params cite. The files are byte-identical to PaddlePaddle's.

  The main run covers the 17 lookalike pairs and 15 value cases at the LoFi, HiFi and stream sizes (pinned to the
  Tesseract run), in both fonts, clean and with defocus sigma 1 px (values clean only). That is 459 cells at n = 201,
  92,259 renders and 314,163 reads; the clean cells are the very images Tesseract read, so the comparison is paired.
  The fixer's supplement adds 75,174 renders and 170,850 reads.
- **Headline (the fixer's corrected figures; `bench/PPOCR.md` P1-P7):**
  - With the text detector's own (DB) box, `exact` rejects the correct `S1` / `S2` in 0 / 1,608 (v4m), 0 / 1,608
    (v5m) and 2 / 1,608 (v6t, 0.12% [0.03, 0.45]) design frames, against Tesseract's 899 / 1,608 = 55.9% [53.5,
    58.3] on the same images. The cycle-2 short-code false alarm was Tesseract's, not the task's.
  - The crop decides it. On Tesseract's loose crop (a white margin of max(h, 6) px; LoFi size, n 804), `exact`
    rejects 8.1% (v4m), 47.1% (v5m, `S1` read `s1` in 90.8%) and 97.6% (v6t: `S1` 100%, mostly read `51`, else
    `s1`; `S2` 95.3%, mostly `52`, else `s2`), and even `norm` rejects 80.7% of v6t's short-code frames.
  - `lev1` confirms the one-edit lookalikes in 99.9-100% of design frames for every PP-OCR model (Tesseract 94.9%):
    a better reader makes the tolerant matcher worse. `exact`, `norm` and `aware` accept 0 of 5,628 per model.
    `norm` accepts 0 of 41,004 lookalike frames over every cell for v5m and v6t (v4m: 1).
  - Longer labels, any-wrong at the design sizes, clean: Tesseract 0.40% (whitelisted, dictionaries off), v4m 9.4%,
    v5m 4.5% (Sans 0.14%, Mono 8.9%, mostly `1` read as `l`), v6t 0.58%. Most errors are I / l / 1, O / 0 and case,
    which `norm` folds: it cuts the `exact` false alarm from 5.9% to 0.02% (v5m) and from 1.0% to 0.39% (v6t).
  - Values: `strict` never silently confirms, and `fit` accepts the three digit collisions 100% for every model. v5m
    reads the bench's three-segment 7 as 1 on LCDs (a wrong value in 28.7% of the seven LCD cases' design frames;
    `strict` false alarm 13.4% of all value frames). v6t read every value (6,030 / 6,030 at the design sizes). v4m
    read 6,029 / 6,030 expected displays (the worker's "v4m and v6t read every value" was refuted).
  - CPU per render (x86, FP32; not design latencies): v4m 45.8 ms, v5m 46.9 ms, v6t 7.8 ms.
  - **Recommendation (corrected):** switch the live matcher from `exact` to `norm` and recognise the DB detector's
    boxes, with DB unclip <= 1.6 for v6t. This is a proposal to the owners of `assistant/live/` and the designs. The
    worker's "keep `norm`, the current default" was refuted: `DEFAULT_MATCHER` and both designs' `label_matcher` are
    `exact`. `aware` is not chosen because it guards only the listed lookalike.
  - **misread_base candidates per design (corrected):**
    - LoFi, v5m at the LoFi size: 0.0369 [0.0335, 0.0406] (400 / 10,854).
    - HiFi rev 2, v6t at the rev-2 size: 0.0008 [0.0004, 0.0016] (9 / 10,854).
    - model.yaml today: 0.017 ASSUMED for both. The worker's pooled 0.045 / 0.0058 mixed two cameras and are
      superseded.
- **Supplement findings** (`supplement.json`, tables S1 and S2):
  - **v5m holds under both LoFi ncnn ports' DB settings.** It rejects 0 / 1,608 short codes under all four settings
    (Qengineering unclip 1.6, avafly 2.0, PaddleX 1.5, v6-tiny 1.4). Its LoFi misread_base moves from 0.026 to 0.042
    across them. The `paddlex_1.5` row reproduces the main run exactly (0 of 27,336 reads differ).
  - **v6t breaks at unclip 2.0.** It holds at 0-0.25% up to unclip 1.6, but at 2.0 it rejects `S2` in 30.2%
    [27.2, 33.5] of design frames (243 / 804, read `52`).
  - **v6t at the HiFi rev-2 sizes** (16.84 px design, 6.98 px stream):
    - misread_base 0.0008 (0.0077 at the superseded cycle-2 size);
    - `norm` false alarm 0 / 6,030 on the longer labels; short codes rejected in 3 / 804 (0.37%, `S1` read `51`);
    - values 3,015 / 3,015 read exactly;
    - silent confirm 0 / 27,336 under `exact`, `norm` and `aware`;
    - at the rev-2 stream size, defocus costs more (other labels any-wrong 12.6% against 4.5%).
- **Other corrections by the fixer:**
  - The HiFi TensorRT FP16 claim had no source; it is now ASSUMED everywhere.
  - The Tesseract whitelist is disclosed.
  - The paddleocr exclusion reason, the degrade-setting description, the read count and a path are corrected.
  - Every "HiFi" in the main tables is marked as the cycle-2 camera.
- **Acceptance:** (a)-(c) are met, and the full suite was green in the lane's run (798 passed). (d) is **blocked**
  by a file the lane did not own: `bench/tests/test_lookalike.py::test_procedure_inputs` fails with KeyError
  'stream' at line 159. HiFi rev 2's 69 deg camera makes `bench/lookalike.py` `sizes_for()` return `stream_lofi` /
  `stream_hifi`. `bench/tests` is outside the pyproject testpaths, so the default suite does not catch it
  (integrator re-run of `bench/tests`: 64 passed, 1 failed; fix in B-91).
- **Caveats:**
  - Single-line synthetic renders with ideal optics and DejaVu fonts; no handwriting.
  - onnxruntime FP32, not ncnn or the Orin NX runtime; RapidAI's v5 conversion is unchecked against PaddlePaddle's.
  - No orientation classifier, and only a three-segment 7.
- **Effect:** none on any score. The results feed:
  - B-29: the switch to `norm`, and `lookalike_ocr` and per-tier misread_base keyed by OCR family;
  - B-76 / B-77: the crop rule, DB setting and matcher declarations;
  - B-64: the remainder sweeps;
  - B-52: printed labels on a design camera.

## Scores

| Tier | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| LoFi before (history line, cycle 2) | 65.5 | 92.1 | 53.7% (old series) | none | $941 |
| LoFi, cycle-3 rules on the cycle-2 design | 63.5 | 92.0 | 46.9% (10/65 at 1.0) | none | $941 |
| LoFi after | **62.6** | 88.9 | 48.5% (10/66 at 1.0) | none | $952 |
| HiFi before (history line, cycle 2) | 59.6 | 89.4 | 50.6% (old series) | none | $9,414 |
| HiFi, cycle-3 rules on the cycle-2 design | 58.7 | 89.4 | 45.1% (6/77) | none | $9,414 |
| HiFi after | **61.0** | 92.0 | 47.4% (8/78) | none | $8,624 |

**Method.**
- The integrator copied the integrated tree to scratch and restored `designs/{lofi,hifi}/{params.yaml,bom.csv}` from
  `d8b91be`, the cycle-3 base. Nothing under `designs/`, `calc/`, `eval/score.py` or `assistant/sim/` changed between
  `2784c98` and `d8b91be`, so these are the cycle-2 designs.
- It then reran `assistant.sim.run --runs 300` (seed 7) and `eval.score`. The simulated values on the cycle-2 designs
  are unchanged (0.819 / 0.700 / 0.91 / 3.68 / 0.725 and 0.852 / 0.781 / 0.60 / 3.51 / 0.804), so the rules move
  grades only.
- Row deltas are 100 x weight x credit x confidence / total weight, from the scorecards' two-decimal grades, so each
  sum is within 0.1 of the scorer.
- The wear gate is closed in both tiers (no `build/<tier>/safety/wear-gate.yaml`). It is unscored.
- **Evidence series break (P11(a)).**
  - Evidence % is now the mean over the union of the read sets.
  - On the same leaf grades, the old all-leaves mean reads LoFi 53.6% and HiFi 51.2% today.
  - Compare 48.5% / 47.4% with the 46.9% / 45.1% re-base, not with the cycle-2 line.
  - `eval/history.jsonl` has no note field, so the break is recorded here and in STATE.md.

### LoFi: -2.9 score, -3.2 claimed (honest regression)

- **Rules: -2.0 score, -0.1 claimed.**
  - Simulated rows R-AI-4..8: -1.45. Their grade fell 0.41 -> 0.34: the read-set design-input grade, now 0.436, plus
    the P2(b) cap on the latency leaves the simulator reads. The model grade stays 0.267.
  - R-WER-1: -0.20 (grade 0.36 -> 0.29; mass.head.* capped at 0.75).
  - R-AI-1: -0.12 (grade 0.50 -> 0.44).
  - R-AI-3 removed (P6, weight 1). Its own row loses 0.66, but the total weight falls 94 -> 93, which lifts every
    other credited row by about 0.7 in total (R-BUD-1 +0.10, R-SNS-1 +0.07, ...). Net about 0; claimed 92.1 -> 92.0.
  - The R-SNS-5 evidence column reads 1.00 -> 0.00 (P11(b): no counted entry). Credit was already 0, so this has no
    effect.
- **Rev 1.2: -0.9 score, -3.1 claimed, evidence +1.6 points.**
  - R-WER-1 -1.37 score, -3.10 claimed: 132 -> 219 g, credit 0.98 -> 0.26. Route C moves the camera, Tx board and
    carrier onto an 80 g strap. This is the price of not modifying the Z87.1 protector, an honest regression.
  - R-BUD-1 +0.32: grade 0.82 -> 0.86, with the Pi line at the maker's read maximum price (Q9).
  - Simulated rows +0.22: grade 0.34 -> 0.35. Values went 0.819 / 0.700 / 0.91 / 3.68 / 0.725 -> 0.813 / 0.694 /
    0.91 / 3.56 / 0.719, all still credit 1.
  - R-AI-1 543 -> 583 ms: no score change, but 17 ms of headroom.
- **Still failing:**
  - R-SNS-5 (no connected tool);
  - R-SAF-2 (the G2 cannot take alcohol; sourced);
  - R-WER-3 (no hot swap);
  - R-WER-1 (219 g, credit 0.26);
  - R-SNS-4 (63.8 dBA, credit 0.25);
  - R-DSP-6 (1.72 D, credit 0.78);
  - R-DSP-2 (23.3 ppd, credit 0.87).
  - R-SAF-4 evidence stays 0 (`safety.retained` ASSUMED, as in cycle 2).

### HiFi: +1.4 score, +2.6 claimed

- **Rules: -0.9 score, 0 claimed.**
  - Simulated rows: -0.95 (grade 0.42 -> 0.36).
  - R-AI-2: -0.17 (0.67 -> 0.58).
  - R-WER-2: -0.07 (0.38 -> 0.32).
  - R-AI-1: -0.05 (0.50 -> 0.46).
  - R-DSP-2: +0.32 (0.62 -> 0.75). Its exact read set dropped lower-graded leaves that the old input list carried.
  - The R-DSP-6 tightening to 0.548 D has no effect (0.0505 D).
- **Rev 2: +2.3 score, +2.6 claimed, evidence +2.3 points.**
  - R-SNS-2: +0.62. Grade 0.75 -> 1.0, because the IMX378 AF module's autofocus and 100 mm minimum focus are sourced.
  - R-AI-5: +0.50. 0.781 -> 0.839, credit 0.85 -> 0.98, claimed +0.86.
  - R-AI-4: +0.29. 0.852 -> 0.882, credit 0.88 -> 0.95.
  - R-AI-8: +0.26. 0.804 -> 0.859, credit 0.76 -> 0.90.
  - R-WER-2: +0.20. 2.22 -> 2.34 h, grade 0.32 -> 0.42.
  - R-WER-1: +0.19. 380 -> 358 g.
  - R-AI-1: +0.12. 479 -> 413 ms, credit 0.70 -> 0.78.
  - R-BUD-1: +0.06. $9,414 -> $8,624; the grade only reaches 0.69 because the IMX378 AF line grades 0.
  - Asks rose 3.51 -> 3.70/h (credit 1).
  - R-SNS-1 fell 20.2 -> 16.8 px (still >= 16).
- **Still missing targets:**
  - R-DSP-7 0.504 deg against 0.3;
  - R-AI-4 0.882 against 0.9;
  - R-AI-5 0.839 against 0.85;
  - R-AI-8 0.859 against 0.9;
  - R-WER-1 358 g against 200;
  - R-WER-2 2.34 h against 3;
  - R-AI-1 413 ms against 250;
  - R-SNS-4 88 dBA against 90;
  - R-SAF-2.
  - R-SAF-3 evidence is 0 (IP54 unmeasured).

Simulated-row evidence is now 0.35 (LoFi) / 0.37 (HiFi). Each is half the read-set design-input grade (0.436 / 0.483)
and half the model grade (0.267). Unread leaves: LoFi 13, HiFi 12 (`python3 -m calc.metrics --unread`).

Unscored reports (300 runs, seed 7; `eval/egress_off.json`, `eval/net_benefit_*.json`; the scorecard is
byte-identical with and without them):
- **Egress off (P6).** LoFi's off-site channels are count, detail and step. Recall / before-commit / protected go
  0.813 / 0.694 / 0.719 -> 0.695 / 0.566 / 0.609, which misses R-AI-4 0.75, R-AI-5 0.6 and R-AI-8 0.7. FA/h is 0.55
  and asks/h 5.11.
  - If the phone ASR is a cloud service: 0.481 / 0.409 / 0.41.
  - If the zone check is off-site: before-commit 0.537.
  - HiFi is unchanged (0.882 / 0.839 / 0.859). Its voice what-if is 0.752 / 0.634 / 0.635.
- **Net benefit (P9).** Design backlog flags:
  - LoFi WL-1 omit_seal: c* 0.0225, a 0.022, n 93. **New this cycle.**
  - LoFi AM-4 tension_skipped_dn: c* 0.233, a 0.189, n 90. Marginal, about one SE from a_threshold 0.2308.
  - WL-1 wrong_well_mm in both tiers: a 0, n 86 / 95.
  - LoFi severity share with c* < 0.3 is 0.033 / 0.057 / 0.187 at s 0.25 / 0.5 / 0.75.

## Rule changes

Designs changed no requirement target, weight or zero, and no model.yaml constant.

**A. Applied by the orchestrator before planning** (rule-review P1, P3 and P5, `cycles/c003/rule-review/P1.md`,
`P3.md`, `P5.md`; no score effect).
- CYCLE.md "Build readiness": an orderable BOM within budget replaces the score-70 trigger, and a triggered track gets
  a builder slot.
- "Dry runs are not measurements".
- Rule 3 "Procedures are rule inputs".
- Rule 5 reserves `build/lofi/safety/` and `build/hifi/safety/` for the user.
- Plan, item, cycle and integrate workflows: build tracks, reserved prefixes, and an audit diff of
  `assistant/sim/`, `assistant/procedures/` and `assistant/procedure.py`. pyproject testpaths include `build`.

**B. P3 baseline** (orchestrator note 3). The procedure set at `d8b91be` is the baseline, not reviewed values. Every
severity, rate, `dur_s` and sensing geometry in it is ASSUMED, and the `verify` lists are cycle-0 authoring.

**C. P2(a) measurement form and the P1 DRYRUN check** (grader-measured-ladder; `rule-review/P2.md`, `P1.md`).
- A MEASURED src is valid (1.0) only as `measurements/<tier>/<file>.yaml#<id>` with all ten fields. It must be of the
  citing tier's own unit in `units.yaml` (serial, acquired date, BOM ref), dated after acquisition, and the citing
  value must be within 2%. Any DRYRUN file grades 0.
- model.yaml pilot srcs grade PILOT_FORM_GRADE 0.5 (POLICY-ASSUMED) until B-47.
- No score effect: no MEASURED src exists.

**D. P2(b) integration-ladder cap**, LADDER_CAP 0.75 (POLICY-ASSUMED).
- Applies to latency.fast.*, latency.vlm.*, tracking.motion_to_photon_ms, mass.head.*, power.items.*,
  power.battery_wh, power.conversion_eff and audio.asr_noise_dba until measured.
- Effect (item report, `ee48086`, 100 runs): LoFi 65.5 -> 64.8 (64.9 with whole-cell BOM); HiFi 59.4 -> 59.0
  (300-run sim: 59.6 -> 59.2). Honest regression.

**E. P11(c) named inputs.** A derived src grades min(0.5, lowest named input), and 0 if its text says ASSUMED. An
UNVERIFIED src naming no input grades 0. A derived src naming no input gets a WARN and grades 0.5 while
STRICT_DERIVED is False; one WARN is left, model.yaml `inject_p`, which the model grade excludes.
`eval/test_sources.py` now expects 0.0 for "UNVERIFIED: forum post", and adds a check that an UNVERIFIED search
extract naming a URL stays 0.5.

**F. P11(a) read sets: SERIES BREAK** (grading-hygiene; `rule-review/P11.md`). A row's evidence is the mean grade over
its metric's exact read set (`calc/metrics.py` READS, `assistant/sim/reads.py`). Evidence % is the union mean. Effect
on the item's base: LoFi 65.5 -> 64.0 / 48.5%, HiFi 59.4 -> 58.9 / 46.8%.

**G. P11(b)** R-SNS-5 counts distinct records with a priced part BOM line, a range covering a procedure value and a
live interface.

**H. P10** (`rule-review/P10.md`).
- Optional bom.csv `kind` column. R-BUD-1 and its grade use part lines only.
- UNVERIFIED and derived BOM cells are graded whole, and a tag later in a cell applies.
- Unscored landed line at `reference.sales_tax_rate`: LoFi $1,024.16, HiFi $9,273.28.

**I. P5** (`rule-review/P5.md`). z87 needs v true, grade >= 0.5, a marking src on a head-worn BOM line, and a cited spec
that is not false. Any MEASURED src in its chain must lie under `build/<tier>/safety/`. The wear gate
(`calc/weargate.py`) is a zero-weight status line on the scorecard.

**J. Pending a judge ruling (P14 in `cycles/c004/proposals.md`).** These fixer interpretations stand as implemented
until ruled:
1. Non-numeric summands stay out, and a zero summand enters at grade 0.
2. Uncounted connected_tools entries, duplicates and non-covering ranges enter the read sets at 0.
3. A later-in-cell BOM tag applies.
4. A kind=tool line cited by params counts as a part.
5. The wear-gate `config_sha256` excludes `unit_usd` and `seen`.

Also pending:
- **P12: P5 condition 3 against P2(a).** Until it is ruled, no design may cite a MEASURED src in the safety.z87 chain.
- **P13: tiny pads.**
- **P15: P11(c) gaps.**
- **P16: real-timeline replay.**

**K. Combined effect of C-J plus L** on the cycle-2 designs (integrator overlay, 300 runs): LoFi 65.5 / 92.1 -> 63.5 /
92.0; HiFi 59.6 / 89.4 -> 58.7 / 89.4.

**L. Requirements** (requirements-audit, B-4).
- R-AI-3 LoFi target false -> null, weight 1 -> 0 (P6 rule 1, `rule-review/P6.md`). HiFi stays true at weight 4.
- R-DSP-6 HiFi 0.6 -> 0.548 D, tightened (`data/requirement-sources.yaml#reqsrc-shibata-zone-at-work-045m`).
- `reference.sales_tax_rate` 0.0753, UNVERIFIED (P10 §4).
- Text-only sources for 10 requirements, and the AM-4 use-case relabel.
- Kept, no change: `ocr_min_px` 12 and `read_head_rate_dps` 10 (probes at 6.0 / 14.2 and 2.7 / 12.8 left every
  simulator summary key and both scores unchanged).
- Before/after (`ee48086`, 100 runs, seed 7): LoFi 65.5 / 92.1 -> 65.5 / 92.0; HiFi 59.4 / 89.2 unchanged; simulator
  output byte-identical.

**M. P3 validate guard** (rule-reports, `rule-review/P3.md` item B). `procedure.validate` rejects step check-dict keys
that are top-level model.yaml keys (16 today). Private before and after (`ee48086`, 100 runs, seed 7) are identical:
LoFi 65.5 / 92.1, HiFi 59.4 / 89.2, sim JSON byte-identical. The no-verify baseline (all 36 verify entries emptied in
memory) is LoFi 65.5 / 92.1 -> 63.2 / 88.1 and HiFi 59.4 / 89.2 -> 55.3 / 81.8, with R-AI-4..8, the
`ask_probability_matching` recall and the asks/h of all 8 procedures in `cycles/c003/rule-reports.md` (Rule changes).

**N. P6 egress-off and P9 net-benefit reports** (`rule-review/P6.md` rules 2-3, `P9.md` (b)-(d)), unscored; score
change 0.0. No s or c value enters scored code. The new constants (`egress.py` CLOUD_RECORD, PLATFORM_RECORD,
VLM_ALWAYS, KEYS; `net_benefit.py` S_POINTS, C_THRESHOLDS) feed no scored metric.

**O. Live-attribution constants and choices**, live mode only and unscored until the P4b switch (table in
`cycles/c003/live-step-attribution.md` Rule changes; values in `data/live-attribution.yaml`):
- matcher exact (was norm; bench/LOOKALIKE.md finding 2 and both designs' `ai.policy.label_matcher`);
- hold skip, chosen on worst-tier R-AI-4 at the ASSUMED rate;
- due tool (code choice; sim effect 0 at 300 runs);
- max_jump 3 (ASSUMED); k_confirm 2 (the design's, documented only);
- bg reads 0.5/min per setting (ASSUMED, critique #2 exp2 value);
- false 'next' 0/h by default (ASSUMED, B-51), with sweeps at 0 / 10 / 30 per hour and 0 / 0.5 / 2 per minute;
- structural: the repeat rule, the attribution window [p-1, p+max_jump], event-channel readings as k_confirm votes and
  frame-voted readings expanded into k_confirm frames;
- measured confusion pairs only (0->6 and S->5 removed), uniform draw; misread fallback deletes one character
  (ASSUMED);
- neighbour substitution 50/50; background pool = other steps' expected labels, uniform, current step excluded (an
  upper bound for wrong_object), timed on the 'fast' latency on channel 'text'; voice false accepts uniform over the
  run at VOICE_LATENCY_S;
- side streams seeded per (seed, procedure, run, stream);
- at the switch, `assistant/sim/reads.py` SIM_READS gains `('ai.policy.label_matcher', LIT('exact'), None)` (in the
  patch; 0.0 at one decimal).

**P. eval/ changes by the integrator** (orchestrator notes 4, 6, 10 and 11).
- Applied `cycles/c003/patches/eval_score.patch`, `eval_test_score.patch` and `eval_test_sources.patch`, after
  checking each against the inline text in `grading-hygiene.md`:
  - `evidence()` delegates to `calc.metrics.evidence`;
  - `render()` prints the wear-gate line;
  - the docstring merges grader-measured-ladder's P2 and P11(c) text.
- Not applied: `p4b-live-switch.patch`, which is the cycle-4 owner's.

**Q. Proposed for cycle 4, not applied** (sim-live-constants, `research/sim-live-constants.md` "Proposed model.yaml
patch"; model.yaml is unchanged this cycle).
- `asr_ok_over_spec` 0.5 -> 0.75, src ASSUMED -> derived (band-mean anchor, boundary-weighted 30:9; arXiv 2211.10565v2
  Table 1), grade 0 -> 0.5. Preconditions: HiFi limit >= 85 dBA, LoFi < 65 dBA (else 0.69), and B-46 first or HiFi's
  gain logged as non-progress. Private effect (`c1102e2`): sim_model_grade 0.267 -> 0.300; LoFi 63.0 -> 63.4 and HiFi
  60.8 -> 61.1 (HiFi's by evidence only: its sim is byte-identical); claimed unchanged.
- Text only: in_view_display, assoc_err and cue_lead_frac stay ASSUMED with new replacement measurements; p_notice
  51/60 -> 54/60 in its note, v 0.8 unchanged (PMC3252590).

## Integrator rulings

Requested by `lofi-rev1-2` (Q4, Q6, Q9, B-57(6)), `requirements-audit` (R-DSP-4), `lofi-first-article-kit` (B-69) and
orchestrator notes 2 and 13. No target, weight, zero or constant changes.

1. **Q6 / P1: LoFi stays build-triggered.**
   - Condition (a) holds: `calc.sources` has 0 errors, no LoFi BOM line grades 0 (the lowest is 0.5), and no line is a
     placeholder.
   - Condition (b) holds: the 14-line order sheet names a seller per line, and the worst case is $984.27 <= $1,000
     under the cycle-2 named-seller rule. Seller-unknown listings stay excluded, as ruled in cycle 2; the $1,001.26
     reading is recorded.
   - The $975 margin was B-21's acceptance, not a trigger condition. Rev 1.2 is $9.27 over it, and that is now a
     schedule risk.
   - On order day, if the dated checkout total is over $1,000, apply a named cut (pouch or PETG) before ordering.
   - HiFi is not triggered: the IMX378 AF line grades 0, and the driver board is a proxy line.
2. **Q4: R-SAF-4 covers the protector.** The requirement exists to keep head-worn eyewear from becoming FOD. The
   OG110AF is a head-worn BOM line, and it falls the same way the G2 does.
   - Rev 1.3 must either retain it without creating a §5.6 accessory (MCR cord 222 only with MCR's as-worn
     statement, $3.59, worst case $987.86), or set `safety.retained` false.
   - Setting it false costs about -0.3 score and -1.1 claimed (weight 1 of 93).
   - No design change this cycle.
3. **Q9: yes, for a price leaf only.** A maker's read statement that its approved resellers keep to its published
   maximum price backs that reseller's line at grade 1.0 when all three hold:
   - the statement is read (URL, quote, date);
   - the reseller is on the maker's read US approved-reseller list;
   - the line notes that the reseller's own offer and stock are unread, and the order-day checklist re-prices it.
   The rev 1.2 Pi line meets all three. This does not close B-56, which asks for PiShop's own page or the Newegg seller.
4. **B-57(6): 5 of 15, not met.** Leaves deleted with the relay path leave the list. Their replacements are new
   leaves, and the sixth sourced leaf carries to rev 1.3.
5. **R-DSP-4 LoFi: keep 1.15.** The HUD row is the only row in the FAA table whose background range contains the ramp
   background. No HWD row at 8,000 cd/m2 was found. Revisit only with such a source (Rule 3).
6. **B-69: kit-* ids are accepted.** The prefix is a name, not evidence, so no pilot-eq-* aliases are needed.
   - The records cover the USB microphone, clamp arm, 2 TB SSD, sound level meter and labels; camera and Pi cases are
     unpriced.
   - `research/pilot-protocol.md` §8 must cite the kit ids and restate $630 -> $857.02.
   - B-69 stays open for the cases, the FAA question and the cycle-2 sim refresh.
7. **sim-live-constants is logged as cut down** (orchestrator note 12). Its patch waits for the cycle-4 model.yaml
   owner, after B-46.
8. **CaptainCook4D RESULTS.md** is left as the lane wrote it (`assistant/replay/` is not integrator-owned). The
   regeneration at the integrated commit is a backlog item, and the at-HEAD artefacts above stand as reported.

## Issues left

1. **The P4b switch is owed in cycle 4, and it will cost about -2.6 (LoFi) and -2.8 (HiFi).**
   - The pre-cue lower bound in `score_run` must land with or before it (Rule 3).
   - The attributor hold is per design.
2. **Open grader levers and conflicts.**
   - 0.001-value pads (P13): +3.2 / +1.5.
   - P5 condition 3 against P2(a) (P12).
   - P11(c) gaps (P15): an UNVERIFIED src naming an ASSUMED input still grades 0.5; there is no boolean MEASURED
     form; code files count as named inputs.
   - B-46: the model grade is unweighted and pays for inert constants.
3. **Simulated evidence is the largest gap in both tiers** (R-AI-4/5/6 at 3.9 / 3.9 / 2.9 LoFi). It needs measured
   constants: the pilot and B-50 to B-52 need the kit and people.
4. **Real timelines disagree with the simulator.**
   - Design false ASKs are 20-31/h on CaptainCook4D, against 3.6/h simulated.
   - Step-only gates ask about 42-53% of the steps that were done.
   - Two artefacts appear (LoFi fp_per_min, HiFi voice 0.95).
   - Remedies: a DAG-aware gate and deferred step-only ASKs (P16, engine).
5. **LoFi.**
   - R-WER-1 is 219 g (gap 3.4).
   - R-AI-1 has 17 ms of headroom.
   - The worst case is $9.27 over the $975 margin.
   - The protector is unretained (Q4).
   - The phone ASR engine and the zone check site are unnamed (egress what-ifs 0.409 / 0.537 before-commit).
   - No glove-operable confirm input (P8).
   - B-57(5)(6)(7) and B-56 are open.
6. **HiFi.**
   - The IMX378 AF price is ASSUMED (line grade 0), and there is no driver-board quote.
   - The landed total at the conflicts high, $10,333.05, is over $10,000.
   - The Picus 2 command form is unconfirmed (FM-12).
   - The pose term holds only in the tag plane.
   - No frame CAD, and the FM-1 lab quote is missing (critique #15).
   - No `audio.*` leaf names the speech recogniser (egress voice what-if 0.634 before-commit; B-77).
7. **Wrong well:** wrong_well_mm a = 0 in both tiers. The fill channel is specified but not built. LoFi WL-1 omit_seal
   is a new P9 flag.
8. **Hosts.** Every marking read (R-SAF-1: LoFi +2.0, HiFi +1.55 if read), reseller page and kit price still needs
   hosts the sandbox refuses (B-53).
9. **PP-OCR bench (late side lane; c003/ppocr-procedure-strings-bench issues 1-4 and follow-ups).**
   - `bench/tests/test_lookalike.py::test_procedure_inputs` fails with KeyError 'stream', and `bench/tests` is not in
     the pyproject testpaths (B-91).
   - The live matcher is still `exact` in `assistant/live/match.py` and in both designs. The bench supports `norm`
     on detector boxes (B-29 (a); the params halves are in B-76 / B-77).
   - Neither design declares its OCR crop rule or DB setting, and v6t breaks at unclip 2.0 (B-76 LoFi, B-77 HiFi).
     HiFi names no OCR runtime or precision; TensorRT FP16 is ASSUMED.
   - model.yaml has no `lookalike_ocr` block and one ASSUMED misread_base (0.017) for both tiers. The bench gives
     LoFi 0.0369 and HiFi rev 2 0.0008 (B-29).
   - Not benched yet:
     - printed or hand-labelled labels on a design camera (B-52);
     - the mixed-case size sweep for `ocr_logistic_width_px` / `ocr_min_px`, crop margins, a seven-segment step,
       the orientation classifier, and ncnn / Orin runtime equivalence (B-64).

## Next focus

1. **Builder slot (LoFi, required):** route-C carrier, strap mount and cable-clip CAD with dimension-check tests,
   STL notes and a wiring diagram (B-8). This retires "mount and clip CAD".
2. **The P4b switch with the score_run lower bound** (B-74, pre-approved): an honest regression that makes
   R-AI-4..8 score step attribution the design can actually do.
3. **Apply the P12-P16 rulings** once the rule review returns (B-75, B-79). Then B-46 value and sensitivity weighting
   and the STRICT_DERIVED flip.
4. **B-28 heed and ASK compliance** (critique #5, first in line since cycle 3): the headline still rests on assumed
   compliance.
5. **LoFi rev 1.3 (B-76):**
   - a lighter route-C carrier (R-WER-1 is the largest LoFi performance gap; 170 g would be worth about +0.9);
   - the Q4 retention;
   - the B-57 remainders;
   - the named ASR engine and zone site;
   - the P8 confirm switch once P8 lands in requirements.yaml (B-78).
6. **Engine:** a DAG-aware gate and deferred step-only ASKs, judged on the CaptainCook4D replay (B-80), and the
   wrong-well fill channel (B-82; P9 flags).
