import pandas as pd
import numpy as np
import datetime
import os

def process_features(input_path, customer_path, output_path, cutoff_date_str='2023-12-01', target_days=30):
    """
    Loads Sales Header (Relational) and customer data.
    Joins RFM Series with Customer Demographics to create a Master Table.
    """
    print(f"Loading sales headers from {input_path}...")
    df = pd.read_csv(input_path)
    
    # Mapping Relational Schema to RFM Logic
    # store_sales_header: transaction_id, customer_id, store_id, transaction_date, total_amount, customer_phone
    # We need: InvoiceDate, InvoiceNo, TotalAmount, CustomerID
    
    df['InvoiceDate'] = pd.to_datetime(df['transaction_date'])
    df['TotalAmount'] = df['total_amount']
    df['CustomerID'] = df['customer_id']
    df['InvoiceNo'] = df['transaction_id']
    
    print(f"Loading customers from {customer_path}...")
    customers = pd.read_csv(customer_path)
    
    cutoff_date = pd.to_datetime(cutoff_date_str)
    target_date = cutoff_date + datetime.timedelta(days=target_days)
    
    print(f"Cutoff Date: {cutoff_date}")
    print(f"Target Window: {cutoff_date} to {target_date}")
    
    # 1. Split Data
    # History: Data available BEFORE prediction time
    history = df[df['InvoiceDate'] < cutoff_date].copy()
    
    # Future: Data needed for labelling (Ground Truth)
    future = df[(df['InvoiceDate'] >= cutoff_date) & 
                (df['InvoiceDate'] < target_date)].copy()
    
    print(f"History records: {len(history)}")
    print(f"Future records: {len(future)}")
    
    # 2. Feature Engineering (RFM) on History
    max_date = cutoff_date
    
    rfm = history.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (max_date - x.max()).days,
        'InvoiceNo': 'nunique',
        'TotalAmount': 'sum'
    }).reset_index()
    
    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
    
    # Tenure
    tenure = history.groupby('CustomerID')['InvoiceDate'].min().reset_index()
    tenure['Tenure'] = (max_date - tenure['InvoiceDate']).dt.days
    
    features = rfm.merge(tenure[['CustomerID', 'Tenure']], on='CustomerID', how='left')
    
    # 3. Join with Customer Master Data
    print("Merging with Customer Demographics...")
    # Clean up column names for join. customers.csv has 'customer_id'
    customers_clean = customers.rename(columns={'customer_id': 'CustomerID'})
    
    master_features = features.merge(customers_clean, on='CustomerID', how='left')
    
    # 4. Calculate Target (y) from Future
    target = future.groupby('CustomerID')['TotalAmount'].sum().reset_index()
    target.columns = ['CustomerID', 'Target_Spend_30_Days']
    
    # 5. Final Master Table Join
    final_df = master_features.merge(target, on='CustomerID', how='left')
    final_df['Target_Spend_30_Days'] = final_df['Target_Spend_30_Days'].fillna(0)
    
    print("Master Table creation complete.")
    print(final_df.head())
    print(final_df.describe())
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_df.to_csv(output_path, index=False)
    print(f"Saved Master Table to {output_path}")

if __name__ == "__main__":
    # Pointing to the Relational Header table now
    process_features(
        input_path='data/raw/store_sales_header.csv',
        customer_path='data/raw/customers.csv',
        output_path='data/processed/master_table.csv',
        cutoff_date_str='2023-12-01'
    )
