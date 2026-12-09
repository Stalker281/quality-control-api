"""Pydantic-схемы: контракт API (совпадает с тем, что ждёт 1С)."""
from datetime import datetime
from pydantic import BaseModel, Field


class BBox(BaseModel):
    x: int
    y: int
    w: int
    h: int


class Defect(BaseModel):
    type: str = Field(..., description="scratch | spot")
    confidence: float = Field(..., ge=0, le=1)
    area_px: float
    bbox: BBox


class AnalysisResult(BaseModel):
    id: str
    image_id: str
    processed_at: datetime
    verdict: str = Field(..., description="defect | ok")
    defects: list[Defect] = []
    overall_confidence: float = Field(0.0, ge=0, le=1)


class ResultsResponse(BaseModel):
    results: list[AnalysisResult] = []
    next_since: datetime | None = None


class HealthResponse(BaseModel):
    status: str = "ok"
    app_env: str