"""OCR adapter for the live loop: PP-OCRv5 mobile (DB detector + recogniser) on onnxruntime, through bench/ppocr.py.

The models are the ones bench/ppocr.py pins (MODELS['ppocrv5_mobile']: the onnxocr 4.0.0 wheel's files, each
checked against a pinned sha256 before use). This module imports bench.ppocr and never copies a model file. If
onnxruntime or the pinned files are missing, PpOcrAdapter raises OcrUnavailable with bench's reason, and the tests
that need it skip. The design runs the same model family under ncnn (fp16) on the Pi (designs/lofi/params.yaml
latency.ocr_detect, the Qengineering PaddleOCR-Lite port); that ncnn process is the later speed path only and is not
built here: onnxruntime FP32 is what this adapter runs, on the Pi or a workstation.

Per pass (designs/lofi/params.yaml latency.ocr_recognize note; design.md section 6 step 4): the detector runs on the
768 x 768 window with the LoFi port's DB settings (bench/ppocr.py DET_POSTS['qengineering_1.6']); the recogniser
reads the boxes nearest the window centre first and stops after the first read that fits a step's label (the
caller's `stop`), at most `max_boxes` boxes. Each line comes back with its text, confidence (bench/ppocr.py
ctc_decode: the mean max probability of the kept CTC steps) and box (4 x 2 window pixels).

RecordedOcr replays OCR results stored as JSON ({"<frame file>": [{"text", "conf", "box"}, ...]}), for hosts without
the models; tests fall back to it.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np


class OcrUnavailable(RuntimeError):
    """onnxruntime or the pinned PP-OCR model files are missing on this host."""


@dataclass
class TextLine:
    text: str
    conf: float
    box: list = field(default_factory=list)   # 4 x 2 corner points in window pixels
    dist_px: float = 0.0                       # box centre to window centre

    def as_dict(self) -> dict:
        return asdict(self)


def _centre_dist(box: np.ndarray, shape) -> float:
    h, w = shape[:2]
    c = np.asarray(box, np.float32).reshape(-1, 2).mean(axis=0)
    return float(np.hypot(c[0] - w / 2.0, c[1] - h / 2.0))


def _pad32(bgr: np.ndarray) -> np.ndarray:
    """Pad to multiples of 32 on each side (the DB detector's stride), replicating the edge."""
    import cv2
    h, w = bgr.shape[:2]
    H, W = max(64, -(-h // 32) * 32), max(64, -(-w // 32) * 32)
    if (H, W) == (h, w):
        return bgr
    return cv2.copyMakeBorder(bgr, 0, H - h, 0, W - w, cv2.BORDER_REPLICATE)


def model_status(model: str = "ppocrv5_mobile") -> dict:
    """bench.ppocr.model_status, or {'available': False, 'reason'} when onnxruntime is not installed."""
    try:
        import onnxruntime  # noqa: F401
    except ImportError as e:
        return {"available": False, "reason": f"onnxruntime not installed ({e})"}
    from bench import ppocr
    if model not in ppocr.MODELS:
        return {"available": False, "reason": f"unknown model {model!r}; bench/ppocr.py has {sorted(ppocr.MODELS)}"}
    return ppocr.model_status(model)


class PpOcrAdapter:
    runtime = "onnxruntime"

    def __init__(self, model: str = "ppocrv5_mobile", det_post: str = "qengineering_1.6", max_boxes: int = 4,
                 min_conf: float = 0.0):
        st = model_status(model)
        if not st.get("available"):
            raise OcrUnavailable(f"PP-OCR model {model} unavailable: {st.get('reason')}")
        from bench import ppocr
        if det_post not in ppocr.DET_POSTS:
            raise ValueError(f"unknown det_post {det_post!r}; bench/ppocr.py DET_POSTS has {sorted(ppocr.DET_POSTS)}")
        self._ppocr = ppocr
        self.model, self.det_post_name = model, det_post
        self.post = {k: v for k, v in ppocr.DET_POSTS[det_post].items() if k != "src"}
        self.det = ppocr.Detector(model)
        self.rec = ppocr.Recognizer(model)
        self.max_boxes, self.min_conf = int(max_boxes), float(min_conf)
        self.name = f"{model}/{self.runtime}"
        self.files = {k: {"sha256": v["sha256"]} for k, v in st["files"].items()}

    def detect(self, bgr: np.ndarray) -> list[np.ndarray]:
        """DB boxes in the window, nearest the window centre first."""
        img = _pad32(bgr)
        boxes = self.det(img, post=self.post)
        h, w = bgr.shape[:2]
        boxes = [b for b in boxes if b.reshape(-1, 2).mean(axis=0)[0] < w and b.reshape(-1, 2).mean(axis=0)[1] < h]
        return sorted(boxes, key=lambda b: _centre_dist(b, bgr.shape))

    def read(self, frame, stop=None) -> list[TextLine]:
        bgr = frame.window
        if bgr.ndim == 2:
            import cv2
            bgr = cv2.cvtColor(bgr, cv2.COLOR_GRAY2BGR)
        out = []
        for b in self.detect(bgr)[: self.max_boxes]:
            text, conf = self.rec(self._ppocr.crop_box(bgr, b))
            line = TextLine(text=text, conf=float(conf), box=np.asarray(b, float).round(1).tolist(),
                            dist_px=round(_centre_dist(b, bgr.shape), 1))
            if text and line.conf >= self.min_conf:
                out.append(line)
                if stop is not None and stop(text):
                    break
        return out


class RecordedOcr:
    """OCR results replayed from JSON, keyed by the frame's file name (module docstring)."""
    runtime = "recorded"

    def __init__(self, path, max_boxes: int = 4, min_conf: float = 0.0):
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.path = str(path)
        self.meta = raw.pop("_meta", {}) if isinstance(raw, dict) else {}
        self.table = raw
        self.max_boxes, self.min_conf = int(max_boxes), float(min_conf)
        self.name = f"recorded:{Path(path).name}"

    def read(self, frame, stop=None) -> list[TextLine]:
        rows = sorted(self.table.get(frame.source, []), key=lambda r: r.get("dist_px", 0.0))
        out = []
        for r in rows[: self.max_boxes]:
            line = TextLine(text=str(r["text"]), conf=float(r.get("conf", 1.0)), box=r.get("box", []),
                            dist_px=float(r.get("dist_px", 0.0)))
            if line.text and line.conf >= self.min_conf:
                out.append(line)
                if stop is not None and stop(line.text):
                    break
        return out


def make_ocr(cfg: dict):
    """The configured OCR adapter: a recorded-OCR file if ocr.recorded is set, else PP-OCR (raises OcrUnavailable)."""
    o = cfg.get("ocr") or {}
    if o.get("recorded"):
        return RecordedOcr(o["recorded"], o.get("max_boxes", 4), o.get("min_conf", 0.0))
    return PpOcrAdapter(o.get("model", "ppocrv5_mobile"), o.get("det_post", "qengineering_1.6"),
                        o.get("max_boxes", 4), o.get("min_conf", 0.0))
