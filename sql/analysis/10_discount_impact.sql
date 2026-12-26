-- Does discounting pay off? Units, revenue and margin by discount level
SELECT discount_pct,
       COUNT(*)                                               AS order_lines,
       SUM(quantity)                                          AS units_sold,
       ROUND(AVG(quantity), 2)                                AS avg_units_per_line,
       ROUND(SUM(net_revenue), 2)                             AS revenue,
       ROUND(SUM(profit), 2)                                  AS profit,
       ROUND(100.0 * SUM(profit) / SUM(net_revenue), 2)       AS margin_pct
FROM fact_sales
WHERE order_status = 'Completed'
GROUP BY discount_pct
ORDER BY discount_pct;
