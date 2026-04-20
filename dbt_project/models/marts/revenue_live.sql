{{ config(materialized='view') }}

WITH unified_orders AS (
    SELECT * FROM {{ ref('fct_orders_live') }}
),
items AS (
    SELECT order_id, price as total_price FROM {{ ref('stg_order_items') }}
    UNION ALL
    SELECT order_id, price as total_price FROM `data-engineering-488606.olist_raw.raw_items_live`
)

SELECT 
    DATE(o.order_purchase_at) as sales_date,
    SUM(i.total_price) as daily_revenue,
    COUNT(DISTINCT o.order_id) as daily_orders
FROM unified_orders o
LEFT JOIN items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1 DESC
