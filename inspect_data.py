import pandas as pd

file_path = "data/raw/AAPL_historical.csv"

data = pd.read_csv(file_path)

print("Shape:")
print(data.shape)

print("\nColumns:")
print(data.columns.tolist())

print("\nFirst 5 rows:")
print(data.head())

print("\nMissing values:")
print(data.isnull().sum())

print("\nData types:")
print(data.dtypes)