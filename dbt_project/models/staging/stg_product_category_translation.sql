WITH source AS (
    SELECT * FROM {{ source('olist_raw', 'raw_product_category_name_translation') }}
)
SELECT 
    product_category_name,
    product_category_name_english
FROM source
