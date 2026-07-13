with src as (
    select * from {{ source('raw', 'ledger') }}
)
select
    cast(entry_id  as integer)                        as entry_id,
    cast(txn_id    as integer)                        as txn_id,
    cast(account_id as integer)                       as account_id,
    cast(entry_ts  as timestamp)                       as entry_ts,
    date_trunc('month', cast(entry_ts as timestamp))  as accounting_month,
    cast(amount    as double)                          as amount,
    lower(cast(direction as varchar))                  as direction,
    cast(currency  as varchar)                         as currency
from src
