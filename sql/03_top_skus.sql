-- Top SKUs by revenue. A SKU is a pizza name plus size (the item actually rung up).

SELECT
    sku,
    pizza_name,
    size,
    category,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue) / SUM(quantity), 2) AS avg_selling_price
FROM v_sales
GROUP BY sku, pizza_name, size, category
ORDER BY revenue DESC
LIMIT 10;
