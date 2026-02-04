import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os

def train_and_compare_models(data_path, model_path):
    """
    Trains multiple models (Linear, RF, GBM) and saves the best one.
    """
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # Define Features
    feature_cols = ['Recency', 'Frequency', 'Monetary', 'Tenure', 'loyalty_status']
    target_col = 'Target_Spend_30_Days'
    
    X = df[feature_cols]
    y = df[target_col]
    
    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Preprocessing
    numeric_features = ['Recency', 'Frequency', 'Monetary', 'Tenure']
    categorical_features = ['loyalty_status']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])
    
    # Define Models to Compare
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, random_state=42)
    }
    
    results = {}
    best_model_name = None
    best_r2 = -float('inf')
    best_pipeline = None
    
    print("\n--- Model Comparison ---")
    
    for name, model in models.items():
        # Create Pipeline
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', model)
        ])
        
        # Train
        pipeline.fit(X_train, y_train)
        
        # Evaluate
        y_pred = pipeline.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {'MAE': mae, 'RMSE': rmse, 'R2': r2}
        print(f"{name} -> MAE: {mae:.2f}, RMSE: {rmse:.2f}, R2: {r2:.4f}")
        
        # Track Best
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_pipeline = pipeline
            
    print("\n--- Conclusion ---")
    print(f"Best Model: {best_model_name} (R2: {best_r2:.4f})")
    
    # Save Best Model
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(best_pipeline, model_path)
    print(f"Saved {best_model_name} to {model_path}")
    
    # Save test sample
    test_sample = X_test.copy()
    test_sample['Actual_Spend'] = y_test
    test_sample.to_csv('data/processed/test_sample.csv', index=False)

if __name__ == "__main__":
    train_and_compare_models(
        data_path='data/processed/master_table.csv',
        model_path='data/models/model.joblib'
    )
