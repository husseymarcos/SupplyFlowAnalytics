-- Databricks SQL examples after creating tables from the Delta paths.

-- Percentage of late deliveries
SELECT ROUND(AVG(CASE WHEN delay_days > 0 THEN 1 ELSE 0 END) * 100, 2) AS late_delivery_rate
FROM (
  SELECT GREATEST(DATEDIFF(s.delivered_date, o.expected_delivery_date), 0) AS delay_days
  FROM silver_shipments s
  JOIN silver_orders o USING (order_id)
  WHERE s.delivered_date IS NOT NULL
);

-- Average lead time
SELECT ROUND(AVG(DATEDIFF(delivered_date, order_date)), 2) AS average_lead_time_days
FROM silver_shipments
JOIN silver_orders USING (order_id)
WHERE delivered_date IS NOT NULL;

-- Orders by status
SELECT status, COUNT(*) AS orders
FROM silver_orders
GROUP BY status
ORDER BY orders DESC;

-- Low stock products
SELECT product_id, product_name, warehouse, available_quantity, reorder_point
FROM silver_inventory
WHERE stock_status = 'LOW_STOCK'
ORDER BY available_quantity;

-- Suppliers with most delays
SELECT supplier_id, SUM(delay_days) AS total_delay_days
FROM (
  SELECT o.supplier_id, GREATEST(DATEDIFF(s.delivered_date, o.expected_delivery_date), 0) AS delay_days
  FROM silver_shipments s
  JOIN silver_orders o USING (order_id)
)
GROUP BY supplier_id
ORDER BY total_delay_days DESC;
