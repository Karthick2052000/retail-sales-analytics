# Architecture

```mermaid
flowchart LR
    A[Raw CSV files<br/>data/raw] --> B[Extract]
    B --> C[Transform<br/>clean + star schema]
    C --> D{Data quality checks}
    D -- critical failure --> X[Pipeline stops]
    D -- pass --> E[(SQLite warehouse<br/>data/warehouse/retail.db)]
    C --> R[Rejected rows<br/>data/processed]
    E --> F[SQL analysis<br/>sql/analysis]
    F --> G[Marts CSV<br/>data/marts]
    F --> H[Charts + insights<br/>reports/]
    E --> I[Power BI CSV export<br/>data/powerbi]
    I --> J[Power BI dashboard]
```

## Layers
| Layer | Folder / module | Responsibility |
|---|---|---|
| Source | `data/raw`, `generate_data.py` | Raw exports (generated with realistic defects) |
| Ingestion | `extract.py` | Read files as text, validate required columns |
| Transformation | `transform.py` | Trim, standardise, parse dates, de-duplicate, reject bad rows with a reason, build star schema |
| Quality | `quality.py` | 15 automated checks; critical failures stop the load |
| Storage | `warehouse.py`, `sql/schema.sql` | SQLite star schema with primary keys, foreign keys, CHECK constraints and indexes |
| Analytics | `sql/analysis/*.sql`, `analysis.py` | 10 SQL queries (window functions, CTEs, NTILE, cohort logic) |
| Presentation | `reporting.py`, `powerbi/` | Charts, insights report, Power BI model |

## Data model (star schema)
```mermaid
erDiagram
    dim_customer ||--o{ fact_sales : places
    dim_product  ||--o{ fact_sales : contains
    dim_date     ||--o{ fact_sales : on
    fact_sales {
        int sales_id PK
        text order_id
        text customer_id FK
        text product_id FK
        int date_key FK
        text order_status
        int quantity
        real net_revenue
        real profit
    }
```

## Design decisions
- **SQLite** keeps the project runnable anywhere with no install. The SQL is standard and ports to PostgreSQL or SQL Server with small changes (date functions).
- **Rejected rows are kept**, not silently dropped, so every record that did not reach the warehouse can be explained.
- **Fact table holds all order statuses** so cancellations and returns can be analysed; revenue queries filter `Completed`.
- **Idempotent runs**: the warehouse is rebuilt on every run and the generator is seeded, so results are reproducible.
