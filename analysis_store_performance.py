import json

def add_store_performance_analysis(notebook_path):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            ntbk = json.load(f)
            
        new_cells = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 8. Analysis: Which Stores are Underperforming?\n",
                    "Analyzing total revenue and transaction counts per store to identify low performers."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# 1. Aggregating Sales by Store\n",
                    "# We use the 'merged_df' from the previous step which already has sales + store info.\n",
                    "# If merged_df is missing, we re-create it locally.\n",
                    "\n",
                    "if 'merged_df' not in locals():\n",
                    "    sales_clean = process_and_clean('store_sales_header.csv', 'Sales (Re-load)')\n",
                    "    stores = load_raw('stores.csv')\n",
                    "    # Check merge keys. stores.csv likely has 'store_id', sales has 'store_id'.\n",
                    "    merged_df = sales_clean.merge(stores, on='store_id', how='left')\n",
                    "\n",
                    "# Group by Store Name and calculate metrics\n",
                    "store_perf = merged_df.groupby('store_name').agg(\n",
                    "    Total_Revenue=('total_amount', 'sum'),\n",
                    "    Total_Transactions=('transaction_id', 'count')\n",
                    ").reset_index()\n",
                    "\n",
                    "# Sort by Revenue Ascending to see worst performers first\n",
                    "store_perf = store_perf.sort_values(by='Total_Revenue', ascending=True)\n",
                    "\n",
                    "print(\"Store Performance (Ranked by Revenue):\")\n",
                    "display(store_perf)\n",
                    "\n",
                    "# 2. Visualization: Revenue per Store\n",
                    "plt.figure(figsize=(12, 6))\n",
                    "sns.barplot(data=store_perf, x='store_name', y='Total_Revenue', palette='Reds_d')\n",
                    "plt.title('Total Revenue by Store (Lower is Worse)')\n",
                    "plt.xticks(rotation=45)\n",
                    "plt.ylabel('Total Revenue ($)')\n",
                    "plt.xlabel('Store Name')\n",
                    "plt.show()\n",
                    "\n",
                    "# 3. Visualization: Transaction Count per Store\n",
                    "plt.figure(figsize=(12, 6))\n",
                    "sns.barplot(data=store_perf, x='store_name', y='Total_Transactions', palette='Blues_d')\n",
                    "plt.title('Total Transactions by Store')\n",
                    "plt.xticks(rotation=45)\n",
                    "plt.ylabel('Number of Transactions')\n",
                    "plt.xlabel('Store Name')\n",
                    "plt.show()"
                ]
            }
        ]
        
        ntbk['cells'].extend(new_cells)
        
        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(ntbk, f, indent=1)
            
        print(f"Successfully added performance analysis to {notebook_path}")

    except Exception as e:
        print(f"Error updating notebook: {e}")

if __name__ == "__main__":
    notebook_path = r'c:\Users\91823\Desktop\hackthon (4)\hackthon\notebooks\explorer.ipynb'
    add_store_performance_analysis(notebook_path)
