"""EXTRACT: read the raw source files as text (no type guessing) and validate their columns."""
import logging

import pandas as pd

from .config import Settings

log = logging.getLogger("retail_analytics.extract")

REQUIRED_COLUMNS = {
    "customers": ["customer_id", "customer_name", "city", "province", "segment", "signup_date"],
    "products": ["product_id", "product_name", "category", "unit_cost", "list_price"],
    "orders": ["order_id", "customer_id", "order_date", "order_status", "payment_method", "channel"],
    "order_items": ["order_id", "product_id", "quantity", "unit_price", "discount_pct"],
}


def extract_raw(settings: Settings) -> dict:
    tables = {}
    for name, columns in REQUIRED_COLUMNS.items():
        path = settings.raw_dir / f"raw_{name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Missing raw file: {path}. Run without --no-generate or add the file.")
        df = pd.read_csv(path, dtype=str)
        missing = [c for c in columns if c not in df.columns]
        if missing:
            raise ValueError(f"{path.name} is missing columns: {missing}")
        log.info("Extracted %-12s %6d rows", name, len(df))
        tables[name] = df[columns]
    return tables
