# -*- coding: utf-8 -*-
"""
This module contains utility functions for interacting with the Kite Connect API.
"""

import logging
import datetime as dt
import pandas as pd
import time
import requests
import json

def instrumentLookup(instrument_df, symbol):
    """Looks up instrument token from the instrument dump."""
    try:
        return instrument_df[instrument_df.tradingsymbol == symbol].instrument_token.values[0]
    except IndexError:
        return -1
    

def fetchOHLC(kite, ticker, inception_date, interval, instrument_df):
    """Fetches historical data from Kite API."""
    instrument = instrumentLookup(instrument_df, ticker)
    if instrument == -1:
        logging.warning(f"Could not find instrument token for {ticker}")
        return None

    # ✅ Accept both datetime objects and strings
    if isinstance(inception_date, str):
        try:
            from_date = dt.datetime.strptime(inception_date, '%d-%m-%Y %H:%M:%S')
        except ValueError:
            # fallback if only date string is passed
            from_date = dt.datetime.strptime(inception_date, '%d-%m-%Y')
    else:
        from_date = pd.to_datetime(inception_date).to_pydatetime()

    to_date = dt.datetime.now()   # ✅ must be datetime, not date
    data_list = []
    

    # ✅ Set chunk size based on interval
    if interval == "day":
        delta = 2000
    elif interval in ["5minute", "15minute"]:
        delta = 60
    else:  # covers "60minute" and other intraday intervals
        delta = 100

    while True:
        if from_date.date() >= (dt.date.today() - dt.timedelta(days=delta)):
            try:
                df = pd.DataFrame(kite.historical_data(instrument, from_date, to_date, interval))
                data_list.append(df)
            except Exception as e:
                logging.error(f"Error fetching data for {ticker}: {e}")
            break
        else:
            to_date = from_date + dt.timedelta(days=delta)
            try:
                df = pd.DataFrame(kite.historical_data(instrument, from_date, to_date, interval))
                data_list.append(df)
            except Exception as e:
                logging.error(f"Error fetching data for {ticker}: {e}")
            from_date = to_date
            time.sleep(1)

    if not data_list:
        return pd.DataFrame()

    data = pd.concat(data_list, ignore_index=True)
    if not data.empty:
        data.set_index("date", inplace=True)
    return data
