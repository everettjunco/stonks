# data/preprocessing/transformers/stationarity.py
import logging
import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from data.exceptions import TransformationError

class StationarityTransformer(BaseEstimator, TransformerMixin):
    """
    StationarityTransformer applies differencing (and possibly log transforms) to achieve 
    stationarity in a specified target column or list of columns.
    
    Parameters:
    - columns (list or None): list of columns to difference. If None, defaults to target_col if provided.
    - difference_order (int): order of differencing, default 1.
    - log_transform (bool): If True, apply log1p before differencing. If False, differencing only.
    - target_col (str): If columns not specified, use this column.
    - drop_na (bool): Whether to drop NaN rows that result from differencing.
    """
    
    def __init__(self, columns=None, difference_order=1, log_transform=False, target_col="Close", drop_na=True):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.columns = columns
        self.difference_order = difference_order
        self.log_transform = log_transform
        self.target_col = target_col
        self.drop_na = drop_na
        
        # Storage for inverse transformation
        self.initial_values_ = {}
        self.fitted_ = False

    def fit(self, X, y=None):
        """
        Fit the transformer by storing initial values needed for inverse transformation.
        
        For proper inverse transformation:
        - If using log transform + differencing: store initial values AFTER log transform
        - If using only differencing: store original initial values
        - If using only log: no initial values needed
        """
        self.logger.debug("Fitting StationarityTransformer.")
        df = X.copy()
        
        # Determine which columns will be transformed
        if self.columns is None:
            if self.target_col in df.columns:
                cols_to_diff = [self.target_col]
            else:
                cols_to_diff = df.select_dtypes(include="number").columns.tolist()
        else:
            cols_to_diff = [c for c in self.columns if c in df.columns]
        
        # Apply log transform first (if needed) to match transform order
        if self.log_transform:
            for col in cols_to_diff:
                df[col] = np.log1p(df[col])
        
        # Store initial values for each column (AFTER log transform if applicable)
        # These are needed to reverse differencing
        for col in cols_to_diff:
            if self.difference_order > 0:
                # Store the first 'difference_order' values (in log space if log transform applied)
                self.initial_values_[col] = df[col].iloc[:self.difference_order].values.copy()
            else:
                # No differencing
                self.initial_values_[col] = None
        
        self.cols_to_diff_ = cols_to_diff
        self.fitted_ = True
        
        self.logger.debug(f"Stored initial values for columns: {list(self.initial_values_.keys())}")
        return self

    def transform(self, X):
        self.logger.debug(f"Transforming data with StationarityTransformer. Input shape: {X.shape}")
        df = X.copy()
        
        # Determine which columns to apply transformations to
        if self.columns is None:
            # If no columns specified, attempt to use target_col if present
            if self.target_col in df.columns:
                cols_to_diff = [self.target_col]
                self.logger.debug(f"No columns specified. Using target_col='{self.target_col}'.")
            else:
                # If target_col is not in df, fallback to all numeric columns (as a last resort)
                numeric_cols = df.select_dtypes(include="number").columns.tolist()
                self.logger.warning(
                    f"No columns specified and target_col='{self.target_col}' not found. "
                    f"Defaulting to all numeric columns: {numeric_cols}"
                )
                cols_to_diff = numeric_cols
        else:
            # Use the specified columns, filter out columns not in df.
            cols_to_diff = [c for c in self.columns if c in df.columns]
            if not cols_to_diff:
                self.logger.warning("Specified columns not found in df. Returning df unchanged.")
                return df
        
        if not cols_to_diff:
            self.logger.warning("No valid columns to transform. Returning data unchanged.")
            return df
        
        # Apply log transform if requested
        if self.log_transform:
            self.logger.debug("Applying log1p transform.")
            for col in cols_to_diff:
                if df[col].le(0).any():
                    self.logger.warning(
                        f"Column '{col}' contains non-positive values. log1p might not be appropriate. "
                        f"Proceeding anyway, but consider data preparation or skip log transform."
                    )
                df[col] = np.log1p(df[col])
        
        # Apply differencing (if difference_order > 0)
        # Note: We apply diff() multiple times, not diff(order)
        # diff() = first derivative, diff().diff() = second derivative, etc.
        if self.difference_order > 0:
            self.logger.debug(f"Applying differencing with order={self.difference_order} to columns: {cols_to_diff}")
            for col in cols_to_diff:
                # Apply diff() 'difference_order' times
                for _ in range(self.difference_order):
                    df[col] = df[col].diff()
            
            if self.drop_na:
                before_drop = df.shape[0]
                df.dropna(inplace=True)
                after_drop = df.shape[0]
                self.logger.debug(
                    f"Dropped {before_drop - after_drop} rows due to NaNs from differencing. "
                    f"New shape: {df.shape}"
                )
        elif self.difference_order == 0:
            self.logger.debug("No differencing applied (difference_order=0). Only log transform if enabled.")
        
        self.logger.debug(f"StationarityTransformer completed. Output shape: {df.shape}")
        return df
    
    def inverse_transform(self, X):
        """
        Reverse the stationarity transformation.
        
        This reverses:
        1. Differencing (if applied)
        2. Log transform (if applied)
        
        Parameters
        ----------
        X : pd.DataFrame
            Transformed data to reverse
        
        Returns
        -------
        pd.DataFrame
            Data in original scale
        """
        if not self.fitted_:
            raise RuntimeError(
                "StationarityTransformer has not been fitted yet. "
                "Call fit before inverse_transform."
            )
        
        self.logger.debug(f"Applying inverse transform. Input shape: {X.shape}")
        df = X.copy()
        
        # Get columns to reverse
        cols_to_reverse = getattr(self, 'cols_to_diff_', [])
        if not cols_to_reverse:
            self.logger.warning("No columns to inverse transform. Returning data unchanged.")
            return df
        
        # Step 1: Reverse differencing (if applied)
        if self.difference_order > 0:
            self.logger.debug(f"Reversing differencing (order={self.difference_order})")
            for col in cols_to_reverse:
                if col not in df.columns:
                    self.logger.warning(f"Column '{col}' not found in data. Skipping.")
                    continue
                
                df[col] = self._inverse_difference(
                    df[col],
                    self.initial_values_[col],
                    self.difference_order
                )
        
        # Step 2: Reverse log transform (if applied)
        # Note: Log transform was applied BEFORE differencing
        # So we need to reverse it AFTER reversing differencing
        if self.log_transform:
            self.logger.debug("Reversing log1p transform with expm1")
            for col in cols_to_reverse:
                if col in df.columns:
                    # expm1 is the inverse of log1p
                    df[col] = np.expm1(df[col])
        
        self.logger.debug(f"Inverse transform completed. Output shape: {df.shape}")
        return df
    
    def _inverse_difference(self, series, initial_values, order):
        """
        Reverse differencing operation.
        
        The key insight: diff() loses the first value, cumsum() recovers differences.
        For order=1: cumsum + initial_value[0]
        For order=2: cumsum + first_diff_value, then cumsum + initial_value[1]
        
        Parameters
        ----------
        series : pd.Series
            Differenced series
        initial_values : np.array
            Original first values before differencing (length = order)
            For order=1: [original[0]]
            For order=2: [original[0], original[1]]
        order : int
            Order of differencing
        
        Returns
        -------
        pd.Series
            Reconstructed original series
        """
        result = series.copy()
        
        # Drop NaN values that were created by differencing
        result_clean = result.dropna()
        
        if len(result_clean) == 0:
            return result
        
        # Recursively reverse each order of differencing
        for i in range(order):
            # Cumulative sum reverses one order of differencing
            result_clean = result_clean.cumsum()
            
            # Add back the appropriate initial value
            if initial_values is not None and len(initial_values) > 0:
                if order == 1:
                    # Simple case: add back the first original value
                    init_val = initial_values[0]
                elif order == 2:
                    if i == 0:
                        # First reversal (reversing 2nd diff -> 1st diff)
                        # cumsum gives us cumulative of 2nd diffs
                        # We need to add back the first value of 1st diff
                        # first_diff[1] = original[1] - original[0]
                        init_val = initial_values[1] - initial_values[0]
                    else:  # i == 1
                        # Second reversal (reversing 1st diff -> original)
                        # cumsum gives us cumulative of 1st diffs  
                        # We need to add back original[1] (since original[0] was lost)
                        # After first reverse and cumsum, we need to add initial_values[1]
                        init_val = initial_values[1]
                else:
                    # For higher orders, use general approach
                    # This is a simplified version - may need refinement for order > 2
                    if i < order - 1:
                        # Intermediate reversals: compute difference from initial values
                        if i + 1 < len(initial_values):
                            init_val = initial_values[i + 1] - initial_values[i]
                        else:
                            init_val = 0
                    else:
                        # Final reversal: use last stored initial value
                        init_val = initial_values[-1] if len(initial_values) > 0 else 0
                
                result_clean = result_clean + init_val
        
        # Put the values back into the original series structure
        # The first 'order' values will be NaN, and then the reconstructed values
        result.loc[result_clean.index] = result_clean
        
        return result
    
    def inverse_transform_predictions(self, predictions, last_original_value):
        """
        Reverse stationarity transformation for predictions.
        
        This is useful when you have model predictions in transformed space
        and want to convert them back to original scale.
        
        Parameters
        ----------
        predictions : pd.Series or np.array
            Predictions in transformed space (e.g., differences)
        last_original_value : float
            The last known value in original scale (before transformation)
            This is needed as the starting point for reconstruction
        
        Returns
        -------
        np.array
            Predictions in original scale
        """
        if not self.fitted_:
            raise RuntimeError(
                "StationarityTransformer has not been fitted yet. "
                "Call fit before inverse_transform_predictions."
            )
        
        self.logger.debug(f"Inverse transforming {len(predictions)} predictions")
        
        # Convert to numpy array
        if isinstance(predictions, pd.Series):
            preds = predictions.values
        else:
            preds = np.array(predictions)
        
        # Step 1: Reverse differencing
        if self.difference_order > 0:
            # For predictions, we need to cumulatively add differences
            # starting from the last known original value
            reconstructed = np.zeros(len(preds))
            current_value = last_original_value
            
            for i in range(len(preds)):
                # If log transformed, preds[i] is diff of log values
                # If not log transformed, preds[i] is diff of original values
                current_value = current_value + preds[i]
                reconstructed[i] = current_value
            
            preds = reconstructed
        
        # Step 2: Reverse log transform
        if self.log_transform:
            # If we did log transform, predictions might be in log space
            # But typically after differencing, they're differences of logs
            # So we need to expm1 the cumulative values
            preds = np.expm1(preds)
        
        self.logger.debug("Inverse transform predictions completed")
        return preds

