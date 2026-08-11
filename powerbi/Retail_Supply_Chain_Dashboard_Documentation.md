# Power BI Dashboard Specification & DAX Documentation
## SmartRetail Supply Chain Analytics & Inventory Intelligence Platform

### File Name: `Retail_Supply_Chain_Dashboard.pbix`

---

## 1. Data Model Architecture & Relationships

The Power BI data model is implemented as a **Star Schema** with `FactSales`, `FactInventory`, and `FactSupplierDelivery` connected to key dimension tables via 1:N single-direction filtering relationships:

- `FactSales[date_key]` $\rightarrow$ `DimDate[date_key]` (1:N)
- `FactSales[product_id]` $\rightarrow$ `DimProduct[product_id]` (1:N)
- `FactSales[warehouse_id]` $\rightarrow$ `DimWarehouse[warehouse_id]` (1:N)
- `FactSales[supplier_id]` $\rightarrow$ `DimSupplier[supplier_id]` (1:N)
- `FactInventory[product_id]` $\rightarrow$ `DimProduct[product_id]` (1:N)
- `FactInventory[warehouse_id]` $\rightarrow$ `DimWarehouse[warehouse_id]` (1:N)
- `FactSupplierDelivery[supplier_id]` $\rightarrow$ `DimSupplier[supplier_id]` (1:N)

---

## 2. Comprehensive DAX Measures Library

### Core Financial & Sales Measures
```dax
Total Revenue = SUM(FactSales[sales_amount])

Total Orders = DISTINCTCOUNT(FactSales[order_id])

Total Quantity Sold = SUM(FactSales[quantity])

Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)

Average Selling Price = DIVIDE([Total Revenue], [Total Quantity Sold], 0)

Total Profit = SUM(FactSales[order_profit])

Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)
```

### Inventory & Stockout Risk Measures
```dax
Total Inventory Value = 
SUMX(
    FactInventory, 
    FactInventory[stock_quantity] * RELATED(DimProduct[unit_cost])
)

Low Stock SKU Count = 
CALCULATE(
    COUNTROWS(FactInventory), 
    FactInventory[stockout_risk] = 1
)

Critical Stockout Count = 
CALCULATE(
    COUNTROWS(FactInventory), 
    FactInventory[stock_quantity] <= RELATED(DimProduct[safety_stock])
)

Catalog Stockout Risk % = 
DIVIDE([Low Stock SKU Count], COUNTROWS(FactInventory), 0)

Inventory Turnover Ratio = 
DIVIDE([Total Revenue], [Total Inventory Value], 0)
```

### Supplier & Logistics Performance Measures
```dax
Total Deliveries = COUNTROWS(FactSupplierDelivery)

Delayed Deliveries Count = 
CALCULATE(
    COUNTROWS(FactSupplierDelivery), 
    FactSupplierDelivery[delay_days] > 0
)

Supplier Delay Rate % = 
DIVIDE([Delayed Deliveries Count], [Total Deliveries], 0)

On-Time Delivery % = 1 - [Supplier Delay Rate %]

Average Delivery Delay Days = 
AVERAGE(FactSupplierDelivery[delay_days])
```

### Time-Intelligence & Growth Measures
```dax
Monthly Revenue = 
CALCULATE(
    [Total Revenue], 
    DATESMTD(DimDate[full_date])
)

Previous Month Revenue = 
CALCULATE(
    [Total Revenue], 
    PREVIOUSMONTH(DimDate[full_date])
)

Revenue Growth % = 
DIVIDE([Total Revenue] - [Previous Month Revenue], [Previous Month Revenue], 0)
```

---

## 3. Dashboard Page Blueprint (6 Pages)

### Page 1 — Executive Overview
- **Header KPIs**: Total Revenue, Total Orders, Total Profit, Supplier Delay Rate %, Critical Stockout Count.
- **Visual 1**: Monthly Revenue Trend (Line Chart).
- **Visual 2**: Category Revenue Share (Horizontal Bar Chart).
- **Visual 3**: Regional Market Revenue Breakdown (Donut Chart).
- **Visual 4**: Inventory Stock Status Distribution (Stacked Bar Chart).
- **Slicers**: Year, Quarter, Market, Department.

### Page 2 — Sales Performance
- **Visual 1**: Daily/Weekly/Monthly Revenue Trends (Area Chart).
- **Visual 2**: Top 10 & Bottom 10 Products Table (Sorted by Revenue & Quantity).
- **Visual 3**: Monthly Revenue by Department (Stacked Column Chart).
- **Visual 4**: Quantity vs Discount Correlation (Scatter Plot).

### Page 3 — Inventory Intelligence
- **Visual 1**: Stock Quantity vs Reorder Level per Category (Clustered Bar Chart).
- **Visual 2**: Stockout Risk Frequency by Warehouse (Pie Chart).
- **Visual 3**: Fast-Moving vs Slow-Moving SKU Matrix (Matrix Table).
- **Visual 4**: Automated Reorder Recommendation Alert Card (Table Visual with Conditional Formatting).

### Page 4 — Supplier Performance
- **Visual 1**: Vendor Reliability Leaderboard (Table sorted by On-Time Delivery %).
- **Visual 2**: Average Delivery Delay (Days) per Supplier (Bar Chart).
- **Visual 3**: Late Delivery Risk % by Vendor (Column Chart).
- **Visual 4**: Revenue Impact of Supplier Delays (KPI Cards).

### Page 5 — Warehouse Analytics
- **Visual 1**: Revenue & Profit Fulfilled per Warehouse (Clustered Column Chart).
- **Visual 2**: Warehouse Capacity Utilization % (Gauge Visuals).
- **Visual 3**: Low Stock Count per Fulfillment Hub (Bar Chart).

### Page 6 — Product Drill-Down
- **Product Selector Slicer**: Dropdown listing all 50 SKUs.
- **Product KPI Cards**: Unit Price, Unit Cost, Current Stock, Reorder Point, Total Units Sold, Profit Margin.
- **Historical Sales Velocity Chart**: Line chart showing monthly quantity and revenue.
- **Supplier Lead Time & Risk Badge**: Displaying vendor rating and on-time delivery score.
