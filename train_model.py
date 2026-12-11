
import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import tensorflow as tf

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from tensorflow.keras.optimizers import Adam

# 1. Set random seed for reproducibility
tf.keras.utils.set_random_seed(42)

# 2. Load preprocessed training data
print("Loading preprocessed data...")

X_train = np.load("data/processed/X_train.npy")
y_train = np.load("data/processed/y_train.npy")

print("X_train shape:", X_train.shape)
print("y_train shape:", y_train.shape)

# 3. Create chronological validation split
split = int(len(X_train) * 0.9)

X_fit = X_train[:split]
y_fit = y_train[:split]

X_val = X_train[split:]
y_val = y_train[split:]

print("Model training sequences:", len(X_fit))
print("Validation sequences:", len(X_val))

# 4. Create the LSTM model
print("\nBuilding LSTM model...")

model = Sequential([
    Input(shape=(X_train.shape[1], 1)),

    LSTM(
        units=50,
        return_sequences=True
    ),

    Dropout(0.2),

    LSTM(
        units=50,
        return_sequences=False
    ),

    Dropout(0.2),

    Dense(units=25, activation="relu"),

    Dense(units=1)
])

# 5. Compile the model
model.compile(
    optimizer=Adam(learning_rate=0.001),
    loss="mean_squared_error",
    metrics=["mae"]
)

# 6. Display model architecture
model.summary()

# 7. Create required folders
os.makedirs("models", exist_ok=True)
os.makedirs("static/images", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# 8. Stop training if validation loss stops improving
early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

# 9. Save the best performing model
checkpoint = ModelCheckpoint(
    filepath="models/lstm_model.keras",
    monitor="val_loss",
    save_best_only=True,
    verbose=1
)

# 10. Train the model
print("\nStarting LSTM model training...")

history = model.fit(
    X_fit,
    y_fit,
    validation_data=(X_val, y_val),
    epochs=30,
    batch_size=32,
    shuffle=False,
    callbacks=[early_stopping, checkpoint],
    verbose=1
)

# 11. Save the trained model
model.save("models/lstm_model.keras")

# 12. Save training history
history_df = pd.DataFrame(history.history)

history_df.to_csv(
    "data/processed/training_history.csv",
    index=False
)

# 13. Create training and validation loss graph
plt.figure(figsize=(10, 5))

plt.plot(
    history.history["loss"],
    label="Training Loss"
)

plt.plot(
    history.history["val_loss"],
    label="Validation Loss"
)

plt.title("LSTM Model Training and Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Mean Squared Error")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "static/images/training_loss.png",
    dpi=200
)

plt.close()

# 14. Display completion message
print("\n====================================")
print("LSTM MODEL TRAINING COMPLETED!")
print("====================================")

print("Epochs completed:", len(history.history["loss"]))

print(
    "Best validation loss:",
    min(history.history["val_loss"])
)

print("\nModel saved: models/lstm_model.keras")

print(
    "Training history saved:",
    "data/processed/training_history.csv"
)

print(
    "Loss graph saved:",
    "static/images/training_loss.png"
)

print("\nModel is ready for testing and prediction!")
