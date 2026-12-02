-- Revenue and volume mix by pizza size.

SELECT
    size,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue) / SUM(quantity), 2) AS avg_selling_price,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_pct,
    ROUND(100.0 * SUM(quantity) / SUM(SUM(quantity)) OVER (), 2) AS quantity_pct
FROM v_sales
GROUP BY size
ORDER BY CASE size
    WHEN 'S' THEN 1
    WHEN 'M' THEN 2
    WHEN 'L' THEN 3
    WHEN 'XL' THEN 4
END;
