"""This is program is to import all CSV files 15mins data and insert that to postgresql database
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

# Database details
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty200_Data"
TABLE_NAME = "Nifty200_15minutes"
CSV_FOLDER = r"D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\Nifty-200-15minutes"

# Create engine
engine = create_engine(DB_URL)

# ✅ Ensure schema exists
with engine.begin() as conn:
    conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}";'))

# ✅ Process CSV files in chunks
chunksize = 100000  # Adjust based on memory
for file_name in os.listdir(CSV_FOLDER):
    if file_name.endswith(".csv"):
        file_path = os.path.join(CSV_FOLDER, file_name)
        print(f"Importing {file_path}...")
        
        for chunk in pd.read_csv(file_path, chunksize=chunksize, low_memory=False):
            if 'date' in chunk.columns:
                chunk['date'] = pd.to_datetime(chunk['date'])
                chunk.set_index('date', inplace=True)
            chunk.to_sql(TABLE_NAME, engine, schema=SCHEMA_NAME, if_exists='append', index=True)

print("✅ All CSV files imported successfully with chunked processing!")