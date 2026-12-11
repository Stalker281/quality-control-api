"""Детектор царапин: анализ вытянутых линий (Canny + HoughLinesP)."""
import cv2
import numpy as np

from qc_api.cv.preprocess import to_gray


def detect_scratches(img: np.ndarray, min_length_px: int = 30) -> list[dict]:
    gray = to_gray(img)
    edges = cv2.Canny(gray, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=40,
                            minLineLength=min_length_px, maxLineGap=5)
    defects: list[dict] = []
    if lines is None:
        return defects
    for x1, y1, x2, y2 in lines[:, 0]:
        length = float(np.hypot(x2 - x1, y2 - y1))
        if length < min_length_px:
            continue
        defects.append({
            "type": "scratch",
            "confidence": round(min(1.0, length / (min_length_px * 4)), 4),
            "area_px": round(length, 2),
            "bbox_x": int(min(x1, x2)),
            "bbox_y": int(min(y1, y2)),
            "bbox_w": int(abs(x2 - x1)) or 1,
            "bbox_h": int(abs(y2 - y1)) or 1,
        })
    return defects