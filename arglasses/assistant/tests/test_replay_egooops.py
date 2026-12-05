"""EgoOops replay (assistant/replay/egooops.py) on a small synthetic fixture: no network, no corpus needed.

Fixture (synthetic text and times; it copies no annotation): two tasks with three instructions each, 'ion' (in the
chemistry subset) and 'cardboard' (not), and four videos:
    V1 ion        s0, s1, s2 done right
    V2 ion        s0; an undefined (-1) mispick of 2 s; s1 with the wrong object (class 0, never redone); s2
    V3 cardboard  s0, s2: instruction 1 has no segment (a skipped step)
    V4 cardboard  s1 before s0 (an order deviation, both done right), s2, then a 6 s undefined mispick
The segments of V4 are given out of order to check the sort on load.
"""
import ast
import hashlib
import json
import math
import re
from pathlib import Path

import pytest
import yaml

from assistant.events import Alert
from assistant.replay import egooops as eo

REPLAY = Path(eo.__file__).resolve().parent
DATA = REPLAY.parents[1] / "data" / "egooops-corpus.yaml"
INSTR = {"ion": ["synthetic a", "synthetic b", "synthetic c"],
         "cardboard": ["synthetic x", "synthetic y", "synthetic z"]}


def seg(start, end, ins, labels=()):
    return dict(startTime=float(start), endTime=float(end), instruction=ins, labels=list(labels),
                caption="synthetic note" if labels else "")


VIDEOS = [
    dict(task_id="ion", video_id="V1", segments=[seg(0, 10, 0), seg(12, 20, 1), seg(22, 30, 2)]),
    dict(task_id="ion", video_id="V2", segments=[seg(0, 10, 0), seg(11, 13, -1, [1]), seg(14, 20, 1, [0]),
                                                 seg(22, 30, 2)]),
    dict(task_id="cardboard", video_id="V3", segments=[seg(0, 10, 0), seg(12, 20, 2)]),
    dict(task_id="cardboard", video_id="V4", segments=[seg(20, 28, 2), seg(0, 8, 1), seg(10, 18, 0),
                                                       seg(29, 35, -1, [1])]),
]


def make_fixture(root: Path) -> dict:
    """Write the fixture cache; return its manifest (path -> sha256)."""
    (root / "meta" / "microqr").mkdir(parents=True)
    files = {"meta/metadata.json": json.dumps(dict(videos=VIDEOS, instructions=INSTR)),
             "meta/mistake_classes.json": json.dumps([f"synthetic class {i}" for i in range(6)]),
             "meta/microqr/ion.json": json.dumps({"1": "synthetic plate", "2": "synthetic tweezers"}),
             "LICENSE": "synthetic licence text\n"}
    for rel, text in files.items():
        (root / rel).write_text(text)
    return {rel: hashlib.sha256((root / rel).read_bytes()).hexdigest() for rel in files}


@pytest.fixture()
def cache(tmp_path, monkeypatch):
    root = tmp_path / "egooops"
    manifest = make_fixture(root)
    monkeypatch.setattr(eo, "MANIFEST", manifest)
    monkeypatch.setattr(eo, "corpus_commit", lambda r: eo.CORPUS_COMMIT)  # the fixture is not a git clone
    return root


@pytest.fixture()
def corpus(cache):
    return eo.load_corpus(cache)


def video(corpus, vid):
    return next(v for v in corpus.videos if v.id == vid)


def ask(t, step):
    return Alert(t, "ASK", "unverified", step, "synthetic ask", dict(check="step"))


def oracle_asks(corpus, vid, seen_at="end"):
    v = video(corpus, vid)
    alerts = eo.replay(eo.build_procedure(v.task, v.n_steps), eo.oracle_feed(v, seen_at), eo.Policy())
    return [a for a in alerts if a.level == "ASK"]


# ------------------------------------------------------------------------------------------- parser
def test_parser_keeps_times_steps_and_labels_and_never_indexes_with_minus_one(corpus):
    assert corpus.tasks == {"ion": 3, "cardboard": 3}
    assert corpus.commit == eo.CORPUS_COMMIT and corpus.n_classes == 6 and corpus.qr_objects == {"ion": 2}
    v2 = video(corpus, "V2")
    und = [s for s in v2.segments if s.instruction == -1]
    assert len(und) == 1 and und[0].step is None and und[0].labels == (1,)
    assert all(s.step != 2 for s in und)  # -1 is "no step", never instructions[-1] (the last step)
    assert [s.step for s in v2.performed()] == [0, 1, 2]
    assert v2.correct_steps() == {0, 2} and v2.missing_steps() == []
    assert video(corpus, "V3").missing_steps() == [1]
    v4 = video(corpus, "V4")
    assert [s.start for s in v4.segments] == sorted(s.start for s in v4.segments)  # sorted on load
    assert corpus.diag["videos_reordered_on_load"] == 1 and corpus.diag["undefined_segments"] == 2
    assert corpus.diag["caption_label_mismatch"] == 0 and corpus.diag["multi_label_segments"] == 0
    assert v4.last_end == 35 and v4.hours == pytest.approx(35 / 3600)
    assert video(corpus, "V1").chemistry and not v4.chemistry


@pytest.mark.parametrize("bad", [dict(instruction=3), dict(instruction=-2), dict(labels=[6])])
def test_parser_rejects_out_of_range_instruction_or_label(bad):
    v = dict(task_id="ion", video_id="X", segments=[dict(seg(0, 5, 0), **bad)])
    with pytest.raises(ValueError):
        eo.parse_metadata(dict(videos=[v], instructions=INSTR), 6, eo.Counter())


def test_parser_reads_no_text_into_the_corpus(corpus):
    text = repr(corpus)
    assert "synthetic" not in text  # instruction texts, captions and class names are not kept


# ------------------------------------------------------------------------------------------- procedure
def test_linear_procedure_is_built_in_memory_with_step_only_checks():
    p = eo.build_procedure("ion", 4)
    assert [s.id for s in p.steps] == ["s0", "s1", "s2", "s3"]
    assert [s.verify for s in p.steps] == [[], ["s0"], ["s1"], ["s2"]]  # a linear chain
    assert all(s.checks() == ["step"] for s in p.steps)
    assert all(p.max_severity(s.id) == eo.SEVERITY for s in p.steps) and p.setting == eo.SETTING
    assert all(s.name == f"ion instruction {i}" for i, s in enumerate(p.steps))  # no annotation text
    assert eo.CORPUS_COMMIT in p.source


# ------------------------------------------------------------------------------------------- feeds
def test_oracle_feed_starts_and_sees_each_step_segment_and_skips_undefined(corpus):
    obs = eo.oracle_feed(video(corpus, "V2"))
    assert [(o.kind, o.step, o.t) for o in obs] == [
        ("step_start", "s0", 0), ("step_seen", "s0", 10), ("step_start", "s1", 14), ("step_seen", "s1", 20),
        ("step_start", "s2", 22), ("step_seen", "s2", 30)]
    assert all(o.kind == "step_start" for o in eo.oracle_feed(video(corpus, "V2"), "none"))
    with pytest.raises(ValueError):
        eo.oracle_feed(video(corpus, "V2"), "later")


def test_design_feed_is_deterministic_and_fp0_shares_the_other_draws(corpus):
    v = video(corpus, "V3")
    ch = eo.channels("lofi")
    ch = eo.replace(ch, fp_per_min=30.0)  # many spurious recognitions on a 20 s video
    a = eo.design_feed(v, ch, eo.video_rng(7, v))
    b = eo.design_feed(v, ch, eo.video_rng(7, v))
    assert [(o.t, o.kind, o.step) for o in a] == [(o.t, o.kind, o.step) for o in b]
    z = eo.design_feed(v, eo.replace(ch, fp_per_min=0.0), eo.video_rng(7, v))
    assert [(o.t, o.step) for o in z] == [(o.t, o.step) for o in a if o.channel != "step-fp"]
    assert any(o.channel == "step-fp" for o in a) and not any(o.channel == "step-fp" for o in z)
    for o in a:
        assert o.step != "s1" or o.channel == "step-fp"  # a skipped instruction is never started or truly seen
        if o.channel == "step":
            assert o.t >= {"s0": 10, "s2": 20}[o.step] + ch.delay_s
    assert eo.step_sequence(v) == [0, 1, 2]  # the skipped instruction in its place, as perception.py's trace


def test_design_feed_gives_undefined_segments_nothing(corpus):
    v = video(corpus, "V2")
    ch = eo.replace(eo.channels("hifi"), fp_per_min=0.0, p_next=1.0, recall=1.0)
    obs = eo.design_feed(v, ch, eo.video_rng(7, v))
    assert sorted(o.step for o in obs if o.kind == "step_start") == ["s0", "s1", "s2"]
    assert not [o for o in obs if 11 <= (o.t_cap or 0) <= 13]


# ------------------------------------------------------------------------------------------- false ASKs
def test_false_ask_definition(corpus):
    v2, v3, v4 = (video(corpus, x) for x in ("V2", "V3", "V4"))
    assert eo.ask_kind(v2, ask(25, "s0")) == "false_done"  # s0 was done right and had ended
    assert eo.ask_kind(v4, ask(0, "s0")) == "false_early"  # s0 is done right later
    assert eo.ask_kind(v2, ask(25, "s1")) == "mistake_only"  # s1's only segment carries a label
    assert eo.ask_kind(v3, ask(12, "s1")) == "missing"  # instruction 1 has no segment
    r = eo.score_video(v2, [ask(25, "s0"), ask(26, "s1"), Alert(27, "CUE", "info", "s2", "synthetic cue")])
    assert r["asks"] == 2 and r["false"] == 1 and r["kinds"]["mistake_only"] == 1 and r["correct_steps"] == 2
    assert r["first_ask"] == {0: 25, 1: 26}


def test_false_asks_split_into_report_pending_and_never_recognised(corpus):
    v = video(corpus, "V1")  # s0 [0, 10], s1 [12, 20], s2 [22, 30], all done right
    proc = eo.build_procedure(v.task, v.n_steps)
    ch = eo.replace(eo.channels("hifi"), p_next=1.0, recall=1.0, fp_per_min=0.0, delay_s=20.0)
    obs = eo.design_feed(v, ch, eo.video_rng(7, v))
    r = eo.score_video(v, eo.replay(proc, obs, eo.Policy()), obs)
    # s1's gate opens at 12 s, s2's at 22 s; s0 and s1 are reported only 20 s after they end: both ASKs are false
    # 'after done' and their true recognition arrives after the ASK
    assert r["asks"] == 2 and r["kinds"]["false_done"] == 2 and r["false_done_pending"] == 2
    no_delay = eo.replace(ch, delay_s=0.0, lat_s=0.0)
    obs0 = eo.design_feed(v, no_delay, eo.video_rng(7, v))
    assert eo.score_video(v, eo.replay(proc, obs0, eo.Policy()), obs0)["asks"] == 0
    missed = eo.replace(ch, recall=0.0)  # nothing is recognised: the same ASKs are recall misses
    obs1 = eo.design_feed(v, missed, eo.video_rng(7, v))
    r1 = eo.score_video(v, eo.replay(proc, obs1, eo.Policy()), obs1)
    assert r1["kinds"]["false_done"] == 2 and r1["false_done_pending"] == 0
    g = eo.gap_stats([v])
    assert g["n"] == 2 and g["median"] == pytest.approx(2.0) and g["below"]["5"] == 1.0


def test_oracle_asks_only_on_order_deviations_and_skips(corpus):
    assert not oracle_asks(corpus, "V1") and not oracle_asks(corpus, "V2")
    (a3,) = oracle_asks(corpus, "V3")  # s2 starts: its gate asks about the skipped s1
    assert a3.step == "s1" and eo.ask_kind(video(corpus, "V3"), a3) == "missing"
    (a4,) = oracle_asks(corpus, "V4")  # s1 first: its gate asks about s0, which is done right later
    assert a4.step == "s0" and a4.t == 0 and eo.ask_kind(video(corpus, "V4"), a4) == "false_early"
    start_only = oracle_asks(corpus, "V1", "none")  # the literal start-only feed asks about every predecessor
    assert [a.step for a in start_only] == ["s0", "s1"]


def test_summaries_and_tables_on_the_fixture(corpus):
    pol = eo.Policy()
    runs = {"oracle": eo.replay_corpus(corpus, "oracle", pol)}
    s = eo.summarize(runs["oracle"], eo.subsets(corpus)["all"])
    hours = sum(v.hours for v in corpus.videos)
    assert s["false_asks"] == 1 and s["asks"] == 2 and s["false_per_h"] == pytest.approx(1 / hours)
    assert s["correct_steps"] == 3 + 2 + 2 + 3 and s["kinds"] == dict(false_done=0, false_early=1, missing=1,
                                                                      mistake_only=0)
    assert eo.subsets(corpus)["chemistry"] == {"V1", "V2"}
    m = eo.missing_table(corpus, runs)
    assert m["n"] == 1 and m["gate_visible"] == 1 and m["asked"]["oracle"]["k"] == 1
    rows = {r["name"]: r for r in eo.class_table(corpus, runs)}
    assert rows["Object"]["tied"] == 1 and rows["Object"]["never_right"] == 1
    assert rows["Mispick"]["undefined"] == 2 and rows["Mispick"]["tied"] == 0
    assert all(r["step_gate_visible"] == 0 for r in rows.values())  # by construction (recall ignores correctness)
    # the other bound: V2's s1 is never done right and s2 follows, so a gate sees it if wrong steps go unrecognised
    assert rows["Object"]["visible_if_unrecognised"] == 1 and rows["Mispick"]["visible_if_unrecognised"] == 0
    assert s["performed_steps"] == 3 + 3 + 2 + 3  # (video, step) pairs with any segment


def test_p16_form_gives_both_readings():
    fa = {run: {sub: dict(false_asks=a, asks=a + 2, correct_steps=10, performed_steps=12)
                for sub in ("all", "chemistry", "other")} for run, a in (("design", 4), ("design_fp0", 6))}
    q = eo.p16_form(fa, dict(r_per_h=20.0))["all"]
    assert q["value"] == pytest.approx(6 / 10 * 20) and q["literal"]["value"] == pytest.approx(8 / 12 * 20)


def test_cc4d_comparability_is_checked_not_asserted(tmp_path, monkeypatch):
    for rel in eo.CC4D_P16_CODE:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(f"synthetic {rel}\n")
    monkeypatch.setattr(eo, "CC4D_P16_CODE", {rel: eo._sha256(tmp_path / rel) for rel in eo.CC4D_P16_CODE})
    reps = {t: dict(channels=dict(d, src=dict(asr_limit_dba=d["asr_limit_dba"])), policy=dict(eo.CC4D_P16_POLICY),
                    program_step_rate=dict(eo.CC4D_P16_R)) for t, d in eo.CC4D_P16_DESIGN.items()}
    assert eo.cc4d_comparable(reps, tmp_path) == dict(equal=True, differs=[])
    reps["lofi"]["channels"]["delay_s"] = 4.07
    (tmp_path / "assistant/engine.py").write_text("changed\n")
    got = eo.cc4d_comparable(reps, tmp_path)
    assert not got["equal"] and "assistant/engine.py" in got["differs"]
    assert any(d.startswith("designs/lofi: delay_s") for d in got["differs"])


# ------------------------------------------------------------------------------------------- self-corrected grasps
def test_grasp_release_counting(corpus):
    g = eo.grasp_stats(corpus.videos, 1.0)
    assert g["mispick_n"] == 2 and g["object_n"] == 1
    assert g["share"] == pytest.approx(2 / 3) and g["share_wilson"] == eo.wilson(2, 3)
    assert g["dur_median_s"] == pytest.approx(4.0)  # durations 2 s and 6 s
    assert g["dur_p90_linear_s"] == pytest.approx(2 + 0.9 * 4) and g["dur_p90_nearest_rank_s"] == 6
    assert g["mispick_per_h"] == pytest.approx(2 / sum(v.hours for v in corpus.videos))
    assert g["mispick_per_video_h"] == 2.0
    assert g["released_within"]["2"] == 0.5 and g["released_within"]["6"] == 1.0
    chem = eo.grasp_stats([v for v in corpus.videos if v.chemistry])
    assert chem["mispick_n"] == 1 and chem["share"] == 0.5 and math.isnan(chem["mispick_per_video_h"])


def test_intervals_and_percentiles():
    lo, hi = eo.garwood(0, 1.0)
    assert lo == 0 and hi == pytest.approx(3.689, abs=1e-3)
    lo, hi = eo.garwood(10, 2.0)
    assert lo == pytest.approx(4.795 / 2, abs=1e-3) and hi == pytest.approx(18.390 / 2, abs=1e-3)
    lo, hi = eo.wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-4) and hi == pytest.approx(0.7634, abs=1e-4)
    assert eo.p90_nearest_rank([float(x) for x in range(1, 25)]) == 22
    lo, hi = eo.bootstrap_rate([(0, 1.0), (10, 1.0)], draws=500)
    assert 0 <= lo <= 5 <= hi <= 10


# ------------------------------------------------------------------------------------------- fail closed
def run_cli(cache, tmp_path, *extra):
    out, md = tmp_path / "out", tmp_path / "EGOOOPS.md"
    out.mkdir(exist_ok=True)
    eo.main(["--cache", str(cache), "--out", str(out), "--results", str(md), "--code-state", "test", *extra])
    return out, md


def test_cli_writes_dryrun_json_and_results_naming_the_commit(cache, tmp_path):
    out, md = run_cli(cache, tmp_path)
    for t in eo.TIERS:
        text = (out / f"egooops_{t}.json").read_text()
        assert text.splitlines()[0] == "DRYRUN"
        body = json.loads(text.split("\n", 1)[1])
        assert body["corpus"]["commit"] == eo.CORPUS_COMMIT and body["tier"] == t
        assert set(body["false_asks"]) == set(eo.RUNS + eo.SENSITIVITIES)
    lines = md.read_text().splitlines()
    assert lines[0] == "DRYRUN" and "ec0746d" in md.read_text()
    assert "synthetic" not in md.read_text() and "V1" not in md.read_text()  # counts only, no text or video ids


def test_manifest_mismatch_fails_closed_and_writes_nothing(cache, tmp_path, monkeypatch):
    out = tmp_path / "out"
    out.mkdir()
    (out / "egooops_lofi.json").write_text("DRYRUN\n{}\n")  # an older value must not survive a refused run
    bad = dict(eo.MANIFEST, **{"meta/metadata.json": "0" * 64})
    monkeypatch.setattr(eo, "MANIFEST", bad)
    with pytest.raises(SystemExit) as e:
        run_cli(cache, tmp_path)
    assert e.value.code not in (0, None)
    assert not list(out.iterdir()) and not (tmp_path / "EGOOOPS.md").exists()
    with pytest.raises(eo.ReplayRefused, match="sha256"):
        eo.load_corpus(cache)


def test_edited_file_with_unchanged_commit_fails_closed(cache, tmp_path):
    d = json.loads((cache / eo.META).read_text())
    d["videos"][0]["segments"][0]["endTime"] = 99.0
    (cache / eo.META).write_text(json.dumps(d))
    with pytest.raises(SystemExit) as e:
        run_cli(cache, tmp_path)
    assert e.value.code not in (0, None) and not list((tmp_path / "out").iterdir())


def test_other_commit_or_missing_cache_fails_closed(cache, tmp_path, monkeypatch):
    monkeypatch.setattr(eo, "corpus_commit", lambda r: "0" * 40)
    with pytest.raises(eo.ReplayRefused, match="not the pinned"):
        eo.load_corpus(cache)
    with pytest.raises(SystemExit):
        run_cli(cache, tmp_path)
    with pytest.raises(eo.ReplayRefused, match="--fetch"):
        eo.load_corpus(tmp_path / "nothing-here")


def test_plain_directory_is_not_a_pinned_clone(tmp_path):
    root = tmp_path / "egooops"
    manifest = make_fixture(root)
    assert eo.corpus_commit(root) is None  # not a git work tree of its own
    with pytest.raises(eo.ReplayRefused, match="not the pinned"):
        eo.load_corpus(root, manifest)


def test_cache_inside_the_repository_is_refused(tmp_path):
    repo = REPLAY.parents[2]  # arglasses/assistant/replay -> the repository root (the parent of arglasses/)
    assert eo.repo_root() == repo
    assert not eo.cache_dir().resolve().is_relative_to(repo)
    inside = REPLAY / "egooops-cache"
    with pytest.raises(eo.ReplayRefused, match="outside the repository"):
        eo.fetch(inside)  # refused before any clone is attempted
    with pytest.raises(eo.ReplayRefused, match="outside the repository"):
        eo.load_corpus(inside)
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(SystemExit):
        eo.main(["--cache", str(inside), "--out", str(out), "--no-results"])
    assert not inside.exists() and not list(out.iterdir())


# ------------------------------------------------------------------------------------------- data hygiene
def test_module_imports_nothing_from_the_cache():
    allowed = {"__future__", "argparse", "bisect", "hashlib", "json", "math", "os", "subprocess", "zlib",
               "collections", "dataclasses", "datetime", "pathlib", "numpy", "scipy", "calc"}
    src = (REPLAY / "egooops.py").read_text()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            assert all(a.name.split(".")[0] in allowed for a in node.names), ast.dump(node)
        elif isinstance(node, ast.ImportFrom):
            assert node.level > 0 or node.module.split(".")[0] in allowed, node.module
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in {"exec", "eval", "compile", "__import__", "open"}, node.func.id
    assert not re.search(r"\b(importlib|runpy|sys\.path|exec_module|spec_from_file_location|pickle|marshal|shelve|"
                         r"yaml\.load|unsafe_load)\b", src)
    calls = re.findall(r"subprocess\.run\(\[([^\]]*)\]", src)  # git only: clone, rev-parse, status
    assert calls and all(c.strip().startswith('"git"') for c in calls)


def test_manifest_and_committed_results_hold_no_corpus_data():
    assert set(eo.MANIFEST) >= {eo.META, eo.CLASSES_FILE, "LICENSE"}
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for h in eo.MANIFEST.values())
    assert not [p for p in REPLAY.rglob("*") if p.suffix.lower() in {".mp4", ".zip"} or p.name == "metadata.json"]
    md = REPLAY / "EGOOOPS.md"
    if md.exists():
        text = md.read_text()
        assert text.splitlines()[0] == "DRYRUN" and eo.CORPUS_COMMIT in text
        assert not re.search(r"\bS1[0-9]{6}\b", text)  # no EgoOops video id: no per-video data


def test_no_design_or_engine_value_cites_the_egooops_record():
    """No tuning on this corpus: a design, simulator or engine value sourced to the EgoOops record needs its own
    Rule-changes entry and a held-out split rule (P16 item 7; EGOOOPS.md). Remove this guard only with that entry."""
    root = REPLAY.parents[1]
    files = [p for p in (root / "designs").rglob("*") if p.is_file()]
    files += [p for p in (root / "assistant" / "sim").rglob("*") if p.is_file()] + [root / "assistant" / "engine.py"]
    hits = [str(p.relative_to(root)) for p in files if "egooops-corpus" in p.read_text(errors="ignore")]
    assert not hits, f"{hits}: needs its own Rule-changes entry and a held-out split rule (P16 item 7)"


def test_data_record_is_sourced_and_matches_the_corpus_when_cached():
    recs = yaml.safe_load(DATA.read_text())
    rec = next(r for r in recs if r["id"] == "egooops-corpus-counts")
    for k, spec in rec["specs"].items():
        assert set(spec) >= {"v", "src"}, k
        src = spec["src"]
        assert src.startswith((eo.RAW, eo.PAPER, eo.SUPPLEMENT)) or src.startswith(f"derived: {eo.RAW}"), (k, src)
    try:
        corpus = eo.load_corpus()
    except eo.ReplayRefused as e:
        pytest.skip(f"real corpus not cached and verified here: {e}")
    c = eo.corpus_counts(corpus)
    chem = [v for v in corpus.videos if v.chemistry]
    rest = [v for v in corpus.videos if not v.chemistry]
    g = {sub: eo.grasp_stats(vs, eo.video_hours(vs, c["per_task"]))
         for sub, vs in (("all", corpus.videos), ("chemistry", chem), ("other", rest))}
    want = dict(videos_n=c["videos"], segments_n=c["segments"], mistake_segments_n=c["mistakes"],
                correct_segments_n=c["correct"], undefined_segments_n=c["undefined"],
                missing_instruction_pairs_n=c["missing_pairs"], videos_without_mistake_n=c["videos_without_mistake"],
                annotated_span_h=c["hours_annotated_span"], segment_time_h=c["hours_in_segments"],
                chemistry_videos_n=len(chem), chemistry_annotated_span_h=sum(v.hours for v in chem),
                chemistry_mistake_segments_n=sum(1 for v in chem for s in v.segments if s.labels))
    want.update({f"class{i}_{eo.CLASS_INFO[i][0].lower()}_n": n for i, n in c["classes"].items()})
    for sub in ("all", "chemistry", "other"):
        p = "" if sub == "all" else f"{sub}_"
        want.update({f"{p}mispick_per_h": g[sub]["mispick_per_h"], f"{p}mispick_share_frac": g[sub]["share"],
                     f"{p}mispick_share_wilson_lo_frac": g[sub]["share_wilson"][0],
                     f"{p}mispick_share_wilson_hi_frac": g[sub]["share_wilson"][1],
                     f"{p}mispick_dur_median_s": g[sub]["dur_median_s"],
                     f"{p}mispick_dur_p90_s": g[sub]["dur_p90_linear_s"]})
    want.update(mispick_dur_p90_nearest_rank_s=g["all"]["dur_p90_nearest_rank_s"],
                mispick_per_video_h=g["all"]["mispick_per_video_h"],
                chemistry_mispick_per_video_h=g["chemistry"]["mispick_per_video_h"],
                object_dur_median_s=g["all"]["object_dur_median_s"],
                mispick_released_within_8s_frac=g["all"]["released_within"]["8"])
    for k, v in want.items():
        assert k in rec["specs"], k
        assert rec["specs"][k]["v"] == pytest.approx(v, rel=0.01, abs=0.0051), k
