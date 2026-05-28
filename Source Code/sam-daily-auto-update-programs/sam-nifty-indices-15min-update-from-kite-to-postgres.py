# -*- coding: utf-8 -*-
"""
15minute timeframe updater for multiple NSE indices OHLC 15Minute data:
- Uploading only Nifty 50 data and Nifty Bank data for now 
- For each index symbol in INDEX_LIST
- Fetch latest timestamp from NiftyIndices.Nifty200_15Minute
- Download new OHLC data from Zerodha Kite Connect
- Append to Postgres DB
"""

import pandas as pd
import logging
import datetime as dt
from sqlalchemy import create_engine, text
from kiteconnect import KiteConnect
from kite_utils import fetchOHLC, instrumentLookup  # assumes helper is defined
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty_Indices"
TABLE_NAME = "Nifty_Indices_15Minute"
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
            open FLOAT,
            high FLOAT,
            low FLOAT,
            close FLOAT,
            volume BIGINT,
            PRIMARY KEY (date, "Symbol")  -- uniqueness enforced
        );
    '''))

# --- Kite API Setup ---
try:
    access_token = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\access_token.txt", 'r').read()
    key_secret = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\myapi-rmfin1.txt", 'r').read().split()
except FileNotFoundError as e:
    logging.error(f"API credential file not found: {e}. Please run `generate_access_token.py` first.")
    raise

kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)

# --- Instrument Dump ---
try:
    instrument_df = pd.DataFrame(kite.instruments("NSE"))
except Exception as e:
    logging.error(f"Error fetching instrument dump: {e}")
    raise

# --- Index List ---
INDEX_LIST = ["NIFTY 50", "NIFTY BANK"] 
"""
    ,"NIFTY 100","NIFTY COMMODITIES","NIFTY CONSUMPTION","NIFTY FIN SERVICE",
    "NIFTY IT","NIFTY REALTY","NIFTY INFRA","NIFTY ENERGY","NIFTY FMCG","NIFTY PHARMA","NIFTY PSE","NIFTY PSU BANK",
    "NIFTY SERV SECTOR","NIFTY AUTO","NIFTY METAL","NIFTY MEDIA","NIFTY 200","NIFTY ALPHA 50","NIFTY SMLCAP 50",
    "NIFTY SMLCAP 100","NIFTY SMLCAP 250","NIFTY 500","NIFTY CPSE","NIFTY GROWSECT 15","NIFTY NEXT 50","NIFTY PVT BANK",
    "NIFTY ALPHALOWVOL","NIFTY FINSRV25 50","NIFTY HEALTHCARE","NIFTY CONSR DURBL","NIFTY OIL AND GAS",
    "NIFTY LARGEMID250","NIFTY MICROCAP250","NIFTY EV","NIFTY COREHOUSING","NIFTY HOUSING","NIFTY RURAL",
    "NIFTY CAPITAL MKT","NIFTYETF","NIFTYBEES","NIFTYBETF","NIFTYIETF"
    ]
"""
def fetchOHLC(kite, symbol, start_date, interval, instrument_df):
    """
    Fetch OHLC data in chunks to respect Zerodha's 60-day limit for 15minute candles.
    """
    import datetime as dt

    token = instrumentLookup(instrument_df, symbol)
    if token is None:
        logging.warning(f"Instrument {symbol} not found")
        return pd.DataFrame()

    start_dt = pd.to_datetime(start_date, format="%d-%m-%Y %H:%M:%S", errors="coerce")
    end_dt = dt.datetime.now()

    chunk_size = dt.timedelta(days=60)
    dfs = []

    chunk_start = start_dt
    while chunk_start < end_dt:
        chunk_end = min(chunk_start + chunk_size, end_dt)
        logging.info(f"Fetching {symbol} {interval} data from {chunk_start} to {chunk_end}")

        try:
            ohlc = kite.historical_data(
                instrument_token=token,
                from_date=chunk_start,
                to_date=chunk_end,
                interval=interval,
                continuous=False,
                oi=False
            )
            if ohlc:
                dfs.append(pd.DataFrame(ohlc))
        except Exception as e:
            logging.error(f"Error fetching {symbol} data for {chunk_start}–{chunk_end}: {e}")

        # advance to next chunk
        chunk_start = chunk_end + dt.timedelta(seconds=1)

    if dfs:
        return pd.concat(dfs, ignore_index=True)
    else:
        return pd.DataFrame()


# --- Main Updater ---
def update_index_data():

    for symbol in INDEX_LIST:
        try:
            # 1. Get latest timestamp for this index
            with engine.connect() as conn:
                query = text(f'''
                    SELECT MAX("date")
                    FROM "{SCHEMA_NAME}"."{TABLE_NAME}"
                    WHERE "Symbol" = :symbol
                ''')
                last_timestamp = conn.execute(query, {"symbol": symbol}).scalar()

            if last_timestamp:
                inception_dt = (pd.to_datetime(last_timestamp) + dt.timedelta(minutes=15))
                inception_date = inception_dt.strftime('%d-%m-%Y %H:%M:%S')
                logging.info(f"Updating {symbol} from {inception_date}")
            else:
                inception_date = "01-01-2020 09:15:00"
                logging.info(f"No data for {symbol}, full download from {inception_date}")


            # 2. Lookup instrument token
            token = instrumentLookup(instrument_df, symbol)
            if token is None:
                logging.warning(f"Skipping {symbol}, not found in instrument list")
                continue

            # 3. Fetch OHLC data
            print(f"I AM IN FECTH OHLC") 
            new_data = fetchOHLC(kite, symbol, inception_date, "15minute", instrument_df)
            
            if new_data is None or new_data.empty:
                logging.info(f"No new OHLC data for {symbol}")
                continue

            new_data.reset_index(drop=True)
            new_data['Symbol'] = symbol
            # Ensure 'date' is proper datetime
            new_data['date'] = pd.to_datetime(new_data['date']).dt.tz_localize(None)
                       
           
            # 4. Filter out already existing rows
            if last_timestamp:
                new_data = new_data[new_data['date'] > pd.to_datetime(last_timestamp)]

            
            #    new_data.to_sql(TABLE_NAME, engine, schema=SCHEMA_NAME,
            #                if_exists='append', index=False, method='multi', chunksize=1000)
            
            if not new_data.empty:
                metadata = MetaData()
                table = Table(TABLE_NAME, metadata, schema=SCHEMA_NAME, autoload_with=engine)
                with engine.begin() as conn:
                    stmt = insert(table).values(new_data.to_dict(orient='records'))
                    stmt = stmt.on_conflict_do_nothing(index_elements=['date', 'Symbol'])
                    conn.execute(stmt) 
                logging.info(f"Inserted {len(new_data)} records for {symbol}")
            else:
                logging.info(f"No new data for {symbol}")         
            
        except Exception as e:
            logging.error(f"Error updating {symbol}: {e}")



if __name__ == "__main__":
    update_index_data()