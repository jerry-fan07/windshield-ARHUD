DRYRUN
# CaptainCook4D replay: the engine on real step timelines (unscored, not a measurement)

Generated 2026-12-05 by `python3 -m assistant.replay.captaincook --all --results <this file>` (seed 7). Corpus: https://github.com/CaptainCook4D/annotations at commit `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`, read from the cache outside the repository. Code state: git ee48086 (git archive copy) with this item's files overlaid (assistant/replay/, assistant/tests/test_replay_captaincook.py). The design rows read designs/<tier>/params.yaml at that code state: regenerate this file after any change to a design's ai.*, audio.asr_noise_dba or latency.* values. Method, mapping and deviations from the item spec: `README.md` in this directory and the module docstring of `captaincook.py`. This is a replay of annotations through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs are not measurements), and nothing here is scored.

## Corpus as replayed

- 384 recordings (164 normal, 220 error; `is_error` in error_annotations.json), 94.48 h of video; normal recordings 47.44 h (metadata/video_information.csv `duration(sec)`).
- 24 task graphs, 358 inner nodes, 372 inner edges (edges from START and into END dropped).
- 5700 step entries; 287 not performed (start = end = -1); 17 unmapped (a repeat beyond the graph's count of that step, carrying 14 tags, all in error recordings: 0 in normal recordings); 0 with only one time negative.
- Mapping (global step id -> node by exact text of step_idx_description.json): 164 of 164 normal recordings and 370 of 384 in all map one entry to every node of their graph and nothing else.
- Participant ids: 19 recordings have a different person_id in video_information.csv and complete_step_annotations.json; they are left out of the participant split (G4 learned order) and are their own cluster in the participant bootstrap; 0 of them are normal recordings. The normal recordings come from 8 participants.

## Design feeds (read from designs/<tier>/params.yaml through assistant/sim/perception.py)

| Tier | P(voice next) = compliance x asr_ok | Step recall | Step fp/min | Report delay after step end (s) | Path latency (s, x U(0.8, 1.25)) |
|---|---|---|---|---|---|
| lofi | 0.718 | 0.433 | 0.100 | 15.5 | 3.476 |
| hifi | 0.718 | 0.816 | 0.064 | 20.4 | 0.479 |

- lofi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA, ASSUMED, against the design's audio.asr_noise_dba 63.8); recall `data/perception-channels.yaml#chan-step-vlm-zeroshot.recall (UNVERIFIED)`; fp_per_min `ASSUMED: not published for any VLM step recogniser (research/perception-channels.md F1); silent use only, trust_sequence false; replace with M25`; delay: ASSUMED: data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s as a stand-in (fallback: the record ai.channels.step.recall cites has no psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports 88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log. The delay is the published average applied to every step, as perception.py does (ASSUMED: replace with a per-step delay distribution from a bench log).
- hifi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance (UNVERIFIED)`; asr_ok 0.97 (setting lab_bench, 60 dBA, ASSUMED, against the design's audio.asr_noise_dba 88); recall `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall (UNVERIFIED)`; fp_per_min `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate (UNVERIFIED)`; delay: data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s (the record ai.channels.step.recall cites). The delay is the published average applied to every step, as perception.py does (ASSUMED: replace with a per-step delay distribution from a bench log).

## Table 1: both tiers x {oracle, design} x {L, D, D-own}

Normal recordings: 164 (47.44 h); every ASK or ALERT on them is false. Rates per hour of video, Garwood exact 95% bounds (Table 1b gives wider intervals). Recall and before-commit per tagged step entry, Wilson 95% CIs; n counts every mapped tagged entry, including those no gate can see (a Missing Step with no performed DAG successor; an Order Error on a step that breaks no DAG edge, which is legal under the task graph). Table 1c gives the gate-visible subsets. Oracle: step_start at the annotated start, step_seen at the annotated end; it does not depend on the tier except through the policy, which is the same in both designs (trust_sequence false, ask_min_severity 2), so the oracle rows of the two tiers are identical. Oracle D-own equals oracle D by construction (checked: 157 vs 157 false ASKs, Missing caught 188 vs 188, Order caught 392 vs 392). On the design feed D is the upper and D-own the lower bound of a DAG-aware gate (module docstring).

| Tier | Feed | Var | False ASKs | False ASKs/h [95%] | ALERTs/h [95%] | Missing Step recall [95%] | Missing Step before-commit [95%] | Order recall [95%] | Order before-commit [95%] |
|---|---|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.378 [0.345, 0.413] | 0.378 [0.345, 0.413] |
| lofi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |
| lofi | design | L | 1608 | 33.90 [32.26, 35.60] | 0.00 [0.00, 0.08] | 0.484 [0.426, 0.542] | 0.403 [0.347, 0.461] | 0.359 [0.327, 0.394] | 0.271 [0.241, 0.303] |
| lofi | design | D | 1487 | 31.35 [29.77, 32.98] | 0.00 [0.00, 0.08] | 0.647 [0.589, 0.700] | 0.498 [0.440, 0.556] | 0.490 [0.455, 0.525] | 0.344 [0.312, 0.378] |
| lofi | design | D-own | 1204 | 25.38 [23.97, 26.86] | 0.00 [0.00, 0.08] | 0.505 [0.447, 0.563] | 0.498 [0.440, 0.556] | 0.361 [0.328, 0.395] | 0.348 [0.316, 0.382] |
| hifi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.378 [0.345, 0.413] | 0.378 [0.345, 0.413] |
| hifi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.496 [0.461, 0.531] | 0.496 [0.461, 0.531] |
| hifi | design | L | 1281 | 27.00 [25.55, 28.52] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.410 [0.354, 0.468] | 0.348 [0.316, 0.382] | 0.271 [0.241, 0.303] |
| hifi | design | D | 1103 | 23.25 [21.90, 24.67] | 0.00 [0.00, 0.08] | 0.647 [0.589, 0.700] | 0.502 [0.444, 0.560] | 0.490 [0.455, 0.525] | 0.344 [0.312, 0.378] |
| hifi | design | D-own | 960 | 20.24 [18.98, 21.56] | 0.00 [0.00, 0.08] | 0.509 [0.451, 0.567] | 0.502 [0.444, 0.560] | 0.361 [0.328, 0.395] | 0.348 [0.316, 0.382] |

Denominators: Missing Step n = 283 entries (191 with a performed DAG successor; 92 without one: 47 have a performed later descendant, which a gate verifying transitive predecessors would reach, 27 have only END after them, and 18 have no performed descendant, so only those 45 need a session-end check; 2 unmapped and left out). Order n = 790 entries (419 invert a DAG edge at the tagged step; 371 break no DAG edge and count as misses; 0 on a step not performed; 4 unmapped and left out). n counts tagged entries, not tags: recording 20_32 step 208 carries Order Error twice. Alerts that name a tagged error but fired before it showed in the structure are refused (they cannot have seen it): lofi/oracle/L 50 Missing, 68 Order; lofi/oracle/D 0 Missing, 0 Order; lofi/design/L 41 Missing, 56 Order; lofi/design/D 0 Missing, 0 Order; lofi/design/D-own 0 Missing, 0 Order; hifi/design/L 41 Missing, 56 Order; hifi/design/D 0 Missing, 0 Order; hifi/design/D-own 0 Missing, 0 Order.

## Table 1b: uncertainty of the false-ASK rate

Garwood bounds assume independent (Poisson) events. Per-recording counts are overdispersed (Pearson chi-square / df below; 1 for Poisson counts), and the normal recordings come from only 8 participants. The recording bootstrap resamples the 164 normal recordings; the participant bootstrap resamples participants with all their recordings (4000 draws each, seed 7, percentile intervals). The participant interval is the one to use for a new person; with this few participants it is itself rough. Wilson intervals on recall likewise ignore clustering of tags within recordings.

| Tier | Feed | Var | False ASKs/h | Garwood 95% | Recording bootstrap 95% | Participant bootstrap 95% | Dispersion |
|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 8.94 | [8.11, 9.83] | [7.43, 10.59] | [6.44, 11.89] | 2.94 |
| lofi | oracle | D | 3.31 | [2.81, 3.87] | [2.68, 4.00] | [2.18, 4.74] | 1.74 |
| lofi | design | L | 33.90 | [32.26, 35.60] | [31.67, 36.31] | [29.23, 40.08] | 1.99 |
| lofi | design | D | 31.35 | [29.77, 32.98] | [29.30, 33.54] | [27.01, 37.05] | 1.98 |
| lofi | design | D-own | 25.38 | [23.97, 26.86] | [23.66, 27.33] | [21.88, 30.12] | 1.67 |
| hifi | oracle | L | 8.94 | [8.11, 9.83] | [7.43, 10.59] | [6.44, 11.89] | 2.94 |
| hifi | oracle | D | 3.31 | [2.81, 3.87] | [2.68, 4.00] | [2.18, 4.74] | 1.74 |
| hifi | design | L | 27.00 | [25.55, 28.52] | [25.07, 29.09] | [23.41, 31.88] | 2.11 |
| hifi | design | D | 23.25 | [21.90, 24.67] | [21.52, 25.11] | [20.21, 27.32] | 2.12 |
| hifi | design | D-own | 20.24 | [18.98, 21.56] | [18.70, 21.97] | [17.70, 23.66] | 1.80 |

## Table 1c: gate-visible subsets, and the chance a gate asks anyway

Recall and before-commit on the tags a DAG gate can see at all: Missing Step entries with a performed DAG successor, and Order Error entries that invert a DAG edge at the tagged step. Chance: the Missing Step rule applied to every performed step of the normal recordings that has a performed DAG successor (an ASK or ALERT about the step at or after its first successor's start); every such hit is a false ASK. A gate whose Missing Step recall is close to its chance rate asks about nearly everything.

| Tier | Feed | Var | Missing (gate-visible) recall | Missing before-commit | Chance (performed steps, normal recordings) | Order (DAG-inverting) recall | Order before-commit |
|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 0.728 [0.661, 0.786] (n 191) | 0.728 [0.661, 0.786] | 0.060 [0.051, 0.070] (n 2264) | 0.714 [0.669, 0.755] (n 419) | 0.714 [0.669, 0.755] |
| lofi | oracle | D | 0.984 [0.955, 0.995] (n 191) | 0.984 [0.955, 0.995] | 0.069 [0.060, 0.081] (n 2264) | 0.936 [0.908, 0.955] (n 419) | 0.936 [0.908, 0.955] |
| lofi | design | L | 0.717 [0.650, 0.776] (n 191) | 0.597 [0.526, 0.664] | 0.573 [0.553, 0.594] (n 2264) | 0.678 [0.632, 0.721] (n 419) | 0.511 [0.463, 0.558] |
| lofi | design | D | 0.958 [0.920, 0.979] (n 191) | 0.738 [0.672, 0.795] | 0.657 [0.637, 0.676] (n 2264) | 0.924 [0.894, 0.945] (n 419) | 0.649 [0.602, 0.693] |
| lofi | design | D-own | 0.749 [0.683, 0.805] (n 191) | 0.738 [0.672, 0.795] | 0.532 [0.511, 0.552] (n 2264) | 0.680 [0.634, 0.723] (n 419) | 0.656 [0.610, 0.700] |
| hifi | oracle | L | 0.728 [0.661, 0.786] (n 191) | 0.728 [0.661, 0.786] | 0.060 [0.051, 0.070] (n 2264) | 0.714 [0.669, 0.755] (n 419) | 0.714 [0.669, 0.755] |
| hifi | oracle | D | 0.984 [0.955, 0.995] (n 191) | 0.984 [0.955, 0.995] | 0.069 [0.060, 0.081] (n 2264) | 0.936 [0.908, 0.955] (n 419) | 0.936 [0.908, 0.955] |
| hifi | design | L | 0.728 [0.661, 0.786] (n 191) | 0.607 [0.537, 0.674] | 0.442 [0.421, 0.462] (n 2264) | 0.656 [0.610, 0.700] (n 419) | 0.511 [0.463, 0.558] |
| hifi | design | D | 0.958 [0.920, 0.979] (n 191) | 0.743 [0.677, 0.800] | 0.487 [0.467, 0.508] (n 2264) | 0.924 [0.894, 0.945] (n 419) | 0.649 [0.602, 0.693] |
| hifi | design | D-own | 0.754 [0.688, 0.810] (n 191) | 0.743 [0.677, 0.800] | 0.424 [0.404, 0.444] (n 2264) | 0.680 [0.634, 0.723] (n 419) | 0.656 [0.610, 0.700] |

Error recordings (220): ASKs and ALERTs per hour, and the share of them that name a gate-visible Missing Step or Order tag of that recording by the rules above (the rest point at steps with no such tag: a legal overlap, a late recognition, or an error of another class).

| Tier | Feed | Var | ASKs + ALERTs per hour (error recordings) | Share naming a gate-visible tag |
|---|---|---|---|---|
| lofi | oracle | L | 22.59 | 0.325 |
| lofi | oracle | D | 13.45 | 0.689 |
| lofi | design | L | 47.99 | 0.146 |
| lofi | design | D | 42.13 | 0.215 |
| lofi | design | D-own | 33.75 | 0.202 |
| hifi | oracle | L | 22.59 | 0.325 |
| hifi | oracle | D | 13.45 | 0.689 |
| hifi | design | L | 40.75 | 0.168 |
| hifi | design | D | 33.46 | 0.271 |
| hifi | design | D-own | 28.40 | 0.240 |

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
| lofi | design | L | 29.01 [27.49, 30.58] | 33.90 [32.26, 35.60] | 0.396 [0.363, 0.431] | 0.512 [0.454, 0.570] |
| lofi | design | D | 25.23 [23.82, 26.70] | 31.35 [29.77, 32.98] | 0.490 [0.455, 0.525] | 0.647 [0.589, 0.700] |
| lofi | design | D-own | 25.23 [23.82, 26.70] | 25.38 [23.97, 26.86] | 0.361 [0.328, 0.395] | 0.505 [0.447, 0.563] |
| hifi | oracle | L | 16.13 [15.00, 17.31] | 8.94 [8.11, 9.83] | 0.419 [0.385, 0.454] | 0.491 [0.433, 0.549] |
| hifi | oracle | D | 0.59 [0.39, 0.85] | 3.31 [2.81, 3.87] | 0.496 [0.461, 0.531] | 0.664 [0.607, 0.717] |
| hifi | design | L | 20.70 [19.43, 22.04] | 27.00 [25.55, 28.52] | 0.400 [0.366, 0.435] | 0.502 [0.444, 0.560] |
| hifi | design | D | 10.81 [9.90, 11.79] | 23.25 [21.90, 24.67] | 0.490 [0.455, 0.525] | 0.647 [0.589, 0.700] |
| hifi | design | D-own | 10.81 [9.90, 11.79] | 20.24 [18.98, 21.56] | 0.361 [0.328, 0.395] | 0.509 [0.451, 0.567] |

## Table 4: step recogniser ablation (critique #13): design feed with the step channel removed (voice only)

| Tier | Var | False ASKs/h with recogniser | False ASKs/h voice only | Missing recall with / without | Missing before-commit with / without | Order recall with / without |
|---|---|---|---|---|---|---|
| lofi | L | 33.90 [32.26, 35.60] | 45.47 [43.57, 47.43] | 0.484 / 0.498 | 0.403 / 0.413 | 0.359 / 0.378 |
| lofi | D | 31.35 [29.77, 32.98] | 45.39 [43.49, 47.35] | 0.647 / 0.650 | 0.498 / 0.502 | 0.490 / 0.494 |
| lofi | D-own | 25.38 [23.97, 26.86] | 35.16 [33.50, 36.89] | 0.505 / 0.509 | 0.498 / 0.502 | 0.361 / 0.363 |
| hifi | L | 27.00 [25.55, 28.52] | 45.47 [43.57, 47.43] | 0.491 / 0.498 | 0.410 / 0.413 | 0.348 / 0.378 |
| hifi | D | 23.25 [21.90, 24.67] | 45.39 [43.49, 47.35] | 0.647 / 0.650 | 0.502 / 0.502 | 0.490 / 0.494 |
| hifi | D-own | 20.24 [18.98, 21.56] | 35.16 [33.50, 36.89] | 0.509 / 0.509 | 0.502 / 0.502 | 0.361 / 0.363 |

## G4: partial order on real timelines

- Normal recordings whose executed order (performed steps by start time) differs from the canonical L order: 160 of 164 (0.976); error recordings: 215 of 220.
- Normal recordings that start a successor before a DAG predecessor starts (an inversion of a DAG edge): 16 of 164 (24 of 2546 edges); before a DAG predecessor ends (overlap): 84 of 164 (158 edges); exactly at its end: 63 edges. The task graphs therefore hold for start order on most normal recordings, but not for completion before the next start. These counts are conditional on the repeated-step rule (README.md, mapping), which cannot invert an edge between two occurrences of the same step.

| Tier | Feed | False ASKs/h, L | D | D-own | L - D per hour | L - D-own per hour | L - D false ASKs (normal) | Normal recordings with more false ASKs in L than D |
|---|---|---|---|---|---|---|---|---|
| lofi | oracle | 8.94 | 3.31 | 3.31 | 5.63 | 5.63 | 267 | 75 of 164 |
| lofi | design | 33.90 | 31.35 | 25.38 | 2.55 | 8.52 | 121 | 67 of 164 |
| hifi | oracle | 8.94 | 3.31 | 3.31 | 5.63 | 5.63 | 267 | 75 of 164 |
| hifi | design | 27.00 | 23.25 | 20.24 | 3.75 | 6.77 | 178 | 80 of 164 |

Learned order, held out by participant: per activity, a DAG-legal order closest to the mean relative position of each step (one heuristic), learned on the normal recordings of one half of the participants (odd vs even person_id) and evaluated on the other half only; 164 normal recordings (0 left out for a person_id conflict). Held-out recordings whose executed order differs from the learned order: 154 of 164; from the canonical order: 160 of 164.

| Tier | Feed | False ASKs/h, L canonical | L learned (held out) | D | D-own |
|---|---|---|---|---|---|
| lofi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] | 3.31 [2.81, 3.87] |
| lofi | design | 33.90 [32.26, 35.60] | 32.46 [30.86, 34.13] | 31.35 [29.77, 32.98] | 25.38 [23.97, 26.86] |
| hifi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] | 3.31 [2.81, 3.87] |
| hifi | design | 27.00 [25.55, 28.52] | 24.81 [23.41, 26.27] | 23.25 [21.90, 24.67] | 20.24 [18.98, 21.56] |

Reading (oracle): of the 5.63 false ASKs/h that the canonical linear order adds over the DAG-aware gate, 2.89 go away with a linear order learned from other participants, and 2.74 remain with this learned list. That is an upper bound on what the best single list would leave, not a floor: the list comes from one heuristic learned on half of the participants, and a better single list may exist. The DAG-aware gate removes all of it.

## Why the design feeds ask so often

On normal recordings, the time from a DAG predecessor's annotated end to its successor's start (2546 edges) has percentiles 10/25/50/75/90 = 0.2 / 2.9 / 24.4 / 120.9 / 325.7 s; 0.062 of edges overlap. A step whose only check is 'step' is confirmed only by a recognition, which the design reports after the step ends (perception.py, step-report timing). With the voice feed the successor's gate opens 0.8 s after its start (voice_latency_s, assistant/sim/model.yaml). Share of edges that leave time for the report before that gate opens: lofi 0.530 (delay 15.5 s + mean latency 3.48 s), times recall 0.433 = 0.229; hifi 0.517 (delay 20.4 s + mean latency 0.48 s), times recall 0.816 = 0.422. The delay is applied as a constant (the published average), so this share is a sharp threshold; a spread of delays would smooth it. The other gate checks find no positive evidence and ask, unless a spurious recognition happened to mark the predecessor seen. Table 4 shows the same from the other side: without the recogniser every gate asks, and recall does not fall.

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
- Variant D emulates a DAG-aware gate by listing steps in the order the person started them; with the design feed a missed voice 'next' lets the next announced start open the unannounced step's gate, chosen from the person's true order (an upper bound). D-own opens only the announced step's gate (a lower bound). A DAG-aware engine's design-feed false ASKs and recall lie between them: false ASKs/h lofi 25.38-31.35; hifi 20.24-23.25; Missing Step recall lofi 0.505-0.647; hifi 0.509-0.647. In both, the max_jump filter and sequence ALERTs read list positions (the person's start order).
- Kitchen noise is ASSUMED to be setting lab_bench (60 dBA). LoFi's ASR limit is 63.8 dBA (designs/lofi/params.yaml audio.asr_noise_dba); in a kitchen above it asr_ok falls to 0.5 (assistant/sim/model.yaml asr_ok_over_spec). At setting bsc (65 dBA) LoFi P(voice next) is 0.370 and the LoFi design rows become: D 25.80 [24.38, 27.29] false ASKs/h, Missing Step recall 0.558, before-commit 0.290; D-own 14.46 [13.40, 15.59] false ASKs/h, Missing Step recall 0.297, before-commit 0.290. HiFi's limit is 88 dBA.
- hifi step fp_per_min 0.064 is `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_step (UNVERIFIED)` x the program's step rate (`data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate (UNVERIFIED)`). The normal recordings here run 0.854 performed steps/min, at which the same per-step rate gives 0.157/min. The design value is used unchanged (no tuning on this corpus, critique #17).
- ASKs are counted as raised, not as heeded: the simulator's p_notice (0.8, assistant/sim/model.yaml) is not applied to recall here.
- One draw of the design feed per recording (seed above). No interval here covers the spread between seeds; Table 1b covers the spread between recordings and between participants.
