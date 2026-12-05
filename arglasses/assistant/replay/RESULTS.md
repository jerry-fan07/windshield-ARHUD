DRYRUN
# CaptainCook4D replay: the engine on real step timelines (unscored, not a measurement)

Generated 2026-12-05 by `python3 -m assistant.replay.captaincook --all --results <this file>` (seed 7). Corpus: https://github.com/CaptainCook4D/annotations at commit `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`, read from the cache outside the repository. Code state: git ee48086 (git archive copy) with this item's files overlaid (assistant/replay/, assistant/tests/test_replay_captaincook.py). Method, mapping and deviations from the item spec: `README.md` in this directory and the module docstring of `captaincook.py`. This is a replay of annotations through the engine, not a run of the glasses: no number here may be cited as `MEASURED:` (CYCLE.md, dry runs are not measurements), and nothing here is scored.

## Corpus as replayed

- 384 recordings (164 normal, 220 error; `is_error` in error_annotations.json), 94.48 h of video; normal recordings 47.44 h (metadata/video_information.csv `duration(sec)`).
- 24 task graphs, 358 inner nodes, 372 inner edges (edges from START and into END dropped).
- 5700 step entries; 287 not performed (start = end = -1); 17 unmapped (a repeat beyond the graph's count of that step, carrying 14 tags, all in error recordings: 0 in normal recordings); 0 with only one time negative.
- Mapping (global step id -> node by exact text of step_idx_description.json): 164 of 164 normal recordings and 370 of 384 in all map one entry to every node of their graph and nothing else.
- Participant ids: 19 recordings have a different person_id in video_information.csv and complete_step_annotations.json; they are left out of the participant split (G4 learned order only); 0 of them are normal recordings.

## Design feeds (read from designs/<tier>/params.yaml through assistant/sim/perception.py)

| Tier | P(voice next) = compliance x asr_ok | Step recall | Step fp/min | Report delay after step end (s) | Path latency (s, x U(0.8, 1.25)) |
|---|---|---|---|---|---|
| lofi | 0.718 | 0.433 | 0.100 | 15.5 | 3.476 |
| hifi | 0.718 | 0.816 | 0.064 | 20.4 | 0.479 |

- lofi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance`; asr_ok 0.97 (setting lab_bench, ASSUMED); recall `data/perception-channels.yaml#chan-step-vlm-zeroshot.recall`; fp_per_min `ASSUMED: not published for any VLM step recogniser (research/perception-channels.md F1); silent use only, trust_sequence false; replace with M25`; delay: ASSUMED: data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s as a stand-in (fallback: the record ai.channels.step.recall cites has no psr_delay_s, and no completion-to-report delay is published for a VLM step recogniser; STORM-PSR on IndustReal is the best-F1 published PSR recogniser; the same method reports 88.6 s on MECCANO). Replace with a design ai.channels.step.delay_s from a bench log.
- hifi: compliance `data/perception-channels.yaml#chan-voice-checklist-audit.compliance`; asr_ok 0.97 (setting lab_bench, ASSUMED); recall `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall`; fp_per_min `data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate`; delay: data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.psr_delay_s (the record ai.channels.step.recall cites).

## Table 1: both tiers x {oracle, design} x {L, D}

Normal recordings: 164 (47.44 h); every ASK or ALERT on them is false. Rates per hour of video, Garwood exact 95% bounds. Recall and before-commit per tagged step entry, Wilson 95% CIs; n counts every mapped tagged entry, including those no gate can see (no performed DAG successor, or an Order tag on a step not performed). Oracle: step_start at the annotated start, step_seen at the annotated end; it does not depend on the tier except through the policy, which is the same in both designs (trust_sequence false, ask_min_severity 2), so the oracle rows of the two tiers are identical.

| Tier | Feed | Var | False ASKs | False ASKs/h [95%] | ALERTs/h [95%] | Missing Step recall [95%] | Missing Step before-commit [95%] | Order recall [95%] | Order before-commit [95%] |
|---|---|---|---|---|---|---|---|---|---|
| lofi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.443 [0.409, 0.478] | 0.427 [0.393, 0.461] |
| lofi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.587 [0.553, 0.621] | 0.556 [0.521, 0.590] |
| lofi | design | L | 1608 | 33.90 [32.26, 35.60] | 0.00 [0.00, 0.08] | 0.495 [0.437, 0.553] | 0.410 [0.354, 0.468] | 0.629 [0.595, 0.662] | 0.399 [0.365, 0.433] |
| lofi | design | D | 1487 | 31.35 [29.77, 32.98] | 0.00 [0.00, 0.08] | 0.647 [0.589, 0.700] | 0.498 [0.440, 0.556] | 0.880 [0.855, 0.901] | 0.525 [0.490, 0.560] |
| hifi | oracle | L | 424 | 8.94 [8.11, 9.83] | 0.00 [0.00, 0.08] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.443 [0.409, 0.478] | 0.427 [0.393, 0.461] |
| hifi | oracle | D | 157 | 3.31 [2.81, 3.87] | 0.00 [0.00, 0.08] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.587 [0.553, 0.621] | 0.556 [0.521, 0.590] |
| hifi | design | L | 1281 | 27.00 [25.55, 28.52] | 0.00 [0.00, 0.08] | 0.498 [0.440, 0.556] | 0.413 [0.358, 0.472] | 0.566 [0.531, 0.600] | 0.389 [0.355, 0.423] |
| hifi | design | D | 1103 | 23.25 [21.90, 24.67] | 0.00 [0.00, 0.08] | 0.647 [0.589, 0.700] | 0.502 [0.444, 0.560] | 0.804 [0.775, 0.830] | 0.501 [0.466, 0.536] |

Denominators: Missing Step n = 283 (92 with no performed DAG successor, so no gate can ask; 2 unmapped and left out); Order n = 790 (0 on a step not performed; 4 unmapped and left out). Alerts about a tagged step that fired before the error showed in the structure are refused (they cannot have seen it): lofi/oracle/L 50 Missing, 402 Order; lofi/oracle/D 0 Missing, 0 Order; lofi/design/L 42 Missing, 397 Order; lofi/design/D 0 Missing, 0 Order; hifi/design/L 41 Missing, 384 Order; hifi/design/D 0 Missing, 0 Order.

Error recordings (220): ASKs and ALERTs per hour, and the share of them that match a Missing Step or Order tag of that recording by the rule above (the rest point at steps with no such tag: a legal overlap, a late recognition, or an error of another class).

| Tier | Feed | Var | ASKs + ALERTs per hour (error recordings) | Share matching a Missing Step or Order tag |
|---|---|---|---|---|
| lofi | oracle | L | 22.59 | 0.456 |
| lofi | oracle | D | 13.45 | 0.761 |
| lofi | design | L | 48.06 | 0.329 |
| lofi | design | D | 42.00 | 0.433 |
| hifi | oracle | L | 22.59 | 0.456 |
| hifi | oracle | D | 13.45 | 0.761 |
| hifi | design | L | 40.83 | 0.332 |
| hifi | design | D | 33.46 | 0.442 |

## Table 2: oracle with step_seen at the annotated start (sensitivity of the gate semantics)

| Var | False ASKs | False ASKs/h [95%] | Missing Step recall | Missing Step before-commit | Order recall | Order before-commit |
|---|---|---|---|---|---|---|
| L | 309 | 6.51 [5.81, 7.28] | 0.491 [0.433, 0.549] | 0.491 [0.433, 0.549] | 0.409 [0.375, 0.444] | 0.409 [0.375, 0.444] |
| D | 24 | 0.51 [0.32, 0.75] | 0.664 [0.607, 0.717] | 0.664 [0.607, 0.717] | 0.520 [0.485, 0.555] | 0.520 [0.485, 0.555] |

## Table 3: trust_sequence on (both designs have it off; sequence ALERT load on real timelines)

| Tier | Feed | Var | False ALERTs/h [95%] | False ASKs/h [95%] | Order recall | Missing Step recall |
|---|---|---|---|---|---|---|
| lofi | oracle | L | 16.13 [15.00, 17.31] | 8.94 [8.11, 9.83] | 0.492 [0.458, 0.527] | 0.491 [0.433, 0.549] |
| lofi | oracle | D | 0.59 [0.39, 0.85] | 3.31 [2.81, 3.87] | 0.613 [0.578, 0.646] | 0.664 [0.607, 0.717] |
| lofi | design | L | 29.01 [27.49, 30.58] | 33.90 [32.26, 35.60] | 0.756 [0.725, 0.784] | 0.530 [0.472, 0.587] |
| lofi | design | D | 25.23 [23.82, 26.70] | 31.35 [29.77, 32.98] | 0.942 [0.923, 0.956] | 0.647 [0.589, 0.700] |
| hifi | oracle | L | 16.13 [15.00, 17.31] | 8.94 [8.11, 9.83] | 0.492 [0.458, 0.527] | 0.491 [0.433, 0.549] |
| hifi | oracle | D | 0.59 [0.39, 0.85] | 3.31 [2.81, 3.87] | 0.613 [0.578, 0.646] | 0.664 [0.607, 0.717] |
| hifi | design | L | 20.70 [19.43, 22.04] | 27.00 [25.55, 28.52] | 0.667 [0.633, 0.699] | 0.512 [0.454, 0.570] |
| hifi | design | D | 10.81 [9.90, 11.79] | 23.25 [21.90, 24.67] | 0.851 [0.824, 0.874] | 0.647 [0.589, 0.700] |

## Table 4: step recogniser ablation (critique #13): design feed with the step channel removed (voice only)

| Tier | Var | False ASKs/h with recogniser | False ASKs/h voice only | Missing recall with / without | Missing before-commit with / without | Order recall with / without |
|---|---|---|---|---|---|---|
| lofi | L | 33.90 [32.26, 35.60] | 45.47 [43.57, 47.43] | 0.495 / 0.498 | 0.410 / 0.413 | 0.629 / 0.694 |
| lofi | D | 31.35 [29.77, 32.98] | 45.39 [43.49, 47.35] | 0.647 / 0.650 | 0.498 / 0.502 | 0.880 / 0.957 |
| hifi | L | 27.00 [25.55, 28.52] | 45.47 [43.57, 47.43] | 0.498 / 0.498 | 0.413 / 0.413 | 0.566 / 0.694 |
| hifi | D | 23.25 [21.90, 24.67] | 45.39 [43.49, 47.35] | 0.647 / 0.650 | 0.502 / 0.502 | 0.804 / 0.957 |

## G4: partial order on real timelines

- Normal recordings whose executed order (performed steps by start time) differs from the canonical L order: 160 of 164 (0.976); error recordings: 215 of 220.
- Normal recordings that start a successor before a DAG predecessor starts (an inversion of a DAG edge): 16 of 164 (24 of 2546 edges); before a DAG predecessor ends (overlap): 84 of 164 (158 edges). The task graphs therefore hold for start order on most normal recordings, but not for completion before the next start.

| Tier | Feed | False ASKs/h, L | False ASKs/h, D | L - D per hour | L - D false ASKs (normal) | Normal recordings with more false ASKs in L |
|---|---|---|---|---|---|---|
| lofi | oracle | 8.94 | 3.31 | 5.63 | 267 | 75 of 164 |
| lofi | design | 33.90 | 31.35 | 2.55 | 121 | 67 of 164 |
| hifi | oracle | 8.94 | 3.31 | 5.63 | 267 | 75 of 164 |
| hifi | design | 27.00 | 23.25 | 3.75 | 178 | 80 of 164 |

Learned order, held out by participant: per activity, a DAG-legal order closest to the mean relative position of each step, learned on the normal recordings of one half of the participants (odd vs even person_id) and evaluated on the other half only; 164 normal recordings (0 left out for a person_id conflict). Held-out recordings whose executed order differs from the learned order: 154 of 164; from the canonical order: 160 of 164.

| Tier | Feed | False ASKs/h, L canonical | L learned (held out) | D |
|---|---|---|---|---|
| lofi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] |
| lofi | design | 33.90 [32.26, 35.60] | 32.46 [30.86, 34.13] | 31.35 [29.77, 32.98] |
| hifi | oracle | 8.94 [8.11, 9.83] | 6.05 [5.37, 6.79] | 3.31 [2.81, 3.87] |
| hifi | design | 27.00 [25.55, 28.52] | 24.81 [23.41, 26.27] | 23.25 [21.90, 24.67] |

Reading (oracle): of the 5.63 false ASKs/h that the canonical linear order adds over the DAG-aware gate, 2.89 go away with a linear order learned from other participants, and 2.74 remain: the cost of writing a partial order as any single list. Only the DAG-aware gate removes it.

## Why the design feeds ask so often

On normal recordings, the time from a DAG predecessor's annotated end to its successor's start (2546 edges) has percentiles 10/25/50/75/90 = 0.2 / 2.9 / 24.4 / 120.9 / 325.7 s; 0.062 of edges overlap. A step whose only check is 'step' is confirmed only by a recognition, which the design reports after the step ends (perception.py, step-report timing). Share of edges that leave time for that report before the successor's gate opens: lofi 0.523 (delay 15.5 s + mean latency 3.48 s), times recall 0.433 = 0.227; hifi 0.514 (delay 20.4 s + mean latency 0.48 s), times recall 0.816 = 0.419. The other gate checks find no positive evidence and ask, unless a spurious recognition happened to mark the predecessor seen. Table 4 shows the same from the other side: without the recogniser every gate asks, and recall does not fall.

## Error tags: what the structure can see

| Tag | Tags | Engine view | Gate-visible (mapped, with a performed successor or a performed tagged step) |
|---|---|---|---|
| Preparation Error | 410 | not visible to structure | - |
| Measurement Error | 331 | not visible to structure | - |
| Order Error | 795 | wrong_order | 791 (419 invert a DAG edge at the step) |
| Timing Error | 177 | not visible to structure | - |
| Technique Error | 502 | not visible to structure | - |
| Temperature Error | 66 | not visible to structure | - |
| Missing Step | 285 | omission | 191 |
| Other | 8 | not visible to structure | - |

Visible share: 1080 of 2574 tags = 0.420 are Missing Step or Order Error, the two classes a task-graph replay can see. The other 1494 (0.580) need a value, timer, object or technique check that a recipe graph does not carry (data/error-base-rates.yaml#mix-captaincook4d-error-tags gives the same counts). Shares, not rates: the errors were induced by protocol.

## The 3.3 false ASKs/h anchor

The item spec quotes about 3.3 false ASKs/h from a crude planner prototype (oracle feed, DAG-predecessor gates; its code was not kept). This replay gives 3.31 [2.81, 3.87] for the DAG-aware variant when a predecessor counts as seen at its annotated end, 0.51 [0.32, 0.75] when it counts as seen at its start, and 8.94 [8.11, 9.83] for the linear variant (seen at end). The anchor lies inside the 95% interval of: DAG-aware, seen at end. The prototype's figure is therefore reproduced by a DAG-predecessor gate that counts a predecessor as done only once its annotated end has passed. The gate semantics decide the number: 84 of 164 normal recordings start a step before a DAG predecessor has ended, but only 16 start it before the predecessor started. Other differences the prototype may have had: hours from the annotated span instead of the video length (47.44 h of video vs 46.61 h to the last annotated end), or step ids used as node ids (README.md, mapping).

## Caveats

- Unscored. No row of eval/ moves, and no parameter was tuned on this corpus; the learned order is evaluated held out by participant only.
- Cooking, not bench or hangar work: CaptainCook4D recipes have no object, value, well, count or detail checks here, so the only positive evidence for a step is a step recognition. The simulator's procedures gate on checks read from the work; these numbers isolate the step-and-voice path.
- Variant D emulates a DAG-aware gate by listing steps in the order the person started them. With the design feed, a missed voice 'next' lets the next announced start open the gate of the unannounced step as well, which a DAG-aware engine without that knowledge could not do (README.md).
- ASKs are counted as raised, not as heeded: the simulator's p_notice (0.8, assistant/sim/model.yaml) is not applied to recall here.
- One draw of the design feed per recording (seed above). The intervals cover the sampling of recordings and tags, not the spread between seeds.
