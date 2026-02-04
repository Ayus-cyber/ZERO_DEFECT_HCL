import pandas as pd
import numpy as np
import random

def inject_nulls(filepath, fraction=0.1):
    """
    Injects random null values into a CSV file.
    
    Args:
        filepath (str): Path to the CSV file.
        fraction (float): Fraction of rows to affect.
    """
    try:
        df = pd.read_csv(filepath)
        print(f"Loaded {filepath} with {len(df)} rows.")
        
        # Columns to potentially inject nulls into (avoiding primary keys if possible, but user said 'random')
        # Let's avoid customer_id to keep strict integrity if it's used as a join key, 
        # but inject into others.
        target_cols = [col for col in df.columns if col != 'customer_id']
        
        rows_to_affect = int(len(df) * fraction)
        print(f"Injecting nulls into approx {rows_to_affect} rows per target column randomly...")

        for col in target_cols:
            # Randomly choose indices to set to null
            mask = np.random.choice([True, False], size=len(df), p=[fraction, 1-fraction])
            df.loc[mask, col] = np.nan
            print(f"Injected {sum(mask)} nulls into '{col}'.")

        df.to_csv(filepath, index=False)
        print(f"Saved modified file to {filepath}")

    except Exception as e:
        print(f"Error injecting nulls: {e}")

if __name__ == "__main__":
    # Adjust path if running from root or a different dir. 
    base_dir = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\data\raw'
    files_to_inject = ['customers.csv', 'products.csv', 'store_sales_header.csv']
    
    for filename in files_to_inject:
        csv_path = f"{base_dir}\\{filename}"
        print(f"\nProcessing {filename}...")
        inject_nulls(csv_path)
