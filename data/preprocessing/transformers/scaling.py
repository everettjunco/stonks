# my_project/data/preprocessing/transformers/scaling.py
import logging
import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import MinMaxScaler, StandardScaler

class ScalingTransformer(BaseEstimator, TransformerMixin):
    """
    ScalingTransformer applies scaling to numeric features.
    
    Supported scalers:
    - MinMaxScaler (feature_range=(-1,1))
    - StandardScaler
    
    Parameters:
    - scaler_type (str): "MinMax" or "Standard".
    - exclude (list): columns to exclude from scaling. Often we exclude target_col if we want to keep it unscaled.
    """
    
    def __init__(self, scaler_type="MinMax", exclude=None):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.scaler_type = scaler_type
        self.exclude = exclude if exclude is not None else []
        self.scaler_features_ = None

    def fit(self, X, y=None):
        df = X.copy()
        self.logger.debug(f"Fitting ScalingTransformer with scaler_type='{self.scaler_type}'. Input shape: {df.shape}")
        
        # Determine which columns to scale
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cols_to_scale = [c for c in numeric_cols if c not in self.exclude]
        
        if not cols_to_scale:
            self.logger.warning("No columns to scale. Possibly all excluded or no numeric columns. Scaling will do nothing.")
            self.cols_to_scale_ = []
            return self
        
        self.cols_to_scale_ = cols_to_scale
        
        # Initialize scaler
        if self.scaler_type == "MinMax":
            self.scaler_features_ = MinMaxScaler(feature_range=(-1,1))
        elif self.scaler_type == "Standard":
            self.scaler_features_ = StandardScaler()
        else:
            msg = f"Unknown scaler_type: {self.scaler_type}"
            self.logger.error(msg)
            raise ValueError(msg)
        
        # Fit the scaler on the selected columns
        self.logger.debug(f"Fitting {self.scaler_type} scaler on columns: {self.cols_to_scale_}")
        self.scaler_features_.fit(df[self.cols_to_scale_])
        self.logger.debug(f"Scaler fitted successfully. Mean: {getattr(self.scaler_features_, 'mean_', None)}, Var: {getattr(self.scaler_features_, 'var_', None)}")
        
        return self

    def transform(self, X):
        self.logger.debug(f"Transforming data with ScalingTransformer. Input shape: {X.shape}")
        df = X.copy()
        
        if not hasattr(self, 'cols_to_scale_'):
            msg = "ScalingTransformer has not been fitted yet. Call fit before transform."
            self.logger.error(msg)
            raise RuntimeError(msg)
        
        if not self.cols_to_scale_:
            self.logger.debug("No columns to scale. Returning df unchanged.")
            return df
        
        # Apply scaler
        self.logger.debug(f"Applying {self.scaler_type} scaler to columns: {self.cols_to_scale_}")
        scaled_values = self.scaler_features_.transform(df[self.cols_to_scale_])
        df[self.cols_to_scale_] = scaled_values
        
        self.logger.debug(f"ScalingTransformer completed. Output shape: {df.shape}")
        return df

