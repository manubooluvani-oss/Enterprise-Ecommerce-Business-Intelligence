# Enterprise E-Commerce Business Intelligence & Revenue Analytics

An end-to-end business intelligence and revenue analytics project built on the historical **Olist Brazilian E-Commerce** dataset (**September 2016 – October 2018**) using **Python, MySQL, Jupyter Notebook, and Power BI**.

> **Dataset Scope Note**: The Olist data is historical (2016–2018), so all findings reflect this dataset period rather than current market conditions.

---

## Project Structure

```text
my_project/
├── data/
│   ├── raw/                  # Raw Kaggle Olist CSV files (9 datasets)
│   ├── processed/            # Cleaned & standardized CSV tables
│   └── output/               # Summary CSVs, cleaning reports & Excel workbook
├── notebooks/
│   └── 01_data_collection.py # Starter exploration script / notebook cell
├── powerbi/
│   ├── README.md
│   └── powerbi_setup_guide.md # Star schema, DAX measures & dashboard layout
├── reports/
│   ├── README.md
│   └── final_report.md       # Executive BI findings & recommendations
├── sql/
│   ├── create_database.sql   # Database & normalized table DDL
│   ├── 04_business_analysis.sql # Core MySQL business analysis queries
│   ├── business_analysis.sql # Quick KPI & payment/category SQL checks
│   └── analytics_queries.sql # Extended KPI, state & delivery vs. review SQL
├── src/
│   ├── check_dataset.py      # Verifies all 9 raw Olist CSV files exist
│   ├── test_mysql.py         # Verifies MySQL connection from .env
│   ├── 01_data_understanding.py # Profiles shapes, nulls, dupes & dtypes
│   ├── 02_data_cleaning.py   # Cleans raw CSVs & writes cleaning reports
│   ├── 03_load_mysql.py      # Loads cleaned CSVs into MySQL tables
│   ├── clean_data.py         # Normalized cleaning + delivery/zip enrichment
│   ├── load_mysql.py         # Loads normalized processed tables into MySQL
│   ├── analyze_and_visualize.py # KPIs, K-Means RFM, Excel export & 6 charts
│   └── run_pipeline.py       # Runs clean -> analyze/visualize -> MySQL load
├── visualizations/           # Exported matplotlib/seaborn PNG charts
├── .env.example              # Local MySQL credential template
├── main.py                   # Python environment & library import check
└── requirements.txt          # Python dependencies
```

---

## Setup

1. Install **Python 3.11+** and **MySQL** (with MySQL Workbench or CLI).
2. Create and activate the virtual environment, then install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Download the Olist Brazilian E-Commerce dataset from Kaggle:
   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
4. Extract all 9 CSV files into `data/raw/`:
   - `olist_customers_dataset.csv`
   - `olist_geolocation_dataset.csv`
   - `olist_order_items_dataset.csv`
   - `olist_order_payments_dataset.csv`
   - `olist_order_reviews_dataset.csv`
   - `olist_orders_dataset.csv`
   - `olist_products_dataset.csv`
   - `olist_sellers_dataset.csv`
   - `product_category_name_translation.csv`
5. Copy `.env.example` to `.env` and set your local `DB_PASSWORD` (and `DB_USER` / `DB_PORT` if needed).
6. Create the MySQL database using `sql/create_database.sql`:
   ```sql
   CREATE DATABASE IF NOT EXISTS ecommerce_analytics;
   ```
7. Verify your Python environment, dataset, and MySQL connection:
   ```powershell
   .\.venv\Scripts\python.exe main.py
   .\.venv\Scripts\python.exe src/check_dataset.py
   .\.venv\Scripts\python.exe src/test_mysql.py
   ```

---

## Running the Workflow

### Step-by-Step Pipeline
1. **Data Understanding** — Profile raw datasets:
   ```powershell
   .\.venv\Scripts\python.exe src/01_data_understanding.py
   ```
2. **Data Cleaning** — Clean datasets into `data/processed/` and export `cleaning_summary.csv` & `missing_values_report.csv` to `data/output/`:
   ```powershell
   .\.venv\Scripts\python.exe src/02_data_cleaning.py
   ```
3. **Load MySQL** — Import cleaned tables (`customers`, `geolocation`, `order_items`, `payments`, `reviews`, `orders`, `products`, `sellers`, `category_translation`) into `ecommerce_analytics`:
   ```powershell
   .\.venv\Scripts\python.exe src/03_load_mysql.py
   ```
4. **SQL Business Analysis** — Run `sql/04_business_analysis.sql` (or `sql/business_analysis.sql`) in MySQL Workbench.

### Automated Analytics, RFM & Visualizations
To run the enriched cleaning, K-Means RFM customer segmentation, Excel workbook export (`data/output/olist_analytics_summary.xlsx`), and 6 PNG charts (`visualizations/`):
```powershell
.\.venv\Scripts\python.exe src/run_pipeline.py
```
*(Runs `clean_data.py` -> `analyze_and_visualize.py`, and runs `load_mysql.py` automatically when `.env` is configured; pair with `sql/analytics_queries.sql`.)*

---

## Key Outputs & Reports

- **Visualizations** (`visualizations/`):
  - `01_monthly_revenue_orders.png`
  - `02_top_10_categories_revenue.png`
  - `03_payment_methods_breakdown.png`
  - `04_top_10_states_revenue.png`
  - `05_delivery_timeliness_vs_reviews.png`
  - `06_rfm_customer_segments.png`
- **Power BI Guide**: See [powerbi/powerbi_setup_guide.md](powerbi/powerbi_setup_guide.md) for the star schema, DAX measures, and suggested report pages.
- **Final Report**: See [reports/final_report.md](reports/final_report.md) for the full 2016–2018 executive summary (96,478 delivered orders, R\$ 15.42M total revenue, R\$ 159.83 AOV, delivery timeliness impact on review scores, and RFM segments).
