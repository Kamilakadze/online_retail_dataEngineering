import pandas as pd


INPUT_PATH = "/opt/airflow/data/bronze/online_retail/online_retail_II.xlsx"
OUTPUT_PATH = "/opt/airflow/data/silver/online_retail/online_retail_cleaned.csv"

def transform_to_silver():
    print("Reading Bronze data...")

    df = pd.read_excel(INPUT_PATH)

    print(f"Initial rows: {len(df)}")

    # Rename columns
    df = df.rename(
        columns={
            "Customer ID": "CustomerID",
        }
    )

    # Remove exact duplicates
    df = df.drop_duplicates()

    print(f"After removing duplicates: {len(df)}")

    # Fill missing descriptions
    df["Description"] = df["Description"].fillna("Unknown")

    # Convert CustomerID to nullable integer
    df["CustomerID"] = df["CustomerID"].astype("Int64")

    # Remove invalid prices
    df = df[df["Price"] > 0]

    # Identify transaction type
    df["TransactionType"] = "SALE"

    df.loc[df["Quantity"] < 0, "TransactionType"] = "RETURN"

    # Identify cancelled invoices
    cancelled = df["Invoice"].astype(str).str.startswith("C")

    df.loc[cancelled, "TransactionType"] = "CANCELLED"

    # Calculate total amount
    df["TotalAmount"] = df["Quantity"] * df["Price"]

    # Save Silver data
    df.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print(f"Silver rows: {len(df)}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    transform_to_silver()