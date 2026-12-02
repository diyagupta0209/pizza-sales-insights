"""Run the pizza sales SQL analysis and write chart images plus a Tableau extract."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from generate_data import build_database, project_root

QUERIES = [
    ("kpis", "02_kpis.sql"),
    ("top_skus", "03_top_skus.sql"),
    ("top_products", "04_top_products.sql"),
    ("sales_by_category", "05_sales_by_category.sql"),
    ("sales_by_size", "06_sales_by_size.sql"),
    ("category_by_size", "07_category_by_size.sql"),
    ("hourly_trends", "08_hourly_trends.sql"),
    ("weekday_trends", "09_weekday_trends.sql"),
    ("weekly_trends", "10_weekly_trends.sql"),
]

CATEGORY_COLORS = {
    "Classic": "#1F4E79",
    "Chicken": "#C0392B",
    "Supreme": "#B9770E",
    "Veggie": "#148F77",
}
SIZE_COLORS = {"S": "#7FB3D5", "M": "#2E86AB", "L": "#1F4E79", "XL": "#C0392B"}


def run_query(conn: sqlite3.Connection, sql_path: Path) -> tuple[list[str], list[tuple]]:
    cursor = conn.execute(sql_path.read_text(encoding="utf-8"))
    columns = [item[0] for item in cursor.description]
    return columns, cursor.fetchall()


def write_table(path: Path, columns: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)


def as_dicts(columns: list[str], rows: list[tuple]) -> list[dict]:
    return [dict(zip(columns, row)) for row in rows]


def style_axes() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "font.size": 10,
        }
    )


def save(fig: plt.Figure, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def chart_category(rows: list[dict], path: Path) -> None:
    labels = [row["category"] for row in rows]
    revenue = [row["revenue"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, revenue, color=[CATEGORY_COLORS[label] for label in labels])
    ax.set_title("Revenue by category")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    for bar, row in zip(bars, rows):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"${row['revenue']:,.0f}\n{row['revenue_pct']:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, max(revenue) * 1.22)
    save(fig, path)


def chart_size(rows: list[dict], path: Path) -> None:
    labels = [row["size"] for row in rows]
    revenue = [row["revenue"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, revenue, color=[SIZE_COLORS[label] for label in labels])
    ax.set_title("Revenue by size")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    for bar, row in zip(bars, rows):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"${row['revenue']:,.0f}\n{row['quantity_pct']:.1f}% of pizzas",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, max(revenue) * 1.22)
    save(fig, path)


def chart_category_size(rows: list[dict], path: Path) -> None:
    categories = []
    for row in rows:
        if row["category"] not in categories:
            categories.append(row["category"])
    sizes = ["S", "M", "L", "XL"]
    lookup = {(row["category"], row["size"]): row["revenue"] for row in rows}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    index = list(range(len(categories)))
    width = 0.18
    for offset, size in enumerate(sizes):
        values = [lookup.get((category, size), 0) for category in categories]
        positions = [item + (offset - 1.5) * width for item in index]
        ax.bar(positions, values, width, label=size, color=SIZE_COLORS[size])
    ax.set_xticks(index, categories)
    ax.set_title("Revenue by category and size")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    ax.legend(title="Size", frameon=False, ncol=4)
    save(fig, path)


def chart_top_skus(rows: list[dict], path: Path) -> None:
    ordered = list(reversed(rows))
    labels = [row["sku"] for row in ordered]
    revenue = [row["revenue"] for row in ordered]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    colors = [CATEGORY_COLORS[row["category"]] for row in ordered]
    ax.barh(labels, revenue, color=colors)
    ax.set_title("Top 10 SKUs by revenue")
    ax.set_xlabel("Revenue ($)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    save(fig, path)


def chart_hourly(rows: list[dict], path: Path) -> None:
    hours = [row["order_hour"] for row in rows]
    revenue = [row["revenue"] for row in rows]
    orders = [row["orders"] for row in rows]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar(hours, revenue, color="#1F4E79", label="Revenue")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    twin = ax.twinx()
    twin.plot(hours, orders, color="#C0392B", marker="o", linewidth=2, label="Orders")
    twin.set_ylabel("Orders")
    twin.spines["top"].set_visible(False)
    ax.set_title("Hourly sales trend")
    ax.set_xlabel("Hour of day")
    ax.set_xticks(range(0, 24, 2))
    handles_a, labels_a = ax.get_legend_handles_labels()
    handles_b, labels_b = twin.get_legend_handles_labels()
    ax.legend(handles_a + handles_b, labels_a + labels_b, frameon=False, loc="upper left")
    save(fig, path)


def chart_weekday(rows: list[dict], path: Path) -> None:
    labels = [row["weekday_name"] for row in rows]
    revenue = [row["avg_daily_revenue"] for row in rows]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    peak = max(revenue)
    colors = ["#C0392B" if value == peak else "#1F4E79" for value in revenue]
    bars = ax.bar(labels, revenue, color=colors)
    ax.set_title("Average daily revenue by weekday")
    ax.set_ylabel("Average daily revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    for bar, value in zip(bars, revenue):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"${value:,.0f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, peak * 1.15)
    save(fig, path)


def chart_weekly(rows: list[dict], path: Path) -> None:
    weeks = [row["week_of_year"] for row in rows]
    revenue = [row["revenue"] for row in rows]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(weeks, revenue, color="#1F4E79", linewidth=2)
    ax.fill_between(weeks, revenue, color="#1F4E79", alpha=0.15)
    ax.set_title("Weekly revenue")
    ax.set_xlabel("Week of year")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _pos: f"${value:,.0f}"))
    save(fig, path)


def print_insights(tables: dict[str, list[dict]]) -> None:
    kpis = tables["kpis"][0]
    top_sku = tables["top_skus"][0]
    top_product = tables["top_products"][0]
    category = tables["sales_by_category"][0]
    size_rows = tables["sales_by_size"]
    top_size = max(size_rows, key=lambda row: row["revenue"])
    hourly = sorted(tables["hourly_trends"], key=lambda row: row["revenue"], reverse=True)[:3]
    weekday = max(tables["weekday_trends"], key=lambda row: row["avg_daily_revenue"])
    weekly = max(tables["weekly_trends"], key=lambda row: row["revenue"])
    peaks = ", ".join(f"{int(row['order_hour']):02d}:00 (${row['revenue']:,.0f})" for row in hourly)

    print()
    print("Pizza sales insights")
    print(f"  Sales records:        {int(kpis['sales_records']):,}")
    print(f"  Total revenue:        ${kpis['total_revenue']:,.2f}")
    print(f"  Orders:               {int(kpis['total_orders']):,}")
    print(f"  Pizzas sold:          {int(kpis['total_pizzas_sold']):,}")
    print(f"  Average order value:  ${kpis['average_order_value']:,.2f}")
    print(f"  Pizzas per order:     {kpis['avg_pizzas_per_order']:.2f}")
    print(f"  Top SKU:              {top_sku['sku']} (${top_sku['revenue']:,.2f})")
    print(f"  Top product:          {top_product['pizza_name']} (${top_product['revenue']:,.2f})")
    print(f"  Top category:         {category['category']} ({category['revenue_pct']:.1f}% of revenue)")
    print(f"  Top size:             {top_size['size']} ({top_size['revenue_pct']:.1f}% of revenue)")
    print(f"  Peak hours:           {peaks}")
    print(f"  Peak weekday:         {weekday['weekday_name']} (${weekday['avg_daily_revenue']:,.2f}/day)")
    print(f"  Peak week:            {weekly['week_label']} (${weekly['revenue']:,.2f})")


def main() -> None:
    root = project_root()
    output = root / "output"
    tables_dir = output / "tables"
    charts_dir = output / "charts"
    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    conn = build_database()
    tables: dict[str, list[dict]] = {}
    sql_dir = root / "sql"
    for name, filename in QUERIES:
        columns, rows = run_query(conn, sql_dir / filename)
        write_table(tables_dir / f"{name}.csv", columns, rows)
        tables[name] = as_dicts(columns, rows)

    extract_columns, extract_rows = run_query(conn, sql_dir / "11_tableau_extract.sql")
    write_table(output / "tableau_extract.csv", extract_columns, extract_rows)
    conn.close()

    style_axes()
    chart_category(tables["sales_by_category"], charts_dir / "revenue_by_category.png")
    chart_size(tables["sales_by_size"], charts_dir / "revenue_by_size.png")
    chart_category_size(tables["category_by_size"], charts_dir / "revenue_by_category_and_size.png")
    chart_top_skus(tables["top_skus"], charts_dir / "top_skus.png")
    chart_hourly(tables["hourly_trends"], charts_dir / "hourly_trends.png")
    chart_weekday(tables["weekday_trends"], charts_dir / "weekday_trends.png")
    chart_weekly(tables["weekly_trends"], charts_dir / "weekly_trends.png")
    print_insights(tables)
    print()
    print(f"Tables:  {tables_dir}")
    print(f"Charts:  {charts_dir}")
    print(f"Tableau: {output / 'tableau_extract.csv'}")


if __name__ == "__main__":
    main()
