"""Операции доступа к данным (репозиторий)."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from qc_api.db.models import Defect, Result, utcnow


def create_result(
    session: Session,
    *,
    image_id: str,
    verdict: str,
    overall_confidence: float,
    processed_at: datetime | None = None,
    defects: list[dict] | None = None,
) -> Result:
    """Сохранить результат анализа вместе с дефектами."""
    result = Result(
        image_id=image_id,
        verdict=verdict,
        overall_confidence=overall_confidence,
        processed_at=processed_at or utcnow(),
    )
    for d in defects or []:
        result.defects.append(Defect(**d))
    session.add(result)
    session.commit()
    session.refresh(result)
    return result


def get_results_since(
    session: Session, since: datetime | None = None, limit: int = 100
) -> list[Result]:
    """Выдать результаты, начиная с указанного времени (для 1С)."""
    stmt = select(Result).order_by(Result.processed_at)
    if since is not None:
        stmt = stmt.where(Result.processed_at > since)
    return list(session.scalars(stmt.limit(limit)))
