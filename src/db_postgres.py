import getpass
import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg
import psycopg
import pandas as pd

load_dotenv("pg.env")

with psycopg.connect() as con:
    print("PostgreSQL connected successfully!")

# 1. Extract: Read Parquet
orders = pd.read_parquet("data/orders_clean.parquet")

# 2. Connect using PGHOST, PGPORT, PGUSER, PGDATABASE, and PGPASSWORD
with psycopg.connect() as con:

    # 3. Create production table
    con.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            order_date DATE NOT NULL,
            city TEXT NOT NULL,
            product_id TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            unit_price NUMERIC(10, 2) NOT NULL
        )
    """)

    # 4. Create staging table
    con.execute("""
        CREATE TEMP TABLE staging (LIKE orders)
    """)

    # 5. Bulk load into staging
    with con.cursor().copy("COPY staging FROM STDIN") as copy:
        for row in orders.itertuples(index=False, name=None):
            copy.write_row(row)

    # 6. Upsert into production
    result = con.execute("""
        INSERT INTO orders
        SELECT * FROM staging
        ON CONFLICT (order_id) DO UPDATE SET
            quantity = EXCLUDED.quantity,
            unit_price = EXCLUDED.unit_price
    """)

    print("Rows upserted:", result.rowcount)

    # 7. Calculate revenue by city
    for city, revenue in con.execute("""
        SELECT city, SUM(quantity * unit_price)
        FROM orders
        GROUP BY city
        ORDER BY 2 DESC
    """):
        print(f"{city:8} {revenue:>12,.2f}")