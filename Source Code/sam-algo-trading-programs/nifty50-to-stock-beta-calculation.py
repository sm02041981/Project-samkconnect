# -*- coding: utf-8 -*-
"""
Calculate Beta of Nifty200 stocks relative to Nifty50 index,
save results into Postgres (Nifty200_Beta table),
and plot histogram of betas.
"""

import pandas as pd
import numpy as np
import logging
import matplotlib.pyplot as plt
from sqlalchemy import create_engine, text, MetaData, Table
from sqlalchemy.dialects.postgresql import insert

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty_Analysis"
BETA_TABLE = "Nifty200_Beta"
engine = create_engine(DB_URL)

# --- Ensure Beta Table Exists ---
with engine.begin() as conn:
    conn.execute(text(f'''
        CREATE TABLE IF NOT EXISTS "{SCHEMA_NAME}"."{BETA_TABLE}" (
            "Symbol" TEXT PRIMARY KEY,
            "Beta" FLOAT,
            "Updated_At" TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    '''))

# --- Fetch Nifty50 Data ---
with engine.connect() as conn:
    nifty50_df = pd.read_sql(text('SELECT date, close FROM "Nifty_Indices"."Nifty_Indices_Daily" WHERE "Symbol" = \'NIFTY 50\' ORDER BY date'), conn)

nifty50_df['date'] = pd.to_datetime(nifty50_df['date'])
nifty50_df.set_index('date', inplace=True)
nifty50_df['returns'] = nifty50_df['close'].pct_change()

# --- Fetch Nifty200 Symbols ---
with engine.connect() as conn:
    symbols = pd.read_sql(text(f'SELECT DISTINCT "Symbol" FROM "Nifty200_Data"."Nifty200_Daily"'), conn)['Symbol'].tolist()

betas = {}

for symbol in symbols:
    try:
        with engine.connect() as conn:
            query = text(f'''
                SELECT date, close FROM "Nifty200_Data"."Nifty200_Daily"
                WHERE "Symbol" = :symbol ORDER BY date
            ''')
            df = pd.read_sql(query, conn, params={"symbol": symbol})

        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        df['returns'] = df['close'].pct_change()

        # Align with Nifty50 returns
        merged = pd.merge(df[['returns']], nifty50_df[['returns']], 
                          left_index=True, right_index=True, suffixes=('_stock', '_nifty'))
        merged.dropna(inplace=True)

        if not merged.empty:
            cov = np.cov(merged['returns_stock'], merged['returns_nifty'])[0][1]
            var = np.var(merged['returns_nifty'])
            if var != 0:
                beta = cov / var
            else:
                beta = np.nan
                print(f"Calculated Variance is 0 for {symbol}: {beta}")
            betas[symbol] = beta
        else:
            betas[symbol] = np.nan

    except Exception as e:
        logging.error(f"Error calculating beta for {symbol}: {e}")
        betas[symbol] = np.nan

# --- Save Betas into Postgres ---
beta_df = pd.DataFrame(list(betas.items()), columns=['Symbol', 'Beta']).dropna()

metadata = MetaData()
beta_table = Table(BETA_TABLE, metadata, schema=SCHEMA_NAME, autoload_with=engine)

with engine.begin() as conn:
    for row in beta_df.to_dict(orient='records'):
        stmt = insert(beta_table).values(row)
        # If symbol already exists, update Beta and timestamp
        stmt = stmt.on_conflict_do_update(
            index_elements=['Symbol'],
            set_={'Beta': stmt.excluded.Beta, 'Updated_At': text('CURRENT_TIMESTAMP')}
        )
        conn.execute(stmt)

logging.info(f"Inserted/Updated {len(beta_df)} beta records into {SCHEMA_NAME}.{BETA_TABLE}")

# --- Plot Histogram ---
plt.figure(figsize=(10,6))
plt.hist(beta_df['Beta'], bins=30, color='skyblue', edgecolor='black')
plt.title("Histogram of Betas (Stocks in Nifty200 vs Nifty50)")
plt.xlabel("Beta")
plt.ylabel("Frequency")
plt.grid(True)
plt.show()