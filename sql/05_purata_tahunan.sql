SELECT YEAR(date) AS tahun, ROUND(AVG("index"), 1) AS purata
FROM cpi
WHERE state = 'Selangor' AND division = 'overall'
GROUP BY YEAR(date)
ORDER BY tahun;