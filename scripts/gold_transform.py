import os

import pandas as pd


INPUT_PATH = "/opt/airflow/data/silver/online_retail/online_retail_cleaned.csv"
GOLD_PATH = "/opt/airflow/data/gold/online_retail"


def create_gold():
    print("Reading Silver data...")

    df = pd.read_csv(
        INPUT_PATH,
        parse_dates=["InvoiceDate"],
    )

    print(f"Silver rows: {len(df)}")

    os.makedirs(f"{GOLD_PATH}/fact_sales", exist_ok=True)
    os.makedirs(f"{GOLD_PATH}/dim_customer", exist_ok=True)
    os.makedirs(f"{GOLD_PATH}/dim_product", exist_ok=True)
    os.makedirs(f"{GOLD_PATH}/dim_date", exist_ok=True)
    os.makedirs(f"{GOLD_PATH}/dim_location", exist_ok=True)

    # =========================================================
    # 1. DIM CUSTOMER
    # =========================================================

    customers = (
        df[["CustomerID"]]
        .dropna()
        .drop_duplicates()
        .sort_values("CustomerID")
        .reset_index(drop=True)
    )

    customers["CustomerID"] = customers["CustomerID"].astype("int64")

    # Reserve key 0 for unknown / missing customer
    unknown_customer = pd.DataFrame(
        {
            "customer_key": [0],
            "CustomerID": [pd.NA],
        }
    )

    customers.insert(
        0,
        "customer_key",
        range(1, len(customers) + 1),
    )

    customers = pd.concat(
        [unknown_customer, customers],
        ignore_index=True,
    )

    customers.to_csv(
        f"{GOLD_PATH}/dim_customer/dim_customer.csv",
        index=False,
    )

    print(f"dim_customer: {len(customers)} rows")

    # =========================================================
    # 2. DIM PRODUCT
    # =========================================================

    products = (
        df[["StockCode", "Description"]]
        .drop_duplicates(subset=["StockCode"])
        .sort_values("StockCode")
        .reset_index(drop=True)
    )

    products.insert(
        0,
        "product_key",
        range(1, len(products) + 1),
    )

    products.to_csv(
        f"{GOLD_PATH}/dim_product/dim_product.csv",
        index=False,
    )

    print(f"dim_product: {len(products)} rows")

    # =========================================================
    # 3. DIM DATE
    # =========================================================

    dates = (
        df[["InvoiceDate"]]
        .assign(date=df["InvoiceDate"].dt.date)
        [["date"]]
        .drop_duplicates()
        .sort_values("date")
        .reset_index(drop=True)
    )

    dates["date_key"] = (
        pd.to_datetime(dates["date"])
        .dt.strftime("%Y%m%d")
        .astype(int)
    )

    dates["year"] = pd.to_datetime(dates["date"]).dt.year
    dates["quarter"] = pd.to_datetime(dates["date"]).dt.quarter
    dates["month"] = pd.to_datetime(dates["date"]).dt.month
    dates["month_name"] = pd.to_datetime(dates["date"]).dt.month_name()
    dates["day"] = pd.to_datetime(dates["date"]).dt.day
    dates["day_of_week"] = pd.to_datetime(dates["date"]).dt.day_name()

    dates = dates[
        [
            "date_key",
            "date",
            "year",
            "quarter",
            "month",
            "month_name",
            "day",
            "day_of_week",
        ]
    ]

    dates.to_csv(
        f"{GOLD_PATH}/dim_date/dim_date.csv",
        index=False,
    )

    print(f"dim_date: {len(dates)} rows")

    # =========================================================
    # 4. DIM LOCATION
    # =========================================================

    locations = (
        df[["Country"]]
        .drop_duplicates()
        .sort_values("Country")
        .reset_index(drop=True)
    )

    locations.insert(
        0,
        "location_key",
        range(1, len(locations) + 1),
    )

    locations.to_csv(
        f"{GOLD_PATH}/dim_location/dim_location.csv",
        index=False,
    )

    print(f"dim_location: {len(locations)} rows")

    # =========================================================
    # 5. PREPARE FACT TABLE
    # =========================================================

    fact = df.copy()

    # Customer key
    fact = fact.merge(
        customers,
        on="CustomerID",
        how="left",
    )

    # Product key
    fact = fact.merge(
        products[["StockCode", "product_key"]],
        on="StockCode",
        how="left",
    )

    # Date key
    fact["date_key"] = fact["InvoiceDate"].dt.strftime("%Y%m%d").astype(int)

    # Location key
    fact = fact.merge(
        locations,
        on="Country",
        how="left",
    )

    # Unknown customer key = 0
    fact["customer_key"] = (
        fact["customer_key"]
        .fillna(0)
        .astype(int)
    )

    fact["product_key"] = fact["product_key"].astype(int)
    fact["location_key"] = fact["location_key"].astype(int)

    # Create row-level surrogate key
    fact.insert(
        0,
        "sale_key",
        range(1, len(fact) + 1),
    )

    fact = fact[
        [
            "sale_key",
            "Invoice",
            "customer_key",
            "product_key",
            "date_key",
            "location_key",
            "Quantity",
            "Price",
            "TotalAmount",
            "TransactionType",
        ]
    ]

    fact = fact.rename(
        columns={
            "Invoice": "invoice",
            "Quantity": "quantity",
            "Price": "unit_price",
            "TotalAmount": "total_amount",
            "TransactionType": "transaction_type",
        }
    )

    fact.to_csv(
        f"{GOLD_PATH}/fact_sales/fact_sales.csv",
        index=False,
    )

    print(f"fact_sales: {len(fact)} rows")

    print("\nGold layer successfully created!")


if __name__ == "__main__":
    create_gold()