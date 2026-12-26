"""TRANSFORM: clean each raw table, reject bad rows with a reason, build the star schema."""
import logging

import pandas as pd

from .constants import CITY_PROVINCE, VALID_STATUSES

log = logging.getLogger("retail_analytics.transform")

REJECT_COLUMNS = ["source_table", "reason", "row_data"]


def _empty_rejects() -> pd.DataFrame:
    return pd.DataFrame(columns=REJECT_COLUMNS)


def _split(df: pd.DataFrame, bad_mask, reason: str, source: str):
    """Return (good_rows, rejected_rows_with_reason). bad_mask is a boolean Series or a function of df."""
    if callable(bad_mask):
        bad_mask = bad_mask(df)
    bad_mask = bad_mask.fillna(True)
    bad = df[bad_mask]
    if bad.empty:
        return df, _empty_rejects()
    rejected = pd.DataFrame({
        "source_table": source,
        "reason": reason,
        "row_data": bad.to_json(orient="records", lines=True, date_format="iso").splitlines(),
    })
    return df[~bad_mask], rejected


def parse_dates(series: pd.Series) -> pd.Series:
    """ISO dates (2025-03-05) first, then day/month/year (05/03/2025)."""
    iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(series.where(iso.isna()), format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)


def _strip_all(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.columns:
        df[col] = df[col].str.strip().replace("", pd.NA)
    return df


def clean_customers(raw: pd.DataFrame):
    df = _strip_all(raw)
    df["city"] = df["city"].str.title()
    df["province"] = df["province"].fillna(df["city"].map(CITY_PROVINCE))
    df["segment"] = df["segment"].str.title()
    df["signup_date"] = parse_dates(df["signup_date"])
    rejects = []
    for mask, reason in [(lambda d: d["customer_id"].isna(), "missing_customer_id"),
                         (lambda d: d["signup_date"].isna(), "invalid_signup_date")]:
        df, rej = _split(df, mask, reason, "customers")
        rejects.append(rej)
    df, rej = _split(df, lambda d: d.duplicated("customer_id", keep="first"), "duplicate_customer_id", "customers")
    rejects.append(rej)
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)


def clean_products(raw: pd.DataFrame):
    df = _strip_all(raw)
    for col in ("unit_cost", "list_price"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    rejects = []
    for mask, reason in [(lambda d: d["product_id"].isna(), "missing_product_id"),
                         (lambda d: ~(d["list_price"] > 0), "invalid_list_price"),
                         (lambda d: d["unit_cost"].isna() | (d["unit_cost"] < 0), "invalid_unit_cost")]:
        df, rej = _split(df, mask, reason, "products")
        rejects.append(rej)
    df, rej = _split(df, lambda d: d.duplicated("product_id", keep="first"), "duplicate_product_id", "products")
    rejects.append(rej)
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)


def clean_orders(raw: pd.DataFrame):
    df = _strip_all(raw)
    df["order_status"] = df["order_status"].str.title()
    df["order_date"] = parse_dates(df["order_date"])
    rejects = []
    for mask, reason in [(lambda d: d["order_id"].isna(), "missing_order_id"),
                         (lambda d: d["customer_id"].isna(), "missing_customer_id"),
                         (lambda d: d["order_date"].isna(), "invalid_order_date"),
                         (lambda d: ~d["order_status"].isin(VALID_STATUSES), "invalid_order_status")]:
        df, rej = _split(df, mask, reason, "orders")
        rejects.append(rej)
    df, rej = _split(df, lambda d: d.duplicated("order_id", keep="first"), "duplicate_order_id", "orders")
    rejects.append(rej)
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)


def clean_order_items(raw: pd.DataFrame):
    df = _strip_all(raw)
    for col in ("quantity", "unit_price", "discount_pct"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["discount_pct"] = df["discount_pct"].fillna(0)
    rejects = []
    df, rej = _split(df, lambda d: d.duplicated(keep="first"), "duplicate_line", "order_items")
    rejects.append(rej)
    for mask, reason in [(lambda d: d["order_id"].isna() | d["product_id"].isna(), "missing_key"),
                         (lambda d: ~(d["quantity"] > 0), "invalid_quantity"),
                         (lambda d: ~(d["unit_price"] > 0), "invalid_unit_price"),
                         (lambda d: ~d["discount_pct"].between(0, 100), "invalid_discount")]:
        df, rej = _split(df, mask, reason, "order_items")
        rejects.append(rej)
    df["quantity"] = df["quantity"].astype(int)
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)


def build_dim_date(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    d = pd.DataFrame({"full_date": pd.date_range(start, end)})
    return pd.DataFrame({
        "date_key": d["full_date"].dt.strftime("%Y%m%d").astype(int),
        "full_date": d["full_date"].dt.strftime("%Y-%m-%d"),
        "year": d["full_date"].dt.year,
        "quarter": d["full_date"].dt.quarter,
        "month": d["full_date"].dt.month,
        "month_name": d["full_date"].dt.month_name(),
        "year_month": d["full_date"].dt.strftime("%Y-%m"),
        "week_of_year": d["full_date"].dt.isocalendar().week.astype(int),
        "day_of_week": d["full_date"].dt.day_name(),
        "is_weekend": (d["full_date"].dt.dayofweek >= 5).astype(int),
    })


def build_star_schema(customers, products, orders, items):
    """Join the clean tables into dim_customer, dim_product, dim_date and fact_sales."""
    rejects = []
    orders, rej = _split(orders, ~orders["customer_id"].isin(customers["customer_id"]),
                         "unknown_customer", "orders")
    rejects.append(rej)
    items, rej = _split(items, ~items["order_id"].isin(orders["order_id"]), "unknown_order", "order_items")
    rejects.append(rej)
    items, rej = _split(items, ~items["product_id"].isin(products["product_id"]),
                        "unknown_product", "order_items")
    rejects.append(rej)

    fact = (items.merge(orders, on="order_id", how="inner")
                 .merge(products[["product_id", "unit_cost"]], on="product_id", how="inner")
                 .sort_values(["order_id", "product_id"]).reset_index(drop=True))
    fact["sales_id"] = fact.index + 1
    fact["date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
    fact["gross_revenue"] = (fact["quantity"] * fact["unit_price"]).round(2)
    fact["discount_amount"] = (fact["gross_revenue"] * fact["discount_pct"] / 100).round(2)
    fact["net_revenue"] = (fact["gross_revenue"] - fact["discount_amount"]).round(2)
    fact["cost"] = (fact["quantity"] * fact["unit_cost"]).round(2)
    fact["profit"] = (fact["net_revenue"] - fact["cost"]).round(2)
    fact = fact[["sales_id", "order_id", "customer_id", "product_id", "date_key", "order_status",
                 "payment_method", "channel", "quantity", "unit_price", "discount_pct",
                 "gross_revenue", "discount_amount", "net_revenue", "cost", "profit"]]

    dim_customer = customers[["customer_id", "customer_name", "city", "province", "segment", "signup_date"]].copy()
    dim_customer["signup_date"] = dim_customer["signup_date"].dt.strftime("%Y-%m-%d")
    dim_product = products[["product_id", "product_name", "category", "unit_cost", "list_price"]].copy()
    if fact.empty:
        dim_date = build_dim_date(pd.Timestamp("2000-01-01"), pd.Timestamp("2000-01-01"))
    else:
        dates = pd.to_datetime(fact["date_key"].astype(str), format="%Y%m%d")
        dim_date = build_dim_date(dates.min(), dates.max())

    tables = {"dim_customer": dim_customer, "dim_product": dim_product, "dim_date": dim_date, "fact_sales": fact}
    return tables, pd.concat(rejects, ignore_index=True)


def transform(raw: dict):
    """Run the whole transformation. Returns (star_schema_tables, rejected_rows)."""
    customers, r1 = clean_customers(raw["customers"])
    products, r2 = clean_products(raw["products"])
    orders, r3 = clean_orders(raw["orders"])
    items, r4 = clean_order_items(raw["order_items"])
    tables, r5 = build_star_schema(customers, products, orders, items)
    rejected = pd.concat([r1, r2, r3, r4, r5], ignore_index=True)
    log.info("Transformed: fact_sales=%d rows, rejected=%d rows", len(tables["fact_sales"]), len(rejected))
    return tables, rejected
