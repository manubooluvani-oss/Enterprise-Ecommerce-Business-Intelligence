# Enterprise E-Commerce Business Intelligence & Revenue Analytics

A starter project using Python, MySQL, Jupyter Notebook and Power BI.

## Setup
1. Install Python 3.11+ and VS Code.
2. Open this folder in VS Code.
3. In the VS Code terminal, run:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Download the Olist Brazilian E-Commerce dataset from:
   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
5. Extract the CSV files into `data/raw/`.
6. Copy `.env.example` to `.env` and enter your local MySQL password.
7. Create the database in MySQL Workbench:
   ```sql
   CREATE DATABASE ecommerce_analytics;
   ```
8. Run:
   ```powershell
   python main.py
   python src/check_dataset.py
   python src/test_mysql.py
   ```

## Expected CSV files
- olist_customers_dataset.csv
- olist_geolocation_dataset.csv
- olist_order_items_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_orders_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- product_category_name_translation.csv

The Olist data is historical (primarily 2016–2018), so describe findings as analysis of this dataset period, not current market conditions.

## Project workflow
Data collection -> data understanding -> data cleaning -> MySQL storage -> SQL analysis -> Python analysis/visualization -> Power BI dashboard -> final report.
