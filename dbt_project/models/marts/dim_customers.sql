WITH customers AS (
    SELECT * FROM {{ ref('stg_customers') }}
)
SELECT 
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state
FROM customers
