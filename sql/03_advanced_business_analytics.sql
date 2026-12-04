-- ¿Qué categorías generan mayor facturación neta (GMV),
-- cómo varía el precio promedio entre rubros y qué porcentaje del ingreso total concentra el Top 10?

SELECT 
    COALESCE(NULLIF(p.product_category_name, ''), 'sin_categoria') AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS items_sold,
    ROUND(SUM(oi.price), 2) AS total_gmv,
    ROUND(AVG(oi.price), 2) AS avg_item_price,
    ROUND(100.0 * SUM(oi.price) / SUM(SUM(oi.price)) OVER(), 2) AS pct_total_gmv
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY total_gmv DESC
LIMIT 10;

-- Pregunta de negocio: ¿En qué medida los retrasos en la entrega explican el pico de reseñas de 1 estrella (11.51 %) que detectamos en la EDA?
WITH delivery_performance AS (
    SELECT 
        o.order_id,
        CASE 
            WHEN julianday(o.order_delivered_customer_date) <= julianday(o.order_estimated_delivery_date) THEN '1. A tiempo / Adelantado'
            WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) <= 3 THEN '2. Retraso leve (1-3 días)'
            ELSE '3. Retraso crítico (>3 días)'
        END AS delivery_status,
        ROUND(julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date), 1) AS days_diff
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date != ''
      AND o.order_estimated_delivery_date != ''
)
SELECT 
    dp.delivery_status,
    COUNT(dp.order_id) AS total_orders,
    ROUND(100.0 * COUNT(dp.order_id) / SUM(COUNT(dp.order_id)) OVER(), 2) AS pct_orders,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN r.review_score = 1 THEN 1 ELSE 0 END) / COUNT(r.review_id), 2) AS pct_1_star_reviews
FROM delivery_performance dp
JOIN order_reviews r ON dp.order_id = r.order_id
GROUP BY dp.delivery_status
ORDER BY dp.delivery_status;

-- ¿Quiénes son los vendedores líderes en facturación (GMV), qué proporción de las ventas totales concentran 
-- y qué nivel de calidad/cumplimiento logístico ofrecen para proteger la reputación de Olist?

WITH seller_metrics AS (
    SELECT 
        s.seller_id,
        s.seller_state,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COUNT(oi.order_item_id) AS items_sold,
        ROUND(SUM(oi.price), 2) AS total_gmv,
        ROUND(AVG(r.review_score), 2) AS avg_review_score,
        ROUND(100.0 * SUM(CASE WHEN julianday(o.order_delivered_customer_date) > julianday(o.order_estimated_delivery_date) THEN 1 ELSE 0 END) / COUNT(DISTINCT o.order_id), 2) AS pct_late_orders
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN sellers s ON oi.seller_id = s.seller_id
    LEFT JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date != ''
      AND o.order_estimated_delivery_date != ''
    GROUP BY s.seller_id, s.seller_state
    HAVING COUNT(DISTINCT o.order_id) >= 50
)
SELECT 
    RANK() OVER (ORDER BY total_gmv DESC) AS gmv_rank,
    SUBSTR(seller_id, 1, 8) || '...' AS seller_short_id,
    seller_state,
    total_orders,
    total_gmv,
    ROUND(100.0 * SUM(total_gmv) OVER (ORDER BY total_gmv DESC) / SUM(total_gmv) OVER (), 2) AS cumulative_gmv_pct,
    avg_review_score,
    pct_late_orders
FROM seller_metrics
ORDER BY gmv_rank
LIMIT 10;

-- Pregunta de negocio: ¿Qué porcentaje de los compradores reales vuelve a comprar en Olist, cuánto facturan los clientes recurrentes frente a los de compra única
--  y cuántos días transcurren en promedio entre el primer y segundo pedido?

WITH order_totals AS (
    SELECT 
        o.order_id,
        c.customer_unique_id,
        o.order_purchase_timestamp,
        SUM(oi.price) AS order_gmv
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp != ''
    GROUP BY o.order_id, c.customer_unique_id, o.order_purchase_timestamp
),
customer_sequence AS (
    SELECT 
        customer_unique_id,
        order_id,
        order_gmv,
        ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS purchase_number,
        julianday(order_purchase_timestamp) - julianday(LAG(order_purchase_timestamp) OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp)) AS days_since_last_order
    FROM order_totals
),
customer_summary AS (
    SELECT 
        customer_unique_id,
        COUNT(order_id) AS total_orders,
        SUM(order_gmv) AS customer_ltv,
        AVG(days_since_last_order) AS avg_days_between_orders
    FROM customer_sequence
    GROUP BY customer_unique_id
)
SELECT 
    CASE 
        WHEN total_orders = 1 THEN '1. Compra única (1 pedido)'
        ELSE '2. Cliente recurrente (2+ pedidos)'
    END AS customer_segment,
    COUNT(customer_unique_id) AS unique_customers,
    ROUND(100.0 * COUNT(customer_unique_id) / SUM(COUNT(customer_unique_id)) OVER(), 2) AS pct_customers,
    ROUND(AVG(customer_ltv), 2) AS avg_ltv,
    ROUND(AVG(avg_days_between_orders), 1) AS avg_days_to_repurchase
FROM customer_summary
GROUP BY customer_segment
ORDER BY customer_segment;