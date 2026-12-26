"""Entry point:  python run_pipeline.py [--no-generate] [--customers N] [--orders N]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from retail_analytics.pipeline import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
