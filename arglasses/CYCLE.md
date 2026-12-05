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
   **Procedures are rule inputs** (adopted cycle 3, `cycles/c003/rule-review/P3.md`). The scored procedure set is
   every file a scored simulator block loads, plus `SETTINGS` in `assistant/procedure.py`. Today that is
   `assistant.procedure.load_all()`, i.e. `assistant/procedures/*.yaml`; it covers `assistant/procedures/real/*.yaml`
   from the cycle a scored block loads them.
   (1) *Log every change.* Each change to the set goes under "Rule changes" in the cycle log: a file added, removed,
   renamed or replaced; any key of a step or an error; `setting`; or `SETTINGS`. The entry gives private-sim
   before/after (100 runs, seed 7) for both tiers: score, claimed, R-AI-4..8,
   `sensitivity.ask_probability_matching.recall`, and the asks/h of each procedure touched
   (`per_procedure.<id>.asks_per_hour`). A change to comments, `src` or `note` text only is logged as "text only",
   with no run.
   (2) *Source world values.* A changed value other than a `verify` list cites a source or says `ASSUMED: <what would
   replace it>`. A source is a `requirements/use-cases.md` row, an SOP page, or a `data/` record. `verify` lists are
   engine configuration: they need the run in (1) but no source.
   (3) *No overrides.* A procedure may not override an `assistant/sim/model.yaml` constant: `procedure.validate`
   rejects any step check-dict key that is a top-level key of model.yaml (today `value.in_view`, which
   `sim/perception.py` reads in place of the ASSUMED `in_view_display`).
   (4) *Enforcement.* The integration audit's `git diff <base> --` path list includes `assistant/procedures/`,
   `assistant/procedure.py`, `assistant/sim/`, `assistant/replay/` and `assistant/engine.py` (P16). A non-empty diff
   on those paths needs a matching Rule-changes entry. A changed numeric constant or default in `assistant/sim/*.py` counts as a model constant.
   (5) *Derived `verify` is separate*: deriving `verify` from `errors[].commit` is a separate engine rule change,
   proposed only after B-28 makes ASK compliance follow ASK precision, with the run in (1).
   (6) *Baseline.* The cycle-3 log records the set at the cycle-3 base commit as the baseline, not as reviewed values:
   every severity, rate, `dur_s` and sensing geometry in it is ASSUMED; the `verify` lists are cycle-0 authoring.
4. **Honest regressions are progress.** A score that falls because an optimistic number was corrected is a good cycle.
   The cycle log says so.
5. **Safety invariants.** No design drops ANSI Z87.1 eye protection. The assistant never signs off, never closes an
   RII and never tells a person a step is airworthy; it reports what it saw. Nothing head-worn exceeds IEC 62471
   exempt-group limits for IR illumination. `build/lofi/safety/` and `build/hifi/safety/` are permanently reserved for the user's
   wear-gate records (`cycles/c003/rule-review/P5.md`): no work item owns them, only the user adds files there, and
   the red team refutes any agent change to them. A wear gate that reads "open" means the user's records are complete
   and bound to the design revision; it is not a safety approval and never changes a score.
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
- **Dry runs are not measurements.** Every file that a dry run, mock or replay writes begins with the line `DRYRUN`.
  A MEASURED src has the form `MEASURED: measurements/<tier>/<file>.yaml#<id>` (P2(a), `designs/README.md`);
  `calc.sources.measurement()` grades every other form, and any file marked DRYRUN, 0. The grader cannot check two
  things, so the integrity red team does: the record was first committed after STATE.md "Build status" records
  delivery of the measured part (order id and date), and its readings are honest (unit serial, instrument, date and
  value match a real session). Every measurement record names, in `backs:`, the one params leaf or
  `data/<file>.yaml#<id>.<spec_key>` it backs; `measurement()` grades it 0 when cited from another site (P15(c)). A
  true/false leaf may cite a record only in P15(b)'s form (value 1 or 0, stat `min`, readings each 1 or 0, a design.md
  line naming the method and the leaf; never `ai.policy.*`).
  **No log backs `safety.z87` (P12).** No `MEASURED` token, and no token beginning `measurements/` or `build/`, may
  appear anywhere in the safety.z87 src chain (hops through `data/` records included); if one does, R-SAF-1
  hard-fails with the reason "(P12)". The marking read on the delivered protector (LoFi M26, HiFi GOGGLE-MARK) is the
  user's wear-gate record in `build/<tier>/safety/wear-gate.yaml` only; it never raises a grade. It can only lower
  one: a user read that is not `pass`, a missing Z87+ mark or another product sends the next plan a designer item
  that sets `safety.z87.v` false or replaces the protector line. The z87 grade rises only through a maker page read
  on a host the user allows (a STATE.md user decision); planners schedule no retries of the refused hosts.
  As-worn impact needs an accredited-lab report or a site safety acceptance record.
- **Derived and UNVERIFIED srcs (P11(c), P15).** They must name an input; an UNVERIFIED src grades
  min(0.5, its lowest named input) and 0 if it says ASSUMED. Code, config, `calc/`, `eval/`, `cycle/`, `cycles/`,
  `tools/`, STATE.md, backlog.md, CYCLE.md, README files, `research/INDEX.md` and the src's own kind of file are not
  inputs. The integrity red team reads every derived:/UNVERIFIED: src an item adds or changes and refutes one whose
  named inputs neither state the value nor hold its arithmetic's inputs, or that describes an assumption without the
  word ASSUMED; a refuted src returns to ASSUMED. For a P15(b) record it checks n is at least the method row's trial
  count.
- **Summed subtrees (P13).** latency.fast, latency.vlm, mass.head and power.items each enter every read set once,
  value-weighted (a grade-0 summand weighs at least 5% of the subtree total); a negative summand zeroes the subtree.
  The integrity red team opens the src of every summand carrying 25% or more of its subtree's weight and flags any
  grade-0 summand lowered, zeroed, removed or folded without a new source.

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
`eval/`.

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
