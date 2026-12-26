"""Load cleaned Olist CSV tables from data/processed/ into MySQL."""

import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SCHEMA_FILE = BASE_DIR / "sql" / "create_database.sql"

TABLE_LOAD_ORDER = [
    ("category_translation", None),
    ("geolocation", None),
    ("customers", None),
    ("sellers", None),
    ("products", None),
    (
        "orders",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    ),
    ("order_items", ["shipping_limit_date"]),
    ("order_payments", None),
    ("order_reviews", ["review_creation_date", "review_answer_timestamp"]),
]


def get_mysql_engine():
    """Build a SQLAlchemy MySQL engine from local .env settings."""
    load_dotenv(BASE_DIR / ".env")
    password = os.getenv("DB_PASSWORD")
    if not password or password.startswith("replace_with_"):
        raise SystemExit("Set your actual MySQL password in the local .env file first.")

    url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "ecommerce_analytics"),
    )
    return create_engine(url)


def ensure_schema(engine) -> None:
    """Execute DDL statements from sql/create_database.sql."""
    ddl_text = SCHEMA_FILE.read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in ddl_text.split(";") if stmt.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            if stmt.upper().startswith(("CREATE DATABASE", "USE ", "SHOW TABLES")):
                continue
            conn.execute(text(stmt))


def load_all_tables() -> None:
    """Truncate in reverse FK order and reload all cleaned tables into MySQL."""
    if not (PROCESSED_DIR / "orders.csv").exists():
        raise SystemExit("Processed data not found. Run `python src/clean_data.py` first.")

    engine = get_mysql_engine()
    try:
        ensure_schema(engine)
        with engine.begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            for table_name, _ in reversed(TABLE_LOAD_ORDER):
                conn.execute(text(f"TRUNCATE TABLE {table_name}"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

        for table_name, date_cols in TABLE_LOAD_ORDER:
            csv_path = PROCESSED_DIR / f"{table_name}.csv"
            df = pd.read_csv(csv_path, parse_dates=date_cols or False, dtype={
                "customer_zip_code_prefix": str,
                "geolocation_zip_code_prefix": str,
                "seller_zip_code_prefix": str,
            })
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists="append",
                index=False,
                chunksize=5000,
                method="multi",
            )
            print(f"Loaded {table_name}: {len(df):,} rows")
        print("\nAll tables loaded into MySQL successfully.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    load_all_tables()
