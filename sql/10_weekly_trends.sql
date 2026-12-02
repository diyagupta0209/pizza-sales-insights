-- Revenue by ISO-style week number (SQLite %W, week starts Monday).
-- MySQL: YEARWEEK(order_date, 1) or WEEK(order_date, 1).

SELECT
    week_of_year,
    printf('2015-W%02d', week_of_year) AS week_label,
    MIN(order_date) AS week_start,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue
FROM v_sales
GROUP BY week_of_year
ORDER BY week_of_year;
