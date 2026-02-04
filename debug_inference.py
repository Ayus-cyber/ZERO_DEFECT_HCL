import pandas as pd
import os

class MockPredictor:
    def __init__(self, feature_path="data/processed/master_table.csv"):
        self.feature_path = feature_path
        self.feature_store = {}
        self.load_resources()

    def load_resources(self):
        try:
            print(f"Loading from {os.path.abspath(self.feature_path)}")
            df = pd.read_csv(self.feature_path)
            print("Columns:", df.columns)
            print("First few IDs:", df['CustomerID'].head().tolist())
            print("Type of ID column:", df['CustomerID'].dtype)
            
            self.feature_store = df.set_index('CustomerID').to_dict('index')
            print(f"Loaded {len(self.feature_store)} customers.")
            
            # Check 1002
            print(f"Is 1002 (int) in store? {1002 in self.feature_store}")
            print(f"Is 1002.0 (float) in store? {1002.0 in self.feature_store}")
            print(f"Is '1002' (str) in store? {'1002' in self.feature_store}")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    p = MockPredictor()
