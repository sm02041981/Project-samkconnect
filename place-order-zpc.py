# -*- coding: utf-8 -*-
"""
@author: Sam-26-05-2025
This is the program to place an order on zerodha,
there are 2 types of orders covered here market order and bracket order.
Zerodha Kite Connect - Place Order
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

def placeMarketOrder(symbol,buy_sell,quantity):    
    # Place an intraday market order on NSE
    if buy_sell == "buy":
        t_type=kite.TRANSACTION_TYPE_BUY
    elif buy_sell == "sell":
        t_type=kite.TRANSACTION_TYPE_SELL
    kite.place_order(tradingsymbol=symbol,
                    exchange=kite.EXCHANGE_NSE,
                    transaction_type=t_type,
                    quantity=quantity,
                    order_type=kite.ORDER_TYPE_MARKET,
                    product=kite.PRODUCT_MIS,
                    variety=kite.VARIETY_REGULAR)



def placeBracketOrder(symbol,buy_sell,quantity,atr,price):    
    # Place an intraday market order on NSE
    # Bracket order is a type of order that allows you to set a target and stop loss
    # Bracket order has to be limnit order, so we set a low price threshold
    # atr is the average true range, which is used to set the squareoff and stoploss    
    if buy_sell == "buy":
        t_type=kite.TRANSACTION_TYPE_BUY
    elif buy_sell == "sell":
        t_type=kite.TRANSACTION_TYPE_SELL
    kite.place_order(tradingsymbol=symbol,
                    exchange=kite.EXCHANGE_NSE,
                    transaction_type=t_type,
                    quantity=quantity,
                    order_type=kite.ORDER_TYPE_LIMIT,
                    price=price, #BO has to be a limit order, set a low price threshold
                    product=kite.PRODUCT_MIS,
                    #variety=kite.VARIETY_BO,
                    squareoff=int(6*atr), 
                    stoploss=int(3*atr), 
                    trailing_stoploss=2)


# Example usage & fetching data by calling fetchOHLC function 
#placeBracketOrder("IGL","buy",1,2,205)

# placeMarketOrder("IGL","sell",1)
#placeMarketOrder("IGL","buy",1)

# Fetch quote details
quote = kite.quote("NSE:IGL")
print(quote)


# Fetch last trading price of an instrument
ltp = kite.ltp("NSE:IGL")
print(ltp)

# Fetch order details
orders = kite.orders()
print(orders)

# Fetch position details
positions = kite.positions()
print(positions)

# Fetch holding details
holdings = kite.holdings()
print(holdings)


