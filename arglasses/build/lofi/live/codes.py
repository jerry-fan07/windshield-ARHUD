"""2D-code and barcode reads for the live loop, with zxing-cpp (the decoder bench/decode.py decode_zxing uses).

The window is read in grey for the formats the perception bench renders (bench/render.py SYMBOLOGIES: QR, DataMatrix,
Code 128). A decoded string becomes Read('label', {'text': ...}, channel 'barcode') in the loop: the attributor
treats it like any label string (assistant/live/attribute.py Read docstring: "a label or 2D-code string"). zxing-cpp
is imported when a CodeReader is built; without it the loop runs without code reads and logs why.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


class CodesUnavailable(RuntimeError):
    """zxing-cpp is not installed."""


@dataclass
class Code:
    text: str
    format: str
    position: str = ""
    valid: bool = True

    def as_dict(self) -> dict:
        return asdict(self)


class CodeReader:
    def __init__(self, formats=("QRCode", "DataMatrix", "Code128")):
        try:
            import zxingcpp
        except ImportError as e:
            raise CodesUnavailable(f"zxing-cpp not installed ({e})") from e
        self._z = zxingcpp
        bad = [f for f in formats if not hasattr(zxingcpp.BarcodeFormat, f)]
        if bad:
            raise ValueError(f"unknown zxing-cpp formats {bad}")
        self.format_names = list(formats)
        self.formats = [getattr(zxingcpp.BarcodeFormat, f) for f in formats]

    def read(self, img: np.ndarray) -> list[Code]:
        if img.ndim == 3:
            import cv2
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        res = self._z.read_barcodes(np.ascontiguousarray(img), formats=self.formats)
        return [Code(text=r.text, format=getattr(r.format, "name", str(r.format)), position=str(r.position),
                     valid=bool(getattr(r, "valid", True))) for r in res if r.text]
