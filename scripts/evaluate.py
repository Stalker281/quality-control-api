"""Оценка точности детекции: матрица ошибок, precision, recall, F1."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from qc_api.cv.pipeline import analyze_image
from tests.fixtures.generate import add_scratch, add_spot, make_clean, to_bytes


def build_dataset():
    return [
        (make_clean(), set()),
        (add_spot(make_clean(), cx=200, cy=150, r=15), {"spot"}),
        (add_spot(make_clean(), cx=200, cy=150, r=60), {"spot"}),
        (add_scratch(make_clean(), x=50, y=100, length=20), {"scratch"}),
        (add_scratch(make_clean(), x=50, y=100, length=150), {"scratch"}),
    ]


def main():
    tp = fp = fn = tn = 0
    for img, expected in build_dataset():
        found = {d["type"] for d in analyze_image(to_bytes(img))}
        tp += len(found & expected)
        fp += len(found - expected)
        fn += len(expected - found)
        if not expected and not found:
            tn += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    print("Матрица ошибок:")
    print(f"  TP (верно найдено)       = {tp}")
    print(f"  FP (ложное срабатывание) = {fp}")
    print(f"  FN (пропущено)           = {fn}")
    print(f"  TN (верно 'чисто')       = {tn}")
    print()
    print(f"Precision = {precision:.3f}")
    print(f"Recall    = {recall:.3f}")
    print(f"F1        = {f1:.3f}")


if __name__ == "__main__":
    main()
