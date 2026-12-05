DRYRUN
# CaptainCook4D replay: the engine on real step timelines (unscored, not a measurement)

- Code state: git 1eccb8a, dirty: yes (a git archive of HEAD 1eccb8aa08e9 with only this item's files overlaid: assistant/replay/captaincook.py, README.md and corpus_manifest.json, and assistant/tests/test_replay_captaincook.py).
- Corpus: https://github.com/CaptainCook4D/annotations at commit `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`, read from the cache outside the repository; all 29 parsed files match their sha256 in `corpus_manifest.json`.
- Generated 2026-12-05 by `python3 -m assistant.replay.captaincook --all --results <this file>` (seed 7).

The design rows read designs/<tier>/params.yaml at that code state: regenerate this file after any change to a design's ai.*, audio.asr_noise_dba or latency.* values. Method, mapping and deviations from the item spec: `README.md` in this directory and the module docstring of `captaincook.py`. This is a replay of annotations through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs are not measurements), and nothing here is scored. The scorer never reads this file (P16 item 2); the P16 value it prints comes from `--score-json`.

## P16 value (DRYRUN; unscored until the P16-2 switch)

`replay_asks_per_hour = max over f in {the design's ai.channels.step.fp_per_min, 0} of (A_f / S) x R` (cycles/c004/rule-review/P16.md item 1): A_f = ASKs on the normal recordings (design feed, variant D, seed 7), S = their performed steps, R = the program's step rate from assistant.procedure.load_all(). The same numbers as `--score-json` at this code state; interval: participant-cluster bootstrap, 4000 draws. False ASKs/h of D and D-own and Missing Step before-commit are printed, never scored.

| Tier | Value (asks/h) | Participant bootstrap 95% | Binding f | A_f at design f / at 0 | S | R (steps/h) | False ASKs/h D, design f / 0 | D-own, design f / 0 | Missing Step before-commit, D, design f / 0 |
|---|---|---|---|---|---|---|---|---|---|
| lofi | **13.89** | [13.38, 14.32] | 0 | 433 (f 1.96) / 1625 (f 0) | 2432 | 20.78 | 9.13 / 34.26 | 7.78 / 27.70 | 0.477 / 0.502 (n 283) |
| hifi | **11.50** | [11.07, 11.89] | 0 | 1277 (f 0.064) / 1346 (f 0) | 2432 | 20.78 | 26.92 / 28.37 | 26.06 / 27.49 | 0.611 / 0.615 (n 283) |

## Corpus as replayed

- 384 recordings (164 normal, 220 error; `is_error` in error_annotations.json), 94.48 h of video; normal recordings 47.44 h (metadata/video_information.csv `duration(sec)`).
- 24 task graphs, 358 inner nodes, 372 inner edges (edges from START and into END dropped).
- 5700 step entries; 287 not performed (start = end = -1); 17 unmapped (a repeat beyond the graph's count of that step, carrying 14 tags, all in error recordings: 0 in normal recordings); 0 with only one time negative.
- Mapping (global step id -> node by exact text of step_idx_description.json): 164 of 164 normal recordings and 370 of 384 in all map one entry to every node of their graph and nothing else.
- Participant ids: 19 recordings have a different person_id in video_information.csv and complete_step_annotations.json; they are left out of the participant split (G4 learned order) and are their own cluster in the participant bootstrap; 0 of them are normal recordings. The normal recordings come from 8 participants.

## Design feeds (read from designs/<tier>/params.yaml through assistant/sim/perception.py)

| Tier | P(voice next) = compliance x asr_ok | Step recall | Step fp/min | Report delay after step end (s) | Path latency (s, x U(0.8, 1.25)) |
|---|---|---|---|---|---|
| lofi | 0.718 | 0.433 | 1.960 | 15.5 | 3.516 |
| hifi | 0.921 | 0.816 | 0.064 | 20.4 | 0.413 |

- lofi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA, ASSUMED, against the design's audio.asr_noise_dba 63.8); recall `data/perception-channels.yaml#chan-step-vlm-zeroshot.recall (UNVERIFIED)`; fp_per_min `data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min (UNVERIFIED)`; delay: ASSUMED: data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s as a stand-in (fallback: the record ai.channels.step.recall cites has no psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports 88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log. The delay is the published average applied to every step, as perception.py does (ASSUMED: replace with a per-step delay distribution from a bench log).
- hifi: compliance `data/perception-channels.yaml#chan-voice-scan-confirmation.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA, ASSUMED, against the design's audio.asr_noise_dba 88); recall `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall (UNVERIFIED)`; fp_per_min `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate (UNVERIFIED)`; delay: design ai.channels.step.delay_s (data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s). The delay is the published average applied to every step, as perception.py does (ASSUMED: replace with a per-step delay distribution from a bench log).

## Table 1: both tiers x {oracle, design} x {L, D, D-own}

Normal recordings: 164 (47.44 h); every ASK or ALERT on them is false. Rates per hour of video, Garwood exact 95% bounds (Table 1b gives wider intervals). Recall and before-commit per tagged step entry, Wilson 95% CIs; n counts every mapped tagged entry, including those no gate can see (a Missing Step with no performed DAG successor; an Order Error on a step that breaks no DAG edge, which is legal under the task graph). Table 1c gives the gate-visible subsets. Oracle: step_start at the annotated start, step_seen at the annotated end; it does not depend on the tier except through the policy, which is the same in both designs (trust_sequence false, ask_min_severity 2), so the oracle rows of the two tiers are identical. Oracle D-own equals oracle D by construction (checked: 157 vs 157 false ASKs, Missing caught 188 vs 188, Order caught 392 vs 392). On the design feed D is the upper and D-own the lower bound of a DAG-aware gate (module docstring).

| Tier | Feed | Var | False ASKs | False ASKs/h [95%] | ALERTs/h [95%] | Missing Step recall [95%] | Missing Step before-commit [95%] | Order recall [95%] | Order before-commit [95%] |
|---|---|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.378 [0.345, 0.413] | 0.378 [0.345, 0.413] |
| lofi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |
| lofi | design | L | 642 | 13.53 [12.51, 14.62] | 0.00 [0.00, 0.08] | 0.297 [0.247, 0.352] | 0.247 [0.201, 0.301] | 0.315 [0.284, 0.348] | 0.256 [0.227, 0.287] |
| lofi | design | D | 433 | 9.13 [8.29, 10.03] | 0.00 [0.00, 0.08] | 0.622 [0.564, 0.676] | 0.477 [0.420, 0.535] | 0.441 [0.406, 0.475] | 0.324 [0.292, 0.357] |
| lofi | design | D-own | 369 | 7.78 [7.01, 8.61] | 0.00 [0.00, 0.08] | 0.484 [0.426, 0.542] | 0.477 [0.420, 0.535] | 0.342 [0.310, 0.376] | 0.328 [0.296, 0.361] |
| hifi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.378 [0.345, 0.413] | 0.378 [0.345, 0.413] |
| hifi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |
| hifi | design | L | 1450 | 30.57 [29.01, 32.18] | 0.00 [0.00, 0.08] | 0.477 [0.420, 0.535] | 0.449 [0.392, 0.507] | 0.373 [0.340, 0.408] | 0.341 [0.308, 0.374] |
| hifi | design | D | 1277 | 26.92 [25.46, 28.44] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.611 [0.553, 0.666] | 0.495 [0.460, 0.530] | 0.446 [0.411, 0.480] |
| hifi | design | D-own | 1236 | 26.06 [24.62, 27.55] | 0.00 [0.00, 0.08] | 0.622 [0.564, 0.676] | 0.611 [0.553, 0.666] | 0.452 [0.418, 0.487] | 0.446 [0.411, 0.480] |

Denominators: Missing Step n = 283 entries (191 with a performed DAG successor; 92 without one: 47 have a performed later descendant, which a gate verifying transitive predecessors would reach, 27 have only END after them, and 18 have no performed descendant, so only those 45 need a session-end check; 2 unmapped and left out). Order n = 790 entries (419 invert a DAG edge at the tagged step; 371 break no DAG edge and count as misses; 0 on a step not performed; 4 unmapped and left out). n counts tagged entries, not tags: recording 20_32 step 208 carries Order Error twice. Alerts that name a tagged error but fired before it showed in the structure are refused (they cannot have seen it): lofi/oracle/L 50 Missing, 68 Order; lofi/oracle/D 0 Missing, 0 Order; lofi/design/L 25 Missing, 56 Order; lofi/design/D 0 Missing, 0 Order; lofi/design/D-own 0 Missing, 0 Order; hifi/design/L 49 Missing, 64 Order; hifi/design/D 0 Missing, 0 Order; hifi/design/D-own 0 Missing, 0 Order.

## Table 1b: uncertainty of the false-ASK rate

Garwood bounds assume independent (Poisson) events. Per-recording counts are overdispersed (Pearson chi-square / df below; 1 for Poisson counts), and the normal recordings come from only 8 participants. The recording bootstrap resamples the 164 normal recordings; the participant bootstrap resamples participants with all their recordings (4000 draws each, seed 7, percentile intervals). The participant interval is the one to use for a new person; with this few participants it is itself rough. Wilson intervals on recall likewise ignore clustering of tags within recordings.

| Tier | Feed | Var | False ASKs/h | Garwood 95% | Recording bootstrap 95% | Participant bootstrap 95% | Dispersion |
|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 8.94 | [8.11, 9.83] | [7.43, 10.59] | [6.44, 11.89] | 2.94 |
| lofi | oracle | D | 3.31 | [2.81, 3.87] | [2.68, 4.00] | [2.18, 4.74] | 1.74 |
| lofi | design | L | 13.53 | [12.51, 14.62] | [11.85, 15.41] | [10.41, 17.96] | 3.00 |
| lofi | design | D | 9.13 | [8.29, 10.03] | [7.92, 10.50] | [6.81, 12.52] | 3.04 |
| lofi | design | D-own | 7.78 | [7.01, 8.61] | [6.74, 8.95] | [5.88, 10.63] | 2.40 |
| hifi | oracle | L | 8.94 | [8.11, 9.83] | [7.43, 10.59] | [6.44, 11.89] | 2.94 |
| hifi | oracle | D | 3.31 | [2.81, 3.87] | [2.68, 4.00] | [2.18, 4.74] | 1.74 |
| hifi | design | L | 30.57 | [29.01, 32.18] | [28.61, 32.72] | [26.81, 35.65] | 1.92 |
| hifi | design | D | 26.92 | [25.46, 28.44] | [25.12, 28.94] | [23.54, 31.52] | 1.97 |
| hifi | design | D-own | 26.06 | [24.62, 27.55] | [24.30, 28.01] | [22.89, 30.36] | 1.87 |

## Table 1c: gate-visible subsets, and the chance a gate asks anyway

Recall and before-commit on the tags a DAG gate can see at all: Missing Step entries with a performed DAG successor, and Order Error entries that invert a DAG edge at the tagged step. Chance: the Missing Step rule applied to every performed step of the normal recordings that has a performed DAG successor (an ASK or ALERT about the step at or after its first successor's start); every such hit is a false ASK. A gate whose Missing Step recall is close to its chance rate asks about nearly everything.

| Tier | Feed | Var | Missing (gate-visible) recall | Missing before-commit | Chance (performed steps, normal recordings) | Order (DAG-inverting) recall | Order before-commit |
|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 0.728 [0.661, 0.786] (n 191) | 0.728 [0.661, 0.786] | 0.060 [0.051, 0.070] (n 2264) | 0.714 [0.669, 0.755] (n 419) | 0.714 [0.669, 0.755] |
| lofi | oracle | D | 0.984 [0.955, 0.995] (n 191) | 0.984 [0.955, 0.995] | 0.069 [0.060, 0.081] (n 2264) | 0.936 [0.908, 0.955] (n 419) | 0.936 [0.908, 0.955] |
| lofi | design | L | 0.440 [0.371, 0.511] (n 191) | 0.366 [0.301, 0.437] | 0.184 [0.169, 0.201] (n 2264) | 0.594 [0.547, 0.640] (n 419) | 0.482 [0.435, 0.530] |
| lofi | design | D | 0.921 [0.874, 0.952] (n 191) | 0.707 [0.639, 0.767] | 0.191 [0.176, 0.208] (n 2264) | 0.831 [0.792, 0.863] (n 419) | 0.611 [0.563, 0.656] |
| lofi | design | D-own | 0.717 [0.650, 0.776] (n 191) | 0.707 [0.639, 0.767] | 0.163 [0.148, 0.179] (n 2264) | 0.644 [0.597, 0.689] (n 419) | 0.618 [0.571, 0.663] |
| hifi | oracle | L | 0.728 [0.661, 0.786] (n 191) | 0.728 [0.661, 0.786] | 0.060 [0.051, 0.070] (n 2264) | 0.714 [0.669, 0.755] (n 419) | 0.714 [0.669, 0.755] |
| hifi | oracle | D | 0.984 [0.955, 0.995] (n 191) | 0.984 [0.955, 0.995] | 0.069 [0.060, 0.081] (n 2264) | 0.936 [0.908, 0.955] (n 419) | 0.936 [0.908, 0.955] |
| hifi | design | L | 0.707 [0.639, 0.767] (n 191) | 0.665 [0.595, 0.728] | 0.494 [0.473, 0.514] (n 2264) | 0.704 [0.659, 0.746] (n 419) | 0.642 [0.595, 0.686] |
| hifi | design | D | 0.984 [0.955, 0.995] (n 191) | 0.906 [0.856, 0.940] | 0.564 [0.544, 0.584] (n 2264) | 0.933 [0.905, 0.953] (n 419) | 0.840 [0.802, 0.872] |
| hifi | design | D-own | 0.921 [0.874, 0.952] (n 191) | 0.906 [0.856, 0.940] | 0.546 [0.525, 0.566] (n 2264) | 0.852 [0.815, 0.883] (n 419) | 0.840 [0.802, 0.872] |

Error recordings (220): ASKs and ALERTs per hour, and the share of them that name a gate-visible Missing Step or Order tag of that recording by the rules above (the rest point at steps with no such tag: a legal overlap, a late recognition, or an error of another class).

| Tier | Feed | Var | ASKs + ALERTs per hour (error recordings) | Share naming a gate-visible tag |
|---|---|---|---|---|
| lofi | oracle | L | 22.59 | 0.325 |
| lofi | oracle | D | 13.45 | 0.689 |
| lofi | design | L | 26.76 | 0.200 |
| lofi | design | D | 20.64 | 0.409 |
| lofi | design | D-own | 16.90 | 0.382 |
| hifi | oracle | L | 22.59 | 0.325 |
| hifi | oracle | D | 13.45 | 0.689 |
| hifi | design | L | 45.00 | 0.159 |
| hifi | design | D | 37.62 | 0.246 |
| hifi | design | D-own | 35.69 | 0.238 |

## Table 2: oracle sensitivities of the gate semantics

| Oracle variant | Var | False ASKs | False ASKs/h [Garwood 95%] | Participant bootstrap 95% | Missing Step recall | Missing Step before-commit | Order recall | Order before-commit |
|---|---|---|---|---|---|---|---|---|
| seen at start | L | 309 | 6.51 [5.81, 7.28] | [4.74, 8.41] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.378 [0.345, 0.413] | 0.378 [0.345, 0.413] |
| seen at start | D | 24 | 0.51 [0.32, 0.75] | [0.22, 0.85] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |
| seen at end, start read first at equal times | D | 220 | 4.64 [4.05, 5.29] | [2.84, 7.12] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |

## Table 3: trust_sequence on (both designs have it off; sequence ALERT load on real timelines)

In D and D-own, sequence ALERTs compare list positions, i.e. the person's own start order, not the DAG.

| Tier | Feed | Var | False ALERTs/h [95%] | False ASKs/h [95%] | Order recall | Missing Step recall |
|---|---|---|---|---|---|---|
| lofi | oracle | L | 16.13 [15.00, 17.31] | 8.94 [8.11, 9.83] | 0.419 [0.385, 0.454] | 0.491 [0.433, 0.549] |
| lofi | oracle | D | 0.59 [0.39, 0.85] | 3.31 [2.81, 3.87] | 0.496 [0.461, 0.531] | 0.664 [0.607, 0.717] |
| lofi | design | L | 23.55 [22.19, 24.97] | 13.53 [12.51, 14.62] | 0.348 [0.316, 0.382] | 0.304 [0.253, 0.360] |
| lofi | design | D | 18.34 [17.14, 19.60] | 9.13 [8.29, 10.03] | 0.441 [0.406, 0.475] | 0.625 [0.568, 0.680] |
| lofi | design | D-own | 18.34 [17.14, 19.60] | 7.78 [7.01, 8.61] | 0.342 [0.310, 0.376] | 0.502 [0.444, 0.560] |
| hifi | oracle | L | 16.13 [15.00, 17.31] | 8.94 [8.11, 9.83] | 0.419 [0.385, 0.454] | 0.491 [0.433, 0.549] |
| hifi | oracle | D | 0.59 [0.39, 0.85] | 3.31 [2.81, 3.87] | 0.496 [0.461, 0.531] | 0.664 [0.607, 0.717] |
| hifi | design | L | 21.23 [19.94, 22.58] | 30.57 [29.01, 32.18] | 0.418 [0.384, 0.452] | 0.491 [0.433, 0.549] |
| hifi | design | D | 10.88 [9.96, 11.86] | 26.92 [25.46, 28.44] | 0.495 [0.460, 0.530] | 0.664 [0.607, 0.717] |
| hifi | design | D-own | 10.88 [9.96, 11.86] | 26.06 [24.62, 27.55] | 0.452 [0.418, 0.487] | 0.622 [0.564, 0.676] |

## Table 4: step recogniser ablation (critique #13): design feed with the step channel removed (voice only)

| Tier | Var | False ASKs/h with recogniser | False ASKs/h voice only | Missing recall with / without | Missing before-commit with / without | Order recall with / without |
|---|---|---|---|---|---|---|
| lofi | L | 13.53 [12.51, 14.62] | 45.47 [43.57, 47.43] | 0.297 / 0.498 | 0.247 / 0.413 | 0.315 / 0.378 |
| lofi | D | 9.13 [8.29, 10.03] | 45.39 [43.49, 47.35] | 0.622 / 0.650 | 0.477 / 0.502 | 0.441 / 0.494 |
| lofi | D-own | 7.78 [7.01, 8.61] | 35.16 [33.50, 36.89] | 0.484 / 0.509 | 0.477 / 0.502 | 0.342 / 0.363 |
| hifi | L | 30.57 [29.01, 32.18] | 47.14 [45.20, 49.13] | 0.477 / 0.488 | 0.449 / 0.456 | 0.373 / 0.380 |
| hifi | D | 26.92 [25.46, 28.44] | 47.14 [45.20, 49.13] | 0.664 / 0.671 | 0.611 / 0.618 | 0.495 / 0.496 |
| hifi | D-own | 26.06 [24.62, 27.55] | 44.16 [42.29, 46.10] | 0.622 / 0.629 | 0.611 / 0.618 | 0.452 / 0.454 |

## G4: partial order on real timelines

- Normal recordings whose executed order (performed steps by start time) differs from the canonical L order: 160 of 164 (0.976); error recordings: 215 of 220.
- Normal recordings that start a successor before a DAG predecessor starts (an inversion of a DAG edge): 16 of 164 (24 of 2546 edges); before a DAG predecessor ends (overlap): 84 of 164 (158 edges); exactly at its end: 63 edges. The task graphs therefore hold for start order on most normal recordings, but not for completion before the next start. These counts are conditional on the repeated-step rule (README.md, mapping), which cannot invert an edge between two occurrences of the same step.

| Tier | Feed | False ASKs/h, L | D | D-own | L - D per hour | L - D-own per hour | L - D false ASKs (normal) | Normal recordings with more false ASKs in L than D |
|---|---|---|---|---|---|---|---|---|
| lofi | oracle | 8.94 | 3.31 | 3.31 | 5.63 | 5.63 | 267 | 75 of 164 |
| lofi | design | 13.53 | 9.13 | 7.78 | 4.41 | 5.76 | 209 | 69 of 164 |
| hifi | oracle | 8.94 | 3.31 | 3.31 | 5.63 | 5.63 | 267 | 75 of 164 |
| hifi | design | 30.57 | 26.92 | 26.06 | 3.65 | 4.51 | 173 | 75 of 164 |

Learned order, held out by participant: per activity, a DAG-legal order closest to the mean relative position of each step (one heuristic), learned on the normal recordings of one half of the participants (odd vs even person_id) and evaluated on the other half only; 164 normal recordings (0 left out for a person_id conflict). Held-out recordings whose executed order differs from the learned order: 154 of 164; from the canonical order: 160 of 164.

| Tier | Feed | False ASKs/h, L canonical | L learned (held out) | D | D-own |
|---|---|---|---|---|---|
| lofi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] | 3.31 [2.81, 3.87] |
| lofi | design | 13.53 [12.51, 14.62] | 10.62 [9.72, 11.59] | 9.13 [8.29, 10.03] | 7.78 [7.01, 8.61] |
| hifi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] | 3.31 [2.81, 3.87] |
| hifi | design | 30.57 [29.01, 32.18] | 28.67 [27.17, 30.23] | 26.92 [25.46, 28.44] | 26.06 [24.62, 27.55] |

Reading (oracle): of the 5.63 false ASKs/h that the canonical linear order adds over the DAG-aware gate, 2.89 go away with a linear order learned from other participants, and 2.74 remain with this learned list. That is an upper bound on what the best single list would leave, not a floor: the list comes from one heuristic learned on half of the participants, and a better single list may exist. The DAG-aware gate removes all of it.

## Why the design feeds ask so often

On normal recordings, the time from a DAG predecessor's annotated end to its successor's start (2546 edges) has percentiles 10/25/50/75/90 = 0.2 / 2.9 / 24.4 / 120.9 / 325.7 s; 0.062 of edges overlap. A step whose only check is 'step' is confirmed only by a recognition, which the design reports after the step ends (perception.py, step-report timing). With the voice feed the successor's gate opens 0.8 s after its start (voice_latency_s, assistant/sim/model.yaml). Share of edges that leave time for the report before that gate opens: lofi 0.530 (delay 15.5 s + mean latency 3.52 s), times recall 0.433 = 0.229; hifi 0.518 (delay 20.4 s + mean latency 0.41 s), times recall 0.816 = 0.422. The delay is applied as a constant (the published average), so this share is a sharp threshold; a spread of delays would smooth it. The other gate checks find no positive evidence and ask, unless a spurious recognition happened to mark the predecessor seen. Table 4 shows the same from the other side: without the recogniser every gate asks, and recall does not fall.

## Error tags: what the structure can see

Tags, not entries (one entry carries Order Error twice). Gate-visible: Missing Step with a performed DAG successor; Order Error that inverts a DAG edge at the tagged step.

| Tag | Tags | Engine view | On a performed step | Gate-visible |
|---|---|---|---|---|
| Preparation Error | 410 | not visible to structure | 410 | - |
| Measurement Error | 331 | not visible to structure | 331 | - |
| Order Error | 795 | wrong_order | 795 | 419 |
| Timing Error | 177 | not visible to structure | 177 | - |
| Technique Error | 502 | not visible to structure | 502 | - |
| Temperature Error | 66 | not visible to structure | 66 | - |
| Missing Step | 285 | omission | 4 | 191 |
| Other | 8 | not visible to structure | 8 | - |

Visible share: 1080 of 2574 tags = 0.420 are Missing Step or Order Error, the two classes a task graph can represent. Of these, 610 (0.237 of all tags) are visible to a DAG gate at all: Missing Step with a performed successor plus Order Error that inverts a DAG edge at the tagged step. The other Order tags are legal under the task graph. The remaining 1494 tags (0.580) need a value, timer, object or technique check that a recipe graph does not carry (data/error-base-rates.yaml#mix-captaincook4d-error-tags gives the same per-class counts). Shares, not rates: the errors were induced by protocol.

## The 3.3 false ASKs/h anchor

The item spec quotes about 3.3 false ASKs/h from a crude planner prototype (oracle feed, DAG-predecessor gates; its code was not kept). This replay gives 3.31 (Garwood [2.81, 3.87], participant bootstrap [2.18, 4.74]) for the DAG-aware variant when a predecessor counts as seen at its annotated end and a completion is read before a start at equal times; 4.64 ([4.05, 5.29], [2.84, 7.12]) when a start is read first at equal times (63 normal-recording edges have a successor starting exactly at its predecessor's end); 0.51 ([0.32, 0.75], [0.22, 0.85]) when a predecessor counts as seen at its start; and 8.94 ([8.11, 9.83], [6.44, 11.89]) for the linear variant. 3.3 lies inside the Garwood 95% interval of 'D, seen at end'. 3.3 lies inside the participant-cluster bootstrap 95% interval of 'D, seen at end'; 'D, seen at end, start read first at equal times'. The figure is therefore consistent with a DAG-predecessor gate that counts a predecessor as done once its annotated end has passed; without the prototype's code this matches the number, not the method, and the match depends on the tie rule. The gate semantics decide the number: 84 of 164 normal recordings start a step before a DAG predecessor has ended, but only 16 start it before the predecessor started. Other differences the prototype may have had: hours from the annotated span instead of the video length (47.44 h of video vs 46.61 h to the last annotated end), or step ids used as node ids (README.md, mapping).

## Caveats

- Unscored. No row of eval/ moves, and no parameter was tuned on this corpus; the learned order is evaluated held out by participant only.
- Cooking, not bench or hangar work: CaptainCook4D recipes have no object, value, well, count or detail checks here, so the only positive evidence for a step is a step recognition. The simulator's procedures gate on checks read from the work; these numbers isolate the step-and-voice path.
- Variant D emulates a DAG-aware gate by listing steps in the order the person started them; with the design feed a missed voice 'next' lets the next announced start open the unannounced step's gate, chosen from the person's true order (an upper bound). D-own opens only the announced step's gate (a lower bound). A DAG-aware engine's design-feed false ASKs and recall lie between them: false ASKs/h lofi 7.78-9.13; hifi 26.06-26.92; Missing Step recall lofi 0.484-0.622; hifi 0.622-0.664. In both, the max_jump filter and sequence ALERTs read list positions (the person's start order).
- Kitchen noise is ASSUMED to be setting lab_bench (60 dBA). LoFi's ASR limit is 63.8 dBA (designs/lofi/params.yaml audio.asr_noise_dba); in a kitchen above it asr_ok falls to 0.5 (assistant/sim/model.yaml asr_ok_over_spec). At setting bsc (65 dBA) LoFi P(voice next) is 0.370 and the LoFi design rows become: D 6.07 [5.39, 6.81] false ASKs/h, Missing Step recall 0.530, before-commit 0.276; D-own 3.82 [3.28, 4.41] false ASKs/h, Missing Step recall 0.283, before-commit 0.276. HiFi's limit is 88 dBA.
- hifi step fp_per_min 0.064 is `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_step (UNVERIFIED)` x the program's step rate (`data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate (UNVERIFIED)`). The normal recordings here run 0.854 performed steps/min, at which the same per-step rate gives 0.157/min. The design value is used unchanged (no tuning on this corpus, critique #17).
- ASKs are counted as raised, not as heeded: the simulator's p_notice (0.8, assistant/sim/model.yaml) is not applied to recall here.
- One draw of the design feed per recording (seed above). No interval here covers the spread between seeds; Table 1b covers the spread between recordings and between participants.
