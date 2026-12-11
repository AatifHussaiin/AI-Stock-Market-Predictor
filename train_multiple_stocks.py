
# ==========================================
# STOCKVISION AI - MULTIPLE STOCK TRAINING
# ==========================================

import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
import time
import argparse
import traceback

import pandas as pd
import yfinance as yf

from stock_config import (
    STOCKS,
    DATA_DIR,
    ADVANCED_DATA_DIR,
    ADVANCED_MODEL_DIR
)

from feature_engineering import (
    create_training_dataset
)

from train_advanced_model import (
    train_advanced_model
)


# ==========================================
# 1. TRAINING CONFIGURATION
# ==========================================

START_DATE = "2021-08-31"

# Yahoo Finance end date is exclusive.
# This includes data through 2026-08-31.

END_DATE = "2026-09-01"

MINIMUM_RECORDS = 500

MAX_RETRIES = 3


HISTORICAL_DIR = (
    ADVANCED_DATA_DIR / "historical"
)

HISTORICAL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# 2. DOWNLOAD HISTORICAL STOCK DATA
# ==========================================

def download_stock_data(ticker):

    print("\nDownloading data for:", ticker)

    print("Start date:", START_DATE)

    print("End date (exclusive):", END_DATE)

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            data = yf.download(

                ticker,

                start=START_DATE,

                end=END_DATE,

                interval="1d",

                auto_adjust=True,

                progress=False,

                timeout=30

            )

            if data.empty:

                raise ValueError(
                    "No stock data received."
                )

            # Flatten Yahoo Finance columns

            if isinstance(
                data.columns,
                pd.MultiIndex
            ):

                data.columns = (
                    data.columns.get_level_values(0)
                )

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
                        f"Missing column: {column}"
                    )

            data = data[required_columns].copy()

            data["Date"] = pd.to_datetime(

                data["Date"],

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

                data[column] = pd.to_numeric(

                    data[column],

                    errors="coerce"

                )

            data = data.dropna()

            data = data.drop_duplicates(
                subset=["Date"]
            )

            data = data.sort_values(
                "Date"
            ).reset_index(drop=True)

            data = data[

                (data["Open"] > 0) &

                (data["High"] > 0) &

                (data["Low"] > 0) &

                (data["Close"] > 0) &

                (data["Volume"] > 0)

            ].reset_index(drop=True)

            if len(data) < MINIMUM_RECORDS:

                raise ValueError(

                    f"Insufficient data: "
                    f"{len(data)} records."

                )

            print("Download successful!")

            print("Total records:", len(data))

            print(

                "First date:",

                data["Date"].iloc[0]

            )

            print(

                "Last date:",

                data["Date"].iloc[-1]

            )

            return data

        except Exception as error:

            last_error = error

            print(

                f"Attempt {attempt} failed:",

                error

            )

            if attempt < MAX_RETRIES:

                print("Retrying in 5 seconds...")

                time.sleep(5)

    raise RuntimeError(

        f"Unable to download {ticker}: "
        f"{last_error}"

    )


# ==========================================
# 3. LOAD OR DOWNLOAD STOCK DATA
# ==========================================

def prepare_historical_data(ticker):

    historical_file = (

        HISTORICAL_DIR /

        f"{ticker}_historical.csv"

    )

    # Preserve the original Apple dataset

    if ticker == "AAPL":

        original_file = (

            DATA_DIR /

            "processed" /

            "AAPL_cleaned.csv"

        )

        if original_file.exists():

            data = pd.read_csv(original_file)

            data.to_csv(

                historical_file,

                index=False

            )

            print(
                "Using original Apple dataset."
            )

            return data

    # Reuse previously downloaded data

    if historical_file.exists():

        data = pd.read_csv(historical_file)

        if len(data) >= MINIMUM_RECORDS:

            print(

                "Using saved historical data:",

                ticker

            )

            return data

    # Download new data

    data = download_stock_data(ticker)

    data.to_csv(

        historical_file,

        index=False

    )

    print("Historical data saved.")

    return data


# ==========================================
# 4. FEATURE ENGINEERING
# ==========================================

def prepare_features(ticker, data):

    print("\nGenerating technical features...")

    features = create_training_dataset(data)

    if len(features) < 300:

        raise ValueError(

            f"Insufficient feature records "
            f"for {ticker}."

        )

    feature_file = (

        ADVANCED_DATA_DIR /

        f"{ticker}_features.csv"

    )

    features.to_csv(

        feature_file,

        index=False

    )

    print(

        "Feature records:",

        len(features)

    )

    print(

        "Feature dataset saved:",

        feature_file

    )

    return features


# ==========================================
# 5. CHECK EXISTING TRAINED MODEL
# ==========================================

def model_exists(ticker):

    model_dir = (

        ADVANCED_MODEL_DIR / ticker

    )

    data_dir = (

        ADVANCED_DATA_DIR / ticker

    )

    required_files = [

        model_dir / "advanced_lstm.keras",

        model_dir / "feature_scaler.pkl",

        model_dir / "target_scaler.pkl",

        data_dir / "metrics.json",

        data_dir / "predictions.csv",

        data_dir / "training_history.csv",

        data_dir / "training_loss.png",

        data_dir / "actual_vs_predicted.png",

        data_dir / "prediction_error.png",

        data_dir / "model_comparison.png"

    ]

    return all(

        file.exists()

        for file in required_files

    )


# ==========================================
# 6. LOAD SAVED MODEL METRICS
# ==========================================

def load_saved_metrics(ticker):

    metrics_file = (

        ADVANCED_DATA_DIR /

        ticker /

        "metrics.json"

    )

    with open(

        metrics_file,

        "r",

        encoding="utf-8"

    ) as file:

        return json.load(file)


# ==========================================
# 7. TRAIN INDIVIDUAL STOCK
# ==========================================

def train_stock(ticker, force=False):

    print("\n" + "=" * 55)

    print("STOCK:", ticker)

    print("COMPANY:", STOCKS[ticker]["name"])

    print("CURRENCY:", STOCKS[ticker]["currency"])

    print("=" * 55)

    # Prepare historical data for dashboard

    historical_data = prepare_historical_data(

        ticker

    )

    # Skip completed models unless requested

    if model_exists(ticker) and not force:

        print(

            "Trained model already exists."

        )

        print("Skipping retraining.")

        return load_saved_metrics(ticker)

    # Generate technical features

    prepare_features(

        ticker,

        historical_data

    )

    # Train and evaluate LSTM

    metrics = train_advanced_model(ticker)

    return metrics


# ==========================================
# 8. GENERATE COMBINED MODEL SUMMARY
# ==========================================

def generate_summary():

    rows = []

    for ticker, details in STOCKS.items():

        if not model_exists(ticker):

            continue

        try:

            metrics = load_saved_metrics(

                ticker

            )

            rows.append({

                "Ticker": ticker,

                "Company": details["name"],

                "Exchange": details["exchange"],

                "Currency": details["currency"],

                "MAE": metrics["mae"],

                "RMSE": metrics["rmse"],

                "MAPE": metrics["mape"],

                "R2": metrics["r2"],

                "Directional_Accuracy":

                    metrics["directional_accuracy"],

                "Baseline_MAE":

                    metrics["baseline_mae"],

                "Baseline_RMSE":

                    metrics["baseline_rmse"],

                "Baseline_MAPE":

                    metrics["baseline_mape"],

                "Beats_Baseline_MAE":

                    metrics["beats_baseline"],

                "Testing_Records":

                    metrics["testing_records"],

                "Best_Epoch":

                    metrics["best_epoch"],

                "Test_Start_Date":

                    metrics["test_start_date"],

                "Test_End_Date":

                    metrics["test_end_date"]

            })

        except Exception as error:

            print(

                f"Unable to read metrics for "
                f"{ticker}: {error}"

            )

    summary = pd.DataFrame(rows)

    if summary.empty:

        print("No trained models available.")

        return summary

    summary = summary.sort_values(

        "MAPE"

    ).reset_index(drop=True)

    summary.to_csv(

        ADVANCED_DATA_DIR /

        "all_models_summary.csv",

        index=False

    )

    summary.to_json(

        ADVANCED_DATA_DIR /

        "all_models_summary.json",

        orient="records",

        indent=4,

        force_ascii=False

    )

    return summary


# ==========================================
# 9. TRAIN MULTIPLE STOCKS
# ==========================================

def train_multiple_stocks(

    tickers=None,

    force=False

):

    if tickers is None:

        tickers = list(STOCKS.keys())

    successful = []

    failed = {}

    start_time = time.time()

    print("\n" + "=" * 55)

    print("STOCKVISION AI")

    print("MULTIPLE STOCK MODEL TRAINING")

    print("=" * 55)

    print("Selected companies:", len(tickers))

    print("Stocks:", ", ".join(tickers))

    for index, ticker in enumerate(

        tickers,

        start=1

    ):

        print(

            f"\nProcessing stock "
            f"{index}/{len(tickers)}"

        )

        try:

            metrics = train_stock(

                ticker,

                force=force

            )

            successful.append(ticker)

            print("\nSTOCK COMPLETED:", ticker)

            print(

                f"MAPE: "
                f"{metrics['mape']:.4f}%"

            )

            print(

                f"MAE: "
                f"{metrics['mae']:.4f}"

            )

        except Exception as error:

            failed[ticker] = str(error)

            print("\nTRAINING FAILED:", ticker)

            print("Error:", error)

            traceback.print_exc()

            print(

                "Continuing with next stock..."

            )

    # Generate summary of all saved models

    summary = generate_summary()

    elapsed = (

        time.time() - start_time

    ) / 60

    print("\n" + "=" * 55)

    print("MULTIPLE STOCK TRAINING COMPLETED")

    print("=" * 55)

    print("Selected stocks:", len(tickers))

    print("Successful stocks:", len(successful))

    print("Failed stocks:", len(failed))

    print(

        f"Total execution time: "
        f"{elapsed:.2f} minutes"

    )

    print("\nSUCCESSFUL STOCKS:")

    for ticker in successful:

        print("-", ticker)

    if failed:

        print("\nFAILED STOCKS:")

        for ticker, error in failed.items():

            print("-", ticker, ":", error)

    if not summary.empty:

        print("\nALL TRAINED MODEL RESULTS")

        print("-" * 75)

        display_columns = [

            "Ticker",

            "Currency",

            "MAE",

            "RMSE",

            "MAPE",

            "R2",

            "Directional_Accuracy",

            "Beats_Baseline_MAE"

        ]

        print(

            summary[display_columns]

            .round(4)

            .to_string(index=False)

        )

        print(

            "\nSummary saved:",

            ADVANCED_DATA_DIR /

            "all_models_summary.csv"

        )

    # Save training execution report

    report = {

        "selected_stocks": tickers,

        "successful_stocks": successful,

        "failed_stocks": failed,

        "execution_time_minutes": round(

            elapsed,

            2

        )

    }

    with open(

        ADVANCED_DATA_DIR /

        "training_report.json",

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            report,

            file,

            indent=4

        )

    print("\nTraining report saved.")

    print("StockVision AI training finished!")


# ==========================================
# 10. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(

        description=(

            "Train individual LSTM models "
            "for multiple stocks"

        )

    )

    parser.add_argument(

        "--tickers",

        nargs="+",

        choices=list(STOCKS.keys()),

        default=None,

        help="Select specific stock symbols"

    )

    parser.add_argument(

        "--force",

        action="store_true",

        help="Retrain existing models"

    )

    args = parser.parse_args()

    train_multiple_stocks(

        tickers=args.tickers,

        force=args.force

    )
