"""PP-OCR bench (backlog B-64 part, feeds B-29): the designs' own OCR family read the silent-confirm bench's cells.

The silent-confirm bench (bench/lookalike.py, bench/LOOKALIKE.md) read the procedures' labels, their lookalikes and the
instrument values with Tesseract 5.3.4. Both designs read text with PaddleOCR instead (LoFi: PP-OCRv5 mobile det + rec
under ncnn; HiFi: PP-OCRv6, tiny cited for OCR time). This module renders the same cells with the same seeds
(bench/lookalike.py sample_rng: the clean LoFi and stream cells are the very images Tesseract read) and reads them
with PP-OCR models that ship inside PyPI wheels, on CPU with onnxruntime. Nothing is downloaded at run time.

    cd arglasses
    python3 -m bench.ppocr                      # full run -> bench/results/ppocr/ppocr.json, raw.csv.gz
    python3 -m bench.ppocr --quick              # smoke run (n 6, 3 pairs, 2 value cases), output to a temp dir
    python3 -m bench.ppocr --analyse-only       # re-analyse bench/results/ppocr/raw.csv.gz
    python3 -m bench.ppocr --report             # the Markdown tables of bench/PPOCR.md, from ppocr.json
    python3 -m bench.ppocr --checkpoint FILE    # append finished jobs to FILE (JSON lines); a rerun skips them
    python3 -m bench.ppocr --checkpoint FILE --checkpoint-only   # finalise from FILE, running no new job

Models (MODELS; each file's sha256 is pinned and checked before use):
  ppocrv4_mobile  PP-OCRv4 mobile det + rec as bundled in rapidocr-onnxruntime 1.4.4 (RapidAI's ONNX conversion; the
                  mixed Chinese/English ppocr_keys_v1 dictionary). A PROXY: neither design runs v4.
  ppocrv5_mobile  PP-OCRv5 mobile det + rec as bundled in onnxocr 4.0.0 (RapidAI's ONNX conversion, sha256 equal to
                  RapidAI's ch_PP-OCRv5_*_mobile files; not byte-identical to PaddlePaddle's own ONNX export). The
                  model family LoFi runs (under ncnn, not onnxruntime).
  ppocrv6_tiny    PP-OCRv6 tiny det + rec as bundled in onnxocr 4.0.0 (byte-identical to PaddlePaddle's official
                  PP-OCRv6_tiny_det_onnx / PP-OCRv6_tiny_rec_onnx on Hugging Face). The model HiFi's params cite
                  for OCR time; the HiFi design names no OCR runtime or precision on its Orin NX (ASSUMED: TensorRT
                  FP16). This bench runs onnxruntime FP32 on x86.

Pipelines:
  system    what the designs run: text detection (DB) on the rendered label placed on a paper canvas at native scale
            (padded to >= 64 px and a multiple of 32, so the PaddleX resize is the identity), DB post-process with the
            PaddleX OCR pipeline settings (thresh 0.3, box_thresh 0.6, unclip_ratio 1.5, no dilation, 'fast' score;
            https://raw.githubusercontent.com/PaddlePaddle/PaddleX/develop/paddlex/configs/pipelines/OCR.yaml), each
            box cropped (get_rotate_crop_image) and recognised, boxes read top-to-bottom, left-to-right and joined
            with a space. No text-line orientation classifier, no score threshold (PaddleX text_rec_score_thresh 0).
  rec_crop  recognition only, on exactly the crop Tesseract read (the render with its white margin of max(h, 6) px
            on every side). A paired comparison with the Tesseract bench and a crop-margin sensitivity check; clean
            label cells at the LoFi size only (REC_CROP_SIZES).
Recognition is PaddleOCR's predict_rec for one crop: BGR, height 48, width ceil(48 w / h) but at least 320 (zero
padding on the right), (x / 255 - 0.5) / 0.5, CTC greedy decode with ['blank'] + dictionary + [' '] (as
rapidocr-onnxruntime 1.4.4 ch_ppocr_rec). Detection pre-processing is PaddleOCR's NormalizeImage (ImageNet mean / std,
scale 1 / 255). Every crop is run alone (batch 1), so a read does not depend on its batch neighbours.

Matching. Reads are Unicode NFKC-normalised (the v4 dictionary emits U+3000 and full-width forms), then judged by
bench/lookalike.py match() unchanged: exact (whitespace removed, case-sensitive), norm (casefold, O = 0, I = l = 1,
alphanumerics only), lev1 (normalised Levenshtein <= 1), aware (lev1 and strictly closer to the expected label than
to the step's lookalike). Values use bench/lookalike.py parse() (strict, fit).

Cells. Labels: the 17 procedure pairs of bench/lookalike.py label_pairs() plus its derived AN3-5A / AN3-4A variant,
both strings, at the LoFi design size, the HiFi design size and the 1920 px stream size (design_px, stream_px), DejaVu
Sans and Sans Mono, clean and Gaussian defocus sigma 1.0 px (the bench's 'defocus1'). Values: the 15 value_cases(),
expected and wrong display strings, in each display's primary style (counter and OLED as DejaVu Sans digits, LCDs as
the drawn seven-segment), at the same three sizes, clean only (the degrade setting and the second style were dropped
for values to keep n >= 200 inside one session, as the item spec allows). n 201 renders per cell (67 triplets),
seeded by bench/lookalike.py sample_rng. Every pixel height is pinned to bench/results/lookalike.json (the cycle-2
cameras; pinned_pairs, pinned_cases), so each cell holds the very images the Tesseract cell was read from.

These are synthetic renders (ideal optics, flat targets, DejaVu fonts, 2 DN noise) read on an x86 CPU with
onnxruntime FP32: not a measurement of a head camera, of ncnn on a Pi 5 or of any runtime on an Orin NX.

Supplement (cycle-3 fixer pass, `--supplement`; bench/results/ppocr/supplement.json, supplement_raw.csv.gz):
  det_post   the DB post-process settings of the LoFi's cited ncnn ports and of v6 tiny's own inference.yml
             (DET_POSTS), on v5m and v6t: every label string at the LoFi size and the short codes at the HiFi size,
             both fonts, clean, the same images as the main run (the 'paddlex_1.5' row must reproduce it).
  hifi_rev2  v6t only, at the sizes the live HiFi rev-2 camera gives (OAK-FFC IMX378, 4056 px over 69 deg:
             bench/lookalike.py design_px('hifi') and stream_px(69 deg)), labels clean and defocus1, values clean.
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
import sys
import tempfile
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import cv2
import numpy as np

from . import decode as D
from . import lookalike as LA
from . import render as R

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "ppocr"
TESS_JSON = HERE / "results" / "lookalike.json"

# ------------------------------------------------------------------------------------------- models
# Every file is located inside an installed wheel (importlib.metadata) and its sha256 checked; nothing is fetched.
MODELS = {
    "ppocrv4_mobile": {
        "label": "PP-OCRv4 mobile (proxy)",
        "dist": "rapidocr-onnxruntime", "dist_version": "1.4.4",
        "wheel_sha256": "971d7d5f223a7a808662229df1ef69893809d8457d834e6373d3854bc1782cbf",
        "det": ("rapidocr_onnxruntime/models/ch_PP-OCRv4_det_infer.onnx",
                "d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9"),
        "rec": ("rapidocr_onnxruntime/models/ch_PP-OCRv4_rec_infer.onnx",
                "48fc40f24f6d2a207a2b1091d3437eb3cc3eb6b676dc3ef9c37384005483683b"),
        "chars": "onnx-metadata",
        "provenance": "RapidAI ONNX conversion of PP-OCRv4 mobile (sha256 equal to RapidAI's registry entries "
                      "ch_PP-OCRv4_det_mobile / ch_PP-OCRv4_rec_mobile, per the cycle-3 scout); mixed Chinese/English "
                      "ppocr_keys_v1 dictionary (6,623 entries) embedded in the rec file",
        "design_role": "proxy: neither design runs PP-OCRv4",
    },
    "ppocrv5_mobile": {
        "label": "PP-OCRv5 mobile (LoFi family)",
        "dist": "onnxocr", "dist_version": "4.0.0",
        "wheel_sha256": "71c570a347ec688cd47dbc400c77e9abcbd3f48e497519234e0f5ce575c5845b",
        "det": ("onnxocr/models/ppocrv5/det/det.onnx",
                "4d97c44a20d30a81aad087d6a396b08f786c4635742afc391f6621f5c6ae78ae"),
        "rec": ("onnxocr/models/ppocrv5/rec/rec.onnx",
                "5825fc7ebf84ae7a412be049820b4d86d77620f204a041697b0494669b1742c5"),
        "chars": "onnx-metadata",
        "provenance": "RapidAI ONNX conversion of PP-OCRv5 mobile (sha256 equal to RapidAI's ch_PP-OCRv5_det_mobile / "
                      "ch_PP-OCRv5_rec_mobile; NOT byte-identical to PaddlePaddle's PP-OCRv5_mobile_rec_onnx, numeric "
                      "equivalence unchecked); ppocrv5_dict (18,383 entries) embedded in the rec file",
        "design_role": "LoFi runs PP-OCRv5 mobile det + rec under ncnn on the Pi 5 (Qengineering "
                       "PaddleOCR-Lite-Document README; designs/lofi/params.yaml latency.ocr_detect)",
    },
    "ppocrv6_tiny": {
        "label": "PP-OCRv6 tiny (HiFi citation)",
        "dist": "onnxocr", "dist_version": "4.0.0",
        "wheel_sha256": "71c570a347ec688cd47dbc400c77e9abcbd3f48e497519234e0f5ce575c5845b",
        "det": ("onnxocr/models/ppocrv6/tiny/det/det.onnx",
                "193bab7a04fca699a6c82e6abb5b81bdb28177f0abd4062552b04908dafb19f8"),
        "rec": ("onnxocr/models/ppocrv6/tiny/rec/rec.onnx",
                "9ef676d6ed3c88256a2d92c640c44f25b0c40947e111b14b8be8f594091563e6"),
        "chars": ("onnxocr/models/ppocrv6/tiny/rec/inference.yml",
                  "32c85d25fe160a0326dafc932332bb15c20df4cff0b5b814b7676ec7bb5abb5b"),
        "provenance": "byte-identical (sha256) to PaddlePaddle's official Hugging Face repos PP-OCRv6_tiny_det_onnx and "
                      "PP-OCRv6_tiny_rec_onnx (inference.onnx, read 2026-12-05); dictionary (6,904 entries) from the "
                      "model's own inference.yml PostProcess.character_dict",
        "design_role": "HiFi params cite PP-OCRv6 tiny for OCR time only (designs/hifi/params.yaml latency.ocr, an "
                       "A100 figure); the HiFi design names no OCR model, runtime or precision on its Orin NX "
                       "(ASSUMED: TensorRT FP16)",
    },
}
MODEL_ORDER = ("ppocrv4_mobile", "ppocrv5_mobile", "ppocrv6_tiny")
SHORT = {"ppocrv4_mobile": "v4m", "ppocrv5_mobile": "v5m", "ppocrv6_tiny": "v6t"}

REC_SHAPE = (3, 48, 320)                     # PaddleOCR rec_image_shape for v4 / v5 / v6 (rapidocr config.yaml,
#                                              onnxocr models/ppocrv6/*/rec/inference.yml RecResizeImg)
DET_MEAN = np.array([0.485, 0.456, 0.406], np.float32)   # PaddleOCR NormalizeImage (v6 det inference.yml)
DET_STD = np.array([0.229, 0.224, 0.225], np.float32)
DET_POST = {"thresh": 0.3, "box_thresh": 0.6, "unclip_ratio": 1.5, "max_candidates": 1000, "use_dilation": False,
            "score_mode": "fast", "min_size": 3,
            "src": "https://raw.githubusercontent.com/PaddlePaddle/PaddleX/develop/paddlex/configs/pipelines/OCR.yaml "
                   "(TextDetection: thresh 0.3, box_thresh 0.6, unclip_ratio 1.5; limit_side_len 64 / limit_type min, "
                   "an identity resize on the padded canvas), read 2026-12-05; the same three values are in "
                   "https://huggingface.co/PaddlePaddle/PP-OCRv5_mobile_det_onnx/resolve/main/inference.yml "
                   "PostProcess (read 2026-12-05)"}
# DB post-process settings for the supplement's sensitivity check (--supplement, block det_post): the bench's own
# setting, the LoFi's two cited ncnn ports and v6 tiny's own model config. Score mode, dilation and min_size stay the
# bench's (the ports' own were not checked); no port's orientation classifier is run.
DET_POSTS = {
    "paddlex_1.5": DET_POST,
    "qengineering_1.6": {**DET_POST, "thresh": 0.3, "box_thresh": 0.5, "unclip_ratio": 1.6,
                         "src": "https://raw.githubusercontent.com/Qengineering/PaddleOCR-Lite-Document/main/README.md "
                                "config.txt (max_side_len 960, det_db_thresh 0.3, det_db_box_thresh 0.5, "
                                "det_db_unclip_ratio 1.6, use_direction_classify 0), read 2026-12-05; the LoFi "
                                "latency source (designs/lofi/params.yaml latency.ocr_detect)"},
    "avafly_2.0": {**DET_POST, "thresh": 0.3, "box_thresh": 0.5, "unclip_ratio": 2.0,
                   "src": "https://raw.githubusercontent.com/avafly/paddleocr-ncnn-cpp/"
                          "611e5bf8a3551917c832b524a4968991905c6756/config.json (det max_side_len 768, bitmap_thres "
                          "0.3, box_thres 0.5, unclip_ratio 2.0; cls enable true, not run here), read 2026-12-05; the "
                          "LoFi RAM source (designs/lofi/design.md section 2d)"},
    "v6tiny_yml_1.4": {**DET_POST, "thresh": 0.2, "box_thresh": 0.4, "unclip_ratio": 1.4, "max_candidates": 3000,
                       "src": "https://huggingface.co/PaddlePaddle/PP-OCRv6_tiny_det_onnx/resolve/main/inference.yml "
                              "PostProcess (thresh 0.2, box_thresh 0.4, unclip_ratio 1.4, max_candidates 3000), read "
                              "2026-12-05"},
}
DET_MIN_SIDE = 64
PIPES = ("system", "rec_crop")
REC_CROP_SIZES = ("lofi",)               # rec_crop runs on clean LoFi cells, which Tesseract read (lookalike.json)

# ------------------------------------------------------------------------------------------- conditions
SIZES = ("lofi", "hifi", "stream")
FONTS = ("sans", "mono")
VALUE_STYLES = ("sans", "lcd7")          # value styles; each case is read in its display's primary style
DEG = "defocus1"                          # the one degrade setting, already used by bench/lookalike.py
LABEL_DEGS = ("clean", DEG)
# Job order (an interrupted run keeps the headline cells): every short-code cell (S1 / S2 / S3: the cycle-2
# headline, and cheap), clean DejaVu Sans labels at the design then the stream size, the values, clean Sans Mono
# labels, then the defocused labels (HiFi size last).
SHORT_CODE_PRIORITY = 0
PRIORITY = {("clean", "sans", "design"): 1, ("clean", "sans", "stream"): 2, ("clean", "mono", "design"): 4,
            ("clean", "mono", "stream"): 5, (DEG, "sans", "design"): 6, (DEG, "sans", "stream"): 6,
            (DEG, "mono", "design"): 7, (DEG, "mono", "stream"): 7}
VALUE_PRIORITY = 3
FULL = dict(n=201, pairs=None, cases=None, value_degs=("clean",))
QUICK = dict(n=6, pairs=3, cases=2, value_degs=("clean",))
CHUNK = 67


@functools.lru_cache(maxsize=None)
def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _dist_file(dist: str, rel: str) -> Path | None:
    from importlib import metadata
    try:
        d = metadata.distribution(dist)
    except metadata.PackageNotFoundError:
        return None
    p = Path(d.locate_file(rel))
    return p if p.exists() else None


def model_status(name: str) -> dict:
    """{'available': bool, 'reason', 'files': {role: {path, sha256, bytes}}, 'dist_version'} for one model. A file
    whose sha256 differs from the pinned one makes the model unavailable (never run a different file)."""
    m = MODELS[name]
    from importlib import metadata
    try:
        ver = metadata.version(m["dist"])
    except metadata.PackageNotFoundError:
        return {"available": False, "reason": f"pip package {m['dist']} not installed (bench/requirements.txt)"}
    files = {}
    for role in ("det", "rec", "chars"):
        spec = m[role]
        if not isinstance(spec, tuple):
            continue
        rel, want = spec
        p = _dist_file(m["dist"], rel)
        if p is None:
            return {"available": False, "reason": f"{rel} missing from {m['dist']} {ver}", "dist_version": ver}
        got = _sha256(str(p))
        if got != want:
            return {"available": False, "reason": f"{rel} sha256 {got[:12]} != pinned {want[:12]}",
                    "dist_version": ver}
        files[role] = {"path": str(p), "sha256": got, "bytes": p.stat().st_size}
    return {"available": True, "dist_version": ver, "files": files}


def available_models() -> list[str]:
    try:
        import onnxruntime  # noqa: F401
    except ImportError:
        return []
    return [n for n in MODEL_ORDER if model_status(n)["available"]]


def _session(path: str):
    import onnxruntime as ort
    o = ort.SessionOptions()
    o.intra_op_num_threads = 1
    o.inter_op_num_threads = 1
    o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(path, o, providers=["CPUExecutionProvider"])


def char_list(name: str, rec_session=None) -> list[str]:
    """['blank'] + the model's dictionary + [' '] (PaddleOCR CTCLabelDecode with use_space_char)."""
    m = MODELS[name]
    st = model_status(name)
    if m["chars"] == "onnx-metadata":
        sess = rec_session or _session(st["files"]["rec"]["path"])
        chars = sess.get_modelmeta().custom_metadata_map["character"].splitlines()
    else:
        import yaml
        y = yaml.safe_load(Path(st["files"]["chars"]["path"]).read_text(encoding="utf-8"))
        chars = [str(c) for c in y["PostProcess"]["character_dict"]]
    return ["blank"] + chars + [" "]


# ------------------------------------------------------------------------------------------- recognition
def rec_input(bgr: np.ndarray) -> np.ndarray:
    """PaddleOCR predict_rec resize_norm_img for a single crop: height 48, width ceil(48 w / h), at least 320, zero
    padding on the right, (x / 255 - 0.5) / 0.5, CHW, batch of 1."""
    c, H, W0 = REC_SHAPE
    h, w = bgr.shape[:2]
    W = int(H * max(W0 / H, w / float(h)))
    rw = W if math.ceil(H * w / float(h)) > W else int(math.ceil(H * w / float(h)))
    x = cv2.resize(bgr, (rw, H)).astype(np.float32).transpose(2, 0, 1) / 255.0
    x = (x - 0.5) / 0.5
    out = np.zeros((1, c, H, W), np.float32)
    out[0, :, :, :rw] = x
    return out


def ctc_decode(probs: np.ndarray, chars: list[str]) -> tuple[str, float]:
    """Greedy CTC: argmax per step, collapse repeats, drop blank (index 0). Confidence = mean max prob of the kept
    steps (0 if none), as rapidocr-onnxruntime 1.4.4 CTCLabelDecode."""
    idx = probs.argmax(axis=1)
    pr = probs.max(axis=1)
    keep = np.ones(len(idx), bool)
    keep[1:] = idx[1:] != idx[:-1]
    keep &= idx != 0
    text = "".join(chars[i] for i in idx[keep])
    return text, float(pr[keep].mean()) if keep.any() else 0.0


class Recognizer:
    def __init__(self, name: str):
        self.name = name
        st = model_status(name)
        if not st["available"]:
            raise RuntimeError(f"{name}: {st['reason']}")
        self.sess = _session(st["files"]["rec"]["path"])
        self.inp = self.sess.get_inputs()[0].name
        self.chars = char_list(name, self.sess)
        n_out = self.sess.get_outputs()[0].shape[-1]
        if isinstance(n_out, int) and n_out != len(self.chars):
            raise RuntimeError(f"{name}: {n_out} output classes but {len(self.chars)} characters")

    def __call__(self, bgr: np.ndarray) -> tuple[str, float]:
        return ctc_decode(self.sess.run(None, {self.inp: rec_input(bgr)})[0][0], self.chars)


# ------------------------------------------------------------------------------------------- detection
# DB post-process: a port of PaddleOCR ppocr/postprocess/db_postprocess.py as shipped in rapidocr-onnxruntime 1.4.4
# ch_ppocr_det/utils.py and text_detect.py (Apache-2.0), 'fast' score mode, no dilation.
def _mini_box(contour) -> tuple[np.ndarray, float]:
    rect = cv2.minAreaRect(contour)
    pts = sorted(list(cv2.boxPoints(rect)), key=lambda p: p[0])
    i1, i4 = (0, 1) if pts[1][1] > pts[0][1] else (1, 0)
    i2, i3 = (2, 3) if pts[3][1] > pts[2][1] else (3, 2)
    return np.array([pts[i1], pts[i2], pts[i3], pts[i4]]), min(rect[1])


def _box_score_fast(bitmap: np.ndarray, box: np.ndarray) -> float:
    h, w = bitmap.shape[:2]
    b = box.copy()
    x0 = int(np.clip(np.floor(b[:, 0].min()), 0, w - 1))
    x1 = int(np.clip(np.ceil(b[:, 0].max()), 0, w - 1))
    y0 = int(np.clip(np.floor(b[:, 1].min()), 0, h - 1))
    y1 = int(np.clip(np.ceil(b[:, 1].max()), 0, h - 1))
    mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
    b[:, 0] -= x0
    b[:, 1] -= y0
    cv2.fillPoly(mask, b.reshape(1, -1, 2).astype(np.int32), 1)
    return cv2.mean(bitmap[y0:y1 + 1, x0:x1 + 1], mask)[0]


def _unclip(box: np.ndarray, ratio: float) -> np.ndarray:
    import pyclipper
    from shapely.geometry import Polygon
    poly = Polygon(box)
    dist = poly.area * ratio / poly.length
    off = pyclipper.PyclipperOffset()
    off.AddPath(box, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    return np.array(off.Execute(dist)).reshape((-1, 1, 2))


def _order_clockwise(pts: np.ndarray) -> np.ndarray:
    xs = pts[np.argsort(pts[:, 0]), :]
    left, right = xs[:2, :], xs[2:, :]
    tl, bl = left[np.argsort(left[:, 1]), :]
    tr, br = right[np.argsort(right[:, 1]), :]
    return np.array([tl, tr, br, bl], np.float32)


def db_boxes(prob: np.ndarray, shape: tuple[int, int], post: dict = DET_POST) -> list[np.ndarray]:
    """Text boxes (4 x 2, clockwise from top-left) from a DB probability map `prob` (H x W) for an image of `shape`."""
    H, W = prob.shape
    dh, dw = shape
    bitmap = (prob > post["thresh"]).astype(np.uint8)
    if post["use_dilation"]:
        bitmap = cv2.dilate(bitmap, np.ones((2, 2), np.uint8))
    contours = cv2.findContours(bitmap * 255, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[-2]
    out = []
    for contour in contours[:post["max_candidates"]]:
        pts, sside = _mini_box(contour)
        if sside < post["min_size"]:
            continue
        if _box_score_fast(prob, pts.reshape(-1, 2)) < post["box_thresh"]:
            continue
        exp = _unclip(pts, post["unclip_ratio"])
        if exp.size == 0:
            continue
        box, sside = _mini_box(exp)
        if sside < post["min_size"] + 2:
            continue
        box[:, 0] = np.clip(np.round(box[:, 0] / W * dw), 0, dw)
        box[:, 1] = np.clip(np.round(box[:, 1] / H * dh), 0, dh)
        box = _order_clockwise(box.astype(np.int32).astype(np.float32))
        box[:, 0] = np.clip(box[:, 0], 0, dw - 1)
        box[:, 1] = np.clip(box[:, 1], 0, dh - 1)
        if int(np.linalg.norm(box[0] - box[1])) <= 3 or int(np.linalg.norm(box[0] - box[3])) <= 3:
            continue
        out.append(box)
    return out


def sort_boxes(boxes: list[np.ndarray]) -> list[np.ndarray]:
    """PaddleOCR sorted_boxes: top-to-bottom, then left-to-right within 10 px of the same line."""
    b = sorted(boxes, key=lambda x: (x[0][1], x[0][0]))
    for i in range(len(b) - 1):
        for j in range(i, -1, -1):
            if abs(b[j + 1][0][1] - b[j][0][1]) < 10 and b[j + 1][0][0] < b[j][0][0]:
                b[j], b[j + 1] = b[j + 1], b[j]
            else:
                break
    return b


def crop_box(img: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """PaddleOCR get_rotate_crop_image: perspective crop of the box, rotated 90 deg if height / width >= 1.5."""
    pts = pts.astype(np.float32)
    cw = int(max(np.linalg.norm(pts[0] - pts[1]), np.linalg.norm(pts[2] - pts[3])))
    ch = int(max(np.linalg.norm(pts[0] - pts[3]), np.linalg.norm(pts[1] - pts[2])))
    M = cv2.getPerspectiveTransform(pts, np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]))
    dst = cv2.warpPerspective(img, M, (cw, ch), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_CUBIC)
    if dst.shape[0] / max(dst.shape[1], 1) >= 1.5:
        dst = np.rot90(dst)
    return np.ascontiguousarray(dst)


def det_canvas(gray: np.ndarray) -> np.ndarray:
    """The render centred on a paper-grey canvas padded to >= 64 px and a multiple of 32 on each side, so the
    detector sees the label at its native pixel size (a label inside a camera frame; the PaddleX resize with
    limit_side_len 64 / limit_type min is then the identity)."""
    h, w = gray.shape
    Hc = max(DET_MIN_SIDE, -(-h // 32) * 32)
    Wc = max(DET_MIN_SIDE, -(-w // 32) * 32)
    c = np.full((Hc, Wc), R.PAPER_DN, np.uint8)
    y, x = (Hc - h) // 2, (Wc - w) // 2
    c[y:y + h, x:x + w] = gray
    return c


class Detector:
    def __init__(self, name: str):
        st = model_status(name)
        if not st["available"]:
            raise RuntimeError(f"{name}: {st['reason']}")
        self.sess = _session(st["files"]["det"]["path"])
        self.inp = self.sess.get_inputs()[0].name

    def prob(self, bgr: np.ndarray) -> np.ndarray:
        x = ((bgr.astype(np.float32) / 255.0 - DET_MEAN) / DET_STD).transpose(2, 0, 1)[None].astype(np.float32)
        return self.sess.run(None, {self.inp: x})[0][0, 0]

    def __call__(self, bgr: np.ndarray, post: dict = DET_POST) -> list[np.ndarray]:
        return db_boxes(self.prob(bgr), bgr.shape[:2], post)


class Engine:
    """One model family: its detector and recogniser."""

    def __init__(self, name: str):
        self.name = name
        self.det = Detector(name)
        self.rec = Recognizer(name)

    def system(self, gray: np.ndarray) -> dict:
        t0 = time.perf_counter()
        canvas = det_canvas(gray)
        boxes = sort_boxes(self.det(cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)))
        t1 = time.perf_counter()
        reads = [self.rec(cv2.cvtColor(crop_box(canvas, b), cv2.COLOR_GRAY2BGR)) for b in boxes]
        t2 = time.perf_counter()
        return {"out": " ".join(t for t, _ in reads), "conf": float(np.mean([c for _, c in reads])) if reads else 0.0,
                "nbox": len(boxes), "det_s": t1 - t0, "rec_s": t2 - t1, "crops": len(boxes)}

    def system_posts(self, gray: np.ndarray, posts: dict) -> dict:
        """`system` under several DB post-process settings ({name: post}): one detector pass, the boxes of each
        setting, each distinct crop recognised once. With post = DET_POST it gives exactly `system`."""
        t0 = time.perf_counter()
        canvas = det_canvas(gray)
        prob = self.det.prob(cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR))
        det_s = time.perf_counter() - t0
        cache: dict[bytes, tuple[str, float]] = {}
        out = {}
        for name, post in posts.items():
            t1 = time.perf_counter()
            boxes = sort_boxes(db_boxes(prob, canvas.shape, post))
            t2 = time.perf_counter()
            reads = []
            for b in boxes:
                k = np.asarray(b, np.float32).tobytes()
                if k not in cache:
                    cache[k] = self.rec(cv2.cvtColor(crop_box(canvas, b), cv2.COLOR_GRAY2BGR))
                reads.append(cache[k])
            out[name] = {"out": " ".join(t for t, _ in reads),
                         "conf": float(np.mean([c for _, c in reads])) if reads else 0.0, "nbox": len(boxes),
                         "det_s": det_s + t2 - t1, "rec_s": time.perf_counter() - t2, "crops": len(boxes)}
        return out

    def rec_crop(self, gray: np.ndarray) -> dict:
        t0 = time.perf_counter()
        txt, conf = self.rec(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR))
        return {"out": txt, "conf": conf, "nbox": 1, "det_s": 0.0, "rec_s": time.perf_counter() - t0, "crops": 1}


# ------------------------------------------------------------------------------------------- reads and matchers
def canon(s: str) -> str:
    """The one fixed text normalisation applied to every PP-OCR read before matching: Unicode NFKC (full-width forms
    and U+3000 to ASCII). Whitespace is then removed by the matchers themselves (bench/decode.py norm_text)."""
    return unicodedata.normalize("NFKC", s or "")


def is_wrong(read: str, shown: str) -> bool:
    """A non-empty read that is not the shown string (whitespace removed, case-sensitive): the bench's misread."""
    r = D.norm_text(canon(read))
    return bool(r) and r != D.norm_text(shown)


def is_noread(read: str) -> bool:
    return not D.norm_text(canon(read))


# ------------------------------------------------------------------------------------------- cells and jobs
def label_cells(pairs: list[dict], n: int) -> dict:
    cells = {}
    for p in pairs:
        for sname in SIZES:
            h = p["sizes"][sname]
            for font in FONTS:
                for deg in LABEL_DEGS:
                    for text in (p["expected"], p["lookalike"]):
                        cond = {"part": "A", "text": text, "style": font, "deg": deg, "h": h}
                        pipes = PIPES if deg == "clean" and sname in REC_CROP_SIZES else ("system",)
                        prio = PRIORITY[(deg, font, "design" if sname != "stream" else "stream")]
                        if deg != "clean" and sname == "hifi":
                            prio = max(PRIORITY.values()) + 1
                        if LA.string_class(text) == "short_code":
                            prio = SHORT_CODE_PRIORITY
                        k = LA._key(cond)
                        cells[k] = (cond, n, pipes, min(prio, cells[k][3]) if k in cells else prio)
    return cells


def value_cells(cases: list[dict], n: int, degs=("clean",)) -> dict:
    """Each value case in its display's primary style only (lookalike.py DISPLAY: counter and OLED as DejaVu Sans
    digits, LCDs as the drawn seven-segment), clean."""
    cells = {}
    for c in cases:
        for style in (c["primary_style"],):
            for text in (c["expected_display"], c["wrong_display"]):
                for sname in SIZES:
                    for deg in degs:
                        cond = {"part": "B", "text": text, "style": style, "deg": deg, "h": c["sizes"][sname]}
                        cells[LA._key(cond)] = (cond, n, ("system",), VALUE_PRIORITY)
    return cells


def build_jobs(cells: dict, models: list[str], done: set | None = None) -> list[dict]:
    """Jobs of up to CHUNK consecutive render indices, every model and pipeline per render, in the order of the
    cells' priority (PRIORITY: so an interrupted run has the headline cells first), longest strings first within a
    priority."""
    jobs = []
    for cond, n, pipes, prio in cells.values():
        for i0 in range(0, n, CHUNK):
            j = {"cond": cond, "i0": i0, "n": min(CHUNK, n - i0), "pipes": list(pipes), "models": list(models),
                 "prio": prio}
            if done and job_key(j) in done:
                continue
            jobs.append(j)
    jobs.sort(key=lambda j: (j["prio"], -len(j["cond"]["text"]) * j["cond"]["h"], LA._key(j["cond"]), j["i0"]))
    return jobs


def job_key(job: dict) -> str:
    return f"{LA._key(job['cond'])}|{job['i0']}|{job['n']}|{','.join(job['pipes'])}|{','.join(job['models'])}"


_ENGINES: dict[str, Engine] = {}


def _worker_init(models: list[str]):
    cv2.setNumThreads(1)
    for m in models:
        _ENGINES[m] = Engine(m)


def run_job(job: dict) -> dict:
    cond = job["cond"]
    deg = LA.degrade_of(cond["deg"], cond["h"])
    rows, timing = [], defaultdict(lambda: [0.0, 0.0, 0, 0])
    for i in range(job["i0"], job["i0"] + job["n"]):
        img, _h_act = R.render_text(cond["text"], cond["h"], LA.sample_rng(cond, i), style=cond["style"], deg=deg)
        for m in job["models"]:
            eng = _ENGINES.get(m) or _ENGINES.setdefault(m, Engine(m))
            posts = [x.split("@", 1)[1] for x in job["pipes"] if x.startswith("system@")]
            multi = {f"system@{k}": v for k, v in eng.system_posts(img, {k: DET_POSTS[k] for k in posts}).items()} \
                if posts else {}
            for pipe in job["pipes"]:
                r = multi[pipe] if pipe in multi else (eng.system(img) if pipe == "system" else eng.rec_crop(img))
                t = timing[f"{m}|{pipe}"]
                t[0] += r["det_s"]
                t[1] += r["rec_s"]
                t[2] += 1
                t[3] += r["crops"]
                rows.append({**cond, "model": m, "pipe": pipe, "i": i, "out": r["out"], "conf": round(r["conf"], 3),
                             "nbox": r["nbox"]})
    return {"key": job_key(job), "rows": rows, "timing": dict(timing)}


RAW_FIELDS = ["part", "text", "style", "deg", "h", "model", "pipe", "i", "out", "conf", "nbox"]


def write_raw(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r["part"], r["text"], r["style"], r["deg"], float(r["h"]), r["model"],
                                       r["pipe"], int(r["i"])))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=RAW_FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in RAW_FIELDS})
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write(buf.getvalue().encode("utf-8"))


def read_raw(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        out = []
        for r in csv.DictReader(f):
            r["h"] = float(r["h"])
            r["i"] = int(r["i"])
            r["conf"] = float(r["conf"])
            r["nbox"] = int(r["nbox"])
            out.append(r)
        return out


def _load_checkpoint(path: Path) -> tuple[list[dict], dict, set]:
    rows, timing, done = [], defaultdict(lambda: [0.0, 0.0, 0, 0]), set()
    if path and path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    j = json.loads(line)
                except json.JSONDecodeError:
                    continue            # a line cut short by an interruption
                done.add(j["key"])
                rows.extend(j["rows"])
                for k, v in j["timing"].items():
                    timing[k] = [a + b for a, b in zip(timing[k], v, strict=True)]
    return rows, timing, done


def collect(cells: dict, models: list[str], workers: int, checkpoint: Path | None,
            run: bool = True) -> tuple[list[dict], dict, float]:
    """Run the jobs not yet in `checkpoint` (all of them without one). run=False only reads the checkpoint (to
    finalise an interrupted run: incomplete cells are then left out of the analysis and counted)."""
    rows, timing, done = _load_checkpoint(checkpoint) if checkpoint else ([], defaultdict(lambda: [0.0, 0.0, 0, 0]),
                                                                          set())
    jobs = build_jobs(cells, models, done) if run else []
    print(f"[ppocr] {len(cells)} cells, {len(jobs)} jobs to run ({len(done)} done in checkpoint), models {models}, "
          f"{workers} workers", flush=True)
    t0 = time.time()
    ck = open(checkpoint, "a", encoding="utf-8") if checkpoint else None
    try:
        if not jobs:
            return rows, dict(timing), 0.0
        ctx = mp.get_context("fork")
        with ctx.Pool(workers, initializer=_worker_init, initargs=(models,)) as pool:
            for k, res in enumerate(pool.imap_unordered(run_job, jobs), 1):
                rows.extend(res["rows"])
                for key, v in res["timing"].items():
                    timing[key] = [a + b for a, b in zip(timing[key], v, strict=True)]
                if ck:
                    ck.write(json.dumps(res) + "\n")
                    ck.flush()
                if k % 25 == 0 or k == len(jobs):
                    el = time.time() - t0
                    print(f"[ppocr] {k}/{len(jobs)} jobs, {el:.0f} s, eta {el / k * (len(jobs) - k):.0f} s", flush=True)
    finally:
        if ck:
            ck.close()
    return rows, dict(timing), time.time() - t0


# ------------------------------------------------------------------------------------------- CPU time sample
def cpu_timing(models: list[str], pairs: list[dict], cases: list[dict], reps: int = 3) -> dict:
    """CPU time (time.process_time, this process, one onnxruntime thread) per detection and per recognised crop, on a
    fixed sample read in the main process after the run: every expected label (DejaVu Sans, clean) at the LoFi and
    the stream size and every expected value in its primary style at the LoFi size, render indices 0..reps-1. The
    run's own timings are wall-clock under whatever load the machine had; these are not."""
    cv2.setNumThreads(1)
    sample = []
    for p in pairs:
        if p["variant"]:
            continue
        for sname in ("lofi", "stream"):
            sample.append(("labels, " + ("design" if sname == "lofi" else "stream") + " size",
                           {"part": "A", "text": p["expected"], "style": "sans", "deg": "clean",
                            "h": p["sizes"][sname]}))
    for c in cases:
        sample.append(("values, design size", {"part": "B", "text": c["expected_display"], "style": c["primary_style"],
                                               "deg": "clean", "h": c["sizes"]["lofi"]}))
    imgs = [(g, R.render_text(cd["text"], cd["h"], LA.sample_rng(cd, i), style=cd["style"])[0])
            for g, cd in sample for i in range(reps)]
    out = {}
    for m in models:
        eng = _ENGINES.get(m) or _ENGINES.setdefault(m, Engine(m))
        eng.system(imgs[0][1])                              # warm-up
        acc = defaultdict(lambda: [0.0, 0.0, 0.0, 0, 0])
        for g, img in imgs:
            t0 = time.process_time()
            canvas = det_canvas(img)
            boxes = sort_boxes(eng.det(cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)))
            t1 = time.process_time()
            for b in boxes:
                eng.rec(cv2.cvtColor(crop_box(canvas, b), cv2.COLOR_GRAY2BGR))
            t2 = time.process_time()
            eng.rec(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR))      # rec_crop
            t3 = time.process_time()
            for key in (g, "all"):
                a = acc[key]
                a[0], a[1], a[2], a[3], a[4] = a[0] + t1 - t0, a[1] + t2 - t1, a[2] + t3 - t2, a[3] + 1, a[4] + len(boxes)
        out[m] = {g: {"renders": n, "crops": k, "det_ms_per_render": round(1000 * d / n, 1),
                      "rec_ms_per_crop": round(1000 * r / k, 1) if k else None,
                      "system_ms_per_render": round(1000 * (d + r) / n, 1),
                      "rec_crop_ms_per_crop": round(1000 * rc / n, 1)} for g, (d, r, rc, n, k) in sorted(acc.items())}
    return {"method": "time.process_time around each det / rec call in one process, cv2 and onnxruntime single "
                      "threaded, onnxruntime CPU FP32; sample: " + f"{len(imgs)} renders per model (every expected "
                      f"label at the LoFi and stream size, every expected value at the LoFi size, {reps} seeds each)",
            "cpu": _cpu_model(), "by_model": out}


# ------------------------------------------------------------------------------------------- run metadata
def _cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def versions() -> dict:
    out = {"python": platform.python_version(), "opencv": cv2.__version__, "numpy": np.__version__,
           "platform": platform.platform(), "cpu": _cpu_model(), "cpus": os.cpu_count()}
    from importlib import metadata
    for d in ("onnxruntime", "rapidocr-onnxruntime", "onnxocr", "pyclipper", "shapely", "Pillow"):
        try:
            out[d] = metadata.version(d)
        except metadata.PackageNotFoundError:
            out[d] = None
    return out


def run_meta(cfg: dict, models: list[str], timing: dict, wall_s: float, n_cells: int, rows: list[dict],
             workers: int) -> dict:
    tm = {}
    for key, (det_s, rec_s, n, crops) in sorted(timing.items()):
        m, pipe = key.split("|")
        tm.setdefault(m, {})[pipe] = {
            "renders": n, "crops": crops, "det_ms_per_render": round(1000 * det_s / n, 2) if n else None,
            "rec_ms_per_crop": round(1000 * rec_s / crops, 2) if crops else None,
            "ms_per_render": round(1000 * (det_s + rec_s) / n, 2) if n else None}
    return {
        "generated": date.today().isoformat(),
        "base_seed": LA.BASE_SEED,
        "seeding": "bench/lookalike.py sample_rng(cond, i): (BASE_SEED, crc32('lookalike'), crc32(cell key), i); the "
                   "clean cells at the LoFi and stream sizes and the defocus1 cells at the LoFi and stream sizes are "
                   "the very images bench/results/lookalike.json was read from",
        "config": {k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()},
        "sizes": list(SIZES), "fonts": list(FONTS), "value_styles": list(VALUE_STYLES), "label_degs": list(LABEL_DEGS),
        "degrade": {"name": DEG, "what": "Gaussian defocus sigma 1.0 px on the 4x supersampled grid "
                                         "(bench/lookalike.py degrade_of)"},
        "models": {m: {**{k: v for k, v in MODELS[m].items() if k not in ("det", "rec", "chars")},
                       **model_status(m)} for m in models},
        "pipelines": {
            "system": "det (own family) on the render centred on a paper-grey canvas padded to >= 64 px and a "
                      "multiple of 32 (native scale) -> DB boxes -> get_rotate_crop_image -> rec, boxes joined "
                      "top-to-bottom / left-to-right with a space; no orientation classifier, no score threshold",
            "rec_crop": "rec only, on the render exactly as Tesseract read it (white margin max(h, 6) px each side); "
                        "clean label cells at the LoFi size only"},
        "det_post": DET_POST, "det_normalise": {"mean": DET_MEAN.tolist(), "std": DET_STD.tolist(), "scale": "1/255"},
        "rec_shape": list(REC_SHAPE),
        "text_normalisation": "unicodedata NFKC on every read, then bench/lookalike.py match() / parse() unchanged",
        "versions": versions(), "workers": workers, "onnxruntime_threads": {"intra_op": 1, "inter_op": 1},
        "timing": tm, "wall_s": round(wall_s, 1) if wall_s is not None else None,
        "wall_s_note": "wall time of the last run segment only (None when finalised from a checkpoint with "
                       "--checkpoint-only); a run resumed from a checkpoint does not count the earlier segments "
                       "(read_wall_s_sum sums the det + rec wall time of every read)",
        "read_wall_s_sum": round(sum(v[0] + v[1] for v in timing.values()), 1), "cells": n_cells,
        "renders": len({(r["part"], r["text"], r["style"], r["deg"], r["h"], r["i"]) for r in rows}),
        "reads": len(rows),
        "sizes_source": "pinned to bench/results/lookalike.json labels.pairs[].sizes and values.cases[].sizes (the "
                        "cycle-2 cameras: LoFi Camera Module 3 4608 px / 66 deg, HiFi Arducam IMX519 4656 px / 66 "
                        "deg, 1920 px stream), so every cell pairs with the Tesseract cell of the same images",
        "tesseract_cameras": json.loads(TESS_JSON.read_text())["meta"]["cameras"],
        "live_params_cameras_at_analysis": LA.cameras(),
        "status": "synthetic render bench output (ideal optics, flat targets, DejaVu fonts, onnxruntime FP32 on an "
                  "x86 CPU): cite as 'derived: bench/results/ppocr/ppocr.json, ...', never as MEASURED (CYCLE.md)",
    }


def _pinned_sizes() -> tuple[dict, dict]:
    res = json.loads(TESS_JSON.read_text())
    return ({p["id"]: p["sizes"] for p in res["labels"]["pairs"]},
            {c["id"]: c["sizes"] for c in res["values"]["cases"]})


def pinned_pairs() -> list[dict]:
    """bench/lookalike.py label_pairs(), with each pair's LoFi / HiFi / stream cap heights taken from
    bench/results/lookalike.json (the sizes Tesseract read), not from the live designs/*/params.yaml. The cycle-2
    camera values behind them: LoFi Camera Module 3, 4608 px over 66 deg; HiFi Arducam IMX519, 4656 px over 66 deg;
    stream 1920 px. Designs change mid-cycle (HiFi rev 2 moved to a 4056 px / 69 deg camera while this bench ran), so
    the bench pins its sizes to keep every cell paired with the Tesseract cell of the same images."""
    lab, _ = _pinned_sizes()
    out = []
    for p in LA.label_pairs(fixed=[]):
        p = dict(p)
        p["sizes_live_params"] = p["sizes"]
        p["sizes"] = {k: lab[p["id"]][k] for k in SIZES}
        out.append(p)
    return out


def pinned_cases() -> list[dict]:
    """bench/lookalike.py value_cases() with the sizes pinned as in pinned_pairs()."""
    _, val = _pinned_sizes()
    out = []
    for c in LA.value_cases():
        c = dict(c)
        c["sizes_live_params"] = c["sizes"]
        c["sizes"] = {k: val[c["id"]][k] for k in SIZES}
        out.append(c)
    return out


def select_pairs(pairs: list[dict], k: int | None) -> list[dict]:
    if not k:
        return pairs
    pref = ["WL-2:t2", "WL-1:mm_primer_r", "AM-1:install", "WL-2:t3", "WL-1:mm_mix"]
    return [p for i in pref for p in pairs if p["id"] == i][:k]


def _clean(o):
    if isinstance(o, float):
        return round(o, 5) if math.isfinite(o) else None
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return _clean(o.item())
    return o


def _dump(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(LA._to_json(_clean(obj)) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="smoke run (n 6, 3 pairs, 2 value cases) into a temp dir")
    ap.add_argument("--analyse-only", action="store_true", help="re-analyse <out>/raw.csv.gz")
    ap.add_argument("--report", action="store_true", help="print the Markdown tables from <out>/ppocr.json")
    ap.add_argument("--checkpoint", help="append finished jobs to this JSON-lines file; a rerun skips them")
    ap.add_argument("--checkpoint-only", action="store_true",
                    help="with --checkpoint: run nothing, analyse what the checkpoint holds (incomplete cells dropped)")
    ap.add_argument("--workers", type=int, default=max(1, min(3, (os.cpu_count() or 1) - 1)))
    ap.add_argument("--models", help="comma-separated subset of " + ",".join(MODEL_ORDER))
    ap.add_argument("--out", help="output directory (default bench/results/ppocr; --quick: a new temp dir)")
    ap.add_argument("--supplement", action="store_true",
                    help="the fixer-pass supplement (DB post-process settings; v6t at the HiFi rev-2 sizes) -> "
                         "<out>/supplement.json; with --report / --analyse-only / --quick as for the main run")
    a = ap.parse_args(argv)
    cfg = QUICK if a.quick else FULL
    out = Path(a.out) if a.out else (Path(tempfile.mkdtemp(prefix="ppocr_quick_")) if a.quick else RESULTS)
    if a.supplement:
        return supplement_main(a, out)
    if a.report:
        print(report(json.loads((out / "ppocr.json").read_text())))
        return 0
    pairs = select_pairs(pinned_pairs(), cfg["pairs"])
    cases = pinned_cases()[:cfg["cases"]] if cfg["cases"] else pinned_cases()
    if a.analyse_only:
        res = json.loads((out / "ppocr.json").read_text())
        meta = res["meta"]
        rows = read_raw(out / "raw.csv.gz")
        models = [m for m in MODEL_ORDER if m in meta["models"]]
    else:
        models = [m.strip() for m in a.models.split(",")] if a.models else available_models()
        if not models:
            print("[ppocr] no PP-OCR model available: pip install -r bench/requirements.txt (see its comments)")
            return 1
        for m in models:
            st = model_status(m)
            if not st["available"]:
                print(f"[ppocr] {m}: {st['reason']}")
                return 1
        cells = {**label_cells(pairs, cfg["n"]), **value_cells(cases, cfg["n"], cfg["value_degs"])}
        rows, timing, wall = collect(cells, models, a.workers, Path(a.checkpoint) if a.checkpoint else None,
                                     run=not a.checkpoint_only)
        write_raw(out / "raw.csv.gz", rows)
        meta = run_meta(cfg, models, timing, None if a.checkpoint_only else wall, len(cells), rows, a.workers)
        meta["cpu_timing"] = cpu_timing(models, pairs, cases)
    res = analyse(rows, pairs, cases, models, meta["config"]["n"])
    res = {"meta": meta, **res}
    _dump(out / "ppocr.json", res)
    print(f"[ppocr] wrote {out / 'ppocr.json'} and {out / 'raw.csv.gz'}")
    return 0


# ------------------------------------------------------------------------------------------- analysis
MATCHERS = LA.MATCHERS
rate = LA.rate


def index(rows: list[dict]) -> dict:
    idx = defaultdict(list)
    for r in rows:
        idx[(r["part"], r["text"], r["style"], r["deg"], round(float(r["h"]), 2), r["model"], r["pipe"])].append(r)
    for v in idx.values():
        v.sort(key=lambda r: r["i"])
    return idx


@functools.lru_cache(maxsize=None)
def model_version(m: str) -> str:
    """The model actually run, for every cell: family, wheel and the rec file's sha256 prefix."""
    mm = MODELS[m]
    return (f"{mm['label'].split(' (')[0]} det + rec, {mm['dist']} {mm['dist_version']} "
            f"(rec sha256 {mm['rec'][1][:12]}, det sha256 {mm['det'][1][:12]})")


def seeds_of(rows: list[dict]) -> dict:
    """The render indices of a cell; each render's generator is bench/lookalike.py sample_rng(cell, i)."""
    ii = [int(r["i"]) for r in rows]
    return {"base_seed": LA.BASE_SEED, "render_i": [min(ii), max(ii)], "n": len(ii),
            "rng": "bench/lookalike.py sample_rng(cell, i)"}


def size_class(sname: str) -> str:
    return "design" if sname in ("lofi", "hifi") else sname


def label_cell(p: dict, L: list[dict], E: list[dict]) -> dict:
    """One label cell (pair x model x pipe x size x font x deg): the bench/lookalike.py outcomes on NFKC reads."""
    lr, er = [canon(r["out"]) for r in L], [canon(r["out"]) for r in E]
    cell = {"noread_lookalike": rate(sum(is_noread(x) for x in lr), len(lr)),
            "noread_expected": rate(sum(is_noread(x) for x in er), len(er)),
            "wrong_lookalike": rate(sum(is_wrong(x, p["lookalike"]) for x in lr), len(lr)),
            "wrong_expected": rate(sum(is_wrong(x, p["expected"]) for x in er), len(er)),
            "split_boxes_expected": rate(sum(r["nbox"] > 1 for r in E), len(E)),
            "nfkc_changed": sum(canon(r["out"]) != r["out"] for r in L + E),
            "matchers": {}}
    for m in MATCHERS:
        acc_l = [LA.match(x, p["expected"], p["lookalike"], m) for x in lr]
        acc_e = [LA.match(x, p["expected"], p["lookalike"], m) for x in er]
        rej_e = [bool(D.norm_text(x)) and not a for x, a in zip(er, acc_e, strict=True)]
        pl = sum(acc_l) / len(acc_l)
        cell["matchers"][m] = {"confirm_lookalike": rate(sum(acc_l), len(acc_l)),
                               "reject_expected": rate(sum(rej_e), len(rej_e)),
                               "confirm_lookalike_2of3": LA.two_of_three(acc_l),
                               "reject_expected_2of3": LA.two_of_three(rej_e),
                               "lofi_2of5_if_independent": LA.p_at_least(2, 5, pl),
                               "hifi_2of6_if_independent": LA.p_at_least(2, 6, pl)}
    cell["top_reads_lookalike"] = Counter(lr).most_common(3)
    cell["top_reads_expected"] = Counter(er).most_common(3)
    return cell


def analyse_labels(pairs: list[dict], idx: dict, models: list[str], n_req: int = 0,
                   dropped: list | None = None) -> list[dict]:
    """Per pair, the cells of every model x pipe x size x font x deg present in idx. A cell with fewer than n_req
    renders of either string (an interrupted run) is left out and listed in `dropped`."""
    out = []
    for p in pairs:
        cells = []
        for m in models:
            for pipe in PIPES:
                for sname in SIZES:
                    h = p["sizes"][sname]
                    for font in FONTS:
                        for deg in LABEL_DEGS:
                            L = idx.get(("A", p["lookalike"], font, deg, h, m, pipe))
                            E = idx.get(("A", p["expected"], font, deg, h, m, pipe))
                            if not L or not E:
                                continue
                            if len(L) < n_req or len(E) < n_req:
                                if dropped is not None:
                                    dropped.append({"pair": p["id"], "model": m, "pipe": pipe, "size": sname,
                                                    "font": font, "deg": deg, "n": [len(E), len(L)]})
                                continue
                            cells.append({"model": m, "model_version": model_version(m), "pipe": pipe,
                                          "size": sname, "size_class": size_class(sname), "h_px": h, "font": font,
                                          "deg": deg, "seeds": seeds_of(E), **label_cell(p, L, E)})
        out.append({k: p[k] for k in ("id", "proc", "file", "step", "expected", "lookalike", "char_mm", "dist_mm",
                                      "variant", "sizes", "edit_distance_raw", "edit_distance_norm")}
                   | ({"sizes_live_params": p["sizes_live_params"]} if "sizes_live_params" in p else {})
                   | ({"note": p["note"]} if "note" in p else {})
                   | {"string_class_expected": LA.string_class(p["expected"]), "cells": cells})
    return out


def _pools(c: dict) -> list[str]:
    out = [c["size_class"]]
    if c["size"] != c["size_class"]:
        out.append(c["size"])
    return out + ["all_sizes"]


def _bucket(d: int) -> str:
    return "1" if d <= 1 else ("2" if d == 2 else ">=3")


def pool_labels(pairs: list[dict], engine_of) -> dict:
    """Pooled outcomes over the procedures' pairs (the derived variant excluded), both fonts, per engine (model |
    pipe, or 'tesseract'): silent confirm per matcher by normalised edit distance; false alarm per matcher by the
    EXPECTED label's string class (bench/lookalike.py string_class: short_code = normalised length <= 2); any-wrong
    and no-read rates by the SHOWN string's class over distinct images (a string shared by two pairs counted once).
    Keys '<d or class> | <size pool> | <deg>'; size pools: design (LoFi + HiFi), lofi, hifi, stream, all_sizes."""
    conf = defaultdict(lambda: [0, 0, set()])
    fa = defaultdict(lambda: [0, 0, set()])
    img = {}
    for p in pairs:
        if p["variant"]:
            continue
        b = _bucket(p["edit_distance_norm"])
        cl = LA.string_class(p["expected"])
        for c in p["cells"]:
            if c["size"] not in SIZES:
                continue
            eng = engine_of(c)
            if eng is None:
                continue
            for sc in _pools(c):
                for m in MATCHERS:
                    r = c["matchers"][m]["confirm_lookalike"]
                    a = conf[(eng, m, f"d={b} | {sc} | {c['deg']}")]
                    a[0], a[1] = a[0] + r["k"], a[1] + r["n"]
                    a[2].add(p["id"])
                    r = c["matchers"][m]["reject_expected"]
                    a = fa[(eng, m, f"{cl} | {sc} | {c['deg']}")]
                    a[0], a[1] = a[0] + r["k"], a[1] + r["n"]
                    a[2].add(p["expected"])
            for shown in ("expected", "lookalike"):
                text = p[shown]
                key = (eng, text, c["font"], c["deg"], c["h_px"])
                if key not in img:
                    img[key] = (c, LA.string_class(text), c[f"wrong_{shown}"], c[f"noread_{shown}"])
    wrong = defaultdict(lambda: [0, 0, 0, set()])
    for (eng, text, _f, deg, _h), (c, cl, w, nr) in img.items():
        for sc in _pools(c):
            a = wrong[(eng, f"{cl} | {sc} | {deg}")]
            a[0], a[1], a[2] = a[0] + w["k"], a[1] + w["n"], a[2] + nr["k"]
            a[3].add(text)
    out = defaultdict(lambda: {"silent_confirm": defaultdict(dict), "false_alarm": defaultdict(dict),
                               "any_wrong": {}, "noread": {}})
    for (eng, m, key), (k, n, ids) in sorted(conf.items()):
        out[eng]["silent_confirm"][m][key] = {**rate(k, n), "pairs": len(ids)}
    for (eng, m, key), (k, n, labs) in sorted(fa.items()):
        out[eng]["false_alarm"][m][key] = {**rate(k, n), "labels": len(labs)}
    for (eng, key), (k, n, nr, texts) in sorted(wrong.items()):
        out[eng]["any_wrong"][key] = {**rate(k, n), "strings": len(texts)}
        out[eng]["noread"][key] = {**rate(nr, n), "strings": len(texts)}
    return {e: {k: (dict(v) if isinstance(v, defaultdict) else v) for k, v in d.items()} for e, d in out.items()}


def tesseract_cells(path: Path = TESS_JSON) -> list[dict] | None:
    """bench/results/lookalike.json pairs, with each cell reshaped like ours (wrong_* = n - exact read - no read)
    and restricted to the LoFi, HiFi and stream sizes."""
    if not path.exists():
        return None
    res = json.loads(path.read_text())
    out = []
    for p in res["labels"]["pairs"]:
        cells = []
        for c in p["cells"]:
            if c["size"] not in SIZES:
                continue
            c = dict(c)
            for shown in ("expected", "lookalike"):
                n = c[f"exact_read_{shown}"]["n"]
                c[f"wrong_{shown}"] = rate(n - c[f"exact_read_{shown}"]["k"] - c[f"noread_{shown}"]["k"], n)
            c["model"], c["pipe"] = "tesseract", "adapt-format"
            cells.append(c)
        out.append({**{k: v for k, v in p.items() if k != "cells"}, "cells": cells})
    return out


def headline_short_codes(pairs: list[dict], engine_of) -> dict:
    """The cycle-2 headline: `exact` rejects the expected short codes S1 / S2 (WL-2:t2, t3) at the design sizes,
    clean, both fonts; per label as well."""
    acc = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for p in pairs:
        if p["variant"] or LA.string_class(p["expected"]) != "short_code":
            continue
        for c in p["cells"]:
            eng = engine_of(c)
            if eng is None or c["deg"] != "clean" or c["size_class"] != "design":
                continue
            for m in MATCHERS:
                r = c["matchers"][m]["reject_expected"]
                for key in ("pooled", p["expected"]):
                    a = acc[eng][(m, key)]
                    a[0], a[1] = a[0] + r["k"], a[1] + r["n"]
    return {eng: {f"{m} | {key}": rate(*v) for (m, key), v in sorted(d.items())} for eng, d in acc.items()}


def per_pair_table(pairs: list[dict], engine_of, size_pool: str = "design", deg: str = "clean") -> dict:
    """Per pair and engine, both fonts and the pool's sizes pooled: silent confirm and false alarm per matcher,
    any-wrong of the expected label."""
    acc = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for p in pairs:
        for c in p["cells"]:
            eng = engine_of(c)
            if eng is None or c["deg"] != deg or size_pool not in _pools(c):
                continue
            a = acc[(p["id"], eng)]
            for m in MATCHERS:
                for o in ("confirm_lookalike", "reject_expected"):
                    r = c["matchers"][m][o]
                    a[f"{m}.{o}"][0] += r["k"]
                    a[f"{m}.{o}"][1] += r["n"]
            for o in ("wrong_expected", "noread_expected", "wrong_lookalike"):
                a[o][0] += c[o]["k"]
                a[o][1] += c[o]["n"]
    out = defaultdict(dict)
    for (pid, eng), d in acc.items():
        out[pid][eng] = {k: rate(*v) for k, v in d.items()}
    return dict(out)


def analyse_values(cases: list[dict], idx: dict, models: list[str], n_req: int = 0,
                   dropped: list | None = None) -> list[dict]:
    out = []
    for c in cases:
        cells = []
        for m in models:
            for sname in SIZES:
                h = c["sizes"][sname]
                style = c["primary_style"]
                W = idx.get(("B", c["wrong_display"], style, "clean", h, m, "system"))
                X = idx.get(("B", c["expected_display"], style, "clean", h, m, "system"))
                if not W or not X:
                    continue
                if len(W) < n_req or len(X) < n_req:
                    if dropped is not None:
                        dropped.append({"case": c["id"], "model": m, "size": sname, "n": [len(X), len(W)]})
                    continue
                blk = LA._value_block(c, [{"out": canon(r["out"])} for r in W], [{"out": canon(r["out"])} for r in X])
                cells.append({"model": m, "model_version": model_version(m), "pipe": "system", "size": sname,
                              "h_px": h, "style": style, "config": m, "primary": True, "headline": True,
                              "seeds": seeds_of(X), **blk})
        out.append({k: c[k] for k in ("id", "kind", "expected", "wrong", "tol", "char_mm", "dist_mm", "steps",
                                      "expected_display", "wrong_display", "display_type", "primary_style",
                                      "digit_collision", "sizes")} | {"cells": cells})
    return out


def pool_values(cases: list[dict], engine_of) -> dict:
    """Per engine, size class and group (all; digit_collision / no_digit_collision as rendered), primary display
    style only, both parsers: silent confirm, false alarm, no number; plus exact read and decimal-point loss."""
    acc = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for c in cases:
        collide = LA._digits(c["expected_display"]) == LA._digits(c["wrong_display"])
        groups = ["all", "digit_collision" if collide else "no_digit_collision"]
        for cell in c["cells"]:
            eng = engine_of(c, cell)
            if eng is None or cell["size"] not in SIZES:
                continue
            for sc in {size_class(cell["size"]), "all_sizes"}:
                for g in groups:
                    a = acc[(eng, f"{sc} | {g}")]
                    for ps in LA.PARSERS:
                        for key in ("silent_confirm", "false_alarm", "no_number_wrong", "no_number_expected"):
                            r = cell["parsers"][ps][key]
                            a[f"{ps}.{key}"][0] += r["k"]
                            a[f"{ps}.{key}"][1] += r["n"]
                    for key in ("exact_read_wrong", "exact_read_expected", "dp_loss_wrong", "dp_loss_expected"):
                        if cell[key] is not None:
                            a[key][0] += cell[key]["k"]
                            a[key][1] += cell[key]["n"]
    out = defaultdict(dict)
    for (eng, key), d in sorted(acc.items()):
        out[eng][key] = {k: rate(*v) for k, v in d.items()}
    return dict(out)


def tesseract_value_cases(path: Path = TESS_JSON) -> list[dict] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text())["values"]["cases"]


def _engine(c: dict) -> str:
    return "tesseract" if c["model"] == "tesseract" else f"{c['model']} | {c['pipe']}"


def coverage(lp: list[dict], models: list[str]) -> set:
    """(pair, size, font, deg) with a complete `system` cell for every model: the cells every pool compares."""
    have = defaultdict(set)
    for p in lp:
        for c in p["cells"]:
            if c["pipe"] == "system":
                have[(p["id"], c["size"], c["font"], c["deg"])].add(c["model"])
    return {k for k, v in have.items() if v >= set(models)}


def analyse(rows: list[dict], pairs: list[dict], cases: list[dict], models: list[str], n_req: int = 0) -> dict:
    idx = index(rows)
    dropped: list = []
    lp = analyse_labels(pairs, idx, models, n_req, dropped)
    cov = coverage(lp, models)
    # every engine is pooled over the same (pair, size, font, deg) cells: those complete for every PP-OCR model
    lp = [{**p, "cells": [c for c in p["cells"] if (p["id"], c["size"], c["font"], c["deg"]) in cov]} for p in lp]
    tp = tesseract_cells()
    tess_all = headline_short_codes(tp, _engine).get("tesseract") if tp is not None else None
    if tp is not None:
        tp = [{**p, "cells": [c for c in p["cells"] if (p["id"], c["size"], c["font"], c["deg"]) in cov]}
              for p in tp]
    both = lp if tp is None else lp + tp      # pooled functions key every cell by its engine
    vc = analyse_values(cases, idx, models, n_req, dropped)
    have = defaultdict(set)
    for c in vc:
        for cell in c["cells"]:
            have[(c["id"], cell["size"])].add(cell["model"])
    vcov = {k for k, v in have.items() if v >= set(models)}
    vc = [{**c, "cells": [x for x in c["cells"] if (c["id"], x["size"]) in vcov]} for c in vc]
    tv = tesseract_value_cases()
    if tv is not None:
        tv = [{**c, "cells": [x for x in c["cells"] if (c["id"], x["size"]) in vcov]} for c in tv]

    def v_engine(case, cell):
        if "model" in cell:
            return f"{cell['model']} | system"
        return "tesseract" if cell.get("primary") and cell.get("headline") else None

    nfkc = sum(c["nfkc_changed"] for p in lp for c in p["cells"])
    return {
        "labels": {
            "pairs": lp,
            "pooled": pool_labels(both, _engine),
            "short_code_reject_design": headline_short_codes(both, _engine),
            "short_code_reject_design_tesseract_all_cells": tess_all,
            "per_pair_design_clean": per_pair_table(both, _engine, "design", "clean"),
            "per_pair_stream_clean": per_pair_table(both, _engine, "stream", "clean"),
            "nfkc_changed_reads": nfkc,
            "coverage": {"cells": len(cov),
                         "by_font_deg_size": dict(Counter(f"{f} | {d} | {s}" for _, s, f, d in sorted(cov))),
                         "note": "(pair, size, font, deg) cells complete for every model; Tesseract is pooled over "
                                 "the same cells"},
            "dropped_incomplete": dropped,
            "tesseract_source": str(TESS_JSON.relative_to(LA.ROOT)) if tp is not None else None,
        },
        "values": {
            "cases": vc,
            "pooled": pool_values(vc + (tv or []), v_engine),
            "coverage": {"cells": len(vcov), "by_size": dict(Counter(sz for _, sz in sorted(vcov))),
                         "note": "(case, size) cells complete for every model; Tesseract is pooled over the same "
                                 "cells"},
            "tesseract_source": "bench/results/lookalike.json values.cases[].cells (primary style, headline "
                                "config: sans -> eng-adaptbin, lcd7 -> 7seg-fitbin)" if tv is not None else None,
        },
    }


# ------------------------------------------------------------------------------------------- report
def _pc(r: dict | None, ci: bool = True) -> str:
    if not r or not r.get("n"):
        return "-"
    s = f"{100 * r['p']:.1f}"
    return s + (f" [{100 * r['ci95'][0]:.1f}, {100 * r['ci95'][1]:.1f}]" if ci else "")


def _engines(res: dict, pipes=("system",)) -> list[tuple[str, str]]:
    """(engine key, display name), Tesseract first."""
    out = [("tesseract", "Tesseract 5.3.4, same cells")]
    for m in MODEL_ORDER:
        if m in res["meta"]["models"]:
            for pipe in pipes:
                out.append((f"{m} | {pipe}", f"{MODELS[m]['label']}, {pipe}"))
    return out


def report(res: dict) -> str:
    meta, L, V = res["meta"], res["labels"], res["values"]
    P = L["pooled"]
    lines = []
    a = lines.append
    a("### P0. Run")
    a("")
    a("| quantity | value |")
    a("|---|---|")
    a(f"| cells / renders / reads | {meta['cells']} / {meta['renders']} / {meta['reads']} |")
    cov = L.get("coverage")
    if cov:
        a(f"| label cells analysed (pair x size x font x deg, complete for every model) | {cov['cells']}: "
          + ", ".join(f"{k.replace(' | ', ' / ')} {v}" for k, v in sorted(cov["by_font_deg_size"].items())) + " |")
        a(f"| incomplete cells left out | {len(L.get('dropped_incomplete', []))} |")
    a(f"| renders per cell | {meta['config']['n']} (seeds: bench/lookalike.py sample_rng, "
      f"BASE_SEED {meta['base_seed']}) |")
    a(f"| det + rec wall time summed over every read | {meta.get('read_wall_s_sum', 0) / 3600:.2f} h "
      f"({meta['workers']} worker process(es), 1 onnxruntime thread each, shared CPU) |")
    a("| wall time, last run segment | " + (f"{meta['wall_s']:.0f} s" if meta.get("wall_s") is not None
                                             else "n/a (finalised from the checkpoint; see bench/PPOCR.md Runtime)")
      + " |")
    v = meta["versions"]
    a(f"| software | Python {v['python']}, onnxruntime {v['onnxruntime']}, OpenCV {v['opencv']}, numpy {v['numpy']}, "
      f"rapidocr-onnxruntime {v['rapidocr-onnxruntime']}, onnxocr {v['onnxocr']}, pyclipper {v['pyclipper']}, "
      f"shapely {v['shapely']} |")
    a(f"| CPU | {v['cpu']}, {v['cpus']} vCPU, shared with other agents during the run |")
    a("")
    ct = meta.get("cpu_timing")
    if ct:
        a(f"CPU time per read, ms (one process, single-threaded onnxruntime FP32 on {ct['cpu']}; "
          "`time.process_time` on a fixed sample read after the run: " + ct["method"].split("sample: ")[1] + "):")
        a("")
        a("| model | sample | det / render | rec / crop | `system` / render | `rec_crop` / crop | renders |")
        a("|---|---|---|---|---|---|---|")
        for m, t in ct["by_model"].items():
            for g, x in t.items():
                a(f"| {MODELS[m]['label']} | {g} | {x['det_ms_per_render']} | {x['rec_ms_per_crop']} | "
                  f"{x['system_ms_per_render']} | {x['rec_crop_ms_per_crop']} | {x['renders']} |")
        a("")
    a("Wall-clock time per read during the run (mean over every read; inflated by the other agents' load on the "
      "shared CPU, so an upper bound):")
    a("")
    a("| model | wheel | pipeline | det ms / render | rec ms / crop | total ms / render | renders |")
    a("|---|---|---|---|---|---|---|")
    for m, t in meta["timing"].items():
        for pipe, x in t.items():
            mm = meta["models"][m]
            a(f"| {MODELS[m]['label']} | {mm['dist']} {mm['dist_version']} | {pipe} | {x['det_ms_per_render']} | "
              f"{x['rec_ms_per_crop']} | {x['ms_per_render']} | {x['renders']} |")
    a("")

    a("### P1. Short codes: `exact` (and the other matchers) rejecting the correct S1 / S2, design sizes, clean")
    a("")
    a("Expected labels of WL-2:t2 (`S1`) and WL-2:t3 (`S2`), % of frames [95 % CI]. Tesseract and `system`: LoFi + "
      "HiFi design sizes; `rec_crop`: the LoFi size only. Every row but the first is pooled over the same "
      "(pair, size, font) cells: those every PP-OCR model completed (P0 coverage).")
    a("")
    a("| engine | n | exact, S1 + S2 | exact, S1 | exact, S2 | norm | lev1 | aware |")
    a("|---|---|---|---|---|---|---|---|")
    H = dict(L["short_code_reject_design"])
    if L.get("short_code_reject_design_tesseract_all_cells"):
        H["tesseract_all"] = L["short_code_reject_design_tesseract_all_cells"]
    for eng, name in [("tesseract_all", "Tesseract 5.3.4, all its cycle-2 cells")] + _engines(res, PIPES):
        h = H.get(eng)
        if not h:
            continue
        a(f"| {name} | {h['exact | pooled']['n']} | {_pc(h.get('exact | pooled'))} | {_pc(h.get('exact | S1'))} | "
          f"{_pc(h.get('exact | S2'))} | {_pc(h.get('norm | pooled'))} | {_pc(h.get('lev1 | pooled'))} | "
          f"{_pc(h.get('aware | pooled'))} |")
    a("")

    a("### P2. Any-wrong read rate by string class (shown string, distinct images, both fonts), % [95 % CI]")
    a("")
    a("A wrong read is a non-empty read that is not the shown string after NFKC and whitespace removal "
      "(case-sensitive): the simulator's `misread_base` quantity. short_code = S1 / S2 / S3 (3 strings); other = the "
      "27 longer strings. Design = LoFi + HiFi sizes; for `rec_crop` it is the LoFi size only.")
    a("")
    cols = [("short_code | design | clean", "short, design"), ("short_code | stream | clean", "short, stream"),
            ("other | design | clean", "other, design"), ("other | stream | clean", "other, stream"),
            ("short_code | lofi | defocus1", "short, LoFi, defocus"),
            ("other | lofi | defocus1", "other, LoFi, defocus"), ("other | stream | defocus1", "other, stream, defocus")]
    a("| engine | " + " | ".join(c[1] for c in cols) + " |")
    a("|---|" + "---|" * len(cols))
    for eng, name in _engines(res, PIPES):
        if eng not in P:
            continue
        a(f"| {name} | " + " | ".join(_pc(P[eng]["any_wrong"].get(k)) for k, _ in cols) + " |")
    a("")
    a("No read (empty output) by the same pools:")
    a("")
    a("| engine | " + " | ".join(c[1] for c in cols) + " |")
    a("|---|" + "---|" * len(cols))
    for eng, name in _engines(res, PIPES):
        if eng not in P:
            continue
        a(f"| {name} | " + " | ".join(_pc(P[eng]["noread"].get(k), ci=False) for k, _ in cols) + " |")
    a("")

    a("### P3. False alarm (the correct label shown, read rejected) by the expected label's class, % [95 % CI]")
    a("")
    fcols = [("short_code | design | clean", "short, design"), ("short_code | stream | clean", "short, stream"),
             ("other | design | clean", "other, design"), ("other | stream | clean", "other, stream"),
             ("short_code | lofi | defocus1", "short, LoFi, defocus"),
             ("other | lofi | defocus1", "other, LoFi, defocus"), ("short_code | stream | defocus1", "short, stream, defocus"),
             ("other | stream | defocus1", "other, stream, defocus")]
    a("| engine | matcher | " + " | ".join(c[1] for c in fcols) + " |")
    a("|---|---|" + "---|" * len(fcols))
    for eng, name in _engines(res, PIPES):
        if eng not in P:
            continue
        for m in MATCHERS:
            a(f"| {name} | `{m}` | " + " | ".join(_pc(P[eng]["false_alarm"][m].get(k)) for k, _ in fcols) + " |")
    a("")

    a("### P4. Silent confirm (the lookalike shown, read accepted as the expected label) by edit distance, % [95 % CI]")
    a("")
    scols = [("d=1 | design | clean", "d=1, design"), ("d=1 | stream | clean", "d=1, stream"),
             ("d=2 | all_sizes | clean", "d=2, all sizes"), ("d=>=3 | all_sizes | clean", "d>=3, all sizes"),
             ("d=1 | lofi | defocus1", "d=1, LoFi, defocus"), ("d=1 | stream | defocus1", "d=1, stream, defocus")]
    a("| engine | matcher | " + " | ".join(c[1] for c in scols) + " |")
    a("|---|---|" + "---|" * len(scols))
    for eng, name in _engines(res, PIPES):
        if eng not in P:
            continue
        for m in MATCHERS:
            a(f"| {name} | `{m}` | " + " | ".join(_pc(P[eng]["silent_confirm"][m].get(k)) for k, _ in scols) + " |")
    a("")

    a("### P5. Per pair, design sizes (LoFi + HiFi), clean, both fonts: % of frames")
    a("")
    a("FA = false alarm (expected shown, rejected); SC = silent confirm (lookalike shown, accepted). T = Tesseract, "
      "v4 / v5 / v6 = PP-OCR `system`. Each entry pools 201 renders per (size, font) cell in the coverage set "
      "(P0): 804 with both fonts, 402 with DejaVu Sans only.")
    a("")
    engs = [("tesseract", "T")] + [(f"{m} | system", SHORT[m].replace("m", "").replace("t", ""))
                                   for m in MODEL_ORDER if m in meta["models"]]
    a("| pair | expected / lookalike | d | " + " | ".join(f"`exact` FA {n}" for _, n in engs) + " | "
      + " | ".join(f"`lev1` SC {n}" for _, n in engs) + " | " + " | ".join(f"`aware` FA {n}" for _, n in engs) + " |")
    a("|---|---|---|" + "---|" * (3 * len(engs)))
    T = L["per_pair_design_clean"]
    for p in L["pairs"]:
        row = T.get(p["id"], {})
        f = [_pc(row.get(e, {}).get("exact.reject_expected"), ci=False) for e, _ in engs]
        g = [_pc(row.get(e, {}).get("lev1.confirm_lookalike"), ci=False) for e, _ in engs]
        h = [_pc(row.get(e, {}).get("aware.reject_expected"), ci=False) for e, _ in engs]
        a(f"| {p['id']} | `{p['expected']}` / `{p['lookalike']}` | {p['edit_distance_norm']} | "
          + " | ".join(f + g + h) + " |")
    a("")

    a("### P6. Most common reads of the expected label in every PP-OCR cell whose `exact` false alarm exceeds 1 % "
      "(design sizes, clean)")
    a("")
    a("| pair | model | pipeline | font | size | top reads (count of 201) |")
    a("|---|---|---|---|---|---|")
    for p in L["pairs"]:
        for c in p["cells"]:
            if c["deg"] != "clean" or c["size_class"] != "design":
                continue
            if c["matchers"]["exact"]["reject_expected"]["p"] <= 0.01:
                continue
            tops = ", ".join(f"`{t}` {k}" for t, k in c["top_reads_expected"])
            a(f"| {p['id']} | {SHORT[c['model']]} | {c['pipe']} | {c['font']} | {c['size']} | {tops} |")
    a("")

    a("### P7. Values, primary display style, pooled over the 15 cases, % [95 % CI]")
    a("")
    a("Tesseract: each style's headline configuration (DejaVu digits `eng-adaptbin`, seven-segment `7seg-fitbin`), "
      "primary-style cells only. PP-OCR: `system`, no character whitelist.")
    a("")
    vcols = [("strict.silent_confirm", "all", "strict SC"), ("strict.false_alarm", "all", "strict FA"),
             ("fit.silent_confirm", "digit_collision", "fit SC, collisions"),
             ("fit.silent_confirm", "no_digit_collision", "fit SC, others"), ("fit.false_alarm", "all", "fit FA"),
             ("exact_read_expected", "all", "exact read, expected"), ("dp_loss_expected", "all", "dp loss, expected"),
             ("strict.no_number_expected", "all", "no number, expected")]
    VP = V["pooled"]
    for sc in ("design", "stream"):
        a(f"Size: {sc}.")
        a("")
        a("| engine | " + " | ".join(c[2] for c in vcols) + " |")
        a("|---|" + "---|" * len(vcols))
        for eng, name in _engines(res):
            if eng not in VP:
                continue
            a(f"| {name} | " + " | ".join(_pc(VP[eng].get(f"{sc} | {g}", {}).get(k)) for k, g, _ in vcols) + " |")
        a("")
    a("Value cells with any strict-parser false alarm or silent confirm above 1 % (PP-OCR):")
    a("")
    a("| case | model | size | strict FA | strict SC | top reads of the expected value |")
    a("|---|---|---|---|---|---|")
    for c in V["cases"]:
        for cell in c["cells"]:
            st = cell["parsers"]["strict"]
            if st["false_alarm"]["p"] > 0.01 or st["silent_confirm"]["p"] > 0.01:
                tops = ", ".join(f"`{t}` {k}" for t, k in cell["top_reads_expected"])
                a(f"| {c['id']} | {SHORT[cell['model']]} | {cell['size']} | {_pc(st['false_alarm'], ci=False)} | "
                  f"{_pc(st['silent_confirm'], ci=False)} | {tops} |")
    a("")
    return "\n".join(lines)



# ------------------------------------------------------------------------------------------- supplement
# Cycle-3 fixer pass (red-team findings on bench/PPOCR.md): (1) det_post, how far the `system` result depends on the
# DB post-process setting; (2) hifi_rev2, v6t at the sizes the live HiFi rev-2 camera gives (the main run is pinned
# to the cycle-2 cameras). Output: <out>/supplement.json and <out>/supplement_raw.csv.gz.
SUPP_DET_MODELS = ("ppocrv5_mobile", "ppocrv6_tiny")
SUPP_REV2_MODELS = ("ppocrv6_tiny",)
REV2_SIZES = {"hifi": "hifi", "stream": "stream_hifi"}     # supplement size name -> pairs[].sizes_live_params key
SUPP_QUICK = dict(n=6, pairs=3, cases=2)


def supplement_cells(pairs: list[dict], cases: list[dict], n: int) -> tuple[dict, dict]:
    """(det_post cells, hifi_rev2 cells), each {cell key: (cond, n, pipes, priority)}.
    det_post: every label string at the pinned LoFi size and the short codes also at the pinned HiFi size, both
    fonts, clean, read under every DET_POSTS setting (the same images as the main run's cells).
    hifi_rev2: every label string at the live HiFi rev-2 design and HiFi stream sizes (sizes_live_params), both fonts,
    clean and defocus1, and every value case in its primary style at the same two sizes, clean."""
    det, rev2 = {}, {}
    pipes = tuple(f"system@{k}" for k in DET_POSTS)
    for p in pairs:
        short = LA.string_class(p["expected"]) == "short_code"
        for text in (p["expected"], p["lookalike"]):
            for font in FONTS:
                for sname in ("lofi", "hifi") if short else ("lofi",):
                    cond = {"part": "A", "text": text, "style": font, "deg": "clean", "h": p["sizes"][sname]}
                    det[LA._key(cond)] = (cond, n, pipes, 0 if short else 1)
                for live in REV2_SIZES.values():
                    for deg in LABEL_DEGS:
                        cond = {"part": "A", "text": text, "style": font, "deg": deg,
                                "h": p["sizes_live_params"][live]}
                        rev2[LA._key(cond)] = (cond, n, ("system",), 0 if deg == "clean" else 2)
    for c in cases:
        for text in (c["expected_display"], c["wrong_display"]):
            for live in REV2_SIZES.values():
                cond = {"part": "B", "text": text, "style": c["primary_style"], "deg": "clean",
                        "h": c["sizes_live_params"][live]}
                rev2[LA._key(cond)] = (cond, n, ("system",), 1)
    return det, rev2


def _supp_label_cells(pairs: list[dict], idx: dict, model: str, pipe: str, sizes: dict, degs, n_req: int) -> list:
    """Pairs with their cells for one model and pipe; `sizes` maps a cell's size name to each pair's sizes key."""
    out = []
    for p in pairs:
        cells = []
        for sname, skey in sizes.items():
            h = p[skey[0]][skey[1]]
            for font in FONTS:
                for deg in degs:
                    L = idx.get(("A", p["lookalike"], font, deg, round(h, 2), model, pipe))
                    E = idx.get(("A", p["expected"], font, deg, round(h, 2), model, pipe))
                    if not L or not E or len(L) < n_req or len(E) < n_req:
                        continue
                    cells.append({"model": model, "model_version": model_version(model), "pipe": pipe,
                                  "size": sname, "size_class": size_class(sname), "h_px": h, "font": font,
                                  "deg": deg, "seeds": seeds_of(E), **label_cell(p, L, E)})
        out.append({**{k: p[k] for k in ("id", "expected", "lookalike", "variant", "edit_distance_norm")},
                    "cells": cells})
    return out


def _top_short(pp: list[dict]) -> dict:
    """Top reads of the expected S1 / S2 per size and font."""
    return {f"{p['expected']} | {c['size']} | {c['font']}": c["top_reads_expected"]
            for p in pp if not p["variant"] and LA.string_class(p["expected"]) == "short_code" for c in p["cells"]}


def analyse_supplement(rows: list[dict], pairs: list[dict], cases: list[dict], n_req: int,
                       main_raw: Path | None = None) -> dict:
    idx = index(rows)
    det = {}
    for m in SUPP_DET_MODELS:
        for k in DET_POSTS:
            pipe = f"system@{k}"
            pp = _supp_label_cells(pairs, idx, m, pipe, {"lofi": ("sizes", "lofi"), "hifi": ("sizes", "hifi")},
                                   ("clean",), n_req)
            if not any(p["cells"] for p in pp):
                continue
            eng = f"{m} | {pipe}"
            pool = pool_labels(pp, lambda c, e=eng: e)[eng]
            det[eng] = {"model": m, "model_version": model_version(m), "det_post": DET_POSTS[k],
                        "short_code_reject_design": headline_short_codes(pp, lambda c, e=eng: e).get(eng),
                        "false_alarm": {mt: {key: v for key, v in d.items() if key.endswith("| lofi | clean")
                                             or key.startswith("short_code | design")}
                                        for mt, d in pool["false_alarm"].items()},
                        "silent_confirm": {mt: {key: v for key, v in d.items() if key.endswith("| lofi | clean")}
                                           for mt, d in pool["silent_confirm"].items()},
                        "any_wrong": {key: v for key, v in pool["any_wrong"].items()
                                      if key.endswith("| lofi | clean") or key.startswith("short_code | design")},
                        "split_boxes_expected_other_lofi": rate(*map(sum, zip(*[
                            (c["split_boxes_expected"]["k"], c["split_boxes_expected"]["n"])
                            for p in pp if not p["variant"] and LA.string_class(p["expected"]) == "other"
                            for c in p["cells"] if c["size"] == "lofi"] or [(0, 0)]))),
                        "short_code_top_reads": _top_short(pp)}
    repro = None
    if main_raw is not None and main_raw.exists():
        main = {(r["text"], r["style"], r["deg"], round(r["h"], 2), r["model"], r["i"]): (r["out"], r["nbox"])
                for r in read_raw(main_raw) if r["pipe"] == "system" and r["part"] == "A"}
        cmp = [(main.get((r["text"], r["style"], r["deg"], round(r["h"], 2), r["model"], r["i"])),
                (r["out"], r["nbox"])) for r in rows if r["pipe"] == "system@paddlex_1.5"]
        cmp = [(a, b) for a, b in cmp if a is not None]
        repro = {"compared": len(cmp), "mismatched": sum(a != b for a, b in cmp),
                 "what": "system@paddlex_1.5 reads against the main run's system reads of the same images "
                         "(bench/results/ppocr/raw.csv.gz)"}
    rev2 = {}
    for m in SUPP_REV2_MODELS:
        pp = _supp_label_cells(pairs, idx, m, "system",
                               {s: ("sizes_live_params", live) for s, live in REV2_SIZES.items()}, LABEL_DEGS, n_req)
        if not any(p["cells"] for p in pp):
            continue
        eng = f"{m} | system | hifi_rev2"
        vc = []
        for c in cases:
            cells = []
            for sname, live in REV2_SIZES.items():
                h = c["sizes_live_params"][live]
                W = idx.get(("B", c["wrong_display"], c["primary_style"], "clean", round(h, 2), m, "system"))
                X = idx.get(("B", c["expected_display"], c["primary_style"], "clean", round(h, 2), m, "system"))
                if not W or not X or len(W) < n_req or len(X) < n_req:
                    continue
                blk = LA._value_block(c, [{"out": canon(r["out"])} for r in W], [{"out": canon(r["out"])} for r in X])
                cells.append({"model": m, "size": sname, "h_px": h, "style": c["primary_style"],
                              "seeds": seeds_of(X), **blk})
            vc.append({"id": c["id"], "expected_display": c["expected_display"],
                       "wrong_display": c["wrong_display"], "primary_style": c["primary_style"], "cells": cells})
        rev2[eng] = {"model": m, "model_version": model_version(m),
                     "label_pooled": pool_labels(pp, lambda c, e=eng: e).get(eng),
                     "short_code_reject_design": headline_short_codes(pp, lambda c, e=eng: e).get(eng),
                     "short_code_top_reads": _top_short([{**p, "cells": [c for c in p["cells"]
                                                                         if c["deg"] == "clean"]} for p in pp]),
                     "values_pooled": pool_values(vc, lambda case, cell, e=eng: e).get(eng),
                     "label_pairs": pp, "value_cases": vc}
    return {"det_post": det, "det_post_reproduces_main_run": repro, "hifi_rev2": rev2}


def supplement_meta(n: int, wall_s: float, rows: list[dict], workers: int) -> dict:
    return {
        "generated": date.today().isoformat(), "base_seed": LA.BASE_SEED, "n": n,
        "seeding": "bench/lookalike.py sample_rng(cell, i), as the main run: the det_post cells are the main run's "
                   "images; the hifi_rev2 cells are new sizes, so new images",
        "blocks": {
            "det_post": "models " + ", ".join(SUPP_DET_MODELS) + "; every label string at the pinned LoFi size and "
                        "the short codes S1 / S2 / S3 also at the pinned HiFi size; DejaVu Sans and Sans Mono; "
                        "clean; `system` under each DET_POSTS setting (one detector pass, the boxes of each setting)",
            "hifi_rev2": "models " + ", ".join(SUPP_REV2_MODELS) + "; every label string at the live HiFi rev-2 "
                         "design size and the HiFi stream size (pairs[].sizes_live_params hifi, stream_hifi), both "
                         "fonts, clean and defocus1; every value case in its primary style at the same two sizes, "
                         "clean; `system` with DET_POST"},
        "det_posts": DET_POSTS, "versions": versions(), "workers": workers,
        "live_params_cameras_at_run": LA.cameras(), "wall_s": round(wall_s, 1) if wall_s is not None else None,
        "renders": len({(r["part"], r["text"], r["style"], r["deg"], r["h"], r["i"]) for r in rows}),
        "reads": len(rows),
        "status": "synthetic render bench output (ideal optics, flat targets, DejaVu fonts, onnxruntime FP32 on an "
                  "x86 CPU): cite as 'derived: bench/results/ppocr/supplement.json, ...', never as MEASURED",
    }


def supplement_main(a, out: Path) -> int:
    cfg = SUPP_QUICK if a.quick else FULL
    if a.report:
        print(report_supplement(json.loads((out / "supplement.json").read_text()),
                                json.loads((RESULTS / "ppocr.json").read_text())))
        return 0
    pairs = select_pairs(pinned_pairs(), cfg["pairs"])
    cases = pinned_cases()[:cfg["cases"]] if cfg["cases"] else pinned_cases()
    if a.analyse_only:
        meta = json.loads((out / "supplement.json").read_text())["meta"]
        rows = read_raw(out / "supplement_raw.csv.gz")
    else:
        for m in sorted(set(SUPP_DET_MODELS) | set(SUPP_REV2_MODELS)):
            st = model_status(m)
            if not st["available"]:
                print(f"[ppocr] {m}: {st['reason']}")
                return 1
        det, rev2 = supplement_cells(pairs, cases, cfg["n"])
        ck = Path(a.checkpoint) if a.checkpoint else None
        r1, _t1, w1 = collect(det, list(SUPP_DET_MODELS), a.workers, ck, run=not a.checkpoint_only)
        r2, _t2, w2 = collect(rev2, list(SUPP_REV2_MODELS), a.workers, ck, run=not a.checkpoint_only)
        seen, rows = set(), []
        for r in r1 + r2:                     # a shared checkpoint holds both blocks: keep each read once
            k = (r["part"], r["text"], r["style"], r["deg"], float(r["h"]), r["model"], r["pipe"], int(r["i"]))
            if k not in seen:
                seen.add(k)
                rows.append(r)
        write_raw(out / "supplement_raw.csv.gz", rows)
        meta = supplement_meta(cfg["n"], None if a.checkpoint_only else w1 + w2, rows, a.workers)
    res = {"meta": meta, **analyse_supplement(rows, pairs, cases, cfg["n"],
                                              None if a.quick else RESULTS / "raw.csv.gz")}
    _dump(out / "supplement.json", res)
    print(f"[ppocr] wrote {out / 'supplement.json'} and {out / 'supplement_raw.csv.gz'}")
    return 0


def report_supplement(sup: dict, main: dict | None = None) -> str:
    lines: list[str] = []
    a = lines.append
    a("### S1. DB post-process sensitivity: `system` under four DB settings, clean, both fonts, % [95 % CI]")
    a("")
    a("Short codes: `S1` / `S2` expected at the LoFi + HiFi design sizes (n per row in the column); other labels "
      "and silent confirm: the LoFi size (`supplement.json` det_post).")
    a("")
    a("| model | DB setting (thresh / box_thresh / unclip) | n S1 / S2 | `exact` rejects S1 / S2 | "
      "`norm` rejects S1 / S2 | "
      "`exact` FA, other, LoFi | `norm` FA, other, LoFi | `aware` FA, other, LoFi | `lev1` SC, d = 1, LoFi | "
      "`norm` SC, d = 1, LoFi | any-wrong, other, LoFi | split boxes, other, LoFi |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for eng, d in sup["det_post"].items():
        dp = d["det_post"]
        sc = d["short_code_reject_design"] or {}
        fa, sc1 = d["false_alarm"], d["silent_confirm"]
        a(f"| {SHORT[d['model']]} | `{eng.split('@')[1]}` ({dp['thresh']} / {dp['box_thresh']} / "
          f"{dp['unclip_ratio']}) | {(sc.get('exact | pooled') or {}).get('n', '-')} | "
          f"{_pc(sc.get('exact | pooled'))} | {_pc(sc.get('norm | pooled'))} | "
          f"{_pc(fa['exact'].get('other | lofi | clean'))} | {_pc(fa['norm'].get('other | lofi | clean'))} | "
          f"{_pc(fa['aware'].get('other | lofi | clean'))} | {_pc(sc1['lev1'].get('d=1 | lofi | clean'))} | "
          f"{_pc(sc1['norm'].get('d=1 | lofi | clean'))} | {_pc(d['any_wrong'].get('other | lofi | clean'))} | "
          f"{_pc(d['split_boxes_expected_other_lofi'])} |")
    rp = sup.get("det_post_reproduces_main_run")
    if rp:
        a("")
        a(f"`paddlex_1.5` against the main run's reads of the same images: {rp['mismatched']} of {rp['compared']} "
          "reads differ.")
    a("")
    a("Top reads of `S1` / `S2` where a setting rejects them (`exact`):")
    a("")
    a("| model | DB setting | label, size, font | top reads (count of n) |")
    a("|---|---|---|---|")
    for eng, d in sup["det_post"].items():
        for key, tops in d["short_code_top_reads"].items():
            lab = key.split(" | ")[0]
            if any(t != lab for t, _ in tops):
                a(f"| {SHORT[d['model']]} | `{eng.split('@')[1]}` | {key.replace(' | ', ', ')} | "
                  + ", ".join(f"`{t}` {k}" for t, k in tops) + " |")
    a("")
    a("### S2. v6t at the HiFi rev-2 camera's sizes against the cycle-2 HiFi sizes, `system`, % [95 % CI]")
    a("")
    a("Rev 2: OAK-FFC IMX378, 4056 px over 69 deg (16.84 px for a 2 mm label at 400 mm; HiFi stream 6.98 px). Cycle 2: "
      "Arducam IMX519, 4656 px over 66 deg (20.21 px; stream 7.39 px), from `ppocr.json` labels.pooled and "
      "values.pooled. Both fonts.")
    a("")
    rows = [("any-wrong, other labels", "any_wrong", None, "other | {s} | {d}"),
            ("any-wrong, short codes", "any_wrong", None, "short_code | {s} | {d}"),
            ("`exact` FA, short codes", "false_alarm", "exact", "short_code | {s} | {d}"),
            ("`exact` FA, other labels", "false_alarm", "exact", "other | {s} | {d}"),
            ("`norm` FA, short codes", "false_alarm", "norm", "short_code | {s} | {d}"),
            ("`norm` FA, other labels", "false_alarm", "norm", "other | {s} | {d}"),
            ("`aware` FA, other labels", "false_alarm", "aware", "other | {s} | {d}"),
            ("`norm` SC, d = 1", "silent_confirm", "norm", "d=1 | {s} | {d}"),
            ("`lev1` SC, d = 1", "silent_confirm", "lev1", "d=1 | {s} | {d}"),
            ("`aware` SC, d = 1", "silent_confirm", "aware", "d=1 | {s} | {d}")]
    for eng, d in sup["hifi_rev2"].items():
        m = d["model"]
        mp = (main or {}).get("labels", {}).get("pooled", {}).get(f"{m} | system", {})
        R2 = d["label_pooled"]
        for deg in LABEL_DEGS:
            a(f"{SHORT[m]}, {deg}:")
            a("")
            a("| quantity | HiFi design, rev 2 | HiFi design, cycle 2 | HiFi stream, rev 2 (69 deg) | "
              "stream, cycle 2 (66 deg) |")
            a("|---|---|---|---|---|")
            for name, kind, mt, key in rows:
                def g(src, s, kind=kind, mt=mt, key=key, deg=deg):
                    x = src.get(kind, {})
                    x = x.get(mt, {}) if mt else x
                    return _pc(x.get(key.format(s=s, d=deg)))
                a(f"| {name} | {g(R2, 'hifi')} | {g(mp, 'hifi')} | {g(R2, 'stream')} | {g(mp, 'stream')} |")
            a("")
        VP = d.get("values_pooled") or {}
        MV = (main or {}).get("values", {}).get("pooled", {}).get(f"{m} | system", {})
        if VP:
            a(f"{SHORT[m]} values, primary style, clean, pooled over the 15 cases:")
            a("")
            a("| quantity | HiFi design, rev 2 | design (LoFi + HiFi), cycle 2 | HiFi stream, rev 2 | "
              "stream, cycle 2 |")
            a("|---|---|---|---|---|")
            for k, name in (("strict.silent_confirm", "`strict` SC"), ("strict.false_alarm", "`strict` FA"),
                            ("fit.silent_confirm", "`fit` SC"), ("exact_read_expected", "exact read, expected"),
                            ("exact_read_wrong", "exact read, wrong display")):
                a(f"| {name} | {_pc(VP.get('design | all', {}).get(k))} | {_pc(MV.get('design | all', {}).get(k))} | "
                  f"{_pc(VP.get('stream | all', {}).get(k))} | {_pc(MV.get('stream | all', {}).get(k))} |")
            a("")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
