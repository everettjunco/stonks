# features/indicators/bollinger_bands.py
import pandas as pd
import numpy as np
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("BollingerBands")
class BollingerBands(BaseIndicator):
    """
    Bollinger Bands indicator.
    
    Bollinger Bands consist of three lines:
    - Middle Band: Simple Moving Average (SMA)
    - Upper Band: SMA + (num_std * standard deviation)
    - Lower Band: SMA - (num_std * standard deviation)
    
    Parameters
    ----------
    time_window : int, default=20
        The period for calculating the moving average and standard deviation
    num_std : float, default=2
        Number of standard deviations for the upper and lower bands
    
    Requires
    --------
    'Close' column in the dataframe
    
    Adds
    ----
    'BB_Middle' : Middle band (SMA)
    'BB_Upper' : Upper band
    'BB_Lower' : Lower band
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        time_window = self.params.get("time_window", 20)
        num_std = self.params.get("num_std", 2)
        
        if "Close" not in df.columns:
            raise ValueError("BollingerBands computation requires 'Close' column.")
        
        logger.debug(f"Computing Bollinger Bands with time_window={time_window}, num_std={num_std}")
        
        # Calculate middle band (SMA)
        df['BB_Middle'] = df['Close'].rolling(window=time_window).mean()
        
        # Calculate standard deviation
        rolling_std = df['Close'].rolling(window=time_window).std()
        
        # Calculate upper and lower bands
        df['BB_Upper'] = df['BB_Middle'] + (rolling_std * num_std)
        df['BB_Lower'] = df['BB_Middle'] - (rolling_std * num_std)
        
        logger.debug(f"Bollinger Bands computed successfully")
        
        return df

