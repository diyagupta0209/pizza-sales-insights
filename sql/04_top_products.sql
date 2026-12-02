-- Top products by revenue, rolled up across sizes.
-- Use this beside 03_top_skus.sql: a high-priced size can lead SKUs while another name leads the menu.

SELECT
    pizza_name,
    category,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_pct
FROM v_sales
GROUP BY pizza_name, category
ORDER BY revenue DESC
LIMIT 10;
