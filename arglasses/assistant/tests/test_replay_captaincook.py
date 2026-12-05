"""CaptainCook4D replay (assistant/replay/captaincook.py) on a small inline fixture: no network, no corpus needed.

Fixture: one task graph with 5 inner nodes and two branches that may run in either order,
    START -> 1 -> 2 -> 5 -> END,   START -> 3 -> 4 -> 5,
with global step ids 201-205 (not the node ids, as in CaptainCook4D, where they agree only for activity 1), an END
node whose id is not len - 1 (node 6 is absent, as in three real graphs), and three recordings:
    9_1 normal          1, 2, 3, 4, 5 (the canonical order)
    9_2 missing step    1, (2 not performed: start = end = -1, tagged Missing Step), 3, 4, 5
    9_3 legal reorder   3, 4, 1, 2, 5 (normal: the branches swapped, every DAG edge kept)
"""
import ast
import csv
import json
import re
from pathlib import Path

import pytest

from assistant.engine import Policy
from assistant.events import Alert, Obs
from assistant.replay import captaincook as cc

REPLAY = Path(cc.__file__).resolve().parent
TEXT = {201: "Pour-Pour the batter", 202: "Flip-Flip the pancake", 203: "Heat-Heat the pan",
        204: "Oil-Oil the pan", 205: "Serve-Serve on a plate"}
NODE = {1: 201, 2: 202, 3: 203, 4: 204, 5: 205}
GRAPH = {"steps": {"0": "START", "1": TEXT[201], "2": TEXT[202], "3": TEXT[203], "4": TEXT[204], "5": TEXT[205],
                   "7": "END"},
         "edges": [[0, 1], [0, 3], [1, 2], [3, 4], [2, 5], [4, 5], [5, 7]]}
NAME = "Fixture Pancakes"
SPANS = [(0, 10), (12, 20), (22, 30), (32, 40), (42, 50)]


def _entries(order, missing=()):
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


def make_fixture(root: Path) -> Path:
    (root / "task_graphs").mkdir(parents=True)
    (root / "annotation_json").mkdir()
    (root / "annotation_csv").mkdir()
    (root / "metadata").mkdir()
    (root / "task_graphs" / "fixturepancakes.json").write_text(json.dumps(GRAPH))
    ids = {str(k): v for k, v in TEXT.items()}
    (root / "annotation_json" / "step_idx_description.json").write_text(json.dumps(ids))
    normal = _entries([1, 2, 3, 4, 5])
    normal[0]["description"] = "a typo the join must ignore"  # the join uses step_idx_description.json, not this
    recs = [dict(recording_id="9_1", activity_id=9, is_error=False, step_annotations=normal),
            dict(recording_id="9_2", activity_id=9, is_error=True, step_annotations=_entries([1, 2, 3, 4, 5], {2})),
            dict(recording_id="9_3", activity_id=9, is_error=False, step_annotations=_entries([3, 4, 1, 2, 5]))]
    (root / "annotation_json" / "error_annotations.json").write_text(json.dumps(recs))
    with open(root / "annotation_csv" / "activity_idx_step_idx.csv", "w", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["activity_idx", "activity_name", "step_indices"])
        w.writerow([9, NAME, ",".join(str(i) for i in sorted(TEXT))])
    with open(root / "metadata" / "video_information.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["recording_id", "environment_id", "person_id", "duration(min)", "duration(sec)"])
        for rid, pid in (("9_1", 1), ("9_2", 2), ("9_3", 2)):
            w.writerow([rid, 1, pid, 1.0, 60.0])
    return root


@pytest.fixture()
def corpus(tmp_path):
    return cc.load_corpus(make_fixture(tmp_path / "cc4d"))


def rec(corpus, rid):
    return next(r for r in corpus.recordings if r.id == rid)


def oracle_alerts(corpus, rid, variant, policy=None, seen_at="end"):
    r = rec(corpus, rid)
    g = corpus.graphs[r.activity_id]
    return cc.replay(cc.procedure_for(g, r, variant), cc.oracle_feed(r, seen_at), policy or Policy())


# ------------------------------------------------------------------------------------------- corpus and procedure
def test_graph_end_found_by_text_and_canonical_order_is_topological(corpus):
    g = corpus.graphs[9]
    assert sorted(g.nodes) == [1, 2, 3, 4, 5]  # START and END (id 7, not len - 1) dropped
    assert g.preds[5] == [2, 4] and g.succs[1] == [2]
    assert g.order == [1, 2, 3, 4, 5]  # Kahn, smallest global step id first
    pos = {n: i for i, n in enumerate(g.order)}
    assert all(pos[p] < pos[n] for n in g.nodes for p in g.preds[n])


def test_mapping_joins_global_ids_through_the_canonical_text_table(corpus):
    for r in corpus.recordings:
        for e in r.entries:
            assert e.node is not None and NODE[e.node] == e.step_id  # 201 -> node 1, ..., not "step id = node id"
    assert not rec(corpus, "9_2").entries[1].timed and rec(corpus, "9_2").entries[1].tags == ("Missing Step",)


def test_repeated_step_maps_kth_occurrence_to_kth_node_in_topological_order():
    g = cc.parse_graph({"steps": {"0": "START", "1": "Stir", "2": "Add", "3": "Stir", "4": "END"},
                        "edges": [[0, 2], [2, 1], [1, 3], [3, 4]]}, 1, "x", {10: "Stir", 11: "Add"}, {10, 11})
    assert g.order == [2, 1, 3]
    raw = [dict(step_id=10, start_time=50.0, end_time=60.0), dict(step_id=11, start_time=0.0, end_time=5.0),
           dict(step_id=10, start_time=10.0, end_time=20.0), dict(step_id=10, start_time=70.0, end_time=80.0)]
    diag = cc.Counter()
    ent = cc._map_entries(raw, g, {10: "Stir", 11: "Add"}, diag)
    assert [e.node for e in ent] == [3, 2, 1, None]  # first Stir by time -> node 1, second -> node 3, third: none
    assert diag["unmapped_entries"] == 1


def test_procedure_is_built_in_memory_with_dag_verify_and_severity_3(corpus):
    p = cc.build_procedure(corpus.graphs[9])  # validate() runs inside
    assert [s.id for s in p.steps] == ["n1", "n2", "n3", "n4", "n5"]
    assert p.step("n5").verify == ["n2", "n4"] and p.step("n3").verify == []
    assert all(p.max_severity(s.id) == 3 for s in p.steps)
    d = cc.procedure_for(corpus.graphs[9], rec(corpus, "9_3"), "D")
    assert [s.id for s in d.steps] == ["n3", "n4", "n1", "n2", "n5"]  # the order the person started them
    assert {s.id: s.verify for s in d.steps} == {s.id: s.verify for s in p.steps}  # same gates


# ------------------------------------------------------------------------------------------- acceptance (a)
@pytest.mark.parametrize("variant", ["L", "D"])
def test_missing_step_yields_an_ask_at_a_successors_gate(corpus, variant):
    asks = [a for a in oracle_alerts(corpus, "9_2", variant) if a.level == "ASK"]
    assert [(a.step, a.evidence["gate"]) for a in asks] == [("n2", "n5")]
    r = rec(corpus, "9_2")
    assert asks[0].t == r.by_node()[5].start == 32.0  # at the successor's annotated start
    res = cc.score_recording(r, corpus.graphs[9], asks)
    assert res["tags"]["Missing Step"] == [dict(state="scored", caught=True, before=True, refused=0)]


def test_legal_reorder_yields_no_sequence_alert_in_variant_d(corpus):
    trust = Policy(trust_sequence=True)
    d = oracle_alerts(corpus, "9_3", "D", trust)
    assert not [a for a in d if a.level == "ALERT"] and not [a for a in d if a.level == "ASK"]
    ell = oracle_alerts(corpus, "9_3", "L", trust)  # the same reorder against the linear list
    assert {a.step for a in ell if a.level == "ALERT" and a.type == "sequence"} == {"n1", "n2"}


def test_legal_reorder_false_asks_are_counted_in_variant_l(corpus):
    ell = [a for a in oracle_alerts(corpus, "9_3", "L") if a.level == "ASK"]
    # starting step 3 (list index 2) opens the gates of steps 1-3; step 2's gate asks about step 1, not yet done
    assert [(a.step, a.evidence["gate"], a.t) for a in ell] == [("n1", "n2", 0.0)]
    rl = cc.run(corpus, "lofi", "oracle", "L")
    rd = cc.run(corpus, "lofi", "oracle", "D")
    assert rl["normal_n"] == 2 and rl["per_rec"] == {"9_1": 0, "9_3": 1} and rl["asks"] == 1
    assert rd["asks"] == 0 and rd["alerts"] == 0
    assert cc.order_stats(corpus, corpus.normal())["differs"] == 1  # 9_3 differs from the canonical order


def test_nothing_is_imported_or_executed_from_the_corpus_path():
    allowed_top = {"__future__", "argparse", "bisect", "csv", "heapq", "json", "math", "os", "subprocess", "zlib",
                   "collections", "dataclasses", "datetime", "pathlib", "numpy", "scipy", "calc"}
    for f in sorted(REPLAY.glob("*.py")):
        src = f.read_text()
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert all(a.name.split(".")[0] in allowed_top for a in node.names), (f.name, ast.dump(node))
            elif isinstance(node, ast.ImportFrom):
                assert node.level > 0 or node.module.split(".")[0] in allowed_top, (f.name, node.module)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"exec", "eval", "compile", "__import__"}, (f.name, node.func.id)
        assert not re.search(r"\b(importlib|runpy|sys\.path|exec_module|spec_from_file_location)\b", src), f.name
    # subprocess runs git only (clone, rev-parse), never a corpus file
    calls = re.findall(r"subprocess\.run\(\[([^\]]*)\]", (REPLAY / "captaincook.py").read_text())
    assert calls and all(c.strip().startswith('"git"') for c in calls)


def test_no_corpus_file_is_kept_in_the_package():
    assert not [p for p in REPLAY.rglob("*") if p.suffix.lower() in {".json", ".csv", ".mp4", ".zip"}]
    repo = REPLAY.parents[2]  # arglasses/assistant/replay -> the repository root (the parent of arglasses/)
    assert cc.repo_root() == repo
    assert not cc.cache_dir().resolve().is_relative_to(repo)  # the cache lives outside the repository
    with pytest.raises(ValueError, match="outside the repository"):
        cc.fetch(REPLAY / "cc4d")  # refused before any clone is attempted


# ------------------------------------------------------------------------------------------- feeds and statistics
def test_design_feed_is_deterministic_and_reports_steps_after_they_end(corpus):
    r = rec(corpus, "9_2")
    ch = cc.channels("hifi")
    a = cc.design_feed(r, ch, cc.rec_rng(7, r))
    b = cc.design_feed(r, ch, cc.rec_rng(7, r))
    assert [(o.t, o.kind, o.step) for o in a] == [(o.t, o.kind, o.step) for o in b]
    ends = {cc.key(e.node): e.end for e in r.timeline()}
    for o in a:
        assert o.step != "n2" or o.channel == "step-fp"  # a step not performed is never started or truly seen
        if o.channel == "step":
            assert o.t >= ends[o.step] + ch.delay_s
    no_step = cc.channels("hifi", step=False)
    assert no_step.recall == 0 and no_step.fp_per_min == 0
    voice = [(o.t, o.step) for o in cc.design_feed(r, no_step, cc.rec_rng(7, r))]
    assert voice == [(o.t, o.step) for o in a if o.kind == "step_start"]  # same voice draws (common random numbers)


def test_seen_at_start_oracle_counts_only_inverted_edges(corpus):
    for rid in ("9_1", "9_3"):
        assert not [a for a in oracle_alerts(corpus, rid, "D", seen_at="start") if a.level == "ASK"]


def test_intervals():
    lo, hi = cc.garwood(0, 1.0)
    assert lo == 0 and hi == pytest.approx(3.689, abs=1e-3)
    lo, hi = cc.garwood(10, 2.0)
    assert lo == pytest.approx(4.795 / 2, abs=1e-3) and hi == pytest.approx(18.390 / 2, abs=1e-3)
    lo, hi = cc.wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-4) and hi == pytest.approx(0.7634, abs=1e-4)
    assert cc.wilson(0, 0) == (0.0, 1.0)


def test_results_writer_starts_with_dryrun(corpus, tmp_path):
    out = tmp_path / "RESULTS.md"
    text = cc.write_results(corpus, out, code_state="test", today="2026-12-05")
    assert text.splitlines()[0] == "DRYRUN" and out.read_text() == text
    committed = REPLAY / "RESULTS.md"
    if committed.exists():
        assert committed.read_text().splitlines()[0] == "DRYRUN"


# ------------------------------------------------------------------------------------------- review fixes (cycle 3)
def _rec(rid, spans, tags=None, is_error=True):
    """A synthetic recording on the fixture graph: spans = {node: (start, end)} (None: not performed)."""
    tags = tags or {}
    ents = [cc.Entry(NODE[n], n, None if sp is None else float(sp[0]), None if sp is None else float(sp[1]),
                     tuple(tags.get(n, ())), n - 1) for n, sp in spans.items()]
    return cc.Recording(rid, 9, is_error, ents, 60.0, 1)


def test_own_gate_engine_opens_only_the_announced_steps_gate(corpus):
    """D-own vs D on 9_3 (3, 4, 1, 2, 5) when step 4 is never announced and step 3 is never recognised: the base
    engine's list-index gating opens step 4's gate at step 1's start (taken from the true order); D-own does not."""
    r = rec(corpus, "9_3")
    g = corpus.graphs[9]
    obs = [Obs(0.0, "step_start", "n3"), Obs(20.0, "step_seen", "n4"), Obs(22.0, "step_start", "n1"),
           Obs(30.0, "step_seen", "n1"), Obs(32.0, "step_start", "n2"), Obs(40.0, "step_seen", "n2"),
           Obs(42.0, "step_start", "n5")]
    proc = cc.procedure_for(g, r, "D-own")
    assert [s.id for s in proc.steps] == [s.id for s in cc.procedure_for(g, r, "D").steps]  # D's list
    d = [(a.step, a.evidence["gate"]) for a in cc.replay(proc, obs, Policy()) if a.level == "ASK"]
    own = [(a.step, a.evidence["gate"]) for a in cc.replay(proc, obs, Policy(), cc.OwnGateEngine) if a.level == "ASK"]
    assert d == [("n3", "n4")] and own == []
    for x in corpus.recordings:  # on the oracle feed (a start for every performed step) the two agree
        own_x = cc.replay(cc.procedure_for(g, x, "D-own"), cc.oracle_feed(x), Policy(), cc.OwnGateEngine)
        assert own_x == oracle_alerts(corpus, x.id, "D")
    assert cc.run(corpus, "lofi", "oracle", "D-own")["asks"] == cc.run(corpus, "lofi", "oracle", "D")["asks"]


def test_order_tag_is_caught_only_by_an_alert_naming_an_inverted_edge(corpus):
    g = corpus.graphs[9]
    # step 2 started before its DAG predecessor 1 (inverts 1 -> 2); step 3 is tagged but breaks no DAG edge
    r = _rec("9_9", {2: (0, 10), 1: (12, 20), 3: (22, 30), 4: (32, 40), 5: (42, 50)},
             {2: ("Order Error",), 3: ("Order Error",)})
    e2 = next(e for e in r.entries if e.node == 2)
    assert cc.order_inversions(r, g, e2) == ({1}, set())
    alerts = cc.replay(cc.procedure_for(g, r, "D"), cc.oracle_feed(r), Policy())
    assert [(a.step, a.evidence["gate"], a.t) for a in alerts if a.level == "ASK"] == [("n1", "n2", 0.0)]
    res = cc.score_recording(r, g, alerts)
    assert res["tags"]["Order Error"] == [dict(state="scored", caught=True, before=True, refused=0),
                                          dict(state="legal")]
    # an ASK about the tagged step at a gate that is not an inverted edge does not catch it (the old lenient rule did)
    stray = Alert(50.0, "ASK", "unverified", "n2", "Please check.", {"gate": "n5", "check": "step"})
    assert not cc.catches(stray, "n2", "Order Error", {"n1"}, set())
    assert cc.score_recording(r, g, [stray])["tags"]["Order Error"][0]["caught"] is False
    assert cc.catches(stray, "n2", "Missing Step")  # for an omission, any alert about the step names it


def test_tie_rule_of_the_oracle_feed(corpus):
    """Each step starts exactly when the previous one ends: reading the completion first raises nothing; reading the
    start first makes every gate whose predecessor ends at that instant ask."""
    r = _rec("9_8", {1: (0, 10), 2: (10, 20), 3: (20, 30), 4: (30, 40), 5: (40, 50)}, is_error=False)
    g = corpus.graphs[9]
    asks = {tie: [(a.step, a.evidence["gate"]) for a in cc.replay(cc.procedure_for(g, r, "D"),
                                                                 cc.oracle_feed(r, tie=tie), Policy())
                  if a.level == "ASK"] for tie in ("seen", "start")}
    assert asks["seen"] == [] and asks["start"] == [("n1", "n2"), ("n3", "n4"), ("n4", "n5")]


def test_bootstrap_clusters_by_participant_and_dispersion():
    units = [(1, 1.0, "a"), (3, 1.0, "a"), (0, 1.0, "b"), (4, 1.0, "b")]
    lo, hi = cc.bootstrap_rate(units, by="recording")
    assert 0 <= lo < 2.0 < hi <= 4
    assert cc.bootstrap_rate(units, by="recording") == (lo, hi)  # seeded
    one = [(1, 1.0, "a"), (3, 1.0, "a")]
    assert cc.bootstrap_rate(one, by="participant") == pytest.approx((2.0, 2.0))  # a single cluster: no spread
    assert cc.dispersion([(2, 1.0, None), (2, 1.0, None)]) == 0
    assert cc.dispersion(units) > 1  # overdispersed against a constant rate


def test_results_file_needs_the_pinned_corpus_commit(corpus, tmp_path):
    out = tmp_path / "R.md"
    with pytest.raises(SystemExit, match="refusing"):
        cc.main(["--cache", str(corpus.root), "--all", "--results", str(out)])  # the fixture is no git clone
    assert not out.exists()
    cc.main(["--cache", str(corpus.root), "--all", "--results", str(out), "--allow-other-commit",
             "--code-state", "test"])
    text = out.read_text()
    assert text.splitlines()[0] == "DRYRUN" and "(EXPECTED " + cc.CORPUS_COMMIT in text
