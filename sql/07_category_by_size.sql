-- Category x size revenue. This is the source for the stacked / grouped Tableau view.

SELECT
    category,
    size,
    SUM(quantity) AS pizzas_sold,
    ROUND(SUM(revenue), 2) AS revenue
FROM v_sales
GROUP BY category, size
ORDER BY category,
    CASE size
        WHEN 'S' THEN 1
        WHEN 'M' THEN 2
        WHEN 'L' THEN 3
        WHEN 'XL' THEN 4
    END;
