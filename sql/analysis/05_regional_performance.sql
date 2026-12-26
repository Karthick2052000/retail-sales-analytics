-- Sales by province
SELECT c.province,
       COUNT(DISTINCT f.customer_id)                           AS customers,
       COUNT(DISTINCT f.order_id)                              AS orders,
       ROUND(SUM(f.net_revenue), 2)                            AS revenue,
       ROUND(SUM(f.net_revenue) / COUNT(DISTINCT f.order_id), 2) AS avg_order_value,
       ROUND(SUM(f.net_revenue) / COUNT(DISTINCT f.customer_id), 2) AS revenue_per_customer
FROM fact_sales f
JOIN dim_customer c ON c.customer_id = f.customer_id
WHERE f.order_status = 'Completed'
GROUP BY c.province
ORDER BY revenue DESC;
