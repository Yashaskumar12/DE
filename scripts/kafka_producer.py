import os
import json
import time
import uuid
import random
import pandas as pd
from datetime import datetime
from kafka import KafkaProducer
import logging

# Ensure logs dir exists
os.makedirs('../logs', exist_ok=True)
logging.basicConfig(filename='../logs/producer.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def get_producer():
    servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    
    producer = None
    while producer is None:
        try:
            producer = KafkaProducer(
                bootstrap_servers=[servers],
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                api_version=(2, 0, 2)
            )
            print("✅ Producer connected to Kafka!", flush=True)
        except Exception as e:
            print(f"Waiting for Kafka broker ({servers})... {e}", flush=True)
            time.sleep(5)
    return producer


def main():
    print("🚀 Starting Olist Kafka Producer...", flush=True)
    producer = get_producer()
    topic = 'olist_orders_live'
    
    # Load templates from CSV
    # If the CSV doesn't exist, we fallback to a hardcoded template for robustness
    csv_path = '../data/olist_orders_dataset.csv'
    try:
        df = pd.read_csv(csv_path)
        # Filter purely for delivered to simulate clean transactions
        df = df[df['order_status'] == 'delivered'].head(5000)
        templates = df.to_dict('records')
        print(f"Loaded {len(templates)} templates from CSV.", flush=True)
    except Exception as e:
        print(f"CSV not found at {csv_path}, using mock template. Make sure to download the dataset to /data.", flush=True)
        templates = [{
            "customer_id": "9ef432eb6251297304e76186b10a928d",
            "order_status": "delivered",
            "order_purchase_timestamp": "2017-10-02 10:56:33"
        }]

    while True:
        try:
            template = random.choice(templates).copy()
            
            # Generate new live aspects
            new_order_id = str(uuid.uuid4()).replace("-", "")[:32]
            now_str = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            
            template['order_id'] = new_order_id
            template['order_purchase_timestamp'] = now_str
            
            # Additional mocked fields requested in prompt (these would normally be retrieved from joined CSVs)
            template['payment_value'] = round(random.uniform(20.0, 500.0), 2)
            template['product_id'] = str(uuid.uuid4()).replace("-", "")[:32]
            template['seller_id'] = str(uuid.uuid4()).replace("-", "")[:32]
            
            # Push to Kafka
            producer.send(topic, template)
            producer.flush()
            
            log_msg = f"Published Order {new_order_id} to [{topic}] | Value: ${template['payment_value']}"
            print(log_msg, flush=True)
            logging.info(log_msg)
            
            time.sleep(random.randint(1, 3))
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping Kafka Producer.")
            break
        except Exception as e:
            logging.error(f"Producer Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
