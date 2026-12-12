"""Тесты детекторов: размеры и типы дефектов."""
from qc_api.cv.pipeline import analyze_image
from tests.fixtures.generate import add_scratch, add_spot, make_clean, to_bytes


def _types(defects):
    return sorted(d["type"] for d in defects)


def test_clean_has_no_defects():
    assert analyze_image(to_bytes(make_clean())) == []


def test_small_spot_detected():
    img = add_spot(make_clean(), cx=200, cy=150, r=15)
    defects = analyze_image(to_bytes(img))
    assert "spot" in _types(defects)


def test_big_spot_detected():
    img = add_spot(make_clean(), cx=200, cy=150, r=60)
    defects = analyze_image(to_bytes(img))
    assert "spot" in _types(defects)


def test_short_scratch_detected():
    img = add_scratch(make_clean(), x=50, y=100, length=20)
    defects = analyze_image(to_bytes(img))
    assert "scratch" in _types(defects)


def test_long_scratch_detected():
    img = add_scratch(make_clean(), x=50, y=100, length=150)
    defects = analyze_image(to_bytes(img))
    assert "scratch" in _types(defects)


def test_scratch_not_counted_twice():
    img = add_scratch(make_clean(), x=50, y=100, length=150)
    defects = analyze_image(to_bytes(img))
    scratches = [d for d in defects if d["type"] == "scratch"]
    assert len(scratches) == 1
