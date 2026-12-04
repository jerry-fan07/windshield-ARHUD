"""Fast checks of the perception bench: renderer geometry, decoders on easy cases, and the statistics.

    cd arglasses && python3 -m pytest -q bench/tests
"""
import math

import numpy as np
import pytest

from bench import decode as D
from bench import render as R
from bench import stats as S


# --------------------------------------------------------------------------------------------------- renderer
@pytest.mark.parametrize("style", ["sans", "mono", "lcd7"])
@pytest.mark.parametrize("h", [8.0, 12.0, 16.5, 24.0])
def test_text_cap_height_is_what_was_asked(style, h):
    rng = np.random.default_rng(1)
    text = "HEH TIE" if style != "lcd7" else "45.0"
    for _ in range(3):
        img, achieved = R.render_text(text, h, rng, style=style, deg=R.CLEAN.with_(noise_dn=0))
        assert abs(achieved - h) < 0.01 * h
        # ink height measured in the image (flat-topped glyphs only, so ink height = cap height)
        assert abs(R.measured_cap_px(img) - h) < max(0.35, 0.03 * h), (style, h, R.measured_cap_px(img))


def test_text_margin_and_size():
    img, _ = R.render_text("LOT 4F27A9", 10, np.random.default_rng(0))
    assert img.dtype == np.uint8 and img.ndim == 2
    assert img.shape[0] >= 10 + 2 * 10           # cap height plus a margin of max(h, 6) px above and below
    assert img[0].min() > 150 and img[-1].min() > 150   # margins are paper


@pytest.mark.parametrize("ppm", [1.0, 1.7, 3.0])
def test_code_module_size_is_what_was_asked(ppm):
    mods = R.code_modules("LOT 4F27A9 EXP 2027-06", "qr")
    side = mods.shape[0]                          # modules incl. quiet zone
    img, got = R.render_code(mods, ppm, np.random.default_rng(2), pad_px=6.0)
    assert got == ppm
    assert abs(img.shape[0] - (side * ppm + 12)) <= 1
    # dark extent of the symbol (finder pattern edge to edge) = (side - 2 * quiet zone) modules
    dark = np.where((img < 128).any(axis=1))[0]
    extent = dark[-1] - dark[0] + 1
    assert abs(extent - (side - 8) * ppm) <= 1.5


def test_render_is_deterministic():
    a, _ = R.render_text("P/N 65-90305-17", 9, np.random.default_rng(5), deg=R.CLEAN.with_(defocus_sigma_px=1))
    b, _ = R.render_text("P/N 65-90305-17", 9, np.random.default_rng(5), deg=R.CLEAN.with_(defocus_sigma_px=1))
    assert np.array_equal(a, b)


def test_degradations_change_the_image_as_expected():
    rng = lambda: np.random.default_rng(3)  # noqa: E731
    clean, _ = R.render_text("LOT 4F27A9", 16, rng(), deg=R.CLEAN.with_(noise_dn=0))
    blur, _ = R.render_text("LOT 4F27A9", 16, rng(), deg=R.CLEAN.with_(noise_dn=0, defocus_sigma_px=2))
    low, _ = R.render_text("LOT 4F27A9", 16, rng(), deg=R.CLEAN.with_(noise_dn=0, contrast_dn=20))
    jpg, _ = R.render_text("LOT 4F27A9", 16, rng(), deg=R.CLEAN.with_(noise_dn=0, jpeg_quality=10))
    grad = lambda im: np.abs(np.diff(im.astype(float), axis=1)).max()  # noqa: E731
    assert grad(blur) < 0.6 * grad(clean)
    assert int(low.max()) - int(low.min()) <= 22
    assert not np.array_equal(jpg, clean)
    k = R._motion_kernel(5.0, 0.0)
    assert abs(k.sum() - 1) < 1e-6 and k.shape[0] == k.shape[1]


def test_strings_have_the_promised_format():
    import re
    rng = np.random.default_rng(0)
    for cls in ("lot", "pn", "conf", "digits"):
        for _ in range(50):
            t = R.make_string(cls, rng)
            assert re.match(R.format_regex(cls, t), D.norm_text(t)), (cls, t)


# --------------------------------------------------------------------------------------------------- decoders
def test_outcome_classes():
    assert D.outcome("LOT 4F27A9", "LOT 4F27A9")["read"] == 1
    assert D.outcome("LOT4F27A9", "LOT 4F27A9")["read"] == 1          # whitespace is ignored
    assert D.outcome("", "LOT 4F27A9")["noread"] == 1
    o = D.outcome("LOT 4F27A0", "LOT 4F27A9", R.format_regex("lot", "LOT 4F27A9"))
    assert o["misread"] == 1 and o["misread_fmt"] == 1
    o = D.outcome("L0T 4F27", "LOT 4F27A9", R.format_regex("lot", "LOT 4F27A9"))
    assert o["misread"] == 1 and o["misread_fmt"] == 0


def test_ocr_pipelines_rescale_as_documented():
    img = np.full((30, 100), 200, np.uint8)
    assert D.prep_for_ocr(img, 8.0, "raw").shape == (30, 100)
    assert D.prep_for_ocr(img, 8.0, "up").shape == (120, 400)            # 32 / 8 = 4x
    assert D.prep_for_ocr(img, 8.0, "adapt").shape == (120, 400)         # below 14 px: as "up"
    assert D.prep_for_ocr(img, 16.0, "adapt").shape == (30, 100)         # 14 px and above: as "raw"
    assert D.prep_for_ocr(img, 16.0, "up").shape == (60, 200)
    assert D.HEADLINE_CONFIG in D.OCR_CONFIGS
    noisy = np.random.default_rng(0).integers(0, 256, (30, 100)).astype(np.uint8)
    assert set(np.unique(D.prep_for_ocr(noisy, 16.0, "adaptbin"))) <= {0, 255}   # Otsu-binarised


def test_large_clean_qr_decodes():
    content = "LOT 4F27A9 EXP 2027-06"
    img, _ = R.render_code(R.code_modules(content, "qr"), 6.0, np.random.default_rng(0))
    assert D.decode_cv_qr(img) == content
    if R.have_zxing():
        assert D.decode_zxing(img, "QRCode") == content


@pytest.mark.skipif(not R.have_zxing(), reason="zxing-cpp not installed")
def test_large_clean_datamatrix_and_code128_decode():
    for symb, content in (("dm_tube", "0123456789"), ("c128", "P/N 65-90305-17")):
        img, _ = R.render_code(R.code_modules(content, symb), 4.0, np.random.default_rng(0))
        assert D.code_decoders(symb)["zxing"](img) == content


@pytest.mark.skipif(not D.have_tesseract(), reason="tesseract not installed")
def test_large_clean_string_ocrs_exactly():
    rng = np.random.default_rng(0)
    truths = ["P/N 65-90305-17", "LOT 4F27A9"]
    imgs = [R.render_text(t, 28, rng)[0] for t in truths]
    res = D.ocr_batch(imgs, D.tesseract_args("format", "LOT0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZP/N-"))
    assert [D.norm_text(t) for t, _ in res] == [D.norm_text(t) for t in truths]
    assert all(c > 50 for _, c in res)


# --------------------------------------------------------------------------------------------------- statistics
def test_wilson_interval():
    lo, hi = S.wilson(50, 100)
    assert abs(lo - 0.4038) < 1e-3 and abs(hi - 0.5962) < 1e-3
    lo, hi = S.wilson(0, 100)
    assert lo == 0 and abs(hi - 0.0370) < 1e-3     # the "rule of three" neighbourhood


def test_logistic_fit_recovers_known_parameters():
    rng = np.random.default_rng(42)
    x = np.arange(4, 31, 1.0)
    n = np.full(x.size, 400)
    k = rng.binomial(n, S.logistic(x, 11.0, 1.7))
    f = S.bootstrap_logistic(x, k, n, B=60, seed=1)
    assert abs(f["x50"]["v"] - 11.0) < 0.25 and abs(f["w"]["v"] - 1.7) < 0.25
    lo, hi = f["x50"]["ci95"]
    assert lo < 11.0 < hi
    assert abs(f["x0.99"]["v"] - (11.0 + 1.7 * math.log(99))) < 1.0


def test_logistic_fit_with_ceiling():
    rng = np.random.default_rng(7)
    x = np.arange(4, 31, 1.0)
    n = np.full(x.size, 600)
    k = rng.binomial(n, S.logistic(x, 9.0, 1.2, pmax=0.8))
    f = S.fit_logistic(x, k, n, plateau=True)
    assert abs(f["pmax"] - 0.8) < 0.03 and abs(f["x50"] - 9.0) < 0.4
    assert S.x_at(0.99, f["x50"], f["w"], f["pmax"]) is None      # a curve with a ceiling of 0.8 never reaches 0.99


def test_decreasing_fit_and_half_point():
    rng = np.random.default_rng(3)
    x = np.array([0, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0])
    n = np.full(x.size, 2000)
    k = rng.binomial(n, S.logistic(x, 1.3, 0.25, pmax=0.9, decreasing=True))
    f = S.fit_logistic(x, k, n, plateau=True, decreasing=True)
    assert abs(f["x50"] - 1.3) < 0.08
    hp = S.half_point(x, k, n)            # half of the baseline (which is ~0.9 * 0.99), close to x50
    assert abs(hp - 1.3) < 0.12


def test_equivalent_size_model_recovers_scale():
    clean = {"x50": 9.0, "w": 1.2, "pmax": 0.95}
    rng = np.random.default_rng(9)
    h = np.repeat([12.0, 16.0, 24.0], 8)
    blur = np.tile([0, 0.4, 0.8, 1.2, 1.6, 2.0, 3.0, 4.0], 3)
    p = S.logistic(h * S.equiv_factor(blur, 0.5), clean["x50"], clean["w"], clean["pmax"])
    n = np.full(h.size, 3000)
    k = rng.binomial(n, p)
    m_abs = S.fit_equiv_size(h, blur, k, n, clean, relative=False, B=20)
    m_rel = S.fit_equiv_size(h, blur, k, n, clean, relative=True, B=20)
    assert abs(m_abs["scale"]["v"] - 0.5) < 0.05
    assert m_abs["nll"] < m_rel["nll"]


def test_crossing_bracket_and_level_order():
    from bench.run_bench import _level_view, _sweep_x
    x = [0, 1, 2, 3]
    n = [100] * 4
    assert S.crossing_bracket(x, [90, 88, 5, 0], n) == [1.0, 2.0]      # a jump between two levels: the grid sets it
    assert S.crossing_bracket(x, [90, 89, 88, 87], n) is None
    # contrast falls as severity rises: the CI and bracket come back as ascending DN
    levels = [195, 64, 16, 8]
    xs = [_sweep_x("contrast", lv, 12) for lv in levels]
    hp = S.bootstrap_half_point(xs, [95, 94, 90, 2], n, B=50, seed=0)
    v = _level_view("contrast", hp)
    assert v["bracket_levels"] == pytest.approx([8.0, 16.0])
    lo, hi = v["level_ci95"]
    assert lo <= v["level"] <= hi
