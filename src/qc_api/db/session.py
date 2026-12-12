"""Подключение к базе данных."""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from qc_api.config import settings

_is_sqlite = settings.database_url.startswith("sqlite")

if _is_sqlite:
    # Папку под файл базы надо создать заранее
    Path(settings.database_url.split("///")[-1]).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session():
    """Зависимость FastAPI: сессия на время запроса."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
