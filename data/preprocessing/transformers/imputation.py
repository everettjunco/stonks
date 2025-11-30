# data/preprocessing/transformers/imputation.py
import logging
import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from data.exceptions import ImputationError

class ImputationTransformer(BaseEstimator, TransformerMixin):
    """
    ImputationTransformer handles missing values (NaN) according to a specified strategy.
    
    Supported strategies include:
    - "ffill": Forward fill, then backward fill
    - "bfill": Backward fill only
    - "mean": Fill with mean of each column
    - "median": Fill with median of each column
    - "constant": Fill with a specified constant value
    
    Other strategies can be added as needed.
    
    Parameters (in **params):
    - strategy (str): The imputation strategy, e.g. "ffill", "mean". Default "ffill".
    - fill_value (optional): If strategy="constant", the value to fill missing data with.
    """
    
    def __init__(self, strategy="ffill", fill_value=None, column_strategies=None):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.strategy = strategy
        self.fill_value = fill_value
        self.column_strategies = column_strategies or {}

    def fit(self, X, y=None):
        """
        Fit the imputer by computing statistics needed for transformation.
        
        For mean/median strategies, we store the computed values.
        For column-specific strategies, we compute stats for each column.
        """
        self.logger.debug(f"Fitting ImputationTransformer with strategy='{self.strategy}'")
        
        # Handle column-specific strategies
        if self.column_strategies:
            self.stats_ = {}
            for col in X.columns:
                col_strategy = self.column_strategies.get(col, self.strategy)
                if col_strategy in ["mean", "median"]:
                    if col_strategy == "mean":
                        self.stats_[col] = X[col].mean()
                    else:
                        self.stats_[col] = X[col].median()
                    self.logger.debug(f"Column '{col}': {col_strategy} = {self.stats_[col]}")
        elif self.strategy in ["mean", "median"] and isinstance(X, pd.DataFrame):
            # Global strategy for all columns
            self.logger.debug("Computing column-wise statistics for imputation.")
            if self.strategy == "mean":
                self.stats_ = X.mean()
            else:
                self.stats_ = X.median()
            self.logger.debug(f"Computed imputation statistics: {self.stats_}")
        else:
            self.stats_ = None
        
        return self

    def transform(self, X):
        """
        Applies the selected imputation strategy to the DataFrame.
        Ensures no NaNs remain afterward (except for 'drop' strategy).
        Raises ImputationError if NaNs persist.
        """
        self.logger.debug(f"Transforming data with ImputationTransformer, strategy='{self.strategy}'. Input shape: {X.shape}")
        
        df = X.copy()
        
        # Handle column-specific strategies
        if self.column_strategies:
            self.logger.debug(f"Applying column-specific imputation strategies")
            for col in df.columns:
                col_strategy = self.column_strategies.get(col, self.strategy)
                df = self._apply_strategy_to_column(df, col, col_strategy)
        else:
            # Apply global strategy to all columns
            df = self._apply_strategy(df, self.strategy)
        
        # Check if any NaNs remain after imputation (except for 'drop' which removes rows)
        if df.isnull().sum().sum() > 0:
            msg = "Data still contains NaNs after imputation."
            self.logger.error(msg)
            raise ImputationError(msg)
        
        self.logger.debug(f"Imputation completed successfully. Output shape: {df.shape}")
        return df
    
    def _apply_strategy(self, df, strategy):
        """Apply a single strategy to the entire DataFrame."""
        if strategy == "ffill":
            self.logger.debug("Applying forward fill followed by backward fill.")
            return df.ffill().bfill()
        elif strategy == "bfill":
            self.logger.debug("Applying backward fill followed by forward fill.")
            return df.bfill().ffill()
        elif strategy == "mean":
            self.logger.debug("Applying mean imputation.")
            return df.fillna(self.stats_)
        elif strategy == "median":
            self.logger.debug("Applying median imputation.")
            return df.fillna(self.stats_)
        elif strategy == "constant":
            if self.fill_value is None:
                msg = "Strategy 'constant' requires a 'fill_value' to be provided."
                self.logger.error(msg)
                raise ImputationError(msg)
            self.logger.debug(f"Applying constant imputation with value={self.fill_value}.")
            return df.fillna(self.fill_value)
        elif strategy == "interpolate":
            self.logger.debug("Applying interpolation followed by ffill/bfill for edges.")
            # Interpolate, then fill any remaining NaNs (edges) with ffill/bfill
            df_interp = df.interpolate(method='linear', limit_direction='both')
            # Handle any remaining NaNs at edges
            return df_interp.ffill().bfill()
        elif strategy == "drop":
            self.logger.debug("Dropping rows with NaN values.")
            return df.dropna()
        elif strategy == "auto":
            # Auto strategy requires column_strategies to be defined
            msg = "Strategy 'auto' requires column_strategies to be provided."
            self.logger.error(msg)
            raise ValueError(msg)
        else:
            msg = f"Unknown imputation strategy: {strategy}"
            self.logger.error(msg)
            raise ValueError(msg)
    
    def _apply_strategy_to_column(self, df, column, strategy):
        """Apply a strategy to a specific column."""
        if column not in df.columns:
            return df
        
        col_data = df[column]
        
        if strategy == "ffill":
            df[column] = col_data.ffill().bfill()
        elif strategy == "bfill":
            df[column] = col_data.bfill().ffill()
        elif strategy == "mean":
            df[column] = col_data.fillna(self.stats_.get(column, col_data.mean()))
        elif strategy == "median":
            df[column] = col_data.fillna(self.stats_.get(column, col_data.median()))
        elif strategy == "constant":
            if self.fill_value is None:
                raise ImputationError("Strategy 'constant' requires a 'fill_value' to be provided.")
            df[column] = col_data.fillna(self.fill_value)
        elif strategy == "interpolate":
            df[column] = col_data.interpolate(method='linear', limit_direction='both').ffill().bfill()
        elif strategy == "drop":
            # For column-specific drop, drop rows where this column has NaN
            df = df[col_data.notna()]
        else:
            raise ValueError(f"Unknown imputation strategy for column '{column}': {strategy}")
        
        return df

