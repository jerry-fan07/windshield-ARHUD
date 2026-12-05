"""Pilot study tooling (backlog B-47): score labelled pilot sessions into R-AI-4..8.

    score.py   session JSONL + sidecar JSON -> summary.json (estimates, bounds, n, n_eff, DE, coverage, sensitivities)
    export.py  simulated sessions + sidecars from the simulator's own path, marked DRYRUN, to check the scorer

Formats, CLI and the protocol's open points: README.md in this directory. The protocol is
research/pilot-protocol.md (sections 5.2-5.5, 6.1, 7.1-7.2).
"""

# Bumped on any change to matching, estimators, bounds, coverage or the sidecar format. Preregistration (protocol 7.5
# item 1) records it with the commit hash.
SCORER_VERSION = "b47-1.0"
