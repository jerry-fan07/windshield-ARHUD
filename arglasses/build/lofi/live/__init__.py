"""LoFi live catch loop (critique c005 #1, B-11 re-scoped): camera -> OCR / 2D codes / cloud checks -> untagged
reads -> assistant.live.AttributedSource -> engine -> cue render -> G2 gateway.

    python3 build/lofi/runtime/lofi_runtime.py --live --config build/lofi/live/config.example.yaml --out DIR

Modules: camera.py (Picamera2 and recorded frames), ocr.py (PP-OCRv5 mobile on onnxruntime through bench/ppocr.py),
codes.py (zxing-cpp), claude_client.py (the cloud checks), egress.py (the default-deny gate every off-site sender goes
through), config.py (the run config), loop.py (the wiring). Import it as `live` with build/lofi on sys.path; importing
it puts the program root (for assistant/, bench/, calc/) and build/lofi/runtime (the lofi_* modules) on sys.path.
"""
from __future__ import annotations

import sys
from pathlib import Path

LIVE = Path(__file__).resolve().parent          # build/lofi/live
LOFI = LIVE.parent                              # build/lofi
RUNTIME = LOFI / "runtime"
ARGLASSES = LOFI.parents[1]                     # build/lofi -> build -> arglasses

for _p in (str(ARGLASSES), str(RUNTIME)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
