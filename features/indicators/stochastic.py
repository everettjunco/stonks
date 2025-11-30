# features/indicators/stochastic.py
import pandas as pd
import numpy as np
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("Stochastic")
class Stochastic(BaseIndicator):
    """
    Stochastic Oscillator indicator.
    
    The Stochastic Oscillator is a momentum indicator that shows the location
    of the close relative to the high-low range over a set number of periods.
    
    %K = 100 * (Close - Lowest Low) / (Highest High - Lowest Low)
    %D = SMA of %K over d_period
    
    The indicator ranges from 0 to 100, where:
    - Values above 80 typically indicate overbought conditions
    - Values below 20 typically indicate oversold conditions
    
    Parameters
    ----------
    k_period : int, default=14
        The period for calculating %K (the number of periods to look back
        for the highest high and lowest low)
    d_period : int, default=3
        The period for calculating %D (the SMA of %K)
    
    Requires
    --------
    'High', 'Low', and 'Close' columns in the dataframe
    
    Adds
    ----
    'Stoch_K' : The %K line (fast stochastic)
    'Stoch_D' : The %D line (slow stochastic, signal line)
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        k_period = self.params.get("k_period", 14)
        d_period = self.params.get("d_period", 3)
        
        # Validate required columns
        required_cols = ['High', 'Low', 'Close']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(
                f"Stochastic computation requires 'High', 'Low', and 'Close' columns. "
                f"Missing: {missing_cols}"
            )
        
        logger.debug(f"Computing Stochastic Oscillator with k_period={k_period}, d_period={d_period}")
        
        # Calculate the lowest low and highest high over k_period
        lowest_low = df['Low'].rolling(window=k_period).min()
        highest_high = df['High'].rolling(window=k_period).max()
        
        # Calculate %K
        # Handle division by zero case (when high == low)
        high_low_diff = highest_high - lowest_low
        
        # Compute %K
        stoch_k = 100 * (df['Close'] - lowest_low) / high_low_diff
        
        # Handle edge case: if high == low (diff is 0), set to 50 (midpoint)
        # but keep NaN where there's insufficient data from rolling window
        mask = (high_low_diff == 0) & (high_low_diff.notna())
        stoch_k = stoch_k.mask(mask, 50)
        
        # Ensure %K is bounded [0, 100] (only for non-NaN values)
        stoch_k = stoch_k.clip(0, 100)
        
        # Calculate %D (SMA of %K)
        stoch_d = stoch_k.rolling(window=d_period).mean()
        
        # Add to dataframe
        df['Stoch_K'] = stoch_k
        df['Stoch_D'] = stoch_d
        
        logger.debug(f"Stochastic Oscillator computed successfully")
        
        return df

