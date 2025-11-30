# features/indicators/rsi.py
import pandas as pd
import numpy as np
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("RSI")
class RSI(BaseIndicator):
    """
    RSI indicator. Requires 'Close' column.
    params: time_window (int)
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        time_window = self.params.get("time_window", 14)
        if "Close" not in df.columns:
            raise ValueError("RSI computation requires 'Close' column.")
        
        logger.debug(f"Computing RSI with time_window={time_window}")
        
        close = df['Close']
        diff = close.diff(1)
        gain = diff.clip(lower=0)
        loss = (-diff).clip(lower=0)
        
        avg_gain = gain.rolling(window=time_window).mean()
        avg_loss = loss.rolling(window=time_window).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        df['RSI'] = rsi
        return df

