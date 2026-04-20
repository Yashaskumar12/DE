import os
import json
import time
import logging
import random
from kafka import KafkaConsumer
from google.cloud import bigquery
from google.cloud.exceptions import GoogleCloudError
from datetime import datetime

# Ensure logs dir exists
os.makedirs('../logs', exist_ok=True)
logging.basicConfig(filename='../logs/consumer.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    print("🚀 Starting Olist Kafka Consumer & BigQuery Ingester...", flush=True)
    
    project_id = "data-engineering-488606"
    dataset_id = f"{project_id}.olist_raw"
    orders_table = f"{dataset_id}.raw_orders_live"
    items_table = f"{dataset_id}.raw_items_live"
    
    servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    
    # Retry logic for initial connection
    consumer = None
    while consumer is None:
        try:
            consumer = KafkaConsumer(
                'olist_orders_live',
                bootstrap_servers=[servers],
                auto_offset_reset='latest',
                enable_auto_commit=False,  # Manual commit for fault tolerance as per report
                group_id='olist-bq-consumer-group',
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                api_version=(2, 0, 2)
            )
            print("✅ Successfully connected to Kafka!", flush=True)
        except Exception as e:
            print(f"Waiting for Kafka broker ({servers})... {e}", flush=True)
            time.sleep(5)

    client = bigquery.Client(project=project_id)
    
    # Buffer and timing logic
    orders_batch = []
    items_batch = []
    MAX_BATCH_SIZE = 50  # Increased to 50 match report
    MAX_WAIT_SECONDS = 5
    last_flush_time = time.time()
    
    def flush_to_bq(data, table_name):
        if not data:
            return True
            
        job_config = bigquery.LoadJobConfig(write_disposition="WRITE_APPEND")
        try:
            job = client.load_table_from_json(data, table_name, job_config=job_config)
            job.result()  # Wait for job to finish
            return True
        except Exception as e:
            error_msg = f"Failed to push to {table_name}: {e}"
            print(error_msg)
            logging.error(error_msg)
            return False
    
    print(f"Polling for messages... (Batch size: {MAX_BATCH_SIZE}, Flush interval: {MAX_WAIT_SECONDS}s)", flush=True)
    
    while True:
        # We use poll() to handle the timeout logic
        messages = consumer.poll(timeout_ms=1000)
        
        for tp, msgs in messages.items():
            for message in msgs:
                record = message.value
                
                # Split record into Order and Item roles as per report architecture
                order_data = {k: v for k, v in record.items() if k in [
                    'order_id', 'customer_id', 'order_status', 
                    'order_purchase_timestamp', 'order_approved_at', 
                    'order_delivered_carrier_date', 'order_delivered_customer_date', 
                    'order_estimated_delivery_date'
                ]}
                
                item_data = {
                    'order_id': record.get('order_id'),
                    'order_item_id': 1, # Default as we simulate 1 item per order
                    'product_id': record.get('product_id'),
                    'seller_id': record.get('seller_id'),
                    'price': record.get('payment_value', 0), # Simplified for simulation
                    'freight_value': random.uniform(5.0, 40.0) # Mocked freight
                }
                
                orders_batch.append(order_data)
                items_batch.append(item_data)
        
        # Check if we should flush
        current_time = time.time()
        if len(orders_batch) >= MAX_BATCH_SIZE or (current_time - last_flush_time >= MAX_WAIT_SECONDS and orders_batch):
            print(f"Flushing {len(orders_batch)} records to BigQuery...", flush=True)
            
            success_orders = flush_to_bq(orders_batch, orders_table)
            success_items = flush_to_bq(items_batch, items_table)
            
            if success_orders and success_items:
                # Only commit offsets if BOTH writes succeeded
                consumer.commit()
                orders_batch = []
                items_batch = []
                last_flush_time = current_time
                print("✅ Offsets committed.", flush=True)
            else:
                print("❌ Retrying batch in next cycle due to BQ error.", flush=True)

if __name__ == "__main__":
    main()
