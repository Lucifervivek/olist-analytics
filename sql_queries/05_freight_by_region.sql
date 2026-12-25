-- Is shipping more expensive in the North than in the South?
SELECT CASE
         WHEN c.customer_state IN ('AC','AP','AM','PA','RO','RR','TO') THEN 'North'
         WHEN c.customer_state IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE') THEN 'Northeast'
         WHEN c.customer_state IN ('DF','GO','MT','MS') THEN 'Central-West'
         WHEN c.customer_state IN ('ES','MG','RJ','SP') THEN 'Southeast'
         ELSE 'South' END AS region,
       ROUND(SUM(s.freight_value) / SUM(s.quantity), 2) AS avg_freight_per_item,
       ROUND(100 * SUM(s.freight_value) / SUM(s.price), 1) AS freight_pct_of_price
FROM v_sales s JOIN dim_customers c USING (customer_id)
GROUP BY 1 ORDER BY 2 DESC;
