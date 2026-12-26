import pandas as pd

from retail_analytics.transform import (build_star_schema, clean_customers, clean_order_items,
                                        clean_orders, parse_dates)


def raw_orders(rows):
    cols = ["order_id", "customer_id", "order_date", "order_status", "payment_method", "channel"]
    return pd.DataFrame(rows, columns=cols, dtype=str)


def raw_items(rows):
    return pd.DataFrame(rows, columns=["order_id", "product_id", "quantity", "unit_price", "discount_pct"],
                        dtype=str)


def test_parse_dates_supports_iso_and_day_first():
    out = parse_dates(pd.Series(["2025-03-05", "25/03/2025", "not a date"]))
    assert out.iloc[0] == pd.Timestamp("2025-03-05")
    assert out.iloc[1] == pd.Timestamp("2025-03-25")
    assert pd.isna(out.iloc[2])


def test_clean_orders_normalises_status_and_removes_duplicates():
    raw = raw_orders([
        ["O1", "C1", "2025-01-01", " completed ", "PayPal", "Online"],
        ["O1", "C1", "2025-01-01", "Completed", "PayPal", "Online"],
        ["O2", "C2", "02/01/2025", "CANCELLED", "PayPal", "Online"],
        ["O3", None, "2025-01-03", "Completed", "PayPal", "Online"],
        ["O4", "C1", "2025-01-04", "Shipped??", "PayPal", "Online"],
    ])
    clean, rejected = clean_orders(raw)
    assert list(clean["order_id"]) == ["O1", "O2"]
    assert list(clean["order_status"]) == ["Completed", "Cancelled"]
    assert clean.loc[1, "order_date"] == pd.Timestamp("2025-01-02")
    assert set(rejected["reason"]) == {"duplicate_order_id", "missing_customer_id", "invalid_order_status"}


def test_clean_order_items_rejects_bad_quantities_and_prices():
    raw = raw_items([
        ["O1", "P1", "2", "10.00", "0"],
        ["O1", "P2", None, "10.00", "0"],
        ["O1", "P3", "-1", "10.00", "0"],
        ["O1", "P4", "1", "0", "0"],
        ["O1", "P5", "1", "5.00", "150"],
        ["O1", "P1", "2", "10.00", "0"],
    ])
    clean, rejected = clean_order_items(raw)
    assert len(clean) == 1
    assert sorted(rejected["reason"]) == sorted([
        "duplicate_line", "invalid_quantity", "invalid_quantity", "invalid_unit_price", "invalid_discount"])


def test_clean_customers_fills_province_and_fixes_city_case():
    raw = pd.DataFrame([["C1", "Ann Lee", "  toronto ", None, "consumer", "2024-05-01"],
                        ["C1", "Ann Lee", "Toronto", "Ontario", "Consumer", "2024-05-01"]],
                       columns=["customer_id", "customer_name", "city", "province", "segment", "signup_date"])
    clean, rejected = clean_customers(raw)
    assert len(clean) == 1
    assert clean.loc[0, "city"] == "Toronto"
    assert clean.loc[0, "province"] == "Ontario"
    assert clean.loc[0, "segment"] == "Consumer"
    assert list(rejected["reason"]) == ["duplicate_customer_id"]


def test_star_schema_revenue_and_profit_math_and_orphans():
    customers = pd.DataFrame({"customer_id": ["C1"], "customer_name": ["Ann"], "city": ["Toronto"],
                              "province": ["Ontario"], "segment": ["Consumer"],
                              "signup_date": [pd.Timestamp("2024-01-01")]})
    products = pd.DataFrame({"product_id": ["P1"], "product_name": ["Lamp"], "category": ["Office"],
                             "unit_cost": [4.0], "list_price": [10.0]})
    orders = pd.DataFrame({"order_id": ["O1", "O2"], "customer_id": ["C1", "C404"],
                           "order_date": [pd.Timestamp("2025-02-01")] * 2,
                           "order_status": ["Completed"] * 2, "payment_method": ["PayPal"] * 2,
                           "channel": ["Online"] * 2})
    items = pd.DataFrame({"order_id": ["O1", "O2", "O9"], "product_id": ["P1"] * 3, "quantity": [3, 1, 1],
                          "unit_price": [10.0, 10.0, 10.0], "discount_pct": [10.0, 0.0, 0.0]})
    tables, rejected = build_star_schema(customers, products, orders, items)
    fact = tables["fact_sales"]
    assert len(fact) == 1
    row = fact.iloc[0]
    assert row["gross_revenue"] == 30.0
    assert row["discount_amount"] == 3.0
    assert row["net_revenue"] == 27.0
    assert row["cost"] == 12.0
    assert row["profit"] == 15.0
    assert row["date_key"] == 20250201
    assert set(rejected["reason"]) == {"unknown_customer", "unknown_order"}
