# DAX Measures

```dax
Revenue = CALCULATE(SUM(fact_sales[net_revenue]), fact_sales[order_status] = "Completed")

Profit = CALCULATE(SUM(fact_sales[profit]), fact_sales[order_status] = "Completed")

Profit Margin % = DIVIDE([Profit], [Revenue])

Orders = CALCULATE(DISTINCTCOUNT(fact_sales[order_id]), fact_sales[order_status] = "Completed")

Avg Order Value = DIVIDE([Revenue], [Orders])

Units Sold = CALCULATE(SUM(fact_sales[quantity]), fact_sales[order_status] = "Completed")

Active Customers = CALCULATE(DISTINCTCOUNT(fact_sales[customer_id]), fact_sales[order_status] = "Completed")

Revenue Previous Month = CALCULATE([Revenue], DATEADD(dim_date[full_date], -1, MONTH))

Revenue MoM % = DIVIDE([Revenue] - [Revenue Previous Month], [Revenue Previous Month])

Revenue YTD = TOTALYTD([Revenue], dim_date[full_date])

Cancel Rate % =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(fact_sales[order_id]), fact_sales[order_status] = "Cancelled"),
    DISTINCTCOUNT(fact_sales[order_id])
)

Return Rate % =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(fact_sales[order_id]), fact_sales[order_status] = "Returned"),
    DISTINCTCOUNT(fact_sales[order_id])
)

Discount Given = SUM(fact_sales[discount_amount])

At Risk Customers =
CALCULATE(DISTINCTCOUNT(rfm_segments[customer_id]), rfm_segments[rfm_segment] IN {"At Risk", "Lost"})
```
