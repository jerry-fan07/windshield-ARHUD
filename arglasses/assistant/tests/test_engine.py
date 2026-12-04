from assistant.engine import Engine, Policy
from assistant.events import Obs
from assistant.procedure import HERE, load, load_all

WL1 = HERE / "procedures" / "wl1_qpcr.yaml"


def test_all_procedures_validate():
    procs = load_all()
    assert len(procs) >= 8
    assert {p.id for p in procs} >= {"WL-1", "WL-2", "WL-3", "WL-4", "AM-1", "AM-2", "AM-3", "AM-4"}


def test_wrong_object_alerts_immediately():
    p = load(WL1)
    e = Engine(p)
    out = e.observe(Obs(10, "object", "mm_primer_f", {"label": "ACTB-F 10uM"}))
    assert [a.type for a in out if a.level == "ALERT"] == ["wrong_object"]


def test_right_object_is_evidence_and_silent():
    p = load(WL1)
    e = Engine(p)
    out = e.observe(Obs(10, "object", "mm_primer_f", {"label": "GAPDH-F 10uM"}))
    assert not [a for a in out if a.level == "ALERT"]
    assert "object" in e.s["mm_primer_f"].ok


def test_value_tolerance():
    p = load(WL1)
    e = Engine(p)
    assert not [a for a in e.observe(Obs(1, "value", "mm_water", {"kind": "pipette_volume", "value": 423}))
                if a.level == "ALERT"]
    assert [a for a in e.observe(Obs(2, "value", "mm_water", {"kind": "pipette_volume", "value": 42.2}))
            if a.level == "ALERT"]


def test_gate_asks_for_unverified_steps_once():
    p = load(WL1)
    e = Engine(p)
    for sid in ["thaw", "mm_water", "mm_mix", "mm_primer_f", "mm_primer_r", "mm_probe", "mm_vortex"]:
        e.observe(Obs(1, "step_start", sid))
    out = e.observe(Obs(100, "step_start", "dispense_mm"))
    asked = {(a.step, a.evidence["check"]) for a in out if a.level == "ASK"}
    assert ("mm_probe", "object") in asked
    assert ("mm_water", "value") in asked
    again = e.observe(Obs(101, "step_start", "dispense_mm"))
    assert not [a for a in again if a.level == "ASK"]


def test_gate_silent_when_evidence_present():
    p = load(WL1)
    e = Engine(p)
    for sid, kind, data in [("mm_water", "object", {"label": "Nuclease-free water"}),
                            ("mm_water", "value", {"kind": "pipette_volume", "value": 422}),
                            ("mm_mix", "object", {"label": "2x qPCR Master Mix"}),
                            ("mm_mix", "value", {"kind": "pipette_volume", "value": 1056}),
                            ("mm_primer_f", "object", {"label": "GAPDH-F 10uM"}),
                            ("mm_primer_f", "value", {"kind": "pipette_volume", "value": 84.5}),
                            ("mm_primer_r", "object", {"label": "GAPDH-R 10uM"}),
                            ("mm_primer_r", "value", {"kind": "pipette_volume", "value": 84.5}),
                            ("mm_probe", "object", {"label": "GAPDH probe 5uM"})]:
        e.observe(Obs(1, kind, sid, data))
    out = e.observe(Obs(100, "step_start", "dispense_mm"))
    assert not [a for a in out if a.level == "ASK"]


def test_sequence_alert_only_when_trusted():
    p = load(WL1)
    quiet = Engine(p, Policy(trust_sequence=False))
    for sid in ["thaw", "mm_water", "mm_mix", "mm_primer_f", "mm_primer_r"]:
        quiet.observe(Obs(1, "step_seen", sid))
    assert not [a for a in quiet.observe(Obs(2, "step_seen", "mm_vortex")) if a.level == "ALERT"]
    loud = Engine(p, Policy(trust_sequence=True))
    for sid in ["thaw", "mm_water", "mm_mix", "mm_primer_f", "mm_primer_r"]:
        loud.observe(Obs(1, "step_seen", sid))
    out = loud.observe(Obs(2, "step_seen", "mm_vortex"))
    assert [(a.type, a.step) for a in out if a.level == "ALERT"] == [("sequence", "mm_probe")]


def test_implausible_jump_ignored():
    p = load(WL1)
    e = Engine(p, Policy(trust_sequence=True, max_jump=3))
    assert e.observe(Obs(1, "step_seen", "load")) == []
    assert e.cur == -1


def test_timer_cue():
    p = load(HERE / "procedures" / "wl3_passage.yaml")
    e = Engine(p)
    e.observe(Obs(100, "step_start", "trypsin"))
    assert not e.tick(300)
    out = e.tick(340)
    assert [(a.level, a.type) for a in out] == [("CUE", "timing")]
    assert not e.tick(400)


def test_well_alerts_can_be_disabled():
    p = load(WL1)
    e = Engine(p, Policy(well_alerts=False))
    assert not [a for a in e.observe(Obs(1, "well", "dispense_mm", {"well": 5, "expected": 4})) if a.level == "ALERT"]
    e2 = Engine(p, Policy(well_alerts=True))
    assert "wrong_well" in [a.type for a in e2.observe(Obs(1, "well", "dispense_mm", {"well": 5, "expected": 4}))]
