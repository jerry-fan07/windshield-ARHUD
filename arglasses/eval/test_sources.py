from calc.sources import check, records


def test_url_and_placeholders():
    assert check("https://www.raspberrypi.com/documentation/accessories/camera.html")[0] == 1.0
    assert check("https://...")[0] == 0.0
    assert check("https://example.com/x")[1]
    assert check("ASSUMED: measure it") == (0.0, None)
    assert check("UNVERIFIED: forum post")[0] == 0.0  # P11 (c)3: names no input
    assert check("UNVERIFIED: search extract of https://www.adafruit.com/product/5657")[0] == 0.5
    assert check("not a source")[1]


def test_data_reference_checks_value():
    recs = records()
    if not recs:
        return
    key, rec = next((k, r) for k, r in recs.items() if (r.get("specs") or {}))
    spec_key, spec = next(iter(rec["specs"].items()))
    v = spec["v"] if isinstance(spec, dict) else spec
    fname, rid = key.split("#")
    src = f"data/{fname}#{rid}.{spec_key}"
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        assert check(src, v)[1] is None
        assert check(src, v * 3 + 1)[1]  # mismatch is an error
    assert check(f"data/{fname}#no-such-id")[1]


def test_data_files_lint_clean():
    from calc.sources import lint_data
    assert lint_data() == []
