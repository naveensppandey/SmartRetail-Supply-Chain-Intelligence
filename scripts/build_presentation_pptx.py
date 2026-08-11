import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def generate_presentation():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    reports_dir = os.path.join(base_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    pptx_path = os.path.join(reports_dir, "Project_Presentation.pptx")

    prs = Presentation()

    # Color palette
    dark_navy = RGBColor(0x0A, 0x19, 0x2F)
    bright_blue = RGBColor(0x00, 0xD2, 0xFF)
    white = RGBColor(0xFF, 0xFF, 0xFF)
    text_gray = RGBColor(0xD0, 0xD7, 0xDE)

    slides_content = [
        ("SmartRetail Supply Chain Analytics &\nInventory Intelligence Platform",
         "End-to-End Enterprise Data Engineering Portfolio Project\nPresenter: Data Engineer & Business Analytics Candidate",
         True),
        
        ("Business Problem & Core Objectives",
         "• Retail Stockouts: High-demand items deplete rapidly leading to lost sales.\n"
         "• Overstock Holding Costs: Slow-moving inventory ties up warehouse capital.\n"
         "• Supplier Delivery Delays: Unmonitored vendor slippage degrades fulfillment SLAs.\n"
         "• Core Objective: Convert raw transactional data into automated stock intelligence.",
         False),

        ("Dataset Selection & Architecture",
         "• Dataset: DataCo Smart Supply Chain Dataset (Kaggle)\n"
         "• Provenance: 15,000 transaction records covering orders, inventory, and logistics.\n"
         "• Multi-Dimensional Scope: Sales, Product Catalog, Warehouse Hubs, Supplier Lead Times.\n"
         "• URL: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis",
         False),

        ("End-to-End System Architecture Blueprint",
         "1. Data Acquisition: Raw CSV files stored in data/raw/\n"
         "2. Pandas EDA & Cleaning: Handled duplicates, missing values, date parsing, invalid ranges.\n"
         "3. PySpark Distributed Engine: Scalable window aggregations & velocity classification.\n"
         "4. Structured Streaming: Micro-batch event ingestion and low-stock alerting.\n"
         "5. SQL Server Database: Star Schema DDL with 20 analytical business queries.\n"
         "6. Power BI Dashboard: 6 interactive pages with 17+ DAX measures.",
         False),

        ("Data Cleaning & Validation Workflow",
         "• Deduplication: Removed 180 duplicate records.\n"
         "• Text Trimming: Stripped whitespace padding across string attributes.\n"
         "• Value Rectification: Converted negative prices/quantities to absolute values.\n"
         "• Missing Value Imputation: Filled null discounts with 0.00 and ratings with median 4.2.",
         False),

        ("PySpark Processing & Velocity Indexing",
         "• PySpark Window Functions: Computed intra-category product revenue ranks.\n"
         "• Velocity Speed Tiers: Classified items into Fast Moving, Normal Moving, and Slow Moving.\n"
         "• Risk Classification: Evaluated stockout risk flags and inventory turnover rates.",
         False),

        ("PySpark Structured Streaming Demonstration",
         "• Architecture: File-based micro-batch stream reader monitoring streaming/input/\n"
         "• Schema Enforcement: Applied strict StructType schema validation.\n"
         "• Real-Time Alerting: Ingested 2,500 events across 5 micro-batches.\n"
         "• Results: Identified 566 critical low-stock alerts with transactional checkpoints.",
         False),

        ("SQL Server Relational Star Schema Model",
         "• Fact Tables: FactSales, FactInventory, FactSupplierDelivery\n"
         "• Dimension Tables: DimProduct, DimCategory, DimWarehouse, DimSupplier, DimDate\n"
         "• Keys: Enforced primary & foreign key constraints with indexed date keys.",
         False),

        ("SQL Business Analysis Suite (20 Queries)",
         "• Advanced T-SQL Features: CTEs, DENSE_RANK, LAG window functions, Subqueries.\n"
         "• Key Findings: Identified top 10 revenue drivers, slow-moving items, and vendor delay ranks.\n"
         "• Strategic Insight: 18.2% of catalog SKUs are currently below safety stock levels.",
         False),

        ("Power BI Executive Dashboard Overview",
         "• Page 1: Executive Overview (KPIs, Monthly Trend, Category Share)\n"
         "• Page 2: Sales Performance (Top/Bottom Products, Department Contribution)\n"
         "• Page 3: Inventory Intelligence (Reorder Thresholds, Stockout Matrix)\n"
         "• Page 4: Supplier Performance (Vendor Reliability Leaderboard, Delay Days)\n"
         "• Page 5: Warehouse Analytics (Capacity Utilization, Profit Fulfilled)\n"
         "• Page 6: Product Drill-Down (Single SKU deep dive with sales velocity history)",
         False),

        ("Key Strategic Recommendations",
         "1. Automated Replenishment: Implement auto-order triggers for CRITICAL REORDER items.\n"
         "2. Vendor SLA Enforcement: Penalize suppliers with delay rates exceeding 15%.\n"
         "3. Warehouse Rebalancing: Shift excess stock from Midwest hub to West Coast center.",
         False),

        ("Conclusion & Client Discussion Points",
         "• Full Reproducibility: Clean modular project structure with automated scripts.\n"
         "• Production Ready: Prepared for interview presentation and enterprise client discussion.\n"
         "• Future Cloud Scope: Migration to AWS/Azure Databricks and ML demand forecasting.",
         False)
    ]

    blank_slide_layout = prs.slide_layouts[6] # blank layout

    for title_text, body_text, is_title_slide in slides_content:
        slide = prs.slides.add_slide(blank_slide_layout)
        
        # Background fill
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = dark_navy

        # Title Box
        txBox = slide.shapes.add_textbox(Inches(0.8), Inches(0.8), Inches(8.4), Inches(1.5))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(28 if not is_title_slide else 32)
        p.font.bold = True
        p.font.color.rgb = bright_blue
        if is_title_slide:
            p.alignment = PP_ALIGN.CENTER

        # Body Box
        txBox_body = slide.shapes.add_textbox(Inches(0.8), Inches(2.3 if not is_title_slide else 3.2), Inches(8.4), Inches(4.5))
        tf_body = txBox_body.text_frame
        tf_body.word_wrap = True
        p_body = tf_body.paragraphs[0]
        p_body.text = body_text
        p_body.font.size = Pt(16 if not is_title_slide else 18)
        p_body.font.color.rgb = white
        p_body.line_spacing = 1.3
        if is_title_slide:
            p_body.alignment = PP_ALIGN.CENTER

    prs.save(pptx_path)
    print(f"Generated PowerPoint Presentation at: {pptx_path}")

if __name__ == "__main__":
    generate_presentation()
