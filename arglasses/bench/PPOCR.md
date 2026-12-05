# PP-OCR bench: the designs' OCR family on the procedures' labels, lookalikes and values

Cycle 3, side-lane item `ppocr-procedure-strings-bench` (backlog B-64 part; feeds B-29;
`cycles/c003/side_items.json`). The silent-confirm bench (`bench/LOOKALIKE.md`) measured the four label matchers and
the two value parsers with **Tesseract 5.3.4**. Both designs read text with **PaddleOCR**, not Tesseract:

* LoFi runs PP-OCRv5 mobile det + rec under ncnn on the Pi 5 (`designs/lofi/params.yaml` latency.ocr_detect, from
  the Qengineering PaddleOCR-Lite-Document README).
* HiFi's OCR time cites PP-OCRv6 tiny (`designs/hifi/params.yaml` latency.ocr,
  `data/procedural-error-detection-ai.yaml#pp-ocrv6.s_per_image_a100_tiny`).

This note reruns the same cells, with the same seeds, through three PP-OCR model families, and applies the same four
matchers and two parsers to the reads.

__RESULTS__

## Method

### Models (all from PyPI wheels; nothing is downloaded at run time)

| key | what runs | wheel | provenance of the files | role |
|---|---|---|---|---|
| `ppocrv4_mobile` | PP-OCRv4 mobile det + rec (`ch_PP-OCRv4_det_infer.onnx`, `ch_PP-OCRv4_rec_infer.onnx`) | rapidocr-onnxruntime 1.4.4 (14,915,192 B, sha256 `971d7d5f...2cbf`) | RapidAI's ONNX conversion; sha256 equal to RapidAI's registry entries ch_PP-OCRv4_det_mobile / rec_mobile (cycle-3 scout 1). Mixed Chinese/English dictionary (ppocr_keys_v1, 6,623 entries) embedded in the rec file | **proxy**: neither design runs v4 |
| `ppocrv5_mobile` | PP-OCRv5 mobile det + rec (`models/ppocrv5/{det,rec}`) | onnxocr 4.0.0 (75,163,439 B, sha256 `71c570a3...845b`) | RapidAI's conversion (sha256 equal to RapidAI's ch_PP-OCRv5_det_mobile / rec_mobile); **not** byte-identical to PaddlePaddle's own PP-OCRv5_mobile_rec_onnx, numeric equivalence unchecked (scout 1). Dictionary ppocrv5_dict (18,383 entries) embedded | the LoFi family (LoFi runs it under ncnn) |
| `ppocrv6_tiny` | PP-OCRv6 tiny det + rec (`models/ppocrv6/tiny/{det,rec}`) | onnxocr 4.0.0 | byte-identical (sha256) to PaddlePaddle's official Hugging Face repos PP-OCRv6_tiny_det_onnx (`193bab7a...19f8`) and PP-OCRv6_tiny_rec_onnx (`9ef676d6...63e6`), read through the Hugging Face API on 2026-12-05. Dictionary (6,904 entries) from the model's own `inference.yml` | the model HiFi's params cite (HiFi runs TensorRT FP16 on the Orin NX) |

`bench/ppocr.py` `MODELS` pins the sha256 of every file it runs; a different file makes that model unavailable.
rapidocr-onnxruntime 1.4.4 declares Requires-Python < 3.13. On the program's Python 3.13.18 it was installed with
`pip install --no-deps --ignore-requires-python rapidocr-onnxruntime==1.4.4` (`bench/requirements.txt` says how);
only its model files are used. The `paddleocr` package was not used: its models download at run time from hosts the
sandbox refuses (scout 1).

**v4 is a proxy.** Every result is labelled with the model that produced it. The vendor's own tables put v4 mobile
behind v5 mobile on printed English (line accuracy 0.6598 against 0.8753) and confusable characters (0.4599 against
0.5570), but ahead on its "general scenario" set (0.8106 against 0.7703)
(https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md, via scout
2). No vendor table gives accuracy against character height or for mixed-case Latin strings, so this bench is the
first such measurement in the program.

### Pipelines

* **`system`** (the headline, what the designs run). The rendered label is centred on a paper-grey canvas padded to
  at least 64 px and to a multiple of 32, so the detector sees it at its native pixel size, as a label inside a
  camera frame (LoFi runs its detector on crops of at most 768 x 768 px of the full frame,
  `designs/lofi/params.yaml` items note). Detection: the family's DB model, ImageNet mean / std, the DB post-process
  with the PaddleX OCR pipeline settings (thresh 0.3, box_thresh 0.6, unclip_ratio 1.5, no dilation, `fast` score;
  https://raw.githubusercontent.com/PaddlePaddle/PaddleX/develop/paddlex/configs/pipelines/OCR.yaml, read
  2026-12-05; its limit_side_len 64 / limit_type min resize is the identity on the padded canvas). Each box is cropped
  with PaddleOCR's `get_rotate_crop_image` and recognised; boxes are read top-to-bottom, left-to-right and joined
  with a space. No text-line orientation classifier and no score threshold (PaddleX `score_thresh: 0.0`).
* **`rec_crop`** (a paired comparison and a crop-margin check). Recognition only, on exactly the image Tesseract read
  in `bench/lookalike.py`: the render with a white margin of max(h, 6) px on every side. Clean label cells at the LoFi
  size only (the run's time budget).
* **Recognition** is PaddleOCR's `predict_rec` for one crop: BGR, height 48, width ceil(48 w / h) and at least 320,
  zero padding on the right, (x / 255 - 0.5) / 0.5, greedy CTC with `['blank'] + dictionary + [' ']`. Every crop is
  run alone (batch 1), so no read depends on a batch neighbour. `bench/tests/test_ppocr.py` checks that this gives
  the same text and confidence as the wheel's own `rapidocr_onnxruntime` `TextRecognizer`.
* onnxruntime 1.29.0, CPU execution provider, FP32, one intra-op thread per worker process.

### Cells and seeds

* **Labels.** The 17 procedure pairs of `bench/lookalike.py` `label_pairs()` (every step with `object.lookalike` in
  `assistant/procedures/*.yaml`) plus its derived `AN3-5A` / `AN3-4A` variant (excluded from every pool). Both
  strings of each pair, at the LoFi design size, the HiFi design size (`design_px`, i.e. `calc.metrics.char_px`) and
  the 1920 px stream size (`stream_px`), in DejaVu Sans and DejaVu Sans Mono, clean and with Gaussian defocus
  sigma 1.0 px (`defocus1`, one of the bench's three degradations).
* **Values.** The 15 `value_cases()`, expected and wrong display strings, at the same three sizes, in each display's
  primary style only (counter and OLED as DejaVu Sans digits, LCDs as the bench's drawn seven-segment), clean. The
  degrade setting was dropped for values, and the second style was not rendered, to keep n >= 200 per cell inside one
  session (the item spec's order of cuts).
* **Sizes are pinned to the Tesseract run.** Every label and value is rendered at the pixel heights stored in
  `bench/results/lookalike.json` (cycle-2 cameras: LoFi Camera Module 3, 4608 px over 66 deg; HiFi Arducam IMX519,
  4656 px over 66 deg; the 1920 px stream), e.g. 20.0 / 20.21 / 7.39 px for a 2 mm label at 400 mm. A concurrent
  cycle-3 item moved `designs/hifi/params.yaml` to the OAK-FFC IMX378 (4056 px over 69 deg) during this run, which
  `bench/lookalike.py` `design_px` / `stream_px` now turn into 16.84 px (HiFi) and 6.98 px (HiFi stream) for the same
  label; `ppocr.json` meta keeps both (`tesseract_cameras`, `live_params_cameras_at_analysis`). The HiFi column here
  is therefore the cycle-2 HiFi camera, not rev 2.
* **n = 201 renders per cell** (67 triplets). Every render is seeded by `bench/lookalike.py` `sample_rng` (BASE_SEED
  20261207 and the cell key). The clean cells and the `defocus1` cells at the LoFi and stream sizes are therefore the
  very images `bench/results/lookalike.json` was read from: the Tesseract comparison is paired.
* **Order and coverage.** Jobs ran in this order, so that a run cut short by the time budget keeps the headline: every
  short-code cell (S1 / S2 / S3, all fonts, sizes and both conditions), clean DejaVu Sans labels at the design sizes,
  then at the stream size, the values, clean Sans Mono labels, defocused labels at the LoFi and stream sizes, then at
  the HiFi size. A (pair, size, font, condition) cell enters the analysis only when every model read all 201 renders
  of both strings, and the Tesseract columns are pooled over exactly the same cells (`labels.coverage` and
  `values.coverage` in the JSON; incomplete cells are listed in `labels.dropped_incomplete`).

### Matching

Every PP-OCR read is first Unicode NFKC-normalised (the v4 dictionary emits U+3000 and full-width forms; scout 1).
Labels are then judged by `bench/lookalike.py` `match()` unchanged, against the **expected** label:

| matcher | accepts a non-empty read when |
|---|---|
| `exact` | it equals the expected label after removing whitespace (case-sensitive) |
| `norm` | normalise(read) == normalise(expected): casefold, O = 0, I = l = 1, alphanumerics only |
| `lev1` | Levenshtein(normalise(read), normalise(expected)) <= 1 |
| `aware` | `lev1`, and strictly closer to the expected label than to the step's lookalike |

Outcomes per cell and matcher, each with n and a Wilson 95 % interval: **silent confirm** = the lookalike shown, a
non-empty read accepted as the expected label; **false alarm** = the expected label shown, a non-empty read rejected;
**any-wrong** = a non-empty read that is not the shown string (whitespace removed, case-sensitive), the simulator's
`misread_base` quantity; **no read** = an empty read. Values use `bench/lookalike.py` `parse()` (`strict`, `fit`) and
its value outcomes unchanged.

The Tesseract columns are recomputed from `bench/results/lookalike.json` by the same pooling code; the test
`test_tesseract_side_by_side_reproduces_the_cycle_2_headline` checks that it gives the cycle-2 figure (899 / 1,608 =
55.9 % [53.5, 58.3]).

## Caveats

* **Synthetic, single line, ideal optics.** Flat DejaVu renders with 2 DN noise; no real label fonts, handwriting
  (real `S1` / `S2` tubes are often hand-labelled), curvature, glare or motion. Not a measurement of a head camera.
* **Runtime numerics.** onnxruntime FP32 on an x86 CPU. LoFi runs v5 mobile under ncnn on a Pi 5 and HiFi runs v6
  under TensorRT FP16 on an Orin NX; how far their reads differ on small text is not published (scout 1).
* **v5 mobile is RapidAI's conversion**, not PaddlePaddle's own ONNX export; equivalence is unchecked.
* **The detector sees a padded single label.** A real frame has other text and clutter near the label, which can
  merge or split boxes; the crop the recogniser gets is the variable that matters most here (finding on crops).
* **Design sizes are optimistic.** `calc.metrics.char_px` uses average pixels per degree, 1.13x the image-centre
  pixels at 66 deg (`bench/README.md`).
* **Frame independence is the renderer's.** Renders of one cell differ only in sub-pixel phase and noise; real
  consecutive frames share pose, blur and focus. The per-cell 2-of-3 figures in the JSON are an upper bound on
  independence (as in `bench/LOOKALIKE.md` finding 4).
* **No orientation classifier.** The PaddleX pipeline enables a text-line orientation classifier by default; a 180
  degree flip of a short code by that classifier is not modelled.

## How to run

```
cd arglasses
python3 -m pip install -r bench/requirements.txt       # plus, on Python >= 3.13, the rapidocr-onnxruntime line's comment
python3 -m pytest -q bench/tests/test_ppocr.py         # the model tests skip without the wheels
python3 -m bench.ppocr                                 # full run -> bench/results/ppocr/{ppocr.json, raw.csv.gz}
python3 -m bench.ppocr --quick                         # smoke run (n 6, 3 pairs, 2 value cases), temp dir, ~25 s
python3 -m bench.ppocr --analyse-only                  # re-analyse raw.csv.gz (seconds)
python3 -m bench.ppocr --report                        # the tables below, from ppocr.json
python3 -m bench.ppocr --checkpoint FILE               # append finished jobs to FILE; a rerun skips them
python3 -m bench.ppocr --checkpoint FILE --checkpoint-only   # finalise from FILE without running more jobs
```

## Tables

Generated by `python3 -m bench.ppocr --report` from `bench/results/ppocr/ppocr.json`.

__TABLES__
