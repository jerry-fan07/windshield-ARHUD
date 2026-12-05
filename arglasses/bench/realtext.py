"""Real-frame text bench (backlog B-52, B-64): the synthetic-to-real gap of the bench's OCR curves on head-worn frames.

Every OCR number behind the simulator's text channel (assistant/sim/model.yaml ocr_logistic_width_px, misread_base;
requirements ocr_min_px) comes from synthetic renders with ideal optics (bench/README.md, bench/PPOCR.md). This module
reads real word crops cut from head-worn camera frames, ICDAR 2015 Robust Reading Challenge 4 (Incidental Scene Text,
captured with Google Glass), with the bench's own decoders, bins them by estimated cap height in real pixels, and
compares each bin with the synthetic curve at the same height.

    cd arglasses
    python3 -m bench.realtext --fetch            # once: sparse git clone of the pinned copy into the cache
    python3 -m bench.realtext                    # full run -> bench/results/realtext/realtext.json
    python3 -m bench.realtext --quick            # smoke run (40 words per split), output to a temp dir
    python3 -m bench.realtext --analyse-only     # re-analyse the cached decodes (no OCR)

Data. The Task 4.3 word crops (ch4_training_word_images_gt: 4,468 crops + gt.txt + coords.txt;
ch4_test_word_images_gt: 2,077 crops + coords.txt, with Challenge4_Test_Task3_GT.txt) from a public GitHub copy
pinned by commit (SOURCE). The Hugging Face mirrors the scouts found (MiXaiLL76/ICDAR2015_OCR, Bekhouche/IC15_STR,
dlxjj/ICDAR2015) keep their files on the Xet CDN (us.aws.cdn.hf.co), which this sandbox's proxy refuses; a parquet
mirror can be loaded with load_parquet() (not wired to the command line; needs pyarrow; no quadrilaterals, so the
height falls back to the crop height). Files are cached outside the repository ($ARGLASSES_CACHE/realtext or
~/.cache/arglasses/realtext); nothing from the dataset (image, transcription or read string) is written to the
repository, only aggregates.

Height. The bench's x axis is the cap height (the ink height of a flat 'H') in pixels of the image the decoder
receives (bench/render.py). For a real word:
    h_quad   the word quadrilateral's height in pixel rows (mean of its two side edges + 1, the vertices being
             inclusive pixel coordinates) from coords.txt, in native frame pixels
             (each crop is the axis-aligned bounding box of its quad; coords.txt gives the quad in crop pixels)
    r(text)  ink extent of the transcription / ink extent of 'H', both in DejaVu Sans (the bench font): 1.00 for
             caps and digits, about 1.33 for words with ascenders and descenders, 0.75 for x-height-only words
    m(h)     the annotators' margin: h_quad / ink height, measured on rectified caps/digit words (Otsu ink rows),
             median per h_quad band (margin_calibration)
    h_cap  = h_quad / (r(text) * m(h_quad))
Sensitivities re-bin the same decodes with m = 1 (a tight quad) and with m from the bench's own sub-pixel ink
estimator (render.measured_cap_px); the upscale decision of the adapt pipeline always uses the primary h_cap.

Vertical quads. A word whose quad is taller than wide (h_quad > w_quad; every IC15 recognition word has >= 3
characters) is stacked vertical or 90-degree-rotated text: its h_quad measures the word's length, not its character
height. Such words are decoded but excluded from every bin, fit, ratio and the margin calibration; their own rates are
reported in 'vertical_quads' and their count in meta.dataset.gt[split]['excluded_vertical_quad'].

Crops. 'rect': the quad warped to a horizontal w x h_quad rectangle (cubic), as a text detector's rotated crop
(PaddleOCR get_rotate_crop_image) would give, without its 90-degree rotation of crops with h/w >= 1.5 (vertical words
are excluded instead); 'native': the crop as distributed (axis-aligned box, text may be tilted). Plain names are
padded by max(round(h_cap), 6) px on every side with the median of the crop's border (the bench pads its renders with
paper white by the same rule); '_tight' names are not padded. Tesseract reads 'rect' (headline), 'rect_tight' (to
record what the padding changes) and 'native' in 8-bit grey. PP-OCR reads colour 'rect_tight' (headline: the
annotators' quad stands in for the DB detector box the designs crop), 'rect' (the bench's padded crop, paired with
ppocr.json 'rec_crop', which read renders with the same margin) and 'native_tight' (the STR benchmark input). The
pairing matters: PP-OCRv5 mobile reads far fewer padded rectified test crops than unpadded ones (realtext.json
'overall'), because the recogniser resizes the crop to 48 px high, so a margin of one cap height on each side shrinks
the text to a third of its input.

Decoders. Tesseract 5.3.4 through bench/decode.py (prep_for_ocr, tesseract_args, ocr_batch, outcome; imported
read-only): adapt-stock (upscale to a 32 px cap below 14 px, defaults) and adapt-format (same, plus a character
whitelist and dictionaries off). A real word has no class, so 'format' whitelists the character classes the
transcription uses (A-Z if it has a capital, a-z if lower case, 0-9 if a digit) plus its other characters: the
analogue of the bench's 'LOT' class whitelist A-Z0-9, which allows every character of the class, not only the
string's own. The whitelist is taken from the ground-truth transcription, an oracle no deployed reader has, so the
adapt-format real rates are optimistic. PP-OCRv5 mobile and PP-OCRv6 tiny recognisers through bench/ppocr.py
(Recognizer; read-only; a model that is not available stops the run unless --no-ppocr), on the test split only
(PaddleOCR's recognition training guide uses ICDAR2015 as its quick-start dataset and ships its train and test label
files, https://raw.githubusercontent.com/PaddlePaddle/PaddleOCR/main/docs/version2.x/ppocr/model_train/recognition.en.md
lines 86-96, so the training split may be in a recogniser's training data).

Outcomes (bench/decode.py outcome, after whitespace removal, case-sensitive; PP-OCR reads NFKC-normalised first, as
bench/ppocr.py canon): read = exact match; empty = nothing read; any_wrong = a non-empty wrong string (the
simulator's misread quantity). read + empty + any_wrong = 1 for every word. read_casefold (case ignored) is a
diagnostic. Rates carry Wilson 95 % intervals (bench/stats.py wilson).

Synthetic reference. bench/results/ocr_main.json points, style sans, classes lot + pn pooled (200 renders per
height), the same config; for each real word the synthetic rate is linearly interpolated at its h_cap on the grid
(4-30 px; clamped at 30 px above it, and the clamped share is reported); a bin's reference is the mean over its words.
Ratios real / synthetic carry a parametric bootstrap CI (both arms resampled Binomial(n, k / n), as bench/stats.py).
PP-OCR is compared with bench/results/ppocr/ppocr.json (clean label cells, expected strings) in the same height band:
its 'system' pipeline with real 'rect_tight' crops, its 'rec_crop' pipeline with real 'rect' crops (PP_SYN_PREP).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OMP_THREAD_LIMIT", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import datetime  # noqa: E402
import functools  # noqa: E402
import gzip  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from dataclasses import dataclass  # noqa: E402
from pathlib import Path  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from . import decode as D  # noqa: E402
from . import render as R  # noqa: E402
from . import stats as S  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "realtext"
OCR_MAIN = HERE / "results" / "ocr_main.json"
PPOCR_JSON = HERE / "results" / "ppocr" / "ppocr.json"

SOURCE = {
    "dataset": "ICDAR 2015 Robust Reading Competition, Challenge 4 'Incidental Scene Text', Task 4.3 word "
               "recognition crops (Karatzas et al., ICDAR 2015, pp. 1156-1160, doi:10.1109/ICDAR.2015.7333942)",
    "capture": "captured with Google Glass under the wearer's natural movements; many crops noisy, blurry or rotated, "
               "some low resolution (Baek et al. 2019, https://arxiv.org/pdf/1904.01906 section 2.2); incidental "
               "text, no intentional focus on it (Karatzas et al. 2015)",
    "repo": "https://github.com/altamisatmaja/eastimg-cv",
    "commit": "97206e4b11966d3b7f67746d98d860d925efb6b9",
    "files_added_in": "9b6bff415e310793c9a42fcb385a23b779f9bfa4 (2025-06-04)",
    "sparse_path": "/data/ch3_word_recognition/",
    "splits": {
        "test": {"dir": "data/ch3_word_recognition/test_set/ch4_test_word_images_gt",
                 "gt": "data/ch3_word_recognition/test_set/Challenge4_Test_Task3_GT.txt",
                 "coords": "data/ch3_word_recognition/test_set/ch4_test_word_images_gt/coords.txt"},
        "train": {"dir": "data/ch3_word_recognition/training_set/ch4_training_word_images_gt",
                  "gt": "data/ch3_word_recognition/training_set/ch4_training_word_images_gt/gt.txt",
                  "coords": "data/ch3_word_recognition/training_set/ch4_training_word_images_gt/coords.txt"},
    },
}
# Provenance check made when the copy was chosen (2026-12-05, git ls-tree of blob-less clones, no blob downloaded):
# every word_N.png git blob id of SOURCE equals the one at the same name in three independent GitHub copies.
CROSS_CHECK = [
    {"repo": "https://github.com/UserWangZz/ocr_training", "commit": "37f68b5ce0cc9b612c79253ce9b7870b9b717a6d",
     "test_identical": [2077, 2077], "train_identical": [4468, 4468],
     "note": "its test coords.txt, train coords.txt and train gt.txt have other blob ids (8eaecf41, cad00a4c, "
             "d77e3fa2): LF line endings where SOURCE has CRLF, identical after normalising line endings (checked "
             "by the cycle-4 fixer, 2026-12-05)"},
    {"repo": "https://github.com/bhuvicodes2005/Light-weight-Dataset-Pruning-for-Optical-Character-Recognition-OCR",
     "commit": "d2e2a3fb2ae5bd0ee488617a10cba66faf30015a", "test_identical": [2077, 2077],
     "train_identical": [4468, 4468], "note": "its test gt.txt has the same git blob id as SOURCE's "
                                              "Challenge4_Test_Task3_GT.txt (c76ef9be); its coords.txt files and "
                                              "train gt.txt are the UserWangZz blobs (LF line endings, identical "
                                              "to SOURCE's after normalisation)"},
    {"repo": "https://github.com/simplify23/Light-STR-Competition-No.5", "commit":
     "281b5e55f2a8129cff9a43d03e813cee3cc09512", "test_identical": [2077, 2077], "train_identical": [4468, 4468],
     "note": "its train gt.txt and both coords.txt have the same git blob ids as SOURCE's"},
]
LICENCE = {
    "status": "UNVERIFIED",
    "original_terms": "not read: rrc.cvc.uab.es (the Robust Reading Competition portal, downloads after "
                      "registration) is not reachable from this sandbox",
    "secondary": "CC BY 4.0 per open-mmlab/mmocr dataset_zoo/icdar2015/metafile.yml and ku21fan/STR-Fewer-Labels "
                 "data.md (which links https://rrc.cvc.uab.es/?ch=4&com=downloads); the GitHub copy carries no "
                 "licence statement for the data; the Hugging Face uploaders' licence tags conflict "
                 "(MiXaiLL76/ICDAR2015_OCR 'license:mit', Bekhouche/IC15_STR 'license:cc-by-4.0', dlxjj/ICDAR2015 "
                 "none; huggingface.co/api/datasets, 2026-12-05)",
    "use_here": "research benchmarking; only aggregate rates are committed, no image, transcription or read string",
}
HF_BLOCKED = ("Hugging Face mirrors MiXaiLL76/ICDAR2015_OCR @7993b8bd, Bekhouche/IC15_STR @e5254a03, dlxjj/ICDAR2015 "
              "@58ed0792: every data file answers 302 to us.aws.cdn.hf.co, refused by the sandbox proxy (403), "
              "2026-12-05; dlxjj/ICDAR2015 holds only the Task 4.1 zips (full frames and localisation GT), not "
              "word crops")

DONT_CARE = ("###", "#", "")
TESS_CONFIGS = ("adapt-stock", "adapt-format")
PP_MODELS = ("ppocrv5_mobile", "ppocrv6_tiny")
TESS_PREPS = ("rect", "rect_tight", "native")
PP_PREPS = ("rect_tight", "rect", "native_tight")
PREPS = TESS_PREPS + tuple(p for p in PP_PREPS if p not in TESS_PREPS)
HEADLINE_PREP = {"tesseract": "rect", "ppocr": "rect_tight"}
# which real crop each synthetic PP-OCR pipeline is compared with (bench/results/ppocr/ppocr.json): 'system' crops a
# DB detector box (unclip 1.5) tightly; 'rec_crop' fed the render with the bench's max(h, 6) px margin
PP_SYN_PREP = {"system": "rect_tight", "rec_crop": "rect"}
SERIES = ("all", "upper_digit", "mixed")
# Bins of estimated cap height, real px, half-open [lo, hi). MAIN follows the item spec (12-16, 16-20, 20-28, 28-40)
# plus the ends; SPLIT separates the 14 px adapt switch (bench/decode.py ADAPT_BELOW_PX).
MAIN_BINS = ((0, 8), (8, 12), (12, 16), (16, 20), (20, 28), (28, 40), (40, None))
SPLIT_BINS = ((12, 14), (14, 16))
# the procedures' reads span about 15-41 real px (requirements.yaml ocr_min_px note: 20.0 / 16.8 simulator px at the
# smallest, i.e. 17.7 / 14.7 real px; bench/README.md: a 3.5 mm pipette digit at 300 mm is 41.4 px): one pooled band
PROCEDURE_BAND = (16, 40)
FIT_EDGES = tuple(range(4, 20)) + (20, 22, 24, 26, 28, 32, 36, 40, 48)   # fine bins for the logistic fits
N_TARGET = 200
B_RATIO = 2000
B_FIT = 400
MARGIN_BANDS = ((0, 16), (16, 24), (24, 40), (40, 80), (80, None))   # h_quad bands of the margin calibration
MARGIN_MIN_QUAD_PX = 12.0
VERTICAL_ASPECT_BINS = ((1.0, 1.2), (1.2, 1.5), (1.5, None))   # h_quad / w_quad of the excluded words (> 1)
SYN_STYLE, SYN_CLASSES = "sans", ("lot", "pn")
SEED = 20261205


# ------------------------------------------------------------------------------------------- dataset
@dataclass
class Word:
    split: str
    idx: int                 # N of word_N.png
    text: str
    quad: np.ndarray | None  # 4 x 2, crop pixels, clockwise from the top-left of the word
    path: Path | None = None
    data: bytes | None = None    # encoded image (parquet source)

    @property
    def name(self) -> str:
        return f"word_{self.idx}.png"


def cache_dir() -> Path:
    base = os.environ.get("ARGLASSES_CACHE")
    return (Path(base) if base else Path.home() / ".cache" / "arglasses") / "realtext"


def default_root() -> Path:
    return cache_dir() / "eastimg-cv"


_GT_LINE = re.compile(r'^(word_(\d+)\.png),\s*"(.*)"\s*$')


def parse_gt(text: str) -> list[tuple[int, str]]:
    """ICDAR 2015 Task 4.3 GT lines 'word_N.png, "transcription"' -> [(N, transcription)]. A BOM and CRLF are
    tolerated; '\\"' and '\\\\' inside the quotes are unescaped."""
    out = []
    for i, line in enumerate(text.lstrip("﻿").splitlines()):
        if not line.strip():
            continue
        m = _GT_LINE.match(line.strip("\r"))
        if not m:
            raise ValueError(f"GT line {i + 1}: not 'word_N.png, \"...\"'")
        out.append((int(m.group(2)), re.sub(r'\\(["\\])', r"\1", m.group(3))))
    return out


def parse_coords(text: str) -> dict[int, np.ndarray]:
    """coords.txt lines 'word_N.png,x1,y1,x2,y2,x3,y3,x4,y4' (crop pixels) -> {N: 4 x 2 array}."""
    out = {}
    for i, line in enumerate(text.lstrip("﻿").splitlines()):
        line = line.strip()
        if not line:
            continue
        p = line.split(",")
        m = re.fullmatch(r"word_(\d+)\.png", p[0].strip())
        if not m or len(p) != 9:
            raise ValueError(f"coords line {i + 1}: not 'word_N.png,x1,...,y4'")
        out[int(m.group(1))] = np.array([float(v) for v in p[1:]], float).reshape(4, 2)
    return out


def load_split(root: Path, split: str) -> list[Word]:
    sp = SOURCE["splits"][split]
    gt = parse_gt((root / sp["gt"]).read_text(encoding="utf-8-sig"))
    co = parse_coords((root / sp["coords"]).read_text(encoding="utf-8-sig"))
    words = []
    for idx, text in gt:
        if idx not in co:
            raise ValueError(f"{split}: word_{idx}.png has no coords line")
        p = root / sp["dir"] / f"word_{idx}.png"
        if not p.exists():
            raise FileNotFoundError(p)
        words.append(Word(split, idx, text, co[idx], path=p))
    return words


def load_parquet(path: Path, split: str) -> list[Word]:
    """A Hugging Face parquet mirror (columns image {bytes, path} and text, e.g. MiXaiLL76/ICDAR2015_OCR). Needs
    pyarrow. No quadrilateral: the height falls back to the crop height (quad = the crop's own box)."""
    import pyarrow.parquet as pq
    t = pq.read_table(path, columns=["image", "text"]).to_pylist()
    return [Word(split, i + 1, r["text"], None, data=r["image"]["bytes"]) for i, r in enumerate(t)]


def split_dont_care(words: list[Word]) -> tuple[list[Word], dict]:
    """Drop don't-care words (transcription '###', '#' or empty). Returns (kept, {'###': n, '#': n, '': n})."""
    removed = {k: 0 for k in DONT_CARE}
    kept = []
    for w in words:
        t = w.text.strip()
        if t in removed:
            removed[t] += 1
        else:
            kept.append(w)
    return kept, removed


def read_image(w: Word) -> np.ndarray:
    """BGR uint8."""
    if w.data is not None:
        img = cv2.imdecode(np.frombuffer(w.data, np.uint8), cv2.IMREAD_COLOR)
    else:
        img = cv2.imread(str(w.path), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"cannot decode {w.split}/{w.name}")
    return img


def word_quad(w: Word, img: np.ndarray) -> np.ndarray:
    if w.quad is not None:
        return w.quad
    h, wd = img.shape[:2]
    return np.array([[0, 0], [wd - 1, 0], [wd - 1, h - 1], [0, h - 1]], float)


def dataset_digest(words: list[Word]) -> str:
    """sha256 over the sorted lines 'split/word_N.png <sha256 of the image bytes>' (a manifest digest)."""
    lines = []
    for w in words:
        b = w.data if w.data is not None else w.path.read_bytes()
        lines.append(f"{w.split}/{w.name} {hashlib.sha256(b).hexdigest()}")
    return hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()


def fetch(root: Path) -> None:
    """Blob-less sparse clone of SOURCE at its pinned commit (word-crop directories only, about 74 MB)."""
    root.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    run = functools.partial(subprocess.run, check=True, env=env)
    if not (root / ".git").exists():
        run(["git", "-c", "gc.auto=0", "clone", "-q", "--filter=blob:none", "--no-checkout", "--sparse",
             SOURCE["repo"], str(root)])
    run(["git", "-C", str(root), "-c", "gc.auto=0", "sparse-checkout", "set", "--no-cone", SOURCE["sparse_path"]])
    run(["git", "-C", str(root), "-c", "gc.auto=0", "checkout", "-q", "--detach", SOURCE["commit"]])


def source_state(root: Path) -> dict:
    """The checked-out commit and whether the tracked files are unmodified."""
    try:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {"git": False}
    return {"git": True, "head": head, "matches_pin": head == SOURCE["commit"], "modified_files": bool(dirty)}


# ------------------------------------------------------------------------------------------- geometry
def quad_height(q: np.ndarray) -> float:
    """The word height in pixel rows: mean length of the quad's two side edges (p1-p4, p2-p3) plus 1, because the
    vertices are pixel coordinates (inclusive), as the crop is: an axis-aligned quad 0..33 gives a 34-row crop."""
    return float(0.5 * (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1]))) + 1.0


def quad_width(q: np.ndarray) -> float:
    """Mean length of the top and bottom edges plus 1 (pixel columns)."""
    return float(0.5 * (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3]))) + 1.0


@functools.lru_cache(maxsize=None)
def _ink_font(px: int = 400):
    return ImageFont.truetype(R.font_path("sans"), px)


@functools.lru_cache(maxsize=None)
def _ink_rows(text: str) -> int:
    f = _ink_font()
    w = int(f.getlength(text)) + 800
    img = Image.new("L", (max(w, 800), 1200), 0)
    ImageDraw.Draw(img).text((400, 800), text, font=f, fill=255, anchor="ls")
    rows = np.where(np.asarray(img).max(axis=1) > 127)[0]
    return int(rows[-1] - rows[0] + 1) if rows.size else 0


R_CLAMP = (0.6, 1.45)


@functools.lru_cache(maxsize=None)
def ink_ratio(text: str) -> float:
    """Ink extent of `text` / ink extent of 'H', in DejaVu Sans (the bench font), as render.cap_ratio measures 'H'.
    Clamped to R_CLAMP (a punctuation-only string has almost no ink height); a string without ink gives 1.0."""
    t = text.strip()
    k = _ink_rows(t) if t else 0
    if k == 0:
        return 1.0
    return float(min(max(k / _ink_rows("H"), R_CLAMP[0]), R_CLAMP[1]))


def series_of(text: str) -> str:
    """'mixed' if the transcription has a lower-case letter, else 'upper_digit' (capitals, digits, punctuation)."""
    return "mixed" if any(c.islower() for c in text) else "upper_digit"


def rectify(img: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Warp the quad to a horizontal round(width) x round(height) rectangle (cubic, border replicated); the
    vertices map to the corner pixel centres, so an axis-aligned quad gives back its crop unchanged."""
    w, h = max(2, int(round(quad_width(q)))), max(2, int(round(quad_height(q))))
    M = cv2.getPerspectiveTransform(q.astype(np.float32),
                                    np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]]))
    return cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def dark_on_light(gray: np.ndarray) -> np.ndarray:
    """The grey image with its text dark: inverted when Otsu's light class holds under half of the border ring."""
    b = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1] > 0
    ring = np.concatenate([b[0], b[-1], b[:, 0], b[:, -1]])
    return gray if ring.mean() >= 0.5 else (255 - gray)


def ink_height_otsu(gray_dark_text: np.ndarray, min_frac: float = 0.02) -> float:
    """Rows of a rectified word whose Otsu ink fraction is >= min_frac: first to last, inclusive."""
    b = cv2.threshold(gray_dark_text, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1] > 0
    rows = np.where(b.mean(axis=1) >= min_frac)[0]
    return float(rows[-1] - rows[0] + 1) if rows.size else float("nan")


def is_vertical(q: np.ndarray) -> bool:
    """A quad taller than wide: stacked vertical or 90-degree-rotated text, whose h_quad is the word's length."""
    return quad_height(q) > quad_width(q)


def margin_samples(words: list[Word]) -> list[tuple[float, float, float]]:
    """(h_quad, Otsu ink height, render.measured_cap_px ink height) of the rectified caps / digit words whose
    DejaVu ink extent is the cap height (ink_ratio 0.98-1.06, >= 3 characters of A-Z0-9), h_quad >= 12 px and a
    horizontal quad (not is_vertical)."""
    out = []
    for w in words:
        if not re.fullmatch(r"[A-Z0-9]{3,}", w.text) or not 0.98 <= ink_ratio(w.text) <= 1.06:
            continue
        img = read_image(w)
        q = word_quad(w, img)
        hq = quad_height(q)
        if hq < MARGIN_MIN_QUAD_PX or is_vertical(q):
            continue
        g = dark_on_light(cv2.cvtColor(rectify(img, q), cv2.COLOR_BGR2GRAY))
        out.append((hq, ink_height_otsu(g), float(R.measured_cap_px(g))))
    return out


def _band_of(h: float, bands) -> int:
    for i, (lo, hi) in enumerate(bands):
        if h >= lo and (hi is None or h < hi):
            return i
    return len(bands) - 1


def margin_calibration(samples, bands=MARGIN_BANDS, B: int = 1000, seed: int = SEED) -> dict:
    """Median h_quad / ink height per h_quad band, for both ink estimators, with a bootstrap CI of the median
    (words resampled). A band with < 20 samples borrows its neighbour's value (the nearest band with >= 20)."""
    a = np.asarray([s for s in samples if np.isfinite(s[1]) and s[1] > 0 and s[2] > 0], float).reshape(-1, 3)
    rng = np.random.default_rng(seed)
    out = []
    for i, (lo, hi) in enumerate(bands):
        sel = a[[_band_of(h, bands) == i for h in a[:, 0]]] if len(a) else a
        row = {"band": _label(lo, hi), "lo": lo, "hi": hi, "n": int(len(sel))}
        for key, col in (("otsu", 1), ("coverage", 2)):
            if len(sel) >= 20:
                m = sel[:, 0] / sel[:, col]
                bs = [float(np.median(rng.choice(m, len(m)))) for _ in range(B)]
                row[key] = {"median": round(float(np.median(m)), 4),
                            "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                            "iqr": [round(float(np.percentile(m, 25)), 4), round(float(np.percentile(m, 75)), 4)]}
            else:
                row[key] = None
        out.append(row)
    for key in ("otsu", "coverage"):
        have = [i for i, r in enumerate(out) if r[key] is not None]
        for i, r in enumerate(out):
            if r[key] is None:
                if not have:
                    r[key] = {"median": 1.0, "ci95": None, "iqr": None, "borrowed_from": None}
                    continue
                j = min(have, key=lambda j: abs(j - i))
                r[key] = dict(out[j][key], borrowed_from=out[j]["band"])
    return {"bands": out, "n": int(len(a)), "B": B, "seed": seed}


def margin_for(h_quad: float, calib: dict, key: str = "otsu") -> float:
    if key == "none":
        return 1.0
    b = calib["bands"][_band_of(h_quad, [(r["lo"], r["hi"]) for r in calib["bands"]])]
    return float(b[key]["median"])


def cap_estimate(h_quad: float, text: str, margin: float) -> float:
    return h_quad / (ink_ratio(text) * margin)


# ------------------------------------------------------------------------------------------- crops and decoding
def pad_crop(img: np.ndarray, h_cap: float) -> np.ndarray:
    """Pad by max(round(h_cap), 6) px on every side with the median of the crop's border pixels."""
    m = int(max(round(h_cap), 6))
    if img.ndim == 2:
        ring = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])
        val = int(np.median(ring))
    else:
        ring = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]], axis=0)
        val = [int(v) for v in np.median(ring, axis=0)]
    return cv2.copyMakeBorder(img, m, m, m, m, cv2.BORDER_CONSTANT, value=val)


def prepared(img: np.ndarray, q: np.ndarray, h_cap: float, prep: str) -> np.ndarray:
    """Crop for a decoder: 'rect' / 'rect_tight' (quad rectified), 'native' / 'native_tight' (as distributed); the
    plain names are padded by the bench's rule (pad_crop), the '_tight' ones are not."""
    base, _, tight = prep.partition("_")
    if base not in ("rect", "native") or tight not in ("", "tight"):
        raise ValueError(prep)
    c = rectify(img, q) if base == "rect" else img
    return c if tight else pad_crop(c, h_cap)


def format_whitelist(truth: str) -> str:
    """The real-word analogue of a class whitelist: every character of each class the transcription uses (A-Z, a-z,
    0-9), plus its other non-space characters (punctuation, accents) in order of first appearance."""
    t = truth.replace(" ", "")
    wl = ""
    if any("A" <= c <= "Z" for c in t):
        wl += "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if any("a" <= c <= "z" for c in t):
        wl += "abcdefghijklmnopqrstuvwxyz"
    if any("0" <= c <= "9" for c in t):
        wl += "0123456789"
    for c in t:
        if c not in wl:
            wl += c
    return wl


def alnum_fold(s: str) -> str:
    """The usual scene-text-recognition benchmark protocol: lower case, ASCII letters and digits only."""
    return re.sub(r"[^0-9a-z]", "", (s or "").lower())


def outcome_row(out: str, truth: str) -> dict:
    """bench/decode.py outcome (read + noread + misread = 1) plus two diagnostics: a case-folded match and a match
    under the STR benchmark protocol (alnum_fold), for comparison with published IC15 accuracies."""
    o = D.outcome(out, truth)
    o["read_casefold"] = int(D.norm_text(out).casefold() == D.norm_text(truth).casefold())
    o["read_alnum_casefold"] = int(alnum_fold(out) == alnum_fold(truth))
    return o


def _chunks(items, n):
    for i in range(0, len(items), n):
        yield items[i:i + n]


def run_tesseract(words: list[dict], crops: dict, configs=TESS_CONFIGS, workers: int | None = None) -> list[dict]:
    """words: [{split, idx, text, h_cap}]; crops[(split, idx, prep)] = grey crop. Returns one row per decode."""
    if not D.have_tesseract():
        raise RuntimeError("tesseract not found")
    jobs = []
    for cfg_name in configs:
        cfg = D.OCR_CONFIGS[cfg_name]
        for prep in TESS_PREPS:
            groups: dict[str, list[dict]] = {}
            for w in words:
                key = format_whitelist(w["text"]) if cfg.mode == "format" else ""
                groups.setdefault(key, []).append(w)
            for wl, ws in groups.items():
                for part in _chunks(ws, 120):
                    jobs.append((cfg_name, prep, wl, part))

    def do(job):
        cfg_name, prep, wl, part = job
        cfg = D.OCR_CONFIGS[cfg_name]
        imgs = [D.prep_for_ocr(crops[(w["split"], w["idx"], prep)], w["h_cap"], cfg.pipeline) for w in part]
        reads = D.ocr_batch(imgs, D.tesseract_args(cfg.mode, wl or None))
        return [dict(split=w["split"], idx=w["idx"], decoder="tesseract", config=cfg_name, prep=prep, out=o,
                     conf=round(c, 2), **outcome_row(o, w["text"])) for w, (o, c) in zip(part, reads)]

    rows = []
    with ThreadPoolExecutor(max_workers=workers or os.cpu_count() or 1) as ex:
        for r in ex.map(do, jobs):
            rows.extend(r)
    return rows


def run_ppocr(words: list[dict], crops: dict, models=PP_MODELS) -> list[dict]:
    """PP-OCR recognition (bench/ppocr.py Recognizer) on the colour crops; reads NFKC-normalised (ppocr.canon)."""
    from . import ppocr as P
    for model in models:
        st = P.model_status(model)
        if not st.get("available"):
            raise RuntimeError(f"PP-OCR model {model} unavailable: {st.get('reason')} (run with --no-ppocr to "
                               "skip PP-OCR)")

    def do(model):
        rec = P.Recognizer(model)
        rows = []
        for prep in PP_PREPS:
            for w in words:
                txt, conf = rec(crops[(w["split"], w["idx"], prep)])
                out = P.canon(txt)
                rows.append(dict(split=w["split"], idx=w["idx"], decoder="ppocr", config=model, prep=prep, out=out,
                                 conf=round(conf, 4), **outcome_row(out, w["text"])))
        return rows

    rows = []
    with ThreadPoolExecutor(max_workers=len(models)) as ex:
        for r in ex.map(do, models):
            rows.extend(r)
    return rows


# ------------------------------------------------------------------------------------------- synthetic reference
def synth_grid(ocr_main: dict, config: str, style: str = SYN_STYLE, classes=SYN_CLASSES) -> dict:
    """Per height: n and the read / misread / noread counts, the classes pooled."""
    pts = [p for p in ocr_main["points"] if p["style"] == style and p["cls"] in classes and p["config"] == config]
    if not pts:
        raise ValueError(f"no ocr_main points for {style} {classes} {config}")
    hs = sorted({float(p["h_px"]) for p in pts})
    agg = {h: {"n": 0, "read": 0, "misread": 0, "noread": 0} for h in hs}
    for p in pts:
        a = agg[float(p["h_px"])]
        for k in a:
            a[k] += int(p[k])
    return {"h": np.array(hs), "n": np.array([agg[h]["n"] for h in hs]),
            "k": {m: np.array([agg[h][m] for h in hs]) for m in ("read", "misread", "noread")},
            "config": config, "style": style, "classes": list(classes)}


def interp_weights(h: float, grid_h: np.ndarray) -> np.ndarray:
    """Weights over the grid that linearly interpolate at h (clamped to the grid's ends)."""
    w = np.zeros(len(grid_h))
    hc = min(max(h, grid_h[0]), grid_h[-1])
    j = int(np.searchsorted(grid_h, hc, side="right") - 1)
    j = min(max(j, 0), len(grid_h) - 2)
    t = (hc - grid_h[j]) / (grid_h[j + 1] - grid_h[j])
    w[j], w[j + 1] = 1 - t, t
    return w


def ratio_ci(k_r: int, n_r: int, k_s, n_s, w=None, B: int = B_RATIO, seed: int = SEED) -> dict:
    """Real rate, synthetic rate (w . k_s / n_s, or k_s / n_s for scalars), their ratio real / synthetic and
    difference, with percentile bootstrap CIs (each count resampled Binomial(n, k / n)). A ratio whose synthetic
    rate is 0 is None (undefined); the difference is always given."""
    k_s, n_s = np.atleast_1d(np.asarray(k_s, float)), np.atleast_1d(np.asarray(n_s, float))
    w = np.ones(1) if w is None else np.asarray(w, float)
    p_r, p_s = k_r / n_r, float(w @ (k_s / n_s))
    rng = np.random.default_rng(seed)
    rr = rng.binomial(n_r, p_r, B) / n_r
    ss = (rng.binomial(n_s.astype(int), k_s / n_s, size=(B, len(n_s))) / n_s) @ w
    diff = rr - ss
    out = {"real": round(p_r, 6), "synthetic": round(p_s, 6), "diff_real_minus_synthetic": round(p_r - p_s, 6),
           "diff_ci95": [round(float(np.percentile(diff, 2.5)), 6), round(float(np.percentile(diff, 97.5)), 6)]}
    if p_s > 0:
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = np.where(ss > 0, rr / np.where(ss > 0, ss, 1), np.inf)
        lo, hi = np.percentile(ratio, [2.5, 97.5])
        out["ratio_real_over_synthetic"] = round(p_r / p_s, 4)
        out["ratio_ci95"] = [round(float(lo), 4), None if not np.isfinite(hi) else round(float(hi), 4)]
    else:
        out["ratio_real_over_synthetic"] = None
        out["ratio_ci95"] = None
    return out


# ------------------------------------------------------------------------------------------- analysis
def _label(lo, hi) -> str:
    return f">={lo:g}" if hi is None else (f"<{hi:g}" if lo == 0 else f"{lo:g}-{hi:g}")


def _in(h, lo, hi) -> bool:
    return h >= lo and (hi is None or h < hi)


def _rate(k: int, n: int) -> dict:
    lo, hi = S.wilson(k, n)
    return {"k": int(k), "rate": round(k / n, 6) if n else None, "ci95": [round(lo, 6), round(hi, 6)]}


def bin_cell(hs: np.ndarray, o: dict, lo, hi, grid: dict | None, seed: int) -> dict:
    """One bin: n, the three rates (+ case-folded read) with Wilson CIs, and the synthetic comparison."""
    sel = np.array([_in(h, lo, hi) for h in hs], bool)
    n = int(sel.sum())
    cell = {"bin": _label(lo, hi), "lo": lo, "hi": hi, "n": n, "n_shortfall": max(0, N_TARGET - n)}
    if n == 0:
        return cell
    cell["h_cap_mean"] = round(float(hs[sel].mean()), 3)
    for m, name in (("read", "exact"), ("misread", "any_wrong"), ("noread", "empty"),
                    ("read_casefold", "exact_casefold"), ("read_alnum_casefold", "exact_alnum_casefold")):
        if m in o:
            cell[name] = _rate(int(o[m][sel].sum()), n)
    if grid is not None:
        W = np.array([interp_weights(h, grid["h"]) for h in hs[sel]])
        w = W.mean(axis=0)
        cell["synthetic"] = {"grid_points_used": [float(grid["h"][i]) for i in np.nonzero(w)[0]],
                             "share_above_grid": round(float(np.mean(hs[sel] > grid["h"][-1])), 4),
                             "share_below_grid": round(float(np.mean(hs[sel] < grid["h"][0])), 4)}
        for j, (m, name) in enumerate((("read", "exact"), ("misread", "any_wrong"), ("noread", "empty"))):
            cell["synthetic"][name] = ratio_ci(int(o[m][sel].sum()), n, grid["k"][m], grid["n"], w,
                                               seed=seed + 7 * j)
    return cell


def curve(hs: np.ndarray, o: dict, grid: dict | None, seed: int) -> dict:
    return {"main": [bin_cell(hs, o, lo, hi, grid, seed + i) for i, (lo, hi) in enumerate(MAIN_BINS)],
            "split_at_adapt_switch": [bin_cell(hs, o, lo, hi, grid, seed + 50 + i)
                                      for i, (lo, hi) in enumerate(SPLIT_BINS)]}


def fine_counts(hs: np.ndarray, k: np.ndarray, edges=FIT_EDGES) -> tuple[list, list, list]:
    x, kk, nn = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (hs >= lo) & (hs < hi)
        if sel.sum() >= 5:
            x.append(float(hs[sel].mean()))
            kk.append(int(k[sel].sum()))
            nn.append(int(sel.sum()))
    return x, kk, nn


def fit_curve(hs, k, B: int = B_FIT, seed: int = SEED) -> dict | None:
    x, kk, nn = fine_counts(hs, k)
    if len(x) < 5:
        return None
    out = {"x_range": [round(min(x), 3), round(max(x), 3)], "n": int(sum(nn)), "bins": len(x),
           "edges": list(FIT_EDGES)}
    for plateau, name in ((False, "logistic2"), (True, "logistic3")):
        f = S.bootstrap_logistic(x, kk, nn, plateau=plateau, B=B, seed=seed)
        out[name] = _round_fit(f)
    return out


def _round_fit(f: dict) -> dict:
    def r(v):
        if isinstance(v, float):
            return round(v, 4)
        if isinstance(v, list):
            return [r(e) for e in v]
        if isinstance(v, dict):
            return {kk: r(e) for kk, e in v.items()}
        return v
    return r(f)


def synthetic_fit(ocr_main: dict, config: str) -> dict | None:
    for f in ocr_main["fits"]:
        if f["style"] == SYN_STYLE and f["classes"] == "lot+pn" and f["config"] == config:
            return {m: {k: f[m][k] for k in ("x50", "w", "pmax", "x0.9", "x0.99", "gof_p")}
                    for m in ("logistic2", "logistic3")}
    return None


def ppocr_synthetic(ppocr_json: dict, model: str) -> list[dict]:
    """Pooled read / any-wrong / empty of the clean label cells' expected strings (both fonts) per pipe and size
    class, from bench/results/ppocr/ppocr.json, with the cells' height range."""
    acc: dict[tuple, dict] = {}
    for pair in ppocr_json["labels"]["pairs"]:
        for c in pair["cells"]:
            if c["model"] != model or c["deg"] != "clean":
                continue
            key = (c["pipe"], c["size_class"])
            a = acc.setdefault(key, {"n": 0, "wrong": 0, "noread": 0, "h": []})
            n = int(c["wrong_expected"]["n"])
            a["n"] += n
            a["wrong"] += int(c["wrong_expected"]["k"])
            a["noread"] += int(c["noread_expected"]["k"])
            a["h"].append(float(c["h_px"]))
    out = []
    for (pipe, size_class), a in sorted(acc.items()):
        read = a["n"] - a["wrong"] - a["noread"]
        out.append({"pipe": pipe, "size_class": size_class, "n": a["n"], "read": read, "any_wrong": a["wrong"],
                    "empty": a["noread"], "h_range": [min(a["h"]), max(a["h"])]})
    return out


def analyse(words: list[dict], rows: list[dict], ocr_main: dict, ppocr_json: dict | None, calib: dict,
            fits: bool = True) -> dict:
    """words: [{split, idx, series, h_quad, r, h_cap, h_cap_tight, h_cap_cov, vertical}]; rows: decode rows. Words
    flagged vertical (is_vertical) are left out of every section but 'vertical_quads'."""
    W = {(w["split"], w["idx"]): w for w in words}
    vertical = {k for k, w in W.items() if int(w.get("vertical") or 0)}
    by: dict[tuple, list[dict]] = {}
    for r in rows:
        by.setdefault((r["decoder"], r["config"], r["prep"]), []).append(r)
    res = {"headline": [], "overall": [], "tesseract": {}, "ppocr": {}, "fits": [], "sensitivity": {},
           "ppocr_vs_synthetic": [], "vertical_quads": [], "sensitivity_fits": []}
    grids = {c: synth_grid(ocr_main, c) for c in TESS_CONFIGS}
    seed = SEED
    for (dec, cfg, prep), rr_all in sorted(by.items()):
        splits = ["pooled", "test", "train"] if dec == "tesseract" else ["test"]
        rv = [r for r in rr_all if (r["split"], r["idx"]) in vertical]
        rr = [r for r in rr_all if (r["split"], r["idx"]) not in vertical]
        if rv:
            vsplit = "pooled" if dec == "tesseract" else "test"
            hv = np.array([W[(r["split"], r["idx"])]["h_cap"] for r in rv])
            ov = {m: np.array([r[m] for r in rv]) for m in ("read", "misread", "noread", "read_casefold",
                                                            "read_alnum_casefold") if m in rv[0]}
            # by quad aspect h_quad / w_quad: the 1.0-1.2 band also holds some narrow horizontal words
            asp = np.array([float(W[(r["split"], r["idx"])].get("h_quad") or "nan")
                            / float(W[(r["split"], r["idx"])].get("w_quad") or "nan") for r in rv])
            res["vertical_quads"].append({"decoder": dec, "config": cfg, "prep": prep, "split": vsplit,
                                          "series": "all", "all_heights": bin_cell(hv, ov, 0, None, None, seed),
                                          "by_aspect_h_over_w": [
                                              bin_cell(asp, ov, lo, hi, None, seed)
                                              for lo, hi in VERTICAL_ASPECT_BINS]})
        for split in splits:
            sel_rows = [r for r in rr if split == "pooled" or r["split"] == split]
            for series in SERIES:
                rs = [r for r in sel_rows if series == "all" or W[(r["split"], r["idx"])]["series"] == series]
                if not rs:
                    continue
                hs = np.array([W[(r["split"], r["idx"])]["h_cap"] for r in rs])
                o = {m: np.array([r[m] for r in rs]) for m in ("read", "misread", "noread", "read_casefold",
                                                               "read_alnum_casefold") if m in rs[0]}
                grid = grids.get(cfg) if dec == "tesseract" else None
                seed += 101
                c = curve(hs, o, grid, seed)
                c["n_total"] = len(rs)
                res[dec].setdefault(prep, {}).setdefault(split, {}).setdefault(series, {})[cfg] = c
                headline_split = "pooled" if dec == "tesseract" else "test"
                headline = prep == HEADLINE_PREP[dec] and split == headline_split
                if fits and headline and series in ("all", "upper_digit"):
                    f = {"decoder": dec, "config": cfg, "prep": prep, "split": split, "series": series,
                         "exact": fit_curve(hs, o["read"], seed=seed)}
                    if dec == "tesseract":
                        f["synthetic_ocr_main_lot+pn"] = synthetic_fit(ocr_main, cfg)
                    res["fits"].append(f)
                if headline:
                    res["headline"].append({"decoder": dec, "config": cfg, "prep": prep, "split": split,
                                            "series": series,
                                            "procedure_band": bin_cell(hs, o, *PROCEDURE_BAND, grid, seed + 5)})
                if split == "test" and series == "all":
                    # also with the vertical words, as published IC15 accuracies count every test word
                    ra = [r for r in rr_all if r["split"] == "test"]
                    oa = {m: np.array([r[m] for r in ra]) for m in o}
                    ha = np.array([W[(r["split"], r["idx"])]["h_cap"] for r in ra])
                    res["overall"].append({"decoder": dec, "config": cfg, "prep": prep, "split": split,
                                           "series": series, "all_heights": bin_cell(hs, o, 0, None, None, seed),
                                           "all_heights_incl_vertical": bin_cell(ha, oa, 0, None, None, seed)})
                if headline and series in ("all", "upper_digit"):
                    for hkey in ("h_cap_tight", "h_cap_cov"):
                        h2 = np.array([W[(r["split"], r["idx"])][hkey] for r in rs])
                        res["sensitivity"].setdefault(hkey, {}).setdefault(dec, {}).setdefault(series, {})[cfg] = \
                            curve(h2, o, grid, seed + 3)["main"]
                        if fits and dec == "ppocr":
                            # how far the PP-OCR rise (its 50 % point) moves with the height definition
                            res["sensitivity_fits"].append({"height": hkey, "decoder": dec, "config": cfg,
                                                            "prep": prep, "split": split, "series": series,
                                                            "exact": fit_curve(h2, o["read"], seed=seed)})
                if dec == "ppocr" and ppocr_json is not None and split == "test":
                    for syn in ppocr_synthetic(ppocr_json, cfg):
                        if PP_SYN_PREP.get(syn["pipe"]) != prep:
                            continue
                        lo, hi = syn["h_range"]
                        sel = (hs >= lo) & (hs <= hi)
                        n = int(sel.sum())
                        entry = {"model": cfg, "series": series, "real_prep": prep, "synthetic": syn,
                                 "real_band_px": [lo, hi], "real_n": n}
                        if n:
                            for j, (m, name, sk) in enumerate((("read", "exact", "read"),
                                                               ("misread", "any_wrong", "any_wrong"),
                                                               ("noread", "empty", "empty"))):
                                entry[name] = ratio_ci(int(o[m][sel].sum()), n, syn[sk], syn["n"], seed=seed + j)
                                entry[name]["real_ci95"] = _rate(int(o[m][sel].sum()), n)["ci95"]
                        res["ppocr_vs_synthetic"].append(entry)
    return res


# ------------------------------------------------------------------------------------------- run
RAW_FIELDS = ["split", "idx", "decoder", "config", "prep", "out", "conf", "read", "noread", "misread",
              "misread_fmt", "read_casefold", "read_alnum_casefold"]
WORD_FIELDS = ["split", "idx", "series", "h_quad", "w_quad", "vertical", "r", "margin", "h_cap", "h_cap_tight",
               "h_cap_cov", "crop_h", "crop_w"]


def write_csv_gz(path: Path, rows: list[dict], fields: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in fields})


def read_csv_gz(path: Path, ints=(), floats=()) -> list[dict]:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ints:
            r[k] = int(r[k])
        for k in floats:
            r[k] = float(r[k])
    return rows


def word_table(words: list[Word], calib: dict) -> tuple[list[dict], dict]:
    """Per-word heights (no transcription) and the decoder crops {(split, idx, prep): image}."""
    table, crops = [], {}
    for w in words:
        img = read_image(w)
        q = word_quad(w, img)
        hq = quad_height(q)
        r = ink_ratio(w.text)
        m = margin_for(hq, calib, "otsu")
        h_cap = cap_estimate(hq, w.text, m)
        table.append({"split": w.split, "idx": w.idx, "series": series_of(w.text), "h_quad": round(hq, 3),
                      "w_quad": round(quad_width(q), 3), "vertical": int(is_vertical(q)), "r": round(r, 4),
                      "margin": m, "h_cap": round(h_cap, 3),
                      "h_cap_tight": round(cap_estimate(hq, w.text, 1.0), 3),
                      "h_cap_cov": round(cap_estimate(hq, w.text, margin_for(hq, calib, "coverage")), 3),
                      "crop_h": int(img.shape[0]), "crop_w": int(img.shape[1]), "text": w.text})
        for prep in (TESS_PREPS + PP_PREPS if w.split == "test" else TESS_PREPS):
            if (w.split, w.idx, prep) not in crops:
                crops[(w.split, w.idx, prep)] = prepared(img, q, h_cap, prep)
    return table, crops


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", type=Path, default=None, help="checked-out copy (default: the cache)")
    ap.add_argument("--fetch", action="store_true", help="sparse-clone the pinned copy into the cache, then exit")
    ap.add_argument("--quick", action="store_true", help="40 words per split, output to a temp dir")
    ap.add_argument("--analyse-only", action="store_true", help="re-analyse the cached decodes")
    ap.add_argument("--no-ppocr", action="store_true")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--workers", type=int, default=None)
    a = ap.parse_args(argv)
    root = a.root or default_root()
    if a.fetch:
        fetch(root)
        print(json.dumps(source_state(root)))
        return 0
    out_dir = a.out or (Path(tempfile.mkdtemp(prefix="realtext-")) if a.quick else RESULTS)
    tag = "quick" if a.quick else "full"
    raw_path, words_path = cache_dir() / f"raw_{tag}.csv.gz", cache_dir() / f"words_{tag}.csv.gz"
    calib_path = cache_dir() / f"calib_{tag}.json"
    t0 = time.time()
    state = source_state(root)
    words_all, removed, n_files = [], {}, {}
    for split in ("test", "train"):
        ws = load_split(root, split)
        n_files[split] = len(list((root / SOURCE["splits"][split]["dir"]).glob("word_*.png")))
        kept, rem = split_dont_care(ws)
        removed[split] = {"gt_lines": len(ws), "removed_dont_care": rem, "kept": len(kept)}
        if a.quick:
            kept = kept[:40]
        words_all += kept
    digest = dataset_digest(words_all)
    if a.analyse_only:
        table = read_csv_gz(words_path, ints=("idx", "vertical"),
                            floats=("h_quad", "h_cap", "h_cap_tight", "h_cap_cov"))
        rows = read_csv_gz(raw_path, ints=("idx", "read", "noread", "misread", "read_casefold",
                                           "read_alnum_casefold"))
        calib = json.loads(calib_path.read_text())
    else:
        if not a.no_ppocr:
            from . import ppocr as P
            for model in PP_MODELS:          # fail before the Tesseract decodes, not after
                st = P.model_status(model)
                if not st.get("available"):
                    raise RuntimeError(f"PP-OCR model {model} unavailable: {st.get('reason')} (run with "
                                       "--no-ppocr to skip PP-OCR)")
        calib = margin_calibration(margin_samples(words_all))
        table, crops = word_table(words_all, calib)
        tw = [{"split": w["split"], "idx": w["idx"], "text": w["text"], "h_cap": w["h_cap"]} for w in table]
        grey = {k: cv2.cvtColor(v, cv2.COLOR_BGR2GRAY) for k, v in crops.items() if k[2] in TESS_PREPS}
        t1 = time.time()
        rows = run_tesseract(tw, grey, workers=a.workers)
        t_tess = time.time() - t1
        t1 = time.time()
        if not a.no_ppocr:
            test_words = [w for w in tw if w["split"] == "test"]
            rows += run_ppocr(test_words, crops)
        t_pp = time.time() - t1
        write_csv_gz(raw_path, rows, RAW_FIELDS)
        write_csv_gz(words_path, table, WORD_FIELDS)
        calib["timing_s"] = {"tesseract": round(t_tess, 1), "ppocr": round(t_pp, 1)}
        calib_path.write_text(json.dumps(calib))
    ocr_main = json.loads(OCR_MAIN.read_text())
    ppj = json.loads(PPOCR_JSON.read_text()) if PPOCR_JSON.exists() else None
    res = analyse(table, rows, ocr_main, ppj, calib, fits=True)
    from . import ppocr as P
    used = [w for w in table if not int(w.get("vertical") or 0)]
    for split in removed:
        removed[split]["excluded_vertical_quad"] = sum(1 for w in table if w["split"] == split
                                                       and int(w.get("vertical") or 0))
        removed[split]["analysed"] = sum(1 for w in used if w["split"] == split)
    hq = np.array([w["h_quad"] for w in used])
    hc = np.array([w["h_cap"] for w in used])
    meta = {
        "generated": datetime.date.today().isoformat(),
        "item": "real-image-ocr-gap (cycle 4; backlog B-52, B-64)",
        "status": "derived evidence on public scene-text crops; never MEASURED for a design camera",
        "quick": bool(a.quick),
        "mode": "analyse-only of the cached decodes" if a.analyse_only else "decode and analyse",
        "dataset": {**{k: SOURCE[k] for k in ("dataset", "capture", "repo", "commit", "files_added_in")},
                    "paths": SOURCE["splits"], "checkout": state, "image_files": n_files, "gt": removed,
                    "words_decoded": len(table), "words_used": len(used),
                    "vertical_quad_rule": "h_quad > w_quad (stacked vertical or 90-degree-rotated text: h_quad is "
                                          "the word's length); decoded, excluded from every bin, fit, ratio and the "
                                          "margin calibration, reported in vertical_quads",
                    "manifest_sha256": digest,
                    "manifest_rule": "sha256 of the sorted lines 'split/word_N.png <sha256 of the file>'",
                    "cross_check": CROSS_CHECK, "licence": LICENCE, "hugging_face_mirrors": HF_BLOCKED,
                    "cache": "outside the repository (ARGLASSES_CACHE/realtext or ~/.cache/arglasses/realtext)"},
        "height": {"unit": "estimated cap height (ink height of a flat 'H') in native frame px, the bench's unit "
                           "(bench/render.py)",
                   "rule": "h_cap = h_quad / (r(text) * m(h_quad)); h_quad = mean side-edge length of the word "
                           "quad (coords.txt); r = DejaVu Sans ink extent of the transcription / of 'H'; m = margin "
                           "calibration (otsu estimator, median per h_quad band)",
                   "r_clamp": list(R_CLAMP),
                   "r_clamped_words": int(sum(1 for w in used if float(w["r"]) in R_CLAMP)),
                   "margin_calibration": {k: v for k, v in calib.items() if k != "timing_s"},
                   "margin_sample_rule": "caps/digit words ([A-Z0-9]{3,}, DejaVu ink ratio 0.98-1.06), "
                                         "h_quad >= 12 px, horizontal quad (h_quad <= w_quad), rectified, text "
                                         "made dark (Otsu, border ring); otsu = "
                                         "first-to-last row with >= 2 % Otsu ink pixels; coverage = "
                                         "render.measured_cap_px",
                   "h_quad_percentiles_5_25_50_75_95": [round(float(v), 2) for v in
                                                        np.percentile(hq, [5, 25, 50, 75, 95])],
                   "h_cap_percentiles_5_25_50_75_95": [round(float(v), 2) for v in
                                                       np.percentile(hc, [5, 25, 50, 75, 95])],
                   "bins": {"main": [_label(lo, hi) for lo, hi in MAIN_BINS],
                            "split_at_adapt_switch": [_label(lo, hi) for lo, hi in SPLIT_BINS],
                            "half_open": True, "n_target": N_TARGET}},
        "series": {"all": "every word kept", "upper_digit": "no lower-case letter (capitals, digits, punctuation): "
                                                            "the closest real class to the bench's lot and part "
                                                            "numbers", "mixed": "at least one lower-case letter"},
        "crops": {"rect": "quad rectified to horizontal (cubic), padded by the bench rule",
                  "native": "the distributed axis-aligned crop, padded by the bench rule",
                  "rect_tight": "quad rectified, no padding (the annotators' quad, about 1.05-1.2 x the ink "
                                "height, stands in for a detector box)",
                  "native_tight": "the distributed crop, no padding (the STR benchmark input)",
                  "padding": "max(round(h_cap), 6) px of the crop border's median value on every side (the bench "
                             "pads its renders with paper white by the same rule)",
                  "tesseract": list(TESS_PREPS), "ppocr": list(PP_PREPS), "headline": HEADLINE_PREP,
                  "tesseract_input": "8-bit grey (cv2 BGR2GRAY)", "ppocr_input": "BGR colour"},
        "decoders": {"tesseract": {"versions": D.tesseract_info(), "configs": list(TESS_CONFIGS),
                                   "args_stock": D.tesseract_args("stock", None),
                                   "args_format": "tesseract_args('format', format_whitelist(truth))",
                                   "format_whitelist": "A-Z / a-z / 0-9 for each class the transcription uses, "
                                                       "plus its other characters, plus space; taken from the "
                                                       "ground truth, an oracle no deployed reader has, so "
                                                       "adapt-format real rates are optimistic",
                                   "adapt": f"upscale (bicubic) to a {D.UPSCALE_CAP_PX:g} px cap when h_cap < "
                                            f"{D.ADAPT_BELOW_PX:g} px (decode.prep_for_ocr with the estimated "
                                            "h_cap)",
                                   "splits": "test + train ('pooled'), and each alone"},
                     "ppocr": {"models": {m: P.model_status(m).get("files", {}).get("rec", {}).get("sha256")
                                          for m in PP_MODELS},
                               "provenance": {m: P.MODELS[m].get("provenance") for m in PP_MODELS},
                               "runtime": "onnxruntime FP32 (bench/ppocr.py), not the LoFi's ncnn runtime",
                               "pipeline": "recognition only (ppocr.Recognizer, batch 1); no text detection, no "
                                           "orientation classifier",
                               "split": "test only (training-split contamination risk)",
                               "normalisation": "ppocr.canon (NFKC)",
                               "synthetic_pairing": {k: f"real '{v}' crops" for k, v in PP_SYN_PREP.items()}}},
        "outcomes": {"exact": "decode.outcome read: whitespace removed, case-sensitive",
                     "any_wrong": "decode.outcome misread: non-empty and not exact (the simulator's misread)",
                     "empty": "decode.outcome noread", "exact_casefold": "diagnostic: case ignored",
                     "exact_alnum_casefold": "diagnostic: the STR benchmark protocol (lower case, ASCII letters "
                                             "and digits only), for comparison with published IC15 accuracies",
                     "ci": "Wilson 95 % (stats.wilson)"},
        "synthetic_reference": {"file": "bench/results/ocr_main.json", "style": SYN_STYLE,
                                "classes": "+".join(SYN_CLASSES), "match": "per word, linear interpolation of the "
                                "grid rate at its h_cap (clamped to 4-30 px); bin reference = mean over its "
                                "words", "ratio": "real / synthetic, parametric bootstrap B=%d (both arms "
                                "Binomial(n, k/n)), percentile 2.5 / 97.5" % B_RATIO,
                                "ratio_direction": "the item's 'synthetic-to-real ratio' is reported as real / "
                                                   "synthetic; synthetic / real is its reciprocal, with the CI "
                                                   "bounds inverted",
                                "ppocr_file": "bench/results/ppocr/ppocr.json (clean label cells, expected "
                                              "strings, both fonts)"},
        "fits": {"model": "stats.bootstrap_logistic, logistic2 and logistic3 on fine bins (>= 5 words each)",
                 "B": B_FIT},
        "runtime_s": round(time.time() - t0, 1),
        "decode_timing_s": calib.get("timing_s"),
        "seed": SEED,
    }
    out = {"meta": meta, **res}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "realtext.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {out_dir / 'realtext.json'} ({len(table)} words, {len(rows)} decodes, {meta['runtime_s']} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
