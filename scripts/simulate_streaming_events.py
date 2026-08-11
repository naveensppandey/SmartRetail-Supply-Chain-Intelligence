import os
import time
import pandas as pd

def generate_micro_batch_events():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    input_dir = os.path.join(base_dir, "streaming", "input")

    os.makedirs(input_dir, exist_ok=True)

    df = pd.read_csv(proc_csv)

    selected_cols = [
        "order_id", "order_date", "product_id", "product_name", "category_name",
        "quantity", "sales_amount", "order_profit", "warehouse_name",
        "stock_quantity", "reorder_level", "safety_stock", "supplier_name", "delay_days"
    ]

    df_stream_data = df[selected_cols]

    # Split into 5 micro-batches
    batch_size = 500
    print("Generating simulated streaming micro-batch event files...")
    for i in range(5):
        batch_df = df_stream_data.iloc[i * batch_size : (i + 1) * batch_size]
        batch_file = os.path.join(input_dir, f"event_batch_{i+1}.csv")
        batch_df.to_csv(batch_file, index=False)
        print(f"Created event file: event_batch_{i+1}.csv with {len(batch_df)} rows")

if __name__ == "__main__":
    generate_micro_batch_events()
