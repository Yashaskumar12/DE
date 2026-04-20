-- Staging models (e.g., stg_orders.sql)
WITH source AS (
    SELECT * FROM {{ source('olist_raw', 'raw_orders') }}
)
SELECT 
    order_id,
    customer_id,
    order_status,
    CAST(order_purchase_timestamp AS TIMESTAMP) AS order_purchase_at,
    CAST(order_delivered_customer_date AS TIMESTAMP) AS order_delivered_at,
    CAST(order_estimated_delivery_date AS TIMESTAMP) AS order_estimated_delivery_at
FROM source
