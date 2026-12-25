-- Actual vs promised delivery time per state (CTE + join)
WITH delivered AS (
  SELECT c.customer_state, o.delivery_time_days, o.estimated_days, o.delay_days
  FROM fact_order_delivery o JOIN dim_customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.delivery_time_days IS NOT NULL
)
SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(AVG(delivery_time_days), 1) AS avg_days,
       ROUND(AVG(estimated_days), 1) AS avg_promised_days,
       ROUND(100.0 * AVG((delay_days <= 0)::int), 1) AS on_time_pct
FROM delivered
GROUP BY customer_state
ORDER BY avg_days DESC;
