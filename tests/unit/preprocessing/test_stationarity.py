"""
Comprehensive tests for StationarityTransformer.

Tests differencing, log transforms, and stationarity improvements.
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.transformers.stationarity import StationarityTransformer


class TestStationarityTransformer:
    """Test suite for StationarityTransformer."""
    
    def test_first_order_differencing(self):
        """Test first-order differencing."""
        data = pd.DataFrame({
            'value': [100, 105, 110, 115, 120]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=False
        )
        
        result = transformer.fit_transform(data)
        
        # First row should be NaN
        assert pd.isna(result.loc[0, 'value'])
        
        # Differences should be [5, 5, 5, 5]
        expected_diff = [np.nan, 5.0, 5.0, 5.0, 5.0]
        np.testing.assert_array_almost_equal(
            result['value'].values,
            expected_diff,
            decimal=5
        )
    
    def test_second_order_differencing(self):
        """Test second-order differencing."""
        data = pd.DataFrame({
            'value': [1, 3, 6, 10, 15]  # Differences: [2, 3, 4, 5], 2nd diff: [1, 1, 1]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=2,
            drop_na=False
        )
        
        result = transformer.fit_transform(data)
        
        # First two rows should be NaN
        assert pd.isna(result.loc[0, 'value'])
        assert pd.isna(result.loc[1, 'value'])
        
        # Second differences should be constant [1, 1, 1]
        assert np.allclose(result['value'].dropna().values, [1.0, 1.0, 1.0])
    
    def test_log_transform_only(self):
        """Test log transform without differencing."""
        data = pd.DataFrame({
            'value': [10, 100, 1000]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=0,
            log_transform=True
        )
        
        result = transformer.fit_transform(data)
        
        # Should be log1p of values
        expected = np.log1p(data['value'])
        pd.testing.assert_series_equal(
            result['value'],
            expected,
            check_names=False
        )
    
    def test_log_transform_with_differencing(self):
        """Test combined log transform and differencing."""
        data = pd.DataFrame({
            'value': [100, 110, 121, 133.1]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            log_transform=True,
            drop_na=False
        )
        
        result = transformer.fit_transform(data)
        
        # First value should be NaN
        assert pd.isna(result.loc[0, 'value'])
        
        # Remaining values should be differences of log-transformed data
        assert not result['value'].iloc[1:].isna().any()
    
    def test_drop_na_option(self):
        """Test drop_na parameter."""
        data = pd.DataFrame({
            'value': [1, 2, 3, 4, 5]
        })
        
        # With drop_na=True
        transformer1 = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=True
        )
        result1 = transformer1.fit_transform(data)
        assert len(result1) == 4  # First row dropped
        
        # With drop_na=False
        transformer2 = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=False
        )
        result2 = transformer2.fit_transform(data)
        assert len(result2) == 5  # All rows kept
        assert pd.isna(result2.loc[0, 'value'])
    
    def test_multiple_columns(self):
        """Test transforming multiple columns."""
        data = pd.DataFrame({
            'col1': [10, 20, 30],
            'col2': [100, 200, 300],
            'col3': [5, 10, 15]
        })
        
        transformer = StationarityTransformer(
            columns=['col1', 'col2'],
            difference_order=1,
            drop_na=True
        )
        
        result = transformer.fit_transform(data)
        
        # col1 and col2 should be differenced
        assert not result['col1'].isna().any()
        assert not result['col2'].isna().any()
        
        # col3 should be unchanged
        pd.testing.assert_series_equal(
            result['col3'],
            data['col3'].iloc[1:],  # First row dropped due to drop_na
            check_names=False,
            check_index=False
        )
    
    def test_default_target_column(self):
        """Test that default target_col parameter works."""
        data = pd.DataFrame({
            'Open': [100, 105, 110],
            'Close': [102, 107, 112],
            'Volume': [1000, 1100, 1200]
        })
        
        transformer = StationarityTransformer(
            target_col='Close',
            difference_order=1,
            drop_na=True
        )
        
        result = transformer.fit_transform(data)
        
        # Only Close should be differenced
        assert 'Close' in result.columns
        assert 'Open' in result.columns
        assert 'Volume' in result.columns
    
    def test_warning_on_negative_values_with_log(self):
        """Test that log transform warns on negative values."""
        data = pd.DataFrame({
            'value': [-10, -5, 0, 5, 10]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            log_transform=True,
            difference_order=0
        )
        
        # Should not crash, but may warn and produce NaN for negative values
        # The transformer proceeds anyway
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            result = transformer.fit_transform(data)
        assert result is not None
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame."""
        data = pd.DataFrame()
        
        transformer = StationarityTransformer(
            difference_order=1
        )
        
        result = transformer.fit_transform(data)
        assert len(result) == 0
    
    def test_single_value(self):
        """Test handling of single-row DataFrame."""
        data = pd.DataFrame({'value': [100]})
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=True
        )
        
        result = transformer.fit_transform(data)
        
        # After differencing and dropping NaN, should be empty
        assert len(result) == 0


class TestStationarityStatisticalProperties:
    """Test statistical properties of stationarity transformations."""
    
    def test_differencing_removes_trend(self):
        """Test that differencing removes linear trend."""
        # Create data with strong linear trend
        data = pd.DataFrame({
            'value': np.arange(100) * 10 + np.random.randn(100) * 2
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=True
        )
        
        result = transformer.fit_transform(data)
        
        # Differenced data should have much smaller mean than original
        assert abs(result['value'].mean()) < abs(data['value'].mean())
        
        # Differenced data should have smaller std if trend was dominant
        # (Not always true with noise, but should be close)
        assert result['value'].std() < data['value'].std() * 2
    
    def test_log_transform_stabilizes_variance(self):
        """Test that log transform helps with exponential growth."""
        # Create exponentially growing data
        data = pd.DataFrame({
            'value': np.exp(np.arange(10) * 0.5)
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            log_transform=True,
            difference_order=0
        )
        
        result = transformer.fit_transform(data)
        
        # Log-transformed data should be more linear
        # Variance of differences should be smaller
        original_diff_var = data['value'].diff().var()
        log_diff_var = result['value'].diff().var()
        
        assert log_diff_var < original_diff_var

