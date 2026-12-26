# Retail Sales Analytics - End-to-End Data Analyst Project

An end-to-end analytics project: raw data -> ETL pipeline -> data quality checks -> SQL star-schema warehouse ->
SQL analysis -> charts, insights report and a Power BI dashboard.

**Stack:** Python (pandas, matplotlib), SQL (SQLite: CTEs, window functions, NTILE), Power BI (DAX), pytest, GitHub Actions.

## Business problem
A retailer has messy order exports and no reliable reporting. This project answers: how are revenue and profit
trending, which products and regions drive them, who are the best and at-risk customers, do discounts pay off,
and how many customers come back. See [docs/business_requirements.md](docs/business_requirements.md).

## Results (sample run, 18 months of synthetic data)
| Metric | Value |
|---|---|
| Revenue (completed orders) | about $3.0M |
| Orders / active customers | 10,521 / 1,362 |
| Average order value | $286.52 |
| Raw rows rejected by data cleaning | 3.4% (all explained by reason code) |

Key findings are in [reports/insights.md](reports/insights.md): seasonality, category margins, RFM customer
segments (Champions = 23% of customers and 51% of revenue), discount impact, cancellation/return rates and cohort retention.
Charts are created in `reports/figures/` when you run the pipeline.

## Architecture
```
data/raw  ->  extract  ->  transform  ->  quality checks  ->  SQLite warehouse  ->  SQL analysis  ->  marts / charts / Power BI
```
Details and diagrams: [docs/architecture.md](docs/architecture.md). Column definitions:
[docs/data_dictionary.md](docs/data_dictionary.md).

## Project structure
```
retail-sales-analytics/
|-- README.md
|-- pyproject.toml, requirements*.txt, Makefile, Dockerfile
|-- run_pipeline.py              entry point
|-- src/retail_analytics/
|   |-- config.py, constants.py, logging_config.py
|   |-- generate_data.py         creates raw files with realistic defects
|   |-- extract.py               read + validate raw files
|   |-- transform.py             cleaning, rejects, star schema
|   |-- quality.py               15 automated data quality checks
|   |-- warehouse.py             load into SQLite
|   |-- analysis.py              run SQL files, export marts
|   |-- powerbi_export.py        CSV files for Power BI
|   |-- reporting.py             charts + insights.md
|   `-- pipeline.py              orchestration + CLI
|-- sql/
|   |-- schema.sql               tables, keys, constraints, indexes
|   `-- analysis/                10 analysis queries
|-- tests/                       13 pytest tests (unit + integration)
|-- notebooks/01_eda.ipynb       exploratory analysis
|-- powerbi/                     dashboard guide, DAX measures, data model
|-- docs/                        requirements, architecture, data dictionary
|-- reports/                     insights, data quality report, figures
`-- .github/workflows/ci.yml     lint + tests + pipeline run on every push
```

## How to run
Requires Python 3.10+.
```
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt
python run_pipeline.py             # about 5 seconds
python -m pytest -v                # run the tests
```
Options: `python run_pipeline.py --no-generate` (use your own files in `data/raw`), `--customers 3000 --orders 30000`.

Outputs after a run:
| Folder | Content |
|---|---|
| `data/warehouse/retail.db` | SQLite warehouse (open with DB Browser for SQLite) |
| `data/marts/` | result of each SQL query as CSV |
| `data/powerbi/` | star-schema CSV files for Power BI |
| `data/processed/rejected_rows.csv` | every rejected record with its reason |
| `reports/` | insights, data quality report, charts |
| `logs/pipeline.log` | run log |

## SQL skills demonstrated
| Query | Technique |
|---|---|
| 02_monthly_revenue | CTE, `LAG()` window function, growth % |
| 03_top_products | `RANK()` window function |
| 04_category_performance | subquery for share of total |
| 06_customer_rfm | `NTILE()` scoring, `CASE` segmentation, date arithmetic |
| 08_order_status_rates | conditional aggregation, `UNION ALL` |
| 09_cohort_retention | multi-step CTEs, cohort month index |
| 10_discount_impact | grouping and margin analysis |

## Data quality approach
1. Clean (trim, standardise, parse dates, remove duplicates).
2. Reject invalid rows with a reason code instead of dropping them silently.
3. Run 15 automated checks (unique keys, foreign keys, positive quantities, revenue and profit arithmetic).
4. Stop the pipeline if a critical check fails. See [reports/data_quality_report.md](reports/data_quality_report.md).

## Power BI
Follow [powerbi/README.md](powerbi/README.md) to load `data/powerbi/*.csv`, build relationships, add the DAX
measures and create the five report pages.

## Note on the data
The data is synthetic (generated with a fixed random seed) so the project is reproducible and contains no personal
information. Replace the files in `data/raw` with a real export and run with `--no-generate` to analyse real data.

## Author
Karthick Hariharan - [GitHub](https://github.com/Karthick2052000)
