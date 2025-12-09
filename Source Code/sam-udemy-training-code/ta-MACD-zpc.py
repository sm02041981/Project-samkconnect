# -*- coding: utf-8 -*-
"""
@author: Sam-26-05-2025
This is the program to create TA for MACD 12,26,9 on a given security or instrument.
So we are fetching NSE instrument dump and then fetching particular symbol dump
Zerodha Kite Connect - TA - MACD
"""
from kiteconnect import KiteConnect
import logging
import os
import datetime as dt
import pandas as pd
import time

cwd = os.chdir("D:\\Sam-AlgoQuant\\Project-samkconnect")

#generate trading session
access_token = open("access_token.txt",'r').read()
key_secret = open("myapi-rmfin1.txt",'r').read().split()
kite = KiteConnect(api_key=key_secret[0])
kite.set_access_token(access_token)

#get instrument dump 
instrument_dump = kite.instruments("NSE")
instrument_df = pd.DataFrame(instrument_dump)
instrument_df.to_csv("NSE_Instruments_2605202501.csv",index=False)

# This function looks up the instrument token for a given script from the instrument dump
def instrumentLookup(instrument_df,symbol):
    #Looks up instrument token for a given script from instrument dump
    try:
        return instrument_df[instrument_df.tradingsymbol==symbol].instrument_token.values[0]
    except:
        return -1
    
# This function extracts historical data and outputs it in the form of a DataFrame
def fetchOHLC(ticker,interval,duration):
    """extracts historical data and outputs in the form of dataframe"""
    instrument = instrumentLookup(instrument_df,ticker)
    data = pd.DataFrame(kite.historical_data(instrument,dt.date.today()-dt.timedelta(duration), dt.date.today(),interval))
    data.set_index("date",inplace=True)
    return data

# This function calculates the MACD for a given DataFrame
def MACD(DF,a,b,c):
    """function to calculate MACD
       typical values a(fast moving average) = 12; 
                      b(slow moving average) = 26; 
                      c(signal line ma window) = 9"""
    df = DF.copy()
    df["MA_Fast"]=df["close"].ewm(span=a,min_periods=a).mean()
    df["MA_Slow"]=df["close"].ewm(span=b,min_periods=b).mean()
    df["MACD"]=df["MA_Fast"]-df["MA_Slow"]
    df["Signal"]=df["MACD"].ewm(span=c,min_periods=c).mean()
    df["MACD-gap"]=df["MACD"]-df["Signal"]
    df.dropna(inplace=True)
    return df

ohlc = fetchOHLC("RELIANCE","5minute",5)
macd = MACD(ohlc,12,26,9)    

print(macd.tail(10))
 