# my_project/data/preprocessing/transformers/downcast.py
import logging
import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class DowncastTransformer(BaseEstimator, TransformerMixin):
    """
    Optimized transformer to reduce DataFrame memory footprint.
    
    Features:
    - Downcasts float64 to float32 where possible
    - Downcasts int64 to smaller int types
    - Converts low-cardinality strings to category dtype
    - Logs memory savings
    
    Parameters:
        optimize_strings: If True, convert low-cardinality strings to category
        cardinality_threshold: Maximum unique value ratio for category conversion (default 0.5)
        aggressive: If True, use float16 for very small ranges (default False)
    """
    
    def __init__(self, optimize_strings=True, cardinality_threshold=0.5, aggressive=False):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.optimize_strings = optimize_strings
        self.cardinality_threshold = cardinality_threshold
        self.aggressive = aggressive

    def fit(self, X, y=None):
        # Downcasting does not require learning any parameters, so fit is a no-op.
        self.logger.debug("Fitting DowncastTransformer (no parameters to learn).")
        return self

    def _get_memory_usage(self, df):
        """Get DataFrame memory usage in MB."""
        return df.memory_usage(deep=True).sum() / (1024 ** 2)

    def transform(self, X):
        self.logger.debug(f"Transforming data with DowncastTransformer. Input shape: {X.shape}")
        
        # Get initial memory usage
        initial_memory = self._get_memory_usage(X)
        
        # Work on a copy to avoid modifying input
        df = X.copy()
        
        # Downcast numeric columns
        float_cols = df.select_dtypes(include=[np.float64]).columns
        int_cols = df.select_dtypes(include=[np.int64]).columns
        
        # Downcast floats to float32 (or float16 if aggressive)
        if len(float_cols) > 0:
            self.logger.debug(f"Downcasting {len(float_cols)} float columns")
            for col in float_cols:
                if self.aggressive:
                    # Check if values fit in float16 range
                    col_min, col_max = df[col].min(), df[col].max()
                    if col_min >= -65504 and col_max <= 65504:
                        df[col] = df[col].astype('float16')
                    else:
                        df[col] = df[col].astype('float32')
                else:
                    df[col] = df[col].astype('float32')
        
        # Downcast integers to smallest suitable type
        if len(int_cols) > 0:
            self.logger.debug(f"Downcasting {len(int_cols)} integer columns")
            for col in int_cols:
                df[col] = pd.to_numeric(df[col], downcast='integer')
        
        # Optimize string/object columns
        if self.optimize_strings:
            obj_cols = df.select_dtypes(include=['object']).columns
            
            for col in obj_cols:
                # Calculate cardinality ratio
                num_unique = df[col].nunique()
                num_total = len(df[col])
                cardinality_ratio = num_unique / num_total if num_total > 0 else 1.0
                
                # Convert to category if low cardinality
                if cardinality_ratio < self.cardinality_threshold:
                    self.logger.debug(
                        f"Converting '{col}' to category "
                        f"(cardinality: {num_unique}/{num_total} = {cardinality_ratio:.2%})"
                    )
                    df[col] = df[col].astype('category')
        
        # Log memory savings
        final_memory = self._get_memory_usage(df)
        memory_saved = initial_memory - final_memory
        reduction_pct = (memory_saved / initial_memory * 100) if initial_memory > 0 else 0
        
        self.logger.info(
            f"Memory optimization: {initial_memory:.2f} MB -> {final_memory:.2f} MB "
            f"(saved {memory_saved:.2f} MB, {reduction_pct:.1f}% reduction)"
        )
        
        return df

