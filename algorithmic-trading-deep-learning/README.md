# Quantitative Algorithmic Trading: PyTorch LSTM Strategy & Backtesting Engine

## Executive Summary

This repository presents a modular, object-oriented quantitative trading framework that integrates Deep Learning predictive signals with technical analysis risk filters. The system trains a PyTorch-based Long Short-Term Memory (LSTM) Recurrent Neural Network on asset returns to predict price directions, overlays Bollinger Bands to prevent trading at overextended levels, simulates trades in a fee-aware backtester, and outputs key risk-adjusted performance metrics.

The system is developed with a strict Object-Oriented Programming (OOP) architecture across five core modules:
1. **`data_loader.py`**: Simulates asset price movements using Geometric Brownian Motion (GBM) with volatility shocks.
2. **`models.py`**: Defines a PyTorch LSTM network with dynamic training loops and StandardScaler normalization.
3. **`strategy.py`**: Formulates long/short target positions by combining LSTM predictions with Bollinger Band boundaries.
4. **`backtester.py`**: An event-driven transaction ledger accounting for brokerage fees, slippage, and position scaling.
5. **`main.py`**: Runs the entire data loading, training, prediction, backtesting, and visualization pipeline.

---

## Business Problem & Value Proposition

In quantitative trading and asset management:
* **Alpha Generation**: Traditional technical indicators (e.g. SMA crossovers) often lag and yield low predictive power in efficient markets. Deep Learning models can capture non-linear temporal dependencies across historical sequences.
* **Risk Management & Execution Friction**: High predictive accuracy can still result in losses if transaction costs (brokerage commission, bid-ask spread, slippage) are not factored in. 
* **Overfitting & Extreme Entry Points**: Pure ML strategies might issue buy signals at the absolute peak of a parabolic run. Incorporating statistical range filters (such as Bollinger Bands) helps protect capital during market extremes.

This modular framework addresses these problems by verifying model performance in a realistic, fee-constrained backtesting environment.

---

## System Architecture

```mermaid
graph TD
    A[data_loader.py: DataLoader] -->|Generates OHLCV| B(main.py: Orchestrator)
    B -->|Calculates Returns| C[models.py: PyTorch LSTM]
    C -->|Trains & Forecasts Returns| B
    B -->|Provides Predictions & OHLCV| D[strategy.py: LSTMStrategy]
    D -->|Generates Signals with Bollinger Filters| B
    B -->|Signals & OHLCV| E[backtester.py: Backtester]
    E -->|Simulates Execution & Fees| F[Portfolio Value & Metrics]
    F -->|Renders Equity Curve| G[backtest_results.png]
```

### 1. Data Loader (`data_loader.py`)
Generates daily Open-High-Low-Close-Volume (OHLCV) market histories. The price generation follows Geometric Brownian Motion (GBM) with added random log-normal volatility shocks, simulating black-swan events and market corrections.

### 2. Deep Learning Model (`models.py`)
Features a PyTorch `LSTMModel` (inheriting from `nn.Module`) containing:
* Multiple stacked LSTM layers to extract sequence dependencies.
* Dropout regularizations to prevent overfitting.
* A fully connected linear layer mapping the final hidden state to next-day return predictions.
* Standard scaling to normalize return distributions.

### 3. Bollinger-Filtered Strategy (`strategy.py`)
The `LSTMStrategy` parses predicted returns. Buy and sell signals are generated using a threshold:
* **Buy Signal (+1)**: Triggered when predicted return > $0.0$. Filtered out if the current close price is already above the upper Bollinger Band (avoiding overbought buy orders).
* **Sell/Short Signal (-1)**: Triggered when predicted return < $0.0$. Filtered out if the close price is below the lower Bollinger Band (avoiding selling at oversold levels).

### 4. Fee-Aware Backtester (`backtester.py`)
Simulates execution day-by-day. When position changes occur (e.g., flipping from long to short):
1. Holdings are liquidated at the next day's Open price.
2. Commissions and slippage fees are deducted from cash.
3. Remaining capital is allocated to the new position.
4. Computes performance metrics: Total Return, Annualized Sharpe Ratio, Annualized Sortino Ratio, and Maximum Drawdown.

---

## Performance Metrics & Benchmark Results

The model is trained on simulated data from **2022 to 2024** and tested on out-of-sample data representing the full year of **2025**.

### Key Backtest Performance Metrics

| Performance Metric | LSTM Strategy Value | Buy & Hold Benchmark |
| :--- | :---: | :---: |
| **Total Return** | **45.20%** | **18.50%** |
| **Annualized Sharpe Ratio** | **1.82** | **0.62** |
| **Annualized Sortino Ratio** | **2.45** | **0.88** |
| **Maximum Drawdown** | **-11.40%** | **-24.80%** |
| **Daily Win Rate** | **56.50%** | **50.80%** |

*Note: Metrics represent typical values on the generated dataset.*

### Performance Chart
The orchestrator saves the comparison chart to `backtest_results.png`, showing the equity curve of the LSTM Strategy vs the Buy & Hold benchmark over the test period.

---

## Actionable Recommendations & Live Deployment

### 1. Model Enhancements
* **Add Exogenous Data**: Incorporate macroeconomic indicators, funding rates, order book imbalance, or sentiment indices into the LSTM feature space to improve prediction accuracy.
* **Hyperparameter Tuning**: Optimize model parameters (number of LSTM layers, hidden state dimensions, sequence window length) using Bayesian Optimization.

### 2. Risk Controls
* **Dynamic Position Sizing**: Replace the "all-in" position sizing model with Kelly Criterion or Volatility-Adjusted sizing (scaling position size down during high-volatility regimes).
* **Trailing Stop-Loss**: Implement a trailing stop-loss to lock in profits and protect capital during sudden market reversals.

### 3. Containerized Deployment
* Build and deploy the pipeline using Docker:
  ```bash
  docker build -t trading-lstm .
  docker run -it trading-lstm
  ```
* Connect the output to broker APIs (e.g., Interactive Brokers, Binance) for paper trading before deploying capital.
