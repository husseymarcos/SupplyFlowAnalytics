from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


spark = SparkSession.builder.appName("SupplyFlow Analytics").getOrCreate()


def widget(name, default):
    try:
        dbutils.widgets.text(name, default)  # noqa: F821
        return dbutils.widgets.get(name)  # noqa: F821
    except Exception:
        return default


ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path(".")
RAW_PATH = widget("raw_path", str(ROOT / "data" / "raw"))
DELTA_PATH = widget("delta_path", str(ROOT / "delta"))
EXPORTS_PATH = widget("exports_path", str(ROOT / "exports"))


def read_json(name):
    return spark.read.json(f"{RAW_PATH}/{name}.json")


def write_delta(df, name):
    path = f"{DELTA_PATH}/{name}"
    df.write.mode("overwrite").format("delta").option("overwriteSchema", True).save(path)
    spark.sql(f"CREATE TABLE IF NOT EXISTS {name} USING DELTA LOCATION '{path}'")
    spark.sql(f"REFRESH TABLE {name}")


orders = read_json("orders")
shipments = read_json("shipments")
inventory = read_json("inventory")
suppliers = read_json("suppliers")

write_delta(orders, "bronze_orders")
write_delta(shipments, "bronze_shipments")

silver_orders = (
    orders.select(
        "order_id",
        "product_id",
        "supplier_id",
        F.to_date("order_date").alias("order_date"),
        F.to_date("expected_delivery_date").alias("expected_delivery_date"),
        F.col("quantity").cast("int").alias("quantity"),
        F.upper(F.trim("status")).alias("status"),
        "customer_region",
    )
    .where("order_id is not null and product_id is not null and supplier_id is not null")
)

silver_shipments = (
    shipments.select(
        "shipment_id",
        "order_id",
        "carrier",
        F.to_date("ship_date").alias("ship_date"),
        F.to_date("delivered_date").alias("delivered_date"),
        F.upper(F.trim("status")).alias("status"),
    )
    .where("shipment_id is not null and order_id is not null")
)

silver_inventory = inventory.select(
    "product_id",
    "product_name",
    "warehouse",
    F.col("available_quantity").cast("int").alias("available_quantity"),
    F.col("reorder_point").cast("int").alias("reorder_point"),
    F.to_date("last_updated").alias("last_updated"),
    F.when(F.col("available_quantity") <= F.col("reorder_point"), "LOW_STOCK").otherwise("OK").alias("stock_status"),
)

enriched_shipments = (
    silver_shipments.join(silver_orders, "order_id", "left")
    .join(suppliers, "supplier_id", "left")
    .withColumn("lead_time_days", F.datediff("delivered_date", "order_date"))
    .withColumn("delay_days", F.greatest(F.datediff("delivered_date", "expected_delivery_date"), F.lit(0)))
    .withColumn("is_late", F.col("delay_days") > 0)
)

def kpi(metric, dimension, dimension_value, value):
    return (
        F.lit(metric).alias("metric"),
        F.lit(dimension).alias("dimension"),
        dimension_value.alias("dimension_value"),
        value.cast("double").alias("value"),
    )

summary = enriched_shipments.where("delivered_date is not null").agg(
    F.round(F.avg(F.col("is_late").cast("int")) * 100, 2).alias("late_delivery_rate"),
    F.round(F.avg("lead_time_days"), 2).alias("average_lead_time_days"),
)

gold_supply_kpis = (
    summary.select(*kpi("late_delivery_rate", "all", F.lit("all"), F.col("late_delivery_rate")))
    .unionByName(summary.select(*kpi("average_lead_time_days", "all", F.lit("all"), F.col("average_lead_time_days"))))
    .unionByName(silver_orders.groupBy("status").count().select(*kpi("orders_by_status", "status", F.col("status"), F.col("count"))))
    .unionByName(silver_inventory.where("stock_status = 'LOW_STOCK'").select(*kpi("low_stock_products", "product", F.col("product_name"), F.col("available_quantity"))))
    .unionByName(enriched_shipments.groupBy("supplier_name").agg(F.sum("delay_days").alias("delay_days")).select(*kpi("supplier_delay_days", "supplier", F.col("supplier_name"), F.col("delay_days"))))
)

write_delta(silver_orders, "silver_orders")
write_delta(silver_shipments, "silver_shipments")
write_delta(silver_inventory, "silver_inventory")
write_delta(gold_supply_kpis, "gold_supply_kpis")

gold_supply_kpis.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{EXPORTS_PATH}/gold_supply_kpis")

gold_supply_kpis.show(truncate=False)
