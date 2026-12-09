"""Точка входа FastAPI-приложения."""
from fastapi import FastAPI

from qc_api.api.routes import router
from qc_api.config import settings

app = FastAPI(
    title="Quality Control API",
    description="API анализа изображений с линии контроля качества",
    version="0.1.0",
)
app.include_router(router)