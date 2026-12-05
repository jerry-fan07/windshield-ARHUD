"""Dry-run outputs: every file written begins with DRYRUN (acceptance 6); layout rules from the item brief."""

import sys
from pathlib import Path


REG = Path(__file__).resolve().parents[1]
if str(REG) not in sys.path:
    sys.path.insert(0, str(REG))

import hifi_common as C  # noqa: E402
import hifi_dryrun as D  # noqa: E402


def test_quick_dryrun_writes_only_dryrun_files(tmp_path):
    r = D.run(tmp_path, quick=True)
    files = sorted(p for p in tmp_path.rglob("*") if p.is_file())
    assert {p.name for p in files} == {"dryrun_results.json", "dryrun_report.md", "fm5_synthetic.csv"}
    for p in files:
        assert p.read_text().startswith("DRYRUN\n"), p
    back = C.read_dryrun_json(tmp_path / "dryrun_results.json")
    assert back["DRYRUN"] is True and back["findings"] == r["findings"]
    assert "MEASURED:" not in (tmp_path / "dryrun_report.md").read_text()


def test_committed_outputs_begin_with_dryrun():
    out = REG / "out"
    files = [p for p in out.rglob("*") if p.is_file()] if out.exists() else []
    for p in files:
        assert p.read_text().startswith("DRYRUN\n"), p


def test_no_package_markers_in_build_tree():
    build = C.ARGLASSES / "build"
    assert not (build / "__init__.py").exists()
    assert not (build / "hifi" / "__init__.py").exists()


def test_write_dryrun_adds_marker_once(tmp_path):
    p = C.write_dryrun(tmp_path / "a.txt", "x\n")
    q = C.write_dryrun(tmp_path / "b.txt", "DRYRUN\nx\n")
    assert p.read_text() == q.read_text() == "DRYRUN\nx\n"
    assert C.read_dryrun(p) == "x\n"
