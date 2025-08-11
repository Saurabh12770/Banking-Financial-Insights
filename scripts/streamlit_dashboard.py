import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
REPORTS = BASE / "reports"
DB_PATH = REPORTS / "finance.db"

st.set_page_config(page_title="Banking & Lending Financial Dashboard", layout="wide")

st.title("🏦 Banking & Lending Financial Dashboard")

# Connect to the database
if not DB_PATH.exists():
    st.error("Database not found. Please run scripts/data_load.py first.")
else:
    conn = sqlite3.connect(DB_PATH)

    # Load data
    revenue = pd.read_sql("SELECT * FROM monthly_revenue ORDER BY month", conn)
    status_counts = pd.read_sql("SELECT * FROM loan_status_counts", conn)

    # KPIs
    total_months = len(revenue)
    total_revenue = revenue['total_revenue'].sum()
    avg_revenue = revenue['total_revenue'].mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("📅 Total Months", total_months)
    col2.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
    col3.metric("📊 Avg Monthly Revenue", f"${avg_revenue:,.2f}")

    # Charts
    st.subheader("Monthly Revenue Trend")
    fig1, ax1 = plt.subplots()
    revenue['month'] = pd.to_datetime(revenue['month'])
    ax1.plot(revenue['month'], revenue['total_revenue'], marker='o')
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Revenue")
    ax1.set_title("Monthly Revenue")
    st.pyplot(fig1)

    st.subheader("Loan Status Distribution")
    fig2, ax2 = plt.subplots()
    ax2.bar(status_counts['status'], status_counts['count'], color=['green', 'red', 'orange'])
    ax2.set_xlabel("Loan Status")
    ax2.set_ylabel("Count")
    ax2.set_title("Loan Status Distribution")
    st.pyplot(fig2)

    # Reconciliation summary
    rec_summary_path = REPORTS / "reconciliation_summary.csv"
    if rec_summary_path.exists():
        st.subheader("Reconciliation Summary")
        rec_summary = pd.read_csv(rec_summary_path)
        st.dataframe(rec_summary)

    # Gap analysis
    gap_processing_path = REPORTS / "gap_processing_summary.csv"
    if gap_processing_path.exists():
        st.subheader("Loan Processing Time Summary")
        gap_processing = pd.read_csv(gap_processing_path)
        st.dataframe(gap_processing)

    conn.close()
