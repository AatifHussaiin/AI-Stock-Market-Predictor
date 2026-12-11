
# ==========================================
# STOCKVISION AI - ADVANCED LSTM TRAINING
# ==========================================

import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
import argparse
import numpy as np
import pandas as pd
import joblib
import tensorflow as tf

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    mean_absolute_percentage_error,
    r2_score
)

from tensorflow.keras.models import Sequential

from tensorflow.keras.layers import (
    Input,
    LSTM,
    Dense,
    Dropout
)

from tensorflow.keras.callbacks import (
    EarlyStopping,
    ReduceLROnPlateau
)

from tensorflow.keras.optimizers import Adam

from stock_config import (
    STOCKS,
    DATA_DIR,
    ADVANCED_DATA_DIR,
    ADVANCED_MODEL_DIR,
    FEATURE_COLUMNS,
    LOOKBACK,
    TRAIN_RATIO,
    VALIDATION_RATIO,
    EPOCHS,
    BATCH_SIZE,
    RANDOM_SEED
)


# ==========================================
# 1. RANDOM SEED
# ==========================================

tf.keras.utils.set_random_seed(RANDOM_SEED)


# ==========================================
# 2. CREATE LSTM MODEL
# ==========================================

def build_model():

    model = Sequential([

        Input(
            shape=(
                LOOKBACK,
                len(FEATURE_COLUMNS)
            )
        ),

        LSTM(
            64,
            return_sequences=True
        ),

        Dropout(0.20),

        LSTM(32),

        Dropout(0.20),

        Dense(
            16,
            activation="relu"
        ),

        Dense(
            1,
            activation="linear"
        )

    ])

    model.compile(

        optimizer=Adam(
            learning_rate=0.001
        ),

        loss=tf.keras.losses.Huber(),

        metrics=["mae"]

    )

    return model


# ==========================================
# 3. CREATE INPUT SEQUENCES
# ==========================================

def create_sequences(
    features,
    targets,
    lookback
):

    X = []

    y = []

    indices = []

    for i in range(
        lookback - 1,
        len(features)
    ):

        X.append(

            features[
                i - lookback + 1:i + 1
            ]

        )

        y.append(targets[i])

        indices.append(i)

    return (

        np.asarray(X, dtype=np.float32),

        np.asarray(y, dtype=np.float32),

        np.asarray(indices)

    )


# ==========================================
# 4. CALCULATE EVALUATION METRICS
# ==========================================

def calculate_metrics(actual, predicted):

    return {

        "mae": float(
            mean_absolute_error(
                actual,
                predicted
            )
        ),

        "rmse": float(
            np.sqrt(
                mean_squared_error(
                    actual,
                    predicted
                )
            )
        ),

        "mape": float(
            mean_absolute_percentage_error(
                actual,
                predicted
            ) * 100
        ),

        "r2": float(
            r2_score(
                actual,
                predicted
            )
        )

    }


# ==========================================
# 5. GENERATE EVALUATION CHARTS
# ==========================================

def generate_charts(
    history,
    results,
    metrics,
    output_dir,
    ticker
):

    plt.style.use("dark_background")


    # Training and validation loss

    plt.figure(figsize=(10, 5))

    plt.plot(

        history.history["loss"],

        label="Training Loss",

        color="#38bdf8"

    )

    plt.plot(

        history.history["val_loss"],

        label="Validation Loss",

        color="#f59e0b"

    )

    plt.title(
        f"{ticker} - Advanced LSTM Training"
    )

    plt.xlabel("Epoch")

    plt.ylabel("Huber Loss")

    plt.legend()

    plt.grid(alpha=0.2)

    plt.tight_layout()

    plt.savefig(

        output_dir / "training_loss.png",

        dpi=150

    )

    plt.close()


    # Actual vs predicted prices

    dates = pd.to_datetime(
        results["Date"]
    )

    plt.figure(figsize=(12, 6))

    plt.plot(

        dates,

        results["Actual"],

        label="Actual Price",

        color="#38bdf8"

    )

    plt.plot(

        dates,

        results["Predicted"],

        label="Advanced LSTM",

        color="#fb7185",

        linestyle="--"

    )

    plt.plot(

        dates,

        results["Baseline"],

        label="Persistence Baseline",

        color="#94a3b8",

        alpha=0.6

    )

    plt.title(
        f"{ticker} - Actual vs Predicted Prices"
    )

    plt.xlabel("Date")

    plt.ylabel(
        f"Price ({STOCKS[ticker]['currency']})"
    )

    plt.legend()

    plt.grid(alpha=0.2)

    plt.xticks(rotation=30)

    plt.tight_layout()

    plt.savefig(

        output_dir / "actual_vs_predicted.png",

        dpi=150

    )

    plt.close()


    # Prediction errors

    plt.figure(figsize=(12, 5))

    plt.plot(

        dates,

        results["Absolute_Error"],

        color="#f59e0b",

        label="Absolute Error"

    )

    plt.title(
        f"{ticker} - Prediction Error Analysis"
    )

    plt.xlabel("Date")

    plt.ylabel("Absolute Price Error")

    plt.grid(alpha=0.2)

    plt.legend()

    plt.xticks(rotation=30)

    plt.tight_layout()

    plt.savefig(

        output_dir / "prediction_error.png",

        dpi=150

    )

    plt.close()


    # Model comparison

    labels = ["MAE", "RMSE", "MAPE"]

    advanced_values = [

        metrics["mae"],

        metrics["rmse"],

        metrics["mape"]

    ]

    baseline_values = [

        metrics["baseline_mae"],

        metrics["baseline_rmse"],

        metrics["baseline_mape"]

    ]

    fig, axes = plt.subplots(

        1, 3,

        figsize=(12, 4)

    )

    for i, ax in enumerate(axes):

        bars = ax.bar(

            ["LSTM", "Baseline"],

            [
                advanced_values[i],
                baseline_values[i]
            ],

            color=[
                "#38bdf8",
                "#34d399"
            ]

        )

        ax.set_title(labels[i])

        ax.set_ylabel(

            "%" if i == 2
            else STOCKS[ticker]["currency"]

        )

        ax.bar_label(

            bars,

            fmt="%.2f",

            padding=3

        )

        ax.set_ylim(

            0,

            max(
                advanced_values[i],
                baseline_values[i],
                0.01
            ) * 1.25

        )

        ax.grid(
            axis="y",
            alpha=0.2
        )

    fig.suptitle(
        f"{ticker} - Model Comparison"
    )

    plt.tight_layout()

    plt.savefig(

        output_dir / "model_comparison.png",

        dpi=150

    )

    plt.close()


# ==========================================
# 6. TRAIN ADVANCED MODEL
# ==========================================

def train_advanced_model(ticker="AAPL"):

    if ticker not in STOCKS:

        raise ValueError(
            f"Unsupported stock: {ticker}"
        )

    tf.keras.backend.clear_session()

    tf.keras.utils.set_random_seed(
        RANDOM_SEED
    )

    print("\n====================================")

    print("ADVANCED LSTM MODEL TRAINING")

    print("====================================")

    print("Stock:", ticker)

    print("Company:", STOCKS[ticker]["name"])


    # Load feature dataset

    feature_file = (

        ADVANCED_DATA_DIR /

        f"{ticker}_features.csv"

    )

    if not feature_file.exists():

        raise FileNotFoundError(

            f"Feature dataset not found: "
            f"{feature_file}"

        )

    df = pd.read_csv(feature_file)

    df["Date"] = pd.to_datetime(
        df["Date"]
    )

    df["Target_Date"] = pd.to_datetime(
        df["Target_Date"]
    )

    df = df.sort_values(

        "Target_Date"

    ).reset_index(drop=True)

    print("\nFeature records:", len(df))

    print("Input features:", len(FEATURE_COLUMNS))


    # Create separate output directories

    model_dir = (

        ADVANCED_MODEL_DIR / ticker

    )

    output_dir = (

        ADVANCED_DATA_DIR / ticker

    )

    model_dir.mkdir(

        parents=True,

        exist_ok=True

    )

    output_dir.mkdir(

        parents=True,

        exist_ok=True

    )


    # ======================================
    # CHRONOLOGICAL DATA SPLITTING
    # ======================================

    total = len(df)

    train_end = int(

        total * TRAIN_RATIO

    )

    val_end = int(

        total * (
            TRAIN_RATIO +
            VALIDATION_RATIO
        )

    )


    # For Apple, retain the original model's
    # exact test dates for a fair comparison.

    original_predictions_file = (

        DATA_DIR /

        "processed" /

        "predictions.csv"

    )

    if (
        ticker == "AAPL"
        and original_predictions_file.exists()
    ):

        original = pd.read_csv(
            original_predictions_file
        )

        first_test_date = pd.to_datetime(

            original["Date"]

        ).min()

        val_end = int(

            (
                df["Target_Date"]
                < first_test_date
            ).sum()

        )

        train_end = int(

            val_end * 0.875

        )

        print(

            "\nUsing original AAPL test dates "
            "for fair model comparison."

        )

    if not (
        LOOKBACK <= train_end
        < val_end
        < total
    ):

        raise ValueError(
            "Insufficient data for training split."
        )


    # Extract feature and target values

    raw_features = df[
        FEATURE_COLUMNS
    ].to_numpy(dtype=np.float64)

    raw_targets = df[
        ["Target_Return"]
    ].to_numpy(dtype=np.float64)

    if not np.isfinite(raw_features).all():

        raise ValueError(
            "Invalid input feature values."
        )

    if not np.isfinite(raw_targets).all():

        raise ValueError(
            "Invalid target return values."
        )


    # ======================================
    # NORMALIZATION
    # ======================================

    feature_scaler = StandardScaler()

    target_scaler = StandardScaler()


    # Fit scalers only on training data

    feature_scaler.fit(

        raw_features[:train_end]

    )

    target_scaler.fit(

        raw_targets[:train_end]

    )


    # Transform complete dataset

    scaled_features = feature_scaler.transform(

        raw_features

    )

    scaled_targets = target_scaler.transform(

        raw_targets

    )


    # ======================================
    # GENERATE SEQUENCES
    # ======================================

    X, y, indices = create_sequences(

        scaled_features,

        scaled_targets,

        LOOKBACK

    )

    train_mask = indices < train_end

    val_mask = (

        (indices >= train_end) &

        (indices < val_end)

    )

    test_mask = indices >= val_end

    X_train = X[train_mask]

    y_train = y[train_mask]

    X_val = X[val_mask]

    y_val = y[val_mask]

    X_test = X[test_mask]

    y_test = y[test_mask]

    test_indices = indices[test_mask]


    print("\nDATASET SPLIT")

    print("-" * 40)

    print("Training sequences:", len(X_train))

    print("Validation sequences:", len(X_val))

    print("Testing sequences:", len(X_test))

    print("Training shape:", X_train.shape)

    print("Validation shape:", X_val.shape)

    print("Testing shape:", X_test.shape)


    # ======================================
    # BUILD MODEL
    # ======================================

    model = build_model()

    print("\nMODEL ARCHITECTURE")

    model.summary()


    # ======================================
    # TRAINING CALLBACKS
    # ======================================

    early_stopping = EarlyStopping(

        monitor="val_loss",

        patience=7,

        restore_best_weights=True,

        verbose=1

    )

    reduce_lr = ReduceLROnPlateau(

        monitor="val_loss",

        factor=0.5,

        patience=3,

        min_lr=0.00001,

        verbose=1

    )


    # ======================================
    # MODEL TRAINING
    # ======================================

    print("\nStarting advanced model training...")

    history = model.fit(

        X_train,

        y_train,

        validation_data=(

            X_val,

            y_val

        ),

        epochs=EPOCHS,

        batch_size=BATCH_SIZE,

        callbacks=[

            early_stopping,

            reduce_lr

        ],

        shuffle=False,

        verbose=1

    )


    # ======================================
    # MODEL EVALUATION
    # ======================================

    print("\nEvaluating advanced LSTM model...")

    scaled_predictions = model.predict(

        X_test,

        verbose=0

    )

    predicted_returns = (

        target_scaler.inverse_transform(

            scaled_predictions

        ).flatten()

    )

    test_rows = df.iloc[

        test_indices

    ].reset_index(drop=True)

    previous_prices = test_rows[
        "Close"
    ].to_numpy()

    actual_prices = test_rows[
        "Target_Close"
    ].to_numpy()


    # Convert returns into closing prices

    predicted_prices = previous_prices * (

        1 + predicted_returns

    )

    if (

        not np.isfinite(predicted_prices).all()

        or

        np.any(predicted_prices <= 0)

    ):

        raise ValueError(
            "Model generated invalid price predictions."
        )


    # Persistence baseline

    baseline_prices = previous_prices.copy()


    # Calculate performance metrics

    advanced_metrics = calculate_metrics(

        actual_prices,

        predicted_prices

    )

    baseline_metrics = calculate_metrics(

        actual_prices,

        baseline_prices

    )


    # Directional accuracy

    actual_direction = np.sign(

        actual_prices - previous_prices

    )

    predicted_direction = np.sign(

        predicted_returns

    )

    directional_accuracy = float(

        np.mean(

            actual_direction ==

            predicted_direction

        ) * 100

    )


    # ======================================
    # SAVE PREDICTION RESULTS
    # ======================================

    results = pd.DataFrame({

        "Date": test_rows[
            "Target_Date"
        ].dt.strftime("%Y-%m-%d"),

        "Previous_Close": previous_prices,

        "Actual": actual_prices,

        "Predicted": predicted_prices,

        "Baseline": baseline_prices,

        "Predicted_Return": predicted_returns,

        "Actual_Return": test_rows[
            "Target_Return"
        ].to_numpy(),

        "Absolute_Error": np.abs(

            actual_prices - predicted_prices

        )

    })

    results.to_csv(

        output_dir / "predictions.csv",

        index=False

    )


    # ======================================
    # SAVE EVALUATION METRICS
    # ======================================

    metrics = {

        "ticker": ticker,

        "company": STOCKS[ticker]["name"],

        "currency": STOCKS[ticker]["currency"],

        "model_type": "Multivariate Return-Based LSTM",

        "total_records": int(total),

        "training_records": int(len(X_train)),

        "validation_records": int(len(X_val)),

        "testing_records": int(len(X_test)),

        "lookback": LOOKBACK,

        "feature_count": len(FEATURE_COLUMNS),

        "features": FEATURE_COLUMNS,

        "mae": advanced_metrics["mae"],

        "rmse": advanced_metrics["rmse"],

        "mape": advanced_metrics["mape"],

        "r2": advanced_metrics["r2"],

        "baseline_mae": baseline_metrics["mae"],

        "baseline_rmse": baseline_metrics["rmse"],

        "baseline_mape": baseline_metrics["mape"],

        "baseline_r2": baseline_metrics["r2"],

        "directional_accuracy": directional_accuracy,

        "epochs_completed": len(

            history.history["loss"]

        ),

        "best_epoch": int(

            np.argmin(

                history.history["val_loss"]

            ) + 1

        ),

        "best_validation_loss": float(

            min(history.history["val_loss"])

        ),

        "test_start_date": str(

            results["Date"].iloc[0]

        ),

        "test_end_date": str(

            results["Date"].iloc[-1]

        ),

        "beats_baseline": bool(

            advanced_metrics["mae"]

            < baseline_metrics["mae"]

        )

    }

    with open(

        output_dir / "metrics.json",

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            metrics,

            file,

            indent=4

        )


    # ======================================
    # SAVE TRAINED MODEL AND SCALERS
    # ======================================

    model.save(

        model_dir / "advanced_lstm.keras"

    )

    joblib.dump(

        feature_scaler,

        model_dir / "feature_scaler.pkl"

    )

    joblib.dump(

        target_scaler,

        model_dir / "target_scaler.pkl"

    )


    # Save training history

    pd.DataFrame(

        history.history

    ).to_csv(

        output_dir / "training_history.csv",

        index=False

    )


    # Generate charts

    generate_charts(

        history,

        results,

        metrics,

        output_dir,

        ticker

    )


    # ======================================
    # PRINT FINAL RESULTS
    # ======================================

    print("\n====================================")

    print("ADVANCED MODEL TRAINING COMPLETED")

    print("====================================")

    print("Stock:", ticker)

    print(

        "Epochs completed:",

        metrics["epochs_completed"]

    )

    print(

        "Best epoch:",

        metrics["best_epoch"]

    )

    print(

        "Test start date:",

        metrics["test_start_date"]

    )

    print(

        "Test end date:",

        metrics["test_end_date"]

    )

    print("\nADVANCED LSTM PERFORMANCE")

    print("-" * 40)

    print(f"MAE: {metrics['mae']:.4f}")

    print(f"RMSE: {metrics['rmse']:.4f}")

    print(f"MAPE: {metrics['mape']:.4f}%")

    print(f"R2 Score: {metrics['r2']:.4f}")

    print(

        f"Directional Accuracy: "

        f"{directional_accuracy:.2f}%"

    )

    print("\nPERSISTENCE BASELINE")

    print("-" * 40)

    print(

        f"MAE: "

        f"{metrics['baseline_mae']:.4f}"

    )

    print(

        f"RMSE: "

        f"{metrics['baseline_rmse']:.4f}"

    )

    print(

        f"MAPE: "

        f"{metrics['baseline_mape']:.4f}%"

    )

    print("\nMODEL COMPARISON")

    print("-" * 40)

    if metrics["beats_baseline"]:

        print(

            "Advanced LSTM achieved lower MAE "
            "than the baseline."

        )

    else:

        print(

            "Persistence baseline achieved "
            "lower or equal MAE."

        )

    print("\nModel saved:", model_dir)

    print("Evaluation saved:", output_dir)

    print("\nAdvanced training successful!")

    return metrics


# ==========================================
# 7. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(

        description="Train advanced LSTM model"

    )

    parser.add_argument(

        "--ticker",

        default="AAPL",

        choices=list(STOCKS.keys())

    )

    args = parser.parse_args()

    train_advanced_model(args.ticker)
