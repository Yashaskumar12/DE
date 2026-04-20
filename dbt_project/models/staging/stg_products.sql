WITH source AS (
    SELECT * FROM {{ source('olist_raw', 'raw_products') }}
)
SELECT 
    product_id,
    product_category_name,
    product_name_lenght as product_name_length,
    product_description_lenght as product_description_length,
    product_photos_qty,
    CAST(product_weight_g AS NUMERIC) AS product_weight_g,
    CAST(product_length_cm AS NUMERIC) AS product_length_cm,
    CAST(product_height_cm AS NUMERIC) AS product_height_cm,
    CAST(product_width_cm AS NUMERIC) AS product_width_cm
FROM source
