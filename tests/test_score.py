import pytest

from fulcrum.score import final, grade, letter, number


@pytest.mark.parametrize("s,x", [
    ("4.37 m", 4.37),
    ("-6.6 cm", -6.6),
    ("−0.79 m/s", -0.79),
    ("1,234.5 N", 1234.5),
    ("3.2 × 10^5 Pa", 3.2e5),
    ("3.2\\times10^{-3}", 3.2e-3),
    ("2.5e4", 2.5e4),
    ("$\\boxed{12.5}$", 12.5),
    ("T_2 = 5.3 s", 5.3),
    ("\\frac{3}{4}", 0.75),
    ("\\text{about } 7.1\\,\\text{m}", 7.1),
    ("9695/18 Ω", 9695 / 18),
    ("-3/4 m/s", -0.75),
    ("5.3 m/s", 5.3),
    ("no number here", None),
])
def test_number(s, x):
    got = number(s)
    assert got == pytest.approx(x) if x is not None else got is None


def test_final_takes_last_answer_line():
    text = "First try ANSWER: 3\nWait, that is wrong.\nANSWER: 4.5 m"
    assert final(text) == "4.5 m"


def test_final_falls_back_to_boxed():
    assert final("so the result is \\boxed{\\frac{1}{2}} done") == "\\frac{1}{2}"


@pytest.mark.parametrize("s,x", [("B", "B"), ("(C)", "C"), ("**A**", "A"), ("D) Thin hoop", "D"), ("Z", None)])
def test_letter(s, x):
    assert letter(s, 5) == x


def test_grade_tolerances():
    p = dict(kind="num", answer=10.0, rtol=0.02, atol=0.0)
    assert grade(p, "ANSWER: 10.19")[1]
    assert not grade(p, "ANSWER: 10.3")[1]
    z = dict(kind="num", answer=0.0, rtol=0.02, atol=0.3)
    assert grade(z, "ANSWER: 0.2 °C")[1]
    i = dict(kind="int", answer=4)
    assert grade(i, "ANSWER: 4 collisions")[1] and not grade(i, "ANSWER: 5")[1]
    h = dict(kind="num", answer=6.17, rtol=0.02, atol=0.0, absolute=True)
    assert grade(h, "ANSWER: -6.17 cm")[1]
    m = dict(kind="mc", answer="C", choices=["a", "b", "c"])
    assert grade(m, "ANSWER: C")[1] and not grade(m, "ANSWER: A")[1]
