# Power BI Data Model

```
dim_customer 1 ----< fact_sales >---- 1 dim_product
                         |
                         * 
                         |
                      dim_date 1
dim_customer 1 ----< rfm_segments        cohort_retention (stand-alone table)
```

- Star schema: one fact table and three dimensions.
- `rfm_segments` and `cohort_retention` are pre-aggregated marts produced by the SQL queries
  `06_customer_rfm.sql` and `09_cohort_retention.sql`.
- Use the `Revenue`, `Profit` and `Orders` measures instead of dragging raw columns so the Completed-order
  filter is always applied.
