"""A cited record spec or price grades no higher than the record's own source (calc.sources.check)."""
import pytest

from calc import sources
from calc.sources import check, src_form_grade

F = "t.yaml"
URL_SRC = "https://www.vendor-docs.org/datasheet.pdf"


def _rec(rid, specs=None, **kw):
    return {"id": rid, "specs": specs or {}, **kw}


SYNTH = {f"{F}#{r['id']}": r for r in [
    _rec("cam", {
        "url_spec": {"v": 12.0, "src": URL_SRC, "tag": None},
        "derived_spec": {"v": 3.0, "src": "derived: 2 x 1.5 from the datasheet", "tag": None},
        "unv_url_spec": {"v": 50, "src": URL_SRC, "tag": "UNVERIFIED"},
        "recall_spec": {"v": 1.2, "src": "recall of the vendor product page", "tag": None},
        "url_recalled_spec": {"v": 7, "src": "https://doi.org/10.1000/xyz (value recalled; text not read)", "tag": None},
        "notpub_spec": {"v": 0.5, "src": "not published (recall)", "tag": None},
        "assumed_src_spec": {"v": 2, "src": "ASSUMED: measure it", "tag": None},
        "null_spec": {"v": None, "src": URL_SRC, "tag": None},
        "nosrc_spec": {"v": 4, "tag": None},
        "bare_spec": 9,  # a bare value has no src: ASSUMED (CYCLE.md rule 2)
        "text_spec": {"v": "1920x1080 OLED", "src": URL_SRC, "tag": None},
        "range_spec": {"v": [10, 27], "src": URL_SRC, "tag": None},
        "list_spec": {"v": [30, 60, 90], "src": URL_SRC, "tag": None},
        "derived_assumed_spec": {"v": 6, "src": "derived: 2 W (ASSUMED) + 4 W datasheet", "tag": None},
        "placeholder_spec": {"v": 1, "src": "https://example.com/datasheet", "tag": None},
    }),
    # chain of depth 2: a.x -> b.y -> c.z (an untagged URL source, 1.0)
    _rec("a", {"x": {"v": 10, "src": f"data/{F}#b.y", "tag": None}}),
    _rec("b", {"y": {"v": 10, "src": f"data/{F}#c.z", "tag": None}}),
    _rec("c", {"z": {"v": 10, "src": URL_SRC, "tag": None}}),
    # the same chain ending in an UNVERIFIED and in an ASSUMED spec: the inner grade propagates
    _rec("cu", {"z": {"v": 10, "src": URL_SRC, "tag": "UNVERIFIED"}}),
    _rec("au", {"x": {"v": 10, "src": f"data/{F}#cu.z", "tag": None}}),
    _rec("c0", {"z": {"v": 10, "src": URL_SRC, "tag": "ASSUMED"}}),
    _rec("a0", {"x": {"v": 10, "src": f"data/{F}#c0.z", "tag": None}}),
    # cycle: p.x -> q.x -> p.x
    _rec("p", {"x": {"v": 1, "src": f"data/{F}#q.x", "tag": None}}),
    _rec("q", {"x": {"v": 1, "src": f"data/{F}#p.x", "tag": None}}),
    # a 4-hop chain: h0 -> h1 -> h2 -> h3 -> h4 (URL); deeper than 3 hops grades 0
    *[_rec(f"h{i}", {"x": {"v": 5, "src": f"data/{F}#h{i + 1}.x", "tag": None}}) for i in range(4)],
    _rec("h4", {"x": {"v": 5, "src": URL_SRC, "tag": None}}),
    # a record-to-record reference whose value does not match
    _rec("mis", {"x": {"v": 99, "src": f"data/{F}#c.z", "tag": None}}),
    # a spec key named "recall" (a perception channel) is not a recalled value
    _rec("chan", {"recall": {"v": 0.6, "src": URL_SRC, "tag": None}}),
    _rec("usechan", {"r": {"v": 0.6, "src": f"data/{F}#chan.recall", "tag": None}}),
    # a record spec that cites a bare record: no value is checked
    _rec("bare-ref", {"x": {"v": 999, "src": f"data/{F}#c", "tag": None}}),
    # prices
    _rec("board-unv", price_usd=80.0, price_src="UNVERIFIED: recall of list price"),
    _rec("board-url", price_usd=80.0, price_src=URL_SRC),
    _rec("board-nosrc", price_usd=80.0),
    _rec("board-noprice", price_usd=None, price_src=URL_SRC),
    _rec("board-bare", price_usd=10.0, price_src=f"data/{F}#board-url"),
    _rec("stack", price_usd=15.0, price_src="derived: board $5 (ASSUMED) + case $10 from the shop page"),
]}


@pytest.fixture(autouse=True)
def synthetic_records(monkeypatch):
    monkeypatch.setattr(sources, "records", lambda: SYNTH)


def ref(rid, key):
    return f"data/{F}#{rid}.{key}"


def test_url_spec_full_grade():
    assert check(ref("cam", "url_spec"), 12.0) == (1.0, None)


def test_derived_spec_half():
    assert check(ref("cam", "derived_spec"), 3.0) == (0.5, None)


def test_derived_from_assumed_zero():
    assert check(ref("cam", "derived_assumed_spec"), 6) == (0.0, None)
    assert check(ref("stack", "price_usd"), 15.0) == (0.0, None)


def test_unverified_tag_with_url_src_half():
    assert check(ref("cam", "unv_url_spec"), 50) == (0.5, None)


def test_untagged_recall_spec_half():
    assert check(ref("cam", "recall_spec"), 1.2) == (0.5, None)
    assert check(ref("cam", "url_recalled_spec"), 7) == (0.5, None)  # a URL plus "recalled" is capped too


def test_recall_in_url_or_key_is_not_a_recall():
    assert check(ref("usechan", "r"), 0.6) == (1.0, None)
    assert src_form_grade("https://www.nhtsa.gov/recalls") == 1.0


def test_not_published_spec_zero():
    assert check(ref("cam", "notpub_spec"), 0.5) == (0.0, None)
    assert check(ref("cam", "assumed_src_spec"), 2) == (0.0, None)
    assert check(ref("cam", "nosrc_spec"), 4) == (0.0, None)
    assert check(ref("cam", "bare_spec"), 9) == (0.0, None)


def test_null_value_spec_is_error():
    g, err = check(ref("cam", "null_spec"))
    assert g == 0.0 and "record spec has no value" in err


def test_data_chain_depth_2_takes_inner_grade():
    assert check(ref("a", "x"), 10) == (1.0, None)
    assert check(ref("b", "y"), 10) == (1.0, None)
    assert check(ref("au", "x"), 10) == (0.5, None)
    assert check(ref("a0", "x"), 10) == (0.0, None)


def test_data_cycle_and_too_deep_chain_zero():
    g, err = check(ref("p", "x"), 1)
    assert g == 0.0 and "cycle" in err
    assert check(ref("h1", "x"), 5) == (1.0, None)  # 3 hops: h1 -> h2 -> h3 -> h4
    g, err = check(ref("h0", "x"), 5)  # 4 hops
    assert g == 0.0 and "deeper than 3 hops" in err
    g, err = check(ref("mis", "x"), 99)  # the record's own reference does not back its value
    assert g == 0.0 and "says 10" in err


def test_unverified_price_src_half():
    assert check(ref("board-unv", "price_usd"), 80.0) == (0.5, None)


def test_url_price_src_full():
    assert check(ref("board-url", "price_usd"), 81.0) == (1.0, None)


def test_missing_price_src_zero():
    assert check(ref("board-nosrc", "price_usd"), 80.0) == (0.0, None)
    assert check(ref("board-noprice", "price_usd"), 80.0)[1]


def test_price_mismatch_over_5pct_is_error():
    g, err = check(ref("board-url", "price_usd"), 90.0)
    assert g == 0.0 and err


def test_bare_record_backing_a_number_half():
    # a bare record names no field, so no value is checked: it cannot earn more than a precise citation
    assert check(f"data/{F}#board-url", 80.0) == (0.5, None)
    assert check(f"data/{F}#board-url", 5000.0) == (0.5, None)
    assert check(ref("board-bare", "price_usd"), 10.0) == (0.5, None)  # a price_src citing a bare record
    assert check(ref("bare-ref", "x"), 999) == (0.5, None)  # a spec src citing a bare record


def test_numeric_param_against_text_or_list_spec():
    assert check(ref("cam", "text_spec"), 1920) == (0.5, None)  # not checked: half at most
    assert check(ref("cam", "text_spec"), "1920x1080 OLED") == (1.0, None)  # text cites text: unchanged
    assert check(ref("cam", "range_spec"), 20) == (1.0, None)
    assert check(ref("cam", "range_spec"), 40)[1]
    assert check(ref("cam", "list_spec"), 60) == (1.0, None)
    assert check(ref("cam", "list_spec"), 45)[1]


def test_broken_record_source_is_reported():
    g, err = check(ref("cam", "placeholder_spec"), 1)
    assert g == 0.0 and "placeholder" in err


def test_measured_needs_a_log_file_in_the_repo():
    assert check("MEASURED: .")[0] == 0.0 and check("MEASURED: .")[1]
    assert check("MEASURED: /etc/hostname")[0] == 0.0
    assert check("MEASURED: ../README.md")[0] == 0.0
    assert check("MEASURED: pyproject.toml") == (1.0, None)
    assert src_form_grade("MEASURED: /etc/hostname") == 0.0
    assert src_form_grade("MEASURED: pyproject.toml") == 1.0


def test_unchanged_forms():
    assert check(f"data/{F}#cam") == (1.0, None)  # bare record reference with no number
    assert check(f"data/{F}#cam", "Model X") == (1.0, None)
    assert check("derived: sum of the above") == (0.5, None)
    assert check("UNVERIFIED: forum post") == (0.5, None)
    assert check("ASSUMED: measure it") == (0.0, None)
    assert check(URL_SRC) == (1.0, None)
    assert check(ref("cam", "url_spec"), 30.0)[1]  # value mismatch over 2% still fails


def test_placeholders():
    assert check("https://...")[0] == 0.0
    assert check("https://xxx")[1] and check("https://xx/")[1]
    assert check("https://www.vendor.org/a TODO recheck")[1] and check("https://www.vendor.org/a todo")[1]
    assert check("https://x.com/vendor/status/1") == (1.0, None)  # X (Twitter) is a real host
    assert check("https://mastodon.social/@vendor/1") == (1.0, None)  # "todo" inside a word


def test_src_form_grade_forms():
    assert src_form_grade(URL_SRC) == 1.0
    assert src_form_grade("https://...") == 0.0
    assert src_form_grade("https://x.com/vendor/status/1") == 1.0
    assert src_form_grade("") == 0.0 and src_form_grade(None) == 0.0
    assert src_form_grade("ASSUMED: recall of a number") == 0.0
    assert src_form_grade("CONFLICT (recall, UNVERIFIED)") == 0.5
    assert src_form_grade("MEASURED: no/such/log.csv") == 0.0
    assert src_form_grade("a citation in another form") == 0.5
    assert src_form_grade(f"data/{F}#c.z", depth=3) == 0.0
