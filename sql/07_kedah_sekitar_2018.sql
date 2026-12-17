SELECT date, "index"
FROM cpi
WHERE state = 'Kedah' AND division = '01'
  AND date BETWEEN '2017-08-01' AND '2018-06-01'
ORDER BY date;