import numpy as np

from assistant.procedure import load_all
from assistant.sim.perception import p_at_least
from assistant.sim.trace import make_trace


def test_p_at_least():
    assert abs(p_at_least(1, 1, 0.3) - 0.3) < 1e-12
    assert abs(p_at_least(2, 2, 0.5) - 0.25) < 1e-12
    assert p_at_least(0, 5, 0.1) == 1.0


def test_trace_injects_and_orders():
    rng = np.random.default_rng(0)
    for p in load_all():
        for e in p.errors:
            tr = make_trace(p, rng, [e])
            assert len(tr.injected) == 1
            inj = tr.injected[0]
            assert inj.deadline >= inj.t - 1e-9, (p.id, e.id)
            starts = [s.start for s in tr.steps]
            assert starts == sorted(starts)


def test_sim_deterministic(tmp_path, monkeypatch):
    from assistant.sim import run
    a = run.simulate("lofi", runs=5, seed=3, write=False)
    b = run.simulate("lofi", runs=5, seed=3, write=False)
    assert a["summary"] == b["summary"]
