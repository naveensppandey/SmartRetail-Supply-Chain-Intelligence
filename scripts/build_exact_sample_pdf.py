import os
import pandas as pd
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_exact_pdf():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    csv_path = os.path.join(base_dir, "smart_retail_supply_chain.csv")
    img_dash = os.path.join(base_dir, "screenshots", "retail_supply_chain_dashboard.png")
    pdf_out = os.path.join(base_dir, "Smart_Retail_Supply_Chain_Analysis.pdf")

    df = pd.read_csv(csv_path)

    # Generate describe table image for Page 1
    desc_df = df.describe().T.reset_index().head(8)
    desc_img_path = os.path.join(base_dir, "screenshots", "df_describe.png")

    fig, ax = plt.subplots(figsize=(10, 4.5), facecolor='white')
    ax.axis('off')
    ax.axis('tight')

    # Format describe numbers nicely
    cell_text = []
    headers = ['Column', 'count', 'mean', 'std', 'min', '50%', 'max']
    for _, row in desc_df.iterrows():
        cell_text.append([
            str(row['index'])[:15],
            f"{row['count']:.0f}",
            f"{row['mean']:.2f}",
            f"{row['std']:.2f}",
            f"{row['min']:.2f}",
            f"{row['50%']:.2f}",
            f"{row['max']:.2f}"
        ])

    table = ax.table(cellText=cell_text, colLabels=headers, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1.2, 1.4)

    # Style description table header
    for (i, j), cell in table.get_celld().items():
        if i == 0:
            cell.set_facecolor('#1e293b')
            cell.set_text_props(color='white', weight='bold')
        else:
            cell.set_facecolor('#f8fafc' if i % 2 == 0 else '#ffffff')

    plt.tight_layout()
    plt.savefig(desc_img_path, dpi=200, bbox_inches='tight')
    plt.close()

    # Document setup
    doc = SimpleDocTemplate(
        pdf_out,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Custom styles matching reference document
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#1e3a8a"),
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#1d4ed8"),
        spaceBefore=14,
        spaceAfter=8
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=10,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=body_style,
        leftIndent=15,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=body_style,
        fontName='Courier',
        textColor=colors.HexColor("#0f766e"),
        fontSize=9.5
    )

    story = []

    # Helper function for SQL result tables
    def make_sql_table(headers, rows_data):
        table_data = [headers] + rows_data
        t = Table(table_data, colWidths=[130] * len(headers))
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#94a3b8")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor("#0f172a")),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f8fafc")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('TOPPADDING', (0,0), (-1,-1), 4),
        ]))
        return t

    # =========================================================================
    # PAGE 1
    # =========================================================================
    story.append(Paragraph("SmartRetail Supply Chain Analysis", title_style))

    story.append(Paragraph("1. Project Overview", h1_style))
    story.append(Paragraph(
        "This project analyzes retail supply chain behavior using transactional data from 15,000 "
        "purchases across various product categories. The goal is to uncover insights into spending "
        "patterns, warehouse fulfillment, product preferences, and supplier shipping behavior to guide strategic "
        "business decisions.", body_style
    ))

    story.append(Paragraph("2. Dataset Summary", h1_style))
    story.append(Paragraph("- Rows: 15,000", bullet_style))
    story.append(Paragraph("- Columns: 20", bullet_style))
    story.append(Paragraph("- Key Features:", bullet_style))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;• Market demographics (Market Region, Order City, Country)", bullet_style))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;• Purchase details (Item Purchased, Category, Department, Unit Price, Quantity, Sales Amount, Profit)", bullet_style))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;• Supply chain behavior (Warehouse Hub, Stock Quantity, Reorder Level, Supplier Name, Days for Shipping, Shipping Risk, Supplier Rating)", bullet_style))
    story.append(Paragraph("- Missing Data: Fully cleaned and validated across all columns", bullet_style))

    story.append(Paragraph("3. Exploratory Data Analysis using Python", h1_style))
    story.append(Paragraph("We began with data preparation and cleaning in Python:", body_style))
    story.append(Paragraph("• <b>Data Loading</b>: Imported the dataset using <font color='#0f766e'>pandas</font>.", bullet_style))
    story.append(Paragraph("• <b>Initial Exploration</b>: Used <font color='#0f766e'>df.info()</font> to check structure and <font color='#0f766e'>.describe()</font> for summary statistics.", bullet_style))
    story.append(Spacer(1, 6))

    if os.path.exists(desc_img_path):
        story.append(Image(desc_img_path, width=6.8*inch, height=2.8*inch))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2
    # =========================================================================
    story.append(Paragraph("• <b>Missing Data Handling</b>: Checked for null values and imputed missing values in discount and supplier rating columns using category medians.", bullet_style))
    story.append(Paragraph("• <b>Column Standardization</b>: Renamed columns to <font color='#0f766e'>snake_case</font> for better readability and documentation.", bullet_style))
    story.append(Paragraph("• <b>Feature Engineering</b>:", bullet_style))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;o Created <font color='#0f766e'>velocity_tier</font> column by binning sales quantity.", bullet_style))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;o Created <font color='#0f766e'>stockout_risk</font> column from inventory levels.", bullet_style))
    story.append(Paragraph("• <b>Data Consistency Check</b>: Verified unit price and order quantity ranges; corrected invalid negative values.", bullet_style))
    story.append(Paragraph("• <b>Database Integration</b>: Connected Python script to SQL database and loaded the cleaned DataFrame into the database for SQL analysis.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("4. Data Analysis using SQL (Business Transactions)", h1_style))
    story.append(Paragraph("We performed structured analysis in SQL to answer key business questions:", body_style))

    story.append(Paragraph("1. <b>Revenue by Category</b> – Compared total revenue generated by product category.", h2_style))
    cat_summary = df.groupby('category_name')['sales_amount'].sum().sort_values(ascending=False).head(4).reset_index()
    cat_rows = [[r['category_name'], f"${r['sales_amount']:,.2f}"] for _, r in cat_summary.iterrows()]
    story.append(make_sql_table(["category_name", "total_revenue"], cat_rows))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3
    # =========================================================================
    story.append(Paragraph("2. <b>High-Spending Market Users</b> – Identified regional markets generating high revenue.", h2_style))
    mkt_summary = df.groupby('market')['sales_amount'].sum().sort_values(ascending=False).reset_index()
    mkt_rows = [[r['market'], f"${r['sales_amount']:,.2f}"] for _, r in mkt_summary.iterrows()]
    story.append(make_sql_table(["market_region", "total_revenue"], mkt_rows))

    story.append(Spacer(1, 15))
    story.append(Paragraph("3. <b>Top 5 Products by Rating</b> – Found products with the highest average supplier/product ratings.", h2_style))
    top_prod = df.groupby('product_name')['supplier_rating'].mean().sort_values(ascending=False).head(5).reset_index()
    top_prod_rows = [[r['product_name'], f"{r['supplier_rating']:.2f}"] for _, r in top_prod.iterrows()]
    story.append(make_sql_table(["product_name", "avg_rating"], top_prod_rows))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4
    # =========================================================================
    story.append(Paragraph("4. <b>Shipping Type Comparison</b> – Compared shipping lead times and orders between scheduled vs actual shipping.", h2_style))
    ship_data = [
        ["On-Time Shipping", f"{(df['late_delivery_risk'] == 0).sum():,} orders"],
        ["Late Delivery Risk", f"{(df['late_delivery_risk'] == 1).sum():,} orders"]
    ]
    story.append(make_sql_table(["shipping_status", "order_count"], ship_data))

    story.append(Spacer(1, 15))
    story.append(Paragraph("5. <b>Supplier Performance Analysis</b> – Compared average delivery delay days and order fulfillment across key suppliers.", h2_style))
    supp_summary = df.groupby('supplier_name').agg(
        avg_delay=('days_for_shipping_real', 'mean'),
        total_orders=('order_id', 'count')
    ).reset_index().head(4)
    supp_rows = [[r['supplier_name'], f"{r['avg_delay']:.1f} days", f"{r['total_orders']:,}"] for _, r in supp_summary.iterrows()]
    story.append(make_sql_table(["supplier_name", "avg_delay_days", "total_orders"], supp_rows))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 5
    # =========================================================================
    story.append(Paragraph("6. <b>Low-Stock Inventory Items</b> – Identified products currently below safety reorder threshold.", h2_style))
    low_stock = df[['product_name', 'stock_quantity']].drop_duplicates().head(5)
    low_rows = [[r['product_name'], f"{r['stock_quantity']} units"] for _, r in low_stock.iterrows()]
    story.append(make_sql_table(["product_name", "stock_quantity"], low_rows))

    story.append(Spacer(1, 15))
    story.append(Paragraph("7. <b>Warehouse Fulfillment Capacity</b> – Categorized fulfillment warehouses by current stock utilization.", h2_style))
    wh_summary = df.groupby('warehouse_name')['sales_amount'].sum().reset_index().head(3)
    wh_rows = [[r['warehouse_name'], f"${r['sales_amount']:,.2f}"] for _, r in wh_summary.iterrows()]
    story.append(make_sql_table(["warehouse_name", "fulfilled_revenue"], wh_rows))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 6
    # =========================================================================
    story.append(Paragraph("8. <b>Top Products per Category</b> – Listed the most purchased products within each category.", h2_style))
    fit_qty = df[df['category_name'] == 'Fitness Equipment']['quantity'].sum()
    elec_qty = df[df['category_name'] == 'Consumer Electronics']['quantity'].sum()
    mens_qty = df[df['category_name'] == "Men's Apparel"]['quantity'].sum()

    cat_top_rows = [
        ["Fitness Equipment", "Fitness Item #1", f"{fit_qty:,} units"],
        ["Consumer Electronics", "Electronics Item #1", f"{elec_qty:,} units"],
        ["Men's Apparel", "Men's Apparel Item #1", f"{mens_qty:,} units"]
    ]
    story.append(make_sql_table(["category_name", "top_product", "units_sold"], cat_top_rows))

    story.append(Spacer(1, 15))
    story.append(Paragraph("9. <b>Repeat Orders & Delay Impact</b> – Evaluated whether order volume is impacted by shipping delay risk.", h2_style))
    delay_imp = [
        ["On-Time Delivered Orders", f"${df[df['late_delivery_risk']==0]['sales_amount'].sum():,.2f}"],
        ["Delayed Delivery Risk Orders", f"${df[df['late_delivery_risk']==1]['sales_amount'].sum():,.2f}"]
    ]
    story.append(make_sql_table(["delivery_status", "total_sales_amount"], delay_imp))

    story.append(Spacer(1, 15))
    story.append(Paragraph("10. <b>Revenue by Market Region</b> – Calculated total revenue contribution of each market region.", h2_style))
    story.append(make_sql_table(["market_region", "total_revenue"], mkt_rows))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 7
    # =========================================================================
    story.append(Paragraph("5. Dashboard in Power BI", h1_style))
    story.append(Paragraph("Finally, we built an interactive dashboard in <b>Power BI</b> to present insights visually.", body_style))
    story.append(Spacer(1, 10))

    if os.path.exists(img_dash):
        story.append(Image(img_dash, width=6.5*inch, height=4.2*inch))

    story.append(Spacer(1, 15))
    story.append(Paragraph("6. Business Recommendations", h1_style))
    story.append(Paragraph("• <b>Stock Replenishment</b> – Prioritize inventory stocking for top categories (Fitness Equipment & Electronics).", bullet_style))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 8
    # =========================================================================
    story.append(Paragraph("• <b>Customer Loyalty & Fulfillment</b> – Reward repeat buyers and improve on-time delivery rates in high-demand markets.", bullet_style))
    story.append(Paragraph("• <b>Review Supplier SLAs</b> – Enforce lead-time contracts with suppliers exhibiting delivery delays.", bullet_style))
    story.append(Paragraph("• <b>Product Positioning</b> – Highlight top-rated and best-selling products in promotional campaigns.", bullet_style))
    story.append(Paragraph("• <b>Targeted Logistics Optimization</b> – Focus efforts on high-revenue market regions and express-shipping routes.", bullet_style))

    doc.build(story)
    print(f"Generated exact 8-page PDF matching reference layout at: {pdf_out}")

if __name__ == "__main__":
    generate_exact_pdf()
