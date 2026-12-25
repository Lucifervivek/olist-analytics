-- Do late orders get more 1-star reviews?
SELECT CASE WHEN delay_days <= 0 THEN '1. on time'
            WHEN delay_days <= 2 THEN '2. 1-2 days late'
            ELSE '3. more than 2 days late' END AS delivery_group,
       COUNT(*) AS orders,
       ROUND(AVG(review_score), 2) AS avg_score,
       ROUND(100.0 * AVG((review_score = 1)::int), 1) AS one_star_pct
FROM fact_order_delivery
WHERE order_status = 'delivered' AND delay_days IS NOT NULL AND review_score IS NOT NULL
GROUP BY 1 ORDER BY 1;
