"""Cloud checks for the live loop: one image per call to a Claude model, answers mapped to untagged reads.

What goes to the cloud (designs/lofi/design.md:76 and section 2a): images only, and only for the step, zone, count and
detail checks. One call per poll, every cloud.poll_s (5 s, design.md section 2a): when a count or detail check is in
reach the call carries the sensor-resolution crop (at most 1000 x 1000 px) and skips the zone check; otherwise it
carries the full frame downscaled to 1000 x 563 px for the step and zone checks. The step check rides on every call.

Requests (the claude-api skill's Python SDK shape, read 2026-12-05): messages.create with a system prompt, one user
message holding the image block (base64 JPEG) first and the questions after it, and structured outputs
(output_config.format, type json_schema) with one schema per check kind combined into one object; per-request
timeout, and the SDK client's bounded retries (egress.EgressGate.anthropic_client: timeout, max_retries). thinking
and output_config.effort are passed only when the config sets them (what a model accepts differs by model). A
refusal or max_tokens stop is an unknown answer, never a guess. The model id comes only from the config or
ARGLASSES_CLAUDE_MODEL (config.model_id).

The client must be an egress.GatedClient (TypeError otherwise): the gate decides whether anything leaves, logs every
request and is off by default. With the gate off, no model id, no key or no SDK the checker is built disabled, and
its reason ('egress off', 'no model id', ...) is what the loop reports as the cloud channel's state, which turns
every cloud check off on the status line (NO CLOUD: step zone count detail).

Answers to reads (assistant/live/attribute.py Read kinds):
- detail ok / not_ok   -> Read('detail', {ok, what}, channel 'detail'); the question is the attributor's own
                          (detail_question()), so the answer is filed under the step it names; unclear -> nothing
- count counted, n     -> Read('count', {n}, channel 'count'); unclear -> nothing
- zone yes             -> Read('zone_breach', {}, channel 'zone'); no / unclear -> nothing
- step in_progress / done -> Obs step_seen for the asked step (channel 'step'): the design's step report, unconfirmed
                          evidence for the engine that never moves the position (design.md:1092, params
                          ai.policy.trust_sequence false); AttributedSource passes it through
- step done, with cloud.step_done_next on -> also Read('next', channel 'step') once k_confirm calls in a row said
                          done for the position still current (the attributor's vote count for one-vote channels).
                          Off by default: a cloud 'done' moving the position is not in the design (an open question)
Every string in an answer must pass assistant.guard.check, or that answer is dropped (logged); answers never reach the
display as text: the wearer sees only the engine's own templated alerts, which pass the guard in Alert.__post_init__.
"""
from __future__ import annotations

import base64
import json
import math
import time
from dataclasses import asdict, dataclass, field

import cv2
import numpy as np

from assistant import guard
from assistant.events import Obs
from assistant.live import Read

from . import config as live_config
from .egress import EgressDenied, EgressGate, GatedClient, classify_error, transport_error

CHECK_KINDS = ("step", "zone", "count", "detail")
TOKEN_PX = 28  # image tokens = ceil(w/28) x ceil(h/28): designs/lofi/design.md section 2a (756 tokens at 1000 x 563)

SYSTEM = ("You look at one image from a head-worn camera while a person carries out a written procedure. Answer only "
          "from what the image shows, and answer 'unclear' when it does not show enough. You report what you see: "
          "you never approve, sign off, release or certify anything, and you never judge airworthiness.")

_SEEN = {"type": "string", "description": "at most 15 words: what in the image the answer rests on"}
SCHEMAS = {
    "step": {"type": "object", "additionalProperties": False, "required": ["state", "seen"],
             "properties": {"state": {"type": "string", "enum": ["not_started", "in_progress", "done", "unclear"]},
                            "seen": _SEEN}},
    "zone": {"type": "object", "additionalProperties": False, "required": ["breach", "seen"],
             "properties": {"breach": {"type": "string", "enum": ["yes", "no", "unclear"]}, "seen": _SEEN}},
    "count": {"type": "object", "additionalProperties": False, "required": ["result", "n", "seen"],
              "properties": {"result": {"type": "string", "enum": ["counted", "unclear"]},
                             "n": {"type": "integer"}, "seen": _SEEN}},
    "detail": {"type": "object", "additionalProperties": False, "required": ["answer", "seen"],
               "properties": {"answer": {"type": "string", "enum": ["ok", "not_ok", "unclear"]}, "seen": _SEEN}},
}
ENUM_KEY = {"step": "state", "zone": "breach", "count": "result", "detail": "answer"}


def prompt(kind: str, proc, j: int | None, what: str | None = None) -> str:
    """The question for one check kind (one prompt per kind)."""
    n = len(proc.steps)
    name = proc.steps[j].name if j is not None else ""
    if kind == "step":
        return (f"step: Procedure step {j + 1} of {n} is \"{name}\". In this image, has this step not started, is it "
                f"in progress, or is it done?")
    if kind == "zone":
        return ("zone: Is an open vessel, or a hand, outside the aseptic work zone (the cabinet work area or sterile "
                "field) in this image? Answer yes, no or unclear.")
    if kind == "count":
        return (f"count: Step \"{name}\". Count the {what} visible in this image. Give the number, or unclear if they "
                f"cannot all be seen.")
    if kind == "detail":
        return f"detail: Step \"{name}\". Check: {what}. Is it done correctly in this image? Answer ok, not_ok or unclear."
    raise ValueError(f"unknown check kind {kind!r}")


def schema_for(kinds) -> dict:
    kinds = list(kinds)
    return {"type": "object", "additionalProperties": False, "required": kinds,
            "properties": {k: SCHEMAS[k] for k in kinds}}


def validate(kind: str, ans) -> str | None:
    """None if `ans` fits SCHEMAS[kind], else what is wrong."""
    s = SCHEMAS[kind]
    if not isinstance(ans, dict):
        return "not an object"
    extra = set(ans) - set(s["properties"])
    if extra:
        return f"unexpected keys {sorted(extra)}"
    for k in s["required"]:
        if k not in ans:
            return f"missing {k}"
    for k, spec in s["properties"].items():
        v = ans.get(k)
        if spec["type"] == "string" and not isinstance(v, str):
            return f"{k} not a string"
        if spec["type"] == "integer" and (not isinstance(v, int) or isinstance(v, bool)):
            return f"{k} not an integer"
        if "enum" in spec and v not in spec["enum"]:
            return f"{k}={v!r} not in {spec['enum']}"
    return None


def fit(img: np.ndarray, max_w: int, max_h: int) -> np.ndarray:
    """Downscale (INTER_AREA) to fit max_w x max_h, keeping the aspect ratio; never upscale."""
    h, w = img.shape[:2]
    s = min(max_w / w, max_h / h, 1.0)
    if s >= 1.0:
        return img
    return cv2.resize(img, (max(1, int(w * s + 0.5)), max(1, int(h * s + 0.5))), interpolation=cv2.INTER_AREA)


def image_tokens(w: int, h: int) -> int:
    return math.ceil(w / TOKEN_PX) * math.ceil(h / TOKEN_PX)


@dataclass
class CloudResult:
    t: float                          # engine time the call was asked at
    t_cap: float | None
    payload: str                      # 'frame' | 'crop'
    checks: list                      # [{kind, step, what}]
    ok: bool = False
    error_kind: str | None = None     # egress.ERROR_KINDS, or 'refusal' | 'max_tokens' | 'parse' | 'disabled'
    error: str = ""
    stop_reason: str | None = None
    answers: dict = field(default_factory=dict)
    dropped: dict = field(default_factory=dict)  # kind -> why the answer was not used
    image_px: tuple = ()
    image_tokens: int = 0
    jpeg_bytes: int = 0
    latency_s: float = 0.0
    usage: dict = field(default_factory=dict)

    @property
    def kinds(self) -> list[str]:
        return [c["kind"] for c in self.checks]

    def as_dict(self) -> dict:
        d = asdict(self)
        d["kinds"] = self.kinds
        return d


class ClaudeChecker:
    """The cloud checks (module docstring). Build it with from_config(); a disabled checker reports why."""

    def __init__(self, cfg: dict, proc, client: GatedClient | None, model: str | None, off_reason: str | None = None,
                 k_confirm: int = 2, max_jump: int = 3, health=None, clock=time.monotonic):
        if client is not None and not isinstance(client, GatedClient):
            raise TypeError("ClaudeChecker takes only an egress.GatedClient (build it with EgressGate.wrap or "
                            "EgressGate.anthropic_client); a client built outside the gate is refused")
        c = cfg.get("cloud") or {}
        self.proc, self.client, self.model = proc, client, model
        self.enabled = client is not None and model is not None and off_reason is None
        self.off_reason = None if self.enabled else (off_reason or ("no model id" if model is None else "no client"))
        self.poll_s = float(c.get("poll_s", 5.0))
        self.max_tokens = int(c.get("max_tokens", 1024))
        self.timeout_s = float(c.get("timeout_s", 10.0))
        self.jpeg_quality = int(c.get("jpeg_quality", 90))
        fw, fh = c.get("full_px", [1000, 563])
        self.full_px = (int(fw), int(fh))
        self.crop_max_px = int(c.get("crop_max_px", 1000))
        self.thinking, self.effort = c.get("thinking"), c.get("effort")
        self.step_done_next = bool(c.get("step_done_next", False))
        self.k_confirm, self.max_jump = int(k_confirm), int(max_jump)
        self.health = health
        self.clock = clock
        self._done = {"j": None, "n": 0}
        self.calls = 0
        self.failures = 0

    @classmethod
    def from_config(cls, cfg: dict, proc, gate: EgressGate, client=None, env=None, **kw) -> "ClaudeChecker":
        """Disabled with a reason unless the gate is on, a model id is set and a gated client can be built (or the
        injected `client` passes the gate)."""
        model = live_config.model_id(cfg, env)
        if not gate.enabled:
            return cls(cfg, proc, None, model, "egress off", **kw)
        if model is None:
            return cls(cfg, proc, None, None, "no model id", **kw)
        c = cfg.get("cloud") or {}
        try:
            gated = gate.wrap(client) if client is not None else gate.anthropic_client(
                c.get("timeout_s", 10.0), c.get("max_retries", 1), c.get("api_key_file"), env)
        except EgressDenied as e:
            return cls(cfg, proc, None, model, str(e), **kw)
        return cls(cfg, proc, gated, model, None, **kw)

    # ---- what to ask
    def plan(self, att) -> tuple[str, list[dict]]:
        """(payload, checks) for a poll now, from the attributor's position (module docstring)."""
        p, n, st = att.pos, len(self.proc.steps), self.proc.steps
        lo, hi = max(p - 1, 0), min(p + self.max_jump, n - 1)
        checks = []
        q = att.detail_question()
        if q is not None:
            j = next(i for i, s in enumerate(st) if s.id == q["step"])
            checks.append({"kind": "detail", "step": j, "what": q.get("what")})
        cands = [j for j in range(lo, hi + 1) if st[j].count and ("count", j) not in att.confirmed]
        if cands:
            j = min(cands, key=lambda j: (abs(j - p), j < p))
            checks.append({"kind": "count", "step": j, "what": str(st[j].count.get("what", "items"))})
        payload = "crop" if checks else "frame"
        if payload == "frame" and any(st[j].zone for j in range(lo, hi + 1)):
            checks.append({"kind": "zone", "step": None, "what": None})
        if att.started:
            checks.insert(0, {"kind": "step", "step": p, "what": None})
        return payload, checks

    def request(self, img: np.ndarray, payload: str, checks: list[dict]) -> tuple[dict, dict]:
        """(messages.create keyword arguments, image info). Downscales before encoding."""
        if payload == "crop":
            img = fit(img, self.crop_max_px, self.crop_max_px)
        else:
            img = fit(img, *self.full_px)
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])
        if not ok:
            raise ValueError("JPEG encoding failed")
        h, w = img.shape[:2]
        text = "Answer each check below in the JSON field named after it.\n\n" + "\n\n".join(
            prompt(c["kind"], self.proc, c["step"], c["what"]) for c in checks)
        kw = {"model": self.model, "max_tokens": self.max_tokens, "system": SYSTEM,
              "messages": [{"role": "user", "content": [
                  {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                               "data": base64.b64encode(buf.tobytes()).decode("ascii")}},
                  {"type": "text", "text": text}]}],
              "output_config": {"format": {"type": "json_schema", "schema": schema_for(c["kind"] for c in checks)}},
              "timeout": self.timeout_s}
        if self.effort is not None:
            kw["output_config"]["effort"] = self.effort
        if self.thinking is not None:
            kw["thinking"] = self.thinking
        return kw, {"image_px": (w, h), "image_tokens": image_tokens(w, h), "jpeg_bytes": int(buf.size)}

    def ask(self, img: np.ndarray, payload: str, checks: list[dict], t: float, t_cap: float | None) -> CloudResult:
        """One call. Never raises for a cloud failure: the result carries error_kind, and the health hook hears it."""
        res = CloudResult(t=t, t_cap=t_cap, payload=payload, checks=[dict(c) for c in checks])
        if not self.enabled:
            res.error_kind, res.error = "disabled", str(self.off_reason)
            return res
        if not checks:
            res.ok = True
            return res
        kw, info = self.request(img, payload, checks)
        res.image_px, res.image_tokens, res.jpeg_bytes = info["image_px"], info["image_tokens"], info["jpeg_bytes"]
        t0 = time.monotonic()
        self.calls += 1
        try:
            msg = self.client.create(payload=payload, channel="+".join(res.kinds), **kw)
        except Exception as e:  # noqa: BLE001 - a cloud failure must not stop the loop
            res.latency_s = time.monotonic() - t0
            res.error_kind, res.error = classify_error(e), f"{type(e).__name__}: {e}"
            return self._done_call(res)
        res.latency_s = time.monotonic() - t0
        res.stop_reason = getattr(msg, "stop_reason", None)
        u = getattr(msg, "usage", None)
        if u is not None:
            res.usage = {k: getattr(u, k) for k in ("input_tokens", "output_tokens") if hasattr(u, k)}
        if res.stop_reason in ("refusal", "max_tokens"):
            res.error_kind, res.error = res.stop_reason, f"stop_reason {res.stop_reason}"
            return self._done_call(res)
        try:
            text = next(b.text for b in msg.content if getattr(b, "type", None) == "text")
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("answer is not a JSON object")
        except (StopIteration, ValueError, TypeError, AttributeError) as e:
            res.error_kind, res.error = "parse", f"{type(e).__name__}: {e}"
            return self._done_call(res)
        for c in checks:
            k = c["kind"]
            why = validate(k, data.get(k))
            if why is None:
                bad = [v for v in data[k].values() if isinstance(v, str) and guard.check(v)]
                why = "guard" if bad else None
            if why is None:
                res.answers[k] = data[k]
            else:
                res.dropped[k] = why
        res.ok = True
        return self._done_call(res)

    def _done_call(self, res: CloudResult) -> CloudResult:
        if not res.ok:
            self.failures += 1
        if self.health is not None:
            if res.ok and not res.dropped:
                self.health.beat("cloud", True, "ok")
            elif res.ok:
                self.health.beat("cloud", False, f"{' '.join(sorted(res.dropped))}: answer dropped")
            elif transport_error(res.error_kind or ""):
                self.health.beat("cloud", False, f"{res.error_kind}: {res.error}")  # no check names: all off
            else:
                self.health.beat("cloud", False, f"{' '.join(res.kinds)}: {res.error_kind}")
        return res

    # ---- answers to reads
    def reads(self, res: CloudResult, att) -> list:
        """Reads (and step_seen Obs) from one result, at the result's time (module docstring)."""
        out: list = []
        t, tc = res.t, res.t_cap
        for c in res.checks:
            a = res.answers.get(c["kind"])
            if a is None:
                continue
            k = c["kind"]
            if k == "detail" and a["answer"] in ("ok", "not_ok"):
                out.append(Read(t, "detail", {"ok": a["answer"] == "ok", "what": c["what"]}, "detail", tc))
            elif k == "count" and a["result"] == "counted":
                out.append(Read(t, "count", {"n": int(a["n"])}, "count", tc))
            elif k == "zone" and a["breach"] == "yes":
                out.append(Read(t, "zone_breach", {}, "zone", tc))
            elif k == "step":
                j = c["step"]
                if a["state"] in ("in_progress", "done"):
                    out.append(Obs(t, "step_seen", self.proc.steps[j].id, {"state": a["state"]}, tc, "step", 1.0))
                if a["state"] == "done" and att.pos == j:
                    self._done = {"j": j, "n": self._done["n"] + 1 if self._done["j"] == j else 1}
                else:
                    self._done = {"j": None, "n": 0}
                if self.step_done_next and self._done["n"] >= self.k_confirm and att.pos == j:
                    out.append(Read(t, "next", {}, "step", tc))
                    self._done = {"j": None, "n": 0}
        return out
