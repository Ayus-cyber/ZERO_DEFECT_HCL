import json

def refactor_notebook(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
        
        found = False
        
        new_source = [
            "# Load customers data again to see injected nulls\n",
            "customers = load_raw('customers.csv')\n",
            "\n",
            "print(\"Missing Values Before Cleaning:\")\n",
            "print(customers.isnull().sum())\n",
            "\n",
            "# Handle missing values using vectorized Pandas operations\n",
            "# 1. Identify Numeric and Categorical columns\n",
            "numeric_cols = customers.select_dtypes(include=['number']).columns\n",
            "categorical_cols = customers.select_dtypes(include=['object', 'category']).columns\n",
            "\n",
            "# 2. Fill Numeric with Median\n",
            "# We calculate median for all numeric columns at once and fill\n",
            "if len(numeric_cols) > 0:\n",
            "    customers[numeric_cols] = customers[numeric_cols].fillna(customers[numeric_cols].median())\n",
            "\n",
            "# 3. Fill Categorical with Mode\n",
            "# Calculate mode for categorical cols. mode() returns a DataFrame, we take the first row (first mode).\n",
            "if len(categorical_cols) > 0:\n",
            "    modes = customers[categorical_cols].mode().iloc[0]\n",
            "    customers[categorical_cols] = customers[categorical_cols].fillna(modes).fillna('Unknown')\n",
            "\n",
            "print(\"\\nMissing Values After Cleaning:\")\n",
            "print(customers.isnull().sum())\n",
            "\n",
            "# Display cleaned data stats\n",
            "display(customers.head())\n",
            "print(customers.info())"
        ]

        for cell in ntbk['cells']:
            if cell['cell_type'] == 'code':
                source_str = "".join(cell['source'])
                if "# Load customers data again to see injected nulls" in source_str:
                    print("Found target cell. Replacing...")
                    cell['source'] = new_source
                    found = True
                    break
        
        if found:
            with open(notebook_path, 'w', encoding='utf-8') as f:
                json.dump(ntbk, f, indent=1)
            print(f"Successfully refactored {notebook_path}")
        else:
            print("Target cell not found for refactoring.")
            
    except Exception as e:
        print(f"Error updating notebook: {e}")

if __name__ == "__main__":
    notebook_path = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\notebooks\explorer.ipynb'
    refactor_notebook(notebook_path)
