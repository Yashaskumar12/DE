-- Create partitioning and clustered tables for the streaming data
CREATE TABLE IF NOT EXISTS `data-engineering-488606.olist_raw.raw_orders_live` (
    order_id STRING,
    customer_id STRING,
    order_status STRING,
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP,
    payment_value FLOAT64,
    product_id STRING,
    seller_id STRING
)
PARTITION BY DATE(order_purchase_timestamp)
CLUSTER BY customer_id, seller_id;

CREATE TABLE IF NOT EXISTS `data-engineering-488606.olist_raw.raw_payments_live` (
    order_id STRING,
    payment_sequential INT64,
    payment_type STRING,
    payment_installments INT64,
    payment_value FLOAT64
)
CLUSTER BY order_id;

CREATE TABLE IF NOT EXISTS `data-engineering-488606.olist_raw.raw_items_live` (
    order_id STRING,
    order_item_id INT64,
    product_id STRING,
    seller_id STRING,
    shipping_limit_date TIMESTAMP,
    price FLOAT64,
    freight_value FLOAT64
)
CLUSTER BY order_id, product_id;
