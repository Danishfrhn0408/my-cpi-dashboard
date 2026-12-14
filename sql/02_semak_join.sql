SELECT
  COUNT(*)          AS jumlah_baris,
  COUNT(m.desc_bm)  AS ada_nama
FROM cpi c
LEFT JOIN mcoicop m
  ON c.division = m.division
  AND m.digits <= 2;