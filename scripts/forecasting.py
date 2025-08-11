import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REPORTS = BASE / "reports"
db_path = REPORTS / "finance.db"
REPORTS.mkdir(exist_ok=True, parents=True)

def moving_average_forecast(series, window=3, horizon=3):
    # Simple moving average forecast for next h periods
    ma = series.rolling(window=window).mean()
    last_ma = ma.iloc[-1]
    return np.array([last_ma]*horizon)

def main():
    with sqlite3.connect(db_path) as conn:
        revenue = pd.read_sql("SELECT * FROM monthly_revenue ORDER BY month", conn)
    revenue['month'] = pd.to_datetime(revenue['month'])
    revenue = revenue.set_index('month')

    # Forecast next 3 months using simple moving average
    fc_values = moving_average_forecast(revenue['total_revenue'], window=3, horizon=3)
    future_months = pd.date_range(revenue.index[-1] + pd.offsets.MonthBegin(), periods=3, freq='MS')
    forecast_df = pd.DataFrame({"month": future_months, "forecast_revenue": fc_values})

    # Save forecast
    forecast_df.to_csv(REPORTS / "revenue_forecast.csv", index=False)

    # Plot historical + forecast
    plt.figure()
    revenue['total_revenue'].plot(label="Historical")
    plt.plot(future_months, fc_values, marker='o', label="Forecast")
    plt.title("Monthly Revenue & 3-Month Moving Average Forecast")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.legend()
    plt.tight_layout()
    plt.savefig(REPORTS / "revenue_forecast.png")

    print("Forecast generated: revenue_forecast.csv and revenue_forecast.png")

if __name__ == "__main__":
    main()
