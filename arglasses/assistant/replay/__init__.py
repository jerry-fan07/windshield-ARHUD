"""Replays of the assistant engine on real, published procedure timelines (unscored evidence; see README.md).

Every file a replay writes begins with the line DRYRUN (CYCLE.md, "Dry runs are not measurements"). Corpora are
cached outside the repository and read as data only: JSON and CSV are parsed, nothing from a corpus is imported or
executed, and no corpus file is committed.
"""
