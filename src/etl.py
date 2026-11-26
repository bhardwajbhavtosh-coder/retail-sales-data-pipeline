"""Clean the retail CSV with pandas and load staging and warehouse tables."""
from pathlib import Path
import os

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "orders.csv"
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/retail",
)
REQUIRED = {
    "order_id", "order_date", "customer_id", "customer_name", "region",
    "product_id", "product_name", "category", "quantity", "unit_price",
}


def clean_orders(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Input is missing required columns: {sorted(missing)}")

    for col in ["order_id", "customer_id", "customer_name", "region", "product_id", "product_name", "category"]:
        df[col] = df[col].astype("string").str.strip()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="last")
    df = df.dropna(subset=list(REQUIRED))
    df = df[(df["quantity"] > 0) & (df["unit_price"] >= 0)]
    df["quantity"] = df["quantity"].astype(int)
    df["order_date"] = df["order_date"].dt.date
    df["line_total"] = (df["quantity"] * df["unit_price"]).round(2)
    print(f"Read {before} rows; kept {len(df)} valid, unique orders; removed {before-len(df)}.")
    return df


def load_orders(df: pd.DataFrame, database_url: str = DATABASE_URL) -> None:
    engine = create_engine(database_url)
    schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    with engine.begin() as conn:
        for statement in schema.split(";"):
            if statement.strip():
                conn.execute(text(statement))
        # Full refresh keeps this starter pipeline repeatable and avoids stale rows.
        conn.execute(text("TRUNCATE fact_sales, dim_customers, stg_orders CASCADE"))

    df.to_sql("stg_orders", engine, if_exists="append", index=False, method="multi", chunksize=500)
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO dim_customers (customer_id, customer_name, region)
            SELECT DISTINCT ON (customer_id) customer_id, customer_name, region
            FROM stg_orders ORDER BY customer_id, order_date DESC
        """))
        conn.execute(text("""
            INSERT INTO fact_sales
            SELECT order_id, order_date, customer_id, product_id, product_name,
                   category, quantity, unit_price, line_total
            FROM stg_orders
        """))
    engine.dispose()
    print("Loaded staging, customer dimension, and sales fact tables.")


if __name__ == "__main__":
    load_orders(clean_orders())
