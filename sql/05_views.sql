-- ===============================================================================
-- SmartRetail Supply Chain Analytics & Inventory Intelligence Platform
-- SQL Script 05: Analytical Views for Power BI Reporting
-- Target Engine: Microsoft SQL Server (T-SQL)
-- ===============================================================================

USE RetailSupplyChainDB;
GO

-- 1. Executive Summary View
IF OBJECT_ID('dbo.vw_ExecutiveSummary', 'V') IS NOT NULL DROP VIEW dbo.vw_ExecutiveSummary;
GO
CREATE VIEW dbo.vw_ExecutiveSummary AS
SELECT 
    s.order_id,
    s.order_date,
    s.market,
    s.order_city,
    s.order_country,
    p.product_id,
    p.product_name,
    p.category_name,
    p.department_name,
    s.quantity,
    s.sales_amount,
    s.discount_amount,
    s.order_profit,
    w.warehouse_name,
    sup.supplier_name,
    sd.delay_days,
    sd.late_delivery_risk,
    inv.stock_quantity,
    inv.reorder_level,
    inv.stockout_risk,
    inv.reorder_recommendation
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
JOIN dbo.DimWarehouse w ON s.warehouse_id = w.warehouse_id
JOIN dbo.DimSupplier sup ON s.supplier_id = sup.supplier_id
LEFT JOIN dbo.FactSupplierDelivery sd ON s.order_id = sd.order_id
LEFT JOIN dbo.FactInventory inv ON s.product_id = inv.product_id AND s.warehouse_id = inv.warehouse_id;
GO

-- 2. Sales Performance View
IF OBJECT_ID('dbo.vw_SalesPerformance', 'V') IS NOT NULL DROP VIEW dbo.vw_SalesPerformance;
GO
CREATE VIEW dbo.vw_SalesPerformance AS
SELECT 
    d.year_num,
    d.quarter_num,
    d.month_num,
    d.month_name,
    p.category_name,
    p.product_name,
    SUM(s.quantity) AS total_quantity,
    SUM(s.sales_amount) AS total_sales,
    SUM(s.order_profit) AS total_profit,
    COUNT(DISTINCT s.order_id) AS total_orders
FROM dbo.FactSales s
JOIN dbo.DimDate d ON s.date_key = d.date_key
JOIN dbo.DimProduct p ON s.product_id = p.product_id
GROUP BY d.year_num, d.quarter_num, d.month_num, d.month_name, p.category_name, p.product_name;
GO

-- 3. Supplier Performance View
IF OBJECT_ID('dbo.vw_SupplierPerformance', 'V') IS NOT NULL DROP VIEW dbo.vw_SupplierPerformance;
GO
CREATE VIEW dbo.vw_SupplierPerformance AS
SELECT 
    sup.supplier_id,
    sup.supplier_name,
    sup.country,
    sup.supplier_rating,
    COUNT(sd.delivery_id) AS total_deliveries,
    SUM(CASE WHEN sd.late_delivery_risk = 1 THEN 1 ELSE 0 END) AS late_deliveries,
    AVG(CAST(sd.delay_days AS FLOAT)) AS avg_delay_days,
    ROUND((1 - (CAST(SUM(CASE WHEN sd.late_delivery_risk = 1 THEN 1 ELSE 0 END) AS FLOAT) / NULLIF(COUNT(sd.delivery_id), 0))) * 100, 2) AS ontime_delivery_pct
FROM dbo.DimSupplier sup
LEFT JOIN dbo.FactSupplierDelivery sd ON sup.supplier_id = sd.supplier_id
GROUP BY sup.supplier_id, sup.supplier_name, sup.country, sup.supplier_rating;
GO

PRINT 'Analytical Views Created Successfully.';
GO
