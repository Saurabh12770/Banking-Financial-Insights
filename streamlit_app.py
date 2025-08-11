import os
import sqlite3
from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
DB_PATH = REPORTS / "finance.db"
DATA = BASE / "data"

st.set_page_config(page_title="Banking & Lending Financial Dashboard", layout="wide")

st.title("🏦 Banking & Lending Financial Dashboard (Live)")

# Safety checks
if not DB_PATH.exists():
    st.warning("Database not found at reports/finance.db. Please run: `python scripts/data_load.py` first.")
else:
    # Data loaders
    @st.cache_data
    def load_monthly_revenue():
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql("SELECT * FROM monthly_revenue ORDER BY month", conn)
        df["month"] = pd.to_datetime(df["month"])
        return df

    @st.cache_data
    def load_status_counts():
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql("SELECT * FROM loan_status_counts", conn)
        return df

    @st.cache_data
    def load_loans():
        df = pd.read_csv(DATA / "loans.csv", parse_dates=["application_date","approval_date"])
        df["processing_days"] = (df["approval_date"] - df["application_date"]).dt.days
        return df

    @st.cache_data
    def load_transactions():
        df = pd.read_csv(DATA / "transactions.csv", parse_dates=["transaction_date"])
        return df

    monthly_rev = load_monthly_revenue()
    status_counts = load_status_counts()
    loans = load_loans()
    txns = load_transactions()

    # Sidebar filters
    st.sidebar.header("Filters")
    min_month, max_month = monthly_rev["month"].min(), monthly_rev["month"].max()
    selected_range = st.sidebar.slider(
        "Revenue Date Range",
        min_value=min_month.to_pydatetime(),
        max_value=max_month.to_pydatetime(),
        value=(min_month.to_pydatetime(), max_month.to_pydatetime()),
        format="YYYY-MM"
    )
    start, end = pd.to_datetime(selected_range[0]), pd.to_datetime(selected_range[1])
    rev_filtered = monthly_rev[(monthly_rev["month"] >= start) & (monthly_rev["month"] <= end)]

    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Months", len(rev_filtered))
    with col2:
        st.metric("Total Revenue", f"{rev_filtered['total_revenue'].sum():,.0f}")
    with col3:
        st.metric("Avg Monthly Revenue", f"{rev_filtered['total_revenue'].mean():,.0f}")
    with col4:
        approved = int(status_counts.loc[status_counts["status"]=="Approved", "count"].sum())
        total = int(status_counts["count"].sum())
        rate = (approved/total*100) if total else 0
        st.metric("Approval Rate", f"{rate:.1f}%")

    # Charts
    st.subheader("Revenue Trend")
    fig1, ax1 = plt.subplots()
    ax1.plot(rev_filtered["month"], rev_filtered["total_revenue"], marker="o")
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Revenue")
    ax1.set_title("Monthly Revenue")
    st.pyplot(fig1)

    st.subheader("Loan Status Distribution")
    fig2, ax2 = plt.subplots()
    ax2.bar(status_counts["status"], status_counts["count"])
    ax2.set_xlabel("Status")
    ax2.set_ylabel("Count")
    st.pyplot(fig2)

    # Forecast (simple MA)
    st.subheader("Revenue Forecast (3-month Moving Average)")
    def moving_average_forecast(series, window=3, horizon=3):
        ma = series.rolling(window=window).mean()
        last_ma = ma.iloc[-1]
        return np.array([last_ma]*horizon)

    fc_values = moving_average_forecast(monthly_rev["total_revenue"], window=3, horizon=3)
    future_months = pd.date_range(monthly_rev["month"].max() + pd.offsets.MonthBegin(), periods=3, freq="MS")
    fc_df = pd.DataFrame({"month": future_months, "forecast_revenue": fc_values})

    fig3, ax3 = plt.subplots()
    ax3.plot(monthly_rev["month"], monthly_rev["total_revenue"], marker="o", label="Historical")
    ax3.plot(fc_df["month"], fc_df["forecast_revenue"], marker="o", label="Forecast")
    ax3.set_xlabel("Month")
    ax3.set_ylabel("Revenue")
    ax3.legend()
    st.pyplot(fig3)

    # Process Optimization / Gap Analysis quick view
    st.subheader("Process Optimization Snapshot")
    proc = loans.groupby("status")["processing_days"].agg(["count","mean","median"]).reset_index()
    st.dataframe(proc)

    st.markdown("**Transactions Snapshot (last 10 rows)**")
    st.dataframe(txns.sort_values("transaction_date", ascending=False).head(10))

st.caption("Tip: Use the sidebar to adjust date filters. Data is synthetic for demo purposes.")