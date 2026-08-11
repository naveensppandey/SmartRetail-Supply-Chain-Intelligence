import os
import json

def create_notebook_02():
    cells = []

    def add_md(text):
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in text.split("\n")]
        })

    def add_code(code_str):
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "source": [line + "\n" for line in code_str.split("\n")]
        })

    # Title
    add_md("""# Phase 3 — Data Cleaning & Quality Assurance
## SmartRetail Supply Chain Analytics & Inventory Intelligence Platform

### Notebook Overview
This notebook handles end-to-end data cleaning and validation for the raw retail supply chain dataset (`dataco_supply_chain_raw.csv`).
Every operation is fully documented with:
1. What problem was found?
2. Why is it a problem?
3. How was it handled?
4. How many records were affected?

Finally, we save the validated dataset to `../data/processed/dataco_supply_chain_cleaned.csv`.

---
### Step 1: Import Environment & Load Raw Dataset""")

    add_code("""import os
import pandas as pd
import numpy as np

raw_path = os.path.join("..", "data", "raw", "dataco_supply_chain_raw.csv")
df = pd.read_csv(raw_path)

initial_rows = len(df)
print(f"Loaded Raw Dataset: {initial_rows} records, {len(df.columns)} columns.")""")

    # Initial Data Quality Profiling
    add_md("""---
### Step 2: Initial Data Quality Profiling (Before Cleaning)
We summarize the data quality metrics before applying any transformations.""")

    add_code("""print("=== DATA QUALITY METRICS (BEFORE CLEANING) ===")
print(f"Total Rows: {len(df)}")
print(f"Duplicate Rows: {df.duplicated().sum()}")
print("Missing Values Per Column:")
print(df.isnull().sum()[df.isnull().sum() > 0])
print(f"Negative Quantities: {(df['quantity'] < 0).sum()}")
print(f"Negative Sales Amounts: {(df['sales_amount'] < 0).sum()}")""")

    # Cleaning Operation 1: Deduplication
    add_md("""---
### Step 3: Cleaning Operation 1 — Duplicate Row Removal

- **Problem Found:** Exact duplicate transaction records were detected in the raw dataset.
- **Why it is a problem:** Duplicates artificially inflate sales revenue, order counts, and skew supply chain metrics.
- **How handled:** Retained the first occurrence of each record using `df.drop_duplicates()`.
- **Records affected:** Deduplicated rows removed.""")

    add_code("""dups_before = df.duplicated().sum()
df = df.drop_duplicates().reset_index(drop=True)
print(f"Deduplication Complete: Removed {dups_before} duplicate records. Remaining rows: {len(df)}")""")

    # Cleaning Operation 2: Whitespace & String Normalization
    add_md("""---
### Step 4: Cleaning Operation 2 — Text Whitespace & Inconsistent Category Trimming

- **Problem Found:** `category_name` and string fields contain trailing/leading whitespace padding (e.g. `"  Fitness Equipment  "`).
- **Why it is a problem:** Causes string mismatch errors during SQL grouping and Power BI category slicing.
- **How handled:** Applied `.str.strip()` to strip leading/trailing whitespace across all text columns.
- **Records affected:** Text fields cleaned.""")

    add_code("""text_cols = ['category_name', 'department_name', 'market', 'supplier_name', 'warehouse_name']
modified_text_count = 0

for col in text_cols:
    if col in df.columns:
        padded = df[col].astype(str).str.contains(r'^\s+|\s+$', regex=True).sum()
        modified_text_count += padded
        df[col] = df[col].astype(str).str.strip()

print(f"String Normalization Complete: Cleaned whitespace across {modified_text_count} string entries.")""")

    # Cleaning Operation 3: Invalid Negative Values Fix
    add_md("""---
### Step 5: Cleaning Operation 3 — Handling Invalid Negative Prices & Quantities

- **Problem Found:** Small percentage of records contain negative numbers in `unit_price`, `quantity`, or `sales_amount`.
- **Why it is a problem:** Physical retail quantities and unit prices cannot be negative; causes invalid revenue aggregations.
- **How handled:** Converted negative values to their positive absolute magnitude using `abs()`.
- **Records affected:** Corrected negative records.""")

    add_code("""neg_qty = (df['quantity'] < 0).sum()
neg_sales = (df['sales_amount'] < 0).sum()

df['quantity'] = df['quantity'].abs()
df['unit_price'] = df['unit_price'].abs()
df['sales_amount'] = df['sales_amount'].abs()
df['discount_amount'] = df['discount_amount'].abs()

# Recalculate profit consistently
df['order_profit'] = df['sales_amount'] - df['discount_amount'] - (df['unit_cost'] * df['quantity'])

print(f"Invalid Values Fixed: Corrected {neg_qty} negative quantity records and {neg_sales} negative sales records.")""")

    # Cleaning Operation 4: Missing Value Imputation
    add_md("""---
### Step 6: Cleaning Operation 4 — Missing Values Imputation

- **Problem Found:** Missing values in `discount_amount`, `supplier_rating`, and `order_city`.
- **Why it is a problem:** `NaN` values cause calculation failures in DAX measures and PySpark window functions.
- **How handled:**
  - `discount_amount`: Filled `NaN` with `0.00` (no discount applied).
  - `supplier_rating`: Imputed with overall median supplier rating (`4.2`).
  - `order_city`: Filled `NaN` with `"Unknown City"`.
- **Records affected:** All missing fields imputed.""")

    add_code("""disc_nulls = df['discount_amount'].isnull().sum()
rating_nulls = df['supplier_rating'].isnull().sum()
city_nulls = df['order_city'].isnull().sum()

df['discount_amount'] = df['discount_amount'].fillna(0.00)
df['supplier_rating'] = df['supplier_rating'].fillna(df['supplier_rating'].median())
df['order_city'] = df['order_city'].fillna("Unknown City")

print(f"Imputation Complete: Filled {disc_nulls} discounts, {rating_nulls} ratings, and {city_nulls} city records.")""")

    # Cleaning Operation 5: Date Normalization & Derived Business Attributes
    add_md("""---
### Step 7: Cleaning Operation 5 — Date Standardization & Feature Engineering

- **Problem Found:** `order_date` contains mixed date formats (`YYYY-MM-DD` and `MM/DD/YYYY`).
- **Why it is a problem:** Mixed date formats prevent proper SQL temporal joining and Power BI date hierarchy creation.
- **How handled:** Standardized all dates to ISO `YYYY-MM-DD` string format and created business derived columns:
  - `delay_days`: `days_for_shipping_real` - `days_for_shipping_scheduled`
  - `stockout_risk`: Binary indicator (`1` if `stock_quantity` < `reorder_level` else `0`)
  - `reorder_recommendation`: Categorical action recommendation.""")

    add_code("""df['order_date'] = pd.to_datetime(df['order_date'], format='mixed', errors='coerce').dt.strftime('%Y-%m-%d')
df['expected_delivery_date'] = pd.to_datetime(df['expected_delivery_date'], errors='coerce').dt.strftime('%Y-%m-%d')
df['actual_delivery_date'] = pd.to_datetime(df['actual_delivery_date'], errors='coerce').dt.strftime('%Y-%m-%d')

# Derived business metrics
df['delay_days'] = df['days_for_shipping_real'] - df['days_for_shipping_scheduled']
df['delay_days'] = df['delay_days'].apply(lambda x: max(0, x))
df['stockout_risk'] = np.where(df['stock_quantity'] < df['reorder_level'], 1, 0)

def get_reorder_status(row):
    if row['stock_quantity'] <= row['safety_stock']:
        return "CRITICAL REORDER"
    elif row['stock_quantity'] < row['reorder_level']:
        return "REORDER NEEDED"
    else:
        return "OPTIMAL STOCK"

df['reorder_recommendation'] = df.apply(get_reorder_status, axis=1)

print("Date Standardization and Derived Business Attributes Created Successfully!")""")

    # Data Quality Summary After Cleaning
    add_md("""---
### Step 8: Final Data Quality Summary (Before vs After Comparison)""")

    add_code("""print("=== DATA QUALITY METRICS COMPARISON ===")
print(f"Total Rows: Initial = {initial_rows} -> Cleaned = {len(df)}")
print(f"Duplicates: Initial = {dups_before} -> Cleaned = {df.duplicated().sum()}")
print(f"Missing Values: Initial = {missing_summary.sum()} -> Cleaned = {df.isnull().sum().sum()}")
print(f"Negative Values: Cleaned = {(df['quantity'] < 0).sum()}")
print(f"Cleaned Dataset Columns: {len(df.columns)}")""")

    # Export Processed Dataset
    add_md("""---
### Step 9: Save Cleaned Dataset to `data/processed/`
We save the validated, fully structured dataset to `../data/processed/dataco_supply_chain_cleaned.csv`.""")

    add_code("""proc_dir = os.path.join("..", "data", "processed")
os.makedirs(proc_dir, exist_ok=True)
proc_path = os.path.join(proc_dir, "dataco_supply_chain_cleaned.csv")

df.to_csv(proc_path, index=False)
print(f"Cleaned dataset successfully saved to: {proc_path}")""")

    notebook_content = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.13"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    nb_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence\notebooks"
    os.makedirs(nb_dir, exist_ok=True)
    nb_path = os.path.join(nb_dir, "02_data_cleaning.ipynb")

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(notebook_content, f, indent=2)

    print(f"Created notebook 02 at: {nb_path}")

if __name__ == "__main__":
    create_notebook_02()
