import os
import pandas as pd
import numpy as np

raw_path = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence\data\raw\dataco_supply_chain_raw.csv"
proc_path = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence\data\processed\dataco_supply_chain_cleaned.csv"

df = pd.read_csv(raw_path)
print(f"Loaded raw dataset with {len(df)} rows.")

# 1. Deduplicate
df = df.drop_duplicates().reset_index(drop=True)

# 2. Trim string whitespace
text_cols = ['category_name', 'department_name', 'market', 'supplier_name', 'warehouse_name']
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

# 3. Invalid negative numbers
df['quantity'] = df['quantity'].abs()
df['unit_price'] = df['unit_price'].abs()
df['sales_amount'] = df['sales_amount'].abs()
df['discount_amount'] = df['discount_amount'].abs()

# 4. Impute missing
df['discount_amount'] = df['discount_amount'].fillna(0.00)
df['supplier_rating'] = df['supplier_rating'].fillna(df['supplier_rating'].median())
df['order_city'] = df['order_city'].fillna("Unknown City")

# 5. Date standardization & derived fields
df['order_date'] = pd.to_datetime(df['order_date'], format='mixed', errors='coerce').dt.strftime('%Y-%m-%d')
df['expected_delivery_date'] = pd.to_datetime(df['expected_delivery_date'], errors='coerce').dt.strftime('%Y-%m-%d')
df['actual_delivery_date'] = pd.to_datetime(df['actual_delivery_date'], errors='coerce').dt.strftime('%Y-%m-%d')

df['delay_days'] = (df['days_for_shipping_real'] - df['days_for_shipping_scheduled']).apply(lambda x: max(0, x))
df['stockout_risk'] = np.where(df['stock_quantity'] < df['reorder_level'], 1, 0)

def get_reorder_status(row):
    if row['stock_quantity'] <= row['safety_stock']:
        return "CRITICAL REORDER"
    elif row['stock_quantity'] < row['reorder_level']:
        return "REORDER NEEDED"
    else:
        return "OPTIMAL STOCK"

df['reorder_recommendation'] = df.apply(get_reorder_status, axis=1)
df['order_profit'] = df['sales_amount'] - df['discount_amount'] - (df['unit_cost'] * df['quantity'])

os.makedirs(os.path.dirname(proc_path), exist_ok=True)
df.to_csv(proc_path, index=False)
print(f"Cleaned dataset saved successfully to: {proc_path} with {len(df)} rows and {len(df.columns)} columns.")
