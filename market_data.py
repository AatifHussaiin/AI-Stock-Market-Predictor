
import pandas as pd
import numpy as np
import yfinance as yf
import pandas_market_calendars as mcal


# Supported stock exchanges
US_STOCKS = {
    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "NVDA",
    "TSLA"
}

INDIAN_STOCKS = {
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS"
}

SUPPORTED_STOCKS = US_STOCKS | INDIAN_STOCKS


# Identify stock exchange
def get_exchange(ticker):

    ticker = ticker.upper().strip()

    if ticker in INDIAN_STOCKS:
        return "NSE"

    if ticker in US_STOCKS:
        return "NASDAQ"

    raise ValueError(f"Unsupported stock: {ticker}")


# Identify stock currency
def get_currency(ticker):

    exchange = get_exchange(ticker)

    if exchange == "NSE":
        return "INR"

    return "USD"


# Download latest completed trading sessions
def get_latest_stock_data(ticker="AAPL", lookback=60):

    ticker = ticker.upper().strip()

    exchange = get_exchange(ticker)

    print("\n" + "=" * 50)
    print("DOWNLOADING LATEST MARKET DATA")
    print("=" * 50)

    print("Stock:", ticker)
    print("Exchange:", exchange)
    print("Currency:", get_currency(ticker))

    # One year of data for technical indicators
    data = yf.download(
        ticker,
        period="1y",
        interval="1d",
        auto_adjust=True,
        progress=False,
        timeout=20
    )

    if data.empty:
        raise ValueError(
            f"Yahoo Finance returned no data for {ticker}."
        )

    # Handle Yahoo Finance MultiIndex columns
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    required_columns = [
        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    data = data[required_columns].copy()

    # Clean market data
    data["Date"] = pd.to_datetime(data["Date"]).dt.date

    numeric_columns = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    )

    data = data.dropna(subset=required_columns)

    data = data.drop_duplicates(
        subset=["Date"]
    )

    data = data.sort_values("Date")

    data = data[data["Close"] > 0]

    if data.empty:
        raise ValueError(
            "No valid market records received."
        )

    # Load the appropriate exchange calendar
    calendar = mcal.get_calendar(exchange)

    current_time = pd.Timestamp.now(tz="UTC")

    schedule = calendar.schedule(
        start_date=data["Date"].min(),
        end_date=data["Date"].max()
    )

    # Exclude trading sessions that have not closed
    completed_sessions = schedule[
        schedule["market_close"] <= current_time
    ]

    completed_dates = set(
        completed_sessions.index.date
    )

    data = data[
        data["Date"].isin(completed_dates)
    ].copy()

    data = data.reset_index(drop=True)

    # Extra observations for technical indicators
    minimum_records = lookback + 50

    if len(data) < minimum_records:

        raise ValueError(
            f"At least {minimum_records} completed "
            f"trading sessions are required. "
            f"Received {len(data)}."
        )

    print("\nMarket data downloaded successfully!")

    print("Completed sessions:", len(data))

    print(
        "Latest completed date:",
        data["Date"].iloc[-1]
    )

    print(
        f"Latest adjusted closing price: "
        f"{data['Close'].iloc[-1]:.2f} "
        f"{get_currency(ticker)}"
    )

    return data


# Find next scheduled trading session
def get_next_trading_date(ticker, last_date):

    exchange = get_exchange(ticker)

    calendar = mcal.get_calendar(exchange)

    last_date = pd.Timestamp(last_date).normalize()

    schedule = calendar.schedule(
        start_date=last_date + pd.Timedelta(days=1),
        end_date=last_date + pd.Timedelta(days=30)
    )

    if schedule.empty:
        raise ValueError(
            "Unable to determine next trading session."
        )

    return schedule.index[0].strftime("%Y-%m-%d")


# Test market data module
if __name__ == "__main__":

    test_stocks = [
        "AAPL",
        "RELIANCE.NS"
    ]

    for ticker in test_stocks:

        try:

            data = get_latest_stock_data(ticker)

            print("\nLATEST FIVE COMPLETED SESSIONS")

            print(data.tail().to_string(index=False))

            next_date = get_next_trading_date(
                ticker,
                data["Date"].iloc[-1]
            )

            print(
                "\nNext scheduled trading date:",
                next_date
            )

            print(
                f"\n{ticker}: TEST SUCCESSFUL"
            )

        except Exception as error:

            print(
                f"\n{ticker}: TEST FAILED"
            )

            print("Error:", error)

    print("\n" + "=" * 50)
    print("MARKET DATA TESTING COMPLETED")
    print("=" * 50)
