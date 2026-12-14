SELECT c.date, c.state, m.desc_bm, c."index"
FROM cpi c
LEFT JOIN mcoicop m
  ON c.division = m.division
  AND m.digits <= 2
WHERE c.state = 'Selangor'
LIMIT 20;