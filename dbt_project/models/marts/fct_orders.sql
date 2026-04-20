-- Fact Orders (fct_orders.sql)
WITH orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
),
items AS (
    SELECT 
        order_id,
        SUM(price) as total_price,
        SUM(freight_value) as total_freight,
        SUM(price + freight_value) AS total_amount,
        SUM(olist_profit) as total_olist_profit
    FROM {{ ref('stg_order_items') }}
    GROUP BY order_id
)
SELECT 
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_at,
    o.order_delivered_at,
    o.order_estimated_delivery_at,
    
    -- Feature Engineering from Image Logic
    FORMAT_TIMESTAMP('%Y-%m', o.order_purchase_at) AS order_purchase_month,
    TIMESTAMP_DIFF(o.order_delivered_at, o.order_purchase_at, DAY) AS delivery_time_days,
    CASE WHEN o.order_delivered_at > o.order_estimated_delivery_at THEN 1 ELSE 0 END AS is_delayed,
    
    -- Aggregated item-level totals
    COALESCE(i.total_price, 0) AS total_price,
    COALESCE(i.total_freight, 0) AS total_freight,
    COALESCE(i.total_amount, 0) AS total_amount,
    COALESCE(i.total_olist_profit, 0) AS total_olist_profit
FROM orders o
LEFT JOIN items i ON o.order_id = i.order_id
