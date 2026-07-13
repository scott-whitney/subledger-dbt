with l as (select * from {{ ref('stg_ledger') }}),
     a as (select * from {{ ref('stg_accounts') }})

select
    l.entry_id,
    l.txn_id,
    l.account_id,
    a.account_name,
    a.account_type,
    a.normal_side,
    l.accounting_month,
    l.entry_ts,
    l.amount,
    l.direction,
    -- signed relative to the account's normal side (debit-normal accounts rise on a debit)
    case when l.direction = a.normal_side then l.amount else -l.amount end as signed_amount,
    case when l.direction = 'debit'  then l.amount else 0 end               as debit_amount,
    case when l.direction = 'credit' then l.amount else 0 end               as credit_amount
from l
join a on l.account_id = a.account_id
