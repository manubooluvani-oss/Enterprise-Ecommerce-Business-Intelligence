"""Clean and standardize the raw Olist e-commerce CSV datasets into data/processed/."""

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "data" / "output"

EXTRA_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparers",
    "unknown": "unknown",
}


def _normalize_zip(series: pd.Series) -> pd.Series:
    """Format Brazilian 5-digit zip code prefixes with leading zeros."""
    return series.astype(str).str.strip().str.zfill(5)


def _normalize_text(series: pd.Series) -> pd.Series:
    """Strip whitespace and lowercase non-null text fields."""
    return series.astype("string").str.strip().str.lower()


def clean_customers(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_customers_dataset.csv")
    df["customer_zip_code_prefix"] = _normalize_zip(df["customer_zip_code_prefix"])
    df["customer_city"] = _normalize_text(df["customer_city"])
    df["customer_state"] = df["customer_state"].str.strip().str.upper()
    return df


def clean_geolocation(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_geolocation_dataset.csv")
    df["geolocation_zip_code_prefix"] = _normalize_zip(df["geolocation_zip_code_prefix"])
    df["geolocation_city"] = _normalize_text(df["geolocation_city"])
    df["geolocation_state"] = df["geolocation_state"].str.strip().str.upper()
    # Aggregate to one centroid coordinate per zip prefix to remove 261k+ duplicates.
    geo = (
        df.groupby("geolocation_zip_code_prefix", as_index=False)
        .agg(
            geolocation_lat=("geolocation_lat", "median"),
            geolocation_lng=("geolocation_lng", "median"),
            geolocation_city=("geolocation_city", "first"),
            geolocation_state=("geolocation_state", "first"),
        )
    )
    return geo


def clean_sellers(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_sellers_dataset.csv")
    df["seller_zip_code_prefix"] = _normalize_zip(df["seller_zip_code_prefix"])
    df["seller_city"] = _normalize_text(df["seller_city"])
    df["seller_state"] = df["seller_state"].str.strip().str.upper()
    return df


def clean_category_translation(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "product_category_name_translation.csv")
    extra_rows = pd.DataFrame(
        [
            {"product_category_name": k, "product_category_name_english": v}
            for k, v in EXTRA_TRANSLATIONS.items()
            if k not in set(df["product_category_name"])
        ]
    )
    return pd.concat([df, extra_rows], ignore_index=True)


def clean_products(raw_dir: Path, translations: pd.DataFrame) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_products_dataset.csv")
    df = df.rename(
        columns={
            "product_name_lenght": "product_name_length",
            "product_description_lenght": "product_description_length",
        }
    )
    df["product_category_name"] = df["product_category_name"].fillna("unknown")
    df = df.merge(translations, on="product_category_name", how="left")
    df["product_category_name_english"] = df["product_category_name_english"].fillna(
        df["product_category_name"]
    )
    return df


def clean_orders(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df["purchase_year_month"] = df["order_purchase_timestamp"].dt.to_period("M").astype(str)
    df["delivery_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    df["estimated_days"] = (
        df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    df["delivery_delay_days"] = (
        df["order_delivered_customer_date"] - df["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400.0
    df["is_late_delivery"] = (df["delivery_delay_days"] > 0).fillna(False).astype(int)
    return df


def clean_order_items(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")
    df["total_item_value"] = df["price"] + df["freight_value"]
    return df


def clean_order_payments(raw_dir: Path) -> pd.DataFrame:
    return pd.read_csv(raw_dir / "olist_order_payments_dataset.csv")


def clean_order_reviews(raw_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "olist_order_reviews_dataset.csv")
    df["review_creation_date"] = pd.to_datetime(df["review_creation_date"], errors="coerce")
    df["review_answer_timestamp"] = pd.to_datetime(df["review_answer_timestamp"], errors="coerce")
    df["has_comment"] = df["review_comment_message"].notna().astype(int)
    return df


def run_cleaning() -> pd.DataFrame:
    """Clean all Olist datasets, write processed CSVs, and return summary metrics."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    translations = clean_category_translation(RAW_DIR)
    tables = {
        "customers": clean_customers(RAW_DIR),
        "geolocation": clean_geolocation(RAW_DIR),
        "sellers": clean_sellers(RAW_DIR),
        "category_translation": translations,
        "products": clean_products(RAW_DIR, translations),
        "orders": clean_orders(RAW_DIR),
        "order_items": clean_order_items(RAW_DIR),
        "order_payments": clean_order_payments(RAW_DIR),
        "order_reviews": clean_order_reviews(RAW_DIR),
    }

    summary_rows = []
    for name, df in tables.items():
        out_path = PROCESSED_DIR / f"{name}.csv"
        df.to_csv(out_path, index=False)
        summary_rows.append(
            {
                "table_name": name,
                "rows": len(df),
                "columns": len(df.columns),
                "null_cells": int(df.isna().sum().sum()),
            }
        )
        print(f"Saved {name}.csv -> {df.shape}")

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(OUTPUT_DIR / "data_cleaning_summary.csv", index=False)
    print("\nData cleaning completed successfully.")
    return summary_df


if __name__ == "__main__":
    run_cleaning()
