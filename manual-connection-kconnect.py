"""
I have created this program to connect to Kite connect of Zerodha.
This is a manual program basically we need few tokecns to connect to Zerodha.
So the flow is as below:
1. you get api_key & api_secrect from Zerodha Kconnect account & that is 
related to myapp you have craeted there. this is static value
2. then you execute kite url command to fetch request token from url after 
adding login details to kite browser page
3. once you have request token then you generate session and get access token.

This program worked well and fetch the data efficiently. We have also created a csv file
Only problem is we have to do entire 4 steps again and again to run this program.

    Connecting to Kite Connect API
    @author - Sam - RMFin
"""
from kiteconnect import KiteConnect
import pandas as pd
  
# Replace with your API key
api_key = "wtmhuajeekfsidfs"
api_secret = "6suayhchtats6zlouhwwggk5dx86s4zt"

# Initialize Kite Connect
kite = KiteConnect(api_key=api_key)
print(kite.login_url())

# Generate request token by logging into Zerodha and authorizing the app
print("Login to Zerodha and authorize the app to get the request token.")
request_token = "4fSLL3I1cyd77yhhra056maM3nxgAxcW"

kite = KiteConnect(api_key=api_key)
    
# Generate session
data = kite.generate_session(request_token,api_secret=api_secret)
# Set access token
kite.set_access_token(data["access_token"])
print("Connected successfully!", data["access_token"])
    
#get dump of all NSE instruments
instrument_dump = kite.instruments("NSE")
instrument_df = pd.DataFrame(instrument_dump)
print(instrument_df)
instrument_df.to_csv("NSE_Instrument.csv",index=False)
