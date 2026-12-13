"""Выполнение отчётных запросов и вывод результатов."""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "data" / "qc.sqlite3"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

queries = {
    "1. Сводка по вердиктам": """
        SELECT verdict, COUNT(*) AS cnt,
               ROUND(AVG(overall_confidence), 3) AS avg_confidence
        FROM results GROUP BY verdict ORDER BY cnt DESC
    """,
    "2. Дефекты по типам": """
        SELECT d.type, COUNT(*) AS cnt,
               ROUND(AVG(d.confidence), 3) AS avg_confidence,
               SUM(d.area_px) AS total_area
        FROM defects d JOIN results r ON r.id = d.result_id
        GROUP BY d.type ORDER BY cnt DESC
    """,
    "3. Результаты за период": """
        SELECT r.image_id, r.processed_at, r.verdict, r.overall_confidence,
               COUNT(d.id) AS defects_cnt
        FROM results r LEFT JOIN defects d ON d.result_id = r.id
        WHERE r.processed_at >= datetime('now', '-7 days')
        GROUP BY r.id ORDER BY r.processed_at DESC
    """,
}

for title, sql in queries.items():
    print(f"\n=== {title} ===")
    for row in conn.execute(sql):
        print(dict(row))
conn.close()
