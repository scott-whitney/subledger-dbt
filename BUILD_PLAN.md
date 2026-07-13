# BUILD_PLAN — subledger-dbt

Phased plan to take this from a working demo to a linkable portfolio repo, and
optionally re-point it at real dq-synth data. Check boxes as you go.

## Phase 0 — Baseline (complete)
- [x] dbt-core + dbt-duckdb project scaffolded
- [x] staging -> intermediate -> marts models
- [x] generic + singular tests; `dbt build` green on clean data (PASS=22)
- [x] labeled-defect generator + `demo_defects.sh`; each defect caught by its control

## Phase 1 — Re-point at real dq-synth output
Goal: run the same models/tests over actual dq-synth parquet instead of the built-in generator.
- [ ] Inspect the real dq-synth schema; note column names/types vs. the demo's ledger/accounts shape
- [ ] Update `models/staging/_sources.yml` `external_location` (or add a second source) to the dq-synth path
- [ ] Adjust staging casts in `stg_ledger.sql` / `stg_accounts.sql` to the real columns
- [ ] Map dq-synth's 5 defect classes onto tests; add tests for any not already covered
- [ ] Acceptance: `dbt build` green on clean dq-synth data; each dq-synth defect trips a named test

## Phase 2 — Ship the repo
- [ ] `git init`, commit (`.gitignore` already excludes `target/`, `dev.duckdb`, `data/*.parquet`)
- [ ] Push to `github.com/scott-whitney/subledger-dbt` (public, so the application can link it)
- [ ] Confirm the README renders and Quickstart reproduces from a clean clone
- [ ] Acceptance: fresh clone + Quickstart -> green build

## Phase 3 — Stretch (optional; only if it strengthens the story)
- [ ] `dbt docs generate`; add the lineage graph to the README
- [ ] Add a source freshness check on the raw source
- [ ] Add a Snowflake output to `profiles.yml` as an alt target (config only — documents
      warehouse portability without over-claiming production use)
- [ ] Minimal CI: GitHub Actions running `dbt build` on DuckDB on push
- [ ] Acceptance: each addition keeps Phase 0 green and the honest boundary intact
