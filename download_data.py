import yfinance as yf
import os

# Stock we want to download
ticker = "AAPL"

# Download 5 years of historical data
data = yf.download(
    ticker,
    period="5y",
    interval="1d"
)

# Flatten yfinance's MultiIndex columns
if hasattr(data.columns, "levels"):
    data.columns = data.columns.get_level_values(0)

# Create the raw data folder
os.makedirs("data/raw", exist_ok=True)

# Save the data as CSV
file_path = f"data/raw/{ticker}_historical.csv"
data.to_csv(file_path)

print(f"\nData saved successfully to: {file_path}")
print(f"Total rows: {len(data)}")
print(f"Total columns: {len(data.columns)}")

print("\nColumns:")
print(data.columns.tolist())

print("\nFirst 5 rows:")
print(data.head())