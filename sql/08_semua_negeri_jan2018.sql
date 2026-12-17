WITH data_lag AS (
  SELECT date, state, "index",
    LAG("index") OVER (PARTITION BY state ORDER BY date) AS index_lepas
  FROM cpi
  WHERE division = '01'
)
SELECT state, index_lepas AS dis_2017, "index" AS jan_2018,
  ROUND(("index" - index_lepas) / index_lepas * 100, 2) AS peratus_ubah
FROM data_lag
WHERE date = '2018-01-01'
ORDER BY peratus_ubah ASC;