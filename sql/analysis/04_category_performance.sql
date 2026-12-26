-- Revenue, profit and margin by product category
SELECT p.category,
       SUM(f.quantity)                                       AS units_sold,
       ROUND(SUM(f.net_revenue), 2)                          AS revenue,
       ROUND(SUM(f.profit), 2)                               AS profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.net_revenue), 2)  AS margin_pct,
       ROUND(100.0 * SUM(f.net_revenue) /
             (SELECT SUM(net_revenue) FROM fact_sales WHERE order_status = 'Completed'), 2) AS revenue_share_pct
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
WHERE f.order_status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;
