-- Monthly revenue, profit, orders and month-over-month growth (window function LAG)
WITH monthly AS (
    SELECT d.year_month,
           SUM(f.net_revenue)            AS revenue,
           SUM(f.profit)                 AS profit,
           COUNT(DISTINCT f.order_id)    AS orders
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    WHERE f.order_status = 'Completed'
    GROUP BY d.year_month
)
SELECT year_month,
       ROUND(revenue, 2) AS revenue,
       ROUND(profit, 2)  AS profit,
       orders,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month), 2) AS mom_growth_pct
FROM monthly
ORDER BY year_month;
