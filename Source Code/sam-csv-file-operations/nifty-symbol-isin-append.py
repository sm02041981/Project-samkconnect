"""
this is a program to append Symbol and ISIN Code to Nifty 200 CSV files located in a specified folder. It reads a CSV file containing
the Nifty 200 list, matches the symbols with the filenames, and adds the corresponding Symbol and ISIN Code as new columns in each file.

"""
import os
import pandas as pd

# Paths
folder_path = "D:\\Sam-Algo-Nov25\\Project-samkconnect\\Source Data\\Nifty-200-5minutes"
csv_path = "D:\\Sam-Algo-Nov25\\Project-samkconnect\\Source Data\\NSE_Instruments\\ind_nifty200list.csv"

# Load the Nifty 200 list
nifty_df = pd.read_csv(csv_path)

# Ensure columns exist
if 'Symbol' not in nifty_df.columns or 'ISIN Code' not in nifty_df.columns:
    raise ValueError("CSV must contain 'Symbol' and 'ISIN Code' columns.")

# Iterate through files in the folder
for filename in os.listdir(folder_path):
    if filename.endswith(".csv"):  # process only CSV files
        # Extract name before '-'
        base_name = filename.split('-')[0].strip()

        # Check if base_name exists in Symbol column
        match = nifty_df[nifty_df['Symbol'] == base_name]

        if not match.empty:
            symbol = match['Symbol'].values[0]
            isin_code = match['ISIN Code'].values[0]

            # Read the file
            file_path = os.path.join(folder_path, filename)
            df = pd.read_csv(file_path)

            # Add new columns
            df.insert(0, 'Symbol', symbol)
            df.insert(1, 'ISIN Code', isin_code)

            # Save updated file
            df.to_csv(file_path, index=False)
            print(f"Updated file: {filename} with Symbol={symbol}, ISIN={isin_code}")
        else:
            print(f"No match found for {base_name}")