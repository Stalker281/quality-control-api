"""Тесты детекторов: размеры, типы дефектов и устойчивость к освещению."""
from qc_api.cv.pipeline import analyze_image
from tests.fixtures.generate import (
    add_noise,
    add_scratch,
    add_spot,
    make_clean,
    to_bytes,
)


def _types(defects):
    return sorted(d["type"] for d in defects)


# --- базовые сценарии -------------------------------------------------------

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


# --- плохое освещение -------------------------------------------------------

def test_dark_image_no_false_positives():
    """Тёмное изображение без дефектов — ложных срабатываний быть не должно."""
    img = make_clean(value=40)
    assert analyze_image(to_bytes(img)) == []


def test_bright_image_no_false_positives():
    """Пересвеченное изображение без дефектов — ложных срабатываний нет."""
    img = make_clean(value=250)
    assert analyze_image(to_bytes(img)) == []


def test_low_contrast_no_false_positives():
    """Низкий контраст (серый фон) — ложных срабатываний нет."""
    img = make_clean(value=128)
    assert analyze_image(to_bytes(img)) == []

def test_dark_image_defect_still_detected():
    """Дефект на тёмном фоне всё равно должен находиться."""
    img = add_spot(make_clean(value=40), cx=200, cy=150, r=40, color=(5, 5, 5))
    defects = analyze_image(to_bytes(img))
    assert "spot" in _types(defects)


def test_bright_image_defect_still_detected():
    """Дефект на светлом фоне всё равно должен находиться."""
    img = add_scratch(make_clean(value=250), x=50, y=100, length=150,
                      color=(10, 10, 10))
    defects = analyze_image(to_bytes(img))
    assert "scratch" in _types(defects)
