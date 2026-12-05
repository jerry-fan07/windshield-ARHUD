"""Silent-confirm bench (backlog B-29, B-52): how often a TOLERANT OCR check accepts a procedure's lookalike label, or
a tolerant number parser accepts a wrong instrument value, as the expected one.

The simulator never produces a false confirm: assistant/sim/perception.py emits 'NEIGHBOUR ITEM', 'MISREAD' or a
x0.1 / x10 / x0.5 / x2 bogus value, and the engine compares labels by exact string, so every wrong read mismatches.
A real pipeline cannot compare exact strings (bench finding 1: O/0 and I/l/1 confusions cap exact reads of random
alphanumerics at 0.81), so it needs a tolerant matcher, and a tolerant matcher can accept the wrong item. This bench
measures that silent miss on the procedures' own strings. It reuses bench/render.py and bench/decode.py unchanged.

    cd arglasses
    python3 -m bench.lookalike                    # full run -> bench/results/lookalike.json, raw/lookalike.csv.gz, .png
    python3 -m bench.lookalike --quick            # smoke run (tiny n, a few strings), output to a temp dir
    python3 -m bench.lookalike --analyse-only     # re-analyse bench/results/raw/lookalike.csv.gz
    python3 -m bench.lookalike --report           # Markdown tables from bench/results/lookalike.json

Part A, labels. Every step with object.lookalike in assistant/procedures/*.yaml (17), plus one derived variant
(AN3-5A vs AN3-4A, the bolt callout alone). The expected label and the lookalike are rendered (DejaVu Sans and Sans
Mono) at the cap heights each design's camera gives at the step's char_mm / dist_mm (calc.metrics.char_px, i.e.
camera_ppd x angular size), at the 1920 px video-stream size (bench/README.md mapping section: f_px = 960 /
tan(HFOV / 2)), and at 8 / 12 / 16 / 20 px. Every size and font is rendered clean; Gaussian defocus sigma 1.0 px,
horizontal smear 0.3 x h and JPEG q 30 are crossed with both fonts at the LoFi design size and the stream size (the
HiFi design size is within 1.1 % of the LoFi one). Read with the bench's adapt-format configuration (crops below
14 px upscaled to 32 px, whitelist = the label alphabet, dictionaries off). Each read is checked against the
EXPECTED label by four matchers:
  exact   the bench's read: equal after removing whitespace, case-sensitive
  norm    equal after normalise(): casefold, '|' -> 1, o -> 0, i / l -> 1, then drop everything but [0-9a-z]
          (so O = o = 0 and I = i = l = L = 1: case folding plus I = l = 1 makes L fold to 1 too)
  lev1    Levenshtein distance <= 1 between the normalised strings
  aware   lev1 AND strictly closer (normalised Levenshtein) to the expected label than to the known lookalike
Outcomes per pair, cell and matcher (Wilson 95 % CIs): P(confirm | lookalike shown) = the silent false confirm;
P(reject | expected shown) = a non-empty read the matcher rejects (a false alarm); P(no read). Renders come in
triplets (renders 3t, 3t+1, 3t+2 of one cell = three frames of the same label) for the repeat statistics.

Part B, instrument values. Every step `value` (19 steps, 15 distinct cases): the expected and the wrong value are
shown as the display would show them (DISPLAY_FORMAT; mechanical pipette counters follow the Eppendorf Research plus
4-digit counter of the smallest model that can set the value). Each is rendered as DejaVu Sans digits and as the
bench's drawn seven-segment LCD, at both designs' sizes, the stream size, and a 6-64 px curve. Decoders: Tesseract
with the installed English model (eng) and with the tessdata_ssd 7seg model (downloaded into a scratch directory,
never into the repo; sha256 checked). Pipelines: 'adaptbin' (the bench's: upscale below 14 px, Otsu) and 'fitbin'
(rescale every crop to a 32 px cap height, up or down, then Otsu; large seven-segment digits need the downscale).
Two parsers: 'strict' (the read must be one decimal number) and 'fit' (keep the digits, put the decimal point where
the expected display has it: a parser that survives decimal-point loss, and also accepts a decimal-shifted wrong
value whose digits match). Outcomes: P(wrong read within tol of expected) = silent confirm; P(expected read outside
tol) = false alarm; P(no number); decimal-point loss rate.

Seeds: every render's generator is seeded from (BASE_SEED, 'lookalike', cell key, render index): results do not
depend on worker count or job order, and a string shared by two pairs (GAPDH-F 10uM) is the same images in both.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OMP_THREAD_LIMIT", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import functools
import gzip
import hashlib
import io
import json
import math
import multiprocessing as mp
import platform
import re
import shutil
import string
import sys
import tempfile
import time
import urllib.request
import zlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import cv2
import numpy as np

from . import decode as D
from . import render as R
from . import stats as S

BASE_SEED = 20261207    # pilots used seeds 2 (this item) and 424242 (scout); the published run uses a fresh one
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = HERE / "results"
PROC_DIR = ROOT / "assistant" / "procedures"

# ------------------------------------------------------------------------------------------- seven-segment model
SSD_URL = "https://raw.githubusercontent.com/Shreeshrii/tessdata_ssd/master/7seg.traineddata"
SSD_SHA256 = "7e170293e5ac660295d7d3f53346453447bd9c9845f9f384cc1005c791487291"
SSD_BYTES = 11435044
SSD_LICENCE = "Apache-2.0 (https://raw.githubusercontent.com/Shreeshrii/tessdata_ssd/master/LICENSE)"
SSD_ENV = "LOOKALIKE_SSD_DIR"
SYS_TESSDATA = Path("/usr/share/tesseract-ocr/5/tessdata")

# ------------------------------------------------------------------------------------------- conditions
LABEL_WHITELIST = string.ascii_letters + string.digits + " /-.%+"    # every character in the 31 label strings
VALUE_WHITELIST = "0123456789."
LABEL_CONFIG = "adapt-format"
VALUE_CONFIGS = {   # name: (traineddata, pipeline)
    "eng-adaptbin": ("eng", "adaptbin"),
    "7seg-adaptbin": ("7seg", "adaptbin"),
    "7seg-fitbin": ("7seg", "fitbin"),
}
# the configuration each display style is headlined with (fixed before the published run, from a 60-render pilot
# with seed 2: at a 71 px seven-segment digit, 7seg read 0.68-0.70 with adaptbin and 1.00 with fitbin; eng read
# DejaVu digits at 1.00 either way)
HEADLINE_VALUE_CONFIG = {"sans": "eng-adaptbin", "lcd7": "7seg-fitbin"}
FIT_CAP_PX = 32.0
MATCHERS = ("exact", "norm", "lev1", "aware")
PARSERS = ("strict", "fit")
FIXED_PX = [8, 12, 16, 20]
STREAM_W_PX = 1920
DEGS = ("clean", "defocus1", "smear0.3h", "jpeg30")
DEG_SIZES = ("lofi", "stream")      # where the three degradations are crossed with both fonts
VALUE_CURVE_PX = [6, 8, 10, 12, 16, 24, 32, 48, 64]
FULL = dict(n_label=201, n_value=201, n_curve=21, pairs=None, cases=None, fixed_px=FIXED_PX,
            curve_px=VALUE_CURVE_PX, deg_sizes=list(DEG_SIZES))
QUICK = dict(n_label=6, n_value=6, n_curve=3, pairs=4, cases=3, fixed_px=[8, 16], curve_px=[8, 24],
             deg_sizes=["lofi"])
TRIPLET = 3
CHUNK = 67

# The derived variant pair: AM-2's expected label carries a washer and a bolt callout; its lookalike is the bolt
# callout alone. The spec names the pair as 'AN3-5A vs AN3-4A', so the bolt callouts are also compared on their own.
VARIANTS = [{"proc": "AM-2", "step": "fastener_pick", "expected": "AN3-5A", "lookalike": "AN3-4A",
             "note": "derived variant: the bolt part number alone (the procedure's expected label is "
                     "'NAS1149F0363P / AN3-5A', its lookalike 'AN3-4A')"}]

# ------------------------------------------------------------------------------------------- value displays
# Eppendorf Research plus single-channel models (min uL, max uL, increment uL): operating manual 3120 900.012-09/04
# 2019 p. 34 sec. 7.1 (https://www.eppendorf.com/product-media/doc/en/174967/...). The 4-digit counter and the decimal
# separator: same manual p. 15 and manual 3123 900 013-05/2024-06 ('The four-digit counter shows the set volume. The
# white separator on the volume display marks the decimal place').
RESEARCH_PLUS_UL = [(0.1, 2.5, 0.002), (0.5, 10, 0.01), (2, 20, 0.02), (10, 100, 0.1), (20, 200, 0.2),
                    (30, 300, 0.2), (100, 1000, 1), (250, 2500, 2)]
DECIMALS = {"torque_ftlb": 1, "torque_inlb": 1, "temp_c": 1, "tension_lb": 1, "travel_deg": 1, "mass_g": 2, "ph": 2,
            "seeding_volume_ml": 1}
DISPLAY = {   # kind: (display type, rendered as, source / assumption)
    "pipette_volume": ("counter", "sans",
                       "Eppendorf Research plus manuals: mechanical 4-digit counter, decimal place marked by a white "
                       "separator; Sartorius Tacta: 'four digits'. ASSUMED: rendered horizontally in DejaVu Sans with "
                       "a '.' (real counters stack the digits vertically; digit height and font not published)"),
    "mass_g": ("lcd7", "lcd7", "Sartorius YRD03Z 'LCD, digit height 13 mm, backlit' (catalogue WL-0007-e p. 18). "
                               "ASSUMED: seven-segment glyphs, 0.01 g readability (tol 0.02 g)"),
    "ph": ("lcd7", "lcd7", "ASSUMED: seven-segment LCD showing 2 decimals (no pH-meter datasheet gives the display)"),
    "torque_ftlb": ("oled", "sans", "Norbar NorTronic: two colour 0.95 in OLED displays, '4 digit resolution' "
                                    "(search extracts, UNVERIFIED). ASSUMED: a proportional font, rendered as "
                                    "DejaVu Sans, 1 decimal"),
    "torque_inlb": ("oled", "sans", "as torque_ftlb (UNVERIFIED / ASSUMED)"),
    "temp_c": ("lcd7", "lcd7", "ASSUMED: digital thermometer LCD, 1 decimal (not researched)"),
    "tension_lb": ("lcd7", "lcd7", "ASSUMED: digital cable tensiometer LCD, 1 decimal (not researched)"),
    "travel_deg": ("lcd7", "lcd7", "ASSUMED: digital inclinometer LCD, 1 decimal (not researched)"),
    "seeding_volume_ml": ("lcd7", "lcd7", "ASSUMED: calculator / cell-counter LCD, 1 decimal (not researched)"),
}


def _decimals_of(x: float) -> int:
    s = f"{x:.6f}".rstrip("0")
    return len(s.split(".")[1]) if "." in s else 0


def counter_string(v_ul: float) -> tuple[str, dict]:
    """The Research plus counter reading of v_ul on the smallest model that can set it: 4 digits, leading zeros, the
    decimal separator (drawn as '.') where the model's increment puts it. Raises if no model covers v_ul."""
    for lo, hi, inc in RESEARCH_PLUS_UL:
        if lo - 1e-9 <= v_ul <= hi + 1e-9:
            dec = _decimals_of(inc)
            s = f"{v_ul:.{dec}f}"
            pad = 4 - len(s.replace(".", ""))
            return "0" * max(pad, 0) + s, {"model_ul": [lo, hi], "increment_ul": inc}
    raise ValueError(f"no Research plus model sets {v_ul} uL")


def display_string(kind: str, v: float) -> tuple[str, dict]:
    if kind == "pipette_volume":
        return counter_string(v)
    dec = DECIMALS.get(kind, 1)
    return f"{v:.{dec}f}", {"decimals": dec}


# ------------------------------------------------------------------------------------------- matchers
_FOLD = str.maketrans({"o": "0", "i": "1", "l": "1", "|": "1"})
_NON_ALNUM = re.compile(r"[^0-9a-z]")


@functools.lru_cache(maxsize=None)
def normalise(s: str) -> str:
    """Casefold, fold o -> 0 and i / l / '|' -> 1, then keep only [0-9a-z] (drops whitespace and punctuation)."""
    return _NON_ALNUM.sub("", (s or "").casefold().translate(_FOLD))


@functools.lru_cache(maxsize=None)
def levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def norm_distance(a: str, b: str) -> int:
    return levenshtein(normalise(a), normalise(b))


@functools.lru_cache(maxsize=None)
def match(read: str, expected: str, lookalike: str, matcher: str) -> bool:
    """Does `matcher` accept OCR output `read` as the expected label? An empty read is never accepted."""
    if not D.norm_text(read):
        return False
    if matcher == "exact":
        return D.norm_text(read) == D.norm_text(expected)
    r, e = normalise(read), normalise(expected)
    if matcher == "norm":
        return r == e
    d = levenshtein(r, e)
    if matcher == "lev1":
        return d <= 1
    if matcher == "aware":
        return d <= 1 and d < levenshtein(r, normalise(lookalike))
    raise ValueError(matcher)


# ------------------------------------------------------------------------------------------- value parsers
_NUM = re.compile(r"^(\d+\.?\d*|\.\d+)$")


def parse_strict(read: str) -> float | None:
    """The read as one decimal number (whitespace removed); None if it is not exactly one number."""
    s = D.norm_text(read)
    return float(s) if _NUM.match(s) else None


def parse_fit(read: str, expected_display: str) -> float | None:
    """Digits only, decimal point re-inserted where the expected display has it (counted from the right)."""
    digits = re.sub(r"\D", "", read or "")
    if not digits:
        return None
    dec = len(expected_display.split(".")[1]) if "." in expected_display else 0
    return int(digits) / 10 ** dec


def parse(read: str, parser: str, expected_display: str) -> float | None:
    return parse_strict(read) if parser == "strict" else parse_fit(read, expected_display)


def within(v: float | None, expected: float, tol: float) -> bool:
    return v is not None and abs(v - expected) <= tol + 1e-9


def dp_lost(shown: str, read: str) -> bool:
    """The shown string has a decimal point, the read is non-empty and has none."""
    return "." in shown and bool(D.norm_text(read)) and "." not in read


# ------------------------------------------------------------------------------------------- procedures and sizes
def _yaml():
    import yaml
    return yaml


def load_steps() -> list[tuple[str, str, dict]]:
    out = []
    for p in sorted(PROC_DIR.glob("*.yaml")):
        d = _yaml().safe_load(p.read_text())
        for st in d.get("steps", []):
            out.append((p.name, str(d["id"]), st))
    return out


def reference() -> dict:
    r = _yaml().safe_load((ROOT / "requirements" / "requirements.yaml").read_text())["reference"]
    return {k: r[k] for k in ("label_char_mm", "label_distance_mm", "digit_char_mm", "digit_distance_mm")}


@functools.lru_cache(maxsize=None)
def cameras() -> dict:
    """Both designs' camera numbers, with their params.yaml sources."""
    from calc.metrics import camera_ppd
    from calc.params import load_params
    out = {}
    for tier in ("lofi", "hifi"):
        p = load_params(tier)
        out[tier] = {"res_h_px": p.get("camera.res_h_px"), "hfov_deg": p.get("camera.hfov_deg"),
                     "camera_ppd": camera_ppd(p),
                     "src": {k: p.leaves[f"camera.{k}"].src for k in ("res_h_px", "hfov_deg")}}
    return out


def design_px(tier: str, char_mm: float, dist_mm: float) -> float:
    """calc.metrics.char_px for the design: angular size x camera_ppd (what the simulator uses)."""
    from calc.metrics import char_px
    from calc.params import load_params
    return float(char_px(load_params(tier), char_mm, dist_mm))


def stream_px(char_mm: float, dist_mm: float, hfov_deg: float, width_px: int = STREAM_W_PX) -> float:
    """Cap height in a width_px-wide rectilinear stream: f_px = (width / 2) / tan(HFOV / 2) (bench/README.md)."""
    return (width_px / 2) / math.tan(math.radians(hfov_deg / 2)) * char_mm / dist_mm


def sizes_for(char_mm: float, dist_mm: float, fixed: list) -> dict:
    cams = cameras()
    hf = {round(c["hfov_deg"], 6) for c in cams.values()}
    s = {"lofi": design_px("lofi", char_mm, dist_mm), "hifi": design_px("hifi", char_mm, dist_mm)}
    if len(hf) == 1:
        s["stream"] = stream_px(char_mm, dist_mm, cams["lofi"]["hfov_deg"])
    else:
        for t in ("lofi", "hifi"):
            s[f"stream_{t}"] = stream_px(char_mm, dist_mm, cams[t]["hfov_deg"])
    for h in fixed:
        s[f"px{h}"] = float(h)
    return {k: round(v, 2) for k, v in s.items()}


def label_pairs(fixed=FIXED_PX) -> list[dict]:
    ref = reference()
    pairs = []
    for fname, pid, st in load_steps():
        o = st.get("object") or {}
        if not o.get("lookalike"):
            continue
        cm = float(o.get("char_mm", ref["label_char_mm"]))
        dm = float(o.get("dist_mm", ref["label_distance_mm"]))
        pairs.append({"proc": pid, "file": fname, "step": st["id"], "expected": str(o["label"]),
                      "lookalike": str(o["lookalike"]), "char_mm": cm, "dist_mm": dm, "variant": False})
    for v in VARIANTS:
        base = next(p for p in pairs if p["proc"] == v["proc"] and p["step"] == v["step"])
        pairs.append({**base, "expected": v["expected"], "lookalike": v["lookalike"], "variant": True,
                      "note": v["note"]})
    for p in pairs:
        p["sizes"] = sizes_for(p["char_mm"], p["dist_mm"], fixed)
        p["edit_distance_raw"] = levenshtein(p["expected"], p["lookalike"])
        p["edit_distance_norm"] = norm_distance(p["expected"], p["lookalike"])
        p["id"] = f"{p['proc']}:{p['step']}" + (":variant" if p["variant"] else "")
    return pairs


def value_cases() -> list[dict]:
    ref = reference()
    cases: dict[tuple, dict] = {}
    for _fname, pid, st in load_steps():
        v = st.get("value")
        if not v:
            continue
        cm = float(v.get("char_mm", ref["digit_char_mm"]))
        dm = float(v.get("dist_mm", ref["digit_distance_mm"]))
        key = (v["kind"], float(v["expected"]), float(v["wrong"]), float(v["tol"]), cm, dm)
        c = cases.setdefault(key, {"kind": v["kind"], "expected": float(v["expected"]), "wrong": float(v["wrong"]),
                                   "tol": float(v["tol"]), "char_mm": cm, "dist_mm": dm, "steps": [],
                                   "size_src": "step value.char_mm / dist_mm" if "char_mm" in v else
                                   "requirements.yaml reference digit_char_mm / digit_distance_mm (step has none)"})
        c["steps"].append(f"{pid}:{st['id']}")
    out = []
    for c in cases.values():
        es, einfo = display_string(c["kind"], c["expected"])
        ws, winfo = display_string(c["kind"], c["wrong"])
        dt, style, src = DISPLAY.get(c["kind"], ("lcd7", "lcd7", "ASSUMED: unknown kind"))
        c.update({"expected_display": es, "wrong_display": ws, "display_info": {"expected": einfo, "wrong": winfo},
                  "display_type": dt, "primary_style": style, "display_src": src,
                  "sizes": sizes_for(c["char_mm"], c["dist_mm"], []),
                  "id": f"{c['kind']} {c['expected']:g} vs {c['wrong']:g}"})
        out.append(c)
    return out


# ------------------------------------------------------------------------------------------- jobs
def degrade_of(name: str, h: float) -> R.Degrade:
    if name == "clean":
        return R.CLEAN
    if name == "defocus1":
        return R.CLEAN.with_(defocus_sigma_px=1.0)
    if name == "smear0.3h":
        return R.CLEAN.with_(motion_px=0.3 * h, motion_angle_deg=0.0)
    if name == "jpeg30":
        return R.CLEAN.with_(jpeg_quality=30)
    raise ValueError(name)


def _key(cond: dict) -> str:
    return json.dumps({k: cond[k] for k in ("part", "text", "style", "deg", "h")}, sort_keys=True)


def sample_rng(cond: dict, i: int) -> np.random.Generator:
    return np.random.default_rng([BASE_SEED, zlib.crc32(b"lookalike"), zlib.crc32(_key(cond).encode()), i])


def build_cells(cfg: dict, pairs: list[dict], cases: list[dict]) -> dict:
    """cell key -> (cond, n). A string shared by several pairs at the same size is one cell (the largest n)."""
    cells: dict[str, tuple[dict, int]] = {}

    def add(cond, n):
        k = _key(cond)
        if k not in cells or cells[k][1] < n:
            cells[k] = (cond, n)

    for p in pairs:
        for sname, h in p["sizes"].items():
            for font in ("sans", "mono"):
                degs = DEGS if any(sname == s or sname.startswith(s + "_") for s in cfg["deg_sizes"]) else ("clean",)
                for deg in degs:
                    for text in (p["expected"], p["lookalike"]):
                        add({"part": "A", "text": text, "style": font, "deg": deg, "h": h}, cfg["n_label"])
    for c in cases:
        for style in ("sans", "lcd7"):
            for text in (c["expected_display"], c["wrong_display"]):
                for _sname, h in c["sizes"].items():
                    add({"part": "B", "text": text, "style": style, "deg": "clean", "h": h}, cfg["n_value"])
                for h in cfg["curve_px"]:
                    add({"part": "B", "text": text, "style": style, "deg": "clean", "h": float(h)}, cfg["n_curve"])
    return cells


def build_jobs(cells: dict, value_configs: list[str], ssd_dir: str | None) -> list[dict]:
    jobs = []
    for cond, n in cells.values():
        configs = [LABEL_CONFIG] if cond["part"] == "A" else list(value_configs)
        for i0 in range(0, n, CHUNK):
            jobs.append({"cond": cond, "i0": i0, "n": min(CHUNK, n - i0), "configs": configs, "ssd_dir": ssd_dir})
    # longest strings first, so the pool is not left waiting on one slow job at the end
    jobs.sort(key=lambda j: (-len(j["cond"]["text"]) * j["cond"]["h"], _key(j["cond"]), j["i0"]))
    return jobs


def prep(img: np.ndarray, cap_px: float, pipeline: str) -> np.ndarray:
    if pipeline == "fitbin":
        f = FIT_CAP_PX / cap_px
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
        return cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return D.prep_for_ocr(img, cap_px, pipeline)


def tess_args(config: str, ssd_dir: str | None) -> list[str]:
    if config == LABEL_CONFIG:
        return D.tesseract_args("format", LABEL_WHITELIST)
    lang, _ = VALUE_CONFIGS[config]
    head = ["--tessdata-dir", ssd_dir, "-l", lang] if lang != "eng" else []
    return head + D.tesseract_args("format", VALUE_WHITELIST)


def run_job(job: dict) -> list[dict]:
    cond = job["cond"]
    deg = degrade_of(cond["deg"], cond["h"])
    samples = []
    for i in range(job["i0"], job["i0"] + job["n"]):
        img, h_act = R.render_text(cond["text"], cond["h"], sample_rng(cond, i), style=cond["style"], deg=deg)
        samples.append((i, img, h_act))
    out = []
    for cname in job["configs"]:
        pipe = "adapt" if cname == LABEL_CONFIG else VALUE_CONFIGS[cname][1]
        ims = [prep(img, h_act, pipe) for _, img, h_act in samples]
        res = D.ocr_batch(ims, tess_args(cname, job["ssd_dir"]))
        for (i, _, h_act), (txt, conf) in zip(samples, res, strict=True):
            out.append({**cond, "config": cname, "i": i, "h_act": round(h_act, 4), "out": txt, "conf": round(conf, 2)})
    return out


def _run_job_tagged(job: dict) -> tuple[dict, list[dict]]:
    return job, run_job(job)


def _worker_init():
    cv2.setNumThreads(1)


def default_workers() -> int:
    return max(1, (os.cpu_count() or 1) - 2)


# ------------------------------------------------------------------------------------------- the 7seg model
def ensure_ssd(ssd_dir: str | None = None, download: bool = True) -> dict:
    """A tessdata dir holding 7seg.traineddata (sha256-checked) and the configs Tesseract needs for 'tsv' output.

    Uses ssd_dir or $LOOKALIKE_SSD_DIR if it holds the model; otherwise downloads it into a new temp dir (never
    into the repo). Returns {"available", "dir", "sha256", "bytes", "url", "licence"} or available False + reason.
    """
    info = {"url": SSD_URL, "licence": SSD_LICENCE, "expected_sha256": SSD_SHA256, "available": False}
    cand = ssd_dir or os.environ.get(SSD_ENV)
    d = Path(cand) if cand else None
    if d is None or not (d / "7seg.traineddata").exists():
        if not download:
            return {**info, "reason": "no model dir given and download disabled"}
        d = Path(tempfile.mkdtemp(prefix="lookalike_tessdata_"))
        try:
            with urllib.request.urlopen(SSD_URL, timeout=120) as r:
                (d / "7seg.traineddata").write_bytes(r.read())
        except Exception as e:  # offline: run without the seven-segment decoder
            return {**info, "reason": f"download failed: {e!r}"}
    blob = (d / "7seg.traineddata").read_bytes()
    sha = hashlib.sha256(blob).hexdigest()
    if sha != SSD_SHA256:
        return {**info, "reason": f"sha256 mismatch {sha}", "dir": str(d)}
    for sub in ("configs", "tessconfigs"):
        if not (d / sub).exists() and (SYS_TESSDATA / sub).exists():
            shutil.copytree(SYS_TESSDATA / sub, d / sub)
    return {**info, "available": True, "dir": str(d), "sha256": sha, "bytes": len(blob)}


# ------------------------------------------------------------------------------------------- raw records
RAW_FIELDS = ["part", "text", "style", "deg", "h", "config", "i", "h_act", "out", "conf"]


def write_raw(path: Path, recs: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=RAW_FIELDS, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in sorted(recs, key=lambda r: (r["part"], r["text"], r["style"], r["deg"], r["h"], r["config"], r["i"])):
        w.writerow(r)
    with open(path, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
        gz.write(buf.getvalue().encode())


def read_raw(path: Path) -> list[dict]:
    out = []
    with gzip.open(path, "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            out.append({**r, "h": round(float(r["h"]), 2), "i": int(r["i"]), "h_act": float(r["h_act"]),
                        "conf": float(r["conf"]), "out": r["out"] or ""})
    return out


def index(recs: list[dict]) -> dict:
    idx = defaultdict(list)
    for r in recs:
        idx[(r["part"], r["text"], r["style"], r["deg"], round(float(r["h"]), 2), r["config"])].append(r)
    for v in idx.values():
        v.sort(key=lambda r: r["i"])
    return idx


# ------------------------------------------------------------------------------------------- statistics helpers
def rate(k: int, n: int) -> dict:
    return {"k": int(k), "n": int(n), "p": (k / n) if n else None, "ci95": list(S.wilson(int(k), int(n)))}


def p_at_least(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def triplets(flags: list) -> list[list]:
    return [flags[j:j + TRIPLET] for j in range(0, len(flags) - TRIPLET + 1, TRIPLET)]


def two_of_three(flags: list[bool]) -> dict:
    """Measured share of triplets with >= 2 of 3 flagged, against the independent-frame prediction 3p^2 - 2p^3."""
    t = triplets(flags)
    k = sum(1 for x in t if sum(x) >= 2)
    p = sum(flags) / len(flags) if flags else 0.0
    return {**rate(k, len(t)), "independent_prediction": p_at_least(2, 3, p)}


def same_wrong_repeat(reads: list[str], shown: str) -> dict:
    """Within triplets: P(frame b gives the identical wrong string | frame a gave a wrong string), ordered pairs.

    'Wrong' = a non-empty read that is not the shown string (bench 'misread'). iid_prediction is what independent
    frames with this cell's own distribution of wrong strings would give: sum p_w^2 / sum p_w."""
    norm = [D.norm_text(x) for x in reads]
    sh = D.norm_text(shown)
    k = n = 0
    for t in triplets(norm):
        for a in range(len(t)):
            for b in range(len(t)):
                if a != b and t[a] and t[a] != sh:
                    n += 1
                    k += t[b] == t[a]
    wrong = Counter(x for x in norm if x and x != sh)
    tot = sum(wrong.values())
    pred = (sum(v * v for v in wrong.values()) / len(norm) ** 2) / (tot / len(norm)) if tot else None
    return {**rate(k, n), "iid_prediction": pred, "top_wrong": wrong.most_common(3)}


# ------------------------------------------------------------------------------------------- analysis: labels
def size_class(sname: str) -> str:
    if sname in ("lofi", "hifi"):
        return "design"
    if sname.startswith("stream"):
        return "stream"
    return sname


def analyse_labels(pairs: list[dict], idx: dict) -> dict:
    out_pairs = []
    for p in pairs:
        cells = []
        for sname, h in p["sizes"].items():
            for font in ("sans", "mono"):
                for deg in DEGS:
                    L = idx.get(("A", p["lookalike"], font, deg, h, LABEL_CONFIG))
                    E = idx.get(("A", p["expected"], font, deg, h, LABEL_CONFIG))
                    if not L or not E:
                        continue
                    lr, er = [r["out"] for r in L], [r["out"] for r in E]
                    cell = {"size": sname, "size_class": size_class(sname), "h_px": h, "font": font, "deg": deg,
                            "noread_lookalike": rate(sum(not D.norm_text(x) for x in lr), len(lr)),
                            "noread_expected": rate(sum(not D.norm_text(x) for x in er), len(er)),
                            "exact_read_lookalike": rate(sum(D.norm_text(x) == D.norm_text(p["lookalike"])
                                                             for x in lr), len(lr)),
                            "exact_read_expected": rate(sum(D.norm_text(x) == D.norm_text(p["expected"])
                                                            for x in er), len(er)),
                            "matchers": {}}
                    for m in MATCHERS:
                        acc_l = [match(x, p["expected"], p["lookalike"], m) for x in lr]
                        acc_e = [match(x, p["expected"], p["lookalike"], m) for x in er]
                        rej_e = [bool(D.norm_text(x)) and not a for x, a in zip(er, acc_e, strict=True)]
                        pl = sum(acc_l) / len(acc_l)
                        cell["matchers"][m] = {
                            "confirm_lookalike": rate(sum(acc_l), len(acc_l)),
                            "reject_expected": rate(sum(rej_e), len(rej_e)),
                            "confirm_lookalike_2of3": two_of_three(acc_l),
                            "lofi_2of5_if_independent": p_at_least(2, 5, pl),
                            "hifi_2of6_if_independent": p_at_least(2, 6, pl),
                        }
                    cell["same_wrong_string_lookalike"] = same_wrong_repeat(lr, p["lookalike"])
                    cell["same_wrong_string_expected"] = same_wrong_repeat(er, p["expected"])
                    cell["top_reads_lookalike"] = Counter(lr).most_common(3)
                    cell["top_reads_expected"] = Counter(er).most_common(3)
                    cells.append(cell)
        out_pairs.append({k: p[k] for k in ("id", "proc", "file", "step", "expected", "lookalike", "char_mm",
                                            "dist_mm", "variant", "sizes", "edit_distance_raw",
                                            "edit_distance_norm")} | ({"note": p["note"]} if "note" in p else {})
                         | {"cells": cells})
    return {"pairs": out_pairs, "by_edit_distance": pooled_by_distance(out_pairs),
            "false_alarm_by_edit_distance": pooled_by_distance(out_pairs, "reject_expected"),
            "correlated_frames": correlated_frames(out_pairs), "repeat_same_wrong": pooled_repeat(out_pairs),
            "flagged": flag_pairs(out_pairs)}


def _dist_bucket(d: int) -> str:
    return "1" if d <= 1 else ("2" if d == 2 else ">=3")


def pooled_by_distance(pairs: list[dict], outcome: str = "confirm_lookalike") -> dict:
    """Silent-confirm rate (or, with outcome='reject_expected', the false-alarm rate) per matcher, pooled over the
    procedures' pairs (variant excluded) by normalised edit distance, per size class and degradation (both fonts
    pooled). Also the per-cell min / max."""
    acc = defaultdict(lambda: [0, 0, [], set()])
    for p in pairs:
        if p["variant"]:
            continue
        b = _dist_bucket(p["edit_distance_norm"])
        for c in p["cells"]:
            for m in MATCHERS:
                r = c["matchers"][m][outcome]
                for sc in (c["size_class"], "all_sizes") if c["deg"] == "clean" else (c["size_class"],):
                    a = acc[(m, b, sc, c["deg"])]
                    a[0] += r["k"]
                    a[1] += r["n"]
                    a[2].append(r["p"])
                    a[3].add(p["id"])
    out = defaultdict(dict)
    for (m, b, sc, deg), (k, n, ps, ids) in sorted(acc.items()):
        out[m][f"d={b} | {sc} | {deg}"] = {**rate(k, n), "pairs": len(ids), "cells": len(ps),
                                           "cell_min": min(ps), "cell_max": max(ps)}
    return dict(out)


def correlated_frames(pairs: list[dict]) -> dict:
    """The correlated-frame effect for the silent confirm, per matcher and size class (clean, fonts pooled):
    the pooled per-frame rate p_bar, the measured 2-of-3 rate (triplets), the prediction from p_bar with independent
    frames, and the mean of the per-cell predictions (independent frames given each label's own rate)."""
    acc = defaultdict(lambda: {"k": 0, "n": 0, "k3": 0, "n3": 0, "pred_cells": [], "w": []})
    for p in pairs:
        if p["variant"]:
            continue
        for c in p["cells"]:
            if c["deg"] != "clean":
                continue
            for m in MATCHERS:
                r = c["matchers"][m]["confirm_lookalike"]
                t = c["matchers"][m]["confirm_lookalike_2of3"]
                for sc in (c["size_class"], "all_sizes"):
                    a = acc[(m, sc)]
                    a["k"] += r["k"]
                    a["n"] += r["n"]
                    a["k3"] += t["k"]
                    a["n3"] += t["n"]
                    a["pred_cells"].append(t["independent_prediction"] * t["n"])
    out = defaultdict(dict)
    for (m, sc), a in sorted(acc.items()):
        pbar = a["k"] / a["n"] if a["n"] else 0.0
        out[m][sc] = {"per_frame": rate(a["k"], a["n"]), "two_of_three_measured": rate(a["k3"], a["n3"]),
                      "two_of_three_from_pooled_rate": p_at_least(2, 3, pbar),
                      "two_of_three_from_per_label_rates": sum(a["pred_cells"]) / a["n3"] if a["n3"] else None,
                      "lofi_2_of_5_from_pooled_rate": p_at_least(2, 5, pbar)}
    return dict(out)


def pooled_repeat(pairs: list[dict]) -> dict:
    """The repeat rate of a wrong read, pooled over pairs (variant excluded), clean, both fonts, per size class:
    P(another frame of the same label gives the identical wrong string | one frame gave a wrong string), with the
    n-weighted mean of the per-cell iid predictions (what independent frames with each cell's own distribution of
    wrong strings would give)."""
    acc = defaultdict(lambda: [0, 0, 0.0])
    for p in pairs:
        if p["variant"]:
            continue
        for c in p["cells"]:
            if c["deg"] != "clean":
                continue
            for shown in ("lookalike", "expected"):
                r = c[f"same_wrong_string_{shown}"]
                if not r["n"]:
                    continue
                for sc in (c["size_class"], "all_sizes"):
                    a = acc[(shown, sc)]
                    a[0] += r["k"]
                    a[1] += r["n"]
                    a[2] += (r["iid_prediction"] or 0.0) * r["n"]
    return {f"{shown} | {sc}": {**rate(k, n), "iid_prediction": w / n if n else None}
            for (shown, sc), (k, n, w) in sorted(acc.items())}


def flag_pairs(pairs: list[dict], thr: float = 0.01) -> list[dict]:
    """Every pair whose silent-confirm rate exceeds thr in any cell under matcher 'norm' or 'lev1'."""
    out = []
    for p in pairs:
        hits = []
        for c in p["cells"]:
            for m in ("norm", "lev1"):
                r = c["matchers"][m]["confirm_lookalike"]
                if r["p"] is not None and r["p"] > thr:
                    hits.append({"matcher": m, "size": c["size"], "h_px": c["h_px"], "font": c["font"],
                                 "deg": c["deg"], "p": r["p"], "ci95": r["ci95"], "n": r["n"]})
        if hits:
            byk = defaultdict(list)
            for h in hits:
                byk[h["matcher"]].append(h)
            out.append({"pair": p["id"], "expected": p["expected"], "lookalike": p["lookalike"],
                        "edit_distance_norm": p["edit_distance_norm"], "variant": p["variant"],
                        "cells_over": {m: len(v) for m, v in byk.items()},
                        "max": {m: max(v, key=lambda x: x["p"]) for m, v in byk.items()},
                        "ci_low_over_threshold": {m: sum(1 for x in v if x["ci95"][0] > thr) for m, v in byk.items()}})
    return out


# ------------------------------------------------------------------------------------------- analysis: values
def _value_block(case: dict, W: list[dict], X: list[dict]) -> dict:
    wr, xr = [r["out"] for r in W], [r["out"] for r in X]
    ex, tol, ed = case["expected"], case["tol"], case["expected_display"]
    b = {"exact_read_wrong": rate(sum(D.norm_text(x) == case["wrong_display"] for x in wr), len(wr)),
         "exact_read_expected": rate(sum(D.norm_text(x) == ed for x in xr), len(xr)),
         "dp_loss_wrong": rate(sum(dp_lost(case["wrong_display"], x) for x in wr), len(wr))
         if "." in case["wrong_display"] else None,
         "dp_loss_expected": rate(sum(dp_lost(ed, x) for x in xr), len(xr)) if "." in ed else None,
         "parsers": {}, "top_reads_wrong": Counter(wr).most_common(3), "top_reads_expected": Counter(xr).most_common(3)}
    for ps in PARSERS:
        vw = [parse(x, ps, ed) for x in wr]
        vx = [parse(x, ps, ed) for x in xr]
        sil = [within(v, ex, tol) for v in vw]
        b["parsers"][ps] = {
            "silent_confirm": rate(sum(sil), len(vw)),
            "silent_confirm_2of3": two_of_three(sil),
            "false_alarm": rate(sum(v is not None and not within(v, ex, tol) for v in vx), len(vx)),
            "confirm_expected": rate(sum(within(v, ex, tol) for v in vx), len(vx)),
            "no_number_wrong": rate(sum(v is None for v in vw), len(vw)),
            "no_number_expected": rate(sum(v is None for v in vx), len(vx)),
        }
    return b


def analyse_values(cases: list[dict], idx: dict, configs: list[str], curve_px: list, n_curve: int) -> dict:
    out_cases = []
    for c in cases:
        cells = []
        for sname, h in c["sizes"].items():
            for style in ("sans", "lcd7"):
                for cfg in configs:
                    W = idx.get(("B", c["wrong_display"], style, "clean", h, cfg))
                    X = idx.get(("B", c["expected_display"], style, "clean", h, cfg))
                    if not W or not X:
                        continue
                    cells.append({"size": sname, "h_px": h, "style": style, "config": cfg,
                                  "primary": style == c["primary_style"],
                                  "headline": cfg == HEADLINE_VALUE_CONFIG[style], **_value_block(c, W, X)})
        out_cases.append({k: c[k] for k in ("id", "kind", "expected", "wrong", "tol", "char_mm", "dist_mm", "steps",
                                            "size_src", "expected_display", "wrong_display", "display_info",
                                            "display_type", "primary_style", "display_src", "sizes")}
                         | {"cells": cells})
    # curves over digit height, pooled over cases. Only the first n_curve renders of a cell are used, so a curve
    # height that equals a design size (n_value renders) does not weight that case more than the others.
    def curve(members: list[tuple[dict, str, str]]) -> list[dict]:
        pts = []
        for h in curve_px:
            agg = defaultdict(lambda: [0, 0])
            for c, style, cfg in members:
                W = [r for r in idx.get(("B", c["wrong_display"], style, "clean", float(h), cfg)) or []
                     if r["i"] < n_curve]
                X = [r for r in idx.get(("B", c["expected_display"], style, "clean", float(h), cfg)) or []
                     if r["i"] < n_curve]
                if not W or not X:
                    continue
                blk = _value_block(c, W, X)
                for key in ("exact_read_wrong", "exact_read_expected", "dp_loss_wrong", "dp_loss_expected"):
                    if blk[key] is not None:
                        agg[key][0] += blk[key]["k"]
                        agg[key][1] += blk[key]["n"]
                for ps in PARSERS:
                    for key in ("silent_confirm", "false_alarm", "no_number_wrong", "no_number_expected"):
                        r = blk["parsers"][ps][key]
                        agg[f"{ps}.{key}"][0] += r["k"]
                        agg[f"{ps}.{key}"][1] += r["n"]
            if agg:
                exact = [agg["exact_read_wrong"][i] + agg["exact_read_expected"][i] for i in (0, 1)]
                dpl = [agg["dp_loss_wrong"][i] + agg["dp_loss_expected"][i] for i in (0, 1)]
                pts.append({"h_px": float(h), "cases": len({id(c) for c, _, _ in members}),
                            "exact_read": rate(*exact), "dp_loss": rate(*dpl),
                            **{k: rate(*v) for k, v in agg.items() if "." in k}})
        return pts

    # per display style x decoder config, every case rendered in that style
    curves = {f"{style} | {cfg}": curve([(c, style, cfg) for c in cases])
              for style in ("sans", "lcd7") for cfg in configs}
    # per display type: the cases of that type, in their primary style, read with that style's headline config
    dtypes = sorted({c["display_type"] for c in cases})
    curves_dt = {}
    for dt in dtypes:
        mem = [(c, c["primary_style"], HEADLINE_VALUE_CONFIG[c["primary_style"]]) for c in cases
               if c["display_type"] == dt and HEADLINE_VALUE_CONFIG[c["primary_style"]] in configs]
        if mem:
            curves_dt[dt] = {"style": mem[0][1], "config": mem[0][2], "case_ids": [c["id"] for c, _, _ in mem],
                             "points": curve(mem)}
    return {"cases": out_cases, "curves": curves, "curves_by_display_type": curves_dt,
            "by_display_type": pooled_values(out_cases), "flagged": flag_values(out_cases)}


def pooled_values(cases: list[dict]) -> dict:
    """Per display style, headline config, size class: silent confirm / false alarm / dp loss, pooled over cases;
    and the same split into 'x10 / x0.1 counter collisions' (wrong digits = expected digits) and the rest."""
    acc = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for c in cases:
        collide = re.sub(r"\D", "", c["expected_display"]) == re.sub(r"\D", "", c["wrong_display"])
        for cell in c["cells"]:
            if not cell["headline"]:
                continue
            sc = size_class(cell["size"])
            for grp in ("all", "digit_collision" if collide else "no_digit_collision"):
                a = acc[(cell["style"], cell["config"], sc, grp)]
                for ps in PARSERS:
                    for key in ("silent_confirm", "false_alarm", "no_number_wrong", "no_number_expected"):
                        r = cell["parsers"][ps][key]
                        a[f"{ps}.{key}"][0] += r["k"]
                        a[f"{ps}.{key}"][1] += r["n"]
                for key in ("dp_loss_wrong", "dp_loss_expected"):
                    if cell[key] is not None:
                        a["dp_loss"][0] += cell[key]["k"]
                        a["dp_loss"][1] += cell[key]["n"]
                a["cells"][0] += 1
    out = {}
    for (style, cfg, sc, grp), a in sorted(acc.items()):
        out[f"{style} | {cfg} | {sc} | {grp}"] = {k: (rate(*v) if k != "cells" else v[0]) for k, v in a.items()}
    return out


def flag_values(cases: list[dict], thr: float = 0.01) -> list[dict]:
    out = []
    for c in cases:
        hits = []
        for cell in c["cells"]:
            for ps in PARSERS:
                r = cell["parsers"][ps]["silent_confirm"]
                if r["p"] is not None and r["p"] > thr:
                    hits.append({"parser": ps, "size": cell["size"], "h_px": cell["h_px"], "style": cell["style"],
                                 "config": cell["config"], "primary": cell["primary"], "headline": cell["headline"],
                                 "p": r["p"], "ci95": r["ci95"], "n": r["n"]})
        if hits:
            out.append({"case": c["id"], "steps": c["steps"], "expected_display": c["expected_display"],
                        "wrong_display": c["wrong_display"], "cells_over": len(hits),
                        "primary_headline_cells_over": sum(1 for h in hits if h["primary"] and h["headline"]),
                        "max": max(hits, key=lambda x: x["p"]),
                        "by_parser": {ps: sum(1 for h in hits if h["parser"] == ps) for ps in PARSERS}})
    return out


# ------------------------------------------------------------------------------------------- output
def _clean(o):
    if isinstance(o, float):
        return None if not math.isfinite(o) else round(o, 5)
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, np.floating):
        return _clean(float(o))
    if isinstance(o, np.integer):
        return int(o)
    return o


def _flat(o) -> bool:
    """A dict or list with no nested dict and only flat lists inside: written on one line."""
    vals = o.values() if isinstance(o, dict) else o
    return all(not isinstance(v, dict) and not (isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v))
               for v in vals)


def _to_json(o, ind: int = 0) -> str:
    if isinstance(o, (dict, list)) and (not o or _flat(o)):
        return json.dumps(o, separators=(", ", ": "))
    pad, pad1 = " " * ind, " " * (ind + 1)
    if isinstance(o, dict):
        return "{\n" + ",\n".join(f"{pad1}{json.dumps(k)}: {_to_json(v, ind + 1)}" for k, v in o.items()) + \
            "\n" + pad + "}"
    if isinstance(o, list):
        return "[\n" + ",\n".join(pad1 + _to_json(v, ind + 1) for v in o) + "\n" + pad + "]"
    return json.dumps(o)


def _dump(path: Path, obj):
    """JSON with one line per innermost record (a rate, a CI): about a third the size of indent=1."""
    path.write_text(_to_json(_clean(obj)) + "\n")


def _meta(args, cfg, ssd, configs, runtimes, n_cells, n_renders, n_ocr) -> dict:
    return {
        "generated": date.today().isoformat(), "base_seed": BASE_SEED, "sizes": cfg,
        "python": platform.python_version(), "cpus": os.cpu_count(), "workers": runtimes.get("collect_workers", args.workers),
        "versions": D.decoder_versions(),
        "seven_segment_model": {k: v for k, v in ssd.items() if k != "dir"} | {
            "file": "7seg.traineddata", "repo": "https://github.com/Shreeshrii/tessdata_ssd",
            "note": "LSTM-only model (version string 4.1.0-rc1-255-g332a1, per scout); 'older best version' in the "
                    "repo README, which says real-life images read better with it than with ssd.traineddata"},
        "fonts": {k: R.font_path(k) for k in ("sans", "mono")},
        "cameras": cameras(),
        "stream": {"width_px": STREAM_W_PX, "f_px": "(width / 2) / tan(HFOV / 2) (bench/README.md, mapping section)"},
        "design_size_method": "calc.metrics.char_px: 2 atan(char_mm / 2 / dist_mm) in deg x camera_ppd (res_h_px / "
                              "hfov_deg), what the simulator uses; at the centre of a rectilinear image it overstates "
                              "the pixels 1.13x at 66 deg (bench/README.md), so the design sizes are optimistic",
        "label_config": {"name": LABEL_CONFIG, "pipeline": "adapt (bench decode.py: upscale to 32 px below 14 px)",
                         "tesseract_args": D.tesseract_args("format", LABEL_WHITELIST)},
        "value_configs": {c: {"traineddata": VALUE_CONFIGS[c][0], "pipeline": VALUE_CONFIGS[c][1],
                              "tesseract_args": tess_args(c, "<scratch tessdata dir>")} for c in configs},
        "headline_value_config": HEADLINE_VALUE_CONFIG, "fit_cap_px": FIT_CAP_PX,
        "degradations": {"clean": "2 DN noise only", "defocus1": "Gaussian sigma 1.0 px",
                         "smear0.3h": "horizontal motion smear 0.3 x cap height", "jpeg30": "JPEG quality 30",
                         "crossed_at": cfg["deg_sizes"]},
        "matchers": {"exact": "D.norm_text equality (whitespace removed, case-sensitive)",
                     "norm": "normalise(): casefold, '|'->1, o->0, i/l->1, keep [0-9a-z]",
                     "lev1": "Levenshtein(normalise(read), normalise(expected)) <= 1",
                     "aware": "lev1 and Levenshtein to expected < Levenshtein to lookalike (normalised)"},
        "parsers": {"strict": "whitespace removed, must match ^(\\d+\\.?\\d*|\\.\\d+)$",
                    "fit": "digits only, decimal point re-inserted at the expected display's position"},
        "outcome_definitions": {
            "confirm_lookalike": "lookalike rendered; a non-empty read the matcher accepts as the EXPECTED label "
                                 "(silent false confirm per frame)",
            "reject_expected": "expected rendered; a non-empty read the matcher rejects (false alarm per frame)",
            "noread": "empty read (bench 'noread')",
            "repeat": "renders 3t, 3t+1, 3t+2 of a cell form a triplet (three frames of one label)",
            "silent_confirm": "wrong value rendered; parsed number within tol of the expected value",
            "false_alarm": "expected value rendered; parsed number outside tol",
            "dp_loss": "shown string has a '.', read non-empty without one"},
        "cells": n_cells, "renders": n_renders, "ocr_calls": n_ocr, "runtime_s": runtimes,
    }


def report(res: dict) -> str:
    """Markdown tables for bench/LOOKALIKE.md."""
    L, V = res["labels"], res["values"]
    lines = []
    f = lambda r: "-" if r is None or r.get("p") is None else \
        f"{100 * r['p']:.1f} [{100 * r['ci95'][0]:.1f}, {100 * r['ci95'][1]:.1f}]"  # noqa: E731

    lines += ["### A1. Silent confirm per pair (lookalike shown, read accepted as the expected label), % [95 % CI]",
              "", f"Clean renders, DejaVu Sans and Sans Mono pooled (n = 2 x {res['meta']['sizes']['n_label']} per "
              "row). d = Levenshtein distance between the normalised strings.", "",
              "| pair | expected / lookalike | d (norm) | size | h px | exact | norm | lev1 | aware | "
              "P(reject \\| expected) lev1 | aware | no read (lookalike) |", "|" + "---|" * 12]
    for p in L["pairs"]:
        for sname in p["sizes"]:
            cs = [c for c in p["cells"] if c["size"] == sname and c["deg"] == "clean"]
            if not cs:
                continue

            def pool(get, cs=cs):
                k = sum(get(c)["k"] for c in cs)
                n = sum(get(c)["n"] for c in cs)
                return rate(k, n)
            row = [p["id"], f"`{p['expected']}` / `{p['lookalike']}`", str(p["edit_distance_norm"]), sname,
                   f"{cs[0]['h_px']:.1f}"]
            row += [f(pool(lambda c, m=m: c["matchers"][m]["confirm_lookalike"])) for m in MATCHERS]
            row += [f(pool(lambda c, m=m: c["matchers"][m]["reject_expected"])) for m in ("lev1", "aware")]
            row += [f(pool(lambda c: c["noread_lookalike"]))]
            lines.append("| " + " | ".join(row) + " |")
    lines += ["", "### A2. Degradations (pairs pooled by normalised edit distance; both fonts)", "",
              "| matcher | d | size | clean | defocus 1 px | smear 0.3 h | JPEG 30 |", "|" + "---|" * 7]
    bd = L["by_edit_distance"]
    for m in MATCHERS:
        for b in ("1", "2", ">=3"):
            for sc in ("design", "stream"):
                cells = [bd[m].get(f"d={b} | {sc} | {deg}") for deg in DEGS]
                if any(cells):
                    lines.append(f"| {m} | {b} | {sc} | " + " | ".join(f(c) for c in cells) + " |")
    lines += ["", "### A3. Pooled by edit distance, clean, per size class", "",
              "| matcher | d | " + " | ".join(["design", "stream", "px8", "px12", "px16", "px20"]) + " |",
              "|" + "---|" * 8]
    for m in MATCHERS:
        for b in ("1", "2", ">=3"):
            cells = [bd[m].get(f"d={b} | {sc} | clean") for sc in ("design", "stream", "px8", "px12", "px16", "px20")]
            if any(cells):
                lines.append(f"| {m} | {b} | " + " | ".join(f(c) for c in cells) + " |")
    fa = L.get("false_alarm_by_edit_distance") or {}
    lines += ["", "### A3b. False alarm (expected label shown, read rejected), pooled by edit distance, clean", "",
              "| matcher | d | " + " | ".join(["design", "stream", "px8", "px12", "px16", "px20"]) + " |",
              "|" + "---|" * 8]
    for m in MATCHERS:
        for b in ("1", "2", ">=3"):
            cells = [fa.get(m, {}).get(f"d={b} | {sc} | clean")
                     for sc in ("design", "stream", "px8", "px12", "px16", "px20")]
            if any(cells):
                lines.append(f"| {m} | {b} | " + " | ".join(f(c) for c in cells) + " |")
    lines += ["", "### A4. Correlated frames (clean, pairs pooled)", "",
              "| matcher | size | per frame | 2 of 3 measured | 2 of 3 from pooled rate | 2 of 3 from per-label rates |",
              "|" + "---|" * 6]
    for m in MATCHERS:
        for sc in ("design", "stream", "px8", "px12", "all_sizes"):
            c = L["correlated_frames"].get(m, {}).get(sc)
            if c:
                lines.append(f"| {m} | {sc} | {f(c['per_frame'])} | {f(c['two_of_three_measured'])} | "
                             f"{100 * c['two_of_three_from_pooled_rate']:.1f} | "
                             f"{100 * c['two_of_three_from_per_label_rates']:.1f} |")
    lines += ["", "### A5. Repeat of a wrong read across frames (clean, pairs pooled, both fonts)", "",
              "| label shown | size | P(identical wrong string in another frame \\| one frame wrong) | "
              "if frames were independent |", "|" + "---|" * 4]
    for key, r in (L.get("repeat_same_wrong") or {}).items():
        shown, sc = key.split(" | ")
        if sc in ("design", "stream", "px8", "px12", "all_sizes"):
            iid = r["iid_prediction"]
            lines.append(f"| {shown} | {sc} | {f(r)} | {'-' if iid is None else f'{100 * iid:.1f}'} |")
    lines += ["", "### B1. Values at the design and stream sizes (headline config per style)", "",
              "| case | shown expected / wrong | style | size | h px | config | silent strict | silent fit | "
              "false alarm strict | no number (wrong) strict | dp loss (wrong) | exact read (expected) |",
              "|" + "---|" * 12]
    for c in V["cases"]:
        for cell in c["cells"]:
            if not cell["headline"]:
                continue
            ps = cell["parsers"]
            star = " (primary)" if cell["primary"] else ""
            lines.append(f"| {c['id']} | `{c['expected_display']}` / `{c['wrong_display']}` | {cell['style']}{star} | "
                         f"{cell['size']} | {cell['h_px']:.1f} | {cell['config']} | {f(ps['strict']['silent_confirm'])}"
                         f" | {f(ps['fit']['silent_confirm'])} | {f(ps['strict']['false_alarm'])} | "
                         f"{f(ps['strict']['no_number_wrong'])} | {f(cell['dp_loss_wrong'])} | "
                         f"{f(cell['exact_read_expected'])} |")
    hdr = ("| h px | exact read | dp loss | silent strict | silent fit | false alarm strict | false alarm fit | "
           "no number (expected) strict |")

    def curve_row(pt):
        return (f"{pt['h_px']:g} | {f(pt['exact_read'])} | {f(pt['dp_loss'])} | {f(pt['strict.silent_confirm'])} | "
                f"{f(pt['fit.silent_confirm'])} | {f(pt['strict.false_alarm'])} | {f(pt['fit.false_alarm'])} | "
                f"{f(pt['strict.no_number_expected'])} |")
    lines += ["", "### B2. Per-display-type curves (each type's cases in its rendered style, headline config)", "",
              "| display type (style, config, cases) " + hdr, "|" + "---|" * 9]
    for dt, cv in (V.get("curves_by_display_type") or {}).items():
        for pt in cv["points"]:
            lines.append(f"| {dt} ({cv['style']}, {cv['config']}, {len(cv['case_ids'])}) | " + curve_row(pt))
    lines += ["", "### B3. Headline cells pooled per display style, size class and digit collision", "",
              "| style / config / size / cases | cells | silent strict | silent fit | false alarm strict | "
              "false alarm fit | no number (wrong) strict | dp loss |", "|" + "---|" * 8]
    for name, a in V["by_display_type"].items():
        lines.append(f"| {name.replace(' | ', ' / ')} | {a['cells']} | {f(a['strict.silent_confirm'])} | "
                     f"{f(a['fit.silent_confirm'])} | {f(a['strict.false_alarm'])} | {f(a['fit.false_alarm'])} | "
                     f"{f(a['strict.no_number_wrong'])} | {f(a.get('dp_loss'))} |")
    lines += ["", "### B4. Per-display-style curves (every case rendered in the style; all decoder configs)", "",
              "| style / config " + hdr, "|" + "---|" * 9]
    for name, pts in V["curves"].items():
        for pt in pts:
            lines.append(f"| {name.replace(' | ', ' / ')} | " + curve_row(pt))
    lines += ["", "### Flagged (silent confirm > 1 % in at least one cell)", ""]
    for fl in L["flagged"]:
        mx = "; ".join(f"{m} max {100 * v['p']:.1f} % [{100 * v['ci95'][0]:.1f}, {100 * v['ci95'][1]:.1f}] "
                       f"({v['size']}, {v['font']}, {v['deg']}, {v['h_px']:.1f} px)" for m, v in fl["max"].items())
        lines.append(f"- label {fl['pair']} `{fl['expected']}` / `{fl['lookalike']}` (d {fl['edit_distance_norm']}):"
                     f" cells over 1 %: {fl['cells_over']}; {mx}")
    for fl in V["flagged"]:
        m = fl["max"]
        lines.append(f"- value {fl['case']} `{fl['expected_display']}` / `{fl['wrong_display']}`: cells over 1 %: "
                     f"{fl['cells_over']} ({fl['by_parser']}), primary-style headline cells: "
                     f"{fl['primary_headline_cells_over']}; max {100 * m['p']:.1f} % [{100 * m['ci95'][0]:.1f}, "
                     f"{100 * m['ci95'][1]:.1f}] ({m['parser']}, {m['style']}, {m['config']}, {m['size']})")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------- plot
def plot(res: dict, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .plots import GRID, MUTED, PALETTE, TEXT, _style
    _style()
    colors = {"exact": PALETTE[0], "norm": PALETTE[1], "lev1": PALETTE[2], "aware": PALETTE[6]}
    marks = {"exact": "o", "norm": "s", "lev1": "D", "aware": "^"}
    pairs = sorted(res["labels"]["pairs"], key=lambda p: (p["edit_distance_norm"], p["id"]))
    fig = plt.figure(figsize=(12, 7.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.35, 1], hspace=0.45, wspace=0.55)
    for col, sc in enumerate(("design", "stream")):
        ax = fig.add_subplot(gs[col, 0])
        ys = np.arange(len(pairs))
        for j, m in enumerate(MATCHERS):
            xs, lo, hi = [], [], []
            for p in pairs:
                cs = [c for c in p["cells"] if c["size_class"] == sc and c["deg"] == "clean"]
                k = sum(c["matchers"][m]["confirm_lookalike"]["k"] for c in cs)
                n = sum(c["matchers"][m]["confirm_lookalike"]["n"] for c in cs)
                pr = k / n if n else np.nan
                ci = S.wilson(k, n)
                xs.append(100 * pr)
                lo.append(100 * (pr - ci[0]))
                hi.append(100 * (ci[1] - pr))
            off = (j - 1.5) * 0.17
            ax.errorbar(xs, ys + off, xerr=[lo, hi], fmt=marks[m], color=colors[m], ms=4.5, lw=1.0,
                        elinewidth=1.0, capsize=0, label=m)
        ax.axvline(1.0, color=MUTED, lw=0.8, ls="--")
        ax.set_xscale("symlog", linthresh=1.0)
        ax.set_xlim(-0.2, 105)
        ax.set_xticks([0, 1, 10, 100])
        ax.set_xticklabels(["0", "1", "10", "100"])
        ax.set_yticks(ys)
        ax.set_yticklabels([f"{p['expected'][:22]} / {p['lookalike'][:18]}  (d{p['edit_distance_norm']})"
                            for p in pairs], fontsize=6.5)
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
        title = "design sizes (LoFi + HiFi full frame)" if sc == "design" else "1920 px stream"
        ax.set_title(f"Label silent confirm per frame, {title}", loc="left")
        ax.set_xlabel("P(lookalike read accepted as the expected label), %  [95 % CI]\nclean renders, both fonts; "
                      "dashed line: 1 %")
        if col == 0:
            ax.legend(loc="lower right", ncol=4, title="matcher", title_fontsize=8)
    V = res["values"]
    dts = V.get("curves_by_display_type") or {}
    dcol = {"counter": (PALETTE[0], "o"), "lcd7": (PALETTE[1], "s"), "oled": (PALETTE[2], "D")}
    series = [(f"{dt} ({cv['style']}, {cv['config']})", cv["points"], *dcol.get(dt, (PALETTE[4], "v")), "-")
              for dt, cv in dts.items()]
    eng7 = V["curves"].get("lcd7 | eng-adaptbin") or []
    panels = [("exact_read", "Value: exact read of the shown value, %",
               series + ([("seven-segment read by eng (contrast)", eng7, PALETTE[3], "^", ":")] if eng7 else [])),
              (None, "Value silent confirm, % (wrong value shown)\nstrict parser solid, 'fit' parser dashed", series)]
    for row, (key, title, ser) in enumerate(panels):
        ax = fig.add_subplot(gs[row, 1])
        for lab, pts, colr, mk, ls in ser:
            if not pts:
                continue
            for k2, ls2, lab2 in ((key, ls, lab),) if key else (("strict.silent_confirm", "-", lab),
                                                                  ("fit.silent_confirm", "--", None)):
                x = [p[("h_px")] for p in pts]
                y = [100 * p[k2]["p"] for p in pts]
                lo = [100 * (p[k2]["p"] - p[k2]["ci95"][0]) for p in pts]
                hi = [100 * (p[k2]["ci95"][1] - p[k2]["p"]) for p in pts]
                ax.errorbar(x, y, yerr=[lo, hi], fmt=mk, ls=ls2, color=colr, ms=4.5, lw=1.6, elinewidth=1.0,
                            capsize=0, label=lab2)
        ax.set_xscale("log")
        ax.minorticks_off()
        ax.set_xticks([6, 8, 12, 16, 24, 32, 48, 64])
        ax.set_xticklabels(["6", "8", "12", "16", "24", "32", "48", "64"])
        ax.set_xlabel("digit height, px  [95 % CI]")
        ax.set_ylim(-3, 103)
        ax.set_title(title, loc="left")
        ax.legend(loc="center right" if row == 0 else "center left", fontsize=7)
    fig.text(0.01, 0.005, "Synthetic renders, ideal optics, Tesseract 5.3.4 (tessdata_fast eng; tessdata_ssd 7seg). "
             f"Seed {res['meta']['base_seed']}. bench/results/lookalike.json", color=MUTED, fontsize=7)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    _ = (GRID, TEXT)


# ------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="tiny n and a few strings, output to a temp dir")
    ap.add_argument("--workers", type=int, default=default_workers())
    ap.add_argument("--out", default=None)
    ap.add_argument("--ssd-dir", default=None, help=f"dir with 7seg.traineddata (else ${SSD_ENV}, else download)")
    ap.add_argument("--no-ssd", action="store_true", help="skip the seven-segment model")
    ap.add_argument("--analyse-only", action="store_true")
    ap.add_argument("--report", action="store_true", help="print the Markdown tables from the results JSON")
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--checkpoint", default=None,
                    help="JSON-lines file (keep it outside the repo): completed jobs are appended, and a rerun with "
                         "the same file skips them (resume after a kill)")
    args = ap.parse_args(argv)
    out = Path(args.out) if args.out else (Path(tempfile.mkdtemp(prefix="lookalike_quick_")) if args.quick
                                           else RESULTS)
    if args.report:
        sys.stdout.write(report(json.loads((out / "lookalike.json").read_text())))
        return
    if not D.have_tesseract():
        print("tesseract not found: nothing to do (run tools/setup.sh)")
        return
    cfg = QUICK if args.quick else FULL
    pairs = label_pairs(cfg["fixed_px"])
    cases = value_cases()
    if cfg["pairs"]:
        pairs = pairs[:cfg["pairs"]]
        cases = cases[:cfg["cases"]]
    ssd = {"available": False, "reason": "--no-ssd"} if args.no_ssd else ensure_ssd(args.ssd_dir)
    configs = [c for c in VALUE_CONFIGS if VALUE_CONFIGS[c][0] == "eng" or ssd.get("available")]
    if not ssd.get("available"):
        print(f"seven-segment model unavailable ({ssd.get('reason')}): values read with eng only")
    cells = build_cells(cfg, pairs, cases)
    raw_path = out / "raw" / "lookalike.csv.gz"
    runtimes = {}
    t0 = time.time()
    if args.analyse_only:
        recs = read_raw(raw_path)
        prev = out / "lookalike.json"
        prev_rt = json.loads(prev.read_text())["meta"]["runtime_s"] if prev.exists() else {}
        runtimes.update({"collect_s": prev_rt.get("collect_s"), "collect_workers": prev_rt.get("collect_workers"),
                         "reanalysed": True})
    else:
        jobs = build_jobs(cells, configs, ssd.get("dir"))
        recs, done_ids, prior_s = [], set(), 0.0
        ck = Path(args.checkpoint) if args.checkpoint else None
        if ck and ck.exists():          # resume: jobs whose records are already in the checkpoint are skipped
            for line in ck.read_text().splitlines():
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue            # a line cut short by a kill
                if "elapsed_s" in d:
                    prior_s = max(prior_s, d["elapsed_s"])
                    continue
                done_ids.add(tuple(d["job"]))
                recs.extend(d["recs"])
        todo = [j for j in jobs if (_key(j["cond"]), j["i0"]) not in done_ids]
        print(f"{len(cells)} cells, {sum(n for _, n in cells.values())} renders, {len(jobs)} jobs "
              f"({len(jobs) - len(todo)} from the checkpoint), {args.workers} workers -> {out}", flush=True)
        ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()
        cv2.setNumThreads(1)
        fh = ck.open("a") if ck else None
        with ctx.Pool(args.workers, initializer=_worker_init) as pool:
            for done, (job, r) in enumerate(pool.imap_unordered(_run_job_tagged, todo), 1):
                recs.extend(r)
                if fh:
                    fh.write(json.dumps({"job": [_key(job["cond"]), job["i0"]], "recs": r}) + "\n")
                    fh.write(json.dumps({"elapsed_s": prior_s + time.time() - t0}) + "\n")
                    fh.flush()
                if done % max(1, len(todo) // 20) == 0 or done == len(todo):
                    print(f"  {done}/{len(todo)} jobs, {time.time() - t0:.0f} s", flush=True)
        if fh:
            fh.close()
        t0 -= prior_s                   # collection time includes the interrupted part
        write_raw(raw_path, recs)
        recs = read_raw(raw_path)
        runtimes["collect_s"] = round(time.time() - t0, 1)
        runtimes["collect_workers"] = args.workers
    t1 = time.time()
    idx = index(recs)
    res = {"labels": analyse_labels(pairs, idx), "values": analyse_values(cases, idx, configs, cfg["curve_px"], cfg["n_curve"])}
    runtimes["analyse_s"] = round(time.time() - t1, 1)
    n_renders = sum(n for _, n in cells.values())
    res = {"meta": _meta(args, cfg, ssd, configs, runtimes, len(cells), n_renders, len(recs)), **res}
    _dump(out / "lookalike.json", res)
    if not args.no_plot:
        plot(json.loads((out / "lookalike.json").read_text()), out / "lookalike.png")
    print(f"wrote {out / 'lookalike.json'} ({runtimes})")


if __name__ == "__main__":
    main()
