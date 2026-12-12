"""Создание схемы базы данных (идемпотентно)."""
from qc_api.db.models import Base
from qc_api.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
    print(f"Схема базы данных создана: {engine.url}")
