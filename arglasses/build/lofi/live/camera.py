"""Head-camera capture for the live loop: a Camera protocol, Picamera2 on the Pi 5, recorded frames for tests.

Geometry (designs/lofi/params.yaml latency.fast.crop_localise; designs/lofi/design.md section 2a):
- the sensor frame is 4608 x 2592 px (data/sensing-compute-power.yaml#rpi-camera-module-3.res_h_px, res_v_px);
- the OCR window is a fixed 768 x 768 px slice whose centre sits 115 px below the frame centre: rows 1027-1795,
  columns 1920-2688 (WINDOW). A numpy basic slice, no copy until the loop keeps it;
- the cloud step and zone checks get the full frame downscaled to 1000 x 563 px (`small`), the count and detail
  checks a sensor-resolution crop of at most 1000 x 1000 px (`crop`). Where that crop sits is not in the design:
  ASSUMED centred on the OCR window (rows 911-1911, columns 1804-2804), replace with the M21 aim check.

Picamera2Backend (Raspberry Pi 5, Camera Module 3). Still on cue: a still configuration at full resolution, RGB888
(BGR byte order, the order OpenCV and bench/ppocr.py take), two buffers (designs/lofi/params.yaml RAM note) and
queue=False, so a capture request returns a frame exposed after the request; the exposure is capped at 4 ms
(designs/lofi/params.yaml camera.exposure_ms). capture_request(wait=timeout, flush=True) raises TimeoutError when no
frame arrives in time (Picamera2's documented wait behaviour, scout 1, 2026-12-05), which this module turns into
CameraTimeout; the loop then reports the camera down and, after camera.max_timeouts in a row, restarts it
(lofi_health.CameraRestart when present). picamera2 is imported only when the backend opens, so the package imports
on any host. ScalerCrop is not used: the window is cut from the full still, so the cloud checks can still get the
full frame (an open question for M21: whether a smaller sensor mode would cut capture time).

RecordedBackend reads a directory holding frames.jsonl (an optional DRYRUN first line, then one JSON object per
frame: {"t": engine seconds, "file": image path relative to the directory, "t_cap": optional}) and the images. A
full-resolution image is cut like a live still; a smaller image (e.g. a 768 x 768 window) is used as the window and,
for the cloud checks, as both the small frame and the crop.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import cv2
import numpy as np

SENSOR_W, SENSOR_H = 4608, 2592     # data/sensing-compute-power.yaml#rpi-camera-module-3.res_h_px, res_v_px
WINDOW_PX = 768                     # designs/lofi/params.yaml latency.fast.crop_localise (B-57(5) window)
WINDOW_DY_PX = 115                  # same source: window centre 115 px below the frame centre
CROP_MAX_PX = 1000                  # designs/lofi/design.md section 2a: crop at most 1000 x 1000
SMALL_PX = (1000, 563)              # designs/lofi/design.md section 2a: full frame downscaled to 1000 x 563


def window_box(w: int = SENSOR_W, h: int = SENSOR_H, size: int = WINDOW_PX, dy: int = WINDOW_DY_PX):
    """(x0, y0, x1, y1) of the OCR window in a w x h frame."""
    cx, cy = w // 2, h // 2 + dy
    x0, y0 = cx - size // 2, cy - size // 2
    return x0, y0, x0 + size, y0 + size


def crop_box(w: int = SENSOR_W, h: int = SENSOR_H, size: int = CROP_MAX_PX):
    """(x0, y0, x1, y1) of the cloud crop: `size` square centred on the OCR window (ASSUMED), kept inside the frame."""
    wx0, wy0, wx1, wy1 = window_box(w, h)
    cx, cy = (wx0 + wx1) // 2, (wy0 + wy1) // 2
    s = min(size, w, h)
    x0 = min(max(cx - s // 2, 0), w - s)
    y0 = min(max(cy - s // 2, 0), h - s)
    return x0, y0, x0 + s, y0 + s


WINDOW = window_box()   # (1920, 1027, 2688, 1795)
CROP = crop_box()       # (1804, 911, 2804, 1911)


class CameraTimeout(RuntimeError):
    """No frame arrived within the capture timeout."""


class CameraUnavailable(RuntimeError):
    """No camera (or no picamera2) on this host."""


@dataclass
class Frame:
    t: float                         # engine time the frame is handled at
    window: np.ndarray               # the OCR window (BGR)
    small: np.ndarray                # step / zone image (BGR)
    crop: np.ndarray                 # count / detail image (BGR)
    t_cap: float | None = None       # engine time of the exposure (the capture request, flush=True)
    source: str = ""                 # file name or 'picamera2'
    meta: dict = field(default_factory=dict)


def cut(full: np.ndarray, t: float, t_cap: float | None, source: str, meta: dict | None = None) -> Frame:
    """Window, small frame and crop from a full-resolution BGR frame (copies, so the buffer can be released)."""
    h, w = full.shape[:2]
    meta = dict(meta or {})
    if (w, h) == (SENSOR_W, SENSOR_H):
        x0, y0, x1, y1 = WINDOW
        cx0, cy0, cx1, cy1 = CROP
        window = np.ascontiguousarray(full[y0:y1, x0:x1])
        crop = np.ascontiguousarray(full[cy0:cy1, cx0:cx1])
        small = cv2.resize(full, SMALL_PX, interpolation=cv2.INTER_AREA)
        meta["geometry"] = "sensor"
    else:  # a window-sized image (recorded fixtures): the window is the whole image
        window = np.ascontiguousarray(full)
        small = crop = window
        meta["geometry"] = f"window-only {w}x{h}"
    return Frame(t=t, window=window, small=small, crop=crop, t_cap=t_cap, source=source, meta=meta)


class Camera(Protocol):
    name: str
    live: bool

    def open(self) -> None: ...
    def capture(self) -> Frame | None: ...   # None: no more frames (recorded); raises CameraTimeout
    def close(self) -> None: ...


# ------------------------------------------------------------------------------------------------- recorded
def read_frames_index(directory) -> list[dict]:
    d = Path(directory)
    idx = d / "frames.jsonl"
    if not idx.is_file():
        raise FileNotFoundError(f"{idx} not found (RecordedBackend reads a frames.jsonl index)")
    rows = []
    for ln in idx.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s or s == "DRYRUN" or s.startswith("#"):
            continue
        r = json.loads(s)
        if "t" not in r or "file" not in r:
            raise ValueError(f"{idx}: each frame needs 't' and 'file': {s}")
        rows.append(r)
    ts = [float(r["t"]) for r in rows]
    if ts != sorted(ts):
        raise ValueError(f"{idx}: frame times must not decrease")
    return rows


class RecordedBackend:
    """Frames from a directory (module docstring). capture() returns them in order, then None."""
    name = "recorded"
    live = False

    def __init__(self, directory):
        self.dir = Path(directory)
        self.rows = read_frames_index(self.dir)
        self.i = 0
        self._cache: dict[str, np.ndarray] = {}

    def open(self) -> None:
        self.i = 0

    def _image(self, name: str) -> np.ndarray:
        if name not in self._cache:
            img = cv2.imread(str(self.dir / name), cv2.IMREAD_COLOR)
            if img is None:
                raise FileNotFoundError(f"{self.dir / name}: unreadable image")
            self._cache[name] = img
        return self._cache[name]

    def peek_t(self) -> float | None:
        return float(self.rows[self.i]["t"]) if self.i < len(self.rows) else None

    def capture(self) -> Frame | None:
        if self.i >= len(self.rows):
            return None
        r = self.rows[self.i]
        self.i += 1
        t = float(r["t"])
        tc = r.get("t_cap")
        return cut(self._image(str(r["file"])), t, float(tc) if tc is not None else t, str(r["file"]),
                   r.get("meta"))

    def close(self) -> None:
        self._cache.clear()

    # CameraRestart hooks: a recorded camera never stalls
    def stop(self) -> None: ...
    def start(self) -> None: ...
    def flush(self) -> None: ...
    def probe(self) -> bool:
        return True


# ------------------------------------------------------------------------------------------------- picamera2
class Picamera2Backend:
    """Still-on-cue capture on the Pi (module docstring). `module` replaces the picamera2 package in tests."""
    name = "picamera2"
    live = True

    def __init__(self, clock, capture_timeout_s: float = 1.5, exposure_us: int = 4000, buffer_count: int = 2,
                 module=None, camera_num: int = 0):
        self.clock = clock
        self.capture_timeout_s = float(capture_timeout_s)
        self.exposure_us = int(exposure_us)
        self.buffer_count = int(buffer_count)
        self.camera_num = camera_num
        self._mod = module
        self.cam = None
        self.captures = 0
        self.timeouts = 0

    def _module(self):
        if self._mod is None:
            try:
                import picamera2  # lazy: only a live run on the Pi needs it
            except ImportError as e:
                raise CameraUnavailable(f"picamera2 not installed ({e})") from e
            self._mod = picamera2
        return self._mod

    def open(self) -> None:
        pc = self._module()
        info = pc.Picamera2.global_camera_info()
        if not info:
            raise CameraUnavailable("no camera attached (Picamera2.global_camera_info() is empty)")
        cam = pc.Picamera2(self.camera_num)
        conf = cam.create_still_configuration(main={"size": (SENSOR_W, SENSOR_H), "format": "RGB888"},
                                              buffer_count=self.buffer_count, queue=False,
                                              controls={"ExposureTime": self.exposure_us})
        cam.configure(conf)
        cam.start()
        self.cam = cam

    def capture(self) -> Frame:
        if self.cam is None:
            raise CameraUnavailable("camera not open")
        pc = self._module()
        t_req = float(self.clock())
        try:
            req = self.cam.capture_request(wait=self.capture_timeout_s, flush=True)
        except TimeoutError as e:
            self.timeouts += 1
            try:
                self.cam.cancel_all_and_flush()
            except Exception:  # noqa: BLE001 - the restart path flushes again
                pass
            raise CameraTimeout(f"no frame within {self.capture_timeout_s:g} s") from e
        try:
            meta = dict(req.get_metadata() or {})
            with pc.MappedArray(req, "main") as m:
                frame = cut(m.array, float(self.clock()), t_req, "picamera2",
                            {k: meta[k] for k in ("ExposureTime", "AnalogueGain", "SensorTimestamp", "FrameDuration")
                             if k in meta})
        finally:
            req.release()
        self.captures += 1
        return frame

    # CameraRestart hooks (lofi_health.CameraRestart: stop, start, probe, flush, close, reopen)
    def flush(self) -> None:
        if self.cam is not None:
            self.cam.cancel_all_and_flush()

    def stop(self) -> None:
        if self.cam is not None:
            self.cam.stop()

    def start(self) -> None:
        if self.cam is not None:
            self.cam.start()

    def probe(self) -> bool:
        try:
            self.capture()
            return True
        except CameraTimeout:
            return False

    def close(self) -> None:
        if self.cam is not None:
            try:
                self.cam.close()
            finally:
                self.cam = None

    def reopen(self) -> None:
        self.close()
        self.open()


def make_camera(cfg: dict, clock, module=None):
    c = cfg.get("camera") or {}
    if c.get("backend") == "recorded":
        if not c.get("frames"):
            raise ValueError("camera.backend recorded needs camera.frames (a directory with frames.jsonl)")
        return RecordedBackend(c["frames"])
    if c.get("backend") == "picamera2":
        return Picamera2Backend(clock, c.get("capture_timeout_s", 1.5), c.get("exposure_us", 4000),
                                c.get("buffer_count", 2), module=module)
    raise ValueError(f"unknown camera.backend {c.get('backend')!r}; picamera2 or recorded")
