"""LOAD: create the SQLite warehouse from sql/schema.sql and load the star schema."""
import logging
import sqlite3

import pandas as pd

from .config import Settings

log = logging.getLogger("retail_analytics.warehouse")

LOAD_ORDER = ["dim_customer", "dim_product", "dim_date", "fact_sales"]


def connect(settings: Settings) -> sqlite3.Connection:
    conn = sqlite3.connect(settings.warehouse_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def load_warehouse(settings: Settings, tables: dict):
    settings.warehouse_path.parent.mkdir(parents=True, exist_ok=True)
    if settings.warehouse_path.exists():
        settings.warehouse_path.unlink()
    conn = connect(settings)
    try:
        conn.executescript((settings.sql_dir / "schema.sql").read_text(encoding="utf-8"))
        for name in LOAD_ORDER:
            tables[name].to_sql(name, conn, if_exists="append", index=False)
            log.info("Loaded %-13s %6d rows", name, len(tables[name]))
        conn.commit()
    finally:
        conn.close()
    return settings.warehouse_path


def read_table(settings: Settings, name: str) -> pd.DataFrame:
    conn = connect(settings)
    try:
        return pd.read_sql_query(f"SELECT * FROM {name}", conn)
    finally:
        conn.close()
