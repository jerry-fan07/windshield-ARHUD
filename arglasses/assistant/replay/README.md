# Replays on real procedure timelines (unscored evidence)

`captaincook.py` runs the engine (`assistant/engine.py`, unchanged) on the real step timelines and task graphs of
CaptainCook4D. It gives the program its first numbers from real human step timings: 164 normal and 220 error
recordings of people cooking 24 recipes. Results are in [`RESULTS.md`](RESULTS.md). That file is generated and
starts with the line `DRYRUN`.

The output is **unscored**. It is evidence for P4a (a scored real set) and for the critique #13 step-recogniser
ablation. No row of `eval/` moves. No number here may be cited as `MEASURED:` (CYCLE.md: dry runs are not
measurements). No parameter is tuned on this corpus (critique #17). The one learned quantity is a linear order used
in the G4 comparison. It is learned on half of the participants and reported only on the other half.

```
cd arglasses
python3 -m assistant.replay.captaincook --fetch                     # clone the annotations into the cache (once)
python3 -m assistant.replay.captaincook --tier lofi --feed oracle --variant D
python3 -m assistant.replay.captaincook --tier hifi --feed design --variant L [--no-step] [--seed 7]
python3 -m assistant.replay.captaincook --feed oracle --variant D --seen-at start
python3 -m assistant.replay.captaincook --all --results assistant/replay/RESULTS.md
```

## Corpus, licence and cache

| | |
|---|---|
| Source | https://github.com/CaptainCook4D/annotations |
| Commit replayed | `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`, committed 2024-08-06. A `git clone --depth 1` on 2026-12-05 returned it as HEAD. `RESULTS.md` records the commit it read and flags any other. |
| `annotation_json/error_annotations.json` | 2,031,765 bytes, sha256 `52a9c304a32bb7f01aebe0b9c28ed5b93ad291487ee4b15f6c057023e6cacc53`. This is the file behind `data/error-base-rates.yaml#mix-captaincook4d-error-tags`. |
| Licence | **CONFLICT.** The repo's `LICENSE` file is MIT ("Copyright (c) 2023 Error-Dataset"); its `README.md` says "Our dataset is licensed under the Apache license 2.0". Both were read in the clone on 2026-12-05. Both allow this use: an internal, unscored replay that redistributes no corpus file. |
| Cache | `$ARGLASSES_CACHE/captaincook4d`, or `~/.cache/arglasses/captaincook4d` when `ARGLASSES_CACHE` is unset. Always outside the repository. |

Data handling:

- The clone is untrusted data. The module parses JSON and CSV with `json` and `csv` and does nothing else with it.
- `subprocess` runs only `git clone` and `git rev-parse`. Nothing in the cache is imported, executed or written.
  `test_nothing_is_imported_or_executed_from_the_corpus_path` checks the imports with `ast` and greps for
  `importlib`, `runpy`, `sys.path`, `exec` and `eval`.
- No corpus file is committed. `test_no_corpus_file_is_kept_in_the_package` checks that this package holds no
  `.json` or `.csv` file.

Files read:

- `annotation_json/error_annotations.json`: the timelines and error tags.
- `annotation_json/step_idx_description.json`: the canonical text of each global step id.
- `annotation_csv/activity_idx_step_idx.csv`: activity names and each activity's step ids.
- `task_graphs/*.json`: the 24 graphs.
- `metadata/video_information.csv`: recording duration and person_id.
- `annotation_json/complete_step_annotations.json`: used only to cross-check person_id.

## How the corpus maps onto the engine

**Fields and encoding.** All checked in the clone on 2026-12-05.

- `error_annotations.json` is a list of 384 recordings with `recording_id`, `activity_id`, `is_error` and
  `step_annotations`. `is_error` is true for 220 and false for 164. The paper's Table 17 says 211 and 173, a CONFLICT
  already recorded in the data record.
- Each step entry has `step_id`, `description`, `start_time` and `end_time`. Two keys are optional: `errors` (a list
  of `{tag, description}`) and `modified_description`.
- The tag strings are exact: `Order Error`, `Missing Step`, `Measurement Error`, and so on (`error_category_idx.json`).
  The short names in the item spec ("Order", "Measurement") would not match them.
- Times are seconds from the start of the video. The repo does not state the unit. The derivation: in every
  recording, the largest `end_time` is 0.665 to 1.000 of `video_information.csv` `duration(sec)` (median 0.990).
- A step not performed has `start_time = end_time = -1`. There are 287 such entries. 281 carry only the tag
  `Missing Step`. The other 6 have no tag; all six are Zoodles step 195, "Top with more parmesan if desired"
  (recording 18_19 is normal). That step's only DAG successor is END, so no gate asks about it.

**Step ids are not graph node ids (deviation from the item spec).** The spec says to "map by ids ... annotation step
ids are graph node ids". That holds only for activity 1 (Microwave Egg Sandwich). Everywhere else `step_id` is a
global index (1-352), and graph node ids are local to each graph (0 to N+1).

The replay therefore maps by an id table built once per activity:

1. Look up the global step id's canonical text in `step_idx_description.json`.
2. Take the graph node whose text is exactly equal to it, in that activity's graph.

This is an exact join on the corpus's own id-to-text table. It is never a fuzzy or text-overlap match, and it never
uses an entry's own `description`: 7 entries in 5 recordings carry a description that differs from their id's text
(1_36, 1_136, 2_26, 17_49, 25_42).

The recipe repeats four steps: activity 2 ids 18 and 20, activity 10 id 102, activity 20 id 207. Each of these ids
matches 2-3 nodes. In a recording, the k-th occurrence by start time maps to the k-th of those nodes in canonical
order (`test_repeated_step_maps_kth_occurrence_to_kth_node_in_topological_order`). An occurrence beyond the graph's
count is left unmapped and counted: 17 entries carrying 14 tags, all in error recordings.

With this rule, all 164 normal recordings and 370 of 384 overall map exactly one entry to every node of their graph
(`RESULTS.md`, corpus section).

The planner probe's "18 of 384" is the id-equality result. Treating `step_id` as a node id lines up every entry
(node exists and has the id's text) in exactly 18 recordings, all 18 recordings of activity 1 (recount 2026-12-05).
The scout reported 16 for the same check.

**Graphs.** Each file is `{steps: {node: text}, edges: [[pred, succ]]}`. Node 0 is START. END is found by its text,
not as `len - 1`, because three graphs skip an id. The replay drops START and END and keeps 358 inner nodes and 372
inner edges.

**Procedure.** One in-memory `assistant.procedure.Procedure` per activity. No YAML is written and `procedure.py` is
not edited.

- One step per inner node, with the node text as its name.
- No check dict, so `checks() == ["step"]`: only a step recognition is positive evidence.
- `verify` = the node's inner DAG predecessors.
- One `omission` error mode per step with severity 3, because the corpus gives no severity.
- Setting `lab_bench`. ASSUMED: no noise level is published for the kitchens; only the voice channel reads it.
- `dur_s` and `rate` are unused, set to 0.
- `procedure.validate` runs on the canonical procedure.

**Variant L (linear).** The corpus has no recipe order:

- `activity_step_description.csv` concatenates every recording's step list.
- Ascending `step_id` breaks 3-14 DAG edges in every activity (recount 2026-12-05).

L therefore uses the step-id order made DAG-legal: Kahn's algorithm with the smallest global step id first. This
is the "step_idx order" of the spec as close as the DAG allows, and it is a stand-in for how an author would write the
procedure as one list. `RESULTS.md` also reports a held-out learned order (see G4).

**Variant D (DAG-aware).** The same steps, `verify` lists and severities as L. For each recording, the steps are
listed in the order the person started them (by start time, ties broken by canonical position), followed by the
steps not performed.

The engine opens gates by list index. With this list, each `step_start` opens exactly the started step's own gate
against its DAG predecessors. That is the "gates against predecessors, not list index" of gap G4
(`assistant/procedures/real/README.md`), emulated without touching the engine.

When a person breaks the DAG, a `verify` entry can name a later list entry. That is the case the gate exists to
catch, so `validate` is not run on these per-recording lists.

Limit: with the design feed, a missed voice "next" lets the next announced start also open the gate of the
unannounced step. A truly DAG-aware engine would not know that step had started.

## Feeds

- **Oracle** (`--feed oracle`).
  - `step_start` at each annotated start.
  - `step_seen` at the annotated end (default), or at the start (`--seen-at start`, a sensitivity).
  - At equal times, a completion report is read before a start.
- **Design** (`--feed design`). Per tier, from `designs/<tier>/params.yaml`, through `assistant/sim/perception.py`
  used read-only (`Perception`, `step_delay`, `VOICE_LATENCY_S`, `poisson_quantile`):
  - A voice "next" at each performed step's start, with p = `voice.compliance` x `asr_ok`, after `voice_latency_s`.
  - The step recogniser reports a performed step with p = `step.recall`, at end + `step_delay()` + path latency.
    LoFi: recall 0.433, delay 15.5 s, which is the ASSUMED STORM-PSR stand-in that `step_delay()` names. HiFi: recall
    0.816, delay 20.4 s.
  - Spurious recognitions at `step.fp_per_min` over the video's duration.
  - Steps not performed get no voice "next". The simulator says "next" for an omitted step, because there the UI
    moves on. A real timeline gives no moment for it.
  - Spurious recognitions name a step within 2 of the step in progress (the latest started). `perception.py` assumes
    contiguous steps, but real timelines have gaps and overlaps.
  - One generator per recording, seeded from `(seed, crc32(recording id))`. Each step always takes three draws, so
    both variants, both tiers and the no-recogniser ablation share random numbers.
  - The step channel's `delay_s`, recall and fp_per_min sources are printed in `RESULTS.md`.

The engine policy is the tier's own (`assistant.sim.run.policy_for`): `trust_sequence` off and `ask_min_severity` 2
in both designs. Table 3 of `RESULTS.md` turns `trust_sequence` on as a sensitivity.

## Scoring

- **Normal recordings.** Every ASK and ALERT is false. Rates are per hour of video (47.44 h), with Garwood exact 95%
  bounds.
- **Which tag an alert catches.** Error tags map to what structure can see: `Missing Step` -> omission,
  `Order Error` -> wrong_order. Measurement, Timing, Temperature, Preparation, Technique and Other are "not visible to
  structure". The visible share is 1,080 of 2,574 tags = 0.420.
  - A `Missing Step` tag is caught by an ASK or ALERT about its step.
  - An `Order Error` tag is caught by an ASK or ALERT about its step, an ASK at its step's gate, or a sequence ALERT
    triggered by its step.
- **When a catch counts.** The alert must fire at or after the moment the error shows in the structure:
  - Missing Step: the first start of a performed DAG successor.
  - Order Error: the earliest start that inverts a DAG edge at the tagged step, else the step's own start.

  An earlier alert cannot have seen the error. It is counted as refused, as in `assistant/sim/run.py`.
- **Before commit.** By that moment plus `commit_grace` (`assistant/sim/trace.py`, ASSUMED: a quarter of the step,
  at most 5 s) of the step starting then.
- **Recall unit.** One tagged step entry: 283 Missing Step and 790 Order entries. 92 Missing Step tags have no
  performed DAG successor, because the recording stopped or skipped the whole branch. They stay in the denominator
  as misses.
- **CIs.** Wilson 95%.
- **ASKs count as raised, not as heeded.** The simulator's `p_notice` is not applied.

## What the replay shows (numbers from `RESULTS.md`; DRYRUN, unscored)

- **The 3.3/h anchor is reproduced.**
  - The DAG-aware gate on the oracle feed gives 3.31 false ASKs/h [2.81, 3.87] on the 164 normal recordings.
  - That holds when a predecessor counts as done at its annotated end.
  - It falls to 0.51/h when a predecessor counts as done at its start.
  - The difference is overlap: 84 of 164 normal recordings start a step before a DAG predecessor has ended, but only
    16 start it before the predecessor started.
- **G4 costs about 5.6 false ASKs/h on the oracle feed.**
  - 160 of 164 normal recordings run in an order other than the canonical list.
  - Linear L gives 8.94/h against 3.31/h for D.
  - A linear order learned from the other half of the participants removes 2.89/h of that. The remaining 2.74/h is
    the cost of writing any partial order as a single list.
  - L also lowers recall (oracle Missing Step 0.491 vs 0.664, Order 0.443 vs 0.587), because gates opened early ask
    before the error exists.
- **On the design feeds the gates ask far too often.**
  - False ASKs/h: LoFi 33.9 (L) and 31.3 (D); HiFi 27.0 (L) and 23.3 (D).
  - R-AI-7 targets 10 and 5 asks/h in all (`requirements/requirements.yaml`).
  - The recogniser reports a step 15.5-20.4 s after it ends. Only about half of real predecessor-successor gaps are
    that long, so with recall 0.433 / 0.816 about 0.23 / 0.42 of predecessors are confirmed by the time their
    successor starts. Every other gate check asks.
- **Critique #13 ablation (Table 4).** Removing the step recogniser raises false ASKs to 45.4/h and does not lower
  recall. On step-only checks the recogniser's whole value is fewer false ASKs: about 14/h (LoFi) and 22/h (HiFi) on
  variant D. It adds no catches.
- **Precision.** Under the design feeds, 0.43-0.44 of the ASKs and ALERTs on error recordings in variant D point at a
  Missing Step or Order tag; the oracle D figure is 0.76.

## Open questions and limits

- Kitchens, not benches or hangars. The recipe graphs carry no object, value or count checks, so these numbers
  isolate the step-and-voice path. The program's procedures gate mostly on checks read from the work.
- The 92 Missing Step tags with no performed successor can only be seen by an end-of-session check. Gap G18 in
  `assistant/procedures/real/README.md` proposes a session-end trigger for gates.
- Both designs' recogniser delays come from IndustReal assembly (15.5 s STORM-PSR stand-in for LoFi, 20.4 s for
  HiFi). No delay is published for a VLM step recogniser, or for cooking.
- The planner's 3.3/h prototype was not kept. Its match with the seen-at-end D variant is a reproduction of the
  number, not of the code.
- Person ids differ between `video_information.csv` and `complete_step_annotations.json` for 19 recordings, all of
  them error recordings. They are left out of the participant split; the split covers all 164 normal recordings.

## Other corpora for a second replay (scout answer, 2026-12-05; not replayed here)

| Corpus | Licence | Annotations | Error / normal | Fit |
|---|---|---|---|---|
| EgoPER (CVPR 2024) | none published (no LICENSE at repo commit 7740723; UNVERIFIED for the project page) | one `annotation.json` by e-mail request, OneDrive link valid 2 weeks; segments `{time_stamp [s], action, action_type}`; task graphs in `eval_utils.py` | 173 / 213 videos (`data/error-base-rates.yaml#mix-egoper-error-counts`) | best structural match; gated, no licence |
| IndustReal (WACV 2024) | Apache-2.0 (repo `license.txt`) | data.4tu.nl (DOI 10.4121/b008dd74-020d-4ea4-a8ba-7bb60769d224, not reachable from this sandbox); `PSR_labels*.csv` give step completions at 10 fps, no task-graph file | 35 / 49 recordings (49 derived) | closest to maintenance; completion events only |
| HoloAssist (ICCV 2023) | CDLA-Permissive-2.0 | 111 MB JSON on hl2data.z5.web.core.windows.net (refused by the proxy); open-vocabulary coarse steps, mistakes on fine actions | per-session counts not published | needs a hand-built step list |
| Assembly101 mistakes | CC BY-NC 4.0 | 328 CSVs on GitHub; frame numbers (30 fps, UNVERIFIED for the mistake files), no missing-step class, no graph | 190 / 138 sequences (recount) | non-commercial; no omission label |
| EgoOops (ICCVW 2025) | CC BY-SA 4.0 | GitHub `Y-Haneji/EgoOops-annotations`, `meta/metadata.json` segments in seconds, linear instructions, no DAG | 30 / 20 videos (recount) | open and cloneable; small |

Hosts that would verify the rest: `data.4tu.nl` (IndustReal labels and licence), `hl2data.z5.web.core.windows.net`
(HoloAssist labels) and `data.bris.ac.uk` (EPIC-Tent).
