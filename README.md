# E-commerce Order & Delivery Experience Analysis

**Tools:** SQL (SQLite) | Excel | Power BI
**Data:** SIMULATED - 12,000 orders, 3,500 customers, 17 Indian states, Jan-Dec 2025 (`generate_data.py`, fixed seed). Courier names are fictional.
When asked in interviews, say it is a simulated dataset built to mirror real e-commerce patterns (festive peaks, regional delays, COD cancellations, category-wise returns).

## Objective
Analyse order fulfilment, delivery delays, cancellations and returns; find delivery bottlenecks; recommend data-driven improvements.

## Files
| File | Purpose |
|---|---|
| `Ecommerce_Order_Delivery_Analysis.xlsx` | Excel analysis: 48k live formulas, 9 sheets, 6 charts |
| `sql/analysis.sql` | 10 SQL queries (joins, CASE, window function RANK, CTE) |
| `data/orders.csv`, `data/customers.csv`, `data/ecommerce.db` | Raw tables for SQL practice |
| `data/orders_enriched.csv` | Flat file for Power BI |
| `PowerBI_Guide.md` | Step-by-step dashboard build with DAX measures |
| `generate_data.py`, `build_workbook.py` | Reproducible data and workbook scripts |

## Key results (from the data)
- 12,000 orders; **93.65% completion**, 6.35% cancellation, **4.81 days** average delivery time.
- **20.55% of deliveries were late**; late orders averaged 2.5 days beyond the promise.
- **Northeast** is worst at 42.8% late (avg 8.9 days) vs West at 15.4%; Tier-3 cities 26.3% vs Tier-1 16.9%.
- Weakest courier (QuickMove) is **26.8% late** vs 15.4% for the best (SwiftLine).
- Festive season (Oct-Dec) late rate **26.5% vs 17.4%** in Jan-Sep.
- Late orders average a **2.91 review vs 4.17** for on-time orders; return rate 11.5% vs 8.5%.
- **COD cancellations 11.3%** vs about 4.4% for UPI/Card.
- **Fashion (15.7%) and Footwear (15.1%)** have the highest return rates; size/fit is the top reason (27% of returns).

## Recommendations
1. Re-allocate volume from the weakest courier and add a backup carrier for Northeast and East.
2. Use realistic promised dates for Tier-3 and high-delay regions; send proactive delay alerts.
3. Add festive-season capacity early (extra carriers, earlier cut-offs).
4. Cut COD cancellations with order confirmation and small prepaid incentives.
5. Improve size guides and product images for Fashion and Footwear.

## Interview questions to prepare
- How did you define "late delivery" and "return rate"? (late = actual > promised, delivered orders; return rate = returned / delivered)
- Why is the return-rate denominator delivered orders, not total orders?
- Walk me through your window-function query (Q4: RANK over late % by state).
- Why does AVERAGE ignore blanks, and how many orders have reviews? (about 65%)
- How would the analysis change with real data (missing values, duplicates, timezone/date issues)?
