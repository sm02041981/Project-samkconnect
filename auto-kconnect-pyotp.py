"""
Zerodha kiteconnect automated authentication with use of TOTP and Google authenticator
I have enabled TOTP on Zerodha app and also downloaded and 
enabled TOTP via google authenticator on my iphone

@author: Sourabh Malhotra
"""

from kiteconnect import KiteConnect
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import os
from pyotp import TOTP


cwd = os.chdir("D:\\Sam-AlgoQuant\\Project-samkconnect")

def sautologin():
    token_path = "myapi-rmfin1.txt"
    key_secret = open(token_path,'r').read().split()
    kite = KiteConnect(api_key=key_secret[0])
    driver = webdriver.Chrome()
    driver.get(kite.login_url())
    driver.implicitly_wait(10)
    username = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[1]/input')
    password = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[2]/input')
    username.send_keys(key_secret[2])
    password.send_keys(key_secret[3])
    driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div/div/div[2]/form/div[4]/button').click()
    pin = driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[1]/input')
    totp = TOTP(key_secret[4])
    token = totp.now()
    pin.send_keys(token)
    driver.find_element(By.XPATH,'/html/body/div[1]/div/div[2]/div[1]/div[2]/div/div[2]/form/div[2]/button').click()
    time.sleep(20)
    print("hello buddy", driver.current_url)
    
    request_token=driver.current_url.split('request_token=')[1][:32]
    with open('request_token.txt', 'w') as the_file:
        the_file.write(request_token)
    print(request_token)    
    #generating and storing access token - valid till 6 am the next day
    request_token = open("request_token.txt",'r').read()
    key_secret = open("myapi-rmfin1.txt",'r').read().split()
    kite = KiteConnect(api_key=key_secret[0])
    data = kite.generate_session(request_token, api_secret=key_secret[1])
    with open('access_token.txt', 'w') as file:
        file.write(data["access_token"])
    print("hello", data["access_token"])
        
    driver.quit()

sautologin()
