-- Monthly cohort retention: share of each first-purchase cohort that orders again in later months
WITH completed AS (
    SELECT f.customer_id, d.year_month
    FROM fact_sales f JOIN dim_date d ON d.date_key = f.date_key
    WHERE f.order_status = 'Completed'
    GROUP BY f.customer_id, d.year_month
),
first_order AS (
    SELECT customer_id, MIN(year_month) AS cohort_month
    FROM completed
    GROUP BY customer_id
),
activity AS (
    SELECT fo.cohort_month, c.customer_id,
           (CAST(substr(c.year_month, 1, 4) AS INTEGER) - CAST(substr(fo.cohort_month, 1, 4) AS INTEGER)) * 12
         + (CAST(substr(c.year_month, 6, 2) AS INTEGER) - CAST(substr(fo.cohort_month, 6, 2) AS INTEGER)) AS month_index
    FROM completed c
    JOIN first_order fo ON fo.customer_id = c.customer_id
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS cohort_customers FROM first_order GROUP BY cohort_month
)
SELECT a.cohort_month,
       a.month_index,
       COUNT(DISTINCT a.customer_id)                                        AS active_customers,
       cs.cohort_customers,
       ROUND(100.0 * COUNT(DISTINCT a.customer_id) / cs.cohort_customers, 2) AS retention_pct
FROM activity a
JOIN cohort_size cs ON cs.cohort_month = a.cohort_month
GROUP BY a.cohort_month, a.month_index, cs.cohort_customers
ORDER BY a.cohort_month, a.month_index;
