"""Пайплайн анализа изображения: препроцессинг -> детекторы."""
import numpy as np

from qc_api.cv.preprocess import load_image
from qc_api.cv.scratches import detect_scratches
from qc_api.cv.spots import detect_spots


def analyze_image(data: bytes, rules: dict | None = None) -> list[dict]:
    """Вернуть список найденных дефектов."""
    rules = rules or {}
    dcfg = rules.get("defects", {})
    img = load_image(data)
    defects: list[dict] = []
    defects += detect_scratches(img, min_length_px=dcfg.get("scratch", {}).get("min_length_px", 30))
    defects += detect_spots(img, min_area_px=dcfg.get("spot", {}).get("min_area_px", 50))
    return defects