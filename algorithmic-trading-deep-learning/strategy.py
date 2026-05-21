from abc import ABC, abstractmethod
import numpy as np
import pandas as pd

class BaseStrategy(ABC):
    """
    Abstract Base Class for quantitative trading strategies.
    """
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Processes historical OHLCV data and returns a series of target positions:
         1: Long (Buy)
        -1: Short (Sell)
         0: Flat (Hold Cash)
        """
        pass


class LSTMStrategy(BaseStrategy):
    """
    LSTM-driven Trading Strategy with technical analysis risk filters (Bollinger Bands).
    Uses predictions of next-day return from a PyTorch LSTM model, filtered by
    Bollinger Bands to prevent entering trades at extreme price levels.
    """
    def __init__(self, predicted_returns: np.ndarray, index: pd.DatetimeIndex, bb_window=20, bb_std=2.0, threshold=0.0):
        self.predicted_returns = predicted_returns
        self.index = index
        self.bb_window = bb_window
        self.bb_std = bb_std
        self.threshold = threshold

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Combines LSTM predictions with Bollinger Band filters to generate trade signals.
        """
        df = data.copy()
        
        # Calculate Bollinger Bands
        rolling_mean = df["Close"].rolling(window=self.bb_window).mean()
        rolling_std = df["Close"].rolling(window=self.bb_window).std()
        
        df["BB_Upper"] = rolling_mean + (self.bb_std * rolling_std)
        df["BB_Lower"] = rolling_mean - (self.bb_std * rolling_std)
        
        # Align predictions to the dataframe index (dropping window offset)
        # Predictions are generated for the end of the sequence
        pred_series = pd.Series(0.0, index=df.index)
        # The predictions correspond to the last len(predicted_returns) days of index
        offset = len(df) - len(self.predicted_returns)
        pred_series.iloc[offset:] = self.predicted_returns
        
        df["Pred_Return"] = pred_series
        
        # Generate raw signals from LSTM predictions
        signals = np.zeros(len(df))
        
        for i in range(len(df)):
            pred_ret = df["Pred_Return"].iloc[i]
            close_price = df["Close"].iloc[i]
            upper_band = df["BB_Upper"].iloc[i]
            lower_band = df["BB_Lower"].iloc[i]
            
            # Skip if Bollinger Bands are not yet calculated
            if pd.isna(upper_band) or pd.isna(lower_band):
                continue
                
            # Signal logic with Bollinger Band filter (Long-Only Strategy)
            if pred_ret > self.threshold:
                # Long signal, only if price is not currently above the upper band (overbought)
                if close_price < upper_band:
                    signals[i] = 1.0
            else:
                # Go to cash (Flat)
                signals[i] = 0.0
                    
        return pd.Series(signals, index=df.index, name="Signal")
