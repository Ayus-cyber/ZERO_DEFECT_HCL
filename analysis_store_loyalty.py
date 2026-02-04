import json

def add_store_loyalty_analysis(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
            
        new_cells = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 7. Analysis: Which Stores Attract More Loyal Customers?\n",
                    "Merging datasets to analyze customer loyalty distribution across stores."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# 1. Ensure we have clean dataframes (using valid rows from previous step)\n",
                    "# Note: In the previous step, we assigned clean dataframes to variables.\n",
                    "# If variables are lost, we assume we can re-run cleaning or just use the cleaned DataFrames returned.\n",
                    "# Let's re-load and clean to be safe and independent.\n",
                    "\n",
                    "cust_clean = process_and_clean('customers.csv', 'Customers (Re-load)')\n",
                    "sales_clean = process_and_clean('store_sales_header.csv', 'Sales (Re-load)')\n",
                    "\n",
                    "# Load stores (assuming it's small and clean, but let's check)\n",
                    "stores = load_raw('stores.csv')\n",
                    "\n",
                    "# 2. Merge Data\n",
                    "# Sales -> Customers (to get Loyalty Status)\n",
                    "# Sales -> Stores (to get Store Name)\n",
                    "\n",
                    "merged_df = sales_clean.merge(cust_clean, on='customer_id', how='left')\n",
                    "merged_df = merged_df.merge(stores, on='store_id', how='left')\n",
                    "\n",
                    "print(\"Merged Data Shape:\", merged_df.shape)\n",
                    "display(merged_df.head())\n",
                    "\n",
                    "# 3. Group by Store and Loyalty Status\n",
                    "# We want to count UNIQUE customers per store, per status.\n",
                    "loyalty_dist = merged_df.groupby(['store_name', 'loyalty_status'])['customer_id'].nunique().reset_index()\n",
                    "loyalty_dist.rename(columns={'customer_id': 'unique_customers'}, inplace=True)\n",
                    "\n",
                    "# 4. Visualize\n",
                    "plt.figure(figsize=(12, 6))\n",
                    "sns.barplot(data=loyalty_dist, x='store_name', y='unique_customers', hue='loyalty_status', palette='viridis')\n",
                    "plt.title('Customer Loyalty Distribution by Store')\n",
                    "plt.xticks(rotation=45)\n",
                    "plt.ylabel('Count of Unique Customers')\n",
                    "plt.xlabel('Store Name')\n",
                    "plt.legend(title='Loyalty Status')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            }
        ]
        
        ntbk['cells'].extend(new_cells)
        
        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(ntbk, f, indent=1)
            
        print(f"Successfully added analysis to {notebook_path}")

    except Exception as e:
        print(f"Error updating notebook: {e}")

if __name__ == "__main__":
    notebook_path = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\notebooks\explorer.ipynb'
    add_store_loyalty_analysis(notebook_path)
