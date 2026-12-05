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
import dataclasses
import inspect
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from assistant.engine import Engine, Policy
from assistant.events import Alert, Obs
from assistant.procedure import load_all
from assistant.replay import captaincook as cc
from calc.params import ROOT, load_params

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


# Modules that load or run bytes as code or objects, or reach the network: never imported by a module of this package,
# which parses untrusted corpus clones (CaptainCook4D here; other corpora in sibling modules).
NEVER_IMPORTED = {"pickle", "marshal", "shelve", "dill", "ctypes", "code", "codeop", "zipimport", "importlib", "runpy",
                  "tarfile", "zipfile", "urllib", "http", "socket", "ftplib", "xmlrpc", "requests"}


def test_nothing_is_imported_or_executed_from_the_corpus_path():
    strict = {"__future__", "argparse", "bisect", "copy", "csv", "hashlib", "heapq", "io", "json", "math", "os",
              "subprocess", "zlib", "collections", "dataclasses", "datetime", "pathlib", "numpy", "scipy", "calc"}
    # Other modules of the package (a DAG gate that imports captaincook, a second corpus): the same set plus named
    # pure-computation modules. A module that needs more names it here, with a reason, for review.
    others = strict | {"itertools", "functools", "typing", "re", "statistics", "enum", "operator", "string"}
    assert not (others & NEVER_IMPORTED)
    for f in sorted(REPLAY.glob("*.py")):
        src = f.read_text()
        tree = ast.parse(src)
        allowed_top = strict if f.name == "captaincook.py" else others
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
    kept = [p for p in REPLAY.rglob("*") if p.suffix.lower() in {".json", ".csv", ".mp4", ".zip"}]
    assert kept == [cc.MANIFEST]  # the sha256 manifest, and no corpus file
    m = json.loads(cc.MANIFEST.read_text())
    assert set(m) == {"note", "corpus_url", "commit", "generated", "files"}
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for h in m["files"].values())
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
    text = cc.write_results(corpus, out, code_state="git 0000000, dirty: no", today="2026-12-05")
    lines = text.splitlines()
    assert lines[0] == "DRYRUN" and out.read_text() == text
    assert "- Code state: git 0000000, dirty: no." in lines[:6]
    assert any(x.startswith("- Corpus: ") and "DOES NOT MATCH the pin" in x for x in lines[:6])  # no git clone
    assert "## P16 value (DRYRUN; unscored until the P16-2 switch)" in lines
    committed = REPLAY / "RESULTS.md"
    if committed.exists():  # B-81: the committed file names its code state (commit and dirty flag) and the corpus
        head = committed.read_text().splitlines()[:6]
        assert head[0] == "DRYRUN"
        assert any(re.match(r"- Code state: .*git [0-9a-f]{7,40}.*dirty: (yes|no)", x) for x in head), head
        assert any(x.startswith("- Corpus: ") and cc.CORPUS_COMMIT in x for x in head), head


def test_code_state_names_the_commit_and_a_dirty_flag():
    st = cc._code_state()
    if st:  # empty outside a git checkout (e.g. a git archive snapshot)
        assert re.fullmatch(r"git [0-9a-f]{7,40}, dirty: (no|yes \(\d+ uncommitted paths under arglasses/\))", st), st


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


# ------------------------------------------------------------------------------------------- P16 value (cycle 4)
# cycles/c004/rule-review/P16.md items 1-2. The design is a copy of designs/lofi/params.yaml with the channel values
# the replay reads set here, so concurrent design edits do not move these tests; the corpus is the offline fixture.
CHANNELS = {"ai.channels.voice.compliance": 0.74, "ai.channels.step.recall": 0.433, cc.FP_KEY: 1.96}


def _set(params, key, v):
    node = params.raw
    *head, last = key.split(".")
    for k in head:
        node = node[k]
    if isinstance(node[last], dict):
        node[last]["v"] = v
    else:
        node[last] = v
    params.leaves[key].v = v


def _drop(params, key):
    """Remove a key (a leaf, or every leaf of a subtree) from the design copy."""
    node = params.raw
    *head, last = key.split(".")
    for k in head:
        node = node[k]
    del node[last]
    for k in [k for k in params.leaves if k == key or k.startswith(key + ".")]:
        del params.leaves[k]


def design(**over):
    p = cc.copy.deepcopy(load_params("lofi"))
    for k, v in {**CHANNELS, **over}.items():
        _set(p, k, v)
    return p


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                           "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture()
def pinned(tmp_path, monkeypatch):
    """The fixture corpus as a local git clone (no network) pinned like the real one: CORPUS_COMMIT is its HEAD and
    MANIFEST holds the sha256 of every file load_corpus parses. ARGLASSES_OUT is a private directory."""
    if shutil.which("git") is None:
        pytest.skip("git not installed")
    root = make_fixture(tmp_path / "cc4d")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "fixture")
    head = _git(root, "rev-parse", "HEAD").strip()
    manifest = tmp_path / "corpus_manifest.json"
    manifest.write_text(json.dumps(dict(commit=head, files=cc.load_corpus(root).sha256)))
    out = tmp_path / "out"
    monkeypatch.setattr(cc, "CORPUS_COMMIT", head)
    monkeypatch.setattr(cc, "MANIFEST", manifest)
    monkeypatch.setattr(cc, "load_params", lambda tier: design())
    monkeypatch.setenv("ARGLASSES_OUT", str(out))
    return dict(root=root, head=head, out=out, file=out / "replay_lofi.json")


def _main_exits_nonzero(argv):
    with pytest.raises(SystemExit) as e:
        cc.main(argv)
    assert e.value.code not in (None, 0)
    return str(e.value.code)


def test_p16_value_is_the_max_over_f_of_asks_per_performed_step_times_the_step_rate(corpus):
    """(1) value = max over f in {design fp_per_min, 0} of (A_f / S) x R, A_f from the design feed, variant D, seed 7."""
    params = design()
    procs = load_all()
    res = cc.replay_value(corpus, "lofi", params, procs=procs)
    s_steps = sum(len(r.timeline()) for r in corpus.normal())
    steps = [s for p in procs for s in p.steps]
    rate = len(steps) / sum((s.dur_s[0] + s.dur_s[1]) / 2 for s in steps) * 3600
    a = {f: cc.run(corpus, "lofi", "design", "D", 7, params=cc.with_step_fp(params, f))["asks"] for f in (1.96, 0.0)}
    assert (res["feed"], res["variant"], res["seed"]) == ("design", "D", 7) and cc.SEED == 7
    assert res["S"] == s_steps == 10  # 9_1 and 9_3, five performed steps each; 9_2 is an error recording
    assert res["R"] == pytest.approx(rate) and res["A"] == {"1.96": a[1.96], "0": a[0.0]}
    assert res["replay_asks_per_hour"] == pytest.approx(max(a.values()) / s_steps * rate)
    assert a[0.0] > 0  # the fixture's gates do ask, so the formula is not checked on zeros alone
    bind = res["binding_f"]
    assert res["replay_asks_per_hour"] == pytest.approx(a[bind] / s_steps * rate)
    lo, hi = res["interval_95"]
    assert lo <= res["replay_asks_per_hour"] <= hi
    # a design whose fp_per_min is already 0 has one run
    assert list(cc.replay_value(corpus, "lofi", design(**{cc.FP_KEY: 0.0}), procs=procs)["A"]) == ["0"]


def test_p16_raising_f_never_lowers_the_value_with_common_random_numbers(corpus):
    """(2) The f = 0 floor: with common random numbers (one generator per recording, the spurious-recognition stream
    drawn from its own generator), a noisier recogniser never lowers the value."""
    r = rec(corpus, "9_1")
    lo_f, hi_f = (cc.channels("lofi", cc.with_step_fp(design(), f)) for f in (0.1, 8.0))
    true_obs = [[(o.t, o.kind, o.step) for o in cc.design_feed(r, ch, cc.rec_rng(7, r)) if o.channel != "step-fp"]
                for ch in (lo_f, hi_f)]
    assert true_obs[0] == true_obs[1]  # common random numbers: only the spurious stream changes with f
    res = [cc.replay_value(corpus, "lofi", design(**{cc.FP_KEY: f})) for f in (0.0, 0.1, 0.5, 1.96, 8.0)]
    vals = [r["replay_asks_per_hour"] for r in res]
    assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:])), vals
    assert min(vals) == pytest.approx(vals[0])
    # the artefact the floor removes is present on the fixture: at f = 8 spurious recognitions confirm steps and A
    # falls (cycle-3 replay, issue 2), yet the value does not
    assert res[-1]["A"]["8"] < res[-1]["A"]["0"] and res[-1]["binding_f"] == 0.0


def test_p16_score_json_writes_dryrun_first(pinned):
    """(6) The file starts with DRYRUN; the rest is the JSON the scorecard line reads."""
    cc.main(["--score-json", "--tier", "lofi", "--cache", str(pinned["root"])])
    text = pinned["file"].read_text()
    head, body = text.split("\n", 1)
    assert head == "DRYRUN"
    d = json.loads(body)
    assert d["tier"] == "lofi" and d["unscored"] is True and d["corpus"]["commit"] == pinned["head"]
    assert d["S"] == 10 and set(d["A"]) == {"1.96", "0"} and len(d["interval_95"]) == 2
    assert set(d["false_asks_per_hour_unscored"]) == {"D", "D-own"}
    assert d["missing_step_before_commit"]["n"] == 1  # the fixture's one Missing Step entry (283 on the corpus)
    assert d["scorecard_line"] == cc.value_line(d)
    assert re.fullmatch(r"CaptainCook4D replay \(DRYRUN, unscored\): \d+\.\d\d/h \[\d+\.\d\d, \d+\.\d\d\]",
                        d["scorecard_line"])
    assert not list(pinned["out"].glob("*.tmp"))


def test_p16_an_edited_corpus_file_at_the_same_commit_is_refused(pinned):
    """(3) Tripling the durations in one parsed file leaves HEAD as it was; the sha256 check refuses, and the file
    from the earlier run is removed, so no value is left behind."""
    argv = ["--score-json", "--tier", "lofi", "--cache", str(pinned["root"])]
    cc.main(argv)
    assert pinned["file"].exists()
    f = pinned["root"] / "annotation_json" / "error_annotations.json"
    recs = json.loads(f.read_text())
    for r in recs:
        for e in r["step_annotations"]:
            if e["start_time"] >= 0:
                e["start_time"], e["end_time"] = 3 * e["start_time"], 3 * e["end_time"]
    f.write_text(json.dumps(recs))
    assert _git(pinned["root"], "rev-parse", "HEAD").strip() == pinned["head"]  # the commit pin alone would pass
    msg = _main_exits_nonzero(argv)
    assert "annotation_json/error_annotations.json" in msg and "sha256" in msg
    assert not pinned["file"].exists()


def test_p16_a_task_graph_edit_or_a_missing_parsed_file_is_refused(pinned):
    argv = ["--score-json", "--tier", "lofi", "--cache", str(pinned["root"])]
    g = pinned["root"] / "task_graphs" / "fixturepancakes.json"
    g.write_text(g.read_text().replace("[4, 5]", "[5, 4]"))  # one edge reversed
    assert "task_graphs/fixturepancakes.json" in _main_exits_nonzero(argv)
    _git(pinned["root"], "checkout", "-q", "--", ".")  # restore the fixture clone itself (not the repository)
    cc.main(argv)
    (pinned["root"] / "metadata" / "video_information.csv").unlink()
    _main_exits_nonzero(argv)
    assert not pinned["file"].exists()


def test_p16_another_commit_is_refused(pinned):
    _git(pinned["root"], "commit", "-q", "--allow-empty", "-m", "a later commit")
    assert "is not the pinned" in _main_exits_nonzero(["--score-json", "--tier", "lofi", "--cache",
                                                       str(pinned["root"])])
    assert not pinned["file"].exists()


def test_p16_a_missing_cache_is_refused(pinned, tmp_path):
    """(4) No cache: non-zero exit, no file."""
    assert "corpus not loaded" in _main_exits_nonzero(["--score-json", "--tier", "lofi", "--cache",
                                                       str(tmp_path / "no-cache")])
    assert not pinned["file"].exists()


@pytest.mark.parametrize("key", list(cc.DESIGN_KEYS) + ["latency.vlm"])
def test_p16_a_missing_design_key_is_refused(pinned, monkeypatch, key):
    """(4) A design key the replay reads is missing: non-zero exit, no file (never a fallback number)."""
    p = design(**{"ai.channels.step.path": "vlm"})
    _drop(p, key)
    monkeypatch.setattr(cc, "load_params", lambda tier: p)
    msg = _main_exits_nonzero(["--score-json", "--tier", "lofi", "--cache", str(pinned["root"])])
    assert key in msg
    assert not pinned["file"].exists()


def test_p16_score_json_takes_no_other_seed(pinned):
    """A refused seed also removes the file of an earlier run, so no older value is left behind."""
    cc.main(["--score-json", "--tier", "lofi", "--cache", str(pinned["root"])])
    assert pinned["file"].exists()
    assert "seed" in _main_exits_nonzero(["--score-json", "--tier", "lofi", "--seed", "3", "--cache",
                                          str(pinned["root"])])
    assert not pinned["file"].exists()


def test_p16_code_state_text_never_replaces_the_git_state(pinned, monkeypatch):
    """B-81: inside a git checkout the recorded code state is git's (commit and dirty flag); --code-state text is a
    note after it. Outside git (a git archive snapshot) the text alone is recorded."""
    argv = ["--score-json", "--tier", "lofi", "--cache", str(pinned["root"]), "--code-state", "git 0000000, dirty: no"]
    real = "git abc1234, dirty: yes (1 uncommitted paths under arglasses/)"
    monkeypatch.setattr(cc, "_code_state", lambda: real)
    cc.main(argv)
    st = json.loads(pinned["file"].read_text().split("\n", 1)[1])["code_state"]
    assert st == real + "; note: git 0000000, dirty: no"
    monkeypatch.setattr(cc, "_code_state", lambda: "")
    cc.main(argv)
    assert json.loads(pinned["file"].read_text().split("\n", 1)[1])["code_state"] == "git 0000000, dirty: no"
    assert cc.recorded_code_state() == "not recorded"


def test_p16_output_names_the_step_delay_rule_and_the_design_fingerprint(corpus):
    """The value file says which perception.step_delay() rule set the step report delay (a rule iii delay is the
    ASSUMED stand-in, not a design value), and carries the design's fingerprint for the scorecard's staleness check."""
    key = "ai.channels.step.delay_s"
    p = design()
    if p.has(key):
        _drop(p, key)
    p.raw["ai"]["channels"]["step"]["recall"]["src"] = "data/perception-channels.yaml#chan-step-vlm-zeroshot.recall"
    assert cc.step_delay_rule(p).startswith("iii")  # the zero-shot VLM record has no psr_delay_s
    res = cc.replay_value(corpus, "lofi", p)
    assert res["design"]["delay_rule"].startswith("iii") and res["design"]["delay_src"].startswith("ASSUMED")
    assert res["design"]["params_raw_sha256"] == cc.design_fingerprint(p)
    p.raw["ai"]["channels"]["step"]["recall"]["src"] = (
        "data/perception-channels.yaml#chan-step-ondevice-psr-errorruns.recall")  # a record with psr_delay_s
    assert cc.step_delay_rule(p).startswith("ii")
    p.raw["ai"]["channels"]["step"][key.rsplit(".", 1)[1]] = 9.0
    p.leaves[key] = cc.copy.deepcopy(p.leaves["ai.channels.step.recall"])
    p.leaves[key].v = 9.0
    assert cc.step_delay_rule(p).startswith("i:")
    assert cc.design_fingerprint(p) != res["design"]["params_raw_sha256"]  # a design edit makes the old file stale


def test_p16_design_fingerprint_is_the_documented_formula():
    """The scorecard patch recomputes the fingerprint from load_params(tier).raw with this exact formula."""
    import hashlib
    for tier in ("lofi", "hifi"):
        raw = load_params(tier).raw
        canon = json.dumps(raw, sort_keys=True, separators=(",", ":"), default=str)
        assert cc.design_fingerprint(load_params(tier)) == hashlib.sha256(canon.encode()).hexdigest()


def test_p16_step_rate_from_load_all():
    """(5) R from today's assistant.procedure.load_all(): 66 steps, 11,432.5 s of mean dur_s, 20.78/h."""
    r = cc.step_rate()
    assert r["R"] == pytest.approx(20.78, abs=0.01)
    assert r["procedures"] == [p.id for p in load_all()]


def test_p16_value_bootstrap_takes_the_max_over_f_per_draw():
    recs = [_rec(f"9_{i}", {1: (0, 10), 2: (12, 20)}, is_error=False) for i in range(4)]
    for r, pid in zip(recs, (1, 1, 2, None)):
        r.person_id = pid
    a = {r.id: k for r, k in zip(recs, (4, 0, 1, 1))}
    b = {r.id: k for r, k in zip(recs, (0, 2, 3, 1))}
    lo, hi = cc.value_bootstrap([a, b], recs, 1.0, draws=500)
    assert (lo, hi) == cc.value_bootstrap([a, b], recs, 1.0, draws=500)  # seeded
    lo_a, hi_a = cc.value_bootstrap([a], recs, 1.0, draws=500)
    lo_b, hi_b = cc.value_bootstrap([b], recs, 1.0, draws=500)
    assert lo >= max(lo_a, lo_b) - 1e-12 and hi >= max(hi_a, hi_b) - 1e-12  # same resample, max per draw
    assert cc.value_bootstrap([a], recs[:2], 2.0) == pytest.approx((2.0, 2.0))  # one participant: no spread


def test_p16_committed_manifest_pins_every_file_load_corpus_parses(corpus):
    m = json.loads(cc.MANIFEST.read_text())
    assert m["commit"] == cc.CORPUS_COMMIT == "a8a920a3293c4db27099a20ddbe3a3a9be1283e3"
    assert m["corpus_url"] == cc.CORPUS_URL
    graphs = {k for k in m["files"] if k.startswith("task_graphs/")}
    assert len(graphs) == 24 and len(m["files"]) == 29
    # the same non-graph files load_corpus parses on the fixture, which has no complete_step_annotations.json (read
    # when present; a cache without it fails the manifest check, as the file is listed)
    assert set(m["files"]) - graphs == (set(corpus.sha256) - {"task_graphs/fixturepancakes.json"}
                                        | {"annotation_json/complete_step_annotations.json"})
    assert m["files"]["annotation_json/error_annotations.json"] == (
        "52a9c304a32bb7f01aebe0b9c28ed5b93ad291487ee4b15f6c057023e6cacc53")  # the hash recorded in cycle 3


def test_p16_api_used_by_other_modules_is_backward_compatible():
    """dag_gate.py (a concurrent item) imports these: the original parameters keep their names and order, and any
    added parameter has a default."""
    original = dict(load_corpus=["root"], procedure_for=["g", "rec", "variant", "order"],
                    build_procedure=["g", "order", "check"], oracle_feed=["rec", "seen_at", "tie"],
                    design_feed=["rec", "ch", "rng"], channels=["tier", "params", "step", "setting"],
                    rec_rng=["seed", "rec"], replay=["proc", "obs", "policy", "engine_cls"],
                    score_recording=["rec", "g", "alerts"], garwood=["k", "hours", "conf"],
                    wilson=["k", "n", "conf"], bootstrap_rate=["units", "by", "draws", "seed", "conf"],
                    participant_folds=["corpus"])
    for name, params in original.items():
        sig = inspect.signature(getattr(cc, name)).parameters
        assert list(sig)[:len(params)] == params, name
        assert all(v.default is not inspect.Parameter.empty for k, v in sig.items() if k not in params), name
    assert issubclass(cc.OwnGateEngine, Engine) and cc.SEED == 7
    assert [f.name for f in dataclasses.fields(cc.Corpus)][:5] == ["root", "commit", "graphs", "recordings", "diag"]


def _code_strings(path):
    """The string constants of a module's code: docstrings excluded (comments are not in the tree)."""
    tree = ast.parse(path.read_text())
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]


def test_p16_the_scorer_never_reads_results_md():
    """P16 item 2: the scorer reads replay_<tier>.json, never assistant/replay/RESULTS.md. Checked on the string
    constants of the scorer's code (eval/ and calc/, test modules and docstrings excluded, so a docstring may name
    the file it does not read)."""
    for f in sorted((ROOT / "eval").glob("*.py")) + sorted((ROOT / "calc").glob("*.py")):
        if f.name.startswith("test_"):
            continue
        assert not any("RESULTS.md" in s for s in _code_strings(f)), f
    assert _code_strings_self_check()


def _code_strings_self_check():
    """The check sees a path built in code and ignores one named in a docstring."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "m.py"
        f.write_text('"""Never reads RESULTS.md."""\ndef g():\n    """RESULTS.md"""\n    return "a/RESULTS.md"\n')
        return _code_strings(f) == ["a/RESULTS.md"]
