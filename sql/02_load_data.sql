-- Load Olist CSV files into olist_analysis (MySQL 8.0)
-- Note: Requires local_infile = ON on server and --local-infile=1 (or Workbench OPT_LOCAL_INFILE=1) on client.
USE olist_analysis;

TRUNCATE TABLE order_reviews;
TRUNCATE TABLE order_items;
TRUNCATE TABLE orders;
TRUNCATE TABLE category_translation;
TRUNCATE TABLE products;
TRUNCATE TABLE sellers;
TRUNCATE TABLE customers;

-- 1. customers (LF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_customers_dataset.csv'
INTO TABLE customers
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@customer_id, @customer_unique_id, @customer_zip_code_prefix, @customer_city, @customer_state)
SET
    customer_id = NULLIF(@customer_id, ''),
    customer_unique_id = NULLIF(@customer_unique_id, ''),
    customer_zip_code_prefix = NULLIF(@customer_zip_code_prefix, ''),
    customer_city = NULLIF(@customer_city, ''),
    customer_state = NULLIF(@customer_state, '');

-- 2. sellers (LF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_sellers_dataset.csv'
INTO TABLE sellers
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@seller_id, @seller_zip_code_prefix, @seller_city, @seller_state)
SET
    seller_id = NULLIF(@seller_id, ''),
    seller_zip_code_prefix = NULLIF(@seller_zip_code_prefix, ''),
    seller_city = NULLIF(@seller_city, ''),
    seller_state = NULLIF(@seller_state, '');

-- 3. products (LF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_products_dataset.csv'
INTO TABLE products
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@product_id, @product_category_name, @product_name_lenght, @product_description_lenght, @product_photos_qty, @product_weight_g, @product_length_cm, @product_height_cm, @product_width_cm)
SET
    product_id = NULLIF(@product_id, ''),
    product_category_name = NULLIF(@product_category_name, ''),
    product_name_lenght = NULLIF(@product_name_lenght, ''),
    product_description_lenght = NULLIF(@product_description_lenght, ''),
    product_photos_qty = NULLIF(@product_photos_qty, ''),
    product_weight_g = NULLIF(@product_weight_g, ''),
    product_length_cm = NULLIF(@product_length_cm, ''),
    product_height_cm = NULLIF(@product_height_cm, ''),
    product_width_cm = NULLIF(@product_width_cm, '');

-- 4. category_translation (CRLF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/product_category_name_translation.csv'
INTO TABLE category_translation
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(@product_category_name, @product_category_name_english)
SET
    product_category_name = NULLIF(@product_category_name, ''),
    product_category_name_english = NULLIF(@product_category_name_english, '');

-- 5. orders (LF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_orders_dataset.csv'
INTO TABLE orders
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@order_id, @customer_id, @order_status, @order_purchase_timestamp, @order_approved_at, @order_delivered_carrier_date, @order_delivered_customer_date, @order_estimated_delivery_date)
SET
    order_id = NULLIF(@order_id, ''),
    customer_id = NULLIF(@customer_id, ''),
    order_status = NULLIF(@order_status, ''),
    order_purchase_timestamp = NULLIF(@order_purchase_timestamp, ''),
    order_approved_at = NULLIF(@order_approved_at, ''),
    order_delivered_carrier_date = NULLIF(@order_delivered_carrier_date, ''),
    order_delivered_customer_date = NULLIF(@order_delivered_customer_date, ''),
    order_estimated_delivery_date = NULLIF(@order_estimated_delivery_date, '');

-- 6. order_items (LF line endings)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_order_items_dataset.csv'
INTO TABLE order_items
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@order_id, @order_item_id, @product_id, @seller_id, @shipping_limit_date, @price, @freight_value)
SET
    order_id = NULLIF(@order_id, ''),
    order_item_id = NULLIF(@order_item_id, ''),
    product_id = NULLIF(@product_id, ''),
    seller_id = NULLIF(@seller_id, ''),
    shipping_limit_date = NULLIF(@shipping_limit_date, ''),
    price = NULLIF(@price, ''),
    freight_value = NULLIF(@freight_value, '');

-- 7. order_reviews (CRLF line endings; quoted multiline comments)
LOAD DATA LOCAL INFILE 'c:/Users/neera/OneDrive/Documents/E-commerce Delivery & Customer Satisfaction Analysis/data/olist_order_reviews_dataset.csv'
INTO TABLE order_reviews
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(@review_id, @order_id, @review_score, @review_comment_title, @review_comment_message, @review_creation_date, @review_answer_timestamp)
SET
    review_id = NULLIF(@review_id, ''),
    order_id = NULLIF(@order_id, ''),
    review_score = NULLIF(@review_score, ''),
    review_comment_title = NULLIF(@review_comment_title, ''),
    review_comment_message = NULLIF(@review_comment_message, ''),
    review_creation_date = NULLIF(@review_creation_date, ''),
    review_answer_timestamp = NULLIF(@review_answer_timestamp, '');

-- Verify row counts
SELECT 'orders' AS table_name, COUNT(*) AS row_count FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'order_reviews', COUNT(*) FROM order_reviews
UNION ALL
SELECT 'customers', COUNT(*) FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers
UNION ALL
SELECT 'category_translation', COUNT(*) FROM category_translation;
