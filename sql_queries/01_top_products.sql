-- Top 3 selling products in each category (window function)
WITH product_sales AS (
  SELECT p.product_category, s.product_id, SUM(s.price) AS total_sales
  FROM v_sales s JOIN dim_products p USING (product_id)
  GROUP BY p.product_category, s.product_id
), ranked AS (
  SELECT *, RANK() OVER (PARTITION BY product_category ORDER BY total_sales DESC) AS rnk
  FROM product_sales
)
SELECT * FROM ranked WHERE rnk <= 3 ORDER BY product_category, rnk;
