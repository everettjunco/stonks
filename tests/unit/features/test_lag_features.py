# tests/unit/features/test_lag_features.py
import pytest
import pandas as pd
import numpy as np
from features.transformers.lag_features import LagFeaturesTransformer


class TestLagFeaturesTransformer:
    """Test suite for LagFeaturesTransformer following TDD principles."""
    
    def test_only_drops_rows_with_nan_in_lagged_features(self):
        """
        Test that only rows where lags create NaNs are dropped.
        Should preserve maximum possible rows.
        """
        # Create sample data with 10 rows
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            'Volume': [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
        })
        
        transformer = LagFeaturesTransformer(lags=[1, 3], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # With lags [1, 3], we should only lose the first 3 rows (max lag)
        # Rows 0, 1, 2 will have NaN in lag_3 features
        assert result.shape[0] == 7, f"Expected 7 rows (10 - 3), got {result.shape[0]}"
        
        # Check that the data starts from index 3
        assert result.index.min() >= 3, "First row should be index 3 or later"
        
        # Verify no NaN values remain
        assert not result.isna().any().any(), "No NaN values should remain"
    
    def test_handles_multiple_lag_values_correctly(self):
        """Test that the transformer handles multiple lag values and only drops necessary rows."""
        df = pd.DataFrame({
            'Close': list(range(100, 120)),  # 20 rows
            'Open': list(range(95, 115)),
            'High': list(range(102, 122)),
        })
        
        transformer = LagFeaturesTransformer(lags=[1, 2, 5, 10], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # Max lag is 10, so we should lose first 10 rows
        assert result.shape[0] == 10, f"Expected 10 rows (20 - 10), got {result.shape[0]}"
        
        # Verify no NaN values
        assert not result.isna().any().any(), "No NaN values should remain"
    
    def test_preserves_target_column(self):
        """Test that the target column is not lagged and is preserved."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        transformer = LagFeaturesTransformer(lags=[1, 2], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # Target column should exist
        assert 'Close' in result.columns
        
        # Target column should not have lag versions
        assert 'Close_lag_1' not in result.columns
        assert 'Close_lag_2' not in result.columns
    
    def test_respects_exclude_parameter(self):
        """Test that excluded columns are not lagged."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Volume': [1000, 1100, 1200, 1300, 1400],
            'Date': [1, 2, 3, 4, 5]
        })
        
        transformer = LagFeaturesTransformer(
            lags=[1], 
            target_col='Close', 
            exclude=['Date']
        )
        result = transformer.transform(df)
        
        # Date should not be lagged
        assert 'Date_lag_1' not in result.columns
        
        # Volume should be lagged
        assert 'Volume_lag_1' in result.columns
    
    def test_drop_na_parameter_when_false(self):
        """Test that drop_na parameter allows keeping NaN values when set to False."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        transformer = LagFeaturesTransformer(lags=[1, 2], target_col='Close', exclude=[], drop_na=False)
        result = transformer.transform(df)
        
        # Should keep all rows including those with NaN
        assert result.shape[0] == 5, f"Expected 5 rows (all), got {result.shape[0]}"
        
        # Should have NaN values in first rows
        assert result['Volume_lag_2'].isna().sum() == 2, "Should have 2 NaN values for lag_2"
    
    def test_empty_lags_returns_original_dataframe(self):
        """Test that empty lags parameter returns dataframe unchanged."""
        df = pd.DataFrame({
            'Close': [100, 101, 102],
            'Volume': [1000, 1100, 1200]
        })
        
        transformer = LagFeaturesTransformer(lags=[], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        assert result.shape == df.shape
        assert list(result.columns) == list(df.columns)
    
    def test_single_lag_value(self):
        """Test with a single lag value."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        transformer = LagFeaturesTransformer(lags=[1], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # Should only lose 1 row (lag 1)
        assert result.shape[0] == 4, f"Expected 4 rows (5 - 1), got {result.shape[0]}"
        
        # Check lagged values are correct
        assert result['Volume_lag_1'].iloc[0] == 1000, "First lag value should be 1000"
    
    def test_non_numeric_columns_ignored(self):
        """Test that non-numeric columns are not lagged."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Volume': [1000, 1100, 1200, 1300, 1400],
            'Symbol': ['AAPL', 'AAPL', 'AAPL', 'AAPL', 'AAPL']
        })
        
        transformer = LagFeaturesTransformer(lags=[1], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # Symbol column should not be lagged
        assert 'Symbol_lag_1' not in result.columns
        
        # Symbol should still exist
        assert 'Symbol' in result.columns
    
    def test_lagged_values_are_correct(self):
        """Test that lagged values are computed correctly."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'Value': [10, 20, 30, 40, 50]
        })
        
        transformer = LagFeaturesTransformer(lags=[1, 2], target_col='Close', exclude=[])
        result = transformer.transform(df)
        
        # Check lag_1 values (should be shifted by 1)
        # After dropping first 2 rows (max lag), we have rows 2, 3, 4
        assert result['Value_lag_1'].iloc[0] == 20, "First Value_lag_1 should be 20"
        assert result['Value_lag_1'].iloc[1] == 30, "Second Value_lag_1 should be 30"
        
        # Check lag_2 values (should be shifted by 2)
        assert result['Value_lag_2'].iloc[0] == 10, "First Value_lag_2 should be 10"
        assert result['Value_lag_2'].iloc[1] == 20, "Second Value_lag_2 should be 20"

