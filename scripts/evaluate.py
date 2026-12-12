"""Оценка точности детекции: precision и recall на синтетическом наборе."""
import sys
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from qc_api.cv.pipeline import analyze_image
from tests.fixtures.generate import add_scratch, add_spot, make_clean, to_bytes


def build_dataset():
    """Набор: (картинка, ожидаемые типы дефектов)."""
    cases = []
    cases.append((make_clean(), set()))
    cases.append((add_spot(make_clean(), cx=200, cy=150, r=15), {"spot"}))
    cases.append((add_spot(make_clean(), cx=200, cy=150, r=60), {"spot"}))
    cases.append((add_scratch(make_clean(), x=50, y=100, length=20), {"scratch"}))
    cases.append((add_scratch(make_clean(), x=50, y=100, length=150), {"scratch"}))
    return cases


def main():
    tp = fp = fn = 0
    for i, (img, expected) in enumerate(build_dataset()):
        found = {d["type"] for d in analyze_image(to_bytes(img))}
        miss = expected - found
        extra = found - expected
        mark = "OK" if not miss and not extra else "!!"
        print(f"[{mark}] случай {i}: ожидали {expected or '{}'}, нашли {found or '{}'}")
        tp += len(found & expected)
        fp += len(extra)
        fn += len(miss)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    print(f"\nTP={tp} FP={fp} FN={fn}")
    print(f"Precision = {precision:.3f}")
    print(f"Recall    = {recall:.3f}")
    print(f"F1        = {f1:.3f}")

if __name__ == "__main__":
    main()