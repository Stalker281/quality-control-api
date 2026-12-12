"""Детектор царапин: анализ вытянутых линий (Canny + HoughLinesP)."""
import cv2
import numpy as np

from qc_api.cv.preprocess import to_gray


def _overlap(a: dict, b: dict) -> bool:
    """Пересекаются ли ограничивающие рамки."""
    ax2, ay2 = a["bbox_x"] + a["bbox_w"], a["bbox_y"] + a["bbox_h"]
    bx2, by2 = b["bbox_x"] + b["bbox_w"], b["bbox_y"] + b["bbox_h"]
    return not (ax2 < b["bbox_x"] or bx2 < a["bbox_x"]
                or ay2 < b["bbox_y"] or by2 < a["bbox_y"])


def _dedupe(defects: list[dict]) -> list[dict]:
    """Оставить только несоприкасающиеся рамки (убрать вложенные дубли)."""
    result: list[dict] = []
    for d in sorted(defects, key=lambda x: x["area_px"], reverse=True):
        if not any(_overlap(d, r) for r in result):
            result.append(d)
    return result


def detect_scratches(img: np.ndarray, min_length_px: int = 12) -> list[dict]:
    gray = to_gray(img)
    edges = cv2.Canny(gray, 30, 100)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=15,
                            minLineLength=min_length_px, maxLineGap=15)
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
    return _dedupe(defects)
