import pandas as pd
import matplotlib.pyplot as plt


# Read CSV file (replace 'nifty_5min.csv' with your actual file path)
df = pd.read_csv("D:\\Sam-AlgoQuant\\Project-samkconnect\\NIFTY50-5MINS-OHLC-Jan1990_12062025.csv")

# Ensure columns exist
if not {'high', 'low'}.issubset(df.columns):
    raise ValueError("CSV must contain 'High' and 'Low' columns.")

# Calculate High-Low difference
df['High_Low_Diff'] = df['high'] - df['low']
print(df['High_Low_Diff'])

# Plot histogram
plt.figure(figsize=(10,6))
plt.hist(df['High_Low_Diff'], bins=100, color='skyblue', edgecolor='black')
plt.title('Histogram of Nifty 50 High-Low Differences (5-min intervals)')
plt.xlabel('High-Low Difference')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()