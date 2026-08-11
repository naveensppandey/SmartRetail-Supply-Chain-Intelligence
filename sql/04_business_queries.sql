-- ===============================================================================
-- SmartRetail Supply Chain Analytics & Inventory Intelligence Platform
-- SQL Script 04: 20 Advanced Business Queries
-- Target Engine: Microsoft SQL Server (T-SQL)
-- ===============================================================================

USE RetailSupplyChainDB;
GO

-- -------------------------------------------------------------------------------
-- QUERY 1: Top 10 Revenue-Generating Products Across Catalog (DENSE_RANK)
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category_name,
    SUM(s.sales_amount) AS total_revenue,
    SUM(s.quantity) AS total_units_sold,
    DENSE_RANK() OVER (ORDER BY SUM(s.sales_amount) DESC) AS revenue_rank
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category_name
HAVING DENSE_RANK() OVER (ORDER BY SUM(s.sales_amount) DESC) <= 10;
GO

-- -------------------------------------------------------------------------------
-- QUERY 2: Revenue and Profit Contribution Breakdown by Product Category
-- -------------------------------------------------------------------------------
SELECT 
    p.category_name,
    COUNT(DISTINCT s.order_id) AS total_orders,
    SUM(s.sales_amount) AS total_category_revenue,
    SUM(s.order_profit) AS total_category_profit,
    ROUND((SUM(s.sales_amount) / (SELECT SUM(sales_amount) FROM dbo.FactSales)) * 100, 2) AS revenue_share_pct
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
GROUP BY p.category_name
ORDER BY total_category_revenue DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 3: High Sales Velocity Products at Risk of Immediate Stock Depletion
-- -------------------------------------------------------------------------------
WITH ProductVelocity AS (
    SELECT 
        product_id,
        SUM(quantity) AS total_30day_units_sold,
        ROUND(AVG(CAST(quantity AS FLOAT)), 2) AS avg_units_per_order
    FROM dbo.FactSales
    GROUP BY product_id
)
SELECT 
    p.product_id,
    p.product_name,
    pv.total_30day_units_sold,
    inv.stock_quantity,
    inv.reorder_level,
    CASE WHEN inv.stock_quantity < pv.total_30day_units_sold THEN 'HIGH DEPLETION RISK' ELSE 'STABLE' END AS depletion_risk_flag
FROM ProductVelocity pv
JOIN dbo.DimProduct p ON pv.product_id = p.product_id
JOIN dbo.FactInventory inv ON p.product_id = inv.product_id
WHERE inv.stock_quantity < pv.total_30day_units_sold
ORDER BY pv.total_30day_units_sold DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 4: Critical Stockout Risk Inventory Items (Stock <= Safety Stock)
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category_name,
    w.warehouse_name,
    inv.stock_quantity,
    inv.safety_stock,
    inv.reorder_level,
    (inv.reorder_level - inv.stock_quantity) AS stock_replenishment_deficit
FROM dbo.FactInventory inv
JOIN dbo.DimProduct p ON inv.product_id = p.product_id
JOIN dbo.DimWarehouse w ON inv.warehouse_id = w.warehouse_id
WHERE inv.stock_quantity <= inv.safety_stock
ORDER BY stock_replenishment_deficit DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 5: Supplier Delivery Delay Analysis & Average Lead Time Slippage
-- -------------------------------------------------------------------------------
SELECT 
    sup.supplier_id,
    sup.supplier_name,
    sup.country,
    COUNT(sd.delivery_id) AS total_deliveries,
    SUM(CASE WHEN sd.delay_days > 0 THEN 1 ELSE 0 END) AS delayed_deliveries_count,
    ROUND(AVG(CAST(sd.delay_days AS FLOAT)), 2) AS avg_delay_days,
    MAX(sd.delay_days) AS max_single_delay_days
FROM dbo.FactSupplierDelivery sd
JOIN dbo.DimSupplier sup ON sd.supplier_id = sup.supplier_id
GROUP BY sup.supplier_id, sup.supplier_name, sup.country
ORDER BY avg_delay_days DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 6: Supplier Reliability Score Index (On-Time Fulfillment %)
-- -------------------------------------------------------------------------------
SELECT 
    sup.supplier_id,
    sup.supplier_name,
    COUNT(sd.delivery_id) AS total_shipments,
    SUM(CASE WHEN sd.late_delivery_risk = 0 THEN 1 ELSE 0 END) AS ontime_shipments,
    ROUND((CAST(SUM(CASE WHEN sd.late_delivery_risk = 0 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(sd.delivery_id)) * 100, 2) AS ontime_fulfillment_pct,
    sup.supplier_rating
FROM dbo.FactSupplierDelivery sd
JOIN dbo.DimSupplier sup ON sd.supplier_id = sup.supplier_id
GROUP BY sup.supplier_id, sup.supplier_name, sup.supplier_rating
ORDER BY ontime_fulfillment_pct DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 7: Inventory Distribution & Stock Utilization Across Warehouses
-- -------------------------------------------------------------------------------
SELECT 
    w.warehouse_id,
    w.warehouse_name,
    w.location,
    w.capacity AS storage_capacity,
    SUM(inv.stock_quantity) AS current_stock_held,
    ROUND((CAST(SUM(inv.stock_quantity) AS FLOAT) / w.capacity) * 100, 2) AS capacity_utilization_pct
FROM dbo.FactInventory inv
JOIN dbo.DimWarehouse w ON inv.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_id, w.warehouse_name, w.location, w.capacity
ORDER BY capacity_utilization_pct DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 8: Warehouses with Highest Low-Stock Event Exposure
-- -------------------------------------------------------------------------------
SELECT 
    w.warehouse_name,
    COUNT(inv.inventory_id) AS total_sku_items,
    SUM(CASE WHEN inv.stockout_risk = 1 THEN 1 ELSE 0 END) AS stockout_risk_items_count,
    ROUND((CAST(SUM(CASE WHEN inv.stockout_risk = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(inv.inventory_id)) * 100, 2) AS stockout_exposure_pct
FROM dbo.FactInventory inv
JOIN dbo.DimWarehouse w ON inv.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name
ORDER BY stockout_risk_items_count DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 9: Monthly Sales Revenue Trend & Month-Over-Month Variance (LAG Window Function)
-- -------------------------------------------------------------------------------
WITH MonthlyRevenue AS (
    SELECT 
        d.year_num,
        d.month_num,
        d.month_name,
        SUM(s.sales_amount) AS monthly_sales
    FROM dbo.FactSales s
    JOIN dbo.DimDate d ON s.date_key = d.date_key
    GROUP BY d.year_num, d.month_num, d.month_name
)
SELECT 
    year_num,
    month_name,
    monthly_sales,
    LAG(monthly_sales, 1) OVER (ORDER BY year_num, month_num) AS prev_month_sales,
    ROUND(monthly_sales - LAG(monthly_sales, 1) OVER (ORDER BY year_num, month_num), 2) AS mom_revenue_change,
    ROUND(((monthly_sales - LAG(monthly_sales, 1) OVER (ORDER BY year_num, month_num)) / LAG(monthly_sales, 1) OVER (ORDER BY year_num, month_num)) * 100, 2) AS mom_growth_pct
FROM MonthlyRevenue
ORDER BY year_num, month_num;
GO

-- -------------------------------------------------------------------------------
-- QUERY 10: Inventory Turnover Ratio per Product Category
-- -------------------------------------------------------------------------------
SELECT 
    p.category_name,
    SUM(s.sales_amount) AS category_sales,
    SUM(inv.stock_quantity * p.unit_cost) AS total_inventory_holding_value,
    ROUND(SUM(s.sales_amount) / NULLIF(SUM(inv.stock_quantity * p.unit_cost), 0), 2) AS inventory_turnover_ratio
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
JOIN dbo.FactInventory inv ON p.product_id = inv.product_id
GROUP BY p.category_name
ORDER BY inventory_turnover_ratio DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 11: Slow-Moving Inventory Identification (High Stock, Low Sales Velocity)
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category_name,
    inv.stock_quantity,
    ISNULL(SUM(s.quantity), 0) AS total_units_sold,
    'SLOW MOVING' AS speed_classification
FROM dbo.DimProduct p
JOIN dbo.FactInventory inv ON p.product_id = inv.product_id
LEFT JOIN dbo.FactSales s ON p.product_id = s.product_id
GROUP BY p.product_id, p.product_name, p.category_name, inv.stock_quantity
HAVING inv.stock_quantity > 200 AND ISNULL(SUM(s.quantity), 0) < 50
ORDER BY inv.stock_quantity DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 12: Fast-Moving Product Identification (Rapid Stock Outflow)
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category_name,
    SUM(s.quantity) AS units_sold,
    SUM(s.sales_amount) AS revenue_generated,
    'FAST MOVING' AS speed_classification
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category_name
HAVING SUM(s.quantity) >= 1000
ORDER BY units_sold DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 13: High-Revenue Products with Critically Low Stock Levels
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    SUM(s.sales_amount) AS total_revenue,
    inv.stock_quantity,
    inv.safety_stock,
    'URGENT REORDER NEEDED' AS action_required
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON s.product_id = p.product_id
JOIN dbo.FactInventory inv ON p.product_id = inv.product_id
WHERE inv.stock_quantity <= inv.safety_stock
GROUP BY p.product_id, p.product_name, inv.stock_quantity, inv.safety_stock
ORDER BY total_revenue DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 14: Total Financial Impact of Delayed Supplier Deliveries ($ Revenue Affected)
-- -------------------------------------------------------------------------------
SELECT 
    sup.supplier_name,
    COUNT(sd.delivery_id) AS delayed_orders_count,
    SUM(s.sales_amount) AS revenue_affected_by_delay,
    AVG(sd.delay_days) AS avg_delay_days
FROM dbo.FactSupplierDelivery sd
JOIN dbo.FactSales s ON sd.order_id = s.order_id
JOIN dbo.DimSupplier sup ON sd.supplier_id = sup.supplier_id
WHERE sd.delay_days > 0
GROUP BY sup.supplier_name
ORDER BY revenue_affected_by_delay DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 15: Catalog Stockout Risk Index (% Products Below Reorder Level)
-- -------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_skus,
    SUM(CASE WHEN stockout_risk = 1 THEN 1 ELSE 0 END) AS skus_below_reorder_level,
    ROUND((CAST(SUM(CASE WHEN stockout_risk = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*)) * 100, 2) AS catalog_stockout_risk_pct
FROM dbo.FactInventory;
GO

-- -------------------------------------------------------------------------------
-- QUERY 16: Average Order Value (AOV) and Units Per Order by Market Region
-- -------------------------------------------------------------------------------
SELECT 
    market,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(sales_amount) AS market_revenue,
    ROUND(AVG(sales_amount), 2) AS avg_order_value,
    ROUND(AVG(CAST(quantity AS FLOAT)), 2) AS avg_units_per_order
FROM dbo.FactSales
GROUP BY market
ORDER BY market_revenue DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 17: Warehouse Profitability & Profit Margin Contribution
-- -------------------------------------------------------------------------------
SELECT 
    w.warehouse_name,
    SUM(s.sales_amount) AS total_sales,
    SUM(s.order_profit) AS total_profit,
    ROUND((SUM(s.order_profit) / SUM(s.sales_amount)) * 100, 2) AS profit_margin_pct
FROM dbo.FactSales s
JOIN dbo.DimWarehouse w ON s.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name
ORDER BY total_profit DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 18: Overstocked Product Categories with Low Inventory Velocity
-- -------------------------------------------------------------------------------
SELECT 
    p.category_name,
    SUM(inv.stock_quantity) AS total_category_stock,
    SUM(s.quantity) AS units_sold,
    ROUND(CAST(SUM(inv.stock_quantity) AS FLOAT) / NULLIF(SUM(s.quantity), 0), 2) AS stock_to_sales_ratio
FROM dbo.DimProduct p
JOIN dbo.FactInventory inv ON p.product_id = inv.product_id
JOIN dbo.FactSales s ON p.product_id = s.product_id
GROUP BY p.category_name
HAVING SUM(inv.stock_quantity) > SUM(s.quantity) * 2
ORDER BY stock_to_sales_ratio DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 19: Priority Reorder Index (Deficit * Sales Velocity)
-- -------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category_name,
    inv.stock_quantity,
    inv.reorder_level,
    (inv.reorder_level - inv.stock_quantity) AS deficit,
    SUM(s.quantity) AS sales_velocity,
    ((inv.reorder_level - inv.stock_quantity) * SUM(s.quantity)) AS priority_reorder_score
FROM dbo.FactInventory inv
JOIN dbo.DimProduct p ON inv.product_id = p.product_id
JOIN dbo.FactSales s ON p.product_id = s.product_id
WHERE inv.stock_quantity < inv.reorder_level
GROUP BY p.product_id, p.product_name, p.category_name, inv.stock_quantity, inv.reorder_level
ORDER BY priority_reorder_score DESC;
GO

-- -------------------------------------------------------------------------------
-- QUERY 20: Overall Supply Chain Health KPI Scorecard
-- -------------------------------------------------------------------------------
SELECT 
    (SELECT COUNT(DISTINCT order_id) FROM dbo.FactSales) AS total_orders,
    (SELECT SUM(sales_amount) FROM dbo.FactSales) AS total_revenue,
    (SELECT SUM(order_profit) FROM dbo.FactSales) AS total_profit,
    (SELECT COUNT(*) FROM dbo.FactInventory WHERE stockout_risk = 1) AS stockout_risk_skus,
    (SELECT ROUND(AVG(CAST(delay_days AS FLOAT)), 2) FROM dbo.FactSupplierDelivery) AS avg_supplier_delay_days,
    (SELECT ROUND((1 - (CAST(SUM(CASE WHEN late_delivery_risk = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*))) * 100, 2) FROM dbo.FactSupplierDelivery) AS overall_ontime_delivery_pct;
GO
