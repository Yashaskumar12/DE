import os
import time
import uuid
import random
from datetime import datetime
from google.cloud import bigquery

def main():
    print("🚀 Starting LIVE Data Simulator for Faculty Presentation...")
    
    project_id = "data-engineering-488606"
    dataset_id = f"{project_id}.olist_raw"
    client = bigquery.Client(project=project_id)
    
    # We will fetch a pool of real orders to use as templates
    template_query = f"""
    SELECT * FROM `{dataset_id}.raw_orders`
    WHERE order_status = 'delivered'
    LIMIT 100
    """
    
    print("Fetching order templates...")
    df_orders = client.query(template_query).to_dataframe()
    orders_pool = df_orders.to_dict('records')
    
    if not orders_pool:
        print("No orders found to use as templates. Please run load_data.py first.")
        return

    print("✅ Templates loaded. Starting live injection...")
    
    while True:
        try:
            # 1. Pick a random order template
            template = random.choice(orders_pool)
            
            # 2. Generate a new fake Order ID so it's a "brand new" order
            new_order_id = str(uuid.uuid4()).replace("-", "")[:32]
            
            # 3. Modify timestamps to RIGHT NOW to make it "Live"
            now_str = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            template['order_id'] = new_order_id
            template['order_purchase_timestamp'] = now_str
            
            # For simplicity, we just inject into raw_orders. 
            # In a full simulation, you'd also inject into raw_order_items, raw_order_payments, etc.
            
            # 4. Insert row using Load Job (Free Tier compatible)
            job_config = bigquery.LoadJobConfig(write_disposition="WRITE_APPEND")
            job = client.load_table_from_json([template], f"{dataset_id}.raw_orders", job_config=job_config)
            job.result()  # Wait for the load job to finish
            
            print(f"[{now_str}] 🔴 LIVE Event! New Order Inserted: {new_order_id}")
            
            # Wait 3 to 7 seconds before next "live" order
            time.sleep(random.randint(3, 7))
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping live simulation.")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
