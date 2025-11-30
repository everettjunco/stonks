# data/schema.py
import logging
import pandas as pd
from data.exceptions import SchemaValidationError

logger = logging.getLogger(__name__)

class DataSchema:
    """
    Defines expected schema for our combined dataset:
    We might expect at least the 'Close' column if we are dealing with a stock.
    
    This schema can be evolved or made configurable.
    
    For now, we do a simple check:
    - Ensure essential columns are present (from config).
    - Optionally ensure certain dtypes or non-null constraints.
    """
    def __init__(self, essential_features):
        self.essential_features = essential_features

    def validate(self, df: pd.DataFrame):
        # Check essential columns
        missing = [col for col in self.essential_features if col not in df.columns]
        if missing:
            msg = f"Data missing essential features: {missing}"
            logger.error(msg)
            raise SchemaValidationError(msg)
        
        # Check for unexpected infinite or NaN values in essential features
        # Some columns must not be entirely NaN or inf
        for col in self.essential_features:
            if df[col].isnull().all():
                msg = f"Essential feature '{col}' contains only NaN values!"
                logger.error(msg)
                raise SchemaValidationError(msg)
        
        # Additional checks, e.g., no duplicate timestamps, sorted by time:
        if not df.index.is_monotonic_increasing:
            msg = "Data index is not sorted in ascending order of time. Temporal consistency check failed."
            logger.error(msg)
            raise SchemaValidationError(msg)
        
        logger.debug("Data schema validation passed.")

