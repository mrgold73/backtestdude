import pandas as pd
import numpy as np
import json
import matplotlib.pyplot as plt
import ccxt
from ta import RSIIndicator

class Backtester:
    def __init__(self, symbol, risk_per_trade, account_size):
        self.symbol = symbol
        self.risk_per_trade = risk_per_trade
        self.account_size = account_size
        self.data = None
        self.results = []

    def fetch_data(self):
        exchange = ccxt.binance()  # Placeholder for the exchange, adapt as needed
        since = exchange.parse8601('2018-04-20T00:00:00Z')
        ohlcv = exchange.fetch_ohlcv(self.symbol, '1h', since=since)
        
        self.data = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        self.data['timestamp'] = pd.to_datetime(self.data['timestamp'], unit='ms')
        self.data.set_index('timestamp', inplace=True)
    
    def calculate_rsi(self, period=14):
        self.data['rsi'] = RSIIndicator(self.data['close'], window=period).rsi()

    def backtest_strategy(self):
        position = None
        entry_price = 0
        stop_loss = 0
        trade_count = 0
        wins = 0
        losses = 0

        for index, row in self.data.iterrows():
            # Enter trade
            if row['rsi'] < 30 and position is None:
                position = 'long'
                entry_price = row['close']
                stop_loss = entry_price * 0.99  # Example trailing stop

            # Exit trade
            if position == 'long':
                if row['close'] < stop_loss:
                    position = None
                    trade_count += 1
                    losses += 1
                elif row['close'] > entry_price * 1.01:  # Example take profit
                    position = None
                    trade_count += 1
                    wins += 1
                else:
                    stop_loss = max(stop_loss, row['close'] * 0.99)  # Trail stop loss

        self.results.append({'trades': trade_count, 'wins': wins, 'losses': losses})

    def generate_performance_metrics(self):
        total_trades = len(self.results)
        win_rate = sum(1 for r in self.results if r['wins'] > 0) / total_trades if total_trades else 0
        profit_factor = sum(r['wins'] for r in self.results) / max(1, sum(r['losses'] for r in self.results))
        # Placeholder for max_drawdown and sharpe_ratio calculations

        metrics = {
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            # 'max_drawdown': ...,
            # 'sharpe_ratio': ...,
        }
        return metrics

    def save_report(self):
        metrics = self.generate_performance_metrics()
        with open('backtest_report.json', 'w') as f:
            json.dump(metrics, f)

    def plot_results(self):
        # Placeholder for plotting logic
        plt.plot(self.data['rsi'], label='RSI')
        plt.legend()
        plt.savefig('rsi_plot.png')


if __name__ == "__main__":
    backtester = Backtester('NQ', 0.01, 10000)
    backtester.fetch_data()
    backtester.calculate_rsi()
    backtester.backtest_strategy()
    backtester.save_report()
    backtester.plot_results()