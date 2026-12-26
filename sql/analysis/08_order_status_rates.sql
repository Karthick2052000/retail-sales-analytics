-- Cancellation and return rates by channel (uses all order statuses)
WITH orders AS (
    SELECT DISTINCT order_id, channel, order_status FROM fact_sales
)
SELECT channel,
       COUNT(*)                                                                    AS total_orders,
       SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END)                 AS cancelled_orders,
       SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END)                 AS returned_orders,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM orders
GROUP BY channel
UNION ALL
SELECT 'All channels',
       COUNT(*),
       SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END),
       SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END),
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2),
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END) / COUNT(*), 2)
FROM orders;
