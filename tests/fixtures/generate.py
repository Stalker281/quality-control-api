"""Генератор синтетических изображений с известными дефектами."""
import cv2
import numpy as np


def make_clean(width: int = 400, height: int = 300, value: int = 200) -> np.ndarray:
    return np.full((height, width, 3), value, dtype=np.uint8)


def add_scratch(img, x=50, y=100, length=150):
    cv2.line(img, (x, y), (x + length, y + 20), (30, 30, 30), 3)
    return img


def add_spot(img, cx=250, cy=200, r=20):
    cv2.circle(img, (cx, cy), r, (20, 20, 20), -1)
    return img


def to_bytes(img, ext: str = ".png") -> bytes:
    ok, buf = cv2.imencode(ext, img)
    return buf.tobytes()
