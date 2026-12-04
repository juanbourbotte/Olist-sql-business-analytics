-- Salud Operativa — Embudo y distribución de estados de pedido
-- ¿Qué porcentaje de los pedidos totales culmina en entrega exitosa (delivered), cuántos siguen en tránsito y cuál es nuestra tasa real de cancelación o indisponibilidad de inventario?

SELECT 
    order_status,
    COUNT(order_id) AS total_orders,
    ROUND(100.0 * COUNT(order_id) / SUM(COUNT(order_id)) OVER(), 2) AS pct_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- Actividad 2: Métodos de pago, ingresos totales, ticket promedio y financiación.
-- Pregunta de negocio: ¿Cómo prefieren pagar los clientes de Olist, qué medio genera mayor volumen de ingresos 
-- y cómo impacta el pago en cuotas en el ticket promedio?

SELECT 
    payment_type,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(100.0 * COUNT(DISTINCT order_id) / SUM(COUNT(DISTINCT order_id)) OVER(), 2) AS pct_orders,
    ROUND(SUM(payment_value), 2) AS total_revenue,
    ROUND(AVG(payment_value), 2) AS avg_payment_value,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM order_payments
WHERE payment_type != 'not_defined'
GROUP BY payment_type
ORDER BY total_revenue DESC;

-- Satisfacción del cliente y distribución de reseñas (order_reviews)
-- Pregunta de negocio: ¿Cuál es el nivel general de satisfacción de los compradores?

SELECT 
    review_score,
    COUNT(review_id) AS total_reviews,
    ROUND(100.0 * COUNT(review_id) / SUM(COUNT(review_id)) OVER(), 2) AS pct_reviews
FROM order_reviews
GROUP BY review_score
ORDER BY review_score DESC;

--  Top 10 estados por concentración de clientes reales únicos
SELECT 
    customer_state,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    COUNT(customer_id) AS total_orders,
    ROUND(100.0 * COUNT(DISTINCT customer_unique_id) / SUM(COUNT(DISTINCT customer_unique_id)) OVER(), 2) AS pct_customers
FROM customers
GROUP BY customer_state
ORDER BY unique_customers DESC
LIMIT 10;

-- Pregunta de negocio: ¿Cómo evolucionó el volumen de pedidos entregados mes a mes entre 2016 y 2018, 
-- qué tendencia de crecimiento muestra el negocio y cuáles son los picos estacionales (ej. Black Friday)?

-- Serie temporal mensual de pedidos entregados (Estacionalidad)
SELECT 
    strftime('%Y-%m', order_purchase_timestamp) AS purchase_month,
    COUNT(order_id) AS delivered_orders
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp != ''
GROUP BY purchase_month
ORDER BY purchase_month;
