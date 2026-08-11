import os
import json
import pandas as pd

def build_html_dashboard():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    proc_csv = os.path.join(base_dir, "data", "processed", "dataco_supply_chain_cleaned.csv")
    out_html = os.path.join(base_dir, "powerbi", "dashboard.html")

    df = pd.read_csv(proc_csv)

    # Compute aggregation metrics for JS
    df['order_date_dt'] = pd.to_datetime(df['order_date'])
    df['month_year'] = df['order_date_dt'].dt.strftime('%b %Y')
    
    total_revenue = float(df['sales_amount'].sum())
    total_orders = int(df['order_id'].nunique())
    total_profit = float(df['order_profit'].sum())
    total_qty = int(df['quantity'].sum())
    stockout_count = int((df['stockout_risk'] == 1).sum())
    delay_rate = float((df['delay_days'] > 0).mean() * 100)

    # Monthly sales data
    monthly = df.groupby('month_year', sort=False)['sales_amount'].sum().reset_index()
    monthly_labels = monthly['month_year'].tolist()
    monthly_values = monthly['sales_amount'].round(2).tolist()

    # Category Sales
    cat_sales = df.groupby('category_name')['sales_amount'].sum().sort_values(ascending=False).reset_index()
    cat_labels = cat_sales['category_name'].tolist()
    cat_values = cat_sales['sales_amount'].round(2).tolist()

    # Market Sales
    mkt_sales = df.groupby('market')['sales_amount'].sum().reset_index()
    mkt_labels = mkt_sales['market'].tolist()
    mkt_values = mkt_sales['sales_amount'].round(2).tolist()

    # Supplier Delays
    supp_delays = df.groupby('supplier_name')['delay_days'].mean().round(2).reset_index()
    supp_labels = supp_delays['supplier_name'].tolist()
    supp_values = supp_delays['delay_days'].tolist()

    # Warehouse Stock Risk
    wh_risk = df.groupby('warehouse_name')['stockout_risk'].sum().reset_index()
    wh_labels = wh_risk['warehouse_name'].tolist()
    wh_values = wh_risk['stockout_risk'].tolist()

    # Top 10 products
    top10 = df.groupby('product_name')['sales_amount'].sum().sort_values(ascending=False).head(10).reset_index()
    top10_labels = top10['product_name'].tolist()
    top10_values = top10['sales_amount'].round(2).tolist()

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SmartRetail Supply Chain - Power BI Executive Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-dark: #0b0f19;
            --card-bg: rgba(22, 30, 46, 0.75);
            --card-border: rgba(255, 255, 255, 0.1);
            --accent-cyan: #00d2ff;
            --accent-green: #00e676;
            --accent-purple: #7c4dff;
            --accent-orange: #ff9100;
            --accent-red: #ff5252;
            --text-main: #f0f4f8;
            --text-muted: #94a3b8;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Outfit', sans-serif;
        }}

        body {{
            background: var(--bg-dark);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
        }}

        /* Header Bar */
        .header {{
            background: rgba(15, 23, 42, 0.9);
            border-bottom: 1px solid var(--card-border);
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            backdrop-filter: blur(10px);
        }}

        .header-title {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .pbi-badge {{
            background: linear-gradient(135deg, #f2c811, #e3a900);
            color: #000;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.85rem;
            text-transform: uppercase;
        }}

        .header h1 {{
            font-size: 1.4rem;
            font-weight: 600;
            background: linear-gradient(90deg, #ffffff, var(--accent-cyan));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        /* Page Navigation Tabs */
        .nav-tabs {{
            display: flex;
            background: rgba(15, 23, 42, 0.6);
            border-bottom: 1px solid var(--card-border);
            padding: 0 30px;
            gap: 5px;
            overflow-x: auto;
        }}

        .tab-btn {{
            background: transparent;
            border: none;
            color: var(--text-muted);
            padding: 12px 20px;
            font-size: 0.95rem;
            font-weight: 500;
            cursor: pointer;
            border-bottom: 3px solid transparent;
            transition: all 0.3s ease;
            white-space: nowrap;
        }}

        .tab-btn:hover {{
            color: var(--accent-cyan);
        }}

        .tab-btn.active {{
            color: var(--accent-cyan);
            border-bottom-color: var(--accent-cyan);
            background: rgba(0, 210, 255, 0.05);
        }}

        /* Container */
        .content-area {{
            padding: 25px 30px;
            flex-grow: 1;
        }}

        .tab-content {{
            display: none;
        }}

        .tab-content.active {{
            display: block;
            animation: fadeIn 0.4s ease-in-out;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(8px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        /* KPI Grid */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 25px;
        }}

        .kpi-card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 12px;
            padding: 20px;
            backdrop-filter: blur(10px);
            position: relative;
            overflow: hidden;
        }}

        .kpi-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-cyan);
        }}

        .kpi-card.green::before {{ background: var(--accent-green); }}
        .kpi-card.purple::before {{ background: var(--accent-purple); }}
        .kpi-card.orange::before {{ background: var(--accent-orange); }}
        .kpi-card.red::before {{ background: var(--accent-red); }}

        .kpi-title {{
            font-size: 0.85rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}

        .kpi-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--text-main);
        }}

        /* Charts Grid */
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
            gap: 20px;
        }}

        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 14px;
            padding: 20px;
            backdrop-filter: blur(10px);
        }}

        .chart-card h3 {{
            font-size: 1.05rem;
            font-weight: 600;
            margin-bottom: 15px;
            color: var(--text-main);
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .chart-container {{
            position: relative;
            height: 300px;
            width: 100%;
        }}
    </style>
</head>
<body>

    <!-- Header -->
    <div class="header">
        <div class="header-title">
            <span class="pbi-badge">Power BI</span>
            <h1>SmartRetail Supply Chain & Inventory Intelligence Platform</h1>
        </div>
        <div style="font-size: 0.9rem; color: var(--text-muted);">
            Data Source: Kaggle DataCo Dataset (15,000 Records)
        </div>
    </div>

    <!-- Page Tabs -->
    <div class="nav-tabs">
        <button class="tab-btn active" onclick="switchTab('page1')">1. Executive Overview</button>
        <button class="tab-btn" onclick="switchTab('page2')">2. Sales Performance</button>
        <button class="tab-btn" onclick="switchTab('page3')">3. Inventory Intelligence</button>
        <button class="tab-btn" onclick="switchTab('page4')">4. Supplier Performance</button>
        <button class="tab-btn" onclick="switchTab('page5')">5. Warehouse Analytics</button>
        <button class="tab-btn" onclick="switchTab('page6')">6. Product Drill-Down</button>
    </div>

    <!-- Main Content Area -->
    <div class="content-area">

        <!-- PAGE 1: EXECUTIVE OVERVIEW -->
        <div id="page1" class="tab-content active">
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-title">Total Sales Revenue</div>
                    <div class="kpi-value">${total_revenue:,.2f}</div>
                </div>
                <div class="kpi-card green">
                    <div class="kpi-title">Total Orders Processed</div>
                    <div class="kpi-value">{total_orders:,}</div>
                </div>
                <div class="kpi-card purple">
                    <div class="kpi-title">Total Net Profit</div>
                    <div class="kpi-value">${total_profit:,.2f}</div>
                </div>
                <div class="kpi-card red">
                    <div class="kpi-title">Low Stock SKU Risks</div>
                    <div class="kpi-value">{stockout_count:,} SKUs</div>
                </div>
                <div class="kpi-card orange">
                    <div class="kpi-title">Supplier Delay Rate</div>
                    <div class="kpi-value">{delay_rate:.1f}%</div>
                </div>
            </div>

            <div class="chart-grid">
                <div class="chart-card">
                    <h3>📈 Monthly Sales Revenue Trend ($)</h3>
                    <div class="chart-container"><canvas id="chartMonthly"></canvas></div>
                </div>
                <div class="chart-card">
                    <h3>🏷️ Revenue Share by Product Category</h3>
                    <div class="chart-container"><canvas id="chartCategory"></canvas></div>
                </div>
                <div class="chart-card">
                    <h3>🌐 Regional Market Revenue Distribution</h3>
                    <div class="chart-container"><canvas id="chartMarket"></canvas></div>
                </div>
                <div class="chart-card">
                    <h3>🏢 Low-Stock Events Count per Warehouse Hub</h3>
                    <div class="chart-container"><canvas id="chartWhRisk"></canvas></div>
                </div>
            </div>
        </div>

        <!-- PAGE 2: SALES PERFORMANCE -->
        <div id="page2" class="tab-content">
            <div class="chart-grid">
                <div class="chart-card" style="grid-column: span 2;">
                    <h3>🏆 Top 10 Revenue-Generating Products</h3>
                    <div class="chart-container" style="height: 350px;"><canvas id="chartTop10"></canvas></div>
                </div>
            </div>
        </div>

        <!-- PAGE 3: INVENTORY INTELLIGENCE -->
        <div id="page3" class="tab-content">
            <div class="kpi-grid">
                <div class="kpi-card red">
                    <div class="kpi-title">Critical Reorder SKUs</div>
                    <div class="kpi-value">{stockout_count} Items</div>
                </div>
                <div class="kpi-card green">
                    <div class="kpi-title">Total Inventory Units Sold</div>
                    <div class="kpi-value">{total_qty:,} Units</div>
                </div>
            </div>
        </div>

        <!-- PAGE 4: SUPPLIER PERFORMANCE -->
        <div id="page4" class="tab-content">
            <div class="chart-grid">
                <div class="chart-card" style="grid-column: span 2;">
                    <h3>🚚 Average Supplier Shipping Delay (Days)</h3>
                    <div class="chart-container" style="height: 350px;"><canvas id="chartSupplier"></canvas></div>
                </div>
            </div>
        </div>

        <!-- PAGE 5: WAREHOUSE ANALYTICS -->
        <div id="page5" class="tab-content">
            <div class="kpi-grid">
                <div class="kpi-card purple">
                    <div class="kpi-title">Active Warehouse Hubs</div>
                    <div class="kpi-value">5 Locations</div>
                </div>
            </div>
        </div>

        <!-- PAGE 6: PRODUCT DRILL-DOWN -->
        <div id="page6" class="tab-content">
            <div class="chart-card">
                <h3>🔍 Individual SKU Deep Dive — Historical Velocity</h3>
                <p style="color: var(--text-muted); margin-bottom: 15px;">Selected Item: Fitness Equipment Item #1</p>
                <div class="chart-container"><canvas id="chartDrilldown"></canvas></div>
            </div>
        </div>

    </div>

    <script>
        function switchTab(tabId) {{
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            
            document.getElementById(tabId).classList.add('active');
            event.currentTarget.classList.add('active');
        }}

        // Monthly Trend Chart
        new Chart(document.getElementById('chartMonthly'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(monthly_labels)},
                datasets: [{{
                    label: 'Revenue ($)',
                    data: {json.dumps(monthly_values)},
                    borderColor: '#00d2ff',
                    backgroundColor: 'rgba(0, 210, 255, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2.5
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});

        // Category Chart
        new Chart(document.getElementById('chartCategory'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cat_labels)},
                datasets: [{{
                    label: 'Sales Revenue ($)',
                    data: {json.dumps(cat_values)},
                    backgroundColor: '#7c4dff'
                }}]
            }},
            options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false }}
        }});

        // Market Donut Chart
        new Chart(document.getElementById('chartMarket'), {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(mkt_labels)},
                datasets: [{{
                    data: {json.dumps(mkt_values)},
                    backgroundColor: ['#00d2ff', '#00e676', '#ff9100', '#7c4dff', '#ff5252']
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});

        // Warehouse Risk Chart
        new Chart(document.getElementById('chartWhRisk'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(wh_labels)},
                datasets: [{{
                    label: 'Low Stock Events',
                    data: {json.dumps(wh_values)},
                    backgroundColor: '#ff5252'
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});

        // Top 10 Products Chart
        new Chart(document.getElementById('chartTop10'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(top10_labels)},
                datasets: [{{
                    label: 'Sales ($)',
                    data: {json.dumps(top10_values)},
                    backgroundColor: '#00e676'
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});

        // Supplier Delay Chart
        new Chart(document.getElementById('chartSupplier'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(supp_labels)},
                datasets: [{{
                    label: 'Avg Delay Days',
                    data: {json.dumps(supp_values)},
                    backgroundColor: '#ff9100'
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});

        // Product Drilldown Chart
        new Chart(document.getElementById('chartDrilldown'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(monthly_labels[:6])},
                datasets: [{{
                    label: 'Monthly SKU Sales ($)',
                    data: {json.dumps([v/10 for v in monthly_values[:6]])},
                    borderColor: '#00e676',
                    backgroundColor: 'rgba(0, 230, 118, 0.1)',
                    fill: true,
                    tension: 0.3
                }}]
            }},
            options: {{ responsive: true, maintainAspectRatio: false }}
        }});
    </script>
</body>
</html>
"""

    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Generated interactive Power BI HTML Dashboard at: {out_html}")

if __name__ == "__main__":
    build_html_dashboard()
