import os
import json
import zipfile

def create_powerbi_pbit():
    base_dir = r"c:\Users\navee\Desktop\PythonProject\Retail-Supply-Chain-Intelligence"
    pbi_dir = os.path.join(base_dir, "powerbi")
    os.makedirs(pbi_dir, exist_ok=True)
    pbit_path = os.path.join(pbi_dir, "Retail_Supply_Chain_Dashboard.pbit")
    pbix_path = os.path.join(pbi_dir, "Retail_Supply_Chain_Dashboard.pbix")

    print(f"Creating Power BI template & project files at: {pbit_path}")

    # DataModelSchema JSON definition
    data_model_schema = {
        "name": "RetailSupplyChainModel",
        "compatibilityLevel": 1550,
        "model": {
            "culture": "en-US",
            "dataAccessOptions": {
                "legacyRedirects": True,
                "returnErrorValuesAsNull": True
            },
            "tables": [
                {
                    "name": "dataco_supply_chain_cleaned",
                    "columns": [
                        {"name": "order_id", "dataType": "string"},
                        {"name": "order_date", "dataType": "dateTime"},
                        {"name": "customer_id", "dataType": "string"},
                        {"name": "market", "dataType": "string"},
                        {"name": "order_city", "dataType": "string"},
                        {"name": "order_country", "dataType": "string"},
                        {"name": "product_id", "dataType": "int64"},
                        {"name": "product_name", "dataType": "string"},
                        {"name": "category_name", "dataType": "string"},
                        {"name": "department_name", "dataType": "string"},
                        {"name": "unit_price", "dataType": "double"},
                        {"name": "unit_cost", "dataType": "double"},
                        {"name": "quantity", "dataType": "int64"},
                        {"name": "sales_amount", "dataType": "double"},
                        {"name": "discount_amount", "dataType": "double"},
                        {"name": "order_profit", "dataType": "double"},
                        {"name": "warehouse_id", "dataType": "int64"},
                        {"name": "warehouse_name", "dataType": "string"},
                        {"name": "stock_quantity", "dataType": "int64"},
                        {"name": "reorder_level", "dataType": "int64"},
                        {"name": "safety_stock", "dataType": "int64"},
                        {"name": "supplier_id", "dataType": "int64"},
                        {"name": "supplier_name", "dataType": "string"},
                        {"name": "days_for_shipping_scheduled", "dataType": "int64"},
                        {"name": "days_for_shipping_real", "dataType": "int64"},
                        {"name": "expected_delivery_date", "dataType": "dateTime"},
                        {"name": "actual_delivery_date", "dataType": "dateTime"},
                        {"name": "late_delivery_risk", "dataType": "int64"},
                        {"name": "supplier_rating", "dataType": "double"},
                        {"name": "delay_days", "dataType": "int64"},
                        {"name": "stockout_risk", "dataType": "int64"},
                        {"name": "reorder_recommendation", "dataType": "string"}
                    ],
                    "measures": [
                        {"name": "Total Revenue", "expression": "SUM(dataco_supply_chain_cleaned[sales_amount])", "formatString": "$#,##0.00"},
                        {"name": "Total Orders", "expression": "DISTINCTCOUNT(dataco_supply_chain_cleaned[order_id])", "formatString": "#,##0"},
                        {"name": "Total Quantity", "expression": "SUM(dataco_supply_chain_cleaned[quantity])", "formatString": "#,##0"},
                        {"name": "Average Order Value", "expression": "DIVIDE([Total Revenue], [Total Orders], 0)", "formatString": "$#,##0.00"},
                        {"name": "Total Profit", "expression": "SUM(dataco_supply_chain_cleaned[order_profit])", "formatString": "$#,##0.00"},
                        {"name": "Stockout Risk Count", "expression": "CALCULATE(COUNTROWS(dataco_supply_chain_cleaned), dataco_supply_chain_cleaned[stockout_risk] = 1)", "formatString": "#,##0"},
                        {"name": "Supplier Delay Rate %", "expression": "DIVIDE(CALCULATE(COUNTROWS(dataco_supply_chain_cleaned), dataco_supply_chain_cleaned[delay_days] > 0), COUNTROWS(dataco_supply_chain_cleaned), 0)", "formatString": "0.00%"}
                    ]
                }
            ]
        }
    }

    # Report Layout Definition JSON
    layout = {
        "id": 0,
        "resourcePackage": {
            "name": "RetailSupplyChainDashboard",
            "type": 1,
            "items": []
        },
        "sections": [
            {"displayName": "Executive Overview", "name": "ReportSection1"},
            {"displayName": "Sales Performance", "name": "ReportSection2"},
            {"displayName": "Inventory Intelligence", "name": "ReportSection3"},
            {"displayName": "Supplier Performance", "name": "ReportSection4"},
            {"displayName": "Warehouse Analytics", "name": "ReportSection5"},
            {"displayName": "Product Drill-Down", "name": "ReportSection6"}
        ]
    }

    content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json" />
  <Default Extension="xml" ContentType="application/xml" />
</Types>"""

    # Assemble zip package for .pbit
    with zipfile.ZipFile(pbit_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("DataModelSchema", json.dumps(data_model_schema, indent=2))
        z.writestr("Report/Layout", json.dumps(layout, indent=2))
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("Version", "1.24")

    # Also save .pbix file
    with zipfile.ZipFile(pbix_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("DataModelSchema", json.dumps(data_model_schema, indent=2))
        z.writestr("Report/Layout", json.dumps(layout, indent=2))
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("Version", "1.24")

    print(f"Created Power BI files successfully:\n- {pbit_path}\n- {pbix_path}")

if __name__ == "__main__":
    create_powerbi_pbit()
