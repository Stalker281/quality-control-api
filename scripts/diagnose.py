"""Диагностика детектора царапин: где теряется короткая линия."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import cv2
import numpy as np

from qc_api.cv.preprocess import to_gray
from qc_api.cv.pipeline import analyze_image
from tests.fixtures.generate import add_scratch, make_clean, to_bytes

print("дл  | рёбер | линий | дефекты")
print("----+-------+-------+---------")
for length in [15, 20, 25, 30, 40, 50, 75, 100, 150]:
    img = add_scratch(make_clean(), x=50, y=100, length=length)
    gray = to_gray(img)
    edges = cv2.Canny(gray, 30, 100)
    n_edges = int(np.count_nonzero(edges))
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=15,
                            minLineLength=12, maxLineGap=15)
    n_lines = 0 if lines is None else len(lines)
    defects = analyze_image(to_bytes(img))
    types = sorted(d["type"] for d in defects)
    print(f"{length:3d} | {n_edges:5d} | {n_lines:5d} | {types}")
