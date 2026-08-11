-- ===============================================================================
-- SmartRetail Supply Chain Analytics & Inventory Intelligence Platform
-- SQL Script 01: Database Creation
-- Target Engine: Microsoft SQL Server (T-SQL)
-- ===============================================================================

IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'RetailSupplyChainDB')
BEGIN
    CREATE DATABASE RetailSupplyChainDB;
    PRINT 'Database RetailSupplyChainDB created successfully.';
END
ELSE
BEGIN
    PRINT 'Database RetailSupplyChainDB already exists.';
END
GO

USE RetailSupplyChainDB;
GO
