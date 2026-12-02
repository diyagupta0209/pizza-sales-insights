-- Headline KPIs: revenue, order count, pizzas sold, and average order value.
-- AOV is revenue divided by orders, not the average of line-item prices.

SELECT
    ROUND(SUM(revenue), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_pizzas_sold,
    COUNT(*) AS sales_records,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS average_order_value,
    ROUND(1.0 * SUM(quantity) / COUNT(DISTINCT order_id), 2) AS avg_pizzas_per_order
FROM v_sales;
