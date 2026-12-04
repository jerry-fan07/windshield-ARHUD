"""Plots for the perception bench (matplotlib, static PNG). Called by run_bench; reads the analysed results dicts.

Every curve shows the measured rate per point with its Wilson 95 % interval; fitted logistics are thin lines.
Colours follow a fixed categorical order (the same entity keeps its colour in every figure).
"""
from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from . import render as R  # noqa: E402
from . import stats as S  # noqa: E402

PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e4e4e4"

CLS_COLOR = {"lot": PALETTE[0], "pn": PALETTE[1], "conf": PALETTE[2], "lot+pn": PALETTE[0], "digits": PALETTE[0]}
CFG_COLOR = {"raw-stock": PALETTE[0], "raw-format": PALETTE[1], "up-format": PALETTE[2],
             "adapt-format": PALETTE[3]}       # the figure shows these four; up-stock / adapt-stock are in the JSON
HEAD = "adapt-format"


def _guess(key: str, default: float) -> float:
    """The simulator's current value of a constant (model.yaml / requirements.yaml), for the reference lines."""
    from .run_bench import current_guesses
    g = current_guesses()
    for k, v in g.items():
        if k.split(" ")[0] == key and isinstance(v, (int, float)):
            return float(v)
    return default
DEC_COLOR = {"opencv": PALETTE[0], "opencv_aruco": PALETTE[1], "zxing": PALETTE[2]}
H_COLOR = {12: PALETTE[0], 16: PALETTE[1], 24: PALETTE[2]}
SERIES_CODE = {("qr", "opencv"): PALETTE[0], ("qr", "zxing"): PALETTE[1], ("dm_tube", "zxing"): PALETTE[2],
               ("c128", "zxing"): PALETTE[3]}
CLS_LABEL = {"lot": "lot number (LOT + 6 alnum)", "pn": "part number (P/N dd-ddddd-dd)",
             "conf": "confusable-rich random 6-10 chars", "lot+pn": "lot + part numbers", "digits": "readings dd.d"}
SYMB_LABEL = {"qr": "QR v2-M", "dm_tube": "DataMatrix 12x12 (tube ID)", "dm_part": "DataMatrix 22x22 (part mark)",
              "c128": "Code 128 (P/N)"}


def _style():
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": MUTED,
        "axes.labelcolor": TEXT, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": TEXT,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.6, "legend.frameon": False, "legend.fontsize": 8, "lines.linewidth": 1.6,
        "lines.markersize": 4.5, "savefig.dpi": 130, "figure.dpi": 130})


def _errbars(ax, x, k, n, color, label=None, ls="-", marker="o", lw=1.6):
    x, k, n = np.asarray(x, float), np.asarray(k, float), np.asarray(n, float)
    p = k / np.maximum(n, 1)
    ci = np.array([S.wilson(int(a), int(b)) for a, b in zip(k, n)])
    ax.errorbar(x, p, yerr=[p - ci[:, 0], ci[:, 1] - p], color=color, ls=ls, marker=marker, lw=lw, ms=4.5,
                elinewidth=0.8, capsize=0, label=label, mec="white", mew=0.6)


def _fit_line(ax, fit3, x0, x1, color, decreasing=False):
    xx = np.linspace(x0, x1, 300)
    ax.plot(xx, S.logistic(xx, fit3["x50"]["v"], fit3["w"]["v"], fit3["pmax"]["v"], decreasing), color=color,
            lw=0.9, alpha=0.8, ls=":")


def _pool_points(points, filt, xkey, fields=("read", "misread", "misread_fmt", "n")):
    acc = defaultdict(lambda: defaultdict(int))
    for p in points:
        if filt(p):
            for f in fields:
                acc[p[xkey]][f] += p[f]
    xs = sorted(acc)
    return xs, {f: [acc[x][f] for x in xs] for f in fields}


# --------------------------------------------------------------------------------------------------- figures
def fig_ocr_main(res, out: Path):
    pts, fits = res["points"], res["fits"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for row, style in enumerate(("sans", "mono")):
        ax_r, ax_m = axes[row]
        for cls in ("lot", "pn", "conf"):
            xs, d = _pool_points(pts, lambda p: p["style"] == style and p["cls"] == cls and p["config"] == HEAD,
                                 "h_px")
            if not xs:
                continue
            _errbars(ax_r, xs, d["read"], d["n"], CLS_COLOR[cls], CLS_LABEL[cls])
            _errbars(ax_m, xs, d["misread_fmt"], d["n"], CLS_COLOR[cls], CLS_LABEL[cls])
            f = next((f for f in fits if f["style"] == style and f["classes"] == cls and f["config"] == HEAD),
                     None)
            if f:
                _fit_line(ax_r, f["logistic3"], min(xs), max(xs), CLS_COLOR[cls])
        ax_r.set_title(f"{R.FONT_LABELS[style]}: exact read rate (Tesseract, {HEAD})")
        ax_m.set_title(f"{R.FONT_LABELS[style]}: format-valid misread rate")
        ax_r.set_ylabel("share of frames read exactly")
        ax_m.set_ylabel("share of frames misread (passes format check)")
        ax_r.set_ylim(-0.02, 1.02)
        ax_m.set_ylim(-0.01, max(0.05, ax_m.get_ylim()[1]))
        for ax in (ax_r, ax_m):
            g = _guess("ocr_min_px", 12)
            ax.axvline(g, color=MUTED, lw=0.8, ls="--")
            ax.text(g + 0.2, 0.55, f"ocr_min_px = {g:g}\n(sim centre, requirements)", color=MUTED,
                    fontsize=7, va="top", transform=ax.get_xaxis_transform())
    for ax in axes[1]:
        ax.set_xlabel("cap height in the camera image (px)")
    axes[0][0].legend(loc="lower right")
    fig.suptitle("OCR vs character size: Tesseract 5.3.4 (tessdata_fast), PSM 7, whitelist, crops < 14 px upscaled"
                 "\npoints: measured with Wilson 95 % CI; dotted: logistic fit with ceiling", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "ocr_main.png")
    plt.close(fig)


def fig_ocr_configs(res, out: Path):
    pts, fits = res["points"], res["fits"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
    for cfg, col in CFG_COLOR.items():
        xs, d = _pool_points(pts, lambda p: p["style"] == "sans" and p["cls"] in ("lot", "pn") and p["config"] == cfg,
                             "h_px")
        if not xs:
            continue
        _errbars(axes[0], xs, d["read"], d["n"], col, cfg)
        _errbars(axes[1], xs, d["misread"], d["n"], col, f"{cfg}: any wrong string")
        _errbars(axes[1], xs, d["misread_fmt"], d["n"], col, f"{cfg}: format-valid", ls="--", marker="s")
        f = next((f for f in fits if f["style"] == "sans" and f["classes"] == "lot+pn" and f["config"] == cfg), None)
        if f:
            _fit_line(axes[0], f["logistic3"], min(xs), max(xs), col)
    axes[0].set_title("DejaVu Sans, lot + part numbers: exact read rate by Tesseract config")
    axes[1].set_title("misread rate (solid: any wrong string, dashed: format-valid)")
    axes[0].set_ylabel("share of frames read exactly")
    axes[1].set_ylabel("share of frames misread")
    for ax in axes:
        ax.set_xlabel("cap height in the camera image (px)")
    axes[0].legend(loc="lower right")
    axes[1].legend(loc="upper right", fontsize=6.5, ncol=2)
    fig.suptitle("raw = crop as captured; up = bicubic upscale to 32 px cap height; adapt = up only below 14 px; "
                 "stock = defaults; format = whitelist + no dictionaries", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "ocr_configs.png")
    plt.close(fig)


def fig_ocr_digits(res, out: Path):
    pts, fits = res["points"], res["fits"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharex=True)
    series = [("lcd7", "adapt-format"), ("lcd7", "adaptbin-format"), ("sans", "raw-format"),
              ("sans", "adapt-format"), ("sans", "adaptbin-format")]
    for j, (style, cfg) in enumerate(series):
        xs, d = _pool_points(pts, lambda p: p["style"] == style and p["config"] == cfg, "h_px")
        if not xs:
            continue
        lab = f"{'seven-segment LCD' if style == 'lcd7' else 'DejaVu Sans digits'}, {cfg}"
        _errbars(axes[0], xs, d["read"], d["n"], PALETTE[j], lab)
        _errbars(axes[1], xs, d["misread_fmt"], d["n"], PALETTE[j], lab)
    axes[0].set_title("instrument reading (dd.d / ddd.d): exact read rate")
    axes[1].set_title("format-valid misread rate (a plausible wrong value)")
    axes[0].set_ylabel("share of frames read exactly")
    axes[1].set_ylabel("share of frames misread")
    for ax in axes:
        ax.set_xlabel("digit height in the camera image (px)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(out / "ocr_digits.png")
    plt.close(fig)


def _sweep_axis(ax, sweep, unit):
    from .run_bench import SWEEP_UNITS
    ax.set_xlabel(SWEEP_UNITS[sweep].format(unit=unit))
    if sweep == "jpeg":
        ax.invert_xaxis()
        ax.set_xlabel("JPEG quality (100 on this axis = lossless PNG)")
    if sweep == "contrast":
        ax.set_xscale("log", base=2)
        ticks = [8, 16, 32, 64, 128, 195]
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(t) for t in ticks])
        ax.minorticks_off()
        ax.invert_xaxis()


def _level_x(sweep, level):
    return 100.0 if (sweep == "jpeg" and level == 0) else level


def fig_ocr_degrade(res, out: Path):
    from .run_bench import OCR_SWEEPS
    pts = res["points"]
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for ax, sweep in zip(axes.flat, OCR_SWEEPS):
        for h, col in H_COLOR.items():
            sel = sorted([p for p in pts if p["sweep"] == sweep and p["h"] == h and p["config"] == HEAD],
                         key=lambda p: OCR_SWEEPS[sweep].index(p["level"]) if p["level"] in OCR_SWEEPS[sweep] else 0)
            if not sel:
                continue
            x = [_level_x(sweep, p["level"]) for p in sel]
            _errbars(ax, x, [p["read"] for p in sel], [p["n"] for p in sel], col, f"cap height {h} px")
        _sweep_axis(ax, sweep, "cap height")
        ax.set_ylim(-0.02, 1.02)
        ax.set_ylabel("share of frames read exactly")
        ax.set_title(sweep.replace("_h", " (horizontal)").replace("_v", " (vertical)"))
    axes[0][0].legend(loc="upper right")
    fig.suptitle(f"OCR under degradation: DejaVu Sans lot + part numbers, Tesseract {HEAD} "
                 "(JPEG 100 on the axis = lossless PNG)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "ocr_degrade.png")
    plt.close(fig)


def fig_codes_main(res, out: Path, orient="rotated"):
    pts, fits = res["points"], res["fits"]
    symbs = [s for s in ("qr", "dm_tube", "dm_part", "c128") if any(p["symb"] == s for p in pts)]
    fig, axes = plt.subplots(2, len(symbs), figsize=(3.2 * len(symbs), 6.4), sharey=True, squeeze=False)
    for col_i, symb in enumerate(symbs):
        for row, pipe in enumerate(("raw", "up3")):
            ax = axes[row][col_i]
            for dec, col in DEC_COLOR.items():
                sel = sorted([p for p in pts if p["symb"] == symb and p["orient"] == orient and p["decoder"] == dec
                              and p["pipeline"] == pipe], key=lambda p: p["ppm"])
                if not sel:
                    continue
                _errbars(ax, [p["ppm"] for p in sel], [p["read"] for p in sel], [p["n"] for p in sel], col, dec)
                f = next((f for f in fits if f["symb"] == symb and f["orient"] == orient and f["decoder"] == dec
                          and f["pipeline"] == pipe), None)
                if f:
                    _fit_line(ax, f["logistic3"], 0.8, max(p["ppm"] for p in sel), col)
            ax.axvline(_guess("barcode_min_ppm", 2.0), color=MUTED, lw=0.8, ls="--")
            ax.set_xscale("log", base=2)
            ax.set_xticks([1, 1.5, 2, 3, 4, 6])
            ax.set_xticklabels(["1", "1.5", "2", "3", "4", "6"])
            ax.set_title(f"{SYMB_LABEL[symb]}\n{'raw frame' if pipe == 'raw' else 'crop upscaled 3x (bicubic)'}")
            if col_i == 0:
                ax.set_ylabel("share of frames decoded correctly")
            if row == 1:
                ax.set_xlabel("pixels per module")
    axes[0][0].legend(loc="upper left", fontsize=7)
    g = _guess("barcode_min_ppm", 2.0)
    axes[0][-1].text(g * 1.03, 0.45, f"barcode_min_ppm\n= {g:g} (model.yaml)", color=MUTED, fontsize=7)
    rot = "random rotation (2D: 0-90 deg, Code 128: +-5 deg)" if orient == "rotated" else "module grid aligned"
    fig.suptitle(f"Code decoding vs module size, {rot}; OpenCV 4.12 and zxing-cpp", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / ("codes_main.png" if orient == "rotated" else "codes_main_aligned.png"))
    plt.close(fig)


def fig_codes_degrade(res, out: Path):
    from .run_bench import CODE_SWEEPS
    pts = res["points"]
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for ax, sweep in zip(axes.flat, CODE_SWEEPS):
        for (symb, dec), col in SERIES_CODE.items():
            for ppm, ls, mk in ((3.0, "-", "o"), (2.0, "--", "s")):
                sel = [p for p in pts if p["sweep"] == sweep and p["symb"] == symb and p["decoder"] == dec
                       and p["ppm"] == ppm]
                sel.sort(key=lambda p: CODE_SWEEPS[sweep].index(p["level"]) if p["level"] in CODE_SWEEPS[sweep] else 0)
                if not sel:
                    continue
                _errbars(ax, [_level_x(sweep, p["level"]) for p in sel], [p["read"] for p in sel],
                         [p["n"] for p in sel], col, f"{SYMB_LABEL[symb]} / {dec}, {ppm:g} ppm", ls=ls, marker=mk,
                         lw=1.2 if ls == "--" else 1.6)
        _sweep_axis(ax, sweep, "module")
        ax.set_ylim(-0.02, 1.02)
        ax.set_ylabel("share of frames decoded correctly")
        ax.set_title(sweep.replace("_h", " (horizontal)"))
    axes.flat[-1].axis("off")
    h, l = axes.flat[0].get_legend_handles_labels()
    axes.flat[-1].legend(h, l, loc="center", fontsize=7.5)
    fig.suptitle("Code decoding under degradation (rotated symbols, raw frames); solid 3 px/module, dashed 2 "
                 "px/module", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "codes_degrade.png")
    plt.close(fig)


def fig_examples(out: Path):
    """A contact sheet of what the decoders see (pixel-replicated so small images stay visible)."""
    rng = np.random.default_rng(7)
    tiles = []
    for style, txt in (("sans", "LOT 4F27A9"), ("mono", "P/N 65-90305-17"), ("sans", "8B0OI1l5S"),
                       ("lcd7", "45.0")):
        row = []
        for h in (5, 8, 12, 16):
            im, _ = R.render_text(txt, h, rng, style=style)
            row.append((im, f"{R.FONT_LABELS[style]}, {h} px"))
        tiles.append(row)
    deg_row = []
    for lab, d in (("defocus sigma 1.5 px", R.CLEAN.with_(defocus_sigma_px=1.5)),
                   ("motion 0.5 x cap", R.CLEAN.with_(motion_px=6.0)),
                   ("noise 24 DN", R.CLEAN.with_(noise_dn=24)),
                   ("contrast 24 DN", R.CLEAN.with_(contrast_dn=24))):
        im, _ = R.render_text("LOT 4F27A9", 12, rng, style="sans", deg=d)
        deg_row.append((im, f"12 px, {lab}"))
    tiles.append(deg_row)
    code_row = []
    for symb, ppm, rot in (("qr", 1.5, 20.0), ("qr", 3.0, 20.0), ("dm_tube", 1.5, 30.0), ("dm_tube", 3.0, 30.0)):
        try:
            mods = R.code_modules(R.code_content(symb, rng), symb)
        except RuntimeError:
            continue
        im, _ = R.render_code(mods, ppm, rng, rot_deg=rot)
        code_row.append((im, f"{SYMB_LABEL[symb]}, {ppm:g} ppm"))
    tiles.append(code_row)
    fig, axes = plt.subplots(len(tiles), 4, figsize=(12, 1.6 * len(tiles) + 0.6))
    for r, row in enumerate(tiles):
        for c in range(4):
            ax = axes[r][c]
            ax.axis("off")
            if c < len(row):
                im, lab = row[c]
                ax.imshow(im, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
                ax.set_title(f"{lab} ({im.shape[1]}x{im.shape[0]} px)", fontsize=7)
    fig.suptitle("What the decoders see: rendered frames at native resolution (shown enlarged, nearest neighbour)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "examples.png")
    plt.close(fig)


def make_all(out: Path, allres: dict):
    _style()
    if "ocr_main" in allres:
        fig_ocr_main(allres["ocr_main"], out)
        fig_ocr_configs(allres["ocr_main"], out)
    if "ocr_digits" in allres:
        fig_ocr_digits(allres["ocr_digits"], out)
    if "ocr_degrade" in allres:
        fig_ocr_degrade(allres["ocr_degrade"], out)
    if "codes_main" in allres:
        fig_codes_main(allres["codes_main"], out, "rotated")
        fig_codes_main(allres["codes_main"], out, "aligned")
    if "codes_degrade" in allres:
        fig_codes_degrade(allres["codes_degrade"], out)
    fig_examples(out)
