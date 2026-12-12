"""Тесты слоя базы данных (на SQLite в памяти)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from qc_api.db.crud import create_result, get_results_since
from qc_api.db.models import Base


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_create_result_with_defects():
    session = make_session()
    r = create_result(
        session,
        image_id="img_001",
        verdict="defect",
        overall_confidence=0.87,
        defects=[{"type": "scratch", "confidence": 0.8, "area_px": 120.0,
                  "bbox_x": 10, "bbox_y": 20, "bbox_w": 30, "bbox_h": 5}],
    )
    assert r.id is not None
    assert r.image_id == "img_001"
    assert len(r.defects) == 1
    assert r.defects[0].type == "scratch"


def test_get_results_empty():
    session = make_session()
    assert get_results_since(session) == []
