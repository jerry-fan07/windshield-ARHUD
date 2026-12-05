"""Live step attribution II (cycle 4 item live-attribution-ii, backlog B-83): resync after a label-driven move, the
display history and settle rule for value reads, the attributor's own plate-map counter and the detail question.
Module: assistant/live/attribute.py (docstring sections Resync, Value and count reads, Well reads, Detail reads).
The cycle-3 suite (assistant/tests/test_live_attribution.py) stays as it is and must pass unchanged.
"""
from __future__ import annotations

import copy
import dataclasses
import inspect
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from assistant.engine import Engine
from assistant.live import AttributedSource, Attributor, Read
from assistant.live import attribute as A
from assistant.procedure import load_all
from assistant.sim import live_run as L
from assistant.sim.perception import Perception
from calc.params import ROOT, load_params, load_requirements

TIERS = [t for t in ("lofi", "hifi") if (ROOT / "designs" / t / "params.yaml").exists()]
DATA = Path(__file__).resolve().parents[2] / "data" / "live-attribution-ii.yaml"
K = 2  # both designs' ai.policy.k_confirm (test_live_attribution.py checks it)


def proc(pid):
    return next(p for p in load_all() if p.id == pid)


def feed(att, eng, reads):
    out = []
    for r in reads:
        for o in att.feed(r):
            out += eng.observe(o)
    return out


def alerts(out):
    return [(a.type, a.step) for a in out if a.level == "ALERT"]


def nav(n_next, t0=0.0):
    return [Read(t0, "start")] + [Read(t0 + 1 + i, "next", channel="voice") for i in range(n_next)]


def nxt(t):
    return [Read(t, "next", channel="voice")]


def labels(text, t0, n=K):
    return [Read(t0 + 0.1 * i, "label", {"text": text}, "text") for i in range(n)]


def values(v, t0, n=K, channel="text", kind="torque_ftlb"):
    return [Read(t0 + 0.1 * i, "value", {"kind": kind, "value": v}, channel) for i in range(n)]


def wells(w, t0, n=K, expected=None):
    pl = {"well": w} if expected is None else {"well": w, "expected": expected}
    return [Read(t0 + 0.1 * i, "well", dict(pl), "well") for i in range(n)]


# ------------------------------------------------------------------------------------------------------- API
def test_public_names_and_constructor_are_backward_compatible():
    """The cycle-3 public names stay; the positional signature is unchanged and the new arguments are keyword-only
    with defaults read when the attributor is built."""
    import assistant.live as live
    for name in ("Read", "Attributor", "AttributedSource", "DEFAULT_DUE", "DEFAULT_HOLD", "HOLDS", "MATCHERS"):
        assert hasattr(live, name)
    sig = inspect.signature(Attributor.__init__)
    pos = [n for n, p in sig.parameters.items() if p.kind == p.POSITIONAL_OR_KEYWORD]
    assert pos == ["self", "proc", "matcher", "k_confirm", "max_jump", "event_channels", "hold", "due"]
    for n in ("resync", "settle_s"):
        assert sig.parameters[n].kind == inspect.Parameter.KEYWORD_ONLY and sig.parameters[n].default is None
    p = proc("WL-1")
    att = Attributor(p, "exact", K, 3, A.EVENT_CHANNELS, "skip", "tool")
    assert (att.resync, att.settle_s, att.hold, att.due) == (A.DEFAULT_RESYNC, A.DEFAULT_SETTLE_S, "skip", "tool")
    for bad in (dict(resync="sometimes"), dict(settle_s=-1)):
        with pytest.raises(ValueError):
            Attributor(p, **bad)
    assert A.DEFAULT_RESYNC == "late" and A.RESYNCS == ("never", "next", "late")


def test_data_record_matches_the_code():
    recs = {r["id"]: r for r in yaml.safe_load(DATA.read_text())}
    s = recs["live-attributor-ii-policy"]["specs"]
    assert s["settle_s"]["v"] == A.DEFAULT_SETTLE_S and s["settle_s"]["src"].startswith("ASSUMED")
    assert s["resync_default"]["v"] == A.DEFAULT_RESYNC
    assert s["provisional_checks"]["v"] == list(A.PROVISIONAL_CHECKS)


# ---------------------------------------------------------------------------------------------- (a) resync
# WL-1 at mm_water (object and value still due): a background read of the mix tube, which sits on the bench, moves
# the position to mm_mix (R3). The person then says 'next' for mm_water -> mm_mix and picks up the WRONG mix.
MIX, MIX_LOOK = "2x qPCR Master Mix", "2x PCR Master Mix"


def resync_run(resync, after):
    p = proc("WL-1")
    att, eng = Attributor(p, k_confirm=K, resync=resync), Engine(p)
    out = feed(att, eng, nav(1) + labels(MIX, 10))
    assert att.pos == p.index("mm_mix") and att.provisional() == (resync != "never")
    out += feed(att, eng, nxt(20) + after)
    return p, att, out


def test_resync_never_overshoots_and_loses_the_wrong_object():
    """The cycle-3 rule (pinned as the failure resync fixes): the 'next' moves past mm_mix, the wrong mix read falls
    behind the position as a completed step's item and is dropped: no ALERT."""
    p, att, out = resync_run("never", labels(MIX_LOOK, 30))
    assert att.pos == p.index("mm_primer_f") and alerts(out) == []


def test_resync_next_confirms_the_label_move():
    """'next': the 'next' keeps p at mm_mix and opens a fresh vote window, so the wrong mix raises the ALERT."""
    p, att, out = resync_run("next", labels(MIX_LOOK, 30))
    assert att.stats["next:resync"] == 1 and att.pos == p.index("mm_mix")
    assert alerts(out) == [("wrong_object", "mm_mix")]


def test_resync_late_moves_back_on_the_left_steps_lookalike():
    """'late' (default): the 'next' advances, and k reads of mm_mix's lookalike right after it move p back to
    mm_mix and raise the ALERT."""
    p, att, out = resync_run(None, labels(MIX_LOOK, 30))
    assert att.stats["next:resync_late"] == 1 and att.pos == p.index("mm_mix")
    assert alerts(out) == [("wrong_object", "mm_mix")]


def test_resync_late_moves_back_on_the_left_steps_own_item():
    p, att, out = resync_run("late", labels(MIX, 30))
    assert att.stats["next:resync_late"] == 1 and att.pos == p.index("mm_mix") and alerts(out) == []
    feed(att, Engine(p), nxt(40))  # mm_mix is no longer provisional: the next 'next' advances
    assert att.pos == p.index("mm_primer_f")


def test_resync_late_stands_once_p_has_a_reading():
    """A reading attributed to the step the 'next' entered shows the person there: later reads of the previous
    step's item are a completed step's item, not a resync."""
    p, att, out = resync_run("late", labels("GAPDH-F 10uM", 30) + labels(MIX, 40))
    assert att.stats["next:resync_late"] == 0 and att.pos == p.index("mm_primer_f") and alerts(out) == []


def test_work_at_p_ends_the_provisional_entry():
    """mm_mix's own value read after the label move: the person is at mm_mix, the 'next' is mm_mix's own."""
    for resync in ("next", "late"):
        p = proc("WL-1")
        att, eng = Attributor(p, k_confirm=K, resync=resync), Engine(p)
        feed(att, eng, nav(1) + labels(MIX, 10) + values(1056, 15, kind="pipette_volume"))
        assert not att.provisional()
        feed(att, eng, nxt(20))
        assert att.pos == p.index("mm_primer_f") and att.pending is None


def test_a_move_from_a_settled_step_is_not_provisional():
    """mm_water's item and value read before the mix label: a missed 'next', not a background read."""
    p = proc("WL-1")
    for resync in A.RESYNCS:
        att, eng = Attributor(p, k_confirm=K, resync=resync), Engine(p)
        feed(att, eng, nav(1) + labels("Nuclease-free water", 5) + values(422, 6, kind="pipette_volume") +
             labels(MIX, 10))
        assert att.pos == p.index("mm_mix") and not att.provisional()
        feed(att, eng, nxt(20))
        assert att.pos == p.index("mm_primer_f")


def test_provisional_left_step_takes_its_own_wrong_value():
    """While mm_mix is provisional, mm_water's wrong volume (42.2 uL, its listed wrong value) is mm_water's wrong
    reading; under 'never' it is blamed on mm_mix."""
    p = proc("WL-1")
    got = {}
    for resync in A.RESYNCS:
        att, eng = Attributor(p, k_confirm=K, resync=resync), Engine(p)
        got[resync] = alerts(feed(att, eng, nav(1) + labels(MIX, 10) + values(42.2, 15, kind="pipette_volume")))
    assert got == {"never": [("wrong_value", "mm_mix")], "next": [("wrong_value", "mm_water")],
                   "late": [("wrong_value", "mm_water")]}


def test_left_steps_item_once_it_is_settled_ends_the_provisional_entry():
    """mm_water's item and value read after the label move (taken as mm_water's), then the mix again: the person is
    at mm_mix now, so the 'next' advances under 'next' too. Without the second mix read the 'next' is resynced."""
    p = proc("WL-1")
    base = nav(1) + labels(MIX, 10) + labels("Nuclease-free water", 12) + values(422, 13, kind="pipette_volume")
    for extra, want in ((labels(MIX, 16), "mm_primer_f"), ([], "mm_mix")):
        att, eng = Attributor(p, k_confirm=K, resync="next"), Engine(p)
        feed(att, eng, base)
        assert ("value", p.index("mm_water")) in att.confirmed and att.settled(p.index("mm_water"))
        feed(att, eng, extra + nxt(20))
        assert att.pos == p.index(want)


def test_detail_answers_do_not_follow_the_provisional_entry():
    """AM-3: a label move from safety_wire (detail due) to refill; a detail answer then goes to cap ahead, as
    without resync (PROVISIONAL_CHECKS has no detail: measured cost, module docstring)."""
    p = proc("AM-3")
    assert "detail" not in A.PROVISIONAL_CHECKS
    refill = p.steps[p.index("refill")].object["label"]
    for resync in A.RESYNCS:
        att = Attributor(p, k_confirm=K, resync=resync)
        feed(att, Engine(p), nav(p.index("safety_wire")) + labels(refill, 10))
        assert att.pos == p.index("refill") and att.provisional() == (resync != "never")
        att.feed(Read(30, "detail", {"ok": False}, "detail"))
        assert att.pos == p.index("cap") and ("detail", p.index("cap")) in att.wrong_sent


# ------------------------------------------------------------------------------------- (b) display history
def am1_torque(second_t, settle_s=None, between=()):
    """AM-1: nav to torque_seat, 150 ft-lb read twice, 'next' (to back_off), [reads in between], 150 twice at
    second_t (the 'next' to torque_final missed)."""
    p = proc("AM-1")
    att, eng = Attributor(p, k_confirm=K, settle_s=settle_s), Engine(p)
    reads = nav(4) + values(150, 10) + nxt(15) + list(between) + values(150, second_t)
    return p, att, feed(att, eng, reads)


def test_am1_final_torque_set_to_the_seat_value_alerts():
    """A minute later the display shows 150 again: a new setting, so torque_final's wrong value (final_torque_wrong),
    not a repeat of torque_seat."""
    p, att, out = am1_torque(70)
    assert alerts(out) == [("wrong_value", "torque_final")] and att.stats["value:new_setting"] >= 1


def test_lingering_display_is_still_a_repeat():
    """The same 150 read again within the settle window, or in an unbroken run of reads, is torque_seat's value
    still on show: dropped, no ALERT."""
    p, att, out = am1_torque(18)
    assert alerts(out) == [] and att.stats["value:drop_repeat"] >= 1
    p, att, out = am1_torque(70, between=[r for t in range(20, 70, 5) for r in values(150, t, 1)])
    assert alerts(out) == []


def test_without_a_settle_window_the_cycle3_rule_holds():
    p, att, out = am1_torque(70, settle_s=math.inf)
    assert alerts(out) == [] and att.stats["value:new_setting"] == 0


def test_display_history_does_not_touch_the_current_step():
    """A new 150 at a confirmed torque_seat (still p) stays a repeat: as likely a re-seat at that step."""
    p = proc("AM-1")
    att, eng = Attributor(p, k_confirm=K), Engine(p)
    out = feed(att, eng, nav(4) + values(150, 10) + values(150, 70))
    assert alerts(out) == [] and att.pos == p.index("torque_seat")


# ------------------------------------------------------------------------------------------- (c) wells
def test_expected_well_comes_from_the_plate_map_and_own_counter():
    """WL-1 dispense_mm (96 wells, map 0..95): the payload's 'expected' is ignored; a missed dispense costs one
    mismatch; a well behind the counter leaves it; the map used up drops further dispenses."""
    p = proc("WL-1")
    j = p.index("dispense_mm")
    att = Attributor(p, k_confirm=K)
    for r in nav(7):
        att.feed(r)
    assert att.expected_well() == ("dispense_mm", 0)
    seen = []
    for w, t in ((0, 10), (2, 11), (3, 12), (1, 13), (4, 14)):
        seen += [o.data for r in wells(w, t, expected=77) for o in att.feed(r)]
    assert seen == [{"well": 0, "expected": 0}, {"well": 2, "expected": 1}, {"well": 3, "expected": 3},
                    {"well": 1, "expected": 4}, {"well": 4, "expected": 4}]
    assert att.expected_well() == ("dispense_mm", 5)
    att.well_next[j] = 96
    assert att.expected_well() is None and [o for r in wells(5, 20) for o in att.feed(r)] == []
    assert att.stats["well:drop_map_done"] == 1


def test_plate_map_order_is_used():
    p = copy.deepcopy(proc("WL-1"))
    p.steps[p.index("dispense_mm")].wells = {"n": 3, "map": [5, 2, 9]}
    att = Attributor(p, k_confirm=K)
    for r in nav(7):
        att.feed(r)
    assert att.plate_map(p.index("dispense_mm")) == [5, 2, 9] and att.expected_well() == ("dispense_mm", 5)
    got = [o.data for w, t in ((5, 10), (2, 11), (9, 12)) for r in wells(w, t) for o in att.feed(r)]
    assert [d["well"] == d["expected"] for d in got] == [True, True, True]


class _BogusExpected(Perception):
    """Perception whose well Obs carry a wrong 'expected' (the residue the attributor must not read)."""

    def observe(self, tr):
        return [dataclasses.replace(o, data={**o.data, "expected": int(o.data["expected"]) + 7})
                if o.kind == "well" else o for o in super().observe(tr)]


class _WellRecorder(Engine):
    wells: list = []

    def observe(self, o):
        if o.kind == "well":
            _WellRecorder.wells.append((o.step, o.data["well"], o.data["expected"]))
        return super().observe(o)


@pytest.mark.parametrize("tier", TIERS)
def test_bogus_expected_in_perception_leaves_live_mode_unchanged(tier, monkeypatch):
    """A wrong Obs.data['expected'] on every well reading changes no live alert, ASK or CUE, nor the well readings
    the engine gets in live mode; in oracle mode the engine gets the bogus values (so the test can fail)."""
    params, ref = load_params(tier), load_requirements()["reference"]
    p = proc("WL-1")
    runs = [(ri, [e for e in p.errors if e.type == "wrong_well"][:1] if ri % 2 else []) for ri in range(8)]
    monkeypatch.setattr(L, "Engine", _WellRecorder)

    def go(mode):
        out, _WellRecorder.wells = [], []
        for ri, inj in runs:
            rng = np.random.default_rng(2000 + ri)
            al = L.run_once_mode(p, params, ref, rng, inj, mode, seed=7, run=ri, bg_per_min=0.5)[1]
            out.append([(a.t, a.level, a.type, a.step, a.message) for a in al])
        return out, list(_WellRecorder.wells)

    live, oracle = go("live"), go("oracle")
    assert live[1] and oracle[1]  # the runs have well readings
    monkeypatch.setattr(L, "Perception", _BogusExpected)
    assert go("live") == live
    bogus = go("oracle")[1]
    assert len(bogus) == len(oracle[1]) and all(b[2] == o[2] + 7 for b, o in zip(bogus, oracle[1]))


# ------------------------------------------------------------------------------------------- (c) detail
def test_detail_question_names_the_attributed_step():
    p = proc("AM-1")
    att = Attributor(p, k_confirm=K)
    for r in nav(2):
        att.feed(r)
    assert att.detail_question() == {"step": "inspect_brake", "what": "wear pin protrusion"}
    att = Attributor(p, k_confirm=K)
    for r in nav(5):
        att.feed(r)
    assert att.detail_question() == {"step": "lock", "what": "cotter pin legs spread"}
    src = AttributedSource([], att)
    assert src.detail_question() == att.detail_question() and src.expected_well() is None


def test_detail_answer_goes_to_the_step_its_question_names():
    """AM-3 at refill: an answer without 'what' goes to cap ahead; one naming safety_wire's question goes to
    safety_wire; one naming a step out of reach is dropped, not filed under another step."""
    p = proc("AM-3")

    def at_refill():
        att = Attributor(p, k_confirm=K)
        for r in nav(p.index("refill")):
            att.feed(r)
        return att

    att = at_refill()
    assert [o.step for o in att.feed(Read(30, "detail", {"ok": True}, "detail"))] == ["cap"]
    att = at_refill()
    what = p.steps[p.index("safety_wire")].detail["what"]
    assert [o.step for o in att.feed(Read(30, "detail", {"ok": True, "what": what}, "detail"))] == ["safety_wire"]
    assert att.pos == p.index("refill")
    att = at_refill()
    what = p.steps[p.index("gasket_check")].detail["what"]
    assert att.feed(Read(30, "detail", {"ok": False, "what": what}, "detail")) == []
    assert att.stats["detail:drop_what"] == 1


def test_a_bad_detail_answer_settles_its_step():
    """A reported-wrong detail check is no longer due (settled()), as a reported-wrong object or value is."""
    p = proc("AM-1")
    att = Attributor(p, k_confirm=K)
    for r in nav(2):
        att.feed(r)
    assert not att.settled(p.index("inspect_brake"))
    att.feed(Read(10, "detail", {"ok": False}, "detail"))
    assert att.settled(p.index("inspect_brake"))
