# -*- coding: utf-8 -*-
"""
@Author: Sourabh Malhotra
@Date: 12-Nov-2025
This script fetches historical data for all Nifty 200 components from Zerodha's Kite Connect API
and stores it in CSV files for different timeframes.
"""

from kiteconnect import KiteConnect
import logging
import os
import datetime as dt
import pandas as pd
import time
import requests
from bs4 import BeautifulSoup

def get_nifty_200_symbols():
    """
    Scrapes the Nifty 200 components list from smart-investing.in.
    NOTE: This implementation is brittle and may break if the website's HTML structure changes.
    A more robust solution would be to use an official API or a more reliable data source.
    """
    url = "https://www.smart-investing.in/indices-bse-nse.php?index=NIFTY200"
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.select('a[href*="main.php?Company="]')
        symbols = [link.text.strip().replace(' ', '').replace('&', '_').upper() for link in links]
        # Custom mappings for symbols that don't match the trading symbol
        symbol_mappings = {
            "360ONEWAMLTD": "360ONE",
            "ADANIENERGYSOLUTIONSLTD": "ADANIENSOL",
            "ADANIPORTSANDSPECIALECO": "ADANIPORTS",
            "ADITYABIRLACAPITALLTD": "ABCAPITAL",
            "APLAPOLLOTUBESLTD": "APLAPOLLO",
            "APOLLOHOSPITALSENTERPRIS": "APOLLOHOSP",
            "AUSMALLFINANCEBANKLTD": "AUFIN",
            "AVENUESUPERMARTSLTD": "DMART",
            "BAJAJAUTO": "BAJAJ-AUTO",
            "BAJAJHOLDINGS_INVESTMENTLTD": "BAJAJHLDNG",
            "BALKRISHNAINDUSTRIESLTD": "BALKRISIND",
            "BANDHANBANKLTD": "BANDHANBNK",
            "BANKOFBARODA": "BANKBARODA",
            "BANKOFINDIA": "BANKINDIA",
            "BATAINDIALTD": "BATAINDIA",
            "BERGEPAINTSINDLTD": "BERGEPAINT",
            "BHARATDYNAMICSLTD": "BDL",
            "BHARATELECTRONICSLTD": "BEL",
            "BHARATFORGELTD": "BHARATFORG",
            "BHARATHEAVY ELECTRICALSLTD": "BHEL",
            "BHARATPETROLEUMCORPNLT": "BPCL",
            "BHARTIAIRTELLTD": "BHARTIARTL",
            "BIOCONLTD": "BIOCON",
            "BOSCHLTD": "BOSCHLTD",
            "BRITANNIAINDUSTRIESLTD": "BRITANNIA",
            "BSELTD": "BSE",
            "CANARABANK": "CANBK",
            "CGPOWER_INDUSTRIALSOLUTI": "CGPOWER",
            "CHOLAMANDALAMINVESTMENT_F": "CHOLAFIN",
            "CIPLALTD": "CIPLA",
            "COALINDIALTD": "COALINDIA",
            "COCHINSHIPYARDLTD": "COCHINSHIP",
            "COFORGELTD": "COFORGE",
            "COLGATEPALMOLIVE(INDIA)L": "COLPAL",
            "CONTAINERCORPORATIONOFI": "CONCOR",
            "COROMANDELINTERNATIONALL": "COROMANDEL",
            "CUMMINSINDIALTD": "CUMMINSIND", "DABURINDIALTD": "DABUR",
            "DALMIABHARATLTD": "DALBHARAT", "DEEPAKNITRITELTD": "DEEPAKNTR",
            "DELHIVERYLTD": "DELHIVERY", "DIVISLABORATORIESLTD": "DIVISLAB",
            "DIXONTECHNOLOGIES(INDIA)": "DIXON", "DRLALPATHLABSLTD": "LALPATHLAB",
            "DRREDDYSLABORATORIESLTD": "DRREDDY", "EICHERMOTORSLTD": "EICHERMOT",
            "ESCORTSKUBOTALTD": "ESCORTS", "EXIDEINDUSTRIESLTD": "EXIDEIND",
            "FSNECOMMERCEVENTURESLTD": "NYKAA", "THEFEDERALBANKLTD": "FEDERALBNK",
            "FERTILISERS_CHEMICALSTRA": "FACT", "FORTISHEALTHCARELTD": "FORTIS",
            "GAIL(INDIA)LTD": "GAIL", "GLANDPHARMALTD": "GLAND", "GLENMARKPHARMACEUTICALSLT": "GLENMARK",
            "GMRAIRPORTSINFRASTRUCTUR": "GMRINFRA", "GODREJCONSUMERPRODUCTSL": "GODREJCP",
            "GODREJPROPERTIESLTD": "GODREJPROP", "GRASIMINDUSTRIESLTD": "GRASIM",
            "GUJARATGASLTD": "GUJGASLTD", "HAVELLSINDLTD": "HAVELLS", "HCLTECHNOLOGIESLTD": "HCLTECH",
            "HDFCASSETMANAGEMENTCOMPA": "HDFCAMC", "HDFCBANKLTD": "HDFCBANK",
            "HDFCLIFEINSURANCECOLTD": "HDFCLIFE", "HEROMOTOCORPLTD": "HEROMOTOCO",
            "HINDALCOINDUSTRIESLTD": "HINDALCO", "HINDUSTANAERONAUTICSLTD": "HAL",
            "HINDUSTANPETROLEUMCORPN": "HINDPETRO", "HINDUSTANUNILEVERLTD": "HINDUNILVR",
            "HINDUSTANZINCLTD": "HINDZINC", "HITACHIENERGYSYSTEMS(IND": "HPP",
            "ICICIBANKLTD": "ICICIBANK", "ICICILOMBARDGENERALINSUR": "ICICIGI",
            "ICICIPRUDENTIALLIFEINSU": "ICICIPRULI", "IDFCFIRSTBANKLTD": "IDFCFIRSTB",
            "INDIANENERGYEXCHANGELTD": "IEX", "THEINDIANHOTELSCOMPLTD": "INDHOTEL",
            "INDIANOILCORPNLTD": "IOC", "INDIANRAILWAYCATERING_TO": "IRCTC",
            "INDIANRAILWAYFINANCECOR": "IRFC", "INDUSINDBANKLTD": "INDUSINDBK",
            "INDUSTOWERSLTD": "INDUSTOWER", "INFOEDGE(INDIA)LTD": "NAUKRI",
            "INFOSYSLTD": "INFY", "INTERGLOBEAVIATIONLTD": "INDIGO",
            "IPCALABORATORIESLTD": "IPCALAB", "JSWENERGYLTD": "JSWENERGY",
            "JSWSTEELLTD": "JSWSTEEL", "JINDALSTEEL_POWERLTD": "JINDALSTEL",
            "JIOFINANCIALSERVICESLTD": "JIOFIN", "JUBILANTFOODWORKSLTD": "JUBLFOOD",
            "KALYANJEWELLERSINDLTD": "KALYANKJIL", "KPITTECHNOLOGIESLTD": "KPITTECH",
            "KOTAKMAHINDRABANKLTD": "KOTAKBANK", "L_TFINANCELTD": "L&TFH",
            "LARSEN_TOUBROTECHNOLOGY": "LTTS", "LIFEINSURANCECORPNLTD": "LICI",
            "LTIMINDTREELTD": "LTIM", "LARSEN_TOUBROLTD": "LT",
            "LUPINLTD": "LUPIN", "MRFLTD": "MRF", "MANKINDPHARMALTD": "MANKIND",
            "MARICOLTD": "MARICO", "MARUTISUZUKIINDLTD": "MARUTI",
            "MAXFINANCIALSERVICESLTD": "MFSL", "MAXHEALTHCAREINSTITUTELT": "MAXHEALTH",
            "MAZAGONDOCKSHIPBUILDERS": "MAZDOCK", "SAMVARDHANAMOTHERSONINTER": "MOTHERSON",
            "MPHASISLTD": "MPHASIS", "MUTHOOTFINANCELTD": "MUTHOOTFIN",
            "NMDCLTD": "NMDC", "NTPCLTD": "NTPC",
            "NATIONALALUMINIUMCOMPAN": "NATIONALUM", "NAVINFLUORINEINTERNATIO": "NAVINFLUOR",
            "NESTLEINDLTD": "NESTLEIND", "NHPCLTD": "NHPC",
            "OBEROIREALTYLTD": "OBEROIRLTY", "OIL_NATURALGASCORPNLTD": "ONGC",
            "OILINDLTD": "OIL", "ONE97COMMUNICATIONSLTD": "PAYTM",
            "ORACLEFINANCIALSERVICES": "OFSS", "PAGEINDUSTRIESLTD": "PAGEIND",
            "PATANJALIFOODSLTD": "PATANJALI", "PERSISTENTSYSTEMSLTD": "PERSISTENT",
            "PETRONETLNGLTD": "PETRONET", "PIDILITEINDUSTRIESLTD": "PIDILITIND",
            "PIINDUSTRIESLTD": "PIIND", "PUNJABNATIONALBANK": "PNB",
            "PBFINTECHLTD": "POLICYBZR", "POLYCABINDLTD": "POLYCAB",
            "POONAWALLAFINCORPLTD": "POONAWALLA", "POWERFINANCECORPNLTD": "PFC",
            "POWERGRIDCORPNLTD": "POWERGRID", "PRESTIGEESTATESPROJECTSL": "PRESTIGE",
            "RAILVIKASNIGAMLTD": "RVNL", "RECLTD": "RECLTD",
            "RELIANCEINDUSTRIESLTD": "RELIANCE", "SBICARDS_PAYMENTSERVIC": "SBICARD",
            "SBILIFEINSURANCECOLTD": "SBILIFE", "SRFLTD": "SRF",
            "STEELAUTHORITYOFLTD": "SAIL", "SAMVARDHANAMOTHERSONINT": "SAMVRDHN",
            "SANOFIINDLTD": "SANOFI", "SHREECEMENTLTD": "SHREECEM",
            "SHRIRAMFINANCELTD": "SHRIRAMFIN", "SIEMENSLTD": "SIEMENS",
            "SOLARINDUSTRIESINDLTD": "SOLARINDS", "SONABLWPRECISIONFORGINGS": "SONACOMS",
            "STATEBANKOFINDIA": "SBIN", "SUNPHARMACEUTICALINDUSTR": "SUNPHARMA",
            "SUPREMEINDUSTRIESLTD": "SUPREMEIND", "SUZLONENERGYLTD": "SUZLON",
            "SYNGENEINTERNATIONALLTD": "SYNGENE", "TVSMOTORCOMPLTD": "TVSMOTOR",
            "TATACHEMICALSLTD": "TATACHEM", "TATACOMMUNICATIONSLTD": "TATACOMM",
            "TATACONSULTANCYSERVICES": "TCS", "TATACONSUMERPRODUCTSLTD": "TATACONSUM",
            "TATAELXSILTD": "TATAELXSI", "TATAMOTORSLTD": "TATAMOTORS",
            "TATAPOWERCOMPLTD": "TATAPOWER", "TATASTEELLTD": "TATASTEEL",
            "TATATECHNOLOGIESLTD": "TATATECH", "TECHMAHINDRALTD": "TECHM",
            "THEPHOENIXMILLSLTD": "PHOENIXLTD", "TITANCOMPLTD": "TITAN",
            "TORRENTPOWERLTD": "TORNTPOWER", "TORRENTPHARMACEUTICALSLT": "TORNTPHARM",
            "TRENTLTD": "TRENT", "TUBEINVESTMENTSOFINDLTD": "TIINDIA",
            "ULTRATECHCEMENTLTD": "ULTRACEMCO", "UNIONBANKOFINDIA": "UNIONBANK",
            "UPL": "UPL", "VARUNBEVERAGESLTD": "VBL", "VEDANTALTD": "VEDL",
            "VODAFONEIDEALTD": "IDEA", "VOLTASLTD": "VOLTAS", "WIPROLTD": "WIPRO",
            "YESBANKLTD": "YESBANK", "ZEEENTERTAINMENTENTERPRI": "ZEEL",
            "ZOMATOLTD": "ZOMATO", "ZYDUSLIFESCIENCESLTD": "ZYDUSLIFE"
        }
        return [symbol_mappings.get(s, s) for s in symbols]
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching Nifty 200 components: {e}")
        return []

def instrumentLookup(instrument_df, symbol):
    """
    Looks up instrument token for a given script from instrument dump.
    """
    try:
        return instrument_df[instrument_df.tradingsymbol == symbol].instrument_token.values[0]
    except IndexError:
        return -1

def fetchOHLC(kite, ticker, inception_date, interval, instrument_df):
    """
    Extracts historical data and outputs it in the form of a DataFrame.
    """
    instrument = instrumentLookup(instrument_df, ticker)
    if instrument == -1:
        logging.warning(f"Could not find instrument token for {ticker}")
        return None

    from_date = dt.datetime.strptime(inception_date, '%d-%m-%Y')
    to_date = dt.date.today()
    data_list = []

    if interval == "day":
        delta = 2000
    elif interval in ["5minute", "15minute"]:
        delta = 60
    else:
        delta = 100

    while True:
        if from_date.date() >= (dt.date.today() - dt.timedelta(delta)):
            try:
                data_list.append(pd.DataFrame(kite.historical_data(instrument, from_date, dt.date.today(), interval)))
            except Exception as e:
                logging.error(f"Error fetching data for {ticker}: {e}")
            break
        else:
            to_date = from_date + dt.timedelta(delta)
            try:
                data_list.append(pd.DataFrame(kite.historical_data(instrument, from_date, to_date, interval)))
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

def main():
    """
    Main function to fetch and store Nifty 200 components data.
    """
    logging.basicConfig(level=logging.INFO)

    # Generate trading session
    # Before running this script, you need to generate an access token.
    # 1. Run the `generate_access_token.py` script.
    # 2. This will open a login page in your web browser.
    # 3. Log in with your Zerodha credentials.
    # 4. You will be redirected to a URL containing the request token.
    # 5. Copy the request token from the URL and paste it into the console.
    # 6. The script will generate an access token and save it to `access_token.txt`.
    try:
        #access_token = open("access_token.txt",'r').read()
        #key_secret = open("api_keys.txt",'r').read().split()
        access_token = open("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Sam Config\\access_token.txt",'r').read()
        key_secret = open("D:\\Sam-Algo-Nov25\\Project-samkconnect\\Sam Config\\myapi-rmfin1.txt",'r').read().split()
    except FileNotFoundError as e:
        logging.error(f"Error reading credentials: {e}. Please ensure 'access_token.txt' and 'api_keys.txt' are present.")
        return

    kite = KiteConnect(api_key=key_secret[0])
    kite.set_access_token(access_token)

    #get instrument dump
    try:
        instrument_dump = kite.instruments("NSE")
        instrument_df = pd.DataFrame(instrument_dump)
        instrument_df.to_csv("NSE_Instruments.csv", index=False)
    except Exception as e:
        logging.error(f"Error fetching instrument dump: {e}")
        return

    nifty_200_symbols = get_nifty_200_symbols()
    if not nifty_200_symbols:
        return

    timeframes = ["5minute", "15minute", "hour", "day"]

    for symbol in nifty_200_symbols:
        for timeframe in timeframes:
            filename = f"{symbol}-{timeframe}-OHLC.csv"
            inception_date = "01-01-1990"
            last_date = None
            file_exists = os.path.exists(filename)

            if file_exists:
                try:
                    existing_df = pd.read_csv(filename)
                    if not existing_df.empty:
                        last_date_str = existing_df['date'].iloc[-1]
                        last_date = pd.to_datetime(last_date_str)

                        if timeframe == 'day':
                            inception_date = (last_date.date() + dt.timedelta(days=1)).strftime('%d-%m-%Y')
                        else:
                            inception_date = last_date.date().strftime('%d-%m-%Y')

                        logging.info(f"File exists for {symbol}-{timeframe}. Last entry: {last_date}. Fetching new data from {inception_date}")
                except (pd.errors.EmptyDataError, KeyError, IndexError, FileNotFoundError):
                    logging.warning(f"Could not read last date from {filename}. Re-downloading all data.")
                    file_exists = False

            logging.info(f"Fetching data for {symbol} with timeframe {timeframe} from {inception_date}")
            data = fetchOHLC(kite, symbol, inception_date, timeframe, instrument_df)

            if data is not None and not data.empty:
                if file_exists and last_date is not None:
                    # The index is already datetime objects from kiteconnect (timezone-aware)
                    data.index = pd.to_datetime(data.index)

                    # Ensure last_date is a pandas Timestamp
                    last_date = pd.to_datetime(last_date)

                    # Make last_date timezone-aware (or convert if already tz-aware)
                    if getattr(last_date, 'tz', None) is None:
                        last_date_aware = last_date.tz_localize('Asia/Kolkata')
                    else:
                        last_date_aware = last_date.tz_convert('Asia/Kolkata')

                    new_data = data[data.index > last_date_aware]

                    if not new_data.empty:
                        new_data.to_csv(filename, mode='a', header=False)
                        logging.info(f"Appended {len(new_data)} new records to {filename}")
                    else:
                        logging.info(f"No new data to append for {symbol}-{timeframe}.")
                else:
                    data.to_csv(filename)
                    logging.info(f"Saved new data to {filename}")

if __name__ == "__main__":
    main()
