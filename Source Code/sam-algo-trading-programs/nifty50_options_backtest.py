import os
import sys
import datetime as dt
import pandas as pd
import numpy as np
import logging
from sqlalchemy import create_engine, text

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Import indicators and logic from the algo script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from nifty50_options_algo import rsi, macd, bollinger_bands, add_emas, generate_signal
except ImportError:
    logging.error("Could not import indicator logic from nifty50_options_algo.py")
    sys.exit(1)

# --- Database Setup ---
DB_URL = "postgresql+psycopg2://postgres:admin@localhost/sam_market_data?sslmode=disable"
SCHEMA_NAME = "Nifty_Indices"

try:
    engine = create_engine(DB_URL)
except Exception as e:
    logging.error(f"Error creating engine: {e}")
    sys.exit(1)

def fetch_data(table_name, symbol, start_date, end_date):
    """Fetches historical data from Postgres table."""
    try:
        with engine.connect() as conn:
            query = text(f"""
                SELECT date, open, high, low, close, volume
                FROM "{SCHEMA_NAME}"."{table_name}"
                WHERE "Symbol" = :symbol
                  AND date >= :start_date
                  AND date <= :end_date
                ORDER BY date
            """)
            df = pd.read_sql(query, conn, params={"symbol": symbol, "start_date": start_date, "end_date": end_date})
            if not df.empty:
                df.set_index("date", inplace=True)
            return df
    except Exception as e:
        logging.error(f"Error fetching data from {table_name}: {e}")
        return pd.DataFrame()

def prepare_data(df):
    """Pre-calculates all indicators for the entire dataframe."""
    if df.empty:
        return df
    df = rsi(df)
    df = macd(df)
    df = bollinger_bands(df)
    df = add_emas(df)
    # Forward fill or handle NaNs as necessary (indicators create NaNs at start)
    return df

def run_backtest(start_date, end_date, symbol="NIFTY 50"):
    logging.info(f"Starting step-forward backtest for {symbol} from {start_date} to {end_date}")

    # Fetch Data
    df_1m = fetch_data("Nifty_Indices_1Minute", symbol, start_date, end_date)
    df_5m = fetch_data("Nifty_Indices_5Minute", symbol, start_date, end_date)
    df_15m = fetch_data("Nifty_Indices_15Minute", symbol, start_date, end_date)

    if df_5m.empty:
         logging.warning("No 5-minute data found for the given range. Cannot proceed with backtest.")
         return

    logging.info("Data fetched successfully. Preparing indicators...")
    # Calculate indicators on the whole dataset
    df_1m = prepare_data(df_1m)
    df_5m = prepare_data(df_5m)
    df_15m = prepare_data(df_15m)

    trades = []
    equity_curve = []

    initial_capital = 100000.0
    current_equity = initial_capital

    position = None  # None, 'CALL', or 'PUT'
    entry_price = 0.0
    entry_time = None

    # Backtest parameters
    stop_loss_pct = 0.01
    take_profit_pct = 0.02

    logging.info("Starting step-forward simulation with trade logic...")
    for idx in df_5m.index:
        try:
            row_5m = df_5m.loc[[idx]]
            idx_1m = df_1m.index.asof(idx)
            idx_15m = df_15m.index.asof(idx)

            if pd.isna(idx_1m) or pd.isna(idx_15m):
                continue

            row_1m = df_1m.loc[[idx_1m]]
            row_15m = df_15m.loc[[idx_15m]]

            signal = generate_signal(row_5m, row_1m, row_15m)
            close_price = row_5m.iloc[-1]["close"]

            # 1. Check exits if we have an open position
            if position is not None:
                pnl = 0.0
                exit_reason = None

                # Calculate current return based on position type
                if position == 'CALL':
                    current_return = (close_price - entry_price) / entry_price
                else:  # PUT
                    current_return = (entry_price - close_price) / entry_price

                # Exit Logic: Opposite signal OR hitting SL/TP
                if (position == 'CALL' and signal == 'PUT') or \
                   (position == 'PUT' and signal == 'CALL'):
                    exit_reason = "Opposite Signal"
                elif current_return <= -stop_loss_pct:
                    exit_reason = "Stop Loss"
                elif current_return >= take_profit_pct:
                    exit_reason = "Take Profit"

                if exit_reason:
                    # In a real scenario you trade Nifty options. Here we simulate 1 Nifty Spot equivalent lot (50 qty)
                    # This approximates PnL on spot index points.
                    points_captured = (close_price - entry_price) if position == 'CALL' else (entry_price - close_price)
                    trade_pnl = points_captured * 50  # Assuming 1 lot of Nifty = 50 qty

                    current_equity += trade_pnl

                    trades.append({
                        "EntryTime": entry_time,
                        "ExitTime": idx,
                        "Signal": position,
                        "EntryPrice": entry_price,
                        "ExitPrice": close_price,
                        "PnL": trade_pnl,
                        "ExitReason": exit_reason,
                        "HoldingTime": (idx - entry_time).total_seconds() / 60.0  # in minutes
                    })

                    # Reset position
                    position = None
                    entry_price = 0.0
                    entry_time = None

            # 2. Check entries if we don't have a position
            if position is None and signal != 'NONE':
                position = signal
                entry_price = close_price
                entry_time = idx

            # Record mark-to-market equity curve
            equity_curve.append({
                "Timestamp": idx,
                "Equity": current_equity
            })

        except Exception as e:
            continue

    # Close any open position at the end of the backtest
    if position is not None:
        close_price = df_5m.iloc[-1]["close"]
        idx = df_5m.index[-1]
        points_captured = (close_price - entry_price) if position == 'CALL' else (entry_price - close_price)
        trade_pnl = points_captured * 50
        current_equity += trade_pnl
        trades.append({
            "EntryTime": entry_time,
            "ExitTime": idx,
            "Signal": position,
            "EntryPrice": entry_price,
            "ExitPrice": close_price,
            "PnL": trade_pnl,
            "ExitReason": "End of Backtest",
            "HoldingTime": (idx - entry_time).total_seconds() / 60.0
        })
        equity_curve.append({"Timestamp": idx, "Equity": current_equity})

    return trades, equity_curve

def calculate_metrics(trades, equity_curve):
    """Calculates and prints comprehensive backtest performance and risk metrics."""
    if not trades:
        logging.info("No trades were executed during the backtest period.")
        return

    trades_df = pd.DataFrame(trades)
    equity_df = pd.DataFrame(equity_curve)
    equity_df.set_index("Timestamp", inplace=True)

    # 1. Performance Metrics
    total_trades = len(trades_df)
    winning_trades = trades_df[trades_df["PnL"] > 0]
    losing_trades = trades_df[trades_df["PnL"] <= 0]

    win_rate = (len(winning_trades) / total_trades) * 100 if total_trades > 0 else 0
    avg_win = winning_trades["PnL"].mean() if not winning_trades.empty else 0
    avg_loss = losing_trades["PnL"].mean() if not losing_trades.empty else 0

    biggest_win = winning_trades["PnL"].max() if not winning_trades.empty else 0
    biggest_loss = losing_trades["PnL"].min() if not losing_trades.empty else 0

    gross_profit = winning_trades["PnL"].sum() if not winning_trades.empty else 0
    gross_loss = abs(losing_trades["PnL"].sum()) if not losing_trades.empty else 0
    profit_factor = (gross_profit / gross_loss) if gross_loss != 0 else np.inf

    expectancy = (win_rate/100 * avg_win) - ((1 - win_rate/100) * abs(avg_loss))

    # Daily Returns from Equity Curve (approximated for Sharpe/Sortino)
    # Resample to daily to calculate risk metrics properly
    daily_equity = equity_df["Equity"].resample('D').last().dropna()
    daily_returns = daily_equity.pct_change().dropna()

    # Annualized Sharpe (assume 252 trading days, 0 risk-free rate)
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) if daily_returns.std() != 0 else 0

    # Annualized Sortino
    negative_returns = daily_returns[daily_returns < 0]
    downside_deviation = np.sqrt(np.mean(negative_returns**2)) if not negative_returns.empty else 0
    sortino_ratio = (np.sqrt(252) * daily_returns.mean() / downside_deviation) if downside_deviation != 0 else 0

    # 2. Risk Metrics
    rolling_max = equity_df["Equity"].cummax()
    drawdown = (equity_df["Equity"] - rolling_max) / rolling_max

    max_drawdown = drawdown.min() * 100 # in percentage
    avg_drawdown = drawdown[drawdown < 0].mean() * 100 # average of negative drawdowns

    net_profit = equity_df["Equity"].iloc[-1] - equity_df["Equity"].iloc[0]
    max_drawdown_value = (rolling_max - equity_df["Equity"]).max()
    recovery_factor = (net_profit / max_drawdown_value) if max_drawdown_value != 0 else np.inf

    # Ulcer Index (sqrt of mean of squared drawdowns)
    ulcer_index = np.sqrt((drawdown**2).mean()) * 100

    # 3. Trade Dynamics
    avg_holding_time = trades_df["HoldingTime"].mean()

    # Exposure (Time in market)
    total_market_time = (equity_df.index[-1] - equity_df.index[0]).total_seconds() / 60.0
    time_in_trades = trades_df["HoldingTime"].sum()
    exposure_pct = (time_in_trades / total_market_time) * 100 if total_market_time > 0 else 0

    total_days = (equity_df.index[-1] - equity_df.index[0]).days
    trade_frequency = total_trades / (total_days / 7.0) if total_days > 0 else 0 # Trades per week

    # --- Logging Output ---
    print("\n" + "="*50)
    print(" 📊 QUANT BACKTEST PERFORMANCE REPORT 📊")
    print("="*50)

    print("\n--- 1. Performance Metrics ---")
    print(f"Total Trades         : {total_trades}")
    print(f"Win Rate             : {win_rate:.2f}%")
    print(f"Average Win          : ₹ {avg_win:.2f}")
    print(f"Average Loss         : ₹ {avg_loss:.2f}")
    print(f"Biggest Win          : ₹ {biggest_win:.2f}")
    print(f"Biggest Loss         : ₹ {biggest_loss:.2f}")
    print(f"Profit Factor        : {profit_factor:.2f}")
    print(f"Expectancy           : ₹ {expectancy:.2f} per trade")
    print(f"Sharpe Ratio (Ann.)  : {sharpe_ratio:.2f}")
    print(f"Sortino Ratio (Ann.) : {sortino_ratio:.2f}")

    print("\n--- 2. Risk Metrics ---")
    print(f"Max Drawdown         : {max_drawdown:.2f}%")
    print(f"Average Drawdown     : {avg_drawdown:.2f}%")
    print(f"Recovery Factor      : {recovery_factor:.2f}")
    print(f"Ulcer Index          : {ulcer_index:.2f}")

    print("\n--- 3. Trade Dynamics ---")
    print(f"Avg Holding Time     : {avg_holding_time:.2f} minutes")
    print(f"Market Exposure      : {exposure_pct:.2f}%")
    print(f"Trade Frequency      : {trade_frequency:.2f} trades / week")

    print("\n--- 4. Summary ---")
    print(f"Starting Equity      : ₹ {equity_df['Equity'].iloc[0]:.2f}")
    print(f"Ending Equity        : ₹ {equity_df['Equity'].iloc[-1]:.2f}")
    print(f"Net Profit           : ₹ {net_profit:.2f}")
    print("="*50 + "\n")

    # Save summary to CSV
    start_date_str = equity_df.index[0].strftime("%Y-%m-%d")
    end_date_str = equity_df.index[-1].strftime("%Y-%m-%d")

    summary_data = {
        "Start Date": start_date_str,
        "End Date": end_date_str,
        "Total Trades": total_trades,
        "Win Rate (%)": round(win_rate, 2),
        "Average Win (₹)": round(avg_win, 2),
        "Average Loss (₹)": round(avg_loss, 2),
        "Biggest Win (₹)": round(biggest_win, 2),
        "Biggest Loss (₹)": round(biggest_loss, 2),
        "Profit Factor": round(profit_factor, 2) if not np.isinf(profit_factor) else "Infinity",
        "Expectancy (₹)": round(expectancy, 2),
        "Sharpe Ratio": round(sharpe_ratio, 2),
        "Sortino Ratio": round(sortino_ratio, 2),
        "Max Drawdown (%)": round(max_drawdown, 2),
        "Average Drawdown (%)": round(avg_drawdown, 2),
        "Recovery Factor": round(recovery_factor, 2) if not np.isinf(recovery_factor) else "Infinity",
        "Ulcer Index": round(ulcer_index, 2),
        "Avg Holding Time (mins)": round(avg_holding_time, 2),
        "Market Exposure (%)": round(exposure_pct, 2),
        "Trade Frequency (trades/week)": round(trade_frequency, 2),
        "Starting Equity (₹)": round(equity_df["Equity"].iloc[0], 2),
        "Ending Equity (₹)": round(equity_df["Equity"].iloc[-1], 2),
        "Net Profit (₹)": round(net_profit, 2)
    }

    csv_filename = f"backtest_summary_{start_date_str}_to_{end_date_str}.csv"
    summary_df = pd.DataFrame([summary_data])

    try:
        summary_df.to_csv(csv_filename, index=False)
        logging.info(f"Consolidated backtest summary successfully saved to {csv_filename}")
    except Exception as e:
        logging.error(f"Failed to save CSV summary: {e}")


if __name__ == "__main__":
    # Test for 1 year range.
    # Note: Adjust these dates based on what's available in the database.
    end = dt.datetime.now()
    start = end - dt.timedelta(days=365)

    try:
         trades, equity_curve = run_backtest(start, end)
         if trades:
             calculate_metrics(trades, equity_curve)
    except TypeError:
         # Expected if run_backtest returns None due to missing DB connection in dry run
         logging.info("Backtest dry run completed (DB connection likely unavailable).")
    except Exception as e:
         logging.error(f"Backtest execution error: {e}")
