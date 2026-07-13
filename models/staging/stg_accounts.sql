with src as (
    select * from {{ source('raw', 'accounts') }}
)
select
    cast(account_id   as integer) as account_id,
    cast(account_name as varchar) as account_name,
    cast(account_type as varchar) as account_type,
    cast(normal_side  as varchar) as normal_side
from src
