DROP TABLE IF EXISTS fact_orders, fact_order_delivery, dim_date,
  dim_customers, dim_products, dim_sellers, dim_geolocation CASCADE;

CREATE TABLE dim_date (date_key INT PRIMARY KEY, full_date DATE, year INT, month INT, day_name TEXT);
CREATE TABLE dim_customers (customer_id TEXT PRIMARY KEY, customer_unique_id TEXT,
  customer_zip_code_prefix TEXT, customer_city TEXT, customer_state TEXT);
CREATE TABLE dim_products (product_id TEXT PRIMARY KEY, product_category TEXT);
CREATE TABLE dim_sellers (seller_id TEXT PRIMARY KEY, seller_zip_code_prefix TEXT,
  seller_city TEXT, seller_state TEXT);
CREATE TABLE dim_geolocation (zip_prefix TEXT PRIMARY KEY, lat NUMERIC, lng NUMERIC, state TEXT);

CREATE TABLE fact_order_delivery (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT REFERENCES dim_customers,
  order_status TEXT,
  order_purchase_timestamp TIMESTAMP,
  delivery_time_days INT, estimated_days INT, delay_days INT, review_score INT);

CREATE TABLE fact_orders (
  order_id TEXT REFERENCES fact_order_delivery,
  product_id TEXT REFERENCES dim_products,
  seller_id TEXT REFERENCES dim_sellers,
  quantity INT, price NUMERIC(12,2), freight_value NUMERIC(12,2),
  customer_id TEXT REFERENCES dim_customers,
  date_key INT REFERENCES dim_date,
  PRIMARY KEY (order_id, product_id, seller_id));

-- every revenue number uses this view, so they always agree
CREATE VIEW v_sales AS
SELECT f.*, d.full_date, f.price + f.freight_value AS revenue
FROM fact_orders f
JOIN dim_date d USING (date_key)
JOIN fact_order_delivery o USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable');
