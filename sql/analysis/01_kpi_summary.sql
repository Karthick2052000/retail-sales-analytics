-- KPI summary for completed orders
SELECT
    ROUND(SUM(net_revenue), 2)                                   AS total_revenue,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(net_revenue), 2)             AS profit_margin_pct,
    COUNT(DISTINCT order_id)                                     AS total_orders,
    COUNT(DISTINCT customer_id)                                  AS active_customers,
    ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 2)        AS avg_order_value,
    SUM(quantity)                                                AS units_sold
FROM fact_sales
WHERE order_status = 'Completed';
