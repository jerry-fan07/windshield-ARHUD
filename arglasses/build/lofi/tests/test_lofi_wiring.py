"""LoFi connection list and wiring diagram checks (build/lofi/wiring/; item lofi-route-c-cad, backlog B-8).

Pure Python: the list is checked against designs/lofi/bom.csv (ref_id and item text, never a line number) and the
data records it reads its lengths from.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
WIRING = LOFI / "wiring"
if str(WIRING) not in sys.path:
    sys.path.insert(0, str(WIRING))

import lofi_wiring as W  # noqa: E402

SCRIPT = WIRING / "lofi_wiring.py"
FFC_MAX_MM = 500            # plan item lofi-route-c-cad: the longest CSI/FFC run is at most 500 mm


def _bom() -> dict[str, list[str]]:
    with (ARGLASSES / "designs" / "lofi" / "bom.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out: dict[str, list[str]] = {}
    for r in rows:
        out.setdefault(r["ref_id"], []).append(r["item"])
    return out


def _spec(fname: str, rid: str, key: str):
    doc = yaml.safe_load((ARGLASSES / "data" / fname).read_text(encoding="utf-8"))
    recs = doc["records"] if isinstance(doc, dict) and "records" in doc else doc
    rec = {r["id"]: r for r in recs}[rid]
    v = rec["specs"][key]
    return v["v"] if isinstance(v, dict) else v


def test_list_covers_c1_to_c5_ble_and_cord():
    ids = [c.id for c in W.CONNECTIONS]
    assert ids == ["C1", "C2", "C3", "C4", "C5", "BLE", "CORD"]
    for c in W.CONNECTIONS:
        assert c.a.device and c.a.connector and c.b.device and c.b.connector, c.id
        assert c.worn in {"head", "belt", "head-to-belt", "pocket-to-belt"}, c.id
        assert {c.a.worn, c.b.worn} <= {"head", "belt", "pocket"}, c.id
        assert c.src.startswith(W.DESIGN), c.id
        assert c.length_mm is not None or c.length_src, c.id
        assert c.bom, c.id


def test_every_ref_id_is_in_the_bom_with_its_item_text():
    bom = _bom()
    for c in W.CONNECTIONS:
        for ref_id, item in c.bom:
            assert ref_id in bom, f"{c.id}: {ref_id} not in bom.csv"
            assert item in bom[ref_id], f"{c.id}: item text for {ref_id} differs from bom.csv"


def test_longest_csi_flex_run_is_at_most_500_mm():
    ffc = [c for c in W.CONNECTIONS if c.kind == "csi-ffc"]
    assert {c.id for c in ffc} == {"C1", "C3"}
    assert all(c.length_mm is not None for c in ffc)
    assert max(c.length_mm for c in ffc) <= FFC_MAX_MM
    c3 = W.by_id()["C3"]
    assert c3.length_mm == _spec("lofi-parts.yaml", "rpi-5-camera-cable-200mm", "length_mm")


def test_c2_length_follows_the_cat6_record():
    rec_m = _spec("lofi-parts.yaml", "monoprice-cat6-patch-7ft-2306", "length_m")
    c2 = W.by_id()["C2"]
    assert abs(c2.length_mm / 1000.0 - rec_m) <= 0.01
    assert c2.length_src == "data/lofi-parts.yaml#monoprice-cat6-patch-7ft-2306.length_m"
    assert c2.worn == "head-to-belt" and c2.bom[0][0] == "lofi-parts.yaml#monoprice-cat6-patch-7ft-2306"


def test_every_head_worn_signal_line_is_in_the_list():
    listed = {ref for c in W.CONNECTIONS if c.signal for ref, _ in c.bom}
    signal_lines = W.head_worn_signal_lines()
    assert signal_lines, "no head-worn signal line found in bom.csv"
    for ref_id, item in signal_lines:
        assert ref_id in listed, f"head-worn signal line missing: {item}"
    # the classification: what it calls passive is passive by its item text, and the known signal lines are in
    with (ARGLASSES / "designs" / "lofi" / "bom.csv").open(newline="", encoding="utf-8") as fh:
        head = [r for r in csv.DictReader(fh) if r["head_worn"].strip().lower() == "true"]
    passive = [r["item"] for r in head if W.PASSIVE_RE.search(r["item"])]
    assert len(passive) + len(signal_lines) == len(head)
    for word in ("spectacles", "retainer", "strap", "filament"):
        assert any(word in p.lower() for p in passive), word
    refs = {r for r, _ in signal_lines}
    assert {"cots-display-glasses.yaml#even-realities-g2", "sensing-compute-power.yaml#rpi-camera-module-3",
            "lofi-parts.yaml#arducam-lan-extension-kit-u6248", "lofi-parts.yaml#monoprice-cat6-patch-7ft-2306"} <= refs


def test_readme_holds_the_generated_diagram():
    text = (WIRING / "README.md").read_text(encoding="utf-8")
    block = text.split("<!-- WIRING-DIAGRAM:BEGIN -->\n```\n", 1)[1].split("```\n<!-- WIRING-DIAGRAM:END -->", 1)[0]
    assert block == W.render_text(), "wiring README diagram is stale: regenerate it from render_text()"
    for cid in ("C1", "C2", "C3", "C4", "C5", "BLE", "Chums"):
        assert cid in block, cid


def test_dot_is_well_formed():
    dot = W.render_dot()
    assert dot.startswith("graph lofi_wiring {") and dot.rstrip().endswith("}")
    assert dot.count("{") == dot.count("}")
    assert dot.count('"') % 2 == 0
    nodes = set(re.findall(r"^\s+(\w+) \[label=", dot, re.M))
    edges = re.findall(r"^\s+(\w+) -- (\w+) \[", dot, re.M)
    assert len(edges) == len(W.CONNECTIONS)
    for a, b in edges:
        assert a in nodes and b in nodes, (a, b)
    assert "style=dashed" in dot and "style=dotted" in dot          # BLE radio, retention cord


def test_cli_writes_dryrun_files_and_refuses_repo_paths(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), "--out", str(tmp_path)], capture_output=True, text=True,
                       cwd=ARGLASSES, timeout=60)
    assert r.returncode == 0, r.stderr
    for name in ("lofi_wiring.txt", "lofi_wiring.dot", "lofi_wiring.json"):
        lines = (tmp_path / name).read_text(encoding="utf-8").splitlines()
        assert lines[0] == "DRYRUN", name
        assert len(lines) > 5, name
    doc = json.loads((tmp_path / "lofi_wiring.json").read_text(encoding="utf-8").split("\n", 1)[1])
    assert doc["DRYRUN"] is True and len(doc["connections"]) == len(W.CONNECTIONS)
    assert all(e["bom"][0]["ref_id"] and e["bom"][0]["item"] for e in doc["connections"])
    for bad in (WIRING / "out", tmp_path / "measurements"):
        r = subprocess.run([sys.executable, str(SCRIPT), "--out", str(bad)], capture_output=True, text=True,
                           cwd=ARGLASSES, timeout=60)
        assert r.returncode == 2 and "refused" in r.stderr, bad
        assert not bad.exists()
