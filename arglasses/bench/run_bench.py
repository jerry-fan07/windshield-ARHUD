"""Run the synthetic perception bench and write bench/results/*.json, *.png and raw per-decode records.

    cd arglasses
    python3 -m bench.run_bench                    # everything (about 10-15 min on 4 CPUs)
    python3 -m bench.run_bench --only ocr_main    # one experiment (its analysis may need ocr_main results)
    python3 -m bench.run_bench --quick            # smoke run, tiny n, writes to a temp dir
    python3 -m bench.run_bench --analyse-only     # refit + replot from bench/results/raw/*.csv.gz

Experiments (each a separate results file):
  ocr_main      text strings vs cap height (4-30 px), 2 fonts x 3 string classes x 4 Tesseract configs
  ocr_digits    instrument readings (seven-segment LCD and plain digits) vs digit height
  ocr_degrade   defocus, motion blur (horizontal, vertical), noise, JPEG, contrast at cap heights 12, 16, 24 px
  ocr_repeat    3 independent frames of the same string: are misreads repeatable (do they survive k-of-n voting)?
  codes_main    QR, DataMatrix (tube, part), Code 128 vs pixels per module (0.8-6), aligned and rotated
  codes_degrade the same degradations for codes at 2, 3, 4 px per module
Seeds: every sample's generator is seeded from (BASE_SEED, experiment, condition, sample index), so results do
not depend on the number of workers or the order jobs finish.
"""
from __future__ import annotations

import os

# One thread per worker process: the pool supplies the parallelism. Set before numpy / OpenCV load.
for _v in ("OMP_NUM_THREADS", "OMP_THREAD_LIMIT", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import csv
import gzip
import io
import json
import math
import multiprocessing as mp
import platform
import re
import sys
import tempfile
import time
import zlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import cv2
import numpy as np

from . import decode as D
from . import render as R
from . import stats as S

BASE_SEED = 20261205   # 20261204 was the pilot run that chose the "adapt" OCR threshold (see decode.py)
HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
GUESS_KEYS = ("ocr_logistic_width_px", "barcode_min_ppm", "misread_base", "defocus_px_factor", "blur_frac_max")


def current_guesses() -> dict:
    """The simulator's current values (read only): assistant/sim/model.yaml and requirements ocr_min_px, plus the
    constants hard-coded in assistant/sim/perception.py. Missing files give an empty dict entry, not an error."""
    out = {"barcode_logistic_width_ppm (hard-coded in perception.py)": 0.4}
    try:
        import yaml
        m = yaml.safe_load((HERE.parent / "assistant" / "sim" / "model.yaml").read_text())
        out.update({k: m[k]["v"] for k in GUESS_KEYS if k in m})
        r = yaml.safe_load((HERE.parent / "requirements" / "requirements.yaml").read_text())
        out["ocr_min_px (requirements.yaml; the centre of the sim's OCR logistic)"] = r["reference"]["ocr_min_px"]
    except Exception as e:  # noqa: BLE001 - the bench must run without the rest of the program
        out["error"] = repr(e)
    return out

H_LIST = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 30]
PPM_LIST = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5, 4.0, 5.0, 6.0]
PPM_MAX_C128 = 4.0      # a 200-module Code 128 at 6 ppm is a 1300 px wide crop; the curve is flat well before 4
OCR_DEGRADE_H = [12, 16, 24]
CODE_DEGRADE_PPM = [2.0, 3.0, 4.0]
CONTRAST_REF = R.FULL_CONTRAST_DN

# sweep name -> (levels in severity order, how a level becomes a Degrade, x used for fits, x label)
OCR_SWEEPS = {
    "defocus": [0, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0],          # Gaussian sigma, px
    "motion_h": [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.25, 1.5],         # smear length / cap height
    "motion_v": [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.25, 1.5],
    "noise": [2, 4, 8, 12, 16, 24, 32, 48],                                    # sigma, DN (8-bit)
    "jpeg": [0, 90, 75, 60, 50, 40, 30, 20, 10],                               # quality; 0 = lossless
    "contrast": [195, 128, 96, 64, 48, 32, 24, 16, 8],                         # paper - ink, DN
}
CODE_SWEEPS = {
    "defocus": [0, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0],               # sigma, px
    "motion_h": [0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0],                  # smear length / module
    "noise": [2, 4, 8, 16, 24, 32, 48, 64],
    "jpeg": [0, 75, 50, 30, 20, 10, 5],
    "contrast": [195, 96, 48, 32, 24, 16, 8],
}
SWEEP_UNITS = {
    "defocus": "Gaussian defocus sigma (px)",
    "motion_h": "horizontal motion smear (fraction of {unit})",
    "motion_v": "vertical motion smear (fraction of {unit})",
    "noise": "sensor noise sigma (DN of 255)",
    "jpeg": "JPEG quality (0 = lossless)",
    "contrast": "paper - ink contrast (DN of 255)",
}

FULL = dict(n_main=100, n_digits=100, n_deg=50, n_rep=100, n_codes=150, n_code_deg=60, B_head=1000, B=400,
            h_list=H_LIST, ppm_list=PPM_LIST, deg_h=OCR_DEGRADE_H, deg_ppm=CODE_DEGRADE_PPM,
            rep_h=[6, 8, 10, 12, 16, 24], levels="all")
# --quick: a smoke run other agents use as a check; a few conditions, tiny n, finishes in a few minutes
QUICK = dict(n_main=4, n_digits=4, n_deg=3, n_rep=3, n_codes=4, n_code_deg=3, B_head=20, B=10,
             h_list=[4, 8, 12, 20, 30], ppm_list=[1.0, 1.5, 2.0, 3.0, 5.0], deg_h=[12], deg_ppm=[3.0],
             rep_h=[8, 16], levels="ends+mid")
CHUNK = 50

ALL_EXPS = ["ocr_main", "ocr_digits", "ocr_degrade", "ocr_repeat", "codes_main", "codes_degrade"]
FOLD = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1", "|": "1", "S": "5", "B": "8"})


# =================================================================================================== jobs
def _key(cond: dict) -> str:
    return json.dumps({k: v for k, v in sorted(cond.items()) if k not in ("configs", "pipelines")}, sort_keys=True)


def sample_rng(exp: str, cond: dict, i: int, *extra: int) -> np.random.Generator:
    return np.random.default_rng([BASE_SEED, zlib.crc32(exp.encode()), zlib.crc32(_key(cond).encode()), i, *extra])


def ocr_degrade_of(sweep: str, level: float, h: float) -> R.Degrade:
    d = R.CLEAN
    if sweep == "defocus":
        return d.with_(defocus_sigma_px=float(level))
    if sweep == "motion_h":
        return d.with_(motion_px=float(level) * h, motion_angle_deg=0.0)
    if sweep == "motion_v":
        return d.with_(motion_px=float(level) * h, motion_angle_deg=90.0)
    if sweep == "noise":
        return d.with_(noise_dn=float(level))
    if sweep == "jpeg":
        return d.with_(jpeg_quality=None if level == 0 else int(level))
    if sweep == "contrast":
        return d.with_(contrast_dn=float(level))
    return d


def code_degrade_of(sweep: str, level: float, ppm: float) -> R.Degrade:
    if sweep == "motion_h":
        return R.CLEAN.with_(motion_px=float(level) * ppm, motion_angle_deg=0.0)
    return ocr_degrade_of(sweep, level, ppm)


def _levels(levels: list, cfg: dict) -> list:
    if cfg["levels"] == "all" or len(levels) <= 3:
        return list(levels)
    return [levels[0], levels[len(levels) // 2], levels[-1]]


def build_jobs(exps: list[str], cfg: dict) -> list[dict]:
    jobs = []

    def add(exp, cond, n):
        for i0 in range(0, n, CHUNK):
            jobs.append({"exp": exp, "cond": cond, "i0": i0, "n": min(CHUNK, n - i0)})

    if "ocr_main" in exps:
        for style in ("sans", "mono"):
            for cls in ("lot", "pn", "conf"):
                for h in cfg["h_list"]:
                    add("ocr_main", {"style": style, "cls": cls, "h": h, "configs": list(D.MAIN_CONFIGS)},
                        cfg["n_main"])
    if "ocr_digits" in exps:
        for style in ("lcd7", "sans"):
            for h in cfg["h_list"]:
                add("ocr_digits", {"style": style, "cls": "digits", "h": h, "configs": list(D.DIGIT_CONFIGS)},
                    cfg["n_digits"])
    if "ocr_degrade" in exps:
        for sweep, levels in OCR_SWEEPS.items():
            for h in cfg["deg_h"]:
                for lv in _levels(levels, cfg):
                    for cls in ("lot", "pn"):
                        add("ocr_degrade", {"style": "sans", "cls": cls, "h": h, "sweep": sweep, "level": lv,
                                            "configs": [D.HEADLINE_CONFIG]}, cfg["n_deg"])
    if "ocr_repeat" in exps:
        for cls in ("lot", "pn", "conf"):
            for h in cfg["rep_h"]:
                add("ocr_repeat", {"style": "sans", "cls": cls, "h": h, "frames": 3,
                                   "configs": ["adapt-format", "adapt-stock"]}, cfg["n_rep"])
    if "codes_main" in exps:
        for symb in R.SYMBOLOGIES:
            for orient in ("aligned", "rotated"):
                for ppm in cfg["ppm_list"]:
                    if symb == "c128" and ppm > PPM_MAX_C128:
                        continue
                    add("codes_main", {"symb": symb, "orient": orient, "ppm": ppm, "pipelines": ["raw", "up3"]},
                        cfg["n_codes"])
    if "codes_degrade" in exps:
        for sweep, levels in CODE_SWEEPS.items():
            for symb in ("qr", "dm_tube", "c128"):
                for ppm in cfg["deg_ppm"]:
                    for lv in _levels(levels, cfg):
                        add("codes_degrade", {"symb": symb, "orient": "rotated", "ppm": ppm, "sweep": sweep,
                                              "level": lv, "pipelines": ["raw"]}, cfg["n_code_deg"])
    return jobs


def _ocr_records(exp, cond, samples):
    """samples: list of (i, frame, truth, img, h_act). Runs every config of cond, returns records."""
    out = []
    cls = cond["cls"]
    wl = R.CLASS_INFO[cls][1]
    for cname in cond["configs"]:
        c = D.OCR_CONFIGS[cname]
        ims = [D.prep_for_ocr(img, h_act, c.pipeline) for (_, _, _, img, h_act) in samples]
        res = D.ocr_batch(ims, D.tesseract_args(c.mode, wl))
        for (i, fr, truth, _, h_act), (txt, conf) in zip(samples, res):
            o = D.outcome(txt, truth, R.format_regex(cls, truth))
            out.append({"exp": exp, **{k: v for k, v in cond.items() if k != "configs"}, "config": cname,
                        "i": i, "frame": fr, "h_act": round(h_act, 4), "truth": truth, "out": D.norm_text(txt),
                        "conf": round(conf, 2), **o})
    return out


def run_job(job: dict) -> list[dict]:
    exp, cond = job["exp"], job["cond"]
    idx = range(job["i0"], job["i0"] + job["n"])
    if exp in ("ocr_main", "ocr_digits", "ocr_degrade"):
        deg = ocr_degrade_of(cond.get("sweep", ""), cond.get("level", 0), cond["h"])
        samples = []
        for i in idx:
            rng = sample_rng(exp, cond, i)
            truth = R.make_string(cond["cls"], rng)
            img, h_act = R.render_text(truth, cond["h"], rng, style=cond["style"], deg=deg)
            samples.append((i, 0, truth, img, h_act))
        return _ocr_records(exp, cond, samples)
    if exp == "ocr_repeat":
        samples = []
        for i in idx:
            truth = R.make_string(cond["cls"], sample_rng(exp, cond, i))
            for fr in range(cond["frames"]):
                img, h_act = R.render_text(truth, cond["h"], sample_rng(exp, cond, i, fr + 1), style=cond["style"])
                samples.append((i, fr, truth, img, h_act))
        return _ocr_records(exp, cond, samples)
    if exp in ("codes_main", "codes_degrade"):
        symb, ppm = cond["symb"], cond["ppm"]
        deg = code_degrade_of(cond.get("sweep", ""), cond.get("level", 0), ppm)
        decs = D.code_decoders(symb)
        if exp == "codes_degrade" and symb == "qr":
            decs.pop("opencv_aruco", None)
        out = []
        for i in idx:
            rng = sample_rng(exp, cond, i)
            content = R.code_content(symb, rng)
            mods = R.code_modules(content, symb)
            if cond["orient"] == "aligned":
                rot = 0.0
            elif symb == "c128":
                rot = float(rng.uniform(-5, 5))
            else:
                rot = float(rng.uniform(0, 90))
            img, ppm_act = R.render_code(mods, ppm, rng, deg=deg, rot_deg=rot)
            for pipe in cond["pipelines"]:
                im = D.upscale3(img) if pipe == "up3" else img
                for dname, fn in decs.items():
                    txt = fn(im)
                    o = D.outcome(txt, content, None, text=False)
                    out.append({"exp": exp, **{k: v for k, v in cond.items() if k != "pipelines"}, "pipeline": pipe,
                                "decoder": dname, "i": i, "rot": round(rot, 3), "truth": content, "out": txt, **o})
        return out
    raise ValueError(exp)


def _worker_init():
    cv2.setNumThreads(1)          # OpenCV's own thread pool would oversubscribe the CPUs next to the pool


def default_workers() -> int:
    return max(1, (os.cpu_count() or 1) - 2)   # leave two CPUs for whatever else runs on the machine


# =================================================================================================== raw records
RAW_FIELDS = {
    "ocr": ["exp", "style", "cls", "h", "sweep", "level", "frames", "config", "i", "frame", "h_act", "truth", "out",
            "conf", "read", "noread", "misread", "misread_fmt"],
    "codes": ["exp", "symb", "orient", "ppm", "sweep", "level", "pipeline", "decoder", "i", "rot", "truth", "out",
              "read", "noread", "misread", "misread_fmt"],
}


def _sort_key(r):
    return tuple(str(r.get(k, "")) if not isinstance(r.get(k), (int, float)) else f"{float(r[k]):012.4f}"
                 for k in ("style", "symb", "cls", "orient", "sweep", "config", "pipeline", "decoder", "h", "ppm",
                           "level", "i", "frame"))


def write_raw(path: Path, recs: list[dict], kind: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = RAW_FIELDS[kind]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in sorted(recs, key=_sort_key):
        w.writerow(r)
    with open(path, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
        gz.write(buf.getvalue().encode())


def read_raw(path: Path) -> list[dict]:
    num = {"h", "level", "frames", "i", "frame", "h_act", "conf", "read", "noread", "misread", "misread_fmt", "ppm",
           "rot"}
    out = []
    with gzip.open(path, "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            d = {}
            for k, v in r.items():
                if v == "":
                    continue
                if k in num:
                    f = float(v)
                    d[k] = int(f) if k in ("read", "noread", "misread", "misread_fmt", "i", "frame", "frames") else f
                else:
                    d[k] = v
            if "truth" in r:
                d["truth"] = r["truth"]
            if "out" in r:
                d["out"] = r["out"] or ""
            out.append(d)
    return out


# =================================================================================================== aggregation
def counts(recs: list[dict]) -> dict:
    n = len(recs)
    c = {k: sum(r[k] for r in recs) for k in ("read", "noread", "misread", "misread_fmt")}
    out = {"n": n}
    for k, v in c.items():
        out[k] = v
        out[f"{k}_rate"] = v / n if n else None
        out[f"{k}_ci95"] = list(S.wilson(v, n))
    if recs and "conf" in recs[0]:
        fold = sum(1 for r in recs if (r.get("out") or "").translate(FOLD) == D.norm_text(r["truth"]).translate(FOLD))
        out["read_folded"] = fold
        out["read_folded_rate"] = fold / n if n else None
    return out


def group(recs, keys):
    g = defaultdict(list)
    for r in recs:
        g[tuple(r.get(k) for k in keys)].append(r)
    return g


def _pool_fit(args):
    x, k, n, plateau, decreasing, B, seed = args
    return S.bootstrap_logistic(x, k, n, plateau=plateau, decreasing=decreasing, B=B, seed=seed)


def _pool_half(args):
    x, k, n, frac, B, seed = args
    return S.bootstrap_half_point(x, k, n, frac=frac, B=B, seed=seed)


def run_fits(tasks: list[tuple], pool, fn=_pool_fit):
    return pool.map(fn, tasks) if pool is not None else [fn(t) for t in tasks]


def confusions(recs, min_h=16, top=12):
    sub = Counter()
    length = 0
    n = 0
    for r in recs:
        if r.get("h", 0) < min_h or not r["misread"]:
            continue
        t, o = D.norm_text(r["truth"]), r["out"]
        n += 1
        if len(t) == len(o):
            for a, b in zip(t, o):
                if a != b:
                    sub[f"{a}->{b}"] += 1
        else:
            length += 1
    return {"misreads": n, "length_changed": length, "substitutions": sub.most_common(top), "min_h_px": min_h}


# =================================================================================================== analyses
def _fit_block(points_by_x, B, seed, pool_tasks, decreasing=False):
    xs = sorted(points_by_x)
    x = [float(v) for v in xs]
    k = [points_by_x[v]["read"] for v in xs]
    n = [points_by_x[v]["n"] for v in xs]
    pool_tasks.append((x, k, n, False, decreasing, B, seed))
    pool_tasks.append((x, k, n, True, decreasing, B, seed + 1))


def _misread_above(recs, x_key, x_ref, label):
    sel = [r for r in recs if r[x_key] >= x_ref - 1e-9]
    c = counts(sel)
    return {"rule": label, "x_min": x_ref, "n": c["n"], "misread_rate": c["misread_rate"],
            "misread_ci95": c["misread_ci95"], "misread_fmt_rate": c["misread_fmt_rate"],
            "misread_fmt_ci95": c["misread_fmt_ci95"], "noread_rate": c["noread_rate"], "read_rate": c["read_rate"]}


def _well_resolved(fit3, x_max, fallback, x_key="h"):
    v = fit3["x0.99"]["v"]
    if v is not None and v <= x_max:
        return math.ceil(v * 2) / 2, f"{x_key} >= logistic3 x99 ({v:.2f}), rounded up to 0.5"
    return fallback, f"x99 not reached within the tested range (ceiling {fit3['pmax']['v']:.3f}); " \
                     f"{x_key} >= {fallback} used as the well-resolved plateau"


FOLD = str.maketrans({"O": "0", "I": "1", "l": "1"})


def _folded(recs):
    """Read rate if O/0 and I/l/1 are treated as the same character: what a checker that compares the read with an
    EXPECTED value (and accepts these look-alikes) would see. Not a read of an unknown value."""
    n = len(recs)
    k = sum(1 for r in recs if D.norm_text(r["out"]).translate(FOLD) == D.norm_text(r["truth"]).translate(FOLD))
    return {"n": n, "folded_read_rate": k / n if n else None, "folded_read_ci95": list(S.wilson(k, n)),
            "folding": "O=0, I=l=1"}


def _conf_gate(recs, gates=(0, 50, 70, 80, 90)):
    n = len(recs)
    out = []
    for g in gates:
        rd = sum(1 for r in recs if r["read"] and r["conf"] >= g)
        mf = sum(1 for r in recs if r["misread_fmt"] and r["conf"] >= g)
        out.append({"min_word_conf": g, "n": n, "read_kept_rate": rd / n if n else None,
                    "misread_fmt_rate": mf / n if n else None, "misread_fmt_ci95": list(S.wilson(mf, n))})
    return out


def analyse_text_curves(recs, styles, groups, cfg, pool, seed0, headline):
    """Shared by ocr_main and ocr_digits. groups: name -> list of classes pooled."""
    points = []
    by = group(recs, ["style", "cls", "config", "h"])
    for (style, cls, conf, h), rr in sorted(by.items()):
        points.append({"style": style, "cls": cls, "config": conf, "h_px": h,
                       "h_px_achieved_mean": round(float(np.mean([r["h_act"] for r in rr])), 4), **counts(rr)})
    fit_keys, tasks = [], []
    seed = seed0
    for style in styles:
        for gname, classes in groups.items():
            for conf in D.OCR_CONFIGS:
                sel = [r for r in recs if r["style"] == style and r["cls"] in classes and r["config"] == conf]
                if not sel:
                    continue
                byh = {h: counts(rr) for (h,), rr in group(sel, ["h"]).items()}
                B = cfg["B_head"] if (style, gname, conf) == headline else cfg["B"]
                _fit_block(byh, B, seed, tasks)
                fit_keys.append((style, gname, conf, sel))
                seed += 2
    res = run_fits(tasks, pool)
    fits = []
    for j, (style, gname, conf, sel) in enumerate(fit_keys):
        f2, f3 = res[2 * j], res[2 * j + 1]
        h_ref, rule = _well_resolved(f3, max(r["h"] for r in sel), 20)
        n_h = len({r["h"] for r in sel})
        fits.append({"style": style, "classes": gname, "config": conf, "n_per_point": len(sel) // n_h,
                     "logistic2": f2, "logistic3": f3,
                     "misread_well_resolved": _misread_above(sel, "h", h_ref, rule),
                     "confidence_gate_well_resolved": _conf_gate([r for r in sel if r["h"] >= h_ref]),
                     "lookalikes_folded_well_resolved": _folded([r for r in sel if r["h"] >= h_ref]),
                     "confusions_h16plus": confusions(sel, 16)})
    return points, fits


def analyse_ocr_main(recs, cfg, pool):
    groups = {"lot": ["lot"], "pn": ["pn"], "conf": ["conf"], "lot+pn": ["lot", "pn"]}
    points, fits = analyse_text_curves(recs, ["sans", "mono"], groups, cfg, pool, 1000,
                                       ("sans", "lot+pn", D.HEADLINE_CONFIG))
    return {"points": points, "fits": fits,
            "headline": {"style": "sans", "classes": "lot+pn", "config": D.HEADLINE_CONFIG}}


def analyse_ocr_digits(recs, cfg, pool):
    points, fits = analyse_text_curves(recs, ["lcd7", "sans"], {"digits": ["digits"]}, cfg, pool, 2000,
                                       ("lcd7", "digits", D.HEADLINE_CONFIG))
    return {"points": points, "fits": fits}


def _sweep_x(sweep, level, h):
    """Numeric severity for fits: defocus sigma px, motion fraction, noise DN, JPEG 100-q (lossless 0),
    contrast stops below full (log2(195 / C))."""
    if sweep == "jpeg":
        return 0.0 if level == 0 else 100.0 - level
    if sweep == "contrast":
        return math.log2(CONTRAST_REF / level)
    return float(level)


def _x_to_level(sweep, x):
    if x is None:
        return None
    if sweep == "jpeg":
        return 100.0 - x
    if sweep == "contrast":
        return CONTRAST_REF / 2 ** x
    return x


def _level_view(sweep, hp: dict) -> dict:
    """A half / 90 % point in the sweep's own units. Contrast and JPEG levels fall as severity rises, so their CI
    and bracket are re-ordered to ascending numbers; a None bound is beyond the most severe level tested."""
    def to_levels(pair):
        if pair is None:
            return None
        a, b = (_x_to_level(sweep, v) for v in pair)
        return [b, a] if sweep in ("jpeg", "contrast") else [a, b]
    return {**hp, "level": _x_to_level(sweep, hp["v"]), "level_ci95": to_levels(hp["ci95"]),
            "bracket_levels": to_levels(hp.get("bracket"))}


def analyse_degrade(recs, sweeps, size_key, sizes, cfgs, series_keys, pool, seed0, B):
    """Per (series, size, sweep): points, model-free half / 90 % points with bootstrap CIs, and for blur sweeps a
    decreasing logistic3 fit."""
    points, curves = [], []
    tasks_h, tasks_f, keys = [], [], []
    seed = seed0
    by = group(recs, series_keys + [size_key, "sweep"])
    for key, rr in sorted(by.items(), key=lambda kv: tuple(str(v) for v in kv[0])):
        *ser, size, sweep = key
        levels = sweeps[sweep]
        byl = group(rr, ["level"])
        xs, ks, ns = [], [], []
        for lv in levels:
            sel = byl.get((float(lv),)) or byl.get((lv,))
            if not sel:
                continue
            c = counts(sel)
            points.append({**dict(zip(series_keys, ser)), size_key: size, "sweep": sweep, "level": lv,
                           "x": _sweep_x(sweep, lv, size), **c})
            xs.append(_sweep_x(sweep, lv, size))
            ks.append(c["read"])
            ns.append(c["n"])
        if len(xs) < 3:
            continue
        keys.append((dict(zip(series_keys, ser)), size, sweep, xs, ks, ns))
        tasks_h.append((xs, ks, ns, 0.5, B, seed))
        tasks_h.append((xs, ks, ns, 0.9, B, seed + 1))
        tasks_f.append((xs, ks, ns, True, True, B, seed + 2) if sweep in ("defocus", "motion_h", "motion_v")
                       else None)
        seed += 3
    rh = run_fits(tasks_h, pool, _pool_half)
    rf_tasks = [t for t in tasks_f if t is not None]
    rf = iter(run_fits(rf_tasks, pool))
    for j, (ser, size, sweep, xs, ks, ns) in enumerate(keys):
        h50, h90 = rh[2 * j], rh[2 * j + 1]
        cur = {**ser, size_key: size, "sweep": sweep, "baseline_read_rate": ks[0] / ns[0],
               "half_point": _level_view(sweep, h50), "ninety_point": _level_view(sweep, h90)}
        if tasks_f[j] is not None:
            cur["logistic3_decreasing"] = next(rf)
        curves.append(cur)
    return points, curves


def analyse_ocr_degrade(recs, cfg, pool, main: dict | None):
    for r in recs:
        r["cls_group"] = "lot+pn"
    points, curves = analyse_degrade(recs, OCR_SWEEPS, "h", OCR_DEGRADE_H, None, ["config", "cls_group"], pool, 3000,
                                     cfg["B"])
    out = {"points": points, "curves": curves}
    # equivalent-size models for blur, against the clean curve of the same pipeline from ocr_main
    if main:
        for conf in (D.HEADLINE_CONFIG,):
            f3 = next((f["logistic3"] for f in main["fits"] if f["style"] == "sans" and f["classes"] == "lot+pn"
                       and f["config"] == conf), None)
            if f3 is None:
                continue
            clean = {"x50": f3["x50"]["v"], "w": f3["w"]["v"], "pmax": f3["pmax"]["v"]}
            for sweep in ("defocus", "motion_h", "motion_v"):
                pts = [p for p in points if p["config"] == conf and p["sweep"] == sweep]
                h = [p["h"] for p in pts]
                blur = [p["level"] * (1 if sweep == "defocus" else p["h"]) for p in pts]
                k = [p["read"] for p in pts]
                n = [p["n"] for p in pts]
                m_abs = S.fit_equiv_size(h, blur, k, n, clean, relative=False, B=cfg["B"], seed=11)
                m_rel = S.fit_equiv_size(h, blur, k, n, clean, relative=True, B=cfg["B"], seed=12)
                table = []
                for p in pts:
                    rate = p["read_rate"]
                    heq = S.x_at(rate, clean["x50"], clean["w"], clean["pmax"]) if 0 < rate < clean["pmax"] else None
                    table.append({"h": p["h"], "level": p["level"], "read_rate": rate,
                                  "h_equivalent": heq, "factor": None if heq is None else heq / p["h"]})
                out.setdefault("equivalent_size", []).append({
                    "config": conf, "sweep": sweep, "clean_curve": clean,
                    "blur_unit": "sigma px" if sweep == "defocus" else "smear length px",
                    "absolute_model": m_abs, "relative_model": m_rel,
                    "preferred": "absolute" if m_abs["nll"] < m_rel["nll"] else "relative",
                    "delta_nll": abs(m_abs["nll"] - m_rel["nll"]), "per_point": table})
    return out


def analyse_ocr_repeat(recs, cfg):
    out = []
    for (cls, h, conf), rr in sorted(group(recs, ["cls", "h", "config"]).items()):
        strings = group(rr, ["i"])
        n = len(strings)
        frame_read = sum(r["read"] for r in rr)
        frame_mis = sum(r["misread"] for r in rr)
        frame_misfmt = sum(r["misread_fmt"] for r in rr)
        conf_read = conf_mis = conf_misfmt = 0
        pair_mis = pair_same = 0
        for _, fr in strings.items():
            fr = sorted(fr, key=lambda r: r["frame"])
            cnt = Counter(r["out"] for r in fr if r["out"])
            truth = D.norm_text(fr[0]["truth"])
            if sum(1 for r in fr if r["read"]) >= 2:
                conf_read += 1
            wrong = [(o, c) for o, c in cnt.items() if o != truth and c >= 2]
            if wrong:
                conf_mis += 1
                if any(re.match(R.format_regex(cls, fr[0]["truth"]), o) for o, _ in wrong):
                    conf_misfmt += 1
            if fr[0]["misread"]:
                pair_mis += 1
                if fr[1]["out"] == fr[0]["out"]:
                    pair_same += 1
        nf = len(rr)
        p = frame_read / nf
        out.append({"cls": cls, "h": h, "config": conf, "strings": n, "frames": nf,
                    "frame_read_rate": p, "frame_misread_rate": frame_mis / nf,
                    "frame_misread_fmt_rate": frame_misfmt / nf,
                    "two_of_three_read": conf_read / n, "two_of_three_read_ci95": list(S.wilson(conf_read, n)),
                    "two_of_three_read_if_independent": 3 * p * p * (1 - p) + p ** 3,
                    "two_of_three_same_misread": conf_mis / n,
                    "two_of_three_same_misread_ci95": list(S.wilson(conf_mis, n)),
                    "two_of_three_same_misread_fmt": conf_misfmt / n,
                    "two_of_three_same_misread_fmt_ci95": list(S.wilson(conf_misfmt, n)),
                    "p_frame2_repeats_frame1_misread": pair_same / pair_mis if pair_mis else None,
                    "frame1_misreads": pair_mis})
    return {"rows": out}


def analyse_codes_main(recs, cfg, pool):
    points = []
    by = group(recs, ["symb", "orient", "decoder", "pipeline", "ppm"])
    for (symb, orient, dec, pipe, ppm), rr in sorted(by.items()):
        points.append({"symb": symb, "orient": orient, "decoder": dec, "pipeline": pipe, "ppm": ppm, **counts(rr)})
    keys, tasks = [], []
    seed = 5000
    for (symb, orient, dec, pipe), rr in sorted(group(recs, ["symb", "orient", "decoder", "pipeline"]).items()):
        byx = {p: counts(r2) for (p,), r2 in group(rr, ["ppm"]).items()}
        head = (orient == "rotated" and pipe == "raw")
        _fit_block(byx, cfg["B_head"] if head else cfg["B"], seed, tasks)
        keys.append((symb, orient, dec, pipe, rr))
        seed += 2
    res = run_fits(tasks, pool)
    fits = []
    for j, (symb, orient, dec, pipe, rr) in enumerate(keys):
        c = counts(rr)
        fits.append({"symb": symb, "orient": orient, "decoder": dec, "pipeline": pipe,
                     "logistic2": res[2 * j], "logistic3": res[2 * j + 1],
                     "misread_all_points": {"n": c["n"], "misread": c["misread"], "misread_rate": c["misread_rate"],
                                            "misread_ci95": c["misread_ci95"]}})
    return {"points": points, "fits": fits}


def analyse_codes_degrade(recs, cfg, pool):
    points, curves = analyse_degrade(recs, CODE_SWEEPS, "ppm", CODE_DEGRADE_PPM, None, ["symb", "decoder"], pool,
                                     7000, cfg["B"])
    for c in curves:
        if c["sweep"] == "defocus" and c["half_point"]["v"] is not None:
            c["half_point"]["sigma_per_module"] = c["half_point"]["v"] / c["ppm"]
    return {"points": points, "curves": curves}


# =================================================================================================== summary
def _fmt_ci(d, nd=2):
    if d is None or d.get("v") is None:
        return "not reached"
    lo, hi = (d.get("ci95") or [None, None])
    f = lambda v: "n/r" if v is None else f"{v:.{nd}f}"  # noqa: E731
    return f"{d['v']:.{nd}f} [{f(lo)}, {f(hi)}]"


def build_summary(res: dict, meta: dict) -> dict:
    """The candidate model.yaml values and the evidence behind each."""
    s = {"meta": meta, "candidates": {}}
    main = res.get("ocr_main")
    if main:
        hc = main.get("headline", {}).get("config", D.HEADLINE_CONFIG)
        f = next(x for x in main["fits"] if x["style"] == "sans" and x["classes"] == "lot+pn"
                 and x["config"] == hc)
        s["candidates"]["ocr_min_px"] = {
            "meaning_in_sim": "centre (50 % point) of the per-frame OCR logistic in perception.p_text_frame",
            "value": f["logistic2"]["x50"], "model": "logistic2", "curve": f"sans, lot+pn, {hc}",
            "also": {"logistic3_x50": f["logistic3"]["x50"], "logistic3_pmax": f["logistic3"]["pmax"],
                     "h90_logistic3": f["logistic3"]["x0.9"], "h99_logistic3": f["logistic3"]["x0.99"],
                     "h90_logistic2": f["logistic2"]["x0.9"], "h99_logistic2": f["logistic2"]["x0.99"]},
            "src": "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
        s["candidates"]["ocr_logistic_width_px"] = {
            "value": f["logistic2"]["w"], "model": "logistic2", "curve": f"sans, lot+pn, {hc}",
            "also": {"logistic3_w": f["logistic3"]["w"]},
            "src": "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
        s["candidates"]["misread_base"] = {
            "meaning_in_sim": "per-frame misread of a well-resolved string",
            "value_format_gated": {"v": f["misread_well_resolved"]["misread_fmt_rate"],
                                   "ci95": f["misread_well_resolved"]["misread_fmt_ci95"]},
            "value_any_wrong_string": {"v": f["misread_well_resolved"]["misread_rate"],
                                       "ci95": f["misread_well_resolved"]["misread_ci95"]},
            "rule": f["misread_well_resolved"]["rule"], "n": f["misread_well_resolved"]["n"],
            "per_class": {x["classes"]: {"fmt": x["misread_well_resolved"]["misread_fmt_rate"],
                                         "fmt_ci95": x["misread_well_resolved"]["misread_fmt_ci95"],
                                         "rule": x["misread_well_resolved"]["rule"]}
                          for x in main["fits"] if x["style"] == "sans" and x["config"] == hc},
            "src": "derived: bench/results/ocr_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
    deg = res.get("ocr_degrade")
    if deg:
        cur = {(c["config"], c["h"], c["sweep"]): c for c in deg["curves"]}
        s["candidates"]["blur_frac_max"] = {
            "meaning_in_sim": "OCR fails when motion blur exceeds this share of the character height",
            "half_point_by_h": {f"{d}@{h}px": cur[(D.HEADLINE_CONFIG, h, d)]["half_point"]
                                for d in ("motion_h", "motion_v") for h in OCR_DEGRADE_H
                                if (D.HEADLINE_CONFIG, h, d) in cur},
            "src": "derived: bench/results/ocr_degrade.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
        eq = {(e["config"], e["sweep"]): e for e in deg.get("equivalent_size", [])}
        e = eq.get((D.HEADLINE_CONFIG, "defocus"))
        s["candidates"]["defocus_px_factor"] = {
            "meaning_in_sim": "an out-of-focus character resolves like one this much smaller",
            "sigma_half_point_by_h": {f"{h}px": cur[(D.HEADLINE_CONFIG, h, "defocus")]["half_point"]
                                      for h in OCR_DEGRADE_H if (D.HEADLINE_CONFIG, h, "defocus") in cur},
            "equivalent_size_model": e and {k: e[k] for k in ("absolute_model", "relative_model", "preferred",
                                                                "delta_nll")},
            "src": "derived: bench/results/ocr_degrade.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
    codes = res.get("codes_main")
    if codes:
        tab = {}
        for f in codes["fits"]:
            if f["orient"] == "rotated":
                tab[f"{f['symb']}/{f['decoder']}/{f['pipeline']}"] = {
                    "ppm50_logistic2": f["logistic2"]["x50"], "w_logistic2": f["logistic2"]["w"],
                    "ppm99_logistic2": f["logistic2"]["x0.99"], "ppm99_logistic3": f["logistic3"]["x0.99"],
                    "pmax_logistic3": f["logistic3"]["pmax"], "misread": f["misread_all_points"]}
        s["candidates"]["barcode_min_ppm"] = {
            "meaning_in_sim": "centre of the per-frame 2D-code logistic in perception.p_barcode_frame (width fixed "
                              "at 0.4 ppm in the code)",
            "by_symbology_decoder_pipeline": tab,
            "src": "derived: bench/results/codes_main.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"}
    s["current_values"] = current_guesses()
    s["suggested"] = suggested_values(res)
    return s


def _src(name):
    return f"derived: bench/results/{name}.json (synthetic render bench, Tesseract 5.3.4 / OpenCV 4.12)"


def suggested_values(res: dict) -> dict:
    """The values bench/README.md suggests for the simulator, each traced to one fit in one results file.

    Synthetic best case: every value is what the decoder does with ideal optics (see the README's gaps table).
    """
    out = {}
    main, deg, codes, rep = (res.get(k) for k in ("ocr_main", "ocr_degrade", "codes_main", "ocr_repeat"))
    if main:
        fit = {(f["style"], f["classes"], f["config"]): f for f in main["fits"]}
        head = fit[("sans", "lot+pn", D.HEADLINE_CONFIG)]
        pn, lot = fit[("sans", "pn", D.HEADLINE_CONFIG)], fit[("sans", "lot", D.HEADLINE_CONFIG)]
        pn_raw = fit[("sans", "pn", "raw-stock")]
        out["ocr_x50_px"] = {
            "v": head["logistic3"]["x50"], "curve": f"sans, lot+pn, {D.HEADLINE_CONFIG}, logistic3",
            "replaces": "the sim's centre, now requirements ocr_min_px (12); a new model.yaml constant",
            "digits_only_strings": pn["logistic3"]["x50"], "no_upscaling_raw_stock_digits_only": pn_raw["logistic3"]["x50"],
            "src": _src("ocr_main")}
        out["ocr_logistic_width_px"] = {
            "v": head["logistic3"]["w"], "curve": f"sans, lot+pn, {D.HEADLINE_CONFIG}, logistic3",
            "digits_only_strings_logistic2": pn["logistic2"]["w"],
            "no_upscaling_raw_stock_digits_only": pn_raw["logistic3"]["w"],
            "note": "the h grid is 1 px at 4-14 px, so widths below about 0.5 px are not resolved by the grid",
            "src": _src("ocr_main")}
        out["ocr_pmax"] = {
            "v": lot["logistic3"]["pmax"], "curve": f"sans, lot (random A-Z0-9), {D.HEADLINE_CONFIG}, logistic3",
            "digits_only_strings": pn["logistic3"]["pmax"], "lot+pn": head["logistic3"]["pmax"],
            "replaces": "nothing: the sim's logistic has no ceiling; a new model.yaml constant", "src": _src("ocr_main")}
        out["misread_base"] = {
            "v": {"v": pn["misread_well_resolved"]["misread_fmt_rate"],
                  "ci95": pn["misread_well_resolved"]["misread_fmt_ci95"]},
            "curve": f"sans, pn (digits-only part numbers), {D.HEADLINE_CONFIG}, format-valid misread per frame",
            "n": pn["misread_well_resolved"]["n"], "rule": pn["misread_well_resolved"]["rule"],
            "random_A-Z0-9_strings": {"v": lot["misread_well_resolved"]["misread_fmt_rate"],
                                      "ci95": lot["misread_well_resolved"]["misread_fmt_ci95"],
                                      "n": lot["misread_well_resolved"]["n"]},
            "lot+pn": {"v": head["misread_well_resolved"]["misread_fmt_rate"],
                       "ci95": head["misread_well_resolved"]["misread_fmt_ci95"], "n": head["misread_well_resolved"]["n"]},
            "src": _src("ocr_main")}
        if rep:
            rr = [r for r in rep["rows"] if r["cls"] == "lot" and r["config"] == D.HEADLINE_CONFIG and r["h"] >= 10]
            k = sum(round(r["p_frame2_repeats_frame1_misread"] * r["frame1_misreads"]) for r in rr
                    if r["p_frame2_repeats_frame1_misread"] is not None)
            n = sum(r["frame1_misreads"] for r in rr if r["p_frame2_repeats_frame1_misread"] is not None)
            out["misread_base"]["repeat_probability_lot_h10plus"] = {
                "v": k / n if n else None, "ci95": list(S.wilson(k, n)), "n_first_frame_misreads": n,
                "meaning": "P(frame 2 gives the same wrong string | frame 1 misread): misreads are not independent "
                           "across frames, so k-of-n voting does not square them away", "src": _src("ocr_repeat")}
    if deg:
        cur = {(c["config"], c["h"], c["sweep"]): c for c in deg["curves"]}
        hp = [cur[k]["half_point"] for k in cur if k[0] == D.HEADLINE_CONFIG and k[2] in ("motion_h", "motion_v")]
        vals = sorted(h["v"] for h in hp if h["v"] is not None)
        los = [h["ci95"][0] for h in hp if h["ci95"][0] is not None]
        his = [h["ci95"][1] for h in hp if h["ci95"][1] is not None]
        n9 = [cur[k]["ninety_point"]["v"] for k in cur if k[0] == D.HEADLINE_CONFIG
              and k[2] in ("motion_h", "motion_v") and cur[k]["ninety_point"]["v"] is not None]
        out["blur_frac_max"] = {
            "v": float(np.median(vals)) if vals else None,
            "definition": "smear length / cap height at which the exact-read rate falls to half its unblurred value "
                          f"(model.yaml's definition); median of the {len(vals)} half points (h "
                          f"{', '.join(f'{h:g}' for h in sorted({k[1] for k in cur}))} px; horizontal, vertical)",
            "half_points_range": [min(vals), max(vals)] if vals else None,
            "envelope_of_their_ci95": [min(los), max(his)] if los else None,
            "ninety_percent_points_range": [min(n9), max(n9)] if n9 else None, "src": _src("ocr_degrade")}
        eq = {(e["config"], e["sweep"]): e for e in deg.get("equivalent_size", [])}
        e = eq.get((D.HEADLINE_CONFIG, "defocus"))
        if e:
            s0 = e["absolute_model"]["scale"]
            out["defocus_equiv_scale_px"] = {
                "v": s0, "replaces": "defocus_px_factor (a constant factor; the factor depends on the blur in px, "
                                     "which depends on distance)",
                "model": "px_eff = px / sqrt(1 + (sigma_px / v)^2), Gaussian defocus sigma in px",
                "gof_p": e["absolute_model"]["gof_p"],
                "sigma_px_equivalent_to_factor_0.3": s0["v"] * math.sqrt(1 / 0.3 ** 2 - 1),
                "src": _src("ocr_degrade")}
        em = [eq.get((D.HEADLINE_CONFIG, w)) for w in ("motion_h", "motion_v")]
        if all(em):
            out["motion_equiv_scale_px"] = {
                "v": em[0]["absolute_model"]["scale"],
                "model": "px_eff = px / sqrt(1 + (L_px / v)^2), L = smear length in px (v: horizontal smear)",
                "vertical": em[1]["absolute_model"]["scale"],
                "gof_p": {"horizontal": em[0]["absolute_model"]["gof_p"], "vertical": em[1]["absolute_model"]["gof_p"]},
                "replaces": "optionally the blur_frac_max step", "src": _src("ocr_degrade")}
    if codes:
        fit = {(f["symb"], f["decoder"], f["pipeline"], f["orient"]): f for f in codes["fits"]}
        dm = fit.get(("dm_tube", "zxing", "raw", "rotated"))
        if dm:
            out["barcode_min_ppm"] = {
                "v": dm["logistic2"]["x50"], "curve": "DataMatrix 12x12 (tube ID), zxing-cpp, raw frame, random "
                                                      "rotation, logistic2 (the sim's form)",
                "width_ppm": dm["logistic2"]["w"], "ppm99": dm["logistic2"]["x0.99"],
                "others": {f"{k[0]}/{k[1]}/{k[2]}": {"ppm50": f["logistic2"]["x50"], "w": f["logistic2"]["w"]}
                           for k, f in fit.items() if k[3] == "rotated"},
                "src": _src("codes_main")}
            out["barcode_logistic_width_ppm"] = {
                "v": dm["logistic2"]["w"], "curve": out["barcode_min_ppm"]["curve"],
                "replaces": "the width 0.4 hard-coded in perception.p_barcode_frame; a new model.yaml constant",
                "src": _src("codes_main")}
    return out


# =================================================================================================== main
def _meta(args, cfg, runtimes):
    try:
        import zxingcpp  # noqa: F401
        zx = True
    except ImportError:
        zx = False
    return {"generated": date.today().isoformat(), "base_seed": BASE_SEED, "sizes": cfg,
            "python": platform.python_version(), "cpus": os.cpu_count(), "workers": args.workers,
            "versions": D.decoder_versions(), "zxing_available": zx,
            "fonts": {k: R.font_path(k) for k in ("sans", "mono")},
            "render": {"ink_dn": R.INK_DN, "paper_dn": R.PAPER_DN, "base_noise_dn": R.BASE_NOISE_DN,
                       "supersample": R.SS, "text_margin": "max(cap px, 6) px", "codes_pad_px": 6.0,
                       "rotation": "aligned: 0 deg; rotated: 2D codes U(0, 90) deg, Code 128 U(-5, 5) deg"},
            "tesseract_args": {m: D.tesseract_args(m, "<class whitelist>") for m in ("stock", "format")},
            "ocr_upscale_cap_px": D.UPSCALE_CAP_PX, "ocr_adapt_below_px": D.ADAPT_BELOW_PX,
            "ocr_headline_config": D.HEADLINE_CONFIG, "runtime_s": runtimes}


def _dump(path: Path, obj):
    def clean(o):
        if isinstance(o, float):
            return None if not math.isfinite(o) else round(o, 6)
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating,)):
            return clean(float(o))
        if isinstance(o, (np.integer,)):
            return int(o)
        return o
    path.write_text(json.dumps(clean(obj), indent=1) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default=",".join(ALL_EXPS))
    ap.add_argument("--quick", action="store_true", help="tiny n, output to a temp dir unless --out is given")
    ap.add_argument("--workers", type=int, default=default_workers(),
                    help="pool size (default: CPUs - 2, min 1); every worker and subprocess is single-threaded")
    ap.add_argument("--out", default=None)
    ap.add_argument("--analyse-only", action="store_true", help="refit and replot from the raw records")
    ap.add_argument("--no-plots", action="store_true")
    args = ap.parse_args(argv)
    cfg = QUICK if args.quick else FULL
    out = Path(args.out) if args.out else (Path(tempfile.mkdtemp(prefix="bench_quick_")) if args.quick else RESULTS)
    out.mkdir(parents=True, exist_ok=True)
    exps = [e for e in args.only.split(",") if e]
    for e in exps:
        if e not in ALL_EXPS:
            sys.exit(f"unknown experiment {e}; choose from {ALL_EXPS}")
    if not D.have_tesseract() and any(e.startswith("ocr") for e in exps):
        print("tesseract not found: skipping OCR experiments (run tools/setup.sh)")
        exps = [e for e in exps if not e.startswith("ocr")]
    if not R.have_zxing():
        print("zxing-cpp not installed: DataMatrix and Code 128 are skipped; QR uses OpenCV only "
              "(pip install zxing-cpp)")
        for s in ("dm_tube", "dm_part", "c128"):
            R.SYMBOLOGIES.pop(s, None)

    runtimes = {}
    recs_by_exp: dict[str, list] = {}
    ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()
    cv2.setNumThreads(1)
    with ctx.Pool(args.workers, initializer=_worker_init) as pool:
        for exp in exps:
            kind = "codes" if exp.startswith("codes") else "ocr"
            raw_path = out / "raw" / f"{exp}.csv.gz"
            t0 = time.time()
            if args.analyse_only:
                recs = read_raw(raw_path)
                prev = out / f"{exp}.json"       # keep the collection time of the run that made the raw records
                prev_rt = (json.loads(prev.read_text())["meta"]["runtime_s"].get(exp, {}) if prev.exists() else {})
                runtimes[exp] = {"collect_s": prev_rt.get("collect_s"), "reanalysed": True}
                recs_by_exp[exp] = recs
                continue
            else:
                jobs = build_jobs([exp], cfg)
                recs = []
                done = 0
                for r in pool.imap_unordered(run_job, jobs):
                    recs.extend(r)
                    done += 1
                    if done % max(1, len(jobs) // 10) == 0 or done == len(jobs):
                        print(f"  {exp}: {done}/{len(jobs)} jobs, {time.time() - t0:.0f} s", flush=True)
                write_raw(raw_path, recs, kind)
                recs = read_raw(raw_path)        # analyse exactly what was written
            runtimes[exp] = {"collect_s": round(time.time() - t0, 1)}
            recs_by_exp[exp] = recs

        results = {}
        for exp in exps:
            t0 = time.time()
            recs = recs_by_exp[exp]
            if exp == "ocr_main":
                results[exp] = analyse_ocr_main(recs, cfg, pool)
            elif exp == "ocr_digits":
                results[exp] = analyse_ocr_digits(recs, cfg, pool)
            elif exp == "ocr_degrade":
                main_res = results.get("ocr_main")
                if main_res is None and (out / "ocr_main.json").exists():
                    main_res = json.loads((out / "ocr_main.json").read_text())
                results[exp] = analyse_ocr_degrade(recs, cfg, pool, main_res)
            elif exp == "ocr_repeat":
                results[exp] = analyse_ocr_repeat(recs, cfg)
            elif exp == "codes_main":
                results[exp] = analyse_codes_main(recs, cfg, pool)
            elif exp == "codes_degrade":
                results[exp] = analyse_codes_degrade(recs, cfg, pool)
            runtimes[exp]["analyse_s"] = round(time.time() - t0, 1)

    meta = _meta(args, cfg, runtimes)
    for exp, r in results.items():
        r["meta"] = {**meta, "experiment": exp, "raw_records": f"raw/{exp}.csv.gz"}
        _dump(out / f"{exp}.json", r)
    # summary from whatever results exist in the output dir (so a partial rerun keeps the others)
    allres = {}
    for exp in ALL_EXPS:
        p = out / f"{exp}.json"
        if p.exists():
            allres[exp] = json.loads(p.read_text())
    _dump(out / "summary.json", build_summary(allres, meta))
    if not args.no_plots:
        from . import plots
        plots.make_all(out, allres)
    print(f"results in {out}")
    for exp, rt in runtimes.items():
        print(f"  {exp}: {rt}")
    return out


if __name__ == "__main__":
    main()
