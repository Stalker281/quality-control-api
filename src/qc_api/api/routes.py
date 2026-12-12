"""HTTP-маршруты API."""
from datetime import datetime
from qc_api.rules.engine import load_rules
from sqlalchemy.exc import IntegrityError

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from qc_api.api.schemas import AnalysisResult, DefectOut, HealthResponse, ResultsResponse
from qc_api.config import settings
from qc_api.db.crud import get_results_since
from qc_api.db.models import Result
from qc_api.db.session import get_session
from qc_api.services.analysis import process_image

router = APIRouter()

ALLOWED_MIME = {"image/jpeg", "image/png"}


def _to_out(row: Result) -> AnalysisResult:
    return AnalysisResult(
        id=row.id,
        image_id=row.image_id,
        processed_at=row.processed_at,
        verdict=row.verdict,
        overall_confidence=row.overall_confidence,
        defects=[
            DefectOut(
                type=d.type, confidence=d.confidence, area_px=d.area_px,
                bbox_x=d.bbox_x, bbox_y=d.bbox_y, bbox_w=d.bbox_w, bbox_h=d.bbox_h,
            )
            for d in row.defects
        ],
    )


@router.get("/health", response_model=HealthResponse, tags=["service"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", app_env=settings.app_env)


@router.post("/analyze", response_model=AnalysisResult, status_code=201, tags=["analysis"])
async def analyze(
    image_id: str = Form(...),
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
) -> AnalysisResult:
    if file.content_type not in ALLOWED_MIME:
        raise HTTPException(status_code=415, detail="Допустимы только JPEG и PNG")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=422, detail="Пустой файл")
    if len(data) > settings.upload_max_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Файл превышает допустимый размер")
    try:
        row = process_image(session, image_id=image_id, data=data)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail=f"Изображение с идентификатором '{image_id}' уже обработано",
        )
    return _to_out(row)

@router.get("/results", response_model=ResultsResponse, tags=["results"])
def get_results(
    since: datetime | None = None,
    session: Session = Depends(get_session),
) -> ResultsResponse:
    rows = get_results_since(session, since)
    results = [_to_out(r) for r in rows]
    return ResultsResponse(
        results=results,
        next_since=results[-1].processed_at if results else None,
    )

DEFECT_NAMES = {"scratch": "Царапина", "spot": "Пятно"}


@router.get("/types", tags=["reference"])
def get_types() -> list[dict]:
    """Справочник типов дефектов для 1С."""
    rules = load_rules()
    result = []
    for code, cfg in rules.get("defects", {}).items():
        result.append({
            "code": code,
            "name": DEFECT_NAMES.get(code, code),
            "min_length_px": cfg.get("min_length_px"),
            "min_area_px": cfg.get("min_area_px"),
        })
    return result
