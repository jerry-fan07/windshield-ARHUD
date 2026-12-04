# Cycle 0: bootstrap

Date: 2026-12-04. Run by the orchestrating session directly, not through `cycle/cycle.workflow.js` (which this cycle
built).

## Summary

Built the program's machinery and the first research base:

- `requirements/use-cases.md`: eight scenarios (four wet lab, four aircraft maintenance). Each error to catch has its
  evidence and its commit point.
- `requirements/requirements.yaml`: 27 requirements with per-track targets, zero points and weights.
- `calc/metrics.py`: see-through contrast, PPD, focus mismatch, registration error, camera resolving power, motion
  blur, latency, mass, runtime. Every metric returns its derivation.
- `calc/sources.py`: a machine check of the evidence chain (design param → data record field → URL).
- `eval/score.py`: an evidence-weighted score. Each requirement's credit is multiplied by 0.25 + 0.75 × the
  evidence grade of its inputs, so a design cannot win on assumptions. "Claimed" is shown beside it.
- `assistant/`: procedure task graphs (8 YAMLs) and the online engine. The engine uses gate checks at commit points,
  pre-cues, timers and plate-map checks.
- The error-injection simulator. Its perception quality comes from each design's optics and sensors (character pixel
  height, focus, blur, channels). Its own constants are in `assistant/sim/model.yaml`.
- JSONL session record/replay, so recordings from real hardware run through the same engine.
- `CYCLE.md` and `cycle/cycle.workflow.js`: plan → execute → red team → integrate, with file ownership enforced.
- Research fan-out over 9 topics (`research/`, `data/`).

## Scores

| Track | Score | Claimed | Evidence |
|---|---|---|---|
| LoFi rev 0 placeholder | 24.0 | 96.2 | 0% |
| HiFi rev 0 placeholder | 24.8 | 99.3 | 0% |

The placeholders claim almost everything and prove nothing, which is the baseline the cycles start from.

## Rule changes

The blur requirement (R-SNS-3) was changed from absolute pixels during a 30°/s pan to blur as a share of the label
character height during a 10°/s reading fixation. The old form demanded a ≤ 1.4 ms exposure indoors, which no small
camera meets, and it did not measure what limits OCR. Both forms are ASSUMED.

## Issues found while building

- WebFetch cannot resolve vendor hosts from the sandbox, so research reads pages through search extracts. Values that
  could not be read in full are tagged accordingly.
- The first simulator gave near-zero false alarms. Label-association errors (reading the neighbouring item) and
  handheld displays facing away were added as tagged assumptions. Both are open to the red team.

## Next focus

Cycle 1: researched designs for both tracks citing `data/` records, sourced simulator constants, a requirements audit.
