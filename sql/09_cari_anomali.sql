WITH lag_data AS (
  SELECT date, state, division, "index",
    LAG("index") OVER (PARTITION BY state, division ORDER BY date) AS lepas
  FROM cpi
),
ubah AS (
  SELECT *, ("index" - lepas) / lepas * 100 AS pct
  FROM lag_data
  WHERE lepas IS NOT NULL
),
stat AS (
  SELECT *,
    AVG(pct)    OVER (PARTITION BY state, division) AS purata,
    STDDEV(pct) OVER (PARTITION BY state, division) AS sp
  FROM ubah
)
SELECT date, state, division,
  ROUND(pct, 2) AS pct,
  ROUND((pct - purata) / sp, 1) AS z
FROM stat
WHERE state = 'Kedah' AND division = '01'
ORDER BY ABS((pct - purata) / sp) DESC
LIMIT 3;