import joblib
import pandas as pd
import numpy as np
import os

class SpendingPredictor:
    def __init__(self, model_path=None, feature_path=None):
        # Resolve paths relative to this script (src/inference.py -> project_root -> data)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        if model_path is None:
            self.model_path = os.path.join(base_dir, "data", "models", "model.joblib")
        else:
            self.model_path = model_path
            
        if feature_path is None:
            self.feature_path = os.path.join(base_dir, "data", "processed", "master_table.csv")
        else:
            self.feature_path = feature_path

        self.model = None
        self.feature_store = {}
        self.load_resources()

    def load_resources(self):
        """Loads the model and feature store."""
        # Load Model
        try:
            self.model = joblib.load(self.model_path)
            print("Model loaded successfully.")
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None

        # Load Feature Store
        try:
            df = pd.read_csv(self.feature_path)
            # Store features for lookup. We need specific columns for the model + display.
            # Model expects: Recency, Frequency, Monetary, Tenure, loyalty_status(OneHot encoded by pipeline)
            # The pipeline handles raw feature columns: 'Recency', 'Frequency', 'Monetary', 'Tenure', 'loyalty_status'
            self.feature_store = df.set_index('CustomerID').to_dict('index')
            print("Feature store loaded.")
        except Exception as e:
            print(f"Error loading feature store: {e}")
            self.feature_store = {}

    def calculate_prediction(self, recency, frequency, monetary, tenure, loyalty_status):
        """Internal method to calculate score from features."""
        if not self.model:
            raise ValueError("Model not loaded.")
        
        # Create DataFrame to match training schema
        input_data = pd.DataFrame([{
            'Recency': recency,
            'Frequency': frequency,
            'Monetary': monetary,
            'Tenure': tenure,
            'loyalty_status': loyalty_status
        }])
        
        prediction = self.model.predict(input_data)[0]
        return round(prediction, 2)

    def predict_customer(self, customer_id):
        """Lookups customer features and predicts."""
        if customer_id not in self.feature_store:
            raise ValueError(f"Customer ID {customer_id} not found.")
        
        feat = self.feature_store[customer_id]
        
        # Predict
        prediction = self.calculate_prediction(
            recency=feat['Recency'],
            frequency=feat['Frequency'],
            monetary=feat['Monetary'],
            tenure=feat['Tenure'],
            loyalty_status=feat['loyalty_status']
        )
        
        return {
            "features": feat,
            "predicted_spend": prediction
        }
