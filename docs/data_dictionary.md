# Data Dictionary

## fact_sales (one row per order line)
| Column | Type | Description |
|---|---|---|
| sales_id | integer | Surrogate key |
| order_id | text | Order number |
| customer_id | text | FK to dim_customer |
| product_id | text | FK to dim_product |
| date_key | integer | FK to dim_date (yyyymmdd) |
| order_status | text | Completed, Cancelled or Returned |
| payment_method | text | Credit Card, Debit Card, PayPal, Gift Card |
| channel | text | Online, Mobile App, In-Store |
| quantity | integer | Units on the line (> 0) |
| unit_price | real | Selling price per unit before discount |
| discount_pct | real | Discount percentage (0-100) |
| gross_revenue | real | quantity x unit_price |
| discount_amount | real | gross_revenue x discount_pct / 100 |
| net_revenue | real | gross_revenue - discount_amount |
| cost | real | quantity x product unit cost |
| profit | real | net_revenue - cost |

## dim_customer
| Column | Description |
|---|---|
| customer_id | Primary key |
| customer_name | Full name (synthetic) |
| city, province | Location; province is filled from city when missing |
| segment | Consumer, Corporate or Home Office |
| signup_date | Account creation date |

## dim_product
| Column | Description |
|---|---|
| product_id | Primary key |
| product_name, category | Product description and category |
| unit_cost, list_price | Cost and list price per unit |

## dim_date
| Column | Description |
|---|---|
| date_key | Primary key (yyyymmdd) |
| full_date, year, quarter, month, month_name, year_month | Calendar attributes |
| week_of_year, day_of_week, is_weekend | Calendar attributes |

## Data quality rules applied in the transform step
| Table | Rule | Reason code |
|---|---|---|
| customers | duplicate customer_id | duplicate_customer_id |
| orders | duplicate order_id, missing customer, invalid date or status | duplicate_order_id, missing_customer_id, invalid_order_date, invalid_order_status |
| orders | customer not in customers | unknown_customer |
| order_items | exact duplicate line | duplicate_line |
| order_items | quantity null or <= 0, price <= 0, discount outside 0-100 | invalid_quantity, invalid_unit_price, invalid_discount |
| order_items | order or product not found | unknown_order, unknown_product |

Standardisation: text trimmed, city and status normalised, dates parsed from `YYYY-MM-DD` or `DD/MM/YYYY`.
