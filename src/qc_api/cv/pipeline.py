"""Пайплайн анализа изображения: препроцессинг -> детекторы."""
import cv2
import numpy as np

from qc_api.cv.preprocess import load_image
from qc_api.cv.scratches import detect_scratches
from qc_api.cv.spots import detect_spots


def _mask_spots(img: np.ndarray, spots: list[dict]) -> np.ndarray:
    """Затереть области пятен фоном: их контуры не должны считаться царапинами."""
    masked = img.copy()
    if not spots:
        return masked
    bg = tuple(int(c) for c in np.median(img.reshape(-1, 3), axis=0))
    for s in spots:
        x, y, w, h = s["bbox_x"], s["bbox_y"], s["bbox_w"], s["bbox_h"]
        cv2.rectangle(masked, (max(x - 3, 0), max(y - 3, 0)),
                      (x + w + 3, y + h + 3), bg, -1)
    return masked


def analyze_image(data: bytes, rules: dict | None = None) -> list[dict]:
    """Вернуть список найденных дефектов."""
    if rules is None:
        from qc_api.rules.engine import load_rules
        rules = load_rules()
    dcfg = rules.get("defects", {})
    img = load_image(data)

    spots = detect_spots(img, min_area_px=dcfg.get("spot", {}).get("min_area_px", 50))
    masked = _mask_spots(img, spots)
    scratches = detect_scratches(
        masked, min_length_px=dcfg.get("scratch", {}).get("min_length_px", 30)
    )
    return scratches + spots
