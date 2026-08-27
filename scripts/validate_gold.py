import pandas as pd


GOLD_PATH = "/opt/airflow/data/gold/online_retail"


fact = pd.read_csv(f"{GOLD_PATH}/fact_sales/fact_sales.csv")

customers = pd.read_csv(
    f"{GOLD_PATH}/dim_customer/dim_customer.csv"
)

products = pd.read_csv(
    f"{GOLD_PATH}/dim_product/dim_product.csv"
)

dates = pd.read_csv(
    f"{GOLD_PATH}/dim_date/dim_date.csv"
)

locations = pd.read_csv(
    f"{GOLD_PATH}/dim_location/dim_location.csv"
)


print("=== GOLD TABLES ===")
print(f"fact_sales:    {len(fact)}")
print(f"dim_customer:  {len(customers)}")
print(f"dim_product:   {len(products)}")
print(f"dim_date:      {len(dates)}")
print(f"dim_location:  {len(locations)}")


print("\n=== FACT DUPLICATES ===")
print(
    "Duplicate sale_key:",
    fact["sale_key"].duplicated().sum()
)


print("\n=== CUSTOMER FOREIGN KEY ===")

valid_customer_keys = set(customers["customer_key"])

invalid_customers = (
    ~fact["customer_key"].isin(valid_customer_keys)
    & (fact["customer_key"] != 0)
).sum()

print("Invalid customer keys:", invalid_customers)


print("\n=== PRODUCT FOREIGN KEY ===")

valid_product_keys = set(products["product_key"])

invalid_products = (
    ~fact["product_key"].isin(valid_product_keys)
).sum()

print("Invalid product keys:", invalid_products)


print("\n=== DATE FOREIGN KEY ===")

valid_date_keys = set(dates["date_key"])

invalid_dates = (
    ~fact["date_key"].isin(valid_date_keys)
).sum()

print("Invalid date keys:", invalid_dates)


print("\n=== LOCATION FOREIGN KEY ===")

valid_location_keys = set(locations["location_key"])

invalid_locations = (
    ~fact["location_key"].isin(valid_location_keys)
).sum()

print("Invalid location keys:", invalid_locations)


print("\n=== NULL VALUES IN FACT ===")

print(fact.isnull().sum())


print("\n=== TRANSACTION TYPES ===")

print(
    fact["transaction_type"].value_counts()
)


print("\n=== TOTAL SALES ===")

print(
    f"Total amount: {fact['total_amount'].sum():,.2f}"
)