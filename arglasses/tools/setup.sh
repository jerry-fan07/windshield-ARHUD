#!/usr/bin/env bash
# Install what the program's scripts need. Idempotent; safe to re-run.
#   core (tests, scorer, simulator): numpy, PyYAML, pytest
#   analysis and plots:              scipy, matplotlib
#   CAD (build/):                    build123d
#   perception bench / runtime:      opencv-python-headless (QR, barcode, image ops), tesseract-ocr (OCR)
set -euo pipefail
python3 -m pip install -q "numpy>=2" "PyYAML>=6" "pytest>=8" scipy matplotlib build123d opencv-python-headless pillow
if ! command -v pdftotext >/dev/null 2>&1 && command -v apt-get >/dev/null 2>&1; then (apt-get install -y -q poppler-utils || (apt-get update -q && apt-get install -y -q poppler-utils)) >/dev/null 2>&1 || echo "pdftotext not installed"; fi
if ! command -v tesseract >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    (apt-get update -q && apt-get install -y -q tesseract-ocr tesseract-ocr-eng) || echo "tesseract not installed: OCR bench items will skip"
  else
    echo "no apt-get: install tesseract-ocr yourself for the OCR bench"
  fi
fi
python3 -c "import numpy, yaml, scipy, matplotlib, cv2; print('python deps ok')"
command -v tesseract >/dev/null && tesseract --version 2>&1 | head -1 || true
