import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os
import faker

fake = faker.Faker()

def generate_relational_data():
    np.random.seed(42)
    random.seed(42)
    
    print("Generating relational data...")

    # ==========================
    # 1. Independent Tables
    # ==========================
    
    # --- Stores ---
    stores = pd.DataFrame([
        {'store_id': 1, 'store_name': 'London Central', 'store_city': 'London', 'store_region': 'UK', 'opening_date': '2020-01-01'},
        {'store_id': 2, 'store_name': 'Manchester Hub', 'store_city': 'Manchester', 'store_region': 'UK', 'opening_date': '2020-05-15'},
        {'store_id': 3, 'store_name': 'Leeds Outlet', 'store_city': 'Leeds', 'store_region': 'UK', 'opening_date': '2021-03-10'},
        {'store_id': 4, 'store_name': 'Birmingham Mall', 'store_city': 'Birmingham', 'store_region': 'UK', 'opening_date': '2019-11-25'},
        {'store_id': 5, 'store_name': 'Liverpool Dock', 'store_city': 'Liverpool', 'store_region': 'UK', 'opening_date': '2020-08-20'},
        {'store_id': 6, 'store_name': 'Bristol Center', 'store_city': 'Bristol', 'store_region': 'UK', 'opening_date': '2021-06-01'},
        {'store_id': 7, 'store_name': 'Glasgow High St', 'store_city': 'Glasgow', 'store_region': 'UK', 'opening_date': '2019-02-14'},
        {'store_id': 8, 'store_name': 'Edinburgh Castle', 'store_city': 'Edinburgh', 'store_region': 'UK', 'opening_date': '2020-12-05'},
        {'store_id': 9, 'store_name': 'Cardiff Bay', 'store_city': 'Cardiff', 'store_region': 'UK', 'opening_date': '2021-09-30'},
        {'store_id': 10, 'store_name': 'Belfast City', 'store_city': 'Belfast', 'store_region': 'UK', 'opening_date': '2022-01-15'},
    ])
    
    # --- Products ---
    # Generate 50 items
    products_data = []
    categories = ['Electronics', 'Home', 'Clothing', 'Beauty']
    for i in range(1, 51):
        cat = random.choice(categories)
        base_price = np.random.uniform(10, 200)
        products_data.append({
            'product_id': i,
            'product_name': f"{cat} Item {i}",
            'product_category': cat,
            'unit_price': round(base_price, 2),
            'current_stock_level': np.random.randint(10, 500)
        })
    products = pd.DataFrame(products_data)

    # --- Customers (1000) ---
    customers_data = []
    for i in range(1000, 2000):
        customers_data.append({
            'customer_id': i,
            'first_name': fake.first_name(),
            'Email': fake.email(),
            'loyalty_status': np.random.choice(['Bronze', 'Silver', 'Gold'], p=[0.6, 0.3, 0.1]),
            'total_loyalty_points': 0, # Will update later
            'last_purchase_date': None # Will update later
        })
    customers = pd.DataFrame(customers_data)

    # --- Promotions ---
    promotions = pd.DataFrame([
        {'promotion_id': 101, 'promotion_name': 'Summer Sale', 'start_date': '2023-06-01', 'end_date': '2023-06-30', 'discount_percentage': 0.10, 'applicable_category': 'clothing'},
        {'promotion_id': 102, 'promotion_name': 'Black Friday', 'start_date': '2023-11-24', 'end_date': '2023-11-30', 'discount_percentage': 0.20, 'applicable_category': 'ALL'},
        {'promotion_id': 0, 'promotion_name': 'No Promo', 'start_date': '2000-01-01', 'end_date': '2099-12-31', 'discount_percentage': 0.0, 'applicable_category': 'NONE'}
    ])

    # ==========================
    # 2. Transaction Tables
    # ==========================
    
    # Generate Headers first
    start_dt = datetime(2023, 1, 1)
    end_dt = datetime(2023, 12, 31)
    day_range = (end_dt - start_dt).days
    
    num_transactions = 20000
    headers_data = []
    line_items_data = []
    
    print(f"Generating {num_transactions} transactions...")
    
    line_id_counter = 1
    
    for tx_id in range(100000, 100000 + num_transactions):
        # Header Info
        cust = customers.sample(1).iloc[0]
        store = stores.sample(1).iloc[0]
        
        # Date
        rand_days = np.random.randint(0, day_range)
        tx_date = start_dt + timedelta(days=int(rand_days))
        
        # Generate Line Items (1 to 5 per transaction)
        num_items = np.random.randint(1, 6)
        tx_total = 0
        
        for _ in range(num_items):
            prod = products.sample(1).iloc[0]
            qty = np.random.randint(1, 4)
            
            # Check for Promo
            # Simply picking No Promo (0) most of the time for simplicity, or random if date matches
            # Implementing complex promo logic is overkill, keeping it simple:
            promo_id = 0 
            discount = 0.0
            
            # Simple logic: If Black Friday (Nov 24-30), apply promo 102
            if (tx_date.month == 11) and (24 <= tx_date.day <= 30):
                promo_id = 102
                discount = 0.20
            
            amount = (prod['unit_price'] * qty) * (1 - discount)
            tx_total += amount
            
            line_items_data.append({
                'line_item_id': line_id_counter,
                'transaction_id': tx_id,
                'product_id': prod['product_id'],
                'promotion_id': promo_id,
                'quantity': qty,
                'line_item_amount': round(amount, 2)
            })
            line_id_counter += 1
            
        headers_data.append({
            'transaction_id': tx_id,
            'customer_id': cust['customer_id'],
            'store_id': store['store_id'],
            'transaction_date': tx_date,
            'total_amount': round(tx_total, 2),
            'customer_phone': f"555-{np.random.randint(1000,9999)}"
        })

    sales_header = pd.DataFrame(headers_data)
    sales_line_items = pd.DataFrame(line_items_data)

    # --- Update Customers with Last Purchase Date ---
    # Find max transaction date per customer
    last_dates = sales_header.groupby('customer_id')['transaction_date'].max().reset_index()
    last_dates.columns = ['customer_id', 'max_date']
    
    # Merge back to customers
    customers = customers.merge(last_dates, on='customer_id', how='left')
    customers['last_purchase_date'] = customers['max_date']
    
    # Fill remaining NaNs (for customers with no transactions) with a default past date
    default_date = start_dt - timedelta(days=30)
    customers['last_purchase_date'] = customers['last_purchase_date'].fillna(default_date)
    
    # Drop temp column
    customers = customers.drop(columns=['max_date'])

    # ==========================
    # 3. Saving Relational Data
    # ==========================
    out_dir = "data/raw"
    os.makedirs(out_dir, exist_ok=True)
    
    stores.to_csv(f"{out_dir}/stores.csv", index=False)
    products.to_csv(f"{out_dir}/products.csv", index=False)
    customers.to_csv(f"{out_dir}/customers.csv", index=False)
    promotions.to_csv(f"{out_dir}/promotion_details.csv", index=False)
    sales_header.to_csv(f"{out_dir}/store_sales_header.csv", index=False)
    sales_line_items.to_csv(f"{out_dir}/store_sales_line_items.csv", index=False)
    
    print("Relational tables saved.")

    print(f"COMPLETE. Relational tables saved to {out_dir}")
    return sales_header

if __name__ == "__main__":
    try:
        generate_relational_data()
    except ImportError:
        print("Installing faker...")
        os.system("pip install faker")
        generate_relational_data()
