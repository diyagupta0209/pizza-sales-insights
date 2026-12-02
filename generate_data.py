"""Build a reproducible pizza POS database with 50,000+ sales records."""

from __future__ import annotations

import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

SEED = 42
N_ORDERS = 19000
YEAR = 2015

# id, name, category, ingredients, medium price, volume weight, sizes
MENU = [
    ("pepperoni", "Pepperoni", "Classic", "Tomato sauce, mozzarella, pepperoni", 13.75, 14, "SMLX"),
    ("cheese", "Cheese", "Classic", "Tomato sauce, mozzarella", 11.50, 11, "SML"),
    ("hawaiian", "Hawaiian", "Classic", "Tomato sauce, mozzarella, ham, pineapple", 14.25, 7, "SML"),
    ("deluxe", "Deluxe", "Classic", "Tomato sauce, mozzarella, pepperoni, sausage, peppers, onion", 15.50, 9, "SMLX"),
    ("margherita", "Margherita", "Classic", "Tomato sauce, fresh mozzarella, basil", 13.25, 5, "SML"),
    ("meatball", "Meatball", "Classic", "Tomato sauce, mozzarella, meatballs, parmesan", 15.00, 4, "SML"),
    ("bbq_chicken", "BBQ Chicken", "Chicken", "BBQ sauce, mozzarella, grilled chicken, red onion", 16.75, 8, "SML"),
    ("buffalo_chicken", "Buffalo Chicken", "Chicken", "Buffalo sauce, mozzarella, chicken, ranch drizzle", 16.50, 6, "SML"),
    ("chicken_bacon", "Chicken Bacon Ranch", "Chicken", "Ranch, mozzarella, chicken, bacon, tomato", 17.25, 7, "SMLX"),
    ("grilled_chicken", "Grilled Chicken", "Chicken", "Garlic sauce, mozzarella, grilled chicken, tomato", 16.25, 4, "SML"),
    ("spicy_chicken", "Spicy Chicken", "Chicken", "Spicy tomato sauce, mozzarella, chicken, jalapeno", 16.50, 4, "SML"),
    ("supreme", "Supreme", "Supreme", "Tomato sauce, mozzarella, pepperoni, sausage, peppers, olives", 16.50, 8, "SMLX"),
    ("meat_lovers", "Meat Lovers", "Supreme", "Tomato sauce, mozzarella, pepperoni, sausage, ham, bacon", 17.50, 6, "SMLX"),
    ("italian", "Italian Supreme", "Supreme", "Tomato sauce, mozzarella, salami, capicola, peppers, onion", 17.00, 4, "SML"),
    ("four_meat", "Four Meat", "Supreme", "Tomato sauce, mozzarella, pepperoni, sausage, ham, bacon", 17.25, 3, "SML"),
    ("calabrese", "Calabrese", "Supreme", "Tomato sauce, mozzarella, spicy salami, red onion", 16.75, 3, "SML"),
    ("garden", "Garden Veggie", "Veggie", "Tomato sauce, mozzarella, mushroom, onion, peppers, olives", 15.25, 7, "SML"),
    ("spinach_feta", "Spinach Feta", "Veggie", "Garlic sauce, mozzarella, spinach, feta, tomato", 15.75, 4, "SML"),
    ("four_cheese", "Four Cheese", "Veggie", "Mozzarella, parmesan, provolone, romano", 15.50, 6, "SML"),
    ("mediterranean", "Mediterranean", "Veggie", "Olive oil, mozzarella, spinach, feta, tomato, olives", 16.00, 3, "SML"),
    ("mushroom", "Mushroom Olive", "Veggie", "Tomato sauce, mozzarella, mushroom, black olive", 14.75, 4, "SML"),
]

SIZE_MULT = {"S": 0.78, "M": 1.0, "L": 1.27, "XL": 1.52}
SIZE_WEIGHT = {"S": 22, "M": 30, "L": 40, "XL": 8}
LINE_WEIGHTS = (18, 30, 26, 14, 8, 4)  # 1 to 6 distinct pizzas on an order
QTY_WEIGHTS = (82, 14, 4)  # quantity 1, 2, 3
# Indexed by hour 0-23. Normalized at runtime.
HOUR_WEIGHTS = [
    1, 1, 1, 1, 1, 1, 2, 4, 8, 20,
    35, 70, 110, 95, 60, 45, 50, 90, 95, 80,
    60, 40, 22, 8,
]
# Python weekday(): Monday = 0 ... Sunday = 6
WEEKDAY_WEIGHTS = (13, 13, 14, 15, 18, 16, 11)
MONTH_WEIGHTS = {
    1: 0.90, 2: 0.92, 3: 0.96, 4: 1.00, 5: 1.04, 6: 1.08,
    7: 1.10, 8: 1.08, 9: 1.00, 10: 1.02, 11: 1.12, 12: 1.04,
}


def project_root() -> Path:
    return Path(__file__).resolve().parent


def menu_price(medium: float, size: str) -> float:
    return round(medium * SIZE_MULT[size] * 4) / 4


def build_catalog() -> tuple[list[tuple], list[tuple], list[tuple]]:
    types: list[tuple] = []
    skus: list[tuple] = []
    weighted_skus: list[tuple[str, float]] = []
    for type_id, name, category, ingredients, medium, volume, sizes in MENU:
        types.append((type_id, name, category, ingredients))
        size_list = ["S", "M", "L"] + (["XL"] if sizes.endswith("X") else [])
        for size in size_list:
            pizza_id = f"{type_id}_{size.lower()}"
            price = menu_price(medium, size)
            skus.append((pizza_id, type_id, size, price))
            weighted_skus.append((pizza_id, float(volume * SIZE_WEIGHT[size])))
    return types, skus, weighted_skus


def service_dates() -> list[date]:
    start = date(YEAR, 1, 1)
    end = date(YEAR, 12, 31)
    closed = {date(YEAR, 12, 25)}
    days = []
    current = start
    while current <= end:
        if current not in closed:
            days.append(current)
        current += timedelta(days=1)
    return days


def sample_lines(rng: random.Random, pool: list[tuple[str, float]]) -> list[tuple[str, int]]:
    n_lines = rng.choices(range(1, len(LINE_WEIGHTS) + 1), weights=LINE_WEIGHTS, k=1)[0]
    remaining = list(pool)
    chosen = []
    for _ in range(n_lines):
        weights = [item[1] for item in remaining]
        index = rng.choices(range(len(remaining)), weights=weights, k=1)[0]
        pizza_id, _weight = remaining.pop(index)
        quantity = rng.choices((1, 2, 3), weights=QTY_WEIGHTS, k=1)[0]
        chosen.append((pizza_id, quantity))
    return chosen


def write_csv(path: Path, header: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def build_database(db_path: Path | None = None) -> sqlite3.Connection:
    root = project_root()
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = db_path or (data_dir / "pizza_sales.db")
    if db_path.exists():
        db_path.unlink()

    rng = random.Random(SEED)
    types, skus, weighted_skus = build_catalog()
    dates = service_dates()
    date_weights = [
        WEEKDAY_WEIGHTS[day.weekday()] * MONTH_WEIGHTS[day.month] for day in dates
    ]

    orders = []
    for _ in range(N_ORDERS):
        sold_on = rng.choices(dates, weights=date_weights, k=1)[0]
        hour = rng.choices(range(24), weights=HOUR_WEIGHTS, k=1)[0]
        sold_at = f"{hour:02d}:{rng.randrange(60):02d}:{rng.randrange(60):02d}"
        orders.append((sold_on.isoformat(), sold_at, sample_lines(rng, weighted_skus)))
    orders.sort(key=lambda row: (row[0], row[1]))

    order_rows = []
    detail_rows = []
    detail_id = 1
    for order_id, (order_date, order_time, lines) in enumerate(orders, start=1):
        order_rows.append((order_id, order_date, order_time))
        for pizza_id, quantity in lines:
            detail_rows.append((detail_id, order_id, pizza_id, quantity))
            detail_id += 1

    if len(detail_rows) < 50000:
        raise RuntimeError(f"Expected 50,000+ sales records, generated {len(detail_rows)}")

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((root / "sql" / "01_schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO pizza_types VALUES (?, ?, ?, ?)", types)
    conn.executemany("INSERT INTO pizzas VALUES (?, ?, ?, ?)", skus)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?)", order_rows)
    conn.executemany("INSERT INTO order_details VALUES (?, ?, ?, ?)", detail_rows)
    conn.commit()

    write_csv(data_dir / "pizza_types.csv", ["pizza_type_id", "name", "category", "ingredients"], types)
    write_csv(data_dir / "pizzas.csv", ["pizza_id", "pizza_type_id", "size", "price"], skus)
    write_csv(data_dir / "orders.csv", ["order_id", "order_date", "order_time"], order_rows)
    write_csv(
        data_dir / "order_details.csv",
        ["order_details_id", "order_id", "pizza_id", "quantity"],
        detail_rows,
    )
    return conn


if __name__ == "__main__":
    connection = build_database()
    count = connection.execute("SELECT COUNT(*) FROM order_details").fetchone()[0]
    print(f"Loaded {count:,} sales records into data/pizza_sales.db")
    connection.close()
