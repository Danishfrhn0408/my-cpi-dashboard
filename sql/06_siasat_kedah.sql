WITH data_lag AS (
  SELECT date, "index",
    LAG("index") OVER (ORDER BY date) AS index_lepas
  FROM cpi
  WHERE state = 'Kedah' AND division = '01'
)
SELECT date, "index", index_lepas,
  ROUND(("index" - index_lepas) / index_lepas * 100, 2) AS peratus_ubah
FROM data_lag
ORDER BY peratus_ubah ASC
LIMIT 5;