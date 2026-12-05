"""Tests for the PP-OCR bench (bench/ppocr.py).

The pure tests (CTC decode, pre-processing, DB boxes, text normalisation, cell lists, analysis) run everywhere. The
model tests need onnxruntime and the PP-OCR wheels pinned in bench/requirements.txt; without them they skip (pytest
importorskip / a skip naming the missing package).
"""
import math

import pytest

np = pytest.importorskip("numpy")
cv2 = pytest.importorskip("cv2")

from bench import decode as D  # noqa: E402
from bench import lookalike as LA  # noqa: E402
from bench import ppocr as P  # noqa: E402
from bench import render as R  # noqa: E402


# ------------------------------------------------------------------------------------------- pure
def test_ctc_decode_collapses_repeats_and_drops_blank():
    chars = ["blank", "S", "1", " "]
    seq = [1, 1, 0, 2, 2, 0, 0, 2, 3]          # S S _ 1 1 _ _ 1 ' '
    probs = np.full((len(seq), len(chars)), 0.01, np.float32)
    for t, k in enumerate(seq):
        probs[t, k] = 0.9
    text, conf = P.ctc_decode(probs, chars)
    assert text == "S11 "
    assert conf == pytest.approx(0.9)
    assert P.ctc_decode(np.eye(4, dtype=np.float32)[[0, 0]], chars) == ("", 0.0)


def test_rec_input_matches_paddleocr_resize_norm():
    img = np.full((30, 60, 3), 255, np.uint8)
    x = P.rec_input(img)
    assert x.shape == (1, 3, 48, 320)                       # width floor of 320 for a 2:1 crop
    assert np.allclose(x[0, :, :, :96], 1.0)                # ceil(48 * 60 / 30) = 96 px of white -> +1
    assert np.allclose(x[0, :, :, 96:], 0.0)                # zero padding on the right
    assert P.rec_input(np.zeros((30, 300, 3), np.uint8)).shape == (1, 3, 48, 480)


def test_det_canvas_keeps_native_pixels():
    g = (np.arange(35 * 41) % 251).astype(np.uint8).reshape(35, 41)
    c = P.det_canvas(g)
    assert c.shape == (64, 64)
    assert c.shape[0] % 32 == 0 and c.shape[1] % 32 == 0
    y, x = (64 - 35) // 2, (64 - 41) // 2
    assert np.array_equal(c[y:y + 35, x:x + 41], g)
    assert c[0, 0] == R.PAPER_DN
    assert P.det_canvas(np.zeros((70, 130), np.uint8)).shape == (96, 160)


def test_db_boxes_find_and_expand_one_line():
    pytest.importorskip("pyclipper")
    pytest.importorskip("shapely")
    prob = np.zeros((64, 160), np.float32)
    prob[28:38, 20:140] = 0.95                              # a 120 x 10 px text kernel
    boxes = P.db_boxes(prob, prob.shape)
    assert len(boxes) == 1
    b = boxes[0]
    w, h = b[1][0] - b[0][0], b[3][1] - b[0][1]
    # unclip distance = area * 1.5 / perimeter of the min-area rect (about 120 x 10 px) = about 7 px on each side
    assert 125 < w < 145 and 18 < h < 30
    assert P.db_boxes(np.full((64, 64), 0.1, np.float32), (64, 64)) == []


def test_sort_and_crop_boxes():
    a = np.float32([[50, 10], [90, 10], [90, 30], [50, 30]])
    b = np.float32([[5, 12], [40, 12], [40, 30], [5, 30]])
    assert [int(x[0][0]) for x in P.sort_boxes([a, b])] == [5, 50]     # same line: left to right
    img = np.full((64, 128), 200, np.uint8)
    assert P.crop_box(img, a).shape == (20, 40)
    tall = np.float32([[10, 0], [20, 0], [20, 40], [10, 40]])
    assert P.crop_box(img, tall).shape == (10, 40)                      # h / w >= 1.5 is rotated


def test_canon_folds_ppocr_artefacts_before_the_unchanged_matchers():
    assert P.canon("　S1 ") == " S1 "                              # ideographic space -> space
    assert P.canon("１００uL") == "100uL"                   # full-width digits
    assert LA.match(P.canon("　S1 "), "S1", "S2", "exact")
    assert not LA.match(P.canon("s1"), "S1", "S2", "exact")            # case-sensitive
    assert LA.match(P.canon("s1"), "S1", "S2", "norm")
    assert not LA.match(P.canon("51"), "S1", "S2", "norm")             # S -> 5 is not folded
    assert LA.match(P.canon("51"), "S1", "S2", "aware")                # 1 edit from S1, 2 from S2
    assert P.is_wrong("Sl", "S1") and not P.is_wrong(" S 1", "S1")
    assert P.is_noread(" 　") and not P.is_wrong("", "S1")


def test_cells_cover_every_pair_size_font_and_condition():
    pairs = P.pinned_pairs()
    assert sum(not p["variant"] for p in pairs) == 17
    assert all(set(p["sizes"]) == set(P.SIZES) for p in pairs)
    cells = P.label_cells(pairs, 201)
    for p in pairs:
        for s in P.SIZES:
            for f in P.FONTS:
                for deg in P.LABEL_DEGS:
                    for t in (p["expected"], p["lookalike"]):
                        cond = {"part": "A", "text": t, "style": f, "deg": deg, "h": p["sizes"][s]}
                        cond_, n, pipes, _prio = cells[LA._key(cond)]
                        assert n >= 200 and "system" in pipes
                        assert ("rec_crop" in pipes) == (deg == "clean" and s in P.REC_CROP_SIZES)
    cases = P.pinned_cases()
    vc = P.value_cells(cases, 201)
    assert {c[0]["style"] for c in vc.values()} <= {"sans", "lcd7"}
    assert len(vc) <= len(cases) * 2 * len(P.SIZES)


def test_jobs_cover_n_and_resume_skips_done():
    cells = {"k": ({"part": "A", "text": "S1", "style": "sans", "deg": "clean", "h": 30.0}, 201, ("system",), 0)}
    jobs = P.build_jobs(cells, ["m"])
    assert sum(j["n"] for j in jobs) == 201 and [j["i0"] for j in sorted(jobs, key=lambda j: j["i0"])] == [0, 67, 134]
    assert len(P.build_jobs(cells, ["m"], {P.job_key(jobs[0])})) == 2


def _rows(text, style, deg, h, model, pipe, outs):
    return [{"part": "A", "text": text, "style": style, "deg": deg, "h": h, "model": model, "pipe": pipe, "i": i,
             "out": o, "conf": 0.9, "nbox": 1} for i, o in enumerate(outs)]


def test_analysis_counts_false_alarm_and_silent_confirm():
    p = next(x for x in P.pinned_pairs() if x["id"] == "WL-2:t2")       # S1 / S2
    h = p["sizes"]["lofi"]
    rows = (_rows("S1", "sans", "clean", h, "ppocrv5_mobile", "system", ["S1", "s1", "Sl", "", "S1", "51"])
            + _rows("S2", "sans", "clean", h, "ppocrv5_mobile", "system", ["S2", "S1", "S2", "S2", "52", "S 2"]))
    idx = P.index(rows)
    pairs = P.analyse_labels([p], idx, ["ppocrv5_mobile"])
    (c,) = pairs[0]["cells"]
    assert c["noread_expected"]["k"] == 1 and c["wrong_expected"]["k"] == 3      # s1, Sl, 51
    m = c["matchers"]
    assert m["exact"]["reject_expected"]["k"] == 3                               # s1, Sl, 51 (empty = no read)
    assert m["norm"]["reject_expected"]["k"] == 1                                # 51
    assert m["lev1"]["reject_expected"]["k"] == 0
    assert m["exact"]["confirm_lookalike"]["k"] == 1                             # 'S1' read off the S2 tube
    assert m["lev1"]["confirm_lookalike"]["k"] == 5                              # all but "52" (2 edits from S1)
    assert m["aware"]["confirm_lookalike"]["k"] == 1
    pooled = P.pool_labels(pairs, P._engine)["ppocrv5_mobile | system"]
    assert pooled["false_alarm"]["exact"]["short_code | lofi | clean"]["k"] == 3
    assert pooled["silent_confirm"]["lev1"]["d=1 | design | clean"]["k"] == 5


def test_tesseract_side_by_side_reproduces_the_cycle_2_headline():
    tp = P.tesseract_cells()
    if tp is None:
        pytest.skip("bench/results/lookalike.json absent")
    h = P.headline_short_codes(tp, P._engine)["tesseract"]["exact | pooled"]
    assert (h["k"], h["n"]) == (899, 1608)                                       # 55.9 % [53.5, 58.3]
    assert h["ci95"][0] == pytest.approx(0.5347, abs=1e-4)


def test_det_posts_are_sourced_and_the_baseline_is_det_post():
    assert P.DET_POSTS["paddlex_1.5"] is P.DET_POST
    for name, post in P.DET_POSTS.items():
        assert "https://" in post["src"]
        assert 0 < post["thresh"] < post["box_thresh"] < 1
        assert name.endswith(str(post["unclip_ratio"]))


def test_db_boxes_grow_with_the_unclip_ratio():
    pytest.importorskip("pyclipper")
    pytest.importorskip("shapely")
    prob = np.zeros((64, 160), np.float32)
    prob[28:38, 20:140] = 0.95
    w = {k: P.db_boxes(prob, prob.shape, post)[0] for k, post in P.DET_POSTS.items()}
    width = {k: b[1][0] - b[0][0] for k, b in w.items()}
    assert width["v6tiny_yml_1.4"] <= width["paddlex_1.5"] <= width["qengineering_1.6"] < width["avafly_2.0"]
    assert width["v6tiny_yml_1.4"] < width["qengineering_1.6"]           # integer pixels: 1.4 vs 1.5 may tie


def test_supplement_cells_cover_both_blocks():
    pairs, cases = P.pinned_pairs(), P.pinned_cases()
    det, rev2 = P.supplement_cells(pairs, cases, 201)
    posts = {f"system@{k}" for k in P.DET_POSTS}
    for p in pairs:
        for t in (p["expected"], p["lookalike"]):
            for f in P.FONTS:
                cond = {"part": "A", "text": t, "style": f, "deg": "clean", "h": p["sizes"]["lofi"]}
                _c, n, pipes, _prio = det[LA._key(cond)]
                assert n >= 200 and set(pipes) == posts                 # the main run's LoFi images
                for live in P.REV2_SIZES.values():
                    for deg in P.LABEL_DEGS:
                        cond = {"part": "A", "text": t, "style": f, "deg": deg, "h": p["sizes_live_params"][live]}
                        assert rev2[LA._key(cond)][2] == ("system",)
    s1 = next(p for p in pairs if p["expected"] == "S1")
    assert LA._key({"part": "A", "text": "S1", "style": "mono", "deg": "clean", "h": s1["sizes"]["hifi"]}) in det
    assert s1["sizes_live_params"]["hifi"] < s1["sizes"]["hifi"]       # rev 2 (69 deg, 4056 px) is smaller
    vals = [c for c in rev2.values() if c[0]["part"] == "B"]
    assert len(vals) == len({(c[0]["text"], c[0]["style"], c[0]["h"]) for c in vals}) > 0


def test_supplement_analysis_pools_each_setting():
    p = next(x for x in P.pinned_pairs() if x["id"] == "WL-2:t2")       # S1 / S2
    rows = []
    for size in ("lofi", "hifi"):
        h = p["sizes"][size]
        rows += _rows("S1", "sans", "clean", h, "ppocrv5_mobile", "system@avafly_2.0", ["S1", "s1", "S1"])
        rows += _rows("S2", "sans", "clean", h, "ppocrv5_mobile", "system@avafly_2.0", ["S2", "S2", "S1"])
    res = P.analyse_supplement(rows, [p], [], 3)
    d = res["det_post"]["ppocrv5_mobile | system@avafly_2.0"]
    sc = d["short_code_reject_design"]["exact | pooled"]
    assert (sc["k"], sc["n"]) == (2, 6)                                         # s1 at both sizes
    assert d["short_code_reject_design"]["norm | pooled"]["k"] == 0
    assert d["silent_confirm"]["exact"]["d=1 | lofi | clean"]["k"] == 1         # S1 read off the S2 tube
    assert d["det_post"]["unclip_ratio"] == 2.0
    assert res["hifi_rev2"] == {} and res["det_post_reproduces_main_run"] is None


# ------------------------------------------------------------------------------------------- models
@pytest.fixture(scope="module")
def ort():
    return pytest.importorskip("onnxruntime")


def _need(name):
    st = P.model_status(name)
    if not st["available"]:
        pytest.skip(st["reason"])


@pytest.mark.parametrize("name", P.MODEL_ORDER)
def test_large_label_is_read_correctly(ort, name):
    _need(name)
    eng = P.Engine(name)
    text = "Trypsin-EDTA 0.25%"
    cond = {"part": "A", "text": text, "style": "sans", "deg": "clean", "h": 32.0}
    for i in range(3):
        img, _ = R.render_text(text, 32.0, LA.sample_rng(cond, i), style="sans")
        r = eng.system(img)
        assert r["nbox"] >= 1
        assert D.norm_text(P.canon(r["out"])) == D.norm_text(text)


def test_recogniser_matches_the_wheels_own_code(ort):
    pytest.importorskip("rapidocr_onnxruntime")
    _need("ppocrv4_mobile")
    from rapidocr_onnxruntime.ch_ppocr_rec.text_recognize import TextRecognizer
    st = P.model_status("ppocrv4_mobile")
    ref = TextRecognizer({"model_path": st["files"]["rec"]["path"], "rec_img_shape": [3, 48, 320],
                          "rec_batch_num": 1, "intra_op_num_threads": 1, "inter_op_num_threads": 1,
                          "use_cuda": False, "use_dml": False})
    mine = P.Recognizer("ppocrv4_mobile")
    for text, h, font in (("S1", 11.09, "mono"), ("GAPDH-R 10uM", 7.39, "sans"), ("2x qPCR Master Mix", 25.0, "sans")):
        cond = {"part": "A", "text": text, "style": font, "deg": "clean", "h": h}
        img, _ = R.render_text(text, h, LA.sample_rng(cond, 0), style=font)
        bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        (t_ref, c_ref), = ref(bgr)[0]
        t, c = mine(bgr)
        assert t == t_ref and math.isclose(c, c_ref, rel_tol=1e-5)


def test_run_job_is_deterministic(ort):
    models = [m for m in P.MODEL_ORDER if P.model_status(m)["available"]][:1]
    if not models:
        pytest.skip("no PP-OCR wheel installed")
    job = {"cond": {"part": "A", "text": "S2", "style": "sans", "deg": "defocus1", "h": 11.09}, "i0": 0, "n": 3,
           "pipes": ["system", "rec_crop"], "models": models}
    a, b = P.run_job(job), P.run_job(job)
    assert [(r["out"], r["nbox"]) for r in a["rows"]] == [(r["out"], r["nbox"]) for r in b["rows"]]
    assert len(a["rows"]) == 6


def test_system_posts_reproduces_system(ort):
    name = next((m for m in ("ppocrv6_tiny", "ppocrv5_mobile") if P.model_status(m)["available"]), None)
    if name is None:
        pytest.skip("no PP-OCRv5 / v6 wheel installed")
    eng = P.Engine(name)
    for text, h in (("S1", 30.0), ("GAPDH-R 10uM", 20.0)):
        cond = {"part": "A", "text": text, "style": "mono", "deg": "clean", "h": h}
        img, _ = R.render_text(text, h, LA.sample_rng(cond, 0), style="mono")
        multi = eng.system_posts(img, {"base": P.DET_POST, "wide": P.DET_POSTS["avafly_2.0"]})
        one = eng.system(img)
        assert (multi["base"]["out"], multi["base"]["nbox"]) == (one["out"], one["nbox"])
        assert multi["wide"]["nbox"] >= 1
