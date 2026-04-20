import os
import zipfile
import pandas as pd
from google.cloud import bigquery
from google.cloud.exceptions import NotFound

def main():
    print("Programmatically ingesting data from the Kaggle API...")
    
    # Configure BigQuery Client
    project_id = "data-engineering-488606" # CHANGE THIS to your GCP project ID
    dataset_id = f"{project_id}.olist_raw"
    data_dir = '../data'
    csv_dir = '../data/csv'
    
    os.makedirs(csv_dir, exist_ok=True)
    
    # Kaggle API Ingestion
    print("Downloading Olist dataset via Kaggle API...")
    try:
        os.environ['KAGGLE_USERNAME'] = 'yashaskumar21'
        os.environ['KAGGLE_KEY'] = '3697ca057a3cf126735b2c837e303a07'
        
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        api.dataset_download_files('olistbr/brazilian-ecommerce', path=data_dir, unzip=True)
        # Move extracted files to csv_dir if needed, though unzip=True extracts them in data_dir.
        # Let's adjust csv_dir to just data_dir for simplicity since Kaggle unzips them directly there
        csv_dir = data_dir
        print("Dataset successfully downloaded and extracted.")
    except Exception as e:
        print(f"Error fetching from Kaggle API: {e}")
        print("Make sure you have your kaggle.json configured in ~/.kaggle/kaggle.json!")
        return
        
    client = bigquery.Client(project=project_id)
    
    # Create dataset if it doesn't exist
    try:
        client.get_dataset(dataset_id)
        print(f"Dataset {dataset_id} already exists.")
    except NotFound:
        dataset = bigquery.Dataset(dataset_id)
        dataset.location = "US"
        client.create_dataset(dataset, timeout=30)
        print(f"Created dataset {dataset_id}")
    
    csv_files = {
        'raw_customers': 'olist_customers_dataset.csv',
        'raw_geolocation': 'olist_geolocation_dataset.csv',
        'raw_order_items': 'olist_order_items_dataset.csv',
        'raw_order_payments': 'olist_order_payments_dataset.csv',
        'raw_order_reviews': 'olist_order_reviews_dataset.csv',
        'raw_orders': 'olist_orders_dataset.csv',
        'raw_products': 'olist_products_dataset.csv',
        'raw_sellers': 'olist_sellers_dataset.csv',
        'raw_product_category_name_translation': 'product_category_name_translation.csv'
    }
    
    for table_name, file_name in csv_files.items():
        file_path = os.path.join(csv_dir, file_name)
        if os.path.exists(file_path):
            print(f"Loading {file_name} into BigQuery table '{table_name}'...")
            df = pd.read_csv(file_path)
            table_ref = f"{dataset_id}.{table_name}"
            
            job_config = bigquery.LoadJobConfig(
                write_disposition="WRITE_TRUNCATE",
            )
            
            job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
            job.result()  # Wait for the job to complete
            print(f"Loaded {job.output_rows} rows into {table_ref}.")
        else:
            print(f"Warning: {file_name} not found.")

    print("Data loaded to BigQuery successfully!")

if __name__ == "__main__":
    main()
