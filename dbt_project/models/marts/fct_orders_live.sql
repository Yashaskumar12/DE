{{ config(materialized='view') }}

WITH historical AS (
    SELECT * FROM {{ ref('stg_orders') }}
),
live AS (
    SELECT
        order_id,
        customer_id,
        order_status,
        order_purchase_timestamp as order_purchase_at,
        order_delivered_customer_date as order_delivered_at,
        order_estimated_delivery_date as order_estimated_delivery_at
    FROM `data-engineering-488606.olist_raw.raw_orders_live`
),
unified_orders AS (
    SELECT * FROM historical
    UNION ALL
    SELECT * FROM live
),
items_live AS (
    SELECT * FROM {{ ref('stg_order_items_live') }}
),
items_agg AS (
    SELECT 
        order_id,
        SUM(price) as total_price,
        SUM(freight_value) as total_freight,
        SUM(price + freight_value) AS total_amount,
        SUM(olist_profit) as total_olist_profit 
    FROM items_live
    GROUP BY order_id
)

SELECT 
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_at,
    o.order_delivered_at,
    o.order_estimated_delivery_at,
    FORMAT_TIMESTAMP('%Y-%m', o.order_purchase_at) AS order_purchase_month,
    TIMESTAMP_DIFF(o.order_delivered_at, o.order_purchase_at, DAY) AS delivery_time_days,
    CASE WHEN o.order_delivered_at > o.order_estimated_delivery_at THEN 1 ELSE 0 END AS is_delayed,
    COALESCE(i.total_price, 0) AS total_price,
    COALESCE(i.total_freight, 0) AS total_freight,
    COALESCE(i.total_amount, 0) AS total_amount,
    COALESCE(i.total_olist_profit, 0) AS total_olist_profit
FROM unified_orders o
LEFT JOIN items_agg i ON o.order_id = i.order_id
