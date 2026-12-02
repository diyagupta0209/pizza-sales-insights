-- Demand by weekday, Monday through Sunday.
-- avg_daily_revenue compares weekdays fairly when the year has a different count of each day.
-- MySQL: DAYNAME(order_date), WEEKDAY(order_date).

SELECT
    weekday_name,
    COUNT(DISTINCT order_date) AS days,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_date), 2) AS avg_daily_revenue,
    ROUND(1.0 * COUNT(DISTINCT order_id) / COUNT(DISTINCT order_date), 1) AS avg_daily_orders
FROM v_sales
GROUP BY weekday_num, weekday_name
ORDER BY CASE weekday_num WHEN 0 THEN 7 ELSE weekday_num END;
