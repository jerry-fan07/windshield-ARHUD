# Pilot labelled-session scorer (B-47)

`score.py` turns recorded pilot sessions into R-AI-4..8 estimates, bounds and coverage. It follows
`research/pilot-protocol.md` 5.2-5.5, 6.1 and 7.1-7.2.

`export.py` writes simulated sessions from the simulator's own path. Every file it writes is marked DRYRUN. Scoring
them reproduces `assistant.sim.run`, which is how the scorer is checked.

It moves no score on its own. A measured row needs the analyst's rule (protocol 7.2, B-46) and a logged rule change
(CYCLE.md rule 3).

## Commands

```
python3 -m assistant.pilot.score  --sessions DIR --tier lofi --out FILE [--sim eval/sim_lofi.json] [--phase0]
                                  [--p-notice X] [--p-prev X] [--cue-lead-frac X] [--cue-lower-bound on|off]
                                  [--boot 10000] [--boot-seed 47]
python3 -m assistant.pilot.export --tier lofi|hifi|both --runs 100 --seed 7 --out DIR [--step-tag oracle|live] [--compare]
                                  [--boot 10000]
```

**Writes.**
- The scorer writes only `--out`.
- A summary built from simulated sessions begins with the line `DRYRUN`. It is refused under `measurements/`.
- Simulated and real sessions in one directory are refused.
- Sessions whose header `design` is not `--tier` are refused, and so is a `--sim` file of the other tier: a LoFi
  pilot never credits the HiFi rows (protocol 7.2, camera-dependent quantities).
- `export` writes only into `--out`, which must be new or empty. It refuses any path under `measurements/`.
- `--compare` also:
  - runs `simulate()` on the same runs, with `write=False`;
  - writes its output as `DIR/sim_reference.json`, marked DRYRUN;
  - scores the export with that file as the coverage fill, with the protocol's 10,000 bootstrap resamples (7.1) unless
    `--boot` says otherwise;
  - writes `DIR/summary.json`;
  - prints the differences;
  - exits 1 if recall, before-commit, FA/h or ASKs/h differ by more than 0.01.

**Step tagging.**
- `export` passes the simulator's scored tagging to `run_once` explicitly: `run.STEP_TAG`, or oracle before the P4b
  switch.
- It also passes `seed`, `run` and `bg_per_min` exactly as `simulate()` does, whenever `run_once` takes them.
- `--step-tag` overrides the tagging. `--compare` hands the same tagging to `simulate()`.

## Inputs

### Session JSONL: `DIR/<session>.jsonl`

The format is exactly what `assistant/perception/jsonl.py` `write_session` writes and `read_session` reads: a header,
then obs, alert and truth lines.

- **The header** must carry `procedure` and `design` (`lofi` or `hifi`, as `write_session`, the LoFi runtime and
  the export write it); `design` must equal `--tier`.
- **Truth lines** carry exactly `error`, `error_type`, `step`, `t` and `deadline` (protocol 5.2).
- **Alerts are keyed by their 0-based order** among the alert lines. `read_session` keeps that order.
- **A simulated session** has the header keys `source: "simulator"` and `DRYRUN: true`.
  - The JSONL cannot begin with a DRYRUN line: `read_session` parses every line as JSON.
  - The marking therefore lives in the header. The sidecar and every other exported file begin with the line itself.

### Sidecar: `DIR/<session>.sidecar.json`

The sidecar is a JSON object. A first line `DRYRUN` marks a simulated export.

**Session-level fields**

| Field | Meaning | Protocol |
|---|---|---|
| `participant` | cluster id for the ANOVA, the design effect and the bootstrap | 7.1 |
| `arm` | `A` (assistant on), `B` (paper, shadow mode) or `WOZ` (the Wizard-of-Oz block) | 2.2, 5.4 |
| `work_s` | annotated work time in seconds (T). Required in arm A | 7.1 R-AI-6 |
| `work_s_sim` | optional: work time with the shortened steps at simulator durations | 7.1 R-AI-6 |
| `steps` | `{step id: [start, end]}`, the annotated step boundaries | 5.3 item 1 |
| `sync_offset_s` | the largest clock offset, from `<session>.sync.json`. Over 0.5 s excludes the session | 5.1 |
| `truth_capture_ok` | `false` excludes the session | 7.4 item 3 |
| `staff_dry_run` | `true` excludes the session | 7.4 item 1 |
| `tag_ids` | the AprilTag ids staged in this session | 4 |
| `woz_clean_asks` | `[{t, step, corrected}]`: Wizard-of-Oz ASKs on clean steps | 5.4 |

**`seeds`: one record per seed, plus any natural error**

| Field | Meaning | Protocol |
|---|---|---|
| `seed_id` | the seed's id; defaults to `error` | 5.5 |
| `error` | the `errors[].id`; joins the record to its truth line | 5.5 |
| `delivery` | `E`, `S` or `natural` | 2.3, 5.5 |
| `staged_ok` | `false` excludes the seed | 7.5 item 8 |
| `converted` | E seeds, as annotated. S seeds count as converted unless this is `false` | 5.3 item 4 |
| `top_up` | `true` keeps the seed out of the A/B | 2.3 |
| `averted_after_alert` | the 5.4 (d) seed | 5.4 (d) |
| `alert_index` / `alert_t` / `turned_away_t` | which alert averted it. Without an index or a time, the scorer takes the earliest compatible ALERT or ASK about the seed's step between the step start and `turned_away_t` | 5.4 (d) |
| `reach_t` | a reach or touch before the alert | 5.4 (d) |
| `onset_action_t` | the erroneous action's time, used in a sensitivity analysis | 5.3 item 2 |
| `self_corrected_t` | an unprompted correction | 5.3 item 5 |
| `card_exposed` | `true` excludes an S seed | 2.3 |
| `card_text` | the S card's text, used by the leak check | 2.3 |
| `woz_ask_t`, `noticed` | the Wizard-of-Oz trial behind p̂_notice | 5.4, 7.3 |
| `annotations` | `{annotator id: {t, deadline, converted}}`, used for agreement | 5.3 item 7 |
| `notes` | free text | 5.5 |

**`alerts`: per-alert annotations, `{alert index: {...}}`**

| Field | Meaning | Protocol |
|---|---|---|
| `found` | E seeds and natural errors: the wearer found the error after this ASK. Required (`true` or `false`) for every ASK matched to an arm-A E seed or natural error before any `self_corrected_t` | 5.4, 7.1 |
| `dismissed` | the wearer dismissed the alert | 5.4 |
| `corrected_t` | the wearer corrected the error after this ALERT; gives the heed rate. A session counts toward the heed rate only if its sidecar sets `corrections_annotated` or has any `corrected_t` | 5.4, B-28 |
| `fa_class` | the false-alarm adjudication: `a`, `b`, `c` or `d`. A `b` ALERT must be matched by an added truth line; a `d` ALERT must be the averting alert of an `averted_after_alert` seed, or a compatible alert about its step inside step start..`turned_away_t` | 5.4 |

**Mapping to the protocol's CSV files (5.5).**
- `seeds.csv` maps column for column onto `seeds` (annotator ids go under `annotations`).
- `fa.csv` maps onto `alerts[i].fa_class`. The alert index is the key that 5.5 does not define.
- Converting CSV into sidecar JSON is a one-to-one step left to the pilot's tooling.

**Validation.**
- The scorer refuses inconsistent files rather than guessing. It names every problem. Examples:
  - a converted seed with no truth line;
  - a truth line with no seed record. Protocol 5.3 item 6 has the sidecar record a natural error as delivery
    `natural`, so a bare truth line is never taken for one;
  - a truth line whose `error_type` or `step` disagrees with the procedure;
  - two truth lines for one mode;
  - an `averted_after_alert` seed with no compatible alert, or whose averting alert lies outside step
    start..`turned_away_t` (5.4 (d));
  - an ASK matched to an arm-A E seed or natural error without `found`;
  - an ALERT labelled (b) that no truth line matches, or labelled (d) with no averted seed that holds it (5.4);
  - an unknown arm.

### `DIR/study.json` (optional)

This file holds study-level values: `p_notice`, `p_prev` and `cue_lead_frac` (each `{v, src}`) and `cue_lower_bound`.

The precedence for each value, highest first:
1. a scorer option;
2. the pilot's own estimate (p_notice from Wizard-of-Oz and system-ASK trials; p_prev from the cued A/B);
3. `study.json`;
4. `assistant/sim/model.yaml`.

The summary records which source was used.

### `DIR/<session>.vlm.jsonl` or `.vlm.txt` (optional)

The VLM request log for the session. It is searched for card text.

## What the scorer computes

**Matching** is `assistant/sim/run.py` `score_run`, with `COMPAT` imported from it.
- **Compatible alert:**
  - level ALERT or ASK, or a CUE only when both the error and the CUE are of type timing;
  - a type in `COMPAT[error_type]`;
  - about the same step;
  - `alert.t >= t`. An earlier alert never matches.
- **The catch:** the earliest heeded match. It is before commit if `alert.t <= deadline`.
- **Who heeds what:**
  - ALERTs and timing CUEs are always heeded.
  - An ASK on an E seed or a natural error is heeded if the sidecar marks it `found`.
  - An ASK-only match on an S seed is credited p̂_notice (7.1).
- **Unheeded ASKs:** still matched, so neither a catch nor a false alarm.
- **False alarms:** an unmatched ALERT. Adjudication removes one only with its evidence (5.4): a (b) ALERT is matched
  through the truth line the annotators added, and a (d) ALERT through its averted seed. The label alone removes
  nothing, and validation refuses a (b) or (d) label without that evidence. R-AI-6 reports the (b) and (d) labels on
  matched ALERTs as `adjudicated_matched`. Class (c) counts and is reported separately. Unadjudicated ALERTs count, and
  are reported as such.

**Self-correction** (5.3 item 5). Rows R-AI-4, R-AI-5 and R-AI-8.
- **Primary:** only outputs strictly before `self_corrected_t` count.
- **Sensitivity `selfcorr_censored`:** the seed is dropped.
- **Sensitivity `selfcorr_caught`:** the seed counts as caught, and as caught before commit if `self_corrected_t <=
  deadline`.

**Averted after alert** (5.4 (d)).
- **Primary:**
  - If `reach_t` precedes the alert, the seed counts as caught before commit.
  - Otherwise it leaves R-AI-4 and R-AI-5.
  - R-AI-8 always counts it as protected.
- **Sensitivity `averted_all_caught`:** every such seed is caught before commit.
- **Sensitivity `averted_none_counted`:** every such seed is dropped, from R-AI-8 too.
- **Sensitivity `averted_none_as_missed`:** every such seed counts as missed. This is the other reading of "none
  counted".
- **The averting alert** is matched, never a false alarm. It must lie between the step start and `turned_away_t`
  (5.4 (d)), also when `alert_index` or `alert_t` names it. When `turned_away_t` is given, a further compatible ALERT
  about the step inside that window may be labelled (d) and is then matched too.
- **In the A/B,** the seed counts as converted.

**Onset sensitivity:** the matching is repeated with `t = onset_action_t` where it is given.

**Estimators** (7.1). All rows use arm-A sessions that are not excluded.
- **R-AI-4 and R-AI-5:** R̂ = Σ sev_m · mean(c_i in m) / Σ sev_m over the seeded modes (run.py's estimator), on
  converted E and S seeds.
  - c_i = 1 for an ALERT, a timing CUE or a found ASK.
  - c_i = p̂_notice for an S seed whose only match is an ASK.
  - c_i = 0 otherwise.
- **p̂_notice** (7.3): the share of blind converted seeds found after an ASK, one trial per seed: the Wizard-of-Oz
  seeds (`noticed`) plus the arm-A E seeds with a matched system ASK (found if any of its ASKs before
  `self_corrected_t` was found). The per-ASK count is reported as `per_ask`.
- **R-AI-8:** protected_i = p̂_prev·u_i + (1 − p̂_prev·u_i)·before_i.
  - u_i = 1 for a preventable type with an info CUE about the step at or before step start + cue_lead_frac × max(duration,
    0.5).
  - With `cue_lower_bound` (the default), the CUE must also be at or after the step start. This is the cycle-4
    score_run rule.
  - p̂_prev = 1 − conv_A,cued / conv_B,cued (6.6), applied clamped to [0, 1].
- **R-AI-6:** K/T over arm-A hours. Also reported:
  - per procedure;
  - at simulator durations, when `work_s_sim` is given;
  - on clean steps, with run.py's estimator (the per-step ratio of means), plus a pooled K/T. A clean step has no seed
    and no truth line.
- **R-AI-7:** system ASKs per arm-A hour, with ASK precision = matched / all (run.py `precision_sim`).
- **Secondary** (not in the rows):
  - natural errors;
  - arm-B shadow recall;
  - the human-response block: dismissed true alerts, the ALERT and glance-ALERT heed rates (B-28), and the
    Wizard-of-Oz clean-step correction rate.

**Bounds** (6.1, 7.1). They need scipy; without it they are `null`.
- **R-AI-4 and R-AI-5:**
  - one-sided 95% Clopper-Pearson lower bound on x/DE and n/DE, with real-valued Beta arguments and x = n · R̂;
  - DE = DE_cluster × DE_w;
  - DE_cluster = 1 + (m̄ − 1)·ρ̂, with ρ̂ from a one-way ANOVA over participants (unequal-size n0), truncated at 0 in
    DE;
  - ρ̂ falls back to the planning value 0.10 (ASSUMED) with fewer than 2 participants, and then no claim is made
    (`rho_estimated` false). One seed per participant needs no ρ̂: DE_cluster is 1;
  - DE_w is Kish's n Σw² / (Σw)², with w = sev_m / n_m;
  - also reported: a participant-cluster percentile bootstrap (10,000 resamples, seed 47) with p̂_notice resampled, and
    the CV-adjusted DE_cluster as a sensitivity.
- **R-AI-8:** the participant-cluster bootstrap one-sided lower bound, with p̂_prev and p̂_notice resampled. When the
  bootstrap cannot run (fewer than 2 participants, or `--boot 0`), the bound is protocol 7.1's conservative fallback,
  R-AI-5's Clopper-Pearson bound against R-AI-8's target; the CP bound on the protected values is kept as
  `cp_bound_on_protected`.
- **R-AI-6 and R-AI-7:**
  - one-sided 95% Garwood upper bound χ²(0.95; 2(k+1)) / (2T);
  - a negative-binomial (NB2) likelihood-ratio check with a log-hours offset, at the 50:50 mixture of a point mass at 0
    and χ²(1) (critical value 2.706; sources in point 11 below);
  - if the counts are overdispersed, the claim uses max(Garwood, the session-cluster bootstrap upper bound).
- **Description:** two-sided Wilson (per mode, per type) and Garwood (per procedure) intervals.

**Coverage** (7.2): a row is never credited on a subset.
- **R-AI-4, 5 and 8:** `credit` = Σ over the 48 modes of sev × (the measured rate if the mode was seeded, else the
  per-mode rate in the simulator file) / 123.
- **R-AI-6 and 7:** `credit` = Σ over procedures of the simulator's hours share × (the measured rate if the procedure
  ran, else the simulated rate).
- **No fill source:** a mode or procedure in neither the data nor the simulator file leaves `credit` null.
- `measured_share` is the measured severity share or hours share, for the 7.2 grade
  (1.0 × measured_share + the simulated grade × the rest).
- **Claims:** `claim_met` requires the bound to meet the requirement target, coverage to be complete and, for the
  Clopper-Pearson rows, an estimated ρ̂. A DRYRUN summary never makes a claim: `claim_met` is `null` in every row.

**Leak checks** (2.3, 4; item spec 6).
- **Where the scorer searches:**
  - alert messages, including `evidence.guard.original`, which keeps a message the guard replaced;
  - every string in the alert evidence;
  - observation data;
  - the VLM log.
- **Card text:** matched after folding case, NFKC width, µ/μ to u and whitespace.
- **Tag ids:**
  - A numeric tag id (36h11: 0-586; 587 codes,
    https://raw.githubusercontent.com/AprilRobotics/apriltag/master/tag36h11.c line 625, `tf->ncodes = 587;`, read
    2026-12-05) matches next to a tag marker (`tag`, `36h11`, `apriltag`), as the value of an obs data key containing
    `tag`, or as an obs data string that is exactly the id (a decode such as `{"code": "17"}`). A volume of 17.0 is
    therefore not tag 17.
  - A text id matches as a whole token.
  - A listed numeric id as a bare number in an alert message (item spec 6's literal check, e.g. "wrong jar 17") is
    listed under `leak_check.unmarked_tag_mentions` for review. It excludes nothing and leaves `ok` unchanged, since
    alert messages carry volumes, counts and wells.
- **What a hit does:**
  - A card hit excludes that S seed and lists it under `present_again`.
  - A tag hit excludes the seeds on that step.
  - Either kind sets `leak_check.ok` false.

## Output: summary.json

| Key | Content |
|---|---|
| `scorer`, `scorer_version`, `protocol`, `tier`, `dryrun`, `scored_on` | provenance |
| `inputs` | the sessions per arm, the excluded sessions with the reason for each, the simulator fill file, study.json |
| `constants` | p_notice, p_prev (with the A/B counts, the marginal ratio and the log-RR CI), cue_lead_frac, cue_lower_bound, alpha, bootstrap. Each value names its source |
| `rows.R-AI-4/5/8` | the fields listed below |
| `rows.R-AI-6/7` | the fields listed below |
| `secondary`, `human_response`, `nuisance`, `agreement`, `exclusions`, `leak_check`, `warnings` | as named; `nuisance` is the Phase-0 block (c, c_A, seeds/h, ρ̂ with the 7.4 item 1 threshold 0.13 from `data/pilot-protocol.yaml#pilot-design-effect-plan.rho_max_for_plan` and `rho_above_plan_max`, κ̂, card exposures) |

**Fields of `rows.R-AI-4`, `R-AI-5` and `R-AI-8`:**
- `estimate`, `n`, `modes_seeded`;
- `participants`, `rho`, `rho_estimated`, `DE_cluster`, `DE_w`, `DE`, `n_eff`;
- `bound` and `bound_meets_target`;
- `coverage`, `credit`, `measured_share` and `claim_met`;
- `bootstrap`, `sensitivities`, `per_mode` and `by_type`.

**Fields of `rows.R-AI-6` and `R-AI-7`:**
- `estimate`, `events`, `hours`;
- `bound`, `overdispersion`, `session_bootstrap_upper`, `claim_bound`;
- `per_procedure`, `coverage`, `credit`, `measured_share`, `claim_met`;
- `clean_steps`, `fa_classes`, `adjudicated_matched` and `at_simulator_durations` (R-AI-6);
- `ask_precision` (R-AI-7).

**`--phase0`** omits `rows` (7.4 item 1).

**Grading.** A summary from a simulated export begins with `DRYRUN`, so `calc.sources.measurement(...,
scope='model')` grades it 0. `assistant/tests/test_pilot_score.py` shows this.

## Check against the simulator

`python3 -m assistant.pilot.export --tier both --runs 100 --seed 7 --out DIR --compare` (800 sessions per tier), run on
a frozen `git archive 1eccb8a` (the cycle-4 runs commit, oracle tagging only) with these files overlaid. The worker
ran it first and the fixer reran it with scorer b47-1.1 (10,000 bootstrap resamples); both runs on 2026-12-05 gave
these values to 6 decimals. Each cell gives the scorer's value, then simulate()'s summary value.

| Tree, tagging | Tier | Recall | Before commit | FA/h | ASKs/h | Protected | Clean-step FA/h |
|---|---|---|---|---|---|---|---|
| `git archive 1eccb8a` + these files, oracle | LoFi | 0.812656 / 0.813 | 0.707389 / 0.707 | 0.97125 / 0.97 | 3.499074 / 3.50 | 0.728606 / 0.729 | 1.164568 / 1.16 |
| same | HiFi | 0.867714 / 0.868 | 0.830524 / 0.831 | 0.634187 / 0.63 | 3.665991 / 3.67 | 0.85093 / 0.851 | 0.69481 / 0.69 |

**On the shared tree** with live tagging (the cycle-4 P4b switch), the four acceptance metrics matched within 0.0045 at
every time checked on 2026-12-05 (the worker's run, three reviewers' runs and the fixer's). The values themselves moved
between those runs as cycle-4 simulator items landed (LoFi recall 0.681, then 0.721), so they are not tabulated here;
rerun the command on the committed tree to get them.

**How close.**
- Every difference is at most 0.005: simulate() rounds recall and the rates to 3 and 2 decimals.
- Against the export's unrounded simulator formulas (`study.json` `export_reference`) the scorer agrees to 5e-7, the
  6-decimal rounding of summary.json.
- Coverage was complete in every run. `credit` equals `estimate` for R-AI-4, 5 and 8. For R-AI-6 and 7 it differs by
  under 2e-4, because the 7.2 hours shares come from simulate()'s per-procedure hours, rounded to 0.01 h.
- These are dry runs of the scorer, not measurements, and their summaries set no `claim_met`.

**Why the match is exact:**
- The export draws on the same generator in the same order.
- Every matched ASK carries `found` from score_run's own notice draw.
- The export stops (ExportError) if any injection's caught/before as the scorer computes them differs from score_run's.
- It also stops if, in oracle mode, the written Obs do not replay through a fresh Engine to the run's alerts.

**What the scorer also recovers.** In the LoFi oracle run, p̂_notice per seed (7.3) is 340 / 412 = 0.825; per ASK it
is 352 / 431 = 0.817, against model.yaml p_notice 0.8. The per-seed rate is higher because the simulator draws one
notice per check, so a seed asked about on two checks gets two chances (431 ASKs on 412 seeds). HiFi: 360 / 440 =
0.818 per seed, 365 / 447 = 0.817 per ASK.

**Artefact of the export.** Participant ids are the run index, reused across the 8 procedures, so the 100 "participants"
each hold one session per procedure. ρ̂ and the bootstraps on an export test the code path, not a real cluster structure.

## What the protocol leaves underspecified (the choice made here)

1. **Sidecar format.**
   - 5.5 defines CSV files; the item spec asks for JSON.
   - Choice: JSON. The mapping is above. Alerts are keyed by their JSONL index, a key 5.5 lacks.
   - Dismissals go in the sidecar: `events.py` `OBS_KINDS` has no dismissal kind, although 5.4 says "logged as an
     observation".
2. **"found" vs "noticed".**
   - 5.5 has `noticed` (the Wizard-of-Oz trial); 7.1 uses "found".
   - The simulator draws one notice per check, so one per-seed boolean cannot reproduce a seed with two ASKs.
   - Choice: `found` is per ASK. p̂_notice is still estimated per seed, as 7.3 defines it (a seed is found if any
     of its ASKs was), with the per-ASK rate reported beside it.
3. **No fields in 5.5** for participant, arm, work hours, step boundaries, turned-away time, the averting alert or the
   post-alert correction time. Choice: the fields above.
4. **ASK-only credit before commit.**
   - Choice: before_i = 1 if a heeded output fired at or before the deadline.
   - Otherwise before_i = p̂_notice if an S seed had an ASK at or before the deadline, which happens even when an ALERT
     came later.
5. **Self-correction.**
   - Primary (5.3 item 5, 7.5 item 8) or sensitivity only (7.1 last paragraph)? Choice: primary, as 5.3 and 7.5 say.
   - "Before" is read as strictly before.
   - The "count as caught" sensitivity counts the seed as caught before commit only if it was corrected by the
     deadline.
6. **5.4 (d) "none counted".** It is reported both ways: dropped (`averted_none_counted`) and missed
   (`averted_none_as_missed`).
7. **5.4 (d) aversions triggered by an ASK** are credited 1: the wearer evidently checked.
8. **R-AI-8 vs R-AI-5 denominators.**
   - R-AI-8 includes 5.4 (d) seeds without a reach, while R-AI-5 does not.
   - So the "protected ≥ before" fallback compares different denominators. It is still applied, as the protocol says,
     and only when the participant bootstrap cannot run.
9. **x in the Clopper-Pearson bound.**
   - Choice: x = n · R̂, the severity-weighted estimate, so that x/n = R̂.
   - With balanced counts (DE_w = 1), Σc_i and n · R̂ agree.
10. **ρ̂.**
    - The formula is the one-way ANOVA estimator with the unequal-size n0 (Wu, Crespi & Wong 2012 eq 1,
      doi 10.1016/j.cct.2012.05.004, https://pmc.ncbi.nlm.nih.gov/articles/PMC3426610/). The protocol (6.5) cites
      only Killip et al. 2004 for DE; these two papers are this scorer's sources.
    - Each row gets its own ρ̂, which is truncated at 0 in DE.
    - DE_cluster uses the mean cluster size, as the protocol does. That underestimates DE for unequal sizes, so the
      CV-adjusted form (Rutterford, Copas & Eldridge 2015 eq 17, doi 10.1093/ije/dyv113,
      https://pmc.ncbi.nlm.nih.gov/articles/PMC4521133/) is reported as a sensitivity.
11. **The negative-binomial test.**
    - The protocol gives no level and no reference law.
    - Choice: α = 0.05 at the boundary mixture: a 50:50 mixture of a point mass at 0 and χ²(1) (Chernoff 1954; Self &
      Liang 1987, JASA 82(398):605-610, doi 10.1080/01621459.1987.10478472). The JASA text was not read. Two
      secondary sources read on 2026-12-05 state it: Zhu, Luo, DeSantis & Maruotti, Stat Methods Med Res 26:1774-1786,
      doi 10.1177/0962280215588224 (PMC5045322, the text after eq 15, for exactly this NB dispersion test), and
      Bertinelli Salucci, Kvellestad & De Bin, https://arxiv.org/pdf/2509.00223 p.2.
    - The session bootstrap uses 10,000 resamples and the 95th percentile.
    - The R-AI-8 bootstrap uses the one-sided 5th percentile.
    - p̂_notice and p̂_prev are resampled jointly within each participant draw.
12. **Coverage.**
    - A mode counts as "seeded" with ≥ 1 included seed.
    - Bounds are reported on the measured part only. `claim_met` needs complete coverage.
    - The simulator files have no per-procedure clean-step rate, so the clean-step basis has no coverage fill.
13. **Leak checks.**
    - The matching rule is this scorer's choice. Protocol 2.3 names the observation log and the VLM request log for
      card text, and section 4 (Truth tags) names observations for tag IDs; item spec 6 adds alert messages. None of
      them says how text is matched.
    - Requiring a tag marker (or a tag-named key, or an exact string value) for a numeric id narrows section 4's "no
      observation carries a tag ID"; bare numbers in alert messages are listed for review instead.
    - The VLM request log has no defined format, so it is searched as text.
    - The tag-hit consequence (excluding the seeds on that step) is a choice.
14. **Annotator agreement.**
    - 5.5 lists only annotator ids. Choice: per-annotator values go under `seeds[].annotations`.
    - The first two annotators (by id) are compared.
15. **ASK precision** is not defined in the protocol. Choice: run.py's `precision_sim` (matched / all).
16. **p̂_prev outside [0, 1]** (arm A converting more than arm B) is reported raw and applied clamped.
