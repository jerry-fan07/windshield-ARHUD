"""Session logs as JSONL: one header line, then one line per Obs or Alert.

    {"type": "header", "procedure": "WL-1", "design": "lofi", "started": "2026-12-04T10:00:00", "note": "..."}
    {"type": "obs", "t": 12.3, "kind": "object", "step": "mm_primer_f", "data": {"label": "GAPDH-F 10uM"},
     "t_cap": 12.1, "channel": "text", "conf": 0.93}
    {"type": "alert", "t": 12.4, "level": "ALERT", "alert_type": "wrong_object", "step": "...", "message": "..."}
    {"type": "truth", "error": "omit_probe", "t": 300.0, "deadline": 420.0}      # optional, for scoring a recording

The same format is written by the simulator export, by a live session, and by hand-labelled recordings, so an engine
change can be replayed against all of them.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from ..events import Alert, Obs


def write_session(path: str | Path, header: dict, obs: list[Obs], alerts: list[Alert] | None = None,
                  truth: list[dict] | None = None) -> None:
    with Path(path).open("w") as f:
        f.write(json.dumps({"type": "header", **header}) + "\n")
        for o in obs:
            f.write(json.dumps({"type": "obs", **asdict(o)}) + "\n")
        for a in alerts or []:
            d = asdict(a)
            d["alert_type"] = d.pop("type")
            f.write(json.dumps({"type": "alert", **d}) + "\n")
        for t in truth or []:
            t = dict(t)
            if "type" in t:  # the record's own "type" key is reserved for the line kind
                t["error_type"] = t.pop("type")
            f.write(json.dumps({"type": "truth", **t}) + "\n")


def read_session(path: str | Path) -> tuple[dict, list[Obs], list[Alert], list[dict]]:
    header, obs, alerts, truth = {}, [], [], []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        typ = d.pop("type")
        if typ == "header":
            header = d
        elif typ == "obs":
            obs.append(Obs(**d))
        elif typ == "alert":
            d["type"] = d.pop("alert_type")
            alerts.append(Alert(**d))
        elif typ == "truth":
            truth.append(d)
    obs.sort(key=lambda o: o.t)
    return header, obs, alerts, truth
