"""
Nifty 50 Options Algorithm Trading Script

Strategy and Signal Details:
----------------------------
This script calculates indicator signals across 3 timeframes: 1m, 5m, and 15m.
The main decision logic resides on the 5-minute timeframe.

CALL Condition:
- RSI > 50
- MACD > Signal Line
- Current Price > 5 EMA
- 50 EMA > 200 EMA (Long term bullish trend)

PUT Condition:
- RSI < 50
- MACD < Signal Line
- Current Price < 5 EMA
- 50 EMA < 200 EMA (Long term bearish trend)

Confirmation:
- 1-minute and 15-minute timeframes must show aligned MACD logic (e.g. MACD > Signal for CALL, MACD < Signal for PUT).

Steps to Test and Validate the Strategy (Backtesting Suggestion):
-----------------------------------------------------------------
1. Data Collection: Use Kite Connect (or another source) to download at least 1 year of 1-minute, 5-minute, and 15-minute historical data for NIFTY 50 and save it to CSV files.
2. Backtesting Framework: Create a standalone backtest Python script that does not require live connectivity.
   - Load the CSV files into pandas DataFrames.
   - Iterate through the rows simulating real-time progression.
   - Use the `generate_signal` logic above at each interval.
3. Trade Execution Simulation:
   - Once a signal triggers, record the simulated entry price (Spot index or simulate an Option strike price using Black-Scholes or historical option chain data).
   - Set Stop Loss and Take Profit (e.g. 1:2 risk-reward ratio, or based on ATR).
4. Performance Metrics:
   - Calculate hit rate, maximum drawdown, and risk-adjusted return (Sharpe/Sortino ratios) to validate robustness before deploying live capital.

Execution Logic:
----------------
The script is designed to be run as a daemon. During market hours (09:15 to 15:30), it fetches data every 1 minute, prepares indicators, and logs potential signals.

Author: Sam
Date: 2026-05-28
"""

import os
import sys
import datetime as dt
import time
import pandas as pd
import numpy as np
from kiteconnect import KiteConnect
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Configuration & Setup ---
CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "Sam Config")
ACCESS_TOKEN_FILE = os.path.join(CONFIG_DIR, "access_token.txt")
API_SECRET_FILE = os.path.join(CONFIG_DIR, "myapi-rmfin1.txt")

def setup_kite():
    try:
        with open(ACCESS_TOKEN_FILE, 'r') as f:
            access_token = f.read().strip()
        with open(API_SECRET_FILE, 'r') as f:
            key_secret = f.read().split()
            api_key = key_secret[0]

        kite = KiteConnect(api_key=api_key)
        kite.set_access_token(access_token)
        logging.info("KiteConnect setup successful.")
        return kite
    except Exception as e:
        logging.error(f"Error setting up KiteConnect: {e}")
        return None

def fetch_instrument_dump(kite):
    try:
        instrument_dump = kite.instruments("NSE")
        instrument_df = pd.DataFrame(instrument_dump)
        return instrument_df
    except Exception as e:
        logging.error(f"Error fetching instrument dump: {e}")
        return None

def instrumentLookup(instrument_df, symbol):
    try:
        return instrument_df[instrument_df.tradingsymbol == symbol].instrument_token.values[0]
    except Exception as e:
        logging.error(f"Error looking up instrument {symbol}: {e}")
        return -1

def fetchOHLC(kite, instrument_token, interval, duration_days):
    """
    Extracts historical data and outputs in the form of a DataFrame.
    interval: e.g., 'minute', '5minute', '15minute'
    duration_days: number of days back from today
    """
    try:
        to_date = dt.datetime.now()
        from_date = to_date - dt.timedelta(days=duration_days)
        data = pd.DataFrame(kite.historical_data(instrument_token, from_date, to_date, interval))
        if not data.empty:
            data.set_index("date", inplace=True)
        return data
    except Exception as e:
        logging.error(f"Error fetching OHLC data for token {instrument_token}: {e}")
        return pd.DataFrame()

# --- Indicators ---
def rsi(DF, n=14):
    df = DF.copy()
    if df.empty or len(df) < n:
        df["RSI"] = np.nan
        return df
    delta = df["close"].diff().dropna()
    u = delta * 0
    d = u.copy()
    u[delta > 0] = delta[delta > 0]
    d[delta < 0] = -delta[delta < 0]
    if len(u) < n:
        df["RSI"] = np.nan
        return df
    u[u.index[n-1]] = np.mean(u[:n])
    u = u.drop(u.index[:(n-1)])
    d[d.index[n-1]] = np.mean(d[:n])
    d = d.drop(d.index[:(n-1)])
    rs = u.ewm(com=n, min_periods=0).mean() / d.ewm(com=n, min_periods=0).mean()
    df["RSI"] = 100 - 100 / (1 + rs)
    return df

def macd(DF, a=12, b=26, c=9):
    df = DF.copy()
    if df.empty or len(df) < b:
        df["MACD"] = np.nan
        df["Signal"] = np.nan
        return df
    df["MA_Fast"] = df["close"].ewm(span=a, min_periods=a).mean()
    df["MA_Slow"] = df["close"].ewm(span=b, min_periods=b).mean()
    df["MACD"] = df["MA_Fast"] - df["MA_Slow"]
    df["Signal"] = df["MACD"].ewm(span=c, min_periods=c).mean()
    return df

def bollinger_bands(DF, n=20):
    df = DF.copy()
    if df.empty or len(df) < n:
        df["BB_up"] = np.nan
        df["BB_mid"] = np.nan
        df["BB_dn"] = np.nan
        return df
    df["BB_mid"] = df["close"].rolling(n).mean()
    df["BB_up"] = df["BB_mid"] + 2 * df["close"].rolling(n).std(ddof=0)
    df["BB_dn"] = df["BB_mid"] - 2 * df["close"].rolling(n).std(ddof=0)
    return df

def add_emas(DF):
    df = DF.copy()
    if not df.empty:
        df["EMA_5"] = df["close"].ewm(span=5, adjust=False).mean()
        df["EMA_50"] = df["close"].ewm(span=50, adjust=False).mean()
        df["EMA_200"] = df["close"].ewm(span=200, adjust=False).mean()
    return df

# --- Signal Logic ---
def generate_signal(df_5m, df_1m, df_15m):
    """
    Evaluates trading conditions on the 5-minute timeframe,
    with confirmations on the 1-minute and 15-minute timeframes.
    Returns: 'CALL', 'PUT', or 'NONE'
    """
    if df_5m.empty or df_1m.empty or df_15m.empty:
        return 'NONE'

    last_5m = df_5m.iloc[-1]

    # 5-minute CALL condition
    # Includes price crossing above middle band or near lower band logic
    call_cond_5m = (
        last_5m["RSI"] > 50 and
        last_5m["MACD"] > last_5m["Signal"] and
        last_5m["close"] > last_5m["EMA_5"] and
        last_5m["EMA_50"] > last_5m["EMA_200"] and
        (last_5m["close"] > last_5m["BB_mid"] or last_5m["close"] < last_5m["BB_dn"] * 1.01)
    )

    # 5-minute PUT condition
    # Includes price crossing below middle band or near upper band logic
    put_cond_5m = (
        last_5m["RSI"] < 50 and
        last_5m["MACD"] < last_5m["Signal"] and
        last_5m["close"] < last_5m["EMA_5"] and
        last_5m["EMA_50"] < last_5m["EMA_200"] and
        (last_5m["close"] < last_5m["BB_mid"] or last_5m["close"] > last_5m["BB_up"] * 0.99)
    )

    # 1-minute & 15-minute Confirmation logic
    last_1m = df_1m.iloc[-1]
    last_15m = df_15m.iloc[-1]

    call_confirm = (
        last_1m["MACD"] > last_1m["Signal"] and
        last_15m["MACD"] > last_15m["Signal"]
    )

    put_confirm = (
        last_1m["MACD"] < last_1m["Signal"] and
        last_15m["MACD"] < last_15m["Signal"]
    )

    if call_cond_5m and call_confirm:
        return 'CALL'
    elif put_cond_5m and put_confirm:
        return 'PUT'

    return 'NONE'

def prep_data(df):
    df = rsi(df)
    df = macd(df)
    df = bollinger_bands(df)
    df = add_emas(df)
    return df

def is_market_open():
    """Checks if the current time is within normal NSE market hours."""
    now = dt.datetime.now().time()
    market_open = dt.time(9, 15, 0)
    market_close = dt.time(15, 30, 0)
    # Check weekday (0 = Monday, 6 = Sunday)
    if dt.datetime.today().weekday() >= 5:
        return False
    return market_open <= now <= market_close

def main():
    kite = setup_kite()
    if not kite:
        logging.error("Exiting due to Kite Connect setup failure.")
        return

    instrument_df = fetch_instrument_dump(kite)
    if instrument_df is None or instrument_df.empty:
        logging.error("Exiting due to missing instrument dump.")
        return

    symbol = "NIFTY 50"
    token = instrumentLookup(instrument_df, symbol)
    if token == -1:
        logging.error(f"Token not found for symbol {symbol}. Exiting.")
        return

    logging.info(f"Starting algo loop for {symbol} (Token: {token})...")

    while True:
        try:
            #if is_market_open():
                logging.info("Fetching data and evaluating strategy...")

                # Fetch recent historical data (e.g. 5 days to ensure enough data points for EMA-200)
                data_1m = fetchOHLC(kite, token, "minute", 5)
                data_5m = fetchOHLC(kite, token, "5minute", 5)
                data_15m = fetchOHLC(kite, token, "15minute", 10)

                # Process indicators
                df_1m = prep_data(data_1m)
                df_5m = prep_data(data_5m)
                df_15m = prep_data(data_15m)
                
                # Generate signal
                signal = generate_signal(df_5m, df_1m, df_15m)

                if signal != 'NONE':
                    logging.info(f"*** SIGNAL GENERATED: {signal} ***")
                    # Here you can integrate place_order functions or notifications.
                else:
                    logging.info("No signal generated at this time.")

            #else:
            #    logging.info("Market is closed. Waiting...")

            ## Sleep for exactly 1 minute to check again.
            #time.sleep(60)

        except KeyboardInterrupt:
            logging.info("Execution stopped by user.")
            break
        except Exception as e:
            logging.error(f"Error in main loop: {e}")
            time.sleep(60) # Wait a minute before retrying after an error

if __name__ == "__main__":
    main()
