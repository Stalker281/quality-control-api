"""HTTP-маршруты API."""
from fastapi import APIRouter

from qc_api.api.schemas import HealthResponse, ResultsResponse
from qc_api.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["service"])
def health() -> HealthResponse:
    """Проверка работоспособности сервиса."""
    return HealthResponse(status="ok", app_env=settings.app_env)


@router.get("/results", response_model=ResultsResponse, tags=["results"])
def get_results(since: str | None = None) -> ResultsResponse:
    """Выдача результатов анализа для 1С (заглушка до подключения БД)."""
    return ResultsResponse(results=[], next_since=None)