"""Run config of the live loop: defaults, YAML loading and the model id rule.

Every default here is either a design value (with its source) or ASSUMED (with what replaces it). The example file
config.example.yaml spells out the same keys. Egress is off and the allow-list empty by default (egress.py, P34(a)).

The cloud model id comes only from the run config (cloud.model) or the ARGLASSES_CLAUDE_MODEL environment variable,
which wins when set. The repository names no model id: the example config holds a placeholder in angle brackets,
and a placeholder (or no id) turns the cloud checks off with the reason 'no model id'.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

from . import egress

MODEL_ENV = "ARGLASSES_CLAUDE_MODEL"
MODEL_PLACEHOLDER = "<set to a current Claude model id>"

DEFAULTS: dict = {
    "procedure": "WL-2",
    "design": "lofi",
    "session": None,                       # output name stem; None: live-<UTC time>
    "egress_enabled": egress.DEFAULT_ENABLED,          # P6 site decision; P34(a) default-deny
    "egress_allow_hosts": list(egress.DEFAULT_ALLOW_HOSTS),
    "camera": {
        "backend": "picamera2",            # picamera2 | recorded
        "frames": None,                    # recorded: a directory holding frames.jsonl
        "capture_timeout_s": 1.5,          # ASSUMED: above libcamera's 1 s frontend timeout; replace with M17 logs
        "exposure_us": 4000,               # designs/lofi/params.yaml camera.exposure_ms (4 ms)
        "buffer_count": 2,                 # designs/lofi/design.md section 2d: two full-resolution Picamera2 buffers
        "max_timeouts": 2,                 # ASSUMED: consecutive capture timeouts before a camera restart (M17)
        "restart_wait_s": 6.0,             # lofi_health.RESTART_WAIT_S (> the imx708 5 s autosuspend, UNVERIFIED)
        "period_s": 0.0,                   # live: least time between captures; 0 = as fast as OCR allows
    },
    "ocr": {
        "enabled": True,
        "model": "ppocrv5_mobile",         # designs/lofi/design.md: PP-OCRv5 mobile (bench/ppocr.py MODELS)
        "det_post": "qengineering_1.6",    # bench/ppocr.py DET_POSTS: the LoFi latency source's DB settings
        "max_boxes": 4,                    # ASSUMED: boxes recognised per pass at most (params latency.ocr_recognize
                                           # note: further boxes only when a read fits no label); replace with M21
        "min_conf": 0.0,                   # ASSUMED: no confidence floor (the attributor's k_confirm votes filter)
        "recorded": None,                  # a recorded-OCR JSON (tests, replays) used instead of the models
    },
    "codes": {
        "enabled": True,
        "formats": ["QRCode", "DataMatrix", "Code128"],  # bench/render.py SYMBOLOGIES (the bench's code kinds)
    },
    "cloud": {
        "model": MODEL_PLACEHOLDER,
        "poll_s": 5.0,                     # designs/lofi/design.md section 2a: one image every 5 s
        "max_tokens": 1024,                # ASSUMED: room for four short JSON answers; replace with M6 logs
        "timeout_s": 10.0,                 # ASSUMED: per request; replace with M6 (R-AI-2 round trip 3,516 ms)
        "max_retries": 1,                  # ASSUMED: one SDK retry inside a 5 s poll period; replace with M6
        "jpeg_quality": 90,                # ASSUMED: replace with an M6 read-accuracy check
        "full_px": [1000, 563],            # designs/lofi/design.md section 2a: full frame downscaled to 1000 x 563
        "crop_max_px": 1000,               # designs/lofi/design.md section 2a: crop at most 1000 x 1000
        "thinking": None,                  # passed through as given; None: omitted (it depends on the model)
        "effort": None,                    # output_config.effort; None: omitted
        "api_key_file": None,              # else ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN
        "step_done_next": False,           # a 'done' step answer moves the position (Read('next')); off: the design
                                           # keeps step reports silent evidence (design.md:1092, trust_sequence false)
        "workers": 1,                      # live: background calls in flight at most
    },
    "gateway": {
        "backend": "mock",                 # mock | gateway | console | memory
        "url": "http://127.0.0.1:8765",    # lofi_g2_gateway.DEFAULT_URL
        "config": None,                    # the gateway's YAML, to log its text queue interval
        "min_spacing_ms": None,
    },
    "inputs": None,                        # scripted voice / switch inputs (JSONL), recorded runs
    "loop": {
        "tick_s": 0.5,                     # assistant.session.run's default tick
        "max_runtime_s": None,
        "max_captures": None,
        "tail_s": 30.0,                    # engine ticks after the last recorded frame (lofi_runtime replay: 30 s)
    },
    "health": {
        "stale_s": None,                   # None: lofi_health.STALE_S
    },
}


def merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def load(path=None, overrides: dict | None = None) -> dict:
    """DEFAULTS, then the YAML file at `path`, then `overrides`. A relative recorded path in the file is taken
    relative to the file."""
    cfg = copy.deepcopy(DEFAULTS)
    if path:
        p = Path(path)
        raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if not isinstance(raw, dict):
            raise ValueError(f"{path}: the config must be a mapping")
        for sec, key in (("camera", "frames"), ("ocr", "recorded")):
            v = (raw.get(sec) or {}).get(key)
            if v and not Path(os.path.expanduser(str(v))).is_absolute():
                raw[sec][key] = str((p.parent / v).resolve())
        if raw.get("inputs") and not Path(os.path.expanduser(str(raw["inputs"]))).is_absolute():
            raw["inputs"] = str((p.parent / raw["inputs"]).resolve())
        cfg = merge(cfg, raw)
    return merge(cfg, overrides or {})


def model_id(cfg: dict, env=None) -> str | None:
    """ARGLASSES_CLAUDE_MODEL, else cloud.model; None for a placeholder or no id."""
    env = os.environ if env is None else env
    m = (env.get(MODEL_ENV) or (cfg.get("cloud") or {}).get("model") or "").strip()
    if not m or m.startswith("<"):
        return None
    return m
