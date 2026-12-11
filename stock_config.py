
# ==========================================
# STOCKVISION AI - STOCK CONFIGURATION
# ==========================================

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

RAW_DATA_DIR = DATA_DIR / "raw"

ADVANCED_DATA_DIR = DATA_DIR / "advanced"

ADVANCED_MODEL_DIR = BASE_DIR / "models" / "advanced"


# Create required directories

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

ADVANCED_DATA_DIR.mkdir(parents=True, exist_ok=True)

ADVANCED_MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# SUPPORTED STOCKS
# ==========================================

STOCKS = {

    "AAPL": {
        "name": "Apple Inc.",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "MSFT": {
        "name": "Microsoft Corporation",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "GOOGL": {
        "name": "Alphabet Inc.",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "AMZN": {
        "name": "Amazon",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "NVDA": {
        "name": "NVIDIA Corporation",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "TSLA": {
        "name": "Tesla Inc.",
        "exchange": "NASDAQ",
        "calendar": "NASDAQ",
        "currency": "USD",
        "symbol": "$"
    },

    "RELIANCE.NS": {
        "name": "Reliance Industries",
        "exchange": "NSE",
        "calendar": "NSE",
        "currency": "INR",
        "symbol": "₹"
    },

    "TCS.NS": {
        "name": "Tata Consultancy Services",
        "exchange": "NSE",
        "calendar": "NSE",
        "currency": "INR",
        "symbol": "₹"
    },

    "INFY.NS": {
        "name": "Infosys",
        "exchange": "NSE",
        "calendar": "NSE",
        "currency": "INR",
        "symbol": "₹"
    },

    "HDFCBANK.NS": {
        "name": "HDFC Bank",
        "exchange": "NSE",
        "calendar": "NSE",
        "currency": "INR",
        "symbol": "₹"
    }

}


# ==========================================
# MODEL CONFIGURATION
# ==========================================

DEFAULT_STOCK = "AAPL"

LOOKBACK = 60

TRAIN_RATIO = 0.70

VALIDATION_RATIO = 0.10

TEST_RATIO = 0.20

EPOCHS = 40

BATCH_SIZE = 32

RANDOM_SEED = 42


FEATURE_COLUMNS = [

    "Return",

    "SMA20_Ratio",

    "SMA50_Ratio",

    "EMA12_Ratio",

    "EMA26_Ratio",

    "RSI",

    "MACD_Ratio",

    "MACD_Signal_Ratio",

    "Volatility",

    "Volume_Change",

    "High_Low_Range",

    "Open_Close_Change"

]


if __name__ == "__main__":

    print("StockVision AI Configuration")

    print("=" * 45)

    print("Supported stocks:", len(STOCKS))

    print("Lookback period:", LOOKBACK)

    print("Input features:", len(FEATURE_COLUMNS))

    print("\nAvailable companies:\n")

    for ticker, details in STOCKS.items():

        print(
            ticker,
            "-",
            details["name"],
            "-",
            details["currency"]
        )

    print("\nConfiguration loaded successfully!")
