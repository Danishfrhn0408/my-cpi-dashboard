WITH data_lag AS (
  SELECT date, state, division, "index",
    LAG("index") OVER (PARTITION BY state, division ORDER BY date) AS index_lepas
  FROM cpi
  WHERE state = 'Selangor' AND division = 'overall'
)
SELECT date, "index", index_lepas,
  ROUND(("index" - index_lepas) / index_lepas * 100, 2) AS peratus_ubah,
  CASE
    WHEN "index" > index_lepas THEN 'naik'
    WHEN "index" < index_lepas THEN 'turun'
    ELSE 'sama'
  END AS arah
FROM data_lag
ORDER BY date DESC
LIMIT 12;