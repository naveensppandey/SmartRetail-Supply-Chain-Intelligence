import os
import json
import pandas as pd
import matplotlib.pyplot as plt

def build_human_dashboard():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    df = pd.read_csv(proc_csv)

    # Key calculations
    total_rev = float(df['sales_amount'].sum())
    avg_order_val = float(df['sales_amount'].mean())
    avg_rating = float(df['supplier_rating'].mean())

    late_count = int((df['late_delivery_risk'] == 1).sum())
    ontime_count = len(df) - late_count
    late_pct = round((late_count / len(df)) * 100, 1)
    ontime_pct = round(100 - late_pct, 1)

    # Category summary
    cat_agg = df.groupby('category_name').agg(
        revenue=('sales_amount', 'sum'),
        sales_qty=('quantity', 'sum')
    ).sort_values('revenue', ascending=False).reset_index()

    cat_names = cat_agg['category_name'].tolist()[:5]
    cat_revs = [round(v / 1e3, 1) for v in cat_agg['revenue'].tolist()[:5]] # in $K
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
    # 1. Clean, Human-Style Light Power BI HTML Dashboard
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
            --pbi-bg: #eef2f6;
            --pbi-header: #1e293b;
            --card-bg: #ffffff;
            --card-border: #cbd5e1;
            --text-dark: #0f172a;
            --text-muted: #64748b;
            --primary-blue: #1d4ed8;
            --accent-pink: #e11d48;
            --accent-gray: #94a3b8;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}

        body {{
            background-color: var(--pbi-bg);
            color: var(--text-dark);
            padding: 15px;
            display: flex;
            justify-content: center;
        }}

        .pbi-canvas {{
            width: 1180px;
            background: #ffffff;
            border: 1px solid var(--card-border);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        /* Header Banner - Clean Dark Blue */
        .pbi-header {{
            background: var(--pbi-header);
            color: #ffffff;
            padding: 14px 20px;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .pbi-header h1 {{
            font-size: 1.5rem;
            font-weight: 600;
            letter-spacing: 0.3px;
        }}

        .pbi-header span {{
            font-size: 0.85rem;
            color: #94a3b8;
        }}

        /* Main Grid Layout */
        .pbi-layout {{
            display: grid;
            grid-template-columns: 220px 1fr;
            gap: 16px;
        }}

        /* Left Slicer Panel */
        .slicer-sidebar {{
            background: #f8fafc;
            border: 1px solid var(--card-border);
            border-radius: 4px;
            padding: 14px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        .slicer-title {{
            font-size: 0.82rem;
            font-weight: 700;
            color: #334155;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 4px;
            margin-bottom: 6px;
        }}

        .slicer-select {{
            width: 100%;
            padding: 6px 8px;
            font-size: 0.82rem;
            border: 1px solid #cbd5e1;
            border-radius: 3px;
            background: #ffffff;
            color: #1e293b;
        }}

        .slicer-checkbox-list {{
            display: flex;
            flex-direction: column;
            gap: 6px;
            font-size: 0.82rem;
            color: #334155;
        }}

        .slicer-checkbox-list label {{
            display: flex;
            align-items: center;
            gap: 6px;
            cursor: pointer;
        }}

        /* Right Content Area */
        .content-grid {{
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        /* Top 3 KPI Row */
        .kpi-row {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 14px;
        }}

        .kpi-card {{
            background: #ffffff;
            border: 1px solid var(--card-border);
            border-radius: 4px;
            padding: 14px 16px;
            text-align: center;
        }}

        .kpi-value {{
            font-size: 1.9rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: 2px;
        }}

        .kpi-label {{
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--text-muted);
        }}

        /* Middle Charts Row */
        .middle-charts {{
            display: grid;
            grid-template-columns: 1fr 1.2fr 1.2fr;
            gap: 14px;
        }}

        .chart-box {{
            background: #ffffff;
            border: 1px solid var(--card-border);
            border-radius: 4px;
            padding: 12px;
        }}

        .chart-box-header {{
            font-size: 0.88rem;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 8px;
        }}

        .chart-canvas-wrapper {{
            position: relative;
            height: 175px;
            width: 100%;
        }}

        /* Bottom Charts Row */
        .bottom-charts {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px;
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
                        <div class="chart-canvas-wrapper" style="height: 160px;"><canvas id="hbarMarketRev"></canvas></div>
                    </div>
                    <div class="chart-box">
                        <div class="chart-box-header">Sales Quantity by Market Region</div>
                        <div class="chart-canvas-wrapper" style="height: 160px;"><canvas id="hbarMarketQty"></canvas></div>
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
                plugins: {{ legend: {{ position: 'bottom', labels: {{ boxWidth: 12, font: {{ size: 10 }} }} }} }}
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
                scales: {{ x: {{ ticks: {{ font: {{ size: 9 }} }} }} }}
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
                scales: {{ x: {{ ticks: {{ font: {{ size: 9 }} }} }} }}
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
                plugins: {{ legend: {{ display: false }} }}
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
                plugins: {{ legend: {{ display: false }} }}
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

    print("Updated smart_retail_dashboard.html with clean, human-made layout.")

    # -------------------------------------------------------------------------
    # 2. Clean Matplotlib Screenshot (Human-Made Style)
    # -------------------------------------------------------------------------
    fig = plt.figure(figsize=(13, 8.5), facecolor='#eef2f6')

    # Banner Header
    plt.figtext(0.5, 0.94, "SmartRetail Supply Chain Dashboard", 
                fontsize=18, fontweight='bold', color='white', ha='center',
                bbox=dict(boxstyle="square,pad=0.6", facecolor='#1e293b', edgecolor='none'))

    # Slicer Sidebar
    sb = plt.axes([0.05, 0.05, 0.18, 0.85], facecolor='#f8fafc')
    sb.set_xticks([]); sb.set_yticks([])
    for spine in sb.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    
    sb.text(0.1, 0.92, "DEPARTMENT", fontsize=9, fontweight='bold', color='#334155')
    sb.text(0.1, 0.86, "[ All Departments v ]", fontsize=8.5, color='#1e293b')
    
    sb.text(0.1, 0.72, "MARKET REGION", fontsize=9, fontweight='bold', color='#334155')
    sb.text(0.1, 0.58, "[x] North America\n[x] Europe\n[x] Asia-Pacific\n[x] LATAM", fontsize=8.5, color='#334155')
    
    sb.text(0.1, 0.44, "DELIVERY STATUS", fontsize=9, fontweight='bold', color='#334155')
    sb.text(0.1, 0.32, "(o) All Orders\n( ) On-Time\n( ) Late Risk", fontsize=8.5, color='#334155')

    # Top KPI Cards
    k1 = plt.axes([0.26, 0.72, 0.22, 0.16], facecolor='white')
    k1.set_xticks([]); k1.set_yticks([])
    for spine in k1.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k1.text(0.5, 0.6, f"${total_rev/1e6:.2f}M", fontsize=20, fontweight='bold', color='#1e3a8a', ha='center')
    k1.text(0.5, 0.25, "Total Sales Revenue", fontsize=9, fontweight='bold', color='#64748b', ha='center')

    k2 = plt.axes([0.50, 0.72, 0.22, 0.16], facecolor='white')
    k2.set_xticks([]); k2.set_yticks([])
    for spine in k2.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k2.text(0.5, 0.6, f"${avg_order_val:.2f}", fontsize=20, fontweight='bold', color='#1e3a8a', ha='center')
    k2.text(0.5, 0.25, "Average Purchase Amount", fontsize=9, fontweight='bold', color='#64748b', ha='center')

    k3 = plt.axes([0.74, 0.72, 0.22, 0.16], facecolor='white')
    k3.set_xticks([]); k3.set_yticks([])
    for spine in k3.spines.values(): spine.set_color('#cbd5e1'); spine.set_linewidth(1)
    k3.text(0.5, 0.6, f"{avg_rating:.2f} ★", fontsize=20, fontweight='bold', color='#1e3a8a', ha='center')
    k3.text(0.5, 0.25, "Average Supplier Rating", fontsize=9, fontweight='bold', color='#64748b', ha='center')

    # Middle Charts
    c1 = plt.axes([0.26, 0.38, 0.22, 0.27], facecolor='white')
    c1.pie([ontime_pct, late_pct], labels=['On-Time', 'Late Risk'], colors=['#1d4ed8', '#e11d48'], autopct='%1.0f%%', startangle=90)
    c1.set_title("% of Orders by Shipping Status", fontsize=8.5, fontweight='bold', color='#1e293b')

    c2 = plt.axes([0.50, 0.38, 0.22, 0.27], facecolor='white')
    c2.bar(cat_names, cat_revs, color='#1d4ed8')
    c2.set_title("Revenue by Category ($K)", fontsize=8.5, fontweight='bold', color='#1e293b')
    plt.xticks(rotation=40, ha='right', fontsize=7)

    c3 = plt.axes([0.74, 0.38, 0.22, 0.27], facecolor='white')
    c3.bar(cat_names, cat_qtys, color='#1d4ed8')
    c3.set_title("Sales Quantity by Category", fontsize=8.5, fontweight='bold', color='#1e293b')
    plt.xticks(rotation=40, ha='right', fontsize=7)

    # Bottom Charts
    c4 = plt.axes([0.26, 0.05, 0.34, 0.27], facecolor='white')
    c4.barh(mkt_names[::-1], mkt_revs[::-1], color='#1d4ed8')
    c4.set_title("Revenue by Market Region ($K)", fontsize=8.5, fontweight='bold', color='#1e293b')

    c5 = plt.axes([0.62, 0.05, 0.34, 0.27], facecolor='white')
    c5.barh(mkt_names[::-1], mkt_qtys[::-1], color='#1d4ed8')
    c5.set_title("Sales Quantity by Market Region", fontsize=8.5, fontweight='bold', color='#1e293b')

    img_path = os.path.join(base_dir, "screenshots", "retail_supply_chain_dashboard.png")
    plt.savefig(img_path, dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Generated human-made style screenshot at: {img_path}")

if __name__ == "__main__":
    build_human_dashboard()
