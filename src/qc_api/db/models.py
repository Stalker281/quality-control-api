"""Модели базы данных (SQLAlchemy 2.0)."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    """Текущее время в UTC без часового пояса (единое представление в БД)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    """Базовый класс моделей."""


class Result(Base):
    """Результат анализа одного изображения."""
    __tablename__ = "results"

    id: Mapped[int] = mapped_column(primary_key=True)
    image_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    processed_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    verdict: Mapped[str] = mapped_column(String(20))          # ok | defect | review
    overall_confidence: Mapped[float] = mapped_column(Float, default=0.0)

    defects: Mapped[list["Defect"]] = relationship(
        back_populates="result", cascade="all, delete-orphan"
    )


class Defect(Base):
    """Дефект, привязанный к результату анализа."""
    __tablename__ = "defects"

    id: Mapped[int] = mapped_column(primary_key=True)
    result_id: Mapped[int] = mapped_column(
        ForeignKey("results.id", ondelete="CASCADE"), index=True
    )
    type: Mapped[str] = mapped_column(String(20))             # scratch | spot
    confidence: Mapped[float] = mapped_column(Float)
    area_px: Mapped[float] = mapped_column(Float)
    bbox_x: Mapped[int] = mapped_column(Integer, default=0)
    bbox_y: Mapped[int] = mapped_column(Integer, default=0)
    bbox_w: Mapped[int] = mapped_column(Integer, default=0)
    bbox_h: Mapped[int] = mapped_column(Integer, default=0)

    result: Mapped["Result"] = relationship(back_populates="defects")


class RejectedImage(Base):
    """Изображение, не прошедшее проверку, с причиной отклонения."""
    __tablename__ = "rejections"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    reason: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
