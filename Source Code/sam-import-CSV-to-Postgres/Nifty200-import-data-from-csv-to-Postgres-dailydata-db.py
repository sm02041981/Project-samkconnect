"""This is program is to import all CSV files Daily data and insert that to postgresql database
"""
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

# Database details
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty200_Data"
TABLE_NAME = "Nifty200_Daily"
CSV_FOLDER = r"D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\Nifty-200-Daily"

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
"""


import os
import pandas as pd
from sqlalchemy import create_engine, text
from psycopg2.extras import execute_values

# Database details
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty200_Data"
TABLE_NAME = "Nifty200_Daily"
CSV_FOLDER = r"D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\Nifty-200-Daily"

# Create engine
engine = create_engine(DB_URL)

# ✅ Ensure schema exists
with engine.begin() as conn:
    conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}";'))

# ✅ Ensure table has unique constraint
with engine.begin() as conn:
    conn.execute(text(f'''
        CREATE TABLE IF NOT EXISTS "{SCHEMA_NAME}"."{TABLE_NAME}" (
            date TIMESTAMP NOT NULL,
            "Symbol" TEXT NOT NULL,
            "ISIN Code" TEXT,
            open FLOAT,
            high FLOAT,
            low FLOAT,
            close FLOAT,
            volume BIGINT,
            PRIMARY KEY (date, "Symbol")  -- uniqueness enforced
        );
    '''))

# ✅ Process CSV files in chunks
chunksize = 100000
for file_name in os.listdir(CSV_FOLDER):
    if file_name.endswith(".csv"):
        file_path = os.path.join(CSV_FOLDER, file_name)
        print(f"Importing {file_path}...")

        for chunk in pd.read_csv(file_path, chunksize=chunksize, low_memory=False):
            if 'date' in chunk.columns:
                chunk['date'] = pd.to_datetime(chunk['date'])
                expected_cols = ["date", "Symbol", "ISIN Code", "open", "high", "low", "close", "volume"]
                chunk = chunk[expected_cols]  # enforce correct order
                rows = list(chunk.itertuples(index=False, name=None))

            insert_sql = f'''
                INSERT INTO "{SCHEMA_NAME}"."{TABLE_NAME}"
                (date, "Symbol", "ISIN Code", open, high, low, close, volume)
                VALUES %s
                ON CONFLICT (date, "Symbol") DO NOTHING;
            '''

            conn = engine.raw_connection()
            try:
                cur = conn.cursor()
                execute_values(cur, insert_sql, rows)
                conn.commit()
                cur.close()
            finally:
                conn.close()

print("✅ All CSV files imported successfully, duplicates ignored!")