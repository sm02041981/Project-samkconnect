"""
This is the 1st program to run to generate access token automatically using TOTP.
Final Program created on 12th Nov and it is to generate request & Access token automatically using TOTP
@author: Sourabh Malhotra
@date: 12-Nov-25
Zerodha kiteconnect automated authentication with use of TOTP and Google authenticator
I have enabled TOTP on Zerodha app and also downloaded and 
enabled TOTP via google authenticator on my iphone

"""

# -*- coding: utf-8 -*-
"""
Zerodha kiteconnect automated authentication
"""

from kiteconnect import KiteConnect
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
from pyotp import TOTP
from selenium.common.exceptions import StaleElementReferenceException
from time import sleep


cwd = os.chdir("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config")



def sautologin():
    token_path = "D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\myapi-rmfin1.txt"
    key_secret = open(token_path,'r').read().split()
    kite = KiteConnect(api_key=key_secret[0])
    service = webdriver.chrome.service.Service("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\chromedriver")
    service.start()
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options = options.to_capabilities()
    options = Options()
    
    driver = webdriver.Chrome(options=options)
    
    #driver.get(kite.login_url())
    #driver.implicitly_wait(15)
    #username = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[1]/input')
    #password = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[2]/input')
    #username.send_keys(key_secret[2])
    #password.send_keys(key_secret[3])
    #driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[4]/button').click()
    #pin = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[1]/input')
    #totp = TOTP(key_secret[4])
    #token = totp.now()
    #pin.send_keys(token)
    #driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[2]/button').click()
    #time.sleep(15)


    driver.get(kite.login_url())
    driver.implicitly_wait(15)

    # Use IDs or NAME attributes instead of absolute XPath
    username = driver.find_element(By.ID, "userid")       # Example: id="userid"
    password = driver.find_element(By.ID, "password")     # Example: id="password"

    username.send_keys(key_secret[2])
    password.send_keys(key_secret[3])

    # Click login button
    #driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[4]/button').click()
    
    # Wait for PIN input to appear
    wait = WebDriverWait(driver, 10)
    pin = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[1]/input')
    #pin = wait.until(EC.presence_of_element_located((By.ID, "pin")))  # Example: id="pin"

    # Generate TOTP and enter PIN
    totp = TOTP(key_secret[4])
    token = totp.now()
    try:
        pin.send_keys(token)
    except StaleElementReferenceException:
        print("PIN field went stale, refinding element...")
        pin = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[1]/input')
        pin.send_keys(token)
    """
    # Click continue button
    for attempt in range(3):
        try:
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            break
        except StaleElementReferenceException:
            print("Element went stale, retrying...")
            time.sleep(2)  
    """
    sleep(15)

    #deriving request token from redirected url after successful login
    request_token=driver.current_url.split('request_token=')[1][:32]
    with open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\request_token.txt", 'w') as the_file:
        the_file.write(request_token)
    driver.quit()

sautologin()

#generating and storing access token - valid till 6 am the next day
request_token = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\request_token.txt",'r').read()
key_secret = open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\myapi-rmfin1.txt",'r').read().split()
kite = KiteConnect(api_key=key_secret[0])
data = kite.generate_session(request_token, api_secret=key_secret[1])
with open("D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Sam Config\\access_token.txt", 'w') as file:
        file.write(data["access_token"])    
print("Access token generated and stored successfully.", data["access_token"])
# KiteConnect instance with access token

