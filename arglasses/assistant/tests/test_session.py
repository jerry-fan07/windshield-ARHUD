import numpy as np

from assistant.engine import Engine
from assistant.perception import ListSource, read_session, write_session
from assistant.procedure import load_all
from assistant.session import run
from assistant.sim.perception import Perception
from assistant.sim.run import policy_for
from assistant.sim.trace import make_trace
from calc.params import load_params, load_requirements


def test_replay_matches_in_memory_run(tmp_path):
    proc = next(p for p in load_all() if p.id == "WL-1")
    params = load_params("lofi")
    rng = np.random.default_rng(11)
    inject = [e for e in proc.errors if e.id in ("omit_probe", "vol_water")]
    tr = make_trace(proc, rng, inject)
    obs = Perception(params, load_requirements()["reference"], proc, rng).observe(tr)
    a1 = run(Engine(proc, policy_for(params)), ListSource(obs), until=tr.duration + 30)
    f = tmp_path / "s.jsonl"
    write_session(f, {"procedure": "WL-1", "design": "lofi"}, obs, a1, [{"error": "omit_probe"}])
    header, obs2, alerts2, truth = read_session(f)
    a2 = run(Engine(proc, policy_for(params)), ListSource(obs2), until=tr.duration + 30)
    assert [(a.t, a.level, a.type, a.step) for a in a1] == [(a.t, a.level, a.type, a.step) for a in a2]
    assert [(a.level, a.type, a.step) for a in alerts2] == [(a.level, a.type, a.step) for a in a1]
    assert header["procedure"] == "WL-1" and truth[0]["error"] == "omit_probe"
