
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
from functools import lru_cache
from threading import Lock

import numpy as np
import pandas as pd
import joblib

from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    send_file
)

from tensorflow.keras.models import load_model

from stock_config import (
    STOCKS,
    DEFAULT_STOCK,
    DATA_DIR,
    ADVANCED_DATA_DIR,
    ADVANCED_MODEL_DIR,
    FEATURE_COLUMNS,
    LOOKBACK
)

from feature_engineering import create_features

from market_data import (
    get_latest_stock_data,
    get_next_trading_date
)


app = Flask(__name__)

prediction_lock = Lock()


# ==========================================
# 1. STOCK VALIDATION
# ==========================================

def validate_ticker(ticker):

    ticker = ticker.upper().strip()

    if ticker not in STOCKS:
        raise ValueError("Unsupported stock symbol.")

    return ticker


# ==========================================
# 2. LOAD TRAINED MODEL AND SCALERS
# ==========================================

@lru_cache(maxsize=10)
def load_stock_model(ticker):

    ticker = validate_ticker(ticker)

    model_dir = ADVANCED_MODEL_DIR / ticker

    print("Loading advanced model:", ticker)

    model = load_model(
        model_dir / "advanced_lstm.keras",
        compile=False
    )

    feature_scaler = joblib.load(
        model_dir / "feature_scaler.pkl"
    )

    target_scaler = joblib.load(
        model_dir / "target_scaler.pkl"
    )

    return model, feature_scaler, target_scaler


# ==========================================
# 3. LOAD HISTORICAL DATA
# ==========================================

@lru_cache(maxsize=10)
def load_historical_data(ticker):

    ticker = validate_ticker(ticker)

    file_path = (
        ADVANCED_DATA_DIR /
        "historical" /
        f"{ticker}_historical.csv"
    )

    data = pd.read_csv(file_path)

    data["Date"] = pd.to_datetime(data["Date"])

    return data.sort_values("Date").reset_index(drop=True)


# ==========================================
# 4. LOAD MODEL METRICS
# ==========================================

@lru_cache(maxsize=10)
def load_metrics(ticker):

    ticker = validate_ticker(ticker)

    file_path = (
        ADVANCED_DATA_DIR /
        ticker /
        "metrics.json"
    )

    with open(file_path, encoding="utf-8") as file:

        return json.load(file)


# ==========================================
# 5. SERIALIZE MARKET DATA
# ==========================================

def serialize_market_data(data):

    return {

        "dates": pd.to_datetime(
            data["Date"]
        ).dt.strftime("%Y-%m-%d").tolist(),

        "prices": data["Close"].tolist(),

        "open": data["Open"].tolist(),

        "high": data["High"].tolist(),

        "low": data["Low"].tolist(),

        "volume": data["Volume"].tolist()

    }


# ==========================================
# 6. ADVANCED LSTM PREDICTION
# ==========================================

def predict_next_price(ticker, data):

    model, feature_scaler, target_scaler = (
        load_stock_model(ticker)
    )

    metrics = load_metrics(ticker)

    features = create_features(data)

    feature_columns = metrics["features"]

    lookback = int(model.input_shape[1])

    if feature_columns != FEATURE_COLUMNS:

        raise ValueError(
            "Feature configuration does not match "
            "the trained model."
        )

    if len(features) < lookback:

        raise ValueError(
            "Insufficient feature records."
        )

    recent_features = features[
        feature_columns
    ].tail(lookback).to_numpy(dtype=np.float64)

    if not np.isfinite(recent_features).all():

        raise ValueError("Invalid input features.")

    scaled_features = feature_scaler.transform(
        recent_features
    )

    model_input = scaled_features.reshape(
        1,
        lookback,
        len(feature_columns)
    ).astype(np.float32)

    with prediction_lock:

        scaled_prediction = model.predict(
            model_input,
            verbose=0
        )

    predicted_return = float(
        target_scaler.inverse_transform(
            scaled_prediction
        )[0, 0]
    )

    last_price = float(
        features["Close"].iloc[-1]
    )

    predicted_price = last_price * (
        1 + predicted_return
    )

    if (
        not np.isfinite(predicted_price)
        or predicted_price <= 0
    ):

        raise ValueError(
            "Model produced an invalid prediction."
        )

    last_date = pd.Timestamp(
        features["Date"].iloc[-1]
    ).strftime("%Y-%m-%d")

    next_date = get_next_trading_date(
        ticker,
        last_date
    )

    if predicted_return > 0:

        trend = "Bullish"

    elif predicted_return < 0:

        trend = "Bearish"

    else:

        trend = "Neutral"

    warning = None

    if np.any(np.abs(scaled_features) > 5):

        warning = (
            "Some recent indicators are unusually "
            "far from their training distribution. "
            "Forecast reliability may be reduced."
        )

    return {

        "last_date": last_date,

        "prediction_date": next_date,

        "last_price": round(last_price, 2),

        "predicted_price": round(
            predicted_price, 2
        ),

        "predicted_change": round(
            predicted_return * 100, 4
        ),

        "trend": trend,

        "records_used": lookback,

        "feature_count": len(feature_columns),

        "model_warning": warning

    }


# ==========================================
# 7. DASHBOARD ROUTE
# ==========================================

@app.route("/")
def dashboard():

    return render_template(
        "index.html",
        stocks=STOCKS,
        default_stock=DEFAULT_STOCK
    )


# ==========================================
# 8. SUPPORTED STOCKS API
# ==========================================

@app.route("/api/stocks")
def stocks_api():

    return jsonify(STOCKS)


# ==========================================
# 9. HISTORICAL DATA API
# ==========================================

@app.route("/api/historical")
def historical_api():

    try:

        ticker = validate_ticker(
            request.args.get(
                "ticker", DEFAULT_STOCK
            )
        )

        data = load_historical_data(ticker)

        return jsonify({

            "success": True,

            "ticker": ticker,

            "company": STOCKS[ticker]["name"],

            "currency": STOCKS[ticker]["currency"],

            **serialize_market_data(data)

        })

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 400


# ==========================================
# 10. MODEL METRICS API
# ==========================================

@app.route("/api/metrics")
def metrics_api():

    try:

        ticker = validate_ticker(
            request.args.get(
                "ticker", DEFAULT_STOCK
            )
        )

        metrics = load_metrics(ticker).copy()

        if ticker == "AAPL":

            original_file = (
                DATA_DIR /
                "processed" /
                "metrics.json"
            )

            if original_file.exists():

                with open(
                    original_file,
                    encoding="utf-8"
                ) as file:

                    metrics["original_model"] = (
                        json.load(file)
                    )

        return jsonify(metrics)

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 400


# ==========================================
# 11. TEST PREDICTIONS API
# ==========================================

@app.route("/api/predictions")
def predictions_api():

    try:

        ticker = validate_ticker(
            request.args.get(
                "ticker", DEFAULT_STOCK
            )
        )

        data = pd.read_csv(
            ADVANCED_DATA_DIR /
            ticker /
            "predictions.csv"
        )

        return jsonify({

            "success": True,

            "dates": data["Date"].tolist(),

            "actual": data["Actual"].tolist(),

            "predicted": data["Predicted"].tolist(),

            "baseline": data["Baseline"].tolist(),

            "errors": data["Absolute_Error"].tolist()

        })

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 400


# ==========================================
# 12. NEXT SESSION PREDICTION API
# ==========================================

@app.route("/api/predict")
def prediction_api():

    try:

        ticker = validate_ticker(
            request.args.get(
                "ticker", DEFAULT_STOCK
            )
        )

        mode = request.args.get(
            "mode", "historical"
        )

        if mode not in ["historical", "latest"]:

            raise ValueError(
                "Invalid prediction mode."
            )

        warning = None

        latest_data = False

        source = "Saved historical dataset"

        if mode == "latest":

            try:

                data = get_latest_stock_data(
                    ticker,
                    lookback=LOOKBACK
                )

                source = "Yahoo Finance"

                latest_data = True

            except Exception as error:

                print("Market data error:", error)

                data = load_historical_data(ticker)

                warning = (
                    "Latest market data unavailable. "
                    "Using saved historical data instead."
                )

        else:

            data = load_historical_data(ticker)

        result = predict_next_price(
            ticker,
            data
        )

        return jsonify({

            "success": True,

            "ticker": ticker,

            "company": STOCKS[ticker]["name"],

            "currency": STOCKS[ticker]["currency"],

            "symbol": STOCKS[ticker]["symbol"],

            "data_source": source,

            "latest_data": latest_data,

            "warning": warning,

            "market_data": serialize_market_data(data),

            **result

        })

    except Exception as error:

        print("Prediction error:", error)

        return jsonify({

            "success": False,

            "error": str(error)

        }), 500


# ==========================================
# 13. EVALUATION CHARTS
# ==========================================

@app.route("/api/chart/<ticker>/<chart_name>")
def evaluation_chart(ticker, chart_name):

    try:

        ticker = validate_ticker(ticker)

        allowed_charts = {

            "training_loss.png",

            "actual_vs_predicted.png",

            "prediction_error.png",

            "model_comparison.png"

        }

        if chart_name not in allowed_charts:

            raise ValueError("Invalid chart name.")

        return send_file(

            ADVANCED_DATA_DIR /
            ticker /
            chart_name,

            mimetype="image/png"

        )

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 404


# ==========================================
# 14. ALL MODELS SUMMARY
# ==========================================

@app.route("/api/summary")
def summary_api():

    with open(

        ADVANCED_DATA_DIR /
        "all_models_summary.json",

        encoding="utf-8"

    ) as file:

        return jsonify(json.load(file))


# ==========================================
# 15. DOWNLOAD PREDICTION REPORT
# ==========================================

@app.route("/api/download/<ticker>")
def download_report(ticker):

    try:

        ticker = validate_ticker(ticker)

        return send_file(

            ADVANCED_DATA_DIR /
            ticker /
            "predictions.csv",

            as_attachment=True,

            download_name=(
                f"{ticker}_prediction_report.csv"
            ),

            mimetype="text/csv"

        )

    except Exception as error:

        return jsonify({

            "success": False,

            "error": str(error)

        }), 400


@app.route("/api/download-summary")
def download_summary():

    return send_file(

        ADVANCED_DATA_DIR /
        "all_models_summary.csv",

        as_attachment=True,

        download_name="StockVision_AI_Model_Summary.csv",

        mimetype="text/csv"

    )


# ==========================================
# 16. START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 55)

    print("STOCKVISION AI")

    print("MULTIPLE STOCK MARKET PREDICTOR")

    print("=" * 55)

    print("Supported stocks:", len(STOCKS))

    print("Model: Advanced Return-Based LSTM")

    print("Technical features:", len(FEATURE_COLUMNS))

    print("Lookback:", LOOKBACK)

    print("\nOpen http://127.0.0.1:5000")

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False,

        threaded=True

    )
