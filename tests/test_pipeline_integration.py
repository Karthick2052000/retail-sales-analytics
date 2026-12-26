import sqlite3

import pandas as pd

from retail_analytics.generate_data import generate_raw_data
from retail_analytics.pipeline import run_pipeline


def test_generator_is_reproducible(small_settings, tmp_path):
    generate_raw_data(small_settings)
    first = (small_settings.raw_dir / "raw_orders.csv").read_text()
    generate_raw_data(small_settings)
    assert first == (small_settings.raw_dir / "raw_orders.csv").read_text()


def test_pipeline_end_to_end(small_settings):
    result = run_pipeline(small_settings, generate=True, charts=True)
    marts = result["marts"]
    assert all(r.passed for r in result["quality"] if r.severity == "critical")
    assert len(marts) == 10 and all(len(df) > 0 for df in marts.values())

    # KPI from SQL must match the same calculation done in pandas
    fact = result["tables"]["fact_sales"]
    expected = fact.loc[fact["order_status"] == "Completed", "net_revenue"].sum()
    assert abs(marts["01_kpi_summary"].loc[0, "total_revenue"] - round(expected, 2)) < 0.05

    # RFM scores stay between 1 and 5 and every customer gets one segment
    rfm = marts["06_customer_rfm"]
    for col in ("r_score", "f_score", "m_score"):
        assert rfm[col].between(1, 5).all()
    assert rfm["rfm_segment"].notna().all()
    assert rfm["customer_id"].is_unique

    # Output files exist
    assert (small_settings.reports_dir / "insights.md").exists()
    assert (small_settings.reports_dir / "data_quality_report.md").exists()
    assert (small_settings.powerbi_dir / "fact_sales.csv").exists()
    assert (small_settings.figures_dir / "monthly_revenue.png").exists()


def test_warehouse_enforces_foreign_keys(small_settings):
    run_pipeline(small_settings, generate=True, charts=False)
    conn = sqlite3.connect(small_settings.warehouse_path)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.execute("INSERT INTO fact_sales VALUES (999999,'O1','NOPE','P001',20250101,'Completed',"
                     "'PayPal','Online',1,10,0,10,0,10,5,5)")
        raised = False
    except sqlite3.IntegrityError:
        raised = True
    finally:
        conn.close()
    assert raised


def test_monthly_growth_is_computed(small_settings):
    result = run_pipeline(small_settings, generate=True, charts=False)
    monthly = result["marts"]["02_monthly_revenue"]
    assert pd.isna(monthly.loc[0, "mom_growth_pct"])
    assert monthly["mom_growth_pct"].iloc[1:].notna().all()
