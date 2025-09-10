import pandas as pd
import os
from sqlalchemy import create_engine 
import logging
import time

# Set up logging
if not os.path.exists('logs'):
    os.makedirs('logs')

    logging.basicConfig(
    filename="logs/ingestion_db.log",
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
    filemode="a"
)

# Create SQLite database
engine = create_engine('sqlite:///inventory.db') 
# # Function to insert data into DB 
def ingest_db(df, table_name, engine):
     df.to_sql(table_name, con=engine, if_exists='replace', index=False) 
     # Loop through files in DATA folder
     
     # Function to load CSV files and ingest into database
def load_raw_data():
    """This function will load CSVs from 'data' folder and ingest into DB"""
    start = time.time()
    
    data_folder = 'data'
    if not os.path.exists(data_folder):
        os.makedirs(data_folder)
        logging.warning(f"Folder '{data_folder}' does not exist. Please add CSVs there.")
        return
    
    for file in os.listdir(data_folder):
        if file.endswith('.csv'):
            df = pd.read_csv(os.path.join(data_folder, file))
            table_name = file[:-4]  # Remove '.csv' from filename
            logging.info(f'Ingesting {file} into table {table_name}')
            ingest_db(df, table_name, engine)
    
    end = time.time()
    total_time = (end - start) / 60
    logging.info('Ingestion Complete')
    logging.info(f'Total Time Taken: {total_time:.2f} minutes')

# Run the ingestion
if __name__ == "__main__":
    load_raw_data()

print("hi")

import pandas as pd
import sqlite3

# Connect to database
conn = sqlite3.connect('inventory.db')

# Read the missing CSV
df_vendor = pd.read_csv('vendor_invoice.csv')  # check exact filename
print("Columns in vendor_invoice:", df_vendor.columns.tolist())

# Insert into SQLite (replace table if exists)
df_vendor.to_sql('vendor_invoice', conn, if_exists='replace', index=False)

# Check tables again
tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)
print("Tables in DB:", tables['name'].tolist())

print("vendor_invoice table created successfully.")
