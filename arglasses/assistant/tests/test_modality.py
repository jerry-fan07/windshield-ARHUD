"""Spoken vs glance vs tone alert tiers and the per-channel accounting (B-17)."""
from assistant.events import Alert
from assistant.modality import DETERMINISTIC, PROBABILISTIC, SPEAK_MIN_SEVERITY, modality


def _alert(level, typ, channel):
    return Alert(0.0, level, typ, "s1", "", {"channel": channel})


def test_vision_alert_is_never_spoken():
    # B-17 acceptance: a probabilistic (vision) channel cannot raise a spoken ALERT, at any severity or threshold
    for ch in sorted(PROBABILISTIC) + ["", "unknown"]:
        for typ in ("detail", "count", "aseptic", "wrong_well", "sequence", "wrong_object", "wrong_value"):
            for sev in range(6):
                for thr in range(6):
                    assert modality(_alert("ALERT", typ, ch), sev, thr) == "glance", (ch, typ, sev, thr)
    assert modality(Alert(0.0, "ALERT", "detail", "s1", "", {}), 5, 0) == "glance"  # no channel tag at all


def test_tool_wrong_value_on_severity_3_step_is_spoken():
    assert modality(_alert("ALERT", "wrong_value", "tool"), 3) == "speech"
    assert modality(_alert("ALERT", "wrong_value", "tool"), 2) == "glance"  # below speak_min_severity
    assert modality(_alert("ALERT", "wrong_object", "barcode"), 3) == "speech"
    assert modality(_alert("ASK", "unverified", "gate"), 3) == "glance"
    assert modality(_alert("CUE", "timing", "timer"), 3) == "tone"
    assert modality(_alert("CUE", "info", "voice"), 3) == "glance"


def test_sim_channel_accounting_adds_up():
    from assistant.sim.run import simulate
    d = simulate("lofi", runs=20, seed=3, write=False)
    s, pc = d["summary"], d["per_channel"]
    assert pc and sum(c["true"] + c["false"] for c in pc.values()) == s["alerts"]
    for ch, c in pc.items():
        assert ch in DETERMINISTIC | PROBABILISTIC, ch  # every ALERT carries a known channel tag
        assert c["true"] + c["false"] == c["alerts"]
        assert ch in DETERMINISTIC or c["spoken"] == 0
        assert c["precision_at_base_rates"] is None or 0.0 <= c["precision_at_base_rates"] <= 1.0
    assert abs(sum(c["false"] for c in pc.values()) / s["hours"] - s["fa_per_hour"]) < 0.01
    # the two tiers add up exactly to the headline, as printed (largest-remainder rounding)
    assert round(s["spoken_fa_per_hour"] + s["glance_fa_per_hour"], 2) == s["fa_per_hour"]
    assert round(s["spoken_fa_per_hour_clean_steps"] + s["glance_fa_per_hour_clean_steps"], 2) \
        == s["fa_per_hour_clean_steps"]
    raw = d["modality"]["false_alarms_per_hour"]
    assert abs(s["spoken_fa_per_hour"] - raw["speech"]) < 0.01 and abs(s["glance_fa_per_hour"] - raw["glance"]) < 0.01
    a = d["asks"]
    assert a["true"] + a["false"] == a["asks"] and abs(a["asks"] / s["hours"] - s["asks_per_hour"]) < 0.01
    assert s["ask_precision_at_base_rates"] == a["precision_at_base_rates"]
    assert d["modality"]["speak_min_severity"] == SPEAK_MIN_SEVERITY  # one threshold for every design


def test_split_adds_up_exactly():
    from assistant.sim.run import _split
    for total, parts in ((0.194, dict(speech=0.069, glance=0.125)), (0.117, dict(speech=0.052, glance=0.065)),
                         (0.0, dict(speech=0.0, glance=0.0)), (0.3, dict(speech=0.3, glance=0.0))):
        out = _split(total, parts)
        assert round(sum(out.values()), 2) == round(total, 2), (total, out)
        assert all(abs(out[k] - parts[k]) < 0.01 for k in parts), (total, out)


def test_base_rate_false_alarms_are_counted_on_clean_steps(monkeypatch):
    """At inject_p 0.3 an injected step cannot raise a compatible false alarm, so false alarms per run counted over
    all runs understate error-free work. The clean-step estimate must match injection-free runs."""
    from assistant.sim import run
    d = run.simulate("lofi", runs=100, seed=13, write=False)
    monkeypatch.setattr(run, "INJECT_P", 0.0)
    z = run.simulate("lofi", runs=100, seed=13, write=False)
    clean, injected, free = d["asks"]["fp_per_run"], d["asks"]["fp_per_run_injected_runs"], z["asks"]["false"] / 100
    assert abs(clean - free) / free < 0.1, (clean, free)
    assert injected < 0.85 * free, (injected, free)
