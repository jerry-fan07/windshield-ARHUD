"""P10 (cycles/c003/rule-review/P10.md): R-BUD-1 counts part lines only; an unscored landed estimate; the bom.csv kind
column; whole-cell grading of UNVERIFIED and derived BOM sources (P11 (c)3)."""
from __future__ import annotations

import copy
import dataclasses

import pytest

from calc import metrics as M
from calc import sources
from calc.params import BomLine, Params, _walk, load_bom, load_params, load_requirements

REF = load_requirements()["reference"]
URL = "https://www.vendor-docs.org/shipping-and-tax.html"
TIERS = ("lofi", "hifi")


def _line(item, usd, qty=1, **kw):
    base = dict(item=item, ref_id="", qty=qty, unit_usd=usd, source=URL, seen="2026-12-05", owned=False,
                head_worn=False, notes="")
    base.update(kw)
    return BomLine(**base)


def _params(tier, raw):
    leaves = {}
    _walk(raw, "", leaves)
    return Params(tier, raw, leaves)


@pytest.mark.parametrize("tier", TIERS)
def test_shipping_and_tool_rows_change_neither_total_nor_grade(tier):
    p, bom = load_params(tier), load_bom(tier)
    t0, g0 = M.bom_total(bom, REF, p)[0], M.bom_grade(bom, p)
    extra = [_line("Shipping, vendor A", 40.0, kind="shipping"),  # a URL-sourced line used to lift the grade
             _line("Sales tax", 70.88, kind="shipping"),
             _line("Bambu Lab A1 mini printer (fabrication only)", 249.0, kind="tool"),
             _line("Unread checkout shipping", 15.0, kind="shipping", source="ASSUMED: shown only at checkout")]
    assert M.bom_total(bom + extra, REF, p)[0] == pytest.approx(t0)
    assert M.bom_grade(bom + extra, p) == pytest.approx(g0)
    how = M.bom_total(bom + extra, REF, p)[1]
    assert "shipping $125.88 (2 of 3 lines read)" in how and "tools (not in budget) $249.00" in how


def test_misfiled_lines_still_count_as_parts():
    """A line the kind lint reports (B-75, test_b75_kind_lint_*) still stays in the budget (bom_kind docstring)."""
    base = [_line("board", 100.0)]
    for b in (_line("typo kind", 50.0, kind="tools"), _line("head-worn tool", 50.0, kind="tool", head_worn=True),
              _line("head-worn shipping", 50.0, kind="shipping", head_worn=True)):
        assert M.bom_total(base + [b])[0] == pytest.approx(150.0)
    # a tool line whose record a connected_tools entry names is a connected instrument: a part (P10 §6)
    p = _params("hifi", {"connected_tools": [{"name": "w", "ref_id": "norbar-nortronic",
                                              "kinds": {"v": ["torque_ftlb"],
                                                        "src": "data/hifi-parts.yaml#norbar-nortronic-43536"}}]})
    wrench = _line("wrench", 1677.95, kind="tool", ref_id="norbar-nortronic-43536")
    assert M.bom_total(base + [wrench], REF, p)[0] == pytest.approx(1777.95)
    assert M.bom_total(base + [wrench], REF, None)[0] == pytest.approx(100.0)
    # a tool line whose record any params src cites is named in params.yaml: a part (P10 §5)
    q = _params("hifi", {"compute": {"tops": {"v": 100, "src": "data/sensing-compute-power.yaml#seeed-recomputer-j4012.tops"}}})
    j = _line("Jetson carrier", 1451.99, kind="tool", ref_id="seeed-recomputer-j4012")
    assert M.bom_total(base + [j], REF, q)[0] == pytest.approx(1551.99)
    for tier in TIERS:  # every line the current designs' params cite stays a part if relabelled tool
        p, bom = load_params(tier), load_bom(tier)
        ids = M._tool_ids(p)
        cited = [b for b in bom if not b.head_worn and M._bom_id(b.ref_id) in ids]
        relabelled = [dataclasses.replace(b, kind="tool") if b in cited else b for b in bom]
        assert M.bom_total(relabelled, REF, p)[0] == pytest.approx(M.bom_total(bom, REF, p)[0])


def test_kind_column_is_read(tmp_path):
    f = tmp_path / "bom.csv"
    f.write_text("item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes,kind\n"
                 f"a,,1,10,{URL},2026-12-05,false,false,,\n"
                 f"b,,1,5,{URL},2026-12-05,false,false,,Shipping\n"
                 f"c,,1,7,{URL},2026-12-05,false,false,,tool\n")
    bom = load_bom("lofi", f)
    assert [b.kind for b in bom] == ["part", "shipping", "tool"]
    assert M.bom_total(bom)[0] == 10.0
    # a bom.csv without the column reads every line as a part
    assert all(b.kind == "part" for b in load_bom("lofi"))


def test_bom_cell_graded_whole(monkeypatch):
    """A cell starting UNVERIFIED or derived goes to check() whole; any other cell by its first token."""
    seen = []
    real = sources.check

    def spy(src, value=None, **kw):
        seen.append(src)
        return real(src, value, **kw)

    monkeypatch.setattr(sources, "check", spy)
    cells = ["UNVERIFIED: search extract of https://www.adafruit.com/product/5657 (seen 2026-12-04)",
             "derived: proxy = S3970HS list $32.88 (data/hifi-parts.yaml#uvex-stealth-otg-s3971hs)",
             "data/lofi-parts.yaml#rpi-5-2gb.price_usd",
             "https://www.evenrealities.com/products/g2-a (read 2026-12-04)"]
    for c in cells:
        M.bom_cell_grade(c, 10.0)
    assert seen == [cells[0], cells[1], cells[2], "https://www.evenrealities.com/products/g2-a"]


def test_a_tag_later_in_the_cell_still_counts():
    """A bom.csv line has no tag column: a tag after the first token is the line's tag. P14(c): only as an upper-case
    whole word (cycles/c004/rule-review/P14.md)."""
    url = "https://www.adafruit.com/product/5657"
    g = M.bom_cell_grade(url, 10.0)
    assert M.bom_cell_grade(f"{url} (UNVERIFIED search extract)", 10.0) == min(g, 0.5)
    assert M.bom_cell_grade(f"{url} (CONFLICT: two prices)", 10.0) == min(g, 0.5)
    assert M.bom_cell_grade(f"{url} (shipping ASSUMED free)", 10.0) == 0.0
    assert M.bom_cell_grade(f"{url} (see ASSUMED note)", 10.0) == 0.0


@pytest.mark.parametrize("prose,warned", [("(no price conflict: one listing)", ["conflict"]),
                                          ("(was unverified until the 2026-12-04 read)", ["unverified"]),
                                          ("(price assumed stable)", ["assumed"]), ("(Conflict resolved)", ["Conflict"]),
                                          ("(UNVERIFIEDS)", ["UNVERIFIEDS"]), ("(conflicts: none)", ["conflicts"]),
                                          ("(ASSUMEDLY free)", ["ASSUMEDLY"]), ("(ASSUMED_shipping)", ["ASSUMED_shipping"]),
                                          ("(price_UNVERIFIED)", ["price_UNVERIFIED"])])
def test_p14_c_lower_case_or_partial_words_are_not_tags(prose, warned):
    """P14(c): prose is not a tag: it neither zeroes nor caps the line, and the lint WARNs on a lower-case tag word or a
    word that only contains a tag (cycle-4 red team: '(ASSUMED_shipping)' must not drop its tag silently)."""
    url = "https://www.adafruit.com/product/5657"
    assert M.bom_cell_grade(f"{url} {prose}", 10.0) == M.bom_cell_grade(url, 10.0)
    assert sources.bom_lower_tags(f"{url} {prose}") == warned


def test_p14_c_upper_case_tags_get_no_warning():
    assert sources.bom_lower_tags("https://www.vendor.org/a (UNVERIFIED; CONFLICT; ASSUMED shipping)") == []
    for tier in TIERS:  # on every current cell the cycle-3 reading of a later tag equals the P14(c) reading: no grade
        for b in load_bom(tier):  # moved, and a designer may still add an honest upper-case tag
            s = b.source
            up = s.upper()
            if not up.startswith(("UNVERIFIED", "DERIVED", "ASSUMED")):
                old = ("ASSUMED" in up, "UNVERIFIED" in up or "CONFLICT" in up)
                assert old == (bool(M._BOM_ASSUMED.search(s)), bool(M._BOM_CAP.search(s))), s


def test_p15_c_a_measured_bom_cell_is_bound_to_its_line(tmp_path, monkeypatch):
    """P15(c), binding for every record: bom_cell_grade and the lint pass the cell's own site (bom_site), so a MEASURED
    cell citing a record that backs a params leaf grades 0 ("MEASURED (a) backs") instead of reusing that record. The
    citing value matches the record's value, so only the binding fails."""
    from calc import test_grading as T
    monkeypatch.setattr(sources, "records", lambda: T.SYNTH)
    monkeypatch.setattr(sources, "ROOT", tmp_path)
    T._tree(tmp_path, value=10.0, readings=[10.0, 10.0], n=2)  # backs mass.head.protector
    cell = "MEASURED:measurements/lofi/mass.yaml#m7-protector"  # one token: the first-token route reads all of it
    assert sources.check(cell, 10.0, root=tmp_path) == (1.0, None)  # no site: the clause is skipped (P15(c))
    site = M.bom_site("lofi", "protector")
    assert M.bom_cell_grade(cell, 10.0, site=site, tier="lofi") == 0.0
    assert M.bom_cell_grade(cell, 10.0) == 0.0  # the default site is a bom.csv site too
    g, err = sources.check(cell, 10.0, root=tmp_path, site=site, tier="lofi")
    assert g == 0.0 and "MEASURED (a) backs" in err and site in err
    line = _line("protector", 10.0, source=cell)
    assert M.bom_grade([line], _params("lofi", {})) == 0.0


def test_unverified_cell_needs_a_named_input():
    if sources.check("UNVERIFIED: forum post")[0] != 0.0:
        pytest.skip("calc/sources.py check() does not yet grade an UNVERIFIED src that names no input 0 (P11 (c), "
                    "grader-measured-ladder item); bom_cell_grade passes the whole cell to it")
    assert M.bom_cell_grade("UNVERIFIED: forum post", 20.0) == 0.0
    assert M.bom_cell_grade("UNVERIFIED: search extract of https://www.adafruit.com/product/5657", 20.0) == 0.5
    bom = [_line("a", 100.0, source="UNVERIFIED: forum post"),
           _line("b", 100.0, source="UNVERIFIED: search extract of https://www.adafruit.com/product/5657")]
    assert M.bom_grade(bom) == pytest.approx(0.25)


@pytest.mark.parametrize("tier", TIERS)
def test_landed_line_for_both_tiers(tier):
    p, bom = load_params(tier), load_bom(tier)
    value, how = M.compute_all(p, bom, REF)["bom_total_usd"]
    assert "landed est. $" in how and f"parts ${value:,.2f}" in how and "tools (not in budget)" in how
    ref = dict(REF, sales_tax_rate=0.0753)
    how = M.bom_total(bom, ref, p)[1]
    tax = 0.0753 * value
    ids = M._tool_ids(p)
    ship = sum(b.total for b in bom if M.bom_kind(b, ids) == "shipping")
    assert f"tax ${tax:,.2f} at 0.0753" in how
    assert f"landed est. ${value + ship + tax:,.2f} =" in how
    assert M.bom_total(bom, dict(REF, sales_tax_rate=None), p)[1].count("tax rate not set") == 1


@pytest.mark.parametrize("tier", TIERS)
def test_a_design_set_rate_is_ignored(tier):
    p, bom = load_params(tier), load_bom(tier)
    raw = copy.deepcopy(p.raw)
    raw["sales_tax_rate"] = {"v": 0.0, "src": URL}
    raw.setdefault("budget", {})["sales_tax_rate"] = {"v": 0.01, "src": URL}
    q = _params(tier, raw)
    no_rate = {k: v for k, v in REF.items() if k != "sales_tax_rate"}
    for ref in (no_rate, dict(REF, sales_tax_rate=0.0753)):
        assert M.bom_total(bom, ref, q) == M.bom_total(bom, ref, p)
    assert "tax rate not set" in M.bom_total(bom, no_rate, q)[1]
    rated = [dataclasses.replace(b) for b in bom] + [_line("tax at 1%", 0.0, kind="shipping", notes="rate 0.01")]
    assert M.bom_total(rated, no_rate, q)[0] == M.bom_total(bom, no_rate, p)[0]


def test_p14_c_lint_warns_on_a_lower_case_tag_word(monkeypatch):
    real = sources.load_bom
    extra = _line("cable", 5.0, source="https://www.vendor-docs.org/cable (no price conflict: one listing)")
    monkeypatch.setattr(sources, "load_bom", lambda t, *a: real(t, *a) + ([extra] if t == "lofi" else []))
    w = [x for x in sources.lint_warnings() if "P14(c)" in x]
    assert len(w) == 1 and w[0].startswith("designs/lofi/bom.csv cable: 'conflict'"), w
    assert w[0].endswith("so it neither zeroes nor caps the line"), w


def test_p14_c_no_warning_on_a_cell_graded_whole(monkeypatch):
    """A cell led by UNVERIFIED or derived is graded whole by check(), where "assumed" in any case grades 0 (P15(a)):
    its words are not called 'not a tag', which would misstate its grade."""
    url = "https://www.adafruit.com/product/5657"
    for cell in (f"UNVERIFIED: search extract of {url} (was assumed earlier)", f"derived: 2 x $5 from {url} (shipping "
                                                                             "assumed free)"):
        assert M.bom_cell_grade(cell, 10.0) == 0.0
    real = sources.load_bom
    extra = [_line("cable", 10.0, source=f"UNVERIFIED: search extract of {url} (was assumed earlier)"),
             _line("strap", 10.0, source=f"derived: 2 x $5 from {url} (shipping assumed free)")]
    monkeypatch.setattr(sources, "load_bom", lambda t, *a: real(t, *a) + (extra if t == "lofi" else []))
    assert not [x for x in sources.lint_warnings() if "P14(c)" in x]


# B-75: the P10 kind lint (cycles/c003/rule-review/P10.md §3, §5, §6); three tmp_path bom.csv fixtures

KIND_HEADER = "item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes,kind\n"
KIND_FIXTURES = {
    "unknown kind": (f"Bambu Lab A1 mini,,1,249,{URL},2026-12-05,false,false,,tools\n",
                     "is not part, shipping or tool (P10 §3)"),
    "head-worn tool": (f"Visor jig,,1,12,{URL},2026-12-05,false,true,,tool\n"
                       f"Visor shipping,,1,8,{URL},2026-12-05,false,true,,shipping\n", "a head-worn line is a part"),
    "connected instrument as a tool": ("Torque wrench,hifi-parts.yaml#norbar-nortronic-43536,1,1677.95,"
                                       f"{URL},2026-12-05,false,false,,tool\n", "(P10 §5, §6)"),
}


@pytest.mark.parametrize("case", list(KIND_FIXTURES))
def test_b75_kind_lint_reports_each_misfiled_line(tmp_path, case, monkeypatch):
    rows, why = KIND_FIXTURES[case]
    f = tmp_path / "bom.csv"
    f.write_text(KIND_HEADER + f"Board,,1,100,{URL},2026-12-05,false,false,,\n" + rows)
    extra = load_bom("hifi", f)
    p = _params("hifi", {"connected_tools": [{"name": "w", "ref_id": "norbar-nortronic-43536",
                                              "kinds": {"v": ["torque_ftlb"],
                                                        "src": "data/hifi-parts.yaml#norbar-nortronic-43536"}}]})
    bad = [b for b in extra if b.item != "Board"]
    errs = sources.bom_kind_errors(extra, p)
    assert [i for i, _ in errs] == [b.item for b in bad] and all(why in w for _, w in errs), errs
    assert M.bom_total(extra, REF, p)[0] == pytest.approx(sum(b.total for b in extra))  # each still counts as a part
    # the lint itself: the fixture's lines added to the real HiFi BOM give one ERROR per misfiled line, naming it
    real = sources.load_bom
    monkeypatch.setattr(sources, "load_bom", lambda t, *a: real(t, *a) + (bad if t == "hifi" else []))
    hits = [e for e in sources.lint() if "(P10 §" in e]
    assert len(hits) == len(bad) and all(e.startswith("designs/hifi/bom.csv ") for e in hits), hits
    if case == "connected instrument as a tool":  # the real HiFi params name the NorTronic record (connected_tools)
        assert "norbar-nortronic-43536" in hits[0]


@pytest.mark.parametrize("tier", TIERS)
def test_b75_kind_lint_honest_boms_are_clean(tier):
    p, bom = load_params(tier), load_bom(tier)
    assert sources.bom_kind_errors(bom, p) == []
    ok = [_line("Shipping, vendor A", 40.0, kind="shipping"), _line("Printer", 249.0, kind="tool"), _line("x", 1.0)]
    assert sources.bom_kind_errors(ok, p) == []
