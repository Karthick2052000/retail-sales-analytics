"""Creates realistic RAW source files (with deliberate data-quality problems) so the pipeline
has something real to clean. Replace these files with your own export to analyse real data."""
import logging

import numpy as np
import pandas as pd

from .config import Settings
from .constants import (CATALOG, CHANNELS, CITY_PROVINCE, CITY_WEIGHTS, FIRST_NAMES, LAST_NAMES,
                        PAYMENT_METHODS, SEGMENTS)

log = logging.getLogger("retail_analytics.generate")

MONTH_FACTOR = {1: 0.90, 2: 0.85, 3: 0.95, 4: 1.0, 5: 1.05, 6: 1.05,
                7: 1.0, 8: 1.0, 9: 1.05, 10: 1.10, 11: 1.40, 12: 1.50}


def _products() -> pd.DataFrame:
    rows, n = [], 1
    for category, items in CATALOG.items():
        for name, cost, price in items:
            rows.append({"product_id": f"P{n:03d}", "product_name": name, "category": category,
                         "unit_cost": cost, "list_price": price})
            n += 1
    return pd.DataFrame(rows)


def _customers(rng: np.random.Generator, s: Settings) -> pd.DataFrame:
    cities = list(CITY_PROVINCE)
    city = rng.choice(cities, s.n_customers, p=CITY_WEIGHTS)
    start = pd.Timestamp(s.start_date)
    end = pd.Timestamp(s.end_date)
    existing = rng.random(s.n_customers) < 0.6
    days_before = rng.integers(1, 400, s.n_customers)
    span = (end - start).days
    days_after = rng.integers(0, span, s.n_customers)
    signup = np.where(existing, start - pd.to_timedelta(days_before, unit="D"),
                      start + pd.to_timedelta(days_after, unit="D"))
    return pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, s.n_customers + 1)],
        "customer_name": [f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}" for _ in range(s.n_customers)],
        "city": city,
        "province": [CITY_PROVINCE[c] for c in city],
        "segment": rng.choice(SEGMENTS, s.n_customers, p=[0.6, 0.25, 0.15]),
        "signup_date": pd.to_datetime(signup).strftime("%Y-%m-%d"),
    })


def _orders_and_items(rng, s, customers, products):
    dates = pd.date_range(s.start_date, s.end_date)
    trend = 1 + 0.012 * ((dates.year - dates[0].year) * 12 + dates.month - dates[0].month)
    p = np.array([MONTH_FACTOR[d.month] for d in dates]) * np.asarray(trend)
    p = p / p.sum()
    order_dates = dates[rng.choice(len(dates), s.n_orders, p=p)].sort_values()

    signup = pd.to_datetime(customers["signup_date"]).to_numpy()
    cust_weight = rng.lognormal(0, 0.8, len(customers))
    price_w = 1 / np.sqrt(products["list_price"].to_numpy())
    price_w = price_w / price_w.sum()
    list_price = products["list_price"].to_numpy()

    orders, items = [], []
    for i, d in enumerate(order_dates, start=1):
        oid = f"O{i:06d}"
        probs = cust_weight * (signup <= np.datetime64(d))
        probs = probs / probs.sum()
        cust = customers["customer_id"].iloc[rng.choice(len(customers), p=probs)]
        status = rng.choice(["Completed", "Cancelled", "Returned"], p=[0.90, 0.06, 0.04])
        orders.append((oid, cust, d.strftime("%Y-%m-%d"), status,
                       rng.choice(PAYMENT_METHODS, p=[0.5, 0.3, 0.15, 0.05]),
                       rng.choice(CHANNELS, p=[0.55, 0.30, 0.15])))
        k = rng.choice([1, 2, 3, 4], p=[0.5, 0.3, 0.15, 0.05])
        for idx in rng.choice(len(products), size=k, replace=False, p=price_w):
            price = list_price[idx]
            qty = int(rng.integers(1, 3)) if price >= 200 else int(rng.integers(1, 6))
            items.append((oid, products["product_id"].iloc[idx], qty,
                          round(float(price) * float(rng.uniform(0.97, 1.03)), 2),
                          float(rng.choice([0, 0, 0, 5, 10, 15, 20]))))
    orders_df = pd.DataFrame(orders, columns=["order_id", "customer_id", "order_date", "order_status",
                                              "payment_method", "channel"])
    items_df = pd.DataFrame(items, columns=["order_id", "product_id", "quantity", "unit_price", "discount_pct"])
    return orders_df, items_df


def _dirty_customers(rng, df):
    df = df.copy()
    n = len(df)
    idx = rng.choice(n, int(n * 0.10), replace=False)
    for j, i in enumerate(idx):
        c = df.at[df.index[i], "city"]
        df.at[df.index[i], "city"] = [c.lower(), c.upper(), f"  {c} "][j % 3]
    df.loc[df.index[rng.choice(n, int(n * 0.05), replace=False)], "province"] = np.nan
    return pd.concat([df, df.sample(int(n * 0.01), random_state=1)], ignore_index=True)


def _dirty_orders(rng, df):
    df = df.copy()
    n = len(df)
    idx = rng.choice(n, int(n * 0.08), replace=False)
    for j, i in enumerate(idx):
        s = df.at[df.index[i], "order_status"]
        df.at[df.index[i], "order_status"] = [s.lower(), s.upper(), f" {s} "][j % 3]
    dmy = rng.choice(n, int(n * 0.08), replace=False)
    df.loc[df.index[dmy], "order_date"] = pd.to_datetime(df.loc[df.index[dmy], "order_date"]).dt.strftime("%d/%m/%Y")
    df.loc[df.index[rng.choice(n, max(1, int(n * 0.005)), replace=False)], "customer_id"] = "C99999"
    df.loc[df.index[rng.choice(n, max(1, int(n * 0.003)), replace=False)], "customer_id"] = np.nan
    return pd.concat([df, df.sample(int(n * 0.015), random_state=2)], ignore_index=True)


def _dirty_items(rng, df):
    df = df.copy()
    n = len(df)
    df["quantity"] = df["quantity"].astype(float)
    df.loc[df.index[rng.choice(n, int(n * 0.015), replace=False)], "quantity"] = np.nan
    df.loc[df.index[rng.choice(n, max(1, int(n * 0.004)), replace=False)], "quantity"] = -1
    df.loc[df.index[rng.choice(n, max(1, int(n * 0.004)), replace=False)], "unit_price"] = 0
    df.loc[df.index[rng.choice(n, max(1, int(n * 0.002)), replace=False)], "order_id"] = "O999999"
    return pd.concat([df, df.sample(int(n * 0.01), random_state=3)], ignore_index=True)


def generate_raw_data(settings: Settings) -> dict:
    """Write the four raw CSV files and return their paths."""
    settings.raw_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(settings.seed)
    products = _products()
    customers = _customers(rng, settings)
    orders, items = _orders_and_items(rng, settings, customers, products)

    files = {
        "customers": (_dirty_customers(rng, customers), "raw_customers.csv"),
        "products": (products, "raw_products.csv"),
        "orders": (_dirty_orders(rng, orders), "raw_orders.csv"),
        "order_items": (_dirty_items(rng, items), "raw_order_items.csv"),
    }
    paths = {}
    for name, (df, filename) in files.items():
        path = settings.raw_dir / filename
        df.to_csv(path, index=False)
        paths[name] = path
        log.info("Generated %s (%d rows)", filename, len(df))
    return paths
