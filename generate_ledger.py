#!/usr/bin/env python3
"""
Synthetic double-entry ledger generator for the dbt reconciliation demo.

Default  -> clean data; `dbt build` passes green.
--defect -> inject ONE labeled defect class (or 'all'), each engineered to trip
            a specific dbt test. Extends the dq-synth labeled-defect methodology
            into dbt-native controls (schema tests + a singular reconciliation test).
"""
import argparse, os, random, datetime as dt
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

ACCOUNTS = [
    (1000, "Cash",             "asset",     "debit"),
    (1200, "Loans Receivable", "asset",     "debit"),
    (2000, "Merchant Payable", "liability", "credit"),
    (4000, "Interest Revenue", "revenue",   "credit"),
    (5000, "Servicing Expense","expense",   "debit"),
]

# labeled defect class -> the dbt test it is designed to fail
DEFECT_TESTS = {
    "duplicate_entry_id": "unique(stg_ledger.entry_id)",
    "null_amount":        "not_null(stg_ledger.amount)",
    "orphan_account":     "relationships(stg_ledger.account_id -> stg_accounts)",
    "invalid_direction":  "accepted_values(stg_ledger.direction)",
    "unbalanced_txn":     "assert_debits_equal_credits (singular)",
}

def build_clean(n_txns=400, seed=7):
    random.seed(seed)
    accounts = pd.DataFrame(ACCOUNTS, columns=["account_id","account_name","account_type","normal_side"])
    rows, entry_id = [], 1
    start = dt.date(2026, 1, 1)
    pairs = [(1000, 4000), (1200, 2000), (5000, 1000)]  # each a balanced debit/credit pair
    for t in range(1, n_txns + 1):
        day = start + dt.timedelta(days=random.randint(0, 89))  # ~3 months, time-partitioned
        ts = dt.datetime.combine(day, dt.time(random.randint(0, 23), random.randint(0, 59)))
        amount = round(random.uniform(20, 5000), 2)
        d_acct, c_acct = random.choice(pairs)
        rows.append([entry_id, t, d_acct, ts, amount, "debit",  "USD"]); entry_id += 1
        rows.append([entry_id, t, c_acct, ts, amount, "credit", "USD"]); entry_id += 1
    ledger = pd.DataFrame(rows, columns=["entry_id","txn_id","account_id","entry_ts","amount","direction","currency"])
    return accounts, ledger

def apply_defect(ledger, name):
    ledger = ledger.copy()
    if name == "duplicate_entry_id":
        dup = ledger.iloc[[0]].copy()
        ledger = pd.concat([ledger, dup], ignore_index=True)
        return ledger, f"entry_id={int(dup.iloc[0].entry_id)}"
    if name == "null_amount":
        ledger.loc[10, "amount"] = None
        return ledger, f"entry_id={int(ledger.loc[10].entry_id)}"
    if name == "orphan_account":
        ledger.loc[20, "account_id"] = 9999
        return ledger, f"entry_id={int(ledger.loc[20].entry_id)}"
    if name == "invalid_direction":
        ledger.loc[30, "direction"] = "dr"
        return ledger, f"entry_id={int(ledger.loc[30].entry_id)}"
    if name == "unbalanced_txn":
        ledger.loc[40, "amount"] = float(ledger.loc[40, "amount"]) + 100.0
        return ledger, f"txn_id={int(ledger.loc[40].txn_id)}"
    raise ValueError(name)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--defect", choices=list(DEFECT_TESTS) + ["all"], default=None,
                    help="inject one labeled defect class (or 'all')")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    accounts, ledger = build_clean()

    to_inject = list(DEFECT_TESTS) if args.defect == "all" else ([args.defect] if args.defect else [])
    if to_inject:
        print("Injected labeled defect(s):")
        for name in to_inject:
            ledger, loc = apply_defect(ledger, name)
            print(f"  - {name:20s} {loc:16s}  should fail: {DEFECT_TESTS[name]}")

    accounts.to_parquet(os.path.join(OUT, "accounts.parquet"), index=False)
    ledger.to_parquet(os.path.join(OUT, "ledger.parquet"), index=False)
    print(f"\nWrote {len(accounts)} accounts + {len(ledger)} ledger entries to data/  (defect={args.defect})")

if __name__ == "__main__":
    main()
