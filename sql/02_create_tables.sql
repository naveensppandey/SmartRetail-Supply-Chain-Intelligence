-- ===============================================================================
-- SmartRetail Supply Chain Analytics & Inventory Intelligence Platform
-- SQL Script 02: Relational Star Schema DDL (Primary & Foreign Keys)
-- Target Engine: Microsoft SQL Server (T-SQL)
-- ===============================================================================

USE RetailSupplyChainDB;
GO

-- Drop tables in reverse dependency order if re-running
IF OBJECT_ID('dbo.FactSupplierDelivery', 'U') IS NOT NULL DROP TABLE dbo.FactSupplierDelivery;
IF OBJECT_ID('dbo.FactInventory', 'U') IS NOT NULL DROP TABLE dbo.FactInventory;
IF OBJECT_ID('dbo.FactSales', 'U') IS NOT NULL DROP TABLE dbo.FactSales;
IF OBJECT_ID('dbo.DimDate', 'U') IS NOT NULL DROP TABLE dbo.DimDate;
IF OBJECT_ID('dbo.DimWarehouse', 'U') IS NOT NULL DROP TABLE dbo.DimWarehouse;
IF OBJECT_ID('dbo.DimSupplier', 'U') IS NOT NULL DROP TABLE dbo.DimSupplier;
IF OBJECT_ID('dbo.DimProduct', 'U') IS NOT NULL DROP TABLE dbo.DimProduct;
IF OBJECT_ID('dbo.DimCategory', 'U') IS NOT NULL DROP TABLE dbo.DimCategory;
GO

-- 1. DimCategory
CREATE TABLE dbo.DimCategory (
    category_id INT IDENTITY(1,1) PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    department_name VARCHAR(100) NOT NULL
);

-- 2. DimProduct
CREATE TABLE dbo.DimProduct (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category_name VARCHAR(100) NOT NULL,
    department_name VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    reorder_level INT NOT NULL,
    safety_stock INT NOT NULL
);

-- 3. DimSupplier
CREATE TABLE dbo.DimSupplier (
    supplier_id INT PRIMARY KEY,
    supplier_name VARCHAR(150) NOT NULL,
    country VARCHAR(100) NOT NULL,
    lead_time_days INT NOT NULL,
    supplier_rating DECIMAL(3,2) NULL
);

-- 4. DimWarehouse
CREATE TABLE dbo.DimWarehouse (
    warehouse_id INT PRIMARY KEY,
    warehouse_name VARCHAR(150) NOT NULL,
    location VARCHAR(150) NOT NULL,
    capacity INT NOT NULL
);

-- 5. DimDate
CREATE TABLE dbo.DimDate (
    date_key INT PRIMARY KEY, -- YYYYMMDD
    full_date DATE NOT NULL UNIQUE,
    year_num INT NOT NULL,
    quarter_num INT NOT NULL,
    month_num INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    week_num INT NOT NULL,
    day_of_week_num INT NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    is_weekend BIT NOT NULL
);

-- 6. FactSales
CREATE TABLE dbo.FactSales (
    sales_id INT IDENTITY(1,1) PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    order_date DATE NOT NULL,
    date_key INT NOT NULL FOREIGN KEY REFERENCES dbo.DimDate(date_key),
    customer_id VARCHAR(50) NOT NULL,
    market VARCHAR(50) NOT NULL,
    order_city VARCHAR(100) NOT NULL,
    order_country VARCHAR(100) NOT NULL,
    product_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimProduct(product_id),
    warehouse_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimWarehouse(warehouse_id),
    supplier_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimSupplier(supplier_id),
    quantity INT NOT NULL,
    sales_amount DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(10,2) NOT NULL,
    order_profit DECIMAL(12,2) NOT NULL
);

-- 7. FactInventory
CREATE TABLE dbo.FactInventory (
    inventory_id INT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimProduct(product_id),
    warehouse_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimWarehouse(warehouse_id),
    stock_quantity INT NOT NULL,
    reorder_level INT NOT NULL,
    safety_stock INT NOT NULL,
    stockout_risk BIT NOT NULL,
    reorder_recommendation VARCHAR(50) NOT NULL,
    snapshot_date DATE NOT NULL
);

-- 8. FactSupplierDelivery
CREATE TABLE dbo.FactSupplierDelivery (
    delivery_id INT IDENTITY(1,1) PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    supplier_id INT NOT NULL FOREIGN KEY REFERENCES dbo.DimSupplier(supplier_id),
    order_date DATE NOT NULL,
    expected_delivery_date DATE NOT NULL,
    actual_delivery_date DATE NOT NULL,
    days_scheduled INT NOT NULL,
    days_real INT NOT NULL,
    delay_days INT NOT NULL,
    late_delivery_risk BIT NOT NULL
);
GO

PRINT 'Star Schema Tables Created Successfully.';
GO
