
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from flask import Flask, render_template, jsonify, request
from tensorflow.keras.models import load_model
from market_data import get_latest_stock_data


# ==========================================
# 1. INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# 2. LOAD TRAINED LSTM MODEL
# ==========================================

print("Loading trained LSTM model...")

model = load_model(
    BASE_DIR / "models/lstm_model.keras",
    compile=False
)


# ==========================================
# 3. LOAD SAVED SCALER
# ==========================================

scaler = joblib.load(
    BASE_DIR / "models/scaler.pkl"
)


# ==========================================
# 4. LOAD HISTORICAL STOCK DATA
# ==========================================

historical_data = pd.read_csv(
    BASE_DIR / "data/processed/AAPL_cleaned.csv"
)


# ==========================================
# 5. LOAD MODEL PREDICTIONS
# ==========================================

predictions = pd.read_csv(
    BASE_DIR / "data/processed/predictions.csv"
)


# ==========================================
# 6. LOAD EVALUATION METRICS
# ==========================================

with open(
    BASE_DIR / "data/processed/metrics.json"
) as file:

    metrics = json.load(file)

print("All project files loaded successfully!")


# ==========================================
# 7. HOMEPAGE
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        metrics=metrics
    )


# ==========================================
# 8. HISTORICAL STOCK DATA API
# ==========================================

@app.route("/api/historical")
def historical():

    return jsonify({

        "ticker": "AAPL",

        "dates": historical_data["Date"].tolist(),

        "prices": historical_data["Close"].tolist(),

        "open": historical_data["Open"].tolist(),

        "high": historical_data["High"].tolist(),

        "low": historical_data["Low"].tolist(),

        "volume": historical_data["Volume"].tolist()

    })


# ==========================================
# 9. ACTUAL VS PREDICTED DATA API
# ==========================================

@app.route("/api/predictions")
def prediction_data():

    return jsonify({

        "dates": predictions["Date"].tolist(),

        "actual": predictions["Actual"].tolist(),

        "predicted": predictions["Predicted"].tolist(),

        "baseline": predictions["Baseline"].tolist(),

        "errors": predictions["Absolute_Error"].tolist()

    })


# ==========================================
# 10. MODEL EVALUATION METRICS API
# ==========================================

@app.route("/api/metrics")
def model_metrics():

    return jsonify(metrics)


# ==========================================
# 11. STOCK PRICE PREDICTION API
# ==========================================

@app.route("/api/predict")
def predict():

    try:

        mode = request.args.get(
            "mode", "historical"
        )

        if mode not in ["historical", "latest"]:

            return jsonify({
                "success": False,
                "error": "Invalid prediction mode."
            }), 400

        lookback = int(model.input_shape[1])

        warning = None

        # Select prediction data source
        if mode == "latest":

            try:

                selected_data = get_latest_stock_data(
                    ticker="AAPL",
                    lookback=lookback
                )

                source = "Yahoo Finance"

                latest = True

            except Exception as error:

                print("Yahoo Finance error:", error)

                selected_data = historical_data.copy()

                source = "Saved historical dataset"

                latest = False

                warning = (
                    "Latest data unavailable. "
                    "Using saved historical data instead."
                )

        else:

            selected_data = historical_data.copy()

            source = "Saved historical dataset"

            latest = False

        # Extract last 60 closing prices
        last_prices = selected_data[
            ["Close"]
        ].tail(lookback).values

        if len(last_prices) < lookback:

            raise ValueError(
                "Insufficient historical stock data."
            )

        # Normalize prices
        scaled_prices = scaler.transform(
            last_prices
        )

        # Reshape for LSTM
        model_input = scaled_prices.reshape(
            1, lookback, 1
        )

        # Generate prediction
        scaled_prediction = model.predict(
            model_input,
            verbose=0
        )

        # Convert prediction back into USD
        predicted_price = float(
            scaler.inverse_transform(
                scaled_prediction
            )[0, 0]
        )

        last_price = float(
            selected_data["Close"].iloc[-1]
        )

        if not np.isfinite(predicted_price) or predicted_price <= 0:
            raise ValueError("Model produced an invalid price.")

        last_date = pd.Timestamp(
            selected_data["Date"].iloc[-1]
        ).strftime("%Y-%m-%d")

        # Calculate percentage movement
        change = (
            (predicted_price - last_price)
            / last_price
        ) * 100

        # Check original training price range
        outside_training_range = bool(

            np.any(
                last_prices > scaler.data_max_[0]
            )

            or

            np.any(
                last_prices < scaler.data_min_[0]
            )

        )

        model_warning = None

        if outside_training_range:

            model_warning = (
                "Recent prices exceed the original "
                "training range. Prediction reliability "
                "may be reduced."
            )

        # Identify predicted market trend
        if change > 0:

            trend = "Bullish"

        elif change < 0:

            trend = "Bearish"

        else:

            trend = "Neutral"

        # Return prediction results
        return jsonify({

            "success": True,

            "ticker": "AAPL",

            "company": "Apple Inc.",

            "last_date": last_date,

            "last_price": round(last_price, 2),

            "predicted_price": round(
                predicted_price, 2
            ),

            "predicted_change": round(change, 2),

            "trend": trend,

            "data_source": source,

            "live": False,

            "latest_data": latest,

            "records_used": lookback,

            "warning": warning,

            "model_warning": model_warning

        })

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 500


# ==========================================
# 12. LATEST MARKET DATA API
# ==========================================

@app.route("/api/latest")
def latest_market_data():

    try:

        data = get_latest_stock_data("AAPL")

        return jsonify({

            "success": True,

            "ticker": "AAPL",

            "dates": [
                str(date) for date in data["Date"]
            ],

            "prices": data["Close"].tolist(),

            "open": data["Open"].tolist(),

            "high": data["High"].tolist(),

            "low": data["Low"].tolist(),

            "volume": data["Volume"].tolist(),

            "last_price": round(
                float(data["Close"].iloc[-1]), 2
            ),

            "last_date": str(
                data["Date"].iloc[-1]
            )

        })

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 503


# ==========================================
# 13. START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("\n====================================")
    print("STOCKVISION AI")
    print("AI STOCK MARKET PREDICTOR")
    print("====================================")
    print("Flask server is starting...")
    print("Open http://127.0.0.1:5000")
    print("====================================\n")

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False

    )
