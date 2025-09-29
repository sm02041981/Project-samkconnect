import pandas as pd

# Read CSV file (replace with your actual file path)
df = pd.read_csv("D:\\Sam-AlgoQuant\\Project-samkconnect\\NIFTY50-day-OHLC-Jan1990_14082025.csv")

# Ensure required columns exist
if not {'year','day', 'high', 'low'}.issubset(df.columns):
    raise ValueError("CSV must contain 'year','day', 'High', and 'Low' columns.")

# Compute High-Low difference
df['High_Low_Diff'] = df['high'] - df['low']

# Compute Open-Close difference
df['Open_Close_Diff'] = df['close'] - df['open']
pd.grouped_HL = df.groupby(['year','day'])['High_Low_Diff'].agg(['mean', 'max', 'min', 'std', 'count'])
print("Analysis High_Low_Diff grouped by 5 mins candle:")
print(pd.grouped_HL)
pd.grouped_OC = df.groupby(['year','day'])['Open_Close_Diff'].agg(['mean', 'max', 'min', 'std', 'count'])
print("Analysis Open_Close_Diff grouped by 5 mins candle:")
print(pd.grouped_OC)



# Write data to a new CSV file
output_file = "D:\\Sam-AlgoQuant\\Project-samkconnect\\NIFTY50-HLAnalysis-day_14082025.csv"
pd.grouped_HL.to_csv(output_file, index=True)

# Write data to a new CSV file
output_file2 = "D:\\Sam-AlgoQuant\\Project-samkconnect\\NIFTY50-OCAnalysis-day_14082025.csv"
pd.grouped_OC.to_csv(output_file2, index=True)

df = df.sort_values('date')

#code to calculate 1st stddev  & 2nd stddev on Nifty50 daily data
# Calculate mean and standard deviation
mean_price = df['close'].mean()
stddev = df['close'].std()
print(mean_price)
print(stddev)


# Calculate 1st and 2nd standard deviation bands
df['+1_STDDEV'] = mean_price + stddev
df['-1_STDDEV'] = mean_price - stddev
df['+2_STDDEV'] = mean_price + 2 * stddev
df['-2_STDDEV'] = mean_price - 2 * stddev

# Optional: Add deviation from mean for each row
df['Deviation'] = df['close'] - mean_price

# Write data to a new CSV file
output_file1 = "D:\\Sam-AlgoQuant\\Project-samkconnect\\NIFTY50-OCAnalysis-day_14082025-stddev.csv"
df.to_csv(output_file1, index=True)



