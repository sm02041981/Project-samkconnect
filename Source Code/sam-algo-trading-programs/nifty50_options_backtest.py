import os
import sys
import datetime as dt
import pandas as pd
import numpy as np
import logging
from sqlalchemy import create_engine, text

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Import indicators and logic from the algo script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from nifty50_options_algo import rsi, macd, bollinger_bands, add_emas, generate_signal
except ImportError:
    logging.error("Could not import indicator logic from nifty50_options_algo.py")
    sys.exit(1)

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty_Indices"

try:
    engine = create_engine(DB_URL)
except Exception as e:
    logging.error(f"Error creating engine: {e}")
    sys.exit(1)

def fetch_data(table_name, symbol, start_date, end_date):
    """Fetches historical data from Postgres table."""
    try:
        with engine.connect() as conn:
            query = text(f"""
                SELECT date, open, high, low, close, volume
                FROM "{SCHEMA_NAME}"."{table_name}"
                WHERE "Symbol" = :symbol
                  AND date >= :start_date
                  AND date <= :end_date
                ORDER BY date
            """)
            df = pd.read_sql(query, conn, params={"symbol": symbol, "start_date": start_date, "end_date": end_date})
            if not df.empty:
                df.set_index("date", inplace=True)
            return df
    except Exception as e:
        logging.error(f"Error fetching data from {table_name}: {e}")
        return pd.DataFrame()

def prepare_data(df):
    """Pre-calculates all indicators for the entire dataframe."""
    if df.empty:
        return df
    df = rsi(df)
    df = macd(df)
    df = bollinger_bands(df)
    df = add_emas(df)
    # Forward fill or handle NaNs as necessary (indicators create NaNs at start)
    return df

def run_backtest(start_date, end_date, symbol="NIFTY 50"):
    logging.info(f"Starting step-forward backtest for {symbol} from {start_date} to {end_date}")

    # Fetch Data
    df_1m = fetch_data("Nifty_Indices_1Minute", symbol, start_date, end_date)
    df_5m = fetch_data("Nifty_Indices_5Minute", symbol, start_date, end_date)
    df_15m = fetch_data("Nifty_Indices_15Minute", symbol, start_date, end_date)

    if df_5m.empty:
         logging.warning("No 5-minute data found for the given range. Cannot proceed with backtest.")
         return

    logging.info("Data fetched successfully. Preparing indicators...")
    # Calculate indicators on the whole dataset
    df_1m = prepare_data(df_1m)
    df_5m = prepare_data(df_5m)
    df_15m = prepare_data(df_15m)

    signals_generated = []

    # Step-forward testing iterating over the 5m dataframe index
    logging.info("Starting step-forward simulation...")
    for idx in df_5m.index:
        # For a true step-forward logic, at time `idx`, we only know information up to `idx`

        try:
            # We must use .loc[idx] or fallback to find nearest past row.
            # For simplicity, if we have exact match (or get a 1-row DataFrame).
            # To interface cleanly with the original function, we need it to look like a DataFrame
            # with the latest row at the end.

            # Since indicators are precalculated, generate_signal only uses the last row of the DF slice.
            # Passing a 1-row DataFrame avoids O(N^2) memory slicing.
            # Note: df_1m and df_15m might not have the exact same 'idx' timestamp if data is irregular.
            # We use asof to get the most recent data point.

            # 5-minute is exact match since we iterate over it.
            row_5m = df_5m.loc[[idx]]

            # For 1m and 15m, get the closest row on or before the 5m timestamp.
            # If indices are exact, we can use exact match. To be safe:
            idx_1m = df_1m.index.asof(idx)
            idx_15m = df_15m.index.asof(idx)

            if pd.isna(idx_1m) or pd.isna(idx_15m):
                continue

            row_1m = df_1m.loc[[idx_1m]]
            row_15m = df_15m.loc[[idx_15m]]

            signal = generate_signal(row_5m, row_1m, row_15m)

            if signal != 'NONE':
                close_price = row_5m.iloc[-1]["close"]
                signals_generated.append({
                     "Timestamp": idx,
                     "Signal": signal,
                     "Price": close_price
                })
                logging.info(f"Signal Generated at {idx}: {signal} @ {close_price}")
        except Exception as e:
            # Catch alignment errors (e.g. key errors if missing index)
            continue

    # Results Summary
    total_signals = len(signals_generated)
    call_signals = len([s for s in signals_generated if s["Signal"] == 'CALL'])
    put_signals = len([s for s in signals_generated if s["Signal"] == 'PUT'])

    logging.info("\n--- BACKTEST RESULTS ---")
    logging.info(f"Total Signals: {total_signals}")
    logging.info(f"CALL Signals: {call_signals}")
    logging.info(f"PUT Signals: {put_signals}")

if __name__ == "__main__":
    # Test for 1 year range.
    # Note: Adjust these dates based on what's available in the database.
    end = dt.datetime.now()
    start = end - dt.timedelta(days=365)

    try:
         run_backtest(start, end)
    except Exception as e:
         logging.error(f"Backtest execution error: {e}")
