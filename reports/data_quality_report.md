# Data Quality Report

| Check | Severity | Result | Detail |
|---|---|---|---|
| fact_sales has rows | critical | PASS | 20183 rows |
| dim_customer.customer_id is unique | critical | PASS | 0 duplicates |
| dim_product.product_id is unique | critical | PASS | 0 duplicates |
| fact_sales.sales_id is unique | critical | PASS | 0 duplicates |
| fact_sales has no null keys | critical | PASS | null count in key columns: 0 |
| fact_sales.customer_id exists in dim_customer | critical | PASS | 0 orphan rows |
| fact_sales.product_id exists in dim_product | critical | PASS | 0 orphan rows |
| fact_sales.date_key exists in dim_date | critical | PASS | 0 orphan rows |
| quantity is positive | critical | PASS | 0 rows |
| net_revenue is not negative | critical | PASS | 0 rows |
| discount_pct between 0 and 100 | critical | PASS | 0 rows |
| net_revenue = gross_revenue - discount_amount | critical | PASS | revenue arithmetic |
| profit = net_revenue - cost | critical | PASS | profit arithmetic |
| rejected rows below 5% of raw rows | warning | PASS | 1188 rejected (3.41%) |
| lines with negative profit below 10% | warning | PASS | 0.00% of lines |

## Rejected rows by reason

| Source table | Reason | Rows |
|---|---|---|
| customers | duplicate_customer_id | 15 |
| order_items | duplicate_line | 208 |
| order_items | invalid_quantity | 396 |
| order_items | invalid_unit_price | 82 |
| order_items | unknown_order | 211 |
| orders | duplicate_order_id | 180 |
| orders | missing_customer_id | 36 |
| orders | unknown_customer | 60 |
