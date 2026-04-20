{{ config(materialized='view') }}

WITH unified_orders AS (
    SELECT * FROM {{ ref('fct_orders_live') }}
)

SELECT 
    DATE(order_purchase_at) as order_date,
    COUNT(order_id) as total_deliveries,
    SUM(is_delayed) as late_deliveries,
    ROUND(SUM(is_delayed) / COUNT(order_id) * 100, 2) as late_percentage,
    AVG(delivery_time_days) as avg_delivery_time_days
FROM unified_orders
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1 DESC
