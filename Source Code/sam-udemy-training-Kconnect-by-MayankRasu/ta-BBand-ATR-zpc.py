# -*- coding: utf-8 -*-
"""
@author: Sam-26-05-2025
This is the program to create TA for Bollinger Band (20,2) and ATR on a given security 
or instrument. So we are fetching NSE instrument dump and then fetching particular symbol dump
Zerodha Kite Connect - TA - Bollinger Band (20,2) and ATR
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

# This function calculates the Bollinger Band for a given DataFrame
def bollBnd(DF,n):
    "function to calculate Bollinger Band"
    df = DF.copy()
    df["MA"] = df['close'].rolling(n).mean()
    #df["MA"] = df['close'].ewm(span=n,min_periods=n).mean()
    
    df["BB_up"] = df["MA"] + 2*df['close'].rolling(n).std(ddof=0) 
    #ddof=0 is required since we want to take the standard deviation of the population 
    # and not sample
    df["BB_dn"] = df["MA"] - 2*df['close'].rolling(n).std(ddof=0) 
    #ddof=0 is required since we want to take the standard deviation of the population 
    # and not sample
    df["BB_width"] = df["BB_up"] - df["BB_dn"]
    df.dropna(inplace=True)
    return df

ohlc = fetchOHLC("RELIANCE","5minute",5)
bollBnd = bollBnd(ohlc,20)
print(bollBnd)

# This function calculates the 14 period 5minutes ATR for a given DataFrame
def atr(DF,n):
    "function to calculate True Range and Average True Range"
    df = DF.copy()
    df['H-L']=abs(df['high']-df['low'])
    df['H-PC']=abs(df['high']-df['close'].shift(1))
    df['L-PC']=abs(df['low']-df['close'].shift(1))
    df['TR']=df[['H-L','H-PC','L-PC']].max(axis=1,skipna=False)
    df['ATR'] = df['TR'].ewm(com=n,min_periods=n).mean()
    return df['ATR']


ohlc = fetchOHLC("RELIANCE","5minute",5)
atr = atr(ohlc,14)
print(atr)
