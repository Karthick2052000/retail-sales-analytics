-- Top 10 products by revenue
SELECT RANK() OVER (ORDER BY SUM(f.net_revenue) DESC)        AS revenue_rank,
       p.product_name,
       p.category,
       SUM(f.quantity)                                       AS units_sold,
       ROUND(SUM(f.net_revenue), 2)                          AS revenue,
       ROUND(SUM(f.profit), 2)                               AS profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.net_revenue), 2)  AS margin_pct
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
WHERE f.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;
