# Cycle 2: order-safe rev 1.1 designs, a simulator that no longer pays for noise, bench-sourced model constants and a code safety guard

Date: 2026-12-05 (items ran 2026-12-04 and 2026-12-05). Run in the split form of CYCLE.md: `plan.workflow.js` (8
items), eight concurrent `item.workflow.js` runs (worker, 3 red-team lenses, fixer), five side items through the same
item workflow (four before this integration; silent-confirm-bench landed after it and is added under Side lanes), five
B-55 verification lanes, then this integration. Scored tree: `2784c98` plus this integration's
`eval/` and `research/INDEX.md`. Inputs: `cycles/c002/plan.json`, `results.json`, `side_lanes.json`,
`side_items.json`, `orchestrator_notes.md`.

## Summary

- **LoFi rev 1.1** (Pi 5 2 GB, $941.32) is order-safe under the worst-case rule ruled below ($970.15 <= $975): no
  CONFLICT price is left, every search-extract price is tagged UNVERIFIED (the cycle-1 ruling), and a 12-line order
  sheet with an order-day checklist exists. Acceptance is not fully met: 5 of 15 ASSUMED leaves were sourced (6
  needed).
- **HiFi rev 1.1** ($9,414.35, 32 lines) is orderable from vendor pages except the DisplayModule binocular driver
  board (quote-only). Evidence 46.8% -> 50.6%; AR-coated lenses give R-DSP-5 0.708 (pass). R-SAF-2 is now an honest
  fail. Only 36.0% of BOM dollars grade 1.0 (target 80%): most retail hosts refuse the sandbox.
- **Simulator honesty part 2:** the step channel and its gates can no longer give early credit, a step is reported
  after it ends plus a published delay, and connected tools credit only values inside their range. Raising step
  noise no longer raises any catch rate. Honest regression: HiFi -0.6.
- **Bench to model:** the B-14 bench is reviewed (risk retired), two constants are derived from it and the model
  grade rose 0.200 -> 0.267. Every changed constant is inert at today's designs, so the +0.8 / +0.5 it adds is
  evidence weight only: the B-46 loophole in action. B-46 moves up.
- **Safety guard:** CYCLE.md rule 5 (never sign off, never close an RII, never say airworthy) is now enforced in code
  on every outgoing Alert. No score change.
- **Research:** Z87.1-2003 and -2020 read from the standard text (goggle high velocity 76.2 m/s in both editions);
  the G2 enterprise path needs Even's alpha programme and an Even-installed first image; HiFi rev-2 research finds
  no evidenced package under $10k that reaches R-AI-5 0.85 (best 0.836-0.839) and recommends one worth +1.6.
- **Side items:** sourced records for ASSUMED channel leaves, sourced error base rates and real error-class mixes,
  a seeded-error pilot protocol, and two real public SOPs as task graphs. Five verification lanes landed.
- **Silent-confirm bench** (late side lane, landed after the integration, no score change): on synthetic renders a
  one-edit OCR label matcher accepts the procedures' one-edit lookalikes in 94.9% of design-size frames, and a
  digits-only value parser accepts the pipette-counter digit collisions 100% of the time. The simulator assumes an
  exact matcher and a reader that sees the decimal, and neither design declares either check (B-29, B-57, B-44).

Scores (history line before -> after): LoFi 65.1 -> **65.5** (claimed 93.3 -> 92.1, evidence 50.0% -> 53.7%); HiFi
58.3 -> **59.6** (claimed 92.2 -> 89.4, evidence 46.2% -> 50.6%). Both claimed scores fell again, honestly: the
simulator and the designs both stopped claiming what they could not show.

Checks run by the integrator: `python3 -m pytest -q` 314 passed (no fix or revert needed); `python3 -m calc.sources`
0 source errors over 641 data records; `research/make_index.py` 16 notes; `assistant.sim.run --runs 300`,
`eval.score --cycle 2 --log`, `eval.export_dashboard`. Orchestrator note 6 re-checked: both designs' `safety.z87`
cite protector-marking records (`data/lofi-parts.yaml#mcr-safety-og110af.z87_plus`,
`data/hifi-parts.yaml#uvex-stealth-otg-s3970hs.z87`), graded 0.5, not the standard text.

## Items

Verdict counts are the fixer's final counts over the three red-team lenses (confirmed / refuted / unverifiable).
Quality is the item workflow's 1-5 rating.

### lofi-rev1-1-order-safe (designer-lofi, B-21 + B-42): landed, acceptance partly met, quality 4, verdicts 22 / 5 / 4

- **What changed:** `designs/lofi/{design.md, params.yaml, bom.csv}`, `data/lofi-parts.yaml`. Pi 5 2 GB (PiShop
  $77.50) with a RAM budget (55-67% free, only with OCR detection inputs <= 768 px; M28); the G2's own retainer
  replaced by one Croakies Terra on the protector plus two printed PETG tether clips; every extract price tagged
  UNVERIFIED; cooler ($12.95, worst $15) and SD ($24.95) conflicts settled; 12-line order sheet and order-day
  checklist; option B (B0471 / B0474 USB UVC) priced and not adopted; `audio.asr_noise_dba` 75 -> 63.8 (derived).
  BOM $988.57 -> $941.32, head mass 144 -> 132 g.
- **Fixes after review (four major, all held):** `safety.retained` is ASSUMED until M23 (it cited a cord that no
  longer holds the G2); the $975 worst case held only under a narrower rule than the plan's (ruled below); the PETG
  worst case is relabelled a cross-SKU ceiling; `power.conversion_eff` (a cross-product proxy written as `derived:`)
  was withdrawn. The Pi line moved from Seeed $85.25 to PiShop $77.50.
- **Acceptance:** 1 met under the ruling ($970.15; $980.89 under the literal rule); 5 not met (5 of 15 leaves,
  remainder B-57).
- Report: [cycles/c002/lofi-rev1-1-order-safe.md](c002/lofi-rev1-1-order-safe.md)

### hifi-rev1-1-orderable-evidence (designer-hifi, B-22 + B-2): done, quality 4, verdicts 59 / 4 / 15

- **What changed:** `designs/hifi/*`, `data/hifi-parts.yaml`. Small parts itemised; Lensabl AR-coated near-focus
  lenses (T 0.61 -> 0.708); Sartorius BCE323i balance replaces the ME203E; HDMI and Cat6 cables added; sourced
  power leaves (38.2 W); frame transfer 100.4 ms (UNVERIFIED), so R-AI-1 383 -> 479 ms; exposure 4 ms at 11x gain;
  zone.recall 0.57 from `data/perception-gaps.yaml`; `safety.cleanable` false (Lensabl excludes alcohol cleaning).
- **Fixes after review:** count.fp 0.137 withdrawn, back to ASSUMED 0.05 (orchestrator note 1, resolved); the June
  2024 Sartorius list price regraded UNVERIFIED (grade-1.0 share 56.4% -> 36.0%); same-SKU highs and two missing
  cables added (conflicts-high total $9,909.46, margin $90.54, driver-board ceiling $791.54; a Rice Lake $2,650
  risk row would fail R-BUD-1); the AR reflectance claim narrowed to its two lab samples; order conditions named
  (Norbar BLE profile or a priced #43513; Lensabl's written yes to edging and its per-surface Rv).
- **Acceptance:** evidence >= 50% met (50.6%, no new ASSUMED leaf); R-DSP-5 >= 0.7 met; total <= $10,000 met; >=
  80% of BOM dollars at 1.0 **not met** (36.0%, blocked hosts); the driver-board quote is still outstanding (B-53).
- Report: [cycles/c002/hifi-rev1-1-orderable-evidence.md](c002/hifi-rev1-1-orderable-evidence.md)

### bench-to-model (analyst, B-15 + remainder of B-3 / B-9): done, quality 4, verdicts 42 / 7 / 5

- **What changed:** `assistant/sim/model.yaml` only, plus the review of the B-14 bench (verdict table per headline
  and finding, defect list): the cycle-1 risk "bench unreviewed" is retired. blur_frac_max and
  ocr_logistic_width_px are derived from bench results; misread_base stays ASSUMED with a new value (Rule changes).
- **Fixes after review:** the worker's derived misread_base 0.0015 counted only format-valid wrong strings, while the
  engine alerts on any wrong string, and 13 of 17 object labels contain lower-case words the bench never rendered:
  downgraded to ASSUMED 0.017. The width was re-derived on the stock (no-whitelist) pipeline, closer to the designs'
  PP-OCR, with the class substitution stated. The worker's 0.300 grade is superseded.
- **Sensitivity (re-measured, +/-50%):** live: in_view, in_view_display, assoc_err, voice_latency_s, asr_ok_in_spec,
  asr_ok_over_spec, cue_prevention, cue_lead_frac, p_notice. Inert: f_still, blur_frac_max, misread_base,
  ocr_logistic_width_px, defocus_px_factor. barcode_min_ppm moves only channel counts.
- Report: [cycles/c002/bench-to-model.md](c002/bench-to-model.md)

### sim-honesty-2 (engineer, B-23): done, quality 4, verdicts 16 / 2 / 1

- **What changed:** `assistant/engine.py`, `assistant/sim/perception.py`, `assistant/sim/run.py` and tests; 12 rules
  (Rule changes 2). A test now holds that raising step fp_per_min never raises recall, before-commit or protected.
- **Fixes after review:** a tool is not on a step it cannot reach (the NorTronic read AM-1's wrong 75 lbf·ft in 298
  of 300 runs but could never read the correct 150); a tool kind with no range gets no credit; LoFi's step delay is
  marked ASSUMED; count and detail readings confirm the engine position; an entry range can narrow a record range,
  never widen it; negative delays are refused; wrong_order errors get the earlier start as their time.
- **Effect** (integrator attribution, Scores): HiFi -0.6 score / -1.2 claimed; LoFi 0 (margins shrank). Early alerts
  now refused per 300 runs: LoFi 23, HiFi 25 (unscored).
- Report: [cycles/c002/sim-honesty-2.md](c002/sim-honesty-2.md)

### eye-protection-integration (researcher, B-13 + research half of B-41): done, quality 4, verdicts 69 / 3 / 11

- **What changed:** `research/eye-protection-integration.md`, `data/eye-protection-integration.yaml` (20 `eyepro-`
  records). Z87.1-2003 and -2020 read in full on law.resource.org: goggle high velocity 76.2 m/s (250 ft/s) in both
  (the cycle-1 CONFLICT is closed; the 68.6 figure was a recall). Z87.1-2025 is the current edition (text unread).
  §5.6: every attachment on the LoFi protector, the rev 1.1 tether clips included, makes it modified PPE tested as
  worn. FM-1 should follow the Rx-lens-carrier method (4 high-mass + 12 high-velocity). M12's 1.5 mm rod check moves
  to a headform (the method points a probe at the eye). The 7 x 4 fit matrix is all unknown: no protector publishes
  inside dimensions. BSL-2 decontamination options (a)-(e) for a G2 that cannot take alcohol.
- **Fixes after review:** two gaming vectors closed in the data: standard-text records may not back the boolean
  `safety.z87` (each protector has its own `z87` spec at 0.5), and protector `transmittance_min` values are graded
  UNVERIFIED (0.5), not 1.0.
- Report: [cycles/c002/eye-protection-integration.md](c002/eye-protection-integration.md)

### hifi-rev2-research (researcher, B-44 prep + B-53): done, quality 4, verdicts 63 / 13 / 7

- **What changed:** `research/hifi-rev2-trades.md`, `data/hifi-rev2-options.yaml`. Rebased by the fixer onto the
  committed rev 1.1 tree (`3d1d219`) after all three lenses found it built on a stale one; the headline reversed.
- **Findings:** no evidenced package within $10k reaches R-AI-5 0.85 (best 0.836-0.839) or R-AI-8 0.9 (best
  0.858-0.859); only unevidenced well-alert variants pass 0.85. Kill fact a6 narrowed (the $149 DM-ADTTR-028 is
  single-link; a custom dual-link build is asked for in the B-53 quote text). g2b narrowed (a USB OAK avoids the CSI
  driver; 12 MP at 30 fps not shown over USB 3.1 Gen 1, about 23 fps). R-WER-2 needs <= 28.3 W against 38.2 W; the
  15 W option (3.06 h) puts the VLM path at 1,118-1,687 ms and may fail R-AI-2. Recommended package: voice95
  (conditional on FM-17) + Picus 2 connected pipette + no balance + OAK-FFC 4P -> 61.2 / 92.3 at $8,623.90
  (+1.6 / +2.9). Emitters off: IEC 62471 exempt beyond 82 mm.
- Report: [cycles/c002/hifi-rev2-research.md](c002/hifi-rev2-research.md)

### g2-display-path (researcher, B-53 + B-11 prep): done, quality 4, verdicts 21 / 8 / 1

- **What changed:** `research/g2-display-path.md`, `data/g2-display-path.yaml` (19 records). Kill fact (a)
  narrowed: enterprise use needs an alpha application, a per-serial licence and an Even-installed first image;
  `startOta` cannot install it (LoFi design.md step 6 and the M27 row are wrong). The 14-day return has conditions;
  a $49/month G2 A rental exists (Whim, contiguous US). A Pi-hosted community BLE gateway (MIT) is the fallback ahead
  of Even Hub; its 0-100 ms text queue puts the paper sum at 583 ms mean / 633 ms worst. M1 photon pass lines 250 /
  260 ms. Fallback rank Frame 1, Halo 2; every fallback fails R-WER-1.
- Report: [cycles/c002/g2-display-path.md](c002/g2-display-path.md)

### assistant-safety-guard (engineer, B-35): done, quality 4, verdicts 16 / 4 / 0

- **What changed:** `assistant/guard.py` (`check`, `enforce`, strict mode `ARGLASSES_GUARD_STRICT=1`),
  `assistant/events.py` (`Alert.__post_init__` and `__setattr__` call the guard, so engine, replay, simulator and any
  adapter pass through it), `assistant/tests/test_guard.py`. 59 rules, 130 adversarial strings (27 obfuscated, 21
  negated), 74 must-pass neutral strings.
- **Fixes after review:** missed classes now caught ("Unsafe to fly", "RII performed", "Lot 42 released",
  "Approved.", "Inspection complete", "No need for an RII"); false positives fixed ("Only the inspector may close
  the RII", "Check airworthiness directive ..."). Sim outputs byte-identical; no score change, as planned.
- Report: [cycles/c002/assistant-safety-guard.md](c002/assistant-safety-guard.md)

## Side lanes

**B-55 verification lanes** (landed before the items started; counts confirmed / corrected / not found /
unreachable; audit = sampled checks upheld):

| Lane | Counts | Audit | Notes |
|---|---|---|---|
| sensing-compute-power (carries B-37) | 23 / 14 / 4 / 14 | 26 / 27 upheld, 1 partly (D405 $467.99 not reproduced) | Seeed lists Camera Module 2 and AI HAT+ 26 TOPS as discontinued; the RK3588 $279 box is 8 GB; Seeed now blocks curl |
| cots-display-glasses | 40 / 9 / 7 / 18 | 42 / 42 | G2 canvas 576 x 288 (CONFLICT removed); no-alcohol FAQ confirmed; SDK licences confirmed |
| optics-components-diy | 32 / 6 / 7 / 10 | 38 / 38 | DMGTX0068WUNA $899 and T > 80% re-read; ARM-105 not in store |
| enterprise-ar-headsets | 21 / 6 / 7 / 24 | 27 / 27 | ML2 dates rest on pages the sandbox cannot read |
| perception-channels | 57 / 14 / 1 / 2 | 38 / 39, 1 fixed | IndustReal 0.816 / 20.4 s re-read; well sigma 2.84 -> 2.89 |

**Side items** (spec `cycles/c002/side_items.json`; full item workflow, reports in `cycles/c002/`):

| Item | Role | Quality, verdicts | Outcome |
|---|---|---|---|
| [perception-gap-records](c002/perception-gap-records.md) (B-33 research, B-52) | researcher | 4, 49 / 7 / 1 | Two citable candidates (LoFi step.fp_per_min 1.96 at its 5-s cadence; HiFi zone.recall 0.57, now cited by HiFi), three null results; withdrew LoFi zone 0.477 and HiFi count.fp 0.137; context values stored in percent or per-hour units so they cannot grade a nearby design value |
| [error-base-rates-mix](c002/error-base-rates-mix.md) | researcher | 4, 17 / 5 / 2 | 40 of 48 per-run rates derived (THERP, Lange 2023), 8 ASSUMED with named measurements; real error-class mixes and coverage shares; at sourced rates LoFi text-alert precision is 0.25-0.29, detail 0.03. Unscored: no code reads it yet |
| [seeded-error-pilot-protocol](c002/seeded-error-pilot-protocol.md) (B-7, B-47, B-50) | researcher | 4, 67 / 11 / 5 | 414 seeds, 46 participants, n_eff 171. If the simulator is right, LoFi R-AI-8 (0.725) cannot be shown >= 0.70 at any feasible n (2,104 converted seeds); R-AI-4 power 0.70. FAA Order 8900.2C and AC 21-38 are cancelled |
| [real-sop-task-graphs](c002/real-sop-task-graphs.md) (B-10, B-34) | engineer | 4, 21 / 6 / 2 | CDC-RTPCR (25 steps, 16 modes) and AC43-CABLE (18, 12), not in `load_all()` (score unchanged); 18 format gaps G1-G18; private sim LoFi CDC 0.914 / 0.710, AC43 0.710 / 0.457; CDC asks/h 13.84 (LoFi) and 10.97 (HiFi) exceed R-AI-7 |

**Late side lane: silent-confirm-bench** (builder, inputs to B-29 and B-52; spec in `side_items.json`): done, quality
4, verdicts 14 / 9 / 3. It was in red-team review at this integration (WIP snapshot `2784c98`) and landed on
2026-12-05 (`2a0f1a6`); this entry was added afterwards. Report:
[cycles/c002/silent-confirm-bench.md](c002/silent-confirm-bench.md); write-up `bench/LOOKALIKE.md`.

- **What it built:** `bench/lookalike.py`, `bench/tests/test_lookalike.py` (15 tests, the OCR ones skip without
  Tesseract), `bench/results/lookalike.{json,png}`, `bench/results/raw/lookalike.csv.gz`, `bench/LOOKALIKE.md`; no
  existing bench file changed. It measures how often OCR plus a tolerant check accepts the wrong thing as the
  expected one. Inputs are synthetic renders of the procedures' own strings (the B-14 renderer, Tesseract 5.3.4, seed
  20261207): the 17 `object.lookalike` pairs plus a derived AN3-5A / AN3-4A variant, and 15 value cases from the 19
  value steps. Sizes are both designs' pixel sizes, the 1920 px stream and fixed sizes. The run has 1,474 cells,
  219,474 renders and 341,646 reads, with n 201 per label cell and per value cell at the design and stream sizes
  (each value-curve point pools >= 204) and Wilson 95% CIs. Label matchers: `exact`, `norm` (O=0, I=l=1 folding),
  `lev1` (<= 1 edit) and `aware` (closer to the expected label than to the listed lookalike). Value parsers: `strict`
  (one decimal number) and `fit` (digits only, decimal re-inserted).
- **Headline (the fixer's corrected figures):**
  - `lev1` accepts the lookalike as the expected label in 94.9% [94.3, 95.4] of design-size frames and 93.5% [92.6,
    94.4] at the stream, over the 7 one-edit pairs. No pair two or more edits apart was ever confirmed (d = 2 is one
    pair: 0 / 804 design frames).
  - `exact` / `norm` / `aware` accepted 2 / 6 / 12 of 86,832 distinct lookalike frames.
  - The price of strictness is false alarms on the right item. For the d = 1 pairs, over all sizes: `exact` 21.3%
    [20.7, 21.9], `norm` 13.5%, `aware` 6.8%, `lev1` 1.2%. False alarm follows the expected label's string class,
    not the edit distance: `exact` rejects the short codes S1 / S2 in 55.9% [53.5, 58.3] of design frames and the 15
    longer labels in 0.6% [0.5, 0.8].
  - Frames are correlated through the cell (label x font x size). Under `lev1`, pooled over all pairs and sizes:
    38.3% per frame; 2-of-3 measured 39.3%, against 32.8% predicted from the pooled rate. Within d = 1 the pooled rate
    overstates the 2-of-3 confirm (design: 99.2% predicted, 96.9% measured, 96.6% from per-cell rates), so per-cell
    rates are the structure to use. Given the cell, frames are independent only in this renderer.
  - No read: 395 of 158,388 distinct label images (0.25%).
  - Values, `strict`: no silent confirm at the procedures' sizes (0 / 201 per cell), provided the decimal is read.
    The Research plus counter marks it with a white separator, not a dot, so `strict` on a real counter needs a
    separator detector, which was not benched.
  - Values, `fit`: the Research plus counter digit collisions are accepted 100.0% [99.7, 100.0]. Two collisions are
    structural: 84.5 / 8.45 and 422 / 42.2 (WL-1:mm_water, mm_primer_f, mm_primer_r). 100 / 10 is conditional on
    the pipette models (7 of 12 model pairs; WL-2:t1-t3). That makes 3 structural + 3 conditional steps, and 4 of the
    6 carry a `wrong_value` error.
  - Value curves per display type: counter 100% from 6 px; OLED 99.5% at 6 px; seven-segment with the tessdata_ssd
    `7seg` model 65.3% at 6 px and >= 99.6% from 8 px; seven-segment read by the English model 7-32%. No source read
    confirms seven-segment glyphs for any value kind, so seven-segment for balances is ASSUMED.
- **What it means for the simulator:** the simulated wrong_object and wrong_value recalls (LoFi 0.947 / 0.861, HiFi
  0.934 / 0.922) hold only for a design whose label check is `exact`, `norm` or `aware` and whose value check reads
  the decimal position. Neither design declares one. Under `lev1`, text verification catches no d = 1 lookalike; the
  text-only loss is on AM-1:install, WL-1:mm_primer_r, WL-2:t1 and t2, while WL-1:mm_mix keeps its barcode. The
  suggested model.yaml structure and constants are in LOOKALIKE.md "What this implies for the simulator" (B-29).
- **Fixes after review:**
  - Analysis defect: the five pairs whose LoFi size is 20.0 px had their px20 cells counted twice, plus phantom
    degraded px20 cells. Such cells are now marked `alias_of` and counted once. The overall counts, the all-sizes
    false alarm, the correlated-frame figures and the no-read count were recomputed on distinct cells; the design and
    stream keys did not change.
  - Conclusions rewritten: per-cell rather than pooled rates; the 100 / 10 collision is conditional, with every model
    pair enumerated in code; false alarm keyed by string class. The simulator impact was narrowed: 5 of 7 one-edit
    steps carry `wrong_object`, mm_mix keeps its barcode, 4 of 6 collision steps carry `wrong_value`, `strict` needs a
    separator detector, and HiFi reads torque and mass on its tool channel.
  - Sources: the seven-segment balance claim was downgraded to ASSUMED. Sartorius YRD03Z is an optional accessory,
    and the Cubis main units are TFT, LCD or graphic displays. The Eppendorf 2024 manual URL and its colour codes
    were added; Tacta and NorTronic facts were marked UNVERIFIED.
  - The value curves were extended to n >= 204 per point with a new `--extend` mode (earlier rows unchanged). The
    repeat rate now has a triplet-cluster CI. Three tests were added (15 in total).
  - Seven review points were rejected in whole or in part, with reasons in the report. For example, `fit` becomes
    the proposed pipette default only until a design declares a separator reader; `strict` stays a design option.
- **Score:** none, by design. `bench/` is not scored, the bench tests are outside the default suite (B-45), and no
  design, model or simulator file reads the result, so `eval/` was not rerun. The fixer's checks: bench tests 45
  passed, `python3 -m pytest -q` 314 passed, calc.sources 0 errors.
- **Network:** www.norbar.com answered 403 to curl, although the BRIEF allows it, so the NorTronic operator's
  handbook (display type, digit height) is unread (B-53).

**Network:** on 2026-12-04 a request to allow 20 retailer and vendor hosts was rejected by the environments service
(not a user decision); nothing changed. The hosts the items still want are merged into one B-53 line; the
verification lanes' longer per-note lists stay in `cycles/c002/side_lanes.json` (`hosts_wanted`).

## Scores

| Tier | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|
| LoFi before (history line, cycle 1) | 65.1 | 93.3 | 50.0% | none | $989 |
| LoFi after | **65.5** | 92.1 | 53.7% (18 / 67 leaves at 1.0) | none | $941 |
| HiFi before | 58.3 | 92.2 | 46.2% | none | $9,917 |
| HiFi after | **59.6** | 89.4 | 50.6% (15 / 79 at 1.0) | none | $9,414 |

Attribution: the integrator overlaid the cycle's changes one at a time on a scratch copy of the cycle-1 tree (300
runs, seed 7 at each step); the last step reproduces `eval/` exactly. Row deltas are unrounded, from the scorer's own
functions: 100 x weight x credit x confidence / total weight (LoFi 94, HiFi 121).

| Step | LoFi score / claimed / evidence | HiFi score / claimed / evidence |
|---|---|---|
| Cycle-1 history line | 65.1 / 93.3 / 50.0 | 58.3 / 92.2 / 46.2 |
| Verification lanes between cycles (B-54, B-55) | 65.1 / 93.3 / 50.0 | 58.2 / 92.2 / 46.8 |
| New data files, guard | no change | no change |
| sim-honesty-2 code | 65.1 / 93.3 / 50.0 | 57.6 / 91.0 / 46.8 |
| bench-to-model (model.yaml) | 65.9 / 93.3 / 50.0 | 58.1 / 91.0 / 46.8 |
| Rev 1.1 design, BOM and data files | **65.5 / 92.1 / 53.7** | **59.6 / 89.4 / 50.6** |

### LoFi: +0.4 score, -1.2 claimed

- **Verification lanes and guard: 0.**
- **sim-honesty-2: 0 on the score** (all credits stay 1.0), but the margins shrank: R-AI-4 0.862 -> 0.822, R-AI-5
  0.746 -> 0.711, R-AI-8 0.773 -> 0.736, asks/h 4.48 -> 3.72.
- **bench-to-model: +0.8** (65.08 -> 65.85), evidence only (R-AI-4 and R-AI-5 +0.21 each, R-AI-6 +0.16, R-AI-8
  +0.11, R-AI-7 +0.08):
  simulated-row confidence rises with the model grade although every changed constant is inert. This is allowed by
  today's unweighted sim_model_grade and is not design progress (B-46).
- **Rev 1.1: -0.4 score (65.85 -> 65.46), -1.2 claimed, evidence +3.7 points.** Honest regressions: R-BUD-1 -1.35
  (BOM grade 0.99 -> 0.82: extract prices re-tagged UNVERIFIED per the cycle-1 ruling, about -1.0, and the Pi order
  source, about -0.3; the cycle-1 estimate was -1.5); R-SAF-4 -0.40 (`safety.retained` ASSUMED until M23); R-SNS-4
  -0.20 score and -1.59 claimed (75 -> 63.8 dBA, derived; the G2's microphone geometry is unpublished). Gains:
  R-WER-1 +0.22 score, +0.43 claimed (144 -> 132 g, still over 130); simulated rows +0.85 (design-input grade 0.485
  -> 0.559; R-AI-5 value 0.711 -> 0.700, R-AI-8 0.736 -> 0.725); R-WER-2 +0.17 (9.03 h), R-AI-2 +0.16, R-AI-1 +0.15
  (sourced latency leaves).
- Still failing: R-SNS-5 (no connected tool), R-SAF-2 (G2 cannot take alcohol, sourced), R-WER-3 (no hot swap),
  R-SNS-4 (credit 0.25), R-DSP-6 1.72 D (credit 0.78), R-DSP-2 23.3 ppd (0.87), R-WER-1 (0.98).

### HiFi: +1.3 score, -2.8 claimed

- **Verification lanes: -0.04** (R-BUD-1 -0.12, grade 0.60 -> 0.58; R-WER-2 +0.08, grade 0.25 -> 0.31).
- **sim-honesty-2: -0.6 score, -1.2 claimed, an honest regression.** R-AI-4 0.894 -> 0.852 (-0.36), R-AI-5 0.802 ->
  0.779 (-0.18), R-AI-8 0.826 -> 0.803 (-0.10). The tool-range rule alone takes AM-1 seat_torque_wrong
  before-commit from 0.987 to 0.632: the wrench never could read the correct 150 lbf·ft.
- **bench-to-model: +0.5** (57.61 -> 58.14), evidence only, inert constants (as LoFi).
- **Rev 1.1: +1.4 score (58.14 -> 59.59), -1.5 claimed, evidence +3.8 points.** Gains: R-BUD-1 +0.62 (grade 0.58
  -> 0.68, $9,917 -> $9,414); R-DSP-5 +0.46 (T 0.61 -> 0.708, a pass, claimed +0.74); R-SNS-3 +0.31 (evidence 0.67
  -> 0.83); R-AI-2 +0.15; simulated rows +0.49 (R-AI-5 0.779 -> 0.781, R-AI-6 0.63 -> 0.60/h). Honest regressions:
  R-SAF-2 -0.41 score and -1.65 claimed (a claimed pass is now a sourced fail: Lensabl excludes alcohol); R-WER-2
  -0.09 / -0.34 claimed (2.49 -> 2.22 h at 38.2 W); R-AI-1 -0.09 / -0.32 claimed (383 -> 479 ms, frame transfer
  100.4 ms UNVERIFIED).
- Still missing targets: R-AI-5 0.781 / 0.85, R-AI-4 0.852 / 0.9, R-AI-8 0.804 / 0.9, R-DSP-7 0.504° / 0.3°,
  R-WER-1 380 / 200 g, R-WER-2 2.22 / 3 h, R-AI-1 479 / 250 ms, R-SNS-4 88 / 90 dBA, R-SAF-2.
- Private scores in the item reports differ from these (LoFi item 65.8; bench-to-model scratch 65.5 / 60.2): each was
  run on a tree without the other items. The figures above are the integrated tree.

Simulated-row evidence is now 0.41 (LoFi) / 0.42 (HiFi) = half design inputs (0.559 / 0.574) + half model grade
(0.267).

## Rule changes

No requirement target, weight or zero changed this cycle.

1. **model.yaml constants** (bench-to-model). sim_model_grade 0.200 -> 0.267. R-AI-4..8 unchanged on both tiers
   (sim outputs byte-identical at +/-50% of each changed constant); score +0.8 LoFi, +0.5 HiFi from evidence weight.
   - `blur_frac_max` 0.30 -> 0.38, ASSUMED -> derived from `bench/results/ocr_degrade.json` (median motion-blur half
     point 0.383; capitals and digits only).
   - `ocr_logistic_width_px` 2.0 -> 0.36, ASSUMED -> derived from `bench/results/ocr_main.json` (stock pipeline,
     part numbers, h 4-16 px: w 0.358 [0.28, 0.42], 50% point 5.30 real px; class substitution stated).
   - `misread_base` 0.002 -> 0.017, stays ASSUMED (bench part-number any-wrong rate 5 / 300 at 20-30 px; per-class
     bracket 0 to 0.80 in the src).
   - Notes only: `barcode_min_ppm` stays 2.75 (bench DataMatrix 1.89 ppm is synthetic; a real-camera chart decides),
     `defocus_px_factor` 0.3; the 1.13x pixel-definition mismatch is recorded (B-58).
2. **Simulator and engine rules** (sim-honesty-2; sources: B-23, IndustReal Eq. 5 https://arxiv.org/pdf/2310.17323v1#page=4,
   STORM-PSR arXiv 2510.12385v1 p.14, `data/hifi-parts.yaml#norbar-nortronic-43536.torque_ftlb_range` [14.75, 147.5]
   UNVERIFIED). Applied identically to both designs; no model.yaml constant changed.
   - An alert matches an error only if alert.t >= the error time; an early alert is a false alarm (reported,
     unscored, as `early_alerts_refused`).
   - A `step_seen` never moves the confirmed position: it opens no gate, shows no pre-cue, starts no timer.
   - A true `step_seen` arrives at step end + delay + path latency; delay = design `ai.channels.step.delay_s`, else
     the `psr_delay_s` of the record `step.recall.src` cites (HiFi 20.4 s), else STORM-PSR 15.5 s marked ASSUMED
     (LoFi).
   - A connected tool is on a step only if the expected value lies in its range, and reads only if the true value
     does; otherwise the camera text path reads it. A tool kind with no range gets no tool credit; an entry range is
     intersected with the record's range.
   - Count and detail readings confirm the engine position (LoFi R-AI-4 +0.022, R-AI-7 +0.2).
   - A negative `delay_s` raises ValueError; wrong_order errors take the earlier start of the swapped pair as their
     time; spurious recognitions use their own random stream and notice draws are made once per check; tool-range
     srcs keep the record's tag (no score effect).
   - Effect on the cycle-2 tree: LoFi 0 / 0 (R-AI-4 0.862 -> 0.822, R-AI-5 0.746 -> 0.711, R-AI-8 0.773 -> 0.736);
     HiFi -0.6 score / -1.2 claimed (R-AI-4 0.894 -> 0.852, R-AI-5 0.802 -> 0.779, R-AI-8 0.826 -> 0.803).
3. **Data conventions** (no grader code change): a design's `safety.z87` must cite a protector-marking record or a
   MEASURED M26 log, never standard text (eye-protection-integration; both designs comply); protector
   `transmittance_min` values are UNVERIFIED; context values in `data/perception-gaps.yaml` are stored in percent,
   per-hour or count units so they cannot back a nearby 0-1 design value.

Integrator rulings (requested by reports or orchestrator notes; no target, weight, zero or constant changed):

- **LoFi order-safety worst case: the narrowed rule is adopted for the order-safety margin only.** The worst case
  that must stay <= $975 counts, per line, the highest US price for the same SKU from the maker, an authorised
  reseller or a first-party US retailer. Marketplace and seller-unknown listings, other SKUs, non-US and bulk offers
  are excluded, and each exclusion must be named in design.md. Reason: the margin protects the hard R-BUD-1 on order
  day, and an order is placed only through a named seller on the order sheet; an unknown seller is not an order
  route. R-BUD-1 itself stays the plain total of the BOM lines ($941.32). B-21 acceptance 1 is met at $970.15; the
  literal reading ($980.89, a Newegg Pi 5 2 GB at $95.99 with no seller shown) is recorded, and B-56 re-prices the
  Pi on a readable page and identifies that seller.
- **bench-to-model's +0.8 / +0.5 stands** under the current unweighted sim_model_grade (no retroactive change), but it
  is evidence on inert constants: B-46 (weight the grade by sensitivity) moves up to second in Ready, behind B-44,
  first among the grader items, red team first.
- **HiFi count.fp 0.137** (orchestrator note 1): resolved by the HiFi fixer; ASSUMED 0.05 stands until FM-16, and
  B-33 adds the resolved-but-wrong count branch so a larger count.fp can never raise count recall.

## Issues left

- **LoFi:** 5 of 15 ASSUMED leaves sourced (sixth leaf, B-57); RAM on the 2 GB Pi holds only with OCR inputs <= 768
  px (M28; the 4 GB fallback's worst case $1,014.90 breaks the cap); R-SAF-4 ASSUMED until M23; R-SNS-4 63.8 dBA vs
  75; design.md says `startOta` installs the first enterprise image (wrong; M27 needs Even's alpha programme);
  M12 still probes toward the eye (move to a headform); no BSL-2 protocol stated while R-SAF-2 fails; the OCR crop
  localisation rule and its latency are not in params; step.fp_per_min still 0.1 against a sourced 1.96.
- **HiFi:** the driver-board quote (ceiling $791.54) is the one blocking price; conflicts-high margin $90.54 and a
  Rice Lake $2,650 risk row would fail R-BUD-1; grade-1.0 share 36%; Norbar BLE profile and Lensabl edging answers
  gate function; S3970HS availability; R-SAF-3 IP54 has evidence 0 (FM-14); R-AI-5 / R-AI-8 not reachable by any
  evidenced package under $10k (rev 2 gets to about 0.84 / 0.86); R-DSP-7, R-WER-1, R-WER-2, R-AI-1 misses; design
  notes still describe the old simulator.
- **Simulator:** trust_sequence and R-AI-7 noise levers (asks/h falls as step noise rises); connected_tools is not in
  SIM_INPUTS (an ASSUMED tool range is weighted like a sourced one); count.fp has no resolved-but-wrong branch;
  average-ppd pixels overstate real pixels 1.13x; OCR is not per class and frames are independent (bench repeat P
  0.84); no blur or defocus on codes; sourced error base rates not wired in; no wrong_order or orientation modes;
  data notes in `perception-channels.yaml` still describe the old step model.
- **Grader:** a params `derived:` src naming an ASSUMED input grades 0.5; prices quoted inside other records'
  price_src strings are not checked (the LoFi stack record is stale); sim_model_grade is unweighted and shared by
  both tiers; no rule yet for scoring a measured row (point estimate or bound, one- or two-sided).
- **Alerts:** at sourced base rates LoFi text alerts are right 25-29% of the time and detail alerts 3%; WL-3 false
  alarms; real-SOP asks/h above R-AI-7 (CDC 13.84 LoFi).
- **Silent confirm (late side lane, c002/silent-confirm-bench issues 1-8):**
  - Neither design declares a label matcher or value parser (B-57, B-44). The simulated wrong_object and wrong_value
    recalls are valid only for `exact` / `norm` / `aware` and a parser that reads the decimal position.
  - model.yaml and perception.py have no `label_matcher`, `lookalike_ocr`, `value_parser` or `digit_collision`
    (B-29).
  - The bench renders the pipette counter horizontally with a dot, not as four stacked digits with a white
    separator, light-on-dark. It has no 100.0 / 010.0 one-pipette case and no inverted OLED, and no separator or
    model-cue (colour-code) detector was benched (B-73).
  - The adapt / fitbin pipelines use the renderer's true cap height. There is no ssocr column, and PP-OCR, the
    designs' reader, was not benched (B-64).
  - All rates are synthetic, and frame independence given the cell is the renderer's, so simulated false alarms must
    not be lowered on it. Real-camera rates on the printed pairs (handwritten S1 / S2 / S3 included) and real
    displays are B-52.
  - NorTronic display facts are UNVERIFIED (www.norbar.com 403, B-53).
- **Pilot:** at today's simulated values LoFi R-AI-8 cannot be shown >= 0.70 by a feasible pilot.
- **Guard:** pattern-based only; not yet run on procedure text at load; a read label like "UNSERVICEABLE" replaces
  the whole wrong_object ALERT; LLM text (B-10, B-11) needs template slots or a semantic layer.
- **Safety before wear:** LoFi modified PPE (every attachment) needs maker approval, an as-worn lab test or the
  camera off the protector; HiFi FM-1 (Rx-lens-carrier method) and FM-21; Z87.1-2025 text unread; no G2 disinfectant
  or lens impact rating from Even.
- **Process:** the planner's acceptance template ("URL src or an UNVERIFIED or CONFLICT tag") should accept ASSUMED
  as a flag (hifi-rev2-research issue 9; B-72).
- **Evidence ceiling on paper:** the host request was rejected; retail prices stay UNVERIFIED until hosts are
  allowed or parts are bought.

## Next focus

1. **HiFi rev 2** (B-44): apply the researched package (voice95 + Picus 2 + no balance + OAK-FFC 4P), about +1.6
   score and +2.9 claimed at $8,624, with the rev 1.1 notes corrected for the new simulator and the FM-1 protocol.
2. **Grader integrity, red team first** (B-46, B-26, B-25): weight the model grade by sensitivity, per tier, with
   connected_tools in SIM_INPUTS and a measured-row rule; derived-from-ASSUMED and nested-price checks. Expected
   honest regressions; they close the loopholes this cycle used or found.
3. **Requirements audit** (B-4): due as the red-team-heavy item of cycle 3. ocr_min_px centre from the bench, R-DSP-5
   source, R-SAF-2 scope, whether R-BUD-1 counts shipping and the phone, R-AI-6 basis.
4. **LoFi rev 1.2** (B-57, B-56): fix the G2 path text, M12 and the attachment route, state the BSL-2 protocol,
   re-cite step.fp_per_min 1.96, add the OCR crop rule and the sixth sourced leaf, re-price the Pi.
5. **Simulator structure** (B-29, B-58, B-33, B-59): per-class OCR and correlated frames, the label matcher and value
   parser with the silent-confirm-bench constants, real pixels, the count branch and the two noise levers, so
   alert-policy work (B-27) runs on a model without known levers.
6. **Measurement plan** (B-7) merged with the pilot protocol, so that ordering the LoFi kit (B-53) turns the live
   ASSUMED constants into MEASURED ones.
