
import yfinance as yf
import pandas as pd
import pandas_market_calendars as mcal

from datetime import datetime
from zoneinfo import ZoneInfo


def get_latest_stock_data(ticker="AAPL", lookback=60):

    print(f"Downloading latest data for {ticker}...")

    data = yf.download(
        ticker,
        period="6mo",
        interval="1d",
        auto_adjust=True,
        progress=False,
        timeout=20
    )

    if data.empty:
        raise ValueError("Yahoo Finance returned no data.")

    # Handle multi-level column names
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    data["Date"] = pd.to_datetime(
        data["Date"]
    ).dt.date

    # Remove missing values and duplicate dates
    data = data.dropna(
        subset=["Close", "Open", "High", "Low", "Volume"]
    )

    data = data.drop_duplicates(
        subset=["Date"]
    ).sort_values("Date")

    # Identify completed NASDAQ trading sessions
    calendar = mcal.get_calendar("NASDAQ")

    now = pd.Timestamp.now(tz="UTC")

    schedule = calendar.schedule(
        start_date=data["Date"].min(),
        end_date=data["Date"].max()
    )

    completed_sessions = schedule[
        schedule["market_close"] <= now
    ]

    completed_dates = set(
        completed_sessions.index.date
    )

    # Exclude unfinished trading sessions
    data = data[
        data["Date"].isin(completed_dates)
    ].copy()

    data = data.reset_index(drop=True)

    if len(data) < lookback:
        raise ValueError(
            f"At least {lookback} completed trading "
            "sessions are required."
        )

    print("Latest market data downloaded successfully.")
    print("Completed sessions:", len(data))
    print("Latest completed date:", data["Date"].iloc[-1])

    return data


# Test this module independently
if __name__ == "__main__":

    try:
        data = get_latest_stock_data("AAPL")

        print("\nLATEST COMPLETED MARKET DATA")
        print(data.tail())

        print(
            f"\nLatest closing price: "
            f"${data['Close'].iloc[-1]:.2f}"
        )

        print("\nMarket data module is working!")

    except Exception as error:
        print("Error:", error)
