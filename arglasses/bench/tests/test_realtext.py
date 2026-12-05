"""Tests for the real-frame text bench (bench/realtext.py).

Offline: the ICDAR 2015 Task 4.3 layout (GT with a BOM, CRLF and escapes, coords.txt, word_N.png) is rendered here with
the bench's own renderer, so no dataset file is needed. Pure tests cover parsing, geometry, the height estimate,
binning, Wilson intervals, the outcome definitions and the synthetic matching. Decoder tests skip without Tesseract;
the parquet loader test skips without pyarrow.
"""
import json
import math

import pytest

np = pytest.importorskip("numpy")
cv2 = pytest.importorskip("cv2")

from bench import decode as D  # noqa: E402
from bench import realtext as RT  # noqa: E402
from bench import render as R  # noqa: E402
from bench import stats as S  # noqa: E402

needs_tesseract = pytest.mark.skipif(not D.have_tesseract(), reason="tesseract not installed (tools/setup.sh)")

FIXTURE_WORDS = [("EXIT", 24.0, 0.0), ("STOP", 24.0, 12.0), ("1234", 20.0, -8.0), ("Glass", 22.0, 0.0),
                 ('"SCAN"', 18.0, 0.0), ("###", 20.0, 0.0)]


def _rotated(img: np.ndarray, angle: float) -> tuple[np.ndarray, np.ndarray]:
    """img rotated by angle (deg) on an expanded paper canvas, and the word quad (pixel corners) in it."""
    h, w = img.shape
    corners = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], float)
    if angle == 0:
        return img, corners
    c = ((w - 1) / 2, (h - 1) / 2)
    M = cv2.getRotationMatrix2D(c, angle, 1.0)
    pts = np.hstack([corners, np.ones((4, 1))]) @ M.T
    x0, y0 = np.floor(pts.min(axis=0)).astype(int)
    x1, y1 = np.ceil(pts.max(axis=0)).astype(int)
    M[:, 2] -= [x0, y0]
    out = cv2.warpAffine(img, M, (x1 - x0 + 1, y1 - y0 + 1), flags=cv2.INTER_CUBIC, borderValue=R.PAPER_DN)
    return out, pts - [x0, y0]


def _write_fixture(root, words=FIXTURE_WORDS):
    """Both splits in the SOURCE layout. Returns {split: [(idx, text, cap, quad, image)]}."""
    made = {}
    for split in ("test", "train"):
        sp = RT.SOURCE["splits"][split]
        d = root / sp["dir"]
        d.mkdir(parents=True, exist_ok=True)
        gt, co, made[split] = [], [], []
        for i, (text, cap, ang) in enumerate(words, 1):
            img, _ = R.render_text(text, cap, np.random.default_rng(i), margin_px=0)
            img, quad = _rotated(img, ang)
            x0, y0 = np.floor(quad.min(axis=0)).astype(int)
            x1, y1 = np.ceil(quad.max(axis=0)).astype(int)
            crop = img[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1]
            q = quad - [max(x0, 0), max(y0, 0)]
            cv2.imwrite(str(d / f"word_{i}.png"), cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR))
            esc = text.replace("\\", "\\\\").replace('"', '\\"')
            gt.append(f'word_{i}.png, "{esc}"')
            co.append(f"word_{i}.png," + ",".join(str(int(round(v))) for v in q.ravel()))
            made[split].append((i, text, cap, q, crop))
        (root / sp["gt"]).write_bytes(("﻿" + "\r\n".join(gt)).encode("utf-8"))
        (root / sp["coords"]).write_bytes(("﻿" + "\r\n".join(co) + "\r\n").encode("utf-8"))
    return made


@pytest.fixture
def fixture_root(tmp_path):
    root = tmp_path / "copy"
    made = _write_fixture(root)
    return root, made


# ------------------------------------------------------------------------------------------- parsing
def test_parse_gt_bom_crlf_and_escapes():
    txt = '﻿word_1.png, "Genaxis Theatre"\r\nword_2.png, "\\"SCAN\\""\r\nword_10.png, "a\\\\b"\r\n\r\n'
    assert RT.parse_gt(txt) == [(1, "Genaxis Theatre"), (2, '"SCAN"'), (10, "a\\b")]
    with pytest.raises(ValueError):
        RT.parse_gt("word_1.png JOINT\n")


def test_parse_coords():
    c = RT.parse_coords("﻿word_1.png,0,0,113,2,112,33,0,33\r\nword_7.png,0,2,50,0,49,12,1,14\r\n")
    assert sorted(c) == [1, 7]
    assert c[1].shape == (4, 2) and c[1][2].tolist() == [112.0, 33.0]
    with pytest.raises(ValueError):
        RT.parse_coords("word_1.png,0,0,1\n")


def test_load_split_and_dont_care(fixture_root):
    root, made = fixture_root
    ws = RT.load_split(root, "test")
    assert [w.idx for w in ws] == [1, 2, 3, 4, 5, 6]
    assert ws[4].text == '"SCAN"'
    kept, removed = RT.split_dont_care(ws)
    assert removed == {"###": 1, "#": 0, "": 0}
    assert len(kept) == 5 and all(w.text != "###" for w in kept)
    d1 = RT.dataset_digest(kept)
    assert d1 == RT.dataset_digest(list(reversed(kept))) and len(d1) == 64


# ------------------------------------------------------------------------------------------- geometry and height
def test_quad_height_is_pixel_inclusive_and_rotation_invariant():
    q = np.array([[0, 0], [113, 0], [113, 33], [0, 33]], float)
    assert RT.quad_height(q) == pytest.approx(34.0)
    assert RT.quad_width(q) == pytest.approx(114.0)
    th = math.radians(25)
    rot = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    assert RT.quad_height(q @ rot.T + 40) == pytest.approx(34.0)


def test_rectify_axis_aligned_is_identity_and_undoes_rotation(fixture_root):
    img = (np.arange(34 * 114).reshape(34, 114) % 251).astype(np.uint8)
    q = np.array([[0, 0], [113, 0], [113, 33], [0, 33]], float)
    assert np.array_equal(RT.rectify(img, q), img)
    root, made = fixture_root
    idx, text, cap, quad, crop = made["test"][1]          # 'STOP' rotated 12 deg
    rect = RT.rectify(crop, quad)
    assert abs(rect.shape[0] - RT.quad_height(quad)) <= 1
    assert rect.shape[1] > rect.shape[0]                  # horizontal again


def test_ink_ratio_matches_dejavu_proportions():
    assert RT.ink_ratio("EXIT") == pytest.approx(1.0, abs=0.01)
    assert 1.2 < RT.ink_ratio("Hp") < 1.35                 # capital + descender
    assert 0.7 < RT.ink_ratio("xo") < 0.8                  # x-height only (about 0.75 in DejaVu Sans)
    assert RT.ink_ratio(".") == RT.R_CLAMP[0]               # clamped
    assert RT.ink_ratio("") == 1.0 and RT.ink_ratio("   ") == 1.0
    assert RT.series_of("P/N 12-345") == "upper_digit" and RT.series_of("Speed") == "mixed"


def test_cap_estimate_recovers_rendered_cap_height():
    for text, cap in (("EXIT", 12.0), ("LOT 4F27A9", 20.0), ("Glass", 24.0), ("shop", 16.0)):
        img, achieved = R.render_text(text, cap, np.random.default_rng(3), margin_px=0)
        rows = np.where(img.min(axis=1) < (R.INK_DN + R.PAPER_DN) / 2)[0]     # rows with ink at half contrast
        q = np.array([[0, rows[0]], [img.shape[1] - 1, rows[0]], [img.shape[1] - 1, rows[-1]],
                      [0, rows[-1]]], float)                                    # a tight, pixel-inclusive quad
        est = RT.cap_estimate(RT.quad_height(q), text, 1.0)
        # the tight quad is the ink extent rounded to whole rows: within 1 row, i.e. 1 / r px of cap height
        assert abs(est - achieved) <= 1.0 / RT.ink_ratio(text) + 0.15, (text, est, achieved)


def test_margin_calibration_recovers_a_known_margin():
    rng = np.random.default_rng(0)
    samples = []
    for h_ink in rng.uniform(15, 30, 200):                 # quads 1.2 x the ink, h_quad 18-36 (bands 16-24, 24-40)
        samples.append((1.2 * h_ink, h_ink, h_ink * 0.95))
    cal = RT.margin_calibration(samples, B=200)
    by = {b["band"]: b for b in cal["bands"]}
    assert by["16-24"]["otsu"]["median"] == pytest.approx(1.2, abs=1e-6)
    assert by["24-40"]["coverage"]["median"] == pytest.approx(1.2 / 0.95, abs=1e-4)
    assert by["<16"]["otsu"]["borrowed_from"] == "16-24"      # no samples: nearest band with >= 20
    assert by[">=80"]["otsu"]["borrowed_from"] == "24-40"
    assert RT.margin_for(20.0, cal) == pytest.approx(1.2)
    assert RT.margin_for(20.0, cal, "none") == 1.0
    lo, hi = by["16-24"]["otsu"]["ci95"]
    assert lo <= 1.2 <= hi


def test_ink_height_both_polarities():
    img, _ = R.render_text("EXIT", 20.0, np.random.default_rng(1), margin_px=0)
    h_ink = img.shape[0]
    padded = cv2.copyMakeBorder(img, 4, 4, 0, 0, cv2.BORDER_CONSTANT, value=R.PAPER_DN)
    for g in (padded, 255 - padded):                       # dark-on-light and light-on-dark
        m = RT.ink_height_otsu(RT.dark_on_light(g))
        assert abs(m - h_ink) <= 2, m


def test_margin_samples_on_fixture(fixture_root):
    root, made = fixture_root
    ws, _ = RT.split_dont_care(RT.load_split(root, "test"))
    s = RT.margin_samples(ws)
    # eligible: caps / digit words >= 3 characters with ink ratio about 1 (EXIT, STOP, 1234); not Glass, "SCAN"
    assert len(s) == 3
    for hq, ho, hc in s:
        assert 0.8 < hq / ho < 1.3                         # tight fixture quads: margin near 1


# ------------------------------------------------------------------------------------------- outcomes and bins
def test_outcome_definitions_partition():
    cases = {("Speed", "Speed"): "read", ("S peed", "Speed"): "read", ("speed", "Speed"): "misread",
             ("", "Speed"): "noread", ("  ", "Speed"): "noread", ("Spead", "Speed"): "misread"}
    for (out, truth), want in cases.items():
        o = RT.outcome_row(out, truth)
        assert o["read"] + o["noread"] + o["misread"] == 1
        assert o[want] == 1, (out, truth)
    assert RT.outcome_row("speed", "Speed")["read_casefold"] == 1
    assert RT.outcome_row("Spead", "Speed")["read_casefold"] == 0


def test_format_whitelist_is_class_union():
    wl = RT.format_whitelist("P/N 12-345")
    assert set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/-") == set(wl) and " " not in wl
    assert set(RT.format_whitelist("Speed")) == set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    assert RT.format_whitelist("441B") == "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    assert RT.format_whitelist("123") == "0123456789"      # digits only: no letters


def test_str_protocol_diagnostic():
    assert RT.alnum_fold("Genaxis Theatre!") == "genaxistheatre"
    o = RT.outcome_row("GENAXIS-THEATRE", "Genaxis Theatre")
    assert o["misread"] == 1 and o["read_alnum_casefold"] == 1 and o["read_casefold"] == 0


def test_prepared_crops_padding_rules():
    img = np.full((20, 50, 3), 200, np.uint8)
    img[5:15, 5:45] = 30
    q = np.array([[0, 0], [49, 0], [49, 19], [0, 19]], float)
    assert RT.prepared(img, q, 10.0, "rect_tight").shape == (20, 50, 3)
    assert RT.prepared(img, q, 10.0, "native_tight").shape == (20, 50, 3)
    padded = RT.prepared(img, q, 10.0, "rect")
    assert padded.shape == (40, 70, 3) and (padded[0, 0] == 200).all()      # max(10, 6) px of the border median
    assert RT.prepared(img, q, 3.0, "native").shape == (32, 62, 3)          # at least 6 px
    with pytest.raises(ValueError):
        RT.prepared(img, q, 10.0, "rect_loose")
    assert set(RT.PP_SYN_PREP.values()) <= set(RT.PP_PREPS)
    assert RT.HEADLINE_PREP["tesseract"] in RT.TESS_PREPS and RT.HEADLINE_PREP["ppocr"] in RT.PP_PREPS


def _fake_ocr_main(read_by_h, n=100):
    pts = []
    for h, p in read_by_h.items():
        for cls in ("lot", "pn", "conf"):
            k = int(round(p * n)) if cls != "conf" else 0
            pts.append({"style": "sans", "cls": cls, "config": "adapt-stock", "h_px": h, "n": n, "read": k,
                        "misread": n - k, "noread": 0})
    return {"points": pts, "fits": []}


def test_synth_grid_and_interpolation():
    g = RT.synth_grid(_fake_ocr_main({4.0: 0.0, 12.0: 0.8, 13.0: 0.9, 30.0: 1.0}), "adapt-stock")
    assert g["h"].tolist() == [4.0, 12.0, 13.0, 30.0] and g["n"].tolist() == [200] * 4   # lot + pn pooled
    w = RT.interp_weights(12.5, g["h"])
    assert w.tolist() == [0.0, 0.5, 0.5, 0.0]
    assert float(RT.interp_weights(45.0, g["h"]) @ (g["k"]["read"] / g["n"])) == 1.0    # clamped at the top
    assert float(RT.interp_weights(2.0, g["h"]) @ (g["k"]["read"] / g["n"])) == 0.0     # and the bottom


def test_bins_are_half_open_with_wilson_cis():
    g = RT.synth_grid(_fake_ocr_main({4.0: 0.0, 12.0: 0.8, 13.0: 0.9, 30.0: 1.0}), "adapt-stock")
    hs = np.array([11.999, 12.0, 12.5, 15.999, 16.0, 40.0])
    o = {"read": np.array([1, 1, 0, 1, 1, 1]), "misread": np.array([0, 0, 1, 0, 0, 0]),
         "noread": np.zeros(6, int), "read_casefold": np.array([1, 1, 0, 1, 1, 1])}
    c = RT.curve(hs, o, g, seed=1)
    by = {b["bin"]: b for b in c["main"]}
    assert by["8-12"]["n"] == 1 and by["12-16"]["n"] == 3 and by["16-20"]["n"] == 1 and by[">=40"]["n"] == 1
    b = by["12-16"]
    assert b["exact"]["k"] == 2 and b["any_wrong"]["k"] == 1 and b["empty"]["k"] == 0
    assert b["exact"]["ci95"] == [round(v, 6) for v in S.wilson(2, 3)]
    assert b["n_shortfall"] == RT.N_TARGET - 3
    # synthetic reference = mean of the interpolated rates at 12.0, 12.5 and 15.999
    want = np.mean([0.8, 0.85, 0.9 + (15.999 - 13) / 17 * 0.1])
    assert b["synthetic"]["exact"]["synthetic"] == pytest.approx(want, abs=1e-5)
    assert by[">=40"]["synthetic"]["share_above_grid"] == 1.0
    split = {b["bin"]: b["n"] for b in c["split_at_adapt_switch"]}
    assert split == {"12-14": 2, "14-16": 1}
    assert by["<8"]["n"] == 0 and "exact" not in by["<8"]


def test_ratio_ci():
    r = RT.ratio_ci(60, 100, np.array([90, 80]), np.array([100, 100]), np.array([0.5, 0.5]), B=500)
    assert r["real"] == 0.6 and r["synthetic"] == pytest.approx(0.85)
    assert r["ratio_real_over_synthetic"] == pytest.approx(0.6 / 0.85, abs=1e-4)
    lo, hi = r["ratio_ci95"]
    assert lo < r["ratio_real_over_synthetic"] < hi
    z = RT.ratio_ci(5, 100, np.array([0]), np.array([200]), B=200)
    assert z["ratio_real_over_synthetic"] is None and z["diff_real_minus_synthetic"] == 0.05


def test_fit_curve_recovers_a_logistic():
    rng = np.random.default_rng(5)
    hs = rng.uniform(4, 40, 3000)
    p = 0.9 / (1 + np.exp(-(hs - 12) / 2.0))
    k = (rng.random(len(hs)) < p).astype(int)
    f = RT.fit_curve(hs, k, B=30)
    assert f["logistic3"]["x50"]["v"] == pytest.approx(12, abs=1.0)
    assert f["logistic3"]["w"]["v"] == pytest.approx(2.0, abs=0.6)
    assert f["logistic3"]["pmax"]["v"] == pytest.approx(0.9, abs=0.04)


def test_analyse_structure_without_ocr():
    words = [{"split": s, "idx": i, "series": "mixed" if i % 2 else "upper_digit", "h_quad": h, "h_cap": h,
              "h_cap_tight": h * 1.1, "h_cap_cov": h * 0.95}
             for s in ("test", "train") for i, h in enumerate(np.linspace(9, 45, 40), 1)]
    rows = []
    for w in words:
        for cfg in RT.TESS_CONFIGS:
            ok = int(w["h_cap"] > 14)
            rows.append({"split": w["split"], "idx": w["idx"], "decoder": "tesseract", "config": cfg, "prep": "rect",
                         "read": ok, "noread": 0, "misread": 1 - ok, "read_casefold": ok})
    om = _fake_ocr_main({4.0: 0.0, 12.0: 0.8, 13.0: 0.9, 30.0: 1.0})
    om["points"] += [dict(p, config="adapt-format") for p in om["points"]]
    res = RT.analyse(words, rows, om, None, {}, fits=False)
    c = res["tesseract"]["rect"]["pooled"]["all"]["adapt-stock"]
    assert c["n_total"] == 80 and sum(b["n"] for b in c["main"]) == 80
    assert res["tesseract"]["rect"]["test"]["upper_digit"]["adapt-format"]["n_total"] == 20
    assert set(res["sensitivity"]) == {"h_cap_tight", "h_cap_cov"}


def test_vertical_quads_are_excluded_and_reported():
    assert RT.is_vertical(np.array([[0, 0], [19, 0], [19, 79], [0, 79]], float))       # 20 wide, 80 tall
    assert not RT.is_vertical(np.array([[0, 0], [79, 0], [79, 19], [0, 19]], float))
    words = [{"split": "test", "idx": i, "series": "mixed" if i % 3 == 0 else "upper_digit", "h_quad": h,
              "w_quad": h / 2 if i > 35 else (h / 1.1 if i > 30 else 4 * h), "h_cap": h, "h_cap_tight": h,
              "h_cap_cov": h, "vertical": int(i > 30)}
             for i, h in enumerate(np.linspace(9, 45, 40), 1)]
    rows = [{"split": "test", "idx": w["idx"], "decoder": "tesseract", "config": cfg, "prep": "rect",
             "read": 1 - w["vertical"], "noread": w["vertical"], "misread": 0, "read_casefold": 1 - w["vertical"]}
            for w in words for cfg in RT.TESS_CONFIGS]
    om = _fake_ocr_main({4.0: 0.0, 12.0: 0.8, 13.0: 0.9, 30.0: 1.0})
    om["points"] += [dict(p, config="adapt-format") for p in om["points"]]
    res = RT.analyse(words, rows, om, None, {}, fits=False)
    c = res["tesseract"]["rect"]["pooled"]["all"]["adapt-stock"]
    assert c["n_total"] == 30 and sum(b["n"] for b in c["main"]) == 30
    assert all(b["empty"]["k"] == 0 for b in c["main"] if b["n"])              # the vertical words are not binned
    v = [e for e in res["vertical_quads"] if e["config"] == "adapt-stock"]
    assert len(v) == 1 and v[0]["all_heights"]["n"] == 10 and v[0]["all_heights"]["empty"]["k"] == 10
    assert [b["n"] for b in v[0]["by_aspect_h_over_w"]] == [5, 0, 5]          # h/w 1.1 and 2.0
    ov = res["overall"][0]
    assert ov["all_heights"]["n"] == 30 and ov["all_heights_incl_vertical"]["n"] == 40
    assert {h["series"] for h in res["headline"]} == set(RT.SERIES)            # mixed has a procedure-band cell


def test_margin_samples_skip_vertical_quads(fixture_root):
    root, made = fixture_root
    ws, _ = RT.split_dont_care(RT.load_split(root, "test"))
    n0 = len(RT.margin_samples(ws))
    for w in ws:
        if w.text == "EXIT":                                    # the same crop, its quad relabelled as standing
            w.quad = np.array([[0, 0], [5, 0], [5, 60], [0, 60]], float)
    assert len(RT.margin_samples(ws)) == n0 - 1


def test_run_ppocr_refuses_an_unavailable_model(monkeypatch):
    from bench import ppocr as P
    monkeypatch.setattr(P, "model_status", lambda m: {"available": False, "reason": "test: missing"})
    with pytest.raises(RuntimeError, match="unavailable"):
        RT.run_ppocr([], {}, models=("ppocrv5_mobile",))


def test_synthetic_reference_files_parse():
    om = json.loads(RT.OCR_MAIN.read_text())
    for cfg in RT.TESS_CONFIGS:
        g = RT.synth_grid(om, cfg)
        assert len(g["h"]) == 16 and set(g["n"].tolist()) == {200}
        assert RT.synthetic_fit(om, cfg)["logistic3"]["x50"]["v"] > 0
    if RT.PPOCR_JSON.exists():
        pj = json.loads(RT.PPOCR_JSON.read_text())
        rows = RT.ppocr_synthetic(pj, "ppocrv5_mobile")
        assert {r["pipe"] for r in rows} == {"rec_crop", "system"}
        assert all(r["read"] + r["any_wrong"] + r["empty"] == r["n"] for r in rows)


def test_committed_results_hold_no_strings():
    p = RT.RESULTS / "realtext.json"
    if not p.exists():
        pytest.skip("no committed realtext.json")
    bad = {"text", "out", "transcription", "truth", "read_string"}

    def walk(o):
        if isinstance(o, dict):
            assert not (bad & set(o)), bad & set(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    d = json.loads(p.read_text())
    walk(d)
    assert d["meta"]["dataset"]["commit"] == RT.SOURCE["commit"]


# ------------------------------------------------------------------------------------------- decoders
@needs_tesseract
def test_tesseract_on_rendered_fixture(fixture_root):
    root, made = fixture_root
    ws, _ = RT.split_dont_care(RT.load_split(root, "test"))
    table, crops = RT.word_table(ws, {"bands": [{"lo": 0, "hi": None, "otsu": {"median": 1.0},
                                                 "coverage": {"median": 1.0}}]})
    assert "text" in table[0]                               # kept in memory only; WORD_FIELDS omit it
    assert "text" not in RT.WORD_FIELDS
    tw = [{"split": w["split"], "idx": w["idx"], "text": w["text"], "h_cap": w["h_cap"]} for w in table]
    grey = {k: cv2.cvtColor(v, cv2.COLOR_BGR2GRAY) for k, v in crops.items()}
    rows = RT.run_tesseract(tw, grey, workers=2)
    assert len(rows) == len(tw) * len(RT.TESS_CONFIGS) * len(RT.TESS_PREPS)
    assert all(r["read"] + r["noread"] + r["misread"] == 1 for r in rows)
    rect_stock = [r for r in rows if r["prep"] == "rect" and r["config"] == "adapt-stock"]
    assert sum(r["read"] for r in rect_stock) >= 3          # clean renders at 18-24 px


@needs_tesseract
def test_main_quick_on_fixture(fixture_root, tmp_path, monkeypatch):
    root, _ = fixture_root
    monkeypatch.setenv("ARGLASSES_CACHE", str(tmp_path / "cache"))
    out = tmp_path / "out"
    assert RT.main(["--root", str(root), "--quick", "--no-ppocr", "--out", str(out)]) == 0
    d = json.loads((out / "realtext.json").read_text())
    assert d["meta"]["dataset"]["gt"]["test"]["removed_dont_care"]["###"] == 1
    assert d["meta"]["dataset"]["words_used"] == 10
    assert d["tesseract"]["rect"]["pooled"]["all"]["adapt-stock"]["n_total"] == 10
    assert "ppocr" in d and d["ppocr"] == {}
    assert RT.main(["--root", str(root), "--quick", "--analyse-only", "--out", str(out)]) == 0


def test_parquet_loader(tmp_path):
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    img, _ = R.render_text("EXIT", 20.0, np.random.default_rng(0))
    ok, enc = cv2.imencode(".png", img)
    t = pa.table({"image": [{"bytes": enc.tobytes(), "path": None}], "text": ["EXIT"]})
    p = tmp_path / "test-00000-of-00001.parquet"
    pq.write_table(t, p)
    ws = RT.load_parquet(p, "test")
    assert len(ws) == 1 and ws[0].text == "EXIT" and ws[0].quad is None
    im = RT.read_image(ws[0])
    q = RT.word_quad(ws[0], im)
    assert RT.quad_height(q) == im.shape[0]                 # crop-height fallback
