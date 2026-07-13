-- Double-entry integrity: every transaction's debits must equal its credits.
-- Returns offending transactions; catches the 'unbalanced_txn' labeled defect.
select
    txn_id,
    sum(debit_amount)  as total_debits,
    sum(credit_amount) as total_credits
from {{ ref('int_ledger_enriched') }}
group by txn_id
having round(sum(debit_amount) - sum(credit_amount), 2) <> 0
