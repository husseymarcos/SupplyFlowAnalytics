# SupplyFlow Analytics

Supply chain analytics MVP with JSON ingestion, PySpark/Delta processing, SQL KPIs, and a Streamlit dashboard.

## Overview

SupplyFlow Analytics models a small operations analytics workflow for tracking delivery performance, inventory risk, and supplier delays. The project uses versioned synthetic data, so it can be reviewed and reproduced without external APIs or cloud credentials.

## Business Questions

- Which orders are delayed?
- What is the average lead time from order to delivery?
- Which order statuses dominate the current pipeline?
- Which products are below their reorder point?
- Which suppliers contribute the most delay days?

## Tech Stack

- Python
- PySpark
- Databricks / Delta Lake
- Databricks SQL
- Streamlit
- Pandas

## Architecture

```text
data/raw/*.json
        |
        v
Bronze Delta tables
        |
        v
Silver cleaned tables
        |
        v
Gold KPI table
        |
        v
CSV export + Streamlit dashboard
```

## Repository Structure

```text
data/raw/                    Synthetic source data
notebooks/databricks_pipeline.py
sql/kpi_queries.sql          Databricks SQL KPI examples
dashboard/app.py             Streamlit dashboard
exports/gold_supply_kpis.csv Dashboard-ready KPI export
requirements.txt
```

## KPIs

- Late delivery rate
- Average lead time in days
- Orders by status
- Low-stock products
- Supplier delay days

## Run The Dashboard Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The local dashboard reads `exports/gold_supply_kpis.csv`, which is included for quick review.

## Run The Pipeline In Databricks

1. Create a Databricks cluster with Spark and Delta support.
2. Import `notebooks/databricks_pipeline.py` as a notebook.
3. Upload the files in `data/raw/` to a Databricks path such as `/FileStore/supplyflow/raw`.
4. Set the notebook widgets:

```text
raw_path=/FileStore/supplyflow/raw
delta_path=/FileStore/supplyflow/delta
exports_path=/FileStore/supplyflow/exports
```

5. Run the notebook.

The pipeline creates:

- `bronze_orders`
- `bronze_shipments`
- `silver_orders`
- `silver_shipments`
- `silver_inventory`
- `gold_supply_kpis`

To register the gold table manually:

```sql
CREATE TABLE gold_supply_kpis
USING DELTA
LOCATION '/FileStore/supplyflow/delta/gold_supply_kpis';
```

## Scope

This is a focused analytics project, not a production platform. It intentionally skips authentication, orchestration, CI/CD, cloud infrastructure, and backend services so the data pipeline and KPI layer stay easy to inspect.
