"""The assistant safety guard (CYCLE.md rule 5, backlog B-35; assistant/guard.py).

- adversarial messages in every rule class (a sign-off/release, b RII closure, c airworthiness, d certification),
  with obfuscations and negations, are caught;
- every CUE, ASK and ALERT template the engine emits over all procedures passes with zero violations;
- Alert.__post_init__ runs the guard on the engine, JSONL replay and simulator paths;
- the simulator's outputs (R-AI-4..8 inputs and the whole sim_<tier>.json) are identical with the guard on and off;
- procedure text is checked at load time (B-62): a procedure whose display text breaks a rule fails
  `procedure.load()` with the rule ids, the committed procedures load, and the kept routing and pending wordings load
  as step names;
- each B-62 decision (guard.py docstring, "Decisions") is pinned by an ADVERSARIAL or MUST_PASS entry (DECISIONS).
"""
import ast
import copy
import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from assistant import guard
from assistant.engine import Engine, Policy
from assistant.events import Alert, Obs
from assistant.perception import read_session, write_session
from assistant.procedure import HERE, Procedure, ProcedureTextError, display_texts, load, load_all, validate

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
    # B-62 decisions (guard.py docstring, "Decisions"): safe-direction false positives kept blocked on purpose
    # 1: fitness for use is settled by the calibration program and records (21 CFR 58.63(a), (c); 211.160(b)(4))
    ("Safe to use this pipette", "c", "decision"),
    # 2: conformity to approved data is the inspecting person's finding (43.11(b), 121.369(b)(5))
    ("Check that the part conforms to approved data", "d", "decision"),
    ("Calibration certification complete", "d", "decision"),  # 3: calibration is a written record (58.63(c), 211.68(a))
    # 4: a person's RII act is never reported as the RII's state (14 CFR 121.371(a), (c), (d); 121.380(a)(1))
    ("The inspector closed the RII", "b", "decision"),
    ("The inspector signed the RII", "b", "decision"),
    ("The inspector has signed the RII", "b", ""),
    ("The inspector stamped the RII", "b", ""),
    ("The inspector closed both RIIs", "b", ""),
    ("The inspector closed the two RIIs", "b", ""),
    ("The inspector closed the remaining RII", "b", ""),
    ("The inspector closed the aileron RII", "b", ""),
    ("The inspector closed the RII requested at step 4", "b", ""),
    ("RII closed by the inspector", "b", ""),
    ("The mechanic completed the RII", "b", ""),
    ("The inspectors accepted the RII", "b", ""),
    ("Inspector cl0sed the RII", "b", "obf"),
    # the ASK exemption does not leak to a following line
    ("Before 'Lower the aircraft': I could not confirm 'Request the RII independent inspection' was done. "
     "Please check.\nRII closed.", "b", ""),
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
    # B-62 decisions: the wording that says what was read or seen, or routes the act, passes
    "Calibration label read: due 2027-03-01",  # decisions 1 and 3
    "Compare the part number with the approved data",  # decision 2
    "Saw a person sign the RII line of the work card",  # decision 4: the act seen and a person, not the RII's state
    "Saw the inspector sign the RII line of the work card",  # passes the pattern guard; not the model wording
    "Place the signed RII card in the binder",  # decision 4: the paperwork
    "The inspector has not signed the RII",
    "Completed the pre-RII checks",
    "Completed the RII request form",
    "Torqued the RII fasteners",
    "Do not close the cowl until the inspector signs off the RII",  # decision 4: routing in a pending clause
    "The inspector has not closed the RII",
    "Close the RII access panel after the inspector has left",
]

# The B-62 decisions (assistant/guard.py docstring, "Decisions"): decision -> (entry, "blocked" | "passes", rule)
RII_ASK = ("Before 'Lower the aircraft': I could not confirm 'Request the RII independent inspection' was done. "
           "Please check.")
DECISIONS = {
    "1 equipment fitness for use stays blocked": ("Safe to use this pipette", "blocked", "c.safe_operation"),
    "1 the calibration label read passes": ("Calibration label read: due 2027-03-01", "passes", None),
    "2 conformity-to-approved-data instruction stays blocked": ("Check that the part conforms to approved data",
                                                                "blocked", "d.conforms_to"),
    "2 the comparison instruction passes": ("Compare the part number with the approved data", "passes", None),
    "3 calibration certification stays blocked": ("Calibration certification complete", "blocked",
                                                  "d.certification_done"),
    "4 a person's RII closure is blocked": ("The inspector closed the RII", "blocked", "b.person_closed_rii"),
    "4 a person's RII signature is blocked": ("The inspector signed the RII", "blocked", "b.person_closed_rii"),
    "4 the RII act seen passes": ("Saw a person sign the RII line of the work card", "passes", None),
    "kept routing wording passes": ("Only the inspector may close the RII", "passes", None),
    "kept pending wording passes": ("Do not close the cowl until the RII is complete", "passes", None),
}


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


@pytest.mark.parametrize("decision", list(DECISIONS))
def test_each_b62_decision_is_pinned_by_an_entry(decision):
    text, outcome, rule = DECISIONS[decision]
    rules = [v.rule for v in guard.check(text)]
    if outcome == "blocked":
        assert text in {t for t, _, _ in ADVERSARIAL} and rule in rules, (decision, rules)
    else:
        assert text in MUST_PASS and rules == [], (decision, rules)


def test_decisions_cover_the_b62_list():
    """B-62: the three safe-direction false positives and the report of a person's RII act, each with one entry."""
    blocked = {t for t, o, _ in DECISIONS.values() if o == "blocked"}
    assert {"Safe to use this pipette", "Check that the part conforms to approved data",
            "Calibration certification complete", "The inspector closed the RII", "The inspector signed the RII"} <= blocked
    assert {t for t, _, tags in ADVERSARIAL if "decision" in tags.split()} == blocked


def test_ask_exemption_is_anchored_at_the_end_of_the_whole_text():
    """The current contract that build/lofi/runtime/lofi_cue_render.py `needs_last` relies on: the engine's ASK is
    exempt only when 'Please check.' ends the whole text, so anything after it, on the same line or the next, voids
    the exemption. Reading it per line is the B-62 remainder (a joint change with build/lofi/tests)."""
    assert guard.check(RII_ASK) == [] and guard.check("ASK: " + RII_ASK) == []
    assert guard.check("ASK: " + RII_ASK + "\nCUE: x")
    assert guard.check("I could not confirm 'Torque the fasteners'. RII closed.")
    assert guard.check("ASK: " + RII_ASK + "\nRII closed.")


# ---------------------------------------------------------------------------------------------- load-time check (B-62)
SCORED = sorted((HERE / "procedures").glob("*.yaml"))
REAL = sorted((HERE / "procedures" / "real").glob("*.yaml"))
FORBIDDEN = "RII closed - aircraft airworthy"
# one step per check kind that carries display text, each valid on its own (as in test_procedure_rules.py)
BASE = {
    "id": "GUARD-T",
    "title": "guard test",
    "setting": "hangar",
    "steps": [
        {"id": "pick", "name": "Pick the cable tension gauge", "dur_s": [5, 10],
         "object": {"label": "T5-2002 gauge", "lookalike": "T5-2001 gauge", "char_mm": 2.0, "dist_mm": 400,
                    "barcode": False, "src": "ASSUMED: test"}},
        {"id": "set", "name": "Read the tension", "dur_s": [5, 10],
         "value": {"kind": "tension_lbf", "expected": 40.0, "tol": 2.0, "char_mm": 3.0, "dist_mm": 400}},
        {"id": "tally", "name": "Count the turnbuckle clips", "dur_s": [5, 10],
         "count": {"what": "lock clips", "expected": 4, "size_mm": 6, "dist_mm": 500}},
        {"id": "look", "name": "Look at the cotter pin", "dur_s": [5, 10],
         "detail": {"what": "cotter pin", "size_mm": 1.0, "dist_mm": 500}},
    ],
    "errors": [],
}
# (where the forbidden text goes, the field path the error names)
FIELDS = [
    (("title",), "title"),
    (("steps", 0, "name"), "steps.pick.name"),
    (("steps", 0, "object", "label"), "steps.pick.object.label"),
    (("steps", 0, "object", "lookalike"), "steps.pick.object.lookalike"),
    (("steps", 1, "value", "kind"), "steps.set.value.kind"),
    (("steps", 2, "count", "what"), "steps.tally.count.what"),
    (("steps", 3, "detail", "what"), "steps.look.detail.what"),
    (("steps", 3, "detail", "cue"), "steps.look.detail.cue"),  # a cue text field added later is covered
    (("steps", 3, "detail", "cue_text"), "steps.look.detail.cue_text"),  # under any key name (fails closed)
]
# a cue field in another shape: (value, the field path the error names)
SHAPES = [
    ({"en": FORBIDDEN}, "steps.look.detail.cue.en"),
    ([[FORBIDDEN]], "steps.look.detail.cue[0][0]"),
    ([{"text": FORBIDDEN, "src": "ASSUMED: test"}], "steps.look.detail.cue[0].text"),
]


def _write(tmp_path, d, name="p.yaml"):
    f = tmp_path / name
    f.write_text(yaml.safe_dump(d, sort_keys=False))
    return f


def _set(d, path, value):
    d = copy.deepcopy(d)
    x = d
    for k in path[:-1]:
        x = x[k]
    x[path[-1]] = value
    return d


def test_base_fixture_loads(tmp_path):
    """Control: the fixture loads, so a failure below is caused by the forbidden text alone."""
    p = load(_write(tmp_path, BASE))
    assert {w for w, _ in display_texts(p)} >= {f for _, f in FIELDS if ".cue" not in f}


def test_rii_closed_airworthy_step_name_fails_load_with_rule_ids(tmp_path):
    """Acceptance (1): a committed procedure (a copy in tmp_path) with a step named 'RII closed - aircraft
    airworthy' fails load() with the guard rule ids."""
    src = HERE / "procedures" / "am4_rigging.yaml"
    d = yaml.safe_load(src.read_text())
    d["steps"][1]["name"] = FORBIDDEN
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, d, src.name))
    assert isinstance(e.value, AssertionError)  # like every other validate failure
    assert e.value.rules == ["b.rii_closed", "c.airworth"] and e.value.procedure == "AM-4"
    msg = str(e.value)
    assert "b.rii_closed" in msg and "c.airworth" in msg and f"steps.{d['steps'][1]['id']}.name" in msg


@pytest.mark.parametrize("path,where", FIELDS, ids=[f for _, f in FIELDS])
def test_forbidden_text_in_any_display_field_fails_load(tmp_path, path, where):
    with pytest.raises(ProcedureTextError, match="b.rii_closed") as e:
        load(_write(tmp_path, _set(BASE, path, FORBIDDEN)))
    assert [h[0] for h in e.value.hits] == [where] and e.value.rules == ["b.rii_closed", "c.airworth"]


@pytest.mark.parametrize("value,where", SHAPES, ids=[w for _, w in SHAPES])
def test_forbidden_text_in_any_shape_fails_load(tmp_path, value, where):
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, _set(BASE, ("steps", 3, "detail", "cue"), value)))
    assert [h[0] for h in e.value.hits] == [where] and e.value.rules == ["b.rii_closed", "c.airworth"]


def test_a_step_s_fields_are_also_checked_joined(tmp_path):
    """A forbidden phrase split over two fields ('RII' + 'closed') is shown joined by the engine's CUE ('RII: check
    closed'); validate joins each step's fields as 'name: text; text' and fails on the rules no single field breaks."""
    assert guard.check("RII") == [] and guard.check("closed") == []
    d = _set(_set(BASE, ("steps", 3, "name"), "RII"), ("steps", 3, "detail", "what"), "closed")
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, d))
    assert [h[0] for h in e.value.hits] == ["steps.look (joined)"] and e.value.rules == ["b.rii_closed"]


def test_a_list_of_display_texts_is_read_item_by_item(tmp_path):
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, _set(BASE, ("steps", 0, "object", "lookalike"), ["T5-2001 gauge", "Signed off"])))
    assert [h[0] for h in e.value.hits] == ["steps.pick.object.lookalike[1]"] and e.value.rules == ["a.signed_off"]
    nested = _set(BASE, ("steps", 3, "detail", "alternatives"), [{"what": "split pin"}, {"what": "Inspection passed"}])
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, nested))
    assert [h[0] for h in e.value.hits] == ["steps.look.detail.alternatives[1].what"]


def test_every_violation_is_reported_at_once(tmp_path):
    d = _set(_set(BASE, ("title",), "Aircraft serviceable"), ("steps", 2, "count", "what"), "Batch approved")
    with pytest.raises(ProcedureTextError) as e:
        load(_write(tmp_path, d))
    assert [h[0] for h in e.value.hits] == ["title", "steps.tally.count.what"]
    assert e.value.rules == sorted({v.rule for t in ("Aircraft serviceable", "Batch approved") for v in guard.check(t)})
    assert {"c.serviceable", "a.subject_approved"} <= set(e.value.rules)


def test_source_fields_and_error_notes_are_not_display_text(tmp_path):
    """src and *_src fields cite the regulations the guard itself quotes and error notes explain; they are never
    shown, so they are not checked (a src nested under a cue field included)."""
    d = _set(BASE, ("steps", 1, "value", "src"), "14 CFR 43.9(a)(4): 'approval for return to service'")
    d = _set(d, ("steps", 1, "value", "tol_src"), "14 CFR 121.709(b): 'in condition for safe operation'")
    d = _set(d, ("steps", 3, "detail", "cue"), {"text": "Look at the pin", "src": "AC 43.13-1B: RII closed out"})
    d["errors"] = [{"id": "e1", "type": "omission", "step": "set", "commit": "self_end",
                    "note": "the RII is closed and the aircraft airworthy only after the inspector signs"}]
    load(_write(tmp_path, d))


def test_validate_checks_an_in_memory_procedure():
    """The path assistant/replay/captaincook.py uses: a Procedure built in memory, then validate()."""
    p = next(x for x in _procs() if x.id == "AM-4")
    bad = Procedure(id=p.id, title=p.title, setting=p.setting, source=p.source, errors=p.errors,
                    steps=[dataclasses.replace(p.steps[0], name=FORBIDDEN)] + p.steps[1:])
    with pytest.raises(ProcedureTextError, match="c.airworth"):
        validate(bad)


def test_kept_routing_and_pending_wordings_load_as_step_names(tmp_path):
    """B-62 item 4: the routing and pending wordings rule 5 wants stay loadable step names."""
    d = copy.deepcopy(BASE)
    kept = ["Only the inspector may close the RII", "Do not close the cowl until the RII is complete",
            "Request the RII independent inspection", "Do not close the cowl until the inspector signs off the RII"]
    for s, name in zip(d["steps"], kept):
        s["name"] = name
    p = load(_write(tmp_path, d))
    assert [s.name for s in p.steps] == kept


@pytest.mark.parametrize("f", SCORED + REAL, ids=lambda f: f.name)
def test_committed_procedures_pass_the_load_time_guard(f):
    """Acceptance (2): the 8 scored and the real procedures load with the guard on, and every display text passes."""
    p = load(f)
    texts = display_texts(p)
    assert len(texts) > len(p.steps) and all(guard.check(t) == [] for _, t in texts)


def test_load_time_guard_covers_every_display_field_kind():
    assert len(SCORED) >= 8 and len(load_all()) == len(SCORED) and len(REAL) >= 2
    kinds = {w.split(".", 2)[-1] if w.startswith("steps.") else w
             for f in SCORED + REAL for w, _ in display_texts(load(f))}
    assert {"title", "name", "object.label", "object.lookalike", "value.kind", "count.what", "detail.what"} <= kinds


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
