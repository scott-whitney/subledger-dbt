# CLAUDE.md — subledger-dbt

Context for Claude Code working in this repo.

## What this is
A dbt-core + DuckDB project that models double-entry ledger events into
accounting-ready outputs, with data-quality and reconciliation controls enforced
as dbt tests. Built as a portfolio artifact for a Staff Analytics Engineer role in
the payments / subledger domain. (Any company-specific framing belongs in an
application / cover note, not the repo — the repo is reusable across roles.)
It extends the labeled-defect methodology from dq-synth
(github.com/scott-whitney/dq-synth) into dbt-native controls.

## Run it
```bash
pip install -r requirements.txt
python generate_ledger.py            # clean parquet -> data/
DBT_PROFILES_DIR=. dbt build         # models + tests -> all green (PASS=22)
./demo_defects.sh                    # walk each labeled defect to the control that catches it
```
`DBT_PROFILES_DIR=.` is required — `profiles.yml` lives in the repo root, not `~/.dbt`.

## Layout
`data/*.parquet` (raw, generated) -> `staging` (views) -> `intermediate` (views) -> `marts` (tables)
- `marts/fct_account_balance_rollforward` — opening -> movement -> closing per account/month
- `marts/rpt_reconciliation` — per-txn debit/credit tie-out
- `tests/` — singular tests: `assert_debits_equal_credits`, `assert_rollforward_continuity`
- Raw is read via dbt-duckdb external sources: `models/staging/_sources.yml`
  (`external_location: "data/{name}.parquet"`).

## Definition of done for any change
1. `DBT_PROFILES_DIR=. dbt build` is green on clean data.
2. `./demo_defects.sh` still shows all five labeled defects caught, repo returns to green.
3. Generic tests use dbt 1.11 `arguments:` syntax (no deprecation warnings).

## Guardrails (important)
- Keep claims honest. This is dbt-core on DuckDB and a demo — NOT production, and NOT
  Snowflake at scale. Do not generate resume / cover-letter / portfolio copy that implies
  otherwise. The honest claim is: "built dbt-core models with generic + singular tests to
  demonstrate warehouse modeling and data-quality controls."
- The value is the controls story (labeled defects -> tests), not size. Don't pad it.
- Remaining work is in BUILD_PLAN.md.
