# Insights Summary

_Generated automatically by `retail_analytics.reporting` from the SQL marts._

## Headline KPIs (completed orders)

- Revenue: **$3,014,481** | Profit: **$1,766,992** (58.6% margin)
- Orders: 10,521 | Active customers: 1,362 | Average order value: $286.52

## Findings

1. **Seasonality:** 2025-12 was the strongest month ($274,734); 2025-02 was the weakest ($115,965).
2. **Categories:** Electronics leads on revenue (24.7% of total); Beauty & Health has the best margin (66.0%).
3. **Concentration:** the top 3 products generate 14.3% of revenue.
4. **Regions:** Ontario is the biggest market ($1,385,367, 630 customers).
5. **Customer value:** Champions are 23.4% of customers but 51.1% of revenue; 33.0% of customers are At Risk or Lost.
6. **Discounts:** lines with no discount earn a 61.6% margin versus 51.3% at 20% off, with 2.88 vs 2.91 units per line.
7. **Order health:** 6.2% of orders are cancelled and 4.2% are returned.
8. **Retention:** on average 32.7% of a cohort orders again in the month after the first purchase.

## Recommendations

- Plan inventory and marketing capacity ahead of the peak months.
- Run win-back campaigns for the At Risk and Lost segments (33.0% of customers).
- Limit deep discounts to products where extra volume offsets the margin loss.
- Reduce dependence on the top products by cross-selling from the best sellers.

_Charts (PNG files) are created in `reports/figures/` when you run `python run_pipeline.py`._
