
from pathlib import Path
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.types import String, Text, BigInteger

# -----------------------------------------
# 1. PROJECT PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

load_dotenv(BASE_DIR / ".env")

password = os.getenv("DB_PASSWORD")

if not password or password.startswith("replace_with_"):
    raise SystemExit("Please configure DB_PASSWORD in your .env file.")

# -----------------------------------------
# 2. MYSQL CONNECTION
# -----------------------------------------

url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=password,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "ecommerce_analytics")
)

engine = create_engine(url, pool_pre_ping=True)

# -----------------------------------------
# 3. DATASET CONFIGURATION
# -----------------------------------------

FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

DATE_COLUMNS = {
    "order_items": ["shipping_limit_date"],
    "reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ],
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
}

# -----------------------------------------
# 4. IMPORT CSV FILES INTO MYSQL
# -----------------------------------------

print("=" * 60)
print("IMPORTING CLEANED DATA INTO MYSQL")
print("=" * 60)

try:

    for table_name, filename in FILES.items():

        file_path = DATA_DIR / filename

        if not file_path.exists():
            print("FILE NOT FOUND:", filename)
            continue

        print(f"\nImporting table: {table_name}")

        # Read CSV and parse dates
        df = pd.read_csv(
            file_path,
            parse_dates=DATE_COLUMNS.get(table_name, [])
        )

        # Add a unique row ID for geolocation
        if table_name == "geolocation":
            df.insert(
                0,
                "geolocation_id",
                range(1, len(df) + 1)
            )

        # Keep text columns within appropriate SQL types
        sql_types = {
            column: String(255)
            for column in df.select_dtypes(
                include=["object", "string"]
            ).columns
        }

        # Long review comments need TEXT columns
        for column in [
            "review_comment_title",
            "review_comment_message"
        ]:
            if column in df.columns:
                sql_types[column] = Text()

        # Use a controlled batch size
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=2000,
            dtype={
                **sql_types,
                **(
                    {"geolocation_id": BigInteger()}
                    if table_name == "geolocation"
                    else {}
                )
            }
        )

        print("Imported rows:", len(df))
        print("Status: SUCCESS")

    print("\n" + "=" * 60)
    print("ALL DATASETS IMPORTED SUCCESSFULLY!")
    print("=" * 60)

except Exception as error:

    print("\nMYSQL IMPORT ERROR:")
    print(error)

finally:
    engine.dispose()
