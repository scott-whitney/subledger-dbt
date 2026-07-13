with monthly as (
    select
        account_id,
        account_name,
        account_type,
        accounting_month,
        sum(debit_amount)  as debits,
        sum(credit_amount) as credits,
        sum(signed_amount) as movement
    from {{ ref('int_ledger_enriched') }}
    group by 1, 2, 3, 4
),
rolled as (
    select
        *,
        coalesce(sum(movement) over (
            partition by account_id
            order by accounting_month
            rows between unbounded preceding and 1 preceding
        ), 0) as opening_balance
    from monthly
)
select
    account_id,
    account_name,
    account_type,
    accounting_month,
    opening_balance,
    debits,
    credits,
    movement,
    opening_balance + movement as closing_balance
from rolled
order by account_id, accounting_month
