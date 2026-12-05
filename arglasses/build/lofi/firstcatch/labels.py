#!/usr/bin/env python3
"""First-catch label sheet (critique c005 #3, builder half): every LoFi procedure's object labels and lookalikes,
printed at their char_mm cap height on a 1:1 page with two 100 mm scale rulers and a dashed cut line per label.

    python3 build/lofi/firstcatch/labels.py --out DIR                      # all LoFi procedures, US Letter, 600 dpi
    python3 build/lofi/firstcatch/labels.py --out DIR --procedure WL-2     # the M30 kit page only
    python3 build/lofi/firstcatch/labels.py --out DIR --paper a4 --dpi 1200 --style mono

Writes, only to --out or $ARGLASSES_OUT (never into the repository or a measurements/ directory):
  firstcatch_labels.pdf         one 1-bit page per sheet, CCITT G4 (lossless), page size = the paper at 1:1
  firstcatch_labels_p<N>.png    the same pages, 1-bit, with the dpi tag
  firstcatch_labels.yaml        layout manifest: every label's uses, page box, requested and measured cap height;
                                first line DRYRUN (a printed fixture is never a measurement, CYCLE.md)

What is printed. The procedures are the ones both tiers load, assistant.procedure.load_all() (assistant/procedures/
*.yaml; real/ is not loaded, as for the engine). Every step `object` gives its `label` and, if present, its
`lookalike`, each at the step's object.char_mm (requirements.yaml reference.label_char_mm when a step has none).
One cell per (procedure, text, char_mm); a string with several roles (WL-2 'S2' is t2's lookalike and t3's label)
is printed once with every role in its caption. The text inside a cut line is exactly the procedure string and
nothing else; the caption sits outside the cut line. Barcodes (WL-1, WL-4 `barcode: true`) are not printed.

How the size is set. The cap height (the height of a flat capital such as 'H') is the controlled variable of
bench/render.py: render_text(text, cap_px, ...) draws a FreeType master whose font size is cap_hi / cap_ratio(font)
(cap_ratio = ink height of 'H' at 1000 px/em) and area-resamples it to cap_px output pixels. Here
cap_px = char_mm x dpi / 25.4, the bench is run at full contrast with no noise (0 = ink, 255 = paper), each label's
sub-pixel phase comes from a fixed seed, and the result is thresholded at 50 % to the 1-bit page a printer receives.

How the size is checked (measure_label_cap_mm). The ink rows of a label are not its cap height: ascenders,
descenders and round overshoot make 'Stock 1 mg/mL' 1.33x and 'S2' 1.04x its cap height (DejaVu Sans). So the
label's own ink height on the 1-bit page is divided by that string's ink-to-cap ratio, measured on the font itself
(Pillow at 1000 px/em, independent of bench/render.py's resampling), and converted to mm at the sheet's dpi. The
generator refuses to write a sheet in which any label, or any reference 'H', is more than 2 % off its char_mm.
A 1-bit page moves each edge by up to half a dot, so a cap height by up to one dot: 25.4 / 600 = 0.042 mm at
600 dpi (2.1 % of a 2.0 mm cap at worst, which is why every sheet is measured before it is written) and 0.085 mm at
300 dpi (4.2 %), which is not offered.

Printing. Print at 100 % / Actual size, never 'Fit' or 'Shrink' (an A4 page fitted to US Letter prints at 0.94x).
Everything sits inside a 190 x 259 mm box centred on the page, so either paper prints it whole. Measure both 100 mm
bars with a steel rule before cutting (build/lofi/firstcatch/rig.md, "Print and check"). This file checks the file
it writes; the printer's scale and toner spread are checked on paper with the rulers and the reference 'H' row.

Needs numpy, OpenCV and Pillow (bench/render.py) and pyyaml; no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import hashlib
import math
import re
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent          # build/lofi/firstcatch
LOFI = HERE.parent                               # build/lofi
ARGLASSES = LOFI.parents[1]                      # build/lofi -> build -> arglasses
RUNTIME = LOFI / "runtime"
for _p in (str(ARGLASSES), str(RUNTIME)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from lofi_dryrun_io import DRYRUN, LineWriter, OutDirError, resolve_out  # noqa: E402

# ----------------------------------------------------------------------------------------------- page geometry (mm)
# ISO 216 A4 is 210 x 297 mm; US Letter is 8.5 x 11 in = 215.9 x 279.4 mm (25.4 mm per inch, exact).
PAPERS = {"letter": (215.9, 279.4), "a4": (210.0, 297.0)}
# Content box: inside both papers with at least 10 mm all round, so the same layout prints whole on either.
# derived: min(210, 215.9) - 2 x 10 = 190; min(297, 279.4) - 2 x 10 = 259.4 -> 259. The 10 mm margin is ASSUMED to
# clear an office printer's unprintable border (replace with the printer's stated printable area; the check is that
# both rulers print whole).
CONTENT_MM = (190.0, 259.0)
DPI_CHOICES = (600, 1200)
TOLERANCE = 0.02                 # item acceptance: rendered cap height equals char_mm within 2 %
RULER_MM = 100                   # each scale bar
RULER_BAND_MM = 0.5              # ASSUMED pass band on 100 mm (replace with the printer's measured spread)
PAD_MM = 2.0                     # white space between the label ink box and its cut line
CUT_LINE_MM = 0.1                # cut-line width
DASH_MM = (1.0, 1.0)             # cut-line dash, gap
GAP_MM = 3.0                     # between cells
CAPTION_CAP_MM = 1.2             # caption, header and ruler numbers (cap height)
TITLE_CAP_MM = 2.0
INFO_CAP_MM = 1.4
HEADING_CAP_MM = 1.6
SEED = 20261205                  # fixed seed of every label's sub-pixel phase (any fixed integer; set once)
STYLES = ("sans", "mono")
OUT_STEM = "firstcatch_labels"


def _render():
    from bench import render as R   # bench/render.py, imported under an alias (not lofi_cue_render.render_text)
    return R


def px_per_mm(dpi: int) -> float:
    return dpi / 25.4


# ----------------------------------------------------------------------------------------------- what to print
@dataclass
class Use:
    proc: str
    step: str
    role: str        # "label" | "lookalike"
    dist_mm: float


@dataclass
class LabelSpec:
    proc: str
    text: str
    char_mm: float
    uses: list[Use] = field(default_factory=list)

    @property
    def caption(self) -> list[str]:
        by_role: dict[str, list[str]] = {}
        for u in self.uses:
            by_role.setdefault(u.role, []).append(u.step)
        roles = "; ".join(f"{r} {', '.join(s)}" for r, s in by_role.items())
        dists = sorted({u.dist_mm for u in self.uses})
        d = "/".join(f"{x:g}" for x in dists)
        return [f"{self.proc} {roles}", f"cap {self.char_mm:g} mm @ {d} mm"]


def _reference() -> dict:
    r = yaml.safe_load((ARGLASSES / "requirements" / "requirements.yaml").read_text(encoding="utf-8"))["reference"]
    return {"label_char_mm": float(r["label_char_mm"]), "label_distance_mm": float(r["label_distance_mm"])}


def procedures(ids: list[str] | None = None):
    """The procedures the LoFi runtime loads (assistant.procedure.load_all), optionally only `ids`, in file order."""
    from assistant.procedure import load_all
    procs = load_all()
    if ids:
        known = {p.id for p in procs}
        bad = [i for i in ids if i not in known]
        if bad:
            raise SystemExit(f"unknown procedure(s) {bad}; have {sorted(known)}")
        procs = [p for p in procs if p.id in ids]
    return procs


def collect(ids: list[str] | None = None) -> list[LabelSpec]:
    """Every object label and lookalike of the procedures, one LabelSpec per (procedure, text, char_mm)."""
    ref = _reference()
    out: dict[tuple, LabelSpec] = {}
    for p in procedures(ids):
        for st in p.steps:
            o = st.object or {}
            if not o.get("label"):
                continue
            cm = float(o.get("char_mm", ref["label_char_mm"]))
            dm = float(o.get("dist_mm", ref["label_distance_mm"]))
            for role in ("label", "lookalike"):
                text = o.get(role)
                if not text:
                    continue
                key = (p.id, str(text), cm)
                spec = out.setdefault(key, LabelSpec(p.id, str(text), cm))
                spec.uses.append(Use(p.id, st.id, role, dm))
    return list(out.values())


# ----------------------------------------------------------------------------------------------- rendering
def _seed_for(*parts) -> int:
    return zlib.crc32("|".join(str(p) for p in (SEED, *parts)).encode("utf-8"))


def render_binary(text: str, cap_mm: float, dpi: int, style: str, margin_mm: float = 0.0,
                  seed_key: str = "") -> tuple[np.ndarray, float]:
    """1-bit render of `text` (True = ink) at a cap height of cap_mm on a dpi grid, via bench/render.py render_text.

    Returns (ink mask, cap height in px that render_text reports as achieved)."""
    R = _render()
    deg = R.CLEAN.with_(noise_dn=0.0, contrast_dn=255.0)   # ink 0 DN, paper 255 DN, no sensor noise
    cap_px = cap_mm * px_per_mm(dpi)
    rng = np.random.default_rng(_seed_for(seed_key or text, cap_mm, dpi, style))
    img, achieved = R.render_text(text, cap_px, rng, style=style, deg=deg,
                                  margin_px=max(1.0, margin_mm * px_per_mm(dpi)))
    return img < 128, float(achieved)


@functools.lru_cache(maxsize=None)
def ink_to_cap(text: str, style: str = "sans") -> float:
    """Ink height of `text` over the font's cap height, both measured on the font at 1000 px/em with Pillow alone."""
    from PIL import Image, ImageDraw, ImageFont
    R = _render()
    f = ImageFont.truetype(R.font_path(style), 1000)

    def rows(s: str) -> int:
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        im = Image.new("L", (int(x1 - x0) + 200, int(y1 - y0) + 200), 0)
        ImageDraw.Draw(im).text((100 - x0, 100 - y0), s, font=f, fill=255, anchor="ls")
        r = np.where(np.asarray(im).max(axis=1) > 127)[0]
        return int(r[-1] - r[0] + 1)

    return rows(text) / rows("H")


def ink_rows(mask: np.ndarray) -> int:
    """Rows from the first to the last that hold any ink."""
    r = np.where(mask.any(axis=1))[0]
    return int(r[-1] - r[0] + 1) if r.size else 0


def measure_label_cap_mm(mask: np.ndarray, text: str, dpi: int, style: str) -> float:
    """The label's cap height in mm as printed: its ink height on the 1-bit page over its ink-to-cap ratio."""
    return ink_rows(mask) / ink_to_cap(text, style) / px_per_mm(dpi)


# ----------------------------------------------------------------------------------------------- page drawing
class Page:
    """A white page at dpi; content coordinates are mm from the content box's top-left corner."""

    def __init__(self, paper: str, dpi: int):
        self.paper, self.dpi = paper, dpi
        self.k = px_per_mm(dpi)
        w_mm, h_mm = PAPERS[paper]
        self.w, self.h = int(round(w_mm * self.k)), int(round(h_mm * self.k))
        self.ink = np.zeros((self.h, self.w), dtype=bool)
        self.ox = (w_mm - CONTENT_MM[0]) / 2.0          # content box origin on the page, mm
        self.oy = (h_mm - CONTENT_MM[1]) / 2.0

    def px(self, x_mm: float, y_mm: float) -> tuple[int, int]:
        return int(round((self.ox + x_mm) * self.k)), int(round((self.oy + y_mm) * self.k))

    def blit(self, mask: np.ndarray, x_px: int, y_px: int) -> tuple[int, int, int, int]:
        h, w = mask.shape
        if x_px < 0 or y_px < 0 or x_px + w > self.w or y_px + h > self.h:
            raise ValueError("blit outside the page")
        self.ink[y_px:y_px + h, x_px:x_px + w] |= mask
        return x_px, y_px, w, h

    def text(self, s: str, x_mm: float, y_mm: float, cap_mm: float, style: str = "sans") -> tuple[int, int, int, int]:
        """Text whose ink box's top-left is at (x_mm, y_mm); returns its box in page px."""
        m, _ = render_binary(s, cap_mm, self.dpi, style, margin_mm=0.0, seed_key="text:" + s)
        rows, cols = np.where(m)
        m = m[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
        x, y = self.px(x_mm, y_mm)
        return self.blit(m, x, y)

    def rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Filled rectangle, page px, end-exclusive."""
        self.ink[max(0, y0):min(self.h, y1), max(0, x0):min(self.w, x1)] = True

    def dashed_box(self, x0: int, y0: int, x1: int, y1: int, lw: int, dash: int, gap: int) -> None:
        """Dashed rectangle whose inner edge is the box (x0, y0)-(x1, y1), end-exclusive; lw px wide."""
        def run(a, b):
            p = a
            while p < b:
                yield p, min(p + dash, b)
                p += dash + gap
        for a, b in run(x0 - lw, x1 + lw):
            self.rect(a, y0 - lw, b, y0)
            self.rect(a, y1, b, y1 + lw)
        for a, b in run(y0 - lw, y1 + lw):
            self.rect(x0 - lw, a, x0, b)
            self.rect(x1, a, x1 + lw, b)

    def image(self):
        from PIL import Image
        return Image.fromarray(~self.ink)            # mode '1': True = white paper


def draw_ruler(pg: Page, x_mm: float, y_mm: float, axis: str, style: str) -> dict:
    """A 100 mm bar with 1 mm ticks (5 and 10 mm ticks longer), numbered every 10 mm. Returns tick centres in px."""
    k = pg.k
    lw = max(2, int(round(0.15 * k)))                 # 0.15 mm lines
    long_, mid, short = 4.0, 2.5, 1.5
    centres = []
    x0, y0 = pg.px(x_mm, y_mm)
    for i in range(RULER_MM + 1):
        c = (x0 if axis == "h" else y0) + int(round(i * k))
        centres.append(c)
        ln = long_ if i % 10 == 0 else mid if i % 5 == 0 else short
        L = int(round(ln * k))
        if axis == "h":
            pg.rect(c - lw // 2, y0, c - lw // 2 + lw, y0 + L)
        else:
            pg.rect(x0, c - lw // 2, x0 + L, c - lw // 2 + lw)
        if i % 10 == 0:
            if axis == "h":
                pg.text(str(i), x_mm + i - 0.4 * len(str(i)), y_mm + long_ + 0.8, CAPTION_CAP_MM, style)
            else:
                pg.text(str(i), x_mm + long_ + 0.8, y_mm + i - CAPTION_CAP_MM / 2, CAPTION_CAP_MM, style)
    if axis == "h":
        pg.rect(centres[0] - lw // 2, y0 - lw, centres[-1] - lw // 2 + lw, y0)
    else:
        pg.rect(x0 - lw, centres[0] - lw // 2, x0, centres[-1] - lw // 2 + lw)
    return {"axis": axis, "mm": RULER_MM, "tick_centres_px": [centres[0], centres[-1]], "ticks": len(centres),
            "line_px": lw, "origin_px": [x0, y0]}


# ----------------------------------------------------------------------------------------------- the sheet
@dataclass
class Cell:
    spec: LabelSpec
    mask: np.ndarray            # label ink with its white padding (the area inside the cut line)
    achieved_px: float
    caption: list[np.ndarray]   # caption lines, cropped ink

    @property
    def w(self) -> int:
        return max(self.mask.shape[1], *(c.shape[1] for c in self.caption))

    def h(self, k: float) -> int:
        return self.mask.shape[0] + int(round(0.8 * k)) + sum(c.shape[0] + int(round(0.5 * k)) for c in self.caption)


def _crop(m: np.ndarray) -> np.ndarray:
    r, c = np.where(m)
    return m[r.min():r.max() + 1, c.min():c.max() + 1]


def _cells(specs: list[LabelSpec], dpi: int, style: str) -> list[Cell]:
    cells = []
    for s in specs:
        mask, ach = render_binary(s.text, s.char_mm, dpi, style, margin_mm=PAD_MM, seed_key=s.text)
        cap = [_crop(render_binary(line, CAPTION_CAP_MM, dpi, style, seed_key="caption:" + line)[0])
               for line in s.caption]
        cells.append(Cell(s, mask, ach, cap))
    return cells


def _header(pg: Page, page_no: int, n_pages: int, meta: dict, style: str) -> None:
    pg.text("LoFi first-catch labels (M30 fixtures). DRYRUN fixture: not a measurement.", 0, 0, TITLE_CAP_MM, style)
    pg.text("Print at 100 % / Actual size; never Fit or Shrink. Check both 100 mm bars with a steel rule: "
            f"100 +/- {RULER_BAND_MM:g} mm (ASSUMED band).", 0, 4.0, INFO_CAP_MM, style)
    pg.text(f"page {page_no}/{n_pages}  {meta['paper']} {meta['dpi']} dpi  {meta['font']}  seed {SEED}  "
            f"{meta['generated']}  procedures: {', '.join(meta['procedures'])}", 0, 7.0, INFO_CAP_MM, style)


RULER_Y_MM = 12.0          # horizontal bar
RULER_X_MM = 16.0
VRULER_X_MM = 0.0          # vertical bar
VRULER_Y_MM = 24.0
LABELS_X_MM = 12.0
LABELS_Y_MM = 24.0
HREF_X_MM = 125.0          # reference 'H' row


def _layout(cells: list[Cell], specs_order: list[str], k: float) -> list[list[tuple[Cell, int, int]]]:
    """Flow the cells into pages: per procedure a heading, then rows. Positions are px offsets in the labels area."""
    area_w = int(round((CONTENT_MM[0] - LABELS_X_MM) * k))
    area_h = int(round((CONTENT_MM[1] - LABELS_Y_MM) * k))
    gap = int(round(GAP_MM * k))
    head_h = int(round((HEADING_CAP_MM + 2.0) * k))
    pages: list[list] = [[]]
    y = 0
    for pid in specs_order:
        group = [c for c in cells if c.spec.proc == pid]
        if not group:
            continue
        first_row_h = max(c.h(k) for c in group[:1]) + gap
        if y + head_h + first_row_h > area_h and pages[-1]:
            pages.append([])
            y = 0
        pages[-1].append(("heading", pid, y))
        y += head_h
        x, row_h = 0, 0
        for c in group:
            if c.w > area_w:
                raise ValueError(f"label {c.spec.text!r} is wider than the page")
            if x and x + c.w > area_w:
                y += row_h + gap
                x, row_h = 0, 0
            if y + c.h(k) > area_h:
                pages.append([("heading", pid + " (cont.)", 0)])
                y, x, row_h = head_h, 0, 0
            pages[-1].append((c, x, y))
            x += c.w + gap
            row_h = max(row_h, c.h(k))
        y += row_h + gap
    return pages


def build(ids: list[str] | None = None, paper: str = "letter", dpi: int = 600, style: str = "sans",
          today: str | None = None) -> tuple[list[Page], dict]:
    """Lay out and check the sheet. Returns (pages, manifest). Raises ValueError if a size check fails."""
    if paper not in PAPERS:
        raise ValueError(f"paper must be one of {sorted(PAPERS)}")
    if dpi not in DPI_CHOICES:
        raise ValueError(f"dpi must be one of {DPI_CHOICES} (300 dpi moves a 2.0 mm cap by up to 4 %)")
    if style not in STYLES:
        raise ValueError(f"style must be one of {STYLES}")
    R = _render()
    procs = procedures(ids)
    specs = collect(ids)
    if not specs:
        raise ValueError("no object labels in the selected procedures")
    k = px_per_mm(dpi)
    cells = _cells(specs, dpi, style)
    layout = _layout(cells, [p.id for p in procs], k)
    meta = {"paper": paper, "dpi": dpi, "font": R.FONT_LABELS[style], "generated": today or dt.date.today().isoformat(),
            "procedures": [p.id for p in procs if any(s.proc == p.id for s in specs)]}
    sizes = sorted({s.char_mm for s in specs})
    pages, labels_out, href_out, rulers = [], [], [], []
    lw = max(2, int(round(CUT_LINE_MM * k)))
    dash, gapd = int(round(DASH_MM[0] * k)), int(round(DASH_MM[1] * k))
    for pno, items in enumerate(layout, 1):
        pg = Page(paper, dpi)
        _header(pg, pno, len(layout), meta, style)
        rulers.append({"page": pno, "h": draw_ruler(pg, RULER_X_MM, RULER_Y_MM, "h", style),
                       "v": draw_ruler(pg, VRULER_X_MM, VRULER_Y_MM, "v", style)})
        # reference 'H' at every cap height on the sheet (outside any cut line): a loupe / phone-photo target
        x_mm = HREF_X_MM
        for cm in sizes:
            m, ach = render_binary("H", cm, dpi, style, seed_key=f"H:{cm}")
            m = _crop(m)
            x, y = pg.px(x_mm, RULER_Y_MM)
            box = pg.blit(m, x, y)
            pg.text(f"H {cm:g} mm", x_mm, RULER_Y_MM + cm + 1.0, CAPTION_CAP_MM, style)
            meas = ink_rows(m) / k
            href_out.append({"page": pno, "char_mm": cm, "box_px": list(box), "achieved_px": round(ach, 3),
                             "measured_mm": round(meas, 4), "error_pct": round(100 * (meas / cm - 1), 3)})
            x_mm += max(cm * 0.9, 12.0) + 3.0
        ax, ay = pg.px(LABELS_X_MM, LABELS_Y_MM)
        for it in items:
            if it[0] == "heading":
                _, pid, y = it
                title = next((p.title for p in procs if p.id == pid.split(" ")[0]), "")
                pg.text(f"{pid}: {title}", LABELS_X_MM, LABELS_Y_MM + y / k, HEADING_CAP_MM, style)
                continue
            c, x, y = it
            box = pg.blit(c.mask, ax + x, ay + y)
            bx, by, bw, bh = box
            pg.dashed_box(bx, by, bx + bw, by + bh, lw, dash, gapd)
            cy = by + bh + lw + int(round(0.8 * k))
            for line in c.caption:
                pg.blit(line, bx, cy)
                cy += line.shape[0] + int(round(0.5 * k))
            meas = measure_label_cap_mm(pg.ink[by:by + bh, bx:bx + bw], c.spec.text, dpi, style)
            labels_out.append({
                "page": pno, "proc": c.spec.proc, "text": c.spec.text, "char_mm": c.spec.char_mm,
                "uses": [{"step": u.step, "role": u.role, "dist_mm": u.dist_mm} for u in c.spec.uses],
                "box_px": [bx, by, bw, bh], "cap_px_requested": round(c.spec.char_mm * k, 3),
                "achieved_px": round(c.achieved_px, 3), "ink_to_cap": round(ink_to_cap(c.spec.text, style), 5),
                "measured_cap_mm": round(meas, 4), "error_pct": round(100 * (meas / c.spec.char_mm - 1), 3)})
        pages.append(pg)
    bad = [(d["text"], d["error_pct"]) for d in labels_out if abs(d["error_pct"]) > 100 * TOLERANCE]
    bad += [(f"H {d['char_mm']}", d["error_pct"]) for d in href_out if abs(d["error_pct"]) > 100 * TOLERANCE]
    if bad:
        raise ValueError(f"cap height off by more than {100 * TOLERANCE:g} %: {bad}")
    manifest = {
        "what": "LoFi first-catch label sheet (critique c005 #3): a printed fixture, not a measurement",
        "generator": "build/lofi/firstcatch/labels.py", "code_sha256": code_sha256(),
        **meta, "style": style, "seed": SEED, "tolerance": TOLERANCE,
        "page_px": [pages[0].w, pages[0].h], "paper_mm": list(PAPERS[paper]), "content_mm": list(CONTENT_MM),
        "rulers": rulers, "ruler_band_mm": {"v": RULER_BAND_MM, "basis": "ASSUMED: replace with the printer's "
                                                                       "measured scale spread"},
        "reference_H": href_out, "labels": labels_out,
        "not_printed": "barcodes (object.barcode true: WL-1 2x qPCR Master Mix, WL-4 both salts); instrument "
                       "values (a real pipette or display is the fixture, never a printed card)",
    }
    return pages, manifest


def code_sha256() -> str:
    h = hashlib.sha256()
    for p in (Path(__file__).resolve(), ARGLASSES / "bench" / "render.py"):
        h.update(p.read_bytes())
    return h.hexdigest()


def write(pages: list[Page], manifest: dict, out: Path) -> list[Path]:
    """PDF (all pages, 1:1), one PNG per page, and the DRYRUN manifest. `out` must already be resolved."""
    from PIL import PngImagePlugin
    dpi = manifest["dpi"]
    ims = [p.image() for p in pages]
    note = "DRYRUN fixture: printed labels for the LoFi first-catch kit (build/lofi/firstcatch), not a measurement"
    pdf = out / f"{OUT_STEM}.pdf"
    ims[0].save(pdf, "PDF", resolution=float(dpi), save_all=True, append_images=ims[1:],
                title="LoFi first-catch labels", subject=note, creator="build/lofi/firstcatch/labels.py")
    files = [pdf]
    for i, im in enumerate(ims, 1):
        info = PngImagePlugin.PngInfo()
        info.add_text("Comment", note)
        png = out / f"{OUT_STEM}_p{i}.png"
        im.save(png, "PNG", dpi=(dpi, dpi), pnginfo=info)
        files.append(png)
    man = out / f"{OUT_STEM}.yaml"
    with LineWriter(man) as w:
        for ln in yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True, width=110).splitlines():
            w.line(ln)
    files.append(man)
    return files


def read_manifest(path) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    if text.startswith(DRYRUN + "\n"):
        text = text[len(DRYRUN) + 1:]
    return yaml.safe_load(text)


def pdf_media_boxes(path) -> list[list[float]]:
    """Every /MediaBox in the PDF, in points (1/72 in)."""
    data = Path(path).read_bytes()
    return [[float(v) for v in m.groups()] for m in
            re.finditer(rb"/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]", data)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT)")
    ap.add_argument("--procedure", action="append", help="procedure id (repeat); default: every LoFi procedure")
    ap.add_argument("--paper", choices=sorted(PAPERS), default="letter")
    ap.add_argument("--dpi", type=int, choices=DPI_CHOICES, default=600)
    ap.add_argument("--style", choices=STYLES, default="sans")
    a = ap.parse_args(argv)
    try:
        out = resolve_out(a.out)
    except OutDirError as e:
        print(f"labels: {e}", file=sys.stderr)
        return 2
    try:
        pages, man = build(a.procedure, a.paper, a.dpi, a.style)
    except ValueError as e:
        print(f"labels: {e}", file=sys.stderr)
        return 1
    files = write(pages, man, out)
    worst = max(abs(d["error_pct"]) for d in man["labels"])
    print(f"{len(man['labels'])} labels on {len(pages)} page(s), {a.paper}, {a.dpi} dpi; worst cap-height error "
          f"{worst:.2f} % (limit {100 * TOLERANCE:g} %)")
    print("wrote " + ", ".join(str(f) for f in files))
    print("Print at 100 % / Actual size, then check both 100 mm bars before cutting (rig.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
