"""Central configuration: folder layout and generator settings."""
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = PROJECT_ROOT / "sql"


@dataclass
class Settings:
    root: Path = PROJECT_ROOT
    seed: int = 42
    n_customers: int = 1500
    n_orders: int = 12000
    start_date: str = "2025-01-01"
    end_date: str = "2026-06-30"

    @property
    def raw_dir(self) -> Path:
        return self.root / "data" / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.root / "data" / "processed"

    @property
    def warehouse_path(self) -> Path:
        return self.root / "data" / "warehouse" / "retail.db"

    @property
    def marts_dir(self) -> Path:
        return self.root / "data" / "marts"

    @property
    def powerbi_dir(self) -> Path:
        return self.root / "data" / "powerbi"

    @property
    def reports_dir(self) -> Path:
        return self.root / "reports"

    @property
    def figures_dir(self) -> Path:
        return self.root / "reports" / "figures"

    @property
    def logs_dir(self) -> Path:
        return self.root / "logs"

    @property
    def sql_dir(self) -> Path:
        return SQL_DIR

    def ensure_dirs(self) -> None:
        for d in (self.raw_dir, self.processed_dir, self.warehouse_path.parent, self.marts_dir,
                  self.powerbi_dir, self.reports_dir, self.figures_dir, self.logs_dir):
            d.mkdir(parents=True, exist_ok=True)
