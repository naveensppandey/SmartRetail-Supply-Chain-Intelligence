import os
import json
import pandas as pd
import matplotlib.pyplot as plt

def build_perfect_dashboard():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    df = pd.read_csv(proc_csv)

    # Key calculations
    total_rev = float(df['sales_amount'].sum())
    avg_order_val = float(df['sales_amount'].mean())
    avg_rating = float(df['supplier_rating'].mean())

    late_count = int((df['late_delivery_risk'] == 1).sum())
    late_pct = round((late_count / len(df)) * 100, 1)
    ontime_pct = round(100 - late_pct, 1)

    # Category summary
    cat_agg = df.groupby('category_name').agg(
        revenue=('sales_amount', 'sum'),
        sales_qty=('quantity', 'sum')
    ).sort_values('revenue', ascending=False).reset_index()

    # Shorten names slightly for clean chart labels
    cat_names = [n.replace("Consumer ", "").replace("Equipment", "Equip.") for n in cat_agg['category_name'].tolist()[:5]]
    cat_revs = [round(v / 1e3, 1) for v in cat_agg['revenue'].tolist()[:5]]
    cat_qtys = cat_agg['sales_qty'].tolist()[:5]

    # Market summary
    mkt_agg = df.groupby('market').agg(
        revenue=('sales_amount', 'sum'),
        sales_qty=('quantity', 'sum')
    ).sort_values('revenue', ascending=False).reset_index()

    mkt_names = mkt_agg['market'].tolist()
    mkt_revs = [round(v / 1e3, 1) for v in mkt_agg['revenue'].tolist()]
    mkt_qtys = mkt_agg['sales_qty'].tolist()

    # -------------------------------------------------------------------------
    # 1. Perfectly Fitted HTML Dashboard (Zero Overflow, 100% Grid Contained)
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
        *, *::before, *::after {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}

        body {{
            background-color: #eef2f6;
            color: #0f172a;
            padding: 20px;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
        }}

        .pbi-canvas {{
            width: 1080px;
            max-width: 100%;
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 14px;
            overflow: hidden;
        }}

        /* Header Banner */
        .pbi-header {{
            background: #1e293b;
            color: #ffffff;
            padding: 12px 18px;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            width: 100%;
        }}

        .pbi-header h1 {{
            font-size: 1.35rem;
            font-weight: 600;
            letter-spacing: 0.3px;
        }}

        .pbi-header span {{
            font-size: 0.8rem;
            color: #94a3b8;
        }}

        /* Main Grid Layout */
        .pbi-layout {{
            display: grid;
            grid-template-columns: 200px minmax(0, 1fr);
            gap: 14px;
            width: 100%;
        }}

        /* Left Slicer Sidebar */
        .slicer-sidebar {{
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            gap: 14px;
            width: 100%;
        }}

        .slicer-title {{
            font-size: 0.78rem;
            font-weight: 700;
            color: #334155;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 3px;
            margin-bottom: 6px;
        }}

        .slicer-select {{
            width: 100%;
            padding: 5px 6px;
            font-size: 0.8rem;
            border: 1px solid #cbd5e1;
            border-radius: 3px;
            background: #ffffff;
            color: #1e293b;
        }}

        .slicer-checkbox-list {{
            display: flex;
            flex-direction: column;
            gap: 5px;
            font-size: 0.78rem;
            color: #334155;
        }}

        .slicer-checkbox-list label {{
            display: flex;
            align-items: center;
            gap: 5px;
            cursor: pointer;
        }}

        /* Right Content Area */
        .content-grid {{
            display: flex;
            flex-direction: column;
            gap: 14px;
            min-width: 0;
            width: 100%;
        }}

        /* Top 3 KPI Row */
        .kpi-row {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 12px;
            width: 100%;
        }}

        .kpi-card {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            padding: 12px;
            text-align: center;
            width: 100%;
        }}

        .kpi-value {{
            font-size: 1.7rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: 2px;
            line-height: 1.2;
        }}

        .kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            color: #64748b;
        }}

        /* Middle Charts Row */
        .middle-charts {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 12px;
            width: 100%;
        }}

        .chart-box {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            padding: 10px;
            width: 100%;
            min-width: 0;
        }}

        .chart-box-header {{
            font-size: 0.82rem;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 6px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .chart-canvas-wrapper {{
            position: relative;
            height: 160px;
            width: 100%;
        }}

        /* Bottom Charts Row */
        .bottom-charts {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            width: 100%;
        }}
    </style>
</head>
<body>

    <div class="pbi-canvas">
        <!-- Header Banner -->
        <div class="pbi-header">
            <h1>SmartRetail Supply Chain Dashboard</h1>
            <span>Power BI Executive View</span>
        </div>

        <div class="pbi-layout">
            <!-- Left Slicer Sidebar -->
            <div class="slicer-sidebar">
                <div>
                    <div class="slicer-title">Department</div>
                    <select class="slicer-select">
                        <option>All Departments</option>
                        <option>Sports & Outdoors</option>
                        <option>Electronics</option>
                        <option>Apparel & Fashion</option>
                        <option>Home & Kitchen</option>
                    </select>
                </div>

                <div>
                    <div class="slicer-title">Market Region</div>
                    <div class="slicer-checkbox-list">
                        <label><input type="checkbox" checked> North America</label>
                        <label><input type="checkbox" checked> Europe</label>
                        <label><input type="checkbox" checked> Asia-Pacific</label>
                        <label><input type="checkbox" checked> LATAM</label>
                    </div>
                </div>

                <div>
                    <div class="slicer-title">Delivery Status</div>
                    <div class="slicer-checkbox-list">
                        <label><input type="radio" name="deliv" checked> All Orders</label>
                        <label><input type="radio" name="deliv"> On-Time Shipping</label>
                        <label><input type="radio" name="deliv"> Late Delivery Risk</label>
                    </div>
                </div>

                <div>
                    <div class="slicer-title">Warehouse Hub</div>
                    <select class="slicer-select">
                        <option>All Warehouses</option>
                        <option>East Coast Hub</option>
                        <option>Midwest Distribution</option>
                        <option>West Coast Gateway</option>
                        <option>European Central</option>
                    </select>
                </div>
            </div>

            <!-- Content Area -->
            <div class="content-grid">
                <!-- Top KPI Row -->
                <div class="kpi-row">
                    <div class="kpi-card">
                        <div class="kpi-value">${total_rev / 1e6:.2f}M</div>
                        <div class="kpi-label">Total Sales Revenue</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-value">${avg_order_val:.2f}</div>
                        <div class="kpi-label">Average Purchase Amount</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-value">{avg_rating:.2f} ★</div>
                        <div class="kpi-label">Average Supplier Rating</div>
                    </div>
                </div>

                <!-- Middle Charts Row -->
                <div class="middle-charts">
                    <div class="chart-box">
                        <div class="chart-box-header">% of Orders by Shipping Status</div>
                        <div class="chart-canvas-wrapper"><canvas id="donutShipping"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-box-header">Revenue by Category ($K)</div>
                        <div class="chart-canvas-wrapper"><canvas id="barCatRevenue"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-box-header">Sales Quantity by Category</div>
                        <div class="chart-canvas-wrapper"><canvas id="barCatQuantity"></canvas></div>
                    </div>
                </div>

                <!-- Bottom Charts Row -->
                <div class="bottom-charts">
                    <div class="chart-box">
                        <div class="chart-box-header">Revenue by Market Region ($K)</div>
                        <div class="chart-canvas-wrapper" style="height: 155px;"><canvas id="hbarMarketRev"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-box-header">Sales Quantity by Market Region</div>
                        <div class="chart-canvas-wrapper" style="height: 155px;"><canvas id="hbarMarketQty"></canvas></div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Donut Chart: Shipping Status
        new Chart(document.getElementById('donutShipping'), {{
            type: 'doughnut',
            data: {{
                labels: ['On-Time', 'Late Risk'],
                datasets: [{{
                    data: [{ontime_pct}, {late_pct}],
                    backgroundColor: ['#1d4ed8', '#e11d48'],
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ position: 'bottom', labels: {{ boxWidth: 10, font: {{ size: 9 }} }} }} }}
            }}
        }});

        // Bar Chart: Revenue by Category
        new Chart(document.getElementById('barCatRevenue'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cat_names)},
                datasets: [{{
                    data: {json.dumps(cat_revs)},
                    backgroundColor: '#1d4ed8'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ ticks: {{ font: {{ size: 8 }}, maxRotation: 0, autoSkip: false }} }} }}
            }}
        }});

        // Bar Chart: Quantity by Category
        new Chart(document.getElementById('barCatQuantity'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cat_names)},
                datasets: [{{
                    data: {json.dumps(cat_qtys)},
                    backgroundColor: '#1d4ed8'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ ticks: {{ font: {{ size: 8 }}, maxRotation: 0, autoSkip: false }} }} }}
            }}
        }});

        // Horizontal Bar Chart: Market Revenue
        new Chart(document.getElementById('hbarMarketRev'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(mkt_names)},
                datasets: [{{
                    data: {json.dumps(mkt_revs)},
                    backgroundColor: '#1d4ed8'
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ y: {{ ticks: {{ font: {{ size: 8.5 }} }} }} }}
            }}
        }});

        // Horizontal Bar Chart: Market Quantity
        new Chart(document.getElementById('hbarMarketQty'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(mkt_names)},
                datasets: [{{
                    data: {json.dumps(mkt_qtys)},
                    backgroundColor: '#1d4ed8'
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ y: {{ ticks: {{ font: {{ size: 8.5 }} }} }} }}
            }}
        }});
    </script>
</body>
</html>
"""

    with open(os.path.join(base_dir, "smart_retail_dashboard.html"), "w", encoding="utf-8") as f:
        f.write(html_content)
    with open(os.path.join(base_dir, "powerbi", "dashboard.html"), "w", encoding="utf-8") as f:
        f.write(html_content)

    print("Updated smart_retail_dashboard.html with perfectly fitted, zero-overflow grid layout.")

    # -------------------------------------------------------------------------
    # 2. Perfect Fit Matplotlib Image Screenshot
    # -------------------------------------------------------------------------
    fig = plt.figure(figsize=(12, 7.8), facecolor='#eef2f6')

    # Banner Header
    plt.figtext(0.5, 0.94, "SmartRetail Supply Chain Dashboard", 
                fontsize=16, fontweight='bold', color='white', ha='center',
                bbox=dict(boxstyle="square,pad=0.5", facecolor='#1e293b', edgecolor='none'))

    # Slicer Sidebar
    sb = plt.axes([0.04, 0.04, 0.18, 0.86], facecolor='#f8fafc')
    sb.set_xticks([]); sb.set_yticks([])
    for spine in sb.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    
    sb.text(0.1, 0.92, "DEPARTMENT", fontsize=8.5, fontweight='bold', color='#334155')
    sb.text(0.1, 0.86, "[ All Departments v ]", fontsize=8, color='#1e293b')
    
    sb.text(0.1, 0.72, "MARKET REGION", fontsize=8.5, fontweight='bold', color='#334155')
    sb.text(0.1, 0.58, "[x] North America\n[x] Europe\n[x] Asia-Pacific\n[x] LATAM", fontsize=8, color='#334155')
    
    sb.text(0.1, 0.44, "DELIVERY STATUS", fontsize=8.5, fontweight='bold', color='#334155')
    sb.text(0.1, 0.32, "(o) All Orders\n( ) On-Time\n( ) Late Risk", fontsize=8, color='#334155')

    # Top KPI Cards
    k1 = plt.axes([0.25, 0.73, 0.23, 0.17], facecolor='white')
    k1.set_xticks([]); k1.set_yticks([])
    for spine in k1.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k1.text(0.5, 0.6, f"${total_rev/1e6:.2f}M", fontsize=18, fontweight='bold', color='#1e3a8a', ha='center')
    k1.text(0.5, 0.25, "Total Sales Revenue", fontsize=8.5, fontweight='bold', color='#64748b', ha='center')

    k2 = plt.axes([0.50, 0.73, 0.23, 0.17], facecolor='white')
    k2.set_xticks([]); k2.set_yticks([])
    for spine in k2.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k2.text(0.5, 0.6, f"${avg_order_val:.2f}", fontsize=18, fontweight='bold', color='#1e3a8a', ha='center')
    k2.text(0.5, 0.25, "Average Purchase Amount", fontsize=8.5, fontweight='bold', color='#64748b', ha='center')

    k3 = plt.axes([0.75, 0.73, 0.21, 0.17], facecolor='white')
    k3.set_xticks([]); k3.set_yticks([])
    for spine in k3.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k3.text(0.5, 0.6, f"{avg_rating:.2f} ★", fontsize=18, fontweight='bold', color='#1e3a8a', ha='center')
    k3.text(0.5, 0.25, "Average Supplier Rating", fontsize=8.5, fontweight='bold', color='#64748b', ha='center')

    # Middle Charts
    c1 = plt.axes([0.25, 0.39, 0.23, 0.28], facecolor='white')
    c1.pie([ontime_pct, late_pct], labels=['On-Time', 'Late Risk'], colors=['#1d4ed8', '#e11d48'], autopct='%1.0f%%', startangle=90)
    c1.set_title("% of Orders by Shipping Status", fontsize=8, fontweight='bold', color='#1e293b')

    c2 = plt.axes([0.50, 0.39, 0.23, 0.28], facecolor='white')
    c2.bar(cat_names, cat_revs, color='#1d4ed8')
    c2.set_title("Revenue by Category ($K)", fontsize=8, fontweight='bold', color='#1e293b')
    plt.xticks(rotation=30, ha='right', fontsize=6.5)

    c3 = plt.axes([0.75, 0.39, 0.21, 0.28], facecolor='white')
    c3.bar(cat_names, cat_qtys, color='#1d4ed8')
    c3.set_title("Sales Quantity by Category", fontsize=8, fontweight='bold', color='#1e293b')
    plt.xticks(rotation=30, ha='right', fontsize=6.5)

    # Bottom Charts
    c4 = plt.axes([0.25, 0.04, 0.35, 0.28], facecolor='white')
    c4.barh(mkt_names[::-1], mkt_revs[::-1], color='#1d4ed8')
    c4.set_title("Revenue by Market Region ($K)", fontsize=8, fontweight='bold', color='#1e293b')

    c5 = plt.axes([0.63, 0.04, 0.33, 0.28], facecolor='white')
    c5.barh(mkt_names[::-1], mkt_qtys[::-1], color='#1d4ed8')
    c5.set_title("Sales Quantity by Market Region", fontsize=8, fontweight='bold', color='#1e293b')

    img_path = os.path.join(base_dir, "screenshots", "retail_supply_chain_dashboard.png")
    plt.savefig(img_path, dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Generated perfect fit screenshot at: {img_path}")

if __name__ == "__main__":
    build_perfect_dashboard()
