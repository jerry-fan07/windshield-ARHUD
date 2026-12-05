# Cycle 4 item pilot-session-scorer: Pilot labelled-session scorer: reproduces the simulator on simulated exports, implements the protocol's estimators and bounds (B-47)

Fixer report, 2026-12-05. Role: engineer (side item). Backlog: B-47. Targets: R-AI-4..8, PILOT_FORM_GRADE (no score change).

## Summary

The worker built `assistant/pilot/` (score.py, export.py, README, 23 tests). The three red-team lenses confirmed the
acceptance on the frozen cycle-4 runs commit and found no matching or estimator error that touches the simulator
comparison. They found real gaps in what the scorer accepts from a real pilot, and the fixer closed them (scorer version
b47-1.0 -> b47-1.1):

- **A label alone no longer removes a false alarm.** An ALERT adjudicated (b) must be matched by the truth line the
  annotators added; one adjudicated (d) must be the averting alert of an `averted_after_alert` seed, or a compatible
  alert about its step inside step start..`turned_away_t` (protocol 5.4). Before, 5 (b) and 5 (d) labels with no
  evidence took R-AI-6 from 10 events to 0 (integrity probe).
- **No guessed natural errors.** A truth line with no seed record is refused (protocol 5.3 item 6 has the sidecar
  record natural errors). Before, dropping a missed seed's record raised R-AI-4 from 0.5 to 1.0 with only a warning.
- **No guessed "not found".** An ASK matched to an arm-A E seed or natural error must carry `found`.
- **5.4 (d) window.** An averting alert named by `alert_index`/`alert_t` must lie between the step start and
  `turned_away_t`.
- **Tier.** Sessions whose header `design` is not `--tier`, and a `--sim` fill file of the other tier, are refused, so
  a LoFi pilot cannot be credited to the HiFi rows (protocol 7.2).
- **Claims.** A DRYRUN summary sets no `claim_met`. A Clopper-Pearson claim needs an estimated rho-hat (not the
  ASSUMED planning 0.10). R-AI-8 falls back to protocol 7.1's rule (R-AI-5's CP bound) when the participant bootstrap
  cannot run.
- **p-hat_notice is per seed** (protocol 7.3), with the per-ASK rate kept as a secondary field.
- Sources: the NB boundary-mixture law now cites two secondary sources read today (was UNVERIFIED); the ICC and CV-DE
  papers carry DOIs and PMC links; the AprilTag 0-586 range has its source; the alpha comment keeps its ASSUMED tag.
- README: the stale shared-tree rows of the check table are replaced by a sentence, and `export --compare` now scores
  with the protocol's 10,000 bootstrap resamples.

The acceptance still holds after the fixes. On `git archive 1eccb8a` with the item files overlaid (oracle tagging),
the rerun reproduces the worker's table to 6 decimals. On today's shared tree (live tagging) the largest difference in
the four acceptance metrics is 0.0033.

## Files

- `/home/user/windshield-ARHUD/arglasses/assistant/pilot/__init__.py` (SCORER_VERSION b47-1.1)
- `/home/user/windshield-ARHUD/arglasses/assistant/pilot/score.py`
- `/home/user/windshield-ARHUD/arglasses/assistant/pilot/export.py`
- `/home/user/windshield-ARHUD/arglasses/assistant/pilot/README.md`
- `/home/user/windshield-ARHUD/arglasses/assistant/tests/test_pilot_score.py` (23 -> 29 tests)
- `/home/user/windshield-ARHUD/arglasses/cycles/c004/pilot-session-scorer.md` (this report)

The worker's version of the five item files is in the orchestrator's WIP snapshot 48cbf40; the fixer's
changes (and a draft of this report) were swept into the orchestrator's commit b1e176a while the fixer worked, so
`git diff 48cbf40 b1e176a -- arglasses/assistant/pilot arglasses/assistant/tests/test_pilot_score.py` shows the
fixer's changes. No other file was edited, and nothing was written under `eval/` or `measurements/`. The fixer ran
no git write command.

## Claims

Lenses: S = sources, E = engineering, I = integrity. C confirmed, R refuted, U unverifiable.

| # | Claim (worker) | Source | S | E | I | Fix / fixer finding |
|---|---|---|---|---|---|---|
| 1 | Acceptance on `git archive` 1eccb8a + item files, oracle, 100 runs/procedure, seed 7: LoFi 0.812656/0.813, 0.707389/0.707, 0.97125/0.97, 3.499074/3.50; HiFi 0.867714/0.868, 0.830524/0.831, 0.634187/0.63, 3.665991/3.67; all within 0.01 | `python3 -m assistant.pilot.export --tier both --runs 100 --seed 7 --compare` | C | C | C | Fixer rerun with b47-1.1 (default 10,000 resamples) gives the same values to 6 decimals; largest difference 0.0042 (HiFi FA/h). README now names the commit (HEAD has since moved to d810b6b). |
| 2 | Shared tree (P4b switch, live): LoFi 0.680674/0.681 ... HiFi 0.954517/0.95 ...; largest difference 0.0045 | same command, shared tree | U | U | U | Values were a mid-cycle state. Fixer run today: LoFi 0.721408/0.721, 0.587582/0.588, 1.247831/1.25, 3.727414/3.73; HiFi 0.784971/0.785, 0.723831/0.724, 0.977166/0.98, 4.416662/4.42; largest acceptance-metric difference 0.0033. README rows replaced by one sentence (agreement within 0.0045 at every check; values move with the tree). |
| 3 | Scorer agrees with the export's unrounded `export_reference` to 5e-7 | compare() output | C | C | C | Fixer: max 4.8e-7 (LoFi oracle), 3.1e-7 (HiFi oracle), 3.7e-7 / 4.7e-7 (live). README now says 5e-7. |
| 4 | Protected and clean-step FA/h reproduce the simulator: LoFi oracle 0.728606/0.729, 1.164568/1.16; HiFi live 0.753234/0.753, 1.019713/1.02 | accept_head.txt, accept_tree.txt | C (oracle) / U (live) | C | C / U | Oracle half reproduces. HiFi live today: 0.736949/0.737, 1.031017/1.03. |
| 5 | cp_lower(96,117)=0.7519 >= 0.75 > cp_lower(95,117)=0.7425 | protocol 6.2/7.1; `data/pilot-protocol.yaml#pilot-n-recall-lofi` | C | C | C | none |
| 6 | garwood_upper(14, 11 h)=1.9897 <= 2 < garwood_upper(15, 11 h)=2.0997; garwood_upper(0,1)=2.99573 | protocol 6.4, 6.1; scipy.stats.chi2 | C | C | C | E: the loop compared scipy with itself. Test now also checks printed chi-square table values 43.773/22 and 46.194/22 and 2.995732. |
| 7 | Kish DE_w = 1 for balanced counts | protocol 6.1 / line 457 | C (wording loose) | C | C | "Balanced" means k x sev per mode. Test docstring says so and asserts equal counts give DE_w > 1 (1.037 for the 48 modes). |
| 8 | A simulated-export summary starts with DRYRUN and `calc.sources.measurement(scope='model')` grades it 0 | `calc/sources.py` DRYRUN regex line 129 | C | C | C | Also: a DRYRUN summary now sets `claim_met` null in every row (I). |
| 9 | One-sided alpha 0.05 | `data/pilot-protocol.yaml#pilot-n-recall-lofi.alpha_one_sided` | C | C | C | I: record is ASSUMED; the score.py comment now says "ASSUMED there". |
| 10 | Planning rho 0.10 is used only for the phase-0 design-effect comparison | `data/pilot-protocol.yaml#pilot-design-effect-plan.rho_plan` | R | R | R | Corrected: RHO_PLAN (0.10, ASSUMED) is only the DE fallback when rho-hat cannot be estimated (fewer than 2 participants); `--phase0` never uses it. Now a row on that fallback makes no claim. The Phase-0 block now reports the 7.4 item 1 threshold `rho_max_for_plan` 0.13 (`data/pilot-protocol.yaml#pilot-design-effect-plan.rho_max_for_plan`) and `rho_above_plan_max`. |
| 11 | LoFi oracle pooled found rate of matched ASKs 352/431 = 0.817 vs p_notice 0.8 | scorer run; `assistant/sim/model.yaml` p_notice | C | C (but 7.3 is per seed) | C | p-hat_notice now per seed (protocol 7.3): LoFi 340/412 = 0.825, per ASK 352/431 = 0.817; HiFi 360/440 = 0.818, per ASK 365/447 = 0.817. |
| 12 | LoFi oracle: n 1383 over 100 participants, DE_w 1.105, rho -0.018, FA kappa 2.50; claim bound = session bootstrap 1.0908 > Garwood 1.0683 | summary.json | R (bootstrap value) | R (bootstrap value) | C | Fixer: n 1383, 100 participants, rho -0.01836, DE_w 1.105256, kappa 2.495957, LR 123.13, Garwood 1.06834, session bootstrap 1.091159 (10,000 resamples, seed 47). 1.0908 is not reproducible; it appears in no file. |
| 13 | NB LR test at a 50:50 chi-square boundary mixture, critical value 2.706 (Self & Liang 1987; UNVERIFIED) | secondary extract | C | C | C | Now cited: Chernoff 1954 / Self & Liang 1987 (doi 10.1080/01621459.1987.10478472, JASA text not read) as stated in PMC5045322 (Zhu et al., Stat Methods Med Res 26:1774-1786, text after eq 15, read by the fixer via the PMC OAI API) and arXiv:2509.00223 p.2 (read by the fixer). |
| 14 | ICC = one-way ANOVA with unequal-size n0 (Wu, Crespi & Wong 2012 eq 1); CV-adjusted DE (Rutterford et al. 2015 eq 17) as sensitivity, "as cited in protocol 6.5" | PMC3426610, PMC4521133 | C (content) / R (attribution) | C | C | Protocol 6.5 cites only Killip et al. 2004; the two papers are the scorer's own sources. README point 10 now gives DOIs (Crossref-checked) and PMC links. |
| 15 | STEP_TAG is "live" on the shared tree; run_once/simulate take step_tag; export passes it explicitly | `assistant/sim/run.py` lines 118-128, 415 | C | C | C | none |
| 16 | calc.sources: 0 source errors, 1 warning (model.yaml inject_p) | `python3 -m calc.sources` | C | C | C | Fixer rerun: same. |
| 17 | Full suite: 1156 passed, 1 skipped, 1 failed (build/lofi test, not owned) | pytest log | C | U | U | Superseded: the fixer's full run passes, 1310 passed, 1 skipped (see Checks). |

## Rule changes

none

## Fixes made

score.py
1. `validate()`: a truth line with no `seeds[]` record is refused (5.3 item 6); the auto-natural loop in `_session` is
   gone (I major).
2. `validate()`: an ALERT with `fa_class` (b) must be matched by some truth line; one with (d) must be the averting
   alert of an `averted_after_alert` seed, or a compatible ALERT/ASK about that seed's step inside step
   start..`turned_away_t` when `turned_away_t` is given (5.4). `_session` no longer adds (b) labels to the matched
   set, and adds (d) labels only after that check. R-AI-6 reports `adjudicated_matched` (E, I major).
3. `validate()`: the averting alert named by `alert_index`/`alert_t` must lie between the step start and
   `turned_away_t` (5.4 (d)); a non-numeric `turned_away_t` is refused (I).
4. `validate()`: every ASK matched to an arm-A E seed or natural error, before any `self_corrected_t`, needs `found`
   true or false (E).
5. `score()`: refuses sessions whose header `design` is not `--tier`, and a `--sim` file whose `tier` differs (E major).
6. p-hat_notice is per seed (7.3): an arm-A E seed with matched ASKs is one trial, found if any of its ASKs before
   `self_corrected_t` was found; `per_ask` is reported beside it (E).
7. `_prop_row`: `rho_estimated` (rho-hat estimated, or one seed per participant so DE_cluster is 1); `claim_met` needs
   it, and `claim_note_rho` says why not (I).
8. R-AI-8: when the participant bootstrap cannot run, the bound is R-AI-5's CP bound (protocol 7.1 fallback); the CP
   bound on protected values is kept as `cp_bound_on_protected` (E).
9. A DRYRUN summary sets `claim_met` null with `claim_note_dryrun` in every row (I).
10. Phase-0 `nuisance` reports `rho_max_for_plan` 0.13 with its data-record source, `rho_above_plan_max` and the 7.4
    item 1 rule (S optional).
11. Leak checks: an obs data string value that is exactly a listed tag id is a hit (I); a listed numeric id as a bare
    number in an alert message goes to `leak_check.unmarked_tag_mentions`, reported only (E).
12. Comments and docstrings: ALPHA keeps "ASSUMED there" (I); NB mixture cited to two secondary sources (S, I);
    AprilTag 587 codes cited to tag36h11.c line 625 (S); module docstring states the adjudication evidence rule.

export.py
13. `compare()` and `--boot` default to `BOOT_RESAMPLES` (10,000, protocol 7.1) instead of 1,000 (S).

__init__.py
14. SCORER_VERSION b47-1.0 -> b47-1.1 (matching inputs, p_notice and claim rules changed).

README.md
15. Check table: rows relabelled `git archive 1eccb8a`; the two stale shared-tree rows replaced by a sentence; "credit
    equals estimate" corrected for R-AI-6/7 (differs by under 2e-4: max 1.99e-4, LoFi live R-AI-7); p_notice numbers
    per seed; the export's participant-id reuse noted as an artefact (S, E, I).
16. Validation, sidecar table, false-alarm rule, 5.4 (d) window, p-hat_notice, bounds (rho fallback makes no claim;
    R-AI-8 fallback), claims, tag-id rules with source, output fields, header `design`, `--boot` on the export command.
17. Underspecified points: 2 (p_notice per seed), 8 (fallback now applied), 10 (DOIs and PMC links; protocol 6.5 cites
    neither paper), 11 (mixture sources), 13 (protocol 2.3 and section 4 do name where to search; only the matching
    rule is open; the tag-marker rule narrows section 4).

test_pilot_score.py (23 -> 29 tests)
18. New: `test_tier_mismatch_is_refused`, `test_matched_ask_without_found_is_refused`,
    `test_truth_line_without_seed_record_is_refused`, `test_averting_alert_outside_its_window_is_refused`,
    `test_fa_labels_without_their_match_are_refused` (also checks a second in-window (d) ALERT is matched),
    `test_r_ai_8_fallback_and_claims_need_an_estimated_rho`.
19. Changed: adjudication test adds the (b) alert's truth line and natural seed and asserts `adjudicated_matched`;
    p_notice per seed vs per ASK; Garwood against printed table values; Kish docstring and the equal-counts assert;
    DRYRUN test asserts `claim_met` null; leak test covers `{"code": "17"}` and an unmarked alert mention.

## Rejected review points

- **I: (d) accepted only for the single averting alert.** Protocol 5.4 (d) defines class (d) as any compatible ALERT
  or ASK about the seed's step between step start and the moment the wearer turned away, "never a false alarm". The
  narrower rule would turn a second in-window ALERT into a false alarm. The fixer accepts a (d) label for the averting
  alert, or for a compatible alert inside step start..`turned_away_t` when `turned_away_t` is recorded (E's form,
  tightened to need the recorded upper bound).
- **I: delete the (b)/(d) block in `_session` entirely.** For (d) labels on in-window alerts other than the averting
  one, the block is still needed after validation (see above). The (b) part is deleted.
- **I: `claim_met` requires `rho is not None`, unconditionally.** With exactly one seed per participant rho-hat is
  undefined but DE_cluster = 1 + (1 - 1) rho = 1 for any rho, so no ASSUMED value enters the bound. The fixer exempts
  that case (`rho_estimated` true when the mean cluster size is 1).
- **E: require `found` also for ASKs on seeds with no seed record and on arm-B seeds.** Seeds without a record are now
  refused outright. Arm-B alerts are shadow-logged and never shown, so no wearer can have "found" anything after them;
  the requirement is limited to arm A.
- **S: rename the Kish test.** The acceptance item uses the words "balanced counts"; the name is kept and the
  docstring and an extra assert define "balanced" as k x sev.
- **S: `[--boot 1000]` in the README as the alternative fix.** The fixer took the other option S offered: the default
  is now the protocol's 10,000.
- **S: JSONL files of the export do not begin with a DRYRUN line.** Correct, but not fixable inside the item's files:
  `read_session` (assistant/perception/jsonl.py, not owned) parses every line as JSON. Logged under Issues left.

## Checks

- `cd /home/user/windshield-ARHUD/arglasses && python3 -m pytest -q assistant/tests/test_pilot_score.py`: 29 passed
  (57 s), shared tree.
- Same with scipy hidden (a `scipy` package that raises ModuleNotFoundError first on PYTHONPATH): 20 passed, 9 skipped
  cleanly.
- `python3 -m assistant.pilot.export --tier both --runs 100 --seed 7 --out DIR --compare` on `git archive 1eccb8a` +
  the item files (oracle, b47-1.1, 10,000 resamples), exit 0, 800 sessions per tier, pre-cue rule reproduced:

  | Tier | Recall | Before commit | FA/h | ASKs/h | Protected | Clean-step FA/h |
  |---|---|---|---|---|---|---|
  | LoFi | 0.812656 / 0.813 | 0.707389 / 0.707 | 0.97125 / 0.97 | 3.499074 / 3.5 | 0.728606 / 0.729 | 1.164568 / 1.16 |
  | HiFi | 0.867714 / 0.868 | 0.830524 / 0.831 | 0.634187 / 0.63 | 3.665991 / 3.67 | 0.85093 / 0.851 | 0.69481 / 0.69 |

  Largest acceptance-metric difference 0.0042; max |estimate - export_reference| 4.8e-7. LoFi summary: p_notice
  340/412 per seed, R-AI-8 bootstrap lower 0.712144, R-AI-6 claim bound 1.091159 (overdispersed, kappa 2.495957),
  `claim_met` null in every row, `leak_check.ok` true.
- Same command on the shared tree (live tagging), exit 0:

  | Tier | Recall | Before commit | FA/h | ASKs/h | Protected | Clean-step FA/h |
  |---|---|---|---|---|---|---|
  | LoFi | 0.721408 / 0.721 | 0.587582 / 0.588 | 1.247831 / 1.25 | 3.727414 / 3.73 | 0.609184 / 0.609 | 1.464548 / 1.46 |
  | HiFi | 0.784971 / 0.785 | 0.723831 / 0.724 | 0.977166 / 0.98 | 4.416662 / 4.42 | 0.736949 / 0.737 | 1.031017 / 1.03 |

  Largest acceptance-metric difference 0.0033; coverage complete; credit - estimate for R-AI-6/7 at most 1.99e-4.
  Logs: `/tmp/claude-0/s/889169790501/scratchpad/fix/accept_head.txt`, `/tmp/claude-0/s/889169790501/scratchpad/fix/accept_tree.txt`.
- `python3 -m calc.sources`: 0 source errors; 1 warning (assistant/sim/model.yaml inject_p, not owned); 749 records.
- YAML: none written.
- Private `ARGLASSES_OUT` sim/score check: not applicable (no design, sim model or eval input changed; the item moves
  no score). The `--compare` runs above call `simulate(write=False)` privately; nothing touched `eval/`.
- Full suite `python3 -m pytest -q` (shared tree, 07:27-07:46 UTC): **1310 passed, 1 skipped, exit 0** in 1111 s.
  The worker's build/lofi failure is gone (fixed by its owner). Log: `/tmp/claude-0/s/889169790501/scratchpad/fix/pytest_full.txt`.

## Issues left

1. **DRYRUN first line for exported JSONL** (owner of `assistant/perception/jsonl.py`, or the integrator for
   CYCLE.md). CYCLE.md wants every dry-run file to begin with the line DRYRUN; `read_session` cannot skip one, so the
   export marks the JSONL header (`DRYRUN: true`, `source: "simulator"`) instead. Acceptance: either `read_session`
   skips a leading `DRYRUN` line, `export.py` writes it and a round-trip test passes; or CYCLE.md states that a JSONL
   header with `DRYRUN: true` satisfies the rule.
2. **p_notice estimand mismatch** (analyst, `assistant/sim/run.py` / model.yaml). The simulator draws one notice per
   check (a seed asked about on two checks gets two chances); protocol 7.3 estimates p_notice per seed. On the LoFi
   oracle export the per-seed rate is 0.825 when the model's per-check value is 0.8, so writing a measured per-seed
   value into model.yaml would overstate multi-ASK seeds. Acceptance: the analyst picks one unit, the simulator and
   7.3 use it, and the export's recovered p_notice equals model.yaml p_notice within its Wilson interval.
3. **Clean-step FA coverage fill** (owner of `assistant/sim/run.py`): add a per-procedure clean-step FA rate to
   `eval/sim_<tier>.json`. Acceptance: `_coverage_rate` in score.py fills the clean-step basis and a test covers it.
4. **Protocol 5.5 sidecar fields** (protocol owner): add participant, arm, work_s, step boundaries, turned_away_t,
   alert_index, per-ASK `found`, `corrected_t`, the alert-index key for `fa.csv`, the header `design`, and the 5.4
   evidence rule for (b)/(d) labels; or add a CSV-to-JSON converter. Acceptance: the protocol table and
   `assistant/pilot/README.md` list the same fields.
5. **Protocol rulings the scorer reports both ways** (protocol owner): self-correction primary (5.3 item 5, 7.5 item 8)
   vs sensitivity only (7.1 last paragraph); 5.4 (d) "none counted" (dropped vs missed); credit for an ASK-only match
   in arm-B shadow mode. Acceptance: one rule each in the protocol, and score.py `VARIANTS` and README points 5-6 match.

## Follow-ups

- **B-75 / B-46:** a pilot content check in `calc.sources.measurement(scope='model')` requiring the summary.json fields
  the README lists (scorer_version, estimates, bounds, n, n_eff, DE, coverage, sensitivities, leak_check.ok,
  rho_estimated). Acceptance: a non-DRYRUN summary missing any of them grades below PILOT_FORM_GRADE; the DRYRUN test
  in test_pilot_score.py still grades 0.
- **B-46 analyst rule** for crediting a measured R-AI-4..8 row from summary.json. Acceptance: `eval/score.py` reads a
  pilot summary only when it is not DRYRUN, `calc.sources.measurement()` grades it above 0, `coverage.complete` and
  `leak_check.ok` are true and the summary's `tier` is the row's tier, with a unit test for each refusal.
- **Preregistration (protocol 7.5 items 1 and 7):** record SCORER_VERSION b47-1.1 with its commit hash and
  BOOT_SEED 47.
- Rerun `export --compare` on the committed end-of-cycle-4 tree and record the live-tagging values with the commit hash
  if the integrator wants them in the README.

## Open questions

- Protocol 5.5 defines CSV files; the item spec and the scorer use JSON. Amend 5.5, or write a converter?
- p_notice: per seed (7.3) or per check (the simulator)? See Issues left 2.
- Self-correction: primary (5.3, 7.5) or sensitivity only (7.1)?
- 5.4 (d) "none counted": drop the seed, or count it missed?
- Clopper-Pearson x = n x R-hat (severity-weighted) on effective counts: confirm this reading of 7.1.
- The protocol states no level for the NB overdispersion test; the scorer uses 0.05 one-sided at the boundary mixture.
- The protocol defines neither the leak-check matching rule nor the VLM request-log format (README point 13).
- Arm-B shadow ASKs: no wearer saw them, so `found` does not exist; the scorer counts an ASK-only match there as not
  caught. Is that the intended shadow recall?
