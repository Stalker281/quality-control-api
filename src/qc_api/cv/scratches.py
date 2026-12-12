"""Детектор царапин: анализ вытянутых линий (Canny + HoughLinesP)."""
import cv2
import numpy as np

from qc_api.cv.preprocess import to_gray


def _merge_close(defects: list[dict], dist_px: int = 20) -> list[dict]:
    """Склеить близкие линии в один дефект."""
    merged: list[dict] = []
    for d in defects:
        cx = d["bbox_x"] + d["bbox_w"] / 2
        cy = d["bbox_y"] + d["bbox_h"] / 2
        found = False
        for m in merged:
            mx = m["bbox_x"] + m["bbox_w"] / 2
            my = m["bbox_y"] + m["bbox_h"] / 2
            if abs(cx - mx) < dist_px and abs(cy - my) < dist_px:
                # объединяем
                x1 = min(m["bbox_x"], d["bbox_x"])
                y1 = min(m["bbox_y"], d["bbox_y"])
                x2 = max(m["bbox_x"] + m["bbox_w"], d["bbox_x"] + d["bbox_w"])
                y2 = max(m["bbox_y"] + m["bbox_h"], d["bbox_y"] + d["bbox_h"])
                m["bbox_x"], m["bbox_y"] = x1, y1
                m["bbox_w"], m["bbox_h"] = x2 - x1, y2 - y1
                m["area_px"] = max(m["area_px"], d["area_px"])
                m["confidence"] = max(m["confidence"], d["confidence"])
                found = True
                break
        if not found:
            merged.append(dict(d))
    return merged


def detect_scratches(img: np.ndarray, min_length_px: int = 15) -> list[dict]:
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
    return _merge_close(defects)