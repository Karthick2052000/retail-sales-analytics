-- Revenue and basket size by sales channel and payment method
SELECT f.channel,
       f.payment_method,
       COUNT(DISTINCT f.order_id)                                AS orders,
       ROUND(SUM(f.net_revenue), 2)                              AS revenue,
       ROUND(SUM(f.net_revenue) / COUNT(DISTINCT f.order_id), 2) AS avg_order_value
FROM fact_sales f
WHERE f.order_status = 'Completed'
GROUP BY f.channel, f.payment_method
ORDER BY f.channel, revenue DESC;
