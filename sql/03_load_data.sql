-- ===============================================================================
-- SmartRetail Supply Chain Analytics & Inventory Intelligence Platform
-- SQL Script 03: Data Load & Population Script
-- Target Engine: Microsoft SQL Server (T-SQL)
-- ===============================================================================

USE RetailSupplyChainDB;
GO

PRINT 'Populating DimCategory...';
INSERT INTO dbo.DimCategory (category_name, department_name)
VALUES 
('Fitness Equipment', 'Sports & Outdoors'),
('Consumer Electronics', 'Electronics'),
('Men''s Apparel', 'Apparel & Fashion'),
('Women''s Apparel', 'Apparel & Fashion'),
('Home Appliances', 'Home & Kitchen'),
('Footwear', 'Apparel & Fashion'),
('Toys & Games', 'Kids & Toys'),
('Office Supplies', 'Office & Business'),
('Smartphones & Accessories', 'Electronics'),
('Outdoor Gear', 'Sports & Outdoors');
GO

PRINT 'Populating DimSupplier...';
INSERT INTO dbo.DimSupplier (supplier_id, supplier_name, country, lead_time_days, supplier_rating)
VALUES 
(101, 'Apex Logistics & Supply', 'USA', 5, 4.8),
(102, 'Global Tech Sourcing', 'China', 12, 4.2),
(103, 'EuroTrans Logistics', 'Germany', 8, 4.6),
(104, 'Pacific Freight Solutions', 'Vietnam', 14, 3.7),
(105, 'AmeriCraft Manufacturing', 'USA', 4, 4.9),
(106, 'SinoExport Group', 'China', 15, 3.5),
(107, 'Nordic Supply Systems', 'Sweden', 7, 4.5),
(108, 'IndoPacific Goods', 'India', 10, 4.1),
(109, 'LatAm Logistics Co', 'Brazil', 9, 3.9),
(110, 'Britannia Trade Distributors', 'UK', 6, 4.7);
GO

PRINT 'Populating DimWarehouse...';
INSERT INTO dbo.DimWarehouse (warehouse_id, warehouse_name, location, capacity)
VALUES 
(201, 'East Coast Logistics Hub', 'New York, USA', 50000),
(202, 'Midwest Distribution Center', 'Chicago, USA', 75000),
(203, 'West Coast Gateway Center', 'Los Angeles, USA', 80000),
(204, 'European Central Depot', 'Frankfurt, Germany', 60000),
(205, 'Asia-Pacific Sorting Hub', 'Singapore', 90000);
GO

PRINT 'Populating DimDate (365 Days of 2025)...';
DECLARE @StartDate DATE = '2025-01-01';
DECLARE @EndDate DATE = '2025-12-31';

WHILE @StartDate <= @EndDate
BEGIN
    INSERT INTO dbo.DimDate (
        date_key, full_date, year_num, quarter_num, month_num, month_name, 
        week_num, day_of_week_num, day_name, is_weekend
    )
    VALUES (
        CAST(CONVERT(VARCHAR(8), @StartDate, 112) AS INT),
        @StartDate,
        YEAR(@StartDate),
        DATEPART(QUARTER, @StartDate),
        MONTH(@StartDate),
        DATENAME(MONTH, @StartDate),
        DATEPART(WEEK, @StartDate),
        DATEPART(WEEKDAY, @StartDate),
        DATENAME(WEEKDAY, @StartDate),
        CASE WHEN DATEPART(WEEKDAY, @StartDate) IN (1, 7) THEN 1 ELSE 0 END
    );
    SET @StartDate = DATEADD(DAY, 1, @StartDate);
END;
GO

PRINT 'Populating Fact Tables from Cleaned Data Staging...';
-- Execute scripts/load_sql_server.py or BULK INSERT dataco_supply_chain_cleaned.csv
GO
