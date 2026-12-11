
import os
import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import MinMaxScaler

# 1. Load historical stock data
file_path = "data/raw/AAPL_historical.csv"
data = pd.read_csv(file_path)

print("Dataset loaded successfully!")

# 2. Clean and arrange the data
data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
data["Close"] = pd.to_numeric(data["Close"], errors="coerce")

data = data.dropna()
data = data.drop_duplicates(subset=["Date"])
data = data.sort_values("Date").reset_index(drop=True)

print("Total records after cleaning:", len(data))

# 3. Select closing stock prices
close_prices = data[["Close"]].values

# 4. Divide data into training and testing sets
train_size = int(len(close_prices) * 0.8)

train_data = close_prices[:train_size]
test_data = close_prices[train_size:]

print("Training records:", len(train_data))
print("Testing records:", len(test_data))

# 5. Normalize the data
scaler = MinMaxScaler(feature_range=(0, 1))

# Learn minimum and maximum from training data only
scaler.fit(train_data)

scaled_data = scaler.transform(close_prices)

# 6. Create LSTM sequences
lookback = 60

X_train = []
y_train = []

X_test = []
y_test = []

for i in range(lookback, len(scaled_data)):

    sequence = scaled_data[i-lookback:i, 0]
    target = scaled_data[i, 0]

    if i < train_size:
        X_train.append(sequence)
        y_train.append(target)
    else:
        X_test.append(sequence)
        y_test.append(target)

# 7. Convert lists into NumPy arrays
X_train = np.array(X_train)
y_train = np.array(y_train)

X_test = np.array(X_test)
y_test = np.array(y_test)

# 8. Reshape input for the LSTM model
X_train = X_train.reshape(
    X_train.shape[0], X_train.shape[1], 1
)

X_test = X_test.reshape(
    X_test.shape[0], X_test.shape[1], 1
)

# 9. Create required folders
os.makedirs("data/processed", exist_ok=True)
os.makedirs("models", exist_ok=True)

# 10. Save processed datasets
np.save("data/processed/X_train.npy", X_train)
np.save("data/processed/y_train.npy", y_train)

np.save("data/processed/X_test.npy", X_test)
np.save("data/processed/y_test.npy", y_test)

# Save cleaned stock data
data.to_csv(
    "data/processed/AAPL_cleaned.csv",
    index=False
)

# Save testing dates for future graphs
data.iloc[train_size:][["Date"]].to_csv(
    "data/processed/test_dates.csv",
    index=False
)

# 11. Save the scaler
joblib.dump(scaler, "models/scaler.pkl")

# 12. Display final results
print("\n----- PREPROCESSING RESULTS -----")

print("X_train shape:", X_train.shape)
print("y_train shape:", y_train.shape)

print("X_test shape:", X_test.shape)
print("y_test shape:", y_test.shape)

print("\nLookback period:", lookback, "trading days")

print("\nProcessed datasets saved successfully!")
print("Scaler saved successfully!")
print("Data preprocessing completed!")
