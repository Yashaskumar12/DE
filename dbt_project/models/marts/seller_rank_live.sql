{{ config(materialized='view') }}

WITH unified_orders AS (
    SELECT * FROM {{ ref('fct_orders_live') }}
),
items AS (
    SELECT order_id, seller_id, price FROM {{ ref('stg_order_items') }}
    UNION ALL
    SELECT order_id, seller_id, price FROM `data-engineering-488606.olist_raw.raw_items_live`
)

SELECT 
    i.seller_id,
    COUNT(DISTINCT o.order_id) as total_orders,
    SUM(i.price) as total_revenue
FROM unified_orders o
JOIN items i ON o.order_id = i.order_id
GROUP BY 1
ORDER BY 3 DESC
