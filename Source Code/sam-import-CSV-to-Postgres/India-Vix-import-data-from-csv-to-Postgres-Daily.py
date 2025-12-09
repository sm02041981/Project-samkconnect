import os
import pandas as pd
from sqlalchemy import create_engine, text
from psycopg2.extras import execute_values

# Database details
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "VIX_Indices"
TABLE_NAME = "India_Vix"
CSV_FOLDER = r"D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\Historical-India-VIX"

# Create engine
engine = create_engine(DB_URL)

# ✅ Ensure schema exists
with engine.begin() as conn:
    conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}";'))

# ✅ Ensure table has unique constraint
with engine.begin() as conn:
    conn.execute(text(f'''
        CREATE TABLE IF NOT EXISTS "{SCHEMA_NAME}"."{TABLE_NAME}" (
            date DATE NOT NULL,
            "Symbol" TEXT NOT NULL,
            open FLOAT,
            high FLOAT,
            low FLOAT,
            close FLOAT,
            prev_close FLOAT,
            change FLOAT,
            change_percentage FLOAT,
            PRIMARY KEY (date, "Symbol")  -- uniqueness enforced
        );
    '''))

# CSV file format : columns Symbol, date, open, high, low, close, prev_close, change, change_percentage
# ✅ Process CSV files in chunks
chunksize = 100000
for file_name in os.listdir(CSV_FOLDER):
    if file_name.endswith(".csv"):
        file_path = os.path.join(CSV_FOLDER, file_name)
        print(f"Importing {file_path}...")

        for chunk in pd.read_csv(file_path, chunksize=chunksize, low_memory=False):
            if 'date' in chunk.columns:
                chunk['date'] = pd.to_datetime(chunk['date'],  errors='coerce').dt.date
                expected_cols = ["date", "Symbol", "open", "high", "low", "close", "prev_close", "change", "change_percentage"]
                chunk = chunk[expected_cols]  # enforce correct order
                rows = list(chunk.itertuples(index=False, name=None))

            insert_sql = f'''
                INSERT INTO "{SCHEMA_NAME}"."{TABLE_NAME}"
                ("date", "Symbol", "open", "high", "low", "close", "prev_close", "change", "change_percentage")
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