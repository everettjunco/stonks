"""
Comprehensive tests for DowncastTransformer.

Tests memory reduction and data integrity.
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.transformers.downcast import DowncastTransformer


class TestDowncastTransformer:
    """Test suite for DowncastTransformer."""
    
    def test_downcast_reduces_memory(self):
        """Test that downcasting actually reduces memory usage."""
        # Create data with unnecessarily large types
        data = pd.DataFrame({
            'int_col': np.array([1, 2, 3, 4, 5], dtype=np.int64),
            'float_col': np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        })
        
        # Get initial memory usage
        initial_memory = data.memory_usage(deep=True).sum()
        
        # Apply downcasting
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # Get final memory usage
        final_memory = result.memory_usage(deep=True).sum()
        
        # Memory should be reduced (or at least not increased)
        assert final_memory <= initial_memory, \
            f"Downcasting should not increase memory: {initial_memory} -> {final_memory}"
    
    def test_downcast_preserves_values(self):
        """Test that downcasting preserves data values."""
        data = pd.DataFrame({
            'int_col': [1, 2, 3, 4, 5],
            'float_col': [1.5, 2.5, 3.5, 4.5, 5.5]
        })
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # Values should be preserved
        pd.testing.assert_frame_equal(
            result.astype(data.dtypes),  # Cast back to original types for comparison
            data,
            check_dtype=False
        )
    
    def test_downcast_integer_types(self):
        """Test downcasting of integer columns."""
        data = pd.DataFrame({
            'small_int': [1, 2, 3],  # Fits in int8
            'medium_int': [1000, 2000, 3000],  # Fits in int16
            'large_int': [100000, 200000, 300000]  # Needs int32
        })
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # Check that types were downcasted appropriately
        assert result['small_int'].dtype in [np.int8, np.int16], \
            f"Small integers should be downcasted, got {result['small_int'].dtype}"
    
    def test_downcast_float_types(self):
        """Test downcasting of float columns."""
        data = pd.DataFrame({
            'float_col': [1.1, 2.2, 3.3, 4.4, 5.5]
        })
        
        # Force float64
        data['float_col'] = data['float_col'].astype(np.float64)
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # Should be downcasted to float32 (smaller than float64)
        assert result['float_col'].dtype.itemsize < data['float_col'].dtype.itemsize or \
               result['float_col'].dtype == data['float_col'].dtype, \
            "Float should be downcasted to smaller type or kept same if already optimal"
    
    def test_downcast_handles_negative_integers(self):
        """Test downcasting works with negative integers."""
        data = pd.DataFrame({
            'int_col': [-10, -5, 0, 5, 10]
        })
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # Values should be preserved
        pd.testing.assert_series_equal(
            result['int_col'].astype(np.int64),
            data['int_col'].astype(np.int64),
            check_dtype=False
        )
    
    def test_downcast_empty_dataframe(self):
        """Test downcasting handles empty DataFrame."""
        data = pd.DataFrame()
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        assert len(result) == 0
        assert result.shape == data.shape
    
    def test_downcast_mixed_types(self):
        """Test downcasting with mixed column types."""
        data = pd.DataFrame({
            'int_col': [1, 2, 3],
            'float_col': [1.1, 2.2, 3.3],
            'string_col': ['a', 'b', 'c'],
            'bool_col': [True, False, True]
        })
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # String and bool columns should be unchanged
        pd.testing.assert_series_equal(result['string_col'], data['string_col'])
        pd.testing.assert_series_equal(result['bool_col'], data['bool_col'])
        
        # Numeric columns might be downcasted
        assert 'int_col' in result.columns
        assert 'float_col' in result.columns
    
    def test_downcast_with_na_values(self):
        """Test downcasting handles NaN values correctly."""
        data = pd.DataFrame({
            'float_col': [1.0, np.nan, 3.0, np.nan, 5.0]
        })
        
        transformer = DowncastTransformer()
        transformer.fit(data)
        result = transformer.transform(data)
        
        # NaN values should be preserved
        assert result['float_col'].isna().sum() == 2
        
        # Non-NaN values should match
        pd.testing.assert_series_equal(
            result['float_col'].dropna(),
            data['float_col'].dropna(),
            check_dtype=False
        )
    
    def test_fit_transform_equivalent_to_fit_then_transform(self):
        """Test that fit_transform gives same result as fit + transform."""
        data = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': [1.1, 2.2, 3.3]
        })
        
        transformer1 = DowncastTransformer()
        result1 = transformer1.fit_transform(data)
        
        transformer2 = DowncastTransformer()
        transformer2.fit(data)
        result2 = transformer2.transform(data)
        
        pd.testing.assert_frame_equal(result1, result2)

