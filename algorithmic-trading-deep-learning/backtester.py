import numpy as np
import pandas as pd

class Backtester:
    """
    Event-driven backtesting engine to simulate trading execution.
    Tracks equity curve, handles transaction fees and slippage, 
    and computes standard quantitative performance and risk metrics.
    """
    def __init__(self, initial_capital=10000.0, fee_rate=0.001, slippage=0.0005):
        self.initial_capital = initial_capital
        self.fee_rate = fee_rate
        self.slippage = slippage

    def run_backtest(self, data: pd.DataFrame, signals: pd.Series) -> pd.DataFrame:
        """
        Executes daily backtest simulation.
        Deducts transaction costs on changes in position.
        """
        df = data.copy()
        df["Signal"] = signals
        
        # Shift signal by 1 day to simulate execution on the next day's open
        # This prevents lookahead bias (executing on the same day the prediction is made)
        df["Position"] = df["Signal"].shift(1).fillna(0)
        
        df["Daily_Return"] = df["Close"].pct_change().fillna(0)
        
        # Strategy return (naive without transaction costs)
        df["Raw_Strategy_Return"] = df["Position"] * df["Daily_Return"]
        
        # Track portfolio dynamics
        portfolio_value = np.zeros(len(df))
        cash = self.initial_capital
        holdings = 0.0
        
        portfolio_value[0] = self.initial_capital
        
        for t in range(1, len(df)):
            prev_position = df["Position"].iloc[t - 1]
            curr_position = df["Position"].iloc[t]
            
            close_price = df["Close"].iloc[t]
            open_price = df["Open"].iloc[t]
            
            # Rebalance trade size on position change
            if curr_position != prev_position:
                # Liquidate old holdings
                if holdings != 0.0:
                    revenue = holdings * open_price
                    # Deduct trading fee and slippage on exit
                    fees = revenue * (self.fee_rate + self.slippage)
                    cash += revenue - fees
                    holdings = 0.0
                
                # Enter new position
                if curr_position != 0.0:
                    # Allocate entire cash balance
                    fees = cash * (self.fee_rate + self.slippage)
                    allocated_cash = cash - fees
                    holdings = (allocated_cash / open_price) * curr_position
                    cash = 0.0
                    
            # Compute current portfolio valuation
            current_value = cash + (holdings * close_price if curr_position != 0.0 else 0.0)
            portfolio_value[t] = current_value
            
        df["Portfolio_Value"] = portfolio_value
        df["Strategy_Return"] = df["Portfolio_Value"].pct_change().fillna(0)
        
        # Calculate cumulative returns
        df["Cum_Strategy_Return"] = df["Portfolio_Value"] / self.initial_capital
        df["Cum_Market_Return"] = df["Close"] / df["Close"].iloc[0]
        
        return df

    def compute_metrics(self, backtest_results: pd.DataFrame) -> dict:
        """
        Calculates key financial risk-adjusted metrics:
        Sharpe Ratio, Sortino Ratio, Max Drawdown, and Win Rate.
        """
        df = backtest_results.copy()
        
        # 1. Total Returns
        total_strategy_return = df["Cum_Strategy_Return"].iloc[-1] - 1.0
        total_market_return = df["Cum_Market_Return"].iloc[-1] - 1.0
        
        # 2. Daily returns stats
        strat_returns = df["Strategy_Return"]
        
        # Annualized Sharpe Ratio (assuming 252 trading days per year)
        mean_return = strat_returns.mean()
        std_return = strat_returns.std()
        
        if std_return > 0:
            sharpe_ratio = (mean_return / std_return) * np.sqrt(252)
        else:
            sharpe_ratio = 0.0
            
        # Annualized Sortino Ratio (only downside risk)
        downside_returns = strat_returns[strat_returns < 0]
        downside_std = downside_returns.std()
        
        if downside_std > 0:
            sortino_ratio = (mean_return / downside_std) * np.sqrt(252)
        else:
            sortino_ratio = 0.0
            
        # 3. Maximum Drawdown (Peak to Trough)
        roll_max = df["Portfolio_Value"].cummax()
        drawdown = (df["Portfolio_Value"] - roll_max) / roll_max
        max_drawdown = drawdown.min()
        
        # 4. Daily Win Rate
        winning_days = len(strat_returns[strat_returns > 0])
        total_days = len(strat_returns[strat_returns != 0])
        win_rate = winning_days / total_days if total_days > 0 else 0.0
        
        return {
            "Total_Strategy_Return": total_strategy_return,
            "Total_Market_Return": total_market_return,
            "Annualized_Sharpe_Ratio": sharpe_ratio,
            "Annualized_Sortino_Ratio": sortino_ratio,
            "Max_Drawdown": max_drawdown,
            "Daily_Win_Rate": win_rate
        }
