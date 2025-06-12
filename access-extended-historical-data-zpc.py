# -*- coding: utf-8 -*-
"""
@author: Sam-26-05-2025
This is the program to access historical data from zerodha using loop so we get extended data, 
as of now I will save the data in csv files.
So we are fetching NSE instrument dump and then fetching particular symbol dump
Zerodha Kite Connect - Historical Data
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
instrument_df.to_csv("NSE_Instruments_1206202501.csv",index=False)



# This function looks up the instrument token for a given script from the instrument dump
def instrumentLookup(instrument_df,symbol):
    #Looks up instrument token for a given script from instrument dump
    try:
        print(symbol) 
        return instrument_df[instrument_df.tradingsymbol==symbol].instrument_token.values[0]

    except:
        return -1

# This function extracts historical data and outputs it in the form of a DataFrame
def fetchOHLC(ticker,inception_date,interval):  
    #extracts historical data and outputs in the form of dataframe
    """extracts historical data and outputs in the form of dataframe
       inception date string format - dd-mm-yyyy"""
    instrument = instrumentLookup(instrument_df,ticker)
    print("Instrument Token:", instrument)
    from_date = dt.datetime.strptime(inception_date, '%d-%m-%Y')
    to_date = dt.date.today()
    data = pd.DataFrame(columns=['date', 'open', 'high', 'low', 'close', 'volume'])
    while True:
        if from_date.date() >= (dt.date.today() - dt.timedelta(100)):
            data = data._append(pd.DataFrame(kite.historical_data(instrument,from_date,dt.date.today(),interval)),ignore_index=True)
            break
        else:
            to_date = from_date + dt.timedelta(100)
            data = data._append(pd.DataFrame(kite.historical_data(instrument,from_date,to_date,interval)),ignore_index=True)
            from_date = to_date
            time.sleep(2)
    data.set_index("date",inplace=True)
    return data


# Example usage & fetching data by calling fetchOHLC function 
abc=instrumentLookup(instrument_df,"NIFTY 50")
print(abc)
data = fetchOHLC("NIFTY 50","03-01-2000","5minute")
data.to_csv("NIFTY50-5MINS-OHLC-Jan1990_12062025.csv",index=True)