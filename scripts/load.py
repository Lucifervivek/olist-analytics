from pathlib import Path
import pandas as pd
from db import engine

# parents first: the fact tables point to the dimension tables
TABLES = ["dim_date", "dim_customers", "dim_products", "dim_sellers",
          "dim_geolocation", "fact_order_delivery", "fact_orders"]
TEXT = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str, "zip_prefix": str}

with engine.begin() as conn:   # all or nothing
    conn.exec_driver_sql(Path("sql_queries/00_schema.sql").read_text())
    for table in TABLES:
        df = pd.read_csv(f"data/clean/{table}.csv", dtype=TEXT)
        df.to_sql(table, conn, if_exists="append", index=False,
                  chunksize=5000, method="multi")
        print(f"loaded {table:22} {len(df):>8} rows")
