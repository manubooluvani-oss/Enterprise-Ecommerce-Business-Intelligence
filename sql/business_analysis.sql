USE ecommerce_analytics;

-- 1. Total Customers
SELECT COUNT(*) AS total_customers
FROM customers;

-- 2. Total Orders
SELECT COUNT(*) AS total_orders
FROM orders;

-- 3. Total Payment Value
SELECT ROUND(SUM(payment_value), 2) AS total_payment_value
FROM payments;

-- 4. Average Payment Value
SELECT ROUND(AVG(payment_value), 2) AS average_payment_value
FROM payments;

-- 5. Monthly Revenue
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS sales_month,
    ROUND(SUM(p.payment_value), 2) AS monthly_revenue
FROM orders o
JOIN payments p ON o.order_id = p.order_id
WHERE o.order_purchase_timestamp IS NOT NULL
GROUP BY sales_month
ORDER BY sales_month;

-- 6. Top 10 Product Categories
SELECT
    COALESCE(t.product_category_name_english,
             p.product_category_name) AS category,
    COUNT(*) AS total_items
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN category_translation t
ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY total_items DESC
LIMIT 10;