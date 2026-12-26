import pytest

from retail_analytics.config import Settings


@pytest.fixture
def small_settings(tmp_path):
    """Small, fast dataset written to a temporary folder."""
    return Settings(root=tmp_path, n_customers=120, n_orders=600, seed=7)
