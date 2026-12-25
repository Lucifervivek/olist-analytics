-- How many real customers bought more than once?
-- customer_id changes on every order; customer_unique_id identifies the person
WITH per_person AS (
  SELECT c.customer_unique_id, COUNT(DISTINCT s.order_id) AS orders
  FROM v_sales s JOIN dim_customers c USING (customer_id)
  GROUP BY 1
)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE orders > 1) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE orders > 1) / COUNT(*), 1) AS repeat_pct
FROM per_person;
