# Cycle 3 critique: what most stops working glasses from helping in a lab or hangar

Date 2026-12-05. Base: HEAD `2784c98`. Backlog ids come from the integration's working-tree `backlog.md`, which is
still being written. B-56 to B-71 are new there, and "n/40" is an item's position among the 40 Ready items. Three
critic lenses were merged: BR (build reality), AI (AI realism) and EI (evaluation integrity). Every blocker and major
finding was re-checked:

- Simulator and scorer runs used a private `ARGLASSES_OUT` and in-memory patches only. The scripts are in
  `/tmp/tmp.Y2SHesE3CC`: `live.py` (naive live adapter), `probe.py` (scorer probes), and copies of the AI lens's
  `exp.py`, `exp2.py` and `exp5.py`. All runs used 100 runs and seed 7.
- Two primary pages were read with curl: the Even SDK READMEs and arXiv 2609.31699.
- No web searches were used, and no repo file other than this one was written.

## Summary

1. Nothing in the repo yet turns the $941 LoFi order sheet into glasses someone can wear. `build/` does not exist. The
   cycle rules and the scorer both steer work away from building. The "score > 70" trigger has deferred B-8 and B-11
   twice. Meanwhile, sourcing alone with no hardware could raise LoFi from 65.5 to 86.3 against its claimed 92.1, so
   only 5.8 points need measurement.
2. The engine cannot consume a live camera, because every reading must carry its true step and labels must match
   character for character. A naive live adapter raised 3 false ALERTs on 4 correct reads, and removing the
   simulator's step oracle cuts LoFi before-commit from 0.717 to 0.664.
3. Levers the program wrote itself prop up the R-AI headline:
   - ASKs are scored as heeded 80% of the time, although they are right 2.8% of the time. Under probability matching,
     omission recall falls from 0.639 to 0.018.
   - Recall halves when the hand-authored verify gates are removed.
   - Spurious voice "next" commands raise the catch rates.
4. Two gaps hit the bench and the hangar directly:
   - The most frequent sourced wet-lab error, a wrong well, is never caught at WL-1's master-mix dispense in either
     tier.
   - LoFi has no confirm input that works with gloves in a hangar: its speech recognition is rated to 63.8 dBA, and
     the hangar is 85 dBA.
5. Cycle 3 should:
   - reserve a builder slot for the B-11 gateway path, then for B-8 re-scoped so nothing attaches to the protector;
   - add one engineer item for untagged live reads;
   - move B-28 up;
   - send the rule and requirement proposals below to red team.

## Ranked findings (impact on the user goal per unit of effort)

| # | Title | Sev. | Lens | Tracked as | Evidence (verified) | Proposed cycle item: role / owned files / acceptance |
|---|---|---|---|---|---|---|
| 1 | The cycle rules and the scorer steer work away from building | blocker | BR, EI | untracked. B-8 is 19/40 and B-11 27/40, both Ready since cycle 0/1 | `CYCLE.md:67`: the build rule applies only "once a track scores above 70". `cycles/c002/plan.json` deferred lofi-bringup-harness ("binds only above score 70") and lofi-mount-cad. `eval/history.jsonl`: LoFi went from 65.1 to 65.5. `probe.py` forced every leaf_grade and check to 1.0 with the model grade at 0.5: LoFi rises from 65.5 to 86.3 and HiFi from 59.4 to 85.2, so only 5.8 / 4.0 points need MEASURED inputs. `calc/sources.py:6` (URL = 1.0) gives a vendor page the same grade as `:20` (MEASURED = 1.0). This corrects the "next gains need hardware" line at HEAD `STATE.md:29`. | **Orchestrator**, as a rule change after red team. Files: `CYCLE.md`, the planner prompt in `cycle/`. Change the trigger to "the track's BOM is orderable" and reserve one builder slot per cycle from cycle 3. Acceptance: a Rule-changes entry; `c003/plan.json` holds at least one builder item (#3 or #4); `build/lofi/` exists at cycle end with green tests. The evidence-ladder half is P2 below. |
| 2 | Live reads cannot be tied to a step, and labels must match character for character | blocker | BR, AI | untracked. B-24 covers a neighbour read inside one event; B-33 covers count and detail misattribution | `events.py:35`: `Obs.step` is required. `engine.py:149` drops a reading whose step is unknown, and `:172` compares labels with exact `!=`. The simulator fills in the true step (`sim/perception.py:268, 294`). `assistant/perception/` holds only `base.py` and `jsonl.py`. `live.py` (WL-1, reads tagged with the current step) raised 3 `wrong_object` ALERTs on correct work: the previous tube still in view, `"2x qPCR Master Mix\nLOT 2611A EXP 2027-06"`, and `"2X"`. `exp.py`, with no step tag: LoFi recall 0.822 → 0.788, before-commit 0.717 → 0.664, FA/h 0.97 → 1.20. `exp2.py` adds 0.5 background label reads per minute (an ASSUMED rate): LoFi 0.653 / 0.508 / 5.18 per hour, HiFi 0.708 / 0.597 / 4.93 per hour. `bench/LOOKALIKE.md:34-37`: `exact` gives 16.5-22.9% false reads, `lev1` confirms the lookalike on 94.9%, `aware` 0.0-0.1%. | **Engineer**. Files: new `assistant/live/{attribute.py,match.py}`; `assistant/sim/perception.py` (untagged mode, `bg_read_per_min {v, src}` ASSUMED); `assistant/tests/test_live_attribution.py`. Acceptance: the `live.py` sequence gives 0 ALERTs. A GAPDH-F read during `mm_primer_r` gives exactly one `wrong_object`. A bench label of an omitted step does not mark that step ok. `sim_*.json` reports R-AI-4..8 tagged and untagged for both tiers (untagged stays unscored until red team, P4). |
| 3 | No display and voice path can be built yet, and B-11 (now gateway-first) is 27/40 | blocker | BR | B-11, B-57(1): tracked but ranked too low | Even `flutter_enterprise_sdk` README (raw.githubusercontent.com, curl 2026-12-05): "alpha, with access by application … After approval … Enterprise-enabled firmware". `enterprise_sdk` README:43: "physical enterprise glasses". `designs/lofi/design.md:42, 88-89, 421` route the display, microphones, speech recognition and cloud through an Android app that does not exist. `data/g2-display-path.yaml:315` (Pi-hosted gateway, stock firmware) is not in design rev 1.1. `git ls-files arglasses \| grep -ciE 'kt$\|gradle\|android\|runtime\|bringup'` = 0. The §2d RAM table has no gateway line. | **Builder**, in the cycle-3 builder slot. Only the gateway half of B-11. Files: `build/lofi/runtime/{display.py,voice.py}`, `build/lofi/bringup/bringup.sh`, `build/lofi/tests/`. Acceptance: B-11's own (mock HTTP replay with per-cue timestamps; a guard-withheld string). `bringup.sh --dry-run` checks the camera list and gateway health, renders "HELLO" and starts the M28 `free -m` log. The Android relay becomes a named remainder. B-57 (designer-lofi) adds the gateway and recogniser lines to the RAM table. |
| 4 | B-8 would build the Z87 modified-PPE layout into the CAD | blocker | BR, EI | B-8, B-57(2), B-67: tracked, in the wrong order | `research/eye-protection-integration.md:19`: every part on the OG110AF is a §5.6 accessory. It needs at least 4 high-mass, 6 high-velocity, 1 lateral and 1 ignition device as worn, or the part comes off. `:119`: route C. `:230`: at D3 goggle steps the camera has no carrier. B-8 still says "on the MCR OG110AF". No lab quote exists (B-67 is 32/40). Nobody may wear the build at a bench or on a hangar floor until this is settled. | **Designer-lofi, then builder**. Do it inside B-57 or after it, since both write `design.md`. Re-scope B-8 to route C: camera and Tx board on a non-PPE carrier (a headband or bump-cap clip, with sourced price and mass), and the G2 on its own retainer. Files: `designs/lofi/{design.md,params.yaml,bom.csv}`, `data/lofi-parts.yaml`, `build/lofi/cad/` (build123d and STL). Acceptance: zero attachments to the OG110AF (or a dated route-B quote); worst-case BOM ≤ $1,000; a CAD test checks the 10° ± 2° aim wedge and the clamp range; head mass and M20 aim re-derived. |
| 5 | ASK compliance decides the headline, and B-28 is 22/40 | major | AI | B-28: ranked too low | Private `sim_lofi.json` `sensitivity.ask_probability_matching`: recall 0.822 → 0.604, omission 0.639 → 0.018, wrong_well 0.415 → 0.013. HiFi: recall 0.845 → 0.622, omission 0.668 → 0.018. `asks.precision_at_base_rates` is 0.028 (LoFi) and 0.027 (HiFi). The Ready items ranked above B-28 move R-AI-4 by hundredths. | **Analyst**. Files: `assistant/sim/model.yaml` (new `ask_compliance_rule`), `assistant/sim/run.py` summary keys, a test. Acceptance: the headline ASK compliance becomes a sourced function of ASK precision at base rates (a cry-wolf curve: Bliss 1995, Meyer 2001), and the flat 0.8 is reported as an upper bound. R-AI-4/5/8 for both tiers before/after under Rule changes. A test: raising the ASK rate at fixed precision does not raise recall. |
| 6 | Wrong well, the most frequent sourced wet-lab error, has no catch path at the master-mix dispense | major | AI | B-60 (rate weighting), B-44 / B-31 (HiFi, cues). The WL-1 catch path is untracked | Private sim: WL-1 `wrong_well_mm` recall 0.0 in both tiers (n 41 LoFi, n 30 HiFi). `data/error-base-rates.yaml:545`: wrong_well is 0.74 of the expected errors per run. `well_alerts: false` in both designs (`lofi params:131`, `hifi :111`). The LoFi tip sigma is 9.7 mm against a 9 mm well pitch. `wl1_qpcr.yaml`: no step verifies `dispense_mm`. | **Designer-lofi with an engineer**. Add a mechanism a real plate workflow supports that needs no tip localisation, such as a column-by-column plate-map cue with a per-column confirm (#9's input) and a column-count check at the seal gate. Files: `assistant/procedures/wl1_qpcr.yaml` (edit logged under Rule changes, P3), `designs/lofi/params.yaml`, an engine test. Acceptance: `wrong_well_mm` recall > 0 in both tiers with FA/h within target. After B-60, rate-weighted recall is printed next to R-AI-4. |
| 7 | The R-AI rows score an error set the program wrote: verify gates are hand-authored and unprotected, and the real SOPs are left out | major (EI: blocker) | EI, AI | partly: B-63 (graph gaps), B-10 (draft scoring). The scored set and file protection are untracked | `procedure.py:109-110`: `load_all` reads only `procedures/*.yaml`. `procedures/real/README.md:124-126`: with every verify list emptied, recall falls 0.914 → 0.448 (CDC) and 0.769 → 0.434 (WL-1). README `:107, :109`: CDC 13.84 asks/h; AC43 before-commit 0.457 (LoFi). `CYCLE.md:44`: Rule 3 covers targets, weights and `model.yaml`, not procedure files. | **Engineer with an analyst**. Files: `assistant/procedure.py` (derive each commit step's verify list from `errors[].commit`; lint extra hand entries); new `assistant/procedures/MANIFEST`; `assistant/tests/test_procedure_manifest.py`; `assistant/sim/run.py` (an unscored `real_sop` block). Acceptance: the manifest test fails on any edit to errors, severity, commit or verify without a Rule-changes line. A `real_sop` block per tier is in `sim_*.json`. Derived gates reproduce R-AI-4 within 0.02, or the difference is logged. |
| 8 | False voice "next" commands raise catch rates | major | AI | untracked. B-30 and B-51 model only command success | `sim/perception.py:268`: voice `step_start` is emitted only at true step boundaries, and there is no false-accept key. `exp.py`, LoFi: 10/h gives recall 0.822 → 0.862 and before-commit 0.717 → 0.746; 30/h gives 0.872 / 0.775, and omission before-commit 0.433 → 0.599. HiFi at 30/h: before-commit 0.773 → 0.814. FA/h is unchanged; asks/h rises 3.64 → 5.52. arXiv 2609.31699 §4 (UAV rotor context, read with curl): every front-end "fires 25–50 times per hour on real" environmental sounds. | **Engineer**. Files: `assistant/sim/perception.py`, `assistant/engine.py`, `assistant/tests/test_sim_honesty.py`. The design owners add `ai.channels.voice.false_accept_per_hour {v, src}` (ASSUMED). Acceptance: a test shows that raising the false-accept rate never raises recall, before-commit or protected. A spurious advance leaves the skipped step unconfirmed, or counts toward R-AI-6. B-51's acceptance gains a false-accepts-per-hour row at 85 dBA with two people talking. |
| 9 | LoFi has no step-confirm input that works with gloves in the hangar | major | BR | untracked | `lofi params.yaml:96`: `asr_noise_dba` 63.8, against an 85 dBA hangar. HiFi is rated to 88 dBA (`hifi params:81`), so this is LoFi only. `procedures/real/README.md:47` (G18): these gates open only on a voice "next". `design.md:455-457` says "plan for touch or phone confirmation", but no such input exists: a grep finds only the comment at `events.py:14`. `research/wetlab-domain.md:233`: "head nod or a foot pedal. No touch UI." | **Designer-lofi with an engineer**. A BLE or USB HID foot switch, or a wrist button usable with gloves: a BOM line with a URL price and current draw inside the Pi's USB budget. `assistant/live/button.py` maps a press to `step_start`. A sim channel with ASSUMED compliance. Acceptance: the worst case stays ≤ $1,000. Private_sim on AM-* and AC43, with voice over its limit, gives before/after for the G18-gated modes. |
| 10 | Cheap scorer loopholes are open (fix before B-43 and the evidence-% gates) | major | EI | partly: B-46 (connected_tools for R-AI only), B-26 (derived from ASSUMED). The rest is untracked | `probe.py` results:<br>- A name-only `connected_tools: [{name: any balance}]` lifts LoFi from 65.5 to 67.6 (`metrics.py:212` counts `len()`, and `:299` falls back to 1.0).<br>- 15 URL leaves that no code reads, placed under `ai.channels`, lift LoFi 65.5 → 67.0 and evidence 53.7% → 62.2%. `metrics.py:254-262` averages every leaf under a prefix; `camera.fps`, `shutter` and `aim_pitch_deg` are read by no sim or calc code.<br>- `safety.z87` sourced as "ASSUMED: nothing" scores 63.5 (LoFi) / 57.9 (HiFi) with no hard_fail, because `score.py:78` tests credit only.<br>- `check('derived: my guess')` grades 0.5 (`sources.py:166`). | **Analyst**. Files: `calc/{metrics,params,sources,test_grading}.py`; `eval/score.py` by planner release. Acceptance, as tests: a name-only tool gets credit 0. Unread leaves change no evidence. An ASSUMED or UNVERIFIED as-worn z87 is a hard_fail (P5). A derived src that names no input grades 0. Before/after for both tiers logged. |
| 11 | The user's real labels cannot be enrolled: procedures hold invented strings, and handwriting is unmeasured | major | BR, AI | untracked. B-64 benches synthetic renders of the procedures' strings | `wl1_qpcr.yaml:4`: "volumes illustrative". Labels such as `GAPDH-F 10uM` are invented, and matching is exact (`engine.py:172`). `research/wetlab-domain.md:157-158`: handwritten marker, 2-3 mm characters. `bench/README.md:667`: handwriting is unmeasured. | **Engineer**. Files: `assistant/enrol.py`, `assistant/runsheet.py`, `assistant/tests/test_enrol.py`. One label photo per step object yields OCR and code aliases, and lookalike pairs within one edit are flagged. A per-run sheet (samples, lots, plate map) is checked by `procedure.validate`. Acceptance: CDC-RTPCR enrolled from `bench/render.py` renders replays with #2's matcher with 0 false `wrong_object` on correct reads, and the lookalike pair is reported. A handwritten row is added to B-52's acceptance. |
| 12 | HiFi registration, render and tool software exists nowhere and is not on the backlog | major | BR | untracked | `designs/hifi/design.md:432-456` (§10 steps 4, 6-8) assumes DepthAI VIO with a late AprilTag pose, a 3840x1200 side-by-side renderer, per-user SPAAM, a NorTronic BLE parser and SBI over RS232. `git ls-files` shows no such code. R-DSP-7 is 0.504° against a 0.3° target. OpenCV 4.12.0 here has `cv2.aruco.DICT_APRILTAG_36h11` (checked). | **Engineer**. Files: `build/hifi/registration/{tags,spaam,render}.py`, `build/hifi/tests/`. Acceptance: a 36h11 tag pose from synthetic renders at 0.40 m, with the error reported. SPAAM DLT recovers a known projection from at least 6 synthetic pairs: under 0.05° with no noise, error reported at 1 px noise. A side-by-side disparity test at 0.45 m. An FM-5 harness spec. All of it runs on the owned J4012 and a monitor before the waveguides and driver board are bought. |
| 13 | The step recogniser adds little to scored catches but drives LoFi's cloud dependency | major | AI | untracked. B-59 covers its noise, not its value | `exp5.py`, with `ai.channels.step` removed: LoFi recall 0.822 → 0.817, before-commit 0.717 → 0.701, omission before-commit 0.433 → 0.394. HiFi recall 0.845 → 0.851 and before-commit 0.773 → 0.771. `trust_sequence: false` in both designs (`lofi params:128`, `hifi :108`). LoFi `offline_capable` is false because step checks call Haiku (`params:105`). | **Engineer with both designers**. Add an unscored ablation row to `sim_*.json`. Then either give late recognitions a use (a targeted ASK: omission before-commit up by at least 0.05 in both tiers, with FA/h and asks/h on target) or drop the channel, and with it LoFi's per-5 s cloud call. |
| 14 | Requirements miss or invert what a lab or hangar needs | major | EI | partly B-4 (sources for the R-AI-5 and R-AI-8 targets) | `requirements.yaml:154-160`: R-AI-3's LoFi target is false. Probing LoFi with offline = true drops the score from 65.5 to 64.8. No requirement covers data egress or records, though `research/aviation-mx-domain.md:111-138` cites EAR 734.18, ITAR 120.54, 14 CFR 3.403 / 91.417 and EASA 145.A.45/55. R-WER-1's LoFi target is 130 g (`:205-212`), but `research/display-human-factors.md:214` says "≤ 50 g all-shift … a headband number", and LoFi carries 132 g on nose and ears. SPAAM takes 1-2 min at every donning (`hifi design.md:115`) and is unscored. The simulator has no assistant-off baseline. | **Analyst**, extending B-4. Files: `requirements/requirements.yaml`, `calc/metrics.py`, `designs/README.md`. Acceptance: P6-P9 pass red team; the rows appear in a private scorecard for both tiers with before/after. |
| 15 | HiFi has no frame CAD, and the FM-1 impact test is unbudgeted | major | BR | B-67 (quotes), B-49 (test). Frame CAD is untracked | `hifi design.md:435`: "Print frame v1", but no CAD exists. `eye-protection-integration.md:137`: about $3,224 per head-worn set, and FM-1 destroys 16 sets. The worst-case margin is $90.54 (`hifi design.md:35`). | **Designer-hifi with a builder**. Files: `build/hifi/cad/` (build123d, STL and STEP, a dimension test). `mass.head.frame` comes from the CAD volume times a sourced PA12 density. An FM-1 dummy drawing. Acceptance: the CAD test passes, and the FM-1 cost (a quote, or ASSUMED naming the B-67 quote) is recorded against the margin before any HiFi order. |
| 16 | The $1,000 LoFi figure leaves out landed cost and tools | minor | BR, EI | B-4 (shipping, tax, phone). The printer and tools are untracked | `design.md:343`: shipping and tax are not in the BOM. `:383`: the tools are unpriced. The headroom of $58.68 is 6.2%. `README.md:15` excludes the phone and cloud spend, so this is a rule question, not a scorer bug. With the phone the build is $1,111.31 (`c002/lofi-rev1-1-order-safe.md:276`). | **Analyst with designer-lofi**, inside B-4. A tax-rate parameter, shipping per vendor, and a print-service quote. Tools as a separate total. A decision on whether a phone is still needed on the gateway path (#3). |
| 17 | HiFi's trained channels would be measured on the pilot they were trained on | minor | AI | untracked | `hifi design.md:456`: "Train … on the pilot video". `research/pilot-protocol.md` has no train/held-out rule (grep). The lens's exp4 figure (HiFi FA/h 0.61 → 0.80 with zero-shot detail fp) was not re-run. | **Researcher**. Files: `research/pilot-protocol.md`, `data/pilot-protocol.yaml`. Split by participant. MEASURED R-AI rows may come only from participants never used for training. |

## Dropped or changed on verification

- **AI: always-answer count credited as catches.** Confirmed in code (`sim/perception.py:360-362`) but dropped, because
  the working-tree B-33 acceptance already demands "raising count.fp never raises count recall … count.fp 1.0 does not
  score above 0".
- **AI: LoFi R-AI-1 has no vote term, and Q16 crop localisation.** Dropped as tracked: B-57(5) covers "the OCR crop
  localisation rule, its latency leaf in the R-AI-1 path". Suggestion: add the 2-of-n vote frame to B-57's acceptance.
- **AI: rate-weighted recall 0.56.** The reporting half is now B-60 (`recall_real_mix_weighted`). Only the missing
  WL-1 catch path is kept (#6).
- **BR: "the score cannot pass 70 without hardware".** Contradicted by `probe.py`: 86.3 is reachable with sources
  alone. The finding is reworded in #1: the threshold is reachable, but only through paperwork.
- **BR: display path, "B-11 targets an Android-only SDK and the gateway is not adopted".** The working-tree backlog
  re-scopes B-11 with a gateway backend, and B-57(1) puts the gateway in the trade table. Kept only as a ranking and
  RAM-table problem (#3).
- **BR: modified PPE.** The route and the quotes are now B-57(2) and B-67. Kept as a sequencing fix for B-8 (#4).
- **EI: "the hard budget row scores an incomplete LoFi".** Downgraded to minor (#16): `README.md:15` excludes the
  phone and cloud spend by rule, and B-4 already asks the question.
- **EI: "STATE.md:29 is wrong".** Softened. Some leaves (printed-part masses, display latency) have no vendor page, so
  86.3 is an upper bound. The structural point holds.
- **EI: the AI error set as a blocker.** Downgraded to major (#7). It distorts the numbers but does not stop a
  physical build.
- **AI: "the step recogniser adds nothing".** Reworded to "little". Without it, LoFi omission before-commit falls from
  0.433 to 0.394.
- **AI: false "next" commands, "FA/h unchanged".** Holds, but asks/h rises (3.64 → 5.52 at 30/h), so R-AI-7
  partly penalises it. Kept (#8).
- **AI: background-read figures (0.508, 5.18/h).** These rest on an ASSUMED 0.5 reads per minute and on the critic's
  naive associator. They are reported as a sensitivity, not a prediction.
- **AI: handwritten labels (minor).** Folded into #11.
- **EI: derived-src loopholes (minor).** Folded into #10.

## Proposed new requirements or rule changes (each needs a red-team review before adoption, per CYCLE.md Rule 3)

- **P1. Build trigger (`CYCLE.md`).** Replace "once a track scores above 70" with "once a track's BOM is orderable",
  and reserve one builder slot per cycle. LoFi qualifies now.
- **P2. Evidence ladder and R-BLD-1.**
  - For performance leaves (latency, mass, power, luminance, fps, runtime), a vendor URL grades below a MEASURED log
    of our own unit. The value is ASSUMED until red team sets it, for example 0.75.
  - New R-BLD-1, "demonstrated on the built unit": the share of scored metrics with at least one MEASURED input. It
    becomes hard after a cycle the user names.
  - Test: the paperwork ceiling in `probe.py` falls below today's claimed score.
- **P3. Rule 3 covers procedure files.** It extends to `errors`, `severity`, `commit` and `verify` in
  `procedures/*.yaml`, enforced by a sha256 manifest test. Verify lists are derived from `errors[].commit`.
- **P4. Scored R-AI set and untagged mode.**
  - R-AI-4/5/8 take the minimum over the illustrative set and `procedures/real/`.
  - After red team, untagged (step-free) reads become the scored default.
  - ASK compliance follows ASK precision (B-28).
- **P5. Split R-SAF-1.**
  - R-SAF-1a: a rated protector (design requirement, not hard).
  - R-SAF-1b: the as-worn assembly (hard). It is true only with a MEASURED FM-1 / M12 / M26 log or a site safety
    acceptance record. Until then the scorecard prints "wear gate: closed".
- **P6. R-AI-3 and data.**
  - LoFi is never scored worse for being offline (target true, weight 1, or the row is dropped for LoFi).
  - New R-DAT-1: no frame or audio leaves the site without site approval (EAR 734.18, ITAR 120.54).
  - New R-REC-1: an append-only evidence log, kept at least 365 days (LoFi) and 1,095 days (HiFi) (14 CFR 3.403 and
    91.417, EASA 145.A.45 and 145.A.55).
- **P7. Wear.**
  - Split R-WER-1 into nose/ear-borne mass (50 g, ASSUMED per F11) and band-supported mass (with `mass.support`).
  - New R-WER-4: setup and calibration time per donning.
  - New R-WER-5: no fog or over-temperature over 2 h under the protector (FM-21 / M22; 0.25 floor until measured).
- **P8. Hands-free confirm.** A new R-SNS row: every track has a step-confirm input that works with nitrile gloves at
  85 dBA (voice above its rated limit does not count).
- **P9. Net benefit.**
  - An assistant-off simulator pass in which the wearer self-detects at a sourced rate.
  - R-AI-5 and R-AI-8 score the gain over that baseline (`protected_gain`).
  - Each R-AI target cites a source, or a note says it cannot be verified at the pilot's n_eff of 171.
- **P10. Landed budget (inside B-4).** Rule whether R-BUD-1 counts shipping, a stated tax rate and a print service.
  Tools are shown as a separate total.
- **P11. Grading hygiene (#10).**
  - Evidence is computed only over leaves the metric reads.
  - `connected_tool_count` counts only entries with graded kinds, a range and an interface.
  - A derived src must name a resolvable input.
