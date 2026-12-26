# Business Requirements

## Context
A Canadian online and in-store retailer sells five product categories across ten cities. Management has raw
order exports but no reliable reporting. This project builds a repeatable analytics pipeline and a Power BI
dashboard to answer their questions.

## Stakeholders
| Stakeholder | Interest |
|---|---|
| Head of Sales | Revenue trends, regional and channel performance |
| Merchandising Manager | Best and worst products and categories, discount effectiveness |
| Marketing Manager | Customer segments, retention, win-back targets |
| Operations Manager | Cancellation and return rates |

## Business questions
1. How are revenue, profit and orders trending month over month?
2. Which categories and products drive revenue and margin?
3. Which provinces and channels perform best?
4. Who are the most valuable customers and which customers are at risk of leaving?
5. Do discounts increase volume enough to justify the margin loss?
6. How many customers come back after their first purchase?
7. How large are the cancellation and return rates?

## KPI definitions
| KPI | Definition |
|---|---|
| Net revenue | quantity x unit price - discount amount, completed orders only |
| Profit | net revenue - (quantity x unit cost) |
| Profit margin % | profit / net revenue |
| Average order value | net revenue / distinct completed orders |
| Active customers | distinct customers with at least one completed order |
| Cancel / return rate | cancelled (or returned) orders / all orders |
| Retention % | customers of a cohort who order in month N / customers in the cohort |

## Out of scope
Real-time dashboards, forecasting models, and personally identifiable customer data (the data set is synthetic).
