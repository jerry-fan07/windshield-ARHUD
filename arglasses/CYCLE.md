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
| 1 | **Planner** | 1 | STATE, backlog, scorecard (largest weighted gaps), last cycle log, research index | nothing | 3–5 work items, each with a role, the files it owns, an acceptance check and the expected score effect |
| 2 | **Worker** | one per item | whatever the item needs, plus the web | only the files its item owns | what changed, the claims it made (each with a source), the open questions |
| 3 | **Red team** | one per item | the worker's files and claims, plus the web | the same item's files, only to correct a refuted claim | a verdict per claim (confirmed / refuted / unverifiable), the fixes it made, the issues left |
| 4 | **Integrator** | 1 | everything | `STATE.md`, `backlog.md`, `cycles/cycle-NNN.md`, `eval/*` (via the scripts) | score before/after, what was retired, what is next |

Worker roles: `researcher` (research notes and data records), `designer-lofi`, `designer-hifi` (a track's `design.md`,
`params.yaml`, `bom.csv`), `engineer` (`assistant/` code, simulator, tests), `analyst` (`calc/`, `requirements/`,
`assistant/sim/model.yaml`), `builder` (CAD, build guides, firmware/software for real hardware under `build/`).

## Rules

1. **Disjoint ownership.** A work item lists the files it may write. Two items in one cycle never share a file.
   `STATE.md`, `backlog.md`, `cycles/` and `eval/` belong to the integrator.
2. **Every number has a source.** Use `{v, src}` in YAML and a source column in the BOM. `src` is a URL, a
   `data/<file>.yaml#<id>` record, `MEASURED: <log>`, `derived: <how>`, or `ASSUMED: <what would replace it>`. A bare
   number is ASSUMED. The scorer weights each requirement's credit by the evidence behind it, so assumptions score
   little and sourcing them is real progress.
3. **No score gaming.** To change a requirement's target, weight or zero, or a constant in
   `assistant/sim/model.yaml`, you need a source, and the change must be listed in the cycle log under "Rule
   changes". The red team checks every such change first. Editing the simulator or scorer so that it favours one
   design is a refuted claim.
4. **Honest regressions are progress.** A score that falls because an optimistic number was corrected is a good cycle.
   The cycle log says so.
5. **Safety invariants.** No design drops ANSI Z87.1 eye protection. The assistant never signs off, never closes an
   RII and never tells a person a step is airworthy; it reports what it saw. Nothing head-worn exceeds IEC 62471
   exempt-group limits for IR illumination.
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
- **Build readiness**: once a track scores above 70, at least one item per cycle moves it toward a physical build:
  CAD, a wiring diagram, a bring-up script, a test plan with the equipment needed.

Run at least one red-team-heavy item every third cycle: an audit of the requirements, the simulator or a design
against new research.

## Running a cycle

From Claude Code, with this repository open:

```
Workflow({scriptPath: "arglasses/cycle/cycle.workflow.js", args: {cycle: <N>, today: "<YYYY-MM-DD>", max_items: 4, reserved: []}})
```

Then commit:
`git add arglasses && git commit -m "arglasses: cycle <N> - <one line>" && git push`.

### Side lanes

A long item that does not fit in one cycle (a bench, a CAD kit, a runtime) can run as a side lane: one agent outside
the workflow, with its own red-team pass when it lands. Its row goes under "In progress (side lane)" in `backlog.md`,
and its path prefixes are passed to the workflow as `args.reserved` (for example `{reserved: ["bench/"]}`) so the
planner cannot assign them. When the lane lands, the next cycle's integrator scores it like any other item.

`cycle/run-cycle.md` is a prompt you can paste into a fresh session, or use for a scheduled task, to run the next
cycle unattended.

## Scores so far

See `eval/history.jsonl` (one line per cycle) and the top of `STATE.md`.
