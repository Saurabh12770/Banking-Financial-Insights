# UAT Test Cases (Sample)

## 1. Monthly Revenue Calculation
- **Given**: transactions.csv loaded to database
- **When**: data_load.py is executed
- **Then**: monthly_revenue table should exist with correct monthly sums.

## 2. Reconciliation Delta
- **Given**: transactions and general_ledger CSVs
- **When**: reconciliation.py runs
- **Then**: reconciliation_summary.csv `delta_total` should be close to 0; rows_with_discrepancy > 0.

## 3. Forecast Output
- **Given**: monthly_revenue table
- **When**: forecasting.py runs
- **Then**: revenue_forecast.csv should contain 3 rows for next 3 months.

## 4. Gap Analysis
- **Given**: loans.csv and transactions.csv
- **When**: gap_analysis.py runs
- **Then**: gap_processing_summary.csv and gap_monthly_kpis.csv generated with non-empty content.

## 5. Dashboard
- **Given**: previous scripts executed successfully
- **When**: build_dashboard.py runs
- **Then**: reports/index.html exists and loads images.
