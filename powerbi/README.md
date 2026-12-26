# Power BI Dashboard Guide

Power BI reads the CSV files that the pipeline writes to `data/powerbi/`. Run `python run_pipeline.py` first.

## 1. Load the data
Home -> Get Data -> **Text/CSV**. Load these six files **one by one** (do not use the Folder connector, because
the files have different columns):

`fact_sales.csv`, `dim_customer.csv`, `dim_product.csv`, `dim_date.csv`, `rfm_segments.csv`, `cohort_retention.csv`

In Power Query set the data types: `full_date` and `signup_date` = Date, money columns = Fixed decimal number,
counts = Whole number.

## 2. Build the model
In Model view create these many-to-one relationships (single direction, from dimension to fact):

| From (one) | To (many) |
|---|---|
| dim_customer[customer_id] | fact_sales[customer_id] |
| dim_product[product_id] | fact_sales[product_id] |
| dim_date[date_key] | fact_sales[date_key] |
| dim_customer[customer_id] | rfm_segments[customer_id] |

Mark `dim_date` as the date table (Table tools -> Mark as date table -> `full_date`).

## 3. Measures
Copy the measures from [dax_measures.md](dax_measures.md) into a table called `_Measures`.

## 4. Report pages
| Page | Visuals |
|---|---|
| Executive Summary | Cards: Revenue, Profit, Margin %, Orders, AOV. Line chart: revenue and profit by `dim_date[year_month]`. Slicers: year, category, province |
| Products and Categories | Bar chart: revenue by category. Top 10 products (Top N filter). Scatter: revenue vs margin % per product |
| Customers | Donut: customers by `rfm_segments[rfm_segment]`. Table: top customers. Card: At Risk customers. Bar: revenue per segment |
| Retention | Matrix: `cohort_retention[cohort_month]` (rows) x `month_index` (columns), values = retention_pct, colour scale |
| Operations | Cancel rate % and return rate % by channel, stacked bar of order status |

## 5. Refresh
After re-running the pipeline click **Home -> Refresh**. Keep the `.pbix` file in the `powerbi/` folder and add
screenshots to `docs/images/` for the repository README.
