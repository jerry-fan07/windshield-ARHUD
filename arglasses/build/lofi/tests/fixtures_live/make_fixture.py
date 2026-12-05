#!/usr/bin/env python3
"""Generate the WL-2 live-loop fixture in this directory (build/lofi/tests/fixtures_live/).

    cd arglasses && python3 build/lofi/tests/fixtures_live/make_fixture.py          # images, frames, inputs
    cd arglasses && python3 build/lofi/tests/fixtures_live/make_fixture.py --ocr    # also ocr_recorded.json

What it makes (a synthetic dry-run fixture, not a measurement):
- bench.png, stock10.png, s1.png: 768 x 768 OCR windows (the B-57(5) window size, designs/lofi/params.yaml
  latency.fast.crop_localise) of a flat grey bench (BENCH_DN, ASSUMED) with, on the last two, a paper label rendered
  by bench/render.py render_text (DejaVu Sans, paper 225 DN, ink 30 DN, no noise) centred in the window:
  - stock10.png: 'Stock 10 mg/mL' (WL-2 step t1's listed lookalike, assistant/procedures/wl2_dilution.yaml) at a
    20 px cap height, with 'LOT A7Q2' below it at 14 px. 20 px is a 2 mm character at 400 mm, t1's char_mm and dist_mm
    (designs/lofi/params.yaml camera.exposure_ms note: a 2 mm character at 40 cm is 20 px);
  - s1.png: 'S1' (step t2's label, char_mm 3.0) at 30 px.
- frames.jsonl: one frame per second from t = 1 to 34 s; the wrong stock label at t = 10 and 11 s, S1 at t = 30 and
  31 s, the bare bench otherwise (DRYRUN first line).
- inputs.jsonl: voice 'next' at 8 s (label_tubes -> t1) and at 14 s (t1 -> mix1).
- ocr_recorded.json (--ocr): what PP-OCRv5 mobile on onnxruntime (live/ocr.py PpOcrAdapter, bench/ppocr.py models)
  read in each image, for hosts without the model files.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
LOFI = HERE.parents[1]
ARGLASSES = LOFI.parents[1]
for _p in (str(ARGLASSES), str(LOFI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from bench import render as R  # noqa: E402

SIZE = 768
BENCH_DN = 110  # ASSUMED: a mid-grey bench top under the label; replace with M21 frames
SEED = 7
STOCK = [("Stock 10 mg/mL", 20.0), ("LOT A7Q2", 14.0)]
S1 = [("S1", 30.0)]
FRAMES = ([(float(t), "bench.png") for t in range(1, 10)] + [(10.0, "stock10.png"), (11.0, "stock10.png")]
          + [(float(t), "bench.png") for t in range(12, 30)] + [(30.0, "s1.png"), (31.0, "s1.png")]
          + [(float(t), "bench.png") for t in range(32, 35)])
INPUTS = [{"t": 8.0, "voice": "next"}, {"t": 14.0, "voice": "next"}]


def card(lines, rng) -> np.ndarray:
    """The label: each line rendered clean, stacked on paper grey, the first line's centre at the card centre row."""
    imgs = [R.render_text(text, cap, rng, "sans", R.Degrade(noise_dn=0.0))[0] for text, cap in lines]
    w = max(i.shape[1] for i in imgs)
    h = sum(i.shape[0] for i in imgs)
    out = np.full((h, w), R.PAPER_DN, np.uint8)
    y = 0
    for i in imgs:
        x = (w - i.shape[1]) // 2
        out[y:y + i.shape[0], x:x + i.shape[1]] = i
        y += i.shape[0]
    return out, imgs[0].shape[0]


def window(lines, rng) -> np.ndarray:
    img = np.full((SIZE, SIZE), BENCH_DN, np.uint8)
    if lines:
        c, first_h = card(lines, rng)
        y0 = SIZE // 2 - first_h // 2
        x0 = (SIZE - c.shape[1]) // 2
        img[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] = c
    return img


def write_images(rng) -> None:
    for name, lines in (("bench.png", []), ("stock10.png", STOCK), ("s1.png", S1)):
        cv2.imwrite(str(HERE / name), window(lines, rng), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def write_index() -> None:
    with (HERE / "frames.jsonl").open("w", encoding="utf-8") as f:
        f.write("DRYRUN\n")
        for t, name in FRAMES:
            f.write(json.dumps({"t": t, "file": name}) + "\n")
    with (HERE / "inputs.jsonl").open("w", encoding="utf-8") as f:
        f.write("DRYRUN\n")
        for it in INPUTS:
            f.write(json.dumps(it) + "\n")


def write_ocr() -> None:
    from live.camera import RecordedBackend
    from live.ocr import PpOcrAdapter
    ocr = PpOcrAdapter(max_boxes=8)
    cam = RecordedBackend(HERE)
    table: dict = {"_meta": {"note": "DRYRUN fixture: PP-OCR reads of the synthetic frames, not a measurement",
                             "adapter": ocr.name, "det_post": ocr.det_post_name, "files": ocr.files,
                             "generated": dt.date.today().isoformat(), "by": "make_fixture.py --ocr"}}
    while True:
        fr = cam.capture()
        if fr is None:
            break
        if fr.source in table:
            continue
        table[fr.source] = [ln.as_dict() for ln in ocr.read(fr)]
    (HERE / "ocr_recorded.json").write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ocr", action="store_true", help="also record the PP-OCR reads (needs the model files)")
    a = ap.parse_args(argv)
    write_images(np.random.default_rng(SEED))
    write_index()
    if a.ocr:
        write_ocr()
    print(f"wrote the fixture in {HERE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
