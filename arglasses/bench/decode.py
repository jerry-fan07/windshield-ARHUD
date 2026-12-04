"""Decoder wrappers for the perception bench: Tesseract (CLI, batched), OpenCV QR detectors, zxing-cpp.

Outcome of one decode, against the known truth:
  read      the decoded string equals the truth exactly (text: after removing all whitespace; case-sensitive)
  noread    nothing came back (empty string)
  misread   a non-empty string that is not the truth. A misread is what makes the assistant raise a false alarm
            (a right item read as a wrong one) or, rarely, miss an error. For text the bench also reports
  misread_fmt   a misread that still matches the class's expected format (same pattern, e.g. LOT + 6 alnum):
            a format check cannot reject it, so it is the misread that reaches the error checker.
Tesseract's per-word confidence (0-100) is kept so a confidence gate can be evaluated after the run.

Tesseract settings (stated, not tuned per point):
  --oem 1 (LSTM engine; the installed eng.traineddata is the 4.1 MB tessdata_fast model, which has no legacy
  engine), --psm 7 (treat the image as a single text line), --dpi 300 (stops resolution guessing; it did not change
  any result in a pilot), OMP_THREAD_LIMIT=1 (one thread per process; parallelism comes from the bench's pool).
  mode "stock":  nothing else (dictionaries on, all characters allowed).
  mode "format": -c tessedit_char_whitelist=<the class's characters + space> -c load_system_dawg=0
                 -c load_freq_dawg=0
                 (the assistant knows the expected format, so restricting the alphabet and switching off the English
                 word lists is fair).
  pipeline "raw": the crop as rendered.
  pipeline "up": the crop upscaled (bicubic) so that the cap height is 32 px when it is smaller (Tesseract's
           documentation asks for about 10 pt at 300 dpi, i.e. a cap height near 30 px; a text-line detector gives
           the line height the factor is computed from; here it is computed from the rendered cap height).
  pipeline "adapt": "up" only when the cap height is below ADAPT_BELOW_PX (14 px), otherwise "raw". A pilot run
           (seed 20261204, not the published one) showed that "up" helps below ~13-14 px and HURTS above it: on the
           same 100 noisy 30 px lot-number images, raw read 83 and up read 52-54 (both modes); the 14 px threshold
           was chosen from that pilot and the published results use a fresh seed.
  pipeline "adaptbin": "adapt", then a global Otsu threshold (0/255). Used for instrument readings only. In the
           published run, short plain-digit readings ("45.0") lost characters at 18-30 px with raw frames; a
           diagnostic on separate strings (seed 99, 100 readings at 20 px, 2 DN noise) read 75 as rendered, 99
           noise-free, 90 after a 0.7 px Gaussian, 94 after a 3x3 median and 100 after Otsu, so Tesseract (fed
           grey levels) is upset by pixel-level noise on large glyphs. ocr_digits evaluates "adaptbin" on its own
           images as a holdout test of that choice. On lot / part numbers Otsu changed little (checked on separate
           strings), so the text curves do not use it.
"""
from __future__ import annotations

import csv
import functools
import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

TESSERACT = shutil.which("tesseract")
UPSCALE_CAP_PX = 32.0
ADAPT_BELOW_PX = 14.0


# --------------------------------------------------------------------------------------------------- outcomes
def norm_text(s: str) -> str:
    return re.sub(r"\s+", "", s or "")


def outcome(out: str, truth: str, fmt_re: str | None = None, text: bool = True) -> dict:
    """Classify one decode. Returns {"read", "noread", "misread", "misread_fmt"} as 0/1 ints."""
    o, t = (norm_text(out), norm_text(truth)) if text else (out or "", truth)
    read = int(o == t)
    noread = int(o == "")
    mis = int(not read and not noread)
    mis_fmt = int(bool(mis and fmt_re and re.match(fmt_re, o)))
    return {"read": read, "noread": noread, "misread": mis, "misread_fmt": mis_fmt if fmt_re else mis}


# --------------------------------------------------------------------------------------------------- tesseract
@dataclass(frozen=True)
class OcrConfig:
    name: str
    pipeline: str          # "raw" | "up" | "adapt" | "adaptbin"
    mode: str              # "stock" | "format"


OCR_CONFIGS = {
    "raw-stock": OcrConfig("raw-stock", "raw", "stock"),
    "raw-format": OcrConfig("raw-format", "raw", "format"),
    "up-stock": OcrConfig("up-stock", "up", "stock"),
    "up-format": OcrConfig("up-format", "up", "format"),
    "adapt-stock": OcrConfig("adapt-stock", "adapt", "stock"),
    "adapt-format": OcrConfig("adapt-format", "adapt", "format"),
    "adaptbin-stock": OcrConfig("adaptbin-stock", "adaptbin", "stock"),
    "adaptbin-format": OcrConfig("adaptbin-format", "adaptbin", "format"),
}
MAIN_CONFIGS = ["raw-stock", "raw-format", "up-stock", "up-format", "adapt-stock", "adapt-format"]
DIGIT_CONFIGS = MAIN_CONFIGS + ["adaptbin-stock", "adaptbin-format"]
HEADLINE_CONFIG = "adapt-format"


def have_tesseract() -> bool:
    return TESSERACT is not None


@functools.lru_cache(maxsize=None)
def tesseract_info() -> dict:
    if not TESSERACT:
        return {"available": False}
    v = subprocess.run([TESSERACT, "--version"], capture_output=True, text=True)
    first = (v.stdout or v.stderr).splitlines()[0].strip()
    info = {"available": True, "version": first, "binary": TESSERACT}
    langs = subprocess.run([TESSERACT, "--list-langs"], capture_output=True, text=True).stdout.splitlines()
    m = re.search(r'"(.+)"', langs[0]) if langs else None
    if m:
        p = Path(m.group(1)) / "eng.traineddata"
        if p.exists():
            info["eng_traineddata"] = {"path": str(p), "bytes": p.stat().st_size,
                                       "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    return info


def prep_for_ocr(img: np.ndarray, cap_px: float, pipeline: str) -> np.ndarray:
    if (pipeline == "up" and cap_px < UPSCALE_CAP_PX) or \
            (pipeline in ("adapt", "adaptbin") and cap_px < ADAPT_BELOW_PX):
        f = UPSCALE_CAP_PX / cap_px
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    if pipeline == "adaptbin":
        img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return img


def tesseract_args(mode: str, whitelist: str | None) -> list[str]:
    args = ["--oem", "1", "--psm", "7", "--dpi", "300"]
    if mode == "format":
        if whitelist:
            # the space must be whitelisted too: without it Tesseract 5.3.4 merges the line into one word and
            # reports its confidence as 0
            wl = whitelist if " " in whitelist else whitelist + " "
            args += ["-c", f"tessedit_char_whitelist={wl}"]
        args += ["-c", "load_system_dawg=0", "-c", "load_freq_dawg=0"]
    return args


def _tmp_root() -> str | None:
    return "/dev/shm" if os.path.isdir("/dev/shm") and os.access("/dev/shm", os.W_OK) else None


def ocr_batch(images: list[np.ndarray], args: list[str]) -> list[tuple[str, float]]:
    """Run Tesseract once over many single-line images. Returns [(text, min word confidence or -1)] per image.

    Batching (an image-list file) avoids paying Tesseract's ~90 ms start-up per image; every image is still a
    separate page, recognised independently.
    """
    if not images:
        return []
    if not TESSERACT:
        raise RuntimeError("tesseract not found: run tools/setup.sh")
    env = dict(os.environ, OMP_THREAD_LIMIT="1", OMP_NUM_THREADS="1")
    with tempfile.TemporaryDirectory(dir=_tmp_root()) as d:
        paths = []
        for i, im in enumerate(images):
            p = os.path.join(d, f"{i:05d}.png")
            cv2.imwrite(p, im)
            paths.append(p)
        lst = os.path.join(d, "list.txt")
        Path(lst).write_text("\n".join(paths) + "\n")
        base = os.path.join(d, "out")
        r = subprocess.run([TESSERACT, lst, base, *args, "tsv"], capture_output=True, text=True, env=env)
        tsv = Path(base + ".tsv")
        if r.returncode != 0 or not tsv.exists():
            raise RuntimeError(f"tesseract failed: {r.stderr[-500:]}")
        words: dict[int, list[tuple[str, float]]] = defaultdict(list)
        pages = set()
        with tsv.open(newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
                pg = int(row["page_num"])
                pages.add(pg)
                if row["level"] == "5" and (row.get("text") or "").strip():
                    words[pg].append((row["text"], float(row["conf"])))
    if len(pages) != len(images):
        # page bookkeeping went wrong: fall back to one call per image (slow but certain)
        return [ocr_batch([im], args)[0] for im in images] if len(images) > 1 else [("", -1.0)]
    out = []
    for i in range(1, len(images) + 1):
        w = words.get(i, [])
        out.append((" ".join(t for t, _ in w), min((c for _, c in w), default=-1.0)))
    return out


# --------------------------------------------------------------------------------------------------- codes
@functools.lru_cache(maxsize=None)
def _cv_qr():
    return cv2.QRCodeDetector()


@functools.lru_cache(maxsize=None)
def _cv_qr_aruco():
    return cv2.QRCodeDetectorAruco()


def decode_cv_qr(img: np.ndarray) -> str:
    try:
        txt, _, _ = _cv_qr().detectAndDecode(img)
    except cv2.error:
        return ""
    return txt or ""


def decode_cv_qr_aruco(img: np.ndarray) -> str:
    try:
        txt, _, _ = _cv_qr_aruco().detectAndDecode(img)
    except cv2.error:
        return ""
    return txt or ""


def decode_zxing(img: np.ndarray, fmt_name: str) -> str:
    import zxingcpp
    fmt = getattr(zxingcpp.BarcodeFormat, fmt_name)
    res = zxingcpp.read_barcodes(img, formats=fmt)
    return res[0].text if res else ""


def code_decoders(symb: str) -> dict:
    """Decoders that apply to a symbology: name -> callable(img) -> str.

    OpenCV 4.12's cv2.barcode.BarcodeDetector decodes only EAN-8/13 and UPC-A/E (it localises Code 128 but returns
    an empty string), and OpenCV has no DataMatrix decoder, so those use zxing-cpp only.
    """
    from .render import SYMBOLOGIES, have_zxing
    fmt_name = SYMBOLOGIES[symb][0]
    d = {}
    if symb == "qr":
        d["opencv"] = decode_cv_qr
        d["opencv_aruco"] = decode_cv_qr_aruco
    if have_zxing():
        d["zxing"] = lambda im, f=fmt_name: decode_zxing(im, f)
    return d


def upscale3(img: np.ndarray) -> np.ndarray:
    return cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)


def decoder_versions() -> dict:
    import importlib.metadata as md
    out = {"opencv": cv2.__version__, "tesseract": tesseract_info()}
    for pkg in ("zxing-cpp", "numpy", "Pillow", "scipy"):
        try:
            out[pkg] = md.version(pkg)
        except md.PackageNotFoundError:
            out[pkg] = None
    return out
