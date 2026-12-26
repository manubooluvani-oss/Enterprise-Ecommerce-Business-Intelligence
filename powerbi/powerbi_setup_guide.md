# Power BI Dashboard Setup Guide

## 1. Data Source Connection
Connect Power BI Desktop using either:
- **MySQL (`ecommerce_analytics`)**: `Get Data -> MySQL database` (after running `python src/load_mysql.py`), or
- **Processed CSVs / Excel Workbook**: `Get Data -> Text/CSV` from `data/processed/` or `Get Data -> Excel workbook` from `data/output/olist_analytics_summary.xlsx`.

## 2. Recommended Star Schema Relationships
- `orders[order_id]` (1) -> (*) `order_items[order_id]`
- `orders[order_id]` (1) -> (*) `order_payments[order_id]`
- `orders[order_id]` (1) -> (*) `order_reviews[order_id]`
- `customers[customer_id]` (1) -> (*) `orders[customer_id]`
- `products[product_id]` (1) -> (*) `order_items[product_id]`
- `sellers[seller_id]` (1) -> (*) `order_items[seller_id]`

## 3. Core DAX Measures
```dax
Total Revenue (BRL) = SUM(order_items[total_item_value])
Product GMV (BRL) = SUM(order_items[price])
Total Freight (BRL) = SUM(order_items[freight_value])
Delivered Orders = CALCULATE(DISTINCTCOUNT(orders[order_id]), orders[order_status] = "delivered")
Average Order Value = DIVIDE([Total Revenue (BRL)], [Delivered Orders])
Late Delivery Rate % = DIVIDE(CALCULATE(COUNTROWS(orders), orders[is_late_delivery] = 1), COUNTROWS(orders)) * 100
Avg Review Score = AVERAGE(order_reviews[review_score])
```

## 4. Suggested Dashboard Pages
1. **Executive Overview**: KPI cards (Total Revenue, Delivered Orders, AOV, Avg Review Score), Monthly Revenue & Orders trend.
2. **Product & Payment Mix**: Top 10 English categories, payment type & installment breakdown.
3. **Geography & Fulfillment**: Revenue by state map (`customer_state` / `geolocation`), delivery days vs. review score.
4. **Customer Segments**: RFM segment breakdown from `data/output/rfm_segments_summary.csv`.
