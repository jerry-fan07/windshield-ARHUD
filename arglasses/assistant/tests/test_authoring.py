"""Site SOP authoring (assistant/authoring/, sites/): validate CLI, label enrolment, SOP drafts, traceable cue text.

Acceptance (cycles/c005/side_items.json, site-sop-authoring): validate reports a known bad file's errors and passes a
good one; enroll-labels round-trips a CSV; draft on a short SOP fixture with a fake client yields a file that
procedure.validate accepts and whose value steps all carry doc and revision; the cue helper never prints a raw field
key; procedure.load_all() ids are unchanged. No test opens a socket and no Claude model id appears in these files.
"""
from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
from dataclasses import fields
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from assistant import guard
from assistant import procedure as P
from assistant.authoring import labels as L
from assistant.authoring import llm
from assistant.authoring.__main__ import main
from assistant.authoring.cue import cue_text, display_message, source_tag
from assistant.authoring.draft import draft
from assistant.authoring.sop import parse_quantities, parse_sop
from assistant.authoring.validate import check
from assistant.engine import Engine
from assistant.events import Obs

ROOT = P.HERE.parent  # arglasses/
SITE = ROOT / "sites" / "example"
EX_SOP = SITE / "sop" / "cdc-006-00019_rev08_excerpt.txt"
EX_PROC = SITE / "procedures" / "ex_cdc_setup.yaml"
EX_LABELS_CSV = SITE / "labels.csv"
EX_LABELS = SITE / "labels.yaml"
SCORED_IDS = ["AM-1", "AM-2", "AM-3", "AM-4", "WL-1", "WL-2", "WL-3", "WL-4"]


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("test_authoring opened a network connection")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


def all_procedure_files():
    return (sorted((P.HERE / "procedures").glob("*.yaml")) + sorted((P.HERE / "procedures" / "real").glob("*.yaml"))
            + sorted((SITE / "procedures").glob("*.yaml")))


# ------------------------------------------------------------------ validate

BAD = """\
id: BAD-1
title: Bad wheel change
setting: moon
steps:
  - {id: jack, name: Jack the axle, dur_s: [300, 600]}
  - id: torque
    name: Torque the axle nut
    dur_s: [60, 120]
    value: {kind: torque_ftlb, expected: "150 ft-lb", wrong: 75, in_view: 1.0}
  - id: lock
    name: Lock the nut
    dur_s: [120, 60]
    detail: {what: aircraft is airworthy, size_mm: 2, dist_mm: 500}
    verify: [lower]
  - {id: lower, name: Lower the aircraft, dur_s: [300, 600]}
errors:
  - {id: torque_wrong, type: wrong_value, step: torque, commit: jack}
  - {id: no_pin, type: detail, step: lock, commit: lower, severity: 3}
  - {id: oops, type: wrong_label, step: lower, commit: self_end}
"""
# (line, rule, text in the message): every problem in BAD, each at its own line
BAD_EXPECTED = [
    (3, "validate", "unknown setting 'moon'"),
    (9, "validate", "'in_view' would override"),
    (9, "validate", "missing tol"),
    (9, "engine", "expected must be a number"),
    (12, "validate", "dur_s min > max"),
    (13, "guard", "c.airworth"),
    (14, "validate", "verify 'lower' must be an earlier step"),
    (17, "validate", "commit 'jack' must be a later step"),
    (19, "validate", "type 'wrong_label'"),
]


def test_validate_reports_every_error_of_a_known_bad_file_with_its_line(tmp_path, capsys):
    f = tmp_path / "bad.yaml"
    f.write_text(BAD)
    with pytest.raises(AssertionError):  # procedure.load stops at the first one
        P.load(f)
    rep = check(f)
    got = [(p.line, p.rule, p.message) for p in rep.errors]
    for line, rule, text in BAD_EXPECTED:
        assert any(ln == line and r == rule and text in m for ln, r, m in got), (line, rule, text, got)
    assert len(rep.errors) == len(BAD_EXPECTED)
    assert main(["validate", str(f)]) == 1
    out = capsys.readouterr().out
    assert f"{f}:13: error: steps.lock.detail.what" in out and "FAIL (9 errors" in out


def test_validate_structure_errors_name_the_line(tmp_path):
    f = tmp_path / "s.yaml"
    f.write_text("id: X\ntitle: t\nsetting: hangar\nsteps:\n  - id: a\n    name: A\n    dur_s: [1, 2]\n"
                 "    source: {doc: AMM 27-30-02, revision: '1', section: step q}\n  - {id: b, name: B}\n")
    rep = check(f)
    assert [(p.line, p.where) for p in rep.errors] == [(8, "steps.a.source"), (9, "steps.b")]
    assert "TypeError" in rep.errors[0].message  # a step-level source key: procedure.Step has no such field
    g = tmp_path / "y.yaml"
    g.write_text("id: X\ntitle: [unclosed\n")
    rep = check(g)
    assert rep.errors[0].rule == "yaml" and rep.errors[0].line == 3


def test_validate_still_reports_under_python_O(tmp_path):
    """python -O strips procedure.validate's asserts; the CLI re-states them."""
    f = tmp_path / "bad.yaml"
    f.write_text(BAD)
    r = subprocess.run([sys.executable, "-O", "-m", "assistant.authoring", "validate", str(f)], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "unknown setting 'moon'" in r.stdout and "missing tol" in r.stdout


@pytest.mark.parametrize("path", all_procedure_files(), ids=lambda p: p.name)
def test_validate_passes_every_good_file(path):
    rep = check(path)
    assert rep.ok, rep.lines()
    assert main(["validate", str(path)]) == 0


def test_strict_mode_fails_an_unreviewed_draft_and_passes_a_reviewed_one(tmp_path):
    assert check(EX_PROC).ok
    rep = check(EX_PROC, strict=True)
    assert rep.errors and all(p.rule == "site.review" for p in rep.errors)
    d = yaml.safe_load(EX_PROC.read_text())
    d["draft"].update(status="reviewed", approved_by="test reviewer", approved_on="2026-12-05")
    for s in d["steps"]:
        for k in ("object", "value"):
            if s.get(k):
                s[k].pop("review")
    f = tmp_path / "reviewed.yaml"
    f.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True))
    assert check(f, strict=True).ok


# ------------------------------------------------------------------ enroll-labels

def test_enroll_labels_round_trips_a_csv(tmp_path):
    labels = L.enroll(L.read_csv(EX_LABELS_CSV), auto=True)
    assert [lb.text for lb in labels] == ["2019-nCoV_N1", "2019-nCoV_N2", "RP", "nCoVPC"]
    by = {lb.text: lb for lb in labels}
    assert by["2019-nCoV_N1"].lookalikes == ["2019-nCoV_N2"] and by["RP"].lookalikes == []
    assert all(lb.char_mm is None and lb.char_mm_src.startswith("ASSUMED") for lb in labels)
    text = L.to_csv(labels)
    assert L.to_csv(L.parse_csv(text)) == text  # CSV -> labels -> CSV is exact
    assert [vars(x) for x in L.parse_csv(text)] == [vars(x) for x in labels]
    out, csv_out = tmp_path / "labels.yaml", tmp_path / "labels.csv"
    assert main(["enroll-labels", str(EX_LABELS_CSV), "--auto-lookalikes", "--site", "example", "-o", str(out)]) == 0
    assert [vars(x) for x in L.read_yaml(out)] == [vars(x) for x in labels]  # CSV -> YAML -> labels
    assert main(["enroll-labels", str(out), "--csv", str(csv_out)]) == 0  # YAML -> CSV
    assert csv_out.read_text() == text
    # the committed example list is what the command writes (run from arglasses/ with the relative path)
    assert L.to_yaml(labels, site="example", origin="sites/example/labels.csv") == EX_LABELS.read_text()


def test_enroll_labels_from_ocr_text_and_collisions(tmp_path, capsys):
    d = tmp_path / "ocr"
    d.mkdir()
    (d / "a.txt").write_text("Stock 1 mg/mL\nLOT 2611A EXP 2027-06\n")
    (d / "b.txt").write_text("Stock 10 mg/mL\n")
    (d / "c.txt").write_text("\n\n")
    labels = L.enroll(L.read_any(d))
    assert [lb.text for lb in labels] == ["Stock 1 mg/mL", "Stock 10 mg/mL"]
    assert labels[0].ocr_extra == ["LOT 2611A EXP 2027-06"] and labels[0].lookalikes == ["Stock 10 mg/mL"]
    f = tmp_path / "dup.csv"
    f.write_text("text\nStock 1 mg/mL\nStock 1 mg /mL\n")
    assert main(["enroll-labels", str(f)]) == 1  # the exact matcher removes whitespace: the two are one label
    assert "same label to the exact matcher" in capsys.readouterr().out


def test_object_for_a_label_is_a_valid_object_check():
    lb = L.enroll([L.Label("2019-nCoV_N1"), L.Label("2019-nCoV_N2")])[0]
    obj = L.object_for(lb)
    assert obj["label"] == "2019-nCoV_N1" and obj["lookalike"] == "2019-nCoV_N2"


# ------------------------------------------------------------------ SOP parsing and draft

def test_quantities_are_read_from_text_and_containers_and_multiples_skipped():
    qs, skipped = parse_quantities("Label one 1.5 mL microcentrifuge tube; N x 8.5 µL; set 66 ± 8.0 lbs")
    assert [(q.expected, q.tol, q.kind, q.unit) for q in qs] == [(66.0, 8.0, "tension_lb", "lb")]
    assert len(skipped) == 2
    qs, _ = parse_quantities("torque to 12-15 in-lb, then 150 +/- 5 ft-lb at 37 °C and pH 7.4")
    assert [(q.expected, q.tol, q.kind) for q in qs] == [(13.5, 1.5, "torque_inlb"), (150.0, 5.0, "torque_ftlb"),
                                                         (37.0, None, "temp_c"), (7.4, None, "ph")]
    assert qs[0].from_range


def test_example_draft_is_reproducible_and_traceable(tmp_path):
    """The committed example is exactly what the rule-based drafter writes; it loads; every value names its source."""
    res = draft(EX_SOP, enrolled=L.read_yaml(EX_LABELS), display_path=EX_SOP.relative_to(ROOT).as_posix())
    assert res.method == "rule-based"
    assert res.text == EX_PROC.read_text()
    p = P.load(EX_PROC)
    vals = [s for s in p.steps if s.value]
    assert [(s.value["expected"], s.value["source"]["section"]) for s in vals] == [
        (15, "p.18 step 10"), (5, "p.18 step 12"), (5, "p.19 step 4"), (5, "p.19 step 1")]
    for s in vals:
        assert s.value["source"]["doc"] == "CDC-006-00019" and s.value["source"]["revision"] == "08"
        assert s.value["review"] == "needs review" and s.value["unit"] == "uL"
        assert s.value["src"].split(": '", 1)[1].split("'")[0] in EX_SOP.read_text()  # the quote is SOP text
    obj = [s for s in p.steps if s.object]
    assert [s.object["label"] for s in obj] == ["nCoVPC"]
    sop = parse_sop(EX_SOP.read_text())
    assert sop.header["doc"] == "CDC-006-00019" and len(sop.steps) == 21
    assert not any("4°C" in q.quote for st in sop.steps for q in parse_quantities(st.text)[0])  # NOTE text unread


FIXTURE_SOP = """\
# Test fixture, not a document transcription: an abbreviated card built on the Beech 1900D elevator rigging limit
# as NTSB AAR-04/01 appendix D reproduces it (Temporary Revision No. 27-7, Feb 12/03, page 6 of 8, steps l and o).
Title: Elevator cable tension check (test fixture)
Document: Beech 1900D AMM 27-30-02
Revision: TR 27-7
Effective: 2003-02-12
## Elevator Control System Rigging
l) [p.6] Refer to Figure 203 and check the cable tension with a tensiometer.
o) [p.6] The allowable limit for combined cable tension is 66 ± 8.0 lbs.
"""


class FakeMessages:
    def __init__(self, answer, stop="end_turn"):
        self.answer, self.stop, self.calls = answer, stop, []

    def create(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=json.dumps(
            self.answer))])


class FakeFactory:
    """Stands in for anthropic.Anthropic: records whether the gate built a client."""

    def __init__(self, answer, stop="end_turn"):
        self.messages = FakeMessages(answer, stop)
        self.built = []

    def __call__(self, **kw):
        self.built.append(kw)
        return SimpleNamespace(messages=self.messages)


ANSWER = {
    "title": "Elevator cable tension check (test fixture)", "doc": "", "revision": "", "date": "",
    "setting": "hangar",
    "steps": [
        {"section": "p.6 step l", "name": "Check cable tension with a tensiometer",
         "text": "Refer to Figure 203 and check the cable tension with a tensiometer.",
         "value_quotes": ["70 lbs"], "labels": ["P/N 101-524001-1"]},  # neither is in the SOP: both dropped
        {"section": "p.6 step o", "name": "Elevator is airworthy at 66 lbs",  # breaks the guard: name replaced
         "text": "The allowable limit for combined cable tension is 66 ± 8.0 lbs.",
         "value_quotes": ["66 ± 8.0 lbs"], "labels": []},
    ]}
CONFIG = {"egress_enabled": True, "model": "test-model", "allowed_hosts": [llm.DEFAULT_HOST]}


def test_draft_with_a_fake_client_is_grounded_valid_and_traceable(tmp_path):
    sop = tmp_path / "card.txt"
    sop.write_text(FIXTURE_SOP)
    fac = FakeFactory(ANSWER)
    log = tmp_path / "draft.yaml.llm.jsonl"
    res = draft(sop, use_llm=True, config=CONFIG, factory=fac, log=log)
    assert res.method == "claude" and len(fac.built) == 1
    call = fac.messages.calls[0]
    assert call["model"] == "test-model" and call["output_config"]["format"]["type"] == "json_schema"
    assert FIXTURE_SOP in call["messages"][0]["content"]
    out = tmp_path / "draft.yaml"
    out.write_text(res.text)
    p = P.load(out)  # procedure.validate (safety guard included) accepts it
    assert check(out).ok
    vals = [s for s in p.steps if s.value]
    assert len(vals) == 1  # the invented '70 lbs' was dropped
    v = vals[0].value
    assert (v["expected"], v["tol"], v["kind"], v["unit"]) == (66, 8, "tension_lb", "lb")
    assert v["source"] == {"doc": "Beech 1900D AMM 27-30-02", "revision": "TR 27-7", "date": "2003-02-12",
                           "section": "p.6 step o"}
    assert vals[0].name == "SOP p.6 step o" and not any(s.object for s in p.steps)
    notes = " ".join(res.notes)
    assert "'70 lbs' not found verbatim" in notes and "P/N 101-524001-1" in notes and "c.airworth" in notes
    lines = log.read_text().splitlines()
    assert lines[0] == "DRYRUN" and len(lines) == 2
    rec = json.loads(lines[1])
    assert rec["host"] == llm.DEFAULT_HOST and rec["payload"] == "text" and rec["bytes"] > len(FIXTURE_SOP)
    assert cue_text(vals[0]) == ("DRAFT: SOP p.6 step o: set tension 66 +/- 8 lb per Beech 1900D AMM 27-30-02 "
                                 "rev TR 27-7 (2003-02-12) p.6 step o")


@pytest.mark.parametrize("cfg,why", [
    ({}, "egress_enabled is not true"),
    ({"egress_enabled": "yes", "model": "test-model", "allowed_hosts": [llm.DEFAULT_HOST]}, "egress_enabled"),
    ({"egress_enabled": True, "model": "test-model"}, "allowed_hosts"),
    ({"egress_enabled": True, "model": "<set to a current Claude model id>", "allowed_hosts": [llm.DEFAULT_HOST]},
     "no model id"),
], ids=["absent", "not-true", "host-not-allowed", "placeholder-model"])
def test_egress_gate_is_default_deny(tmp_path, cfg, why):
    sop = tmp_path / "card.txt"
    sop.write_text(FIXTURE_SOP)
    fac = FakeFactory(ANSWER)
    res = draft(sop, use_llm=True, config=cfg, factory=fac, log=tmp_path / "log.jsonl")
    assert fac.built == [] and not (tmp_path / "log.jsonl").exists()  # no client was built, nothing was sent
    assert res.method == "rule-based" and why in " ".join(res.notes)
    p = yaml.safe_load(res.text)
    assert [s["value"]["expected"] for s in p["steps"] if "value" in s] == [66]  # the rule-based draft still works
    example = yaml.safe_load((P.HERE / "authoring" / "config.example.yaml").read_text())
    with pytest.raises(llm.EgressOff):
        llm.gate(example)  # the shipped example config denies


def test_a_refusal_or_bad_answer_falls_back_to_rules(tmp_path):
    sop = tmp_path / "card.txt"
    sop.write_text(FIXTURE_SOP)
    for fac in (FakeFactory(ANSWER, stop="refusal"), FakeFactory({"steps": "nope"})):
        res = draft(sop, use_llm=True, config=CONFIG, factory=fac)
        assert res.method == "rule-based" and "rule-based fallback" in " ".join(res.notes)


def test_draft_cli_writes_a_valid_file(tmp_path, capsys):
    out = tmp_path / "ex.yaml"
    assert main(["draft", str(EX_SOP), "--labels", str(EX_LABELS_CSV), "-o", str(out), "--llm"]) == 0
    assert "validate: OK" in capsys.readouterr().out
    assert P.load(out).id == "EX-CDC-SETUP"


# ------------------------------------------------------------------ cue helper

def _raw_keys() -> set[str]:
    keys = {f.name for f in fields(P.Step)} | {f.name for f in fields(P.ErrorMode)} | {f.name for f in fields(
        P.Procedure)}
    keys |= {"doc", "revision", "date", "section", "review", "unit", "label", "kind", "expected", "tol"}
    for f in all_procedure_files():
        for s in yaml.safe_load(f.read_text())["steps"]:
            for k, v in s.items():
                if isinstance(v, dict):
                    keys |= set(v)
                    if "kind" in v:
                        keys.add(str(v["kind"]))
                    if isinstance(v.get("source"), dict):
                        keys |= set(v["source"])
    return keys


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text))


def _shown(step) -> set[str]:
    """Tokens of the step's own display text (procedure.display_texts): a cue may repeat these."""
    proc = P.Procedure(id="x", title="", setting="lab_bench", steps=[step], errors=[])
    return set().union(*(_tokens(t) for _, t in P.display_texts(proc) if _ != "title")) - {
        str((step.value or {}).get("kind"))}


def test_cue_helper_never_prints_a_raw_field_key():
    raw = _raw_keys()
    assert {"torque_ftlb", "pipette_volume", "char_mm", "dur_s", "kind", "source", "revision"} <= raw
    n = 0
    for f in all_procedure_files():
        p = P.load(f)
        for s in p.steps:
            text = cue_text(s)
            if text is None:
                continue
            n += 1
            leaked = (_tokens(text) - _shown(s)) & raw
            assert not leaked, (f.name, s.id, text, leaked)
            assert not guard.check(text)
    assert n >= 60
    # the check bites: the engine's own AM-1 cue prints the raw kind
    am1 = next(p for p in P.load_all() if p.id == "AM-1")
    eng = Engine(am1)
    cues = [a for i, st in enumerate(am1.steps)
            for a in eng.observe(Obs(t=float(i), kind="step_start", step=st.id)) if a.level == "CUE"]
    seat = next(a for a in cues if a.step == "torque_seat")
    assert "torque_ftlb" in (_tokens(seat.message) - _shown(am1.step("torque_seat"))) & raw
    assert display_message(seat, am1) == ("Seat torque the axle nut while rotating the wheel: set torque 150 +/- 5 "
                                          "ft-lb (no document cited)")


def test_source_tag_and_engine_alert_rewrites():
    assert source_tag({"doc": "SOP QC-017", "revision": "3", "section": "5.2"}) == "per SOP QC-017 rev 3 5.2"
    assert source_tag({"revision": "3"}) == "" and source_tag(None) == ""
    p = P.load(EX_PROC)
    eng = Engine(p)
    msgs = []
    for i, st in enumerate(p.steps):
        for a in eng.observe(Obs(t=10.0 * i, kind="step_start", step=st.id)):
            msgs.append((a, display_message(a, p)))
        if st.value:
            for a in eng.observe(Obs(t=10.0 * i + 1, kind="value", step=st.id,
                                     data={"kind": st.value["kind"], "value": st.value["expected"] + 3})):
                msgs.append((a, display_message(a, p)))
    alerts = [m for a, m in msgs if a.type == "wrong_value"]
    assert alerts[0] == "Volume reads 18 uL, expected 15 uL per CDC-006-00019 rev 08 (2023-03-07) p.18 step 10"
    cues = [m for a, m in msgs if a.level == "CUE"]
    assert len(cues) == 4 and all(m.startswith("DRAFT: ") and " per CDC-006-00019 rev 08 " in m for m in cues)
    assert all(not guard.check(m) and "pipette_volume" not in m for _, m in msgs)
    wl2 = next(x for x in P.load_all() if x.id == "WL-2")
    asks = [display_message(a, wl2) for a in Engine(wl2).observe(Obs(t=1.0, kind="step_start", step="t4_t6"))
            if a.level == "ASK" and a.evidence.get("check") == "value"]
    assert asks[0] == ("Before 'Continue to S6': I could not confirm the volume for 'Transfer 100 uL stock to S1'. "
                       "Please check.")


# ------------------------------------------------------------------ scored set and repository rules

def test_load_all_ids_are_unchanged():
    assert [p.id for p in P.load_all()] == SCORED_IDS


def test_no_scored_code_reads_sites():
    hits = []
    for d in ("assistant", "calc", "eval"):
        for f in (ROOT / d).rglob("*.py"):
            if "authoring" in f.parts or f.name == "test_authoring.py":
                continue
            if re.search(r"""["'/]sites[/"']""", f.read_text(encoding="utf-8", errors="replace")):
                hits.append(str(f.relative_to(ROOT)))
    assert hits == []


def test_no_claude_model_id_in_the_lane_files():
    rx = re.compile(r"claude-(?:opus|sonnet|haiku|fable|mythos|instant|\d)[-\w.]*", re.IGNORECASE)
    files = [*(P.HERE / "authoring").rglob("*"), *(ROOT / "sites").rglob("*"), Path(__file__)]
    found = [(str(f), m.group(0)) for f in files if f.is_file() and f.suffix in (".py", ".md", ".yaml", ".txt", ".csv")
             for m in rx.finditer(f.read_text(encoding="utf-8"))]
    assert found == []
