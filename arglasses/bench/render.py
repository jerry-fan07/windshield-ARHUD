"""Deterministic synthetic targets for the perception bench.

Every target is drawn once at high resolution, then sampled into the output image the way a camera would:

  1. a high-resolution master (text drawn by FreeType at a cap height of >= 128 px, or a code's module matrix drawn
     nearest-neighbour at >= 4 hi-res px per output px), placed at a random sub-pixel phase (and, for codes, a
     random in-plane rotation if asked);
  2. area-resampled (cv2.INTER_AREA) to a 4x supersampled grid of the output;
  3. optical degradations applied on that 4x grid (Gaussian defocus, linear motion blur), so a blur of 0.5 px is
     not quantised by the output grid;
  4. area-averaged 4:1 to the output grid (a 100 % fill-factor pixel);
  5. mapped to ink/paper grey levels (contrast), additive Gaussian sensor noise, 8-bit quantisation, and optional
     JPEG compression.

The controlled variable is the CAP HEIGHT in output pixels for text (the height of a flat capital such as "H"), the
digit height for seven-segment displays, and the MODULE SIZE in output pixels (pixels per module, ppm) for codes. The
renderers return the size actually achieved (it differs from the request by < 0.5 % because canvases are integer).

Everything is a pure function of its arguments and the numpy Generator passed in: same seed, same image.
"""
from __future__ import annotations

import functools
import math
import shutil
import string
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SS = 4                 # supersampling factor of the optical-degradation stage
INK_DN = 30            # ink grey level (8-bit) at full contrast: printed black is not 0
PAPER_DN = 225         # paper grey level at full contrast: a white label is not 255 under normal exposure
FULL_CONTRAST_DN = PAPER_DN - INK_DN
BASE_NOISE_DN = 2.0    # sensor noise present in every image unless a sweep changes it (sigma, 8-bit DN)

# --------------------------------------------------------------------------------------------------- fonts
_FONT_CANDIDATES = {
    "sans": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVu Sans"],
    "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "DejaVu Sans Mono"],
}
FONT_LABELS = {"sans": "DejaVu Sans", "mono": "DejaVu Sans Mono", "lcd7": "seven-segment (drawn)"}


@functools.lru_cache(maxsize=None)
def font_path(name: str) -> str:
    """Absolute path of the bench font `name` ("sans" or "mono"); falls back to fc-match."""
    path, family = _FONT_CANDIDATES[name]
    if Path(path).exists():
        return path
    if shutil.which("fc-match"):
        out = subprocess.run(["fc-match", "-f", "%{file}", family], capture_output=True, text=True).stdout.strip()
        if out and Path(out).exists():
            return out
    raise FileNotFoundError(f"font {family!r} not found (install fonts-dejavu-core)")


@functools.lru_cache(maxsize=None)
def cap_ratio(name: str) -> float:
    """Cap height of the font as a fraction of the em size, measured from the ink of 'H' at 1000 px/em."""
    f = ImageFont.truetype(font_path(name), 1000)
    img = Image.new("L", (1400, 1400), 0)
    ImageDraw.Draw(img).text((100, 1200), "H", font=f, fill=255, anchor="ls")
    rows = np.where(np.asarray(img).max(axis=1) > 127)[0]
    return (rows[-1] - rows[0] + 1) / 1000.0


# --------------------------------------------------------------------------------------------------- strings
CONFUSABLE = "0O1Il5S8B"
OTHER = "ACDEFGHJKMNPRTUVWXYZ234679"
ALNUM = string.ascii_uppercase + string.digits

CLASS_INFO = {
    # name: (description, whitelist for the format-aware OCR mode)
    "lot": ("reagent lot number 'LOT ' + 6 chars uniform over A-Z0-9", ALNUM),
    "pn": ("aircraft part number 'P/N dd-ddddd-dd'", "P/N0123456789-"),
    "conf": ("6-10 random chars, 60 % drawn from the confusable set 0 O 1 I l 5 S 8 B", CONFUSABLE + OTHER),
    "digits": ("instrument reading dd.d or ddd.d (torque 45.0, volume 200.0)", "0123456789."),
}


def make_string(cls: str, rng: np.random.Generator) -> str:
    """A random target string of class `cls` (see CLASS_INFO)."""
    if cls == "lot":
        return "LOT " + "".join(rng.choice(list(ALNUM), 6))
    if cls == "pn":
        d = lambda k: "".join(rng.choice(list(string.digits), k))  # noqa: E731
        return f"P/N {d(2)}-{d(5)}-{d(2)}"
    if cls == "conf":
        n = int(rng.integers(6, 11))
        out = []
        for _ in range(n):
            pool = CONFUSABLE if rng.random() < 0.6 else OTHER
            out.append(pool[int(rng.integers(len(pool)))])
        return "".join(out)
    if cls == "digits":
        if rng.random() < 0.5:
            return f"{rng.uniform(10.0, 99.9):.1f}"      # torque, N m
        return f"{rng.uniform(100.0, 999.9):.1f}"         # volume, uL
    raise ValueError(cls)


def format_regex(cls: str, truth: str) -> str:
    """The pattern a format-aware checker would accept for this class (applied to the whitespace-free read)."""
    if cls == "lot":
        return r"^LOT[A-Z0-9]{6}$"
    if cls == "pn":
        return r"^P/N[0-9]{2}-[0-9]{5}-[0-9]{2}$"
    if cls == "conf":
        return "^[" + CONFUSABLE + OTHER + "]{" + str(len(truth)) + "}$"
    if cls == "digits":
        return r"^[0-9]{2,3}\.[0-9]$"
    raise ValueError(cls)


# --------------------------------------------------------------------------------------------------- degradations
@dataclass(frozen=True)
class Degrade:
    """Image degradations, all in OUTPUT pixels / 8-bit DN."""
    defocus_sigma_px: float = 0.0        # Gaussian blur sigma (a uniform defocus disk of diameter ~4 sigma has the same RMS)
    motion_px: float = 0.0               # linear motion blur: length of the smear in output px
    motion_angle_deg: float = 0.0        # 0 = horizontal (head yaw), 90 = vertical (head pitch)
    noise_dn: float = BASE_NOISE_DN      # additive Gaussian sensor noise sigma
    contrast_dn: float = FULL_CONTRAST_DN  # paper minus ink grey level, centred on (INK_DN + PAPER_DN) / 2
    jpeg_quality: int | None = None      # None = lossless

    def with_(self, **kw) -> "Degrade":
        return replace(self, **kw)


CLEAN = Degrade()


def _motion_kernel(length: float, angle_deg: float) -> np.ndarray | None:
    """Normalised line kernel of `length` px (fractional ends weighted), at `angle_deg`."""
    if length <= 1e-6:
        return None
    half = length / 2
    r = int(math.ceil(half)) + 1
    k = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
    # sample the segment densely and splat bilinearly
    m = max(16, int(length * 8))
    t = (np.arange(m) + 0.5) / m * length - half
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    xs, ys = r + t * c, r - t * s
    for x, y in zip(xs, ys):
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        k[y0, x0] += (1 - fx) * (1 - fy)
        k[y0, x0 + 1] += fx * (1 - fy)
        k[y0 + 1, x0] += (1 - fx) * fy
        k[y0 + 1, x0 + 1] += fx * fy
    return k / k.sum()


def _finish(ss: np.ndarray, deg: Degrade, rng: np.random.Generator) -> np.ndarray:
    """ss: float image on the 4x supersampled grid, 1 = paper, 0 = ink. Returns the 8-bit output image."""
    if deg.defocus_sigma_px > 0:
        ss = cv2.GaussianBlur(ss, (0, 0), sigmaX=deg.defocus_sigma_px * SS, borderType=cv2.BORDER_REPLICATE)
    k = _motion_kernel(deg.motion_px * SS, deg.motion_angle_deg)
    if k is not None:
        ss = cv2.filter2D(ss, -1, k, borderType=cv2.BORDER_REPLICATE)
    h, w = ss.shape[0] // SS, ss.shape[1] // SS
    img = cv2.resize(ss, (w, h), interpolation=cv2.INTER_AREA)       # exact 4:1 box = pixel integration
    mid = (INK_DN + PAPER_DN) / 2
    img = mid + (img - 0.5) * deg.contrast_dn
    if deg.noise_dn > 0:
        img = img + rng.normal(0.0, deg.noise_dn, img.shape)
    img = np.clip(np.rint(img), 0, 255).astype(np.uint8)
    if deg.jpeg_quality is not None:
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(deg.jpeg_quality)])
        img = cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)
    return img


# --------------------------------------------------------------------------------------------------- text
def text_master(text: str, font: str, cap_hi: float) -> np.ndarray:
    """Hi-res float mask (1 = paper, 0 = ink) of `text`, tightly cropped, with the font's cap height = cap_hi px."""
    size = cap_hi / cap_ratio(font)
    f = ImageFont.truetype(font_path(font), size)
    x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
    pad = 2
    img = Image.new("L", (int(x1 - x0) + 2 * pad, int(y1 - y0) + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - x0, pad - y0), text, font=f, fill=255, anchor="ls")
    return 1.0 - np.asarray(img, np.float32) / 255.0


# seven-segment geometry, in units of the digit height H
_SEG7_W, _SEG7_T, _SEG7_GAP, _SEG7_ADV = 0.52, 0.13, 0.015, 0.74
_SEG7_DIGITS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
                "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def _seg_poly(name: str, H: float, x: float):
    w, t, g = _SEG7_W * H, _SEG7_T * H, _SEG7_GAP * H
    ht = t / 2

    def hbar(y, xa, xb):
        return [(xa, y), (xa + ht, y - ht), (xb - ht, y - ht), (xb, y), (xb - ht, y + ht), (xa + ht, y + ht)]

    def vbar(xc, ya, yb):
        return [(xc, ya), (xc + ht, ya + ht), (xc + ht, yb - ht), (xc, yb), (xc - ht, yb - ht), (xc - ht, ya + ht)]

    L, R, T, M, B = x + ht, x + w - ht, ht, H / 2, H - ht
    return {
        "a": hbar(T, L + g, R - g), "g": hbar(M, L + g, R - g), "d": hbar(B, L + g, R - g),
        "f": vbar(L, T + g, M - g), "b": vbar(R, T + g, M - g),
        "e": vbar(L, M + g, B - g), "c": vbar(R, M + g, B - g),
    }[name]


def sevenseg_master(text: str, cap_hi: float) -> np.ndarray:
    """Hi-res float mask of an LCD-style seven-segment reading (digits and '.'), digit height = cap_hi px."""
    H = cap_hi
    pad = int(0.1 * H) + 2
    width = sum(_SEG7_ADV * H if ch != "." else 0.30 * H for ch in text)
    img = Image.new("L", (int(width + 2 * pad), int(H + 2 * pad)), 0)
    d = ImageDraw.Draw(img)
    x = float(pad)
    for ch in text:
        if ch == ".":
            t = _SEG7_T * H
            x0 = x + 0.04 * H
            d.rectangle([x0, pad + H - t, x0 + t, pad + H - 1], fill=255)   # PIL boxes include both ends
            x += 0.30 * H
            continue
        for seg in _SEG7_DIGITS[ch]:
            d.polygon([(px, py + pad) for px, py in _seg_poly(seg, H, x)], fill=255)
        x += _SEG7_ADV * H
    return 1.0 - np.asarray(img, np.float32) / 255.0


def master_for(text: str, style: str, cap_hi: float) -> np.ndarray:
    return sevenseg_master(text, cap_hi) if style == "lcd7" else text_master(text, style, cap_hi)


def render_text(text: str, cap_px: float, rng: np.random.Generator, style: str = "sans", deg: Degrade = CLEAN,
                margin_px: float | None = None) -> tuple[np.ndarray, float]:
    """Render `text` with a cap height of `cap_px` output pixels.

    style: "sans" (DejaVu Sans), "mono" (DejaVu Sans Mono) or "lcd7" (drawn seven-segment digits).
    Returns (8-bit grey image, achieved cap height in px). The text sits at a random sub-pixel phase with a white
    margin of max(cap_px, 6) px on every side (what a text-line detector's crop would give).
    """
    cap_hi = max(128.0, 6.0 * cap_px)
    master = master_for(text, style, cap_hi)
    s = cap_px / cap_hi                                   # output px per hi-res px
    m = max(cap_px, 6.0) if margin_px is None else margin_px
    hm, wm = master.shape
    wo, ho = int(math.ceil(wm * s + 2 * m)), int(math.ceil(hm * s + 2 * m))
    wc, hc = int(round(wo / s)), int(round(ho / s))
    canvas = np.ones((hc, wc), np.float32)
    ox = int(m / s + rng.uniform(0, 1 / s))
    oy = int(m / s + rng.uniform(0, 1 / s))
    ox, oy = min(ox, wc - wm), min(oy, hc - hm)
    canvas[oy:oy + hm, ox:ox + wm] = master
    ss = cv2.resize(canvas, (wo * SS, ho * SS), interpolation=cv2.INTER_AREA)
    achieved = cap_hi * (ho / hc)
    return _finish(ss, deg, rng), achieved


# --------------------------------------------------------------------------------------------------- codes
SYMBOLOGIES = {
    # name: (zxing format name, quiet zone in modules, description)
    "qr": ("QRCode", 4, "QR, EC level M, 'LOT xxxxxx EXP yyyy-mm' (22 chars, version 2, 25x25 modules)"),
    "dm_tube": ("DataMatrix", 1, "DataMatrix ECC200, 10-digit tube ID (12x12 modules), as on 2D-coded sample tubes"),
    "dm_part": ("DataMatrix", 1, "DataMatrix ECC200, ATA Spec 2000-style part-marking string (22x22 modules, illustrative)"),
    "c128": ("Code128", 10, "Code 128, 'P/N dd-ddddd-dd' (200 modules), bar height 15 % of the symbol length"),
}


def code_content(symb: str, rng: np.random.Generator) -> str:
    dg = lambda k: "".join(rng.choice(list(string.digits), k))  # noqa: E731
    if symb == "qr":
        return f"LOT {''.join(rng.choice(list(ALNUM), 6))} EXP {int(rng.integers(2026, 2031))}-{int(rng.integers(1, 13)):02d}"
    if symb == "dm_tube":
        return dg(10)
    if symb == "dm_part":
        return f"MFR {dg(5)}*PNR {dg(2)}-{dg(5)}-{dg(2)}*SER {dg(7)}"
    if symb == "c128":
        return f"P/N {dg(2)}-{dg(5)}-{dg(2)}"
    raise ValueError(symb)


def have_zxing() -> bool:
    try:
        import zxingcpp  # noqa: F401
        return True
    except ImportError:
        return False


def _cv2_qr_modules(content: str) -> np.ndarray:
    """QR module matrix from OpenCV's encoder (fallback when zxing-cpp is missing). 1 = light, 0 = dark."""
    p = cv2.QRCodeEncoder_Params()
    p.correction_level = cv2.QRCODE_ENCODER_CORRECT_LEVEL_M
    img = cv2.QRCodeEncoder.create(p).encode(content)    # includes a quiet zone, 1 px per module
    ys, xs = np.where(img < 128)
    return (img[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 127).astype(np.float32)


def code_modules(content: str, symb: str) -> np.ndarray:
    """Module matrix (1 = light, 0 = dark), including the symbology's quiet zone, 1 element per module."""
    fmt_name, qz, _ = SYMBOLOGIES[symb]
    if have_zxing():
        import zxingcpp
        kw = {"ec_level": "M"} if symb == "qr" else {}
        b = zxingcpp.create_barcode(content, getattr(zxingcpp.BarcodeFormat, fmt_name), **kw)
        a = (np.array(zxingcpp.write_barcode_to_image(b, scale=1, add_quiet_zones=False)) > 127).astype(np.float32)
    elif symb == "qr":
        a = _cv2_qr_modules(content)
    else:
        raise RuntimeError(f"{symb} needs zxing-cpp (pip install zxing-cpp)")
    if symb == "c128":
        row = a[a.shape[0] // 2]
        a = np.repeat(row[None, :], max(20, int(round(0.15 * row.size))), axis=0)
    return np.pad(a, qz, constant_values=1.0)


def render_code(modules: np.ndarray, ppm: float, rng: np.random.Generator, deg: Degrade = CLEAN,
                rot_deg: float = 0.0, pad_px: float = 6.0) -> tuple[np.ndarray, float]:
    """Render a module matrix at `ppm` output pixels per module, rotated by rot_deg, at a random sub-pixel phase.

    Returns (8-bit grey image, achieved ppm). The canvas is the rotated symbol (quiet zone included) plus pad_px.
    """
    hm, wm = modules.shape
    th = math.radians(rot_deg)
    c, s = math.cos(th), math.sin(th)
    w_sym = (wm * abs(c) + hm * abs(s)) * ppm
    h_sym = (wm * abs(s) + hm * abs(c)) * ppm
    wo, ho = int(math.ceil(w_sym + 2 * pad_px)), int(math.ceil(h_sym + 2 * pad_px))
    q = SS * max(1, min(4, int(math.sqrt(4e6 / (wo * ho)) // SS)))   # hi-res px per output px, multiple of SS
    a = q * ppm
    # dst = A (src - c_src) + c_dst ; OpenCV pixel centres at integer coordinates
    A = np.array([[a * c, a * s], [-a * s, a * c]])
    c_src = np.array([(wm - 1) / 2, (hm - 1) / 2])
    c_dst = np.array([(wo * q - 1) / 2, (ho * q - 1) / 2]) + q * rng.uniform(-0.5, 0.5, 2)
    M = np.hstack([A, (c_dst - A @ c_src)[:, None]])
    hi = cv2.warpAffine(modules.astype(np.float32), M, (wo * q, ho * q), flags=cv2.INTER_NEAREST,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=1.0)
    ss = cv2.resize(hi, (wo * SS, ho * SS), interpolation=cv2.INTER_AREA)
    return _finish(ss, deg, rng), ppm


# --------------------------------------------------------------------------------------------------- measurement
def measured_cap_px(img: np.ndarray, frac: float = 0.5) -> float:
    """Ink extent in rows of a single-line image whose text has no ascenders/descenders beyond the cap height.

    Each row's darkest value gives that row's ink coverage (0 = paper, 1 = full ink); the coverages of the band of
    rows above `frac` and of its two neighbours are summed, so partially covered edge rows count by their coverage
    and the result is a sub-pixel estimate of the ink height.
    """
    x = img.astype(np.float64)
    paper, ink = np.percentile(x, 99), np.percentile(x, 0.5)
    cov = np.clip((paper - x.min(axis=1)) / max(paper - ink, 1e-9), 0, 1)
    rows = np.where(cov > frac)[0]
    if rows.size == 0:
        return 0.0
    return float(cov[max(0, rows[0] - 1):rows[-1] + 2].sum())
