"""Точка входа FastAPI-приложения."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from qc_api.api.routes import router
from qc_api.db.init_db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """При старте создаём схему БД (идемпотентно)."""
    init_db()
    yield


app = FastAPI(
    title="Quality Control API",
    description="API анализа изображений с линии контроля качества",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(router)
