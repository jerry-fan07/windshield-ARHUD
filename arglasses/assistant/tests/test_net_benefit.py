"""Net benefit over an unaided wearer, reported and not scored (cycles/c003/rule-review/P9.md; acceptance tests (1)-(8)).

gain = a(1-s) - s c (1-a); c* = a(1-s) / (s(1-a)), null when a = 1. The report reads sim_<tier>.json from out_dir()
and writes net_benefit_<tier>.json beside it; nothing in calc/ or eval/ reads it, so no score moves.
"""
import ast
import builtins
import itertools
import json
import os
import pathlib
import random
import subprocess
import sys

import numpy as np
import pytest

from assistant.sim import egress, net_benefit as nb
from assistant.sim.run import simulate
from calc.params import ROOT, load_requirements
from eval.score import score_tier

TIERS = ("lofi", "hifi")
A_GRID = [i / 20 for i in range(21)]
C_GRID = [i / 10 for i in range(11)]
S_GRID = list(nb.S_POINTS) + [0.1, 0.9]


def _eval_snapshot():
    return {p.name: p.stat().st_mtime_ns for p in (ROOT / "eval").glob("*") if p.is_file()}


@pytest.fixture(scope="module", autouse=True)
def _eval_untouched():
    """Every write in this module goes to a temporary out_dir, never eval/."""
    before = _eval_snapshot()
    yield
    assert _eval_snapshot() == before, "a test in test_net_benefit.py wrote into eval/"


@pytest.fixture(scope="module")
def sims():
    """Small in-memory simulator outputs (write=False), one per tier."""
    return {t: simulate(t, runs=10, seed=7, write=False) for t in TIERS}


def _modes(sim):
    return nb.modes(sim)


def test_report_names_the_step_tag_of_the_sim_it_read(sims):
    """The report copies the scored mode's step tag ("live" since the cycle-4 P4b 6 switch); an output without one
    predates the switch and is oracle."""
    for t in TIERS:
        assert sims[t]["step_tag"] == "live"
        assert nb.report(sims[t])["sim"]["step_tag"] == "live"
        old = {k: v for k, v in sims[t].items() if k != "step_tag"}
        assert nb.report(old)["sim"]["step_tag"] == "oracle"


# ---------------------------------------------------------------- (1)
def test_gain_at_zero_complacency_is_a_times_one_minus_s(sims):
    for a, s in itertools.product(A_GRID, S_GRID):
        assert nb.gain(a, s, 0.0) == pytest.approx(a * (1 - s), abs=1e-12)
    for t in TIERS:
        ms = _modes(sims[t])
        assert ms
        for m, b, s in itertools.product(ms, nb.BASES, nb.S_POINTS):
            g = nb.gain(m[b], s, 0.0)
            assert g == pytest.approx(m[b] * (1 - s), abs=1e-12) and g >= 0, (t, m["error"], b, s)


# ---------------------------------------------------------------- (2)
def test_gain_never_exceeds_a(sims):
    for a, s, c in itertools.product(A_GRID, S_GRID, C_GRID):
        assert nb.gain(a, s, c) <= a + 1e-12
    for t in TIERS:
        for m, b, s, c in itertools.product(_modes(sims[t]), nb.BASES, nb.S_POINTS, C_GRID):
            assert nb.gain(m[b], s, c) <= m[b] + 1e-12


# ---------------------------------------------------------------- (3)
def test_a_zero_with_complacency_loses_and_breaks_even_at_zero():
    for s, c in itertools.product(S_GRID, [x for x in C_GRID if x > 0]):
        assert nb.gain(0.0, s, c) < 0
    for s in S_GRID:
        assert nb.c_star(0.0, s) == 0


# ---------------------------------------------------------------- (4)
def test_gain_is_zero_at_c_star_and_c_star_is_null_at_a_one(sims):
    for a, s in itertools.product([x for x in A_GRID if x < 1] + [0.001, 0.999], S_GRID):
        cs = nb.c_star(a, s)
        assert cs is not None and abs(nb.gain(a, s, cs)) < 1e-9
        if cs > 0:  # the gain falls through zero at c*
            assert nb.gain(a, s, cs * 0.9) > 0 > nb.gain(a, s, cs * 1.1)
    for s in S_GRID:
        assert nb.c_star(1.0, s) is None
        assert all(nb.gain(1.0, s, c) == pytest.approx(1 - s) for c in C_GRID)
    for t in TIERS:
        rep = nb.report(sims[t])
        for row, b in itertools.product(rep["per_mode"], nb.BASES):
            for s in nb.S_POINTS:
                cs = row[b]["c_star"][str(s)]
                assert (cs is None) == (row[b]["a"] >= 1), (t, row["mode"], b)


def test_shares_are_severity_weighted_and_name_their_modes():
    sim = {"tier": "x", "seed": 1, "summary": {"runs": 1}, "per_procedure": {
        "P": {"modes": [dict(proc="P", error="never", type="omission", severity=3, n=5, before_commit=0.0, protected=0.0),
                        dict(proc="P", error="always", type="omission", severity=1, n=5, before_commit=1.0, protected=1.0),
                        dict(proc="P", error="half", type="omission", severity=2, n=5, before_commit=0.5, protected=0.5)]}}}
    rep = nb.report(sim)
    cell = rep["summary"]["protected"]["0.5"]
    assert cell["share_c_star_lt_0.1"] == 0.5 and cell["modes_c_star_lt_0.1"] == ["P:never"]
    assert cell["share_c_star_lt_0.3"] == 0.5
    cell = rep["summary"]["protected"]["0.25"]  # c*(0.5, 0.25) = 3
    assert cell["modes_c_star_lt_0.3"] == ["P:never"]
    assert [m["mode"] for m in rep["backlog_design_items"]["modes"]] == ["P:never"]
    assert rep["backlog_design_items"]["modes"][0]["n"] == 5
    thr = rep["backlog_design_items"]["a_threshold"]  # 0.3 * 0.5 / (0.5 + 0.15) = 0.2308: c*(a, 0.5) < 0.3 iff a < thr
    assert thr == pytest.approx(0.15 / 0.65, abs=1e-4)
    for a in (0.0, 0.2, thr - 1e-3):
        assert nb.c_star(a, nb.FLAG_S) < nb.FLAG_C
    for a in (thr + 1e-3, 0.3, 0.5):
        assert nb.c_star(a, nb.FLAG_S) > nb.FLAG_C
    row = next(r for r in rep["per_mode"] if r["mode"] == "P:always")
    assert row["protected"]["c_star"] == {"0.25": None, "0.5": None, "0.75": None}
    assert json.loads(json.dumps(rep)) == rep  # null, not inf or NaN, in the JSON


# ---------------------------------------------------------------- (5)
def _scores(reqs):
    out = {}
    for t in TIERS:
        r = score_tier(t, reqs)
        out[t] = dict(score=r["score"], claimed=r["claimed"],
                      rows=[(x["id"], x["value"], x["credit"], x["conf"], x["grade"]) for x in r["rows"]])
    return out


def test_score_is_identical_with_and_without_the_report_files(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))
    for t in TIERS:
        simulate(t, runs=5, seed=7, write=True)
    reqs = load_requirements()
    without = _scores(reqs)
    for t in TIERS:
        assert nb.run_tier(t) is not None
    egress.main(["--runs", "2"])  # design consistency is test_egress_off.py (a)'s job; here only the file matters
    names = {p.name for p in tmp_path.iterdir()}
    assert {"net_benefit_lofi.json", "net_benefit_hifi.json", "egress_off.json"} <= names
    assert _scores(reqs) == without


# ---------------------------------------------------------------- (6)
def test_nothing_in_calc_or_eval_imports_or_reads_net_benefit():
    for d in ("calc", "eval"):
        for f in (ROOT / d).rglob("*.py"):
            assert "net_benefit" not in f.read_text(), f"{f.relative_to(ROOT)} mentions net_benefit"


def test_module_imports_no_rng_and_no_requirements():
    tree = ast.parse(pathlib.Path(nb.__file__).read_text())
    mods, names = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
    assert not mods & {"random", "numpy", "secrets"}, mods
    assert not names & {"default_rng", "random", "load_requirements", "Generator"}, names


def test_run_creates_no_rng_and_reads_only_the_sim_file(tmp_path, monkeypatch, sims):
    for t in TIERS:
        (tmp_path / f"sim_{t}.json").write_text(json.dumps(sims[t]))
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))

    def boom(*a, **k):
        raise AssertionError("net_benefit drew random numbers")
    for mod, attr in ((np.random, "default_rng"), (np.random, "random"), (np.random, "rand"), (random, "random"),
                      (random, "Random"), (random, "uniform")):
        monkeypatch.setattr(mod, attr, boom)
    reads = []
    real_read, real_open = pathlib.Path.read_text, builtins.open
    monkeypatch.setattr(pathlib.Path, "read_text", lambda self, *a, **k: reads.append(str(self)) or real_read(self, *a, **k))
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: reads.append(str(f)) or real_open(f, *a, **k))
    assert nb.main([]) == 0
    monkeypatch.undo()
    assert sorted(pathlib.Path(r).name for r in reads) == ["sim_hifi.json", "sim_lofi.json"], reads
    assert not any("requirements" in r for r in reads)
    for t in TIERS:
        rep = json.loads((tmp_path / f"net_benefit_{t}.json").read_text())
        assert rep["tier"] == t and rep["sim"]["runs"] == 10


# ---------------------------------------------------------------- (7)
GRADE = "from calc.metrics import sim_model_grade; print(repr(sim_model_grade()))"


def test_sim_model_grade_unchanged_by_net_benefit(tmp_path, sims):
    for t in TIERS:
        (tmp_path / f"sim_{t}.json").write_text(json.dumps(sims[t]))
    env = dict(os.environ, ARGLASSES_OUT=str(tmp_path))
    plain = subprocess.run([sys.executable, "-c", GRADE], cwd=ROOT, env=env, check=True, capture_output=True,
                           text=True).stdout
    # this test process has imported net_benefit already, so "without" is a fresh interpreter that never imports it
    code ="import assistant.sim.net_benefit as nb; assert nb.main([]) == 0; " + GRADE
    after = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, check=True, capture_output=True,
                           text=True).stdout
    assert plain.strip() and after.strip().splitlines()[-1] == plain.strip()
    assert (tmp_path / "net_benefit_lofi.json").exists()


# ---------------------------------------------------------------- (8)
def test_calc_sources_output_unchanged_by_the_report_files(tmp_path, sims):
    """No new calc.sources error: its output is the same with and without the report files in out_dir. (The other
    half of (8), the full suite, is `python3 -m pytest -q`.)"""
    env = dict(os.environ, ARGLASSES_OUT=str(tmp_path))
    run = lambda: subprocess.run([sys.executable, "-m", "calc.sources"], cwd=ROOT, env=env, capture_output=True,
                                 text=True)
    before = run()
    for t in TIERS:
        (tmp_path / f"sim_{t}.json").write_text(json.dumps(sims[t]))
    subprocess.run([sys.executable, "-m", "assistant.sim.net_benefit"], cwd=ROOT, env=env, check=True,
                   capture_output=True)
    after = run()
    assert (tmp_path / "net_benefit_hifi.json").exists()
    assert (after.returncode, after.stdout, after.stderr) == (before.returncode, before.stdout, before.stderr)
