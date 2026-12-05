"""Fast checks of the silent-confirm bench (bench/lookalike.py): matchers, value parsers, display strings, the
procedure inputs, and a tiny end-to-end OCR pass (skipped without tesseract).

    cd arglasses && python3 -m pytest -q bench/tests/test_lookalike.py
"""
import pytest

from bench import decode as D
from bench import lookalike as L


# --------------------------------------------------------------------------------------------------- matchers
def test_gapdh_pair_distance_and_matchers():
    exp, look = "GAPDH-R 10uM", "GAPDH-F 10uM"
    assert L.levenshtein(L.normalise(exp), L.normalise(look)) == 1
    assert L.norm_distance(exp, look) == 1
    # the lookalike read perfectly, checked against the expected label
    assert L.match(look, exp, look, "lev1") is True       # one edit away: the tolerant matcher confirms it
    assert L.match(look, exp, look, "aware") is False     # closer to the known lookalike: rejected
    assert L.match(look, exp, look, "exact") is False
    assert L.match(look, exp, look, "norm") is False
    # the expected label read perfectly is accepted by all four
    for m in L.MATCHERS:
        assert L.match(exp, exp, look, m) is True


def test_o0_and_il1_folding():
    assert L.normalise("O") == L.normalise("0") == L.normalise("o") == "0"
    assert L.normalise("I") == L.normalise("l") == L.normalise("1") == L.normalise("i") == L.normalise("|") == "1"
    assert L.normalise("CH4811O-1 fiIter") == L.normalise("CH48110-1 filter")
    assert L.match("CH4811O-1 fiIter", "CH48110-1 filter", "CH48108-1 filter", "norm") is True
    assert L.match("CH4811O-1 fiIter", "CH48110-1 filter", "CH48108-1 filter", "exact") is False
    # folding does not touch other look-alikes (S/5, B/8 are not folded)
    assert L.normalise("S1") != L.normalise("51")
    assert L.normalise("B") != L.normalise("8")


def test_normalise_drops_case_whitespace_punctuation():
    assert L.normalise("Trypsin-EDTA 0.25%") == "tryps1nedta025"
    assert L.normalise("  2x qPCR   Master Mix ") == L.normalise("2X QPCR MASTER MIX")


def test_empty_read_is_never_accepted():
    for m in L.MATCHERS:
        assert L.match("", "S1", "S2", m) is False
        assert L.match("   ", "S1", "S2", m) is False


def test_aware_rejects_ties_and_lev1_accepts_a_dropped_character_on_short_labels():
    # 'S' is one edit from both 'S1' and 'S2': lev1 accepts it, aware (strictly closer) does not
    assert L.match("S", "S1", "S2", "lev1") is True
    assert L.match("S", "S1", "S2", "aware") is False
    assert L.match("S2", "S1", "S2", "lev1") is True and L.match("S2", "S1", "S2", "aware") is False


def test_levenshtein_basics():
    assert L.levenshtein("", "") == 0
    assert L.levenshtein("abc", "") == 3
    assert L.levenshtein("kitten", "sitting") == 3
    assert L.levenshtein("stock1mgm1", "stock10mgm1") == 1


# --------------------------------------------------------------------------------------------------- values
def test_counter_strings_follow_the_research_plus_models():
    assert L.counter_string(84.5)[0] == "084.5"     # 10-100 uL, 0.1 uL steps
    assert L.counter_string(8.45)[0] == "08.45"     # 0.5-10 uL, 0.01 uL steps
    assert L.counter_string(422)[0] == "0422"       # 100-1000 uL, 1 uL steps
    assert L.counter_string(42.2)[0] == "042.2"
    assert L.counter_string(100)[0] == "100.0"
    assert L.counter_string(10)[0] == "10.00"
    assert L.counter_string(1056)[0] == "1056"      # 0.25-2.5 mL, 2 uL steps
    with pytest.raises(ValueError):
        L.counter_string(5000)


def test_parsers():
    assert L.parse_strict("84.5") == 84.5
    assert L.parse_strict(" 0 84.5") == 84.5
    assert L.parse_strict("845") == 845
    assert L.parse_strict("8.4.5") is None
    assert L.parse_strict("") is None
    # 'fit' puts the decimal point where the expected display has it
    assert L.parse_fit("845", "084.5") == 84.5
    assert L.parse_fit("08.45", "084.5") == 84.5     # the x0.1 wrong volume on a counter: same digits
    assert L.parse_fit("26.20", "2.62") == 26.2       # a balance shows fixed decimals: no collision
    assert L.parse_fit("", "2.62") is None
    assert L.within(84.4, 84.5, 0.5) and not L.within(8.45, 84.5, 0.5) and not L.within(None, 1, 1)
    assert L.dp_lost("084.5", "0845") and not L.dp_lost("084.5", "084.5") and not L.dp_lost("084.5", "")


def test_counter_digit_collisions_over_every_model_pair():
    # 84.5 is settable only on the 10-100 uL model, 8.45 only on the 0.5-10 uL one: always the digits 0845
    assert L.digit_collision("pipette_volume", 84.5, 8.45, 0.5)["class"] == "structural"
    # 422 (100-1000 or 0.25-2.5 mL) shows 0422; 42.2 (10-100, 20-200 or 30-300) shows 042.2
    assert L.digit_collision("pipette_volume", 422, 42.2, 2)["class"] == "structural"
    # 100 and 10 uL on one 10-100 uL pipette: 100.0 / 010.0, no collision; on a 0.5-10 uL pipette 10 shows 10.00
    d = L.digit_collision("pipette_volume", 100, 10, 1)
    assert d["rendered"] is True and d["class"] == "conditional"
    same = [x for x in d["model_pairs"] if x["expected_model_ul"] == x["wrong_model_ul"] == [10, 100]]
    assert len(same) == 1 and same[0]["wrong"] == "010.0" and same[0]["collide"] is False
    assert not L.within(L.parse_fit("010.0", "100.0"), 100, 1)    # the fit parser reads 10.0
    assert L.digit_collision("pipette_volume", 1056, 528, 5)["class"] == "none"
    assert L.digit_collision("mass_g", 2.62, 26.2, 0.02) == {"rendered": False, "class": "none"}


def _fake_idx(pair: dict, reads: dict, n: int = 6) -> dict:
    """An index of fake reads: reads[(text, h)] is the OCR output of every render of that string at h, both fonts."""
    idx = {}
    for (text, h), out in reads.items():
        for font in ("sans", "mono"):
            idx[("A", text, font, "clean", h, L.LABEL_CONFIG)] = [{"i": i, "out": out} for i in range(n)]
    return idx


def test_alias_size_is_left_out_of_all_sizes_pools():
    # the LoFi size of a 2.0 mm label at 400 mm is 20.0 px = px20: the same images must not be counted twice
    pair = {"id": "t", "proc": "WL-1", "file": "x", "step": "s", "expected": "GAPDH-R 10uM",
            "lookalike": "GAPDH-F 10uM", "char_mm": 2.0, "dist_mm": 400.0, "variant": False,
            "sizes": {"lofi": 20.0, "stream": 7.39, "px20": 20.0}, "edit_distance_raw": 1, "edit_distance_norm": 1}
    idx = _fake_idx(pair, {("GAPDH-R 10uM", 20.0): "GAPDH-R 10uM", ("GAPDH-F 10uM", 20.0): "GAPDH-F 10uM",
                           ("GAPDH-R 10uM", 7.39): "GAPDH-R 1OuM", ("GAPDH-F 10uM", 7.39): ""})
    res = L.analyse_labels([pair], idx)
    cells = res["pairs"][0]["cells"]
    assert {c["size"] for c in cells} == {"lofi", "stream", "px20"}
    assert all(c.get("alias_of") == "lofi" for c in cells if c["size"] == "px20")
    assert not any(c.get("alias_of") for c in cells if c["size"] != "px20")
    bd = res["by_edit_distance"]["lev1"]
    assert bd["d=1 | all_sizes | clean"]["n"] == 2 * 6 * 2          # lofi + stream, both fonts; px20 not again
    assert bd["d=1 | px20 | clean"]["n"] == 2 * 6                    # the px20 class keeps its cells
    assert res["overall"]["confirm_lookalike"]["lev1"]["n"] == 2 * 6 * 2
    assert res["overall"]["noread_images"] == {**L.rate(12, 48), "images": 48, "worst_cells":
                                                res["overall"]["noread_images"]["worst_cells"]}
    assert res["flagged"][0]["cells"] == 4                             # distinct cells only
    assert res["correlated_frames"]["lev1"]["d=1 | all_sizes"]["per_frame"]["n"] == 24


def test_cluster_ci_widens_for_clustered_pairs():
    # 10 triplets, each with 2 ordered pairs that both repeat or both do not: the cluster interval is wider
    clus = [10, 5 * 4, 5 * 4, 10 * 4]                                   # k_t in {0, 2}, n_t = 2
    lo, hi = L.cluster_ci(10, 20, clus)
    w_lo, w_hi = L.rate(10, 20)["ci95"]
    assert lo < w_lo and hi > w_hi and lo >= 0 and hi <= 1
    r = L.same_wrong_repeat(["X", "X", "S1", "Y", "Z", "S1"], "S1")
    # triplet 1: X, X wrong -> 4 ordered pairs, 2 repeats; triplet 2: Y, Z wrong -> 4 pairs, 0 repeats
    assert r["k"] == 2 and r["n"] == 8 and r["cluster_sums"] == [2, 4, 8, 32]


def test_procedure_inputs():
    pairs = [p for p in L.label_pairs() if not p["variant"]]
    assert len(pairs) == 17                          # every object.lookalike step in assistant/procedures
    assert any(p["expected"] == "GAPDH-R 10uM" and p["lookalike"] == "GAPDH-F 10uM" for p in pairs)
    steps = sum(len(c["steps"]) for c in L.value_cases())
    assert steps == 19                               # every step with a value
    for p in pairs:
        for tier in ("lofi", "hifi"):
            assert 5 < p["sizes"][tier] < 100
    gap = next(p for p in pairs if p["expected"] == "GAPDH-R 10uM")
    assert abs(gap["sizes"]["lofi"] - 20.0) < 0.2     # 2.0 mm at 400 mm x 69.8 px/deg
    # One "stream" key when both designs share an HFOV; "stream_lofi" / "stream_hifi" otherwise (HiFi rev 2: 69 deg).
    assert abs(gap["sizes"].get("stream", gap["sizes"].get("stream_lofi")) - 7.39) < 0.05  # bench/README.md: 7.4 px, 1920 px stream


def test_seeds_are_per_cell_and_index():
    c = {"part": "A", "text": "S1", "style": "sans", "deg": "clean", "h": 12.0}
    a = L.sample_rng(c, 3).random()
    assert a == L.sample_rng(dict(c), 3).random()
    assert a != L.sample_rng(c, 4).random()
    assert a != L.sample_rng({**c, "h": 12.5}, 3).random()


# --------------------------------------------------------------------------------------------------- end to end
@pytest.mark.skipif(not D.have_tesseract(), reason="tesseract not installed")
def test_tiny_run_reads_and_analyses():
    cond = {"part": "A", "text": "GAPDH-F 10uM", "style": "sans", "deg": "clean", "h": 20.0}
    recs = L.run_job({"cond": cond, "i0": 0, "n": 3, "configs": [L.LABEL_CONFIG], "ssd_dir": None})
    recs += L.run_job({"cond": {**cond, "text": "GAPDH-R 10uM"}, "i0": 0, "n": 3, "configs": [L.LABEL_CONFIG],
                       "ssd_dir": None})
    assert len(recs) == 6 and all(r["config"] == L.LABEL_CONFIG for r in recs)
    pair = {"id": "t", "proc": "WL-1", "file": "x", "step": "s", "expected": "GAPDH-R 10uM",
            "lookalike": "GAPDH-F 10uM", "char_mm": 2.0, "dist_mm": 400.0, "variant": False,
            "sizes": {"px20": 20.0}, "edit_distance_raw": 1, "edit_distance_norm": 1}
    res = L.analyse_labels([pair], L.index(recs))
    cell = res["pairs"][0]["cells"][0]
    m = cell["matchers"]
    assert m["lev1"]["confirm_lookalike"]["n"] == 3
    # at 20 px DejaVu Sans reads these exactly, so lev1 confirms the lookalike and aware does not
    assert m["lev1"]["confirm_lookalike"]["k"] == 3 and m["aware"]["confirm_lookalike"]["k"] == 0
    assert m["lev1"]["confirm_lookalike_2of3"]["n"] == 1


@pytest.mark.skipif(not D.have_tesseract(), reason="tesseract not installed")
def test_tiny_value_run_with_eng():
    cond = {"part": "B", "text": "08.45", "style": "sans", "deg": "clean", "h": 24.0}
    recs = L.run_job({"cond": cond, "i0": 0, "n": 3, "configs": ["eng-adaptbin"], "ssd_dir": None})
    assert [D.norm_text(r["out"]) for r in recs] == ["08.45"] * 3
    # the x0.1 wrong volume, read perfectly: strict parsing rejects it, the 'fit' parser confirms it
    assert all(not L.within(L.parse(r["out"], "strict", "084.5"), 84.5, 0.5) for r in recs)
    assert all(L.within(L.parse(r["out"], "fit", "084.5"), 84.5, 0.5) for r in recs)
