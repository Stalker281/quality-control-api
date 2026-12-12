"""Движок правил: определение вердикта по найденным дефектам."""
from dataclasses import dataclass
from pathlib import Path

import yaml

RULES_PATH = Path(__file__).with_name("classification.yaml")


@dataclass(frozen=True)
class Verdict:
    verdict: str            # ok | defect | review
    confidence: float
    defects: list[dict]


def load_rules(path: Path | None = None) -> dict:
    with open(path or RULES_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def classify(defects: list[dict], rules: dict) -> Verdict:
    if not defects:
        return Verdict(verdict="ok", confidence=1.0, defects=[])

    # Уверенность с учётом веса типа дефекта
    weights = {code: cfg.get("weight", 1.0)
               for code, cfg in rules.get("defects", {}).items()}
    best = max(d["confidence"] * weights.get(d["type"], 1.0) for d in defects)

    cfg = rules.get("verdict", {})
    if best >= cfg.get("defect_confidence", 0.6):
        verdict = "defect"
    elif best >= cfg.get("review_confidence", 0.35):
        verdict = "review"
    else:
        verdict = "ok"
    return Verdict(verdict=verdict, confidence=round(best, 4), defects=defects)
