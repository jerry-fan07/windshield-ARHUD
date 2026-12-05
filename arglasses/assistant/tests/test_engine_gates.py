"""Engine gate options for real timelines (assistant/engine.py GateOptions, backlog B-80) and the replay module that
evaluates them (assistant/replay/dag_gate.py), on inline fixtures: no corpus, no network.

- default options reproduce the engine's alerts before B-80 on a fixed episode (golden list below, produced by the
  engine at git 1eccb8a, before GateOptions existed);
- a deferred step-only ASK is dropped by a recognition or a confirmation inside the window and emitted at its due time
  otherwise;
- gate mode 'dag' opens only the started step's gate, checks transitive predecessors, and uses DAG distance;
- the end gate asks once per never-seen required step and never about a seen one;
- engine.Policy has no new field.
"""
import csv
import dataclasses
import json

import numpy as np
import pytest

from assistant import guard
from assistant.engine import Engine, GateOptions, Policy
from assistant.events import Obs
from assistant.procedure import ErrorMode, Procedure, Step, load_all


# ------------------------------------------------------------------------------------------- fixed episode
def episode_proc() -> Procedure:
    steps = [Step("s1", "Pick buffer", (5, 10), object={"label": "BUF-A"}),
             Step("s2", "Set volume", (5, 10), value={"kind": "pipette_volume", "expected": 50, "tol": 1}),
             Step("s3", "Mix", (5, 10)),
             Step("s4", "Incubate", (60, 90), timer={"warn_s": 60, "max_s": 90}),
             Step("s5", "Load plate", (10, 20), wells={"n": 4}, verify=["s1", "s2", "s3"]),
             Step("s6", "Count tips", (5, 10), count={"expected": 8, "what": "tips"}, verify=["s4"]),
             Step("s7", "Seal", (5, 10), detail={"what": "the seal edge"}, verify=["s5", "s6"]),
             Step("s8", "Record", (5, 10), verify=["s7"], required=False)]
    sev = {"s1": 3, "s2": 3, "s3": 3, "s4": 2, "s5": 3, "s6": 3, "s7": 3, "s8": 1}
    errors = [ErrorMode(f"{k}_e", "omission", k, "self_end", severity=v, rate=0.0) for k, v in sev.items()]
    return Procedure("T-1", "test episode", "lab_bench", steps, errors)


EPISODE = [Obs(1, "step_start", "s1"), Obs(2, "object", "s1", {"label": "BUF-A"}),
           Obs(5, "value", "s2", {"kind": "pipette_volume", "value": 55}, channel="text"),
           Obs(10, "step_start", "s4"), Obs(80, "step_start", "s5"), Obs(82, "well", "s5", {"well": 1, "expected": 1}),
           Obs(83, "well", "s5", {"well": 3, "expected": 2}), Obs(90, "count", "s6", {"n": 7}),
           Obs(95, "step_seen", "s8"), Obs(96, "step_seen", "s3"), Obs(100, "detail", "s7", {"ok": False}),
           Obs(101, "zone_breach", "s7"), Obs(102, "step_seen", "s2")]
TICKS = (20.0, 75.0, 99.0, 200.0)
_ASK_S3 = (80, "ASK", "unverified", "s3", "Before 'Load plate': I could not confirm 'Mix' was done. Please check.",
           {"check": "step", "gate": "s5"})
_ASK_S4 = (90, "ASK", "unverified", "s4",
           "Before 'Count tips': I could not confirm 'Incubate' was done. Please check.",
           {"check": "step", "gate": "s6"})
_HEAD = [(1, "CUE", "info", "s1", "Pick buffer: pick BUF-A", {}),
         (5, "ALERT", "wrong_value", "s2", "pipette_volume reads 55, expected 50",
          {"expected": 50, "seen": 55, "channel": "text"}),
         (5, "CUE", "info", "s2", "Set volume: set pipette_volume 50", {}),
         (75.0, "CUE", "timing", "s4", "Incubate: 30 s left", {}), _ASK_S3,
         (83, "ALERT", "wrong_well", "s5", "Dispensed into well 3, plate map says 2", {"well": 3, "expected": 2}),
         (90, "ALERT", "count", "s6", "Counted 7, expected 8", {"expected": 8, "seen": 7}), _ASK_S4,
         (90, "CUE", "info", "s6", "Count tips: expect 8 tips", {})]
_TAIL = [(100, "ALERT", "detail", "s7", "Check the seal edge", {}),
         (100, "CUE", "info", "s7", "Seal: check the seal edge", {}),
         (101, "ALERT", "aseptic", "s7", "Open vessel or hand left the cabinet", {})]
_SEQ = [(95, "ALERT", "sequence", s, f"'Record' started but '{n}' was not seen", {"seen": "s8"})
        for s, n in (("s2", "Set volume"), ("s3", "Mix"), ("s4", "Incubate"), ("s5", "Load plate"),
                     ("s6", "Count tips"), ("s7", "Seal"))]
# the engine at git 1eccb8a (no GateOptions) on EPISODE, for Policy() and Policy(trust_sequence=True)
GOLDEN = {False: _HEAD + _TAIL, True: _HEAD + _SEQ + _TAIL}


def run_episode(engine):
    out, ticks = [], list(TICKS)
    for o in EPISODE:
        while ticks and ticks[0] <= o.t:
            out += engine.tick(ticks.pop(0))
        out += engine.observe(o)
    for t in ticks:
        out += engine.tick(t)
    return out


def tuples(alerts):
    return [(a.t, a.level, a.type, a.step, a.message, a.evidence) for a in alerts]


@pytest.mark.parametrize("trust", [False, True])
def test_default_options_reproduce_todays_alerts_on_a_fixed_episode(trust):
    pol = Policy(trust_sequence=trust)
    for eng in (Engine(episode_proc(), pol), Engine(episode_proc(), pol, opts=GateOptions()),
                Engine(episode_proc(), pol, opts=GateOptions(step_ask_defer_s=0), preds=None)):
        assert tuples(run_episode(eng)) == GOLDEN[trust]
        assert eng.finish(300.0) == [] and eng.finish(400.0) == []  # finish() without options emits nothing
        assert eng.deferral == dict(held=0, dropped=0, emitted=0, end_flush=0)


def test_policy_has_no_new_field_and_options_are_validated():
    assert [f.name for f in dataclasses.fields(Policy)] == [
        "trust_sequence", "max_jump", "ask_min_severity", "cue_min_severity", "well_alerts", "well_evidence_frac"]
    assert GateOptions() == GateOptions(None, "list", False)
    for bad in (dict(gate_mode="graph"), dict(step_ask_defer_s=-1.0), dict(step_ask_defer_s=float("nan")),
                dict(step_ask_defer_s=True)):
        with pytest.raises(ValueError):
            GateOptions(**bad)
    with pytest.raises(dataclasses.FrozenInstanceError):
        GateOptions().end_gate = True
    p = chain()
    with pytest.raises(ValueError, match="not in"):
        Engine(p, opts=GateOptions(gate_mode="dag"), preds={"x9": ["a"]})
    with pytest.raises(ValueError, match="cycle"):
        Engine(p, opts=GateOptions(gate_mode="dag"), preds={"a": ["c"], "c": ["b"], "b": ["a"]})
    for opts in (None, GateOptions(), GateOptions(step_ask_defer_s=5.0, end_gate=True)):  # list mode ignores no DAG
        with pytest.raises(ValueError, match="gate_mode='dag'"):
            Engine(p, opts=opts, preds={"b": ["a"]})


# ------------------------------------------------------------------------------------------- deferral
def chain(n=3, sev=3) -> Procedure:
    """a -> b -> c ..., step-only checks, each step verifies the previous one."""
    ids = "abcdefgh"[:n]
    steps = [Step(k, f"Step {k.upper()}", (5, 10), verify=[ids[i - 1]] if i else []) for i, k in enumerate(ids)]
    return Procedure("T-2", "chain", "lab_bench", steps,
                     [ErrorMode(f"{k}_e", "omission", k, "self_end", severity=sev, rate=0.0) for k in ids])


def deferring(defer=20.0, **kw):
    return Engine(chain(), Policy(), opts=GateOptions(step_ask_defer_s=defer, **kw))


def test_deferred_ask_suppressed_by_a_confirmation_inside_the_window_and_emitted_after_it_otherwise():
    now = Engine(chain())  # without options: at the gate
    assert [(a.t, a.step) for a in now.observe(Obs(10, "step_start", "b")) if a.level == "ASK"] == [(10, "a")]

    e = deferring()
    assert [a for a in e.observe(Obs(10, "step_start", "b", channel="voice")) if a.level == "ASK"] == []
    assert e.tick(25.0) == [] and e.confirm("a", 26.0) == []  # the person confirms inside the window
    assert e.tick(31.0) == [] and e.finish(60.0) == []
    assert e.deferral == dict(held=1, dropped=1, emitted=0, end_flush=0)

    e = deferring()
    e.observe(Obs(10, "step_start", "b", channel="voice"))
    assert e.tick(29.9) == []
    out = e.tick(30.5)
    assert tuples(out) == [(30.0, "ASK", "unverified", "a",
                            "Before 'Step B': I could not confirm 'Step A' was done. Please check.",
                            {"check": "step", "gate": "b", "gate_t": 10, "deferred_s": 20.0,
                             "trigger_channel": "voice"})]
    assert e.tick(40.0) == [] and e.deferral["emitted"] == 1


def test_deferred_ask_is_dropped_by_a_recognition_strictly_before_its_due_time_only():
    e = deferring()
    e.observe(Obs(10, "step_start", "b"))
    assert e.observe(Obs(29.5, "step_seen", "a")) == []  # the recogniser's late report arrives in the window
    assert e.tick(31.0) == [] and e.deferral["dropped"] == 1

    e = deferring()
    e.observe(Obs(10, "step_start", "b"))
    out = e.observe(Obs(30.0, "step_seen", "a"))  # at the due time: too late, the held ASK goes out first
    assert [(a.t, a.step, a.level) for a in out] == [(30.0, "a", "ASK")]


def test_a_voice_start_of_the_verified_step_is_not_a_confirmation_and_finish_flushes_held_asks():
    e = deferring()
    e.observe(Obs(10, "step_start", "b"))
    e.observe(Obs(12, "step_start", "a"))  # "next" for a: position only (the simulated person says it when skipping)
    out = e.observe(Obs(31, "step_start", "c"))  # the ASK due at 30 is emitted before c is processed
    assert [(a.t, a.step, a.evidence["gate"]) for a in out if a.level == "ASK"][0] == (30.0, "a", "b")
    e = deferring(defer=100.0)
    e.observe(Obs(10, "step_start", "b"))
    out = e.finish(50.0)  # the session ends before the due time: emitted at the end
    assert [(a.t, a.step, a.evidence.get("end_flush")) for a in out] == [(50.0, "a", True)]
    assert e.deferral["end_flush"] == 1 and e.finish(60.0) == []


# ------------------------------------------------------------------------------------------- DAG gate
def fork() -> tuple[Procedure, dict]:
    """The replay fixture's graph: 1 -> 2 -> 5, 3 -> 4 -> 5, listed in canonical order; verify = DAG predecessors."""
    preds = {"n1": [], "n2": ["n1"], "n3": [], "n4": ["n3"], "n5": ["n2", "n4"]}
    steps = [Step(k, f"Node {k}", (5, 10), verify=list(v)) for k, v in preds.items()]
    return (Procedure("T-3", "fork", "lab_bench", steps,
                      [ErrorMode(f"{k}_e", "omission", k, "self_end", severity=3, rate=0.0) for k in preds]), preds)


def test_dag_mode_opens_only_the_started_steps_gate():
    p, preds = fork()
    ell = Engine(p)  # list mode: starting n3 (index 2) opens the gates of n1, n2 and n3
    assert [(a.step, a.evidence["gate"]) for a in ell.observe(Obs(0, "step_start", "n3")) if a.level == "ASK"] == [
        ("n1", "n2")]
    dag = Engine(p, opts=GateOptions(gate_mode="dag"), preds=preds)
    assert [a for a in dag.observe(Obs(0, "step_start", "n3")) if a.level == "ASK"] == []
    assert dag.s["n2"].started_t is None and not dag.s["n1"].asked
    # a legal reorder (3, 4, 1, 2, 5) with every step seen at its end: no ASK, no sequence ALERT
    trust = Engine(p, Policy(trust_sequence=True), opts=GateOptions(gate_mode="dag"), preds=preds)
    out = []
    for k, (s, e) in zip(["n3", "n4", "n1", "n2", "n5"], [(0, 10), (12, 20), (22, 30), (32, 40), (42, 50)]):
        out += trust.observe(Obs(s, "step_start", k))
        out += trust.observe(Obs(e, "step_seen", k))
    assert [a for a in out if a.level in ("ASK", "ALERT")] == []


def test_dag_gate_checks_transitive_predecessors_and_names_the_verify_list():
    p, preds = fork()
    e = Engine(p, opts=GateOptions(gate_mode="dag"), preds=preds)
    out = e.observe(Obs(5, "step_start", "n5"))
    asks = {(a.step, a.evidence["gate"], a.evidence.get("via")) for a in out if a.level == "ASK"}
    assert asks == {("n1", "n5", "n2"), ("n2", "n5", None), ("n3", "n5", "n4"), ("n4", "n5", None)}
    assert all(a.message.startswith("Before 'Node n5'") for a in out if a.level == "ASK")


def test_dag_distance_for_max_jump_and_sequence_alerts():
    p, preds = fork()
    ell = Engine(p, Policy(trust_sequence=True))
    assert ell.observe(Obs(1, "step_seen", "n5")) == [] and not ell.s["n5"].seen  # list index 4 > -1 + 3
    dag = Engine(p, Policy(trust_sequence=True), opts=GateOptions(gate_mode="dag"), preds=preds)
    out = dag.observe(Obs(1, "step_seen", "n5"))  # DAG distance 3 (n1 -> n2 -> n5): plausible
    assert dag.s["n5"].seen and {a.step for a in out if a.type == "sequence"} == {"n1", "n2", "n3", "n4"}
    short = Engine(p, Policy(max_jump=2), opts=GateOptions(gate_mode="dag"), preds=preds)
    assert short.observe(Obs(1, "step_seen", "n5")) == [] and not short.s["n5"].seen
    # a root of the other branch is a sequence ALERT in list mode, not in dag mode
    assert {a.step for a in Engine(p, Policy(trust_sequence=True)).observe(Obs(1, "step_seen", "n3"))} == {"n1", "n2"}
    assert Engine(p, Policy(trust_sequence=True), opts=GateOptions(gate_mode="dag"),
                  preds=preds).observe(Obs(1, "step_seen", "n3")) == []


def test_dag_mode_on_a_chain_equals_the_list_rule():
    """preds None = list order: the same recognitions accepted and the same ASKs and ALERTs (cues may differ: dag
    mode cues only the started step)."""
    p = chain(8)
    rng = np.random.default_rng(7)
    for trial in range(200):
        obs, t = [], 0.0
        for _ in range(12):
            t += float(rng.uniform(0, 5))
            obs.append(Obs(t, ["step_start", "step_seen"][int(rng.integers(2))], p.steps[int(rng.integers(8))].id))
        pol = Policy(trust_sequence=bool(trial % 2), max_jump=int(rng.integers(1, 4)))
        a, b = Engine(p, pol), Engine(p, pol, opts=GateOptions(gate_mode="dag"))
        oa = [x for o in obs for x in a.observe(o)]
        ob = [x for o in obs for x in b.observe(o)]
        key = sorted((x.t, x.level, x.type, x.step, x.evidence.get("check")) for x in oa if x.level != "CUE")
        assert key == sorted((x.t, x.level, x.type, x.step, x.evidence.get("check")) for x in ob if x.level != "CUE")
        assert {k for k, s in a.s.items() if s.seen} == {k for k, s in b.s.items() if s.seen}


# ------------------------------------------------------------------------------------------- end gate
def test_end_gate_asks_once_per_never_seen_required_step_and_never_for_a_seen_one():
    steps = [Step("a", "Recognised step", (5, 10)), Step("b", "Announced only", (5, 10)),
             Step("c", "Read step", (5, 10), object={"label": "TUBE"}), Step("d", "Optional", (5, 10), required=False),
             Step("e", "Minor", (5, 10)), Step("f", "Never touched", (5, 10)),
             Step("g", "Asked at a gate", (5, 10)), Step("h", "Gate", (5, 10), verify=["g"])]
    sev = dict(a=3, b=3, c=3, d=3, e=1, f=3, g=3, h=3)
    p = Procedure("T-4", "end", "lab_bench", steps,
                  [ErrorMode(f"{k}_e", "omission", k, "self_end", severity=v, rate=0.0) for k, v in sev.items()])
    obs = [Obs(1, "step_seen", "a"), Obs(2, "step_start", "b"), Obs(3, "object", "c", {"label": "TUBE"}),
           Obs(4, "step_start", "h")]  # b and h: voice "next" only, never seen; c: a positive reading
    off = Engine(p)
    for o in obs:
        off.observe(o)
    assert off.finish(100.0) == []
    e = Engine(p, opts=GateOptions(end_gate=True))
    gate_asks = [a for o in obs for a in e.observe(o) if a.level == "ASK"]
    assert [(a.step, a.evidence["gate"]) for a in gate_asks] == [("g", "h")]
    out = e.finish(100.0)
    assert tuples(out) == [(100.0, "ASK", "unverified", s, f"At the end: I did not see '{n}'. Please check it was done.",
                            {"check": "step", "gate": "end"}) for s, n in (("b", "Announced only"),
                                                                          ("f", "Never touched"), ("h", "Gate"))]
    assert e.finish(200.0) == []  # once only


def test_new_templates_pass_the_guard_over_all_procedures(monkeypatch):
    monkeypatch.setattr(guard, "STRICT", True)  # a violation raises inside Alert(...)
    pol = Policy(ask_min_severity=0, cue_min_severity=0)
    n = 0
    for p in load_all():
        steps = [dataclasses.replace(s, verify=[x.id for x in p.steps[:i]]) for i, s in enumerate(p.steps)]
        q = Procedure(p.id, p.title, p.setting, steps, p.errors, p.source)
        e = Engine(q, pol, opts=GateOptions(step_ask_defer_s=1.0, gate_mode="dag", end_gate=True))
        out = e.observe(Obs(1.0, "step_start", q.steps[-1].id)) + e.tick(5.0)
        out += Engine(p, pol, opts=GateOptions(end_gate=True)).finish(10.0)
        for a in out:
            assert guard.check(a.message) == [] and "guard" not in a.evidence, (p.id, a.message)
            n += a.level == "ASK"
    assert n > 50


# ------------------------------------------------------------------------------------------- replay module
TEXT = {201: "Pour-Pour the batter", 202: "Flip-Flip the pancake", 203: "Heat-Heat the pan", 204: "Oil-Oil the pan",
        205: "Serve-Serve on a plate"}
NODE = {1: 201, 2: 202, 3: 203, 4: 204, 5: 205}
SPANS = [(0, 10), (12, 20), (22, 30), (32, 40), (42, 50)]


def make_corpus(root):
    """The same shape as the CaptainCook4D annotations: 9_1 normal, 9_2 Missing Step (node 2), 9_3 legal reorder."""
    for d in ("task_graphs", "annotation_json", "annotation_csv", "metadata"):
        (root / d).mkdir(parents=True)
    graph = {"steps": {"0": "START", **{str(n): TEXT[NODE[n]] for n in NODE}, "7": "END"},
             "edges": [[0, 1], [0, 3], [1, 2], [3, 4], [2, 5], [4, 5], [5, 7]]}
    (root / "task_graphs" / "fixturepancakes.json").write_text(json.dumps(graph))
    (root / "annotation_json" / "step_idx_description.json").write_text(json.dumps({str(k): v for k, v in TEXT.items()}))

    def entries(order, missing=()):
        out, k = [], 0
        for n in order:
            if n in missing:
                out.append(dict(step_id=NODE[n], description=TEXT[NODE[n]], start_time=-1.0, end_time=-1.0,
                                errors=[dict(tag="Missing Step", description="skipped")]))
                continue
            s, e = SPANS[k]
            k += 1
            out.append(dict(step_id=NODE[n], description=TEXT[NODE[n]], start_time=float(s), end_time=float(e)))
        return out

    recs = [dict(recording_id="9_1", activity_id=9, is_error=False, step_annotations=entries([1, 2, 3, 4, 5])),
            dict(recording_id="9_2", activity_id=9, is_error=True, step_annotations=entries([1, 2, 3, 4, 5], {2})),
            dict(recording_id="9_3", activity_id=9, is_error=False, step_annotations=entries([3, 4, 1, 2, 5]))]
    (root / "annotation_json" / "error_annotations.json").write_text(json.dumps(recs))
    with open(root / "annotation_csv" / "activity_idx_step_idx.csv", "w", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["activity_idx", "activity_name", "step_indices"])
        w.writerow([9, "Fixture Pancakes", ",".join(str(i) for i in sorted(TEXT))])
    with open(root / "metadata" / "video_information.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["recording_id", "environment_id", "person_id", "duration(min)", "duration(sec)"])
        for rid, pid in (("9_1", 1), ("9_2", 2), ("9_3", 2)):
            w.writerow([rid, 1, pid, 1.0, 60.0])
    return root


@pytest.fixture()
def corpus(tmp_path):
    from assistant.replay import captaincook as cc
    return cc.load_corpus(make_corpus(tmp_path / "cc4d"))


def test_replay_dag_gate_on_the_fixture(corpus, tmp_path):
    from assistant.replay import captaincook as cc
    from assistant.replay import dag_gate as dg
    cases = {c.rec.id: c for c in dg.prepare(corpus)}
    trust = Policy(trust_sequence=True)
    for mode in ("dag", "all"):
        cls, opts = dg.options(mode, 19.0)
        c = cases["9_3"]  # legal reorder: 0 ASKs and 0 sequence ALERTs (cycles/c003/captaincook4d-replay.md issue 1)
        obs = cc.oracle_feed(c.rec)
        alerts, _ = dg.feed(c.proc, obs, trust, cls, opts, c.preds, dg.session_end(c.rec, obs))
        assert [a for a in alerts if a.level in ("ASK", "ALERT")] == []
    # the missing step: asked at its successor's gate (dag), and at the end (end gate) when no gate can reach it
    c = cases["9_2"]
    obs = cc.oracle_feed(c.rec)
    cls, opts = dg.options("dag", 19.0)
    alerts, _ = dg.feed(c.proc, obs, Policy(), cls, opts, c.preds, dg.session_end(c.rec, obs))
    assert [(a.step, a.evidence["gate"], a.t) for a in alerts if a.level == "ASK"] == [("n2", "n5", 32.0)]
    # options off: the module's feed loop is captaincook.replay exactly
    for c in cases.values():
        obs = cc.oracle_feed(c.rec)
        for cls in (Engine, cc.OwnGateEngine):
            assert dg.feed(c.proc, obs, Policy(), cls, GateOptions(), None, 60.0)[0] == cc.replay(c.proc, obs,
                                                                                                    Policy(), cls)
    res = dg.evaluate(corpus, "lofi")
    assert res["S"] == 10 and res["values"]["D"]["value"] >= res["values"]["D-own"]["value"]
    assert res["list_order_invariance"]["dag"]["invariant"]
    assert res["runs"]["end"]["oracle"]["missing_reach"]["direct"] == dict(n=1, caught_gate=1, before_gate=1,
                                                                           caught_end=0, caught_end_only=0)
    path = dg.write(res, tmp_path / "out")
    assert path.name == "dag_gate_lofi.json" and path.read_text().split("\n", 1)[0] == "DRYRUN"
    assert json.loads(path.read_text().split("\n", 1)[1])["tier"] == "lofi"
