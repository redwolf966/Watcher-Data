-- Run against one uncompressed platform database.
SELECT id, titles_json, year FROM titles ORDER BY id LIMIT 10;

-- Count the links to works separately from distinct episode IDs.
SELECT COUNT(*) AS associations, COUNT(DISTINCT id) AS distinct_ids FROM episodes;

-- Keep the full ownership path even when episode IDs or numbers repeat.
SELECT t.id AS work_id, s.season_id, s.number, e.id AS episode_id, e.n, e.title
FROM titles AS t
JOIN seasons AS s ON s.work_id = t.id
JOIN episodes AS e ON e.work_id = s.work_id AND e.slot = s.slot
ORDER BY t.id, s.number, s.season_id, e.n, e.id
LIMIT 20;
