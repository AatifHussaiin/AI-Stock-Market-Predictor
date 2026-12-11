
# ==========================================
# STOCKVISION AI - FEATURE ENGINEERING
# ==========================================

import numpy as np
import pandas as pd

from stock_config import (
    RAW_DATA_DIR,
    ADVANCED_DATA_DIR,
    FEATURE_COLUMNS
)


# ==========================================
# 1. RELATIVE STRENGTH INDEX
# ==========================================

def calculate_rsi(close, period=14):

    delta = close.diff()

    gain = delta.clip(lower=0)

    loss = -delta.clip(upper=0)

    average_gain = gain.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    average_loss = loss.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    rs = average_gain / average_loss.replace(
        0, np.nan
    )

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (average_loss == 0) &
        (average_gain > 0),
        100
    )

    rsi = rsi.mask(
        (average_gain == 0) &
        (average_loss > 0),
        0
    )

    rsi = rsi.mask(
        (average_gain == 0) &
        (average_loss == 0),
        50
    )

    return rsi


# ==========================================
# 2. GENERATE TECHNICAL FEATURES
# ==========================================

def create_features(data):

    df = data.copy()

    required_columns = [

        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"

    ]

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Missing required column: {column}"
            )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    numeric_columns = [

        "Open",
        "High",
        "Low",
        "Close",
        "Volume"

    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(
        subset=required_columns
    )

    df = df.drop_duplicates(
        subset=["Date"]
    )

    df = df.sort_values(
        "Date"
    ).reset_index(drop=True)

    df = df[
        (df["Close"] > 0) &
        (df["Open"] > 0) &
        (df["High"] > 0) &
        (df["Low"] > 0) &
        (df["Volume"] > 0)
    ].copy()


    # Daily stock return

    df["Return"] = df["Close"].pct_change(
        fill_method=None
    )


    # Simple moving averages

    df["SMA20"] = df["Close"].rolling(
        window=20
    ).mean()

    df["SMA50"] = df["Close"].rolling(
        window=50
    ).mean()

    df["SMA20_Ratio"] = (
        df["Close"] / df["SMA20"]
    ) - 1

    df["SMA50_Ratio"] = (
        df["Close"] / df["SMA50"]
    ) - 1


    # Exponential moving averages

    df["EMA12"] = df["Close"].ewm(
        span=12,
        adjust=False
    ).mean()

    df["EMA26"] = df["Close"].ewm(
        span=26,
        adjust=False
    ).mean()

    df["EMA12_Ratio"] = (
        df["Close"] / df["EMA12"]
    ) - 1

    df["EMA26_Ratio"] = (
        df["Close"] / df["EMA26"]
    ) - 1


    # Relative Strength Index

    df["RSI"] = calculate_rsi(
        df["Close"]
    )


    # MACD indicator

    df["MACD"] = (
        df["EMA12"] - df["EMA26"]
    )

    df["MACD_Signal"] = df["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    df["MACD_Ratio"] = (
        df["MACD"] / df["Close"]
    )

    df["MACD_Signal_Ratio"] = (
        df["MACD_Signal"] / df["Close"]
    )


    # Rolling volatility

    df["Volatility"] = df["Return"].rolling(
        window=20
    ).std()


    # Trading volume change

    df["Volume_Change"] = df["Volume"].pct_change(
        fill_method=None
    )


    # Intraday high-low range

    df["High_Low_Range"] = (

        df["High"] - df["Low"]

    ) / df["Close"]


    # Opening and closing price movement

    df["Open_Close_Change"] = (

        df["Close"] - df["Open"]

    ) / df["Open"]


    # Remove invalid values

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    df = df.dropna(
        subset=FEATURE_COLUMNS
    ).reset_index(drop=True)

    return df


# ==========================================
# 3. CREATE TRAINING TARGET
# ==========================================

def create_training_dataset(data):

    df = create_features(data)

    # The target is the following day's return

    df["Target_Return"] = (

        df["Close"].shift(-1) /
        df["Close"]

    ) - 1

    df["Target_Close"] = df["Close"].shift(-1)

    df["Target_Date"] = df["Date"].shift(-1)

    df = df.dropna(
        subset=[
            "Target_Return",
            "Target_Close",
            "Target_Date"
        ]
    ).reset_index(drop=True)

    return df


# ==========================================
# 4. TEST FEATURE ENGINEERING
# ==========================================

if __name__ == "__main__":

    input_file = (

        RAW_DATA_DIR /
        "AAPL_historical.csv"

    )

    output_file = (

        ADVANCED_DATA_DIR /
        "AAPL_features.csv"

    )

    print("Loading historical stock data...")

    data = pd.read_csv(input_file)

    # Use the cleaned dataset if raw CSV
    # contains Yahoo Finance multi-level headers

    if "Date" not in data.columns:

        from stock_config import DATA_DIR

        data = pd.read_csv(

            DATA_DIR /
            "processed" /
            "AAPL_cleaned.csv"

        )

    print("Original records:", len(data))

    features = create_training_dataset(data)

    if features.empty:

        from stock_config import DATA_DIR

        data = pd.read_csv(

            DATA_DIR /
            "processed" /
            "AAPL_cleaned.csv"

        )

        features = create_training_dataset(data)

    if features.empty:

        raise ValueError(
            "No valid feature records generated."
        )

    features.to_csv(
        output_file,
        index=False
    )

    print("\n====================================")

    print("FEATURE ENGINEERING COMPLETED!")

    print("====================================")

    print("Processed records:", len(features))

    print("Input features:", len(FEATURE_COLUMNS))

    print("\nGenerated features:")

    for feature in FEATURE_COLUMNS:

        print("-", feature)

    print("\nFirst 5 processed records:")

    print(

        features[
            ["Date", "Close", "Return", "RSI",
             "Volatility", "Target_Return"]
        ].head()

    )

    print("\nMissing feature values:")

    print(

        features[
            FEATURE_COLUMNS
        ].isnull().sum()

    )

    print("\nDataset saved:", output_file)

    print("\nFeature engineering successful!")
