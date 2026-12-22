select
    cast(c.date as date)             as date,
    c.state,
    c.division,
    coalesce(m.desc_bm, c.division)  as nama_division,
    c."index"                        as idx
from {{ source('raw', 'cpi') }} c
left join {{ source('raw', 'mcoicop') }} m
  on c.division = m.division and m.digits <= 2
