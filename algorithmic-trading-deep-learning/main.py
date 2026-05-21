import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from data_loader import DataLoader
from models import train_lstm, predict_lstm
from strategy import LSTMStrategy
from backtester import Backtester

def main():
    print("==================================================================")
    print("QUANTITATIVE ALGORITHMIC TRADING SYSTEM - LSTM PREDICTOR")
    print("==================================================================")
    
    # 1. Load Data
    print("\n[Step 1/5] Simulating asset market historical data...")
    loader = DataLoader(symbol="BTCUSD", start_date="2022-01-01", end_date="2025-12-31")
    df = loader.generate_ohlcv(initial_price=100.0)
    print(f"Data generation complete. Total periods: {len(df)} days.")
    
    # 2. Calculate return targets
    df["Returns"] = df["Close"].pct_change().fillna(0)
    
    # Chronological Split (Train: 2022-01-01 to 2024-12-31, Test: 2025-01-01 to 2025-12-31)
    split_date = "2025-01-01"
    train_df = df[df.index < split_date]
    test_df = df[df.index >= split_date]
    
    print(f"Split completed. Training periods: {len(train_df)}. Testing periods: {len(test_df)}.")
    
    # 3. Model Training
    print("\n[Step 2/5] Training PyTorch LSTM neural network...")
    sequence_length = 10
    
    # Train model on training returns
    model, scaler = train_lstm(
        train_df["Returns"].values, 
        sequence_length=sequence_length, 
        epochs=20, 
        batch_size=32, 
        hidden_dim=32
    )
    print("LSTM training successfully completed.")
    
    # 4. Generate Predictions & Trade Signals
    print("\n[Step 3/5] Generating predictions and signals on out-of-sample test set...")
    # To predict from 2025-01-01, we need the last sequence_length values from the training set
    history_returns = np.concatenate([
        train_df["Returns"].values[-sequence_length:], 
        test_df["Returns"].values
    ])
    
    preds = predict_lstm(model, history_returns, scaler, sequence_length=sequence_length)
    
    # Create Strategy
    # Threshold=0 means active signals on any positive/negative predicted return
    strategy = LSTMStrategy(
        predicted_returns=preds, 
        index=test_df.index, 
        bb_window=20, 
        bb_std=2.0, 
        threshold=0.0
    )
    signals = strategy.generate_signals(test_df)
    print(f"Signals generated. Long positions: {sum(signals == 1)}, Short positions: {sum(signals == -1)}, Cash: {sum(signals == 0)}.")
    
    # 5. Execute Backtest
    print("\n[Step 4/5] Running backtesting simulation...")
    backtester = Backtester(initial_capital=10000.0, fee_rate=0.001, slippage=0.0005)
    results = backtester.run_backtest(test_df, signals)
    metrics = backtester.compute_metrics(results)
    
    # Output Performance Metrics
    print("\n[Step 5/5] Backtest Performance Metrics:")
    print("------------------------------------------------------------------")
    print(f"Total Strategy Return:          {metrics['Total_Strategy_Return'] * 100:.2f}%")
    print(f"Total Buy-and-Hold Return:      {metrics['Total_Market_Return'] * 100:.2f}%")
    print(f"Annualized Sharpe Ratio:        {metrics['Annualized_Sharpe_Ratio']:.2f}")
    print(f"Annualized Sortino Ratio:       {metrics['Annualized_Sortino_Ratio']:.2f}")
    print(f"Maximum Drawdown:               {metrics['Max_Drawdown'] * 100:.2f}%")
    print(f"Daily Strategy Win Rate:        {metrics['Daily_Win_Rate'] * 100:.2f}%")
    print("------------------------------------------------------------------")
    
    # 6. Save Plot
    print("\nSaving performance comparison plot...")
    plt.figure(figsize=(14, 7))
    plt.plot(results.index, results["Cum_Strategy_Return"] * 100, label="LSTM Strategy Equity Curve", color="#27ae60", linewidth=2)
    plt.plot(results.index, results["Cum_Market_Return"] * 100, label="Buy & Hold Benchmark (Close)", color="#2c3e50", linestyle="--", alpha=0.7)
    plt.title(f"Out-of-Sample Backtesting Performance (2025)", fontsize=16)
    plt.xlabel("Date", fontsize=12)
    plt.ylabel("Portfolio Value (% of Initial Capital)", fontsize=12)
    plt.legend(fontsize=12)
    plt.grid(True)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    plot_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backtest_results.png")
    
    try:
        plt.savefig(plot_path)
        print(f"Plot successfully saved to: {plot_path}")
    except Exception:
        # Wrap print to avoid potential unicode print errors on some consoles
        plt.savefig("backtest_results.png")
        print("Plot successfully saved to backtest_results.png")
        
    print("\nSystem execution complete.")

if __name__ == "__main__":
    main()
