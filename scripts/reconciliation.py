import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True, parents=True)

def main():
    txns = pd.read_csv(DATA / "transactions.csv", parse_dates=["transaction_date"])
    gl = pd.read_csv(DATA / "general_ledger.csv", parse_dates=["transaction_date"])

    # Aggregate by day and type
    txns_daily = txns.groupby(['transaction_date','transaction_type'])['amount'].sum().reset_index()
    gl_daily = gl.groupby(['transaction_date','transaction_type'])['amount'].sum().reset_index()

    merged = pd.merge(txns_daily, gl_daily, on=['transaction_date','transaction_type'], how='outer', suffixes=('_txns','_gl')).fillna(0)
    merged['delta'] = merged['amount_txns'] - merged['amount_gl']

    summary = {
        "total_txns": txns['amount'].sum(),
        "total_gl": gl['amount'].sum(),
        "delta_total": txns['amount'].sum() - gl['amount'].sum(),
        "rows_with_discrepancy": int((merged['delta'].round(2) != 0).sum())
    }

    merged.to_csv(REPORTS / "reconciliation_details.csv", index=False)
    pd.DataFrame([summary]).to_csv(REPORTS / "reconciliation_summary.csv", index=False)

    print("Reconciliation complete.")
    print(summary)

if __name__ == "__main__":
    main()
