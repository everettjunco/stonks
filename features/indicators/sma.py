# features/indicators/sma.py
import pandas as pd
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("SMA")
class SMA(BaseIndicator):
    """
    Simple Moving Average.
    params: window (int)
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        window = self.params.get("window", 20)
        if "Close" not in df.columns:
            raise ValueError("SMA computation requires 'Close' column.")
        
        logger.debug(f"Computing SMA with window={window}")
        df['SMA'] = df['Close'].rolling(window=window).mean()
        
        return df

