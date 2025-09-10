import pandas as pd
import sqlite3

# ------------------------------
# 1. Open database connection
# ------------------------------
conn = sqlite3.connect('inventory.db')  # use the correct database file

purchases = pd.read_sql("SELECT * FROM purchases", conn)
purchase_prices = pd.read_sql("SELECT * FROM purchase_prices", conn)
vendor_invoice = pd.read_sql("SELECT * FROM vendor_invoice", conn)
sales = pd.read_sql("SELECT * FROM sales", conn)
# ------------------------------
# 2. Check existing tables
# ------------------------------
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table';", conn
)
print("Tables before cleanup:\n", tables)

# ------------------------------
# 3. Remove unwanted duplicate tables
# ------------------------------
drop_queries = [
    "DROP TABLE IF EXISTS 'purchases - Copy'",
    "DROP TABLE IF EXISTS 'sales - Copy'",
]

for q in drop_queries:
    conn.execute(q)

conn.commit()  # save changes

# ------------------------------
# 4. Check tables again
# ------------------------------
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table';", conn
)
print("Tables after cleanup:\n", tables)

# ------------------------------
# 5. Example EDA queries
# ------------------------------
# Count rows in 'purchases' table
df = pd.read_sql_query("SELECT COUNT(*) AS purchase_count FROM purchases;", conn)
print(df)

# Preview first 5 rows of 'purchases'
df_preview = pd.read_sql_query("SELECT * FROM purchases", conn)
print(df_preview.head())

# ------------------------------
# 6. Close the connection 
# ------------------------------
#conn.close()


for table in tables['name']:
    print('-'*50, f'{table}', '-'*50)
    print('Count of records:', pd.read_sql(f"select count(*) as count from {table}", conn)['count'].values[0])
    print(pd.read_sql(f"select * from {table} limit 5", conn))

vendor_4466= pd.read_sql("SELECT * FROM purchases where vendornumber=4466", conn)
print(vendor_4466.head())

vendor_4466_purchaseprice= pd.read_sql("SELECT * FROM purchase_prices where vendornumber=4466", conn)
print(vendor_4466_purchaseprice.head())

vendor_4466_sales= pd.read_sql("""SELECT * FROM vendor_invoice where vendornumber=4466""", conn)
print(vendor_4466_sales.head())

vendor_sales= pd.read_sql("""SELECT * FROM sales where vendorNo=4466""", conn)
print(vendor_sales.head())


#pur=purchases.groupby(['Brand', 'purchase_price'])[['Quantity', 'Dollars']].sum()
#print(pur)

#print(purchases.columns)

#pur = purchases.groupby(['Brand', 'PurchasePrice'])[['Quantity', 'Dollars']].sum()
#print(pur)

#print(purchase_prices.head())
#print(vendor_invoice.head())
#print("Unique PO Numbers:", vendor_invoice["PONumber"].nunique())

#print(vendor_invoice.columns)


#print(sales.groupby('Brand')[['SalesDollars', 'SalesPrice', 'SalesQuantity']].sum())

freight_summary= pd.read_sql_query("""select VendorNumber, SUM(Freight) as TotalFreight 
from vendor_invoice
 group by VendorNumber""", conn)

print(freight_summary.head())


query = """
SELECT
    p.VendorNumber,
    p.VendorName,
    p.Brand,
    p.PurchasePrice,
    pp.Volume,
    pp.Price as ActualPrice,
    SUM(p.Quantity) as TotalPurchaseQuantity,
    SUM(p.Dollars) as TotalPurchaseDollars
FROM purchases p
JOIN purchase_prices pp
    ON p.Brand = pp.Brand
WHERE p.PurchasePrice > 0
GROUP BY p.VendorNumber, p.VendorName, p.Brand
ORDER BY TotalPurchaseDollars
"""
df_1 = pd.read_sql_query(query, conn)
print(df_1.head(10))

query_1= """
SELECT
    VendorNo,
    Brand,
    SUM(SalesDollars) as TotalSalesDollars,
    SUM(SalesPrice) as TotalSalesPrice,
    SUM(SalesQuantity) as TotalSalesQuantity,
    SUM(ExciseTax) as TotalExciseTax
FROM sales
GROUP BY VendorNo, Brand
ORDER BY TotalSalesDollars
"""
df_sales_summary = pd.read_sql_query(query_1, conn)
print(df_sales_summary.head(5))


vendor_sales_summary = pd.read_sql_query("""
WITH FreightSummary AS (
    SELECT
        VendorNumber,
        SUM(Freight) AS FreightCost
    FROM vendor_invoice
    GROUP BY VendorNumber
),

PurchaseSummary AS (
    SELECT
        p.VendorNumber,
        p.VendorName,
        p.Brand,
        p.Description,
        p.PurchasePrice,
        pp.Price AS ActualPrice,
        pp.Volume,
        SUM(p.Quantity) AS TotalPurchaseQuantity,
        SUM(p.Dollars) AS TotalPurchaseDollars
    FROM purchases p
    JOIN purchase_prices pp
        ON p.Brand = pp.Brand
    WHERE p.PurchasePrice > 0
    GROUP BY 
        p.VendorNumber, p.VendorName, p.Brand, 
        p.Description, p.PurchasePrice, pp.Price, pp.Volume
),

SalesSummary AS (
    SELECT
        VendorNo,
        Brand,
        SUM(SalesQuantity) AS TotalSalesQuantity,
        SUM(SalesDollars) AS TotalSalesDollars,
        SUM(SalesPrice) AS TotalSalesPrice,
        SUM(ExciseTax) AS TotalExciseTax
    FROM sales
    GROUP BY VendorNo, Brand
)

SELECT
    ps.VendorNumber,
    ps.VendorName,
    ps.Brand,
    ps.Description,
    ps.PurchasePrice,
    ps.ActualPrice,
    ps.Volume,
    ps.TotalPurchaseQuantity,
    ps.TotalPurchaseDollars,
    ss.TotalSalesQuantity,
    ss.TotalSalesDollars,
    ss.TotalSalesPrice,
    ss.TotalExciseTax,
    fs.FreightCost
FROM PurchaseSummary ps
LEFT JOIN SalesSummary ss
    ON ps.VendorNumber = ss.VendorNo
   AND ps.Brand = ss.Brand
LEFT JOIN FreightSummary fs
    ON ps.VendorNumber = fs.VendorNumber
ORDER BY ps.TotalPurchaseDollars DESC
""", conn)


vendor_sales_summary = pd.read_sql_query("""
WITH FreightSummary AS (
    SELECT
        VendorNumber,
        SUM(Freight) AS FreightCost
    FROM vendor_invoice
    GROUP BY VendorNumber
),

PurchaseSummary AS (
    SELECT
        p.VendorNumber,
        p.VendorName,
        p.Brand,
        p.Description,
        p.PurchasePrice,
        pp.Price AS ActualPrice,
        pp.Volume,
        SUM(p.Quantity) AS TotalPurchaseQuantity,
        SUM(p.Dollars) AS TotalPurchaseDollars
    FROM purchases p
    JOIN purchase_prices pp
        ON p.Brand = pp.Brand
    WHERE p.PurchasePrice > 0
    GROUP BY 
        p.VendorNumber, p.VendorName, p.Brand, 
        p.Description, p.PurchasePrice, pp.Price, pp.Volume
),

SalesSummary AS (
    SELECT
        VendorNo,
        Brand,
        SUM(SalesQuantity) AS TotalSalesQuantity,
        SUM(SalesDollars) AS TotalSalesDollars,
        SUM(SalesPrice) AS TotalSalesPrice,
        SUM(ExciseTax) AS TotalExciseTax
    FROM sales
    GROUP BY VendorNo, Brand
)

SELECT
    ps.VendorNumber,
    ps.VendorName,
    ps.Brand,
    ps.Description,
    ps.PurchasePrice,
    ps.ActualPrice,
    ps.Volume,
    ps.TotalPurchaseQuantity,
    ps.TotalPurchaseDollars,
    ss.TotalSalesQuantity,
    ss.TotalSalesDollars,
    ss.TotalSalesPrice,
    ss.TotalExciseTax,
    fs.FreightCost
FROM PurchaseSummary ps
LEFT JOIN SalesSummary ss
    ON ps.VendorNumber = ss.VendorNo
   AND ps.Brand = ss.Brand
LEFT JOIN FreightSummary fs
    ON ps.VendorNumber = fs.VendorNumber
ORDER BY ps.TotalPurchaseDollars DESC
""", conn)
print(vendor_sales_summary.head(5))

print("🔹 Data Types of Each Column:\n", vendor_sales_summary.dtypes, "\n")

print("🔹 Missing Values Count (per column):\n", vendor_sales_summary.isnull().sum(), "\n")

print("🔹 Unique Vendor Names:\n", vendor_sales_summary['VendorName'].unique(), "\n")


# Convert 'Volume' to float
vendor_sales_summary['Volume'] = vendor_sales_summary['Volume'].astype(float)

# Clean 'VendorName' by removing extra spaces
vendor_sales_summary['VendorName'] = vendor_sales_summary['VendorName'].str.strip()

# Fill missing values with 0
vendor_sales_summary.fillna(0, inplace=True)

# Calculate new columns
vendor_sales_summary['GrossProfit'] = vendor_sales_summary['TotalSalesDollars'] - vendor_sales_summary['TotalPurchaseDollars']
vendor_sales_summary['ProfitMargin'] = (vendor_sales_summary['GrossProfit'] / vendor_sales_summary['TotalSalesDollars']) * 100
vendor_sales_summary['StockTurnover'] = vendor_sales_summary['TotalSalesQuantity'] / vendor_sales_summary['TotalPurchaseQuantity']
vendor_sales_summary['SalestoPurchaseRatio'] = vendor_sales_summary['TotalSalesDollars'] / vendor_sales_summary['TotalPurchaseDollars']

# Save the calculated DataFrame to the SQLite table
vendor_sales_summary.to_sql('vendor_sales_summary', conn, if_exists='replace', index=False)



# Display new columns and data types
print("✅ New calculated columns added: GrossProfit, ProfitMargin, StockTurnover, SalestoPurchaseRatio\n")
print(vendor_sales_summary[['GrossProfit', 'ProfitMargin', 'StockTurnover', 'SalestoPurchaseRatio']].head())

cursor =conn.cursor()

# Create table query as a string
table_query = """
CREATE TABLE IF NOT EXISTS vendor_sales_summary (
    VendorNumber INT,
    VendorName VARCHAR(100),
    Brand INT,
    Description VARCHAR(100),
    PurchasePrice DECIMAL(10,2),
    ActualPrice DECIMAL(10,2),
    Volume DECIMAL(10,2),
    TotalPurchaseQuantity INT,
    TotalPurchaseDollars DECIMAL(15,2),
    TotalSalesQuantity INT,
    TotalSalesDollars DECIMAL(15,2),
    TotalSalesPrice DECIMAL(15,2),
    TotalExciseTax DECIMAL(15,2),
    FreightCost DECIMAL(15,2),
    GrossProfit DECIMAL(15,2),
    ProfitMargin DECIMAL(10,2),
    StockTurnover DECIMAL(10,2),
    SalesToPurchaseRatio DECIMAL(10,2),
    PRIMARY KEY (VendorNumber, Brand)
);
"""

# Execute table creation
cursor.execute(table_query)
conn.commit()

# Read table into pandas DataFrame
vendor_sales_summary = pd.read_sql_query("SELECT * FROM vendor_sales_summary", conn)

# Print the DataFrame
print(vendor_sales_summary.head())




vendor_sales_summary.to_sql('vendor_sales_summary', conn, if_exists='replace', index=False)

rows_written = vendor_sales_summary.to_sql('vendor_sales_summary', conn, if_exists='replace', index=False)
print(f"✅ {rows_written} rows written to the database.")
# Save the DataFrame to the SQLite table