{{ config(materialized='view') }}

WITH historical AS (
    SELECT 
        order_id, order_item_id, product_id, seller_id, price, freight_value, olist_profit
    FROM {{ ref('stg_order_items') }}
),
live AS (
    SELECT 
        order_id, 
        order_item_id, 
        product_id, 
        seller_id, 
        CAST(price AS NUMERIC) as price, 
        CAST(freight_value AS NUMERIC) as freight_value,
        CAST(price AS NUMERIC) * 0.30 as olist_profit
    FROM `data-engineering-488606.olist_raw.raw_items_live`
)

SELECT * FROM historical
UNION ALL
SELECT * FROM live
