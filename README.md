# Domino's Pizza Sales Insights

SQL analysis of a synthetic full-year pizza POS extract (50,000+ line items), plus a flat extract and chart set that match the Tableau dashboard: revenue, average order value, top SKUs, category and size mix, and hourly and weekly demand.

The database is generated locally with a fixed random seed. It is not Domino's company data.

## Run

```powershell
py -m pip install -r requirements.txt
py analyze.py
```

`analyze.py` rebuilds `data/pizza_sales.db`, runs every query in `sql/`, and writes:

- `output/tables/` — KPI and trend results
- `output/charts/` — category, size, top SKU, hourly, weekday, and weekly charts
- `output/tableau_extract.csv` — one row per sales record for Tableau

## SQL

| File | Question |
| --- | --- |
| `sql/01_schema.sql` | Tables and the `v_sales` analysis view |
| `sql/02_kpis.sql` | Total revenue, orders, pizzas sold, AOV |
| `sql/03_top_skus.sql` | Top 10 name + size SKUs by revenue |
| `sql/04_top_products.sql` | Top 10 products across sizes |
| `sql/05_sales_by_category.sql` | Revenue and volume by category |
| `sql/06_sales_by_size.sql` | Revenue and volume by size |
| `sql/07_category_by_size.sql` | Category × size matrix |
| `sql/08_hourly_trends.sql` | Peak hours |
| `sql/09_weekday_trends.sql` | Weekday demand |
| `sql/10_weekly_trends.sql` | Week-of-year revenue |
| `sql/11_tableau_extract.sql` | Flat extract |

Sheet layout and Tableau calculated fields are in `tableau/calculated_fields.txt`.

Source CSVs for a reload into MySQL or Tableau are written to `data/`.
