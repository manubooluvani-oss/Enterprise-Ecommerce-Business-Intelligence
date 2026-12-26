from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

print("KAGGLE DATASET VERIFICATION")
for filename in FILES:
    path = DATA_DIR / filename
    if path.exists():
        df = pd.read_csv(path, nrows=5)
        print(f"\nFOUND: {filename}")
        print("Columns:", list(df.columns))
    else:
        print(f"\nMISSING: {filename}")

print("\nDataset verification completed.")
