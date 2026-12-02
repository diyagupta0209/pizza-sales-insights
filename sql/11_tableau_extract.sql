-- Flat extract for Tableau. Connect the exported CSV, or run this view live against the database.
-- One row per sales record (order line).

SELECT
    order_id,
    order_date,
    order_time,
    order_hour,
    weekday_num,
    weekday_name,
    week_of_year,
    year_month,
    order_details_id,
    pizza_id,
    pizza_name,
    sku,
    category,
    size,
    quantity,
    unit_price,
    revenue
FROM v_sales
ORDER BY order_date, order_time, order_details_id;
