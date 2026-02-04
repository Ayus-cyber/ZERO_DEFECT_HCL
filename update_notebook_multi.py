import json

def update_notebook_multi(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
        
        # New cells for Products and Store Sales cleaning
        new_cells = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### Products Data Cleaning"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load products data\n",
                    "products = load_raw('products.csv')\n",
                    "\n",
                    "print(\"Products Missing Values Before Cleaning:\")\n",
                    "print(products.isnull().sum())\n",
                    "\n",
                    "# Clean using vectorized approach\n",
                    "numeric_cols = products.select_dtypes(include=['number']).columns\n",
                    "categorical_cols = products.select_dtypes(include=['object', 'category']).columns\n",
                    "\n",
                    "if len(numeric_cols) > 0:\n",
                    "    products[numeric_cols] = products[numeric_cols].fillna(products[numeric_cols].median())\n",
                    "\n",
                    "if len(categorical_cols) > 0:\n",
                    "    modes = products[categorical_cols].mode().iloc[0]\n",
                    "    products[categorical_cols] = products[categorical_cols].fillna(modes).fillna('Unknown')\n",
                    "\n",
                    "print(\"\\nProducts Missing Values After Cleaning:\")\n",
                    "print(products.isnull().sum())\n",
                    "display(products.head())"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### Store Sales Header Data Cleaning"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load store sales header data\n",
                    "sales_header = load_raw('store_sales_header.csv')\n",
                    "\n",
                    "print(\"Sales Header Missing Values Before Cleaning:\")\n",
                    "print(sales_header.isnull().sum())\n",
                    "\n",
                    "# Clean using vectorized approach\n",
                    "numeric_cols = sales_header.select_dtypes(include=['number']).columns\n",
                    "categorical_cols = sales_header.select_dtypes(include=['object', 'category']).columns\n",
                    "\n",
                    "if len(numeric_cols) > 0:\n",
                    "    sales_header[numeric_cols] = sales_header[numeric_cols].fillna(sales_header[numeric_cols].median())\n",
                    "\n",
                    "if len(categorical_cols) > 0:\n",
                    "    modes = sales_header[categorical_cols].mode().iloc[0]\n",
                    "    sales_header[categorical_cols] = sales_header[categorical_cols].fillna(modes).fillna('Unknown')\n",
                    "\n",
                    "print(\"\\nSales Header Missing Values After Cleaning:\")\n",
                    "print(sales_header.isnull().sum())\n",
                    "display(sales_header.head())"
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
    update_notebook_multi(notebook_path)
