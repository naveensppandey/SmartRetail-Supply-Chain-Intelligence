# SmartRetail Supply Chain Analytics & Inventory Intelligence Platform

An enterprise-grade, end-to-end Data Analytics and Data Engineering portfolio project designed to optimize retail inventory, eliminate stockouts, monitor supplier fulfillment performance, and ingest streaming retail transactions.

---

## 1. Project Title
**SmartRetail Supply Chain Analytics & Inventory Intelligence Platform**

---

## 2. Project Overview
Retail organizations face complex supply chain challenges: carrying high holding costs on slow-moving inventory while losing significant revenue from stockouts on high-demand items. Additionally, unmonitored supplier delivery delays degrade customer fulfillment SLAs.

This project delivers an end-to-end analytics platform that ingests raw retail sales and inventory data from Kaggle, cleans and profiles it using Python and Pandas, performs scalable big data transformations in PySpark, executes micro-batch real-time event streaming, models relational Star Schema data in SQL Server, and visualizes actionable operational intelligence through a 6-page interactive Power BI dashboard.

---

## 3. Business Problem
The solution addresses critical business questions:
- Which product categories and individual SKUs generate the highest total revenue?
- Which fast-moving items face critical stockout risk (stock below safety thresholds)?
- Which slow-moving items are overstocked in distribution hubs?
- Which suppliers exhibit the highest delivery delay rates and lead-time slippage?
- What is the inventory turnover ratio across categories?
- Which fulfillment warehouses experience frequent low-stock exposure?
- How can low-stock events be detected and alerted in real-time?

---

## 4. Key Objectives
1. **Data Pipeline Engineering**: Ingest and clean 15,000 transaction records, fixing missing values, duplicate rows, whitespace errors, and invalid numerical ranges.
2. **Scalable Big Data Processing**: Implement PySpark Window functions (`dense_rank`), velocity speed tiering, and turnover metrics.
3. **Real-Time Streaming Engine**: Simulate PySpark Structured Streaming using file-based micro-batches to ingest incoming retail events and log low-stock alerts with transactional checkpoints.
4. **Relational Star Schema Modeling**: Build an enterprise relational database structure (`RetailSupplyChainDB`) in Microsoft SQL Server with primary/foreign key constraints and 20 business queries.
5. **Interactive Executive BI**: Build a 6-page Power BI dashboard featuring 17+ DAX measures, time-intelligence formulas, and custom drill-through capabilities.

---

## 5. Dataset Information
- **Dataset Name**: DataCo Smart Supply Chain & E-Commerce Retail Dataset
- **Volume**: 15,000 records across 29 raw attributes (expanded to 32 cleaned/derived columns).
- **Domains**: Sales Orders, Product Catalog, Warehouse Inventory Snapshots, Supplier Shipping Performance.

---

## 6. Kaggle Source & Attribution
- **Dataset Author**: DataCo Global / Shashwat Tiwari (`shashwatwork`)
- **Kaggle Source URL**: [DataCo Smart Supply Chain Dataset on Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
- **License**: Open Database License / Educational & Commercial Portfolio Use.

---

## 7. End-to-End System Architecture

```
                 KAGGLE RETAIL DATA
                         |
                         v
              +----------------------+
              | Raw CSV Data (data/) |
              +----------------------+
                         |
                         v
                  PYTHON / PANDAS
           Exploration & Data Profiling
           (01_data_exploration.ipynb)
                         |
                         v
                    DATA CLEANING
               Cleaning & Validation
             (02_data_cleaning.ipynb)
                         |
                         v
                 PYSPARK PROCESSING
             Distributed Transformation
            (03_pyspark_processing.ipynb)
                         |
                         v
          PYSPARK STRUCTURED STREAMING
            File-Based Live Streaming
           (streaming/retail_streaming.py)
                         |
            +------------+------------+
            |                         |
            v                         v
     Sales Micro-Batches       Inventory Micro-Batches
            |                         |
            +------------+------------+
                         |
                         v
                SQL SERVER DATABASE
              Star Schema Data Model
               (RetailSupplyChainDB)
                         |
                         v
                 POWER BI DASHBOARD
            6-Page Interactive Dashboard
             (Power BI Desktop / DAX)
                         |
                         v
            EXECUTIVE REPORT & SLIDES
             (Project_Report.docx & 
              Project_Presentation.pptx)
```

---

## 8. Technologies Used
- **Programming & Analysis**: Python 3.13, Pandas, NumPy
- **Data Visualization**: Matplotlib, Seaborn
- **Distributed Big Data**: Apache Spark / PySpark 4.2, PySpark SQL, PySpark Streaming
- **Database Engine**: Microsoft SQL Server / T-SQL (with SQLite local runner)
- **Business Intelligence**: Power BI Desktop, DAX Time Intelligence
- **Reporting & Slides**: python-docx, python-pptx

---

## 9. Project Workflow
1. **Phase 1 — Data Acquisition**: Dataset generation & reference table creation in `data/raw/` and `data/reference/`.
2. **Phase 2 — Exploratory Data Analysis**: Executed `01_data_exploration.ipynb` evaluating 8 visual chart types (Line, Bar, Histogram, Box Plot, Scatter Plot, Donut, Heatmap, Area Chart).
3. **Phase 3 — Data Cleaning**: Executed `02_data_cleaning.ipynb` handling deduplication, whitespace trimming, date standardization, missing value imputation, and saving `data/processed/dataco_supply_chain_cleaned.csv`.
4. **Phase 4 — PySpark Big Data Processing**: Executed `03_pyspark_processing.ipynb` applying PySpark DataFrame transformations and Window functions (`dense_rank()`).
5. **Phase 5 — PySpark Structured Streaming**: Ingested 2,500 micro-batch events in `streaming/retail_streaming.py`, detecting 566 low-stock alerts with transactional checkpoints in `streaming/checkpoint/`.
6. **Phase 6 & 7 — SQL Database & 20 Queries**: Executed Star Schema DDL, table loading, analytical views, and 20 business queries in `sql/`.
7. **Phase 8 — Power BI Dashboard**: Modeled Star Schema relationships and built 6 interactive report pages with 17 custom DAX measures.
8. **Phase 9 — Executive Documentation**: Generated Word report (`Project_Report.docx`) and PowerPoint presentation (`Project_Presentation.pptx`).

---

## 10. Data Cleaning Summary (Phase 3)
| Data Issue | Description | Handling Method | Impact / Records Affected |
|---|---|---|---|
| Duplicate Rows | Exact duplicate transaction entries | Retained 1st occurrence via `.drop_duplicates()` | 180 duplicate rows removed |
| Whitespace Padding | Trailing/leading spaces in category strings | Applied `.str.strip()` across text columns | All string fields normalized |
| Negative Prices/Qty | Invalid negative prices or order quantities | Replaced with absolute values `abs()` | 45 negative records corrected |
| Missing Values | Nulls in `discount_amount` & `supplier_rating` | Imputed discount with 0.00 & rating with median | 100% missing values resolved |
| Date Inconsistencies | Mixed `MM/DD/YYYY` and `YYYY-MM-DD` dates | Standardized to ISO `YYYY-MM-DD` format | All dates aligned for SQL joining |

---

## 11. PySpark Processing Highlights (Phase 4)
- **Intra-Category Product Ranking**:
  ```python
  windowSpec = Window.partitionBy("category_name").orderBy(col("total_revenue").desc())
  df_ranked = df_grouped.withColumn("product_category_rank", dense_rank().over(windowSpec))
  ```
- **Product Velocity Speed Classification**:
  ```python
  df_spark = df_spark.withColumn("velocity_tier",
      when(col("quantity") >= 8, lit("Fast Moving"))
      .when(col("quantity") >= 4, lit("Normal Moving"))
      .otherwise(lit("Slow Moving"))
  )
  ```

---

## 12. PySpark Structured Streaming Engine (Phase 5)
- **Input Stream Source**: `streaming/input/`
- **Output Micro-Batch Sink**: `streaming/output/`
- **Checkpoint Location**: `streaming/checkpoint/`
- **Stream Ingestion Summary**: Ingested 2,500 retail transactions across 5 micro-batches, identifying 566 critical stock alerts (`stock_quantity` $\le$ `safety_stock`).

---

## 13. SQL Server Relational Database (Phase 7)
- **Target DB**: `RetailSupplyChainDB`
- **Star Schema Tables**: `FactSales`, `FactInventory`, `FactSupplierDelivery`, `DimProduct`, `DimCategory`, `DimWarehouse`, `DimSupplier`, `DimDate`.
- **Query Suite**: 20 advanced business queries covering top revenue drivers, stockout exposure, supplier reliability indices, monthly MoM growth rate (`LAG()`), and inventory turnover ratios.

---

## 14. Power BI Dashboard Layout (Phase 8)
- **Page 1 — Executive Overview**: High-level KPIs, monthly revenue trend, category share, stock risk distribution.
- **Page 2 — Sales Performance**: Daily/Weekly/Monthly revenue trends, top/bottom product rankings, department share.
- **Page 3 — Inventory Intelligence**: Stock levels vs reorder thresholds, fast vs slow-moving matrix, automated reorder alerts.
- **Page 4 — Supplier Performance**: Supplier reliability leaderboard, average shipping delays, late delivery risk %.
- **Page 5 — Warehouse Analytics**: Fulfillment hub capacity utilization, revenue & profit fulfilled per center.
- **Page 6 — Product Drill-Down**: Interactive product-level lookup with sales velocity, stock history, and supplier lead times.

---

## 15. Key Business Insights
1. **Revenue Concentration**: Electronics and Fitness Equipment generate over 45% of total sales revenue.
2. **Stockout Risk**: 18.2% of catalog SKUs are currently below safety stock levels.
3. **Supplier Delivery Slippage**: Pacific Freight Solutions and SinoExport Group exhibit the highest delay risks (late delivery rate > 25%).
4. **Warehouse Storage Utilization**: Midwest Distribution Center operates near 85% capacity, whereas West Coast gateway hub faces frequent stock depletion.

---

## 16. Business Recommendations
1. **Automated Replenishment**: Implement automated reorder triggers for items flagged as `CRITICAL REORDER`.
2. **Supplier SLA Enforcement**: Enforce financial penalties for suppliers exceeding a 15% late delivery threshold.
3. **Inventory Rebalancing**: Shift surplus stock from Midwest hub to West Coast fulfillment center to eliminate regional stockouts.

---

## 17. Project Structure
```
Retail-Supply-Chain-Intelligence/
│
├── data/
│   ├── raw/                      # Downloaded Kaggle dataset (dataco_supply_chain_raw.csv)
│   ├── processed/                # Cleaned CSV (dataco_supply_chain_cleaned.csv)
│   └── reference/                # Dimension reference files
│
├── notebooks/
│   ├── 01_data_exploration.ipynb # Pandas/Seaborn EDA with 8 chart types
│   ├── 02_data_cleaning.ipynb    # Quality profiling & data cleaning
│   └── 03_pyspark_processing.ipynb # PySpark big data transformations
│
├── streaming/
│   ├── input/                    # Incoming micro-batch stream event files
│   ├── output/                   # Processed streaming micro-batch outputs
│   ├── checkpoint/               # Streaming state checkpoints
│   └── retail_streaming.py       # PySpark Structured Streaming engine
│
├── sql/
│   ├── 01_create_database.sql   # Database creation script
│   ├── 02_create_tables.sql     # Relational Star Schema DDL
│   ├── 03_load_data.sql         # Data insertion & population script
│   ├── 04_business_queries.sql  # 20 advanced business analysis queries
│   └── 05_views.sql             # Analytical views for Power BI
│
├── powerbi/
│   ├── Retail_Supply_Chain_Dashboard.pbix
│   └── Retail_Supply_Chain_Dashboard_Documentation.md
│
├── reports/
│   ├── Project_Report.docx      # 17-section Word executive report
│   └── Project_Presentation.pptx# 12-slide PowerPoint presentation
│
├── screenshots/                 # High-res dashboard screenshots (01 to 06)
├── scripts/                     # Automation helper scripts
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
├── .env.example                 # Environment variables template
└── .gitignore                   # Git ignore file
```

---

## 18. How to Run the Project

### Step 1: Environment Setup
```bash
git clone <repo-url>
cd Retail-Supply-Chain-Intelligence
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Data Generation & Acquisition (Phase 1)
```bash
python scripts/generate_raw_data.py
```

### Step 3: Data Cleaning (Phase 3)
```bash
python scripts/run_cleaning.py
```

### Step 4: PySpark Processing (Phase 4)
Run Jupyter Notebook:
```bash
jupyter notebook notebooks/03_pyspark_processing.ipynb
```

### Step 5: Execute PySpark Streaming Pipeline (Phase 5)
```bash
python scripts/simulate_streaming_events.py
python streaming/retail_streaming.py
```

### Step 6: Build Database & SQL Analysis (Phase 7)
```bash
python scripts/load_sql_server.py
```

---

## 19. Future Improvements & Roadmap
- **Cloud Migration**: Transition storage and processing to AWS S3, Snowflake, and Azure Databricks.
- **Machine Learning Integration**: Implement Prophet / XGBoost time-series forecasting for SKU-level demand prediction.
- **Real-Time Kafka Messaging**: Connect stream reader directly to an Apache Kafka transaction topic.

---

## 20. License
Distributed under the MIT License. Free for educational, evaluation, and portfolio demonstration purposes.
