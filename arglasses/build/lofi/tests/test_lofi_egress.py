"""Rule review P34 clause (a) (cycles/c005/rule-review/P34.md): the default-deny egress gate of the LoFi live loop
(build/lofi/live/egress.py), tests (a)(1)-(6), plus the no-model-id rule of the lofi-live-loop item.

(1) egress off, also with no key: a live-loop run on recorded frames opens no non-loopback socket (connect and name
    lookups patched to fail the test; the strict runs refuse every inet socket, loopback included).
(2) egress on: only allow-listed hosts (empty by default); one <session>.vlm.jsonl line per request with t, host,
    bytes, payload kind and check channel; DRYRUN first when a test, mock or replay writes it.
(3) mutation: a default of true, or a cloud client built outside the gate, turns a test red.
(4) a static list of every build/lofi/ module that imports a network library; a new one fails unless it is the gate.
(5) with the default config the screen token reads NO CLOUD and names step, zone, count and detail.
(6) every YAML under build/lofi/ that sets egress_enabled sets it false.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest
import yaml

LOFI = Path(__file__).resolve().parents[1]
FIX = LOFI / "tests" / "fixtures_live"
for _p in (str(LOFI), str(LOFI / "runtime"), str(FIX)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import live  # noqa: E402,F401
from live import config as live_config  # noqa: E402
from live import egress  # noqa: E402
from live import loop as live_loop  # noqa: E402
from live.claude_client import ClaudeChecker  # noqa: E402
from live.egress import EgressDenied, EgressGate, GatedClient  # noqa: E402
from live.ocr import RecordedOcr  # noqa: E402

from fakes import API_HOST, FAKE_MODEL, FakeAnthropic, SocketGuard  # noqa: E402
from lofi_dryrun_io import DRYRUN, read_jsonl  # noqa: E402

EXAMPLE = LOFI / "live" / "config.example.yaml"
NO_CLOUD = "NO CLOUD: step zone count detail"

# (4) every module under build/lofi/ (tests excluded) that imports a network library, and why it may
NETWORK_MODULES = {
    "runtime/lofi_g2_gateway.py": "urllib HTTP client to the loopback men-g2-ble-gateway (never a proxy)",
    "runtime/lofi_mock_gateway.py": "http.server on 127.0.0.1, the in-process mock gateway",
    "measure/lofi_measure_ws.py": "socket, the loopback gateway WebSocket for measurements",
    "runtime/lofi_health.py": "socket, AF_UNIX datagram to systemd's notify socket only (sd_notify)",
    "live/egress.py": "THE GATE: the only module that may build an off-site client (anthropic SDK)",
}
NET_LIBS = ("socket", "ssl", "http", "urllib.request", "urllib.error", "urllib3", "requests", "httpx", "aiohttp",
            "websocket", "websockets", "anthropic", "openai", "smtplib", "ftplib", "telnetlib", "socketserver",
            "xmlrpc", "paho", "grpc", "pycurl", "google.genai")
MODEL_ID = re.compile(r"claude-(opus|sonnet|haiku|fable|mythos|instant)-\d", re.IGNORECASE)


@pytest.fixture(autouse=True)
def socket_guard(monkeypatch):
    g = SocketGuard().install(monkeypatch)
    for k in ("ARGLASSES_CLAUDE_MODEL", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"):
        monkeypatch.delenv(k, raising=False)
    yield g
    assert not g.violations, f"a test opened a non-loopback socket: {g.violations}"


def recorded_cfg(path=None, **over) -> dict:
    base = {"camera": {"backend": "recorded", "frames": str(FIX)}, "inputs": str(FIX / "inputs.jsonl"),
            "ocr": {"recorded": str(FIX / "ocr_recorded.json")}, "session": "egress"}
    return live_config.load(path, live_config.merge(base, over))


def wl2():
    from assistant.procedure import load_all
    return next(p for p in load_all() if p.id == "WL-2")


# ------------------------------------------------------------------------------------------------- (1)
def test_1_egress_off_opens_no_socket(tmp_path, monkeypatch):
    strict = SocketGuard(strict=True).install(monkeypatch)  # no inet socket at all, loopback included
    s = live_loop.run_live(recorded_cfg(), tmp_path, backend=live_loop.MemoryBackend())
    assert s["cloud"]["enabled"] is False and s["cloud"]["off_reason"] == "egress off"
    assert s["cloud"]["calls"] == 0 and s["cloud"]["requests_logged"] == 0
    assert not strict.violations and not [a for a in strict.attempts if a[0] != getattr(__import__("socket"),
                                                                                       "AF_UNIX", None)]
    assert s["alerts"] >= 2  # the on-site OCR path still catches


def test_1_key_absent_opens_no_socket_and_builds_no_client(tmp_path, monkeypatch):
    import builtins
    real = builtins.__import__
    imported = []

    def watch(name, *a, **k):
        if name == "anthropic":
            imported.append(name)
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", watch)
    strict = SocketGuard(strict=True).install(monkeypatch)
    g = EgressGate(True, [API_HOST])
    with pytest.raises(EgressDenied, match="no API key"):
        g.anthropic_client(10.0, 1, env={})
    c = recorded_cfg(egress_enabled=True, egress_allow_hosts=[API_HOST], cloud={"model": FAKE_MODEL})
    s = live_loop.run_live(c, tmp_path, backend=live_loop.MemoryBackend(), env={})
    assert s["cloud"]["enabled"] is False and s["cloud"]["off_reason"] == "no API key"
    assert imported == [] and not strict.violations


def test_1_off_gate_refuses_every_client():
    for gate in (EgressGate(), EgressGate(False, [API_HOST])):
        with pytest.raises(EgressDenied, match="egress off"):
            gate.wrap(FakeAnthropic())
        with pytest.raises(EgressDenied, match="egress off"):
            gate.anthropic_client(10.0, 1, env={"ANTHROPIC_API_KEY": "sk-test-not-a-key"})


# ------------------------------------------------------------------------------------------------- (2)
def test_2_only_allow_listed_hosts():
    assert EgressGate(True).allow_hosts == ()  # empty by default
    with pytest.raises(EgressDenied, match="not allow-listed"):
        EgressGate(True).wrap(FakeAnthropic(), API_HOST)
    with pytest.raises(EgressDenied, match="not allow-listed"):
        EgressGate(True, ["other.example"]).anthropic_client(10.0, 1, env={"ANTHROPIC_API_KEY": "x"})
    with pytest.raises(EgressDenied, match="not allow-listed"):  # a base URL off the list is refused too
        EgressGate(True, [API_HOST]).anthropic_client(10.0, 1, env={"ANTHROPIC_API_KEY": "x",
                                                                     "ANTHROPIC_BASE_URL": "https://relay.example"})
    with pytest.raises(ValueError):
        EgressGate(True, ["*.anthropic.com"])
    gc = EgressGate(True, [API_HOST]).wrap(FakeAnthropic())
    assert isinstance(gc, GatedClient) and gc.host == API_HOST


def test_2_gate_rechecks_every_request():
    g = EgressGate(True, [API_HOST])
    fake = FakeAnthropic()
    gc = g.wrap(fake)
    gc.create(payload="text", channel="step", model=FAKE_MODEL, max_tokens=8, messages=[])
    g.enabled = False  # egress turned off mid-run: the next request is refused before it is sent
    with pytest.raises(EgressDenied):
        gc.create(payload="text", channel="step", model=FAKE_MODEL, max_tokens=8, messages=[])
    assert len(fake.calls) == 1 and g.requests == 1 and g.denied == 1
    with pytest.raises(ValueError):
        EgressGate(True, [API_HOST]).log_request(API_HOST, 1, "video", "step")


def test_2_one_vlm_line_per_request(tmp_path):
    fake = FakeAnthropic()
    c = recorded_cfg(egress_enabled=True, egress_allow_hosts=[API_HOST], cloud={"model": FAKE_MODEL})
    s = live_loop.run_live(c, tmp_path, client=fake)
    lines = (tmp_path / "egress.vlm.jsonl").read_text(encoding="utf-8").splitlines()
    assert lines[0] == DRYRUN
    recs = read_jsonl(tmp_path / "egress.vlm.jsonl")
    assert len(recs) == len(fake.calls) == s["cloud"]["calls"] > 0
    for r, call in zip(recs, fake.calls):
        assert set(r) >= {"t", "host", "bytes", "payload", "channel"}
        assert r["host"] == API_HOST and r["payload"] in ("frame", "crop") and r["bytes"] > 1000
        assert r["channel"] == "+".join(call["output_config"]["format"]["schema"]["required"])
    assert [r["t"] for r in recs] == sorted(r["t"] for r in recs)


# ------------------------------------------------------------------------------------------------- (3)
def test_3_defaults_are_off():
    assert egress.DEFAULT_ENABLED is False and egress.DEFAULT_ALLOW_HOSTS == ()
    assert EgressGate().enabled is False and EgressGate().allow_hosts == ()
    assert live_config.DEFAULTS["egress_enabled"] is False and live_config.DEFAULTS["egress_allow_hosts"] == []
    assert live_config.load(None)["egress_enabled"] is False
    assert EgressGate.from_config({}).enabled is False
    for truthy_text in ("true", "yes", "1", 1):
        assert EgressGate(truthy_text, [API_HOST]).enabled is False  # only a real true turns egress on
    ch = ClaudeChecker.from_config(live_config.load(EXAMPLE), wl2(), EgressGate.from_config(live_config.load(EXAMPLE)))
    assert not ch.enabled and ch.off_reason == "egress off"


def test_3_client_built_outside_the_gate_is_refused():
    with pytest.raises(TypeError):
        ClaudeChecker(live_config.load(None), wl2(), FakeAnthropic(), FAKE_MODEL)
    with pytest.raises(TypeError):
        GatedClient(EgressGate(True, [API_HOST]), FakeAnthropic(), API_HOST)
    with pytest.raises(TypeError):
        GatedClient(EgressGate(True, [API_HOST]), FakeAnthropic(), API_HOST, object())


def _py_files():
    for p in sorted(LOFI.rglob("*.py")):
        rel = p.relative_to(LOFI).as_posix()
        if rel.startswith("tests/") or "__pycache__" in rel:
            continue
        yield rel, p


def _imports(tree) -> set[str]:
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            names.add(n.module)
            names |= {f"{n.module}.{a.name}" for a in n.names}
    return names


def _is_net(name: str) -> bool:
    return any(name == lib or name.startswith(lib + ".") for lib in NET_LIBS)


def test_3_only_the_gate_imports_the_sdk_or_calls_messages_create():
    for rel, p in _py_files():
        tree = ast.parse(p.read_text(encoding="utf-8"))
        sdk = {n for n in _imports(tree) if n == "anthropic" or n.startswith("anthropic.")}
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "create"
                 and isinstance(n.value, ast.Attribute) and n.value.attr == "messages"]
        if rel != "live/egress.py":
            assert not sdk, f"{rel} imports the anthropic SDK outside the egress gate"
            assert not calls, f"{rel} calls messages.create outside the egress gate"


# ------------------------------------------------------------------------------------------------- (4)
def test_4_network_imports_are_listed():
    found = {}
    for rel, p in _py_files():
        net = sorted(n for n in _imports(ast.parse(p.read_text(encoding="utf-8"))) if _is_net(n))
        if net:
            found[rel] = net
    new = sorted(set(found) - set(NETWORK_MODULES))
    assert not new, (f"modules under build/lofi/ import a network library and are not listed: "
                     f"{ {k: found[k] for k in new} }; build off-site senders through live/egress.py")
    gone = sorted(set(NETWORK_MODULES) - set(found))
    assert not gone, f"listed modules no longer import a network library (update NETWORK_MODULES): {gone}"
    assert "live/egress.py" in found and all(not k.startswith("live/") or k == "live/egress.py" for k in found)


# ------------------------------------------------------------------------------------------------- (5)
def test_5_default_config_screen_reads_no_cloud(tmp_path):
    cfg = recorded_cfg(EXAMPLE, gateway={"backend": "mock"})
    assert cfg["egress_enabled"] is False
    s = live_loop.run_live(cfg, tmp_path)
    posts = [r for r in read_jsonl(tmp_path / "mock_gateway.jsonl") if r.get("method") == "POST"]
    texts = [str((r.get("body") or {}).get("text", "")) if isinstance(r.get("body"), dict) else "" for r in posts]
    cues = [r for r in read_jsonl(tmp_path / "cues.jsonl") if r.get("kind") in ("status", "alert")]
    assert cues, "no screen was posted"
    first = cues[0]["text"].split("\n")[0]
    assert first.startswith(NO_CLOUD), first
    for word in ("step", "zone", "count", "detail"):
        assert word in first
    assert any(t.startswith(NO_CLOUD) for t in texts) or all(c["text"].startswith(NO_CLOUD) for c in cues)
    status = [e for e in read_jsonl(tmp_path / "events.jsonl") if e.get("event") == "status"]
    assert status and status[0]["token"] == NO_CLOUD


# ------------------------------------------------------------------------------------------------- (6)
def _sets_egress(obj) -> list:
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "egress_enabled":
                out.append(v)
            out += _sets_egress(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _sets_egress(v)
    return out


def test_6_every_yaml_under_build_lofi_keeps_egress_off():
    seen = 0
    for p in sorted(list(LOFI.rglob("*.yaml")) + list(LOFI.rglob("*.yml"))):
        text = p.read_text(encoding="utf-8")
        if "egress_enabled" not in text:
            continue
        vals = []
        for doc in yaml.safe_load_all(text):
            vals += _sets_egress(doc)
        seen += len(vals)
        assert all(v is False for v in vals), f"{p.relative_to(LOFI)} sets egress_enabled to {vals}"
    assert seen >= 1  # the example config sets it


# ------------------------------------------------------------------------------------------------- model ids
def test_no_model_id_under_build_lofi():
    hits = []
    for p in sorted(LOFI.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix in (".png", ".pyc"):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        hits += [f"{p.relative_to(LOFI)}:{i}" for i, ln in enumerate(text.splitlines(), 1) if MODEL_ID.search(ln)]
    assert not hits, f"a Claude model id string is in the repository: {hits}"
    assert live_config.load(EXAMPLE)["cloud"]["model"] == live_config.MODEL_PLACEHOLDER
