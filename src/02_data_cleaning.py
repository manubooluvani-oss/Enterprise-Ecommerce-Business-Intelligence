
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "data" / "output"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. DATASET FILES
# --------------------------------------------------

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

# Preserve Brazilian postal code prefixes as text.
ZIP_COLUMNS = {
    "customers": ["customer_zip_code_prefix"],
    "geolocation": ["geolocation_zip_code_prefix"],
    "sellers": ["seller_zip_code_prefix"]
}

# --------------------------------------------------
# 3. DATE COLUMNS
# --------------------------------------------------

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

# --------------------------------------------------
# 4. NUMERIC COLUMNS
# --------------------------------------------------

NUMERIC_COLUMNS = {
    "order_items": ["order_item_id", "price", "freight_value"],

    "payments": [
        "payment_sequential",
        "payment_installments",
        "payment_value"
    ],

    "reviews": ["review_score"],

    "products": [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ],

    "geolocation": ["geolocation_lat", "geolocation_lng"]
}

# --------------------------------------------------
# 5. DATA CLEANING
# --------------------------------------------------

summary = []
missing_report = []

print("=" * 65)
print("ENTERPRISE E-COMMERCE DATA CLEANING")
print("=" * 65)

for name, filename in FILES.items():

    input_file = RAW_DIR / filename

    if not input_file.exists():
        print(f"\nFILE NOT FOUND: {filename}")
        continue

    print(f"\nProcessing: {name.upper()}")

    # Read CSV
    dtype_config = {
        column: "string"
        for column in ZIP_COLUMNS.get(name, [])
    }

    df = pd.read_csv(
        input_file,
        dtype=dtype_config,
        low_memory=False
    )

    rows_before = len(df)
    missing_before = int(df.isnull().sum().sum())

    # Remove exact duplicate rows
    duplicates_removed = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Convert postal codes to five-character text
    for column in ZIP_COLUMNS.get(name, []):

        df[column] = (
            df[column]
            .str.strip()
            .str.zfill(5)
        )

    # Convert date columns
    invalid_dates = 0

    for column in DATE_COLUMNS.get(name, []):

        original = df[column]
        converted = pd.to_datetime(
            original,
            errors="coerce"
        )

        invalid_dates += int(
            (original.notna() & converted.isna()).sum()
        )

        df[column] = converted

    # Convert numeric columns
    for column in NUMERIC_COLUMNS.get(name, []):

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Preserve meaningful missing values.
    # Do not delete rows or fill missing values blindly.

    # Save cleaned dataset
    output_file = PROCESSED_DIR / filename
    df.to_csv(output_file, index=False)

    # Record missing values by column
    for column, count in df.isnull().sum().items():

        if count > 0:
            missing_report.append({
                "dataset": name,
                "column": column,
                "missing_values": int(count)
            })

    rows_after = len(df)
    missing_after = int(df.isnull().sum().sum())

    summary.append({
        "dataset": name,
        "rows_before": rows_before,
        "duplicates_removed": duplicates_removed,
        "rows_after": rows_after,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "invalid_dates": invalid_dates
    })

    print("Rows before:", rows_before)
    print("Duplicates removed:", duplicates_removed)
    print("Rows after:", rows_after)
    print("Missing values remaining:", missing_after)
    print("Invalid date values:", invalid_dates)
    print("Saved:", output_file)

# --------------------------------------------------
# 6. SAVE CLEANING REPORTS
# --------------------------------------------------

summary_df = pd.DataFrame(summary)

summary_file = OUTPUT_DIR / "cleaning_summary.csv"
summary_df.to_csv(summary_file, index=False)

missing_df = pd.DataFrame(
    missing_report,
    columns=["dataset", "column", "missing_values"]
)

missing_file = OUTPUT_DIR / "missing_values_report.csv"
missing_df.to_csv(missing_file, index=False)

# --------------------------------------------------
# 7. FINAL RESULT
# --------------------------------------------------

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED")
print("=" * 65)

print("\nCleaning Summary:")
print(summary_df.to_string(index=False))

print("\nCleaned files saved in:")
print(PROCESSED_DIR)

print("\nCleaning report saved in:")
print(summary_file)

print("\nMissing values report saved in:")
print(missing_file)
