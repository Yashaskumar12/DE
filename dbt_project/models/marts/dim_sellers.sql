WITH sellers AS (
    SELECT * FROM {{ ref('stg_sellers') }}
)
SELECT 
    seller_id,
    seller_city,
    seller_state
FROM sellers
