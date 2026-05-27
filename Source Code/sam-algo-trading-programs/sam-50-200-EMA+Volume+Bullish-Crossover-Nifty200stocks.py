# -*- coding: utf-8 -*-
"""
Detect dates when Nifty200 stocks cross above
both 50-day and 200-day EMA with volume confirmation
(latest volume > 20-day SMA of volume),
and save signals into Postgres (Nifty200_Daily_EMA_VolumeCross table).
"""

import pandas as pd
import logging
from sqlalchemy import create_engine, text, MetaData, Table
from sqlalchemy.dialects.postgresql import insert

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SOURCE_SCHEMA_NAME = "Nifty200_Data"
SOURCE_TABLE = "Nifty200_Daily"
ANALYSIS_SCHEMA_NAME = "Nifty_Analysis"
CROSS_TABLE = "Nifty200_Daily_EMA_VolumeCross"
engine = create_engine(DB_URL)

# --- Ensure EMA + Volume Cross Table Exists ---
with engine.begin() as conn:
    conn.execute(text(f'''
        CREATE TABLE IF NOT EXISTS "{ANALYSIS_SCHEMA_NAME}"."{CROSS_TABLE}" (
            "Symbol" TEXT NOT NULL,
            "Cross_Date" DATE NOT NULL,
            "Close" FLOAT,
            "EMA50" FLOAT,
            "EMA200" FLOAT,
            "Volume" BIGINT,
            "VolSMA20" FLOAT,

            PRIMARY KEY ("Symbol", "Cross_Date")
        );
    '''))

# --- Fetch distinct symbols ---
with engine.connect() as conn:
    symbols = pd.read_sql(text(f'SELECT DISTINCT "Symbol" FROM "{SOURCE_SCHEMA_NAME}"."{SOURCE_TABLE}"'), conn)['Symbol'].tolist()

cross_records = []

for symbol in symbols:
    try:
        # Fetch historical close prices + volume for the symbol
        with engine.connect() as conn:
            query = text(f'''
                SELECT date, close, volume FROM "{SOURCE_SCHEMA_NAME}"."{SOURCE_TABLE}"
                WHERE "Symbol" = :symbol ORDER BY date
            ''')
            df = pd.read_sql(query, conn, params={"symbol": symbol})

        if df.empty:
            continue

        # Ensure datetime index
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)

        # Calculate SMAs
        #df['SMA50'] = df['close'].rolling(window=50).mean()
        #df['SMA200'] = df['close'].rolling(window=200).mean()
        
        # Calculate EMAs
        df['EMA50'] = df['close'].ewm(span=50, adjust=False).mean()
        df['EMA200'] = df['close'].ewm(span=200, adjust=False).mean()

        # Calculate 20-day SMA of volume
        df['VolSMA20'] = df['volume'].rolling(window=20).mean()


        # Detect cross events: close > EMA50 & close > EMA200
        df['CrossAbove'] = (df['close'] > df['EMA50']) & (df['close'] > df['EMA200'])

        # Find exact dates when cross happened (transition from False → True)
        df['PrevCross'] = df['CrossAbove'].shift(1)
        cross_dates = df[(df['CrossAbove'] == True) & (df['PrevCross'] == False)]

        # Apply volume confirmation filter
        cross_dates = cross_dates[cross_dates['volume'] > cross_dates['VolSMA20']]

        for idx, row in cross_dates.iterrows():
            cross_records.append({
                "Symbol": symbol,
                "Cross_Date": idx.date(),
                "Close": row['close'],
                "EMA50": row['EMA50'],
                "EMA200": row['EMA200'],
                "Volume": row['volume'],
                "VolSMA20": row['VolSMA20']

            })

    except Exception as e:
        logging.error(f"Error processing {symbol}: {e}")

# --- Save Cross Records into Postgres ---
if cross_records:
    metadata = MetaData()
    cross_table = Table(CROSS_TABLE, metadata, schema=ANALYSIS_SCHEMA_NAME, autoload_with=engine)

    with engine.begin() as conn:
        for row in cross_records:
            stmt = insert(cross_table).values(row)
            stmt = stmt.on_conflict_do_nothing(index_elements=['Symbol', 'Cross_Date'])
            conn.execute(stmt)

    logging.info(f"Inserted {len(cross_records)} EMA + volume cross records into {ANALYSIS_SCHEMA_NAME}.{CROSS_TABLE}")
else:
    logging.info("No EMA + volume cross events detected.")