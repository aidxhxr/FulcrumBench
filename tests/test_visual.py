from fulcrum import visual
from fulcrum.core import build


def test_every_figure_renders(tmp_path):
    ps = visual.items(str(tmp_path), seeds=range(300, 303))
    images = [p for p in ps if p.style == "image"]
    assert len(images) == 3 * len(visual.SETS)
    for p in images:
        assert (tmp_path / p.image).stat().st_size > 2000


def test_image_text_leaves_numbers_to_the_figure():
    ps = visual.items("/tmp/fulcrum-test-figs", seeds=range(300, 306))
    for p in ps:
        if p.style != "image":
            continue
        twin = build(p.family, p.level, int(p.id.split("-")[2]))
        assert p.answer == twin.answer
        numbers = [t for t in twin.text.replace(",", " ").split() if any(c in "0123456789" for c in t)]
        leaked = [t for t in numbers if t in p.text.split() and t not in ("9.81", "0", "x", "1", "1.")]
        assert not leaked, (p.id, leaked)
