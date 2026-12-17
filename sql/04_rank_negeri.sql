SELECT state, "index",
  RANK() OVER (ORDER BY "index" DESC) AS kedudukan
FROM cpi
WHERE division = 'overall'
  AND date = '2026-10-01'
ORDER BY kedudukan;