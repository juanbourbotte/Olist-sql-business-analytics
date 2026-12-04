SELECT 'orders' AS tabla, COUNT(*) AS filas FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'order_payments', COUNT(*) FROM order_payments
UNION ALL
SELECT 'order_reviews', COUNT(*) FROM order_reviews
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'customers', COUNT(*) FROM customers
UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers;

SELECT * 
FROM orders 
LIMIT 10;

-- #Vemos el rango temporal del negocio
SELECT 
    MIN(order_purchase_timestamp) AS primera_compra,
    MAX(order_purchase_timestamp) AS ultima_compra
FROM orders;

-- #Auditoria de valores nulos y ordenes no entregadas. 
SELECT 
    COUNT(*) AS total_filas,
    COUNT(DISTINCT order_id) AS ordenes_unicas,
    SUM(CASE WHEN order_delivered_customer_date IS NULL OR order_delivered_customer_date = '' THEN 1 ELSE 0 END) AS sin_fecha_entrega
FROM orders;

-- Integridad referencial (Registros huérfanos entre tablas)
-- Comprueba si existen pedidos en orders que no tienen ítems registrados en order_items o pagos en order_payments 
SELECT 
    COUNT(o.order_id) AS total_orders,
    SUM(CASE WHEN oi.order_id IS NULL THEN 1 ELSE 0 END) AS orders_without_items,
    SUM(CASE WHEN op.order_id IS NULL THEN 1 ELSE 0 END) AS orders_without_payments
FROM orders o
LEFT JOIN (SELECT DISTINCT order_id FROM order_items) oi ON o.order_id = oi.order_id
LEFT JOIN (SELECT DISTINCT order_id FROM order_payments) op ON o.order_id = op.order_id;

-- Granularidad de clientes (customer_id vs customer_unique_id)
SELECT 
    COUNT(*) AS total_registros_customers,
    COUNT(DISTINCT customer_id) AS ids_por_pedido,
    COUNT(DISTINCT customer_unique_id) AS clientes_reales_unicos,
    ROUND(1.0 * COUNT(DISTINCT customer_id) / COUNT(DISTINCT customer_unique_id), 3) AS promedio_pedidos_por_cliente
FROM customers;

-- Validación de precios, fletes y pagos negativos o en cero
-- (MIN, AVG, MAX) de precios y costos de envío para detectar datos corruptos, regalos ($0) o valores extremos.
SELECT 
    MIN(price) AS min_price,
    ROUND(AVG(price), 2) AS avg_price,
    MAX(price) AS max_price,
    MIN(freight_value) AS min_freight,
    ROUND(AVG(freight_value), 2) AS avg_freight,
    MAX(freight_value) AS max_freight,
    SUM(CASE WHEN price <= 0 THEN 1 ELSE 0 END) AS zero_or_negative_prices
FROM order_items;

-- Calidad de catálogo de productos (Categorías vacías y dimensiones faltantes)
SELECT 
    COUNT(*) AS total_products,
    SUM(CASE WHEN product_category_name IS NULL OR product_category_name = '' THEN 1 ELSE 0 END) AS missing_category,
    ROUND(100.0 * SUM(CASE WHEN product_category_name IS NULL OR product_category_name = '' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_missing_category,
    SUM(CASE WHEN product_weight_g IS NULL OR product_weight_g = '' THEN 1 ELSE 0 END) AS missing_weight
FROM products;

-- Consistencia lógica de fechas (Anomalías temporales, errores de registro temporales)
SELECT 
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date < order_purchase_timestamp THEN 1 ELSE 0 END) AS delivered_before_purchase,
    SUM(CASE WHEN order_approved_at < order_purchase_timestamp THEN 1 ELSE 0 END) AS approved_before_purchase
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date != ''
  AND order_approved_at != '';
  
-- Cardinalidad de pagos por pedido (Pagos divididos / Cuotas). 
-- Descubre si un mismo order_id puede pagarse con múltiples métodos
SELECT 
    MAX(payment_sequential) AS max_payment_methods_per_order,
    MAX(payment_installments) AS max_installments,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM order_payments;
