"""Прикладная логика: анализ изображения и сохранение результата."""
from sqlalchemy.orm import Session

from qc_api.cv.pipeline import analyze_image
from qc_api.db import crud
from qc_api.db.models import Result
from qc_api.rules.engine import classify, load_rules


def process_image(session: Session, *, image_id: str, data: bytes) -> Result:
    """Проанализировать изображение и сохранить результат в базе."""
    rules = load_rules()
    defects = analyze_image(data, rules)
    verdict = classify(defects, rules)
    return crud.create_result(
        session,
        image_id=image_id,
        verdict=verdict.verdict,
        overall_confidence=verdict.confidence,
        defects=list(verdict.defects),
    )
