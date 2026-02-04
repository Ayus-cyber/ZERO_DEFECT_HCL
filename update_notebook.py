import json

def add_cells_to_notebook(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
        
        new_cells = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 6. Data Quality & Cleaning\n",
                    "Checking for null values injected and cleaning them."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load customers data again to see injected nulls\n",
                    "customers = load_raw('customers.csv')\n",
                    "\n",
                    "print(\"Missing Values Before Cleaning:\")\n",
                    "print(customers.isnull().sum())\n",
                    "\n",
                    "# Handle missing values\n",
                    "# Fill numerical with median/0, categorical with mode/'Unknown'\n",
                    "\n",
                    "for col in customers.columns:\n",
                    "    if customers[col].isnull().sum() > 0:\n",
                    "        if customers[col].dtype == 'object':\n",
                    "            fill_val = customers[col].mode()[0] if not customers[col].mode().empty else 'Unknown'\n",
                    "            customers[col] = customers[col].fillna(fill_val)\n",
                    "        else:\n",
                    "            fill_val = customers[col].median()\n",
                    "            customers[col] = customers[col].fillna(fill_val)\n",
                    "\n",
                    "print(\"\\nMissing Values After Cleaning:\")\n",
                    "print(customers.isnull().sum())\n",
                    "\n",
                    "# Display cleaned data stats\n",
                    "display(customers.head())\n",
                    "print(customers.info())"
                ]
            }
        ]
        
        ntbk['cells'].extend(new_cells)
        
        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(ntbk, f, indent=1)
            
        print(f"Successfully added cells to {notebook_path}")
        
    except Exception as e:
        print(f"Error updating notebook: {e}")

if __name__ == "__main__":
    notebook_path = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\notebooks\explorer.ipynb'
    add_cells_to_notebook(notebook_path)
