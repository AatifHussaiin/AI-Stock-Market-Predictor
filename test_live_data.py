
import yfinance as yf
import pandas as pd

ticker = "AAPL"

print("Connecting to Yahoo Finance...")
print("Downloading recent stock data...")

try:
    data = yf.download(
        ticker,
        period="6mo",
        interval="1d",
        auto_adjust=True,
        progress=False,
        timeout=20
    )

    if data.empty:
        raise ValueError("No stock data received.")

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    data = data.dropna(
        subset=["Close"]
    ).sort_values("Date")

    print("\n====================================")
    print("LATEST STOCK DATA RECEIVED!")
    print("====================================")

    print("Stock:", ticker)
    print("Total records:", len(data))

    print("\nAvailable columns:")
    print(data.columns.tolist())

    print("\nLatest 5 records:")
    print(data.tail())

    print("\nLatest available date:")
    print(data["Date"].iloc[-1])

    print("\nLatest available daily price:")
    print(f"${data['Close'].iloc[-1]:.2f}")

    if len(data) >= 60:
        print("\nSufficient data for LSTM prediction!")
    else:
        print("\nInsufficient data for LSTM prediction.")

    print("\nYahoo Finance connectivity successful!")

except Exception as error:
    print("\nUnable to download stock data.")
    print("Error:", error)
