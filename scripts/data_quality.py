import pandas as pd

file_path = "/opt/airflow/data/bronze/online_retail/online_retail_II.xlsx"

df = pd.read_excel(file_path)

print("=== DATASET OVERVIEW ===")
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")

print("\n=== UNIQUE VALUES ===")
print(f"Unique invoices: {df['Invoice'].nunique()}")
print(f"Unique products: {df['StockCode'].nunique()}")
print(f"Unique customers: {df['Customer ID'].nunique()}")
print(f"Unique countries: {df['Country'].nunique()}")

print("\n=== QUANTITY ===")
print(f"Negative quantity: {(df['Quantity'] < 0).sum()}")
print(f"Zero quantity: {(df['Quantity'] == 0).sum()}")
print(f"Positive quantity: {(df['Quantity'] > 0).sum()}")

print("\n=== PRICE ===")
print(f"Negative price: {(df['Price'] < 0).sum()}")
print(f"Zero price: {(df['Price'] == 0).sum()}")
print(f"Positive price: {(df['Price'] > 0).sum()}")

print("\n=== CANCELLED INVOICES ===")
cancelled = df["Invoice"].astype(str).str.startswith("C")
print(f"Cancelled rows: {cancelled.sum()}")

print("\n=== DUPLICATES ===")
print(f"Duplicate rows: {df.duplicated().sum()}")

print("\n=== MISSING VALUES ===")
print(df.isnull().sum())

print("\n=== COUNTRIES ===")
print(df["Country"].value_counts().head(10))