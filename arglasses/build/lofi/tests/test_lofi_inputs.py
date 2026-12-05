"""Voice commands and the HID foot switch map to the engine's step_start (build/lofi/runtime/lofi_cue_inputs.py;
item lofi-gateway-runtime acceptance 5). The byte streams are synthesised in the kernel's struct input_event layout
(include/uapi/linux/input.h), not captured from a device."""
from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

import pytest

LOFI = Path(__file__).resolve().parents[1]
for _p in (LOFI / "runtime", LOFI / "bringup"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_cue_inputs as I  # noqa: E402
from assistant.engine import Engine  # noqa: E402
from assistant.events import Obs  # noqa: E402
from assistant.procedure import load_all  # noqa: E402


@pytest.fixture
def wl1():
    return {p.id: p for p in load_all()}["WL-1"]


@pytest.fixture
def engine(wl1):
    e = Engine(wl1)
    e.observe(Obs(t=1.0, kind="step_start", step=wl1.steps[0].id, channel="voice"))
    assert e.cur == 0
    return e


def one_press(key=I.KEY_B, sec=1796400000, usec=0, fmt=I.EVENT_FMT) -> bytes:
    """What a USB keyboard-page pedal sends for one press and release (drivers/hid/hid-input.c): MSC_SCAN with the
    HID usage, EV_KEY value 1, SYN_REPORT; then the same with value 0."""
    usage = 0x00070005  # HID keyboard page, usage 0x05 = 'b' (hid_keyboard[5] = KEY_B)
    ev = [(I.EV_MSC, I.MSC_SCAN, usage), (I.EV_KEY, key, 1), (I.EV_SYN, I.SYN_REPORT, 0),
          (I.EV_MSC, I.MSC_SCAN, usage), (I.EV_KEY, key, 0), (I.EV_SYN, I.SYN_REPORT, 0)]
    return b"".join(I.pack_event(sec, usec + 1000 * k, *e, fmt=fmt) for k, e in enumerate(ev))


def test_record_size_is_the_64_bit_kernel_layout():
    assert struct.calcsize("<qqHHi") == 24
    if struct.calcsize("l") == 8:
        assert I.EVENT_SIZE == 24
    assert I.EVIOCGRAB == (1 << 30) | (4 << 16) | (ord("E") << 8) | 0x90


def test_one_press_maps_to_one_step_start_for_the_next_step(wl1, engine):
    m = I.CommandMapper(wl1)
    presses = I.PressFilter(I.KEY_B).feed(I.parse_events(one_press()))
    assert len(presses) == 1 and presses[0].value == 1
    obs = [m.switch(engine.cur, t=5.0, t_cap=presses[0].time - 1796400000) for _ in presses]
    assert len(obs) == 1
    o = obs[0]
    assert (o.kind, o.step, o.channel) == ("step_start", wl1.steps[engine.cur + 1].id, "switch")
    assert o.t == 5.0 and o.t_cap == pytest.approx(0.001, abs=1e-6)
    engine.observe(o)
    assert engine.cur == 1


def test_autorepeat_other_keys_and_dropped_events_are_not_presses():
    held = one_press() + b"".join(I.pack_event(1, k, I.EV_KEY, I.KEY_B, 2) for k in range(5))
    other = one_press(key=I.KEY_A)
    assert len(I.PressFilter(I.KEY_B).feed(I.parse_events(held))) == 1
    assert I.PressFilter(I.KEY_B).feed(I.parse_events(other)) == []
    dropped = (I.pack_event(1, 0, I.EV_SYN, I.SYN_DROPPED, 0) + I.pack_event(1, 1, I.EV_KEY, I.KEY_B, 1)
               + I.pack_event(1, 2, I.EV_SYN, I.SYN_REPORT, 0) + one_press())
    assert len(I.PressFilter(I.KEY_B).feed(I.parse_events(dropped))) == 1  # the press inside the drop is ignored


def test_key_code_is_configurable_including_mouse_buttons():
    assert len(I.PressFilter(I.BTN_LEFT).feed(I.parse_events(one_press(key=I.BTN_LEFT)))) == 1
    with pytest.raises(ValueError):
        I.PressFilter(I.KEY_MAX + 1)


def test_partial_record_is_rejected():
    with pytest.raises(ValueError):
        I.parse_events(one_press()[:-3])


def test_32_bit_layout_parses_too():
    fmt = "<iiHHi"
    data = one_press(fmt=fmt)
    assert len(data) == 6 * 16
    assert len(I.PressFilter(I.KEY_B).feed(I.parse_events(data, fmt))) == 1


def test_switch_reader_reads_a_byte_stream_without_blocking():
    r_fd, w_fd = os.pipe()
    try:
        reader = I.SwitchReader.from_fd(r_fd, I.KEY_B)
        assert reader.read_presses(0.0) == []  # nothing yet, returns at once
        data = one_press()
        os.write(w_fd, data[:30])  # a partial record waits for the rest
        assert reader.read_presses(0.1) == []
        os.write(w_fd, data[30:])
        assert len(reader.read_presses(0.1)) == 1
    finally:
        os.close(w_fd)
        os.close(r_fd)


def test_voice_next_and_confirm_map_the_same_way_unknown_words_map_to_nothing(wl1, engine):
    m = I.CommandMapper(wl1)
    nxt = wl1.steps[engine.cur + 1].id
    for text in ("next", "Next.", "  CONFIRM "):
        cmd, o = m.voice(I.Utterance(7.0, text), engine.cur)
        assert cmd in ("next", "confirm") and (o.kind, o.step, o.channel) == ("step_start", nxt, "voice")
    for text in ("next step", "nest", "hello", "", "yes"):
        assert m.voice(I.Utterance(7.0, text), engine.cur) == (None, None)
    assert m.voice(I.Utterance(7.0, "repeat"), engine.cur) == ("repeat", None)
    assert m.voice(I.Utterance(7.0, "back"), engine.cur) == ("back", None)


def test_words_are_configurable_and_the_last_step_has_no_next(wl1):
    m = I.CommandMapper(wl1, phrases={"weiter": "next", "nochmal": "repeat"})
    assert m.command("Weiter") == "next" and m.command("next") is None
    assert m.advance_obs(len(wl1.steps) - 1, 1.0, "voice") is None
    with pytest.raises(ValueError):
        I.CommandMapper(wl1, phrases={"go": "launch"})


def test_fake_recognizer_feeds_the_mapper(wl1, engine):
    rec = I.FakeRecognizer([(3.0, "next"), (2.0, "um")])
    m = I.CommandMapper(wl1)
    got = [m.voice(u, engine.cur) for u in rec.poll()]
    assert [g[0] for g in got] == [None, "next"] and rec.poll() == []
