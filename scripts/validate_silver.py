import pandas as pd


INPUT_PATH = "/opt/airflow/data/silver/online_retail/online_retail_cleaned.csv"


df = pd.read_csv(INPUT_PATH)

print("=== SILVER DATASET ===")
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")

print("\n=== COLUMNS ===")
print(df.columns.tolist())

print("\n=== MISSING VALUES ===")
print(df.isnull().sum())

print("\n=== DUPLICATES ===")
print(f"Duplicate rows: {df.duplicated().sum()}")

print("\n=== PRICE ===")
print(f"Price <= 0: {(df['Price'] <= 0).sum()}")

print("\n=== TRANSACTION TYPES ===")
print(df["TransactionType"].value_counts())

print("\n=== RETURNS ===")
print(f"Negative quantity: {(df['Quantity'] < 0).sum()}")
print(
    "Negative quantity without CANCELLED:",
    ((df["Quantity"] < 0) & (df["TransactionType"] != "CANCELLED")).sum()
)

print("\n=== TOTAL AMOUNT ===")
print(f"Total amount: {df['TotalAmount'].sum():,.2f}")

print("\n=== SAMPLE ===")
print(df.head())