
import os
import json
import numpy as np
import pandas as pd
import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from tensorflow.keras.models import load_model

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    mean_absolute_percentage_error,
    r2_score
)

# 1. Create required folders
os.makedirs("static/images", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# 2. Load trained LSTM model
print("Loading trained LSTM model...")

model = load_model(
    "models/lstm_model.keras",
    compile=False
)

print("Model loaded successfully!")

# 3. Load saved scaler
scaler = joblib.load("models/scaler.pkl")

# 4. Load testing data
X_test = np.load("data/processed/X_test.npy")
y_test = np.load("data/processed/y_test.npy")

test_dates = pd.read_csv(
    "data/processed/test_dates.csv"
)

test_dates["Date"] = pd.to_datetime(
    test_dates["Date"]
)

print("Testing sequences:", len(X_test))

# 5. Generate stock price predictions
print("\nGenerating stock price predictions...")

predicted_scaled = model.predict(
    X_test,
    verbose=0
)

# 6. Convert normalized values back into prices
predicted_prices = scaler.inverse_transform(
    predicted_scaled.reshape(-1, 1)
).flatten()

actual_prices = scaler.inverse_transform(
    y_test.reshape(-1, 1)
).flatten()

# 7. Calculate evaluation metrics
mae = mean_absolute_error(
    actual_prices,
    predicted_prices
)

rmse = np.sqrt(
    mean_squared_error(
        actual_prices,
        predicted_prices
    )
)

mape = mean_absolute_percentage_error(
    actual_prices,
    predicted_prices
) * 100

r2 = r2_score(
    actual_prices,
    predicted_prices
)

# 8. Create a simple baseline model
# Baseline prediction = previous day's closing price

baseline_prices = scaler.inverse_transform(
    X_test[:, -1, 0].reshape(-1, 1)
).flatten()

baseline_mae = mean_absolute_error(
    actual_prices,
    baseline_prices
)

baseline_rmse = np.sqrt(
    mean_squared_error(
        actual_prices,
        baseline_prices
    )
)

baseline_mape = mean_absolute_percentage_error(
    actual_prices,
    baseline_prices
) * 100

# 9. Load cleaned historical stock data
data = pd.read_csv(
    "data/processed/AAPL_cleaned.csv"
)

data["Date"] = pd.to_datetime(data["Date"])

# 10. Predict the next trading day's price
lookback = X_test.shape[1]

last_sequence = data[["Close"]].tail(
    lookback
).values

last_sequence_scaled = scaler.transform(
    last_sequence
)

last_sequence_scaled = last_sequence_scaled.reshape(
    1, lookback, 1
)

next_prediction_scaled = model.predict(
    last_sequence_scaled,
    verbose=0
)

next_predicted_price = float(
    scaler.inverse_transform(
        next_prediction_scaled
    )[0, 0]
)

last_closing_price = float(
    data["Close"].iloc[-1]
)

last_date = data["Date"].iloc[-1].strftime(
    "%Y-%m-%d"
)

predicted_change = (
    (next_predicted_price - last_closing_price)
    / last_closing_price
) * 100

# 11. Save predictions into CSV
results = pd.DataFrame({
    "Date": test_dates["Date"],
    "Actual": actual_prices,
    "Predicted": predicted_prices,
    "Baseline": baseline_prices,
    "Absolute_Error": np.abs(
        actual_prices - predicted_prices
    )
})

results.to_csv(
    "data/processed/predictions.csv",
    index=False
)

# 12. Save evaluation metrics
metrics = {
    "ticker": "AAPL",
    "company": "Apple Inc.",
    "total_records": int(len(data)),
    "testing_records": int(len(X_test)),
    "lookback": int(lookback),
    "mae": float(mae),
    "rmse": float(rmse),
    "mape": float(mape),
    "r2": float(r2),
    "baseline_mae": float(baseline_mae),
    "baseline_rmse": float(baseline_rmse),
    "baseline_mape": float(baseline_mape),
    "last_date": last_date,
    "last_closing_price": last_closing_price,
    "next_predicted_price": next_predicted_price,
    "predicted_change": float(predicted_change)
}

with open(
    "data/processed/metrics.json",
    "w"
) as file:
    json.dump(metrics, file, indent=4)

# 13. Actual vs predicted price graph
plt.figure(figsize=(12, 6))

plt.plot(
    results["Date"],
    results["Actual"],
    label="Actual Price",
    color="#2563eb",
    linewidth=2
)

plt.plot(
    results["Date"],
    results["Predicted"],
    label="LSTM Predicted Price",
    color="#ef4444",
    linewidth=2,
    linestyle="--"
)

plt.title("Apple Stock: Actual vs Predicted Prices")
plt.xlabel("Date")
plt.ylabel("Closing Price (USD)")
plt.legend()
plt.grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "static/images/actual_vs_predicted.png",
    dpi=200
)

plt.close()

# 14. Historical stock price graph
plt.figure(figsize=(12, 6))

plt.plot(
    data["Date"],
    data["Close"],
    color="#2563eb",
    linewidth=1.5
)

plt.title("Apple Historical Stock Prices")
plt.xlabel("Date")
plt.ylabel("Closing Price (USD)")
plt.grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "static/images/historical_prices.png",
    dpi=200
)

plt.close()

# 15. Prediction error graph
plt.figure(figsize=(12, 5))

plt.plot(
    results["Date"],
    results["Absolute_Error"],
    color="#f59e0b",
    linewidth=1.5
)

plt.title("LSTM Stock Price Prediction Error")
plt.xlabel("Date")
plt.ylabel("Absolute Error (USD)")
plt.grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "static/images/prediction_error.png",
    dpi=200
)

plt.close()

# 16. Baseline comparison graph
plt.figure(figsize=(8, 5))

x = np.arange(2)
width = 0.35

plt.bar(
    x - width / 2,
    [mae, rmse],
    width,
    label="LSTM Model",
    color="#2563eb"
)

plt.bar(
    x + width / 2,
    [baseline_mae, baseline_rmse],
    width,
    label="Baseline Model",
    color="#94a3b8"
)

plt.xticks(x, ["MAE", "RMSE"])
plt.ylabel("Error (USD)")
plt.title("LSTM vs Baseline Model")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    "static/images/model_comparison.png",
    dpi=200
)

plt.close()

# 17. Display final evaluation results
print("\n====================================")
print("LSTM MODEL EVALUATION COMPLETED!")
print("====================================")

print("\nLSTM MODEL PERFORMANCE")
print(f"MAE:  ${mae:.4f}")
print(f"RMSE: ${rmse:.4f}")
print(f"MAPE: {mape:.4f}%")
print(f"R2 Score: {r2:.4f}")

print("\nBASELINE MODEL PERFORMANCE")
print(f"MAE:  ${baseline_mae:.4f}")
print(f"RMSE: ${baseline_rmse:.4f}")
print(f"MAPE: {baseline_mape:.4f}%")

print("\nNEXT TRADING DAY FORECAST")
print("Stock: Apple (AAPL)")
print(f"Last available date: {last_date}")
print(f"Last closing price: ${last_closing_price:.2f}")
print(f"Predicted price: ${next_predicted_price:.2f}")
print(f"Predicted change: {predicted_change:+.2f}%")

print("\nAll predictions saved successfully!")
print("Evaluation metrics saved successfully!")
print("All graphs generated successfully!")

print("\nModel evaluation completed!")
print("Ready for Flask web application!")
