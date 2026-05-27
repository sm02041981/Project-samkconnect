# -*- coding: utf-8 -*-
"""
Daily updater for Nifty 200 OHLC data:
- Fetch symbols from Nifty_200_Instrument table
- Get latest timestamp from Nifty200_Data.Nifty200_Daily
- Download new OHLC data from Zerodha Kite Connect
- Append to Postgres DB
"""

import pandas as pd
import logging
import datetime as dt
from sqlalchemy import create_engine, text
from kiteconnect import KiteConnect
from kite_utils import fetchOHLC, instrumentLookup  # assumes your helper is already defined

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"

SCHEMA_NAME = "Nifty200_Data"
TABLE_NAME = "Nifty200_Daily"

INSTRUMENT_SCHEMA = "Nifty_Instrument"
INSTRUMENT_TABLE = "Nifty_200_List"


engine = create_engine(DB_URL)

# --- Kite API Setup ---
try:
    access_token = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\access_token.txt", 'r').read()
    key_secret = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\myapi-rmfin1.txt", 'r').read().split()
except FileNotFoundError as e:
    logging.error(f"API credential file not found: {e}. Please run `generate_access_token.py` first.")
    raise

kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)

 # Get instrument dump
try:
    instrument_dump = kite.instruments("NSE")
    instrument_df = pd.DataFrame(instrument_dump)
except Exception as e:
    logging.error(f"Error fetching instrument dump: {e}")
    raise

# --- Main Updater ---
def update_daily_data():
    # 1. Fetch all symbols from instrument table
    with engine.connect() as conn:
        query = text(f'SELECT "Symbol" FROM "{INSTRUMENT_SCHEMA}"."{INSTRUMENT_TABLE}"')
        symbols = pd.read_sql(query, conn)['Symbol'].tolist()
        #symbols = pd.read_sql(f'SELECT "Symbol", "ISIN Code" FROM "{INSTRUMENT_SCHEMA}"."{INSTRUMENT_TABLE}" WHERE "Symbol" = \'RELIANCE\'',conn)['Symbol'].tolist()
    logging.info(f'Fetched {len(symbols)} symbols from "{INSTRUMENT_SCHEMA}"."{INSTRUMENT_TABLE}"')

    # 2. Get instrument dump for mapping
    instrument_df = pd.DataFrame(kite.instruments("NSE"))

    # 3. Iterate over symbols
    for symbol in symbols:
        try:
            # Get latest timestamp for this symbol
            with engine.connect() as conn:
                query = text(f'''
                    SELECT MAX("date")
                    FROM "{SCHEMA_NAME}"."{TABLE_NAME}"
                    WHERE "Symbol" = :symbol
                ''')
                last_timestamp = conn.execute(query, {"symbol": symbol}).scalar()
                
                       
                        
            if last_timestamp:
                inception_date = (pd.to_datetime(last_timestamp).date() + dt.timedelta(days=1)).strftime('%d-%m-%Y')
                logging.info(f"Updating {symbol} from {inception_date}")
            else:
                inception_date = "01-01-2000"
                logging.info(f"No data for {symbol}, full download from {inception_date}")

            token = instrumentLookup(instrument_df, symbol)
            if token is None:
                logging.warning(f"Skipping {symbol}, not found in instrument list")
                continue

            # Fetch OHLC data
            new_data = fetchOHLC(kite, symbol, inception_date, "day", instrument_df)
            if new_data is None or new_data.empty:
                logging.warning(f"No OHLC data returned for {symbol}")
                continue
            
            if new_data is not None and not new_data.empty:
                new_data.reset_index(inplace=True)
                new_data.rename(columns={'date': 'date'}, inplace=True)
                new_data['Symbol'] = symbol
              
            # Ensure Date_timestamp is naive datetime
            new_data['date'] = pd.to_datetime(new_data['date']).dt.tz_localize(None)
                
            if last_timestamp:
                last_timestamp = pd.to_datetime(last_timestamp)  # ensure pandas datetime
                new_data = new_data[new_data['date'] > last_timestamp]  
            
                # Filter out already existing rows
                if last_timestamp:
                    new_data = new_data[new_data['date'] > last_timestamp]

                if not new_data.empty:
                    new_data.to_sql(TABLE_NAME, engine, schema=SCHEMA_NAME,
                                    if_exists='append', index=False, method='multi')
                    logging.info(f"Inserted {len(new_data)} records for {symbol}")
                else:
                    logging.info(f"No new data for {symbol}")
            else:
                logging.warning(f"No OHLC data returned for {symbol}")

        except Exception as e:
            logging.error(f"Error updating {symbol}: {e}")

if __name__ == "__main__":
    update_daily_data()