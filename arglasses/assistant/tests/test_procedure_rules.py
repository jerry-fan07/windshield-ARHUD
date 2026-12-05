"""Procedures are rule inputs (CYCLE.md Rule 3 (3); cycles/c003/rule-review/P3.md owner item B).

A procedure may not override an assistant/sim/model.yaml constant: procedure.validate rejects any step check-dict key
that is a top-level key of model.yaml (today value.in_view, which sim/perception.py reads in place of the ASSUMED
in_view_display). Tests (i)-(iii) of the owner item; (iv) is the full suite.
"""
import copy

import pytest
import yaml

from assistant.procedure import HERE, load, load_all

MODEL_KEYS = sorted(yaml.safe_load((HERE / "sim" / "model.yaml").read_text()))
SCORED = sorted((HERE / "procedures").glob("*.yaml"))
REAL = sorted((HERE / "procedures" / "real").glob("*.yaml"))

# One step per check-dict kind, each valid on its own, so the only fault a test adds is the model.yaml key.
BASE = {
    "id": "RULE-T",
    "title": "rule test",
    "setting": "lab_bench",
    "steps": [
        {"id": "pick", "name": "pick", "dur_s": [5, 10],
         "object": {"label": "Reagent A", "char_mm": 2.0, "dist_mm": 400, "barcode": False}},
        {"id": "set", "name": "set", "dur_s": [5, 10],
         "value": {"kind": "volume_ul", "expected": 10.0, "tol": 0.5, "char_mm": 3.0, "dist_mm": 400}},
        {"id": "plate", "name": "plate", "dur_s": [5, 10], "wells": {"n": 8}},
        {"id": "wait", "name": "wait", "dur_s": [5, 10], "timer": {"warn_s": 5, "max_s": 10}},
        {"id": "tally", "name": "tally", "dur_s": [5, 10],
         "count": {"what": "fasteners", "expected": 4, "size_mm": 6, "dist_mm": 500}},
        {"id": "look", "name": "look", "dur_s": [5, 10],
         "detail": {"what": "cotter pin", "size_mm": 1.0, "dist_mm": 500}},
    ],
    "errors": [],
}
KINDS = {s["id"]: next(k for k in ("object", "value", "wells", "timer", "count", "detail") if k in s)
         for s in BASE["steps"]}


def _write(tmp_path, d, name="p.yaml"):
    f = tmp_path / name
    f.write_text(yaml.safe_dump(d, sort_keys=False))
    return f


def _with_key(step_id: str, key: str, value=1.0) -> dict:
    d = copy.deepcopy(BASE)
    step = next(s for s in d["steps"] if s["id"] == step_id)
    step[KINDS[step_id]][key] = value
    return d


def test_base_fixture_loads(tmp_path):
    """Control: the fixture is valid, so a failure below is caused by the added key alone."""
    p = load(_write(tmp_path, BASE))
    assert [s.id for s in p.steps] == list(KINDS)


def test_model_keys_include_in_view():
    """The bypass P3 names: value.in_view, read by sim/perception.py in place of model.yaml in_view_display."""
    assert "in_view" in MODEL_KEYS and "in_view_display" in MODEL_KEYS


# ---------------------------------------------------------------- (i)
def test_value_in_view_fails_load(tmp_path):
    with pytest.raises(AssertionError, match=r"value\.in_view"):
        load(_write(tmp_path, _with_key("set", "in_view", 1.0)))


def test_value_in_view_in_a_scored_procedure_fails_load(tmp_path):
    """The same key added to a committed scored procedure (a copy in tmp_path) fails too."""
    src = next(f for f in SCORED if any("value" in s for s in yaml.safe_load(f.read_text())["steps"]))
    d = yaml.safe_load(src.read_text())
    next(s for s in d["steps"] if "value" in s)["value"]["in_view"] = 1.0
    with pytest.raises(AssertionError, match=r"in_view"):
        load(_write(tmp_path, d, src.name))


# ---------------------------------------------------------------- (ii)
@pytest.mark.parametrize("step_id", list(KINDS))
@pytest.mark.parametrize("key", MODEL_KEYS)
def test_every_model_key_in_any_check_dict_fails_load(tmp_path, key, step_id):
    with pytest.raises(AssertionError, match=key):
        load(_write(tmp_path, _with_key(step_id, key, 0.5)))


def test_key_set_is_read_from_model_yaml_at_validation_time(tmp_path, monkeypatch):
    """A key added to model.yaml is rejected without a code change; a key not in model.yaml is accepted."""
    import assistant.procedure as P

    sim = tmp_path / "sim"
    sim.mkdir()
    (sim / "model.yaml").write_text("new_constant: {v: 1.0, src: 'ASSUMED: test'}\n")
    d = _with_key("look", "new_constant", 1.0)
    f = _write(tmp_path, d)
    load(f)  # not a model key at the real model.yaml
    monkeypatch.setattr(P, "HERE", tmp_path)
    with pytest.raises(AssertionError, match="new_constant"):
        load(f)
    load(_write(tmp_path, _with_key("set", "in_view", 1.0), "q.yaml"))  # in_view is not a key of this model.yaml


# ---------------------------------------------------------------- (iii)
def test_scored_and_real_procedures_still_load():
    assert len(SCORED) == 8 and len(REAL) == 2
    for f in SCORED + REAL:
        load(f)
    assert len(load_all()) == 8


@pytest.mark.parametrize("f", SCORED + REAL, ids=lambda f: f.name)
def test_no_committed_check_dict_uses_a_model_key(f):
    d = yaml.safe_load(f.read_text())
    for s in d["steps"]:
        for k, v in s.items():
            if isinstance(v, dict):
                assert not set(v) & set(MODEL_KEYS), (f.name, s["id"], k)
