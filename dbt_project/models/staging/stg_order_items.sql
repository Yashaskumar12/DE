WITH source AS (
    SELECT * FROM {{ source('olist_raw', 'raw_order_items') }}
)
SELECT 
    order_id,
    order_item_id,
    product_id,
    seller_id,
    CAST(price AS NUMERIC) AS price,
    CAST(freight_value AS NUMERIC) AS freight_value,
    -- Article explicitly says: "Olist earns 30% of the product price"
    CAST(price AS NUMERIC) * 0.30 AS olist_profit
FROM source
