# Cycle 5 critique: what most stops working glasses from helping in a lab or hangar

Date 2026-12-05. Base: HEAD `6589719` (cycle-4 integration run recorded). The cycle-4 integrator is still rewriting
`backlog.md` in the working tree. "draft n/61" is an item's place among the 61 Ready rows of that draft, which adds
B-92 to B-108. "HEAD n/52" is its place in the committed backlog. Four critic lenses were merged: BR (build reality),
AI (AI realism), EI (evaluation integrity) and FU (field use).

How each blocker and major finding was re-checked:
- File and line reads, plus greps over the working tree.
- An AM-1 replay through the LoFi runtime.
- A human response-time sweep on a `git archive HEAD` copy, with `run.py` patched in scratch only, 100 runs, seed 7.
- Two primary pages read with curl: the gateway `requirements.txt` at `ea00f2b` and Anthropic's data-retention page.
- The integrator's own cycle-4 `eval/sim_*.json` (live mode, 300 runs).

No web searches were used, and no repository file other than this one was written. Rule questions P17-P24
(`cycles/c005/proposals.md`) are not repeated here.

## Summary

1. The LoFi kit can be ordered, printed and dry-run today, but no code on the glasses turns a camera frame into a read
   or calls the cloud model, so the built unit cannot catch anything. B-11, the builder-slot item, leads with the
   Android relay, which waits on Even, and its acceptance tests no camera, OCR or Claude path.
2. Once a live loop exists it will fail silently. Nothing tells the wearer that the camera, the cloud link or the G2
   has dropped, so "no alert" reads as "no error", and a reboot loses the procedure position.
3. The score cannot see either gap:
   - no requirement scores an end-to-end catch on the built unit;
   - measuring a built part is worth less score than finding URLs;
   - recall is counted only over the program's own 48 error modes;
   - the headline assumes every ALERT is heeded, although about 9 in 10 are false at the procedures' base rates.
4. What a site needs before it allows use is untracked:
   - hangar cues show torque values with no approved-data document or revision, against the program's own rule F10-4;
   - there is no data-handling sheet, no IRB path and no hazardous-zone scope;
   - spectacle wearers are excluded;
   - a site cannot load its own SOP and labels, and B-10 sits at draft 50/61.
5. The cheapest high-value cycle-5 plan:
   - re-scope the builder slot to a live catch loop, and add a health monitor;
   - add a table-top "first catch" test with printed label fixtures;
   - finally run B-28, with a precision requirement;
   - add a procedure-provenance item;
   - make five small text fixes: a staged G2 order, an Rx statement, the G2 battery in R-WER-2, the IRB sheet and the
     data-handling sheet.

## Ranked findings

The ranking is impact on the user goal per unit of effort.

| # | Finding | Sev | Lens | Tracked as | Evidence (re-checked) | Proposed cycle item (role; owned files; acceptance) |
|---|---|---|---|---|---|---|
| 1 | **LoFi has no live catch loop.** There is no camera capture, no OCR adapter and no Claude client. The runtime only replays sessions. | blocker | BR, AI | **B-11** is mis-scoped. The draft makes it the first builder-slot item (it was HEAD 14/52), but it leads with the Android enterprise relay, which waits on Even's alpha, and its acceptance has no camera, OCR or VLM test. The Claude client and the camera and OCR adapters have no row. | `build/lofi/runtime/lofi_runtime.py:226`: `--replay` is `required=True`. `build/lofi/README.md:171,176`: the recognizer is a fake; the camera/OCR Source "waits for assistant/live (P4b)", and P4b landed in cycle 4. `grep -rlE 'import anthropic\|from anthropic\|messages\.create' --include=*.py .` finds nothing. `assistant/live/source.py:3` names adapters that do not exist. `bench/ppocr.py` already runs pinned PP-OCRv5 ONNX. In cycle 4, 2 of 15 items wrote code under `build/` (`cycles/c004/plan.json`, `side_items.json`). | **Builder (slot).** Owns `build/lofi/live/` (new) and `build/lofi/runtime/lofi_runtime.py` (add `--live`). Work: a Picamera2 still-on-cue adapter with a recorded-image backend (the rev 1.3 768 px crop); an OCR adapter reusing `bench/ppocr.py` on onnxruntime, with the ncnn process as the later speed path; zxing-cpp; a Haiku client (read the claude-api skill first) with one prompt and one JSON schema per check, whose answers map to `Read`s and pass `guard.check`; wiring AttributedSource -> engine -> `lofi_cue_render` -> backend. Move the Android relay to its own row behind B-71. Acceptance: a hardware-free test feeds a WL-2 fixture whose t1 frame shows 'Stock 10 mg/mL' and sees a wrong_object ALERT at the mock gateway before mix1; a mocked Anthropic client's step answers advance attribution; tests make no network call; `pytest -q build/lofi` passes. |
| 2 | **The wearer cannot tell "no error" from "not watching".** No status, watchdog or outage cue exists, and nothing resumes after a reboot. | blocker | BR, FU, AI | Untracked. B-11 has no degraded-mode test, B-34 covers shift handover, and B-84 routes zone but adds no outage handling. | `lofi_g2_gateway.py:328`: a failed POST only logs `post_failed`. `/api/status` `glasses.ready` is read only by bring-up (`lofi_bringup.py:294`). `design.md:598-599` and M10 (`:1025`) promise "camera link lost", but `grep -rn 'link lost' --include=*.py .` finds no code. `design.md:505`: a pack swap reboots the Pi, and no checkpoint or resume exists (grep of engine, session and runtime). Without internet only OCR, 2D-code, task-graph and voice still run, so step, zone, count and detail stop (`design.md:307-308`). R-SAF-1..4 have no outage row. | **Builder** (second LoFi builder item, ahead of B-103). Owns `build/lofi/runtime/lofi_health.py` (new) and its tests. Work: a status token on every screen (ON, NO CAM, or NO CLOUD naming the checks that are off) plus a changing heartbeat glyph; a camera restart (stop, wait > 5 s, restart; `research/lofi-order-risks.md:238`); after recovery, a screen that lists the blind interval and ASKs about the steps passed blind; the runtime checkpoints `engine.cur` and the open gates once per step and restores them at start. Acceptance: a stalled fake camera puts NO CAM on the mock within 3 s (ASSUMED); 3 failed POSTs followed by recovery give the gap screen; mocked Haiku timeouts name the checks that are off; kill and restart resumes `cur`; every status text passes `guard.check`. |
| 3 | **Nothing tests or rewards a first catch on the built unit.** M1-M29 measure parts, and the score barely pays for building. | blocker | BR, EI | Untracked. B-46 credits a pilot R-AI row only; B-48 measures parts. | `designs/lofi/design.md:1012-1045`: no seeded-error end-to-end row; the only AI row, M25, needs 20 recorded sessions per procedure. `:889` (wear gate) allows no bench use without a non-worn mode. All 28 requirement rows are computed from params, the BOM or the simulator, and no `measurements/` directory exists. `calc/sources.py:117-119`: measuring rather than citing a datasheet only lifts a ladder leaf 0.75 -> 1.0. `:137`: a pilot record grades 0.5, the same as a derived src. EI's private counterfactual (not re-run): measuring every ladder leaf adds +0.1 / +0.2, while a URL for every model constant adds +7.8 / +5.2. | **Designer-lofi** (`design.md` §8) and **builder** (`build/lofi/firstcatch/`). Work: an M30 "first catch" row in two stages, (A) a table-top rig (carrier on a stand at 400 mm, G2 on a stand, phone camera behind the lens) and (B) worn once the wear gate opens; a water-only WL-2 subset seeding wrong_stock and vol_t1. Pass: an ALERT on the lens before mix1 in at least 9 of 10 seeded runs, with the false ALERTs in 10 clean runs stated. `labels.py` prints each procedure's labels and lookalikes at their `char_mm` (via `bench/render.py`) with a scale ruler. Acceptance: a test that rendered cap height equals `char_mm` within 2%; M30 names its fixtures; `calc.sources` 0 errors. Scoring side: R-SYS-1 below. |
| 4 | **The order checklist says "G2 A first".** That starts the 14-day return clock before the Pi stack can run M27. | major | BR | Partly tracked: B-101 adds "no Even app before M27 step 1" to item 1 but keeps the order sequence. | `design.md:719`: "G2 A first". `data/g2-display-path.yaml:112-114`: returns within 14 days, non-prescription only. `research/g2-display-path.md:76`: renting "removes the 14-day deadline". M27 step 1 needs a provisioned Pi running the gateway (#8). | **Fold into B-101** (designer-lofi, `design.md` §5d). Stage 1: order lines 2-14, provision, and pass bring-up and the M30 stage-A rig on the mock gateway. Stage 2: rent the G2 A ($49/month) or buy it, with M27 due by day 10 of the window. Acceptance: §5d names the window with its src and both stages; `calc.sources` 0 errors. |
| 5 | **About 9 in 10 ALERTs are false at the procedures' base rates, yet the headline counts every one as heeded.** | blocker | AI | **B-28** (draft 10/61; "first in line since cycle 3" and not done for two cycles); B-27 (draft 35/61). No precision requirement exists (untracked). | Integrator's cycle-4 `eval/sim_lofi.json` (live, 300 runs): channel TP 0.465 vs FP 4.312 per run, so ALERT precision is 0.097 (zone 0.019); HiFi 0.142. ASK precision is 0.028 / 0.027. Under `sensitivity.probability_matching_all`, recall is 0.094 / 0.159 against the 0.716 / 0.802 headline. `assistant/sim/run.py:344`: `glance_alert_compliance=1.0`. The base rates are ASSUMED (`base_rate_src`). R-AI-6 counts false alarms per hour, not precision (`requirements.yaml:219-235`). | **Analyst**, B-28 as a main item. Owns `assistant/sim/model.yaml`, the `assistant/sim/run.py` summary keys, and the R-AI-9 proposal text. Work: heed becomes a sourced function of channel precision, and today's rule is reported as the upper bound. Acceptance: Rule-changes before/after for both tiers at 300 runs; a test that adding unmatched ALERTs at fixed true ALERTs lowers heed-weighted recall; `calc.sources` 0 errors. |
| 6 | **Hangar value cues carry no approved-data document or revision and print raw field keys.** HiFi commands pipette volumes from the same untraced text. | major | BR, FU | Untracked. B-62 has "approved data" only as a guard string. | My replay (`assistant.session --export AM-1 --design lofi --inject none --seed 3`, then `lofi_runtime.py --backend mock --dry-run`) wrote "CUE: Seat torque the axle nut while rotating the wheel: set torque_ftlb 150". `research/aviation-mx-domain.md:212`: F10 rule 4, citing 43.13(a). `am1_wheel.yaml:4`: "illustrative". `real/ac43_cable_rigging.yaml:19`: "not current approved data". `procedure.py` and `guard.py` contain no revision field. `designs/hifi/design.md:11`: the Picus 2 runs in host-commanded mode. | **Engineer.** Owns `assistant/procedure.py`, `assistant/procedures/**/*.yaml` (metadata only, a Rule-3 rule input) and `build/lofi/runtime/lofi_cue_render.py`. Work: a `provenance` block (doc_id, revision, effective, src, approver role), a per-value `ref`, and `example: true` on the illustrative files; live mode refuses example procedures; value cues show units and a doc/rev tag. Acceptance: no rendered cue contains a raw key; AC43 value cues carry doc/rev; a hangar procedure without provenance fails to load live; `sim_*.json` byte-identical. |
| 7 | **A site cannot load its own SOP and its real labels.** | major | AI, EI, FU, BR | **B-10** (draft 50/61, HEAD 37/52), an LLM-only path. Label enrolment and run sheets were c003 critique #11 and were "not addressed" (`cycles/cycle-003.md:73`); still no row. | `ls assistant/authoring`: no such directory. `assistant/procedure.py:135`: `validate()` has no CLI. The real SOPs are 287 and 381 hand-written lines against 28-56 for the illustrative ones (`wc -l`). Live matching needs exact label strings and `char_mm`. | **Engineer.** Owns `assistant/procedure.py` (`__main__ --validate`), plus new `assistant/procedures/TEMPLATE.yaml`, `AUTHORING.md`, `assistant/enrol.py` (label photos -> `bench/ppocr.py` -> object and lookalike entries) and `assistant/runsheet.py`. Re-rank B-10 into the top 10. Acceptance: the validator exits 0 on all 10 procedures and non-zero on a fixture missing a commit step; an enrol test on fixture photos; a minutes-per-SOP line for STATE.md. |
| 8 | **The belt Pi cannot be set up headless.** There is no install script, the gateway dependencies are unpinned, and nothing provides boot units, a procedure picker, safe shutdown or key storage. | major | BR | Untracked (`systemd` and `provision` appear 0 times in the backlog). | `design.md:787`: "Install PaddleOCR v5 ncnn ... and the assistant/ engine" is prose only. `build/lofi/bringup/bringup.sh` only checks. `curl` of the gateway's `requirements.txt` at `ea00f2b` gives `aiohttp, bleak, fastmcp>=3.0, Pillow, PyYAML`, all unpinned. No design or build file names systemd units or the API-key location. | **Builder.** Owns `build/lofi/provision/` (new) and `build/lofi/wiring/`. Work: `install.sh` (apt list, gateway at its commit with a hashed constraints file, liblc3, the Vosk model checked by sha256, the anthropic SDK); systemd units with `Restart=on-failure`; a tap or voice procedure picker; a long-tap safe shutdown; a 0600 key file; and a wiring note that the Rx feed is unknown until M17. Acceptance: tests that every pip line is hashed and every unit parses; `shellcheck` is clean; pytest passes. |
| 9 | **No human-subjects approval path or people budget.** Every MEASURED AI row depends on them. | major | FU | Untracked: `git show HEAD:arglasses/backlog.md` contains 0 hits for IRB, ethics and consent, and B-53 names facilities only. | `research/pilot-protocol.md:130-135`: Gate 0, IRB covering video, audio, deception, retention and cloud images. `:799`: "about $22k of ASSUMED people costs". B-50, B-51 and B-52 need people. | **Researcher.** Owns `research/pilot-approvals.md` (new) and records in `data/pilot-protocol.yaml`. Deliver: IRB routes with dated fees or ASSUMED tags; draft consent and debrief; draft host letters; a draft 1910.132(d)(2) hazard assessment. Acceptance: every cost carries a src or tag; B-53(8) "IRB of record and people budget" is added; B-50, B-51 and B-52 name the approval as a precondition. |
| 10 | **Spectacle and presbyopic wearers are excluded.** The G2 Rx option breaks $1,000 and is non-returnable. | major | FU, BR | Untracked (0 hits for "prescription" in both backlogs). | `pilot-protocol.md:112`: participants must see near "without spectacles". BOM line 1 is a plano G2. `research/display-human-factors.md:222`: G2 Rx costs +$159, so $984.27 + $159 = $1,143.27. `data/g2-display-path.yaml:114`: Rx orders can only be cancelled within 24 h. HiFi's -/+2 D push-pull lenses set the display focus, not a wearer Rx. | **Designer-lofi and designer-hifi** (design.md text) plus an **analyst** (R-WER-6 draft). Each design states how a myope and a presbyope use it, the per-wearer cost and the sharing model; pilot-protocol states the excluded share. Acceptance: sourced statements in both designs; the P10 Rx question is added to B-53. |
| 11 | **R-WER-2 scores 9.03 h at full credit from the belt bank and ignores the G2's own 0.744 Wh battery**, which the design says may set the shift. | major | FU | Partly: B-48 (M16, after delivery). The scored metric is untracked. | `eval/scorecard.md` (cycle 4): R-WER-2 9.03, credit 1.00, "73 Wh x 0.81 / 6.55 W". `calc/metrics.py:240-249` reads only the belt. `design.md:490-493`: "System runtime is min(bank, G2)". The G2 charges only in its case. | **Analyst** (`calc/metrics.py` runtime and a test) with a LoFi params line. Work: runtime is the minimum over declared batteries. Acceptance: a unit test for the minimum; the LoFi before/after logged as an honest change; HiFi unchanged. |
| 12 | **No data-handling sheet a site could approve.** LoFi sends 720 workspace images an hour to a cloud API, the P6-deferred records log fell off the backlog, and B-53(3) asks the user for an approval that belongs to the site. | major | FU, EI | Partly: B-53(3) and B-11's egress wrapper. The sheet and the records log are untracked. | `design.md:76-78`: one image every 5 s. `cycles/c003/rule-review/P6.md:69-79`: the records log and the privacy question were deferred, and both backlogs have 0 hits for `record.py`. Anthropic's retention page (curl 2026-12-05): flagged inputs may be kept "up to 2 years". `aviation-mx-domain.md:215`: no imagery to the cloud without export clearance. | **Researcher.** Owns `research/data-handling.md` and `data/data-handling.yaml`: one row per hop with rate, retention, encryption and access, a bystander notice, and a non-punitive use clause. The integrator re-files the P6 records-log engineer item and rewrites B-53(3) as "site written approval". Acceptance: every hop sourced or tagged; both backlog rows exist. |
| 13 | **Catch timing is optimistic.** It assumes zero human response time, LoFi R-AI-1 counts one OCR pass where k_confirm 2 of 5 frames are needed, and the 0.2 fps cloud zone poll is timed like a continuous on-site detector. | major | AI | Untracked, except zone path routing (B-84). | The sweep I reproduced (HEAD copy, 100 runs): before-commit at a response time of 0 / 3 / 5 s is LoFi 0.585 / 0.565 / 0.470 and HiFi 0.725 / 0.721 / 0.540. `latency(lofi,'fast')` is 664 ms with no vote term, while `designs/hifi/params.yaml:64` has one. `perception.py:352` stamps a read one pass after capture; `:405` times zone on the fast path. | **Engineer.** Owns `assistant/sim/perception.py`, `run.py`, `model.yaml` and a new test. Work: `alert_response_s` per modality (ASSUMED until B-50); read time = the k-th agreeing frame; poll-period sampling for vlm-path channels. With designer-lofi: a `latency.fast.vote` leaf. Acceptance: tests that raising the response time or k_confirm never raises before-commit; before/after for both tiers at 300 runs. |
| 14 | **Recall counts only the program's own 48 error modes.** Real error mixes are covered at 0-0.68, so adding modes (B-61) can lower the score. | major | AI, EI | Untracked as a metric. B-61 cites the coverage numbers but leaves the metric unchanged. | `data/error-base-rates.yaml:585` (`coverage-sim-error-types-in-real-mixes`): sim-mode strict coverage is CaptainCook4D 0.308, Assembly101 0.0, UK CAA 0.243, Graeber-Marx 0.64, FAA GA 0.677. `assistant/replay/RESULTS.md:172-181`: Technique 502 and Preparation 410 of 2,574. `pilot-protocol.md:100,407`: natural errors enter only secondary analyses, and unmodelled deviations count as false alarms. | **Researcher** (`data/error-taxonomy-coverage.yaml`) with an **engineer** (an unscored block in `assistant/sim/run.py`). Print `recall_over_observed_taxonomy` next to R-AI-4 and make the catch rate over all observed deviations a pilot co-primary endpoint. Acceptance: the block appears in both `sim_*.json` files; STATE.md quotes it. |
| 15 | **The HiFi head unit may not fit inside its goggle.** The inner size is unpublished, no frame CAD exists, and the goggle may be discontinued. | major | BR | B-87 is mis-prioritised (draft 43/61; frame CAD is one clause of it). It was c003 critique #15 and was "not addressed". Measuring the goggle is untracked. | `data/eye-protection-integration.yaml:351-353`: inner width, height and depth are all `null`. Notes in the same record: Zoro marks S3970HS discontinued. The design puts two engines, two lens carriers and the OAK-FFC brow bar under the goggle. | **User** (B-53): buy one S3970HS now and record its inner dimensions. **Builder**: `build/hifi/cad/` frame inside a parametric goggle envelope. Acceptance: dimension tests for engine and lens positions and clearances; a DRYRUN manifest giving the minimum interior and mass. |
| 16 | **HiFi's scored AI assumes per-procedure trained models** that can only be trained on pilot video from a working HiFi. There is no data plan, no train/test split and no app runtime. | major | BR, AI | Untracked. The split was c003 critique #17 and was "not addressed"; B-65 is research only. | `designs/hifi/params.yaml:117`: step recall 0.816 comes from an IndustReal model trained per procedure (toy assembly). `designs/hifi/design.md:528`: "Train ... on the pilot video". `grep split research/pilot-protocol.md` finds nothing. `build/hifi/` holds only `registration/`. | **Researcher with designer-hifi** (`research/hifi-model-plan.md`, `design.md` FM-16/17). Work: a first-article column for untrained or zero-shot models; data budgets; a participant-split rule (complements P21); builder rows for the overlay app and VLM serving. Acceptance: an unscored zero-shot sim row; the split rule in the protocol. |
| 17 | **Hangar environment rules are not requirements:** NEC 513 classified zones, phosphate-ester fluids and a -20 to +45 C ramp. | major | FU, EI | Untracked. B-88 covers lab agents only. | `aviation-mx-domain.md:178` (Class I Div 2, UNVERIFIED), `:182` (fluids), `:184` (temperature), and `:237` ("declare a non-HAZLOC scope ... before field trials"). Neither design.md mentions it. AM-1 and AM-3 work enters those zones. | **Researcher.** Owns aviation-mx-domain F7/F10 and its data: a table per AM procedure of the zones entered, and resin compatibility with Skydrol and Jet A. The designers add a scope line; B-53 gains "ask the hangar host for its classified-area map". Acceptance: the table with srcs; scope lines in both designs. |
| 18 | **The simulator gives LoFi count checks full coverage of a bay or panel that a 151-176 mm crop cannot show.** | major | AI | Untracked. B-24 covers well, zone and step; B-33 covers count semantics. | `design.md:328`: "the sensor-resolution crop of the gate region". A 1000 px crop is 14.3 deg, or 176 mm at 700 mm (`am2_panel.yaml:9,17`: a bay at 700 mm, 24 fasteners at 600 mm). `perception.py:412-414` has no region term. LoFi AM-2 fod_left recall is 1.0. | **Engineer** (`perception.py`; a `region_mm` key on counts, a Rule-3 input) with **designer-lofi** (a crop rule or tiling with its API cost). Acceptance: a test that a region wider than the crop lowers count recall; before/after at 300 runs. |
| 19 | R-DSP-7 states no region or statistic, so the design's own layout rule decides the 0.3 deg pass. | minor | EI | Untracked. The B-77 draft adopts the 50 mm rule (0.298). | `requirements.yaml:129-136`; `designs/hifi/params.yaml:53`. | **Analyst**: fix the region (an SBS plate at 0.40 m) and the percentile in calc (proposal below). |
| 20 | About half the scored weight sits on ASSUMED targets, no weight has a source, and the 0.25 confidence floor pays for ASSUMED booleans. | minor | EI | B-88 is mis-scoped. | `calc/metrics.py:711` (HEAD): `CONF_FLOOR = 0.25`. Tally by EI: 44/93 (LoFi) and 51/121 (HiFi) of the weight rests on ASSUMED targets. | **Analyst** (B-88 owner): a `weight_src` per row; extend B-88 to R-AI-4, R-AI-6, R-SNS-1, R-WER-1, R-WER-2 and R-AI-1. |
| 21 | Comfort over a shift is scored as total mass only, with no wear time or balance. | minor | EI | B-78 (P7, slipped from cycle 4). | `requirements.yaml:247-253`. | B-78 owner: R-WER-7, scored from measurement only (below). |

## Dropped or changed on verification

- **AI: mispick near-miss term. Dropped** as tracked. The cycle-4 integration filed it as B-107 (draft 31/61).
- **EI: confident misreads inert in the simulator. Dropped** as tracked. B-29 (draft 21/61) now holds the per-class
  misread on frames that read and the pmax ceiling, and B-46 holds "an inert constant earns nothing". The code
  structure was confirmed (`perception.py:346-355`).
- **AI: zone poll and outage. Split.** B-84 tracks the path routing. The poll timing moved into #13 and the outage
  cue into #2.
- **BR: "B-11 ranked 14th". Superseded.** The draft puts B-11 first in the builder slot. The scope criticism holds (#1).
- **BR: "nothing powers the Rx board". Downgraded to a wiring note in #8.** The design already carries it as open:
  `designs/lofi/params.yaml:113` `camera_extender` is ASSUMED (a Botland extract says the Rx board is fed through GPIO
  pins), and M17 checks the Rx feed.
- **AI: response time. Size corrected.** At 3 s the loss is small: LoFi before-commit goes 0.585 -> 0.565 and HiFi
  0.725 -> 0.721. The large drop at 5 s comes mostly from `commit_grace`, which is capped at 5 s and is ASSUMED
  (`assistant/sim/trace.py:43-45`). Merged into #13.
- **FU: IRB. Downgraded from blocker to major.** The user's own M30 bench test needs no IRB; Gate 0 gates only the pilot.
- **EI: the measurement counterfactual. Numbers not re-run.** The structure is confirmed: the ladder cap, the pilot
  grade and the absence of any integrated row (#3).
- **EI: R-DSP-7. Downgraded from major to minor (#19).** B-77 states its layout rule openly, and FM-3 checks it.
- **EI: R-DAT-1 scored from declared design keys. Modified.** P6 rejected scored declarations because they can be
  gamed: R-REC-1 was rejected, and R-DAT-1 was deferred "until code exists that measures it"
  (`cycles/c003/rule-review/P6.md:10`). #12 keeps the sheet and the records-log item only.
- **EI: wear time. Downgraded from major to minor (#21).** It can only be scored from measurements after a build, and
  B-78 owns P7.
- **FU: Connecticut PA 26-73. Not used as evidence:** it is an UNVERIFIED search extract.
- **BR: no validator CLI. Merged into #7.** **AI: vote latency. Merged into #13.**

## Proposed new requirements or rule changes

Each one needs a red-team review before adoption (CYCLE.md Rule 3), and the proposer gives before/after for both tiers.

1. **R-SYS-1: integrated catch on the built unit** (#3).
   - The value is the share of seeded errors in a pre-committed M30 script that the built unit cues or alerts before
     the commit point.
   - It is read only from a non-DRYRUN `measurements/<tier>/` record that passes `measurement()`, and is None (0 credit)
     until then.
   - Its weight is taken from the sim rows, with the amount justified.
   - Extend the ladder to as-worn display and tracking leaves.
   - Test: a DRYRUN record earns 0.
2. **R-SAF-5: lost assistance is shown** (#2).
   - Any loss of a sensing or decision channel (camera frames older than 2 s, the OCR process, the VLM link, a G2
     temple) is on the display within 3 s (ASSUMED until a source replaces it) and stays until it is restored.
   - During an outage the engine emits no step-complete.
   - It is scored first from the runtime test, later from an M-row.
3. **R-AI-9: ALERT precision at sourced base rates, spoken and glance reported separately, plus B-28's heed rule** (#5).
   - Precision comes from `per_channel.precision_at_base_rates` under the B-60 sourced rates.
   - The headline heed becomes a function of precision (a Rule-3 change to `model.yaml`); the 1.0 / 0.8 rule becomes the
     reported upper bound.
4. **Recall weighted by the real error mix for R-AI-4/5/8** (#14).
   - Per domain, sum class share x the recall of the modes mapped to that class; unmapped classes count 0.
   - Today's value stays as an unscored `recall_enumerated`.
   - A monotonicity test checks that covering a new class never lowers the score.
   - Run it unscored for one cycle first.
5. **New simulator constants** (#13):
   - `alert_response_s` per modality (ASSUMED until the B-50 Wizard-of-Oz block measures it);
   - LoFi `latency.fast.vote`, derived from `k_confirm`;
   - `path: vlm` with poll-period sampling for the zone, count and detail channels.
6. **Procedure provenance as a rule input** (#6).
   - A hangar procedure carries doc, revision and effective date plus a per-value `ref`, or `example: true`.
   - The guard blocks value cues without doc/rev in live mode.
   - The scored sims stay byte-identical.
7. **R-PRC-1: procedure authoring** (#7).
   - The value is the step-level F1 of an authored graph against the `assistant/procedures/real/` gold, plus reviewer
     minutes per step.
   - It is None until `assistant/authoring/` exists.
8. **R-WER-2 = the minimum over every declared battery** (#11).
   - The G2's 0.744 Wh (UNVERIFIED) with an ASSUMED draw until M16.
   - If the head battery is declared without a draw, the row is None, not full credit.
9. **R-WER-6: usable at 45 cm by a wearer with -6..+4 D and a +2.50 add** (#10). It is judged from a design statement,
   then from a fit record.
10. **R-DAT-1, only on P6's condition** (#12). It is proposed only after B-11's default-deny egress test exists. The
    records log is an engineer item, not a scored declaration.
11. **R-ENV-1, R-SAF-6 and an extended R-SAF-2** (#17).
    - R-ENV-1: the operating-temperature span is covered by every powered worn part's rated range, taken from data
      records.
    - R-SAF-6: the design declares its HAZLOC scope (the NEC 513 zones excluded, with a source).
    - R-SAF-2 for AM tiers adds phosphate-ester fluid.
12. **Minor rule changes** (#19-21):
    - R-DSP-7 gets a fixed SBS-plate region and one percentile, with the pose term computed in calc;
    - every requirement gets a `weight_src`;
    - confidence is 0 when the leaf that decides a row is an ASSUMED boolean;
    - R-WER-7: comfortable wear time and forward moment, scored only from measurements.
13. **Process: every critique finding gets a backlog id or a written rejection at integration.** Critique #11, #15 and
    #17 from cycle 3 got neither and reappear here as #7, #15 and #16.
