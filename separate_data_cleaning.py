import json

def update_notebook_separation(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
        
        # We will replace the entire "Data Quality & Cleaning" section with new logic
        # 1. Start fresh lists of cells for this section
        new_cells_content = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 6. Data Quality & Cleaning\n",
                    "Separating 'Bad Data' (rows with missing values) from 'Good Data' (cleaned dataset)."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "def process_and_clean(filename, name):\n",
                    "    print(f\"--- Processing {name} ({filename}) ---\")\n",
                    "    df = load_raw(filename)\n",
                    "    \n",
                    "    # 1. Identify Bad Data (Raw with Nulls)\n",
                    "    bad_data_raw = df[df.isnull().any(axis=1)]\n",
                    "    print(f\"Bad Data (Raw rows with nulls): {len(bad_data_raw)} rows\")\n",
                    "    if not bad_data_raw.empty:\n",
                    "        display(bad_data_raw.head())\n",
                    "    \n",
                    "    # 2. Clean Data (Create Good Data)\n",
                    "    # We clean the ENTIRE dataset (both originally good and bad rows) to ensure consistency\n",
                    "    cleaned_df = df.copy()\n",
                    "    \n",
                    "    numeric_cols = cleaned_df.select_dtypes(include=['number']).columns\n",
                    "    categorical_cols = cleaned_df.select_dtypes(include=['object', 'category']).columns\n",
                    "    \n",
                    "    # Vectorized Filling\n",
                    "    if len(numeric_cols) > 0:\n",
                    "        cleaned_df[numeric_cols] = cleaned_df[numeric_cols].fillna(cleaned_df[numeric_cols].median())\n",
                    "    \n",
                    "    if len(categorical_cols) > 0:\n",
                    "        # Calculate mode for all, default to Unknown\n",
                    "        modes = cleaned_df[categorical_cols].mode().iloc[0] if not cleaned_df[categorical_cols].mode().empty else None\n",
                    "        if modes is not None:\n",
                    "             cleaned_df[categorical_cols] = cleaned_df[categorical_cols].fillna(modes)\n",
                    "        cleaned_df[categorical_cols] = cleaned_df[categorical_cols].fillna('Unknown')\n",
                    "        \n",
                    "    # 3. Report Good Data\n",
                    "    print(f\"Good Data (After Cleaning): {len(cleaned_df)} rows\")\n",
                    "    print(f\"Remaining Nulls: {cleaned_df.isnull().sum().sum()}\")\n",
                    "    display(cleaned_df.head())\n",
                    "    \n",
                    "    return cleaned_df\n",
                    "\n",
                    "# Process Customers\n",
                    "customers_clean = process_and_clean('customers.csv', 'Customers')"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Process Products\n",
                    "products_clean = process_and_clean('products.csv', 'Products')"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Process Store Sales Header\n",
                    "sales_header_clean = process_and_clean('store_sales_header.csv', 'Store Sales Header')"
                ]
            }
        ]
        
        # Remove old "Data Quality" cells and append new ones
        # Strategy: find the index where "## 6. Data Quality & Cleaning" starts, remove everything after, and append.
        
        cut_index = -1
        for i, cell in enumerate(ntbk['cells']):
            source = "".join(cell['source'])
            if "## 6. Data Quality & Cleaning" in source:
                cut_index = i
                break
        
        if cut_index != -1:
            print(f"Removing old cells starting from index {cut_index}...")
            ntbk['cells'] = ntbk['cells'][:cut_index]
            ntbk['cells'].extend(new_cells_content)
        else:
            print("Could not find section to replace. Appending new cells...")
            ntbk['cells'].extend(new_cells_content)

        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(ntbk, f, indent=1)
            
        print(f"Successfully updated {notebook_path}")

    except Exception as e:
        print(f"Error updating notebook: {e}")

if __name__ == "__main__":
    notebook_path = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\notebooks\explorer.ipynb'
    update_notebook_separation(notebook_path)
