-- Analysis Views for olist_analysis (MySQL 8.0)
-- Follows KPI definitions in docs/BRD.md:
--   - Only delivered orders with a non-null delivery date
--   - Sales = SUM(price + freight_value)
--   - Late order: DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)
--   - Average Review Score uses only the latest review per order (via ROW_NUMBER)
USE olist_analysis;

-- 1. v_orders: one row per delivered order
CREATE OR REPLACE VIEW v_orders AS
WITH order_sales AS (
    SELECT
        order_id,
        SUM(price + freight_value) AS sales
    FROM order_items
    GROUP BY order_id
),
latest_reviews AS (
    SELECT
        order_id,
        review_score
    FROM (
        SELECT
            order_id,
            review_score,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY review_creation_date DESC, review_answer_timestamp DESC, review_id DESC
            ) AS rn
        FROM order_reviews
    ) ranked
    WHERE rn = 1
)
SELECT
    o.order_id,
    DATE(o.order_purchase_timestamp) AS order_date,
    c.customer_state,
    COALESCE(os.sales, 0.00) AS sales,
    lr.review_score,
    CASE
        WHEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date) THEN 1
        ELSE 0
    END AS is_late,
    CASE
        WHEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date)
            THEN DATEDIFF(DATE(o.order_delivered_customer_date), DATE(o.order_estimated_delivery_date))
        ELSE NULL
    END AS days_late
FROM orders o
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
LEFT JOIN order_sales os
    ON o.order_id = os.order_id
LEFT JOIN latest_reviews lr
    ON o.order_id = lr.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL;

-- 2. v_order_category: one row per delivered order and English product category
CREATE OR REPLACE VIEW v_order_category AS
WITH order_category_sales AS (
    SELECT
        oi.order_id,
        COALESCE(ct.product_category_name_english, p.product_category_name, 'unknown') AS category_english,
        SUM(oi.price + oi.freight_value) AS sales
    FROM order_items oi
    LEFT JOIN products p
        ON oi.product_id = p.product_id
    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name
    GROUP BY
        oi.order_id,
        COALESCE(ct.product_category_name_english, p.product_category_name, 'unknown')
),
latest_reviews AS (
    SELECT
        order_id,
        review_score
    FROM (
        SELECT
            order_id,
            review_score,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY review_creation_date DESC, review_answer_timestamp DESC, review_id DESC
            ) AS rn
        FROM order_reviews
    ) ranked
    WHERE rn = 1
)
SELECT
    o.order_id,
    ocs.category_english,
    DATE(o.order_purchase_timestamp) AS order_date,
    c.customer_state,
    ocs.sales,
    lr.review_score,
    CASE
        WHEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date) THEN 1
        ELSE 0
    END AS is_late
FROM orders o
INNER JOIN order_category_sales ocs
    ON o.order_id = ocs.order_id
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
LEFT JOIN latest_reviews lr
    ON o.order_id = lr.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL;

-- Verification queries
SELECT
    COUNT(*) AS v_orders_rows,
    COUNT(DISTINCT order_id) AS v_orders_distinct_ids,
    SUM(sales) AS v_orders_total_sales
FROM v_orders;

SELECT
    COUNT(*) AS raw_delivered_orders_with_date
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;

SELECT
    COUNT(*) AS v_order_category_rows,
    SUM(sales) AS v_order_category_total_sales
FROM v_order_category;
