-- Historical Olist E-Commerce Business Intelligence Queries (2016-2018)
USE ecommerce_analytics;

-- 1. Executive KPI Summary (Delivered Orders)
SELECT
    COUNT(DISTINCT o.order_id) AS total_delivered_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(oi.price), 2) AS product_gmv_brl,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_brl,
    ROUND(SUM(oi.total_item_value), 2) AS total_revenue_brl,
    ROUND(SUM(oi.total_item_value) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value_brl
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered';

-- 2. Monthly Revenue & Order Volume Trend
SELECT
    o.purchase_year_month,
    COUNT(DISTINCT o.order_id) AS order_count,
    ROUND(SUM(oi.total_item_value), 2) AS total_revenue_brl,
    ROUND(SUM(oi.total_item_value) / COUNT(DISTINCT o.order_id), 2) AS aov_brl
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY o.purchase_year_month
ORDER BY o.purchase_year_month;

-- 3. Top 15 Product Categories by Revenue
SELECT
    p.product_category_name_english AS category,
    COUNT(*) AS items_sold,
    ROUND(SUM(oi.price), 2) AS product_revenue_brl,
    ROUND(SUM(oi.total_item_value), 2) AS total_revenue_brl
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
ORDER BY total_revenue_brl DESC
LIMIT 15;

-- 4. Payment Method Distribution
SELECT
    payment_type,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_value), 2) AS total_payment_brl,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM order_payments
GROUP BY payment_type
ORDER BY total_payment_brl DESC;

-- 5. Top 10 States by Revenue & Customer Count
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(oi.total_item_value), 2) AS total_revenue_brl
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue_brl DESC
LIMIT 10;

-- 6. Delivery Timeliness vs. Customer Review Score
SELECT
    CASE
        WHEN o.is_late_delivery = 1 THEN 'Late'
        ELSE 'On Time / Early'
    END AS delivery_status,
    COUNT(*) AS review_count,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(AVG(o.delivery_days), 2) AS avg_delivery_days
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.delivery_days IS NOT NULL
GROUP BY o.is_late_delivery;

-- 7. Top 10 Sellers by Revenue
SELECT
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT oi.order_id) AS orders_fulfilled,
    ROUND(SUM(oi.total_item_value), 2) AS total_revenue_brl
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN sellers s ON oi.seller_id = s.seller_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_city, s.seller_state
ORDER BY total_revenue_brl DESC
LIMIT 10;
