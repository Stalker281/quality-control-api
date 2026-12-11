"""Детектор пятен: пороговая сегментация и анализ круглых контуров."""
import cv2
import numpy as np


def detect_spots(img: np.ndarray, min_area_px: int = 50, max_area_ratio: float = 0.2) -> list[dict]:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (7, 7), 0)
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    h, w = gray.shape[:2]
    max_area = max_area_ratio * w * h
    defects: list[dict] = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < min_area_px or area > max_area:
            continue
        perimeter = cv2.arcLength(c, True)
        roundness = 4 * np.pi * area / (perimeter ** 2) if perimeter else 0
        if roundness < 0.5:          # отсекаем вытянутые объекты (это царапины)
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        defects.append({
            "type": "spot",
            "confidence": round(min(1.0, area / (min_area_px * 10)), 4),
            "area_px": round(float(area), 2),
            "bbox_x": int(x), "bbox_y": int(y),
            "bbox_w": int(bw), "bbox_h": int(bh),
        })
    return defects