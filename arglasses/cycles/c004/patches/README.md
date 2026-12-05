# Cycle 4 patches for the integrator

Apply in this order. Paths differ: run each `git apply` from the directory named.

| Patch | From | Source item | When |
|---|---|---|---|
| `p16-score-replay-line.patch` | repo root (`arglasses/eval/score.py` paths) | replay-r-ai-7 | Always: the R-AI-7 row prints the CaptainCook4D replay value (DRYRUN, unscored). Run the replay for both tiers before `eval.score`. |
| `grading-rules-c4-score-docstring.patch` | `arglasses/` | grading-rules-c4 | Always, after the P16 patch: P13 and P15 docstring lines in `eval/score.py`. |
| `p14b-none-entries.patch` | `arglasses/` | grading-rules-c4 (P14(b) analyst half) | Only in the same integration as sim-p4b-switch-c4's `Perception.tool_ranges` change (landed). Acceptance: a new `calc/test_read_sets.py::test_p14_b_uncounted_entries_are_none` passes, `test_uncounted_tool_entries_raise_nothing` stays green, and the honest scorecards do not move. |

`git apply --check` passed for all three on the shared tree on 2026-12-05 (orchestrator). Each needs its Rule-changes
entry in `cycles/cycle-004.md`.
