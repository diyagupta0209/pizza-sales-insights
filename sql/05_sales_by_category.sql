-- Revenue and volume mix by menu category.

SELECT
    category,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_pct,
    ROUND(100.0 * SUM(quantity) / SUM(SUM(quantity)) OVER (), 2) AS quantity_pct
FROM v_sales
GROUP BY category
ORDER BY revenue DESC;
