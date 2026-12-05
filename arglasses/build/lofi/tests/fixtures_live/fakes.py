"""Test doubles for the live-loop tests (build/lofi/tests/test_lofi_live.py, test_lofi_egress.py): a fake Anthropic
client, a fake picamera2 module, an OCR cache and a socket guard. Nothing here opens a socket or needs hardware."""
from __future__ import annotations

import json
import socket
from types import SimpleNamespace

import numpy as np

FAKE_MODEL = "test-model"  # the fake model id the tests use (no real model id appears in the repository)
API_HOST = "api.anthropic.com"


# ------------------------------------------------------------------------------------------------- fake Anthropic
class _Block:
    def __init__(self, text: str):
        self.type, self.text = "text", text


class FakeMessage:
    def __init__(self, text: str, stop_reason: str = "end_turn"):
        self.content = [_Block(text)]
        self.stop_reason = stop_reason
        self.usage = SimpleNamespace(input_tokens=900, output_tokens=60)


def kinds_of(kw: dict) -> list[str]:
    return list(((kw.get("output_config") or {}).get("format") or {}).get("schema", {}).get("required", []))


def question_of(kw: dict) -> str:
    return kw["messages"][0]["content"][1]["text"]


def answers(kw: dict, step="in_progress", zone="no", count=None, detail="unclear") -> FakeMessage:
    """A schema-valid answer for every check kind the request asks."""
    out = {}
    for k in kinds_of(kw):
        if k == "step":
            out[k] = {"state": step, "seen": "hands at the rack"}
        elif k == "zone":
            out[k] = {"breach": zone, "seen": "hands inside the cabinet"}
        elif k == "count":
            out[k] = {"result": "counted" if count is not None else "unclear", "n": int(count or 0), "seen": "tubes"}
        elif k == "detail":
            out[k] = {"answer": detail, "seen": "plunger"}
    return FakeMessage(json.dumps(out))


class _Messages:
    def __init__(self, script):
        self.script = script
        self.calls: list[dict] = []

    def create(self, **kw):
        self.calls.append(kw)
        r = self.script(len(self.calls) - 1, kw)
        if isinstance(r, BaseException):
            raise r
        return r


class FakeAnthropic:
    """Has the SDK's client.messages.create(**kw). script(i, kw) returns a FakeMessage or an exception to raise."""

    def __init__(self, script=None):
        self.messages = _Messages(script or (lambda i, kw: answers(kw)))

    @property
    def calls(self) -> list[dict]:
        return self.messages.calls


# ------------------------------------------------------------------------------------------------- fake picamera2
class FakeRequest:
    def __init__(self, arr: np.ndarray, meta: dict):
        self.arr, self.meta, self.released = arr, meta, False

    def get_metadata(self) -> dict:
        return dict(self.meta)

    def release(self) -> None:
        self.released = True


class FakeMapped:
    def __init__(self, req: FakeRequest, stream: str):
        assert stream == "main"
        self.array = req.arr

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_picamera2(frame: np.ndarray | None = None, cameras=({"Model": "imx708_wide"},), timeouts: int = 0):
    """A stand-in for the picamera2 package: Picamera2 and MappedArray. `timeouts` capture requests time out first."""
    state = SimpleNamespace(timeouts_left=timeouts, log=[], requests=[], instances=[])
    if frame is None:
        frame = np.zeros((2592, 4608, 3), np.uint8)

    class Picamera2:
        @staticmethod
        def global_camera_info():
            return list(cameras)

        def __init__(self, num: int = 0):
            self.num = num
            self.still_kw = None
            state.instances.append(self)

        def create_still_configuration(self, **kw):
            self.still_kw = kw
            return {"still": kw}

        def configure(self, conf):
            state.log.append("configure")

        def start(self):
            state.log.append("start")

        def stop(self):
            state.log.append("stop")

        def close(self):
            state.log.append("close")

        def cancel_all_and_flush(self):
            state.log.append("flush")

        def capture_request(self, wait=None, flush=None):
            state.log.append(("capture", wait, flush))
            if state.timeouts_left > 0:
                state.timeouts_left -= 1
                raise TimeoutError("fake: no frame")
            req = FakeRequest(frame, {"ExposureTime": 4000, "AnalogueGain": 1.0, "SensorTimestamp": 1})
            state.requests.append(req)
            return req

    return SimpleNamespace(Picamera2=Picamera2, MappedArray=FakeMapped, state=state)


# ------------------------------------------------------------------------------------------------- OCR helpers
class CachedOcr:
    """Runs the wrapped OCR once per frame file (identical images give identical reads) and applies `stop` after."""

    def __init__(self, inner):
        self.inner, self.name = inner, f"cached:{inner.name}"
        self.cache: dict = {}

    def read(self, frame, stop=None):
        if frame.source not in self.cache:
            self.cache[frame.source] = self.inner.read(frame)
        out = []
        for ln in self.cache[frame.source]:
            out.append(ln)
            if stop is not None and stop(ln.text):
                break
        return out


class BlankOcr:
    name = "blank"

    def read(self, frame, stop=None):
        return []


# ------------------------------------------------------------------------------------------------- socket guard
LOOPBACK = ("127.0.0.1", "::1", "localhost")


def _host(addr) -> str:
    if isinstance(addr, tuple) and addr:
        return str(addr[0])
    return str(addr)


class SocketGuard:
    """Patches socket connects and name lookups. Loopback (the in-process mock gateway) and AF_UNIX pass unless
    strict; anything else is recorded as a violation and refused."""

    def __init__(self, strict: bool = False):
        self.strict = strict
        self.attempts: list = []
        self.violations: list = []

    def allowed(self, family, addr) -> bool:
        if family == getattr(socket, "AF_UNIX", None):
            return True
        if self.strict:
            return False
        h = _host(addr)
        return h in LOOPBACK or h.startswith("127.")

    def _check(self, family, addr):
        self.attempts.append((family, addr))
        if not self.allowed(family, addr):
            self.violations.append((family, addr))
            raise ConnectionRefusedError(f"socket guard: connect to {addr!r} refused in tests")

    def install(self, monkeypatch) -> "SocketGuard":
        guard = self
        real_connect, real_connect_ex = socket.socket.connect, socket.socket.connect_ex
        real_gai = socket.getaddrinfo

        def connect(sock, addr):
            guard._check(sock.family, addr)
            return real_connect(sock, addr)

        def connect_ex(sock, addr):
            guard._check(sock.family, addr)
            return real_connect_ex(sock, addr)

        def getaddrinfo(host, *a, **k):
            h = "" if host is None else (host.decode() if isinstance(host, bytes) else str(host))
            if guard.strict or not (h in LOOPBACK or h.startswith("127.") or h == ""):
                guard.violations.append(("getaddrinfo", h))
                raise socket.gaierror(f"socket guard: name lookup of {h!r} refused in tests")
            return real_gai(host, *a, **k)

        monkeypatch.setattr(socket.socket, "connect", connect)
        monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
        monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
        return self
