"""Export the star schema and key marts as CSV files for Power BI."""
import logging

from .config import Settings

log = logging.getLogger("retail_analytics.powerbi")

MART_EXPORTS = {"06_customer_rfm": "rfm_segments", "09_cohort_retention": "cohort_retention"}


def export_for_powerbi(settings: Settings, tables: dict, marts: dict) -> list:
    settings.powerbi_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, df in tables.items():
        df.to_csv(settings.powerbi_dir / f"{name}.csv", index=False)
        written.append(f"{name}.csv")
    for mart, filename in MART_EXPORTS.items():
        if mart in marts:
            marts[mart].to_csv(settings.powerbi_dir / f"{filename}.csv", index=False)
            written.append(f"{filename}.csv")
    log.info("Power BI files written to %s: %s", settings.powerbi_dir, ", ".join(written))
    return written
