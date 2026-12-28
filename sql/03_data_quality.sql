-- Data Quality Checks for olist_analysis (MySQL 8.0)
-- Read-only checks: nulls, duplicates, order statuses, and impossible date sequences.
USE olist_analysis;

-- 1. Order statuses distribution
SELECT
    order_status,
    COUNT(*) AS order_count,
    SUM(CASE WHEN order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS missing_delivered_date,
    SUM(CASE WHEN order_estimated_delivery_date IS NULL THEN 1 ELSE 0 END) AS missing_estimated_date
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;

-- 2. Null checks across key tables
SELECT
    'orders' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END) AS null_pk,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_id,
    SUM(CASE WHEN order_purchase_timestamp IS NULL THEN 1 ELSE 0 END) AS null_purchase_ts,
    SUM(CASE WHEN order_approved_at IS NULL THEN 1 ELSE 0 END) AS null_approved_at,
    SUM(CASE WHEN order_delivered_carrier_date IS NULL THEN 1 ELSE 0 END) AS null_carrier_date,
    SUM(CASE WHEN order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS null_delivered_date,
    SUM(CASE WHEN order_estimated_delivery_date IS NULL THEN 1 ELSE 0 END) AS null_estimated_date
FROM orders;

SELECT
    'order_items' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN price IS NULL THEN 1 ELSE 0 END) AS null_price,
    SUM(CASE WHEN freight_value IS NULL THEN 1 ELSE 0 END) AS null_freight_value
FROM order_items;

SELECT
    'order_reviews' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN review_id IS NULL THEN 1 ELSE 0 END) AS null_review_id,
    SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END) AS null_order_id,
    SUM(CASE WHEN review_score IS NULL THEN 1 ELSE 0 END) AS null_review_score,
    SUM(CASE WHEN review_creation_date IS NULL THEN 1 ELSE 0 END) AS null_creation_date
FROM order_reviews;

SELECT
    'products' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN product_category_name IS NULL THEN 1 ELSE 0 END) AS null_category_name
FROM products;

-- Products with a Portuguese category name missing from category_translation
SELECT
    p.product_category_name,
    COUNT(*) AS product_count
FROM products p
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE p.product_category_name IS NOT NULL
  AND ct.product_category_name IS NULL
GROUP BY p.product_category_name;

-- 3. Duplicate checks
SELECT 'orders_duplicate_order_id' AS check_name, COUNT(*) AS duplicate_groups
FROM (
    SELECT order_id FROM orders GROUP BY order_id HAVING COUNT(*) > 1
) t
UNION ALL
SELECT 'order_reviews_duplicate_review_id', COUNT(*)
FROM (
    SELECT review_id FROM order_reviews GROUP BY review_id HAVING COUNT(*) > 1
) t
UNION ALL
SELECT 'order_reviews_multiple_reviews_per_order', COUNT(*)
FROM (
    SELECT order_id FROM order_reviews GROUP BY order_id HAVING COUNT(*) > 1
) t
UNION ALL
SELECT 'customers_duplicate_customer_id', COUNT(*)
FROM (
    SELECT customer_id FROM customers GROUP BY customer_id HAVING COUNT(*) > 1
) t
UNION ALL
SELECT 'products_duplicate_product_id', COUNT(*)
FROM (
    SELECT product_id FROM products GROUP BY product_id HAVING COUNT(*) > 1
) t
UNION ALL
SELECT 'sellers_duplicate_seller_id', COUNT(*)
FROM (
    SELECT seller_id FROM sellers GROUP BY seller_id HAVING COUNT(*) > 1
) t;

-- 4. Impossible date sequences
SELECT
    SUM(CASE WHEN order_approved_at < order_purchase_timestamp THEN 1 ELSE 0 END) AS approved_before_purchase,
    SUM(CASE WHEN order_delivered_carrier_date < order_approved_at THEN 1 ELSE 0 END) AS carrier_before_approved,
    SUM(CASE WHEN order_delivered_customer_date < order_delivered_carrier_date THEN 1 ELSE 0 END) AS delivered_before_carrier,
    SUM(CASE WHEN order_delivered_customer_date < order_purchase_timestamp THEN 1 ELSE 0 END) AS delivered_before_purchase,
    SUM(CASE WHEN order_estimated_delivery_date < order_purchase_timestamp THEN 1 ELSE 0 END) AS estimated_before_purchase
FROM orders;
