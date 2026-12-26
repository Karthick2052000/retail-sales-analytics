-- RFM segmentation: Recency, Frequency, Monetary scored 1-5 with NTILE
WITH ref AS (
    SELECT MAX(d.full_date) AS ref_date
    FROM fact_sales f JOIN dim_date d ON d.date_key = f.date_key
    WHERE f.order_status = 'Completed'
),
customer_stats AS (
    SELECT f.customer_id,
           CAST(julianday((SELECT ref_date FROM ref)) - julianday(MAX(d.full_date)) AS INTEGER) AS recency_days,
           COUNT(DISTINCT f.order_id)    AS frequency,
           ROUND(SUM(f.net_revenue), 2)  AS monetary
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    WHERE f.order_status = 'Completed'
    GROUP BY f.customer_id
),
scored AS (
    SELECT customer_id, recency_days, frequency, monetary,
           NTILE(5) OVER (ORDER BY recency_days DESC, customer_id) AS r_score,
           NTILE(5) OVER (ORDER BY frequency ASC, customer_id)     AS f_score,
           NTILE(5) OVER (ORDER BY monetary ASC, customer_id)      AS m_score
    FROM customer_stats
)
SELECT s.customer_id, c.customer_name, c.province, c.segment,
       s.recency_days, s.frequency, s.monetary, s.r_score, s.f_score, s.m_score,
       CASE
           WHEN s.r_score >= 4 AND s.f_score >= 4 THEN 'Champions'
           WHEN s.f_score >= 4                    THEN 'Loyal Customers'
           WHEN s.r_score >= 4 AND s.f_score >= 2 THEN 'Potential Loyalists'
           WHEN s.r_score >= 4                    THEN 'New Customers'
           WHEN s.r_score <= 2 AND s.f_score >= 3 THEN 'At Risk'
           WHEN s.r_score <= 2                    THEN 'Lost'
           ELSE 'Needs Attention'
       END AS rfm_segment
FROM scored s
JOIN dim_customer c ON c.customer_id = s.customer_id
ORDER BY s.monetary DESC;
