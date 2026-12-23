-- =====================================================================
-- E-commerce Order & Delivery Experience Analysis  |  SQLite syntax
-- Tables: orders, customers   (data/ecommerce.db)
-- Note: dates are stored as 'YYYY-MM-DD' text. Use julianday() for date math.
-- =====================================================================

-- Q1. Overall KPIs ----------------------------------------------------
SELECT
  COUNT(*)                                                         AS total_orders,
  SUM(order_status = 'Delivered')                                  AS delivered_orders,
  SUM(order_status = 'Cancelled')                                  AS cancelled_orders,
  ROUND(100.0 * SUM(order_status = 'Delivered') / COUNT(*), 2)     AS order_completion_rate_pct,
  ROUND(100.0 * SUM(order_status = 'Cancelled') / COUNT(*), 2)     AS cancellation_rate_pct,
  ROUND(AVG(julianday(actual_delivery_date) - julianday(order_date)), 2) AS avg_delivery_days,
  ROUND(100.0 * SUM(actual_delivery_date > promised_delivery_date)
        / SUM(order_status = 'Delivered'), 2)                      AS late_delivery_pct,
  ROUND(100.0 * SUM(return_flag) / SUM(order_status = 'Delivered'), 2) AS return_rate_pct,
  ROUND(AVG(review_score), 2)                                      AS avg_review_score
FROM orders;

-- Q2. Monthly trend ---------------------------------------------------
SELECT
  substr(order_date, 1, 7)                                          AS order_month,
  COUNT(*)                                                          AS orders,
  ROUND(100.0 * SUM(order_status = 'Cancelled') / COUNT(*), 2)      AS cancel_pct,
  ROUND(AVG(julianday(actual_delivery_date) - julianday(order_date)), 2) AS avg_delivery_days,
  ROUND(100.0 * SUM(actual_delivery_date > promised_delivery_date)
        / SUM(order_status = 'Delivered'), 2)                       AS late_pct,
  ROUND(100.0 * SUM(return_flag) / SUM(order_status = 'Delivered'), 2) AS return_pct
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- Q3. Region-wise delivery performance (join with customers) ---------
SELECT
  c.region,
  COUNT(*)                                                          AS orders,
  ROUND(AVG(julianday(o.actual_delivery_date) - julianday(o.order_date)), 2) AS avg_delivery_days,
  ROUND(100.0 * SUM(o.actual_delivery_date > o.promised_delivery_date)
        / SUM(o.order_status = 'Delivered'), 2)                     AS late_pct,
  ROUND(100.0 * SUM(o.order_status = 'Cancelled') / COUNT(*), 2)    AS cancel_pct,
  ROUND(100.0 * SUM(o.return_flag) / SUM(o.order_status = 'Delivered'), 2) AS return_pct
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.region
ORDER BY late_pct DESC;

-- Q4. Top 5 states by late-delivery % (min 200 orders) using RANK() --
WITH state_perf AS (
  SELECT c.state,
         COUNT(*) AS orders,
         100.0 * SUM(o.actual_delivery_date > o.promised_delivery_date)
               / SUM(o.order_status = 'Delivered') AS late_pct
  FROM orders o JOIN customers c ON o.customer_id = c.customer_id
  GROUP BY c.state
  HAVING COUNT(*) >= 200
)
SELECT state, orders, ROUND(late_pct, 2) AS late_pct,
       RANK() OVER (ORDER BY late_pct DESC) AS late_rank
FROM state_perf
ORDER BY late_rank
LIMIT 5;

-- Q5. Courier partner performance ------------------------------------
SELECT
  courier_partner,
  COUNT(*)                                                          AS orders,
  ROUND(AVG(julianday(actual_delivery_date) - julianday(order_date)), 2) AS avg_delivery_days,
  ROUND(100.0 * SUM(actual_delivery_date > promised_delivery_date)
        / SUM(order_status = 'Delivered'), 2)                       AS late_pct,
  ROUND(AVG(review_score), 2)                                       AS avg_review
FROM orders
GROUP BY courier_partner
ORDER BY late_pct DESC;

-- Q6. Returns by category (delivered orders only) --------------------
SELECT
  product_category,
  SUM(order_status = 'Delivered')                                   AS delivered,
  SUM(return_flag)                                                  AS returned,
  ROUND(100.0 * SUM(return_flag) / SUM(order_status = 'Delivered'), 2) AS return_rate_pct
FROM orders
GROUP BY product_category
ORDER BY return_rate_pct DESC;

-- Q7. Top return reasons ---------------------------------------------
SELECT return_reason, COUNT(*) AS returns,
       ROUND(100.0 * COUNT(*) / (SELECT SUM(return_flag) FROM orders), 2) AS share_pct
FROM orders
WHERE return_flag = 1
GROUP BY return_reason
ORDER BY returns DESC;

-- Q8. Cancellation rate by payment method ----------------------------
SELECT payment_method,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(order_status = 'Cancelled') / COUNT(*), 2) AS cancel_pct
FROM orders
GROUP BY payment_method
ORDER BY cancel_pct DESC;

-- Q9. Does late delivery hurt customer experience? -------------------
SELECT
  CASE WHEN actual_delivery_date > promised_delivery_date THEN 'Late' ELSE 'On-time' END AS delivery_status,
  COUNT(*)                                  AS delivered_orders,
  ROUND(AVG(review_score), 2)               AS avg_review_score,
  ROUND(100.0 * SUM(return_flag) / COUNT(*), 2) AS return_rate_pct
FROM orders
WHERE order_status = 'Delivered'
GROUP BY delivery_status;

-- Q10. Festive season (Oct-Dec) vs rest of year ----------------------
SELECT
  CASE WHEN CAST(substr(order_date, 6, 2) AS INT) >= 10 THEN 'Festive (Oct-Dec)' ELSE 'Jan-Sep' END AS period,
  COUNT(*) AS orders,
  ROUND(100.0 * SUM(actual_delivery_date > promised_delivery_date)
        / SUM(order_status = 'Delivered'), 2) AS late_pct
FROM orders
GROUP BY period;
