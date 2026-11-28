import math

import pytest

from fulcrum import FAMILIES, build, prompt


@pytest.mark.parametrize("fam", sorted(FAMILIES))
def test_every_family_builds(fam):
    for level in (1, 2, 3):
        for seed in range(40):
            p = build(fam, level, seed)
            assert p.text and p.family == fam
            if p.kind == "mc":
                assert 0 <= ord(p.answer) - 65 < len(p.choices)
            else:
                assert math.isfinite(p.answer)
            assert "ANSWER:" in prompt(p)


@pytest.mark.parametrize("fam", sorted(FAMILIES))
def test_variants_keep_the_answer(fam):
    for level in (1, 2, 3):
        for seed in range(12):
            base = build(fam, level, seed)
            for style in ("units", "distractor"):
                p = build(fam, level, seed, style)
                assert p.answer == base.answer
                assert p.unit == base.unit


def test_building_is_deterministic():
    for fam in FAMILIES:
        assert build(fam, 3, 5).text == build(fam, 3, 5).text
        assert build(fam, 3, 5, "units").text == build(fam, 3, 5, "units").text


def test_distractors_add_text():
    for fam in FAMILIES:
        base, noisy = build(fam, 2, 1), build(fam, 2, 1, "distractor")
        assert len(noisy.text) > len(base.text)
