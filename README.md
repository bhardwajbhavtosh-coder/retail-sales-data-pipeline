# Retail Sales Data Pipeline and Analytics Warehouse

An intermediate, 2–3 hour data engineering project using Python, pandas, PostgreSQL, and Databricks. The sample data contains 100 distinct customers and 305 valid unique orders across 12 products.

## Project flow

`data/orders.csv` → pandas cleaning and validation → PostgreSQL staging and warehouse tables → SQL analytics and Databricks notebook

## Quick start

1. Start PostgreSQL with `docker compose up -d`.
2. Create and activate a Python virtual environment, then install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the ETL:

   ```bash
   python src/etl.py
   ```

4. Run the example queries in `sql/analytics.sql` using `psql` or a SQL client.
5. Import `databricks/retail_sales_analysis.py` as a Databricks notebook. Upload `data/orders.csv` to DBFS at `/FileStore/retail_sales/orders.csv`, or change the path in the notebook. The notebook reads the source CSV and uses Spark for analysis.

Default local database connection: `postgresql+psycopg2://postgres:postgres@localhost:5432/retail`. Override it with `DATABASE_URL`.

## What to build / explore

- Inspect missing values, duplicate order IDs, invalid quantities, and inconsistent dates.
- Normalize column names and types, remove invalid records, and derive `line_total`.
- Load cleaned rows into `stg_orders`, then populate a customer dimension and a sales fact table.
- Use the SQL queries and notebook to analyze monthly revenue, best-selling products, repeat customers, and regional performance.
- Try changing the input data, then rerun the pipeline and explain how you handle duplicates on reload.

## Data dictionary

| Column | Meaning |
|---|---|
| order_id | Unique order identifier |
| order_date | Date of order |
| customer_id | Customer identifier (100 distinct customers) |
| customer_name | Customer display name |
| region | Customer sales region |
| product_id | Product identifier |
| product_name | Product name |
| category | Product category |
| quantity | Units purchased |
| unit_price | Price per unit |

The dataset is synthetic and contains 305 valid unique orders plus a duplicate and two invalid rows for the cleaning step.
