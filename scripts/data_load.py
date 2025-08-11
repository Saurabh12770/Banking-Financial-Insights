import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True, parents=True)

db_path = REPORTS / "finance.db"

def main():
    loans = pd.read_csv(DATA / "loans.csv", parse_dates=["application_date","approval_date"])
    txns = pd.read_csv(DATA / "transactions.csv", parse_dates=["transaction_date"])
    gl = pd.read_csv(DATA / "general_ledger.csv", parse_dates=["transaction_date"])

    with sqlite3.connect(db_path) as conn:
        loans.to_sql("loans", conn, if_exists="replace", index=False)
        txns.to_sql("transactions", conn, if_exists="replace", index=False)
        gl.to_sql("general_ledger", conn, if_exists="replace", index=False)

        # Create a monthly revenue summary table
        txns['month'] = txns['transaction_date'].dt.to_period('M').astype(str)
        revenue = (txns
                   .query("transaction_type in ['Loan Payment','Fee','Write-off']")
                   .groupby('month')['amount']
                   .sum()
                   .reset_index()
                   .rename(columns={'amount':'total_revenue'}))

        revenue.to_sql("monthly_revenue", conn, if_exists="replace", index=False)

        # Loan KPIs
        loans['approval_lag_days'] = (loans['approval_date'] - loans['application_date']).dt.days
        kpi = loans.groupby('status').size().reset_index(name='count')
        kpi.to_sql("loan_status_counts", conn, if_exists="replace", index=False)

    print(f"Database created at: {db_path}")

if __name__ == "__main__":
    main()
