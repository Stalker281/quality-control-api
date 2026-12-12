"""Тесты движка правил."""
from qc_api.rules.engine import classify, load_rules


def test_no_defects_is_ok():
    assert classify([], load_rules()).verdict == "ok"


def test_strong_defect_is_defect():
    v = classify([{"type": "scratch", "confidence": 0.9}], load_rules())
    assert v.verdict == "defect"


def test_weak_defect_is_review():
    v = classify([{"type": "scratch", "confidence": 0.3}], load_rules())
    assert v.verdict == "review"


def test_weight_applied():
    # пятно имеет меньший вес, чем царапина
    rules = load_rules()
    v_scratch = classify([{"type": "scratch", "confidence": 0.5}], rules)
    v_spot = classify([{"type": "spot", "confidence": 0.5}], rules)
    assert v_scratch.confidence >= v_spot.confidence
