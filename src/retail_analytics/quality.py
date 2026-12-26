"""DATA QUALITY: automated checks that run before data is loaded into the warehouse."""
import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

log = logging.getLogger("retail_analytics.quality")


class DataQualityError(Exception):
    """Raised when a critical data quality check fails."""


@dataclass
class CheckResult:
    name: str
    passed: bool
    severity: str  # "critical" or "warning"
    detail: str


def _check(name, passed, severity, detail):
    return CheckResult(name, bool(passed), severity, detail)


def run_quality_checks(tables: dict, rejected: pd.DataFrame, raw_row_count: int = 0) -> list:
    fact, cust, prod, dates = (tables["fact_sales"], tables["dim_customer"],
                               tables["dim_product"], tables["dim_date"])
    results = [
        _check("fact_sales has rows", len(fact) > 0, "critical", f"{len(fact)} rows"),
        _check("dim_customer.customer_id is unique", cust["customer_id"].is_unique, "critical",
               f"{cust['customer_id'].duplicated().sum()} duplicates"),
        _check("dim_product.product_id is unique", prod["product_id"].is_unique, "critical",
               f"{prod['product_id'].duplicated().sum()} duplicates"),
        _check("fact_sales.sales_id is unique", fact["sales_id"].is_unique, "critical",
               f"{fact['sales_id'].duplicated().sum()} duplicates"),
        _check("fact_sales has no null keys",
               not fact[["order_id", "customer_id", "product_id", "date_key"]].isna().any().any(),
               "critical", "null count in key columns: "
               f"{int(fact[['order_id', 'customer_id', 'product_id', 'date_key']].isna().sum().sum())}"),
        _check("fact_sales.customer_id exists in dim_customer",
               fact["customer_id"].isin(cust["customer_id"]).all(), "critical",
               f"{(~fact['customer_id'].isin(cust['customer_id'])).sum()} orphan rows"),
        _check("fact_sales.product_id exists in dim_product",
               fact["product_id"].isin(prod["product_id"]).all(), "critical",
               f"{(~fact['product_id'].isin(prod['product_id'])).sum()} orphan rows"),
        _check("fact_sales.date_key exists in dim_date",
               fact["date_key"].isin(dates["date_key"]).all(), "critical",
               f"{(~fact['date_key'].isin(dates['date_key'])).sum()} orphan rows"),
        _check("quantity is positive", (fact["quantity"] > 0).all(), "critical",
               f"{(fact['quantity'] <= 0).sum()} rows"),
        _check("net_revenue is not negative", (fact["net_revenue"] >= 0).all(), "critical",
               f"{(fact['net_revenue'] < 0).sum()} rows"),
        _check("discount_pct between 0 and 100", fact["discount_pct"].between(0, 100).all(), "critical",
               f"{(~fact['discount_pct'].between(0, 100)).sum()} rows"),
        _check("net_revenue = gross_revenue - discount_amount",
               ((fact["gross_revenue"] - fact["discount_amount"] - fact["net_revenue"]).abs() < 0.011).all(),
               "critical", "revenue arithmetic"),
        _check("profit = net_revenue - cost",
               ((fact["net_revenue"] - fact["cost"] - fact["profit"]).abs() < 0.011).all(),
               "critical", "profit arithmetic"),
    ]
    reject_rate = (len(rejected) / raw_row_count * 100) if raw_row_count else 0.0
    results.append(_check("rejected rows below 5% of raw rows", reject_rate < 5, "warning",
                          f"{len(rejected)} rejected ({reject_rate:.2f}%)"))
    negative_margin = (fact["profit"] < 0).mean() * 100 if len(fact) else 0
    results.append(_check("lines with negative profit below 10%", negative_margin < 10, "warning",
                          f"{negative_margin:.2f}% of lines"))
    return results


def write_quality_report(results: list, rejected: pd.DataFrame, path: Path) -> None:
    lines = ["# Data Quality Report", "", "| Check | Severity | Result | Detail |", "|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r.name} | {r.severity} | {'PASS' if r.passed else 'FAIL'} | {r.detail} |")
    lines += ["", "## Rejected rows by reason", ""]
    if rejected.empty:
        lines.append("No rows were rejected.")
    else:
        summary = rejected.groupby(["source_table", "reason"]).size().reset_index(name="rows")
        lines += ["| Source table | Reason | Rows |", "|---|---|---|"]
        lines += [f"| {r.source_table} | {r.reason} | {r.rows} |" for r in summary.itertuples()]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def enforce(results: list) -> None:
    failed = [r for r in results if not r.passed and r.severity == "critical"]
    for r in results:
        level = log.info if r.passed else (log.error if r.severity == "critical" else log.warning)
        level("Check %-50s %s (%s)", r.name, "PASS" if r.passed else "FAIL", r.detail)
    if failed:
        raise DataQualityError("Critical data quality checks failed: " + "; ".join(r.name for r in failed))
