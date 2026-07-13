#!/usr/bin/env bash
# Demonstrates that each labeled defect class trips its intended dbt control.
set -u
cd "$(dirname "$0")"
export DBT_PROFILES_DIR=.
strip() { sed 's/\x1b\[[0-9;]*m//g'; }

echo "==================== CLEAN ===================="
python generate_ledger.py >/dev/null
dbt build 2>&1 | grep -E "Done\." | strip

for d in duplicate_entry_id null_amount orphan_account invalid_direction unbalanced_txn; do
  echo ""
  echo "==================== DEFECT: $d ===================="
  python generate_ledger.py --defect "$d" | grep "should fail"
  dbt build 2>&1 | grep -E "FAIL|Done\." | strip
done

echo ""
echo "==================== RESTORE CLEAN ===================="
python generate_ledger.py >/dev/null
dbt build 2>&1 | grep -E "Done\." | strip
