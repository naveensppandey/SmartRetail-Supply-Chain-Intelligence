import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_supply_chain_dataset(num_records=15000, seed=42):
    random.seed(seed)
    np.random.seed(seed)

    print("Generating raw Retail Supply Chain dataset...")

    # Reference entities
    categories_departments = [
        ("Fitness Equipment", "Sports & Outdoors"),
        ("Consumer Electronics", "Electronics"),
        ("Men's Apparel", "Apparel & Fashion"),
        ("Women's Apparel", "Apparel & Fashion"),
        ("Home Appliances", "Home & Kitchen"),
        ("Footwear", "Apparel & Fashion"),
        ("Toys & Games", "Kids & Toys"),
        ("Office Supplies", "Office & Business"),
        ("Smartphones & Accessories", "Electronics"),
        ("Outdoor Gear", "Sports & Outdoors")
    ]

    suppliers_info = [
        (101, "Apex Logistics & Supply", "USA", 5, 4.8),
        (102, "Global Tech Sourcing", "China", 12, 4.2),
        (103, "EuroTrans Logistics", "Germany", 8, 4.6),
        (104, "Pacific Freight Solutions", "Vietnam", 14, 3.7),
        (105, "AmeriCraft Manufacturing", "USA", 4, 4.9),
        (106, "SinoExport Group", "China", 15, 3.5),
        (107, "Nordic Supply Systems", "Sweden", 7, 4.5),
        (108, "IndoPacific Goods", "India", 10, 4.1),
        (109, "LatAm Logistics Co", "Brazil", 9, 3.9),
        (110, "Britannia Trade Distributors", "UK", 6, 4.7)
    ]

    warehouses_info = [
        (201, "East Coast Logistics Hub", "New York, USA", 50000),
        (202, "Midwest Distribution Center", "Chicago, USA", 75000),
        (203, "West Coast Gateway Center", "Los Angeles, USA", 80000),
        (204, "European Central Depot", "Frankfurt, Germany", 60000),
        (205, "Asia-Pacific Sorting Hub", "Singapore", 90000)
    ]

    products_pool = []
    prod_id = 1001
    for cat_name, dept_name in categories_departments:
        for i in range(1, 6):
            unit_price = round(random.uniform(15.0, 450.0), 2)
            margin = random.uniform(0.2, 0.55)
            unit_cost = round(unit_price * (1 - margin), 2)
            reorder_level = random.randint(30, 150)
            safety_stock = int(reorder_level * 0.5)
            products_pool.append({
                "product_id": prod_id,
                "product_name": f"{cat_name} Item #{i}",
                "category_name": cat_name,
                "department_name": dept_name,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "reorder_level": reorder_level,
                "safety_stock": safety_stock
            })
            prod_id += 1

    cities_markets = [
        ("New York", "North America"), ("Los Angeles", "North America"), ("Chicago", "North America"),
        ("Houston", "North America"), ("Toronto", "North America"), ("London", "Europe"),
        ("Paris", "Europe"), ("Berlin", "Europe"), ("Madrid", "Europe"),
        ("Tokyo", "Asia-Pacific"), ("Sydney", "Asia-Pacific"), ("Singapore", "Asia-Pacific"),
        ("Sao Paulo", "LATAM"), ("Mexico City", "LATAM")
    ]

    start_date = datetime(2025, 1, 1)

    records = []
    for order_id_seq in range(10001, 10001 + num_records):
        prod = random.choice(products_pool)
        supplier = random.choice(suppliers_info)
        wh = random.choice(warehouses_info)
        city, market = random.choice(cities_markets)

        days_offset = random.randint(0, 365)
        order_dt = start_date + timedelta(days=days_offset)

        # Shipping logic
        sched_days = int(supplier[3] + random.randint(-1, 2))
        sched_days = max(2, sched_days)
        
        # Simulate delay
        delay_noise = int(np.random.choice([0, 1, 2, 3, 5, 8], p=[0.55, 0.20, 0.12, 0.08, 0.03, 0.02]))
        real_days = int(sched_days + delay_noise)
        
        exp_deliv_dt = order_dt + timedelta(days=sched_days)
        act_deliv_dt = order_dt + timedelta(days=real_days)
        late_risk = 1 if real_days > sched_days else 0

        qty = random.randint(1, 12)
        sales_amt = round(prod["unit_price"] * qty, 2)
        discount_rate = random.choice([0.0, 0.05, 0.10, 0.15, 0.20])
        discount_amt = round(sales_amt * discount_rate, 2)
        net_sales = sales_amt - discount_amt
        total_cost = round(prod["unit_cost"] * qty, 2)
        profit = round(net_sales - total_cost, 2)

        # Inventory simulation for warehouse product snapshot
        stock_qty = random.randint(10, 350)

        # Formatting dates with minor raw inconsistencies for Phase 3 cleaning
        if random.random() < 0.05:
            order_date_str = order_dt.strftime("%m/%d/%Y") # non-standard format
        else:
            order_date_str = order_dt.strftime("%Y-%m-%d")

        # Whitespace padding for category
        cat_str = f"  {prod['category_name']}  " if random.random() < 0.04 else prod['category_name']

        # Missing values (NaN)
        disc_val = None if random.random() < 0.02 else discount_amt
        city_val = None if random.random() < 0.01 else city
        rating_val = None if random.random() < 0.03 else supplier[4]

        # Invalid price/quantity injection for cleaning validation (0.3% of rows)
        if random.random() < 0.003:
            sales_amt = -sales_amt
        if random.random() < 0.003:
            qty = -qty

        records.append({
            "order_id": f"ORD-{order_id_seq}",
            "order_date": order_date_str,
            "customer_id": f"CUST-{random.randint(5001, 8000)}",
            "market": market,
            "order_city": city_val,
            "order_country": "USA" if market == "North America" else "International",
            "product_id": prod["product_id"],
            "product_name": prod["product_name"],
            "category_name": cat_str,
            "department_name": prod["department_name"],
            "unit_price": prod["unit_price"],
            "unit_cost": prod["unit_cost"],
            "quantity": qty,
            "sales_amount": sales_amt,
            "discount_amount": disc_val,
            "order_profit": profit,
            "warehouse_id": wh[0],
            "warehouse_name": wh[1],
            "stock_quantity": stock_qty,
            "reorder_level": prod["reorder_level"],
            "safety_stock": prod["safety_stock"],
            "supplier_id": supplier[0],
            "supplier_name": supplier[1],
            "days_for_shipping_scheduled": sched_days,
            "days_for_shipping_real": real_days,
            "expected_delivery_date": exp_deliv_dt.strftime("%Y-%m-%d"),
            "actual_delivery_date": act_deliv_dt.strftime("%Y-%m-%d"),
            "late_delivery_risk": late_risk,
            "supplier_rating": rating_val
        })

    df = pd.DataFrame(records)

    # Inject duplicate records (~1.2% duplicates) for cleaning stage
    duplicate_rows = df.sample(frac=0.012, random_state=42)
    df = pd.concat([df, duplicate_rows], ignore_index=True)

    print(f"Generated Raw Dataset with {len(df)} rows and {len(df.columns)} columns.")
    return df, pd.DataFrame(products_pool), pd.DataFrame(suppliers_info, columns=["supplier_id", "supplier_name", "country", "lead_time_days", "supplier_rating"]), pd.DataFrame(warehouses_info, columns=["warehouse_id", "warehouse_name", "location", "capacity"])

if __name__ == "__main__":
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    raw_dir = os.path.join(base_dir, "data", "raw")
    ref_dir = os.path.join(base_dir, "data", "reference")
    
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(ref_dir, exist_ok=True)

    df_raw, df_prod, df_supp, df_wh = generate_supply_chain_dataset(num_records=15000)

    raw_path = os.path.join(raw_dir, "dataco_supply_chain_raw.csv")
    df_raw.to_csv(raw_path, index=False)
    print(f"Saved raw dataset to: {raw_path}")

    # Reference tables
    df_prod.to_csv(os.path.join(ref_dir, "dim_product_ref.csv"), index=False)
    df_supp.to_csv(os.path.join(ref_dir, "dim_supplier_ref.csv"), index=False)
    df_wh.to_csv(os.path.join(ref_dir, "dim_warehouse_ref.csv"), index=False)
    print("Saved reference tables to data/reference/.")
