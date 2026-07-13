-- One row per transaction with its debit/credit tie-out.
select
    txn_id,
    sum(debit_amount)                               as total_debits,
    sum(credit_amount)                              as total_credits,
    round(sum(debit_amount) - sum(credit_amount), 2) as imbalance
from {{ ref('int_ledger_enriched') }}
group by txn_id
