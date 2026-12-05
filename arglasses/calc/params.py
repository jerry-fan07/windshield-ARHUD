"""Load a design's params.yaml, where each number is either a bare value or {v, src, tag}.

A bare value counts as ASSUMED. The loader keeps the source of every leaf, so the scorer can report how much of a
design rests on sources rather than assumptions.
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent


def out_dir() -> Path:
    """Where the simulator and scorer write their outputs: eval/, or $ARGLASSES_OUT for a private check run
    (concurrent cycle items use one each, so they never race on eval/sim_*.json or eval/scorecard.md)."""
    d = os.environ.get("ARGLASSES_OUT")
    if not d:
        return ROOT / "eval"
    p = Path(d)
    p.mkdir(parents=True, exist_ok=True)
    return p


@dataclass
class Leaf:
    path: str
    v: Any
    src: str | None
    tag: str | None

    @property
    def grade(self) -> float:
        """1.0 sourced or measured, 0.5 unverified or derived from sourced values, 0.0 assumed or missing."""
        src = (self.src or "").strip()
        tag = (self.tag or "").upper()
        if tag in ("ASSUMED",) or src.upper().startswith("ASSUMED") or not src:
            return 0.0
        if tag in ("UNVERIFIED", "CONFLICT") or src.upper().startswith("UNVERIFIED"):
            return 0.5
        return 1.0


@dataclass
class Params:
    tier: str
    raw: dict
    leaves: dict[str, Leaf] = field(default_factory=dict)

    def get(self, path: str, default: Any = None) -> Any:
        leaf = self.leaves.get(path)
        return default if leaf is None else leaf.v

    def has(self, path: str) -> bool:
        return path in self.leaves

    def subtree(self, prefix: str) -> dict[str, Leaf]:
        p = prefix.rstrip(".") + "."
        return {k[len(p):]: v for k, v in self.leaves.items() if k.startswith(p)}


def _is_leaf_dict(d: Any) -> bool:
    return isinstance(d, dict) and "v" in d and set(d) <= {"v", "src", "tag", "note"}


def _walk(node: Any, path: str, out: dict[str, Leaf]) -> None:
    if _is_leaf_dict(node):
        out[path] = Leaf(path, node["v"], node.get("src"), node.get("tag"))
    elif isinstance(node, dict):
        for k, v in node.items():
            _walk(v, f"{path}.{k}" if path else str(k), out)
    elif isinstance(node, list) and node and all(_is_leaf_dict(x) or isinstance(x, dict) for x in node):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", out)
    else:
        out[path] = Leaf(path, node, None, None)


def load_params(tier: str, path: Path | None = None) -> Params:
    path = path or ROOT / "designs" / tier / "params.yaml"
    raw = yaml.safe_load(path.read_text())
    leaves: dict[str, Leaf] = {}
    _walk(raw, "", leaves)
    return Params(tier, raw, leaves)


@dataclass
class BomLine:
    item: str
    ref_id: str
    qty: float
    unit_usd: float
    source: str
    seen: str
    owned: bool
    head_worn: bool
    notes: str
    # optional bom.csv column (cycles/c003/rule-review/P10.md §3): part (the default when empty), shipping or tool.
    # calc.metrics.bom_kind() decides how a line counts; R-BUD-1 counts part lines only.
    kind: str = "part"

    @property
    def total(self) -> float:
        return self.qty * self.unit_usd


def load_bom(tier: str, path: Path | None = None) -> list[BomLine]:
    path = path or ROOT / "designs" / tier / "bom.csv"
    lines = []
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("item") or row["item"].startswith("#"):
                continue
            lines.append(BomLine(
                item=row["item"].strip(),
                ref_id=(row.get("ref_id") or "").strip(),
                qty=float(row.get("qty") or 1),
                unit_usd=float(row.get("unit_usd") or 0),
                source=(row.get("source") or "").strip(),
                seen=(row.get("seen") or "").strip(),
                owned=(row.get("owned") or "").strip().lower() in ("1", "true", "yes", "y"),
                head_worn=(row.get("head_worn") or "").strip().lower() in ("1", "true", "yes", "y"),
                notes=(row.get("notes") or "").strip(),
                kind=(row.get("kind") or "").strip().lower() or "part",
            ))
    return lines


def load_requirements(path: Path | None = None) -> dict:
    path = path or ROOT / "requirements" / "requirements.yaml"
    return yaml.safe_load(path.read_text())
