# Backlog

Ranked by expected score gain per effort. The integrator re-ranks this file every cycle. Ids are stable; never reuse one.
Format: `B-<n>` | role | item | acceptance.

## Ready

| Id | Role | Item | Acceptance |
|---|---|---|---|
| B-1 | designer-lofi | Replace the LoFi rev0 placeholder with a researched design. Choose the display, camera, compute, power, audio and eye protection from `data/` records and research notes, and give every number in params.yaml a `{v, src}`. Write design.md with a block diagram, the build steps, the catches and the first measurements. | params.yaml has no bare numbers; the BOM total is ≤ $1,000 with a source on every line; the scorecard evidence for LoFi is ≥ 50% |
| B-2 | designer-hifi | The same for HiFi (≤ $10,000). It must state how world-locked registration is achieved and how near-focus (≤ 1 m virtual image) or the focus mismatch is handled. | as B-1, ≤ $10,000 |
| B-3 | analyst | Source the simulator's model constants in `assistant/sim/model.yaml` from the literature (OCR accuracy vs character pixel height, egocentric object-in-view rates, ASR command accuracy vs noise, label association errors), or design the measurement that would replace each one. | ≥ 5 constants carry a source; the rest name a specific measurement |
| B-4 | analyst | Audit `requirements/requirements.yaml` against `research/display-human-factors.md` and the domain notes. Replace ASSUMED targets with sourced ones and list each change under "Rule changes". | ≥ 8 targets carry a source |
| B-5 | engineer | Model error *prevention* by pre-cues (an expected item or value shown before a risky step), separately from catching, and add a `sim_prevented` metric. | engine + sim + tests; the effect size is sourced or marked ASSUMED |
| B-6 | engineer | Add a perception adapter interface and a replay harness, so recorded real sessions (video + IMU + tool logs) can drive the engine exactly as the simulator does. | `assistant/perception/` with a base class, a JSONL replay source, tests |
| B-7 | researcher | Measurement plan: the bench and hangar experiments that would replace the largest ASSUMED constants, with the equipment, protocol, sample sizes and analysis. | `research/measurement-plan.md` |
| B-8 | builder | LoFi physical build kit: printable clip/mount CAD (parametric), a wiring diagram, a bring-up script for the camera + compute + display chain. | `build/lofi/` with CAD source, STL export instructions, a bring-up script that runs without the hardware (dry-run) |

## Done

| Id | Cycle | Item |
|---|---|---|
| B-0 | 0 | Program machinery: requirements, calc, scorer, engine, simulator, 8 procedures, cycle workflow, bootstrap research |
