-- 1. Сводка по вердиктам (группировка)
SELECT verdict,
       COUNT(*)                       AS cnt,
       ROUND(AVG(overall_confidence), 3) AS avg_confidence
FROM results
GROUP BY verdict
ORDER BY cnt DESC;

-- 2. Дефекты по типам (соединение)
SELECT d.type,
       COUNT(*)                  AS cnt,
       ROUND(AVG(d.confidence), 3) AS avg_confidence,
       SUM(d.area_px)            AS total_area
FROM defects d
JOIN results r ON r.id = d.result_id
GROUP BY d.type
ORDER BY cnt DESC;

-- 3. Результаты за период (фильтр по времени)
SELECT r.image_id,
       r.processed_at,
       r.verdict,
       r.overall_confidence,
       COUNT(d.id) AS defects_cnt
FROM results r
LEFT JOIN defects d ON d.result_id = r.id
WHERE r.processed_at >= datetime('now', '-7 days')
GROUP BY r.id
ORDER BY r.processed_at DESC;