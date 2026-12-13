"""Генератор синтетических изображений с известными дефектами."""
import cv2
import numpy as np


def make_clean(
    width: int = 400,
    height: int = 300,
    value: int = 200,
    noise: float = 0.0,
) -> np.ndarray:
    """Ровный фон. noise — амплитуда гауссова шума (0 = без шума)."""
    img = np.full((height, width, 3), value, dtype=np.uint8)
    if noise > 0:
        img = add_noise(img, sigma=noise)
    return img


def add_noise(img: np.ndarray, sigma: float = 10.0) -> np.ndarray:
    """Добавить гауссов шум к изображению."""
    noise = np.random.normal(0, sigma, img.shape).astype(np.float32)
    noisy = np.clip(img.astype(np.float32) + noise, 0, 255)
    return noisy.astype(np.uint8)


def add_scratch(img, x=50, y=100, length=150, thickness=3, color=(30, 30, 30)):
    cv2.line(img, (x, y), (x + length, y + 20), color, thickness)
    return img


def add_spot(img, cx=250, cy=200, r=20, color=(20, 20, 20)):
    cv2.circle(img, (cx, cy), r, color, -1)
    return img


def to_bytes(img, ext: str = ".png") -> bytes:
    ok, buf = cv2.imencode(ext, img)
    return buf.tobytes()
