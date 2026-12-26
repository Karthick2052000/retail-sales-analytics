"""Pipeline orchestration:  generate -> extract -> transform -> quality -> load -> analyze -> report."""
import argparse
import logging
import time

from .analysis import run_analysis
from .config import Settings
from .extract import extract_raw
from .generate_data import generate_raw_data
from .logging_config import setup_logging
from .powerbi_export import export_for_powerbi
from .quality import enforce, run_quality_checks, write_quality_report
from .reporting import make_charts, write_insights
from .transform import transform
from .warehouse import load_warehouse

log = logging.getLogger("retail_analytics.pipeline")


def run_pipeline(settings: Settings, generate: bool = True, charts: bool = True) -> dict:
    settings.ensure_dirs()
    t0 = time.time()

    if generate:
        log.info("STAGE 1/7  Generate raw data")
        generate_raw_data(settings)

    log.info("STAGE 2/7  Extract")
    raw = extract_raw(settings)
    raw_rows = sum(len(df) for df in raw.values())

    log.info("STAGE 3/7  Transform")
    tables, rejected = transform(raw)
    rejected.to_csv(settings.processed_dir / "rejected_rows.csv", index=False)

    log.info("STAGE 4/7  Data quality checks")
    results = run_quality_checks(tables, rejected, raw_rows)
    write_quality_report(results, rejected, settings.reports_dir / "data_quality_report.md")
    enforce(results)

    log.info("STAGE 5/7  Load warehouse")
    load_warehouse(settings, tables)

    log.info("STAGE 6/7  SQL analysis")
    marts = run_analysis(settings)
    export_for_powerbi(settings, tables, marts)

    if charts:
        log.info("STAGE 7/7  Charts and insights")
        make_charts(settings, marts)
        write_insights(settings, marts)

    elapsed = time.time() - t0
    log.info("Pipeline finished in %.1f seconds", elapsed)
    return {"tables": tables, "rejected": rejected, "marts": marts, "quality": results, "seconds": elapsed}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Retail sales analytics pipeline")
    parser.add_argument("--no-generate", action="store_true", help="use existing files in data/raw")
    parser.add_argument("--customers", type=int, default=1500)
    parser.add_argument("--orders", type=int, default=12000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    settings = Settings(n_customers=args.customers, n_orders=args.orders, seed=args.seed)
    setup_logging(settings.logs_dir)
    try:
        run_pipeline(settings, generate=not args.no_generate)
    except Exception:
        log.exception("Pipeline failed")
        return 1
    return 0
