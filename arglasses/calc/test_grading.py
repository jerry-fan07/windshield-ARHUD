"""Grading rules in calc.sources: a cited record spec or price grades no higher than the record's own source;
P2(a) valid measurements and P1's DRYRUN rule; the P2(b) integration ladder; P11(c) named inputs
(cycles/c003/rule-review/P2.md, P11.md, P1.md); P15 (cycles/c004/rule-review/P15.md): UNVERIFIED graded like derived,
the true/false record form, the `backs:` binding, the non-inputs and the STRICT_DERIVED flip. Measurement fixtures live
in tmp_path, never in the repo."""
import datetime as dt

import pytest
import yaml

from calc import sources
from calc.params import ROOT, Leaf, Params, load_params
from calc.sources import check, leaf_grade, measurement, src_form_grade

REAL_RECORDS = sources.records  # the repo's data/ records, for the tests that read the real params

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
    # a measuring instrument (P2(a) instrument field) and data specs whose own src is a measurement
    _rec("scale", {"resolution_g": {"v": 0.1, "src": URL_SRC, "tag": None}}),
    _rec("meas", {"mass_g": {"v": 43.0, "src": "MEASURED: measurements/lofi/mass.yaml#m7-protector", "tag": None},
                  "bad_mass_g": {"v": 43.0, "src": "MEASURED: README.md", "tag": None}}),
    _rec("meas-hop", {"mass_g": {"v": 43.0, "src": f"data/{F}#meas.mass_g", "tag": None}}),
    # a hop with a note after the reference: check() and the ladder exemption both follow its first token
    _rec("meas-hop2", {"mass_g": {"v": 43.0, "src": f"data/{F}#meas.mass_g (re-read 2026-12-05)", "tag": None}}),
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


def test_unchanged_forms():
    assert check(f"data/{F}#cam") == (1.0, None)  # bare record reference with no number
    assert check(f"data/{F}#cam", "Model X") == (1.0, None)
    assert check("derived: sum of the above") == (0.0, None)  # STRICT_DERIVED (P15): a derived: naming no input
    assert check("UNVERIFIED: forum post") == (0.0, None)  # P11(c): an UNVERIFIED src naming no input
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


# ---------------------------------------------------------------------------------------------------------------------
# P2(a): a valid measurement (calc.sources.measurement), and P1's DRYRUN rule. Fixtures in tmp_path only.

MEAS = "MEASURED: measurements/lofi/mass.yaml#m7-protector"
MEAS_HIFI = "MEASURED: measurements/hifi/mass.yaml#m7-protector"
BOM_HEADER = "item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes\n"
TODAY = dt.date.today()
YESTERDAY = (TODAY - dt.timedelta(days=1)).isoformat()
WEEK_AGO = (TODAY - dt.timedelta(days=7)).isoformat()
DESIGN_MD = {
    "lofi": "## 8. First measurements\n\n- M7: weigh the protector on a 0.1 g scale (replaces mass.head.protector).\n"
            "- M23: retention, 20 shakes + 20 bends, pass = no movement (backs safety.retained).\n",
    "hifi": "## 9. Measurements\n\n- FM-7: weigh the goggle. Hardware: 2x Seeed Grove M2 screw packs.\n",
}


def _tree(root, head="", units=None, units_head="", bom_ref="lofi-parts.yaml#mcr-safety-og110af", readings_file=None,
          tier="lofi", design_md=None, **over):
    """A complete measurement fixture under root (LoFi by default). over replaces record fields; a value None deletes
    the field. The record backs mass.head.protector (P15(c)) unless over says otherwise."""
    (root / "designs" / tier).mkdir(parents=True, exist_ok=True)
    (root / "designs" / tier / "design.md").write_text(DESIGN_MD[tier] if design_md is None else design_md)
    (root / "designs" / tier / "bom.csv").write_text(
        BOM_HEADER + "MCR OG110AF,lofi-parts.yaml#mcr-safety-og110af,1,7.0,https://www.vendor.org/a,2026-12-04,"
                     "false,true,\n")
    m = root / "measurements" / tier
    m.mkdir(parents=True, exist_ok=True)
    if units is None:
        units = [{"id": "lofi-protector-1", "bom_ref": bom_ref, "acquired": f"vendor order 123, {WEEK_AGO}",
                  "serial": "lot 4471"}]
    (m / "units.yaml").write_text(units_head + yaml.safe_dump(units, sort_keys=False))
    rec = dict(id="m7-protector", value=43.0, unit="g", stat="mean", readings=[42.9, 43.0, 43.1], n=3,
               method="M7" if tier == "lofi" else "FM-7", instrument=f"data/{F}#scale", unit_id="lofi-protector-1",
               date=YESTERDAY, by="builder A", backs="mass.head.protector")
    if readings_file is not None:
        name, text = readings_file
        (m / name).write_text(text)
        rec["readings"] = name
    for k, v in over.items():
        if v is None:
            rec.pop(k, None)
        else:
            rec[k] = v
    (m / "mass.yaml").write_text(head + yaml.safe_dump([rec], sort_keys=False))
    return root


def test_complete_measurement_grades_full(tmp_path):
    _tree(tmp_path)
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)
    assert check(MEAS, 43.8, root=tmp_path) == (1.0, None)  # the citing value within 2%
    assert measurement(MEAS, 43.0, root=tmp_path) == (1.0, None)
    assert measurement(MEAS, root=tmp_path, cite=False) == (1.0, None)  # the record alone
    assert check(MEAS, 43.0, root=tmp_path, scope="model")[0] == 0.0  # model.yaml uses measurements/pilot/ only


@pytest.mark.parametrize("src", ["MEASURED: pyproject.toml", "MEASURED: README.md", "MEASURED: .",
                                 "MEASURED: ../README.md", "MEASURED: /etc/hostname",
                                 "MEASURED: eval/score.py ran it in my head"])
def test_repo_files_are_not_measurements(src):
    g, err = check(src, 1.0)
    assert g == 0.0 and "MEASURED (a) form" in err
    assert src_form_grade(src) == 0.0


def test_bench_output_is_not_a_measurement(tmp_path):
    (tmp_path / "bench" / "results").mkdir(parents=True)
    (tmp_path / "bench" / "results" / "ocr.json").write_text("{}")
    g, err = check("MEASURED: bench/results/ocr.json", 1.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) form" in err and "derived:" in err


@pytest.mark.parametrize("head", ["DRYRUN\n", "DRYRUN mock backend, 2026-12-05\n", "# DRYRUN\n", "\ufeff# DRYRUN\n",
                                  "\ufeffDRYRUN\n"])
def test_dryrun_record_file_grades_zero(tmp_path, head):
    _tree(tmp_path, head=head)
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err


def test_dryrun_readings_or_units_file_grades_zero(tmp_path):
    _tree(tmp_path, readings_file=("m7.txt", "DRYRUN\n42.9\n43.0\n43.1\n"))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err
    _tree(tmp_path, units_head="DRYRUN\n")
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err


def _record():
    return dict(value=43.0, unit="g", stat="mean", readings=[42.9, 43.0, 43.1], n=3, method="M7",
                instrument=f"data/{F}#scale", unit_id="lofi-protector-1", date=YESTERDAY, by="builder A")


def test_dryrun_key_flag_grades_zero(tmp_path):
    """The build/ dry-run tools print JSON {"DRYRUN": true, ...}; JSON is YAML, so a flag key counts as the header."""
    import json
    _tree(tmp_path)
    f = tmp_path / "measurements" / "lofi" / "mass.yaml"
    f.write_text(json.dumps({"DRYRUN": True, "m7-protector": _record()}, indent=1))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err
    f.write_text(yaml.safe_dump([{"id": "m7-protector", "dryrun": "yes", **_record()}], sort_keys=False))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err  # the record itself is flagged
    _tree(tmp_path, units=_unit(DRYRUN=True))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "P1 DRYRUN" in err  # the unit entry is flagged
    _tree(tmp_path)
    f.write_text("dryrun: false\n" + yaml.safe_dump({"m7-protector": _record()}, sort_keys=False))
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)  # an explicit "not a dry run" is no DRYRUN header


def test_readings_file_may_not_link_outside(tmp_path):
    import os
    _tree(tmp_path)
    outside = tmp_path / "elsewhere.txt"
    outside.write_text("42.9\n43.0\n43.1\n")
    os.symlink(outside, tmp_path / "measurements" / "lofi" / "m7.txt")
    _tree(tmp_path, readings="m7.txt")
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) readings" in err


@pytest.mark.parametrize("field", sources.MEAS_FIELDS)
def test_missing_field_grades_zero(tmp_path, field):
    _tree(tmp_path, **{field: None})
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) fields" in err and field in err


def test_stat_must_match_value_within_1pct(tmp_path):
    _tree(tmp_path, value=43.5)  # mean(readings) = 43.0, 1.2% away
    g, err = check(MEAS, 43.5, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) stat" in err
    _tree(tmp_path, value=43.3)  # 0.7% away
    assert check(MEAS, 43.3, root=tmp_path) == (1.0, None)


@pytest.mark.parametrize("stat,value", [("median", 43.0), ("min", 42.9), ("max", 43.1), ("p95", 43.08)])
def test_each_stat(tmp_path, stat, value):
    _tree(tmp_path, stat=stat, value=value)
    assert check(MEAS, value, root=tmp_path) == (1.0, None)


def test_p95_is_linear_interpolation():
    assert sources.STATS["p95"]([float(x) for x in range(1, 21)]) == pytest.approx(19.05)  # numpy's default


def test_unknown_stat_and_n_mismatch(tmp_path):
    _tree(tmp_path, stat="mode")
    assert "MEASURED (a) stat" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, n=4)
    assert "MEASURED (a) n" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, readings=[42.9, "43"])
    assert "MEASURED (a) readings" in check(MEAS, 43.0, root=tmp_path)[1]


def test_readings_file_in_the_same_directory(tmp_path):
    _tree(tmp_path, readings_file=("m7.txt", "# scale lot 9\n42.9\n\n43.0\n43.1\n"))
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)
    _tree(tmp_path, readings_file=("m7.txt", "42.9\nabout 43\n"))
    assert "MEASURED (a) readings" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, readings="../lofi/m7.txt")
    assert "MEASURED (a) readings" in check(MEAS, 43.0, root=tmp_path)[1]


def test_unit_id_must_be_listed_in_units_yaml(tmp_path):
    _tree(tmp_path, unit_id="lofi-protector-2")
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) unit_id" in err
    _tree(tmp_path, units=[{"id": "lofi-protector-1", "bom_ref": "lofi-parts.yaml#mcr-safety-og110af",
                            "serial": "lot 4471"}])
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) acquired" in err


def _unit(**kw):
    u = {"id": "lofi-protector-1", "bom_ref": "lofi-parts.yaml#mcr-safety-og110af",
         "acquired": f"Acme order 9, {WEEK_AGO}", "serial": "lot 4471"}
    u.update(kw)
    return [{k: v for k, v in u.items() if v is not None}]


@pytest.mark.parametrize("acq", ["TBD", "not yet", "TODO", False, "no", WEEK_AGO, dt.date.fromisoformat(WEEK_AGO),
                                 f"pending, {WEEK_AGO}", f"expected {WEEK_AGO} from Acme"])
def test_acquired_must_give_vendor_and_date_or_owned(tmp_path, acq):
    """P2(a): an `acquired` field is 'vendor and date, or owned'; presence alone is not enough."""
    _tree(tmp_path, units=_unit(acquired=acq))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) acquired" in err


def test_acquired_owned_or_dated_and_measured_after_delivery(tmp_path):
    for acq in ("owned", "Owned (site stock, asset 77)", f"Acme order 9, {WEEK_AGO}", f"{YESTERDAY} Acme order 9"):
        _tree(tmp_path, units=_unit(acquired=acq))
        assert check(MEAS, 43.0, root=tmp_path) == (1.0, None), acq
    _tree(tmp_path, units=_unit(acquired=f"Acme order 9, {(TODAY + dt.timedelta(days=3)).isoformat()}"))
    assert "MEASURED (a) acquired" in check(MEAS, 43.0, root=tmp_path)[1]  # not delivered yet
    _tree(tmp_path, units=_unit(acquired=f"Acme order 9, {YESTERDAY}"), date=WEEK_AGO)
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED P1 delivery" in err  # measured before the unit arrived


@pytest.mark.parametrize("serial", [None, "", "  ", False])
def test_unit_must_name_a_serial(tmp_path, serial):
    """CYCLE.md (P1): a valid log names the unit serial."""
    _tree(tmp_path, units=_unit(serial=serial) if serial is not None else _unit(serial=None))
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED P1 serial" in err
    _tree(tmp_path, units=_unit(serial=4471))  # a numeric serial is a serial
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)


def test_bom_ref_must_be_a_bom_ref_id(tmp_path):
    _tree(tmp_path, bom_ref="lofi-parts.yaml#some-other-protector")
    g, err = check(MEAS, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) bom_ref" in err
    _tree(tmp_path, bom_ref="mcr-safety-og110af")  # ids compared after any '<file>.yaml#' prefix
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)


def test_citing_value_must_be_within_2pct(tmp_path):
    _tree(tmp_path)
    for v in (44.0, 42.0, None, "43 g"):
        g, err = check(MEAS, v, root=tmp_path)
        assert g == 0.0 and "MEASURED (a) citing value" in err
    g, err = check(MEAS, True, root=tmp_path)  # P15(b): check() with no citing site never accepts a true/false value
    assert g == 0.0 and "MEASURED (b) true/false" in err


# P15(b) true/false leaves and P15(c) backs (cycles/c004/rule-review/P15.md)

RET = "MEASURED: measurements/lofi/mass.yaml#m23-retained"
PASS40 = dict(id="m23-retained", value=1, unit="pass", stat="min", readings=[1] * 40, n=40, method="M23",
              backs="safety.retained")


def test_p15_b_true_false_leaf_passing_record(tmp_path):
    """(b) pass: readings [1]*40, n 40, stat min, value 1, method M23, backs safety.retained and a design.md line naming
    M23 and safety.retained: the true leaf grades 1.0. (Replaces the cycle-3 "a true/false leaf cannot cite MEASURED".)"""
    _tree(tmp_path, **PASS40)
    assert leaf_grade(Leaf("safety.retained", True, RET, None), root=tmp_path) == (1.0, None)
    _tree(tmp_path, **dict(PASS40, value=0, readings=[1] * 39 + [0]))  # a failed trial: value 0 backs v false
    assert leaf_grade(Leaf("safety.retained", False, RET, None), root=tmp_path) == (1.0, None)
    # a MEASURED named inside a derived: text is not bound (cite=False, capped at 0.5)
    assert check(f"derived: M23 passed, {RET}", True, root=tmp_path) == (0.5, None)


@pytest.mark.parametrize("case,leaf,over,want", [
    ("v false", ("safety.retained", False), {}, "MEASURED (b) value"),
    ("stat max", ("safety.retained", True), {"stat": "max"}, "MEASURED (b) stat"),
    ("a single 0 reading with value 1", ("safety.retained", True), {"readings": [1] * 39 + [0]}, "MEASURED (a) stat"),
    ("YAML true readings", ("safety.retained", True), {"readings": [True] * 40}, "MEASURED (a) readings"),
    ("a reading of 2", ("safety.retained", True), {"readings": [1] * 39 + [2]}, "MEASURED (b) readings"),
    ("value 2", ("safety.retained", True), {"value": 2, "readings": [2] * 40}, "MEASURED (b) value"),
    ("backs missing", ("safety.retained", True), {"backs": None}, "MEASURED (a) backs"),
    ("backs safety.cleanable", ("safety.retained", True), {"backs": "safety.cleanable"}, "MEASURED (a) backs"),
    ("cited by safety.cleanable", ("safety.cleanable", True), {}, "MEASURED (a) backs"),
    ("no design.md line", ("safety.retained", True), {"design_md": "- M23: retention\n- safety.retained\n"},
     "MEASURED (b) design.md"),
    ("site ai.policy.trust_sequence", ("ai.policy.trust_sequence", True), {"backs": "ai.policy.trust_sequence"},
     "MEASURED (b) site"),
    ("site safety.z87", ("safety.z87", True), {"backs": "safety.z87"}, "MEASURED (b) site"),
])
def test_p15_b_true_false_failing_records(tmp_path, case, leaf, over, want):
    """(b) fail: each case grades 0 and names its clause."""
    _tree(tmp_path, **dict(PASS40, **over))
    g, err = leaf_grade(Leaf(leaf[0], leaf[1], RET, None), root=tmp_path)
    assert g == 0.0 and err and want in err, (case, err)


def test_p15_b_safety_z87_stays_false(tmp_path, monkeypatch):
    """(b)3 and P12: a 0/1 record citing site safety.z87 never makes metrics.z87 true."""
    from calc import metrics as M
    from calc.params import load_bom
    monkeypatch.setattr(sources, "records", REAL_RECORDS)
    p = load_params("lofi")
    raw = dict(p.raw, safety=dict(p.raw["safety"], z87={"v": True, "src": RET}))
    leaves = {}
    from calc.params import _walk
    _walk(raw, "", leaves)
    v, how = M.z87(Params("lofi", raw, leaves), load_bom("lofi"))
    assert v is False and "(P12)" in how


def test_p15_b_ai_policy_through_a_data_hop(tmp_path, monkeypatch):
    """(b)3 and (b)4 hold for the params leaf, not only for the site that cites the record: a true/false leaf under
    ai.policy. that cites a data/ spec whose own src is a 0/1 record grades 0 ("MEASURED (b) site"), and the design.md
    line must name the leaf's dotted path as well as the data/ spec the record backs (cycle-4 red team)."""
    hop = ref("pol", "policy_ok")
    monkeypatch.setattr(sources, "records", lambda: {**SYNTH, f"{F}#pol": _rec("pol", {
        "policy_ok": {"v": True, "src": RET, "tag": None}})})
    both = f"- M23: retention, 20 shakes + 20 bends (backs {hop}, cited by safety.retained and ai.policy.trust_sequence)\n"
    _tree(tmp_path, **dict(PASS40, backs=hop), design_md=both)
    g, err = leaf_grade(Leaf("ai.policy.trust_sequence", True, hop, None), root=tmp_path)
    assert g == 0.0 and "MEASURED (b) site" in err and "ai.policy.trust_sequence" in err, err
    assert leaf_grade(Leaf("safety.retained", True, hop, None), root=tmp_path) == (1.0, None)
    # named inside a derived: text the spec is an input, not the leaf's citation: graded as the spec, capped at 0.5
    assert leaf_grade(Leaf("ai.policy.trust_sequence", True, f"derived: as {hop} records", None),
                      root=tmp_path) == (0.5, None)
    # the record alone, as lint checks the data spec (no params leaf): a line naming M23 and the spec suffices
    assert measurement(RET, True, root=tmp_path, site=hop) == (1.0, None)
    # a line naming M23 and the spec but not the leaf: the leaf grades 0 ((b)4 names the leaf's dotted path)
    _tree(tmp_path, **dict(PASS40, backs=hop), design_md=f"- M23: retention (backs {hop})\n")
    g, err = leaf_grade(Leaf("safety.retained", True, hop, None), root=tmp_path)
    assert g == 0.0 and "MEASURED (b) design.md" in err and "safety.retained" in err, err
    assert measurement(RET, True, root=tmp_path, site=hop) == (1.0, None)


def test_p15_b_check_with_no_site_never_accepts_true_false(tmp_path):
    _tree(tmp_path, **PASS40)
    for v in (True, False):
        g, err = check(RET, v, root=tmp_path)
        assert g == 0.0 and "MEASURED (b) true/false" in err
    assert measurement(RET, root=tmp_path, cite=False) == (1.0, None)  # the record alone is valid


def test_p15_c_numeric_backs(tmp_path):
    """(c) A numeric leaf with a matching backs grades 1.0; a leaf of v 0 citing a value-0 record that backs another
    path grades 0; check(MEAS, 43.0) with no site is unchanged."""
    _tree(tmp_path)  # backs mass.head.protector
    assert leaf_grade(Leaf("mass.head.protector", 43.0, MEAS, None), root=tmp_path) == (1.0, None)
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)
    g, err = leaf_grade(Leaf("mass.head.camera", 43.0, MEAS, None), root=tmp_path)
    assert g == 0.0 and "MEASURED (a) backs" in err
    _tree(tmp_path, value=0.0, readings=[0.0, 0.0], n=2, stat="min", backs="power.items.spare")
    g, err = leaf_grade(Leaf("power.items.fan", 0.0, MEAS, None), root=tmp_path)
    assert g == 0.0 and "MEASURED (a) backs" in err
    assert leaf_grade(Leaf("power.items.spare", 0.0, MEAS, None), root=tmp_path) == (1.0, None)


def test_p15_c_data_spec_site(tmp_path):
    """(c) A data/ spec whose own src is MEASURED binds the record to that spec, data/<file>.yaml#<id>.<spec_key>."""
    _tree(tmp_path, backs=f"data/{F}#meas.mass_g")
    assert check(ref("meas", "mass_g"), 43.0, root=tmp_path) == (1.0, None)
    _tree(tmp_path)  # backs mass.head.protector, not the spec
    g, err = check(ref("meas", "mass_g"), 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) backs" in err


def test_method_instrument_and_date(tmp_path):
    _tree(tmp_path, method="M99")  # not in design.md
    assert "MEASURED (a) method" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, method="weighed it")
    assert "MEASURED (a) method" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, instrument="a kitchen scale")
    assert "MEASURED (a) instrument" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, instrument="scale")  # a bare record id that resolves
    assert check(MEAS, 43.0, root=tmp_path) == (1.0, None)
    _tree(tmp_path, date=(dt.date.today() + dt.timedelta(days=1)).isoformat())
    assert "MEASURED (a) date" in check(MEAS, 43.0, root=tmp_path)[1]
    _tree(tmp_path, date="last Tuesday")
    assert "MEASURED (a) date" in check(MEAS, 43.0, root=tmp_path)[1]


def test_method_id_is_the_tiers_own(tmp_path):
    """HiFi methods are FM-<n>; an 'M2' found in HiFi design.md is a screw size, not a method."""
    _tree(tmp_path, tier="hifi")
    assert check(MEAS_HIFI, 43.0, root=tmp_path) == (1.0, None)
    _tree(tmp_path, tier="hifi", method="M2")
    g, err = check(MEAS_HIFI, 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) method" in err
    _tree(tmp_path, method="FM-7")  # LoFi methods are M<n>
    assert "MEASURED (a) method" in check(MEAS, 43.0, root=tmp_path)[1]


def test_form_and_record_lookup(tmp_path):
    _tree(tmp_path)
    for src in ("MEASURED: measurements/lofi/mass.yaml", "MEASURED: measurements/lofi/mass.yaml#m7-protector (M7)",
                "MEASURED: measurements/midfi/mass.yaml#m7-protector", "MEASURED: measurements/lofi/mass.csv#m7"):
        assert "MEASURED (a) form" in check(src, 43.0, root=tmp_path)[1]
    assert "MEASURED (a) record" in check("MEASURED: measurements/lofi/mass.yaml#m8", 43.0, root=tmp_path)[1]
    assert "MEASURED (a) record" in check("MEASURED: measurements/lofi/none.yaml#m7", 43.0, root=tmp_path)[1]


def test_data_spec_with_measured_src(tmp_path):
    _tree(tmp_path, backs=f"data/{F}#meas.mass_g")
    assert check(ref("meas", "mass_g"), 43.0, root=tmp_path) == (1.0, None)
    assert check(ref("meas-hop", "mass_g"), 43.0, root=tmp_path) == (1.0, None)
    g, err = check(ref("meas", "bad_mass_g"), 43.0, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) form" in err


def test_model_yaml_measured_sits_under_pilot(tmp_path):
    pilot = tmp_path / "measurements" / "pilot" / "lofi"
    pilot.mkdir(parents=True)
    (pilot / "summary.json").write_text('{"recall": 0.8}\n')
    src = "MEASURED: measurements/pilot/lofi/summary.json"
    assert check(src, 0.8, root=tmp_path, scope="model") == (sources.PILOT_FORM_GRADE, None)
    assert "MEASURED (a) form" in check(src, 0.8, root=tmp_path)[1]  # never for a design or data value
    assert "model.yaml clause" in check("MEASURED: measurements/pilot/lofi/none.json", 0.8, root=tmp_path,
                                        scope="model")[1]
    assert "model.yaml clause" in check("MEASURED: README.md", 0.8, scope="model")[1]
    (pilot / "dry.json").write_text("DRYRUN\n{}\n")
    assert "P1 DRYRUN" in check("MEASURED: measurements/pilot/lofi/dry.json", 0.8, root=tmp_path, scope="model")[1]
    # leaf_grade grades a top-level model.yaml key in the model scope
    (tmp_path / "assistant" / "sim").mkdir(parents=True)
    (tmp_path / "assistant" / "sim" / "model.yaml").write_text(yaml.safe_dump({"f_still": {"v": 0.8, "src": src}}))
    assert leaf_grade(Leaf("f_still", 0.8, src, None), root=tmp_path) == (sources.PILOT_FORM_GRADE, None)


# ---------------------------------------------------------------------------------------------------------------------
# P2(b): the integration ladder


@pytest.mark.parametrize("path", ["latency.fast.ocr_detect", "latency.vlm.prefill", "tracking.motion_to_photon_ms",
                                  "mass.head.camera", "power.items.compute", "power.battery_wh",
                                  "power.conversion_eff", "audio.asr_noise_dba"])
def test_ladder_caps_url_and_data_chain(path):
    assert leaf_grade(Leaf(path, 12.0, URL_SRC, None)) == (0.75, None)
    assert leaf_grade(Leaf(path, 12.0, ref("cam", "url_spec"), None)) == (0.75, None)  # a data/ spec citing a URL
    assert leaf_grade(Leaf(path, 10, ref("a", "x"), None)) == (0.75, None)  # a 3-record chain ending in a URL
    assert leaf_grade(Leaf(path, 3.0, ref("cam", "derived_spec"), None)) == (0.5, None)  # derived: unchanged
    assert leaf_grade(Leaf(path, 3.0, "derived: x from https://www.vendor.org/a", None)) == (0.5, None)
    assert leaf_grade(Leaf(path, 12.0, URL_SRC, "UNVERIFIED")) == (0.5, None)
    assert leaf_grade(Leaf(path, 12.0, "ASSUMED: weigh it", None)) == (0.0, None)


def test_ladder_lifts_for_a_valid_measurement(tmp_path):
    for path in ("mass.head.protector", "power.battery_wh"):
        _tree(tmp_path, backs=path)  # P15(c): the record backs the leaf that cites it
        assert leaf_grade(Leaf(path, 43.0, MEAS, None), root=tmp_path) == (1.0, None)
        _tree(tmp_path, backs=f"data/{F}#meas.mass_g")  # through a data/ spec, the record backs the spec
        assert leaf_grade(Leaf(path, 43.0, ref("meas", "mass_g"), None), root=tmp_path) == (1.0, None)
        assert leaf_grade(Leaf(path, 43.0, ref("meas-hop", "mass_g"), None), root=tmp_path) == (1.0, None)
    g, err = leaf_grade(Leaf("mass.head.protector", 43.0, "MEASURED: README.md", None))
    assert g == 0.0 and "MEASURED (a) form" in err


def test_ladder_lift_follows_the_first_token_of_a_hop(tmp_path):
    _tree(tmp_path, backs=f"data/{F}#meas.mass_g")
    assert check(ref("meas-hop2", "mass_g"), 43.0, root=tmp_path) == (1.0, None)
    assert leaf_grade(Leaf("mass.head.protector", 43.0, ref("meas-hop2", "mass_g"), None), root=tmp_path) == (1.0, None)


def _params_file(root, tier, src, v=43.0):
    (root / "designs" / tier).mkdir(parents=True, exist_ok=True)
    (root / "designs" / tier / "params.yaml").write_text(
        yaml.safe_dump({"mass": {"head": {"protector": {"v": v, "src": src}}}}))


def test_measurement_tier_must_be_the_citing_designs_tier(tmp_path):
    """P2(a): a MEASURED src in designs/<tier>/params.yaml reads measurements/<tier>/ (the same tier's own unit)."""
    _tree(tmp_path)  # a valid LoFi record
    leaf = Leaf("mass.head.protector", 43.0, MEAS, None)
    g, err = leaf_grade(leaf, params=Params("hifi", {}, {}), root=tmp_path)
    assert g == 0.0 and "MEASURED (a) tier" in err
    assert leaf_grade(leaf, params=Params("lofi", {}, {}), root=tmp_path) == (1.0, None)
    assert leaf_grade(leaf, tier="hifi", root=tmp_path)[1].startswith("MEASURED (a) tier")
    g, err = check(MEAS, 43.0, root=tmp_path, tier="hifi")
    assert g == 0.0 and "MEASURED (a) tier" in err
    # through a data/ spec: the spec grades 1.0 for either tier, but only the LoFi leaf's ladder cap lifts
    _tree(tmp_path, backs=f"data/{F}#meas.mass_g")
    dleaf = Leaf("mass.head.protector", 43.0, ref("meas", "mass_g"), None)
    assert leaf_grade(dleaf, params=Params("hifi", {}, {}), root=tmp_path) == (0.75, None)
    assert leaf_grade(dleaf, params=Params("lofi", {}, {}), root=tmp_path) == (1.0, None)
    # a derived: input stays tier-neutral (a derivation may scale another unit's reading; derived caps it at 0.5)
    assert check(f"derived: scaled from {MEAS}", root=tmp_path, tier="hifi") == (0.5, None)


def test_tier_found_on_disk_when_the_scorer_passes_no_params(tmp_path):
    """The scorer calls leaf_grade(leaf) alone: the tier is the params.yaml that holds the leaf; if both do, the lower
    grade."""
    _tree(tmp_path)
    leaf = Leaf("mass.head.protector", 43.0, MEAS, None)
    _params_file(tmp_path, "lofi", MEAS)
    assert leaf_grade(leaf, root=tmp_path) == (1.0, None)
    (tmp_path / "designs" / "lofi" / "params.yaml").unlink()
    _params_file(tmp_path, "hifi", MEAS)
    g, err = leaf_grade(leaf, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) tier" in err
    _params_file(tmp_path, "lofi", MEAS)  # the same leaf in both tiers: the HiFi copy is a cross-tier citation
    g, err = leaf_grade(leaf, root=tmp_path)
    assert g == 0.0 and "MEASURED (a) tier" in err


def test_b79_a_hifi_params_citing_a_lofi_measurement_grades_0_in_the_metrics(tmp_path, monkeypatch):
    """B-79: calc.metrics grades each leaf with params=p, so a Params that is not on disk is graded under its own tier.
    A HiFi Params citing a valid LoFi measurement grades 0 in its read set, its confidence and both evidence means, as
    the scorer computes them next to compute_all; the LoFi Params citing the same record grades 1.0. Before B-79 the
    in-memory HiFi Params found no tier on disk and graded 1.0."""
    from calc import metrics as M
    from calc.params import _walk
    _tree(tmp_path)  # a valid LoFi record backing mass.head.protector
    monkeypatch.setattr(sources, "ROOT", tmp_path)  # leaf_grade's default root: no designs/<tier>/params.yaml there

    def params(tier):
        raw = {"mass": {"head": {"protector": {"v": 43.0, "src": MEAS}}}}
        leaves = {}
        _walk(raw, "", leaves)
        return Params(tier, raw, leaves)

    lo, hi = params("lofi"), params("hifi")
    assert leaf_grade(hi.leaves["mass.head.protector"])[0] == 1.0  # with no params and no tier on disk: no tier check
    for p, want in ((lo, 1.0), (hi, 0.0)):
        assert M.graded(p, M.READS["head_mass_g"]) == {"mass.head.*": want}
        assert M.confidence("head_mass_g", p, [])[1] == want
        assert M._union(p, [])["mass.head.*"] == want
        assert M.evidence_all_leaves(p)[0] == want
        assert M.head_mass(p)[0] == pytest.approx(43.0)  # the value is unchanged; only its grade


@pytest.mark.parametrize("path", ["display.res_h_px", "display.luminance_eye_nits", "camera.fps", "power.hot_swap",
                                  "tracking.pose_err_deg", "latency_fast", "mass.headroom"])
def test_off_ladder_leaves_unchanged(path):
    assert leaf_grade(Leaf(path, 12.0, URL_SRC, None)) == (1.0, None)
    assert leaf_grade(Leaf(path, 12.0, ref("cam", "url_spec"), None)) == (1.0, None)


def test_real_params_off_ladder_grades_unchanged(monkeypatch):
    """display.res_h_px, display.luminance_eye_nits and camera.fps grade as they did before the ladder."""
    monkeypatch.setattr(sources, "records", REAL_RECORDS)
    for tier in ("lofi", "hifi"):
        p = load_params(tier)
        for path in ("display.res_h_px", "display.luminance_eye_nits", "camera.fps"):
            if path not in p.leaves:
                continue
            g = leaf_grade(p.leaves[path])
            monkeypatch.setattr(sources, "LADDER_CAP", 1.0)
            assert leaf_grade(p.leaves[path]) == g, (tier, path)
            monkeypatch.setattr(sources, "LADDER_CAP", 0.75)


# ---------------------------------------------------------------------------------------------------------------------
# P11(c): derived: and UNVERIFIED: srcs must name an input


def test_unverified_needs_a_named_input():
    w = []
    assert check("UNVERIFIED: forum post", warnings=w) == (0.0, None)
    assert any("names no input" in x for x in w)
    assert check("UNVERIFIED: search extract of https://www.vendor.org/a (seen 2026-12-04)") == (0.5, None)
    assert check(f"UNVERIFIED: proxy from {ref('cam', 'url_spec')}") == (0.5, None)
    assert check("UNVERIFIED: forum post at https://example.com/thread")[0] == 0.0  # a placeholder is no input


def test_derived_with_assumed_text_or_input_is_zero():
    assert check("derived: 2 W (ASSUMED) + 4 W from https://www.vendor.org/a") == (0.0, None)
    assert check("derived: 2 W (assumed) + 4 W datasheet") == (0.0, None)
    assert check(f"derived: 2 x {ref('c0', 'z')}") == (0.0, None)  # names an ASSUMED-tagged spec
    assert check(f"derived: 2 x {ref('cam', 'assumed_src_spec')}") == (0.0, None)  # a spec whose src is ASSUMED
    assert check(f"derived: 10 x {ref('cam', 'url_spec')} and {ref('a0', 'x')}") == (0.0, None)  # lowest input


def test_p15_a_unverified_is_graded_like_derived():
    """P15(a): an UNVERIFIED src grades min(0.5, its lowest named input), and 0 if its text contains ASSUMED (the
    cycle-3 text gave both strings below 0.5, a relabel lever)."""
    assert check("UNVERIFIED: 2 W (ASSUMED) + 4 W from https://www.vendor.org/a") == (0.0, None)
    assert check(f"UNVERIFIED: 2 x {ref('c0', 'z')}") == (0.0, None)  # names an ASSUMED-tagged spec
    assert check("UNVERIFIED: vendor range; rest assumed (https://www.vendor.org/a)") == (0.0, None)  # any case
    assert check("UNVERIFIED: search extract of https://www.adafruit.com/product/5657") == (0.5, None)
    assert check(f"UNVERIFIED: proxy from {ref('cu', 'z')}") == (0.5, None)
    assert src_form_grade("UNVERIFIED: vendor range; rest ASSUMED") == 0.0  # a data-record src, _form_grade
    assert src_form_grade("UNVERIFIED: vendor range from the shop page") == 0.5


def test_derived_takes_min_of_half_and_inputs():
    w = []
    assert check("derived: x from https://www.vendor.org/a", warnings=w) == (0.5, None)
    assert w == []
    assert check(f"derived: 2 x {ref('cam', 'url_spec')} (a bare value)") == (0.5, None)
    assert check(f"derived: from data/{F}#cam, the datasheet") == (0.5, None)  # a bare record resolves


def test_derived_naming_no_input_warns(monkeypatch):
    assert sources.STRICT_DERIVED is True  # flipped in cycle 4 with P15(d) (cycles/c004/rule-review/P15.md)
    w = []
    assert check("derived: my guess", warnings=w) == (0.0, None)
    assert any("names no input" in x and "STRICT_DERIVED" in x for x in w)
    assert check("derived: x from https://www.vendor.org/a") == (0.5, None)  # a named input is unaffected
    monkeypatch.setattr(sources, "STRICT_DERIVED", False)  # the cycle-3 setting
    w = []
    assert check("derived: my guess", warnings=w) == (0.5, None)
    assert any("names no input" in x for x in w)


def test_unresolved_references_are_not_inputs():
    w = []
    assert check(f"derived: from data/{F}#nope.x", warnings=w) == (0.0, None)  # no input: 0 under the flag, + WARN
    assert any(f"data/{F}#nope.x" in x for x in w) and any("names no input" in x for x in w)
    w = []
    assert check("derived: see research/no-such-note.md", warnings=w) == (0.0, None)
    assert any("does not exist" in x for x in w)


def test_research_note_and_repo_file_inputs(tmp_path):
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "note.md").write_text("# note\n")
    (tmp_path / "bench" / "results").mkdir(parents=True)
    (tmp_path / "bench" / "results" / "ocr.json").write_text("{}")
    for text in ("research/note.md#f2-the-ppv-check", "bench/results/ocr.json, curve 3"):
        w = []
        assert check(f"derived: from {text}", root=tmp_path, warnings=w) == (0.5, None), text
        assert w == [], text
        assert check(f"UNVERIFIED: from {text}", root=tmp_path) == (0.5, None), text
    assert check("UNVERIFIED: 0.98 e.g. design.md", root=tmp_path)[0] == 0.0  # neither a path nor an existing file


def test_measured_inputs(tmp_path):
    _tree(tmp_path)
    assert check(f"derived: 2 x {MEAS}", root=tmp_path) == (0.5, None)
    g, err = check("derived: 2 x MEASURED: README.md", root=tmp_path)
    assert g == 0.0 and "MEASURED (a) form" in err


def test_params_inputs_in_the_same_file():
    leaves = {
        "latency.fast.capture": Leaf("latency.fast.capture", 70, URL_SRC, None),
        "latency.fast.decide": Leaf("latency.fast.decide", 5, "ASSUMED: time it", None),
        "a.x": Leaf("a.x", 1, "derived: params:a.y + 1", None),
        "a.y": Leaf("a.y", 1, "derived: params:a.x - 1", None),
    }
    assert check("derived: 2 x params:latency.fast.capture", params=leaves) == (0.5, None)
    assert check("derived: params:latency.fast.capture + params:latency.fast.decide", params=leaves) == (0.0, None)
    w = []
    assert check("derived: params:latency.fast.nothing", params=leaves, warnings=w) == (0.0, None)
    assert any("not a leaf of the same file" in x for x in w)
    w = []
    assert leaf_grade(leaves["a.x"], params=leaves, warnings=w)[0] in (0.0, 0.5)  # a cycle ends, it does not loop
    assert any("cycle" in x for x in w)


def test_a_params_input_is_graded_at_its_own_site(tmp_path):
    """P15(c): a params:<path> input is graded as that leaf, so a measured input's record, which backs that leaf, is
    not checked against the citing leaf's path (it would grade the derived src 0 by a wrong backs mismatch)."""
    _tree(tmp_path)  # backs mass.head.protector
    leaves = {"mass.head.protector": Leaf("mass.head.protector", 43.0, MEAS, None),
              "mass.head.total_est": Leaf("mass.head.total_est", 50.0, "derived: params:mass.head.protector + 7 g", None)}
    assert leaf_grade(leaves["mass.head.protector"], params=leaves, root=tmp_path) == (1.0, None)
    assert leaf_grade(leaves["mass.head.total_est"], params=leaves, root=tmp_path) == (0.5, None)


def test_record_srcs_keep_their_rules():
    """P11(c) is check() only: a data record's own derived src that names no input still caps at 0.5 (B-26); P15(a)
    adds only the ASSUMED zero for an UNVERIFIED record src."""
    assert check(ref("cam", "derived_spec"), 3.0) == (0.5, None)
    assert src_form_grade("UNVERIFIED: forum post") == 0.5
    assert src_form_grade("UNVERIFIED: forum post, ASSUMED unit") == 0.0


# P15(d): files that are not named inputs (land with the STRICT_DERIVED flip)

def _deny_tree(root):
    for rel in ("pyproject.toml", "calc/metrics.py", "research/INDEX.md", "bench/README.md", "designs/lofi/params.yaml",
                "bench/results/ocr_degrade.json", "designs/lofi/design.md", "STATE.md", "backlog.md", "CYCLE.md",
                "cycles/c004/plan.json", "eval/score.py", "tools/setup.sh", "cycle/BRIEF.md", "README.md",
                "requirements.txt", "assistant/sim/model.yaml", "designs/hifi/bom.csv", "research/some-note.md",
                "requirements/requirements.yaml", "assistant/procedures/wl1.yaml", "assistant/replay/notes.md"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("x\n")


@pytest.mark.parametrize("x", ["pyproject.toml", "calc/metrics.py", "research/INDEX.md", "bench/README.md",
                               "designs/lofi/params.yaml", "STATE.md", "backlog.md", "CYCLE.md",
                               "cycles/c004/plan.json", "eval/score.py", "tools/setup.sh", "cycle/BRIEF.md",
                               "README.md", "requirements.txt", "assistant/sim/model.yaml", "designs/hifi/bom.csv"])
def test_p15_d_not_named_inputs(tmp_path, x):
    """(d) 'derived: my guess (X)' names no input for each denied X: 0 under STRICT_DERIVED, a WARN naming X."""
    _deny_tree(tmp_path)
    w = []
    assert check(f"derived: my guess ({x})", root=tmp_path, warnings=w) == (0.0, None), x
    assert any(x in m and "not an input (P15(d)" in m for m in w), w
    assert check(f"UNVERIFIED: my guess ({x})", root=tmp_path)[0] == 0.0


@pytest.mark.parametrize("text", ["derived: half point, bench/results/ocr_degrade.json",
                                  "derived: drawing value, designs/lofi/design.md section 6",
                                  "derived: from research/some-note.md", "derived: requirements/requirements.yaml R-X",
                                  "derived: assistant/procedures/wl1.yaml step 3",
                                  "derived: assistant/replay/notes.md table 2"])
def test_p15_d_evidence_files_stay_inputs(tmp_path, text):
    _deny_tree(tmp_path)
    w = []
    assert check(text, root=tmp_path, warnings=w) == (0.5, None)
    assert w == []
