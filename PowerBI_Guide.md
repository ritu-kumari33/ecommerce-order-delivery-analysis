# Power BI Dashboard Guide (about 45-60 minutes)

Data file to load: `data/orders_enriched.csv` (one flat table, 12,000 rows).
Power BI Desktop is free (Windows). You build the dashboard yourself so you can explain every visual in interviews.

## 1. Load and prepare data
1. Home > Get Data > Text/CSV > select `orders_enriched.csv` > **Transform Data**.
2. In Power Query set types: `order_date`, `promised_delivery_date`, `actual_delivery_date` = **Date**; `order_value_inr` = Whole number; `delivery_days`, `delay_days`, `is_late`, `return_flag`, `review_score` = Decimal/Whole number.
3. Rename the query to `orders`. Close & Apply.
4. Add two calculated columns (Table tools > New column):
   - `Month Name = FORMAT(orders[order_date], "MMM")`
   - Select `Month Name` > Column tools > **Sort by column** > `order_month`.

## 2. DAX measures (Table tools > New measure)
```DAX
Total Orders = COUNTROWS(orders)
Delivered Orders = CALCULATE([Total Orders], orders[order_status] = "Delivered")
Cancelled Orders = CALCULATE([Total Orders], orders[order_status] = "Cancelled")
Order Completion Rate = DIVIDE([Delivered Orders], [Total Orders])
Cancellation Rate = DIVIDE([Cancelled Orders], [Total Orders])
Avg Delivery Days = AVERAGE(orders[delivery_days])
Late Orders = CALCULATE(COUNTROWS(orders), orders[is_late] = 1)
Late Delivery % = DIVIDE([Late Orders], [Delivered Orders])
Avg Delay (Late Orders) = CALCULATE(AVERAGE(orders[delay_days]), orders[is_late] = 1)
Return Rate = DIVIDE(SUM(orders[return_flag]), [Delivered Orders])
Avg Review Score = AVERAGE(orders[review_score])
Delivered Value = CALCULATE(SUM(orders[order_value_inr]), orders[order_status] = "Delivered")
```
Format the `%` measures as Percentage (1 decimal) and days/review as Decimal (2).

**Check:** your cards must match the Excel `KPI_Summary` sheet: 12,000 orders, 93.65% completion, 20.55% late, 9.15% return, 4.81 days, 3.91 review.

## 3. Page 1 - "Delivery Overview"
| Visual | Fields |
|---|---|
| 4 Cards (top row) | Order Completion Rate, Avg Delivery Days, Late Delivery %, Return Rate |
| Line + column chart | X: `Month Name`; Columns: Total Orders; Line: Late Delivery % |
| Clustered bar | Axis: `region`; Values: Late Delivery % (sort descending) |
| Clustered column | Axis: `courier_partner`; Values: Late Delivery % |
| Filled map or bar | `state` vs Late Delivery % (top 10 filter) |
| Slicers | `region`, `product_category`, `payment_method`, `city_tier` |

## 4. Page 2 - "Cancellations, Returns & Experience"
| Visual | Fields |
|---|---|
| Clustered column | `product_category` vs Return Rate |
| Bar | `return_reason` vs count of `order_id` (filter: return_flag = 1) |
| Column | `payment_method` vs Cancellation Rate |
| Clustered column | `is_late` (0/1) vs Avg Review Score (rename to On-time/Late with a column `Delivery Status = IF(orders[is_late]=1,"Late","On-time")`) |
| Cards | Cancellation Rate, Avg Review Score, Avg Delay (Late Orders) |

## 5. Finishing touches
- Title text box on each page; one consistent colour theme (View > Themes).
- Turn on **Sync slicers** (View > Sync slicers) so filters apply to both pages.
- Add a text box with 3 insights (copy from the workbook's `Insights` sheet).
- Save as `Ecommerce_Delivery_Dashboard.pbix`, take screenshots, and add them to your GitHub README.
