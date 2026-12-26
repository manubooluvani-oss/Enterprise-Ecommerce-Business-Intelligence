
USE ecommerce_analytics;

-- 1. TOTAL REVENUE
-- Product revenue from delivered orders

SELECT
    ROUND(SUM(oi.price), 2) AS total_product_revenue
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- 2. TOTAL FREIGHT REVENUE

SELECT
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- 3. MONTHLY REVENUE

SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS sales_month,
    ROUND(SUM(oi.price), 2) AS monthly_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY sales_month
ORDER BY sales_month;


-- 4. TOP 10 PRODUCT CATEGORIES BY REVENUE

SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS product_category,
    ROUND(SUM(oi.price), 2) AS category_revenue
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY product_category
ORDER BY category_revenue DESC
LIMIT 10;


-- 5. TOP 10 SELLERS BY REVENUE

SELECT
    s.seller_id,
    s.seller_state,
    ROUND(SUM(oi.price), 2) AS seller_revenue
FROM sellers s
JOIN order_items oi
    ON s.seller_id = oi.seller_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_state
ORDER BY seller_revenue DESC
LIMIT 10;


-- 6. CUSTOMER DISTRIBUTION BY STATE

SELECT
    customer_state,
    COUNT(DISTINCT customer_unique_id) AS total_customers
FROM customers
GROUP BY customer_state
ORDER BY total_customers DESC;


-- 7. PAYMENT METHOD ANALYSIS

SELECT
    payment_type,
    COUNT(*) AS payment_transactions,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;


-- 8. AVERAGE ORDER VALUE
-- Based on product prices of delivered orders

SELECT
    ROUND(SUM(order_revenue) / COUNT(*), 2)
        AS average_order_value
FROM (
    SELECT
        o.order_id,
        SUM(oi.price) AS order_revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id
) AS order_totals;


-- 9. CUSTOMER REVIEW ANALYSIS

SELECT
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(*) AS total_reviews
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- 10. ORDER STATUS ANALYSIS

SELECT
    order_status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;
