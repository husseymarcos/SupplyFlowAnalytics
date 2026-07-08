# SupplyFlow Analytics

Mini proyecto de datos para demostrar ingesta JSON, procesamiento PySpark/Databricks, Delta Lake, SQL y dashboard operativo de Supply Chain.

## Problema de negocio

Un equipo de operaciones necesita detectar entregas tarde, tiempos de entrega altos, productos con bajo stock y proveedores que generan más demoras. El MVP usa datos sintéticos versionados para que el proyecto sea reproducible sin APIs externas.

## Arquitectura

- **Raw JSON**: `data/raw/` contiene `orders`, `shipments`, `inventory` y `suppliers`.
- **Bronze**: copia Delta de datos crudos para trazabilidad.
- **Silver**: normalización de fechas, estados, cantidades e IDs.
- **Gold**: `gold_supply_kpis` consolida métricas listas para SQL/dashboard.
- **Dashboard**: Streamlit local leyendo `exports/gold_supply_kpis.csv`.

## Estructura

```text
data/raw/                 JSON sintético versionado
notebooks/databricks_pipeline.py
sql/kpi_queries.sql
dashboard/app.py
exports/gold_supply_kpis.csv
requirements.txt
```

## Correr el dashboard local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Correr en Databricks Community Edition

1. Crear un cluster con runtime que incluya Spark/Delta.
2. Importar `notebooks/databricks_pipeline.py` como notebook.
3. Subir los JSON de `data/raw/` a un path accesible, por ejemplo `/FileStore/supplyflow/raw`.
4. Setear widgets del notebook:
   - `raw_path`: `/FileStore/supplyflow/raw`
   - `delta_path`: `/FileStore/supplyflow/delta`
   - `exports_path`: `/FileStore/supplyflow/exports`
5. Ejecutar el notebook. Se crean:
   - `bronze_orders`
   - `bronze_shipments`
   - `silver_orders`
   - `silver_shipments`
   - `silver_inventory`
   - `gold_supply_kpis`

Para registrar una tabla SQL sobre el resultado gold:

```sql
CREATE TABLE gold_supply_kpis
USING DELTA
LOCATION '/FileStore/supplyflow/delta/gold_supply_kpis';
```

## KPIs incluidos

- Porcentaje de entregas tarde.
- Lead time promedio.
- Ordenes por estado.
- Productos con stock bajo.
- Proveedores con más días de demora.

## Screenshots sugeridos para el CV/GitHub

- Dashboard Streamlit con métricas principales.
- Notebook Databricks mostrando `gold_supply_kpis.show()`.
- Tabla Delta o consulta SQL en Databricks.

## Nota de alcance

No incluye login, backend web, colas, microservicios ni infraestructura cloud real. El objetivo es mostrar un pipeline de datos claro y fácil de revisar.
