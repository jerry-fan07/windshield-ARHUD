"""The optional Claude call of `draft`, behind a default-deny egress gate.

What the model does, and what it may not do. It only segments the SOP: which lines are steps, a short name for each,
the printed section reference, the exact text spans that state a set value, and the exact label texts an item carries.
It never supplies a number: `draft` parses every expected value and tolerance from the quoted SOP text itself
(sop.parse_quantities), and drops a value quote, a step's values or a label that is not found verbatim in the SOP text
(research/aviation-mx-domain.md F10 rule 4: no generated values). Its names and sections are display text, so
procedure.validate runs the safety guard on them (CYCLE.md Rule 5) and `draft` replaces a name that breaks it.

Egress (CYCLE.md P34(a), cycles/c005/rule-review/P34.md: code that can send procedure text off the device is built only
through a default-deny gate). `open_client(config)` is the only place a client is built:
  - `egress_enabled` must be exactly true in the config file (absent or false: no client, `draft` uses the rule-based
    path and says so);
  - the API host (`host`, default DEFAULT_HOST) must be on the config's `allowed_hosts` (empty by default);
  - the model id comes from the config's `model` only; no model id is written anywhere in this repository
    (config.example.yaml holds a placeholder);
  - the client is made by `factory` (tests inject a fake one; default: anthropic.Anthropic, imported lazily);
  - every request appends one line to the request log (t, host, bytes, payload kind 'text', channel); a log written
    with an injected factory (a test or a mock) starts with the line DRYRUN (CYCLE.md P22(b)).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import yaml

from .. import procedure as P

DEFAULT_HOST = "api.anthropic.com"
CHANNEL = "authoring.draft"
MAX_TOKENS = 16000  # non-streaming request ceiling (claude-api skill guidance); a long SOP fails with stop max_tokens
TIMEOUT_S = 120.0
MAX_RETRIES = 2

SYSTEM = """You turn the text of a standard operating procedure (a lab SOP or an aircraft maintenance task) into a
list of steps for a draft task graph that a person will review against the document.

Rules:
- Copy, never compute or invent. Every string you return that the task calls a quote must be copied character for
  character from the SOP text.
- steps: one entry per numbered or lettered step of the SOP, in document order. Leave out headings, notes, warnings
  and tables that are not steps.
- name: a short imperative name for the step (at most 80 characters), using the SOP's own words.
- text: the step's text exactly as it appears in the SOP (one sentence or more).
- section: the step's printed reference, e.g. 'p.18 step 10', '27-30-02 step q' or 'section 5.2 step 3', built only
  from page, section, heading and step numbers printed in the SOP.
- value_quotes: the exact spans of the step text that state a value to set or read, each with its number and unit
  (for example '15 uL', '66 +/- 8 pounds', '12-15 in-lb'). Leave out container sizes, counts of items, times and
  multiplied quantities such as 'N x 8.5 uL'.
- labels: label texts printed on items the step picks, exactly as written in the SOP, and only if the SOP gives them.
- title, doc, revision, date: the SOP's own title, document number, revision and effective date as printed in it;
  an empty string when the SOP does not print one.
- Never write approval, sign-off, release, inspection-closure, airworthiness or certification wording."""

SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "doc": {"type": "string"},
        "revision": {"type": "string"},
        "date": {"type": "string"},
        "setting": {"type": "string", "enum": list(P.SETTINGS)},
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string"},
                    "name": {"type": "string"},
                    "text": {"type": "string"},
                    "value_quotes": {"type": "array", "items": {"type": "string"}},
                    "labels": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["section", "name", "text", "value_quotes", "labels"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["title", "doc", "revision", "date", "setting", "steps"],
    "additionalProperties": False,
}


class EgressOff(RuntimeError):
    """The config does not allow sending SOP text off this machine."""


class ModelError(RuntimeError):
    """The model call returned nothing usable (refusal, truncation, malformed JSON)."""


def load_config(path: str | Path | None) -> dict:
    if not path:
        return {}
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(d, dict):
        raise ValueError(f"{path}: config must be a mapping")
    return d


def gate(config: dict) -> tuple[str, str]:
    """(host, model) if the config allows a call, else EgressOff naming why."""
    if config.get("egress_enabled") is not True:
        raise EgressOff("egress_enabled is not true in the config (default: off)")
    host = str(config.get("host") or DEFAULT_HOST)
    if host not in (config.get("allowed_hosts") or []):
        raise EgressOff(f"host {host!r} is not on the config's allowed_hosts (default: empty)")
    model = str(config.get("model") or "").strip()
    if not model or model.startswith("<"):
        raise EgressOff("no model id in the config (set `model:`; no model id is kept in this repository)")
    return host, model


class Client:
    """A gated client: built only by open_client, logs every request."""

    def __init__(self, raw, host: str, model: str, log: Path | None, dryrun: bool):
        self.raw, self.host, self.model, self.log, self.dryrun = raw, host, model, log, dryrun
        self._started = False

    def _log(self, nbytes: int):
        if not self.log:
            return
        with self.log.open("a" if self._started else "w", encoding="utf-8") as f:
            if not self._started and self.dryrun:
                f.write("DRYRUN\n")
            f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": self.host,
                                "bytes": nbytes, "payload": "text", "channel": CHANNEL}) + "\n")
        self._started = True

    def segment(self, sop_text: str, hints: dict) -> dict:
        user = ("Known header fields (may be empty): " + json.dumps(hints, ensure_ascii=False) +
                "\n\nSOP text:\n<sop>\n" + sop_text + "\n</sop>")
        self._log(len((SYSTEM + user).encode("utf-8")))
        resp = self.raw.messages.create(
            model=self.model, max_tokens=MAX_TOKENS, system=SYSTEM,
            messages=[{"role": "user", "content": user}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}})
        stop = getattr(resp, "stop_reason", None)
        if stop in ("refusal", "max_tokens"):
            raise ModelError(f"model stopped with {stop}")
        text = next((b.text for b in getattr(resp, "content", []) if getattr(b, "type", "") == "text"), None)
        if text is None:
            raise ModelError("no text block in the response")
        try:
            out = json.loads(text)
        except json.JSONDecodeError as e:
            raise ModelError(f"response is not JSON: {e}") from e
        if not isinstance(out, dict) or not isinstance(out.get("steps"), list):
            raise ModelError("response has no steps list")
        return out


def open_client(config: dict, factory=None, log: str | Path | None = None) -> Client:
    """The only way to build a client (module docstring). Raises EgressOff when the config does not allow it."""
    host, model = gate(config)
    dryrun = factory is not None
    if factory is None:
        import anthropic  # lazy: the rule-based path and the tests never need the SDK

        factory = anthropic.Anthropic
    kwargs = {"timeout": float(config.get("timeout_s", TIMEOUT_S)), "max_retries": int(config.get("max_retries",
                                                                                                    MAX_RETRIES))}
    if host != DEFAULT_HOST:
        kwargs["base_url"] = f"https://{host}"
    return Client(factory(**kwargs), host, model, Path(log) if log else None, dryrun)
