import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ticker_symbol = "TSLA"

ticker = yf.Ticker(ticker_symbol)

historical_data = ticker.history(period= "3y")

prices = historical_data['Close']

historical_data['SMA20'] = prices.rolling(window=20).mean()
historical_data['SMA50'] = prices.rolling(window=50).mean()
historical_data['Position'] = (historical_data['SMA20'] > historical_data['SMA50']).astype(int)
historical_data['Signal'] = historical_data['Position'].diff()


cash = 10000
stocks = 0


for date, row in historical_data.iterrows():
    if pd.isna(row['SMA50']):   # skip incomplete SMA window
        continue

    price = row['Close']
    signal = row['Signal']

    portfolio_val = cash + stocks * price
    historical_data.loc[date, 'PortfolioValue'] = portfolio_val
    print(historical_data[['Close', 'SMA20', 'SMA50', 'Position', 'Signal','PortfolioValue']].loc[date])
    if signal == 1.0:   # make sure it's a one-time event
        stock_to_buy = cash // price
        if stock_to_buy > 0:  # avoid redundant buys
            cash -= stock_to_buy * price
            stocks += stock_to_buy
        

    elif signal == -1.0:
        if stocks > 0:
            cash += stocks * price
            stocks = 0
        

#print(historical_data[['Close', 'SMA20', 'SMA50', 'Position', 'Signal','PortfolioValue']].loc[date])

#print("Final Portfolio Value:", historical_data['PortfolioValue'].iloc[-1])
#print("Total Buy Signals:", (historical_data['Signal'] == 1).sum())
#print("Total Sell Signals:", (historical_data['Signal'] == -1).sum())
#print("Number of Days Invested:", (historical_data['Position'] == 1).sum())
plt.figure(figsize=(10,5))
plt.plot(historical_data.index, historical_data['PortfolioValue'], label='Portfolio Value', color='blue')

# Shade invested periods
invested = historical_data['Position'] == 1
plt.fill_between(historical_data.index, historical_data['PortfolioValue'], where=invested, color='green', alpha=0.2, label='In Market')

plt.title('Portfolio Value Over Time (Shaded When Invested)')
plt.xlabel('Date')
plt.ylabel('Portfolio Value ($)')
plt.legend()
plt.show()