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
| B-7 | researcher | Measurement plan: the bench and hangar experiments that would replace the largest ASSUMED constants, with the equipment, protocol, sample sizes and analysis. | `research/measurement-plan.md` |
| B-8 | builder | LoFi physical build kit: printable clip/mount CAD (parametric), a wiring diagram, a bring-up script for the camera + compute + display chain. | `build/lofi/` with CAD source, STL export instructions, a bring-up script that runs without the hardware (dry-run) |

| B-9 | analyst | Source `cue_prevention` in `assistant/sim/model.yaml`: the error reduction from just-in-time AR/HUD cues vs none (e.g. Tang et al. 2003 assembly study and later AR-guidance studies), mapped onto "a pre-cue before a risky step". | value carries a source; the mapping from the study's setting to ours is stated |

## Done

| Id | Cycle | Item |
|---|---|---|
| B-5 | 0 | Pre-cue prevention overlay in the simulator (`sim_prevented`, `sim_protected`), requirement R-AI-8; effect size `cue_prevention` still ASSUMED |
| B-6 | 0 | Perception source interface, JSONL session record/replay, `python3 -m assistant.session` (replay and simulated export) |
| B-0 | 0 | Program machinery: requirements, calc, scorer, engine, simulator, 8 procedures, cycle workflow, bootstrap research |
