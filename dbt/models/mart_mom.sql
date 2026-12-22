with lagged as (
    select
        *,
        lag(idx) over (partition by state, division order by date) as idx_lepas
    from {{ ref('stg_cpi') }}
)
select
    date, state, division, nama_division, idx, idx_lepas,
    round((idx - idx_lepas) / idx_lepas * 100, 2) as peratus_ubah
from lagged
