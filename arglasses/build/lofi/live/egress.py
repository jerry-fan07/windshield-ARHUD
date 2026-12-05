"""Default-deny egress gate for every off-site sender of the LoFi live loop (rule review P34 clause (a)).

The LoFi unit sends camera images to a cloud model only for the step, zone, count and detail checks
(designs/lofi/design.md:76). Whether anything leaves the site at all is the site's decision (P6). This module is the
one place in build/lofi/ that may build an off-site client, and the only module of the live package that imports a
network library (build/lofi/tests/test_lofi_egress.py checks both with ast):

- EgressGate(enabled=False, allow_hosts=()) is off by default. Off, it builds nothing and lets nothing through.
- On, it lets a request through only to a host on its allow-list, which is empty by default: a site must name each
  host (exact hostnames; no wildcard).
- anthropic_client() builds the SDK client only when the gate is on, the API host is allow-listed and a key exists
  (ANTHROPIC_API_KEY or ANTHROPIC_AUTH_TOKEN in the environment, or the config's api_key_file). Otherwise it raises
  EgressDenied naming the reason, before the SDK is imported, so no socket is opened.
- wrap(client) puts an injected client (a test's fake, or an SDK client built elsewhere by the site) behind the same
  checks. GatedClient can be built only by the gate (a module-private key), and ClaudeChecker accepts nothing else.
- Every request is logged before it is sent: one line per request in <session>.vlm.jsonl with the engine time t, the
  host, the request bytes, the payload kind (frame, crop, audio or text) and the check channel. A test, mock or
  replay writes DRYRUN as the file's first line (CYCLE.md "Dry runs are not measurements").

The gate does not retry or time out by itself: the SDK client carries the timeout and the bounded retries
(claude_client.py), and the gate re-checks the switch and the host on every request, so turning egress off mid-run
stops the next request.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_API_BASE = "https://api.anthropic.com"  # the SDK's default base URL (ANTHROPIC_BASE_URL overrides it)
PAYLOADS = ("frame", "crop", "audio", "text")
KEY_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
DEFAULT_ENABLED = False  # P34(a): default-deny; a test turns red if this is ever true
DEFAULT_ALLOW_HOSTS: tuple[str, ...] = ()  # P34(a): empty by default

_GATE_KEY = object()  # only EgressGate holds it, so only the gate builds a GatedClient


class EgressDenied(RuntimeError):
    """The gate refused: egress off, host not allow-listed, no key, or the SDK is not installed."""


def host_of(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def api_base(env=None) -> str:
    env = os.environ if env is None else env
    return env.get("ANTHROPIC_BASE_URL") or DEFAULT_API_BASE


def _as_bool(v) -> bool:
    """Only a real true turns egress on: a YAML 'true' or True. Strings such as 'false' or 'no' stay off."""
    return v is True


class EgressGate:
    def __init__(self, enabled: bool = DEFAULT_ENABLED, allow_hosts=DEFAULT_ALLOW_HOSTS, log_path=None,
                 dryrun: bool = True, clock=None, session: str = "session"):
        self.enabled = _as_bool(enabled)
        hosts = []
        for h in allow_hosts or ():
            h = str(h).strip().lower()
            if not h or "*" in h or "/" in h or ":" in h:
                raise ValueError(f"egress_allow_hosts takes exact hostnames only, not {h!r}")
            hosts.append(h)
        self.allow_hosts = tuple(hosts)
        self.session = session
        self.dryrun = bool(dryrun)
        self.clock = clock or time.monotonic
        self.requests = 0
        self.denied = 0
        self._lock = threading.Lock()
        self._log = None
        self.log_path = Path(log_path) if log_path else None
        if self.log_path is not None:
            from lofi_dryrun_io import LineWriter
            self._log = LineWriter(self.log_path, dryrun=self.dryrun)

    @classmethod
    def from_config(cls, cfg: dict, out_dir=None, session: str = "session", dryrun: bool = True, clock=None):
        """egress_enabled and egress_allow_hosts from the run config; the log goes to <out_dir>/<session>.vlm.jsonl."""
        log = Path(out_dir) / f"{session}.vlm.jsonl" if out_dir else None
        return cls(cfg.get("egress_enabled", DEFAULT_ENABLED), cfg.get("egress_allow_hosts") or (), log, dryrun,
                   clock, session)

    # ---- decisions
    def allows(self, host: str) -> bool:
        return self.enabled and str(host).lower() in self.allow_hosts

    def check(self, host: str) -> None:
        if not self.enabled:
            raise EgressDenied("egress off")
        if str(host).lower() not in self.allow_hosts:
            raise EgressDenied(f"host {host} not allow-listed")

    def status(self, host: str | None = None) -> tuple[bool, str]:
        host = host or host_of(api_base())
        try:
            self.check(host)
        except EgressDenied as e:
            return False, str(e)
        return True, f"egress on to {host}"

    # ---- clients
    def wrap(self, client, host: str | None = None) -> "GatedClient":
        """Put an already built client behind the gate. Raises EgressDenied if the gate would refuse its host."""
        host = (host or host_of(api_base())).lower()
        self.check(host)
        return GatedClient(self, client, host, _GATE_KEY)

    def anthropic_client(self, timeout_s: float, max_retries: int, api_key_file=None, env=None) -> "GatedClient":
        """The SDK client, built only after every check passes (module docstring). Raises EgressDenied otherwise."""
        env = os.environ if env is None else env
        base = api_base(env)
        host = host_of(base)
        self.check(host)
        key = None
        if not any(env.get(k) for k in KEY_ENV):
            if api_key_file:
                p = Path(os.path.expanduser(str(api_key_file)))
                if p.is_file():
                    key = p.read_text(encoding="utf-8").strip() or None
            if key is None:
                raise EgressDenied("no API key")
        try:
            import anthropic  # lazy: only an enabled, allow-listed, keyed gate gets here
        except ImportError as e:
            raise EgressDenied(f"anthropic SDK not installed ({e})") from e
        kw = {"timeout": float(timeout_s), "max_retries": int(max_retries)}
        if key is not None:
            kw["api_key"] = key
        if env.get("ANTHROPIC_BASE_URL"):
            kw["base_url"] = base
        return GatedClient(self, anthropic.Anthropic(**kw), host, _GATE_KEY)

    # ---- log
    def log_request(self, host: str, nbytes: int, payload: str, channel: str, extra: dict | None = None) -> dict:
        if payload not in PAYLOADS:
            raise ValueError(f"payload kind {payload!r}; one of {PAYLOADS}")
        rec = {"t": round(float(self.clock()), 3), "host": host, "bytes": int(nbytes), "payload": payload,
               "channel": channel, "session": self.session, **(extra or {})}
        with self._lock:
            self.requests += 1
            if self._log is not None:
                self._log.json(rec)
        return rec

    def close(self) -> None:
        if self._log is not None:
            self._log.close()


class GatedClient:
    """An off-site client behind the gate. create() re-checks the gate, logs one line, then sends."""

    def __init__(self, gate: EgressGate, inner, host: str, _key=None):
        if _key is not _GATE_KEY:
            raise TypeError("GatedClient is built only by EgressGate (wrap() or anthropic_client())")
        self.gate, self.inner, self.host = gate, inner, host

    def create(self, *, payload: str, channel: str, **kw):
        """messages.create on the inner client, after the gate check and the log line. Raises EgressDenied."""
        try:
            self.gate.check(self.host)
        except EgressDenied:
            with self.gate._lock:
                self.gate.denied += 1
            raise
        body = json.dumps(kw, default=str, separators=(",", ":"))
        self.gate.log_request(self.host, len(body.encode("utf-8")), payload, channel,
                              {"model": kw.get("model"), "max_tokens": kw.get("max_tokens")})
        return self.inner.messages.create(**kw)


ERROR_KINDS = ("timeout", "connection", "rate_limit", "overloaded", "server", "status", "denied", "other")


def classify_error(e: BaseException) -> str:
    """The kind of a failed call: the SDK's typed errors when the SDK is loaded, else the builtin ones."""
    if isinstance(e, EgressDenied):
        return "denied"
    sdk = sys.modules.get("anthropic")
    if sdk is not None:
        checks = (("APITimeoutError", "timeout"), ("APIConnectionError", "connection"),
                  ("RateLimitError", "rate_limit"), ("OverloadedError", "overloaded"),
                  ("InternalServerError", "server"), ("APIStatusError", "status"))
        for name, kind in checks:
            cls = getattr(sdk, name, None)
            if isinstance(cls, type) and isinstance(e, cls):
                return kind
    if isinstance(e, TimeoutError) or type(e).__name__ in ("APITimeoutError", "ReadTimeout", "ConnectTimeout"):
        return "timeout"
    if isinstance(e, (ConnectionError, OSError)) or type(e).__name__ == "APIConnectionError":
        return "connection"
    return "other"


def transport_error(kind: str) -> bool:
    """A failure of the link to the cloud, not of one check's answer: every cloud check is off until a call works."""
    return kind in ("timeout", "connection", "rate_limit", "overloaded", "server", "denied")
