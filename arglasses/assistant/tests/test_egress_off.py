"""Offline honesty and the egress-off report (cycles/c003/rule-review/P6.md rules 2-3; owner item tests (a)-(e)).

Rule 3: in each design `ai.offline_capable` must equal "the off-site set is empty". The off-site set is computed by
assistant/sim/egress.py from the design's own leaves: the vlm-path channels when a latency.vlm leaf has "cloud" in its
key or cites a data/software-platforms.yaml cloud-API record, and voice when an audio leaf cites one.
Test (a) reads the committed params files, so a design change that breaks the rule turns it red.
"""
import copy
import json
import os
import subprocess
import sys

import numpy as np
import pytest

from assistant.procedure import load_all
from assistant.sim import egress
from assistant.sim.egress import (CLOUD_RECORD, KEYS, offline_flag_check, offsite, on_site_assumptions, tier_report,
                                  vlm_channels, without)
from assistant.sim.perception import Perception
from assistant.sim.trace import make_trace
from calc.params import ROOT, Params, _walk, load_params, load_requirements

TIERS = ("lofi", "hifi")
HAIKU = "data/software-platforms.yaml#anthropic-claude-haiku-5-5"


def _snapshot():
    return {p.name: p.stat().st_mtime_ns for p in (ROOT / "eval").glob("*") if p.is_file()}


@pytest.fixture(scope="module", autouse=True)
def _eval_untouched():
    """(e) Nothing in this module writes eval/."""
    before = _snapshot()
    yield
    assert _snapshot() == before, "a test in test_egress_off.py wrote into eval/"


@pytest.fixture(autouse=True)
def _simulate_never_writes(monkeypatch):
    """(e) Every in-process simulator call from egress.py is write=False."""
    real = egress.simulate

    def guarded(*a, **kw):
        assert kw.get("write") is False, "egress.py called simulate without write=False"
        return real(*a, **kw)

    monkeypatch.setattr(egress, "simulate", guarded)


def _copy(params: Params, edit) -> Params:
    raw = copy.deepcopy(params.raw)
    edit(raw)
    leaves = {}
    _walk(raw, "", leaves)
    return Params(params.tier, raw, leaves)


def _set_offline(flag: bool):
    def edit(raw):
        raw.setdefault("ai", {})["offline_capable"] = {"v": flag, "src": "test copy"}
    return edit


# ---------------------------------------------------------------- (a)
@pytest.mark.parametrize("tier", TIERS)
def test_committed_designs_keep_offline_capable_honest(tier):
    ok, msg = offline_flag_check(load_params(tier))
    assert ok, msg


# ---------------------------------------------------------------- (b)
def test_lofi_copy_declaring_offline_fails():
    lofi = load_params("lofi")
    assert offsite(lofi)["channels"], "precondition: LoFi as committed routes a channel off-site"
    ok, msg = offline_flag_check(_copy(lofi, _set_offline(True)))
    assert not ok and "inconsistent" in msg


def test_hifi_copy_declaring_online_fails():
    """The rule binds both ways: a design with no off-site channel may not declare itself online-only."""
    hifi = load_params("hifi")
    assert not offsite(hifi)["channels"]
    ok, _ = offline_flag_check(_copy(hifi, _set_offline(False)))
    assert not ok


# ---------------------------------------------------------------- (c)
STAND_IN = {"v": 3203, "src": f"derived: test stand-in for a cloud VLM round trip ({HAIKU} latency_ms is null)"}


def _lofi_with_cloud_leaf() -> Params:
    """LoFi as committed, with a latency.vlm.cloud_roundtrip leaf citing Haiku 5.5 and offline_capable false: the
    committed leaf when it still cites Haiku, otherwise a stand-in. (c) tests the rule, not the committed leaf's name or
    vendor, so a LoFi revision that renames the leaf or changes model does not turn it red; (a) and (b) track the files."""
    lofi = load_params("lofi")
    leaf = ((lofi.raw.get("latency") or {}).get("vlm") or {}).get("cloud_roundtrip")
    keep = isinstance(leaf, dict) and HAIKU in str(leaf.get("src", ""))

    def edit(raw):
        if not keep:
            raw.setdefault("latency", {}).setdefault("vlm", {})["cloud_roundtrip"] = dict(STAND_IN)
        raw.setdefault("ai", {})["offline_capable"] = {"v": False, "src": "test copy"}
    return _copy(lofi, edit)


def _rename_cloud_leaf(src: str | None, extra: dict | None = None):
    """cloud_roundtrip renamed to a neutral key. Every other latency.vlm leaf that is off-site evidence is dropped, so
    the renamed leaf alone decides. src None keeps the leaf's src; extra adds keys to the leaf dict."""
    def edit(raw):
        vlm = raw["latency"]["vlm"]
        leaf = vlm.pop("cloud_roundtrip")
        for k in [k for k, v in vlm.items() if "cloud" in k.lower()
                  or (isinstance(v, dict) and CLOUD_RECORD.search(str(v.get("src", ""))))]:
            vlm.pop(k)
        leaf = dict(leaf) if isinstance(leaf, dict) else {"v": leaf}
        if src is not None:
            leaf["src"] = src
        leaf.update(extra or {})
        vlm["remote_roundtrip"] = leaf
    return edit


def test_renamed_cloud_roundtrip_citing_haiku_stays_offsite():
    base = _lofi_with_cloud_leaf()
    want = vlm_channels(base)
    assert want and offsite(base)["channels"] == want
    for src in (None, f"derived: renamed in a test; latency proxy ({HAIKU} latency_ms is null)"):
        renamed = _copy(base, _rename_cloud_leaf(src))
        assert "remote_roundtrip" in renamed.subtree("latency.vlm")
        assert not any("cloud" in k for k in renamed.subtree("latency.vlm"))
        off = offsite(renamed)
        assert off["channels"] == want, off
        assert any("anthropic-claude-haiku-5-5" in w for e in off["evidence"] for w in e["why"])
        assert not offline_flag_check(_copy(renamed, _set_offline(True)))[0]


def test_renamed_leaf_without_a_cloud_citation_is_not_offsite():
    """Control for (c): with neither the key nor the citation, the leaf no longer marks the path off-site."""
    off = offsite(_copy(_lofi_with_cloud_leaf(), _rename_cloud_leaf("ASSUMED: test leaf with no citation")))
    assert "step" not in off["channels"] and "count" not in off["channels"] and "detail" not in off["channels"]


def test_an_extra_key_on_the_leaf_cannot_hide_its_cloud_citation():
    """A {v, src} dict with a non-schema key is walked as children (calc.params._walk): its citation sits in the value
    of a `.src` leaf whose own src is None, while the simulator still sums its `.v`. It must stay off-site."""
    base = _lofi_with_cloud_leaf()
    p = _copy(base, _rename_cloud_leaf(None, extra={"seen": "2026-12-04"}))
    vlm = p.subtree("latency.vlm")
    assert "remote_roundtrip.src" in vlm and vlm["remote_roundtrip.src"].src is None
    assert vlm["remote_roundtrip.v"].v == base.raw["latency"]["vlm"]["cloud_roundtrip"]["v"]
    assert offsite(p)["channels"] == vlm_channels(base)
    assert not offline_flag_check(_copy(p, _set_offline(True)))[0]


@pytest.mark.parametrize("ref", ["data/software-platforms.yaml#google-gemini-3-8-live",
                                 "data/software-platforms.yaml#openai-gpt-realtime-2-1-mini",
                                 "data/software-platforms.yaml#anthropic-claude-sonnet-5-5.latency_ms"])
def test_every_cloud_api_prefix_is_matched(ref):
    assert CLOUD_RECORD.search(f"derived: x ({ref})")


def test_on_prem_records_are_not_cloud():
    for ref in ("data/software-platforms.yaml#nvidia-tensorrt-edge-llm", "data/software-platforms.yaml#ggml-llama-cpp",
                "data/hifi-parts.yaml#tensorrt-edge-llm-orin-nx-qwen3-vl-4b.vit_ms"):
        assert not CLOUD_RECORD.search(ref)


def test_voice_is_offsite_when_an_audio_leaf_cites_a_cloud_record():
    hifi = load_params("hifi")

    def edit(raw):
        raw["audio"]["asr_engine_ms"] = {"v": 300, "src": "data/software-platforms.yaml#openai-gpt-realtime-2-1"}
    off = offsite(_copy(hifi, edit))
    assert off["channels"] == ["voice"]
    assert not offline_flag_check(_copy(hifi, edit))[0]


def test_step_on_the_fast_path_is_not_a_vlm_channel():
    lofi = load_params("lofi")

    def fast(raw):
        raw["ai"]["channels"]["step"]["path"] = "fast"
    assert "step" in vlm_channels(lofi)
    assert vlm_channels(_copy(lofi, fast)) == sorted(set(vlm_channels(lofi)) - {"step"})


def test_vlm_channel_set_matches_the_simulator():
    """Drift guard: with a huge latency.vlm leaf, only the channels egress.py calls vlm-path are delayed."""
    huge = 1e9

    def slow_vlm(raw):
        raw["latency"]["vlm"]["test_delay"] = {"v": huge, "src": "test"}
    for tier in TIERS:
        base = load_params(tier)
        p = _copy(base, slow_vlm)
        ref = load_requirements()["reference"]
        late = set()
        for proc in load_all():
            rng = np.random.default_rng(3)
            tr = make_trace(proc, rng, [])
            for o in Perception(p, ref, proc, rng).observe(tr):
                if o.t > huge / 1000 / 2:
                    late.add(o.channel)
        allowed = set(vlm_channels(base)) | ({"step-fp"} if "step" in vlm_channels(base) else set())
        assert late <= allowed, (tier, late, allowed)
        assert {"count", "detail"} & set(vlm_channels(base)) <= late


def test_on_site_assumptions_name_an_unnamed_speech_recogniser():
    hifi = load_params("hifi")

    def unnamed(raw):
        raw["audio"] = {"asr_noise_dba": {"v": 70, "src": "ASSUMED: test leaf naming no recogniser"}}

    def named(raw):
        raw["audio"] = {"asr_engine_ms": {"v": 300, "src": "data/software-platforms.yaml#ggml-llama-cpp"}}
    a = on_site_assumptions(_copy(hifi, unnamed))
    assert any(x.startswith("voice counts as on-site") for x in a), a
    assert any("rule 2 marks a channel off-site only from" in x for x in a)
    b = on_site_assumptions(_copy(hifi, named))
    assert any(x == "voice is on-site: its audio.* leaves cite ggml-llama-cpp" for x in b), b
    assert not any(x.startswith("voice counts as on-site") for x in b)


def test_what_if_is_labelled_and_only_on_request():
    base = _lofi_with_cloud_leaf()
    off = offsite(base)["channels"]
    plain = tier_report("lofi", runs=3, seed=7, params=base)
    assert "what_if" not in plain
    assert "what_if" not in tier_report("lofi", runs=3, seed=7, params=base, also_offsite=("no_such_channel",))
    r = tier_report("lofi", runs=3, seed=7, params=base, also_offsite=("voice",))
    w = r["what_if"]
    assert w["also_offsite"] == ["voice"] and w["channels_removed"] == sorted(set(off) | {"voice"})
    assert "not P6.md rule 2" in w["note"] and set(w["values"]) == set(KEYS)
    assert r["egress_off"] == plain["egress_off"] and r["off_site_channels"] == off  # the rule-2 values are unchanged


# ---------------------------------------------------------------- (d)
def test_hifi_offsite_empty_and_egress_off_equals_as_designed():
    hifi = load_params("hifi")
    assert offsite(hifi) == {"channels": [], "evidence": []}
    r = tier_report("hifi", runs=5, seed=7)
    assert r["off_site_channels"] == [] and r["consistent"]
    assert r["egress_off"] == r["as_designed"]
    assert all(r["delta"][k] == 0 for k in KEYS)


def test_lofi_egress_off_removes_only_the_offsite_channels():
    lofi = load_params("lofi")
    off = offsite(lofi)["channels"]
    q = without(lofi, off)
    assert not set(off) & set(q.raw["ai"]["channels"])
    assert set(q.raw["ai"]["channels"]) == set(lofi.raw["ai"]["channels"]) - set(off)
    assert "step" in lofi.raw["ai"]["channels"], "without() must not touch the loaded params"
    r = tier_report("lofi", runs=5, seed=7)
    assert r["off_site_channels"] == off and set(r["as_designed"]) == set(KEYS) == set(r["egress_off"])


# ---------------------------------------------------------------- (e)
def test_cli_writes_only_the_private_out_dir(tmp_path):
    before = _snapshot()
    env = dict(os.environ, ARGLASSES_OUT=str(tmp_path))
    subprocess.run([sys.executable, "-m", "assistant.sim.egress", "--runs", "2"], cwd=ROOT, env=env, check=True,
                   capture_output=True)
    rep = json.loads((tmp_path / "egress_off.json").read_text())
    assert rep["runs"] == 2 and rep["seed"] == 7
    assert rep["step_tag"] == "live"  # simulate's default since the cycle-4 P4b 6 switch (run.STEP_TAG)
    for t in TIERS:
        assert set(rep[t]["as_designed"]) == set(KEYS) and rep[t]["consistent"]
        assert isinstance(rep[t]["on_site_assumptions"], list) and "what_if" not in rep[t]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["egress_off.json"]
    assert _snapshot() == before, "the egress CLI wrote into eval/"
