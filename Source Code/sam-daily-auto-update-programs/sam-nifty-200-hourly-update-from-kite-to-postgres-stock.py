# -*- coding: utf-8 -*-
"""
Daily updater for multiple NSE indices OHLC Daily data:
- For each index symbol in INDEX_LIST
- Fetch latest timestamp from Nifty200_Data.Nifty200_Daily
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
SCHEMA_NAME = "Nifty200_Data"
TABLE_NAME = "Nifty200_1hour"
engine = create_engine(DB_URL)

"""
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
"""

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
INDEX_LIST = ["360ONE","ABB","ACC","APLAPOLLO","AUBANK","ADANIENSOL","ADANIENT","ADANIGREEN","ADANIPORTS",
"ADANIPOWER","ATGL","ABCAPITAL","ALKEM","AMBUJACEM","APOLLOHOSP","ASHOKLEY","ASIANPAINT",
"ASTRAL","AUROPHARMA","DMART","AXISBANK","BSE","BAJAJ-AUTO","BAJFINANCE","BAJAJFINSV","BAJAJHLDNG",
"BAJAJHFL","BANKBARODA","BANKINDIA","BDL","BEL","BHARATFORG","BHEL","BPCL","BHARTIARTL","BHARTIHEXA",
"BIOCON","BLUESTARCO","BOSCHLTD","BRITANNIA","CGPOWER","CANBK","CHOLAFIN","CIPLA","COALINDIA","COCHINSHIP",
"COFORGE","COLPAL","CONCOR","COROMANDEL","CUMMINSIND","DLF","DABUR","DIVISLAB","DIXON","DRREDDY","EICHERMOT",
"ETERNAL","EXIDEIND","NYKAA","FEDERALBNK","FORTIS","GAIL","GMRAIRPORT","GLENMARK","GODFRYPHLP","GODREJCP",
"GODREJPROP","GRASIM","HCLTECH","HDFCAMC","HDFCBANK","HDFCLIFE","HAVELLS","HEROMOTOCO","HINDALCO","HAL",
"HINDPETRO","HINDUNILVR","HINDZINC","POWERINDIA","HUDCO","HYUNDAI","ICICIBANK","ICICIGI","IDFCFIRSTB","IRB",
"ITCHOTELS","ITC","INDIANB","INDHOTEL","IOC","IRCTC","IRFC","IREDA","IGL","INDUSTOWER","INDUSINDBK","NAUKRI",
"INFY","INDIGO","JSWENERGY","JSWSTEEL","JINDALSTEL","JIOFIN","JUBLFOOD","KEI","KPITTECH","KALYANKJIL","KOTAKBANK",
"LTF","LICHSGFIN","LTIM","LT","LICI","LODHA","LUPIN","MRF","M&MFIN","M&M","MANKIND","MARICO","MARUTI","MFSL","MAXHEALTH",
"MAZDOCK","MOTILALOFS","MPHASIS","MUTHOOTFIN","NHPC","NMDC","NTPCGREEN","NTPC","NATIONALUM","NESTLEIND","OBEROIRLTY",
"ONGC","OIL","PAYTM","OFSS","POLICYBZR","PIIND","PAGEIND","PATANJALI","PERSISTENT","PHOENIXLTD","PIDILITIND","POLYCAB",
"PFC","POWERGRID","PREMIERENE","PRESTIGE","PNB","RECLTD","RVNL","RELIANCE","SBICARD","SBILIFE","SRF","MOTHERSON",
"SHREECEM","SHRIRAMFIN","ENRIN","SIEMENS","SOLARINDS","SONACOMS","SBIN","SAIL","SUNPHARMA","SUPREMEIND","SUZLON",
"SWIGGY","TVSMOTOR","TATACOMM","TCS","TATACONSUM","TATAELXSI","TMCV","TMPV","TATAPOWER","TATASTEEL","TATATECH",
"TECHM","TITAN","TORNTPHARM","TORNTPOWER","TRENT","TIINDIA","UPL","ULTRACEMCO","UNIONBANK","UNITDSPR","VBL","VEDL",
"VMM","IDEA","VOLTAS","WAAREEENER","WIPRO","YESBANK","ZYDUSLIFE"]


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
                # For intraday, start from last timestamp + 1 hour
                inception_date = (pd.to_datetime(last_timestamp) + dt.timedelta(hours=1)).strftime('%d-%m-%Y %H:%M:%S')
                logging.info(f"Updating {symbol} from {inception_date}")
            else:
                inception_date = "01-01-2020 09:15:00"  # NSE intraday start
                logging.info(f"No data for {symbol}, full download from {inception_date}")
                
            # 2. Lookup instrument token
            token = instrumentLookup(instrument_df, symbol)
            if token is None:
                logging.warning(f"Skipping {symbol}, not found in instrument list")
                continue

            # 3. Fetch OHLC data (changed interval to 60minute)
            print(f"I AM IN FECTH OHLC") 
            logging.info(f"Fetching hourly OHLC for {symbol}")
            new_data = fetchOHLC(kite, symbol, inception_date, "60minute", instrument_df)

            if new_data is None or new_data.empty:
                logging.info(f"No new OHLC data for {symbol}")
                continue

            new_data.reset_index(inplace=True)
            new_data['Symbol'] = symbol
            new_data['date'] = pd.to_datetime(new_data['date']).dt.tz_localize(None)


            # 4. Filter out already existing rows
            if last_timestamp:
                #new_data = new_data[new_data['date'] > pd.to_datetime(last_timestamp)]
                # Ensure 'date' column is datetime64[ns] without tz
                new_data['date'] = pd.to_datetime(new_data['date']).dt.tz_localize(None)
                # Ensure last_timestamp is also datetime64[ns] without tz
                if last_timestamp:
                    last_timestamp = pd.to_datetime(last_timestamp).tz_localize(None)
                    new_data = new_data[new_data['date'] > last_timestamp]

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
    
    
    


