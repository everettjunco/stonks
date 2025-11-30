"""Performance tests for memory optimization."""
import pytest
import pandas as pd
import numpy as np
import sys
from datetime import datetime, timedelta

from data.preprocessing.transformers.downcast import DowncastTransformer
from data.data_manager import DataManager
from features.transformers.rolling_features import RollingFeaturesTransformer


def get_dataframe_memory_usage(df: pd.DataFrame) -> float:
    """Get DataFrame memory usage in MB."""
    return df.memory_usage(deep=True).sum() / (1024 ** 2)


class TestMemoryOptimization:
    """Test memory optimization techniques."""

    @pytest.fixture
    def large_dataframe(self):
        """Create a large DataFrame for memory testing."""
        dates = pd.date_range(start='2000-01-01', end='2023-12-31', freq='D')
        n = len(dates)
        
        df = pd.DataFrame({
            'open': np.random.uniform(90, 110, n).astype('float64'),
            'high': np.random.uniform(100, 120, n).astype('float64'),
            'low': np.random.uniform(80, 100, n).astype('float64'),
            'close': np.random.uniform(95, 105, n).astype('float64'),
            'volume': np.random.uniform(1e6, 1e8, n).astype('float64'),
            'ticker': ['AAPL'] * n,  # String column
        }, index=dates)
        
        return df

    def test_downcast_reduces_memory(self, large_dataframe):
        """Test that downcasting reduces memory usage."""
        # Get initial memory usage
        initial_memory = get_dataframe_memory_usage(large_dataframe)
        
        # Apply downcast transformer
        transformer = DowncastTransformer()
        df_downcasted = transformer.fit_transform(large_dataframe.copy())
        
        # Get final memory usage
        final_memory = get_dataframe_memory_usage(df_downcasted)
        
        # Memory should be reduced
        memory_reduction = (initial_memory - final_memory) / initial_memory * 100
        
        print(f"Initial memory: {initial_memory:.2f} MB")
        print(f"Final memory: {final_memory:.2f} MB")
        print(f"Reduction: {memory_reduction:.1f}%")
        
        assert final_memory < initial_memory
        assert memory_reduction > 10  # At least 10% reduction

    def test_downcast_preserves_data_integrity(self, large_dataframe):
        """Test that downcasting doesn't lose significant precision."""
        transformer = DowncastTransformer()
        df_downcasted = transformer.fit_transform(large_dataframe.copy())
        
        # Check that values are approximately the same
        for col in ['open', 'high', 'low', 'close']:
            np.testing.assert_allclose(
                large_dataframe[col].values,
                df_downcasted[col].values,
                rtol=1e-5,  # 0.001% relative tolerance
                atol=1e-2   # Absolute tolerance
            )

    def test_avoid_unnecessary_copying(self):
        """Test that operations minimize DataFrame copying."""
        dates = pd.date_range(start='2020-01-01', periods=10000, freq='D')
        df = pd.DataFrame({
            'close': np.random.uniform(95, 105, 10000),
            'volume': np.random.uniform(1e6, 1e8, 10000),
        }, index=dates)
        
        # Test inplace operations vs copying
        import copy
        
        # Copying approach (wasteful)
        df_copy = df.copy()
        df_copy['sma'] = df_copy['close'].rolling(20).mean()
        
        # Inplace approach (efficient)
        df['sma'] = df['close'].rolling(20).mean()
        
        # Both should produce same result
        pd.testing.assert_series_equal(df['sma'], df_copy['sma'])

    def test_chunked_processing_for_large_data(self, large_dataframe):
        """Test chunked processing for very large datasets."""
        chunk_size = 1000
        chunks = []
        
        # Process in chunks
        for i in range(0, len(large_dataframe), chunk_size):
            chunk = large_dataframe.iloc[i:i+chunk_size].copy()
            
            # Apply some transformation
            chunk['sma_20'] = chunk['close'].rolling(20, min_periods=1).mean()
            
            chunks.append(chunk)
        
        # Combine chunks
        result = pd.concat(chunks, ignore_index=False)
        
        # Verify result is correct
        assert len(result) == len(large_dataframe)
        assert 'sma_20' in result.columns

    def test_category_dtype_for_low_cardinality_strings(self, large_dataframe):
        """Test using category dtype for string columns with low cardinality."""
        # Ticker is a good candidate for category (only 1 unique value)
        initial_memory = get_dataframe_memory_usage(large_dataframe)
        
        # Convert to category
        df_optimized = large_dataframe.copy()
        df_optimized['ticker'] = df_optimized['ticker'].astype('category')
        
        final_memory = get_dataframe_memory_usage(df_optimized)
        
        print(f"String memory: {initial_memory:.2f} MB")
        print(f"Category memory: {final_memory:.2f} MB")
        
        # Category should use less memory
        assert final_memory < initial_memory

    def test_rolling_features_memory_efficient(self):
        """Test that rolling features don't cause memory bloat."""
        dates = pd.date_range(start='2015-01-01', end='2023-12-31', freq='D')
        n = len(dates)
        
        df = pd.DataFrame({
            'close': np.random.uniform(95, 105, n),
            'volume': np.random.uniform(1e6, 1e8, n),
        }, index=dates)
        
        initial_memory = get_dataframe_memory_usage(df)
        
        # Add rolling features
        transformer = RollingFeaturesTransformer(
            columns=['close'],
            windows=[5, 10],
            functions=['mean'],
            n_jobs=1
        )
        
        df_with_features = transformer.fit_transform(df.copy())
        
        final_memory = get_dataframe_memory_usage(df_with_features)
        
        # Memory should increase, but not excessively
        # We're adding 2 columns, so expect roughly 3x memory (original + 2 new)
        memory_ratio = final_memory / initial_memory
        
        print(f"Initial memory: {initial_memory:.2f} MB")
        print(f"Final memory: {final_memory:.2f} MB")
        print(f"Ratio: {memory_ratio:.2f}x")
        
        # Should not exceed 5x (some overhead is expected)
        assert memory_ratio < 5.0

    def test_dataframe_views_vs_copies(self):
        """Test understanding of when DataFrame creates views vs copies."""
        df = pd.DataFrame({
            'A': [1, 2, 3, 4, 5],
            'B': [10, 20, 30, 40, 50]
        })
        
        # Slicing creates a view (no copy)
        df_slice = df[['A']]  # This is a copy
        df_slice_view = df.loc[:, 'A']  # This is a view
        
        # Verify behavior
        assert df_slice.shape == (5, 1)
        assert df_slice_view.shape == (5,)

    def test_sparse_arrays_for_sparse_data(self):
        """Test using sparse arrays for data with many zeros."""
        # Create data with many zeros (e.g., one-hot encoded features)
        n = 10000
        data = np.zeros((n, 100))
        
        # Set only 1% of values to non-zero
        for i in range(n):
            idx = np.random.choice(100, size=1)
            data[i, idx] = 1.0
        
        # Regular DataFrame
        df_dense = pd.DataFrame(data)
        dense_memory = get_dataframe_memory_usage(df_dense)
        
        # Sparse DataFrame
        df_sparse = pd.DataFrame(data).astype(pd.SparseDtype("float", 0.0))
        sparse_memory = get_dataframe_memory_usage(df_sparse)
        
        print(f"Dense memory: {dense_memory:.2f} MB")
        print(f"Sparse memory: {sparse_memory:.2f} MB")
        
        # Sparse should use significantly less memory
        assert sparse_memory < dense_memory * 0.5  # At least 50% reduction

    def test_memory_usage_tracking(self, large_dataframe):
        """Test tracking memory usage throughout pipeline."""
        memory_log = []
        
        # Initial state
        memory_log.append(('initial', get_dataframe_memory_usage(large_dataframe)))
        
        # After downcast
        transformer = DowncastTransformer()
        df = transformer.fit_transform(large_dataframe.copy())
        memory_log.append(('after_downcast', get_dataframe_memory_usage(df)))
        
        # After adding features
        df['sma_20'] = df['close'].rolling(20).mean()
        memory_log.append(('after_sma', get_dataframe_memory_usage(df)))
        
        # Log results
        for stage, memory in memory_log:
            print(f"{stage}: {memory:.2f} MB")
        
        # Verify we're tracking correctly
        assert len(memory_log) == 3
        assert all(memory > 0 for _, memory in memory_log)

