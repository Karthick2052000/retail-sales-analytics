"""ANALYZE: run every SQL file in sql/analysis against the warehouse and export the results."""
import logging

import pandas as pd

from .config import Settings
from .warehouse import connect

log = logging.getLogger("retail_analytics.analysis")


def run_analysis(settings: Settings) -> dict:
    """Execute sql/analysis/*.sql; save each result to data/marts/<file name>.csv."""
    settings.marts_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    conn = connect(settings)
    try:
        for sql_file in sorted((settings.sql_dir / "analysis").glob("*.sql")):
            df = pd.read_sql_query(sql_file.read_text(encoding="utf-8"), conn)
            df.to_csv(settings.marts_dir / f"{sql_file.stem}.csv", index=False)
            results[sql_file.stem] = df
            log.info("Query %-28s -> %d rows", sql_file.stem, len(df))
    finally:
        conn.close()
    return results
