-- Star schema for the retail warehouse (SQLite)
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_customer (
    customer_id    TEXT PRIMARY KEY,
    customer_name  TEXT NOT NULL,
    city           TEXT,
    province       TEXT,
    segment        TEXT,
    signup_date    TEXT
);

CREATE TABLE dim_product (
    product_id     TEXT PRIMARY KEY,
    product_name   TEXT NOT NULL,
    category       TEXT NOT NULL,
    unit_cost      REAL NOT NULL CHECK (unit_cost >= 0),
    list_price     REAL NOT NULL CHECK (list_price > 0)
);

CREATE TABLE dim_date (
    date_key       INTEGER PRIMARY KEY,   -- yyyymmdd
    full_date      TEXT NOT NULL,
    year           INTEGER NOT NULL,
    quarter        INTEGER NOT NULL,
    month          INTEGER NOT NULL,
    month_name     TEXT NOT NULL,
    year_month     TEXT NOT NULL,         -- yyyy-mm
    week_of_year   INTEGER NOT NULL,
    day_of_week    TEXT NOT NULL,
    is_weekend     INTEGER NOT NULL
);

CREATE TABLE fact_sales (
    sales_id         INTEGER PRIMARY KEY,
    order_id         TEXT NOT NULL,
    customer_id      TEXT NOT NULL REFERENCES dim_customer (customer_id),
    product_id       TEXT NOT NULL REFERENCES dim_product (product_id),
    date_key         INTEGER NOT NULL REFERENCES dim_date (date_key),
    order_status     TEXT NOT NULL CHECK (order_status IN ('Completed', 'Cancelled', 'Returned')),
    payment_method   TEXT,
    channel          TEXT,
    quantity         INTEGER NOT NULL CHECK (quantity > 0),
    unit_price       REAL NOT NULL,
    discount_pct     REAL NOT NULL CHECK (discount_pct BETWEEN 0 AND 100),
    gross_revenue    REAL NOT NULL,
    discount_amount  REAL NOT NULL,
    net_revenue      REAL NOT NULL,
    cost             REAL NOT NULL,
    profit           REAL NOT NULL
);

CREATE INDEX idx_fact_customer ON fact_sales (customer_id);
CREATE INDEX idx_fact_product  ON fact_sales (product_id);
CREATE INDEX idx_fact_date     ON fact_sales (date_key);
CREATE INDEX idx_fact_order    ON fact_sales (order_id);
