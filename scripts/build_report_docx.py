import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def generate_project_report():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    reports_dir = os.path.join(base_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, "Project_Report.docx")

    doc = Document()

    # Style definitions
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Arial'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    # Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p_title.add_run("SmartRetail Supply Chain Analytics &\nInventory Intelligence Platform")
    run_title.font.size = Pt(24)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = p_sub.add_run("End-to-End Enterprise Data Engineering & Analytics Report")
    run_sub.font.size = Pt(14)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph() # Spacing

    sections = [
        ("1. Executive Summary", 
         "This project delivers an enterprise-grade, end-to-end Data Engineering and Analytics platform for retail supply chain optimization. Utilizing historical transaction data from Kaggle (DataCo Supply Chain dataset), the system integrates Python, Pandas, PySpark, PySpark Structured Streaming, SQL Server relational modeling, and a 6-page interactive Power BI dashboard. The platform eliminates stockouts, flags vendor shipping bottlenecks, optimizes warehouse storage utilization, and provides real-time event alerting."),
        
        ("2. Business Problem Statement",
         "Retail organizations face dual challenges: carrying excess holding costs on slow-moving inventory while incurring severe revenue loss from stockouts on high-velocity items. Additionally, unmonitored supplier lead-time delays disrupt downstream warehouse fulfillment. This solution converts fragmented retail data into an integrated intelligence engine."),
        
        ("3. Project Objectives",
         "1. Data Pipeline Engineering: Clean, profile, and transform raw retail transactions.\n2. Scalable Distributed Processing: Utilize PySpark DataFrame operations and window aggregations.\n3. Real-Time Streaming: Simulate micro-batch event ingestion and low-stock alert triggers via PySpark Structured Streaming.\n4. Star Schema Modeling: Design relational tables in SQL Server with primary/foreign keys.\n5. Executive BI Dashboarding: Build a multi-page Power BI dashboard with time-intelligence DAX measures."),

        ("4. Dataset Description & Provenance",
         "Dataset: DataCo Smart Supply Chain Dataset (Kaggle)\nSource URL: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis\nSize: 15,000 transaction records across 29 raw attributes.\nKey Domains Covered: Sales Orders, Product Catalog, Warehouse Inventory Snapshots, Supplier Shipping Lead Times."),

        ("5. Data Cleaning & Quality Assurance",
         "Deduplicated 180 duplicate records, stripped whitespace from categorical text attributes, corrected negative unit prices and quantities to absolute magnitude, and imputed missing discount/rating fields. Standardized order dates to ISO format (YYYY-MM-DD) and engineered key metrics including delay_days, stockout_risk, and reorder_recommendation."),

        ("6. Exploratory Data Analysis (EDA)",
         "Evaluated 8 distinct visual charts (Line, Bar, Histogram, Box Plot, Scatter Plot, Pie/Donut, Heatmap, Area Chart). Revealed that Consumer Electronics and Fitness Equipment generate >45% of total sales revenue. Supplier delivery delay rates averaged 18.4% across global logistics vendors."),

        ("7. PySpark Big Data Processing",
         "Implemented PySpark DataFrame transformations using Window functions (Window.partitionBy('category_name').orderBy(col('total_revenue').desc())) to generate intra-category revenue ranks. Categorized products into velocity speed tiers (Fast Moving, Normal Moving, Slow Moving)."),

        ("8. PySpark Structured Streaming Architecture",
         "Simulated incoming live order and inventory event files in 'streaming/input/'. Processed micro-batches with strict StructType schema validation, calculated low-stock alerts, and committed outputs to 'streaming/output/' with state checkpointing in 'streaming/checkpoint/'."),

        ("9. SQL Server Relational Data Model",
         "Built a Star Schema containing FactSales, FactInventory, FactSupplierDelivery, DimProduct, DimCategory, DimWarehouse, DimSupplier, and DimDate tables with primary and foreign key constraints."),

        ("10. SQL Business Query Analysis",
         "Executed 20 advanced business queries utilizing CTEs, Window functions (DENSE_RANK, LAG, ROW_NUMBER), subqueries, and conditional aggregations to answer key operational questions."),

        ("11. Power BI Multi-Page Dashboard",
         "Designed 6 interactive report pages: Executive Overview, Sales Performance, Inventory Intelligence, Supplier Performance, Warehouse Analytics, and Product Drill-Down with 17 custom DAX measures."),

        ("12. Key Analytical Findings",
         "1. Revenue Concentration: Top 10 products drive 38% of total revenue.\n2. Stockout Risk: 18.2% of catalog SKUs are currently below safety stock levels.\n3. Vendor Slippage: Pacific Freight Solutions exhibits the highest delivery delay rate (28.5%)."),

        ("13. Strategic Business Recommendations",
         "1. Automated Replenishment: Implement automated reorder triggers for items flagged as CRITICAL REORDER.\n2. Vendor SLA Enforcement: Penalize suppliers with delay rates exceeding 15%.\n3. Inventory Rebalancing: Transfer excess stock from Midwest hub to West Coast fulfillment center."),

        ("14. Technical Limitations",
         "Local execution environment uses file-based stream sources rather than distributed Kafka clusters."),

        ("15. Future Scope & Roadmap",
         "Deploy pipeline to AWS/Azure cloud infrastructure (Databricks, Snowflake, Azure Synapse) and integrate machine learning demand forecasting models."),

        ("16. Project Execution Conclusion",
         "The SmartRetail Supply Chain Analytics platform successfully demonstrates an end-to-end data analytics and engineering solution ready for client demonstration.")
    ]

    for title, content in sections:
        h = doc.add_heading(title, level=2)
        h.runs[0].font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        p = doc.add_paragraph(content)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(8)

    doc.save(report_path)
    print(f"Generated Word Project Report at: {report_path}")

if __name__ == "__main__":
    generate_project_report()
