# Prompt: run the next arglasses improvement cycle

Paste this into a Claude Code session on this repository, or use it as the prompt of a scheduled task.

---

You are running the next cycle of the arglasses recursive improvement program in `arglasses/` (read
`arglasses/README.md` and `arglasses/CYCLE.md`).

1. Read the last line of `arglasses/eval/history.jsonl` to find the last cycle number N. This cycle is N+1.
2. Make sure the branch is up to date (`git pull --ff-only` on the working branch), and run `bash arglasses/tools/setup.sh`
   (dependencies; idempotent).
3. Run the cycle workflow:
   `Workflow({scriptPath: "arglasses/cycle/cycle.workflow.js", args: {cycle: N+1, today: "<today's date>", max_items: 3, reserved: [<path prefixes of any side lane listed
   under "In progress" in backlog.md>], build_tracks: [<tracks that STATE.md "Build status" lists as build-triggered,
   e.g. "lofi">]}})`
   and wait for it to finish.
4. Check `cd arglasses && python3 -m pytest -q` passes and `arglasses/cycles/cycle-<N+1>.md` exists.
5. Commit everything under `arglasses/` with the integrator's commit message, then push.
6. Reply with the score change per track and the next focus from `arglasses/STATE.md`.

Stop and report instead of committing if tests fail, if the integrator reverted more than one item, or if any score
dropped by more than 15 points without an "honest regression" explanation in the cycle log.
