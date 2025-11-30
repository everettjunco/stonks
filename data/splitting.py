"""
Time series aware data splitting utilities.

Provides chronological splitting for time series data to prevent data leakage.
"""
import logging
import pandas as pd
import numpy as np
from typing import Tuple, Optional


class TimeSeriesSplitter:
    """
    Time series aware data splitter that maintains chronological order.
    
    Splits data into train, validation, and test sets while ensuring:
    - Chronological order is preserved
    - No future data leaks into training
    - Optional gaps between sets to simulate realistic forecasting
    - Support for expanding and sliding window modes
    
    Parameters
    ----------
    train_ratio : float
        Proportion of data for training (default 0.7)
    val_ratio : float
        Proportion of data for validation (default 0.15)
    test_ratio : float
        Proportion of data for testing (default 0.15)
    gap : int
        Number of samples to skip between sets (default 0)
    mode : str
        'expanding' (default) or 'sliding' window mode
    window_size : int, optional
        Fixed window size for sliding mode (required if mode='sliding')
    
    Examples
    --------
    >>> splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
    >>> train, val, test = splitter.split(data)
    
    >>> # With gap for realistic forecasting
    >>> splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, gap=5)
    >>> train, val, test = splitter.split(data)
    
    >>> # Sliding window with fixed training size
    >>> splitter = TimeSeriesSplitter(mode='sliding', window_size=100, val_ratio=0.15, test_ratio=0.15)
    >>> train, val, test = splitter.split(data)
    """
    
    def __init__(
        self,
        train_ratio: float = 0.7,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        gap: int = 0,
        mode: str = 'expanding',
        window_size: Optional[int] = None
    ):
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        self.test_ratio = test_ratio
        self.gap = gap
        self.mode = mode
        self.window_size = window_size
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Validate inputs
        self._validate_parameters()
    
    def _validate_parameters(self):
        """Validate splitter parameters."""
        # Check that ratios sum to approximately 1.0
        total_ratio = self.train_ratio + self.val_ratio + self.test_ratio
        if not np.isclose(total_ratio, 1.0, atol=0.01):
            raise ValueError(
                f"train_ratio + val_ratio + test_ratio must sum to 1.0, "
                f"got {total_ratio:.3f}"
            )
        
        # Check that ratios are positive
        if self.train_ratio <= 0 or self.val_ratio <= 0 or self.test_ratio <= 0:
            raise ValueError("All ratios must be positive")
        
        # Check mode-specific requirements
        if self.mode not in ['expanding', 'sliding']:
            raise ValueError(f"mode must be 'expanding' or 'sliding', got '{self.mode}'")
        
        if self.mode == 'sliding' and self.window_size is None:
            raise ValueError("window_size is required when mode='sliding'")
        
        if self.gap < 0:
            raise ValueError("gap must be non-negative")
    
    def split(
        self,
        data: pd.DataFrame,
        date_column: Optional[str] = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data into train, validation, and test sets.
        
        Parameters
        ----------
        data : pd.DataFrame
            Time series data to split. Should be in chronological order.
        date_column : str, optional
            Name of the date column to use for sorting. If None, assumes
            data is already in chronological order by index.
        
        Returns
        -------
        train : pd.DataFrame
            Training set (oldest data)
        val : pd.DataFrame
            Validation set (middle data)
        test : pd.DataFrame
            Test set (newest data)
        """
        self.logger.debug(
            f"Splitting data of shape {data.shape} with ratios: "
            f"train={self.train_ratio}, val={self.val_ratio}, test={self.test_ratio}"
        )
        
        # Ensure data is sorted chronologically
        if date_column is not None:
            if date_column not in data.columns:
                raise ValueError(f"date_column '{date_column}' not found in data")
            df = data.sort_values(by=date_column).reset_index(drop=True)
            self.logger.debug(f"Data sorted by column '{date_column}'")
        else:
            # Assume data is already sorted by index
            df = data.copy()
            self.logger.debug("Using data in current order (no date_column specified)")
        
        n = len(df)
        
        if self.mode == 'expanding':
            return self._split_expanding(df, n)
        else:  # sliding
            return self._split_sliding(df, n)
    
    def _split_expanding(
        self,
        df: pd.DataFrame,
        n: int
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split using expanding window (training window grows from start).
        
        Timeline: [----train----][gap][--val--][gap][--test--]
        """
        # Calculate split indices
        train_end_idx = int(n * self.train_ratio)
        
        # Apply gap after training
        val_start_idx = train_end_idx + self.gap
        val_end_idx = val_start_idx + int(n * self.val_ratio)
        
        # Apply gap after validation
        test_start_idx = val_end_idx + self.gap
        test_end_idx = n  # Use all remaining data for test
        
        # Ensure we don't exceed bounds
        if test_start_idx >= n:
            raise ValueError(
                f"Gap too large: validation ends at {val_end_idx}, "
                f"but test would start at {test_start_idx} (total={n})"
            )
        
        # Split the data
        train = df.iloc[:train_end_idx].copy()
        val = df.iloc[val_start_idx:val_end_idx].copy()
        test = df.iloc[test_start_idx:test_end_idx].copy()
        
        self.logger.info(
            f"Expanding window split: train={len(train)}, val={len(val)}, "
            f"test={len(test)}, gap={self.gap}"
        )
        
        return train, val, test
    
    def _split_sliding(
        self,
        df: pd.DataFrame,
        n: int
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split using sliding window (training window has fixed size).
        
        Timeline: [...ignored...][----train(fixed)----][gap][--val--][gap][--test--]
        """
        if self.window_size > n:
            raise ValueError(
                f"window_size ({self.window_size}) cannot be larger than "
                f"dataset size ({n})"
            )
        
        # Calculate validation and test sizes
        val_size = int(n * self.val_ratio)
        test_size = int(n * self.test_ratio)
        
        # Calculate where test starts (from the end, working backwards)
        test_start_idx = n - test_size
        test_end_idx = n
        
        # Calculate where validation starts (before test, with gap)
        val_end_idx = test_start_idx - self.gap
        val_start_idx = val_end_idx - val_size
        
        # Calculate where training window ends (before validation, with gap)
        train_end_idx = val_start_idx - self.gap
        train_start_idx = train_end_idx - self.window_size
        
        # Ensure we don't go negative
        if train_start_idx < 0:
            raise ValueError(
                f"Not enough data for sliding window: need at least "
                f"{self.window_size + 2*self.gap + val_size + test_size} samples, "
                f"got {n}"
            )
        
        # Split the data
        train = df.iloc[train_start_idx:train_end_idx].copy()
        val = df.iloc[val_start_idx:val_end_idx].copy()
        test = df.iloc[test_start_idx:test_end_idx].copy()
        
        self.logger.info(
            f"Sliding window split: train={len(train)} (fixed), val={len(val)}, "
            f"test={len(test)}, gap={self.gap}"
        )
        
        return train, val, test
    
    def get_cv_splits(
        self,
        data: pd.DataFrame,
        n_splits: int = 5,
        date_column: Optional[str] = None
    ) -> list:
        """
        Generate multiple train/validation splits for cross-validation.
        
        Uses TimeSeriesSplit logic: each fold uses progressively more training data.
        
        Parameters
        ----------
        data : pd.DataFrame
            Time series data
        n_splits : int
            Number of CV folds (default 5)
        date_column : str, optional
            Date column for sorting
        
        Returns
        -------
        splits : list of tuples
            Each tuple is (train_df, val_df) for one fold
        """
        # Ensure data is sorted
        if date_column is not None:
            if date_column not in data.columns:
                raise ValueError(f"date_column '{date_column}' not found in data")
            df = data.sort_values(by=date_column).reset_index(drop=True)
        else:
            df = data.copy()
        
        n = len(df)
        splits = []
        
        # Calculate fold size
        fold_size = n // (n_splits + 1)
        
        for i in range(n_splits):
            # Training includes all data up to this fold
            train_end = fold_size * (i + 1)
            val_end = train_end + fold_size
            
            if val_end > n:
                val_end = n
            
            train = df.iloc[:train_end].copy()
            val = df.iloc[train_end:val_end].copy()
            
            if len(val) > 0:
                splits.append((train, val))
                self.logger.debug(
                    f"CV fold {i+1}/{n_splits}: train={len(train)}, val={len(val)}"
                )
        
        self.logger.info(f"Generated {len(splits)} CV splits")
        return splits

