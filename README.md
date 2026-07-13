# subledger-dbt

A small but production-shaped **dbt-core + DuckDB** project that models raw
double-entry ledger events into accounting-ready outputs, with data-quality and
reconciliation **controls enforced as dbt tests**.

It extends the labeled-defect methodology from
[`dq-synth`](https://github.com/scott-whitney/dq-synth) into dbt-native controls:
a synthetic generator injects known defect classes, and each one is caught by the
specific test designed to fail on it.

## Architecture

```
data/*.parquet            raw operational extracts (generated)
        │  (external parquet sources, read by dbt-duckdb)
        ▼
staging/                  typed, cleaned, one row per debit/credit leg
        ▼
intermediate/             enriched: joined to accounts, signed amounts
        ▼
marts/                    fct_account_balance_rollforward   (opening → movement → closing)
                          rpt_reconciliation                (per-txn debit/credit tie-out)
```

- **Sources:** raw parquet is read via dbt-duckdb external sources (`{{ source('raw', ...) }}`).
- **Materialization:** staging/intermediate as views, marts as tables.
- **Controls:** generic tests (`unique`, `not_null`, `relationships`, `accepted_values`)
  plus singular tests (`assert_debits_equal_credits`, `assert_rollforward_continuity`).

## Quickstart

```bash
pip install -r requirements.txt      # dbt-core, dbt-duckdb, pandas, pyarrow
python generate_ledger.py            # write clean parquet to data/
DBT_PROFILES_DIR=. dbt build         # runs models + tests → all green
```

## Data quality: labeled defects → controls

`generate_ledger.py --defect <class>` injects one known defect. Each is caught by
exactly one control:

| Defect class          | Injected error                          | Control that catches it                              |
|-----------------------|-----------------------------------------|------------------------------------------------------|
| `duplicate_entry_id`  | duplicate primary key                   | `unique(stg_ledger.entry_id)`                        |
| `null_amount`         | missing amount                          | `not_null(stg_ledger.amount)`                        |
| `orphan_account`      | account_id with no matching account     | `relationships(stg_ledger.account_id → stg_accounts)`|
| `invalid_direction`   | direction outside {debit, credit}       | `accepted_values(stg_ledger.direction)`              |
| `unbalanced_txn`      | debits ≠ credits for a transaction      | `assert_debits_equal_credits` (singular)             |

Walk all five (and confirm the repo returns to green):

```bash
./demo_defects.sh
```

Two behaviors worth noting:
- The four structural defects fail in **staging**, and `dbt build` then **skips
  everything downstream** — bad data never reaches the marts. That skip is the control
  working: propagation is blocked at the boundary.
- `unbalanced_txn` is individually well-formed (valid key, amount, account, direction),
  so it passes every column test and is only caught by the **singular reconciliation
  test** — the accounting-level assertion that column tests can't express.

## Re-pointing at real data

The `raw` source is defined in `models/staging/_sources.yml` as
`external_location: "data/{name}.parquet"`. Point it at any parquet with the same
shape (e.g. real `dq-synth` output, or an S3/Snowflake extract) and the models and
tests run unchanged.

## Stack

dbt-core 1.11 · dbt-duckdb 1.10 · DuckDB · Python (pandas/pyarrow) for the generator.
