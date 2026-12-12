"""Тесты пайплайна детекции."""
from qc_api.cv.pipeline import analyze_image
from qc_api.rules.engine import classify, load_rules
from tests.fixtures.generate import add_scratch, add_spot, make_clean, to_bytes


def test_clean_image_no_defects():
    assert analyze_image(to_bytes(make_clean())) == []


def test_scratch_detected():
    defects = analyze_image(to_bytes(add_scratch(make_clean())))
    assert any(d["type"] == "scratch" for d in defects)


def test_spot_detected():
    defects = analyze_image(to_bytes(add_spot(make_clean())))
    assert any(d["type"] == "spot" for d in defects)


def test_verdict_for_no_defects():
    assert classify([], load_rules()).verdict == "ok"


def test_verdict_for_strong_defect():
    verdict = classify([{"type": "scratch", "confidence": 0.9}], load_rules())
    assert verdict.verdict == "defect"
