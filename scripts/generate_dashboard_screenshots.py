import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def generate_screenshots():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    shots_dir = os.path.join(base_dir, "screenshots")
    os.makedirs(shots_dir, exist_ok=True)

    df = pd.read_csv(proc_csv)
    df['order_date_dt'] = pd.to_datetime(df['order_date'])

    # Style configuration
    plt.style.use('dark_background')
    accent_blue = "#00d2ff"
    accent_green = "#00e676"
    accent_purple = "#7c4dff"
    accent_orange = "#ff9100"

    # PAGE 1: Executive Overview
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle("PAGE 1 — EXECUTIVE OVERVIEW DASHBOARD", fontsize=16, fontweight='bold', color=accent_blue)

    # Monthly Trend
    monthly = df.set_index('order_date_dt').resample('M')['sales_amount'].sum().reset_index()
    axes[0, 0].plot(monthly['order_date_dt'], monthly['sales_amount'] / 1e3, color=accent_blue, marker='o', linewidth=2.5)
    axes[0, 0].set_title("Monthly Revenue Trend ($K)", color='white')
    axes[0, 0].grid(True, alpha=0.2)

    # Category Revenue Share
    cat_rev = df.groupby('category_name')['sales_amount'].sum().sort_values(ascending=True)
    axes[0, 1].barh(cat_rev.index, cat_rev.values / 1e3, color=accent_purple)
    axes[0, 1].set_title("Revenue by Product Category ($K)", color='white')

    # Market Share
    mkt_rev = df.groupby('market')['sales_amount'].sum()
    axes[1, 0].pie(mkt_rev, labels=mkt_rev.index, autopct='%1.1f%%', colors=['#00d2ff', '#00e676', '#ff9100', '#7c4dff'])
    axes[1, 0].set_title("Regional Market Revenue Share", color='white')

    # Stock Status Distribution
    stock_dist = df['reorder_recommendation'].value_counts()
    axes[1, 1].bar(stock_dist.index, stock_dist.values, color=[accent_green, accent_orange, '#ff5252'])
    axes[1, 1].set_title("Inventory Stock Status Distribution", color='white')

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "01_executive_overview.png"), dpi=150)
    plt.close()

    # PAGE 2: Sales Performance
    fig, axes = plt.subplots(2, 1, figsize=(14, 8))
    fig.suptitle("PAGE 2 — SALES PERFORMANCE ANALYTICS", fontsize=16, fontweight='bold', color=accent_green)

    top10_prod = df.groupby('product_name')['sales_amount'].sum().sort_values(ascending=False).head(10)
    axes[0].barh(top10_prod.index[::-1], top10_prod.values[::-1] / 1e3, color=accent_green)
    axes[0].set_title("Top 10 Products by Sales Revenue ($K)", color='white')

    df['month_name'] = df['order_date_dt'].dt.strftime('%b')
    dept_sales = df.groupby(['month_name', 'department_name'])['sales_amount'].sum().unstack()
    dept_sales.plot(kind='bar', stacked=True, ax=axes[1], colormap='viridis')
    axes[1].set_title("Monthly Department Sales Contribution", color='white')
    axes[1].legend(loc='upper right')

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "02_sales_performance.png"), dpi=150)
    plt.close()

    # PAGE 3: Inventory Intelligence
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("PAGE 3 — INVENTORY INTELLIGENCE & STOCKOUT RISK", fontsize=16, fontweight='bold', color=accent_orange)

    cat_stock = df.groupby('category_name')[['stock_quantity', 'reorder_level']].mean()
    cat_stock.plot(kind='bar', ax=axes[0], color=[accent_blue, accent_orange])
    axes[0].set_title("Average Stock Quantity vs Reorder Level by Category", color='white')
    axes[0].tick_params(axis='x', rotation=45)

    wh_risk = df.groupby('warehouse_name')['stockout_risk'].sum()
    axes[1].pie(wh_risk, labels=wh_risk.index, autopct='%1.1f%%', colors=['#ff5252', '#ff9100', '#7c4dff', '#00d2ff', '#00e676'])
    axes[1].set_title("Low Stock Risk Frequency by Warehouse", color='white')

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "03_inventory_intelligence.png"), dpi=150)
    plt.close()

    # PAGE 4: Supplier Performance
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("PAGE 4 — SUPPLIER PERFORMANCE & DELAY MONITOR", fontsize=16, fontweight='bold', color=accent_purple)

    supp_delays = df.groupby('supplier_name')['delay_days'].mean().sort_values(ascending=False)
    axes[0].barh(supp_delays.index, supp_delays.values, color='#ff5252')
    axes[0].set_title("Average Delivery Delay (Days) by Vendor", color='white')

    supp_risk = df.groupby('supplier_name')['late_delivery_risk'].mean() * 100
    axes[1].bar(supp_risk.index, supp_risk.values, color=accent_purple)
    axes[1].set_title("Late Delivery Risk Rate (%) by Vendor", color='white')
    axes[1].tick_params(axis='x', rotation=45)

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "04_supplier_performance.png"), dpi=150)
    plt.close()

    # PAGE 5: Warehouse Analytics
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle("PAGE 5 — WAREHOUSE FULFILLMENT & CAPACITY ANALYTICS", fontsize=16, fontweight='bold', color=accent_blue)

    wh_perf = df.groupby('warehouse_name')[['sales_amount', 'order_profit']].sum() / 1e3
    wh_perf.plot(kind='bar', ax=ax, color=[accent_blue, accent_green])
    ax.set_title("Revenue ($K) & Profit ($K) Fulfilled per Warehouse Hub", color='white')
    ax.tick_params(axis='x', rotation=30)

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "05_warehouse_analytics.png"), dpi=150)
    plt.close()

    # PAGE 6: Product Drill-Down
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle("PAGE 6 — PRODUCT DRILL-DOWN CARD (EXAMPLE: Fitness Equipment Item #1)", fontsize=16, fontweight='bold', color=accent_green)

    sample_prod = df[df['product_name'] == 'Fitness Equipment Item #1']
    prod_monthly = sample_prod.set_index('order_date_dt').resample('M')['sales_amount'].sum().reset_index()
    ax.plot(prod_monthly['order_date_dt'], prod_monthly['sales_amount'], color=accent_green, marker='s', linewidth=2.5)
    ax.set_title("Historical Monthly Revenue Trend ($)", color='white')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(shots_dir, "06_product_drilldown.png"), dpi=150)
    plt.close()

    print(f"Generated 6 dashboard screenshots in: {shots_dir}")

if __name__ == "__main__":
    generate_screenshots()
