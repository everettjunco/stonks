# features/indicators/ema.py
import pandas as pd
import numpy as np
import logging
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

logger = logging.getLogger(__name__)

@register_indicator("EMA")
class EMA(BaseIndicator):
    """
    Exponential Moving Average (EMA) indicator.
    
    EMA gives more weight to recent prices, making it more responsive
    to new information compared to Simple Moving Average (SMA).
    
    The EMA is calculated using pandas' ewm (exponentially weighted moving) function.
    
    Parameters
    ----------
    time_window : int, optional
        Single time window for EMA calculation. If provided, only one EMA is computed.
    time_windows : list of int, default=[12, 26]
        Multiple time windows for EMA calculation. Used if time_window is not provided.
    adjust : bool, default=True
        Whether to use adjust parameter in pandas ewm calculation.
        - True: Uses standard EMA formula (divide by decaying adjustment factor)
        - False: Uses recursive formula
    
    Requires
    --------
    'Close' column in the dataframe
    
    Adds
    ----
    'EMA_{window}' : EMA for each specified window
    """
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        # Get parameters
        single_window = self.params.get("time_window", None)
        multi_windows = self.params.get("time_windows", [12, 26])
        adjust = self.params.get("adjust", True)
        
        if "Close" not in df.columns:
            raise ValueError("EMA computation requires 'Close' column.")
        
        # Determine which windows to compute
        if single_window is not None:
            windows = [single_window]
        else:
            windows = multi_windows
        
        logger.debug(f"Computing EMA for windows={windows}, adjust={adjust}")
        
        # Compute EMA for each window
        for window in windows:
            col_name = f'EMA_{window}'
            df[col_name] = df['Close'].ewm(span=window, adjust=adjust).mean()
            logger.debug(f"Computed {col_name}")
        
        logger.debug(f"EMA computation completed for {len(windows)} window(s)")
        
        return df

