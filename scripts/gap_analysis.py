import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True, parents=True)

def main():
    loans = pd.read_csv(DATA / "loans.csv", parse_dates=["application_date","approval_date"])
    txns = pd.read_csv(DATA / "transactions.csv", parse_dates=["transaction_date"])

    # Processing time from application to approval
    loans['processing_days'] = (loans['approval_date'] - loans['application_date']).dt.days
    processing_summary = loans.groupby('status')['processing_days'].agg(['count','mean','median']).reset_index()

    # Payment timeliness: proportion of negative write-offs vs payments per month
    txns['month'] = txns['transaction_date'].dt.to_period('M').astype(str)
    monthly = txns.pivot_table(index='month', columns='transaction_type', values='amount', aggfunc='sum').fillna(0)
    monthly['net_revenue'] = monthly.get('Loan Payment',0) + monthly.get('Fee',0) + monthly.get('Write-off',0)

    processing_summary.to_csv(REPORTS / "gap_processing_summary.csv", index=False)
    monthly.reset_index().to_csv(REPORTS / "gap_monthly_kpis.csv", index=False)

    print("Gap analysis generated: gap_processing_summary.csv, gap_monthly_kpis.csv")

if __name__ == "__main__":
    main()
