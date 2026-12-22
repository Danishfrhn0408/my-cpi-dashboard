select date, state, division, count(*) as bilangan
from {{ ref('stg_cpi') }}
group by date, state, division
having count(*) > 1
