# -*- coding: utf-8 -*-
"""
IGNORE THIS FILE AS WE HAVE BETTER PROGRAM NAMED: "generate-access-token-kconnect-pyotp.py"

"""
"""
This script generates an access token for the Kite Connect API.
"""

from kiteconnect import KiteConnect
import logging
import os
import webbrowser

def main():
    """
    Main function to generate and save the access token.
    """
    logging.basicConfig(level=logging.INFO)

    try:
        key_secret = open("api_keys.txt",'r').read().split()
    except FileNotFoundError:
        logging.error("Error: 'api_keys.txt' not found. Please create this file with your API key and secret.")
        return

    kite = KiteConnect(api_key=key_secret[0])

    # Generate login URL
    login_url = kite.login_url()
    print(f"Please login to generate a request token: {login_url}")
    webbrowser.open(login_url)

    # Get request token from user
    request_token = input("Enter the request token from the redirected URL: ")

    # Generate access token
    try:
        data = kite.generate_session(request_token, api_secret=key_secret[1])
        access_token = data["access_token"]
        with open("access_token.txt", "w") as f:
            f.write(access_token)
        logging.info("Access token generated and saved to 'access_token.txt'.")
    except Exception as e:
        logging.error(f"Error generating access token: {e}")

if __name__ == "__main__":
    main()
