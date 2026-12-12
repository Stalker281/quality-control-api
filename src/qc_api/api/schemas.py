"""Pydantic-схемы: контракт API."""
from datetime import datetime

from pydantic import BaseModel, Field


class DefectOut(BaseModel):
    type: str = Field(..., description="scratch | spot")
    confidence: float = Field(..., ge=0, le=1)
    area_px: float
    bbox_x: int
    bbox_y: int
    bbox_w: int
    bbox_h: int


class AnalysisResult(BaseModel):
    id: int
    image_id: str
    processed_at: datetime
    verdict: str = Field(..., description="ok | defect | review")
    overall_confidence: float
    defects: list[DefectOut] = []


class ResultsResponse(BaseModel):
    results: list[AnalysisResult] = []
    next_since: datetime | None = None


class HealthResponse(BaseModel):
    status: str = "ok"
    app_env: str
