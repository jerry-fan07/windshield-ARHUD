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
