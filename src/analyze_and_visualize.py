"""Run business intelligence analytics, RFM segmentation, and chart generation."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "data" / "output"
VIZ_DIR = BASE_DIR / "visualizations"

sns.set_theme(style="whitegrid", palette="deep")


def load_processed_tables() -> dict[str, pd.DataFrame]:
    """Load required cleaned CSV datasets from data/processed/."""
    orders = pd.read_csv(
        PROCESSED_DIR / "orders.csv",
        parse_dates=[
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    return {
        "orders": orders,
        "customers": pd.read_csv(PROCESSED_DIR / "customers.csv"),
        "order_items": pd.read_csv(PROCESSED_DIR / "order_items.csv"),
        "order_payments": pd.read_csv(PROCESSED_DIR / "order_payments.csv"),
        "order_reviews": pd.read_csv(PROCESSED_DIR / "order_reviews.csv"),
        "products": pd.read_csv(PROCESSED_DIR / "products.csv"),
        "sellers": pd.read_csv(PROCESSED_DIR / "sellers.csv"),
    }


def compute_rfm_segments(delivered_items: pd.DataFrame) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary metrics and K-Means customer segments."""
    snapshot_date = delivered_items["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = (
        delivered_items.groupby("customer_unique_id", as_index=False)
        .agg(
            recency_days=("order_purchase_timestamp", lambda s: (snapshot_date - s.max()).days),
            frequency=("order_id", "nunique"),
            monetary_brl=("total_item_value", "sum"),
        )
    )

    features = StandardScaler().fit_transform(rfm[["recency_days", "frequency", "monetary_brl"]])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm["cluster"] = kmeans.fit_predict(features)

    # Label clusters deterministically by mean monetary/recency/frequency profile.
    cluster_stats = (
        rfm.groupby("cluster", as_index=False)
        .agg(
            customers=("customer_unique_id", "count"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary_brl=("monetary_brl", "mean"),
            total_revenue_brl=("monetary_brl", "sum"),
        )
        .sort_values("avg_monetary_brl", ascending=False)
        .reset_index(drop=True)
    )

    labels = {}
    for _, row in cluster_stats.iterrows():
        cid = int(row["cluster"])
        if row["avg_frequency"] > 1.5:
            labels[cid] = "Repeat Loyalists"
        elif row["avg_monetary_brl"] == cluster_stats["avg_monetary_brl"].max():
            labels[cid] = "High-Value Buyers"
        elif row["avg_recency_days"] > cluster_stats["avg_recency_days"].median():
            labels[cid] = "At-Risk / Dormant"
        else:
            labels[cid] = "Recent Regulars"

    # Ensure unique labels if two clusters fell into the same heuristic bucket.
    seen = set()
    for idx, row in cluster_stats.iterrows():
        cid = int(row["cluster"])
        name = labels[cid]
        if name in seen:
            name = f"Segment {idx + 1}"
        seen.add(name)
        labels[cid] = name

    cluster_stats["segment_name"] = cluster_stats["cluster"].map(labels)
    return cluster_stats[
        [
            "segment_name",
            "customers",
            "avg_recency_days",
            "avg_frequency",
            "avg_monetary_brl",
            "total_revenue_brl",
        ]
    ].round(2)


def save_chart_monthly(monthly: pd.DataFrame) -> None:
    fig, ax1 = plt.subplots(figsize=(12, 5.5))
    x = range(len(monthly))
    ax1.bar(x, monthly["total_revenue_brl"], color="#2b6cb0", alpha=0.82, label="Revenue (BRL)")
    ax1.set_ylabel("Total Revenue (BRL)", color="#2b6cb0", fontweight="bold")
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax1.tick_params(axis="y", labelcolor="#2b6cb0")

    ax2 = ax1.twinx()
    ax2.plot(
        x,
        monthly["order_count"],
        color="#dd6b20",
        marker="o",
        linewidth=2.2,
        label="Delivered Orders",
    )
    ax2.set_ylabel("Delivered Orders", color="#dd6b20", fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#dd6b20")
    ax2.grid(False)

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(monthly["purchase_year_month"], rotation=45, ha="right")
    plt.title("Olist Monthly Revenue & Delivered Orders (2016–2018)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "01_monthly_revenue_orders.png", dpi=150)
    plt.close(fig)


def save_chart_categories(categories: pd.DataFrame) -> None:
    top10 = categories.head(10).sort_values("total_revenue_brl", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(top10["category"], top10["total_revenue_brl"], color="#2f855a")
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Total Revenue (BRL)")
    ax.set_title("Top 10 Product Categories by Revenue (2016–2018)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "02_top_10_categories_revenue.png", dpi=150)
    plt.close(fig)


def save_chart_payments(payments: pd.DataFrame) -> None:
    filtered = payments[payments["payment_type"] != "not_defined"].copy()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.barplot(data=filtered, x="payment_type", y="total_payment_brl", hue="payment_type", legend=False, ax=ax, palette="Blues_d")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Payment Type")
    ax.set_ylabel("Total Payment Value (BRL)")
    ax.set_title("Payment Value by Payment Method (2016–2018)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "03_payment_methods_breakdown.png", dpi=150)
    plt.close(fig)


def save_chart_states(states: pd.DataFrame) -> None:
    top10 = states.head(10).sort_values("total_revenue_brl", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top10["customer_state"], top10["total_revenue_brl"], color="#4c51bf")
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Total Revenue (BRL)")
    ax.set_ylabel("Customer State")
    ax.set_title("Top 10 Brazilian States by Revenue (2016–2018)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "04_top_10_states_revenue.png", dpi=150)
    plt.close(fig)


def save_chart_delivery_reviews(delivered_reviews: pd.DataFrame) -> None:
    summary = (
        delivered_reviews.groupby("delivery_status", as_index=False)
        .agg(avg_review_score=("review_score", "mean"), review_count=("review_score", "count"))
    )
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    bars = ax.bar(summary["delivery_status"], summary["avg_review_score"], color=["#c53030", "#2f855a"], width=0.5)
    ax.set_ylim(0, 5.2)
    ax.set_ylabel("Average Review Score (1–5)")
    ax.set_title("Impact of Delivery Timeliness on Customer Review Score", fontsize=13, fontweight="bold")
    for bar, (_, row) in zip(bars, summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            f"{row['avg_review_score']:.2f} ({row['review_count']:,} reviews)",
            ha="center",
            fontweight="bold",
        )
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "05_delivery_timeliness_vs_reviews.png", dpi=150)
    plt.close(fig)


def save_chart_rfm(rfm_summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.5, 5))
    ordered = rfm_summary.sort_values("total_revenue_brl", ascending=True)
    bars = ax.barh(ordered["segment_name"], ordered["total_revenue_brl"], color="#805ad5")
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Total Segment Revenue (BRL)")
    ax.set_title("Customer Segments by Total Revenue (K-Means RFM)", fontsize=13, fontweight="bold")
    for bar, (_, row) in zip(bars, ordered.iterrows()):
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f"  {int(row['customers']):,} customers",
            va="center",
        )
    ax.set_xlim(0, ordered["total_revenue_brl"].max() * 1.28)
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "06_rfm_customer_segments.png", dpi=150)
    plt.close(fig)


def run_analysis() -> None:
    """Compute KPIs, save summary tables to data/output/, and generate charts."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    VIZ_DIR.mkdir(parents=True, exist_ok=True)

    tables = load_processed_tables()
    orders = tables["orders"]
    customers = tables["customers"]
    items = tables["order_items"]
    payments = tables["order_payments"]
    reviews = tables["order_reviews"]
    products = tables["products"]
    sellers = tables["sellers"]

    delivered_orders = orders[orders["order_status"] == "delivered"].copy()
    delivered_items = (
        delivered_orders.merge(customers, on="customer_id", how="left")
        .merge(items, on="order_id", how="inner")
        .merge(products[["product_id", "product_category_name_english"]], on="product_id", how="left")
    )

    total_orders_all = len(orders)
    delivered_order_count = delivered_orders["order_id"].nunique()
    unique_customers = delivered_items["customer_unique_id"].nunique()
    product_gmv = delivered_items["price"].sum()
    total_freight = delivered_items["freight_value"].sum()
    total_revenue = delivered_items["total_item_value"].sum()
    aov = total_revenue / delivered_order_count

    delivered_reviews = delivered_orders.dropna(subset=["delivery_days"]).merge(
        reviews, on="order_id", how="inner"
    )
    delivered_reviews["delivery_status"] = delivered_reviews["is_late_delivery"].map(
        {1: "Late", 0: "On Time / Early"}
    )

    kpis = pd.DataFrame(
        [
            {"metric": "Date Range Start", "value": str(orders["order_purchase_timestamp"].min())},
            {"metric": "Date Range End", "value": str(orders["order_purchase_timestamp"].max())},
            {"metric": "Total Orders (All Statuses)", "value": total_orders_all},
            {"metric": "Delivered Orders", "value": delivered_order_count},
            {"metric": "Unique Delivered Customers", "value": unique_customers},
            {"metric": "Product GMV (BRL)", "value": round(product_gmv, 2)},
            {"metric": "Total Freight (BRL)", "value": round(total_freight, 2)},
            {"metric": "Total Revenue (BRL)", "value": round(total_revenue, 2)},
            {"metric": "Average Order Value (BRL)", "value": round(aov, 2)},
            {"metric": "Average Delivery Days", "value": round(delivered_orders["delivery_days"].mean(), 2)},
            {"metric": "Late Delivery Rate (%)", "value": round(delivered_orders["is_late_delivery"].mean() * 100, 2)},
            {"metric": "Average Review Score", "value": round(delivered_reviews["review_score"].mean(), 2)},
        ]
    )

    monthly = (
        delivered_items.groupby("purchase_year_month", as_index=False)
        .agg(
            order_count=("order_id", "nunique"),
            items_sold=("order_item_id", "count"),
            total_revenue_brl=("total_item_value", "sum"),
        )
        .sort_values("purchase_year_month")
    )
    monthly["aov_brl"] = (monthly["total_revenue_brl"] / monthly["order_count"]).round(2)
    monthly["total_revenue_brl"] = monthly["total_revenue_brl"].round(2)

    categories = (
        delivered_items.groupby("product_category_name_english", as_index=False)
        .agg(
            items_sold=("order_item_id", "count"),
            product_revenue_brl=("price", "sum"),
            total_revenue_brl=("total_item_value", "sum"),
        )
        .rename(columns={"product_category_name_english": "category"})
        .sort_values("total_revenue_brl", ascending=False)
        .round(2)
    )

    payment_summary = (
        payments.groupby("payment_type", as_index=False)
        .agg(
            payment_count=("order_id", "count"),
            total_payment_brl=("payment_value", "sum"),
            avg_installments=("payment_installments", "mean"),
        )
        .sort_values("total_payment_brl", ascending=False)
        .round(2)
    )

    state_revenue = (
        delivered_items.groupby("customer_state", as_index=False)
        .agg(
            delivered_orders=("order_id", "nunique"),
            unique_customers=("customer_unique_id", "nunique"),
            total_revenue_brl=("total_item_value", "sum"),
        )
        .sort_values("total_revenue_brl", ascending=False)
        .round(2)
    )

    delivery_review_summary = (
        delivered_reviews.groupby("delivery_status", as_index=False)
        .agg(
            review_count=("review_score", "count"),
            avg_review_score=("review_score", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
        )
        .round(2)
    )

    top_sellers = (
        delivered_items.merge(sellers, on="seller_id", how="left")
        .groupby(["seller_id", "seller_city", "seller_state"], as_index=False)
        .agg(
            orders_fulfilled=("order_id", "nunique"),
            items_sold=("order_item_id", "count"),
            total_revenue_brl=("total_item_value", "sum"),
        )
        .sort_values("total_revenue_brl", ascending=False)
        .head(20)
        .round(2)
    )

    rfm_summary = compute_rfm_segments(delivered_items)

    outputs = {
        "executive_kpis.csv": kpis,
        "monthly_revenue.csv": monthly,
        "top_categories.csv": categories,
        "payment_summary.csv": payment_summary,
        "state_revenue.csv": state_revenue,
        "delivery_review_summary.csv": delivery_review_summary,
        "top_sellers.csv": top_sellers,
        "rfm_segments_summary.csv": rfm_summary,
    }
    for filename, df in outputs.items():
        df.to_csv(OUTPUT_DIR / filename, index=False)

    with pd.ExcelWriter(OUTPUT_DIR / "olist_analytics_summary.xlsx", engine="openpyxl") as writer:
        for filename, df in outputs.items():
            sheet = filename.replace(".csv", "")[:31]
            df.to_excel(writer, sheet_name=sheet, index=False)

    save_chart_monthly(monthly)
    save_chart_categories(categories)
    save_chart_payments(payment_summary)
    save_chart_states(state_revenue)
    save_chart_delivery_reviews(delivered_reviews)
    save_chart_rfm(rfm_summary)

    print("Analytics, RFM segmentation, Excel workbook, and 6 charts generated successfully.")
    print("\n--- EXECUTIVE KPIs ---")
    print(kpis.to_string(index=False))
    print("\n--- DELIVERY VS REVIEW SCORE ---")
    print(delivery_review_summary.to_string(index=False))
    print("\n--- RFM SEGMENTS ---")
    print(rfm_summary.to_string(index=False))


if __name__ == "__main__":
    run_analysis()
