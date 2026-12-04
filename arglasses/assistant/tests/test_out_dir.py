"""ARGLASSES_OUT redirects simulator and scorer outputs, so concurrent check runs never touch eval/."""
import json
import os
import subprocess
import sys

from calc.params import ROOT


def test_out_dir_redirects_sim_and_scorecard(tmp_path):
    before = {p.name: p.stat().st_mtime_ns for p in (ROOT / "eval").glob("*") if p.is_file()}
    env = dict(os.environ, ARGLASSES_OUT=str(tmp_path))
    subprocess.run([sys.executable, "-m", "assistant.sim.run", "--tier", "lofi", "--runs", "3"], cwd=ROOT, env=env, check=True)
    subprocess.run([sys.executable, "-m", "eval.score", "--quiet"], cwd=ROOT, env=env, check=True)
    assert json.loads((tmp_path / "sim_lofi.json").read_text())["summary"]["runs"] == 3
    assert (tmp_path / "scorecard.md").exists()
    after = {p.name: p.stat().st_mtime_ns for p in (ROOT / "eval").glob("*") if p.is_file()}
    assert before == after, "a redirected run wrote into eval/"


def test_log_refused_when_redirected(tmp_path):
    env = dict(os.environ, ARGLASSES_OUT=str(tmp_path))
    r = subprocess.run([sys.executable, "-m", "eval.score", "--quiet", "--log"], cwd=ROOT, env=env,
                       capture_output=True, text=True)
    assert r.returncode != 0 and "history" in (r.stderr + r.stdout)
