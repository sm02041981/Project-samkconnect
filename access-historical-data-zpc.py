# -*- coding: utf-8 -*-
"""
@author: Sam-15-05-2025
This is the 1st program to access historical data from zerodha, 
as of now I will save the data in csv files.
So we are fetching NSE instrument dump and then fetching particular symbol dump
Zerodha Kite Connect - Historical Data
"""
from kiteconnect import KiteConnect
import logging
import os
import datetime as dt
import pandas as pd

cwd = os.chdir("D:\\Sam-AlgoQuant\\Project-samkconnect")

#generate trading session
access_token = open("access_token.txt",'r').read()
key_secret = open("myapi-rmfin1.txt",'r').read().split()
kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)

#get dump of all NSE instruments
instrument_dump = kite.instruments("NSE")
instrument_df = pd.DataFrame(instrument_dump)
instrument_df.to_csv("NSE_Instruments_15052025.csv",index=False)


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
    data.set_index("date",inplace=True)
    return data

instrumentLookup(instrument_df,"HDFCBANK")
data = fetchOHLC("HDFCBANK","5minute",100)
data.to_csv("HDFCBANK-DAILY-OHLC-100_15052025.csv",index=True)