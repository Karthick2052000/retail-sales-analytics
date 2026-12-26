import pandas as pd
import pytest

from retail_analytics.quality import DataQualityError, enforce, run_quality_checks
from retail_analytics.transform import build_star_schema


def make_tables():
    customers = pd.DataFrame({"customer_id": ["C1"], "customer_name": ["Ann"], "city": ["Toronto"],
                              "province": ["Ontario"], "segment": ["Consumer"],
                              "signup_date": [pd.Timestamp("2024-01-01")]})
    products = pd.DataFrame({"product_id": ["P1"], "product_name": ["Lamp"], "category": ["Office"],
                             "unit_cost": [4.0], "list_price": [10.0]})
    orders = pd.DataFrame({"order_id": ["O1"], "customer_id": ["C1"], "order_date": [pd.Timestamp("2025-02-01")],
                           "order_status": ["Completed"], "payment_method": ["PayPal"], "channel": ["Online"]})
    items = pd.DataFrame({"order_id": ["O1"], "product_id": ["P1"], "quantity": [2],
                          "unit_price": [10.0], "discount_pct": [0.0]})
    tables, rejected = build_star_schema(customers, products, orders, items)
    return tables, rejected


def failed_names(results):
    return {r.name for r in results if not r.passed}


def test_clean_data_passes_all_checks():
    tables, rejected = make_tables()
    results = run_quality_checks(tables, rejected, raw_row_count=10)
    assert failed_names(results) == set()
    enforce(results)


def test_orphan_foreign_key_is_detected_and_blocks_pipeline():
    tables, rejected = make_tables()
    tables["fact_sales"].loc[0, "customer_id"] = "C404"
    results = run_quality_checks(tables, rejected, raw_row_count=10)
    assert "fact_sales.customer_id exists in dim_customer" in failed_names(results)
    with pytest.raises(DataQualityError):
        enforce(results)


def test_negative_revenue_and_duplicate_keys_are_detected():
    tables, rejected = make_tables()
    tables["fact_sales"].loc[0, "net_revenue"] = -5.0
    tables["dim_customer"] = pd.concat([tables["dim_customer"]] * 2, ignore_index=True)
    failed = failed_names(run_quality_checks(tables, rejected, raw_row_count=10))
    assert "net_revenue is not negative" in failed
    assert "dim_customer.customer_id is unique" in failed


def test_high_reject_rate_is_only_a_warning():
    tables, rejected = make_tables()
    rejected = pd.DataFrame({"source_table": ["orders"] * 5, "reason": ["x"] * 5, "row_data": ["{}"] * 5})
    results = run_quality_checks(tables, rejected, raw_row_count=10)
    warn = [r for r in results if r.name.startswith("rejected rows")][0]
    assert not warn.passed and warn.severity == "warning"
    enforce(results)
