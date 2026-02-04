# Retail Customer Spend Prediction 🛒
TEAM NAME Zero Defects, Team Members Avinash kumar , Ayush pal , Lakshya rohela
A machine learning system to predict the 30-day future spend of retail customers based on their historical transaction behavior.

## 🚀 Features
- **Synthetic Data Generation**: Creates realistic retail transaction logs (7 Normalized Tables).
- **RFM Feature Engineering**: Calculates Recency, Frequency, and Monetary value.
- **Machine Learning**: Random Forest Regressor to predict future value.
- **Inference API**: FastAPI backend for real-time predictions.
- **Interactive UI**: Streamlit dashboard for easy interaction.

## 📂 Project Structure
```text
hackthon/
├── data/              # Data storage (Raw, Processed, Models)
├── src/
│   ├── data_gen.py    # Generates synthetic transactions (Relational & Flat)
│   ├── features.py    # ETL: Log -> Features -> Targets
│   ├── train.py       # Trains Random Forest model
│   ├── api.py         # FastAPI backend
│   └── ui.py          # Streamlit frontend
└── requirements.txt   # Python dependencies
```

## 🛠️ Setup & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Pipeline Execution (ETL & Training)
Run the following commands in order to generate data, process it, and train the model:
```bash
# 1. Generate Synthetic Data
# Note: This creates normalized tables in data/raw/*csv AND a flat transactions.csv for ML.
python src/data_gen.py

# 2. Extract Features (RFM)
python src/features.py

# 3. Train Model
python src/train.py
```

### 3. Run the Application
Open two terminal windows:

**Terminal 1: Start API**
```bash
uvicorn src.api:app --reload
```

**Terminal 2: Start UI**
```bash
streamlit run src/ui.py
```

Visit the UI URL shown in the terminal (usually `http://localhost:8501`).

---

# 🧠 Project Approach & Architecture

## 1. Problem Definition
**Business Goal**: Predict the total spend of a customer in the *next 30 days* based on their historical transaction behavior.
**ML Problem**: Supervised Regression.
- **Input (X)**: Historical behavioral patterns (Recency, Frequency, Monetary Value - RFM) calculated up to a cutoff date.
- **Target (y)**: Sum of transaction values in the 30-day window following the cutoff date.

## 2. System Architecture
The system is designed as a modular pipeline:

1.  **Data Generation (`src/data_gen.py`)**:
    - Generates synthetic retail transaction data.
    - Simulates realistic patterns: seasonality, churn, and high-value customers.
    - Output: `data/raw/transactions.csv`.

2.  **Feature Engineering (`src/features.py`)**:
    - **Cutoff Strategy**: We use a `cutoff_date` to split history from the future.
    - **Features**:
        - `recency`: Days since last purchase.
        - `frequency`: Number of purchases in history.
        - `monetary`: Total spend in history.
        - `tenure`: Days since first purchase.
    - **Labeling**: Calculates the target variable (future spend).
    - Output: `data/processed/train_data.csv`.

3.  **Modeling (`src/train.py`)**:
    - **Algorithm**: Random Forest Regressor (chosen for ability to handle non-linear relationships and robustness to outliers).
    - **Evaluation**: RMSE (Root Mean Squared Error) and R² to measure variance explained.
    - Output: `data/models/model.joblib`.

4.  **Inference & UI**:
    - **API (`src/api.py`)**: FastAPI endpoint serving predictions.
    - **UI (`src/ui.py`)**: Streamlit dashboard for stakeholders to view predictions interactively.

## 3. Key Design Decisions

### Why Synthetic Data?
- **Control**: Allows us to inject specific signal patterns to verify if the model learns them.
- **Privacy**: No risk of leaking real customer PII.
- **Availability**: Instant access to perfect schema (Customer ID, Date, Amount).

### Model Selection
- **Baseline**: We start with a Random Forest.
- **Trade-off**: It is less interpretable than Linear Regression but captures complex interactions (e.g., recent frequent buyers might spend exponentially more) better without extensive feature scaling.

---

# 🗂️ Database Schema (ER Diagram)

The raw data is generated as a relational database with the following structure:

## Relationships Notation
- **One-to-Many (1:M)**: A single record in the parent table relates to multiple records in the child table.
  - `stores` 1 -- M `store_sales_header` (One store has many sales)
  - `customer_details` 1 -- M `store_sales_header` (One customer makes many purchases)
  - `store_sales_header` 1 -- M `store_sales_line_items` (One transaction has many items)
  - `products` 1 -- M `store_sales_line_items` (One product appears in many line items)
  - `promotion_details` 1 -- 0..M `store_sales_line_items` (One promotion applies to many items, but an item might have 0 promotions)

## Mermaid ER Diagram

```mermaid
erDiagram
    store_sales_header }|..|| stores : "happens at"
    store_sales_header }|..|| customer_details : "made by"
    store_sales_line_items }|..|| store_sales_header : "belongs to"
    store_sales_line_items }|..|| products : "contains"
    store_sales_line_items }|..|{ promotion_details : "applies"

    stores {
        int store_id PK
        varchar store_name
        varchar store_city
        varchar store_region
        date opening_date
    }

    products {
        int product_id PK
        varchar product_name
        varchar product_category
        decimal unit_price
        int current_stock_level
    }

    customer_details {
        int customer_id PK
        varchar first_name
        varchar Email
        varchar loyalty_status
        int total_loyalty_points
        date last_purchase_date
    }

    promotion_details {
        int promotion_id PK
        varchar promotion_name
        date start_date
        date end_date
        decimal discount_percentage
        varchar applicable_category
    }


    store_sales_header {
        int transaction_id PK
        int customer_id FK
        int store_id FK
        datetime transaction_date
        decimal total_amount
        long customer_phone
    }

    store_sales_line_items {
        int line_item_id PK
        int transaction_id FK
        int product_id FK
        int promotion_id FK
        int quantity
        decimal line_item_amount
    }
```

## Schema Definitions

### 1. Stores (Store Information)
*   `store_id`: Unique identifier.
*   `store_name`, `store_city`, `store_region`: Location details.
*   `opening_date`: When the store opened.

### 2. Products (Product Catalog)
*   `product_id`: Unique identifier.
*   `product_name`, `product_category`: Description.
*   `unit_price`: Standard selling price.
*   `current_stock_level`: Inventory count.

### 3. Customer Details (Loyalty Data)
*   `customer_id`: Unique identifier.
*   `first_name`, `Email`: Personal info.
*   `loyalty_status`: Tier (e.g., Bronze, Gold).
*   `total_loyalty_points`: Accumulated points.
*   `last_purchase_date`: For easy RFM calculation.

### 4. Promotion Details
*   Defines discounts (e.g., "Holiday Sale", 10% off).
*   Linked to line items if applicable.


### 5. Store Sales Header (Transaction Parent)
*   Records the overall transaction, linking Customer and Store.
*   `total_amount` is the sum of line items.

### 6. Store Sales Line Items (Transaction Details)
*   The actual items bought.
*   Links to `products` and optionally `promotion_details`.
