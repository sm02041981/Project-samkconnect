import logging
from kiteconnect import KiteConnect
import pandas as pd
from datetime import datetime, timedelta

# ---------------------------------------------
# CONFIG & LOGGING
# ---------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

try:
    access_token = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\access_token.txt").read().strip()
    key_secret = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\myapi-rmfin1.txt").read().split()
except FileNotFoundError as e:
    logging.error(f"API credential file not found: {e}")
    raise

kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)

# Zerodha token for NIFTY 50 index
NIFTY_TOKEN = 256265

# ---------------------------------------------
# Budget Dates (last 20 years)
# ---------------------------------------------
budget_dates = [
    "2025-02-01", "2024-02-01", "2023-02-01", "2022-02-01", "2021-02-01",
    "2020-02-01", "2019-07-05", "2018-02-01", "2017-02-01", "2016-02-29",
    "2015-02-28", "2014-02-17", "2013-02-28", "2012-03-16", "2011-02-28",
    "2010-02-26", "2009-07-06", "2008-02-29", "2007-02-28", "2006-02-28"
]
budget_dates = [datetime.strptime(d, "%Y-%m-%d") for d in budget_dates]

# ---------------------------------------------
# Fetch OHLC for a specific date
# ---------------------------------------------
def fetch_ohlc(date):
    start = date
    end = date + timedelta(days=1)

    try:
        data = kite.historical_data(
            instrument_token=NIFTY_TOKEN,
            from_date=start.strftime("%Y-%m-%d"),
            to_date=end.strftime("%Y-%m-%d"),
            interval="day"
        )
        if not data:
            logging.warning(f"No OHLC found for {date.date()}")
            return None

        row = data[0]
        return {
            "Budget Date": date.date(),
            "Open": row["open"],
            "High": row["high"],
            "Low": row["low"],
            "Close": row["close"]
        }

    except Exception as e:
        logging.error(f"Error fetching OHLC for {date.date()}: {e}")
        return None

# ---------------------------------------------
# Fetch Previous Day Close (handles weekends/holidays)
# ---------------------------------------------
def fetch_previous_close(date):
    lookback = 1

    while lookback <= 7:
        prev_date = date - timedelta(days=lookback)
        start = prev_date
        end = prev_date + timedelta(days=1)

        try:
            data = kite.historical_data(
                instrument_token=NIFTY_TOKEN,
                from_date=start.strftime("%Y-%m-%d"),
                to_date=end.strftime("%Y-%m-%d"),
                interval="day"
            )
            if data:
                return data[0]["close"]

        except Exception as e:
            logging.error(f"Error fetching previous close for {date.date()}: {e}")

        lookback += 1

    logging.warning(f"No previous close found for {date.date()}")
    return None

# ---------------------------------------------
# Build dataset
# ---------------------------------------------
records = []

for d in budget_dates:
    ohlc = fetch_ohlc(d)
    if not ohlc:
        continue

    prev_close = fetch_previous_close(d)
    ohlc["Previous Close"] = prev_close

    records.append(ohlc)

df = pd.DataFrame(records)

# ---------------------------------------------
# Power BI–Ready Computed Columns
# ---------------------------------------------
df["PrevClose - Open"] = df["Previous Close"] - df["Open"]
df["High - Low"] = df["High"] - df["Low"]
df["Open - Close"] = df["Open"] - df["Close"]

# ---------------------------------------------
# Power BI Formatting
# ---------------------------------------------
df["Budget Date"] = pd.to_datetime(df["Budget Date"])
df = df.sort_values("Budget Date")

# Ensure numeric columns are clean
numeric_cols = ["Open", "High", "Low", "Close", "Previous Close",
                "PrevClose - Open", "High - Low", "Open - Close"]

df[numeric_cols] = df[numeric_cols].astype(float).round(2)

# Rename columns to Power BI friendly names (no spaces if preferred)
df.columns = [col.replace(" ", "_") for col in df.columns]

# ---------------------------------------------
# Save & Display
# ---------------------------------------------
print(df)
df.to_csv("nifty_budget_day_ohlc_powerbi.csv", index=False)
logging.info("Saved: nifty_budget_day_ohlc_powerbi.csv")