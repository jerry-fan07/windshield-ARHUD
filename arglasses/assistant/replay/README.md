# Replays on real procedure timelines (unscored evidence)

`captaincook.py` runs the engine (`assistant/engine.py`, unchanged) on the real step timelines and task graphs of
CaptainCook4D. It gives the program its first numbers from real human step timings: 164 normal and 220 error
recordings of people cooking 24 recipes. Results are in [`RESULTS.md`](RESULTS.md). That file is generated and
starts with the line `DRYRUN`.

The output is **unscored**. It is evidence for P4a (a scored real set) and for the critique #13 step-recogniser
ablation, and since cycle 4 it computes the P16 value for R-AI-7 (below), which stays unscored until the P16-2 switch.
No score, claimed score or evidence figure moves. No number here may be cited as `MEASURED:` (CYCLE.md: dry runs are
not measurements). No parameter is tuned on this corpus (critique #17, P16 item 7). The one learned quantity is a
linear order used in the G4 comparison. It is learned on half of the participants and reported only on the other half.

```
cd arglasses
python3 -m assistant.replay.captaincook --fetch                     # clone the annotations into the cache (once)
python3 -m assistant.replay.captaincook --score-json --tier lofi    # P16 value -> $ARGLASSES_OUT/replay_lofi.json
python3 -m assistant.replay.captaincook --tier lofi --feed oracle --variant D
python3 -m assistant.replay.captaincook --tier hifi --feed design --variant D-own [--no-step] [--seed 7]
python3 -m assistant.replay.captaincook --feed oracle --variant D --seen-at start   # or --tie start
python3 -m assistant.replay.captaincook --all --results assistant/replay/RESULTS.md
```

**Regenerate `RESULTS.md` after any change to a design's `ai.*`, `audio.asr_noise_dba` or `latency.*` values.** The
design rows read `designs/<tier>/params.yaml` at the code state the file's header records. The header's first line
is `DRYRUN`; it then names the code state (git commit and a dirty flag, from `git rev-parse` and `git status
--porcelain` on `arglasses/`) and the corpus commit, with the result of the manifest check. `--code-state` text is
recorded alone only where there is no git checkout (a `git archive` snapshot); inside a checkout it is appended as a
note and never replaces the git state. The committed file was generated on 2026-12-05 on a private `git archive` of HEAD
`1eccb8a` (designs, assistant, calc and requirements equal to the judge's `8c8aeea`) with only this item's files
overlaid, so it carries the cycle-3 design changes (B-81 part; "Design-row changes since `ee48086`" below). The
results writer refuses a corpus that fails the pin or the manifest unless `--allow-other-commit` is given, and then
the header says so.

## P16: the R-AI-7 replay value (cycle 4; unscored until the switch)

The rule is `cycles/c004/rule-review/P16.md` (adopted with modifications, 2026-12-05). This module builds its items 1
and 2.

**The value (item 1).**

```
replay_asks_per_hour[tier] = max over f in {the design's ai.channels.step.fp_per_min, 0} of (A_f / S) x R
```

- **A_f** is the number of ASKs on the 164 normal recordings. Every ASK there is false, so A_f counts all ASKs, as
  R-AI-7 does. The run uses the design feed, variant D, seed 7 and corpus commit `a8a920a`. Every input comes from
  `designs/<tier>/params.yaml` except `ai.channels.step.fp_per_min`, which is set to f. The f = 0 run is there because
  spurious recognitions confirm steps (cycle-3 issue 2), so today a noisier recogniser can only lower A.
- **S** is the number of performed (timed, mapped) steps on those recordings: 2,432.
- **R** is the program's step rate: steps / sum over steps of mean `dur_s` ((lo + hi) / 2) x 3600, over
  `assistant.procedure.load_all()`, the procedures a scored simulator pass loads. It is computed at run time:
  20.78/h today (66 steps, 11,432.5 s). It reads only procedure files, which P3 already covers.
- D-own and the raw cooking false ASKs/h are printed and never scored.

**The command (item 2).**
`python3 -m assistant.replay.captaincook --score-json --tier <t>` writes `$ARGLASSES_OUT/replay_<t>.json` (`eval/`
when `ARGLASSES_OUT` is unset). The first line is `DRYRUN`; the rest is JSON:

- `replay_asks_per_hour` and `interval_95`: the participant-bootstrap 95% interval of the value (4,000 draws, seed 7;
  participants are resampled with all their recordings, and each draw takes the max over f of the resampled sums);
- `A` (A_f for both runs), `binding_f`, `S`, `R`, `R_steps`, `R_seconds`, `R_procedures`;
- `false_asks_per_hour_unscored`: D and D-own at both f, per hour of video, never scored;
- `missing_step_before_commit`: variant D at both f, n 283 (for the paired guard of item 8);
- the design inputs read, the corpus commit, the manifest's sha256, the code state and `scorecard_line`;
- `design.params_raw_sha256`, the design's fingerprint: sha256 of `json.dumps(params.raw, sort_keys=True,
  separators=(",", ":"), default=str)` (`design_fingerprint`), for the scorecard line's staleness check;
- `design.delay_rule` and `design.delay_src`: which rule of `perception.step_delay()` set the step report delay and
  its source (see "Step report delay" below).

Feed, variant and seed are fixed by the rule: `--score-json` refuses any `--seed` other than 7 (and removes an earlier
`replay_<t>.json`, as for every refusal) and ignores `--feed` and `--variant`.

**Fail closed.** Any existing `replay_<t>.json` is removed first. The command then exits non-zero and writes no file
if:

- `--seed` is not 7;
- the cache is missing;
- the cache's HEAD (`git rev-parse HEAD`) is not `CORPUS_COMMIT`;
- any file `load_corpus` parses differs from its sha256 in `corpus_manifest.json`, or a file is parsed that the
  manifest does not list, or a listed file is not parsed. The hash is taken of the bytes that are parsed, in the same
  read;
- a design key the replay reads is missing or null: `ai.channels.voice.compliance`, `ai.channels.step.recall`,
  `ai.channels.step.fp_per_min`, `ai.channels.step.path`, `audio.asr_noise_dba`, `ai.policy.trust_sequence`,
  `ai.policy.ask_min_severity`, `ai.policy.cue_min_severity`, and `latency.<step path>` (`DESIGN_KEYS`). Without
  this check the replay would fall back silently: `Perception` treats a missing voice or step channel as absent, and
  `policy_for` uses the engine's defaults.

**Step report delay.** `ai.channels.step.delay_s` is not in `DESIGN_KEYS`. `perception.step_delay()` resolves a
missing one through the record `ai.channels.step.recall` cites (its rule ii), else through the ASSUMED STORM-PSR
stand-in `FALLBACK_STEP_DELAY_REF` (rule iii, 15.5 s,
`data/perception-channels.yaml#chan-step-ondevice-stormpsr.psr_delay_s`), as the scored simulator does. LoFi at HEAD
`1eccb8a` takes rule iii, because its recall record `chan-step-vlm-zeroshot` has no `psr_delay_s`. That delay is the
one input of the LoFi value not read from `designs/lofi/params.yaml` besides f, and the judge's 13.89/h includes it.
`replay_<t>.json` names the rule in `design.delay_rule` and the source in `design.delay_src`. Whether item 2's "a
design key the replay reads is missing" covers a rule-iii delay is an open question for the judge (Open questions
below); the key cannot be required this cycle without refusing LoFi at HEAD.

**`corpus_manifest.json`** holds the sha256 of the 29 files `load_corpus` parses at `a8a920a` (24 task graphs and
five annotation and metadata files). It was generated on 2026-12-05 from a clean clone (`git status` empty), checked
with `sha256sum -c`, and its `error_annotations.json` hash equals the one recorded in cycle 3 (table below). It holds
hashes only, no corpus content.

**Scorecard line (item 3).** Until the switch the scorer prints, under R-AI-7,
`CaptainCook4D replay (DRYRUN, unscored): <value>/h [<lo>, <hi>]` from `replay_<t>.json`, or `replay not run`. The
line is the integrator's patch to `eval/score.py` (the item report `cycles/c004/replay-r-ai-7.md` gives it). It
prints `replay not run` when the file is missing, does not start with `DRYRUN`, names another tier, or carries a
`design.params_raw_sha256` other than the current design's, so a file computed on an earlier design is never printed
as current. Run `--score-json` for both tiers after the simulator and before `eval.score`; the file does not
fingerprint code (engine, perception, procedures), so rerun it at every integration. The scorer never reads
`RESULTS.md`: `test_p16_the_scorer_never_reads_results_md` checks the string constants of the code in `eval/*.py`
and `calc/*.py` (test modules and docstrings excluded).

**Values on 2026-12-05** (HEAD `1eccb8a` designs, which equal the judge's `8c8aeea`; DRYRUN, unscored):

| Tier | Value | Participant bootstrap 95% | A at design f | A at f = 0 | S | R | False ASKs/h D, design f / 0 | D-own, design f / 0 | Missing Step before-commit, D, design f / 0 |
|---|---|---|---|---|---|---|---|---|---|
| LoFi | 13.89/h | [13.38, 14.32] | 433 (f 1.96) | 1,625 | 2,432 | 20.78/h | 9.13 / 34.26 | 7.78 / 27.70 | 0.477 / 0.502 |
| HiFi | 11.50/h | [11.07, 11.89] | 1,277 (f 0.064) | 1,346 | 2,432 | 20.78/h | 26.92 / 28.37 | 26.06 / 27.49 | 0.611 / 0.615 |

They reproduce the judge's run. The f = 0 run binds in both tiers.

**Rule inputs (item 6).** CYCLE.md Rule 3(4)'s audit path list covers `assistant/replay/` and `assistant/engine.py`.
`CORPUS_COMMIT`, the manifest, `SEED`, `SETTING`, `SEVERITY`, the tie and seen-at rules, the false-ASK definition and
the item-1 formula are rule inputs. Changing one needs a Rule-changes entry with private before/after values for both
tiers: the simulator per Rule 3(1), plus the replay value and Missing Step before-commit. `SETTING` stays
`ASSUMED: replace with a dBA record of a domestic kitchen with the range hood on`.

**Never tune to the 384 recordings (item 7).** Do not choose a design or engine value from this replay's output: not
a deferral bound, a threshold or a policy field. A change aimed at the replay set is a refuted claim. A value whose
choice used replay output is refused unless:

- its src is a non-corpus source; or
- it was chosen on the odd-person_id normal recordings only (87 recordings). Then, from the integration that accepts
  it, A_f and S count only the even-person_id normal recordings (77), and the change is logged as a series break.

**Paired guard (item 8).** The integrity red team checks every change that lowers the value by more than half the
width of its participant-bootstrap interval. It refutes the change if the replay's Missing Step before-commit falls
by more than 0.05, unless the change corrects a design input to a better-sourced value.

**Later replacements (item 5).** A DAG-aware engine gate replaces variant D only if, at the same code state, its value
lies within [D-own, D] for both tiers and its oracle false ASKs/h lie in [2.18, 4.74]. The f = 0 run is dropped only
when a test shows that A does not fall as f rises over {0.1, 0.5, 1.96, 8}, with common random numbers and fixed
recall. Each needs its own Rule-changes entry. `test_p16_raising_f_never_lowers_the_value_with_common_random_numbers` shows the artefact on the
fixture: A falls from 6 to 3 at f = 8, and the value does not move.

## Corpus, licence and cache

| | |
|---|---|
| Source | https://github.com/CaptainCook4D/annotations |
| Commit replayed | `a8a920a3293c4db27099a20ddbe3a3a9be1283e3`, committed 2024-08-06. A `git clone --depth 1` on 2026-12-05 returned it as HEAD. `--fetch` clones the remote HEAD. `--score-json` refuses any other commit or a file that differs from the manifest. The results writer refuses them unless `--allow-other-commit` is given, and then flags them in the header. |
| Manifest | `corpus_manifest.json`: the sha256 of each of the 29 files `load_corpus` parses (P16 item 2). |
| `annotation_json/error_annotations.json` | 2,031,765 bytes, sha256 `52a9c304a32bb7f01aebe0b9c28ed5b93ad291487ee4b15f6c057023e6cacc53`. It gives the same counts as `data/error-base-rates.yaml#mix-captaincook4d-error-tags` (384 recordings, 220 error, 5,700 entries, the per-class tag counts). That record cites the `main` URL and records no hash or commit. |
| Licence | **CONFLICT.** The repo's `LICENSE` file is MIT ("Copyright (c) 2023 Error-Dataset"); its `README.md` says "Our dataset is licensed under the Apache license 2.0". Both were read in the clone on 2026-12-05. Both allow this use: an internal, unscored replay that redistributes no corpus file. |
| Cache | `$ARGLASSES_CACHE/captaincook4d`, or `~/.cache/arglasses/captaincook4d` when `ARGLASSES_CACHE` is unset. `fetch()` refuses a cache path inside the repository. |

Data handling:

- The clone is untrusted data. The module parses JSON and CSV with `json` and `csv` and does nothing else with it.
- `subprocess` runs only git: `clone` and `rev-parse` on the cache, `rev-parse` and `status` on this repository (to
  record the code state). Nothing in the cache is imported, executed or written.
  `test_nothing_is_imported_or_executed_from_the_corpus_path` checks the imports with `ast` and greps for
  `importlib`, `runpy`, `sys.path`, `exec` and `eval`.
- No corpus file is committed. `test_no_corpus_file_is_kept_in_the_package` checks three things. The package's only
  `.json` or `.csv` file is `corpus_manifest.json`, which holds hex digests only. The default cache is outside the
  repository root. `fetch()` refuses a path inside it.

Files read (each hashed as it is read, and checked against the manifest):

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
- 4 `Missing Step` tags sit on performed entries (4_43 step 49, 12_6 step 121, 12_38 step 125, 28_25 step 327). They
  are scored like the others.
- One entry carries the same tag twice (20_32, step 208, `Order Error`). Recall counts entries; the tag table counts
  tags.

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
count is left unmapped and counted: 17 entries carrying 14 tags, all in error recordings. This rule cannot invert an
edge between two occurrences of the same step, so the inversion counts in `RESULTS.md` (16 of 164 normal recordings,
24 edges) are conditional on it. Assigning repeats by node id instead gives 26 recordings and 34 edges (sources red
team, 2026-12-05; not recomputed here).

With this rule, all 164 normal recordings and 370 of 384 overall map exactly one entry to every node of their graph
(`RESULTS.md`, corpus section).

Id-equality gives the same count as the planner probe's "18 of 384": treating `step_id` as a node id lines up every
entry (node exists and has the id's text) in exactly 18 recordings, all 18 recordings of activity 1 (recount
2026-12-05). The item spec attributes the probe's figure to a text-overlap matcher whose code was not kept, so which
method produced it is UNVERIFIED. The scout reported 16 for the id-equality check (cause of the difference not
identified).

**Graphs.** Each file is `{steps: {node: text}, edges: [[pred, succ]]}`. Node 0 is START. END is found by its text,
not as `len - 1`, because three graphs skip an id. The replay drops START and END and keeps 358 inner nodes and 372
inner edges.

**Procedure.** One in-memory `assistant.procedure.Procedure` per activity. No YAML is written and `procedure.py` is
not edited.

- One step per inner node, with the node text as its name.
- No check dict, so `checks() == ["step"]`: only a step recognition is positive evidence.
- `verify` = the node's inner DAG predecessors.
- One `omission` error mode per step with severity 3, because the corpus gives no severity.
- Setting `lab_bench` (60 dBA). ASSUMED: no noise level is published for the kitchens (replace with a dBA log of the
  recording kitchens). Only the voice channel's `asr_ok` reads it, and it matters for LoFi: LoFi's ASR limit is
  63.8 dBA (`designs/lofi/params.yaml` `audio.asr_noise_dba`), so a kitchen louder than that (a range hood running)
  sets `asr_ok` to 0.5 (`assistant/sim/model.yaml` `asr_ok_over_spec`, ASSUMED) and LoFi P(voice next) to 0.37.
  `RESULTS.md` (Caveats) gives the LoFi design rows at setting `bsc` (65 dBA). HiFi's limit, 88 dBA, is not at risk.
- `dur_s` and `rate` are unused, set to 0.
- `procedure.validate` runs on the canonical procedure.

**Variant L (linear).** The corpus has no recipe order:

- `activity_step_description.csv` concatenates every recording's step list.
- Ascending `step_id` breaks 3-14 DAG edges in every activity (recount 2026-12-05).

L therefore uses the step-id order made DAG-legal: Kahn's algorithm with the smallest global step id first. This
is the "step_idx order" of the spec as close as the DAG allows, and it is a stand-in for how an author would write the
procedure as one list. `RESULTS.md` also reports a held-out learned order (see G4). The engineering red team reports
that ascending graph-node order gives oracle L 9.04/h against 8.94/h here, so L is not sensitive to which arbitrary
list is chosen.

**Variant D (DAG-aware, emulated; an upper bound on the design feed).** The same steps, `verify` lists and severities
as L. For each recording, the steps are listed in the order the person started them (by start time, ties broken by
canonical position), followed by the steps not performed. The unchanged engine opens gates by list index: a
`step_start` opens the gates of every list entry up to the started one.

- On the oracle feed every performed step gets a start, so each start opens exactly the started step's own gate
  against its DAG predecessors. That is the "gates against predecessors, not list index" of gap G4
  (`assistant/procedures/real/README.md`), emulated without touching the engine.
- On the design feed a missed voice "next" lets the next announced start open the unannounced step's gate as well,
  and which step that is comes from the person's true order, which a runtime engine does not know. D is therefore
  an upper bound on a DAG-aware gate's design-feed catches and false ASKs.

When a person breaks the DAG, a `verify` entry can name a later list entry. That is the case the gate exists to
catch, so `validate` is not run on these per-recording lists.

**Variant D-own (DAG-aware, the lower bound).** D's list, replayed by `OwnGateEngine`, a replay-local subclass of
`Engine` (`engine.py` is unchanged): a `step_start` opens only the started step's own gate. It equals D on the oracle
feed (checked in `RESULTS.md` and in `test_own_gate_engine_opens_only_the_announced_steps_gate`). On the design feed
an unannounced step's gate never opens. A DAG-aware engine lies between D-own and D. In both D variants the
`max_jump` filter and sequence ALERTs still read list positions, i.e. the person's start order.

## Feeds

- **Oracle** (`--feed oracle`).
  - `step_start` at each annotated start.
  - `step_seen` at the annotated end (default), or at the start (`--seen-at start`, a sensitivity).
  - At equal times, a completion report is read before a start (`--tie seen`). 63 normal-recording edges have a
    successor starting exactly at its predecessor's end; reading the start first (`--tie start`) raises oracle D from
    3.31 to 4.64 false ASKs/h (`RESULTS.md` Table 2).
- **Design** (`--feed design`). Per tier, from `designs/<tier>/params.yaml`, through `assistant/sim/perception.py`
  used read-only (`Perception`, `step_delay`, `_record_spec`, `VOICE_LATENCY_S`, `poisson_quantile`):
  - A voice "next" at each performed step's start, with p = `voice.compliance` x `asr_ok`, after `voice_latency_s`.
  - The step recogniser reports a performed step with p = `step.recall`, at end + `step_delay()` + path latency.
    The delay is the published average applied as a constant to every step, as `perception.py` does (ASSUMED:
    replace with a per-step delay distribution from a bench log).
  - Spurious recognitions at `step.fp_per_min` over the video's duration. Each names a step within 2 of the step in
    progress (the latest started) in `step_sequence()`: the performed steps by start time, with each step not
    performed in its canonical slot. As in `perception.py`, a spurious recognition can therefore name an omitted step
    and hide the omission. (`perception.py` assumes contiguous steps; real timelines have gaps and overlaps.)
  - Steps not performed get no voice "next". The simulator says "next" for an omitted step, because there the UI
    moves on. A real timeline gives no moment for it.
  - One generator per recording, seeded from `(seed, crc32(recording id))`. Each step always takes three draws, so
    every variant, both tiers and the no-recogniser ablation share random numbers.
  - Every value is read from the design, except the step report delay, which `perception.step_delay()` resolves by
    its rules ii-iii when the design has no `ai.channels.step.delay_s` (LoFi at `1eccb8a`: the rule-iii ASSUMED
    stand-in, 15.5 s); a missing `DESIGN_KEYS` key raises. The values and their sources,
    with the records' tags (UNVERIFIED), are printed in the design-feeds table of `RESULTS.md` for the code state it
    records.
  - HiFi step `fp_per_min` 0.064 is the record's `fp_per_step` 0.184 x the program's step rate
    (`data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.fp_per_min_program_rate`, UNVERIFIED). The
    normal recordings here run 0.854 performed steps/min (2,432 steps in 2,846 min), at which the same per-step rate
    gives 0.157/min. The design value is used unchanged (no tuning, critique #17).

The engine policy is the tier's own (`assistant.sim.run.policy_for`): `trust_sequence` off and `ask_min_severity` 2
in both designs. Table 3 of `RESULTS.md` turns `trust_sequence` on as a sensitivity.

## Scoring

- **Normal recordings.** Every ASK and ALERT is false. Rates are per hour of video (47.44 h).
- **Which tags a gate can see.** Error tags map to what structure can represent: `Missing Step` -> omission,
  `Order Error` -> wrong_order. Measurement, Timing, Temperature, Preparation, Technique and Other are "not visible to
  structure". The class share is 1,080 of 2,574 tags = 0.420. Only 610 tags (0.237) are visible to a DAG gate at all:
  191 Missing Step tags with a performed DAG successor and 419 Order Error tags that invert a DAG edge at the tagged
  step. The other 371 Order tags break no DAG edge: the order the person used is legal under the task graph.
- **What catches a tag.**
  - `Missing Step`: an ASK or ALERT about the step, at or after the first start of a performed DAG successor.
  - `Order Error`: only an alert that names an inverted edge, at or after the earliest start that inverts an edge at
    the tagged step: an ASK at the step's gate about a DAG predecessor started after it, an ASK about the step at the
    gate of a DAG successor started before it, or a sequence ALERT pairing the step with one of those
    (`test_order_tag_is_caught_only_by_an_alert_naming_an_inverted_edge`). The worker's first version also counted
    any ASK about the step, any ASK at its gate, and Order tags that invert nothing (from the step's own start). That
    rule "caught" 0.806 (LoFi design D) and 0.194 (oracle D) of the 371 legal Order tags by coincidence, so design D
    looked better than the oracle (0.880 vs 0.587). Three red-team lenses found it; it is replaced.
  - An alert that names the error before it showed cannot have seen it. It is counted as refused, as in
    `assistant/sim/run.py`.
- **Before commit.** By that moment plus `commit_grace` (`assistant/sim/trace.py`, ASSUMED: a quarter of the step,
  at most 5 s) of the step starting then.
- **Recall unit.** One tagged step entry: 283 Missing Step and 790 Order Error entries. Tags no gate can see stay in
  the denominator as misses:
  - 92 Missing Step entries have no performed direct DAG successor. 47 of them have a performed later descendant,
    which a gate verifying transitive predecessors would reach before commit; 27 have only END after them; 18 have
    descendants none of which was performed. Only those 45 need a session-end check (G18).
  - 371 Order Error entries break no DAG edge.
- **Gate-visible subsets and chance** (`RESULTS.md` Table 1c). Recall on the 191 and 419 gate-visible entries, next to
  the chance a gate asks anyway: the Missing Step rule applied to every performed step of the normal recordings that
  has a performed DAG successor.
- **CIs.** Garwood exact 95% for rates, Wilson 95% for recall. Both assume independent events. Per-recording false-ASK
  counts are overdispersed (Pearson chi-square/df 1.7-3.0) and the normal recordings come from 8 participants, so
  `RESULTS.md` Table 1b adds recording and participant-cluster bootstrap intervals (4,000 draws, seed 7). Use the
  participant interval for a new person. No interval covers the spread between seeds.
- **ASKs count as raised, not as heeded.** The simulator's `p_notice` is not applied.

## What the replay shows (numbers from `RESULTS.md` at HEAD `1eccb8a`; DRYRUN, unscored)

- **The 3.3/h anchor is matched, not proven.**
  - The DAG-aware gate on the oracle feed gives 3.31 false ASKs/h on the 164 normal recordings: Garwood [2.81, 3.87],
    participant bootstrap [2.18, 4.74].
  - That holds when a predecessor counts as done at its annotated end and a completion is read before a start at
    equal times. Reading the start first gives 4.64/h ([4.05, 5.29]; participant bootstrap [2.84, 7.12], which also
    contains 3.3). Counting a predecessor as done at its start gives 0.51/h.
  - The difference is overlap: 84 of 164 normal recordings start a step before a DAG predecessor has ended, but only
    16 start it before the predecessor started.
  - Without the prototype's code this is a match of the number, not of the method.
- **G4 costs about 5.6 false ASKs/h on the oracle feed.**
  - 160 of 164 normal recordings run in an order other than the canonical list.
  - Linear L gives 8.94/h against 3.31/h for D.
  - A linear order learned from the other half of the participants removes 2.89/h of that. The remaining 2.74/h is
    what this learned list still costs: an upper bound on what the best single list would leave, not a floor. (The
    engineering red team's local search over DAG-legal single moves, learned on the training fold, reports 5.61/h
    held out; not reproduced here.)
  - L also lowers recall (oracle Missing Step 0.491 vs 0.664; Order 0.378 vs 0.496), because gates opened early ask
    before the error exists.
  - On the design feed the G4 cost is 4.41/h (LoFi) and 3.65/h (HiFi) against D, and 5.76/h and 4.51/h against D-own.
- **On the design feeds the gates ask far too often.**
  - False ASKs/h, L / D / D-own: LoFi 13.53 / 9.13 / 7.78; HiFi 30.57 / 26.92 / 26.06. LoFi is low only because of
    its recogniser noise (fp 1.96/min): at fp 0 LoFi D asks 34.26/h (the P16 table above). That is why the P16 value
    takes the max with f = 0.
  - The R-AI-7 targets are 10 (LoFi) and 5 (HiFi) asks/h in all (`requirements/requirements.yaml`, where the target is
    ASSUMED). These rates are per hour of cooking video; the P16 value transfers them per performed step to the
    program's step rate.
  - The recogniser reports a step 15.5-20.4 s after it ends. Only about half of real predecessor-successor gaps leave
    time for that report before the successor's gate opens (0.530 LoFi, 0.518 HiFi, including the 0.8 s voice
    latency), so with recall 0.433 / 0.816 about 0.23 / 0.42 of predecessors are confirmed in time. Every other gate
    check asks.
  - The gates barely discriminate: on the gate-visible Missing Step tags, design D-own asks about 0.717 (LoFi) and
    0.921 (HiFi) of them, but it also asks about 0.163 and 0.546 of the performed steps of normal recordings (Table
    1c). The oracle D figures are 0.984 and 0.069.
- **Recall.** Missing Step (n 283): oracle D 0.664; design 0.484-0.622 (LoFi, D-own to D) and 0.622-0.664 (HiFi).
  Before commit the design gives 0.477 (LoFi) and 0.611 (HiFi) in both D variants: the extra catches of D all come
  after the commit point. Order Error (n 790, 371 of them legal under the graph): oracle D 0.496 (0.936 of the 419
  DAG-inverting tags); design 0.342-0.441 (LoFi) and 0.452-0.495 (HiFi), that is 0.644-0.831 and 0.852-0.933 of the
  inverting tags; before commit 0.324-0.328 (LoFi) and 0.446 (HiFi).
- **Critique #13 ablation (Table 4).** Removing the step recogniser raises false ASKs to 45.39/h (D) and 35.16/h
  (D-own) in LoFi and 47.14/h and 44.16/h in HiFi, and does not lower recall. On step-only checks the recogniser's
  whole value is fewer false ASKs: about 27-36/h (LoFi, inflated by the fp artefact; 11.13/h for D at fp 0) and
  18-20/h (HiFi). It adds no catches.
- **Precision.** On error recordings, the share of ASKs and ALERTs that name a gate-visible Missing Step or Order tag
  is 0.689 for oracle D, and 0.382-0.409 (LoFi) and 0.238-0.246 (HiFi) for the design D variants.

## Design-row changes since `ee48086` (unscored; B-81 part)

`RESULTS.md` was last generated on the cycle-3 base `ee48086` code state (committed in `366204e`/`e935fd4`). Between `ee48086` and `1eccb8a` the cycle-3 design items
changed these inputs the design rows read (recount 2026-12-05 with `load_params` on both commits): HiFi voice
compliance 0.74 -> 0.95, HiFi `latency.fast` 478.71 -> 412.91 ms, LoFi step `fp_per_min` 0.1 -> 1.96 and LoFi
`latency.vlm` 3,476 -> 3,516 ms. HiFi `ai.channels.step.delay_s` is now explicit at 20.4 s, the value that was resolved
before from the record its recall cites. The `ai.policy` fields the engine reads are unchanged, so the oracle rows do
not move. Design rows at `ee48086` -> `1eccb8a`:

- HiFi: voice compliance 0.95 (`data/perception-channels.yaml#chan-voice-scan-confirmation.compliance`), so P(voice
  next) 0.921, and path latency 0.413 s. False ASKs/h L / D / D-own 27.00 / 23.25 / 20.24 -> 30.57 / 26.92 / 26.06:
  more announced starts open more step-only gates. Missing Step before-commit (D) 0.502 -> 0.611.
- LoFi: step `fp_per_min` 1.96 (`data/perception-gaps.yaml#gap-step-vlm-zeroshot-proactive-glasses.fp_per_min`).
  False ASKs/h 33.90 / 31.35 / 25.38 -> 13.53 / 9.13 / 7.78. Spurious recognitions mostly name performed steps near
  the one in progress, and a recognition counts as positive evidence for a step-only check, so the noise confirms
  predecessors. It also hides omissions: Missing Step recall on variant L 0.484 -> 0.297, before-commit on D 0.498
  -> 0.477. A noisier recogniser looking better on false ASKs is the artefact `research/perception-channels.md` F1
  warns about, and the reason for the f = 0 floor in P16.

## Open questions and limits

- Kitchens, not benches or hangars. The recipe graphs carry no object, value or count checks, so these numbers
  isolate the step-and-voice path. The program's procedures gate mostly on checks read from the work.
- 45 Missing Step tags (27 with only END after them, 18 with no performed descendant) can only be seen by an
  end-of-session check. Gap G18 in `assistant/procedures/real/README.md` proposes a session-end trigger for gates. 47
  more need a gate that verifies transitive predecessors.
- Both designs' recogniser delays come from IndustReal assembly (15.5 s STORM-PSR stand-in for LoFi, 20.4 s for
  HiFi). No delay is published for a VLM step recogniser, or for cooking.
- The planner's 3.3/h prototype was not kept. Its match with the seen-at-end D variant is a match of the number, not
  of the code, and it depends on the tie rule.
- Person ids differ between `video_information.csv` and `complete_step_annotations.json` for 19 recordings, all of
  them error recordings. They are left out of the participant split; the split covers all 164 normal recordings.
- The kitchen noise level is ASSUMED (60 dBA, `SETTING`, a P16 rule input). It decides whether the LoFi design rows
  hold: at 65 dBA LoFi P(voice next) falls from 0.718 to 0.370, D from 9.13 to 6.07 false ASKs/h and Missing Step
  before-commit from 0.477 to 0.276 (`RESULTS.md`, Caveats).
- The P16 value is not a measurement of either design. It is cooking, it uses the design's ASSUMED and UNVERIFIED
  channel values, and variant D is an upper bound on a DAG-aware gate. P16 item 5 names what may replace it.
- **LoFi's step report delay is not a design value at HEAD `1eccb8a`.** It is the rule-iii ASSUMED stand-in (15.5 s;
  "Step report delay" above), and the LoFi value moves with it. In the shared tree on 2026-12-05, where the concurrent
  cycle-4 item lofi-rev1-3 declares `ai.channels.step.delay_s` 4.07 s (derived from SigmaCollab,
  `data/lofi-rev1-3.yaml`; not integrated when this was written), `--score-json --tier lofi` gives 12.99/h
  [12.34, 13.53] (A_1.96 398, A_0 1,520; Missing Step before-commit 0.477 / 0.498); HiFi is unchanged. Ruling
  needed: if item 2's "a design key the replay reads is missing" covers a rule-iii delay, add
  `ai.channels.step.delay_s` to `DESIGN_KEYS` once both tiers declare it (cycle 5, before the P16-2 switch). The
  delay must not be chosen from replay values (item 7).
- `DESIGN_KEYS` requires the voice and step channel keys in every design, so a design that drops the step recogniser
  or the voice channel is refused, although the replay can run without them (`channels(step=False)`, `RESULTS.md`
  Table 4); after the P16-2 switch that would stop the scorer. If the judge reads item 2 as covering only the keys of
  channels the design has, `design_inputs` should require `ai.channels.step.*` only when `ai.channels.step` is
  present, and `voice.compliance` only when `ai.channels.voice` is. `ai.policy.cue_min_severity` is required
  although it governs CUEs, not ASKs; drop it if the judge reads item 2 more narrowly.
- Item 8's paired guard does not say which run's Missing Step before-commit it compares. The file gives D at both f
  (`missing_step_before_commit.by_f`) and `at_binding_f` (the f = 0 run in both tiers today, the judge's B2 pairing).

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
