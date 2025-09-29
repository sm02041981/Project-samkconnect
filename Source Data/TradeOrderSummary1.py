"""- pandas is used for reading and processing CSV data.
- datetime is imported but not directly used (redundant here since pd.to_datetime() is used instead).
 """
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
 
#Defines a class to represent a financial instrument (e.g., a stock)

class Security:


#- Initializes the security with a name.
    def __init__(self, name):
        self.name = name
#- positions stores all buy transactions as tuples.
        self.positions = []  # Each position: (quantity, price, timestamp)
#- daily_pnl tracks realized and unrealized profit/loss per day
        self.daily_pnl = {}  # Key: date string, Value: {'realized': float, 'unrealized_cost': float}

#- Adds a new buy transaction to positions.
    def buy(self, quantity, price, timestamp):
        self.positions.append((quantity, price, timestamp))
#- Prints a confirmation message
        print(f"Bought {quantity} shares of {self.name} at ₹{price} on {timestamp}")

    def sell(self, quantity, price, timestamp):
#- Checks if there are any positions to sell. If not, exits.
        if not self.positions:
            print("No positions to sell.")
            return

#- Initializes profit and quantity counters.
 
        total_profit = 0
        sold_quantity = 0

#- Extracts the date part from the timestamp.
        sell_date = timestamp.split()[0]

#- Iterates through positions using FIFO (first-in-first-out)
        while quantity > 0 and self.positions:
            pos_quantity, pos_price, pos_time = self.positions[0]
            
#- If the position can be fully sold, calculate profit and remove it
            if pos_quantity <= quantity:
                total_profit += (price - pos_price) * pos_quantity
                quantity -= pos_quantity
                sold_quantity += pos_quantity
                self.positions.pop(0)

#- If only part of the position is sold, update the remaining quantity.

            else:
                total_profit += (price - pos_price) * quantity
                sold_quantity += quantity
                self.positions[0] = (pos_quantity - quantity, pos_price, pos_time)
                quantity = 0

#- Updates the realized profit for the sell date
# Update realized PnL
        if sell_date not in self.daily_pnl:
            self.daily_pnl[sell_date] = {'realized': 0, 'unrealized_cost': 0}
        self.daily_pnl[sell_date]['realized'] += total_profit

#- Prints transaction summary and profit

        print(f"Sold {sold_quantity} shares of {self.name} at ₹{price} on {timestamp}")
        print(f"Total Profit: ₹{total_profit}")

    def update_unrealized_cost(self):
        #- Skips if there are no open positions.
        # Group by date of last transaction
        if not self.positions:
            return

        #- Finds the latest transaction date.
        #- Calculates total cost of remaining positions.

        latest_date = max(pos_time.split()[0] for _, _, pos_time in self.positions)
        total_cost = sum(q * p for q, p, _ in self.positions)

        #- Updates unrealized cost for the latest date.

        if latest_date not in self.daily_pnl:
            self.daily_pnl[latest_date] = {'realized': 0, 'unrealized_cost': 0}
        self.daily_pnl[latest_date]['unrealized_cost'] = total_cost

    #- Displays daily profit/loss in a readable format
    def print_daily_pnl(self):
        print(f"\nDaily PnL for {self.name}:")
        for date, pnl in sorted(self.daily_pnl.items()):
            print(f"{date} → Realized: ₹{pnl['realized']:.2f}, Unrealized Cost: ₹{pnl['unrealized_cost']:.2f}")

"""   
 def plot_transactions(self):
        if not self.positions and self.name not in self.daily_pnl:
            print(f"No data to plot for {self.name}")
            return

        buy_dates = []
        buy_prices = []
        sell_dates = []
        sell_prices = []

        # Extract buy transactions
        for qty, price, timestamp in self.positions:
            buy_dates.append(pd.to_datetime(timestamp))
            buy_prices.append(price)

        # Extract sell transactions from daily_pnl
        #for date, pnl in self.daily_pnl.items():
            # We assume sell price is not stored, so we skip plotting sell prices unless tracked separately
        #    pass  # You can extend this to track sell prices if needed
        

        plt.figure(figsize=(10, 5))
        plt.plot(buy_dates, buy_prices, 'go-', label='Buy', markersize=8)
        plt.plot(sell_dates, sell_prices, 'go-', label='Sell', markersize=8)
        plt.title(f"Transaction History for {self.name}")
        plt.xlabel("Date")
        plt.ylabel("Price (₹)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()
"""
class Portfolio:

#- Initializes a dictionary to hold multiple Security objects.
    def __init__(self):
        self.securities = {}

#- Converts time string to a standardized timestamp.
    def process_transaction(self, time_str, txn_type, name, quantity, price):
        timestamp = pd.to_datetime(time_str).strftime('%Y-%m-%d %H:%M:%S')

# - Creates a new Security if it doesn't exist.
        if name not in self.securities:
            self.securities[name] = Security(name)

#- Routes the transaction to the appropriate method.

        if txn_type.lower() == "buy":
            self.securities[name].buy(quantity, price, timestamp)
        elif txn_type.lower() == "sell":
            self.securities[name].sell(quantity, price, timestamp)
        else:
            print(f"Unknown transaction type: {txn_type}")

#- Updates unrealized cost for all securities.

    def finalize_day(self):
        for security in self.securities.values():
            security.update_unrealized_cost()
#- Prints PnL for each security
    def print_all_pnl(self):
        for security in self.securities.values():
            security.print_daily_pnl()
            
            
#    def plot_all_transactions(self):
#        for security in self.securities.values():
#            security.plot_transactions()


#- Reads the CSV file and initializes a portfolio
def process_csv(file_path):
    df = pd.read_csv(file_path)
    portfolio = Portfolio()

#- Iterates through each row and processes the transaction.
    for _, row in df.iterrows():
        portfolio.process_transaction(
            time_str=row['Time'],
            txn_type=row['Type'],
            name=row['Instrument'],
            quantity=int(row['Quantity']),
            price=float(row['Price'])
        )

#- Finalizes the day and prints the results.

    portfolio.finalize_day()
    portfolio.print_all_pnl()
#    portfolio.plot_all_transactions()

   
   
   

#- Run the script with a CSV file containing transaction data
# Example usage
process_csv("D:\\Sam-AlgoQuant\\Project-samkconnect\\TradeOrder29-09-25.csv")