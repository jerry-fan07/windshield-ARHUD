"""Traceable cue text: a value cue says what to set, in words and units, and which document it comes from.

The engine's CUE prints the raw value kind and no unit or source ("Seat torque the axle nut while rotating the wheel:
set torque_ftlb 150", assistant/engine.py `_cue`), and its wrong_value ALERT and value ASK print the kind too
(`observe`, `_what`). 14 CFR 43.13(a) asks for the methods of the current manual, and
research/aviation-mx-domain.md F10 rule 4 says no value is shown without its document and revision. This helper
builds the same messages from a step's check dicts without any field key:

    Seat torque the axle nut while rotating the wheel: set torque 150 +/- 5 ft-lb (no document cited)
    Dispense 15 uL of each master mix ...: set volume 15 uL per CDC-006-00019 rev 08 (2023-03-07) p.18 step 10

A value's `source: {doc, revision, date, section}` block (site files; sites/README.md) gives
"per <doc> rev <revision> (<date>) <section>"; without one the cue says "(no document cited)". A value marked
`review: needs review` (every `draft` value) puts "DRAFT: " first, where the LoFi renderer never cuts it
(build/lofi/runtime/lofi_cue_render.py keeps MIN_CUE_LINES = 2 lines of a CUE when ALERTs are held).

It changes nothing in the engine or the scored set: `display_message(alert, proc)` rewrites an engine Alert's text for
a display adapter, and only the three templates that print a kind (pre-cue, wrong_value ALERT, value ASK). Every text
it returns passes `guard.check`; a text that would not falls back to the engine's own message, which Alert already
guarded. Making the engine itself print units and sources is the proposed follow-up (sites/README.md).
"""
from __future__ import annotations

from .. import guard

# value.kind -> (word, unit). The unit is read from the kind's own name (torque_ftlb -> ft-lb); a kind whose name holds
# no unit (pipette_volume, ph) takes `value.unit` when the file gives one. `value.label` overrides the word.
KIND_WORDS: dict[str, tuple[str, str]] = {
    "torque_ftlb": ("torque", "ft-lb"),
    "torque_inlb": ("torque", "in-lb"),
    "temp_c": ("temperature", "°C"),
    "tension_lb": ("tension", "lb"),
    "travel_deg": ("travel", "deg"),
    "pipette_volume": ("volume", ""),
    "seeding_volume_ml": ("seeding volume", "mL"),
    "volume_ml": ("volume", "mL"),
    "mass_g": ("mass", "g"),
    "ph": ("pH", ""),
}
NEEDS_REVIEW = "needs review"
DRAFT_PREFIX = "DRAFT: "
NO_SOURCE = "(no document cited)"


def _num(x) -> str:
    return f"{x:g}" if isinstance(x, (int, float)) and not isinstance(x, bool) else str(x)


def word_unit(value: dict) -> tuple[str, str]:
    w, u = KIND_WORDS.get(str(value.get("kind", "")), ("", ""))
    return str(value.get("label") or w), str(value.get("unit") or u)


def source_tag(src) -> str:
    """'per <doc> rev <revision> (<date>) <section>' from a source block; '' if it names no document."""
    if not isinstance(src, dict) or not str(src.get("doc") or "").strip():
        return ""
    out = f"per {str(src['doc']).strip()}"
    if str(src.get("revision") or "").strip():
        out += f" rev {str(src['revision']).strip()}"
    if str(src.get("date") or "").strip():
        out += f" ({str(src['date']).strip()})"
    if str(src.get("section") or "").strip():
        out += f" {str(src['section']).strip()}"
    return out


def amount(value: dict, x=None) -> str:
    """'150 +/- 5 ft-lb' (or the read `x` with the value's unit)."""
    _, unit = word_unit(value)
    if x is None:
        tol = value.get("tol")
        s = _num(value.get("expected"))
        if isinstance(tol, (int, float)) and not isinstance(tol, bool) and tol:
            s += f" +/- {_num(tol)}"
    else:
        s = _num(x)
    return f"{s} {unit}".strip()


def value_part(value: dict) -> str:
    word, _ = word_unit(value)
    tag = source_tag(value.get("source")) or NO_SOURCE
    return " ".join(x for x in ("set", word, amount(value), tag) if x)


def _draft(step) -> bool:
    return any(isinstance(d, dict) and d.get("review") == NEEDS_REVIEW
               for d in (step.object, step.value, step.count, step.detail, step.wells, step.timer))


def _safe(text: str, fallback: str) -> str:
    return text if not guard.check(text) else fallback


def cue_text(step) -> str | None:
    """The pre-cue for `step` (an assistant.procedure.Step), or None if it has nothing to cue. Same parts and order as
    the engine's CUE (pick, set, check, expect), with words, units and the source in place of field keys."""
    parts = []
    if step.object:
        parts.append(f"pick {step.object.get('label') or 'the listed item'}")
    if step.value:
        parts.append(value_part(step.value))
    if step.detail:
        parts.append(f"check {step.detail.get('what') or 'the condition'}")
    if step.count:
        parts.append(f"expect {_num(step.count.get('expected', ''))} {step.count.get('what', '')}".strip())
    if not parts:
        return None
    text = (DRAFT_PREFIX if _draft(step) else "") + f"{step.name}: " + "; ".join(parts)
    return _safe(text, guard.neutral_text("info", step.id))


def value_alert_text(step, seen) -> str:
    """The wrong_value ALERT: '<word> reads <seen> <unit>, expected <amount> <source>'."""
    v = step.value
    word, _ = word_unit(v)
    tag = source_tag(v.get("source")) or NO_SOURCE
    head = "Display" if not word else word if word == "pH" else word[0].upper() + word[1:]
    text = f"{head} reads {amount(v, seen)}, expected {amount(v)} {tag}"
    return _safe(text, guard.neutral_text("wrong_value", step.id))


def value_ask_text(gate_step, step) -> str:
    """The gate ASK about a value check, in the engine's ASK form with the word in place of the kind."""
    word, _ = word_unit(step.value)
    text = f"Before '{gate_step.name}': I could not confirm the {word or 'setting'} for '{step.name}'. Please check."
    return _safe(text, guard.neutral_text("unverified", step.id))


def display_message(alert, proc) -> str:
    """The text a display adapter shows for an engine Alert: rewritten for a pre-cue, a wrong_value ALERT and a value
    ASK; every other Alert's own message unchanged."""
    try:
        st = proc.step(alert.step)
    except KeyError:
        return alert.message
    if alert.level == "CUE" and alert.type == "info" and alert.message.startswith(f"{st.name}: "):
        return cue_text(st) or alert.message
    if alert.level == "ALERT" and alert.type == "wrong_value" and st.value and "seen" in alert.evidence:
        return value_alert_text(st, alert.evidence["seen"])
    if alert.level == "ASK" and alert.evidence.get("check") == "value" and st.value:
        try:
            return value_ask_text(proc.step(alert.evidence.get("gate")), st)
        except KeyError:
            return alert.message
    return alert.message
