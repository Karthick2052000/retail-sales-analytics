"""REPORT: charts and an auto-generated insights summary from the SQL results."""
import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .config import Settings  # noqa: E402

log = logging.getLogger("retail_analytics.reporting")
BLUE, GREEN, ORANGE = "#1f77b4", "#2ca02c", "#ff7f0e"


def _save(fig, settings: Settings, name: str) -> str:
    settings.figures_dir.mkdir(parents=True, exist_ok=True)
    path = settings.figures_dir / name
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return name


def make_charts(settings: Settings, marts: dict) -> list:
    charts = []
    m = marts["02_monthly_revenue"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(m["year_month"], m["revenue"], marker="o", color=BLUE, label="Revenue")
    ax.plot(m["year_month"], m["profit"], marker="o", color=GREEN, label="Profit")
    ax.set_title("Monthly revenue and profit")
    ax.set_ylabel("CAD")
    ax.tick_params(axis="x", rotation=60)
    ax.legend()
    ax.grid(alpha=0.3)
    charts.append(_save(fig, settings, "monthly_revenue.png"))

    c = marts["04_category_performance"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(c["category"], c["revenue"], color=BLUE, label="Revenue")
    ax.bar(c["category"], c["profit"], color=GREEN, label="Profit")
    ax.set_title("Revenue and profit by category")
    ax.tick_params(axis="x", rotation=20)
    ax.legend()
    charts.append(_save(fig, settings, "category_performance.png"))

    t = marts["03_top_products"].sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(t["product_name"], t["revenue"], color=ORANGE)
    ax.set_title("Top 10 products by revenue")
    charts.append(_save(fig, settings, "top_products.png"))

    r = marts["05_regional_performance"].sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(r["province"], r["revenue"], color=BLUE)
    ax.set_title("Revenue by province")
    charts.append(_save(fig, settings, "regional_revenue.png"))

    seg = marts["06_customer_rfm"]["rfm_segment"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(seg.index, seg.values, color=GREEN)
    ax.set_title("Customers by RFM segment")
    ax.tick_params(axis="x", rotation=25)
    charts.append(_save(fig, settings, "rfm_segments.png"))

    coh = marts["09_cohort_retention"]
    if not coh.empty:
        pivot = coh.pivot(index="cohort_month", columns="month_index", values="retention_pct")
        fig, ax = plt.subplots(figsize=(9, 5.5))
        im = ax.imshow(pivot.to_numpy(dtype=float), aspect="auto", cmap="Blues", vmin=0, vmax=60)
        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels(pivot.columns)
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels(pivot.index)
        ax.set_xlabel("Months since first purchase")
        ax.set_title("Cohort retention (% of customers still ordering)")
        fig.colorbar(im, ax=ax)
        charts.append(_save(fig, settings, "cohort_retention.png"))
    log.info("Saved %d charts to %s", len(charts), settings.figures_dir)
    return charts


def write_insights(settings: Settings, marts: dict) -> str:
    k = marts["01_kpi_summary"].iloc[0]
    month = marts["02_monthly_revenue"]
    cat = marts["04_category_performance"]
    prod = marts["03_top_products"]
    reg = marts["05_regional_performance"]
    rfm = marts["06_customer_rfm"]
    disc = marts["10_discount_impact"]
    status = marts["08_order_status_rates"]
    coh = marts["09_cohort_retention"]

    best = month.loc[month["revenue"].idxmax()]
    worst = month.loc[month["revenue"].idxmin()]
    top_cat = cat.iloc[0]
    margin_cat = cat.loc[cat["margin_pct"].idxmax()]
    top3_share = prod.head(3)["revenue"].sum() / k["total_revenue"] * 100
    top_reg = reg.iloc[0]
    seg_counts = rfm["rfm_segment"].value_counts(normalize=True) * 100
    seg_rev = rfm.groupby("rfm_segment")["monetary"].sum() / rfm["monetary"].sum() * 100
    at_risk_pct = seg_counts.get("At Risk", 0) + seg_counts.get("Lost", 0)
    champ_rev = seg_rev.get("Champions", 0)
    d0 = disc[disc["discount_pct"] == 0].iloc[0]
    d_hi = disc.iloc[-1]
    allrate = status[status["channel"] == "All channels"].iloc[0]
    m1 = coh[coh["month_index"] == 1]["retention_pct"].mean() if not coh.empty else float("nan")

    lines = [
        "# Insights Summary",
        "",
        "_Generated automatically by `retail_analytics.reporting` from the SQL marts._",
        "",
        "## Headline KPIs (completed orders)",
        "",
        f"- Revenue: **${k['total_revenue']:,.0f}** | Profit: **${k['total_profit']:,.0f}** "
        f"({k['profit_margin_pct']:.1f}% margin)",
        f"- Orders: {int(k['total_orders']):,} | Active customers: {int(k['active_customers']):,} | "
        f"Average order value: ${k['avg_order_value']:,.2f}",
        "",
        "## Findings",
        "",
        f"1. **Seasonality:** {best['year_month']} was the strongest month (${best['revenue']:,.0f}); "
        f"{worst['year_month']} was the weakest (${worst['revenue']:,.0f}).",
        f"2. **Categories:** {top_cat['category']} leads on revenue ({top_cat['revenue_share_pct']:.1f}% of total); "
        f"{margin_cat['category']} has the best margin ({margin_cat['margin_pct']:.1f}%).",
        f"3. **Concentration:** the top 3 products generate {top3_share:.1f}% of revenue.",
        f"4. **Regions:** {top_reg['province']} is the biggest market (${top_reg['revenue']:,.0f}, "
        f"{int(top_reg['customers']):,} customers).",
        f"5. **Customer value:** Champions are {seg_counts.get('Champions', 0):.1f}% of customers but "
        f"{champ_rev:.1f}% of revenue; {at_risk_pct:.1f}% of customers are At Risk or Lost.",
        f"6. **Discounts:** lines with no discount earn a {d0['margin_pct']:.1f}% margin versus "
        f"{d_hi['margin_pct']:.1f}% at {d_hi['discount_pct']:.0f}% off, with "
        f"{d_hi['avg_units_per_line']:.2f} vs {d0['avg_units_per_line']:.2f} units per line.",
        f"7. **Order health:** {allrate['cancel_rate_pct']:.1f}% of orders are cancelled and "
        f"{allrate['return_rate_pct']:.1f}% are returned.",
        f"8. **Retention:** on average {m1:.1f}% of a cohort orders again in the month after the first purchase.",
        "",
        "## Recommendations",
        "",
        "- Plan inventory and marketing capacity ahead of the peak months.",
        f"- Run win-back campaigns for the At Risk and Lost segments ({at_risk_pct:.1f}% of customers).",
        "- Limit deep discounts to products where extra volume offsets the margin loss.",
        "- Reduce dependence on the top products by cross-selling from the best sellers.",
        "",
        "## Charts",
        "",
        "![Monthly revenue](figures/monthly_revenue.png)",
        "![Category performance](figures/category_performance.png)",
        "![Top products](figures/top_products.png)",
        "![Regional revenue](figures/regional_revenue.png)",
        "![RFM segments](figures/rfm_segments.png)",
        "![Cohort retention](figures/cohort_retention.png)",
        "",
    ]
    path = settings.reports_dir / "insights.md"
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    log.info("Wrote %s", path)
    return str(path)
