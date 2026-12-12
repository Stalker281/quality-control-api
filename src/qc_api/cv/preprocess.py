"""Загрузка и подготовка изображения."""
import cv2
import numpy as np


def load_image(data: bytes) -> np.ndarray:
    """Декодировать байты изображения в массив OpenCV (BGR)."""
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Не удалось прочитать изображение")
    return img


def to_gray(img: np.ndarray) -> np.ndarray:
    """Перевести в оттенки серого и подавить шум."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.GaussianBlur(gray, (5, 5), 0)
