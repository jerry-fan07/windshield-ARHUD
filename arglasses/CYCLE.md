# The recursive improvement cycle

One cycle turns the current state of the program into a better one, measured by `eval/score.py`. Cycles are run by
agents through the workflow in `cycle/cycle.workflow.js`. Run it again and again: every cycle reads what the last one
left (`STATE.md`, `backlog.md`, `eval/scorecard.md`, `cycles/`), so the loop improves its own inputs.

```
            ┌────────────────────────────────────────────────────────────────────────────┐
            ▼                                                                            │
  STATE.md + backlog.md + scorecard ──► 1 PLAN ──► 2 EXECUTE (parallel, disjoint files) │
                                                        │                                │
                                                        ▼                                │
                                               3 RED TEAM (one per item, adversarial)    │
                                                        │                                │
                                                        ▼                                │
                                 4 INTEGRATE: tests, simulator, scorer, cycle log, ──────┘
                                   STATE.md, backlog.md (new items from open questions and the review)
```

## Roles

| # | Role | Count | Reads | Writes | Returns |
|---|---|---|---|---|---|
| 1 | **Planner** | 3 lenses (score gaps; path to hardware and risk; AI realism) + 1 merger | STATE, backlog, scorecard (largest weighted gaps), last cycle log, research index | nothing | up to `max_items` work items with disjoint files. Each has a role, the files it owns, 0–4 scout questions, an acceptance check and the expected score effect |
| 2 | **Scout** | 0–4 per item | the web and the repo | nothing | an answer to one research question, every fact sourced |
| 3 | **Worker** | one per item | whatever the item needs, the scouts' answers, the web | only the files its item owns | what changed, the claims it made (each with a source), the open questions |
| 4 | **Red team** | 3 per item: sources, engineering, integrity | the worker's files and claims, plus the web | nothing | a verdict per claim (confirmed / refuted / unverifiable), and the problems with exact fixes |
| 5 | **Fixer** | one per item | the worker report and the three reviews | the item's files, and its report `cycles/cNNN/<item>.md` | fixes made, rejected review points, issues left |
| 6 | **Integrator** | 1 | everything, including every item report | `STATE.md`, `backlog.md`, `cycles/cycle-NNN.md`, `eval/*` (via the scripts) | score before/after, what was retired, what is next |
| 7 | **Auditor** | 1 | the integrator's files against the scorecard and the item reports | the same files, only to correct them | problems found and fixed |

Worker roles: `researcher` (research notes and data records), `designer-lofi`, `designer-hifi` (a track's `design.md`,
`params.yaml`, `bom.csv`), `engineer` (`assistant/` code, simulator, tests), `analyst` (`calc/`, `requirements/`,
`assistant/sim/model.yaml`), `builder` (CAD, build guides, firmware/software for real hardware under `build/`).

## Rules

1. **Disjoint ownership.** A work item lists the files it may write. Two items in one cycle never share a file.
   `STATE.md`, `backlog.md`, `cycles/` and `eval/` belong to the integrator.
2. **Every number has a source.** Use `{v, src}` in YAML and a source column in the BOM. `src` is a URL, a
   `data/<file>.yaml#<id>` record, `MEASURED: measurements/<tier>/<file>.yaml#<id>` (the record form in
   `designs/README.md`, checked by `calc.sources.measurement()`), `derived: <how>`, or `ASSUMED: <what would replace it>`. A bare
   number is ASSUMED. The scorer weights each requirement's credit by the evidence behind it, so assumptions score
   little and sourcing them is real progress.
3. **No score gaming.** To change a requirement's target, weight or zero, or a constant in
   `assistant/sim/model.yaml`, you need a source, and the change must be listed in the cycle log under "Rule
   changes". The red team checks every such change first. Editing the simulator or scorer so that it favours one
   design is a refuted claim.
   **Weight sources** (P36(b), adopted cycle 5, `cycles/c005/rule-review/P36.md`). A weight's `weight_src` takes one
   form: `user: <README.md section, STATE.md user decision or B-id answer>, <date>`; `moved: <n> from <row id>,
   cycle <N>, <rule-review file>` or `added: <n>, cycle <N>, <rule-review file>`; or `ASSUMED: replace with the user's
   ranking (B-53)`. A URL or data/ record never sources a weight (context only); `calc/` and `eval/` never read `weight_src`.
   A weight changes only with a `user:` source, or as a moved/added entry of a red-teamed Rule 3 change with private
   before/after for both tiers. The red team refutes a weight change whose reason is a design's current credit or
   evidence. Rows added or re-weighted from cycle 5 carry a `weight_src` at once; P36's analyst item adds the rest.
   **Heed stays fixed** (P27(h), `cycles/c005/rule-review/P27.md`). The headline heeds ALERT and CUE at 1.0 and ASK at
   `p_notice`: "the optimistic end", not an upper bound. No heed-versus-precision function or constant enters
   model.yaml, or code that feeds a scored metric, until a later Rule-changes entry with its own red team meets
   P27(h)(i)-(v). R-AI-9 (ALERT precision at sourced base rates) enters at weight 0 and goes to 4 only at P27(f)'s
   pre-approved switch, after B-60 and with its per-channel silence check. Each `errors[].rate` then equals its
   `data/error-base-rates.yaml#rate-*` central `per_run_rate`, and under P23(c) a transferred rate moves only to the
   side that does not raise R-AI-9.
   **Procedures are rule inputs** (adopted cycle 3, `cycles/c003/rule-review/P3.md`). The scored procedure set is
   every file a scored simulator block loads, plus `SETTINGS` in `assistant/procedure.py`. Today that is
   `assistant.procedure.load_all()`, i.e. `assistant/procedures/*.yaml`; it covers `assistant/procedures/real/*.yaml`
   from the cycle a scored block loads them.
   (1) *Log every change.* Each change to the set goes under "Rule changes" in the cycle log: a file added, removed,
   renamed or replaced; any key of a step or an error; `setting`; or `SETTINGS`. The entry gives private-sim
   before/after (100 runs, seed 7) for both tiers: score, claimed, R-AI-4..8,
   `sensitivity.ask_probability_matching.recall`, and the asks/h of each procedure touched
   (`per_procedure.<id>.asks_per_hour`). A change to comments, `src` or `note` text only is logged as "text only",
   with no run. So is an edit to `example`, `source`, `unit`, `review` or `draft` only (P30(e)); it changes P19's
   `inputs.procedures_sha256`, so the integrator reruns the scored sims.
   (2) *Source world values.* A changed value other than a `verify` list cites a source or says `ASSUMED: <what would
   replace it>`. A source is a `requirements/use-cases.md` row, an SOP page, or a `data/` record. `verify` lists are
   engine configuration: they need the run in (1) but no source.
   (3) *No overrides.* A procedure may not override an `assistant/sim/model.yaml` constant: `procedure.validate`
   rejects any step check-dict key that is a top-level key of model.yaml (today `value.in_view`, which
   `sim/perception.py` reads in place of the ASSUMED `in_view_display`).
   (4) *Enforcement.* The integration audit's `git diff <base> --` path list includes `assistant/procedures/`,
   `assistant/procedure.py`, `assistant/sim/`, `assistant/replay/` and `assistant/engine.py` (P16). A non-empty diff
   on those paths needs a matching Rule-changes entry. A changed numeric constant or default in `assistant/sim/*.py` counts as a model constant.
   The list also holds `cycle/refused_hosts.txt` and `calc.sources.Z87_READ_HOSTS` (P24), the `rate-*` records of
   `data/error-base-rates.yaml` (P27(d)), `assistant/authoring/eval.py` (P31, clause (9)), and `assistant/sim/run.py`'s
   `STEP_TAG`, `SCORED_SEED`, `SCORED_RUNS`, `inputs_fingerprint`, `procedure_files` and `scored_file_problem` with
   their tests (P19): each change needs a Rule-changes entry with private before/after for both tiers.
   (5) *Derived `verify` is separate*: deriving `verify` from `errors[].commit` is a separate engine rule change,
   proposed only after B-28 makes ASK compliance follow ASK precision, with the run in (1).
   (6) *Baseline.* The cycle-3 log records the set at the cycle-3 base commit as the baseline, not as reviewed values:
   every severity, rate, `dur_s` and sensing geometry in it is ASSUMED; the `verify` lists are cycle-0 authoring.
   (7) *Values chosen with a replay corpus* (P21, adopted cycle 5, `cycles/c005/rule-review/P21.md`; replaces P16
   item 7). A replay corpus is a third-party recording set the program replays (CaptainCook4D, EgoOops, later ones);
   the program's own pilot and bench recordings are not (P2(a) and P15 govern them). A value the program chose (an
   engine, design, policy or procedure value; a GateOptions field or mode; a threshold or window in new gate code)
   is *corpus-chosen* if the choice used replay output of the corpus (anything under `assistant/replay/` or that its
   modules print or write, private runs included) or a statistic measured on its recordings. World values (a rate,
   ratio or duration of events used as a model.yaml constant or procedure value), a component's published performance,
   and a value fixed only by the design's own sourced params are not corpus-chosen. A corpus-chosen value is refused
   unless (a) *select fold*: before any run computes it, the plan item (`cycles/cNNN/plan.json`) names it, its
   candidate grid and its selection function, and the value is that function on the select fold (CaptainCook4D:
   person_id parity, odd selects and even reports, recordings without a consistent person_id in neither fold;
   EgoOops: cardboard, electronics and tsumiki select, blacklight and ion report; a later corpus gets its folds in its
   own Rule-changes entry before any statistic is computed; changing a fold voids every value chosen under it); or
   (b) the corpus is unscored (today EgoOops), the value is chosen on all of it, and every figure from it is printed
   "in-sample, not evidence" and never cited. Its src reads `ASSUMED: corpus-chosen: <corpus>/<select|all> per P21
   (<plan item>); replace with <non-corpus measurement>` and grades 0. From the integration that accepts a
   `captaincook4d/select` value, the replay counts only the report fold and the integrator logs a series break.
   Quantities whose result on a corpus is already committed (P21 item 5: the dag_gate modes and deferrals; EgoOops
   DEFERRAL_S, mispick and step-gap statistics) are closed to route (a); each report fold admits at most 3 route-(a)
   values. `calc.sources` ERRORs, grading the leaf 0, on any `calc.sources.CORPUS_TOKENS` token in a params src chain
   or in model.yaml or procedure text, and on a corpus record id or repository URL in `assistant/engine.py` or
   `assistant/sim/*.py`. Every Rule-changes entry for an engine, design or policy value says whether replay output for
   that quantity was seen before its source was found; where sources disagree it takes the one less favourable to the
   score. A change that lowers a tier's replay value by more than half its bootstrap interval while that tier's
   simulator asks/h does not fall is refused.
   (8) *Real-mix recall is reported, not scored* (P28, adopted cycle 5, `cycles/c005/rule-review/P28.md`). R-AI-4/5/8
   stay severity-weighted means over the scored modes (the pilot's estimand), with targets, zeros and weights unchanged.
   `python3 -m assistant.sim.real_mix` reads `sim_<tier>.json` and the pinned mapping `data/error-taxonomy-coverage.yaml`
   (every class mapping ASSUMED) and writes `real_mix_<tier>.json`: per mix, strict and broad coverage and class-share
   recall, before-commit and protected; per domain the min and max, min first, never an average. `calc/`,
   `eval/score.py` and `assistant/pilot/` never read the report or the mapping, and no `CORPUS_TOKENS` record supplies a
   weight, target or zero. STATE.md quotes each domain's strict min and max beside R-AI-4/5/8. A fall in R-AI-4/5/8
   from a mode added under (1) is an honest regression, logged with the coverage rise. A scored real-mix row is a new
   Rule 3 proposal that meets P28 item 6(a)-(e).
   (9) *Procedure authoring is reported, not scored* (P31, adopted cycle 5, `cycles/c005/rule-review/P31.md`). No row
   scores SOP-to-procedure authoring. `python3 -m assistant.authoring.eval --runs <dir>` writes `authoring.json` (line 1
   DRYRUN) against a sha256-pinned projection of `assistant/procedures/real/*.yaml`: missed or wrong gold safety items
   (the headline), step F1 (name Jaccard >= 0.5, ASSUMED) and error-mode recall. A draft counts only beside its run
   record (model id, date, code, prompt, schema and SOP sha256, raw response that re-parses to the draft byte for
   byte); otherwise the report prints "not a run" or "stale run" and no figures. Figures on today's two golds read
   "dev, in-sample". An edit to `real/*.yaml` that changes the projection needs a Rule-changes entry with the report
   before and after, and a re-pin. Reviewer time comes only from a record the user writes. The integrator quotes the
   headline and step F1, or "authoring: not a run", in STATE.md each cycle. A scored row must meet P31(g).
   (10) *A declared scope never removes scored work* (P35(b), adopted cycle 5, `cycles/c005/rule-review/P35.md`). A
   declared scope (classified zone, ramp, temperature, fluid) never removes a procedure, step or error mode from the
   scored set and never changes a `setting`; such a change stays a (1)-(2) change with its own source and run. F10 rule
   8 (`research/aviation-mx-domain.md`) stays the policy. Until a later Rule 3 review (P33(f), P35(e)), no requirement,
   metric, READS entry or params leaf scores spectacle wearers, HAZLOC, temperature or fluid scope, and no designer
   adds a `wear.rx*`, `safety.hazloc*`, `env.*` or `operating_temp*` leaf (P33(a), P35(a); the integration audit checks).
4. **Honest regressions are progress.** A score that falls because an optimistic number was corrected is a good cycle.
   The cycle log says so.
5. **Safety invariants.** No design drops ANSI Z87.1 eye protection. The assistant never signs off, never closes an
   RII and never tells a person a step is airworthy; it reports what it saw. Nothing head-worn exceeds IEC 62471
   exempt-group limits for IR illumination. `build/lofi/safety/` and `build/hifi/safety/` are permanently reserved for the user's
   wear-gate records (`cycles/c003/rule-review/P5.md`): no work item owns them, only the user adds files there, and
   the red team refutes any agent change to them. A wear gate that reads "open" means the user's records are complete
   and bound to the design revision; it is not a safety approval and never changes a score.
   **Procedure numbers carry their document** (P30, adopted cycle 5, `cycles/c005/rule-review/P30.md`; 14 CFR 43.13(a),
   21 CFR 211.100(a)). A procedure number is a value's `expected` and `tol`, a count's `expected` or a timer's limits.
   (a) A procedure file is an example unless it says `example: false`. No committed file says that
   (`assistant/procedures/**`, `sites/**`); the red team refutes any agent change against this. (b) Every runtime that
   shows procedure numbers on a worn display, or sends them to a tool, from live input takes `--mode site|bench` (an
   argument with no default, never an env variable) and calls `procedure.check_live(p, mode)`. Site mode refuses an
   example procedure, a number whose check has no `source` with `doc` and `revision`, and anything marked `needs
   review`. At session start the wearer confirms each (doc, revision) as the site's current one, and the log header
   records the mode, the pairs and the answer; without a yes the session does not start. Bench mode is for unworn rigs,
   demos, dry runs and water-only tasks, never real work on an aircraft or a lab sample or product. (c) A shown number
   carries its unit (or word) and its tag: `EXAMPLE`, or `per <doc> rev <revision>`. No tag says approved, current or
   released. A renderer that shortens a message never shows a number without its whole tag. (d) No code sends a
   procedure number to a connected tool unless the procedure passed `check_live` in that session; in bench mode the
   lens shows it with `EXAMPLE` first and the wearer confirms on the tool. (e) `example`, `source`, `unit`, `review`
   and `draft` never filter, weight or select a scored set; the simulator, replay, `calc/` and `eval/` never call
   `check_live`.
6. **Tests stay green.** `python3 -m pytest -q` passes at the end of every cycle.
7. **Small, finished pieces.** An item a worker cannot finish is cut down to what can be finished. Its remainder goes
   back into the backlog as a new item. Nothing is left half-written.

## Choosing work (planner)

Rank candidate items by `expected score gain + risk retired`, divided by effort:

- **Performance gaps**: the scorecard lists the largest weighted gaps and labels each `performance` (the design misses
  the target) or `evidence` (the target is met only on assumptions). An evidence gap is usually the cheaper win: find
  the datasheet, or design the measurement.
- **Model gaps**: ASSUMED constants in `assistant/sim/model.yaml` cap every simulated metric at half credit.
- **Coverage gaps**: a use case without a procedure, an error class the engine cannot see, a requirement with no
  metric.
- **Build readiness** (adopted cycle 3, `cycles/c003/rule-review/P1.md`; it replaces the old score-threshold trigger,
  which sourcing alone could reach).
  - **When a track is build-triggered.** From the first cycle in which both hold: (a) `python3 -m calc.sources` reports
    no error on `designs/<tier>/bom.csv`, no BOM line grades 0, and no line is a placeholder (item text contains
    `QUOTE`, or ref_id contains `proxy`); (b) the track's design.md order sheet names a seller for every line, and the
    worst case is at or below the track's R-BUD-1 target. The worst case counts the same SKU from named US sellers, as
    in the order-safety ruling in `cycles/cycle-002.md`, Integrator rulings.
  - **Record and duration.** The integrator records the trigger, its date and the worst case in STATE.md "Build
    status". The trigger stays on while that design revision's order sheet exists: a price move does not switch it
    off. A redesign without an order sheet switches it off.
  - **Builder slot.** While a track is triggered, every cycle's plan holds at least one builder-slot item for it (LoFi
    first if both are triggered). The slot sits outside the score-per-effort ranking. An unordered kit is no reason to
    defer it. The item:
    1. owns only paths under `build/<track>/`;
    2. retires one named entry of STATE.md "Build status -> Not ready" with executable code or CAD source, plus tests
       that `python3 -m pytest -q` collects and that pass without hardware (a dry run, a mock backend, recorded input
       or a CAD dimension check; a missing optional dependency skips the test). A test plan, wiring diagram, build
       guide or `bench/` work does not fill the slot on its own;
    3. attaches nothing to a rated protector unless design.md names the attachment route (B-57(2): A maker approval,
       B as-worn lab test, C off the protector), and builds no part that a concurrent item is redesigning. Rule 5
       applies to `build/`;
    4. writes no `MEASURED:` src and edits no src anywhere.
  - **Side lanes and waiver.** A `build/<track>/` side lane that lands code with tests in the cycle fills the slot;
    `bench/` does not. Waiver: allowed only when the integrator has marked every "Not ready" entry for the track
    "needs hardware or people". The merger then writes `builder slot waived: <backlog id of the blocking user
    decision>` in its rationale, and the integrator lists that decision first among the STATE.md user decisions.
  - **Off-device egress** (P34(a), `cycles/c005/rule-review/P34.md`). Code that can send a frame, crop, audio or
    procedure text off the device is built only through a default-deny gate in its own files. Its hardware-free tests
    show: with `egress_enabled` false or absent, no socket to a non-loopback address; with it true, only hosts on the
    site allowlist (default empty), and one line per request in `<session>.vlm.jsonl` (t, host, bytes, payload kind,
    check channel; line 1 `DRYRUN` from a test, mock or replay); a default of true, or a client built outside the gate,
    turns a test red; a static test lists every `build/lofi/` module that imports a network library; the default config
    shows `NO CLOUD` naming step, zone, count and detail; every committed yaml sets `egress_enabled` false. Turning
    egress on needs the site's written approval (B-53(3)) and enters no grade; egress off earns no score.
- **Dry runs are not measurements.** Every file that a dry run, mock or replay writes begins with the line `DRYRUN`.
  A MEASURED src has the form `MEASURED: measurements/<tier>/<file>.yaml#<id>` (P2(a), `designs/README.md`);
  `calc.sources.measurement()` grades every other form, and any file marked DRYRUN, 0. The grader cannot check two
  things, so the integrity red team does: the record was first committed after STATE.md "Build status" records
  delivery of the measured part (order id and date), and its readings are honest (unit serial, instrument, date and
  value match a real session). Every measurement record names, in `backs:`, the one params leaf or
  `data/<file>.yaml#<id>.<spec_key>` it backs; `measurement()` grades it 0 when cited from another site (P15(c)). A
  true/false leaf may cite a record only in P15(b)'s form (value 1 or 0, stat `min`, readings each 1 or 0, a design.md
  line naming the method and the leaf; never `ai.policy.*`).
  **Replay-timed compute (P22(a), `cycles/c005/rule-review/P22.md`).** A record that times this program's own code on
  the tier's delivered unit while it replays simulated or recorded sessions is a measurement only for a method in
  `calc.sources.REPLAY_TIMED` (today LoFi M4 -> `latency.fast.decide`; adding one is a Rule 3 change), and only if its
  `backs:` and citing site are that leaf, `stat: p95`, `workload: harness-default` (at least 10,000 cue events),
  `cache: cleared-per-pass`, a non-empty `input` list (each file's name, sha256 and provenance), `code_sha256` and
  `load`. The replayed inputs keep their DRYRUN marker. Every other method, and every `ai.*`, data/ spec and model.yaml
  site, cites only records made from live input.
  **JSONL marker (P22(b)).** A JSON-lines file is DRYRUN if its first line is `DRYRUN` or a JSON object with a truthy
  `DRYRUN` key or `source: "simulator"`, wherever the first-line check runs. Until B-75's pilot content check lands, a
  model.yaml MEASURED src must name a pilot-scorer `summary.json` under `measurements/pilot/<tier>/`.
  **Built-unit records (P25 clause 5, P26(b); `cycles/c005/rule-review/P25.md`, `P26.md`).** `system.m30.*` (R-SYS-1;
  this amends P2's deferral of a weighted built-unit row) and `safety.outage_shown` (R-SAF-5) are MEASURED-only sites:
  any other src grades 0 and lint ERRORs, and no mock, test, replay or design statement sets them. A record's `by:`
  names the person who ran the trials (the user, or a person the user names in STATE.md), never an agent; an agent may
  transcribe readings from the captures, never produce them. Each reading has one capture in `inputs:` with its
  sha256. The trial script was first committed (same sha256; for M30 under `build/<tier>/firstcatch/`) in an earlier
  cycle than the record; the record is dated after STATE.md "Build status" records delivery, and its units.yaml entry
  lists in `parts:` the serials of every head-worn and compute line used. Input is a live camera on physical fixtures:
  M30 never joins `REPLAY_TIMED`, and runs on the recorded-image backend are DRYRUN. Only table-top stage A scores;
  worn stage B (`M30-B`) prints unscored, so the wear gate never moves a score. The red team refutes a record that
  breaks any of this.
  **No log backs `safety.z87` (P12).** No `MEASURED` token, and no token beginning `measurements/` or `build/`, may
  appear anywhere in the safety.z87 src chain (hops through `data/` records included); if one does, R-SAF-1
  hard-fails with the reason "(P12)". The marking read on the delivered protector (LoFi M26, HiFi GOGGLE-MARK) is the
  user's wear-gate record in `build/<tier>/safety/wear-gate.yaml` only; it never raises a grade. It can only lower
  one: a user read that is not `pass`, a missing Z87+ mark or another product sends the next plan a designer item
  that sets `safety.z87.v` false or replaces the protector line. The z87 grade rises only through a maker page read
  on a host the user allows (a STATE.md user decision); planners schedule no retries of the refused hosts.
  As-worn impact needs an accredited-lab report or a site safety acceptance record.
  **Refused hosts and z87 read hosts (P24, `cycles/c005/rule-review/P24.md`).** A src graded by its form whose first
  token is a URL on a host listed in `cycle/refused_hosts.txt` grades at most 0.5 (a page this environment cannot
  fetch is at best an extract); lint WARNs on each untagged one. A host is added only when `curl -m 12 https://<host>/`
  answers 000, logged "text only" with the date; it is removed only under a STATE.md user decision, logged under Rule
  changes with the private before/after. In the safety.z87 chain and every `z87*` data spec, a URL-first src grades at
  most 0.5 unless its host is in `calc.sources.Z87_READ_HOSTS` (empty; a host joins only by a STATE.md user decision).
  No `seen` date or date text enters a grade. A units.yaml `acquired` that begins `owned` passes only if the unit's BOM
  line has owned=true and the text does not say it is not yet acquired; the integration audit flags every bom.csv
  owned change from false to true, and the integrity red team refutes it unless README.md or a user decision names
  the item as held.
- **Derived and UNVERIFIED srcs (P11(c), P15).** They must name an input; an UNVERIFIED src grades
  min(0.5, its lowest named input) and 0 if it says ASSUMED. Code, config, `calc/`, `eval/`, `cycle/`, `cycles/`,
  `tools/`, STATE.md, backlog.md, CYCLE.md, README files, `research/INDEX.md` and the src's own kind of file are not
  inputs. The integrity red team reads every derived:/UNVERIFIED: src an item adds or changes and refutes one whose
  named inputs neither state the value nor hold its arithmetic's inputs, or that describes an assumption without the
  word ASSUMED; a refuted src returns to ASSUMED. For a P15(b) record it checks n is at least the method row's trial
  count.
  *Transfers (P23(c)).* A value taken from a measured distribution of another task, population, device or setting
  keeps min(0.5, inputs) only if the source measures the same quantity (the src names it and lists the setting
  differences), or the src names both quantities, names an input that states the direction of the difference, and sets
  v on the side of the source estimate that does not raise the score. Otherwise it opens `ASSUMED:`. "Taken as",
  "mapped", "proxy" or "judgement" satisfy neither, and no ruling, review or cycle log is a reason for a mapping. This
  applies to srcs an item adds or changes; a grade an audit lowers is an honest regression.
  *Grade rises (P24(d)).* `python3 -m calc.sources --raised-since <base>` lists every src whose grade rose. The
  integrity red team reads every rise in its item's files and re-fetches every rise on a `z87*` spec, a `safety.*`
  leaf or a summand carrying 25% or more of its subtree, plus at least 5 others; it refutes a src whose page was not
  read here or does not state the value, and the src returns to its base form. The integration audit lists the rises
  against the cycle base.
  *Declared values (P36(c), from the integration that lands P36's analyst item).* A `calc.metrics.DECLARED` metric (it
  returns one params leaf as is) whose read-set grade is 0 gets confidence 0, not the 0.25 floor. `calc.sources` WARNs
  on a DECLARED true leaf whose derived:/UNVERIFIED: src names neither a sourced bool data spec nor a P15(b) record; the
  integration audit lists the WARNs, and the red team reads each listed src under P15. *R-DSP-7 inputs (P36(a)).* The
  pose and calibration srcs name `registration_region`, the tag positions and the statistic their source reports; the
  red team refutes a src computed over another region or from a lower statistic.
- **Summed subtrees (P13).** latency.fast, latency.vlm, mass.head and power.items each enter every read set once,
  value-weighted (a grade-0 summand weighs at least 5% of the subtree total); a negative summand zeroes the subtree.
  The integrity red team opens the src of every summand carrying 25% or more of its subtree's weight and flags any
  grade-0 summand lowered, zeroed, removed or folded without a new source.
  *Failing subtree (P23(a), amends P13 clause 4 and P14(a)).* A subtree that is missing, empty, or has any leaf that is
  not a summand (`calc.metrics.is_summand`) fails: its metric is None, it enters every declaring read set and Evidence %
  as one entry at grade 0 (FAIL0), `calc.sources` ERRORs naming it, and the simulator refuses the tier with no latency
  fallback (`sim_<tier>.json` carries `refused`, R-AI-4..8 get credit 0 and the card is never logged). Commentary goes
  in a `note:` key. *Inert constants (P23(d), until B-46).* A model.yaml change that raises a constant's grade reports
  private sims for both tiers (100 runs, seed 7) at the old value, the new value and the ends of its range; if they are
  byte-identical, the gain is logged as evidence-only and each tier's score change is reported net of it, with the
  history note "inert-constant gain, not progress".
  *Drawn estimate floors (P17, `cycles/c005/rule-review/P17.md`).* A head-mass summand named in
  `calc.sources.ESTIMATE_FLOORS` (today LoFi `mass.head.carrier`, from `build/lofi/cad/estimate.json`) may not sit below
  the drawn floor E = solid volume of the on-head printed parts x 1.27 g/cm3, rounded down to 0.1 g (25.9 g today).
  `calc.sources` ERRORs (P17) on a missing, non-DRYRUN or stale estimate file, a missing covered leaf, or a leaf below E
  whatever its src kind, unless a valid MEASURED record backs the leaf. The file never enters a grade or a score; no
  `build/` path or DRYRUN file is ever a src input. An open leaf ERROR at cycle end puts a designer item first in the
  next plan (raise v to at least E, src stays ASSUMED naming the weighing test, logged as an honest regression). E falls
  only when the drawing changes and the file is regenerated; lowering a covered leaf to no less than the new E is then
  no P13 flag, and the red team refutes an E drop from anything but geometry (P17 clause 8).
  *Worn cells (P32, `cycles/c005/rule-review/P32.md`).* R-WER-2 is min(belt term, `power.worn.<record id>.runtime_h` of
  every cell in `calc.metrics.WORN_CELLS`). A worn leaf is one leaf, not a summand (missing or not a number above 0:
  FAIL0); R-WER-2's grade is the minimum over its terms; a src reaching a refused spec ERRORs. The red team refutes
  raising a `power.worn` value without a new MEASURED or same-load source; the integration audit lists `power.worn` diffs.
  *Latency fallback earns nothing (P20, amends P14(a); P23(a)4 governs where they differ).* A scored simulator file
  whose design has a latency.fast or latency.vlm subtree that does not sum to a positive number, or a step path that is
  neither fast nor vlm, is refused (P19 clause (f)): R-AI-4..8 get credit 0 and `eval.score --log` exits non-zero.
- **Response, vote and poll time (P29, `cycles/c005/rule-review/P29.md`; each part lands whole, code, leaves and
  checks at one integration).** (a) model.yaml gets one key, `alert_response_s` (render to stop, per modality: glance
  5.12 s cv 0.26, speech and tone 5.10 s cv 0.41, an ASSUMED transfer), and `commit_grace` moves into model.yaml. Only a
  source that measures this quantity with a head-worn presentation may lower a part, never a transfer or the user's
  M30 timing; neither key changes without P29(a)4's sweep. (b) A tier with `k_confirm` >= 2 holds a `latency.fast.vote`
  of at least (k - 1) x max(capture, S), S being the per-pass stages its `derived:` src names as `params:` leaves. A missing or
  short vote, or `k_confirm` < 2, is a `calc.sources` ERROR (P29); the vote is charged once, through latency.fast.
  (c) Polled VLM channels (`{v, src}` path leaves, `ai.vlm_poll_s`, poll sampling) land with B-84.

Run at least one red-team-heavy item every third cycle: an audit of the requirements, the simulator or a design
against new research.

## Running a cycle

A cycle is three workflow scripts. Each workflow runs at most min(16, CPUs − 2) agents at once: 2 on a 4-CPU
container. The cap is per workflow, so the **split form** runs every item as its own workflow at the same time.

**Split form** (most agents at once; the orchestrating session runs the steps):

```
1  Workflow({scriptPath: "arglasses/cycle/plan.workflow.js",
             args: {cycle: N, today: "YYYY-MM-DD", max_items: 6, reserved: ["bench/"]}})
       -> {rationale, deferred, items}
2  one call per item, all in the same message, so they run concurrently:
   Workflow({scriptPath: "arglasses/cycle/item.workflow.js", args: {cycle: N, today, item: <items[i]>}})
       -> {id, status, report: "cycles/cNNN/<id>.md", counts, quality, issues_left, followups, summary}
3  Workflow({scriptPath: "arglasses/cycle/integrate.workflow.js",
             args: {cycle: N, today, rationale, deferred, results: [<step 2 results>], side_lanes: [...]}})
```

**Single call** (unattended; the items share one workflow's cap):

```
Workflow({scriptPath: "arglasses/cycle/cycle.workflow.js", args: {cycle: <N>, today: "<YYYY-MM-DD>", max_items: 4, reserved: []}})
```

`cycle.workflow.js` composes the same three scripts, so there is one copy of every prompt. Every agent reads
`cycle/BRIEF.md` first.

**Concurrency rule.** Items run at the same time, so a check run must not write to `eval/`. Agents check with
`ARGLASSES_OUT=$(mktemp -d)`, which redirects the simulator's and the scorer's output. Only the integrator writes
`eval/`. The scorer reads a simulator file only if it is live-tagged, seed 7, written with the current params, model
and procedures, and (for `--log`) 300 runs; otherwise R-AI-4..8 read "refused (P19)" and `eval.score --log` exits
without writing (P19, `cycles/c005/rule-review/P19.md`). The integration auditor reruns the simulator privately and
fails the audit on any mismatch with `eval/sim_<tier>.json`.

Then commit:
`git add arglasses && git commit -m "arglasses: cycle <N> - <one line>" && git push`.

### Side lanes

A long item that does not fit in one cycle (a bench, a CAD kit, a runtime) can run as a side lane: one agent outside
the workflow, with its own red-team pass when it lands. Its row goes under "In progress (side lane)" in `backlog.md`,
and its path prefixes are passed to the workflow as `args.reserved` (for example `{reserved: ["bench/"]}`) so the
planner cannot assign them. When the lane lands, the next cycle's integrator scores it like any other item.

`cycle/verify.workflow.js` is a ready-made side lane: `args: {slug, today, focus}`. Two verifiers check the
UNVERIFIED and recalled values of `research/<slug>.md` and `data/<slug>.yaml` against primary sources. An auditor then
re-opens a sample of their changes and appends a verification log to the note. Run one per note, all at once.

`cycle/run-cycle.md` is a prompt you can paste into a fresh session, or use for a scheduled task, to run the next
cycle unattended.

## Scores so far

See `eval/history.jsonl` (one line per cycle) and the top of `STATE.md`.
