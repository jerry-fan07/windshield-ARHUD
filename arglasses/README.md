# arglasses: AR glasses with a proactive work assistant

A program to design, build and keep improving **physical AR glasses for hands-busy, error-intolerant work**: wet lab bench
work and aircraft maintenance first. Similar jobs (GMP manufacturing, electronics rework, field service) come next. The
glasses carry a **proactive AI** that knows the procedure and watches the work from the wearer's viewpoint. It gives
just-in-time cues and **catches errors in real time, before they become irreversible**. It also keeps the record.

This sits beside the windshield AR HUD project in this repository and borrows its method: requirements with acceptance
criteria, numbers that come from scripts, and a tag on every value that is not yet sourced or measured.

## Two tracks

| Track | Budget (complete build, market price of every part) | Intent |
|---|---|---|
| **LoFi** (`designs/lofi/`) | ≤ $1,000 | Buildable now from bought parts. Head-locked, glanceable display. Strong sensing for the errors that matter. Phone/laptop the user already owns and cloud API spend are excluded but tracked separately. |
| **HiFi** (`designs/hifi/`) | ≤ $10,000 | World-locked overlays registered to the work (well-level on a 96-well plate, fastener-level on an airframe). Daylight-capable for ramp work. Eye tracking. Fully on-prem AI option. |

Owned items from the HUD project (Jetson Orin NX 16 GB, x86 mini PCs) may be reused. They are still costed at market
price, so a design stays reproducible by someone who owns nothing.

## The recursive improvement cycle

Each cycle runs: **plan → execute (research / design / software / calc) → red-team review → integrate → score →
backlog**. The scorer (`eval/score.py`) turns the designs' parameters, BOMs and simulator results into a single
scorecard against `requirements/requirements.yaml`. A cycle succeeds if the score or the evidence quality rises, or a
named risk is retired. The protocol is in [`CYCLE.md`](CYCLE.md). The agent workflow that runs one cycle is
[`cycle/cycle.workflow.js`](cycle/cycle.workflow.js). Cycle logs are in [`cycles/`](cycles/).

## Layout

| Path | What |
|---|---|
| `STATE.md` | Current snapshot: scores, top risks, what the next cycle should attack (rewritten every cycle) |
| `backlog.md` | Prioritised work items with owners (role) and acceptance checks |
| `requirements/` | Use cases (`use-cases.md`) and machine-readable requirements (`requirements.yaml`) |
| `research/` | One note per topic with sources, date seen and confidence tags (see `research/README.md`) |
| `data/` | Structured component and fact records the designers pick from (see `data/README.md`) |
| `designs/{lofi,hifi}/` | `design.md`, `params.yaml` (every number with a source tag), `bom.csv` |
| `calc/` | Physics and budget models: see-through contrast, camera resolving power, mass, runtime, latency |
| `assistant/` | The proactive assistant: procedure model, state tracker, error detectors, alert policy, error-injection simulator, tests |
| `eval/` | `score.py`, generated `scorecard.md`, `history.jsonl` (one line per cycle) |
| `cycle/` | The workflow script and prompts that run a cycle |

## Running things

```
cd arglasses
bash tools/setup.sh                      # python deps, build123d (CAD), OpenCV + Tesseract (perception bench)
python3 -m pytest -q                     # tests
python3 -m assistant.sim.run             # simulate both designs -> eval/sim_*.json
python3 -m eval.score                    # scorecard -> eval/scorecard.md
python3 -m assistant.session --export WL-1 --design lofi --inject omit_probe --out s.jsonl   # a simulated session
python3 -m assistant.session --replay s.jsonl                                               # replay it through the engine
python3 research/make_index.py           # rebuild research/INDEX.md
```

## Tags (as in the HUD plans)

- `ASSUMED`: a design assumption, to be replaced by the named measurement or source.
- `UNVERIFIED`: from a secondary source, or a primary source that could not be read.
- `MEASURED`: measured on our hardware; the log is linked.
- Prices are "last seen" on the date given and are not quotes.

## Safety

Research and prototyping. Before anything here is worn at a lab bench or on an aircraft, it must pass the site's own safety
review. The assistant is an **aid**, never the inspector of record. A required inspection, a sign-off or a QA release
stays with the certificated person. Eye protection rules (ANSI Z87.1 / EN 166) apply to every design.

## Dashboard

A private progress dashboard (scores vs claimed, evidence, largest gaps, simulated catch rates) is refreshed after
each cycle from `python3 -m eval.export_dashboard` (writes `eval/dashboard/*.json`; the page source is
`eval/dashboard/index.html`).
