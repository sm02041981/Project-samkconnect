

"""_summary_
    This program is to import Nifty_Instrument data from csv to postgre sql database
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from psycopg2.extras import execute_values

# Database details
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty_Instrument"
TABLE_NAME = "Nifty_200_List"
CSV_FOLDER = r"D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\NSE_Instruments\\Nifty_200_List"

# Create engine
engine = create_engine(DB_URL)

# ✅ Ensure schema exists
with engine.begin() as conn:
    conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}";'))

#Company Name	Industry	Symbol	ISIN Code	Series

# ✅ Ensure table has unique constraint
with engine.begin() as conn:
    conn.execute(text(f'''
        CREATE TABLE IF NOT EXISTS "{SCHEMA_NAME}"."{TABLE_NAME}" (
            "Company Name" TEXT,
            "Industry" TEXT,
            "Symbol" TEXT NOT NULL,
            "ISIN Code" TEXT NOT NULL,
            "Series" TEXT,
            PRIMARY KEY ("Symbol", "ISIN Code")  -- uniqueness enforced
        );
    '''))

# ✅ Process CSV files in chunks
chunksize = 100000
for file_name in os.listdir(CSV_FOLDER):
    if file_name.endswith(".csv"):
        file_path = os.path.join(CSV_FOLDER, file_name)
        print(f"Importing {file_path}...")

        for chunk in pd.read_csv(file_path, chunksize=chunksize, low_memory=False):
            # If a 'date' column exists, try to parse it (harmless if absent)
            if 'date' in chunk.columns:
                try:
                    chunk['date'] = pd.to_datetime(chunk['date'])
                except Exception:
                    pass

            # Ensure columns are in the expected order. If some columns are missing,
            # reindex will create them with NaN which will be inserted as NULL into DB.
            expected_cols = ["Company Name", "Industry", "Symbol", "ISIN Code", "Series"]
            df = chunk.reindex(columns=expected_cols)

            # Convert dataframe rows to a list of tuples for execute_values
            rows = list(df.itertuples(index=False, name=None))
            if not rows:
                # nothing to insert for this chunk
                continue

            insert_sql = f'''
                INSERT INTO "{SCHEMA_NAME}"."{TABLE_NAME}"
                ("Company Name", "Industry", "Symbol", "ISIN Code", "Series")
                VALUES %s
                ON CONFLICT ("Symbol", "ISIN Code") DO NOTHING;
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