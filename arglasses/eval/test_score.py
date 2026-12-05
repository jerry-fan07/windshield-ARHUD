from eval.score import credit


def test_credit_ge():
    assert credit(30, ">=", 20, 10) == 1.0
    assert credit(15, ">=", 20, 10) == 0.5
    assert credit(5, ">=", 20, 10) == 0.0


def test_credit_le():
    assert credit(900, "<=", 1000, 1300) == 1.0
    assert abs(credit(1150, "<=", 1000, 1300) - 0.5) < 1e-9
    assert credit(None, "<=", 1000, 1300) == 0.0


def test_credit_bool():
    assert credit(True, "==", True, None) == 1.0
    assert credit(False, "==", True, None) == 0.0


def test_render_prints_the_wear_gate_and_read_set_evidence(monkeypatch, tmp_path):
    from calc import metrics, weargate
    from calc.params import load_bom, load_params, load_requirements
    from eval import score
    monkeypatch.setenv("ARGLASSES_OUT", str(tmp_path))
    reqs = load_requirements()
    res = [score.score_tier(t, reqs) for t in score.TIERS]
    md = score.render(res, None)
    for r in res:
        assert f"{r['tier']} wear gate: {weargate.status(r['tier'])}" in md
        ev = metrics.evidence(load_params(r["tier"]), load_bom(r["tier"]))
        assert (r["evidence"], r["sourced"], r["params"]) == (round(100 * ev[0], 1), ev[1], ev[2])
    monkeypatch.setattr(weargate, "status", lambda t, root=None: "open")
    assert [score.score_tier(t, reqs)["score"] for t in score.TIERS] == [r["score"] for r in res]
