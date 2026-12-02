-- Domino's Pizza Sales Insights
-- Synthetic 2015 POS model (not company data). Grain: one row per pizza line on an order.
-- SQLite types. For MySQL, use DECIMAL(10, 2) for price and revenue and CONCAT() instead of ||.

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS v_sales;
DROP TABLE IF EXISTS order_details;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS pizzas;
DROP TABLE IF EXISTS pizza_types;

CREATE TABLE pizza_types (
    pizza_type_id TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,
    ingredients   TEXT NOT NULL
);

CREATE TABLE pizzas (
    pizza_id      TEXT PRIMARY KEY,
    pizza_type_id TEXT NOT NULL REFERENCES pizza_types (pizza_type_id),
    size          TEXT NOT NULL CHECK (size IN ('S', 'M', 'L', 'XL')),
    price         REAL NOT NULL CHECK (price > 0)
);

CREATE TABLE orders (
    order_id   INTEGER PRIMARY KEY,
    order_date TEXT NOT NULL,
    order_time TEXT NOT NULL
);

CREATE TABLE order_details (
    order_details_id INTEGER PRIMARY KEY,
    order_id         INTEGER NOT NULL REFERENCES orders (order_id),
    pizza_id         TEXT NOT NULL REFERENCES pizzas (pizza_id),
    quantity         INTEGER NOT NULL CHECK (quantity > 0)
);

CREATE INDEX idx_order_details_order_id ON order_details (order_id);
CREATE INDEX idx_order_details_pizza_id ON order_details (pizza_id);
CREATE INDEX idx_pizzas_type_id ON pizzas (pizza_type_id);
CREATE INDEX idx_orders_date ON orders (order_date);

-- Analysis grain used by every KPI query and by the Tableau extract.
CREATE VIEW v_sales AS
SELECT
    o.order_id,
    o.order_date,
    o.order_time,
    CAST(strftime('%H', o.order_time) AS INTEGER) AS order_hour,
    CAST(strftime('%w', o.order_date) AS INTEGER) AS weekday_num,
    CASE strftime('%w', o.order_date)
        WHEN '0' THEN 'Sunday'
        WHEN '1' THEN 'Monday'
        WHEN '2' THEN 'Tuesday'
        WHEN '3' THEN 'Wednesday'
        WHEN '4' THEN 'Thursday'
        WHEN '5' THEN 'Friday'
        WHEN '6' THEN 'Saturday'
    END AS weekday_name,
    CAST(strftime('%W', o.order_date) AS INTEGER) AS week_of_year,
    strftime('%Y-%m', o.order_date) AS year_month,
    od.order_details_id,
    od.pizza_id,
    pt.name AS pizza_name,
    pt.name || ' (' || p.size || ')' AS sku,
    pt.category,
    p.size,
    od.quantity,
    p.price AS unit_price,
    ROUND(od.quantity * p.price, 2) AS revenue
FROM orders AS o
JOIN order_details AS od ON od.order_id = o.order_id
JOIN pizzas AS p ON p.pizza_id = od.pizza_id
JOIN pizza_types AS pt ON pt.pizza_type_id = p.pizza_type_id;
