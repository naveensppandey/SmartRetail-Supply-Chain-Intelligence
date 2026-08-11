import os
import json
import pandas as pd
import matplotlib.pyplot as plt

def build_simple_dashboard():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    shots_dir = os.path.join(base_dir, "screenshots")
    out_html = os.path.join(base_dir, "powerbi", "dashboard.html")

    os.makedirs(shots_dir, exist_ok=True)
    df = pd.read_csv(proc_csv)

    # Compute key numbers from cleaned dataset
    total_rev = df['sales_amount'].sum()
    avg_order_val = df['sales_amount'].mean()
    avg_rating = df['supplier_rating'].mean()

    late_count = (df['late_delivery_risk'] == 1).sum()
    ontime_count = len(df) - late_count
    late_pct = round((late_count / len(df)) * 100, 1)
    ontime_pct = round(100 - late_pct, 1)

    # Category aggregations
    cat_agg = df.groupby('category_name').agg(
        revenue=('sales_amount', 'sum'),
        sales_qty=('quantity', 'sum')
    ).sort_values('revenue', ascending=False).reset_index()

    cat_names = cat_agg['category_name'].tolist()[:5]
    cat_revs = [round(v / 1e3, 1) for v in cat_agg['revenue'].tolist()[:5]] # in $K
    cat_qtys = cat_agg['sales_qty'].tolist()[:5]

    # Market aggregations
    mkt_agg = df.groupby('market').agg(
        revenue=('sales_amount', 'sum'),
        sales_qty=('quantity', 'sum')
    ).sort_values('revenue', ascending=False).reset_index()

    mkt_names = mkt_agg['market'].tolist()
    mkt_revs = [round(v / 1e3, 1) for v in mkt_agg['revenue'].tolist()]
    mkt_qtys = mkt_agg['sales_qty'].tolist()

    # -------------------------------------------------------------------------
    # 1. Generate HTML Dashboard (Single Page, Simple & Realistic layout)
    # -------------------------------------------------------------------------
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SmartRetail Supply Chain Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Segoe+UI:wght@400;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-color: #f4f5f9;
            --header-bg: #d81b60; /* Pinkish-magenta matching sample */
            --card-border: #d0c8e4;
            --card-shadow: 0 4px 12px rgba(150, 100, 180, 0.12);
            --primary-purple: #4a148c;
            --bar-blue: #0d47a1;
            --pie-pink: #ec407a;
            --pie-blue: #1e88e5;
            --text-dark: #2c3e50;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Arial, sans-serif;
        }}

        body {{
            background-color: var(--bg-color);
            padding: 20px;
            display: flex;
            justify-content: center;
        }}

        .dashboard-container {{
            width: 1200px;
            background: #ffffff;
            border-radius: 20px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
            border: 2px solid var(--card-border);
            overflow: hidden;
            padding: 20px;
        }}

        /* Header Banner */
        .header-banner {{
            background: var(--header-bg);
            color: #ffffff;
            text-align: center;
            padding: 16px;
            border-radius: 14px;
            margin-bottom: 20px;
        }}

        .header-banner h1 {{
            font-size: 2rem;
            font-weight: 700;
            letter-spacing: 0.5px;
        }}

        /* Dashboard Layout Grid */
        .main-layout {{
            display: grid;
            grid-template-columns: 240px 1fr;
            gap: 20px;
        }}

        /* Left Slicer Panel */
        .slicer-panel {{
            background: #ffffff;
            border: 2px solid var(--card-border);
            border-radius: 16px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: var(--card-shadow);
        }}

        .slicer-group {{
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}

        .slicer-label {{
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-dark);
        }}

        .slicer-btn-group {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 6px;
        }}

        .slicer-btn {{
            background: #f8f9fa;
            border: 1px solid #ccc;
            border-radius: 6px;
            padding: 6px 4px;
            font-size: 0.75rem;
            text-align: center;
            cursor: pointer;
            color: #333;
        }}

        .slicer-btn.active {{
            background: #e1bee7;
            border-color: var(--primary-purple);
            color: var(--primary-purple);
            font-weight: 600;
        }}

        .slicer-list {{
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}

        .slicer-item {{
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            padding: 6px 10px;
            font-size: 0.8rem;
            color: #444;
        }}

        .slicer-radio {{
            display: flex;
            flex-direction: column;
            gap: 6px;
            font-size: 0.78rem;
            color: #555;
        }}

        /* Right Content Canvas */
        .canvas-area {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}

        /* Top KPI Row */
        .kpi-row {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
        }}

        .kpi-box {{
            background: #ffffff;
            border: 2px solid var(--card-border);
            border-radius: 14px;
            padding: 16px;
            text-align: center;
            box-shadow: var(--card-shadow);
        }}

        .kpi-val {{
            font-size: 2.2rem;
            font-weight: 700;
            color: var(--primary-purple);
            margin-bottom: 4px;
        }}

        .kpi-lbl {{
            font-size: 0.9rem;
            font-weight: 600;
            color: #555;
        }}

        /* Middle Charts Row */
        .middle-row {{
            display: grid;
            grid-template-columns: 1fr 1.2fr 1.2fr;
            gap: 16px;
        }}

        .chart-box {{
            background: #ffffff;
            border: 2px solid var(--card-border);
            border-radius: 14px;
            padding: 14px;
            box-shadow: var(--card-shadow);
        }}

        .chart-title {{
            font-size: 0.85rem;
            font-weight: 700;
            color: var(--primary-purple);
            margin-bottom: 10px;
        }}

        .chart-container {{
            position: relative;
            height: 180px;
            width: 100%;
        }}

        /* Bottom Charts Row */
        .bottom-row {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
        }}
    </style>
</head>
<body>

    <div class="dashboard-container">
        <!-- Header -->
        <div class="header-banner">
            <h1>SmartRetail Supply Chain Dashboard</h1>
        </div>

        <div class="main-layout">
            <!-- Left Slicer Panel -->
            <div class="slicer-panel">
                <div class="slicer-group">
                    <div class="slicer-label">Late Delivery Status</div>
                    <div class="slicer-btn-group">
                        <div class="slicer-btn active">On-Time</div>
                        <div class="slicer-btn">Late</div>
                    </div>
                </div>

                <div class="slicer-group">
                    <div class="slicer-label">Market Region</div>
                    <div class="slicer-btn-group">
                        <div class="slicer-btn">North Am.</div>
                        <div class="slicer-btn active">Europe</div>
                    </div>
                </div>

                <div class="slicer-group">
                    <div class="slicer-label">Category Filter</div>
                    <div class="slicer-list">
                        <div class="slicer-item">Fitness Equipment</div>
                        <div class="slicer-item">Consumer Electronics</div>
                        <div class="slicer-item">Men's Apparel</div>
                        <div class="slicer-item">Women's Apparel</div>
                    </div>
                </div>

                <div class="slicer-group">
                    <div class="slicer-label">Fulfillment Warehouse</div>
                    <div class="slicer-radio">
                        <label><input type="radio" name="wh" checked> East Coast Hub</label>
                        <label><input type="radio" name="wh"> Midwest Depot</label>
                        <label><input type="radio" name="wh"> West Coast Gateway</label>
                        <label><input type="radio" name="wh"> European Center</label>
                        <label><input type="radio" name="wh"> Asia Sorting Center</label>
                    </div>
                </div>
            </div>

            <!-- Canvas Area -->
            <div class="canvas-area">
                <!-- Top KPI Row -->
                <div class="kpi-row">
                    <div class="kpi-box">
                        <div class="kpi-val">${total_rev / 1e6:.2f}M</div>
                        <div class="kpi-lbl">Total Sales Revenue</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-val">${avg_order_val:.2f}</div>
                        <div class="kpi-lbl">Average Purchase Amount</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-val">{avg_rating:.2f} ★</div>
                        <div class="kpi-lbl">Average Supplier Rating</div>
                    </div>
                </div>

                <!-- Middle Row (3 Visuals) -->
                <div class="middle-row">
                    <div class="chart-box">
                        <div class="chart-title">% of Orders by Late Shipping Risk</div>
                        <div class="chart-container"><canvas id="donutRisk"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-title">Revenue by Category ($K)</div>
                        <div class="chart-container"><canvas id="barRevCategory"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-title">Sales Quantity by Category</div>
                        <div class="chart-container"><canvas id="barQtyCategory"></canvas></div>
                    </div>
                </div>

                <!-- Bottom Row (2 Visuals) -->
                <div class="bottom-row">
                    <div class="chart-box">
                        <div class="chart-title">Revenue by Market Region ($K)</div>
                        <div class="chart-container" style="height: 160px;"><canvas id="hbarMarketRev"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-title">Sales Quantity by Market Region</div>
                        <div class="chart-container" style="height: 160px;"><canvas id="hbarMarketQty"></canvas></div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Donut Chart (% Late Shipping Risk)
        new Chart(document.getElementById('donutRisk'), {{
            type: 'doughnut',
            data: {{
                labels: ['On-Time', 'Late Risk'],
                datasets: [{{
                    data: [{ontime_pct}, {late_pct}],
                    backgroundColor: ['#ec407a', '#1e88e5'],
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ position: 'left', labels: {{ font: {{ size: 11 }} }} }} }}
            }}
        }});

        // Vertical Bar Chart: Revenue by Category
        new Chart(document.getElementById('barRevCategory'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cat_names)},
                datasets: [{{
                    data: {json.dumps(cat_revs)},
                    backgroundColor: '#0d47a1'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ ticks: {{ font: {{ size: 9 }} }} }} }}
            }}
        }});

        // Vertical Bar Chart: Quantity by Category
        new Chart(document.getElementById('barQtyCategory'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cat_names)},
                datasets: [{{
                    data: {json.dumps(cat_qtys)},
                    backgroundColor: '#0d47a1'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ ticks: {{ font: {{ size: 9 }} }} }} }}
            }}
        }});

        // Horizontal Bar Chart: Revenue by Market Region
        new Chart(document.getElementById('hbarMarketRev'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(mkt_names)},
                datasets: [{{
                    data: {json.dumps(mkt_revs)},
                    backgroundColor: '#0d47a1'
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }}
            }}
        }});

        // Horizontal Bar Chart: Quantity by Market Region
        new Chart(document.getElementById('hbarMarketQty'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(mkt_names)},
                datasets: [{{
                    data: {json.dumps(mkt_qtys)},
                    backgroundColor: '#0d47a1'
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }}
            }}
        }});
    </script>
</body>
</html>
"""

    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Updated HTML dashboard to 1-page clean layout at: {out_html}")

    # -------------------------------------------------------------------------
    # 2. Generate Matplotlib Image Screenshot matching exact sample layout
    # -------------------------------------------------------------------------
    fig = plt.figure(figsize=(14, 9), facecolor='#f4f5f9')
    
    # Header Banner Title
    plt.figtext(0.5, 0.94, "SmartRetail Supply Chain Dashboard", 
                fontsize=20, fontweight='bold', color='white', ha='center',
                bbox=dict(boxstyle="round,pad=0.5", facecolor='#d81b60', edgecolor='none'))

    # Slicer box (left)
    slicer_box = plt.axes([0.05, 0.05, 0.18, 0.85], facecolor='white')
    slicer_box.set_xticks([])
    slicer_box.set_yticks([])
    for spine in slicer_box.spines.values():
        spine.set_color('#d0c8e4')
        spine.set_linewidth(2)
    slicer_box.text(0.1, 0.92, "Late Delivery Status", fontsize=10, fontweight='bold', color='#2c3e50')
    slicer_box.text(0.15, 0.86, "[ On-Time ]   [ Late ]", fontsize=9, color='#4a148c')
    slicer_box.text(0.1, 0.75, "Market Region", fontsize=10, fontweight='bold', color='#2c3e50')
    slicer_box.text(0.15, 0.69, "[ N. America ]   [ Europe ]", fontsize=9, color='#4a148c')
    slicer_box.text(0.1, 0.58, "Category Filter", fontsize=10, fontweight='bold', color='#2c3e50')
    slicer_box.text(0.15, 0.51, "• Fitness Equipment\n• Consumer Electronics\n• Men's Apparel\n• Women's Apparel", fontsize=8.5, color='#444')
    slicer_box.text(0.1, 0.32, "Fulfillment Warehouse", fontsize=10, fontweight='bold', color='#2c3e50')
    slicer_box.text(0.15, 0.15, "(o) East Coast Hub\n( ) Midwest Depot\n( ) West Coast Gateway\n( ) European Center", fontsize=8.5, color='#444')

    # Top KPI 1
    kpi1 = plt.axes([0.26, 0.72, 0.22, 0.16], facecolor='white')
    kpi1.set_xticks([]); kpi1.set_yticks([])
    for spine in kpi1.spines.values(): spine.set_color('#d0c8e4'); spine.set_linewidth(2)
    kpi1.text(0.5, 0.6, f"${total_rev/1e6:.2f}M", fontsize=22, fontweight='bold', color='#4a148c', ha='center')
    kpi1.text(0.5, 0.2, "Total Sales Revenue", fontsize=10, fontweight='bold', color='#555', ha='center')

    # Top KPI 2
    kpi2 = plt.axes([0.50, 0.72, 0.22, 0.16], facecolor='white')
    kpi2.set_xticks([]); kpi2.set_yticks([])
    for spine in kpi2.spines.values(): spine.set_color('#d0c8e4'); spine.set_linewidth(2)
    kpi2.text(0.5, 0.6, f"${avg_order_val:.2f}", fontsize=22, fontweight='bold', color='#4a148c', ha='center')
    kpi2.text(0.5, 0.2, "Average Purchase Amount", fontsize=10, fontweight='bold', color='#555', ha='center')

    # Top KPI 3
    kpi3 = plt.axes([0.74, 0.72, 0.22, 0.16], facecolor='white')
    kpi3.set_xticks([]); kpi3.set_yticks([])
    for spine in kpi3.spines.values(): spine.set_color('#d0c8e4'); spine.set_linewidth(2)
    kpi3.text(0.5, 0.6, f"{avg_rating:.2f} ★", fontsize=22, fontweight='bold', color='#4a148c', ha='center')
    kpi3.text(0.5, 0.2, "Average Supplier Rating", fontsize=10, fontweight='bold', color='#555', ha='center')

    # Middle Chart 1 (Donut)
    ax1 = plt.axes([0.26, 0.38, 0.22, 0.28], facecolor='white')
    ax1.pie([ontime_pct, late_pct], labels=['On-Time', 'Late Risk'], colors=['#ec407a', '#1e88e5'], autopct='%1.0f%%', startangle=90)
    ax1.set_title("% of Orders by Shipping Risk", fontsize=9, fontweight='bold', color='#4a148c')

    # Middle Chart 2 (Vertical Bar Revenue)
    ax2 = plt.axes([0.50, 0.38, 0.22, 0.28], facecolor='white')
    ax2.bar(cat_names, cat_revs, color='#0d47a1')
    ax2.set_title("Revenue by Category ($K)", fontsize=9, fontweight='bold', color='#4a148c')
    plt.xticks(rotation=45, ha='right', fontsize=7)

    # Middle Chart 3 (Vertical Bar Sales Qty)
    ax3 = plt.axes([0.74, 0.38, 0.22, 0.28], facecolor='white')
    ax3.bar(cat_names, cat_qtys, color='#0d47a1')
    ax3.set_title("Sales Quantity by Category", fontsize=9, fontweight='bold', color='#4a148c')
    plt.xticks(rotation=45, ha='right', fontsize=7)

    # Bottom Chart 1 (Horizontal Bar Revenue Market)
    ax4 = plt.axes([0.26, 0.05, 0.34, 0.28], facecolor='white')
    ax4.barh(mkt_names[::-1], mkt_revs[::-1], color='#0d47a1')
    ax4.set_title("Revenue by Market Region ($K)", fontsize=9, fontweight='bold', color='#4a148c')

    # Bottom Chart 2 (Horizontal Bar Sales Qty Market)
    ax5 = plt.axes([0.62, 0.05, 0.34, 0.28], facecolor='white')
    ax5.barh(mkt_names[::-1], mkt_qtys[::-1], color='#0d47a1')
    ax5.set_title("Sales Quantity by Market Region", fontsize=9, fontweight='bold', color='#4a148c')

    img_out = os.path.join(shots_dir, "retail_supply_chain_dashboard.png")
    plt.savefig(img_out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved 1-page sample screenshot to: {img_out}")

if __name__ == "__main__":
    build_simple_dashboard()
