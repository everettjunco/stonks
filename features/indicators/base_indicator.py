# my_project/features/indicators/base_indicator.py
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class BaseIndicator:
    """
    Base class for all indicators.
    Each indicator should implement a compute method.
    """
    def __init__(self, **params):
        self.params = params

    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute the indicator and return a DataFrame with new columns.
        Must be implemented by subclasses.
        """
        raise NotImplementedError("Compute method must be implemented by the indicator.")

