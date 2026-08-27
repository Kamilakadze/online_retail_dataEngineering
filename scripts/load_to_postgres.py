import pandas as pd
from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://"
    "data_engineer:data_engineer_password"
    "@online-retail-postgres:5432/online_retail",
)

engine = create_engine(DATABASE_URL)

GOLD_PATH = "/opt/airflow/data/gold/online_retail"


TABLES = {
    "dim_customer": f"{GOLD_PATH}/dim_customer/dim_customer.csv",
    "dim_product": f"{GOLD_PATH}/dim_product/dim_product.csv",
    "dim_date": f"{GOLD_PATH}/dim_date/dim_date.csv",
    "dim_location": f"{GOLD_PATH}/dim_location/dim_location.csv",
    "fact_sales": f"{GOLD_PATH}/fact_sales/fact_sales.csv",
}


def create_tables(connection):
    print("Creating database tables...")

    connection.execute(text("""
        DROP TABLE IF EXISTS fact_sales CASCADE;
        DROP TABLE IF EXISTS dim_customer CASCADE;
        DROP TABLE IF EXISTS dim_product CASCADE;
        DROP TABLE IF EXISTS dim_date CASCADE;
        DROP TABLE IF EXISTS dim_location CASCADE;
    """))

    connection.execute(text("""
        CREATE TABLE dim_customer (
            customer_key BIGINT PRIMARY KEY,
            "CustomerID" BIGINT
        );

        CREATE TABLE dim_product (
            product_key BIGINT PRIMARY KEY,
            "StockCode" TEXT NOT NULL,
            "Description" TEXT
        );

        CREATE TABLE dim_date (
            date_key BIGINT PRIMARY KEY,
            date DATE NOT NULL,
            year INTEGER,
            quarter INTEGER,
            month INTEGER,
            month_name TEXT,
            day INTEGER,
            day_of_week TEXT
        );

        CREATE TABLE dim_location (
            location_key BIGINT PRIMARY KEY,
            "Country" TEXT NOT NULL
        );

        CREATE TABLE fact_sales (
            sale_key BIGINT PRIMARY KEY,
            invoice TEXT,
            customer_key BIGINT NOT NULL,
            product_key BIGINT NOT NULL,
            date_key BIGINT NOT NULL,
            location_key BIGINT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price NUMERIC(12, 2) NOT NULL,
            total_amount NUMERIC(14, 2) NOT NULL,
            transaction_type TEXT NOT NULL,

            CONSTRAINT fk_fact_customer
                FOREIGN KEY (customer_key)
                REFERENCES dim_customer(customer_key),

            CONSTRAINT fk_fact_product
                FOREIGN KEY (product_key)
                REFERENCES dim_product(product_key),

            CONSTRAINT fk_fact_date
                FOREIGN KEY (date_key)
                REFERENCES dim_date(date_key),

            CONSTRAINT fk_fact_location
                FOREIGN KEY (location_key)
                REFERENCES dim_location(location_key)
        );
    """))

    print("Tables created successfully.\n")


def load_table(connection, table_name, file_path):
    print(f"Loading {table_name}...")

    df = pd.read_csv(file_path)

    print(f"Rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")

    df.to_sql(
        table_name,
        connection,
        if_exists="append",
        index=False,
    )

    print(f"{table_name} loaded successfully.\n")


def main():
    print("Connecting to PostgreSQL...")

    with engine.begin() as connection:

        result = connection.execute(text("SELECT version();"))
        print(result.fetchone()[0])
        print()

        create_tables(connection)

        # =====================================================
        # LOAD DIMENSIONS FIRST
        # =====================================================

        load_table(
            connection,
            "dim_customer",
            TABLES["dim_customer"],
        )

        load_table(
            connection,
            "dim_product",
            TABLES["dim_product"],
        )

        load_table(
            connection,
            "dim_date",
            TABLES["dim_date"],
        )

        load_table(
            connection,
            "dim_location",
            TABLES["dim_location"],
        )

        # =====================================================
        # LOAD FACT TABLE LAST
        # =====================================================

        load_table(
            connection,
            "fact_sales",
            TABLES["fact_sales"],
        )

    print("All Gold tables loaded successfully!")
    print("Star Schema created successfully!")


if __name__ == "__main__":
    main()