import os
import sqlite3
import pandas as pd

def build_sqlite_database():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    db_path = os.path.join(base_dir, "sql", "RetailSupplyChainDB.db")

    print(f"Building local database at: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Load cleaned dataset
    df = pd.read_csv(proc_csv)

    # 1. DimCategory
    dim_cat = df[['category_name', 'department_name']].drop_duplicates().reset_index(drop=True)
    dim_cat['category_id'] = range(1, len(dim_cat) + 1)
    dim_cat.to_sql('DimCategory', conn, if_exists='replace', index=False)

    # 2. DimProduct
    dim_prod = df[['product_id', 'product_name', 'category_name', 'department_name', 'unit_price', 'unit_cost', 'reorder_level', 'safety_stock']].drop_duplicates(subset=['product_id']).reset_index(drop=True)
    dim_prod.to_sql('DimProduct', conn, if_exists='replace', index=False)

    # 3. DimSupplier
    dim_supp = df[['supplier_id', 'supplier_name', 'days_for_shipping_scheduled', 'supplier_rating']].drop_duplicates(subset=['supplier_id']).reset_index(drop=True)
    dim_supp.columns = ['supplier_id', 'supplier_name', 'lead_time_days', 'supplier_rating']
    dim_supp['country'] = 'International'
    dim_supp.to_sql('DimSupplier', conn, if_exists='replace', index=False)

    # 4. DimWarehouse
    dim_wh = df[['warehouse_id', 'warehouse_name']].drop_duplicates(subset=['warehouse_id']).reset_index(drop=True)
    dim_wh['location'] = 'Regional Hub'
    dim_wh['capacity'] = 75000
    dim_wh.to_sql('DimWarehouse', conn, if_exists='replace', index=False)

    # 5. DimDate
    df['order_date_dt'] = pd.to_datetime(df['order_date'])
    dates = pd.date_range(df['order_date_dt'].min(), df['order_date_dt'].max())
    dim_date = pd.DataFrame({
        'date_key': dates.strftime('%Y%m%d').astype(int),
        'full_date': dates.strftime('%Y-%m-%d'),
        'year_num': dates.year,
        'quarter_num': dates.quarter,
        'month_num': dates.month,
        'month_name': dates.strftime('%B'),
        'week_num': dates.isocalendar().week,
        'day_of_week_num': dates.dayofweek + 1,
        'day_name': dates.strftime('%A'),
        'is_weekend': dates.dayofweek.isin([5, 6]).astype(int)
    })
    dim_date.to_sql('DimDate', conn, if_exists='replace', index=False)

    # 6. FactSales
    df['date_key'] = pd.to_datetime(df['order_date']).dt.strftime('%Y%m%d').astype(int)
    fact_sales = df[['order_id', 'order_date', 'date_key', 'customer_id', 'market', 'order_city', 'order_country',
                     'product_id', 'warehouse_id', 'supplier_id', 'quantity', 'sales_amount', 'discount_amount', 'order_profit']]
    fact_sales.to_sql('FactSales', conn, if_exists='replace', index=False)

    # 7. FactInventory
    fact_inv = df[['product_id', 'warehouse_id', 'stock_quantity', 'reorder_level', 'safety_stock', 'stockout_risk', 'reorder_recommendation']].drop_duplicates(subset=['product_id', 'warehouse_id']).reset_index(drop=True)
    fact_inv['snapshot_date'] = '2025-12-31'
    fact_inv.to_sql('FactInventory', conn, if_exists='replace', index=False)

    # 8. FactSupplierDelivery
    fact_deliv = df[['order_id', 'supplier_id', 'order_date', 'expected_delivery_date', 'actual_delivery_date',
                     'days_for_shipping_scheduled', 'days_for_shipping_real', 'delay_days', 'late_delivery_risk']]
    fact_deliv.columns = ['order_id', 'supplier_id', 'order_date', 'expected_delivery_date', 'actual_delivery_date',
                          'days_scheduled', 'days_real', 'delay_days', 'late_delivery_risk']
    fact_deliv.to_sql('FactSupplierDelivery', conn, if_exists='replace', index=False)

    conn.commit()
    print("Database built & populated successfully!")
    
    # Test query execution
    cursor.execute("SELECT COUNT(*) FROM FactSales")
    print(f"FactSales Count: {cursor.fetchone()[0]}")
    cursor.execute("SELECT COUNT(*) FROM DimProduct")
    print(f"DimProduct Count: {cursor.fetchone()[0]}")

    conn.close()

if __name__ == "__main__":
    build_sqlite_database()
