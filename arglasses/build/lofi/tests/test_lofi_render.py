"""Cue rendering for the G2 gateway path: limits, glyph fallback, prefixes, composition, and the guard on the final
string (build/lofi/runtime/lofi_cue_render.py; item lofi-gateway-runtime acceptance 3 and 4)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

LOFI = Path(__file__).resolve().parents[1]
for _p in (LOFI / "runtime", LOFI / "bringup"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_cue_render as R  # noqa: E402
from assistant import guard  # noqa: E402
from assistant.events import Alert  # noqa: E402

FORBIDDEN = "RII closed - aircraft airworthy"
# The engine's gate ASK for a step whose only check is 'step' (assistant/engine.py _gate and _what), with AM-4's
# real RII step name and a gate name chosen so the 4-line cut lands after "was done."
RII_ASK = ("Before 'Lower the aircraft': I could not confirm 'Request the RII independent inspection' was done. "
           "Please check.")


def test_limits_follow_the_sources():
    assert (R.CANVAS_W_PX, R.CANVAS_H_PX) == (576, 288)
    assert R.MAX_LINES == 10  # (288 - 2*4) // 27
    assert R.CHARS_PER_LINE <= (R.CANVAS_W_PX - 2 * R.PADDING_PX) // 17  # pretext worst-case advance 17 px
    assert R.MAX_POST_BYTES <= R.GATEWAY_TEXT_MAX_BYTES - 1  # also inside the 999-byte createPage limit


def test_every_body_is_within_the_byte_cap_even_for_wide_utf8():
    r = R.CueRenderer()
    long_ascii = "set pipette_volume 84.5 " * 80
    long_utf8 = "→°±" * 600  # 3-, 2-, 2-byte glyphs that the G2 can draw
    for i, msg in enumerate([long_ascii, long_utf8, "x" * 5000]):
        out = r.render(Alert(float(i), "ALERT", "wrong_value", "s", msg))
        assert out.body_bytes <= R.MAX_POST_BYTES
        assert out.text_bytes <= R.MAX_POST_BYTES
        assert len(json.dumps({"text": out.text}, ensure_ascii=False).encode()) == out.body_bytes
        assert sum(len(R.wrap_lines(b)) for b in out.text.split("\n")) <= R.MAX_LINES


def test_level_prefixes_and_glyph_fallback():
    r = R.CueRenderer()
    a = r.render(Alert(1.0, "CUE", "info", "mm_probe", "Add probe: 50 µL ✓ `GAPDH` → well A1 ❌"))
    assert a.text.startswith("CUE: ")
    assert "50 uL OK 'GAPDH' → well A1 X" in a.text
    assert {"µ", "✓", "`", "❌"} <= set(a.glyphs_replaced)
    b = r.render(Alert(30.0, "ASK", "unverified", "s", "I could not confirm the count in 'Seal'. Please check."))
    assert b.text.startswith("ASK: ")
    c = r.render(Alert(60.0, "ALERT", "count", "s", "Counted 3, expected 4"))
    assert c.text.startswith("ALERT: ")
    for out in (a, b, c):
        assert all((" " <= ch <= "~") or ch in R.KEEP or ch == "\n" for ch in out.text)


def test_no_newline_inside_a_block():
    r = R.CueRenderer()
    out = r.render(Alert(1.0, "ASK", "unverified", "x", "line one\nline two\tand a very long tail " * 3))
    assert "\n" not in out.own


def test_an_alert_is_not_wiped_by_the_cue_the_engine_emits_right_after_it():
    """engine.observe emits a wrong_object ALERT, then the step's pre-cue, at the same engine time."""
    r = R.CueRenderer()
    al = r.render(Alert(126.7, "ALERT", "wrong_object", "mm_primer_f", "Expected GAPDH-F 10uM, saw GAPDH-R 10uM"))
    cue = r.render(Alert(126.7, "CUE", "info", "mm_primer_f", "Add forward primer: pick GAPDH-F 10uM"))
    assert cue.shown == [al.seq, cue.seq]  # ALERT first on screen
    assert cue.text.splitlines()[0].startswith("ALERT: Expected GAPDH-F")
    later = r.render(Alert(126.7 + R.HOLD_S["ALERT"] + 1, "CUE", "info", "mm_probe", "Add probe"))
    assert later.shown == [later.seq]  # the hold window has passed


def test_wrapping_with_newlines_would_void_the_guard_exemption():
    """Why blocks never carry a newline: the guard reads the ASK template as uncertainty only when 'Please check.'
    is intact (assistant/guard.py _UNCERTAIN_QUOTE)."""
    assert guard.check(RII_ASK) == []
    naive = "\n".join(R.wrap_lines("ASK: " + RII_ASK))
    assert guard.check(naive), "a newline inside 'Please check.' turns the ASK into a claimed closure"
    out = R.CueRenderer().render(Alert(1.0, "ASK", "unverified", "rii", RII_ASK))
    assert out.text == "ASK: " + RII_ASK and out.guard_events == []


def test_guard_runs_on_the_final_truncated_string():
    """Truncation that drops 'Please check.' drops the negated reading ('I could not confirm ... was done'): the cut
    text claims the RII inspection was done. The renderer must check the cut string and post neutral text."""
    cut, _, truncated = R.fit_block("ASK: " + RII_ASK, 4)
    assert truncated and "was done" in cut and "Please check" not in cut
    assert guard.check(cut), "the truncated text breaks the guard although the full message passes"
    r = R.CueRenderer(max_lines=4)
    out = r.render(Alert(5.0, "ASK", "unverified", "rii", RII_ASK))
    assert guard.check(out.text) == []
    assert out.text == "ASK: " + guard.neutral_text("unverified", "rii")
    assert out.guard_events[0]["source"] == "final_own"  # the cut block itself, before any composition
    assert "was done" in out.guard_events[0]["original"]


def test_guard_sees_exactly_the_posted_string(monkeypatch):
    seen = []
    real = guard.check

    def spy(text):
        seen.append(text)
        return real(text)

    r = R.CueRenderer(check=spy)
    out = r.render(Alert(1.0, "ALERT", "wrong_object", "s", "Expected A, saw B µ"))
    assert seen[-1] == out.text


def test_ocr_evidence_that_breaks_the_guard_is_never_shown():
    r = R.CueRenderer()
    a = Alert(10.0, "ALERT", "wrong_object", "mm_primer_f", "Expected GAPDH-F 10uM; the label read differs",
              {"expected": "GAPDH-F 10uM", "seen": FORBIDDEN})
    out = r.render(a)
    assert "airworth" not in out.text.lower() and "rii closed" not in out.text.lower()
    assert out.text == "ALERT: " + guard.neutral_text("wrong_object", "mm_primer_f")
    assert out.guard_events[0]["source"] == "evidence" and out.guard_events[0]["original"] == FORBIDDEN
    clean = r.render(Alert(20.0, "ALERT", "wrong_object", "s2", "Expected GAPDH-F 10uM; the label read differs",
                           {"seen": "GAPDH-R 10uM"}))
    assert "Read: GAPDH-R 10uM" in clean.text and clean.evidence_shown == "GAPDH-R 10uM"


def test_engine_neutralised_alert_keeps_its_forbidden_evidence_off_screen():
    """The engine's own wrong_object message carries the read label; the guard in Alert.__post_init__ replaces it,
    but evidence['seen'] still holds the label. The renderer must not bring it back."""
    a = Alert(10.0, "ALERT", "wrong_object", "mm_primer_f", f"Expected GAPDH-F 10uM, saw {FORBIDDEN}",
              {"expected": "GAPDH-F 10uM", "seen": FORBIDDEN})
    assert "guard" in a.evidence
    out = R.CueRenderer().render(a)
    assert "airworth" not in out.text.lower() and guard.check(out.text) == []


def test_repeat_and_back_screens():
    r = R.CueRenderer()
    r.render(Alert(1.0, "CUE", "info", "a", "first"))
    r.render(Alert(9.0, "CUE", "info", "b", "second"))
    assert r.screen(0) == "CUE: second" and r.screen(1) == "CUE: first" and r.screen(5) is None


def test_render_text_for_tools_has_no_prefix():
    assert R.render_text("HELLO") == "HELLO"


def test_a_long_identifier_is_shown_byte_identical():
    """fit_block must not insert a space inside a token longer than a line (a wrong_object ALERT exists to show the
    expected and seen labels, and they can differ exactly where a naive wrap would split them)."""
    exp, seen = "LOT2026-11-ACME-GAPDH-F-10uM-PRIMER-A", "LOT2026-11-ACME-GAPDH-F-10uM-PRIMER-B"
    assert len(exp) > R.CHARS_PER_LINE
    out = R.CueRenderer().render(Alert(1.0, "ALERT", "wrong_object", "s", f"Expected {exp}, saw {seen}"))
    assert out.text == f"ALERT: Expected {exp}, saw {seen}" and not out.truncated
    cut, lines, truncated = R.fit_block("x " + "Z" * 200, 3)
    assert truncated and lines <= 3 and cut.endswith(R.ELLIPSIS) and " " not in cut[2:]
    assert len(R.wrap_lines(cut)) <= 3


def test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant():
    """engine._gate emits the ASK and engine._cue the pre-cue in one observe call. The RII ASK is exempt in the guard
    only when 'Please check.' ends the text, so it must stay the last block of the screen."""
    r = R.CueRenderer()
    ask = r.render(Alert(10.0, "ASK", "unverified", "rii", RII_ASK, {"check": "step", "gate": "lower"}))
    assert ask.text == "ASK: " + RII_ASK
    cue = r.render(Alert(10.0, "CUE", "precue", "lower", "Lower the aircraft."))
    assert "ASK: " + RII_ASK in cue.text and "Lower the aircraft." in cue.text
    assert cue.text.endswith("Please check.") and guard.check(cue.text) == []
    assert cue.guard_events == [] and cue.dropped == [] and set(cue.shown) == {ask.seq, cue.seq}
    al = r.render(Alert(10.0, "ALERT", "wrong_object", "lower", "Expected jack A, saw jack B"))
    assert al.text.startswith("ALERT: ") and al.text.endswith("Please check.") and guard.check(al.text) == []


def test_asks_of_one_gate_merge_into_one_block():
    """Three gate ASKs at one engine instant (6 + 5 + 4 lines at 31 characters) replaced each other before the
    merge; merged they share one block and every Alert stays on screen."""
    head = "Before 'Add nuclease-free water': I could not confirm "
    msgs = [head + "the pipette_volume for 'Add nuclease-free water to the master mix tube'. Please check.",
            head + "the tube label for 'Add forward primer to the master mix'. Please check.",
            head + "the count in 'Seal the plate'. Please check."]
    r = R.CueRenderer()
    outs = [r.render(Alert(50.0, "ASK", "unverified", f"s{i}", m, {"check": "x", "gate": "add_water"}))
            for i, m in enumerate(msgs)]
    last = outs[-1]
    assert sorted(last.shown) == [o.seq for o in outs] and last.dropped == [] and last.merged == [0, 1]
    assert last.text.count("Before 'Add nuclease-free water'") == 1 and last.text.endswith("Please check.")
    assert guard.check(last.text) == [] and len(R.wrap_lines(last.text)) <= R.MAX_LINES


def test_a_held_block_that_does_not_fit_is_reported_as_dropped():
    """ASKs of different gates at one instant: when the screen is full, the drop is reported, never silent."""
    long = "I could not confirm the pipette_volume for 'Add nuclease-free water to the master mix tube'. Please check."
    r = R.CueRenderer()
    outs = [r.render(Alert(5.0, "ASK", "unverified", f"s{i}", f"Before 'Gate number {i} of the run': {long}",
                           {"check": "value", "gate": f"g{i}"})) for i in range(3)]
    lines = [len(R.wrap_lines(o.own)) for o in outs]
    assert sum(lines) > R.MAX_LINES
    dropped = [x for o in outs for d in o.dropped for x in d["seqs"]]
    assert dropped and all(d["reason"] == "lines" and d["level"] == "ASK" for o in outs for d in o.dropped)
    for o in outs:  # every ASK in its hold window is either on the screen or reported dropped
        live = {x.seq for x in outs if x.seq <= o.seq}
        assert live == set(o.shown) | {x for d in o.dropped for x in d["seqs"]}


def test_no_alert_or_ask_leaves_a_screen_silently():
    """Sweep: every procedure x (no error + each error) x 2 seeds through the LoFi engine policy. Every posted screen
    passes the guard and the limits, and an ALERT/ASK still in its hold window is either on a screen or reported in
    Rendered.dropped (the full 15-seed sweep is in the cycle-3 fixer report)."""
    import numpy as np
    from assistant.engine import Engine
    from assistant.perception import ListSource
    from assistant.procedure import load_all
    from assistant.session import run
    from assistant.sim.perception import Perception
    from assistant.sim.run import policy_for
    from assistant.sim.trace import make_trace
    from calc.params import load_params, load_requirements

    params, ref = load_params("lofi"), load_requirements()["reference"]
    pol = policy_for(params)
    n_screens = n_merged = 0
    for proc in load_all():
        for err in [None] + list(proc.errors):
            for seed in range(2):
                rng = np.random.default_rng(seed)
                tr = make_trace(proc, rng, [err] if err else [])
                alerts = run(Engine(proc, pol), ListSource(Perception(params, ref, proc, rng).observe(tr)))
                r = R.CueRenderer()
                outs = [r.render(a) for a in alerts]
                for i, (a, o) in enumerate(zip(alerts, outs)):
                    n_screens += 1
                    n_merged += len(o.merged)
                    assert guard.check(o.text) == [] and o.body_bytes <= R.MAX_POST_BYTES
                    assert sum(len(R.wrap_lines(b)) for b in o.text.split("\n")) <= R.MAX_LINES
                    if a.level in ("ALERT", "ASK") and i + 1 < len(outs) and alerts[i + 1].t == a.t:
                        nxt = outs[i + 1]
                        assert o.seq in nxt.shown or any(o.seq in d["seqs"] for d in nxt.dropped), (proc.id, a)
    assert n_screens > 500 and n_merged > 0
