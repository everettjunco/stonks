# features/indicators/macd.py
import pandas as pd
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("MACD")
class MACD(BaseIndicator):
    """
    MACD indicator.
    params: span_short, span_long, span_signal
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        span_short = self.params.get("span_short", 12)
        span_long = self.params.get("span_long", 26)
        span_signal = self.params.get("span_signal", 9)
        
        if "Close" not in df.columns:
            raise ValueError("MACD computation requires 'Close' column.")
        
        logger.debug(f"Computing MACD with span_short={span_short}, span_long={span_long}, span_signal={span_signal}")
        
        ema_short = df['Close'].ewm(span=span_short, adjust=False).mean()
        ema_long = df['Close'].ewm(span=span_long, adjust=False).mean()
        macd = ema_short - ema_long
        macd_signal = macd.ewm(span=span_signal, adjust=False).mean()
        macd_hist = macd - macd_signal
        
        df['MACD'] = macd
        df['MACD_Signal'] = macd_signal
        df['MACD_Hist'] = macd_hist
        
        return df

