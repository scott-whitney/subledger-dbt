-- Audit control: a period's closing balance must equal the next period's opening balance.
with rf as (
    select * from {{ ref('fct_account_balance_rollforward') }}
),
seq as (
    select
        account_id,
        accounting_month,
        closing_balance,
        lead(opening_balance) over (
            partition by account_id order by accounting_month
        ) as next_opening_balance
    from rf
)
select account_id, accounting_month, closing_balance, next_opening_balance
from seq
where next_opening_balance is not null
  and round(closing_balance - next_opening_balance, 2) <> 0
