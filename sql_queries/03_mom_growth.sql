-- Month-over-month revenue growth (date functions)
-- The first and last months of this dataset are nearly empty, so they are excluded
WITH monthly AS (
  SELECT DATE_TRUNC('month', full_date)::date AS month, SUM(revenue) AS revenue
  FROM v_sales
  WHERE full_date >= '2017-01-01' AND full_date < '2018-09-01'
  GROUP BY 1
)
SELECT month, revenue,
       ROUND(100 * (revenue / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) - 1), 1) AS mom_pct
FROM monthly ORDER BY month;
