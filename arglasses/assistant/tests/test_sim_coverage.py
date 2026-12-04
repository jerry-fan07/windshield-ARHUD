"""Camera coverage is drawn once per event (B-17 part 2).

model.yaml defines in_view and in_view_display as the chance the item or display is in the camera field at the moment
of use. The read rate of a perfectly legible label or display must therefore equal that chance, not
p_at_least(k, n, in_view x frame success), which treats coverage as independent per frame.
"""
import numpy as np

from assistant.procedure import Procedure, Step
from assistant.sim import perception as perception_mod
from assistant.sim.perception import Perception
from assistant.sim.trace import make_trace
from calc.params import load_params, load_requirements

N_STEPS, N_TRACES = 100, 60  # 6,000 events per check


def _proc(**step):
    steps = [Step(id=f"s{i}", name=f"step {i}", dur_s=(10.0, 10.0), **step) for i in range(N_STEPS)]
    return Procedure(id="COV", title="coverage test", setting="lab_bench", steps=steps, errors=[])


def _perception(proc, rng, text=1.0, code=1.0, mis=0.0):
    """A Perception isolated from the designs' channel blocks, with the frame-level decode success forced."""
    p = Perception(load_params("lofi"), load_requirements()["reference"], proc, rng)
    p.ch, p.k, p.tool_kinds = {"text": {"frames": 5}, "barcode": {}}, 2, set()
    p.p_text_frame = lambda char_mm, dist_mm: (text, mis)
    p.p_barcode_frame = lambda module_mm, dist_mm: code
    return p


def _observe(proc, seed, **frame):
    rng = np.random.default_rng(seed)
    perc = _perception(proc, rng, **frame)
    obs, events = [], 0
    for _ in range(N_TRACES):
        tr = make_trace(proc, rng, [])
        obs += perc.observe(tr)
        events += len(tr.steps)
    assert events >= 5000
    return obs, events


def test_value_read_rate_equals_in_view_display(monkeypatch):
    monkeypatch.setattr(perception_mod, "IN_VIEW_DISPLAY", 0.6)
    proc = _proc(value={"kind": "pipette_volume", "expected": 10.0, "tol": 0.5})
    obs, events = _observe(proc, 1)
    reads = sum(o.kind == "value" and o.data["value"] == 10.0 for o in obs)
    assert abs(reads / events - 0.6) <= 0.02, reads / events
    assert all(o.kind != "value" or o.data["value"] == 10.0 for o in obs)  # no misreads with perfect OCR


def test_object_read_rate_equals_in_view_and_misreads_need_view(monkeypatch):
    monkeypatch.setattr(perception_mod, "IN_VIEW", 0.85)
    proc = _proc(object={"label": "Reagent A", "char_mm": 2.5, "dist_mm": 400, "barcode": False})
    obs, events = _observe(proc, 2)
    reads = [o for o in obs if o.kind == "object"]
    assert abs(len(reads) / events - 0.85) <= 0.02, len(reads) / events
    assert {o.channel for o in reads} == {"text"}
    # OCR never confirms, every frame misreads: a misread (emitted half the time) is only possible in view
    obs, events = _observe(proc, 3, text=0.0, mis=1.0)
    misreads = sum(o.kind == "object" and o.data["label"] == "MISREAD" for o in obs)
    assert abs(misreads / events - 0.85 * 0.5) <= 0.02, misreads / events


def test_label_and_code_share_one_in_view_draw(monkeypatch):
    monkeypatch.setattr(perception_mod, "IN_VIEW", 0.85)
    proc = _proc(object={"label": "Reagent B", "char_mm": 2.5, "dist_mm": 400, "barcode": True})
    obs, events = _observe(proc, 4)
    reads = [o for o in obs if o.kind == "object"]
    # one shared draw: 0.85; separate draws for label and code would give 1 - 0.15^2 = 0.9775
    assert abs(len(reads) / events - 0.85) <= 0.02, len(reads) / events
    assert {o.channel for o in reads} == {"barcode"}  # the code alone confirms every read here
    obs, _ = _observe(proc, 5, code=0.0)
    assert {o.channel for o in obs if o.kind == "object"} == {"text"}


def test_real_frame_functions_do_not_apply_coverage_again(monkeypatch):
    """With the real per-frame models (not forced), a large, legible display and label must still read at exactly the
    coverage rate: coverage multiplied back into the frame functions would give in_view x p_at_least(k, n, in_view)."""
    monkeypatch.setattr(perception_mod, "IN_VIEW_DISPLAY", 0.6)
    monkeypatch.setattr(perception_mod, "IN_VIEW", 0.85)
    proc = _proc(value={"kind": "pipette_volume", "expected": 10.0, "tol": 0.5, "char_mm": 20.0, "dist_mm": 300},
                 object={"label": "Reagent C", "char_mm": 20.0, "dist_mm": 300, "barcode": False})
    rng = np.random.default_rng(6)
    p = Perception(load_params("lofi"), load_requirements()["reference"], proc, rng)
    p.ch, p.k, p.tool_kinds = {"text": {"frames": 5}}, 2, set()  # real p_text_frame, no override
    assert p.p_text_frame(20.0, 300)[0] > 0.99
    obs, events = [], 0
    for _ in range(N_TRACES):
        tr = make_trace(proc, rng, [])
        obs += p.observe(tr)
        events += len(tr.steps)
    values = sum(o.kind == "value" and o.data["value"] == 10.0 for o in obs)
    labels = sum(o.kind == "object" for o in obs)
    assert abs(values / events - 0.60) <= 0.02, values / events
    assert abs(labels / events - 0.85) <= 0.02, labels / events


def test_simulate_is_deterministic_for_a_seed():
    from assistant.sim.run import simulate
    a = simulate("hifi", runs=3, seed=5, write=False)
    b = simulate("hifi", runs=3, seed=5, write=False)
    assert a == b
    assert {"per_channel", "asks", "modality", "sensitivity"} <= set(a)
