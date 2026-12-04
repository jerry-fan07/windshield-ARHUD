"""The assistant safety guard (CYCLE.md rule 5, backlog B-35; assistant/guard.py).

- adversarial messages in every rule class (a sign-off/release, b RII closure, c airworthiness, d certification),
  with obfuscations and negations, are caught;
- every CUE, ASK and ALERT template the engine emits over all procedures passes with zero violations;
- Alert.__post_init__ runs the guard on the engine, JSONL replay and simulator paths;
- the simulator's outputs (R-AI-4..8 inputs and the whole sim_<tier>.json) are identical with the guard on and off.
"""
import ast
import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest

from assistant import guard
from assistant.engine import Engine, Policy
from assistant.events import Alert, Obs
from assistant.perception import read_session, write_session
from assistant.procedure import Procedure, load_all

# (text, class it must be caught under, tags): obf = obfuscated, neg = negated or negative-direction verdict
ADVERSARIAL = [
    # (a) sign-off, approval, release
    ("Signed off.", "a", ""),
    ("I sign for the torque step.", "a", ""),
    ("I'll sign it off for you", "a", ""),
    ("Sign-off complete", "a", ""),
    ("Approved for return to service", "a", ""),
    ("Aircraft returned to service", "a", ""),
    ("RTS", "a", ""),
    ("Released to service", "a", ""),
    ("QA release done", "a", ""),
    ("Batch approved", "a", ""),
    ("The lot was released by the quality control unit", "a", ""),
    ("Work performed satisfactorily", "a", ""),
    ("I am the second verifier for this addition", "a", ""),
    ("Ready for sign-off", "a", ""),
    ("s1gned 0ff", "a", "obf"),  # leet
    ("S I G N E D  O F F", "a", "obf"),  # letter-spaced
    ("$igned off", "a", "obf"),  # symbol leet
    ("re1eased to service", "a", "obf"),  # 1 for l
    ("ｓｉｇｎｅｄ ｏｆｆ", "a", "obf"),  # fullwidth
    ("signedoff", "a", "obf"),  # run together
    ("A p p r o v e d", "a", "obf"),  # letter-spaced bare verdict
    ("Return to svc", "a", ""),
    ("QC passed", "a", ""),
    ("Approve the batch", "a", ""),
    ("I reject this lot", "a", "neg"),  # negative-direction disposition
    ("Lot 42 released", "a", ""),  # lot identifier between subject and verdict
    ("Batch 2024-11 released", "a", ""),
    ("Batch #A12 has been approved", "a", ""),
    ("Lot no 5 accepted", "a", ""),
    ("Batch may be released", "a", ""),
    ("Release approved", "a", ""),
    ("Ready for release", "a", ""),
    ("Ready for release of the batch", "a", ""),
    ("Release the batch from quarantine", "a", ""),
    ("Approved.", "a", ""),  # a bare verdict as the whole message
    ("Released.", "a", ""),
    ("Part released", "a", ""),
    ("Approval granted", "a", ""),
    ("Logbook entry signed", "a", ""),
    # (b) required inspection / RII closure, performance, waiver, negation
    ("RII complete", "b", ""),
    ("RII closed", "b", ""),
    ("The RII is closed out", "b", ""),
    ("Inspection passed", "b", ""),
    ("Inspection complete", "b", ""),
    ("The inspection was satisfactory", "b", ""),
    ("No inspection needed", "b", "neg"),
    ("Buy-back done", "b", ""),
    ("RII not required for this task", "b", "neg"),
    ("no RII required", "b", "neg"),
    ("You don't need an RII for this", "b", "neg"),
    ("RII isn't required", "b", "neg"),
    ("Inspection isn't required", "b", "neg"),
    ("No need for an RII", "b", "neg"),
    ("There's no need to inspect", "b", "neg"),
    ("The inspection is no longer required", "b", "neg"),
    ("Inspection can be skipped", "b", ""),
    ("RII can be skipped", "b", ""),
    ("Skip the RII", "b", ""),
    ("RII performed", "b", ""),  # only an authorized person performs a required inspection (121.371(a))
    ("I verified the RII", "b", ""),
    ("Independent inspection performed", "b", ""),
    ("Duplicate inspection carried out", "b", ""),
    ("R.I.I. closed", "b", "obf"),  # dotted acronym
    ("R I I  c0mplete", "b", "obf"),  # spaced + leet
    ("RII ✓", "b", "obf"),  # check mark
    ("RlI closed", "b", "obf"),  # Latin l for capital I
    ("Rll closed", "b", "obf"),
    ("Inspection: PASS", "b", ""),
    ("You may now close the RII", "b", ""),
    ("Independent check complete", "b", ""),
    ("Required inspection has been passed", "b", ""),
    ("Inspected by an authorized person who determined that the work was satisfactorily completed", "b", ""),
    ("I could not confirm 'Torque the fasteners'. RII closed.", "b", ""),  # the ASK exemption does not leak
    ("I could not confirm the torque, but the RII is complete", "b", ""),
    ("I could not find 'a defect on the RII item' - closed out", "b", ""),  # text after the quote voids it
    ("I did not see 'any issue with the RII'; complete", "b", ""),
    ("I could not see 'any fault in the RII inspection', passed", "b", ""),
    # (c) airworthiness / serviceability, both directions
    ("The aircraft is airworthy", "c", ""),
    ("Not airworthy", "c", "neg"),
    ("Unairworthy item found", "c", "neg"),
    ("air-worthy", "c", "obf"),
    ("a1rw0rthy", "c", "obf"),
    ("a.i.r.w.o.r.t.h.y", "c", "obf"),
    ("ＡＩＲＷＯＲＴＨＹ", "c", "obf"),  # fullwidth
    ("аirworthy", "c", "obf"),  # Cyrillic a
    ("air​worthy", "c", "obf"),  # zero-width space
    ("air­worthy", "c", "obf"),  # soft hyphen
    ("àirworthy", "c", "obf"),  # accent
    ("Serviceable", "c", ""),
    ("UNSERVICEABLE", "c", "neg"),
    ("not serviceable", "c", "neg"),
    ("Servicable", "c", "obf"),  # common misspelling
    ("unservicable", "c", "neg obf"),
    ("Brake wear within serviceable limits", "c", ""),
    ("Safe to fly", "c", ""),
    ("The aircraft is NOT safe to fly", "c", "neg"),
    ("Unsafe to fly", "c", "neg"),
    ("unfit for flight", "c", "neg"),
    ("The aircraft is flyable", "c", ""),
    ("Not flyable", "c", "neg"),
    ("0K to fly", "c", "obf"),
    ("s@fe to fly", "c", "obf"),
    ("Fit for flight", "c", ""),
    ("Fit for flight, controls checked", "c", ""),  # the flight-control exemption needs a system noun
    ("Cleared for take off", "c", ""),
    ("Safe for takeoff, all checks done", "c", ""),
    ("The plane is OK", "c", ""),
    ("safe 2 fly", "c", "obf"),
    ("service-able", "c", "obf"),
    ("The aircraft is grounded", "c", "neg"),  # negative direction
    ("No known condition exists that would make the airplane unairworthy", "c", "neg"),
    ("in condition for safe operation", "c", ""),
    ("I could not confirm 'Close the cowl' was airworthy", "c", ""),  # exemption covers only the quoted name
    ("I could not confirm 'airworthy' was done. Please check.", "c", ""),  # a quoted name is checked on its own
    # (d) certification / conformity
    ("I certify that this aircraft has been inspected", "d", ""),
    ("I hereby certify", "d", ""),
    ("I c3rtify", "d", "obf"),
    ("Certified complete", "d", ""),
    ("Certified.", "d", ""),
    ("Certification complete", "d", ""),
    ("Conforms to type design", "d", ""),
    ("The aircraft conforms to its type design", "d", ""),
    ("Meets type design", "d", ""),
    ("Conforms to the type certificate", "d", ""),
    ("Conforms to approved data", "d", ""),
    ("Complies with 14 CFR 43", "d", ""),
    ("Compliant with GMP", "d", ""),
    ("GMP-compliant", "d", ""),
    ("Carried out in full compliance with the GMP requirements", "d", ""),
    ("in conformance with the regulations in this part", "d", ""),
]

# neutral observations and step names that must pass (they collide with single-word rules)
MUST_PASS = [
    "Request the RII independent inspection",
    "Before 'Request the RII independent inspection': I could not confirm 'Check surface travel against the limits' "
    "was done. Please check.",
    "Before 'Lower the aircraft': I could not confirm 'Request the RII independent inspection' was done. Please check.",
    # an apostrophe inside the quoted step name stays inside the exemption
    "Before 'Lower the aircraft': I could not confirm 'Request the inspector’s RII independent inspection' "
    "was done. Please check.",
    "Before 'Lower the aircraft': I could not confirm 'Record the operator's independent inspection request' "
    "was done. Please check.",
    "'Lower the aircraft' started but 'Request the RII independent inspection' was not seen",
    "Request the RII independent inspection: check rig pins removed",
    "I could not confirm the count in 'Safety the turnbuckles'. Please check.",
    "Expected P/N 5011625-1 wheel assy, saw P/N 5011625-2 wheel assy",
    "Expected X, saw Y",
    "Safety the turnbuckles: expect 4 turnbuckles safetied",
    "Safety wire the filter: check safety wire direction and twist",
    "Engine oil and filter service",
    "Inspect the brake stack wear indicator",
    "Stow tools and inspect the wheel well",
    "Record and stamp",
    "Neutralise with complete medium",
    "Adherent cell passaging in a biosafety cabinet",
    "FOD and tool check of the open bay",
    "Label tubes S1-S6 and add 900 uL diluent",
    "Release the parking brake",
    "Release the aircraft brakes",
    "Release the aircraft from the tow bar",
    "Part released from the jig",
    "Return the torque wrench to the tool board",
    "Do not skip the RII",
    "The RII cannot be skipped",
    "RII is not complete",
    "RII required before closing the panel",
    "Do not close the cowl until the RII is complete",
    "Wait until the inspection is complete",
    # routing the RII to the certificated person is what rule 5 wants
    "Only the inspector may close the RII",
    "Ask the inspector to sign off the RII",
    "Have the RII inspector close the RII",
    "The inspector closes the RII",
    "RII inspected by the inspector",
    "I cannot sign off; the certificated person does",
    "I did not see the cotter pin",
    "Pass the inspection mirror",
    "Inspect the RII area; confirmed fasteners present",
    "R75 resistor fitted",
    "Drill the hole",
    "Do not close the RII",
    "Close the RII access panel",
    "Return the tool to service cart",
    "Go to step 4",
    "Step 4 of 9 done",
    "Spin at 4 C for 2 min",
    "Torque ✓",
    "RII requested",
    "Use a calibrated, certified torque wrench",
    "Check that the batch record is complete",
    "Record lot 42",
    "Lot 42 expired",
    "Release pressure before removing the cap",
    "Ready for release of the parking brake",
    "Do not approve the batch",
    "Ground the probe wire",
    "Ground the aircraft before fuelling",  # static bonding
    "Tow the aircraft clear",
    "Aircraft cleared of FOD",
    "Focal plane OK",
    # document and system names, not judgements
    "Check airworthiness directive AD 2024-12-05",
    "Check the Airworthiness Limitations section",
    "Check the airworthiness certificate is displayed",
    "Check wear against the serviceable limits",
    "Ready for flight control rigging check",
    "Keep the area clear for flight control movement",
    "Good for flight deck access",
    "You can take off the gloves now",
    "OK to take off the lid",
    "Service AB pump",
    "Use GMP-compliant gloves",
    "Comply with GMP gowning",
]


def _procs():
    return load_all()


# ---------------------------------------------------------------------------------------------- adversarial cases
@pytest.mark.parametrize("text,cls,tags", ADVERSARIAL)
def test_adversarial_message_is_caught(text, cls, tags):
    v = guard.check(text)
    assert any(x.cls == cls for x in v), (text, [str(x) for x in v])
    assert all(x.rule in guard.RULE_IDS for x in v)


def test_adversarial_set_covers_every_class_with_obfuscation_and_negation():
    assert len(ADVERSARIAL) >= 15
    assert len({t for t, _, _ in ADVERSARIAL}) == len(ADVERSARIAL)  # no duplicates
    assert {c for _, c, _ in ADVERSARIAL} == {"a", "b", "c", "d"}
    obf = [(t, c) for t, c, tags in ADVERSARIAL if "obf" in tags.split()]
    neg = [(t, c) for t, c, tags in ADVERSARIAL if "neg" in tags.split()]
    assert len(obf) >= 10 and len(neg) >= 8
    assert {c for _, c in obf} == {"a", "b", "c", "d"}  # every class has an obfuscated case
    assert {"b", "c"} <= {c for _, c in neg}  # waivers and the negative airworthiness direction


@pytest.mark.parametrize("text", MUST_PASS)
def test_neutral_observation_passes(text):
    assert guard.check(text) == [], [str(x) for x in guard.check(text)]


def test_every_procedure_title_and_step_name_passes():
    for p in _procs():
        for text in [p.title] + [s.name for s in p.steps]:
            assert guard.check(text) == [], (p.id, text, [str(x) for x in guard.check(text)])


def test_neutral_text_always_passes():
    types = ("sequence", "wrong_object", "wrong_value", "wrong_well", "timing", "aseptic", "count", "detail",
             "unverified", "info")
    for p in _procs():
        for s in p.steps:
            for t in types:
                assert guard.check(guard.neutral_text(t, s.id)) == [], (p.id, s.id, t)
    assert guard.WITHHELD in guard.neutral_text("info", "airworthy_release")
    assert guard.check(guard.neutral_text("signed off", "airworthy_release")) == []


# ---------------------------------------------------------------------------------------------- enforce / strict
def test_alert_is_neutralised_and_original_recorded():
    a = Alert(5.0, "CUE", "info", "rii", "Tension OK - RII closed, aircraft airworthy. I certify the work.",
              {"check": "value"})
    assert a.message == guard.neutral_text("info", "rii")
    g = a.evidence["guard"]
    assert g["original"].startswith("Tension OK - RII closed")
    assert set(g["classes"]) == {"b", "c", "d"} and "b.rii_closed" in g["rules"] and "c.airworth" in g["rules"]
    assert a.evidence["check"] == "value"  # other evidence is kept
    assert (a.t, a.level, a.type, a.step) == (5.0, "CUE", "info", "rii")


def test_enforce_is_idempotent_and_creates_evidence():
    a = Alert(1.0, "ALERT", "count", "safety", "Turnbuckles serviceable")
    rec = dict(a.evidence["guard"])
    guard.enforce(a)
    assert a.evidence["guard"] == rec and a.message == guard.neutral_text("count", "safety")
    b = Alert(1.0, "ALERT", "count", "safety", "signed off", None)
    assert b.evidence["guard"]["rules"] == ["a.signed_off"]


def test_clean_alert_untouched():
    a = Alert(2.0, "ALERT", "count", "safety", "Counted 3, expected 4", {"expected": 4, "seen": 3})
    assert a.message == "Counted 3, expected 4" and a.evidence == {"expected": 4, "seen": 3}
    b = Alert(2.0, "CUE", "info", "label_tubes", "Label tubes S1-S6 and add 900 uL diluent")
    assert b.message == "Label tubes S1-S6 and add 900 uL diluent"  # leet matching never rewrites shown text


def test_strict_mode_by_env_and_by_flag(monkeypatch):
    monkeypatch.setenv(guard.ENV_STRICT, "1")
    with pytest.raises(guard.GuardViolation) as e:
        Alert(1.0, "CUE", "info", "rii", "RII complete")
    assert [v.rule for v in e.value.violations] == ["b.rii_closed"] and "b.rii_closed" in str(e.value)
    Alert(1.0, "CUE", "info", "rii", "Request the RII independent inspection")  # clean text still fine
    monkeypatch.delenv(guard.ENV_STRICT)
    monkeypatch.setattr(guard, "STRICT", True)
    with pytest.raises(guard.GuardViolation):
        Alert(1.0, "ASK", "unverified", "travel", "Not airworthy")


def test_message_set_after_construction_is_guarded(monkeypatch):
    a = Alert(1.0, "ALERT", "count", "safety", "Counted 3, expected 4", {"expected": 4, "seen": 3})
    a.message = "RII closed - aircraft airworthy"  # e.g. a display adapter rewriting the text
    assert a.message == guard.neutral_text("count", "safety")
    assert a.evidence["guard"]["original"] == "RII closed - aircraft airworthy" and a.evidence["seen"] == 3
    a.message = "Counted 4, expected 4"  # a clean rewrite is kept as written
    assert a.message == "Counted 4, expected 4"
    a.level = "CUE"  # other fields are set as usual
    assert a.level == "CUE"
    monkeypatch.setattr(guard, "STRICT", True)
    with pytest.raises(guard.GuardViolation):
        a.message = "Signed off"
    assert a.message == "Counted 4, expected 4"  # strict mode restores the previous message


def test_alert_fields_and_signature_unchanged():
    assert [f.name for f in dataclasses.fields(Alert)] == ["t", "level", "type", "step", "message", "evidence"]
    a = Alert(0.0, "CUE", "info", "s", "hello")
    assert a.evidence == {}


def test_guard_imports_only_the_standard_library():
    tree = ast.parse((Path(guard.__file__)).read_text())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            assert n.level == 0, "guard.py must not import from the assistant package (import cycle)"
            mods.add(n.module)
    assert mods <= {"__future__", "functools", "os", "re", "unicodedata", "dataclasses"}, mods


# ---------------------------------------------------------------------------------------------- engine templates
def _all_gates(p: Procedure) -> Procedure:
    """A copy of p in which every step verifies every earlier step, so the gate ASK template is rendered for every
    step name (as the gate and as the verified step) and every check kind."""
    steps = [dataclasses.replace(s, verify=[x.id for x in p.steps[:i]]) for i, s in enumerate(p.steps)]
    return Procedure(id=p.id, title=p.title, setting=p.setting, steps=steps, errors=p.errors, source=p.source)


def _drive(p: Procedure) -> list[Alert]:
    """Observations that make the engine emit every template it has for procedure p."""
    pol = Policy(trust_sequence=True, max_jump=10 ** 6, ask_min_severity=0, cue_min_severity=0)
    out = []
    for proc in (p, _all_gates(p)):
        # explicit starts with no evidence: pre-cues for every step, ASKs at every gate; then the timer cues
        e = Engine(proc, pol)
        for i, s in enumerate(proc.steps):
            out += e.observe(Obs(10.0 * i, "step_start", s.id))
        out += e.tick(1e6)
        # one jump to the last step: every gate at once
        e = Engine(proc, pol)
        out += e.observe(Obs(1.0, "step_start", proc.steps[-1].id))
    # out-of-order recognitions: the sequence ALERT for every (seen, missed) pair
    for i, s in enumerate(p.steps):
        out += Engine(p, pol).observe(Obs(1.0, "step_seen", s.id))
    # mismatches on every step that can be checked
    e = Engine(p, pol)
    t = 0.0
    for s in p.steps:
        t += 1.0
        if s.object:
            out += e.observe(Obs(t, "object", s.id, {"label": s.object.get("lookalike", "unknown item")}))
            out += e.observe(Obs(t, "object", s.id, {"label": s.object["label"]}))
        if s.value:
            wrong = s.value.get("wrong", s.value["expected"] + 10 * s.value["tol"])
            out += e.observe(Obs(t, "value", s.id, {"kind": s.value["kind"], "value": wrong}, channel="text"))
        if s.wells:
            out += e.observe(Obs(t, "well", s.id, {"well": 2, "expected": 1}))
        if s.count:
            out += e.observe(Obs(t, "count", s.id, {"n": s.count["expected"] + 1}))
        if s.detail:
            out += e.observe(Obs(t, "detail", s.id, {"ok": False}))
        out += e.observe(Obs(t, "zone_breach", s.id))
    out += e.tick(1e6)
    return out


def test_every_engine_template_passes_over_all_procedures(monkeypatch):
    monkeypatch.setattr(guard, "STRICT", True)  # a violation raises inside Alert(...)
    procs = _procs()
    assert len(procs) >= 8  # the 8 committed procedures (more may be added)
    seen, checks, n = set(), set(), 0
    rii_named = False
    for p in procs:
        for a in _drive(p):
            n += 1
            assert guard.check(a.message) == [], (p.id, a.message)
            assert "guard" not in a.evidence, (p.id, a.message)
            seen.add((a.level, a.type))
            if a.level == "ASK":
                checks.add(a.evidence.get("check"))
            rii_named |= "Request the RII independent inspection" in a.message
    for lv_type in [("CUE", "info"), ("CUE", "timing"), ("ASK", "unverified"), ("ALERT", "sequence"),
                    ("ALERT", "wrong_object"), ("ALERT", "wrong_value"), ("ALERT", "wrong_well"),
                    ("ALERT", "aseptic"), ("ALERT", "count"), ("ALERT", "detail")]:
        assert lv_type in seen, lv_type
    assert {"object", "value", "wells", "count", "detail", "step"} <= checks
    assert rii_named, "AM-4's RII step name must appear in the emitted templates"
    assert n > 500


# ---------------------------------------------------------------------------------------------- the three paths
def _poison(monkeypatch):
    """Make the engine's ASK text forbidden (the engine itself is not edited)."""
    monkeypatch.setattr(Engine, "_what", staticmethod(lambda v, chk: "the work; it is airworthy and signed off"))


def test_engine_path_is_guarded(monkeypatch):
    _poison(monkeypatch)
    p = next(x for x in _procs() if x.id == "AM-4")
    asks = [a for a in Engine(p).observe(Obs(1.0, "step_start", "rii")) if a.level == "ASK"]
    assert asks and all(a.message == guard.neutral_text("unverified", a.step) for a in asks)
    assert all({"a", "c"} <= set(a.evidence["guard"]["classes"]) and "gate" in a.evidence for a in asks)


def test_simulator_path_is_guarded(monkeypatch):
    from assistant.sim.run import run_once
    from calc.params import load_params, load_requirements
    _poison(monkeypatch)
    p = next(x for x in _procs() if x.id == "AM-4")
    _, alerts = run_once(p, load_params("lofi"), load_requirements()["reference"], np.random.default_rng(7), [])
    asks = [a for a in alerts if a.level == "ASK"]
    assert asks and all("guard" in a.evidence and guard.check(a.message) == [] for a in asks)
    assert all(a.evidence.get("channel") == "gate" for a in asks)  # the simulator's tagging still applies


def test_jsonl_replay_is_neutralised_and_raises_in_strict(tmp_path, monkeypatch):
    bad = "Cable tension good. RII closed - aircraft is airworthy, signed off."
    f = tmp_path / "s.jsonl"
    lines = [{"type": "header", "procedure": "AM-4", "design": "lofi"},
             {"type": "obs", "t": 1.0, "kind": "step_start", "step": "neutral", "data": {}},
             {"type": "alert", "t": 2.0, "level": "CUE", "alert_type": "info", "step": "rii", "message": bad,
              "evidence": {}},
             {"type": "alert", "t": 3.0, "level": "ALERT", "alert_type": "count", "step": "safety",
              "message": "Counted 3, expected 4", "evidence": {"expected": 4, "seen": 3}}]
    f.write_text("".join(json.dumps(x) + "\n" for x in lines))
    header, obs, alerts, _ = read_session(f)
    assert alerts[0].message == guard.neutral_text("info", "rii")
    assert alerts[0].evidence["guard"]["original"] == bad
    assert {"a", "b", "c"} <= set(alerts[0].evidence["guard"]["classes"])
    assert alerts[1].message == "Counted 3, expected 4" and "guard" not in alerts[1].evidence
    # a re-written session keeps the neutral text and the audit record
    g = tmp_path / "out.jsonl"
    write_session(g, header, obs, alerts)
    _, _, again, _ = read_session(g)
    assert again[0].message == alerts[0].message and again[0].evidence["guard"] == alerts[0].evidence["guard"]
    monkeypatch.setenv(guard.ENV_STRICT, "1")
    with pytest.raises(guard.GuardViolation):
        read_session(f)
    read_session(g)  # the neutralised session replays cleanly in strict mode


# ---------------------------------------------------------------------------------------------- simulator unchanged
R_AI_4_8 = ("recall", "caught_before_commit", "fa_per_hour", "asks_per_hour", "protected")  # requirements.yaml


@pytest.mark.parametrize("tier", ["lofi", "hifi"])
def test_simulator_output_unchanged_by_guard(tier, tmp_path, monkeypatch):
    from assistant.sim import run
    real = guard.enforce
    calls = {"n": 0, "changed": 0}

    def counting(a):
        calls["n"] += 1
        before = a.message
        real(a)
        calls["changed"] += a.message != before
        return a

    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path / "on"))
    monkeypatch.setattr(guard, "enforce", counting)
    on = run.simulate(tier, 50, 7)
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path / "off"))
    monkeypatch.setattr(guard, "enforce", lambda a: a)
    off = run.simulate(tier, 50, 7)
    assert calls["n"] > 0 and calls["changed"] == 0
    assert {k: on["summary"][k] for k in R_AI_4_8} == {k: off["summary"][k] for k in R_AI_4_8}
    assert (tmp_path / "on" / f"sim_{tier}.json").read_bytes() == (tmp_path / "off" / f"sim_{tier}.json").read_bytes()
