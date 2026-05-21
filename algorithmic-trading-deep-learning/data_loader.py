import numpy as np
import pandas as pd

class DataLoader:
    """
    Handles financial market data simulation and loading.
    Generates synthetic daily asset price data (OHLCV) using Geometric Brownian Motion (GBM)
    with added daily volatility shocks and mean-reverting properties.
    """
    def __init__(self, symbol="BTCUSD", start_date="2022-01-01", end_date="2025-12-31", random_seed=42):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.random_seed = random_seed

    def generate_ohlcv(self, initial_price=100.0, mu=0.08, sigma=0.25) -> pd.DataFrame:
        """
        Simulates asset price path using Geometric Brownian Motion:
        dS = mu * S * dt + sigma * S * dW_t
        """
        np.random.seed(self.random_seed)
        
        dates = pd.date_range(start=self.start_date, end=self.end_date, freq="D")
        n_days = len(dates)
        
        dt = 1 / 365.0  # Daily step
        
        # Calculate asset prices
        prices = np.zeros(n_days)
        prices[0] = initial_price
        
        for t in range(1, n_days):
            # Geometric Brownian Motion step
            drift = (mu - 0.5 * sigma**2) * dt
            diffusion = sigma * np.sqrt(dt) * np.random.normal(0, 1)
            
            # Incorporate random volatility shocks (e.g. market events)
            if np.random.random() < 0.02:  # 2% chance of volatility spike
                diffusion *= 3.0
                
            prices[t] = prices[t - 1] * np.exp(drift + diffusion)
            
        # Synthesize Open, High, Low, Close, Volume
        df = pd.DataFrame(index=dates)
        df["Close"] = prices
        
        # Add high-low boundaries
        noise_high = np.random.uniform(1.002, 1.025, n_days)
        noise_low = np.random.uniform(0.975, 0.998, n_days)
        noise_open = np.random.uniform(0.995, 1.005, n_days)
        
        df["Open"] = df["Close"].shift(1) * noise_open
        df.loc[df.index[0], "Open"] = initial_price * 0.998
        
        # Verify high is maximum and low is minimum
        df["High"] = df[["Open", "Close"]].max(axis=1) * noise_high
        df["Low"] = df[["Open", "Close"]].min(axis=1) * noise_low
        
        # Generate volume (correlated with absolute returns)
        returns = df["Close"].pct_change().fillna(0)
        base_volume = np.random.lognormal(mean=12, sigma=0.8, size=n_days)
        df["Volume"] = base_volume * (1.0 + 5.0 * np.abs(returns))
        
        # Clean potential NaN/Inf
        df = df.ffill().bfill()
        
        return df

if __name__ == "__main__":
    loader = DataLoader()
    df = loader.generate_ohlcv()
    print("Generated Simulated OHLCV Data:")
    print(df.head())
    print("\nSummary Statistics:")
    print(df.describe())
