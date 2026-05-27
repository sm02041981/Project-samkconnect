# -*- coding: utf-8 -*-
"""
@author: Sam-12-11-2025
This is the 2nd program to run after auto-kconnect-pyotp.py
This program is to fetch historical data from zerodha, 
as of now I will save the data in csv files.
So we are fetching NSE instrument dump and then fetching particular symbol dump
Zerodha Kite Connect - Historical Data
"""
from kiteconnect import KiteConnect
import logging
import os
import datetime as dt
import pandas as pd

cwd = os.chdir("D:\\Sam-Algo-Nov25\\Project-samkconnect")

#generate trading session
access_token = open("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Sam Config\\access_token.txt",'r').read()
key_secret = open("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Sam Config\\myapi-rmfin1.txt",'r').read().split()
kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)


instrument_dump = kite.instruments("NSE")
instrument_df = pd.DataFrame(instrument_dump)
instrument_df.to_csv("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Source Data\\NSE_Instruments_1211202501.csv",index=False)


def instrumentLookup(instrument_df,symbol):
    #Looks up instrument token for a given script from instrument dump
    try:
        return instrument_df[instrument_df.tradingsymbol==symbol].instrument_token.values[0]
    except:
        return -1

def fetchOHLC(ticker,interval,duration):
    #extracts historical data and outputs in the form of dataframe
    instrument = instrumentLookup(instrument_df,ticker)
    data = pd.DataFrame(kite.historical_data(instrument,dt.date.today()-dt.timedelta(duration), dt.date.today(),interval))
    print(data)
    data.set_index("date",inplace=True)
    return data

instrumentLookup(instrument_df,"NIFTY 50")
data = fetchOHLC("NIFTY 50","5minute",100)
data.to_csv("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Source Data\\NIFTY 50-5MINS-OHLC-100_12112025.csv",index=True)