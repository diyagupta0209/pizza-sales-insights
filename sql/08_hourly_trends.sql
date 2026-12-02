-- Orders, pizzas, and revenue by hour of day.
-- MySQL equivalent of the hour column in v_sales: HOUR(order_time).

SELECT
    order_hour,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS average_order_value,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_pct
FROM v_sales
GROUP BY order_hour
ORDER BY order_hour;
